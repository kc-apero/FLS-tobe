# -*- coding: utf-8 -*-
"""4A1 · A1-13 — `GET /lo/{lo_id}/giao-dich` (cửa THẬT + PG TEST 5434 + hàm làn A THẬT, ⛔ giả): lưới Giao dịch của lô, chỉ đọc.

Dữ liệu BỊA (`SYN…` · `FAKE-…`). Mỗi bài dùng tiêu đề cột RIÊNG (khoá = vân tay khuôn): kho TEST chỉ-thêm GIỮ bản DA_DUYET của bài trước.
Đ3: mẫu số khai. Đ5: `mong` cạnh phép so."""
from __future__ import annotations

import csv
import io
import uuid

import psycopg
import pytest

from fls.api import xu_ly
from fls.db.kho import dsn_test
from fls.nap_csv import chuan_hoa as ch
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import luoi_giao_dich as lg
from fls.repo import lo_repo as L
from tests.api.test_lo_tuyen_pg import _may, b64, goi, tai, tao   # noqa: F401  (cửa THẬT dùng chung — ⛔ viết lại)

pytestmark = pytest.mark.pg

KY = "202609"


def _tep(dong: list[list[str]]) -> tuple[bytes, str]:
    """Tệp bank BỊA có MỘT cột lạ mang mã ngẫu nhiên ⇒ vân tay khuôn riêng mỗi bài."""
    nhan = f"Ghi chu {uuid.uuid4().hex[:10]}"
    td = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num", nhan]
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([td, *[d + [""] for d in dong]])
    return b.getvalue().encode("utf-8"), nhan


DONG = [["09/01/2026", "giả A", "VND", "1,000", "", "FT26244AAA111", "R | SYNA_alpha", "1"],
        ["09/02/2026", "giả B", "VND", "", "2,500.50", "FAKE-2", "R | SYNA_beta", "2"],
        ["09/03/2026", "giả C", "USD", "30.25", "", "FAKE-3", "Sheet lạ", "3"],
        ["08/31/2026", "ngoài kỳ", "VND", "5", "", "FAKE-4", "R | SYNA_alpha", "4"]]


def _duyet(nd: bytes) -> str:
    ban = dx.de_xuat(nd, "x.csv", KY, None, ho="bank")
    ban["trang_thai"] = "DA_DUYET"
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        L.luu_ban_anh_xa(c, ban, actor="job-gia")
    return ban["van_tay_khuon"]


def test_giao_dich_luoi_11_cot_dong_ri_cua_ban_da_duyet_loc_ky_va_tep_do_rong():
    nd, _ = _tep(DONG)
    _duyet(nd)
    with _may() as (m, _):
        lo = tao(m)
        assert tai(m, lo, "sao-ke-gia.csv", nd, ho="bank")[0] == 201
        s, j = goi(m, "GET", f"/lo/{lo}/giao-dich")
        assert s == 200, j
        d = j["data"]
        assert d["cot"] == list(lg.COT_LUOI) and len(d["cot"]) == 11
        assert d["so_dong"] == d["so_dong_tong"] == 3 and d["bi_cat"] is False                 # 4 dòng gốc − 1 ngoài kỳ 08/2026 = 3 (mẫu số 4 ≠ 0)
        assert [x[1] for x in d["dong"]] == ["FT26244AAA111", "FAKE-2", "FAKE-3"] and all(len(x) == 11 for x in d["dong"])
        assert {x[7] for x in d["dong"]} == {"bank"} and {x[8] for x in d["dong"]} == {"sao-ke-gia.csv"}
        assert [x[9] for x in d["dong"]] == ["2", "3", "4"]                                    # số bản ghi GỐC (tiêu đề = 1)
        assert [x[10] for x in d["dong"]] == ["OK", "OK", "MA_TK_RONG"]                        # `Sheet lạ` ⛔ khớp mẫu Mã TK
        assert d["dem_theo_ho"] == {"bank": 3} and d["tep_do"] == [] and d["so_tep_goc"] == 1 and d["ky"] == KY
        assert d["tong_theo_ho"] == {"bank": {"USD": {"no": "30.25", "co": "0"}, "VND": {"no": "1000", "co": "2500.50"}}}


def test_giao_dich_tep_khuon_moi_la_tep_do_khong_vao_luoi():
    nd, _ = _tep(DONG)                                                                          # ⛔ duyệt ⇒ KHUON_MOI
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "chua-duyet.csv", nd)
        d = goi(m, "GET", f"/lo/{lo}/giao-dich")[1]["data"]
        assert d["tep_do"] == ["chua-duyet.csv"] and d["so_dong"] == 0 and d["dong"] == [] and d["so_tep_goc"] == 1


def test_giao_dich_lo_rong_va_lo_la():
    with _may() as (m, _):
        lo = tao(m)
        s, j = goi(m, "GET", f"/lo/{lo}/giao-dich")
        assert s == 200 and j["data"]["so_dong"] == 0 and j["data"]["so_tep_goc"] == 0           # Đ3: nói thẳng 0 tệp, ⛔ im lặng
        s2, j2 = goi(m, "GET", "/lo/999999999/giao-dich")
        assert (s2, j2["error"]["code"]) == (404, "FLS-LO-KHONG-CO")
        s3, j3 = goi(m, "GET", "/lo/abc/giao-dich")
        assert (s3, j3["error"]["code"]) == (400, "FLS-BAD-REQUEST")


def test_giao_dich_chi_doc_van_goi_duoc_o_che_do_doc_va_khong_ghi_su_kien():
    nd, _ = _tep(DONG)
    _duyet(nd)
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", nd, ho="bank")
        truoc = len(goi(m, "GET", f"/lo/{lo}")[1]["data"]["su_kien"])
    with _may(ghi=False) as (m, _):
        s, j = goi(m, "GET", f"/lo/{lo}/giao-dich")
        assert s == 200 and j["data"]["so_dong"] == 3
        assert goi(m, "POST", f"/lo/{lo}/giao-dich", {})[0] in (403, 405)                       # chỉ GET
    with _may() as (m, _):
        assert len(goi(m, "GET", f"/lo/{lo}")[1]["data"]["su_kien"]) == truoc                    # GET ⛔ ghi sự kiện


def test_giao_dich_tep_ri_san_vao_luoi_voi_dong_goc_la_so_thu_tu_dong():
    ri = ",".join(lg.H.RI_TIEN) + "\n2026-09-01,FAKE-9,giả,VND,100,,R | SYNZ_z,SYNZ,112,1\n2026-09-02,FAKE-10,giả,VND,,50,R | SYNZ_z,SYNZ,112,2\n"
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "ri-san.csv", ri.encode())
        d = goi(m, "GET", f"/lo/{lo}/giao-dich")[1]["data"]
        assert d["tep_do"] == [] and d["so_dong"] == 2 and [x[9] for x in d["dong"]] == ["1", "2"] and {x[7] for x in d["dong"]} == {"bank"}
        assert d["tong_theo_ho"] == {"bank": {"VND": {"no": "100", "co": "50"}}}


def test_giao_dich_phan_hoi_khong_mang_ten_nguoi_dung_sai_va_ma_tien_khong_la_float():
    nd, _ = _tep(DONG)
    _duyet(nd)
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", nd, ho="bank")
        s, tho, _ = goi(m, "GET", f"/lo/{lo}/giao-dich", tho=True)
        assert s == 200 and b'"no": 1000' not in tho and b"30.25" in tho                           # tiền là CHUỖI ("30.25"), ⛔ số JSON


def test_N6_tep_do_doi_chieu_co_csv_ri_khong_rong_van_KHONG_vao_luoi_ma_vao_tep_do():
    """R1-06 (N6): bản đã duyệt nhưng tệp có ô ngày NGOÀI dạng (bank) ⇒ `chuan_hoa` ĐỎ `R-ANHXA-08` NHƯNG `csv_ri` vẫn có dòng ⇒ ⛔ vào lưới."""
    dong = [["09/01/2026", "giả A", "VND", "1,000", "", "FAKE-1", "R | SYNA_alpha", "1"],
            ["99/99/2026", "giả B", "VND", "50", "", "FAKE-2", "R | SYNA_alpha", "2"]]
    nd, _ = _tep(dong)
    ban = dx.de_xuat(nd, "x.csv", KY, None, ho="bank")
    ban["trang_thai"] = "DA_DUYET"
    csv_ri, d = ch.chuan_hoa(nd, ban, ky=KY)
    assert d["ket"] == "DO" and csv_ri.count("\n") >= 2                                         # mẫu số: ĐỎ mà RI KHÔNG rỗng
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        L.luu_ban_anh_xa(c, ban, actor="job-gia")
    with _may() as (m, _):
        lo = tao(m)
        assert tai(m, lo, "do.csv", nd, ho="bank")[0] == 201
        r = goi(m, "GET", f"/lo/{lo}/giao-dich")[1]["data"]
        assert r["tep_do"] == ["do.csv"] and r["so_dong"] == 0 and r["dong"] == [], r
