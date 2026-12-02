# -*- coding: utf-8 -*-
"""KT1 · bài thử NỀN trên dữ liệu TỔNG HỢP (⛔ dữ liệu thật): băm (cổng chéo §2) · tách token (§3) · tách tháng (QC-3) ·
đặc trưng dòng (§5.3) · mồ côi · nhãn hợp lệ (R3.5) · ghép L1 ↔ `ITL Ledge` theo khoá + thứ tự.

Mong của băm viết LẠI ĐỘC LẬP từ công thức của `WO-443` §2 (⛔ gọi lại hàm đang thử)."""
from __future__ import annotations

import datetime
import hashlib
import hmac
import unicodedata

import pytest

from tests.khai_thac_rule._nap_kt1 import nap

M = nap()
KID = "khoa-gia-cho-bai-thu-0001"          # private_key_id TỔNG HỢP — ⛔ khoá thật


def _bam_doc_lap(x: str, kid: str) -> str:
    khoa = hashlib.sha256(b"FLS-KT-v1|" + kid.encode()).digest()
    c = unicodedata.normalize("NFC", str(x)).strip().upper()
    return "h:" + hmac.new(khoa, c.encode("utf-8"), hashlib.sha256).hexdigest()[:10]


def serial(y: int, m: int, d: int) -> int:
    return (datetime.date(y, m, d) - datetime.date(1899, 12, 30)).days


# ───────────── §2 băm ─────────────
def test_bam_khop_cong_thuc_doc_lap_va_mau_kiem():
    khoa = M.tao_khoa(KID)
    assert M.bam(M.MAU_KIEM_BAM, khoa) == _bam_doc_lap("FLS-KIEM-BAM", KID)
    assert M.MAU_KIEM_BAM == "FLS-KIEM-BAM"


def test_bam_chuan_hoa_nfc_strip_hoa_va_dinh_dang():
    khoa = M.tao_khoa(KID)
    nfd = unicodedata.normalize("NFD", "Dịch vụ")
    assert M.bam(nfd, khoa) == M.bam("  DỊCH VỤ ", khoa)           # NFC + strip + upper ⇒ cùng băm
    b = M.bam("x", khoa)
    assert b.startswith("h:") and len(b) == 2 + 10
    assert M.bam("x", khoa) != M.bam("y", khoa)
    assert M.bam("x", M.tao_khoa("khoa-khac")) != b                  # khoá khác ⇒ băm khác


# ───────────── §3 token ─────────────
def test_tach_token_bo_dau_bo_so_giu_ge_2():
    assert M.tach_token("Thu phí dịch vụ tháng 10/2025 INV123 ab x Đạt") == ["THU", "PHI", "DICH", "VU", "THANG", "AB", "DAT"]
    assert M.tach_token(None) == [] and M.tach_token("   ") == []


def test_dac_trung_token_gom_bigram_lien_va_la_tap():
    s = M.dac_trung_token("thu thu phi")
    assert {"THU", "PHI", "THU THU", "THU PHI"} <= s
    assert isinstance(s, set)


def test_ten_token_in_chi_hat_giong_ra_chu_ro():
    khoa = M.tao_khoa(KID)
    hat = M.hat_giong(them=["XYZQ"])
    assert M.ten_token_in("PHI", hat, khoa) == "PHI"
    assert M.ten_token_in("THU PHI", hat, khoa) == "THU PHI"             # cả hai nửa là hạt giống
    assert M.ten_token_in("PHI NGUYENVANA", hat, khoa).startswith("h:")  # một nửa lạ ⇒ băm
    assert M.ten_token_in("NGUYENVANA", hat, khoa) == _bam_doc_lap("NGUYENVANA", KID)
    assert M.ten_token_in("XYZQ", hat, khoa) == "XYZQ"


def test_hat_giong_gom_token_vendor_tu_fixture():
    h = M.hat_giong()
    assert "ADMOB" in h and "THUE" in h and "PAYONEER" in h and "TAM UNG" in h
    assert len(h) > 60                                                    # ⛔ rỗng (Đ3): có token từ ix_ven.json


# ───────────── QC-3 tách tháng ─────────────
@pytest.mark.parametrize("thang,tap", [("2024-09", "NGOAI"), ("2024-10", "HOC"), ("2025-09", "HOC"), ("2025-10", "GIU"),
                                       ("2025-12", "GIU"), ("2026-01", "THEM"), ("2026-11", "THEM"), (None, "NGOAI")])
def test_tap_cua_thang_bien(thang, tap):
    assert M.tap_cua_thang(thang) == tap


def test_thang_cua_serial():
    assert M.thang_cua_serial(serial(2025, 10, 1)) == "2025-10"
    assert M.thang_cua_serial(serial(2025, 9, 30)) == "2025-09"
    assert M.thang_cua_serial(serial(2025, 9, 30) + 0.75) == "2025-09"
    assert M.thang_cua_serial(None) is None and M.thang_cua_serial("") is None and M.thang_cua_serial(True) is None
    assert M.thang_cua_serial(0) is None


# ───────────── §5.3 đặc trưng ─────────────
def test_tk_va_source_loai_tu_source():
    assert M.tk_tu_source("NganHang | 123456_VND Cong Ty_A") == "123456"
    assert M.tk_tu_source("NganHang | ABC9_USD x") == "ABC9"
    assert M.tk_tu_source("NganHang | Khong co gach duoi") is None
    assert M.source_loai("NganHang | 123456_VND Cong Ty_A") == "VND CONG TY A"
    assert M.source_loai("NganHang | ABC9_USD x9") == "USD X"
    assert M.source_loai("NganHang | chi chu") == "CHI CHU"
    assert M.source_loai(None) == ""


def test_dang_so_bon_lop_va_ngay_trong_thang():
    assert M.dang_so(1_000_000) == "TRON_TRIEU" and M.dang_so(3_000_000.0) == "TRON_TRIEU"
    assert M.dang_so(2_500_000) == "TRON_NGHIN" and M.dang_so(12_000) == "TRON_NGHIN"
    assert M.dang_so(1234) == "NGUYEN" and M.dang_so(12.5) == "LE" and M.dang_so(0.99) == "LE"
    assert M.ngay_trong_thang(serial(2025, 3, 1)) == "DAU" and M.ngay_trong_thang(serial(2025, 3, 10)) == "DAU"
    assert M.ngay_trong_thang(serial(2025, 3, 11)) == "GIUA" and M.ngay_trong_thang(serial(2025, 3, 20)) == "GIUA"
    assert M.ngay_trong_thang(serial(2025, 3, 21)) == "CUOI" and M.ngay_trong_thang(serial(2025, 3, 31)) == "CUOI"
    assert M.ngay_trong_thang("x") is None


def test_dac_trung_dong_du_bay_dac_trung_va_chieu():
    khoa = M.tao_khoa(KID)
    hat = M.hat_giong()
    dong = {"source": "NganHang | 123456_VND Cong Ty_A", "cur": "VND", "no": None, "co": 2_500_000, "ngay": serial(2025, 3, 15),
            "dien_giai": "Thu phi dich vu ngan hang"}
    it = M.dac_trung_dong(dong, hat, khoa)
    d = dict.fromkeys(k for k, _ in it)
    assert set(d) == {"tk", "tien_te", "chieu", "source_loai", "dang_so", "ngay_trong_thang", "token"}
    assert ("chieu", "CO") in it and ("tien_te", "VND") in it and ("dang_so", "TRON_NGHIN") in it
    assert ("ngay_trong_thang", "GIUA") in it
    assert ("tk", _bam_doc_lap("123456", KID)) in it                    # số TK ⛔ ra chữ — chỉ băm
    assert ("token", "THU PHI") in it and ("token", "PHI") in it
    assert not any("123456" in v for _, v in it)                         # ⛔ lộ số TK
    dong2 = dict(dong, no=1_000, co=None, source="x | khong gach", dien_giai="")
    it2 = M.dac_trung_dong(dong2, hat, khoa)
    assert ("chieu", "NO") in it2 and not any(k == "tk" for k, _ in it2) and not any(k == "token" for k, _ in it2)


# ───────────── mồ côi · nhãn hợp lệ (R3.5) ─────────────
@pytest.mark.parametrize("v,mo_coi", [(None, True), ("", True), ("#N/A (Did not find value 'x' in VLOOKUP evaluation.)", True),
                                     ("#N/A", True), ("  ", True), ("PML-0001", False), ("a9-9", False)])
def test_la_mo_coi(v, mo_coi):
    assert M.la_mo_coi(v) is mo_coi


def test_nhan_hop_le_loai_mac_dinh_rong_va_loi():
    assert M.nhan_hop_le("hd", "HD001 | Ten") == "HD001 | Ten"
    for khoi, mac_dinh in (("hd", "OGA | GAC - Other"), ("pay_type", "Thanh toán (Regular)"), ("cdt1", "SHQ2"),
                           ("id_payee", "VD0"), ("invoice", "Nợ hoá đơn")):
        assert M.nhan_hop_le(khoi, mac_dinh) is None, khoi
    assert M.nhan_hop_le("hd", None) is None and M.nhan_hop_le("hd", "  ") is None
    assert M.nhan_hop_le("hd", "#N/A (lỗi)") is None and M.nhan_hop_le("cdt1", "#REF!") is None
    assert M.nhan_hop_le("hd", "Input here") is None
    assert M.nhan_hop_le("cdt1", "SHQ2x") == "SHQ2x"                      # chỉ khớp NGUYÊN mặc định
    assert M.nhan_hop_le("cdt1", "SHQ2 | Ten don vi") is None            # ô CDT1 ghi `<mã> | <tên>` ⇒ so PHẦN MÃ
    assert M.nhan_hop_le("cdt1", "SHQ1 | Ten don vi") == "SHQ1 | Ten don vi"
    assert M.nhan_hop_le("hd", "SHQ2 | x") == "SHQ2 | x"                  # chỉ CDT1 so theo phần mã
    assert M.nhan_hop_le("hd", "SHQ2") == "SHQ2"                          # mặc định của KHỐI KHÁC không loại


# ───────────── ghép L1 ↔ ITL Ledge theo khoá + thứ tự ─────────────
def test_ghep_theo_khoa_giu_thu_tu_va_dem_thua():
    l1 = ["k1", "k2", "k2", "k3", "k4"]
    itl = ["k2", "k1", "k2", "k5", "k2"]
    cap, l1_thua, itl_thua = M.ghep_theo_khoa(l1, itl)
    assert sorted(cap) == [(0, 1), (1, 0), (2, 2)]                        # k2 thứ nhất ↔ thứ nhất, k2 thứ hai ↔ thứ hai
    assert sorted(l1_thua) == [3, 4] and sorted(itl_thua) == [3, 4]
    assert M.ghep_theo_khoa([], []) == ([], [], [])


# ───────────── R3.1 · mã PM trong Diễn giải ─────────────
def test_ma_pm_trong_dien_giai_hai_dang_bo_trung():
    assert M.ma_pm_trong_dien_giai("TT luong PM01788 va pm 01788-15 PM01788") == ["PM01788", "PM01788-15"]
    assert M.ma_pm_trong_dien_giai("hoan ung PM 01277") == ["PM01277"]
    assert M.ma_pm_trong_dien_giai("khong co ma PM123 hay PMABC") == [] and M.ma_pm_trong_dien_giai(None) == []


def _pm(slip, line, ref=None):
    return {"slip": slip, "line": line, "ref": ref}


def test_phan_nhom_r31_bon_nhom():
    tra = M.chi_muc_pm([_pm("PM00001", "PM00001-1"), _pm("PM00001", "PM00001-2"),   # phiếu 1: chưa Ref
                        _pm("PM00002", "PM00002-1", "REF"), _pm("PM00003", "PM00003-1")])
    f = M.phan_nhom_r31
    assert f(["PM00001"], True, None, None, tra) == "A"                            # đầu phiếu ⇒ mọi dòng chưa Ref
    assert f(["PM00003-1"], True, "#N/A", None, tra) == "A"
    assert f(["PM00002-1"], True, None, None, tra) == "B"                          # PM đã có Ref
    assert f(["PM00009"], True, None, None, tra) == "C"                            # mã ⛔ tồn tại
    assert f(["PM00009", "PM00003-1"], True, None, None, tra) == "A"               # có ≥1 mã hợp lệ ⇒ xét mã hợp lệ
    assert f(["PM00001-1"], False, "PM00002-1", "PM00002", tra) == "D"             # đã ghép, diễn giải ghi mã KHÁC
    assert f(["PM00002"], False, "PM00002-1", "PM00002", tra) is None              # ghi đúng phiếu đã ghép
    assert f([], True, None, None, tra) is None


# ───────────── nhãn ngày dịch vụ tương đối · in an toàn ─────────────
def test_nhan_svc_tuong_doi_khong_lo_ngay_tuyet_doi():
    b = serial(2025, 3, 15)
    assert M.nhan_svc(serial(2025, 3, 1), b) == "T+0:D1"
    assert M.nhan_svc(serial(2025, 3, 31), b) == "T+0:CK"
    assert M.nhan_svc(serial(2025, 2, 10), b) == "T-1:GK"
    assert M.nhan_svc(serial(2026, 1, 1), b) == "T+10:D1"
    assert M.nhan_svc("Input here", b) is None and M.nhan_svc(None, b) is None


def test_an_toan_in_chan_so_dai_va_email():
    khoa = M.tao_khoa(KID)
    assert M.an_toan_in("HD ok 12345", khoa) == "HD ok 12345"
    assert M.an_toan_in("TK 1234567890", khoa).startswith("h:")
    assert M.an_toan_in("a@b.vn", khoa).startswith("h:")


def test_nhan_in_chi_ro_khi_da_co_trong_anh_commit_va_hoa_don_luon_bam():
    khoa = M.tao_khoa(KID)
    cp = {"hd": frozenset({"LC | License Cost"}), "invoice": frozenset({"Bỏ qua"}), "id_payee": frozenset({"VD108"})}
    assert M.nhan_in("hd", "LC | License Cost", cp, khoa) == "LC | License Cost"
    assert M.nhan_in("hd", "ZZ | Moi", cp, khoa).startswith("h:")                # ngoài ảnh ⇒ băm
    assert M.nhan_in("invoice", "Bỏ qua", cp, khoa).startswith("h:")             # hoá đơn: luôn băm
    assert M.nhan_in("id_payee", "VD108", cp, khoa) == "VD108"
    assert M.nhan_in("svc_start", "T+0:D1", cp, khoa) == "T+0:D1"


# ───────────── R2.9 · đọc chữ công thức ─────────────
def test_cong_thuc_l1_rut_tab_cot_khoa_va_co_pc11():
    f1 = "=ArrayFormula(VLOOKUP($B5:$B,{'[Importrange]PM_Unpivot'!$Z:$Z,'[Importrange]PM_Unpivot'!V:V},2,FALSE))"
    f2 = "=ArrayFormula(VLOOKUP($B5:$B,{'[Importrange]PM_Unpivot'!$Z:$Z,'[Importrange]PC11_Entry Data'!E:E},2,FALSE))"
    r = M.cong_thuc_l1(["gia tri", f1, f2, "", "=SORT('Transaction Original'!A3:G,1,1)"], ["a", "x", "y", "z", "w"])
    assert [c["cot_l1"] for c in r] == ["B", "C", "E"]
    assert r[0]["cot_nguon"] == "V" and r[0]["khoa_l1"] == "B" and not r[0]["pc11"]
    assert r[1]["pc11"] and r[1]["cot_nguon"] == "E"
    assert r[2]["tab"] == ["Transaction Original"]


def test_pm_dong_do_theo_ten_va_no_khi_doi_tieu_de():
    td = ["Timestamp", "Đơn vị tiền tệ (Currency)", "Tổng số tiền thanh toán (Transaction Amount)", "ID PMSlip", "ID PMLine",
          "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Reference number"]
    pm = {"tieu_de": td, "values": [[45000.5, "vnd", 1000, "pm1", "pm1-1", "HD | x", "SHQ1 | y", "ABC-1"],
                                   [45001, "USD", 5, "", "", None, None, None]]}
    r = M.pm_dong(pm)
    assert len(r) == 1 and r[0]["cur"] == "VND" and r[0]["line"] == "PM1-1" and r[0]["ref"] == "ABC1" and r[0]["hd"] == "HD | x"
    with pytest.raises(SystemExit):
        M.pm_dong({"tieu_de": td[:-1], "values": []})


def test_do_manual_chi_khi_doc_song():
    assert M.do_manual([{"manual": None}]) is None and M.do_manual([]) is None
    itl = [{"manual": {"hd": "OGA | GAC - Other", "pay_type": "x", "cdt1": None, "svc_start": "", "svc_end": None, "id_payee": "VD0", "invoice": None}}]
    r = M.do_manual(itl)
    assert r["o_co_chu"] == 3 and r["bang_mac_dinh"] == 2


# ───────────── cổng riêng tư trên bản sẽ ghi ─────────────
def _js(*dk):
    return {"rule": [{"dieu_kien": [{"dac_trung": a, "gia_tri": b} for a, b in dk]}]}


def test_soat_rieng_tu_sach_va_tung_vi_pham():
    hat = M.hat_giong()
    sach_md = "| KT1-hd-001 | token=`THU PHI` ∧ tk=`h:0123456789` | x |\n gap h:1234567890 ok"
    assert M.soat_rieng_tu(sach_md, _js(("token", "THU PHI"), ("tk", "h:0123456789"), ("source_loai", "h:aaaaaaaaaa")), hat) == []
    assert M.soat_rieng_tu("so 1234567 dai", _js(), hat)                                      # ≥ 6 chữ số liền
    assert M.soat_rieng_tu("a@b", _js(), hat)                                                 # email
    assert M.soat_rieng_tu("", _js(("token", "NGUYENVANA")), hat)                             # token ngoài hạt giống, rõ
    assert M.soat_rieng_tu("token=`NGUYENVANA`", _js(), hat)
    assert M.soat_rieng_tu("", _js(("tk", "123456")), hat) and M.soat_rieng_tu("tk=`123`", _js(), hat)
    assert M.soat_rieng_tu("", _js(("token", "THU NGUYENVANA")), hat)                         # bigram nửa lạ
    assert M.soat_rieng_tu("", _js(("token", "THU PHI")), hat) == []


# ───────────── vòng sửa: Final của khối ngày dịch vụ là KỲ `YYYYMM` (số 6 chữ số), ⛔ serial ngày ─────────────
def test_nhan_svc_ky_yyyymm_so_hoac_chuoi():
    b = serial(2025, 3, 15)
    assert M.nhan_svc(202503, b) == "K+0" and M.nhan_svc(202503.0, b) == "K+0" and M.nhan_svc("202503", b) == "K+0"
    assert M.nhan_svc(202412, b) == "K-3" and M.nhan_svc(202506, b) == "K+3" and M.nhan_svc(202603, b) == "K+12"


@pytest.mark.parametrize("v", [202513, 202500, 2026011, 2025, 12, "abc", "202503x", True, 1e12, 45.5])
def test_nhan_svc_loai_gia_tri_khong_phai_ky_hay_ngay(v):
    assert M.nhan_svc(v, serial(2025, 3, 15)) is None


def test_nhan_svc_khong_bao_gio_ra_lech_hang_nghin_thang():
    # lỗi đã xảy ra: đọc `202503` như serial ngày ⇒ nhãn `T+5145`. Mọi nhãn phải trong ±120 tháng.
    import re
    for v in (202401, 202503, 202612, serial(2025, 3, 1), serial(2026, 12, 31)):
        n = M.nhan_svc(v, serial(2025, 3, 15))
        assert n is not None and abs(int(re.match(r"[KT]([+-]\d+)", n).group(1))) <= 120, (v, n)
