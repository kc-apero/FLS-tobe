# -*- coding: utf-8 -*-
"""Cầu nối tới bộ đọc ngày/số/vân tay của R0 (`tools/ri_thang.py`) — WO-415.

⭐ MỘT chỗ duy nhất trong `fls/nap_csv/` nhập `ri_thang` (⛔ ba nơi, ba đường `sys.path`). `tools/` không phải gói ⇒ chèn đường
   `tools/` MỘT lần ở đây. ⚠ GIẢ ĐỊNH (ghi ở BG-416): ảnh chạy Job/app phải CHỨA thư mục `tools/` — nếu không, đưa
   `phan_tich_ngay` · `suy_thu_tu_ngay` · `chuan_so` · `nhan_ho` về `fls/` (câu hỏi D8 của ISP Step 35) rồi đổi MỘT dòng ở đây.
⛔ Không logic mới ở đây — chỉ tên được dùng lại.
"""
from __future__ import annotations

import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[2] / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

import ri_thang as _rt  # noqa: E402

from fls.agent import hop_dong_4a as _hd  # noqa: E402  (DỮ LIỆU thuần — hợp đồng 4 làn; `fls.nap_csv` ⛔ thuộc hợp đồng tầng của `fls.agent`)

#: ⭐ 4A1 (WO-449): LƯỢC ĐỒ RI của gói `nap_csv` = `hop_dong_4a.RI_*` THEO HỌ (7 họ, A1-01). ⛔ `ri_thang.LUOC_DO` (đường cũ `chay_ri_thang`
#: vẫn đọc nó, 4 họ, 29 cột bank) — tên trùng nhưng KHÁC vật: `ri_thang.LUOC_DO` = cột ĐỌC của đường cũ · `LUOC_DO` ở đây = cột GHI của A1.
HO_4A = _hd.HO_4A
LUOC_DO = {"bank": _hd.RI_TIEN, "cash": _hd.RI_TIEN, "p100": _hd.RI_P100, "pe": _hd.RI_PE, "pi": _hd.RI_PI,
           "h1000": _hd.RI_H1000, "plt": _hd.RI_PLT}
SO_HANG_TIM_TIEU_DE = _rt.SO_HANG_TIM_TIEU_DE
chuan_so = _rt.chuan_so
chuan_so_dang = _rt.chuan_so_dang   # đọc theo dạng ĐÃ DUYỆT (A1-05b), ⛔ mơ hồ
chuan_ten = _rt.chuan_ten
la_cot_cam = _rt.la_cot_cam
nhan_ho = _rt.nhan_ho
phan_cach = _rt._phan_cach          # dò dấu phân cách y như `ri_thang.doc_tep`
phan_tich_ngay = _rt.phan_tich_ngay
suy_dang_so = _rt.suy_dang_so       # dạng số US/VN THEO CỘT (lỗi đo thật #3, 02/12)
