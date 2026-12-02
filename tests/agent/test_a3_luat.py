# -*- coding: utf-8 -*-
"""`WO-449` làn 4A3 · A3-03/04/08/09 — `fls.agent.a3_luat.de_xuat`: đặc trưng + băm, chuỗi ①…⑥, `K±n`, PLT/H1000.

⭐ DỮ LIỆU BỊA RÕ RÀNG: mã TK `ZZ99`, Source `R | ZZ99_Bank Bia`, Số CT `FTBIA…`, token lạ `ZETA`/`OMEGA`, khoá `khoa-bia-0001`. Bài `test_dau_ra_*`
   quét MỌI chuỗi đầu ra tìm đúng các mẩu ấy ⇒ chúng ⛔ được lọt ra (C-04). ⛔ giá trị thật ở bất kỳ đâu.
⭐ KQ_A2 do làn 4A2 đang dựng ⇒ bài GIẢ LẬP đúng hợp đồng (`hop_dong_4a`): hình dòng/`pm`/`nhan_hop_le` là GIẢ ĐỊNH 4A3 (BG-456).
⭐ Nhà cung cấp mô hình = gián điệp ghi ĐÚNG byte nó nhận (khuôn `tests/agent/test_che.py`).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import sys
import unicodedata
from decimal import Decimal
from pathlib import Path

import pytest

from fls.agent import a3_luat as A
from fls.agent import hop_dong_4a as H
from fls.agent.chuoi import LoiChuoi

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC))

KHOA = hashlib.sha256(b"FLS-KT-v1|" + b"khoa-bia-0001").digest()
CHUA = "Need to manual input"
BI_MAT = ("ZZ99", "FTBIA", "ZETA", "OMEGA", "khoa-bia-0001", "Bank Bia")


def bam_dl(x, khoa=KHOA) -> str:
    """Phép băm WO-443 §2 viết LẠI trong bài (⛔ import từ `a3_luat`) — hai bản độc lập phải ra cùng giá trị."""
    return "h:" + hmac.new(khoa, unicodedata.normalize("NFC", str(x)).strip().upper().encode("utf-8"), hashlib.sha256).hexdigest()[:10]


# ═════════════════════════════ dựng dữ liệu bịa ═════════════════════════════
def dong(kg="K1", ngay="2025-11-05", dg="THANH TOAN GOOGLE ADS", cur="VND", no="0", co="5000000", src="R | ZZ99_Bank Bia",
         so_ct="FTBIA00001", cls=None, **them):
    d = {"khoa_ghep": kg, "A": ngay, "B": so_ct, "C": dg, "D": cur, "E": no, "F": co, "G": src, "Mã TK": "ZZ99", "Sổ": "112",
         **{c: CHUA for c in H.COT_KHOI_L1.values()}}                       # hàng L1 khoá theo CHỮ CÁI canon (quyết orchestrator 02/12)
    for k, v in (cls or {}).items():
        d[H.COT_KHOI_L1[k]] = v
    d.update(them)
    return d


def dong_co_nhan(kg, **nhan):
    """Dòng ĐÃ có Final ở CẢ 7 khối (người/PM đã gõ) — nguồn của danh sách nhãn hợp lệ; ⛔ ô mồ côi nào ⇒ ⛔ nhiễu số đếm."""
    cls = {k: f"LBL-{k}" for k in H.KHOI_4A}
    cls.update(nhan)
    return dong(kg=kg, cls=cls)


def kq(*l1, pm=None, **them):
    d = {"l1": list(l1), "l1_nguon": [], "hang_cho": [], "h1000": [], "plt": [], "dem": {}}
    if pm is not None:
        d["pm"] = pm
    d.update(them)
    return d


def luat(ma, khoi, dk, nhan, tt="DA_DUYET", ket="DU_DIEU_KIEN", nguon="KT1", hoc=(12, 12), giu=(3, 3), pb=1, bam_kiem="tu_dong", **phu):
    r = {"ma": ma, "phien_ban": pb, "khoi": khoi, "dieu_kien": [{"dac_trung": a, "gia_tri": b} for a, b in dk], "nhan": nhan,
         "ho_tro_hoc": hoc[0], "khop_hoc": hoc[1], "ho_tro_giu": giu[0], "khop_giu": giu[1], "ho_tro_them": 0, "khop_them": 0,
         "ket": ket, "trang_thai": tt, "nguon": nguon, "nguoi_duyet": "ke.toan" if tt == "DA_DUYET" else None, "luc": None}
    if phu:
        r["phu"] = phu
    if bam_kiem == "tu_dong":          # rule có điều kiện `h:` mang `bam_kiem` của KHOA bịa (4A3-R1-01); rule ⛔ băm ⛔ cần
        bam_kiem = A.bam_kiem(KHOA) if any(b.strip().lower().startswith("h:") for _, b in dk) else None
    if bam_kiem is not None:
        r["bam_kiem"] = bam_kiem
    return r


def pm_dong(line, ref="", tien="5000000", cur="VND", ngay="2025-11-04", hd="HD-PM | Bia", cdt1="C1 | Bia", da_ghep=None, them=True):
    """Một dòng của `kq_a2["pm"]` theo `hop_dong_4a.COT_PM_CHI_MUC`; `them=True` kèm 3 cột TÙY CHỌN cho R3.4 (Timestamp · HD · CDT1)."""
    d = {"ID PMLine": line, "Reference number": ref, "Tổng số tiền thanh toán (Transaction Amount)": tien, "Đơn vị tiền tệ (Currency)": cur,
         "Status_Final": "Approve", "da_ghep": bool(ref) if da_ghep is None else da_ghep}
    if them:
        d.update({"Timestamp": ngay + " 10:00:00", "Budget Code (HDCode)": hd, "Chủ dự toán (CDT1)": cdt1})
    return d


class Gian:
    """Nhà cung cấp gián điệp: ghi ĐÚNG byte nhận, trả lời theo `tra(payload)`."""
    ten = "gian"

    def __init__(self, tra=None):
        self.tra = tra or (lambda p: {})
        self.yc: list[dict] = []

    def goi(self, yeu_cau: dict) -> dict:
        self.yc.append(json.loads(json.dumps(yeu_cau)))
        van = yeu_cau["messages"][0]["content"]
        p = json.loads(van.split(A.MOC_DU_LIEU, 1)[1])
        return {"stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(self.tra(p), ensure_ascii=False)}]}

    def tho(self) -> str:
        return json.dumps(self.yc, ensure_ascii=False)


def doc(kqa, rows, khoi):
    return next((r for r in kqa["de_xuat"] if r["khoa_ghep"] == rows and r["khoi"] == khoi), None)


def chay(kqa2, ds_luat, ncc=None, **kw):
    return A.de_xuat(kqa2, ds_luat, KHOA, ncc, **kw)


# ═════════════════════════════ A3-03 · băm ═════════════════════════════
def test_bam_cheo_FLS_KIEM_BAM_khop_ban_doc_lap_trong_bai():
    mong = bam_dl("FLS-KIEM-BAM")
    assert A.MAU_KIEM_BAM == "FLS-KIEM-BAM" and A.bam("FLS-KIEM-BAM", KHOA) == mong == A.bam_kiem(KHOA)
    assert mong.startswith("h:") and len(mong) == 12


def test_bam_cheo_ba_cong_cu_khai_thac_ra_CUNG_gia_tri():
    """KT1 · KT2 · KT3 chép phép băm ba lần (⛔ import lẫn nhau) — `a3_luat` phải trùng CẢ BA trên cùng khoá."""
    from tools.khai_thac_rule import kt1_bank_pm_mo_coi as k1, kt2_plt as k2, kt3_h1000 as k3
    pid = "khoa-bia-0001"
    for x in ("FLS-KIEM-BAM", "unity ads", " Đào Thị  Bia ", "ZZ99", "ab́c"):
        a = A.bam(x, KHOA)
        assert a == k1.bam(x, k1.tao_khoa(pid)) == k2.tao_bam(pid)(x) == k3.bam(x, KHOA)


def test_chuan_NFC_strip_HOA_cung_ma_bam():
    assert A.bam("  abc ", KHOA) == A.bam("ABC", KHOA)
    assert A.bam("é", KHOA) == A.bam("é", KHOA)                  # NFD ≡ NFC
    assert A.bam("a b", KHOA) != A.bam("ab", KHOA)


def test_bam_khac_khoa_ra_khac_gia_tri_va_khoa_rong_la_loi():
    khac = hashlib.sha256(b"FLS-KT-v1|khoa-khac").digest()
    assert A.bam("ZZ99", KHOA) != A.bam("ZZ99", khac)
    with pytest.raises(A.LoiKhoaBam):
        A.bam("x", b"")
    with pytest.raises(A.LoiKhoaBam):
        A.de_xuat(kq(dong()), [], b"", None)


def test_khoa_tu_moi_truong():
    assert A.khoa_tu_moi_truong({A.BIEN_KHOA_BAM: KHOA.hex()}) == KHOA
    assert A.BIEN_KHOA_BAM == H.BIEN_KHOA_BAM == "FLS_KHOA_BAM_HEX"
    for loi in ({}, {A.BIEN_KHOA_BAM: ""}, {A.BIEN_KHOA_BAM: "zz"}, {A.BIEN_KHOA_BAM: "abc"}, {A.BIEN_KHOA_BAM: "ab" * 8}):
        with pytest.raises(A.LoiKhoaBam) as e:
            A.khoa_tu_moi_truong(loi)
        assert "ab" * 8 not in str(e.value) and "zz" not in str(e.value)   # thông điệp ⛔ chép lại giá trị khoá


def test_dac_trung_tk_va_source_loai_luon_bam_khong_bao_gio_chu_ro():
    it = A.dac_trung(dong(), KHOA)
    d = {}
    for f, v in it:
        d.setdefault(f, set()).add(v)
    assert d["tk"] == {bam_dl("ZZ99")}
    assert d["source_loai"] == {bam_dl("BANK BIA")}
    assert not any("ZZ99" in v or "BIA" in v for f, v in it if f in ("tk", "source_loai"))


def test_dac_trung_chieu_tien_te_dang_so_ngay():
    d = dict(A.dac_trung(dong(no="0", co="5000000", ngay="2025-11-05"), KHOA))
    assert A.dac_trung(dong(no="0", co="5000000"), KHOA) >= {("chieu", "CO"), ("tien_te", "VND"), ("dang_so", "TRON_TRIEU"), ("ngay", "DAU")}
    cases = [("5000", "TRON_NGHIN"), ("5123", "NGUYEN"), ("12.50", "LE"), ("2000000", "TRON_TRIEU")]
    for tien, mong in cases:
        assert ("dang_so", mong) in A.dac_trung(dong(co=tien), KHOA), tien
    assert ("chieu", "NO") in A.dac_trung(dong(no="100", co="0"), KHOA)
    for ngay, mong in (("2025-11-10", "DAU"), ("2025-11-11", "GIUA"), ("2025-11-20", "GIUA"), ("2025-11-21", "CUOI"), ("2025-11-30", "CUOI")):
        assert ("ngay", mong) in A.dac_trung(dong(ngay=ngay), KHOA), ngay
    assert d  # mẫu số: có đặc trưng


def test_dac_trung_token_hat_giong_ro_con_lai_bam():
    it = A.dac_trung(dong(dg="Thanh toan GOOGLE ADS cho ZETA OMEGA 12345"), KHOA)
    tok = {v for f, v in it if f == "token"}
    assert "GOOGLE" in tok                                             # hạt giống ⇒ chữ rõ
    assert bam_dl("ZETA") in tok and bam_dl("ZETA OMEGA") in tok       # lạ ⇒ băm (token lẻ và bigram)
    assert "ZETA" not in tok and "OMEGA" not in tok and "ZETA OMEGA" not in tok
    assert not any(re_so for re_so in tok if any(ch.isdigit() for ch in re_so) and not re_so.startswith("h:"))   # token có số bị bỏ


def test_dac_trung_bigram_hat_ro_khi_ca_hai_nua_la_hat():
    tok = {v for f, v in A.dac_trung(dong(dg="TAM UNG QUY"), KHOA) if f == "token"}
    assert "TAM UNG" in tok and "QUY" in tok                            # `TAM UNG` là CỤM hạt giống (WO-443 §3)
    assert "TAM" not in tok and bam_dl("TAM") in tok                    # `TAM` đứng một mình ⛔ là hạt ⇒ băm
    assert "UNG QUY" not in tok and bam_dl("UNG QUY") in tok            # nửa `UNG` ⛔ là hạt đơn ⇒ cặp băm


def test_dac_trung_khong_nhan_tien_va_khong_chua_so_ct():
    s = json.dumps(sorted(A.dac_trung(dong(), KHOA)), ensure_ascii=False)
    for m in ("5000000", "FTBIA", "ZZ99"):
        assert m not in s


def test_dac_trung_nhom_plt_va_vendor_khi_dong_co():
    it = A.dac_trung(dong(nhom_plt="OMC", vendor="VD55"), KHOA)
    assert ("nhom_plt", "OMC") in it and ("vendor", "VD55") in it
    assert {f for f, _ in A.dac_trung(dong(), KHOA)}.isdisjoint({"nhom_plt", "vendor"})
    assert set(A.DAC_TRUNG_HOP_LE) == set(H.DAC_TRUNG)                  # tên đặc trưng ĐÚNG hợp đồng


# ═════════════════════════════ khớp rule · chuẩn hoá tên/giá trị lúc KHỚP ═════════════════════════════
def _khop(r, **kw):
    return A.khop(r, A.dac_trung_khop(dong(**kw), KHOA))


def test_khop_hoi_cac_dieu_kien_AND():
    r = luat("T1", "hd", [("chieu", "CO"), ("tien_te", "VND")], "X")
    assert _khop(r) and not _khop(r, co="0", no="10")
    assert not _khop(luat("T2", "hd", [("chieu", "CO"), ("tien_te", "USD")], "X"))


@pytest.mark.parametrize("dac_trung,gia_tri", [
    ("dang", "tron_trieu"), ("dang_so", "tron_trieu"), ("dang_so", "TRON_TRIEU"),     # KT3 `dang` · KT2 chữ thường · KT1 HOA
    ("ngay", "dau"), ("ngay_trong_thang", "DAU"), ("ngay", "DAU"),
    ("chieu", "co"), ("tien_te", "vnd"),
])
def test_khop_bi_danh_ten_va_chu_hoa_thuong_cua_ba_cong_cu_KT(dac_trung, gia_tri):
    assert _khop(luat("T", "hd", [(dac_trung, gia_tri)], "X"))


@pytest.mark.parametrize("ten", ["token", "tok", "tu"])
def test_khop_token_ba_ten_va_ca_dang_ro_lan_dang_bam(ten):
    assert _khop(luat("T", "hd", [(ten, "GOOGLE")], "X"))
    assert _khop(luat("T", "hd", [(ten, bam_dl("GOOGLE"))], "X"))         # hạt giống nhưng rule lưu dạng băm ⇒ vẫn khớp
    assert _khop(luat("T", "hd", [(ten, bam_dl("ZETA"))], "X"), dg="GIAO DICH ZETA")
    assert not _khop(luat("T", "hd", [(ten, bam_dl("ZETA"))], "X"))


def test_khop_token_la_chu_ro_trong_rule_van_khop_trong_bo_nho():
    """Hạt giống của KT1 gồm token tên vendor (`ix_ven.json`) ⇒ rule lưu chữ RÕ một từ mà `a3_luat` ⛔ coi là hạt giống ⇒ vẫn phải khớp."""
    assert _khop(luat("T", "hd", [("token", "TERASOFTS")], "X"), dg="CHUYEN KHOAN TERASOFTS")


def test_khop_tk_va_source_loai_theo_ma_bam():
    assert _khop(luat("T", "hd", [("tk", bam_dl("ZZ99"))], "X"))
    assert not _khop(luat("T", "hd", [("tk", bam_dl("ZZ98"))], "X"))
    assert _khop(luat("T", "hd", [("source_loai", bam_dl("BANK BIA"))], "X"))
    assert _khop(luat("T", "hd", [("tk", bam_dl("ZZ99").upper().replace("H:", "h:"))], "X"))   # hex hoa ⇒ vẫn khớp


def test_khop_dac_trung_la_khong_bao_gio_khop():
    assert not _khop(luat("T", "hd", [("dac_trung_la", "x")], "X"))
    assert not _khop(luat("T", "hd", [("chieu", "CO"), ("dac_trung_la", "x")], "X"))


def test_khop_bigram_KT3_dut_chuoi_o_token_bi_bo_KT1_thi_khong():
    """KT1/KT2 ghép cặp liền trên danh sách token ĐÃ lọc (số ⛔ cắt); KT3 cắt chuỗi ở token có số. Rule KT3 bigram `AAA BBB` KHÔNG khớp `AAA 12 BBB`."""
    d = dong(dg="UNITY 12 ADS")
    dt = A.dac_trung_khop(d, KHOA)
    assert A.khop(luat("T", "hd", [("token", "UNITY ADS")], "X", nguon="KT1"), dt)
    assert A.khop(luat("T", "hd", [("tok", "UNITY ADS")], "X", nguon="KT2"), dt)
    assert not A.khop(luat("T", "hd", [("tu", "UNITY ADS")], "X", nguon="KT3"), dt)
    assert A.khop(luat("T", "hd", [("tu", "UNITY ADS")], "X", nguon="KT3"), A.dac_trung_khop(dong(dg="UNITY ADS"), KHOA))


# ═════════════════════════════ A4-05 / R3.5 · ⛔ đề xuất giá trị mặc định cũ ═════════════════════════════
@pytest.mark.parametrize("khoi,nhan", [("hd", "OGA | GAC - Other"), ("pay_type", "Thanh toán (Regular)"), ("cdt1", "SHQ2 | Tên Bịa Khác"),
                                       ("id_payee", "VD0"), ("invoice", "Nợ hoá đơn")])
def test_mac_dinh_cu_khong_bao_gio_duoc_ghi_hay_goi_y_A4_05(khoi, nhan):
    """A4-05: Final = mặc định cũ ⇒ ĐỎ (TO-BE phải 0). Rule `DA_DUYET` mang đúng nhãn mặc định ⇒ ⛔ ghi; mô hình trả nhãn mặc định ⇒ ⛔ vào danh sách hợp lệ."""
    r = luat("T-md", khoi, [("chieu", "CO")], nhan)
    gian = Gian(lambda p: {o["id"]: {khoi: {"nhan": nhan, "do_tin": "CAO", "ly_do": "x"}} for o in p["o"]})
    kqa = chay(kq(dong(), dong_co_nhan("Kx", **{khoi: nhan})), [r], ncc=gian)
    x = doc(kqa, "K1", khoi)
    assert x["nguon"] == "TRONG" and x["gia_tri"] == "" and x["ghi_final"] == "0"
    assert kqa["dem"]["bo_mac_dinh"] >= 1
    assert all(nhan not in json.loads(y["messages"][0]["content"].split(A.MOC_DU_LIEU, 1)[1])["nhan_hop_le"].get(khoi, []) for y in gian.yc)


def test_mac_dinh_cu_R34_khong_goi_y_hd_mac_dinh_cua_PM():
    pm = [pm_dong("PM00001-1", hd="OGA | GAC - Other", cdt1="SHQ2 | Bia")]
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="OGA | GAC - Other", cdt1="SHQ2 | Bia"), pm=pm), [], ncc=Gian())
    assert doc(kqa, "K1", "hd")["nguon"] == "TRONG" and doc(kqa, "K1", "cdt1")["nguon"] == "TRONG"


def test_mac_dinh_cu_nhan_gan_giong_nhung_khac_van_duoc_dung():
    r = luat("T-ok", "cdt1", [("chieu", "CO")], "SHQ1 | Headquarters1")
    kqa = chay(kq(dong(), dong_co_nhan("Kx", cdt1="SHQ1 | Headquarters1")), [r])
    assert doc(kqa, "K1", "cdt1")["gia_tri"] == "SHQ1 | Headquarters1" and doc(kqa, "K1", "cdt1")["ghi_final"] == "1"   # SHQ1 ≠ SHQ2


# ═════════════════════════════ A3-08 · K±n ═════════════════════════════
@pytest.mark.parametrize("nhan,ngay,mong", [
    ("K+0", "2025-11-05", "202511"), ("K-1", "2025-11-05", "202510"), ("K-2", "2026-01-31", "202511"),
    ("K+1", "2025-12-15", "202601"), ("K-1", "2026-01-01", "202512"), ("K+12", "2025-03-01", "202603"),
])
def test_nhan_ky_dv_K_cong_tru_n_ra_YYYYMM_qua_ranh_nam(nhan, ngay, mong):
    assert A.nhan_ky_dv(nhan, ngay) == mong


@pytest.mark.parametrize("nhan,ngay", [("k+0", "2025-11-05"), ("K0", "2025-11-05"), ("K+", "2025-11-05"), ("202511", "2025-11-05"),
                                       ("T+0:D1", "2025-11-05"), ("K+0", ""), ("K+0", None), ("K+0", "khong-ngay"), ("K+99", "2025-11-05"), ("", "2025-11-05")])
def test_nhan_ky_dv_dau_vao_la_None(nhan, ngay):
    assert A.nhan_ky_dv(nhan, ngay) is None


def test_rule_svc_ghi_final_dang_YYYYMM_khong_phai_nhan_K():
    r = luat("T-svc", "svc_start", [("chieu", "CO")], "K-1")
    kqa = chay(kq(dong(kg="K1", ngay="2026-01-10"), dong_co_nhan("Kx", hd="A")), [r])
    x = doc(kqa, "K1", "svc_start")
    assert x["gia_tri"] == "202512" and x["ghi_final"] == "1" and x["nguon"] == "RULE:T-svc@1"


# ═════════════════════════════ A3-04 ② rule DA_DUYET ═════════════════════════════
LUAT_HD = [("token", "GOOGLE")]


def test_buoc2_rule_DA_DUYET_khop_ghi_Final_voi_nguon_ma_phien_ban_do_tin_CAO():
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", pb=3)])
    x = doc(kqa, "K1", "hd")
    assert x["gia_tri"] == "HD-A | Bia" and x["nguon"] == "RULE:T-hd@3" and x["ma_luat"] == "T-hd"
    assert x["ghi_final"] == "1" and x["do_tin"] == "CAO" and x["ly_do"].startswith("DA_DUYET") and "12/12" in x["ly_do"] and "3/3" in x["ly_do"]
    assert tuple(x) == H.COT_DE_XUAT                                     # đúng cột hợp đồng, đúng thứ tự


def test_buoc2_rule_DE_XUAT_TU_CHOI_khong_bao_gio_ghi_Final():
    for tt in ("DE_XUAT", "TU_CHOI"):
        kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt=tt)])
        x = doc(kqa, "K1", "hd")
        assert x["ghi_final"] == "0", tt
        assert kqa["dem"]["ghi_final"] == 0


def test_rule_TU_CHOI_khop_khong_gop_y_cung_khong_ghi_de_ngay_ca_gop_y():
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="TU_CHOI")], ncc=Gian())
    x = doc(kqa, "K1", "hd")
    assert x["nguon"] == "TRONG" and x["gia_tri"] == "" and kqa["dem"]["rule_ap_dung"] == 0


def test_buoc2_hai_rule_khac_nhan_la_hang_cho_RULE_MAU_THUAN_Final_trong():
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia", pay_type="P")),
               [luat("T-1", "hd", LUAT_HD, "HD-A | Bia"), luat("T-2", "hd", [("chieu", "CO")], "HD-B | Bia")])
    assert doc(kqa, "K1", "hd")["gia_tri"] == "" and doc(kqa, "K1", "hd")["ghi_final"] == "0"
    hc = [h for h in kqa["hang_cho"] if h["khoa_ghep"] == "K1" and h["khoi"] == "hd"]
    assert len(hc) == 1 and hc[0]["ly_do"] == "RULE_MAU_THUAN" and hc[0]["lam_boi"] == "A3"
    assert "T-1" in hc[0]["chi_tiet"] and "T-2" in hc[0]["chi_tiet"]
    assert tuple(hc[0]) == H.COT_HANG_CHO


def test_buoc2_hai_rule_cung_nhan_khong_mau_thuan_chon_ma_nho_nhat():
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")),
               [luat("T-2", "hd", [("chieu", "CO")], "HD-A | Bia"), luat("T-1", "hd", LUAT_HD, "HD-A | Bia")])
    x = doc(kqa, "K1", "hd")
    assert x["gia_tri"] == "HD-A | Bia" and x["ma_luat"] == "T-1" and "2 rule" in x["ly_do"] and [h for h in kqa["hang_cho"] if h["khoi"] == "hd"] == []


def test_buoc2_chi_ghi_o_con_Need_to_manual_input_khong_ghi_de_nhan_da_co():
    kqa = chay(kq(dong(cls={"hd": "HD-DA-CO | Bia"}), dong_co_nhan("Kx", hd="HD-A | Bia")), [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia")])
    assert doc(kqa, "K1", "hd") is None                                  # ⛔ đề xuất cho ô đã có nhãn (INV-I16: ô người gõ ⛔ chạm)
    assert kqa["dem"]["o_can"] == 6                                      # 7 khối − 1 ô đã có = 6 ô cần xử lý (mẫu số ≠ 0, Đ3)


def test_buoc2_rule_khoi_khac_khong_ap_vao_khoi_nay():
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [luat("T-p", "pay_type", LUAT_HD, "Thanh toán (Regular)")])
    assert doc(kqa, "K1", "hd")["ghi_final"] == "0"


def test_buoc2_nhan_bam_giai_duoc_nho_danh_sach_nhan_hop_le_cua_chinh_lo():
    r = luat("T-inv", "invoice", [("chieu", "CO")], bam_dl("Nhãn Hoá Đơn Bịa"))
    kqa = chay(kq(dong(), dong_co_nhan("Kx", invoice="Nhãn Hoá Đơn Bịa")), [r])
    x = doc(kqa, "K1", "invoice")
    assert x["gia_tri"] == "Nhãn Hoá Đơn Bịa" and x["ghi_final"] == "1"


def test_buoc2_nhan_bam_khong_giai_duoc_thi_khong_ghi_va_dem():
    r = luat("T-inv", "invoice", [("chieu", "CO")], bam_dl("Nhãn Không Có Trong Lô"))
    kqa = chay(kq(dong(), dong_co_nhan("Kx", invoice="Nhãn Khác")), [r])
    x = doc(kqa, "K1", "invoice")
    assert x["ghi_final"] == "0" and x["gia_tri"] != bam_dl("Nhãn Không Có Trong Lô")
    assert kqa["dem"]["rule_nhan_khong_giai_duoc"] >= 1


def test_buoc2_nhan_hop_le_lay_them_tu_kq_a2_nhan_hop_le():
    r = luat("T-inv", "invoice", [("chieu", "CO")], bam_dl("Nhãn Ngoài Lô"))
    kqa = chay(kq(dong(), nhan_hop_le={"invoice": ["Nhãn Ngoài Lô"]}), [r])
    assert doc(kqa, "K1", "invoice")["gia_tri"] == "Nhãn Ngoài Lô" and doc(kqa, "K1", "invoice")["ghi_final"] == "1"


# ═════════════════════════════ A3-04 ③ ④ gợi ý + ⑤ mô hình + ⑥ chờ người ═════════════════════════════
def test_buoc3_rule_DE_XUAT_la_goi_y_co_so_do_ghi_final_0_khi_mo_hinh_vang():
    r = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DE_XUAT", hoc=(12, 12), giu=(3, 3))
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [r], ncc=Gian(lambda p: {}))
    x = doc(kqa, "K1", "hd")
    assert x["gia_tri"] == "HD-A | Bia" and x["nguon"] == "RULE:T-hd@1" and x["ghi_final"] == "0"
    assert "DE_XUAT" in x["ly_do"] and "12/12" in x["ly_do"] and "3/3" in x["ly_do"] and x["do_tin"] == "TB"
    r2 = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DE_XUAT", ket="CHUA_KIEM_DUOC", giu=(0, 0))
    k2 = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [r2], ncc=Gian(lambda p: {}))
    assert doc(k2, "K1", "hd")["do_tin"] == "THAP" and "0/0" in doc(k2, "K1", "hd")["ly_do"]    # CHƯA KIỂM ĐƯỢC ⇒ độ tin THẤP


def test_buoc3_rule_TRUOT_khong_duoc_goi_y():
    r = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DE_XUAT", ket="TRUOT", giu=(3, 1))
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [r], ncc=Gian())
    assert doc(kqa, "K1", "hd")["nguon"] == "TRONG"


def test_R1_02_rule_DA_DUYET_nhung_ket_TRUOT_khong_ghi_Final_va_duoc_dem():
    """4A3-R1-02: `trang_thai = DA_DUYET` đi qua `cau_hinh_repo.nap` chung ⇒ ⛔ tin một mình; số đo TRƯỢT ⇒ ⛔ GHI Final."""
    bad = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DA_DUYET", ket="TRUOT", hoc=(0, 0), giu=(0, 0))
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [bad], ncc=Gian())
    assert doc(kqa, "K1", "hd")["ghi_final"] == "0" and doc(kqa, "K1", "hd")["nguon"] == "TRONG"
    assert kqa["dem"]["ghi_final"] == 0 and kqa["dem"]["rule_ap_dung"] == 0 and kqa["dem"]["rule_da_duyet_truot_bo"] == 1


def test_R1_02_rule_DA_DUYET_binh_thuong_van_ghi_Final_va_dem_bo_bang_0():
    ok = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DA_DUYET", ket="DU_DIEU_KIEN")
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [ok], ncc=Gian())
    assert doc(kqa, "K1", "hd")["ghi_final"] == "1" and kqa["dem"]["rule_da_duyet_truot_bo"] == 0


def test_R1_02_DA_DUYET_TRUOT_khong_ap_cho_dong_nao_nen_dem_la_so_RULE_khong_phai_so_lan_khop():
    bad = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DA_DUYET", ket="TRUOT")
    kqa = chay(kq(dong(kg="K1"), dong(kg="K2"), dong_co_nhan("Kx", hd="HD-A | Bia")), [bad], ncc=Gian())
    assert kqa["dem"]["rule_da_duyet_truot_bo"] == 1


def test_buoc3_goi_y_xep_theo_ket_roi_ty_le_giu_roi_ho_tro_hoc():
    a = luat("T-a", "hd", LUAT_HD, "HD-A | Bia", tt="DE_XUAT", ket="CHUA_KIEM_DUOC", hoc=(50, 50), giu=(0, 0))
    b = luat("T-b", "hd", [("chieu", "CO")], "HD-B | Bia", tt="DE_XUAT", ket="DU_DIEU_KIEN", hoc=(8, 8), giu=(2, 2))
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia"), dong_co_nhan("Ky", hd="HD-B | Bia")), [a, b], ncc=Gian())
    assert doc(kqa, "K1", "hd")["ma_luat"] == "T-b"                      # DU_DIEU_KIEN trước CHUA_KIEM_DUOC dù hỗ trợ HỌC nhỏ hơn


def test_buoc4_R34_tien_ra_cung_tien_te_dung_1_ung_vien_trong_7_ngay_goi_y_hd_cdt1():
    pm = [pm_dong("PM00001-1", ngay="2025-11-02", hd="HD-PM | Bia", cdt1="C9 | Bia")]
    kqa = chay(kq(dong(ngay="2025-11-05", co="5000000"), dong_co_nhan("Kx", hd="HD-PM | Bia", cdt1="C9 | Bia"), pm=pm), [], ncc=Gian())
    h, c = doc(kqa, "K1", "hd"), doc(kqa, "K1", "cdt1")
    assert h["gia_tri"] == "HD-PM | Bia" and h["nguon"] == "RULE:R3.4@1" and h["ghi_final"] == "0"
    assert c["gia_tri"] == "C9 | Bia" and c["ghi_final"] == "0"
    assert doc(kqa, "K1", "pay_type")["nguon"] == "TRONG"                # PM ⛔ mang Loại GD ⇒ R3.4 ⛔ gợi ý khối này


@pytest.mark.parametrize("pm,vi_sao", [
    ([], "0 ứng viên"),
    ([pm_dong("PM00001-1", ngay="2025-11-20")], "ngày lệch 15 > 7"),
    ([pm_dong("PM00001-1", cur="USD")], "khác tiền tệ"),
    ([pm_dong("PM00001-1", tien="5100000")], "tiền lệch 100.000 > dung sai ghép tay"),
    ([pm_dong("PM00001-1"), pm_dong("PM00002-1")], "2 ứng viên"),
])
def test_buoc4_R34_khong_goi_y_khi(pm, vi_sao):
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-PM | Bia"), pm=pm), [], ncc=Gian())
    assert doc(kqa, "K1", "hd")["nguon"] == "TRONG", vi_sao


def test_buoc4_R34_chi_muc_pm_khong_mang_Timestamp_thi_bo_qua_va_dem_co():
    pm = [pm_dong("PM00001-1", them=False)]
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-PM | Bia"), pm=pm), [], ncc=Gian())
    assert doc(kqa, "K1", "hd")["nguon"] == "TRONG" and kqa["dem"]["b4_khong_co_cot_pm"] == 1
    ok = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-PM | Bia"), pm=[pm_dong("PM00001-1")]), [], ncc=Gian())
    assert ok["dem"]["b4_khong_co_cot_pm"] == 0 and doc(ok, "K1", "hd")["nguon"] == "RULE:R3.4@1"


def test_buoc4_R34_chi_cho_tien_RA_tien_VAO_khong_goi_y():
    kqa = chay(kq(dong(no="5000000", co="0"), dong_co_nhan("Kx", hd="HD-PM | Bia"), pm=[pm_dong("PM00001-1")]), [], ncc=Gian())
    assert doc(kqa, "K1", "hd")["nguon"] == "TRONG"


def test_buoc4_R34_dung_sai_ghep_tay_QD_ITL_63_min_1000_va_0_5_phan_tram():
    # 500.000 VND: dung sai = min(1000, 0,5% × 500.000 = 2.500) = 1000 ⇒ lệch 1.000 vẫn khớp, 1.001 thì ⛔
    ok = chay(kq(dong(co="500000"), dong_co_nhan("Kx", hd="HD-PM | Bia"), pm=[pm_dong("PM00001-1", tien="501000")]), [], ncc=Gian())
    ko = chay(kq(dong(co="500000"), dong_co_nhan("Kx", hd="HD-PM | Bia"), pm=[pm_dong("PM00001-1", tien="501001")]), [], ncc=Gian())
    assert doc(ok, "K1", "hd")["nguon"] == "RULE:R3.4@1" and doc(ko, "K1", "hd")["nguon"] == "TRONG"
    # 100.000 VND: min(1000, 500) = 500 ⇒ lệch 600 ⛔ (cửa TAY chặt hơn cửa tự động)
    ko2 = chay(kq(dong(co="100000"), dong_co_nhan("Kx", hd="HD-PM | Bia"), pm=[pm_dong("PM00001-1", tien="100600")]), [], ncc=Gian())
    assert doc(ko2, "K1", "hd")["nguon"] == "TRONG"


def test_buoc5_mo_hinh_doc_dien_giai_nguyen_van_nhung_khong_nhan_tien_tk_so_ct_khoa_ghep():
    gian = Gian(lambda p: {})
    chay(kq(dong(dg="THANH TOAN GOOGLE ADS cho ZETA OMEGA", co="5123456.78", so_ct="FTBIA00001"),
            dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=gian)
    assert len(gian.yc) == 1
    tho = gian.tho()
    assert "THANH TOAN GOOGLE ADS cho ZETA OMEGA" in tho                 # C-A3-04: Diễn giải NGUYÊN VĂN
    for cam in ("5123456", "5123456.78", "FTBIA", "ZZ99", "Bank Bia", "K1"):
        assert cam not in tho, cam
    assert "HD-A | Bia" in tho                                           # danh sách nhãn hợp lệ đi cùng


def test_buoc5_yeu_cau_di_qua_bo_che_va_mang_ma_mo_hinh():
    gian = Gian()
    chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=gian)
    yc = gian.yc[0]
    assert yc["model"] == "claude-opus-5-5" and yc["system"] and yc["messages"][0]["role"] == "user"
    gian2 = Gian()
    chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=gian2, mo_hinh=A.SONNET_5_5)
    assert gian2.yc[0]["model"] == "claude-sonnet-5-5"


def test_buoc5_mo_hinh_tra_nhan_hop_le_thanh_de_xuat_MODEL_ghi_final_0():
    def tra(p):
        return {o["id"]: {"hd": {"nhan": "HD-A | Bia", "do_tin": "CAO", "ly_do": "Diễn giải nêu nền tảng quảng cáo"}} for o in p["o"]}
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=Gian(tra))
    x = doc(kqa, "K1", "hd")
    assert x["gia_tri"] == "HD-A | Bia" and x["nguon"] == "MODEL" and x["ghi_final"] == "0" and x["do_tin"] == "CAO"
    assert "nền tảng quảng cáo" in x["ly_do"]


def test_buoc5_mo_hinh_tra_nhan_ngoai_danh_sach_bi_bo_va_dem_cho_nguoi():
    def tra(p):
        return {o["id"]: {"hd": {"nhan": "HD-BIA-TU-NGHI-RA", "do_tin": "CAO", "ly_do": "x"}} for o in p["o"]}
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=Gian(tra))
    x = doc(kqa, "K1", "hd")
    assert x["nguon"] == "TRONG" and x["gia_tri"] == "" and kqa["dem"]["mo_hinh_bo_nhan_la"] >= 1


def test_buoc5_mo_hinh_tra_null_hoac_do_tin_la_thi_cho_nguoi():
    for ra in ({"hd": {"nhan": None, "do_tin": "CAO", "ly_do": ""}}, {"hd": {"nhan": "HD-A | Bia", "do_tin": "RAT_CAO", "ly_do": ""}}, {"hd": "HD-A | Bia"}, {}):
        kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=Gian(lambda p, ra=ra: {o["id"]: ra for o in p["o"]}))
        assert doc(kqa, "K1", "hd")["nguon"] == "TRONG", ra


def test_buoc5_mo_hinh_khong_duoc_tra_cho_o_ngoai_yeu_cau():
    """Mô hình bịa thêm khối `pay_type` cho dòng mà `pay_type` đã có nhãn, hoặc id dòng lạ ⇒ BỎ + ĐẾM, ⛔ vào kết quả."""
    def tra(p):
        r = {o["id"]: {"hd": {"nhan": "HD-A | Bia", "do_tin": "TB", "ly_do": "ok"}, "khoi_la": {"nhan": "x"}} for o in p["o"]}
        r["r999"] = {"hd": {"nhan": "HD-A | Bia", "do_tin": "TB", "ly_do": ""}}
        return r
    kqa = chay(kq(dong(cls={"pay_type": "P-DA-CO"}), dong_co_nhan("Kx", hd="HD-A | Bia", pay_type="P-DA-CO")), [], ncc=Gian(tra))
    assert doc(kqa, "K1", "pay_type") is None and doc(kqa, "r999", "hd") is None
    assert kqa["dem"]["mo_hinh_bo_ngoai_yeu_cau"] >= 1


def test_buoc5_ly_do_cua_mo_hinh_co_day_so_dai_bi_thay_khong_lot_ra_dau_ra():
    def tra(p):
        return {o["id"]: {"hd": {"nhan": "HD-A | Bia", "do_tin": "TB", "ly_do": "chuyen cho 0123456789012 ZETA"}} for o in p["o"]}
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=Gian(tra))
    x = doc(kqa, "K1", "hd")
    assert "0123456789012" not in x["ly_do"] and x["nguon"] == "MODEL"


def test_buoc5_mo_hinh_loi_thi_o_xuong_cho_nguoi_co_ten_ly_do_khong_nuot_im_lang():
    class Hong:
        ten = "hong"

        def goi(self, yc):
            raise LoiChuoi("hết lượt")
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=Hong())
    x = doc(kqa, "K1", "hd")
    assert x["nguon"] == "TRONG" and "MO_HINH_LOI" in x["ly_do"] and kqa["dem"]["mo_hinh_loi"] == 1


def test_buoc5_tra_loi_khong_phai_json_thi_cho_nguoi_va_dem_loi():
    class Chu:
        ten = "chu"

        def goi(self, yc):
            return {"stop_reason": "end_turn", "content": [{"type": "text", "text": "không phải json"}]}
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=Chu())
    assert doc(kqa, "K1", "hd")["nguon"] == "TRONG" and kqa["dem"]["mo_hinh_loi"] == 1


def test_buoc5_chia_lo_toi_da_LO_ROW_dong_moi_loi_goi():
    n = A.LO_ROW * 2 + 3
    rows = [dong(kg=f"K{i:03d}") for i in range(n)] + [dong_co_nhan("Kx", hd="HD-A | Bia")]
    gian = Gian()
    chay(kq(*rows), [], ncc=gian)
    sizes = [len(json.loads(y["messages"][0]["content"].split(A.MOC_DU_LIEU, 1)[1])["o"]) for y in gian.yc]
    assert len(sizes) == 3 and max(sizes) == A.LO_ROW and sum(sizes) == n


def test_buoc5_o_da_giai_o_buoc_1_2_khong_toi_mo_hinh():
    gian = Gian()
    kqa = chay(kq(dong(cls={k: "X" for k in H.KHOI_4A if k != "hd"}), dong_co_nhan("Kx", hd="HD-A | Bia")),
               [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia")], ncc=gian)
    assert doc(kqa, "K1", "hd")["ghi_final"] == "1" and gian.yc == []     # 0 ô còn lại ⇒ 0 lời gọi (⛔ tốn tiền vô ích)


def test_buoc5_khoi_khong_co_danh_sach_nhan_hop_le_thi_khong_hoi_mo_hinh_chi_hoi_khoi_ngay_dich_vu():
    gian = Gian()
    kqa = chay(kq(dong()), [], ncc=gian)                                  # lô ⛔ có nhãn nào ⇒ 5 khối ⛔ có danh sách hợp lệ
    assert len(gian.yc) == 1                                              # chỉ `svc_start`/`svc_end` có danh sách (K-6…K+6), ⛔ cần lịch sử
    p = json.loads(gian.yc[0]["messages"][0]["content"].split(A.MOC_DU_LIEU, 1)[1])
    assert set(p["o"][0]["can"]) == {"svc_start", "svc_end"} and set(p["nhan_hop_le"]) == {"svc_start", "svc_end"}
    assert all(r["nguon"] == "TRONG" for r in kqa["de_xuat"]) and len(kqa["hang_cho"]) == 7
    assert all(h["ly_do"] == "CHO_NGUOI" for h in kqa["hang_cho"])


def test_ncc_None_la_gia_tat_dinh_chay_hai_lan_ra_cung_ket_qua():
    a = chay(kq(dong(), dong(kg="K2", co="7000000"), dong_co_nhan("Kx", hd="HD-A | Bia")),
             [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DE_XUAT")])
    b = chay(kq(dong(), dong(kg="K2", co="7000000"), dong_co_nhan("Kx", hd="HD-A | Bia")),
             [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DE_XUAT")])
    assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)
    assert a["dem"]["o_can"] == 14                                         # 2 dòng × 7 khối (mẫu số ≠ 0)


def test_buoc6_o_con_lai_co_dong_TRONG_va_hang_cho_CHO_NGUOI_Final_trong():
    kqa = chay(kq(dong(cls={"hd": "X"}), dong_co_nhan("Kx", hd="HD-A | Bia")), [], ncc=Gian())
    x = doc(kqa, "K1", "pay_type")
    assert x["nguon"] == "TRONG" and x["gia_tri"] == "" and x["ghi_final"] == "0" and x["ma_luat"] == ""
    hc = [h for h in kqa["hang_cho"] if h["khoa_ghep"] == "K1"]
    assert {h["khoi"] for h in hc} == {k for k in H.KHOI_4A if k != "hd"} and {h["ly_do"] for h in hc} == {"CHO_NGUOI"}
    assert {h["lam_boi"] for h in hc} == {"A3"}


def test_hang_cho_dung_ma_ly_do_cua_hop_dong():
    kqa = chay(kq(dong(dg="THANH TOAN PM00777", cls={}), pm=[]), [], ncc=Gian())
    for h in kqa["hang_cho"]:
        assert h["ly_do"] in H.LY_DO_HANG_CHO


# ═════════════════════════════ A3-04 ① mã PM trong Diễn giải ═════════════════════════════
def test_ma_pm_trong_dien_giai_hai_dang_va_bo_trung():
    assert A.ma_pm_trong_dien_giai("TT PM00147 va pm 00148-2 va PM00147") == ["PM00147", "PM00148-2"]
    assert A.ma_pm_trong_dien_giai(None) == [] and A.ma_pm_trong_dien_giai("khong co ma") == []


def test_buoc1_ma_ton_tai_chua_Ref_tong_khop_la_de_xuat_ghep_va_o_cua_dong_khong_di_tiep():
    pm = [pm_dong("PM00147-1", tien="5000000")]
    kqa = chay(kq(dong(dg="THANH TOAN PM00147-1"), dong_co_nhan("Kx", hd="HD-A | Bia"), pm=pm), [luat("T-hd", "hd", [("chieu", "CO")], "HD-A | Bia")], ncc=Gian())
    x = doc(kqa, "K1", "ghep_pm")
    assert x["gia_tri"] == "PM00147-1" and x["nguon"] == "RULE:R3.1@1" and x["ghi_final"] == "0" and x["do_tin"] == "TB"
    assert [r for r in kqa["de_xuat"] if r["khoa_ghep"] == "K1" and r["khoi"] != "ghep_pm"] == []   # dừng ở bước đầu có kết quả
    assert kqa["dem"]["theo_nguon"]["HANG_B1"] == 7 and kqa["dem"]["b1_de_xuat_ghep"] == 1


def test_buoc1_chi_muc_pm_khong_phan_biet_hoa_thuong_cua_cot_line():
    kqa = chay(kq(dong(dg="TT PM00147-1"), dong_co_nhan("Kx", hd="H"), pm=[pm_dong("pm00147-1")]), [], ncc=Gian())
    assert doc(kqa, "K1", "ghep_pm")["gia_tri"] == "PM00147-1"


def test_buoc1_ma_la_slip_cong_tat_ca_dong_cua_phieu_khop_tong():
    pm = [pm_dong("PM00147-1", tien="2000000"), pm_dong("PM00147-2", tien="3000000")]
    kqa = chay(kq(dong(dg="TT PM00147"), dong_co_nhan("Kx", hd="H"), pm=pm), [], ncc=Gian())
    assert doc(kqa, "K1", "ghep_pm")["gia_tri"] == "PM00147"


def test_buoc1_ma_ton_tai_nhung_PM_da_Ref_khac_la_hang_cho_xung_dot():
    pm = [pm_dong("PM00147-1", ref="FTKHAC99999")]
    kqa = chay(kq(dong(dg="TT PM00147-1"), dong_co_nhan("Kx", hd="H"), pm=pm), [], ncc=Gian())
    hc = [h for h in kqa["hang_cho"] if h["khoa_ghep"] == "K1"]
    assert len(hc) == 1 and hc[0]["ly_do"] == "MA_PM_XUNG_DOT" and hc[0]["khoi"] == "ghep_pm"
    assert doc(kqa, "K1", "ghep_pm")["nguon"] == "TRONG"
    assert "FTKHAC99999" not in json.dumps(kqa, ensure_ascii=False)       # Số CT/Ref khác ⛔ lọt ra


def test_buoc1_PM_da_ghep_voi_dong_khac_ma_Ref_rong_van_la_xung_dot():
    pm = [pm_dong("PM00147-1", ref="", da_ghep=True)]
    kqa = chay(kq(dong(dg="TT PM00147-1"), dong_co_nhan("Kx", hd="H"), pm=pm), [], ncc=Gian())
    assert [h["ly_do"] for h in kqa["hang_cho"] if h["khoi"] == "ghep_pm"] == ["MA_PM_XUNG_DOT"] and doc(kqa, "K1", "ghep_pm")["nguon"] == "TRONG"


@pytest.mark.parametrize("v", [True, "1", "TRUE", "true", "yes"])
def test_buoc1_da_ghep_nhan_dang_true(v):
    kqa = chay(kq(dong(dg="TT PM00147-1"), dong_co_nhan("Kx", hd="H"), pm=[pm_dong("PM00147-1", da_ghep=v)]), [], ncc=Gian())
    assert [h["ly_do"] for h in kqa["hang_cho"] if h["khoi"] == "ghep_pm"] == ["MA_PM_XUNG_DOT"]


@pytest.mark.parametrize("v", [False, "0", "FALSE", "", None])
def test_buoc1_da_ghep_false_thi_con_trong_de_xuat_ghep(v):
    kqa = chay(kq(dong(dg="TT PM00147-1"), dong_co_nhan("Kx", hd="H"), pm=[pm_dong("PM00147-1", da_ghep=v)]), [], ncc=Gian())
    assert doc(kqa, "K1", "ghep_pm")["gia_tri"] == "PM00147-1"


def test_pm_thieu_cot_hop_dong_la_loi_co_ten():
    with pytest.raises(A.LoiKqA2, match="COT_PM_CHI_MUC"):
        chay(kq(dong(dg="TT PM00147-1"), pm=[{"ID PMLine": "PM00147-1"}]), [])


def test_buoc1_PM_da_Ref_chinh_dong_nay_thi_khong_phai_xung_dot():
    pm = [pm_dong("PM00147-1", ref="FTBIA00001", tien="5000000")]
    kqa = chay(kq(dong(dg="TT PM00147-1"), dong_co_nhan("Kx", hd="H"), pm=pm), [], ncc=Gian())
    assert [h for h in kqa["hang_cho"] if h["ly_do"] == "MA_PM_XUNG_DOT"] == []
    assert doc(kqa, "K1", "ghep_pm") is None                              # đã gắn Ref (của chính dòng) ⇒ ⛔ "chưa Ref" ⇒ ⛔ đề xuất ghép lại


def test_buoc1_ma_khong_ton_tai_la_hang_cho_MA_PM_KHONG_CO_khong_di_tiep():
    kqa = chay(kq(dong(dg="TT PM00999"), dong_co_nhan("Kx", hd="H"), pm=[pm_dong("PM00147-1")]), [], ncc=Gian())
    hc = [h for h in kqa["hang_cho"] if h["khoa_ghep"] == "K1"]
    assert [h["ly_do"] for h in hc] == ["MA_PM_KHONG_CO"] and kqa["dem"]["theo_nguon"]["HANG_B1"] == 7


def test_buoc1_ton_tai_chua_Ref_nhung_tong_lech_thi_roi_xuong_buoc_2():
    pm = [pm_dong("PM00147-1", tien="9999999")]
    kqa = chay(kq(dong(dg="TT PM00147-1"), dong_co_nhan("Kx", hd="HD-A | Bia"), pm=pm), [luat("T-hd", "hd", [("chieu", "CO")], "HD-A | Bia")], ncc=Gian())
    assert doc(kqa, "K1", "ghep_pm") is None and [h for h in kqa["hang_cho"] if h["khoi"] == "ghep_pm"] == []
    assert doc(kqa, "K1", "hd")["ghi_final"] == "1"


def test_buoc1_hai_ma_cung_khop_thi_cho_nguoi_khong_chon_ho():
    pm = [pm_dong("PM00147-1"), pm_dong("PM00148-1")]
    kqa = chay(kq(dong(dg="TT PM00147-1 va PM00148-1"), dong_co_nhan("Kx", hd="H"), pm=pm), [], ncc=Gian())
    assert doc(kqa, "K1", "ghep_pm")["nguon"] == "TRONG"
    assert [h["ly_do"] for h in kqa["hang_cho"] if h["khoa_ghep"] == "K1"] == ["CHO_NGUOI"]


def test_buoc1_khong_co_chi_muc_pm_thi_bo_qua_va_dem_khong_doan():
    kqa = chay(kq(dong(dg="TT PM00147-1"), dong_co_nhan("Kx", hd="HD-A | Bia")), [luat("T-hd", "hd", [("chieu", "CO")], "HD-A | Bia")], ncc=Gian())
    assert kqa["dem"]["b1_khong_co_pm"] == 1 and doc(kqa, "K1", "ghep_pm") is None and doc(kqa, "K1", "hd")["ghi_final"] == "1"


def test_buoc1_ngoai_te_dung_sai_0_vnd_dung_sai_1000():
    ok = chay(kq(dong(dg="TT PM00147-1", cur="VND", co="5000000"), dong_co_nhan("Kx", hd="H"), pm=[pm_dong("PM00147-1", tien="5000500")]), [], ncc=Gian())
    ko = chay(kq(dong(dg="TT PM00147-1", cur="USD", co="5000"), dong_co_nhan("Kx", hd="H"), pm=[pm_dong("PM00147-1", tien="5000.01", cur="USD")]), [], ncc=Gian())
    assert doc(ok, "K1", "ghep_pm")["nguon"] == "RULE:R3.1@1"            # VND: lệch 500 ≤ min(1000, 0,5%×5.000.000)
    assert doc(ko, "K1", "ghep_pm") is None                              # USD: dung sai 0 ⇒ lệch 0,01 ⇒ rơi xuống ②


def test_buoc1_khac_tien_te_la_khong_khop_tong():
    kqa = chay(kq(dong(dg="TT PM00147-1", cur="VND"), dong_co_nhan("Kx", hd="H"), pm=[pm_dong("PM00147-1", cur="USD")]), [], ncc=Gian())
    assert doc(kqa, "K1", "ghep_pm") is None


# ═════════════════════════════ A3-09 · PLT / H1000 ═════════════════════════════
def test_a3_09_plt_rule_nhom_va_vendor_chi_goi_y_khong_bao_gio_ghi_final():
    rs = [luat("PLT-TAB-01", "plt", [("token", "GOOGLE")], "OMC", nguon="KT2", dich="plt_tab"),
          luat("PLT-VEN-01", "plt", [("token", "GOOGLE")], "VD55", nguon="KT2", dich="plt_vendor")]
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="H")), rs, ncc=Gian())
    n, v = doc(kqa, "K1", "plt_nhom"), doc(kqa, "K1", "plt_vendor")
    assert (n["gia_tri"], n["nguon"], n["ghi_final"]) == ("OMC", "RULE:PLT-TAB-01@1", "0")
    assert (v["gia_tri"], v["nguon"], v["ghi_final"]) == ("VD55", "RULE:PLT-VEN-01@1", "0")


def test_a3_09_plt_dong_da_co_lien_ket_plt_thi_khong_goi_y_nua():
    rs = [luat("PLT-TAB-01", "plt", [("token", "GOOGLE")], "OMC", nguon="KT2", dich="plt_tab")]
    lien_ket = [{"khoa_ghep": "K1", "Khoá B": "KHOA-BIA-1", "Nhóm": "GI", "Mã đối tác (ID Payee)": "VD1", "co_lech_payee": "0"}]
    kqa = chay(kq(dong(), dong(kg="K2"), dong_co_nhan("Kx", hd="H"), plt=lien_ket), rs, ncc=Gian())
    assert doc(kqa, "K1", "plt_nhom") is None and doc(kqa, "K2", "plt_nhom")["gia_tri"] == "OMC"


def test_a3_09_plt_vi_du_dac_trung_nhom_plt_va_vendor_cua_dong_da_lien_ket_dung_cho_rule_khac():
    r = luat("T-hd", "hd", [("nhom_plt", "OMC")], "HD-A | Bia")
    lien_ket = [{"khoa_ghep": "K1", "Khoá B": "KB", "Nhóm": "OMC", "Mã đối tác (ID Payee)": "VD1", "co_lech_payee": "0"}]
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia"), plt=lien_ket), [r], ncc=Gian())
    assert doc(kqa, "K1", "hd")["ghi_final"] == "1"                       # đặc trưng `nhom_plt` lấy từ liên kết PLT của A2


def test_a3_09_h1000_rule_bank_ra_loai_luong_chi_cho_dong_khong_co_so_ct_trung_h1000():
    r = luat("KT3-X", "h1000", [("tu", "LUONG")], "NIS", nguon="KT3", dich="loai_h1000")
    h1000 = [{"khoa_ghep": "Kh", "Số chứng từ": "FTBIA00002", "Kỳ lương": "2025-11", "Loại sổ": "NIS_INT_COM",
              "Budget Code (HDCode)": "", "Chủ dự toán (CDT1)": "", "LE": "", "PS Nợ": "0", "PS Có": "0"}]
    kqa = chay(kq(dong(kg="K1", dg="TRA LUONG T11", so_ct="FTBIA00001"), dong(kg="K2", dg="TRA LUONG T11", so_ct="FTBIA00002"),
                  dong_co_nhan("Kx", hd="H"), h1000=h1000), [r], ncc=Gian())
    assert doc(kqa, "K1", "h1000_loai")["gia_tri"] == "NIS" and doc(kqa, "K1", "h1000_loai")["ghi_final"] == "0"
    assert doc(kqa, "K2", "h1000_loai") is None                           # Số CT trùng H1000 ⇒ A2-07 đã lo
    assert "FTBIA" not in json.dumps(kqa, ensure_ascii=False)


def test_a3_09_h1000_nhan_KHAC_khong_phai_luong_thi_khong_goi_y():
    r = luat("KT3-K", "h1000", [("tu", "LUONG")], "KHAC", nguon="KT3", dich="loai_h1000")
    kqa = chay(kq(dong(dg="TRA LUONG"), dong_co_nhan("Kx", hd="H")), [r], ncc=Gian())
    assert doc(kqa, "K1", "h1000_loai") is None


def test_a3_09_rule_plt_h1000_khong_tran_sang_bay_khoi():
    rs = [luat("PLT-TAB-01", "plt", [("token", "GOOGLE")], "OMC", nguon="KT2", dich="plt_tab")]
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="OMC")), rs, ncc=Gian())
    assert doc(kqa, "K1", "hd")["nguon"] == "TRONG"


# ═════════════════════════════ hình dòng KQ_A2 · đầu ra · riêng tư ═════════════════════════════
def test_chu_cai_cot_l1_khop_canon_spec():
    """Ghim chữ cái của `COT_L1` (a3_luat) và `COT_KHOI_L1` (hợp đồng) vào TÊN cột trong khuôn canon — đổi khuôn thì ĐỎ."""
    from fls.canon.spec import CANON_COLS
    ten = {c.letter: c.name for c in CANON_COLS}
    assert [ten[A.COT_L1[k]] for k in ("ngay", "so_ct", "dien_giai", "tien_te", "no", "co", "tai_khoan")] == [
        "Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản"]
    assert {k: ten[c] for k, c in H.COT_KHOI_L1.items()}["hd"] == "Budget Code (HDCode)"
    assert ten["H"] == "Loại giao dịch (Payment Type)" and ten["T"] == "Chủ dự toán (CDT1)" and ten["Y"] == "Mã đối tác (ID Payee)"
    assert ten["AD"] == "File đính kèm: Hóa đơn" and ten["AB"] == ten["W"] == "Thời điểm bắt đầu sử dụng dịch vụ"   # W ≡ AB: lý do khoá theo CHỮ CÁI


def test_classifying_doc_dung_cot_chu_cai_cua_khoi_va_o_vang_cot_thi_khong_phai_mo_coi():
    d = dong()
    del d["AB"]                                                           # thiếu MỘT cột ⇒ ô ấy ⛔ mồ côi (giá trị không có, ⛔ đoán)
    d["H"] = "P-DA-CO"                                                    # pay_type đã có nhãn
    kqa = chay(kq(d, dong_co_nhan("Kx", hd="H")), [], ncc=Gian())
    assert doc(kqa, "K1", "pay_type") is None and doc(kqa, "K1", "svc_start") is None
    assert doc(kqa, "K1", "hd") is not None and kqa["dem"]["o_can"] == 5


def test_dong_khong_co_cot_classifying_nao_la_loi_hop_dong_khong_im_lang():
    d = {k: v for k, v in dong().items() if k not in H.COT_KHOI_L1.values()}
    with pytest.raises(A.LoiKqA2, match="Classifying"):
        chay(kq(d), [])


def test_dong_theo_TEN_cot_cu_khong_con_duoc_nhan():
    """Hợp đồng đổi sang chữ cái: một dòng khoá theo TÊN cũ ⇒ ⛔ đọc được cột Classifying nào ⇒ lỗi có tên (⛔ xanh trên tập rỗng)."""
    d = {"khoa_ghep": "K1", "Ngày chứng từ": "2025-11-05", "Diễn giải": "GOOGLE", "Budget Code (HDCode)": CHUA}
    with pytest.raises(A.LoiKqA2, match="chữ cái"):
        chay(kq(d), [])


def test_dong_thieu_khoa_ghep_la_loi_co_ten_khong_doan():
    d = dong()
    del d["khoa_ghep"]
    with pytest.raises(A.LoiKqA2, match="khoa_ghep"):
        chay(kq(d), [])
    with pytest.raises(A.LoiKqA2, match="l1"):
        chay({}, [])


def test_khoa_ghep_trung_la_loi_khong_ghi_de_im_lang():
    with pytest.raises(A.LoiKqA2, match="trùng"):
        chay(kq(dong(kg="K1"), dong(kg="K1")), [])


def test_dau_ra_dung_cot_hop_dong_va_tap_nguon_hop_le():
    r = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DE_XUAT")
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [r], ncc=Gian())
    assert set(kqa) == {"de_xuat", "hang_cho", "dem"}
    assert all(tuple(x) == H.COT_DE_XUAT for x in kqa["de_xuat"]) and kqa["de_xuat"]
    assert all(tuple(x) == H.COT_HANG_CHO for x in kqa["hang_cho"])
    nguon = {x["nguon"].split(":")[0] for x in kqa["de_xuat"]}
    assert nguon <= set(H.NGUON_O) and all(x["ghi_final"] in ("0", "1") for x in kqa["de_xuat"])
    assert all(x["do_tin"] in ("CAO", "TB", "THAP", "") for x in kqa["de_xuat"])


def test_dem_phan_hoach_o_can_thanh_cac_nhom_va_tong_bang_o_can():
    kqa = chay(kq(dong(cls={"pay_type": "P"}), dong(kg="K2", dg="TT PM00147-1"), dong_co_nhan("Kx", hd="HD-A | Bia"), pm=[pm_dong("PM00147-1")]),
               [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia")], ncc=Gian())
    d = kqa["dem"]
    assert d["o_can"] == 6 + 7 and sum(d["theo_nguon"].values()) == d["o_can"]
    assert set(d["theo_nguon"]) == {"GHI_FINAL", "GOI_Y_RULE", "MODEL", "CHO_NGUOI", "HANG_B1"}
    assert d["theo_nguon"]["GHI_FINAL"] == d["ghi_final"] == 1 and d["theo_nguon"]["HANG_B1"] == 7


def test_dau_ra_khong_lot_gia_tri_bi_mat_tk_so_ct_token_la_khoa():
    rs = [luat("T-hd", "hd", [("token", bam_dl("ZETA"))], "HD-A | Bia", tt="DE_XUAT"),
          luat("T-pt", "pay_type", [("tk", bam_dl("ZZ99"))], "P-A", tt="DA_DUYET")]
    gian = Gian(lambda p: {o["id"]: {"hd": {"nhan": "HD-A | Bia", "do_tin": "TB", "ly_do": "nền tảng quảng cáo"}} for o in p["o"]})
    kqa = chay(kq(dong(dg="CHUYEN ZETA OMEGA", dien_giai_phu="x"), dong_co_nhan("Kx", hd="HD-A | Bia", pay_type="P-A"),
                  pm=[pm_dong("PM00001-1", ngay="2025-11-01")]), rs, ncc=gian)
    tho = json.dumps(kqa, ensure_ascii=False, default=str)
    for m in ("ZZ99", "FTBIA", "OMEGA", "khoa-bia-0001", "Bank Bia", "5000000"):
        assert m not in tho, m
    assert "OMEGA" not in tho and "ZETA" not in tho                       # chữ gốc ⇒ ⛔ (băm thì được phép)


def test_de_xuat_khong_sua_dau_vao():
    d = [dong(), dong_co_nhan("Kx", hd="HD-A | Bia")]
    truoc = json.dumps(d, sort_keys=True, ensure_ascii=False)
    chay(kq(*d), [luat("T-hd", "hd", LUAT_HD, "HD-A | Bia")], ncc=Gian())
    assert json.dumps(d, sort_keys=True, ensure_ascii=False) == truoc


def test_rule_hong_hinh_la_loi_co_ten_khong_bo_qua_im_lang():
    r = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia")
    del r["dieu_kien"]
    with pytest.raises(A.LoiLuat, match="T-hd"):
        chay(kq(dong()), [r])


def test_rule_khoi_la_la_loi_co_ten():
    with pytest.raises(A.LoiLuat, match="khoi"):
        chay(kq(dong()), [luat("T-x", "khoi_la", LUAT_HD, "X")])


def test_tien_la_decimal_khong_float_so_sanh_dung_sai_chinh_xac():
    # 0,1 + 0,2 ≠ 0,3 trong float; Decimal thì bằng — Σ của hai dòng PM phải cộng đúng đến xu
    pm = [pm_dong("PM00147-1", tien="0.1", cur="USD"), pm_dong("PM00147-2", tien="0.2", cur="USD")]
    kqa = chay(kq(dong(dg="TT PM00147", cur="USD", co="0.3"), dong_co_nhan("Kx", hd="H"), pm=pm), [], ncc=Gian())
    assert doc(kqa, "K1", "ghep_pm") is not None and doc(kqa, "K1", "ghep_pm")["gia_tri"] == "PM00147"
    assert isinstance(A.so_tien("0.3"), Decimal)

# ═════════════════════════════ Q4 · bảng đồng nghĩa phủ CẢ BA nguồn KT (447 rule thật) ═════════════════════════════
def _dong_khop_rule(r):
    """Dựng MỘT dòng bịa thoả điều kiện của rule thật `r` — chỉ rule mà mọi giá trị đều RÕ (enum · hạt giống); điều kiện băm (`h:…`) ⇒ None."""
    amount, chieu, dang, cur, ngay, tokens = "1234", "CO", None, "XXX", "2025-11-15", []
    for c in r["dieu_kien"]:
        f = {"tok": "token", "tu": "token", "dang": "dang_so", "ngay_trong_thang": "ngay"}.get(c["dac_trung"], c["dac_trung"])
        v = c["gia_tri"]
        if v.startswith("h:"):
            return None
        if f == "chieu":
            chieu = v.upper()
        elif f == "tien_te":
            cur = v.upper()
        elif f == "dang_so":
            dang = v.upper()
        elif f == "ngay":
            ngay = {"DAU": "2025-11-05", "GIUA": "2025-11-15", "CUOI": "2025-11-25"}[v.upper()]
        elif f == "token":
            tokens.append(v.upper())
        else:
            return None
    amount = {"NGUYEN": "1234", "TRON_NGHIN": "5000", "TRON_TRIEU": "2000000", "LE": "12.5", None: amount}[dang]
    return dong(kg="KR", no=amount if chieu == "NO" else "0", co=amount if chieu == "CO" else "0", cur=cur, ngay=ngay, dg=" ".join(tokens) or "x")


MONG_RULE_BAM = 370      # đếm: rule (trong 447) có ≥ 1 điều kiện `h:` — đo 02/12 trên ba JSON (KT1+KT2+KT3)


def test_447_rule_that_deu_chuan_hoa_duoc_khong_rule_nao_co_dac_trung_la():
    from tools import nap_luat_kt as N
    ds = N.chuyen()
    assert len(ds) == 447 and [r["ma"] for r in ds if A.chuan_dieu_kien(r) is None] == []
    # JSON KT mang `bam_kiem` của khoá THẬT; bài chạy bằng khoá BỊA ⇒ cổng khoá băm phải ĐỎ trên đúng 447 rule thật (370 có điều kiện `h:`)
    with pytest.raises(A.LoiKhoaBam) as e:
        chay(kq(dong(), dong_co_nhan("Kx", hd="H")), ds, ncc=Gian())
    assert (e.value.ma_loi, e.value.lech, e.value.thieu) == ("R-A3-KHOA-BAM", MONG_RULE_BAM, 0)
    ds = [{**r, "bam_kiem": A.bam_kiem(KHOA)} if "bam_kiem" in r else r for r in ds]       # đổi sang khoá bài
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="H")), ds, ncc=Gian())
    assert kqa["dem"]["rule_dac_trung_la"] == 0


@pytest.mark.parametrize("nguon", ["KT1", "KT2", "KT3"])
def test_moi_nguon_KT_co_it_nhat_3_rule_that_khop_dong_dung_dieu_kien_va_khong_khop_khi_sai_tien_te(nguon):
    from tools import nap_luat_kt as N
    ds = [r for r in N.chuyen() if r["nguon"] == nguon]
    xay = [(r, _dong_khop_rule(r)) for r in ds]
    xay = [(r, d) for r, d in xay if d is not None]
    assert len(xay) >= 3, f"{nguon}: chỉ dựng được {len(xay)} dòng khớp từ rule điều kiện RÕ — mẫu số quá nhỏ"
    sai_tien_te = 0
    for r, d in xay:
        assert A.khop(r, A.dac_trung_khop(d, KHOA)), (nguon, r["ma"], r["dieu_kien"])
        co_te = any(c["dac_trung"] == "tien_te" for c in r["dieu_kien"])
        if co_te:
            d2 = {**d, "D": "ZZZ"}
            assert not A.khop(r, A.dac_trung_khop(d2, KHOA)), (nguon, r["ma"])
            sai_tien_te += 1
    assert nguon != "KT1" or sai_tien_te >= 1                        # KT1 có rule dùng `tien_te` ⇒ phép "sai tiền tệ" có mẫu số


# ═════════════════════════════ 4A3-R1-01 · cổng chéo khoá băm ═════════════════════════════
KHOA_SAI = A.tao_khoa("khoa-bia-0002")


def _ca_bam(**kw):
    """Một lô nhỏ có 1 rule băm (tk) + 1 rule KHÔNG băm (token hạt giống) — cùng chạy qua `de_xuat`."""
    return [luat("B-pt", "pay_type", [("tk", bam_dl("ZZ99"))], "P-A", **kw),
            luat("R-hd", "hd", LUAT_HD, "HD-A | Bia")]


def _lo_bam():
    return kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia", pay_type="P-A"))


def test_khoa_dung_rule_bam_mang_bam_kiem_chay_binh_thuong():
    kqa = chay(_lo_bam(), _ca_bam(), ncc=Gian())
    assert kqa["dem"]["rule_dac_trung_la"] == 0 and kqa["de_xuat"]


def test_khoa_SAI_do_R_A3_KHOA_BAM_co_ten_va_dem_rule_lech():
    with pytest.raises(A.LoiKhoaBam) as e:
        A.de_xuat(_lo_bam(), _ca_bam(), KHOA_SAI, Gian())
    assert e.value.ma_loi == "R-A3-KHOA-BAM" and (e.value.lech, e.value.thieu) == (1, 0)
    assert "R-A3-KHOA-BAM" in str(e.value) and "1 rule lệch" in str(e.value) and "trên 1 rule có điều kiện băm" in str(e.value)


def test_thong_diep_loi_khoa_bam_khong_in_khoa_khong_in_bam_kiem():
    with pytest.raises(A.LoiKhoaBam) as e:
        A.de_xuat(_lo_bam(), _ca_bam(), KHOA_SAI, Gian())
    m = str(e.value)
    for cam in (KHOA.hex(), KHOA_SAI.hex(), A.bam_kiem(KHOA), A.bam_kiem(KHOA_SAI), "khoa-bia-0001", "khoa-bia-0002"):
        assert cam not in m, cam


def test_rule_bam_THIEU_bam_kiem_do_va_dem_thieu():
    with pytest.raises(A.LoiKhoaBam) as e:
        chay(_lo_bam(), _ca_bam(bam_kiem=None), ncc=Gian())
    assert (e.value.ma_loi, e.value.lech, e.value.thieu) == ("R-A3-KHOA-BAM", 0, 1)


def test_rule_KHONG_bam_thieu_bam_kiem_van_chay():
    rs = [luat("R-hd", "hd", LUAT_HD, "HD-A | Bia", bam_kiem=None)]
    assert "bam_kiem" not in rs[0] and chay(_lo_bam(), rs, ncc=Gian())["de_xuat"]


def test_khoa_bam_sai_dung_CA_A3_khong_ap_rule_nao_va_khong_goi_mo_hinh():
    """Rule KHÔNG băm đứng cạnh rule băm hỏng: vẫn ⛔ áp (dừng cả A3), ⛔ gọi mô hình."""
    gian = Gian()
    with pytest.raises(A.LoiKhoaBam):
        A.de_xuat(_lo_bam(), _ca_bam(), KHOA_SAI, gian)
    assert gian.yc == []


def test_loi_khoa_bam_moi_rule_lech_deu_duoc_dem():
    rs = _ca_bam() + [luat("B-pt2", "pay_type", [("source_loai", bam_dl("QQ"))], "P-B"),
                       luat("B-pt3", "pay_type", [("tk", bam_dl("WW"))], "P-C", bam_kiem=None)]
    with pytest.raises(A.LoiKhoaBam) as e:
        A.de_xuat(_lo_bam(), rs, KHOA_SAI, Gian())
    assert (e.value.lech, e.value.thieu) == (2, 1)


def test_rule_TU_CHOI_cung_bi_kiem_khoa_bam():
    with pytest.raises(A.LoiKhoaBam):
        chay(_lo_bam(), _ca_bam(bam_kiem=None, tt="TU_CHOI"), ncc=Gian())


def test_R1_02_chi_DA_DUYET_TRUOT_moi_duoc_dem_DE_XUAT_TRUOT_khong():
    de = luat("T-hd", "hd", LUAT_HD, "HD-A | Bia", tt="DE_XUAT", ket="TRUOT")
    kqa = chay(kq(dong(), dong_co_nhan("Kx", hd="HD-A | Bia")), [de], ncc=Gian())
    assert kqa["dem"]["rule_da_duyet_truot_bo"] == 0
