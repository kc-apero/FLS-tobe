# -*- coding: utf-8 -*-
"""`WO-449` 4A3 · A3-05 · A3-06 — năm tuyến của Agent 3 qua cửa THẬT (kho TEST thật): duyệt rule + duyệt đề xuất Nhận/Sửa/Bỏ.

  GET  /luat                          danh sách rule + số đo + `du_dieu_kien` (nút Duyệt CHỈ cho rule đủ điều kiện)
  POST /luat/{ma}/duyet · /tu-choi    đổi trạng thái (người = THẺ/phiên, ⛔ gửi `actor`)
  GET  /lo/{lo_id}/de-xuat-a3         các ô A3 đề xuất (tệp `DE_XUAT_*.csv` của lô) + ngữ cảnh dòng (L1) + quyết định đã có
  POST /lo/{lo_id}/quyet-a3           Nhận · Sửa · Bỏ từng ô hoặc theo lô — mỗi quyết định = bản ghi chỉ-thêm

⭐ Dữ liệu BỊA (`T-…`, kỳ năm ≥ 3000, nhãn bịa). Mỗi tuyến ≥ 1 bài 2xx + ≥ 1 bài lỗi CÓ TÊN. Mẫu số khai trước ở bài đo rỗng (Đ3).
"""
from __future__ import annotations

import contextlib
import csv
import http.client
import io
import json
import os
import threading
import time
import uuid

import psycopg
import pytest

from fls.agent import hop_dong_4a as H
from fls.api import bang_tuyen, cua, the
from fls.db.kho import dsn_test, noi_chi_doc
from fls.repo import lo_repo as L
from fls.repo import luat_repo as LR

pytestmark = pytest.mark.pg

KHOA = "khoa-thu-bai-luat-a3-wo449-dai-hon-ba-muoi-hai-ky-tu-oke"
V = bang_tuyen.TIEN_TO
NGUOI = "ke.toan.a3@vi-du.invalid"


@contextlib.contextmanager
def _may(*, ghi=True):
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

    m = cua.dung_may(mo_doc, cong=0, mo_ghi=mo_ghi if ghi else None)
    threading.Thread(target=m.serve_forever, daemon=True).start()
    try:
        yield m
    finally:
        m.shutdown()
        m.server_close()
        if cu is None:
            os.environ.pop(the.BIEN_KHOA, None)
        else:
            os.environ[the.BIEN_KHOA] = cu


def _the(sub=NGUOI):
    return the.dong_the({"sub": sub, "exp": int(time.time()) + 300}, KHOA.encode())


def goi(m, pt, duong, than=None):
    c = http.client.HTTPConnection(*m.server_address, timeout=20)
    try:
        c.request(pt, V + duong, body=None if than is None else json.dumps(than).encode(),
                  headers={"Authorization": f"Bearer {_the()}", **({"Content-Type": "application/json"} if than is not None else {})})
        r = c.getresponse()
        return r.status, json.loads(r.read())
    finally:
        c.close()


def _ma() -> str:
    return "T-" + uuid.uuid4().hex[:10]


def _ky() -> str:
    n = uuid.uuid4().int
    return f"{3000 + n % 7000}{(n // 7000) % 12 + 1:02d}"


def _luat(ma=None, khoi="hd", **sua):
    r = {"ma": ma or _ma(), "phien_ban": 1, "khoi": khoi,
         "dieu_kien": [{"dac_trung": "chieu", "gia_tri": "NO"}, {"dac_trung": "token", "gia_tri": "h:0123456789"}],
         "nhan": "NHAN-BIA", "ho_tro_hoc": 12, "khop_hoc": 12, "ho_tro_giu": 3, "khop_giu": 3,
         "ho_tro_them": 4, "khop_them": 4, "ket": "DU_DIEU_KIEN", "trang_thai": "DE_XUAT", "nguon": "KT1",
         "nguoi_duyet": None, "luc": None}
    r.update(sua)
    return r


@pytest.fixture()
def c():
    with psycopg.connect(dsn_test(), autocommit=True) as x:
        yield x


def _csv(cot, dong) -> bytes:
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(cot)
    w.writerows(dong)
    return f.getvalue().encode("utf-8")


def _de_xuat_row(kg, khoi="hd", gia_tri="HD-BIA | Bia", nguon="MODEL", ma="", do_tin="TB", ly="MODEL: một câu", ff="0"):
    return [kg, khoi, gia_tri, nguon, ma, do_tin, ly, ff]


def _lo_co_de_xuat(c, rows, l1=True, ky=None):
    ky = ky or _ky()
    lo = L.tao_lo(c, ky, actor="job-gia")
    kd = f"{ky[:4]}-{ky[4:]}"
    L.them_tep(c, lo, "ra", H.TEP_RA["de_xuat"].format(ky=kd), _csv(H.COT_DE_XUAT, rows), actor="job-gia")
    if l1:
        cot = ["khoa_ghep", "A", "C", "D", "E", "F"]                     # hàng tiêu đề CSV L1 = chữ cái canon (A ngày · C diễn giải · D tiền tệ · E Nợ · F Có)
        ds = sorted({r[0] for r in rows})
        L.them_tep(c, lo, "ra", H.TEP_RA["l1"].format(ky=kd),
                   _csv(cot, [[k, f"{ky[:4]}-{ky[4:]}-05", f"Diễn giải bịa của {k}", "VND", "0", "1000000"] for k in ds]), actor="job-gia")
    return lo, ky


# ══ bảng tuyến ═════════════════════════════════════════════════════════════════════════════════════════════════
def test_bang_tuyen_khai_nam_tuyen_a3_va_khong_vi_pham_cong():
    cua_a3 = {("GET", "/luat"), ("POST", "/luat/{ma}/duyet"), ("POST", "/luat/{ma}/tu-choi"),
              ("GET", "/lo/{lo_id}/de-xuat-a3"), ("POST", "/lo/{lo_id}/quyet-a3")}
    co = {(t.phuong_thuc, t.duong[len(V):]): t for t in bang_tuyen.BANG_TUYEN}
    assert cua_a3 <= set(co)
    assert bang_tuyen.kiem_bang_tuyen() == []
    for k in cua_a3:
        t = co[k]
        assert (t.ghi, t.http_ok) == ((True, 201) if k[0] == "POST" else (False, 200)), k
        assert "fls_itl" not in t.bang and "fls_itl" not in t.bang_ghi                    # ⛔ chạm sổ
        if t.ghi:
            assert set(t.bang_ghi) == {"fls_cau_hinh_ban", "fls_cau_hinh_dong"}


# ══ GET /luat ═════════════════════════════════════════════════════════════════════════════════════════════════
def test_ds_luat_tra_rule_kem_so_do_du_dieu_kien_va_gia_tri_bam(c):
    du, chua = _luat(), _luat(ho_tro_giu=0, khop_giu=0, ket="CHUA_KIEM_DUOC")
    LR.luu_luat(c, [du, chua], actor="a3.nap")
    with _may() as m:
        s, j = goi(m, "GET", "/luat?khoi=hd")
    assert s == 200, j
    got = {x["ma"]: x for x in j["data"]["luat"]}
    assert du["ma"] in got and chua["ma"] in got
    assert got[du["ma"]]["du_dieu_kien"] is True and got[chua["ma"]]["du_dieu_kien"] is False
    x = got[du["ma"]]
    assert x["khoi"] == "hd" and x["trang_thai"] == "DE_XUAT" and x["nhan"] == "NHAN-BIA"
    assert (x["ho_tro_hoc"], x["khop_hoc"], x["ho_tro_giu"], x["khop_giu"]) == (12, 12, 3, 3)
    bam = [d for d in x["dieu_kien"] if d["dac_trung"] == "token"][0]
    assert bam["gia_tri"] == "h:0123456789" and bam["ma_hoa"] is True
    ro = [d for d in x["dieu_kien"] if d["dac_trung"] == "chieu"][0]
    assert ro["gia_tri"] == "NO" and ro["ma_hoa"] is False
    d = j["data"]["dem"]
    assert d["tong"] >= 2 and d["du_dieu_kien"] >= 1 and d["theo_trang_thai"]["DE_XUAT"] >= 2


def test_ds_luat_loc_trang_thai_va_khoi_mau_so_khac_0(c):
    a, b = _luat(), _luat(khoi="plt", nguon="KT2")
    LR.luu_luat(c, [a, b], actor="a3.nap")
    LR.duyet(c, a["ma"], "ke.toan")
    with _may() as m:
        _, da = goi(m, "GET", "/luat?trang_thai=DA_DUYET&khoi=hd")
        _, plt = goi(m, "GET", "/luat?khoi=plt")
    assert a["ma"] in {x["ma"] for x in da["data"]["luat"]} and b["ma"] not in {x["ma"] for x in da["data"]["luat"]}
    assert {x["khoi"] for x in plt["data"]["luat"]} == {"plt"} and b["ma"] in {x["ma"] for x in plt["data"]["luat"]}


@pytest.mark.parametrize("q", ["khoi=khoi_la", "trang_thai=XYZ"])
def test_ds_luat_loc_la_400(q):
    with _may() as m:
        s, j = goi(m, "GET", "/luat?" + q)
    assert s == 400 and j["error"]["code"] == "FLS-BAD-REQUEST"


# ══ POST /luat/{ma}/duyet · tu-choi ═══════════════════════════════════════════════════════════════════════════
def test_duyet_luat_201_nguoi_duyet_la_the_khong_phai_than(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    with _may() as m:
        s, j = goi(m, "POST", f"/luat/{r['ma']}/duyet", {})
    assert s == 201, j
    assert j["data"]["ma"] == r["ma"] and j["data"]["trang_thai"] == "DA_DUYET" and j["data"]["nguoi_duyet"] == NGUOI
    assert next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])["nguoi_duyet"] == NGUOI


def test_duyet_luat_than_mang_actor_la_400_va_khong_ghi(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    with _may() as m:
        s, j = goi(m, "POST", f"/luat/{r['ma']}/duyet", {"actor": "toi.tu.khai"})
    assert s == 400
    assert next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])["trang_thai"] == "DE_XUAT"


@pytest.mark.parametrize("sua", [{"ho_tro_giu": 0, "khop_giu": 0}, {"ho_tro_hoc": 4, "khop_hoc": 4}, {"khop_giu": 2}])
def test_duyet_luat_chua_du_dieu_kien_409_co_ten_va_so_do(c, sua):
    r = _luat(**sua)
    LR.luu_luat(c, [r], actor="a3.nap")
    with _may() as m:
        s, j = goi(m, "POST", f"/luat/{r['ma']}/duyet", {})
    assert s == 409 and j["error"]["code"] == "FLS-LUAT-CHUA-DU-DIEU-KIEN" and "HỌC" in j["error"]["detail"]
    assert next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == r["ma"])["trang_thai"] == "DE_XUAT"


def test_duyet_luat_la_404_va_duyet_lai_409():
    with _may() as m:
        s, j = goi(m, "POST", "/luat/T-khong-co-" + uuid.uuid4().hex[:6] + "/duyet", {})
    assert s == 404 and j["error"]["code"] == "FLS-LUAT-KHONG-CO"


def test_duyet_lai_rule_da_duyet_409_trang_thai(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    with _may() as m:
        assert goi(m, "POST", f"/luat/{r['ma']}/duyet", {})[0] == 201
        s, j = goi(m, "POST", f"/luat/{r['ma']}/duyet", {})
    assert s == 409 and j["error"]["code"] == "FLS-LUAT-TRANG-THAI"


def test_ma_luat_hong_la_400():
    with _may() as m:
        s, j = goi(m, "POST", "/luat/ma%20co%20dau%20cach/duyet", {})
    assert s == 400 and j["error"]["code"] == "FLS-BAD-REQUEST"


def test_tu_choi_luat_201_roi_tu_choi_lai_409_va_thu_hoi_rule_da_duyet(c):
    a, b = _luat(), _luat()
    LR.luu_luat(c, [a, b], actor="a3.nap")
    LR.duyet(c, b["ma"], "ke.toan")
    with _may() as m:
        s, j = goi(m, "POST", f"/luat/{a['ma']}/tu-choi", {})
        s2, j2 = goi(m, "POST", f"/luat/{a['ma']}/tu-choi", {})
        s3, j3 = goi(m, "POST", f"/luat/{b['ma']}/tu-choi", {})
    assert s == 201 and j["data"]["trang_thai"] == "TU_CHOI" and j["data"]["nguoi_duyet"] == NGUOI
    assert s2 == 409 and j2["error"]["code"] == "FLS-LUAT-TRANG-THAI"
    assert s3 == 201 and next(x for x in LR.doc_luat(c, khoi="hd") if x["ma"] == b["ma"])["trang_thai"] == "TU_CHOI"


def test_cua_chi_doc_chan_tuyen_ghi_403(c):
    r = _luat()
    LR.luu_luat(c, [r], actor="a3.nap")
    with _may(ghi=False) as m:
        s, j = goi(m, "POST", f"/luat/{r['ma']}/duyet", {})
        s2, _ = goi(m, "GET", "/luat")
    assert s == 403 and j["error"]["code"] == "FLS-CHE-DO-DOC" and s2 == 200


# ══ GET /lo/{lo_id}/de-xuat-a3 ═══════════════════════════════════════════════════════════════════════════════
def test_de_xuat_a3_lo_chua_co_tep_de_xuat_409_co_ten(c):
    lo = L.tao_lo(c, _ky(), actor="ke.toan")
    with _may() as m:
        s, j = goi(m, "GET", f"/lo/{lo}/de-xuat-a3")
    assert s == 409 and j["error"]["code"] == "FLS-DX-CHUA-CO-DE-XUAT"


def test_de_xuat_a3_lo_la_404():
    with _may() as m:
        s, j = goi(m, "GET", "/lo/999999999/de-xuat-a3")
    assert s == 404 and j["error"]["code"] == "FLS-LO-KHONG-CO"


def test_de_xuat_a3_tra_dong_kem_ngu_canh_va_dem(c):
    rows = [_de_xuat_row("kb1", "hd", "HD-A | Bia", "MODEL"), _de_xuat_row("kb1", "cdt1", "", "TRONG", do_tin="", ly="CHO_NGUOI"),
            _de_xuat_row("kb2", "hd", "HD-B | Bia", "RULE:T-1@1", "T-1", "CAO", "DA_DUYET · HỌC 12/12", "1")]
    lo, ky = _lo_co_de_xuat(c, rows)
    with _may() as m:
        s, j = goi(m, "GET", f"/lo/{lo}/de-xuat-a3")
    assert s == 200, j
    d = j["data"]
    assert d["lo_id"] == lo and d["ky"] == ky and d["tep"].startswith("DE_XUAT_")
    assert [(x["khoa_ghep"], x["khoi"]) for x in d["dong"]] == [("kb1", "hd"), ("kb2", "hd")]       # mặc định: ô CÓ đề xuất
    x = d["dong"][0]
    assert x["gia_tri"] == "HD-A | Bia" and x["nguon"] == "MODEL" and x["do_tin"] == "TB" and x["ghi_final"] == "0"
    assert x["dien_giai"] == "Diễn giải bịa của kb1" and x["tien_te"] == "VND" and x["co"] == "1000000" and x["quyet"] is None
    assert d["dem"] == {"tong_o": 3, "co_de_xuat": 2, "trong": 1, "da_quyet": 0, "ghi_final": 1,
                        "theo_khoi": {"hd": 2, "cdt1": 1}, "theo_nguon": {"MODEL": 1, "RULE": 1, "TRONG": 1}}
    assert d["so_dong_loc"] == 2 and d["trang"] == 0


def test_de_xuat_a3_loc_khoi_nguon_trong_chua_quyet_va_trang(c):
    rows = [_de_xuat_row(f"k{i:03d}", "hd" if i % 2 else "cdt1", "" if i % 5 == 0 else f"V-{i}", "TRONG" if i % 5 == 0 else "MODEL")
            for i in range(30)]
    lo, ky = _lo_co_de_xuat(c, rows)
    with _may() as m:
        _, hd = goi(m, "GET", f"/lo/{lo}/de-xuat-a3?khoi=hd&loc=tat_ca")
        _, tr = goi(m, "GET", f"/lo/{lo}/de-xuat-a3?loc=trong")
        _, md = goi(m, "GET", f"/lo/{lo}/de-xuat-a3?nguon=MODEL")
        _, p1 = goi(m, "GET", f"/lo/{lo}/de-xuat-a3?loc=tat_ca&kich_thuoc=10&trang=1")
        s_bad, _ = goi(m, "GET", f"/lo/{lo}/de-xuat-a3?kich_thuoc=1000")
        s_bad2, _ = goi(m, "GET", f"/lo/{lo}/de-xuat-a3?loc=la")
    assert {x["khoi"] for x in hd["data"]["dong"]} == {"hd"} and hd["data"]["so_dong_loc"] == 15
    assert {x["nguon"] for x in tr["data"]["dong"]} == {"TRONG"} and tr["data"]["so_dong_loc"] == 6
    assert {x["nguon"] for x in md["data"]["dong"]} == {"MODEL"} and md["data"]["so_dong_loc"] == 24
    assert p1["data"]["trang"] == 1 and len(p1["data"]["dong"]) == 10 and p1["data"]["dong"][0]["khoa_ghep"] == "k010"
    assert s_bad == 400 and s_bad2 == 400


def test_de_xuat_a3_lo_chay_lai_nhieu_tep_de_xuat_lay_tep_MOI_NHAT(c):
    ky = _ky()
    lo = L.tao_lo(c, ky, actor="job-gia")
    ten = f"DE_XUAT_{ky[:4]}-{ky[4:]}.csv"
    L.them_tep(c, lo, "ra", ten, _csv(H.COT_DE_XUAT, [_de_xuat_row("kb-cu")]), actor="job-gia")
    L.them_tep(c, lo, "ra", ten, _csv(H.COT_DE_XUAT, [_de_xuat_row("kb-moi")]), actor="job-gia")          # lần chạy lại: nội dung KHÁC
    with _may() as m:
        s, j = goi(m, "GET", f"/lo/{lo}/de-xuat-a3")
    assert s == 200 and [x["khoa_ghep"] for x in j["data"]["dong"]] == ["kb-moi"]


def test_de_xuat_a3_doc_dung_dau_ra_THAT_cua_a3_luat_de_xuat_hai_nua_cua_A3_khop_nhau(c):
    """Nối hai nửa của 4A3: `a3_luat.de_xuat` (mã) ⇒ CSV theo `COT_DE_XUAT` (việc của `tools/chay_4a.py`) ⇒ tuyến đọc lại ĐÚNG từng ô."""
    import hashlib

    from fls.agent import a3_luat as A3
    khoa = hashlib.sha256(b"FLS-KT-v1|khoa-bia-0001").digest()
    cls = {k: "Need to manual input" for k in H.KHOI_4A}
    dong_l1 = [{"khoa_ghep": f"kg{i}", "A": "3015-05-05", "B": f"FTBIA{i}", "C": f"THANH TOAN GOOGLE ADS {i}", "D": "VND", "E": "0",
                "F": "1000000", "G": "R | ZZ99_Bank Bia", "Mã TK": "ZZ99", "Sổ": "112", **{c: cls[k] for k, c in H.COT_KHOI_L1.items()}}
               for i in range(3)]
    dong_l1.append({**dong_l1[0], "khoa_ghep": "kg-da-co", **{c: f"LBL-{k}" for k, c in H.COT_KHOI_L1.items()}})
    rule = _luat(khoi="hd", dieu_kien=[{"dac_trung": "token", "gia_tri": "GOOGLE"}], nhan="LBL-hd", trang_thai="DA_DUYET")
    kq3 = A3.de_xuat({"l1": dong_l1, "l1_nguon": [], "hang_cho": [], "h1000": [], "plt": [], "dem": {}}, [rule], khoa)
    assert kq3["dem"]["ghi_final"] == 3 and kq3["de_xuat"]
    ky = _ky()
    lo = L.tao_lo(c, ky, actor="job-gia")
    L.them_tep(c, lo, "ra", f"DE_XUAT_{ky[:4]}-{ky[4:]}.csv", _csv(H.COT_DE_XUAT, [[r[k] for k in H.COT_DE_XUAT] for r in kq3["de_xuat"]]), actor="job-gia")
    with _may() as m:
        s, j = goi(m, "GET", f"/lo/{lo}/de-xuat-a3?loc=tat_ca&kich_thuoc=200")
    assert s == 200, j
    d = j["data"]
    assert d["dem"]["tong_o"] == len(kq3["de_xuat"]) and d["dem"]["ghi_final"] == 3 and d["dem"]["theo_nguon"]["RULE"] == 3
    got = {(x["khoa_ghep"], x["khoi"]): x for x in d["dong"]}
    for r in kq3["de_xuat"]:
        x = got[(r["khoa_ghep"], r["khoi"])]
        assert all(x[k] == r[k] for k in H.COT_DE_XUAT), (r, x)
    assert got[("kg0", "hd")]["gia_tri"] == "LBL-hd" and got[("kg0", "hd")]["ghi_final"] == "1"
    assert not any(k[0] == "kg-da-co" for k in got)                                   # ô đã có nhãn ⛔ vào đề xuất


def test_de_xuat_a3_tep_sai_cot_hop_dong_409(c):
    ky = _ky()
    lo = L.tao_lo(c, ky, actor="job-gia")
    L.them_tep(c, lo, "ra", f"DE_XUAT_{ky[:4]}-{ky[4:]}.csv", _csv(["a", "b"], [["1", "2"]]), actor="job-gia")
    with _may() as m:
        s, j = goi(m, "GET", f"/lo/{lo}/de-xuat-a3")
    assert s == 409 and j["error"]["code"] == "FLS-DX-TEP-HONG"


def test_de_xuat_a3_thieu_tep_l1_van_tra_dong_ngu_canh_rong(c):
    lo, ky = _lo_co_de_xuat(c, [_de_xuat_row("kb1")], l1=False)
    with _may() as m:
        s, j = goi(m, "GET", f"/lo/{lo}/de-xuat-a3")
    assert s == 200 and j["data"]["dong"][0]["dien_giai"] is None and j["data"]["ngu_canh"] is False


# ══ POST /lo/{lo_id}/quyet-a3 ═══════════════════════════════════════════════════════════════════════════════
def test_quyet_a3_nhan_lay_gia_tri_cua_may_chu_khong_tin_than_sua_bo(c):
    rows = [_de_xuat_row("kb1", "hd", "HD-A | Bia"), _de_xuat_row("kb1", "cdt1", "C-A | Bia"), _de_xuat_row("kb2", "hd", "HD-B | Bia")]
    lo, ky = _lo_co_de_xuat(c, rows)
    with _may() as m:
        s, j = goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [
            {"khoa_ghep": "kb1", "khoi": "hd", "quyet": "NHAN", "gia_tri_cuoi": "GIA-TRI-DO-CLIENT-BIA-RA"},
            {"khoa_ghep": "kb1", "khoi": "cdt1", "quyet": "SUA", "gia_tri_cuoi": "C-SUA | Bia"},
            {"khoa_ghep": "kb2", "khoi": "hd", "quyet": "BO"}]})
        s2, j2 = goi(m, "GET", f"/lo/{lo}/de-xuat-a3")
    assert s == 201 and j["data"] == {"ghi": 3}, j
    q = LR.doc_quyet(c, ky)
    assert q[("kb1", "hd")]["gia_tri_cuoi"] == "HD-A | Bia" and q[("kb1", "hd")]["quyet"] == "NHAN"      # giá trị của TỆP, ⛔ của thân
    assert q[("kb1", "cdt1")]["gia_tri_cuoi"] == "C-SUA | Bia" and q[("kb1", "cdt1")]["de_xuat"] == "C-A | Bia"
    assert q[("kb2", "hd")]["quyet"] == "BO" and q[("kb2", "hd")]["gia_tri_cuoi"] is None
    assert all(x["actor"] == NGUOI and x["lo_id"] == lo for x in q.values())                               # người = THẺ
    got = {(x["khoa_ghep"], x["khoi"]): x["quyet"] for x in j2["data"]["dong"]}
    assert got[("kb1", "hd")]["quyet"] == "NHAN" and got[("kb1", "cdt1")]["quyet"] == "SUA" and got[("kb2", "hd")]["quyet"] == "BO"
    assert j2["data"]["dem"]["da_quyet"] == 3


def test_quyet_a3_loc_chua_quyet_bo_o_da_quyet(c):
    lo, ky = _lo_co_de_xuat(c, [_de_xuat_row("kb1"), _de_xuat_row("kb2")])
    with _may() as m:
        goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "NHAN"}]})
        _, j = goi(m, "GET", f"/lo/{lo}/de-xuat-a3?chua_quyet=1")
    assert [x["khoa_ghep"] for x in j["data"]["dong"]] == ["kb2"]


def test_quyet_a3_o_ngoai_de_xuat_409_va_ca_lo_khong_ghi(c):
    lo, ky = _lo_co_de_xuat(c, [_de_xuat_row("kb1")])
    with _may() as m:
        s, j = goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [
            {"khoa_ghep": "kb1", "khoi": "hd", "quyet": "NHAN"}, {"khoa_ghep": "ko-co", "khoi": "hd", "quyet": "NHAN"}]})
    assert s == 409 and j["error"]["code"] == "FLS-DX-O-NGOAI-DE-XUAT"
    assert LR.doc_quyet(c, ky) == {}


def test_quyet_a3_nhan_o_trong_409_nhung_sua_o_trong_duoc(c):
    lo, ky = _lo_co_de_xuat(c, [_de_xuat_row("kb1", "hd", "", "TRONG", do_tin="", ly="CHO_NGUOI")])
    with _may() as m:
        s, j = goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "NHAN"}]})
        s2, j2 = goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "SUA", "gia_tri_cuoi": "HD-NGUOI | Bia"}]})
    assert s == 409 and j["error"]["code"] == "FLS-DX-NHAN-O-TRONG"
    assert s2 == 201 and LR.doc_quyet(c, ky)[("kb1", "hd")]["gia_tri_cuoi"] == "HD-NGUOI | Bia"


@pytest.mark.parametrize("than", [
    {}, {"quyet": []}, {"quyet": "x"}, {"quyet": [1]},
    {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "XOA"}]},
    {"quyet": [{"khoa_ghep": "kb1", "khoi": "khoi_la", "quyet": "BO"}]},
    {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "SUA"}]},
    {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "SUA", "gia_tri_cuoi": "x" * 500}]},
    {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "BO"}, {"khoa_ghep": "kb1", "khoi": "hd", "quyet": "BO"}]},
    {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "BO"}], "actor": "toi.tu.khai"},
])
def test_quyet_a3_than_hong_400_va_khong_ghi(c, than):
    lo, ky = _lo_co_de_xuat(c, [_de_xuat_row("kb1")])
    with _may() as m:
        s, j = goi(m, "POST", f"/lo/{lo}/quyet-a3", than)
    assert s == 400 and j["error"]["code"] == "FLS-BAD-REQUEST", j
    assert LR.doc_quyet(c, ky) == {}


def test_quyet_a3_qua_so_o_toi_da_mot_lan_400(c):
    lo, ky = _lo_co_de_xuat(c, [_de_xuat_row("kb1")])
    with _may() as m:
        s, j = goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [{"khoa_ghep": f"k{i}", "khoi": "hd", "quyet": "BO"} for i in range(401)]})
    assert s == 400 and "401" in j["error"]["detail"]


def test_quyet_a3_lo_la_404_va_lo_chua_co_tep_de_xuat_409(c):
    lo = L.tao_lo(c, _ky(), actor="ke.toan")
    with _may() as m:
        s, j = goi(m, "POST", "/lo/999999999/quyet-a3", {"quyet": [{"khoa_ghep": "k", "khoi": "hd", "quyet": "BO"}]})
        s2, j2 = goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [{"khoa_ghep": "k", "khoi": "hd", "quyet": "BO"}]})
    assert (s, j["error"]["code"]) == (404, "FLS-LO-KHONG-CO") and (s2, j2["error"]["code"]) == (409, "FLS-DX-CHUA-CO-DE-XUAT")


def test_quyet_a3_quyet_lai_chi_them_phien_ban_tang(c):
    lo, ky = _lo_co_de_xuat(c, [_de_xuat_row("kb1")])
    with _may() as m:
        goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "NHAN"}]})
        goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "BO"}]})
    x = LR.doc_quyet(c, ky)[("kb1", "hd")]
    assert x["quyet"] == "BO" and x["phien_ban"] == 2
    assert c.execute("SELECT count(*) FROM fls_cau_hinh_ban WHERE bang = %s", (LR.TIEN_TO_BANG_QUYET + ky,)).fetchone()[0] == 2


def test_cua_chi_doc_chan_quyet_a3_403(c):
    lo, ky = _lo_co_de_xuat(c, [_de_xuat_row("kb1")])
    with _may(ghi=False) as m:
        s, j = goi(m, "POST", f"/lo/{lo}/quyet-a3", {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "BO"}]})
        s2, _ = goi(m, "GET", f"/lo/{lo}/de-xuat-a3")
    assert s == 403 and s2 == 200 and LR.doc_quyet(c, ky) == {}


def test_ds_luat_tra_nguong_la_hang_hop_dong_chu_khong_phai_so_go_tay_R1_03():
    from fls.agent import hop_dong_4a as H
    with _may() as m:
        s, j = goi(m, "GET", "/luat?khoi=pay_type")
    assert s == 200, j
    assert j["data"]["nguong"] == {"hoc": H.NGUONG_HO_TRO_HOC, "giu": H.NGUONG_HO_TRO_GIU}
    assert (H.NGUONG_HO_TRO_HOC, H.NGUONG_HO_TRO_GIU) == (5, 1)     # số HIỆN TẠI của hợp đồng — web ⛔ được gõ lại hai số này
