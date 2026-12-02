# -*- coding: utf-8 -*-
"""Đo A2 ↔ L1 AS-IS (sổ RAW `Transaction Mapping L1`) — MỌI cột H…AL, một tháng. `WO-449` làn 4A2 (orchestrator duyệt Q3, 02/12).

    python tools/do_a2_voi_raw.py --liet-ke-tab                 # chỉ TÊN TAB
    python tools/do_a2_voi_raw.py --ky 2026-09                  # bảng số đếm khớp/lệch theo cột

⭐ Vào: sổ RAW `1md85t…` (⛔ ADJUSTED) bằng khoá SA CHỈ-ĐỌC (`FLS_GSHEETS_SA_JSON_B64`). Dựng RI từ CHÍNH các tab của sổ:
   L1 A:G → `bank` (ngày · Số CT · tiền tệ · PS Nợ · PS Có · Source; ⛔ lấy `Diễn giải`) · `[Importrange]PM_Unpivot` → `p100`
   (⛔ `Email Address`) · `PE_Unpivot` · `PI_Unpivot` · `Mapping Master!A:B`. Chạy `dung_itl_raw_chi_tiet` trên TOÀN L1 (hình ghép
   phụ thuộc mọi dòng của một mã) rồi so từng ô của các dòng thuộc kỳ.
⛔⛔ C-04 — RIÊNG TƯ: bản thô CHỈ ở thư mục `/tmp` chmod 700 / tệp 600, XOÁ khi xong; MỌI dòng in đi qua `in_canh` (chặn chuỗi ≥ 7 chữ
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
import shutil
import stat
import sys
import tempfile
import urllib.parse
from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

SPREADSHEET_ID = "1md85t5too5drScNYlqsLALqFkWjwYZm7tE8H1p91_4E"       # = fls.oracle.nguon.BAN_SAO_RAW.spreadsheet_id (SA đọc được)
TAB_L1, TAB_PM, TAB_PE, TAB_PI = ("Transaction Mapping L1", "[Importrange]PM_Unpivot", "[Importrange]PE_Unpivot",
                                  "[Importrange]PI_Unpivot")
_SO_DAI = re.compile(r"\d{7,}")


def in_canh(*phan: Any) -> None:
    """HÀM CANH — cổng DUY NHẤT ra stdout. Chặn: ≥ 7 chữ số liền (số TK/Số CT/tiền) · `@` (email) · dòng > 160 ký tự."""
    s = " ".join(str(p) for p in phan)
    if _SO_DAI.search(s) or "@" in s or len(s) > 160:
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


# ───────────────────────────── đo ─────────────────────────────
def do(ky: str, h1000: bool = False) -> int:
    from fls.agent import a2_itl_raw as a2
    from fls.agent import hop_dong_4a as hd
    from fls.canon.o_loi import la_o_loi
    from fls.canon.spec import CANON_COLS
    from fls.adapters.pm_join import PM_COT_RIENG_TU

    s = _phien()
    tm = pathlib.Path(tempfile.mkdtemp(prefix="do_a2_", dir="/tmp"))
    os.chmod(tm, stat.S_IRWXU)
    try:
        in_canh(f"[ĐO] kỳ {ky} · sổ RAW · bản thô ở /tmp (chmod 700), xoá khi xong")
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
        for ten, v in (("l1", l1), ("pm", pm_v), ("pe", pe_v), ("pi", pi_v), ("mm", mm_v)):
            p = tm / f"{ten}.json"
            p.write_text(json.dumps(v), encoding="utf-8")
            os.chmod(p, stat.S_IRUSR | stat.S_IWUSR)
        in_canh(f"[ĐỌC] hàng thô: L1 {len(l1)} · PM {len(pm_v)} · PE {len(pe_v)} · PI {len(pi_v)} · MM {len(mm_v)}")

        # — RI —
        cam = frozenset(" ".join(x.split()) for x in PM_COT_RIENG_TU)
        p100, thieu_pm = _bang(pm_v, 1, hd.RI_P100, cam)
        pe, thieu_pe = _bang(pe_v, 1, hd.RI_PE)
        pi, thieu_pi = _bang(pi_v, 1, hd.RI_PI)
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
        kq, khac = a2.dung_itl_raw_chi_tiet({"bank": bank, "p100": p100, "pe": pe, "pi": pi, "h1000": ri_h}, mm, ky)
        d = kq["dem"]
        in_canh(f"[A2] dòng L1 {d['so_dong_l1']} · hình(dòng bank) " + " ".join(f"{k}{v}" for k, v in d["dong_theo_hinh"].items())
                + f" · không mã {d['khong_co_ma']} · không thấy PM {d['khong_thay_ma_pm']}")
        in_canh(f"[A2] luật ĐỎ: " + " · ".join(f"{k} {v}" for k, v in d["luat"].items()))

        if h1000:
            _tom_tat_h1000(kq, ri_h, a2)
        # — so từng ô —
        ly = defaultdict(set)
        for x in kq["hang_cho"]:
            ly[x["khoa_ghep"]].add(x["ly_do"])
        ten_ly = {"HINH_D": "A2-02:HINH-D", "HINH_E": "A2-02:HINH-E", "HINH_F": "A2-02:HINH-F", "B_NHIEU_HD": "A2-03:B-NHIEU-HD"}
        y2 = {k for k, c, t in khac if c == "Y" and t == "A2-04:DUONG-2-PI"}
        trong_ky = [i for i, n in enumerate(ngay) if n.startswith(ky)]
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
                elif ly.get(k):
                    ten = ten_ly[sorted(ly[k])[0]] if sorted(ly[k])[0] in ten_ly else None
                elif c == "Y" and k in y2:
                    ten = "A2-04:DUONG-2-PI"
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
        shutil.rmtree(tm, ignore_errors=True)
        in_canh(f"[XOÁ] bản thô: {'còn' if tm.exists() else 'đã xoá'}")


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
    a = ap.parse_args()
    if a.liet_ke_tab:
        liet_ke_tab(_phien())
        return 0
    return do(a.ky, a.h1000)


if __name__ == "__main__":
    sys.exit(main())
