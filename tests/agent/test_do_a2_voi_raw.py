# -*- coding: utf-8 -*-
"""WO-449 4A2 — `tools/do_a2_voi_raw.py`: HÀM CANH (C-04) + dựng RI không mang cột cấm. ⛔ Không chạm mạng/SA."""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import pytest

GOC = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def tool():
    sp = importlib.util.spec_from_file_location("do_a2_voi_raw_test", GOC / "tools/do_a2_voi_raw.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = m
    saved = sys.excepthook
    sp.loader.exec_module(m)
    sys.excepthook = saved                      # module đặt excepthook toàn cục — trả lại cho pytest
    return m


@pytest.mark.parametrize("dong", ["TK 1234567890", "x@y.vn", "a" * 161, "12345678"])
def test_ham_canh_chan_so_dai_email_va_dong_dai(tool, capsys, dong):
    tool.in_canh(dong)
    ra = capsys.readouterr().out
    assert "[CHẶN]" in ra and dong not in ra


def test_ham_canh_cho_qua_so_dem_va_ten_cot(tool, capsys):
    tool.in_canh("  H |    94 |   726 |    11 |     0  · A2-02:HINH-F 11")
    tool.in_canh("[CỘT] PM thiếu 0 tên cột RI")
    ra = capsys.readouterr().out
    assert "CHẶN" not in ra and ra.count("\n") == 2                       # mẫu: 2 dòng vào ⇒ 2 dòng ra (Đ3)


def test_dung_RI_bo_cot_cam_Email_Address(tool):
    v = [["ID PMLine", "Email Address", "Reference number"], ["L1", "a-b", "R1"]]
    rows, thieu = tool._bang(v, 1, ("ID PMLine", "Email Address", "Reference number"), frozenset({"Email Address"}))
    assert rows == [{"ID PMLine": "L1", "Reference number": "R1"}] and thieu == []   # cột cấm ⛔ vào RI dù hợp đồng có tên


def test_o_loi_va_rong_thanh_chuoi_rong_trong_RI(tool):
    v = [["Reference number", "ID PMLine"], ["#N/A (Did not find)", ""], [4.0, 7]]
    rows, _ = tool._bang(v, 1, ("Reference number", "ID PMLine"))
    assert rows == [{"Reference number": "", "ID PMLine": ""}, {"Reference number": "4", "ID PMLine": "7"}]


def test_excepthook_chi_in_ten_lop_loi_khong_mang_gia_tri(tool, capsys):
    tool._hook(ValueError, ValueError("so tk 99999999999"), None)
    ra = capsys.readouterr().out
    assert "ValueError" in ra and "99999999999" not in ra


def test_tool_KHONG_doc_cot_Dien_giai_vao_RI():
    van = (GOC / "tools/do_a2_voi_raw.py").read_text(encoding="utf-8")
    assert '"Diễn giải": ""' in van and "h[2]" not in van                 # cột C của L1 ⛔ lấy
