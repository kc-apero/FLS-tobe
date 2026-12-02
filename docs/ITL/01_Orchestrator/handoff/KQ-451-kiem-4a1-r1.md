# KQ-451 — R1 · WO-449 · làn 4A1 (`BG-450` @ `12adc38`)

| | |
|---|---|
| **Kết** | **TRƯỢT** — P0 **1** · P1 **4** · P2 **5** |
| **Phát bởi** | `fls-test` / phiên REVIEW R1 (orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`) |
| **Báo cáo** | `docs/ITL/04_Test/review/R1_4A_4A1.md` |
| **Bài của làn** | `634 passed, 1 skipped` (19 tệp) · `lint-imports` 11 kept · `soi_bang_tuyen` 62/62 · `kiem_tai_lieu` ĐẠT · `kiem_thuyet_minh` 45/45 |
| **Đột biến (tôi chạy)** | 35 lượt · 32 chết · 3 sống (M17 · N6 · N10 ⇒ thiếu bài, ⛔ thiếu mã) |
| **Riêng tư** | 0 vi phạm C-04 (mọi giá trị bịa: `SYN…` · `FAKE-…` · `*@example.invalid`) |

## Phải sửa (vòng sửa → R2 = `KQ-452`)
| Mã | Việc | Ưu tiên |
|---|---|---|
| 4A1-R1-01 | Vân tay chung `bank`/`cash` (BG §8: cùng tiêu đề): tệp `cash` chủ chọn `cash` vẫn dùng bản `bank` đã duyệt ⇒ `Sổ` 112, 0 ĐỎ. R-HO-01 chỉ canh `RI_KHOP`, ⛔ canh `DA_DUYET`; duyệt bản cash ghi đè bản bank. Khuyến nghị: khoá bản = (vân tay, họ) + ĐỎ khi họ chọn ≠ họ của bản | **P0** |
| 4A1-R1-02 | A1-04: đường DUYỆT (`lo_repo.kiem_ban` · `chuan_hoa._kiem_ban`) nhận `Tài khoản` ← `TRICH`/`HANG`/`TRA` ⇒ XANH, `Mã TK` rỗng; chỉ `de_xuat.kiem_ban` chặn | P1 |
| 4A1-R1-03 | A1-09 `ID PMLine` trùng ⇒ ĐỎ: chưa có (p100 hai dòng cùng ID ⇒ XANH) dù BG ghi XONG việc 4 | P1 |
| 4A1-R1-04 | RI `2.500` (=2,5) bị `ri_thang.doc_tep` (đường `chay` hiện hành) đọc lại 2500, chỉ `mo_ho_so` (cảnh báo) — hồi quy do v2 | P1 |
| 4A1-R1-05 | Màn Giao dịch: Σ "sổ có cặp Nợ/Có" cộng `bank` + `cash` + `h1000` một ô/tiền tệ (H1000 ≡ bank lương, D1 ⛔ đếm hai lần); đột biến bỏ `h1000` SỐNG | P1 |

## Ghi nhận (P2 — backlog BG, ⛔ chặn gộp)
`R1-06` ba chỗ ⛔ bài (M17 · N6 · N10) · `R1-07` màn ⛔ ô `Loại sổ`/`Nhóm` + câu `R-ANHXA-09` sai nguyên nhân · `R1-08` A1-10 (khối No-sheet · báo thiếu sheet) · A1-11 (⛔ cột Budget Code ở `RI_PLT`) · A1-12 · `R1-09` đường `chay` cũ ⛔ nuốt `cash`/`pe`/`pi`/`h1000` mà nút Chạy vẫn mở · `R1-10` sàn `MONG_PYTEST_*` + `test_K1_*` skip.

## Đã kiểm ĐẠT
A1-04 phía ĐỀ XUẤT (`Tài khoản` CHON · `Mã TK` TRICH · `Sổ` theo họ; M6 · M14 · M16 chết) · A1-05 `dang_so` đọc theo bản duyệt, ô ngoài dạng ⇒ `R-ANHXA-08` (M1 · M11 · M12 chết; probe cột Nợ `US` + Có `VN` đọc đúng) · A1-06/07/08 đồng nhất thức (M2–M5 chết; probe 4 dòng) · A1-14…17 (M7–M10 chết) · A1-13 trần 20.000 · `DOI_HO` ⛔ đổi trạng thái · phím/sắp/lọc/số âm (N2 · N7 · N8 · N11–N13 chết) · `tu-choi` + hộp xác nhận (N1 · N17 chết) · 3 tuyến mới đủ ở `bang_tuyen` (62/62) · 6 nút mới đủ thuyết minh (45/45).

## Ghi chú giới hạn
`[Unverified]` điều kiện của P0 — hai sổ gốc THẬT cùng tiêu đề — là lời `BG-450 §8`; tôi ⛔ SA. Lỗ hổng "chọn họ ≠ họ của bản đã duyệt ⇒ ⛔ ĐỎ" tồn tại bất kể tiêu đề thật. Chưa chạy: `kiem_so_song` · `dong_bo_so_song` · `khop_owner --kiem` · `--duong-nen` toàn bộ (BG §5 đã đo).
