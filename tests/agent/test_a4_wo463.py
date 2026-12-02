# -*- coding: utf-8 -*-
"""WO-463 — sửa 4 phát hiện của lượt chạy THẬT kỳ 2026-09 (`KQ-462` §7). Dữ liệu BỊA rõ ràng (`a2_gia`).

⭐ Mọi bài S1/S2/S3 chạy trên đầu ra `dung_itl_raw` THẬT (⛔ A2 giả tự mang `ENGINE` — lỗi Đ3 của bài R2-05: xanh trên tập tự dựng).
"""
from __future__ import annotations

import pytest

from fls.agent import a2_itl_raw as a2
from fls.agent import a4_soat as s4
from fls.agent import hop_dong_4a as hd
from tests.agent import a2_gia as ag
from tests.agent import a4_gia as g

KY = "2026-09"
TRUOT = "A2-02_AS_IS_TRUOT"
TC = {"ven": {}, "cdt1": set(), "hd_can_phan_bo": {}}


def ban_ky(ngay="2026-09-01"):
    """bank: A (FTA1↔LA1) · C ×2 (FTC1) · B (FTB1↔LB1+LB2). Đo trên A2 thật: A 1 · B 1 · C 2."""
    return [ag.tien("FTA1", co=100, ngay=ngay), ag.tien("FTC1", co=60, ngay=ngay), ag.tien("FTC1", co=40, ngay=ngay), ag.tien("FTB1", co=70, ngay=ngay)]


PM = [ag.pm("LA1", "FTA1", 100), ag.pm("LC1", "FTC1", 100), ag.pm("LB1", "FTB1", 30), ag.pm("LB2", "FTB1", 40)]


def k2_that(bank=None, p100=None):
    return a2.dung_itl_raw(ag.ri(bank=bank or ban_ky(), p100=p100 or PM), ag.MM, KY)


def khoa_cua(kq, so_ct, nth=0):
    return [h["khoa_ghep"] for h in kq["l1"] if h[g.k("Số chứng từ")] == so_ct][nth]


def dap_an(kq, *khoas, **final):
    return [{"khoa_ghep": k_, "ky": KY, "final": {x: final.get(x, "X") for x in g.KHOI},
             "classifying": {x: g.NEED for x in g.KHOI}} for k_ in khoas]


def soat(kq, **kw):
    kw.setdefault("ky", KY)
    kw.setdefault("tham_chieu", TC)
    return s4.soat(g.a1(kq["l1"]), kq, g.a3(), **kw)


# ───────────────────────────── S1 · `_hinh_a` theo nguồn ô THẬT của A2 ─────────────────────────────
def test_S1_A2_that_gan_nguon_o_N_la_RI_va_hinh_A_chi_dong_1_bank_1_PM():
    kq = k2_that()
    assert {n["N"] for n in kq["l1_nguon"]} == {"RI"}                       # đo: A2 thật ⛔ ghi `ENGINE` ở ô N (KQ-462 §7.1a)
    assert kq["dem"]["dong_theo_hinh"] == {"A": 1, "B": 1, "C": 2}           # mẫu số: bốn dòng bank, cả bốn đều có `ID PMLine`
    assert all(h["N"] for h in kq["l1"])
    ctx = s4.Ctx(None, kq, g.a3(), KY, [], None, None)
    assert s4._hinh_a(ctx) == {khoa_cua(kq, "FTA1")}                          # chỉ hình A: C (cùng ref ×2) và B (ref ×2 dòng PM) bị loại


def test_S1_ENGINE_o_N_khong_con_la_dieu_kien():
    kq = k2_that()
    for n in kq["l1_nguon"]:
        n["N"] = "ENGINE"                                                    # nhãn khác `RI` ⇒ vẫn hình A (điều kiện = ô N có giá trị)
    assert s4._hinh_a(s4.Ctx(None, kq, g.a3(), KY, [], None, None)) == {khoa_cua(kq, "FTA1")}
    kq2 = k2_that()
    for h in kq2["l1"]:
        h["N"] = ""                                                          # ô N rỗng ⇒ ⛔ hình A
    assert s4._hinh_a(s4.Ctx(None, kq2, g.a3(), KY, [], None, None)) == set()


# ───────────────────────────── S2 · AS-IS trượt = danh sách SỐNG do_a2_voi_raw ─────────────────────────────
def test_S2_danh_sach_song_gan_ma_cho_ca_7_khoi_cua_dong_ay():
    kq = k2_that()
    kA = khoa_cua(kq, "FTA1")
    r = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: [kA]}, as_is_truot_mong=1)
    assert r["hd1"]["tom_tat"]["khac_as_is"] == {TRUOT: 7}                   # 1 dòng × 7 khối (cùng cách `do_a2_voi_raw`: cột H…V · Y · AB…AK)
    assert r["dem"]["a4_12_as_is_truot_dong"] == 1
    assert not [c for c in r["chua_do"] if "AS_IS_TRUOT" in c]


def test_S2_thieu_danh_sach_song_la_chua_do_khong_gan_0_im_lang():
    kq = k2_that()
    kA = khoa_cua(kq, "FTA1")
    r = soat(kq, dap_an_hd1=dap_an(kq, kA))                                    # ⛔ `khac_as_is[TRUOT]`
    assert r["ket"] == "DO" and any(TRUOT in c and "chưa đo" in c for c in r["chua_do"])
    assert TRUOT not in r["hd1"]["tom_tat"]["khac_as_is"]
    r0 = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: []}, as_is_truot_mong=0)   # có đầu vào sống, 0 dòng ⇒ 0 CÓ NGHĨA
    assert not [c for c in r0["chua_do"] if "AS_IS_TRUOT" in c]
    assert soat(kq)["chua_do"] == [] or not [c for c in soat(kq)["chua_do"] if "AS_IS_TRUOT" in c]   # ⛔ đáp án HD1 ⇒ ⛔ đòi


def test_S2_anh_Classifying_khong_con_la_nguon_trang_AS_IS_trượt():
    """Ảnh 23/11 mang Classifying = NEED cho ba khối PM của dòng hình A — vế ấy BỎ: ⛔ gán nếu danh sách sống không nêu."""
    kq = k2_that()
    kA = khoa_cua(kq, "FTA1")
    r = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: []}, as_is_truot_mong=0)
    assert TRUOT not in r["hd1"]["tom_tat"]["khac_as_is"] and r["dem"]["a4_12_as_is_truot_dong"] == 0
    assert "_ung_vien_truot" not in vars(s4)                                    # một bản khai: ⛔ định nghĩa song song


def test_S2_mong_lech_la_chua_do_in_ca_hai_so():
    kq = k2_that()
    kA = khoa_cua(kq, "FTA1")
    r = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: [kA]}, as_is_truot_mong=2)
    assert r["ket"] == "DO" and any(TRUOT in c and "gán 1" in c and "mong 2" in c for c in r["chua_do"])


def test_S2_khoa_ngoai_ky_khong_tinh_vao_gan_va_khong_lech_mong():
    kq = k2_that()
    kA = khoa_cua(kq, "FTA1")
    r = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: [kA, "khoa-khong-co-trong-L1"]}, as_is_truot_mong=2)
    assert r["ket"] == "DO" and any(TRUOT in c and "gán 1" in c and "mong 2" in c for c in r["chua_do"])      # khoá lạ ⇒ lệch mong ⇒ ĐỎ (⛔ nuốt im)


def test_S2_cong_gan_lon_hon_so_dong_hinh_A_cua_ky_la_chua_do():
    kq = k2_that()
    kA, kB, kC = khoa_cua(kq, "FTA1"), khoa_cua(kq, "FTB1"), khoa_cua(kq, "FTC1")
    r = soat(kq, dap_an_hd1=dap_an(kq, kA, kB, kC), khac_as_is={TRUOT: [kA, kB, kC]}, as_is_truot_mong=3)
    assert r["ket"] == "DO" and any(TRUOT in c and "hình A" in c for c in r["chua_do"])
    ok = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: [kA]}, as_is_truot_mong=1)
    assert not [c for c in ok["chua_do"] if "hình A" in c]


def test_S2_BAO_CAO_in_gan_mong_va_hinh_A_cua_ky():
    kq = k2_that()
    kA = khoa_cua(kq, "FTA1")
    r = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: [kA]}, as_is_truot_mong=1)
    assert "`A2-02_AS_IS_TRUOT` gán cho **1** dòng (mong **1** từ `do_a2_voi_raw` · hình A của kỳ: **1**" in r["bao_cao"]


# ───────────────────────────── S3 · lọc theo `ky` ─────────────────────────────
def hai_ky():
    """Kỳ 09: A + C×2 + B. Tháng 08: thêm MỘT dòng hình A riêng (FTX1↔LX1) — ngữ cảnh ghép, ⛔ thuộc kỳ."""
    bank = ban_ky() + [ag.tien("FTX1", co=55, ngay="2026-08-31")]
    return k2_that(bank, PM + [ag.pm("LX1", "FTX1", 55)])


def test_S3_A2_that_hai_ky_hinh_A_toan_tap_2_nhung_cua_ky_1():
    kq = hai_ky()
    assert kq["dem"]["dong_theo_hinh"]["A"] == 2 and len(kq["l1"]) == 5          # mẫu số: toàn tập 5 dòng · hình A 2
    r = soat(kq, dap_an_hd1=dap_an(kq, khoa_cua(kq, "FTA1")), khac_as_is={TRUOT: []}, as_is_truot_mong=0)
    assert r["dem"]["a4_12_hinh_a_dong"] == 1                                    # ⭐ hình A CỦA KỲ (KQ-462: 2437 vs 83)
    assert r["dem"]["so_dong_l1"] == 4 and r["dem"]["so_dong_l1_nen"] == 5      # 4 dòng kỳ 09 / 5 dòng ngữ cảnh toàn tập


def test_S3_itl_adjust_va_nguon_chi_co_dong_cua_ky():
    kq = hai_ky()
    r = soat(kq)
    assert len(r["itl_adjust"]["hang"]) == 4 == len(r["itl_adjust_nguon"]["hang"]) == r["dem"]["so_dong_itl"]
    assert all(x[0].startswith(KY) for x in r["itl_adjust"]["hang"])


def test_S3_bat_thuong_va_hang_cho_A4_chi_cua_ky_nhung_check_van_thay_ngu_canh():
    a = g.dong_l1(1, ngay="2026-08-30")                                           # tháng 08: OP-03 (cùng ref, hai ID PMLine) — ngoài kỳ
    b = g.dong_l1(2, ngay="2026-08-30")
    a = g.ghep_pm(a, slip="PM1", line="PM1-1")
    b = g.ghep_pm(b, slip="PM2", line="PM2-1")
    b[g.k("Số chứng từ")] = a[g.k("Số chứng từ")]
    c = g.ghep_pm(g.dong_l1(3), slip="PM3", line="PM3-1")                          # kỳ 09: sạch
    rows = [a, b, c]
    r = s4.soat(g.a1(rows), g.a2(rows), g.a3(), ky=KY, tham_chieu=TC)
    cot = r["bat_thuong"]["cot"]
    khoa_bt = {x[cot.index("khoa_ghep")] for x in r["bat_thuong"]["hang"]}
    assert g.khoa(1) not in khoa_bt and g.khoa(2) not in khoa_bt              # bất thường của dòng tháng 08 ⛔ vào kết quả của kỳ 09
    assert not [x for x in r["hang_cho_a4"]["hang"] if x[0] in (g.khoa(1), g.khoa(2))]
    assert r["sua"] == [] and r["dem"]["v2_dong_chay_lai"] == 0                # ⛔ V1 tự sửa dòng ngoài kỳ
    rows_ky = [dict(a, **{g.k("Ngày chứng từ"): "2026-09-02"}), dict(b, **{g.k("Ngày chứng từ"): "2026-09-02"}), c]
    r2 = s4.soat(g.a1(rows_ky), g.a2(rows_ky), g.a3(), ky=KY, tham_chieu=TC)
    assert {x[cot.index("ma")] for x in r2["bat_thuong"]["hang"]} >= {"A4-02"}   # đối chứng: CÙNG dòng, trong kỳ ⇒ có bất thường


def test_S3_ket_chi_xet_dong_cua_ky():
    a = g.ghep_pm(g.dong_l1(1, ngay="2026-08-30"), slip="PM1", line="PM1-1")
    c = g.ghep_pm(g.dong_l1(3), slip="PM3", line="PM3-1")
    a["N"] = "x"
    rows = [a, c]
    tc = {"ven": {}, "cdt1": set(), "hd_can_phan_bo": {}}
    r = s4.soat(g.a1(rows), g.a2(rows), g.a3(), ky=KY, tham_chieu=tc)
    assert r["dem"]["so_dong_l1"] == 1 and r["dem"]["so_dong_l1_nen"] == 2


# ───────────────────────────── S4 · CCR gặp Mã TK rỗng mọi dòng ⇒ CHUA_DO ─────────────────────────────
def test_S4_CCR_Ma_TK_rong_moi_dong_la_CHUA_DO_khong_0_nhom_xanh():
    rows = [g.dong_l1(n, ma_tk="") for n in (1, 2, 3)]
    r = s4.soat(g.a1(rows), g.a2(rows), g.a3(), ky=KY, tham_chieu=TC)
    assert r["trang_thai_phep"]["A4-07"] == "CHUA_DO" and r["ket"] == "DO"
    assert any(c.startswith("A4-07") and "Mã TK" in c for c in r["chua_do"])
    assert r["dem"]["ccr_ma_tk"] == 0
    co = [g.dong_l1(1, ma_tk=""), g.dong_l1(2), g.dong_l1(3)]                    # CHỈ MỘT số dòng thiếu ⇒ vẫn đo được (CHI_BAO từng dòng)
    r2 = s4.soat(g.a1(co), g.a2(co), g.a3(), ky=KY, tham_chieu=TC)
    assert r2["trang_thai_phep"]["A4-07"] != "CHUA_DO" and r2["dem"]["ccr_ma_tk"] == 1


def test_S4_A1_that_dien_Ma_TK_o_moi_dong_fixture_sao_ke():
    """Đo (KQ-462 §7.4a): đường A1 thật `chuan_hoa` trên fixture sao kê điền `Mã TK` ở MỌI dòng ⇒ ⛔ sửa `fls/nap_csv/`; lỗ nằm ở script dựng RI ngoài repo."""
    import csv
    import io
    import json
    import pathlib

    from fls.nap_csv import chuan_hoa as ch
    csv_goc = pathlib.Path(__file__).resolve().parents[2] / "tests/fixture/csv_goc"
    tong = co = 0
    for tep, ban in (("bank_transactions_sd1.csv", "bank_sd1.json"), ("bank_transactions_sd4.csv", "bank_sd4.json")):
        csv_ri, _ = ch.chuan_hoa((csv_goc / tep).read_bytes(), json.loads((csv_goc / "anh_xa" / ban).read_text(encoding="utf-8")))
        r = list(csv.reader(io.StringIO(csv_ri)))
        i = r[0].index("Mã TK")
        tong += len(r) - 1
        co += sum(1 for x in r[1:] if x[i])
    assert tong == 48 and co == 48                                               # mẫu số 48 dòng (2 tệp × 24) — ⛔ 0 trên tập rỗng (Đ3)
    assert hd.MAU_MA_TK                                                          # biểu thức sống ở MỘT chỗ (hợp đồng)


# ───────────────────────────── Vòng sửa sau R1 (KQ-465) ─────────────────────────────
def test_R1_01_ky_khong_co_dong_L1_nao_la_chua_do_khong_ra_DAT():
    """Đ3: `ky` gõ sai / RI ⛔ chứa tháng ấy ⇒ mẫu số 0 ⇒ ĐỎ (⛔ "0 dòng · KẾT ĐẠT")."""
    rows = [g.dong_l1(n, ngay="2026-08-30") for n in (1, 2, 3)]
    r = s4.soat(g.a1(rows), g.a2(rows), g.a3(), ky=KY, tham_chieu=TC)
    assert r["ket"] == "DO" and any("kỳ 2026-09" in c and "không có dòng L1" in c and "toàn tập 3" in c for c in r["chua_do"])
    assert r["dem"]["so_dong_l1"] == 0 and r["dem"]["so_dong_l1_nen"] == 3
    ok = s4.soat(g.a1(rows), g.a2(rows), g.a3(), ky="2026-08", tham_chieu=TC)             # đối chứng: ĐÚNG kỳ ⇒ ⛔ chua_do này
    assert not [c for c in ok["chua_do"] if "không có dòng L1" in c]


@pytest.mark.parametrize("hong", ["", "01/09/2026", "2026-9-01", "2026-13-40", "hom nay", "20260901"])          # "20260901" = ISO dạng cơ sở: `fromisoformat` nhận, A1 ⛔ dùng
def test_R1_02_dong_ngay_rong_hoac_sai_dang_la_chua_do_neu_so_dong_khong_roi_im_lang(hong):
    rows = [g.dong_l1(1), g.dong_l1(2, ngay=hong), g.dong_l1(3)]
    r = s4.soat(g.a1(rows), g.a2(rows), g.a3(), ky=KY, tham_chieu=TC)
    assert r["ket"] == "DO" and any("ngày" in c and "ISO" in c and "1 dòng" in c for c in r["chua_do"])
    assert r["dem"]["so_dong_ngay_hong"] == 1 and r["dem"]["so_dong_l1"] == 2          # dòng hỏng ⛔ vào kỳ (mẫu số 3 = 2 kỳ + 1 hỏng)
    assert all(hong not in c for c in r["chua_do"] if hong)                              # ⛔ in giá trị ô
    sach = s4.soat(g.a1([g.dong_l1(1), g.dong_l1(2, ngay="2026-08-30"), g.dong_l1(3)]), g.a2([g.dong_l1(n) for n in (1, 2, 3)]), g.a3(), ky=KY, tham_chieu=TC)
    assert not [c for c in sach["chua_do"] if "ISO" in c]                              # ngày ISO hợp lệ NGOÀI kỳ = ngữ cảnh, ⛔ báo


def hinh_a_cua(rows, pm):
    return s4._hinh_a(s4.Ctx(None, g.a2(rows, pm=pm), g.a3(), KY, [], None, None))


def pm_ref(*cap):
    return [{"ID PMLine": ln, "Reference number": ref, "Tổng số tiền thanh toán (Transaction Amount)": "1", "Đơn vị tiền tệ (Currency)": "VND",
             "Status_Final": "Approve", "da_ghep": "TRUE"} for ln, ref in cap]


def test_R1_03_dieu_kien_ii_mot_minh_Soct_trung_voi_dong_khac_loai_khoi_hinh_A():
    a = g.ghep_pm(g.dong_l1(1), slip="PM1", line="PM1-1")
    b = g.dong_l1(2)
    b[g.k("Số chứng từ")] = a[g.k("Số chứng từ")]                                     # trùng Số CT, nhưng b ⛔ có ID PMLine ⇒ (iii) và (iv) vẫn thoả
    assert hinh_a_cua([a, b], pm_ref(("PM1-1", "TEST-1"))) == set()
    assert hinh_a_cua([a], pm_ref(("PM1-1", "TEST-1"))) == {a["khoa_ghep"]}           # đối chứng: bỏ b ⇒ hình A


def test_R1_03_dieu_kien_iii_mot_minh_ID_PMLine_trung_loai_khoi_hinh_A():
    a = g.ghep_pm(g.dong_l1(1), slip="PM1", line="PM1-1")
    b = g.ghep_pm(g.dong_l1(2), slip="PM1", line="PM1-1")                            # cùng ID PMLine, Số CT KHÁC ⇒ (ii) thoả
    assert hinh_a_cua([a, b], pm_ref(("PM1-1", "TEST-1"), ("PM1-1", "TEST-2"))) == set()
    assert hinh_a_cua([a], pm_ref(("PM1-1", "TEST-1"))) == {a["khoa_ghep"]}


def test_R1_03_ngu_canh_toan_tap_ref_n_dem_ca_dong_ngoai_ky():
    a = g.ghep_pm(g.dong_l1(1), slip="PM1", line="PM1-1")                            # kỳ 09
    b = g.dong_l1(2, ngay="2026-08-30")                                                # tháng 08, cùng Số CT, ⛔ PMLine
    b[g.k("Số chứng từ")] = a[g.k("Số chứng từ")]
    assert hinh_a_cua([a, b], pm_ref(("PM1-1", "TEST-1"))) == set()                   # ngữ cảnh toàn tập: ref trùng chéo tháng ⇒ ⛔ hình A


def test_R1_03_ngu_canh_toan_tap_line_n_dem_ca_dong_ngoai_ky():
    a = g.ghep_pm(g.dong_l1(1), slip="PM1", line="PM1-1")                            # kỳ 09
    b = g.ghep_pm(g.dong_l1(2, ngay="2026-08-30"), slip="PM1", line="PM1-1")          # tháng 08, cùng ID PMLine, Số CT khác
    assert hinh_a_cua([a, b], pm_ref(("PM1-1", "TEST-1"), ("PM1-1", "TEST-2"))) == set()


def test_R1_04_co_danh_sach_ma_thieu_mong_la_chua_do_nho_ten():
    kq = k2_that()
    kA = khoa_cua(kq, "FTA1")
    r = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: [kA]})                  # ⛔ `as_is_truot_mong`
    assert r["ket"] == "DO" and any(TRUOT in c and "khai `mong`" in c for c in r["chua_do"])
    assert not [c for c in r["chua_do"] if "≠ mong" in c]                              # ⛔ lẫn sang nhánh so mong


def test_R1_04_gan_lon_hon_0_ma_pm_trong_la_chua_do_nho_ten_chi_muc_pm():
    kq = k2_that()
    kA = khoa_cua(kq, "FTA1")
    kq["pm"] = []
    r = soat(kq, dap_an_hd1=dap_an(kq, kA), khac_as_is={TRUOT: [kA]}, as_is_truot_mong=1)
    assert r["ket"] == "DO" and any(TRUOT in c and "chỉ mục `pm`" in c for c in r["chua_do"])
    assert not [c for c in r["chua_do"] if "> số dòng hình A" in c]                    # nhánh `pm` ⛔ bị nhánh gán > hình A che
