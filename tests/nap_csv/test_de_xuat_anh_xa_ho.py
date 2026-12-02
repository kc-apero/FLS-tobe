# -*- coding: utf-8 -*-
"""WO-431 · làn B — `de_xuat(..., *, ho=None)`: ràng họ + heuristic CHẤM ĐIỂM bốn họ (đóng `B0212-R1-06`). Bài ĐỎ trước.

Lỗi thật (đo staging 02/12): tệp "sổ chi PM" (cột tiếng Việt) bị đề xuất họ bank ⇒ người lỡ duyệt ⇒ Job `chay` ĐỎ R-KY-01."""
from __future__ import annotations

import json

import pytest

from fls.agent.hop_dong_4a import HO_4A

from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import khai_ho
from tests.nap_csv.fixture_goc_b import MOC_TIEN, bank_tep, bank_tep_co_cam, so_chi_pm_tep
from tests.nap_csv.test_de_xuat_anh_xa import KY, Gian, _luoc_do


def _ban_p100() -> dict:
    return {"ho": "p100", "cot": [
        {"ri": "ID PMLine", "phep": "CHON", "goc": "Mã dòng PM"},
        {"ri": "Reference number", "phep": "CHON", "goc": "Số tham chiếu"},
        {"ri": "Status_Final", "phep": "CHON", "goc": "Trạng thái"},
        {"ri": "Tổng số tiền thanh toán (Transaction Amount)", "phep": "SO", "goc": "Số tiền"},
        {"ri": "Đơn vị tiền tệ (Currency)", "phep": "CHON", "goc": "Tiền tệ"},
        {"ri": "Timestamp", "phep": "NGAY", "goc": "Ngày thanh toán", "thu_tu": "DM"}],
        "quy_tac_dau": None, "cot_no": None, "cot_co": None, "cot_tien_co_dau": None, "bo": ["Ghi chú"],
        "ly_do": {"*": "Tên cột Việt khớp họ FPS"}, "do_tin": {"ID PMLine": 0.9, "Reference number": 0.9}}


# ───────────── heuristic ho=None: CHẤM ĐIỂM ─────────────
def test_ho_none_so_chi_pm_ra_p100_khong_ra_bank():
    b = dx.de_xuat(so_chi_pm_tep(), "so-chi-pm.csv", KY, None)
    assert b["ho"] == "p100" and b["thieu"] == []                                    # ID PMLine ← Mã dòng PM · Reference number ← Số tham chiếu
    goc = {c["ri"]: c["goc"] for c in b["cot"]}
    assert goc["ID PMLine"] == "Mã dòng PM" and goc["Reference number"] == "Số tham chiếu" and goc["Status_Final"] == "Trạng thái"
    assert goc["Tổng số tiền thanh toán (Transaction Amount)"] == "Số tiền" and goc["Đơn vị tiền tệ (Currency)"] == "Tiền tệ"
    assert goc["Timestamp"] == "Ngày thanh toán" and b["quy_tac_dau"] is None
    d = b["canh"]["ho_diem"]
    assert d["p100"] > d["bank"] and set(d) == set(HO_4A) and len(d) == 7                # mẫu số: điểm của ĐỦ 7 họ (4A1), p100 thắng bank


def test_ho_none_bank_va_fixture_cua_lan_A_van_la_bank_khong_hoi_quy():
    from pathlib import Path
    for t in [bank_tep()] + [p.read_bytes() for p in sorted((Path(dx.__file__).resolve().parents[2] / "tests/fixture/csv_goc").glob("bank_transactions_sd*.csv"))]:
        b = dx.de_xuat(t, "x.csv", KY, None)
        assert b["ho"] == "bank" and b["thieu"] == [] and b["canh"]["ho_diem"]["bank"] == 1.0


def test_ho_none_tieu_de_dang_RI_cua_fps_ra_p100():
    from fls.nap_csv import khai_ho as k
    td = ",".join(f'"{c}"' for c in k.TD_PM)
    van = td + "\n" + ",".join(["x"] * len(k.TD_PM)) + "\n" + ",".join(["y"] * len(k.TD_PM)) + "\n"
    b = dx.de_xuat(van.encode(), "x.csv", KY, None)
    assert b["ho"] == "p100" and "Email Address" in b["bo"] and b["thieu"] == []


def test_ho_none_mo_ho_ghi_ly_do_va_do_tin_thap_khong_mac_dinh_bank():
    van = b"Cot A,Cot B,Cot C,Cot D\nabc,def,ghi,jkl\nmno,pqr,stu,vwx\n"
    b = dx.de_xuat(van, "x.csv", KY, None)
    assert "chưa chắc" in b["ly_do"]["*"] and b["canh"]["do_tin_chung"] == "thấp"
    assert all(v == 0 for v in b["canh"]["ho_diem"].values() if v is not None) and b["canh"]["ho_chac"] is False
    assert b["thieu"] and len(b["thieu"]) >= 1                                       # nêu thiếu, ⛔ im lặng


# ───────────── ho bắt buộc ─────────────
def test_ho_bat_buoc_p100_ban_qua_kiem_ban_cua_lo_repo():
    from fls.repo import lo_repo
    b = dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, None, ho="p100")
    assert b["ho"] == "p100" and b["canh"]["ho_bat_buoc"] == "p100"
    assert {c["ri"] for c in b["cot"]} <= set(_luoc_do("p100"))
    assert lo_repo.kiem_ban({k: v for k, v in b.items() if k not in ("thieu", "canh", "chi_phi")}) == []


def test_ho_bat_buoc_bank_tren_so_chi_pm_van_ra_bank_va_nem_thieu():
    b = dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, None, ho="bank")
    assert b["ho"] == "bank" and "Tài khoản" in b["thieu"] and b["quy_tac_dau"] == "SD-5"      # chủ chọn bank ⇒ ⛔ cãi, nhưng nêu thiếu
    assert {c["ri"] for c in b["cot"]} <= set(_luoc_do("bank"))


@pytest.mark.parametrize("ho", list(HO_4A))
def test_ho_bat_buoc_moi_ho_tra_dung_ho_va_ri_thuoc_luoc_do(ho):
    b = dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, None, ho=ho)
    assert b["ho"] == ho and {c["ri"] for c in b["cot"]} <= set(_luoc_do(ho))
    assert b["thieu"] is not None                                                    # 4A1: cả 7 họ ĐỀU có cột bắt buộc ⇒ đo được (trước: PLT = None)


def test_ho_la_la_loi_co_ten():
    with pytest.raises(dx.LoiDeXuat) as e:
        dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, None, ho="xyz")
    assert "ho" in str(e.value)


# ───────────── mô hình + ho ─────────────
def test_mo_hinh_ho_bat_buoc_loi_goi_ghi_ho_va_chi_danh_muc_cua_ho():
    spy = Gian(tra=json.dumps(_ban_p100()))
    b = dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, spy, ho="p100")
    assert b["nguon_de_xuat"].startswith("a1:") and b["ho"] == "p100" and len(spy.nhan) == 1
    yc = json.loads(spy.nhan[0])
    nd = json.loads(yc["messages"][0]["content"])
    assert nd["ho_bat_buoc"] == "p100" and list(nd["danh_muc"]["cot_ri"]) == ["p100"] and nd["danh_muc"]["ho"] == ["p100"]
    assert "ho_bat_buoc" in yc["system"] or "HỌ BẮT BUỘC" in yc["system"]


def test_mo_hinh_tra_sai_ho_thi_lui_heuristic_cung_ho():
    ban = {**_ban_p100(), "ho": "bank"}
    b = dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)), ho="p100")
    assert b["canh"]["ma_lui"] == "SAI_LUOC_DO" and b["ho"] == "p100" and b["nguon_de_xuat"] == "heuristic"
    assert "họ" in b["ly_do"]["*"]


def test_mo_hinh_thieu_ho_voi_ho_bat_buoc_duoc_gan_ho():
    ban = _ban_p100()
    del ban["ho"]
    b = dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)), ho="p100")
    assert b["nguon_de_xuat"].startswith("a1:") and b["ho"] == "p100"


def test_mo_hinh_ho_none_nhan_goi_y_diem_ho_trong_loi_goi_va_ro_bang_0():
    spy = Gian(tra=json.dumps(_ban_p100()))
    b = dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, spy)
    nd = json.loads(json.loads(spy.nhan[0])["messages"][0]["content"])
    assert nd["ho_bat_buoc"] is None and nd["diem_ho_heuristic"]["p100"] > nd["diem_ho_heuristic"]["bank"]
    assert dx.dau_ro(so_chi_pm_tep(), spy.nhan[0]) == 0 and b["ho"] == "p100"
    for m in MOC_TIEN:
        assert m not in spy.nhan[0]


def test_ho_bat_buoc_voi_cot_cam_khong_ro():
    spy = Gian(tra=json.dumps({**_ban_p100(), "bo": []}))
    out = dx.de_xuat(bank_tep_co_cam(), "x.csv", KY, spy, ho="bank")
    assert "ZQXVCAMMARKER" not in spy.nhan[0] and out["ho"] == "bank"


def test_mo_hinh_tra_ban_bank_hop_le_nhung_ho_bat_buoc_p100_la_sai_luoc_do():
    """Đột biến Mb: bản bank HỢP LỆ về mọi mặt khác (ri ∈ LUOC_DO[bank], SD-5) mà họ ≠ họ bắt buộc ⇒ chỉ luật họ chặn được."""
    ban = {"ho": "bank", "cot": [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Ngày thanh toán", "thu_tu": "DM"},
                                 {"ri": "Số chứng từ", "phep": "CHON", "goc": "Số tham chiếu"},
                                 {"ri": "Đơn vị tiền tệ", "phep": "CHON", "goc": "Tiền tệ"}],
           "quy_tac_dau": "SD-5", "cot_no": None, "cot_co": None, "cot_tien_co_dau": "Số tiền", "bo": ["Mã dòng PM", "Trạng thái", "Ghi chú"],
           "ly_do": {"*": "Chọn bank"}, "do_tin": {"Số chứng từ": 0.9}}
    from fls.nap_csv import ho_so_cot as hs
    rows, _ = hs.doc_csv(so_chi_pm_tep())
    assert dx.kiem_ban(ban, hs.ten_cot(rows, hs.tim_hang_tieu_de(rows))) == []        # đối chứng: KHÔNG ràng họ thì bản này sạch
    b = dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)), ho="p100")
    assert b["canh"]["ma_lui"] == "SAI_LUOC_DO" and b["ho"] == "p100" and "họ bắt buộc" in b["ly_do"]["*"]
    assert dx.de_xuat(so_chi_pm_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)))["nguon_de_xuat"].startswith("a1:")   # ho=None ⇒ chấp nhận


def test_lui_giu_ho_bat_buoc_ca_khi_diem_chon_ho_khac():
    """Đột biến Me: tệp bank thuần + `ho="p100"` + mô hình hỏng ⇒ lùi heuristic CÙNG họ p100 (⛔ tự đổi sang bank vì điểm cao hơn)."""
    assert dx.de_xuat(bank_tep(), "x.csv", KY, None)["ho"] == "bank"                  # đối chứng: tự do thì bank
    for tra in ("{hỏng", json.dumps({"ho": "bank", "cot": []})):
        b = dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=tra), ho="p100")
        assert b["ho"] == "p100" and b["canh"]["ho_bat_buoc"] == "p100" and b["canh"]["ma_lui"] in ("JSON_HONG", "SAI_LUOC_DO")
        assert b["nguon_de_xuat"] == "heuristic"
