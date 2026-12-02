# -*- coding: utf-8 -*-
"""4A1 · A1-04 + A1-01 + A1-09/10/11 — RI THEO `hop_dong_4a.RI_*` của từng họ (WO-449 · rules v2 §3).

⭐ Dữ liệu 100% BỊA rõ ràng (`SYN…` · `FAKE-…` · `giả`): ⛔ giá trị thật · ⛔ số TK · ⛔ tên người vào repo (C-04).
⭐ Đ3: mọi phép đếm khai mẫu số. Đ5: `mong` cạnh phép so. Tiền: Decimal.
Chuỗi bài: `de_xuat(ncc=None)` (heuristic) ⇒ người duyệt (`trang_thai = DA_DUYET`) ⇒ `chuan_hoa` ⇒ `doi_chieu`.
"""
from __future__ import annotations

import csv
import io
from decimal import Decimal as D

import pytest

from fls.agent import hop_dong_4a as hd
from fls.nap_csv import chuan_hoa as ch
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import doi_chieu_tep as dc

KY = "202609"
TD_BANK = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num", "Check trùng"]


def csv_bytes(td: list[str], dong: list[list[str]]) -> bytes:
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([td, *dong])
    return b.getvalue().encode("utf-8")


def doc_ri(csv_ri: str) -> tuple[list[str], list[dict[str, str]]]:
    r = list(csv.reader(io.StringIO(csv_ri)))
    return r[0], [dict(zip(r[0], x)) for x in r[1:]]


def duyet(nd: bytes, ho: str, ten: str = "x.csv", **chon) -> dict:
    """Heuristic ⇒ người DUYỆT (đổi trạng thái; nội dung giữ nguyên) · `chon` = ô HANG do NGƯỜI chọn (`Loại sổ` · `Nhóm`)."""
    b = dx.de_xuat(nd, ten, KY, None, ho=ho)
    b["trang_thai"] = "DA_DUYET"
    for ri, gt in chon.items():
        next(c for c in b["cot"] if c["ri"] == ri.replace("_", " "))["gia_tri"] = gt
    return b


BANK = csv_bytes(TD_BANK, [
    ["09/01/2026", "giao dịch giả A", "VND", "1,000", "", "FAKE-1", "R | SYNA_alpha", "1", "OK"],
    ["09/02/2026", "giao dịch giả B", "VND", "", "2,500.50", "FAKE-2", "R | SYNA_beta", "2", ""],
    ["09/13/2026", "giao dịch giả C", "USD", "30.25", "", "FAKE-3", "R | SYNB_gamma", "3", ""],
])


# ───────────────────────────── A1-04 · bank ─────────────────────────────
def test_bank_ra_dung_tieu_de_hop_dong_RI_TIEN():
    csv_ri, d = ch.chuan_hoa(BANK, duyet(BANK, "bank"))
    h, hang = doc_ri(csv_ri)
    assert tuple(h) == hd.RI_TIEN and len(h) == 10                           # Đ4: 10 = cột của RI_TIEN
    assert d["ket"] == "XANH" and d["luat"] == [], d
    assert len(hang) == 3                                                    # mẫu số ≠ 0


def test_A1_04_tai_khoan_la_NGUYEN_chuoi_source_va_ma_tk_la_regex_so_la_112():
    h, hang = doc_ri(ch.chuan_hoa(BANK, duyet(BANK, "bank"))[0])
    assert [x["Tài khoản"] for x in hang] == ["R | SYNA_alpha", "R | SYNA_beta", "R | SYNB_gamma"]
    assert [x["Mã TK"] for x in hang] == ["SYNA", "SYNA", "SYNB"]
    assert {x["Sổ"] for x in hang} == {"112"}
    assert [x["Num"] for x in hang] == ["1", "2", "3"]
    assert [x["Số chứng từ"] for x in hang] == ["FAKE-1", "FAKE-2", "FAKE-3"]
    assert hang[0]["Ngày chứng từ"] == "2026-09-01"                          # A1-05c: ngày ra YYYY-MM-DD


def test_A1_04_hai_source_khac_nhau_cung_ma_tk_giu_hai_tai_khoan():
    """Bài đòi hỏi của WO-449 §2.2: tệp tổng hợp 2 Source khác nhau cùng Mã TK ⇒ `Tài khoản` KHÁC nhau, `Mã TK` GIỐNG nhau."""
    _, hang = doc_ri(ch.chuan_hoa(BANK, duyet(BANK, "bank"))[0])
    assert hang[0]["Mã TK"] == hang[1]["Mã TK"] == "SYNA"
    assert hang[0]["Tài khoản"] != hang[1]["Tài khoản"]
    assert len({x["Tài khoản"] for x in hang}) == 3 and len({x["Mã TK"] for x in hang}) == 2


def test_A1_04_ban_de_xuat_KHONG_ghi_regex_vao_tai_khoan():
    b = dx.de_xuat(BANK, "x.csv", KY, None, ho="bank")
    theo_ri = {c["ri"]: c for c in b["cot"]}
    assert theo_ri["Tài khoản"]["phep"] == "CHON" and theo_ri["Tài khoản"]["goc"] == "Source"
    assert theo_ri["Mã TK"]["phep"] == "TRICH" and theo_ri["Mã TK"]["mau"] == "TK_TU_SOURCE" and theo_ri["Mã TK"]["goc"] == "Source"
    assert theo_ri["Sổ"] == {"ri": "Sổ", "phep": "HANG", "gia_tri": "112"}
    assert not [c for c in b["cot"] if c["phep"] == "TRICH" and c["ri"] == "Tài khoản"]


def test_A1_04_source_khong_khop_regex_ma_tk_rong_va_dem_khong_do():
    nd = csv_bytes(TD_BANK, [["09/01/2026", "giả", "VND", "1,000", "", "FAKE-1", "R | SYNA_alpha", "1", ""],
                             ["09/02/2026", "giả", "VND", "2,000", "", "FAKE-2", "Sheet linh tinh", "2", ""]])
    csv_ri, d = ch.chuan_hoa(nd, duyet(nd, "bank"))
    _, hang = doc_ri(csv_ri)
    assert [x["Mã TK"] for x in hang] == ["SYNA", ""] and hang[1]["Tài khoản"] == "Sheet linh tinh"
    assert d["trich_khong_khop"] == {"Source": 1}                            # mong: 1/2 ô Source ⛔ khớp
    assert {"ma": "R-A1-TK", "cot": "Source", "so_o": 1} in d["canh_bao"]
    assert d["ket"] == "XANH"                                                # A1-04: Mã TK rỗng + đếm, ⛔ chặn


def test_doi_chieu_bank_RI_moi_sigma_khop_tay():
    csv_ri, d = ch.chuan_hoa(BANK, duyet(BANK, "bank"))
    assert d["sigma"] == {"no_mong": "1030.25", "co_mong": "2500.50", "no_ri": "1030.25", "co_ri": "2500.50"}   # 1000 + 30,25 · 2500,50 (BẰNG TAY)
    assert (d["so_dong_goc"], d["so_dong_ri"], d["so_dong_rong"]) == (3, 3, 0)


# ───────────────────────────── A1-01/A1-04 · cash ─────────────────────────────
TD_CASH = TD_BANK + ["Check trùng_Reference number", "Month"]
CASH = csv_bytes(TD_CASH, [
    ["09/01/2026", "chi giả A", "VND", "", "1,500", "PC0001", "R | SYNC_cash", "1", "", "", "9"],
    ["09/02/2026", "thu giả B", "VND", "2,000", "", "PT0002", "R | SYNC_cash", "2", "", "", "9"],
])


def test_cash_so_la_111_ngay_luon_MM_dd_yyyy_va_tieu_de_RI_TIEN():
    b = duyet(CASH, "cash")
    ngay = next(c for c in b["cot"] if c["ri"] == "Ngày chứng từ")
    assert ngay["thu_tu"] == "MD"                                            # A1-05c: script ghi `MM/dd/yyyy`, ⛔ suy lại
    h, hang = doc_ri(ch.chuan_hoa(CASH, b)[0])
    assert tuple(h) == hd.RI_TIEN
    assert {x["Sổ"] for x in hang} == {"111"} and hang[0]["Ngày chứng từ"] == "2026-09-01"
    assert hang[0]["Tài khoản"] == "R | SYNC_cash" and hang[0]["Mã TK"] == "SYNC"


def test_cash_ngay_MD_do_ap_cot_co_dinh_ghi_de_ca_khi_nguon_gan_sai_va_ly_do_nói_ro():
    b = dx.de_xuat(CASH, "x.csv", KY, None, ho="cash")
    assert "cố định MD" in b["ly_do"]["Ngày chứng từ"]
    cot = dx.ap_cot_co_dinh("cash", [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Transaction date", "thu_tu": "DM"}])
    assert next(c for c in cot if c["ri"] == "Ngày chứng từ")["thu_tu"] == "MD"                        # ghi ĐÈ (mô hình trả DM)
    assert {"ri": "Sổ", "phep": "HANG", "gia_tri": "111"} in cot
    bank = dx.ap_cot_co_dinh("bank", [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Transaction date", "thu_tu": "DM"}])
    assert next(c for c in bank if c["ri"] == "Ngày chứng từ")["thu_tu"] == "DM" and {"ri": "Sổ", "phep": "HANG", "gia_tri": "112"} in bank


def test_ban_bank_cash_so_sai_hoac_thieu_la_09_ban_cu_phien_ban_la_09():
    for ho, nd in (("bank", BANK), ("cash", CASH)):
        b = duyet(nd, ho)
        assert ch.chuan_hoa(nd, b)[1]["ket"] == "XANH", ho
        sai = {"bank": "111", "cash": "112"}[ho]
        b1 = duyet(nd, ho)
        next(c for c in b1["cot"] if c["ri"] == "Sổ")["gia_tri"] = sai                         # bank mang Sổ 111 (hoặc ngược lại)
        assert ch.chuan_hoa(nd, b1)[1]["luat"] == ["R-ANHXA-09"], ho
        b2 = duyet(nd, ho)
        b2["cot"] = [c for c in b2["cot"] if c["ri"] != "Sổ"]
        assert ch.chuan_hoa(nd, b2)[1]["luat"] == ["R-ANHXA-09"], ho
    for v in (1, 3, None, "2"):
        bv = duyet(BANK, "bank")
        bv["phien_ban_luoc_do"] = v
        assert ch.chuan_hoa(BANK, bv)[1]["luat"] == ["R-ANHXA-09"], v                           # ⛔ áp bản lược đồ cũ/lạ — người duyệt LẠI


def test_cash_ngay_dang_DM_la_ngoai_dang_08_khong_doc_lang():
    nd = csv_bytes(TD_CASH, [["25/09/2026", "x", "VND", "", "1,500", "PC0001", "R | SYNC_cash", "1", "", "", "9"]])
    csv_ri, d = ch.chuan_hoa(nd, duyet(nd, "cash"))
    assert d["ket"] == "DO" and "R-ANHXA-08" in d["luat"] and d["o_ngoai_dang"] == {"Transaction date": 1}


def test_bank_va_cash_cung_khuon_thi_may_khong_chac_ho_khi_khong_duoc_chon():
    """A1-01: ⛔ mặc định bank. Hai họ cùng RI_TIEN, cùng tiêu đề thô ⇒ hoà ⇒ `ho_chac = False`."""
    b = dx.de_xuat(BANK, "x.csv", KY, None)
    assert b["canh"]["ho_chac"] is False and "họ chưa chắc" in b["ly_do"]["*"]


# ───────────────────────────── A1-09 · p100 ─────────────────────────────
TD_PM = ["Timestamp", "Email Address", "Loại giao dịch (Payment Type)", "ID PELine - Nội dung PE (Advance)",
         "ID PELine - Nội dung PE (Urgent)", "ID PILine - Nội dung PI", "Pháp nhân thanh toán", "Nội dung giao dịch nhập khi lập lệnh ở bank",
         "Đơn vị tiền tệ (Currency)", "Tổng số tiền thanh toán (Transaction Amount)", "Ngân hàng", "Chi nhánh", "Số tài khoản", "Tên tài khoản",
         "Ghi chú (nếu có)", "ID PMSlip", "ID PMLine", "ID PESlip", "ID PELine", "ID PISlip", "ID PILine", "Budget Code (HDCode)",
         "Chủ dự toán (CDT1)", "Chủ dự toán *", "Status_Final", "Reference number", "Status_Log", "Check trùng ID PMLine"]


def dong_pm(i: int, tien: str, ref: str) -> list[str]:
    d = [""] * len(TD_PM)
    d[0], d[1], d[2] = f"09/0{i}/2026 10:00:00", f"nguoi{i}@example.invalid", "Thanh toán (Regular)"
    d[8], d[9] = "VND", tien
    d[15], d[16], d[17], d[18] = f"PM0000{i}", f"PM0000{i}-1", f"PE0000{i}", f"PE0000{i}-1"
    d[21], d[22], d[24], d[25] = "SYN-HD1", "SYN-CDT1", "Approve", ref
    return d


PM = csv_bytes(TD_PM, [dong_pm(1, "1,000,000", "FAKE-1"), dong_pm(2, "250,000.5", "")])


def test_p100_ra_dung_RI_P100_bo_email_va_moi_o_la_chu_duoc_doc_ra_so():
    csv_ri, d = ch.chuan_hoa(PM, duyet(PM, "p100"))
    h, hang = doc_ri(csv_ri)
    assert tuple(h) == hd.RI_P100 and len(h) == 19
    assert d["ket"] == "XANH", d
    assert [x["ID PMLine"] for x in hang] == ["PM00001-1", "PM00002-1"]
    assert [x["Tổng số tiền thanh toán (Transaction Amount)"] for x in hang] == ["1000000", "250000.5"]
    assert "Email Address" in d["bo_cam"] and "nguoi1@example.invalid" not in csv_ri
    assert d["sigma"] == {"tong_mong": "1250000.5", "tong_ri": "1250000.5"}


# ───────────────────────────── pe · pi (họ mới, D5) ─────────────────────────────
TD_PE = ["Timestamp", "Email Address", "Loại giao dịch (Transaction Type)", "Loại giao dịch (Payment Type)", "Mã đối tác (ID Payee)",
         "Mã đối tác (ID Payer)", "Chủ dự toán (CDT1)", "Chủ dự toán *", "Budget Code (HDCode)", "Nội dung giao dịch", "Đơn vị tiền tệ (Currency)",
         "Tổng số tiền phát sinh (Transaction Amount)", "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ",
         "Hợp đồng (nếu có)", "Phụ lục (nếu có)", "Ghi chú (nếu có)", "ID PESlip", "ID PELine", "Số tiền cần thanh toán",
         "Thời điểm cần thanh toán", "Status_Final", "Status_Log"]


def dong_pe(i: int, tien: str) -> list[str]:
    d = [""] * len(TD_PE)
    d[1], d[3], d[4], d[6], d[8], d[10] = f"nguoi{i}@example.invalid", "Thanh toán (Regular)", f"SYNPAYEE{i}", "SYN-CDT1", "SYN-HD1", "VND"
    d[12], d[13] = "202609", "202609"
    d[17], d[18], d[19], d[21] = f"PE0000{i}", f"PE0000{i}-1", tien, "Approve"
    return d


PE = csv_bytes(TD_PE, [dong_pe(1, "5,000,000"), dong_pe(2, "120,000")])


def test_pe_ra_dung_RI_PE_ten_RI_chinh_la_tieu_de_that():
    csv_ri, d = ch.chuan_hoa(PE, duyet(PE, "pe"))
    h, hang = doc_ri(csv_ri)
    assert tuple(h) == hd.RI_PE and d["ket"] == "XANH", d
    assert hang[0]["ID PELine"] == "PE00001-1" and hang[0]["Mã đối tác (ID Payee)"] == "SYNPAYEE1"
    assert hang[0]["Loại giao dịch (Payment Type)"] == "Thanh toán (Regular)" and hang[0]["Budget Code (HDCode)"] == "SYN-HD1" and hang[0]["Chủ dự toán (CDT1)"] == "SYN-CDT1"
    assert hang[0]["Đơn vị tiền tệ (Currency)"] == "VND" and hang[0]["Thời điểm bắt đầu sử dụng dịch vụ"] == "2026-09-01"
    assert [x["Số tiền cần thanh toán"] for x in hang] == ["5000000", "120000"]
    assert d["sigma"] == {"tong_mong": "5120000", "tong_ri": "5120000"} and "nguoi1@example.invalid" not in csv_ri


TD_PI = ["Timestamp", "Email Address", "Email cấp quản lý/ liên quan PI", "Budget Code (HDCode)", "Nội dung giao dịch",
         "Đơn vị tiền tệ (Currency) *", "Tổng số tiền phát sinh (Transaction Amount)", "Thời điểm bắt đầu sử dụng dịch vụ",
         "Thời điểm kết thúc sử dụng dịch vụ", "File đính kèm: Hóa đơn", "File đính kèm: Khác", "Ghi chú (nếu có)", "Chủ dự toán (CDT1)",
         "Chủ dự toán *", "Nội dung giao dịch_PI", "Budget Code (HDCode)_PI", "ID PESlip", "ID PELine", "ID PISlip", "ID PILine",
         "Số tiền cần thanh toán", "Thời điểm cần thanh toán", "Status_Final", "Status_Log"]


def dong_pi(i: int, tien: str) -> list[str]:
    d = [""] * len(TD_PI)
    d[1], d[2], d[7], d[8] = f"a{i}@example.invalid", f"b{i}@example.invalid", "9/2026", "202609"
    d[9], d[11], d[12], d[15] = f"hoadon{i}.pdf", "ghi chú giả", "SYN-CDT1", "SYN-HD1"
    d[17], d[18], d[19], d[20], d[22] = f"PE0000{i}-1", f"PI0000{i}", f"PI0000{i}-1", tien, "Approve"
    return d


PI = csv_bytes(TD_PI, [dong_pi(1, "700,000"), dong_pi(2, "80,500")])


def test_pi_ra_dung_RI_PI_va_hai_cot_email_deu_bi_bo():
    csv_ri, d = ch.chuan_hoa(PI, duyet(PI, "pi"))
    h, hang = doc_ri(csv_ri)
    assert tuple(h) == hd.RI_PI and d["ket"] == "XANH", d
    assert hang[0]["ID PILine"] == "PI00001-1" and hang[0]["ID PELine"] == "PE00001-1" and hang[0]["Budget Code (HDCode)_PI"] == "SYN-HD1"
    assert hang[0]["Ghi chú (nếu có)"] == "ghi chú giả" and hang[0]["Chủ dự toán (CDT1)"] == "SYN-CDT1"
    assert [x["Số tiền cần thanh toán"] for x in hang] == ["700000", "80500"]    # ⛔ `Tổng số tiền phát sinh` (cột 6) — tiền PILine là số cần thanh toán
    assert set(d["bo_cam"]) == {"Email Address", "Email cấp quản lý/ liên quan PI"}
    assert "@example.invalid" not in csv_ri
    assert d["sigma"] == {"tong_mong": "780500", "tong_ri": "780500"}


# ───────────────────────────── h1000 · plt ─────────────────────────────
TD_H1000 = ["Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản", "Loại giao dịch (Payment Type)",
            "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "LE"]
H1000 = csv_bytes(TD_H1000, [["2026-09-30", "FT26273AAA111", "lương giả", "VND", "10,000,000", "", "SYN1", "Lương", "SYN-HD1", "SYN-CDT1", "SYN-LE"],
                             ["2026-09-30", "FT26273AAA111", "lương giả", "VND", "", "10,000,000", "SYN2", "Lương", "SYN-HD1", "SYN-CDT1", "SYN-LE"]])


def test_h1000_ra_dung_RI_H1000_va_loai_so_ky_luong_lay_tu_hang_va_ky_lo():
    b = duyet(H1000, "h1000", Loại_sổ="PIT")
    theo = {c["ri"]: c for c in b["cot"]}
    assert theo["Kỳ lương"] == {"ri": "Kỳ lương", "phep": "HANG", "gia_tri": "{KY}"}
    csv_ri, d = ch.chuan_hoa(H1000, b, ky="2026-09")
    h, hang = doc_ri(csv_ri)
    assert tuple(h) == hd.RI_H1000 and d["ket"] == "XANH", d
    assert {x["Kỳ lương"] for x in hang} == {"2026-09"} and {x["Loại sổ"] for x in hang} == {"PIT"}
    assert ch.chuan_hoa(H1000, b, ky="202609")[0] == csv_ri                   # `YYYYMM` (dạng `fls_lo.ky`) = `YYYY-MM`
    assert d["sigma"] == {"no_mong": "10000000", "co_mong": "10000000", "no_ri": "10000000", "co_ri": "10000000"}


def test_h1000_thieu_ky_thi_do_09_khong_dien_rong_lang():
    csv_ri, d = ch.chuan_hoa(H1000, duyet(H1000, "h1000", Loại_sổ="PIT"))
    assert csv_ri == "" and d["luat"] == ["R-ANHXA-09"]
    assert ch.chuan_hoa(H1000, duyet(H1000, "h1000", Loại_sổ="PIT"), ky="2026-13")[1]["luat"] == ["R-ANHXA-09"]


def test_h1000_loai_so_nguoi_chon_de_trong_hoac_ngoai_tap_la_09():
    b = duyet(H1000, "h1000")
    assert next(c for c in b["cot"] if c["ri"] == "Loại sổ")["gia_tri"] == ""      # đề xuất để TRỐNG — ⛔ đoán (một khuôn dùng chung NIS/INT/COM và PIT)
    assert ch.chuan_hoa(H1000, b, ky="2026-09")[1]["luat"] == ["R-ANHXA-09"]
    assert ch.chuan_hoa(H1000, duyet(H1000, "h1000", Loại_sổ="XYZ"), ky="2026-09")[1]["luat"] == ["R-ANHXA-09"]


TD_PLT = ["Số chứng từ", "Diễn giải", "Tài khoản", "Budget Code (HDCode)", "Chủ dự toán CFA1 (CDT1)", "Thời điểm bắt đầu sử dụng dịch vụ",
          "Thời điểm kết thúc sử dụng dịch vụ", "Mã đối tác (ID Payee)", "File đính kèm: Hóa đơn", "File đính kèm: Khác", "LE",
          "No Transactions Per Vendor", "ITL ID", "Đơn vị tiền tệ", "PE Amount", "PM Amount", "PE Cash Date", "PM Cash Date"]
PLT = csv_bytes(TD_PLT, [["FT26273AAA111", "SYNPAYEE1-202609-No1", "SYN1", "SYN-HD1", "SYN-CDT1", "202609", "202609", "SYNPAYEE1", "", "", "SYN-LE",
                          "1", "SYNITL-1", "VND", "1,000,000", "1,000,000", "09/15/2026", "09/15/2026"]])


def test_plt_ra_dung_RI_PLT_khoa_b_la_cot_dien_giai_cot_B():
    """[ĐO SA 02/12] `MID 3` cột B (tiêu đề `Diễn giải`) chứa khoá `<Payee>-<yyyymm>-No<n>`: 408/408 ô (tab GI)."""
    assert ch.chuan_hoa(PLT, duyet(PLT, "plt"))[1]["luat"] == ["R-ANHXA-09"]      # `Nhóm` để trống ⇒ người phải chọn
    b = duyet(PLT, "plt", Nhóm="GI")
    theo = {c["ri"]: c for c in b["cot"]}
    assert theo["Khoá B"]["goc"] == "Diễn giải" and theo["Nhóm"]["phep"] == "HANG"
    csv_ri, d = ch.chuan_hoa(PLT, b)
    h, hang = doc_ri(csv_ri)
    assert tuple(h) == hd.RI_PLT and d["ket"] == "XANH", d
    assert hang[0]["Nhóm"] == "GI" and hang[0]["Khoá B"] == "SYNPAYEE1-202609-No1" and hang[0]["PE Amount"] == "1000000" and hang[0]["PM Cash Date"] == "2026-09-15"


# ───────────────────────────── luật chung ─────────────────────────────
def test_moi_ho_4A_co_RI_va_dung_bang_hop_dong():
    assert set(hd.HO_4A) == set(ch.LUOC_DO) and len(hd.HO_4A) == 7
    assert ch.LUOC_DO["bank"] is hd.RI_TIEN and ch.LUOC_DO["cash"] is hd.RI_TIEN
    for ho, ri in (("p100", hd.RI_P100), ("pe", hd.RI_PE), ("pi", hd.RI_PI), ("h1000", hd.RI_H1000), ("plt", hd.RI_PLT)):
        assert ch.LUOC_DO[ho] is ri


@pytest.mark.parametrize("nd,ho", [(BANK, "bank"), (CASH, "cash"), (PM, "p100"), (PE, "pe"), (PI, "pi")])
def test_doi_chieu_doc_lap_xanh_khi_chuan_hoa_xanh_va_ket_cuoi_ra_dung_dong_goc(nd, ho):
    b = duyet(nd, ho)
    csv_ri, d = ch.chuan_hoa(nd, b)
    d2 = dc.doi_chieu(nd, b, csv_ri)
    assert d2["ket"] == "XANH" and d2["so_dong_goc"] == d2["so_dong_ri"] + d2["so_dong_rong"] and d2["so_dong_ri"] >= 2
    assert d["sigma"] == d2["sigma"]


# ───────────────────────────── dạng ngày/ô đo THẬT 02/12 (SA, chỉ hình dạng + số đếm) ─────────────────────────────
@pytest.mark.parametrize("o,mong", [("12/2026", "2026-12-01"), ("09/2026", "2026-09-01"), ("2026-09", "2026-09-01"), ("202609", "2026-09-01"),
                                    ("12-Sep-26", "2026-09-12"), ("9/30/2026", None)])
def test_ngay_ky_dich_vu_M_YYYY_va_YYYY_MM_ve_ngay_1_khong_doan_ngoai_dang(o, mong):
    """[ĐO SA 02/12] `PI_Unpivot` cột `Thời điểm bắt đầu`: hình `9/9999` 1.080/3.464 ô (M/YYYY) · `999999` 1.577; `MID 3` cột F `999999` 408/408.
    `a/b/YYYY` ở cột thứ tự `YMD` KHÔNG nhận (⇒ 08)."""
    nd = csv_bytes(TD_PI, [dong_pi(1, "700,000")])
    b = duyet(nd, "pi")
    next(c for c in b["cot"] if c["ri"] == "Thời điểm bắt đầu sử dụng dịch vụ")["thu_tu"] = "YMD"
    cot_goc = next(c for c in b["cot"] if c["ri"] == "Thời điểm bắt đầu sử dụng dịch vụ")["goc"]
    van = nd.decode("utf-8").replace(",9/2026,", f",{o},", 1)
    assert van != nd.decode("utf-8")                                                              # Đ3: phép thay phải CHẠM (⛔ xanh trên không đổi)
    csv_ri, d = ch.chuan_hoa(van.encode("utf-8"), b)
    if mong is None:                                                    # (6a, orchestrator 02/12) kỳ dịch vụ ở họ PHỤ pe/pi: ô lạ ⇒ RỖNG + cờ R-ANHXA-08, ⛔ chặn lô
        assert d["ket"] == "XANH" and d["o_ngoai_dang"] == {}, d
        assert {"ma": "R-ANHXA-08", "cot": cot_goc, "so_o": 1} in d["canh_bao"] and doc_ri(csv_ri)[1][0]["Thời điểm bắt đầu sử dụng dịch vụ"] == ""
    else:
        assert d["ket"] == "XANH", d
        assert doc_ri(csv_ri)[1][0]["Thời điểm bắt đầu sử dụng dịch vụ"] == mong


def test_mac_dinh_thu_tu_ngay_theo_ho_do_SA_bank_cash_p100_la_MD_pe_pi_la_YMD():
    """[ĐO SA 02/12] `Bank Transactions` A: 6.244 ô chắc MD · 0 DM · 4.732 mơ hồ; `Cash Ledger` A: 1.349 MD · 0 DM; `PM_Unpivot` A: 2.185 MD · 0 DM ⇒ ô mơ hồ
    ⇒ MD (⛔ DM). `PE`/`PI` kỳ dịch vụ `YYYYMM` ⇒ YMD."""
    mơ_hồ = tep_ngay("05/09/2026")
    for ho, nd in (("bank", mơ_hồ), ("cash", mơ_hồ)):
        ng = next(c for c in dx.de_xuat(nd, "x.csv", KY, None, ho=ho)["cot"] if c["ri"] == "Ngày chứng từ")
        assert ng["thu_tu"] == "MD", ho
    for ho, nd, ri in (("pe", PE, "Thời điểm bắt đầu sử dụng dịch vụ"), ("pi", PI, "Thời điểm bắt đầu sử dụng dịch vụ")):
        assert next(c for c in dx.de_xuat(nd, "x.csv", KY, None, ho=ho)["cot"] if c["ri"] == ri)["thu_tu"] == "YMD", ho
    pm = dx.de_xuat(csv_bytes(TD_PM, [dong_pm(1, "1,000", "FAKE-1")]), "x.csv", KY, None, ho="p100")
    assert next(c for c in pm["cot"] if c["ri"] == "Timestamp")["thu_tu"] == "MD"


def tep_ngay(ngay: str) -> bytes:
    return csv_bytes(TD_BANK, [[ngay, "giả", "VND", "1,000", "", "FAKE-1", "R | SYNA_alpha", "1", ""]])


PLT_LA = csv_bytes(TD_PLT, [
    ["FT26273AAA111", "SYNPAYEE1-202609-No1", "SYN1", "SYN-HD1", "SYN-CDT1", "202609", "202609", "SYNPAYEE1", "", "", "SYN-LE",
     "1", "SYNITL-1", "VND", "1,000,000", "Chưa có lệnh chi", "15/09/2026", "0"],
    ["FT26273AAA112", "SYNPAYEE2-202609-No1", "SYN2", "SYN-HD1", "SYN-CDT1", "202609", "202609", "SYNPAYEE2", "", "", "SYN-LE",
     "1", "SYNITL-2", "VND", "2,500.5", "900000.5", "12-Sep-26", "Chưa có lệnh chi"]])


def test_plt_o_tien_va_ngay_la_khong_co_chu_so_thanh_rong_kem_co_dem_khong_do():
    """[ĐO SA 02/12] `MID 3` cột `PM Amount`: 176/421 ô là chữ giữ chỗ; `PE/PM Cash Date`: 90/421 chữ + 160 ô `0` ⇒ ĐỎ 08 sẽ chặn MỌI lô PLT ⇒ ô
    KHÔNG có chữ số (hoặc ngày dài ≤ 1 ký tự) ⇒ RỖNG + cờ `W-O-CHU` (đếm), ⛔ đỏ. Ô CÓ chữ số mà sai dạng vẫn ĐỎ 08."""
    b = duyet(PLT_LA, "plt", Nhóm="GI")
    csv_ri, d = ch.chuan_hoa(PLT_LA, b)
    assert d["ket"] == "XANH", d
    _, hang = doc_ri(csv_ri)
    assert [x["PM Amount"] for x in hang] == ["", "900000.5"] and [x["PE Amount"] for x in hang] == ["1000000", "2500.5"]
    assert [x["PE Cash Date"] for x in hang] == ["2026-09-15", "2026-09-12"] and [x["PM Cash Date"] for x in hang] == ["", ""]
    assert {"ma": "W-O-CHU", "cot": "PM Amount", "so_o": 1} in d["canh_bao"] and {"ma": "W-O-CHU", "cot": "PM Cash Date", "so_o": 2} in d["canh_bao"]
    assert "Chưa có lệnh chi" not in csv_ri and "Chưa có lệnh chi" not in str(d)                     # ⛔ giá trị ô trong báo cáo
    xau = PLT_LA.replace(b"900000.5", b"9.0.0")                                                       # CÓ chữ số mà sai dạng ⇒ ĐỎ 08
    d2 = ch.chuan_hoa(xau, b)[1]
    assert d2["ket"] == "DO" and d2["o_ngoai_dang"] == {"PM Amount": 1}


def test_ho_khac_plt_o_chu_van_do_08_khong_noi_long():
    td = ["Timestamp", "Reference number", "ID PMSlip", "ID PMLine", "Status_Final", "Đơn vị tiền tệ (Currency)", "Tổng số tiền thanh toán (Transaction Amount)"]
    nd = csv_bytes(td, [["01/09/2026", "FAKE-1", "PM1", "PM1-1", "Approve", "VND", "chưa có"]])
    d = ch.chuan_hoa(nd, duyet(nd, "p100"))[1]
    assert d["ket"] == "DO" and d["o_ngoai_dang"] == {"Tổng số tiền thanh toán (Transaction Amount)": 1}
