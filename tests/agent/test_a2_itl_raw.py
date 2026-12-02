# -*- coding: utf-8 -*-
"""WO-449 làn 4A2 — `fls.agent.a2_itl_raw.dung_itl_raw` (A2-01 … A2-11). Dữ liệu BỊA (`tests/agent/a2_gia.py`).

Mỗi bài khai `mong` TRƯỚC (Đ5) và đếm mẫu số trước khi tin số `0` (Đ3).
"""
from __future__ import annotations

import ast
import copy
import importlib.util
import pathlib
import random
import re
import sys
from decimal import Decimal

import pytest

from fls.agent import a2_itl_raw as a2
from fls.agent import hop_dong_4a as hd
from fls.canon.spec import CANON_COLS
from fls.ledger.classifying import VI_TRI_CLASSIFYING
from tests.agent import a2_gia as g

GOC = pathlib.Path(__file__).resolve().parents[2]


def chay(r, mm=None, ky="2026-09", **kw):
    return a2.dung_itl_raw(r, g.MM if mm is None else mm, ky, **kw)


def hang(kq, so_ct_idx=0):
    return kq["l1"][so_ct_idx]


# ───────────────────────────── hình dạng kết quả ─────────────────────────────
def test_hinh_dang_ket_qua_dung_hop_dong():
    r = g.ri(bank=[g.tien("FTA1", co=100)], p100=[g.pm("L1", "FTA1", 100)])
    kq = chay(r)
    assert tuple(kq) == hd.KHOA_KQ_A2                                    # 9 khoá, đúng thứ tự hợp đồng
    assert len(kq["l1"]) == 1                                          # mẫu số ≠ 0 (Đ3)
    chu = [c.letter for c in CANON_COLS]                                  # ⛔ hằng riêng — khoá = chữ cái của fls.canon.spec
    assert set(kq["l1"][0]) == set(chu) | set(hd.COT_KY_THUAT_L1)
    assert len(chu) == 38 and len(set(chu)) == 38 and chu[0] == "A" and chu[-1] == "AL"
    assert {k: CANON_COLS[VI_TRI_CLASSIFYING[k]].letter for k in hd.KHOI_4A} == hd.COT_KHOI_L1   # hợp đồng ↔ classifying.py
    n = kq["l1_nguon"][0]
    assert n["khoa_ghep"] == kq["l1"][0]["khoa_ghep"]
    assert set(n) - {"khoa_ghep"} == set(chu)
    assert all(v in hd.NGUON_O or v.startswith("RULE:") for k, v in n.items() if k != "khoa_ghep")


def test_chu_ky_ham_ba_tham_so_vi_tri_va_xac_dinh():
    r = g.ri(bank=[g.tien("FTA1", co=100)], p100=[g.pm("L1", "FTA1", 100)])
    a = chay(copy.deepcopy(r))
    b = chay(copy.deepcopy(r))
    assert a == b


def test_ky_sai_dinh_dang_NO():
    with pytest.raises(ValueError, match="ky"):
        chay(g.ri(bank=[g.tien("FTA1", co=1)]), ky="2026-9")


def test_ri_thieu_cot_NO_co_ten():
    r = g.ri(bank=[{"Số chứng từ": "FTA1"}])
    with pytest.raises(ValueError, match="PS Nợ"):
        chay(r)


def test_ri_rong_NO_khong_xanh_tren_tap_rong():                       # Đ3
    with pytest.raises(ValueError, match="bank"):
        chay(g.ri())


def test_tien_la_Decimal_khong_float():
    van = (GOC / "fls/agent/a2_itl_raw.py").read_text(encoding="utf-8")
    cam = [n.lineno for n in ast.walk(ast.parse(van)) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "float"]
    assert cam == []
    import fls.agent.a2_itl_raw as m
    assert "float" not in {type(v).__name__ for v in vars(m).values() if not callable(v)}


# ───────────────────────────── A2-01 khoá dòng ─────────────────────────────
def _khoa_tools():
    sp = importlib.util.spec_from_file_location("bo_ba_hd1_do", GOC / "tools/khuon_dong_bang/_bo_ba_hd1.py")
    m = importlib.util.module_from_spec(sp)
    sys.path.insert(0, str(GOC))
    sp.loader.exec_module(m)
    return m.khoa_ghep


def test_A2_01_khoa_bang_phep_bam_cua_khuon_HD1():
    kg = _khoa_tools()
    mau = [("FTA1", "0", "100", "VND", g.SRC), ("4.36619E+15", "1,234.50", "", "usd", g.SRC2), ("PT0001", "5", "0", "VND", g.SRC)]
    for so_ct, no, co, cur, tk in mau:
        hang_l1 = [None, so_ct, None, cur, no, co, tk]
        assert a2.khoa_dong(so_ct, no, co, tk, cur) == kg(hang_l1)
    assert len({a2.khoa_dong(*m[:1], m[1], m[2], m[4], m[3]) for m in mau}) == 3


def test_A2_01_cash_them_thu_tu_n_va_bank_chi_them_khi_trung():
    cash = [g.tien("PT0001", no=5, ho="cash", tk=g.SRC2), g.tien("PT0001", no=5, ho="cash", tk=g.SRC2),
            g.tien("PT0002", no=7, ho="cash", tk=g.SRC2)]
    bank = [g.tien("FTA1", co=9), g.tien("FTA1", co=9), g.tien("FTA2", co=3)]
    kq = chay(g.ri(bank=bank, cash=cash))
    ks = [h["khoa_ghep"] for h in kq["l1"]]
    assert len(ks) == 6 and len(set(ks)) == 6                          # không còn trùng
    cash_k = [h["khoa_ghep"] for h in kq["l1"] if h["Sổ"] == "111"]
    assert [k.rsplit("#", 1)[1] for k in cash_k] == ["1", "2", "1"]    # Cash luôn có #n, thứ tự trong CÙNG khoá
    bank_k = [h["khoa_ghep"] for h in kq["l1"] if h["Sổ"] == "112"]
    assert ["#" in k for k in bank_k] == [False, True, False]           # bank: lần đầu giữ nguyên, lần trùng thêm #2
    assert bank_k[1].endswith("#2")
    assert kq["dem"]["trung_khoa"] == 1                                  # cờ có số đếm (mong 1: một khoá bank trùng)


def test_A2_01_ITL_No_giu_de_doi_chieu_KHONG_lam_khoa():
    bank = [g.tien("FTA1", co=9, ngay="2026-09-02"), g.tien("FTA2", co=3, ngay="2026-09-01")]
    kq = chay(g.ri(bank=bank))
    assert [h["AL"] for h in kq["l1"]] == ["1", "2"]                    # AL = thứ tự trong lưới đã SORT theo ngày
    assert [h["B"] for h in kq["l1"]] == ["FTA2", "FTA1"]
    assert all("AL" not in h["khoa_ghep"] for h in kq["l1"])
    k1 = {h["B"]: h["khoa_ghep"] for h in kq["l1"]}
    kq2 = chay(g.ri(bank=[g.tien("FTA0", co=1, ngay="2026-08-30")] + bank))   # chèn lùi ngày ⇒ AL đổi, khoá ⛔ đổi
    k2 = {h["B"]: h["khoa_ghep"] for h in kq2["l1"]}
    assert k1["FTA1"] == k2["FTA1"] and k1["FTA2"] == k2["FTA2"]
    assert {h["B"]: h["AL"] for h in kq2["l1"]}["FTA2"] == "2"


def test_xep_112_truoc_111_sau_ngay_tang_on_dinh():
    bank = [g.tien("FTB1", co=1, ngay="2026-09-03"), g.tien("FTB2", co=1, ngay="2026-09-01")]
    cash = [g.tien("PT1", no=1, ho="cash", ngay="2026-09-01", tk=g.SRC2)]
    kq = chay(g.ri(bank=bank, cash=cash))
    assert [h["B"] for h in kq["l1"]] == ["FTB2", "PT1", "FTB1"]        # cùng ngày 09-01: 112 (FTB2) trước 111 (PT1)


# ───────────────────────────── A2-02 ghép tới ID PMLine ─────────────────────────────
def test_A2_02_hinh_A_ghep_15_cot_H_den_V_va_N_la_PMLine_khong_PMSlip():
    r = g.ri(bank=[g.tien("FTA1", co=100)], p100=[g.pm("PML-7", "FTA1", 100, slip="PMS-7", cdt1="C-A", hdc="H-A")])
    h = hang(chay(r))
    assert h["N"] == "PML-7" and h["M"] == "PMS-7"
    assert (h["H"], h["L"], h["S"], h["T"], h["U"], h["V"]) == ("Thanh toán (Regular)", g.PHAP_NHAN, "H-A", "C-A", "C-A", "Approve")
    for c in "HIJKLMNOPQRSTUV":
        assert c in h


def test_A2_02_PMSlip_trung_giua_PE_va_PI_van_toi_dung_PMLine():      # PE00012 và PI00012 cùng ra PM00012
    pm1 = g.pm("PML-1", "FTA1", 100, slip="PM00012", hdc="H-1")
    pm2 = g.pm("PML-2", "FTA2", 200, slip="PM00012", hdc="H-2")
    r = g.ri(bank=[g.tien("FTA1", co=100), g.tien("FTA2", co=200)], p100=[pm1, pm2])
    kq = chay(r)
    d = {h["B"]: h for h in kq["l1"]}
    assert d["FTA1"]["N"] == "PML-1" and d["FTA1"]["S"] == "H-1"
    assert d["FTA2"]["N"] == "PML-2" and d["FTA2"]["S"] == "H-2"
    assert d["FTA1"]["M"] == d["FTA2"]["M"] == "PM00012"


def test_A2_02_hinh_C_N_bank_1_PM_moi_dong_nhan_cot_cung_PM_line():
    r = g.ri(bank=[g.tien("FTC1", co=60), g.tien("FTC1", co=40, ngay="2026-09-02")],
             p100=[g.pm("PML-C", "FTC1", 100, hdc="H-C")])
    kq = chay(r)
    assert [h["N"] for h in kq["l1"]] == ["PML-C", "PML-C"] and [h["S"] for h in kq["l1"]] == ["H-C", "H-C"]
    assert kq["hang_cho"] == []


def test_A2_02_hinh_B_cung_HD_CDT1_ghep_lay_cot_tu_dong_dau_co_dem():
    r = g.ri(bank=[g.tien("FTB1", co=100)],
             p100=[g.pm("PML-B1", "FTB1", 40, hdc="H-B", cdt1="C-B"), g.pm("PML-B2", "FTB1", 60, hdc="H-B", cdt1="C-B")])
    kq = chay(r)
    h = hang(kq)
    assert (h["S"], h["T"], h["N"]) == ("H-B", "C-B", "PML-B1") and kq["hang_cho"] == []
    assert kq["dem"]["hinh"]["B"] == 1


@pytest.mark.parametrize("hinh,bank,pms,ly", [
    ("D", [g.tien("FTD1", co=50), g.tien("FTD1", co=50)], [g.pm("P1", "FTD1", 60), g.pm("P2", "FTD1", 40)], "HINH_D"),
    ("E", [g.tien("FTE1", co=100, cur="USD")], [g.pm("P1", "FTE1", 100, cur="VND")], "HINH_E"),
    ("F", [g.tien("FTF1", co=100)], [g.pm("P1", "FTF1", 5000)], "HINH_F"),
])
def test_A2_02_hinh_D_E_F_hang_cho_co_ly_do_cot_PM_de_trong(hinh, bank, pms, ly):
    kq = chay(g.ri(bank=bank, p100=pms))
    assert len(kq["l1"]) == len(bank) and kq["hang_cho"], hinh
    assert {x["ly_do"] for x in kq["hang_cho"]} == {ly}
    assert all(set(x) == set(hd.COT_HANG_CHO) and x["lam_boi"] == "A2" and x["ly_do"] in hd.LY_DO_HANG_CHO for x in kq["hang_cho"])
    assert all(h["S"] is None and h["N"] is None for h in kq["l1"])    # ⛔ lấy dòng đầu
    assert kq["dem"]["hinh"][hinh] >= 1


def test_A2_02_ma_dung_lai_sigma_khong_khop_la_F_khong_lay_dong_dau():
    pms = [g.pm("P1", "FTX9", 100000, hdc="H-1"), g.pm("P2", "FTX9", 70000, hdc="H-2")]   # cùng mã, hai lệnh khác nhau
    kq = chay(g.ri(bank=[g.tien("FTX9", co=100000)], p100=pms))
    assert hang(kq)["S"] is None and {x["ly_do"] for x in kq["hang_cho"]} == {"HINH_F"}


def test_A2_02_dung_sai_VND_1000_ngoai_te_0_QD_ITL_57_62():
    ok = chay(g.ri(bank=[g.tien("FTV1", co=100500)], p100=[g.pm("P1", "FTV1", 100000)]))
    assert hang(ok)["N"] == "P1"                                         # lệch 500 VND ≤ 1.000
    ko = chay(g.ri(bank=[g.tien("FTV2", co=102000)], p100=[g.pm("P1", "FTV2", 100000)]))
    assert hang(ko)["N"] is None and ko["hang_cho"][0]["ly_do"] == "HINH_F"
    usd = chay(g.ri(bank=[g.tien("FTV3", co="100.01", cur="USD")], p100=[g.pm("P1", "FTV3", "100.00", cur="USD")]))
    assert hang(usd)["N"] is None and usd["hang_cho"][0]["ly_do"] == "HINH_F"


def test_A2_02_khong_co_ma_hoac_khong_thay_PM_khong_phai_hang_cho_chi_dem():
    r = g.ri(bank=[g.tien("", co=1), g.tien("FTZ9", co=1)], p100=[g.pm("P1", "FTOTHER", 1)])
    kq = chay(r)
    assert kq["hang_cho"] == [] and kq["dem"]["khong_co_ma"] == 1 and kq["dem"]["khong_thay_ma_pm"] == 1


def test_A2_02_ma_tham_chieu_chuan_hoa_nhu_pm_join():
    r = g.ri(bank=[g.tien("ft-a1 ", co=100)], p100=[g.pm("PML-1", "FTA1", 100)])
    assert hang(chay(r))["N"] == "PML-1"


# ───────────────────────────── A2-03 B nhiều HD ─────────────────────────────
def test_A2_03_B_HD_khac_nhau_hang_cho_B_NHIEU_HD_cot_trong():
    r = g.ri(bank=[g.tien("FTB1", co=100)],
             p100=[g.pm("PML-B1", "FTB1", 40, hdc="H-1", cdt1="C"), g.pm("PML-B2", "FTB1", 60, hdc="H-2", cdt1="C")])
    kq = chay(r)
    assert hang(kq)["S"] is None and hang(kq)["N"] is None
    assert {(x["ly_do"], x["khoi"]) for x in kq["hang_cho"]} == {("B_NHIEU_HD", "hd")}
    assert kq["dem"]["luat"]["R-A2-B-NHIEU-HD"] == 1


def test_A2_03_B_CDT1_khac_nhau_cung_la_hang_cho():
    r = g.ri(bank=[g.tien("FTB1", co=100)],
             p100=[g.pm("PML-B1", "FTB1", 40, hdc="H", cdt1="C-1"), g.pm("PML-B2", "FTB1", 60, hdc="H", cdt1="C-2")])
    kq = chay(r)
    assert {(x["ly_do"], x["khoi"]) for x in kq["hang_cho"]} == {("B_NHIEU_HD", "cdt1")}


# ───────────────────────────── A2-04 Payee hai đường ─────────────────────────────
def test_A2_04_duong_1_AS_IS_PELine_PE_Unpivot():
    r = g.ri(bank=[g.tien("FTP1", co=10)], p100=[g.pm("PML-1", "FTP1", 10, pe_line="PEL-1")], pe_=[g.pe("PEL-1", "VD-A")])
    kq, khac = a2.dung_itl_raw_chi_tiet(r, g.MM, "2026-09")
    assert hang(kq)["Y"] == "VD-A" and khac == []                        # đường 1 = AS-IS ⇒ ⛔ nằm danh sách "khác AS-IS"


def test_A2_04_duong_2_PI_luong_PILine_PI_Unpivot_PELine_PE_Unpivot_khac_AS_IS():
    r = g.ri(bank=[g.tien("FTP2", co=10)], p100=[g.pm("PML-2", "FTP2", 10, pi_line="PIL-2")],
             pi_=[g.pi("PIL-2", pe_line="PEL-9")], pe_=[g.pe("PEL-9", "VD-B")])
    kq, khac = a2.dung_itl_raw_chi_tiet(r, g.MM, "2026-09")
    assert hang(kq)["Y"] == "VD-B"
    assert [(k[1], k[2]) for k in khac if k[1] == "Y"] == [("Y", "A2-04:DUONG-2-PI")]
    assert kq["dem"]["khac_as_is_o"]["A2-04:DUONG-2-PI"] == 1


def test_A2_04_khong_co_duong_nao_Y_trong_nguon_TRONG():
    r = g.ri(bank=[g.tien("FTP3", co=10)], p100=[g.pm("PML-3", "FTP3", 10)])
    kq = chay(r)
    assert hang(kq)["Y"] is None and kq["l1_nguon"][0]["Y"] == "TRONG"


# ───────────────────────────── A2-05 PI ─────────────────────────────
def test_A2_05_PI_vao_AB_AC_AD_AE_AF_con_W_X_khong_dung():
    r = g.ri(bank=[g.tien("FTI1", co=10)], p100=[g.pm("PML-1", "FTI1", 10, pi_line="PIL-1", pe_line="PEL-1")],
             pi_=[g.pi("PIL-1", pe_line="PEL-1", bd="2026-07-01", kt="2026-07-31", hoa_don="h.pdf", khac="k.pdf", ghi_chu="gc")],
             pe_=[g.pe("PEL-1", "VD-C")])
    h = hang(chay(r))
    assert (h["AB"], h["AC"], h["AD"], h["AE"], h["AF"]) == ("2026-07-01", "2026-07-31", "h.pdf", "k.pdf", "gc")
    assert h["W"] is None and h["X"] is None                             # A2-05: W/X ⛔ dựng


def test_A2_05_PILine_khong_co_thi_AB_den_AF_trong():
    r = g.ri(bank=[g.tien("FTI2", co=10)], p100=[g.pm("PML-2", "FTI2", 10)])
    kq = chay(r)
    assert all(hang(kq)[c] is None for c in ("AB", "AC", "AD", "AE", "AF"))
    assert kq["l1_nguon"][0]["AB"] == "TRONG"


# ───────────────────────────── A2-06 LE + AK · A2-10 R-A2-LE ─────────────────────────────
def test_A2_06_LE_tach_phap_nhan_AK_true_khi_trung():
    r = g.ri(bank=[g.tien("FTL1", co=10)], p100=[g.pm("PML-1", "FTL1", 10, pn="LETEST - Ten ngan - Y")])
    h = hang(chay(r))
    assert (h["AG"], h["AH"], h["AI"], h["AJ"], h["AK"]) == ("LETEST", "LETEST", "Ten", "ngan", "TRUE")      # SPLIT mặc định: MỖI ký tự của " - " là dấu tách


def test_A2_06_SPLIT_Sheets_tach_theo_TUNG_ky_tu_dau_tach_gach_noi_cung_tach():     # ĐO 02/12: 26 ô AI/AJ lệch nếu tách đúng chuỗi " - "
    assert a2._split_sheets("LE1 - Foo-Bar - Z", " - ") == ["LE1", "Foo", "Bar", "Z"]
    assert a2._split_sheets("  A -- B ", " - ") == ["A", "B"]                          # dấu liền nhau gộp một · rỗng bỏ
    r = g.ri(bank=[g.tien("FTL4", co=10)], p100=[g.pm("PML-4", "FTL4", 10, pn="LETEST - Foo-Bar - Z")])
    h = hang(chay(r))
    assert (h["AH"], h["AI"], h["AJ"]) == ("LETEST", "Foo", "Bar")                  # AH:AJ = 3 mảnh đầu, ⛔ dồn phần dư


def test_A2_06_AK_chi_co_khi_dong_da_co_phap_nhan_tra_AS_IS_do_02_12():
    kq = chay(g.ri(bank=[g.tien("FTL5", co=10)]))                                   # không PM ⇒ AH rỗng ⇒ AK ⛔ FALSE
    assert hang(kq)["AG"] == g.LE and hang(kq)["AH"] is None and hang(kq)["AK"] is None


def test_A2_06_AK_false_khi_LE_theo_TK_khac_phap_nhan_tra():
    r = g.ri(bank=[g.tien("FTL2", co=10)], p100=[g.pm("PML-2", "FTL2", 10, pn="LEKHAC - Z - W")])
    assert hang(chay(r))["AK"] == "FALSE"


def test_A2_06_LE_tra_theo_Tai_khoan_nguyen_Source_khong_theo_Ma_TK():
    mm = {g.SRC: "LE-1", g.SRC2: "LE-2"}                                 # hai Source cùng Mã TK (REGEX) nhưng LE khác
    b1, b2 = g.tien("FTM1", co=1), g.tien("FTM2", co=1, tk=g.SRC2)
    b1["Mã TK"] = b2["Mã TK"] = "SAMEMATK"
    kq = chay(g.ri(bank=[b1, b2]), mm=mm)
    assert {h["B"]: h["AG"] for h in kq["l1"]} == {"FTM1": "LE-1", "FTM2": "LE-2"}


def test_A2_10_Source_khong_co_trong_Mapping_Master_DO_R_A2_LE_AL_rong():
    bank = [g.tien("FTN1", co=1, tk="R | LA_VND"), g.tien("FTN2", co=1, tk="R | LA_VND"), g.tien("FTN3", co=1)]
    kq = chay(g.ri(bank=bank))
    assert kq["dem"]["luat"]["R-A2-LE"] == 2                             # mong: 2 dòng thuộc 1 Source thiếu
    assert kq["dem"]["so_source_thieu_le"] == 1
    lac = [h for h in kq["l1"] if h["G"] == "R | LA_VND"]
    assert len(lac) == 2 and all(h["AG"] is None and h["AL"] is None for h in lac)   # AL rỗng khi AG rỗng (AS-IS)
    ok = [h for h in kq["l1"] if h["B"] == "FTN3"][0]
    assert ok["AG"] == g.LE and ok["AL"] is not None


def test_A2_10_du_Source_khong_co_cot_luat_khong_xuat_hien():
    kq = chay(g.ri(bank=[g.tien("FTN3", co=1)]))
    assert kq["dem"]["luat"].get("R-A2-LE", 0) == 0 and kq["dem"]["so_dong_l1"] == 1   # mẫu số 1 ⇒ 0 là KẾT QUẢ


# ───────────────────────────── A2-09 Classifying ─────────────────────────────
def test_A2_09_classifying_gia_tri_L1_neu_co_nguoc_lai_Need_to_manual_input():
    r = g.ri(bank=[g.tien("FTK1", co=10), g.tien("FTK2", co=10)], p100=[g.pm("P1", "FTK1", 10, hdc="H-K", cdt1="C-K")])
    kq = chay(r)
    d = {h["B"]: (h, n) for h, n in zip(kq["l1"], kq["l1_nguon"])}
    c1 = a2.classifying_khoi(*d["FTK1"])
    assert c1["hd"] == "H-K" and c1["cdt1"] == "C-K" and c1["pay_type"] == "Thanh toán (Regular)"
    assert c1["id_payee"] == "Need to manual input" and c1["invoice"] == "Need to manual input"   # PM ⛔ có PE/PI ⇒ VLOOKUP lỗi
    c2 = a2.classifying_khoi(*d["FTK2"])
    assert set(c2) == set(hd.KHOI_4A)
    assert all(v == "Need to manual input" for v in c2.values())          # không ghép PM ⇒ VLOOKUP lỗi ⇒ NTMI cả 7
    assert kq["dem"]["classifying_ntmi"]["hd"] == 1


def test_A2_09_PI_tra_duoc_nhung_o_rong_GIU_RONG_luat_B():
    r = g.ri(bank=[g.tien("FTK3", co=10)], p100=[g.pm("P1", "FTK3", 10, pi_line="PIL-1")],
             pi_=[g.pi("PIL-1", hoa_don="")])
    kq = chay(r)
    c = a2.classifying_khoi(kq["l1"][0], kq["l1_nguon"][0])
    assert c["invoice"] is None and c["svc_start"] == "2026-08-01"        # tra được, ô hoá đơn rỗng ⇒ rỗng; ⛔ NTMI


# ───────────────────────────── A2-11 PM ≠ Approve ─────────────────────────────
def test_A2_11_KHONG_loc_Status_Final_ghep_van_dung_va_co_cho_A4():
    r = g.ri(bank=[g.tien("FTS1", co=10), g.tien("FTS2", co=10)],
             p100=[g.pm("P1", "FTS1", 10, status="Pending", hdc="H-P"), g.pm("P2", "FTS2", 10, status="Approve")])
    kq = chay(r)
    d = {h["B"]: h for h in kq["l1"]}
    assert d["FTS1"]["N"] == "P1" and d["FTS1"]["V"] == "Pending"        # ⛔ lọc
    assert kq["dem"]["luat"]["R-A2-PM-CHUA-DUYET"] == 1
    assert kq["dem"]["pm_chua_duyet_khoa"] == [d["FTS1"]["khoa_ghep"]]


# ───────────────────────────── A2-07 H1000 ─────────────────────────────
def _h_ri(bank_tien="1000000", h_tien="1000000", extra=()):
    return g.ri(bank=[g.tien("FTH1", co=bank_tien)],
                h=[g.h1000("FTH1", "NIS", co=h_tien, cdt1="C-TONG"), *extra])


def test_A2_07_dong_bank_la_dong_ITL_nhan_tu_H1000_theo_So_CT():
    alloc = [g.h1000("FTH1", "GAH", co="600000", cdt1="C-1"), g.h1000("FTH1", "DC", co="400000", cdt1="C-2")]
    kq = chay(_h_ri(extra=alloc))
    assert len(kq["l1"]) == 1                                            # ⛔ đếm hai lần: H1000 KHÔNG thành thêm dòng L1
    h = hang(kq)
    assert (h["S"], h["T"], h["AG"]) == ("NIS", "C-TONG", "LETEST")
    assert kq["l1_nguon"][0]["S"] == "H1000" and kq["l1_nguon"][0]["T"] == "H1000"
    assert kq["hang_cho"] == [] and kq["dem"]["luat"].get("R-A2-H1000-SIGMA", 0) == 0
    assert kq["dem"]["h1000_dong_tong_khop"] == 1


def test_A2_07_chi_tiet_phan_bo_di_file_2_2_khong_cong_vao_file_1_2():
    alloc = [g.h1000("FTH1", "GAH", co="600000", cdt1="C-1"), g.h1000("FTH1", "DC", co="400000", cdt1="C-2")]
    kq = chay(_h_ri(extra=alloc))
    assert len(kq["h1000"]) == 2 and all(set(x) == set(hd.COT_H1000_CHI_TIET) for x in kq["h1000"])
    assert {x["Chủ dự toán (CDT1)"] for x in kq["h1000"]} == {"C-1", "C-2"}
    assert {x["khoa_ghep"] for x in kq["h1000"]} == {hang(kq)["khoa_ghep"]}
    assert sum(Decimal(x["PS Có"]) for x in kq["h1000"]) == Decimal("1000000")


def test_A2_07_sigma_lech_tren_1000_VND_hang_cho_H1000_SIGMA():
    kq = chay(_h_ri(h_tien="1002000"))
    assert [x["ly_do"] for x in kq["hang_cho"]] == ["H1000_SIGMA"]
    assert kq["dem"]["luat"]["R-A2-H1000-SIGMA"] == 1


def test_A2_07_sigma_lech_dung_1000_van_khop():
    kq = chay(_h_ri(h_tien="1001000"))
    assert kq["hang_cho"] == [] and kq["dem"]["h1000_dong_tong_khop"] == 1


def test_A2_07_tien_te_H1000_rong_la_KHONG_BIET_khong_phai_khac():          # ĐO 02/12: 9/176 Số CT dòng tổng ⛔ ghi tiền tệ
    kq = chay(g.ri(bank=[g.tien("FTH1", co=100)], h=[g.h1000("FTH1", "NIS", co=100, cur="")]))
    assert kq["hang_cho"] == [] and kq["dem"]["h1000_dong_tong_khop"] == 1


def test_A2_07_tien_te_H1000_khac_bank_hang_cho_du_Sigma_khop():
    kq = chay(g.ri(bank=[g.tien("FTH1", co=100)], h=[g.h1000("FTH1", "NIS", co=100, cur="USD")]))
    assert [x["ly_do"] for x in kq["hang_cho"]] == ["H1000_SIGMA"] and "tiền tệ" in kq["hang_cho"][0]["chi_tiet"]


def test_A2_07_H1000_khong_So_CT_va_So_CT_khong_co_bank_duoc_bao():
    kq = chay(g.ri(bank=[g.tien("FTH1", co=5)],
                   h=[g.h1000("", "NIS", co=5), g.h1000("FTNONE", "NIS", co=5), g.h1000("FTH1", "NIS", co=5)]))
    assert kq["dem"]["h1000_khong_so_ct"] == 1 and kq["dem"]["h1000_khong_co_bank"] == 1


def test_A2_07_nhieu_HD_tong_khac_nhau_cung_So_CT_hang_cho_khong_gan_nhan():
    kq = chay(g.ri(bank=[g.tien("FTH1", co=100)], h=[g.h1000("FTH1", "NIS", co=60), g.h1000("FTH1", "INT", co=40)]))
    assert hang(kq)["S"] is None and [x["ly_do"] for x in kq["hang_cho"]] == ["CHO_NGUOI"]


def test_A2_07_H1000_chi_dien_o_TRONG_khong_de_len_PM():
    r = g.ri(bank=[g.tien("FTH1", co=100)], p100=[g.pm("P1", "FTH1", 100, hdc="H-PM", cdt1="C-PM")],
             h=[g.h1000("FTH1", "NIS", co=100, cdt1="C-H")])
    kq = chay(r)
    assert (hang(kq)["S"], hang(kq)["T"]) == ("H-PM", "C-PM") and kq["dem"]["h1000_xung_dot_pm"] == 1


# ───────────────────────────── A2-08 PLT ─────────────────────────────
def _plt_ri(payee="VD-1", n_bank=1, ngay0=1, plt_rows=None, bd="2026-08-01"):
    bank, pms, pes, pis = [], [], [], []
    for i in range(n_bank):
        so = f"FTT{i}"
        bank.append(g.tien(so, co=100, ngay=f"2026-09-{ngay0 + i:02d}"))
        pms.append(g.pm(f"PL{i}", so, 100, pi_line=f"PIL{i}", hdc="GI | Gross Inflow"))
        pis.append(g.pi(f"PIL{i}", pe_line=f"PEL{i}", bd=bd))
        pes.append(g.pe(f"PEL{i}", payee))
    return g.ri(bank=bank, p100=pms, pi_=pis, pe_=pes, p=plt_rows or [])


def test_A2_08_khoa_Payee_yyyymm_No_n_va_khop_MID3():
    rows = [g.plt("VD-1-202608-No1", "VD-1", nhom="GI"), g.plt("VD-1-202608-No2", "VD-1", nhom="GI")]
    kq = chay(_plt_ri(n_bank=2, plt_rows=rows))
    assert len(kq["plt"]) == 2 and all(set(x) == set(hd.COT_PLT_LIEN_KET) for x in kq["plt"])
    assert sorted(x["Khoá B"] for x in kq["plt"]) == ["VD-1-202608-No1", "VD-1-202608-No2"]
    assert {x["Nhóm"] for x in kq["plt"]} == {"GI"} and {x["co_lech_payee"] for x in kq["plt"]} == {"FALSE"}
    ks = {h["khoa_ghep"]: h["B"] for h in kq["l1"]}
    n1 = [x for x in kq["plt"] if x["Khoá B"].endswith("No1")][0]
    assert ks[n1["khoa_ghep"]] == "FTT0"                                  # n theo (ngày, khoa_ghep): ngày sớm hơn ⇒ No1


def test_A2_08_n_co_dinh_theo_ngay_khong_theo_thu_tu_dong_GL():
    rows = [g.plt("VD-1-202608-No1", "VD-1"), g.plt("VD-1-202608-No2", "VD-1"), g.plt("VD-1-202608-No3", "VD-1")]
    base = _plt_ri(n_bank=3, plt_rows=rows)
    ket = []
    for seed in range(6):
        r = copy.deepcopy(base)
        random.Random(seed).shuffle(r["bank"])                            # AS-IS: n theo thứ tự dòng GL ⇒ trôi
        kq = chay(r)
        ket.append(tuple(sorted((next(h["B"] for h in kq["l1"] if h["khoa_ghep"] == x["khoa_ghep"]), x["Khoá B"])
                                for x in kq["plt"])))
    assert len(set(ket)) == 1 and len(ket[0]) == 3                        # mong: một kết quả, 3 liên kết


def test_A2_08_cung_ngay_phan_biet_bang_khoa_ghep_xac_dinh():
    rows = [g.plt("VD-1-202608-No1", "VD-1"), g.plt("VD-1-202608-No2", "VD-1")]
    base = _plt_ri(n_bank=2, ngay0=1, plt_rows=rows)
    for b in base["bank"]:
        b["Ngày chứng từ"] = "2026-09-01"
    a = chay(copy.deepcopy(base))
    base["bank"].reverse()
    b = chay(base)
    f = lambda kq: sorted((x["Khoá B"], x["khoa_ghep"]) for x in kq["plt"])  # noqa: E731
    assert f(a) == f(b) and len(f(a)) == 2


def test_A2_08_Payee_lech_MID3_co_co_lech_va_hang_cho():
    rows = [g.plt("VD-1-202608-No1", "VD-OTHER")]                         # khoá chữ nói VD-1 nhưng cột Payee MID3 = VD-OTHER
    kq = chay(_plt_ri(n_bank=1, plt_rows=rows))
    assert [x["co_lech_payee"] for x in kq["plt"]] == ["TRUE"]
    assert [x["ly_do"] for x in kq["hang_cho"]] == ["PLT_PAYEE_LECH"]


def test_A2_08_dong_chua_co_Payee_dem_cho_chay_lai_sau_A3():
    r = g.ri(bank=[g.tien("FTT0", co=100)], p100=[g.pm("PL0", "FTT0", 100)], p=[g.plt("VD-1-202608-No1", "VD-1")])
    kq = chay(r)
    assert kq["plt"] == [] and kq["dem"]["plt_khong_co_bank"] == 1 and kq["dem"]["plt_dong_cho_payee"] == 1


def test_A2_08_khop_thi_nhan_HD_cua_nhom_neu_PM_khong_co():
    r = _plt_ri(n_bank=1, plt_rows=[g.plt("VD-1-202608-No1", "VD-1", nhom="OMC")])
    r["p100"][0]["Budget Code (HDCode)"] = ""
    kq = chay(r)
    assert hang(kq)["S"] == "OMC | Online Marketing Cost" and kq["l1_nguon"][0]["S"] == "PLT"


def test_A2_08_RATE_qua_phan_bo_KS_AL_va_cdt1_duy_nhat_dien_T():
    rows = [g.plt("VD-1-202608-No1", "VD-1", pe_amt="100", pm_amt="100")]
    r = _plt_ri(n_bank=1, plt_rows=rows)
    r["p100"][0]["Chủ dự toán (CDT1)"] = ""
    kq = chay(r, pe_cdt1={("VD-1", "202608"): {"CDT-A": Decimal("100")}})
    assert hang(kq)["T"] == "CDT-A" and kq["l1_nguon"][0]["T"] == "PLT"
    assert kq["dem"]["plt_rate"]["vendor_thang"] == 1 and kq["dem"]["plt_rate"]["loi"] == []
    kq2 = chay(r, pe_cdt1={("VD-1", "202608"): {"CDT-A": Decimal("50"), "CDT-B": Decimal("50")}})
    assert hang(kq2)["T"] is None and kq2["dem"]["plt_rate"]["vendor_thang"] == 1       # 2 CDT1 ⇒ ⛔ chọn hộ


def test_A2_08_RATE_loi_co_ten_khi_tong_PE_bang_0_khong_im():
    rows = [g.plt("VD-1-202608-No1", "VD-1", pe_amt="0", pm_amt="100")]
    kq = chay(_plt_ri(n_bank=1, plt_rows=rows), pe_cdt1={("VD-1", "202608"): {"CDT-A": Decimal("0")}})
    loi = kq["dem"]["plt_rate"]["loi"]
    assert loi and a2.bam_ten("VD-1") in loi[0] and "VD-1" not in loi[0]          # R1-05: Payee ⛔ rõ — chỉ mã băm


def test_A2_08_noi_plt_sau_A3_dung_Payee_thang_Final_khong_de_len_PM_PI():
    rows = [g.plt("VD-1-202608-No1", "VD-1"), g.plt("VD-1-202608-No2", "VD-1")]
    r = g.ri(bank=[g.tien("FTT0", co=100, ngay="2026-09-02"), g.tien("FTT1", co=100, ngay="2026-09-01")], p=rows)
    kq = chay(r)
    assert kq["plt"] == [] and kq["dem"]["plt_dong_cho_payee"] == 2             # A2 một mình ⛔ dựng được khoá bank
    ks = {h["B"]: h["khoa_ghep"] for h in kq["l1"]}
    y_ab = {ks["FTT0"]: ("VD-1", "202608"), ks["FTT1"]: ("VD-1", "2026-08-15")}
    sau = a2.noi_plt(kq, rows, y_ab)
    assert sorted((x["khoa_ghep"], x["Khoá B"]) for x in sau["plt"]) == sorted(
        [(ks["FTT1"], "VD-1-202608-No1"), (ks["FTT0"], "VD-1-202608-No2")])      # ngày sớm hơn ⇒ No1
    assert sau["dem"]["y_ab_dien"] == 2 and sau["dem"]["plt_khong_co_bank"] == 0
    assert all(h["Y"] is None for h in kq["l1"])                                 # ⛔ sửa kq A2
    # dòng đã có Y/AB từ PM/PI ⇒ ⛔ đè
    r2 = _plt_ri(n_bank=1, plt_rows=[g.plt("VD-1-202608-No1", "VD-1")])
    kq2 = chay(r2)
    k0 = kq2["l1"][0]["khoa_ghep"]
    sau2 = a2.noi_plt(kq2, r2["plt"], {k0: ("VD-KHAC", "202601")})
    assert sau2["dem"]["y_ab_dien"] == 0 and [x["Khoá B"] for x in sau2["plt"]] == ["VD-1-202608-No1"]


def test_A2_08_noi_plt_Payee_lech_hang_cho():
    rows = [g.plt("VD-1-202608-No1", "VD-OTHER")]
    kq = chay(g.ri(bank=[g.tien("FTT0", co=100)], p=rows))
    k = kq["l1"][0]["khoa_ghep"]
    sau = a2.noi_plt(kq, rows, {k: ("VD-1", "202608")})
    assert [x["co_lech_payee"] for x in sau["plt"]] == ["TRUE"] and [x["ly_do"] for x in sau["hang_cho"]] == ["PLT_PAYEE_LECH"]


def test_A2_08_noi_plt_hd_final_dem_RIENG_tung_nhom():
    rows = [g.plt("VD-1-202608-No1", "VD-1", nhom="OMC"), g.plt("VD-1-202608-No2", "VD-1", nhom="OMC")]
    kq = chay(g.ri(bank=[g.tien("FTT0", co=100, ngay="2026-09-01"), g.tien("FTT1", co=100, ngay="2026-09-02")], p=rows))
    ks = {h["B"]: h["khoa_ghep"] for h in kq["l1"]}
    y_ab = {ks["FTT0"]: ("VD-1", "202608"), ks["FTT1"]: ("VD-1", "202608")}
    moi = a2.noi_plt(kq, rows, y_ab)
    assert sorted(x["Khoá B"] for x in moi["plt"]) == ["VD-1-202608-No1", "VD-1-202608-No2"]          # n đếm MỌI dòng
    hd_f = {ks["FTT0"]: "GI | Gross Inflow", ks["FTT1"]: "OMC | Online Marketing Cost"}                # chỉ FTT1 thuộc nhóm OMC
    rieng = a2.noi_plt(kq, rows, y_ab, hd_final=hd_f)
    assert [(x["khoa_ghep"], x["Khoá B"]) for x in rieng["plt"]] == [(ks["FTT1"], "VD-1-202608-No1")]


# ───────────────────────────── tầng ─────────────────────────────
def test_tang_a2_khong_import_db_repo_api_web():
    van = (GOC / "fls/agent/a2_itl_raw.py").read_text(encoding="utf-8")
    nhap = set()
    for n in ast.walk(ast.parse(van)):
        if isinstance(n, ast.Import):
            nhap |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            nhap.add(n.module)
    cam = [m for m in nhap if any(m == c or m.startswith(c + ".") for c in ("fls.db", "fls.repo", "fls.api", "fls.web", "psycopg", "tools"))]
    assert cam == [] and "fls.adapters.pm_join" in nhap                    # dùng lại pm_join (⛔ chép)


# ───────────────────────────── khoá kết quả thêm của hợp đồng (pm · plt_phan_bo · khac_as_is) ─────────────────────────────
def test_pm_chi_muc_moi_dong_p100_da_ghep_dung_hinh():
    r = g.ri(bank=[g.tien("FTA1", co=100), g.tien("FTF1", co=100), g.tien("FTN1", co=1)],
             p100=[g.pm("PML-A", "FTA1", 100), g.pm("PML-F", "FTF1", 5000), g.pm("PML-X", "FTNONE", 1, status="Pending")])
    kq = chay(r)
    assert len(kq["pm"]) == 3 and all(tuple(x) == hd.COT_PM_CHI_MUC for x in kq["pm"])
    assert {x["ID PMLine"]: x["da_ghep"] for x in kq["pm"]} == {"PML-A": True, "PML-F": False, "PML-X": False}
    assert {x["ID PMLine"]: x["Status_Final"] for x in kq["pm"]}["PML-X"] == "Pending"


def test_pm_chi_muc_hinh_B_moi_dong_PM_da_ghep_nhung_B_nhieu_HD_thi_khong():
    ok = chay(g.ri(bank=[g.tien("FTB1", co=100)], p100=[g.pm("P1", "FTB1", 40), g.pm("P2", "FTB1", 60)]))
    assert [x["da_ghep"] for x in ok["pm"]] == [True, True]
    ko = chay(g.ri(bank=[g.tien("FTB1", co=100)], p100=[g.pm("P1", "FTB1", 40, hdc="H1"), g.pm("P2", "FTB1", 60, hdc="H2")]))
    assert [x["da_ghep"] for x in ko["pm"]] == [False, False]


def test_khac_as_is_theo_ma_hop_dong_va_dong_khoa_ghep():
    cash = [g.tien("PT1", no=5, ho="cash", tk=g.SRC2)]
    bank = [g.tien("FTD1", co=50), g.tien("FTD1", co=50), g.tien("FTP2", co=10), g.tien("FTB9", co=100)]
    pms = [g.pm("P1", "FTD1", 60), g.pm("P2", "FTD1", 40), g.pm("PML-2", "FTP2", 10, pi_line="PIL-2"),
           g.pm("B1", "FTB9", 40, hdc="H1"), g.pm("B2", "FTB9", 60, hdc="H2")]
    kq = chay(g.ri(bank=bank, cash=cash, p100=pms, pi_=[g.pi("PIL-2", pe_line="PEL-9")], pe_=[g.pe("PEL-9", "VD-B")]))
    k = kq["khac_as_is"]
    assert set(k) <= set(hd.MA_KHAC_AS_IS) and "A4-14_LUONG_HAI_LAN" not in k            # A4-14 thuộc A4
    by = {h["B"]: h["khoa_ghep"] for h in kq["l1"]}
    assert len(k["A2-01_KHOA"]) == 2 and by["PT1"] in k["A2-01_KHOA"]                      # Cash luôn #n + dòng bank trùng khoá (#2)
    assert sum(x.endswith("#2") for x in k["A2-01_KHOA"]) == 1
    assert len(k["A2-02_HANG_CHO_DEF"]) == 2 and k["A2-02_MA_DUNG_LAI"] == [] and len(k["A2-03_B_NHIEU_HD"]) == 1 and k["A2-03_B_NHIEU_HD"] == [by["FTB9"]]
    assert k["A2-04_PAYEE_PI"] == [by["FTP2"]] and k["A2-08_PLT_N"] == []
    assert all(isinstance(v, list) and v == sorted(v) for v in k.values())


def test_khac_as_is_ma_dung_lai_la_F_co_tu_2_dong_PM_cung_ma_con_F_1_PM_la_hang_cho_def():
    pms = [g.pm("P1", "FTX9", 100000), g.pm("P2", "FTX9", 70000), g.pm("P3", "FTY9", 5000000)]
    kq = chay(g.ri(bank=[g.tien("FTX9", co=100000), g.tien("FTY9", co=100000)], p100=pms))
    by = {h["B"]: h["khoa_ghep"] for h in kq["l1"]}
    assert kq["khac_as_is"]["A2-02_MA_DUNG_LAI"] == [by["FTX9"]]            # mã dùng lại, Σ ⛔ khớp
    assert kq["khac_as_is"]["A2-02_HANG_CHO_DEF"] == [by["FTY9"]]           # F nhưng chỉ 1 dòng PM
    assert set(kq["khac_as_is"]) == {"A2-01_KHOA", "A2-02_MA_DUNG_LAI", "A2-02_HANG_CHO_DEF", "A2-03_B_NHIEU_HD", "A2-04_PAYEE_PI",
                                     "A2-07_H1000", "A2-08_PLT_N", "A2-02_AS_IS_TRUOT"}   # mọi mã A2 của hợp đồng, luôn đủ khoá
    assert kq["khac_as_is"]["A2-02_AS_IS_TRUOT"] == []                      # A2 ⛔ biết AS-IS ⇒ chỉ công cụ đo/HD1 gán mã này


def test_khac_as_is_A2_07_H1000_la_dong_duoc_gan_nhan_tu_H1000():
    kq = chay(g.ri(bank=[g.tien("FTH1", co=100), g.tien("FTH2", co=100)], h=[g.h1000("FTH1", "NIS", co=100)]))
    by = {h["B"]: h["khoa_ghep"] for h in kq["l1"]}
    assert kq["khac_as_is"]["A2-07_H1000"] == [by["FTH1"]] and kq["dem"]["h1000_gan_khoa"] == [by["FTH1"]]


def test_PM_thang_H1000_co_R_A2_PM_H1000_LECH_va_danh_sach_khoa_cho_A4():
    r = g.ri(bank=[g.tien("FTH1", co=100)], p100=[g.pm("P1", "FTH1", 100, hdc="H-PM", cdt1="C-PM")],
             h=[g.h1000("FTH1", "NIS", co=100, cdt1="C-H")])
    kq = chay(r)
    assert kq["dem"]["luat"]["R-A2-PM-H1000-LECH"] == 1 and kq["dem"]["pm_h1000_lech_khoa"] == [hang(kq)["khoa_ghep"]]
    assert hang(kq)["S"] == "H-PM"                                           # PM thắng
    ok = chay(g.ri(bank=[g.tien("FTH1", co=100)], p100=[g.pm("P1", "FTH1", 100, hdc="NIS", cdt1="C-H")],
                   h=[g.h1000("FTH1", "NIS", co=100, cdt1="C-H")]))
    assert ok["dem"]["luat"]["R-A2-PM-H1000-LECH"] == 0 and ok["dem"]["pm_h1000_lech_khoa"] == []       # trùng nhãn ⇒ ⛔ cờ


def test_pm_chi_muc_co_Timestamp_HD_CDT1_nguyen_tu_RI_p100():
    p = g.pm("P1", "FTA1", 100, hdc="H-A", cdt1="C-A")
    p["Timestamp"] = "2026-09-01 10:00:00"
    kq = chay(g.ri(bank=[g.tien("FTA1", co=100)], p100=[p]))
    x = kq["pm"][0]
    assert tuple(x) == hd.COT_PM_CHI_MUC
    assert (x["Timestamp"], x["Budget Code (HDCode)"], x["Chủ dự toán (CDT1)"]) == ("2026-09-01 10:00:00", "H-A", "C-A")


def test_khac_as_is_A2_08_PLT_N_la_dong_da_noi_khoa():
    kq = chay(_plt_ri(n_bank=1, plt_rows=[g.plt("VD-1-202608-No1", "VD-1")]))
    assert kq["khac_as_is"]["A2-08_PLT_N"] == [kq["plt"][0]["khoa_ghep"]]


def test_plt_phan_bo_rong_khi_khong_pe_cdt1_va_co_dong_moi_CDT1_khi_co():
    rows = [g.plt("VD-1-202608-No1", "VD-1", pe_amt="100", pm_amt="100")]
    kq = chay(_plt_ri(n_bank=1, plt_rows=rows))
    assert kq["plt_phan_bo"] == []
    kq = chay(_plt_ri(n_bank=1, plt_rows=rows), pe_cdt1={("VD-1", "202608"): {"CDT-A": Decimal("30"), "CDT-B": Decimal("70")}})
    pb = kq["plt_phan_bo"]
    assert len(pb) == 2 and all(tuple(x) == hd.COT_PLT_PHAN_BO for x in pb)
    assert {x["cdt1"]: Decimal(x["chia_pe"]) for x in pb} == {"CDT-A": Decimal("30"), "CDT-B": Decimal("70")}
    assert {x["cdt1"]: Decimal(x["chia_pm"]) for x in pb} == {"CDT-A": Decimal("30"), "CDT-B": Decimal("70")}
    assert sum(Decimal(x["chia_pe"]) for x in pb) == Decimal(pb[0]["pe"]) and sum(Decimal(x["chia_pm"]) for x in pb) == Decimal(pb[0]["pm"])


def test_ten_cot_RI_PE_PI_doc_qua_hop_dong_khong_go_cung():
    assert a2.PI_VAO_L1 == dict(zip(("AB", "AC", "AD", "AE", "AF"), hd.RI_PI[3:8]))
    assert a2.PI_VAO_L1["AF"] == "Ghi chú (nếu có)" and "Ghi chú" not in a2.PI_VAO_L1.values()


# ───────────────────────────── vòng sửa sau R1 (KQ-454) ─────────────────────────────
def _ca_ra():
    """Một lô có đủ: hàng chờ (D) · H1000 · PLT · phân bổ · PM."""
    r = _plt_ri(n_bank=1, plt_rows=[g.plt("VD-1-202608-No1", "VD-1", pe_amt="100", pm_amt="100")])
    r["bank"] += [g.tien("FTD1", co=50, ngay="2026-09-05"), g.tien("FTD1", co=50, ngay="2026-09-05"), g.tien("FTH1", co=100)]
    r["p100"] += [g.pm("PD1", "FTD1", 60), g.pm("PD2", "FTD1", 40)]
    r["h1000"] = [g.h1000("FTH1", "NIS", co=100), g.h1000("FTH1", "GAH", co=100, cdt1="C-1")]
    return chay(r, pe_cdt1={("VD-1", "202608"): {"CDT-A": Decimal("100")}})


def test_R1_01_moi_danh_sach_ra_dung_COT_hop_dong_va_khoi_hang_cho_trong_mien():
    kq = _ca_ra()
    for khoa, cot in (("hang_cho", hd.COT_HANG_CHO), ("h1000", hd.COT_H1000_CHI_TIET), ("plt", hd.COT_PLT_LIEN_KET),
                      ("plt_phan_bo", hd.COT_PLT_PHAN_BO), ("pm", hd.COT_PM_CHI_MUC)):
        assert kq[khoa], khoa                                               # mẫu số ≠ 0 (Đ3): mỗi danh sách CÓ dòng
        assert all(tuple(x) == cot for x in kq[khoa]), khoa
    assert {x["khoi"] for x in kq["hang_cho"]} <= set(hd.KHOI_4A) | set(hd.KHOI_LUAT_THEM) | {hd.KHOI_CA_DONG}
    assert any(x["khoi"] == hd.KHOI_CA_DONG for x in kq["hang_cho"])
    assert set(hd.MA_KHAC_AS_IS) >= set(kq["khac_as_is"]) and all(isinstance(v, list) for v in kq["khac_as_is"].values())


def test_R1_01_ba_trieu_chung_pm_9_cot_hai_ma_moi_cung_co_dong_va_co_LECH():
    r = g.ri(bank=[g.tien("FTH1", co=100), g.tien("FTD1", co=50), g.tien("FTD1", co=50)],
             p100=[g.pm("P1", "FTH1", 100, hdc="H-PM"), g.pm("PD1", "FTD1", 60), g.pm("PD2", "FTD1", 40)],
             h=[g.h1000("FTH1", "NIS", co=100)])
    kq = chay(r)
    assert len(hd.COT_PM_CHI_MUC) == 9 and all(len(x) == 9 for x in kq["pm"])
    assert len(kq["khac_as_is"]["A2-02_HANG_CHO_DEF"]) == 2                  # D: hai dòng bank
    assert kq["dem"]["luat"]["R-A2-PM-H1000-LECH"] == 1                       # PM `H-PM` ≠ H1000 `NIS`
    ho = chay(g.ri(bank=[g.tien("FTH2", co=100)], h=[g.h1000("FTH2", "NIS", co=100)]))
    assert len(ho["khac_as_is"]["A2-07_H1000"]) == 1


# R1-02 ────────────────────────────────────────────────────────────────
def test_R1_02_noi_plt_tra_l1_l1_nguon_khac_as_is_da_cap_nhat_va_kq_goc_khong_doi():
    rows = [g.plt("VD-1-202608-No1", "VD-1", pe_amt="100", pm_amt="100")]
    kq = chay(g.ri(bank=[g.tien("FTT0", co=100)], p=rows))
    k = kq["l1"][0]["khoa_ghep"]
    sau = a2.noi_plt(kq, rows, {k: ("VD-1", "202608")}, pe_cdt1={("VD-1", "202608"): {"CDT-A": Decimal("100")}})
    assert {"plt", "plt_phan_bo", "hang_cho", "dem", "l1", "l1_nguon", "khac_as_is"} <= set(sau)
    h, n = sau["l1"][0], sau["l1_nguon"][0]
    assert (h["Y"], h["AB"], h["S"], h["T"]) == ("VD-1", "2026-08-01", "GI | Gross Inflow", "CDT-A")
    assert (n["Y"], n["AB"], n["S"], n["T"]) == ("RULE", "RULE", "PLT", "PLT") and n["khoa_ghep"] == h["khoa_ghep"] == k
    assert sau["khac_as_is"]["A2-08_PLT_N"] == [k] and set(sau["khac_as_is"]) == set(kq["khac_as_is"])
    assert kq["khac_as_is"]["A2-08_PLT_N"] == [] and kq["l1"][0]["Y"] is None and kq["l1_nguon"][0]["Y"] == "TRONG"   # ⛔ sửa kq gốc


def test_R1_02_noi_plt_o_da_co_tu_PM_PI_giu_nguyen_va_nguon_khong_doi():
    r = _plt_ri(n_bank=1, plt_rows=[g.plt("VD-1-202608-No1", "VD-1")])
    kq = chay(r)
    k = kq["l1"][0]["khoa_ghep"]
    sau = a2.noi_plt(kq, r["plt"], {k: ("VD-KHAC", "202601")})
    assert sau["l1"][0]["Y"] == "VD-1" and sau["l1_nguon"][0]["Y"] == "RI" and sau["l1"][0]["S"] == "GI | Gross Inflow"
    assert sau["l1_nguon"][0]["S"] == "RI"                                   # S từ PM ⇒ ⛔ PLT đè


# R1-03 ────────────────────────────────────────────────────────────────
def test_R1_03_H1000_ngoai_te_dung_sai_0_QD_ITL_62():
    ok = chay(g.ri(bank=[g.tien("FTU1", co="100.00", cur="USD")], h=[g.h1000("FTU1", "NIS", co="100.00", cur="USD")]))
    assert ok["hang_cho"] == [] and ok["dem"]["h1000_dong_tong_khop"] == 1
    ko = chay(g.ri(bank=[g.tien("FTU1", co="100.00", cur="USD")], h=[g.h1000("FTU1", "NIS", co="100.01", cur="USD")]))
    assert [x["ly_do"] for x in ko["hang_cho"]] == ["H1000_SIGMA"]            # lệch 0,01 USD ⇒ hàng chờ (⛔ dung sai 1.000)


def test_R1_03_dong_tong_ghi_PS_No_bank_ghi_PS_Co_van_khop():                 # ĐO 02/12: Σ Có thuần lệch 176/176
    kq = chay(g.ri(bank=[g.tien("FTN1", co=100000)], h=[g.h1000("FTN1", "NIS", no=100000)]))
    assert kq["hang_cho"] == [] and kq["dem"]["h1000_dong_tong_khop"] == 1
    lech = chay(g.ri(bank=[g.tien("FTN1", co=100000)], h=[g.h1000("FTN1", "NIS", no=50000)]))
    assert [x["ly_do"] for x in lech["hang_cho"]] == ["H1000_SIGMA"]


def test_R1_03_bank_ghi_PS_No_tien_la_PS_No():
    kq = chay(g.ri(bank=[g.tien("FTN2", no=100000)], h=[g.h1000("FTN2", "NIS", co=100000)]))
    assert kq["hang_cho"] == [] and kq["dem"]["h1000_dong_tong_khop"] == 1
    lech = chay(g.ri(bank=[g.tien("FTN2", no=100000)], h=[g.h1000("FTN2", "NIS", co=1)]))
    assert [x["ly_do"] for x in lech["hang_cho"]] == ["H1000_SIGMA"]


@pytest.mark.parametrize("hdc,la_tong", [("NIS | X", True), (" NIS | X", True), ("NIS", True), ("XNIS | X", False), ("GAH | X", False)])
def test_R1_03_HD_dong_tong_dang_NIS_thanh_phan_can_strip(hdc, la_tong):
    kq = chay(g.ri(bank=[g.tien("FTS9", co=100)], h=[g.h1000("FTS9", hdc, co=100)]))
    assert kq["dem"]["h1000_dong_tong_khop"] == (1 if la_tong else 0), hdc


# R1-04 · R1-07 · R1-08 · R1-11 ───────────────────────────────────────
def test_R1_07_NaN_Infinity_la_ValueError_co_ten_cot_khong_lo_gia_tri():
    for bad in ("NaN", "sNaN", "Infinity", "-Infinity"):
        r = g.ri(bank=[g.tien("FTX1", co=1)], p100=[g.pm("P1", "FTX1", 1)])
        r["bank"][0]["PS Có"] = bad
        with pytest.raises(ValueError, match="PS Có") as e:
            chay(r)
        assert bad not in str(e.value)
    r = g.ri(bank=[g.tien("FTX1", co=1)], p100=[g.pm("P1", "FTX1", 1)])
    r["p100"][0]["Tổng số tiền thanh toán (Transaction Amount)"] = "Infinity"
    with pytest.raises(ValueError, match="Tổng số tiền thanh toán"):
        chay(r)


def test_R1_08_Cash_vao_dem_n_PLT_va_dong_cash_thieu_Payee_cung_duoc_dem():
    cash = [g.tien("PT1", no=100, ho="cash", tk=g.SRC2, ngay="2026-09-01")]
    bank = [g.tien("FTT0", co=100, ngay="2026-09-02")]
    pms = [g.pm("PL-C", "PT1", 100, pi_line="PIL-C"), g.pm("PL-B", "FTT0", 100, pi_line="PIL-B")]
    pis = [g.pi("PIL-C", pe_line="PEL-C"), g.pi("PIL-B", pe_line="PEL-B")]
    pes = [g.pe("PEL-C", "VD-1"), g.pe("PEL-B", "VD-1")]
    rows = [g.plt("VD-1-202608-No1", "VD-1"), g.plt("VD-1-202608-No2", "VD-1")]
    kq = chay(g.ri(bank=bank, cash=cash, p100=pms, pi_=pis, pe_=pes, p=rows))
    ks = {h["B"]: h["khoa_ghep"] for h in kq["l1"]}
    assert {x["khoa_ghep"]: x["Khoá B"] for x in kq["plt"]} == {ks["PT1"]: "VD-1-202608-No1", ks["FTT0"]: "VD-1-202608-No2"}
    # dòng cash thiếu Payee ⇒ `plt_dong_cho_payee` đếm (AS-IS GL = 112 + 111)
    r2 = g.ri(bank=bank, cash=[g.tien("PT9", no=5, ho="cash", tk=g.SRC2)], p100=pms[1:], pi_=pis[1:], pe_=pes[1:],
              p=[g.plt("VD-1-202608-No1", "VD-1"), g.plt("VD-1-202608-No3", "VD-1")])
    assert chay(r2)["dem"]["plt_dong_cho_payee"] == 1


def test_R1_11_ngoai_ky_dem_dong_khac_ky_nhung_giu_trong_l1():
    kq = chay(g.ri(bank=[g.tien("FTK1", co=1, ngay="2026-08-31"), g.tien("FTK2", co=1, ngay="2026-09-01")]), ky="2026-09")
    assert kq["dem"]["ngoai_ky"] == 1 and len(kq["l1"]) == 2                  # C-A1-07: chỉ báo, ⛔ lọc


def test_R1_13_F_nhieu_bank_1_PM_la_HANG_CHO_DEF_khong_phai_ma_dung_lai():     # trả nhiều lần lệch Σ ≠ mã dùng lại
    kq = chay(g.ri(bank=[g.tien("FTM1", co=100000), g.tien("FTM1", co=100000, ngay="2026-09-02")],
                   p100=[g.pm("P1", "FTM1", 5000000)]))
    assert {x["ly_do"] for x in kq["hang_cho"]} == {"HINH_F"}
    assert len(kq["khac_as_is"]["A2-02_HANG_CHO_DEF"]) == 2 and kq["khac_as_is"]["A2-02_MA_DUNG_LAI"] == []


# R1-05 — `dem` và mọi lời lỗi/báo cáo ⛔ mang tên Source (= số TK) hay Payee rõ ────────────────────────
def _het_ten(obj, ten_cam):
    van = repr(obj)
    return [t for t in ten_cam if t in van]


def test_R1_05_bam_ten_xac_dinh_dang_h_10_hex_khong_lo_ten():
    h = a2.bam_ten("R | 1234567890_VND")
    assert h == a2.bam_ten("R | 1234567890_VND") and re.fullmatch(r"h:[0-9a-f]{10}", h) and "1234567890" not in h
    assert a2.bam_ten("A") != a2.bam_ten("B")


def test_R1_05_dem_khong_chua_ten_Source_va_Payee_ro_o_moi_khoa():
    rows = [g.plt("VD-1-202608-No1", "VD-1", pe_amt="0", pm_amt="100")]                 # Σ PE = 0 ⇒ LoiPhanBo có tên vendor
    r = _plt_ri(n_bank=1, plt_rows=rows)
    r["bank"] += [g.tien("FTN1", co=1, tk="R | SOTK123456_VND"), g.tien("FTN2", co=1, tk="R | SOTK123456_VND")]
    kq = chay(r, pe_cdt1={("VD-1", "202608"): {"CDT-A": Decimal("0")}})
    assert kq["dem"]["plt_rate"]["loi"] and kq["dem"]["so_source_thieu_le"] == 1       # mẫu số ≠ 0 (Đ3): Source thiếu + lỗi RATE CÓ
    assert _het_ten(kq["dem"], ["SOTK123456", "R | SOTK", "VD-1"]) == []
    assert kq["dem"]["source_thieu_le"] == [a2.bam_ten("R | SOTK123456_VND")]
    pe_thieu = chay(_plt_ri(n_bank=1, plt_rows=[g.plt("VD-1-202608-No1", "VD-1")]), pe_cdt1={("VD-ZZ", "202608"): {"C": Decimal("1")}})
    assert _het_ten(pe_thieu["dem"], ["VD-1", "VD-ZZ"]) == [] and pe_thieu["dem"]["plt_rate"]["loi"]   # nhánh "thiếu PE theo CDT1"


def test_R1_05_hang_cho_chi_tiet_va_noi_plt_dem_cung_khong_lo_ten():
    rows = [g.plt("VD-1-202608-No1", "VD-OTHER", pe_amt="0", pm_amt="100")]
    kq = chay(g.ri(bank=[g.tien("FTT0", co=100, tk="R | SOTK123456_VND")], p=rows), mm={"R | SOTK123456_VND": g.LE})
    k = kq["l1"][0]["khoa_ghep"]
    sau = a2.noi_plt(kq, rows, {k: ("VD-1", "202608")}, pe_cdt1={("VD-1", "202608"): {"CDT-A": Decimal("0")}})
    for ra in (sau["hang_cho"], sau["dem"]):
        assert _het_ten(ra, ["SOTK123456", "VD-1", "VD-OTHER"]) == [], ra
    assert sau["dem"]["plt_rate"]["loi"]
