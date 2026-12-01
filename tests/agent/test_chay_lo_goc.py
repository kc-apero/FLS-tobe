# -*- coding: utf-8 -*-
"""`WO-427` (lát 02/12 · làn D) — CLI `tools/chay_lo_goc.py` chế độ THƯ MỤC: tệp gốc + RI ⇒ ITL_ADJUST + CCR (GIẢ, 0 đồng).

Hàm làn A (`nhan` · `chuan_hoa`) và B (`de_xuat`) là GIẢ đúng chữ ký (`ham_lan_gia.py`). Mỗi bài canh MỘT điều và có một
đột biến chứng minh ĐỎ ở `BG-428` (Đ5):
  AC-D1  gốc bank DA_DUYET + RI FPS (+ `--anh-xa`) ⇒ `KẾT: ĐẠT` · `ITL_ADJUST` · `CCR`      (`test_ac_d1_*`)
  AC-D2  `KHUON_MOI` ⇒ exit 3 + `DE_XUAT_<tệp>.json` · ĐỎ đối chiếu ⇒ exit 2 + luật         (`test_ac_d2_*`)
  D3     thiếu H1000/PLT ⇒ CẢNH BÁO có tên, vẫn ra ITL/CCR · R0 giữ nguyên khi ⛔ cờ         (`test_d3_*`)
  khác   thư mục rỗng ⇒ ĐỎ (Đ3) · `--that` ⛔ `--mo-hinh` · khoá ⛔ lọt log                     (`test_*`)
"""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import chay_lo_goc as clg
from tests.agent import ham_lan_gia as g
import ri_thang as rt
import sinh_lo_gia as sinh

GOC = Path(__file__).resolve().parents[2]
KY = "2026-09"
VO = GOC / "tests" / "agent" / "chay_lo_goc_gia.py"


def chay_cli(*args: str, moi_truong: dict | None = None) -> subprocess.CompletedProcess:
    env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "PYTHONUTF8": "1", **(moi_truong or {})}
    return subprocess.run([sys.executable, str(VO), *args], capture_output=True, text=True, timeout=600, env=env)


def ghi(p: Path, hang: list[list[str]]) -> None:
    with open(p, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(hang)


@pytest.fixture()
def cac_ho():
    return sinh.sinh_cac_ho(KY, hat=7, so_bank=40)


@pytest.fixture()
def lo_goc(tmp_path, cac_ho):
    """Thư mục: MỘT tệp bank GỐC (tiêu đề `G:…`) + MỘT tệp FPS (RI). ⛔ H1000 · PLT (D3). + bản ánh xạ đã duyệt."""
    d = tmp_path / "thu_muc"
    d.mkdir()
    (d / "ngan_hang_goc.csv").write_bytes(g.goc_tu_ri_bank(cac_ho["bank"]))
    ghi(d / "fps.csv", cac_ho["p100"])
    vt = g.van_tay_goc((d / "ngan_hang_goc.csv").read_bytes())
    ban = tmp_path / "ban.json"
    ban.write_text(json.dumps(g.ban_cho(vt)), encoding="utf-8")
    return d, ban


def doc_csv(p: Path) -> list[list[str]]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


# ═════════════════════════ AC-D1 · chạy ĐẦU–CUỐI ═════════════════════════
def test_ac_d1_goc_cong_ri_ra_itl_va_ccr(lo_goc, tmp_path):
    d, ban = lo_goc
    ra = tmp_path / "ra"
    r = chay_cli("--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY, "--ra", str(ra))
    assert r.returncode == 0, r.stdout[-2500:] + r.stderr[-1500:]
    assert "KẾT: ĐẠT" in r.stdout
    itl, ccr = ra / f"ITL_ADJUST_{KY}.csv", ra / f"CCR_{KY}.csv"
    assert itl.is_file() and ccr.is_file()
    # mẫu số (Đ3): số dòng ITL = số dòng bank GỐC (40 giao dịch) — ⛔ xanh trên tập rỗng
    n_goc = len(g._hang_dau((d / "ngan_hang_goc.csv").read_bytes())) - 3
    assert n_goc == 40
    assert len(doc_csv(itl)) - 1 == 40
    assert len(doc_csv(ccr)) > 1
    # quyền: tệp ra 600 · thư mục 700 (dữ liệu thật ở Cloud Run)
    assert oct(itl.stat().st_mode & 0o777) == "0o600"
    assert oct(ra.stat().st_mode & 0o777) == "0o700"


def test_ac_d1_ri_chuan_hoa_la_tep_ri_doc_lai_duoc(lo_goc, tmp_path):
    """RI do MÃ chuẩn hoá ghi ra phải được `ri_thang` nhận lại là bank (cùng vân tay tiêu đề `LUOC_DO`) — ⛔ chỉ 'có tệp'."""
    d, ban = lo_goc
    ra = tmp_path / "ra"
    r = chay_cli("--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY, "--ra", str(ra))
    assert r.returncode == 0, r.stdout[-2000:]
    ds, _ = rt.doc_thu_muc(ra / clg.THU_MUC_RI)
    assert sorted(t.ho for t in ds) == ["bank", "p100"]          # 1 bank chuẩn hoá + 1 FPS chép; H1000 · PLT ⛔ có
    assert next(t for t in ds if t.ho == "bank").so_dong_tho == 40


# ═════════════════════════ AC-D2 ═════════════════════════
def test_ac_d2_khuon_moi_exit_3_va_ghi_de_xuat(lo_goc, tmp_path):
    """⛔ `--anh-xa` ⇒ tệp gốc là KHUÔN MỚI: ghi `DE_XUAT_<tệp>.json` (bản K1), exit 3, ⛔ chạy engine."""
    d, _ = lo_goc
    ra = tmp_path / "ra"
    r = chay_cli("--thu-muc", str(d), "--ky", KY, "--ra", str(ra))
    assert r.returncode == 3, r.stdout[-2500:] + r.stderr[-1500:]
    assert "chờ duyệt" in r.stdout.lower() and "KẾT: CHỜ DUYỆT" in r.stdout
    dx = ra / "DE_XUAT_ngan_hang_goc.csv.json"
    assert dx.is_file()
    ban = json.loads(dx.read_text(encoding="utf-8"))
    from fls.nap_csv import khuon_anh_xa as k
    assert set(k.KHOA_BAN) <= set(ban), set(k.KHOA_BAN) - set(ban)
    assert not list(ra.glob("ITL_ADJUST_*")) and not list(ra.glob("CCR_*"))
    assert oct(dx.stat().st_mode & 0o777) == "0o600"


def test_ac_d2_doi_chieu_do_exit_2_neu_luat(lo_goc, tmp_path):
    d, ban = lo_goc
    ra = tmp_path / "ra"
    r = chay_cli("--chuan-hoa-do", "R-ANHXA-05,R-ANHXA-07", "--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY,
                 "--ra", str(ra))
    assert r.returncode == 2, r.stdout[-2500:]
    assert "R-ANHXA-05" in r.stdout and "R-ANHXA-07" in r.stdout and "ngan_hang_goc.csv" in r.stdout
    assert "KẾT: ĐỎ" in r.stdout
    assert not list(ra.glob("ITL_ADJUST_*"))                    # ĐỎ ⇒ DỪNG, ⛔ chạy tiếp trên số sai


def test_ac_d2_ban_thieu_khoa_do_ngay(lo_goc, tmp_path):
    d, ban = lo_goc
    b = json.loads(ban.read_text(encoding="utf-8"))
    del b["quy_tac_dau"]
    ban.write_text(json.dumps(b), encoding="utf-8")
    r = chay_cli("--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY, "--ra", str(tmp_path / "ra"))
    assert r.returncode == 2 and "quy_tac_dau" in r.stdout


# ═════════════════════════ D3 · thiếu H1000/PLT ═════════════════════════
def test_d3_thieu_h1000_plt_canh_bao_co_ten_van_ra_itl_ccr(lo_goc, tmp_path):
    d, ban = lo_goc
    r = chay_cli("--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY, "--ra", str(tmp_path / "ra"))
    assert r.returncode == 0, r.stdout[-2000:]
    cb = [x for x in r.stdout.splitlines() if x.startswith("CẢNH BÁO") and "W-THIEU-01" in x]
    assert len(cb) == 2, r.stdout                                # đúng hai họ: h1000 · plt (mẫu số 2)
    assert any("h1000" in x for x in cb) and any("plt" in x for x in cb)
    assert "R-MUON-01" not in r.stdout


def test_d3_ban_truoc_thang_canh_bao_va_muon_van_nguyen(lo_goc, tmp_path, cac_ho):
    """Có bản tháng trước ở `--kho-truoc` ⇒ MƯỢN (R0), ⛔ W-THIEU-01 cho họ ấy; họ còn lại vẫn thiếu ⇒ W-THIEU-01."""
    d, ban = lo_goc
    kt = tmp_path / "truoc"
    kt.mkdir()
    thang8 = sinh.sinh_cac_ho("2026-08", hat=3, so_bank=10)
    ghi(kt / "h1000_t8.csv", thang8["h1000"])
    r = chay_cli("--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY, "--ra", str(tmp_path / "ra"),
                 "--kho-truoc", str(kt))
    assert r.returncode == 0, r.stdout[-2000:]
    assert any(x.startswith("MƯỢN h1000") for x in r.stdout.splitlines())
    cb = [x for x in r.stdout.splitlines() if "W-THIEU-01" in x]
    assert len(cb) == 1 and "plt" in cb[0], cb


def test_d3_ri9_04_hai_ho_khong_vao_o_itl_nao_noi_trong_canh_bao(lo_goc, tmp_path):
    d, ban = lo_goc
    r = chay_cli("--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY, "--ra", str(tmp_path / "ra"))
    w = [x for x in r.stdout.splitlines() if "W-THIEU-01" in x]
    assert w and all("RI9-04" in x for x in w), w


def test_d3_r0_giu_nguyen_khi_khong_bat_co():
    """`lap_lo` ⛔ cờ ⇒ thiếu H1000/PLT vẫn ĐỎ `R-MUON-01` (bài R0 `test_ri_thang` không đổi)."""
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        sinh.ghi_lo(d, KY, hat=7, bo_ho=("h1000", "plt"))
        ds, _ = rt.doc_thu_muc(d)
        r0 = rt.lap_lo(ds, [], KY, False)
        assert sum("R-MUON-01" in x for x in r0.loi) == 2 and not any("W-THIEU-01" in x for x in r0.canh_bao)
        r1 = rt.lap_lo(ds, [], KY, False, cho_thieu=("h1000", "plt"))
        assert not any("R-MUON-01" in x for x in r1.loi) and sum("W-THIEU-01" in x for x in r1.canh_bao) == 2
        assert r1.dong["h1000"] == [] and r1.dong["plt"] == []


def test_d3_bank_va_fps_van_do_khi_thieu_du_co_cho_thieu():
    """Cờ CHỈ cho h1000 · plt: thiếu FPS (p100) vẫn ĐỎ, và tên họ ngoài danh sách bị từ chối."""
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        sinh.ghi_lo(d, KY, hat=7, bo_ho=("p100",))
        ds, _ = rt.doc_thu_muc(d)
        r = rt.lap_lo(ds, [], KY, False, cho_thieu=("h1000", "plt"))
        assert any("R-MUON-01" in x and "p100" in x for x in r.loi)
        with pytest.raises(rt.LoiRi):
            rt.lap_lo(ds, [], KY, False, cho_thieu=("bank",))


# ═════════════════════════ khác ═════════════════════════
def test_thu_muc_rong_do_ten_ly_do(tmp_path):
    """Đ3: mẫu số 0 tệp là KẾT QUẢ (ĐỎ), ⛔ 'không thấy lệch'."""
    d = tmp_path / "rong"
    d.mkdir()
    r = chay_cli("--thu-muc", str(d), "--ky", KY, "--ra", str(tmp_path / "ra"))
    assert r.returncode == 2 and "⛔ có tệp nào" in r.stdout


def test_that_khong_mo_hinh_do(lo_goc, tmp_path):
    d, ban = lo_goc
    r = chay_cli("--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY, "--ra", str(tmp_path / "ra"), "--that")
    assert r.returncode == 2 and "--mo-hinh" in r.stdout


def test_che_do_loan_do_ten(tmp_path):
    """Phải chọn ĐÚNG MỘT chế độ: thư mục XOR kho."""
    r = chay_cli("--ky", KY, "--ra", str(tmp_path / "ra"))
    assert r.returncode == 2
    r2 = chay_cli("--thu-muc", str(tmp_path), "--lo-id", "1", "--buoc", "chay", "--ky", KY, "--ra", str(tmp_path / "ra"))
    assert r2.returncode == 2


def test_khoa_openrouter_khong_lot_ra_dau_ra(lo_goc, tmp_path):
    """⛔ khoá trong argv/log: giá trị `OPENROUTER_API_KEY` ⛔ xuất hiện ở stdout/stderr/BAO_CAO (chế độ GIẢ)."""
    d, ban = lo_goc
    ra = tmp_path / "ra"
    khoa = "sk-or-DUMMY-" + "k" * 24
    r = chay_cli("--thu-muc", str(d), "--anh-xa", str(ban), "--ky", KY, "--ra", str(ra),
                 moi_truong={"OPENROUTER_API_KEY": khoa})
    assert r.returncode == 0, r.stdout[-1500:]
    toan = r.stdout + r.stderr + "".join(p.read_text(encoding="utf-8", errors="replace") for p in ra.glob("*.md"))
    assert khoa not in toan and "sk-or-" not in toan
    # cờ mang khoá ⛔ tồn tại
    assert "--khoa" not in subprocess.run([sys.executable, str(GOC / "tools" / "chay_lo_goc.py"), "--help"],
                                          capture_output=True, text=True).stdout
