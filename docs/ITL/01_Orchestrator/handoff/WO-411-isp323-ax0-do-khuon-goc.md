# WO-411 — ISP v3.2.3 · Step 34 · **AX0**: đo bố cục 72 tab `R |` (sổ P100) bằng SA chỉ-đọc → khuôn thử `dev`/`giu_rieng` + đáp án

| | |
|---|---|
| **Trạng thái** | `MO` — 30/11 |
| **Phát bởi** | orchestrator · 2026-11-30 *(chủ duyệt AP v3.2.3 + ISP v3.2.3 — gộp `31fe037`, đóng dấu `a7cbbd2`)* |
| **Nhận** | `fls-dev` làn DATA — phiên cloud Sonnet 5.5 · **effort `high`** (quyết chủ 30/11: phiên DEV `high`, phiên KIỂM `xhigh`) · nhánh `claude/bold-galileo-zukpaf-isp/AX0` |
| **Dải phiếu** | `BG-412` · `KQ-413` (R1) · `KQ-414` (R2 cuối). Số trống kế tiếp: **415** |

## Vì sao
ISP v3.2.3 `## Step 34 · AX0` (đọc TRỌN: mục 1–8, AX0-1…6) — đáp án để chấm A1 đề xuất ánh xạ (AX10, AC30) lấy từ chính cặp tab thô `R |` ↔ khối chuẩn hoá cùng tab mà SA đã đọc được. **Bỏ** dòng *"⛔ chờ tiêu đề của chủ"* ở mục 5 ISP: chủ 30/11 *"tiêu đề thật để làm gì? … bộ RI hay ITL adjust 1/2 và 2/2 tôi đều share cho SA rồi"* — AX0 `ready`.

## Luật
CHỈ tên tab (đổi thành `K-nn`) · tên cột · số đếm vào repo — ⛔ giá trị ô, ⛔ số TK, ⛔ tên người (tên tab có số TK ⛔ in) · SA scope `spreadsheets.readonly` · ⛔ ghi Sheets · ⛔ khoá vào log/tệp · `docker compose down` ⛔ · ⛔ sửa `tests/nghiem_thu/` · sổ phát hiện 10 cột · Đ1–Đ5 (Đ3: 0 tab ⇒ ĐỎ).
