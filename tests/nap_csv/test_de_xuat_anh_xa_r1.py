# -*- coding: utf-8 -*-
"""WO-419 · VÒNG SỬA sau R1 (`KQ-421`, `docs/ITL/04_Test/review/R1_LAT0212_B0212.md`) — mỗi bài viết ĐỎ TRƯỚC rồi mới sửa mã.

R1-01 `BAT_BUOC ⊆ LUOC_DO` · R1-02 `PS Nợ`/`PS Có` ⛔ vào `cot` · R1-03 chốt cột CẤM có bài thật sự chạm ·
R1-04 canh VÀO bắt số tiền nguyên liền · R1-05 trần USD ĐỎ khi ⛔ đo được giá · R1-07 dấu nháy đơn gom nhóm."""
from __future__ import annotations

import json
import re

import pytest

from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import khai_ho
from tests.nap_csv.fixture_goc_b import bank_tep, bank_tep_co_cam, bank_tep_so_lien
from tests.nap_csv.test_de_xuat_anh_xa import KY, Gian, _ban_dung_bank, _luoc_do


# ───────────── R1-01 ─────────────
def test_R1_01_bat_buoc_la_tap_con_cua_luoc_do_moi_ho():
    for ho, bb in dx.BAT_BUOC.items():
        if bb is None:
            assert ho == "plt"                                                       # PLT chưa khai ⇒ KHÔNG ĐO ĐƯỢC, ⛔ coi là đủ
            continue
        assert bb and set(bb) <= set(_luoc_do(ho)), (ho, set(bb) - set(_luoc_do(ho)))      # mẫu số: bb ≠ rỗng (Đ3)


def test_R1_01_h1000_la_KEY7_giao_LUOC_DO_va_dem_7():
    ld = _luoc_do("h1000")
    mong = tuple(c for c in khai_ho.KEY7 if c in ld)
    assert dx.BAT_BUOC["h1000"] == mong and len(mong) == 7                            # Đ4: 7 = KEY7 (7) — RI_H1000 (4A1) ĐÃ có `Số chứng từ` · `Diễn giải` (trước: 5)
    assert set(khai_ho.KEY7) - set(mong) == set()
    assert len(dx.BAT_BUOC["bank"]) == 6 and dx.BAT_BUOC["p100"] == ("ID PMLine", "Reference number")


# ───────────── R1-02 ─────────────
@pytest.mark.parametrize("ri", ["PS Nợ", "PS Có"])
def test_R1_02_ps_no_co_trong_cot_la_sai_luoc_do_va_lui_heuristic(ri):
    ban = _ban_dung_bank()
    ban["cot"] = ban["cot"] + [{"ri": ri, "phep": "CHON", "goc": "Debit"}]
    assert any("PS Nợ" in x and "quy_tac_dau" in x for x in dx.kiem_ban({**ban, "ho": "bank", "bo": ban["bo"]}, _ten_cot_bank())), "kiem_ban phải nêu luật"
    b = dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)))
    assert b["canh"]["ma_lui"] == "SAI_LUOC_DO" and b["nguon_de_xuat"] == "heuristic"
    assert "R-ANHXA-09" in b["ly_do"]["*"] or "quy_tac_dau" in b["ly_do"]["*"]
    assert all(c["ri"] not in ("PS Nợ", "PS Có") for c in b["cot"])                   # bản trả về sạch


def _ten_cot_bank():
    from fls.nap_csv import ho_so_cot as hs
    rows, _ = hs.doc_csv(bank_tep())
    return hs.ten_cot(rows, hs.tim_hang_tieu_de(rows))


def test_R1_02_phep_BO_voi_ps_no_van_duoc():
    """Đối chứng: chỉ chặn phép ghi giá trị; `BO` không mang `ri` tiền thì ⛔ vướng."""
    ban = _ban_dung_bank()
    assert dx.kiem_ban({**ban, "ho": "bank"}, _ten_cot_bank()) == []


# ───────────── R1-03 ─────────────
def test_R1_03_cot_cam_tu_vao_bo_o_nhanh_mo_hinh():
    """Tệp có ĐỦ `Source` ⇒ đi nhánh mô hình (mẫu số: nguồn `a1:`), mô hình quên `bo` ⇒ cột CẤM vẫn vào `bo` (X7)."""
    ban = {**_ban_dung_bank(), "bo": []}
    out = dx.de_xuat(bank_tep_co_cam(), "x.csv", KY, Gian(tra=json.dumps(ban)))
    assert out["nguon_de_xuat"].startswith("a1:") and out["canh"]["ma_lui"] is None
    assert "Email Address" in out["bo"]


def test_R1_03_mo_hinh_chon_cot_cam_la_sai_luoc_do():
    """X8: `CHON` `Email Address` → `Diễn giải` ⇒ `SAI_LUOC_DO`."""
    ban = _ban_dung_bank()
    ban["cot"] = [c for c in ban["cot"] if c["ri"] != "Diễn giải"] + [{"ri": "Diễn giải", "phep": "CHON", "goc": "Email Address"}]
    out = dx.de_xuat(bank_tep_co_cam(), "x.csv", KY, Gian(tra=json.dumps(ban)))
    assert out["canh"]["ma_lui"] == "SAI_LUOC_DO" and out["nguon_de_xuat"] == "heuristic"
    ban2 = {**_ban_dung_bank(), "cot_no": "Email Address"}
    assert dx.de_xuat(bank_tep_co_cam(), "x.csv", KY, Gian(tra=json.dumps(ban2)))["canh"]["ma_lui"] == "SAI_LUOC_DO"


def test_R1_03_o_cot_cam_khong_phai_email_van_khong_vao_loi_goi():
    """X15: ô cột cấm là chuỗi KHÔNG phải email (che email ⛔ cứu) ⇒ ⛔ có trong lời gọi; TÊN cột thì có."""
    spy = Gian(tra=json.dumps(_ban_dung_bank()))
    dx.de_xuat(bank_tep_co_cam("ZQXVCAMMARKER"), "x.csv", KY, spy)
    assert len(spy.nhan) == 1 and "ZQXVCAMMARKER" not in spy.nhan[0] and "Email Address" in spy.nhan[0]


# ───────────── R1-04 ─────────────
def test_R1_04_so_tien_nguyen_lien_chan_o_canh_vao_khi_che_hong(monkeypatch):
    """X3: `an_toan` ⛔ được chứa số ở `mau_da_che`. Tệp toàn số nguyên liền + che đồng nhất ⇒ 0 lời gọi + R-ANHXA-04."""
    monkeypatch.setattr(dx, "che_o", lambda gia_tri, kieu: gia_tri)
    spy = Gian(tra=json.dumps(_ban_dung_bank()))
    b = dx.de_xuat(bank_tep_so_lien(), "x.csv", KY, spy)
    assert spy.nhan == [] and b["canh"]["ma_lui"] == "R-ANHXA-04" and b["canh"]["dau_ro_vao"] >= 1
    for m in ("1234567", "7654321", "5000000", "2345678"):
        assert m not in json.dumps(b, ensure_ascii=False)


def test_R1_04_che_dung_thi_so_nguyen_lien_khong_vao_loi_goi_va_ro_bang_0():
    spy = Gian(tra=json.dumps(_ban_dung_bank()))
    b = dx.de_xuat(bank_tep_so_lien(), "x.csv", KY, spy)
    assert len(spy.nhan) == 1 and b["canh"]["ma_lui"] is None and dx.dau_ro(bank_tep_so_lien(), spy.nhan[0]) == 0
    for m in ("1234567", "7654321", "5000000", "2345678"):
        assert m not in spy.nhan[0]


# ───────────── R1-05 ─────────────
def test_R1_05_slug_ngoai_bang_gia_la_VUOT_TRAN_va_0_byte():
    spy = Gian(tra=json.dumps(_ban_dung_bank()))
    spy.slug = "bia/khong-co-trong-bang-gia"
    b = dx.de_xuat(bank_tep(), "x.csv", KY, spy)
    assert spy.nhan == [] and b["canh"]["ma_lui"] == "VUOT_TRAN" and "không đo được giá" in b["ly_do"]["*"]
    assert dx.uoc_usd({"system": "x", "messages": [{"content": "y"}], "max_tokens": 10}, "bia/khong-co") is None
    assert dx.uoc_usd({"system": "x", "messages": [{"content": "y"}], "max_tokens": 10}, dx.SLUG_A1) > 0     # đối chứng: slug ghim ⇒ có giá


# ───────────── R1-07 ─────────────
def test_R1_07_dau_nhay_don_gom_nhom_bi_che_o_o_chu_va_tap_ro_thay():
    s = dx.che_o("SO TIEN 1'234'567 VND", "chu")
    assert "1'234'567" not in s and "1234567" not in s and "<SO>" in s
    assert "1234567" in dx.tap_ro("Ngay,Mo ta,So\n13/09/2026,\"CK 1'234'567 VND\",x\n14/09/2026,B,y\n".encode())
    assert "1234567" not in re.sub(r"\W", "", dx.che_o("CK 1’234’567", "chu"))          # dấu nháy cong
