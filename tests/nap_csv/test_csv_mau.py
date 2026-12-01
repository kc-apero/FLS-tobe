# -*- coding: utf-8 -*-
"""`WO-407` · ISP v3.2.3 Step 1 · **N0** — bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật).

Ba bài của ISP (mục 6) + các bài canh của chính bước này:

  N0-1  mỗi tệp hợp lệ: số cột (rộng · có tên) = bản khai `fls/nap_csv/khai_ho.py` = chữ của ISP
        (L1 36/38 · dạng 7 7/7 · PM 28/28 · H1000 37/37 · PLT 30/30).
  N0-2  8 tệp lỗi, mỗi tệp ĐÚNG MỘT khiếm khuyết, khai trong tên tệp (một luật T1…T8 một tệp).
  N0-3  `quet_pii_repo` = 0 trên thư mục fixture — và mọi ô là giá trị TỔNG HỢP.
  + sinh lại 2 lần ⇒ cùng sha256 (cả khi `PYTHONHASHSEED` khác) · MỘT bản khai họ (R0 nhập từ `khai_ho`).

⭐ **"Thước đo" T1…T8 ở đây là của FIXTURE, ⛔ phải của `soat_tep`** (bước T1 viết `fls/nap_csv/soat.py`): chúng chỉ đo xem
   *một tệp mẫu có đúng một khiếm khuyết không*. Chúng DÙNG LẠI hàm của R0 (`ri_thang.nhan_ho` · `la_cot_cam` · `chuan_so` ·
   `phan_tich_ngay`) và bản khai `khai_ho` — ⛔ khai lại tên cột / vân tay ở đây (bài `test_CHI_MOT_BAN_KHAI_HO…`).

⭐ Đ3: mọi phép so ra `0`/`100%` đều đếm MẪU SỐ trước (5 tệp hợp lệ · 8 tệp lỗi · mỗi tệp ≥ 1 dòng dữ liệu).
⭐ Đ4: mỗi con số nói nó đếm gì — `rộng` = số ô của hàng tiêu đề (kể cả ô trống) · `có tên` = ô tiêu đề khác rỗng.
⭐ Đ5: bài nào canh một điều kiện đều có đột biến đã chạy (ghi ở `BG-408` §Đột biến); riêng thước đo giá trị tổng hợp
   (`la_tong_hop`) và máy quét PII tự chứng minh đỏ ngay trong bài (`…_bat_duoc_`).
"""
from __future__ import annotations

import ast
import csv
import hashlib
import io
import os
import re
import subprocess
import sys
import warnings
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from pathlib import Path

import pytest

import quet_pii_repo as qp
import ri_thang as rt
import sinh_csv_mau as scm
import sinh_lo_gia as sinh
from fls.bao_cao.gl import TIEN_TE_GL
from fls.nap_csv import khai_ho as kh

GOC = Path(__file__).resolve().parents[2]
THU_MUC = GOC / "tests" / "fixture" / "csv_lo"
KY = scm.KY_MAU

#: ISP v3.2.3 Step 1 · N0-1, CHỮ NGUYÊN VĂN: "L1 36/38 · dạng 7 7/7 · PM 28/28 · H1000 37/37 · PLT 30/30" — (có tên, rộng).
ISP_N0_1 = {"bank": (36, 38), "bank_dang7": (7, 7), "p100": (28, 28), "h1000": (37, 37), "plt": (30, 30)}
#: AP §4.5.2.3 T7 — trần của tệp (một tệp mẫu cỡ KB ⇒ ⛔ chạm trần; thước chỉ để thước đo T7 đủ ba vế của luật).
TRAN_BYTE = 20 * 1024 * 1024
TRAN_DONG = 50_000


# ═════════════════════════════ đọc tệp ═════════════════════════════
def phan_cach(van: str) -> str:
    dong = [d for d in van.splitlines() if d.strip()][:10]
    dem = {c: sum(d.count(c) for d in dong) for c in (",", ";", "\t")}
    return max(dem, key=dem.get) if any(dem.values()) else ","


def doc_hang(raw: bytes) -> list[list[str]]:
    van = raw.decode("utf-8-sig")
    return list(csv.reader(io.StringIO(van, newline=""), delimiter=phan_cach(van)))


def duong_hop_le(dang: str) -> Path:
    return THU_MUC / "hop_le" / scm.TEP_HOP_LE[dang]


def duong_loi(luat: str) -> Path:
    return THU_MUC / "loi" / scm.TEP_LOI[luat][0]


def tat_ca_tep() -> list[Path]:
    return sorted(THU_MUC.rglob("*.csv"))


# ═════════════════════════════ thước đo T1…T8 của FIXTURE ═════════════════════════════
def do_T7(raw: bytes):
    """Mã hoá UTF-8 · dấu phân cách `,` · ≤ 20 MB · ≤ 50.000 dòng. ⇒ (loại, số đo) | None."""
    if len(raw) > TRAN_BYTE:
        return ("vuot_20MB", len(raw))
    if raw.count(b"\n") > TRAN_DONG:
        return ("vuot_50000_dong", raw.count(b"\n"))
    try:
        van = raw.decode("utf-8")
    except UnicodeDecodeError:
        return ("khong_utf8", None)
    if (pc := phan_cach(van)) != ",":
        return ("dau_phan_cach_khac_phay", pc)
    return None


def dang_cua(ten: list[str], ho: str) -> str:
    """Dạng tệp (bank L1 | bank dạng 7 | …) = dạng CÙNG họ có nhiều cột khai nhất mà tiêu đề chứa đủ."""
    ung = [d for d in kh.DANG if kh.HO_CUA_DANG[d] == ho and Counter(c for c in kh.TIEU_DE_DANG[d] if c) <= Counter(ten)]
    return max(ung, key=lambda d: kh.RONG_CO_TEN[d][1])


def o(r: list[str], j: int) -> str:
    return r[j].strip() if j < len(r) else ""


def do_T2(td: list[str], dang: str):
    khai = {rt.chuan_ten(c) for c in kh.TIEU_DE_DANG[dang] if c}
    ngoai = [c for c in td if c.strip() and rt.la_cot_cam(c) and rt.chuan_ten(c) not in khai]
    return ("cot_cam_ngoai_khai", len(ngoai)) if ngoai else None


def do_T3(td: list[str], dang: str):
    khai = list(kh.TIEU_DE_DANG[dang])
    while khai and not khai[-1]:
        khai.pop()
    thuc = [rt.chuan_ten(c) for c in td]
    thuc = [c for c in thuc if not (c and rt.la_cot_cam(c) and c not in khai)]          # cột cấm ngoài khai ⇒ việc của T2
    while thuc and not thuc[-1]:
        thuc.pop()
    if thuc == khai:
        return None
    if thieu := Counter(khai) - Counter(thuc):
        return ("thieu", sum(thieu.values()))
    if thua := Counter(thuc) - Counter(khai):
        return ("thua", sum(thua.values()))
    return ("doi_cho", sum(1 for a, b in zip(thuc, khai) if a != b))


def _cot(td: list[str], ten: str) -> int | None:
    vt = {rt.chuan_ten(c).casefold(): j for j, c in enumerate(td) if c.strip()}
    return vt.get(rt.chuan_ten(ten).casefold())


COT_TIEN_TE = {"bank": "Đơn vị tiền tệ", "p100": "Đơn vị tiền tệ (Currency)", "h1000": "Đơn vị tiền tệ", "plt": "Đơn vị tiền tệ"}
COT_TIEN_THEM = {"plt": ("PE Amount", "PM Amount")}


def do_T4(du: list[list[str]], td: list[str], ho: str):
    """Ô hỏng: ngày ⛔ đọc được · tiền ⛔ là số · tiền tệ ∉ 5 mã. ⇒ (loại, số ô) | None. (⛔ giá trị trong lời)"""
    hong = 0
    for r in du:
        for t in rt.COT_KY[ho][:1] if ho != "plt" else ():
            j = _cot(td, t)
            if j is not None and not rt.phan_tich_ngay(o(r, j))[0]:
                hong += 1
        for t in tuple(rt.COT_TIEN.get(ho, ())) + COT_TIEN_THEM.get(ho, ()):
            j = _cot(td, t)
            if j is not None and (v := rt.chuan_so(o(r, j))[0]):
                try:
                    Decimal(v)
                except InvalidOperation:
                    hong += 1
        if (j := _cot(td, COT_TIEN_TE[ho])) is not None and o(r, j) and o(r, j) not in TIEN_TE_GL:
            hong += 1
    return ("o_hong", hong) if hong else None


def dem_ky(du: list[list[str]], td: list[str], ho: str, ky: str) -> tuple[int, int]:
    """(số dòng THUỘC kỳ, số dòng NGOÀI kỳ) theo kiểu kỳ của họ (`ngay` · `den_het` · `thang`)."""
    dau, cuoi = rt.kiem_thang(ky)
    j = next(j for t in rt.COT_KY[ho] if (j := _cot(td, t)) is not None)
    trong = ngoai = 0
    for r in du:
        iso, _ = rt.phan_tich_ngay(o(r, j))
        if not iso:
            continue
        d = date.fromisoformat(iso)
        kieu = rt.KIEU_KY[ho]
        ok = dau <= d <= cuoi if kieu == "ngay" else d <= cuoi if kieu == "den_het" else (d.year, d.month) == (dau.year, dau.month)
        trong, ngoai = trong + ok, ngoai + (not ok)
    return trong, ngoai


def do_T5(du, td, ho, ky):
    trong, ngoai = dem_ky(du, td, ho, ky)
    return ("0_dong_trong_ky", ngoai) if trong == 0 else None


def do_T6(du):
    trung = sum(v - 1 for v in Counter(tuple(r) for r in du).values() if v > 1)
    return ("dong_trung", trung) if trung else None


def do_tep(raw: bytes, ky: str = KY) -> dict[str, tuple]:
    """Một tệp ⇒ {luật: (loại, số đo)} của các luật T1…T7 BẮT (T8 là luật của LÔ — `do_T8`).
    Thứ tự = đường thật: T7 (trước khi đọc) → T1 (nhận họ) → T2…T6 (cần biết họ). Luật sau chỉ chạy khi luật trước qua."""
    if t7 := do_T7(raw):
        return {"T7": t7}
    hang = doc_hang(raw)
    i, _luat, ho, loi = rt.nhan_ho(hang[:10])
    if loi:
        return {"T1": (loi[0].split(":")[0], None)}                           # `loi` là DANH SÁCH chữ; mã luật đứng trước dấu `:` đầu
    td = hang[i]
    du = [r for r in hang[i + 1:] if any(c.strip() for c in r)]
    dang = dang_cua([rt.chuan_ten(c) for c in td if c.strip()], ho)
    ra = {}
    for ma, kq in (("T2", do_T2(td, dang)), ("T3", do_T3(td, dang)), ("T4", do_T4(du, td, ho)),
                   ("T5", do_T5(du, td, ho, ky)), ("T6", do_T6(du))):
        if kq:
            ra[ma] = kq
    return ra


def do_T8(lo: list[bytes]):
    """Luật của LÔ: bank + FPS (`p100`) ⇒ họ còn THIẾU (đã sắp) | None."""
    co = {rt.nhan_ho(doc_hang(b)[:10])[2] for b in lo}
    thieu = sorted({"bank", "p100"} - co)
    return ("thieu_ho", tuple(thieu)) if thieu else None


# ═════════════════════════════ N0-1 · tiêu đề = bản khai ═════════════════════════════
@pytest.mark.parametrize("dang", kh.DANG)
def test_N0_1_tep_hop_le_so_cot_co_ten_va_rong_bang_ban_khai_va_chu_ISP(dang):
    """`rộng` = số ô của hàng tiêu đề (kể cả ô trống) · `có tên` = ô khác rỗng; đo trên TỆP, so với CẢ bản khai LẪN chữ ISP."""
    hang = doc_hang(duong_hop_le(dang).read_bytes())
    td = hang[kh.SO_HANG_TREN[dang]]
    rong, co_ten = len(td), len([c for c in td if c.strip()])
    assert (rong, co_ten) == kh.RONG_CO_TEN[dang], (dang, rong, co_ten, kh.RONG_CO_TEN[dang])
    assert (co_ten, rong) == ISP_N0_1[dang], (dang, co_ten, rong, ISP_N0_1[dang])


@pytest.mark.parametrize("dang", kh.DANG)
def test_N0_1_tieu_de_dung_chu_ban_khai_tung_vi_tri(dang):
    hang = doc_hang(duong_hop_le(dang).read_bytes())
    assert tuple(hang[kh.SO_HANG_TREN[dang]]) == kh.TIEU_DE_DANG[dang]


@pytest.mark.parametrize("dang", kh.DANG)
def test_N0_1_moi_tep_hop_le_duoc_nhan_dung_ho_bang_van_tay_o_dung_hang(dang):
    """Nhận họ bằng VÂN TAY tiêu đề (`LUAT_NHAN` của `khai_ho`), ⛔ theo tên tệp; hàng tiêu đề nằm sau đúng
    `SO_HANG_TREN` hàng đệm (bank 2 · dạng 7 1 · FPS 1 · H1000 2 · PLT 6 — AP §4.5.2.1 'xuất CSV giữ các hàng trên tiêu đề')."""
    hang = doc_hang(duong_hop_le(dang).read_bytes())
    i, _luat, ho, loi = rt.nhan_ho(hang[:10])
    assert not loi, loi
    assert (i, ho) == (kh.SO_HANG_TREN[dang], kh.HO_CUA_DANG[dang])


def test_N0_1_mau_so_5_dang_hop_le_moi_tep_co_dong_du_lieu():
    """Đ3: phép so ra 'xanh' phải đứng trên tập KHÔNG RỖNG."""
    assert len(kh.DANG) == 5 and set(scm.TEP_HOP_LE) == set(kh.DANG)
    for dang in kh.DANG:
        hang = doc_hang(duong_hop_le(dang).read_bytes())
        du = [r for r in hang[kh.SO_HANG_TREN[dang] + 1:] if any(c.strip() for c in r)]
        assert len(du) >= 10, (dang, len(du))


def test_N0_1_ban_khai_hai_nguon_tai_lieu_AP_khop_ma_khai_ho():
    """Đ2: so HAI NGUỒN (tài liệu ↔ mã). AP §4.5.2.1 (bảng 'bốn họ × cột') ↔ `khai_ho`: hàng tiêu đề · rộng · có tên."""
    bang = bang_ap("v32-2-1")
    nhan = {"bank": "bank", "bank_dang7": "bank (dạng 7)", "p100": "FPS", "h1000": "H1000", "plt": "PLT"}
    for dang in kh.DANG:
        hang = [r for r in bang if r and r[0] == nhan[dang]]
        assert len(hang) == 1, (dang, len(hang))                           # Đ3/Đ5: khớp 0 hoặc ≥ 2 lần ⇒ ĐỎ
        r = hang[0]
        rong, co_ten = kh.RONG_CO_TEN[dang]
        assert r[2] == str(kh.SO_HANG_TREN[dang] + 1), (dang, r[2])          # AP đếm hàng từ 1
        assert r[3].startswith(f"{rong} · {co_ten}"), (dang, r[3])


def test_N0_1_ban_khai_rong_co_ten_khop_so_dem_tu_chinh_danh_sach_cot():
    """Hai chỗ trong CÙNG `khai_ho`: con số khai (đo ở AP) ↔ số đếm từ danh sách tên — lệch ⇒ ai đó sửa một nửa."""
    for dang in kh.DANG:
        td = kh.TIEU_DE_DANG[dang]
        assert (len(td), len([c for c in td if c])) == kh.RONG_CO_TEN[dang], dang


# ═════════════════════════════ N0-2 · tám tệp lỗi ═════════════════════════════
LUAT = ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8")
#: (loại, số đo) mong của MỖI tệp lỗi — khai TRƯỚC (Đ5), ⛔ đọc ngược từ mã sinh.
KY_VONG = {
    "T1": ("T1", ("R-NHAN-HO-02", None)),
    "T2": ("T2", ("cot_cam_ngoai_khai", 1)),
    "T3": ("T3", ("doi_cho", 2)),
    "T4": ("T4", ("o_hong", 1)),
    "T5": ("T5", ("0_dong_trong_ky", None)),            # số đo = số dòng NGOÀI kỳ; so với số dòng dữ liệu ở bài riêng
    "T6": ("T6", ("dong_trung", 1)),
    "T7": ("T7", ("dau_phan_cach_khac_phay", ";")),
}


def test_N0_2_dung_8_tep_loi_mot_luat_mot_tep_ten_tep_mang_ma_luat():
    assert tuple(scm.TEP_LOI) == LUAT
    ten = [scm.TEP_LOI[l][0] for l in LUAT]
    assert len(set(ten)) == 8 and all(t.startswith(f"{l}_") and t.endswith(".csv") for l, t in zip(LUAT, ten)), ten
    tren_dia = sorted(p.name for p in (THU_MUC / "loi").glob("*"))
    assert tren_dia == sorted(ten), (tren_dia, ten)                           # ⛔ tệp thừa · ⛔ tệp thiếu


@pytest.mark.parametrize("luat", ["T1", "T2", "T3", "T4", "T5", "T6", "T7"])
def test_N0_2_tep_loi_vi_pham_DUNG_luat_cua_no_va_khong_luat_nao_khac(luat):
    ra = do_tep(duong_loi(luat).read_bytes())
    ma, mong = KY_VONG[luat]
    assert set(ra) == {ma}, f"{scm.TEP_LOI[luat][0]}: bắt {ra}"
    if mong[1] is not None:
        assert ra[ma] == mong, (ra, mong)
    else:
        assert ra[ma][0] == mong[0], (ra, mong)


def test_N0_2_T5_tep_loi_co_dong_nhung_0_dong_trong_ky_khong_phai_tep_rong():
    """Đ3: '0 dòng trong kỳ' phải là KẾT QUẢ của một tệp CÓ dòng — ⛔ tệp rỗng giả làm lỗi kỳ."""
    hang = doc_hang(duong_loi("T5").read_bytes())
    i, _l, ho, _e = rt.nhan_ho(hang[:10])
    du = [r for r in hang[i + 1:] if any(c.strip() for c in r)]
    assert dem_ky(du, hang[i], ho, KY) == (0, len(du)) and len(du) >= 10


def test_N0_2_T8_la_luat_cua_LO_tep_T8_tu_no_sach_con_lo_chi_co_no_thieu_FPS():
    """T8 ('đủ họ cho chuỗi: bank + FPS') là luật của LÔ ⇒ khiếm khuyết nằm ở LÔ, ⛔ ở byte: tệp là bank hợp lệ đứng MỘT MÌNH."""
    raw = duong_loi("T8").read_bytes()
    assert do_tep(raw) == {}                                                  # byte sạch: T1…T7 im
    assert do_T8([raw]) == ("thieu_ho", ("p100",))                            # lô [tệp] thiếu FPS
    assert rt.nhan_ho(doc_hang(raw)[:10])[2] == "bank"


def test_N0_2_T7_hai_ve_con_lai_dung_trong_bo_nho_ma_hoa_va_tran_dong_thuoc_do_T7_bat_duoc():
    """T7 có BA vế (AP §4.5.2.3: UTF-8 · dấu phân cách · trần 20 MB / 50.000 dòng). Tệp commit chỉ mang vế dấu phân cách (một `.csv` ⛔ UTF-8
    làm `quet_pii_repo` ĐỎ — xem docstring `tools/sinh_csv_mau.py`). Hai vế kia dựng từ tệp hợp lệ trong bộ nhớ; thước đo `do_T7` phải
    ĐỎ ở cả hai (Đ5) và IM ở tệp gốc."""
    goc = duong_hop_le("bank").read_bytes()
    assert do_T7(goc) is None
    sai = scm.lam_sai_ma_hoa(goc)
    assert sai != goc and do_tep(sai) == {"T7": ("khong_utf8", None)}
    with pytest.raises(UnicodeDecodeError):
        sai.decode("utf-8")
    nhieu = scm.lam_vuot_tran_dong(goc)
    assert nhieu.count(b"\n") == TRAN_DONG + 1 and nhieu.startswith(goc)
    assert do_tep(nhieu) == {"T7": ("vuot_50000_dong", TRAN_DONG + 1)}
    assert do_T7(goc + b"x" * TRAN_BYTE) == ("vuot_20MB", len(goc) + TRAN_BYTE)


def test_N0_2_tep_hop_le_khong_luat_nao_bat_va_lo_du_4_ho_dat_T8():
    """Mặt kia của phép so (Đ5 hai chiều): 5 tệp hợp lệ ⇒ 0 luật bắt; cả bộ đủ họ ⇒ T8 im."""
    for dang in kh.DANG:
        raw = duong_hop_le(dang).read_bytes()
        assert do_tep(raw) == {}, (dang, do_tep(raw))
        hang = doc_hang(raw)
        du = [r for r in hang[kh.SO_HANG_TREN[dang] + 1:] if any(c.strip() for c in r)]
        assert dem_ky(du, hang[kh.SO_HANG_TREN[dang]], kh.HO_CUA_DANG[dang], KY)[1] == 0, dang   # ⛔ dòng ngoài kỳ
    lo = [duong_hop_le(d).read_bytes() for d in ("bank", "p100", "h1000", "plt")]
    assert do_T8(lo) is None
    assert do_T8(lo[1:]) == ("thieu_ho", ("bank",))                           # thước T8 tự đỏ được: bỏ bank ⇒ báo bank


def test_N0_2_luat_T1_T8_cua_AP_4_5_2_3_la_dung_8_luat_cua_bo_tep_loi():
    """Đ2: tài liệu ↔ mã. `§4.5.2.3` liệt kê luật ở cột đầu bảng; bộ tệp lỗi phủ ĐÚNG tập ấy."""
    luat_ap = [r[0] for r in bang_ap("v32-2-3") if r and re.fullmatch(r"T\d+", r[0])]
    assert luat_ap == list(LUAT) and tuple(scm.TEP_LOI) == tuple(luat_ap), (luat_ap, tuple(scm.TEP_LOI))


# ═════════════════════════════ N0-3 · giá trị TỔNG HỢP · PII = 0 ═════════════════════════════
def quet_thu_muc(thu_muc: Path) -> tuple[int, int]:
    """(số tệp ĐÃ ĐỌC, số chỗ số TK cá nhân) — dùng `quet_van_ban` + `so_cn` của `tools/quet_pii_repo.py` (ba mẫu)."""
    so_doc = so_cho = 0
    for p in sorted(thu_muc.rglob("*.csv")):
        van = p.read_bytes().decode("utf-8")
        so_doc += 1
        so_cho += len(qp.quet_van_ban(van, qp.so_cn(van)))
    return so_doc, so_cho


def test_N0_3_quet_pii_repo_0_tren_thu_muc_fixture_va_mau_so_13():
    so_doc, so_cho = quet_thu_muc(THU_MUC)
    assert so_doc == 13, so_doc                                               # Đ3: 5 hợp lệ + 8 lỗi — ⛔ quét tập rỗng
    assert so_cho == 0, so_cho
    assert len(qp.MAU) == qp.MONG_SO_MAU == 3                                 # máy quét còn đủ 3 mẫu


def test_N0_3_may_quet_bat_duoc_so_TK_cai_vao_mot_tep_mau(tmp_path):
    """Đ5: máy quét ĐỎ khi có số TK dạng `dien_giai_CK` (số GIẢ 13 chữ số `0`) cài vào bản sao của một tệp mẫu.
    ⚠ Chuỗi cài DỰNG LÚC CHẠY: viết nguyên văn trong mã nguồn thì chính `tools/quet_pii_repo.py` bắt tệp này (đã xảy ra, 30/11)."""
    so_gia = "0" * 13
    van = duong_hop_le("bank").read_bytes().decode("utf-8") + f"{so_gia}-010926-CK x\n"
    d = tmp_path / "csv_lo"
    d.mkdir()
    (d / "x.csv").write_text(van, encoding="utf-8")
    so_doc, so_cho = quet_thu_muc(d)
    assert so_doc == 1 and so_cho >= 1, (so_doc, so_cho)          # ≥ 1: bắt theo mẫu `dien_giai_CK` VÀ theo "số đã biết là cá nhân"


def test_N0_3_khong_email_that_khong_so_dai_nhu_so_tai_khoan():
    """Email chỉ ở miền `example.invalid` · ⛔ dãy ≥ 8 chữ số liền (số TK có 8–16 chữ số)."""
    so_email = 0
    for p in tat_ca_tep():
        van = p.read_bytes().decode("utf-8")
        for m in re.finditer(r"[\w.+-]+@([\w.-]+)", van):
            so_email += 1
            assert m.group(1) == "example.invalid", (p.name, m.group(1))
        assert not re.findall(r"\d{8,}", van), p.name
    assert so_email >= 30, so_email                                           # Đ3: có email giả để chứng minh cột cấm


MAU_TONG_HOP = [re.compile(x) for x in (
    r"\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?",                                # ngày · timestamp
    r"\d{1,7}",                                                               # số tiền · số thứ tự (≥ 8 chữ số có thể là số TK)
    r"\d{4}(\.\d{2})?",                                                       # TK sổ: 1121.01 · 3341 · 1311
    r"(H-|P-)?FAKE-[A-Z0-9-]+",                                               # số chứng từ · tham chiếu · ô hỏng cài
    r"hd_gia_x?\d+", r"cdt_gia_x?\d+",
    r"(giao dịch giả|sổ lương giả|nền tảng giả) \d+",
    r"(Báo cáo giả dòng|Sổ giả|PLT giả) \d+",                                 # hàng đệm trên tiêu đề
    r"PAYEE-\d{3}", r"LE_[A-Z]", r"PM[LS]-X?\d+", r"ITL-GIA-\d+",
    r"PM|Paid|VND|USD",
    r"fake\.(user|manager)\d+@example\.invalid",
)]


def la_tong_hop(o_: str) -> bool:
    return o_ == "" or any(m.fullmatch(o_) for m in MAU_TONG_HOP)


def test_N0_3_thuoc_do_gia_tri_tong_hop_bat_duoc_ten_nguoi_so_tk_email_that():
    """Đ5: thước ĐỎ được trước khi tin nó. (Ô thật sẽ trông như thế này.)"""
    for xau in ("Nguyen Van A", "nguyen.van.a@gmail.com", "0123456789012", "Cong ty TNHH ABC", "VCB 0011"):
        assert not la_tong_hop(xau), xau
    for tot in ("", "FAKE-0001", "2026-09-01", "2026-09-01 09:02:00", "VND", "1121.01", "fake.user3@example.invalid"):
        assert la_tong_hop(tot), tot


def test_N0_3_moi_o_cua_13_tep_la_gia_tri_tong_hop_tru_hang_tieu_de():
    """⛔ giá trị thật · ⛔ tên người · ⛔ số TK: mọi ô NGOÀI hàng tiêu đề khớp một mẫu tổng hợp đã khai."""
    dem = 0
    ds = [(duong_hop_le(d), d) for d in kh.DANG] + [(duong_loi(l), scm.TEP_LOI[l][1]) for l in LUAT]
    for p, dang_goc in ds:
        van = p.read_bytes().decode("utf-8")
        hang = list(csv.reader(io.StringIO(van, newline=""), delimiter=phan_cach(van)))
        for n, r in enumerate(hang):
            if n == kh.SO_HANG_TREN[dang_goc]:
                continue                                                      # hàng tiêu đề = tên cột đã đo (⛔ giá trị)
            for c in r:
                dem += 1
                assert la_tong_hop(c.strip()), f"{p.name} dòng {n + 1}: ô ⛔ khớp mẫu tổng hợp"
    assert dem > 5000, dem                                                    # Đ3: số ô đã kiểm


# ═════════════════════════════ sinh lại tất định ═════════════════════════════
def sha_cay(d: Path) -> dict[str, str]:
    return {p.relative_to(d).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob("*")) if p.is_file()}


def chay_sinh(ra: Path, hat_bam: str) -> None:
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONUTF8": "1", "PYTHONHASHSEED": hat_bam}
    kq = subprocess.run([sys.executable, str(GOC / "tools" / "sinh_csv_mau.py"), "--ra", str(ra)], env=env,
                        capture_output=True, text=True, timeout=120)
    assert kq.returncode == 0, kq.stdout + kq.stderr


def test_sinh_lai_hai_lan_cung_sha256_ca_khi_PYTHONHASHSEED_khac_va_khop_tep_da_commit(tmp_path):
    chay_sinh(tmp_path / "a", "0")
    chay_sinh(tmp_path / "b", "4242")
    a, b, da_commit = sha_cay(tmp_path / "a"), sha_cay(tmp_path / "b"), sha_cay(THU_MUC)
    assert len(a) == 13, len(a)                                               # Đ3
    assert a == b, "hai lần sinh KHÁC sha256 (rò thứ tự băm / giờ / ngẫu nhiên ⛔ hạt)"
    assert a == da_commit, "tệp đã commit ≠ bản sinh lại — chạy `python tools/sinh_csv_mau.py` và commit"


def test_sinh_noi_dung_trong_bo_nho_khop_dia_va_khong_ghi_ra_ngoai_hai_thu_muc_con():
    nd = scm.sinh_noi_dung()
    assert sorted(nd) == sorted(sha_cay(THU_MUC)), (sorted(nd), sorted(sha_cay(THU_MUC)))
    assert all(k.startswith(("hop_le/", "loi/")) for k in nd)


# ═════════════════════════════ MỘT bản khai họ ═════════════════════════════
def test_khai_ho_chi_la_du_lieu_khong_ham_khong_re_nhanh_khong_goi_ham():
    """`khai_ho.py` = DỮ LIỆU (ISP N0 'dữ liệu, ⛔ logic'): cây AST ⛔ có def/class/lambda/if/for/while/try/with/gọi hàm/
    comprehension/import (trừ `from __future__`). Đột biến: thêm một `def` ⇒ bài ĐỎ."""
    cay = ast.parse((GOC / "fls" / "nap_csv" / "khai_ho.py").read_text(encoding="utf-8"))
    cam = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda, ast.If, ast.For, ast.While, ast.Try, ast.With,
           ast.Call, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.Import)
    sai = [type(n).__name__ + f"@{getattr(n, 'lineno', '?')}" for n in ast.walk(cay) if isinstance(n, cam)]
    sai += [f"ImportFrom {n.module}@{n.lineno}" for n in ast.walk(cay) if isinstance(n, ast.ImportFrom) and n.module != "__future__"]
    assert not sai, sai
    assert len([n for n in cay.body if isinstance(n, (ast.Assign, ast.AnnAssign))]) >= 10          # Đ3: có dữ liệu để canh


def _ten_gan_cap_mot(p: Path) -> set[str]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)             # tệp `tools/` cũ có `\\|` trong chuỗi thường — ⛔ việc của bước này
        cay = ast.parse(p.read_text(encoding="utf-8"))
    ra = set()
    for n in cay.body:
        for t in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []):
            if isinstance(t, ast.Name):
                ra.add(t.id)
    return ra


#: Tên KHAI ở `khai_ho` mà ⛔ nơi nào khác được gán lại (⛔ `HO`: `do_ro_ri_che.py` dùng `HO` cho một tập họ-tên NGƯỜI).
TEN_BAN_KHAI = ("TEN_HO", "DANG", "HO_CUA_DANG", "KEY7", "MID4", "TD_L1", "TD_H1000", "TD_PM", "TD_PLT", "TIEU_DE_DANG",
                "SO_HANG_TREN", "RONG_CO_TEN", "COT_CAM_CHINH", "LUAT_NHAN")


def test_CHI_MOT_BAN_KHAI_HO_ri_thang_va_sinh_lo_gia_nhap_tu_khai_ho():
    """Cùng khuôn `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he`: hai bản sao một khai là hai
    cơ hội để chúng lệch nhau — và cái lệch sẽ IM LẶNG. (a) Danh tính: `rt.LUAT_NHAN is kh.LUAT_NHAN` (cùng MỘT đối tượng).
    (b) Quét `fls/` + `tools/`: ⛔ tệp nào ngoài `khai_ho.py` GÁN lại một tên của bản khai."""
    assert rt.LUAT_NHAN is kh.LUAT_NHAN and rt.KEY7 is kh.KEY7 and rt.HO is kh.HO and rt.TEN_HO is kh.TEN_HO
    assert rt.COT_CAM_CHINH is kh.COT_CAM_CHINH
    assert sinh.TD_L1 is kh.TD_L1 and sinh.TD_PM is kh.TD_PM and sinh.TD_H1000 is kh.TD_H1000 and sinh.TD_PLT is kh.TD_PLT
    khai_ten = _ten_gan_cap_mot(GOC / "fls" / "nap_csv" / "khai_ho.py")
    assert set(TEN_BAN_KHAI) <= khai_ten, set(TEN_BAN_KHAI) - khai_ten
    sai = []
    for f in list((GOC / "fls").rglob("*.py")) + list((GOC / "tools").rglob("*.py")):
        if f.name == "khai_ho.py":
            continue
        gan = _ten_gan_cap_mot(f) & set(TEN_BAN_KHAI)
        if gan:
            sai.append(f"{f.relative_to(GOC)}: {sorted(gan)}")
    assert not sai, "còn bản sao của bản khai họ: " + "; ".join(sai)
    import_tu_khai_ho = {f for f in ("ri_thang.py", "sinh_lo_gia.py")
                         if "fls.nap_csv.khai_ho" in (GOC / "tools" / f).read_text(encoding="utf-8")}
    assert import_tu_khai_ho == {"ri_thang.py", "sinh_lo_gia.py"}, import_tu_khai_ho


def test_luoc_do_doc_cua_R0_chi_goi_ten_cot_co_trong_tieu_de_da_khai():
    """`LUOC_DO` (cột R0 ĐỌC) là PHÉP CHIẾU của tiêu đề đã khai — một tên đọc mà tiêu đề ⛔ có thì R0 đọc ô rỗng im lặng
    (Đ2: hai nguồn). PLT dùng `PE/PM Amount` … đều ở `TD_PLT`."""
    for ho, ten in rt.LUOC_DO.items():
        ung = [d for d in kh.DANG if kh.HO_CUA_DANG[d] == ho]
        co = {c for d in ung for c in kh.TIEU_DE_DANG[d] if c}
        thieu = [t for t in ten if t not in co]
        assert not thieu, (ho, thieu)


# ═════════════════════════════ đọc bảng trong AP ═════════════════════════════
class _Bang(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self._r, self._c = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._r = []
        elif tag in ("td", "th") and self._r is not None:
            self._c = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._c is not None and self._r is not None:
            self._r.append(" ".join("".join(self._c).split()))
            self._c = None
        elif tag == "tr" and self._r is not None:
            self.rows.append(self._r)
            self._r = None

    def handle_data(self, d):
        if self._c is not None:
            self._c.append(d)


def ap_v32_moi_nhat() -> Path:
    ds = sorted((GOC / "docs" / "ITL" / "02_BA" / "Artifacts").glob("AP_FLS-Voi_v3.2.*.html"),
                key=lambda p: tuple(int(x) for x in re.search(r"_v(\d+)\.(\d+)\.(\d+)_", p.name).groups()))
    assert ds, "⛔ AP v3.2.x trong repo"
    return ds[-1]


def bang_ap(ma_muc: str) -> list[list[str]]:
    t = ap_v32_moi_nhat().read_text(encoding="utf-8")
    i = t.index(f'id="{ma_muc}"')
    j = t.index("<h4", i + 10)
    p = _Bang()
    p.feed(t[i:j])
    assert p.rows, ma_muc                                                     # Đ3: bảng có hàng
    return p.rows
