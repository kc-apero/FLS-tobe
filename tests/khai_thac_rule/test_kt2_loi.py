# -*- coding: utf-8 -*-
"""Bài của `tools/khai_thac_rule/kt2_plt.py` — phần LÕI THUẦN, trên dữ liệu TỔNG HỢP *(⛔ dữ liệu thật — WO-443 §8.2)*.

Mỗi bài ghim MỘT cổng; cổng nào cũng đã được chứng minh ĐỎ bằng đột biến *(xem BG-445 §"đột biến")*.
Chuỗi trong bài là chuỗi GIẢ ĐẶT RA ở đây — ⛔ trích từ sổ thật.
"""
from __future__ import annotations

import hashlib
import hmac
import unicodedata

import pytest

from tools.khai_thac_rule import kt2_plt as K

KEY_ID_GIA = "khoa-gia-tong-hop-000"        # ⛔ private_key_id thật


def _bam_tay(key_id: str, x: object) -> str:
    """Cài LẠI công thức WO-443 §2 độc lập với mã — bài so hai bản."""
    khoa = hashlib.sha256(b"FLS-KT-v1|" + key_id.encode()).digest()
    c = unicodedata.normalize("NFC", str(x)).strip().upper()
    return "h:" + hmac.new(khoa, c.encode("utf-8"), hashlib.sha256).hexdigest()[:10]


# ───────────────────────── §2 · băm — cổng chéo ba phiên ─────────────────────────
def test_bam_trung_cong_thuc_wo_443_s2():
    bam = K.tao_bam(KEY_ID_GIA)
    for x in ("FLS-KIEM-BAM", "abc", "  Chữ Có Dấu ", 12345, "ǅ"):
        assert bam(x) == _bam_tay(KEY_ID_GIA, x)


def test_bam_chuan_hoa_nfc_strip_upper():
    bam = K.tao_bam(KEY_ID_GIA)
    nfd = unicodedata.normalize("NFD", "Việt Nam")
    nfc = unicodedata.normalize("NFC", "Việt Nam")
    assert nfd != nfc and bam(nfd) == bam(nfc)          # NFC
    assert bam("  abc ") == bam("ABC")                  # strip + upper
    assert bam("abc") != bam("abd")


def test_bam_dinh_dang_h_10_hex_va_khoa_khac_ra_khac():
    b1, b2 = K.tao_bam(KEY_ID_GIA), K.tao_bam(KEY_ID_GIA + "x")
    v = b1("FLS-KIEM-BAM")
    assert v.startswith("h:") and len(v) == 2 + 10 and all(c in "0123456789abcdef" for c in v[2:])
    assert v != b2("FLS-KIEM-BAM")


# ───────────────────────── §3 · tách token ─────────────────────────
def test_tach_token_bo_dau_hoa_bo_so_giu_dai_ge_2():
    t = K.tach_token("Thu phí DỊCH VỤ tháng 10/2025 đ a1 ab-cd")
    # 'a1' có chữ số ⇒ bỏ · 'đ' dài 1 ⇒ bỏ · '10', '2025' số ⇒ bỏ · Đ→D, bỏ dấu, HOA
    assert t == ["THU", "PHI", "DICH", "VU", "THANG", "AB", "CD"]


def test_tach_token_d_gach_thanh_d():
    assert K.tach_token("Đồng Đô") == ["DONG", "DO"]


def test_bigram_la_cap_lien_ke_sau_khi_loc():
    assert K.tach_bigram(["A1", "THU", "PHI", "XY"][1:]) == ["THU PHI", "PHI XY"]
    assert K.tach_bigram(["MOT"]) == []


def test_tap_token_goi_gom_unigram_va_bigram():
    tk = K.tap_token("Thu phí dịch vụ")
    assert tk == {"THU", "PHI", "DICH", "VU", "THU PHI", "PHI DICH", "DICH VU"}


def test_hien_token_hat_giong_in_ro_con_lai_bam():
    bam = K.tao_bam(KEY_ID_GIA)
    assert K.hien_token("PHI", bam) == "PHI"                     # hạt giống
    assert K.hien_token("THU PHI", bam) == "THU PHI"             # bigram: CẢ HAI thành phần là hạt
    assert K.hien_token("KHONGLAHAT", bam) == bam("KHONGLAHAT")
    assert K.hien_token("PHI KHONGLAHAT", bam).startswith("h:")  # một thành phần lạ ⇒ băm cả cụm
    assert K.hien_token("ABCDEFGHIJ", bam).startswith("h:")


def test_hat_giong_khong_chua_ten_rieng_tuy_y():
    # hạt giống do WO §3 liệt kê: có thuật ngữ chung + nền tảng lớn; ⛔ tên người
    for t in ("THU", "PHI", "BHXH", "GOOGLE", "TIKTOK", "NGOAI TE", "DICH VU", "TAM UNG"):
        assert K.la_hat(t)
    assert len(K.HAT_GIONG) == 32 + 21 + 3          # 32 hạt đơn nghiệp vụ + 21 tên nền tảng (WO §3) + 3 cụm


def test_cum_hat_giong_khong_tach_tu_dung_mot_minh_van_bam():
    bam = K.tao_bam(KEY_ID_GIA)
    for dung_mot_minh in ("TAM", "UNG", "NGOAI", "TE", "DICH", "VU"):
        assert not K.la_hat(dung_mot_minh) and K.hien_token(dung_mot_minh, bam) == bam(dung_mot_minh)
    assert K.hien_token("TAM UNG", bam) == "TAM UNG" and K.hien_token("NGOAI TE", bam) == "NGOAI TE" and K.hien_token("DICH VU", bam) == "DICH VU"
    assert K.hien_token("PHI TAM", bam).startswith("h:")                       # `TAM` ⛔ hạt đơn ⇒ cả cụm băm


# ───────────────────────── QC-3 · tách tháng ─────────────────────────
@pytest.mark.parametrize("serial,thang", [
    (45566, "2024-10"),      # 2024-10-01
    (45657, "2024-12"),      # 2024-12-31
    (45658, "2025-01"),      # 2025-01-01
    (45930, "2025-09"),      # 2025-09-30
    (45931, "2025-10"),      # 2025-10-01
    (46022, "2025-12"),      # 2025-12-31
    (46023, "2026-01"),      # 2026-01-01
])
def test_thang_cua_serial_google(serial, thang):
    assert K.thang_cua(serial) == thang


def test_thang_cua_chuoi_yyyymm_va_loi():
    assert K.thang_cua("202509") == "2025-09"
    assert K.thang_cua(202510) == "2025-10"
    assert K.thang_cua("") is None and K.thang_cua("#N/A") is None and K.thang_cua(None) is None
    assert K.thang_cua(True) is None            # bool ⛔ là số


@pytest.mark.parametrize("thang,tap", [
    ("2024-09", None), ("2024-10", "HOC"), ("2025-09", "HOC"),
    ("2025-10", "GIU"), ("2025-12", "GIU"), ("2026-01", "THEM"), ("2027-03", "THEM"), (None, None),
])
def test_tap_cua_theo_qc3(thang, tap):
    assert K.tap_cua(thang) == tap


# ───────────────────────── QC-1 · tiêu chí ─────────────────────────
def test_ket_luan_du_dieu_kien():
    assert K.ket_luan(ho_tro_hoc=5, khop_hoc=5, ho_tro_giu=3, khop_giu=3) == "DU_DIEU_KIEN"


def test_ket_luan_ho_tro_giu_0_la_chua_kiem_duoc_khong_phai_dat():     # Đ3
    assert K.ket_luan(ho_tro_hoc=40, khop_hoc=40, ho_tro_giu=0, khop_giu=0) == "CHUA_KIEM_DUOC"


def test_ket_luan_giu_khop_chua_het_la_truot():
    assert K.ket_luan(ho_tro_hoc=40, khop_hoc=40, ho_tro_giu=4, khop_giu=3) == "TRUOT"


def test_ket_luan_hoc_khong_thuan_hoac_duoi_nguong_la_truot():
    assert K.ket_luan(ho_tro_hoc=40, khop_hoc=39, ho_tro_giu=4, khop_giu=4) == "TRUOT"
    assert K.ket_luan(ho_tro_hoc=4, khop_hoc=4, ho_tro_giu=4, khop_giu=4) == "TRUOT"      # < 5
    assert K.ket_luan(ho_tro_hoc=0, khop_hoc=0, ho_tro_giu=0, khop_giu=0) == "TRUOT"


def test_ket_luan_nguong_la_tham_so_va_mac_dinh_5():
    assert K.NGUONG_HO_TRO == 5
    assert K.ket_luan(3, 3, 2, 2, nguong=3) == "DU_DIEU_KIEN"


# ───────────────────────── quy nạp rule — bảng nhỏ BIẾT TRƯỚC đáp án ─────────────────────────
def _ban_ghi(i, thang, nhan, **dt):
    return {"id": i, "thang": thang, "nhan": nhan,
            "dac_trung": {k: (v if isinstance(v, (set, frozenset)) else {v}) for k, v in dt.items()}}


def _bang_goc():
    """Đáp án biết trước:
        tk=TK1                      ⇒ GI   (HỌC 6 dòng · GIỮ 2 dòng)       → DU_DIEU_KIEN
        chieu=CO ∧ tien_te=USD      ⇒ OMC  (HỌC 5 dòng · GIỮ 0 dòng)       → CHUA_KIEM_DUOC
        tk=TK3                      ⇒ SC   (HỌC 5 · GIỮ 2, nhưng 1 dòng GIỮ nhãn khác) → TRUOT
        tk=TK4 (nhiễu: 5 SC + 1 PS) ⇒ không rule thuần ở HỌC
    """
    R, n = [], 0

    def them(k, thang, nhan, **dt):
        nonlocal n
        for _ in range(k):
            n += 1
            R.append(_ban_ghi(n, thang, nhan, **dt))
    them(6, "2025-03", "GI", tk="TK1", chieu="NO", tien_te="VND")
    them(2, "2025-11", "GI", tk="TK1", chieu="NO", tien_te="VND")
    them(5, "2025-04", "OMC", tk="TK2", chieu="CO", tien_te="USD")
    them(5, "2025-05", "SC", tk="TK3", chieu="NO", tien_te="VND")
    them(1, "2025-10", "SC", tk="TK3", chieu="NO", tien_te="VND")
    them(1, "2025-11", "PS", tk="TK3", chieu="NO", tien_te="VND")        # GIỮ: TK3 lại ra PS ⇒ rule SC TRƯỢT
    them(5, "2025-06", "SC", tk="TK4", chieu="NO", tien_te="VND")
    them(1, "2025-07", "PS", tk="TK4", chieu="NO", tien_te="VND")        # HỌC: làm TK4 không thuần
    return R


def test_quy_nap_tim_dung_rule_va_ket_tung_rule():
    rules = K.quy_nap(_bang_goc(), ["GI", "OMC", "SC", "PS"], nguong=5, toi_da_dk=2)
    by = {(r["nhan"], tuple(sorted((d["dac_trung"], d["gia_tri"]) for d in r["dieu_kien"]))): r for r in rules}
    gi = by[("GI", (("tk", "TK1"),))]
    assert (gi["ho_tro_hoc"], gi["khop_hoc"], gi["ho_tro_giu"], gi["khop_giu"], gi["ket"]) == (6, 6, 2, 2, "DU_DIEU_KIEN")
    omc = [r for r in rules if r["nhan"] == "OMC"]
    assert omc and all(r["ho_tro_giu"] == 0 and r["ket"] == "CHUA_KIEM_DUOC" for r in omc)
    sc3 = by[("SC", (("tk", "TK3"),))]
    assert (sc3["ho_tro_hoc"], sc3["khop_hoc"], sc3["ho_tro_giu"], sc3["khop_giu"], sc3["ket"]) == (5, 5, 2, 1, "TRUOT")


def test_quy_nap_khong_sinh_rule_khong_thuan_o_hoc():
    rules = K.quy_nap(_bang_goc(), ["GI", "OMC", "SC", "PS"], nguong=5, toi_da_dk=1)
    # TK4: HỌC có 5 SC + 1 PS ⇒ KHÔNG thuần ⇒ không được có rule 1-đặc-trưng `tk=TK4`
    assert not [r for r in rules if r["dieu_kien"] == [{"dac_trung": "tk", "gia_tri": "TK4"}]]
    # mọi rule sinh ra đều thuần 100% ở HỌC và đạt ngưỡng
    assert all(r["khop_hoc"] == r["ho_tro_hoc"] >= 5 for r in rules)


def test_quy_nap_dieu_kien_toi_da_3_va_tham_so():
    rules = K.quy_nap(_bang_goc(), ["GI"], nguong=5, toi_da_dk=3)
    assert rules and all(len(r["dieu_kien"]) <= 3 for r in rules)
    with pytest.raises(ValueError):
        K.quy_nap(_bang_goc(), ["GI"], nguong=5, toi_da_dk=4)               # QC-1: hội ≤ 3 đặc trưng


def test_quy_nap_dac_trung_da_tri_token():
    R, n = [], 0
    for i in range(6):
        n += 1
        R.append(_ban_ghi(n, "2025-02", "GI", tok={"THU", "PHI", "X%d" % i}, chieu="NO"))
    for i in range(6):
        n += 1
        R.append(_ban_ghi(n, "2025-02", "OMC", tok={"THU", "LAI", "Y%d" % i}, chieu="NO"))
    R.append(_ban_ghi(99, "2025-11", "GI", tok={"PHI"}, chieu="NO"))
    rules = K.quy_nap(R, ["GI", "OMC"], nguong=5, toi_da_dk=1)
    gi = [r for r in rules if r["nhan"] == "GI"]
    assert [(r["dieu_kien"][0]["gia_tri"], r["ho_tro_giu"], r["ket"]) for r in gi] == [("PHI", 1, "DU_DIEU_KIEN")]
    # `THU` xuất hiện ở cả hai nhãn ⇒ ⛔ thuần ⇒ không thành rule
    assert not [r for r in rules if r["dieu_kien"][0]["gia_tri"] == "THU"]


def test_quy_nap_phu_tham_lam_khong_trung_lap_va_dem_dong_con_lai():
    rules = K.quy_nap(_bang_goc(), ["GI", "OMC", "SC", "PS"], nguong=5, toi_da_dk=2)
    p = K.do_phu(rules, _bang_goc(), "GI", tap="GIU")
    assert p == {"tong": 2, "phu": 2, "con_lai": 0}                       # 2 dòng GIỮ nhãn GI, rule bật phủ cả 2
    p_sc = K.do_phu(rules, _bang_goc(), "SC", tap="GIU")
    assert p_sc["tong"] == 1 and p_sc["phu"] == 0 and p_sc["con_lai"] == 1  # rule SC TRƯỢT ⇒ không bật ⇒ không phủ


def test_quy_nap_tap_rong_khong_xanh_gia():                                # Đ3
    rules = K.quy_nap([], ["GI"], nguong=5, toi_da_dk=2)
    assert rules == []
    assert K.do_phu([], [], "GI", tap="GIU") == {"tong": 0, "phu": 0, "con_lai": 0}


def test_quy_nap_dong_thang_ngoai_vung_bi_loai_va_dem():
    R = _bang_goc() + [_ban_ghi(1000, "2024-01", "GI", tk="TK1", chieu="NO", tien_te="VND")]    # trước 2024-10
    rules = K.quy_nap(R, ["GI"], nguong=5, toi_da_dk=1)
    gi = [r for r in rules if r["nhan"] == "GI" and r["dieu_kien"] == [{"dac_trung": "tk", "gia_tri": "TK1"}]][0]
    assert gi["ho_tro_hoc"] == 6                                            # dòng 2024-01 ⛔ vào HỌC
    assert K.dem_theo_tap(R) == {"HOC": 22, "GIU": 4, "THEM": 0, "NGOAI": 1}


# ───────────────────────── R2.15 · phủ ITL ID ─────────────────────────
def _dong_plt(tab, thang, itl, vendor="VD1", ccy="USD", pe=1.0, pm=1.0, no=1):
    return {"tab": tab, "thang": thang, "itl_id": itl, "vendor": vendor, "ccy": ccy, "pe": pe, "pm": pm, "no": no}


def test_phu_itl_id_dem_dong_co_id_noi_duoc_va_tro_nhieu_dong():
    plt = [_dong_plt("GI", "2025-03", "ITL#1"), _dong_plt("GI", "2025-03", "ITL#2"), _dong_plt("GI", "2025-03", "Ko tìm thấy"),
           _dong_plt("GI", "2025-03", "ITL#9"), _dong_plt("GI", "2025-04", "ITL#2"), _dong_plt("OMC", "2025-03", "ITL#5")]
    gl_id = {"ITL#1": 1, "ITL#2": 2, "ITL#5": 1}       # ITL#9 ⛔ có trong GL ; ITL#2 trỏ 2 dòng GL
    b = K.phu_itl_id(plt, gl_id)
    g = b[("GI", "2025-03")]
    assert g == {"dong": 4, "co_itl": 3, "noi_duoc": 2, "id_tro_gt1_gl": 1, "id_lap_gt1_plt": 0}
    assert b[("GI", "2025-04")] == {"dong": 1, "co_itl": 1, "noi_duoc": 1, "id_tro_gt1_gl": 1, "id_lap_gt1_plt": 0}
    t = K.phu_itl_id_tong(plt, gl_id)
    # ITL#2 xuất hiện ở 2 dòng PLT (GI 03 + GI 04) ⇒ id_lap_gt1_plt đếm ở mức TỔNG theo tab
    assert t["GI"]["id_lap_gt1_plt"] == 1 and t["GI"]["co_itl"] == 4 and t["OMC"]["noi_duoc"] == 1


def test_phu_itl_id_phan_biet_ko_tim_thay_voi_id_that():
    assert K.la_itl_id("ITL#123") and not K.la_itl_id("Ko tìm thấy") and not K.la_itl_id("#N/A") and not K.la_itl_id(None)


# ───────────────────────── R3.8 · độ thuần vendor ⇒ giá trị ─────────────────────────
def test_do_thuan_vendor_dem_thuan_giu_nguyen_doi_chua_kiem_duoc():
    rows = [  # (vendor, thang, giá trị)
        ("V1", "2025-02", "A"), ("V1", "2025-03", "A"), ("V1", "2025-11", "A"),     # thuần HỌC, giữ nguyên
        ("V2", "2025-02", "A"), ("V2", "2025-03", "A"), ("V2", "2025-11", "B"),     # thuần HỌC, ĐỔI ở GIỮ
        ("V3", "2025-02", "A"), ("V3", "2025-03", "A"),                             # thuần HỌC, chưa kiểm được
        ("V4", "2025-02", "A"), ("V4", "2025-03", "B"), ("V4", "2025-11", "A"),     # KHÔNG thuần HỌC
        ("V5", "2025-11", "A"),                                                     # chỉ có ở GIỮ
    ]
    d = K.do_thuan(rows)
    assert d == {"vendor": 5, "co_hoc": 4, "thuan_hoc": 3, "giu_nguyen": 1, "doi": 1, "chua_kiem_duoc": 1,
                 "khong_thuan_hoc": 1, "chi_co_giu": 1}


def test_do_thuan_bo_gia_tri_rong_va_mac_dinh():
    rows = [("V1", "2025-02", None), ("V1", "2025-03", "A"), ("V1", "2025-11", "A")]
    assert K.do_thuan(rows)["thuan_hoc"] == 1                                       # None ⇒ bỏ, ⛔ tính là giá trị thứ hai
    rows2 = [("V1", "2025-02", "MACDINH"), ("V1", "2025-03", "A"), ("V1", "2025-11", "A")]
    assert K.do_thuan(rows2, mac_dinh={"MACDINH"})["thuan_hoc"] == 1                # R3.5: mặc định bị loại khỏi tập học


# ───────────────────────── R3.9 · chiều × tab × dấu ─────────────────────────
def test_dau_cua_phan_biet_cong_tru_khong_rong_va_chu():
    assert [K.dau_cua(x) for x in (5, -3, 0, 0.0, "", None, "N/A", True)] == ["+", "-", "0", "0", "rong", "rong", "chu", "chu"]


def test_bang_chieu_dau_dem_dung_dong():
    plt = [
        {"tab": "GI", "chieu": "CO", "pe": 5, "pm": 5}, {"tab": "GI", "chieu": "CO", "pe": 5, "pm": -1},
        {"tab": "GI", "chieu": "NO", "pe": -2, "pm": "x"}, {"tab": "GI", "chieu": None, "pe": 1, "pm": ""},
        {"tab": "OMC", "chieu": "NO", "pe": 0, "pm": 0},
    ]
    b = K.bang_chieu_dau(plt)
    assert b[("GI", "CO", "+", "+")] == 1 and b[("GI", "CO", "+", "-")] == 1
    assert b[("GI", "NO", "-", "chu")] == 1 and b[("GI", "chua_noi", "+", "rong")] == 1
    assert b[("OMC", "NO", "0", "0")] == 1 and sum(b.values()) == 5


# ───────────────────────── R4.9 · vendor ngoài IX.VEN ─────────────────────────
def test_vendor_ngoai_ix_ven_theo_tab_dem_va_liet_ke_ma():
    ven_plt = {"GI": ["VD1", "VD2", "VD2", "VD9"], "SC": ["VD1", "VD7"]}
    ix = {"GI": {"VD1", "VD2"}, "SC": {"VD7"}}
    r = K.vendor_ngoai_ix_ven(ven_plt, ix)
    assert r == {"GI": {"phan_biet": 3, "ngoai": ["VD9"]}, "SC": {"phan_biet": 2, "ngoai": ["VD1"]}}


def test_vendor_ngoai_ix_ven_ma_khong_theo_dang_vd_bi_dem_khong_in():
    ven_plt = {"GI": ["VD1", "Ten Rieng Ngoai Fixture", "vd3x"]}
    r = K.vendor_ngoai_ix_ven(ven_plt, {"GI": {"VD1"}})
    assert r["GI"]["ngoai"] == []                                                   # ⛔ in tên ngoài fixture
    assert r["GI"]["ngoai_khong_phai_ma_vd"] == 2


# ───────────────────────── riêng tư — tự soát ─────────────────────────
def test_soat_rieng_tu_bat_chuoi_6_chu_so_email_va_token_ngoai_hat_giong():
    sach = "Báo cáo: 12 dòng · h:0123456789 · ITL#12 · VD341 · PHI"
    assert K.soat_rieng_tu(sach) == []
    assert K.soat_rieng_tu("số 1234567 xuất hiện") == ["6+ chữ số liền: 1234567"]
    assert K.soat_rieng_tu("mail a@b.vn") == ["ký tự @"]
    bad = K.soat_rieng_tu("rule dien_giai=NGUYENVANA ⇒ GI", token_dang_ro=("dien_giai=",))
    assert bad and "NGUYENVANA" in bad[0]


def test_soat_rieng_tu_cho_phep_ma_cau_hinh_hd_va_gia_tri_bam():
    assert K.soat_rieng_tu("HD `GI | Gross Inflow` · CDT1 `SHQ2 | Headquarters2` · h:ab12cd34ef") == []


def test_soat_rules_json_chan_tok_la_va_tk_khong_bam():
    ok = [{"ma": "R1", "dieu_kien": [{"dac_trung": "tok", "gia_tri": "PHI"}, {"dac_trung": "tk", "gia_tri": "h:0123456789"}, {"dac_trung": "chieu", "gia_tri": "NO"}]}]
    assert K.soat_rules(ok) == []
    bad = [{"ma": "R2", "dieu_kien": [{"dac_trung": "tok", "gia_tri": "NGUYENVANA"}, {"dac_trung": "tk", "gia_tri": "0123456789"}]}]
    assert K.soat_rules(bad) == ["R2: tok ngoài hạt giống: NGUYENVANA", "R2: tk không băm: 0123456789"]
    assert K.soat_rules(bad, hat=frozenset({"NGUYENVANA"})) == ["R2: tk không băm: 0123456789"]       # hạt giống mở rộng theo fixture


def test_soat_rieng_tu_tok_tien_to_mac_dinh_va_hat_mo_rong():
    assert K.soat_rieng_tu("rule `tok=XYZQ` ⇒ GI") == ["token ngoài hạt giống: XYZQ"]
    assert K.soat_rieng_tu("rule `tok=XYZQ` ⇒ GI", hat=frozenset({"XYZQ"})) == []
    assert K.soat_rieng_tu("rule `tok=h:0123456789` ⇒ GI") == []
    assert K.soat_rieng_tu("khoa_tok=ABC") == []                               # tiền tố phải đứng riêng (⛔ nhầm `khoa_tok=`)


def test_an_ten_nguoi_trong_tieu_de_tab_va_so():
    assert K.an_ten_nguoi("MID | Source (Nguyen Van A)") == "MID | Source (<tên người>)"
    assert K.an_ten_nguoi("MID | Source (AperoGroup_Payment )") == "MID | Source (AperoGroup_Payment )"
    assert K.an_ten_nguoi("SC Data Ledger | H2.2025 (Tran B's File)") == "SC Data Ledger | H2.2025 (<tên người>)"


def test_an_yyyymm_chi_doi_chuoi_dung_rieng_khong_dung_id_so():
    assert K.an_yyyymm("tab 202507 và '202512'!A2") == "tab 2025-07 và '2025-12'!A2"
    assert K.an_yyyymm("id 1rciS4fMaBAWsqf202507x") == "id 1rciS4fMaBAWsqf202507x"       # id lẫn chữ ⇒ giữ
    assert K.an_yyyymm("id Ab202507") == "id Ab202507" and K.an_yyyymm("Xy_202507") == "Xy_202507"   # chữ/`_` đứng TRƯỚC ⇒ giữ
    assert K.an_yyyymm("124280") == "124280"                                            # không phải yyyymm


def test_fm_dau_cham_nghin_tu_100000():
    assert K.fm(124280) == "124.280" and K.fm(99999) == "99999" and K.fm(True) == "True" and K.fm("abc") == "abc"


def test_nhom_cua_va_dang_so():
    assert K.nhom_cua("GI | Gross Inflow") == "GI" and K.nhom_cua("API | API") == "API"
    assert K.nhom_cua("") == "RONG" and K.nhom_cua("OGA | GAC - Other") == "MAC_DINH" and K.nhom_cua("HD khác") == "KHAC"
    assert [K.dang_so(x) for x in (1.5, 2_000_000, 5000, 1234)] == ["le", "tron_trieu", "tron_nghin", "nguyen"]


def test_dac_trung_bank_gia_tri_in_duoc_va_chieu():
    bam = K.tao_bam(KEY_ID_GIA)
    g = {"ngay": 45658, "ccy": "USD", "no": 0.0, "co": 2_000_000.0, "tk": "TK-GIA", "dien_giai": "Thu phí Google Ads Vo Van Gia 2025"}   # 2025-01-01
    d = K.dac_trung_bank(g, bam, K.HAT_GIONG)
    assert d["chieu"] == {"CO"} and d["tien_te"] == {"USD"} and d["dang_so"] == {"tron_trieu"} and d["ngay"] == {"dau"}
    assert d["tk"] == {bam("TK-GIA")}                                          # số TK ⇒ băm
    assert {"THU", "PHI", "GOOGLE", "THU PHI"} <= d["tok"]                     # hạt giống in rõ
    assert not {"VO", "VAN", "GIA"} & d["tok"] and {bam("VO"), bam("VAN"), bam("GIA")} <= d["tok"]   # tên riêng ⇒ băm
    assert K.dac_trung_bank({**g, "no": 5.0, "co": 5.0}, bam, K.HAT_GIONG)["chieu"] == {"KHAC"}


def test_kiem_mong_bat_lech_hai_chieu():
    kq = {"nen": {t: {"chi_tiet": m, "total": 0, "co_itl": 0, "khoa_B_dung": 0, "khoa_B_du": 0} for t, m in K.MONG["mid3_dong_chi_tiet"].items()},
          "mid3_cong_thuc": {t: {"o_cong_thuc_A_AD_hang_ge9": 0, "o_importrange": 0} for t in K.TAB},
          "gl": {"dong_co_ngay": K.MONG["gl_dong_co_ngay"], "method": dict(K.MONG["gl_method"]), "final_hd": dict(K.MONG["gl_final_hd"]),
                 "final_hd_mac_dinh": K.MONG["gl_final_hd_mac_dinh"], "itl_tro_gt1_dong": 0, "final_hd_x_method": {}},
          "r215_tab": {t: {"noi_duoc": 0} for t in K.TAB}, "khoa_noi": {t: {"payee_bang_vendor": 0} for t in K.TAB},
          "r49_vendor": {t: {"ngoai": []} for t in K.TAB}}
    kq["gl"]["final_hd_x_method"] = {x: {x: K.MONG["gl_final_hd"][x]} for x in K.NHOM_MUC_TIEU if x != "API"}
    kq["gl"]["final_hd_x_method"]["API"] = {"khac": 20}
    res = {k: ok for k, _, _, ok in K.kiem_mong(kq)}
    assert res["mid3_dong_chi_tiet"] is True and res["gl_dong_co_ngay"] is True
    assert res["mid3_co_itl"] is False                                         # đo 0 ≠ mong ⇒ ĐỎ (một chiều)
    kq["gl"]["dong_co_ngay"] += 1
    assert {k: ok for k, _, _, ok in K.kiem_mong(kq)}["gl_dong_co_ngay"] is False   # thừa một dòng ⇒ ĐỎ (chiều kia)
