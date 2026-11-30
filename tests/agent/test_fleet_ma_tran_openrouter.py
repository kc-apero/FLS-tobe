# -*- coding: utf-8 -*-
"""`WO-367` AC-4 — fleet eval TỰ ĐỘNG đa mô hình: ma trận ứng viên OpenRouter × bể A/B (`fleet_eval_voi.py --ma-tran`).

Mọi lời gọi tới máy chủ OpenRouter GIẢ `127.0.0.1` (`tools/openrouter_gia.py`) — ⛔ mạng ngoài, ⛔ tiền. Bể A/B dựng trong
`tmp_path` từ 12 ca DỰNG (bể thật ở ngoài repo). Mỗi bài khai `mong` (Đ5).
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "tools"))

from fls.agent import ghep_noi_dung as gnd  # noqa: E402
from fls.agent import mo_hinh as mh  # noqa: E402

import chay_agent_voi as cav  # noqa: E402
import fleet_eval_voi as fe  # noqa: E402
import openrouter_gia as og  # noqa: E402

OPUS, SONNET, SOL = "anthropic/claude-opus-5.5", "anthropic/claude-sonnet-5.5", "openai/gpt-6.2-sol"
MT_GIA = {"FLS_CHO_GOI_API": "1", "FLS_NHA_CUNG_CAP": "openrouter", "OPENROUTER_API_KEY": "khoa-gia-bai-thu",
          "FLS_OPENROUTER_DU_LIEU_XAC_NHAN": "1"}


@pytest.fixture
def be(tmp_path):
    """Bể A/B trong tmp: cùng 12 ca dựng (đủ để đo ĐƯỜNG ỐNG ma trận)."""
    for c in ("a", "b"):
        (tmp_path / "be" / c).mkdir(parents=True)
        shutil.copy(cav.CA_DUNG, tmp_path / "be" / c / "ca.json")
        shutil.copy(cav.DAP_AN_DUNG, tmp_path / "be" / c / "dap_an.json")
        shutil.copy(cav.META_DUNG, tmp_path / "be" / c / "meta.json")          # WO-379: hình `pm_join` cho cổng chặn
    return tmp_path / "be"


@pytest.fixture
def ra_tmp(tmp_path, monkeypatch):
    monkeypatch.setattr(fe, "TM_VONG", tmp_path / "vong")
    monkeypatch.setattr(fe, "TEP_MT_MD", tmp_path / "vong" / "MA_TRAN_OPENROUTER.md")
    monkeypatch.setattr(fe, "TEP_MT_JSON", tmp_path / "vong" / "MA_TRAN_OPENROUTER.json")
    return tmp_path / "vong"


def _a(**kw):
    d = dict(ung_vien="", tran_usd=2.0, tran_usd_mo_hinh=None, that=False, ghi=False)
    d.update(kw)
    return argparse.Namespace(**d)


def _dung_ncc(goc, tran=5.0, tran_mh=None):
    def f(slug, nk):
        return mh.OpenRouterChat(mh.mo_hinh_openrouter(slug), True, tran_usd=tran, tran_usd_mo_hinh=tran_mh, nhat_ky=nk,
                                 moi_truong=dict(MT_GIA), goc_api=goc, thay_cho="claude-opus-5-5", ngu=lambda s: None)
    return f


def test_AC4_luot_GIA_TRON_ma_tran__3_ung_vien_x_be_A_B__DAT_va_report_MOT_trang(be, ra_tmp, monkeypatch, capsys):
    monkeypatch.setenv(fe.BIEN_BE, str(be))
    assert fe.main(["--ma-tran", "--ung-vien", f"{OPUS},{SONNET},{SOL}", "--ghi"]) == 0
    kq = json.loads((ra_tmp / "MA_TRAN_OPENROUTER.json").read_text(encoding="utf-8"))
    assert kq["che_do"] == "gia" and set(kq["o"]) == {OPUS, SONNET, SOL}
    assert all(set(c) == {"a", "b"} for c in kq["o"].values())                  # 3 × 2 = 6 ô
    for c in kq["o"].values():
        for x in c.values():
            assert x["so_goi"] == 2 and x["mau_so_chinh"] == 12 and x["phai_nguoi_bi_noi"] == 0 and "loi" not in x
    md = (ra_tmp / "MA_TRAN_OPENROUTER.md").read_text(encoding="utf-8")
    assert "**KẾT: ĐẠT**" in md and md.count(f"| `{SOL}` |") == 2 and "GIẢ (máy chủ 127.0.0.1" in md
    assert "THẬT (usage.cost" not in md                     # số máy chủ giả ⛔ mang nhãn THẬT
    assert kq["nhat_ky"]["so_goi"] == 12
    assert not list((GOC / "docs/ITL/06_Agent/nhat_ky").glob("*fleet_ma_tran*"))     # GIẢ ⛔ ghi nhật ký tiền thật


def test_AC4_be_vang__chi_be_dung_KHAI_ro(ra_tmp, monkeypatch):
    monkeypatch.delenv(fe.BIEN_BE, raising=False)
    assert fe.main(["--ma-tran", "--ghi"]) == 0
    md = (ra_tmp / "MA_TRAN_OPENROUTER.md").read_text(encoding="utf-8")
    assert "bể giữ riêng A/B VẮNG" in md and "| `dung` |" in md


def test_AC4_so_nguoc_ban_truoc(be, ra_tmp, monkeypatch):
    monkeypatch.setenv(fe.BIEN_BE, str(be))
    assert fe.main(["--ma-tran", "--ung-vien", OPUS, "--ghi"]) == 0
    assert fe.main(["--ma-tran", "--ung-vien", f"{OPUS},{SONNET}", "--ghi"]) == 0
    md = (ra_tmp / "MA_TRAN_OPENROUTER.md").read_text(encoding="utf-8")
    assert "1.9167 → 1.9167" in md and f"| `{SONNET}` | `a` | MỚI |" in md


def test_AC4_chi_doi_MO_HINH__cham_bang_MA_doc_lap(be):
    """Ô khác nhau CHỈ ở mô hình: luật của SONNET bị phá (nối mọi ca) ⇒ chỉ hàng SONNET đổi; chấm = MÃ ↔ đáp án."""
    be_ds = {c: cav.nap_be(be / c)
             for c in ("a", "b")}
    tt = og.TrangThai(luat_theo_slug={SONNET: {"ung_vien_ghep": _noi_het}})
    with og.may_chu_gia(tt) as (goc, _):
        nk: list = []
        o = fe.chay_ma_tran([OPUS, SONNET], be_ds, _dung_ncc(goc), nk)
    # ⭐ WO-379: cổng MÃ loại ca D·E·F·L3 trước mô hình ⇒ luật phá của SONNET ⛔ còn nối được ca phải-để-người (5 ca bị
    # chặn ở cả hai hàng, Đ3), nhưng VẪN đổi vùng còn lại (nối thêm ca luat_gia_v1 để người) ⇒ CHỈ hàng SONNET đổi.
    assert o[OPUS]["a"]["phai_nguoi_bi_noi"] == o[SONNET]["a"]["phai_nguoi_bi_noi"] == 0
    assert o[OPUS]["a"]["chan"] == o[SONNET]["a"]["chan"] == 5
    assert (o[OPUS]["a"]["so_noi"], o[SONNET]["a"]["so_noi"]) == (6, 7)
    assert fe.ket_ma_tran(o) == (True, [])
    # yêu cầu gửi đi giống nhau trừ `model` (cùng ca · cùng skill · cùng che)
    goi = [y["than"] for y in tt.yeu_cau if not any(m.get("role") == "tool" for m in y["than"]["messages"])]
    assert len({json.dumps({k: v for k, v in g.items() if k != "model"}, sort_keys=True) for g in goi}) == 1


def _noi_het(o: dict) -> dict:
    """Luật PHÁ: như `luat_gia_v1` nhưng ca nào để-người thì NỐI ứng viên đầu (kể cả ca phải-để-người)."""
    ra = gnd.luat_gia_v1(o)
    for k, v in list(ra.items()):
        if k.endswith(".chon") and v == gnd.DE_NGUOI:
            uv = gnd.ung_vien(o, k[len("noi:"):-len(".chon")])
            if uv:
                ra[k] = uv[0]["pm"]
    return ra


def test_AC4_tran_TONG__dung_loi_KE_va_bo_qua_co_ten(be):
    be_ds = {c: cav.nap_be(be / c)
             for c in ("a", "b")}
    with og.may_chu_gia() as (goc, tt):
        o = fe.chay_ma_tran([OPUS, SONNET], be_ds, _dung_ncc(goc, tran=1e-9), [])
    assert o[OPUS]["a"]["loi"].startswith("VuotTran") and "trần TỔNG" in o[OPUS]["a"]["loi"]
    assert "bo_qua" in o[OPUS]["b"] and "bo_qua" in o[SONNET]["a"] and "bo_qua" in o[SONNET]["b"]
    assert len(tt.yeu_cau) == 1                                   # lời 1 lọt (trần chặn lời KẾ — AG2-R1-03), rồi DỪNG


def test_AC4_tran_MO_HINH__chi_dung_mo_hinh_ay(be):
    be_ds = {c: cav.nap_be(be / c)
             for c in ("a", "b")}
    with og.may_chu_gia() as (goc, tt):
        o = fe.chay_ma_tran([OPUS, SONNET], be_ds, _dung_ncc(goc, tran=5.0, tran_mh=1e-9), [])
    assert "trần MÔ HÌNH" in o[OPUS]["a"]["loi"] and "bo_qua" in o[OPUS]["b"]
    assert "trần MÔ HÌNH" in o[SONNET]["a"]["loi"]               # trần riêng áp cho TỪNG mô hình
    assert len(tt.yeu_cau) == 2


def test_AC4_LoiApi_mot_o__o_khac_van_chay(be):
    be_ds = {c: cav.nap_be(be / c)
             for c in ("a", "b")}
    tt = og.TrangThai(loi_lan_toi=[(402, {"error": {"code": 402}})])
    with og.may_chu_gia(tt) as (goc, _):
        o = fe.chay_ma_tran([OPUS, SONNET], be_ds, _dung_ncc(goc), [])
    assert "HẾT CREDIT" in o[OPUS]["a"]["loi"] and "noi_sai" in o[OPUS]["b"] and "noi_sai" in o[SONNET]["b"]


def test_AC4_THAT_thieu_chot__moi_o_DO_co_ten__0_loi_goi(be, ra_tmp, monkeypatch):
    monkeypatch.setenv(fe.BIEN_BE, str(be))
    for k, v in MT_GIA.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv("FLS_OPENROUTER_DU_LIEU_XAC_NHAN")
    with og.may_chu_gia() as (goc, tt):
        assert fe.main_ma_tran(_a(that=True), goc_api=goc) == 1
    assert len(tt.yeu_cau) == 0
    monkeypatch.setenv("FLS_NHA_CUNG_CAP", "google-cloud")
    assert fe.main_ma_tran(_a(that=True)) == 2


def test_AC4_ung_vien_cam__exit_2():
    for s in ("google/gemini-3-pro", "~anthropic/claude-opus-latest", "anthropic/claude-opus-9"):
        assert fe.main(["--ma-tran", "--ung-vien", s]) == 2


def test_AC4_THAT_nhat_ky_tren_MOI_loi_thoat(be, ra_tmp, monkeypatch, tmp_path):
    """`AG3-R1-01`: trả về bình thường · ô lỗi · ngoại lệ CHƯA lường ⇒ đều để lại nhật ký (chuyển hướng tmp bởi conftest)."""
    monkeypatch.setenv(fe.BIEN_BE, str(be))
    for k, v in MT_GIA.items():
        monkeypatch.setenv(k, v)
    tm = tmp_path / "nhat_ky"
    with og.may_chu_gia() as (goc, tt):
        assert fe.main_ma_tran(_a(that=True, ung_vien=OPUS), goc_api=goc) == 0
        assert len(list(tm.glob("*fleet_ma_tran_openrouter.json"))) == 1
        tt.loi_lan_toi = [(429, {"error": {"code": 429}})] * 5
        assert fe.main_ma_tran(_a(that=True, ung_vien=OPUS), goc_api=goc) == 1
        that = fe.chay_ma_tran

        def no_giua(uv, be_ds, dung, nk):
            dung(uv[0], nk).goi({"model": "claude-opus-5-5", "max_tokens": 8, "messages": [{"role": "user", "content": "x"}]})
            raise KeyError("lỗi chưa lường")
        monkeypatch.setattr(fe, "chay_ma_tran", no_giua)
        with pytest.raises(KeyError):
            fe.main_ma_tran(_a(that=True, ung_vien=OPUS), goc_api=goc)
        monkeypatch.setattr(fe, "chay_ma_tran", that)
    tep = sorted(tm.glob("*fleet_ma_tran_openrouter.json"))
    assert len(tep) == 3, tep                          # OR-02: 3 lượt (kể cả cùng giây) ⇒ 3 tệp, ⛔ ghi đè
    d = [json.loads(p.read_text(encoding="utf-8")) for p in tep]
    assert any("KeyError" in (x.get("loi") or "") for x in d)
    for x in d:
        assert "khoa-gia-bai-thu" not in json.dumps(x)


# ── Vòng sửa sau R1 `KQ-369` ─────────────────────────────────────────────────────────────────────────────────────────
def test_OR_R1_04_N5_ma_tran_RONG_va_0_o__DO():
    dat0, ly0 = fe.ket_ma_tran({})
    assert dat0 is False and any("0 ứng viên" in x for x in ly0), ly0      # tên ĐÚNG ca (N5b — hai chốt chồng nhau)
    dat, ly = fe.ket_ma_tran({OPUS: {}, SONNET: {}})
    assert dat is False and any("0 ô" in x for x in ly)


def test_OR_R1_03_API_lo_i_chay_NGUYEN_VAN_khoi_python_trong_BG368_muc_I():
    """Trích khối ```python dưới `## I ·` của BG-368 và chạy NGUYÊN VĂN (tiến trình riêng, cwd = gốc repo)."""
    import re
    import subprocess
    bg = (GOC / "docs/ITL/01_Orchestrator/handoff/BG-368-ban-giao-wo-367.md").read_text(encoding="utf-8")
    muc = bg[bg.index("## I ·"):]
    khoi = re.findall(r"```python\n(.*?)```", muc, re.S)
    assert len(khoi) == 1, len(khoi)
    r = subprocess.run([sys.executable, "-c", khoi[0]], cwd=GOC, capture_output=True, text=True, timeout=300,
                       env={k: v for k, v in __import__("os").environ.items() if k != fe.BIEN_BE})
    assert r.returncode == 0, r.stdout + r.stderr
    assert "KQ §I: ĐẠT · 4 lời" in r.stdout


def test_OR_R1_03_chay_ma_tran_tron__khong_argparse__nhat_ky_THAT(be, monkeypatch, tmp_path):
    for k, v in MT_GIA.items():
        monkeypatch.setenv(k, v)
    with og.may_chu_gia() as (goc, tt):
        kq = fe.chay_ma_tran_tron([OPUS], be, that=True, tran_usd=1.0, goc_api=goc)
    assert fe.ket_ma_tran(kq["o"])[0] and kq["tep_nhat_ky"] is not None and kq["tep_nhat_ky"].parent == tmp_path / "nhat_ky"
    assert set(kq["o"][OPUS]) == {"a", "b"} and len(tt.yeu_cau) == 4


def test_OR_R1_05_ung_vien_0_ZDR__UngVienSai_0_byte_va_CLI_exit_2(be):
    with og.may_chu_gia() as (_, tt):
        with pytest.raises(fe.UngVienSai, match="0 điểm cuối ZDR"):
            fe.chay_ma_tran_tron(["anthropic/claude-fable-5.2"], be)
    assert len(tt.yeu_cau) == 0
    assert fe.main(["--ma-tran", "--ung-vien", f"{OPUS},anthropic/claude-fable-5.2"]) == 2


# ── Vòng sửa sau R2 `KQ-370` ─────────────────────────────────────────────────────────────────────────────────────────
def test_OR_R2_02_M8_report_JSON_qua_ghi__dung_tap_khoa_khong_lo_duong_nhat_ky(ra_tmp, monkeypatch):
    monkeypatch.delenv(fe.BIEN_BE, raising=False)
    assert fe.main(["--ma-tran", "--ghi"]) == 0
    d = json.loads((ra_tmp / "MA_TRAN_OPENROUTER.json").read_text(encoding="utf-8"))
    assert set(d) == {"ngay", "che_do", "be", "checksum_prompt", "tran_usd", "tran_usd_mo_hinh", "o", "nhat_ky"}


def test_OR_R2_02_M12_dung_ncc_ma_tran__tran_MO_HINH_mac_dinh_BANG_tran_tong():
    with og.may_chu_gia() as (goc, _):
        a = fe.dung_ncc_ma_tran(1.5, None, dict(MT_GIA), goc)(OPUS, [])
        b = fe.dung_ncc_ma_tran(1.5, 0.4, dict(MT_GIA), goc)(OPUS, [])
    assert (a.tran_usd, a.tran_usd_mo_hinh) == (1.5, 1.5) and b.tran_usd_mo_hinh == 0.4
