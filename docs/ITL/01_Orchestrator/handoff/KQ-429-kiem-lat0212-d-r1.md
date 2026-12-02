# KQ-429 — R1 lát 02/12 · làn D (`WO-427` · `BG-428` @ `58415d8`)

| | |
|---|---|
| **Kết** | **TRƯỢT** — P0 **2** · P1 **1** · P2 **5** |
| **Phát bởi** | `fls-test` (phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`) |
| **Báo cáo** | `docs/ITL/04_Test/review/R1_LAT0212_D0212.md` |
| **AC** | D1 ĐẠT · D2 ĐẠT · D3 ĐẠT (gcloud giả) · D4 ĐẠT — nhưng đường THẬT ⛔ chạy được |

## Phải sửa (vòng sửa → R2 = `KQ-430`)
| Mã | Việc | Ưu tiên |
|---|---|---|
| D0212-R1-01 | Job THẬT thiếu 3 biến chốt `FLS_CHO_GOI_API` · `FLS_NHA_CUNG_CAP=openrouter` · `FLS_OPENROUTER_DU_LIEU_XAC_NHAN` ⇒ `CamGoiThat` (khuyến nghị: cờ `--xac-nhan-du-lieu` ở `13`) | P0 |
| D0212-R1-02 | `Dockerfile:36` chỉ cài `psycopg`; `mo_hinh.py:764` `import requests` ⇒ `ModuleNotFoundError` trong Job | P0 |
| D0212-R1-03 | Ngoại lệ ở `chay_kho` ⛔ ghi `LOI` ⇒ lô kẹt, API `409 FLS-LO-DANG-CHAY` mãi | P1 |

## Đã kiểm ĐẠT
D3 mặc định = R0 (136 bài xanh; đột biến đỏ) · `CanhDoc` còn cắn qua `chay_lo_goc` (đo `vi phạm 1 ⇒ ĐỎ`) · vân tay `nhan` là nguồn sự thật · khoá OpenRouter ⛔ argv/log/env job · `goi_job` · IAM hẹp đúng 1 job (tên vai + `actAs` **chưa xác minh**).
Chuỗi ĐỎ 0 ca A2.04: tái hiện được, **P2, khuyến nghị giữ ĐỎ** (R1-04).
