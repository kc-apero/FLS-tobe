# BG-396 (NHÁP · WIP) — `WO-395` tạm dừng 30/11

> ⏸ Tạm dừng theo lời chủ 30/11 (*"tạm dừng các task hiện tại cho đến khi AP và ISP xong"*). Đây là ghi chú để phiên sau
> làm tiếp — **chưa** phải bàn giao. Chưa chạy pytest · `--duong-nen` · `kiem_tai_lieu` cho phần mới.

## Đã xong
- Nhánh `isp/RI9` = nhánh làm việc `cc2c40f` + gộp `isp/OR` · `isp/A204` · `isp/THANG` (xung đột CHỈ ở sàn `tools/dung_moi_truong_isp.sh` + `tests/test_dung_moi_truong_isp.py` ⇒ giữ bản nhánh làm việc; **sàn phải đặt lại = thu thập thật** trước bàn giao). `isp/AP32` (lược đồ BA `WO-391`) **⛔ có trên origin** 30/11.
- Cụm PG cổng **5435** dựng ĐẠT (`dung_moi_truong_isp.sh --cong 5435`).
- ĐO bằng SA chỉ-đọc (CHỈ tên cột + số đếm) — đã ghi vào docstring `tools/ri_thang.py`:
  - `bank` = RAW ▸ `Transaction Mapping L1` hàng 3 (38 cột A…AL) ⇒ lấy 27 cột; `2026-09` = **737** dòng.
  - `p100` = RAW ▸ `[Importrange]PM_Unpivot` hàng 2 (28 tên) ⇒ `Timestamp` + 14 vị trí `PM_TIEU_DE_MONG_DOI`; 3.909 hàng có Timestamp, **106** trong `2026-09`.
  - `h1000` = `H1000 Ledger (APERO-HR Allocate HD_FS1)` (`1YEyGx…`) ▸ `1.3 Ledger NIS/INT/COM 2026` (`2026-10` 452 · `2026-11` 136) + `1.3 Ledger PIT 2026` (0) ⇒ **`2026-09` = 0 dòng**.
  - `plt` = `[COPY] GI Platform Data Ledger | H2.2025` (`1rciS4…`) ▸ `CFA1 | GI Platform Data Ledger` — cột K chỉ `202502`…`202512` (408) ⇒ **`202609` = 0 dòng**; OMC·SC·PS chỉ ở MID1/MID3 = ĐÁP ÁN ⇒ ⛔ đọc.
  - Khuôn ITL ADJUST = ADJUSTED ▸ `ITL Ledge` hàng 7+8 ⇒ **64** cột có tên A…BL (A–Q như `BA-05 §DD-I04`: A–G chép L1, H←H · I←S · J←T · K←AB · L←AC · M←Y · N←AD · O←AE · P←AG · Q←AL; R `ITL ID`/`Formual`; S…AT 7 khối × Classifying·Manual input·MID·Final; AU `Chủ dự toán (CDT1) CFA1` · AV `… CFA2`/`Classifying` · AW `Method` · AX…BI 6 cặp VALUE/`FALSE = n` (`ITL ID` · `HD CODE` · `Loại Giao dịch` · `PL Time (TOA) start` · `… end` · `ID Vendor`) · BJ `PIC` · BK `Trạng thái` · BL `ENITY`).
  - Khuôn CCR = A-CCR ▸ `2. CCR`: hàng 3 nhãn A `Entity` · B `Bank` · C `Currency` · F `Account type` · G `Link` · H `Mapping <5.Daily Report 2>` · J `SHOW` (⛔ E = số TK); D = mã TK sổ (`1121.01`…); ngày từ cột K hàng 5 (`1-Jan-25`…); mục `EBT` (hàng 2) · `EBA` (hàng 131) · `DIF = Treasury - Accounting` (hàng 236).
- Mã (chưa chạy, chưa có bài): `fls/agent/chuoi.py` (`goc_skill`) · `fls/agent/cong_skill.py` (`khop_khai_thang`) · bộ skill `fls/agent/skill_ri_thang/` (A1 4 họ CSV · A3 bỏ tu_sinh/HD2 + `03_ccr_ngay` · A4 bỏ `cong_hd2`) · `tools/ri_thang.py` (lược đồ · soát · kho TẠM sqlite/pg · `dung_dau_vao`) · `tools/chay_ri_thang.py` (canh `open`/`socket.connect` · ca A2.04 · CCR · đầu ra · BÁO CÁO).

## Đang dở
- `tools/ri_thang.py` CHƯA có `KHUON_ITL_DO` · `cot_khoi` · `BANK_SANG_ITL` · `KHUON_CCR_NHAN` · `CCR_DONG_TRONG` · `CCR_LY_DO_TRONG` · `nhan_ccr` · `chu_tien` (mà `chay_ri_thang.py` gọi) — dựng từ khuôn đã đo ở trên; `dung_dau_vao` cần thêm `le` (cột `LE`).
- Chưa có: `tools/xuat_ri_csv.py` · bộ sinh 4 CSV GIẢ · pytest (AC-5) · đột biến · bài cách ly (chạy từ bản sao chỉ `fls/`+`tools/` ⇒ vân tay bằng nhau).

## Bước kế
1. Bổ sung hằng khuôn ⇒ bộ sinh CSV GIẢ ⇒ chạy GIẢ `chay_ri_thang.py` một lượt, xem canh đọc ⊆ cho phép.
2. `xuat_ri_csv.py` (SA chỉ-đọc, `quote(safe='')` cho tên tab có `/`) · pytest + đột biến ≥ 6 · bài canh chứng minh ĐỎ.
3. Câu chủ: H1000 + PLT `2026-09` = 0 dòng ở nguồn đọc được ⇒ chạy với `--cho-ho-rong h1000 plt` hay chủ đưa tệp kế toán?
4. Đặt sàn = thu thập thật · `--duong-nen --cong 5435` · BG-396 chính thức.
