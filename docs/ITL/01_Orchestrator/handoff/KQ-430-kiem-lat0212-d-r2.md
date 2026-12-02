# KQ-430 — R2 lát 02/12 · làn D (`WO-427`; diff `8efc16e..20d25b0`)

| | |
|---|---|
| **Kết** | **ĐẠT (R2c @ `6edff75`)** — P0 **0** · P1 **0** · P2 **2** *(mới ở R2c)* · lịch sử: R2 @ `20d25b0` TRƯỢT → R2b @ `b0ca405` ĐẠT P2 1 |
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

## R2b (`KQ-430b`) — diff `26e0c08..b0ca405`
| Mã | Kết |
|---|---|
| D0212-R2-N1 P1 | **ĐÃ SỬA ĐÚNG** — `try` ngay sau `doc_lo`/`sk`; E5a chạy lại ⇒ `LOI` + trạng thái `LOI`; đột biến M1–M4 (đọc ngoài `try`) ĐỎ |
| D0212-R2-N2 P2 | **ĐÃ SỬA ĐÚNG** — `except LoiLo` giữ câu có tên (≤ 300), exit 2; đột biến M5 · M6 ĐỎ |
| `LoiLo` chỉ mang tên/mã/số? | **CÓ** — 11 `raise` ở `chay_lo_goc.py`, 0 ở `lo_repo.py`; trong `try` kho chỉ 2 chỗ (252 tên mô-đun · 346 `{ky}`); ⛔ tên tệp/ô/TK |
| D0212-R2b-N3 P2 | `ky_tu_lo:346` in nguyên `fls_lo.ky` (`text`, ⛔ CHECK) — an toàn nhờ `lo_repo.py:67`; ghi backlog |

Cổng: `166 passed in 97.43s` · `lint-imports` `Contracts: 11 kept, 0 broken.` · đột biến R2b 6/6 ĐỎ. Chi tiết: `R2_LAT0212_D0212.md` §6.

## R2c (`KQ-430c`) — lỗi đo thật #2 · diff `4c0893b..6edff75`
| Điểm | Kết |
|---|---|
| Lô 43582: tệp hỏng làm chết cả lượt | **ĐÃ SỬA ĐÚNG** — E6: tệp hỏng ĐỎ có tên, tệp sau vẫn đề xuất + lưu, `DE_XUAT_XONG` |
| ① câu ĐỎ ⛔ giá trị ô | ĐẠT — tên tệp + enum của bản (`lo_repo.py:100-126`); ghi nhận `R2c-N1` P2 |
| ② kho đứt ⇒ `JOB_NGOAI_LE` | ĐẠT — E6-kho `OperationalError` ⇒ `LOI`, ⛔ nuốt |
| ③ màn làn C đọc `DE_XUAT_XONG` + `tep_do` | ĐẠT — `test_man_lo_pg.py` xanh; `man_lo.js:451` ⛔ vỡ |
| ④ đột biến | 7/7 ĐỎ |
| P2 mới | `R2c-N1` (`kiem_ban` echo enum `!r`) · `R2c-N2` (exit 0 + màn chỉ "Đã có đề xuất"; khuyến nghị B ở làn C) |

Cổng: `131 passed in 43.74s` · `lint-imports` `Contracts: 11 kept, 0 broken.` Chi tiết: `R2_LAT0212_D0212.md` §7.
