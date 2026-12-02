# -*- coding: utf-8 -*-
"""`WO-449` 4A3 · A3-05 — `luat_repo.ghi_quyet / doc_quyet`: quyết định Nhận · Sửa · Bỏ của NGƯỜI = bản ghi CHỈ-THÊM ("ca học", R3.6).

⭐ Kho: `fls_cau_hinh_ban` bảng `IX.CAHOC:<yyyymm>` (GIẢ ĐỊNH 4A3 — kho config có sẵn, ⛔ bảng mới). Khoá `<khoa_ghep>|<khối>`; bản MỚI NHẤT của khoá quyết định.
⭐ Mọi giá trị BỊA (`khoa-bia-…`, nhãn bịa). Kỳ bịa năm ≥ 3000 — ⛔ trùng kỳ thật.
"""
from __future__ import annotations

import uuid

import psycopg
import pytest

from fls.db.kho import dsn_test
from fls.repo import luat_repo as LR

pytestmark = pytest.mark.pg


@pytest.fixture()
def c():
    with psycopg.connect(dsn_test(), autocommit=True) as x:
        yield x


def _ky() -> str:
    """Kỳ bịa DUY NHẤT mỗi lần (kho thử chỉ-thêm, dùng chung giữa các bài) — năm 3000–9999 ⇒ ⛔ trùng kỳ thật, va chạm ≈ 1/72.000."""
    n = uuid.uuid4().int
    return f"{3000 + n % 7000}{(n // 7000) % 12 + 1:02d}"


def _q(kg="khoa-bia-1", khoi="hd", quyet="NHAN", cuoi="HD-BIA | Bia", **sua):
    r = {"khoa_ghep": kg, "khoi": khoi, "quyet": quyet, "gia_tri_cuoi": cuoi, "de_xuat": "HD-BIA | Bia", "nguon": "MODEL", "ma_luat": ""}
    r.update(sua)
    return r


def _so_ban(c, ky):
    return c.execute("SELECT count(*) FROM fls_cau_hinh_ban WHERE bang = %s", (LR.TIEN_TO_BANG_QUYET + ky,)).fetchone()[0]


def test_tien_to_bang_quyet():
    assert LR.TIEN_TO_BANG_QUYET == "IX.CAHOC:" and LR.QUYET == ("NHAN", "SUA", "BO")
    assert LR.KHOI_QUYET == tuple(LR.KHOI_LUAT[:7]) + ("ghep_pm", "plt_nhom", "plt_vendor", "h1000_loai")


def test_ghi_quyet_nhan_sua_bo_doc_lai_dung_va_ghi_nguoi_dung_ten_may_dat_luc(c):
    ky = _ky()
    r = LR.ghi_quyet(c, ky, [_q("k1", "hd", "NHAN"), _q("k1", "cdt1", "SUA", cuoi="C-SUA | Bia"), _q("k2", "hd", "BO", cuoi=None)],
                     actor="ke.toan", lo_id=7)
    assert r == {"ghi": 3} and _so_ban(c, ky) == 1                       # MỘT lần gọi = MỘT phiên bản
    d = LR.doc_quyet(c, ky)
    assert set(d) == {("k1", "hd"), ("k1", "cdt1"), ("k2", "hd")}
    assert d[("k1", "hd")]["quyet"] == "NHAN" and d[("k1", "hd")]["gia_tri_cuoi"] == "HD-BIA | Bia"
    assert d[("k1", "cdt1")]["quyet"] == "SUA" and d[("k1", "cdt1")]["gia_tri_cuoi"] == "C-SUA | Bia" and d[("k1", "cdt1")]["de_xuat"] == "HD-BIA | Bia"
    assert d[("k2", "hd")]["quyet"] == "BO" and d[("k2", "hd")]["gia_tri_cuoi"] is None
    assert all(x["actor"] == "ke.toan" and x["luc"] is not None and x["lo_id"] == 7 for x in d.values())


def test_quyet_moi_de_len_quyet_cu_chi_them_ban_ghi_ban_cu_con(c):
    ky = _ky()
    LR.ghi_quyet(c, ky, [_q("k1", "hd", "NHAN")], actor="ke.toan")
    LR.ghi_quyet(c, ky, [_q("k1", "hd", "SUA", cuoi="HD-KHAC | Bia")], actor="ke.toan.truong")
    assert _so_ban(c, ky) == 2                                           # chỉ-THÊM
    x = LR.doc_quyet(c, ky)[("k1", "hd")]
    assert x["quyet"] == "SUA" and x["gia_tri_cuoi"] == "HD-KHAC | Bia" and x["actor"] == "ke.toan.truong" and x["phien_ban"] == 2


def test_doc_quyet_ky_chua_co_quyet_nao_la_rong_khong_loi(c):
    assert LR.doc_quyet(c, _ky()) == {}


@pytest.mark.parametrize("sua,khop", [
    ({"quyet": "XOA"}, "quyet"), ({"khoi": "khoi_la"}, "khoi"), ({"khoa_ghep": ""}, "khoa_ghep"), ({"khoa_ghep": "a|b"}, "khoa_ghep"),
    ({"quyet": "NHAN", "gia_tri_cuoi": ""}, "gia_tri_cuoi"), ({"quyet": "SUA", "gia_tri_cuoi": None}, "gia_tri_cuoi"),
    ({"quyet": "SUA", "gia_tri_cuoi": "x" * 121}, "gia_tri_cuoi"), ({"quyet": "SUA", "gia_tri_cuoi": "a\nb"}, "gia_tri_cuoi"),
    ({"quyet": "BO", "gia_tri_cuoi": "co-gia-tri"}, "gia_tri_cuoi"),
])
def test_ghi_quyet_hong_LuatLa_va_khong_ghi_gi(c, sua, khop):
    ky = _ky()
    with pytest.raises(LR.LuatLa, match=khop):
        LR.ghi_quyet(c, ky, [_q(**sua)], actor="ke.toan")
    assert _so_ban(c, ky) == 0


def test_ghi_quyet_thieu_actor_ky_hong_rong_qua_nhieu_trung_khoa(c):
    ky = _ky()
    with pytest.raises(LR.LuatLa, match="actor"):
        LR.ghi_quyet(c, ky, [_q()], actor=" ")
    for ky_hong in ("", "2031", "203113", None):
        with pytest.raises(LR.LuatLa, match="ky"):
            LR.ghi_quyet(c, ky_hong, [_q()], actor="ke.toan")
    with pytest.raises(LR.LuatLa, match="rỗng"):
        LR.ghi_quyet(c, ky, [], actor="ke.toan")
    with pytest.raises(LR.LuatLa, match="quá"):
        LR.ghi_quyet(c, ky, [_q(f"k{i}") for i in range(LR.QUYET_TOI_DA + 1)], actor="ke.toan")
    with pytest.raises(LR.LuatLa, match="trùng"):
        LR.ghi_quyet(c, ky, [_q("k1"), _q("k1")], actor="ke.toan")
    assert _so_ban(c, ky) == 0


def test_mot_quyet_hong_thi_ca_lo_khong_ghi(c):
    ky = _ky()
    with pytest.raises(LR.LuatLa):
        LR.ghi_quyet(c, ky, [_q("k1"), _q("k2", quyet="XOA")], actor="ke.toan")
    assert LR.doc_quyet(c, ky) == {}


def test_doc_quyet_rieng_tung_ky(c):
    k1, k2 = _ky(), _ky()
    assert k1 != k2
    LR.ghi_quyet(c, k1, [_q("k1")], actor="ke.toan")
    assert LR.doc_quyet(c, k2) == {} and ("k1", "hd") in LR.doc_quyet(c, k1)
