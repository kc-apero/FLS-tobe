# -*- coding: utf-8 -*-
"""4A1 · A1-13 — lưới GIAO DỊCH của lô (`fls/nap_csv/luoi_giao_dich.py`): một lưới mọi dòng RI, 11 cột cố định, chỉ đọc.

Dữ liệu BỊA (`SYN…` · `FAKE-…`). Σ tính BẰNG TAY. Đ3: mẫu số khai. Đ5: `mong` cạnh phép so; phép phá phải ĐỎ."""
from __future__ import annotations

import csv
import io

import pytest

from fls.agent import hop_dong_4a as hd
from fls.nap_csv import chuan_hoa as ch
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import luoi_giao_dich as lg

KY = "202609"
TD = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num"]


def tep(dong, td=TD) -> bytes:
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([td, *dong])
    return b.getvalue().encode("utf-8")


def ri_cua(nd: bytes, ho: str, ky: str | None = None, **chon):
    b = dx.de_xuat(nd, "x.csv", KY, None, ho=ho)
    b["trang_thai"] = "DA_DUYET"
    for ri, gt in chon.items():
        next(c for c in b["cot"] if c["ri"] == ri.replace("_", " "))["gia_tri"] = gt
    csv_ri, d = ch.chuan_hoa(nd, b, ky=ky)
    assert d["ket"] == "XANH", d
    return csv_ri, d


BANK = tep([["09/01/2026", "giả A", "VND", "1,000", "", "FT26244AAA111", "R | SYNA_a", "1"],
            ["09/02/2026", "giả B", "VND", "", "2,500.50", "FAKE-2", "R | SYNA_b", "2"],
            ["09/03/2026", "giả C", "USD", "30.25", "", "FAKE-3", "Sheet lạ", "3"]])


def test_co_mot_luoi_11_cot_co_dinh_dung_thu_tu():
    assert lg.COT_LUOI == ("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản", "Họ", "Tệp", "Dòng gốc", "Trạng thái")
    assert len(lg.COT_LUOI) == 11 and lg.COT_7 == lg.COT_LUOI[:7]
    csv_ri, _ = ri_cua(BANK, "bank")
    r = lg.dung_luoi([{"ten": "a.csv", "csv_ri": csv_ri}])
    assert r["cot"] == list(lg.COT_LUOI) and all(len(x) == 11 for x in r["dong"]) and r["so_dong"] == 3        # mẫu số 3 ≠ 0


def test_bank_dong_dung_gia_tri_ho_tep_va_dong_goc_theo_doan():
    csv_ri, d = ri_cua(BANK, "bank")
    r = lg.dung_luoi([{"ten": "a.csv", "csv_ri": csv_ri, "dong_goc": d["dong_goc_ri"]}])
    assert r["dong"][0][:7] == ["2026-09-01", "FT26244AAA111", "giả A", "VND", "1000", "", "R | SYNA_a"]
    assert [x[7] for x in r["dong"]] == ["bank"] * 3 and {x[8] for x in r["dong"]} == {"a.csv"}
    assert [x[9] for x in r["dong"]] == ["2", "3", "4"]                         # tiêu đề ở bản ghi 1 ⇒ dữ liệu ở bản ghi 2…4
    assert r["dem_theo_ho"] == {"bank": 3}


def test_dong_goc_nhay_coc_khi_co_dong_bo_va_ngoai_ky():
    nd = tep([["09/01/2026", "x", "VND", "1", "", "A", "R | S1_a", "1"], ["", "bỏ", "VND", "2", "", "B", "R | S1_a", "2"],
              ["08/31/2026", "ngoài", "VND", "3", "", "C", "R | S1_a", "3"], ["09/02/2026", "y", "VND", "4", "", "D", "R | S1_a", "4"]])
    csv_ri, d = ri_cua(nd, "bank", ky="2026-09")
    assert d["dong_goc_ri"] == [[2, 2], [5, 5]]
    r = lg.dung_luoi([{"ten": "a.csv", "csv_ri": csv_ri, "dong_goc": d["dong_goc_ri"]}])
    assert [x[9] for x in r["dong"]] == ["2", "5"]
    r2 = lg.dung_luoi([{"ten": "a.csv", "csv_ri": csv_ri, "dong_goc": [[1, 1]]}])         # đoạn ⛔ khớp số dòng RI ⇒ lùi số thứ tự (⛔ bịa)
    assert [x[9] for x in r2["dong"]] == ["1", "2"]


def test_trang_thai_tu_chinh_dong_ri_ma_tk_rong_ft_lech_va_cham():
    nd = tep([["09/01/2026", "a", "VND", "100", "", "FT26244AAA111", "R | SYNA_a", "1"],       # 244 = 09/01/2026 ⇒ khớp ⇒ OK
              ["09/02/2026", "b", "VND", "100", "", "FT26244BBB222", "R | SYNA_a", "2"],       # lệch
              ["09/03/2026", "c", "VND", "7", "", "FAKE-3", "Sheet lạ", "3"],                    # Mã TK rỗng
              ["09/04/2026", "d", "VND", "9", "", "FAKE-4", "R | SYNA_a", "4"], ["09/04/2026", "d", "VND", "9", "", "FAKE-4", "R | SYNB_b", "5"]])
    csv_ri, d = ri_cua(nd, "bank")
    r = lg.dung_luoi([{"ten": "a.csv", "csv_ri": csv_ri}])
    assert [x[10] for x in r["dong"]] == ["OK", "FT_LECH", "MA_TK_RONG", "VA_CHAM", "VA_CHAM"]
    assert r["dem_theo_trang_thai"] == {"FT_LECH": 1, "MA_TK_RONG": 1, "OK": 1, "VA_CHAM": 2}
    assert set(r["dem_theo_trang_thai"]) <= set(lg.TRANG_THAI)


def test_trang_thai_ghep_nhieu_co_bang_dau_cham_giua():
    nd = tep([["09/02/2026", "b", "VND", "100", "", "FT26244BBB222", "Sheet lạ", "1"]])
    r = lg.dung_luoi([{"ten": "a.csv", "csv_ri": ri_cua(nd, "bank")[0]}])
    assert r["dong"][0][10] == "MA_TK_RONG · FT_LECH"
    assert r["dem_theo_trang_thai"] == {"FT_LECH": 1, "MA_TK_RONG": 1}


def test_cash_tien_am_va_p100_ref_rong():
    cash = tep([["09/01/2026", "chi", "VND", "", "1,500", "PC1", "R | SYNC_c", "1"], ["09/02/2026", "x", "VND", "-5", "", "PC2", "R | SYNC_c", "2"]], TD + ["a", "b", "Month"])
    r = lg.dung_luoi([{"ten": "c.csv", "csv_ri": ri_cua(cash, "cash")[0]}])
    assert [x[7] for x in r["dong"]] == ["cash", "cash"] and [x[10] for x in r["dong"]] == ["OK", "TIEN_AM"]
    td_pm = ["Timestamp", "Reference number", "ID PMSlip", "ID PMLine", "Status_Final", "Đơn vị tiền tệ (Currency)", "Tổng số tiền thanh toán (Transaction Amount)"]
    pm = tep([["09/01/2026", "FAKE-1", "PM1", "PM1-1", "Approve", "VND", "1,000"], ["09/01/2026", "", "PM2", "PM2-1", "Approve", "VND", "250.5"]], td_pm)
    r2 = lg.dung_luoi([{"ten": "p.csv", "csv_ri": ri_cua(pm, "p100")[0]}])
    assert [x[10] for x in r2["dong"]] == ["OK", "REF_RONG"] and r2["dong"][0][1] == "FAKE-1" and r2["dong"][0][4] == "1000"
    assert r2["dong"][0][5] == "" and r2["dong"][0][6] == "" and r2["dong"][0][2] == "PM1-1"         # p100: PS Có · Tài khoản ⛔ nguồn ⇒ rỗng


def test_ba_ho_khong_co_du_7_cot_loi_van_vao_luoi_voi_cot_nguon_da_khai():
    for ho, nd in (("pe", _PE), ("pi", _PI), ("plt", _PLT)):
        chon = {"Nhóm": "GI"} if ho == "plt" else {}
        csv_ri, _ = ri_cua(nd, ho, **chon)
        r = lg.dung_luoi([{"ten": f"{ho}.csv", "csv_ri": csv_ri}])
        assert r["so_dong"] >= 1 and {x[7] for x in r["dong"]} == {ho}, ho
        assert r["dong"][0][4] != "", ho                                          # PS Nợ ← cột tiền của họ (ANH_XA_7)


def _csv(td, dong):
    return tep(dong, td)


_PE = _csv(["Timestamp", "Email Address", "Loại giao dịch (Payment Type)", "Mã đối tác (ID Payee)", "Chủ dự toán (CDT1)", "Budget Code (HDCode)",
            "Đơn vị tiền tệ (Currency)", "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "ID PESlip", "ID PELine",
            "Số tiền cần thanh toán", "Status_Final"],
           [["x", "a@example.invalid", "Thanh toán", "SYNP1", "C1", "H1", "VND", "202609", "202609", "PE1", "PE1-1", "5,000,000", "Approve"]])
_PI = _csv(["Timestamp", "Email Address", "Email cấp quản lý/ liên quan PI", "Ghi chú (nếu có)", "ID PISlip", "ID PELine", "ID PILine",
            "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "Budget Code (HDCode)_PI", "Chủ dự toán (CDT1)",
            "Số tiền cần thanh toán", "Status_Final"],
           [["x", "a@example.invalid", "b@example.invalid", "ghi chú", "PI1", "PE1-1", "PI1-1", "9/2026", "202609", "H1", "C1", "700,000", "Approve"]])
_PLT = _csv(["Số chứng từ", "Diễn giải", "Tài khoản", "Thời điểm bắt đầu sử dụng dịch vụ", "Mã đối tác (ID Payee)", "No Transactions Per Vendor", "ITL ID",
             "PE Amount", "PM Amount", "PE Cash Date", "PM Cash Date"],
            [["FT26244AAA111", "SYNP1-202609-No1", "SYN1", "202609", "SYNP1", "1", "SYNITL-1", "1,000,000", "900,000", "09/15/2026", "09/16/2026"]])


def test_tong_theo_ho_va_tien_te_chi_o_ho_co_cap_no_co_va_la_chuoi_decimal():
    csv_ri, _ = ri_cua(BANK, "bank")
    r = lg.dung_luoi([{"ten": "a.csv", "csv_ri": csv_ri}, {"ten": "p.csv", "csv_ri": ri_cua(_PE, "pe")[0]}])
    assert r["tong_theo_ho"] == {"bank": {"USD": {"no": "30.25", "co": "0"}, "VND": {"no": "1000", "co": "2500.50"}}}      # BẰNG TAY · `pe` ⛔ vào Σ Nợ/Có
    assert all(isinstance(v["no"], str) and isinstance(v["co"], str) for te in r["tong_theo_ho"].values() for v in te.values())
    assert r["dem_theo_ho"] == {"bank": 3, "pe": 1} and "tong_theo_tien_te" not in r                                       # ⛔ còn Σ gộp chung (R1-05)


def test_R1_05_tong_tach_theo_ho_h1000_khong_cong_vao_bank_va_bank_khong_cong_cash():
    """R1-05: bank Nợ 10.000.000 + hai dòng H1000 cùng Số CT (Nợ 10.000.000 · Có 10.000.000) + cash Nợ 7 ⇒ Σ từng họ RIÊNG; thêm H1000 ⛔ làm Σ bank tăng."""
    bank = tep([["09/01/2026", "lương", "VND", "10,000,000", "", "FAKE-L1", "R | SYNB_a", "1"]])
    cash = tep([["09/01/2026", "quỹ", "VND", "7", "", "FAKE-C1", "R | SYNC_a", "1"]])
    h1000 = (",".join(hd.RI_H1000) + "\n2026-09-01,FAKE-L1,lương,VND,10000000,,SYN1,pit,SYN-HD,SYN-CDT,SYN-LE,PIT,2026-09\n"
             "2026-09-01,FAKE-L1,lương,VND,,10000000,SYN2,pit,SYN-HD,SYN-CDT,SYN-LE,PIT,2026-09\n")
    rb, rc = ri_cua(bank, "bank")[0], ri_cua(cash, "cash")[0]
    chi_bank = lg.dung_luoi([{"ten": "b.csv", "csv_ri": rb}])
    r = lg.dung_luoi([{"ten": "b.csv", "csv_ri": rb}, {"ten": "c.csv", "csv_ri": rc}, {"ten": "h.csv", "csv_ri": h1000}])
    assert r["dem_theo_ho"] == {"bank": 1, "cash": 1, "h1000": 2}, r["dem_theo_ho"]                    # mẫu số khai: 1 · 1 · 2
    assert r["tong_theo_ho"]["bank"] == chi_bank["tong_theo_ho"]["bank"] == {"VND": {"no": "10000000", "co": "0"}}   # thêm H1000/cash ⛔ đổi Σ bank
    assert r["tong_theo_ho"]["cash"] == {"VND": {"no": "7", "co": "0"}}
    assert r["tong_theo_ho"]["h1000"] == {"VND": {"no": "10000000", "co": "10000000"}}                  # H1000 ≡ bank lương ⇒ HIỆN RIÊNG (đối chiếu)


def test_tep_tieu_de_la_vao_tep_do_khong_vao_luoi_va_khong_noi_ten_gia_tri():
    r = lg.dung_luoi([{"ten": "la.csv", "csv_ri": "A,B\n1,2\n"}, {"ten": "rong.csv", "csv_ri": ""}])
    assert r["tep_do"] == ["la.csv", "rong.csv"] and r["so_dong"] == 0 and r["dong"] == []


def test_tran_gioi_han_cat_va_noi_ro_khong_im_lang():
    nd = tep([[f"09/0{1 + i % 9}/2026", "x", "VND", str(i + 1), "", f"R{i}", "R | S1_a", str(i)] for i in range(12)])
    csv_ri, _ = ri_cua(nd, "bank")
    r = lg.dung_luoi([{"ten": "a.csv", "csv_ri": csv_ri}], gioi_han=5)
    assert r["so_dong"] == 5 and r["so_dong_tong"] == 12 and r["bi_cat"] is True
    r2 = lg.dung_luoi([{"ten": "a.csv", "csv_ri": csv_ri}], gioi_han=50)
    assert r2["so_dong"] == r2["so_dong_tong"] == 12 and r2["bi_cat"] is False
    assert sum(1 for _ in r["dong"]) == 5 and r["tong_theo_ho"]["bank"]["VND"]["no"] == "78"          # Σ tính TRÊN MỌI dòng (1…12 = 78), ⛔ chỉ 5 dòng hiện


def test_nhan_ho_ri_phan_bank_cash_bang_so_va_tu_choi_tieu_de_la():
    assert lg.nhan_ho_ri(list(hd.RI_TIEN), {"Sổ": "111"}) == "cash" and lg.nhan_ho_ri(list(hd.RI_TIEN), {"Sổ": "112"}) == "bank"
    assert lg.nhan_ho_ri(list(hd.RI_PLT)) == "plt" and lg.nhan_ho_ri(list(hd.RI_H1000)) == "h1000" and lg.nhan_ho_ri(["x"]) is None


def test_luoi_la_ham_thuan_khong_cham_kho_khong_import_tang_tren():
    import ast
    from pathlib import Path
    nguon = Path(lg.__file__).read_text(encoding="utf-8")
    cay = ast.parse(nguon)
    nhap = {n.module for n in ast.walk(cay) if isinstance(n, ast.ImportFrom) and n.module} | {a.name for n in ast.walk(cay) if isinstance(n, ast.Import) for a in n.names}
    assert nhap and not [m for m in nhap if m.startswith(("fls.db", "fls.repo", "fls.api", "fls.web", "psycopg"))], nhap
    assert "float(" not in nguon
