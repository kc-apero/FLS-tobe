# KQ-426 — R2 lát 02/12 · làn C (`WO-423` · `BG-424 §J` @ `01acf43`)

| | |
|---|---|
| **Kết** | **ĐẠT** — P0 **0** · P1 **0** · P2 **2** (mới) |
| **Người kiểm** | `fls-test` (phiên con cloud của orchestrator) |
| **Báo cáo đầy đủ** | `docs/ITL/04_Test/review/R2_LAT0212_C0212.md` |
| **Phạm vi** | 4 commit của làn C sau `20f132c`: `c8439d3` · `96c3838` · `70d7025` · `01acf43` (⛔ mở rộng) |

**R1 → R2:** `R1-01 · 02 · 03 · 04` (P1) và `R1-06 · 07 · 10` (P2) **ĐÃ SỬA ĐÚNG**. Đo bằng hàm THẬT của A (`NEN`) + `goi_job` THẬT của D (`D0212`): `canh_bao` W-SO-MO-HO tới `duyet` + `GET`, `doi_chieu.ket` vẫn XANH · biến thiếu ⇒ 503 `FLS-JOB-CHUA-CAU-HINH` với `detail` = tên biến (giá trị đặt thử ⛔ lộ) + ghi `LOI` · `sigma` phẳng khớp `_sigma` thật · hạn 30' = `--task-timeout=1800s` (`--max-retries=0`).
**Đột biến 8/8 ĐỎ** (API + màn Chromium), gồm DB-3/DB-8 từng sống sót ở R1. Cổng: làn C `161 passed` · `soi_bang_tuyen` 59 · `lint-imports` 11 kept · `kiem_tai_lieu` · `kiem_thuyet_minh` 39/39 · `pg_verify: khop`.

**P2 mới (backlog, ⛔ chặn):** `R2-N1` hạn đúng bằng task-timeout, đo từ lúc kích ⇒ ⛔ biên an toàn (đề xuất 35') · `R2-N2` `quy_tac_dau` list/dict ⇒ 500 `FLS-INTERNAL` thay vì 400 (`lo_repo.kiem_ban`).
**Nợ gộp:** cây `C0212` chưa có `goi_job.py` · `chay_lo_goc.py` · `13_job_lo.sh` (D) — `_tim_goi_job` ⇒ `None`/503 tới khi gộp `D0212` (thử: 0 xung đột). Chưa chạy: `pytest` toàn bộ · `--duong-nen` · `kiem_so_song` · `khop_owner`.
