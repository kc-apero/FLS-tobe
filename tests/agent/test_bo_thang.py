# -*- coding: utf-8 -*-
"""`WO-375` AC-1 · AC-2 · AC-5 — `tools/dung_bo_thang.py` trên nguồn GIẢ (⛔ mạng, ⛔ dữ liệu thật).

Mỗi bài khai `mong` bằng SỐ (Đ5); mỗi cổng mới đã được chứng minh ĐỎ bằng đột biến (BG-376 §Đột biến).
"""
from __future__ import annotations

import json
import os
import stat
from pathlib import Path

import pytest

import dung_bo_thang as dbt
from tests.agent.bo_thang_gia import nguon_gia, sr, sua

GOC = Path(__file__).resolve().parents[2]


def _kk(th=None):
    th = th or nguon_gia()
    p = dbt.phan_tach(th)
    return p, dbt.kiem_ke(p, "2025-11")


# ── AC-1 · kiểm kê ─────────────────────────────────────────────────────────
def test_kiem_ke_bang_thang_nguon_dem_hai_chieu():
    p, kk = _kk()
    t = kk["thang"]
    assert sorted(t) == ["2025-03", "2025-04"]
    assert {k: t["2025-03"][k] for k in ("ri", "itl", "itl_o_final", "ccr_gd", "ccr_ngay", "ccr_ngay_dif_so",
                                         "ccr_ngay_trong_dung_sai", "khoa_ri_itl", "khoa_ri_ccr", "ri_thieu_ccr",
                                         "ccr_thua", "du_ba")} == {
        "ri": 4, "itl": 4, "itl_o_final": 9, "ccr_gd": 4, "ccr_ngay": 31, "ccr_ngay_dif_so": 31,
        "ccr_ngay_trong_dung_sai": 31, "khoa_ri_itl": 4, "khoa_ri_ccr": 4, "ri_thieu_ccr": 0, "ccr_thua": 0,
        "du_ba": True}
    assert t["2025-04"]["du_ba"] is False
    assert t["2025-04"]["thieu"] == ["CCR DIF ngày (0 cột ngày SỐ ở `2. CCR`)"]
    assert kk["tong"] == {"ri": 5, "itl": 5, "ghep_ri_itl": 5, "ccr_gd": 5, "pm": 2}
    assert kk["ghep_lech_thang"] == 0
    assert set(kk["_nhan"]) >= {"ri", "itl", "khoa_ri_itl", "khoa_ri_ccr", "ccr_ngay_dif_so"}   # Đ4: mỗi số có nhãn


def test_kiem_ke_thieu_so_va_thieu_ccr_gd_co_ten():
    th = sua(nguon_gia(), lambda x: (x["so"]["AB"].__setitem__(4, []), x["ccr"]["bt"]["A"].__setitem__(4, [])))
    _, kk = _kk(th)
    assert kk["thang"]["2025-04"]["thieu"] == ["ITL đã điều chỉnh", "CCR giao dịch", "CCR DIF ngày (0 cột ngày SỐ ở `2. CCR`)"]


def test_ngay_ccr_cat_o_ngay_song_cuoi():
    """Cột ngày dựng sẵn tới 2026-01 (ô SỐ) — ngày sống cuối = 2025-04-02 ⇒ cột tương lai bị CẮT, ⛔ đếm."""
    p, kk = _kk()
    assert p["ngay_song_cuoi"] == "2025-04-02"
    assert p["ccr_cot_cat"] == 29                      # 28 ngày 03→30/04 + 1 cột 2026-01-01
    assert kk["thang"].get("2026-01") is None


def test_khoa_ri_ccr_no_bang_debit():
    """Đảo Nợ/Có ⇒ ⛔ khớp (chiều Nợ ≡ Debit đo 29/11)."""
    th = sua(nguon_gia(), lambda x: [r.__setitem__(1, None) or r.__setitem__(2, 1) for r in x["ccr"]["bt"]["CG"][:1]])
    _, kk = _kk(th)
    assert (kk["thang"]["2025-03"]["khoa_ri_ccr"], kk["thang"]["2025-03"]["ri_thieu_ccr"]) == (3, 1)


# ── Đ5 · tiêu đề + hàng DIF ─────────────────────────────────────────────────
def test_tieu_de_dung_0_loi():
    assert dbt.kiem_tieu_de(nguon_gia()) == []


@pytest.mark.parametrize("pha,mong", [
    (lambda x: x["l1"]["td"].__setitem__(18, "HD"), "L1 hàng 3 cột S: mong `Budget Code (HDCode)`"),
    (lambda x: x["so"]["td"][1].__setitem__(17 + dbt.SO_VT_FINAL["invoice"], "MID"),
     "sổ hàng 8 cột AT: mong `Final` (khối invoice)"),
    (lambda x: x["ccr"]["bt"]["td"].__setitem__(3, "Credit"), "CCR `Bank Transactions` hàng 2 cột D: mong `Debit`"),
])
def test_tieu_de_lech_do_co_ten(pha, mong):
    assert mong in dbt.kiem_tieu_de(sua(nguon_gia(), pha))


@pytest.mark.parametrize("nhan,n", [([[None], ["x"]], 0), ([[dbt.NHAN_DIF], [dbt.NHAN_DIF]], 2)])
def test_hang_dif_phai_dung_mot(nhan, n):
    with pytest.raises(dbt.LoiBo, match=f"khớp {n} hàng"):
        dbt.tim_hang_dif(nhan)
    assert dbt.tim_hang_dif([[None], [None, " " + dbt.NHAN_DIF + " "]]) == 2


# ── AC-2 / AC-5 · bộ NGOÀI repo ─────────────────────────────────────────────
def test_thu_muc_bo_ngoai_repo(tmp_path):
    with pytest.raises(dbt.LoiBo, match="thiếu"):
        dbt.thu_muc_bo({})
    with pytest.raises(dbt.LoiBo, match="TUYỆT ĐỐI"):
        dbt.thu_muc_bo({dbt.BIEN: "bo"})
    with pytest.raises(dbt.LoiBo, match="TRONG repo"):
        dbt.thu_muc_bo({dbt.BIEN: str(GOC / "docs" / "bo")})
    p = dbt.thu_muc_bo({dbt.BIEN: str(tmp_path / "bo")})
    assert stat.S_IMODE(p.stat().st_mode) == 0o700


def test_bo_dau_vao_chi_ri_dap_an_chi_final():
    p, kk = _kk()
    bo = dbt.dung_bo(p, "2025-03", "2025-11-30", "2025-11")
    assert set(bo) == {"thang", "ngay_dong_bang", "chua_chot", "nguon", "dau_vao", "dap_an", "van_tay"}
    assert set(bo["dap_an"]["itl"][0]) == {"dong", "thang", "khoa", "final"}
    van_dv = json.dumps(bo["dau_vao"], ensure_ascii=False)
    assert "TAYNGUOI-" not in van_dv and "Classifying-SO" not in json.dumps(bo, ensure_ascii=False)
    assert bo["dau_vao"]["khai"] == {"so_dong_ri": 4, "so_dong_pm": 1}
    assert len(bo["van_tay"]["dau_vao"]) == 16 == len(bo["van_tay"]["dap_an"])


@pytest.fixture
def moi_truong(tmp_path, monkeypatch):
    tho = tmp_path / "tho.json"
    tho.write_text(json.dumps(nguon_gia(), ensure_ascii=False), encoding="utf-8")
    bo = tmp_path / "bo"
    khai = tmp_path / "khai" / "KHAI.json"
    monkeypatch.setenv(dbt.BIEN, str(bo))
    return tho, bo, khai


def test_dung_ghi_ngoai_repo_600_va_khai_chi_so_dem(moi_truong, capsys):
    tho, bo, khai = moi_truong
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 0
    tep = sorted(x.name for x in bo.iterdir())
    assert tep == ["2025-03.json"]                       # 2025-04 THIẾU ⇒ ⛔ dựng
    assert stat.S_IMODE((bo / "2025-03.json").stat().st_mode) == 0o600
    k = json.loads(khai.read_text(encoding="utf-8"))
    assert k["bo"]["2025-03"]["so_dong_ri"] == 4 and k["thieu"] == {"2025-04": ["CCR DIF ngày (0 cột ngày SỐ ở `2. CCR`)"]}
    van = khai.read_text(encoding="utf-8")
    for la in ("TAYNGUOI-", "FT2500", "HD-PM-01", "1500000"):           # AC-5: ⛔ giá trị ô trong bản khai
        assert la not in van
    assert "2025-04: ⛔ dựng — thiếu CCR DIF" in capsys.readouterr().out


def test_chay_lai_khong_nhan_doi_va_nguon_doi_do_co_ten(moi_truong, capsys):
    tho, bo, khai = moi_truong
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 0
    t0 = (bo / "2025-03.json").stat().st_mtime_ns
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 0
    assert (bo / "2025-03.json").stat().st_mtime_ns == t0 and len(list(bo.iterdir())) == 1
    assert "vân tay KHÔNG đổi ⇒ ⛔ ghi" in capsys.readouterr().out
    # nguồn sửa SAU đóng băng: một ô Final của sổ đổi
    th = json.loads(tho.read_text(encoding="utf-8"))
    th["so"]["RAT"][1][dbt.SO_VT_FINAL["hd"]] = "TAYNGUOI-hd_02_sua"
    tho.write_text(json.dumps(th, ensure_ascii=False), encoding="utf-8")
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 1
    out = capsys.readouterr().out
    assert "2025-03: vân tay dap_an ĐỔI so với bản khai" in out
    assert (bo / "2025-03.json").stat().st_mtime_ns == t0            # ⛔ ghi đè
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai), "--dong-bang-lai", "2025-03"]) == 0
    assert "ĐÓNG BĂNG LẠI" in capsys.readouterr().out


def test_ky_dang_mo_chua_chot_duoc_dung_lai(moi_truong, capsys):
    tho, bo, khai = moi_truong
    th = json.loads(tho.read_text(encoding="utf-8"))
    th["ngay_doc"] = "2025-03-20"                                     # tháng 2025-03 ĐANG MỞ
    tho.write_text(json.dumps(th, ensure_ascii=False), encoding="utf-8")
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 0
    th["so"]["RAT"][1][dbt.SO_VT_FINAL["hd"]] = "TAYNGUOI-moi"
    tho.write_text(json.dumps(th, ensure_ascii=False), encoding="utf-8")
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 0
    assert json.loads(khai.read_text(encoding="utf-8"))["bo"]["2025-03"]["chua_chot"] is True


def test_kiem_khai_va_bo(moi_truong):
    tho, bo, khai = moi_truong
    assert dbt.kiem(bo, khai) == [f"⛔ có bản khai {khai.name}"]
    dbt.main(["--tu-tep", str(tho), "--khai", str(khai)])
    assert dbt.kiem(bo, khai) == []
    d = json.loads((bo / "2025-03.json").read_text(encoding="utf-8"))
    d["dap_an"]["itl"][0]["final"]["hd"] = "TAYNGUOI-xx"
    (bo / "2025-03.json").write_text(json.dumps(d), encoding="utf-8")
    assert dbt.kiem(bo, khai) == ["2025-03: vân tay tính lại ≠ bản khai"]
    os.remove(bo / "2025-03.json")
    assert dbt.kiem(bo, khai) == [f"2025-03: ⛔ có tệp bộ ở ${dbt.BIEN}"]


def test_thieu_quyen_doc_sheet_exit_2(monkeypatch, tmp_path, capsys):
    for k in ("FLS_SHEETS_TOKEN", "FLS_SHEETS_SA_JSON_TEP", "FLS_GSHEETS_SA_JSON", "FLS_GSHEETS_SA_JSON_B64"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv(dbt.BIEN, str(tmp_path / "bo"))
    assert dbt.main(["--doc-song", "--tho", str(tmp_path / "tho"), "--khai", str(tmp_path / "k.json")]) == 2
    assert "thiếu quyền đọc sheet" in capsys.readouterr().out


def test_ban_khai_repo_neu_co_chi_so_dem():
    """Bản khai THẬT trong repo (nếu đã sinh) ⛔ mang chữ nào giống Số CT (FT + ≥ 8 chữ số) hay tên tab lạ."""
    if not dbt.TEP_KHAI.exists():
        pytest.skip("chưa sinh bản khai thật")
    import re
    van = dbt.TEP_KHAI.read_text(encoding="utf-8")
    assert not re.search(r"FT\d{8,}", van)
    d = json.loads(van)
    for m, c in d["bo"].items():
        assert set(c) == {"so_dong_ri", "so_dong_pm", "so_dong_itl", "so_o_final", "so_gd_ccr", "so_ngay_ccr",
                          "van_tay_dau_vao", "van_tay_dap_an", "ngay_dong_bang", "chua_chot"}, m


def test_sr_epoch():
    assert sr(1899, 12, 31) == 1
