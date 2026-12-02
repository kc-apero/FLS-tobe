# -*- coding: utf-8 -*-
"""Nạp `tools/khai_thac_rule/kt1_bank_pm_mo_coi.py` theo ĐƯỜNG DẪN (⛔ `tools/` không phải package)."""
from __future__ import annotations

import importlib.util
import pathlib
import sys

_P = pathlib.Path(__file__).resolve().parents[2] / "tools" / "khai_thac_rule" / "kt1_bank_pm_mo_coi.py"


def nap():
    ten = "kt1_bank_pm_mo_coi"
    m = sys.modules.get(ten)
    if m is None:
        spec = importlib.util.spec_from_file_location(ten, _P)
        m = importlib.util.module_from_spec(spec)
        sys.modules[ten] = m
        spec.loader.exec_module(m)
    return m
