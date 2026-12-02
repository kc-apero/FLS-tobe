# -*- coding: utf-8 -*-
"""`WO-449` 4A3 · A3-07 · A3-10 — `fls.agent.a3_do_lai`: đo lại rule `DA_DUYET` sau khi người duyệt xong một tháng; sai ≥ 1 ô ⇒ HẠ; loại dòng AUDIT = FALSE.

⭐ DỮ LIỆU BỊA (token `ZETA`, TK `ZZ99`, nhãn `NHAN-…`). Mỗi bài nói rõ mẫu số (Đ3): đo ra `0` hoặc `100%` mà tập rỗng ⇒ kết quả KHÔNG ĐO ĐƯỢC, ⛔ "đạt".
⭐ A3-10: ảnh repo ⛔ có cột AUDIT theo dòng (đo cả `tests/fixture` lẫn `fls/`+`tools/`, hỏi orchestrator 02/12) ⇒ hàm nhận TẬP `khoa_ghep` do nguồn ngoài cấp.
"""
from __future__ import annotations

import hashlib
import json

import pytest

from fls.agent import a3_do_lai as D
from fls.agent import a3_luat as A

KHOA = hashlib.sha256(b"FLS-KT-v1|" + b"khoa-bia-0001").digest()


def dong(kg, dg="THANH TOAN GOOGLE ADS", cur="VND", no="0", co="5000000", ngay="2025-11-05"):
    return {"khoa_ghep": kg, "Ngày chứng từ": ngay, "Số chứng từ": "FTBIA" + kg, "Diễn giải": dg, "Đơn vị tiền tệ": cur,
            "PS Nợ": no, "PS Có": co, "Tài khoản": "R | ZZ99_Bank Bia", "Mã TK": "ZZ99"}


def luat(ma, khoi, dk, nhan, tt="DA_DUYET", nguon="KT1", pb=1):
    return {"ma": ma, "phien_ban": pb, "khoi": khoi, "dieu_kien": [{"dac_trung": a, "gia_tri": b} for a, b in dk], "nhan": nhan,
            "ho_tro_hoc": 12, "khop_hoc": 12, "ho_tro_giu": 3, "khop_giu": 3, "ho_tro_them": 0, "khop_them": 0,
            "ket": "DU_DIEU_KIEN", "trang_thai": tt, "nguon": nguon, "nguoi_duyet": "ke.toan" if tt == "DA_DUYET" else None, "luc": None}


def ca(kg, khoi="hd", dung=None, sai=(), **kw):
    return {"khoa_ghep": kg, "dong": dong(kg, **kw), "khoi": khoi, "dung": dung, "sai": list(sai)}


R_GOOGLE = luat("T-g", "hd", [("token", "GOOGLE")], "HD-A | Bia")


def do(cas, luats, **kw):
    return D.do_lai_luat(cas, luats, KHOA, ky="202511", **kw)


# ═════════════════════════════ A3-07 ═════════════════════════════
def test_rule_dung_het_thi_khong_ha_va_dem_ho_tro_khop():
    kq = do([ca("k1", dung="HD-A | Bia"), ca("k2", dung="HD-A | Bia"), ca("k3", dung="HD-A | Bia")], [R_GOOGLE])
    r = kq["theo_luat"][0]
    assert (r["ma"], r["ho_tro"], r["khop"], r["sai"], r["ket"]) == ("T-g", 3, 3, 0, "DUNG")
    assert kq["ha"] == [] and kq["dem"]["luat_da_duyet"] == 1 and kq["dem"]["luat_do_duoc"] == 1 and kq["ket"] == "DAT"


def test_sai_mot_o_la_ha_va_ly_do_nen_so_o_sai_ky_do_khong_chua_gia_tri():
    kq = do([ca("k1", dung="HD-A | Bia"), ca("k2", dung="HD-KHAC-BIA | Bia"), ca("k3", dung="HD-A | Bia")], [R_GOOGLE])
    r = kq["theo_luat"][0]
    assert (r["ho_tro"], r["khop"], r["sai"], r["ket"]) == (3, 2, 1, "HA")
    assert [h["ma"] for h in kq["ha"]] == ["T-g"]
    ly = kq["ha"][0]["ly_do"]
    assert "202511" in ly and "1/3" in ly and "HD-KHAC-BIA" not in ly and "HD-A" not in ly and "ZZ99" not in ly
    assert kq["ket"] == "CO_HA" and kq["dem"]["luat_ha"] == 1


def test_chi_do_rule_DA_DUYET_rule_DE_XUAT_TU_CHOI_bo_qua():
    kq = do([ca("k1", dung="HD-SAI | Bia")], [luat("T-1", "hd", [("token", "GOOGLE")], "HD-A | Bia", tt="DE_XUAT"),
                                              luat("T-2", "hd", [("token", "GOOGLE")], "HD-A | Bia", tt="TU_CHOI")])
    assert kq["theo_luat"] == [] and kq["ha"] == [] and kq["dem"]["luat_da_duyet"] == 0
    assert kq["ket"] == "KHONG_DO_DUOC"                                                        # mẫu số 0 rule ⇒ ⛔ "đạt"


def test_rule_ap_dung_dung_khoi_cua_no_khong_sang_khoi_khac():
    kq = do([ca("k1", khoi="cdt1", dung="C-SAI | Bia")], [R_GOOGLE])                           # rule khối hd, ca khối cdt1
    assert kq["theo_luat"][0]["ho_tro"] == 0 and kq["theo_luat"][0]["ket"] == "CHUA_DO_DUOC" and kq["ha"] == []


def test_rule_chua_do_duoc_ho_tro_0_khong_bi_ha_va_ket_khong_do_duoc():
    kq = do([ca("k1", dung="HD-A | Bia", dg="KHONG LIEN QUAN")], [R_GOOGLE])                    # rule ⛔ khớp dòng nào
    r = kq["theo_luat"][0]
    assert (r["ho_tro"], r["ket"]) == (0, "CHUA_DO_DUOC") and kq["ha"] == []
    assert kq["ket"] == "KHONG_DO_DUOC" and kq["dem"]["luat_chua_do_duoc"] == 1 and kq["dem"]["luat_do_duoc"] == 0


def test_ca_bi_bo_BO_chi_tinh_sai_khi_nhan_rule_trung_nhan_bi_bo():
    # BO (người ⛔ cho nhãn đúng) nhưng biết nhãn đề xuất SAI: rule dự đoán đúng nhãn đó ⇒ sai; dự đoán nhãn khác ⇒ ⛔ đo được
    cas = [ca("k1", dung=None, sai=["HD-A | Bia"]), ca("k2", dung=None, sai=["HD-KHAC | Bia"])]
    r = do(cas, [R_GOOGLE])["theo_luat"][0]
    assert (r["ho_tro"], r["khop"], r["sai"], r["ket"]) == (1, 0, 1, "HA")
    assert r["khong_do_duoc"] == 1                                                              # ca k2: ⛔ biết đúng sai


def test_nhan_bam_giai_duoc_tu_cac_nhan_dung_cua_chinh_ky():
    r = luat("T-h", "invoice", [("token", "GOOGLE")], A.bam("Nhãn Hoá Đơn Bịa", KHOA))
    kq = do([ca("k1", khoi="invoice", dung="Nhãn Hoá Đơn Bịa"), ca("k2", khoi="invoice", dung="Nhãn Hoá Đơn Bịa")], [r])
    assert kq["theo_luat"][0]["ho_tro"] == 2 and kq["theo_luat"][0]["khop"] == 2


def test_nhan_bam_giai_duoc_ca_tu_nhan_bi_BO_de_biet_rule_sai():
    r = luat("T-h", "invoice", [("token", "GOOGLE")], A.bam("Nhãn Bị Bỏ", KHOA))
    kq = do([ca("k1", khoi="invoice", dung=None, sai=["Nhãn Bị Bỏ"])], [r])
    x = kq["theo_luat"][0]
    assert (x["ho_tro"], x["sai"], x["ket"]) == (1, 1, "HA") and x["nhan_khong_giai_duoc"] == 0


def test_nhan_bam_khong_giai_duoc_thi_khong_do_va_dem():
    r = luat("T-h", "invoice", [("token", "GOOGLE")], A.bam("Nhãn Ngoài Kỳ", KHOA))
    kq = do([ca("k1", khoi="invoice", dung="Nhãn Khác")], [r])
    x = kq["theo_luat"][0]
    assert x["ho_tro"] == 0 and x["nhan_khong_giai_duoc"] == 1 and kq["ha"] == []              # ⛔ hạ vì ⛔ đọc được nhãn


def test_svc_rule_K_cong_tru_n_do_bang_YYYYMM():
    r = luat("T-s", "svc_start", [("token", "GOOGLE")], "K-1")
    kq = do([ca("k1", khoi="svc_start", dung="202510", ngay="2025-11-05"), ca("k2", khoi="svc_start", dung="202511", ngay="2025-11-20")], [r])
    x = kq["theo_luat"][0]
    assert (x["ho_tro"], x["khop"], x["sai"]) == (2, 1, 1)                                     # K-1 của tháng 11 = 202510


def test_rule_KT3_bigram_dut_chuoi_dung_nguon():
    r = luat("T-3", "hd", [("tu", "UNITY ADS")], "HD-A | Bia", nguon="KT3")
    kq = do([ca("k1", dung="HD-A | Bia", dg="UNITY 12 ADS"), ca("k2", dung="HD-A | Bia", dg="UNITY ADS")], [r])
    assert kq["theo_luat"][0]["ho_tro"] == 1                                                    # chỉ k2 khớp theo quy ước KT3


def test_nhieu_rule_moi_rule_mot_dong_ket_qua_xep_theo_ma():
    r2 = luat("T-b", "hd", [("chieu", "CO")], "HD-B | Bia")
    kq = do([ca("k1", dung="HD-A | Bia")], [r2, R_GOOGLE])
    assert [x["ma"] for x in kq["theo_luat"]] == ["T-b", "T-g"] and [h["ma"] for h in kq["ha"]] == ["T-b"]


def test_dem_phan_hoach_o_dau_vao_ca_vao_bang_loai_cong_do():
    kq = do([ca("k1", dung="HD-A | Bia"), ca("k2", dung="HD-A | Bia"), ca("k3", dung="HD-A | Bia")], [R_GOOGLE], audit_false={"k2"})
    d = kq["dem"]
    assert d["ca_vao"] == 3 and d["loai_audit_false"] == 1 and d["ca_do"] == 2 and d["ca_vao"] == d["loai_audit_false"] + d["ca_do"]
    assert kq["theo_luat"][0]["ho_tro"] == 2


def test_do_lai_khong_sua_dau_vao():
    cas, ls = [ca("k1", dung="HD-A | Bia")], [R_GOOGLE]
    truoc = json.dumps([cas, ls], sort_keys=True, ensure_ascii=False)
    do(cas, ls)
    assert json.dumps([cas, ls], sort_keys=True, ensure_ascii=False) == truoc


@pytest.mark.parametrize("loi,khop", [({"khoa_ghep": ""}, "khoa_ghep"), ({"khoi": "khoi_la"}, "khoi"), ({"dung": 5}, "dung")])
def test_ca_hong_la_loi_co_ten(loi, khop):
    c = ca("k1", dung="HD-A | Bia")
    c.update(loi)
    with pytest.raises(D.LoiCa, match=khop):
        do([c], [R_GOOGLE])


def test_khoa_ghep_trung_trong_cung_khoi_la_loi():
    with pytest.raises(D.LoiCa, match="trùng"):
        do([ca("k1", dung="HD-A | Bia"), ca("k1", dung="HD-A | Bia")], [R_GOOGLE])


def test_khoa_bam_rong_la_loi():
    with pytest.raises(A.LoiKhoaBam):
        D.do_lai_luat([ca("k1", dung="HD-A | Bia")], [R_GOOGLE], b"", ky="202511")


def test_ky_hong_la_loi():
    with pytest.raises(D.LoiCa, match="ky"):
        D.do_lai_luat([], [], KHOA, ky="2025-11")


# ═════════════════════════════ A3-10 ═════════════════════════════
@pytest.mark.parametrize("v,bi_loai", [(False, True), ("FALSE", True), ("false", True), (" False ", True), (True, False), ("TRUE", False), ("true", False)])
def test_dong_audit_false_nhan_dang_gia_tri(v, bi_loai):
    loai, dem = D.dong_audit_false({"k1": v})
    assert (loai == {"k1"}) is bi_loai
    assert dem["false"] + dem["true"] == 1


def test_dong_audit_false_o_rong_va_o_la_giu_lai_va_dem_rieng_khong_im_lang():
    loai, dem = D.dong_audit_false({"k1": None, "k2": "", "k3": "#N/A", "k4": 7, "k5": "FALSE", "k6": "TRUE"})
    assert loai == {"k5"} and dem == {"false": 1, "true": 1, "rong": 2, "la": 2}
    assert sum(dem.values()) == 6                                                               # phân hoạch đủ


def test_dong_audit_false_nhieu_phep_kiem_mot_phep_FALSE_la_loai():
    loai, dem = D.dong_audit_false({"k1": {"id": "TRUE", "hd": "FALSE"}, "k2": {"id": "TRUE", "hd": "TRUE"}, "k3": {"id": "", "hd": ""}})
    assert loai == {"k1"} and dem["false"] == 1 and dem["true"] == 1 and dem["rong"] == 1


def test_dong_audit_false_tap_rong_la_ket_qua_khong_phai_nen_dem_0():
    loai, dem = D.dong_audit_false({})
    assert loai == set() and dem == {"false": 0, "true": 0, "rong": 0, "la": 0}


def test_audit_false_loai_khoi_do_lai_va_khoa_khong_co_trong_ca_van_dem_dung():
    kq = do([ca("k1", dung="HD-SAI | Bia"), ca("k2", dung="HD-A | Bia")], [R_GOOGLE], audit_false={"k1", "khoa-khong-co"})
    # k1 (dòng làm rule sai) bị loại vì AUDIT FALSE ⇒ rule KHÔNG bị hạ
    assert kq["ha"] == [] and kq["theo_luat"][0]["ho_tro"] == 1 and kq["dem"]["loai_audit_false"] == 1
    assert kq["dem"]["audit_khoa_khong_co_trong_ca"] == 1                                       # khoá lạ ⇒ đếm, ⛔ im lặng


def test_khong_co_tap_audit_thi_bao_chua_loai_dong_audit_trong_dem():
    kq = do([ca("k1", dung="HD-A | Bia")], [R_GOOGLE])
    assert kq["dem"]["audit_da_nap"] is False and kq["dem"]["loai_audit_false"] == 0            # ⛔ coi "0 dòng bị loại" là "đã soát AUDIT"
    kq2 = do([ca("k1", dung="HD-A | Bia")], [R_GOOGLE], audit_false=set())
    assert kq2["dem"]["audit_da_nap"] is True
