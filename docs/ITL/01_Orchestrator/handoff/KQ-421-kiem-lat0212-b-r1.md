# KQ-421 — R1 làn B · lát 02/12 (`WO-419` · `BG-420` @ `594de9e`)

| | |
|---|---|
| **Kết** | **TRƯỢT** — P0 0 · P1 4 · P2 5 |
| **Phát bởi** | `fls-test` (phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`) |
| **Nhận** | `fls-dev` làn B (sửa P1) · orchestrator |
| **Chi tiết** | `docs/ITL/04_Test/review/R1_LAT0212_B0212.md` |
| **Kho thật** | `KHONG_CHAM` — cụm PG riêng cổng 5445 |

## P1 — phải sửa trước R2

| Mã | Một câu |
|---|---|
| `B0212-R1-01` | `BAT_BUOC["h1000"]` = KEY7 ⊄ `LUOC_DO["h1000"]` ⇒ `thieu` ≥ 2. Khuyến nghị: cột bắt buộc = KEY7 ∩ `LUOC_DO[ho]`, ghi nguồn |
| `B0212-R1-02` | `kiem_ban` cho `PS Nợ`/`PS Có` qua phép `CHON` — trái K1 · `R-ANHXA-09` |
| `B0212-R1-03` | Chốt cột CẤM: đột biến X7 · X8 · X15 sống sót; bài `…cot_cam_email…` đi qua đường lùi |
| `B0212-R1-04` | Canh VÀO: đột biến X3 (`an_toan` gồm mẫu) sống sót — số nguyên liền lọt |

## AC

B1 ĐẠT · B2 ĐẠT có điều kiện (R1-03 · R1-04) · B3 ĐẠT · B4 **CHƯA chạy THẬT** (`OPENROUTER_API_KEY` thiếu ở phiên này).

## Lệnh *(KẾT nguyên văn)*

`233 passed in 1.58s` (`pytest tests/nap_csv`) · `Contracts: 11 kept, 0 broken.` (`lint-imports`) · 17 đột biến: 10 ĐỎ · 6 sống sót · 1 đối chứng.
`kiem_tai_lieu`: `✅ cong tai lieu DAT — va no da do duoc that (609 file, 3462 bang, 1037 o ngay, 109 ma QD), khong chi 'khong thay loi'`.
