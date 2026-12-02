# -*- coding: utf-8 -*-
"""4A1 · vòng sửa R1 · R1-01 (P0) Ở TẦNG API (cửa THẬT + PG TEST 5434 + hàm làn A THẬT, ⛔ giả): bank ≡ cash CÙNG tiêu đề ⇒ bản đã duyệt khoá (HỌ, vân tay).

Dữ liệu BỊA. Mỗi bài dùng tiêu đề cột RIÊNG (kho TEST chỉ-thêm GIỮ bản DA_DUYET của bài trước). Đ3: mẫu số khai."""
from __future__ import annotations

import csv
import io
import uuid

import psycopg
import pytest

from fls.db.kho import dsn_test
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.repo import lo_repo as L
from tests.api.test_lo_tuyen_pg import _may, goi, tai, tao   # noqa: F401  (cửa THẬT dùng chung)

pytestmark = pytest.mark.pg

KY = "202609"


def _tep(dong: list[list[str]], nhan: str) -> bytes:
    td = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num", nhan]
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([td, *[d + [""] for d in dong]])
    return b.getvalue().encode("utf-8")


OK = [["09/01/2026", "giả A", "VND", "1,000", "", "FAKE-1", "R | SYNA_alpha", "1"],
      ["09/02/2026", "giả B", "VND", "", "500", "FAKE-2", "R | SYNA_alpha", "2"]]
OK2 = OK + [["09/03/2026", "giả C", "VND", "7", "", "FAKE-3", "R | SYNA_alpha", "3"]]
XAU = OK + [["99/99/2026", "giả X", "VND", "9", "", "FAKE-9", "R | SYNA_alpha", "9"]]            # ô ngày NGOÀI dạng ⇒ đối chiếu thử ĐỎ


def _luu(nd: bytes, ho: str) -> str:
    ban = dx.de_xuat(nd, "x.csv", KY, None, ho=ho)
    ban["trang_thai"] = "DA_DUYET"
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        L.luu_ban_anh_xa(c, ban, actor="job-gia")
    return ban["van_tay_khuon"]


def test_R1_01_GET_lo_tep_chon_cash_khi_kho_chi_co_ban_bank_la_KHUON_MOI_con_tep_chon_bank_la_DA_DUYET():
    nhan = f"Ghi chu {uuid.uuid4().hex[:10]}"
    a, c = _tep(OK, nhan), _tep(OK2, nhan)
    vt = _luu(a, "bank")
    with _may() as (m, _):
        lo = tao(m)
        assert tai(m, lo, "a.csv", a, ho="bank")[0] == 201 and tai(m, lo, "c.csv", c, ho="cash")[0] == 201
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        ket = {t["ten"]: t["nhan"]["ket"] for t in d["tep"]}
        assert ket == {"a.csv": "DA_DUYET", "c.csv": "KHUON_MOI"}, ket                       # ⛔ tệp cash dùng bản bank (lỗi P0)
        assert {(x["ho"], x["van_tay"]) for x in d["anh_xa"]} >= {("bank", vt)}              # nhóm ánh xạ mang HỌ của bản
        assert goi(m, "POST", f"/lo/{lo}/chay", {})[1]["error"]["code"] == "FLS-LO-CON-KHUON-MOI"


def test_R1_01_giao_dich_hai_ban_bank_va_cash_cung_van_tay_moi_tep_chuan_hoa_bang_ban_cua_ho_minh():
    nhan = f"Ghi chu {uuid.uuid4().hex[:10]}"
    a, c = _tep(OK, nhan), _tep(OK2, nhan)
    _luu(a, "bank")
    _luu(c, "cash")                                                                           # CÙNG vân tay, họ KHÁC — ⛔ ghi đè bản bank
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", a, ho="bank")
        tai(m, lo, "c.csv", c, ho="cash")
        r = goi(m, "GET", f"/lo/{lo}/giao-dich")[1]["data"]
        assert r["tep_do"] == [] and r["dem_theo_ho"] == {"bank": 2, "cash": 3}, (r["tep_do"], r["dem_theo_ho"])      # mẫu số: 2 + 3 dòng


def test_R1_01_duyet_ban_cash_chi_doi_chieu_tep_cua_ho_cash_tep_bank_xau_khong_chan_ban_cash():
    nhan = f"Ghi chu {uuid.uuid4().hex[:10]}"
    xau, tot = _tep(XAU, nhan), _tep(OK2, nhan)
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "bank-xau.csv", xau, ho="bank")
        tai(m, lo, "cash-tot.csv", tot, ho="cash")
        ban_cash = dx.de_xuat(tot, "x.csv", KY, None, ho="cash")
        ban_bank = dx.de_xuat(xau, "x.csv", KY, None, ho="bank")
        vt = ban_cash["van_tay_khuon"]
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_bank})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-ANH-XA-DO"), j                         # kiểm chứng: tệp bank xấu bị bắt khi duyệt bản BANK
        s2, j2 = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_cash})
        assert s2 == 201 and j2["data"]["trang_thai"] == "DA_DUYET", j2                       # bản CASH ⛔ bị tệp bank xấu chặn (tệp họ khác ⛔ đối chiếu)


def test_R1_01_tu_choi_theo_ho_qua_cua_hai_ho_cung_van_tay():
    nhan = f"Ghi chu {uuid.uuid4().hex[:10]}"
    a = _tep(OK, nhan)
    vt = _luu(a, "bank")
    _luu(a, "cash")
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", a, ho="bank")
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/tu-choi", {})
        assert s >= 400, j                                                                    # 2 họ có bản, ⛔ nói họ ⇒ ⛔ đoán
        s2, j2 = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/tu-choi", {"ho": "cash"})
        assert s2 == 200 and j2["data"]["trang_thai"] == "TU_CHOI"
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["tep"][0]["nhan"]["ket"] == "DA_DUYET"                                       # bản BANK còn nguyên
