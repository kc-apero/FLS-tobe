# -*- coding: utf-8 -*-
"""HỢP ĐỒNG DỮ LIỆU giữa 4 làn của `WO-449` (Agent 1 · 2 · 3 · 4 — rules v2 chủ duyệt 02/12).

⭐ **DỮ LIỆU, ⛔ LOGIC** — cùng luật với `fls/nap_csv/khuon_anh_xa.py` và `khai_ho.py` (chỉ gán hằng, ⛔ import).
   Orchestrator khai TRƯỚC khi giao để 4 làn chạy song song mà ⛔ chờ nhau. Làn nào cần đổi ⇒ `send_message` orchestrator,
   ⛔ tự sửa trong nhánh làn (bốn làn cùng sửa một hợp đồng là bốn hợp đồng).
⭐ Đích: `docs/ITL/01_Orchestrator/isp-3.1/BON_AGENT_RULES_v2_2026-12-02.md` (mã rule A1-xx … A4-xx dưới đây trỏ vào đó).
⭐ Tên cột RI = TÊN TIÊU ĐỀ THẬT của sổ AS-IS (đọc SA 02/12 hoặc FPM). Cột nào ghi `[GIẢ THUYẾT]` ⇒ làn A1 đo tiêu đề thật bằng
   SA (chỉ hàng tiêu đề) TRƯỚC khi code; khác ⇒ hỏi orchestrator.
⛔ Giá trị mặc định cũ của 7 khối KHÔNG khai lại ở đây — một chỗ duy nhất: `fls.ledger.final_rule.MAC_DINH_THEO_KHOI`.
"""
from __future__ import annotations

PHIEN_BAN_HOP_DONG = 1

# ───────────────────────────── A1 · họ tệp và RI chuẩn ─────────────────────────────
#: Bảy họ tệp của lô (A1-01). `bank` = sổ 112 ← `Bank Transactions` · `cash` = sổ 111 ← `Cash Ledger Transactions`.
HO_4A = ("bank", "cash", "p100", "pe", "pi", "h1000", "plt")
#: Họ BẮT BUỘC (A1-12); họ khác thiếu ⇒ cảnh báo có tên, cột phụ thuộc `TRONG`.
HO_BAT_BUOC_4A = ("bank", "p100")
#: Dạng số khai trong bản ánh xạ theo CỘT (A1-05a). Hợp đồng `khuon_anh_xa` lên `PHIEN_BAN_LUOC_DO = 2` với khoá `dang_so`.
DANG_SO = ("US", "VN")

#: RI của `bank` và `cash` (chung một lược đồ — A1-04). `Tài khoản` = NGUYÊN chuỗi Source (tên sheet `R | …`) — đo SA 02/12
#: 13.153/13.153 ô `Transaction Mapping L1!G` bắt đầu `R |`; `Mã TK` = REGEX `\|\s*([A-Z0-9]+)_` trên Source, CHỈ cho CCR.
RI_TIEN = ("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản",
           "Mã TK", "Sổ", "Num")
SO_CUA_HO = {"bank": "112", "cash": "111"}
MAU_MA_TK = r"\|\s*([A-Z0-9]+)_"

#: RI của `p100` = cột của `PM_Unpivot` mà L1 cần (A2-03: PM C,D,E,F,G,P..Y + Z) — tên = tiêu đề cột L1 tương ứng (FPM:314,
#: 337–347). [GIẢ THUYẾT] tên tiêu đề THẬT ở `PM_Unpivot` hàng 2 — A1 đo, ghi bảng đối chiếu tên ở BG.
RI_P100 = ("Timestamp", "Loại giao dịch (Payment Type)", "ID PELine - Nội dung PE (Advance)",
           "ID PELine - Nội dung PE (Urgent)", "ID PILine - Nội dung PI", "Pháp nhân thanh toán", "ID PMSlip", "ID PMLine",
           "ID PESlip", "ID PELine", "ID PISlip", "ID PILine", "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Chủ dự toán *",
           "Status_Final", "Reference number", "Đơn vị tiền tệ (Currency)", "Tổng số tiền thanh toán (Transaction Amount)")
#: RI của `pe` — cột `PE_Unpivot` (script 214: 22 cột A–V; E = ID Payee · R = ID PESlip · S = ID PELine).
#: Tên = tiêu đề THẬT `PE_Unpivot` hàng 2 (4A1 đo SA 02/12, 23 cột) — quyết orchestrator 02/12: hợp đồng theo tên thật.
RI_PE = ("ID PESlip", "ID PELine", "Mã đối tác (ID Payee)", "Loại giao dịch (Payment Type)", "Budget Code (HDCode)",
         "Chủ dự toán (CDT1)", "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ",
         "Số tiền cần thanh toán", "Đơn vị tiền tệ (Currency)", "Status_Final")
#: RI của `pi` — cột `PI_Unpivot` (script 215: 23 cột A–W; R = ID PELine · S = ID PISlip · T = ID PILine · P = Budget Code_PI).
#: Tên = tiêu đề THẬT `PI_Unpivot` hàng 2 (4A1 đo SA 02/12, 24 cột). Tiền của PILine = `Số tiền cần thanh toán` (script 215:
#: số tiền từng lần thanh toán); ⛔ nhầm với `Tổng số tiền phát sinh (Transaction Amount)` (tổng của slip).
RI_PI = ("ID PISlip", "ID PILine", "ID PELine", "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ",
         "File đính kèm: Hóa đơn", "File đính kèm: Khác", "Ghi chú (nếu có)", "Budget Code (HDCode)_PI", "Chủ dự toán (CDT1)",
         "Số tiền cần thanh toán", "Status_Final")
#: RI của `h1000` — sheet `1.3 Ledger` của TỪNG file lương tháng (A1-10). `Loại sổ` ∈ `LOAI_SO_H1000`; `Kỳ lương` = `YYYY-MM`.
RI_H1000 = ("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản",
            "Loại giao dịch (Payment Type)", "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "LE", "Loại sổ", "Kỳ lương")
LOAI_SO_H1000 = ("NIS_INT_COM", "PIT")
#: RI của `plt` — MID 3 (30 cột, tiêu đề hàng 7). `Nhóm` ∈ `NHOM_PLT`; `Khoá B` = `MID3!B` (`<Payee>-<yyyymm>-No<n>`).
RI_PLT = ("Nhóm", "Khoá B", "Mã đối tác (ID Payee)", "Thời điểm bắt đầu sử dụng dịch vụ", "No Transactions Per Vendor",
          "PE Amount", "PM Amount", "ITL ID", "PE Cash Date", "PM Cash Date")
NHOM_PLT = ("GI", "OMC", "SC", "PS", "API")

#: Khoá thêm của `doi_chieu` (A1) cho A4-01 ở tầng RI: `theo_nhom` = {"<Tài khoản>|<tiền tệ>|<YYYY-MM-DD>": {"n": int,
#: "no": "<Decimal>", "co": "<Decimal>"}} — trả 4A4 Q2. Thiếu ⇒ A4-01 so tổng gốc↔RI + ghi `chưa đo được theo nhóm`.
KHOA_DOI_CHIEU_THEO_NHOM = "theo_nhom"

# ───────────────────────────── A2 · ITL raw ─────────────────────────────
#: Nhãn NGUỒN của một ô (C-02). `RULE:<mã>@<phiên bản>` ghi dạng tiền tố `RULE`.
NGUON_O = ("RI", "ENGINE", "H1000", "PLT", "RULE", "MODEL", "NGUOI", "TRONG")
#: Hình ghép (pm_join). A·B·C ghép · D·E·F hàng chờ.
HINH_GHEP = ("A", "B", "C", "D", "E", "F")
#: Mã lý do của MỘT dòng/ô hàng chờ (A2 · A3 · A4 dùng chung).
LY_DO_HANG_CHO = (
    "HINH_D", "HINH_E", "HINH_F",            # A2-02
    "B_NHIEU_HD",                            # A2-03
    "H1000_SIGMA",                           # A2-07
    "PLT_PAYEE_LECH",                        # A2-08
    "MA_PM_XUNG_DOT", "MA_PM_KHONG_CO",      # A3-04 ①
    "RULE_MAU_THUAN",                        # A3-04 ②
    "CHO_NGUOI",                             # A3-04 ⑥
    "A4_GO_GHEP",                            # A4-11 tự gỡ ghép
    "A4_DUA_HANG_CHO",                       # A4-11 tự đưa hàng chờ (trả 4A4 Q4)
)
#: Hàng L1 của A2 = dict KHOÁ THEO CHỮ CÁI CANON `A`…`AL` (đúng `fls.canon.spec.CANON_COLS[i].letter` — tên tiêu đề L1 TRÙNG nhau
#: ở W/X≡AB/AC · AH–AK, Z/AA rỗng nên ⛔ khoá theo tên; quyết orchestrator 02/12 trả 4A2 Q1) + 3 cột kỹ thuật dưới đây.
#: CSV ra: hàng tiêu đề = chữ cái canon rồi cột kỹ thuật.
COT_KY_THUAT_L1 = ("khoa_ghep", "Sổ", "Mã TK")
#: Khối → chữ cái L1 cấp Classifying (FPM:375 · `ITL Ledge` I:O ← L1 S,T,AB,AC,Y,AD; Loại GD ← H).
COT_KHOI_L1 = {"hd": "S", "pay_type": "H", "cdt1": "T", "svc_start": "AB", "svc_end": "AC", "id_payee": "Y", "invoice": "AD"}
#: Cột của tệp hàng chờ (mọi làn ghi cùng hình).
COT_HANG_CHO = ("khoa_ghep", "khoi", "ly_do", "chi_tiet", "lam_boi")
#: `khoi` của hàng chờ = một khối trong `KHOI_4A` hoặc `KHOI_CA_DONG` (cả dòng, vd hình D/E/F) — trả R1 4A2 (R1-04).
KHOI_CA_DONG = "*"
#: Cột của tệp chi tiết H1000 (A2-07) và liên kết PLT (A2-08).
COT_H1000_CHI_TIET = ("khoa_ghep", "Số chứng từ", "Kỳ lương", "Loại sổ", "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "LE",
                      "PS Nợ", "PS Có")
COT_PLT_LIEN_KET = ("khoa_ghep", "Khoá B", "Nhóm", "Mã đối tác (ID Payee)", "co_lech_payee")
#: Khoá của dict kết quả A2 (`dung_itl_raw`). `pm` = chỉ mục dòng PM cho A3-04 ① (quyết orchestrator 02/12 trả 4A3 Q2).
KHOA_KQ_A2 = ("l1", "l1_nguon", "hang_cho", "h1000", "plt", "plt_phan_bo", "pm", "khac_as_is", "dem")
COT_PM_CHI_MUC = ("ID PMLine", "Reference number", "Tổng số tiền thanh toán (Transaction Amount)",
                  "Đơn vị tiền tệ (Currency)", "Status_Final", "da_ghep",
                  # + 3 cột cho A3-04 ④ (R3.4 tiền + ngày) — trả 4A3 02/12 09:51; ngày = `Timestamp` (KT1 đo R3.4 trên cột này)
                  "Timestamp", "Budget Code (HDCode)", "Chủ dự toán (CDT1)")
#: `plt_phan_bo` — một dòng mỗi (vendor, tháng, CDT1) khi có `pe_cdt1` (A2-08 · A4-08; tiền là chuỗi Decimal). Rỗng khi ⛔ có
#: `pe_cdt1` ⇒ A4-08 ghi `chưa đo được` nếu lô có dòng PLT (Đ5) — trả 4A4 Q3.
COT_PLT_PHAN_BO = ("Mã đối tác (ID Payee)", "yyyymm", "cdt1", "pe", "pm", "chia_pe", "chia_pm")
#: `khac_as_is` = {mã: [khoa_ghep, …]} — ô/dòng CỐ Ý khác AS-IS, A4-12 ⛔ tính trượt HD1 (trả 4A4 Q6).
MA_KHAC_AS_IS = ("A2-01_KHOA", "A2-02_MA_DUNG_LAI", "A2-02_HANG_CHO_DEF", "A2-03_B_NHIEU_HD", "A2-04_PAYEE_PI",
                 "A2-07_H1000", "A2-08_PLT_N", "A4-14_LUONG_HAI_LAN",
                 "A2-02_AS_IS_TRUOT")   # FLS ghép hình A, AS-IS `#N/A` cả 15 cột H…V dù mã trùng khít (6 dòng toàn tập; nguyên nhân [Unverified]) — 4A2 02/12   # +HANG_CHO_DEF · +H1000: trả 4A2 02/12 09:32

# ───────────────────────────── A3 · rule ─────────────────────────────
#: Bảy khối (cùng thứ tự `tools/khuon_dong_bang/itl_ledge_adjustment.py:47`).
KHOI_4A = ("hd", "pay_type", "cdt1", "svc_start", "svc_end", "id_payee", "invoice")
#: Khối của KHO RULE = 7 khối + 2 khối nhóm (rule KT2 nhãn nhóm/vendor PLT · KT3 nhãn loại lương) — trả 4A3 Q3.
KHOI_LUAT_THEM = ("plt", "h1000")
TIEN_TO_BANG_LUAT = "IX.LUAT:"
TRANG_THAI_LUAT = ("DE_XUAT", "DA_DUYET", "TU_CHOI")
#: Khoá của MỘT rule (JSON) — trùng khoá rule của `docs/ITL/02_BA/khai_thac_rule/ung_vien_kt*.json` + 5 khoá quản trị.
KHOA_LUAT = ("ma", "phien_ban", "khoi", "dieu_kien", "nhan", "ho_tro_hoc", "khop_hoc", "ho_tro_giu", "khop_giu",
             "ho_tro_them", "khop_them", "ket", "trang_thai", "nguon", "nguoi_duyet", "luc")
#: Đặc trưng (A3-03). `tk` · `source_loai` · token ngoài hạt giống ⇒ băm `h:<10 hex>` bằng khoá `BIEN_KHOA_BAM` (D4).
DAC_TRUNG = ("tk", "tien_te", "chieu", "source_loai", "token", "dang_so", "ngay", "nhom_plt", "vendor")
BIEN_KHOA_BAM = "FLS_KHOA_BAM_HEX"
#: Cổng chéo khoá băm (4A3-R1-01). `bam(CHUOI_KIEM_BAM)` bằng khoá đã băm rule được mang theo rule ở khoá
#: `KHOA_LUAT_BAM_KIEM` (nạp từ JSON KT). Rule có ≥ 1 điều kiện `h:` mà khoá chạy cho `bam(CHUOI_KIEM_BAM)` ≠
#: `bam_kiem` của rule, hoặc rule ⛔ mang `bam_kiem` ⇒ A3 DỪNG, ĐỎ `R-A3-KHOA-BAM` (Đ5: ⛔ đo được ≠ "0 khớp").
#: Rule ⛔ có điều kiện băm ⇒ ⛔ đòi `bam_kiem`. Đặt ngoài `KHOA_LUAT` để rule cũ không băm ⛔ gãy kiểm khoá.
CHUOI_KIEM_BAM = "FLS-KIEM-BAM"
KHOA_LUAT_BAM_KIEM = "bam_kiem"
#: Ngưỡng bật (QC-1 · D3).
NGUONG_HO_TRO_HOC = 5
NGUONG_HO_TRO_GIU = 1
#: Cột của tệp ra A3 (một dòng mỗi ô khối được đề xuất).
COT_DE_XUAT = ("khoa_ghep", "khoi", "gia_tri", "nguon", "ma_luat", "do_tin", "ly_do", "ghi_final")

# ───────────────────────────── A4 · tệp ra của lô ─────────────────────────────
#: Tên tệp ra của lượt chạy (kỳ `YYYY-MM`).
TEP_RA = {
    "l1": "L1_{ky}.csv", "l1_nguon": "L1_{ky}_NGUON.csv", "hang_cho": "HANG_CHO_{ky}.csv",
    "h1000": "H1000_CHI_TIET_{ky}.csv", "plt": "PLT_LIEN_KET_{ky}.csv", "de_xuat": "DE_XUAT_{ky}.csv",
    "itl_adjust": "ITL_ADJUST_{ky}.csv", "itl_adjust_nguon": "ITL_ADJUST_{ky}_NGUON.csv", "ccr": "CCR_{ky}.csv",
    "bat_thuong": "BAT_THUONG_{ky}.csv", "hd1": "HD1_{ky}.csv", "bao_cao": "BAO_CAO_{ky}.md",
}
#: Phép sửa Auditor được đề xuất (A4-11); `TU_AP` = mã tự áp, còn lại qua người.
PHEP_SUA_A4 = ("GO_GHEP", "DUA_HANG_CHO", "DOI_NHAN")
PHEP_SUA_A4_TU_AP = ("GO_GHEP", "DUA_HANG_CHO")

# ───────────────────────────── mã luật ĐỎ / cờ mới ─────────────────────────────
LUAT_4A = {
    "R-HO-02": "không nhận ra họ tệp (hoà điểm hoặc điểm thấp) — A1-01",
    "R-A1-TK": "Source không khớp mẫu Mã TK — A1-04",
    "R-A1-VA-CHAM": "cùng ngày·Debit·Credit·Ref ở ≥ 2 Source — A1-14",
    "R-A1-TIEN-AM": "sheet R | của Cash có dòng tiền ≤ 0 — A1-15",
    "R-A1-REF-RONG": "dòng PM có Reference number rỗng — A1-16",
    "R-A1-FT-NGAY": "ngày dòng ≠ ngày suy từ Số CT FT — A1-17",
    "R-A1-PMLINE-TRUNG": "tệp P100 có `ID PMLine` trùng (nguồn đánh số lại ⇒ gắn nhầm trạng thái duyệt) — A1-09 (4A1-R1-03)",
    "R-A3-KHOA-BAM": "khoá băm của lượt chạy ⛔ khớp `bam_kiem` của rule có điều kiện băm (hoặc rule thiếu `bam_kiem`) — A3 dừng, ⛔ áp rule nào — D4 (4A3-R1-01)",
    "R-A2-LE": "Tài khoản (Source) không có trong Mapping Master — A2-10",
    "R-A2-B-NHIEU-HD": "hình B có PM line khác HD/CDT1 — A2-03",
    "R-A2-H1000-SIGMA": "|Σ H1000 − tiền bank| > 1.000 VND theo Số CT — A2-07",
    "R-A2-PM-CHUA-DUYET": "dòng PM ghép được có Status_Final ≠ Approve — A2-11",
    "R-A2-PM-H1000-LECH": "dòng bank có HD/CDT1 từ PM ≠ nhãn H1000 cùng Số CT — PM thắng, báo — A2-07",
    "R-A4-01": "Σ / số dòng xuyên suốt lệch — chặn xuất ITL_ADJUST — A4-01",
    "R-A4-MAC-DINH": "Final mang giá trị mặc định cũ — A4-05",
}
