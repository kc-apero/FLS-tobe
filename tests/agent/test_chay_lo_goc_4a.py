# -*- coding: utf-8 -*-
"""WO-449 · làn 4A4 · nối `tools/chay_4a.py` vào `tools/chay_lo_goc.py --buoc chay`: đường 4A là MẶC ĐỊNH, đường cũ `chay_ri_thang` sau cờ cũ."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "tools"))

import chay_4a as c4  # noqa: E402
import chay_lo_goc as clg  # noqa: E402
import chay_ri_thang as crt  # noqa: E402

from fls.agent import hop_dong_4a as hd  # noqa: E402
from tests.agent import test_chay_4a as t4  # noqa: E402

KY = "2026-09"


@pytest.fixture(autouse=True)
def moi(monkeypatch):
    monkeypatch.setattr(c4, "tham_chieu_tu_fixture", lambda: None)
    monkeypatch.delenv("FLS_DUONG_CU", raising=False)
    for b, _ in clg.ENV_4A:
        monkeypatch.delenv(b, raising=False)


def ns(**kw):
    import argparse
    return argparse.Namespace(**{"ky": KY, "that": False, "mo_hinh": None, "tran_usd": 1.5, "kho_truoc": None, **kw})


def test_mac_dinh_la_duong_4a_va_cu_sau_co():
    assert clg.DUONG_MAC_DINH == "4a"
    assert not clg.dung_cu(ns())
    assert clg.dung_cu(ns(duong_cu=True))


def test_bien_FLS_DUONG_CU_bat_duong_cu(monkeypatch):
    monkeypatch.setenv("FLS_DUONG_CU", "1")
    assert clg.dung_cu(ns())


def test_mac_dinh_goi_chay_4a_voi_dung_cau_hinh_tu_bien_moi_truong(tmp_path, monkeypatch):
    thay = {}
    monkeypatch.setattr(c4, "main", lambda argv: thay.setdefault("argv", argv) and 0)
    monkeypatch.setattr(crt, "main", lambda argv: pytest.fail("đường CŨ bị gọi khi chưa bật cờ"))
    monkeypatch.setenv("FLS_4A_MAPPING_MASTER", "/x/mm.json")
    monkeypatch.setenv("FLS_4A_LUAT", "/x/luat.json")
    monkeypatch.setenv("FLS_4A_DAP_AN_HD1", "/x/da.json")
    assert clg.goi_chay_ri_thang(ns(), tmp_path / "ri", tmp_path / "ra") == 0
    a = thay["argv"]
    assert a[:6] == ["--thu-muc", str(tmp_path / "ri"), "--ky", KY, "--ra", str(tmp_path / "ra")]
    assert a[a.index("--mapping-master") + 1] == "/x/mm.json" and a[a.index("--luat") + 1] == "/x/luat.json"
    assert a[a.index("--dap-an-hd1") + 1] == "/x/da.json" and "--tham-chieu" not in a and "--that" not in a


def test_that_truyen_mo_hinh_va_tran(tmp_path, monkeypatch):
    thay = {}
    monkeypatch.setattr(c4, "main", lambda argv: thay.setdefault("argv", argv) and 0)
    monkeypatch.setenv("FLS_4A_MAPPING_MASTER", "/x/mm.json")
    clg.goi_chay_ri_thang(ns(that=True, mo_hinh="sonnet"), tmp_path, tmp_path)
    a = thay["argv"]
    assert a[a.index("--that"):] == ["--that", "--mo-hinh", "sonnet", "--tran-usd", "1.5"]


def test_thieu_mapping_master_LoiLo_co_ten_khong_chay_gi(tmp_path, monkeypatch):
    monkeypatch.setattr(c4, "main", lambda argv: pytest.fail("⛔ chạy khi thiếu cấu hình"))
    with pytest.raises(clg.LoiLo, match="CAU_HINH_4A"):
        clg.goi_chay_ri_thang(ns(), tmp_path, tmp_path)


def test_duong_cu_goi_chay_ri_thang_nguyen_ven_khong_dung_chay_4a(tmp_path, monkeypatch):
    thay = {}
    monkeypatch.setattr(crt, "main", lambda argv: thay.setdefault("argv", argv) and 0)
    monkeypatch.setattr(c4, "main", lambda argv: pytest.fail("đường 4A bị gọi khi `--duong-cu`"))
    clg.goi_chay_ri_thang(ns(duong_cu=True), tmp_path / "ri", tmp_path / "ra")
    assert thay["argv"][:6] == ["--lo", str(tmp_path / "ri"), "--ky", KY, "--ra", str(tmp_path / "ra")] and "--cho-thieu" in thay["argv"]


def test_cli_nhan_co_duong_cu():
    assert clg.main(["--duong-cu"]) == clg.KET_THOAT["DO_DAU_VAO"]               # parse được cờ; thiếu chế độ ⇒ ĐỎ đầu vào (⛔ argparse lỗi)


def test_gop_doi_chieu_cong_cac_tep_cung_ho_va_bo_tep_khong_ho():
    kq = clg.KetQuaLo()
    kq.nhan = [{"ten": "a.csv", "ho": "bank"}, {"ten": "b.csv", "ho": "bank"}, {"ten": "c.csv", "ho": "p100"}]
    kq.doi_chieu = {"a.csv": {"so_dong_goc": 3, "so_dong_rong": 1, "sigma": {"no_mong": "10", "co_mong": "5.5"}, "dong_bo": {"so": 1, "no": "2", "co": "0"}, "va_cham": 2},
                    "b.csv": {"so_dong_goc": 4, "so_dong_rong": 0, "sigma": {"no_mong": "1", "co_mong": "0.5"}, "ngoai_ky": {"so": 2, "no": "0", "co": "7"}, "va_cham": 1},
                    "d.csv": {"so_dong_goc": 99}}                              # tệp ⛔ có họ ⇒ bỏ; `c.csv` (p100) ⛔ có doi_chieu ⇒ vắng
    g = clg.gop_doi_chieu(kq)
    assert set(g) == {"bank"} and g["bank"]["so_dong_goc"] == 7 and g["bank"]["so_dong_rong"] == 1
    assert g["bank"]["sigma"] == {"no_mong": "11", "co_mong": "6.0"}
    assert g["bank"]["dong_bo"] == {"so": 1, "no": "2", "co": "0"} and g["bank"]["ngoai_ky"] == {"so": 2, "no": "0", "co": "7"}
    assert g["bank"]["va_cham"] == 3


def test_gop_doi_chieu_rong_khi_khong_co_ket_qua():
    assert clg.gop_doi_chieu(None) == {} and clg.gop_doi_chieu(clg.KetQuaLo()) == {}


def ham_ri_khop():
    """GIẢ làn A: mọi tệp là RI (RI_KHOP); họ theo TẬP CỘT — đúng cách `chay_4a` nhận họ."""
    def nhan(nd, ten, ban):
        tieu = nd.decode("utf-8-sig").splitlines()[0].split(",")
        return {"ket": "RI_KHOP", "ho": c4.nan_ho(tieu), "luat": [], "van_tay_khuon": "x"}
    return clg.HamLan(nhan=nhan, chuan_hoa=lambda nd, ban: ("", {}), de_xuat=lambda nd, ten, ky, ncc: {})


def test_dau_cuoi_thu_muc_ri_khop_ra_ITL_ADJUST_qua_chay_4a(tmp_path, monkeypatch, capsys):
    d = tmp_path / "lo"
    d.mkdir()
    t4.ghi_csv(d / "bank.csv", hd.RI_TIEN, [t4.bank_hang(1), t4.bank_hang(2, "2026-09-02", "2500000")])
    t4.ghi_csv(d / "p100.csv", hd.RI_P100, [{"ID PMLine": "PM00001-1", "ID PMSlip": "PM00001", "Reference number": "TEST-1"}])
    mm = tmp_path / "mm.json"
    mm.write_text(json.dumps({t4.SOURCE: "LE1"}), encoding="utf-8")
    monkeypatch.setattr(clg, "HAM", ham_ri_khop())
    monkeypatch.setattr(c4, "A2", t4.a2_gia)
    monkeypatch.setattr(c4, "A3", t4.a3_gia)
    tc = tmp_path / "tc.json"
    tc.write_text(json.dumps({"ven": {"VD1": ["thường"]}, "cdt1": ["C1"], "hd_can_phan_bo": {}}), encoding="utf-8")
    monkeypatch.setenv("FLS_4A_MAPPING_MASTER", str(mm))
    monkeypatch.setenv("FLS_4A_THAM_CHIEU", str(tc))
    ra = tmp_path / "ra"
    assert clg.main(["--thu-muc", str(d), "--ky", KY, "--ra", str(ra)]) == 0
    with (ra / hd.TEP_RA["itl_adjust"].format(ky=KY)).open(encoding="utf-8") as f:
        assert len(list(csv.reader(f))) == 3
    out = capsys.readouterr().out
    assert "KẾT: ĐẠT" in out
    for cam in ("DG-bia", "TEST-", "TESTACC"):
        assert cam not in out
    van = (ra / hd.TEP_RA["bao_cao"].format(ky=KY)).read_text(encoding="utf-8")
    assert "gốc = RI (tự tính" in van                                              # RI_KHOP ⛔ qua chuan_hoa ⇒ ghi nhận, ⛔ coi là A1 đã đối chiếu


# ───────────────────────────── chế độ KHO + cấu hình dựng từ kho ─────────────────────────────
class _Cur:
    def __init__(self, dong):
        self.dong = dong

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def execute(self, sql, p=None):
        self.sql = sql

    def fetchall(self):
        return self.dong


class _Cn:
    def __init__(self, dong):
        self.dong = dong

    def cursor(self):
        return _Cur(self.dong)


def _gia_kho(monkeypatch, org_tk_le=None, vendor=("VD1",), cdt1=("C1",), cach="thường"):
    from types import SimpleNamespace as N

    from fls.repo import cau_hinh_repo as ch
    monkeypatch.setattr(ch, "doc_org", lambda cn: N(tk_le=org_tk_le if org_tk_le is not None else {t4.SOURCE: "LE1"}))
    monkeypatch.setattr(ch, "doc_ven", lambda cn: N(dong=tuple(N(vendor=v, cach_tinh=cach) for v in vendor), cdt1=tuple(cdt1)))


def test_nap_cau_hinh_4a_dung_hai_tep_700_tu_kho_va_khong_chua_khoa(tmp_path, monkeypatch):
    _gia_kho(monkeypatch, vendor=("VD1", "VD7", "VD1"), cdt1=("C2", "C1"))
    monkeypatch.setitem(sys.modules, "fls.repo.luat_repo", None)                  # bài này đo HAI tệp ⇒ khoá `luat_repo` (4A3 đã gộp: con trỏ giả ⇒ ValueError)
    cn = _Cn([("HD-API", "Need to Allocate to CFA2", "Method-X"), ("HD-BUT", "need to allocate to cfa2", None), ("HD-KHAC", "No need", "x"), ("", "Need to Allocate to CFA2", "y")])
    p = clg.nap_cau_hinh_4a(cn, tmp_path)
    assert set(p) == {"FLS_4A_MAPPING_MASTER", "FLS_4A_THAM_CHIEU"}
    assert json.loads(Path(p["FLS_4A_MAPPING_MASTER"]).read_text(encoding="utf-8")) == {t4.SOURCE: "LE1"}
    tc = json.loads(Path(p["FLS_4A_THAM_CHIEU"]).read_text(encoding="utf-8"))
    assert tc == {"ven": {"VD1": ["thường"], "VD7": ["thường"]}, "cdt1": ["C1", "C2"], "hd_can_phan_bo": {"HD-API": "Method-X", "HD-BUT": ""}}
    for f in p.values():
        assert oct(Path(f).stat().st_mode & 0o777) == "0o600"


def _gia_luat_repo(monkeypatch, ds):
    import types
    m = types.ModuleType("fls.repo.luat_repo")
    goi = []

    def doc_luat(cn, khoi=None, *, trang_thai=None):
        goi.append(trang_thai)
        return [x for x in ds if x["trang_thai"] == trang_thai]
    m.doc_luat = doc_luat
    monkeypatch.setitem(sys.modules, "fls.repo.luat_repo", m)
    return goi


def test_nap_cau_hinh_4a_them_luat_DA_DUYET_va_DE_XUAT_khong_TU_CHOI(tmp_path, monkeypatch):
    _gia_kho(monkeypatch)
    goi = _gia_luat_repo(monkeypatch, [{"ma": "R1", "trang_thai": "DA_DUYET"}, {"ma": "R2", "trang_thai": "DE_XUAT"}, {"ma": "R3", "trang_thai": "TU_CHOI"}])
    p = clg.nap_cau_hinh_4a(_Cn([("HD-API", "Need to Allocate to CFA2", "m")]), tmp_path)
    assert goi == ["DA_DUYET", "DE_XUAT"]
    assert sorted(x["ma"] for x in json.loads(Path(p["FLS_4A_LUAT"]).read_text(encoding="utf-8"))) == ["R1", "R2"]


def test_nap_cau_hinh_4a_luat_repo_chua_gop_thi_khong_co_co_luat(tmp_path, monkeypatch):
    _gia_kho(monkeypatch)
    monkeypatch.setitem(sys.modules, "fls.repo.luat_repo", None)                  # ⇒ `import` ném ImportError
    p = clg.nap_cau_hinh_4a(_Cn([("HD-API", "Need to Allocate to CFA2", "m")]), tmp_path)
    assert "FLS_4A_LUAT" not in p


def test_nap_cau_hinh_4a_luat_repo_sai_chu_ky_LoiLo_co_ten(tmp_path, monkeypatch):
    import types
    _gia_kho(monkeypatch)
    m = types.ModuleType("fls.repo.luat_repo")
    m.doc_luat = lambda: []
    monkeypatch.setitem(sys.modules, "fls.repo.luat_repo", m)
    with pytest.raises(clg.LoiLo, match="doc_luat"):
        clg.nap_cau_hinh_4a(_Cn([("HD-API", "Need to Allocate to CFA2", "m")]), tmp_path)


def test_nap_cau_hinh_4a_kho_rong_la_LoiLo_co_ten_mau_so_0(tmp_path, monkeypatch):
    _gia_kho(monkeypatch, org_tk_le={})
    with pytest.raises(clg.LoiLo, match="CAU_HINH_4A.*mẫu số 0"):
        clg.nap_cau_hinh_4a(_Cn([("HD-API", "Need to Allocate to CFA2", "m")]), tmp_path)
    _gia_kho(monkeypatch)
    with pytest.raises(clg.LoiLo, match="CAU_HINH_4A"):
        clg.nap_cau_hinh_4a(_Cn([]), tmp_path)                                      # Mapping Master rỗng


def test_nap_cau_hinh_4a_kho_chua_khai_LoiLo(tmp_path, monkeypatch):
    from fls.repo import cau_hinh_repo as ch

    def hong(cn):
        raise ch.ChuaKhai("bia")
    monkeypatch.setattr(ch, "doc_org", hong)
    with pytest.raises(clg.LoiLo, match="CAU_HINH_4A"):
        clg.nap_cau_hinh_4a(_Cn([]), tmp_path)


def test_kho_chay_4a_dung_cau_hinh_tu_kho_ghi_ra_ITL_va_su_kien_XONG(tmp_path, monkeypatch, capsys):
    from tests.agent.test_chay_lo_goc import KetNoiGia, LoRepoGia
    bank = t4.bank_hang(1)
    csv_bank = ",".join(hd.RI_TIEN) + "\n" + ",".join(bank[c] for c in hd.RI_TIEN) + "\n"
    csv_p100 = ",".join(hd.RI_P100) + "\n" + ",".join("PM00001-1" if c == "ID PMLine" else "" for c in hd.RI_P100) + "\n"
    repo = LoRepoGia(tep_goc=[("bank.csv", csv_bank.encode()), ("p100.csv", csv_p100.encode())])
    monkeypatch.setenv("PG_DSN", "postgresql://fls_doc@127.0.0.1:1/x")
    monkeypatch.setenv("PG_DSN_GHI", "postgresql://fls_ghi@127.0.0.1:1/x")
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(clg, "KET_NOI", lambda dsn: KetNoiGia())
    monkeypatch.setattr(clg, "LO_REPO", repo)
    monkeypatch.setattr(clg, "HAM", ham_ri_khop())
    monkeypatch.setattr(c4, "A2", t4.a2_gia)
    monkeypatch.setattr(c4, "A3", t4.a3_gia)
    vet = {}

    def cau(cn, tam):
        mm, tc = tam / "mm.json", tam / "tc.json"
        mm.write_text(json.dumps({t4.SOURCE: "LE1"}), encoding="utf-8")
        tc.write_text(json.dumps({"ven": {"VD1": ["thường"]}, "cdt1": ["C1"], "hd_can_phan_bo": {}}), encoding="utf-8")
        vet["tam"] = tam
        return {"FLS_4A_MAPPING_MASTER": str(mm), "FLS_4A_THAM_CHIEU": str(tc)}
    monkeypatch.setattr(clg, "nap_cau_hinh_4a", cau)
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 0, capsys.readouterr().out[-2000:]
    assert [s[0] for s in repo.su_kien] == ["CHAY", "XONG"]
    ra = {t for v, t, _ in repo.tep_ra if v == "ra"}
    assert hd.TEP_RA["itl_adjust"].format(ky=KY) in ra and hd.TEP_RA["bao_cao"].format(ky=KY) in ra
    assert not vet["tam"].exists()                                                    # thư mục tạm (gồm cấu hình dựng từ kho) bị xoá cuối lượt


def test_kho_chay_4a_thieu_cau_hinh_ghi_LOI_co_ten_exit_2(tmp_path, monkeypatch, capsys):
    from tests.agent.test_chay_lo_goc import KetNoiGia, LoRepoGia
    bank = t4.bank_hang(1)
    csv_bank = ",".join(hd.RI_TIEN) + "\n" + ",".join(bank[c] for c in hd.RI_TIEN) + "\n"
    repo = LoRepoGia(tep_goc=[("bank.csv", csv_bank.encode())])
    monkeypatch.setenv("PG_DSN", "postgresql://fls_doc@127.0.0.1:1/x")
    monkeypatch.setenv("PG_DSN_GHI", "postgresql://fls_ghi@127.0.0.1:1/x")
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(clg, "KET_NOI", lambda dsn: KetNoiGia())
    monkeypatch.setattr(clg, "LO_REPO", repo)
    monkeypatch.setattr(clg, "HAM", ham_ri_khop())

    def hong(cn, tam):
        raise clg.LoiLo("CAU_HINH_4A: kho bia")
    monkeypatch.setattr(clg, "nap_cau_hinh_4a", hong)
    assert clg.main(["--lo-id", "1", "--buoc", "chay"]) == 2
    loi = [s for s in repo.su_kien if s[0] == "LOI"]
    assert loi and "CAU_HINH_4A" in loi[0][1]["luat"]
