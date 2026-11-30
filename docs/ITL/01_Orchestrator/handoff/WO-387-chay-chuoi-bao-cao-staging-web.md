# WO-387 — staging: sau nạp (05) **CHẠY chuỗi báo cáo** (HD2 11 gói + HD1 + bản Daily Report 3) và **xem trên link web**

| | |
|---|---|
| **Trạng thái** | `MO` — 30/11 ~02:55 UTC |
| **Phát bởi** | orchestrator · 2026-11-30 |
| **Nhận** | `fls-dev` làn HẠ TẦNG — `session_01Ci2qSLEtWmDBVcuzubcc1c` · nhánh `claude/bold-galileo-zukpaf-isp/CHUOI` (nền nhánh làm việc + ngọn `isp/STG-WEB`) |
| **Dải phiếu** | `BG-388` · `KQ-389` (R1) · `KQ-390` (R2 cuối). Số trống kế tiếp: **391** |

## Vì sao — lời chủ 30/11
> *"thao tác nạp dữ liệu và cho chạy ra báo cáo như nào?"* (sau 05 nạp nguồn sống ĐẠT 626 giây; F08 kỳ 202609: *"chưa có bản báo cáo nào … Bản do hệ đưa vào"*)

Đo: nạp = 05 ở Cloud Shell ✅. "Chạy chuỗi" = lệnh `docker exec` trên VM, kết quả vào `hd2_cong.json` TRONG container VM ⇒ web Cloud Run (đọc `hd2_cong.json` đóng băng trong ảnh) ⛔ thấy. IX.TMP (`fls/repo/cau_hinh_repo.py:776+`) cần engine **đưa bản** theo kỳ — chưa có ai đưa ở staging. Web đang `doc`.

## Tiêu chí nghiệm thu (tóm — nguyên văn ở lời giao phiên)
| AC | Mong |
|---|---|
| AC-1 | kết quả mỗi lần chạy chuỗi lưu bảng CHỈ-THÊM ở kho; cửa đọc lần mới nhất từ kho (⛔ có ⇒ tệp, nhãn "số đóng băng repo"); F03 hiện NGUỒN số |
| AC-2 | Cloud Run **Job** `fls-staging-chuoi` (cùng ảnh web, ⛔ VM, ⛔ HTTP) + `tools/staging/12_chay_chuoi.sh [--kiem]`; cờ GA/beta tra tài liệu hiện hành |
| AC-3 | ký tháng tỷ giá qua web chế độ `ghi` (07 `--che-do ghi --nguoi-ky`) để chuỗi ⛔ `FX_CHAN`; ĐỎ có tên tháng thiếu ký |
| AC-4 | pytest di trú + quyền · cửa hai nhánh nguồn · job giả · gcloud giả · Playwright F03 · đột biến ≥ 6 |
| AC-5 | `--duong-nen` ĐẠT · cổng giấy · hiện vật ERD · `quet_pii_repo` 0 |
| AC-6 | chuỗi cũng **đưa bản Daily Report 3** (IX.TMP) theo kỳ có dữ liệu — dùng lại `dua_ban_ky` (C13), chỉ-thêm, trùng ⇒ `khong_doi`; F08 hiện bản để ký |
