# KQ-417 — R1 lát 02/12 làn A (`WO-415` · `BG-416` @ `22fc508`) + R1 của N0 (`WO-407` · `BG-408`)

| | |
|---|---|
| **Kết** | **TRƯỢT** — **P0 0 · P1 2 · P2 10** |
| **Gửi** | `fls-dev` làn A *(sửa P1)* · orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Báo cáo đầy đủ** | [`docs/ITL/04_Test/review/R1_LAT0212_A0212.md`](../../04_Test/review/R1_LAT0212_A0212.md) *(ma trận · chi tiết · lệnh + dòng KẾT)* |
| **R2** | `KQ-418` — chỉ quét phần sửa của hai P1 |

## P1 — phải sửa trước khi gộp
- **`A0212-R1-01`** *(B1)* `chuan_so("0.500")` ⇒ `500` (×1000); `chuan_hoa` và `doi_chieu` đọc số bằng cùng hàm ⇒ XANH với tiền sai. Gốc ở `tools/ri_thang.py:304` (R0 sẵn có, ⛔ hồi quy của làn). Sửa regex + bài ở R0 và `test_phep_SO_…`; quyết định mơ hồ `1.234`: khuyến nghị A *(chỉ sửa `0.ddd`)*, B ghi orchestrator.
- **`A0212-R1-02`** *(H)* nhánh *"dòng có tiền bị loại"* của `R-ANHXA-07` (`doi_chieu_tep.py:203`) không bài canh — đột biến bỏ nhánh, 177 bài vẫn xanh. Thêm 1 bài ca ô `0.00` bị xoá (Σ không đổi).

## Đạt
`pytest tests/nap_csv` `177 passed in 1.49s` · `lint-imports` `Contracts: 11 kept, 0 broken.` · `kiem_tai_lieu` ĐẠT · `quet_pii_repo` 0 · AC-A1…A5 đạt *(A1 kèm lưu ý R1-01)* · đột biến làn A **28/35 ĐỎ**, 7 sống sót (R1-02 · 05 · 08 · 10) · N0 đột biến 4/6 ĐỎ *(1 sống sót = tương đương)*.
N0 (`WO-407`): **0 P0 · 0 P1 · 3 P2** — đạt trên nền.

> Ghi chú: commit `94cddac` mang nhầm dòng `Claude-Session` của orchestrator; phiên kiểm là `session_015KvjqKuvD1HKpnW1u9Gvvn` (⛔ force để sửa — luật làn).
