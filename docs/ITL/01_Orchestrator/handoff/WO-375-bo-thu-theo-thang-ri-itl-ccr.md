# WO-375 — **bộ thử theo THÁNG** từ dữ liệu quá khứ (RI → ITL đã điều chỉnh → CCR) + chạy 4 agent Voi trên từng tháng

| | |
|---|---|
| **Trạng thái** | `MO` — 29/11 |
| **Phát bởi** | orchestrator · 2026-11-29 |
| **Nhận** | `fls-dev` làn DATA — phiên cloud Opus 5.5 · nhánh `claude/bold-galileo-zukpaf-isp/THANG` (nền = nhánh làm việc `d6fbb0e`; mã OpenRouter ở `isp/OR` chưa gộp — gộp `origin/claude/bold-galileo-zukpaf-isp/OR` vào nhánh bước nếu cần đường gọi `openrouter`) |
| **Dải phiếu** | `BG-376` · `KQ-377` (R1) · `KQ-378` (R2 cuối). Số trống kế tiếp sau dải: **379** |

## Vì sao — lời chủ 29/11
> *"ok, chạy tiếp. dùng tệp dữ liệu quá khứ để test, SA đã vào dc full data, đã có RI và ITL adjust và CCR tương ứng với RI đó. Tạo các bộ theo tháng đã có, test các agents. Check lại 4 agest đã đc nạp lên chưa? các bộ skilll nữa"*

Đo trước khi giao (orchestrator, 29/11):
- 4 agent + skill ở `fls/agent/skill/` = **4 thư mục × 5 tệp = 20 tệp**: mỗi agent 1 `00_he_thong.md` + 4 skill ⇒ **16 skill** = `lam` **11** (gọi mô hình) · `bong` **1** (`A2_PR_MAP/04_ghep_noi_dung` — G0 bóng) · `ma` **4** (A4 mã thuần). Thẻ + gói: `docs/ITL/06_Agent/A*.md` + `goi/A*.zip` (4/4).
- Vòng 1 THẬT 29/11 (OpenRouter, chủ chạy): cả 4 agent CHẠY — ô ĐỘC LẬP 557/557 · VÒNG TRÒN 74/74 · A4 4/4; ĐỎ có tên ở G0 A2.04 (2 ca phải-để-người bị nối).
- Hôm nay đo theo kỳ là theo **tổng đếm** (`voi_so_luong.json` `theo_ky` = **23** kỳ `2024-10` → `2026-08`) và theo gói HD2 — **chưa có** bộ thử khép kín *một tháng = đầu vào RI ⇒ đáp án ITL đã điều chỉnh + CCR* để chạy chuỗi agent và so TỪNG dòng/ô.

## Tiêu chí nghiệm thu
| AC | Mong | Cách đo |
|---|---|---|
| AC-1 · kiểm kê nguồn | Bảng THÁNG × nguồn: với mỗi tháng có trong RI, có/không có ITL đã điều chỉnh (adjusted) và CCR tương ứng — tên workbook/tab (⛔ giá trị), số dòng, khoá ghép RI ↔ ITL ↔ CCR (đo, ⛔ đoán — đọc `BA-05` DD-I04, `So-Doi-Chieu-ASIS-FLS.md`, `FLS-Duong-nap-Gsheet-vao-kho.html` + chú thích mã `tools/` trước — Đ1). Tháng thiếu một trong ba ⇒ liệt kê có tên, ⛔ dựng | bảng ở BG, số đếm hai chiều |
| AC-2 · bộ thử theo tháng | `tools/dung_bo_thang.py --doc-song [--thang YYYY-MM…]`: mỗi tháng đủ ba nguồn ⇒ một bộ `{dau_vao: RI_m, dap_an: {itl_adj_m, ccr_m}, van_tay, ngay_dong_bang}` lưu **NGOÀI repo** (thư mục 700, như bể giữ riêng `WO-338` — dữ liệu thật); trong repo CHỈ bản khai (tháng · số dòng · vân tay · nguồn). Chạy lại ⛔ nhân đôi; nguồn đổi ⇒ vân tay đổi ⇒ ĐỎ có tên. Quyền đọc sheet: `FLS_SHEETS_TOKEN` · `FLS_SHEETS_SA_JSON_TEP` · `FLS_GSHEETS_SA_JSON(_B64)` (như `dung_be_giu_rieng.py`) | pytest giả + 1 lượt đọc sống ở phiên (SA của môi trường) |
| AC-3 · chạy agent theo tháng | `tools/chay_thang_voi.py --bo <tháng…> [--that] [--tran-usd X]`: mỗi tháng chạy chuỗi A1 → A2 → A3 trên `dau_vao` ⇒ A4 so **từng dòng/ô** với `dap_an` (ITL đã điều chỉnh) + CCR; report MỘT trang: tháng × (dòng khớp / mẫu số · lệch có tên theo lớp · ca phải-để-người bị nối · token · USD + nhãn nguồn). Mặc định mô hình GIẢ/phát lại; `--that` theo đường `FLS_NHA_CUNG_CAP` + mọi chốt hiện hành (`FLS_CHO_GOI_API` · xác nhận dữ liệu · trần tổng + trần mỗi tháng; nhật ký mọi lối thoát) | pytest + chạy GIẢ trọn mọi tháng |
| AC-4 · không vòng tròn | đáp án lấy từ ITL đã điều chỉnh/CCR do NGƯỜI làm ⇒ agent ⛔ thấy đáp án (đo: dữ liệu đưa vào lời gọi mô hình ⛔ chứa cột/tệp đáp án — bài canh đếm); ô "vòng tròn" (đáp án sinh từ chính engine) tách riêng như report hiện có | pytest |
| AC-5 · an toàn | bộ tháng ⛔ vào repo (`quet_pii_repo` 0; bài canh đường lưu ngoài repo); report CHỈ số đếm + vân tay | pytest |
| AC-6 | `--duong-nen` ĐẠT (sàn = thu thập thật + bài ghim cùng commit; ⛔ cổng 5433) · `kiem_tai_lieu` · `lint-imports` · `requirements.txt` đủ | `--duong-nen` |

## Câu cho chủ (Dev ghi ở BG)
- **C1** chạy THẬT bao nhiêu tháng trước (khuyến nghị 3 tháng — 1 tháng cũ · 1 giữa · 1 gần nhất) và trần USD mỗi tháng.
- **C2** tháng nào thiếu ITL đã điều chỉnh hoặc CCR (AC-1) — chủ bổ sung nguồn hay bỏ.

## Luật
⛔ ghi sheet · ⛔ ghi kho thật · ⛔ khoá/dữ liệu thật vào repo · ⛔ gọi API thật ở phiên cloud (chủ chạy `--that`) · ⛔ `docker compose down` · ⛔ sửa `tests/nghiem_thu/` · sổ phát hiện 10 cột · Đ1–Đ5.
