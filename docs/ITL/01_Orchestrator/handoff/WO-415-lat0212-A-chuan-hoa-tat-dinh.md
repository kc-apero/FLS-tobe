# WO-415 — Lát 02/12 · Làn A · Chuẩn hoá tất định tệp gốc → RI (AX1 · AX2 · AX3 · AX5 rút) + R1 của N0

| | |
|---|---|
| **Trạng thái** | `MO` — 01/12 19:30 UTC |
| **Phát bởi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` (chủ duyệt D1–D7, 01/12) |
| **Nhận** | `fls-dev` làn BE — Sonnet 5.5 · effort high · nhánh `isp/A0212` → `claude/bold-galileo-zukpaf-isp/A0212` · cổng PG **5434** |
| **Dải phiếu** | `BG-416` · `KQ-417` (R1) · `KQ-418` (R2) |
| **Đọc trước** | `LAT-0212-luat-chung.md` (TRỌN) · `fls/nap_csv/khuon_anh_xa.py` · ISP v3.2.3 `## Step 35`…`## Step 39` · AP v3.2.3 §4.5.2.2 · `tools/ri_thang.py` (`phan_tich_ngay` · `suy_thu_tu_ngay` · `chuan_so` · `nhan_ho` · `la_cot_cam` · `LUOC_DO`) · `fls/adapters/sao_ke.py` (`KHUON_RA` = tiêu đề đo của `P100 ▸ Bank Transactions`) |

## Việc
1. `fls/nap_csv/quy_tac_dau.py` — `ap_quy_tac_dau(ma, no, co, x) -> (ps_no, ps_co)` Decimal theo `QUY_TAC_DAU`; ô rỗng ⇒ rỗng (⛔ 0); SD-5 x = 0 ⇒ `R-ANHXA-08`; mã lạ ⇒ `R-ANHXA-09`.
2. `fls/nap_csv/chuan_hoa.py` — `chuan_hoa(noi_dung, ban, bang_tra=None) -> (csv_ri, doi_chieu)`: đọc CSV (dò dấu phân cách như `ri_thang`), bỏ cột cấm TRƯỚC khi đọc giá trị, áp `CHON · NGAY · SO · HANG · TRA · BO`, tiền qua quy tắc dấu, tiêu đề ra = `ri_thang.LUOC_DO[ban["ho"]]` (cột không ánh xạ ⇒ rỗng), gọi `doi_chieu` ở cuối và gắn kết quả. Cùng đầu vào ⇒ cùng sha256 đầu ra. `TRA` thiếu khoá ⇒ ô rỗng + đếm (⛔ đoán).
3. `fls/nap_csv/doi_chieu_tep.py` — đường ĐỘC LẬP (⛔ import `chuan_hoa`/`quy_tac_dau`; bài AST canh): số dòng gốc = dòng RI + dòng rỗng; Σ PS Nợ/Σ PS Có mong tính TRỰC TIẾP từ tệp gốc bằng bảng đại số `QUY_TAC_DAU`; dung sai 0; dòng có tiền bị loại ⇒ ĐỎ. Luật `R-ANHXA-05/06/07`.
4. `fls/nap_csv/nhan_khuon.py` — `nhan(noi_dung, ten, ban_da_duyet)`: ① khớp vân tay RI (`ri_thang.nhan_ho`) ⇒ `RI_KHOP` · ② tìm hàng tiêu đề trong 10 hàng đầu (hàng đầu có ≥ 3 ô chữ và hàng sau có ≥ 1 ô số/ngày) — ⛔ có ⇒ `DO` `R-ANHXA-01` · ③ `van_tay_khuon` = sha256 tên cột (NFC · casefold · đúng thứ tự) khớp bản đã duyệt ⇒ `DA_DUYET` · ④ khác ⇒ `KHUON_MOI` + `cot_khac` (thiếu · thừa · đổi chỗ) so với bản đã duyệt cùng họ gần nhất nếu có.
5. Fixture `tests/fixture/csv_goc/` — giá trị TỔNG HỢP, tiêu đề đo: (a) `Bank Transactions` = `KHUON_RA` (Debit/Credit tách ⇒ SD-1) · (b) cùng khuôn với cột Credit âm (SD-4) · (c) một cột tiền có dấu (SD-5) · (d) tệp lỗi: tiêu đề lạ, ô ngày ngoài dạng, x = 0. Sinh bằng script trong `tools/` (⛔ chép tay).
6. **R1 của N0** gộp vào R1 làn này: giữ nguyên bài N0 xanh trên nền.

## AC
- **AC-A1** 6 phép × ≥ 1 bài mỗi phép; ngày DM/MD/YMD; số `1,234,567.89` · `1.234.567,89` · `(1.234)` âm kế toán nếu gặp ⇒ ghi rõ cách xử lý.
- **AC-A2** SD-1…SD-5 mỗi quy tắc ≥ 1 bài ghi TÊN quy tắc; thêm quy tắc vào danh mục mà thiếu bài ⇒ ĐỎ.
- **AC-A3** đột biến: đổi hệ số SD-4 trong `quy_tac_dau.py` ⇒ `doi_chieu` ĐỎ `R-ANHXA-06` (chứng minh trong BG, trả nguyên).
- **AC-A4** bốn kết cục `nhan` mỗi cái ≥ 1 bài; tệp RI hợp lệ của N0 (`tests/fixture/csv_lo/hop_le/*`) ⇒ `RI_KHOP` 5/5.
- **AC-A5** chuỗi đầu-cuối thuần: fixture (a) + bản ánh xạ viết tay ⇒ `csv_ri` mà `ri_thang.nhan_ho` nhận là `bank` (dạng 7 hoặc L1).
