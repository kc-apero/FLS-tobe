# -*- coding: utf-8 -*-
"""AC-C1 (`WO-423`, di trú `0030_lo`) — ba bảng LÔ là **CHỈ-THÊM** trên PG THẬT.

⛔ Bài `tests/db/test_schema_*` chỉ đọc BẢN KHAI Python; một trigger khai mà ⛔ áp xuống kho thì bản khai vẫn xanh còn
   kho vẫn cho `UPDATE`. ⇒ Bài này chạm KHO THẬT (cùng khuôn `test_cau_hinh_chi_them_pg.py`, `0027`).
⭐ Mẫu số khai trước (Đ3): mỗi bài tự chèn ĐÚNG 1 lô · 1 tệp · 1 sự kiện ⇒ tập ⛔ rỗng, rồi mới đo chặn.
"""
import hashlib

import psycopg
import pytest

from fls.db.kho import dsn_test
from fls.nap_csv import khuon_anh_xa as K

pytestmark = pytest.mark.pg


@pytest.fixture()
def conn():
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        yield c


def _mot_lo(c) -> tuple[int, int, int]:
    lo = c.execute("INSERT INTO fls_lo (ky, actor) VALUES ('202609','thu') RETURNING lo_id").fetchone()[0]
    nd = b"a,b\n1,2\n"
    tep = c.execute(
        "INSERT INTO fls_lo_tep (lo_id, vai, ten, sha256, kich_thuoc, noi_dung, actor) "
        "VALUES (%s,'goc','t.csv',%s,%s,%s,'thu') RETURNING tep_id",
        (lo, hashlib.sha256(nd).hexdigest(), len(nd), nd)).fetchone()[0]
    sk = c.execute("INSERT INTO fls_lo_su_kien (lo_id, loai, actor) VALUES (%s,'TAO','thu') RETURNING sk_id",
                   (lo,)).fetchone()[0]
    return lo, tep, sk


def test_luc_do_MAY_dat_va_mau_so_khong_rong(conn):
    lo, tep, sk = _mot_lo(conn)
    for bang, cot, id_ in (("fls_lo", "lo_id", lo), ("fls_lo_tep", "tep_id", tep), ("fls_lo_su_kien", "sk_id", sk)):
        assert conn.execute(f"SELECT count(*) FROM {bang} WHERE {cot} = %s", (id_,)).fetchone()[0] == 1   # Đ3
        assert conn.execute(f"SELECT luc IS NOT NULL FROM {bang} WHERE {cot} = %s", (id_,)).fetchone()[0] is True


@pytest.mark.parametrize("sql", [
    "UPDATE fls_lo SET ky = '202610' WHERE lo_id = {lo}",
    "DELETE FROM fls_lo WHERE lo_id = {lo}",
    "UPDATE fls_lo_tep SET ten = 'x' WHERE tep_id = {tep}",
    "DELETE FROM fls_lo_tep WHERE tep_id = {tep}",
    "UPDATE fls_lo_su_kien SET loai = 'XONG' WHERE sk_id = {sk}",
    "DELETE FROM fls_lo_su_kien WHERE sk_id = {sk}",
])
def test_UPDATE_DELETE_BI_CHAN_co_TEN(conn, sql):
    lo, tep, sk = _mot_lo(conn)
    with pytest.raises(psycopg.errors.RaiseException) as e:
        conn.execute(sql.format(lo=lo, tep=tep, sk=sk))
    assert "INV-I08" in str(e.value) and "fls_lo" in str(e.value)


@pytest.mark.parametrize("bang", ["fls_lo", "fls_lo_tep", "fls_lo_su_kien"])
def test_TRUNCATE_BI_CHAN_co_TEN_ke_ca_CASCADE(conn, bang):
    _mot_lo(conn)
    # ⚠ `TRUNCATE fls_lo` trần: chính PG từ chối TRƯỚC khi trigger kịp xét (bảng cha của FK) — vẫn là BỊ CHẶN, nhưng ⛔ bằng
    #   trigger; nên bài đòi trigger ở dạng CASCADE (cách duy nhất qua được FK) và ở dạng trần của hai bảng con.
    if bang == "fls_lo":
        with pytest.raises(psycopg.errors.FeatureNotSupported):
            conn.execute(f"TRUNCATE {bang}")
        cau = (f"TRUNCATE {bang} CASCADE",)
    else:
        cau = (f"TRUNCATE {bang}", f"TRUNCATE {bang} CASCADE")
    for c in cau:
        with pytest.raises(psycopg.errors.RaiseException) as e:
            conn.execute(c)
        assert "INV-I08" in str(e.value) and "TRUNCATE" in str(e.value)


def test_cung_tep_hai_lan_trong_mot_lo_bi_UNIQUE_chan_nhung_lo_khac_van_duoc(conn):
    lo, _, _ = _mot_lo(conn)
    nd = b"a,b\n1,2\n"
    sha = hashlib.sha256(nd).hexdigest()
    with pytest.raises(psycopg.errors.UniqueViolation):
        conn.execute("INSERT INTO fls_lo_tep (lo_id, vai, ten, sha256, kich_thuoc, noi_dung, actor) "
                     "VALUES (%s,'goc','khac-ten.csv',%s,%s,%s,'thu')", (lo, sha, len(nd), nd))
    # cùng sha ở VAI khác (RI sinh ra trùng nội dung gốc) ⇒ được; cùng sha ở LÔ khác ⇒ được
    conn.execute("INSERT INTO fls_lo_tep (lo_id, vai, ten, sha256, kich_thuoc, noi_dung, actor) "
                 "VALUES (%s,'ri','ri.csv',%s,%s,%s,'thu')", (lo, sha, len(nd), nd))
    lo2 = conn.execute("INSERT INTO fls_lo (ky, actor) VALUES ('202609','thu') RETURNING lo_id").fetchone()[0]
    conn.execute("INSERT INTO fls_lo_tep (lo_id, vai, ten, sha256, kich_thuoc, noi_dung, actor) "
                 "VALUES (%s,'goc','t.csv',%s,%s,%s,'thu')", (lo2, sha, len(nd), nd))


def test_tep_va_su_kien_phai_thuoc_mot_lo_co_that(conn):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        conn.execute("INSERT INTO fls_lo_su_kien (lo_id, loai, actor) VALUES (-1,'TAO','thu')")
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        conn.execute("INSERT INTO fls_lo_tep (lo_id, vai, ten, sha256, kich_thuoc, noi_dung, actor) "
                     "VALUES (-1,'goc','t.csv','x',1,'\\x00','thu')")


def test_actor_NOT_NULL_ca_ba_bang(conn):
    for cau in ("INSERT INTO fls_lo (ky) VALUES ('202609')",
                "INSERT INTO fls_lo_su_kien (lo_id, loai) VALUES ({lo},'TAO')"):
        lo, _, _ = _mot_lo(conn)
        with pytest.raises(psycopg.errors.NotNullViolation):
            conn.execute(cau.format(lo=lo))


def test_mien_gia_tri_vai_va_loai_khop_hop_dong_K4_o_tang_ghi_khong_CHECK(conn):
    """Cả repo ⛔ có `CHECK` enum (tiền lệ `0027`) ⇒ miền `vai`/`loai` chặn ở `lo_repo`, ⛔ ở kho: kho NHẬN chuỗi lạ.
    Bài ghim ĐÚNG điều đó (nếu ai thêm `CHECK` thì bài đỏ ⇒ quyết định có người ký) và ghim hằng K4 không đổi lặng lẽ."""
    assert K.VAI_TEP == ("goc", "ri", "ra")
    assert K.SU_KIEN_LO == ("TAO", "TAI_TEP", "CHO_DE_XUAT", "DE_XUAT_XONG", "DUYET", "CHO_CHAY", "CHAY", "XONG", "LOI", "DOI_HO")
    lo, _, _ = _mot_lo(conn)
    conn.execute("INSERT INTO fls_lo_su_kien (lo_id, loai, actor) VALUES (%s,'LOAI-LA','thu')", (lo,))
