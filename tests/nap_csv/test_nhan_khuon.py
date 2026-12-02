# -*- coding: utf-8 -*-
"""`fls/nap_csv/nhan_khuon.py` — WO-415 · AX5 rút (bốn kết cục `KET_NHAN`) · AC-A4.

`nhan(noi_dung, ten, ban_da_duyet)` ⇒ `RI_KHOP` · `DA_DUYET` · `KHUON_MOI` · `DO`. ⛔ đọc TÊN tệp để quyết (bài `NK_ten_tep_khong_anh_huong`).
Đ3: mọi vòng lặp khai mẫu số (5 tệp RI hợp lệ). Đ5: `mong` cạnh phép so.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from fls.nap_csv import nhan_khuon as nk
from fls.nap_csv.khuon_anh_xa import KET_NHAN

GOC = Path(__file__).resolve().parents[2]
CSV_GOC = GOC / "tests" / "fixture" / "csv_goc"
CSV_LO = GOC / "tests" / "fixture" / "csv_lo"
MONG_SO_RI_HOP_LE = 5


def doc(p: Path) -> bytes:
    return p.read_bytes()


def ban(ten: str) -> dict:
    return json.loads((CSV_GOC / "anh_xa" / ten).read_text(encoding="utf-8"))


def da_duyet(*bans: dict) -> dict[str, dict]:
    return {b["van_tay_khuon"]: b for b in bans}


# ───────────────────────────── ① RI_KHOP ─────────────────────────────
def test_AC_A4_tep_RI_hop_le_cua_N0_5_tren_5_la_RI_KHOP():
    tep = sorted((CSV_LO / "hop_le").glob("*.csv"))
    assert len(tep) == MONG_SO_RI_HOP_LE                                     # Đ3: mẫu số 5 ≠ 0
    ho = {}
    for p in tep:
        r = nk.nhan(doc(p), p.name, {})
        assert r["ket"] == "RI_KHOP", (p.name, r)
        assert r["ho"] in ("bank", "p100", "h1000", "plt")
        assert r["luat"] == []
        assert r["hang_tieu_de"] >= 1 and r["van_tay_khuon"] and r["ten_cot_goc"]
        ho[p.name] = r["ho"]
    assert ho == {"bank_dang7.csv": "bank", "bank_l1.csv": "bank", "fps_pm.csv": "p100", "h1000.csv": "h1000", "plt.csv": "plt"}


def test_RI_KHOP_hang_tieu_de_dung_hang_dem_cua_tep_mau():
    r = nk.nhan(doc(CSV_LO / "hop_le" / "bank_l1.csv"), "x.csv", {})
    assert r["hang_tieu_de"] == 3                                            # AP: L1 hàng tiêu đề 3 (hàng đệm 2)
    r7 = nk.nhan(doc(CSV_LO / "hop_le" / "bank_dang7.csv"), "x.csv", {})
    assert r7["hang_tieu_de"] == 2


def test_RI_KHOP_di_truoc_DA_DUYET_ngay_ca_khi_van_tay_khuon_co_trong_ban_da_duyet():
    p = CSV_LO / "hop_le" / "bank_dang7.csv"
    r0 = nk.nhan(doc(p), p.name, {})
    gia = {r0["van_tay_khuon"]: {"ho": "bank"}}
    assert nk.nhan(doc(p), p.name, gia)["ket"] == "RI_KHOP"


def test_tep_ghep_hai_ho_do_R_NHAN_HO_02():
    r = nk.nhan(doc(CSV_LO / "loi" / "T1_hai_ho_khop_cung_luc.csv"), "t1.csv", {})
    assert r["ket"] == "DO" and r["luat"] == ["R-NHAN-HO-02"], r


# ───────────────────────────── ③ DA_DUYET ─────────────────────────────
@pytest.mark.parametrize("tep,ban_ten", [("bank_transactions_sd1.csv", "bank_sd1.json"),
                                          ("bank_transactions_sd4.csv", "bank_sd4.json"),
                                          ("mot_cot_co_dau_sd5.csv", "mot_cot_sd5.json")])
def test_DA_DUYET_khop_van_tay_ban_viet_tay(tep, ban_ten):
    b = ban(ban_ten)
    r = nk.nhan(doc(CSV_GOC / tep), tep, da_duyet(b), ho="bank")                    # R1-01: họ chủ chọn (bank ≡ cash ⇒ ⛔ đoán)
    assert r["ket"] == "DA_DUYET", r
    assert r["ho"] == "bank" and r["van_tay_khuon"] == b["van_tay_khuon"]
    assert r["hang_tieu_de"] == b["hang_tieu_de"]
    assert r["ten_cot_goc"] == b["ten_cot_goc"]
    assert r["luat"] == [] and r["cot_khac"] is None


def test_hai_tep_cung_khuon_cung_van_tay_khong_phu_thuoc_noi_dung():
    a = nk.nhan(doc(CSV_GOC / "bank_transactions_sd1.csv"), "a", {})
    b = nk.nhan(doc(CSV_GOC / "bank_transactions_sd4.csv"), "b", {})
    assert a["van_tay_khuon"] == b["van_tay_khuon"]                          # (a) và (b) cùng khuôn


# ───────────────────────────── ④ KHUON_MOI ─────────────────────────────
def test_KHUON_MOI_khi_khong_co_ban_da_duyet_nao():
    r = nk.nhan(doc(CSV_GOC / "bank_transactions_sd1.csv"), "a.csv", {})
    assert r["ket"] == "KHUON_MOI"
    assert r["luat"] == ["R-ANHXA-02"]
    assert r["cot_khac"] is None                                             # ⛔ có bản để so ⇒ không bịa cột khác
    assert r["hang_tieu_de"] == 1 and len(r["ten_cot_goc"]) == 10


def test_KHUON_MOI_nem_cot_thieu_thua_doi_cho_so_voi_ban_da_duyet_gan_nhat():
    b = ban("bank_sd1.json")
    r = nk.nhan(doc(CSV_GOC / "bank_khuon_doi.csv"), "e.csv", da_duyet(b))
    assert r["ket"] == "KHUON_MOI"
    assert r["luat"] == ["R-ANHXA-02", "R-ANHXA-03"]
    ck = r["cot_khac"]
    assert ck["so_voi"] == b["van_tay_khuon"]
    assert ck["thieu"] == ["Source"]                                         # có ở bản duyệt, ⛔ có ở tệp
    assert ck["thua"] == ["Branch"]                                          # có ở tệp, ⛔ có ở bản duyệt
    assert ck["doi_cho"] == ["Credit", "Debit"]                              # cùng tên, khác vị trí tương đối (sắp để tất định)


def test_KHUON_MOI_chon_ban_gan_nhat_it_cot_khac_nhat_va_tat_dinh():
    gan, xa = ban("bank_sd1.json"), ban("mot_cot_sd5.json")
    r1 = nk.nhan(doc(CSV_GOC / "bank_khuon_doi.csv"), "e", da_duyet(xa, gan))
    r2 = nk.nhan(doc(CSV_GOC / "bank_khuon_doi.csv"), "e", da_duyet(gan, xa))
    assert r1 == r2                                                          # thứ tự nạp ⛔ đổi kết quả
    assert r1["cot_khac"]["so_voi"] == gan["van_tay_khuon"]


def test_KHUON_MOI_hang_tieu_de_nam_o_hang_3_khi_co_2_hang_dem():
    r = nk.nhan(doc(CSV_GOC / "mot_cot_co_dau_sd5.csv"), "c", {})
    assert r["ket"] == "KHUON_MOI" and r["hang_tieu_de"] == 3
    assert r["ten_cot_goc"][3] == "Amount"


# ───────────────────────────── ② DO ─────────────────────────────
def test_DO_R_ANHXA_01_khong_tim_ra_hang_tieu_de_trong_10_hang_dau():
    r = nk.nhan(doc(CSV_GOC / "loi_tieu_de_la.csv"), "x", {})
    assert r["ket"] == "DO" and r["luat"] == ["R-ANHXA-01"]
    assert r["hang_tieu_de"] is None and r["van_tay_khuon"] is None and r["ten_cot_goc"] == []


def test_DO_khi_tieu_de_nam_sau_hang_thu_10():
    dem = "".join(f"dòng đệm {i}\n" for i in range(10))                      # 10 hàng đệm ⇒ tiêu đề ở hàng 11
    van = dem + doc(CSV_GOC / "bank_transactions_sd1.csv").decode("utf-8")
    r = nk.nhan(van.encode("utf-8"), "x", {})
    assert r["ket"] == "DO" and r["luat"] == ["R-ANHXA-01"]
    van9 = ("".join(f"dòng đệm {i}\n" for i in range(9)) + doc(CSV_GOC / "bank_transactions_sd1.csv").decode("utf-8"))
    assert nk.nhan(van9.encode("utf-8"), "x", {})["hang_tieu_de"] == 10      # biên: hàng 10 vẫn nhận


def test_DO_tep_rong_va_tep_khong_phai_utf8():
    assert nk.nhan(b"", "x", {})["ket"] == "DO"
    r = nk.nhan("Ngày,Số,Diễn giải\n".encode("utf-16"), "x", {})
    assert r["ket"] == "DO" and r["luat"] in (["R-DOC-01"], ["R-ANHXA-01"])


def test_hang_tieu_de_theo_quy_tac_chung_can_con_du_lieu_phia_sau_va_70_phan_tram_chu():
    """Quy tắc CHUNG `nhan` ↔ `de_xuat` (02/12): nhiều ô chữ nhất · ≥ 3 · ≥ 70 % chữ · CÒN dữ liệu sau (⛔ đòi hàng sau có số/ngày)."""
    assert nk.nhan(b"Cot mot,Cot hai,Cot ba\n", "x", {})["ket"] == "DO"                     # chỉ tiêu đề, 0 hàng sau
    assert nk.nhan("Cột một,Cột hai,Cột ba\nchữ,chữ,chữ\n".encode(), "x", {})["ket"] == "KHUON_MOI"
    van = "Cột một,Cột hai,5,6,7\nchữ,chữ,1,2,3\n"                                        # 2/5 chữ = 40 % < 70 %
    assert nk.nhan(van.encode(), "x", {})["ket"] == "DO"


# ───────────────────────────── vân tay · tên tệp · tập kết cục ─────────────────────────────
def test_van_tay_khuon_NFC_casefold_dung_thu_tu():
    a = ["Ngày chứng từ", "Số chứng từ", "Diễn giải"]
    phan_ra = ["Ngày chứng từ".encode("utf-8").decode("utf-8")]
    import unicodedata
    nfd = [unicodedata.normalize("NFD", t) for t in a]
    assert nk.van_tay_khuon(a) == nk.van_tay_khuon(nfd)                      # NFC
    assert nk.van_tay_khuon(a) == nk.van_tay_khuon([t.upper() for t in a])   # casefold
    assert nk.van_tay_khuon(a) == nk.van_tay_khuon([f"  {t} " for t in a])   # khoảng trắng thừa
    assert nk.van_tay_khuon(a) != nk.van_tay_khuon([a[1], a[0], a[2]])       # ĐÚNG THỨ TỰ
    assert nk.van_tay_khuon(a) != nk.van_tay_khuon(a[:2])
    assert len(nk.van_tay_khuon(a)) == 64 and phan_ra


def test_van_tay_khuon_cung_cong_thuc_voi_tool_sinh_fixture():
    import sinh_csv_goc as sg
    ten = ["Transaction date", "Ghi chú", "Ngày"]
    assert nk.van_tay_khuon(ten) == sg.van_tay_khuon(ten)


def test_NK_ten_tep_khong_anh_huong_ket_qua():
    nd = doc(CSV_GOC / "bank_transactions_sd1.csv")
    b = ban("bank_sd1.json")
    assert nk.nhan(nd, "bank_sd1.csv", da_duyet(b), ho="bank") == nk.nhan(nd, "bất_kỳ_tên_nào.xlsx", da_duyet(b), ho="bank")   # ⛔ ngoại lệ: tên CHỈ phân xử hoà bank/cash khi ⛔ chọn họ
    ri = doc(CSV_LO / "hop_le" / "bank_l1.csv")
    assert nk.nhan(ri, "A.csv", {}) == nk.nhan(ri, "tep_loi_T1.csv", {})


def test_bon_ket_cuc_moi_cai_xuat_hien_it_nhat_mot_lan_va_khop_KET_NHAN():
    gap = {
        nk.nhan(doc(CSV_LO / "hop_le" / "bank_l1.csv"), "", {})["ket"],
        nk.nhan(doc(CSV_GOC / "bank_transactions_sd1.csv"), "", da_duyet(ban("bank_sd1.json")), ho="bank")["ket"],
        nk.nhan(doc(CSV_GOC / "bank_transactions_sd1.csv"), "", {})["ket"],
        nk.nhan(doc(CSV_GOC / "loi_tieu_de_la.csv"), "", {})["ket"],
    }
    assert gap == set(KET_NHAN) and len(KET_NHAN) == 4


def test_ket_qua_moi_khoa_hop_dong_va_khong_doc_gia_tri_o():
    r = nk.nhan(doc(CSV_GOC / "bank_transactions_sd1.csv"), "x", {})
    assert set(r) == {"ket", "ho", "hang_tieu_de", "van_tay_khuon", "ten_cot_goc", "luat", "cot_khac"}
    chuoi = json.dumps(r, ensure_ascii=False)
    assert "giao dịch giả" not in chuoi and "FAKE-REF" not in chuoi         # CHỈ tên cột — ⛔ giá trị ô
