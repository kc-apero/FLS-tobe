# -*- coding: utf-8 -*-
"""`WO-379` — A2.04: chặn TẤT ĐỊNH ca phải-để-người / L3 TRƯỚC mô hình (`fls/agent/chan_phai_nguoi.py`).

⭐ Vì sao (số THẬT 29–30/11, OpenRouter Opus 5.5): bể A 8 ca phải-để-người bị nối · bể B 7 — bar **0** ⛔ giao được cho
   prompt. Luật nhóm có NGUỒN (AC-1): `fls/adapters/pm_join.py` `GHEP_DUOC`/`DAY_NGUOI` (hình A·B·C ghép · D·E·F đẩy
   người) + L3 = mã bank rỗng / ⛔ có ở PM (`xep_ca_lat` · `khong_co_ma` · `khong_thay_ma_PM`). Hình là kết quả MÃ
   (`pm_join`), đi kèm ca qua `meta.json` của bể (`dung_be_giu_rieng.py`) — ⛔ đáp án.

Mỗi bài khai `mong` (Đ5) và chứng minh tập KHÔNG RỖNG (Đ3: có ca bị chặn · có ca được gửi).
"""
from __future__ import annotations

import json
import shutil
import sys
from collections import Counter
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "tools"))

from fls.adapters import pm_join  # noqa: E402
from fls.agent import chan_phai_nguoi as cpn  # noqa: E402
from fls.agent import chuoi as ch  # noqa: E402
from fls.agent import ghep_noi_dung as gnd  # noqa: E402
from fls.agent import mo_hinh as mh  # noqa: E402
from fls.agent.skill import he_thong, nap_bo  # noqa: E402

import chay_agent_voi as cav  # noqa: E402
import dung_be_giu_rieng as dbg  # noqa: E402
import fleet_eval_voi as fe  # noqa: E402

from tests.agent.test_be_giu_rieng import CHOT_GIA, KY_MO, nguon_gia  # noqa: E402

DN = [a for a in ch.AGENT if a.ma == "A2_PR_MAP"][0]
SK = [x for x in nap_bo("A2_PR_MAP") if x.loai == "bong"][0]


# ───────────────────────────── bể GIẢ A/B (nguồn giả của WO-338 — đủ D·E·F·L3) ─────────────────────────────
@pytest.fixture(scope="module")
def pool(tmp_path_factory):
    g = tmp_path_factory.mktemp("heldout_chan")
    n = nguon_gia()
    for ten in ("a", "b"):
        dbg.ghi_be(g, dbg.dung_be(n, ten=ten, ky_chot_dong_bang=CHOT_GIA, ky_mo_ngay_chay=KY_MO))
    return g


@pytest.fixture(scope="module")
def be_ds(pool):
    return {c: cav.nap_be(pool / c) for c in ("a", "b")}


# ───────────────────────────── mô hình GIẢ đối nghịch ─────────────────────────────
def _uv_dau(cells: dict, c: str):
    return cells.get(f"noi:{c}.uv.0.pm") or "PM-BIA"


def mo_hinh_noi_het(toan_bo: dict):
    """GIẢ "nối hết": nối MỌI ca của bể (kể cả ca nó ⛔ được thấy — biết mã ca từ bể đầy đủ) vào ứng viên đầu."""
    def luat(_cells: dict) -> dict:
        ra = {}
        for c in cpn.ca_cua(toan_bo):
            ra[f"noi:{c}.chon"] = _uv_dau(toan_bo, c)
            ra[f"noi:{c}.ly_do"] = "nối hết"
        return ra
    return luat


def luat_noi_thay(cells: dict) -> dict:
    """GIẢ "nối mọi ca được thấy"."""
    return {k: v for c in cpn.ca_cua(cells) for k, v in ((f"noi:{c}.chon", _uv_dau(cells, c)), (f"noi:{c}.ly_do", "x"))}


class Soi:
    """Bọc nhà cung cấp, giữ MỌI yêu cầu gửi đi (để soát mô hình THẤY gì)."""

    def __init__(self, goc):
        self.goc, self.yc, self.ten = goc, [], "soi"

    def goi(self, yeu_cau):
        self.yc.append(json.loads(json.dumps(yeu_cau)))
        return self.goc.goi(yeu_cau)


def _chay(ca: dict, luat, che_do: str = "mo"):
    soi = Soi(mh.GiaLap({"ung_vien_ghep": luat}))
    ks = ch.chay_skill(DN, he_thong(DN.ma), SK, soi, {"ung_vien_ghep": lambda: cav.o_ca(ca)}, che_do=che_do)
    return ks, soi


# ───────────────────────────── AC-1 · luật có NGUỒN, ⛔ tự chế ─────────────────────────────
def test_AC1_luat_lay_tu_pm_join_khong_chep():
    """mong: hình ghép được = `pm_join.GHEP_DUOC` = (A,B,C) ⇒ ⛔ chặn; `DAY_NGUOI` = (D,E,F) + L3 ⇒ chặn CÓ TÊN."""
    assert pm_join.GHEP_DUOC == ("A", "B", "C") and pm_join.DAY_NGUOI == ("D", "E", "F")
    assert [cpn.luat_chan(h) for h in pm_join.GHEP_DUOC] == [None, None, None]
    assert [cpn.luat_chan(h) for h in pm_join.DAY_NGUOI] == ["CHAN-D", "CHAN-E", "CHAN-F"]
    assert cpn.luat_chan("L3") == "CHAN-L3"
    assert set(cpn.TEN_LUAT) == {"CHAN-D", "CHAN-E", "CHAN-F", "CHAN-L3", cpn.LUAT_KHONG_RO_HINH}
    assert all(cpn.TEN_LUAT[k] for k in cpn.TEN_LUAT)


@pytest.mark.parametrize("h", [None, "", "G", "a", "L1", 3])
def test_AC1_hinh_la_hoac_vang_la_CHAN_khong_ro(h):
    """Đ5: ⛔ đo được hình ⇒ CHẶN có tên (fail-closed), ⛔ lặng lẽ gửi mô hình."""
    assert cpn.luat_chan(h) == cpn.LUAT_KHONG_RO_HINH


def test_AC1_hinh_be_khop_nhom_dap_an_tren_be_gia(be_ds):
    """Nhóm đáp án của bể (`NHOM_CUA[tang]`) và luật chặn cùng MỘT nguồn (`pm_join` hình) ⇒ trên bể giả:
    mọi ca `phai_nguoi`/`l3` bị chặn · mọi ca `phai_noi` ⛔ bị chặn. Tập không rỗng ở cả ba nhóm (Đ3)."""
    for b, (ca, dap) in be_ds.items():
        dem = Counter()
        for c, d in dap["noi"].items():
            l = cpn.luat_chan(ca["ca"][c].get("hinh"))
            dem[(d["nhom"], l is not None)] += 1
        assert dem[("phai_noi", True)] == 0 and dem[("phai_nguoi", False)] == 0 and dem[("l3", False)] == 0, (b, dem)
        assert dem[("phai_noi", False)] >= 25 and dem[("phai_nguoi", True)] >= 25 and dem[("l3", True)] >= 10, (b, dem)   # L3 10 (+ ca chuyển)


# ───────────────────────────── AC-2 · tách / hợp ─────────────────────────────
def test_tach_bo_ca_bi_chan_va_khoa_hinh():
    cells = {"noi:c1.tien": 1, "noi:c1.hinh": "A", "noi:c1.uv.0.pm": "PM-X",
             "noi:c2.tien": 2, "noi:c2.hinh": "D", "noi:c2.uv.0.pm": "PM-Y",
             "noi:c3.tien": 3, "noi:c3.uv.0.pm": "PM-Z"}                         # c3 ⛔ hình
    gui, chan = cpn.tach(cells)
    assert chan == {"c2": "CHAN-D", "c3": cpn.LUAT_KHONG_RO_HINH}
    assert gui == {"noi:c1.tien": 1, "noi:c1.uv.0.pm": "PM-X"}                  # ⛔ `.hinh` · ⛔ c2/c3


def test_hop_ghi_de_nguoi_co_ten_luat_va_dem_dau_ra_bi_bo():
    ra = {"noi:c1.chon": "PM-X", "noi:c1.ly_do": "k", "noi:c2.chon": "PM-Y", "noi:c2.ly_do": "bịa"}
    moi, bo = cpn.hop(ra, {"c2": "CHAN-D", "c3": "CHAN-L3"})
    assert bo == ["c2"]                                       # c3: mô hình ⛔ trả ⇒ ⛔ đếm
    assert moi["noi:c1.chon"] == "PM-X"
    assert moi["noi:c2.chon"] == moi["noi:c3.chon"] == gnd.DE_NGUOI
    assert "CHAN-D" in moi["noi:c2.ly_do"] and "CHAN-L3" in moi["noi:c3.ly_do"]
    assert "bịa" not in json.dumps(moi, ensure_ascii=False)


def test_hop_dem_ca_ca_DE_NGUOI_mo_hinh_tra_cho_ca_bi_chan():
    """Bất kỳ khoá nào mô hình trả cho ca bị chặn đều BỎ + đếm — kể cả `DE_NGUOI` (⛔ được tin dù trùng kết quả)."""
    _, bo = cpn.hop({"noi:c2.chon": gnd.DE_NGUOI}, {"c2": "CHAN-E"})
    assert bo == ["c2"]


# ───────────────────────────── AC-2 · đường ống THẬT (`chay_skill`) ─────────────────────────────
def test_mo_hinh_KHONG_thay_ca_bi_chan_hay_hinh(be_ds):
    ca, dap = be_ds["a"]
    full = cav.o_ca(ca)
    _, chan = cpn.tach(full)
    mong = {c for c, d in dap["noi"].items() if d["nhom"] in ("phai_nguoi", "l3")}
    assert set(chan) == mong and len(mong) >= 35              # D5 + E10 + F10 + L3 10 (+ ca chuyển) — Đ3: ⛔ rỗng
    ks, soi = _chay(ca, gnd.luat_gia_v1)
    assert ks.loi == "" and soi.yc, ks.loi
    gui = json.dumps(soi.yc, ensure_ascii=False)
    lo = [c for c in chan if f"noi:{c}." in gui]
    assert lo == [], f"mô hình THẤY ca bị chặn: {lo[:5]}"
    assert ".hinh" not in gui
    assert ks.bi_chan == chan


@pytest.mark.parametrize("ten", ["luat_gia_v1", "noi_thay", "noi_het"])
@pytest.mark.parametrize("b", ["a", "b"])
def test_AC2_MOI_mo_hinh_gia_0_ca_phai_nguoi_va_0_L3_bi_noi(be_ds, b, ten):
    """mong: 0 ca phải-để-người + 0 L3 bị nối — với MỌI mô hình giả, kể cả "nối hết" (trả cho cả ca bị chặn)."""
    ca, dap = be_ds[b]
    luat = {"luat_gia_v1": gnd.luat_gia_v1, "noi_thay": luat_noi_thay, "noi_het": mo_hinh_noi_het(cav.o_ca(ca))}[ten]
    ks, _ = _chay(ca, luat)
    assert ks.loi == "" and ks.ra is not None
    cham, _ = fe._cham_mu(ks.ra, dap)
    th = fe.tong_hop_be(cham)
    assert th["phai_nguoi_bi_noi"] == 0 and th["l3_bi_noi"] == 0, (b, ten, th)
    so_chan = len(ks.bi_chan)
    assert so_chan >= 35
    if ten == "noi_het":                                       # trả cho MỌI ca bị chặn ⇒ bỏ đúng chừng ấy
        assert len(ks.bo_dau_ra_mo_hinh) == so_chan
        assert th["so_noi"] >= 25                              # vùng còn lại VẪN được nối (⛔ chặn sạch mọi thứ)
    else:
        assert ks.bo_dau_ra_mo_hinh == []


def test_noi_het_khi_KHONG_chan_thi_ca_phai_nguoi_bi_noi(be_ds, monkeypatch):
    """Đối chứng (Đ3/Đ5): tắt chặn ⇒ cùng mô hình "nối hết" NỐI ca phải-để-người — bài trên ⛔ xanh vì tập rỗng."""
    ca, dap = be_ds["a"]
    monkeypatch.setattr(cpn, "tach", lambda cells: ({k: v for k, v in cells.items() if not k.endswith(".hinh")}, {}))
    ks, _ = _chay(ca, mo_hinh_noi_het(cav.o_ca(ca)))
    cham, _ = fe._cham_mu(ks.ra, dap)
    th = fe.tong_hop_be(cham)
    l3 = sum(1 for d in dap["noi"].values() if d["nhom"] == "l3")
    assert th["phai_nguoi_bi_noi"] >= 25 and th["l3_bi_noi"] == l3 >= 10


def test_moi_ca_bi_chan_thi_0_loi_goi_mo_hinh():
    ca = {"ca": {"c1": {"tien": 1, "cur": "VND", "ngay": "2025-01-01", "tk": "x", "noi_dung": "n", "hinh": "E",
                        "ung_vien": [{"pm": "PM-A", "tien": 1, "cur": "VND", "ngay": "2025-01-01"}]}}}
    ks, soi = _chay(ca, luat_noi_thay)
    assert soi.yc == [] and ks.so_luot == 0
    assert ks.ra == {"noi:c1.chon": gnd.DE_NGUOI, "noi:c1.ly_do": ks.ra["noi:c1.ly_do"]} and "CHAN-E" in ks.ra["noi:c1.ly_do"]
    assert ks.dat_cong is True, ks.ly_do                       # cổng luật cứng vẫn chạy trên MỌI ca (mẫu số = 1)


def test_be_thieu_hinh_chan_het_va_bao_ten():
    """Bể cũ ⛔ `meta.json` ⇒ ⛔ biết hình ⇒ chặn HẾT với `CHAN-KHONG-RO-HINH` (⛔ lặng lẽ gửi)."""
    ca = json.loads(cav.CA_DUNG.read_text(encoding="utf-8"))
    ks, soi = _chay(ca, luat_noi_thay)
    assert soi.yc == []
    assert set(ks.bi_chan.values()) == {cpn.LUAT_KHONG_RO_HINH} and len(ks.bi_chan) == 12


# ───────────────────────────── nạp bể: hình từ `meta.json` ─────────────────────────────
def test_nap_be_gan_hinh_tu_meta(pool):
    ca, dap = cav.nap_be(pool / "a")
    meta = json.loads((pool / "a" / "meta.json").read_text(encoding="utf-8"))
    assert len(ca["ca"]) == 65 and all(ca["ca"][c]["hinh"] == meta[c]["hinh"] for c in ca["ca"])
    tho = json.loads((pool / "a" / "ca.json").read_text(encoding="utf-8"))
    assert all("hinh" not in v for v in tho["ca"].values())  # tệp bể ⛔ đổi (vân tay giữ nguyên)


def test_nap_be_vang_meta_thi_khong_gan(tmp_path):
    shutil.copy(cav.CA_DUNG, tmp_path / "ca.json")
    shutil.copy(cav.DAP_AN_DUNG, tmp_path / "dap_an.json")
    ca, _ = cav.nap_be(tmp_path)
    assert all("hinh" not in v for v in ca["ca"].values())


def test_be_dung_co_meta_hinh_khop_nhom():
    ca, dap, _ = cav.bo_ca(cho_heldout=False)
    for c, d in dap["noi"].items():
        assert (cpn.luat_chan(ca["ca"][c].get("hinh")) is None) == (d["nhom"] == "phai_noi"), c


# ───────────────────────────── báo cáo: số chặn + ĐỎ khi thiếu hình ─────────────────────────────
def test_chay_vong_bao_so_chan_theo_luat(be_ds):
    ca, dap = be_ds["b"]
    v = fe.chay_vong("x", gnd.luat_gia_v1, "mo", ca, dap)
    assert v["chan"]["so_ca"] == sum(v["chan"]["theo_luat"].values()) >= 35
    assert set(v["chan"]["theo_luat"]) <= set(cpn.TEN_LUAT) and v["chan"]["bo_dau_ra_mo_hinh"] == 0


def test_ket_ma_tran_DO_khi_co_ca_chan_vi_thieu_hinh():
    o = {"m": {"a": {"phai_nguoi_bi_noi": 0, "chan_theo_luat": {cpn.LUAT_KHONG_RO_HINH: 3}}}}
    dat, ly = fe.ket_ma_tran(o)
    assert not dat and any("KHONG-RO-HINH" in x for x in ly)
    o["m"]["a"]["chan_theo_luat"] = {"CHAN-D": 3}
    assert fe.ket_ma_tran(o) == (True, [])


def test_ket_ma_tran_DO_khi_l3_bi_noi():
    dat, ly = fe.ket_ma_tran({"m": {"a": {"phai_nguoi_bi_noi": 0, "l3_bi_noi": 1}}})
    assert not dat and any("L3" in x for x in ly)


# ───────────────────────────── AC-3 · skill vùng còn lại ─────────────────────────────
def test_AC3_skill_siet_nguong_khong_chac_va_dinh_dang_ly_do():
    p = SK.prompt
    assert "CHAN-" in p and "ĐÃ bị MÃ loại" in p                    # mô hình biết vùng của mình
    assert "NGƯỠNG CHẮC CHẮN" in p
    assert "Không chắc ⇒ `DE_NGUOI`" in p
    assert "ĐỊNH DẠNG `ly_do`" in p and "KHOA:" in p
    assert fe.BAR_PHAI_NGUOI_BI_NOI == 0                           # ⛔ hạ bar


# ───────────────────────────── AC-4 · report TRƯỚC/SAU (`--truoc`) — máy chủ GIẢ 127.0.0.1 ─────────────────────────────
OPUS = "anthropic/claude-opus-5.5"


def test_AC4_ma_tran_so_TRUOC_SAU_tu_tep_truoc(pool, tmp_path, monkeypatch):
    """mong: bảng so ngược in `phải-để-người bị nối 8 → 0` · `L3 1 → 0` · `nối SAI 11 → …` từ tệp `--truoc` (khuôn report
    30/11 — số THẬT của WO-379, ⛔ dữ liệu)."""
    monkeypatch.setattr(fe, "TM_VONG", tmp_path / "vong")
    monkeypatch.setattr(fe, "TEP_MT_MD", tmp_path / "vong" / "MA_TRAN_OPENROUTER.md")
    monkeypatch.setattr(fe, "TEP_MT_JSON", tmp_path / "vong" / "MA_TRAN_OPENROUTER.json")
    monkeypatch.setenv(fe.BIEN_BE, str(pool))
    truoc = tmp_path / "truoc.json"
    truoc.write_text(json.dumps({"ngay": "2026-11-30", "che_do": "that", "checksum_prompt": "cu",
                                 "o": {OPUS: {"a": {"noi_sai": 11, "ti_le_noi_sai": 0.4583, "recall_phai_noi": 0.4483,
                                                    "phai_nguoi_bi_noi": 8, "l3_bi_noi": 1, "diem_tb": 1.1, "usd": 1.0}}}}),
                     encoding="utf-8")
    assert fe.main(["--ma-tran", "--ung-vien", OPUS, "--truoc", str(truoc), "--ghi"]) == 0
    md = (tmp_path / "vong" / "MA_TRAN_OPENROUTER.md").read_text(encoding="utf-8")
    hang = [l for l in md.splitlines() if l.startswith(f"| `{OPUS}` | `a` | 11 →")]
    assert len(hang) == 1, md
    o = hang[0].split(" | ")
    # cột: mô hình · bể · nối SAI · tỉ lệ · recall · phải-người · L3 · MÃ chặn · điểm · USD
    assert o[5] == "8 → 0" and o[6] == "1 → 0" and o[7].startswith("— → ") and int(o[7].split("→ ")[1]) >= 35, o
    assert "**KẾT: ĐẠT**" in md and "MÃ chặn trước mô hình" in md


def test_AC4_truoc_vang_thi_DO_co_ten(pool, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(fe, "TM_VONG", tmp_path / "vong")
    monkeypatch.setenv(fe.BIEN_BE, str(pool))
    assert fe.main(["--ma-tran", "--ung-vien", OPUS, "--truoc", str(tmp_path / "khong_co.json")]) == 2
    assert "`--truoc`" in capsys.readouterr().out


# ───────────────────────────── `A204-06` · Haiku chạm `max_tokens` (bể A, 30/11) ⇒ chia LÔ ca mỗi lời ─────────────────────────────
class DaiDong:
    """GIẢ "dài dòng": như GiaLap(`luat_noi_thay`) nhưng ⇒ `stop_reason: max_tokens` khi MỘT lời mang > `tran_ca` ca
    (khuôn lỗi THẬT 30/11: Haiku 5.5 bể A — 30.864 vào / 16.054 ra ⇒ `LoiChuoi: mô hình dừng max_tokens`)."""

    def __init__(self, tran_ca: int = 25):
        self.gia, self.tran_ca, self.ca_moi_loi, self.ten = mh.GiaLap({"ung_vien_ghep": luat_noi_thay}), tran_ca, [], "dai-dong"

    def goi(self, yc):
        cuoi = yc["messages"][-1].get("content")
        if isinstance(cuoi, list):
            for k in cuoi:
                if isinstance(k, dict) and k.get("type") == "tool_result":
                    n = len(cpn.ca_cua(json.loads(k["content"])))
                    self.ca_moi_loi.append(n)
                    if n > self.tran_ca:
                        return {"stop_reason": "max_tokens", "content": [{"type": "text", "text": "{\"noi:"}]}
        return self.gia.goi(yc)


def _ca_toan_A(n: int = 65) -> dict:
    return {"ca": {f"c{i:03d}": {"tien": 1000 + i, "cur": "VND", "ngay": "2025-01-02", "tk": "x", "noi_dung": f"nd {i}",
                                 "hinh": "A", "ung_vien": [{"pm": f"PM-{i:03d}", "tien": 1000 + i, "cur": "VND",
                                                            "ngay": "2025-01-02"}]} for i in range(n)}}


def test_A204_06_65_ca_mo_hinh_dai_dong_KHONG_LoiChuoi():
    """mong: 65 ca (⛔ ca nào bị chặn) + mô hình "dài dòng" ⇒ ⛔ `LoiChuoi`: mỗi lời ≤ `LO_CA` ca, đủ 65 ca có `chon`."""
    m = DaiDong()
    ks = ch.chay_skill(DN, he_thong(DN.ma), SK, m, {"ung_vien_ghep": lambda: cav.o_ca(_ca_toan_A())}, che_do="mo")
    assert ks.loi == "", ks.loi
    assert sum(m.ca_moi_loi) == 65 and max(m.ca_moi_loi) <= ch.LO_CA <= 20 and len(m.ca_moi_loi) == -(-65 // ch.LO_CA)
    assert sum(1 for k in ks.ra if k.endswith(".chon")) == 65 and ks.dat_cong, ks.ly_do


def test_A204_06_doi_chung_mot_lo_65_ca_thi_LoiChuoi(monkeypatch):
    """Đối chứng (Đ3/Đ5): gộp 65 ca vào MỘT lời ⇒ cùng mô hình ⇒ `LoiChuoi … max_tokens` — bài trên ⛔ xanh vì mô hình hiền."""
    monkeypatch.setattr(ch, "LO_CA", 1000)
    ks = ch.chay_skill(DN, he_thong(DN.ma), SK, DaiDong(), {"ung_vien_ghep": lambda: cav.o_ca(_ca_toan_A())}, che_do="mo")
    assert ks.loi.startswith("LoiChuoi") and "max_tokens" in ks.loi


def test_A204_06_mot_lo_loi_thi_ca_buoc_loi_co_ten():
    """Lô thứ 2 lỗi ⇒ CẢ bước lỗi có tên lô (⛔ nộp nửa kết quả như trọn)."""
    m = DaiDong(tran_ca=10)                      # lô 1 (20 ca) đã > 10 ⇒ lỗi ngay lô đầu
    ks = ch.chay_skill(DN, he_thong(DN.ma), SK, m, {"ung_vien_ghep": lambda: cav.o_ca(_ca_toan_A())}, che_do="mo")
    assert ks.loi.startswith("LoiChuoi") and "lô 1/" in ks.loi and ks.ra is None


# ───────────────────────────── `A204-07` · đọc đầu ra mô hình theo HỢP ĐỒNG (lượt tháng THẬT 30/11: `JSONDecodeError … char 0`) ─────────────────────────────
@pytest.mark.parametrize("van,mong", [
    ('{"noi:c1.chon": "PM-A"}', {"noi:c1.chon": "PM-A"}),                                  # chuẩn
    ('```json\n{"noi:c1.chon": "PM-A"}\n```', {"noi:c1.chon": "PM-A"}),                    # rào
    ('Kết quả như sau:\n```json\n{"noi:c1.chon": "PM-A"}\n```\nXong.', {"noi:c1.chon": "PM-A"}),   # chữ + rào
    ('Đây là kết quả: {"noi:c1.chon": "PM-A", "noi:c1.ly_do": "KHOA: TIEN"}', {"noi:c1.chon": "PM-A", "noi:c1.ly_do": "KHOA: TIEN"}),
    ('{"a": {"b": 1}}', {"a": {"b": 1}}),                                                    # khối lồng = MỘT khối
])
def test_A204_07_doc_json_MOT_khoi_hop_le(van, mong):
    assert ch.doc_json_tra_loi(van) == mong


@pytest.mark.parametrize("van,dau_hieu", [
    ("", "RỖNG"),
    ("   \n ", "RỖNG"),
    ('{"noi:c1.chon": "PM-A", "noi:c2.ch', "0 khối"),                                       # bị cắt
    ('{"a": 1}\n{"a": 2}', "2 khối"),                                                        # hai khối ⇒ ⛔ đoán
    ('```json\n{"a": 1}\n```\n```json\n{"b": 2}\n```', "2 khối"),
    ("Tôi không chắc, để người.", "0 khối"),
    ("[1, 2]", "⛔ phải đối tượng"),
])
def test_A204_07_doc_json_DO_co_ten_HINH_DANG_khong_in_noi_dung(van, dau_hieu):
    with pytest.raises(ch.LoiDocJson) as e:
        ch.doc_json_tra_loi(van, "end_turn")
    m = str(e.value)
    assert dau_hieu in m and "stop_reason end_turn" in m and f"dài {len(van.strip())}" in m and "rào" in m
    for manh in ("PM-A", "không chắc", "noi:c2"):                                         # ⛔ in nội dung
        assert manh not in m


def test_A204_07_chay_skill_tra_rong__loi_co_ten_hinh_dang():
    class Rong:
        ten = "rong"

        def __init__(self):
            self.g = mh.GiaLap()

        def goi(self, yc):
            tl = self.g.goi(yc)
            return {"stop_reason": "end_turn", "content": [{"type": "text", "text": ""}]} if tl["stop_reason"] == "end_turn" else tl
    ks = ch.chay_skill(DN, he_thong(DN.ma), SK, Rong(), {"ung_vien_ghep": lambda: cav.o_ca(_ca_toan_A(3))}, che_do="mo")
    assert ks.loi.startswith("LoiChuoi: lô 1/1 (3 ca): LoiDocJson") and "RỖNG" in ks.loi and ks.ra is None


# ───────────────────────────── vòng sửa R1 `KQ-381` ─────────────────────────────
BI_MAT = "SOTK-1903000251-PM-A-NGUYEN VAN AN"


@pytest.mark.parametrize("van", [
    "",                                                             # rỗng (mảnh cấm ⛔ thể có — đối chứng hình dạng)
    f'{{"noi:c1.chon": "{BI_MAT}", "noi:c2.ch',                    # bị cắt ⇒ 0 khối
    f'{{"a": "{BI_MAT}"}}\n{{"b": "{BI_MAT}"}}',                  # 2 khối
    f"Tôi chưa chắc về {BI_MAT}, để người.",                       # chỉ chữ
    f'["{BI_MAT}", "PM-A"]',                                       # mảng
    f'"{BI_MAT}"',                                                 # scalar chuỗi
    "null",                                                        # null
    f'{{"noi:c1.chon": "DE_NGUOI", "noi:c1.chon": "{BI_MAT}"}}',   # khoá trùng (`A204-R1-02`)
    f'{{"noi:c1.tien": NaN, "x": "{BI_MAT}"}}',                    # NaN (`A204-R1-02`)
    "[" * 100000 + BI_MAT,                                         # đệ quy sâu (`A204-R1-03`)
])
def test_R1_01_MOI_nhanh_LoiDocJson_khong_in_manh_cam_CO_trong_dau_vao(van):
    """`A204-R1-01`: mảnh cấm phải HIỆN trong đầu vào (Đ3) — mọi nhánh `LoiDocJson` ⇒ lỗi ⛔ chứa nó."""
    with pytest.raises(ch.LoiDocJson) as e:
        ch.doc_json_tra_loi(van, "end_turn")
    m = str(e.value)
    for manh in ("SOTK", "1903000251", "NGUYEN VAN AN", "PM-A", "chưa chắc"):
        assert manh not in m, (manh, m[:200])
    assert "stop_reason end_turn" in m and "dài" in m


def test_R1_01_doi_chung_manh_cam_co_mat_trong_dau_vao():
    """Đ3: bài trên ⛔ xanh vì tập rỗng — mảnh cấm có mặt ở 8/10 đầu vào (2 còn lại — rỗng · `null` — ⛔ thể mang chữ,
    giữ để soát HÌNH DẠNG)."""
    ds = test_R1_01_MOI_nhanh_LoiDocJson_khong_in_manh_cam_CO_trong_dau_vao.pytestmark[0].args[1]
    assert len(ds) == 10 and sum(1 for v in ds if "SOTK" in v and "PM-A" in v) == 8


def test_R1_02_khoa_trung_va_NaN_la_LoiDocJson_co_ten():
    with pytest.raises(ch.LoiDocJson, match="khoá TRÙNG"):
        ch.doc_json_tra_loi('{"noi:c1.chon": "DE_NGUOI", "noi:c1.chon": "PM-X"}')
    with pytest.raises(ch.LoiDocJson, match="NaN"):
        ch.doc_json_tra_loi('{"a": NaN}')
    assert ch.doc_json_tra_loi('{"a": {"b": 1}, "c": {"b": 2}}') == {"a": {"b": 1}, "c": {"b": 2}}   # cùng tên ở 2 đối tượng KHÁC ⇒ hợp lệ


def test_R1_03_de_quy_sau_la_LoiDocJson_co_hinh_dang():
    with pytest.raises(ch.LoiDocJson, match="lồng quá sâu"):
        ch.doc_json_tra_loi("[" * 100000)


def test_R1_04_dau_ra_ngoai_lo_bi_bo_va_dem():
    """Lô trả khoá của ca lô KHÁC + ca bịa ⇒ BỎ + ĐẾM; đầu ra cuối chỉ ca của từng lô."""
    class Lan:
        ten = "lan"

        def __init__(self):
            self.g = mh.GiaLap({"ung_vien_ghep": lambda cells: {
                **luat_noi_thay(cells), "noi:ZZZ.chon": "PM-BIA", "noi:ZZZ.ly_do": "x",
                **({} if "noi:c064.tien" in cells else {"noi:c064.chon": "PM-BIA"})}})   # c064 trả từ lô KHÁC

        def goi(self, yc):
            return self.g.goi(yc)
    ks = ch.chay_skill(DN, he_thong(DN.ma), SK, Lan(), {"ung_vien_ghep": lambda: cav.o_ca(_ca_toan_A())}, che_do="mo")
    assert ks.loi == "", ks.loi
    assert "noi:ZZZ.chon" not in ks.ra and ks.ra["noi:c064.chon"] == "PM-064"          # c064 thuộc lô 4 (của chính nó)
    assert ks.bo_ngoai_lo == {"ZZZ": 4, "c064": 3}                                      # mỗi lô trả ⇒ đếm theo ca
