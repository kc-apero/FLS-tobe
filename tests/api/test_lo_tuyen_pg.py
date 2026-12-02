# -*- coding: utf-8 -*-
"""AC-C2 · AC-C3 (`WO-423`) — các tuyến LÔ qua cửa THẬT (kho TEST thật, ⛔ giả kho).

⭐ GIẢ ĐÚNG CHỮ KÝ (luật chung lát 02/12): các hàm của làn A (`nhan` · `chuan_hoa` · `doi_chieu`) và `goi_job` của làn D
   được TIÊM bằng bản giả TẤT ĐỊNH. Tệp là chuỗi GIẢ (⛔ tiền thật, ⛔ tên người).
⭐ Mỗi tuyến ≥ 1 bài 2xx + ≥ 1 bài lỗi CÓ TÊN; thân 8 MiB + 1 ⇒ 413; tuyến khác vẫn 64 KiB. Mẫu số khai trước ở bài nào đo rỗng.
"""
from __future__ import annotations

import base64
import contextlib
import hashlib
import http.client
import json
import os
import socket
import threading
import time

import psycopg
import pytest

from fls.api import bang_tuyen, cua, the, xu_ly
from fls.db.kho import dsn_test, noi_chi_doc
from fls.nap_csv import khuon_anh_xa as K
from fls.repo import lo_repo as L

pytestmark = pytest.mark.pg

KHOA = "khoa-thu-bai-lo-wo423-dai-hon-ba-muoi-hai-ky-tu-oke"
V = bang_tuyen.TIEN_TO
NGUOI = "ke.toan.lo@vi-du.invalid"


from tests.nap_csv_gia import (JobGia, _van_tay, gia_chuan_hoa, gia_doi_chieu, gia_nhan)  # noqa: E402


@pytest.fixture(autouse=True)
def _tiem(monkeypatch):
    monkeypatch.setitem(xu_ly.NAP_CSV, "nhan", gia_nhan)
    monkeypatch.setitem(xu_ly.NAP_CSV, "chuan_hoa", gia_chuan_hoa)
    monkeypatch.setitem(xu_ly.NAP_CSV, "doi_chieu", gia_doi_chieu)


# ══ cửa THẬT ══════════════════════════════════════════════════════════════════════════════════════════════════
@contextlib.contextmanager
def _may(*, goi_job="mac_dinh", ghi=True):
    cu = os.environ.get(the.BIEN_KHOA)
    os.environ[the.BIEN_KHOA] = KHOA

    @contextlib.contextmanager
    def mo_doc():
        c = noi_chi_doc(dsn_test())
        try:
            yield c
        finally:
            c.close()

    @contextlib.contextmanager
    def mo_ghi():
        c = psycopg.connect(dsn_test(), autocommit=True)
        try:
            yield c
        finally:
            c.close()

    job = JobGia() if goi_job == "mac_dinh" else goi_job
    kw = {} if job is None else {"goi_job": job}
    m = cua.dung_may(mo_doc, cong=0, mo_ghi=mo_ghi if ghi else None, **kw)
    threading.Thread(target=m.serve_forever, daemon=True).start()
    try:
        yield m, job
    finally:
        m.shutdown()
        m.server_close()
        if cu is None:
            os.environ.pop(the.BIEN_KHOA, None)
        else:
            os.environ[the.BIEN_KHOA] = cu


def _the(sub=NGUOI):
    return the.dong_the({"sub": sub, "exp": int(time.time()) + 300}, KHOA.encode())


def goi(m, pt, duong, than=None, tho=False):
    c = http.client.HTTPConnection(*m.server_address, timeout=20)
    try:
        c.request(pt, V + duong, body=None if than is None else json.dumps(than).encode(),
                  headers={"Authorization": f"Bearer {_the()}", **({"Content-Type": "application/json"} if than is not None else {})})
        r = c.getresponse()
        d = r.read()
        if tho:
            return r.status, d, dict(r.getheaders())
        return r.status, json.loads(d)
    finally:
        c.close()


def b64(x: bytes) -> str:
    return base64.b64encode(x).decode()


def tao(m, ky="202609"):
    s, j = goi(m, "POST", "/lo", {"ky": ky})
    assert s == 201, j
    return j["data"]["lo_id"]


def tai(m, lo, ten, nd: bytes, ho: str | None = None):
    """`ho` = họ CHỦ chọn khi tải (R1-01: bank ≡ cash trùng tiêu đề ⇒ bản đã duyệt CHỈ áp cho tệp có họ xác định)."""
    return goi(m, "POST", f"/lo/{lo}/tep", {"ten": ten, "noi_dung_b64": b64(nd), **({"ho_goi_y": ho} if ho else {})})


MOI_1 = MOI_2 = b""                      # ⭐ gán lại MỖI bài (fixture dưới): kho TEST chỉ-thêm GIỮ bản DA_DUYET của bài trước
RI = b"RI,tieu,de\n1,2,3\n"


@pytest.fixture(autouse=True)
def _tep_moi_moi_bai():
    """Vân tay khuôn = sha256 hàng tiêu đề. Bản ánh xạ DA_DUYET ở kho TEST ⛔ xoá được (chỉ-thêm) ⇒ MỖI bài dùng tiêu đề
    RIÊNG, ⛔ thì bài sau thấy khuôn của bài trước là DA_DUYET và `chay` ⛔ còn bị chặn (Đ3: nền ⛔ sạch ⇒ phép đo vô nghĩa)."""
    global MOI_1, MOI_2
    u = os.urandom(6).hex()
    MOI_1 = f"Ngay{u},No,Co\n01/09,1,0\n".encode()
    MOI_2 = f"Date{u},Debit,Credit\n01/09,1,0\n".encode()


def ban_cho(nd: bytes, **sua):
    vt = _van_tay(nd)
    b = {"phien_ban_luoc_do": 2, "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": vt, "ten_cot_goc": ["Ngay", "No", "Co"],
         "dang_so_tien": {"No": "US", "Co": "US"},
         "cot": [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Ngay", "thu_tu": "DM"}], "quy_tac_dau": "SD-1",
         "cot_no": "No", "cot_co": "Co", "cot_tien_co_dau": None, "bo": [], "ly_do": {"Ngày chứng từ": "một câu"},
         "do_tin": {"Ngày chứng từ": 0.9}, "nguon_de_xuat": "thu", "trang_thai": "DE_XUAT"}
    b.update(sua)
    return b


# ══ bảng tuyến ═════════════════════════════════════════════════════════════════════════════════════════════════
def test_bang_tuyen_khai_du_muoi_mot_tuyen_lo_va_khong_vi_pham_cong():
    # `WO-449` 4A3: hai tuyến Agent 3 cũng nằm dưới `/lo/{id}/…` nhưng là tuyến CỦA A3 (bài ở tests/api/test_luat_tuyen_pg.py)
    lo = [t for t in bang_tuyen.BANG_TUYEN if (t.duong[len(V):] == "/lo" or t.duong[len(V):].startswith("/lo/"))
          and t.ham not in ("de_xuat_a3", "quyet_a3")]
    assert sorted((t.phuong_thuc, t.duong[len(V):]) for t in lo) == sorted([
        ("GET", "/lo"), ("POST", "/lo"), ("POST", "/lo/{lo_id}/tep"), ("GET", "/lo/{lo_id}"),
        ("POST", "/lo/{lo_id}/de-xuat"), ("POST", "/lo/{lo_id}/anh-xa/{van_tay}/duyet"),
        ("POST", "/lo/{lo_id}/chay"), ("GET", "/lo/{lo_id}/tep/{tep_id}"),
        ("POST", "/lo/{lo_id}/tep/{tep_id}/ho"), ("POST", "/lo/{lo_id}/anh-xa/{van_tay}/tu-choi"),     # WO-431
        ("GET", "/lo/{lo_id}/giao-dich")]) and len(lo) == 11                                         # 4A1 · A1-13: lưới Giao dịch
    assert bang_tuyen.kiem_bang_tuyen() == []
    tai_tep = next(t for t in lo if t.duong.endswith("/tep") and t.phuong_thuc == "POST")
    assert tai_tep.than_toi_da == K.THAN_TOI_DA_TAI_TEP == 8 * 1024 * 1024
    assert [t.duong for t in lo if t.than_toi_da is not None] == [tai_tep.duong]       # ⛔ tuyến khác nới trần


# ══ POST /lo · GET /lo ═════════════════════════════════════════════════════════════════════════════════════════
def test_POST_lo_201_actor_la_nguoi_trong_the_va_GET_lo_liet_ke_no():
    with _may() as (m, _):
        lo = tao(m)
        s, j = goi(m, "GET", "/lo")
        assert s == 200
        x = next(r for r in j["data"]["lo"] if r["lo_id"] == lo)
        assert x["ky"] == "202609" and x["actor"] == NGUOI and x["so_tep"] == 0 and x["trang_thai"] == "TAO"


@pytest.mark.parametrize("than,http_,ma", [({"ky": "2026-09"}, 400, "FLS-BAD-REQUEST"), ({}, 400, "FLS-BAD-REQUEST"),
                                           ({"ky": "202609", "actor": "ke-gian"}, 400, "FLS-BAD-REQUEST")])
def test_POST_lo_loi_co_ten_va_0_lo_moi(than, http_, ma):
    with _may() as (m, _):
        truoc = len(goi(m, "GET", "/lo")[1]["data"]["lo"])
        s, j = goi(m, "POST", "/lo", than)
        assert (s, j["error"]["code"]) == (http_, ma)
        assert len(goi(m, "GET", "/lo")[1]["data"]["lo"]) == truoc


def test_POST_lo_cua_chi_doc_403_FLS_CHE_DO_DOC_va_GET_lo_run_id_400():
    with _may(ghi=False) as (m, _):
        s, j = goi(m, "POST", "/lo", {"ky": "202609"})
        assert (s, j["error"]["code"]) == (403, "FLS-CHE-DO-DOC")
        s, j = goi(m, "GET", "/lo?run_id=NAP-X")
        assert (s, j["error"]["code"]) == (400, "FLS-BAD-REQUEST")


# ══ POST /lo/{id}/tep ══════════════════════════════════════════════════════════════════════════════════════════
def test_tai_tep_201_tra_tep_id_sha_kich_thuoc_va_GET_lo_thay_tep_kem_nhan():
    with _may() as (m, _):
        lo = tao(m)
        s, j = tai(m, lo, "sao_ke_1.csv", MOI_1)
        assert s == 201 and j["data"]["sha256"] == hashlib.sha256(MOI_1).hexdigest() and j["data"]["kich_thuoc"] == len(MOI_1)
        tai(m, lo, "ri.csv", RI)
        s, j = goi(m, "GET", f"/lo/{lo}")
        assert s == 200
        d = j["data"]
        assert [t["ten"] for t in d["tep"]] == ["sao_ke_1.csv", "ri.csv"] and d["trang_thai"] == "TAI_TEP"
        assert d["tep"][0]["nhan"]["ket"] == "KHUON_MOI" and d["tep"][1]["nhan"]["ket"] == "RI_KHOP"
        assert "noi_dung" not in json.dumps(d)                                   # ⛔ kéo nội dung trong JSON liệt kê
        assert [x["loai"] for x in d["su_kien"]] == ["TAO", "TAI_TEP", "TAI_TEP"]


@pytest.mark.parametrize("than,http_,ma", [
    ({"ten": "a.csv", "noi_dung_b64": "###khong-phai-base64###"}, 400, "FLS-BAD-REQUEST"),
    ({"ten": "a.csv", "noi_dung_b64": ""}, 400, "FLS-BAD-REQUEST"),
    ({"ten": "", "noi_dung_b64": "QQ=="}, 400, "FLS-BAD-REQUEST"),
    ({"ten": "a.csv"}, 400, "FLS-BAD-REQUEST"),
    ({"ten": "a.csv", "noi_dung_b64": "QQ==", "actor": "x"}, 400, "FLS-BAD-REQUEST"),
])
def test_tai_tep_loi_co_ten_va_0_tep(than, http_, ma):
    with _may() as (m, _):
        lo = tao(m)
        s, j = goi(m, "POST", f"/lo/{lo}/tep", than)
        assert (s, j["error"]["code"]) == (http_, ma)
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["tep"] == []


def test_tai_tep_lo_la_404_va_trung_409_mang_tep_id():
    with _may() as (m, _):
        s, j = tai(m, 999999999, "a.csv", MOI_1)
        assert (s, j["error"]["code"]) == (404, "FLS-LO-KHONG-CO")
        lo = tao(m)
        s1, j1 = tai(m, lo, "a.csv", MOI_1)
        s, j = tai(m, lo, "b.csv", MOI_1)
        assert (s, j["error"]["code"]) == (409, "FLS-LO-TEP-TRUNG")
        assert str(j1["data"]["tep_id"]) in j["error"]["detail"]
        assert len(goi(m, "GET", f"/lo/{lo}")[1]["data"]["tep"]) == 1


def _tho_than_khai(m, duong: str, n: int) -> bytes:
    """Gửi ĐÚNG phần đầu với `Content-Length: n` mà ⛔ gửi thân — cửa phải từ chối TRƯỚC khi đọc (⛔ đọc rồi mới từ chối)."""
    s = socket.create_connection(m.server_address, timeout=15)
    try:
        s.sendall((f"POST {V}{duong} HTTP/1.1\r\nHost: x\r\nAuthorization: Bearer {_the()}\r\n"
                   f"Content-Type: application/json\r\nContent-Length: {n}\r\n\r\n").encode())
        buf = b""
        while b"\r\n\r\n" not in buf or not buf.rstrip().endswith(b"}"):
            ch = s.recv(65536)
            if not ch:
                break
            buf += ch
        return buf
    finally:
        s.close()


def test_than_8MiB_cong_1_byte_413_o_tuyen_tai_tep_con_tuyen_khac_van_64KiB():
    with _may() as (m, _):
        lo = tao(m)
        tra = _tho_than_khai(m, f"/lo/{lo}/tep", K.THAN_TOI_DA_TAI_TEP + 1)
        assert tra.startswith(b"HTTP/1.1 413") and b"FLS-TOO-LARGE" in tra
        # tuyến KHÁC (tạo lô) vẫn trần 64 KiB: 64 KiB + 1 ⇒ 413; nhưng 64 KiB + 1 ở tuyến tải tệp ⇒ ⛔ 413 (đã nới)
        tra = _tho_than_khai(m, "/lo", cua.THAN_TOI_DA + 1)
        assert tra.startswith(b"HTTP/1.1 413")
        tra = _tho_than_khai(m, f"/lo/{lo}/de-xuat", cua.THAN_TOI_DA + 1)
        assert tra.startswith(b"HTTP/1.1 413")


def test_than_dung_8MiB_duoc_nhan_tuyen_tai_tep():
    with _may() as (m, _):
        lo = tao(m)
        nd = os.urandom(5 * 1024 * 1024)                                          # ~6,67 MiB base64 < 8 MiB thân
        s, j = tai(m, lo, "to.csv", b"x," + nd)
        assert s == 201 and j["data"]["kich_thuoc"] == len(nd) + 2
        # thân ĐÚNG 8 MiB (đệm khoảng trắng JSON): biên ⇒ vẫn nhận
        goc = json.dumps({"ten": "bien.csv", "noi_dung_b64": b64(b"abcd" * 1000)}).encode()
        than = goc + b" " * (K.THAN_TOI_DA_TAI_TEP - len(goc))
        assert len(than) == K.THAN_TOI_DA_TAI_TEP
        c = http.client.HTTPConnection(*m.server_address, timeout=30)
        c.request("POST", f"{V}/lo/{lo}/tep", body=than,
                  headers={"Authorization": f"Bearer {_the()}", "Content-Type": "application/json"})
        r = c.getresponse()
        assert r.status == 201, r.read()


# ══ GET /lo/{id} ═══════════════════════════════════════════════════════════════════════════════════════════════
def test_GET_lo_loi_co_ten_404_va_id_khong_phai_so_400():
    with _may() as (m, _):
        s, j = goi(m, "GET", "/lo/999999999")
        assert (s, j["error"]["code"]) == (404, "FLS-LO-KHONG-CO")
        s, j = goi(m, "GET", "/lo/abc")
        assert (s, j["error"]["code"]) == (400, "FLS-BAD-REQUEST")
        s, j = goi(m, "GET", "/lo/1?run_id=NAP-X")
        assert (s, j["error"]["code"]) == (400, "FLS-BAD-REQUEST")


def test_GET_lo_nhe_bo_nhan_va_doi_chieu_chi_tra_trang_thai_su_kien():
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        s, j = goi(m, "GET", f"/lo/{lo}?nhe=1")
        assert s == 200 and "nhan" not in j["data"]["tep"][0] and j["data"]["anh_xa"] == [] and j["data"]["trang_thai"] == "TAI_TEP"


def test_GET_lo_nhan_hong_la_DO_co_ten_khong_no_500():
    def nhan_no(nd, ten, ban):
        raise RuntimeError("tiền 1234567 trong thông báo")
    xu_ly.NAP_CSV["nhan"] = nhan_no
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        s, j = goi(m, "GET", f"/lo/{lo}")
        n = j["data"]["tep"][0]["nhan"]
        assert s == 200 and n["ket"] == "DO" and n["luat"] == ["NHAN-LOI: RuntimeError"]
        assert "1234567" not in json.dumps(j)                                     # ⛔ lộ thông báo (có thể mang giá trị)


def test_GET_lo_ham_cua_lan_A_chua_noi_503_co_ten(monkeypatch):
    monkeypatch.setattr(xu_ly, "NAP_CSV", {})
    monkeypatch.setattr(xu_ly, "_TEN_MODUL_NAP_CSV", {"nhan": ("modul.khong.ton.tai", "nhan")})
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        s, j = goi(m, "GET", f"/lo/{lo}")
        assert (s, j["error"]["code"]) == (503, "FLS-NAP-CSV-CHUA-NOI")


# ══ de-xuat ════════════════════════════════════════════════════════════════════════════════════════════════════
def test_de_xuat_202_goi_job_de_xuat_va_ghi_CHO_DE_XUAT():
    with _may() as (m, job):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        s, j = goi(m, "POST", f"/lo/{lo}/de-xuat", {})
        assert s == 202 and j["data"]["buoc"] == "de_xuat" and job.goi == [(lo, "de_xuat")]
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["trang_thai"] == "CHO_DE_XUAT" and d["su_kien"][-1]["actor"] == NGUOI


def test_de_xuat_loi_co_ten_khong_khuon_moi_409_job_chua_cau_hinh_503_job_no_502():
    with _may() as (m, job):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        s, j = goi(m, "POST", f"/lo/{lo}/de-xuat", {})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-KHONG-CAN-DE-XUAT") and job.goi == []
        s, j = goi(m, "POST", "/lo/999999999/de-xuat", {})
        assert (s, j["error"]["code"]) == (404, "FLS-LO-KHONG-CO")
    with _may(goi_job=None) as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        s, j = goi(m, "POST", f"/lo/{lo}/de-xuat", {})
        assert (s, j["error"]["code"]) == (503, "FLS-JOB-CHUA-CAU-HINH")
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["trang_thai"] == "TAI_TEP"      # ⛔ ghi CHO_DE_XUAT khi ⛔ gọi được Job
    job2 = JobGia()
    job2.loi = RuntimeError("job hong, chuoi bi mat gia tri 999")
    with _may(goi_job=job2) as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        s, j = goi(m, "POST", f"/lo/{lo}/de-xuat", {})
        assert (s, j["error"]["code"]) == (502, "FLS-JOB-LOI") and "999" not in json.dumps(j)
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["trang_thai"] == "LOI" and d["buoc_loi"] == "de_xuat"


# ══ duyet · AC-C3 ══════════════════════════════════════════════════════════════════════════════════════════════
def test_duyet_201_luu_DA_DUYET_nhan_thanh_DA_DUYET_actor_tu_the():
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1, ho="bank")
        vt = _van_tay(MOI_1)
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_cho(MOI_1)})
        assert s == 201 and j["data"]["trang_thai"] == "DA_DUYET" and j["data"]["phien_ban"] >= 1
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["tep"][0]["nhan"]["ket"] == "DA_DUYET" and d["trang_thai"] == "DUYET"
        ax = d["anh_xa"][0]
        assert ax["van_tay"] == vt and ax["trang_thai"] == "DA_DUYET" and ax["doi_chieu"]["ket"] == "XANH"
        with psycopg.connect(dsn_test(), autocommit=True) as c:
            r = c.execute("SELECT actor FROM fls_cau_hinh_ban WHERE bang = %s ORDER BY phien_ban DESC LIMIT 1",
                          (K.TIEN_TO_BANG_CAU_HINH + K.khoa_ban("bank", vt),)).fetchone()
        assert r[0] == NGUOI


def test_AC_C3_duyet_khi_doi_chieu_DO_409_mang_luat_va_0_ban_moi():
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        vt = _van_tay(MOI_1)
        with psycopg.connect(dsn_test(), autocommit=True) as c:
            truoc = c.execute("SELECT count(*) FROM fls_cau_hinh_ban WHERE bang = %s", (K.TIEN_TO_BANG_CAU_HINH + vt,)).fetchone()[0]
        ban = ban_cho(MOI_1, ly_do={"EP_DO": "giả lập đối chiếu ĐỎ"})
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-ANH-XA-DO")
        assert "R-ANHXA-05" in j["error"]["luat"] and "R-ANHXA-05" in j["error"]["detail"]
        with psycopg.connect(dsn_test(), autocommit=True) as c:
            assert c.execute("SELECT count(*) FROM fls_cau_hinh_ban WHERE bang = %s", (K.TIEN_TO_BANG_CAU_HINH + vt,)).fetchone()[0] == truoc
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["tep"][0]["nhan"]["ket"] == "KHUON_MOI"        # ⛔ thành DA_DUYET


def test_duyet_doi_chieu_doc_lap_DO_cung_chan():
    def doi_chieu_do(nd, ban, csv, ky=None):
        return {"ket": "DO", "luat": ["R-ANHXA-06"]}
    xu_ly.NAP_CSV["doi_chieu"] = doi_chieu_do
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        vt = _van_tay(MOI_1)
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_cho(MOI_1)})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-ANH-XA-DO") and "R-ANHXA-06" in j["error"]["luat"]


@pytest.mark.parametrize("sua,http_,ma", [
    ({"van_tay_khuon": "0" * 64}, 400, "FLS-BAD-REQUEST"),          # ban ⛔ khớp van_tay trên đường
    ({"quy_tac_dau": "SD-9"}, 400, "FLS-BAD-REQUEST"),               # R-ANHXA-09
    ({"ho": "la"}, 400, "FLS-BAD-REQUEST"),
])
def test_duyet_ban_hong_400_co_ten(sua, http_, ma):
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{_van_tay(MOI_1)}/duyet", {"ban": ban_cho(MOI_1, **sua)})
        assert (s, j["error"]["code"]) == (http_, ma)


def test_duyet_van_tay_khong_thuoc_lo_404_KHUON_LA_va_thieu_ban_400_va_lo_la_404():
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        vt = _van_tay(MOI_2)                                          # có thật nhưng ⛔ tệp nào của lô mang nó
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_cho(MOI_2)})
        assert (s, j["error"]["code"]) == (404, "FLS-LO-KHUON-LA")
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{_van_tay(MOI_1)}/duyet", {})
        assert (s, j["error"]["code"]) == (400, "FLS-BAD-REQUEST")
        s, j = goi(m, "POST", f"/lo/999999999/anh-xa/{_van_tay(MOI_1)}/duyet", {"ban": ban_cho(MOI_1)})
        assert (s, j["error"]["code"]) == (404, "FLS-LO-KHONG-CO")
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/abc/duyet", {"ban": ban_cho(MOI_1)})
        assert (s, j["error"]["code"]) == (400, "FLS-BAD-REQUEST")


def test_duyet_moi_tep_cung_khuon_deu_phai_XANH():
    """Hai tệp CÙNG khuôn (cùng hàng tiêu đề): một XANH một ĐỎ ⇒ ĐỎ (⛔ duyệt theo tệp đầu)."""
    def chuan_hoa_theo_tep(nd, ban, ky=None):
        do = b"EP_DO" in nd
        return "csv", {"ket": "DO" if do else "XANH", "luat": ["R-ANHXA-07"] if do else []}
    xu_ly.NAP_CSV["chuan_hoa"] = chuan_hoa_theo_tep
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "t1.csv", MOI_1 + b"1\n")
        tai(m, lo, "t2.csv", MOI_1 + b"EP_DO\n")
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{_van_tay(MOI_1)}/duyet", {"ban": ban_cho(MOI_1)})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-ANH-XA-DO") and "R-ANHXA-07" in j["error"]["luat"]


# ══ chay · AC-C3 ═══════════════════════════════════════════════════════════════════════════════════════════════
def test_AC_C3_chay_khi_con_KHUON_MOI_409_va_khi_con_DO_409_job_khong_bi_goi():
    with _may() as (m, job):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        tai(m, lo, "ri.csv", RI)
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-CON-KHUON-MOI") and job.goi == []
        assert "a.csv" in j["error"]["detail"]
        lo2 = tao(m)
        tai(m, lo2, "hong.csv", b"LOI,x\n")
        s, j = goi(m, "POST", f"/lo/{lo2}/chay", {})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-CON-KHUON-MOI") and job.goi == []


def test_chay_202_khi_moi_tep_la_RI_hoac_DA_DUYET_va_goi_job_chay():
    with _may() as (m, job):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1, ho="bank")
        tai(m, lo, "ri.csv", RI)
        assert goi(m, "POST", f"/lo/{lo}/anh-xa/{_van_tay(MOI_1)}/duyet", {"ban": ban_cho(MOI_1)})[0] == 201
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert s == 202 and j["data"]["buoc"] == "chay" and job.goi == [(lo, "chay")]
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["trang_thai"] == "CHO_CHAY"


def test_chay_lo_rong_409_dang_chay_409_lo_la_404_job_chua_cau_hinh_503():
    with _may() as (m, job):
        lo = tao(m)
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-RONG")                        # Đ3: 0 tệp ≠ "mọi tệp ĐẠT"
        tai(m, lo, "ri.csv", RI)
        assert goi(m, "POST", f"/lo/{lo}/chay", {})[0] == 202
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-DANG-CHAY") and len(job.goi) == 1
        with psycopg.connect(dsn_test(), autocommit=True) as c:                         # Job báo XONG ⇒ chạy lại được
            L.them_su_kien(c, lo, "XONG", {}, actor="job")
        assert goi(m, "POST", f"/lo/{lo}/chay", {})[0] == 202
        s, j = goi(m, "POST", "/lo/999999999/chay", {})
        assert (s, j["error"]["code"]) == (404, "FLS-LO-KHONG-CO")
    with _may(goi_job=None) as (m, _):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert (s, j["error"]["code"]) == (503, "FLS-JOB-CHUA-CAU-HINH")


# ══ tải về ═════════════════════════════════════════════════════════════════════════════════════════════════════
def test_tai_ve_tep_text_csv_Content_Disposition_dung_byte():
    with _may() as (m, _):
        lo = tao(m)
        nd = "Ngày,Nợ\n01/09,1\n".encode("utf-8") + bytes(range(200, 256))
        _, j = tai(m, lo, "ITL_ADJUST_202609.csv", nd)
        s, d, h = goi(m, "GET", f"/lo/{lo}/tep/{j['data']['tep_id']}", tho=True)
        assert s == 200 and d == nd
        assert h["Content-Type"].startswith("text/csv") and h["X-Content-Type-Options"] == "nosniff"
        assert h["Content-Disposition"].startswith("attachment;") and "ITL_ADJUST_202609.csv" in h["Content-Disposition"]
        _, j2 = tai(m, lo, "BAO_CAO.md", b"# bao cao\n")
        s, d, h = goi(m, "GET", f"/lo/{lo}/tep/{j2['data']['tep_id']}", tho=True)
        assert h["Content-Type"].startswith("text/markdown")


def test_tai_ve_ten_tep_doc_hai_khong_chen_header():
    """R1-06: khẳng định DƯƠNG (⛔ `or True`): bản ASCII chỉ gồm `[A-Za-z0-9._-]` ⇒ `"` · `;` không chèn được tham số;
    `filename*` giải mã ra ĐÚNG tên gốc. Đột biến `an = ten` (tên thô) phải làm bài ĐỎ."""
    import re
    import urllib.parse
    with _may() as (m, _):
        lo = tao(m)
        _, j = tai(m, lo, 'a"b;c ñ.csv', b"x,y\n")
        s, d, h = goi(m, "GET", f"/lo/{lo}/tep/{j['data']['tep_id']}", tho=True)
        cd = h["Content-Disposition"]
        assert s == 200 and "\r" not in cd and "\n" not in cd
        mo = re.fullmatch(r"attachment; filename=\"([^\"]*)\"; filename\*=UTF-8''(\S+)", cd)
        assert mo, cd
        assert re.fullmatch(r"[A-Za-z0-9._-]+", mo.group(1)), mo.group(1)
        assert urllib.parse.unquote(mo.group(2)) == 'a"b;c ñ.csv'


def test_tai_ve_loi_co_ten_tep_la_404_tep_cua_lo_khac_404_id_khong_phai_so_400():
    with _may() as (m, _):
        lo, lo2 = tao(m), tao(m)
        _, j = tai(m, lo, "a.csv", MOI_1)
        s, d, _h = goi(m, "GET", f"/lo/{lo}/tep/999999999", tho=True)
        assert s == 404 and json.loads(d)["error"]["code"] == "FLS-LO-KHONG-CO"
        s, d, _h = goi(m, "GET", f"/lo/{lo2}/tep/{j['data']['tep_id']}", tho=True)
        assert s == 404 and json.loads(d)["error"]["code"] == "FLS-LO-KHONG-CO"
        s, d, _h = goi(m, "GET", f"/lo/{lo}/tep/abc", tho=True)
        assert s == 400 and json.loads(d)["error"]["code"] == "FLS-BAD-REQUEST"


# ══ thẻ trước tuyến ════════════════════════════════════════════════════════════════════════════════════════════
def test_moi_tuyen_lo_khong_the_401():
    with _may() as (m, _):
        c = http.client.HTTPConnection(*m.server_address, timeout=10)
        c.request("GET", V + "/lo")
        assert c.getresponse().status == 401


# ══ VÒNG SỬA SAU R1 (KQ-425) ═══════════════════════════════════════════════════════════════════════════════════════
def test_R1_01_canh_bao_cua_A_duoc_giu_o_GET_lo_cong_theo_tep_va_o_duyet():
    with _may() as (m, _):
        lo = tao(m)
        a, b = MOI_1 + b"1\n", MOI_1 + b"2\n"                                   # hai tệp CÙNG khuôn (cùng hàng tiêu đề)
        tai(m, lo, "a.csv", a)
        tai(m, lo, "b.csv", b)
        ban = ban_cho(MOI_1, ly_do={"CANH_BAO": "giả lập số mơ hồ"})
        # chưa duyệt: bản đề xuất phải có sẵn để GET thấy — duyệt sinh bản; kiểm ở phản hồi duyệt rồi ở GET
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{_van_tay(MOI_1)}/duyet", {"ban": ban})
        assert s == 201 and j["data"]["canh_bao"] == [{"ma": "W-SO-MO-HO", "cot": "Nợ", "so_o": 2}], j       # cộng 2 tệp
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["anh_xa"][0]["doi_chieu"]["canh_bao"] == [{"ma": "W-SO-MO-HO", "cot": "Nợ", "so_o": 2}]
        assert d["anh_xa"][0]["doi_chieu"]["ket"] == "XANH"                           # cảnh báo ⛔ chặn


def test_R1_01_ban_khong_canh_bao_thi_canh_bao_la_danh_sach_rong_khong_thieu_khoa():
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{_van_tay(MOI_1)}/duyet", {"ban": ban_cho(MOI_1)})
        assert s == 201 and j["data"]["canh_bao"] == []                               # Đ3: rỗng là KẾT QUẢ, ⛔ vắng khoá
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["anh_xa"][0]["doi_chieu"]["canh_bao"] == []


class ChuaCauHinhJob(RuntimeError):
    """Cùng TÊN lớp với `fls.agent.goi_job.ChuaCauHinhJob` (cửa nhận theo tên: `fls.api` ⛔ import `fls.agent`)."""


def test_R1_02_Job_chua_cau_hinh_503_co_ten_bien_va_van_ghi_LOI_de_lo_khong_ket():
    job = JobGia()
    job.loi = ChuaCauHinhJob("thiếu biến cấu hình Job: FLS_STG_PROJECT, FLS_JOB_LO")
    with _may(goi_job=job) as (m, _):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert (s, j["error"]["code"]) == (503, "FLS-JOB-CHUA-CAU-HINH")
        assert "FLS_STG_PROJECT" in j["error"]["detail"] and "FLS_JOB_LO" in j["error"]["detail"]
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["trang_thai"] == "LOI" and d["buoc_loi"] == "chay"                    # ⛔ kẹt ở CHO_CHAY
        assert d["su_kien"][-1]["chi_tiet"]["luat"] == "FLS-JOB-CHUA-CAU-HINH"
        job.loi = None
        assert goi(m, "POST", f"/lo/{lo}/chay", {})[0] == 202                          # sửa biến xong ⇒ chạy lại được


def test_R1_02_loi_goi_Job_khac_van_502():
    job = JobGia()
    job.loi = RuntimeError("mạng đứt")
    with _may(goi_job=job) as (m, _):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert (s, j["error"]["code"]) == (502, "FLS-JOB-LOI")


def test_R1_03_hinh_sigma_cua_ban_gia_la_tap_con_hinh_cua_ham_THAT():
    """Bản giả ⛔ được bịa hình (R1-03: `{no:{goc,ri}}` ≠ thật): khoá `sigma` của giả ⊆ khoá `_sigma` THẬT của làn A."""
    from decimal import Decimal as D
    from fls.nap_csv.doi_chieu_tep import _sigma
    that = set(_sigma("bank", D("1"), D("2"), D("1"), D("2"))) | set(_sigma("p100", D("1"), D("2"), D("1"), D("2")))
    gia = set(gia_chuan_hoa(b"x", {})[1]["sigma"])
    assert gia and gia <= that, (gia, that)


class _DongHo:
    """Đồng hồ GIẢ của cửa: `xu_ly._bay_gio` trả thật + `lech` phút."""

    def __init__(self, monkeypatch, phut: float):
        import datetime as dt
        monkeypatch.setattr(xu_ly, "_bay_gio", lambda: dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=phut))


def test_R1_04_han_job_30_phut_bang_task_timeout_cua_Job():
    assert xu_ly.HAN_JOB_PHUT == 30                                                    # `13_job_lo.sh`: --task-timeout=1800s


def test_R1_04_chua_het_han_van_409_het_han_thi_ghi_LOI_QUA_HAN_roi_cho_kich_lai(monkeypatch):
    with _may() as (m, job):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        assert goi(m, "POST", f"/lo/{lo}/chay", {})[0] == 202                           # đang CHO_CHAY
        _DongHo(monkeypatch, 29)
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["qua_han"] is False and d["han_phut"] == 30
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-DANG-CHAY") and len(job.goi) == 1
        _DongHo(monkeypatch, 31)
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["qua_han"] is True
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert s == 202 and len(job.goi) == 2
        sk = goi(m, "GET", f"/lo/{lo}")[1]["data"]["su_kien"]
        loai = [x["loai"] for x in sk]
        assert loai[-3:] == ["CHO_CHAY", "LOI", "CHO_CHAY"], loai
        assert sk[-2]["chi_tiet"] == {"buoc": "chay", "luat": "QUA_HAN", "tuoi_phut": sk[-2]["chi_tiet"]["tuoi_phut"]}
        assert sk[-2]["chi_tiet"]["tuoi_phut"] >= 30


def test_R1_04_de_xuat_het_han_cung_ghi_QUA_HAN_va_lo_dang_XONG_khong_bi_dong_vao(monkeypatch):
    with _may() as (m, job):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        assert goi(m, "POST", f"/lo/{lo}/de-xuat", {})[0] == 202
        _DongHo(monkeypatch, 31)
        assert goi(m, "POST", f"/lo/{lo}/de-xuat", {})[0] == 202
        loai = [x["loai"] for x in goi(m, "GET", f"/lo/{lo}")[1]["data"]["su_kien"]]
        assert loai[-3:] == ["CHO_DE_XUAT", "LOI", "CHO_DE_XUAT"], loai
        lo2 = tao(m)
        tai(m, lo2, "ri.csv", RI)
        with psycopg.connect(dsn_test(), autocommit=True) as c:
            L.them_su_kien(c, lo2, "XONG", {}, actor="job")
        assert goi(m, "GET", f"/lo/{lo2}")[1]["data"]["qua_han"] is False                # XONG cũ ⛔ phải "quá hạn"


def test_R1_07_ma_job_chi_la_ten_lan_chay_ngan_khong_lo_project():
    class JobDict:
        def __call__(self, lo_id, buoc):
            return {"thao_tac": "projects/du-an-bi-mat/locations/vung-x/operations/op-1",
                    "execution": "projects/du-an-bi-mat/locations/vung-x/jobs/fls-staging-lo/executions/fls-staging-lo-abc12"}
    with _may(goi_job=JobDict()) as (m, _):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert s == 202 and j["data"]["ma_job"] == "fls-staging-lo-abc12"
        assert "du-an-bi-mat" not in json.dumps(j) and "projects" not in json.dumps(j)
    class JobChuoiDai:
        def __call__(self, lo_id, buoc):
            return "projects/p/locations/r/jobs/j/executions/j-xyz99"
    with _may(goi_job=JobChuoiDai()) as (m, _):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        assert goi(m, "POST", f"/lo/{lo}/chay", {})[1]["data"]["ma_job"] == "j-xyz99"
    class JobLa:
        def __call__(self, lo_id, buoc):
            return 12345
    with _may(goi_job=JobLa()) as (m, _):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        assert goi(m, "POST", f"/lo/{lo}/chay", {})[1]["data"]["ma_job"] is None             # ⛔ số/dict lạ ⇒ bỏ


# ══ WO-431 · làn C — chọn HỌ · đổi họ · từ chối bản ═══════════════════════════════════════════════════════════════
def test_W431_bang_tuyen_co_muoi_mot_tuyen_lo_gom_hai_tuyen_moi_cua_WO431_khong_nho_tran_8MiB():
    # gộp 4A1 × 4A3 (orchestrator 02/12): hai tuyến Agent 3 dưới `/lo/{id}/…` là tuyến CỦA A3 — bài ở tests/api/test_luat_tuyen_pg.py
    lo = [t for t in bang_tuyen.BANG_TUYEN if (t.duong[len(V):] == "/lo" or t.duong[len(V):].startswith("/lo/"))
          and t.ham not in ("de_xuat_a3", "quyet_a3")]
    moi = {(t.phuong_thuc, t.duong[len(V):]) for t in lo}
    assert len(lo) == 11 and {("POST", "/lo/{lo_id}/tep/{tep_id}/ho"), ("POST", "/lo/{lo_id}/anh-xa/{van_tay}/tu-choi")} <= moi        # 11 = 8 (WO-423) + 2 (WO-431) + `giao-dich` (4A1)
    assert [t.duong for t in lo if t.than_toi_da is not None] == [f"{V}/lo/{{lo_id}}/tep"]        # ⛔ tuyến mới nới trần
    assert bang_tuyen.kiem_bang_tuyen() == []


def test_W431_tai_tep_ho_goi_y_vao_TAI_TEP_va_GET_tra_ho_goi_y_moi_tep():
    with _may() as (m, _):
        lo = tao(m)
        s, j = goi(m, "POST", f"/lo/{lo}/tep", {"ten": "a.csv", "noi_dung_b64": b64(MOI_1), "ho_goi_y": "p100"})
        assert s == 201
        s2, j2 = tai(m, lo, "b.csv", MOI_2)                                          # không gửi ⇒ None
        assert s2 == 201
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert {t["ten"]: t["ho_goi_y"] for t in d["tep"]} == {"a.csv": "p100", "b.csv": None}
        assert [x["chi_tiet"]["ho_goi_y"] for x in d["su_kien"] if x["loai"] == "TAI_TEP"] == ["p100", None]


@pytest.mark.parametrize("ho", ["fps", "BANK", "", 5, ["bank"]])
def test_W431_tai_tep_ho_goi_y_sai_400_va_0_tep(ho):
    with _may() as (m, _):
        lo = tao(m)
        s, j = goi(m, "POST", f"/lo/{lo}/tep", {"ten": "a.csv", "noi_dung_b64": b64(MOI_1), "ho_goi_y": ho})
        assert (s, j["error"]["code"]) == (400, "FLS-BAD-REQUEST") and "ho_goi_y" in j["error"]["detail"]
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["tep"] == []


def test_W431_doi_ho_200_ghi_DOI_HO_actor_tu_the_va_GET_thay_ho_moi_trang_thai_khong_doi():
    with _may() as (m, _):
        lo = tao(m)
        _, j = tai(m, lo, "a.csv", MOI_1)
        tep = j["data"]["tep_id"]
        s, r = goi(m, "POST", f"/lo/{lo}/tep/{tep}/ho", {"ho_goi_y": "h1000"})
        assert s == 200 and r["data"] == {"tep_id": tep, "ho_goi_y": "h1000"}
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["tep"][0]["ho_goi_y"] == "h1000" and d["trang_thai"] == "TAI_TEP"      # ⛔ "DOI_HO"
        assert d["su_kien"][-1]["loai"] == "DOI_HO" and d["su_kien"][-1]["actor"] == NGUOI
        assert goi(m, "POST", f"/lo/{lo}/tep/{tep}/ho", {"ho_goi_y": None})[0] == 200    # về "để máy đoán"
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["tep"][0]["ho_goi_y"] is None


def test_W431_doi_ho_loi_co_ten():
    with _may() as (m, _):
        lo, lo2 = tao(m), tao(m)
        _, j = tai(m, lo, "a.csv", MOI_1)
        _, k = tai(m, lo2, "b.csv", MOI_2)
        tep = j["data"]["tep_id"]
        for duong, than, mong in ((f"/lo/{lo}/tep/{tep}/ho", {"ho_goi_y": "fps"}, (400, "FLS-BAD-REQUEST")),
                                  (f"/lo/{lo}/tep/{tep}/ho", {}, (400, "FLS-BAD-REQUEST")),                   # thiếu khoá ≠ None
                                  (f"/lo/{lo}/tep/{tep}/ho", {"ho_goi_y": "bank", "actor": "x"}, (400, "FLS-BAD-REQUEST")),
                                  (f"/lo/{lo}/tep/999999999/ho", {"ho_goi_y": "bank"}, (404, "FLS-LO-KHONG-CO")),
                                  (f"/lo/{lo}/tep/{k['data']['tep_id']}/ho", {"ho_goi_y": "bank"}, (404, "FLS-LO-KHONG-CO")),
                                  (f"/lo/999999999/tep/{tep}/ho", {"ho_goi_y": "bank"}, (404, "FLS-LO-KHONG-CO")),
                                  (f"/lo/{lo}/tep/abc/ho", {"ho_goi_y": "bank"}, (400, "FLS-BAD-REQUEST"))):
            s, r = goi(m, "POST", duong, than)
            assert (s, r["error"]["code"]) == mong, (duong, than, s, r)
        assert [x["loai"] for x in goi(m, "GET", f"/lo/{lo}")[1]["data"]["su_kien"]] == ["TAO", "TAI_TEP"]          # 0 DOI_HO


def test_W431_doi_ho_cua_chi_doc_403():
    with _may(ghi=False) as (m, _):
        s, j = goi(m, "POST", "/lo/1/tep/1/ho", {"ho_goi_y": "bank"})
        assert (s, j["error"]["code"]) == (403, "FLS-CHE-DO-DOC")


def test_W431_tu_choi_ban_da_duyet_ghi_TU_CHOI_nhan_ve_KHUON_MOI_va_chay_bi_chan():
    with _may() as (m, job):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1, ho="bank")
        vt = _van_tay(MOI_1)
        assert goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_cho(MOI_1)})[0] == 201
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["tep"][0]["nhan"]["ket"] == "DA_DUYET"
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/tu-choi", {})
        assert s == 200 and j["data"]["trang_thai"] == "TU_CHOI" and j["data"]["phien_ban"] == 2 and j["data"]["van_tay"] == vt
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["tep"][0]["nhan"]["ket"] == "KHUON_MOI"                              # ⛔ gỡ được bản sai (tải lại ⛔ tự DA_DUYET)
        assert d["anh_xa"][0]["trang_thai"] == "TU_CHOI"
        s, j = goi(m, "POST", f"/lo/{lo}/chay", {})
        assert (s, j["error"]["code"]) == (409, "FLS-LO-CON-KHUON-MOI") and job.goi == []
        with psycopg.connect(dsn_test(), autocommit=True) as c:                         # kho: actor = người trong thẻ, bản gốc còn
            r = c.execute("SELECT b.phien_ban, b.actor, d.gia_tri->>'trang_thai' FROM fls_cau_hinh_ban b JOIN fls_cau_hinh_dong d "
                          "USING (ban_id) WHERE b.bang = %s ORDER BY b.phien_ban", (K.TIEN_TO_BANG_CAU_HINH + K.khoa_ban("bank", vt),)).fetchall()
        assert [x[2] for x in r] == ["DA_DUYET", "TU_CHOI"] and r[1][1] == NGUOI


def test_W431_tu_choi_ban_de_xuat_va_duyet_lai_sau_tu_choi_van_duoc_neu_XANH():
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1, ho="bank")
        vt = _van_tay(MOI_1)
        with psycopg.connect(dsn_test(), autocommit=True) as c:
            L.luu_ban_anh_xa(c, ban_cho(MOI_1), actor="job")                             # bản DE_XUAT do Job ghi
        assert goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/tu-choi", {})[0] == 200
        assert goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_cho(MOI_1)})[0] == 201      # duyệt bản MỚI
        assert goi(m, "GET", f"/lo/{lo}")[1]["data"]["tep"][0]["nhan"]["ket"] == "DA_DUYET"


def test_W431_tu_choi_loi_co_ten():
    with _may() as (m, _):
        lo = tao(m)
        tai(m, lo, "a.csv", MOI_1)
        vt, la = _van_tay(MOI_1), _van_tay(MOI_2)
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/tu-choi", {})                       # khuôn CÓ ở lô nhưng chưa có bản nào
        assert (s, j["error"]["code"]) == (404, "FLS-LO-CHUA-CO-BAN")
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{la}/tu-choi", {})                       # vân tay ⛔ thuộc tệp nào của lô
        assert (s, j["error"]["code"]) == (404, "FLS-LO-KHUON-LA")
        assert goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_cho(MOI_1)})[0] == 201
        assert goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/tu-choi", {})[0] == 200
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/tu-choi", {})                       # đã TU_CHOI rồi
        assert (s, j["error"]["code"]) == (409, "FLS-LO-DA-TU-CHOI")
        s, j = goi(m, "POST", "/lo/999999999/anh-xa/" + vt + "/tu-choi", {})
        assert (s, j["error"]["code"]) == (404, "FLS-LO-KHONG-CO")
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/abc/tu-choi", {})
        assert (s, j["error"]["code"]) == (400, "FLS-BAD-REQUEST")
    with _may(ghi=False) as (m, _):
        s, j = goi(m, "POST", f"/lo/1/anh-xa/{vt}/tu-choi", {})
        assert (s, j["error"]["code"]) == (403, "FLS-CHE-DO-DOC")


def test_W431_doi_ho_sau_QUA_HAN_khong_lam_moi_tuoi_su_kien_cuoi(monkeypatch):
    with _may() as (m, job):
        lo = tao(m)
        tai(m, lo, "ri.csv", RI)
        _, j = tai(m, lo, "b.csv", MOI_1, ho="bank")
        assert goi(m, "POST", f"/lo/{lo}/anh-xa/{_van_tay(MOI_1)}/duyet", {"ban": ban_cho(MOI_1)})[0] == 201      # có bản ĐÃ DUYỆT ⇒ `chay` mới qua được cửa 409
        assert goi(m, "POST", f"/lo/{lo}/chay", {})[0] == 202 and job.goi == [(lo, "chay")]
        _DongHo(monkeypatch, 31)
        # DOI_HO là sự kiện MỚI nhất — nhưng ⛔ phải làm "tươi" lại dòng CHO_CHAY cũ (tuổi tính từ sự kiện ĐỔI TRẠNG THÁI)
        goi(m, "POST", f"/lo/{lo}/tep/{j['data']['tep_id']}/ho", {"ho_goi_y": "bank"})
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["trang_thai"] in ("CHO_CHAY",) and d["qua_han"] is True
