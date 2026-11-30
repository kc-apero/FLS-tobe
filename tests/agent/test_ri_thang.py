# -*- coding: utf-8 -*-
"""`WO-395` (ISP v3.2.2 Step 0 · R0) — lô 4 CSV ⇒ ITL adjust + CCR tháng (mô hình GIẢ, ⛔ mạng, ⛔ dữ liệu thật).

Mỗi bài canh MỘT quyết định chủ 30/11 và được CHỨNG MINH ĐỎ bằng một đột biến (Đ5) — bảng ở `BG-396`:
  R0-1 nhận họ bằng VÂN TAY (⛔ tên tệp) · tệp lạ ⇒ ĐỎ nêu tên luật   (`test_nhan_ho_*`)
  R0-2 MƯỢN bản trước: tìm thấy ⇒ in nguồn + cờ · ⛔ có ⇒ ĐỎ có tên      (`test_muon_*`)
  R0-3 riêng tư: cột email bỏ TRƯỚC khi đọc giá trị                         (`test_rieng_tu_*`)
  R0-4 khuôn đầu ra ĐO: 46 cột (A–R + S…AT) + cờ · CCR một cột/ngày         (`test_khuon_*`)
  R0-5 CCR: EBT · EBA · DIF = `chưa đo được` (⛔ 0, ⛔ trống)                (`test_ccr_*`)
  R0-6 cách ly chống overfit (AC23): đọc ngoài danh sách cho phép ⇒ ĐỎ     (`test_cach_ly_*`)
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

import chay_ri_thang as crt
import dung_bo_thang as dbt
import ri_thang as rt
import sinh_lo_gia as sinh

GOC = Path(__file__).resolve().parents[2]
KY = "2026-09"
EMAIL_GIA = "example.invalid"


def chay_cli(lo: Path, ra: Path, *them: str, ky: str = KY) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(GOC / "tools" / "chay_ri_thang.py"), "--lo", str(lo), "--ky", ky,
                           "--ra", str(ra), *them], capture_output=True, text=True, timeout=300,
                          env={"PATH": "/usr/bin:/bin:/usr/local/bin", "PYTHONUTF8": "1"})


def doc_csv(p: Path) -> list[list[str]]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


@pytest.fixture()
def lo_day_du(tmp_path):
    d = tmp_path / "lo"
    sinh.ghi_lo(d, KY, hat=7)
    return d


# ═════════════════════════ R0-1 · nhận họ bằng VÂN TAY ═════════════════════════
def test_nhan_ho_bang_van_tay_khong_theo_ten(lo_day_du):
    """4 tệp tên TRUNG TÍNH (`tep_n.csv`, thứ tự xáo) ⇒ mỗi tệp nhận ĐÚNG họ bằng tiêu đề; mẫu số 4 (Đ3)."""
    ds, _ = rt.doc_thu_muc(lo_day_du)
    assert len(ds) == 4
    ho = {t.ho for t in ds}
    assert ho == set(rt.HO), ho
    assert {t.luat for t in ds} == {"NH-01", "NH-02", "NH-03", "NH-04"}
    assert all(t.ten.startswith("tep_") for t in ds)           # ⛔ tên tệp không mang họ
    # tiêu đề nằm ở hàng khác nhau (đo: bank 3 · FPS 2 · H1000 3 · PLT 7) ⇒ tìm bằng vân tay trong 10 hàng đầu
    assert {t.ho: t.dong_td for t in ds} == {"bank": 3, "p100": 2, "h1000": 3, "plt": 7}


def test_nhan_ho_doi_ten_tep_khong_doi_ket_qua(lo_day_du, tmp_path):
    """Đổi tên tệp bank thành `p100.csv` (nói dối) ⇒ vẫn là bank: vân tay thắng tên."""
    nguon = [t for t in rt.doc_thu_muc(lo_day_du)[0] if t.ho == "bank"][0].duong
    d = tmp_path / "lo2"
    d.mkdir()
    (d / "p100.csv").write_bytes(nguon.read_bytes())
    t = rt.doc_tep(d / "p100.csv")
    assert t.ho == "bank" and t.luat == "NH-01"


def test_nhan_ho_tep_la_do_co_ten_luat(tmp_path):
    d = tmp_path / "lo"
    d.mkdir()
    (d / "la.csv").write_text("Cột A,Cột B,Cột C\n1,2,3\n", encoding="utf-8")
    ds, _ = rt.doc_thu_muc(d)
    assert ds[0].ho is None and "R-NHAN-HO-01" in ds[0].loi[0]
    r = rt.lap_lo(ds, [], KY, False)
    assert any("R-NHAN-HO-01" in x for x in r.loi)
    cp = chay_cli(d, tmp_path / "ra")
    assert cp.returncode == 1 and "R-NHAN-HO-01" in cp.stdout and "KẾT: ĐỎ" in cp.stdout


def test_nhan_ho_tieu_de_khuyet_cot_dinh_nghia_gan_nhat(tmp_path):
    """Bank thiếu `ID PMLine` ⇒ không khớp NH-01; vẫn khớp NH-05 (bank dạng 7) — và KHÔNG nhầm thành họ khác."""
    td = [c for c in sinh.TD_L1[:7]]
    p = tmp_path / "b.csv"
    p.write_text(",".join(td) + "\n2026-09-02,X1,mô tả,VND,1000,,1121.01\n", encoding="utf-8")
    t = rt.doc_tep(p)
    assert (t.ho, t.luat) == ("bank", "NH-05")
    assert len(t.cot_vang) == len(rt.LUOC_DO["bank"]) - 7        # cột vắng đếm, ô để trống


# ═════════════════════════ R0-2 · MƯỢN bản trước ═════════════════════════
def test_muon_thang_h1000_tu_kho_truoc_tim_thay(tmp_path):
    """Lô thiếu hẳn H1000 ⇒ mượn kỳ 2026-08 của lô trước; in tệp + vân tay; không nhiều hơn một lần mượn."""
    lo, truoc, ra = tmp_path / "lo", tmp_path / "truoc", tmp_path / "ra"
    sinh.ghi_lo(lo, KY, hat=7, bo_ho=("h1000",))
    sinh.ghi_lo(truoc / "lo_8", "2026-08", hat=3)
    cp = chay_cli(lo, ra, "--kho-truoc", str(truoc))
    assert cp.returncode == 0, cp.stdout
    assert "MƯỢN h1000 2026-08 ← tep_" in cp.stdout and "vân tay tiêu đề" in cp.stdout
    bc = (ra / f"BAO_CAO_{KY}.md").read_text(encoding="utf-8")
    assert "MƯỢN `h1000` kỳ **2026-08** (cần 2026-09)" in bc
    assert bc.count("MƯỢN `h1000`") == 1


def test_muon_thang_trong_chinh_tep_lo(tmp_path):
    """Tệp H1000 của lô chỉ có dòng tháng 8 (tab năm) ⇒ mượn THÁNG 8 ngay trong tệp ấy (bản gần nhất TRƯỚC kỳ)."""
    lo = tmp_path / "lo"
    sinh.ghi_lo(lo, KY, hat=7, thang_h1000="2026-08")
    ds, _ = rt.doc_thu_muc(lo)
    r = rt.lap_lo(ds, [], KY, False)
    assert not r.loi, r.loi
    m = [x for x in r.muon if x["ho"] == "h1000"]
    assert len(m) == 1 and m[0]["kieu"] == "thang" and m[0]["ky_muon"] == "2026-08" and m[0]["so_dong"] == 12
    assert all(d.muon == "MUON" for d in r.dong["h1000"]) and len(r.dong["h1000"]) == 12


def test_muon_khong_co_ban_truoc_la_do_co_ten(tmp_path):
    """⛔ có bản trước ⇒ ĐỎ nêu HỌ + vì sao (`R-MUON-01`); ⛔ im lặng rỗng, ⛔ 0 dòng."""
    lo = tmp_path / "lo"
    sinh.ghi_lo(lo, KY, hat=7, bo_ho=("plt",))
    # (a) không khai --kho-truoc
    cp = chay_cli(lo, tmp_path / "ra1")
    assert cp.returncode == 1 and "R-MUON-01" in cp.stdout and "plt" in cp.stdout and "⛔ khai `--kho-truoc`" in cp.stdout
    # (b) --kho-truoc chỉ có kỳ SAU (2026-10) ⇒ vẫn không mượn được (chỉ mượn bản TRƯỚC)
    sau = tmp_path / "sau"
    sinh.ghi_lo(sau, "2026-10", hat=3)
    cp = chay_cli(lo, tmp_path / "ra2", "--kho-truoc", str(sau))
    assert cp.returncode == 1 and "R-MUON-01" in cp.stdout and "`--kho-truoc` ⛔ có bản sớm hơn" in cp.stdout
    assert not list((tmp_path / "ra2").glob("ITL_ADJUST_*.csv")) and not list((tmp_path / "ra1").glob("CCR_*.csv"))


def test_muon_ngay_bank_co_co_muon_o_itl_va_ccr(tmp_path):
    """Ngày của kỳ ⛔ có dòng bank ở lô ⇒ mượn dòng CÙNG ngày ở lô trước; dòng ITL + dòng CCR mang cờ `MƯỢN`."""
    lo, truoc, ra = tmp_path / "lo", tmp_path / "truoc", tmp_path / "ra"
    sinh.ghi_lo(lo, KY, hat=7, so_bank=10)
    sinh.ghi_lo(truoc / "lo_cu", KY, hat=11, so_bank=60)
    ds, _ = rt.doc_thu_muc(lo)
    tr, _ = rt.doc_thu_muc(truoc, True)
    r = rt.lap_lo(ds, tr, KY, True)
    muon_bank = [m for m in r.muon if m["ho"] == "bank"]
    assert muon_bank and all(m["kieu"] == "ngay" for m in muon_bank)
    n_muon = sum(m["so_dong"] for m in muon_bank)
    assert n_muon == sum(1 for d in r.dong["bank"] if d.muon) > 0
    cp = chay_cli(lo, ra, "--kho-truoc", str(truoc))
    assert cp.returncode == 0, cp.stdout
    itl = doc_csv(ra / f"ITL_ADJUST_{KY}.csv")
    assert itl[0][-1] == rt.COT_CO_MUON
    co_co = [h for h in itl[1:] if h[-1]]
    assert len(co_co) == n_muon and all(h[-1].startswith("MUON:bank") for h in co_co)
    ccr = doc_csv(ra / f"CCR_{KY}.csv")
    assert ccr[0][-1] == rt.COT_CO_MUON and any(h[-1].startswith("MUON:bank:") for h in ccr[1:])


# ═════════════════════════ R0-3 · riêng tư ═════════════════════════
def test_rieng_tu_bo_hai_cot_email_truoc_khi_doc(lo_day_du, tmp_path):
    t = [x for x in rt.doc_thu_muc(lo_day_du)[0] if x.ho == "p100"][0]
    assert t.bo_cam == ["Email Address", "Email cấp quản lý/ liên quan PI"]
    gop = "\n".join("|".join(v) for _, v, _ in t.hang)
    assert EMAIL_GIA not in gop and "@" not in gop
    assert len(t.hang) == 36 and len(t.hang[0][1]) == len(rt.LUOC_DO["p100"])     # chỉ cột LUOC_DO ⇒ 15
    # mẫu số (Đ3): tệp nguồn CÓ chứa email giả — nếu không, phép "0 email" xanh trên tập rỗng
    assert EMAIL_GIA in t.duong.read_text(encoding="utf-8")


def test_rieng_tu_dau_ra_va_kho_khong_giu_email(lo_day_du, tmp_path):
    ra = tmp_path / "ra"
    cp = chay_cli(lo_day_du, ra)
    assert cp.returncode == 0, cp.stdout
    tep = sorted(ra.rglob("*"))
    assert len([x for x in tep if x.is_file()]) >= 4
    for x in tep:
        if x.is_file():
            assert EMAIL_GIA.encode() not in x.read_bytes(), x.name
    assert not list(ra.glob(".kho_tam_*")) and not list(ra.rglob("*.sqlite"))     # kho TẠM dọn cuối lượt
    assert oct(ra.stat().st_mode & 0o777) == "0o700"
    assert all(oct(x.stat().st_mode & 0o777) == "0o600" for x in ra.iterdir() if x.is_file())


def test_rieng_tu_moi_cot_ten_email_bi_bo():
    assert rt.la_cot_cam("Email Address") and rt.la_cot_cam("Email cấp quản lý/ liên quan PI")
    assert rt.la_cot_cam("  EMAIL   khác ") and not rt.la_cot_cam("Tên tài khoản")


# ═════════════════════════ R0-4 · khuôn đầu ra ĐO ═════════════════════════
def test_khuon_itl_do_46_cot_va_ghim_voi_bo_thang():
    assert len(rt.KHUON_ITL_DO) == 46
    assert rt.KHUON_ITL_DO[0] == ("A", "Ngày chứng từ") and rt.KHUON_ITL_DO[17] == ("R", "ITL ID")
    assert rt.KHUON_ITL_DO[18][0] == "S" and rt.KHUON_ITL_DO[-1][0] == "AT"
    assert [c for c, _ in rt.KHUON_ITL_DO[18:]][:4] == ["S", "T", "U", "V"]
    assert rt.KHOI == dbt.KHOI and rt.TEN_KHOI == dbt.TEN_KHOI                      # ghim chống trôi
    for j, k in enumerate(rt.KHOI):                                                   # khối j = S.. + 4j
        assert [t for _, t in rt.KHUON_ITL_DO[18 + 4 * j:22 + 4 * j]] == [rt.cot_khoi(k, l) for l in rt.LOAI_COT_KHOI]
    assert len({t for _, t in rt.KHUON_ITL_DO}) == 46


def test_khuon_itl_va_ccr_ghi_ra_dung_so_cot(lo_day_du, tmp_path):
    ra = tmp_path / "ra"
    assert chay_cli(lo_day_du, ra).returncode == 0
    itl = doc_csv(ra / f"ITL_ADJUST_{KY}.csv")
    assert len(itl[0]) == 46 + 1 and itl[0][:-1] == [t for _, t in rt.KHUON_ITL_DO]
    assert len(itl) - 1 == 60 and all(len(h) == 47 for h in itl)
    ccr = doc_csv(ra / f"CCR_{KY}.csv")
    assert len(ccr[0]) == len(crt.KHUON_CCR_NHAN) + 30 + 1                             # một cột mỗi ngày của tháng 9 = 30
    assert ccr[0][len(crt.KHUON_CCR_NHAN)] == "1-Sep-26" and ccr[0][-2] == "30-Sep-26"
    assert all(len(h) == len(ccr[0]) for h in ccr)


# ═════════════════════════ R0-5 · CCR `chưa đo được` ═════════════════════════
def test_ccr_ebt_eba_dif_la_chua_do_duoc_khong_phai_0_hay_trong(lo_day_du, tmp_path):
    ra = tmp_path / "ra"
    assert chay_cli(lo_day_du, ra).returncode == 0
    ccr = doc_csv(ra / f"CCR_{KY}.csv")
    n = len(crt.KHUON_CCR_NHAN)
    dong_chua_do = [h for h in ccr[1:] if h[n - 1] in rt.CCR_DONG_TRONG]
    assert len(dong_chua_do) == 3 * 3                                    # Đ3: 3 tài khoản × (EBT · EBA · DIF) — mẫu số ≠ 0
    for h in dong_chua_do:
        assert set(h[n:n + 30]) == {"chưa đo được"}                      # ⛔ "0" · ⛔ ""
    dong_so = [h for h in ccr[1:] if h[n - 1] in rt.CCR_DONG_ACCOUNTING]
    assert len(dong_so) == 9 and all(c not in ("", "chưa đo được") for h in dong_so for c in h[n:n + 30])


def test_ccr_vong_nay_khong_co_tep_thu_5(lo_day_du):
    """Hợp đồng chữ: lý do ghi trong báo cáo; ⛔ có hàm nào tự điền EBT/EBA/DIF."""
    assert rt.CCR_CHUA_DO == "chưa đo được" and "tệp thứ 5" in rt.CCR_LY_DO_TRONG
    assert len(rt.CCR_DONG_TRONG) == 3 and "DIF" in rt.CCR_DONG_TRONG[2]


# ═════════════════════════ R0-6 · cách ly (AC23) ═════════════════════════
def test_cach_ly_xet_cam_docs_tests_va_cho_phep_lo(tmp_path):
    lo = tmp_path / "lo"
    lo.mkdir()
    xet = crt.cho_phep([], [tmp_path])
    assert xet(str(GOC / "docs" / "ITL" / "00_MASTER_INDEX.md")) and "CẤM" in xet(str(GOC / "docs" / "ITL" / "00_MASTER_INDEX.md"))
    assert "CẤM" in xet(str(GOC / "tests" / "fixture" / "x.json"))
    assert xet(str(lo / "tep_1.csv")) is None and xet(str(GOC / "fls" / "agent" / "chuoi.py")) is None
    assert xet("/home/ai_do_khac/du_lieu.csv") == "ngoài danh sách cho phép"


def test_cach_ly_lan_chay_gia_doc_0_tep_vi_pham(lo_day_du, tmp_path):
    cp = chay_cli(lo_day_du, tmp_path / "ra")
    assert cp.returncode == 0 and "vi phạm 0" in cp.stdout and "mạng vi phạm []" in cp.stdout
    bc = (tmp_path / "ra" / f"BAO_CAO_{KY}.md").read_text(encoding="utf-8")
    assert "VI PHẠM: **0**" in bc and "tệp DỮ LIỆU trong repo đã mở:" in bc


def test_cach_ly_canh_bat_duoc_khi_mot_buoc_doc_dap_an(lo_day_du, tmp_path, monkeypatch):
    """Giả lập MỘT bước lén đọc tệp trong `docs/` (nơi có đáp án) ⇒ lượt ĐỎ nêu CÁCH LY — canh có RĂNG, ⛔ xanh trên tập rỗng."""
    goc = rt.doc_thu_muc
    cam = GOC / "docs" / "ITL" / "00_MASTER_INDEX.md"

    def doc_len(*a, **k):
        with open(cam, "rb") as f:
            f.read(1)
        return goc(*a, **k)
    monkeypatch.setattr(rt, "doc_thu_muc", doc_len)
    ns = crt.argparse.Namespace(lo=str(lo_day_du), ky=KY, ra=str(tmp_path / "ra"), kho_truoc=None, kho="sqlite", dsn=None,
                                toi_da_ca=400, that=False, mo_hinh=None, tran_usd=1.5)
    ma, b = crt.chay(ns)
    assert ma == 1 and any(x.startswith("CÁCH LY") for x in b["do"])
    assert str(cam) in b["canh"]["vi_pham"] and "CẤM" in b["canh"]["vi_pham"][str(cam)]


# ═════════════════════════ chế độ THẬT — chốt, KHÔNG gọi mạng ═════════════════════════
def test_that_doi_mo_hinh_va_tran_mac_dinh(monkeypatch, tmp_path):
    assert crt.main(["--lo", str(tmp_path), "--ky", KY, "--ra", str(tmp_path / "r"), "--that"]) == 2     # thiếu --mo-hinh
    assert crt.SLUG_MO_HINH == {"sonnet": "anthropic/claude-sonnet-5.5", "opus": "anthropic/claude-opus-5.5"}
    assert crt.TRAN_USD_LO == 1.5
    for k in ("OPENROUTER_API_KEY", "FLS_CHO_GOI_API", "FLS_OPENROUTER_DU_LIEU_XAC_NHAN", "FLS_NHA_CUNG_CAP"):
        monkeypatch.delenv(k, raising=False)
    from fls.agent import mo_hinh as mh
    with pytest.raises(mh.CamGoiThat):                                   # thiếu chốt ⇒ 0 byte gửi đi
        crt.dung_ncc_that("opus", 1.5, [])
    monkeypatch.setenv("FLS_NHA_CUNG_CAP", "openrouter")
    monkeypatch.setenv("FLS_CHO_GOI_API", "1")
    monkeypatch.setenv("FLS_OPENROUTER_DU_LIEU_XAC_NHAN", "1")
    monkeypatch.setenv("OPENROUTER_API_KEY", "khoa-gia-khong-bao-gio-gui")
    for ten, slug in crt.SLUG_MO_HINH.items():
        ncc = crt.dung_ncc_that(ten, 1.5, [])
        assert ncc and all(a.mo_hinh.ma == slug and a.tran_usd == 1.5 for a in ncc.values())
        assert "khoa-gia" not in repr(ncc)                               # ⛔ lộ khoá qua repr


def test_sinh_lo_gia_tat_dinh_va_khong_that(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    sinh.ghi_lo(a, KY, hat=5)
    sinh.ghi_lo(b, KY, hat=5)
    assert sorted(x.read_bytes() for x in a.iterdir()) == sorted(x.read_bytes() for x in b.iterdir())
    van = "\n".join(x.read_text(encoding="utf-8") for x in a.iterdir())
    assert "FAKE-0001" in van and EMAIL_GIA in van                       # giá trị tổng hợp có thật trong tệp (Đ3)


@pytest.mark.parametrize("chu,iso", [("2026-09-03 10:20:11", "2026-09-03"), ("03/09/2026", "2026-09-03"),
                                     ("3-Sep-26", "2026-09-03"), ("20260903", "2026-09-03"), ("202609", "2026-09-01"),
                                     ("46268", "2026-09-03")])
def test_phan_tich_ngay_cac_dang(chu, iso):
    assert rt.phan_tich_ngay(chu)[0] == iso


def test_phan_tich_ngay_mo_ho_dm_duoc_danh_dau_va_rac_la_none():
    assert rt.phan_tich_ngay("03/09/2026") == ("2026-09-03", True)       # D/M mơ hồ (VN) ⇒ đánh dấu
    assert rt.phan_tich_ngay("25/09/2026") == ("2026-09-25", False)
    assert rt.phan_tich_ngay("không phải ngày")[0] is None and rt.phan_tich_ngay("")[0] is None


def test_cach_ly_mang_ghi_ten_may_tu_dns_khong_phai_ip():
    """`socket.connect` chỉ cho IP (openrouter.ai ⇒ IP đổi ⇒ canh theo IP sẽ ĐỎ GIẢ khi chủ chạy THẬT). Canh theo TÊN MÁY tra DNS."""
    import socket
    with crt.CanhDoc() as canh:
        with pytest.raises(OSError):
            socket.getaddrinfo("khong-ton-tai.invalid", 80)
    xet = crt.cho_phep([], [])
    assert dict(canh.mang) == {"khong-ton-tai.invalid": 1}
    assert crt.phan_loai_doc(canh, xet, {"localhost"})["mang_vi_pham"] == ["khong-ton-tai.invalid"]
    assert crt.phan_loai_doc(canh, xet, {"localhost", "khong-ton-tai.invalid"})["mang_vi_pham"] == []


# ═════════════════════════ `--that` qua máy chủ OpenRouter GIẢ 127.0.0.1 (⛔ mạng ngoài, ⛔ tiền) ═════════════════════════
MT_GIA = {"FLS_CHO_GOI_API": "1", "FLS_NHA_CUNG_CAP": "openrouter", "OPENROUTER_API_KEY": "khoa-gia-bai-thu",
          "FLS_OPENROUTER_DU_LIEU_XAC_NHAN": "1"}


def _ns(lo, ra, **kw):
    d = dict(lo=str(lo), ky=KY, ra=str(ra), kho_truoc=None, kho="sqlite", dsn=None, toi_da_ca=400, that=False,
             mo_hinh=None, tran_usd=1.5)
    d.update(kw)
    return crt.argparse.Namespace(**d)


@pytest.mark.parametrize("ten", ["sonnet", "opus"])
def test_that_gia_hai_mo_hinh_chay_het_chuoi_va_ghi_nhat_ky(ten, lo_day_du, tmp_path, monkeypatch):
    """Đường THẬT (adapter `requests` ↔ máy chủ giả): cả A1·A2·A3 gọi ĐÚNG slug chủ chọn · có token · USD nhãn · nhật ký CHỈ đếm."""
    import openrouter_gia as og
    ra = tmp_path / "ra"
    with og.may_chu_gia() as (goc, tt):
        real = crt.dung_ncc_that
        monkeypatch.setattr(crt, "dung_ncc_that", lambda m, t, nk: real(m, t, nk, moi_truong=dict(MT_GIA), goc_api=goc))
        ma, b = crt.chay(_ns(lo_day_du, ra, that=True, mo_hinh=ten))
    assert ma == 0, b["do"]
    assert b["che_do"] == "THẬT" and b["chuoi"] == "ĐẠT"
    assert b["chi_phi"]["so_goi"] > 0 and b["chi_phi"]["token_vao"] > 0 and len(tt.yeu_cau) == b["chi_phi"]["so_goi"]
    assert {y["than"].get("model") for y in tt.yeu_cau} == {crt.SLUG_MO_HINH[ten]}        # ⛔ lẫn mô hình
    assert "THẬT" in b["usd_nhan"] or "ƯỚC" in b["usd_nhan"]
    assert b["canh"]["mang_vi_pham"] == [] and b["canh"]["vi_pham"] == {}
    nk = list(ra.glob("*_ri_thang_2026-09.json"))
    assert len(nk) == 1 and "khoa-gia-bai-thu" not in nk[0].read_text(encoding="utf-8") and EMAIL_GIA not in nk[0].read_text(encoding="utf-8")
    for x in tt.yeu_cau:                                                                   # ⛔ email giả không bao giờ tới mô hình
        assert EMAIL_GIA not in json.dumps(x["than"], ensure_ascii=False)


def test_that_gia_vuot_tran_dung_co_ten_nhung_van_ghi_itl_va_ccr(lo_day_du, tmp_path, monkeypatch):
    """Trần 1,50 USD/lô: hết trần giữa chừng ⇒ chuỗi DỪNG có tên, lượt ĐỎ — nhưng ITL + CCR của máy vẫn ghi (chủ có số để so)."""
    import openrouter_gia as og
    ra = tmp_path / "ra"
    with og.may_chu_gia() as (goc, _tt):
        real = crt.dung_ncc_that
        monkeypatch.setattr(crt, "dung_ncc_that", lambda m, t, nk: real(m, 0.0000001, nk, moi_truong=dict(MT_GIA), goc_api=goc))
        ma, b = crt.chay(_ns(lo_day_du, ra, that=True, mo_hinh="opus"))
    assert ma == 1 and any("VuotTran" in x for x in b["do"])
    assert (ra / f"ITL_ADJUST_{KY}.csv").is_file() and (ra / f"CCR_{KY}.csv").is_file()


def test_muon_p100_so_mo_khi_lo_khong_co_tep_fps(tmp_path):
    """FPS (= P100) là SỔ MỞ: lô ⛔ có tệp FPS ⇒ mượn TRỌN tệp FPS lô trước mới nhất (dòng ≤ cuối kỳ); dòng mang `MUON`."""
    lo, truoc = tmp_path / "lo", tmp_path / "truoc"
    sinh.ghi_lo(lo, KY, hat=7, bo_ho=("p100",))
    sinh.ghi_lo(truoc / "lo_8", "2026-08", hat=3)
    ds, _ = rt.doc_thu_muc(lo)
    tr, _ = rt.doc_thu_muc(truoc, True)
    r = rt.lap_lo(ds, tr, KY, True)
    m = [x for x in r.muon if x["ho"] == "p100"]
    assert not r.loi and len(m) == 1 and m[0]["kieu"] == "so_mo" and m[0]["so_dong"] > 0
    assert len(r.dong["p100"]) == m[0]["so_dong"] and all(d.muon == "MUON" for d in r.dong["p100"])


def test_nhieu_tep_cung_ho_duoc_gop_va_canh_bao(lo_day_du, tmp_path):
    d = tmp_path / "lo2"
    sinh.ghi_lo(d, KY, hat=7)
    bank = [t for t in rt.doc_thu_muc(d)[0] if t.ho == "bank"][0].duong
    (d / "them.csv").write_bytes(bank.read_bytes())                  # tệp bank thứ hai (cùng tiêu đề)
    ds, _ = rt.doc_thu_muc(d)
    r = rt.lap_lo(ds, [], KY, False)
    assert len(r.dong["bank"]) == 120 and any("họ bank: 2 tệp" in w for w in r.canh_bao)


def test_cli_in_dong_nhan_ho_cho_chu_thay_ngay(lo_day_du, tmp_path):
    cp = chay_cli(lo_day_du, tmp_path / "ra")
    nhan = [l for l in cp.stdout.splitlines() if l.startswith("NHẬN ")]
    assert len(nhan) == 4 and {l.split()[1] for l in nhan} == set(rt.HO)
    assert any("p100" in l and "bỏ cột Email Address + Email cấp quản lý/ liên quan PI" in l for l in nhan)


def test_tieu_de_khac_hoa_thuong_va_khoang_trang_van_nhan_va_doc_dung_cot(tmp_path):
    """Vân tay so KHÔNG phân biệt hoa/thường + gộp khoảng trắng ⇒ phép CHIẾU cột cũng phải thế (bản đầu: nhận họ nhưng đọc cột = rỗng)."""
    td = [c.upper() if i % 2 else f" {c}  " for i, c in enumerate(sinh.TD_L1)]
    p = tmp_path / "b.csv"
    hang = [td, ["2026-09-02", "FAKE-9", "mô tả", "VND", "1000", "", "1121.01"] + [""] * (len(td) - 7)]
    with open(p, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(hang)
    t = rt.doc_tep(p)
    assert (t.ho, t.luat) == ("bank", "NH-01") and len(t.hang) == 1
    v = dict(zip(rt.LUOC_DO["bank"], t.hang[0][1]))
    assert v["Số chứng từ"] == "FAKE-9" and v["PS Nợ"] == "1000" and v["Tài khoản"] == "1121.01" and v["Đơn vị tiền tệ"] == "VND"


@pytest.mark.parametrize("chu,mong,mo_ho", [("500,000", "500000", False), ("1,234,567", "1234567", False),
                                           ("1,234,567.89", "1234567.89", False), ("1.234.567,89", "1234567.89", False),
                                           ("12,5", "12.5", False), ("12,50", "12.50", False), ("3,080", "3080", False),
                                           ("(1,500)", "-1500", False), ("-2,000", "-2000", False), ("1.234", "1234", True),
                                           ("", "", False), ("1234567", "1234567", False), ("3080.5", "3080.5", False)])
def test_chuan_so_phay_nghin_khong_bi_doc_thanh_thap_phan(chu, mong, mo_ho):
    """Bia: `parse_so("500,000")` = 500 (VN thập phân) ⇒ tiền sai 1000 lần. Chuẩn hoá khi ĐỌC: phẩy + đúng 3 số = NGHÌN."""
    assert rt.chuan_so(chu) == (mong, mo_ho)


def test_so_tien_dang_hien_thi_vao_dung_ca_itl_va_ccr(tmp_path):
    """Ô tiền `500,000` / `1,250,000` (hiển thị) ⇒ ITL `PS Nợ` = 500000 và CCR cộng 500000 (⛔ 500) — đo trên chính tệp CSV."""
    lo = tmp_path / "lo"
    sinh.ghi_lo(lo, KY, hat=7, so_bank=12)
    bank = [t for t in rt.doc_thu_muc(lo)[0] if t.ho == "bank"][0].duong
    ro = doc_csv(bank)
    td = ro[2]
    i_no, i_co = td.index("PS Nợ"), td.index("PS Có")
    ro[3][i_no], ro[3][i_co] = "500,000", ""
    ro[4][i_no], ro[4][i_co] = "", "1,250,000"
    with open(bank, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(ro)
    ra = tmp_path / "ra"
    assert chay_cli(lo, ra).returncode == 0
    itl = doc_csv(ra / f"ITL_ADJUST_{KY}.csv")
    ten = itl[0]
    nho, co_ = ten.index("PS Nợ"), ten.index("PS Có")
    # dòng ITL sắp theo thứ tự nạp (ngày tăng dần) — tìm qua số chứng từ của hai dòng đã sửa
    dong = {h[1]: h for h in itl[1:]}
    assert dong[ro[3][1]][nho] == "500000" and dong[ro[4][1]][co_] == "1250000"
    ccr = doc_csv(ra / f"CCR_{KY}.csv")
    nl = len(crt.KHUON_CCR_NHAN)
    tong_no = sum(float(c) for h in ccr[1:] if h[nl - 1] == rt.CCR_DONG_ACCOUNTING[0] for c in h[nl:nl + 30])
    mong = sum(float(rt.chuan_so(r[i_no])[0] or 0) for r in ro[3:])
    assert len(ro[3:]) == 12 and mong > 500000 and abs(tong_no - mong) < 1e-6, (tong_no, mong)    # Σ Nợ CCR = Σ Nợ tệp
