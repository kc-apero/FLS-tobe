# -*- coding: utf-8 -*-
"""Bài của `kt2_plt.dung_ket_qua` + `ve_md` trên bản thô TỔNG HỢP *(⛔ dữ liệu thật — WO-443 §8.2)*.

Bản thô giả dựng đúng BỐ CỤC đã đo ở sổ thật *(GL cột A…AW · MID3 hàng ≥ 9 · tab Mapping · `[Import]…`)*, đủ nhỏ để biết trước đáp án.
Chuỗi/tên trong bài là chuỗi GIẢ ĐẶT RA ở đây.
"""
from __future__ import annotations

import json

import pytest

from tools.khai_thac_rule import kt2_plt as K

KEY = "khoa-gia-tong-hop-000"
S_2025_03 = 45717      # 2025-03-01 (số-ngày Google)
S_2025_11 = 45962      # 2025-11-01
HD = {"GI": "GI | Gross Inflow", "OMC": "OMC | Online Marketing Cost", "SC": "SC | Server Cost", "PS": "PS | Profit Share", "API": "API | API"}
MET = {"GI": "GI Ledger", "OMC": "OMC Ledger", "SC": "SC Ledger", "PS": "PS Ledger"}


def _hang(**c):
    r = [""] * 49
    for k, v in c.items():
        r[K._ix(k)] = v
    return r


def _gl(i, ngay, nhom, payee, dg, tk="TKA", no=0.0, co=0.0, itl=None, hd=None, svc=202503):
    return _hang(A=ngay, B=1000 + i, C=dg, D="USD", E=no or "", F=co or "", G=tk, R=itl if itl else "x", V=hd or HD[nhom], Z="Thanh toán (Regular)",
                 AD="SHQ2 | Headquarters2", AH=svc, AP=payee, AW=MET.get(nhom, ""))


def _tho():
    gl = []
    # GI: 6 dòng HỌC + 2 dòng GIỮ — Diễn giải có token seed `GOOGLE` + tên riêng `NGUYENVANA`; tk TKA; chiều Nợ; payee VD1
    for i in range(6):
        # dòng ITL#3 (i=2): ID Payee Final = VD2 ⇒ ⛔ bằng `H` = VD1 của MID3 (đo `payee_bang_vendor` 2/3) và VD2 ⛔ có trong IX.VEN của GI
        gl.append(_gl(i, S_2025_03 + i, "GI", "VD2" if i == 2 else "VD1", "Thu Google Ads NGUYENVANA", no=100.0 + i, itl=f"ITL#{i + 1}"))
    for i in range(2):
        gl.append(_gl(10 + i, S_2025_11 + i, "GI", "VD1", "Thu Google Ads NGUYENVANA", no=50.0, itl=f"ITL#{20 + i}", svc=202511))
    # OMC: 6 dòng HỌC chiều Có, token TIKTOK, payee VD2
    for i in range(6):
        gl.append(_gl(30 + i, S_2025_03 + i, "OMC", "VD2", "Phi TIKTOK campaign", tk="TKB", co=70.0 + i, itl=f"ITL#{40 + i}"))
    # dòng Final HD mặc định R3.5 ⇒ loại khỏi tập học nhóm
    gl.append(_gl(60, S_2025_03, "X", "VD1", "khac", hd="OGA | GAC - Other", itl="ITL#60"))
    # SC: payee VD0 (mặc định R3.5) ⇒ loại khỏi tập học vendor nhưng vẫn là dòng nhóm SC
    for i in range(6):
        gl.append(_gl(70 + i, S_2025_03 + i, "SC", "VD0", "Server AWS", tk="TKC", co=10.0, itl=f"ITL#{70 + i}"))
    # API: 2 dòng, Method khác
    for i in range(2):
        gl.append(_gl(90 + i, S_2025_03 + i, "API", "VD9", "api call", tk="TKD", co=5.0, itl=f"ITL#{90 + i}"))
    # MID3
    def mid3(tab, ven, hd, ids, tong=True):
        V = [[] for _ in range(8)]
        for j, itl in enumerate(ids):
            no = 1 + j if tab == "OMC" else 1                 # OMC: khoá B khác nhau từng dòng; tab khác: cùng khoá
            V.append([f"S{j}", f"{ven}-202503-No{no}", "TK", hd, "SHQ2 | Headquarters2", 202503, 202503, ven, "", "", "LE", no, itl, "USD", 5.0, 5.0, S_2025_03, S_2025_03 + j])
        if tong:
            V.append(["TOTAL 202503", "", "", "", "", "", "", "", "", "", "", "", "", "", 1, 1])
        return {"V": V, "F": [[] for _ in range(14)], "F_full": [[], ["=A1+1"]] + [[] for _ in range(6)] + [["x", "=1+1", "=IMPORTRANGE(a,b)"] + [""] * 40] + [["", "=5"]]}
    tho = {
        "doc_luc": "2026-12-02 00:00 UTC", "pl_meta": [], "gl": gl, "index": [["", "", f"CFA2 | MID 3 | {t} Platform Data Ledger", "", f"{t} ledger"] for t in K.TAB],
        "gl_hdr": {"r2": [["HR", "GI", "OMC", "PS", "API", "SC"]], "r7_8": [["HR", "GI", "OMC", "PS", "API", "SC"], []],
                   "f10": [[""] * 80], "hdr78": []},
        "mid3": {"GI": mid3("GI", "VD1", HD["GI"], ["ITL#1", "ITL#2", "ITL#3", "ITL#99", "Ko tìm thấy"]),
                 "OMC": mid3("OMC", "VD2", HD["OMC"], ["ITL#40", "ITL#41"]),
                 "SC": mid3("SC", "VD0", HD["SC"], ["ITL#70"]),
                 "PS": mid3("PS", "VD3", HD["PS"], [])},
        "books": {}, "goc_sc": {"meta": []}, "goc_ps": {"meta": []}, "src_tab": {"SC": "MID | Source (<tên người>)", "PS": "MID | Source (AperoGroup_Payment )"},
    }
    for t in K.TAB:
        tho["books"][t] = {"meta": [("Source (Looker)", 10, 5)], "src_hdr": [["date", "network"]], "src_f2": [["", ""]], "src_net": [["Admob", "acc"]] * 2,
                           "map_hdr": [["Network", "Vendor"]], "imp_filter": [["Filter", HD[t]]], "imp_f10": [[""] * 9], "imp_col_a": [[45000]] * 3,
                           "imp_ci": [["VD1-202503"]] * 2, "cfa1_f10": [["=x"]]}
        if t in ("SC", "PS"):
            tho["books"][t]["mid_src"] = {"ab": [["File", "x"], ["Zone", "!A1:B"], ["Sheet", "t1"]], "c2": [["=IMPORTRANGE(a)"]]}
    return tho


def _ix():
    return {"ven": {"GI": {"VD1"}, "OMC": {"VD2"}, "SC": {"VD0"}, "PS": {"VD3"}}, "net": {("GI", "VD1"): {"Admob"}}, "acc": {}, "neta": {"GI": {"Admob"}}, "so_dong": 4}


@pytest.fixture(scope="module")
def ket_qua():
    bam = K.tao_bam(KEY)
    kq = K.dung_ket_qua(_tho(), bam, frozenset({"GI | Gross Inflow", "OMC | Online Marketing Cost", "SC | Server Cost", "PS | Profit Share",
                                                 "API | API", "SHQ2 | Headquarters2"}), _ix())
    return kq, bam


def test_nen_dem_dong_chi_tiet_total_va_itl(ket_qua):
    kq, _ = ket_qua
    assert (kq["nen"]["GI"]["chi_tiet"], kq["nen"]["GI"]["total"], kq["nen"]["GI"]["co_itl"]) == (5, 1, 4)        # 5 dòng, 1 TOTAL, 4 ID dạng ITL#
    assert kq["nen"]["GI"]["itl_loai"] == {"itl": 4, "khong_tim_thay": 1}
    assert kq["nen"]["PS"]["chi_tiet"] == 0 and kq["nen"]["PS"]["co_itl"] == 0
    assert kq["nen"]["GI"]["hd"] == ["GI | Gross Inflow"] and kq["nen"]["GI"]["hd_so_gia_tri"] == 1
    assert kq["nen"]["GI"]["khoa_B_dung"] == 5 and kq["nen"]["GI"]["khoa_B_du"] == 5                           # B = `H-F-No<L>`
    ct = kq["mid3_cong_thuc"]["GI"]                       # hàng 2 (<9) ⛔ tính; hàng 9: `=1+1` ở B (trong A:AD) + IMPORTRANGE ở C; hàng 10: `=5` ở B
    assert (ct["o_cong_thuc_A_AD_hang_ge9"], ct["o_cong_thuc_ngoai_AD_hang_ge9"], ct["o_importrange"]) == (3, 0, 1)


def test_r215_noi_duoc_va_id_khong_co_o_gl(ket_qua):
    kq, _ = ket_qua
    t = kq["r215_tab"]["GI"]
    assert (t["dong"], t["co_itl"], t["noi_duoc"]) == (5, 4, 3)                 # ITL#99 ⛔ có ở GL
    assert kq["gl_nhom_trong_mid3"]["GI"] == {"dong_gl_nhom": 8, "co_dong_mid3": 3, "thieu_o_mid3": 5}   # 8 dòng GL Final HD = GI; MID3 có 3 (ITL#1…3)


def test_nhom_gl_final_hd_va_method(ket_qua):
    kq, _ = ket_qua
    g = kq["gl"]
    assert g["final_hd"] == {"GI": 8, "OMC": 6, "SC": 6, "PS": 0, "API": 2}
    assert g["final_hd_mac_dinh"] == 1                                         # `OGA | GAC - Other`
    assert g["method"]["GI Ledger"] == 8 and g["method"]["API Ledger"] == 0
    assert g["final_hd_x_method"]["API"] == {"khac": 2}                        # API: có Final HD, ⛔ `API Ledger`


def test_loai_mac_dinh_khoi_tap_hoc_nhom_va_vendor(ket_qua):
    kq, _ = ket_qua
    t = kq["r37"]["tab"]
    assert t["bo_loai"] == {"MAC_DINH": 1}
    assert t["dem_theo_tap"]["HOC"] == 6 + 6 + 6 + 2 and t["dem_theo_tap"]["GIU"] == 2        # GI 6 + OMC 6 + SC 6 + API 2 (HỌC); GI 2 (GIỮ)
    v = kq["r37"]["vendor"]
    assert v["bo_loai"] == {"MAC_DINH_VD0": 6}                                  # R3.5: payee `VD0` ⇒ loại (6 dòng SC)
    assert v["dem_theo_tap"]["HOC"] == 6 + 6                                    # chỉ GI(VD1) + OMC(VD2)
    assert v["so_vendor"] == 2


def test_rule_nhom_ra_dung_dap_an_biet_truoc(ket_qua):
    kq, _ = ket_qua
    th = kq["r37"]["tab"]["theo_nhan"]
    assert th["GI"]["rule"] >= 1 and th["GI"]["du_dieu_kien"] >= 1             # GI: GIỮ có 2 dòng cùng mẫu ⇒ đủ điều kiện
    assert th["OMC"]["du_dieu_kien"] == 0 and th["OMC"]["chua_kiem_duoc"] >= 1  # OMC: GIỮ 0 dòng ⇒ CHƯA KIỂM ĐƯỢC (Đ3)
    assert th["API"]["rule"] == 0 and th["API"]["dong_hoc"] == 2                # 2 < ngưỡng 5 ⇒ không rule


def test_khoa_noi_va_cap_tien_ngay(ket_qua):
    kq, _ = ket_qua
    c = kq["khoa_noi"]["GI"]
    assert c["noi"] == 3 and c["payee_bang_vendor"] == 2 and c["hd_bang_D"] == 3 and c["method_dung_tab"] == 3
    p = kq["cap_tien_ngay"]["GI"]
    assert p["cung_tien_te"] == 3 and p["khac_tien_te"] == 0
    assert p["tien_lech"] == 3                                                  # PM Amount giả = 5, tiền ngân hàng = 100+…


def test_r49_vendor_ngoai_ix_ven_ca_hai_phia(ket_qua):
    kq, _ = ket_qua
    assert kq["r49_vendor"]["GI"] == {"phan_biet": 1, "ngoai": []}
    assert kq["r49_gl"]["GI"]["ngoai"] == ["VD2"] and kq["r49_gl"]["GI"]["dong_gl_ngoai"] == 1       # payee VD2 ngoài IX.VEN[GI]
    assert kq["r49_gl"]["OMC"]["ngoai"] == []
    assert kq["r49_gl"]["SC"]["phan_biet"] == 0                                # `VD0` mặc định bị loại trước khi so


def test_bao_cao_md_khong_lo_ten_rieng_va_qua_cong_soat(ket_qua):
    kq, bam = ket_qua
    rules = kq.pop("_rules")
    md = K.an_yyyymm(K.ve_md(kq, rules, bam("FLS-KIEM-BAM"), "2026-12-02 00:00 UTC"))
    js = K._json_text(kq, rules, bam("FLS-KIEM-BAM"))
    hat = K.hat_day_du(_ix())
    assert K.soat_rieng_tu(md, hat=hat) == [] and K.soat_rieng_tu(js, hat=hat) == [] and K.soat_rules(rules, hat) == []
    for tho_ten in ("NGUYENVANA", "nguyenvana", "TKA", "TKB"):                  # tên riêng + số TK GIẢ ⇒ ⛔ có trong báo cáo/json
        assert tho_ten not in md and tho_ten not in js
    assert "TKA" not in md and "TKA" not in js                                  # số TK GIẢ ⇒ chỉ có thể xuất hiện ở dạng băm
    d = json.loads(js)
    assert d["bam_kiem"] == bam("FLS-KIEM-BAM") and set(d["so_rule"]) == {"DU_DIEU_KIEN", "CHUA_KIEM_DUOC", "TRUOT"}
    assert all({"ma", "dich", "nhan", "dieu_kien", "ho_tro_hoc", "khop_hoc", "ho_tro_giu", "khop_giu", "ho_tro_them", "khop_them", "ket"} <= set(r) for r in d["rules"])


def test_bao_cao_noi_api_co_khai_nhung_khong_co_ledger(ket_qua):
    kq, bam = ket_qua
    md = K.ve_md(kq, [], bam("x"), "t")
    assert "**2** dòng GL" in md and "`Method` = `API Ledger` ở **0** dòng" in md


def test_khoa_lap_va_dien_giai_lap_dem_dung(ket_qua):
    kq, _ = ket_qua
    gi = kq["khoa_trung_mid3"]["GI"]                      # 5 dòng MID3 GI cùng khoá B `VD1-202503-No1` ⇒ 1 khoá lặp, 5 dòng, 4 dòng có ITL#
    assert gi == {"khoa_phan_biet": 1, "khoa_lap_gt1_dong": 1, "dong_trong_khoa_lap": 5, "dong_co_itl_trong_khoa_lap": 4}
    assert kq["khoa_trung_mid3"]["OMC"] == {"khoa_phan_biet": 2, "khoa_lap_gt1_dong": 0, "dong_trong_khoa_lap": 0, "dong_co_itl_trong_khoa_lap": 0} and kq["khoa_trung_mid3"]["PS"] == {"khoa_phan_biet": 0, "khoa_lap_gt1_dong": 0, "dong_trong_khoa_lap": 0, "dong_co_itl_trong_khoa_lap": 0}
    d = kq["dien_giai_gl_trung"]                          # 8 dòng GI cùng Diễn giải + 6 OMC cùng + 6 SC cùng + 2 API khác nhau ⇒ nhóm trùng ≥ 3
    assert (d["nhom_trung"], d["dong_trong_nhom_trung"]) == (4, 22)      # 8 GI + 6 OMC + 6 SC + 2 API; dòng `khac` (1 dòng) ⇒ ⛔ nhóm trùng
    assert d["mid3_dong_noi_vao_nhom_trung"]["GI"] == 3
