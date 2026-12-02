# -*- coding: utf-8 -*-
"""A1 ĐỀ XUẤT BẢN ÁNH XẠ — `WO-419` (làn B · lát 02/12) · ISP v3.2.3 Step 3 (T1b rút) + Step 45 (AX11 rút) · AP §4.5.2.5 ②.

`de_xuat(noi_dung, ten, ky, ncc) -> dict` — bản K1 *(`khuon_anh_xa.KHOA_BAN`)* trạng thái `DE_XUAT`:
  · `ncc=None` ⇒ CHỈ heuristic bằng mã *(từ đồng nghĩa tên cột Anh/Việt)* — GIẢ tất định, dùng cho bài.
  · `ncc` có ⇒ lời gọi = tên cột + hồ sơ cột do MÃ tính + 3 dòng mẫu ĐÃ CHE *(`che_o`)*; mô hình trả JSON theo K1; MÃ kiểm
    *(`kiem_ban`: `ri` ∈ `LUOC_DO[ho]` · `phep` ∈ `PHEP` · `quy_tac_dau` ∈ `QUY_TAC_DAU` · `mau` ∈ `MAU_TRICH` · cột gốc tồn tại)*.
    Sai ⇒ lùi về heuristic, `ly_do` mang MÃ LÙI có tên *(`canh["ma_lui"]` ∈ `MA_LUI`)* — ⛔ ngoại lệ trần trụi.

⭐ **Tiền ⛔ bao giờ đi qua mô hình** *(QĐ-ITL-154 · AC26 · R-ANHXA-04)*: canh HAI chiều bằng MÃ:
   VÀO — `dau_ro(tệp, lời gọi)` đếm số ô tiền/số của tệp xuất hiện trong lời gọi; > 0 ⇒ ⛔ gửi *(0 byte tới mô hình)*.
   RA  — `dau_ro_dau_ra(tệp, đầu ra)` = rò như trên + chuỗi ≥ 4 chữ số liền / số có dấu nghìn *(AP ②(c))*; > 0 ⇒ bỏ đề xuất.
   Phép đo ra `0` chỉ có nghĩa khi bắt được khi có rò ⇒ bài `test_B2_*CHUNG_MINH_DO*` phá che / phá canh RA để thấy ĐỎ (Đ5).
⭐ **Trần USD 0,20/tệp** *(`TRAN_USD_MOI_TEP`)*: ƯỚC trước khi gửi ≥ trần ⇒ ⛔ gửi · USD THẬT sau lời gọi > trần ⇒ bỏ đầu ra.
   Slug ghim `anthropic/claude-sonnet-5.5` *(`openrouter_mo_hinh.json`, ZDR)*; khoá chỉ từ `OPENROUTER_API_KEY` *(adapter `OpenRouterChat`)*.
⭐ **Tài khoản** *(RR1 01/12, đo bằng SA chỉ-đọc)*: `Tài khoản` ⛔ tra bảng — là `REGEXEXTRACT(Source, "\\|\\s*([A-Z0-9]+)_")`
   ⇒ phép `TRICH` mẫu `TK_TU_SOURCE` ∈ `MAU_TRICH` *(orchestrator chốt 02/12)*; heuristic chỉ đề xuất khi ≥ 90% ô `Source` khớp mẫu.
⭐ **Nhãn Đ4**: `thieu` = cột BẮT BUỘC của họ mà bản ⛔ phủ *(PS Nợ/PS Có coi là phủ khi có `cot_no`+`cot_co` hoặc `cot_tien_co_dau`)* ·
   `chi_phi.so_goi` = số lời gọi ĐÃ gửi · `canh.dau_ro_*` = số GIÁ TRỊ tiền/số của tệp thấy trong văn bản *(⛔ in giá trị)*.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

from fls.agent import hop_dong_4a as hd
from fls.agent import mo_hinh as mh
from fls.nap_csv import _doc_ri
from fls.nap_csv import ho_so_cot as hs
from fls.nap_csv import khai_ho
from fls.nap_csv import khuon_anh_xa as k

GOC = Path(__file__).resolve().parents[2]
TEP_PROMPT = Path(__file__).with_name("prompt") / "A1_de_xuat_anh_xa.md"
SLUG_A1 = "anthropic/claude-sonnet-5.5"
TRAN_USD_MOI_TEP = 0.20           # WO-419 · chủ 01/12: trần MỖI TỆP của lời gọi đề xuất
MAX_TOKEN_RA = 4000
SO_DONG_MAU = 3                   # AP §4.5.2.5 ②b: k = 3 dòng mẫu đã che
NGUONG_TRICH = (9, 10)            # ≥ 90% ô `Source` khớp mẫu mới đề xuất TRICH
MA_LUI = ("JSON_HONG", "SAI_LUOC_DO", "VUOT_TRAN", "LOI_API", "CAM_GOI", "LOI_KHAC", "R-ANHXA-04")
DO_TIN = ("cao", "vừa", "thấp")
#: Độ tin theo cột RI là SỐ ∈ [0, 1] *(orchestrator 02/12: `do_tin` = `{tên cột RI: số}`)*; nhãn chữ ⇒ số: cao 0,9 · vừa 0,6 · thấp 0,3.
SO_TIN = {"cao": 0.9, "vừa": 0.6, "thấp": 0.3}
KHOA_CHUNG = "*"                  # `ly_do["*"]` = lý do chung của cả bản (vd "mô hình trả sai lược đồ")

#: Cột BẮT BUỘC mỗi họ (Q4 chủ chốt 30/11 = A: chỉ khoá giao dịch) — NGUỒN: bank = KEY7 trừ `Diễn giải` (6, AP §4.5.1.5 ②) · FPS =
#: `ID PMLine` + `Reference number` (2, cùng chỗ) · H1000 = KEY7 · PLT chưa khai (chờ chủ ký — C5) ⇒ `None` ⇒ `thieu = None` (KHÔNG ĐO ĐƯỢC, ⛔ coi là đủ — R-DU-06).
#: ⭐ R1-01 (KQ-421): DẪN XUẤT = nguồn ∩ `LUOC_DO[ho]` — cột ⛔ thuộc lược đồ RI của họ thì ⛔ có cách phủ ⇒ đòi nó là báo thiếu VĨNH VIỄN
#:   (H1000: KEY7 7 cột − `Số chứng từ` − `Diễn giải` = 5). Bài ghim `BAT_BUOC[ho] ⊆ LUOC_DO[ho]` ∀ ho. `ri_can.py` (AX11) tới thì thay nguồn, giữ phép ∩.
_BAT_BUOC_GOC: dict[str, tuple[str, ...] | None] = {
    "bank": tuple(c for c in khai_ho.KEY7 if c != "Diễn giải"),
    "cash": tuple(c for c in khai_ho.KEY7 if c != "Diễn giải"),          # cùng khuôn bank (A1-04), khác `Sổ`
    "p100": ("ID PMLine", "Reference number"),
    "pe": ("ID PESlip", "ID PELine"),                                    # 4A1: khoá dòng PE (script 214: R = ID PESlip · S = ID PELine)
    "pi": ("ID PISlip", "ID PILine"),                                    # 4A1: khoá dòng PI (script 215: S = ID PISlip · T = ID PILine)
    "h1000": khai_ho.KEY7,
    # PLT (4A1 GIẢ ĐỊNH): khoá `Khoá B` (MID 3 cột B, đo SA 02/12 408/408) + `ITL ID` + hai cột tiền — đủ để A2-08 nối khoá và A4-08 cộng Σ
    "plt": ("Khoá B", "ITL ID", "PE Amount", "PM Amount"),
}


def _dan_xuat_bat_buoc() -> dict[str, tuple[str, ...] | None]:
    ld = luoc_do()
    return {ho: (None if goc is None else tuple(c for c in goc if c in ld[ho])) for ho, goc in _BAT_BUOC_GOC.items()}


TEN_NO_CO = ("PS Nợ", "PS Có")


# ───────────────────────────── lược đồ RI (4A1: `hop_dong_4a.RI_*` qua `_doc_ri.LUOC_DO`) ─────────────────────────────
def luoc_do() -> dict[str, tuple[str, ...]]:
    """`_doc_ri.LUOC_DO` = `hop_dong_4a.RI_*` THEO HỌ (7 họ) — MỘT nguồn. ⛔ `ri_thang.LUOC_DO` (đường cũ, 4 họ)."""
    return _doc_ri.LUOC_DO


HO_PS = ("bank", "cash", "h1000")              # họ có PS Nợ / PS Có (= `chuan_hoa.HO_PS`)
HO_4A = _doc_ri.HO_4A


BAT_BUOC: dict[str, tuple[str, ...] | None] = _dan_xuat_bat_buoc()


# ───────────────────────────── che ô theo HÌNH DẠNG ─────────────────────────────
_MAU_NGAY_TRONG_CHU = re.compile(r"(\b\d{1,2}[/.]\d{1,2}[/.]\d{4}\b|\b\d{4}-\d{2}-\d{2}\b)")
#: Lớp ký tự gom nhóm: `.` `,` + dấu nháy đơn thẳng/cong (kiểu Thuỵ Sĩ `1'234'567`) + NBSP/NNBSP — MỘT chỗ cho `che_o`, `tap_ro`, `dau_ro` (R1-07).
_NHOM = "[\\d.,'\u2019\u00a0\u202f]"
_CUM_SO = re.compile(rf"\d{_NHOM}*\d|\d")


def _chu_so_9(s: str) -> str:
    return "".join("9" if c.isdigit() else c for c in s)


def che_o(gia_tri: str, kieu: str) -> str:
    """Che MỘT ô theo HÌNH DẠNG của ô (⛔ theo danh sách cột): `so` ⇒ chữ số→9 · `ngay` ⇒ chữ số→9 · `chu` ⇒ email · điện thoại · tên
    người · cụm số ≥ 4 chữ số (kể cả dấu nghìn, kể cả dính chữ) ⇒ thẻ; ngày TRONG chữ giữ hình dạng. `chu` mặc định cho kiểu lạ."""
    t = gia_tri or ""
    if kieu in ("so", "ngay"):
        return _chu_so_9(t)
    from fls.agent.che import che_noi_dung                     # noqa: PLC0415 — bộ che NFR-I13 dùng lại, ⛔ viết lần hai
    t, _ = che_noi_dung(t)
    phan = _MAU_NGAY_TRONG_CHU.split(t)
    for i in range(0, len(phan), 2):                           # chỉ phần NGOÀI ngày
        phan[i] = _CUM_SO.sub(lambda m: "<SO>" if len(re.sub(r"\D", "", m.group())) >= 4 else m.group(), phan[i])
    for i in range(1, len(phan), 2):
        phan[i] = _chu_so_9(phan[i])
    return "".join(phan)


# ───────────────────────────── canh tiền R-ANHXA-04 ─────────────────────────────
_RO_RA_SO_LIEN = re.compile(r"\d{4,}")
_RO_RA_NGHIN = re.compile(r"\d{1,3}(?:[.,]\d{3})+")


def _chu_so_cua(m: str) -> set[str]:
    """Một cụm số ⇒ {chỉ chữ số; phần nguyên (bỏ đuôi thập phân 1–2 chữ số)} — chỉ giữ ≥ 4 chữ số."""
    d = re.sub(r"\D", "", m)
    ra = {d}
    t = re.match(r"^(.*\d)[.,](\d{1,2})$", m)
    if t:
        ra.add(re.sub(r"\D", "", t.group(1)))
    return {x for x in ra if len(x) >= 4}


def tap_ro(noi_dung: bytes) -> set[str]:
    """Tập chuỗi chữ số CỦA TỆP mà mô hình ⛔ được thấy: mọi ô trong cột SỐ + mọi cụm ≥ 4 chữ số trong cột CHỮ (diễn giải · mã · số TK).
    Cột NGÀY và cột CẤM ⛔ vào (cột cấm đã bị bỏ trước khi đọc). Chỉ ≥ 4 chữ số (≤ 3 chữ số ⇒ ⛔ phân biệt được với chữ thường)."""
    rows, _ = hs.doc_csv(noi_dung)
    try:
        h = hs.tim_hang_tieu_de(rows)
    except hs.KhongThayTieuDe:
        return set()
    p = hs.ho_so(rows, h)
    ra: set[str] = set()
    for c in p["cot"]:
        if c["cam"] or c["kieu"] == "ngay":
            continue
        i = c["vi_tri"]
        for r in rows[h + 1:]:
            o = (r[i] if i < len(r) else "").strip()
            if not o:
                continue
            if c["kieu"] == "so" and hs.la_so(o):
                ra |= _chu_so_cua(o)
            elif c["kieu"] != "so":
                for m in _CUM_SO.finditer(o):
                    ra |= _chu_so_cua(m.group())
                ra |= {x for x in re.findall(r"\d+", o) if len(x) >= 4}
    return ra


def dau_ro(noi_dung: bytes, van_ban: str, an_toan: set[str] | frozenset[str] = frozenset(), *, tap: set[str] | None = None) -> int:
    """Số GIÁ TRỊ tiền/số của tệp thấy trong `van_ban` (⛔ in giá trị). `an_toan` = chữ số của các số do MÃ tự chèn (đếm · vị trí · kỳ) —
    ⚠ giá trị tệp TRÙNG ĐÚNG một số an toàn thì ⛔ phân biệt được (chỗ yếu khai ở BG-420)."""
    rd = tap_ro(noi_dung) if tap is None else tap
    thay: set[str] = set()
    for m in _CUM_SO.finditer(van_ban):
        thay |= _chu_so_cua(m.group())
    thay |= {x for x in re.findall(r"\d+", van_ban) if len(x) >= 4}
    return len((rd & thay) - set(an_toan))


def dau_ro_dau_ra(noi_dung: bytes, van_ban: str, an_toan: set[str] | frozenset[str] = frozenset(), *, tap: set[str] | None = None) -> int:
    """CHIỀU RA: rò như `dau_ro` + mọi chuỗi ≥ 4 chữ số liền / số có dấu nghìn trong đầu ra (AP ②(c)). Đầu ra hợp lệ ⛔ cần số ≥ 4 chữ số."""
    return (dau_ro(noi_dung, van_ban, an_toan, tap=tap)
            + len(_RO_RA_SO_LIEN.findall(van_ban)) + len(_RO_RA_NGHIN.findall(van_ban)))


# ───────────────────────────── từ đồng nghĩa (heuristic) ─────────────────────────────
def chuan_khoa(s: str) -> str:
    """Bỏ dấu · hạ chữ · mọi ký tự không phải chữ/số ⇒ cách."""
    n = unicodedata.normalize("NFD", (s or "").replace("đ", "d").replace("Đ", "D"))
    n = "".join(c for c in n if unicodedata.category(c) != "Mn").casefold()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", n).split())


_NGAY = ("transaction date", "date", "posting date", "booking date", "value date", "txn date", "ngay chung tu", "ngay giao dich", "ngay thanh toan",
         "ngay hach toan", "ngay", "timestamp")
_SO_CT = ("reference number", "reference", "ref", "ref no", "reference no", "so chung tu", "so tham chieu", "ma giao dich",
          "transaction id", "transaction number")
_DIEN_GIAI = ("description", "details", "narrative", "memo", "remarks", "dien giai", "noi dung", "noi dung giao dich")
_TIEN_TE = ("currency", "ccy", "don vi tien te", "loai tien", "tien te")
_NO = ("debit", "debit amount", "ps no", "phat sinh no", "no", "ghi no", "withdrawal", "money out", "tien ra", "rut tien")
_CO = ("credit", "credit amount", "ps co", "phat sinh co", "co", "ghi co", "deposit", "money in", "tien vao", "nop tien")
_CO_DAU = ("amount", "so tien", "transaction amount", "value", "gia tri")
_NGUON = ("source", "nguon")
_NUM = ("num",)
_BANK_DN = {"Ngày chứng từ": _NGAY, "Số chứng từ": _SO_CT, "Diễn giải": _DIEN_GIAI, "Đơn vị tiền tệ": _TIEN_TE, "Tài khoản": _NGUON, "Num": _NUM}
_KHOANG_DV = ("thoi diem bat dau su dung dich vu", "thoi diem ket thuc su dung dich vu")
#: RI → từ đồng nghĩa, THEO HỌ (cùng tên Anh có thể là cột khác nhau ở họ khác: `Reference number` bank = Số chứng từ · FPS = chính nó).
#: ⭐ 4A1: tên RI của `pe` · `pi` = tiêu đề THẬT `PE_Unpivot` · `PI_Unpivot` (đo SA 02/12; orchestrator chọn (b) @ b0fad1f) ⇒ khoá ở đây TRÙNG tiêu đề thật.
DONG_NGHIA: dict[str, dict[str, tuple[str, ...]]] = {
    "bank": dict(_BANK_DN),
    "cash": dict(_BANK_DN),
    "h1000": {"Ngày chứng từ": _NGAY, "Đơn vị tiền tệ": _TIEN_TE},
    "p100": {"Timestamp": ("timestamp", "time stamp", "thoi gian", "ngay thanh toan", "ngay lap"),
             "ID PMLine": ("id pmline", "pm line id", "pmline", "ma dong pm", "id dong pm", "ma pm line"),
             "ID PMSlip": ("id pmslip", "pm slip id", "ma phieu pm", "ma chung tu pm"),
             "Reference number": ("reference number", "reference no", "so tham chieu", "ma tham chieu"),
             "Status_Final": ("status final", "status", "trang thai", "tinh trang"),
             "Đơn vị tiền tệ (Currency)": _TIEN_TE,
             "Tổng số tiền thanh toán (Transaction Amount)": ("transaction amount", "amount", "so tien", "tong so tien",
                                                              "so tien thanh toan", "tong so tien thanh toan"),
             "Budget Code (HDCode)": ("budget code", "hdcode", "hd code", "ma ngan sach", "ma hd"),
             "Chủ dự toán (CDT1)": ("cdt1", "chu du toan")},
    "pe": {"ID PESlip": ("id peslip",), "ID PELine": ("id peline",),
           "Mã đối tác (ID Payee)": ("ma doi tac id payee", "id payee", "payee"),
           "Loại giao dịch (Payment Type)": ("loai giao dich payment type", "payment type"),
           "Budget Code (HDCode)": ("budget code hdcode", "budget code", "hdcode"),
           "Chủ dự toán (CDT1)": ("chu du toan cdt1", "cdt1"),
           "Thời điểm bắt đầu sử dụng dịch vụ": (_KHOANG_DV[0],), "Thời điểm kết thúc sử dụng dịch vụ": (_KHOANG_DV[1],),
           "Số tiền cần thanh toán": ("so tien can thanh toan",),
           "Đơn vị tiền tệ (Currency)": _TIEN_TE, "Status_Final": ("status final",)},
    "pi": {"ID PISlip": ("id pislip",), "ID PILine": ("id piline",), "ID PELine": ("id peline",),
           "Thời điểm bắt đầu sử dụng dịch vụ": (_KHOANG_DV[0],), "Thời điểm kết thúc sử dụng dịch vụ": (_KHOANG_DV[1],),
           "File đính kèm: Hóa đơn": ("file dinh kem hoa don",), "File đính kèm: Khác": ("file dinh kem khac",),
           "Ghi chú (nếu có)": ("ghi chu neu co", "ghi chu"),
           "Budget Code (HDCode)_PI": ("budget code hdcode pi", "budget code pi"),
           "Chủ dự toán (CDT1)": ("chu du toan cdt1", "cdt1"),
           "Số tiền cần thanh toán": ("so tien can thanh toan",), "Status_Final": ("status final",)},
    "plt": {"Khoá B": ("dien giai",), "Mã đối tác (ID Payee)": ("ma doi tac id payee", "id payee"),
            "ITL ID": ("itl id",), "PE Amount": ("pe amount",), "PM Amount": ("pm amount",),
            "No Transactions Per Vendor": ("no transactions per vendor",),
            "PE Cash Date": ("pe cash date",), "PM Cash Date": ("pm cash date",)},
}


def dong_nghia(ho: str) -> dict[str, tuple[str, ...]]:
    """Từ đồng nghĩa của họ + CHÍNH tên cột RI (đã chuẩn khoá) — tệp đã mang tên RI thì khớp thẳng, ⛔ khai lần hai từng tên."""
    ra = {ri: tuple(tu) for ri, tu in DONG_NGHIA[ho].items()}
    for ri in luoc_do()[ho]:
        if ri not in TEN_NO_CO:
            ra[ri] = ra.get(ri, ()) + (chuan_khoa(ri),)
    return ra


def _tim(ten_cot: list[str], tu: tuple[str, ...], da_dung: set[int]) -> int | None:
    kh = [chuan_khoa(t) for t in ten_cot]
    for t in tu:                                              # ưu tiên theo thứ tự từ (tên đầy đủ trước tên ngắn)
        for i, x in enumerate(kh):
            if x == t and i not in da_dung and ten_cot[i] and not hs.la_cot_cam(ten_cot[i]):
                return i
    return None


def ty_le_khop_mau_hang(rows: list[list[str]], h: int, ten_goc: str, mau: str) -> tuple[int, int]:
    """(số ô khớp mẫu, số ô có chữ) của cột `ten_goc` — mẫu ∈ `MAU_TRICH`, nhóm 1 khác rỗng. Cột ⛔ tồn tại ⇒ (0, 0)."""
    ten = hs.ten_cot(rows, h)
    if ten_goc not in ten:
        return 0, 0
    i = ten.index(ten_goc)
    re_ = re.compile(k.MAU_TRICH[mau])
    khop = co = 0
    for r in rows[h + 1:]:
        o = (r[i] if i < len(r) else "").strip()
        if not o:
            continue
        co += 1
        m = re_.search(o)
        if m and m.group(1):
            khop += 1
    return khop, co


def ty_le_khop_mau(noi_dung: bytes, ten_goc: str, mau: str) -> tuple[int, int]:
    rows, _ = hs.doc_csv(noi_dung)
    return ty_le_khop_mau_hang(rows, hs.tim_hang_tieu_de(rows), ten_goc, mau)


# ───────────────────────────── khung bản + kiểm ─────────────────────────────
def _thieu(ho: str, ban: dict) -> list[str] | None:
    bb = BAT_BUOC.get(ho)
    if bb is None:
        return None
    phu = {c["ri"] for c in ban["cot"] if c.get("phep") != "BO" and c.get("ri")}
    if (ban.get("cot_no") and ban.get("cot_co")) or ban.get("cot_tien_co_dau"):
        phu |= set(TEN_NO_CO)
    return [c for c in bb if c not in phu]


def kiem_ban(ban: Any, ten_cot_goc: list[str], ho_bat_buoc: str | None = None) -> list[str]:
    """Kiểm LƯỢC ĐỒ ĐÓNG của một bản (từ mô hình HAY heuristic). Trả danh sách MÃ lỗi ngắn — ⛔ lặp lại chuỗi do mô hình viết."""
    if not isinstance(ban, dict):
        return ["bản không phải đối tượng JSON"]
    loi: list[str] = []
    ten = {t for t in ten_cot_goc if t}
    ho = ban.get("ho")
    if ho not in HO_4A:
        return ["`ho` ngoài danh mục HO"]
    if ho_bat_buoc is not None and ho != ho_bat_buoc:
        return ["`ho` khác họ bắt buộc do chủ chọn"]
    ld = luoc_do()[ho]
    cot = ban.get("cot")
    if not isinstance(cot, list):
        return ["`cot` không phải danh sách"]
    thay_ri: set[str] = set()
    for n, c in enumerate(cot):
        if not isinstance(c, dict):
            loi.append(f"cot[{n}] không phải đối tượng")
            continue
        if not set(c) <= set(k.KHOA_COT):
            loi.append(f"cot[{n}] có khoá ngoài KHOA_COT")
        ph, ri, goc = c.get("phep"), c.get("ri"), c.get("goc")
        if ph not in k.PHEP:
            loi.append(f"cot[{n}].phep ngoài PHEP")
            continue
        if ph != "BO":
            if ri in TEN_NO_CO:                                # R1-02 (K1 · R-ANHXA-09): PS Nợ/PS Có ⛔ khai bằng phép — chỉ qua `quy_tac_dau`
                loi.append(f"cot[{n}].ri là PS Nợ/PS Có — R-ANHXA-09: chỉ khai bằng quy_tac_dau + cot_no/cot_co")
            elif ri not in ld:
                loi.append(f"cot[{n}].ri ngoài LUOC_DO[{ho}]")
            elif ri in thay_ri:
                loi.append(f"cot[{n}].ri trùng")
            else:
                thay_ri.add(ri)
        if ph != "HANG" and goc not in ten:
            loi.append(f"cot[{n}].goc không có ở tiêu đề tệp")
        elif ph != "HANG" and hs.la_cot_cam(goc):
            loi.append(f"cot[{n}].goc là cột CẤM")
        if ph == "NGAY" and c.get("thu_tu") not in k.THU_TU_NGAY:
            loi.append(f"cot[{n}].thu_tu ngoài THU_TU_NGAY")
        if ph == "HANG" and not isinstance(c.get("gia_tri"), str):
            loi.append(f"cot[{n}].gia_tri thiếu cho HANG")
        if ph == "TRA" and not isinstance(c.get("bang_tra"), str):
            loi.append(f"cot[{n}].bang_tra thiếu cho TRA")
        if ph == "TRICH" and not (isinstance(c.get("mau"), str) and c["mau"] in k.MAU_TRICH):
            loi.append(f"cot[{n}].mau ngoài MAU_TRICH")
        if ph == "TRICH" and ri == "Tài khoản":                  # A1-04: `Tài khoản` = NGUYÊN chuỗi Source; REGEX chỉ vào `Mã TK`
            loi.append(f"cot[{n}]: `Tài khoản` ⛔ TRICH — A1-04: `Tài khoản` = nguyên Source, REGEX chỉ vào `Mã TK`")
    qt = ban.get("quy_tac_dau")
    if qt is None:
        if ho in HO_PS:
            loi.append("`quy_tac_dau` vắng ở họ có PS Nợ/PS Có")
    elif qt not in k.QUY_TAC_DAU:
        loi.append("`quy_tac_dau` ngoài QUY_TAC_DAU")
    elif qt == "SD-5":
        if ban.get("cot_tien_co_dau") not in ten:
            loi.append("SD-5 thiếu `cot_tien_co_dau` hợp lệ")
    else:
        no, co = ban.get("cot_no"), ban.get("cot_co")
        if no not in ten or co not in ten or no == co:
            loi.append("SD-1…4 cần `cot_no` ≠ `cot_co` đều có ở tiêu đề")
    for t in ("cot_no", "cot_co", "cot_tien_co_dau"):
        v = ban.get(t)
        if v is not None and (v not in ten or hs.la_cot_cam(v)):
            loi.append(f"`{t}` không hợp lệ")
    bo = ban.get("bo")
    if not isinstance(bo, list) or any(b not in ten for b in bo):
        loi.append("`bo` phải là danh sách tên cột có ở tiêu đề")
    ri_ok = set(ld) | set(TEN_NO_CO)
    ly = ban.get("ly_do")
    if (not isinstance(ly, dict) or not ly or any(not isinstance(a, str) or (a not in ri_ok and a != KHOA_CHUNG) or not isinstance(b, str)
                                                   or not b.strip() or len(b) > 300 for a, b in ly.items())):
        loi.append("`ly_do` phải là {tên cột RI hoặc `*`: một câu}")
    dt = ban.get("do_tin")
    if (not isinstance(dt, dict) or any(a not in ri_ok or isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1
                                        for a, v in dt.items())):
        loi.append("`do_tin` phải là {tên cột RI: số ∈ [0, 1]}")
    return loi


def _khung(ho: str, h: int, ten_cot: list[str], cot: list[dict], qt: str | None, no: str | None, co: str | None, ctcd: str | None,
           bo: list[str], ly_do: dict, do_tin: dict, nguon: str, dang_tien: dict | None = None) -> dict:
    ban = {"phien_ban_luoc_do": k.PHIEN_BAN_LUOC_DO, "ho": ho, "hang_tieu_de": h + 1, "van_tay_khuon": hs.van_tay_khuon(ten_cot),
           "ten_cot_goc": list(ten_cot), "cot": cot, "quy_tac_dau": qt, "cot_no": no, "cot_co": co, "cot_tien_co_dau": ctcd,
           "bo": bo, "ly_do": ly_do, "do_tin": do_tin, "nguon_de_xuat": nguon, "trang_thai": "DE_XUAT",
           "dang_so_tien": dict(dang_tien or {})}
    ban["thieu"] = _thieu(ho, ban)
    return ban


# ───────────────────────────── dạng số + cột cố định (4A1 · A1-05a · A1-04 · A1-10) ─────────────────────────────
#: Cột RI nhận NGÀY / SỐ THEO HỌ (cột ⛔ nằm ở đây ⇒ phép `CHON`). Tên = tên RI của `hop_dong_4a`.
COT_NGAY = {"bank": ("Ngày chứng từ",), "cash": ("Ngày chứng từ",), "h1000": ("Ngày chứng từ",), "p100": ("Timestamp",),
            "pe": ("Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ"),
            "pi": ("Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ"),
            "plt": ("Thời điểm bắt đầu sử dụng dịch vụ", "PE Cash Date", "PM Cash Date")}
COT_SO = {"p100": ("Tổng số tiền thanh toán (Transaction Amount)",), "pe": ("Số tiền cần thanh toán",), "pi": ("Số tiền cần thanh toán",),
          "plt": ("PE Amount", "PM Amount")}
#: Dạng số khi tệp ⛔ có bằng chứng nào: cả 2 sổ gốc (Bank · Cash) locale `en_US` (đo SA 02/12 — `#,##0.00` · `#,##0`) ⇒ `US`.
DANG_SO_MAC_DINH = "US"
#: THỨ TỰ NGÀY MẶC ĐỊNH khi tệp ⛔ có bằng chứng (ô `a/b/YYYY` mơ hồ HOẶC cột ⛔ phải ngày đầy đủ). [ĐO SA 02/12 — CHỈ hình dạng + số đếm]
#:   `Bank Transactions` A: 6.244 ô chắc MD · 0 DM · 4.732 mơ hồ · `Cash Ledger` A: 1.349 MD · 0 DM · 829 mơ hồ · `PM_Unpivot` A: 2.185 MD · 0 DM ·
#:   1.724 mơ hồ ⇒ MD (locale en_US) · `PE`/`PI` kỳ dịch vụ `YYYYMM`/`M/YYYY` ⇒ YMD · `MID 3` kỳ `YYYYMM` ⇒ YMD, `PE/PM Cash Date` `M/dd/yyyy` ⇒ MD ·
#:   `1.3 Ledger` `dd-Mon-yy` ⇒ (YMD đọc được `D-Mon-YY`).
THU_TU_NGAY_MAC_DINH: dict = {"bank": "MD", "cash": "MD", "p100": "MD", "pe": "YMD", "pi": "YMD", "h1000": "YMD",
                              ("plt", "Thời điểm bắt đầu sử dụng dịch vụ"): "YMD", ("plt", "PE Cash Date"): "MD", ("plt", "PM Cash Date"): "MD"}
#: Cash luôn ngày `MM/dd/yyyy` (script 203 ghi `setNumberFormat("MM/dd/yyyy")`) ⇒ thứ tự `MD` cố định, ⛔ suy.
THU_TU_NGAY_CO_DINH = {"cash": "MD"}
#: `Loại sổ` · `Nhóm` do NGƯỜI chọn (một khuôn dùng chung nhiều tab ⇒ ⛔ suy từ nội dung); đề xuất để TRỐNG ⇒ `chuan_hoa` đòi điền (R-ANHXA-09).
HANG_NGUOI_CHON = {"h1000": ("Loại sổ", hd.LOAI_SO_H1000), "plt": ("Nhóm", hd.NHOM_PLT)}


def suy_dang_so_cot(rows: list[list[str]], h: int, i: int) -> tuple[str, str, int, int]:
    """Cột số thứ `i` ⇒ (dạng đề xuất, nguồn ∈ `bang_chung`/`troi`/`mac_dinh`, số ô bằng chứng US, số ô bằng chứng VN). Suy từ CẢ CỘT
    (`suy_dang_so`, R0): US/VN theo bằng chứng · trộn ⇒ dạng có NHIỀU ô hơn (hoà ⇒ US) và `troi` · ⛔ bằng chứng ⇒ `mac_dinh` (US)."""
    gt = [(r[i] if i < len(r) else "") for r in rows[h + 1:] if any(c.strip() for c in r)]
    d, n_us, n_vn = _doc_ri.suy_dang_so(gt)
    if d == "XUNG":
        return ("VN" if n_vn > n_us else "US"), "troi", n_us, n_vn
    if d is None:
        return DANG_SO_MAC_DINH, "mac_dinh", n_us, n_vn
    return d, "bang_chung", n_us, n_vn


def gan_dang_so(ban: dict, rows: list[list[str]], h: int, ten_cot: list[str]) -> dict:
    """MÃ điền `dang_so` (phần tử `SO`) + `dang_so_tien` (cột tiền Nợ/Có/x) CHO MỌI bản — heuristic LẪN mô hình (mô hình ⛔ chọn dạng số).
    Đồng thời ghi `ly_do` + hạ `do_tin` khi dạng là mặc định/trộn. `dang_so` ở phần tử ⛔ SO bị gỡ (chỉ cho SO và cột tiền)."""
    ten_idx = {t: i for i, t in enumerate(ten_cot) if t}
    ban["dang_so_tien"] = {}

    def ghi(ri_ly: str, goc: str) -> str:
        i = ten_idx.get(goc)
        if i is None:
            return DANG_SO_MAC_DINH
        d, nguon, n_us, n_vn = suy_dang_so_cot(rows, h, i)
        ly = ban["ly_do"].get(ri_ly)
        if nguon == "bang_chung":
            ghi_ly = f"dạng số {d} suy từ cả cột (bằng chứng US {n_us} ô · VN {n_vn} ô)"
        elif nguon == "troi":
            ghi_ly = f"cột trộn US {n_us} ô + VN {n_vn} ô — lấy {d} (nhiều ô hơn); ô dạng kia sẽ ĐỎ R-ANHXA-08, người duyệt xem lại"
        else:
            ghi_ly = f"⛔ bằng chứng trong cột — mặc định {DANG_SO_MAC_DINH} (2 sổ gốc locale en_US, đo SA 02/12)"
        ban["ly_do"][ri_ly] = (ly + "; " if ly else "") + ghi_ly
        if nguon != "bang_chung":
            ban["do_tin"][ri_ly] = min(ban["do_tin"].get(ri_ly, SO_TIN["vừa"]), SO_TIN["vừa"])
        return d

    for c in ban["cot"]:
        if c.get("phep") == "SO":
            c["dang_so"] = ghi(c["ri"], c["goc"])
        else:
            c.pop("dang_so", None)
    if ban.get("quy_tac_dau") and ban["ho"] in HO_PS:
        nguon_tien = (("cot_tien_co_dau", "PS Nợ"),) if ban["quy_tac_dau"] == "SD-5" else (("cot_no", "PS Nợ"), ("cot_co", "PS Có"))
        for kh, ri_ly in nguon_tien:
            if ban.get(kh):
                ban["dang_so_tien"][ban[kh]] = ghi(ri_ly, ban[kh])
        if ban["quy_tac_dau"] == "SD-5":
            ban["ly_do"]["PS Có"] = ban["ly_do"]["PS Nợ"]
            if "PS Nợ" in ban["do_tin"]:
                ban["do_tin"]["PS Có"] = ban["do_tin"]["PS Nợ"]
    return ban


def ap_cot_co_dinh(ho: str, cot: list[dict]) -> list[dict]:
    """Cột do QUY TẮC (⛔ do mô hình/ tệp): `Sổ` = 112/111 (bank/cash, A1-04) · Cash ngày `MD` (A1-05c) · H1000 `Kỳ lương` = `{KY}` (A1-10) ·
    `Loại sổ`/`Nhóm` để trống khi chưa có. Ghi ĐÈ phần tử cùng `ri` mà mô hình/heuristic đã đặt."""
    cot = [dict(c) for c in cot]
    def dat(ri: str, **kv) -> None:
        for n, c in enumerate(cot):
            if c.get("ri") == ri:
                cot[n] = {"ri": ri, **kv}
                return
        cot.append({"ri": ri, **kv})
    if ho in hd.SO_CUA_HO:
        dat("Sổ", phep="HANG", gia_tri=hd.SO_CUA_HO[ho])
    if ho in THU_TU_NGAY_CO_DINH:
        for c in cot:
            if c.get("phep") == "NGAY" and c.get("ri") in COT_NGAY[ho]:
                c["thu_tu"] = THU_TU_NGAY_CO_DINH[ho]
    if ho == "h1000":
        dat("Kỳ lương", phep="HANG", gia_tri=k.HANG_KY_LO)
    if ho in HANG_NGUOI_CHON:
        ri = HANG_NGUOI_CHON[ho][0]
        if not any(c.get("ri") == ri for c in cot):
            cot.append({"ri": ri, "phep": "HANG", "gia_tri": ""})
    return cot


# ───────────────────────────── heuristic ─────────────────────────────
def nhan_do_tin(tin: dict) -> str:
    """Nhãn chữ của độ tin CHUNG = số thấp nhất của các cột RI (rỗng ⇒ thấp)."""
    if not tin:
        return "thấp"
    m = min(tin.values())
    return "cao" if m >= 0.8 else "vừa" if m >= 0.5 else "thấp"


def _anh_xa_theo_ho(ho: str, rows: list[list[str]], h: int, ten_cot: list[str], profile: dict) -> dict:
    """Ánh xạ heuristic của MỘT họ: chỉ cột RI ∈ `LUOC_DO[ho]` (từ đồng nghĩa của họ ấy + tên RI), quy tắc dấu cho họ có PS Nợ/Có.
    ⭐ 4A1 (A1-04): bank/cash — `Tài khoản` = `CHON` NGUYÊN Source · `Mã TK` = `TRICH TK_TU_SOURCE` trên Source (CHỈ cho CCR) · `Sổ` = `HANG` 112/111.
    Dạng số ⛔ khai ở đây — `gan_dang_so` điền sau (suy cả cột). Trả {cot, qt, no, co, ctcd, bo, ly, tin, mo_ho, da}."""
    da: set[int] = set()
    cot: list[dict] = []
    mo_ho: list[str] = []
    ly: dict[str, str] = {}
    tin: dict[str, float] = {}
    kieu = {c["vi_tri"]: c for c in profile["cot"]}
    cot_ngay = COT_NGAY.get(ho, ())
    cot_so = COT_SO.get(ho, ())
    vi_tri_source: int | None = None
    for ri, tu in dong_nghia(ho).items():
        i = _tim(ten_cot, tu, da)
        if i is None:
            continue
        da.add(i)
        c = kieu.get(i, {})
        ly[ri] = f"Tên cột `{ten_cot[i]}` khớp từ đồng nghĩa của `{ri}`"
        tin[ri] = SO_TIN["cao"]
        if ri in cot_ngay:
            uv = (c.get("dang_ngay") or {}).get("thu_tu_ung_vien") or []
            mac = THU_TU_NGAY_MAC_DINH.get((ho, ri), THU_TU_NGAY_MAC_DINH.get(ho, "DM"))
            tt = uv[0] if len(uv) == 1 else mac
            if ho in THU_TU_NGAY_CO_DINH:                           # thứ tự do `ap_cot_co_dinh` ghi (MỘT chỗ — cả đường mô hình lẫn heuristic)
                ly[ri] += f"; {ho} luôn ngày MM/dd/yyyy (script ghi) — thứ tự cố định MD"
            elif len(uv) > 1:
                mo_ho.append("thứ tự ngày mơ hồ")
                ly[ri] += f"; thứ tự ngày DM/MD mơ hồ — mặc định {mac} theo đo 2 sổ gốc en_US, người duyệt chốt"
                tin[ri] = SO_TIN["thấp"]
            elif len(uv) == 0:
                ly[ri] += f"; ⛔ bằng chứng thứ tự trong cột — mặc định {mac} (đo SA 02/12)"
            cot.append({"ri": ri, "phep": "NGAY", "goc": ten_cot[i], "thu_tu": tt})
        elif ri in cot_so:
            cot.append({"ri": ri, "phep": "SO", "goc": ten_cot[i]})
        else:
            cot.append({"ri": ri, "phep": "CHON", "goc": ten_cot[i]})
            if ho in hd.SO_CUA_HO and ri == "Tài khoản":
                vi_tri_source = i
    qt = no = co = ctcd = None
    if ho in HO_PS:
        i_no, i_co = _tim(ten_cot, _NO, da), None
        if i_no is not None:
            i_co = _tim(ten_cot, _CO, da | {i_no})
        if i_no is not None and i_co is not None:
            da |= {i_no, i_co}
            qt, no, co = "SD-1", ten_cot[i_no], ten_cot[i_co]
            ly["PS Nợ"], ly["PS Có"] = f"Cột `{no}` (Nợ) giữ nguyên — quy tắc dấu SD-1", f"Cột `{co}` (Có) giữ nguyên — quy tắc dấu SD-1"
            tin["PS Nợ"] = tin["PS Có"] = SO_TIN["cao"]
        else:
            i_x = _tim(ten_cot, _CO_DAU, da)
            if i_x is not None:
                da.add(i_x)
                qt, ctcd = "SD-5", ten_cot[i_x]
                ly["PS Nợ"] = ly["PS Có"] = f"Một cột có dấu `{ctcd}` — quy tắc dấu SD-5 (dương = Nợ, âm = Có)"
                tin["PS Nợ"] = tin["PS Có"] = SO_TIN["vừa"]
    if vi_tri_source is not None and not any(c["ri"] == "Mã TK" for c in cot):      # A1-04: Mã TK = REGEX trên Source (CHỈ cho CCR)
        goc = ten_cot[vi_tri_source]
        khop, co_chu = ty_le_khop_mau_hang(rows, h, goc, "TK_TU_SOURCE")
        cot.append({"ri": "Mã TK", "phep": "TRICH", "goc": goc, "mau": "TK_TU_SOURCE"})
        ti = (khop * 100 // co_chu) if co_chu else 0
        ly["Mã TK"] = f"{ti}% ô `{goc}` khớp mẫu TK_TU_SOURCE (mã TK giữa `|` và `_`); ô ⛔ khớp ⇒ Mã TK rỗng + đếm"
        tin["Mã TK"] = SO_TIN["cao"] if co_chu and khop * NGUONG_TRICH[1] >= co_chu * NGUONG_TRICH[0] else SO_TIN["thấp"]
        ly["Tài khoản"] = ly.get("Tài khoản", "") + "; A1-04: Tài khoản = NGUYÊN chuỗi Source"
    cot = ap_cot_co_dinh(ho, cot)
    for c in cot:                                                   # cột do QUY TẮC — nêu lý do + độ tin
        if c["phep"] == "HANG" and c["ri"] not in ly:
            ly[c["ri"]] = (f"A1-04: Sổ = {c['gia_tri']} theo họ {ho}" if c["ri"] == "Sổ" else
                           "A1-10: kỳ lương = kỳ của lô (`{KY}`)" if c["ri"] == "Kỳ lương" else
                           f"`{c['ri']}` do NGƯỜI chọn ({', '.join(HANG_NGUOI_CHON[ho][1])}) — để trống, ⛔ đoán")
            tin[c["ri"]] = SO_TIN["cao"] if c["gia_tri"] else SO_TIN["thấp"]
    bo = [t for i, t in enumerate(ten_cot) if t and i not in da]
    return {"cot": cot, "qt": qt, "no": no, "co": co, "ctcd": ctcd, "bo": bo, "ly": ly, "tin": tin, "mo_ho": mo_ho}


THU_TU_HO = hd.HO_4A      # CHỈ để phá hoà có tên (⛔ mặc định) — hoà ⇒ `ho_chac = False`


def chon_ho(rows: list[list[str]], h: int, ten_cot: list[str], profile: dict) -> tuple[str, bool, dict]:
    """WO-431 · đóng `B0212-R1-06`: CHẤM ĐIỂM cả 4 họ bằng ĐỘ PHỦ cột bắt buộc (`1 − |thieu| / |BAT_BUOC[ho]|`, làm tròn 2 chữ số; PLT chưa khai
    ⇒ `None` = KHÔNG ĐO ĐƯỢC). Họ thắng = (điểm, số cột bắt buộc phủ, số cột RI khớp) cao nhất. Trả (họ, chắc?, {họ: điểm}).
    `chắc` ⇔ thắng NGẶT trước họ nhì VÀ điểm ≥ 0,5 — hoà/thấp ⇒ ⛔ chắc (có `thieu` + lý do). ⛔ tên tệp. ⛔ mặc định bank."""
    top, chac, diem, _tb = _chon_ho_chi_tiet(rows, h, ten_cot, profile)
    return top, chac, diem


def _chon_ho_chi_tiet(rows: list[list[str]], h: int, ten_cot: list[str], profile: dict) -> tuple[str, bool, dict, bool]:
    """(họ thắng, chắc?, điểm, `hoà_bank_cash`) — `hoà_bank_cash` ⇔ hai họ đầu CHÍNH XÁC là {bank, cash}, hoà khoá, điểm ≥ 0,5 (R1-01: tiêu đề ≡ nhau)."""
    diem: dict[str, float | None] = {}
    khoa: dict[str, tuple[float, int, int]] = {}
    for ho in HO_4A:
        am = _anh_xa_theo_ho(ho, rows, h, ten_cot, profile)
        ban = _khung(ho, h, ten_cot, am["cot"], am["qt"], am["no"], am["co"], am["ctcd"], am["bo"], {}, {}, "heuristic")
        bb = BAT_BUOC[ho]
        phu = (len(bb) - len(ban["thieu"])) if bb else 0
        ti = round(phu / len(bb), 2) if bb else None
        diem[ho] = ti
        khoa[ho] = (ti or 0.0, phu, len(am["cot"]) + (2 if am["qt"] else 0))
    xep = sorted(HO_4A, key=lambda x: (khoa[x], -THU_TU_HO.index(x)), reverse=True)
    top, nhi = xep[0], xep[1]
    chac = khoa[top] > khoa[nhi] and khoa[top][0] >= 0.5
    hoa_bc = (not chac) and {top, nhi} == {"bank", "cash"} and khoa[top] == khoa[nhi] and khoa[top][0] >= 0.5
    return top, chac, diem, hoa_bc


def ho_tie_break(rows: list[list[str]], h: int, ten_cot: list[str], profile: dict, ten: str) -> str | None:
    """⭐ R1-01 (orchestrator 02/12): máy HOÀ ĐÚNG bank/cash (tiêu đề ≡ nhau) ⇒ phân xử theo TÊN TỆP (`khuon_anh_xa.ho_theo_ten_tep`); tên ⛔ khớp ⇒ `None`
    (giữ `R-HO-02`). Hoà giữa họ KHÁC ⇒ `None` (⛔ phân xử)."""
    return k.ho_theo_ten_tep(ten) if _chon_ho_chi_tiet(rows, h, ten_cot, profile)[3] else None


def de_xuat_heuristic(rows: list[list[str]], h: int, ten_cot: list[str], profile: dict, nguon: str = "heuristic",
                      ly_lui: str | None = None, ho: str | None = None) -> dict:
    """`ho` có ⇒ BẮT BUỘC họ ấy (chủ chọn); vắng ⇒ `chon_ho` chấm điểm. `canh` mang `ho_bat_buoc` · `ho_diem` · `ho_chac`."""
    diem: dict = {}
    if ho is None:
        ho, chac, diem = chon_ho(rows, h, ten_cot, profile)
        bat_buoc = None
    else:
        chac, bat_buoc = True, ho
    am = _anh_xa_theo_ho(ho, rows, h, ten_cot, profile)
    tin = am["tin"]
    mo_ho = list(am["mo_ho"])
    if not chac:
        mo_ho.append("họ chưa chắc (điểm hoà hoặc thấp)")
        tin = {k_: min(v, SO_TIN["thấp"]) for k_, v in tin.items()}
    ly = dict(am["ly"])
    ban = _khung(ho, h, ten_cot, am["cot"], am["qt"], am["no"], am["co"], am["ctcd"], am["bo"], ly, tin, nguon)
    gan_dang_so(ban, rows, h, ten_cot)
    thieu = ban["thieu"]
    chung = (f"Từ đồng nghĩa tên cột khớp {len(am['cot'])} cột RI" + (f"; còn thiếu {len(thieu)} cột bắt buộc" if thieu else
             ("; đủ cột bắt buộc" if thieu == [] else "; họ này chưa khai cột bắt buộc"))
             + ("; họ do chủ chọn" if bat_buoc else "")
             + (f"; chưa chắc: {', '.join(mo_ho)}" if mo_ho else ""))
    ban["ly_do"][KHOA_CHUNG] = (ly_lui + " — " if ly_lui else "") + chung
    ban["canh"] = {"ho_bat_buoc": bat_buoc, "ho_diem": diem, "ho_chac": chac}
    return ban


# ───────────────────────────── mô hình ─────────────────────────────
def doc_prompt() -> str:
    return TEP_PROMPT.read_text(encoding="utf-8")


def checksum_prompt() -> str:
    """16 hex của prompt A1 (đổi prompt = đổi phiên bản đề xuất; ⛔ nằm trong `skill_ri_thang/` để khỏi đổi checksum agent R0)."""
    return hashlib.sha256(doc_prompt().encode("utf-8")).hexdigest()[:16]


def _tom_tat_cot(c: dict) -> dict:
    return {a: b for a, b in c.items() if b is not None and b != ""}


def dung_yeu_cau(rows: list[list[str]], h: int, ten_cot: list[str], profile: dict, ky: str, slug: str, ho: str | None = None,
                 diem_ho: dict | None = None) -> tuple[dict, set[str]]:
    """(yêu cầu gửi mô hình, tập số AN TOÀN do mã chèn). Mẫu: 3 dòng dữ liệu ĐẦU CÓ chữ, mỗi ô che theo hình dạng + kiểu của CỘT."""
    kieu = {c["vi_tri"]: c.get("kieu", "chu") for c in profile["cot"]}
    cam = {c["vi_tri"] for c in profile["cot"] if c["cam"]}
    mau = []
    for r in [r for r in rows[h + 1:] if any(c.strip() for c in r)][:SO_DONG_MAU]:
        mau.append([None if i in cam else che_o(r[i] if i < len(r) else "", kieu.get(i, "chu")) for i in range(len(ten_cot))])
    ld = luoc_do()
    cac_ho = [ho] if ho else list(HO_4A)                  # họ BẮT BUỘC ⇒ danh mục CHỈ còn họ ấy (mô hình ⛔ thấy họ khác)
    van = {"ky": ky, "hang_tieu_de": h + 1, "ho_bat_buoc": ho, "diem_ho_heuristic": diem_ho if diem_ho is not None else {}, "ten_cot": [{"vi_tri": i, "ten": t, "cam": i in cam} for i, t in enumerate(ten_cot) if t],
           "ho_so": {"so_dong": profile["so_dong"], "cot": [_tom_tat_cot(c) for c in profile["cot"]], "cap_bu_nhau": profile["cap_bu_nhau"]},
           "mau_da_che": mau,
           "danh_muc": {"ho": cac_ho, "cot_ri": {x: list(ld[x]) for x in cac_ho}, "phep": list(k.PHEP),
                        "thu_tu_ngay": list(k.THU_TU_NGAY), "quy_tac_dau": sorted(k.QUY_TAC_DAU), "mau_trich": sorted(k.MAU_TRICH),
                        "bat_buoc": {x: (list(BAT_BUOC[x]) if BAT_BUOC[x] else None) for x in cac_ho}}}
    an_toan = {x for x in re.findall(r"\d+", json.dumps({kk: vv for kk, vv in van.items() if kk != "mau_da_che"}, ensure_ascii=False))
               if len(x) >= 4}
    yc = {"model": slug, "system": doc_prompt(), "max_tokens": MAX_TOKEN_RA,
          "messages": [{"role": "user", "content": json.dumps(van, ensure_ascii=False)}]}
    return yc, an_toan | {x for x in re.findall(r"\d+", doc_prompt()) if len(x) >= 4}


def uoc_usd(yc: dict, slug: str) -> float | None:
    """ƯỚC USD của lời gọi (vào ≈ ký tự/3, ra = trần `max_tokens`) theo bảng giá có NGÀY TRA — cận TRÊN thô, ⛔ nhãn THẬT."""
    g = mh.bang_gia_openrouter().get(slug)
    if not g:
        return None                                            # R1-05 (Đ5): ⛔ đo được ⇒ ĐỎ, ⛔ coi là 0
    vao = math.ceil((len(yc["system"]) + sum(len(m["content"]) for m in yc["messages"])) / 3)
    return (vao * g["vao"] + yc["max_tokens"] * g["ra"]) / 1_000_000


def _mo_escape(van: str) -> str:
    """`\\uXXXX` ⇒ ký tự thật TRƯỚC khi quét số: bản thoát của chữ có dấu (`\\u1ea1`) chứa dãy 4 chữ số giả ⇒ ĐỎ oan."""
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), van)


def _boc_json(van: str) -> Any:
    t = van.strip()
    m = re.match(r"^```(?:json)?\s*(.*?)\s*```$", t, re.S)
    return json.loads(m.group(1) if m else t)


def dung_ncc_that(moi_truong: dict | None = None, client: Any = None, nhat_ky: list | None = None) -> Any:
    """Nhà cung cấp THẬT cho A1: Sonnet 5.5 ghim qua OpenRouter ZDR, trần `TRAN_USD_MOI_TEP`/tệp. Chốt `kiem_chot_that` chạy TRƯỚC khi
    gửi 1 byte; thiếu một ⇒ `CamGoiThat` (⛔ im lặng rơi về GIẢ). Khoá CHỈ từ `OPENROUTER_API_KEY` trong môi trường."""
    return mh.OpenRouterChat(mh.mo_hinh_openrouter(SLUG_A1), co_that=True, effort="medium", che_do="mo", client=client,
                             tran_usd=TRAN_USD_MOI_TEP, tran_usd_mo_hinh=TRAN_USD_MOI_TEP, nhat_ky=nhat_ky, moi_truong=moi_truong)


def _chi_phi(ncc: Any, truoc: int, da_gui: int) -> dict:
    ds = list(getattr(ncc, "nhat_ky", None) or [])[truoc:]
    usd = round(sum(x.chi_phi_usd for x in ds), 6)
    nguon = ("THẬT" if all(x.nguon_usd == mh.NGUON_USD_THAT for x in ds) else "ƯỚC") if ds else "KHÔNG CÓ NHẬT KÝ"
    return {"so_goi": da_gui, "usd": usd, "nguon_usd": nguon}


def _lui(rows, h, ten_cot, profile, ma: str, mo_ta: str, chi_phi: dict, canh: dict, ho: str | None = None) -> dict:
    """Lùi về heuristic CÙNG họ (`ho` bắt buộc ⇒ giữ; vắng ⇒ họ do chính heuristic chấm điểm)."""
    ban = de_xuat_heuristic(rows, h, ten_cot, profile, "heuristic", f"[{ma}] {mo_ta}; đề xuất heuristic thay thế", ho=ho)
    ban["canh"] = {**canh, **ban["canh"], "ma_lui": ma, "do_tin_chung": nhan_do_tin(ban["do_tin"])}
    ban["chi_phi"] = chi_phi
    return ban


class LoiDeXuat(RuntimeError):
    """Lỗi CÓ TÊN (⛔ giá trị ô) — hiện chỉ `R-ANHXA-01` đi qua `ho_so_cot.KhongThayTieuDe`."""


def de_xuat(noi_dung: bytes, ten: str, ky: str, ncc: Any, *, ho: str | None = None) -> dict:
    """⭐ R1-01: `ho` ⛔ có + máy hoà ĐÚNG bank/cash + tên tệp phân xử được (`Cash Ledger` · `Bank Transactions`) ⇒ họ theo tên; `canh.ho_theo_ten_tep` = họ ấy
    (`canh.ho_bat_buoc` vẫn `None` — ⛔ nói dối \"chủ chọn\"). Còn lại xem `_de_xuat`."""
    if ho is None:
        try:
            rows, _ = hs.doc_csv(noi_dung)
            h = hs.tim_hang_tieu_de(rows)
            ten_cot = hs.ten_cot(rows, h)
            tb = ho_tie_break(rows, h, ten_cot, hs.ho_so(rows, h), ten)
        except Exception:                                          # noqa: BLE001 — lỗi đọc đi tiếp ở `_de_xuat` (R-ANHXA-01 có tên)
            tb = None
        if tb is not None:
            ban = _de_xuat(noi_dung, ten, ky, ncc, ho=tb)
            ban["canh"] = {**ban["canh"], "ho_bat_buoc": None, "ho_theo_ten_tep": tb, "ho_chac": True}
            return ban
    ban = _de_xuat(noi_dung, ten, ky, ncc, ho=ho)
    ban["canh"] = {**ban["canh"], "ho_theo_ten_tep": None}
    return ban


def _de_xuat(noi_dung: bytes, ten: str, ky: str, ncc: Any, *, ho: str | None = None) -> dict:
    """Bản K1 trạng thái `DE_XUAT` + `thieu` · `canh` · `chi_phi`. `ten` (tên tệp) ⛔ gửi đi; CHỈ dùng phân xử hoà bank/cash (`de_xuat`).
    Tệp ⛔ có hàng tiêu đề trong 10 hàng đầu ⇒ `KhongThayTieuDe` (R-ANHXA-01) — chưa có bản để đề xuất.
    ⭐ WO-431: `ho` có ⇒ bản BẮT BUỘC họ ấy (heuristic + mô hình; mô hình trả họ khác ⇒ `SAI_LUOC_DO`, lùi heuristic CÙNG họ) ·
    `ho=None` ⇒ heuristic chấm điểm 4 họ theo độ phủ cột bắt buộc (`chon_ho`), mô hình nhận điểm làm GỢI Ý. `ho` ngoài `HO` ⇒ `LoiDeXuat`."""
    if ho is not None and ho not in HO_4A:
        raise LoiDeXuat("`ho` ngoài danh mục HO — ⛔ đề xuất")
    rows, _ = hs.doc_csv(noi_dung)
    h = hs.tim_hang_tieu_de(rows)
    ten_cot = hs.ten_cot(rows, h)
    profile = hs.ho_so(rows, h)
    khong_phi = {"so_goi": 0, "usd": 0.0, "nguon_usd": "-"}
    canh0 = {"ma_lui": None, "dau_ro_vao": 0, "dau_ro_ra": 0, "chat_lieu": "heuristic"}
    if ncc is None:
        ban = de_xuat_heuristic(rows, h, ten_cot, profile, ho=ho)
        ban["canh"], ban["chi_phi"] = {**canh0, **ban["canh"], "do_tin_chung": nhan_do_tin(ban["do_tin"])}, khong_phi
        return ban
    slug = getattr(ncc, "slug", None) or getattr(getattr(ncc, "mo_hinh", None), "ma", None) or SLUG_A1
    tap = tap_ro(noi_dung)
    diem_ho = chon_ho(rows, h, ten_cot, profile)[2] if ho is None else {}
    yc, an_toan = dung_yeu_cau(rows, h, ten_cot, profile, ky, slug, ho, diem_ho)
    van_vao = json.dumps(yc, ensure_ascii=False)
    n_vao = dau_ro(noi_dung, van_vao, an_toan, tap=tap)
    canh = {**canh0, "chat_lieu": "mo_hinh", "dau_ro_vao": n_vao}
    if n_vao:
        return _lui(rows, h, ten_cot, profile, "R-ANHXA-04", f"R-ANHXA-04 (chiều vào): lời gọi mang {n_vao} giá trị ô tiền/số — ⛔ gửi, 0 byte tới mô hình",
                    khong_phi, canh, ho)
    tran = min(TRAN_USD_MOI_TEP, getattr(ncc, "tran_usd", None) or TRAN_USD_MOI_TEP)
    uoc = uoc_usd(yc, slug)
    if uoc is None:
        return _lui(rows, h, ten_cot, profile, "VUOT_TRAN", "không đo được giá của mô hình (ngoài bảng giá ghim) — ⛔ gửi, 0 byte", khong_phi, canh, ho)
    if uoc >= tran:
        return _lui(rows, h, ten_cot, profile, "VUOT_TRAN", f"ước lời gọi ~{uoc:.4f} USD ≥ trần {tran} USD/tệp — ⛔ gửi", khong_phi, canh, ho)
    truoc = len(getattr(ncc, "nhat_ky", None) or [])
    try:
        dap = ncc.goi(yc)
    except mh.VuotTran as e:
        return _lui(rows, h, ten_cot, profile, "VUOT_TRAN", f"adapter chặn theo trần: {str(e)[:120]}", _chi_phi(ncc, truoc, 1), canh, ho)
    except mh.CamGoiThat as e:
        return _lui(rows, h, ten_cot, profile, "CAM_GOI", f"chốt gọi THẬT chặn: {str(e)[:120]}", khong_phi, canh, ho)
    except mh.LoiApi as e:
        return _lui(rows, h, ten_cot, profile, "LOI_API", f"lỗi API: {str(e)[:120]}", _chi_phi(ncc, truoc, 1), canh, ho)
    except Exception as e:                                    # noqa: BLE001 — có TÊN lớp, ⛔ nội dung
        return _lui(rows, h, ten_cot, profile, "LOI_KHAC", f"lỗi {type(e).__name__} khi gọi mô hình", _chi_phi(ncc, truoc, 1), canh, ho)
    cp = _chi_phi(ncc, truoc, 1)
    if cp["usd"] > tran:
        return _lui(rows, h, ten_cot, profile, "VUOT_TRAN", f"USD {cp['nguon_usd']} {cp['usd']:.4f} > trần {tran} USD/tệp — bỏ đầu ra", cp, canh, ho)
    chu = "".join(b.get("text", "") for b in dap.get("content", []) if b.get("type") == "text")
    n_ra = dau_ro_dau_ra(noi_dung, _mo_escape(chu), an_toan, tap=tap)
    canh["dau_ro_ra"] = n_ra
    if n_ra:
        return _lui(rows, h, ten_cot, profile, "R-ANHXA-04", f"R-ANHXA-04 (chiều ra): đầu ra mang {n_ra} chuỗi số/giá trị ô tiền — bỏ đề xuất", cp, canh, ho)
    try:
        d = _boc_json(chu)
    except (ValueError, TypeError):
        return _lui(rows, h, ten_cot, profile, "JSON_HONG", "mô hình trả sai lược đồ: đầu ra không phải JSON", cp, canh, ho)
    if not isinstance(d, dict):
        return _lui(rows, h, ten_cot, profile, "SAI_LUOC_DO", "mô hình trả sai lược đồ: gốc JSON không phải đối tượng", cp, canh, ho)
    cam = [t for t in ten_cot if t and hs.la_cot_cam(t)]
    bo_m = d.get("bo", [])
    if isinstance(bo_m, list):
        bo_m = bo_m + [t for t in cam if t not in bo_m]         # cột CẤM luôn vào `bo` (mô hình ⛔ phải nhớ)
    ly_m, tin_m = d.get("ly_do"), d.get("do_tin")
    if isinstance(ly_m, str):                                 # khoan dung: một câu ⇒ lý do chung
        ly_m = {KHOA_CHUNG: ly_m}
    if isinstance(tin_m, str) and tin_m in SO_TIN and isinstance(d.get("cot"), list):      # nhãn chữ ⇒ số cho mọi cột RI đã chọn
        tin_m = {c["ri"]: SO_TIN[tin_m] for c in d["cot"] if isinstance(c, dict) and c.get("ri")}
    nhap = {"ho": d.get("ho", ho) if ho else d.get("ho"), "cot": d.get("cot"), "quy_tac_dau": d.get("quy_tac_dau"), "cot_no": d.get("cot_no"),
            "cot_co": d.get("cot_co"), "cot_tien_co_dau": d.get("cot_tien_co_dau"), "bo": bo_m, "ly_do": ly_m,
            "do_tin": tin_m}
    loi = kiem_ban(nhap, ten_cot, ho)
    if loi:
        return _lui(rows, h, ten_cot, profile, "SAI_LUOC_DO", f"mô hình trả sai lược đồ ({len(loi)} lỗi: " + "; ".join(loi[:4]) + ")", cp, canh, ho)
    cot_m = ap_cot_co_dinh(nhap["ho"], [_tom_tat_cot(c) for c in nhap["cot"]])      # MÃ ghi đè cột do quy tắc (Sổ · Kỳ lương · Cash MD)
    ban_m = _khung(nhap["ho"], h, ten_cot, cot_m, nhap["quy_tac_dau"], nhap["cot_no"], nhap["cot_co"],
                   nhap["cot_tien_co_dau"], bo_m, dict(nhap["ly_do"]), dict(nhap["do_tin"]), f"a1:{slug}")
    gan_dang_so(ban_m, rows, h, ten_cot)                                         # dạng số do MÃ suy (mô hình ⛔ chọn dạng số)
    ban_m["canh"], ban_m["chi_phi"] = {**canh, "ho_bat_buoc": ho, "ho_diem": diem_ho, "do_tin_chung": nhan_do_tin(ban_m["do_tin"])}, cp
    return ban_m
