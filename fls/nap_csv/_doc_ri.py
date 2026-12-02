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

LUOC_DO = _rt.LUOC_DO
SO_HANG_TIM_TIEU_DE = _rt.SO_HANG_TIM_TIEU_DE
chuan_so = _rt.chuan_so
chuan_ten = _rt.chuan_ten
la_cot_cam = _rt.la_cot_cam
nhan_ho = _rt.nhan_ho
phan_cach = _rt._phan_cach          # dò dấu phân cách y như `ri_thang.doc_tep`
phan_tich_ngay = _rt.phan_tich_ngay
suy_dang_so = _rt.suy_dang_so       # dạng số US/VN THEO CỘT (lỗi đo thật #3, 02/12)
