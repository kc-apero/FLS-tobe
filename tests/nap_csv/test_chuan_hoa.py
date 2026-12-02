# -*- coding: utf-8 -*-
"""`fls/nap_csv/chuan_hoa.py` + `doi_chieu_tep.py` — WO-415 · AX1 · AX3 · AC-A1 · AC-A3 · AC-A5.

Hai đường ĐỘC LẬP: `chuan_hoa` (áp ánh xạ) ↔ `doi_chieu` (tính Σ mong từ tệp gốc bằng bảng đại số `QUY_TAC_DAU`).
Đ2: Σ mong của bài này tính BẰNG TAY từ cột Debit/Credit của fixture (nguồn thứ ba), ⛔ đọc lại từ `doi_chieu`.
Đ3: mọi phép đếm khai mẫu số. Đ5: mỗi `mong` cạnh phép so; phép ⛔ đo được ⇒ ĐỎ.
Tiền: Decimal. ⛔ `float`.
"""
from __future__ import annotations

import ast
import copy
import csv
import hashlib
import io
import json
from decimal import Decimal as D
from pathlib import Path

import pytest

import ri_thang as rt
from fls.nap_csv import chuan_hoa as ch
from fls.nap_csv import doi_chieu_tep as dc
from fls.nap_csv import quy_tac_dau as qt

GOC = Path(__file__).resolve().parents[2]
CSV_GOC = GOC / "tests" / "fixture" / "csv_goc"
BANG_TRA = json.loads((CSV_GOC / "anh_xa" / "bang_tra.json").read_text(encoding="utf-8"))
KHUON_BANK = ("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản")


def tep(ten: str) -> bytes:
    return (CSV_GOC / ten).read_bytes()


def ban(ten: str) -> dict:
    return json.loads((CSV_GOC / "anh_xa" / ten).read_text(encoding="utf-8"))


def doc_ri(csv_ri: str) -> tuple[list[str], list[dict[str, str]]]:
    r = list(csv.reader(io.StringIO(csv_ri)))
    return r[0], [dict(zip(r[0], x)) for x in r[1:]]


def so(s: str) -> D | None:
    s = s.strip().replace(",", "")
    return D(s) if s else None


def tong_goc(ten: str, cot_no: int, cot_co: int, dem_dau: int = 1) -> tuple[D, D]:
    """Σ Debit · Σ Credit TÍNH TAY từ tệp gốc (⛔ qua mã đang kiểm)."""
    h = list(csv.reader(io.StringIO(tep(ten).decode("utf-8"))))[dem_dau:]
    return (sum((so(r[cot_no]) or D(0) for r in h), D(0)), sum((so(r[cot_co]) or D(0) for r in h), D(0)))


# ───────────────────────────── luồng đầu-cuối: AC-A5 ─────────────────────────────
@pytest.mark.parametrize("tep_ten,ban_ten", [("bank_transactions_sd1.csv", "bank_sd1.json"),
                                              ("bank_transactions_sd4.csv", "bank_sd4.json"),
                                              ("mot_cot_co_dau_sd5.csv", "mot_cot_sd5.json")])
def test_AC_A5_chuoi_dau_cuoi_csv_ri_duoc_ri_thang_nhan_la_bank(tep_ten, ban_ten):
    csv_ri, d = ch.chuan_hoa(tep(tep_ten), ban(ban_ten), BANG_TRA)
    assert d["ket"] == "XANH", d
    hang = list(csv.reader(io.StringIO(csv_ri)))[:10]
    h, luat, ho, loi = rt.nhan_ho(hang)
    assert (h, ho, loi) == (0, "bank", []), (h, luat, ho, loi)               # dạng 7 (NH-01 khớp KEY7 + ID PMLine + ID Payee) hoặc L1
    assert luat in ("NH-01", "NH-05")
    assert tuple(hang[0]) == rt.LUOC_DO["bank"]                              # tiêu đề ra = LUOC_DO[ho], ĐÚNG THỨ TỰ


def test_tieu_de_ra_la_LUOC_DO_va_cot_khong_anh_xa_deu_rong():
    csv_ri, d = ch.chuan_hoa(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), BANG_TRA)
    h, hang = doc_ri(csv_ri)
    assert tuple(h) == rt.LUOC_DO["bank"] and len(h) == 29
    da_anh_xa = {"Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản", "LE"}
    for cot in set(h) - da_anh_xa:
        assert all(x[cot] == "" for x in hang), cot                          # ⛔ đoán: cột không ánh xạ ⇒ rỗng
    assert len(hang) == 24                                                    # mong: 25 bản ghi gốc − 1 dòng rỗng hẳn


def test_dem_dong_gop_so_dong_goc_bang_ri_cong_rong_va_dung_nhan():
    _, d = ch.chuan_hoa(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), BANG_TRA)
    assert (d["so_dong_goc"], d["so_dong_ri"], d["so_dong_rong"]) == (25, 24, 1)     # Đ4: 25 = số BẢN GHI sau hàng tiêu đề (kể dòng rỗng)
    assert d["so_dong_goc"] == d["so_dong_ri"] + d["so_dong_rong"]
    assert d["ket"] == "XANH" and d["luat"] == []


# ───────────────────────────── AC-A1 · sáu phép ─────────────────────────────
def mini(*dong: str, td: str = "Ngày,Số,Mô tả,Nợ,Có,Mã") -> bytes:
    return ("\n".join([td, *dong]) + "\n").encode("utf-8")


def ban_mini(**sua) -> dict:
    b = {"phien_ban_luoc_do": 1, "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": "x", "ten_cot_goc": [],
         "cot": [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Ngày", "thu_tu": "DM"},
                 {"ri": "Số chứng từ", "phep": "CHON", "goc": "Số"}],
         "quy_tac_dau": "SD-1", "cot_no": "Nợ", "cot_co": "Có", "cot_tien_co_dau": None, "bo": ["Mô tả", "Mã"],
         "ly_do": {}, "do_tin": {}, "nguon_de_xuat": "nguoi"}
    b.update(sua)
    return b


def chay(nd: bytes, b: dict, bang_tra=None):
    csv_ri, d = ch.chuan_hoa(nd, b, bang_tra)
    return (doc_ri(csv_ri)[1] if csv_ri else []), d


def test_phep_CHON_dat_cot_goc_vao_cot_ri_va_bo_khoang_trang():
    hang, d = chay(mini("01/09/2026,  SO-1  ,mô tả,100,,m"), ban_mini())
    assert hang[0]["Số chứng từ"] == "SO-1" and d["ket"] == "XANH"


@pytest.mark.parametrize("chu,tt,mong", [
    ("2026-09-05", "YMD", "2026-09-05"), ("2026-9-5", "YMD", "2026-09-05"), ("2026/09/05", "YMD", "2026-09-05"),   # NG-1 · NG-2
    ("05/09/2026", "DM", "2026-09-05"), ("05/09/2026", "MD", "2026-05-09"),                                     # NG-3: CÙNG chữ, hai thứ tự
    ("13/09/2026", "DM", "2026-09-13"), ("09/13/2026", "MD", "2026-09-13"),
    ("05-Sep-2026", "DM", "2026-09-05"), ("05-Sep-26", "DM", "2026-09-05"),                                     # NG-4
    ("20260905", "YMD", "2026-09-05"), ("202609", "YMD", "2026-09-01"),                                         # NG-5 · NG-6 (⇒ ngày 1)
    ("46270", "DM", "2026-09-05"),                                                                              # NG-7 seri Sheets
])
def test_phep_NGAY_moi_dang_ra_ISO_va_thu_tu_do_nguoi_chon(chu, tt, mong):
    b = ban_mini(cot=[{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Ngày", "thu_tu": tt}])
    hang, d = chay(mini(f"{chu},a,b,1,,c"), b)
    assert d["ket"] == "XANH", (chu, tt, d)
    assert hang[0]["Ngày chứng từ"] == mong


def test_phep_NGAY_thu_tu_chon_sai_thi_o_chac_chan_do_R_ANHXA_08_chi_nem_cot_va_so_o():
    b = ban_mini(cot=[{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Ngày", "thu_tu": "MD"}])
    hang, d = chay(mini("13/09/2026,a,b,1,,c", "05/09/2026,a,b,1,,c"), b)      # ô 1 có a > 12 ⇒ chắc D/M; chọn MD ⇒ sai
    assert d["ket"] == "DO" and "R-ANHXA-08" in d["luat"]
    assert d["o_ngoai_dang"] == {"Ngày": 1}
    assert hang[0]["Ngày chứng từ"] == ""                                      # ô hỏng ⇒ rỗng (⛔ đoán)
    assert "13/09/2026" not in json.dumps(d, ensure_ascii=False)               # ⛔ giá trị ô trong báo cáo


def test_phep_NGAY_YMD_tu_choi_dang_a_b_YYYY():
    b = ban_mini(cot=[{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Ngày", "thu_tu": "YMD"}])
    _, d = chay(mini("2026-09-05,a,b,1,,c", "05/09/2026,a,b,1,,c"), b)
    assert d["ket"] == "DO" and d["o_ngoai_dang"] == {"Ngày": 1}


def test_phep_NGAY_o_rong_giu_rong_khong_do():
    hang, d = chay(mini(",a,b,1,,c"), ban_mini())
    assert hang[0]["Ngày chứng từ"] == "" and d["ket"] == "XANH"


@pytest.mark.parametrize("chu,mong,mo_ho", [
    ("1,234,567.89", "1234567.89", 0),         # SO-1: phẩy nghìn · chấm thập phân
    ("1.234.567,89", "1234567.89", 0),         # SO-2: chấm nghìn · phẩy thập phân
    ("12,5", "12.5", 0),                       # SO-3: phẩy thập phân
    ("(1,500)", "-1500", 0),                   # ÂM KẾ TOÁN `(…)` ⇒ số âm; `1,500` (phẩy + đúng nhóm 3) = bằng chứng US của CỘT ⇒ ⛔ mơ hồ (lỗi đo thật #3)
    ("(1.234)", "-1234", 1),                   # ÂM KẾ TOÁN + `1.234` mơ hồ (coi là nghìn) — ghi `mo_ho_so`, ⛔ đoán lặng
    ("1,234", "1234", 0), ("1.234", "1234", 1),   # `1,234` ⇒ cột US (⛔ mơ hồ) · `1.234` một mình ⇒ ⛔ bằng chứng ⇒ coi là nghìn + mơ hồ
    ("-2,500.5", "-2500.5", 0), ("500", "500", 0),
    ("0.500", "0.500", 0), ("0.123", "0.123", 0),        # A0212-R1-01: ⛔ ×1000 (chuỗi nghìn ⛔ bắt đầu bằng 0 ⇒ 0,5 · 0,123)
])
def test_phep_SO_ba_dang_va_am_ke_toan_ra_Decimal_dung_va_dem_o_mo_ho(chu, mong, mo_ho):
    b = ban_mini(cot=[{"ri": "Số chứng từ", "phep": "SO", "goc": "Số"}])
    hang, d = chay(mini(f'01/09/2026,"{chu}",b,,,c'), b)
    assert d["ket"] == "XANH", (chu, d)
    assert hang[0]["Số chứng từ"] == mong
    assert D(hang[0]["Số chứng từ"]) == D(mong)
    assert d["mo_ho_so"] == mo_ho                                              # Đ4: số Ô mơ hồ (cột SO + cột tiền)


def test_phep_SO_o_ngoai_dang_do_R_ANHXA_08_nem_cot_va_so_o():
    b = ban_mini(cot=[{"ri": "Số chứng từ", "phep": "SO", "goc": "Số"}])
    hang, d = chay(mini("01/09/2026,12abc,b,,,c", "01/09/2026,12,b,,,c", "01/09/2026,x.y.z,b,,,c"), b)
    assert d["ket"] == "DO" and d["o_ngoai_dang"] == {"Số": 2}
    assert [h["Số chứng từ"] for h in hang] == ["", "12", ""]


def test_phep_HANG_dat_hang_cho_moi_dong_ke_ca_o_nguon_rong_va_khong_cho_dong_rong_hang():
    b = ban_mini(cot=[{"ri": "Đơn vị tiền tệ", "phep": "HANG", "gia_tri": "VND"}])
    hang, d = chay(mini("01/09/2026,a,b,1,,c", ",,,,,", "02/09/2026,a,b,,2,c"), b)
    assert [h["Đơn vị tiền tệ"] for h in hang] == ["VND", "VND"]             # dòng rỗng hẳn bị loại (đếm ở so_dong_rong)
    assert d["so_dong_rong"] == 1 and d["ket"] == "XANH"


def test_phep_TRA_tra_bang_theo_khoa_va_khoa_thieu_ra_rong_co_dem_khong_doan():
    b = ban_mini(cot=[{"ri": "Tài khoản", "phep": "TRA", "goc": "Mã", "bang_tra": "T"}])
    bt = {"T": {"A": "1121.01", "B": "1121.02"}}
    hang, d = chay(mini("01/09/2026,a,b,1,,A", "01/09/2026,a,b,1,,B", "01/09/2026,a,b,1,,Z", "01/09/2026,a,b,1,,", "01/09/2026,a,b,1,,Z"), b, bt)
    assert [h["Tài khoản"] for h in hang] == ["1121.01", "1121.02", "", "", ""]
    assert d["tra_thieu"] == {"T": 2}                                         # 2 ô có khoá nhưng bảng thiếu; ô nguồn rỗng ⛔ tính
    # bảng tra vắng hẳn ⇒ mọi ô có khoá đều thiếu
    hang2, d2 = chay(mini("01/09/2026,a,b,1,,A"), b, None)
    assert hang2[0]["Tài khoản"] == "" and d2["tra_thieu"] == {"T": 1}


def test_phep_BO_cot_bo_khong_vao_ri_va_cot_cam_bi_bo_truoc_khi_doc_gia_tri():
    bi_mat = "nguoi.that@example.invalid"
    nd = mini(f"01/09/2026,SO-1,b,100,,{bi_mat}", td="Ngày,Số,Mô tả,Nợ,Có,Email Address")
    b = ban_mini(bo=["Mô tả"])
    csv_ri, d = ch.chuan_hoa(nd, b)
    assert bi_mat not in csv_ri and bi_mat not in json.dumps(d, ensure_ascii=False)     # 0 byte ở đầu ra
    assert d["bo_cam"] == ["Email Address"]                                               # chỉ TÊN cột
    # ⛔ ánh xạ cột cấm cũng ⛔ lấy được giá trị:
    b2 = ban_mini(cot=[{"ri": "Diễn giải", "phep": "CHON", "goc": "Email Address"}])
    csv_ri2, d2 = ch.chuan_hoa(nd, b2)
    assert bi_mat not in csv_ri2 and bi_mat not in json.dumps(d2, ensure_ascii=False)
    assert d2["ket"] == "DO" and "R-ANHXA-09" in d2["luat"]


def test_cot_cam_email_cap_quan_ly_cung_bi_bo_dau_Email_la_cot_cam_thu_hai():
    nd = mini("01/09/2026,SO-1,b,100,,x", td="Ngày,Số,Mô tả,Nợ,Có,Email cấp quản lý/ liên quan PI")
    csv_ri, d = ch.chuan_hoa(nd, ban_mini())
    assert d["bo_cam"] == ["Email cấp quản lý/ liên quan PI"] and "x" not in doc_ri(csv_ri)[1][0].values()


def test_tat_dinh_cung_dau_vao_cung_sha256_dau_ra_ke_ca_PYTHONHASHSEED_khac():
    a1, d1 = ch.chuan_hoa(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), BANG_TRA)
    a2, d2 = ch.chuan_hoa(tep("bank_transactions_sd1.csv"), copy.deepcopy(ban("bank_sd1.json")), copy.deepcopy(BANG_TRA))
    assert hashlib.sha256(a1.encode()).hexdigest() == hashlib.sha256(a2.encode()).hexdigest()
    assert d1 == d2 and d1["sha256_ri"] == hashlib.sha256(a1.encode()).hexdigest()


def test_dau_phan_cach_cham_phay_va_tab_duoc_do_nhu_ri_thang():
    nd = mini("01/09/2026;SO-1;b;100;;m", td="Ngày;Số;Mô tả;Nợ;Có;Mã")
    hang, d = chay(nd, ban_mini())
    assert d["ket"] == "XANH" and hang[0]["Số chứng từ"] == "SO-1" and hang[0]["PS Nợ"] == "100"


def test_hang_tieu_de_o_hang_3_hang_dem_bi_bo():
    csv_ri, d = ch.chuan_hoa(tep("mot_cot_co_dau_sd5.csv"), ban("mot_cot_sd5.json"), BANG_TRA)
    assert d["so_dong_goc"] == 16 and d["so_dong_ri"] == 16 and d["so_dong_rong"] == 0


# ───────────────────────────── AC-A2 · quy tắc dấu qua chuan_hoa + Σ ─────────────────────────────
def test_SD1_chuan_hoa_Sigma_khop_tinh_tay_tu_tep_goc():
    csv_ri, d = ch.chuan_hoa(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), BANG_TRA)
    no, co = tong_goc("bank_transactions_sd1.csv", 3, 4)
    assert (no, co) == (D("28734689.32"), D("24202823.70"))                     # Σ Debit · Σ Credit gốc: cộng RIÊNG bằng csv + Decimal (24 dòng, mẫu số ≠ 0)
    _, hang = doc_ri(csv_ri)
    assert sum((so(x["PS Nợ"]) or D(0) for x in hang), D(0)) == no
    assert sum((so(x["PS Có"]) or D(0) for x in hang), D(0)) == co
    assert d["sigma"] == {"no_mong": "28734689.32", "no_ri": "28734689.32", "co_mong": "24202823.70", "co_ri": "24202823.70"}


def test_SD4_chuan_hoa_Credit_am_thanh_PS_Co_duong_Sigma_Co_bang_tru_Sigma_Credit():
    csv_ri, d = ch.chuan_hoa(tep("bank_transactions_sd4.csv"), ban("bank_sd4.json"), BANG_TRA)
    no, co = tong_goc("bank_transactions_sd4.csv", 3, 4)
    assert co < 0 and d["ket"] == "XANH"
    _, hang = doc_ri(csv_ri)
    assert sum((so(x["PS Có"]) or D(0) for x in hang), D(0)) == -co
    assert all((so(x["PS Có"]) or D(0)) >= 0 for x in hang)                      # PS Có dương
    assert d["sigma"]["co_mong"] == str(-co) == d["sigma"]["co_ri"]


def test_SD5_chuan_hoa_x_duong_vao_No_x_am_va_am_ke_toan_vao_Co_x_rong_ca_hai_rong():
    csv_ri, d = ch.chuan_hoa(tep("mot_cot_co_dau_sd5.csv"), ban("mot_cot_sd5.json"), BANG_TRA)
    assert d["ket"] == "XANH", d
    _, hang = doc_ri(csv_ri)
    dong0, dong1, dong2, dong3 = hang[0], hang[1], hang[2], hang[3]
    assert (dong0["PS Nợ"], dong0["PS Có"]) == ("100000", "")                     # `100,000` ⇒ x > 0
    assert (dong1["PS Nợ"], dong1["PS Có"]) == ("", "1234567.89")                 # `-1,234,567.89` ⇒ x < 0
    assert (dong2["PS Nợ"], dong2["PS Có"]) == ("", "")                           # rỗng ⇒ cả hai rỗng (⛔ 0)
    assert (dong3["PS Nợ"], dong3["PS Có"]) == ("", "75300.50")                    # `(75,300.50)` âm kế toán ⇒ Có
    mong_no = sum((so(x["PS Nợ"]) or D(0) for x in hang), D(0))
    assert D(d["sigma"]["no_ri"]) == mong_no == D(d["sigma"]["no_mong"])


def test_SD5_x_bang_0_do_R_ANHXA_08_cot_Amount_2_o():
    csv_ri, d = ch.chuan_hoa(tep("loi_sd5_x_bang_0.csv"), ban("mot_cot_sd5.json"), BANG_TRA)
    assert d["ket"] == "DO" and "R-ANHXA-08" in d["luat"]
    assert d["o_ngoai_dang"] == {"Amount": 2}                                     # nêu cột + số ô, ⛔ giá trị


def test_loi_ngay_ngoai_dang_do_R_ANHXA_08_cot_Transaction_date_2_o_ma_sigma_van_khop():
    csv_ri, d = ch.chuan_hoa(tep("loi_ngay_ngoai_dang.csv"), ban("bank_sd1.json"), BANG_TRA)
    assert d["ket"] == "DO" and d["luat"] == ["R-ANHXA-08"]
    assert d["o_ngoai_dang"] == {"Transaction date": 2}
    assert d["sigma"]["no_mong"] == d["sigma"]["no_ri"]                           # tiền vẫn đối khớp: chỉ NGÀY hỏng
    ngay = [x["Ngày chứng từ"] for x in doc_ri(csv_ri)[1]]
    assert ngay.count("") == 2 and "ngày 5 tháng 9" not in json.dumps(d, ensure_ascii=False)


# ───────────────────────────── bản ánh xạ hỏng · R-ANHXA-09 ─────────────────────────────
@pytest.mark.parametrize("sua", [
    {"quy_tac_dau": "SD-9"}, {"quy_tac_dau": None}, {"quy_tac_dau": "sd-1"},
    {"cot": [{"ri": "Ngày chứng từ", "phep": "CONG_THUC", "goc": "Ngày"}]},                  # phép ngoài danh mục
    {"cot": [{"ri": "Cột không có ở LUOC_DO", "phep": "CHON", "goc": "Số"}]},
    {"cot": [{"ri": "PS Nợ", "phep": "CHON", "goc": "Nợ"}]},                                  # tiền ⛔ khai bằng phép
    {"cot": [{"ri": "Số chứng từ", "phep": "CHON", "goc": "Số"}, {"ri": "Số chứng từ", "phep": "CHON", "goc": "Mã"}]},   # hai nguồn một cột
    {"cot": [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Ngày", "thu_tu": "XYZ"}]},
    {"cot": [{"ri": "Đơn vị tiền tệ", "phep": "HANG"}]}, {"cot": [{"ri": "Tài khoản", "phep": "TRA", "goc": "Mã"}]},
    {"ho": "khong_co"}, {"hang_tieu_de": 0}, {"cot_no": None},
])
def test_ban_hong_hoac_ngoai_danh_muc_do_R_ANHXA_09_khong_ra_csv(sua):
    csv_ri, d = ch.chuan_hoa(mini("01/09/2026,a,b,1,,c"), ban_mini(**sua))
    assert csv_ri == "" and d["ket"] == "DO" and d["luat"] == ["R-ANHXA-09"], (sua, d)


def test_ban_thieu_khoa_bat_buoc_do_R_ANHXA_09():
    b = ban_mini()
    for k in ("ho", "hang_tieu_de", "cot", "quy_tac_dau", "bo"):
        x = {a: v for a, v in b.items() if a != k}
        csv_ri, d = ch.chuan_hoa(mini("01/09/2026,a,b,1,,c"), x)
        assert csv_ri == "" and d["luat"] == ["R-ANHXA-09"], k


def test_cot_goc_khong_co_o_tieu_de_do_R_ANHXA_03_nem_ten_cot_thieu():
    b = ban_mini(cot=[{"ri": "Số chứng từ", "phep": "CHON", "goc": "Cột lạ"}])
    csv_ri, d = ch.chuan_hoa(mini("01/09/2026,a,b,1,,c"), b)
    assert d["ket"] == "DO" and "R-ANHXA-03" in d["luat"] and d["cot_thieu"] == ["Cột lạ"]


def test_hang_tieu_de_vuot_so_dong_do_R_ANHXA_01():
    csv_ri, d = ch.chuan_hoa(mini("01/09/2026,a,b,1,,c"), ban_mini(hang_tieu_de=50))
    assert csv_ri == "" and d["ket"] == "DO" and "R-ANHXA-01" in d["luat"]


def test_bytes_khong_phai_utf8_do_R_DOC_01():
    csv_ri, d = ch.chuan_hoa("Ngày,Số\n".encode("utf-16"), ban_mini())
    assert csv_ri == "" and d["ket"] == "DO" and d["luat"] == ["R-DOC-01"]


def test_ho_p100_dung_SO_cho_cot_tien_duy_nhat_va_khong_dung_quy_tac_dau():
    b = ban_mini(ho="p100", quy_tac_dau=None, cot_no=None, cot_co=None,
                 cot=[{"ri": "Timestamp", "phep": "NGAY", "goc": "Ngày", "thu_tu": "DM"},
                      {"ri": "Tổng số tiền thanh toán (Transaction Amount)", "phep": "SO", "goc": "Nợ"}])
    csv_ri, d = ch.chuan_hoa(mini("01/09/2026,a,b,1.234.567,,c", "02/09/2026,a,b,(500),,c"), b)
    h, hang = doc_ri(csv_ri)
    assert tuple(h) == rt.LUOC_DO["p100"] and d["ket"] == "XANH", d
    assert [x["Tổng số tiền thanh toán (Transaction Amount)"] for x in hang] == ["1234567", "-500"]


# ───────────────────────────── phép TRICH (hợp đồng đổi 9dc345f) ─────────────────────────────
def test_phep_TRICH_khop_lay_nhom_1_cua_lan_khop_DAU_va_khong_khop_ra_rong_co_dem():
    b = ban_mini(cot=[{"ri": "Tài khoản", "phep": "TRICH", "goc": "Mã", "mau": "TK_TU_SOURCE"}])
    hang, d = chay(mini("01/09/2026,a,b,1,,a | AB12_xxx yyy_zzz", "01/09/2026,a,b,1,,x | AA_ | BB_",
                        "01/09/2026,a,b,1,,khong co gach doc", "01/09/2026,a,b,1,,", "01/09/2026,a,b,1,,a | ab12_thuong"), b)
    assert [h["Tài khoản"] for h in hang] == ["AB12", "AA", "", "", ""]      # lần khớp ĐẦU · ô rỗng ⛔ tính · chữ thường ⛔ khớp
    assert d["trich_khong_khop"] == {"Mã": 2}                                   # Đ4: số Ô có chữ mà mẫu ⛔ khớp
    assert d["ket"] == "XANH"                                                   # ⛔ khớp ⇒ ô rỗng + đếm, ⛔ ĐỎ (hợp đồng)


def test_phep_TRICH_mau_ngoai_danh_muc_hoac_thieu_mau_do_R_ANHXA_09():
    for cot in ({"ri": "Tài khoản", "phep": "TRICH", "goc": "Mã", "mau": "BIEU_THUC_TU_DO"},
                {"ri": "Tài khoản", "phep": "TRICH", "goc": "Mã"},
                {"ri": "Tài khoản", "phep": "TRICH", "mau": "TK_TU_SOURCE"}):
        csv_ri, d = ch.chuan_hoa(mini("01/09/2026,a,b,1,,a | AB12_x_y"), ban_mini(cot=[cot]))
        assert csv_ri == "" and d["luat"] == ["R-ANHXA-09"], cot


def test_fixture_Source_hinh_a_bar_MA_ten_hau_to_ra_Tai_khoan_SYN00n_va_khong_o_nao_khong_khop():
    csv_ri, d = ch.chuan_hoa(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"))     # ⛔ bang_tra: TRICH không cần
    _, hang = doc_ri(csv_ri)
    assert sorted({x["Tài khoản"] for x in hang}) == ["SYN001", "SYN002", "SYN003"]
    assert d["trich_khong_khop"] == {} and d["ket"] == "XANH"


def test_phep_TRICH_nhom_so_vao_MAU_TRICH_cua_hop_dong_khong_viet_lai_bieu_thuc_o_chuan_hoa():
    nguon = (GOC / "fls/nap_csv/chuan_hoa.py").read_text(encoding="utf-8")
    assert "MAU_TRICH" in nguon and "REGEXEXTRACT" not in nguon and "A-Z0-9" not in nguon      # biểu thức sống ở MỘT chỗ (hợp đồng)


# ───────────────────────────── vòng sửa sau R1 (KQ-417) ─────────────────────────────
def test_R1_01_o_tien_0_500_khong_bi_nhan_1000_ca_hai_duong_cung_ra_0_5():
    nd = mini("01/09/2026,a,b,0.500,0.123,c")
    csv_ri, d = ch.chuan_hoa(nd, ban_mini())
    _, hang = doc_ri(csv_ri)
    assert (hang[0]["PS Nợ"], hang[0]["PS Có"]) == ("0.500", "0.123")           # ⛔ 500 · 123
    assert d["sigma"] == {"no_mong": "0.500", "no_ri": "0.500", "co_mong": "0.123", "co_ri": "0.123"}


def test_R1_01_canh_bao_W_SO_MO_HO_theo_cot_khi_cot_khong_co_bang_chung_dang_ma_ket_van_XANH():
    nd = mini("01/09/2026,1.234,b,100,1,c", "01/09/2026,5,b,2,,c", "01/09/2026,2.345,b,,,c")
    b = ban_mini(cot=[{"ri": "Số chứng từ", "phep": "SO", "goc": "Số"}])
    _, d = ch.chuan_hoa(nd, b)
    assert d["ket"] == "XANH" and d["luat"] == []                                # ⛔ đổi `ket` (hợp đồng R1-01)
    assert d["mo_ho_so"] == 2
    assert d["canh_bao"] == [{"ma": "W-SO-MO-HO", "cot": "Số", "so_o": 2}]         # Đ4: số Ô mơ hồ theo cột gốc (cột ⛔ bằng chứng US/VN)
    tien = mini('01/09/2026,a,b,"1.234",,c')
    _, d2 = ch.chuan_hoa(tien, ban_mini())
    assert d2["canh_bao"] == [{"ma": "W-SO-MO-HO", "cot": "Nợ", "so_o": 1}] and d2["ket"] == "XANH"   # cột tiền cũng được kể tên
    us = mini('01/09/2026,a,b,"500,000",,c')                                      # `500,000` = bằng chứng US ⇒ HẾT mơ hồ
    _, d3 = ch.chuan_hoa(us, ban_mini())
    assert d3["canh_bao"] == [] and d3["dang_so"]["Nợ"] == "US"


def test_R1_01_khong_o_mo_ho_thi_canh_bao_rong():
    _, d = ch.chuan_hoa(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"))
    assert d["mo_ho_so"] == 0 and d["canh_bao"] == []                             # fixture (a): cả hai cột tiền có bằng chứng US ⇒ ⛔ mơ hồ
    assert d["dang_so"] == {"Credit": "US", "Debit": "US"}                         # khoá = TÊN CỘT GỐC
    _, d0 = ch.chuan_hoa(mini("01/09/2026,SO-1,b,1234567.89,,c"), ban_mini())
    assert d0["mo_ho_so"] == 0 and d0["canh_bao"] == []                           # Đ3: nhánh rỗng có bài


def test_R1_02_nhanh_dong_co_tien_bi_loai_chi_mot_minh_bat_duoc_o_tien_0_00_bi_xoa():
    """Ca CHỈ nhánh đếm dòng có tiền bắt: ô `0.00` bị xoá ở RI, đủ số dòng, Σ không đổi ⇒ đúng `["R-ANHXA-07"]`."""
    nd = mini("01/09/2026,a,b,0.00,,c", "01/09/2026,a,b,100,,c")
    csv_ri, d = ch.chuan_hoa(nd, ban_mini())
    assert d["ket"] == "XANH" and d["so_dong_co_tien_goc"] == d["so_dong_co_tien_ri"] == 2
    h, hang = doc_ri(csv_ri)
    hang[0]["PS Nợ"] = ""                                                         # xoá đúng ô 0.00
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(h)
    for x in hang:
        w.writerow([x[c] for c in h])
    r = dc.doi_chieu(nd, ban_mini(), b.getvalue())
    assert r["luat"] == ["R-ANHXA-07"], r                                          # 05/06 KHÔNG bắn (Σ 100.00 = 100): chỉ nhánh đếm
    assert r["so_dong_goc"] == r["so_dong_ri"] + r["so_dong_rong"]                # nhánh đếm số dòng KHÔNG bắn
    assert r["so_dong_co_tien_goc"] - r["so_dong_co_tien_ri"] == 1
    assert r["sigma"]["no_mong"] == "100.00" and r["sigma"]["no_ri"] == "100"


@pytest.mark.parametrize("sua", [{"ho": []}, {"ho": {"a": 1}}, {"ho": 5}, {"quy_tac_dau": ["SD-1"]}, {"quy_tac_dau": {"SD-1": 1}},
                                 {"quy_tac_dau": 7}])
def test_R1_06_truong_la_kieu_list_dict_so_do_R_ANHXA_09_khong_nem_ngoai_le(sua):
    nd = mini("01/09/2026,a,b,1,,c")
    csv_ri, d = ch.chuan_hoa(nd, ban_mini(**sua))
    assert csv_ri == "" and d["ket"] == "DO" and d["luat"] == ["R-ANHXA-09"], (sua, d)
    r = dc.doi_chieu(nd, ban_mini(**sua), "")                                      # đường độc lập cũng ⛔ ném
    assert r["ket"] == "DO" and r["luat"] == ["R-ANHXA-09"], (sua, r)


# ───────────────────────────── AC-A3 · đột biến ⇒ doi_chieu ĐỎ ─────────────────────────────
def doi_dau_SD4(monkeypatch):
    """Đột biến: hệ số SD-4 ở `quy_tac_dau` đổi `−Có` thành `+Có` (đúng lỗi AC-A3). Chỉ thay hàm áp, ⛔ đụng bảng đại số."""
    goc = qt.ap_quy_tac_dau

    def hong(ma, no, co, x=None):
        if ma == "SD-4":
            return no, co                                    # BUG: quên đổi dấu vế Có
        return goc(ma, no, co, x)

    monkeypatch.setattr(ch, "ap_quy_tac_dau", hong)


def test_AC_A3_doi_he_so_SD4_trong_quy_tac_dau_thi_doi_chieu_do_R_ANHXA_06(monkeypatch):
    # nền: bản đúng ⇒ XANH (mong); đột biến ⇒ ĐỎ (mong) — cả hai chiều (Đ5)
    _, xanh = ch.chuan_hoa(tep("bank_transactions_sd4.csv"), ban("bank_sd4.json"), BANG_TRA)
    assert xanh["ket"] == "XANH" and xanh["luat"] == []
    doi_dau_SD4(monkeypatch)
    _, do = ch.chuan_hoa(tep("bank_transactions_sd4.csv"), ban("bank_sd4.json"), BANG_TRA)
    assert do["ket"] == "DO"
    assert do["luat"] == ["R-ANHXA-06"], do["luat"]                              # CHỈ Σ Có lệch; Σ Nợ vẫn khớp
    assert do["sigma"]["co_mong"] != do["sigma"]["co_ri"] and do["sigma"]["no_mong"] == do["sigma"]["no_ri"]


def test_AC_A3_dot_bien_SD1_lat_hai_ve_thi_do_ca_R_ANHXA_05_va_06(monkeypatch):
    goc = qt.ap_quy_tac_dau
    monkeypatch.setattr(ch, "ap_quy_tac_dau", lambda ma, no, co, x=None: goc("SD-2" if ma == "SD-1" else ma, no, co, x))
    _, d = ch.chuan_hoa(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), BANG_TRA)
    assert d["ket"] == "DO" and d["luat"] == ["R-ANHXA-05", "R-ANHXA-06"]


def test_AC_A3_doi_chieu_doc_lap_bat_duoc_ca_khi_chuan_hoa_va_quy_tac_deu_sai_cung_chieu(monkeypatch):
    """Đ4: nếu A4 dùng CHUNG nguồn với bộ áp dấu thì đột biến này xanh giả. Ở đây bảng đại số là nguồn khác ⇒ ĐỎ."""
    doi_dau_SD4(monkeypatch)
    csv_ri, _ = ch.chuan_hoa(tep("bank_transactions_sd4.csv"), ban("bank_sd4.json"), BANG_TRA)
    d = dc.doi_chieu(tep("bank_transactions_sd4.csv"), ban("bank_sd4.json"), csv_ri)       # gọi THẲNG đường độc lập
    assert d["ket"] == "DO" and "R-ANHXA-06" in d["luat"]


# ───────────────────────────── AX3 · đối chiếu độc lập ─────────────────────────────
def ri_dung() -> str:
    return ch.chuan_hoa(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), BANG_TRA)[0]


def test_doi_chieu_XANH_tren_ri_dung_dem_dung_nhan_dan_va_so_dong_co_tien():
    d = dc.doi_chieu(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), ri_dung())
    assert d["ket"] == "XANH" and d["luat"] == []
    assert (d["so_dong_goc"], d["so_dong_ri"], d["so_dong_rong"]) == (25, 24, 1)
    assert d["so_dong_co_tien_goc"] == d["so_dong_co_tien_ri"] == 20             # mong: 24 − 4 dòng (i % 5 = 4 ⇒ i = 4·9·14·19) không tiền
    assert set(d["sigma"]) == {"no_mong", "no_ri", "co_mong", "co_ri"}


def test_doi_chieu_R_ANHXA_07_mat_mot_dong_co_tien_do():
    lines = ri_dung().splitlines(keepends=True)
    cat = lines[:2] + lines[3:]                                                   # bỏ dòng dữ liệu thứ 2 (có tiền)
    d = dc.doi_chieu(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), "".join(cat))
    assert d["ket"] == "DO" and "R-ANHXA-07" in d["luat"]
    assert d["so_dong_ri"] == 23 and d["so_dong_co_tien_goc"] - d["so_dong_co_tien_ri"] == 1
    assert {"R-ANHXA-05", "R-ANHXA-06"} & set(d["luat"])                          # Σ cũng lệch (dòng ấy mang tiền)


def test_doi_chieu_R_ANHXA_07_mat_dong_khong_tien_van_do_vi_so_dong_lech():
    lines = ri_dung().splitlines(keepends=True)
    idx = next(i for i, l in enumerate(lines[1:], 1) if ",,,,," in l and l.count("FAKE-REF") == 1 and ',"' not in l and l.split(",")[4] == "" and l.split(",")[5] == "")
    cat = lines[:idx] + lines[idx + 1:]
    d = dc.doi_chieu(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), "".join(cat))
    assert d["ket"] == "DO" and d["luat"] == ["R-ANHXA-07"]                       # chỉ 07: Σ không đổi (dòng không tiền)
    assert d["sigma"]["no_mong"] == d["sigma"]["no_ri"]


def test_doi_chieu_R_ANHXA_07_ri_thua_mot_dong():
    van = ri_dung() + ",".join([""] * 29) + "\n"
    d = dc.doi_chieu(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), van)
    assert d["ket"] == "DO" and "R-ANHXA-07" in d["luat"] and d["so_dong_ri"] == 25


def test_doi_chieu_dung_sai_0_lech_mot_dong_xu_la_do_R_ANHXA_05():
    h, hang = doc_ri(ri_dung())
    sua = next(x for x in hang if x["PS Nợ"])
    sua["PS Nợ"] = str(D(sua["PS Nợ"]) + D("0.01"))
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(h)
    for x in hang:
        w.writerow([x[c] for c in h])
    d = dc.doi_chieu(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), b.getvalue())
    assert d["ket"] == "DO" and d["luat"] == ["R-ANHXA-05"]                       # dung sai 0: lệch 0,01 cũng ĐỎ


def test_doi_chieu_R_ANHXA_09_quy_tac_ngoai_bang_dai_so():
    d = dc.doi_chieu(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json") | {"quy_tac_dau": "SD-9"}, ri_dung())
    assert d["ket"] == "DO" and d["luat"] == ["R-ANHXA-09"]


def test_doi_chieu_ri_rong_khong_do_duoc_la_DO_khong_phai_XANH():
    d = dc.doi_chieu(tep("bank_transactions_sd1.csv"), ban("bank_sd1.json"), "")
    assert d["ket"] == "DO" and "R-ANHXA-07" in d["luat"]                         # Đ3/Đ5: tập RI rỗng ⇒ ĐỎ


def test_doi_chieu_tep_goc_khong_co_dong_du_lieu_la_XANH_0_bang_0_nhung_dem_ghi_ro_mau_so_0():
    nd = mini()                                                                   # chỉ tiêu đề
    csv_ri, d = ch.chuan_hoa(nd, ban_mini())
    assert d["so_dong_goc"] == 0 and d["ket"] == "XANH"                           # kết quả (ghi rõ), ⛔ nền: mẫu số 0
    assert d["sigma"]["no_mong"] == "0" == d["sigma"]["no_ri"]


# ───────────────────────────── canh cấu trúc ─────────────────────────────
def goc_import(duong: str) -> set[str]:
    cay = ast.parse((GOC / duong).read_text(encoding="utf-8"))
    r: set[str] = set()
    for n in ast.walk(cay):
        if isinstance(n, ast.Import):
            r |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            r |= {(n.module or "") + "." + a.name for a in n.names} | {n.module or ""}
    return r


def test_doi_chieu_tep_khong_import_chuan_hoa_hay_quy_tac_dau_duong_doc_lap():
    nguon = (GOC / "fls/nap_csv/doi_chieu_tep.py").read_text(encoding="utf-8")
    imp = goc_import("fls/nap_csv/doi_chieu_tep.py")
    assert imp, imp                                                                # Đ3: tập import ≠ rỗng
    xau = [i for i in imp if "chuan_hoa" in i or "quy_tac_dau" in i]
    assert xau == [], xau
    assert "importlib" not in nguon and "__import__" not in nguon                 # ⛔ import vòng bằng chuỗi


def test_bai_canh_doc_lap_CAN_duoc_chen_import_thi_do():
    """Đ5: cổng mới phải chứng minh ĐỎ — chạy cùng phép canh trên một bản có `from … import quy_tac_dau`."""
    cay = ast.parse("from fls.nap_csv.quy_tac_dau import ap_quy_tac_dau\n")
    imp = {(n.module or "") + "." + a.name for n in ast.walk(cay) if isinstance(n, ast.ImportFrom) for a in n.names}
    assert [i for i in imp if "quy_tac_dau" in i]


@pytest.mark.parametrize("duong", ["fls/nap_csv/chuan_hoa.py", "fls/nap_csv/doi_chieu_tep.py", "fls/nap_csv/nhan_khuon.py",
                                    "fls/nap_csv/quy_tac_dau.py"])
def test_AX1_7_khong_float_va_khong_cham_tang_kho(duong):
    nguon = (GOC / duong).read_text(encoding="utf-8")
    assert nguon                                                                   # Đ3
    assert "float(" not in nguon                                                   # mong: 0
    imp = goc_import(duong)
    assert not [i for i in imp if i.startswith(("fls.db", "fls.repo", "psycopg", "sqlalchemy"))], imp


# ───────────────────────────── lỗi đo thật #3: dạng số THEO CỘT (US / VN) ─────────────────────────────
def hang_so(*cell: str) -> bytes:
    return mini(*[f'01/09/2026,a,b,"{c}",,x' for c in cell])


def test_dang3_cot_US_1_234_la_thap_phan_khong_phai_nghin_va_khong_canh_bao():
    nd = hang_so("50,000,000", "1.234", "1206.35")
    csv_ri, d = ch.chuan_hoa(nd, ban_mini())
    _, hang = doc_ri(csv_ri)
    assert [h["PS Nợ"] for h in hang] == ["50000000", "1.234", "1206.35"]           # ⛔ 1234
    assert d["dang_so"] == {"Có": None, "Nợ": "US"} and d["canh_bao"] == [] and d["mo_ho_so"] == 0
    assert d["ket"] == "XANH" and d["sigma"]["no_mong"] == d["sigma"]["no_ri"] == "50001207.584"


def test_dang3_cot_VN_1_234_la_nghin():
    nd = hang_so("1.234.567", "1.234", "12,5")
    csv_ri, d = ch.chuan_hoa(nd, ban_mini())
    _, hang = doc_ri(csv_ri)
    assert [h["PS Nợ"] for h in hang] == ["1234567", "1234", "12.5"]
    assert d["dang_so"] == {"Có": None, "Nợ": "VN"} and d["canh_bao"] == [] and d["ket"] == "XANH"


def test_dang3_cot_tron_US_va_VN_do_R_ANHXA_08_nem_cot():
    csv_ri, d = ch.chuan_hoa(hang_so("1,234,567", "1.234.567"), ban_mini())
    assert d["ket"] == "DO" and "R-ANHXA-08" in d["luat"]
    assert d["dang_so_xung"] == {"Nợ": {"US": 1, "VN": 1}}                           # nêu CỘT + số ô bằng chứng, ⛔ giá trị
    assert "1,234,567" not in json.dumps(d, ensure_ascii=False)


def test_dang3_cot_khong_bang_chung_giu_hanh_vi_cu_va_canh_bao_nhu_cu():
    csv_ri, d = ch.chuan_hoa(hang_so("1.234", "5"), ban_mini())
    _, hang = doc_ri(csv_ri)
    assert hang[0]["PS Nợ"] == "1234"                                                # cũ: coi là nghìn
    assert d["dang_so"] == {"Có": None, "Nợ": None} and d["canh_bao"] == [{"ma": "W-SO-MO-HO", "cot": "Nợ", "so_o": 1}]


def test_dang3_moi_cot_tien_suy_rieng_Co_US_No_VN_khong_lan_nhau():
    nd = mini('01/09/2026,a,b,"1.234.567","1,234.5",x', '01/09/2026,a,b,"1.234","1.234",x')
    csv_ri, d = ch.chuan_hoa(nd, ban_mini())
    _, hang = doc_ri(csv_ri)
    assert d["dang_so"] == {"Có": "US", "Nợ": "VN"}
    assert [(h["PS Nợ"], h["PS Có"]) for h in hang] == [("1234567", "1234.5"), ("1234", "1.234")]


def test_dang3_SD5_cot_tien_co_dau_cung_suy_theo_cot():
    b = ban_mini(quy_tac_dau="SD-5", cot_no=None, cot_co=None, cot_tien_co_dau="Nợ")
    csv_ri, d = ch.chuan_hoa(hang_so("1,250,000", "-1.234"), b)
    _, hang = doc_ri(csv_ri)
    assert (hang[0]["PS Nợ"], hang[1]["PS Có"]) == ("1250000", "1.234") and d["dang_so"] == {"Nợ": "US"}


def test_dang3_doi_chieu_doc_lap_cung_suy_theo_cot_bat_RI_doc_sai_1000_lan():
    nd = hang_so("50,000,000", "1.234")
    csv_ri, _ = ch.chuan_hoa(nd, ban_mini())
    r = dc.doi_chieu(nd, ban_mini(), csv_ri)
    assert r["ket"] == "XANH" and r["sigma"]["no_mong"] == "50000001.234"
    sai = csv_ri.replace(",1.234,", ",1234,")                                         # RI đọc sai ×1000
    assert sai != csv_ri
    r2 = dc.doi_chieu(nd, ban_mini(), sai)
    assert r2["ket"] == "DO" and "R-ANHXA-05" in r2["luat"]


def test_dang3_dot_bien_bo_suy_dang_o_chuan_hoa_thi_doi_chieu_do_R_ANHXA_05(monkeypatch):
    """Đột biến: `chuan_hoa` ⛔ suy dạng (như trước sửa) ⇒ `1.234` bị đọc 1234; đường ĐỘC LẬP vẫn suy US ⇒ Σ lệch ⇒ ĐỎ."""
    monkeypatch.setattr(ch, "suy_dang_so", lambda g: (None, 0, 0))
    nd = hang_so("50,000,000", "1.234")
    csv_ri, d = ch.chuan_hoa(nd, ban_mini())
    assert d["ket"] == "DO" and "R-ANHXA-05" in d["luat"]
