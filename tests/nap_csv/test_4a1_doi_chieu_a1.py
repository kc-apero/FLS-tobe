# -*- coding: utf-8 -*-
"""4A1 · A1-06 · A1-07 · A1-08 · A1-14 · A1-15 · A1-16 · A1-17 — `doi_chieu` thêm SỐ ĐẾM + Σ (⛔ giá trị) (WO-449 · rules v2 §3).

  A1-06 `dong_bo`   dòng ⛔ ngày ⇒ DÒNG BỎ (số dòng · Σ Nợ · Σ Có), ⛔ chặn, ⛔ vào RI
  A1-07 `ngoai_ky`  dòng ngoài kỳ của lô ⇒ (đếm · Σ), ⛔ vào RI kỳ, CHỈ BÁO
  A1-08 đối chiếu độc lập: dòng gốc = RI + rỗng + bỏ + ngoài kỳ; Σ gốc = Σ RI + Σ bỏ + Σ ngoài kỳ; dung sai 0
  A1-14 `va_cham`   cùng ngày·Debit·Credit·Ref ở ≥ 2 Source ⇒ đếm nhóm + dòng (bank)
  A1-15 `tien_am`   dòng Cash không có tiền > 0 ⇒ đếm + Σ
  A1-16 `ref_rong`  dòng PM có `Reference number` rỗng ⇒ đếm + Σ
  A1-17 `ft_ngay`   Số CT `FT<yy><ddd>` mang ngày ⇒ ngày dòng ≠ ngày suy ⇒ cờ  [GIẢ THUYẾT]
Dữ liệu BỊA (`SYN…` · `FAKE-…`). Σ mong tính BẰNG TAY. Đ3: mẫu số khai. Đ5: `mong` cạnh phép so.
"""
from __future__ import annotations

import copy
import csv
import io
import json

import pytest

from fls.agent import hop_dong_4a as hd
from fls.nap_csv import chuan_hoa as ch
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import doi_chieu_tep as dc

KY = "202609"
TD = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num"]


def tep(dong: list[list[str]], td: list[str] = TD) -> bytes:
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([td, *dong])
    return b.getvalue().encode("utf-8")


def duyet(nd: bytes, ho: str, **chon) -> dict:
    b = dx.de_xuat(nd, "x.csv", KY, None, ho=ho)
    b["trang_thai"] = "DA_DUYET"
    return b


def ri(csv_ri: str) -> list[dict[str, str]]:
    r = list(csv.reader(io.StringIO(csv_ri)))
    return [dict(zip(r[0], x)) for x in r[1:]]


def d_(ngay: str, no: str = "", co: str = "", ref: str = "FAKE", src: str = "R | SYN1_a", td=None) -> list[str]:
    return [ngay, "giả", "VND", no, co, ref, src, "1"]


# ───────────────────────────── A1-06 · dòng bỏ ─────────────────────────────
def test_A1_06_dong_khong_ngay_vao_danh_sach_bo_co_dem_va_sigma_khong_chan_khong_vao_ri():
    nd = tep([d_("01/09/2026", no="100"), d_("", no="300", ref="B1"), d_("02/09/2026", co="50"), d_("", co="40", ref="B2")])
    b = duyet(nd, "bank")
    csv_ri, r = ch.chuan_hoa(nd, b)
    assert r["ket"] == "XANH" and r["luat"] == [], r                                  # ⛔ chặn (sửa R-KY-01)
    assert r["dong_bo"] == {"so_dong": 2, "sigma": {"no": "300", "co": "40"}}          # mong tính TAY: 300 · 40
    assert len(ri(csv_ri)) == 2 and {x["Số chứng từ"] for x in ri(csv_ri)} == {"FAKE"}  # dòng bỏ ⛔ vào RI
    assert (r["so_dong_goc"], r["so_dong_ri"], r["so_dong_rong"]) == (4, 2, 0)
    assert r["sigma"] == {"no_mong": "100", "no_ri": "100", "co_mong": "50", "co_ri": "50"}      # mong/ri = phần VÀO RI; bỏ khai riêng
    assert r["sigma_goc"] == {"no": "400", "co": "90"}                                  # Σ gốc = RI + bỏ + ngoài kỳ


def test_A1_06_khong_co_dong_bo_thi_dem_0_sigma_0_mau_so_khai():
    nd = tep([d_("01/09/2026", no="100")])
    r = ch.chuan_hoa(nd, duyet(nd, "bank"))[1]
    assert r["dong_bo"] == {"so_dong": 0, "sigma": {"no": "0", "co": "0"}} and r["so_dong_goc"] == 1       # Đ3: mẫu số 1 ≠ 0


def test_A1_06_dong_bo_la_do_neu_ma_RI_van_chua_dong_do_doi_chieu_doc_lap_bat():
    nd = tep([d_("01/09/2026", no="100"), d_("", no="300")])
    b = duyet(nd, "bank")
    csv_ri, _ = ch.chuan_hoa(nd, b)
    sai = csv_ri + ",".join(["", "FAKE", "", "VND", "300", "", "R | SYN1_a", "SYN1", "112", "1"]) + "\n"     # RI lẫn dòng không ngày
    r = dc.doi_chieu(nd, b, sai)
    assert r["ket"] == "DO" and "R-ANHXA-07" in r["luat"] and "R-ANHXA-05" in r["luat"]


def test_ngay_ngoai_dang_van_la_do_08_khong_bi_nuot_vao_dong_bo():
    nd = tep([d_("01/09/2026", no="100"), d_("13/13/2026", no="7")])
    r = ch.chuan_hoa(nd, duyet(nd, "bank"))[1]
    assert r["ket"] == "DO" and "R-ANHXA-08" in r["luat"] and r["dong_bo"]["so_dong"] == 0 and r["o_ngoai_dang"] == {"Transaction date": 1}


# ───────────────────────────── A1-07 · ngoài kỳ ─────────────────────────────
def test_A1_07_ngoai_ky_chi_bao_khong_vao_ri_khong_chan():
    nd = tep([d_("01/09/2026", no="100"), d_("30/09/2026", co="20"), d_("31/08/2026", no="5"), d_("01/10/2026", co="6", ref="B")])
    b = duyet(nd, "bank")
    csv_ri, r = ch.chuan_hoa(nd, b, ky="2026-09")
    assert r["ket"] == "XANH", r
    assert r["ngoai_ky"] == {"so_dong": 2, "sigma": {"no": "5", "co": "6"}}
    assert len(ri(csv_ri)) == 2 and r["so_dong_goc"] == 4 and r["so_dong_ri"] == 2
    assert r["sigma_goc"] == {"no": "105", "co": "26"}
    assert r["sigma"] == {"no_mong": "100", "no_ri": "100", "co_mong": "20", "co_ri": "20"}
    assert dc.doi_chieu(nd, b, csv_ri, ky="2026-09")["ket"] == "XANH"                  # đường độc lập đếm CÙNG số dòng ngoài kỳ


def test_A1_07_ky_dang_YYYYMM_va_khong_ky_thi_khong_co_khai_niem_ngoai_ky():
    nd = tep([d_("01/09/2026", no="100"), d_("31/08/2026", no="5")])
    b = duyet(nd, "bank")
    assert ch.chuan_hoa(nd, b, ky="202609")[1]["ngoai_ky"]["so_dong"] == 1
    r = ch.chuan_hoa(nd, b)[1]
    assert r["ngoai_ky"] == {"so_dong": 0, "sigma": {"no": "0", "co": "0"}} and r["so_dong_ri"] == 2        # ⛔ ky ⇒ ⛔ lọc (mẫu số 2)


def test_A1_07_doi_chieu_bat_RI_con_dong_ngoai_ky():
    nd = tep([d_("01/09/2026", no="100"), d_("31/08/2026", no="5")])
    b = duyet(nd, "bank")
    csv_ri_day_du, _ = ch.chuan_hoa(nd, b)                                              # RI dựng KHÔNG lọc kỳ (2 dòng)
    r = dc.doi_chieu(nd, b, csv_ri_day_du, ky="2026-09")                                 # nhưng đối chiếu theo kỳ 2026-09 ⇒ RI thừa 1 dòng
    assert r["ket"] == "DO" and "R-ANHXA-07" in r["luat"] and "R-ANHXA-05" in r["luat"]


# ───────────────────────────── A1-08 · đồng nhất thức ─────────────────────────────
def test_A1_08_dong_goc_bang_ri_cong_rong_cong_bo_cong_ngoai_ky_sigma_dung_sai_0():
    nd = tep([d_("01/09/2026", no="100.10"), d_("", no="1"), ["", "", "", "", "", "", "", ""], d_("31/08/2026", co="2.20"), d_("02/09/2026", co="3")])
    b = duyet(nd, "bank")
    csv_ri, r = ch.chuan_hoa(nd, b, ky="2026-09")
    assert (r["so_dong_goc"], r["so_dong_ri"], r["so_dong_rong"], r["dong_bo"]["so_dong"], r["ngoai_ky"]["so_dong"]) == (5, 2, 1, 1, 1)
    assert r["so_dong_goc"] == r["so_dong_ri"] + r["so_dong_rong"] + r["dong_bo"]["so_dong"] + r["ngoai_ky"]["so_dong"]
    assert r["sigma_goc"] == {"no": "101.10", "co": "5.20"}                              # 100,10 + 1 · 2,20 + 3 (BẰNG TAY)
    assert r["ket"] == "XANH"
    sua = csv_ri.replace("100.10", "100.11")
    assert dc.doi_chieu(nd, b, sua, ky="2026-09")["luat"] == ["R-ANHXA-05"]              # lệch 0,01 ⇒ ĐỎ (dung sai 0)


# ───────────────────────────── A1-14 · va chạm khoá bank ─────────────────────────────
def test_A1_14_cung_ngay_debit_credit_ref_o_hai_source_la_va_cham_dem_nhom_va_dong():
    nd = tep([d_("01/09/2026", no="100", ref="R1", src="R | SYNA_a"), d_("01/09/2026", no="100", ref="R1", src="R | SYNB_b"),
              d_("01/09/2026", no="100", ref="R1", src="R | SYNC_c"),                      # nhóm 1: 3 dòng · 3 Source
              d_("02/09/2026", co="7", ref="R2", src="R | SYNA_a"), d_("02/09/2026", co="7", ref="R2", src="R | SYNB_b"),     # nhóm 2: 2 dòng · 2 Source
              d_("03/09/2026", no="9", ref="R3", src="R | SYNA_a"), d_("03/09/2026", no="9", ref="R3", src="R | SYNA_a"),     # CÙNG Source ⇒ ⛔ va chạm
              d_("04/09/2026", no="1", ref="R4", src="R | SYNA_a")])
    csv_ri, r = ch.chuan_hoa(nd, duyet(nd, "bank"))
    assert r["va_cham"] == {"so_nhom": 2, "so_dong": 5}
    assert {"ma": "R-A1-VA-CHAM", "cot": "Source", "so_o": 5} in r["canh_bao"] and r["ket"] == "XANH"       # cờ, ⛔ chặn
    assert len(ri(csv_ri)) == 8                                                       # AS-IS ghi đè lẫn nhau; FLS GIỮ đủ dòng (đếm + báo)


def test_A1_14_khong_va_cham_dem_0_va_chi_tinh_o_ho_bank():
    nd = tep([d_("01/09/2026", no="100", ref="R1", src="R | SYNA_a"), d_("01/09/2026", no="200", ref="R1", src="R | SYNB_b")])
    assert ch.chuan_hoa(nd, duyet(nd, "bank"))[1]["va_cham"] == {"so_nhom": 0, "so_dong": 0}
    nd2 = tep([d_("01/09/2026", no="100", ref="R1", src="R | SYNA_a"), d_("01/09/2026", no="100", ref="R1", src="R | SYNB_b")])
    assert ch.chuan_hoa(nd2, duyet(nd2, "cash"))[1]["va_cham"] == {"so_nhom": 0, "so_dong": 0}       # A1-14 nói về khoá BANK (script 201)


# ───────────────────────────── A1-15 · Cash tiền ≤ 0 ─────────────────────────────
def test_A1_15_cash_dong_khong_co_tien_duong_dem_va_sigma():
    nd = tep([d_("01/09/2026", no="100", src="R | SYNC_c"), d_("02/09/2026", no="-5", src="R | SYNC_c"),
              d_("03/09/2026", co="0", src="R | SYNC_c"), d_("04/09/2026", co="-2.5", src="R | SYNC_c"), d_("05/09/2026", src="R | SYNC_c")])
    csv_ri, r = ch.chuan_hoa(nd, duyet(nd, "cash"))
    assert r["tien_am"] == {"so_dong": 4, "sigma": {"no": "-5", "co": "-2.5"}}           # 4 dòng không có tiền > 0 (âm · 0 · âm · trống)
    assert {"ma": "R-A1-TIEN-AM", "cot": "Debit/Credit", "so_o": 4} in r["canh_bao"] and r["ket"] == "XANH"


def test_A1_15_chi_cash_va_khong_co_thi_dem_0():
    nd = tep([d_("01/09/2026", no="100"), d_("02/09/2026", no="-5")])
    assert ch.chuan_hoa(nd, duyet(nd, "bank"))[1]["tien_am"] == {"so_dong": 0, "sigma": {"no": "0", "co": "0"}}
    nd2 = tep([d_("01/09/2026", no="100")])
    assert ch.chuan_hoa(nd2, duyet(nd2, "cash"))[1]["tien_am"] == {"so_dong": 0, "sigma": {"no": "0", "co": "0"}}


# ───────────────────────────── A1-16 · PM Reference number rỗng ─────────────────────────────
TD_PM = ["Timestamp", "Reference number", "ID PMSlip", "ID PMLine", "Status_Final", "Đơn vị tiền tệ (Currency)",
         "Tổng số tiền thanh toán (Transaction Amount)"]


def test_A1_16_dong_pm_ref_rong_dem_va_sigma_khong_chan():
    nd = tep([["01/09/2026", "FAKE-1", "PM1", "PM1-1", "Approve", "VND", "1,000"], ["01/09/2026", "", "PM2", "PM2-1", "Approve", "VND", "250.5"],
              ["02/09/2026", "  ", "PM3", "PM3-1", "Approve", "VND", "10"]], TD_PM)
    csv_ri, r = ch.chuan_hoa(nd, duyet(nd, "p100"))
    assert r["ref_rong"] == {"so_dong": 2, "sigma": "260.5"}                              # 250,5 + 10 (BẰNG TAY)
    assert {"ma": "R-A1-REF-RONG", "cot": "Reference number", "so_o": 2} in r["canh_bao"] and r["ket"] == "XANH"
    assert len(ri(csv_ri)) == 3


def test_A1_16_chi_o_ho_p100():
    nd = tep([d_("01/09/2026", no="100", ref="")])
    assert ch.chuan_hoa(nd, duyet(nd, "bank"))[1]["ref_rong"] == {"so_dong": 0, "sigma": "0"}


# ───────────────────────────── A1-17 · FT<yy><ddd> mang ngày ─────────────────────────────
def test_A1_17_FT_yy_ddd_khac_ngay_dong_la_co_dem_dong_co_FT_va_dong_lech():
    nd = tep([d_("13/09/2026", no="1", ref="FT26256AAA111"),        # 256 = 13/09/2026 (năm 2026 không nhuận) ⇒ khớp
              d_("14/09/2026", no="2", ref="FT26256BBB222"),        # lệch 1 ngày
              d_("20/09/2026", no="4", ref="FT26999DDD444"),        # ddd = 999 ⇒ ⛔ suy được ⇒ tính LỆCH
              d_("21/09/2026", no="5", ref="PT0001")])              # ⛔ dạng FT ⇒ ⛔ tính
    b = duyet(nd, "bank")
    r = ch.chuan_hoa(nd, b)[1]
    assert r["ft_ngay"] == {"so_dong_co_ft": 3, "so_lech": 2}                            # mẫu số 3 dòng FT (PT… ⛔ tính); lệch: BBB + ddd=999
    assert {"ma": "R-A1-FT-NGAY", "cot": "Reference number", "so_o": 2} in r["canh_bao"]


def test_A1_17_ngay_dung_theo_FT_thi_khong_co_va_ngay_trong_chu_FT_hoa_thuong_khong_phan_biet_chi_nhan_FT_hoa():
    nd = tep([d_("13/09/2026", no="1", ref="FT26256AAA111"), d_("01/01/2026", no="2", ref="FT26001ZZZ"), d_("31/12/2026", no="3", ref="FT26365ZZZ")])
    r = ch.chuan_hoa(nd, duyet(nd, "bank"))[1]
    assert r["ft_ngay"] == {"so_dong_co_ft": 3, "so_lech": 0}                             # 001 = 01/01 · 365 = 31/12 (2026) · mong 0 lệch, mẫu số 3
    assert not [c for c in r["canh_bao"] if c["ma"] == "R-A1-FT-NGAY"]
    nd2 = tep([d_("13/09/2026", no="1", ref="ft26256aaa111")])
    assert ch.chuan_hoa(nd2, duyet(nd2, "bank"))[1]["ft_ngay"] == {"so_dong_co_ft": 0, "so_lech": 0}


def test_A1_17_ngam_nam_nhuan():
    nd = tep([d_("31/12/2028", no="1", ref="FT28366ZZZ"), d_("29/02/2028", no="2", ref="FT28060ZZZ")])       # 2028 nhuận: 060 = 29/02 · 366 = 31/12
    assert ch.chuan_hoa(nd, duyet(nd, "bank"))[1]["ft_ngay"] == {"so_dong_co_ft": 2, "so_lech": 0}


# ───────────────────────────── luật chung ─────────────────────────────
def test_cac_khoa_moi_ton_tai_o_moi_ho_ke_ca_khi_ban_hong():
    nd = tep([d_("01/09/2026", no="100")])
    b = duyet(nd, "bank")
    r = ch.chuan_hoa(nd, b)[1]
    for khoa in ("dong_bo", "ngoai_ky", "va_cham", "tien_am", "ref_rong", "ft_ngay", "sigma_goc"):
        assert khoa in r, khoa
    xau = copy.deepcopy(b)
    xau["ho"] = "xyz"
    r2 = ch.chuan_hoa(nd, xau)[1]
    assert r2["ket"] == "DO" and r2["luat"] == ["R-ANHXA-09"]
    for khoa in ("dong_bo", "ngoai_ky", "va_cham", "tien_am", "ref_rong", "ft_ngay", "sigma_goc"):
        assert khoa in r2, khoa                                                        # ĐỎ sớm vẫn mang đủ khoá (hình báo cáo ổn định)


def test_bao_cao_khong_mang_gia_tri_o():
    nd = tep([d_("13/09/2026", no="7654321.5", ref="FT26256SECRETREF"), d_("", no="999", ref="SECRETREF2", src="R | SYNSECRET_x")])
    r = ch.chuan_hoa(nd, duyet(nd, "bank"))[1]
    van = json.dumps(r, ensure_ascii=False)
    assert "SECRETREF" not in van and "SYNSECRET" not in van and "FT26256" not in van


# ───────────────────────────── A1 → A4-01 · `theo_nhom` (hợp đồng @ 5a7bd0d) ─────────────────────────────
def test_theo_nhom_khoa_la_hang_so_hop_dong_va_mac_dinh_rong_o_moi_nhanh_tra_ve():
    assert hd.KHOA_DOI_CHIEU_THEO_NHOM == "theo_nhom"
    _csv, r = ch.chuan_hoa(b"", duyet(tep([d_("01/09/2026", no="1")]), "bank"))                   # nhánh ĐỎ sớm (tệp rỗng) vẫn có khoá
    assert r["ket"] == "DO" and r[hd.KHOA_DOI_CHIEU_THEO_NHOM] == {}


def test_theo_nhom_bank_nhom_theo_tai_khoan_tien_te_ngay_dem_dong_ri_va_sigma_no_co_bang_tay():
    nd = tep([d_("09/01/2026", no="100", src="R | SYN1_a"),
              d_("09/01/2026", co="30.50", src="R | SYN1_a", ref="F2"),
              ["09/01/2026", "giả", "USD", "5", "", "F3", "R | SYN1_a", "1"],
              d_("09/02/2026", no="7", src="R | SYN1_a", ref="F4"),
              d_("09/01/2026", no="1", src="R | SYN2_b", ref="F5"),
              d_("", no="999", ref="BO"),                                                       # dòng BỎ ⛔ vào nhóm
              d_("08/31/2026", no="888", ref="NK")])                                            # ngoài kỳ ⛔ vào nhóm
    csv_ri, r = ch.chuan_hoa(nd, duyet(nd, "bank"), ky=KY)
    t = r["theo_nhom"]
    mong = {"R | SYN1_a|VND|2026-09-01": {"n": 2, "no": "100", "co": "30.50"},
            "R | SYN1_a|USD|2026-09-01": {"n": 1, "no": "5", "co": "0"},
            "R | SYN1_a|VND|2026-09-02": {"n": 1, "no": "7", "co": "0"},
            "R | SYN2_b|VND|2026-09-01": {"n": 1, "no": "1", "co": "0"}}
    assert len(ri(csv_ri)) == 5 and t == mong, t                                                # mẫu số khai: 5 dòng RI · 4 nhóm
    assert sum(g["n"] for g in t.values()) == len(ri(csv_ri))                                   # Σ n nhóm = số dòng RI
    assert all(isinstance(g["no"], str) and isinstance(g["co"], str) for g in t.values())       # tiền là CHUỖI Decimal


def test_theo_nhom_cash_cung_co_va_cac_ho_khac_la_rong():
    nd = tep([d_("09/01/2026", no="10", src="R | SYNC_c")])
    _c, r = ch.chuan_hoa(nd, duyet(nd, "cash"), ky=KY)
    assert r["theo_nhom"] == {"R | SYNC_c|VND|2026-09-01": {"n": 1, "no": "10", "co": "0"}}
    td_pe = list(hd.RI_PE)
    nd2 = tep([["ID1"] * len(td_pe)], td_pe)
    b2 = duyet(nd2, "pe")
    _c2, r2 = ch.chuan_hoa(nd2, b2, ky=KY)
    assert r2["theo_nhom"] == {}                                                                # pe ⛔ thuộc A4-01 cấp tài khoản
