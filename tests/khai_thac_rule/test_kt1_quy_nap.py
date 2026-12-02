# -*- coding: utf-8 -*-
"""KT1 · bài thử QC-1 (`CHƯA KIỂM ĐƯỢC` khi `ho_tro_giu = 0`) · QUY NẠP rule trên bảng nhỏ BIẾT TRƯỚC đáp án (§5.5) ·
GHÉP tiền RA (§5.6). Dữ liệu TỔNG HỢP."""
from __future__ import annotations

import pytest

from tests.khai_thac_rule._nap_kt1 import nap

M = nap()


# ───────────── QC-1 ─────────────
@pytest.mark.parametrize("hh,kh,hg,kg,mong", [
    (5, 5, 3, 3, "DU_DIEU_KIEN"),
    (5, 5, 1, 1, "DU_DIEU_KIEN"),
    (5, 5, 0, 0, "CHUA_KIEM_DUOC"),          # Đ3 — tập giữ riêng rỗng ⇒ ⛔ coi là đạt
    (9, 9, 4, 3, "TRUOT"),                   # 75% ở giữ riêng
    (4, 4, 4, 4, "TRUOT"),                   # hỗ trợ học dưới ngưỡng 5
    (6, 5, 3, 3, "TRUOT"),                   # khớp học < hỗ trợ học
    (0, 0, 0, 0, "TRUOT"),
])
def test_ket_qua_ung_vien_qc1(hh, kh, hg, kg, mong):
    assert M.ket_qua_ung_vien(hh, kh, hg, kg) == mong


def test_ket_qua_ung_vien_nguong_tuy_chinh():
    assert M.ket_qua_ung_vien(3, 3, 2, 2, nguong=3) == "DU_DIEU_KIEN"
    assert M.ket_qua_ung_vien(3, 3, 2, 2, nguong=5) == "TRUOT"


# ───────────── quy nạp ─────────────
def _dong(tap, nhan, *items):
    return {"tap": tap, "items": frozenset(items), "nhan": {"hd": nhan}}


def _bang_nho():
    """Đáp án biết trước (ngưỡng 5):
    R-A  token=AAA              ⇒ H1   — HỌC 6 · GIỮ 3 đều H1                       ⇒ DU_DIEU_KIEN
    R-B  chieu=NO ∧ tien_te=USD ⇒ H2   — HỌC 6 · GIỮ 0                              ⇒ CHUA_KIEM_DUOC
    R-C  tk=T1 ∧ dang_so=D1     ⇒ H3   — HỌC 5, mỗi đặc trưng ĐƠN lẫn nhãn khác     ⇒ cần cặp
    R-D  token=DDD              ⇒ H4   — HỌC 6 nhưng GIỮ 4 dòng, 1 dòng nhãn khác   ⇒ TRUOT
    NHIỄU token=NNN: HỌC 6 dòng nhãn lẫn H5/H6 — ⛔ thành rule
    R-E  token=EEE              ⇒ H7   — chỉ 4 dòng HỌC (< 5)                       ⇒ ⛔ thành rule
    """
    r = []
    r += [_dong("HOC", "H1", ("token", "AAA"), ("tk", f"t{i}")) for i in range(6)]
    r += [_dong("GIU", "H1", ("token", "AAA"), ("chieu", "NO")) for _ in range(3)]
    r += [_dong("HOC", "H2", ("chieu", "NO"), ("tien_te", "USD"), ("token", f"u{i}")) for i in range(6)]
    # H3 chỉ khi (T1 ∧ D1); T1 một mình và D1 một mình đều xuất hiện với nhãn khác
    r += [_dong("HOC", "H3", ("tk", "T1"), ("dang_so", "D1"), ("token", f"v{i}")) for i in range(5)]
    r += [_dong("HOC", "H8", ("tk", "T1"), ("dang_so", "D2"), ("token", f"w{i}")) for i in range(5)]
    r += [_dong("HOC", "H9", ("tk", "T2"), ("dang_so", "D1"), ("tien_te", "USD"), ("token", f"x{i}")) for i in range(5)]
    r += [_dong("GIU", "H3", ("tk", "T1"), ("dang_so", "D1")) for _ in range(2)]
    r += [_dong("HOC", "H4", ("token", "DDD"), ("chieu", "NO"), ("tien_te", f"c{i}")) for i in range(6)]
    r += [_dong("GIU", "H4", ("token", "DDD")) for _ in range(3)] + [_dong("GIU", "H0", ("token", "DDD"))]
    r += [_dong("HOC", "H5" if i % 2 else "H6", ("token", "NNN"), ("tien_te", f"n{i}")) for i in range(6)]
    r += [_dong("HOC", "H7", ("token", "EEE"), ("tien_te", f"e{i}")) for i in range(4)]
    return r


def _tim(rules, dk, nhan=None):
    return [x for x in rules if sorted(map(tuple, x["dieu_kien"])) == sorted(dk) and (nhan is None or x["nhan"] == nhan)]


def test_quy_nap_tim_dung_rule_don_cap_ba_va_phan_loai():
    rules = M.quy_nap(_bang_nho(), "hd", nguong=5, do_sau=3)
    a = _tim(rules, [("token", "AAA")], "H1")
    assert len(a) == 1
    assert (a[0]["ho_tro_hoc"], a[0]["khop_hoc"], a[0]["ho_tro_giu"], a[0]["khop_giu"]) == (6, 6, 3, 3)
    assert a[0]["ket"] == "DU_DIEU_KIEN"
    b = _tim(rules, [("chieu", "NO"), ("tien_te", "USD")], "H2")
    assert len(b) == 1 and b[0]["ho_tro_giu"] == 0 and b[0]["ket"] == "CHUA_KIEM_DUOC"
    c = _tim(rules, [("dang_so", "D1"), ("tk", "T1")], "H3")
    assert len(c) == 1 and c[0]["ho_tro_hoc"] == 5 and c[0]["ket"] == "DU_DIEU_KIEN"
    d = _tim(rules, [("token", "DDD")], "H4")
    assert len(d) == 1 and (d[0]["ho_tro_giu"], d[0]["khop_giu"]) == (4, 3) and d[0]["ket"] == "TRUOT"
    # ⛔ không thành rule: nhiễu lẫn nhãn; hỗ trợ 4 < 5; đặc trưng đơn T1 / D1 lẫn nhãn
    assert not _tim(rules, [("token", "NNN")]) and not _tim(rules, [("token", "EEE")])
    assert not _tim(rules, [("tk", "T1")]) and not _tim(rules, [("dang_so", "D1")])


def test_quy_nap_chi_hoc_tren_tap_hoc_va_bo_nhan_none():
    r = [_dong("HOC", "H1", ("token", "ZZZ"))] * 5 + [_dong("GIU", "H1", ("token", "ZZZ"))] * 9
    r = [dict(x, items=x["items"]) for x in r]
    r.append({"tap": "HOC", "items": frozenset({("token", "ZZZ")}), "nhan": {"hd": None}})   # nhãn mặc định/rỗng ⇒ ⛔ học
    rules = M.quy_nap(r, "hd", nguong=5)
    z = _tim(rules, [("token", "ZZZ")], "H1")
    assert len(z) == 1 and z[0]["ho_tro_hoc"] == 5 and z[0]["ho_tro_giu"] == 9
    # tập GIỮ chỉ để ĐO — nếu chỉ có GIỮ (HỌC trống) thì ⛔ có rule nào
    assert M.quy_nap([_dong("GIU", "H1", ("token", "ZZZ"))] * 8, "hd", nguong=5) == []


def test_quy_nap_toi_da_ba_dac_trung_va_moi_dac_trung_mot_lan():
    items = (("tk", "T"), ("tien_te", "U"), ("chieu", "CO"), ("dang_so", "D"), ("ngay_trong_thang", "DAU"))
    r = [_dong("HOC", "H1", *items)] * 5 + [_dong("HOC", "H2", *items[:4], ("ngay_trong_thang", "CUOI"))] * 5
    rules = M.quy_nap(r, "hd", nguong=5, do_sau=3)
    assert rules, "phải có rule tách được H1 ↔ H2 (ngày DAU ↔ CUOI)"
    for x in rules:
        feats = [k for k, _ in x["dieu_kien"]]
        assert 1 <= len(feats) <= 3 and len(set(feats)) == len(feats)
    assert all(x["dieu_kien"] and ("ngay_trong_thang", "DAU") in map(tuple, x["dieu_kien"]) for x in _tim_nhan(rules, "H1"))


def _tim_nhan(rules, nhan):
    return [x for x in rules if x["nhan"] == nhan]


def test_quy_nap_tham_lam_khong_chon_rule_thua_va_xac_dinh():
    # hai rule cùng phủ đúng một tập dòng ⇒ chỉ MỘT được chọn (phủ tham lam); chạy hai lần ra CÙNG kết quả
    r = [_dong("HOC", "H1", ("token", "AAA"), ("token", "BBB"), ("tien_te", f"c{i}")) for i in range(6)]
    r += [_dong("HOC", "H2", ("token", f"y{i}"), ("tien_te", "USD")) for i in range(6)]
    k1 = M.quy_nap(r, "hd", nguong=5)
    k2 = M.quy_nap(r, "hd", nguong=5)
    assert k1 == k2
    h1 = _tim_nhan(k1, "H1")
    assert len(h1) == 1 and h1[0]["ho_tro_hoc"] == 6


def test_phu_gom_do_phu_giu_theo_rule_du_dieu_kien():
    rules = M.quy_nap(_bang_nho(), "hd", nguong=5, do_sau=3)
    gom = M.do_phu(rules, [x for x in _bang_nho() if x["tap"] == "GIU"], "hd")
    # GIỮ có 3 (H1) + 2 (H3) + 4 (H4 ∪ H0) = 9 dòng; rule DU_DIEU_KIEN phủ H1 (3) + H3 (2) = 5, đúng 5
    assert gom["so_dong"] == 9
    assert gom["phu"] == 5 and gom["dung"] == 5 and gom["con_lai"] == 4


# ───────────── §5.6 ghép tiền RA ─────────────
def _bank(cur, tien, ngay, hd, cdt1, tap="HOC"):
    return {"cur": cur, "tien": tien, "ngay": ngay, "final_hd": hd, "final_cdt1": cdt1, "tap": tap}


def _pm(cur, tien, ngay, hd, cdt1):
    return {"cur": cur, "tien": tien, "ngay": ngay, "hd": hd, "cdt1": cdt1}


def test_ghep_tien_ra_dem_0_1_nhieu_va_khop_nhan():
    pm = [_pm("VND", 100, 1000, "H1", "C1"), _pm("VND", 100, 1020, "H2", "C2"), _pm("USD", 100, 1000, "H1", "C1"),
          _pm("VND", 777, 2000, "H3", "C3"), _pm("VND", 555, 3000, "H4", "C4")]
    bank = [
        _bank("VND", 100, 1001, "H1", "C1"),                # 1 ứng viên ở ±7 (PM 1000; PM 1020 xa) ⇒ khớp
        _bank("VND", 100, 1010, "H9", "C9"),                # ±7: PM 1000 (10) ✗, 1020 (10) ✗ ⇒ 0; ±15…
        _bank("VND", 777, 2005, "H3", "C0"),                # 1 ứng viên, HD khớp · CDT1 lệch
        _bank("VND", 555, 3000, "H4", "C4", tap="GIU"),     # 1 ứng viên, khớp (GIỮ)
        _bank("VND", 42, 5000, "H1", "C1", tap="GIU"),      # 0 ứng viên
        _bank("VND", 100, 1010, "H2", "C2", tap="GIU"),
    ]
    r0 = M.ghep_tien_ra(bank, pm, 0)
    assert r0["HOC"]["so_dong"] == 3 and r0["GIU"]["so_dong"] == 3
    # dung sai 0: chỉ dòng 555 (ngày bằng) có đúng 1 ứng viên
    assert (r0["GIU"]["0"], r0["GIU"]["1"], r0["GIU"]["nhieu"]) == (2, 1, 0)
    assert r0["GIU"]["khop_hd"] == 1 and r0["GIU"]["khop_cdt1"] == 1
    r7 = M.ghep_tien_ra(bank, pm, 7)
    assert (r7["HOC"]["0"], r7["HOC"]["1"], r7["HOC"]["nhieu"]) == (1, 2, 0)
    assert r7["HOC"]["khop_hd"] == 2 and r7["HOC"]["khop_cdt1"] == 1         # 100→H1/C1 khớp · 777→H3 khớp, C3≠C0
    r30 = M.ghep_tien_ra(bank, pm, 30)
    assert (r30["HOC"]["0"], r30["HOC"]["1"], r30["HOC"]["nhieu"]) == (0, 1, 2)   # 100 có hai PM VND cùng tiền ở ±30
    assert r30["GIU"]["nhieu"] == 1


def test_ghep_tien_ra_khong_ghep_khac_tien_te_va_mau_so_so_dung():
    pm = [_pm("USD", 100, 1000, "H1", "C1")]
    r = M.ghep_tien_ra([_bank("VND", 100, 1000, "H1", "C1")], pm, 7)
    assert r["HOC"]["so_dong"] == 1 and r["HOC"]["0"] == 1 and r["HOC"]["1"] == 0
    assert r["HOC"]["0"] + r["HOC"]["1"] + r["HOC"]["nhieu"] == r["HOC"]["so_dong"]
    assert M.ghep_tien_ra([], pm, 7)["HOC"]["so_dong"] == 0                  # tập rỗng là KẾT QUẢ (Đ3)


def test_ghep_tien_ra_so_theo_ngay_khong_theo_gio():
    pm = [_pm("VND", 100, 1000.9, "H1", "C1")]                 # Timestamp PM mang phần giờ
    r = M.ghep_tien_ra([_bank("VND", 100, 1000, "H1", "C1")], pm, 0)
    assert r["HOC"]["1"] == 1 and r["HOC"]["0"] == 0           # cùng NGÀY ⇒ dung sai 0 vẫn ra ứng viên
    r1 = M.ghep_tien_ra([_bank("VND", 100, 999, "H1", "C1")], pm, 0)
    assert r1["HOC"]["0"] == 1
    r2 = M.ghep_tien_ra([_bank("VND", 100, 1000.4, "H1", "C1")], pm, 0)     # bank cũng có thể mang giờ
    assert r2["HOC"]["1"] == 1


def test_do_rule_dem_ca_dong_final_mac_dinh_o_giu():
    r = [_dong("HOC", "H1", ("token", "AAA")) for _ in range(5)]
    r += [_dong("GIU", "H1", ("token", "AAA")) for _ in range(2)]
    r += [{"tap": "GIU", "items": frozenset({("token", "AAA")}), "nhan": {"hd": None}}]      # Final mặc định ⇒ nhãn None
    k = _tim(M.quy_nap(r, "hd", nguong=5), [("token", "AAA")], "H1")[0]
    assert (k["ho_tro_giu"], k["khop_giu"], k["ho_tro_giu_tat_ca"]) == (2, 2, 3)
    assert k["ket"] == "DU_DIEU_KIEN"                           # theo WO: dòng mặc định LOẠI ⇒ vẫn đạt; cột nghiêm tách riêng
