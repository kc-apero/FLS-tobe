# KQ-381 — kiểm R1 `WO-379` · A2.04 chặn tất định ca phải-để-người / L3

| | |
|---|---|
| **Thuộc** | `BG-380` |
| **Kiểm bởi** | `fls-test` · 2026-11-30 · `isp/A204` ngọn `1c8cfa9` *(mã `23ad0bd`)* · cụm PG 16 cổng **5445** |
| **Phán quyết** | **ĐẠT CÓ ĐIỀU KIỆN** — **0 CHẶN · 1 NÊN SỬA · 6 GHI NHẬN** *(sổ `SO_PHAT_HIEN_ISP-3.1_A204.md` v0.1)* |

> Vai KIỂM: ⛔ sửa mã · ⛔ API thật · ⛔ GCP. Probe ngoài repo.

## Kết quả theo trọng tâm
1. **Luật nhóm + chặn**: nguồn `pm_join` tất định; mô hình giả "nối hết" + 5 hạt ngẫu nhiên × bể A·B + bể dựng = 21 lượt ⇒ **phải-người bị nối 0 · L3 0**; đầu ra bị bỏ A 38 · B 40.
2. **Yêu cầu gửi đi**: ca chặn **0** · `.hinh` **0** · `noi_dung` chặn **0** · PM riêng ca chặn **0**.
3. **JSON**: 15 ca tự viết — **13/15** theo hợp đồng *(7 nhận + 6 ĐỎ có hình dạng, 0 rò)*; 2 ngoài hợp đồng *(khoá trùng, NaN)* + `RecursionError` ⇒ `-02/-03` GHI NHẬN.
4. **Lô**: 65 ca ⇒ `[20,20,20,5]`; lô 3 lỗi ⇒ cả bước ĐỎ `lô 3/4`, `ra=None` (3/3 kiểu).
5. **`kiem_tai_lieu`**: 1 lỗi có sẵn từ `4f8f6a9` (`isp/OR`) — ⛔ tính cho A204 (`-06`).
6. **Đột biến**: **14/15** CẮN; sống N7 ⇒ `A204-R1-01` NÊN SỬA (bài canh rỗng, mã đúng).
7. **Cổng**: đường nền 28 = 28 · 5547 · web 3 = 3 · 690 · `git status` 0 · `lint-imports` 11 kept · PII 0.

⚠ Bộ tháng GIẢ ⛔ đo được (THANG chưa gộp) ⇒ `-05`. AC-4 (số THẬT) vẫn chờ chủ.

## Cho orchestrator
Bar 0 giữ bằng MÃ, không có CHẶN. Sửa `-01` (một bài) ở vòng kế, hoặc ghi lý do chấp nhận.
