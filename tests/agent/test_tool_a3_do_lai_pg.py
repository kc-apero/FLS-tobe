# -*- coding: utf-8 -*-
"""`WO-449` 4A3 · A3-07 — `tools/a3_do_lai.py`: dựng ca đo từ KHO (quyết định của người + tệp đề xuất + L1 của lô), đo lại rule `DA_DUYET`, HẠ rule sai (bản ghi mới).

⭐ Kho TEST chỉ-thêm, dùng chung giữa các bài ⇒ mỗi bài dùng mã rule · kỳ · khoá ghép BỊA DUY NHẤT và chỉ soi rule của CHÍNH bài. Mọi giá trị bịa.
⭐ `ghi=False` (mặc định) ⛔ ghi gì; `ghi=True` đòi `FLS_CHO_GHI_THAT=1` ở CLI (hàm `chay` nhận kết nối đã mở — cổng ở CLI).
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

import psycopg
import pytest

from fls.agent import a3_luat as A
from fls.agent import hop_dong_4a as H
from fls.db.kho import dsn_test
from fls.repo import lo_repo as L
from fls.repo import luat_repo as LR

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC))
from tools import a3_do_lai as T  # noqa: E402

KHOA = hashlib.sha256(b"FLS-KT-v1|" + b"khoa-bia-0001").digest()


@pytest.fixture()
def c():
    with psycopg.connect(dsn_test(), autocommit=True) as x:
        yield x


def _ma() -> str:
    return "T-" + uuid.uuid4().hex[:10]


def _ky() -> str:
    n = uuid.uuid4().int
    return f"{3000 + n % 7000}{(n // 7000) % 12 + 1:02d}"


def _luat(ma, dk, nhan="HD-A | Bia", khoi="hd", **sua):
    r = {"ma": ma, "phien_ban": 1, "khoi": khoi, "dieu_kien": [{"dac_trung": a, "gia_tri": b} for a, b in dk], "nhan": nhan,
         "ho_tro_hoc": 12, "khop_hoc": 12, "ho_tro_giu": 3, "khop_giu": 3, "ho_tro_them": 0, "khop_them": 0, "ket": "DU_DIEU_KIEN",
         "trang_thai": "DE_XUAT", "nguon": "KT1", "nguoi_duyet": None, "luc": None}
    r.update(sua)
    return r


def _csv(cot, dong) -> bytes:
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(cot)
    w.writerows(dong)
    return f.getvalue().encode("utf-8")


COT_L1 = ["khoa_ghep", "Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản", "Mã TK"]


def _l1(kg, dg="THANH TOAN GOOGLE ADS", ngay="05"):
    return [kg, f"3010-05-{ngay}", "FTBIA" + kg, dg, "VND", "0", "5000000", "R | ZZ99_Bank Bia", "ZZ99"]


def _dx(kg, khoi="hd", gt="HD-A | Bia"):
    return [kg, khoi, gt, "MODEL", "", "TB", "x", "0"]


def _dung_lo(c, ky, l1_rows, dx_rows, with_l1=True):
    lo = L.tao_lo(c, ky, actor="job-gia")
    kd = f"{ky[:4]}-{ky[4:]}"
    L.them_tep(c, lo, "ra", H.TEP_RA["de_xuat"].format(ky=kd), _csv(H.COT_DE_XUAT, dx_rows), actor="job-gia")
    if with_l1:
        L.them_tep(c, lo, "ra", H.TEP_RA["l1"].format(ky=kd), _csv(COT_L1, l1_rows), actor="job-gia")
    return lo


def _quyet(c, ky, lo, q):
    LR.ghi_quyet(c, ky, q, actor="ke.toan", lo_id=lo)


def _q(kg, quyet, cuoi=None, khoi="hd", de_xuat="HD-A | Bia"):
    return {"khoa_ghep": kg, "khoi": khoi, "quyet": quyet, "gia_tri_cuoi": cuoi, "de_xuat": de_xuat, "nguon": "MODEL", "ma_luat": ""}


def _trang_thai(c, ma):
    return next(x for x in LR.doc_luat(c) if x["ma"] == ma)


def _kich_ban(c):
    """Rule `dung` (không dòng nào sai) · rule `sai` (1/3 người sửa) · cả hai DA_DUYET. 3 dòng khớp `GOOGLE` + 1 dòng khác."""
    ky = _ky()
    dung, sai = _ma(), _ma()
    LR.luu_luat(c, [_luat(dung, [("token", "GOOGLE"), ("chieu", "CO")]), _luat(sai, [("token", "ADS")], nhan="HD-A | Bia")], actor="a3.nap")
    LR.duyet(c, dung, "ke.toan")
    LR.duyet(c, sai, "ke.toan")
    kg = [f"kg{uuid.uuid4().hex[:6]}" for _ in range(3)]
    l1 = [_l1(kg[0]), _l1(kg[1]), _l1(kg[2])]
    lo = _dung_lo(c, ky, l1, [_dx(k) for k in kg])
    return ky, lo, kg, dung, sai


def test_dung_ca_nhan_sua_bo_thanh_dung_va_sai(c):
    ky, lo, kg, dung, sai = _kich_ban(c)
    _quyet(c, ky, lo, [_q(kg[0], "NHAN", "HD-A | Bia"), _q(kg[1], "SUA", "HD-B | Bia"), _q(kg[2], "BO", None)])
    cas, info = T.dung_ca(c, lo)
    by = {x["khoa_ghep"]: x for x in cas}
    assert info["ky"] == ky and info["so_quyet"] == 3 and len(cas) == 3
    assert (by[kg[0]]["dung"], by[kg[0]]["sai"]) == ("HD-A | Bia", [])
    assert (by[kg[1]]["dung"], by[kg[1]]["sai"]) == ("HD-B | Bia", [])
    assert (by[kg[2]]["dung"], by[kg[2]]["sai"]) == (None, ["HD-A | Bia"])                 # Bỏ ⇒ nhãn đề xuất BIẾT là sai
    assert by[kg[0]]["dong"]["Diễn giải"] == "THANH TOAN GOOGLE ADS" and by[kg[0]]["dong"]["Mã TK"] == "ZZ99"


def test_dung_ca_bo_qua_khoi_ngoai_7_va_dem_cac_ca_khong_dung_duoc(c):
    ky, lo, kg, dung, sai = _kich_ban(c)
    _quyet(c, ky, lo, [_q(kg[0], "NHAN", "HD-A | Bia"), _q("kg-khong-co-trong-l1", "BO", None)])
    LR.ghi_quyet(c, ky, [{"khoa_ghep": kg[1], "khoi": "ghep_pm", "quyet": "BO", "gia_tri_cuoi": None, "de_xuat": "PM1", "nguon": "RULE", "ma_luat": "R3.1"}],
                 actor="ke.toan", lo_id=lo)
    cas, info = T.dung_ca(c, lo)
    assert [x["khoa_ghep"] for x in cas] == [kg[0]]
    assert info["so_quyet"] == 3 and info["bo_khoi_ngoai_7"] == 1 and info["khong_co_trong_de_xuat"] == 1 and info["khong_co_dong_l1"] == 0


def test_do_lai_ha_rule_sai_giu_rule_dung_va_khong_ghi_khi_chua_cho_ghi(c):
    ky, lo, kg, dung, sai = _kich_ban(c)
    _quyet(c, ky, lo, [_q(kg[0], "NHAN", "HD-A | Bia"), _q(kg[1], "SUA", "HD-B | Bia"), _q(kg[2], "NHAN", "HD-A | Bia")])
    kq = T.chay(c, lo, KHOA, ghi=False)
    r = {x["ma"]: x for x in kq["theo_luat"]}
    assert (r[dung]["ho_tro"], r[dung]["sai"], r[dung]["ket"]) == (3, 1, "HA")            # `dung` đặt theo kịch bản; rule GOOGLE+CO khớp cả 3, 1 bị sửa
    assert {h["ma"] for h in kq["ha"]} >= {dung, sai}
    assert _trang_thai(c, dung)["trang_thai"] == "DA_DUYET" and kq["da_ghi"] is False       # ghi=False ⇒ ⛔ ghi
    assert kq["ket"] == "CO_HA"


def test_do_lai_ghi_ha_rule_ve_DE_XUAT_ly_do_chi_co_so_o_va_ky_actor_a3_do_lai(c):
    ky, lo, kg, dung, sai = _kich_ban(c)
    _quyet(c, ky, lo, [_q(kg[0], "NHAN", "HD-A | Bia"), _q(kg[1], "SUA", "HD-B | Bia"), _q(kg[2], "NHAN", "HD-A | Bia")])
    kq = T.chay(c, lo, KHOA, ghi=True)
    assert kq["da_ghi"] is True and kq["so_ha"] >= 2
    for ma in (dung, sai):
        x = _trang_thai(c, ma)
        assert x["trang_thai"] == "DE_XUAT" and x["nguoi_duyet"] is None and x["ghi_boi"] == "a3.do_lai"
        assert ky in x["ly_do_ha"] and "1/3" in x["ly_do_ha"] and "HD-B" not in x["ly_do_ha"] and "ZZ99" not in x["ly_do_ha"]


def test_rule_dung_het_khong_bi_ha(c):
    ky = _ky()
    ma = _ma()
    LR.luu_luat(c, [_luat(ma, [("token", "GOOGLE")])], actor="a3.nap")
    LR.duyet(c, ma, "ke.toan")
    kg = [f"kg{uuid.uuid4().hex[:6]}" for _ in range(2)]
    lo = _dung_lo(c, ky, [_l1(k) for k in kg], [_dx(k) for k in kg])
    _quyet(c, ky, lo, [_q(k, "NHAN", "HD-A | Bia") for k in kg])
    kq = T.chay(c, lo, KHOA, ghi=True)
    x = next(r for r in kq["theo_luat"] if r["ma"] == ma)
    assert (x["ho_tro"], x["khop"], x["sai"], x["ket"]) == (2, 2, 0, "DUNG")
    assert _trang_thai(c, ma)["trang_thai"] == "DA_DUYET"


def test_audit_false_loai_dong_nen_rule_khong_bi_ha(c):
    ky = _ky()
    ma = _ma()
    LR.luu_luat(c, [_luat(ma, [("token", "GOOGLE")])], actor="a3.nap")
    LR.duyet(c, ma, "ke.toan")
    kg = [f"kg{uuid.uuid4().hex[:6]}" for _ in range(2)]
    lo = _dung_lo(c, ky, [_l1(k) for k in kg], [_dx(k) for k in kg])
    _quyet(c, ky, lo, [_q(kg[0], "NHAN", "HD-A | Bia"), _q(kg[1], "SUA", "HD-B | Bia")])
    kq = T.chay(c, lo, KHOA, ghi=True, audit_false={kg[1]})
    x = next(r for r in kq["theo_luat"] if r["ma"] == ma)
    assert (x["ho_tro"], x["sai"], x["ket"]) == (1, 0, "DUNG") and kq["dem"]["loai_audit_false"] == 1 and kq["dem"]["audit_da_nap"] is True
    assert _trang_thai(c, ma)["trang_thai"] == "DA_DUYET"


def test_lo_chua_co_quyet_dinh_nao_la_KHONG_DO_DUOC_khong_phai_dat(c):
    ky = _ky()
    lo = _dung_lo(c, ky, [_l1("kg1")], [_dx("kg1")])
    kq = T.chay(c, lo, KHOA, ghi=True)
    assert kq["ket"] == "KHONG_DO_DUOC" and kq["dem"]["ca_vao"] == 0 and kq["so_ha"] == 0 and kq["da_ghi"] is False


def test_lo_chua_co_tep_de_xuat_la_loi_co_ten(c):
    lo = L.tao_lo(c, _ky(), actor="ke.toan")
    with pytest.raises(T.LoiDoLai, match="DE_XUAT"):
        T.chay(c, lo, KHOA)


def test_lo_chua_co_tep_l1_la_loi_co_ten_khong_do_mu(c):
    ky = _ky()
    lo = _dung_lo(c, ky, [], [_dx("kg1")], with_l1=False)
    _quyet(c, ky, lo, [_q("kg1", "NHAN", "HD-A | Bia")])
    with pytest.raises(T.LoiDoLai, match="L1"):
        T.chay(c, lo, KHOA)


def test_lo_la_loi_co_ten(c):
    with pytest.raises(T.LoiDoLai, match="lô"):
        T.chay(c, 999999999, KHOA)


def test_bao_chu_chi_mang_ma_so_dem_khong_gia_tri(c):
    ky, lo, kg, dung, sai = _kich_ban(c)
    _quyet(c, ky, lo, [_q(kg[0], "NHAN", "HD-A | Bia"), _q(kg[1], "SUA", "HD-B-RIENG-TU | Bia"), _q(kg[2], "NHAN", "HD-A | Bia")])
    van = T.bao_chu(T.chay(c, lo, KHOA))
    assert dung in van and f"kỳ {ky}" in van and "HA" in van
    for cam in ("HD-B-RIENG-TU", "ZZ99", "FTBIA", "THANH TOAN", "HD-A | Bia"):
        assert cam not in van, cam


# ── CLI ──
def _cli(*a, env=None):
    e = {**os.environ, **(env or {})}
    return subprocess.run([sys.executable, str(GOC / "tools" / "a3_do_lai.py"), *a], capture_output=True, text=True, env=e, cwd=GOC)


def test_cli_ghi_thieu_FLS_CHO_GHI_THAT_exit_2():
    r = _cli("--lo", "1", "--ghi", env={"FLS_CHO_GHI_THAT": "", T.A.BIEN_KHOA_BAM: KHOA.hex()})
    assert r.returncode == 2 and "FLS_CHO_GHI_THAT" in r.stderr


def test_cli_thieu_khoa_bam_exit_2_khong_in_gia_tri_khoa():
    r = _cli("--lo", "1", env={T.A.BIEN_KHOA_BAM: ""})
    assert r.returncode == 2 and T.A.BIEN_KHOA_BAM in r.stderr


def test_cli_audit_false_doc_tep_json_danh_sach_khoa_ghep(tmp_path):
    p = tmp_path / "audit.json"
    p.write_text(json.dumps(["k1", "k2", "k1"]), encoding="utf-8")
    assert T.doc_audit_false(p) == {"k1", "k2"}
    p.write_text(json.dumps({"k": "x"}), encoding="utf-8")
    with pytest.raises(T.LoiDoLai, match="audit"):
        T.doc_audit_false(p)
    p.write_text("không phải json", encoding="utf-8")
    with pytest.raises(T.LoiDoLai, match="audit"):
        T.doc_audit_false(p)
