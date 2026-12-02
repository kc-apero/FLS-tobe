# -*- coding: utf-8 -*-
"""`WO-449` làn 4A3 · A3-01 — `fls.repo.luat_repo`: kho rule CHỈ-THÊM trên `fls_cau_hinh_ban`, bảng `IX.LUAT:<khối>`.

⭐ Mọi bài dùng rule BỊA (mã `T-…`, nhãn bịa, băm bịa) — ⛔ giá trị thật. Mẫu số khai trước ở mỗi bài đo `0` (Đ3).
⭐ Mỗi bài khoá MỘT luật của A3-01 / C-03 (chỉ-thêm) / A3-06 (nút Duyệt chỉ cho rule đủ điều kiện) — xem tên bài.
"""
from __future__ import annotations

import copy
import uuid

import psycopg
import pytest

from fls.agent import hop_dong_4a as H
from fls.db.kho import dsn_test
from fls.repo import luat_repo as LR

pytestmark = pytest.mark.pg


@pytest.fixture()
def c():
    with psycopg.connect(dsn_test(), autocommit=True) as x:
        yield x


def _ma() -> str:
    """Mã rule bịa, DUY NHẤT mỗi lần gọi — kho thử dùng chung giữa các bài, ⛔ xoá được (chỉ-thêm)."""
    return "T-" + uuid.uuid4().hex[:10]


def _luat(ma: str | None = None, khoi: str = "hd", **sua) -> dict:
    r = {"ma": _ma() if ma is None else ma, "phien_ban": 1, "khoi": khoi,
         "dieu_kien": [{"dac_trung": "chieu", "gia_tri": "NO"}, {"dac_trung": "token", "gia_tri": "h:0123456789"}],
         "nhan": "NHAN-BIA", "ho_tro_hoc": 12, "khop_hoc": 12, "ho_tro_giu": 3, "khop_giu": 3,
         "ho_tro_them": 4, "khop_them": 4, "ket": "DU_DIEU_KIEN", "trang_thai": "DE_XUAT", "nguon": "KT1",
         "nguoi_duyet": None, "luc": None}
    r.update(sua)
    return r


def _bang(khoi: str) -> str:
    return H.TIEN_TO_BANG_LUAT + khoi


def _so_ban(c, khoi: str) -> int:
    return c.execute("SELECT count(*) FROM fls_cau_hinh_ban WHERE bang = %s", (_bang(khoi),)).fetchone()[0]


# ── hợp đồng với `hop_dong_4a` ────────────────────────────────────────────────────────────────────────────────────
def test_khoi_luat_gom_7_khoi_hop_dong_cong_plt_h1000():
    assert LR.KHOI_LUAT[:7] == H.KHOI_4A and LR.KHOI_LUAT[7:] == ("plt", "h1000") and len(LR.KHOI_LUAT) == 9


def test_tien_to_bang_la_cua_hop_dong():
    assert LR.TIEN_TO_BANG == H.TIEN_TO_BANG_LUAT == "IX.LUAT:"


# ── luu_luat ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_luu_luat_ghi_vao_bang_IX_LUAT_theo_khoi_va_doc_lai_dung(c):
    r = _luat()
    n0 = _so_ban(c, "hd")
    assert LR.luu_luat(c, [r], actor="a3.nap") == {"moi": 1, "bo_qua": 0}
    assert _so_ban(c, "hd") == n0 + 1                                    # MỘT phiên bản mới ở bảng của khối
    got = {x["ma"]: x for x in LR.doc_luat(c, khoi="hd")}
    assert r["ma"] in got
    g = got[r["ma"]]
    assert g["khoi"] == "hd" and g["trang_thai"] == "DE_XUAT" and g["nhan"] == "NHAN-BIA"
    assert g["dieu_kien"] == r["dieu_kien"] and g["phien_ban"] == 1
    assert set(H.KHOA_LUAT) <= set(g)                                    # đủ 16 khoá hợp đồng
    assert g["luc"] is not None                                          # `luc` do MÁY đặt (ghi vào kho), ⛔ người gọi


def test_luu_luat_luc_do_may_dat_khong_nhan_tu_nguoi_goi(c):
    r = _luat(luc="1999-01-01T00:00:00")
    LR.luu_luat(c, [r], actor="a3.nap")
    g = next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])
    assert not str(g["luc"]).startswith("1999")


def test_ban_luu_trong_kho_KHONG_mang_luc_cua_nguoi_goi(c):
    """Đọc thẳng `fls_cau_hinh_dong`: `luc` ⛔ nằm trong JSON lưu (nó là cột của `fls_cau_hinh_ban`, do máy đặt)."""
    r = _luat(luc="1999-01-01T00:00:00")
    LR.luu_luat(c, [r], actor="a3.nap")
    gt = c.execute("SELECT d.gia_tri FROM fls_cau_hinh_dong d JOIN fls_cau_hinh_ban b ON b.ban_id = d.ban_id "
                   "WHERE b.bang = %s AND d.khoa = %s", (_bang("hd"), r["ma"])).fetchone()[0]
    assert "luc" not in gt and gt["ma"] == r["ma"]


def test_luu_luat_chia_theo_khoi_moi_khoi_mot_bang(c):
    a, b = _luat(khoi="hd"), _luat(khoi="plt", nguon="KT2")
    na, nb = _so_ban(c, "hd"), _so_ban(c, "plt")
    LR.luu_luat(c, [a, b], actor="a3.nap")
    assert (_so_ban(c, "hd"), _so_ban(c, "plt")) == (na + 1, nb + 1)
    assert a["ma"] in {x["ma"] for x in LR.doc_luat(c, khoi="hd")} and a["ma"] not in {x["ma"] for x in LR.doc_luat(c, khoi="plt")}


def test_luu_luat_nap_lai_cung_noi_dung_bo_qua_khong_them_phien_ban(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    n = _so_ban(c, "hd")
    assert LR.luu_luat(c, [r], actor="a3.nap") == {"moi": 0, "bo_qua": 1}
    assert _so_ban(c, "hd") == n


def test_nap_lai_KHONG_ha_rule_da_duyet_ve_DE_XUAT(c):
    """Nạp lại rule đã `DA_DUYET` (cùng điều kiện · nhãn) ⇒ bỏ qua, ⛔ ghi đè trạng thái duyệt của người."""
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    LR.duyet(c, r["ma"], "ke.toan")
    assert LR.luu_luat(c, [r], actor="a3.nap") == {"moi": 0, "bo_qua": 1}
    assert next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])["trang_thai"] == "DA_DUYET"


def test_luu_luat_cung_ma_khac_dieu_kien_LuatLa(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    r2 = copy.deepcopy(r)
    r2["dieu_kien"] = [{"dac_trung": "chieu", "gia_tri": "CO"}]
    n = _so_ban(c, "hd")
    with pytest.raises(LR.LuatLa, match="điều kiện"):
        LR.luu_luat(c, [r2], actor="a3.nap")
    assert _so_ban(c, "hd") == n


@pytest.mark.parametrize("sua,khop", [
    ({"khoi": "khoi_la"}, "khoi"),
    ({"trang_thai": "DA_DUYET"}, "DE_XUAT"),               # nạp mới chỉ ở DE_XUAT; duyệt là việc của người (`duyet`)
    ({"trang_thai": "XYZ"}, "trang_thai"),
    ({"dieu_kien": []}, "dieu_kien"),
    ({"dieu_kien": "x"}, "dieu_kien"),
    ({"dieu_kien": [{"dac_trung": "chieu"}]}, "dieu_kien"),
    ({"nhan": ""}, "nhan"),
    ({"ho_tro_hoc": -1}, "ho_tro_hoc"),
    ({"khop_hoc": 99}, "khop_hoc"),                        # khớp > hỗ trợ ⇒ số đo vô nghĩa
    ({"ho_tro_giu": "3"}, "ho_tro_giu"),
    ({"ket": "TUY_Y"}, "ket"),
    ({"ma": ""}, "ma"),
    ({"nguon": ""}, "nguon"),
])
def test_luu_luat_rule_hong_LuatLa_va_khong_ghi_gi(c, sua, khop):
    r = _luat(**sua)
    n = _so_ban(c, "hd")
    with pytest.raises(LR.LuatLa, match=khop):
        LR.luu_luat(c, [r], actor="a3.nap")
    assert _so_ban(c, "hd") == n


def test_luu_luat_thieu_khoa_hop_dong_LuatLa(c):
    r = _luat()
    del r["ho_tro_giu"]
    with pytest.raises(LR.LuatLa, match="ho_tro_giu"):
        LR.luu_luat(c, [r], actor="a3.nap")


def test_luu_luat_thieu_actor_LuatLa(c):
    with pytest.raises(LR.LuatLa, match="actor"):
        LR.luu_luat(c, [_luat()], actor=" ")


def test_luu_luat_cung_ma_hai_lan_trong_mot_lo_LuatLa(c):
    r = _luat()
    with pytest.raises(LR.LuatLa, match="trùng"):
        LR.luu_luat(c, [r, copy.deepcopy(r)], actor="a3.nap")


def test_luu_luat_mot_rule_hong_thi_ca_lo_khong_ghi(c):
    """Đủ cả cụm hoặc ⛔ ghi gì (cùng luật ⓑ của `cau_hinh_repo`): rule thứ hai hỏng ⇒ rule thứ nhất cũng ⛔ vào kho."""
    tot, hong = _luat(), _luat(khoi="plt", ho_tro_hoc=-5)
    n = _so_ban(c, "hd")
    with pytest.raises(LR.LuatLa):
        LR.luu_luat(c, [tot, hong], actor="a3.nap")
    assert _so_ban(c, "hd") == n and tot["ma"] not in {x["ma"] for x in LR.doc_luat(c, khoi="hd")}


# ── duyet / tu_choi / ha — chỉ-thêm, bản MỚI NHẤT quyết định ─────────────────────────────────────────────────────
def test_duyet_rule_du_dieu_kien_them_ban_moi_DA_DUYET_ghi_nguoi_duyet(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    n = _so_ban(c, "hd")
    LR.duyet(c, r["ma"], "ke.toan.truong")
    assert _so_ban(c, "hd") == n + 1                                       # chỉ-THÊM: bản cũ còn, bản mới đến sau
    g = next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])
    assert g["trang_thai"] == "DA_DUYET" and g["nguoi_duyet"] == "ke.toan.truong" and g["luc"] is not None


@pytest.mark.parametrize("sua,vi_sao", [
    ({"ho_tro_hoc": 4, "khop_hoc": 4}, "ngưỡng HỌC 5"),
    ({"khop_hoc": 11}, "HỌC chưa 100%"),
    ({"ho_tro_giu": 0, "khop_giu": 0}, "GIỮ = 0 ⇒ CHƯA KIỂM ĐƯỢC (Đ3), ⛔ coi là đạt"),
    ({"khop_giu": 2}, "GIỮ chưa 100%"),
])
def test_duyet_rule_chua_du_dieu_kien_KhongDuDieuKien_va_trang_thai_giu_nguyen(c, sua, vi_sao):
    r = _luat(**sua)
    LR.luu_luat(c, [r], actor="a3.nap")
    n = _so_ban(c, "hd")
    with pytest.raises(LR.KhongDuDieuKien):
        LR.duyet(c, r["ma"], "ke.toan.truong")
    assert _so_ban(c, "hd") == n, vi_sao
    assert next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])["trang_thai"] == "DE_XUAT"


def test_du_dieu_kien_dung_SO_DO_khong_tin_nhan_ket(c):
    """`ket = DU_DIEU_KIEN` mà số đo ⛔ đạt (hoặc ngược lại) — kho tin SỐ, ⛔ tin nhãn của công cụ khai thác."""
    assert LR.du_dieu_kien(_luat(ket="DU_DIEU_KIEN", ho_tro_giu=0, khop_giu=0)) is False
    assert LR.du_dieu_kien(_luat(ket="TRUOT")) is True
    assert LR.du_dieu_kien(_luat(ho_tro_hoc=5, khop_hoc=5, ho_tro_giu=1, khop_giu=1)) is True
    assert LR.du_dieu_kien(_luat(ho_tro_hoc=4, khop_hoc=4)) is False       # sát ngưỡng dưới (5 là đạt, 4 ⛔)


def test_duyet_ma_la_KhongCoLuat(c):
    with pytest.raises(LR.KhongCoLuat):
        LR.duyet(c, "T-khong-co-" + uuid.uuid4().hex[:6], "ke.toan")


def test_duyet_thieu_actor_LuatLa(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    with pytest.raises(LR.LuatLa, match="actor"):
        LR.duyet(c, r["ma"], "")


def test_duyet_lai_rule_da_duyet_LuatLa_khong_them_ban(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    LR.duyet(c, r["ma"], "ke.toan")
    n = _so_ban(c, "hd")
    with pytest.raises(LR.LuatLa, match="DA_DUYET"):
        LR.duyet(c, r["ma"], "ke.toan")
    assert _so_ban(c, "hd") == n


def test_tu_choi_tu_DE_XUAT_va_thu_hoi_tu_DA_DUYET(c):
    r1, r2 = _luat(), _luat()
    LR.luu_luat(c, [r1, r2], actor="a3.nap")
    LR.tu_choi(c, r1["ma"], "ke.toan")
    LR.duyet(c, r2["ma"], "ke.toan")
    LR.tu_choi(c, r2["ma"], "ke.toan.truong")                              # một TU_CHOI đến SAU DA_DUYET thu hồi nó
    got = {x["ma"]: x for x in LR.doc_luat(c, khoi="hd")}
    assert got[r1["ma"]]["trang_thai"] == "TU_CHOI" and got[r2["ma"]]["trang_thai"] == "TU_CHOI"
    assert got[r2["ma"]]["nguoi_duyet"] == "ke.toan.truong"


def test_tu_choi_roi_duyet_duoc_lai_khi_du_dieu_kien(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    LR.tu_choi(c, r["ma"], "ke.toan")
    LR.duyet(c, r["ma"], "ke.toan.truong")
    assert next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])["trang_thai"] == "DA_DUYET"


def test_ha_rule_da_duyet_ve_DE_XUAT_ghi_ly_do_va_actor(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    LR.duyet(c, r["ma"], "ke.toan")
    n = _so_ban(c, "hd")
    LR.ha(c, r["ma"], "đo lại tháng 12: sai 2/40 ô", actor="a3.do_lai")
    assert _so_ban(c, "hd") == n + 1
    g = next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])
    assert g["trang_thai"] == "DE_XUAT" and g["ly_do_ha"] == "đo lại tháng 12: sai 2/40 ô" and g["nguoi_duyet"] is None


def test_ha_rule_khong_phai_DA_DUYET_LuatLa(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    with pytest.raises(LR.LuatLa, match="DA_DUYET"):
        LR.ha(c, r["ma"], "x", actor="a3.do_lai")


def test_ha_thieu_ly_do_LuatLa(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    LR.duyet(c, r["ma"], "ke.toan")
    with pytest.raises(LR.LuatLa, match="ly_do"):
        LR.ha(c, r["ma"], "  ", actor="a3.do_lai")


def test_phien_ban_rule_tang_qua_moi_lan_doi_trang_thai(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    LR.duyet(c, r["ma"], "ke.toan")
    LR.ha(c, r["ma"], "lý do", actor="a3.do_lai")
    g = next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])
    assert g["phien_ban"] == 3                                              # nạp 1 → duyệt 2 → hạ 3 (mỗi bản ghi = một phiên bản rule)


# ── doc_luat · lọc ────────────────────────────────────────────────────────────────────────────────────────────────
def test_doc_luat_loc_theo_trang_thai_va_khoi_MAU_SO_KHAC_0(c):
    a, b = _luat(), _luat()
    LR.luu_luat(c, [a, b], actor="a3.nap")
    LR.duyet(c, a["ma"], "ke.toan")
    da = {x["ma"] for x in LR.doc_luat(c, khoi="hd", trang_thai="DA_DUYET")}
    de = {x["ma"] for x in LR.doc_luat(c, khoi="hd", trang_thai="DE_XUAT")}
    assert a["ma"] in da and b["ma"] not in da                              # mẫu số: tập DA_DUYET ⛔ rỗng (Đ3)
    assert b["ma"] in de and a["ma"] not in de


def test_doc_luat_khong_loc_khoi_gom_moi_khoi_va_xep_theo_ma(c):
    a, b = _luat(khoi="hd"), _luat(khoi="h1000", nguon="KT3")
    LR.luu_luat(c, [a, b], actor="a3.nap")
    ma = [x["ma"] for x in LR.doc_luat(c)]
    assert a["ma"] in ma and b["ma"] in ma and ma == sorted(ma)


def test_doc_luat_khoi_la_LuatLa_trang_thai_la_LuatLa(c):
    with pytest.raises(LR.LuatLa, match="khoi"):
        LR.doc_luat(c, khoi="khoi_la")
    with pytest.raises(LR.LuatLa, match="trang_thai"):
        LR.doc_luat(c, trang_thai="XYZ")


def test_doc_luat_khong_tra_hai_ban_cua_cung_mot_ma(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    LR.duyet(c, r["ma"], "ke.toan")
    assert [x["ma"] for x in LR.doc_luat(c, khoi="hd")].count(r["ma"]) == 1


def test_kho_chan_sua_ban_cu(c):
    """Trigger `0027`: UPDATE bảng phiên bản bị chặn — lớp thứ hai dưới `luat_repo`."""
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    with pytest.raises(psycopg.Error):
        c.execute("UPDATE fls_cau_hinh_ban SET actor = 'x' WHERE bang = %s", (_bang("hd"),))


def test_bang_la_ngoai_danh_muc_khoi_cau_hinh_repo_tu_choi(c):
    from fls.repo import cau_hinh_repo as chc
    with pytest.raises(chc.BangLa):
        chc.nap(c, "IX.LUAT:khong-phai-khoi!", [("k", {})], nguon="t", actor="x")


# ── 4A3-R1-01 · `bam_kiem` đi cùng rule băm ────────────────────────────────────────────────────────────────────────
def test_luu_luat_mang_bam_kiem_va_doc_lai_dung_qua_duyet(c):
    r = _luat(bam_kiem="h:0a1b2c3d4e")
    assert LR.luu_luat(c, [r], actor="a3.nap") == {"moi": 1, "bo_qua": 0}
    assert next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])["bam_kiem"] == "h:0a1b2c3d4e"
    LR.duyet(c, r["ma"], actor="ke.toan")                       # bản MỚI (DA_DUYET) dựng từ bản cũ ⇒ ⛔ làm rơi `bam_kiem`
    assert next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])["bam_kiem"] == "h:0a1b2c3d4e"


@pytest.mark.parametrize("xau", ["", "h:0a1b2c3d4", "h:0A1B2C3D4E", "0a1b2c3d4e", "h:0a1b2c3d4eff", 12, None])
def test_bam_kiem_sai_dang_bi_tu_choi_va_khong_chep_gia_tri(c, xau):
    with pytest.raises(LR.LuatLa) as e:
        LR.luu_luat(c, [_luat(bam_kiem=xau)], actor="a3.nap")
    assert "bam_kiem" in str(e.value) and "h:0a1b2c3d4" not in str(e.value) and "0A1B2C3D4E" not in str(e.value)


def test_rule_khong_mang_bam_kiem_van_hop_le(c):
    r = _luat()
    assert "bam_kiem" not in r and LR.kiem_luat(r) == []
