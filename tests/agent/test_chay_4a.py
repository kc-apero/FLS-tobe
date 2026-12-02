# -*- coding: utf-8 -*-
"""WO-449 · làn 4A4 · `tools/chay_4a.py` — chuỗi A2 → A3 → A4 ghi `hop_dong_4a.TEP_RA`. A2/A3 GIẢ đúng chữ ký §1 (làn 4A2/4A3 chưa gộp).

Dữ liệu BỊA (`TEST-n` · `R | TESTACC_1` · `DG-bia-n`) — ⛔ giá trị thật.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "tools"))

import chay_4a as c4  # noqa: E402

from fls.agent import a4_soat as s4  # noqa: E402
from fls.agent import hop_dong_4a as hd  # noqa: E402
from tests.agent import a4_gia as g  # noqa: E402

KY = "2026-09"
SOURCE = "R | TESTACC_1"


def ghi_csv(p: Path, tieu: tuple[str, ...], hang: list[dict]) -> None:
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(tieu)
        for r in hang:
            w.writerow([r.get(c, "") for c in tieu])


def bank_hang(n: int, ngay: str = "2026-09-01", co: str = "1000000") -> dict:
    return {"Ngày chứng từ": ngay, "Số chứng từ": f"TEST-{n}", "Diễn giải": f"DG-bia-{n}", "Đơn vị tiền tệ": "VND", "PS Nợ": "0",
            "PS Có": co, "Tài khoản": SOURCE, "Mã TK": "TESTACC", "Sổ": "112", "Num": str(n)}


@pytest.fixture
def lo(tmp_path):
    ri = tmp_path / "ri"
    ri.mkdir()
    ghi_csv(ri / "bank.ri.csv", hd.RI_TIEN, [bank_hang(1), bank_hang(2, "2026-09-02", "2500000")])
    ghi_csv(ri / "p100.ri.csv", hd.RI_P100, [{"ID PMLine": "PM00001-1", "ID PMSlip": "PM00001", "Reference number": "TEST-1"}])
    mm = tmp_path / "mm.json"
    mm.write_text(json.dumps({SOURCE: "LE1"}), encoding="utf-8")
    return {"ri": ri, "mm": mm, "ra": tmp_path / "ra", "tmp": tmp_path}


def a2_gia(ri, mm, ky):
    """GIẢ ĐÚNG chữ ký `dung_itl_raw(ri, mapping_master, ky) -> dict`: một dòng L1 mỗi dòng bank/cash."""
    rows = []
    for ho in ("bank", "cash"):
        for r in ri.get(ho, []):
            n = int(r["Num"])
            rows.append(g.ghep_pm(g.dong_l1(n, ngay=r["Ngày chứng từ"], no=r["PS Nợ"], co=r["PS Có"], tk=r["Tài khoản"], ma_tk=r["Mã TK"],
                                            so=r["Sổ"], le=mm.get(r["Tài khoản"], ""), **{"Diễn giải": r["Diễn giải"]}),
                                 slip=f"PM0000{n}", line=f"PM0000{n}-1"))
    return {"l1": rows, "l1_nguon": [], "hang_cho": [], "h1000": [], "plt": [], "dem": {}}


def a3_gia(kq_a2, luat, khoa_bam, ncc=None):
    return {"de_xuat": [], "hang_cho": [], "dem": {}}


@pytest.fixture(autouse=True)
def gia(monkeypatch):
    monkeypatch.setattr(c4, "A2", a2_gia)
    monkeypatch.setattr(c4, "A3", a3_gia)
    monkeypatch.setattr(c4, "tham_chieu_tu_fixture", lambda: None)             # mặc định bài ⛔ phụ thuộc ảnh cấu hình trong repo (bài riêng ở dưới)
    monkeypatch.delenv(hd.BIEN_KHOA_BAM, raising=False)


def ghi_truot(lo, ky=KY, n=0, khoa=()):
    """Tệp danh sách AS-IS trượt SỐNG (WO-463 S2): `{ky, n (mong — số của chính lượt do_a2_voi_raw), khoa_ghep}`."""
    p = lo["tmp"] / "truot.json"
    p.write_text(json.dumps({"ky": ky, "n": n, "khoa_ghep": list(khoa)}), encoding="utf-8")
    return p


TC = {"ven": {"VD1": ["thường"]}, "cdt1": ["C1"], "hd_can_phan_bo": {}}


def chay(lo, *them, tham_chieu=True):
    argv = ["--thu-muc", str(lo["ri"]), "--ky", KY, "--ra", str(lo["ra"]), "--mapping-master", str(lo["mm"])]
    if tham_chieu:
        tc = lo["tmp"] / "tc.json"
        tc.write_text(json.dumps(TC), encoding="utf-8")
        argv += ["--tham-chieu", str(tc)]
    return c4.main(argv + list(them))


# ───────────────────────────── nhận họ ─────────────────────────────
@pytest.mark.parametrize("ho,td", [("tien", hd.RI_TIEN), ("p100", hd.RI_P100), ("pe", hd.RI_PE), ("pi", hd.RI_PI), ("h1000", hd.RI_H1000),
                                   ("plt", hd.RI_PLT)])
def test_nhan_ho_theo_tap_cot_khong_theo_ten_tep_hop_dong_4a(ho, td):
    assert c4.nan_ho(list(td)) == ho
    assert c4.nan_ho(list(reversed(td)) + ["cột thừa"]) == ho               # thứ tự cột ⛔ quan trọng, cột thừa được chịu


def test_nhan_ho_la_thi_None():
    assert c4.nan_ho(["a", "b"]) is None


# ───────────────────────────── đầu–cuối ─────────────────────────────
def test_dau_cuoi_ra_dung_TEP_RA_va_quyen_600(lo, capsys):
    assert chay(lo) == 0
    ten = {k: v.format(ky=KY) for k, v in hd.TEP_RA.items()}
    co = {p.name for p in lo["ra"].iterdir() if p.is_file()}
    for k in ("l1", "l1_nguon", "hang_cho", "h1000", "plt", "de_xuat", "itl_adjust", "itl_adjust_nguon", "ccr", "bat_thuong", "bao_cao"):
        assert ten[k] in co, k
    assert ten["hd1"] not in co                                              # ⛔ có đáp án ⇒ ⛔ ghi tệp HD1 (KHÔNG ÁP DỤNG)
    for p in lo["ra"].iterdir():
        if p.is_file():
            assert stat.S_IMODE(p.stat().st_mode) == 0o600, p.name
    out = capsys.readouterr().out
    assert "KẾT: ĐẠT" in out


def test_itl_adjust_mot_dong_moi_dong_bank_46_cot(lo):
    assert chay(lo) == 0
    with (lo["ra"] / hd.TEP_RA["itl_adjust"].format(ky=KY)).open(encoding="utf-8") as f:
        r = list(csv.reader(f))
    assert len(r) == 3 and all(len(x) == 46 for x in r)
    assert r[0] == list(s4.COT_ITL)


def test_bao_cao_chi_so_dem_va_ket_dat_khong_chua_dien_giai_so_ct(lo):
    assert chay(lo) == 0
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "KẾT: ĐẠT" in van and "A4-01" in van and "cách ly" in van
    for cam in ("DG-bia", "TEST-", "TESTACC", "R | ", "1000000"):
        assert cam not in van, cam


def test_man_hinh_khong_in_gia_tri(lo, capsys):
    chay(lo)
    out = capsys.readouterr().out
    for cam in ("DG-bia", "TEST-", "TESTACC", "R | ", "1000000", "2500000"):
        assert cam not in out, cam


def test_gia_khong_that_khong_goi_mo_hinh_0_loi_goi(lo):
    chay(lo)
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "lời gọi mô hình A4: **0**" in van and "**GIẢ**" in van


# ───────────────────────────── đầu vào đỏ ─────────────────────────────
def test_thieu_p100_la_ho_bat_buoc_do_A1_12_exit_2(lo, capsys):
    (lo["ri"] / "p100.ri.csv").unlink()
    assert chay(lo) == 2
    assert "A1-12" in capsys.readouterr().out


def test_thu_muc_rong_do_khong_xanh_ngam(lo, capsys):
    for p in lo["ri"].iterdir():
        p.unlink()
    assert chay(lo) == 2
    assert "0 tệp" in capsys.readouterr().out


def test_tep_la_khong_nhan_ho_R_HO_02(lo, capsys):
    (lo["ri"] / "la.csv").write_text("x,y\n1,2\n", encoding="utf-8")
    assert chay(lo) == 2
    assert "R-HO-02" in capsys.readouterr().out


def test_so_khong_phai_112_111_do_R_HO_02(lo, capsys):
    ghi_csv(lo["ri"] / "bank.ri.csv", hd.RI_TIEN, [dict(bank_hang(1), Sổ="999")])
    assert chay(lo) == 2
    assert "R-HO-02" in capsys.readouterr().out


def test_ho_cash_tach_theo_cot_So(lo):
    ghi_csv(lo["ri"] / "bank.ri.csv", hd.RI_TIEN, [bank_hang(1), dict(bank_hang(2), Sổ="111", **{"Tài khoản": "R | TESTACC_2"})])
    ri, tin, do, cb = c4.doc_ri(lo["ri"])
    assert len(ri["bank"]) == 1 and len(ri["cash"]) == 1 and do == []
    assert any("h1000" in w for w in cb)                                     # họ phụ thiếu ⇒ cảnh báo CÓ TÊN


def test_cot_email_bi_bo_truoc_khi_giu_gia_tri(lo):
    td = hd.RI_TIEN + ("Email Address",)
    ghi_csv(lo["ri"] / "bank.ri.csv", td, [dict(bank_hang(1), **{"Email Address": "bia@example.invalid"})])
    ri, *_ = c4.doc_ri(lo["ri"])
    assert all("Email Address" not in r for r in ri["bank"])


def test_that_khong_mo_hinh_do_exit_2(lo, capsys):
    assert chay(lo, "--that") == 2
    assert "--mo-hinh" in capsys.readouterr().out


def test_co_luat_ma_thieu_khoa_bam_do_exit_2(lo, capsys):
    luat = lo["tmp"] / "luat.json"
    luat.write_text(json.dumps([{"ma": "R-1"}]), encoding="utf-8")
    assert chay(lo, "--luat", str(luat)) == 2
    assert hd.BIEN_KHOA_BAM in capsys.readouterr().out


def test_khoa_bam_sai_hex_do_khong_in_gia_tri(lo, monkeypatch, capsys):
    luat = lo["tmp"] / "luat.json"
    luat.write_text(json.dumps([{"ma": "R-1"}]), encoding="utf-8")
    monkeypatch.setenv(hd.BIEN_KHOA_BAM, "ZZ-khoa-bia-khong-in")
    assert chay(lo, "--luat", str(luat)) == 2
    assert "khoa-bia" not in capsys.readouterr().out


def test_A3_nhan_dung_khoa_bam_va_luat(lo, monkeypatch):
    luat = lo["tmp"] / "luat.json"
    luat.write_text(json.dumps([{"ma": "R-1"}]), encoding="utf-8")
    monkeypatch.setenv(hd.BIEN_KHOA_BAM, "0a0b")
    thay = {}

    def a3(kq2, lt, kb, ncc=None):
        thay.update(luat=lt, khoa=kb, ncc=ncc)
        return a3_gia(kq2, lt, kb, ncc)
    monkeypatch.setattr(c4, "A3", a3)
    assert chay(lo, "--luat", str(luat)) == 0
    assert thay == {"luat": [{"ma": "R-1"}], "khoa": bytes.fromhex("0a0b"), "ncc": None}


def test_lan_chua_gop_ten_ro_khi_khong_tiem(lo, monkeypatch, capsys):
    monkeypatch.setattr(c4, "A2", None)
    monkeypatch.setitem(sys.modules, "fls.agent.a2_itl_raw", None)                # ⇒ `import` ném ImportError ngay cả khi 4A2 ĐÃ gộp
    assert chay(lo) == 2
    out = capsys.readouterr().out
    assert "LAN_CHUA_GOP" in out and "4A2" in out


def test_lan_4A3_chua_gop_ten_ro_khi_khong_tiem(lo, monkeypatch, capsys):
    monkeypatch.setattr(c4, "A3", None)
    monkeypatch.setitem(sys.modules, "fls.agent.a3_luat", None)                   # ⇒ `import` ném ImportError ngay cả khi 4A3 ĐÃ gộp
    assert chay(lo) == 2
    out = capsys.readouterr().out
    assert "LAN_CHUA_GOP" in out and "4A3" in out


# ───────────────────────────── A4-01 chặn · tham chiếu ─────────────────────────────
def test_A4_01_do_chan_xuat_ITL_ADJUST_nhung_van_ghi_BAT_THUONG_va_BAO_CAO(lo, capsys):
    dc = lo["tmp"] / "dc.json"
    dc.write_text(json.dumps({"bank": {"so_dong_goc": 9, "so_dong_ri": 2, "sigma": {"no_mong": "0", "co_mong": "3500000"}}}), encoding="utf-8")
    assert chay(lo, "--doi-chieu", str(dc)) == 1
    co = {p.name for p in lo["ra"].iterdir()}
    assert hd.TEP_RA["itl_adjust"].format(ky=KY) not in co and hd.TEP_RA["bat_thuong"].format(ky=KY) in co
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "CHẶN XUẤT" in van and "KẾT: ĐỎ" in van
    assert "KẾT: ĐỎ" in capsys.readouterr().out


def test_phia_RI_cua_A4_01_tinh_lai_tu_CSV_khong_tin_doi_chieu_cua_A1(lo):
    """A1 khai `sigma.no_ri` sai (số khác CSV thật) ⇒ A4 vẫn so với CSV thật và bắt L1 ⇔ RI khớp; A1 sai không che được lệch gốc."""
    dc = lo["tmp"] / "dc.json"
    dc.write_text(json.dumps({"bank": {"so_dong_goc": 2, "so_dong_ri": 99, "sigma": {"no_ri": "7", "co_ri": "7", "no_mong": "0", "co_mong": "3500000"}}}),
                  encoding="utf-8")
    assert chay(lo, "--doi-chieu", str(dc)) == 0                              # RI tính lại = 2 dòng, Σ Có 3.500.000 = gốc A1 khai


def test_dung_doi_chieu_a1_ghi_nhan_goc_bang_RI_khi_khong_co_A1(lo):
    ri, *_ = c4.doc_ri(lo["ri"])
    dc, ghi = c4.dung_doi_chieu_a1(ri, None)
    assert dc["bank"]["so_dong_goc"] == dc["bank"]["so_dong_ri"] == 2 and dc["bank"]["sigma"]["co_ri"] == "3500000"
    assert ghi and "gốc = RI" in ghi[0] and len(dc["bank"]["theo_nhom"]) == 2


def test_thieu_tham_chieu_ket_DO_A4_09_A4_15_chua_do(lo, capsys):
    assert chay(lo, tham_chieu=False) == 1
    out = capsys.readouterr().out
    assert "CHƯA ĐO ĐƯỢC: A4-09" in out and "CHƯA ĐO ĐƯỢC: A4-15" in out


# ───────────────────────────── cách ly ─────────────────────────────
def test_A2_doc_tep_ngoai_danh_sach_la_cach_ly_ĐỎ(lo, monkeypatch, capsys):
    ngoai = GOC / "docs" / "ITL" / "00_MASTER_INDEX.md"
    assert ngoai.exists()

    def a2(ri, mm, ky):
        ngoai.read_bytes()
        return a2_gia(ri, mm, ky)
    monkeypatch.setattr(c4, "A2", a2)
    assert chay(lo) == 1
    assert "CÁCH LY (canh1)" in capsys.readouterr().out


def test_dap_an_HD1_chi_mo_o_cua_so_2_A2_doc_no_la_vi_pham(lo, monkeypatch, capsys):
    da = lo["tmp"] / "da.json"
    da.write_text(json.dumps({"dong": [{"ky": {"chu": KY}, "khoa_ghep": {"chu": g.khoa(1)}, "hd_final": {"chu": "H1"}}]}), encoding="utf-8")

    def a2(ri, mm, ky):
        da.read_bytes()                                                      # A2 ⛔ được thấy đáp án
        return a2_gia(ri, mm, ky)
    monkeypatch.setattr(c4, "A2", a2)
    chay(lo, "--dap-an-hd1", str(da))
    out = capsys.readouterr().out
    assert "CÁCH LY (canh1)" in out


def test_dap_an_HD1_doc_o_cua_so_2_khong_vi_pham_va_cho_ra_tep_hd1(lo, monkeypatch):
    da = lo["tmp"] / "da.json"
    kg = g.khoa(1)
    da.write_text(json.dumps({"dong": [{"ky": {"chu": KY}, "khoa_ghep": {"chu": kg}, "hd_final": {"chu": "HD-A"}, "cdt1_final": {"chu": "C1"}}]}),
                  encoding="utf-8")
    assert chay(lo, "--dap-an-hd1", str(da), "--as-is-truot", str(ghi_truot(lo))) == 0
    with (lo["ra"] / hd.TEP_RA["hd1"].format(ky=KY)).open(encoding="utf-8") as f:
        r = {x[0]: x for x in csv.reader(f)}
    assert r["TONG"][1] == "2" and r["TONG"][2] == "2"                       # cả hai ô khớp (HD-A · C1)


def test_doc_dap_an_chi_giu_ky_can_dung(tmp_path):
    da = tmp_path / "da.json"
    da.write_text(json.dumps({"dong": [{"ky": {"chu": "2026-08"}, "khoa_ghep": {"chu": "a"}}, {"ky": {"chu": KY}, "khoa_ghep": {"chu": "b"},
                                                                                              "hd_final": {"chu": "H"}}]}), encoding="utf-8")
    d = c4.doc_dap_an_hd1(da, KY)
    assert [x["khoa_ghep"] for x in d] == ["b"] and d[0]["final"]["hd"] == "H" and d[0]["final"]["cdt1"] is None


# ───────────────────────────── --that: hai mô hình ─────────────────────────────
def test_chon_mo_hinh_A4_khac_mo_hinh_lam():
    assert c4.chon_mo_hinh_a4("sonnet") == "opus" and c4.chon_mo_hinh_a4("opus") == "sonnet"


def test_that_A3_dung_mo_hinh_lam_A4_dung_mo_hinh_khac_va_soat_nhan_ncc(lo, monkeypatch):
    dung = []

    class Gia:
        ten = "gia"
        goi_ds: list = []

        def goi(self, yc):
            Gia.goi_ds.append(yc)
            nd = json.loads(yc["messages"][-1]["content"])
            return {"stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(
                {m["id"]: {"phep": m["goi_y_ma"], "ly_do": "bia"} for m in nd["bat_thuong"]})}]}

    def fake(slug, thay_cho, nk):
        dung.append((slug, thay_cho))
        return Gia()
    monkeypatch.setattr(c4, "DUNG_NCC", fake)
    got = {}

    def a3(kq2, lt, kb, ncc=None):
        got["ncc"] = ncc
        return a3_gia(kq2, lt, kb, ncc)
    monkeypatch.setattr(c4, "A3", a3)
    rows = [bank_hang(1), bank_hang(1)]                                      # hai dòng CÙNG Số CT, khác ID PMLine ⇒ A4-02 ⇒ gọi mô hình A4
    ghi_csv(lo["ri"] / "bank.ri.csv", hd.RI_TIEN, [dict(rows[0], Num="1"), dict(rows[1], Num="2")])

    def a2(ri, mm, ky):
        kq = a2_gia(ri, mm, ky)
        kq["l1"][1][g.k("Số chứng từ")] = kq["l1"][0][g.k("Số chứng từ")]
        return kq
    monkeypatch.setattr(c4, "A2", a2)
    assert chay(lo, "--that", "--mo-hinh", "sonnet") == 0
    assert dung == [("sonnet", "claude-sonnet-5-5"), ("opus", "claude-opus-5-5")]
    assert got["ncc"] is not None and Gia.goi_ds and Gia.goi_ds[0]["model"] == "claude-opus-5-5"


# ───────────────────────────── danh mục A4-09/A4-15 từ ảnh cấu hình trong repo (quyết orchestrator 02/12 · 5a7bd0d) ─────────────────────────────
def test_tham_chieu_tu_anh_cau_hinh_repo_khong_pii_du_ba_khoa(monkeypatch):
    monkeypatch.undo()                                                          # bỏ vá autouse: đọc ảnh THẬT trong repo
    tc = c4.tham_chieu_tu_fixture()
    assert tc is not None and set(tc) == {"ven", "cdt1", "hd_can_phan_bo"}
    assert len(tc["cdt1"]) == 7 and "SHQ2 | Headquarters2" in tc["cdt1"]        # `vendor.SO_CDT1` = 7 (đo, ⛔ rỗng — Đ3)
    assert len(tc["ven"]) == 91 and all(isinstance(v, str) and v for v in tc["ven"])
    from fls.cau_hinh.vendor import NHAN_RIENG, NHAN_THUONG
    cts = {c for v in tc["ven"].values() for c in v}
    assert cts and cts <= {*NHAN_RIENG, NHAN_THUONG}                      # A4-09 (b) trên ảnh THẬT: cấu hình IX.VEN hợp lệ (mẫu số = số cach_tinh khác nhau, ≠ 0)
    assert tc["hd_can_phan_bo"] and "API | API" in tc["hd_can_phan_bo"]         # 91 = số mã vendor KHÁC NHAU của 359 dòng IX.VEN (đo 02/12) · HD cần phân bổ, Method rỗng = A4-15
    assert not tc["hd_can_phan_bo"]["API | API"]


def test_khong_co_tham_chieu_thi_dung_anh_cau_hinh_repo_va_ghi_nhan(lo, monkeypatch, capsys):
    monkeypatch.setattr(c4, "tham_chieu_tu_fixture", lambda: {"ven": {"VD1": ["thường"]}, "cdt1": {"C1"}, "hd_can_phan_bo": {}})
    assert chay(lo, tham_chieu=False) == 0
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "ảnh cấu hình" in van and "CHƯA ĐO ĐƯỢC" not in capsys.readouterr().out


def test_tham_chieu_cli_de_len_anh_cau_hinh(lo, monkeypatch, capsys):
    monkeypatch.setattr(c4, "tham_chieu_tu_fixture", lambda: pytest.fail("⛔ đọc ảnh khi đã có --tham-chieu"))
    assert chay(lo) == 0


def test_nan_ho_pe_pi_theo_tieu_de_that_hop_dong_b0fad1f():
    assert "Loại giao dịch (Payment Type)" in hd.RI_PE and "Số tiền cần thanh toán" in hd.RI_PI


def test_a4_09_tren_anh_cau_hinh_that_xanh_phia_IX_VEN(lo, monkeypatch):
    """Chạy A4-09 với danh mục THẬT của repo: phía cấu hình IX.VEN (b) ⛔ có lỗi; mẫu số (vendor, cach_tinh) > 0."""
    monkeypatch.undo()
    tc = c4.tham_chieu_tu_fixture()
    from fls.agent import a4_soat as s4
    kq = s4.soat({}, {"l1": []}, {}, tham_chieu=tc)
    assert kq["dem"]["a4_09_ven_dong"] > 0 and not [b for b in kq["bat_thuong"]["hang"] if b[0] == "A4-09"]


def test_tham_chieu_cli_ven_la_danh_sach_thi_do_ten_ro(lo, capsys):
    tc = lo["tmp"] / "tc_cu.json"
    tc.write_text(json.dumps({"ven": ["VD1"], "cdt1": ["C1"], "cach_tinh": [], "hd_can_phan_bo": {}}), encoding="utf-8")
    assert chay(lo, "--tham-chieu", str(tc), tham_chieu=False) == 2
    assert "ven" in capsys.readouterr().out


def test_dung_doi_chieu_a1_ghi_nhan_dong_RI_o_tien_khong_phai_so():
    ri = {"bank": [dict(bank_hang(1), **{"PS Có": "abc"}), bank_hang(2)]}
    dc, ghi = c4.dung_doi_chieu_a1(ri, None)
    assert any("1 dòng RI có ô tiền" in x for x in ghi) and dc["bank"]["sigma"]["co_ri"] == "1000000"


def test_doc_dap_an_hd1_mang_theo_classifying_cua_bay_khoi(tmp_path):
    da = tmp_path / "da.json"
    da.write_text(json.dumps({"dong": [{"ky": {"chu": KY}, "khoa_ghep": {"chu": "b"}, "hd_final": {"chu": "H"}, "hd_classifying": {"chu": "Need to manual input"},
                                        "cdt1_classifying": {"chu": "C1"}}]}), encoding="utf-8")
    d = c4.doc_dap_an_hd1(da, KY)
    assert d[0]["classifying"]["hd"] == "Need to manual input" and d[0]["classifying"]["cdt1"] == "C1" and d[0]["classifying"]["svc_end"] is None
    assert set(d[0]["classifying"]) == set(s4.KHOI)


# ───────────────────────────── WO-463 S2 · danh sách AS-IS trượt sống ─────────────────────────────
def a2_gia_pm(ri, mm, ky):
    """Như `a2_gia` + chỉ mục `pm` (hình A xác định được): dòng TEST-1 ↔ PM00001-1 (1 PM) ⇒ hình A; dòng khác ⛔ có PM."""
    kq = a2_gia(ri, mm, ky)
    kq["pm"] = [{"ID PMLine": "PM00001-1", "Reference number": "TEST-1", "Tổng số tiền thanh toán (Transaction Amount)": "1",
                 "Đơn vị tiền tệ (Currency)": "VND", "Status_Final": "Approve", "da_ghep": "TRUE"}]
    return kq


def dap_an_hd1_tep(lo):
    da = lo["tmp"] / "da.json"
    da.write_text(json.dumps({"dong": [{"ky": {"chu": KY}, "khoa_ghep": {"chu": g.khoa(n)}, "hd_final": {"chu": "HD-A"}, "cdt1_final": {"chu": "C1"}}
                                      for n in (1, 2)]}), encoding="utf-8")
    return da


def test_S2_as_is_truot_song_gan_ma_cho_dong_va_BAO_CAO_in_gan_mong(lo, monkeypatch):
    monkeypatch.setattr(c4, "A2", a2_gia_pm)
    da = dap_an_hd1_tep(lo)
    assert chay(lo, "--dap-an-hd1", str(da), "--as-is-truot", str(ghi_truot(lo, n=1, khoa=[g.khoa(1)]))) == 0
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "gán cho **1** dòng (mong **1** từ `do_a2_voi_raw`" in van
    with (lo["ra"] / hd.TEP_RA["hd1"].format(ky=KY)).open(encoding="utf-8") as f:
        r = {x[0]: x for x in csv.reader(f)}
    assert r["TONG"][1] == "2" and r["TONG"][5] == "2"                       # dòng 1: hai ô đáp án thành "khác AS-IS" (⛔ tính trượt); dòng 2: hai ô vào mẫu số


def test_S2_thieu_as_is_truot_khi_co_dap_an_la_DO_va_BAO_CAO_noi_chua_do(lo, capsys):
    da = dap_an_hd1_tep(lo)
    assert chay(lo, "--dap-an-hd1", str(da)) == 1
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "A2-02_AS_IS_TRUOT" in van and "chưa đo" in van
    assert chay(lo) in (0, 1)                                                   # ⛔ đáp án HD1 ⇒ ⛔ đòi danh sách


def test_S2_as_is_truot_sai_ky_la_exit_2_co_ten(lo, capsys):
    da = dap_an_hd1_tep(lo)
    assert chay(lo, "--dap-an-hd1", str(da), "--as-is-truot", str(ghi_truot(lo, ky="2026-08"))) == 2
    out = capsys.readouterr().out
    assert "as-is-truot" in out and "2026-08" not in out


def test_S2_as_is_truot_hong_cau_truc_la_exit_2(lo, capsys):
    da = dap_an_hd1_tep(lo)
    p = lo["tmp"] / "hong.json"
    p.write_text(json.dumps({"ky": KY, "khoa_ghep": "khong-phai-list"}), encoding="utf-8")
    assert chay(lo, "--dap-an-hd1", str(da), "--as-is-truot", str(p)) == 2


def test_S2_mong_lech_la_DO(lo, monkeypatch):
    monkeypatch.setattr(c4, "A2", a2_gia_pm)
    da = dap_an_hd1_tep(lo)
    assert chay(lo, "--dap-an-hd1", str(da), "--as-is-truot", str(ghi_truot(lo, n=2, khoa=[g.khoa(1)]))) == 1
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "gán 1 dòng thuộc kỳ ≠ mong 2" in van


def test_S2_tep_as_is_truot_mo_o_cua_so_2_khong_vi_pham_va_khong_vao_cua_so_1(lo):
    da = dap_an_hd1_tep(lo)
    assert chay(lo, "--dap-an-hd1", str(da), "--as-is-truot", str(ghi_truot(lo))) == 0
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "VI PHẠM **0**" in van


# ───────────────────────────── WO-463 S3 · đầu ra chỉ cho dòng thuộc kỳ ─────────────────────────────
def a2_hai_ky(ri, mm, ky):
    kq = a2_gia(ri, mm, ky)
    kq["hang_cho"] = [{"khoa_ghep": r["khoa_ghep"], "khoi": "hd", "ly_do": "HINH_F", "chi_tiet": "x", "lam_lam": "A2", "lam_boi": "A2"} for r in kq["l1"]]
    kq["l1_nguon"] = [{"khoa_ghep": r["khoa_ghep"], "A": "RI"} for r in kq["l1"]]
    return kq


def doc_csv(p):
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_S3_dau_ra_chi_co_dong_cua_ky(lo, monkeypatch):
    monkeypatch.setattr(c4, "A2", a2_hai_ky)
    ghi_csv(lo["ri"] / "bank.ri.csv", hd.RI_TIEN, [bank_hang(1), bank_hang(2, "2026-09-02", "2500000"), bank_hang(3, "2026-08-30", "700000")])
    chay(lo)
    ten = {k: v.format(ky=KY) for k, v in hd.TEP_RA.items()}
    for khoa in ("l1", "l1_nguon", "hang_cho"):
        rows = doc_csv(lo["ra"] / ten[khoa])
        assert len(rows) == 2, khoa                                              # mẫu số: 3 dòng RI (2 kỳ 09 + 1 kỳ 08) ⇒ ra 2
        assert g.khoa(3) not in {r["khoa_ghep"] for r in rows}, khoa
    assert len(doc_csv(lo["ra"] / ten["itl_adjust"])) == 2
    van = (lo["ra"] / ten["bao_cao"]).read_text(encoding="utf-8")
    assert "dòng L1 của kỳ: **2** (ngữ cảnh toàn tập **3**)" in van


def test_R1_01_ky_khong_co_dong_RI_nao_la_DO_khong_DAT(lo):
    """KQ-465 R1-01 (Đ3): RI chỉ có tháng 08, `--ky 2026-09` ⇒ ⛔ "0 dòng · KẾT ĐẠT"."""
    ghi_csv(lo["ri"] / "bank.ri.csv", hd.RI_TIEN, [bank_hang(1, "2026-08-30"), bank_hang(2, "2026-08-31")])
    assert chay(lo) == 1
    van = (lo["ra"] / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "**KẾT: ĐỎ**" in van and "kỳ 2026-09 không có dòng L1 nào (ngữ cảnh toàn tập 2)" in van
