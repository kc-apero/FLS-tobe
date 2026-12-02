# -*- coding: utf-8 -*-
"""4A1 · vòng sửa R1 — `4A1-R1-01` (P0): khuôn KHÔNG phân biệt `bank` với `cash` (cùng tiêu đề ⇒ cùng vân tay) ⇒ tệp quỹ ra `Sổ` 112.

Quyết định orchestrator (KQ-451, 02/12):
  · khoá bản ánh xạ = (HỌ, vân tay tiêu đề) ⇒ khoá chuỗi `"<họ>:<vân tay>"`; bản cũ ⛔ có họ = `bank`;
  · `nhan` chỉ áp bản DA_DUYET CÙNG họ với họ của tệp (họ chủ chọn / phân xử theo TÊN TỆP); họ chưa xác định ⇒ ⛔ áp ⇒ KHUON_MOI ⇒ `R-HO-02`;
  · hoà ĐÚNG bank/cash ⇒ phân xử theo tên tệp (`Cash Ledger` ⇒ cash · `Bank Transactions` ⇒ bank, ⛔ phân biệt hoa/thường); tên ⛔ khớp ⇒ giữ `R-HO-02`;
  · `R-HO-01` canh CẢ nhánh `DA_DUYET`.
Dữ liệu BỊA (`SYN…` · `FAKE-…`). Đ3: mẫu số khai. Đ5: `mong` cạnh phép so."""
from __future__ import annotations

import csv
import io

import pytest

from fls.nap_csv import chuan_hoa as ch
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import khuon_anh_xa as K
from fls.nap_csv import nhan_khuon as nk
from tools import chay_lo_goc as clg

KY = "202609"
TD = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num"]
VT = "a" * 64


def tep(dong: list[list[str]]) -> bytes:
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([TD, *dong])
    return b.getvalue().encode("utf-8")


DONG = [["09/01/2026", "giả", "VND", "100", "", "FAKE-1", "R | SYNA_alpha", "1"],
        ["09/02/2026", "giả", "VND", "", "50", "FAKE-2", "R | SYNA_alpha", "2"]]
ND = tep(DONG)


def duyet(ho: str) -> dict:
    b = dx.de_xuat(ND, "x.csv", KY, None, ho=ho)
    b["trang_thai"] = "DA_DUYET"
    return b


def ri(csv_ri: str) -> list[dict[str, str]]:
    r = list(csv.reader(io.StringIO(csv_ri)))
    return [dict(zip(r[0], x)) for x in r[1:]]


# ───────────────────────────── hàm thuần ở K1 ─────────────────────────────
def test_khoa_ban_va_ho_cua_ban_ban_cu_khong_co_ho_la_bank_va_fps_la_p100():
    assert K.khoa_ban("cash", VT) == "cash:" + VT and K.khoa_ban("fps", VT) == "p100:" + VT
    assert K.ho_cua_ban({}) == "bank" and K.ho_cua_ban({"ho": None}) == "bank" and K.ho_cua_ban({"ho": "fps"}) == "p100"
    assert K.ho_cua_ban({"ho": "cash"}) == "cash"


@pytest.mark.parametrize("ten,mong", [
    ("Cash Ledger Transactions.csv", "cash"), ("CASH LEDGER.csv", "cash"), ("cash_ledger_2026-09.csv", "cash"),
    ("Bank Transactions.csv", "bank"), ("bank transactions.CSV", "bank"), ("Bank-Transactions_09.csv", "bank"),
    ("x.csv", None), ("so-chi-pm.csv", None), ("Bank Transactions + Cash Ledger.csv", None),    # ⛔ khớp cả hai ⇒ ⛔ phân xử
    ("", None)])
def test_ho_theo_ten_tep_khong_phan_biet_hoa_thuong_va_ten_khong_khop_hoac_khop_ca_hai_la_None(ten, mong):
    assert K.ho_theo_ten_tep(ten) == mong


# ───────────────────────────── nhan ─────────────────────────────
def test_nhan_ban_bank_khong_ap_cho_tep_chu_chon_cash_va_tep_cung_vat_tay_nhung_ten_cash():
    b = duyet("bank")
    vt = b["van_tay_khuon"]
    da = {K.khoa_ban("bank", vt): b}
    assert nk.nhan(ND, "x.csv", da, ho="bank")["ket"] == "DA_DUYET"
    n = nk.nhan(ND, "x.csv", da, ho="cash")                                                  # chủ chọn cash, kho chỉ có bank
    assert n["ket"] == "KHUON_MOI" and n["van_tay_khuon"] == vt and n["ho"] is None, n
    n2 = nk.nhan(ND, "Cash Ledger Transactions.csv", da)                                      # ⛔ chọn, tên ⇒ cash
    assert n2["ket"] == "KHUON_MOI", n2
    n3 = nk.nhan(ND, "Bank Transactions.csv", da)                                             # ⛔ chọn, tên ⇒ bank
    assert n3["ket"] == "DA_DUYET" and n3["ho"] == "bank", n3


def test_nhan_ho_chua_xac_dinh_thi_khong_ap_ban_da_duyet_ban_cu_khoa_theo_van_tay_tran_cung_la_bank():
    b = duyet("bank")
    vt = b["van_tay_khuon"]
    for da in ({K.khoa_ban("bank", vt): b}, {vt: b}):                                         # khoá mới · khoá CŨ (chỉ vân tay)
        n = nk.nhan(ND, "x.csv", da)                                                          # ⛔ chọn · tên ⛔ khớp
        assert n["ket"] == "KHUON_MOI" and n["ho"] is None and "R-ANHXA-02" in n["luat"], n
        assert nk.nhan(ND, "x.csv", da, ho="bank")["ket"] == "DA_DUYET"


def test_nhan_hai_ban_cung_vat_tay_khac_ho_moi_tep_ap_dung_ban_cua_ho_minh():
    b, c = duyet("bank"), duyet("cash")
    vt = b["van_tay_khuon"]
    assert c["van_tay_khuon"] == vt                                                           # mẫu số: HAI họ, MỘT vân tay
    da = {K.khoa_ban("bank", vt): b, K.khoa_ban("cash", vt): c}
    assert nk.nhan(ND, "x.csv", da, ho="cash")["ho"] == "cash" and nk.nhan(ND, "x.csv", da, ho="bank")["ho"] == "bank"


# ───────────────────────────── de_xuat: phân xử theo TÊN TỆP ─────────────────────────────
def test_de_xuat_hoa_bank_cash_phan_xu_theo_ten_tep_ten_khong_khop_giu_hoa():
    b = dx.de_xuat(ND, "Cash Ledger Transactions.csv", KY, None)
    assert b["ho"] == "cash" and b["canh"]["ho_chac"] is True and b["canh"]["ho_theo_ten_tep"] == "cash", b["canh"]
    assert b["canh"]["ho_bat_buoc"] is None                                                   # ⛔ nói dối "chủ chọn"
    b2 = dx.de_xuat(ND, "bank transactions.csv", KY, None)
    assert b2["ho"] == "bank" and b2["canh"]["ho_chac"] is True and b2["canh"]["ho_theo_ten_tep"] == "bank"
    b3 = dx.de_xuat(ND, "x.csv", KY, None)
    assert b3["canh"]["ho_chac"] is False and b3["canh"]["ho_theo_ten_tep"] is None          # tên ⛔ khớp ⇒ giữ R-HO-02
    b4 = dx.de_xuat(ND, "Cash Ledger Transactions.csv", KY, None, ho="bank")                 # chủ chọn THẮNG tên tệp
    assert b4["ho"] == "bank" and b4["canh"]["ho_bat_buoc"] == "bank" and b4["canh"]["ho_theo_ten_tep"] is None


def test_de_xuat_ten_tep_chi_phan_xu_hoa_bank_cash_khong_dao_ho_khac_thang_ro():
    td = ["Timestamp", "ID PMLine", "ID PMSlip", "Reference number", "Status_Final", "Đơn vị tiền tệ (Currency)",
          "Tổng số tiền thanh toán (Transaction Amount)", "Budget Code (HDCode)", "Chủ dự toán (CDT1)"]
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([td, ["2026-09-01 10:00:00", "PM1-1", "PM1", "FAKE-9", "Approve", "VND", "1000", "SYN-HD", "SYN-CDT"]])
    r = dx.de_xuat(b.getvalue().encode(), "Cash Ledger Transactions.csv", KY, None)            # tên nói cash nhưng cột là PM ⇒ máy THẮNG
    assert r["ho"] == "p100" and r["canh"]["ho_theo_ten_tep"] is None, r["canh"]


# ───────────────────────────── phan_loai (chay_lo_goc) — probe P0 của R1 ─────────────────────────────
def _ham():
    return clg.HamLan(nhan=nk.nhan, chuan_hoa=ch.chuan_hoa, de_xuat=dx.de_xuat)


def test_R1_01_tep_cash_cung_tieu_de_bank_ra_So_111_khong_phai_112_khi_ca_hai_ban_da_duyet():
    b, c = duyet("bank"), duyet("cash")
    vt = b["van_tay_khuon"]
    da = {K.khoa_ban("bank", vt): b, K.khoa_ban("cash", vt): c}
    kq = clg.phan_loai([("bank.csv", ND), ("cash.csv", ND)], "2026-09", da, _ham(), None,
                       ho_goi_y={"bank.csv": "bank", "cash.csv": "cash"})
    assert kq.do == [] and len(kq.ri) == 2, kq.do
    theo = {ten: {x["Sổ"] for x in ri(nd.decode("utf-8"))} for ten, nd in kq.ri}
    assert len(theo) == 2, theo                                                                # mẫu số khai: 2 tệp RI
    assert {("cash" in ten): so for ten, so in theo.items()} == {True: {"111"}, False: {"112"}}, theo   # ⛔ cả hai 112 (lỗi P0)


def test_R1_01_chi_co_ban_bank_tep_chon_cash_thanh_khuon_moi_de_xuat_cash_va_khong_ra_RI():
    b = duyet("bank")
    da = {K.khoa_ban("bank", b["van_tay_khuon"]): b}
    kq = clg.phan_loai([("cash.csv", ND)], "2026-09", da, _ham(), None, ho_goi_y={"cash.csv": "cash"})
    assert kq.khuon_moi == ["cash.csv"] and kq.ri == [] and kq.do == [], (kq.khuon_moi, kq.do)
    assert [x[1]["ho"] for x in kq.de_xuat] == ["cash"]                                         # đề xuất bản CASH (Sổ 111), ⛔ dùng bản bank


def test_R1_01_ban_da_duyet_cua_ho_khac_chu_chon_thi_do_R_HO_01_ca_nhanh_DA_DUYET():
    b = duyet("bank")
    vt = b["van_tay_khuon"]

    def nhan_gia(nd, ten, da, **kw):                                                            # nhan LƠ: ⛔ lọc theo họ ⇒ vẫn trả bản bank
        return {"ket": "DA_DUYET", "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": vt, "ten_cot_goc": TD, "luat": [], "cot_khac": None}
    ham = clg.HamLan(nhan=nhan_gia, chuan_hoa=ch.chuan_hoa, de_xuat=dx.de_xuat)
    kq = clg.phan_loai([("cash.csv", ND)], "2026-09", {K.khoa_ban("bank", vt): b}, ham, None, ho_goi_y={"cash.csv": "cash"})
    assert kq.ri == [] and len(kq.do) == 1 and "R-HO-01" in kq.do[0] and "cash" in kq.do[0] and "bank" in kq.do[0], kq.do


def test_R1_01_tep_ten_bank_khong_chon_ho_dung_ban_bank_con_tep_ten_la_do_R_HO_02():
    b = duyet("bank")
    da = {K.khoa_ban("bank", b["van_tay_khuon"]): b}
    kq = clg.phan_loai([("Bank Transactions.csv", ND)], "2026-09", da, _ham(), None)
    assert kq.do == [] and len(kq.ri) == 1 and {x["Sổ"] for x in ri(kq.ri[0][1].decode("utf-8"))} == {"112"}
    kq2 = clg.phan_loai([("x.csv", ND)], "2026-09", da, _ham(), None)
    assert kq2.ri == [] and len(kq2.do) == 1 and "R-HO-02" in kq2.do[0], kq2.do
