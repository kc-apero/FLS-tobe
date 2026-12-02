# -*- coding: utf-8 -*-
"""Đo A2 ↔ L1 AS-IS (sổ RAW `Transaction Mapping L1`) — MỌI cột H…AL, một tháng. `WO-449` làn 4A2 (orchestrator duyệt Q3, 02/12).

    python tools/do_a2_voi_raw.py --liet-ke-tab                 # chỉ TÊN TAB
    python tools/do_a2_voi_raw.py --ky 2026-09                  # bảng số đếm khớp/lệch theo cột

⭐ Vào: sổ RAW `1md85t…` (⛔ ADJUSTED) bằng khoá SA CHỈ-ĐỌC (`FLS_GSHEETS_SA_JSON_B64`). Dựng RI từ CHÍNH các tab của sổ:
   L1 A:G → `bank` (ngày · Số CT · tiền tệ · PS Nợ · PS Có · Source; ⛔ lấy `Diễn giải`) · `[Importrange]PM_Unpivot` → `p100`
   (⛔ `Email Address`) · `PE_Unpivot` · `PI_Unpivot` · `Mapping Master!A:B`. Chạy `dung_itl_raw_chi_tiet` trên TOÀN L1 (hình ghép
   phụ thuộc mọi dòng của một mã) rồi so từng ô của các dòng thuộc kỳ.
⛔⛔ C-04 — RIÊNG TƯ: bản thô CHỈ ở BỘ NHỚ (⛔ ghi đĩa — R1-06: ghi cột `Email Address`/`Diễn giải` ra `/tmp` để rồi xoá là rủi ro vô ích); MỌI dòng in đi qua `in_canh` (chặn chuỗi ≥ 7 chữ
   số liền · `@` · độ dài > 160) và `sys.excepthook` chỉ in TÊN lớp lỗi. Chỉ in: tên tab · tên cột · chữ cái cột · SỐ ĐẾM.
"""
from __future__ import annotations

import argparse
import base64
import datetime
import json
import os
import pathlib
import re
import sys
import urllib.parse
from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

SPREADSHEET_ID = "1md85t5too5drScNYlqsLALqFkWjwYZm7tE8H1p91_4E"       # = fls.oracle.nguon.BAN_SAO_RAW.spreadsheet_id (SA đọc được)
TAB_L1, TAB_PM, TAB_PE, TAB_PI = ("Transaction Mapping L1", "[Importrange]PM_Unpivot", "[Importrange]PE_Unpivot",
                                  "[Importrange]PI_Unpivot")
_SO_DAI = re.compile(r"\d{7,}")
_GIUA_SO = re.compile(r"(?<=\d)[ .,](?=\d)")


#: ⭐ Đ5 — `mong` SỐ HÀNG THÔ mỗi tab đọc (R1-12). Đo 02/12; sổ SỐNG nên một dòng thêm/xoá ⇒ ĐỎ (⛔ tính kết quả) và người chạy
#: khai lại bằng `--mong L1=…,PM=…` SAU KHI xem thay đổi có chính đáng. Bài 22.414/220 lúc sáng 02/12 là một lượt đọc thiếu mà công cụ ⛔ chặn.
MONG_HANG_THO: dict[str, int] = {"L1": 14267, "PM": 3910, "PE": 2957, "PI": 3465, "MM": 76, "H1000": 12074, "MID3": 3254,
                                 "MID3_GI": 408, "MID3_OMC": 890, "MID3_SC": 741, "MID3_PS": 1215}


def cong_mong(do_duoc: dict[str, int], mong: dict[str, int]) -> bool:
    """Mỗi tab: đọc ≠ mong ⇒ ĐỎ có tên (thiếu/thừa bao nhiêu); mong ⛔ khai ⇒ ĐỎ (phép ⛔ đo được là ĐỎ). True ⇔ mọi tab khớp."""
    ok = True
    for ten, n in do_duoc.items():
        m = mong.get(ten)
        if m is None:
            in_canh(f"[ĐỎ] hàng thô {ten}: ⛔ khai `mong` — phép ⛔ đo được")
            ok = False
        elif n != m:
            in_canh(f"[ĐỎ] hàng thô {ten}: mong {m} · đọc {n} · {'THIẾU' if n < m else 'THỪA'} {abs(n - m)} — ⛔ tính kết quả (khai `--mong` nếu đổi là chính đáng)")
            ok = False
    return ok


def in_canh(*phan: Any) -> None:
    """HÀM CANH — cổng DUY NHẤT ra stdout. Chặn: ≥ 7 chữ số liền (số TK/Số CT/tiền) · `@` (email) · dòng > 160 ký tự."""
    s = " ".join(str(p) for p in phan)
    gon = _GIUA_SO.sub("", s)                      # `1.234.567.890` · `1 2 3 4 5 6 7` ⇒ gộp dấu cách/chấm/phẩy GIỮA hai chữ số trước khi đếm
    if _SO_DAI.search(s) or _SO_DAI.search(gon) or "@" in s or len(s) > 160:
        print("[CHẶN] một dòng in bị hàm canh giữ lại (⛔ có thể mang giá trị)")
        return
    print(s)


def _hook(tp, val, tb):                                       # traceback mang giá trị ô ⇒ chỉ in TÊN lớp lỗi
    in_canh(f"[ĐỎ] {tp.__name__}" + (f" {val}" if tp is RuntimeError and re.fullmatch(r"HTTP \d{3}", str(val)) else ""))   # chỉ mã HTTP do TA dựng


sys.excepthook = _hook


def _phien():
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account
    raw = os.environ.get("FLS_GSHEETS_SA_JSON") or base64.b64decode(os.environ["FLS_GSHEETS_SA_JSON_B64"]).decode()
    cr = service_account.Credentials.from_service_account_info(
        json.loads(raw), scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"])
    return AuthorizedSession(cr)


ID_H1000 = "1YEyGxBYXaa6n4dX9_rWXoFn6NgJStTP2DKJd64ZAoD4"        # sổ H1000 Ledger (KT3 §0) — SA đọc được; CHỈ 6 tab `1.3 Ledger …`
TAB_H1000 = tuple((f"1.3 Ledger {k} {y}", loai) for k, loai in (("NIS/INT/COM", "NIS_INT_COM"), ("PIT", "PIT")) for y in (2024, 2025, 2026))


ID_PL = "19NNTbXJ6SmwA8AFnaUQlc0-WKjM_YPAkUaa2-shEU2g"           # `[COPY] Report I General Ledger | P&L Report` (KT2) — SA đọc được; CHỈ 4 tab MID 3
NHOM_MID3 = ("GI", "OMC", "SC", "PS")                                # API ⛔ có tab MID 3 (KT2 §0)
_RE_KHOA_B = re.compile(r"^.+-\d{6}-No\d+$")


_COT_PM = tuple(f for f in ("H I J K L M N O P Q R S T U V Y AB AC AD AE AF AH AI AJ AK".split()))
#: R1-09 — tên chỉ áp cho CỘT mà mã ấy thực sự giải thích (⛔ gán theo dòng): cột lấy từ PM/PI/PE (H…V · Y · AB…AF · AH…AK); `AG` · `AL` ⛔.
COT_CUA_MA: dict[str, tuple[str, ...]] = {
    "A2-02_HANG_CHO_DEF": _COT_PM, "A2-02_MA_DUNG_LAI": _COT_PM, "A2-03_B_NHIEU_HD": _COT_PM, "A2-02_AS_IS_TRUOT": _COT_PM,
    "A2-04_PAYEE_PI": ("Y",), "A2-07_H1000": ("S", "T", "AG")}


def _doc(s, vung: str, sid: str = SPREADSHEET_ID) -> list[list[Any]]:
    u = f"https://sheets.googleapis.com/v4/spreadsheets/{sid}/values/{urllib.parse.quote(vung, safe="")}"
    r = s.get(u, params={"valueRenderOption": "UNFORMATTED_VALUE", "dateTimeRenderOption": "SERIAL_NUMBER",
                         "majorDimension": "ROWS"}, timeout=180)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    return r.json().get("values", [])


def liet_ke_tab(s) -> None:
    r = s.get(f"https://sheets.googleapis.com/v4/spreadsheets/{SPREADSHEET_ID}", params={"fields": "sheets.properties.title"}, timeout=60)
    ten = [x["properties"]["title"] for x in r.json()["sheets"]]
    in_canh(f"[ĐẠT] {len(ten)} tab")
    for t in ten:
        in_canh("  ·", t)


# ───────────────────────────── chuẩn hoá ô ─────────────────────────────
def _chu(v: Any) -> str | None:
    from fls.canon.o_loi import la_o_loi
    if v is None or (isinstance(v, str) and not v.strip()):
        return None
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        d = Decimal(str(v))
        return str(int(d)) if d == d.to_integral_value() else format(d.normalize(), "f")
    s = str(v).strip()
    return "ERR" if la_o_loi(s) else s


def _ngay(v: Any) -> str | None:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(v))).isoformat()
    return None


def _ngay_chu(v: str | None) -> str | None:
    """`46000` (số seri ngày, đã `_chu`) ⇒ `YYYY-MM-DD` — dạng RI (A1-05c: ngày luôn `YYYY-MM-DD`). Chuỗi khác giữ nguyên."""
    if v and re.fullmatch(r"\d{5}", v):
        return _ngay(int(v))
    return v


def _cot(hang: list[Any], ten: list[str]) -> dict[str, int]:
    """tên cột (đã gộp khoảng trắng) → vị trí ĐẦU TIÊN."""
    ra: dict[str, int] = {}
    for i, t in enumerate(hang):
        k = " ".join(str(t or "").split())
        if k and k not in ra:
            ra[k] = i
    return ra


def _bang(values: list[list[Any]], hang_tieu_de: int, cot_can: tuple[str, ...], cam: frozenset[str] = frozenset()
          ) -> tuple[list[dict[str, str]], list[str]]:
    """values[hang_tieu_de-1] = tiêu đề · các hàng sau = dữ liệu. Trả (dòng chỉ mang `cot_can`, tên cột THIẾU). ⛔ mang cột `cam`."""
    pos = _cot(values[hang_tieu_de - 1], [])
    thieu = [c for c in cot_can if c not in pos]
    rows = []
    for h in values[hang_tieu_de:]:
        rows.append({c: ("" if (_chu(h[pos[c]]) in (None, "ERR") if pos.get(c, 10**9) < len(h) else True) else _chu(h[pos[c]]))
                     for c in cot_can if c not in cam and c in pos})
    return rows, thieu


def _doc_h1000(s) -> list[dict[str, str]]:
    """6 tab `1.3 Ledger …` (hàng 4+) → RI `h1000`. Cột: A ngày · B Số CT · D tiền tệ · E Nợ · F Có · G Tài khoản · H Loại GD · S HD · T CDT1 ·
    AG LE. ⛔ `Diễn giải` (C) bị CẮT ngay khi đọc (không giữ trong bộ nhớ). Chỉ dòng có NGÀY dạng số (khung nhập `ITL Source` bỏ)."""
    ra: list[dict[str, str]] = []
    for tab, loai in TAB_H1000:
        v = _doc(s, f"'{tab}'!A4:AG", ID_H1000)
        truoc = len(ra)
        for h in v:
            h = list(h) + [None] * (33 - len(h))
            ng = _ngay(h[0])
            if ng is None:
                continue
            ra.append({"Ngày chứng từ": ng, "Số chứng từ": _chu(h[1]) if _chu(h[1]) != "ERR" else "", "Diễn giải": "",
                       "Đơn vị tiền tệ": _chu(h[3]) or "", "PS Nợ": _chu(h[4]) or "0", "PS Có": _chu(h[5]) or "0",
                       "Tài khoản": _chu(h[6]) or "", "Loại giao dịch (Payment Type)": _chu(h[7]) or "",
                       "Budget Code (HDCode)": _chu(h[18]) if _chu(h[18]) != "ERR" else "",
                       "Chủ dự toán (CDT1)": _chu(h[19]) if _chu(h[19]) != "ERR" else "",
                       "LE": _chu(h[32]) if _chu(h[32]) != "ERR" else "", "Loại sổ": loai, "Kỳ lương": ng[:7]})
        for k in ("Số chứng từ", "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "LE"):
            for r in ra:
                if r[k] is None:
                    r[k] = ""
        in_canh(f"[H1000] tab '{tab}': {len(ra) - truoc} dòng có ngày (luỹ kế {len(ra)})")
    return ra


def _doc_plt(s) -> list[dict[str, str]]:
    """4 tab `CFA2 | MID 3 | {GI,OMC,SC,PS} Platform Data Ledger` (hàng 9+) → RI `plt`. Cột: B = Khoá B (`Diễn giải`) · F = tháng ·
    H = Mã đối tác · L = No Transactions Per Vendor. ⛔ KHÔNG lấy cột khác (tên network/tài khoản). Tiền ⛔ đọc ⇒ `0`."""
    ra: list[dict[str, str]] = []
    for nhom in NHOM_MID3:
        v = _doc(s, f"'CFA2 | MID 3 | {nhom} Platform Data Ledger'!A9:L2100", ID_PL)
        truoc = len(ra)
        for h in v:
            h = list(h) + [None] * (12 - len(h))
            kb = _chu(h[1])
            if kb in (None, "ERR") or not _RE_KHOA_B.match(kb):
                continue
            ra.append({"Nhóm": nhom, "Khoá B": kb, "Mã đối tác (ID Payee)": (_chu(h[7]) if _chu(h[7]) != "ERR" else "") or "",
                       "Thời điểm bắt đầu sử dụng dịch vụ": _chu(h[5]) or "", "No Transactions Per Vendor": _chu(h[11]) or "",
                       "PE Amount": "0", "PM Amount": "0", "ITL ID": "", "PE Cash Date": "", "PM Cash Date": ""})
        in_canh(f"[PLT] MID 3 {nhom}: {len(ra) - truoc} dòng có Khoá B dạng `<Payee>-<yyyymm>-No<n>`")
    return ra


def _tom_tat_plt(kq: dict, ri_p: list[dict[str, str]]) -> None:
    """A2-08 trên MID 3 thật (⛔ giá trị). Mỗi số NÓI NÓ ĐẾM GÌ."""
    nhom_ym: dict[tuple[str, str], int] = {}
    for h in kq["l1"]:
        y, ab = h.get("Y"), h.get("AB")
        if y and ab and re.match(r"^\d{4}-\d{2}", str(ab)):
            nhom_ym[(y, ab[:4] + ab[5:7])] = nhom_ym.get((y, ab[:4] + ab[5:7]), 0) + 1
    in_canh(f"[A2-08] dòng L1 có Y và AB (dựng được khoá bank): {sum(nhom_ym.values())} dòng · {len(nhom_ym)} nhóm Payee-tháng")
    co_nhom = khop = 0
    theo = Counter()
    lien_ket = {x["Khoá B"] for x in kq["plt"]}
    for r in ri_p:
        m = re.match(r"^(.+)-(\d{6})-No\d+$", r["Khoá B"])
        c = (m.group(1), m.group(2)) in nhom_ym
        co_nhom += c
        khop += r["Khoá B"] in lien_ket
        theo[(r["Nhóm"], c, r["Khoá B"] in lien_ket)] += 1
    in_canh(f"[A2-08] dòng MID 3 {len(ri_p)} · có nhóm Payee-tháng ở L1: {co_nhom} · khoá Khoá B trùng khoá bank dựng: {khop}")
    for nhom in NHOM_MID3:
        t = sum(v for k, v in theo.items() if k[0] == nhom)
        in_canh(f"  {nhom}: {t} dòng · có nhóm {sum(v for k, v in theo.items() if k[0] == nhom and k[1])} · khớp khoá "
                f"{sum(v for k, v in theo.items() if k[0] == nhom and k[2])}")
    in_canh(f"[A2-08] liên kết PLT ra: {len(kq['plt'])} · lệch Payee {sum(1 for x in kq['plt'] if x['co_lech_payee'] == 'TRUE')} · "
            f"hàng chờ PLT_PAYEE_LECH {sum(1 for x in kq['hang_cho'] if x['ly_do'] == 'PLT_PAYEE_LECH')} · "
            f"không có bank {kq['dem']['plt_khong_co_bank']}")


ANH_ITL_LEDGE = pathlib.Path(__file__).resolve().parents[1] / "tests/fixture/itl_ledge_adjustment_song_20261123.json"


def _y_ab_tu_anh(kq: dict) -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    """A3 LÝ TƯỞNG: Payee · tháng bắt đầu DV **Final** của ảnh `ITL Ledge` 23/11 (AS-IS ADJUSTED, đã commit), nối `khoa_ghep` — cặp thứ i của
    khoá ↔ dòng thứ i của ảnh (như `kt3`). Bỏ ô `Need to manual input`. ⛔ đọc sổ ADJUSTED sống."""
    img = json.loads(ANH_ITL_LEDGE.read_text(encoding="utf-8"))
    cu = lambda v: v.get("chu") if isinstance(v, dict) else v          # noqa: E731
    theo: dict[str, list[dict]] = defaultdict(list)
    for r in img["dong"]:
        theo[cu(r["khoa_ghep"])].append(r)
    lan: Counter = Counter()
    ra: dict[str, tuple[str, str]] = {}
    hd_fin: dict[str, str] = {}
    for h in kq["l1"]:
        base = h["khoa_ghep"].split("#")[0]
        j = lan[base]
        lan[base] += 1
        if base in theo and j < len(theo[base]):
            hf = cu(theo[base][j]["hd_final"])
            if hf and not str(hf).startswith("Need"):
                hd_fin[h["khoa_ghep"]] = str(hf)
            p, t = cu(theo[base][j]["id_payee_final"]), cu(theo[base][j]["svc_start_final"])
            if p and t and not str(p).startswith("Need") and re.fullmatch(r"\d{6}", str(t)):
                ra[h["khoa_ghep"]] = (str(p), str(t))
    return ra, hd_fin


def _tom_tat_plt_sau_a3(a2, kq: dict, ri_p: list[dict[str, str]]) -> None:
    y_ab, hd_fin = _y_ab_tu_anh(kq)
    in_canh(f"[A2-08·A3 LÝ TƯỞNG] dòng L1 nối được Payee+tháng Final từ ảnh ITL Ledge: {len(y_ab)} / {len(kq['l1'])} · có HD Final: {len(hd_fin)}")
    nhom_ym: Counter = Counter(y_ab.values())
    # ⚠ Số khoá khớp CHỈ phụ thuộc cỡ nhóm Payee-tháng (cùng tập `No1…No<c>`), ⛔ phụ thuộc hướng đếm hay cách phá hoà ngày — đã thử
    # đếm ngược và hoà-theo-thứ-tự-dòng: cùng 1.459. Nên biến thể duy nhất còn đáng đo là lọc HD (AS-IS `COUNTIF` trên tab GL đã lọc).
    for ten, hf, kq_x, y_x in (("n đếm MỌI dòng cùng Payee-tháng (A2-08)", None, kq, y_ab),
                               ("n đếm RIÊNG từng nhóm (lọc HD Final)", hd_fin, kq, y_ab)):
        sau = a2.noi_plt(kq_x, ri_p, y_x, hd_final=hf)
        lk = {x["Khoá B"] for x in sau["plt"]}
        ma = Counter()
        for r in ri_p:
            m = re.match(r"^(.+)-(\d{6})-No\d+$", r["Khoá B"])
            co = (m.group(1), m.group(2)) in nhom_ym
            ma[(r["Nhóm"], "khớp khoá" if r["Khoá B"] in lk else ("có nhóm, n ⛔ khớp" if co else "⛔ có nhóm Payee-tháng"))] += 1
        in_canh(f"[A2-08·A3 LÝ TƯỞNG] {ten}: liên kết {len(sau['plt'])} / MID 3 {len(ri_p)} · lệch Payee "
                f"{sum(1 for x in sau['plt'] if x['co_lech_payee'] == 'TRUE')}")
        for nh in NHOM_MID3:
            in_canh(f"  {nh}: " + " · ".join(f"{k[1]} {v}" for k, v in sorted(ma.items()) if k[0] == nh))


# ───────────────────────────── đo ─────────────────────────────
def loi_15_hang(hang_nguon: list[list[Any]]) -> list[bool]:
    """AS-IS `#N/A`/lỗi ở CẢ 15 cột H…V (đúng chú thích hợp đồng), ⛔ chỉ cột H — MỘT bản khai (WO-463 S2: A4-12 nhận danh sách này, ⛔ định nghĩa song song)."""
    return [all(_chu(h[p]) == "ERR" for p in range(7, 22) if p < len(h)) and len(h) > 21 for h in hang_nguon]


def dong_as_is_truot(kq_l1: list[dict], loi_15: list[bool], trong_ky: list[int]) -> list[str]:
    """`khoa_ghep` của dòng THUỘC kỳ mà AS-IS lỗi ở cả 15 cột H…V VÀ FLS ghép được (ô `N` = `ID PMLine` có giá trị) ⇒ mã `A2-02_AS_IS_TRUOT`."""
    return [kq_l1[i]["khoa_ghep"] for i in trong_ky if loi_15[i] and kq_l1[i]["N"] is not None]


def ghi_as_is_truot(duong: str, ky: str, khoa: list[str]) -> None:
    """Tệp trung gian cho `tools/chay_4a.py --as-is-truot`: `{ky, n, khoa_ghep}` (`n` = mong, số của CHÍNH lượt đo). Mang khoá ghép ⇒ chmod 600, ⛔ commit, xoá sau dùng."""
    fd = os.open(duong, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"ky": ky, "n": len(khoa), "khoa_ghep": sorted(khoa)}, f, ensure_ascii=False)


def do(ky: str, h1000: bool = False, plt: bool = False, mong_ghi_de: dict[str, int] | None = None, ghi_truot: str | None = None) -> int:
    from fls.agent import a2_itl_raw as a2
    from fls.agent import hop_dong_4a as hd
    from fls.canon.o_loi import la_o_loi
    from fls.canon.spec import CANON_COLS
    from fls.adapters.pm_join import PM_COT_RIENG_TU

    s = _phien()
    mong = dict(MONG_HANG_THO)
    mong.update(mong_ghi_de or {})
    try:
        in_canh(f"[ĐO] kỳ {ky} · sổ RAW · bản thô CHỈ ở bộ nhớ (⛔ ghi đĩa)")
        l1 = _doc(s, f"'{TAB_L1}'!A3:AL")
        pm_v = _doc(s, f"'{TAB_PM}'!A2:AC")
        pe_v = _doc(s, f"'{TAB_PE}'!A2:Z")
        pi_v = _doc(s, f"'{TAB_PI}'!A2:Z")
        ten_mm = [t for t in ("Mapping Master", "[Importrange]Mapping Master") if t]
        mm_v = None
        for t in ten_mm:
            try:
                mm_v = _doc(s, f"'{t}'!A4:B")
                in_canh(f"[ĐỌC] Mapping Master = tab '{t}'")
                break
            except RuntimeError:
                continue
        if mm_v is None:
            in_canh("[ĐỎ] ⛔ đọc được tab Mapping Master")
            return 2
        in_canh(f"[ĐỌC] hàng thô: L1 {len(l1)} · PM {len(pm_v)} · PE {len(pe_v)} · PI {len(pi_v)} · MM {len(mm_v)}")
        if not cong_mong({"L1": len(l1), "PM": len(pm_v), "PE": len(pe_v), "PI": len(pi_v), "MM": len(mm_v)}, mong):
            return 2

        # — RI —
        cam = frozenset(" ".join(x.split()) for x in PM_COT_RIENG_TU)
        p100, thieu_pm = _bang(pm_v, 1, hd.RI_P100, cam)
        pe, thieu_pe = _bang(pe_v, 1, hd.RI_PE)
        pi, thieu_pi = _bang(pi_v, 1, hd.RI_PI)
        for r in pi:                                       # RI là ISO (A1-05c); Sheets trả số seri
            for c in hd.RI_PI[3:5]:
                r[c] = _ngay_chu(r[c]) or ""
        for ten, th in (("PM", thieu_pm), ("PE", thieu_pe), ("PI", thieu_pi)):
            in_canh(f"[CỘT] {ten} thiếu {len(th)} tên cột RI" + (": " + " · ".join(th) if th else ""))
        mm = {" ".join(str(r[0]).split()): _chu(r[1]) for r in mm_v if len(r) > 1 and _chu(r[0]) not in (None, "ERR") and _chu(r[1]) not in (None, "ERR")}
        in_canh(f"[MM] {len(mm)} Source có LE")

        bank, hang_nguon, bo = [], [], Counter()
        for i, h in enumerate(l1[2:], start=0):           # hàng 3 = tiêu đề · hàng 4 = phụ · dữ liệu từ hàng 5 = l1[2]
            h = list(h) + [None] * (38 - len(h))
            ng = _ngay(h[0])
            if ng is None:
                bo["ngày không phải số"] += 1
                continue
            if any(isinstance(h[j], str) and la_o_loi(h[j]) for j in range(7)):
                bo["ô lỗi ở A:G"] += 1
                continue
            no, co = _chu(h[4]) or "0", _chu(h[5]) or "0"
            bank.append({"Ngày chứng từ": ng, "Số chứng từ": _chu(h[1]) or "", "Diễn giải": "", "Đơn vị tiền tệ": _chu(h[3]) or "",
                         "PS Nợ": no, "PS Có": co, "Tài khoản": _chu(h[6]) or "", "Mã TK": "", "Sổ": "112", "Num": ""})
            hang_nguon.append(h)
        in_canh(f"[RI] bank {len(bank)} dòng · bỏ {sum(bo.values())} " + " · ".join(f"{k} {v}" for k, v in sorted(bo.items())))
        ngay = [b["Ngày chứng từ"] for b in bank]
        if ngay != sorted(ngay):
            in_canh("[ĐỎ] L1 ⛔ xếp theo ngày — ⛔ so theo vị trí được")
            return 2

        ri_h = _doc_h1000(s) if h1000 else []
        ri_p = _doc_plt(s) if plt else []
        lai = {}
        if h1000:
            lai["H1000"] = len(ri_h)
        if plt:
            lai["MID3"] = len(ri_p)
            for nh in NHOM_MID3:
                lai[f"MID3_{nh}"] = sum(1 for r in ri_p if r["Nhóm"] == nh)
        if lai and not cong_mong(lai, mong):
            return 2
        kq, khac = a2.dung_itl_raw_chi_tiet({"bank": bank, "p100": p100, "pe": pe, "pi": pi, "h1000": ri_h, "plt": ri_p}, mm, ky)
        d = kq["dem"]
        in_canh(f"[A2] dòng L1 {d['so_dong_l1']} · hình(dòng bank) " + " ".join(f"{k}{v}" for k, v in d["dong_theo_hinh"].items())
                + f" · không mã {d['khong_co_ma']} · không thấy PM {d['khong_thay_ma_pm']}")
        in_canh(f"[A2] luật ĐỎ: " + " · ".join(f"{k} {v}" for k, v in d["luat"].items()))

        if h1000:
            _tom_tat_h1000(kq, ri_h, a2)
        if plt:
            _tom_tat_plt(kq, ri_p)
            _tom_tat_plt_sau_a3(a2, kq, ri_p)
        # — so từng ô —
        ma_khoa: dict[str, list[str]] = defaultdict(list)           # khoa_ghep → mã `MA_KHAC_AS_IS` (A2-01 ⛔ tính: khoá, ⛔ ô)
        for ma, ks in kq["khac_as_is"].items():
            if ma != "A2-01_KHOA":
                for k in ks:
                    ma_khoa[k].append(ma)
        # `A2-02_AS_IS_TRUOT` = AS-IS `#N/A`/lỗi ở CẢ 15 cột H…V (đúng chú thích hợp đồng), ⛔ chỉ cột H
        loi_15 = loi_15_hang(hang_nguon)
        trong_ky = [i for i, n in enumerate(ngay) if n.startswith(ky)]
        truot = dong_as_is_truot(kq["l1"], loi_15, trong_ky)
        in_canh(f"[AS-IS-TRƯỢT] kỳ {ky}: {len(truot)} dòng (AS-IS lỗi cả 15 cột H…V ∧ FLS có ID PMLine) / {len(trong_ky)} dòng kỳ "
                f"· mẫu số: AS-IS lỗi cả 15 cột {sum(loi_15[i] for i in trong_ky)} · FLS có ID PMLine {sum(kq['l1'][i]['N'] is not None for i in trong_ky)}")   # Đ3: 0 ⇒ nói mẫu số
        if ghi_truot:
            ghi_as_is_truot(ghi_truot, ky, truot)
            in_canh(f"[GHI] danh sách AS-IS trượt {len(truot)} khoá → tệp 600 (⛔ commit)")
        in_canh(f"[KỲ] {len(trong_ky)} dòng L1 thuộc {ky} / {len(ngay)} dòng")
        if not trong_ky:
            in_canh("[ĐỎ] kỳ rỗng — ⛔ đo được (Đ3)")
            return 2
        in_canh("[BẢNG] cột | mẫu số=AS-IS có giá trị | khớp | lệch CÓ TÊN | lệch CHƯA GIẢI THÍCH   (đếm Ô, dòng thuộc kỳ)")
        tong = Counter()
        ten_tong: Counter = Counter()
        for pos in range(7, 38):
            c = CANON_COLS[pos].letter
            kh = ct = cg = ms = 0
            tn: Counter = Counter()
            kieu: Counter = Counter()
            for i in trong_ky:
                a = _chu(hang_nguon[i][pos]) if pos < len(hang_nguon[i]) else None
                if c in ("AB", "AC"):
                    a = _ngay_chu(a)
                m = kq["l1"][i][c]
                if c == "AL":                                      # AL = ROW() − ROW(AG5) + 1 ⇒ ⛔ so giá trị (A2-01), chỉ so CÓ/KHÔNG
                    a = "x" if a not in (None, "ERR") else None
                    m = "x" if m is not None else None
                ms += a not in (None, "ERR")
                ok = (m is None) if a in (None, "ERR") else (m == a)
                if ok:
                    kh += 1
                    continue
                k = kq["l1"][i]["khoa_ghep"]
                ten = None
                if c in ("W", "X"):
                    ten = "A2-05:W-X"
                else:
                    ten = next((mm_ for mm_ in ma_khoa.get(k, []) if c in COT_CUA_MA.get(mm_, ())), None)
                    if ten is None and m is not None and kq["l1"][i]["N"] is not None and loi_15[i]:
                        ten = "A2-02_AS_IS_TRUOT"      # FLS ghép hình A đúng khoá, AS-IS `#N/A` (nguyên nhân [Unverified]) — A2 ⛔ biết AS-IS nên chỉ công cụ đo gán mã
                if ten:
                    ct += 1
                    tn[ten] += 1
                else:
                    cg += 1
                    kieu[("AS-IS " + ("rỗng" if a is None else "lỗi" if a == "ERR" else "có") + " / FLS " + ("rỗng" if m is None else "có"))] += 1
            tong.update(kho=kh, ten=ct, chua=cg)
            ten_tong.update(tn)
            in_canh(f"  {c:>2} | {ms:>5} | {kh:>5} | {ct:>5} | {cg:>5}" + ("  · " + ", ".join(f"{k} {v}" for k, v in sorted(tn.items())) if tn else "")
                    + ("  · CHƯA GIẢI THÍCH: " + ", ".join(f"{k} {v}" for k, v in sorted(kieu.items())) if kieu else ""))
        in_canh(f"[TỔNG] {tong['kho'] + tong['ten'] + tong['chua']} ô = khớp {tong['kho']} + lệch có tên {tong['ten']} + lệch chưa giải thích {tong['chua']}")
        in_canh("[TÊN] " + " · ".join(f"{k} {v}" for k, v in sorted(ten_tong.items())))
        return 0
    finally:
        in_canh("[RAM] bản thô chỉ ở bộ nhớ — ⛔ có tệp để xoá")


def _tom_tat_h1000(kq: dict, ri_h: list[dict[str, str]], a2) -> None:
    """Số đếm A2-07 trên dữ liệu thật (⛔ giá trị). Mỗi số NÓI NÓ ĐẾM GÌ (Đ4)."""
    d = kq["dem"]
    tong = [r for r in ri_h if a2._la_dong_tong(r["Budget Code (HDCode)"] or None)]
    so_ct_tong = {a2.canon_ref(r["Số chứng từ"]) for r in tong if a2.canon_ref(r["Số chứng từ"])}
    hd_tong = Counter((r["Budget Code (HDCode)"].split("|")[0].strip() or "(rỗng)") for r in tong)
    in_canh(f"[H1000] dòng RI {len(ri_h)} · dòng TỔNG theo tiền tố HD {len(tong)} ({', '.join(f'{k} {v}' for k, v in sorted(hd_tong.items()))}) "
            f"· Số CT khác nhau có dòng tổng {len(so_ct_tong)}")
    cho = Counter(x["ly_do"] for x in kq["hang_cho"] if x["ly_do"] in ("H1000_SIGMA", "CHO_NGUOI"))
    gan = sum(1 for n in kq["l1_nguon"] if n["S"] == "H1000")
    in_canh(f"[A2-07] Số CT có dòng tổng khớp Σ (đếm Số CT): {d['h1000_dong_tong_khop']}")
    in_canh(f"[A2-07] dòng bank hàng chờ: H1000_SIGMA {cho['H1000_SIGMA']} · CHO_NGUOI {cho['CHO_NGUOI']} (đếm dòng bank)")
    in_canh(f"[A2-07] dòng bank được gán HD từ H1000 {gan} · chi tiết phân bổ ra file 2/2: {len(kq['h1000'])} dòng H1000")
    in_canh(f"[A2-07] H1000 ⛔ Số CT {d['h1000_khong_so_ct']} dòng · Số CT H1000 ⛔ có ở bank {d['h1000_khong_co_bank']} · xung đột với PM "
            f"{d['h1000_xung_dot_pm']} dòng bank")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--liet-ke-tab", action="store_true")
    ap.add_argument("--ky", default="2026-09")
    ap.add_argument("--h1000", action="store_true", help="đọc thêm 6 tab `1.3 Ledger` của sổ H1000 (A2-07)")
    ap.add_argument("--plt", action="store_true", help="đọc thêm 4 tab MID 3 của sổ P&L (A2-08)")
    ap.add_argument("--ghi-as-is-truot", default=None, help="ghi danh sách dòng `A2-02_AS_IS_TRUOT` của kỳ (JSON 600) cho `chay_4a --as-is-truot`")
    ap.add_argument("--mong", default="", help="ghi đè `mong` số hàng thô, vd `L1=14300,PM=3920` (chỉ sau khi xem đổi là chính đáng)")
    a = ap.parse_args()
    if a.liet_ke_tab:
        liet_ke_tab(_phien())
        return 0
    ghi_de = {k: int(v) for k, v in (x.split('=') for x in a.mong.split(',') if x)}
    return do(a.ky, a.h1000, a.plt, ghi_de, a.ghi_as_is_truot)


if __name__ == "__main__":
    sys.exit(main())
