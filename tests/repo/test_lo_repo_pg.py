# -*- coding: utf-8 -*-
"""`WO-423` — `fls.repo.lo_repo`: lô chỉ-thêm + bản ánh xạ lưu vào KHO CONFIG CÓ SẴN (⛔ bảng mới, quyết chủ D6).

⭐ Mẫu số khai trước (Đ3) ở mỗi bài đo `0`/rỗng; tiền ⛔ xuất hiện (chỉ tên cột + tệp bytes giả).
"""
import hashlib
import json

import psycopg
import pytest

from fls.db.kho import dsn_test
from fls.nap_csv import khuon_anh_xa as K
from fls.repo import lo_repo as L

pytestmark = pytest.mark.pg


@pytest.fixture()
def c():
    with psycopg.connect(dsn_test(), autocommit=True) as x:
        yield x


def _vt(n: int = 1) -> str:
    return hashlib.sha256(f"khuon-thu-{n}-{hashlib.sha256(str(id(object())).encode()).hexdigest()}".encode()).hexdigest()


def _ban(vt: str, **sua) -> dict:
    b = {"phien_ban_luoc_do": 2, "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": vt, "dang_so_tien": {"Debit": "US", "Credit": "US"},
         "ten_cot_goc": ["Transaction date", "Debit", "Credit"],
         "cot": [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Transaction date", "thu_tu": "DM"}],
         "quy_tac_dau": "SD-1", "cot_no": "Debit", "cot_co": "Credit", "cot_tien_co_dau": None,
         "bo": [], "ly_do": {"Ngày chứng từ": "một câu"}, "do_tin": {"Ngày chứng từ": 0.9},
         "nguon_de_xuat": "thu", "trang_thai": "DE_XUAT"}
    b.update(sua)
    return b


# ── lô · tệp · sự kiện ─────────────────────────────────────────────────────────────────────────────────────────────
def test_tao_lo_ghi_lo_va_su_kien_TAO_mot_giao_dich(c):
    lo = L.tao_lo(c, "202609", actor="ke.toan")
    d = L.doc_lo(c, lo)
    assert d["lo_id"] == lo and d["ky"] == "202609" and d["actor"] == "ke.toan" and d["tep"] == []
    assert [s["loai"] for s in d["su_kien"]] == ["TAO"] and d["trang_thai"] == "TAO"


@pytest.mark.parametrize("ky", ["", "2026", "20260", "2026-09", "202613", "202600", "abcdef", None, 202609])
def test_tao_lo_ky_hong_LoLa_va_0_dong(c, ky):
    truoc = c.execute("SELECT count(*) FROM fls_lo").fetchone()[0]
    with pytest.raises(L.LoLa, match="ky"):
        L.tao_lo(c, ky, actor="ke.toan")
    assert c.execute("SELECT count(*) FROM fls_lo").fetchone()[0] == truoc


def test_tao_lo_thieu_actor_LoLa(c):
    with pytest.raises(L.LoLa, match="actor"):
        L.tao_lo(c, "202609", actor=" ")


def test_them_tep_goc_ghi_tep_kem_su_kien_TAI_TEP_va_doc_lai_dung_byte(c):
    lo = L.tao_lo(c, "202609", actor="ke.toan")
    nd = "Ngày,Nợ\n01/09,1\n".encode("utf-8") + bytes(range(200, 256))      # byte ⛔ UTF-8 hợp lệ vẫn phải về nguyên
    r = L.them_tep_ct(c, lo, "goc", "sao_ke.csv", nd, actor="ke.toan")
    assert r["sha256"] == hashlib.sha256(nd).hexdigest() and r["kich_thuoc"] == len(nd) and r["tep_id"] > 0
    t = L.doc_tep(c, r["tep_id"], lo_id=lo)
    assert t["noi_dung"] == nd and isinstance(t["noi_dung"], bytes) and t["ten"] == "sao_ke.csv" and t["vai"] == "goc"
    d = L.doc_lo(c, lo)
    assert [x["loai"] for x in d["su_kien"]] == ["TAO", "TAI_TEP"] and d["trang_thai"] == "TAI_TEP"
    assert d["su_kien"][1]["chi_tiet"]["tep_id"] == r["tep_id"]
    assert "noi_dung" not in d["tep"][0]                                       # liệt kê ⛔ kéo nội dung (≤ 8 MiB mỗi tệp)


def test_them_tep_ra_khong_sinh_TAI_TEP(c):
    lo = L.tao_lo(c, "202609", actor="ke.toan")
    L.them_tep(c, lo, "ri", "ri.csv", b"x", actor="job")
    assert [x["loai"] for x in L.doc_lo(c, lo)["su_kien"]] == ["TAO"]


def test_them_tep_trung_vai_va_sha_TepTrung_mang_tep_id_va_0_dong_moi(c):
    lo = L.tao_lo(c, "202609", actor="ke.toan")
    r = L.them_tep(c, lo, "goc", "a.csv", b"abc", actor="ke.toan")
    assert isinstance(r, int)
    with pytest.raises(L.TepTrung) as e:
        L.them_tep(c, lo, "goc", "b.csv", b"abc", actor="ke.toan")
    assert e.value.tep_id == r
    d = L.doc_lo(c, lo)
    assert len(d["tep"]) == 1 and [x["loai"] for x in d["su_kien"]] == ["TAO", "TAI_TEP"]


@pytest.mark.parametrize("sua,mau", [
    (dict(vai="lạ"), "vai"), (dict(ten=""), "ten"), (dict(ten="x" * 256), "ten"), (dict(ten="a\x00b.csv"), "ten"),
    (dict(noi_dung=b""), "noi_dung"), (dict(noi_dung="chuoi"), "noi_dung"), (dict(actor=""), "actor")])
def test_them_tep_hong_LoLa_va_0_dong(c, sua, mau):
    lo = L.tao_lo(c, "202609", actor="ke.toan")
    k = dict(vai="goc", ten="a.csv", noi_dung=b"abc", actor="ke.toan")
    k.update(sua)
    with pytest.raises(L.LoLa, match=mau):
        L.them_tep(c, lo, k.pop("vai"), k.pop("ten"), k.pop("noi_dung"), **k)
    assert L.doc_lo(c, lo)["tep"] == []


def test_ten_tep_chi_giu_ten_cuoi_khong_mang_duong_dan(c):
    lo = L.tao_lo(c, "202609", actor="ke.toan")
    r = L.them_tep(c, lo, "goc", "C:\\Users\\ai\\..\\sao_ke.csv", b"a", actor="k")
    r2 = L.them_tep(c, lo, "goc", "../../etc/passwd", b"b", actor="k")
    assert L.doc_tep(c, r, lo_id=lo)["ten"] == "sao_ke.csv"
    assert L.doc_tep(c, r2, lo_id=lo)["ten"] == "passwd"


def test_lo_khong_co_KhongCoLo_ca_doc_va_ghi(c):
    with pytest.raises(L.KhongCoLo):
        L.doc_lo(c, -5)
    with pytest.raises(L.KhongCoLo):
        L.them_tep(c, -5, "goc", "a.csv", b"a", actor="k")
    with pytest.raises(L.KhongCoLo):
        L.them_su_kien(c, -5, "CHAY", {}, actor="k")
    lo = L.tao_lo(c, "202609", actor="ke.toan")
    with pytest.raises(L.KhongCoLo):
        L.doc_tep(c, -5, lo_id=lo)
    lo2 = L.tao_lo(c, "202609", actor="ke.toan")
    t = L.them_tep(c, lo2, "goc", "a.csv", b"a", actor="k")
    with pytest.raises(L.KhongCoLo):                                            # tệp của LÔ KHÁC ⇒ ⛔ đọc được qua lô này
        L.doc_tep(c, t, lo_id=lo)


def test_su_kien_loai_la_LoLa_LOI_doi_buoc_va_luat(c):
    lo = L.tao_lo(c, "202609", actor="k")
    with pytest.raises(L.LoLa, match="loai"):
        L.them_su_kien(c, lo, "XONG-LA", {}, actor="k")
    with pytest.raises(L.LoLa, match="buoc"):
        L.them_su_kien(c, lo, "LOI", {"luat": "R-ANHXA-05"}, actor="k")
    with pytest.raises(L.LoLa, match="luat"):
        L.them_su_kien(c, lo, "LOI", {"buoc": "chay"}, actor="k")
    L.them_su_kien(c, lo, "LOI", {"buoc": "chay", "luat": "R-ANHXA-05"}, actor="k")
    d = L.doc_lo(c, lo)
    assert d["trang_thai"] == "LOI" and d["buoc_loi"] == "chay"
    L.them_su_kien(c, lo, "CHO_CHAY", {}, actor="k")
    assert L.doc_lo(c, lo)["trang_thai"] == "CHO_CHAY" and L.doc_lo(c, lo)["buoc_loi"] is None


def test_ds_lo_moi_truoc_cu_sau_kem_so_tep_va_trang_thai(c):
    a = L.tao_lo(c, "202609", actor="k")
    b = L.tao_lo(c, "202610", actor="k")
    L.them_tep(c, b, "goc", "a.csv", b"1", actor="k")
    ds = L.ds_lo(c, gioi_han=500)
    ids = [x["lo_id"] for x in ds]
    assert ids.index(b) < ids.index(a)
    xb = next(x for x in ds if x["lo_id"] == b)
    assert xb["so_tep"] == 1 and xb["trang_thai"] == "TAI_TEP" and xb["ky"] == "202610"
    assert len(L.ds_lo(c, gioi_han=1)) == 1


def test_tep_goc_cua_lo_tra_ca_noi_dung_chi_vai_goc(c):
    lo = L.tao_lo(c, "202609", actor="k")
    L.them_tep(c, lo, "goc", "a.csv", b"AAA", actor="k")
    L.them_tep(c, lo, "ri", "r.csv", b"RRR", actor="k")
    g = L.tep_goc_cua_lo(c, lo)
    assert [(x["ten"], x["noi_dung"]) for x in g] == [("a.csv", b"AAA")]


# ── bản ánh xạ ⇒ kho config có sẵn ─────────────────────────────────────────────────────────────────────────────────
def test_luu_ban_vao_dung_kho_config_bang_la_tien_to_cong_van_tay_khoa_ban(c):
    vt = _vt()
    r = L.luu_ban_anh_xa(c, _ban(vt), actor="ke.toan")
    assert r == 1
    row = c.execute("SELECT b.bang, b.phien_ban, b.actor, d.khoa, d.gia_tri FROM fls_cau_hinh_ban b "
                    "JOIN fls_cau_hinh_dong d USING (ban_id) WHERE b.bang = %s", (K.TIEN_TO_BANG_CAU_HINH + K.khoa_ban("bank", vt),)).fetchall()
    assert len(row) == 1 and row[0][0] == "IX.ANHXA:bank:" + vt and row[0][2] == "ke.toan" and row[0][3] == "ban"
    assert row[0][4]["trang_thai"] == "DE_XUAT" and row[0][4]["van_tay_khuon"] == vt
    # ⛔ bảng mới: số bảng `fls_*` KHÔNG thêm vì ánh xạ (ba bảng lô là của T2 — đếm riêng)
    r2 = L.luu_ban_anh_xa(c, _ban(vt, trang_thai="DA_DUYET"), actor="ke.toan")
    assert r2 == 2


def test_ban_da_duyet_lay_phien_ban_MOI_NHAT_DA_DUYET_va_TU_CHOI_sau_cung_thu_hoi(c):
    vt1, vt2, vt3 = _vt(1), _vt(2), _vt(3)
    L.luu_ban_anh_xa(c, _ban(vt1), actor="a")                                      # chỉ DE_XUAT ⇒ ⛔ có
    L.luu_ban_anh_xa(c, _ban(vt2, trang_thai="DA_DUYET"), actor="a")              # DA_DUYET ⇒ có
    L.luu_ban_anh_xa(c, _ban(vt3, trang_thai="DA_DUYET"), actor="a")
    L.luu_ban_anh_xa(c, _ban(vt3, trang_thai="TU_CHOI"), actor="b")               # TU_CHOI SAU ⇒ ⛔ còn
    da = L.ban_da_duyet(c)
    k1, k2, k3 = (K.khoa_ban("bank", v) for v in (vt1, vt2, vt3))                  # R1-01: khoá (HỌ, vân tay)
    assert k2 in da and k1 not in da and k3 not in da
    assert da[k2]["trang_thai"] == "DA_DUYET" and da[k2]["van_tay_khuon"] == vt2
    mn = L.ban_moi_nhat(c, [vt1, vt3, "0" * 64])
    assert mn[vt1]["ban"]["trang_thai"] == "DE_XUAT" and mn[vt1]["phien_ban"] == 1
    assert mn[vt3]["ban"]["trang_thai"] == "TU_CHOI" and mn[vt3]["phien_ban"] == 2 and mn[vt3]["actor"] == "b"
    assert "0" * 64 not in mn


@pytest.mark.parametrize("sua,mau", [
    (dict(van_tay_khuon="abc"), "van_tay_khuon"),
    (dict(trang_thai="LA"), "trang_thai"),
    (dict(ho="la"), "ho"),
    (dict(quy_tac_dau="SD-9"), "quy_tac_dau"),
    (dict(cot=[{"ri": "X", "phep": "LA", "goc": "G"}]), "phep"),
    (dict(cot="khong-phai-list"), "cot"),
])
def test_luu_ban_hong_LoLa_co_ten_va_0_dong(c, sua, mau):
    vt = _vt()
    b = _ban(vt)
    b.update(sua)
    with pytest.raises(L.LoLa, match=mau):
        L.luu_ban_anh_xa(c, b, actor="k")
    assert c.execute("SELECT count(*) FROM fls_cau_hinh_ban WHERE bang LIKE %s", ("IX.ANHXA:%" + vt,)).fetchone()[0] == 0     # mọi họ


def test_luu_ban_thieu_khoa_hop_dong_K1_LoLa_nêu_khoa_thieu(c):
    vt = _vt()
    b = _ban(vt)
    del b["cot_no"], b["do_tin"]
    with pytest.raises(L.LoLa) as e:
        L.luu_ban_anh_xa(c, b, actor="k")
    assert "cot_no" in str(e.value) and "do_tin" in str(e.value)


def test_luu_ban_thieu_trang_thai_LoLa(c):
    b = _ban(_vt())
    del b["trang_thai"]
    with pytest.raises(L.LoLa, match="trang_thai"):
        L.luu_ban_anh_xa(c, b, actor="k")


def test_tien_khong_di_vao_ban_gia_tri_la_chuoi_khong_phai_so_cot_goc_chi_la_ten(c):
    """Ánh xạ chỉ mang TÊN cột + phép; một ô `bo`/`ly_do` mang số lớn kiểu tiền ⇒ ⛔ chặn ở tầng ghi? — ghim hành vi hiện tại:
    repo ⛔ kiểm giá trị tiền (việc của `R-ANHXA-04` ở làn A/B) nhưng ⛔ nhận float (⛔ float ở bất kỳ ô nào)."""
    b = _ban(_vt(), do_tin={"Ngày chứng từ": 0.9})
    L.luu_ban_anh_xa(c, b, actor="k")             # do_tin là xác suất (float), KHÔNG phải tiền — được
    b2 = _ban(_vt(), ly_do={"Ngày chứng từ": 1234567.5})   # ly_do phải là CHUỖI
    with pytest.raises(L.LoLa, match="ly_do"):
        L.luu_ban_anh_xa(c, b2, actor="k")


def test_doc_lo_ban_de_xuat_chi_vet_van_tay_ma_su_kien_cua_lo_nen_va_con_DE_XUAT(c):
    """Chữ ký CHỐT: `doc_lo(...)["ban_de_xuat"]` = bản MỚI NHẤT còn `DE_XUAT` của vân tay mà sự kiện lô NÊU."""
    lo = L.tao_lo(c, "202609", actor="k")
    vt_a, vt_b, vt_ngoai = _vt(1), _vt(2), _vt(3)
    L.luu_ban_anh_xa(c, _ban(vt_a), actor="job")
    L.luu_ban_anh_xa(c, _ban(vt_b), actor="job")
    L.luu_ban_anh_xa(c, _ban(vt_b, trang_thai="DA_DUYET"), actor="ke.toan")   # b đã duyệt ⇒ ⛔ còn là đề xuất
    L.luu_ban_anh_xa(c, _ban(vt_ngoai), actor="job")                         # lô ⛔ nêu ⇒ ⛔ hiện
    assert L.doc_lo(c, lo)["ban_de_xuat"] == []                              # Đ3: chưa sự kiện nào nêu vân tay ⇒ rỗng
    L.them_su_kien(c, lo, "DE_XUAT_XONG", {"van_tay_s": [vt_a, vt_b]}, actor="job")
    bd = L.doc_lo(c, lo)["ban_de_xuat"]
    assert [x["van_tay"] for x in bd] == [vt_a] and bd[0]["ban"]["trang_thai"] == "DE_XUAT" and bd[0]["phien_ban"] == 1


@pytest.mark.parametrize("ho,qt", [("p100", None), ("fps", None), ("plt", None), ("bank", "SD-4")])
def test_ban_THAT_cua_lan_A_B_ho_p100_va_quy_tac_dau_None_la_hop_le(c, ho, qt):
    """Đo 02/12 khi gộp A/B thật: `de_xuat` ra `ho="p100"` + `quy_tac_dau=None` cho FPS/PLT — `kiem_ban` từng chặn nhầm (400)."""
    assert L.kiem_ban(_ban(_vt(), ho=ho, quy_tac_dau=qt)) == []
    L.luu_ban_anh_xa(c, _ban(_vt(), ho=ho, quy_tac_dau=qt), actor="k")


def test_quy_tac_dau_la_chuoi_ngoai_danh_muc_van_bi_chan_du_None_da_hop_le():
    assert any("quy_tac_dau" in x for x in L.kiem_ban(_ban(_vt(), quy_tac_dau="SD-9")))


@pytest.mark.parametrize("ho", ["bank", "h1000"])
def test_ho_co_PS_No_Co_ma_quy_tac_dau_None_van_bi_chan(c, ho):
    """Orchestrator 02/12: `None` chỉ hợp lệ cho họ ⛔ có cặp Nợ/Có (p100 · fps · plt)."""
    b = _ban(_vt(), ho=ho, quy_tac_dau=None)
    assert any("quy_tac_dau" in x for x in L.kiem_ban(b))
    with pytest.raises(L.LoLa, match="quy_tac_dau"):
        L.luu_ban_anh_xa(c, b, actor="k")


# ══ WO-431 · làn C — chọn HỌ khi tải · đổi họ · từ chối bản ═════════════════════════════════════════════════════
def test_W431_them_tep_ho_goi_y_vao_chi_tiet_TAI_TEP_va_ho_goi_y_cua_lo_doc_lai(c):
    lo = L.tao_lo(c, "202609", actor="k")
    a = L.them_tep(c, lo, "goc", "a.csv", b"A", actor="k", ho_goi_y="p100")
    b = L.them_tep(c, lo, "goc", "b.csv", b"B", actor="k")                       # không gợi ý ⇒ None (máy đoán)
    L.them_tep(c, lo, "ri", "r.csv", b"R", actor="job")                          # vai ≠ goc ⇒ ⛔ có trong kết quả
    d = L.doc_lo(c, lo)
    tai = [s for s in d["su_kien"] if s["loai"] == "TAI_TEP"]
    assert [s["chi_tiet"]["ho_goi_y"] for s in tai] == ["p100", None]            # khoá có MẶT cả khi None
    assert L.ho_goi_y_cua_lo(c, lo) == {a: "p100", b: None}
    assert {t["tep_id"]: t["ho_goi_y"] for t in d["tep"] if t["vai"] == "goc"} == {a: "p100", b: None}


@pytest.mark.parametrize("ho", ["fps", "BANK", "", "x", 5, "bank "])
def test_W431_ho_goi_y_ngoai_khai_ho_HO_la_LoLa_va_0_tep(c, ho):
    lo = L.tao_lo(c, "202609", actor="k")
    with pytest.raises(L.LoLa, match="ho_goi_y"):
        L.them_tep(c, lo, "goc", "a.csv", b"A", actor="k", ho_goi_y=ho)
    assert L.doc_lo(c, lo)["tep"] == []


def test_W431_doi_ho_ghi_DOI_HO_ban_moi_nhat_theo_sk_id_thang_va_KHONG_doi_trang_thai_lo(c):
    lo = L.tao_lo(c, "202609", actor="k")
    a = L.them_tep(c, lo, "goc", "a.csv", b"A", actor="k", ho_goi_y="bank")
    L.them_su_kien(c, lo, "XONG", {}, actor="job")
    sk1 = L.doi_ho(c, lo, a, "p100", actor="ke.toan")
    sk2 = L.doi_ho(c, lo, a, "h1000", actor="ke.toan")
    assert sk2 > sk1 and L.ho_goi_y_cua_lo(c, lo) == {a: "h1000"}
    d = L.doc_lo(c, lo)
    assert d["trang_thai"] == "XONG"                                              # DOI_HO ⛔ phải trạng thái (⛔ "DOI_HO" kẹt)
    assert [s["loai"] for s in d["su_kien"]][-2:] == ["DOI_HO", "DOI_HO"]
    assert d["su_kien"][-1]["chi_tiet"] == {"tep_id": a, "ho_goi_y": "h1000"} and d["su_kien"][-1]["actor"] == "ke.toan"
    L.doi_ho(c, lo, a, None, actor="ke.toan")                                     # về "để máy đoán"
    assert L.ho_goi_y_cua_lo(c, lo) == {a: None}
    assert L.ds_lo(c, 500)[0]["trang_thai"] == "XONG"                             # danh sách cũng ⛔ lấy DOI_HO làm trạng thái


@pytest.mark.parametrize("sai", ["tep_la", "tep_lo_khac", "tep_ri", "ho_la", "lo_la"])
def test_W431_doi_ho_loi_co_ten_va_0_su_kien(c, sai):
    lo = L.tao_lo(c, "202609", actor="k")
    lo2 = L.tao_lo(c, "202609", actor="k")
    a = L.them_tep(c, lo, "goc", "a.csv", b"A", actor="k")
    ri = L.them_tep(c, lo, "ri", "r.csv", b"R", actor="job")
    kia = L.them_tep(c, lo2, "goc", "k.csv", b"K", actor="k")
    truoc = len(L.doc_lo(c, lo)["su_kien"])
    if sai == "ho_la":
        with pytest.raises(L.LoLa, match="ho_goi_y"):
            L.doi_ho(c, lo, a, "fps", actor="k")
    else:
        tep, lo_id = {"tep_la": (-5, lo), "tep_lo_khac": (kia, lo), "tep_ri": (ri, lo), "lo_la": (a, -5)}[sai]
        with pytest.raises(L.KhongCoLo):
            L.doi_ho(c, lo_id, tep, "bank", actor="k")
    assert len(L.doc_lo(c, lo)["su_kien"]) == truoc


def test_W431_ban_da_duyet_theo_phien_ban_MOI_NHAT_DA_v1_TU_CHOI_v2_khong_tra_DA_v3_tra_v3(c):
    vt = _vt()
    kb = K.khoa_ban("bank", vt)                                                    # R1-01: khoá (HỌ, vân tay)
    L.luu_ban_anh_xa(c, _ban(vt, trang_thai="DA_DUYET", nguon_de_xuat="v1"), actor="a")
    assert L.ban_da_duyet(c)[kb]["nguon_de_xuat"] == "v1"
    L.luu_ban_anh_xa(c, _ban(vt, trang_thai="TU_CHOI", nguon_de_xuat="v1"), actor="b")
    assert kb not in L.ban_da_duyet(c)                                            # ⛔ gỡ được bản sai
    L.luu_ban_anh_xa(c, _ban(vt, trang_thai="DA_DUYET", nguon_de_xuat="v3"), actor="a")
    da = L.ban_da_duyet(c)
    assert da[kb]["nguon_de_xuat"] == "v3" and da[kb]["trang_thai"] == "DA_DUYET"
    L.luu_ban_anh_xa(c, _ban(vt, trang_thai="DE_XUAT", nguon_de_xuat="v4"), actor="job")   # đề xuất lại SAU ⇒ cũng thu hồi
    assert kb not in L.ban_da_duyet(c)


# ── R1-01 (4A1, P0): khoá (HỌ, vân tay) — bank ≡ cash CÙNG tiêu đề ⇒ CÙNG vân tay, ⛔ ghi đè nhau ─────────────────────────────────────────
def test_R1_01_hai_ho_cung_van_tay_cung_ton_tai_duyet_cash_khong_ghi_de_bank(c):
    vt = _vt(7)
    L.luu_ban_anh_xa(c, _ban(vt, trang_thai="DA_DUYET"), actor="a")                                  # bank
    L.luu_ban_anh_xa(c, _ban(vt, ho="cash", trang_thai="DA_DUYET"), actor="b")                        # cash — CÙNG vân tay
    da = L.ban_da_duyet(c)
    kb, kc = K.khoa_ban("bank", vt), K.khoa_ban("cash", vt)
    assert da[kb]["ho"] == "bank" and da[kc]["ho"] == "cash" and len(da) >= 2                         # mẫu số: HAI bản chung vân tay
    mn = L.ban_moi_nhat(c, [kb, kc])
    assert mn[kb]["actor"] == "a" and mn[kc]["actor"] == "b"
    assert L.ban_moi_nhat(c, [vt])[vt]["ban"]["ho"] == "cash"                                          # chỉ vân tay ⇒ bản MỚI nhất qua mọi họ


def test_R1_01_tu_choi_theo_ho_va_thieu_ho_khi_hai_ho_thi_LoLa_khong_doan(c):
    vt = _vt(8)
    L.luu_ban_anh_xa(c, _ban(vt, trang_thai="DA_DUYET"), actor="a")
    L.luu_ban_anh_xa(c, _ban(vt, ho="cash", trang_thai="DA_DUYET"), actor="b")
    with pytest.raises(L.LoLa, match="ho"):
        L.tu_choi_ban(c, vt, actor="x")                                                              # ⛔ đoán
    L.tu_choi_ban(c, vt, actor="x", ho="cash")
    da = L.ban_da_duyet(c)
    assert K.khoa_ban("bank", vt) in da and K.khoa_ban("cash", vt) not in da                          # chỉ CASH bị thu hồi
    L.tu_choi_ban(c, vt, actor="x")                                                                  # còn ĐÚNG một họ chưa… (bank DA_DUYET) ⇒ từ chối được
    assert K.khoa_ban("bank", vt) not in L.ban_da_duyet(c)


def test_R1_01_bang_cu_chi_van_tay_doc_nhu_ho_cua_ban_va_ban_moi_hon_thang(c):
    vt = _vt(9)
    c.execute("SELECT 1")                                                                            # bản CŨ: ghi thẳng bằng tên `IX.ANHXA:<vân tay>` (như trước R1-01)
    from fls.repo import cau_hinh_repo as chc
    chc.nap(c, K.TIEN_TO_BANG_CAU_HINH + vt, [("ban", _ban(vt, trang_thai="DA_DUYET"))], nguon="cu", actor="cu")
    assert K.khoa_ban("bank", vt) in L.ban_da_duyet(c)                                               # bang cũ ⇒ họ = họ của bản (bank)
    L.luu_ban_anh_xa(c, _ban(vt, trang_thai="TU_CHOI"), actor="moi")                                  # bản mới hơn (bang MỚI) thắng bản cũ
    assert K.khoa_ban("bank", vt) not in L.ban_da_duyet(c)
