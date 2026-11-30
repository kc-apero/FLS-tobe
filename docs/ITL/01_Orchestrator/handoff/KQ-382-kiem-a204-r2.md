NHÁP — tạm dừng 30/11, chưa kết luận

# KQ-382 — R2 cuối `WO-379` · A2.04 *(NHÁP)*

| | |
|---|---|
| **Thuộc** | `BG-380` §G/§H · vòng sửa sau `KQ-381` |
| **Kiểm** | `fls-test` · 2026-11-30 · `isp/A204` ngọn `fbf3cea` *(mã `2323603`)* · cụm PG 16 cổng 5446 |
| **Phán quyết** | **CHƯA KẾT LUẬN** — tạm dừng theo lời chủ 30/11 *(chờ AP + ISP xong)* |

## Đã soát
- **Cây gộp thử** `thu/A204` *(nhánh làm việc `ff46b66` + `isp/A204`)*: xung đột **2 tệp** — `tools/dung_moi_truong_isp.sh` (sàn) · `tests/test_dung_moi_truong_isp.py` (bài ghim sàn). Gộp tay: giữ bản nhánh làm việc (5594, đã có `isp/OR`) rồi đặt sàn = thu thập thật cây gộp = **5657** (5594 + 63 bài A204) · web **690**.
- `kiem_tai_lieu` trên cây gộp: **K1–K6 OK** *(564 tệp · 3247 bảng)* ⇒ `A204-R1-06` **HẾT** (1/1). · `lint-imports` **11 kept**.
- Đọc mã `chuoi.py` vòng sửa: `-02` (`_cap_khoa` · `parse_constant`, cả `json.loads` lẫn quét khối) · `-03` (`RecursionError` ⇒ `LoiDocJson` có hình dạng) · `-04` (lọc đầu ra theo lô + `bo_ngoai_lo`) — đúng ý, chưa phát hiện lỗi.

## Chưa làm
- Đường nền `--duong-nen --cong 5446` *(bị dừng giữa chừng, ⛔ có số — không dùng)* · web · `quet_pii_repo` · `git status` sau.
- Đột biến K1–K8 *(script ngoài repo; ⛔ có kết quả; mã đã trả nguyên, `git status` = 0)*.
- Bài mô hình giả "nối hết" ⇒ phải-người/L3 = 0 trên cây gộp · soát R1-01 mọi nhánh `LoiDocJson`.
- Chưa thêm hàng sổ — chưa có phát hiện mới.
