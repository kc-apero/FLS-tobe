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


# ───────────────────────── vòng sửa sau R1 (R1-06 · R1-09 · R1-12) ─────────────────────────
@pytest.mark.parametrize("dong", ["1.234.567.890", "so 1 2 3 4 5 6 7 8", "1,234,567", "12 34 56 78"])
def test_ham_canh_chan_so_tach_bang_dau_cach_cham_phay(tool, capsys, dong):
    tool.in_canh(dong)
    ra = capsys.readouterr().out
    assert "[CHẶN]" in ra and dong not in ra


@pytest.mark.parametrize("dong", ["[ĐỌC] hàng thô: L1 14267 · PM 3910 · PE 2957 · PI 3465 · MM 76", "  [A2] 22.847 ô = khớp 22.610", "1.459 / 3.254 dòng"])
def test_ham_canh_van_cho_qua_so_dem_that_cua_cong_cu(tool, capsys, dong):
    tool.in_canh(dong)
    assert "CHẶN" not in capsys.readouterr().out


def test_cong_mong_khop_thieu_thua_va_chua_khai(tool, capsys):
    assert tool.cong_mong({"L1": 5, "PM": 3}, {"L1": 5, "PM": 3}) is True
    assert tool.cong_mong({"L1": 4}, {"L1": 5}) is False and "THIẾU 1" in capsys.readouterr().out
    assert tool.cong_mong({"L1": 7}, {"L1": 5}) is False and "THỪA 2" in capsys.readouterr().out
    assert tool.cong_mong({"MID3": 1}, {"L1": 5}) is False and "⛔ khai `mong`" in capsys.readouterr().out   # phép ⛔ đo được = ĐỎ
    assert tool.cong_mong({}, {"L1": 5}) is True                                                          # ⛔ có gì đo: ⛔ ĐỎ giả


def test_mong_mac_dinh_khai_du_moi_tab_cong_cu_doc(tool):
    assert {"L1", "PM", "PE", "PI", "MM", "H1000", "MID3", "MID3_GI", "MID3_OMC", "MID3_SC", "MID3_PS"} <= set(tool.MONG_HANG_THO)
    assert sum(tool.MONG_HANG_THO[f"MID3_{n}"] for n in ("GI", "OMC", "SC", "PS")) == tool.MONG_HANG_THO["MID3"]


def test_COT_CUA_MA_chi_ap_cot_lay_tu_PM_khong_AG_AL(tool):
    for ma in ("A2-02_HANG_CHO_DEF", "A2-02_MA_DUNG_LAI", "A2-03_B_NHIEU_HD", "A2-02_AS_IS_TRUOT"):
        assert "AG" not in tool.COT_CUA_MA[ma] and "AL" not in tool.COT_CUA_MA[ma] and "H" in tool.COT_CUA_MA[ma]
    assert tool.COT_CUA_MA["A2-04_PAYEE_PI"] == ("Y",) and "AG" in tool.COT_CUA_MA["A2-07_H1000"]


def _sheet_gia(tool):
    import datetime
    from fls.agent import hop_dong_4a as hd
    ser = (datetime.date(2026, 9, 1) - datetime.date(1899, 12, 30)).days
    l1 = [[""] * 38, [""] * 38, [ser, "SECRETREF999", "KIN-DIEN-GIAI", "VND", 1000, "", "R | FAKE_VND"] + [None] * 31]
    pm_h = list(hd.RI_P100) + ["Email Address"]
    pm_r = {c: "" for c in pm_h}
    pm_r.update({"ID PMLine": "L1", "Reference number": "SECRETREF999", "Đơn vị tiền tệ (Currency)": "VND",
                 "Tổng số tiền thanh toán (Transaction Amount)": "1000", "Budget Code (HDCode)": "HDX", "Status_Final": "Approve",
                 "Email Address": "secret@mail.vn"})
    return {"'Transaction Mapping L1'": l1, "'[Importrange]PM_Unpivot'": [pm_h, [pm_r[c] for c in pm_h]],
            "'[Importrange]PE_Unpivot'": [list(hd.RI_PE)], "'[Importrange]PI_Unpivot'": [list(hd.RI_PI)],
            "'Mapping Master'": [["R | FAKE_VND", "LETEST"]]}


def test_do_chay_hanh_vi_khong_ghi_dia_khong_lo_gia_tri_va_cong_mong_chan(tool, capsys, monkeypatch, tmp_path):
    sheets = _sheet_gia(tool)
    monkeypatch.setattr(tool, "_phien", lambda: object())
    monkeypatch.setattr(tool, "_doc", lambda s, vung, sid=None: next(v for k, v in sheets.items() if vung.startswith(k)))
    monkeypatch.chdir(tmp_path)
    mong = {"L1": 3, "PM": 2, "PE": 1, "PI": 1, "MM": 1}
    ghi = []
    real_write = pathlib.Path.write_text
    monkeypatch.setattr(pathlib.Path, "write_text", lambda self, *a, **k: ghi.append(str(self)) or real_write(self, *a, **k))
    assert tool.do("2026-09", mong_ghi_de=mong) == 0
    ra = capsys.readouterr().out
    assert "TỔNG" in ra and "[CHẶN]" not in ra
    for bi_mat in ("SECRETREF", "secret", "@", "KIN-DIEN-GIAI", "999"):
        assert bi_mat not in ra, bi_mat
    assert ghi == [] and list(tmp_path.iterdir()) == []                       # ⛔ ghi đĩa
    # mong lệch 1 hàng ⇒ ĐỎ, ⛔ tính kết quả
    assert tool.do("2026-09", mong_ghi_de={**mong, "PM": 3}) == 2
    ra2 = capsys.readouterr().out
    assert "THIẾU 1" in ra2 and "TỔNG" not in ra2 and "BẢNG" not in ra2


# ───────────────────────────── WO-463 S2 · danh sách AS-IS trượt SỐNG (MỘT bản khai) ─────────────────────────────
def hang_loi(n_loi=15, dai=38):
    """Một hàng L1 thô: 7 cột đầu bình thường, cột H…V (vị trí 7…21) = `#N/A` đủ `n_loi` ô đầu, phần còn lại có giá trị."""
    h = ["x"] * dai
    for p in range(7, min(22, dai)):
        h[p] = "#N/A" if p - 7 < n_loi else "co-gia-tri"
    return h


def test_loi_15_hang_can_ca_15_cot_H_V_va_hang_du_dai(tool):
    xs = [hang_loi(15), hang_loi(14), hang_loi(15, dai=21), hang_loi(0)]
    assert tool.loi_15_hang(xs) == [True, False, False, False]                  # 14/15 ô lỗi ⇒ ⛔ · hàng ngắn (≤ 21 cột) ⇒ ⛔ · mẫu số 4 hàng


def test_dong_as_is_truot_can_loi_15_va_FLS_co_ID_PMLine_va_thuoc_ky(tool):
    kq_l1 = [{"khoa_ghep": f"k{i}", "N": n} for i, n in enumerate(["PM1", None, "PM3", "PM4"])]
    loi = [True, True, False, True]
    assert tool.dong_as_is_truot(kq_l1, loi, [0, 1, 2]) == ["k0"]               # k1: FLS ⛔ ghép (N=None) · k2: AS-IS ⛔ lỗi · k3: ngoài kỳ (chỉ số ⛔ trong danh sách kỳ)


def test_ghi_as_is_truot_tep_600_dung_cau_truc_cho_chay_4a(tool, tmp_path):
    import json
    import stat
    p = tmp_path / "t.json"
    tool.ghi_as_is_truot(str(p), "2026-09", ["b", "a"])
    assert stat.S_IMODE(p.stat().st_mode) == 0o600
    assert json.loads(p.read_text(encoding="utf-8")) == {"ky": "2026-09", "n": 2, "khoa_ghep": ["a", "b"]}


def test_do_nhan_co_ghi_as_is_truot_o_dong_lenh(tool, monkeypatch):
    got = {}
    monkeypatch.setattr(tool, "do", lambda ky, h, p, g, t=None: got.update(ky=ky, t=t) or 0)
    monkeypatch.setattr(sys, "argv", ["x", "--ky", "2026-09", "--ghi-as-is-truot", "/tmp/xx.json"])
    assert tool.main() == 0 and got == {"ky": "2026-09", "t": "/tmp/xx.json"}
