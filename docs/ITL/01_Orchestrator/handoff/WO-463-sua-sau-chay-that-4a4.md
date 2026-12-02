# WO-463 — Sửa 4 phát hiện của lượt chạy THẬT kỳ 2026-09 (`KQ-462` §7) · làn 4A4

| | |
|---|---|
| **Trạng thái** | `MO` — 02/12 19:55 UTC |
| **Phát bởi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` — quyết của orchestrator trên đề xuất `KQ-462` §7 (4A4 hỏi: *"(1b) cần nguồn AS-IS sống — cần quyết định"*) |
| **Nguồn** | `KQ-462-chay-that-4a-2026-09.md` @ `5e708b1` (nhánh `…-isp/4A4`) |
| **Nền** | `origin/claude/bold-galileo-zukpaf` (đủ 4 làn, sha trong tin nhắn giao) — **gộp nền vào làn trước** (`git merge`, ⛔ rebase · ⛔ force) |
| **Nhánh** | `isp/4A4` → push `refs/heads/claude/bold-galileo-zukpaf-isp/4A4` (⛔ force · ⛔ PR · ⛔ nhánh khác) |
| **Cụm PG** | `bash tools/dung_moi_truong_isp.sh --cong 5437` |
| **Dải phiếu** | bàn giao `BG-464` · R1 `KQ-465` · R2 `KQ-466` — số trống kế **467** |
| **Hạn bàn giao** | **22:30 UTC 02/12** — bàn giao ĐÚNG GIỜ dù dở, khai rõ phần dở |
| **Hợp đồng** | `fls/agent/hop_dong_4a.py` ⛔ tự sửa — cần đổi thì hỏi orchestrator |

## Quyết của orchestrator

### S1 · `_hinh_a` vế (i) — theo nguồn ô THẬT của A2 (`KQ-462` §7.1a)
`fls/agent/a4_soat.py::_hinh_a` đòi `l1_nguon["N"] == "ENGINE"`; A2 thật gán `RI` cho ô `N` (83/83 dòng hình A kỳ 09, `ENGINE` ở `N`: 0 — số của `KQ-462`).
⇒ Đổi vế (i) thành **ô `N` (`ID PMLine`) có giá trị** — trùng điều kiện ở `tools/do_a2_voi_raw.py` (`kq["l1"][i]["N"] is not None`, nhánh gán `A2-02_AS_IS_TRUOT`). Giữ vế (ii)–(iv).
Bài: chạy trên đầu ra **`dung_itl_raw` THẬT** dựng từ fixture, ⛔ A2 giả tự mang `ENGINE` (lỗi Đ3 của bài R2-05: xanh trên tập tự dựng).
Chứng minh ĐỎ (Đ5): khôi phục vế `ENGINE` ⇒ bài mới phải đỏ.

### S2 · Tín hiệu "AS-IS trượt" lấy từ MỘT bản khai, nguồn SỐNG (`KQ-462` §7.1b)
Định nghĩa đã đo và đã qua R1/R2 của 4A2 nằm ở `tools/do_a2_voi_raw.py`: AS-IS lỗi ở **cả 15 cột H…V** trên sổ RAW **sống** (SA chỉ-đọc).
Ảnh `itl_ledge_adjustment_song_20261123.json` ⛔ chứa trạng thái ấy (83/83 dòng hình A kỳ 09 có Classifying) ⇒ ⛔ dùng ảnh cho vế này.
⇒ A4-12 nhận danh sách dòng `A2-02_AS_IS_TRUOT` **từ phép đo sống của `do_a2_voi_raw`** qua đường `khac_as_is` sẵn có (`ctx.khac_as_is_hang`); `chay_4a` là nơi nối (cách truyền do làn chọn — tệp trung gian chứa khoá ghép ⇒ `/tmp` 600, ⛔ commit, xoá sau đo).
Bỏ vế Classifying-ảnh khỏi `_ung_vien_truot` — ⛔ để hai định nghĩa song song (luật một bản khai).
Đ5: ⛔ có đầu vào sống ⇒ A4-12 ghi `chua_do` "`A2-02_AS_IS_TRUOT` chưa đo", ⛔ gán 0 im lặng.
`mong` kỳ 09: lấy từ CHÍNH lượt `do_a2_voi_raw --ky 2026-09` chạy cùng lúc (sổ sống thay đổi — `BG-453` §⚠ ghi một lượt đọc thiếu), in cả hai số cạnh nhau; lệch ⇒ ĐỎ.

### S3 · Đầu ra ITL/L1 và mọi phép đếm "của tháng" lọc theo `ky` (`KQ-462` §7.2)
Hiện `ky` chỉ đặt tên tệp ⇒ ITL ra 13.153 dòng (mọi tháng) và cổng hình A đếm 2.437 thay vì 83.
⇒ `chay_4a` xuất ITL raw/adjust + CCR + mọi số "của tháng" chỉ cho dòng có ngày thuộc `ky`; L1 toàn tập vẫn là ngữ cảnh ghép (khớp chéo tháng giữ nguyên).
`mong` kỳ 09 (số `KQ-462`): ITL **737** dòng · hình A **83** · F **11**. Bài: fixture hai kỳ ⇒ tệp ra chỉ có dòng kỳ được hỏi; chứng minh ĐỎ bằng tắt bộ lọc.

### S4 · `Mã TK` của RI bank — đo trước, sửa sau (`KQ-462` §7.4)
Lượt 1 `Mã TK` trống ⇒ CCR 0 nhóm; điền bằng `hd.MAU_MA_TK` ⇒ 41 nhóm / 287 dòng. Lượt ấy dựng RI từ L1 bằng script NGOÀI repo.
⇒ (a) Đo: đường A1 thật (`fls.nap_csv.chuan_hoa.chuan_hoa` trên fixture sao kê) có điền `Mã TK` không — in số dòng có/không.
(b) Thiếu ⇒ sửa ở chỗ dựng `Mã TK` theo `hd.MAU_MA_TK` (tệp thuộc làn 4A1 ⇒ khai rõ trong `BG-464` để R1 soát).
(c) Đ5: CCR gặp `Mã TK` rỗng trên **mọi** dòng ⇒ `CHUA_DO`, ⛔ "0 nhóm" xanh.

### Ngoài phạm vi
A4-09 (`KQ-462` §7.3) **⛔ sửa mã**: ĐỎ đúng thiết kế khi danh mục là ảnh `tests/fixture/cau_hinh/` (91 vendor · 7 CDT1); kết luận thật cần `--tham-chieu` từ kho ở staging — việc của chủ.
⛔ nạp rule · ⛔ khoá thật · ⛔ gọi mô hình · ⛔ sửa `hop_dong_4a.py`.

## Bàn giao `BG-464`
Mỗi S: trước/sau bằng số đếm · bài mới + bằng chứng đỏ · chạy lại chuỗi kỳ 09 (khoá TẠM như `KQ-462`, dòng đầu ghi rõ) với HD1 mới.
Cổng: `pytest` toàn bộ ≥ sàn `MONG_PYTEST_TOAN_BO` của nền · `kiem_tai_lieu` · `lint-imports` · `quet_pii_repo`.
Riêng tư: chỉ tên cột · số đếm trong repo, log, tin nhắn; ⛔ giá trị ô · số TK · tên · Số CT · FT · email.
