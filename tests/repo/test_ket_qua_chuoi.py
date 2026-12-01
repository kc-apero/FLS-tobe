# -*- coding: utf-8 -*-
"""`WO-387` AC-1 · AC-4 — sổ KẾT QUẢ CHUỖI trong kho (`fls_chuoi_lan` · `fls_chuoi_cong`, di trú `0029`) + cửa đọc lần MỚI NHẤT.

⭐ Phép đo mạnh nhất ở đây (Đ2 — so HAI NGUỒN, ⛔ đếm chữ): tách `docs/ITL/_tools/hd2_cong.json` ĐÃ COMMIT thành 11 khối,
   GHI vào kho bằng `ghi_lan`, rồi so cổng HD2 đọc TỪ KHO với cổng đọc TỪ TỆP — phải bằng nhau từng trường (trừ `nguon_so`).
   Một luật đọc thứ hai lệch một ô ⇒ ĐỎ. Mẫu số khai trước: 4 cha + 11 gói con có trong tệp ⇒ ≥ 11 cổng (Đ3).
"""
from __future__ import annotations

import contextlib
import dataclasses
import datetime as dt
import http.client
import json
import os
import threading
import time
from pathlib import Path

import psycopg
import pytest

from fls.api import cua, the
from fls.db.kho import doi_ten_kho, dsn_test, dung_lai_kho_test, noi_chi_doc
from fls.repo import doc_bao_cao as bc
from fls.repo import ket_qua_chuoi as kqc
from tools.do_hd2 import GOI_BIET

pytestmark = pytest.mark.pg

GOC = Path(__file__).resolve().parents[2]
TEP_HD2 = GOC / "docs" / "ITL" / "_tools" / "hd2_cong.json"
TEP_DO = GOC / "docs" / "ITL" / "_tools" / "voi_so_luong.json"
TEN_KHO = "fls_test_kqc"
KHOA = "khoa-thu-bai-ket-qua-chuoi-wo387-dai-hon-ba-muoi-hai"
T0 = dt.datetime(2026, 11, 30, 3, 0, tzinfo=dt.timezone.utc)


def _tach_khoi() -> dict[str, dict]:
    """`hd2_cong.json` → `{gói: khối}` (ngược `do_hd2._ghi_cong`): WP-C2 = cấp cao nhất trừ khoá gói, gói khác lồng."""
    d = json.loads(TEP_HD2.read_text(encoding="utf-8"))
    ra = {"WP-C2": {k: v for k, v in d.items() if k not in GOI_BIET}}
    ra.update({g: d[g] for g in GOI_BIET if g in d})
    return ra


@pytest.fixture
def kho():
    dsn = doi_ten_kho(dsn_test(), TEN_KHO)
    dung_lai_kho_test(dsn)
    return dsn


def _ghi(dsn, ma, xong, khoi=None, **k):
    with psycopg.connect(dsn) as c:
        lan = kqc.ghi_lan(c, ma_lan_chay=ma, bat_dau=xong - dt.timedelta(seconds=50), xong=xong,
                          ngon_ma=k.get("ngon_ma", "abc1234"), nguoi_chay=k.get("nguoi_chay", "thu.bai"),
                          noi_chay=k.get("noi_chay", "thu"), khoi=khoi if khoi is not None else _tach_khoi())
        c.commit()
    return lan


def _bo_nguon(cs):
    return [dataclasses.replace(c, nguon_so="") for c in cs]


# ══ di trú + chỉ-thêm ══════════════════════════════════════════════════════════════════════════════════════════════
def test_di_tru_hai_bang_co_va_trigger_chan_UPDATE_DELETE_TRUNCATE(kho):
    _ghi(kho, "lan-a", T0)
    with psycopg.connect(kho, autocommit=True) as c:
        for sql in ("UPDATE fls_chuoi_lan SET nguoi_chay = 'ke.gian'", "DELETE FROM fls_chuoi_lan",
                    "UPDATE fls_chuoi_cong SET dat = true", "DELETE FROM fls_chuoi_cong",
                    "TRUNCATE fls_chuoi_cong", "TRUNCATE fls_chuoi_lan CASCADE"):
            with pytest.raises(psycopg.errors.RaiseException, match="INV-I08"):
                c.execute(sql)
        assert c.execute("SELECT count(*) FROM fls_chuoi_lan").fetchone()[0] == 1          # tập ⛔ rỗng (Đ3)
        assert c.execute("SELECT count(*) FROM fls_chuoi_cong").fetchone()[0] == len(_tach_khoi()) == 11


def test_mot_lan_hai_khoi_cung_goi_hay_trung_ma_lan_bi_tu_choi(kho):
    _ghi(kho, "lan-a", T0)
    with psycopg.connect(kho) as c:
        with pytest.raises(psycopg.errors.UniqueViolation):
            kqc.ghi_lan(c, ma_lan_chay="lan-a", bat_dau=T0, xong=T0, ngon_ma="x", nguoi_chay="y", noi_chay="thu",
                        khoi={"WP-C2": {"goi": "WP-C2", "dat": False, "ly_do": ["z"]}})
    with psycopg.connect(kho, autocommit=True) as c:          # giao dịch hỏng ⇒ ⛔ lần cụt nào sót
        assert c.execute("SELECT count(*) FROM fls_chuoi_lan").fetchone()[0] == 1


@pytest.mark.parametrize("sua,mau", [
    (dict(khoi={"WP-X9": {"goi": "WP-X9"}}), "tên khối"),
    (dict(khoi={"WP-C2": {"goi": "WP-C3a"}}), "⛔ khớp tên"),
    (dict(khoi={}), "0 khối"),
    (dict(noi_chay="may-la"), "noi_chay"),
    (dict(nguoi_chay=" "), "nguoi_chay"),
    (dict(ngon_ma=""), "ngon_ma"),
    (dict(ma_lan_chay="lan co dau cach"), "ma_lan_chay"),
])
def test_lan_khong_hop_le_LanLa_va_0_dong(kho, sua, mau):
    k = dict(ma_lan_chay="lan-x", bat_dau=T0, xong=T0, ngon_ma="abc", nguoi_chay="thu", noi_chay="thu",
             khoi={"WP-C2": {"goi": "WP-C2", "dat": False, "ly_do": ["z"]}})
    k.update(sua)
    with psycopg.connect(kho) as c:
        with pytest.raises(kqc.LanLa, match=mau):
            kqc.ghi_lan(c, **k)
    with psycopg.connect(kho, autocommit=True) as c:
        assert c.execute("SELECT count(*) FROM fls_chuoi_lan").fetchone()[0] == 0


def test_cot_loc_dat_fx_chan_dung_khoi(kho):
    khoi = {"WP-C2": {"goi": "WP-C2", "dat": False, "ly_do": ["FX_CHAN 202510: tháng CHƯA ký"], "fx_chan": 202510},
            "WP-C3a": {"goi": "WP-C3a", "dat": True, "tong_o": 10, "khop": 10},
            "HD1": json.loads(TEP_DO.read_text(encoding="utf-8"))}
    lan = _ghi(kho, "lan-fx", T0, khoi=khoi)
    with psycopg.connect(kho, autocommit=True) as c:
        r = {g: (d, t, k, f) for g, d, t, k, f in c.execute(
            "SELECT goi, dat, tong_o, khop, fx_chan FROM fls_chuoi_cong WHERE lan_id = %s", (lan,))}
        lan_r = c.execute("SELECT so_goi, so_goi_dat FROM fls_chuoi_lan WHERE lan_id = %s", (lan,)).fetchone()
    # HD1: cổng HD1_THANG của tệp commit = False (5/23 kỳ đạt — `test_isp_f03_hd`)
    assert r == {"WP-C2": (False, None, None, 202510), "WP-C3a": (True, 10, 10, None), "HD1": (False, None, None, None)}
    assert lan_r == (3, 1)


# ══ đọc lần MỚI NHẤT ═══════════════════════════════════════════════════════════════════════════════════════════════
def test_kho_rong_va_kho_chua_di_tru_thi_None(kho):
    with noi_chi_doc(kho) as c:
        assert kqc.doc_lan_moi_nhat(c) is None and kqc.dem_lan(c) == 0
    rong = doi_ten_kho(dsn_test(), "fls_test_kqc_rong")
    with psycopg.connect(doi_ten_kho(dsn_test(), "postgres"), autocommit=True) as a:
        a.execute("DROP DATABASE IF EXISTS fls_test_kqc_rong")
        a.execute("CREATE DATABASE fls_test_kqc_rong")
    try:
        with noi_chi_doc(rong) as c:
            assert kqc.doc_lan_moi_nhat(c) is None             # ⛔ nổ khi bảng chưa có (kho chưa áp 0029)
            _, ng = bc.cong_hd(c, TEP_DO, TEP_HD2)
            assert ng["loai"] == "tep"
    finally:
        with psycopg.connect(doi_ten_kho(dsn_test(), "postgres"), autocommit=True) as a:
            a.execute("DROP DATABASE IF EXISTS fls_test_kqc_rong")


def test_chay_lai_la_lan_MOI_va_doc_lan_XONG_SAU_NHAT(kho):
    _ghi(kho, "lan-1", T0)
    _ghi(kho, "lan-3", T0 + dt.timedelta(minutes=9), ngon_ma="ccc3333")
    _ghi(kho, "lan-2", T0 + dt.timedelta(minutes=5))            # ghi SAU nhưng chạy xong TRƯỚC lan-3
    with noi_chi_doc(kho) as c:
        lan = kqc.doc_lan_moi_nhat(c)
        assert kqc.dem_lan(c) == 3
    assert (lan.ma_lan_chay, lan.ngon_ma) == ("lan-3", "ccc3333")
    assert lan.xong_chu == "2026-11-30 10:09:00 (giờ VN)"
    assert lan.goi == tuple(sorted(GOI_BIET))


def test_KHOI_KHO_doc_ra_DUNG_cong_HD2_cua_TEP(kho):
    """Đ2: hai nguồn, MỘT luật — 11 khối của tệp commit vào kho ⇒ cổng HD2 từ kho == cổng HD2 từ tệp (trừ nguon_so)."""
    _ghi(kho, "lan-tep", T0)
    tep = bc.doc_cong_hd2(TEP_HD2)
    assert len(tep) >= 11 and any(c.dat is True for c in tep)                       # mẫu số ⛔ rỗng (Đ3)
    with noi_chi_doc(kho) as c:
        lan = kqc.doc_lan_moi_nhat(c)
    tu_kho = bc.doc_cong_hd2_dict(lan.hd2, "kho lần lan-tep")
    assert _bo_nguon(tu_kho) == _bo_nguon(tep)


def test_cong_hd_kho_co_lan_thi_NGUON_KHO_moi_cong_mang_nhan(kho):
    khoi = _tach_khoi()
    khoi["HD1"] = json.loads(TEP_DO.read_text(encoding="utf-8"))
    _ghi(kho, "lan-k", T0, khoi=khoi)
    with noi_chi_doc(kho) as c:
        ra, ng = bc.cong_hd(c, None, None)            # ⛔ tệp nào ⇒ mọi số PHẢI đến từ kho
    assert ng["loai"] == "kho" and ng["ma_lan_chay"] == "lan-k" and ng["so_goi"] == 12
    # ⭐ CHUOI-R1-02 (Đ4): nhãn nói NƠI LƯU kết quả VÀ nguồn ĐẦU VÀO — ⛔ "kho lần X" trần (đọc thành "số tính từ kho")
    assert {c.nguon_so for c in ra} == {ng["nhan"]}
    assert ng["nhan"] == ("kết quả chạy chuỗi lưu ở kho: lần lan-k lúc 2026-11-30 10:00:00 (giờ VN) · đầu vào của số: "
                          "ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp · sổ ITL trong kho: 0 dòng (RỖNG)"), ng["nhan"]
    ma = {c.ma: c for c in ra}
    assert ma["FINAL"].dat is True and ma["HD1_THANG"].dat is False and ma["HD2_WP_C3"].dat is True


def _chen_itl(dsn, n):
    """`n` dòng `fls_itl` THẬT (⛔ đếm chữ — Đ2/Đ3: mẫu số ≠ 0 để phép đếm có răng)."""
    import uuid
    run = f"NAP-2000-01-01-CK{uuid.uuid4().hex[:6].upper()}"
    with psycopg.connect(dsn, autocommit=True) as c:
        c.execute("INSERT INTO fls_run (run_id, contract_version, canon_version, mapping_version)"
                  " VALUES (%s,'v1.0','v1.0','v1.0')", (run,))
        for i in range(n):
            c.execute("INSERT INTO fls_itl (content_key, source_system, source_sheet, source_row, run_id, contract_version,"
                      " canon_version, mapping_version, raw_frozen, canon, doc_no, curr, ps_co, work_status, doc_date)"
                      " VALUES (%s,'RAW','L1',%s,%s,'v1.0','v1.0','v1.0',false,'[]'::jsonb,'FT-CK','VND',1,'UNMAPPED','2026-08-01')",
                      (uuid.uuid4().hex, i + 1, run))


def test_nhan_kho_DEM_so_dong_itl_tu_KHO__co_so_thi_khong_RONG_nhung_dau_vao_van_la_anh__CHUOI_R1_02(kho):
    """Đ3 hai chiều: sổ rỗng ⇒ `so_dong_itl = 0` + "(RỖNG)"; sổ có 3 dòng ⇒ `3` đếm TỪ KHO (⛔ hằng) + ⛔ "(RỖNG)" — nhưng
    đầu vào của số VẪN là ảnh + config (HD2 ⛔ đọc `fls_itl`, R1 đo 0/11 tệp `tools/do_hd2*.py`) ⇒ ⛔ nhãn nói "từ sổ"."""
    _ghi(kho, "lan-itl", T0)
    with noi_chi_doc(kho) as c:
        ng0 = bc.cong_hd(c, None, None)[1]
    _chen_itl(kho, 3)
    with noi_chi_doc(kho) as c:
        ng3 = bc.cong_hd(c, None, None)[1]
    assert ng0["so_dong_itl"] == 0 and "(RỖNG)" in ng0["nhan"] and "sổ ITL trong kho: 0 dòng" in ng0["nhan"]
    assert ng3["so_dong_itl"] == 3 and "sổ ITL trong kho: 3 dòng" in ng3["nhan"] and "RỖNG" not in ng3["nhan"], ng3["nhan"]
    for ng in (ng0, ng3):
        assert ng["dau_vao"] == "ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp" and "đầu vào của số: ảnh đóng băng" in ng["nhan"]
        assert not ng["nhan"].startswith("kho lần"), ng["nhan"]


def test_lan_THIEU_HD1_thi_HD1_None_CO_TEN__khong_lang_le_lay_tep(kho):
    _ghi(kho, "lan-thieu", T0)
    with noi_chi_doc(kho) as c:
        ra, ng = bc.cong_hd(c, TEP_DO, TEP_HD2)       # tệp CÓ mà vẫn ⛔ dùng — ⛔ trộn hai nguồn
    ma = {c.ma: c for c in ra}
    assert ng["loai"] == "kho"
    assert ma["HD1_THANG"].dat is None and "lan-thieu ⛔ có khối HD1" in ma["HD1_THANG"].ly_do


def test_kho_khong_lan_thi_NGUON_TEP_nhan_so_dong_bang(kho):
    with noi_chi_doc(kho) as c:
        ra, ng = bc.cong_hd(c, TEP_DO, TEP_HD2)
    assert ng == {"loai": "tep", "tep_do": "voi_so_luong.json", "tep_hd2": "hd2_cong.json",
                  "nhan": "tệp `hd2_cong.json` + `voi_so_luong.json` — số đóng băng repo (kho chưa có lần chạy chuỗi nào)"}
    assert {c.nguon_so for c in ra} == {ng["nhan"]}
    assert _bo_nguon(ra) == bc.doc_cong_tep_do(TEP_DO) + bc.doc_cong_hd2(TEP_HD2)   # nhánh tệp = hành vi CŨ


# ══ tuyến THẬT `GET /gates` — hợp đồng giữ (chỉ THÊM) ══════════════════════════════════════════════════════════════
@contextlib.contextmanager
def _may(dsn):
    cu = os.environ.get(the.BIEN_KHOA)
    os.environ[the.BIEN_KHOA] = KHOA

    @contextlib.contextmanager
    def mo():
        c = noi_chi_doc(dsn)
        try:
            yield c
        finally:
            c.close()
    m = cua.dung_may(mo, cong=0, tep_do=str(TEP_DO), tep_hd2=str(TEP_HD2))
    threading.Thread(target=m.serve_forever, daemon=True).start()
    try:
        yield m
    finally:
        m.shutdown()
        m.server_close()
        os.environ.pop(the.BIEN_KHOA, None) if cu is None else os.environ.__setitem__(the.BIEN_KHOA, cu)


def gates(dsn) -> dict:
    tok = the.dong_the({"sub": "ke.toan@apero.vn", "exp": int(time.time()) + 600, "vai": ["ke_toan"]}, KHOA.encode())
    with _may(dsn) as m:
        c = http.client.HTTPConnection(*m.server_address, timeout=20)
        c.request("GET", f"{cua.bang_tuyen.TIEN_TO}/gates", headers={"Authorization": f"Bearer {tok}"})
        r = c.getresponse()
        than = json.loads(r.read())
        assert r.status == 200, than
    return than["data"]


KHOA_CU = {"ma", "ten", "dat", "nhan", "da_do", "ly_do", "lat_bo_nguon", "lech_co_chu_dich"}


def test_tuyen_gates_HAI_NHANH_nhan_nguon_va_hop_dong_cu_GIU(kho):
    a = gates(kho)                                          # nhánh tệp
    assert a["nguon_so"]["loai"] == "tep" and "số đóng băng repo" in a["nguon_so"]["nhan"]
    assert all(KHOA_CU <= set(c) for c in a["cong"])        # hợp đồng cũ: mọi khoá cũ còn (chỉ THÊM `nguon_so`)
    assert {"cong", "dat", "khong_dat", "chua_do_duoc"} <= set(a)
    khoi = _tach_khoi()
    khoi["WP-C3a"] = {**khoi["WP-C3a"], "dat": False, "ly_do": ["FX_CHAN 202510: tháng CHƯA ký"], "fx_chan": 202510}
    _ghi(kho, "fls-staging-chuoi-ab12c", T0, khoi=khoi)
    b = gates(kho)                                          # nhánh kho
    assert b["nguon_so"]["loai"] == "kho" and b["nguon_so"]["ma_lan_chay"] == "fls-staging-chuoi-ab12c"
    hd = {c["ma"]: c for c in b["cong"] if c["ma"].startswith(("HD2", "HD1", "FINAL"))}
    assert hd["HD2_WP_C3A"]["dat"] is False and "FX_CHAN 202510" in hd["HD2_WP_C3A"]["ly_do"]
    assert all(c["nguon_so"].startswith("kết quả chạy chuỗi lưu ở kho: lần fls-staging-chuoi-ab12c") and
               "đầu vào của số: ảnh đóng băng + config kho" in c["nguon_so"] for c in hd.values())
    assert b["nguon_so"]["dau_vao"] == "ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp" and b["nguon_so"]["so_dong_itl"] == 0
    assert {c["ma"] for c in a["cong"]} == {c["ma"] for c in b["cong"]}                     # cùng tập cổng
    assert all(c["nguon_so"] == "" for c in b["cong"] if c["ma"] not in hd)                 # cổng kho đang mở: ⛔ nhãn
