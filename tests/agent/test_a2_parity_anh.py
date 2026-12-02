# -*- coding: utf-8 -*-
"""WO-449 làn 4A2 mục 2 — PARITY: L1 dựng từ RI ⇔ L1 AS-IS (ảnh 23/11) từng ô, mọi ô lệch thuộc danh sách "khác AS-IS" CÓ TÊN.

Ảnh có trong repo (⛔ đọc sổ ADJUSTED sống):
  · `l1_canon_song_20261123.json`  — dòng giao dịch (`ref_tho` · `cur` · `tien`) + L1 AS-IS ở 7 vị trí H·S·T·Y·AB·AC·AD
  · `pm_join_song_20261123.json`  — PM_Unpivot chiếu 8 cột: `ref_tho` · `slip` · `line` · `tien` · `cur` · `status` · `hd` · `cdt1`

⛔⛔ GIỚI HẠN CỦA ẢNH (Đ4 — mỗi số nói nó đếm gì): ảnh PM ⛔ mang `Loại giao dịch` · PE/PI · payee ⇒ chỉ 2/7 ô
`Classifying` đo được ô-theo-ô: **S** (HD) và **T** (CDT1). `H · Y · AB · AC · AD` ⛔ ĐO ĐƯỢC trên ảnh — ghi `KHONG_DO_DUOC_TREN_ANH`
(⛔ xanh giả) cho tới khi có ảnh PM/PE/PI đủ cột. `Diễn giải` · ngày · PS Nợ/Có tách ⛔ có trong ảnh ⇒ RI dựng với ngày HẰNG
(`sắp ổn định` giữ nguyên thứ tự L1) và `PS Có` = `tien`.

⛔ Ảnh chứa Số CT/ref THẬT: bài chỉ ĐỌC ảnh trong bộ nhớ, ⛔ in · ⛔ chép giá trị ra repo/BG.
"""
from __future__ import annotations

import json
import pathlib
from collections import Counter

import pytest

from fls.agent import a2_itl_raw as a2
from fls.agent import hop_dong_4a as hd
from fls.canon.o_loi import la_o_loi
from tests.agent import a2_gia as g

GOC = pathlib.Path(__file__).resolve().parents[2]
ANH_L1 = GOC / "tests/fixture/l1_canon_song_20261123.json"
ANH_PM = GOC / "tests/fixture/pm_join_song_20261123.json"

#: `mong` khai TRƯỚC khi đối chiếu bài (Đ5) — đo lượt 02/12 trên ảnh 23/11, rồi khai. Đổi ảnh/luật ⇒ ĐỎ, buộc ghi lại bản khai.
MONG_COT_L1 = ["ref_tho", "cur", "tien", "khoa_ghep", "canon_pos_7", "canon_pos_18", "canon_pos_19", "canon_pos_24", "canon_pos_27",
               "canon_pos_28", "canon_pos_29"]
MONG_COT_PM = ["ref_tho", "slip", "line", "tien", "cur", "status", "hd", "cdt1"]
MONG_SO_DONG = 12601
MONG_HINH_DONG = {"A": 2438, "B": 30, "C": 404, "D": 27, "E": 201, "F": 438}      # dòng bank theo hình (pm_join.xep_ca_lat)
MONG_KHAC = {                                                                      # ô S/T lệch AS-IS, theo TÊN
    "A2-02:HINH-F": 410, "A2-02:HINH-E": 190, "A2-02:HINH-D": 27, "A2-03:B-NHIEU-HD": 14,
    "A2-02:CANON-REF": 1, "A2-02_AS_IS_TRUOT": 5,
}
MONG_KHOP = 11954                                                                   # dòng có S ∧ T trùng AS-IS
KHONG_DO_DUOC_TREN_ANH = {"H": "canon_pos_7", "Y": "canon_pos_24", "AB": "canon_pos_27", "AC": "canon_pos_28", "AD": "canon_pos_29"}
TEN_KHAC_HOP_LE = set(a2.KHAC_AS_IS) | set(hd.MA_KHAC_AS_IS) | {"A2-02:CANON-REF"}


def _cu(v):
    return v.get("chu") if isinstance(v, dict) else v


@pytest.fixture(scope="module")
def tu_anh():
    l1 = json.loads(ANH_L1.read_text(encoding="utf-8"))
    pm = json.loads(ANH_PM.read_text(encoding="utf-8"))
    assert l1["cot"] == MONG_COT_L1 and pm["cot"] == MONG_COT_PM, "ảnh đổi hình ⇒ bản khai mong cũ"
    bank = [g.tien(_cu(x["ref_tho"]) or "", co=_cu(x["tien"]), cur=_cu(x["cur"]) or "", ngay="2026-09-01") for x in l1["dong"]]
    pms = [g.pm(_cu(x["line"]) or "", _cu(x["ref_tho"]) or "", _cu(x["tien"]), slip=_cu(x["slip"]), cur=_cu(x["cur"]) or "",
                hdc=_cu(x["hd"]) or "", cdt1=_cu(x["cdt1"]) or "", status=_cu(x["status"]) or "", loai="", pn="") for x in pm["dong"]]
    kq = a2.dung_itl_raw(g.ri(bank=bank, p100=pms), g.MM, "2026-09")
    return l1, pm, kq


def _phan_loai(l1, pm, kq):
    cho = {}
    for x in kq["hang_cho"]:
        cho.setdefault(x["khoa_ghep"], x["ly_do"])
    ten_ly = {"HINH_F": "A2-02:HINH-F", "HINH_E": "A2-02:HINH-E", "HINH_D": "A2-02:HINH-D", "B_NHIEU_HD": "A2-03:B-NHIEU-HD"}
    pm_ref = {}
    for x in pm["dong"]:
        pm_ref.setdefault(a2.canon_ref(_cu(x["ref_tho"])), []).append((_cu(x["ref_tho"]) or "").strip().lower())
    dem = Counter()
    for img, h in zip(l1["dong"], kq["l1"]):
        s_a, t_a = _cu(img["canon_pos_18"]), _cu(img["canon_pos_19"])
        khop = lambda mine, a: (mine is None) if (a is None or la_o_loi(a)) else (mine == a)  # noqa: E731
        if khop(h["S"], s_a) and khop(h["T"], t_a):
            dem["KHOP"] += 1
        elif h["khoa_ghep"] in cho:
            dem[ten_ly[cho[h["khoa_ghep"]]]] += 1
        elif h["N"] is not None:
            raw = (_cu(img["ref_tho"]) or "").strip().lower()
            dem["A2-02:CANON-REF" if raw not in pm_ref.get(a2.canon_ref(raw), []) else "A2-02_AS_IS_TRUOT"] += 1
        else:
            dem["KHONG-GIAI-THICH"] += 1
    return dem


def test_parity_mau_so_va_hinh_ghep_dung_mong(tu_anh):
    l1, pm, kq = tu_anh
    assert len(kq["l1"]) == len(l1["dong"]) == MONG_SO_DONG                    # mẫu số ≠ 0 (Đ3)
    assert kq["dem"]["dong_theo_hinh"] == MONG_HINH_DONG
    assert sum(kq["dem"]["dong_theo_hinh"].values()) + kq["dem"]["khong_co_ma"] + kq["dem"]["khong_thay_ma_pm"] == MONG_SO_DONG


def test_parity_L1_S_T_moi_o_lech_AS_IS_deu_co_ten(tu_anh):
    dem = _phan_loai(*tu_anh)
    assert dem["KHONG-GIAI-THICH"] == 0, dict(dem)                              # ⇒ ô lệch ⛔ thuộc danh sách có tên = ĐỎ
    assert dem["KHOP"] == MONG_KHOP
    assert {k: v for k, v in dem.items() if k != "KHOP"} == MONG_KHAC
    assert set(MONG_KHAC) <= TEN_KHAC_HOP_LE
    assert sum(dem.values()) == MONG_SO_DONG


def test_parity_phan_khop_khong_rong_co_dong_ghep_that(tu_anh):
    l1, _pm, kq = tu_anh
    ghep_co_gia_tri = sum(1 for img, h in zip(l1["dong"], kq["l1"])
                          if h["N"] is not None and _cu(img["canon_pos_18"]) not in (None,) and not la_o_loi(_cu(img["canon_pos_18"]))
                          and h["S"] == _cu(img["canon_pos_18"]))
    assert ghep_co_gia_tri == 2758                                              # phép so xanh trên tập KHÔNG rỗng (Đ3)


def test_parity_cot_ngoai_S_T_khai_KHONG_DO_DUOC_ro_rang(tu_anh):
    l1, _pm, kq = tu_anh
    for c, pos in KHONG_DO_DUOC_TREN_ANH.items():
        co_gia_tri_o_as_is = sum(1 for img in l1["dong"] if _cu(img[pos]) and not la_o_loi(_cu(img[pos])))
        assert co_gia_tri_o_as_is > 0, f"{c}: ảnh AS-IS ⛔ có ô giá trị — khoảng trống ⛔ có thật"
        assert all(h[c] is None for h in kq["l1"]), c        # RI dựng từ ảnh ⛔ có cột nguồn ⇒ ⛔ có gì để so (⛔ xanh giả)


def test_parity_AK_AL_cua_L1_dung_cong_thuc_AS_IS(tu_anh):
    _l1, _pm, kq = tu_anh
    assert [h["AL"] for h in kq["l1"][:3]] == ["1", "2", "3"]                  # `AL` = ROW()−ROW(AG5)+1 khi AG ≠ rỗng
    assert len(kq["l1"]) == MONG_SO_DONG and all(h["AG"] == g.LE for h in kq["l1"])
