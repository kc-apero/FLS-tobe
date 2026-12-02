# LÁT 02/12 — mẫu vòng kiểm R1 · R2 (chủ 01/12)

> Chủ: *"reviewer 2 rounds, round 1 quét toàn bộ diff, chạy /process-issues nhưng không cần tạo AP mới, chỉ cần tạo file md, sau đó
> trả kết quả về agents fix, round 2 chỉ quét những phần fix của round 1. Pass thì commit."*

## R1 — quét TOÀN BỘ diff của làn
- Diff của làn = `git diff <gốc>...origin/claude/bold-galileo-zukpaf-isp/<ID>` (gốc do orchestrator ghi trong prompt — loại phần của làn khác đã gộp vào).
- Đọc phiếu WO + BG + `LAT-0212-luat-chung.md` + hợp đồng `fls/nap_csv/khuon_anh_xa.py`. Chạy bài của làn + đột biến kiểm chứng (mỗi đột biến: phá → chạy → xem ĐỎ → trả nguyên). ⛔ sửa mã hệ thống; ⛔ sửa bài cho xanh.
- Phương pháp `process-issues` (skill `anthropic-skills:process-issues` §4–§5, §6.1aa–§6.1a) **CHỈ phần phân loại + giải thích** — ⛔ AP mới, ⛔ HTML, ⛔ hình, ⛔ bảng `bug_reports`. Nguồn "issue" = phát hiện của bạn khi đọc diff.
- Tệp ra: `docs/ITL/04_Test/review/R1_LAT0212_<ID>.md`:
  1. **Ma trận** một hàng mỗi phát hiện: `mã` (`<ID>-R1-nn`) · tóm tắt · lớp **A1/A2/B1/B2/C/H** · ưu tiên **P0 = CHẶN · P1 = NÊN SỬA · P2 = GHI NHẬN** · hồi quy? · tệp:dòng.
  2. **Chi tiết** mỗi phát hiện: `Trích` (dòng mã/đầu ra nguyên văn) · `Vấn đề (dễ hiểu)` · `Nguyên nhân (trong code)` — PHẢI trỏ tệp:dòng THẬT (⛔ tìm được dòng ⇒ ghi "chưa xác minh") · `Giải pháp (đề xuất)` · `Câu hỏi mở` (bảng Phương án · Mô tả · Ưu · Nhược · Công + `Khuyến nghị`) khi có quyết định.
  3. **Kết** `ĐẠT` (0 P0 · 0 P1) hoặc `TRƯỢT` + đếm P0/P1/P2 + các lệnh đã chạy với dòng KẾT nguyên văn.
- Phiếu `docs/ITL/01_Orchestrator/handoff/KQ-<n>-…md` ngắn: kết + đường tới tệp R1.
- Commit hai tệp lên nhánh của làn (dev đang nghỉ): `git push origin HEAD:refs/heads/claude/bold-galileo-zukpaf-isp/<ID>` (⛔ force). Xong ⇒ `send_message` orchestrator: "KQ-<n> <ĐẠT|TRƯỢT> P0 x · P1 y · P2 z @ <sha>".

## Sửa — dev cùng phiên làn
Sửa mọi P0 + P1 (P2 ⇒ ghi backlog trong BG, ⛔ bắt buộc). Mỗi sửa: bài ĐỎ trước. Thêm mục **"Vòng sửa sau R1"** vào BG: bảng `mã R1 · đã làm · tệp:dòng · bài · sha`. Push; báo orchestrator.

## R2 — CHỈ phần sửa của R1
- Diff = `git diff <sha R1>...origin/claude/bold-galileo-zukpaf-isp/<ID>` + bảng "Vòng sửa sau R1".
- Mỗi mã P0/P1 của R1 ⇒ ĐÃ SỬA ĐÚNG / CHƯA. Kiểm sửa ⛔ gây hồi quy ở dòng chạm tới. ⛔ mở rộng phạm vi sang mã không đổi.
- Tệp ra `docs/ITL/04_Test/review/R2_LAT0212_<ID>.md` + phiếu `KQ-<n>`. ĐẠT ⇒ orchestrator gộp + commit.
