# KQ-366c — R2b NHẸ STG-WEB *(soát `BG-364` §14 · §15 · §16 — sửa lỗi GCP THẬT 30/11; mã `b7bc6f1`, ngọn `41ae0d7`)*

| | |
|---|---|
| **Phán quyết** | **`ĐẠT`** — **0 CHẶN · 0 NÊN SỬA · 2 GHI NHẬN** *(`STG-WEB-R2c-01…02`; sổ `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_STG-WEB.md`)* |
| **Kiểm bởi** | `fls-test` *(phiên cloud · cụm PG **5445**)* · 2026-11-30 |
| **Kiểm ở** | `isp/STG-WEB` @ `41ae0d7` + cây gộp thử `thu/STG-WEB` *(nhánh làm việc mới nhất ⊕ `isp/STG-WEB`, gộp sạch 0 xung đột; commit cục bộ `e4c4951`, ⛔ đẩy)* |
| **Chạm** | `KHONG_CHAM` — ⛔ sửa mã · ⛔ GCP |

## 1 · `beta` / GA
SDK 570.0.0: `services identity create` GA ⛔ *(`Invalid choice: 'identity'`)* · beta có; trong `tools/staging/*.sh` có **1** lệnh ấy, dùng `beta`. Phá (bỏ `beta`) ⇒ `test_07_link_web.py` **36 failed · 10 passed**; trả nguyên ⇒ **46 passed**.

## 2 · API bật + thử lại
Bỏ `cloudresourcemanager` khỏi `APIS_07` ⇒ **34 failed** · tắt nhánh thử lại ⇒ **1 failed** · hết lần ⇒ `IAP_CAP_QUYEN_LOI` + `SERVICE_DISABLED` có tên.

## 3 · OAuth = THÔNG TIN · `--dat-oauth`
⛔ tổ chức + ⛔ client ⇒ KẾT vẫn ĐẠT *(bài xanh)*. `--dat-oauth`: `read -rs` · tệp `600` · xoá cả khi SIGTERM · argv/in/env: secret **0**. Hai đường lộ tự đo thêm *(gcloud giả của KIỂM)*: **R2c-01** lời gcloud lỗi in nguyên *(secret 1 lần nếu gcloud trích tệp — thật ⛔ đo)* · **R2c-02** `bash -x` lộ **1** dòng, bài canh chỉ khớp chữ `set -x`.

## 4 · Quét lệnh
10 lệnh trong `tools/staging/*.sh` đối chiếu `--help` SDK 570: 9 GA có, `services identity create` chỉ beta *(khớp §14.1)*; `run deploy --iap` có · `iap web … --resource-type` có.

## 5 · Cây gộp thử
`--duong-nen --cong 5445` **MỘT** lần: `12 failed · 5462 passed · 2 xfailed · 14 errors` ⇒ **28 = 28** *(XFAIL 2 = 2 · thêm 0 · bớt 0)* · chạy **5490**; web **3 = 3** *(690)*. `kiem_tai_lieu` ĐẠT *(556 file)* · `lint-imports` 11 kept 0 broken · `quet_pii_repo` 0.

## 6 · GHI NHẬN → backlog *(⛔ chặn)*
`R2c-01` lọc lời gcloud ở nhánh lỗi `--dat-oauth` · `R2c-02` chặn trace quanh `printf` + bài `bash -x`.
