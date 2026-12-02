# -*- coding: utf-8 -*-
"""Bài GHIM CHUNG `nhan` (làn A) ↔ `de_xuat` (làn B): MỘT tệp ⇒ MỘT hàng tiêu đề ⇒ MỘT vân tay — lỗi đo thật 02/12 (lô 43582):
Job `de_xuat` ĐỎ `LOI_HOP_DONG` vì hai heuristic tìm hàng tiêu đề KHÁC nhau (`nhan`: hàng ĐẦU có ≥ 3 ô chữ + hàng sau có số/ngày;
B: hàng NHIỀU ô chữ nhất). Đ3: mẫu số khai (số tệp so). Đ5: chứng minh ĐỎ ở `test_ghim_CAN_do_khi_khoi_phuc_heuristic_cu`.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import ho_so_cot as hs
from fls.nap_csv import nhan_khuon as nk

GOC = Path(__file__).resolve().parents[2]
TEP = sorted((GOC / "tests/fixture/csv_goc").glob("*.csv")) + sorted((GOC / "tests/fixture/csv_lo/hop_le").glob("*.csv"))
MONG_SO_TEP = 9 + 5                       # 9 csv_goc + 5 hop_le
KY = "2026-09"


def test_mau_so_la_14_tep():
    assert len(TEP) == MONG_SO_TEP, [p.name for p in TEP]                       # Đ3: mẫu số ≠ 0


@pytest.mark.parametrize("p", TEP, ids=lambda p: p.name)
def test_nhan_va_de_xuat_cung_hang_tieu_de_va_cung_van_tay(p):
    nd = p.read_bytes()
    n = nk.nhan(nd, p.name, {})
    if n["ket"] == "DO":                                                          # `nhan` ⛔ thấy tiêu đề ⇒ B cũng phải ⛔ thấy
        with pytest.raises(hs.KhongThayTieuDe):
            dx.de_xuat(nd, p.name, KY, None)
        return
    d = dx.de_xuat(nd, p.name, KY, None)
    assert d["hang_tieu_de"] == n["hang_tieu_de"], p.name
    assert d["van_tay_khuon"] == n["van_tay_khuon"], p.name
    assert d["ten_cot_goc"] == n["ten_cot_goc"], p.name


def test_hang_phu_phia_tren_nhan_chon_tieu_de_that_hang_3_khong_phai_hang_ghi_chu():
    n = nk.nhan((GOC / "tests/fixture/csv_goc/bank_hang_phu_phia_tren.csv").read_bytes(), "x", {})
    assert n["hang_tieu_de"] == 3 and len(n["ten_cot_goc"]) == 10
    assert n["ten_cot_goc"][0] == "Transaction date"


def test_duoi_cot_rong_cung_van_tay_voi_tep_khong_co_duoi():
    a = nk.nhan((GOC / "tests/fixture/csv_goc/bank_duoi_cot_rong.csv").read_bytes(), "x", {})
    b = nk.nhan((GOC / "tests/fixture/csv_goc/bank_transactions_sd1.csv").read_bytes(), "x", {})
    assert a["van_tay_khuon"] == b["van_tay_khuon"] and a["ten_cot_goc"] == b["ten_cot_goc"]


def test_MOT_ham_tim_hang_tieu_de_ho_so_cot_nhap_lai_tu_nhan_khuon_khong_giu_ban_rieng():
    assert hs.doc_csv is nk.doc_dau
    assert hs.ten_cot is nk.ten_cot
    assert hs.dang_ngay_cua is nk.dang_ngay_cua and hs.la_so is nk.la_so
    nguon = (GOC / "fls/nap_csv/ho_so_cot.py").read_text(encoding="utf-8")
    assert "def tim_hang_tieu_de" in nguon and "nk.tim_hang_tieu_de" in nguon.replace("nhan_khuon.tim_hang_tieu_de", "nk.tim_hang_tieu_de")
    assert "Decimal(\"0.7\")" not in nguon                                          # ngưỡng 70 % sống ở MỘT chỗ (nhan_khuon)


def test_ghim_CAN_do_khi_khoi_phuc_heuristic_cu_cua_nhan(monkeypatch):
    """Đ5: cổng mới phải chứng minh ĐỎ. Thay `tim_hang_tieu_de` bằng heuristic CŨ (hàng ĐẦU ≥ 3 chữ + hàng sau có số/ngày) ⇒
    tệp (f) cho hàng tiêu đề KHÁC B ⇒ phép so của bài ghim ĐỎ."""
    def cu(rows):
        for i in range(min(len(rows) - 1, 10)):
            if sum(1 for c in rows[i] if c.strip() and not nk.la_so(c) and nk.dang_ngay_cua(c) is None) >= 3 \
                    and any(nk.la_so(c) or nk.dang_ngay_cua(c) for c in rows[i + 1]):
                return i
        return None
    nd = (GOC / "tests/fixture/csv_goc/bank_hang_phu_phia_tren.csv").read_bytes()
    dung = nk.nhan(nd, "x", {})["hang_tieu_de"]
    monkeypatch.setattr(nk, "tim_hang_tieu_de", cu)
    sai = nk.nhan(nd, "x", {})["hang_tieu_de"]
    assert dung == 3 and sai == 1 and sai != dung                                    # heuristic cũ ⇒ hàng ghi chú (hàng 1)
