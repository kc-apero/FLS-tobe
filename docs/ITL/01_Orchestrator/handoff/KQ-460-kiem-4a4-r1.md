# KQ-460 — R1 · `WO-449` làn 4A4 (`BG-459` @ `21941dd`)

| | |
|---|---|
| **Kết** | **TRƯỢT** — P0 **0** · P1 **3** · P2 **9** |
| **Phát bởi** | phiên REVIEW R1 làn 4A4 (phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`) |
| **Báo cáo** | `docs/ITL/04_Test/review/R1_4A_4A4.md` |
| **Nhận** | phiên làn 4A4 (vòng sửa) → R2 = `KQ-461` |

## Phải sửa (P1)
| Mã | Việc |
|---|---|
| 4A4-R1-01 | A4-01: `sigma.no_mong`/`co_mong` vắng ⇒ hiện `XANH`/`DAT` (`a4_soat.py:383-385`); phải `CHUA_DO` như `so_dong_goc` |
| 4A4-R1-02 | A4-09 nhánh `cach_tinh` lạ bị tự `DUA_HANG_CHO` 7 ô L1 ⇒ `DA_SUA` ⇒ `ket = DAT` (`a4_soat.py:619`·`:906`·`:921-936`) — khuyến nghị: chỉ báo, ĐỎ |
| 4A4-R1-03 | `cach_tinh` đọc từ `plt[].cach_tinh` — không hợp đồng nào khai (`hop_dong_4a.py:89`); nhánh không cháy ở dữ liệu hợp đồng — khuyến nghị: tra theo vendor từ `tham_chieu`; hỏi orchestrator nếu muốn đổi hợp đồng |

## Đã kiểm ĐẠT
Bài làn 9 tệp `297 passed` · `lint-imports` 11 kept · `soi_bang_tuyen` 59 tuyến · `kiem_thuyet_minh` 39/39 · `kiem_tai_lieu` ĐẠT · 35 đột biến (A4-01 · A4-05 · A4-11 V1/V2 · A4-12 HD1 · `chay_4a` · staging): 34 ĐỎ + 1 tương đương · riêng tư sạch (0 FT · 0 TK · 0 email thật · 0 khoá thật; khoá băm chỉ qua `read -rs`/STDIN, `--in-khoa` chốt `FLS_KT_CHO_TRA=1`).
P2 (R1-04…12) ghi backlog trong `BG-459`; câu hỏi mở: R1-03 · R1-05 · R1-06.
