# KQ-430 — R2 lát 02/12 · làn D (`WO-427`; diff `8efc16e..20d25b0`)

| | |
|---|---|
| **Kết** | **TRƯỢT** — P0 **0** · P1 **1** · P2 **1** |
| **Báo cáo** | `docs/ITL/04_Test/review/R2_LAT0212_D0212.md` |
| **Phát bởi** | `fls-test` (phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`) |

| Mã R1 | Kết |
|---|---|
| D0212-R1-01 P0 | **ĐÃ SỬA ĐÚNG** — `--that` ⇒ đúng 3 biến, ⛔ cờ ⇒ 0; `lo_job.sh` THẬT thiếu chốt ⇒ exit 2 TRƯỚC `lay`; 4 đột biến ĐỎ |
| D0212-R1-02 P0 | **ĐÃ SỬA ĐÚNG** — đường ống `Dockerfile:39` ra đúng 2 tên gói; cài thật + `python -S` ⇒ đường THẬT dựng được; 2 đột biến ĐỎ (⛔ dựng ảnh thật) |
| D0212-R1-03 P1 | **MỘT PHẦN** — ca R1 (`CamGoiThat`) ⇒ `LOI` + trạng thái `LOI`; ⛔ giá trị trong `luat`; còn lỗ ⇒ `R2-N1` |

## Phải sửa trước khi gộp
| Mã | Việc | Ưu tiên |
|---|---|---|
| D0212-R2-N1 | `try` ở `chay_lo_goc.py:420` đứng SAU `tep_goc_cua_lo` (395) · `ban_da_duyet` (417) · `mkdtemp` (418) ⇒ lỗi ở đó vẫn ⛔ `LOI` ⇒ lô kẹt, API 409 mãi (khuyến nghị: dời `try` lên ngay sau `sk` + 1 bài) | P1 |
| D0212-R2-N2 | `except Exception` nuốt `LoiLo` có tên ⇒ mất thông điệp (khuyến nghị: `except LoiLo` đứng trước, ghi `LOI` bằng lời của nó) | P2 |

Cổng: `158 passed in 95.18s` · `lint-imports` `Contracts: 11 kept, 0 broken.` · đột biến 8/8 ĐỎ. Chấp nhận `R2-N1` phương án C ⇒ ĐẠT.
