# -*- coding: utf-8 -*-
"""WO-419 · `fls/nap_csv/de_xuat_anh_xa.py` — A1 đề xuất bản ánh xạ (T1b rút · AX11 rút). AC-B1…B4.

Thứ tự viết: bài ĐỎ trước (chưa có mã) rồi mã. Đột biến (phá nguồn → chạy → xem ĐỎ → trả nguyên) ghi ở BG-420.
⭐ Đ3: mẫu số trước (số lời gọi mô hình · số ô tiền trong tệp). ⭐ Đ5: cổng khai `mong`."""
from __future__ import annotations

import json
import re

import pytest

from fls.agent import mo_hinh as mh
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.nap_csv import ho_so_cot as hs
from fls.nap_csv import khai_ho, khuon_anh_xa as k
from tests.nap_csv.fixture_goc_b import MOC_TIEN, bank_tep, bank_tep_dau_don

KY = "2026-09"


def _luoc_do(ho):
    from fls.nap_csv._doc_ri import LUOC_DO          # 4A1: lược đồ RI = hop_dong_4a.RI_* theo họ (⛔ ri_thang.LUOC_DO của đường cũ)
    return LUOC_DO[ho]


class Gian:
    """Nhà cung cấp GIẢ ghi ĐÚNG byte nó nhận; trả `tra` (chữ) hoặc ném `loi`."""
    ten = "gian"

    def __init__(self, tra: str | None = None, loi: Exception | None = None, usd: float = 0.0):
        self.tra, self.loi, self.usd, self.nhan, self.nhat_ky = tra, loi, usd, [], []

    def goi(self, yeu_cau: dict) -> dict:
        self.nhan.append(json.dumps(yeu_cau, ensure_ascii=False))
        if self.nhat_ky is not None and self.usd:
            self.nhat_ky.append(mh.NhatKyGoi("anthropic/claude-sonnet-5.5", 1, 1, 0, 0, 0.1, self.usd, "end_turn", "x", "y",
                                             duong=mh.DUONG_OPENROUTER, nguon_usd=mh.NGUON_USD_THAT))
        if self.loi:
            raise self.loi
        return {"stop_reason": "end_turn", "content": [{"type": "text", "text": self.tra or "{}"}]}


def _ban_dung_bank() -> dict:
    return {"ho": "bank", "cot": [
        {"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Transaction date", "thu_tu": "DM"},
        {"ri": "Số chứng từ", "phep": "CHON", "goc": "Reference number"},
        {"ri": "Diễn giải", "phep": "CHON", "goc": "Description"},
        {"ri": "Đơn vị tiền tệ", "phep": "CHON", "goc": "Currency"},
        {"ri": "Tài khoản", "phep": "CHON", "goc": "Source"},                                    # A1-04: Tài khoản = NGUYÊN Source
        {"ri": "Mã TK", "phep": "TRICH", "goc": "Source", "mau": "TK_TU_SOURCE"}],             # REGEX chỉ vào Mã TK
        "quy_tac_dau": "SD-1", "cot_no": "Debit", "cot_co": "Credit", "cot_tien_co_dau": None,
        "bo": ["Num", "Check trùng", ","], "ly_do": {"*": "Tên cột Anh khớp từ đồng nghĩa", "Tài khoản": "Source có mã TK giữa | và _"},
        "do_tin": {"Ngày chứng từ": 0.9, "Số chứng từ": 0.9, "Diễn giải": 0.9, "Đơn vị tiền tệ": 0.9, "Tài khoản": 0.6, "Mã TK": 0.6}}


# ───────────────────────────── AC-B1 · heuristic ─────────────────────────────
def test_B1_heuristic_bank_phu_du_cot_bat_buoc_tru_tai_khoan():
    b = dx.de_xuat(bank_tep(), "Bank Transactions.csv", KY, None)
    assert b["nguon_de_xuat"] == "heuristic" and b["ho"] == "bank" and b["trang_thai"] == "DE_XUAT"
    phu = {c["ri"] for c in b["cot"]} | ({"PS Nợ", "PS Có"} if b["cot_no"] and b["cot_co"] else set())
    bat_buoc = set(dx.BAT_BUOC["bank"])
    assert len(bat_buoc) == 6                                                         # Đ4: 6 = khoá giao dịch bank (Q4 chủ chốt)
    assert bat_buoc - phu == set() and b["thieu"] == []                               # RR1 (orchestrator chốt (a)): TK = TRICH mẫu danh mục trên Source
    tk = next(c for c in b["cot"] if c["ri"] == "Tài khoản")
    assert tk == {"ri": "Tài khoản", "phep": "CHON", "goc": "Source"}                       # 4A1 · A1-04: Tài khoản = NGUYÊN chuỗi Source
    ma = next(c for c in b["cot"] if c["ri"] == "Mã TK")
    assert ma["phep"] == "TRICH" and ma["goc"] == "Source" and ma["mau"] == "TK_TU_SOURCE" and ma["mau"] in k.MAU_TRICH
    assert b["quy_tac_dau"] == "SD-1" and (b["cot_no"], b["cot_co"]) == ("Debit", "Credit")
    ng = next(c for c in b["cot"] if c["ri"] == "Ngày chứng từ")
    assert ng["phep"] == "NGAY" and ng["goc"] == "Transaction date" and ng["thu_tu"] == "DM"
    assert next(c for c in b["cot"] if c["ri"] == "Số chứng từ")["goc"] == "Reference number"
    assert next(c for c in b["cot"] if c["ri"] == "Diễn giải")["goc"] == "Description"


def test_B1_ban_hop_le_theo_K1_va_do_dac_hieu():
    b = dx.de_xuat(bank_tep(), "x.csv", KY, None)
    assert set(k.KHOA_BAN) <= set(b)
    assert b["phien_ban_luoc_do"] == k.PHIEN_BAN_LUOC_DO and b["hang_tieu_de"] == 2    # 1-based như `TepDoc.dong_td` của R0
    assert b["ten_cot_goc"][:3] == ["Transaction date", "Description", "Currency"]
    assert b["van_tay_khuon"] == hs.van_tay_khuon(b["ten_cot_goc"])
    for c in b["cot"]:
        assert set(c) <= set(k.KHOA_COT) and c["phep"] in k.PHEP and c["ri"] in _luoc_do(b["ho"])
    assert b["quy_tac_dau"] in k.QUY_TAC_DAU and b["canh"]["do_tin_chung"] in ("cao", "vừa", "thấp")
    assert isinstance(b["ly_do"], dict) and "*" in b["ly_do"] and set(b["ly_do"]) - {"*"} <= set(_luoc_do("bank"))      # orchestrator 02/12: {tên cột RI: một câu}
    assert isinstance(b["do_tin"], dict) and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in b["do_tin"].values())
    assert {c["ri"] for c in b["cot"]} <= set(b["do_tin"]) and {"PS Nợ", "PS Có"} <= set(b["ly_do"])
    assert set(b["bo"]) == {"Check trùng", ","}                                      # cột gốc không thuộc RI ⇒ bỏ, nêu tên (Source ĐÃ dùng · `Num` ĐÃ ánh xạ — 4A1)
    assert dx.kiem_ban(b, b["ten_cot_goc"]) == []                                    # cùng bộ kiểm dùng cho đầu ra mô hình


def test_B1_source_khong_khop_mau_thi_tai_khoan_van_la_nguyen_source_ma_tk_do_tin_thap():
    """4A1 · A1-04: `Tài khoản` = nguyên Source ⇒ ⛔ phụ thuộc mẫu; `Mã TK` (REGEX) vẫn đề xuất nhưng ĐỘ TIN THẤP khi < 90% ô khớp (Đ3/Đ5:
    mẫu số 8 ≠ 0). Ô ⛔ khớp ⇒ `chuan_hoa` để `Mã TK` rỗng + đếm (⛔ chặn)."""
    tep = bank_tep(source="Bank A")
    b = dx.de_xuat(tep, "x.csv", KY, None)
    assert b["thieu"] == [] and next(c for c in b["cot"] if c["ri"] == "Tài khoản")["phep"] == "CHON"
    assert next(c for c in b["cot"] if c["ri"] == "Mã TK")["phep"] == "TRICH"
    assert b["do_tin"]["Mã TK"] == dx.SO_TIN["thấp"] and "0%" in b["ly_do"]["Mã TK"]
    assert dx.de_xuat(bank_tep(), "x.csv", KY, None, ho="bank")["do_tin"]["Mã TK"] == dx.SO_TIN["cao"]
    assert dx.ty_le_khop_mau(bank_tep(), "Source", "TK_TU_SOURCE") == (8, 8)         # (ô khớp, ô có chữ) — mẫu số 8 ≠ 0
    assert dx.ty_le_khop_mau(tep, "Source", "TK_TU_SOURCE") == (0, 8)


def test_B1_dau_don_SD5_va_ngay_iso():
    b = dx.de_xuat(bank_tep_dau_don(), "y.csv", KY, None)
    assert b["quy_tac_dau"] == "SD-5" and b["cot_tien_co_dau"] == "Amount" and b["cot_no"] is None
    assert next(c for c in b["cot"] if c["ri"] == "Ngày chứng từ")["thu_tu"] == "YMD"
    assert b["thieu"] == ["Tài khoản"]                                               # tệp này không có cột Source ⇒ TK thiếu


def test_ghim_van_tay_khuon_bang_nhan_cua_lan_A_va_la_64_hex():
    """Orchestrator 02/12 ③: cùng tệp ⇒ `de_xuat(...)["van_tay_khuon"] == nhan(...)["van_tay_khuon"]` (sha256 64 hex, hàm của làn A)."""
    from fls.nap_csv import nhan_khuon
    for tep in (bank_tep(), bank_tep_dau_don(), bank_tep(dau_phan_cach=";")):
        d = dx.de_xuat(tep, "x.csv", KY, None)
        n = nhan_khuon.nhan(tep, "x.csv", {})
        assert n["ket"] == "KHUON_MOI"                                                  # tệp lạ chưa duyệt ⇒ A trả KHUON_MOI (mẫu số: 3 tệp)
        assert d["van_tay_khuon"] == n["van_tay_khuon"] and re.fullmatch(r"[0-9a-f]{64}", d["van_tay_khuon"])
        assert d["hang_tieu_de"] == n["hang_tieu_de"] and d["ten_cot_goc"] == n["ten_cot_goc"]
    assert hs.van_tay_khuon is nhan_khuon.van_tay_khuon                               # MỘT hàm, ⛔ chép công thức


def test_ly_do_va_do_tin_khoan_dung_cau_chu_va_nhan_chu_tu_mo_hinh():
    ban = {**_ban_dung_bank(), "ly_do": "Một câu chung", "do_tin": "vừa"}
    b = dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)))
    assert b["nguon_de_xuat"].startswith("a1:") and b["ly_do"]["*"] == "Một câu chung"
    ri_mo_hinh = {c["ri"] for c in ban["cot"]}
    assert {x: v for x, v in b["do_tin"].items() if x in ri_mo_hinh} == {x: 0.6 for x in ri_mo_hinh}     # nhãn chữ ⇒ số cho mọi cột RI của MÔ HÌNH
    assert {c["ri"] for c in b["cot"]} - ri_mo_hinh == {"Sổ"}                                           # MÃ thêm cột do QUY TẮC (A1-04)


def test_B1_tat_dinh_hai_lan_cung_ban():
    assert dx.de_xuat(bank_tep(), "x.csv", KY, None) == dx.de_xuat(bank_tep(), "x.csv", KY, None)


def test_B1_khong_nhan_ho_theo_ten_tep():
    a = dx.de_xuat(bank_tep(), "FPS_so-chi-pm.csv", KY, None)
    assert a["ho"] == "bank"                                                         # tên tệp lừa ⇒ ⛔ nghe (AP: ⛔ nhận theo tên tệp)


def test_B1_cot_cam_email_vao_bo_va_khong_vao_loi_goi():
    b = "Transaction date,Email Address,Description,Currency,Debit,Credit,Reference number\n13/09/2026,x@y.vn,A,VND,100,,R1\n".encode()
    spy = Gian(tra=json.dumps(_ban_dung_bank() | {"bo": []}))
    out = dx.de_xuat(b, "e.csv", KY, spy)
    assert "Email Address" in out["bo"] and "x@y.vn" not in spy.nhan[0]
    assert "Email Address" in spy.nhan[0]                                            # TÊN cột thì được (như CLAUDE.md), giá trị thì ⛔


def test_B1_cot_bat_buoc_cac_ho():
    assert dx.BAT_BUOC["p100"] == ("ID PMLine", "Reference number")                  # AP §4.5.1.5 ②: FPS 2 khoá
    assert dx.BAT_BUOC["h1000"] == tuple(c for c in khai_ho.KEY7 if c in _luoc_do("h1000"))        # H1000 = KEY7 ∩ LUOC_DO (R1-01)
    assert dx.BAT_BUOC["plt"] == ("Khoá B", "ITL ID", "PE Amount", "PM Amount")                    # 4A1 GIẢ ĐỊNH: PLT có bắt buộc (trước: None = ⛔ đo được)
    assert dx.BAT_BUOC["cash"] == dx.BAT_BUOC["bank"] and dx.BAT_BUOC["pe"] == ("ID PESlip", "ID PELine") and dx.BAT_BUOC["pi"] == ("ID PISlip", "ID PILine")


# ───────────────────────────── mô hình GIẢ đúng ─────────────────────────────
def test_mo_hinh_gia_dung_duoc_nhan_nguon_a1_va_kiem_ma():
    spy = Gian(tra=json.dumps(_ban_dung_bank()))
    b = dx.de_xuat(bank_tep(), "x.csv", KY, spy)
    assert len(spy.nhan) == 1                                                        # mẫu số: ĐÚNG 1 lời gọi
    assert b["nguon_de_xuat"].startswith("a1:") and b["canh"]["do_tin_chung"] == "vừa" and b["do_tin"]["Tài khoản"] == 0.6
    assert b["ten_cot_goc"] and b["van_tay_khuon"] == hs.van_tay_khuon(b["ten_cot_goc"])    # trường do MÃ đo, ⛔ tin mô hình
    assert b["thieu"] == [] and b["canh"]["ma_lui"] is None
    ban = _ban_dung_bank()
    ban["cot"] = [c for c in ban["cot"] if c["ri"] != "Tài khoản"]
    assert dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)))["thieu"] == ["Tài khoản"]   # hợp lệ mà ⛔ phủ ⇒ nêu `thieu`


def test_mo_hinh_gia_boc_hang_rao_json():
    spy = Gian(tra="```json\n" + json.dumps(_ban_dung_bank()) + "\n```")
    assert dx.de_xuat(bank_tep(), "x.csv", KY, spy)["nguon_de_xuat"].startswith("a1:")


# ───────────────────────────── AC-B3 · lùi về heuristic CÓ TÊN ─────────────────────────────
def _loi_ban():
    return _ban_dung_bank()


CA_HONG = {
    "json_hong": ("{không phải json", "JSON_HONG"),
    "ri_ngoai_luoc_do": (json.dumps({**_loi_ban(), "cot": [{"ri": "Cột Bịa", "phep": "CHON", "goc": "Description"}]}), "SAI_LUOC_DO"),
    "phep_ngoai": (json.dumps({**_loi_ban(), "cot": [{"ri": "Diễn giải", "phep": "CONG_THUC", "goc": "Description"}]}), "SAI_LUOC_DO"),
    "quy_tac_ngoai": (json.dumps({**_loi_ban(), "quy_tac_dau": "SD-9"}), "SAI_LUOC_DO"),
    "goc_khong_ton_tai": (json.dumps({**_loi_ban(), "cot": [{"ri": "Diễn giải", "phep": "CHON", "goc": "Cột Không Có"}]}), "SAI_LUOC_DO"),
    "mau_trich_bia": (json.dumps({**_loi_ban(), "cot": [{"ri": "Tài khoản", "phep": "TRICH", "goc": "Source", "mau": "BIA"}]}), "SAI_LUOC_DO"),
    "mau_trich_tu_viet": (json.dumps({**_loi_ban(), "cot": [{"ri": "Tài khoản", "phep": "TRICH", "goc": "Source", "mau": "(\\d+)_"}]}), "SAI_LUOC_DO"),
    "trich_thieu_mau": (json.dumps({**_loi_ban(), "cot": [{"ri": "Tài khoản", "phep": "TRICH", "goc": "Source"}]}), "SAI_LUOC_DO"),
    "ho_la": (json.dumps({**_loi_ban(), "ho": "xyz"}), "SAI_LUOC_DO"),
    "ngay_thieu_thu_tu": (json.dumps({**_loi_ban(), "cot": [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Transaction date"}]}), "SAI_LUOC_DO"),
    "ly_do_khoa_bia": (json.dumps({**_loi_ban(), "ly_do": {"Cột Bịa": "x"}}), "SAI_LUOC_DO"),
    "do_tin_ngoai_khoang": (json.dumps({**_loi_ban(), "do_tin": {"Số chứng từ": 7}}), "SAI_LUOC_DO"),
    "do_tin_la": (json.dumps({**_loi_ban(), "do_tin": "chắc chắn"}), "SAI_LUOC_DO"),
    "khong_la_object": ("[1, 2, 3]", "SAI_LUOC_DO"),
}


@pytest.mark.parametrize("ten", sorted(CA_HONG))
def test_B3_mo_hinh_tra_hong_van_co_de_xuat_heuristic_va_ly_do_co_ten(ten):
    tra, ma = CA_HONG[ten]
    b = dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=tra))
    assert b["canh"]["ma_lui"] == ma and b["nguon_de_xuat"] == "heuristic"
    assert "mô hình trả sai lược đồ" in b["ly_do"]["*"] and ma in b["ly_do"]["*"]               # ⛔ ngoại lệ trần trụi
    assert b["thieu"] == [] and dx.kiem_ban(b, b["ten_cot_goc"]) == []


def test_B3_loi_ma_hoa_vuot_tran_loi_api_cam_goi_deu_co_ten():
    cac = {"VUOT_TRAN": mh.VuotTran("đã tiêu ~0.25 USD ≥ trần"), "LOI_API": mh.LoiApi("HTTP 503 — tạm thời"),
           "CAM_GOI": mh.CamGoiThat("⛔ gọi API thật: thiếu khoá")}
    for ma, loi in cac.items():
        b = dx.de_xuat(bank_tep(), "x.csv", KY, Gian(loi=loi))
        assert b["canh"]["ma_lui"] == ma and ma in b["ly_do"]["*"] and b["nguon_de_xuat"] == "heuristic"


def test_B3_usd_that_vuot_tran_020_bi_bo_dau_ra_dung_duoc():
    spy = Gian(tra=json.dumps(_ban_dung_bank()), usd=0.31)                           # lời gọi đã tiêu 0,31 > 0,20 (tiền đã mất ⇒ khai)
    b = dx.de_xuat(bank_tep(), "x.csv", KY, spy)
    assert dx.TRAN_USD_MOI_TEP == 0.20 and b["canh"]["ma_lui"] == "VUOT_TRAN" and b["nguon_de_xuat"] == "heuristic"
    assert b["chi_phi"]["usd"] == pytest.approx(0.31) and b["chi_phi"]["nguon_usd"] == "THẬT"


def test_B3_uoc_usd_vuot_tran_thi_khong_goi():
    spy = Gian(tra=json.dumps(_ban_dung_bank()))
    spy.tran_usd = 0.0000001                                                         # trần cực nhỏ ⇒ ước lời gọi ≥ trần ⇒ ⛔ gửi
    b = dx.de_xuat(bank_tep(), "x.csv", KY, spy)
    assert spy.nhan == [] and b["canh"]["ma_lui"] == "VUOT_TRAN" and "VUOT_TRAN" in b["ly_do"]["*"]


# ───────────────────────────── AC-B2 · canh tiền R-ANHXA-04 ─────────────────────────────
def _so_chuoi(m: str) -> set[str]:
    d = re.sub(r"\D", "", m)
    return {d, re.sub(r"\D", "", m.split(".")[0]) if m.count(".") == 1 and len(m.split(".")[-1]) != 3 else d}


@pytest.mark.parametrize("tien_trong_chu", [True, False])
def test_B2_loi_goi_khong_mang_gia_tri_tien_nao(tien_trong_chu):
    spy = Gian(tra=json.dumps(_ban_dung_bank()))
    dx.de_xuat(bank_tep(tien_trong_chu=tien_trong_chu), "x.csv", KY, spy)
    assert len(spy.nhan) == 1
    van = spy.nhan[0]
    for m in MOC_TIEN:                                                               # 5 mốc × 3 dạng (nghìn-phẩy · nghìn-chấm · liền)
        for dang in {m, m.replace(",", "."), m.replace(",", "").replace(".", ""), m.replace(".", "").replace(",", "")}:
            assert dang not in van, dang
    assert "NGUYEN VAN AN" not in van and "12345678" not in van and "123456" not in van       # tên người · số TK · chuỗi số ≥ 6
    assert dx.dau_ro(bank_tep(tien_trong_chu=tien_trong_chu), van) == 0


def test_B2_dau_ro_bang_0_tren_moi_fixture():
    for b in (bank_tep(), bank_tep(tien_trong_chu=False), bank_tep_dau_don(), bank_tep_dau_don(dau_am=False), bank_tep(dau_phan_cach=";")):
        spy = Gian(tra=json.dumps(_ban_dung_bank()))
        out = dx.de_xuat(b, "x.csv", KY, spy)
        dem = sum(dx.dau_ro(b, van) for van in spy.nhan) + dx.dau_ro(b, json.dumps(out, ensure_ascii=False))
        assert dem == 0 and out["canh"]["ma_lui"] in (None, "SAI_LUOC_DO") and len(spy.nhan) == 1


def test_B2_dau_ro_bat_duoc_o_tap_co_ro():
    """Đ5: phép đo phải có khả năng ĐỎ — đưa một mốc vào văn bản ⇒ đếm > 0, nếu không là cổng câm."""
    assert dx.dau_ro(bank_tep(), "chép " + MOC_TIEN[0]) >= 1
    assert dx.dau_ro(bank_tep(), "chép " + MOC_TIEN[1].replace(",", "")) >= 1
    assert dx.dau_ro(bank_tep(), "chép 2345678") >= 1                                # dạng liền của `2.345.678`
    assert dx.dau_ro(bank_tep(), "SD-1 · NG-1 · vị trí 3") == 0


def test_B2_dau_nghin_o_dau_ra_la_do_ca_khi_chi_4_chu_so_co_dau():
    """R1-08 / X11: luật `\\d{1,3}([.,]\\d{3})+` có bài riêng — `5,000` (4 chữ số, ⛔ bị luật ≥ 4 liền bắt)."""
    for t in ("tổng 5,000 dòng", "tổng 5.000 dòng"):
        b = dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=json.dumps({**_ban_dung_bank(), "ly_do": {"*": t}})))
        assert b["canh"]["ma_lui"] == "R-ANHXA-04", t


def test_B2_mo_hinh_gia_chep_mot_o_tien_thi_do_va_bo_de_xuat():
    for mau in (MOC_TIEN[0], MOC_TIEN[2], MOC_TIEN[4]):
        ban = {**_ban_dung_bank(), "ly_do": {"*": f"cột Debit thường có {mau}"}}
        b = dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)))
        assert b["canh"]["ma_lui"] == "R-ANHXA-04" and b["nguon_de_xuat"] == "heuristic"
        assert "R-ANHXA-04" in b["ly_do"]["*"] and mau not in json.dumps(b, ensure_ascii=False)       # đề xuất bị BỎ, ⛔ lan giá trị
    ban = {**_ban_dung_bank(), "cot": [{"ri": "Diễn giải", "phep": "HANG", "goc": "Description", "gia_tri": MOC_TIEN[3]}]}
    assert dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)))["canh"]["ma_lui"] == "R-ANHXA-04"


def test_B2_chuoi_so_dai_hoac_co_dau_phan_cach_o_dau_ra_la_do_dù_khong_trung_o_nao():
    ban = {**_ban_dung_bank(), "ly_do": {"*": "tổng 99999999 dòng"}}                         # AP ②(c): chuỗi ≥ 4 chữ số liền ⇒ ĐỎ
    assert dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)))["canh"]["ma_lui"] == "R-ANHXA-04"


def test_B2_CHUNG_MINH_DO_bo_buoc_che_thi_canh_loi_goi_bat(monkeypatch):
    """Đột biến (Đ5): thay bước che ô bằng hàm đồng nhất ⇒ canh phía VÀO phải ĐỎ và 0 byte tới mô hình."""
    monkeypatch.setattr(dx, "che_o", lambda gia_tri, kieu: gia_tri)
    spy = Gian(tra=json.dumps(_ban_dung_bank()))
    b = dx.de_xuat(bank_tep(), "x.csv", KY, spy)
    assert spy.nhan == [] and b["canh"]["ma_lui"] == "R-ANHXA-04" and b["nguon_de_xuat"] == "heuristic"
    assert "vào" in b["ly_do"]["*"] and "R-ANHXA-04" in b["ly_do"]["*"]


def test_B2_CHUNG_MINH_DO_bo_canh_dau_ra_thi_ro_lot(monkeypatch):
    """Đột biến thứ hai: canh phía RA tắt ⇒ đề xuất mang mốc LỌT — chứng minh canh thật sự cắn (bài trên xanh vì canh)."""
    monkeypatch.setattr(dx, "dau_ro_dau_ra", lambda *a, **kw: 0)
    ban = {**_ban_dung_bank(), "ly_do": {"*": f"cột Debit thường có {MOC_TIEN[0]}"}}
    b = dx.de_xuat(bank_tep(), "x.csv", KY, Gian(tra=json.dumps(ban)))
    assert MOC_TIEN[0] in json.dumps(b, ensure_ascii=False)                          # mốc lọt ⇒ canh phía RA mới là thứ chặn nó


def test_B2_ma_tran_che_o_theo_hinh_dang_khong_theo_danh_sach_cot():
    assert dx.che_o("1,234,567", "so") == "9,999,999" and dx.che_o("-987.654,32", "so") == "-999.999,99"
    assert dx.che_o("13/09/2026", "ngay") == "99/99/9999" and dx.che_o("2026-09-13", "ngay") == "9999-99-99"
    s = dx.che_o("CK 1.234.567 VND NGUYEN VAN AN FT123456789 0912345678 a@b.vn", "chu")
    for x in ("1.234.567", "NGUYEN VAN AN", "123456789", "0912345678", "a@b.vn"):
        assert x not in s, x
    assert dx.che_o("R | 12345678_TCB VND_TERASOFTS", "chu") == "R | <SO>_TCB VND_TERASOFTS"
    assert dx.che_o("NGAY 13/09/2026 HD", "chu") == "NGAY 99/99/9999 HD"                # R1-08 / X14: ngày TRONG chữ giữ hình dạng
    assert dx.che_o("NGAY 2026-09-13 HD", "chu") == "NGAY 9999-99-99 HD"


# ───────────────────────────── AC-B4 · lượt THẬT ─────────────────────────────
def test_B4_chot_that_vang_khoa_la_cam_goi_that_khong_roi_ve_gia(monkeypatch):
    """Lượt THẬT chỉ khi có `OPENROUTER_API_KEY`; vắng ⇒ `dung_ncc_that` ném `CamGoiThat` (0 byte), ⛔ im lặng rơi về GIẢ."""
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(mh.CamGoiThat):
        dx.dung_ncc_that(moi_truong={})
    assert dx.SLUG_A1 == "anthropic/claude-sonnet-5.5" and mh.loi_slug_openrouter(dx.SLUG_A1) is None      # ghim · có điểm cuối ZDR


def test_B4_ncc_that_mang_tran_020_va_zdr_qua_may_chu_gia(monkeypatch):
    """Adapter THẬT ↔ phiên HTTP GIẢ (⛔ mạng): trần 0,20/tệp · `zdr: true` · nhãn USD THẬT lấy từ `usage.cost`."""
    gui: list[dict] = []

    class Phan:
        status_code, headers = 200, {}

        def json(self):
            return {"id": "r1", "model": "anthropic/claude-sonnet-5.5", "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(_ban_dung_bank())}}],
                    "usage": {"prompt_tokens": 1500, "completion_tokens": 300, "cost": 0.0121}}

    class Phien:
        def post(self, url, headers=None, json=None, timeout=None):
            gui.append(json)
            return Phan()

    mt = {"OPENROUTER_API_KEY": "sk-test", mh.BIEN_NHA_CUNG_CAP: mh.DUONG_OPENROUTER, mh.BIEN_CHO_GOI: "1",
          mh.BIEN_OPENROUTER_DU_LIEU: "1", mh.BIEN_ZDR: "1"}
    ncc = dx.dung_ncc_that(moi_truong=mt, client=Phien())
    assert ncc.tran_usd == 0.20
    b = dx.de_xuat(bank_tep(), "x.csv", KY, ncc)
    assert b["nguon_de_xuat"] == "a1:anthropic/claude-sonnet-5.5" and b["chi_phi"] == {"so_goi": 1, "usd": 0.0121, "nguon_usd": "THẬT"}
    assert len(gui) == 1 and gui[0]["provider"]["zdr"] is True and gui[0]["model"] == "anthropic/claude-sonnet-5.5"
    assert b["chi_phi"]["usd"] <= dx.TRAN_USD_MOI_TEP


# ───────────────────────────── luật tệp ─────────────────────────────
def test_prompt_nam_o_fls_nap_csv_prompt_khong_o_skill_ri_thang():
    from pathlib import Path
    goc = Path(dx.__file__).resolve().parents[2]
    assert (goc / "fls/nap_csv/prompt/A1_de_xuat_anh_xa.md").is_file()
    assert not list((goc / "fls/agent/skill_ri_thang").rglob("*de_xuat*"))           # ⛔ đổi checksum agent R0
    van = (goc / "fls/nap_csv/prompt/A1_de_xuat_anh_xa.md").read_text(encoding="utf-8")
    for tu in k.PHEP + tuple(k.QUY_TAC_DAU) + k.THU_TU_NGAY:
        assert tu in van, tu                                                          # danh mục đóng KHAI trong prompt, đủ
    assert dx.checksum_prompt() == dx.checksum_prompt() and len(dx.checksum_prompt()) == 16


def test_K1_chi_doi_dung_cac_khoa_da_duoc_orchestrator_cho_phep():
    """Trước: so `git diff` với ref NEN (⛔ còn đúng sau WO-431 `DOI_HO` và WO-449 `dang_so`, cả hai orchestrator đã cho phép sửa K1). Nay ghim
    NỘI DUNG hợp đồng: bài đỏ khi ai đổi tập khoá mà ⛔ cập nhật chỗ này (cổng khai `mong`, Đ5). `skill_ri_thang` (checksum agent R0) vẫn ⛔ đụng."""
    import subprocess
    from pathlib import Path
    assert k.PHIEN_BAN_LUOC_DO == 2
    assert k.KHOA_BAN == ("phien_ban_luoc_do", "ho", "hang_tieu_de", "van_tay_khuon", "ten_cot_goc", "cot", "quy_tac_dau", "cot_no", "cot_co",
                          "cot_tien_co_dau", "bo", "ly_do", "do_tin", "nguon_de_xuat", "dang_so_tien")
    assert k.KHOA_COT == ("ri", "phep", "goc", "thu_tu", "gia_tri", "bang_tra", "mau", "dang_so")
    assert k.PHEP == ("CHON", "NGAY", "SO", "HANG", "TRA", "TRICH", "BO") and sorted(k.QUY_TAC_DAU) == ["SD-1", "SD-2", "SD-3", "SD-4", "SD-5"]
    assert k.SU_KIEN_LO[-1] == "DOI_HO" and len(k.SU_KIEN_LO) == 10
    goc = Path(dx.__file__).resolve().parents[2]
    if subprocess.run(["git", "rev-parse", "--verify", "-q", "origin/claude/bold-galileo-zukpaf"], capture_output=True, cwd=str(goc)).returncode:
        pytest.skip("không có ref nhánh làm việc (CI ngoài kho)")
    r = subprocess.run(["git", "diff", "--stat", "origin/claude/bold-galileo-zukpaf", "--", "fls/agent/skill_ri_thang"],
                       capture_output=True, text=True, cwd=str(goc))
    assert r.returncode == 0 and r.stdout.strip() == ""


def test_fixture_cua_lan_A_trich_tai_khoan_va_khong_ro():
    """Fixture chính thức của làn A (`tests/fixture/csv_goc/`): heuristic đủ 6 cột bank kể cả TK; dấu rò = 0 qua mô hình GIẢ."""
    from pathlib import Path
    goc = Path(dx.__file__).resolve().parents[2] / "tests/fixture/csv_goc"
    tep_ds = sorted(goc.glob("bank_transactions_sd*.csv"))
    assert len(tep_ds) >= 2                                                           # Đ3: mẫu số ≠ 0
    for p in tep_ds:
        b = p.read_bytes()
        d = dx.de_xuat(b, p.name, KY, None)
        assert d["ho"] == "bank" and d["thieu"] == [] and next(c for c in d["cot"] if c["ri"] == "Mã TK")["phep"] == "TRICH", p.name
        assert next(c for c in d["cot"] if c["ri"] == "Tài khoản")["phep"] == "CHON", p.name
        spy = Gian(tra=json.dumps(_ban_dung_bank()))
        out = dx.de_xuat(b, p.name, KY, spy)
        assert len(spy.nhan) == 1 and sum(dx.dau_ro(b, v) for v in spy.nhan) == 0 and out["canh"]["ma_lui"] is None, p.name
