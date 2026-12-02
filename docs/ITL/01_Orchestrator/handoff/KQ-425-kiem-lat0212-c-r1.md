# KQ-425 — R1 lát 02/12 · làn C (`WO-423` · `BG-424` @ `7ff2a0a`)

| | |
|---|---|
| **Kết** | **TRƯỢT** — P0 **0** · P1 **4** · P2 **6** |
| **Người kiểm** | `fls-test` (phiên con cloud của orchestrator) |
| **Báo cáo đầy đủ** | `docs/ITL/04_Test/review/R1_LAT0212_C0212.md` (ma trận · chi tiết · đối chiếu GIẢ ĐỊNH §G · lệnh + dòng KẾT) |
| **Gửi** | `DEV` làn C (sửa P0 + P1; P2 ⇒ backlog trong BG; thêm mục "Vòng sửa sau R1" vào `BG-424`) → `KQ-426` (R2) |

**P1 (NÊN SỬA — tìm bằng hàm THẬT của A `NEN` + `goi_job` THẬT của D `D0212` qua cửa của C, bản giả ⛔ thấy):**

| Mã | Một câu |
|---|---|
| `C0212-R1-01` | `canh_bao` W-SO-MO-HO của A rơi mất ở `_doi_chieu_thu` + màn ③ ⛔ hiện (`xu_ly.py:1484`) |
| `C0212-R1-02` | `ChuaCauHinhJob` ⇒ 502 `FLS-JOB-LOI` + ghi `LOI` oan, ⛔ phải 503 có tên biến (`xu_ly.py:1572-1582`) |
| `C0212-R1-03` | `sigma` thật phẳng `no_mong/no_ri…`, màn đoán `{goc,ri}` ⇒ số RI nằm dưới cột "Từ tệp gốc" (`man_lo.js:284-300`; bản giả bịa hình ở `tests/nap_csv_gia.py:28`) |
| `C0212-R1-04` | lô kẹt `CHAY` khi Job chết cứng: ⛔ huỷ · ⛔ hết hạn · hai nút khoá · hỏi lại 5 giây mãi (`xu_ly.py:1658`, `man_lo.js:31,398-400`) |

**Đã ĐẠT (có số đo):** chỉ-thêm 3/3 bảng (UPDATE/DELETE/TRUNCATE ⇒ `INV-I08`; bỏ trigger ⇒ KHÔNG lỗi) · trần 8 MiB chỉ tuyến tải tệp · `actor` từ phiên (thân có `actor` ⇒ 400) · `duyet` ĐỎ / `chay` KHUON_MOI ⇒ 409 · tải về không lộ lô khác (404) · 191 bài của làn xanh · `soi_bang_tuyen` 59/59 · `lint-imports` 11 kept · `kiem_tai_lieu` · `kiem_thuyet_minh` 39/39 · gộp tạm C+NEN+D0212: 0 xung đột. Đột biến ĐỎ: DB-1/2/5/6/7; **sống sót:** DB-3 (⇒ R1-06), DB-8 (⇒ R1-01).

**Không chạy:** `pytest` toàn bộ · `--duong-nen` · `kiem_so_song` (đòi `.venv/Scripts/lint-imports.exe`) · `khop_owner --kiem` (kho rỗng). Sàn `MONG_PYTEST` (`test_S0_R3_02`) đỏ đúng như BG-F — việc gộp.
