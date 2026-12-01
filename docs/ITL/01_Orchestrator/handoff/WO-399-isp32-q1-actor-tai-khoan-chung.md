# WO-399 — ISP v3.2.2 · Step 16 · **Q1**: actor = tài khoản đăng nhập `/login` (một tài khoản chung)

| | |
|---|---|
| **Trạng thái** | `CHO_TEST` — 30/11 *(bàn giao [`BG-400`](BG-400-ban-giao-wo-399.md); trước: `MO` → `DANG_LAM`)* |
| **Phát bởi** | orchestrator · 2026-11-30 *(chủ duyệt AP v3.2.2 + ISP v3.2.2 · chọn phương án **B** = theo đúng thứ tự ISP)* |
| **Nhận** | `fls-dev` làn BE — phiên cloud Sonnet 5.5 · effort xhigh · nhánh `claude/bold-galileo-zukpaf-isp/Q1` (nền = nhánh làm việc `98aeeff` trở đi) |
| **Dải phiếu** | `BG-400` · `KQ-401` (R1) · `KQ-402` (R2 cuối). Số trống kế tiếp: **403** |

## Vì sao
- ISP v3.2.2 Step 16 · Q1 — wave 1, **0 phụ thuộc**, trạng thái `ready`. Quyết chủ 30/11 (C4, `QĐ-ITL-152`): *"Tạm bỏ qua email duyệt, chỉ dùng 1 account GM (HondurasGesha), sau tôi sẽ phân quyền qua SSO sau."*
- Bước nuôi K1 (ký lô · ký kỳ) và R2 (Nhận · Sửa · Bỏ) — đều cần actor đúng.

## Tiêu chí nghiệm thu *(= ISP §Step 16 mục 6 · 8)*
| AC | Mong |
|---|---|
| Q1-1 | phiên `/login` đang có ⇒ mọi tuyến GHI (lớp sửa `ghi_tay` · ký C7/F5 · C13/F7 · tuyến ký sẵn có) ghi actor = **tên tài khoản phiên** (bài dùng tên giả; ⛔ ghim tên thật trong repo nếu bài không cần) |
| Q1-2 | chế độ `doc` ⇒ **403** ở MỌI tuyến ghi — bài liệt kê tuyến ghi từ `fls/api/bang_tuyen.py` (đếm, ⛔ danh sách gõ tay lệch được) |
| Q1-3 | bài canh: ⛔ email trong `fls_adjustment.actor` cho hàng MỚI; hàng cũ chỉ-thêm ⛔ sửa (`D6` — ghi số hàng cũ mang email ở BG, CHỈ số đếm) |
| UI | F04/F10 hiện tên tài khoản góc phải (nếu khung đã có chỗ — ⛔ dựng màn mới ở bước này) |
| Cổng | TDD (ĐỎ trước) · mỗi bài canh chứng minh ĐỎ bằng đột biến (Đ5) · sàn = thu thập thật + bài ghim cùng commit · `--duong-nen` ĐẠT trên cụm riêng (**⛔ 5433**) · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` · `quet_pii_repo` 0 |

## Luật
⛔ bảng vai / SSO (PROPOSED giai đoạn sau) · ⛔ GCP thật · ⛔ khoá/mật khẩu/email thật vào repo · ⛔ `docker compose down` · ⛔ sửa `tests/nghiem_thu/` · sổ phát hiện 10 cột · Đ1–Đ5.

## Nhật ký
| Ngày | Ai | Việc |
|---|---|---|
| 30/11 | `fls-dev` | `MO` → `DANG_LAM`: cụm PG 5436; đọc WO + ISP Step 16 + AP §4.5.4.4 + lớp `/login` (`cong_iap.py`, `dang_nhap.py`) + `ghi_tay` ⇒ phát hiện: handler đã `actor=yc.actor`, cầu nối cổng→cửa còn thiếu (BG-400 §G1) |
| 30/11 | `fls-dev` | `DANG_LAM` → `CHO_TEST`: `BG-400` — mã + bài `71d5a99`; +19 bài; đột biến 21/21; `--duong-nen --cong 5436` `KẾT: ĐẠT` (28 = 28 · 5613/690); sàn 5594 → 5613 |
| 30/11 | `fls-dev` | Vòng sửa sau R1 `KQ-401` (TRƯỚC: 1 CHẶN · 1 NÊN SỬA · 7 GHI NHẬN): gộp `origin/claude/bold-galileo-zukpaf` ⇒ `78b7a29`; mã `8b03fb7`; +37 bài (56); `--duong-nen --cong 5436` `KẾT: ĐẠT` (28 = 28 · 5703/690); sàn 5666 → 5703 — `BG-400` §"Vòng sửa sau R1" |
