# -*- coding: utf-8 -*-
"""Lõi CHẠY MỘT LÔ 4 HỌ CSV ⇒ ITL adjust + CCR tháng — `WO-395` (ISP v3.2.2 Step 0 · R0).

Dùng bởi `tools/chay_ri_thang.py` (lệnh duy nhất chủ chạy ở Cloud Shell).

⭐ QUYẾT ĐỊNH CHỦ 30/11 (`AP32_luong_co_ban.md` §0) mà module này THI HÀNH:
   #1 bốn họ = bank txns · FPS (= P100 = RI `PM_Unpivot`) · PLT · H1000 — chủ TỰ chuẩn bị 4 tệp CSV.
   #4 NHẬN HỌ bằng VÂN TAY TIÊU ĐỀ (⛔ tên tệp). Tệp ⛔ nhận ra ⇒ ĐỎ, nêu TÊN LUẬT (`R-NHAN-HO-0n`).
   #5 THIẾU họ/kỳ ⇒ BÁO + MƯỢN bản gần nhất TRƯỚC ĐÓ (H1000/PLT theo THÁNG · bank/FPS theo NGÀY) từ thư mục các lô
      trước (`--kho-truoc`); in đúng kỳ/tệp/vân tay đã mượn; mỗi dòng/ô dựng trên dữ liệu mượn mang cột cờ `MƯỢN`.
      ⛔ không có bản trước ⇒ ĐỎ CÓ TÊN (`R-MUON-01`), ⛔ im lặng rỗng, ⛔ 0.
   #7 bỏ cột `Email Address` VÀ `Email cấp quản lý/ liên quan PI` (mọi cột tên bắt đầu `email`) TRƯỚC khi đọc giá trị:
      bộ đọc CHỈ giữ các cột trong `LUOC_DO` ⇒ 0 byte email vào bộ nhớ lô/kho/đầu ra.
   #9 ⛔ tệp thứ 5 ⇒ EBT · EBA · DIF = `chưa đo được` (⛔ 0, ⛔ để trống).

⭐ LƯỢC ĐỒ — ĐO 30/11 bằng SA chỉ-đọc (CHỈ tên cột + số đếm; ⛔ giá trị). Đ1: lược đồ chính thức nằm ở
   `docs/ITL/02_BA/Artifacts/AP32_luong_co_ban.md` §1 (BA `WO-391`); số đếm dưới đây là bản ĐO của Dev, đã đối chiếu.
   · `bank`  = `Transaction Mapping L1`, hàng 3 = tên cột (38 cột A…AL, 36 ô tên khác rỗng). Đọc **29** cột
     (A…V · Y · AB · AC · AD · AE · AG · AL). ⛔ W·X (trùng TÊN với AB·AC — `Thời điểm …` hai lần; đường PE đo 0 %,
     `fls/oracle/nguon.py` R-ORA-07d) ⇒ tên TRÙNG ⇒ lấy lần xuất hiện CUỐI (AB·AC) · ⛔ AH…AL (`MID I DoubleCheck` =
     phần NGƯỜI). Tháng `2026-09`: **737** dòng có ngày (đo 30/11 = `BG-376` §B).
   · `p100`  = `[Importrange]PM_Unpivot`, hàng 2 = tên cột (28 tên A…AB). Đọc **15**: `Timestamp` + **14** vị trí
     `pm_join.PM_TIEU_DE_MONG_DOI` (CHÍNH hợp đồng chiếu của `doc_bo_ba_hd1.chieu_pm`). P100 là SỔ lệnh chi MỞ ⇒ dòng
     `Timestamp` ≤ cuối kỳ (lệnh lập tháng trước được chi tháng này). Đo 30/11: 3.909 hàng có Timestamp, **106** ở `2026-09`.
   · `h1000` = `1.3 Ledger NIS/INT/COM <năm>` (+ `PIT`), hàng 3 = tên (CÙNG khuôn L1, bỏ `ID Payee`). Đọc **9** cột.
     ⚠ Đo 30/11: tab 2026 có ngày `2026-10` **452** · `2026-11` **136** · PIT **0** ⇒ kỳ `2026-09` = **0 dòng** ở nguồn
     ⇒ đây là CA MƯỢN (`2026-08` nếu tệp/`--kho-truoc` có).
   · `plt`   = tệp PLT chủ tải (MID 3 hàng 7 = 30 cột; lược đồ lấy theo tệp chủ). Đọc **8** cột. ⚠ Đo 30/11: `202609` =
     **0 dòng** ở nguồn GI ⇒ CA MƯỢN.
   Khuôn ITL ADJUST = `ITL Ledge` hàng 7+8 (64 cột có tên A…BL; A–R + S…AT = **46** cột — vòng này xuất 46 + 1 cột cờ).
   Khuôn CCR = `A-CCR ▸ 2. CCR` (hàng 3 nhãn · ngày từ cột K hàng 5 · mục `EBT` (hàng 2) · `EBA` (hàng 131) · `DIF` (hàng 236)).

⭐ KHO TẠM: SQLite trong thư mục tạm 700 của lượt (mặc định — Cloud Shell ⛔ có PostgreSQL) hoặc PostgreSQL
   (`--kho pg --dsn …`) với SCHEMA RIÊNG `ri_tam_<yyyymm>_<8 hex>`, DROP cuối lượt. ⛔ kho có `public.fls_itl` ≥ 1
   dòng (kho staging / sổ thật) ⇒ ĐỎ trước khi tạo gì.
"""
from __future__ import annotations

import calendar
import csv
import datetime as dt
import hashlib
import io
import itertools
import json
import os
import re
import secrets
import sqlite3
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

GOC = Path(__file__).resolve().parents[1]
if str(GOC) not in sys.path:                    # chạy `python tools/chay_ri_thang.py` từ thư mục nào cũng nhập được `fls`
    sys.path.insert(0, str(GOC))

# ⭐ BẢN KHAI HỌ + VÂN TAY TIÊU ĐỀ sống ở MỘT chỗ — `fls/nap_csv/khai_ho.py` (WO-407 · ISP v3.2.3 N0; dữ liệu, ⛔ logic).
#    Trước đây `HO` · `TEN_HO` · `COT_CAM_CHINH` · `KEY7` · `LUAT_NHAN` khai Ở ĐÂY và `tools/sinh_lo_gia.py` giữ bản sao của tiêu đề.
#    ⛔ khai lại ở bất kỳ đâu: bài `test_CHI_MOT_BAN_KHAI_HO_…` (tests/nap_csv/test_csv_mau.py) canh danh tính đối tượng + quét `fls/` · `tools/`.
from fls.nap_csv.khai_ho import COT_CAM_CHINH, HO, KEY7, LUAT_NHAN, TEN_HO  # noqa: E402  (Cột CẤM: PM_COT_RIENG_TU + quyết chủ 30/11 #7)

THANG_RE = re.compile(r"(20[0-9]{2})-(0[1-9]|1[0-2])")
SO_HANG_TIM_TIEU_DE = 10

#: Cột ĐỌC của mỗi họ (⛔ cột khác bị bỏ NGAY khi đọc — gồm mọi cột email). Tên theo tiêu đề THẬT đã đo.
LUOC_DO: dict[str, tuple[str, ...]] = {
    "bank": (
        "Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản",
        "Loại giao dịch (Payment Type)", "ID PELine - Nội dung PE (Advance)", "ID PELine - Nội dung PE (Urgent)",
        "ID PILine - Nội dung PI", "Pháp nhân thanh toán", "ID PMSlip", "ID PMLine", "ID PESlip", "ID PELine",
        "ID PISlip", "ID PILine", "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Chủ dự toán *", "Status_Final",
        "Mã đối tác (ID Payee)", "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ",
        "File đính kèm: Hóa đơn", "File đính kèm: Khác", "LE", "No"),
    "p100": (
        "Timestamp", "ID PELine - Nội dung PE (Advance)", "ID PELine - Nội dung PE (Urgent)", "Đơn vị tiền tệ (Currency)",
        "Tổng số tiền thanh toán (Transaction Amount)", "ID PMSlip", "ID PMLine", "ID PESlip", "ID PELine", "ID PISlip",
        "ID PILine", "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Status_Final", "Reference number"),
    "h1000": ("Ngày chứng từ", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản", "Loại giao dịch (Payment Type)",
              "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "LE"),
    "plt": ("Mã đối tác (ID Payee)", "Thời điểm bắt đầu sử dụng dịch vụ", "No Transactions Per Vendor", "PE Amount",
            "PM Amount", "ITL ID", "PE Cash Date", "PM Cash Date"),
}
#: Cột KỲ của mỗi họ (thử lần lượt) + kiểu: `ngay` ∈ kỳ · `den_het` ≤ cuối kỳ (sổ mở) · `thang` cùng tháng kỳ.
COT_KY = {"bank": ("Ngày chứng từ",), "p100": ("Timestamp",), "h1000": ("Ngày chứng từ",),
          "plt": ("Thời điểm bắt đầu sử dụng dịch vụ", "PM Cash Date", "PE Cash Date")}
KIEU_KY = {"bank": "ngay", "p100": "den_het", "h1000": "thang", "plt": "thang"}
HO_NGAY = ("bank", "p100")
COT_SO = {"bank": ("PS Nợ", "PS Có"), "h1000": ("PS Nợ", "PS Có")}
#: Cột TIỀN chuẩn hoá khi đọc (⛔ để `parse_so` tự đoán: `500,000` MỘT dấu phẩy ⇒ nó đọc là 500,000 THẬP PHÂN = 500 ⇒ sai 1000 lần).
COT_TIEN = {"bank": ("PS Nợ", "PS Có"), "h1000": ("PS Nợ", "PS Có"), "p100": ("Tổng số tiền thanh toán (Transaction Amount)",)}
#: Họ mà dòng ⛔ đọc được kỳ ⇒ ĐỎ (⛔ đặt được vào ngày); họ khác ⇒ bỏ + đếm (cảnh báo).
HO_DO_KHI_KY_HONG = ("bank", "p100")
COT_KHOI_BANK = {"pay_type": "Loại giao dịch (Payment Type)", "hd": "Budget Code (HDCode)",
                 "cdt1": "Chủ dự toán (CDT1)", "id_payee": "Mã đối tác (ID Payee)",
                 "svc_start": "Thời điểm bắt đầu sử dụng dịch vụ", "svc_end": "Thời điểm kết thúc sử dụng dịch vụ",
                 "invoice": "File đính kèm: Hóa đơn"}

# ───────────────────────────── KHUÔN ĐẦU RA (ĐO) ─────────────────────────────
KHOI = ("hd", "pay_type", "cdt1", "svc_start", "svc_end", "id_payee", "invoice")        # = dung_bo_thang.KHOI (bài ghim)
TEN_KHOI = {"hd": "Budget Code (HDCode)", "pay_type": "Loại giao dịch (Payment Type)", "cdt1": "Chủ dự toán (CDT1)",
            "svc_start": "Thời điểm bắt đầu sử dụng dịch vụ", "svc_end": "Thời điểm kết thúc sử dụng dịch vụ",
            "id_payee": "Mã đối tác (ID Payee)", "invoice": "File đính kèm: Hóa đơn"}  # = dung_bo_thang.TEN_KHOI (bài ghim)
LOAI_COT_KHOI = ("Classifying", "Manual input", "MID", "Final")
#: A–R của `ITL Ledge` (hàng 7+8). Cột `File đính kèm: Khác` · `No` · `ITL ID` ⛔ có ở 27 cột bank ⇒ luôn TRỐNG.
ITL_A_R = ("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản",
           "Loại giao dịch (Payment Type)", "Budget Code (HDCode)", "Chủ dự toán (CDT1)",
           "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "Mã đối tác (ID Payee)",
           "File đính kèm: Hóa đơn", "File đính kèm: Khác", "LE", "No", "ITL ID")
COT_CO_O_BANK = frozenset(LUOC_DO["bank"])
COT_CO_MUON = "MƯỢN"
CCR_CHUA_DO = "chưa đo được"
# `KHUON_CCR_NHAN` (nhãn A…F của CCR) khai ở `chay_ri_thang.py` — ⛔ ở đây: `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he`
# quét `tools/*.py` tìm cặp chữ `Reference number` + nhãn tiền tệ của khuôn sao kê ⇒ ⛔ hai bản khai trong MỘT tệp (đỏ đo 30/11).
CCR_DONG_ACCOUNTING = ("Accounting — PS Nợ trong ngày", "Accounting — PS Có trong ngày",
                       "Accounting — Ròng trong ngày (Nợ − Có)")
CCR_DONG_TRONG = ("EBT — số dư cuối ngày (Treasury)", "EBA — số dư cuối ngày (Accounting)", "DIF = Treasury − Accounting")
CCR_LY_DO_TRONG = ("số dư sao kê (Treasury) và số dư đầu kỳ ⛔ có trong 4 tệp CSV ⇒ cần tệp thứ 5 (chủ 30/11 #9); "
                   "ghi chữ `chưa đo được`, ⛔ 0")
THANG_ANH = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def chu_cot(i: int) -> str:
    """0 → A · 25 → Z · 26 → AA (chữ cột bảng tính)."""
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def cot_khoi(khoi: str, loai: str) -> str:
    if khoi not in TEN_KHOI or loai not in LOAI_COT_KHOI:
        raise LoiRi(f"cột khối ({khoi!r}, {loai!r}) ⛔ thuộc {KHOI} × {LOAI_COT_KHOI}")
    return f"{TEN_KHOI[khoi]} | {loai}"


#: [(chữ cột, tên)] — A…R rồi S…AT (7 khối × 4). 46 cột = số ĐO (A–R 18 + 28).
KHUON_ITL_DO: tuple[tuple[str, str], ...] = tuple(
    (chu_cot(i), t) for i, t in enumerate(list(ITL_A_R) + [cot_khoi(k, l) for k in KHOI for l in LOAI_COT_KHOI]))


def BANK_SANG_ITL(x: dict) -> dict[str, str]:
    """Dòng bank (`dung_dau_vao`) ⇒ {tên cột ITL: giá trị CHÉP từ tệp} cho A–R. Cột bank ⛔ có ⇒ ⛔ có trong kết quả."""
    return {t: v for t, v in (x.get("tho") or {}).items() if t in set(ITL_A_R) and v not in (None, "")}


def nhan_ccr(tk: str, cur: str, ten_dong: str, le: str = "") -> list[str]:
    return [le, "", cur, tk, "Accounting" if ten_dong in CCR_DONG_ACCOUNTING else "Treasury/DIF", ten_dong]


def chu_tien(v: Any) -> str:
    """Số tiền → chuỗi KHÔNG số mũ (`Decimal`): `0` khi bằng 0."""
    from decimal import Decimal
    d = Decimal(v)
    return "0" if d == 0 else format(d.normalize(), "f")


def nhan_ngay_ccr(d: dt.date) -> str:
    return f"{d.day}-{THANG_ANH[d.month - 1]}-{d:%y}"


class LoiRi(RuntimeError):
    """Lỗi CÓ TÊN của lượt (⛔ giá trị ô trong lời)."""


def ten_cot(ho: str) -> list[str]:
    return list(LUOC_DO[ho])


def kiem_thang(ky: str) -> tuple[dt.date, dt.date]:
    m = THANG_RE.fullmatch(ky or "")
    if not m:
        raise LoiRi(f"kỳ `{ky}` ⛔ theo khuôn YYYY-MM")
    y, mo = int(m.group(1)), int(m.group(2))
    return dt.date(y, mo, 1), dt.date(y, mo, calendar.monthrange(y, mo)[1])


def van_tay(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


# ───────────────────────────── thư mục NGOÀI repo ─────────────────────────────
def thu_muc_ngoai_repo(p: Path | str, tao: bool = True) -> Path:
    """Tuyệt đối · ⛔ nằm dưới gốc repo · tạo 700. Vi phạm ⇒ `LoiRi` có tên (⛔ tự sửa đường)."""
    p = Path(p).expanduser()
    if not p.is_absolute():
        raise LoiRi(f"thư mục `{p}` phải TUYỆT ĐỐI (⛔ tương đối — dễ rơi vào repo)")
    r = p.resolve()
    if r == GOC or GOC in r.parents:
        raise LoiRi("thư mục nằm TRONG repo ⇒ ⛔ (dữ liệu thật)")
    if tao:
        r.mkdir(parents=True, exist_ok=True)
        os.chmod(r, 0o700)
    return r


def ghi_600(p: Path, van: str) -> None:
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(van)
    os.chmod(p, 0o600)


def ghi_csv(p: Path, tieu_de: list[str], hang: list[list[Any]]) -> None:
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(tieu_de)
    for h in hang:
        w.writerow(["" if v is None else v for v in h])
    ghi_600(p, b.getvalue())


# ───────────────────────────── chuẩn hoá · ngày ─────────────────────────────
def chuan_ten(s: str) -> str:
    return " ".join(unicodedata.normalize("NFC", s or "").split())


def la_cot_cam(ten: str) -> bool:
    n = chuan_ten(ten).casefold()
    return n in {chuan_ten(c).casefold() for c in COT_CAM_CHINH} or n.startswith("email")


_ISO = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})")
_YMD_GACH = re.compile(r"^(\d{4})/(\d{1,2})/(\d{1,2})")
_DMY = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})")
_DMON = re.compile(r"^(\d{1,2})-([A-Za-z]{3})-(\d{4}|\d{2})(?!\d)")      # 4 số TRƯỚC, neo (?!\d): `02-Sep-2026` ⛔ thành năm 2020
_YMD8 = re.compile(r"^(\d{4})(\d{2})(\d{2})$")
_YM6 = re.compile(r"^(\d{4})(\d{2})$")
_SERI = re.compile(r"^(\d{5})(\.\d+)?$")           # số seri ngày của Sheets (20000–63800 ≈ 1954–2074)
_M_NAM = re.compile(r"^(\d{1,2})/(\d{4})$")                 # 9/2026 · 09/2026 (4A1)
_NAM_THANG = re.compile(r"^(\d{4})-(\d{1,2})$")           # 2026-09 (4A1)


def phan_tich_ngay(s: str, thu_tu: str | None = None) -> tuple[str | None, bool]:
    """Chữ ngày → (ISO `YYYY-MM-DD` | None, mơ hồ). Nhận: ISO · `YYYY/M/D` · `a/b/YYYY` · `D-Mon-YY|YYYY` · `YYYYMMDD` · `YYYYMM`
    (⇒ ngày 1) · `M/YYYY` · `YYYY-MM` (⇒ ngày 1; 4A1) · số seri Sheets. ⛔ giờ phút (cắt).
    `a/b/YYYY`: `thu_tu` = `"DM"` | `"MD"` (thứ tự của CẢ TỆP — `suy_thu_tu_ngay`) ⇒ đọc đúng thứ tự ấy, ⛔ mơ hồ. `thu_tu=None` (chỉ
    bài thử/gọi lẻ): `a > 12` ⇒ D/M · `b > 12` ⇒ M/D · cả hai ≤ 12 ⇒ D/M và ĐÁNH DẤU mơ hồ (⛔ dùng trong đường chạy — R0-R1-01)."""
    s = (s or "").strip()
    if not s:
        return None, False
    mo_ho = False
    try:
        if m := _ISO.match(s):
            y, mo, d = map(int, m.groups())
        elif m := _YMD_GACH.match(s):
            y, mo, d = map(int, m.groups())
        elif m := _DMY.match(s):
            a, b, y = map(int, m.groups())
            if thu_tu == "DM":
                d, mo = a, b
            elif thu_tu == "MD":
                mo, d = a, b
            elif a > 12:
                d, mo = a, b
            elif b > 12:
                mo, d = a, b
            else:
                d, mo, mo_ho = a, b, a != b
        elif m := _DMON.match(s):
            d, t, y = int(m.group(1)), m.group(2).title(), int(m.group(3))
            if t not in THANG_ANH:
                return None, False
            mo = THANG_ANH.index(t) + 1
            y = y + 2000 if y < 100 else y
        elif m := _YMD8.match(s):
            y, mo, d = map(int, m.groups())
        elif m := _YM6.match(s):
            y, mo, d = int(m.group(1)), int(m.group(2)), 1
        elif m := _M_NAM.match(s):                          # ⭐ 4A1 [ĐO SA 02/12 `PI_Unpivot` cột H: `9/9999` 1.080/3.464 ô] kỳ dịch vụ `M/YYYY` ⇒ ngày 1
            mo, y, d = int(m.group(1)), int(m.group(2)), 1
        elif m := _NAM_THANG.match(s):                      # `YYYY-MM` ⇒ ngày 1
            y, mo, d = int(m.group(1)), int(m.group(2)), 1
        elif (m := _SERI.match(s)) and 20000 <= int(m.group(1)) <= 63800:
            return (dt.date(1899, 12, 30) + dt.timedelta(days=int(m.group(1)))).isoformat(), False
        else:
            return None, False
        return dt.date(y, mo, d).isoformat(), mo_ho
    except ValueError:
        return None, False


def suy_thu_tu_ngay(gia_tri: list[str]) -> tuple[str | None, int, int, int]:
    """Mọi ô ngày dạng `a/b/YYYY` của MỘT tệp ⇒ (thứ tự `"DM"` | `"MD"` | None, ô chắc D/M, ô chắc M/D, ô mơ hồ).
    Bằng chứng = ô có `a > 12` (⇒ D/M) hoặc `b > 12` (⇒ M/D); ô `a ≠ b ≤ 12` là MƠ HỒ. Thứ tự = bằng chứng DUY NHẤT; có cả hai
    chiều ⇒ `"XUNG"` (tệp trộn); ⛔ bằng chứng nào ⇒ None."""
    dm = md = mo_ho = 0
    for g in gia_tri:
        m = _DMY.match((g or "").strip())
        if not m:
            continue
        a, b = int(m.group(1)), int(m.group(2))
        if a > 12 and b <= 12:
            dm += 1
        elif b > 12 and a <= 12:
            md += 1
        elif a != b and a <= 12 and b <= 12:
            mo_ho += 1
    tt = "XUNG" if dm and md else ("DM" if dm else ("MD" if md else None))
    return tt, dm, md, mo_ho


_SO_NGHIN_PHAY = re.compile(r"^-?[1-9]\d{0,2}(,\d{3})+(\.\d+)?$")        # 1,234,567 · 500,000 · 1,234,567.89 (⛔ bắt đầu bằng 0)
_SO_THAP_PHAN_PHAY_0 = re.compile(r"^-?0\d*,\d+$")                        # 0,500 · 00,500 · 01,234 ⇒ thập phân kiểu VN (⛔ nghìn)
_SO_NGHIN_CHAM = re.compile(r"^-?[1-9]\d{0,2}(\.\d{3})+(,\d+)?$")       # 1.234.567 · 1.234.567,89 · 1.234 (MƠ HỒ) · ⛔ bắt đầu bằng 0: `0.500` = 0,5 (đối xứng `0,500`; A0212-R1-01)
_SO_THAP_PHAN_PHAY = re.compile(r"^-?\d+,\d{1,2}$")                      # 12,5 · 12,50


_SO_VN_NGHIN_NHIEU = re.compile(r"^-?[1-9]\d{0,2}(\.\d{3}){2,}(,\d+)?$")    # 1.234.567 · 2.500.000,5 (chấm nghìn ≥ 2 nhóm)
_SO_VN_NGHIN_THAP = re.compile(r"^-?[1-9]\d{0,2}(\.\d{3})+,\d+$")           # 1.234,5 (chấm nghìn + phẩy thập phân)
_SO_CHAM_THAP = re.compile(r"^-?(\d+)\.(\d+)$")                                # 1206.35 · 0.500 · 1.234
_SO_PHAY_THAP = re.compile(r"^-?(\d+),(\d+)$")                                  # 12,5 · 0,500 · 1,234


def _chuan_bang_chung(s: str) -> str:
    t = unicodedata.normalize("NFKC", s or "").strip().replace(" ", "")
    if t.startswith("(") and t.endswith(")"):
        t = "-" + t[1:-1]
    return t


def suy_dang_so(gia_tri: list[str]) -> tuple[str | None, int, int]:
    """Mọi ô tiền của MỘT CỘT ⇒ (dạng `"US"` | `"VN"` | `"XUNG"` | None, số ô bằng chứng US, số ô bằng chứng VN) — cạnh `suy_thu_tu_ngay`.
    Bằng chứng US = phẩy nghìn ĐÚNG nhóm 3 (`1,234,567` · `1,234` · `1,234.5`; chuỗi nghìn ⛔ bắt đầu bằng 0) HOẶC chấm thập phân mà
    phần lẻ ≠ 3 chữ số hoặc phần nguyên bắt đầu bằng 0 (`1206.35` · `0.500`). Bằng chứng VN = chấm nghìn ≥ 2 nhóm (`1.234.567`) ·
    chấm nghìn + phẩy thập phân (`1.234,5`) · phẩy thập phân mà phần lẻ ≠ 3 chữ số hoặc phần nguyên bắt đầu bằng 0 (`12,5` · `0,500`).
    `1.234` (MỘT chấm + đúng 3 số) KHÔNG là bằng chứng (mơ hồ đúng nghĩa). Có CẢ HAI ⇒ `"XUNG"` (cột trộn); ⛔ bằng chứng ⇒ None."""
    us = vn = 0
    for g in gia_tri:
        t = _chuan_bang_chung(g)
        if not t:
            continue
        if _SO_NGHIN_PHAY.match(t):
            us += 1
        elif (m := _SO_CHAM_THAP.match(t)) and not _SO_VN_NGHIN_NHIEU.match(t):
            if len(m.group(2)) != 3 or m.group(1).startswith("0"):
                us += 1
        elif _SO_VN_NGHIN_NHIEU.match(t) or _SO_VN_NGHIN_THAP.match(t):
            vn += 1
        elif m := _SO_PHAY_THAP.match(t):
            if len(m.group(2)) != 3 or m.group(1).startswith("0"):
                vn += 1
    dang = "XUNG" if us and vn else ("US" if us else ("VN" if vn else None))
    return dang, us, vn


_SO_CHUAN_RI = re.compile(r"^-?\d+(\.\d+)?$")


def chuan_so_ri(s: str) -> tuple[str, bool]:
    """⭐ 4A1 · R1-04 (P1): RI do `chuan_hoa` (A1) sinh LUÔN theo dạng CHUẨN `-?\\d+(\\.\\d+)?` ⇒ đọc NGHIÊM — `2.500` = 2,5 (⛔ đoán NGHÌN ⇒ ×1000 im lặng).
    Dạng chuẩn ⇒ GIỮ; ngoài dạng (`1,000` · chữ) ⇒ GIỮ NGUYÊN, ⛔ đoán (người gọi coi là ngoài dạng). Mơ hồ luôn `False`."""
    t = unicodedata.normalize("NFKC", s or "").strip().replace(" ", "")
    return (t, False)


def chuan_so(s: str, dang: str | None = None) -> tuple[str, bool]:
    """Chữ tiền (dạng hiển thị của bảng tính) → (chuỗi số CHUẨN `-?\\d+(\\.\\d+)?`, mơ hồ). ⛔ đoán lặng:
    · `dang=None` (HÀNH VI CŨ): `500,000` · `1,234,567.89` ⇒ phẩy = NGHÌN · `1.234.567,89` ⇒ chấm nghìn, phẩy thập phân · `12,5` ⇒ thập phân.
      `1.234` · `1,234` (MỘT dấu + đúng 3 số) ⇒ coi là NGHÌN và ĐÁNH DẤU mơ hồ (đối xứng; chuỗi nghìn hợp lệ ⛔ bắt đầu bằng 0);
      `0,500` · `01,234` ⇒ THẬP PHÂN kiểu VN + mơ hồ. `(1,500)` ⇒ âm. Dạng khác ⇒ GIỮ NGUYÊN (⛔ đoán).
    · `dang="US"` (cả cột đã có bằng chứng — `suy_dang_so`): phẩy = nghìn, CHẤM = thập phân ⇒ `1.234` = 1,234 · `1,234` = 1234; ⛔ mơ hồ.
    · `dang="VN"`: chấm = nghìn, PHẨY = thập phân ⇒ `1.234` = 1234 · `1,234` = 1,234; ⛔ mơ hồ.
    Ô ⛔ khớp dạng đã chọn ⇒ GIỮ NGUYÊN (⇒ người gọi coi là ngoài dạng)."""
    t = unicodedata.normalize("NFKC", s or "").strip().replace(" ", "")
    if not t:
        return "", False
    if t.startswith("(") and t.endswith(")"):
        t = "-" + t[1:-1]
    if dang == "US":
        return (t.replace(",", ""), False) if _SO_NGHIN_PHAY.match(t) else (t, False)
    if dang == "VN":
        if _SO_NGHIN_CHAM.match(t):
            return t.replace(".", "").replace(",", "."), False
        return (t.replace(",", "."), False) if _SO_PHAY_THAP.match(t) else (t, False)
    if _SO_THAP_PHAN_PHAY_0.match(t):
        return t.replace(",", "."), len(t.split(",")[1]) == 3          # `0,5` · `0,50` chắc là thập phân; `0,500` mơ hồ (nghìn?)
    if _SO_NGHIN_PHAY.match(t):
        return t.replace(",", ""), t.count(",") == 1 and "." not in t
    if _SO_NGHIN_CHAM.match(t):
        return t.replace(".", "").replace(",", "."), t.count(".") == 1 and "," not in t
    if _SO_THAP_PHAN_PHAY.match(t):
        return t.replace(",", "."), False
    return t, False


_SO_RI = re.compile(r"^-?\d+(\.\d+)?$")


def chuan_so_dang(s: str, dang: str) -> str | None:
    """⭐ 4A1 · A1-05b/c — đọc MỘT ô tiền theo dạng ĐÃ DUYỆT (`dang` ∈ `US`/`VN`, ⛔ suy, ⛔ mơ hồ) ⇒ chuỗi RI `-?\\d+(\\.\\d+)?` hoặc
    `None` = ô NGOÀI dạng đã duyệt (người gọi đếm `R-ANHXA-08`, ⛔ in giá trị). Ô rỗng ⇒ `""`. `(1,500)` ⇒ âm.
    `US`: phẩy = nghìn ĐÚNG nhóm 3 · chấm = thập phân · ô có phẩy mà ⛔ đúng nhóm nghìn (`1,23` · `1,234.567,8`) ⇒ None.
    `VN`: chấm = nghìn ĐÚNG nhóm 3 (nhóm đầu ⛔ bắt đầu bằng 0) · phẩy = thập phân · ô có chấm mà ⛔ đúng nhóm nghìn (`1234.5` · `0.500` · `1,234.50`) ⇒ None.
    Khác `chuan_so(s, dang)` (R0, giữ nguyên): hàm này ⛔ để lọt chuỗi `-?\\d+\\.\\d+` của dạng KHÁC qua cửa `_SO_RI`."""
    t = unicodedata.normalize("NFKC", s or "").strip().replace(" ", "")
    if not t:
        return ""
    if t.startswith("(") and t.endswith(")"):
        t = "-" + t[1:-1]
    if dang == "US":
        if "," in t:
            ra = t.replace(",", "") if _SO_NGHIN_PHAY.match(t) else None
        else:
            ra = t
    elif dang == "VN":
        if "." in t:
            ra = t.replace(".", "").replace(",", ".") if _SO_NGHIN_CHAM.match(t) else None
        elif "," in t:
            ra = t.replace(",", ".") if _SO_PHAY_THAP.match(t) else None
        else:
            ra = t
    else:
        return None
    return ra if ra is not None and _SO_RI.match(ra) else None


# ───────────────────────────── ĐỌC MỘT TỆP — nhận họ bằng VÂN TAY ─────────────────────────────
@dataclass
class TepDoc:
    duong: Path
    ten: str
    ho: str | None = None
    luat: str | None = None
    van_tay_td: str = ""
    dong_td: int = 0                       # số dòng CSV của hàng tiêu đề (1 = dòng đầu)
    bo_cam: list[str] = field(default_factory=list)       # TÊN cột cấm đã bỏ (⛔ giá trị)
    cot_vang: list[str] = field(default_factory=list)     # cột LUOC_DO ⛔ có ở tiêu đề ⇒ ô "" (đếm)
    so_cot_td: int = 0
    hang: list[tuple[int, list[str], str | None]] = field(default_factory=list)   # (dòng CSV, giá trị theo LUOC_DO, ngày ISO)
    so_dong_tho: int = 0
    mo_ho_dm: int = 0                      # số ngày mơ hồ D/M
    mo_ho_so: int = 0                      # số ô tiền dạng `1.234`/`1,234` mơ hồ (coi là NGHÌN)
    thu_tu_ngay: str | None = None         # `"DM"` | `"MD"` suy từ CẢ TỆP (R0-R1-01); None = ⛔ có ô `a/b/YYYY`
    bang_chung_ngay: int = 0               # số ô CHẮC CHẮN làm căn cứ suy thứ tự
    mtime: float = 0.0
    loi: list[str] = field(default_factory=list)


def _phan_cach(mau: str) -> str:
    dong = [d for d in mau.splitlines() if d.strip()][:SO_HANG_TIM_TIEU_DE]
    dem = {c: sum(d.count(c) for d in dong) for c in (",", ";", "\t")}
    return max(dem, key=lambda c: dem[c]) if any(dem.values()) else ","


def nhan_ho(dau: list[list[str]]) -> tuple[int, str, str, list[str]]:
    """10 hàng đầu ⇒ (chỉ số hàng tiêu đề, mã luật, họ, lỗi). Lỗi KHÔNG rỗng ⇒ ⛔ nhận được (nêu TÊN LUẬT)."""
    gan: tuple[float, str, str, list[str]] = (-1.0, "", "", [])
    for i, hang in enumerate(dau[:SO_HANG_TIM_TIEU_DE]):
        s = {chuan_ten(c).casefold() for c in hang if c.strip()}
        khop = []
        for ma, ho, co, khong in LUAT_NHAN:
            cs = {chuan_ten(c).casefold() for c in co}
            ks = {chuan_ten(c).casefold() for c in khong}
            if cs <= s and not (ks & s):
                khop.append((len(co), ma, ho))
            else:
                diem = len(cs & s) / len(cs)
                if diem > gan[0] and len(s) >= 3:
                    gan = (diem, ma, ho, [c for c in co if chuan_ten(c).casefold() not in s][:6] +
                           [f"(⛔ có: {c})" for c in khong if chuan_ten(c).casefold() in s][:3])
        if khop:
            khop.sort(reverse=True)
            ho_khop = sorted({k[2] for k in khop})
            if len(ho_khop) > 1:                          # ≥ 2 HỌ khớp ⇒ ĐỎ (⛔ đoán họ nhiều tên-phải-có hơn — R0-R1-05)
                return i, "", "", [f"R-NHAN-HO-02: hàng {i + 1} khớp vân tay của {ho_khop} (luật {sorted(k[1] for k in khop)}) "
                                   f"— ⛔ đoán họ; tệp ghép hai bảng?"]
            return i, khop[0][1], khop[0][2], []
    if gan[0] >= 0:
        return -1, "", "", [f"R-NHAN-HO-01: ⛔ hàng nào trong {SO_HANG_TIM_TIEU_DE} hàng đầu khớp vân tay một họ; gần nhất "
                            f"họ `{gan[2]}` (luật {gan[1]}, khớp {gan[0]:.0%}) — thiếu/thừa cột: {gan[3]}"]
    return -1, "", "", [f"R-NHAN-HO-01: ⛔ tìm được hàng tiêu đề trong {SO_HANG_TIM_TIEU_DE} hàng đầu (tệp rỗng hoặc ⛔ phải bảng)"]


def doc_tep(p: Path | str) -> TepDoc:
    """Một tệp CSV ⇒ `TepDoc`. Nhận họ bằng VÂN TAY (⛔ tên tệp); CHỈ giữ cột `LUOC_DO` (⇒ cột email bị bỏ NGAY, 0 byte);
    ngày chuẩn hoá ISO. Tên cột TRÙNG ⇒ lấy lần xuất hiện CUỐI (AB·AC của L1). Lỗi ⇒ `TepDoc.loi` (⛔ ngoại lệ)."""
    p = Path(p)
    td_ = TepDoc(duong=p, ten=p.name, mtime=p.stat().st_mtime)
    try:
        with open(p, encoding="utf-8-sig", newline="") as f:
            ph = _phan_cach(f.read(16384))
            f.seek(0)
            r = csv.reader(f, delimiter=ph)
            dau = list(itertools.islice(r, SO_HANG_TIM_TIEU_DE))
            h, luat, ho, loi = nhan_ho(dau)
            if loi:
                td_.loi = [f"`{p.name}`: {x}" for x in loi]
                return td_
            td_.ho, td_.luat, td_.dong_td = ho, luat, h + 1
            tieu = [chuan_ten(c) for c in dau[h]]
            td_.so_cot_td = len([c for c in tieu if c])
            td_.van_tay_td = van_tay(tieu)
            vt: dict[str, int] = {}
            for i, c in enumerate(tieu):
                if c:
                    vt[c.casefold()] = i                        # TRÙNG ⇒ lần CUỐI; khoá casefold (cùng phép với vân tay)
            td_.bo_cam = sorted({c for c in tieu if c and la_cot_cam(c)})
            nghiem = p.name.lower().endswith(".ri.csv") or (ho == "bank" and "mã tk" in vt and "sổ" in vt)   # RI do `chuan_hoa` sinh (R1-04)
            if ho == "bank" and "mã tk" in vt and "sổ" in vt:
                # ⭐ 4A1 (A1-04): RI 4A đổi nghĩa `Tài khoản` = NGUYÊN chuỗi Source; `Mã TK` = REGEX. ĐƯỜNG CŨ (`chay_ri_thang`, 4 họ) cần MÃ ở `Tài khoản`
                #   ⇒ đọc `Mã TK` thay chỗ `Tài khoản` (CHỈ khi tệp mang cả `Mã TK` lẫn `Sổ`, tức RI của A1). Gỡ khi `chay_4a` (A4) thay đường cũ.
                vt["tài khoản"] = vt["mã tk"]
            ten = ten_cot(ho)
            chieu = [vt.get(chuan_ten(t).casefold()) for t in ten]
            td_.cot_vang = [t for t, j in zip(ten, chieu) if j is None]
            cot_tien = [ten.index(c) for c in COT_TIEN.get(ho, ())]
            cot_ky = [ten.index(c) for c in COT_KY[ho] if c in ten]
            cot_ngay = {ten.index(COT_KY[ho][0])} if ho in ("bank", "p100", "h1000") else set(cot_ky)
            tho: list[tuple[int, list[str]]] = []
            for n, row in enumerate(itertools.chain(dau[h + 1:], r), start=h + 2):
                if not any(c.strip() for c in row):
                    continue
                td_.so_dong_tho += 1
                v = [(row[j].strip() if j is not None and j < len(row) else "") for j in chieu]   # CHỈ cột LUOC_DO (email ⛔ giữ)
                for k in cot_tien:
                    v[k], md = chuan_so_ri(v[k]) if nghiem else chuan_so(v[k])      # R1-04: RI của A1 (dạng CHUẨN) ⇒ đọc NGHIÊM
                    td_.mo_ho_so += int(md)
                tho.append((n, v))
            # THỨ TỰ ngày `a/b/YYYY` = của CẢ TỆP (R0-R1-01): suy từ ô CHẮC CHẮN; ⛔ bằng chứng / xung đột mà còn ô mơ hồ ⇒ ĐỎ
            tt, dm, md_, mo_ho = suy_thu_tu_ngay([v[k] for _, v in tho for k in cot_ky])
            td_.thu_tu_ngay, td_.bang_chung_ngay, td_.mo_ho_dm = (tt if tt in ("DM", "MD") else None), dm + md_, mo_ho
            if tt == "XUNG":
                td_.loi = [f"`{p.name}`: R-NGAY-01: tệp TRỘN hai thứ tự ngày `a/b/YYYY` ({dm} ô chắc D/M · {md_} ô chắc M/D) — ⛔ đoán; xuất lại một locale"]
                return td_
            if tt is None and mo_ho:
                td_.loi = [f"`{p.name}`: R-NGAY-01: {mo_ho} ô ngày `a/b/YYYY` MƠ HỒ (cả hai ≤ 12) và ⛔ ô nào chắc chắn để suy "
                           f"D/M hay M/D — ⛔ đoán từng ô; xuất ngày ISO `YYYY-MM-DD`"]
                return td_
            for n, v in tho:
                ngay = None
                for k in cot_ky:                                 # thử lần lượt các cột kỳ (PLT có 3)
                    iso, _ = phan_tich_ngay(v[k], td_.thu_tu_ngay)
                    if iso:
                        ngay = iso
                        if k in cot_ngay or ho == "plt":
                            v[k] = iso
                        break
                td_.hang.append((n, v, ngay))
    except UnicodeDecodeError:
        td_.loi = [f"`{p.name}`: R-DOC-01: mã hoá ⛔ UTF-8 — xuất lại CSV UTF-8"]
        td_.ho = None
    except csv.Error as e:
        td_.loi = [f"`{p.name}`: R-DOC-02: CSV ⛔ đọc được ({type(e).__name__})"]
        td_.ho = None
    return td_


def doc_thu_muc(thu_muc: Path | str, goi_de_quy: bool = False) -> tuple[list[TepDoc], list[str]]:
    """Mọi `*.csv` của thư mục (có thể đệ quy) ⇒ ([TepDoc], cảnh báo). Tệp ⛔ phải `.csv` ⇒ đếm bỏ qua."""
    d = Path(thu_muc)
    if not d.is_dir():
        raise LoiRi(f"thư mục `{d}` ⛔ tồn tại")
    ds = sorted(d.rglob("*") if goi_de_quy else d.glob("*"))
    tep = [x for x in ds if x.is_file() and x.suffix.lower() == ".csv"]
    bo = len([x for x in ds if x.is_file()]) - len(tep)
    return [doc_tep(x) for x in tep], ([f"{bo} tệp ⛔ phải `.csv` bị bỏ qua trong `{d.name}`"] if bo else [])


# ───────────────────────────── chọn dòng thuộc kỳ + MƯỢN ─────────────────────────────
@dataclass
class DongLo:
    v: list[str]
    ngay: str | None
    muon: str                       # "" | "MUON"
    nguon: str                      # tên tệp
    csv_dong: int


@dataclass
class LoDaChon:
    ky: str
    dong: dict[str, list[DongLo]] = field(default_factory=dict)
    tep: list[dict] = field(default_factory=list)          # mỗi tệp: tên · họ · luật · vân tay · số dòng …
    muon: list[dict] = field(default_factory=list)         # mỗi lần mượn: họ · kiểu · kỳ/ngày · tệp · vân tay · số dòng
    canh_bao: list[str] = field(default_factory=list)
    loi: list[str] = field(default_factory=list)
    ngay_trong: dict[str, list[str]] = field(default_factory=dict)
    bo_cam: dict[str, list[str]] = field(default_factory=dict)
    ngoai_ky: dict[str, dict[str, int]] = field(default_factory=dict)


def _ngay_cua_ky(ky: str) -> list[str]:
    dau, cuoi = kiem_thang(ky)
    return [(dau + dt.timedelta(days=i)).isoformat() for i in range((cuoi - dau).days + 1)]


def _so_hop_le(ho: str, v: list[str]) -> bool:
    from tools.khuon_dong_bang import _bo_ba_hd1 as BB
    ten = ten_cot(ho)
    for c in COT_SO.get(ho, ()):
        try:
            BB._tien(v[ten.index(c)])
        except ValueError:
            return False
    return True


def _thuoc_ky(ho: str, ky: str, ngay: str) -> bool:
    dau, cuoi = kiem_thang(ky)
    d = dt.date.fromisoformat(ngay)
    k = KIEU_KY[ho]
    return (dau <= d <= cuoi) if k == "ngay" else (d <= cuoi) if k == "den_het" else (d.strftime("%Y-%m") == ky)


#: Họ được PHÉP thiếu (quyết chủ D3 01/12, lát 02/12): CHỈ H1000 · PLT — bank · FPS thiếu vẫn ĐỎ.
HO_CHO_THIEU = ("h1000", "plt")


def lap_lo(lo: list[TepDoc], truoc: list[TepDoc], ky: str, co_kho_truoc: bool, cho_thieu: tuple[str, ...] = ()) -> LoDaChon:
    """Các tệp của lô (+ các tệp lô trước) ⇒ `LoDaChon`: dòng THUỘC KỲ + dòng MƯỢN + lỗi/cảnh báo CÓ TÊN.

    · Tệp ⛔ nhận họ ⇒ `loi` (`R-NHAN-HO-0n`). Nhiều tệp cùng họ ⇒ GỘP dòng (H1000 có hai tab NIS/PIT).
    · bank · FPS (ngày): ngày của kỳ ⛔ có dòng ở lô ⇒ MƯỢN dòng CÙNG ngày ở tệp lô trước MỚI NHẤT (mtime) có ngày ấy;
      ⛔ bản nào ⇒ liệt kê ngày trống (CẢNH BÁO — cuối tuần có thể không giao dịch). FPS là SỔ MỞ: lô ⛔ có tệp FPS nào
      ⇒ mượn TRỌN tệp FPS lô trước mới nhất (dòng ≤ cuối kỳ).
    · H1000 · PLT (tháng): ⛔ có dòng kỳ `ky` ⇒ MƯỢN THÁNG sớm nhất-gần-nhất `< ky` có dòng, từ [tệp lô, tệp lô trước].
    · Họ vẫn 0 dòng sau mượn ⇒ `R-MUON-01` (ĐỎ, nêu họ + vì sao). ⛔ bao giờ coi thiếu là 0.
    · ⭐ `cho_thieu` (quyết chủ D3 · lát 02/12 · `WO-427`; MẶC ĐỊNH `()` = hành vi R0 NGUYÊN): họ ∈ `cho_thieu` (⊆ `HO_CHO_THIEU`) mà
      0 dòng thuộc kỳ VÀ ⛔ mượn được ⇒ CẢNH BÁO `W-THIEU-01` (có tên họ + vì sao), ⛔ `R-MUON-01`; `r.dong[họ] = []`.
      Họ khác ngoài `HO_CHO_THIEU` ⇒ `LoiRi` (⛔ lặng lẽ bỏ qua). Mượn được ⇒ MƯỢN như R0 (cờ chỉ chạm nhánh ⛔ mượn được)."""
    sai = [h for h in cho_thieu if h not in HO_CHO_THIEU]
    if sai:
        raise LoiRi(f"`cho_thieu` chỉ nhận {HO_CHO_THIEU}; ⛔ nhận {sai}")
    r = LoDaChon(ky=ky)
    dau, cuoi = kiem_thang(ky)
    theo_ho: dict[str, list[TepDoc]] = {h: [] for h in HO}
    bi_do: set[str] = set()                        # họ đã có tệp ĐỎ (⛔ thêm `R-MUON-01` ồn)
    for t in lo:
        if t.loi or t.ho is None:
            r.loi += t.loi or [f"`{t.ten}`: R-NHAN-HO-01: ⛔ nhận họ"]
            if t.ho:
                bi_do.add(t.ho)
            continue
        theo_ho[t.ho].append(t)
        r.tep.append({"ten": t.ten, "ho": t.ho, "luat": t.luat, "van_tay_td": t.van_tay_td, "dong_td": t.dong_td,
                      "so_cot_td": t.so_cot_td, "so_dong_tho": t.so_dong_tho, "bo_cam": t.bo_cam,
                      "cot_vang": t.cot_vang, "mo_ho_dm": t.mo_ho_dm, "mo_ho_so": t.mo_ho_so,
                      "thu_tu_ngay": t.thu_tu_ngay, "bang_chung_ngay": t.bang_chung_ngay})
        if t.bo_cam:
            r.bo_cam.setdefault(t.ho, []).extend(t.bo_cam)
        if t.cot_vang:
            r.canh_bao.append(f"{t.ten}: họ {t.ho} vắng {len(t.cot_vang)}/{len(LUOC_DO[t.ho])} cột đọc (ô để trống): "
                              f"{t.cot_vang[:4]}{'…' if len(t.cot_vang) > 4 else ''}")
        if t.thu_tu_ngay:
            r.canh_bao.append(f"{t.ten}: ngày dạng `a/b/YYYY` đọc theo thứ tự **{'NGÀY/THÁNG' if t.thu_tu_ngay == 'DM' else 'THÁNG/NGÀY'}** "
                              f"— suy từ {t.bang_chung_ngay} ô CHẮC CHẮN của CẢ TỆP ({t.mo_ho_dm} ô mơ hồ đọc theo thứ tự ấy)")
        if t.mo_ho_so:
            r.canh_bao.append(f"{t.ten}: {t.mo_ho_so} ô tiền mơ hồ (`1.234` · `1,234` một dấu + 3 số ⇒ coi là NGHÌN; `0,500` ⇒ thập phân)")
    for ho, ts in theo_ho.items():
        if len(ts) > 1:
            r.canh_bao.append(f"họ {ho}: {len(ts)} tệp ({', '.join(t.ten for t in ts)}) ⇒ dòng được CỘNG (⛔ KHỬ trùng giữa các tệp; "
                              f"dòng giống hệt giữa hai tệp ⇒ `R-TRUNG-01` ĐỎ)")
            dau_dong = [{tuple(v) for _, v, _ in t.hang} for t in ts]
            for i in range(len(ts)):
                for j in range(i + 1, len(ts)):
                    chung = dau_dong[i] & dau_dong[j]
                    if chung:
                        r.loi.append(f"R-TRUNG-01: họ {ho}: tệp `{ts[i].ten}` và `{ts[j].ten}` có {len(chung)} dòng GIỐNG HỆT "
                                     f"(mọi cột đọc) — ⛔ hai giao dịch; cộng hai lần ⇒ tiền ×2. Bỏ một tệp")
    truoc_ho: dict[str, list[TepDoc]] = {h: [] for h in HO}
    for t in truoc:
        if t.ho:
            truoc_ho[t.ho].append(t)
    ngay_ky = _ngay_cua_ky(ky)
    for ho in HO:
        chon: list[DongLo] = []
        ngoai: Counter = Counter()
        hong: list[int] = []
        so_hong: list[int] = []
        ma = 0                                                # dòng MA (⛔ ngày, ⛔ khoá nào — công thức điền xuống): bỏ + đếm, ⛔ ĐỎ
        for t in theo_ho[ho]:
            for n, v, ngay in t.hang:
                if ngay is None:
                    ten_c = ten_cot(ho)
                    khoa_ma = ("Số chứng từ", "PS Nợ", "PS Có", "Tài khoản") if ho == "bank" else ("ID PMLine", "Reference number")
                    if ho in ("bank", "p100") and not any(v[ten_c.index(c)] for c in khoa_ma):
                        ma += 1
                        continue
                    hong.append(n)
                    continue
                if _thuoc_ky(ho, ky, ngay):
                    if ho in COT_SO and not _so_hop_le(ho, v):
                        so_hong.append(n)
                        continue
                    chon.append(DongLo(v, ngay, "", t.ten, n))
                else:
                    ngoai[ngay[:7]] += 1
        if ma:
            r.canh_bao.append(f"họ {ho}: {ma} dòng MA (⛔ ngày · ⛔ khoá) bị bỏ — thường là công thức điền xuống")
        if hong:
            msg = (f"họ {ho}: {len(hong)} dòng ⛔ đọc được kỳ (cột {COT_KY[ho][0]}) — dòng CSV {hong[:5]}")
            if ho in HO_DO_KHI_KY_HONG:
                r.loi.append(f"R-KY-01: {msg} — ⛔ đặt được vào ngày")
            else:
                r.canh_bao.append(f"{msg} — BỎ")
        if so_hong:
            r.loi.append(f"R-SO-01: họ {ho}: {len(so_hong)} dòng PS Nợ/Có ⛔ phải số — dòng CSV {so_hong[:5]}")
        if ngoai:
            r.ngoai_ky[ho] = dict(sorted(ngoai.items()))
            r.canh_bao.append(f"họ {ho}: {sum(ngoai.values())} dòng NGOÀI kỳ {ky} bị bỏ (theo tháng/ngoài: "
                              f"{dict(sorted(ngoai.items()))})")
        # ——— MƯỢN ———
        if ho in HO_NGAY and ho == "bank":
            co = {d.ngay for d in chon}
            for ngay in [d for d in ngay_ky if d not in co]:
                cand = []
                for t in truoc_ho[ho]:
                    rows = [(n, v) for n, v, g in t.hang if g == ngay and (ho not in COT_SO or _so_hop_le(ho, v))]
                    if rows:
                        cand.append((t.mtime, t, rows))
                if not cand:
                    r.ngay_trong.setdefault(ho, []).append(ngay)
                    continue
                cand.sort(key=lambda c: c[0], reverse=True)
                _, t, rows = cand[0]
                chon += [DongLo(v, ngay, "MUON", t.ten, n) for n, v in rows]
                r.muon.append({"ho": ho, "kieu": "ngay", "ngay": ngay, "tep": t.ten, "van_tay_td": t.van_tay_td,
                               "so_dong": len(rows)})
            if r.ngay_trong.get(ho):
                r.canh_bao.append(f"họ {ho}: {len(r.ngay_trong[ho])}/{len(ngay_ky)} ngày của kỳ ⛔ có dòng ở lô lẫn lô trước "
                                  f"(để trống — ngày không giao dịch hoặc thiếu tệp): {r.ngay_trong[ho][:8]}")
        elif ho == "p100":
            if not theo_ho[ho]:                              # SỔ MỞ: ⛔ tệp FPS nào ⇒ mượn TRỌN bản mới nhất
                cand = sorted(truoc_ho[ho], key=lambda t: t.mtime, reverse=True)
                if cand:
                    t = cand[0]
                    rows = [(n, v, g) for n, v, g in t.hang if g and _thuoc_ky(ho, ky, g)]
                    chon += [DongLo(v, g, "MUON", t.ten, n) for n, v, g in rows]
                    if rows:
                        r.muon.append({"ho": ho, "kieu": "so_mo", "ngay": f"≤ {cuoi.isoformat()}", "tep": t.ten,
                                       "van_tay_td": t.van_tay_td, "so_dong": len(rows)})
        else:                                                # h1000 · plt: THÁNG
            if not chon:
                nguon: dict[str, list[tuple[int, TepDoc, list]]] = {}
                for loai, ds in (("lo", theo_ho[ho]), ("truoc", truoc_ho[ho])):
                    for t in ds:
                        theo_thang: dict[str, list] = {}
                        for n, v, g in t.hang:
                            if g and g[:7] < ky:
                                theo_thang.setdefault(g[:7], []).append((n, v, g))
                        for m, rows in theo_thang.items():
                            nguon.setdefault(m, []).append((0 if loai == "lo" else 1, t, rows))
                if nguon:
                    m = max(nguon)
                    _, t, rows = sorted(nguon[m], key=lambda c: (c[0], -c[1].mtime))[0]
                    chon += [DongLo(v, g, "MUON", t.ten, n) for n, v, g in rows]
                    r.muon.append({"ho": ho, "kieu": "thang", "ky_can": ky, "ky_muon": m, "tep": t.ten,
                                   "van_tay_td": t.van_tay_td, "so_dong": len(rows)})
        if ho == "bank" and chon:
            tk_trong = sum(1 for d in chon if not d.v[ten_cot("bank").index("Tài khoản")])
            if tk_trong:
                r.canh_bao.append(f"họ bank: {tk_trong} dòng thiếu `Tài khoản` ⇒ vào CCR thành nhóm `Mã TK sổ` rỗng")
            ngay_co = sorted({d.ngay for d in chon if not d.muon})
            if ngay_co:
                r.canh_bao.append(f"họ bank: dòng của lô trải từ **{ngay_co[0]}** đến **{ngay_co[-1]}** ({len(ngay_co)} ngày có dòng; "
                                  f"{len(chon)} dòng) — so với kỳ {ky}: đầu {dau.isoformat()} · cuối {cuoi.isoformat()}")
        if not chon and ho in bi_do:
            pass                                                # tệp họ này đã ĐỎ (nêu ở trên) — ⛔ thêm `R-MUON-01` ồn
        elif not chon:
            if theo_ho[ho]:
                vi = f"tệp lô có {sum(t.so_dong_tho for t in theo_ho[ho])} dòng nhưng 0 dòng thuộc kỳ {ky}"
            else:
                vi = "lô ⛔ có tệp họ này"
            ban = ("`--kho-truoc` ⛔ có bản sớm hơn" if co_kho_truoc else "⛔ khai `--kho-truoc` (không thư mục lô trước)")
            if ho in cho_thieu:
                r.canh_bao.append(f"W-THIEU-01: họ {ho} ({TEN_HO[ho]}): {vi}; ⛔ mượn được — {ban}. Quyết chủ D3: CHO PHÉP thiếu — "
                                  f"vẫn ra ITL/CCR; họ này vào 0 ô ITL/CCR (RI9-04: H1000 · PLT ⛔ vào ô ITL nào ở vòng này)")
            else:
                r.loi.append(f"R-MUON-01: họ {ho} ({TEN_HO[ho]}): {vi}; ⛔ mượn được — {ban}")
        chon.sort(key=lambda d: (d.ngay or "", d.nguon, d.csv_dong))
        r.dong[ho] = chon
    return r


# ───────────────────────────── KHO TẠM ─────────────────────────────
class KhoTam:
    """Kho RIÊNG của MỘT lượt: SQLite (tệp trong thư mục tạm 700) hoặc PostgreSQL (schema riêng, DROP cuối lượt).
    Bảng `ri_<họ>(dong INTEGER, muon TEXT, c0 … cN TEXT)` + `ri_khai(ho, vt, ten)`. ⛔ chạm bảng nào khác.
    `dong` = số thứ tự 1…N của lô (⛔ số dòng CSV — nhiều tệp/nguồn mượn sẽ trùng)."""

    def __init__(self, loai: str = "sqlite", thu_muc: Path | None = None, dsn: str | None = None, ky: str = ""):
        self.loai, self.giu = loai, False
        if loai == "sqlite":
            if thu_muc is None:
                raise LoiRi("kho sqlite cần thư mục tạm")
            self.tep = Path(thu_muc) / "kho_tam.sqlite"
            if self.tep.exists():
                self.tep.unlink()
            self.cn = sqlite3.connect(self.tep)
            self.sc = ""
            self.ph = "?"
        elif loai == "pg":
            import psycopg
            if not dsn:
                raise LoiRi("kho pg cần `--dsn` (⛔ đoán)")
            self.cn = psycopg.connect(dsn, autocommit=True)
            self._chan_kho_that()
            self.sc = f"ri_tam_{ky.replace('-', '')}_{secrets.token_hex(4)}"
            self.cn.execute(f'CREATE SCHEMA "{self.sc}"')
            self.ph = "%s"
        else:
            raise LoiRi(f"kho `{loai}` ⛔ thuộc (sqlite, pg)")

    def _chan_kho_that(self) -> None:
        """⛔ kho staging / sổ thật: `public.fls_itl` tồn tại VÀ có ≥ 1 dòng ⇒ ĐỎ (⛔ tạo schema nào)."""
        r = self.cn.execute("SELECT to_regclass('public.fls_itl') IS NOT NULL").fetchone()[0]
        if r:
            n = self.cn.execute("SELECT count(*) FROM (SELECT 1 FROM public.fls_itl LIMIT 1) x").fetchone()[0]
            if n:
                self.cn.close()
                raise LoiRi("kho đích có `public.fls_itl` ≥ 1 dòng ⇒ kho THẬT/staging ⇒ ⛔ dùng làm kho TẠM")

    def _b(self, ten: str) -> str:
        return f'"{self.sc}"."{ten}"' if self.sc else f'"{ten}"'

    def _x(self, sql: str, tham: tuple | list = ()) -> Any:
        return self.cn.execute(sql, tham)

    def nap(self, ho: str, dong: list[DongLo]) -> None:
        if ho not in HO:
            raise LoiRi(f"họ `{ho}` ⛔ thuộc {HO}")
        mong = ten_cot(ho)
        if "ri_khai" not in self._bang():
            self._x(f"CREATE TABLE {self._b('ri_khai')} (ho TEXT, vt INTEGER, ten TEXT)")
        cot = ", ".join(f"c{i} TEXT" for i in range(len(mong)))
        self._x(f"CREATE TABLE {self._b('ri_' + ho)} (dong INTEGER, muon TEXT, {cot})")
        for i, t in enumerate(mong):
            self._x(f"INSERT INTO {self._b('ri_khai')} VALUES ({self.ph}, {self.ph}, {self.ph})", (ho, i, t))
        sql = f"INSERT INTO {self._b('ri_' + ho)} VALUES ({', '.join([self.ph] * (len(mong) + 2))})"
        rows = [[i + 1, d.muon] + list(d.v) for i, d in enumerate(dong)]
        if self.loai == "sqlite":
            self.cn.executemany(sql, rows)
            self.cn.commit()
        else:
            with self.cn.cursor() as cur:
                cur.executemany(sql, rows)

    def _bang(self) -> set[str]:
        if self.loai == "sqlite":
            return {r[0] for r in self.cn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        return {r[0] for r in self.cn.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = %s", (self.sc,))}

    def doc(self, ho: str) -> list[dict[str, str]]:
        """Họ ⇒ [{`dong`, `muon`, tên cột: giá trị}] theo thứ tự dòng — ĐỌC LẠI từ kho (⛔ từ tệp)."""
        ten = [r[0] for r in self._x(f"SELECT ten FROM {self._b('ri_khai')} WHERE ho = {self.ph} ORDER BY vt", (ho,))]
        if not ten:
            return []
        ra = []
        for r in self._x(f"SELECT * FROM {self._b('ri_' + ho)} ORDER BY dong").fetchall():
            ra.append({"dong": int(r[0]), "muon": r[1] or "", **{t: (r[i + 2] or "") for i, t in enumerate(ten)}})
        return ra

    def dem(self, ho: str) -> int:
        if "ri_" + ho not in self._bang():
            return 0
        return int(self._x(f"SELECT count(*) FROM {self._b('ri_' + ho)}").fetchone()[0])

    def dong(self) -> None:
        try:
            if self.loai == "pg" and not self.giu:
                self.cn.execute(f'DROP SCHEMA IF EXISTS "{self.sc}" CASCADE')
            self.cn.close()
        finally:
            if self.loai == "sqlite" and not self.giu and self.tep.exists():
                self.tep.unlink()


# ───────────────────────────── ĐẦU VÀO của kỳ từ KHO ─────────────────────────────
def _o(v: str) -> str | None:
    v = (v or "").strip()
    return v or None


def dung_dau_vao(kho: KhoTam, ky: str, so_dong_chon: dict[str, int], cho_rong: frozenset[str] = frozenset()) -> dict[str, Any]:
    """Kho TẠM ⇒ `dau_vao` CÙNG hình `tools/dung_bo_thang.py` (để `chay_thang_voi.engine_thang` chạy nguyên) + 4 họ.
    `so_dong_chon[họ]` = số dòng bộ chọn ĐÃ nạp (KHAI) ↔ `kho.dem` (ĐẾM lại). ⛔ tham số đáp án · ⛔ đọc gì ngoài kho."""
    from tools.khuon_dong_bang import _bo_ba_hd1 as BB
    bank = kho.doc("bank")
    ri = []
    for x in bank:
        h7 = [x["Ngày chứng từ"], x["Số chứng từ"], None, x["Đơn vị tiền tệ"], x["PS Nợ"], x["PS Có"], x["Tài khoản"]]
        try:
            no, co = BB._tien(x["PS Nợ"]), BB._tien(x["PS Có"])
        except ValueError:
            no = co = "LOI"
        ri.append({"dong": x["dong"], "thang": ky, "ngay": x["Ngày chứng từ"][:10], "so_ct": _o(x["Số chứng từ"]),
                   "cur": BB._tk(x["Đơn vị tiền tệ"]) or None, "no": no, "co": co, "tk": BB._tk(x["Tài khoản"]) or None,
                   "khoa": BB.khoa_ghep(h7), "id_pmline": _o(x["ID PMLine"]), "noi_dung": _o(x["Diễn giải"]),
                   "cls": {k: _o(x[c]) for k, c in COT_KHOI_BANK.items()}, "le": _o(x["LE"]), "muon": x["muon"],
                   "tho": {c: x[c] for c in LUOC_DO["bank"]}})
    p100 = kho.doc("p100")
    pm = [{"dong": x["dong"], "slip": _o(x["ID PMSlip"]), "line": _o(x["ID PMLine"]),
           "tien": _o(x["Tổng số tiền thanh toán (Transaction Amount)"]), "cur": _o(x["Đơn vị tiền tệ (Currency)"]),
           "status": _o(x["Status_Final"]), "ref_tho": _o(x["Reference number"]), "hd": _o(x["Budget Code (HDCode)"]),
           "cdt1": _o(x["Chủ dự toán (CDT1)"]), "ngay": x["Timestamp"][:10], "muon": x["muon"]} for x in p100]
    ho_khac = {h: kho.doc(h) for h in ("h1000", "plt")}
    nguon = {}
    for h, ds in (("bank", bank), ("p100", p100), ("h1000", ho_khac["h1000"]), ("plt", ho_khac["plt"])):
        nguon[h] = {"so_dong": int(so_dong_chon.get(h, 0)), "dem_dong": kho.dem(h),
                    "van_tay": van_tay([{k: v for k, v in x.items() if k not in ("dong",)} for x in ds]),
                    "cho_rong": h in cho_rong, "muon": sum(1 for x in ds if x["muon"])}
    return {"thang": ky, "khai": {"so_dong_ri": len(ri), "so_dong_pm": len(pm)}, "ri": ri, "pm": pm,
            "h1000": ho_khac["h1000"], "plt": ho_khac["plt"], "nguon": nguon}
