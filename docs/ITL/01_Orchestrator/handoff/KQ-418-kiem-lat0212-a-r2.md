# KQ-418 — R2 lát 02/12 làn A (`WO-415`) · chỉ phần sửa của `KQ-417` (`add7412` ⇒ `d462e19`)

| | |
|---|---|
| **Kết** | **ĐẠT** — **P0 0 · P1 0 · P2 1** |
| **Gửi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` *(gộp)* |
| **Báo cáo** | [`docs/ITL/04_Test/review/R2_LAT0212_A0212.md`](../../04_Test/review/R2_LAT0212_A0212.md) |

- `A0212-R1-01` **ĐÃ SỬA ĐÚNG** — `tools/ri_thang.py:304` đổi đúng một dòng; `0.500`/`0.123` ⇒ `0.500`/`0.123`; `1.234.567` · `1.234` · `0,500` giữ nguyên; `canh_bao` ⛔ đổi `ket` (đột biến "mơ hồ ⇒ ĐỎ" làm 13 bài đỏ).
- `A0212-R1-02` **ĐÃ SỬA ĐÚNG** — đột biến M09 chạy lại ⇒ bài R1-02 ĐỎ.
- `A0212-R1-06` **ĐÃ SỬA ĐÚNG** · `R1-03` · `R1-09` **quyết định A có ghi BG**.
- Mới `A0212-R2-01` (P2, ⛔ chặn): `mau` kiểu list ⇒ `TypeError` (`chuan_hoa.py:87`, dòng không đổi) — backlog.
- Chạy: `tests/nap_csv` `189 passed in 1.20s` · `tests/agent/test_ri_thang.py` `83 passed in 5.83s` · `lint-imports` `Contracts: 11 kept, 0 broken.` · `kiem_tai_lieu` ĐẠT · `quet_pii_repo` 0 · đột biến R2 8/8 ĐỎ.
- Gộp: xung đột có thể ở `tools/ri_thang.py:304` (làn D cũng sửa tệp này).

## KQ-418b — R2b nhẹ: MỘT heuristic hàng tiêu đề `nhan` ↔ `de_xuat` (`ce98f4a`, sau `0dad832`)

**ĐẠT — P0 0 · P1 0 · P2 3** · chi tiết ở mục "R2b" của [`R2_LAT0212_A0212.md`](../../04_Test/review/R2_LAT0212_A0212.md).
- ① MỘT bộ hàm: thân `doc_dau` · `tim_hang_tieu_de` · `ten_cot` · `dang_ngay_cua` · `la_so` chỉ ở `nhan_khuon.py`; `ho_so_cot` nhập lại / vỏ mỏng; `chuan_hoa` · `doi_chieu` dùng cùng `phan_cach` và lấy hàng tiêu đề từ bản ánh xạ.
- ② `RI_KHOP` 5/5 giữ; toàn chữ ⇒ `KHUON_MOI` (có chủ ý, dừng ở người duyệt); chỉ tiêu đề ⇒ `DO`.
- ③ khôi phục luật cũ ở B ⇒ 1 đỏ, ở `nhan` ⇒ 4 đỏ — đúng bài ghim. Bài `…ghim_CAN_do…` tự nó là vòng tròn (cùng lớp R1-04), ĐỎ thật nằm ở đột biến.
- ④ đột biến chung-hàm: bỏ "nhiều ô chữ nhất" ⇒ 2 đỏ · bỏ "còn dữ liệu sau" ⇒ 1 đỏ · bỏ cắt đuôi ⇒ 1 đỏ. Sống: hoà ⇒ hàng cuối · ngưỡng 70 % · `≥3 ô` · ` ` (`R2b-03`).
- Mới: `R2b-01` (P2, hồi quy hành vi) hàng dữ liệu nhiều ô chữ hơn tiêu đề bị nhặt nhầm — khuyến nghị A cho lát này, B backlog · `R2b-02` toàn chữ ⇒ KHUON_MOI · `R2b-03` bốn nhánh ⛔ bài.
- Đóng thêm: `R1-09` (nay hàng siêu dữ liệu ⇒ hàng 3, đo thật) · `R1-05` phía bài (bỏ cắt đuôi ⇒ đỏ).
- PG: `tests/nap_csv tests/agent/test_chay_lo_goc*.py` ⇒ `324 passed in 4.48s` *(cụm 5444 dựng lại; lần đầu 6 lỗi connection do cụm tắt)* · `lint-imports` 11 kept · `kiem_tai_lieu` ĐẠT · `quet_pii_repo` 0.
