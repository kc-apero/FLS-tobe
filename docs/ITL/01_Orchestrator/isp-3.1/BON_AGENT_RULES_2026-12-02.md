# Bốn agent mới — bộ RULES chủ duyệt 02/12/2026

> **Trạng thái:** chủ DUYỆT 02/12 (*"chọn phương án A, viết tài liệu 4 agent mới"* · *"agents 2 đang thiếu phần của H1000 và PLT … Bổ sung"* ·
> *"đồng ý khuyến nghị, chạy bước khai thác rule bằng SA"*). Soạn bởi orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`.
> **Thay cho** vai A1–A4 cũ của `fls/agent/skill*` (đo 02/12: A1/A2.01–03/A3 `loai: lam` chép số của công cụ; chỉ A2.04 `bong` đọc nội dung) —
> mã CHƯA sửa; tài liệu này là ĐÍCH, phiếu dựng mã phát sau khi chủ duyệt kết quả khai thác (`WO-443`).
> Mục tiêu sau khi 4 agent chạy: **ITL adjust + CCR daily**.

## 0 · Nhãn nguồn

- **[ĐO]** — công thức hoặc số đo AS-IS có trong repo (tệp nêu cạnh rule).
- **[GIẢ THUYẾT]** — chưa đo; chỉ thành rule sau bước khai thác `WO-443` và chủ duyệt.

## 1 · Quyết định của chủ (02/12)

| Mã | Quyết định | Câu chủ |
|---|---|---|
| QC-1 | Tiêu chí xong của A2/A3 = **HD1 của AP v3.1.0**: *"Mapping 100%, giống dữ liệu quá khứ"* (AP đo 0/23 tháng đạt). Rule chỉ được BẬT khi khớp **100%** Final AS-IS trên tháng giữ riêng; dưới 100% ⇒ người duyệt | "đồng ý khuyến nghị" |
| QC-2 | Riêng tư phương án **A**: bước khai thác đọc `Diễn giải` trong bộ nhớ qua SA, ⛔ lưu bản thô; rule chỉ lưu **từ khoá chung** theo danh sách chủ duyệt; tên đối tác (người lẫn công ty ngoài danh sách) lưu dạng **băm** | "đồng ý khuyến nghị" |
| QC-3 | Chia tháng: **học 10/2024–09/2025 · giữ riêng 10–12/2025** (PLT có dữ liệu tới 12/2025) | "đồng ý khuyến nghị" |
| QC-4 | Chạy bước khai thác rule bằng SA (chỉ-đọc) ⇒ danh sách rule ứng viên kèm độ phủ + độ khớp, chủ duyệt TRƯỚC khi bật | "chạy bước khai thác rule bằng SA" |
| QC-5 | Sổ PLT `PS` = **Profit Share** (khớp bằng chứng M2: tab `CFA2 \| MID 3 \| PS Platform Data Ledger` mang đúng 1 Budget Code `PS \| Profit Share`) | "PS là profit share." (02/12) |

Còn mở: (a) số dư sao kê (tệp thứ 5) cho DIF của CCR — chưa trả lời; (b) tên nhóm PLT: `PS` = Profit Share (QC-5); M2 đo `SC` = `SC \| Server Cost`, `API` có khai nhưng 0 dòng `API Ledger` ở bản `[COPY]`; **"Platform"** trong năm nhóm chủ gọi ứng với sổ nào — CHƯA chốt (chữ "Platform" chỉ thấy ở đuôi tên cả bốn tab `… Platform Data Ledger`); (c) "bộ thống kê để mapping" PLT là sheet nào — M2 dò.

## 2 · Nguyên tắc chung

1. **Mã làm, mô hình đề xuất.** Mọi phép tính tiền và mọi rule đã duyệt chạy bằng mã tất định. Mô hình chỉ (a) đề xuất bản ánh xạ hoặc rule mới, (b) xử lý phần còn lại sau rule, kèm lý do và độ tin. Số tiền ⛔ đi qua mô hình (`QĐ-ITL-154`).
2. **Rule là dữ liệu có phiên bản.** Lưu chỉ-thêm, có người duyệt, có độ khớp đo trên lịch sử. Sửa rule = thêm phiên bản.
3. **⛔ chép lỗi AS-IS.** Chỗ công thức AS-IS sai thì sửa và ghi rõ "khác AS-IS".

## 3 · Agent 1 — nhận mọi tệp ⇒ RI chuẩn ⇒ MỘT giao diện chung

Đầu vào: mọi tệp gốc. Đầu ra: bảng giao dịch chuẩn tương đương `Transaction Original` (7 cột) + sổ PE/PI/PM/PC + H1000 + PLT, hiện trên **một màn lưới giống Sheets**.

| # | Rule | Nguồn |
|---|---|---|
| R1.1 | Nhận họ: tiêu đề khớp RI ⇒ nhận; ⛔ khớp ⇒ tra vân tay khuôn đã duyệt; khuôn mới ⇒ A1 đề xuất bản ánh xạ (CHỌN · NGÀY · SỐ · HẰNG · TRA · TRÍCH · BỎ + SD-1…SD-5), người duyệt **một lần mỗi khuôn**. Người được **chọn họ** khi tải tệp | đã có (lát 02/12, `fls/nap_csv/khuon_anh_xa.py`); chọn họ = `WO-431` (dừng giữa chừng) |
| R1.2 | `Bank Transactions` → `1.2 Ledger 112`: Ngày CT ← `Transaction date` · **Số CT ← `Reference number`** · Diễn giải ← `Description` · Tiền tệ ← `Currency` · PS Nợ ← `Debit` · PS Có ← `Credit` · Source ← `Source`; xếp ngày tăng | [ĐO] `docs/ITL/02_BA/Artifacts/FLS-Process-PM-den-ITL.md` chặng 3: `112!A3 = FILTER(SORT({BT!A,F,B:E,G},1,TRUE),…)` |
| R1.3 | `Tài khoản = REGEXEXTRACT(Source, "\|\s*([A-Z0-9]+)_")`; ⛔ khớp mẫu ⇒ rỗng + đếm | [ĐO] chặng 3 `112!H3`; `MAU_TRICH["TK_TU_SOURCE"]` |
| R1.4 | `Cash Ledger Transactions` → `1.1 Ledger 111`: cùng phép R1.2–R1.3 | [ĐO] chặng 3 |
| R1.5 | `Transaction Original` = 112 rồi 111; **bỏ dòng ⛔ ngày** NHƯNG đếm số dòng bỏ + Σ tiền của chúng vào báo cáo | [ĐO] chặng 6 `QUERY({112;111},"SELECT * WHERE Col1 IS NOT NULL")`. [Inference] gốc của `R-KY-01 … 1 dòng` trên staging 02/12 |
| R1.6 | Định dạng ngày/số suy **theo cả cột** (M/D hay D/M; US hay VN); cột lẫn hai dạng ⇒ ĐỎ | [ĐO] tệp Cash thật dạng US, ngày M/D (chủ gửi 02/12) |
| R1.7 | Đối chiếu Σ độc lập: số dòng · Σ Nợ · Σ Có tệp gốc = bản RI, dung sai 0 | đã có (`fls/nap_csv/doi_chieu_tep.py`) |
| R1.8 | Bỏ cột cấm (`Email Address`, email quản lý) **trước** khi đọc giá trị | [ĐO] `PM_COT_RIENG_TU` |
| R1.9 | **Màn lưới giống Sheets:** một bảng mọi giao dịch; tiêu đề cố định; lọc từng cột; sắp xếp; số kiểu kế toán; đi bằng phím. Dùng lại lưới F02 (52 cột lưới F02) | yêu cầu chủ 02/12 |

Xong khi: tháng 9/2026 số dòng và Σ khớp `Transaction Original` AS-IS từng tài khoản × tiền tệ.

## 4 · Agent 2 — ITL raw: ghép giao dịch ↔ lệnh đi tiền (bank · H1000 · PLT)

Đầu ra: `Transaction Mapping L1` (38 cột khuôn canon) = ITL raw; cộng ITL file 2/2 (H1000) và ITL raw PLT.

| # | Rule | Nguồn |
|---|---|---|
| R2.1 | Dòng = `Transaction Original` xếp ngày tăng | [ĐO] FPM chặng 7 `A5=SORT(TO!A3:G,1,1)` |
| R2.2 | **Khoá ghép PM:** `Số CT` (B) ↔ `PM_Unpivot!Z` (Reference number); lấy 15 cột H…V từ PM (Loại GD · ID PELine Advance/Urgent · ID PILine · Pháp nhân TT · ID PMSlip · **ID PMLine** · ID PESlip/PELine · ID PISlip/PILine · **HDCode** · **CDT1** · CDT* · Status_Final) | [ĐO] FPM chặng 7, bảng 15 cột |
| R2.3 | PE: `ID PELine` → `PE_Unpivot!S` → **ID Payee** | [ĐO] FPM chặng 7 cột Y |
| R2.4 | PI: `ID PILine` → `PI_Unpivot!T` → kỳ DV bắt đầu/kết thúc · hoá đơn · khác · ghi chú | [ĐO] FPM chặng 7 cột AB:AF |
| R2.5 | `LE` = `Mapping Master!A:B` tra theo `Tài khoản`; kiểm `LE == Pháp nhân TT` (mảnh đầu khi tách `" - "`) | [ĐO] FPM chặng 7 cột AG, AK |
| R2.6 | **Khác AS-IS:** Reference number dùng cho nhiều PM line ⇒ ⛔ lấy dòng đầu, đưa hàng chờ | [ĐO] 75 mã dùng lại ⇒ 289 dòng PM bị `VLOOKUP` bỏ im lặng (FPM chặng 2) |
| R2.7 | **Khác AS-IS:** khoá dòng = khoá ghép (Số CT · Nợ · Có · TK · tiền tệ), ⛔ số thứ tự dòng | [ĐO] `itl_id` đổi khi nhập lùi ngày (FPM chặng 7) |
| R2.8 | Hình ghép A (1×1) · B (1×N) · C (N×1) tự ghép; D (N×M) · E (khác tiền tệ) · F (Σ lệch) ⇒ A3; phần A3 ⛔ xử lý được ⇒ người | [ĐO] engine `pm_join`; staging 30/11 số dòng theo hình: A 2.438 · B 30 · C 404 · D 27 · E 201 · F 438 |
| R2.9 | PC (`PC11 Entry Data`): cột nào của L1 lấy từ PC | [GIẢ THUYẾT] — `WO-443` M1 đo chữ công thức |
| R2.10 | **H1000:** sổ `H1000 Ledger (APERO-HR Allocate HD_FS1)`, tab `1.3 Ledger NIS/INT/COM <năm>` + `1.3 Ledger PIT <năm>`; 37 cột, tiêu đề hàng 3; cột 0–23 = L1 bỏ `ID Payee` ⇒ đọc bằng bộ đọc L1 | [ĐO] AP32 §1 · `tools/khuon_dong_bang/hr_ledger_2025.py` (số dòng 2025: NIS 7.585 · PIT 2.520). Đo SA 02/12: sổ có 3 tab `1.3 Ledger NIS/INT/COM <số>` + 3 tab `1.3 Ledger PIT <số>` — năm từng tab `WO-443` M3 đo |
| R2.11 | Dòng H1000 mang sẵn `Budget Code (HDCode)` · `CDT1` · `LE` ⇒ ⛔ ghép PM; đi thẳng vào ITL file 2/2 (H1000 NIS/INT/COM · PIT) có ADJUSTMENT ZONE từ cột R | [ĐO] sơ đồ chủ gửi 02/12; AP32 §1 |
| R2.12 | 47 tab nguồn `NIS#/INT#/PIT#` một khuôn: tiêu đề hàng 4, 10 ô có tên, MỘT cột tiền `Amount (VND)` ⇒ A1 chuẩn hoá bằng SD-5 khi kế toán tải tab nguồn | [ĐO] `BG-404`. Đo SA 02/12 theo mẫu tên tab: 19 `NIS#` · 19 `INT#` · 9 `PIT#` (= 47) |
| R2.13 | **PLT:** sổ `Report I General Ledger \| P&L Report` › `CFA2 \| MID 3 \| {GI · OMC · SC · PS} Platform Data Ledger`, 30 cột, tiêu đề hàng 7 (Số CT · Diễn giải · Tài khoản · HD · CDT1 · kỳ DV · ID Payee · hoá đơn · LE · No Transactions Per Vendor · ITL ID · tiền tệ · PE/PM Amount · PE/PM Cash Date + 12 cột phân bổ 6 pháp nhân × PE/PM) | [ĐO] AP32 §1; SA 02/12: bốn tab có mặt trong bản `[COPY]` |
| R2.14 | MID 3 là tab ĐÃ TÍNH; A2 dựng ITL raw PLT **từ `Source (Looker)` + `Vendor & Network Mapping`**, MID 3 chỉ là đáp án để so | [ĐO] `fls/bao_cao/phan_bo.py` docstring |
| R2.15 | Dòng PLT nối về bank qua cột **`ITL ID`** | [ĐO] cột tồn tại; ⚠ độ phủ chưa đo ⇒ `WO-443` M2 |

Xong khi (QC-1): L1 từng tháng khớp AS-IS từng ô ở cột H…AL — cả dòng ghép được lẫn ⛔ ghép được; AP đo ghép 1-1 9.845/9.967 dòng (98,8%), đủ ở 5/23 tháng.

## 5 · Agent 3 — ghép giao dịch mồ côi bằng RULES

Quy mô [ĐO]: FLS ghép chắc **2.700/9.967 dòng (27,1%)** (AP v3.1.0); FPM §7.6: 6.466/9.767 dòng (66,2%) ⛔ ghép PM, trong đó 4.940 dòng tiền RA ⛔ lệnh · 1.493 dòng tiền VÀO. Tập học: AP đo **53.046 ô người gõ**, 42% là mặc định ⇒ [Inference] ≈ 30.800 ô giá trị thật (53.046 × 58%, chưa đo trực tiếp).

| # | Rule | Nguồn | Trạng thái |
|---|---|---|---|
| R3.1 | Mã PM trong Diễn giải: hợp lệ + PM chưa có Ref ⇒ đề xuất ghép (77 dòng); hợp lệ + PM đã có Ref khác ⇒ xung đột, người (56); mã ⛔ tồn tại ⇒ người (60); đã ghép mà diễn giải ghi mã khác ⇒ cờ A4 (136) | [ĐO] `Ket-qua-US-KT-037` | rule sẵn; đo lại trên tách tháng QC-3 |
| R3.2 | 5 loại ⛔ đi qua lệnh (thu tiền · phí bank · lãi · điều chuyển nội bộ · doanh thu nền tảng): gán Loại GD/HD theo mẫu, ⛔ tìm PM | [ĐO] tên 5 loại `Check list mapping` (UC-KT-04) | mẫu nhận diện ⇒ `WO-443` M1 |
| R3.3 | Học từ lịch sử: dòng mồ côi đã có giá trị người điền (Manual input 7 khối của `ITL Ledge`) ⇒ dò đặc trưng → nhãn. Đặc trưng: Tài khoản/Source · từ khoá Diễn giải (QC-2) · tiền tệ · chiều Nợ/Có · dạng số tiền · ngày trong tháng | [GIẢ THUYẾT] | `WO-443` M1 |
| R3.4 | Ghép theo tiền + ngày + đối tác cho ca D (N×M) và F (lệch Σ), trong dung sai | [GIẢ THUYẾT] | `WO-443` M1 |
| R3.5 | **⛔ dùng mặc định kỹ thuật làm nhãn:** `OGA \| GAC - Other` (297) · `Thanh toán (Regular)` (179) · `SHQ2` (1.210) · `VD0` (1.624) · `Nợ hoá đơn` (3.489) là giá trị "Input here", loại khỏi tập học | [ĐO] FPM §6.1–6.2 | rule sẵn |
| R3.6 | Rule ứng viên chỉ BẬT khi đạt QC-1 (100% trên tháng giữ riêng); dưới ⇒ mô hình đề xuất kèm lý do, người Nhận/Sửa/Bỏ, lịch sử đó thành ca học | quy trình | QC-1 |
| R3.7 | **PLT:** ghép bank mồ côi ↔ dòng PLT theo lịch sử `ITL ID` của sổ PLT tới 12/2025; đặc trưng Source/Tài khoản · từ khoá diễn giải (danh sách QC-2) · tiền tệ · số tiền ≈ `PM Amount` · ngày ≈ `PM Cash Date` | [GIẢ THUYẾT], học dữ liệu ≤ 12/2025 | `WO-443` M2 |
| R3.8 | Ghép xong ⇒ HD · CDT1 · Loại GD · Payee theo vendor/network ở `IX.VEN`; CDT1 **phân bổ theo RATE** (`RATE_cdt = PE_cdt ÷ Σ PE` vendor-tháng), ⛔ gán cứng | [ĐO] `fls/bao_cao/phan_bo.py` · [GIẢ THUYẾT] HD/Loại GD theo vendor | `WO-443` M2 |
| R3.9 | Phân biệt doanh thu / chi phí PLT theo chiều tiền + nhóm vendor; chủ gọi 5 nhóm GI · OMC · Platform · Server · API | [GIẢ THUYẾT] | `WO-443` M2 (đối chiếu tên) |
| R3.10 | **H1000:** bank trả lương · PIT · bảo hiểm (tiền ra) ghép với tổng H1000 cùng tháng theo loại `NIS/INT/COM/PIT` và Σ tiền; HD/CDT1 theo phân bổ của sổ H1000 | [GIẢ THUYẾT] | `WO-443` M3 |
| R3.11 | Ngưỡng bật = QC-1; tách tháng = QC-3 | quy trình | chủ chốt 02/12 |

Nền engine đã có [ĐO]: `IX.VEN` (`fls/cau_hinh/vendor.py`) 42 dòng · 36 bộ (vendor, network, tài khoản) · 7 CDT1 · `cach_tinh` ∈ {Max, VD341, VD428, VD444, VD62, thường}. Độ khớp đáp án AS-IS (`docs/ITL/_tools/hd2_cong.json`, đếm ô): WP-C4a 420/420 · WP-C4b 1.981/1.981 · WP-C4c 19.591/19.894 · WP-C3c 835/888.

## 6 · Agent 4 — Auditor hai vòng

| # | Phép soát (bằng mã) | Nguồn |
|---|---|---|
| R4.1 | Σ + số dòng xuyên suốt: tệp gốc = RI = L1 = ITL adjust, từng tài khoản × tiền tệ | đã có |
| R4.2 | `OP-03`: 1 ID PMLine ↔ 1 Reference number; mã trùng phải báo | [ĐO] FPM chặng 2 |
| R4.3 | LE theo tài khoản khớp Pháp nhân thanh toán (cột AK) | [ĐO] FPM chặng 7 |
| R4.4 | Final bỏ qua tay người khi Classifying có giá trị (`INV-I16`): ô người đã sửa mà Final ⛔ theo ⇒ báo | [ĐO] FPM §6.3 |
| R4.5 | Đếm giá trị mặc định theo từng khối; tăng bất thường ⇒ cờ | [ĐO] FPM §6.2 |
| R4.6 | Mâu thuẫn mã PM trong diễn giải (nhóm D của R3.1) | [ĐO] US-KT-037 |
| R4.7 | CCR: vế Accounting từng ngày khớp sổ; DIF cần số dư sao kê (tệp thứ 5), thiếu ⇒ `chưa đo được` | [ĐO] AP32 §2 |
| R4.8 | Σ phân bổ PLT = O (PE) / P (PM) từng vendor-tháng, đo độc lập (`ks_al`, dung sai 1e-6) | [ĐO] `phan_bo.py` |
| R4.9 | Vendor ⛔ có trong `IX.VEN`, CDT1 lạ, `cach_tinh` lạ ⇒ lỗi có tên, ⛔ lặng lẽ rơi về `thường` | [ĐO] `vendor.py` |
| R4.10 | Σ H1000 theo tháng × loại = Σ giao dịch bank lương đã ghép; lệch ⇒ cờ | [GIẢ THUYẾT] — `WO-443` M3 |

Hai vòng: **V1** — mã chạy R4.1–R4.10; mô hình (khác mô hình của A1–A3) giải thích từng bất thường + đề xuất sửa; A2/A3 áp phần sửa theo rule. **V2** — chỉ soát lại dòng vừa sửa; còn lỗi ⇒ hàng chờ người.
Đầu ra: `ITL_ADJUST` (A–R + 7 khối × Classifying/Manual/MID/Final) và **CCR daily**.

## 7 · Bước kế

`WO-443` (khai thác rule bằng SA, ba phiên M1 bank/PM · M2 PLT · M3 H1000) ⇒ báo cáo rule ứng viên (chỉ số đếm) ⇒ chủ duyệt từng rule ⇒ phiếu dựng mã A1–A4 theo tài liệu này.
