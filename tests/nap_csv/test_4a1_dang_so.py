# -*- coding: utf-8 -*-
"""4A1 · A1-05a…d — `dang_so` (US/VN) KHAI trong bản ánh xạ v2, duyệt MỘT lần mỗi khuôn (WO-449 · C-A1-05).

a. bản khai `dang_so` cho từng cột số (cột `SO` ở `cot[i].dang_so`; cột tiền Nợ/Có/x ở `dang_so_tien[<cột gốc>]`);
   ĐỀ XUẤT suy từ CẢ CỘT (`suy_dang_so`) ⇒ hai sổ gốc locale `en_US` ⇒ `US` khi ⛔ có bằng chứng.
b. ô ngoài dạng ĐÃ DUYỆT ⇒ `R-ANHXA-08` (cột · số ô, ⛔ giá trị) — `chuan_hoa` ⛔ suy lại từng lô.
c. ra MỘT dạng: tiền `-?\\d+(\\.\\d+)?` · ngày `YYYY-MM-DD`.
d. đối chiếu Σ chạy SAU khi đọc theo dạng đã duyệt (đường độc lập đọc cùng dạng đã duyệt).
Bản v1 (`phien_ban_luoc_do = 1`) ⇒ `nhan` trả `KHUON_MOI` (người duyệt lại).
Dữ liệu BỊA; tiền Decimal.
"""
from __future__ import annotations

import copy
import csv
import io
from decimal import Decimal as D

import pytest

import ri_thang as rt
from fls.agent import hop_dong_4a as hd
from fls.nap_csv import chuan_hoa as ch
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import doi_chieu_tep as dc
from fls.nap_csv import khuon_anh_xa as K
from fls.nap_csv import nhan_khuon as nk

KY = "202609"
TD = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num"]


def tep(dong: list[list[str]], td: list[str] = TD) -> bytes:
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([td, *dong])
    return b.getvalue().encode("utf-8")


def d_(no: str, co: str = "", ngay: str = "09/01/2026") -> list[str]:
    return [ngay, "giả", "VND", no, co, "FAKE", "R | SYN1_x", "1"]


US = tep([d_("1,234.50"), d_("", "2,000,000"), d_("0.5"), d_("7")])
VN = tep([d_("1.234,50"), d_("", "2.000.000"), d_("0,5"), d_("7")])
TRUNG = tep([d_("7"), d_("", "25"), d_("300")])                        # ⛔ bằng chứng nào (số nguyên < 1000)


def de_xuat(nd: bytes, ho: str = "bank") -> dict:
    return dx.de_xuat(nd, "x.csv", KY, None, ho=ho)


def duyet(b: dict) -> dict:
    b = copy.deepcopy(b)
    b["trang_thai"] = "DA_DUYET"
    return b


# ───────────────────────────── hợp đồng khuôn v2 ─────────────────────────────
def test_khuon_anh_xa_len_v2_voi_khoa_dang_so():
    assert K.PHIEN_BAN_LUOC_DO == 2
    assert "dang_so" in K.KHOA_COT and "dang_so_tien" in K.KHOA_BAN
    assert set(hd.DANG_SO) == {"US", "VN"}


# ───────────────────────────── A1-05a · đề xuất suy cả cột ─────────────────────────────
def test_A1_05a_de_xuat_suy_US_va_VN_theo_tung_cot_tien():
    assert de_xuat(US)["dang_so_tien"] == {"Debit": "US", "Credit": "US"}
    assert de_xuat(VN)["dang_so_tien"] == {"Debit": "VN", "Credit": "VN"}


def test_A1_05a_moi_cot_tien_suy_rieng():
    nd = tep([d_("1,234.50", "1.234,50")])
    assert de_xuat(nd)["dang_so_tien"] == {"Debit": "US", "Credit": "VN"}


def test_A1_05a_khong_bang_chung_thi_mac_dinh_US_kem_ly_do_va_do_tin_vua():
    b = de_xuat(TRUNG)
    assert b["dang_so_tien"] == {"Debit": "US", "Credit": "US"}              # 2 sổ gốc locale en_US (đo SA 02/12)
    assert "mặc định US" in b["ly_do"]["PS Nợ"] and b["do_tin"]["PS Nợ"] <= 0.6


def test_A1_05a_cot_tron_US_VN_de_xuat_theo_so_o_nhieu_hon_va_ghi_ly_do():
    nd = tep([d_("1,234.50"), d_("2,500.5"), d_("1.234,50")])
    b = de_xuat(nd)
    assert b["dang_so_tien"]["Debit"] == "US" and "trộn" in b["ly_do"]["PS Nợ"]
    csv_ri, dd = ch.chuan_hoa(nd, duyet(b))
    assert dd["ket"] == "DO" and dd["o_ngoai_dang"] == {"Debit": 1}          # ô VN bị bắt ở cột đã duyệt US


def test_A1_05a_cot_SO_cua_p100_mang_dang_so_trong_phan_tu_cot():
    td = ["Timestamp", "Reference number", "ID PMSlip", "ID PMLine", "Status_Final", "Đơn vị tiền tệ (Currency)",
          "Tổng số tiền thanh toán (Transaction Amount)"]
    nd = tep([["09/01/2026", "FAKE", "PM1", "PM1-1", "Approve", "VND", "1,234.5"]], td)
    b = de_xuat(nd, "p100")
    so = next(c for c in b["cot"] if c["phep"] == "SO")
    assert so["dang_so"] == "US" and b["dang_so_tien"] == {}


# ───────────────────────────── A1-05b · đọc theo dạng ĐÃ DUYỆT ─────────────────────────────
def test_A1_05b_doc_theo_dang_da_duyet_khong_suy_lai():
    """Bản duyệt VN, tệp có ô `1.234` ⇒ 1234 (⛔ đoán 1,234); cùng tệp, bản duyệt US ⇒ 1,234."""
    nd = tep([d_("1.234")])
    b = duyet(de_xuat(nd))
    b["dang_so_tien"] = {"Debit": "VN", "Credit": "VN"}
    _, hang = _ri(ch.chuan_hoa(nd, b)[0])
    assert hang[0]["PS Nợ"] == "1234"
    b["dang_so_tien"] = {"Debit": "US", "Credit": "US"}
    _, hang = _ri(ch.chuan_hoa(nd, b)[0])
    assert hang[0]["PS Nợ"] == "1.234"


def _ri(csv_ri: str):
    r = list(csv.reader(io.StringIO(csv_ri)))
    return r[0], [dict(zip(r[0], x)) for x in r[1:]]


@pytest.mark.parametrize("dang,o", [("US", "1.234,50"), ("US", "1,23"), ("US", "1,234.567,8"), ("US", ".5"),
                                    ("VN", "1,234.50"), ("VN", "1234.5"), ("VN", "0.500"), ("VN", "1.23"), ("VN", "12.34,5")])
def test_A1_05b_o_ngoai_dang_da_duyet_la_08_nem_cot_va_so_o_khong_gia_tri(dang, o):
    nd = tep([d_("100"), d_(o), d_("200")])
    b = duyet(de_xuat(nd))
    b["dang_so_tien"] = {"Debit": dang, "Credit": dang}
    csv_ri, dd = ch.chuan_hoa(nd, b)
    assert dd["ket"] == "DO" and "R-ANHXA-08" in dd["luat"] and dd["o_ngoai_dang"] == {"Debit": 1}
    assert o not in str(dd)                                                  # ⛔ giá trị ô trong báo cáo
    assert dc.doi_chieu(nd, b, csv_ri)["o_ngoai_dang"] == {"Debit": 1}       # đường độc lập đọc CÙNG dạng đã duyệt, cùng kết luận


@pytest.mark.parametrize("dang,o,mong", [("US", "1,234.50", "1234.50"), ("US", "1,234", "1234"), ("US", "(1,500)", "-1500"), ("US", "0.5", "0.5"),
                                         ("US", "1234.5", "1234.5"), ("US", "7", "7"), ("VN", "1.234,50", "1234.50"), ("VN", "1.234", "1234"),
                                         ("VN", "(1.500)", "-1500"), ("VN", "0,5", "0.5"), ("VN", "1234,5", "1234.5"), ("VN", "7", "7"),
                                         ("VN", "2.500.000", "2500000")])
def test_A1_05c_ra_mot_dang_RI_tien_decimal(dang, o, mong):
    nd = tep([d_(o)])
    b = duyet(de_xuat(nd))
    b["dang_so_tien"] = {"Debit": dang, "Credit": dang}
    csv_ri, dd = ch.chuan_hoa(nd, b)
    _, hang = _ri(csv_ri)
    assert dd["ket"] == "XANH", dd
    assert hang[0]["PS Nợ"] == mong and D(hang[0]["PS Nợ"]) == D(mong)
    import re
    assert re.fullmatch(r"-?\d+(\.\d+)?", hang[0]["PS Nợ"])


def test_A1_05c_ngay_ra_YYYY_MM_DD():
    _, hang = _ri(ch.chuan_hoa(US, duyet(de_xuat(US)))[0])
    assert [x["Ngày chứng từ"] for x in hang] == ["2026-09-01"] * 4


# ───────────────────────────── A1-05d · Σ sau khi đọc theo dạng đã duyệt ─────────────────────────────
def test_A1_05d_sigma_lech_khi_RI_doc_sai_dang_do_R_ANHXA_05(monkeypatch):
    """Đường độc lập vẫn đọc theo dạng đã duyệt: nếu `chuan_hoa` đọc nhầm dạng ⇒ Σ lệch ⇒ ĐỎ (Đ5 — phép phá phải thấy ĐỎ)."""
    b = duyet(de_xuat(VN))
    csv_ri, dd = ch.chuan_hoa(VN, b)
    assert dd["ket"] == "XANH" and dd["sigma"]["no_mong"] == dd["sigma"]["no_ri"]
    sai = copy.deepcopy(b)
    sai["dang_so_tien"] = {"Debit": "US", "Credit": "US"}                       # RI dựng bằng dạng SAI
    csv_sai, _ = ch.chuan_hoa(VN, sai)
    d2 = dc.doi_chieu(VN, b, csv_sai)                                         # đối chiếu theo dạng ĐÃ DUYỆT (VN)
    assert d2["ket"] == "DO" and set(d2["luat"]) & {"R-ANHXA-05", "R-ANHXA-06", "R-ANHXA-07"}


def test_A1_05d_sigma_khop_tay_cho_VN_va_US():
    for nd, no, co in ((US, "1242.00", "2000000"), (VN, "1242.00", "2000000")):
        dd = ch.chuan_hoa(nd, duyet(de_xuat(nd)))[1]
        assert dd["sigma"] == {"no_mong": no, "co_mong": co, "no_ri": no, "co_ri": co}


# ───────────────────────────── luật kiểm bản v2 ─────────────────────────────
def test_ban_v2_thieu_dang_so_tien_hoac_dang_so_la_09():
    b = duyet(de_xuat(US))
    del b["dang_so_tien"]
    assert ch.chuan_hoa(US, b)[1]["luat"] == ["R-ANHXA-09"]
    b = duyet(de_xuat(US))
    b["dang_so_tien"] = {"Debit": "US"}                                       # thiếu Credit
    assert ch.chuan_hoa(US, b)[1]["luat"] == ["R-ANHXA-09"]
    b["dang_so_tien"] = {"Debit": "XX", "Credit": "US"}                       # ngoài DANG_SO
    assert ch.chuan_hoa(US, b)[1]["luat"] == ["R-ANHXA-09"]


def test_ban_p100_cot_SO_thieu_dang_so_la_09_va_dang_so_tren_cot_chu_la_09():
    td = ["Timestamp", "Reference number", "ID PMSlip", "ID PMLine", "Status_Final", "Đơn vị tiền tệ (Currency)",
          "Tổng số tiền thanh toán (Transaction Amount)"]
    nd = tep([["09/01/2026", "FAKE", "PM1", "PM1-1", "Approve", "VND", "1,234.5"]], td)
    b = duyet(de_xuat(nd, "p100"))
    ok = ch.chuan_hoa(nd, b)
    assert ok[1]["ket"] == "XANH", ok[1]
    thieu = copy.deepcopy(b)
    next(c for c in thieu["cot"] if c["phep"] == "SO").pop("dang_so")
    assert ch.chuan_hoa(nd, thieu)[1]["luat"] == ["R-ANHXA-09"]
    tren_chu = copy.deepcopy(b)
    next(c for c in tren_chu["cot"] if c["phep"] == "CHON")["dang_so"] = "US"   # chỉ cho phép SO và cột tiền
    assert ch.chuan_hoa(nd, tren_chu)[1]["luat"] == ["R-ANHXA-09"]


# ───────────────────────────── bản v1 ⇒ KHUON_MOI ─────────────────────────────
def test_nhan_ban_v1_cung_van_tay_khong_con_la_da_duyet_ma_la_khuon_moi():
    b = duyet(de_xuat(US))
    vt = b["van_tay_khuon"]
    ket = nk.nhan(US, "x.csv", {vt: b}, ho="bank")
    assert ket["ket"] == "DA_DUYET" and ket["van_tay_khuon"] == vt
    cu = {**b, "phien_ban_luoc_do": 1}
    ket = nk.nhan(US, "x.csv", {vt: cu}, ho="bank")
    assert ket["ket"] == "KHUON_MOI" and "R-ANHXA-02" in ket["luat"]
    assert ket["cot_khac"]["phien_ban_cu"] == 1


def test_de_xuat_ra_ban_v2_va_bat_dau_bang_phien_ban_hien_hanh():
    assert de_xuat(US)["phien_ban_luoc_do"] == K.PHIEN_BAN_LUOC_DO == 2
