# -*- coding: utf-8 -*-
"""WO-419 · `fls/nap_csv/ho_so_cot.py` — hồ sơ cột bằng MÃ (kiểu · % rỗng · số khác nhau · tỉ lệ âm · dạng ngày · dạng số).

⭐ Đ3: mọi phép đo đếm MẪU SỐ trước (số dòng dữ liệu > 0). ⭐ Đ4: mỗi con số nói nó đếm gì (`so_dong` = dòng DỮ LIỆU, ⛔ kể hàng đệm/tiêu đề)."""
from __future__ import annotations

import pytest

from fls.nap_csv import ho_so_cot as hs
from tests.nap_csv.fixture_goc_b import MOC_TIEN, bank_tep, bank_tep_dau_don


def _doc(b: bytes):
    rows, _ph = hs.doc_csv(b)
    h = hs.tim_hang_tieu_de(rows)
    return rows, h, hs.ho_so(rows, h)


def test_tim_hang_tieu_de_bo_qua_hang_dem():
    rows, h, _ = _doc(bank_tep())
    assert len([r for r in rows[h + 1:] if any(c.strip() for c in r)]) == 8          # mẫu số ≠ 0 (Đ3)
    assert h == 1                                                                    # hàng 1 = đệm (1 ô chữ) ⇒ tiêu đề ở chỉ số 1
    assert hs.ten_cot(rows, h)[:4] == ["Transaction date", "Description", "Currency", "Debit"]


def test_khong_thay_tieu_de_la_loi_co_ten_R_ANHXA_01():
    with pytest.raises(hs.KhongThayTieuDe) as e:
        hs.tim_hang_tieu_de([["a"], ["1", "2"], [""]])
    assert "R-ANHXA-01" in str(e.value)


@pytest.mark.parametrize("dau", [",", ";", "\t"])
def test_doc_csv_nhan_dau_phan_cach_va_bom(dau):
    rows, ph = hs.doc_csv(bank_tep(dau_phan_cach=dau))
    assert ph == dau and rows[0][0] == "" and rows[1][0] == "Transaction date"       # BOM đã bóc


def test_ho_so_bank_kieu_dung_tung_cot():
    _, _, p = _doc(bank_tep())
    kieu = {c["ten"]: c["kieu"] for c in p["cot"]}
    assert kieu["Transaction date"] == "ngay" and kieu["Debit"] == "so" and kieu["Credit"] == "so"
    assert kieu["Description"] == "chu" and kieu["Currency"] == "chu" and kieu["Source"] == "chu"
    assert p["so_dong"] == 8


def test_pct_rong_va_so_khac_nhau_va_cap_bu_nhau():
    _, _, p = _doc(bank_tep())
    no = next(c for c in p["cot"] if c["ten"] == "Debit")
    assert no["so_khac_nhau"] == 4 and no["pct_rong"] == "50.00"                      # 4 ô có / 8 dòng (đếm tay: i chẵn ⇒ 0,2,4,6)
    assert [no["vi_tri"], 4] in [c[:2] for c in p["cap_bu_nhau"]]                    # Debit ↔ Credit bù nhau 100%


def test_dang_ngay_bang_chung_DM_va_mo_ho():
    _, _, p = _doc(bank_tep())
    ng = next(c for c in p["cot"] if c["ten"] == "Transaction date")["dang_ngay"]
    assert ng["mau"] == "99/99/9999" and ng["thu_tu_ung_vien"] == ["DM"]              # 13..20/09 ⇒ a > 12 ⇒ chắc D/M
    mo = b"Ngay,Mo ta,So\n01/02/2026,x,100\n03/04/2026,y,200\n"
    rows, _ = hs.doc_csv(mo)
    pm = hs.ho_so(rows, 0)
    assert next(c for c in pm["cot"] if c["ten"] == "Ngay")["dang_ngay"]["thu_tu_ung_vien"] == ["DM", "MD"]   # cả hai ≤ 12 ⇒ MƠ HỒ


def test_dang_ngay_iso_la_YMD():
    _, _, p = _doc(bank_tep_dau_don())
    ng = next(c for c in p["cot"] if c["ten"] == "Posting date")["dang_ngay"]
    assert ng["thu_tu_ung_vien"] == ["YMD"] and ng["mau"] == "9999-99-99"


def test_dang_so_va_ti_le_am():
    _, _, p = _doc(bank_tep_dau_don())
    am = next(c for c in p["cot"] if c["ten"] == "Amount")
    assert am["kieu"] == "so" and am["ti_le_am"] == "0.5000" and am["dang_so"] == "nguyen"          # 3/6 âm
    _, _, p2 = _doc(bank_tep())
    no = next(c for c in p2["cot"] if c["ten"] == "Debit")
    assert no["dang_so"] in ("nghin_phay", "nghin_phay_thap_phan_cham", "hon_hop") and no["ti_le_am"] == "0.0000"


def test_cot_cam_email_khong_co_ho_so_va_duoc_danh_dau():
    b = "Date,Email Address,Debit,Credit\n01/09/2026,a@b.vn,100,\n".encode()
    rows, _ = hs.doc_csv(b)
    p = hs.ho_so(rows, 0)
    e = next(c for c in p["cot"] if c["ten"] == "Email Address")
    assert e["cam"] is True and set(e) == {"vi_tri", "ten", "cam"}                    # ⛔ kiểu · mẫu · số khác nhau của cột cấm


def test_van_tay_khuon_cung_thuat_toan_R0():
    import ri_thang as rt
    rows, h, _ = _doc(bank_tep())
    ten = hs.ten_cot(rows, h)
    assert hs.van_tay_khuon(ten) == rt.van_tay([rt.chuan_ten(c) for c in ten])        # hai nơi ⇒ MỘT thuật toán (Đ2: so hai nguồn)
    ten2 = list(ten)
    ten2[0], ten2[1] = ten2[1], ten2[0]
    assert hs.van_tay_khuon(ten2) != hs.van_tay_khuon(ten)                            # đổi chỗ ⇒ vân tay đổi


def test_ho_so_khong_chua_gia_tri_tien():
    _, _, p = _doc(bank_tep())
    van = repr(p)
    for m in MOC_TIEN:
        assert m not in van and m.replace(",", "").replace(".", "") not in van, m
