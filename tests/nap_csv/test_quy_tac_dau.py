# -*- coding: utf-8 -*-
"""`fls/nap_csv/quy_tac_dau.py` — WO-415 · AX2 · AC-A2 (ISP v3.2.3 Step 36).

Mỗi quy tắc dấu SD-1…SD-5 một nhóm bài, TÊN BÀI mang TÊN QUY TẮC (`test_SDn_…`) để bài canh
(`test_AX2_6_…`) đếm: thêm một quy tắc vào `QUY_TAC_DAU` mà thiếu bài ⇒ ĐỎ.

Đ4 — nhãn của từng con số: `mong` ở đây là số TAY tính từ định nghĩa chữ trong AP §4.5.2.5 ④ (⛔ đọc lại từ bảng đại số
`QUY_TAC_DAU` — bảng ấy được so RIÊNG ở `test_AX2_8_…`, hai nguồn: chữ AP ↔ bảng đại số ↔ mã).
"""
from __future__ import annotations

import ast
import inspect
from decimal import Decimal as D
from pathlib import Path

import pytest

from fls.nap_csv import quy_tac_dau as qt
from fls.nap_csv.khuon_anh_xa import QUY_TAC_DAU

GOC = Path(__file__).resolve().parents[2]


def ap(ma, no=None, co=None, x=None):
    return qt.ap_quy_tac_dau(ma, no, co, x)


# ───────────────────────────── SD-1 · GIỮ ─────────────────────────────
def test_SD1_a_giu_tien_vao_ra_dung_ve_va_dau():
    assert ap("SD-1", D("1234567.89"), D("0")) == (D("1234567.89"), D("0"))
    assert ap("SD-1", D("100"), D("250.5")) == (D("100"), D("250.5"))
    assert ap("SD-1", D("-5"), D("7")) == (D("-5"), D("7"))                  # dấu gốc GIỮ NGUYÊN, ⛔ chuẩn hoá về dương


def test_SD1_b_o_rong_ra_rong_khong_phai_0():
    ps_no, ps_co = ap("SD-1", None, D("9"))
    assert ps_no is None and ps_co == D("9")
    assert ap("SD-1", None, None) == (None, None)


def test_SD1_c_tong_khop_dai_so_no_no_co_co():
    cap = [(D("10"), None), (None, D("4")), (D("2.5"), D("1.5"))]
    ra = [ap("SD-1", n, c) for n, c in cap]
    assert sum((r[0] for r in ra if r[0] is not None), D(0)) == D("12.5")           # Σ PS Nợ = Σ Nợ gốc
    assert sum((r[1] for r in ra if r[1] is not None), D(0)) == D("5.5")            # Σ PS Có = Σ Có gốc


# ───────────────────────────── SD-2 · HOÁN VẾ ─────────────────────────────
def test_SD2_a_hoan_ve_no_thanh_co_co_thanh_no():
    assert ap("SD-2", D("30"), D("70")) == (D("70"), D("30"))
    assert ap("SD-2", D("30"), None) == (None, D("30"))


def test_SD2_b_o_rong_ra_rong_khong_phai_0():
    assert ap("SD-2", None, None) == (None, None)
    assert ap("SD-2", None, D("8")) == (D("8"), None)


def test_SD2_c_tong_khop_dai_so_no_la_co_goc_co_la_no_goc():
    cap = [(D("10"), D("3")), (D("1"), None), (None, D("6"))]
    ra = [ap("SD-2", n, c) for n, c in cap]
    assert sum((r[0] for r in ra if r[0] is not None), D(0)) == D("9")             # Σ Có gốc
    assert sum((r[1] for r in ra if r[1] is not None), D(0)) == D("11")            # Σ Nợ gốc


# ───────────────────────────── SD-3 · HOÁN VẾ + ĐỔI DẤU VẾ CÓ ─────────────────────────────
def test_SD3_a_hoan_ve_va_doi_dau_ve_co_mau_do_credit_bang_am_cot_tho_no():
    # PS Nợ = +Có gốc · PS Có = −Nợ gốc (mẫu đo: Credit = −cột thô nợ, Debit = cột thô có)
    assert ap("SD-3", D("500"), D("200")) == (D("200"), D("-500"))
    assert ap("SD-3", D("-500"), D("0")) == (D("0"), D("500"))                      # Nợ gốc âm ⇒ PS Có dương


def test_SD3_b_o_rong_ra_rong_va_khong_ra_am_khong():
    assert ap("SD-3", None, None) == (None, None)
    ps_no, ps_co = ap("SD-3", D("0"), D("4"))
    assert ps_no == D("4") and ps_co == D("0") and str(ps_co) == "0"                # ⛔ `-0`


def test_SD3_c_tong_khop_dai_so_co_goc_va_am_no_goc():
    cap = [(D("10"), D("3")), (D("1"), D("2"))]
    ra = [ap("SD-3", n, c) for n, c in cap]
    assert sum((r[0] for r in ra), D(0)) == D("5")                                  # Σ Có gốc
    assert sum((r[1] for r in ra), D(0)) == D("-11")                                # −Σ Nợ gốc


# ───────────────────────────── SD-4 · ĐỔI DẤU VẾ CÓ, KHÔNG HOÁN ─────────────────────────────
def test_SD4_a_doi_dau_ve_co_khong_hoan_ve_credit_am_thanh_duong():
    assert ap("SD-4", D("100"), D("-40")) == (D("100"), D("40"))                    # Credit âm ⇒ PS Có dương
    assert ap("SD-4", D("100"), D("40")) == (D("100"), D("-40"))


def test_SD4_b_o_rong_ra_rong_khong_phai_0_va_khong_ra_am_khong():
    assert ap("SD-4", None, D("-3")) == (None, D("3"))
    assert ap("SD-4", D("1"), None) == (D("1"), None)
    ps_no, ps_co = ap("SD-4", D("1"), D("0"))
    assert ps_co == D("0") and str(ps_co) == "0"


def test_SD4_c_tong_khop_dai_so_no_no_va_am_co():
    cap = [(D("10"), D("-3")), (D("1"), D("-2")), (None, D("-1"))]
    ra = [ap("SD-4", n, c) for n, c in cap]
    assert sum((r[0] for r in ra if r[0] is not None), D(0)) == D("11")             # Σ Nợ gốc
    assert sum((r[1] for r in ra if r[1] is not None), D(0)) == D("6")              # −Σ Có gốc


# ───────────────────────────── SD-5 · MỘT CỘT CÓ DẤU ─────────────────────────────
def test_SD5_a_x_duong_vao_ps_no():
    assert ap("SD-5", x=D("1500000")) == (D("1500000"), None)


def test_SD5_b_x_am_vao_ps_co_bang_tri_tuyet_doi():
    assert ap("SD-5", x=D("-1500000.25")) == (None, D("1500000.25"))


def test_SD5_c_x_rong_ca_hai_rong_khong_phai_0():
    assert ap("SD-5", x=None) == (None, None)


def test_SD5_d_x_bang_0_do_R_ANHXA_08_khong_doan_ve():
    with pytest.raises(qt.LoiAnhXa) as e:
        ap("SD-5", x=D("0"))
    assert e.value.luat == "R-ANHXA-08"
    with pytest.raises(qt.LoiAnhXa) as e:
        ap("SD-5", x=D("0.00"))
    assert e.value.luat == "R-ANHXA-08"


def test_SD5_e_tong_khop_dai_so_x_duong_va_tri_tuyet_doi_x_am():
    xs = [D("10"), D("-3"), None, D("5.5"), D("-1")]
    ra = [ap("SD-5", x=x) for x in xs]
    assert sum((r[0] for r in ra if r[0] is not None), D(0)) == D("15.5")           # Σ x⁺
    assert sum((r[1] for r in ra if r[1] is not None), D(0)) == D("4")              # Σ |x⁻|


# ───────────────────────────── ngoài danh mục · kiểu · canh ─────────────────────────────
def test_AX2_7_quy_tac_ngoai_danh_muc_do_R_ANHXA_09():
    for ma in ("SD-6", "SD-0", "", "sd-1", None, "SD-1 "):
        with pytest.raises(qt.LoiAnhXa) as e:
            ap(ma, D("1"), D("1"))
        assert e.value.luat == "R-ANHXA-09", ma


def test_AX2_7b_kieu_dau_vao_phai_la_Decimal_hoac_rong_khong_nhan_float_hay_chuoi():
    for xau in (1.5, "12", 3):
        with pytest.raises(TypeError):
            ap("SD-1", xau, None)
        with pytest.raises(TypeError):
            ap("SD-5", x=xau)


def test_AX2_8_ma_va_bang_dai_so_QUY_TAC_DAU_la_hai_nguon_phai_khop_tren_luoi_gia_tri():
    """Hai nguồn: bảng đại số (A4 dùng) ↔ mã áp dấu. Lưới gồm âm · 0 · dương · rỗng."""
    luoi = [None, D("0"), D("7.5"), D("-7.5"), D("1000000")]
    for ma, ((nguon_no, hs_no), (nguon_co, hs_co)) in QUY_TAC_DAU.items():
        if ma == "SD-5":
            continue                                     # SD-5 một cột — kiểm ở test_AX2_8b
        for no in luoi:
            for co in luoi:
                goc = {"no": no, "co": co}
                mong_no = None if goc[nguon_no] is None else hs_no * goc[nguon_no]
                mong_co = None if goc[nguon_co] is None else hs_co * goc[nguon_co]
                ra_no, ra_co = ap(ma, no, co)
                assert (ra_no, ra_co) == (mong_no, mong_co), (ma, no, co)


def test_AX2_8b_SD5_ma_khop_bang_dai_so_x_duong_x_am():
    (n, hn), (c, hc) = QUY_TAC_DAU["SD-5"]
    assert (n, hn, c, hc) == ("x+", 1, "x-", -1)
    for x in (D("3"), D("-3"), None):
        ps_no, ps_co = ap("SD-5", x=x)
        assert ps_no == (x if x is not None and x > 0 else None)
        assert ps_co == (hc * x if x is not None and x < 0 else None)


def _quy_tac_thieu_bai(danh_muc, ten_bai):
    """Quy tắc nào trong `danh_muc` KHÔNG có bài nào tên bắt đầu bằng `test_SD<n>_`."""
    thieu = []
    for ma in danh_muc:
        so = ma.split("-")[1]
        if not any(t.startswith(f"test_SD{so}_") for t in ten_bai):
            thieu.append(ma)
    return thieu


def test_AX2_6_moi_quy_tac_trong_danh_muc_co_it_nhat_mot_bai_mang_ten_no():
    cay = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    ten_bai = [n.name for n in cay.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    assert len(QUY_TAC_DAU) == 5                         # mong: SD-1…SD-5 (đếm QUY TẮC trong bảng, ⛔ đếm bài)
    assert _quy_tac_thieu_bai(QUY_TAC_DAU, ten_bai) == []


def test_AX2_6b_bai_canh_CAN_duoc_them_quy_tac_khong_bai_thi_do():
    """Đ5: cổng mới phải CHỨNG MINH ĐỎ — thêm `SD-6` giả vào danh mục ⇒ phép canh báo thiếu."""
    cay = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    ten_bai = [n.name for n in cay.body if isinstance(n, ast.FunctionDef)]
    gia = dict(QUY_TAC_DAU)
    gia["SD-6"] = (("no", 1), ("co", 1))
    assert _quy_tac_thieu_bai(gia, ten_bai) == ["SD-6"]
    # …và mã áp dấu cũng ĐỎ với quy tắc ấy (R-ANHXA-09), tức hai cổng cùng cắn
    with pytest.raises(qt.LoiAnhXa):
        ap("SD-6", D("1"), D("1"))


def test_AX2_9_module_khong_dung_float_va_chi_import_decimal_va_future():
    nguon = Path(inspect.getsourcefile(qt)).read_text(encoding="utf-8")
    assert "float(" not in nguon                         # mong: 0 lần (⛔ tiền qua float)
    cay = ast.parse(nguon)
    goc = {a.name.split(".")[0] for n in ast.walk(cay) if isinstance(n, ast.Import) for a in n.names}
    goc |= {n.module.split(".")[0] for n in ast.walk(cay) if isinstance(n, ast.ImportFrom) and n.module}
    assert goc <= {"__future__", "decimal"}, goc         # thuần: ⛔ fls.db · ⛔ tools · ⛔ khuon_anh_xa (bảng đại số là NGUỒN KHÁC)
