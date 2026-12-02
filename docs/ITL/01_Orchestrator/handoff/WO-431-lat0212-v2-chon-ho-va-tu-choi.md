# WO-431 — Lát 02/12 vòng 2 · Chọn HỌ khi tải tệp + Từ chối / Đề xuất lại bản ánh xạ (ba làn B · C · D)

| | |
|---|---|
| **Trạng thái** | `MO` — 02/12 04:45 UTC |
| **Phát bởi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` · chủ 02/12: *"đồng ý khuyến nghị, giao làm luôn"* |
| **Nền** | nhánh làm việc `claude/bold-galileo-zukpaf` @ `792746c` (fetch + merge vào nhánh làn TRƯỚC khi sửa) |
| **Dải phiếu** | C: `BG-432` · `KQ-433` (R1) · `KQ-434` (R2) — B: `BG-436` · `KQ-437` · `KQ-438` — D: `BG-440` · `KQ-441` · `KQ-442`. Số trống kế **443** |
| **Hạn bàn giao** | 05:45 UTC (12:45 VN) |

## Vì sao — đo thật trên staging (lô 43582 · lô 2 tệp 04:39 UTC)
1. Tệp `so-chi-pm-*.csv` (chủ dùng làm FPS) ⇒ đề xuất **heuristic** chọn **họ bank** (3 cột + SD-5 trên `Số tiền`; bỏ `Mã dòng PM` · `Trạng thái` · `Ngày thanh toán`…) ⇒ người lỡ duyệt ⇒ Job `chay` ĐỎ `R-KY-01: họ bank: 196 dòng ⛔ đọc được kỳ`. Đây là backlog `B0212-R1-06` ("heuristic chọn họ") — nay thành lỗi thật.
2. Bản đã duyệt SAI ⇒ ⛔ có cách gỡ: bản lưu theo vân tay khuôn ⇒ tải lại tệp ấy sẽ tự `DA_DUYET` với ánh xạ sai.

## Hợp đồng chung (ba làn cùng dùng — ⛔ tự đổi, hỏi orchestrator)
- **Gợi ý họ** của một tệp = `ho_goi_y ∈ khai_ho.HO` (`bank` · `p100` · `h1000` · `plt`) hoặc `None` (để máy đoán). Lưu ở `chi_tiet` của sự kiện `TAI_TEP` của tệp đó: `{"tep_id", "ten", …, "ho_goi_y": <họ|None>}`. Đổi gợi ý sau khi tải = sự kiện MỚI `TAI_TEP`? ⛔ — dùng sự kiện `DOI_HO` *(thêm vào `SU_KIEN_LO` — làn C sửa `khuon_anh_xa.py`, MỘT dòng, đã được orchestrator cho phép)* `{"tep_id", "ho_goi_y"}`; bản mới nhất theo `sk_id` thắng.
- `lo_repo.ho_goi_y_cua_lo(conn, lo_id) -> dict[int tep_id, str|None]` (làn C).
- `fls.nap_csv.de_xuat_anh_xa.de_xuat(noi_dung, ten, ky, ncc, *, ho=None)` (làn B): `ho` có ⇒ bản đề xuất **BẮT BUỘC** họ ấy (heuristic + mô hình đều bị ràng: `ri ∈ LUOC_DO[ho]`, cột bắt buộc theo họ, prompt nói rõ họ); `ho=None` ⇒ hành vi cũ.
- **Từ chối:** bản mới cùng vân tay, `trang_thai = "TU_CHOI"` (đã có trong `TRANG_THAI_BAN`), chỉ-thêm. `ban_da_duyet(conn)` PHẢI trả bản theo **phiên bản MỚI NHẤT của mỗi vân tay**, và CHỈ khi bản mới nhất ấy là `DA_DUYET` (mới nhất là `TU_CHOI` ⇒ vân tay đó ⛔ có trong kết quả ⇒ `nhan` ra `KHUON_MOI`).

## Làn C (`WO-431` · session C)
1. ① Tải lô: mỗi tệp đã chọn có ô **Họ**: *để máy đoán* · Bank txns · FPS (= PM_Unpivot) · H1000 · PLT ⇒ gửi kèm `ho_goi_y` ở `POST /lo/{id}/tep` (kiểm ∈ HO, sai ⇒ 400).
2. ② Nhận diện: hiện cột "Họ chủ chọn"; ③ mỗi tệp có nút **Đổi họ** (⇒ `POST /lo/{id}/tep/{tep_id}/ho` ghi `DOI_HO`) và **Đề xuất lại** (⇒ kích Job `de_xuat` như nút hiện có).
3. ③ Bản ĐÃ DUYỆT hoặc ĐỀ XUẤT có nút **Từ chối bản này** (hộp xác nhận `hop_thoai.js`) ⇒ `POST /lo/{id}/anh-xa/{van_tay}/tu-choi` ⇒ `luu_ban_anh_xa(bản cũ + trang_thai=TU_CHOI)`; actor = tài khoản phiên.
4. Sửa `ban_da_duyet` theo hợp đồng trên + bài PG (DA_DUYET v1 → TU_CHOI v2 ⇒ ⛔ trả; → DA_DUYET v3 ⇒ trả v3).
5. Khai tuyến ở `bang_tuyen` (cổng `soi_bang_tuyen`), thuyết minh nút mới (`kiem_thuyet_minh`), luật ký hiệu.

## Làn B (`WO-435` · session B)
1. `de_xuat(..., *, ho=None)`: ràng họ cho heuristic (chọn cột theo `LUOC_DO[ho]` + từ đồng nghĩa của họ ấy; với `p100`: `Timestamp` · `ID PMSlip` · `ID PMLine` · `Reference number` · `Status_Final` · `Tổng số tiền thanh toán (Transaction Amount)` · `Đơn vị tiền tệ (Currency)` · Budget/CDT1…) và cho lời gọi mô hình (prompt ghi họ bắt buộc; MÃ kiểm bản trả về đúng họ, sai ⇒ lùi heuristic CÙNG họ).
2. Heuristic khi `ho=None`: chấm điểm cả 4 họ (độ phủ cột bắt buộc), chọn họ cao nhất — ⛔ mặc định bank; hoà/thấp ⇒ ghi `thieu` + lý do (đóng `B0212-R1-06`).
3. Bài: tệp tổng hợp khuôn "sổ chi PM" (tên cột tiếng Việt kiểu `Mã dòng PM` · `Trạng thái` · `Số tiền` · `Tiền tệ` · `Ngày thanh toán` · `Số tham chiếu`) ⇒ `ho=None` ⇒ ⛔ bank khi điểm p100 cao hơn; `ho="p100"` ⇒ bản họ p100 hợp lệ qua `lo_repo.kiem_ban`.

## Làn D (`WO-439` · session D)
1. Bước `de_xuat` của Job đọc `lo_repo.ho_goi_y_cua_lo` và gọi `de_xuat(..., ho=<gợi ý của tệp>)`.
2. Nếu tệp có gợi ý họ mà `nhan` nhận ra `RI_KHOP` họ KHÁC ⇒ tệp ĐỎ có tên (`R-HO-01: chủ chọn <họ> · tiêu đề khớp RI <họ>`), ⛔ đi tiếp như RI.
3. Bài trên PG thật: gợi ý `p100` ⇒ bản lưu họ p100; đổi họ (`DOI_HO`) ⇒ lượt sau dùng gợi ý mới.

## Luật · cổng · vòng kiểm
Như `LAT-0212-luat-chung.md` + `LAT-0212-mau-R1-R2.md` (R1 toàn bộ diff của vòng này · sửa · R2 chỉ phần sửa). TDD (ĐỎ trước), đột biến chứng minh ĐỎ, ⛔ sửa sàn MONG_PYTEST, ⛔ giá trị thật vào repo. Bàn giao `BG-<n>` mỗi làn; xong ⇒ send_message orchestrator "BG-<n> xong @ <sha>".
