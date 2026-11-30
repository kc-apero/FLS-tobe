# WO-403 — AP v3.2.3 + ISP v3.2.3: **A1 nhận TỆP GỐC → bản ánh xạ (mô hình đề xuất · người duyệt) → MÃ chuẩn hoá về RI → A4 đối chiếu tổng**

| | |
|---|---|
| **Trạng thái** | `MO` — 30/11 |
| **Phát bởi** | orchestrator · 2026-11-30 |
| **Nhận** | `fls-ba` — phiên cloud Sonnet 5.5 · effort xhigh · nhánh `claude/bold-galileo-zukpaf-isp/AP323` (nền = nhánh làm việc `3283ab2` trở đi) |
| **Dải phiếu** | `BG-404` · `KQ-405` (R1) · `KQ-406` (R2 cuối). Số trống kế tiếp: **407** |

## Vì sao — lời chủ 30/11 (nguyên văn)
> *"agent 1 xử lý việc này, tôi sẽ đưa lên các file như vậy và agents phải xử lý, duỗi và đưa về đúng định dạng. Đó là mục đích của agents 1. Tại sao không đưa agents 1 xử lý?"* ⇒ orchestrator trình 3 phương án ⇒ chủ: *"Đồng ý phương án A"*.

**Phương án A (chủ chốt):** khuôn tệp gốc MỚI ⇒ **A1 (mô hình) đề xuất bản ánh xạ** cột gốc → cột RI + cách đọc ngày + **quy tắc dấu**, có lý do ⇒ **người duyệt MỘT lần** ⇒ lưu có phiên bản + vân tay khuôn ⇒ mỗi lô **MÃ tất định** áp bản ánh xạ đã duyệt ⇒ **A4 đối chiếu** Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá. **Số tiền ⛔ bao giờ đi qua mô hình.** Phương án bị bác: B *(A1 đọc từng dòng và tự viết dòng RI — tiền/dấu qua mô hình, bất định, tốn token theo dòng)* · C *(giữ QĐ-ITL-109, kế toán tự xuất tab RI)*.

**Bài học áp vào (đo hôm nay):** A2.04 — bar "0 ca phải-người bị nối" ⛔ giao được cho prompt ⇒ chặn bằng MÃ (WO-379). Ở đây bar là **dấu tiền** (`QĐ-ITL-109`: 23 phép đổi dấu `× (−1)`, sai một phép là sai DẤU tiền).

## Đo trước khi giao (Đ1)
Lượt GIẢ R0 của chủ 30/11 trên **4 tệp gốc** tháng 9 ⇒ cả 4 `R-NHAN-HO-01` (⛔ khớp vân tay RI nào):

| tệp chủ tải | họ gần nhất · khớp | thiếu (so khuôn RI) |
|---|---|---|
| `Bank Transactions_Sep26 - Bank Transactions.csv` | p100 · 14 % | toàn bộ KEY7 (`Ngày chứng từ` · `Số chứng từ` · `Diễn giải` · `PS Nợ` · `PS Có` …) |
| `Cash Ledger txns - Cash Ledger Transactions.csv` | p100 · 14 % | như trên |
| `HR - H1350 H1360 _ 2026-9 - H1350.Payroll.csv` | bank · 0 % | khuôn bảng lương khác hẳn |
| `so-chi-pm-30-11-26-15-39.csv` *(bản xuất từ chính FLS)* | h1000 · 10 % | `Timestamp` · `ID PMSlip` · `Status_Final` … |

PLT: chủ **⛔ có tệp gốc** nào cho 09/2026. Tên cột thật của 4 tệp: chủ sẽ gửi (orchestrator chuyển) — ⛔ đoán; trong lúc chờ, đo được gì từ repo thì đo (bản xuất `so-chi-pm` do FLS sinh ⇒ tiêu đề nằm trong mã; 60 phép chuẩn hoá đã đo ở `QĐ-ITL-109` / `GAP-SCR-11` / chú thích `tools/`).

## Việc
1. **AP v3.2.3** (§A.16: v3.2.2 đóng băng, dòng `Changes in v3.2.3`, báo diff băm từng đơn vị): đổi vai **A1** (nay = nhận tệp gốc · nhận khuôn · đề xuất ánh xạ) · vòng đời bản ánh xạ (đề xuất → duyệt → phiên bản → áp tất định → đối chiếu) · `QĐ-ITL-154` thay **một phần** `QĐ-ITL-109` (ghi rõ phần nào còn hiệu lực) · màn: trạng thái "khuôn mới — chờ duyệt ánh xạ" ở F04 Tải lô + **màn duyệt ánh xạ** (SVG theo khung `fls/web/tep/`, dữ liệu GIẢ) · UF-3 thêm bước · AC mới: ① 0 giá trị tiền trong đầu ra mô hình (bài canh) ② Σ Nợ/Σ Có/số dòng khớp TUYỆT ĐỐI gốc ↔ chuẩn hoá ③ mỗi quy tắc dấu có bài ④ khuôn đã duyệt mà tệp đổi tiêu đề ⇒ ĐỎ có tên, ⛔ áp im lặng ⑤ chống overfit: đề xuất ánh xạ chấm trên khuôn GIỮ RIÊNG (⛔ khuôn A1 đã thấy).
2. **ISP v3.2.3**: các bước mới sau R0 (đã gộp `7ae0917`), ≤ 4 h/bước, làn rõ, phụ thuộc + wave máy xếp; xếp lại T1/T1b cho khớp (T1b nay là A1 nhận khuôn + đề xuất). Ghim sha256 AP; `ap-isp-version-check` 0.
3. Câu cho chủ CHỈ khi thật cần, mỗi câu có khuyến nghị.

## Cổng
`ap-status-check` 0 · `toc-tree-check` 0 · `figure-section-check` 0 · `ap-isp-version-check` 0 · `kiem_tai_lieu` ĐẠT · `quet_pii_repo` 0 · hình mới chụp Playwright (deviceScaleFactor 1) + xem bằng mắt, chữ ⛔ tràn khung.

## Luật
⛔ viết mã hệ thống · ⛔ dữ liệu thật/tên người/số TK vào repo (tiêu đề cột thì được) · ⛔ tự đánh `approved` · Đ1–Đ5.

## Bổ sung 30/11 — lời chủ (nguyên văn, sau khi giao)
> *"kế toán vẫn upload lên các file mà họ có, thiếu hay cần bổ sung file gì để đạt được RI thì agents trả kết quả và họ sẽ bổ sung"*

⇒ thêm vào việc của A1 (phần chính, ⛔ chú thích): **báo cáo đủ/thiếu so với RI** theo họ × cột — cột nào do tệp nào + bản ánh xạ nào phủ, cột/kỳ nào **THIẾU** kèm lời yêu cầu cụ thể (họ · cột · cần tệp/tab gì); phủ cột tính bằng MÃ, mô hình chỉ đề xuất tệp nguồn có thể lấp chỗ thiếu (có lý do). Vòng: tải → A1 báo → kế toán **bổ sung tệp vào CÙNG lô** (chỉ-thêm, vân tay lại) → A1 báo lại → chỉ khi đủ (hoặc thiếu được luật mượn phủ, có cờ) lô mới vào chuỗi. Màn F04 Tải lô: danh sách đủ/thiếu theo họ/cột + nút `Bổ sung tệp`; trạng thái `thiếu` · `chờ duyệt ánh xạ` · `đủ` · `đủ-nhờ-mượn`. AC: mỗi dòng THIẾU nêu họ + cột + cần tải gì; lô còn thiếu cột bắt buộc ⇒ ⛔ chạy chuỗi; tải bổ sung giữ lịch sử.
