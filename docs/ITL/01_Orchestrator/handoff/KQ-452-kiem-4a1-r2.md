# KQ-452 — R2 · WO-449 · làn 4A1 (phần sửa của `KQ-451` · cây `19a6380`)

| | |
|---|---|
| **Kết** | **ĐẠT** — P0 **0** · P1 **0** · P2 mới **5** (`R2-01` … `R2-05`) · P2 cũ còn mở **4** (`R1-07` phần ô chọn · `R1-08` · `R1-09` · `R1-10`) |
| **Phát bởi** | `fls-test` / phiên REVIEW R2 (orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`) |
| **Báo cáo** | `docs/ITL/04_Test/review/R2_4A_4A1.md` |
| **Phạm vi** | `git diff 925d3ab...origin/claude/bold-galileo-zukpaf-isp/4A1` (`40ed778`: 32 tệp · +878/−124) + `19a6380` (BG-450 "Vòng sửa sau R1" · hợp đồng 07 · gộp `1a8e958` + `a16df46`) |
| **Bài của làn** | `702 passed` (23 tệp, `40ed778`) · `769 passed` (sau kéo `19a6380`) |
| **Hồi quy rộng** | `nap_csv·agent·api·repo·db·S0`: `7 failed, 2553 passed, 14 errors` · `web`: `3 failed, 724 passed` — 23/23 node đỏ ngoài `test_S0_R3_02` có trong `duong_nen_bai_do.txt`; `test_S0_R3_02` = sàn `MONG_PYTEST_*` (`R1-10`, orchestrator nâng khi gộp) |
| **Đột biến (tôi chạy)** | 30 lượt · 29 chết · 1 sống (M25: JS in Σ chỉ họ đầu ⇒ `R2-01`). Lượt đầu bị nhiễu bởi `.pyc` cũ của chính harness tôi (M19 cùng kích thước) ⇒ bỏ, chạy lại với `-B` + nền XANH khai trước (8/8) |
| **Riêng tư** | 0 vi phạm C-04 (`FT\d{5,}` 0 · e-mail 0 · ≥ 9 chữ số 0 · URL 0 · Source chỉ `SYN…`) |

## Mỗi mã R1 P0/P1
| Mã | Kết |
|---|---|
| 4A1-R1-01 (P0) | **ĐÃ SỬA ĐÚNG** — khoá (họ, vân tay) · `IX.ANHXA:<họ>:<vân tay>` · bản cũ ⛔ họ ⇒ bank · `nhan` chỉ áp cùng họ · hoà bank/cash ⇒ tên tệp, ⛔ khớp ⇒ `R-HO-02` · R-HO-01 canh `DA_DUYET` · `tu-choi` ≥ 2 họ thiếu `ho` ⇒ `400` · probe ca R1: `ri {'bank.ri.csv': ['112']}` + `khuon_moi ['cash.csv']`; hai bản ⇒ `112`/`111` · M01–M12 chết 12/12 |
| 4A1-R1-02 (P1) | **ĐÃ SỬA ĐÚNG** — `lo_repo.py:147` + `chuan_hoa.py:115`; 6/6 biến thể bị chặn · M13–M16 chết (còn 3 lỗ P2: `R2-02`) |
| 4A1-R1-03 (P1) | **ĐÃ SỬA ĐÚNG** — `R-A1-PMLINE-TRUNG` ở `chuan_hoa` lẫn `doi_chieu` (`so_id_trung 2 · so_dong 5` trên ca 6 dòng) · mã khớp `hop_dong_4a.py` · M17–M19 chết |
| 4A1-R1-04 (P1) | **ĐÃ SỬA ĐÚNG** — `.ri.csv` / RI có `Mã TK`+`Sổ` đọc nghiêm; RI chủ tải thẳng giữ cách cũ (probe `chu.csv` ⇒ `2500`, `mo_ho_so 3`) · M20–M22 chết (điểm P2: `R2-04`) |
| 4A1-R1-05 (P1) | **ĐÃ SỬA ĐÚNG** — `tong_theo_ho` · 0 chỗ gọi khoá cũ ở `fls/` `tools/` `tests/` `docs/` + 4A2/4A3/4A4 · M23 · M24 chết, M25 (JS) sống ⇒ `R2-01` |
| (6a) pe/pi ô ngày lạ | **ĐÃ ĐÚNG** — rỗng + `R-ANHXA-08`, `XANH`; bank/cash/p100/cột tiền vẫn ĐỎ · M26–M28 chết |

## Phát hiện mới (P2 — ⛔ chặn gộp)
`R2-01` Σ đa họ ở màn ⛔ ghim (M25 sống) · `R2-02` `loi_tai_khoan_ma_tk` ⛔ giới hạn họ (h1000 `Tài khoản`←`TRA` ĐỎ) · bản bank vắng cột `Tài khoản` ⇒ XANH · phần tử `Tài khoản` thứ hai ⛔ bị `lo_repo.kiem_ban` bắt · `R2-03` đổi hành vi: kho chỉ có bản bank + tên tệp ⛔ khớp + ⛔ chọn họ ⇒ `KHUON_MOI` (đã khai ở BG V5(c); 17 dòng bài cũ phải thêm `ho="bank"`) · `R2-04` `.ri.csv` đổi chế độ đọc theo TÊN tệp, giữ nguyên chữ ngoài dạng + ⛔ cảnh báo; `_SO_CHUAN_RI` chết · `R2-05` gộp 4A1×4A3 xung đột 3 tệp (`ung_dung.js` · `test_lo_tuyen_pg.py` · `test_luat_ky_hieu_man_hinh.py`).

## Ghi chú giới hạn
`[Unverified]` mọi số "thật" của `BG-450 §6` (⛔ SA/Sheets). Chưa chạy: `kiem_so_song` · `dong_bo_so_song` · `khop_owner --kiem` · `--duong-nen` toàn bộ (BG-450 V3 đã đo: ĐỎ duy nhất ở sàn `MONG_PYTEST_*`, khớp đo của tôi).
