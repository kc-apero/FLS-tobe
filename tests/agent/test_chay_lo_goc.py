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

@pytest.fixture(autouse=True)
def _duong_cu(monkeypatch):
    """WO-449: mặc định của `chay_lo_goc` là đường 4A; các bài WO-427 canh ĐƯỜNG CŨ `chay_ri_thang` (sau cờ cũ) — bài đường 4A: `test_chay_lo_goc_4a`."""
    monkeypatch.setattr(clg, "DUONG_MAC_DINH", "cu")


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


# ═════════════════════════ CHẾ ĐỘ KHO (`--lo-id N --buoc …`) — `lo_repo` GIẢ đúng chữ ký đã duyệt ═════════════════════════
class KhongCoLoGia(LookupError):
    """Như `lo_repo.KhongCoLo` (LookupError)."""


class TepTrung(Exception):
    """Như `lo_repo.TepTrung` — chỉ cần ĐÚNG TÊN lớp (CLI bắt theo tên, ⛔ import repo)."""


class LoRepoGia:
    """Chữ ký do orchestrator DUYỆT 01/12 (làn C làm đúng): `fn(conn, …, *, actor)`; `doc_lo` trả `{"lo_id","ky","tep","su_kien",
    "ban_de_xuat"}`. Bộ nhớ, ghi lại mọi lệnh gọi theo thứ tự."""

    def __init__(self, ky=KY.replace("-", ""), tep_goc=(), ban_duyet=None, tra_pgpass=None):
        self.ky, self.goc, self.ban = ky, list(tep_goc), dict(ban_duyet or {})
        self.su_kien: list[tuple] = []
        self.tep_ra: list[tuple] = []
        self.ban_luu: list[dict] = []
        self.pgpass_khi_doc = None
        self.tra_pgpass = tra_pgpass

    def doc_lo(self, conn, lo_id):
        if self.tra_pgpass:
            self.pgpass_khi_doc = os.path.exists(self.tra_pgpass)
        if lo_id != 1:
            raise KhongCoLoGia(f"⛔ không có lô lo_id={lo_id}")
        return {"lo_id": 1, "ky": self.ky, "ban_de_xuat": [], "su_kien": [],
                "tep": [{"tep_id": i, "vai": "goc", "ten": t, "sha256": "x"} for i, (t, _) in enumerate(self.goc, 10)]}

    def tep_goc_cua_lo(self, conn, lo_id):
        return [{"tep_id": i, "ten": t, "sha256": "x", "kich_thuoc": len(nd), "noi_dung": nd} for i, (t, nd) in enumerate(self.goc, 10)]

    def ban_da_duyet(self, conn):
        return dict(self.ban)

    def kiem_ban(self, ban):
        from fls.repo.lo_repo import kiem_ban           # CHÍNH hàm của làn C (⛔ chép luật)
        return kiem_ban(ban)

    ho_goi_y: dict = {}                                 # {tep_id: họ | None} — chữ ký WO-431: `ho_goi_y_cua_lo(conn, lo_id)`

    def ho_goi_y_cua_lo(self, conn, lo_id):
        return dict(self.ho_goi_y)

    luu_hong: tuple = ()                                # tên khuôn (van_tay) mà `luu_ban_anh_xa` ném `ValueError` như `LoLa`

    def luu_ban_anh_xa(self, conn, ban, *, actor):
        if ban["van_tay_khuon"] in self.luu_hong:
            raise ValueError("LoLa giả: bản ánh xạ ⛔ hợp lệ")
        self.ban_luu.append(ban)
        return len(self.ban_luu)

    def them_su_kien(self, conn, lo_id, loai, chi_tiet, *, actor):
        assert loai in clg.k.SU_KIEN_LO and actor.startswith("job-lo:") and "@" not in actor
        if loai == "LOI":                                   # chữ ký THẬT: `luat` là CHUỖI không rỗng, `buoc` không rỗng
            assert isinstance(chi_tiet.get("luat"), str) and chi_tiet["luat"].strip() and chi_tiet.get("buoc")
        self.su_kien.append((loai, chi_tiet))
        return len(self.su_kien)

    def them_tep(self, conn, lo_id, vai, ten, noi_dung, *, actor):
        assert vai in clg.k.VAI_TEP and isinstance(noi_dung, bytes)
        if any(v == vai and nd == noi_dung for v, _, nd in self.tep_ra):
            raise TepTrung(len(self.tep_ra), vai)
        self.tep_ra.append((vai, ten, noi_dung))
        return len(self.tep_ra)


class KetNoiGia:
    dem = 0

    def close(self):
        pass


@pytest.fixture()
def kho_cli(monkeypatch, tmp_path):
    monkeypatch.setenv("PG_DSN", "postgresql://fls_doc@127.0.0.1:1/x")
    monkeypatch.setenv("PG_DSN_GHI", "postgresql://fls_ghi@127.0.0.1:1/x")
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(clg, "KET_NOI", lambda dsn: KetNoiGia())
    monkeypatch.setattr(clg, "HAM", clg.HamLan(nhan=g.nhan, chuan_hoa=g.lam_chuan_hoa(), de_xuat=g.de_xuat))

    def dat(repo):
        monkeypatch.setattr(clg, "LO_REPO", repo)
        return repo
    return dat


@pytest.fixture()
def tep_lo(cac_ho):
    return [("ngan_hang_goc.csv", g.goc_tu_ri_bank(cac_ho["bank"])),
            ("fps.csv", "".join(",".join(f'"{c}"' if "," in c else c for c in r) + "\n" for r in cac_ho["p100"]).encode("utf-8"))]


def test_kho_de_xuat_luu_ban_trang_thai_de_xuat_va_su_kien(kho_cli, tep_lo, capsys):
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))
    ma = clg.main(["--lo-id", "1", "--buoc", "de_xuat"])
    assert ma == 0, capsys.readouterr().out
    assert len(repo.ban_luu) == 1 and repo.ban_luu[0]["trang_thai"] == "DE_XUAT"          # chỉ tệp gốc lạ; FPS là RI_KHOP
    assert [s[0] for s in repo.su_kien] == ["DE_XUAT_XONG"]
    assert repo.su_kien[0][1]["so_khuon_moi"] == 1 and repo.su_kien[0][1]["so_tep"] == 2
    # `lo_repo.doc_lo` tìm `ban_de_xuat` THEO vân tay nêu ở sự kiện ⇒ phải có `van_tay_s` = vân tay của bản vừa lưu
    assert repo.su_kien[0][1]["van_tay_s"] == [repo.ban_luu[0]["van_tay_khuon"]] and len(repo.su_kien[0][1]["van_tay_s"]) == 1
    assert repo.tep_ra == []                                                              # bước đề xuất ⛔ ghi tệp RI/ra


def test_kho_chay_dat_ghi_ri_ra_va_su_kien_chay_xong(kho_cli, tep_lo, capsys):
    from tests.agent import ham_lan_gia as gg
    vt = gg.van_tay_goc(tep_lo[0][1])
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo, ban_duyet={vt: gg.ban_cho(vt)}))
    ma = clg.main(["--lo-id", "1", "--buoc", "chay"])
    out = capsys.readouterr().out
    assert ma == 0, out[-2500:]
    assert [s[0] for s in repo.su_kien] == ["CHAY", "XONG"]
    vai = [(v, t) for v, t, _ in repo.tep_ra]
    assert sorted(t for v, t in vai if v == "ri") == ["fps.csv", "ngan_hang_goc.ri.csv"]
    ra = sorted(t for v, t in vai if v == "ra")
    assert ra == [f"BAO_CAO_{KY}.md", f"CCR_{KY}.csv", f"ITL_ADJUST_{KY}.csv", f"ITL_ADJUST_{KY}_NGUON.csv"], ra
    itl = next(nd for v, t, nd in repo.tep_ra if t == f"ITL_ADJUST_{KY}.csv")
    assert itl.decode("utf-8").count("\n") == 41                                          # tiêu đề + 40 giao dịch (Đ3: mẫu số)
    assert "KẾT: ĐẠT" in out


def test_kho_chay_con_khuon_moi_cho_duyet_exit_3_va_loi(kho_cli, tep_lo, capsys):
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))
    ma = clg.main(["--lo-id", "1", "--buoc", "chay"])
    assert ma == 3 and "KẾT: CHỜ DUYỆT" in capsys.readouterr().out
    assert [s[0] for s in repo.su_kien] == ["CHAY", "LOI"] and repo.su_kien[1][1]["luat"] == "R-ANHXA-02"
    assert repo.tep_ra == []


def test_kho_chay_doi_chieu_do_exit_2_su_kien_loi_neu_luat(kho_cli, tep_lo, monkeypatch, capsys):
    from tests.agent import ham_lan_gia as gg
    vt = gg.van_tay_goc(tep_lo[0][1])
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo, ban_duyet={vt: gg.ban_cho(vt)}))
    monkeypatch.setattr(clg, "HAM", clg.HamLan(nhan=gg.nhan, chuan_hoa=gg.lam_chuan_hoa("DO", ("R-ANHXA-06",)), de_xuat=gg.de_xuat))
    ma = clg.main(["--lo-id", "1", "--buoc", "chay"])
    assert ma == 2
    assert [s[0] for s in repo.su_kien] == ["LOI"] and "R-ANHXA-06" in json.dumps(repo.su_kien[0][1], ensure_ascii=False)
    assert repo.tep_ra == []


def test_kho_chay_lai_cung_noi_dung_tep_trung_la_bo_qua_khong_phai_loi(kho_cli, tep_lo, capsys):
    """Chỉ-thêm: chạy lại lô cho ra CÙNG ITL ⇒ `lo_repo.TepTrung` ⇒ BỎ QUA có dòng báo, exit 0, vẫn `XONG`."""
    from tests.agent import ham_lan_gia as gg
    vt = gg.van_tay_goc(tep_lo[0][1])
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo, ban_duyet={vt: gg.ban_cho(vt)}))
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 0
    n = len(repo.tep_ra)
    ra_dau = [(v, t) for v, t, _ in repo.tep_ra if v == "ra"]
    capsys.readouterr()
    ma = clg.main(["--lo-id", "1", "--buoc", "chay"])
    out = capsys.readouterr().out
    assert ma == 0, out[-1500:]
    # BAO_CAO có giờ chạy ⇒ nội dung khác ⇒ được thêm; các tệp còn lại giống hệt ⇒ BỎ QUA. Mẫu số: ≥ 1 tệp bị bỏ qua.
    assert out.count("BỎ QUA") >= 1 and len(repo.tep_ra) < 2 * n
    assert [s[0] for s in repo.su_kien][-2:] == ["CHAY", "XONG"]


def test_kho_lo_khong_co_tep_goc_do_va_ghi_loi(kho_cli, capsys):
    repo = kho_cli(LoRepoGia(tep_goc=[]))
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 2
    assert [s[0] for s in repo.su_kien] == ["LOI"]


def test_kho_ky_cua_lo_la_YYYYMM_doi_sang_YYYY_MM_va_ky_la_do(kho_cli, tep_lo, capsys):
    """`fls_lo.ky` = `202609` (chữ ký THẬT của `lo_repo`); CLI đổi MỘT chỗ sang `2026-09`; dạng lạ ⇒ ĐỎ có tên."""
    assert clg.ky_tu_lo("202609") == "2026-09" and clg.ky_tu_lo("202612") == "2026-12"
    for xau in ("2026-09", "20269", "202613", "", None):
        with pytest.raises(clg.LoiLo):
            clg.ky_tu_lo(xau)
    kho_cli(LoRepoGia(ky="2026-09", tep_goc=tep_lo))
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 2 and "YYYYMM" in capsys.readouterr().out


def test_kho_lo_khong_ton_tai_do_ten_ly_do(kho_cli, capsys):
    kho_cli(LoRepoGia())
    assert clg.main(["--lo-id", "99", "--buoc", "chay"]) == 2 and "⛔ tồn tại" in capsys.readouterr().out


def test_kho_thieu_dsn_ghi_exit_2_truoc_khi_noi(kho_cli, monkeypatch, capsys):
    repo = kho_cli(LoRepoGia())
    monkeypatch.delenv("PG_DSN_GHI")
    nối = []
    monkeypatch.setattr(clg, "KET_NOI", lambda d: nối.append(d))
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 2 and nối == [] and "PG_DSN_GHI" in capsys.readouterr().out
    assert repo.su_kien == []


def test_kho_xoa_pgpass_truoc_khi_doc_lo_khi_bat_co(kho_cli, tmp_path, monkeypatch):
    """`lo_job.sh` bật `FLS_XOA_PGPASSFILE=1`: tệp mật khẩu BIẾN MẤT trước khi chuỗi chạy; mặc định TẮT ⇒ tệp còn."""
    tep = tmp_path / "pgpass"
    tep.write_text("127.0.0.1:5432:fls:fls_ghi:MKGIA\n")
    monkeypatch.setenv("PGPASSFILE", str(tep))
    repo = kho_cli(LoRepoGia(tep_goc=[], tra_pgpass=str(tep)))
    clg.main(["--lo-id", "1", "--buoc", "de_xuat"])
    assert repo.pgpass_khi_doc is True and tep.exists()                 # mặc định TẮT
    monkeypatch.setenv("FLS_XOA_PGPASSFILE", "1")
    repo2 = kho_cli(LoRepoGia(tep_goc=[], tra_pgpass=str(tep)))
    clg.main(["--lo-id", "1", "--buoc", "de_xuat"])
    assert repo2.pgpass_khi_doc is False and not tep.exists() and "PGPASSFILE" not in os.environ


def test_kho_thieu_ham_lan_ten_ro(monkeypatch, capsys, kho_cli):
    kho_cli(LoRepoGia(tep_goc=[("a.csv", b"x")]))
    monkeypatch.setattr(clg, "HAM", None)
    import builtins
    thuc = builtins.__import__

    def chan(ten, *a, **k):
        if ten.startswith("fls.nap_csv.") and ten.split(".")[-1] in ("chuan_hoa", "nhan_khuon", "de_xuat_anh_xa"):
            raise ImportError("gia", name=ten)
        return thuc(ten, *a, **k)
    monkeypatch.setattr(builtins, "__import__", chan)
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 2
    assert "LAN_CHUA_GOP" in capsys.readouterr().out


# ═════════════════════════ hợp đồng vân tay A·B (`kiem_hop_dong_de_xuat`) — quyết orchestrator 02/12 ═════════════════════════
VT64 = "ab" * 32


def test_hop_dong_van_tay_lech_do_neu_hai_gia_tri_khong_ghi_de():
    b = {"van_tay_khuon": "a189ddf6b79da6b3", "ly_do": {"PS Nợ": "x"}}
    loi = clg.kiem_hop_dong_de_xuat(b, VT64)
    assert len(loi) == 1 and "LOI_HOP_DONG" in loi[0] and "a189ddf6" in loi[0] and "abababab" in loi[0]
    assert b["van_tay_khuon"] == "a189ddf6b79da6b3"                       # ⛔ ghi đè


def test_hop_dong_ly_do_chuoi_do_va_khop_thi_hop_le():
    assert clg.kiem_hop_dong_de_xuat({"van_tay_khuon": VT64, "ly_do": {"PS Nợ": "x"}}, VT64) == []
    loi = clg.kiem_hop_dong_de_xuat({"van_tay_khuon": VT64, "ly_do": "một câu"}, VT64)
    assert len(loi) == 1 and "ly_do" in loi[0]
    assert clg.kiem_hop_dong_de_xuat("⛔ dict", VT64)


def test_phan_loai_de_xuat_lech_van_tay_do_va_khong_luu_ban(tep_lo):
    from tests.agent import ham_lan_gia as gg

    def de_xuat_lech(nd, ten, ky, ncc):
        b = gg.de_xuat(nd, ten, ky, ncc)
        b["van_tay_khuon"] = "a189ddf6b79da6b3"
        return b
    ham = clg.HamLan(nhan=lambda nd, t, bd: {**gg.nhan(nd, t, bd), "van_tay_khuon": VT64 if t == "ngan_hang_goc.csv" else gg.nhan(nd, t, bd)["van_tay_khuon"]},
                     chuan_hoa=gg.lam_chuan_hoa(), de_xuat=de_xuat_lech)
    kq = clg.phan_loai(tep_lo, KY, {}, ham)
    assert kq.de_xuat == [] and len(kq.do) == 1 and "LOI_HOP_DONG" in kq.do[0] and "ngan_hang_goc.csv" in kq.do[0]


# ═════════════════════════ R1-03 · ngoại lệ bất ngờ ⇒ sự kiện LOI TRƯỚC khi thoát ≠ 0 (lô ⛔ kẹt) ═════════════════════════
GIA_TRI_NHAY_CAM = "TK-0011223344 so-tien-123.456.789"


def _ham_no(cho_no: str):
    from tests.agent import ham_lan_gia as gg

    def nhan_no(nd, ten, ban):
        raise RuntimeError(GIA_TRI_NHAY_CAM)
    def chuan_hoa_no(nd, ban, ky=None):
        raise OSError(GIA_TRI_NHAY_CAM)
    return clg.HamLan(nhan=nhan_no if cho_no == "nhan" else gg.nhan, chuan_hoa=chuan_hoa_no if cho_no == "chuan_hoa" else gg.lam_chuan_hoa(),
                      de_xuat=gg.de_xuat)


@pytest.mark.parametrize("buoc,cho_no", [("de_xuat", "nhan"), ("chay", "nhan"), ("chay", "chuan_hoa")])
def test_R1_03_ngoai_le_bat_ngo_ghi_LOI_ten_lop_loi_khong_ro_gia_tri_exit_1(kho_cli, tep_lo, monkeypatch, capsys, buoc, cho_no):
    from tests.agent import ham_lan_gia as gg
    vt = gg.van_tay_goc(tep_lo[0][1])
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo, ban_duyet={vt: gg.ban_cho(vt)}))
    monkeypatch.setattr(clg, "HAM", _ham_no(cho_no))
    ma = clg.main(["--lo-id", "1", "--buoc", buoc])
    out = capsys.readouterr()
    assert ma == 1, out.out[-800:]
    assert repo.su_kien and repo.su_kien[-1][0] == "LOI", repo.su_kien              # mẫu số: ≥ 1 sự kiện (Đ3)
    ct = repo.su_kien[-1][1]
    assert ct["buoc"] == buoc and ct["luat"].startswith("JOB_NGOAI_LE: ") and type(RuntimeError()).__name__ in ct["luat"] + "RuntimeError"
    ten_lop = "RuntimeError" if cho_no == "nhan" else "OSError"
    assert ten_lop in ct["luat"]
    toan = out.out + out.err + json.dumps(repo.su_kien, ensure_ascii=False)
    assert GIA_TRI_NHAY_CAM not in toan and "0011223344" not in toan and "123.456.789" not in toan   # ⛔ giá trị trong lời lỗi/log/sự kiện
    assert "JOB_NGOAI_LE" in out.out and "Traceback" not in out.out + out.err


def test_R1_03_CamGoiThat_o_che_do_kho_cung_thanh_LOI(kho_cli, tep_lo, monkeypatch, capsys):
    """Ca THẬT R1 đo: `CamGoiThat` ở chế độ kho từng thoát traceback, ⛔ `LOI` ⇒ lô kẹt `CHO_DE_XUAT`."""
    from fls.agent import mo_hinh as mh
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))

    def ncc_cam(nk):
        raise mh.CamGoiThat("⛔ gọi API thật: `FLS_CHO_GOI_API` ≠ 1")
    monkeypatch.setattr(clg, "DUNG_NCC", ncc_cam)
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat", "--that", "--mo-hinh", "sonnet"]) == 1
    assert repo.su_kien[-1][0] == "LOI" and "CamGoiThat" in repo.su_kien[-1][1]["luat"]


def test_R1_03_ghi_LOI_that_bai_van_thoat_1_khong_che_loi_goc(kho_cli, tep_lo, monkeypatch, capsys):
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))
    monkeypatch.setattr(clg, "HAM", _ham_no("nhan"))
    goc = repo.them_su_kien

    def hong(conn, lo_id, loai, ct, *, actor):
        if loai == "LOI":
            raise ConnectionError("kho đứt")
        return goc(conn, lo_id, loai, ct, actor=actor)
    monkeypatch.setattr(repo, "them_su_kien", hong)
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 1
    out = capsys.readouterr().out
    assert "JOB_NGOAI_LE" in out and "RuntimeError" in out and "GHI_LOI_THAT_BAI" in out        # nêu CẢ hai, ⛔ nuốt


def test_R1_03_loi_co_ten_da_xu_ly_khong_bi_ghi_LOI_hai_lan(kho_cli, tep_lo, capsys):
    """Nhánh có sẵn (khuôn mới ⇒ chờ duyệt, exit 3) ⛔ bị bọc thành `JOB_NGOAI_LE`: đúng MỘT sự kiện LOI, luật `R-ANHXA-02`."""
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 3
    assert [s[0] for s in repo.su_kien].count("LOI") == 1 and repo.su_kien[-1][1]["luat"] == "R-ANHXA-02"


# ═════════════════════════ R2-N1 · lần đọc kho ĐẦU TIÊN cũng ghi LOI · R2-N2 · LoiLo giữ mã luật ═════════════════════════
@pytest.mark.parametrize("cho", ["tep_goc_cua_lo", "ban_da_duyet", "mkdtemp"])
def test_R2_N1_loi_o_ba_cho_doc_dau_tien_van_ghi_LOI_va_exit_1(kho_cli, tep_lo, monkeypatch, capsys, cho):
    """Ba chỗ nằm NGOÀI `try` ở bản R1: `tep_goc_cua_lo` · `ban_da_duyet` · `mkdtemp` (vd vai `fls_doc` thiếu quyền một bảng mới).
    Nổ ở MỖI chỗ ⇒ lô về `LOI` (⛔ kẹt `CHO_CHAY`), nội dung lỗi ⛔ lọt ra ngoài."""
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))

    def no(*a, **k):
        raise RuntimeError(GIA_TRI_NHAY_CAM)
    if cho == "mkdtemp":
        monkeypatch.setattr(clg.tempfile, "mkdtemp", no)
    else:
        monkeypatch.setattr(repo, cho, no)
    ma = clg.main(["--lo-id", "1", "--buoc", "chay"])
    out = capsys.readouterr()
    assert ma == 1, out.out[-800:]
    assert repo.su_kien and repo.su_kien[-1][0] == "LOI", repo.su_kien               # mẫu số ≥ 1 sự kiện (Đ3)
    assert repo.su_kien[-1][1]["luat"].startswith("JOB_NGOAI_LE: RuntimeError @ ")
    assert GIA_TRI_NHAY_CAM not in out.out + out.err + json.dumps(repo.su_kien, ensure_ascii=False)


def test_R2_N1_lo_khong_ton_tai_van_la_LoiLo_khong_ghi_LOI(kho_cli, capsys):
    """`doc_lo` vẫn ở NGOÀI: lô chưa có thì ⛔ có chỗ ghi sự kiện (khoá ngoại) — giữ đường `LoiLo` + exit 2 cũ."""
    repo = kho_cli(LoRepoGia())
    assert clg.main(["--lo-id", "99", "--buoc", "chay"]) == 2 and repo.su_kien == []


def test_R2_N2_LoiLo_co_ten_giu_ma_luat_va_cau_chi_duong_exit_2(kho_cli, tep_lo, monkeypatch, capsys):
    """`LoiLo` là lỗi CÓ TÊN, an toàn để hiện: `luat` = chính lời của nó (≤ 300 ký tự), in nguyên câu, exit 2 (⛔ gộp `JOB_NGOAI_LE`)."""
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))
    cau = "LAN_CHUA_GOP: thiếu `fls.nap_csv.de_xuat_anh_xa.dung_ncc_that` (làn B) " + "x" * 400

    def ncc_thieu(nk):
        raise clg.LoiLo(cau)
    monkeypatch.setattr(clg, "DUNG_NCC", ncc_thieu)
    ma = clg.main(["--lo-id", "1", "--buoc", "de_xuat", "--that", "--mo-hinh", "sonnet"])
    out = capsys.readouterr().out
    assert ma == 2 and "LAN_CHUA_GOP: thiếu" in out and "JOB_NGOAI_LE" not in out
    luat = repo.su_kien[-1][1]["luat"]
    assert repo.su_kien[-1][0] == "LOI" and luat.startswith("LAN_CHUA_GOP: thiếu") and len(luat) == 300


def test_R2_N2_ky_lo_la_ghi_LOI_co_ten_vi_lo_da_co(kho_cli, tep_lo, capsys):
    """Kỳ lạ ⇒ `LoiLo` nhưng lô ĐÃ tồn tại ⇒ có chỗ ghi `LOI` có tên (trước: chỉ in)."""
    repo = kho_cli(LoRepoGia(ky="2026-09", tep_goc=tep_lo))
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 2
    assert repo.su_kien[-1][0] == "LOI" and "YYYYMM" in repo.su_kien[-1][1]["luat"]


def test_R2_N2_ngoai_le_la_van_JOB_NGOAI_LE_lop_loi(kho_cli, tep_lo, monkeypatch, capsys):
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))
    monkeypatch.setattr(clg, "HAM", _ham_no("nhan"))
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 1
    assert repo.su_kien[-1][1]["luat"].startswith("JOB_NGOAI_LE: RuntimeError @ ")


# ═════════════════════════ ĐO THẬT #2 (lô 43582) · bước `de_xuat` xử lý THEO TỪNG TỆP ═════════════════════════
def _lo_ba_tep(cac_ho):
    """3 tệp gốc bank, MỖI tệp một tiêu đề riêng (cột phụ) ⇒ ba vân tay; tên sắp xếp a_ · b_ · c_ (b = tệp GIỮA)."""
    goc = g.goc_tu_ri_bank(cac_ho["bank"]).decode("utf-8").splitlines()
    tep = []
    for ten, them in (("a_bank.csv", "PhuA"), ("b_hr.csv", "PhuB"), ("c_cash.csv", "PhuC")):
        dong = list(goc)
        dong[2] = dong[2] + "," + g.TIEN_TO + them
        dong[3:] = [d + "," for d in dong[3:]]
        tep.append((ten, ("\n".join(dong) + "\n").encode("utf-8")))
    return tep


def _ham_giua_hong(ten_hong: str):
    from tests.agent import ham_lan_gia as gg

    def de_xuat(nd, ten, ky, ncc):
        b = gg.de_xuat(nd, ten, ky, ncc)
        if ten == ten_hong:
            b["quy_tac_dau"] = None                      # họ h1000/bank ⇒ `quy_tac_dau` BẮT BUỘC (bảng lương rộng) — `kiem_ban` từ chối
        return b
    return clg.HamLan(nhan=gg.nhan, chuan_hoa=gg.lam_chuan_hoa(), de_xuat=de_xuat)


def test_de_xuat_tep_giua_hong_2_ban_luu_1_do_co_ten_su_kien_DE_XUAT_XONG(kho_cli, cac_ho, monkeypatch, capsys):
    repo = kho_cli(LoRepoGia(tep_goc=_lo_ba_tep(cac_ho)))
    monkeypatch.setattr(clg, "HAM", _ham_giua_hong("b_hr.csv"))
    ma = clg.main(["--lo-id", "1", "--buoc", "de_xuat"])
    out = capsys.readouterr().out
    assert ma == 0, out[-1500:]
    assert len(repo.ban_luu) == 2                                             # a · c lưu được; c ĐI TIẾP sau b hỏng (mẫu số 3 tệp)
    assert [s[0] for s in repo.su_kien] == ["DE_XUAT_XONG"], repo.su_kien
    ct = repo.su_kien[-1][1]
    assert ct["so_tep"] == 3 and ct["so_khuon_moi"] == 2 and len(ct["van_tay_s"]) == 2 and ct["so_tep_do"] == 1
    assert len(ct["tep_do"]) == 1 and ct["tep_do"][0].startswith("`b_hr.csv`: đề xuất ⛔ hợp lệ — ") and len(ct["tep_do"][0]) <= 300
    assert "quy_tac_dau" in ct["tep_do"][0]
    assert any(x.startswith("ĐỎ: `b_hr.csv`: đề xuất ⛔ hợp lệ") for x in out.splitlines())
    assert "b_hr" not in json.dumps(ct["tep_khuon_moi"])                      # chỉ tệp LƯU ĐƯỢC


def test_de_xuat_moi_tep_deu_hong_thi_LOI_exit_2_khong_DE_XUAT_XONG(kho_cli, cac_ho, monkeypatch, capsys):
    from tests.agent import ham_lan_gia as gg
    repo = kho_cli(LoRepoGia(tep_goc=_lo_ba_tep(cac_ho)))

    def de_xuat(nd, ten, ky, ncc):
        b = gg.de_xuat(nd, ten, ky, ncc)
        b["quy_tac_dau"] = None
        return b
    monkeypatch.setattr(clg, "HAM", clg.HamLan(nhan=gg.nhan, chuan_hoa=gg.lam_chuan_hoa(), de_xuat=de_xuat))
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 2
    assert [s[0] for s in repo.su_kien] == ["LOI"] and repo.ban_luu == []
    assert repo.su_kien[-1][1]["luat"].count("đề xuất ⛔ hợp lệ") == 3


def test_de_xuat_LoLa_luc_luu_cung_theo_tung_tep_con_loi_la_van_no(kho_cli, cac_ho, monkeypatch, capsys):
    """`kiem_ban` lọt mà `luu_ban_anh_xa` vẫn ném `ValueError` (LoLa) ⇒ BẮT THEO TỪNG TỆP; lỗi KHÁC (kho đứt) ⇒ vẫn `JOB_NGOAI_LE`."""
    from tests.agent import ham_lan_gia as gg
    tep = _lo_ba_tep(cac_ho)
    repo = kho_cli(LoRepoGia(tep_goc=tep))
    repo.luu_hong = (gg.van_tay_goc(tep[1][1]),)
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 0
    assert len(repo.ban_luu) == 2 and repo.su_kien[-1][0] == "DE_XUAT_XONG" and repo.su_kien[-1][1]["so_tep_do"] == 1
    assert "b_hr.csv" in repo.su_kien[-1][1]["tep_do"][0]
    repo2 = kho_cli(LoRepoGia(tep_goc=tep))

    def kho_dut(conn, ban, *, actor):
        raise ConnectionError("kho đứt")
    monkeypatch.setattr(repo2, "luu_ban_anh_xa", kho_dut)
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 1
    assert repo2.su_kien[-1][0] == "LOI" and repo2.su_kien[-1][1]["luat"].startswith("JOB_NGOAI_LE: ConnectionError")


def test_de_xuat_mot_tep_nhan_DO_khac_van_di_tiep_va_DE_XUAT_XONG(kho_cli, cac_ho, monkeypatch, capsys):
    """Tệp rác (nhận khuôn `DO`) chỉ là MỘT tệp ĐỎ có tên; hai tệp còn lại vẫn được đề xuất (⛔ chết cả lượt)."""
    from tests.agent import ham_lan_gia as gg
    tep = _lo_ba_tep(cac_ho) + [("d_rac.csv", b"a,b\n1,2\n")]
    repo = kho_cli(LoRepoGia(tep_goc=tep))
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 0
    ct = repo.su_kien[-1][1]
    assert repo.su_kien[-1][0] == "DE_XUAT_XONG" and len(repo.ban_luu) == 3 and ct["so_tep_do"] == 1
    assert "d_rac.csv" in ct["tep_do"][0]


def test_de_xuat_loi_kiem_ban_dai_bi_cat_300_ky_tu(kho_cli, cac_ho, monkeypatch, capsys):
    """Nhiều lỗi `kiem_ban` (40 cột sai phép) ⇒ dòng tệp ĐỎ ≤ 300 ký tự ở CẢ đầu ra lẫn sự kiện (⛔ phình `chi_tiet`)."""
    from tests.agent import ham_lan_gia as gg
    repo = kho_cli(LoRepoGia(tep_goc=_lo_ba_tep(cac_ho)[:2]))

    def de_xuat(nd, ten, ky, ncc):
        b = gg.de_xuat(nd, ten, ky, ncc)
        if ten == "b_hr.csv":
            b["cot"] = [{"ri": f"Cột {i}", "phep": "PHEP_LA", "goc": f"x{i}", "thu_tu": None, "gia_tri": None, "bang_tra": None} for i in range(40)]
        return b
    monkeypatch.setattr(clg, "HAM", clg.HamLan(nhan=gg.nhan, chuan_hoa=gg.lam_chuan_hoa(), de_xuat=de_xuat))
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 0
    dong = repo.su_kien[-1][1]["tep_do"][0]
    assert len(dong) == 300 and dong.startswith("`b_hr.csv`: đề xuất ⛔ hợp lệ")           # đúng cắt (dài hơn 300 trước khi cắt)
    assert max(len(x) for x in capsys.readouterr().out.splitlines() if x.startswith("ĐỎ: `b_hr")) <= len("ĐỎ: ") + 300


# ═════════════════════════ WO-431 · gợi ý HỌ của chủ (`ho_goi_y_cua_lo`) + `R-HO-01` ═════════════════════════
class GhiDeXuat:
    """Bọc `ham_lan_gia.de_xuat` ghi lại MỌI lần gọi (tên tệp · kwargs) — để canh `ho=` chỉ truyền khi CÓ gợi ý."""

    def __init__(self):
        from tests.agent import ham_lan_gia as gg
        self.goi: list[tuple[str, dict]] = []
        self._gg = gg

    def __call__(self, nd, ten, ky, ncc, **kw):
        self.goi.append((ten, dict(kw)))
        return self._gg.de_xuat(nd, ten, ky, ncc, **kw)


def _ham_ghi(ghi):
    from tests.agent import ham_lan_gia as gg
    return clg.HamLan(nhan=gg.nhan, chuan_hoa=gg.lam_chuan_hoa(), de_xuat=ghi)


def test_ho_goi_y_truyen_ho_cho_de_xuat_chi_khi_co_goi_y(kho_cli, tep_lo, cac_ho, monkeypatch, capsys):
    """Tệp có gợi ý ⇒ `de_xuat(…, ho=<gợi ý>)` và bản lưu mang họ ấy; tệp KHÔNG gợi ý ⇒ ⛔ truyền `ho` (hành vi cũ — `de_xuat` của
    làn B chưa có tham số cũng chạy)."""
    tep = _lo_ba_tep(cac_ho)
    repo = kho_cli(LoRepoGia(tep_goc=tep))
    repo.ho_goi_y = {10: "p100", 11: None}                         # tep_id 10 = a_bank · 11 = b_hr · 12 = c_cash (⛔ có trong dict)
    ghi = GhiDeXuat()
    monkeypatch.setattr(clg, "HAM", _ham_ghi(ghi))
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 0, capsys.readouterr().out[-800:]
    assert dict(ghi.goi) == {"a_bank.csv": {"ho": "p100"}, "b_hr.csv": {}, "c_cash.csv": {}}      # mẫu số: 3 lần gọi
    ho_luu = sorted(b["ho"] for b in repo.ban_luu)
    assert ho_luu == ["bank", "bank", "fps"], ho_luu                  # a_bank ⇒ họ FPS (K1 `fps`) vì chủ chọn p100


def test_R_HO_01_tep_RI_khop_ho_khac_goi_y_do_co_ten_va_tep_khac_di_tiep(kho_cli, tep_lo, cac_ho, monkeypatch, capsys):
    """Chủ chọn BANK cho tệp mà tiêu đề khớp RI p100 ⇒ `R-HO-01` (⛔ đi tiếp như RI); các tệp khác VẪN được đề xuất."""
    tep = _lo_ba_tep(cac_ho) + [tep_lo[1]]                         # + fps.csv (RI p100)
    repo = kho_cli(LoRepoGia(tep_goc=tep))
    stt_fps = 10 + len(tep) - 1
    repo.ho_goi_y = {stt_fps: "bank"}
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 0
    ct = repo.su_kien[-1][1]
    assert repo.su_kien[-1][0] == "DE_XUAT_XONG" and len(repo.ban_luu) == 3 and ct["so_tep_do"] == 1
    assert ct["tep_do"][0] == "`fps.csv`: R-HO-01: chủ chọn bank · tiêu đề khớp RI p100"
    assert any(x == "ĐỎ: `fps.csv`: R-HO-01: chủ chọn bank · tiêu đề khớp RI p100" for x in capsys.readouterr().out.splitlines())


def test_R_HO_01_o_buoc_chay_la_LOI_exit_2_khong_chay_engine(kho_cli, tep_lo, cac_ho, capsys):
    from tests.agent import ham_lan_gia as gg
    vt = gg.van_tay_goc(tep_lo[0][1])
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo, ban_duyet={vt: gg.ban_cho(vt)}))
    repo.ho_goi_y = {11: "bank"}                                   # fps.csv (tep_id 11) tiêu đề RI p100
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 2
    assert [s[0] for s in repo.su_kien] == ["LOI"] and "R-HO-01: chủ chọn bank · tiêu đề khớp RI p100" in repo.su_kien[-1][1]["luat"]
    assert repo.tep_ra == []


def test_R_HO_01_goi_y_trung_ho_RI_khong_do(kho_cli, tep_lo, capsys):
    from tests.agent import ham_lan_gia as gg
    vt = gg.van_tay_goc(tep_lo[0][1])
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo, ban_duyet={vt: gg.ban_cho(vt)}))
    repo.ho_goi_y = {10: "bank", 11: "p100"}
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 0, capsys.readouterr().out[-800:]
    assert repo.su_kien[-1][0] == "XONG"


def test_R_HO_02_goi_y_ngoai_khai_ho_do_co_ten(kho_cli, tep_lo, capsys):
    """Gợi ý ⛔ thuộc `khai_ho.HO` ⇒ tệp ĐỎ `R-HO-02` (⛔ gửi cho `de_xuat`); mọi tệp ĐỎ + 0 bản lưu ⇒ `LOI` exit 2."""
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))
    repo.ho_goi_y = {10: "ngan_hang"}
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 2
    assert repo.ban_luu == [] and repo.su_kien[-1][0] == "LOI"
    assert "`ngan_hang_goc.csv`: R-HO-02: gợi ý họ `ngan_hang` ⛔ thuộc" in repo.su_kien[-1][1]["luat"]


def test_ho_goi_y_repo_thieu_ham_LAN_CHUA_GOP_ghi_LOI(kho_cli, tep_lo, monkeypatch, capsys):
    """`lo_repo` (làn C) chưa có `ho_goi_y_cua_lo` ⇒ ĐỎ có tên + `LOI` (⛔ lặng lẽ bỏ qua gợi ý của chủ — Đ5)."""
    repo = kho_cli(LoRepoGia(tep_goc=tep_lo))
    monkeypatch.delattr(LoRepoGia, "ho_goi_y_cua_lo")
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 2
    assert repo.su_kien[-1][0] == "LOI" and "LAN_CHUA_GOP" in repo.su_kien[-1][1]["luat"] and "ho_goi_y_cua_lo" in repo.su_kien[-1][1]["luat"]


def test_ho_goi_y_tep_id_la_bi_bo_qua_va_hai_tep_cung_ten_lay_goi_y_sau(kho_cli, cac_ho, monkeypatch):
    """Gợi ý theo `tep_id` KHÔNG thuộc lô ⇒ bỏ qua (⛔ gán nhầm tệp); hai tệp trùng TÊN ⇒ gợi ý của tệp sau thắng (ghi ở BG)."""
    tep = _lo_ba_tep(cac_ho)
    repo = kho_cli(LoRepoGia(tep_goc=tep))
    repo.ho_goi_y = {999: "p100", 12: "h1000"}
    ghi = GhiDeXuat()
    monkeypatch.setattr(clg, "HAM", _ham_ghi(ghi))
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 0
    assert dict(ghi.goi) == {"a_bank.csv": {}, "b_hr.csv": {}, "c_cash.csv": {"ho": "h1000"}}


def test_ho_goi_y_hai_tep_cung_ten_gom_goi_y_cua_tep_sau(kho_cli, cac_ho, monkeypatch):
    """Hai tệp trùng TÊN ⇒ gợi ý đi theo TÊN ⇒ tệp SAU (cũ → mới) thắng, áp cho cả hai (hạn chế đã biết, ghi ở BG)."""
    a, b = _lo_ba_tep(cac_ho)[:2]
    repo = kho_cli(LoRepoGia(tep_goc=[("trung.csv", a[1]), ("trung.csv", b[1])]))
    repo.ho_goi_y = {10: "bank", 11: "h1000"}
    ghi = GhiDeXuat()
    monkeypatch.setattr(clg, "HAM", _ham_ghi(ghi))
    clg.main(["--lo-id", "1", "--buoc", "de_xuat"])
    assert [kw for _, kw in ghi.goi] == [{"ho": "h1000"}, {"ho": "h1000"}]


def test_R_HO_02_ho_hoa_hoac_thap_va_khong_co_goi_y_la_do_khong_luu_ban_doan(kho_cli, tep_lo, cac_ho, monkeypatch, capsys):
    """4A1 · A1-01: `de_xuat` ⛔ chắc họ (`canh.ho_chac = False`) và chủ ⛔ chọn họ ⇒ tệp ĐỎ `R-HO-02`, ⛔ lưu bản đoán; tệp CÓ gợi ý (ép họ ⇒ chắc) vẫn lưu."""
    from tests.agent import ham_lan_gia as gg
    tep = _lo_ba_tep(cac_ho)
    repo = kho_cli(LoRepoGia(tep_goc=tep))
    repo.ho_goi_y = {10: "bank", 11: None}                                 # a_bank có gợi ý · b_hr ⛔ · c_cash ⛔ có trong dict

    def de_xuat(nd, ten, ky, ncc, **kw):
        b = gg.de_xuat(nd, ten, ky, ncc, **kw)
        b["canh"] = {"ho_chac": "ho" in kw, "ho_bat_buoc": kw.get("ho")}  # có `ho` ⇒ chắc; vắng ⇒ máy ⛔ chắc
        return b
    monkeypatch.setattr(clg, "HAM", clg.HamLan(nhan=gg.nhan, chuan_hoa=gg.lam_chuan_hoa(), de_xuat=de_xuat))
    assert clg.main(["--lo-id", "1", "--buoc", "de_xuat"]) == 0
    ct = repo.su_kien[-1][1]
    assert len(repo.ban_luu) == 1 and ct["so_tep_do"] == 2, (len(repo.ban_luu), ct)              # mẫu số 3 tệp: 1 lưu · 2 ĐỎ
    assert sorted(x.split(": ")[1] for x in ct["tep_do"]) == ["R-HO-02", "R-HO-02"]
    assert all("chọn họ ở ô Họ" in x for x in ct["tep_do"])
