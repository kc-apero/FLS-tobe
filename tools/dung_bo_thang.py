# -*- coding: utf-8 -*-
"""Dựng BỘ THỬ THEO THÁNG từ dữ liệu quá khứ: RI → ITL đã điều chỉnh + CCR — `WO-375` (AC-1 · AC-2 · AC-5).

    python tools/dung_bo_thang.py --doc-song [--thang 2025-03 2026-08 …]  # đọc SA CHỈ-ĐỌC → bộ NGOÀI repo + bản khai
    python tools/dung_bo_thang.py --tu-tep THO.json [--thang …]            # dựng lại từ bản thô đã đọc (⛔ đọc sheet)
    python tools/dung_bo_thang.py --kiem                                   # đọc lại bộ + bản khai, exit 0 ⇔ vân tay khớp

⭐ BA NGUỒN *(lời chủ 29/11: "đã có RI và ITL adjust và CCR tương ứng với RI đó")* — đo sống 29/11 trước khi viết (Đ1):
   · **RI** = `ITL … 1/2 (RAW)` ▸ `Transaction Mapping L1` *(= `fls.oracle.nguon.BAN_SAO_RAW`, hàng 3 tên cột, dữ liệu
     từ hàng 5)* + `[Importrange]PM_Unpivot` *(CHIẾU 14 vị trí `PM_TIEU_DE_MONG_DOI` trước khi chạm đĩa — như
     `tools/doc_bo_ba_hd1.py:chieu_pm`)*. L1 mang cột VLOOKUP AS-IS H · N · S · T · Y · AB · AC · AD *(= Classifying 7
     khối: `BA-05` §DD-I04 hàng 5 "cột ITL Ledge lấy cột nào của L1")* — đó là phía MÁY, ⛔ phía người.
   · **ITL đã điều chỉnh** = `ITL … 2/2 (ADJUSTED)` ▸ `ITL Ledge` *(hàng 7·8 tên, dữ liệu hàng 10)*: ĐÁP ÁN = ô `Final`
     của 7 khối *(`R:AT`, khuôn Classifying · Manual · MID · Final)*. ⛔ Classifying/Manual/MID của sổ vào bộ.
   · **CCR** = `A-CCR_V2_Working` ▸ `Bank Transactions` + `Cash Ledger Transactions` *(giao dịch đổ vào CCR)* + `2. CCR`
     hàng `DIF = Treasury - Accounting` *(trọng tài số dư NGÀY — `tools/do_trong_tai.py`)*.
⭐ KHOÁ GHÉP *(đo, ⛔ đoán — số đếm lượt 29/11 ở `BG-376` §AC-1)*:
   · RI ↔ ITL = `_bo_ba_hd1.khoa_ghep` *(sha256 của Số CT · PS Nợ · PS Có · TK · tiền tệ đã chuẩn hoá)* + thứ tự trùng
     *(`do_voi_so_luong.ghep_theo_khoa` — ⛔ đường thứ hai)*.
   · RI ↔ CCR giao dịch = (ngày · tiền tệ · PS Nợ ≡ `Debit` · PS Có ≡ `Credit`) đếm bội. ⚠ ĐO 29/11: khoá có
     `Reference number` ↔ `Số chứng từ` mất dòng *(10.732 < 10.765)*, đảo Nợ/Có gần như 0 *(109)* ⇒ chiều Nợ≡Debit.
   · RI ↔ CCR số dư = NGÀY *(cột ngày hàng 5 của `2. CCR`)*. ⛔ dòng-dòng: `2. CCR` là ma trận tài khoản × ngày.
⭐ Hàng `DIF` tìm theo NHÃN, ⛔ theo số hàng: `do_trong_tai.py` ghi `226` *(07/09)*, đo 29/11 là **236** — lưới đã dời.
⭐ Cột ngày `2. CCR` dựng SẴN tới tương lai và công thức chuyển tiếp ⇒ ô nào cũng "có số" *(bẫy `do_trong_tai` ⓷)*:
   cắt ở NGÀY SỐNG CUỐI = ngày mới nhất có giao dịch ở `Bank Transactions` ∪ `Cash Ledger Transactions`.

⛔⛔ RIÊNG TƯ (`CLAUDE.md`): bản thô chỉ ở `--tho` *(mặc định `/tmp/wo375`, dir 700 · tệp 600, xoá cuối lượt)*; bộ chỉ ở
   `$FLS_BO_THANG` *(dir 700 · tệp 600, ⛔ trong repo — đòi tuyệt đối, ⛔ nằm dưới gốc repo)*. ⛔ đọc `Diễn giải` (L1 C ·
   sổ C · CCR B), ⛔ cột tài khoản `E` của `2. CCR`. Repo CHỈ có bản khai `docs/ITL/05_FleetEval/bo_thang/KHAI_BO_THANG.json`
   — tháng · số đếm · vân tay · tên nguồn. Mọi dòng in = TÊN cột hay SỐ ĐẾM.
⭐ Chạy lại ⛔ nhân đôi: một tháng = MỘT tệp `<tháng>.json`; vân tay bằng ⇒ ⛔ ghi. Nguồn đổi ⇒ vân tay đổi ⇒ ĐỎ CÓ TÊN
   *(⛔ ghi đè)* trừ khi `--dong-bang-lai <tháng>`; kỳ ĐANG MỞ *(≥ tháng đọc)* mang nhãn `chua_chot` và được dựng lại.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
import time
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

from fls.adapters.pm_join import canon_ref  # noqa: E402
from fls.adapters.sao_ke import KHUON_RA  # noqa: E402
from fls.canon.o_loi import la_o_loi  # noqa: E402
from tools.khuon_dong_bang import _bo_ba_hd1 as BB  # noqa: E402

BIEN = "FLS_BO_THANG"
SID_RAW = "1md85t5too5drScNYlqsLALqFkWjwYZm7tE8H1p91_4E"     # = fls.oracle.nguon.BAN_SAO_RAW
SID_ADJ = "1r4WemIbazqYQLtin6FbUn3VghIi3WiskjhAtMGk1yXA"     # = fls.oracle.nguon.SO_GOC_ADJUSTED
SID_CCR = "1ycMOKKZg5rraLAYW-HuZDp9k3RPzr0H-iyPs_0IKL5Q"     # A-CCR_V2_Working — = tools/doc_bo_ba_hd1.py:CCR
TAB_L1, TAB_PM, TAB_SO = "Transaction Mapping L1", "[Importrange]PM_Unpivot", "ITL Ledge"
TAB_BT, TAB_CL, TAB_CCR = "Bank Transactions", "Cash Ledger Transactions", "2. CCR"
NGUON_KHAI = {
    "ri": {"workbook": "ITL I Input Transaction Ledger File 1/2 (RAW)", "tab": [TAB_L1, TAB_PM], "sid": SID_RAW},
    "itl_adj": {"workbook": "ITL I Input Transaction Ledger File 2/2 (ADJUSTED)", "tab": [TAB_SO], "sid": SID_ADJ},
    "ccr": {"workbook": "A-CCR_V2_Working", "tab": [TAB_BT, TAB_CL, TAB_CCR], "sid": SID_CCR},
}
L1_DONG1, PM_DONG1, SO_DONG1, CCR_GD_DONG1, CCR_HANG_NGAY = 5, 3, 10, 3, 5
EPOCH = dt.date(1899, 12, 30)
TEP_KHAI = GOC / "docs" / "ITL" / "05_FleetEval" / "bo_thang" / "KHAI_BO_THANG.json"
KHOI = ("hd", "pay_type", "cdt1", "svc_start", "svc_end", "id_payee", "invoice")
#: tên cột KHỐI — CÙNG chữ ở L1 hàng 3 và ở sổ hàng 7 *(BA-05 §DD-I04)*.
TEN_KHOI = {"hd": "Budget Code (HDCode)", "pay_type": "Loại giao dịch (Payment Type)", "cdt1": "Chủ dự toán (CDT1)",
            "svc_start": "Thời điểm bắt đầu sử dụng dịch vụ", "svc_end": "Thời điểm kết thúc sử dụng dịch vụ",
            "id_payee": "Mã đối tác (ID Payee)", "invoice": "File đính kèm: Hóa đơn"}
#: vị trí 0-based ở L1 *(đo 29/11, hàng 3)*: Classifying AS-IS của 7 khối + `ID PMLine`.
L1_VT_KHOI = {"pay_type": 7, "hd": 18, "cdt1": 19, "id_payee": 24, "svc_start": 27, "svc_end": 28, "invoice": 29}
L1_TEN = {0: "Ngày chứng từ", 1: "Số chứng từ", 3: "Đơn vị tiền tệ", 4: "PS Nợ", 5: "PS Có", 6: "Tài khoản",
          13: "ID PMLine", **{v: TEN_KHOI[k] for k, v in L1_VT_KHOI.items()}}
#: lưới `R:AT` của sổ *(R = 0)*: khối j chiếm 1+4j … 4+4j = Classifying · Manual input · MID · Final.
SO_VT_FINAL = {k: 1 + 4 * j + 3 for j, k in enumerate(KHOI)}
#: 7 tên cột đầu của `Bank Transactions` / `Cash Ledger Transactions` *(A-CCR)* = CHÍNH khuôn ra của sao kê
#: `fls.adapters.sao_ke.KHUON_RA[:7]` — ⛔ chép bản khai (bài `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` canh).
CCR_TIEU_DE = KHUON_RA[:7]
NHAN_DIF = "DIF = Treasury - Accounting"
DUNG_SAI_DIF = 1000.0                     # `QĐ-ITL-57` — CÙNG thước với `do_trong_tai.DUNG_SAI`
PHAM_VI_DOC = ["https://www.googleapis.com/auth/spreadsheets.readonly"]   # ⛔ chỉ đọc (QĐ-ITL-34)


class LoiBo(RuntimeError):
    """Lỗi có TÊN của bộ tháng (⛔ giá trị ô trong lời)."""


# ───────────────────────────── đọc nguồn (SA chỉ-đọc) ─────────────────────────────
def _phien():
    """Quyền đọc: CÙNG thứ tự với `dung_be_giu_rieng.cach_xac_thuc` (`FLS_SHEETS_TOKEN` · `FLS_SHEETS_SA_JSON_TEP` ·
    `FLS_GSHEETS_SA_JSON(_B64)`) — gọi thẳng hàm ấy, ⛔ chép luật."""
    import dung_be_giu_rieng as dbr
    return dbr._phien()


def _lay(s, sid: str, vung: str, lan: int = 5) -> list[list]:
    u = f"https://sheets.googleapis.com/v4/spreadsheets/{sid}/values/{urllib.parse.quote(vung)}"
    loi = "?"
    for t in range(1, lan + 1):
        try:
            r = s.get(u, params={"valueRenderOption": "UNFORMATTED_VALUE", "dateTimeRenderOption": "SERIAL_NUMBER"},
                      timeout=240)
            if r.status_code == 200:
                return r.json().get("values", [])
            loi = f"HTTP {r.status_code}"
        except Exception as e:                       # noqa: BLE001 — mạng/hết giờ: thử lại
            loi = type(e).__name__
        time.sleep(4 * t)
    raise LoiBo(f"⛔ không đọc được `{vung[:48]}` sau {lan} lần: {loi}")


def _luoi(s, sid: str) -> dict[str, tuple[int, int]]:
    u = f"https://sheets.googleapis.com/v4/spreadsheets/{sid}"
    r = s.get(u, params={"fields": "properties.title,sheets.properties(title,gridProperties)"}, timeout=120)
    if r.status_code != 200:
        raise LoiBo(f"⛔ đọc lưới `{sid[:6]}…`: HTTP {r.status_code}")
    d = r.json()
    return {"__ten__": d["properties"]["title"],
            **{t["properties"]["title"]: (t["properties"]["gridProperties"].get("rowCount", 0),
                                          t["properties"]["gridProperties"].get("columnCount", 0))
               for t in d["sheets"]}}


def chu_cot(i: int) -> str:
    """0 → A · 25 → Z · 26 → AA (= `do_chenh_lech.chu_cot`)."""
    s, i = "", i + 1
    while i:
        i, d = divmod(i - 1, 26)
        s = chr(65 + d) + s
    return s


def _theo_lat(s, sid: str, tab: str, a: str, b: str, dau: int, cuoi: int, lat: int = 2500) -> list[list]:
    """Đọc `a{dau}:b{cuoi}` theo lát; ĐỆM hàng rỗng cuối lát *(API cắt hàng cuối rỗng ⇒ lệch số hàng IM LẶNG)*."""
    hang: list[list] = []
    for lo in range(dau, cuoi + 1, lat):
        hi = min(lo + lat - 1, cuoi)
        v = _lay(s, sid, f"'{tab}'!{a}{lo}:{b}{hi}")
        hang += v + [[] for _ in range(hi - lo + 1 - len(v))]
    return hang


def doc_nguon_song(luu=None) -> dict[str, Any]:
    """MỘT lượt đọc CHỈ-ĐỌC ba workbook → bản thô. ⛔ in giá trị; ⛔ đọc cột Diễn giải / số tài khoản."""
    import doc_bo_ba_hd1 as hd1
    s = _phien()
    th: dict[str, Any] = {"ngay_doc": dt.date.today().isoformat(), "doc_luc": {}}
    g_raw, g_adj, g_ccr = _luoi(s, SID_RAW), _luoi(s, SID_ADJ), _luoi(s, SID_CCR)
    th["ten_workbook"] = {"ri": g_raw["__ten__"], "itl_adj": g_adj["__ten__"], "ccr": g_ccr["__ten__"]}
    n_l1, n_pm, n_so = g_raw[TAB_L1][0], g_raw[TAB_PM][0], g_adj[TAB_SO][0]
    th["l1"] = {"td": (_lay(s, SID_RAW, f"'{TAB_L1}'!A3:AD3") or [[]])[0],
                "AB": _theo_lat(s, SID_RAW, TAB_L1, "A", "B", L1_DONG1, n_l1),
                "DAD": _theo_lat(s, SID_RAW, TAB_L1, "D", "AD", L1_DONG1, n_l1)}       # ⛔ C (Diễn giải)
    th["doc_luc"]["ri_l1"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    td_pm = (_lay(s, SID_RAW, f"'{TAB_PM}'!A2:AC2") or [[]])[0]
    tdc, pmc = hd1.chieu_pm(td_pm, _theo_lat(s, SID_RAW, TAB_PM, "A", "AC", PM_DONG1, n_pm))
    th["pm"] = {"td": tdc, "values": pmc}
    th["doc_luc"]["ri_pm"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    if luu:
        luu(th)
    th["so"] = {"td": _lay(s, SID_ADJ, f"'{TAB_SO}'!A7:AT8"),
                "AB": _theo_lat(s, SID_ADJ, TAB_SO, "A", "B", SO_DONG1, n_so),
                "DG": _theo_lat(s, SID_ADJ, TAB_SO, "D", "G", SO_DONG1, n_so),               # ⛔ C
                "RAT": _theo_lat(s, SID_ADJ, TAB_SO, "R", "AT", SO_DONG1, n_so, 1500)}
    th["doc_luc"]["itl_adj"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    if luu:
        luu(th)
    ccr: dict[str, Any] = {}
    for k, tab in (("bt", TAB_BT), ("cl", TAB_CL)):
        n = g_ccr[tab][0]
        ccr[k] = {"td": (_lay(s, SID_CCR, f"'{tab}'!A2:G2") or [[]])[0],
                  "A": _theo_lat(s, SID_CCR, tab, "A", "A", CCR_GD_DONG1, n),
                  "CG": _theo_lat(s, SID_CCR, tab, "C", "G", CCR_GD_DONG1, n)}          # ⛔ B (Description)
    nh, nc = g_ccr[TAB_CCR]
    cuoi = chu_cot(nc - 1)
    ccr["nhan"] = [(a + [None] * 4)[:4] + [None] + f for a, f in zip(
        _theo_lat(s, SID_CCR, TAB_CCR, "A", "D", 1, nh), _theo_lat(s, SID_CCR, TAB_CCR, "F", "J", 1, nh))]  # ⛔ E
    hang_dif = tim_hang_dif(ccr["nhan"])
    ccr["hang_dif"] = hang_dif
    ccr["ngay"] = (_lay(s, SID_CCR, f"'{TAB_CCR}'!K{CCR_HANG_NGAY}:{cuoi}{CCR_HANG_NGAY}") or [[]])[0]
    ccr["dif"] = (_lay(s, SID_CCR, f"'{TAB_CCR}'!K{hang_dif}:{cuoi}{hang_dif}") or [[]])[0]
    ccr["nhan"] = [[x if (isinstance(x, str) and x.strip() == NHAN_DIF) else None for x in h] for h in ccr["nhan"]]
    th["ccr"] = ccr
    th["doc_luc"]["ccr"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    return th


def tim_hang_dif(nhan: list[list]) -> int:
    """Số hàng sheet (1-based) mang nhãn `DIF = Treasury - Accounting`. ĐÚNG MỘT hàng — 0 hay ≥ 2 ⇒ ĐỎ (Đ5)."""
    hang = [i + 1 for i, h in enumerate(nhan) if any(isinstance(x, str) and x.strip() == NHAN_DIF for x in h)]
    if len(hang) != 1:
        raise LoiBo(f"`{TAB_CCR}`: nhãn `{NHAN_DIF}` khớp {len(hang)} hàng (mong 1) ⇒ ⛔ đo được DIF")
    return hang[0]


# ───────────────────────────── phần THUẦN ─────────────────────────────
def _ngay(v: Any) -> dt.date | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return EPOCH + dt.timedelta(days=int(v))


def _thang(d: dt.date) -> str:
    return f"{d.year}-{d.month:02d}"


def _o(v: Any) -> str | None:
    """Ô thô → chữ chính tắc (`_bo_ba_hd1.o_chu`); bool ⇒ chữ `TRUE`/`FALSE` *(ô kiểm của Sheets — ⛔ nổ cả lượt)*."""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    return BB.o_chu(v)


def _tien(v: Any) -> str:
    """PS Nợ/Có · Debit/Credit → chữ số (`_bo_ba_hd1._tien`); ô ⛔ phải số ⇒ `LOI` *(ĐẾM được, ⛔ nổ cả lượt)*."""
    try:
        return BB._tien(v)
    except ValueError:
        return "LOI"


def van_tay(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


def kiem_tieu_de(th: dict) -> list[str]:
    """Đ5: tên cột lệch mong ⇒ ĐỎ CÓ TÊN (⛔ đọc lệch cột rồi 'xanh'). Lời lỗi chỉ mang TÊN mong."""
    loi: list[str] = []
    td = (th.get("l1") or {}).get("td") or []
    for i, ten in L1_TEN.items():
        if i >= len(td) or str(td[i]).strip() != ten:
            loi.append(f"L1 hàng 3 cột {chu_cot(i)}: mong `{ten}`")
    so = (th.get("so") or {}).get("td") or [[], []]
    h7, h8 = (so + [[], []])[0], (so + [[], []])[1]
    for i, ten in enumerate(("Ngày chứng từ", "Số chứng từ", None, "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản")):
        if ten and (i >= len(h7) or str(h7[i]).strip() != ten):
            loi.append(f"sổ hàng 7 cột {chu_cot(i)}: mong `{ten}`")
    for j, k in enumerate(KHOI):
        vt = 17 + SO_VT_FINAL[k]
        if vt >= len(h8) or str(h8[vt]).strip() != "Final":
            loi.append(f"sổ hàng 8 cột {chu_cot(vt)}: mong `Final` (khối {k})")
        khoi7 = {str(x).strip() for x in h7[17 + 1 + 4 * j: 17 + 5 + 4 * j]}
        if TEN_KHOI[k] not in khoi7:
            loi.append(f"sổ hàng 7 khối {k}: mong `{TEN_KHOI[k]}`")
    for k in ("bt", "cl"):
        t = (((th.get("ccr") or {}).get(k) or {}).get("td") or [])
        for i, ten in enumerate(CCR_TIEU_DE):
            if i >= len(t) or str(t[i]).strip() != ten:
                loi.append(f"CCR `{TAB_BT if k == 'bt' else TAB_CL}` hàng 2 cột {chu_cot(i)}: mong `{ten}`")
    try:
        from fls.adapters.pm_join import kiem_tieu_de_pm
        kiem_tieu_de_pm((th.get("pm") or {}).get("td") or [])
    except Exception as e:                           # noqa: BLE001
        loi.append(f"PM_Unpivot hàng 2: {type(e).__name__}")
    return loi


def dong_ri(th: dict) -> tuple[list[dict], int]:
    """L1 → dòng RI (hàng có ngày SỐ ở cột A). → (dòng, số hàng có A ⛔ phải ngày)."""
    ra, la = [], 0
    for i, (ab, dad) in enumerate(zip(th["l1"]["AB"], th["l1"]["DAD"])):
        a = (ab or [None])[0]
        d = _ngay(a)
        if d is None:
            la += 0 if BB.rong(a) else 1
            continue
        ab = (list(ab) + [None, None])[:2]
        h = [ab[0], ab[1], None] + (list(dad) + [None] * 27)[:27]            # vị trí 0-based = cột L1 (C bỏ trống)
        ra.append({"dong": L1_DONG1 + i, "thang": _thang(d), "ngay": d.isoformat(), "so_ct": _o(h[1]),
                   "cur": BB._tk(h[3]) or None, "no": _tien(h[4]), "co": _tien(h[5]), "tk": BB._tk(h[6]) or None,
                   "khoa": BB.khoa_ghep(h[:7]), "id_pmline": _o(h[13]),
                   "cls": {k: _o(h[v]) for k, v in L1_VT_KHOI.items()}})
    return ra, la


def dong_itl(th: dict) -> tuple[list[dict], int]:
    """Sổ ADJUSTED → dòng đáp án (ô `Final` 7 khối + khoá). ⛔ Classifying/Manual/MID."""
    ra, la = [], 0
    so = th["so"]
    for i, (ab, dg, rat) in enumerate(zip(so["AB"], so["DG"], so["RAT"])):
        a = (ab or [None])[0]
        d = _ngay(a)
        if d is None:
            la += 0 if BB.rong(a) else 1
            continue
        ab = (list(ab) + [None, None])[:2]
        h7 = [ab[0], ab[1], None] + (list(dg) + [None] * 4)[:4]
        rat = list(rat) + [None] * 29
        ra.append({"dong": SO_DONG1 + i, "thang": _thang(d), "khoa": BB.khoa_ghep(h7),
                   "final": {k: _o(rat[v]) for k, v in SO_VT_FINAL.items()}})
    return ra, la


def gd_ccr(th: dict) -> list[dict]:
    """`Bank Transactions` ∪ `Cash Ledger Transactions` → giao dịch CCR (ngày · tiền tệ · Nợ · Có · ref)."""
    ra = []
    for k in ("bt", "cl"):
        b = th["ccr"][k]
        for i, (a, cg) in enumerate(zip(b["A"], b["CG"])):
            d = _ngay((a or [None])[0])
            if d is None:
                continue
            cg = (list(cg) + [None] * 5)[:5]                                  # C D E F G
            ra.append({"tab": k, "dong": CCR_GD_DONG1 + i, "thang": _thang(d), "ngay": d.isoformat(),
                       "cur": BB._tk(cg[0]) or None, "no": _tien(cg[1]), "co": _tien(cg[2]), "ref": _o(cg[3])})
    return ra


def ngay_ccr(th: dict, gd: list[dict]) -> tuple[list[dict], str | None, int]:
    """Cột ngày `2. CCR` ⇒ [{ngày, tháng, dif}] CẮT ở ngày sống cuối. → (ngày, ngày sống cuối, số cột bị cắt)."""
    song = max((g["ngay"] for g in gd), default=None)
    ra, cat = [], 0
    dif = list(th["ccr"].get("dif") or [])
    for j, v in enumerate(th["ccr"].get("ngay") or []):
        d = _ngay(v)
        if d is None:
            continue
        if song is None or d.isoformat() > song:
            cat += 1
            continue
        x = dif[j] if j < len(dif) else None
        ra.append({"ngay": d.isoformat(), "thang": _thang(d),
                   "dif": float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else
                   ("LOI" if isinstance(x, str) and la_o_loi(x) else None)})
    return ra, song, cat


def ghep_ri_itl(ri: list[dict], itl: list[dict]) -> dict[int, int]:
    """{dòng RI: dòng sổ} — CHÍNH `do_voi_so_luong.ghep_theo_khoa` (⛔ đường thứ hai)."""
    from do_voi_so_luong import ghep_theo_khoa
    return ghep_theo_khoa([(x["dong"], x["khoa"]) for x in itl], [(x["dong"], x["khoa"]) for x in ri])


def khoa_ccr(x: dict) -> tuple:
    return (x["ngay"], x["cur"], x["no"], x["co"])


def ghep_ri_ccr(ri: list[dict], gd: list[dict]) -> tuple[int, int, int]:
    """Đếm BỘI theo (ngày · tiền tệ · Nợ · Có). → (khớp, RI thiếu CCR, CCR thừa)."""
    a, b = Counter(khoa_ccr(x) for x in ri), Counter(khoa_ccr(x) for x in gd)
    k = sum(min(c, b.get(x, 0)) for x, c in a.items())
    return k, sum(a.values()) - k, sum(b.values()) - k


def pm_dong(th: dict) -> list[dict]:
    """PM đã chiếu → dòng PM (qua CHÍNH `tools/nap_that.dung_pm`)."""
    from tools.nap_that import dung_pm
    pm = dung_pm(list(th["pm"]["td"]), [list(h) for h in th["pm"]["values"]])
    return [{"dong": x.dong_sheet, "slip": x.slip or None, "line": x.line or None,
             "tien": BB.chu_so(x.tien) if x.tien is not None else None, "cur": x.cur or None,
             "status": x.status or None, "ref_tho": _o(x.ref_tho), "hd": x.hd, "cdt1": x.cdt1} for x in pm]


def phan_tach(th: dict) -> dict[str, Any]:
    """Bản thô → mọi thứ theo tháng (dùng chung cho kiểm kê AC-1 và dựng bộ AC-2)."""
    ri, ri_la = dong_ri(th)
    itl, itl_la = dong_itl(th)
    gd = gd_ccr(th)
    ngay, song, cat = ngay_ccr(th, gd)
    return {"ri": ri, "ri_la": ri_la, "itl": itl, "itl_la": itl_la, "gd": gd, "ngay": ngay,
            "ngay_song_cuoi": song, "ccr_cot_cat": cat, "ghep": ghep_ri_itl(ri, itl), "pm": pm_dong(th)}


def kiem_ke(p: dict, thang_mo: str) -> dict[str, Any]:
    """AC-1 — bảng THÁNG × NGUỒN (số đếm, ⛔ giá trị). Mỗi số mang nhãn đếm gì ở `_nhan` (Đ4)."""
    ri_t, itl_t = defaultdict(list), defaultdict(list)
    for x in p["ri"]:
        ri_t[x["thang"]].append(x)
    for x in p["itl"]:
        itl_t[x["thang"]].append(x)
    gd_t, ng_t = defaultdict(list), defaultdict(list)
    for x in p["gd"]:
        gd_t[x["thang"]].append(x)
    for x in p["ngay"]:
        ng_t[x["thang"]].append(x)
    thang_cua_itl = {x["dong"]: x["thang"] for x in p["itl"]}
    thang_cua_ri = {x["dong"]: x["thang"] for x in p["ri"]}
    ghep_t = Counter(thang_cua_ri[r] for r, s in p["ghep"].items() if thang_cua_itl.get(s) == thang_cua_ri[r])
    lech_thang = sum(1 for r, s in p["ghep"].items() if thang_cua_itl.get(s) != thang_cua_ri[r])
    bang: dict[str, dict] = {}
    for m in sorted(set(ri_t) | set(itl_t) | set(gd_t) | set(ng_t)):
        k, ri_thieu, ccr_thua = ghep_ri_ccr(ri_t[m], gd_t[m])
        so_dif = sum(1 for x in ng_t[m] if isinstance(x["dif"], float))
        thieu = [ten for ten, co in (("RI", ri_t[m]), ("ITL đã điều chỉnh", itl_t[m]),
                                     ("CCR giao dịch", gd_t[m])) if not co]
        if so_dif == 0:
            thieu.append("CCR DIF ngày (0 cột ngày SỐ ở `2. CCR`)")
        bang[m] = {"ri": len(ri_t[m]), "itl": len(itl_t[m]),
                   "itl_o_final": sum(1 for x in itl_t[m] for v in x["final"].values() if v is not None),
                   "ccr_gd": len(gd_t[m]), "ccr_ngay": len(ng_t[m]), "ccr_ngay_dif_so": so_dif,
                   "ccr_ngay_trong_dung_sai": sum(1 for x in ng_t[m] if isinstance(x["dif"], float)
                                                  and abs(x["dif"]) <= DUNG_SAI_DIF),
                   "khoa_ri_itl": ghep_t.get(m, 0), "khoa_ri_ccr": k, "ri_thieu_ccr": ri_thieu, "ccr_thua": ccr_thua,
                   "du_ba": not thieu, "thieu": thieu, "chua_chot": m >= thang_mo}
    return {"_nhan": {
        "ri": "dòng L1 có ngày SỐ ở cột A", "itl": "dòng sổ ADJUSTED có ngày SỐ ở cột A",
        "itl_o_final": "ô Final ⛔ rỗng (7 khối × dòng sổ)", "ccr_gd": "dòng Bank Transactions + Cash Ledger Transactions",
        "ccr_ngay": "cột ngày `2. CCR` ≤ ngày sống cuối", "ccr_ngay_dif_so": "cột ngày có ô DIF là SỐ",
        "ccr_ngay_trong_dung_sai": "cột ngày |DIF| ≤ 1.000 (QĐ-ITL-57)",
        "khoa_ri_itl": "dòng RI ghép 1-1 với dòng sổ CÙNG tháng (khoa_ghep + thứ tự trùng)",
        "khoa_ri_ccr": "dòng RI khớp giao dịch CCR theo (ngày · tiền tệ · Nợ · Có), đếm bội",
        "ri_thieu_ccr": "dòng RI ⛔ có giao dịch CCR", "ccr_thua": "giao dịch CCR ⛔ có dòng RI"},
        "thang": bang, "thang_mo": thang_mo, "ngay_song_cuoi_ccr": p["ngay_song_cuoi"],
        "ccr_cot_ngay_bi_cat": p["ccr_cot_cat"], "ghep_lech_thang": lech_thang,
        "dong_ri_A_khong_phai_ngay": p["ri_la"], "dong_itl_A_khong_phai_ngay": p["itl_la"],
        "tong": {"ri": len(p["ri"]), "itl": len(p["itl"]), "ghep_ri_itl": len(p["ghep"]), "ccr_gd": len(p["gd"]),
                 "pm": len(p["pm"])}}


def dung_bo(p: dict, m: str, ngay: str, thang_mo: str) -> dict[str, Any]:
    """MỘT tháng ⇒ bộ `{dau_vao, dap_an, van_tay, ngay_dong_bang}`. `dau_vao` CHỈ phía RI; `dap_an` CHỈ sổ Final + CCR."""
    ri = [x for x in p["ri"] if x["thang"] == m]
    refs = {canon_ref(x["so_ct"] or "") for x in ri} - {None, ""}
    pm = [x for x in p["pm"] if canon_ref(x["ref_tho"] or "") in refs]
    dau_vao = {"thang": m, "khai": {"so_dong_ri": len(ri), "so_dong_pm": len(pm)}, "ri": ri, "pm": pm}
    dap_an = {"thang": m, "itl": [x for x in p["itl"] if x["thang"] == m],
              "ccr": {"gd": [x for x in p["gd"] if x["thang"] == m], "ngay": [x for x in p["ngay"] if x["thang"] == m],
                      "dung_sai_dif": DUNG_SAI_DIF}}
    return {"thang": m, "ngay_dong_bang": ngay, "chua_chot": m >= thang_mo, "nguon": NGUON_KHAI,
            "dau_vao": dau_vao, "dap_an": dap_an,
            "van_tay": {"dau_vao": van_tay(dau_vao), "dap_an": van_tay(dap_an)}}


def dong_khai(bo: dict) -> dict[str, Any]:
    """Một dòng bản khai TRONG repo — CHỈ số đếm + vân tay (AC-5)."""
    da, dv = bo["dap_an"], bo["dau_vao"]
    return {"so_dong_ri": len(dv["ri"]), "so_dong_pm": len(dv["pm"]), "so_dong_itl": len(da["itl"]),
            "so_o_final": sum(1 for x in da["itl"] for v in x["final"].values() if v is not None),
            "so_gd_ccr": len(da["ccr"]["gd"]), "so_ngay_ccr": len(da["ccr"]["ngay"]),
            "van_tay_dau_vao": bo["van_tay"]["dau_vao"], "van_tay_dap_an": bo["van_tay"]["dap_an"],
            "ngay_dong_bang": bo["ngay_dong_bang"], "chua_chot": bo["chua_chot"]}


# ───────────────────────────── lưu NGOÀI repo ─────────────────────────────
def thu_muc_bo(mt: dict[str, str] | None = None, tao: bool = True) -> Path:
    """`$FLS_BO_THANG` — tuyệt đối, ⛔ dưới gốc repo; tạo dir 700 (AC-5)."""
    mt = os.environ if mt is None else mt
    v = mt.get(BIEN)
    if not v:
        raise LoiBo(f"⛔ thiếu `{BIEN}` (thư mục bộ tháng NGOÀI repo, vd. `/tmp/fls_bo_thang`)")
    p = Path(v)
    if not p.is_absolute():
        raise LoiBo(f"`{BIEN}` phải đường TUYỆT ĐỐI")
    p = p.resolve()
    if p == GOC or GOC in p.parents:
        raise LoiBo(f"`{BIEN}` nằm TRONG repo ⇒ ⛔ (dữ liệu thật — AC-5)")
    if tao:
        p.mkdir(mode=0o700, parents=True, exist_ok=True)
        os.chmod(p, 0o700)
    return p


def ghi_600(p: Path, d: Any) -> None:
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, sort_keys=True)
    os.chmod(p, 0o600)


def nap_bo(tm: Path, m: str) -> dict:
    return json.loads((tm / f"{m}.json").read_text(encoding="utf-8"))


def ghi_cac_bo(p: dict, kk: dict, tm: Path, ngay: str, chon: list[str] | None, khai_cu: dict | None,
               dong_bang_lai: set[str]) -> tuple[dict[str, dict], list[str], list[str]]:
    """Dựng + ghi mọi tháng ĐỦ BA nguồn (∩ `chon`). → (dòng khai theo tháng, nhật ký, ĐỎ có tên).

    · tệp có sẵn cùng vân tay ⇒ ⛔ ghi (chạy lại ⛔ nhân đôi, ⛔ đổi ngày đóng băng);
    · bản khai cũ có tháng ấy mà vân tay KHÁC ⇒ ĐỎ CÓ TÊN, ⛔ ghi đè — trừ tháng `chua_chot` hay ∈ `dong_bang_lai`."""
    cu = (khai_cu or {}).get("bo") or {}
    khai, nk, do = {}, [], []
    for m, h in kk["thang"].items():
        if chon and m not in chon:
            continue
        if not h["du_ba"]:
            nk.append(f"{m}: ⛔ dựng — thiếu {', '.join(h['thieu'])}")
            continue
        bo = dung_bo(p, m, ngay, kk["thang_mo"])
        tep = tm / f"{m}.json"
        if tep.exists():
            co = nap_bo(tm, m)
            if co.get("van_tay") == bo["van_tay"]:
                khai[m] = dong_khai(co)
                nk.append(f"{m}: vân tay KHÔNG đổi ⇒ ⛔ ghi (giữ ngày đóng băng {co.get('ngay_dong_bang')})")
                continue
        c = cu.get(m)
        doi = c is not None and (c.get("van_tay_dau_vao"), c.get("van_tay_dap_an")) != (
            bo["van_tay"]["dau_vao"], bo["van_tay"]["dap_an"])
        if doi and not (bo["chua_chot"] or m in dong_bang_lai):
            ten = [x for x in ("dau_vao", "dap_an") if c.get(f"van_tay_{x}") != bo["van_tay"][x]]
            do.append(f"{m}: vân tay {'+'.join(ten)} ĐỔI so với bản khai (nguồn sửa sau đóng băng?) ⇒ ⛔ ghi đè — "
                      f"xem rồi `--dong-bang-lai {m}`")
            khai[m] = c
            continue
        ghi_600(tep, bo)
        khai[m] = dong_khai(bo)
        nk.append(f"{m}: {'ĐÓNG BĂNG LẠI' if doi else 'ghi'} · RI {khai[m]['so_dong_ri']} · sổ {khai[m]['so_dong_itl']} · "
                  f"CCR gd {khai[m]['so_gd_ccr']}" + (" · chua_chot" if bo["chua_chot"] else ""))
    return khai, nk, do


def ban_khai(kk: dict, khai: dict, th: dict) -> dict[str, Any]:
    return {"_vi_sao": "Sinh bởi tools/dung_bo_thang.py (WO-375) — CHỈ số đếm + vân tay; bộ thật ở $FLS_BO_THANG "
                       "(ngoài repo). ⛔ sửa tay.",
            "ngay_doc": th.get("ngay_doc"), "nguon": NGUON_KHAI, "ten_workbook_doc": th.get("ten_workbook"),
            "kiem_ke": kk, "bo": dict(sorted(khai.items())),
            "thieu": {m: h["thieu"] for m, h in kk["thang"].items() if not h["du_ba"]}}


def ghi_khai(d: dict, tep: Path = TEP_KHAI) -> bool:
    """Chỉ khác `ngay_doc` ⇒ ⛔ ghi (bia `AG2-R1-06`: dựng lại đúng làm cây repo bẩn một dòng ngày)."""
    cu = json.loads(tep.read_text(encoding="utf-8")) if tep.exists() else None
    if cu is not None and {**cu, "ngay_doc": None} == {**d, "ngay_doc": None}:
        return False
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return True


def kiem(tm: Path, tep: Path = TEP_KHAI) -> list[str]:
    """Bản khai ↔ bộ ngoài repo: mỗi tháng khai ⇒ tệp có, vân tay tính LẠI = khai. ⛔ đo được ⇒ ĐỎ."""
    if not tep.exists():
        return [f"⛔ có bản khai {tep.name}"]
    d = json.loads(tep.read_text(encoding="utf-8"))
    loi = []
    if not d.get("bo"):
        loi.append("bản khai 0 tháng (Đ3)")
    for m, c in (d.get("bo") or {}).items():
        if not (tm / f"{m}.json").exists():
            loi.append(f"{m}: ⛔ có tệp bộ ở ${BIEN}")
            continue
        b = nap_bo(tm, m)
        vt = (van_tay(b["dau_vao"]), van_tay(b["dap_an"]))
        if vt != (c["van_tay_dau_vao"], c["van_tay_dap_an"]):
            loi.append(f"{m}: vân tay tính lại ≠ bản khai")
    return loi


# ───────────────────────────── CLI ─────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="dung_bo_thang.py")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--doc-song", action="store_true", help="đọc SA chỉ-đọc (FLS_SHEETS_TOKEN · FLS_SHEETS_SA_JSON_TEP · "
                                                           "FLS_GSHEETS_SA_JSON(_B64))")
    g.add_argument("--tu-tep", type=Path, help="bản thô đã đọc (⛔ đọc sheet)")
    g.add_argument("--kiem", action="store_true", help="kiểm bản khai ↔ bộ ngoài repo")
    ap.add_argument("--thang", nargs="*", help="chỉ dựng các tháng này (YYYY-MM)")
    ap.add_argument("--dong-bang-lai", nargs="*", default=[], help="chấp nhận vân tay mới cho các tháng này")
    ap.add_argument("--tho", type=Path, default=Path("/tmp/wo375"), help="thư mục bản thô (700, ngoài repo)")
    ap.add_argument("--giu-tho", action="store_true")
    ap.add_argument("--khai", type=Path, default=TEP_KHAI)
    a = ap.parse_args(argv)
    try:
        tm = thu_muc_bo()
        if a.kiem:
            loi = kiem(tm, a.khai)
            print("KIỂM: " + ("ĐẠT" if not loi else "ĐỎ — " + " · ".join(loi)))
            return 0 if not loi else 1
        if a.tu_tep:
            th = json.loads(a.tu_tep.read_text(encoding="utf-8"))
        else:
            a.tho.mkdir(mode=0o700, parents=True, exist_ok=True)
            os.chmod(a.tho, 0o700)
            tho = a.tho / "nguon_bo_thang.json"
            th = doc_nguon_song(luu=lambda x: ghi_600(tho, x))
            ghi_600(tho, th)
    except LoiBo as e:
        print(str(e))
        return 2
    except RuntimeError as e:                        # thiếu quyền đọc sheet (cach_xac_thuc) — CÓ TÊN
        print(f"⛔ {e}")
        return 2
    loi = kiem_tieu_de(th)
    if loi:
        print("⛔ TIÊU ĐỀ LỆCH (Đ5): " + " · ".join(loi))
        return 1
    p = phan_tach(th)
    thang_mo = (th.get("ngay_doc") or dt.date.today().isoformat())[:7]
    kk = kiem_ke(p, thang_mo)
    print(f"KIỂM KÊ: RI {kk['tong']['ri']} · sổ {kk['tong']['itl']} · ghép RI↔sổ {kk['tong']['ghep_ri_itl']} "
          f"(lệch tháng {kk['ghep_lech_thang']}) · CCR gd {kk['tong']['ccr_gd']} · PM {kk['tong']['pm']} · "
          f"ngày sống cuối CCR {kk['ngay_song_cuoi_ccr']} (cắt {kk['ccr_cot_ngay_bi_cat']} cột tương lai)")
    for m, h in kk["thang"].items():
        print(f"  {m}: RI {h['ri']:5d} · sổ {h['itl']:5d} (ô Final {h['itl_o_final']:5d}) · khoá RI↔sổ {h['khoa_ri_itl']:5d}"
              f" · CCR gd {h['ccr_gd']:5d} khoá {h['khoa_ri_ccr']:5d} · DIF {h['ccr_ngay_trong_dung_sai']}/"
              f"{h['ccr_ngay_dif_so']}/{h['ccr_ngay']} ngày" + ("" if h["du_ba"] else f" · THIẾU: {'; '.join(h['thieu'])}")
              + (" · chua_chot" if h["chua_chot"] else ""))
    khai_cu = json.loads(a.khai.read_text(encoding="utf-8")) if a.khai.exists() else None
    khai, nk, do = ghi_cac_bo(p, kk, tm, th.get("ngay_doc") or dt.date.today().isoformat(), a.thang, khai_cu,
                              set(a.dong_bang_lai))
    if khai_cu and a.thang:                        # dựng một phần ⇒ GIỮ dòng khai các tháng khác
        khai = {**(khai_cu.get("bo") or {}), **khai}
    for x in nk:
        print("  " + x)
    print(("đã ghi " if ghi_khai(ban_khai(kk, khai, th), a.khai) else "⛔ ghi (mọi số không đổi) ")
          + str(a.khai.relative_to(GOC) if a.khai.is_relative_to(GOC) else a.khai))
    if not a.giu_tho and not a.tu_tep:
        (a.tho / "nguon_bo_thang.json").unlink(missing_ok=True)
        print("đã xoá bản thô")
    for x in do:
        print("  ⛔ " + x)
    return 1 if do else 0


if __name__ == "__main__":
    raise SystemExit(main())
