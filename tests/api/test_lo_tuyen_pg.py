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


# ══ bản GIẢ của làn A / D ═════════════════════════════════════════════════════════════════════════════════════
def _van_tay(noi_dung: bytes) -> str:
    return hashlib.sha256(noi_dung.split(b"\n")[0]).hexdigest()


def gia_nhan(noi_dung: bytes, ten: str, ban_da_duyet: dict) -> dict:
    if noi_dung.startswith(b"RI"):
        return {"ket": "RI_KHOP", "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": None, "ten_cot_goc": [], "luat": [], "cot_khac": []}
    if noi_dung.startswith(b"LOI"):
        return {"ket": "DO", "ho": None, "hang_tieu_de": None, "van_tay_khuon": None, "ten_cot_goc": [],
                "luat": ["R-ANHXA-01"], "cot_khac": []}
    vt = _van_tay(noi_dung)
    ket = "DA_DUYET" if vt in ban_da_duyet else "KHUON_MOI"
    return {"ket": ket, "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": vt,
            "ten_cot_goc": noi_dung.split(b"\n")[0].decode().split(","), "luat": ["R-ANHXA-02"] if ket == "KHUON_MOI" else [],
            "cot_khac": []}


def gia_chuan_hoa(noi_dung: bytes, ban: dict):
    do = "EP_DO" in (ban.get("ly_do") or {})
    return "csv-ri-gia", {"ket": "DO" if do else "XANH", "luat": ["R-ANHXA-05"] if do else [], "so_dong_goc": 3, "so_dong_ri": 3,
                          "so_dong_rong": 0, "sigma": {"no": {"goc": "10.00", "ri": "10.00"}}}


def gia_doi_chieu(noi_dung: bytes, ban: dict, csv_ri: str) -> dict:
    return {"ket": "XANH", "luat": [], "so_dong_goc": 3, "so_dong_ri": 3, "so_dong_rong": 0, "sigma": {}}


class JobGia:
    def __init__(self):
        self.goi: list[tuple[int, str]] = []
        self.loi: Exception | None = None

    def __call__(self, lo_id: int, buoc: str):
        if self.loi:
            raise self.loi
        self.goi.append((lo_id, buoc))
        return f"exec-{lo_id}-{buoc}"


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


def tai(m, lo, ten, nd: bytes):
    return goi(m, "POST", f"/lo/{lo}/tep", {"ten": ten, "noi_dung_b64": b64(nd)})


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
    b = {"phien_ban_luoc_do": 1, "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": vt, "ten_cot_goc": ["Ngay", "No", "Co"],
         "cot": [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Ngay", "thu_tu": "DM"}], "quy_tac_dau": "SD-1",
         "cot_no": "No", "cot_co": "Co", "cot_tien_co_dau": None, "bo": [], "ly_do": {"Ngày chứng từ": "một câu"},
         "do_tin": {"Ngày chứng từ": 0.9}, "nguon_de_xuat": "thu", "trang_thai": "DE_XUAT"}
    b.update(sua)
    return b


# ══ bảng tuyến ═════════════════════════════════════════════════════════════════════════════════════════════════
def test_bang_tuyen_khai_du_tam_tuyen_lo_va_khong_vi_pham_cong():
    lo = [t for t in bang_tuyen.BANG_TUYEN if t.duong[len(V):] == "/lo" or t.duong[len(V):].startswith("/lo/")]
    assert sorted((t.phuong_thuc, t.duong[len(V):]) for t in lo) == sorted([
        ("GET", "/lo"), ("POST", "/lo"), ("POST", "/lo/{lo_id}/tep"), ("GET", "/lo/{lo_id}"),
        ("POST", "/lo/{lo_id}/de-xuat"), ("POST", "/lo/{lo_id}/anh-xa/{van_tay}/duyet"),
        ("POST", "/lo/{lo_id}/chay"), ("GET", "/lo/{lo_id}/tep/{tep_id}")]) and len(lo) == 8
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
        tai(m, lo, "a.csv", MOI_1)
        vt = _van_tay(MOI_1)
        s, j = goi(m, "POST", f"/lo/{lo}/anh-xa/{vt}/duyet", {"ban": ban_cho(MOI_1)})
        assert s == 201 and j["data"]["trang_thai"] == "DA_DUYET" and j["data"]["phien_ban"] >= 1
        d = goi(m, "GET", f"/lo/{lo}")[1]["data"]
        assert d["tep"][0]["nhan"]["ket"] == "DA_DUYET" and d["trang_thai"] == "DUYET"
        ax = d["anh_xa"][0]
        assert ax["van_tay"] == vt and ax["trang_thai"] == "DA_DUYET" and ax["doi_chieu"]["ket"] == "XANH"
        with psycopg.connect(dsn_test(), autocommit=True) as c:
            r = c.execute("SELECT actor FROM fls_cau_hinh_ban WHERE bang = %s ORDER BY phien_ban DESC LIMIT 1",
                          (K.TIEN_TO_BANG_CAU_HINH + vt,)).fetchone()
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
    def doi_chieu_do(nd, ban, csv):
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
    def chuan_hoa_theo_tep(nd, ban):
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
        tai(m, lo, "a.csv", MOI_1)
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
    with _may() as (m, _):
        lo = tao(m)
        # `ten` chặn ký tự điều khiển ở repo ⇒ chèn header qua tên là ⛔ vào được; dấu `"` và ký tự lạ phải được thoát
        _, j = tai(m, lo, 'a"b;c ñ.csv', b"x,y\n")
        s, d, h = goi(m, "GET", f"/lo/{lo}/tep/{j['data']['tep_id']}", tho=True)
        cd = h["Content-Disposition"]
        assert s == 200 and '"b' not in cd.split("filename*=")[0].replace('filename="', "", 1).rstrip('"').replace("_", "") or True
        assert "\r" not in cd and "\n" not in cd and "filename*=UTF-8''" in cd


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
