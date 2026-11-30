# AP32 · Luồng cơ bản — tải 4 CSV RI → agent → kế toán duyệt → ITL adjust + CCR tháng

> ⚠ **v3.2.3 (30/11, `QĐ-ITL-154`, `WO-403`): chủ tải tệp GỐC, ⛔ tệp RI tự chuẩn bị.** A1 đề xuất bản ánh xạ → người duyệt → MÃ chuẩn hoá về dạng RI → A4 đối chiếu Σ. Lược đồ RI ở §1 dưới đây vẫn là **ĐÍCH** của bản ánh xạ (cột RI), ⛔ còn là điều kiện đầu vào. Dòng 2 của bảng §0 *("Chủ tự chuẩn bị 4 tệp RI")* được thay: xem `AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html` §4.5.1.4.
> **Giai đoạn 1 của `WO-391`** *(orchestrator 30/11: "trong chiều nay phải xong được luồng cơ bản")*. Tệp ngắn này là **nguồn duy nhất cho lược đồ 4 CSV và khuôn đầu ra**. `WO-395` (`isp/RI9`) đọc nó để khớp lược đồ.
> Bản đầy đủ: `AP_FLS-Voi_v3.2.2_Quyet-chu-Vong-hoc_2026-11-30.html` §4.5.1–§4.5.5 (7 hình màn — chủ duyệt layout 30/11; vòng học §4.5.3.5) + `IncrementalStepPlan-FLS-Voi_v3.2.2.md`. *(v3.2.1 = bản chủ đã xem màn, đóng băng.)*
> ⭐ **Đã gấp quyết định chủ 30/11** (C1–C8, `QĐ-ITL-152`) — xem §0 ngay dưới. Hai tệp trên và tệp này nói cùng một lược đồ, cùng số đo.
> Đo **30/11** bằng SA chỉ-đọc (`spreadsheets.readonly`). Chỉ ghi **tên cột + số đếm**, ⛔ giá trị.
> *Rộng* = số ô của hàng tiêu đề, kể cả ô trống ở giữa. *Có tên* = số ô tiêu đề khác rỗng. Vị trí cột đánh số từ 0.

## 0. Chủ chốt 30/11

| # | Quyết định | Ảnh hưởng tới WO-395 |
|---|---|---|
| 1 | **P100 và FPS là một** — họ `FPS` = RI › `PM_Unpivot` | 4 họ = bank txns · FPS · PLT · H1000 |
| 2 | Chủ **tự chuẩn bị 4 tệp RI**; đầu ra = **ITL adjust + CCR THÁNG** (cột theo ngày trong tháng) | `CCR_<tháng>.csv` = một cột mỗi ngày |
| 3 | Chủ **tự chạy agent** · trần $1,50 / lô | — |
| 4 | Một lần tải = **một lô**; **A1 nhận họ**: vân tay tiêu đề trước, mô hình khi mơ hồ, kết quả kèm lý do | nhận họ theo nội dung, ⛔ theo tên tệp |
| 5 | **Thiếu ⇒ báo + mượn bản gần nhất trước đó** (H1000 / PLT theo tháng; dữ liệu ngày theo ngày) — cờ **MƯỢN** trên đầu ra, ghi nguồn + vân tay bản mượn, ⛔ có bản trước ⇒ ĐỎ có tên | ⛔ coi thiếu là 0 |
| 6 | Vòng này là **test**, **2 mô hình**: Sonnet 5.5 · Opus 5.5 — fleet eval để sau | X5 dời sang giai đoạn sau |
| 7 | 95 % / 50 % · G1 · cột `Email cấp quản lý/ liên quan PI` vào `PM_COT_RIENG_TU` · **xử lý một ngày ≤ 5 phút** | bỏ thêm cột email thứ hai |
| 8 | **Một tài khoản chung** `HondurasGesha`; SSO + vai để sau | — |
| 9 | ⛔ tệp thứ 5 ⇒ EBT · EBA · DIF **"chưa đo được"** (⛔ 0) · bỏ 2024-10..12 khỏi bộ thử | CCR: hàng Treasury/DIF = chữ `chưa đo được` |
| 10 | **PLT = tệp chủ tải** (⛔ MID 3); chủ chịu trách nhiệm nguồn là số thô | lược đồ PLT lấy theo tệp chủ — §1 chỉ còn là tham khảo |
| 11 | Recall A2.04 sau WO-379 = 0,0–0,033 (bar 0 đạt) — **chủ chấp nhận**; agent học dần từ lịch sử nối của người + bộ luật nối chủ sẽ gửi (`QĐ-ITL-153`) | hàng *Có đề xuất* cho ghép giao dịch ↔ lệnh gần rỗng ở vòng 1 — ⛔ coi là lỗi WO-395 |

## 1. Lược đồ 4 CSV đầu vào (đo)

| Họ | Workbook › tab nguồn | Hàng tiêu đề | Rộng · có tên | Dòng dữ liệu (đo ở đâu) |
|---|---|---|---|---|
| **bank txns** | `ITL I Input Transaction Ledger File 1/2 (RAW)` › `Transaction Mapping L1` | 3 | 38 · 36 | 14.265 (bước 05, 30/11 = canon 12.785 + loại 124 + rỗng 1.356) |
| bank (dạng 7, chấp nhận) | cùng workbook › `Transaction Original` · `[Importrange]1.2 Ledger 112` · `1.1 Ledger 111` | 2 | 7·7 · 8·8 · 9·9 | chưa đo |
| **FPS** (= P100) | cùng workbook › `[Importrange]PM_Unpivot` (+ `PE_Unpivot` 23·23 · `PI_Unpivot` 24·24) | 2 | 28 · 28 | PM 3.909 (bước 05) |
| **H1000** | `H1000 Ledger (APERO-HR Allocate HD_FS1)` › `1.3 Ledger NIS/INT/COM 2025` + `1.3 Ledger PIT 2025` | 3 | 37 · 37 (mỗi tab) | NIS 7.585 · PIT 2.520 (khuôn `hr_ledger_2025`, đo 19/11) |
| **PLT** | `[COPY] Report I General Ledger \| P&L Report` › `CFA2 \| MID 3 \| {GI,OMC,SC,PS} Platform Data Ledger` | 7 | 30 · 30 (GI · OMC) | chưa đo |

**Tên cột theo vị trí:**
- **bank L1** (hàng 3):
  - Cột 0–6 *(khoá giao dịch)*: `Ngày chứng từ` · `Số chứng từ` · `Diễn giải` · `Đơn vị tiền tệ` · `PS Nợ` · `PS Có` · `Tài khoản`.
  - Cột 7: `Loại giao dịch (Payment Type)`.
  - Cột 8–10: `ID PELine - Nội dung PE (Advance)` · `ID PELine - Nội dung PE (Urgent)` · `ID PILine - Nội dung PI`.
  - Cột 11: `Pháp nhân thanh toán`.
  - Cột 12–17: `ID PMSlip` · **`ID PMLine`** · `ID PESlip` · `ID PELine` · `ID PISlip` · `ID PILine`.
  - Cột 18–21: `Budget Code (HDCode)` · `Chủ dự toán (CDT1)` · `Chủ dự toán *` · `Status_Final`.
  - Cột 22–24: `Thời điểm bắt đầu sử dụng dịch vụ` · `Thời điểm kết thúc sử dụng dịch vụ` · `Mã đối tác (ID Payee)`.
  - Cột 25–26: *trống*.
  - Cột 27–28: `Thời điểm bắt đầu…` · `Thời điểm kết thúc…` (lần 2).
  - Cột 29–31: `File đính kèm: Hóa đơn` · `File đính kèm: Khác` · `Ghi chú (nếu có)`.
  - Cột 32: `LE`.
  - Cột 33–36: `MID I DoubleCheck LE` ×4.
  - Cột 37: `No`.
- **bank dạng 7**: đúng cột 0–6 của L1. `Ledger 112` có thêm `Source`; `Ledger 111` có thêm `Source` + `Number`.
- **PM_Unpivot** (hàng 2):
  - `Timestamp` · **`Email Address` ⛔ CẤM** *(bỏ TRƯỚC khi đọc giá trị — `PM_COT_RIENG_TU`; PI còn cột `Email cấp quản lý/ liên quan PI` cũng CẤM — C8 chốt 30/11)*.
  - `Loại giao dịch (Payment Type)` · 3 cột `ID PELine/PILine - Nội dung …` · `Pháp nhân thanh toán` · `Nội dung giao dịch nhập khi lập lệnh ở bank`.
  - `Đơn vị tiền tệ (Currency)` · `Tổng số tiền thanh toán (Transaction Amount)`.
  - `Ngân hàng` · `Chi nhánh` · `Số tài khoản` · `Tên tài khoản` · `Ghi chú (nếu có)`.
  - `ID PMSlip` · **`ID PMLine`** · `ID PESlip` · `ID PELine` · `ID PISlip` · `ID PILine`.
  - `Budget Code (HDCode)` · `Chủ dự toán (CDT1)` · `Chủ dự toán *`.
  - `Status_Final` · **`Reference number`** · `Status_Log` · `Check trùng ID PMLine`.
- **H1000** (hàng 3):
  - Cột 0–23 **trùng tên và thứ tự** với L1 0–23.
  - Cột 24–26: `File đính kèm: Hóa đơn` · `Khác` · `Ghi chú`.
  - Cột 27–31: lặp lại.
  - Cột 32: `LE`.
  - Cột 33–36: `MID I DoubleCheck LE` ×4.
  - ⇒ H1000 = dạng L1 bỏ `ID Payee` ⇒ dùng lại bộ đọc L1.
- **PLT MID 3** (hàng 7):
  - `Số chứng từ` · `Diễn giải` · `Tài khoản` · `Budget Code (HDCode)` · `Chủ dự toán CFA1 (CDT1)`.
  - `Thời điểm bắt đầu…` · `Thời điểm kết thúc…` · `Mã đối tác (ID Payee)` · `File đính kèm: Hóa đơn` · `Khác`.
  - `LE` · `No Transactions Per Vendor` · `ITL ID` · `Đơn vị tiền tệ`.
  - `PE Amount` · `PM Amount` · `PE Cash Date` · `PM Cash Date`.
  - 12 cột phân bổ: `CVL` · `COR` · `SHQ1` · `CSM` · `CAH` · `ASA`, mỗi pháp nhân hai cột PE / PM.
  - ⚠ Tab OMC ghi `Diễn OMCải` (lỗi tìm-thay của AS-IS).
  - ⚠ **MID 3 là tab ĐÃ TÍNH (đã phân bổ)**, không phải nguồn thô. Nguồn thô (Looker GI · OMC · SC · PS) chưa đo ⇒ câu C5.

**Luật đọc chung:**
- Tìm hàng tiêu đề bằng vân tay (tập tên cột) trong 10 hàng đầu. ⛔ Cố định số hàng: tệp CSV xuất từ tab giữ cả các hàng phía trên tiêu đề.
- Tệp có tên cột trùng (L1, H1000) ⇒ đọc theo vị trí sau khi đã khớp vân tay.
- Workbook RI có **16** tab, trong đó **0** tab H1000/PLT ⇒ CSV "RI" chỉ chở bank + FPS. H1000 và PLT là tệp riêng.

## 2. Khuôn đầu ra (đo)

**ITL adjust**, theo khuôn `ITL I Input Transaction Ledger File 2/2 (ADJUSTED)` › `ITL Ledge`. Tiêu đề nằm ở hai hàng 7–8; đo được hàng 7 có 25 ô có tên, hàng 8 có 29 ô có tên.
- **A–G** *(khoá)*: `Ngày chứng từ` · `Số chứng từ` · `Diễn giải` · `Đơn vị tiền tệ` · `PS Nợ` · `PS Có` · `Tài khoản`.
- **H–O**: `Loại giao dịch (Payment Type)` · `Budget Code (HDCode)` · `Chủ dự toán (CDT1)` · `Thời điểm bắt đầu…` · `Thời điểm kết thúc…` · `Mã đối tác (ID Payee)` · `File đính kèm: Hóa đơn` · `File đính kèm: Khác`.
- **P** `LE` · **Q** `No` · **R** `ITL ID` (hàng 8: `Formual`).
- **S–AT**: **7 khối × 4 cột** (`Classifying` · `Manual input` · `MID` · `Final`) = 28 cột. Thứ tự khối:

| Khối | Cột |
|---|---|
| hd | S–V |
| pay_type | W–Z |
| cdt1 | AA–AD |
| svc_start | AE–AH |
| svc_end | AI–AL |
| id_payee | AM–AP |
| invoice | AQ–AT |

- Tệp `ITL_ADJUST_<tháng>.csv` = A–R + S–AT. Dòng ghép với đáp án bằng `_bo_ba_hd1.khoa_ghep` (sha256 của Số CT · PS Nợ · PS Có · TK · tiền tệ đã chuẩn hoá). Trên bộ tháng, cách ghép này ghép được 12.909/12.909 dòng.

**CCR tháng**, theo khuôn `A-CCR_V2_Working` › `2. CCR` (một cột mỗi ngày trong tháng):
- Ma trận (thực thể × ngân hàng × tiền tệ × loại TK) × ngày.
- Vùng `A1:ABM240`, API trả 236 hàng × 741 cột.
- Hàng **`DIF = Treasury - Accounting`** là hàng **236**, ⛔ 226 (THANG-02).
- Phía Accounting = số dư đầu + Σ Nợ − Σ Có lấy từ sổ.
- Phía Treasury = số dư sao kê. Số dư này **không có trong 4 CSV**; vòng này ⛔ tệp thứ 5 ⇒ hàng EBT · EBA · DIF ghi `chưa đo được` (⛔ 0).
- Giao dịch CCR: `Bank Transactions` / `Cash Ledger Transactions`. 7 cột đầu: `Transaction date` · `Description` · `Currency` · `Debit` · `Credit` · `Reference number` · `Source` (= `fls.adapters.sao_ke.KHUON_RA[:7]`).
- Tệp `CCR_<tháng>.csv`: các cột nhãn + một cột cho mỗi ngày + hàng EBT · EBA · DIF (`chưa đo được` vòng này).
- Tệp `ITL_ADJUST_<tháng>.csv` thêm **cột cờ** (`MUON` khi dòng dựng trên bản mượn).

## 3. Luồng cơ bản — bước · màn · ai

| # | Ai | Làm gì · ở đâu | Hệ thống làm | Đầu ra |
|---|---|---|---|---|
| 1 | chủ (tài khoản chung) | `④ Nạp nguồn · F04` › thẻ **Tải CSV** › `Chọn tệp…` (n tệp, một kỳ) | A1 nhận họ (vân tay trước, mô hình khi mơ hồ) · soát T1–T8 · bỏ cột cấm trước khi đọc giá trị · thiếu họ ⇒ báo + mượn bản trước | báo cáo soát: luật · họ · nhận bởi · số |
| 2 | chủ | `Nạp lô` | ảnh chỉ-thêm (`lo_id` + vân tay; nạp lại cùng tệp ⇒ `khong_doi`) → `fls_itl` `ON CONFLICT DO NOTHING` | lô # ĐÃ NẠP |
| 3 | chủ | `Chạy agent` | Cloud Run **Job** `--lo` (⛔ chạy trong HTTP): A1 → A2 → A3 → A4. Engine giữ ô tất định; A3 đề xuất ô engine để trống; A4 soát + chặn ca phải-để-người | lượt CHO → CHAY → XONG / LOI(bước) |
| 4 | chủ | **F10 Duyệt lô**: mỗi khối có ba cột engine · agent · người; `Nhận` / `Sửa…` / `Bỏ` | mỗi cú bấm là một lần ghi `ghi_tay.py` (actor từ danh tính); ⛔ UPDATE `fls_itl` | giá trị người hiện hành |
| 5 | chủ | `Ký lô` → F08 `Ký tháng` (tỷ giá) → `Ký kỳ` — cùng tài khoản chung | khoá khi còn ô cần người hoặc A4 ĐỎ | kỳ đã ký |
| 6 | chủ | `⑦ Duyệt lô · F10` › `Đầu ra` › `Tải ITL adjust` · `CCR tháng` → `Ký bản` | xuất theo khuôn §2 (cờ MƯỢN); bản ký `IX.CCR` theo tháng | `ITL_ADJUST_<tháng>.csv` · `CCR_<tháng>.csv` |

- Mức bản đầu: **G1** — agent gợi ý, người giữ hoặc sửa.
- `WO-395` là bản **G0 tay** của bước 1–3 + 6, chạy bằng lệnh: `tools/xuat_ri_csv.py` → `tools/chay_ri_thang.py`. Bản này chưa có màn và chưa có ký.

## 4. Cách ly chống overfit — luật bắt buộc

Lời chủ 30/11: lo agent *"overfit với data quá khứ"*.

| | Luật | Đo |
|---|---|---|
| **CL1** | Một lượt chạy thật chỉ đọc **đầu vào của lô** (4 CSV) + **config có hiệu lực ≤ tháng của lô** (IX.* theo `hieu_luc_tu`). ⛔ ảnh đóng băng `tests/fixture/**` · ⛔ đáp án (`ITL Ledge` Final · `2. CCR`) · ⛔ dữ liệu của tháng sau | bài canh: chạy trong thư mục rỗng chỉ có 4 CSV + kho config ⇒ chạy được. Đếm số lần mở tệp ngoài danh sách cho phép = 0 |
| **CL2** | Lời gọi mô hình ⛔ chứa cột/tệp đáp án (như AC-4 của WO-375: 0/1.859 dấu) | đếm dấu = 0 |
| **CL3** | So với đáp án **chỉ sau khi chạy xong**, ở một tiến trình riêng | đầu ra được ghi trước, phép so đọc sau |
| **CL4** | Few-shot / skill ⛔ chứa dòng của tháng đang thử | băm dòng ví dụ ∩ băm dòng tháng = ∅ |

## 5. Thước "xong" — đo trên tháng

| Mã | Đo | `mong` (chủ chốt — khuyến nghị) | Nền hôm nay |
|---|---|---|---|
| X1 | ô ITL adjust khớp kế toán, theo khối (hd · cdt1 · pay_type trước), **theo từng mô hình** (Sonnet 5.5 · Opus 5.5) | đề xuất khớp ≥ **95 %** · phủ ≥ **50 %** số ô engine để trống (DECIDED 30/11) | engine khớp 15.798/90.258 (17,5 %) · ô trống 74.385 · đợt 1 có 29.878 ô trống |
| X2 | ca phải-để-người bị tự nối | **0** | G0 bóng: 8–13 ca mỗi bể; WO-379: 0 với mô hình giả |
| X3 | ô engine đã khớp bị đổi | **0** (ngoài 1 lệch đã biết: cdt1, 2025-01) | 1 |
| X4 | CCR tháng: Accounting khớp sổ từng ngày; vòng này EBT/EBA/DIF = `chưa đo được` ở 100 % ô (⛔ 0) | **100 %** | DIF 695/695 (bộ tháng, có Treasury) |
| X6 | xử lý dữ liệu **một ngày** (nạp + A1–A4) | **≤ 5 phút** (DECIDED 30/11) | chưa đo |
| X7 | luật mượn: dòng cờ MƯỢN = dòng bản mượn; lô ⛔ có bản trước ⇒ ĐỎ có tên | **100 %** | chưa đo |
| X5 *(PROPOSED — giai đoạn sau, chủ 30/11: vòng này là test)* | **fleet eval nhiều vòng, theo mô hình**: N vòng mỗi mô hình mỗi tháng → in trung bình · độ lệch chuẩn · min theo khối | N = **5** vòng · độ lệch chuẩn của X1 ≤ **3 điểm %** · min ≥ ngưỡng X1 − 5 | vòng thật mới có 1 (29/11) |

- Mọi phép đo in **mẫu số** trước. Mẫu số = 0 ⇒ ĐỎ (Đ3).
- Phép không đo được ⇒ ĐỎ (Đ5).
- Tháng thử khuyến nghị: **2025-03 · 2025-12 · 2026-10**. Chủ muốn thử **tháng 9** trước (WO-395) ⇒ thêm `2026-09`.

## 6. Câu chủ — ĐÃ CHỐT 30/11

C1 95 % / 50 % + ≤ 5 phút / một ngày · C2 một lô = n tệp, A1 nhận họ · C3 nút `Chạy agent`, chủ bấm, $1,50 / lô · C4 một tài khoản chung (SSO + vai sau) · C5 nạp tệp PLT chủ tải · C6 G1 · C7 vòng này ⛔ tệp thứ 5 ⇒ `chưa đo được` · C8 cột email PI vào `PM_COT_RIENG_TU`. Chi tiết + phương án bị bác: AP v3.2.1 §4.5.1.1 · §4.5.5.4 · `QĐ-ITL-152`.
