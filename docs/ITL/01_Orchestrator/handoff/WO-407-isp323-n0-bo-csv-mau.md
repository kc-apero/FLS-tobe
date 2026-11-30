# WO-407 — ISP v3.2.3 · Step 1 · **N0**: bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật)

| | |
|---|---|
| **Trạng thái** | `CHO_TEST` — 30/11 *(Dev bàn giao [`BG-408`](BG-408-ban-giao-wo-407.md); R1 → `KQ-409`)* |
| **Phát bởi** | orchestrator · 2026-11-30 *(chủ duyệt AP v3.2.3 + ISP v3.2.3: "duyệt AP và bắt đầu triển khai, đồng ý khuyến nghị")* |
| **Nhận** | `fls-dev` làn DATA — phiên cloud Sonnet 5.5 · effort xhigh · nhánh `claude/bold-galileo-zukpaf-isp/N0` (nền = nhánh làm việc `ad55a29` trở đi — đã có R0) |
| **Dải phiếu** | `BG-408` · `KQ-409` (R1) · `KQ-410` (R2 cuối). Số trống kế tiếp: **411** |

## Vì sao
ISP v3.2.3 `## Step 1 · N0` — bước kế trên đường găng sau R0 (`R0 → N0 → T1 → T2 → T5 → J1 → …`). Đặc tả đầy đủ (mục 1–8, N0-1…3): ISP v3.2.3 trên nhánh `claude/bold-galileo-zukpaf-isp/AP323` (sẽ gộp vào nhánh làm việc).

## Thêm của orchestrator (Đ1 — ⛔ hai nguồn sự thật)
- R0 đã có `tools/sinh_lo_gia.py` (lô GIẢ 4 họ) + vân tay tiêu đề `LUAT_NHAN` trong `tools/ri_thang.py`. N0 **dùng lại / chuyển về một chỗ**: bản khai họ + vân tay sống ở `fls/nap_csv/khai_ho.py` (dữ liệu, ⛔ logic), `tools/ri_thang.py` import từ đó (bài chứng minh MỘT bản khai — R0 đã có bài `test_CHI_MOT_BAN_KHAI_ANH_XA`, theo cùng khuôn).
- Tên cột = đúng chữ đã đo (AP §4.5.2.1 · docstring `tools/ri_thang.py`); giá trị TỔNG HỢP tất định; sinh lại 2 lần ⇒ cùng sha256.

## Tiêu chí nghiệm thu
N0-1 · N0-2 · N0-3 của ISP + mỗi bài canh chứng minh ĐỎ bằng đột biến (Đ5) + sàn = thu thập thật + `--duong-nen` ĐẠT (cụm riêng, ⛔ 5433) · `kiem_tai_lieu` · `lint-imports` · `quet_pii_repo` 0.

## Luật
⛔ giá trị thật/tên người/số TK · ⛔ đọc Sheets · ⛔ `docker compose down` · ⛔ sửa `tests/nghiem_thu/` · sổ phát hiện 10 cột · Đ1–Đ5.
