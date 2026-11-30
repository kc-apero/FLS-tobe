# WO-383 — kết quả chạy agent (vòng thật · ma trận mô hình · bộ tháng) **xem được trên link staging**

| | |
|---|---|
| **Trạng thái** | `MO` — 30/11 ~01:14 UTC |
| **Phát bởi** | orchestrator · 2026-11-30 |
| **Nhận** | `fls-dev` — `session_01Ci2qSNpJzniuDjYp7YgfYC` · nhánh `claude/bold-galileo-zukpaf-isp/KQWEB` |
| **Dải phiếu** | `BG-384` · `KQ-385` (R1) · `KQ-386` (R2 cuối). Số trống kế tiếp: **387** |

## Lời chủ 30/11
> *"chạy test full với 4 bộ RI Entry, từ đó so với kết quả hiện tại, chạy cho dữ liệu của tháng 9. Ngoài ra tiếp tục việc fix link deploy staging. Kết quả test này cũng cần được xem được trên staging"*

## Tiêu chí nghiệm thu (nguyên văn lời giao phiên — tóm)
| AC | Mong |
|---|---|
| AC-1 | di trú: bảng CHỈ-THÊM giữ báo cáo vòng (`vong_that` · `ma_tran` · `thang`) + từng lời gọi (mô hình · token · giây · USD + nguồn · stop_reason · nhà cung cấp · agent/skill) — ⛔ nội dung; `fls_ghi` INSERT · `fls_doc` SELECT |
| AC-2 | `tools/staging/11_day_ket_qua_agent.sh --project fp-a-project [--kiem]` đẩy JSON từ Cloud Shell qua Auth Proxy; chạy lại ⛔ nhân đôi; `FLS_CHO_GHI_THAT=1`; BÁO CÁO `mong` |
| AC-3 | màn mới sau `/login`: danh sách vòng ⇒ chi tiết ⓐ chuỗi 4 agent ⓑ ma trận mô hình × bể ⓒ theo tháng ⓓ từng lời gọi; nhãn "đếm gì" (Đ4); ĐỎ có tên |
| AC-4 | qua cổng IAP + `/login`; tuyến khai `bang_tuyen`; `quet_pii_repo` 0 |
| AC-5 | pytest di trú + quyền + đẩy + màn headless + đột biến ≥ 6 |
| AC-6 | `--duong-nen` ĐẠT · cổng giấy · hiện vật ERD sinh lại |
