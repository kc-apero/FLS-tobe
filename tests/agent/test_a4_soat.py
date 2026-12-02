# -*- coding: utf-8 -*-
"""WO-449 · làn 4A4 · Agent 4 — Auditor 2 vòng (A4-01 … A4-15). Dữ liệu BỊA (`a4_gia`), ⛔ giá trị thật.

⭐ Mỗi phép soát có một bài ĐỎ (dữ liệu hỏng đúng một chỗ ⇒ đúng một mã) VÀ một bài XANH (dữ liệu đúng ⇒ 0 bất thường) — bài XANH
   chứng minh mẫu số ≠ 0 (Đ3). Đột biến chứng minh ĐỎ chạy tay, ghi ở BG-459.
"""
from __future__ import annotations

import json
from decimal import Decimal

import pytest

from fls.agent import a4_soat as s4
from fls.agent import hop_dong_4a as hd
from tests.agent import a4_gia as g

CHAM = ("fls.db", "fls.repo", "fls.api", "fls.web", "psycopg")
#: Danh mục tham chiếu ĐỦ cho dữ liệu bịa (gồm 5 mặc định cũ của `final_rule` để bài A4-05 ⛔ vướng A4-09).
TC_MAC_DINH = {"ven": {v: ["thường"] for v in ("VD0", "VD1", "VD3", "VD7", "VD9")}, "cdt1": {"C1", "C2", "SHQ2 | Headquarters2"}, "cach_tinh": {"Max", "VD341", "VD428", "VD444", "VD62", "thường"},
               "hd_can_phan_bo": {}}


def chay(rows, **kw):
    """Chạy soat trên L1 `rows`; A1 khớp L1 trừ khi `dc` được truyền."""
    dc = kw.pop("dc", None)
    dc = g.a1(rows) if dc is None else dc                                    # `{}` là một đầu vào HỢP LỆ để thử (Đ3)
    k2 = kw.pop("k2", None) or g.a2(rows)
    k3 = kw.pop("k3", None) or g.a3()
    kw.setdefault("ky", g.KY)
    kw.setdefault("tham_chieu", TC_MAC_DINH)
    return s4.soat(dc, k2, k3, **kw)


def ma_cua(kq, ma):
    return [b for b in kq["bat_thuong"]["hang"] if b[kq["bat_thuong"]["cot"].index("ma")] == ma]


def tt(kq, ma):
    cot = kq["bat_thuong"]["cot"]
    return sorted(b[cot.index("trang_thai")] for b in ma_cua(kq, ma))


def o_itl(kq, i, ten):
    return kq["itl_adjust"]["hang"][i][kq["itl_adjust"]["cot"].index(ten)]


def sach():
    return [g.ghep_pm(g.dong_l1(1), line="PM00001-1"), g.ghep_pm(g.dong_l1(2, ngay="2026-09-02", co="2500000"), slip="PM00002", line="PM00002-1")]


# ───────────────────────────── hợp đồng ─────────────────────────────
def test_soat_tra_du_bay_khoa_cua_hop_dong_WO449():
    kq = chay(sach())
    for k in ("bat_thuong", "sua", "itl_adjust", "itl_adjust_nguon", "ccr", "hd1", "bao_cao"):
        assert k in kq, k
    assert set(kq["itl_adjust"]) >= {"cot", "hang"} and set(kq["bat_thuong"]) >= {"cot", "hang"}
    assert isinstance(kq["bao_cao"], str)


def test_tep_ra_cua_hop_dong_dung_ten_khoa_soat():
    assert {"itl_adjust", "itl_adjust_nguon", "ccr", "bat_thuong", "hd1", "bao_cao"} <= set(hd.TEP_RA)


def test_du_lieu_sach_ket_DAT_khong_bat_thuong_mau_so_khac_0():
    kq = chay(sach())
    assert kq["ket"] == "DAT" and kq["bat_thuong"]["hang"] == []
    assert kq["dem"]["so_dong_l1"] == 2 and kq["dem"]["so_dong_itl"] == 2        # Đ3: mẫu số in cạnh kết


def test_itl_adjust_46_cot_A_R_cong_28_va_nguon_cung_luoi():
    kq = chay(sach())
    assert len(kq["itl_adjust"]["cot"]) == 46 and kq["itl_adjust"]["cot"] == kq["itl_adjust_nguon"]["cot"]
    assert len(kq["itl_adjust"]["hang"]) == len(kq["itl_adjust_nguon"]["hang"]) == 2
    assert all(len(h) == 46 for h in kq["itl_adjust"]["hang"] + kq["itl_adjust_nguon"]["hang"])
    assert kq["itl_adjust"]["cot"][:3] == ["Ngày chứng từ", "Số chứng từ", "Diễn giải"]
    assert kq["itl_adjust"]["cot"][18] == "Budget Code (HDCode) | Classifying"
    assert kq["itl_adjust"]["cot"][-1] == "File đính kèm: Hóa đơn | Final"


def test_nguon_moi_o_thuoc_NGUON_O_hoac_tien_to_RULE():
    kq = chay(sach(), k3=g.a3([g.de_xuat(1, "svc_start", "202609")]))
    for h in kq["itl_adjust_nguon"]["hang"]:
        for o in h:
            assert o.split(":")[0] in hd.NGUON_O, o


def test_classifying_la_gia_tri_L1_hoac_Need_to_manual_input_A2_09():
    kq = chay(sach())
    assert o_itl(kq, 0, "Budget Code (HDCode) | Classifying") == "HD-A"
    assert o_itl(kq, 0, "Budget Code (HDCode) | Final") == "HD-A"
    assert o_itl(kq, 0, "Mã đối tác (ID Payee) | Classifying") == g.NEED
    assert o_itl(kq, 0, "Mã đối tác (ID Payee) | Final") == ""


def test_A3_ghi_final_vao_MID_va_final_theo_cong_thuc_manual_trong():
    kq = chay(sach(), k3=g.a3([g.de_xuat(1, "id_payee", "VD9", ma="R-7@2")]))
    assert o_itl(kq, 0, "Mã đối tác (ID Payee) | MID") == "VD9"
    assert o_itl(kq, 0, "Mã đối tác (ID Payee) | Final") == "VD9"
    assert o_itl(kq, 0, "Mã đối tác (ID Payee) | Manual input") == ""
    i = kq["itl_adjust_nguon"]["cot"].index("Mã đối tác (ID Payee) | Final")
    assert kq["itl_adjust_nguon"]["hang"][0][i] == "RULE:R-7@2"


def test_A3_chi_goi_y_ghi_final_FALSE_thi_final_van_trong():
    kq = chay(sach(), k3=g.a3([g.de_xuat(1, "id_payee", "VD9", ghi_final="FALSE")]))
    assert o_itl(kq, 0, "Mã đối tác (ID Payee) | Final") == ""


def test_Classifying_co_gia_tri_thang_de_xuat_A3_INV_I16():
    kq = chay(sach(), k3=g.a3([g.de_xuat(1, "hd", "HD-KHAC")]))
    assert o_itl(kq, 0, "Budget Code (HDCode) | Final") == "HD-A"          # Final ưu tiên Classifying


# ───────────────────────────── A4-01 ─────────────────────────────
def test_A4_01_xanh_khi_RI_L1_ITL_cung_so_dong_cung_sigma():
    kq = chay(sach())
    assert ma_cua(kq, "A4-01") == [] and kq["dem"]["a4_01_nhom"] == 2           # 2 nhóm TK × tiền tệ × ngày đo được


def test_A4_01_RI_lech_L1_do_va_CHAN_xuat_itl_adjust():
    rows = sach()
    dc = g.a1(rows)
    dc["bank"]["sigma"]["co_ri"] = "1"                                          # RI nói Σ Có = 1, L1 có 3.500.000
    kq = chay(rows, dc=dc)
    assert ma_cua(kq, "A4-01") and kq["ket"] == "DO"
    assert kq["itl_adjust"]["hang"] == [] and kq["itl_adjust_nguon"]["hang"] == []     # chặn xuất
    assert "A4-01" in kq["itl_adjust"]["chan"]


def test_A4_01_so_dong_L1_ngan_hon_RI_do():
    rows = sach()
    kq = chay(rows[:1], dc=g.a1(rows))
    assert ma_cua(kq, "A4-01") and kq["itl_adjust"]["hang"] == []


def test_A4_01_goc_khac_RI_cong_rong_cong_bo_do():
    rows = sach()
    dc = g.a1(rows, so_dong_goc=5)                                              # 2 RI + 0 rỗng + 0 bỏ + 0 ngoài kỳ ≠ 5
    kq = chay(rows, dc=dc)
    assert ma_cua(kq, "A4-01")


def test_A4_01_goc_bang_RI_cong_rong_cong_bo_cong_ngoai_ky_xanh():
    rows = sach()
    dc = g.a1(rows, so_dong_goc=5, so_dong_rong=1, dong_bo={"so": 1, "no": "0", "co": "0"}, ngoai_ky={"so": 1, "no": "0", "co": "0"})
    dc["bank"]["sigma"]["no_mong"] = "0"
    assert ma_cua(chay(rows, dc=dc), "A4-01") == []


def test_A4_01_thieu_sigma_la_DO_khong_do_duoc_D5():
    rows = sach()
    dc = g.a1(rows)
    dc["bank"]["sigma"] = {}
    kq = chay(rows, dc=dc)
    assert kq["ket"] == "DO" and any("A4-01" in c for c in kq["chua_do"])


@pytest.mark.parametrize("khoa", ["no_mong", "co_mong"])
def test_A4_01_vang_sigma_no_mong_hoac_co_mong_la_chua_do_DO_R1_01(khoa):
    """R1-01: vế Σ gốc↔RI ⛔ được biến mất im lặng — vắng khai ⇒ `chưa đo được` (cùng khuôn `so_dong_goc` vắng), ⛔ `DAT`."""
    rows = sach()
    dc = g.a1(rows)
    del dc["bank"]["sigma"][khoa]
    kq = chay(rows, dc=dc)
    assert kq["ket"] == "DO" and kq["trang_thai_phep"]["A4-01"] == "CHUA_DO" and any("A4-01" in c and khoa in c for c in kq["chua_do"])
    assert kq["itl_adjust"]["chan"] == ["A4-01"] and kq["itl_adjust"]["hang"] == []


def test_A4_01_doi_chieu_A1_rong_la_DO_mau_so_0_D3():
    kq = chay(sach(), dc={})
    assert kq["ket"] == "DO" and any("A4-01" in c for c in kq["chua_do"]) and kq["itl_adjust"]["hang"] == []


def test_A4_01_chi_lech_SO_DONG_Sigma_van_khop_do():
    """L1 có thêm một dòng 0đ: Σ khớp RI, chỉ số dòng lệch — vế `số dòng` phải tự đứng được (đột biến M01)."""
    rows = sach()
    them = g.dong_l1(3, no="0", co="0")
    kq = chay(rows + [them], dc=g.a1(rows))
    d = [b[kq["bat_thuong"]["cot"].index("chi_tiet")] for b in ma_cua(kq, "A4-01")]
    assert d and all("số dòng L1 ≠ RI" in x for x in d), d


def test_A4_01_chi_lech_SIGMA_CO_L1_RI_con_gốc_khop_RI_do():
    """Gốc = RI (cùng khai Σ Có = 1) nhưng L1 có 3.500.000: chỉ vế `L1 ≠ RI` bắt (đột biến M02)."""
    rows = sach()
    dc = g.a1(rows)
    dc["bank"]["sigma"].update(co_ri="1", co_mong="1")
    kq = chay(rows, dc=dc)
    d = [b[kq["bat_thuong"]["cot"].index("chi_tiet")] for b in ma_cua(kq, "A4-01")]
    assert d == ["Σ Có L1 ≠ RI (lệch khác 0)"], d


def test_A4_01_ITL_lech_L1_do_khi_builder_sai_vi_phep_doc_lai_doc_lap_M03(monkeypatch):
    """Bộ dựng ITL (giả lập hỏng) đổi một ô `PS Có` ⇒ A4-01 phải bắt bằng phép ĐỌC LẠI lưới ITL, ⛔ tin builder."""
    goc = s4.dung_itl

    def hong(ctx, view):
        gia, ngu = goc(ctx, view)
        gia = [list(h) for h in gia]
        gia[0][s4.COT_ITL.index("PS Có")] = "999"
        return gia, ngu
    monkeypatch.setattr(s4, "dung_itl", hong)
    kq = chay(sach())
    d = [b[kq["bat_thuong"]["cot"].index("chi_tiet")] for b in ma_cua(kq, "A4-01")]
    assert d and any("L1 ≠ ITL_ADJUST" in x for x in d), d
    assert kq["itl_adjust"]["hang"] == []


def test_A4_01_theo_nhom_RI_lech_L1_do_co_ten_nhom():
    rows = sach()
    nhom = {f"R | TESTACC_1|VND|2026-09-01": {"n": 1, "no": "0", "co": "1000000"},
            f"R | TESTACC_1|VND|2026-09-02": {"n": 1, "no": "0", "co": "999"}}      # L1 có 2.500.000
    kq = chay(rows, dc=g.a1(rows, theo_nhom=nhom))
    d = ma_cua(kq, "A4-01")
    assert d and kq["dem"]["a4_01_nhom_ri"] == 2


def test_A4_01_trung_khoa_ghep_do():
    rows = sach()
    rows[1]["khoa_ghep"] = rows[0]["khoa_ghep"]
    assert ma_cua(chay(rows), "A4-01")


def test_A4_01_o_tien_khong_phai_so_do():
    rows = sach()
    rows[0][g.k("PS Có")] = "abc"
    kq = chay(rows)
    assert ma_cua(kq, "A4-01") and kq["itl_adjust"]["hang"] == []


# ───────────────────────────── A4-02 / A4-11 (V1 + V2) ─────────────────────────────
def op03():
    a, b = sach()
    b = dict(b)
    b[g.k("Số chứng từ")] = a[g.k("Số chứng từ")]                                      # CÙNG Reference number, HAI ID PMLine khác nhau
    return [a, b]


def test_A4_02_mot_ref_hai_ID_PMLine_la_bat_thuong():
    kq = chay(op03(), tu_ap=False)
    assert len(ma_cua(kq, "A4-02")) == 2


def test_A4_02_mot_ref_mot_PMLine_cho_nhieu_dong_bank_C_xanh():
    a, b = sach()
    b = dict(b, **{g.k(c): a[g.k(c)] for c in ("Số chứng từ", "ID PMSlip", "ID PMLine")})
    assert ma_cua(chay([a, b]), "A4-02") == []


def test_V1_mac_tu_ap_GO_GHEP_xoa_cot_PM_va_dua_hang_cho_A4_GO_GHEP():
    kq = chay(op03())
    assert kq["dem"]["v1_tu_ap"] == 2 and kq["ket"] == "DAT"
    assert tt(kq, "A4-02") == ["DA_SUA", "DA_SUA"]
    assert o_itl(kq, 0, "Budget Code (HDCode) | Classifying") == g.NEED and o_itl(kq, 0, "Budget Code (HDCode) | Final") == ""
    ly_do = {h[hd.COT_HANG_CHO.index("ly_do")] for h in kq["hang_cho_a4"]["hang"]}
    assert ly_do == {"A4_GO_GHEP"} and kq["hang_cho_a4"]["cot"] == list(hd.COT_HANG_CHO)
    assert {h[hd.COT_HANG_CHO.index("lam_boi")] for h in kq["hang_cho_a4"]["hang"]} == {"A4"}
    assert [s["phep"] for s in kq["sua"]] == ["GO_GHEP", "GO_GHEP"]


def test_V1_ghi_dung_mot_sua_moi_dong_va_khong_doi_L1_dau_vao_C03_chi_them():
    rows = op03()
    truoc = json.dumps(rows, sort_keys=True)
    kq = chay(rows)
    assert json.dumps(rows, sort_keys=True) == truoc                          # ⛔ sửa đầu vào
    assert all(s["vong"] == 1 and s["trang_thai"] == "DA_AP" for s in kq["sua"])


def test_V2_chi_chay_lai_tren_dong_vua_sua_va_khong_co_vong_3():
    kq = chay(op03())
    assert kq["dem"]["v2_dong_chay_lai"] == 2 and kq["dem"]["vong_toi_da"] == 2
    assert {s["vong"] for s in kq["sua"]} == {1}


def test_V2_con_loi_thi_vao_hang_cho_CHO_NGUOI_khong_vong_3():
    """AK = FALSE mà mô hình trả `DUA_HANG_CHO`: rút ô khỏi ITL nhưng cột `AK` của L1 vẫn FALSE ⇒ V2 vẫn thấy ⇒ trạng thái `HANG_CHO`."""
    rows = sach()
    rows[0]["AK"] = "FALSE"
    kq = chay(rows, ncc=GiaA4({"x1": {"phep": "DUA_HANG_CHO", "ly_do": "bia"}}), mo_hinh_a4="claude-opus-5-5", mo_hinh_lam=("claude-sonnet-5-5",))
    assert tt(kq, "A4-03") == ["HANG_CHO"]
    assert kq["dem"]["vong_toi_da"] == 2 and {s["vong"] for s in kq["sua"]} == {1}
    assert {h[hd.COT_HANG_CHO.index("ly_do")] for h in kq["hang_cho_a4"]["hang"]} == {"A4_DUA_HANG_CHO", "CHO_NGUOI"}   # rút ô + V2 vẫn lỗi


# ───────────────────────────── A4-03 · A4-04 · A4-05 · A4-06 ─────────────────────────────
def test_A4_03_AK_FALSE_la_bat_thuong_va_xanh_khi_TRUE():
    rows = sach()
    rows[1]["AK"] = "FALSE"
    assert len(ma_cua(chay(rows, tu_ap=False), "A4-03")) == 1
    assert ma_cua(chay(sach()), "A4-03") == []


def test_A4_03_thieu_cot_AK_la_DO_khong_do_duoc():
    rows = sach()
    for r in rows:
        r.pop("AK")
    kq = chay(rows)
    assert any("A4-03" in c for c in kq["chua_do"]) and kq["ket"] == "DO"


def test_A4_04_Manual_khac_Final_vi_Classifying_uu_tien_va_DOI_NHAN_cho_nguoi():
    kq = chay(sach(), lich_su=[{"khoa_ghep": g.khoa(1), "khoi": "hd", "loai": "manual", "gia_tri": "HD-TAY"}])
    d = ma_cua(kq, "A4-04")
    assert len(d) == 1 and tt(kq, "A4-04") == ["CHO_NGUOI"]
    assert [s["phep"] for s in kq["sua"]] == ["DOI_NHAN"] and kq["sua"][0]["trang_thai"] == "CHO_NGUOI"
    assert o_itl(kq, 0, "Budget Code (HDCode) | Manual input") == "HD-TAY" and o_itl(kq, 0, "Budget Code (HDCode) | Final") == "HD-A"


def test_A4_04_xanh_khi_Manual_trung_Classifying_hoac_Classifying_rong():
    kq = chay(sach(), lich_su=[{"khoa_ghep": g.khoa(1), "khoi": "hd", "loai": "manual", "gia_tri": "HD-A"},
                               {"khoa_ghep": g.khoa(1), "khoi": "id_payee", "loai": "manual", "gia_tri": "VD3"}])
    assert ma_cua(kq, "A4-04") == []
    assert o_itl(kq, 0, "Mã đối tác (ID Payee) | Final") == "VD3"


@pytest.mark.parametrize("khoi,mac_dinh", [("hd", "OGA | GAC - Other"), ("pay_type", "Thanh toán (Regular)"), ("cdt1", "SHQ2 | Headquarters2"),
                                           ("id_payee", "VD0"), ("invoice", "Nợ hoá đơn")])
def test_A4_05_Final_bang_mac_dinh_cu_tu_RULE_la_DO_roi_DUA_HANG_CHO(khoi, mac_dinh):
    rows = [g.dong_l1(1)]
    kq = chay(rows, k3=g.a3([g.de_xuat(1, khoi, mac_dinh)]))
    assert len(ma_cua(kq, "A4-05")) == 1 and tt(kq, "A4-05") == ["DA_SUA"]
    assert kq["ket"] == "DAT"                                                # đã đưa hàng chờ, V2 sạch
    assert [s["phep"] for s in kq["sua"]] == ["DUA_HANG_CHO"]
    from tests.agent.a4_gia import KHOI  # noqa: F401
    ten = {"hd": "Budget Code (HDCode)", "pay_type": "Loại giao dịch (Payment Type)", "cdt1": "Chủ dự toán (CDT1)",
           "id_payee": "Mã đối tác (ID Payee)", "invoice": "File đính kèm: Hóa đơn"}[khoi]
    assert o_itl(kq, 0, f"{ten} | Final") == "" and o_itl(kq, 0, f"{ten} | MID") == ""
    assert {h[hd.COT_HANG_CHO.index("ly_do")] for h in kq["hang_cho_a4"]["hang"]} == {"A4_DUA_HANG_CHO"}


def test_A4_05_gia_tri_mac_dinh_nam_trong_final_rule_mot_cho_duy_nhat():
    from fls.ledger.final_rule import MAC_DINH_THEO_KHOI
    assert s4.MAC_DINH is MAC_DINH_THEO_KHOI


def test_A4_05_Final_bang_mac_dinh_nhung_nguon_RI_chi_dem_khong_do():
    rows = [g.ghep_pm(g.dong_l1(1), pay="Thanh toán (Regular)")]
    kq = chay(rows)
    assert ma_cua(kq, "A4-05") == [] and kq["dem"]["a4_05_mac_dinh_tu_nguon_that"] == 1 and kq["ket"] == "DAT"


def test_A4_05_manual_Input_here_sinh_mac_dinh_nguon_NGUOI_do_chuyen_DOI_NHAN():
    kq = chay([g.dong_l1(1)], lich_su=[{"khoa_ghep": g.khoa(1), "khoi": "hd", "loai": "manual", "gia_tri": "Input here"}])
    assert len(ma_cua(kq, "A4-05")) == 1 and tt(kq, "A4-05") == ["CHO_NGUOI"] and kq["ket"] == "DO"


def test_A4_06_ma_PM_trong_dien_giai_mau_thuan_dong_da_ghep():
    rows = sach()
    rows[0][g.k("Diễn giải")] = "tra tien lenh PM00099 dot 1"                     # ghép PM00001 mà diễn giải nói PM00099
    kq = chay(rows, tu_ap=False)
    d = ma_cua(kq, "A4-06")
    assert len(d) == 1 and all("PM00099" not in str(c) for c in d[0])          # ⛔ chép Diễn giải vào danh sách


def test_A4_06_xanh_khi_dien_giai_nhac_dung_PM_hoac_khong_nhac():
    rows = sach()
    rows[0][g.k("Diễn giải")] = "tra tien lenh PM00001"
    assert ma_cua(chay(rows), "A4-06") == []


def test_A4_06_dong_chua_ghep_ma_PM_trong_dien_giai_khong_phai_mau_thuan():
    rows = [g.dong_l1(1, **{"Diễn giải": "lenh PM00077"})]
    assert ma_cua(chay(rows), "A4-06") == []


# ───────────────────────────── A4-07 CCR ─────────────────────────────
def test_A4_07_ccr_theo_Ma_TK_cot_ngay_va_Treasury_DIF_chua_do_duoc():
    rows = [g.dong_l1(1, ngay="2026-09-01", no="0", co="100", ma_tk="AAA"), g.dong_l1(2, ngay="2026-09-01", no="40", co="0", ma_tk="AAA"),
            g.dong_l1(3, ngay="2026-09-03", no="7", co="0", ma_tk="BBB")]
    kq = chay(rows, dc=g.a1(rows))
    cot, hang = kq["ccr"]["cot"], kq["ccr"]["hang"]
    assert cot[:6] == ["Entity", "Bank", "Currency", "Mã TK sổ", "Account type", "Dòng"] and len(cot) == 6 + 30
    assert cot[6] == "1-Sep-26" and cot[-1] == "30-Sep-26"
    tk = {h[3] for h in hang}
    assert tk == {"AAA", "BBB"}                                              # theo `Mã TK`, ⛔ theo Source
    aaa = {h[5]: h for h in hang if h[3] == "AAA"}
    assert aaa["Accounting — PS Nợ trong ngày"][6] == "40" and aaa["Accounting — PS Có trong ngày"][6] == "100"
    assert aaa["Accounting — Ròng trong ngày (Nợ − Có)"][6] == "-60"
    assert aaa["Accounting — Lũy kế biến động từ đầu kỳ"][6] == "-60" and aaa["Accounting — Lũy kế biến động từ đầu kỳ"][8] == "-60"
    for dong in ("EBT — số dư cuối ngày (Treasury)", "DIF = Treasury − Accounting", "EBA — số dư cuối ngày (Accounting)"):
        assert set(aaa[dong][6:]) == {"chưa đo được"}                         # D8: ⛔ 0, ⛔ trống
    assert kq["dem"]["ccr_ma_tk"] == 2 and kq["dem"]["ccr_dong"] == len(hang)


def test_A4_07_dong_khong_co_Ma_TK_la_bat_thuong_va_ra_khoi_ccr():
    rows = [g.dong_l1(1, ma_tk="AAA"), g.dong_l1(2, ma_tk="")]
    kq = chay(rows, dc=g.a1(rows))
    assert len(ma_cua(kq, "A4-07")) == 1 and {h[3] for h in kq["ccr"]["hang"]} == {"AAA"}


def test_A4_07_dong_ngoai_ky_la_bat_thuong():
    rows = [g.dong_l1(1, ngay="2026-10-01"), g.dong_l1(2)]
    kq = chay(rows, dc=g.a1(rows))
    assert len(ma_cua(kq, "A4-07")) == 1


# ───────────────────────────── A4-08 · A4-09 · A4-10 · A4-13 · A4-14 · A4-15 ─────────────────────────────
def plt_hang(n, khoa_b="VD7-202609-No1", payee="VD7", **them):
    d = {"khoa_ghep": g.khoa(n), "Khoá B": khoa_b, "Nhóm": "GI", "Mã đối tác (ID Payee)": payee, "co_lech_payee": "FALSE"}
    d.update(them)
    return d


def pb(payee, ym, cdt1, pe, pm, chia_pe, chia_pm):
    return {"Mã đối tác (ID Payee)": payee, "yyyymm": ym, "cdt1": cdt1, "pe": pe, "pm": pm, "chia_pe": chia_pe, "chia_pm": chia_pm}


def test_A4_08_tong_phan_bo_PLT_bang_PE_PM_tung_vendor_thang_xanh_va_do():
    rows = [g.dong_l1(1, Y="VD7"), g.dong_l1(2, Y="VD7")]
    plt = [plt_hang(1), plt_hang(2, "VD7-202609-No2")]
    ok = [pb("VD7", "202609", "C1", "300", "500", "100", "200"), pb("VD7", "202609", "C2", "300", "500", "200", "300")]
    assert ma_cua(chay(rows, k2=g.a2(rows, plt=plt, plt_phan_bo=ok)), "A4-08") == []
    xau = [ok[0], dict(ok[1], chia_pm="301")]
    kq = chay(rows, k2=g.a2(rows, plt=plt, plt_phan_bo=xau))
    assert len(ma_cua(kq, "A4-08")) == 1 and kq["ket"] == "DO"
    assert kq["dem"]["a4_08_vendor_thang"] == 1


def test_A4_08_dung_dung_sai_1e6_khong_hon():
    rows = [g.dong_l1(1, Y="VD7")]
    p = lambda d: g.a2(rows, plt=[plt_hang(1)], plt_phan_bo=[pb("VD7", "202609", "C1", "1", "1", "1", d)])      # noqa: E731
    assert ma_cua(chay(rows, k2=p("1.0000009")), "A4-08") == []
    assert ma_cua(chay(rows, k2=p("1.000002")), "A4-08")


def test_A4_08_pe_khong_nhat_quan_giua_cac_hang_cung_vendor_thang_do():
    rows = [g.dong_l1(1, Y="VD7")]
    kq = chay(rows, k2=g.a2(rows, plt=[plt_hang(1)], plt_phan_bo=[pb("VD7", "202609", "C1", "1", "1", "1", "1"), pb("VD7", "202609", "C2", "2", "1", "0", "0")]))
    assert len(ma_cua(kq, "A4-08")) == 1


def test_A4_08_co_hang_PLT_ma_plt_phan_bo_rong_la_DO_khong_do_duoc():
    rows = [g.dong_l1(1, Y="VD7")]
    kq = chay(rows, k2=g.a2(rows, plt=[plt_hang(1)]))
    assert kq["ket"] == "DO" and any("A4-08" in c for c in kq["chua_do"])


def test_A4_08_plt_phan_bo_thieu_cot_la_DO_khong_do_duoc():
    rows = [g.dong_l1(1, Y="VD7")]
    kq = chay(rows, k2=g.a2(rows, plt=[plt_hang(1)], plt_phan_bo=[{"cdt1": "C1"}]))
    assert kq["ket"] == "DO" and any("A4-08" in c for c in kq["chua_do"])


def test_A4_08_khong_co_PLT_la_khong_ap_dung_in_ro_khong_phai_xanh_ngam():
    kq = chay(sach())
    assert kq["dem"]["a4_08_vendor_thang"] == 0 and kq["trang_thai_phep"]["A4-08"] == "KHONG_AP_DUNG"


def test_cot_phan_bo_PLT_dung_hop_dong():
    assert set(pb("a", "b", "c", "1", "1", "1", "1")) == set(hd.COT_PLT_PHAN_BO)


TC = {"ven": {"VD1": ["thường"], "VD7": ["thường", "VD341"]}, "cdt1": {"C1", "C2"}, "cach_tinh": {"Max", "VD341", "VD428", "VD444", "VD62", "thường"}, "hd_can_phan_bo": {"HD-API": "Method-X", "HD-BUT": ""}}


def _chi_tiet_09(kq):
    return " | ".join(b[kq["bat_thuong"]["cot"].index("chi_tiet")] for b in ma_cua(kq, "A4-09"))


def test_A4_09_vendor_cdt1_ngoai_danh_muc_la_loi_CAU_HINH_co_ten_khong_tu_sua_va_ket_DO_R1_02():
    """R1-02: A4-09 là lỗi CẤU HÌNH — `DUA_HANG_CHO` dòng L1 ⛔ xoá được nó; sau V2 vẫn ĐỎ, ⛔ `ket = DAT`, ⛔ xoá ô Final."""
    rows = [g.ghep_pm(g.dong_l1(1), cdt1="C9"), g.dong_l1(2)]
    kq = chay(rows, k3=g.a3([g.de_xuat(2, "id_payee", "VD404")]), tham_chieu=TC)
    assert "cdt1" in _chi_tiet_09(kq) and "vendor" in _chi_tiet_09(kq) and kq["ket"] == "DO"
    assert tt(kq, "A4-09") == ["CHI_BAO", "CHI_BAO"] and kq["sua"] == [] and kq["hang_cho_a4"]["hang"] == []
    assert o_itl(kq, 0, "Chủ dự toán (CDT1) | Final") == "C9" and o_itl(kq, 1, "Mã đối tác (ID Payee) | Final") == "VD404"      # ô ⛔ bị xoá


def test_A4_09_a_vendor_cua_dong_PLT_ngoai_IX_VEN_la_DO_co_ten():
    rows = [g.dong_l1(1, Y="VD7")]
    kq = chay(rows, k2=g.a2(rows, plt=[plt_hang(1, payee="VD404")]), tham_chieu=TC)
    assert "PLT: vendor" in _chi_tiet_09(kq) and kq["ket"] == "DO" and kq["dem"]["a4_09_plt_dong"] == 1
    assert ma_cua(chay(rows, k2=g.a2(rows, plt=[plt_hang(1, payee="VD7")]), tham_chieu=TC), "A4-09") == []


def test_A4_09_b_cach_tinh_cua_dong_IX_VEN_ngoai_tap_la_DO_co_ten_va_tra_theo_vendor():
    rows = [g.dong_l1(1)]
    tc = {**TC, "ven": {"VD1": ["thường"], "VD7": ["CACH-LA"]}}
    kq = chay(rows, tham_chieu=tc)
    assert "IX.VEN: vendor" in _chi_tiet_09(kq) and "cach_tinh" in _chi_tiet_09(kq) and kq["ket"] == "DO"
    assert kq["dem"]["a4_09_ven_dong"] == 2                                        # mẫu số: số (vendor, cach_tinh) ĐÃ đo (Đ3)
    assert ma_cua(chay(rows, tham_chieu=TC), "A4-09") == [] and chay(rows, tham_chieu=TC)["dem"]["a4_09_ven_dong"] == 3


def test_A4_09_b_cdt1_cua_dong_IX_VEN_ngoai_danh_sach_CDT1_la_DO():
    rows = [g.dong_l1(1)]
    kq = chay(rows, tham_chieu={**TC, "ven_cdt1": {"VD1": ["C9"]}})
    assert "IX.VEN: vendor" in _chi_tiet_09(kq) and "cdt1" in _chi_tiet_09(kq) and kq["ket"] == "DO"


def test_A4_09_ven_khong_phai_anh_xa_vendor_cach_tinh_la_chua_do_khong_xanh_ngam():
    rows = [g.dong_l1(1)]
    kq = chay(rows, tham_chieu={**TC, "ven": {"VD1", "VD7"}})
    assert kq["ket"] == "DO" and any("A4-09" in c for c in kq["chua_do"])
    kq = chay(rows, tham_chieu={**TC, "ven": {}})
    assert kq["ket"] == "DO" and any("A4-09" in c for c in kq["chua_do"])           # IX.VEN rỗng ⇒ mẫu số 0


def test_A4_09_khong_doc_cot_cach_tinh_o_hang_PLT():
    rows = [g.dong_l1(1, Y="VD7")]
    kq = chay(rows, k2=g.a2(rows, plt=[plt_hang(1, cach_tinh="la-hoac")]), tham_chieu=TC)
    assert ma_cua(kq, "A4-09") == []                                                # `cach_tinh` ⛔ phải cột PLT (hợp đồng ⛔ khai)


def test_A4_09_xanh_khi_trong_danh_muc_va_DO_chua_do_duoc_khi_thieu_danh_muc():
    rows = [g.ghep_pm(g.dong_l1(1), cdt1="C1")]
    assert ma_cua(chay(rows, tham_chieu=TC), "A4-09") == []
    kq = chay(rows, tham_chieu=None)
    assert kq["ket"] == "DO" and any("A4-09" in c for c in kq["chua_do"])


def test_A4_10_Sigma_H1000_khac_tien_bank_qua_1000_VND_la_co():
    rows = [g.dong_l1(1, co="5000000", no="0")]
    h = lambda t: [{"khoa_ghep": g.khoa(100), "Số chứng từ": "TEST-1", "Kỳ lương": "2026-09", "Loại sổ": "NIS_INT_COM",   # noqa: E731
                    "Budget Code (HDCode)": "HD-X", "Chủ dự toán (CDT1)": "C1", "LE": "LE1", "PS Nợ": t, "PS Có": "0"}]
    assert ma_cua(chay(rows, k2=g.a2(rows, h1000=h("5000900"))), "A4-10") == []                 # lệch 900 ≤ 1.000
    kq = chay(rows, k2=g.a2(rows, h1000=h("5001001")))
    assert len(ma_cua(kq, "A4-10")) == 1 and kq["ket"] == "DAT"                                 # cờ, ⛔ ĐỎ


def test_A4_10_H1000_so_CT_khong_co_o_bank_la_co():
    rows = [g.dong_l1(1)]
    h = [{"khoa_ghep": g.khoa(100), "Số chứng từ": "TEST-77", "Kỳ lương": "2026-09", "Loại sổ": "PIT", "Budget Code (HDCode)": "x",
          "Chủ dự toán (CDT1)": "C1", "LE": "LE1", "PS Nợ": "5", "PS Có": "0"}]
    assert len(ma_cua(chay(rows, k2=g.a2(rows, h1000=h)), "A4-10")) == 1


def test_A4_13_ITL_ID_PLT_tro_dong_GL_cung_vendor_thang():
    rows = [g.dong_l1(1, **{"Mã đối tác (ID Payee)": "VD7", cot_ab: "202609"}) for cot_ab in [s4.cot_l1("AB")]]
    cap = dict(cdt1="C1", chia_pe="1", chia_pm="1", pe="1", pm="1")
    assert ma_cua(chay(rows, k2=g.a2(rows, plt=[plt_hang(1, **cap)])), "A4-13") == []
    assert ma_cua(chay(rows, k2=g.a2(rows, plt=[plt_hang(1, payee="VD8", **cap)])), "A4-13")                 # vendor lệch
    assert ma_cua(chay(rows, k2=g.a2(rows, plt=[plt_hang(1, "VD7-202608-No1", **cap)])), "A4-13")            # tháng lệch
    assert ma_cua(chay(rows, k2=g.a2(rows, plt=[plt_hang(999, **cap)])), "A4-13")                           # dòng GL ⛔ có


def test_A4_14_thang_luong_nap_hai_lan_la_co_khac_AS_IS_co_ten():
    r = {"khoa_ghep": g.khoa(100), "Số chứng từ": "TEST-1", "Kỳ lương": "2025-06", "Loại sổ": "PIT", "Budget Code (HDCode)": "x",
         "Chủ dự toán (CDT1)": "C1", "LE": "LE1", "PS Nợ": "5", "PS Có": "0"}
    rows = [g.dong_l1(1, co="5")]
    kq = chay(rows, k2=g.a2(rows, h1000=[r, dict(r, khoa_ghep=g.khoa(101))]))
    d = ma_cua(kq, "A4-14")
    assert len(d) == 1 and "PIT" in d[0][kq["bat_thuong"]["cot"].index("chi_tiet")] and kq["ket"] == "DAT"
    assert ma_cua(chay(rows, k2=g.a2(rows, h1000=[r])), "A4-14") == []


def test_A4_15_HD_can_phan_bo_ma_thieu_Method_la_co():
    rows = [g.ghep_pm(g.dong_l1(1), hd="HD-API"), g.ghep_pm(g.dong_l1(2), hd="HD-BUT", slip="PM2", line="PM2-1"), g.ghep_pm(g.dong_l1(3), hd="HD-KHAC", slip="PM3", line="PM3-1")]
    kq = chay(rows, tham_chieu={**TC, "cdt1": {"C1"}})
    d = ma_cua(kq, "A4-15")
    assert len(d) == 1 and kq["ket"] == "DAT"


# ───────────────────────────── A4-11 mô hình ─────────────────────────────
class GiaA4:
    ten = "gia-a4"

    def __init__(self, tra: dict | None = None, loi: bool = False):
        self.tra, self.goi_ds, self.loi = tra or {}, [], loi

    def goi(self, yc: dict) -> dict:
        self.goi_ds.append(yc)
        if self.loi:
            raise RuntimeError("bia: nhà cung cấp lỗi")
        nd = json.loads(yc["messages"][-1]["content"])
        ra = {m["id"]: self.tra.get(m["id"], {"phep": m["goi_y_ma"], "ly_do": "bia"}) for m in nd["bat_thuong"]}
        return {"stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(ra)}]}


def test_A4_11_mo_hinh_A4_trung_mo_hinh_agent_lam_bi_tu_choi():
    with pytest.raises(s4.LoiA4, match="hai mô hình"):
        chay(op03(), ncc=GiaA4(), mo_hinh_a4="claude-sonnet-5-5", mo_hinh_lam=("claude-opus-5-5", "claude-sonnet-5-5"))
    with pytest.raises(s4.LoiA4, match="mô hình"):
        chay(op03(), ncc=GiaA4())                                                 # có ncc mà ⛔ khai mô hình


def test_A4_11_mo_hinh_khac_duoc_goi_va_phep_hop_le_duoc_ap():
    ncc = GiaA4()
    kq = chay(op03(), ncc=ncc, mo_hinh_a4="claude-opus-5-5", mo_hinh_lam=("claude-sonnet-5-5",))
    assert ncc.goi_ds and ncc.goi_ds[0]["model"] == "claude-opus-5-5"
    assert kq["dem"]["a4_goi_mo_hinh"] == 1 and {s["nguon_de_xuat"] for s in kq["sua"]} == {"MODEL"}
    assert kq["ket"] == "DAT"


def test_A4_11_mo_hinh_ket_tien_so_TK_dien_giai_KHONG_roi_may():
    rows = op03()
    ncc = GiaA4()
    chay(rows, ncc=ncc, mo_hinh_a4="claude-opus-5-5", mo_hinh_lam=("claude-sonnet-5-5",))
    goi = json.dumps(ncc.goi_ds, ensure_ascii=False)
    for cam in ("DG-bia", "TEST-", "TESTACC", "1000000", "2500000", "R | "):
        assert cam not in goi, cam


def test_A4_11_mo_hinh_tra_phep_la_hoac_ngoai_danh_sach_thi_dung_phep_cua_ma():
    kq = chay(op03(), ncc=GiaA4({"x1": {"phep": "XOA_HET", "ly_do": "bia"}, "x2": {"phep": "DOI_NHAN", "ly_do": "bia"}}),
              mo_hinh_a4="claude-opus-5-5", mo_hinh_lam=("claude-sonnet-5-5",))
    ph = {s["khoa_ghep"]: s for s in kq["sua"]}
    assert ph[g.khoa(1)]["phep"] == "GO_GHEP" and ph[g.khoa(1)]["nguon_de_xuat"] == "MA"          # phép lạ ⇒ mã
    assert ph[g.khoa(2)]["phep"] == "GO_GHEP"                                                    # DOI_NHAN ⛔ hợp lệ cho dòng ghép sai ⇒ mã


def test_A4_11_DOI_NHAN_cua_mo_hinh_chi_la_de_xuat_cho_nguoi_khong_tu_ap():
    rows = [g.dong_l1(1)]
    kq = chay(rows, k3=g.a3([g.de_xuat(1, "hd", "OGA | GAC - Other")]), ncc=GiaA4({"x1": {"phep": "DOI_NHAN", "ly_do": "bia"}}),
              mo_hinh_a4="claude-opus-5-5", mo_hinh_lam=("claude-sonnet-5-5",))
    assert [s["phep"] for s in kq["sua"]] == ["DOI_NHAN"] and tt(kq, "A4-05") == ["CHO_NGUOI"]
    assert o_itl(kq, 0, "Budget Code (HDCode) | Final") == "OGA | GAC - Other"                  # ⛔ tự đổi nhãn


def test_A4_11_nha_cung_cap_loi_thi_van_ap_phep_cua_ma_nhung_ket_DO_chua_do():
    kq = chay(op03(), ncc=GiaA4(loi=True), mo_hinh_a4="claude-opus-5-5", mo_hinh_lam=("claude-sonnet-5-5",))
    assert {s["nguon_de_xuat"] for s in kq["sua"]} == {"MA"} and kq["ket"] == "DO"
    assert any("A4-11" in c for c in kq["chua_do"])


# ───────────────────────────── A4-12 HD1 ─────────────────────────────
def dap(n, ky="2026-09", **final):
    return {"khoa_ghep": g.khoa(n), "ky": ky, "final": {k: final.get(k) for k in g.KHOI}}


def test_A4_12_hd1_phan_tram_o_Final_7_khoi_khop():
    rows = [g.ghep_pm(g.dong_l1(1), hd="H1", cdt1="C1", pay="P"), g.ghep_pm(g.dong_l1(2), hd="H2", cdt1="C1", pay="P", slip="PM2", line="PM2-1")]
    da = [dap(1, hd="H1", cdt1="C1", pay_type="P", id_payee="VD1"), dap(2, hd="HX", cdt1="C1", pay_type="P")]
    kq = chay(rows, dap_an_hd1=da)
    h = {r[0]: r for r in kq["hd1"]["hang"]}
    cot = kq["hd1"]["cot"]
    assert h["hd"][cot.index("so_o")] == "2" and h["hd"][cot.index("khop")] == "1" and h["hd"][cot.index("ty_le")] == "50.00"
    assert h["id_payee"][cot.index("trong")] == "1"                                              # đáp án có, ta để trống
    assert h["TONG"][cot.index("so_o")] == "7" and h["TONG"][cot.index("khop")] == "5"
    assert kq["hd1"]["tom_tat"]["mau_so"] == 7


def test_A4_12_o_khac_AS_IS_co_ten_khong_tinh_truot_va_in_rieng():
    rows = [g.ghep_pm(g.dong_l1(1), hd="H1", cdt1="C1", pay="P")]
    kq = chay(rows, dap_an_hd1=[dap(1, hd="KHAC", cdt1="C1", pay_type="P")], khac_as_is={"A2-04_PAYEE_PI": [g.khoa(1)]})
    h = {r[0]: r for r in kq["hd1"]["hang"]}
    c = kq["hd1"]["cot"]
    assert h["TONG"][c.index("khac_as_is")] == "3" and h["TONG"][c.index("so_o")] == "0"
    assert kq["hd1"]["tom_tat"]["khac_as_is"] == {"A2-04_PAYEE_PI": 3}


def test_A4_12_khoa_ghep_trung_nhieu_lan_ghep_theo_thu_tu_va_hau_to_n():
    rows = [g.ghep_pm(g.dong_l1(1), hd="H1"), g.ghep_pm(g.dong_l1(2), hd="H2", slip="PM2", line="PM2-1")]
    rows[0]["khoa_ghep"], rows[1]["khoa_ghep"] = g.khoa(5), g.khoa(5) + "#2"
    da = [dap(5, hd="H1"), dap(5, hd="H2")]
    kq = chay(rows, dap_an_hd1=da)
    c = kq["hd1"]["cot"]
    h = {r[0]: r for r in kq["hd1"]["hang"]}
    assert h["hd"][c.index("khop")] == "2"


def test_A4_12_khong_dap_an_la_khong_ap_dung_dap_an_nhung_0_dong_ghep_la_DO_D3():
    kq = chay(sach())
    assert kq["trang_thai_phep"]["A4-12"] == "KHONG_AP_DUNG" and kq["hd1"]["hang"] == []
    kq = chay(sach(), dap_an_hd1=[dap(999, hd="H1")])
    assert kq["ket"] == "DO" and any("A4-12" in c for c in kq["chua_do"])


def test_A4_12_loc_dap_an_theo_ky():
    rows = [g.ghep_pm(g.dong_l1(1), hd="H1")]
    kq = chay(rows, dap_an_hd1=[dap(1, ky="2026-08", hd="SAI"), dap(1, hd="H1")])
    h = {r[0]: r for r in kq["hd1"]["hang"]}
    assert h["hd"][kq["hd1"]["cot"].index("khop")] == "1"


def test_A4_12_hd1_khong_vao_mo_hinh():
    ncc = GiaA4()
    chay(op03(), ncc=ncc, mo_hinh_a4="claude-opus-5-5", mo_hinh_lam=("claude-sonnet-5-5",), dap_an_hd1=[dap(1, hd="BI-MAT-DAP-AN")])
    assert "BI-MAT-DAP-AN" not in json.dumps(ncc.goi_ds)


# ───────────────────────────── riêng tư · tầng · báo cáo ─────────────────────────────
def test_bat_thuong_va_bao_cao_khong_chep_dien_giai_so_CT_Source():
    rows = op03()
    rows[0][g.k("Diễn giải")] = "DG-bia-1 PM00099"
    kq = chay(rows, tu_ap=False)
    van = json.dumps(kq["bat_thuong"], ensure_ascii=False) + kq["bao_cao"]
    for cam in ("DG-bia", "TEST", "R | "):                                   # `TEST` bắt cả dạng chuẩn hoá của Số CT (`canon_ref`)
        assert cam not in van, cam


def test_bao_cao_la_so_dem_khong_chua_gia_tri_tien():
    kq = chay(sach())
    assert "1000000" not in kq["bao_cao"] and "2500000" not in kq["bao_cao"]
    for m in ("A4-01", "A4-12", "KẾT"):
        assert m in kq["bao_cao"]


def test_hang_cho_a4_chi_dung_ly_do_trong_hop_dong():
    kq = chay(op03())
    for h in kq["hang_cho_a4"]["hang"]:
        assert h[hd.COT_HANG_CHO.index("ly_do")] in hd.LY_DO_HANG_CHO and h[hd.COT_HANG_CHO.index("khoi")] in hd.KHOI_4A


def test_tang_a4_soat_KHONG_biet_kho_tuyen_web():
    import ast
    from pathlib import Path
    van = Path(s4.__file__).read_text(encoding="utf-8")
    nhap = {n.module for n in ast.walk(ast.parse(van)) if isinstance(n, ast.ImportFrom) and n.module} | \
           {a.name for n in ast.walk(ast.parse(van)) if isinstance(n, ast.Import) for a in n.names}
    assert not [m for m in nhap if any(m == c or m.startswith(c + ".") for c in CHAM)]


def test_pin_khuon_ITL_va_nhan_ngay_trung_tools_ri_thang_hai_nguon_D2():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(s4.__file__).resolve().parents[2] / "tools"))
    import ri_thang as rt
    assert s4.ITL_A_R == rt.ITL_A_R and s4.TEN_KHOI == rt.TEN_KHOI and s4.KHOI == rt.KHOI
    assert tuple(t for _, t in rt.KHUON_ITL_DO) == tuple(s4.COT_ITL)
    import datetime as dt
    assert s4.nhan_ngay(dt.date(2026, 9, 7)) == rt.nhan_ngay_ccr(dt.date(2026, 9, 7))
    assert s4.CCR_CHUA_DO == rt.CCR_CHUA_DO
    assert s4.CCR_DONG_ACCOUNTING == rt.CCR_DONG_ACCOUNTING
    assert s4.CCR_DONG_TRONG == rt.CCR_DONG_TRONG


# ───────────────────────────── hợp đồng c13c841 / 5a7bd0d: khoá chữ cái · nhãn khác AS-IS · HD1 trên bản đã xuất ─────────────────────────────
def test_hd1_tinh_tren_ban_DA_XUAT_sau_V2_khong_tren_ban_V1():
    """Dòng bị gỡ ghép ở V1 ⇒ Final trống ở ITL xuất ⇒ HD1 phải đếm `trong`, ⛔ `khop` theo bản V1 (đột biến: HD1 đọc `view` thay `view2`)."""
    kq = chay(op03(), dap_an_hd1=[dap(1, hd="HD-A")])
    h = {r[0]: r for r in kq["hd1"]["hang"]}
    c = kq["hd1"]["cot"]
    assert h["hd"][c.index("khop")] == "0" and h["hd"][c.index("trong")] == "1"
    assert o_itl(kq, 0, "Budget Code (HDCode) | Final") == ""                      # đúng cái đã xuất


def test_L1_khoa_theo_ten_khong_con_duoc_doc_AK_thieu_la_chua_do():
    rows = [{("MID I DoubleCheck LE" if k == "AK" else k): v for k, v in r.items()} for r in sach()]
    kq = chay(rows, dc=g.a1(sach()))
    assert kq["ket"] == "DO" and any("A4-03" in c for c in kq["chua_do"])         # khoá TÊN ⇒ ⛔ đọc được cột AK


def test_cot_l1_chi_nhan_chu_cai_canon():
    assert s4.cot_l1("AK") == "AK" and s4.cot_l1("A") == "A"
    with pytest.raises(s4.LoiA4):
        s4.cot_l1("Ngày chứng từ")
    assert s4.CHU_KHOI is hd.COT_KHOI_L1


def test_khac_as_is_nhan_la_ngoai_MA_KHAC_AS_IS_la_DO():
    rows = [g.ghep_pm(g.dong_l1(1), hd="H1")]
    kq = chay(rows, dap_an_hd1=[dap(1, hd="H1")], khac_as_is={"A2-99_BIA": [g.khoa(1)]})
    assert kq["ket"] == "DO" and any("MA_KHAC_AS_IS" in c for c in kq["chua_do"])


def test_hang_cho_B_NHIEU_HD_thanh_nhan_A2_03_va_ten_nam_trong_MA_KHAC_AS_IS():
    rows = [g.ghep_pm(g.dong_l1(1), hd="H1")]
    kq = chay(rows, dap_an_hd1=[dap(1, hd="KHAC")], k2=g.a2(rows, hang_cho=[{"khoa_ghep": g.khoa(1), "khoi": "hd", "ly_do": "B_NHIEU_HD", "chi_tiet": "", "lam_boi": "A2"}]))
    assert kq["hd1"]["tom_tat"]["khac_as_is"] == {"A2-03_B_NHIEU_HD": 1} and "A2-03_B_NHIEU_HD" in hd.MA_KHAC_AS_IS


def test_o_nguon_PLT_thanh_nhan_A2_08_PLT_N():
    rows = [g.ghep_pm(g.dong_l1(1), hd="H1")]
    nguon = [{"khoa_ghep": g.khoa(1), "S": "PLT"}]
    kq = chay(rows, dap_an_hd1=[dap(1, hd="KHAC", cdt1="C1")], k2=g.a2(rows, nguon=nguon))
    assert kq["hd1"]["tom_tat"]["khac_as_is"] == {"A2-08_PLT_N": 1}


def test_A4_14_gan_nhan_A4_14_LUONG_HAI_LAN_cho_dong_H1000_lap_vao_HD1():
    r = {"khoa_ghep": g.khoa(1), "Số chứng từ": "TEST-1", "Kỳ lương": "2025-06", "Loại sổ": "PIT", "Budget Code (HDCode)": "x",
         "Chủ dự toán (CDT1)": "C1", "LE": "LE1", "PS Nợ": "5", "PS Có": "0"}
    rows = [g.ghep_pm(g.dong_l1(1, co="5"), hd="H1")]
    kq = chay(rows, dap_an_hd1=[dap(1, hd="KHAC", cdt1="C1")], k2=g.a2(rows, h1000=[r, dict(r)]))
    assert kq["hd1"]["tom_tat"]["khac_as_is"] == {"A4-14_LUONG_HAI_LAN": 2}


def test_R_A2_PM_H1000_LECH_HD_CDT1_tu_PM_khac_nhan_H1000_cung_So_CT_chi_liet_ke_PM_thang():
    rows = [g.ghep_pm(g.dong_l1(1, co="5"), hd="HD-PM", cdt1="C1")]
    h = lambda hdc, cdt: [{"khoa_ghep": g.khoa(100), "Số chứng từ": "TEST-1", "Kỳ lương": "2026-09", "Loại sổ": "PIT", "Budget Code (HDCode)": hdc,   # noqa: E731
                           "Chủ dự toán (CDT1)": cdt, "LE": "LE1", "PS Nợ": "5", "PS Có": "0"}]
    kq = chay(rows, k2=g.a2(rows, h1000=h("HD-H1000", "C2")))
    d = [b[kq["bat_thuong"]["cot"].index("chi_tiet")] for b in ma_cua(kq, "A4-10")]
    assert len(d) == 2 and all("R-A2-PM-H1000-LECH" in x for x in d) and kq["ket"] == "DAT"       # cờ, ⛔ ĐỎ, ⛔ sửa
    assert o_itl(kq, 0, "Budget Code (HDCode) | Final") == "HD-PM"                                   # PM thắng
    assert "R-A2-PM-H1000-LECH" in hd.LUAT_4A
    assert ma_cua(chay(rows, k2=g.a2(rows, h1000=h("HD-PM", "C1"))), "A4-10") == []
    assert ma_cua(chay(rows, k2=g.a2(rows, h1000=h("", ""))), "A4-10") == []                        # H1000 ⛔ có nhãn ⇒ ⛔ so


def test_o_nguon_H1000_thanh_nhan_A2_07_H1000_va_ten_nam_trong_MA_KHAC_AS_IS():
    rows = [g.ghep_pm(g.dong_l1(1), hd="H1")]
    kq = chay(rows, dap_an_hd1=[dap(1, hd="KHAC", cdt1="C1")], k2=g.a2(rows, nguon=[{"khoa_ghep": g.khoa(1), "S": "H1000"}]))
    assert kq["hd1"]["tom_tat"]["khac_as_is"] == {"A2-07_H1000": 1} and "A2-07_H1000" in hd.MA_KHAC_AS_IS


def test_o_L1_la_o_loi_N_A_thanh_Need_to_manual_input_iferror():
    rows = [g.ghep_pm(g.dong_l1(1), hd="#N/A (Did not find value)")]
    kq = chay(rows)
    assert o_itl(kq, 0, "Budget Code (HDCode) | Classifying") == g.NEED and o_itl(kq, 0, "Budget Code (HDCode) | Final") == ""


def test_BAT_THUONG_ghi_nguon_de_xuat_va_ly_do_cua_mo_hinh_R1_04():
    kq = chay(op03(), ncc=GiaA4({"x1": {"phep": "GO_GHEP", "ly_do": "ly-do-mo-hinh-bia"}}), mo_hinh_a4="claude-opus-5-5", mo_hinh_lam=("claude-sonnet-5-5",))
    cot = kq["bat_thuong"]["cot"]
    assert cot[-2:] == ["nguon_de_xuat", "ly_do_de_xuat"] and list(cot) == list(s4.COT_BAT_THUONG)
    hang = {h[cot.index("khoa_ghep")]: h for h in ma_cua(kq, "A4-02")}
    assert hang[g.khoa(1)][cot.index("nguon_de_xuat")] == "MODEL" and hang[g.khoa(1)][cot.index("ly_do_de_xuat")] == "ly-do-mo-hinh-bia"
    assert hang[g.khoa(2)][cot.index("nguon_de_xuat")] == "MODEL"
    kq0 = chay(op03())
    assert {h[cot.index("nguon_de_xuat")] for h in ma_cua(kq0, "A4-02")} == {"MA"}


# ───────────────────────────── A2-02_AS_IS_TRUOT (hợp đồng fb8ca96 + R2-05 BẮT BUỘC SỬA): hình A bởi ENGINE ∧ AS-IS #N/A ∧ AS-IS ⛔ có ID PMLine ─────────────────────────────
def dap_cls(n, cls_khoi=("hd", "pay_type", "cdt1"), **final):
    d = dap(n, **final)
    d["classifying"] = {k: (g.NEED if k in cls_khoi else None) for k in g.KHOI}
    return d


def pm_idx(*cap):
    """Chỉ mục dòng PM (`COT_PM_CHI_MUC`): mỗi phần tử (ID PMLine, Reference number)."""
    return [{"ID PMLine": ln, "Reference number": ref, "Tổng số tiền thanh toán (Transaction Amount)": "1", "Đơn vị tiền tệ (Currency)": "VND",
             "Status_Final": "Approve", "da_ghep": "TRUE"} for ln, ref in cap]


def nguon_n(*kgs, nhan="ENGINE"):
    return [{"khoa_ghep": g.khoa(n), "N": nhan} for n in kgs]


def l1_a(n, **kw):
    """Dòng L1 ghép PM line `PMn-1`, Số CT riêng `TEST-n` (hình A khi ref/PM line ⛔ trùng)."""
    return g.ghep_pm(g.dong_l1(n), hd="H1", cdt1="C1", pay="P", slip=f"PM{n}", line=f"PM{n}-1", **kw)


def test_A2_02_AS_IS_TRUOT_hinh_A_ENGINE_AS_IS_N_A_khong_co_PMLine_thi_tu_gan_va_khong_tinh_truot():
    rows = [l1_a(1)]
    k2 = g.a2(rows, nguon=nguon_n(1), pm=pm_idx(("PM1-1", "TEST-1")))
    kq = chay(rows, k2=k2, dap_an_hd1=[dap_cls(1, hd="AS-IS-KHAC", cdt1="AS-IS-KHAC", pay_type="AS-IS-KHAC", id_payee="VD1")])
    tom = kq["hd1"]["tom_tat"]
    assert tom["khac_as_is"] == {"A2-02_AS_IS_TRUOT": 3} and "A2-02_AS_IS_TRUOT" in hd.MA_KHAC_AS_IS
    assert tom["mau_so"] == 1 and tom["lech"] == 0 and tom["trong"] == 1
    assert kq["dem"]["a4_12_as_is_truot_dong"] == 1 and kq["dem"]["a4_12_hinh_a_dong"] == 1       # in số dòng gán vào HD1


def test_R2_05_ca_643_vs_6_vi_tu_chi_gan_dung_dong_hinh_A_ENGINE_khong_gan_ca_dong_co_PMLine():
    """Ảnh THẬT: 643/737 dòng AS-IS `#N/A` ở ba khối PM, mà 4A2 đo hình A·#N/A chỉ 6. Ở đây 6 dòng đều có PMLine + AS-IS NEED, CHỈ 2 là hình A bởi ENGINE."""
    rows = [l1_a(1), l1_a(2)]                                                                   # (1)(2): hình A ENGINE
    c1, c2 = l1_a(3), l1_a(4)
    c1[g.k("Số chứng từ")], c2[g.k("Số chứng từ")] = "TEST-3", "TEST-3"                          # (3)(4): cùng ref ⇒ N bank × PM ⇒ KHÔNG hình A
    b = l1_a(5)                                                                                  # (5): ref có 2 dòng PM ⇒ hình B
    r = l1_a(6)                                                                                  # (6): nguồn ô N = RI (⛔ ENGINE)
    rows += [c1, c2, b, r]
    pm = pm_idx(("PM1-1", "TEST-1"), ("PM2-1", "TEST-2"), ("PM3-1", "TEST-3"), ("PM4-1", "TEST-3"), ("PM5-1", "TEST-5"), ("PM5-2", "TEST-5"), ("PM6-1", "TEST-6"))
    k2 = g.a2(rows, nguon=nguon_n(1, 2, 3, 4, 5) + nguon_n(6, nhan="RI"), pm=pm)
    da = [dap_cls(n, hd="X", cdt1="X", pay_type="X") for n in range(1, 7)]
    kq = chay(rows, k2=k2, dap_an_hd1=da)
    assert kq["dem"]["a4_12_as_is_truot_dong"] == 2 and kq["hd1"]["tom_tat"]["khac_as_is"] == {"A2-02_AS_IS_TRUOT": 6}     # 2 dòng × 3 ô, ⛔ 6 dòng × 3
    assert kq["hd1"]["tom_tat"]["mau_so"] == 12 and kq["hd1"]["tom_tat"]["khop"] == 0              # 4 dòng còn lại × 3 ô VẪN nằm trong mẫu số HD1 (⛔ bị loại)


def test_A2_02_AS_IS_TRUOT_cong_so_dong_gan_lon_hon_so_dong_hinh_A_cua_A2_la_DO():
    rows = [l1_a(1), l1_a(2)]
    k2 = g.a2(rows, nguon=nguon_n(1, 2), pm=pm_idx(("PM1-1", "TEST-1"), ("PM2-1", "TEST-2")), dem={"dong_theo_hinh": {"A": 1}})      # A2 đo hình A = 1 < 2 dòng gán
    kq = chay(rows, k2=k2, dap_an_hd1=[dap_cls(n, hd="X", cdt1="X", pay_type="X") for n in (1, 2)])
    assert kq["ket"] == "DO" and any("A2-02_AS_IS_TRUOT" in c and "hình A" in c for c in kq["chua_do"])
    ok = g.a2(rows, nguon=nguon_n(1, 2), pm=pm_idx(("PM1-1", "TEST-1"), ("PM2-1", "TEST-2")), dem={"dong_theo_hinh": {"A": 2}})
    assert not [c for c in chay(rows, k2=ok, dap_an_hd1=[dap_cls(n, hd="X", cdt1="X", pay_type="X") for n in (1, 2)])["chua_do"] if "AS_IS_TRUOT" in c]


def test_A2_02_AS_IS_TRUOT_AS_IS_co_ID_PMLine_cho_dong_ay_thi_khong_gan_neu_anh_co_cot():
    rows = [l1_a(1)]
    k2 = g.a2(rows, nguon=nguon_n(1), pm=pm_idx(("PM1-1", "TEST-1")))
    d = dap_cls(1, hd="X", cdt1="X", pay_type="X")
    d["pm_line"] = "PM-AS-IS-1"                                                                 # AS-IS CÓ ID PMLine ⇒ ⛔ phải `#N/A` ⇒ ⛔ gán
    kq = chay(rows, k2=k2, dap_an_hd1=[d])
    assert "A2-02_AS_IS_TRUOT" not in kq["hd1"]["tom_tat"]["khac_as_is"] and kq["hd1"]["tom_tat"]["lech"] == 3
    d["pm_line"] = ""                                                                           # cột có mà RỖNG ⇒ gán
    assert chay(rows, k2=k2, dap_an_hd1=[d])["hd1"]["tom_tat"]["khac_as_is"] == {"A2-02_AS_IS_TRUOT": 3}


def test_A2_02_AS_IS_TRUOT_thieu_chi_muc_pm_ma_co_ung_vien_thi_chua_do_khong_gan_ngam():
    rows = [l1_a(1)]
    kq = chay(rows, k2=g.a2(rows, nguon=nguon_n(1)), dap_an_hd1=[dap_cls(1, hd="X", cdt1="X", pay_type="X")])     # `pm` rỗng
    assert kq["ket"] == "DO" and any("A2-02_AS_IS_TRUOT" in c and "pm" in c for c in kq["chua_do"])
    assert "A2-02_AS_IS_TRUOT" not in kq["hd1"]["tom_tat"]["khac_as_is"]
    sach_ = chay(rows, k2=g.a2(rows, nguon=nguon_n(1)), dap_an_hd1=[dap(1, hd="H1", cdt1="C1", pay_type="P")])
    assert not [c for c in sach_["chua_do"] if "AS_IS_TRUOT" in c]                              # ⛔ ứng viên ⇒ ⛔ đòi chỉ mục


def test_A2_02_AS_IS_TRUOT_khong_gan_khi_AS_IS_co_gia_tri_hoac_FLS_khong_ghep_hoac_thieu_nguon_ENGINE():
    rows = [l1_a(1), g.dong_l1(2), l1_a(3)]
    k2 = g.a2(rows, nguon=nguon_n(1) , pm=pm_idx(("PM1-1", "TEST-1"), ("PM3-1", "TEST-3")))      # (3) ⛔ có nhãn nguồn N
    khong = dap(1, hd="H1", cdt1="C1", pay_type="P")
    khong["classifying"] = {k: "AS-IS-CO" for k in g.KHOI}                                      # AS-IS KHÔNG #N/A
    kq = chay(rows, k2=k2, dap_an_hd1=[khong, dap_cls(2, hd="X", cdt1="X", pay_type="X"), dap_cls(3, hd="X", cdt1="X", pay_type="X")])
    assert "A2-02_AS_IS_TRUOT" not in kq["hd1"]["tom_tat"]["khac_as_is"]


def test_A2_02_AS_IS_TRUOT_can_ca_ba_khoi_PM_N_A_chi_hai_khoi_thi_khong_gan():
    rows = [l1_a(1)]
    k2 = g.a2(rows, nguon=nguon_n(1), pm=pm_idx(("PM1-1", "TEST-1")))
    kq = chay(rows, k2=k2, dap_an_hd1=[dap_cls(1, cls_khoi=("hd", "cdt1"), hd="X", cdt1="X", pay_type="P")])
    assert "A2-02_AS_IS_TRUOT" not in kq["hd1"]["tom_tat"]["khac_as_is"]


def test_A2_02_AS_IS_TRUOT_do_tren_dong_goc_ghep_truoc_V1_ke_ca_khi_A4_go_ghep():
    rows = [g.ghep_pm(g.dong_l1(1), slip="PM1", line="PM1-1"), g.ghep_pm(g.dong_l1(2), slip="PM2", line="PM2-1")]
    rows[1][g.k("Số chứng từ")] = rows[0][g.k("Số chứng từ")]                                    # OP-03 ⇒ V1 gỡ ghép — nhưng hình ⛔ A (cùng ref)
    k2 = g.a2(rows, nguon=nguon_n(1, 2), pm=pm_idx(("PM1-1", "TEST-1"), ("PM2-1", "TEST-1")))
    kq = chay(rows, k2=k2, dap_an_hd1=[dap_cls(1, hd="X", cdt1="X", pay_type="X")])
    assert "A2-02_AS_IS_TRUOT" not in kq["hd1"]["tom_tat"]["khac_as_is"]
    rows = [l1_a(1)]
    k2 = g.a2(rows, nguon=nguon_n(1), pm=pm_idx(("PM1-1", "TEST-1")))
    kq = chay(rows, k2=k2, dap_an_hd1=[dap_cls(1, hd="X", cdt1="X", pay_type="X")], tu_ap=True)
    assert kq["hd1"]["tom_tat"]["khac_as_is"] == {"A2-02_AS_IS_TRUOT": 3}


def test_BAO_CAO_in_so_dong_AS_IS_TRUOT_va_so_dong_hinh_A():
    rows = [l1_a(1)]
    kq = chay(rows, k2=g.a2(rows, nguon=nguon_n(1), pm=pm_idx(("PM1-1", "TEST-1"))), dap_an_hd1=[dap_cls(1, hd="X", cdt1="X", pay_type="X")])
    assert "`A2-02_AS_IS_TRUOT` gán cho **1** dòng (hình A của tháng theo A2: **1**" in kq["bao_cao"]


def test_R2_05_hinh_C_N_bank_mot_PM_khong_phai_hinh_A_moi_dieu_kien_tu_dung_duoc():
    """Cô lập từng vế: (ii) Số CT trùng ⛔ PM line trùng · (iii) PM line trùng ⛔ Số CT trùng — mỗi vế một mình đã loại dòng khỏi hình A."""
    da = lambda *ns: [dap_cls(n, hd="X", cdt1="X", pay_type="X") for n in ns]       # noqa: E731
    a, b = l1_a(1), l1_a(2)
    b[g.k("Số chứng từ")] = a[g.k("Số chứng từ")]                                    # (ii) cùng Số CT, KHÁC PM line, chỉ mục pm chỉ 1 dòng cho ref ấy
    kq = chay([a, b], k2=g.a2([a, b], nguon=nguon_n(1, 2), pm=pm_idx(("PM1-1", "TEST-1"))), dap_an_hd1=da(1, 2), tu_ap=False)
    assert kq["dem"]["a4_12_as_is_truot_dong"] == 0
    a, b = l1_a(1), l1_a(2)
    b[g.k("ID PMLine")] = a[g.k("ID PMLine")]                                        # (iii) cùng PM line, KHÁC Số CT, mỗi ref một dòng PM
    kq = chay([a, b], k2=g.a2([a, b], nguon=nguon_n(1, 2), pm=pm_idx(("PM1-1", "TEST-1"), ("PM1-1", "TEST-2"))), dap_an_hd1=da(1, 2), tu_ap=False)
    assert kq["dem"]["a4_12_as_is_truot_dong"] == 0
    a, b = l1_a(1), l1_a(2)                                                          # đối chứng: cả hai hình A ⇒ 2
    kq = chay([a, b], k2=g.a2([a, b], nguon=nguon_n(1, 2), pm=pm_idx(("PM1-1", "TEST-1"), ("PM2-1", "TEST-2"))), dap_an_hd1=da(1, 2), tu_ap=False)
    assert kq["dem"]["a4_12_as_is_truot_dong"] == 2


def test_ten_cot_lay_tu_mot_ban_khai_khop_nguyen_van_cu():
    from fls.adapters.sao_ke import SO_TRUONG
    assert s4.COT_PM_REF == "Reference number" == SO_TRUONG["6"]
    assert s4.NHAN_TIEN_TE == "Currency" and s4.CCR_NHAN[2] == "Currency"
