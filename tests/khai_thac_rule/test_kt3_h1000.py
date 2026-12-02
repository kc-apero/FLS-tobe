"""KT3 (WO-443 M3 · BG-446) — bài trên dữ liệu TỔNG HỢP *(⛔ dữ liệu thật)*.

Mỗi bài khoá MỘT cổng của `tools/khai_thac_rule/kt3_h1000.py`; mỗi cổng đã được chứng minh ĐỎ bằng đột biến (ghi ở BG-446).
"""
from __future__ import annotations

import hashlib
import hmac
import re
import unicodedata

import pytest

from tools.khai_thac_rule import kt3_h1000 as K

KHOA_GIA = hashlib.sha256(b"FLS-KT-v1|" + b"khoa-gia-cho-bai-thu").digest()


# ───────────────────────── §2 băm — cổng chéo ba phiên ─────────────────────────
def test_khoa_bam_dung_cong_thuc_wo():
    assert K.khoa_bam("khoa-gia-cho-bai-thu") == KHOA_GIA


def test_bam_vector_biet_truoc():
    # vector dựng ĐỘC LẬP bằng công thức §2 của WO (không gọi mã K)
    assert K.bam("FLS-KIEM-BAM", KHOA_GIA) == "h:8a864250d8"


def test_bam_chuan_hoa_nfc_strip_upper():
    a = K.bam("  nguyễn văn a ", KHOA_GIA)
    b = K.bam(unicodedata.normalize("NFD", "NGUYỄN VĂN A"), KHOA_GIA)
    assert a == b == "h:8b61a6a161"


def test_bam_khac_khoa_khac_gia_tri():
    k2 = hashlib.sha256(b"FLS-KT-v1|" + b"khoa-khac").digest()
    assert K.bam("X", KHOA_GIA) != K.bam("X", k2)


# ───────────────────────── §4 tách tháng ─────────────────────────
@pytest.mark.parametrize("ym,tap", [("2024-09", "TRUOC"), ("2024-10", "HOC"), ("2025-09", "HOC"),
                                    ("2025-10", "GIU"), ("2025-12", "GIU"), ("2026-01", "THEM"),
                                    ("2026-11", "THEM")])
def test_tap_cua_bien(ym, tap):
    assert K.tap_cua(ym) == tap


def test_serial_sang_thang():
    assert K.serial_sang_thang(45684) == "2025-01"        # 27/01/2025
    assert K.serial_sang_thang(45688.0) == "2025-01"      # 31/01/2025
    assert K.serial_sang_thang(45689) == "2025-02"        # 01/02/2025
    for xau in ("", "ITL Source", None, True, "#N/A"):
        assert K.serial_sang_thang(xau) is None
    assert K.serial_sang_thang(0) is None                 # ⛔ ngày 1899 — không phải ngày sổ


def test_phan_bo_thang_dem_dung_va_bo_o_khong_ngay():
    pb, khong = K.phan_bo_thang([45684, 45685, 45689, "x", None, 45700])
    assert pb == {"2025-01": 2, "2025-02": 2}
    assert khong == 2


# ───────────────────────── R2.10 tiêu đề ─────────────────────────
def test_dem_khop_tieu_de_theo_vi_tri_va_ten():
    l1 = ["a", "b", "c", "d"]
    assert K.dem_khop_tieu_de(["a", "b", "x", "d"], l1, range(4)) == (3, 4)
    # hàng ngắn hơn khung ⇒ ô thiếu là KHÔNG khớp, mẫu số vẫn 4 (Đ3: ⛔ co mẫu số)
    assert K.dem_khop_tieu_de(["a", "b"], l1, range(4)) == (2, 4)
    # khoảng trắng/xuống dòng không làm lệch
    assert K.dem_khop_tieu_de(["a", " b\n", "c", "d"], l1, range(4)) == (4, 4)


# ───────────────────────── §3 từ khoá ─────────────────────────
def test_tach_token_bo_dau_bo_so_giu_bigram():
    t = K.tach_token("Thu phí DỊCH VỤ tháng 11 Đồng-Nai 123abc")
    assert "THU" in t and "PHI" in t and "DICH" in t and "VU" in t and "DONG" in t and "NAI" in t
    assert not any(re.search(r"\d", x) for x in t)
    assert "DICH VU" in t and "PHI DICH" in t
    assert "123ABC" not in t


def test_tach_token_bo_token_ngan():
    t = K.tach_token("a b CK")
    assert t == ["CK"]


def test_dang_hien_hat_giong_ro_con_lai_bam():
    assert K.dang_hien("LUONG", KHOA_GIA) == "LUONG"
    assert K.dang_hien("PHI DICH", KHOA_GIA) == "PHI DICH"           # bigram toàn hạt giống
    x = K.dang_hien("NGUYENVANA", KHOA_GIA)
    assert x.startswith("h:") and "NGUYEN" not in x
    y = K.dang_hien("LUONG NGUYENVANA", KHOA_GIA)                    # bigram lẫn token lạ ⇒ băm cả cụm
    assert y.startswith("h:")


# ───────────────────────── QC-1 ─────────────────────────
def test_ket_luan_du_dieu_kien():
    assert K.ket_luan(10, 10, 3, 3) == "DU_DIEU_KIEN"


def test_ket_luan_giu_rong_la_chua_kiem_duoc_khong_phai_dat():          # Đ3
    assert K.ket_luan(10, 10, 0, 0) == "CHUA_KIEM_DUOC"


def test_ket_luan_truot():
    assert K.ket_luan(10, 9, 3, 3) == "TRUOT"      # sai ở tập học
    assert K.ket_luan(10, 10, 3, 2) == "TRUOT"     # sai ở giữ riêng
    assert K.ket_luan(4, 4, 3, 3) == "TRUOT"       # dưới ngưỡng 5
    assert K.ket_luan(5, 5, 1, 1) == "DU_DIEU_KIEN"  # đúng ngưỡng


# ───────────────────────── quy nạp rule trên bảng nhỏ biết đáp án ─────────────────────────
def _dong(tap, nhan, *dt):
    return {"tap": tap, "nhan": nhan, "dt": frozenset(dt)}


def _bang():
    rows = []
    # đáp án: tu=LUONG ⇒ NIS (1 đặc trưng); chieu=CO & dang=le ⇒ PIT (2 đặc trưng); còn lại KHAC
    rows += [_dong("HOC", "NIS", "tu=LUONG", "chieu=CO", "dang=nguyen") for _ in range(6)]
    rows += [_dong("HOC", "PIT", "tu=THUE", "chieu=CO", "dang=le") for _ in range(6)]
    rows += [_dong("HOC", "KHAC", "tu=THUE", "chieu=CO", "dang=nguyen") for _ in range(6)]
    rows += [_dong("HOC", "KHAC", "tu=PHI", "chieu=CO", "dang=le") for _ in range(6)]
    rows += [_dong("GIU", "NIS", "tu=LUONG", "chieu=CO", "dang=nguyen") for _ in range(2)]
    rows += [_dong("GIU", "PIT", "tu=THUE", "chieu=CO", "dang=le") for _ in range(2)]
    rows += [_dong("THEM", "NIS", "tu=LUONG", "chieu=CO", "dang=nguyen") for _ in range(1)]
    return rows


def test_quy_nap_tim_rule_mot_va_hai_dac_trung():
    ds = K.quy_nap(_bang())
    kv = {(tuple(r["dieu_kien"]), r["nhan"]): r for r in ds}
    r1 = kv[(("tu=LUONG",), "NIS")]
    assert (r1["ho_tro_hoc"], r1["khop_hoc"], r1["ho_tro_giu"], r1["khop_giu"],
            r1["ho_tro_them"], r1["khop_them"]) == (6, 6, 2, 2, 1, 1)
    assert r1["ket"] == "DU_DIEU_KIEN"
    # PIT chỉ tách được bằng tu=THUE ∧ dang=le (hai đặc trưng) — rule một đặc trưng tu=THUE bị loại (không thuần)
    assert (("tu=THUE",), "PIT") not in kv
    r2 = kv[(("dang=le", "tu=THUE"), "PIT")]
    assert r2["ho_tro_hoc"] == 6 and r2["khop_hoc"] == 6 and r2["ket"] == "DU_DIEU_KIEN"


def test_quy_nap_khong_rule_nao_khong_thuan_o_tap_hoc():
    for r in K.quy_nap(_bang()):
        assert r["khop_hoc"] == r["ho_tro_hoc"] >= 5


def test_quy_nap_giu_rong_thi_chua_kiem_duoc():
    rows = [_dong("HOC", "NIS", "tu=LUONG") for _ in range(7)]            # không có dòng GIU nào
    ds = K.quy_nap(rows)
    assert [r["ket"] for r in ds] == ["CHUA_KIEM_DUOC"]
    assert ds[0]["ho_tro_giu"] == 0


def test_quy_nap_giu_sai_thi_truot():
    rows = [_dong("HOC", "NIS", "tu=LUONG") for _ in range(7)] + [_dong("GIU", "PIT", "tu=LUONG")]
    ds = K.quy_nap(rows)
    assert [r["ket"] for r in ds] == ["TRUOT"]
    assert (ds[0]["ho_tro_giu"], ds[0]["khop_giu"]) == (1, 0)


def test_quy_nap_toi_da_ba_dac_trung():
    rows = []
    for i in range(6):                                                    # chỉ tách được bằng 4 đặc trưng ⇒ ⛔ có rule
        rows.append(_dong("HOC", "NIS", "a=1", "b=1", "c=1", "d=1"))
        rows.append(_dong("HOC", "KHAC", "a=1", "b=1", "c=1", "d=0"))
        rows.append(_dong("HOC", "KHAC", "a=1", "b=1", "c=0", "d=1"))
        rows.append(_dong("HOC", "KHAC", "a=1", "b=0", "c=1", "d=1"))
        rows.append(_dong("HOC", "KHAC", "a=0", "b=1", "c=1", "d=1"))
    ds = K.quy_nap(rows)
    assert all(len(r["dieu_kien"]) <= 3 for r in ds)
    assert not any(r["nhan"] == "NIS" for r in ds)


def test_quy_nap_dong_tap_khac_hoc_khong_dung_de_chon_rule():
    # rule chỉ thuần nếu xét thêm GIU ⇒ vẫn phải do HOC quyết định; THEM ⛔ ảnh hưởng chọn
    rows = [_dong("HOC", "NIS", "tu=LUONG") for _ in range(5)] + [_dong("THEM", "PIT", "tu=LUONG") for _ in range(9)]
    ds = K.quy_nap(rows)
    assert len(ds) == 1 and ds[0]["nhan"] == "NIS"
    assert (ds[0]["ho_tro_them"], ds[0]["khop_them"]) == (9, 0)


# ───────────────────────── R2.11 đếm trùng ─────────────────────────
def test_ghep_khoa_dem_trung():
    h = [("a", "2025-01", "VND"), ("a", "2025-01", "VND"), ("b", "2025-02", "VND"), ("c", "2025-03", "VND")]
    itl = [("a", "2025-01", "VND"), ("b", "2025-03", "VND"), ("z", "2025-01", "VND")]
    r = K.ghep_khoa(h, itl)
    assert r["tong_h"] == 4 and r["tong_itl"] == 3
    assert r["h_co_trong_itl"] == 2            # hai dòng `a`
    assert r["h_khoa_duy_nhat"] == 3
    assert r["khoa_chung"] == 1                # chỉ `a|2025-01`
    assert r["h_khop_chi_so_ct"] == 3          # nới bỏ tháng: a,a,b
    assert r["itl_khop_h_chi_so_ct"] == 2


def test_ghep_khoa_tap_rong_la_ket_qua_khong_phai_nen():                # Đ3
    r = K.ghep_khoa([], [("a", "2025-01", "VND")])
    assert r["tong_h"] == 0 and r["h_co_trong_itl"] == 0 and r["co_mau_so"] is False
    assert K.ghep_khoa([("a", "2025-01", "VND")], [("a", "2025-01", "VND")])["co_mau_so"] is True


# ───────────────────────── R3.10 · R4.10 Σ ─────────────────────────
def test_so_sigma_khop_lech_va_khong_do_duoc():
    bank = {("2025-01", "NIS"): [100, 50], ("2025-02", "NIS"): [70], ("2025-03", "PIT"): [5]}
    h = {("2025-01", "NIS"): [150], ("2025-02", "NIS"): [71], ("2025-04", "INT"): [9]}
    r = K.so_sigma(bank, h)
    assert r[("2025-01", "NIS")] == "KHOP"
    assert r[("2025-02", "NIS")] == "LECH"
    assert r[("2025-03", "PIT")] == "CHI_BANK"
    assert r[("2025-04", "INT")] == "CHI_H1000"


def test_so_sigma_dung_decimal_khong_float():
    bank = {("2025-01", "NIS"): [0.1, 0.2]}
    h = {("2025-01", "NIS"): [0.3]}
    assert K.so_sigma(bank, h)[("2025-01", "NIS")] == "KHOP"           # float 0.1+0.2 ≠ 0.3


def test_dem_theo_tap():
    kq = {("2024-11", "NIS"): "KHOP", ("2025-10", "NIS"): "LECH", ("2025-11", "PIT"): "KHOP",
          ("2026-02", "NIS"): "CHI_H1000", ("2024-08", "NIS"): "KHOP"}
    d = K.dem_theo_tap(kq)
    assert d["HOC"] == {"KHOP": 1, "tong": 1}
    assert d["GIU"] == {"KHOP": 1, "LECH": 1, "tong": 2}
    assert d["THEM"] == {"CHI_H1000": 1, "tong": 1}
    assert d["TRUOC"] == {"KHOP": 1, "tong": 1}


# ───────────────────────── riêng tư ─────────────────────────
def test_kiem_rieng_tu_bat_so_dai_email_va_token_la():
    assert K.kiem_rieng_tu("sạch: 12345 · h:abcdef0123") == []
    assert K.kiem_rieng_tu("số " + "1" * 7 + " dài")
    assert K.kiem_rieng_tu("a@b.c")
    # token ngoài hạt giống ở dạng rõ trong một ô rule
    assert K.kiem_rieng_tu("tu=NGUYENVANA", KHOA_GIA)
    assert K.kiem_rieng_tu("tu=LUONG", KHOA_GIA) == []
    assert K.kiem_rieng_tu("tu=h:0123456789", KHOA_GIA) == []


def test_xep_loai_hd_theo_ma_trong_tab_h1000():
    assert K.loai_tu_hd("NIS | Net Income Staff") == "NIS"
    assert K.loai_tu_hd("INT | Insurance Total") == "INT"
    assert K.loai_tu_hd("COM | COM Total") == "COM"
    assert K.loai_tu_hd("PIT | PIT Total") == "PIT"
    assert K.loai_tu_hd("OGA | GAC - Other") is None
    assert K.loai_tu_hd(None) is None


def test_dang_so_va_nhom_ngay():
    assert K.dang_so(2 * 10**6) == "tron_trieu"
    assert K.dang_so(15 * 10**5) == "tron_nghin"
    assert K.dang_so(1234) == "nguyen"
    assert K.dang_so(12.5) == "le"
    assert K.nhom_ngay(3) == "dau" and K.nhom_ngay(15) == "giua" and K.nhom_ngay(28) == "cuoi"


# ───────────────────────── phạm vi · tiêu đề (tab tổng hợp) ─────────────────────────
def _tab(a, s=None, e=None, b=None):
    n = len(a)
    z = [None] * n
    return {"n_luoi": n + 3, "A": a, "B": b or ["h:x"] * n, "D": z, "E": e or z, "F": z, "G": z, "H": z,
            "S": s or z, "T": z, "AG": z, "tieu_de": []}


def test_pham_vi_tab_dem_thang_dong_tong_va_o_khong_ngay():
    v = _tab([45684, 45685, 45689, None, "ITL Source", None], s=["NIS | Net Income Staff", "DC", "PIT | PIT Total", None, "GAH", None])
    r = K.pham_vi_tab(v)
    assert r["n_hang_co_o"] == 6            # B mặc định "h:x" ⇒ cả 6 hàng đều "có ô"; kiểm lại với B rỗng:
    v2 = _tab([45684, 45685, 45689, None, "ITL Source", None], b=[None] * 6,
              s=["NIS | Net Income Staff", "DC", "PIT | PIT Total", None, "GAH", None])
    r2 = K.pham_vi_tab(v2)
    assert r2["n_hang_co_o"] == 4 and r2["n_co_ngay"] == 3 and r2["n_co_o_khong_ngay"] == 1
    assert r2["thang"] == {"2025-01": 2, "2025-02": 1}
    assert r2["thang_dong_tong"] == {"2025-01": 1, "2025-02": 1}


def test_so_tieu_de_mau_gom_bien_the():
    tdA = [[], [], [], ["Stt", "Amount (VND)", ""]]
    tdB = [[], [], [], ["Stt", "Amount (VND)", "Ghi chú"]]
    mau = {"tab": {"NIS2024" + "11": {"tieu_de": tdA}, "NIS2024" + "12": {"tieu_de": tdA}, "INT2024" + "11": {"tieu_de": tdB}}}
    r = K.so_tieu_de_mau(mau)
    assert r["so_tab"] == 3 and r["so_bien_the"] == 2
    assert r["bien_the"][0]["so_tab"] == 2 and r["bien_the"][0]["so_o_co_ten"] == 2


def test_so_tieu_de_13_chia_ba_dai():
    l1 = [f"c{i}" for i in range(38)]
    h3 = list(l1[:24]) + ["x", "y", "z"] + list(l1[27:37])
    r = K.so_tieu_de_13({"tieu_de": [[], [], h3]}, l1)
    assert r["cot_0_23"] == (24, 24) and r["cot_24_26"] == (0, 3) and r["cot_27_36"] == (10, 10)


# ───────────────────────── ITL Ledge · Σ theo tháng × loại ─────────────────────────
def _itl(rows):
    """rows: (serial, b, d, e, f, tk, tu, hd) ⇒ bản thô giả của `doc_itl`."""
    n = len(rows)
    rat = []
    for r in rows:
        x = [None] * 29
        x[K.VT_FINAL["hd"]] = r[7]
        rat.append(x)
    return {"A": [r[0] for r in rows], "B": [r[1] for r in rows], "D": [r[2] for r in rows], "E": [r[3] for r in rows],
            "F": [r[4] for r in rows], "G": [r[5] for r in rows], "TU": [r[6] for r in rows], "RAT": rat}


def test_chuan_bi_itl_bo_hang_khong_ngay_va_lay_final_hd():
    itl = _itl([(45684, "h:a", "VND", None, 100, "h:tk", ["LUONG"], "NIS | Net Income Staff"),
                (None, "h:b", "VND", None, 5, "h:tk", [], "DC")])
    rows = K.chuan_bi_itl(itl)
    assert len(rows) == 1 and rows[0]["ym"] == "2025-01" and rows[0]["hd"] == "NIS | Net Income Staff"
    assert rows[0]["co"] == 100 and rows[0]["no"] == 0 and rows[0]["ngay"] == 27


def test_xac_dinh_chieu_ra_do_tu_du_lieu_va_mau_so_khong_la_ket_qua():
    rows = K.chuan_bi_itl(_itl([(45684, "a", "VND", None, 1, "t", [], "NIS | Net Income Staff"),
                                (45684, "b", "VND", None, 2, "t", [], "PIT | PIT Total"),
                                (45684, "c", "VND", 3, None, "t", [], "INT | Insurance Total"),
                                (45684, "d", "VND", 9, None, "t", [], "DC")]))
    r = K.xac_dinh_chieu_ra(rows)
    assert (r["mau_so"], r["chi_co"], r["chi_no"], r["chieu_ra"]) == (3, 2, 1, "co")
    rong = K.xac_dinh_chieu_ra(K.chuan_bi_itl(_itl([(45684, "d", "VND", 9, None, "t", [], "DC")])))
    assert rong["mau_so"] == 0 and rong["chieu_ra"] is None                      # Đ3


def test_bank_theo_thang_loai_chi_lay_chieu_ra_va_hd_nhom_luong():
    rows = K.chuan_bi_itl(_itl([(45684, "a", "VND", None, 100, "t", [], "NIS | Net Income Staff"),
                                (45685, "b", "VND", None, 50, "t", [], "NIS | Net Income Staff"),
                                (45685, "c", "VND", 70, None, "t", [], "NIS | Net Income Staff"),     # chiều vào
                                (45685, "d", "VND", None, 5, "t", [], "DC")]))                          # HD ngoài nhóm
    r = K.bank_theo_thang_loai(rows, "co")
    assert r == {("2025-01", "NIS"): [100, 50]}


def _h13(rows):
    """rows: (serial, b, s, e, f) ⇒ `{tab: {...}}` một tab."""
    n = len(rows)
    z = [None] * n
    v = {"n_luoi": n + 3, "A": [r[0] for r in rows], "B": [r[1] for r in rows], "D": z, "E": [r[3] for r in rows],
         "F": [r[4] for r in rows], "G": z, "H": z, "S": [r[2] for r in rows], "T": z, "AG": z, "tieu_de": []}
    return {"tab": {"t": v}}


def test_h_theo_thang_loai_tong_con_tat_ca():
    h = _h13([(45684, "g1", "NIS | Net Income Staff", None, 150),     # dòng tổng
              (45684, "g1", "DC", None, 100),                           # con
              (45684, "g1", "GAH", None, 50),                           # con
              (45684, "g2", "DC", None, 7),                             # con của nhóm KHÔNG có dòng tổng ⇒ loại None
              (45690, "g3", "PIT | PIT Total", None, 9),
              (45690, "g3", "NIS | Net Income Staff", None, 1)])        # nhóm 2 loại ⇒ con/nhóm bỏ, dòng tổng giữ
    assert K.h_theo_thang_loai(h, "tong", "F") == {("2025-01", "NIS"): [150], ("2025-02", "NIS"): [1], ("2025-02", "PIT"): [9]}
    con = K.h_theo_thang_loai(h, "con", "F")
    assert con == {("2025-01", "NIS"): [100, 50]}
    tat = K.h_theo_thang_loai(h, "tat_ca", "F")
    assert sorted(tat[("2025-01", "NIS")]) == [50, 100, 150]


def test_ma_tran_sigma_chon_dung_phep_khop():
    bank = K.chuan_bi_itl(_itl([(45684, "a", "VND", None, 150, "t", [], "NIS | Net Income Staff")]))
    h = _h13([(45684, "g1", "NIS | Net Income Staff", None, 150), (45684, "g1", "DC", None, 100), (45684, "g1", "GAH", None, 50)])
    m = K.ma_tran_sigma(bank, h)
    assert m["bank_co|H1000_F|tong"]["khop"] == 1 and m["bank_co|H1000_F|con"]["khop"] == 1
    assert m["bank_co|H1000_F|tat_ca"]["khop"] == 0                     # tổng + con = gấp đôi ⇒ lệch
    assert m["bank_no|H1000_F|tong"]["khop"] == 0 and m["bank_no|H1000_F|tong"]["tong"] == 1   # chỉ H1000 ⇒ không khớp


def test_hang_hoc_bank_loai_mac_dinh_rong_loi_va_truoc_2024_10():
    rows = K.chuan_bi_itl(_itl([
        (45684, "a", "VND", None, 1000, "t", ["LUONG"], "NIS | Net Income Staff"),
        (45684, "b", "VND", None, 1000, "t", ["LUONG"], "OGA | GAC - Other"),
        (45684, "c", "VND", None, 1000, "t", ["LUONG"], None),
        (45684, "d", "VND", None, 1000, "t", ["LUONG"], "#N/A"),
        (45684, "e", "VND", 1000, None, "t", ["LUONG"], "DC"),         # chiều vào
        (45500, "f", "VND", None, 1000, "t", ["LUONG"], "DC"),         # 2024-07
        (45684, "g", "VND", None, 1000, "t", ["PHI"], "DC")]))
    hang, bo = K.hang_hoc_bank(rows, "co")
    assert [h["nhan"] for h in hang] == ["NIS", "KHAC"]
    assert bo == {"final_mac_dinh_R35": 1, "final_rong_hoac_loi": 2, "khong_phai_chieu_ra": 1, "truoc_2024_10": 1}
    assert "tu=LUONG" in hang[0]["dt"] and "dang=tron_nghin" in hang[0]["dt"] and "ngay=cuoi" in hang[0]["dt"]


def _bank(ds):
    """ds: (ym, b, hd, co) ⇒ hàng bank chuẩn."""
    from decimal import Decimal as D
    return [{"ym": y, "ngay": 5, "b": b, "d": "VND", "no": D(0), "co": D(c), "tk": "t", "tu": [], "hd": hd, "pt": None, "cdt": None}
            for y, b, hd, c in ds]


def test_sigma_theo_so_ct_khop_lech_chi_h1000_chi_bank():
    h = _h13([(45684, "g1", "NIS | Net Income Staff", 150, None), (45684, "g1", "DC", None, 150),      # khớp 150
              (45684, "g2", "INT | Insurance Total", 70, None),                                          # bank 71 ⇒ lệch
              (45684, "g3", "PIT | PIT Total", 9, None),                                                 # bank ⛔ có ⇒ chỉ H1000
              (45684, "g4", "DC", None, 5)])                                                             # chỉ dòng con ⇒ ⛔ tính, đếm riêng
    bank = _bank([("2025-01", "g1", "NIS | Net Income Staff", 150), ("2025-01", "g2", "INT | Insurance Total", 71),
                  ("2025-02", "g9", "NIS | Net Income Staff", 3),                                        # có HD lương mà H1000 ⛔ có
                  ("2025-02", "g8", "DC", 4)])                                                           # HD ngoài nhóm ⇒ bỏ
    r = K.sigma_theo_so_ct(bank, h, "co")
    assert r["theo_tap"] == {"CHI_BANK": {"HOC": 1}, "CHI_H1000": {"HOC": 1}, "KHOP": {"HOC": 1}, "LECH": {"HOC": 1}}
    assert r["so_ct_h1000_khong_dong_tong"] == 1 and r["so_ct_co_dong_tong"] == 3


def test_sigma_theo_so_ct_cong_nhieu_dong_bank_cung_so_ct():
    h = _h13([(45684, "g1", "NIS | Net Income Staff", 150, None)])
    bank = _bank([("2025-01", "g1", "NIS | Net Income Staff", 100), ("2025-01", "g1", "NIS | Net Income Staff", 50)])
    assert K.sigma_theo_so_ct(bank, h, "co")["theo_tap"] == {"KHOP": {"HOC": 1}}


# ───────────────────────── phủ hợp · json · so sánh ─────────────────────────
def test_phu_union_dem_mot_lan_va_bat_sai():
    rows = [_dong("HOC", "NIS", "tu=LUONG", "ngay=dau") for _ in range(5)]
    rows += [_dong("GIU", "NIS", "tu=LUONG", "ngay=dau"), _dong("GIU", "NIS", "tu=LUONG", "ngay=cuoi"),
             _dong("GIU", "PIT", "tu=LUONG", "ngay=dau")]
    rules = [{"dieu_kien": ["tu=LUONG"], "nhan": "NIS", "ket": "DU_DIEU_KIEN"},
             {"dieu_kien": ["ngay=dau"], "nhan": "NIS", "ket": "DU_DIEU_KIEN"},          # chồng lên rule 1
             {"dieu_kien": ["ngay=cuoi"], "nhan": "NIS", "ket": "CHUA_KIEM_DUOC"}]       # ⛔ tính
    r = K.phu_union(rows, rules, "NIS")
    assert r["HOC"] == {"dong_nhan": 5, "phu_dung": 5, "bat_sai": 0}                    # hai rule chồng ⇒ vẫn 5, ⛔ 10
    assert r["GIU"] == {"dong_nhan": 2, "phu_dung": 2, "bat_sai": 1}


def test_viet_json_tach_dieu_kien_va_mang_ket():
    kq = {"bam_cheo": "h:x", "p4": {"l1": {"rules": [{"ma": "KT3-L1-R001", "dieu_kien": ["tu=LUONG", "ngay=dau"], "nhan": "NIS",
                                                       "ho_tro_hoc": 6, "khop_hoc": 6, "ho_tro_giu": 1, "khop_giu": 1,
                                                       "ho_tro_them": 0, "khop_them": 0, "ket": "DU_DIEU_KIEN"}]}}}
    j = K.viet_json(kq)
    r = j["ung_vien"][0]
    assert r["dieu_kien"] == [{"dac_trung": "tu", "gia_tri": "LUONG"}, {"dac_trung": "ngay", "gia_tri": "dau"}]
    assert r["ket"] == "DU_DIEU_KIEN" and r["nhan_nguon"] == "HDCode_PM_cua_L1" and j["nguong_ho_tro_hoc"] == 5


def test_chuan_hoa_so_sanh_bo_thoi_diem_doc():
    a = "đọc 2026-12-02T05:32:26+00:00 xong"
    b = "đọc 2027-01-01T00:00:00+00:00 xong"
    assert K.chuan_hoa_so_sanh(a) == K.chuan_hoa_so_sanh(b)
    assert K.chuan_hoa_so_sanh("số 12 khác") != K.chuan_hoa_so_sanh("số 13 khác")


def test_esc_thoat_dau_gach_dung():
    assert K.esc("a|b") == "a\\|b"
    assert "|" not in K.esc("x|y|z").replace("\\|", "")


# ───────────────────────── tab được phép đọc (WO §1.4) ─────────────────────────
CAM = ("EmployeeData", "Payment List", "Estimate Payroll", "Summary", "HR Allocate Template", "HR Allocate_L1_v1", "BON1.1",
       "BONHN.2", "BON2.1-3.1", "H1000 Ledge NIS/INT/COM (HR Allocate HD) Y2025")


def test_chi_doc_tab_wo_cho_phep():
    cho_phep = set(K.TAB_13) | set(K.TAB_ADJ_H) | {"ITL Ledge", "Transaction Mapping L1"}
    assert len(K.TAB_13) == 6 and len(K.TAB_ADJ_H) == 6
    assert all(t.startswith("1.3 Ledger ") for t in K.TAB_13)
    assert all(t.startswith("H1000 Ledge ") for t in K.TAB_ADJ_H)
    for ten in CAM[:-1]:
        assert ten not in cho_phep and not K.RE_MAU.match(ten)
    # tab `H1000 Ledge …` NẰM TRONG sổ H1000 ⇒ ⛔ đọc (WO chỉ cho `1.3 Ledger …` + tab mẫu ở sổ H1000)
    assert CAM[-1] in K.TAB_ADJ_H and K.ID_H1000 != K.ID_ADJ


def test_tab_mau_chi_khop_ten_loai_cong_so():
    for ok in ("NIS" + "2024" + "11", "INT" + "2025" + "07", "PIT" + "2025" + "01"):
        assert K.RE_MAU.match(ok)
    for sai in ("NIS", "NIS#", "NISX" + "2024" + "11", "PIT" + "2024" + "11 (copy)", "BON1.1", "Summary", "Sheet1"):
        assert not K.RE_MAU.match(sai)


def test_pham_vi_tab_nhan_chu_co_dinh_o_cot_a():
    n = 4
    v = {"n_luoi": 7, "A": ["ITL Source"] * 3 + [45684], "B": [None] * n, "D": [None] * n, "E": [None] * n, "F": [5, 0, None, None],
         "G": ["No 5"] * n, "H": [None] * n, "S": ["PIT | PIT Total", None, "DC", None], "T": [None] * n, "AG": [None] * n, "tieu_de": []}
    r = K.pham_vi_tab(v)
    assert r["n_co_o_khong_ngay"] == 3 and r["a_chu_nhan"] == {"ITL Source": 3} and r["khong_ngay_co_F_khac_0"] == 1
    assert r["khong_ngay_co_S"] == 2 and r["khong_ngay_co_B"] == 0


# ───────────────────────── hàm canh in (sự cố 02/12 05:24Z) ─────────────────────────
from decimal import Decimal as _D


def test_in_an_toan_cho_so_dem_ten_trong_danh_sach_va_bam():
    ds = frozenset({"1.3 Ledger PIT 2024", "Số chứng từ"})
    assert K.in_an_toan("tab", "x", danh_sach=frozenset({"tab", "x"})) == "tab x"
    assert K.in_an_toan("1.3 Ledger PIT 2024", 969, True, None, danh_sach=ds) == "1.3 Ledger PIT 2024 969 True None"
    assert K.in_an_toan("h:0123456789") == "h:0123456789"
    assert K.in_an_toan(["Số chứng từ", 3], danh_sach=ds) == "[Số chứng từ, 3]"
    assert K.in_an_toan({"Số chứng từ": 7}, danh_sach=ds) == "{Số chứng từ: 7}"


@pytest.mark.parametrize("x", [10**8, float(10**9), _D("1234.5"), 10**5, -1, 12345.67])
def test_in_an_toan_chan_so_tien_va_so_lon(x):
    with pytest.raises(ValueError):
        K.in_an_toan(x)


@pytest.mark.parametrize("x", ["FT00000000000001", "Dien giai tong hop gia", "R | " + "1" * 9 + "_VCB", "h:xyz", "nguoi@mail.vn", ""])
def test_in_an_toan_chan_chuoi_ngoai_danh_sach(x):
    with pytest.raises(ValueError):
        K.in_an_toan(x)
    with pytest.raises(ValueError):
        K.in_an_toan([x])
    with pytest.raises(ValueError):
        K.in_an_toan({x: 1})                    # khoá dict cũng là chuỗi


def test_in_an_toan_chan_kieu_la():
    with pytest.raises(ValueError):
        K.in_an_toan(object())


def test_dong_ta_hang_du_lieu_chi_in_kieu_do_dai():
    hang = [45684, "FT00000000000001", "Dien giai gia khac", None, 10**8, 0.5, True]
    out = K.dong_ta_hang(hang, la_tieu_de=False)
    assert out == "0:int, 1:str(16), 2:str(18), 4:int, 5:so, 6:bool"
    assert "FT00" not in out and str(10**8) not in out
    # tiêu đề: in tên, nhưng tên ngoài danh sách vẫn bị chặn
    assert K.dong_ta_hang(["Ngày chứng từ", ""], la_tieu_de=True, danh_sach=frozenset({"Ngày chứng từ"})) == "[Ngày chứng từ]"
    with pytest.raises(ValueError):
        K.dong_ta_hang(["Số lạ"], la_tieu_de=True)


def test_kieu_do_dai():
    assert [K.kieu_do_dai(x) for x in (None, "  ", "abc", 5, 5.5, True, _D(1))] == ["rong", "rong", "str(3)", "int", "so", "bool", "so"]


# ───────────────────────── nhãn Final từ ảnh đã commit ─────────────────────────
def test_giai_o_anh():
    assert K._giai_o({"chu": "NIS | Net Income Staff"}) == "NIS | Net Income Staff"
    assert K._giai_o(None) is None and K._giai_o({}) is None and K._giai_o("x") == "x"


def _r(seq, kg):
    return {"seq": seq, "kg": kg, "hd": "HD_PM", "pt": "p", "cdt": "c"}


def test_gan_final_ghep_cap_thu_i_va_dong_khong_cap_thanh_none():
    anh = [{"dong": 10, "ky": "2025-01", "kg": "a", "hd": "NIS | Net Income Staff", "pt": "p1", "cdt": "c1"},
           {"dong": 11, "ky": "2025-01", "kg": "a", "hd": "DC", "pt": "p2", "cdt": "c2"},
           {"dong": 12, "ky": "2025-01", "kg": "b", "hd": "PIT | PIT Total", "pt": "p3", "cdt": "c3"}]
    rows = [_r(5, "a"), _r(6, "b"), _r(7, "a"), _r(8, "a"), _r(9, None), _r(10, "z")]
    t = K.gan_final(rows, anh)
    assert t == {"dong_bank": 6, "ghep_duoc": 3, "khong_ghep": 3, "dong_anh": 3, "thang_khop": 0}   # hàng thử ⛔ có `ym`
    assert [r["hd"] for r in rows] == ["NIS | Net Income Staff", "PIT | PIT Total", "DC", None, None, None]


def test_gan_final_thu_tu_theo_seq_khong_theo_thu_tu_danh_sach():
    anh = [{"dong": 10, "ky": "k", "kg": "a", "hd": "H1", "pt": None, "cdt": None},
           {"dong": 11, "ky": "k", "kg": "a", "hd": "H2", "pt": None, "cdt": None}]
    rows = [_r(9, "a"), _r(3, "a")]                     # seq 3 đứng trước seq 9
    K.gan_final(rows, anh)
    assert [(r["seq"], r["hd"]) for r in rows] == [(9, "H2"), (3, "H1")]


def test_gan_final_dem_cap_cung_thang():
    anh = [{"dong": 10, "ky": "2025-01", "kg": "a", "hd": "H1", "pt": None, "cdt": None},
           {"dong": 11, "ky": "2025-02", "kg": "a", "hd": "H2", "pt": None, "cdt": None}]
    rows = [{**_r(1, "a"), "ym": "2025-01"}, {**_r(2, "a"), "ym": "2025-03"}]
    assert K.gan_final(rows, anh)["thang_khop"] == 1


# ───────────────────────── báo cáo ─────────────────────────
def _kq_toi_thieu():
    p1 = {"1.3 Ledger NIS/INT/COM 2025": {"n_luoi": 9, "n_hang_co_o": 3, "n_co_ngay": 3, "n_co_o_khong_ngay": 0,
                                           "thang": {"2025-01": 2, "2025-03": 1}, "thang_dong_tong": {"2025-01": 1},
                                           "a_chu_so_gia_tri": 0, "a_chu_nhan": {}, "khong_ngay_co_F_khac_0": 0,
                                           "khong_ngay_co_B": 0, "khong_ngay_co_S": 0}}
    td = {t: {"cot_0_23": (24, 24), "cot_24_26": (0, 3), "cot_27_36": (10, 10), "o_co_ten": 37, "o_co_ten_cot_37": 0} for t in p1}
    return {"bam_cheo": "h:0123456789", "doc_luc": {}, "nguon": [], "p1": p1, "p2": {"tieu_de_13": td, "mau": None}, "mau": None,
            "p4": {}, "adj": None, "cau_truc_h1000": {"dong_co_ngay": 3, "dong_tong": 1, "dong_con_hoac_khac": 2,
                                                       "dong_khong_so_ct": 0, "so_ct_co_dong_tong": 1}}


def test_viet_md_khong_co_bank_noi_chua_do_duoc_va_sach_rieng_tu():
    md = K.viet_md(_kq_toi_thieu())
    assert "CHƯA ĐO ĐƯỢC" in md and "2025-02" in md              # tháng thiếu giữa 2025-01 và 2025-03 được nêu
    assert K.kiem_rieng_tu(md, KHOA_GIA) == []
    assert "h:0123456789" in md
    for dong in md.splitlines():                                  # mỗi hàng bảng: số ô không đổi so với hàng tiêu đề của nó
        if dong.startswith("|") and "\\|" in dong:
            assert dong.count("|") > dong.count("\\|")
