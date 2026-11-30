# -*- coding: utf-8 -*-
"""Nguồn GIẢ cho `WO-375` — bản thô CÙNG hình `dung_bo_thang.doc_nguon_song` (⛔ dữ liệu thật, ⛔ mạng).

Hai tháng:
  · `2025-03` ĐỦ BA nguồn — 4 dòng RI ↔ 4 dòng sổ ↔ 4 giao dịch CCR · 31 cột ngày DIF số.
      dòng 0: ref có ở PM (1 lệnh chi) ⇒ engine FLS nối ⇒ dự đoán hd/cdt1 = của PM; sổ Final = như thế ⇒ KHOP.
      dòng 1: ref ⛔ có ở PM; Classifying `Need to manual input` ⇒ máy ⛔ trả lời; sổ Final = chữ NGƯỜI gõ.
      dòng 2: Classifying pay_type = giá trị ⇒ dự đoán = nó; sổ Final pay_type KHÁC ⇒ LECH.
      dòng 3: Classifying `#N/A` ⇒ ô lỗi ở RI.
  · `2025-04` có RI + sổ + giao dịch CCR nhưng 0 cột ngày DIF số ⇒ THIẾU có tên, ⛔ dựng.
Chữ NGƯỜI có tiền tố `TAYNGUOI-` — bài AC-4/AC-5 dò chính tiền tố ấy trong yêu cầu mô hình / report / bản khai.
"""
from __future__ import annotations

import copy
import datetime as dt
from typing import Any

import dung_bo_thang as dbt
from fls.adapters.pm_join import PM_TIEU_DE_MONG_DOI

EPOCH = dt.date(1899, 12, 30)


def sr(y: int, m: int, d: int) -> int:
    return (dt.date(y, m, d) - EPOCH).days


#: (tháng, ngày, Số CT, PS Nợ, cls{khối: ô}, Final sổ{khối: ô})
DONG = [
    ((2025, 3), 3, "FT25001", 1500000, {"pay_type": "Need to manual input", "hd": "Need to manual input"},
     {"hd": "HD-PM-01", "cdt1": "CDT-PM-01", "pay_type": "TAYNGUOI-loai_01"}),
    ((2025, 3), 4, "FT25002", 2500000, {"pay_type": "Need to manual input"},
     {"hd": "TAYNGUOI-hd_02", "pay_type": "TAYNGUOI-loai_02", "id_payee": "TAYNGUOI-payee_02"}),
    ((2025, 3), 5, "FT25003", 3500000, {"pay_type": "Chuyen khoan noi bo"},
     {"pay_type": "TAYNGUOI-loai_03", "invoice": "TAYNGUOI-hoa_don_03"}),
    ((2025, 3), 6, "FT25004", 4500000, {"pay_type": "#N/A"}, {"pay_type": "TAYNGUOI-loai_04"}),
    ((2025, 4), 2, "FT25005", 5500000, {}, {"hd": "TAYNGUOI-hd_05"}),
]


def nguon_gia(ngay_doc: str = "2025-11-30") -> dict[str, Any]:
    td_l1 = [""] * 30
    for i, t in dbt.L1_TEN.items():
        td_l1[i] = t
    ab, dad = [], []
    so_ab, so_dg, so_rat = [], [], []
    bt_a, bt_cg = [], []
    for (y, m), d, so_ct, no, cls, fin in DONG:
        h = [None] * 30
        h[0], h[1], h[3], h[4], h[5], h[6] = sr(y, m, d), so_ct, "VND", no, None, "1121"
        h[13] = "#N/A" if so_ct != "FT25001" else "PML-01"
        for k, v in cls.items():
            h[dbt.L1_VT_KHOI[k]] = v
        ab.append(h[:2])
        dad.append(h[3:30])
        so_ab.append([h[0], so_ct])
        so_dg.append(["VND", no, None, "1121"])
        rat = [None] * 29
        for k, v in fin.items():
            rat[dbt.SO_VT_FINAL[k]] = v
            rat[dbt.SO_VT_FINAL[k] - 3] = "Classifying-SO"      # Classifying của SỔ ⛔ được vào bộ
        so_rat.append(rat)
        bt_a.append([h[0]])
        bt_cg.append(["VND", no, None, so_ct, "R | NH"])
    ab.append([])                                               # hàng đệm cuối lưới
    dad.append([])
    h7 = ["Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản"] + [""] * 39
    h8 = [""] * 46
    for j, k in enumerate(dbt.KHOI):
        h7[17 + 1 + 4 * j] = dbt.TEN_KHOI[k]
        for p, ten in enumerate(("Classifying", "Manual input", "MID", "Final")):
            h8[17 + 1 + 4 * j + p] = ten
    td_pm = [""] * 29
    for i, t in PM_TIEU_DE_MONG_DOI.items():
        td_pm[i] = t
    pm = [None] * 29
    pm[8], pm[9], pm[15], pm[16], pm[21], pm[22], pm[24], pm[25] = (
        "VND", 1500000, "PMS-01", "PML-01", "HD-PM-01", "CDT-PM-01", "Paid", "FT25001")
    pm2 = [None] * 29
    pm2[8], pm2[9], pm2[15], pm2[16], pm2[21], pm2[22], pm2[24], pm2[25] = (
        "VND", 5500000, "PMS-05", "PML-05", "HD-PM-05", "CDT-PM-05", "Paid", "FT25005")
    ngay = [sr(2025, 3, 1) + i for i in range(31)] + [sr(2025, 4, 1) + i for i in range(30)] + [sr(2026, 1, 1)]
    dif = [0.5] * 31 + ["#REF!"] * 30 + [0.0]
    td_ccr = list(dbt.CCR_TIEU_DE)
    return {"ngay_doc": ngay_doc, "ten_workbook": {"ri": "gia", "itl_adj": "gia", "ccr": "gia"},
            "l1": {"td": td_l1, "AB": ab, "DAD": dad}, "pm": {"td": td_pm, "values": [pm, pm2]},
            "so": {"td": [h7, h8], "AB": so_ab, "DG": so_dg, "RAT": so_rat},
            "ccr": {"bt": {"td": td_ccr, "A": bt_a, "CG": bt_cg}, "cl": {"td": td_ccr, "A": [], "CG": []},
                    "nhan": [[None], [dbt.NHAN_DIF]], "hang_dif": 2, "ngay": ngay, "dif": dif}}


def sua(th: dict, f) -> dict:
    x = copy.deepcopy(th)
    f(x)
    return x
