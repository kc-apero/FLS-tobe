# -*- coding: utf-8 -*-
"""`WO-449` 4A3 · A3-02 — `tools/nap_luat_kt.py`: nạp 447 rule của `WO-443` (KT1 197 · KT2 90 · KT3 160) ở `DE_XUAT`.

⭐ `mong` khai TRƯỚC (Đ5), đo 02/12 bằng chính ba tệp `ung_vien_kt{1,2,3}.json`; mẫu số ≠ 0 (Đ3).
⭐ Bài PG dùng kho thử; mỗi lần chạy kho thử đã có rule KT từ lần trước (chỉ-thêm ⇒ nạp lại = bỏ qua) nên bài đếm theo `ma` của CHÍNH lô, ⛔ đếm toàn kho.
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import psycopg
import pytest

from fls.agent import hop_dong_4a as H
from fls.db.kho import dsn_test
from fls.repo import luat_repo as LR

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC))
from tools import nap_luat_kt as N  # noqa: E402

MONG_NGUON = {"KT1": 197, "KT2": 90, "KT3": 160}
MONG_KHOI = {"hd": 58, "pay_type": 2, "cdt1": 25, "svc_start": 39, "svc_end": 40, "id_payee": 11, "invoice": 22,
             "plt": 90, "h1000": 160}
MONG_DU_DIEU_KIEN = {"KT1": 50, "KT2": 35, "KT3": 118}


@pytest.fixture(scope="module")
def luat():
    return N.chuyen()


def test_447_rule_chia_197_90_160(luat):
    assert len(luat) == 447
    assert dict(Counter(r["nguon"] for r in luat)) == MONG_NGUON


def test_chia_theo_khoi_dung_mong_va_khoi_nao_cung_khac_rong(luat):
    d = Counter(r["khoi"] for r in luat)
    assert dict(d) == MONG_KHOI and sum(d.values()) == 447 and min(d.values()) > 0
    assert set(d) == set(LR.KHOI_LUAT)                                     # đủ 9 khối, ⛔ thừa ⛔ thiếu


def test_moi_rule_qua_kiem_luat_o_DE_XUAT_phien_ban_1(luat):
    assert [m for r in luat for m in LR.kiem_luat(r)] == []
    assert {r["trang_thai"] for r in luat} == {"DE_XUAT"} and {r["phien_ban"] for r in luat} == {1}
    assert {r["nguoi_duyet"] for r in luat} == {None}
    assert set(H.KHOA_LUAT) <= set(luat[0])


def test_ma_duy_nhat_447(luat):
    assert len({r["ma"] for r in luat}) == 447


def test_so_rule_du_dieu_kien_tinh_lai_tu_so_do_khop_ket_cua_cong_cu_khai_thac(luat):
    """Kho TÍNH LẠI từ số đo (⛔ tin `ket`): 203 rule đủ điều kiện — và con số này TRÙNG nhãn `ket` của từng rule."""
    du = Counter(r["nguon"] for r in luat if LR.du_dieu_kien(r))
    assert dict(du) == MONG_DU_DIEU_KIEN and sum(du.values()) == 203
    assert all(LR.du_dieu_kien(r) == (r["ket"] == "DU_DIEU_KIEN") for r in luat)


def test_dieu_kien_va_nhan_giu_NGUYEN_van_ban_cua_cong_cu_khai_thac(luat):
    """⛔ sửa json KT (GIẢ ĐỊNH 4A3 Q4): điều kiện đi vào kho đúng như báo cáo, chuẩn hoá tên/giá trị là việc lúc KHỚP."""
    goc = {r["ma"]: r for k, kh in ((1, "rule"), (2, "rules"), (3, "ung_vien"))
           for r in json.loads((GOC / f"docs/ITL/02_BA/khai_thac_rule/ung_vien_kt{k}.json").read_text(encoding="utf-8"))[kh]}
    assert len(goc) == 447
    for r in luat:
        g = goc[r["ma"]]
        assert r["dieu_kien"] == g["dieu_kien"] and r["nhan"] == g["nhan"]
        assert (r["ho_tro_hoc"], r["khop_hoc"], r["ho_tro_giu"], r["khop_giu"], r["ho_tro_them"], r["khop_them"]) == \
               tuple(g[k] for k in ("ho_tro_hoc", "khop_hoc", "ho_tro_giu", "khop_giu", "ho_tro_them", "khop_them"))


def test_rule_plt_va_h1000_mang_dich_trong_phu(luat):
    plt = [r for r in luat if r["khoi"] == "plt"]
    h = [r for r in luat if r["khoi"] == "h1000"]
    assert Counter(r["phu"]["dich"] for r in plt) == {"plt_tab": 41, "plt_vendor": 49}
    assert {r["phu"]["dich"] for r in h} == {"loai_h1000_NIS_INT_COM_PIT_hoac_KHAC"} and len(h) == 160


def test_khong_co_gia_tri_ro_ngoai_hat_giong_trong_rule(luat):
    """C-04: mọi `token` trong điều kiện hoặc là `h:<10 hex>` hoặc thuộc hạt giống in rõ được; số TK ⛔ ở dạng rõ."""
    import re
    ro = {x["gia_tri"] for r in luat for x in r["dieu_kien"] if x["dac_trung"] in ("token", "tok", "tu")
          and not x["gia_tri"].startswith("h:")}
    assert ro, "mẫu số: có token rõ (hạt giống) để kiểm"                    # Đ3
    for v in ro:
        assert re.fullmatch(r"[A-Z ]+", v), v
    # băm `h:<10 hex>` có thể gồm ≥ 6 chữ số liền (xác suất thật: đo 02/12 có 9 mã băm như vậy) ⇒ gỡ băm TRƯỚC khi soi dãy số
    sach = [re.sub(r"h:[0-9a-f]{10}", "H", json.dumps(r, ensure_ascii=False)) for r in luat]
    assert sum(1 for r in luat if re.search(r"\d{6,}", json.dumps(r, ensure_ascii=False))) > 0        # Đ3: phép gỡ băm có việc để làm
    assert not any(re.search(r"\d{6,}", x) for x in sach)
    assert all(x["gia_tri"].startswith("h:") for r in luat for x in r["dieu_kien"] if x["dac_trung"] == "tk")


# ── CLI ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def _chay(*a, env=None):
    import os
    e = {**os.environ, **(env or {})}
    return subprocess.run([sys.executable, str(GOC / "tools" / "nap_luat_kt.py"), *a], capture_output=True, text=True, env=e, cwd=GOC)


def test_cli_mac_dinh_chi_do_khong_ghi_kho():
    r = _chay()
    assert r.returncode == 0, r.stderr
    assert "447" in r.stdout and "KT1 197" in r.stdout and "CHỈ ĐO" in r.stdout


def test_cli_ghi_thieu_FLS_CHO_GHI_THAT_tu_choi_exit_2():
    r = _chay("--ghi", "--nguoi-nap", "ke.toan", env={"FLS_CHO_GHI_THAT": ""})
    assert r.returncode == 2 and "FLS_CHO_GHI_THAT" in r.stderr


def test_cli_ghi_thieu_nguoi_nap_exit_2():
    r = _chay("--ghi", env={"FLS_CHO_GHI_THAT": "1"})
    assert r.returncode == 2 and "nguoi-nap" in r.stderr


# ── vào kho ──────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.pg
def test_nap_vao_kho_thu_447_rule_DE_XUAT_roi_nap_lai_bo_qua_het(luat):
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        N.nap(c, luat, nguoi_nap="a3.nap")
        ma = {r["ma"] for r in luat}
        trong_kho = [x for x in LR.doc_luat(c) if x["ma"] in ma]
        assert len(trong_kho) == 447
        assert Counter(x["khoi"] for x in trong_kho) == MONG_KHOI
        assert {x["trang_thai"] for x in trong_kho if x["ghi_boi"] == "a3.nap"} <= {"DE_XUAT"}
        n2 = N.nap(c, luat, nguoi_nap="a3.nap")
        assert n2 == {"moi": 0, "bo_qua": 447}                              # chỉ-thêm: nạp lại KHÔNG thêm bản ghi


# ── 4A3-R1-01 · `bam_kiem` từ ba JSON KT ──────────────────────────────────────────────────────────────────────────
MONG_RULE_BAM = 370      # đếm: rule có ≥ 1 điều kiện `h:` (đo 02/12 trên ba JSON)


def _co_bam(r) -> bool:
    return any(str(x["gia_tri"]).strip().lower().startswith("h:") for x in r["dieu_kien"])


def test_rule_bam_mang_bam_kiem_cua_ba_json_rule_khong_bam_thi_khong(luat):
    co = [r for r in luat if _co_bam(r)]
    assert len(co) == MONG_RULE_BAM                                      # mẫu số ≠ 0 (Đ3)
    assert {r.get("bam_kiem") for r in co} == {"h:d810bc3415"}           # cùng giá trị ở cả KT1 · KT2 · KT3 (KT3 ghi `bam_cheo`)
    assert [r["ma"] for r in luat if not _co_bam(r) and "bam_kiem" in r] == []
    assert all(LR.kiem_luat(r) == [] for r in luat)


def _chep_json(tmp_path, sua):
    import shutil
    for _, tep, _k in N.NGUON:
        shutil.copy(N.THU_MUC / tep, tmp_path / tep)
    for tep, ham in sua.items():
        d = json.loads((tmp_path / tep).read_text(encoding="utf-8"))
        ham(d)
        (tmp_path / tep).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_ba_json_khac_bam_kiem_thi_DO_khi_nap_va_khong_chep_gia_tri(tmp_path):
    tm = _chep_json(tmp_path, {"ung_vien_kt2.json": lambda d: d.update(bam_kiem="h:ffffffffff")})
    with pytest.raises(N.LoiBamKiem) as e:
        N.chuyen(tm)
    assert "2 giá trị khác nhau" in str(e.value) and "h:ffffffffff" not in str(e.value) and "h:d810bc3415" not in str(e.value)


def test_thieu_bam_kiem_o_mot_json_thi_DO_khi_nap(tmp_path):
    tm = _chep_json(tmp_path, {"ung_vien_kt3.json": lambda d: d.pop("bam_cheo")})
    with pytest.raises(N.LoiBamKiem) as e:
        N.chuyen(tm)
    assert "thiếu ở ['KT3']" in str(e.value)


def test_kt3_ghi_bam_cheo_duoc_chuan_hoa_thanh_bam_kiem():
    assert N.doc_bam_kiem({"bam_cheo": "h:0123456789"}) == "h:0123456789" == N.doc_bam_kiem({"bam_kiem": "h:0123456789"})
    assert N.doc_bam_kiem({"bam_cheo": ""}) is None and N.doc_bam_kiem({}) is None and N.doc_bam_kiem({"bam_kiem": 5}) is None


def test_ca_ba_json_deu_thieu_bam_kiem_cung_DO_khong_duoc_coi_la_cung_gia_tri(tmp_path):
    """⛔ `{None}` có đúng 1 phần tử — phép "cùng giá trị" một mình sẽ cho qua khi CẢ BA đều thiếu (Đ3: tập rỗng ≠ khớp)."""
    def bo(d):
        d.pop("bam_kiem", None)
        d.pop("bam_cheo", None)
    tm = _chep_json(tmp_path, {tep: bo for _, tep, _k in N.NGUON})
    with pytest.raises(N.LoiBamKiem) as e:
        N.chuyen(tm)
    assert "thiếu ở ['KT1', 'KT2', 'KT3']" in str(e.value)
