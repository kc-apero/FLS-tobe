# WO-419 — Lát 02/12 · Làn B · A1 đề xuất bản ánh xạ (T1b rút · AX11 rút) + đo RR1 bằng SA

| | |
|---|---|
| **Trạng thái** | `MO` — 01/12 19:30 UTC |
| **Phát bởi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-dev` làn AGENT — Sonnet 5.5 · effort high · nhánh `isp/B0212` → `claude/bold-galileo-zukpaf-isp/B0212` · cổng PG **5435** |
| **Dải phiếu** | `BG-420` · `KQ-421` (R1) · `KQ-422` (R2) |
| **Đọc trước** | `LAT-0212-luat-chung.md` · `fls/nap_csv/khuon_anh_xa.py` · ISP v3.2.3 `## Step 3` (T1b) + `## Step 45` (AX11) · AP v3.2.3 §4.5.2.2–§4.5.2.5 + Q4 · `fls/agent/mo_hinh.py` (`OpenRouterChat` · `kiem_chot_that` · slug ghim `openrouter_mo_hinh.json` · trần) · `fls/agent/che.py` · `tools/chay_ri_thang.py::dung_ncc_that` |

## Việc
1. **Đo RR1 TRƯỚC (≤ 45 phút đầu)** bằng SA chỉ-đọc (`FLS_GSHEETS_SA_JSON_B64` ở biến môi trường; `tools/staging/cred_sheets.py` · id workbook lấy từ mã hiện có): cột `Tài khoản` của `1.2 Ledger 112` / `1.1 Ledger 111` / `Transaction Mapping L1` dựng từ đâu khi tệp gốc `Bank Transactions` chỉ có `Source`? Đọc **tên cột** của tab `Mapping Master` + **chữ công thức** (`valueRenderOption=FORMULA`) của 3 ô đầu cột `Tài khoản` ở `1.2 Ledger 112`. ⛔ in/ghi giá trị ô, số TK, tên người. Kết quả ⇒ `send_message` orchestrator: luật tra `Source → Tài khoản` (bảng nào · khoá nào) + khuyến nghị.
2. `fls/nap_csv/ho_so_cot.py` — hồ sơ cột bằng MÃ: kiểu đoán (ngày · số · chữ), % rỗng, số giá trị khác nhau, tỉ lệ âm (cột số), dạng ngày ứng viên, dạng phân cách số.
3. `fls/nap_csv/de_xuat_anh_xa.py` — `de_xuat(noi_dung, ten, ky, ncc)`: lời gọi = tên cột + hồ sơ + **3 dòng mẫu ĐÃ CHE** (ô số/tiền → hình dạng; ô ngày → dạng; chuỗi chữ số ≥ 6 → che) ⇒ mô hình trả JSON theo K1; MÃ kiểm (mọi `ri` ∈ `LUOC_DO[ho]`, `phep` ∈ `PHEP`, quy tắc ∈ `QUY_TAC_DAU`, cột gốc tồn tại) ⇒ sai ⇒ đề xuất **heuristic** bằng mã (từ đồng nghĩa Anh/Việt: `Transaction date`→`Ngày chứng từ` · `Debit`→cột Nợ …) kèm lý do *"mô hình trả sai lược đồ"*. `ncc=None` ⇒ chỉ heuristic (GIẢ tất định, dùng cho bài).
4. Canh tiền `R-ANHXA-04`: tập ô tiền/số của tệp ∩ (văn bản lời gọi ∪ văn bản trả về) = ∅; đột biến: mô hình GIẢ chép một ô tiền ⇒ ĐỎ (chứng minh, trả nguyên). Trần USD **0,20/tệp**; slug ghim Sonnet 5.5 qua OpenRouter (ZDR); khoá chỉ từ `OPENROUTER_API_KEY`.
5. Prompt `fls/nap_csv/prompt/A1_de_xuat_anh_xa.md` (⛔ đặt trong `fls/agent/skill_ri_thang/` — đổi checksum agent R0).
6. Đủ/thiếu rút gọn: `thieu` = cột BẮT BUỘC của họ (Q4 chủ chốt: khoá giao dịch bank 6 · FPS 2 · H1000 KEY7 — đọc đúng danh sách ở AP/`khai_ho.py`, ⛔ đoán) mà bản đề xuất ⛔ phủ.

## AC
- **AC-B1** fixture `Bank Transactions` (làn A sinh; chưa có ⇒ tự sinh bản tối thiểu cùng tiêu đề `KHUON_RA`) ⇒ heuristic ra đủ cột bắt buộc bank trừ `Tài khoản` (nêu `thieu` hoặc `TRA` theo kết quả RR1).
- **AC-B2** canh tiền chứng minh ĐỎ; dấu rò = 0 trên mọi fixture.
- **AC-B3** mô hình GIẢ trả JSON hỏng / sai lược đồ / quá trần ⇒ vẫn có đề xuất heuristic + lý do có tên (⛔ ngoại lệ trần trụi).
- **AC-B4** một lượt THẬT (chỉ khi có `OPENROUTER_API_KEY` trong phiên; ⛔ có ⇒ ghi "chưa chạy THẬT") trên fixture tổng hợp: USD nhãn THẬT ≤ 0,20.
