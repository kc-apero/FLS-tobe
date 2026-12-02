# -*- coding: utf-8 -*-
"""4A1 · vòng sửa R1 (KQ-451) — `R1-02` · `R1-03` · `R1-04` · `R1-05` + ba đột biến sống của R1-06 (M17 · N6 · N10).
Dữ liệu BỊA (`SYN…` · `FAKE-…`). Đ3: mẫu số khai. Đ5: `mong` cạnh phép so."""
from __future__ import annotations

import copy
import csv
import io

import pytest

from fls.agent import hop_dong_4a as hd
from fls.nap_csv import chuan_hoa as ch
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import doi_chieu_tep as dc
from fls.repo import lo_repo as L

KY = "202609"
TD = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num"]


def tep(dong, td=TD) -> bytes:
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([td, *dong])
    return b.getvalue().encode("utf-8")


def d_(ngay="09/01/2026", no="", co="", ref="FAKE", src="R | SYN1_a"):
    return [ngay, "giả", "VND", no, co, ref, src, "1"]


def ban_bank(nd: bytes) -> dict:
    b = dx.de_xuat(nd, "Bank Transactions.csv", KY, None, ho="bank")
    b["trang_thai"] = "DA_DUYET"
    return b


ND = tep([d_(no="100"), d_(co="50", ref="F2")])


# ───────────────────────────── R1-02 · Tài khoản ← CHON · Mã TK ← TRICH TK_TU_SOURCE (đường LƯU/DUYỆT) ─────────────────────────────
def _thay(b: dict, ri: str, **moi) -> dict:
    b = copy.deepcopy(b)
    c = next(x for x in b["cot"] if x["ri"] == ri)
    for k in [k for k in c if k not in ("ri",)]:
        del c[k]
    c.update(moi)
    return b


@pytest.mark.parametrize("sua", [
    ("Tài khoản", dict(phep="TRICH", goc="Source", mau="TK_TU_SOURCE")),                # REGEX ghi vào Tài khoản (lỗi R1-02)
    ("Tài khoản", dict(phep="HANG", gia_tri="SYNA")),
    ("Tài khoản", dict(phep="TRA", goc="Source", bang_tra="TK_NGUON")),
    ("Mã TK", dict(phep="CHON", goc="Source")),                                          # Mã TK ⛔ CHON
    ("Mã TK", dict(phep="HANG", gia_tri="SYNA")),
    ("Mã TK", dict(phep="TRICH", goc="Description", mau="TK_TU_SOURCE")),                # Mã TK trích từ cột KHÁC Source
])
def test_R1_02_ban_sai_Tai_khoan_Ma_TK_bi_chan_o_ca_chuan_hoa_va_lo_repo_kiem_ban(sua):
    b = ban_bank(ND)
    ok, (ri, moi) = b, sua
    assert L.kiem_ban(ok) == [] and ch.chuan_hoa(ND, ok)[1]["ket"] == "XANH"             # mẫu số: bản ĐÚNG ⇒ xanh cả hai cửa
    xau = _thay(b, ri, **moi)
    assert any("A1-04" in x for x in L.kiem_ban(xau)), L.kiem_ban(xau)                    # đường LƯU/DUYỆT (lo_repo.kiem_ban)
    csv_ri, r = ch.chuan_hoa(ND, xau)
    assert r["ket"] == "DO" and "R-ANHXA-09" in r["luat"], r                              # đường thử (chuan_hoa)


# ───────────────────────────── R1-03 · A1-09 `ID PMLine` trùng ⇒ ĐỎ có tên ─────────────────────────────
TD_PM = ["Timestamp", "ID PMLine", "ID PMSlip", "Reference number", "Status_Final", "Đơn vị tiền tệ (Currency)",
         "Tổng số tiền thanh toán (Transaction Amount)", "Budget Code (HDCode)", "Chủ dự toán (CDT1)"]


def pm(dong):
    return tep([["2026-09-01 10:00:00", i, "PM1", f"FAKE-{k}", "Approve", "VND", "1000", "SYN-HD", "SYN-CDT"] for k, i in enumerate(dong)], TD_PM)


def test_R1_03_hai_dong_p100_cung_ID_PMLine_do_R_A1_PMLINE_TRUNG_co_dem_va_ca_hai_duong():
    nd = pm(["PM1-1", "PM1-1", "PM1-2"])
    b = dx.de_xuat(nd, "x.csv", KY, None, ho="p100")
    b["trang_thai"] = "DA_DUYET"
    _c, r = ch.chuan_hoa(nd, b)
    assert r["ket"] == "DO" and "R-A1-PMLINE-TRUNG" in r["luat"], r["luat"]
    assert r["id_trung"] == {"cot": "ID PMLine", "so_id_trung": 1, "so_dong": 2}, r["id_trung"]    # 1 mã trùng · 2 dòng mang mã ấy (⛔ giá trị mã)
    r2 = dc.doi_chieu(nd, b, _c)                                                          # đường ĐỘC LẬP cũng đỏ (⛔ import chuan_hoa)
    assert "R-A1-PMLINE-TRUNG" in r2["luat"] and r2["id_trung"]["so_id_trung"] == 1
    ok = pm(["PM1-1", "PM1-2", "PM1-3"])                                                  # mẫu số: 3 dòng, 0 trùng ⇒ xanh
    c_ok, r_ok = ch.chuan_hoa(ok, b)
    assert r_ok["ket"] == "XANH" and r_ok["id_trung"] == {"cot": "ID PMLine", "so_id_trung": 0, "so_dong": 0}


def test_R1_03_id_rong_khong_tinh_la_trung_va_ho_khac_p100_khong_co_khoa_id_trung_hay_bang_khong():
    nd = pm(["", "", "PM1-2"])                                                           # 2 ô rỗng ⇒ ⛔ trùng
    b = dx.de_xuat(nd, "x.csv", KY, None, ho="p100")
    b["trang_thai"] = "DA_DUYET"
    _c, r = ch.chuan_hoa(nd, b)
    assert "R-A1-PMLINE-TRUNG" not in r["luat"] and r["id_trung"]["so_id_trung"] == 0
    _c2, r2 = ch.chuan_hoa(ND, ban_bank(ND))
    assert r2["id_trung"] == {"cot": None, "so_id_trung": 0, "so_dong": 0}                  # bank: ⛔ áp A1-09


# ───────────────────────────── R1-04 · RI chuẩn hoá đọc NGHIÊM (2.500 = 2,5, ⛔ ×1000) ─────────────────────────────
RI_BANK = ",".join(hd.RI_TIEN) + "\n2026-09-01,FAKE-1,giả,VND,2.500,,R | SYN1_a,SYN1,112,1\n2026-09-02,FAKE-2,giả,VND,12.75,,R | SYN1_a,SYN1,112,2\n"


def _doc(tmp_path, ten: str, noi: str):
    from tools import ri_thang as rt
    p = tmp_path / ten
    p.write_text(noi, encoding="utf-8")
    t = rt.doc_tep(p)
    assert t.loi == [] and t.ho == "bank", t.loi
    i = rt.ten_cot("bank").index("PS Nợ")
    return [v[i] for _n, v, _d in t.hang], t.mo_ho_so


def test_R1_04_chuan_so_ri_doc_nghiem_dang_chuan_va_giu_nguyen_ngoai_dang():
    from tools import ri_thang as rt
    assert rt.chuan_so_ri("2.500") == ("2.500", False) and rt.chuan_so_ri("-12.75") == ("-12.75", False) and rt.chuan_so_ri("1000") == ("1000", False)
    assert rt.chuan_so_ri("") == ("", False) and rt.chuan_so_ri("1,000") == ("1,000", False)           # ⛔ đoán nghìn; ngoài dạng giữ NGUYÊN (người gọi coi là ngoài dạng)


def test_R1_04_tep_ri_ten_ri_csv_doc_ra_2_5_khong_phai_2500_va_khong_mo_ho_so(tmp_path):
    cot, md = _doc(tmp_path, "sao-ke.ri.csv", RI_BANK)                                                    # RI do `chuan_hoa` sinh (hậu tố `.ri.csv`)
    assert cot == ["2.500", "12.75"] and md == 0, (cot, md)


def test_R1_04_tep_ri_co_Ma_TK_va_So_cung_doc_nghiem_du_ten_gi(tmp_path):
    cot, md = _doc(tmp_path, "ten-bat-ky.csv", RI_BANK)                                                   # RI của A1 (có `Mã TK` + `Sổ`) — ⛔ dựa tên
    assert cot == ["2.500", "12.75"] and md == 0


def test_R1_04_ri_chu_tai_thang_khong_co_Ma_TK_giu_cach_doc_cu_2_500_la_nghin_va_mo_ho(tmp_path):
    cu = ",".join(c for c in hd.RI_TIEN if c not in ("Mã TK", "Sổ")) + "\n2026-09-01,FAKE-1,giả,VND,2.500,,R | SYN1_a\n"
    cot, md = _doc(tmp_path, "chu-tai.csv", cu)
    assert cot == ["2500"] and md == 1                                                                    # RI_KHOP của chủ: ⛔ đổi hành vi cũ (phạm vi sửa hẹp)


# ───────────────────────────── quyết định (6a): ô lạ ở họ PHỤ pe/pi, cột ⛔ khoá ⛔ tiền ⇒ rỗng + cờ R-ANHXA-08 (⛔ chặn lô) ─────────────────────────────
def _pe(ky_dv: list[str], tien="1,000"):
    from tests.nap_csv.test_4a1_ri_4a import TD_PE, dong_pe
    dong = []
    for i, k in enumerate(ky_dv, 1):
        d = dong_pe(i, tien)
        d[12] = k
        dong.append(d)
    return tep(dong, TD_PE)


def _hang_ri(csv_ri):
    r = list(csv.reader(io.StringIO(csv_ri)))
    return [dict(zip(r[0], x)) for x in r[1:]]


def test_6a_ky_dich_vu_la_o_pe_thanh_rong_co_co_R_ANHXA_08_va_lo_van_XANH():
    nd = _pe(["202609", "99/99", "abc", "9999"])
    b = dx.de_xuat(nd, "x.csv", KY, None, ho="pe")
    b["trang_thai"] = "DA_DUYET"
    csv_ri, r = ch.chuan_hoa(nd, b)
    hang = _hang_ri(csv_ri)
    assert len(hang) == 4 and r["ket"] == "XANH" and r["luat"] == [], r                           # mẫu số: 4 dòng; ⛔ chặn lô
    assert [x["Thời điểm bắt đầu sử dụng dịch vụ"] for x in hang][0] == "2026-09-01" and [x["Thời điểm bắt đầu sử dụng dịch vụ"] for x in hang][1:] == ["", "", ""]
    cb = [x for x in r["canh_bao"] if x["ma"] == "R-ANHXA-08"]
    assert cb and cb[0]["cot"] == "Thời điểm bắt đầu sử dụng dịch vụ" and cb[0]["so_o"] == 3, r["canh_bao"]      # tên cột + số ô (⛔ giá trị)
    assert r["o_ngoai_dang"] == {}                                                                  # ⛔ đỏ


def test_6a_cot_tien_pe_ngoai_dang_van_do_va_ho_bank_cash_p100_ngay_ngoai_dang_van_do():
    nd = _pe(["202609"], tien="abc")                                                                # cột TIỀN ⇒ vẫn ĐỎ
    b = dx.de_xuat(nd, "x.csv", KY, None, ho="pe")
    b["trang_thai"] = "DA_DUYET"
    _c, r = ch.chuan_hoa(nd, b)
    assert r["ket"] == "DO" and "R-ANHXA-08" in r["luat"], r
    bk = tep([d_("99/99/2026", no="1")])                                                            # bank: ô ngày ngoài dạng ⇒ vẫn ĐỎ
    bb = ban_bank(bk)
    _c2, r2 = ch.chuan_hoa(bk, bb)
    assert r2["ket"] == "DO" and "R-ANHXA-08" in r2["luat"], r2
    nd3 = pm(["PM1-1"]).replace(b"2026-09-01 10:00:00", b"99/99")                                   # p100: cột ngày ⇒ vẫn ĐỎ
    b3 = dx.de_xuat(nd3, "x.csv", KY, None, ho="p100")
    b3["trang_thai"] = "DA_DUYET"
    _c3, r3 = ch.chuan_hoa(nd3, b3)
    assert r3["ket"] == "DO" and "R-ANHXA-08" in r3["luat"], r3


# ───────────────────────────── R1-06 · M17: cột Nợ `US` + cột Có `VN` trong CÙNG tệp ⇒ mỗi cột đọc theo dạng CỦA MÌNH ─────────────────────────────
def test_M17_cot_No_US_va_cot_Co_VN_cung_tep_moi_cot_doc_theo_dang_rieng():
    nd = tep([d_(no="1,000.50"), d_(co="2.000,50", ref="F2")])
    b = ban_bank(nd)
    b["dang_so_tien"] = {"Debit": "US", "Credit": "VN"}                                           # mẫu số: HAI dạng khác nhau trong một bản
    csv_ri, r = ch.chuan_hoa(nd, b)
    hang = _hang_ri(csv_ri)
    assert r["ket"] == "XANH", r
    assert [(x["PS Nợ"], x["PS Có"]) for x in hang] == [("1000.50", ""), ("", "2000.50")], hang        # ⛔ Có đọc theo US ⇒ `2.000,50` ngoài dạng
    assert r["dang_so"] == {"Credit": "VN", "Debit": "US"}
    b2 = copy.deepcopy(b)
    b2["dang_so_tien"] = {"Debit": "US", "Credit": "US"}                                          # đảo: Có US ⇒ `2.000,50` NGOÀI dạng ⇒ ĐỎ (chứng minh dạng cột Có được dùng)
    assert ch.chuan_hoa(nd, b2)[1]["ket"] == "DO"


def test_R1_04_ri_p100_ten_ri_csv_cung_doc_nghiem_con_ten_thuong_giu_cach_cu(tmp_path):
    """RI p100 do `chuan_hoa` sinh KHÔNG có `Mã TK`/`Sổ` ⇒ chỉ hậu tố `.ri.csv` báo nguồn: `2.500` = 2,5; tên thường ⇒ cách cũ (nghìn + mơ hồ)."""
    from tools import ri_thang as rt
    cot = list(hd.RI_P100)
    dong = [""] * len(cot)
    dong[cot.index("Timestamp")], dong[cot.index("ID PELine")], dong[cot.index("Reference number")] = "2026-09-01 10:00:00", "PE1-1", "FAKE-1"
    dong[cot.index("Đơn vị tiền tệ (Currency)")], dong[cot.index("Tổng số tiền thanh toán (Transaction Amount)")] = "VND", "2.500"
    i = rt.ten_cot("p100").index("Tổng số tiền thanh toán (Transaction Amount)")
    for ten, mong, md in (("pm.ri.csv", "2.500", 0), ("pm.csv", "2500", 1)):
        p = tmp_path / ten
        p.write_text(",".join(cot) + "\n" + ",".join(dong) + "\n", encoding="utf-8")
        t = rt.doc_tep(p)
        assert t.loi == [] and t.ho == "p100", t.loi
        assert (t.hang[0][1][i], t.mo_ho_so) == (mong, md), (ten, t.hang[0][1][i], t.mo_ho_so)


def test_6a_p100_ngay_ngoai_dang_khong_duoc_mem_nhu_pe_pi_va_chi_pe_pi_co_NGAY_MEM():
    assert set(ch.NGAY_MEM) == {"pe", "pi"} and all("Timestamp" not in v and "Ngày chứng từ" not in v for v in ch.NGAY_MEM.values())
