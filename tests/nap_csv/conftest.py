# -*- coding: utf-8 -*-
"""`tests/nap_csv/` đọc công cụ ở `tools/` (`ri_thang` · `sinh_lo_gia` · `sinh_csv_mau` · `quet_pii_repo`) — cùng khuôn
`tests/agent/conftest.py`: thêm `tools/` vào đường tìm module. (Gốc repo đã có sẵn: `tests/__init__.py` ⇒ pytest chèn nó.)"""
from __future__ import annotations

import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "tools"))
