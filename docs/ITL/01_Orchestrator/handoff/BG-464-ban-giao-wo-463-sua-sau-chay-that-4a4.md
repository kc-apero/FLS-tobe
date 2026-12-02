# BG-464 — bàn giao `WO-463` · sửa 4 phát hiện của lượt chạy THẬT kỳ 2026-09 (`KQ-462` §7) · làn 4A4

| | |
|---|---|
| **Nhánh** | `isp/4A4` → `claude/bold-galileo-zukpaf-isp/4A4` · nền `478f590` đã gộp (⛔ rebase · ⛔ force) |
| **Mã** | `fls/agent/a4_soat.py` · `tools/chay_4a.py` · `tools/do_a2_voi_raw.py` (tệp làn 4A2 — thêm 3 hàm + 1 cờ, ⛔ đổi hành vi cũ) |
| **Bài** | `tests/agent/test_a4_wo463.py` (mới, 15 + 13 sau R1 = 28) · `test_chay_4a.py` (+8) · `test_do_a2_voi_raw.py` (+4) · `test_a4_soat.py` (bỏ 10 bài vị từ cũ `ENGINE`/Classifying-ảnh, đổi 2: A4-07 ngoài kỳ · A4-14) |
| **Hợp đồng** | `hop_dong_4a.py` ⛔ sửa · ⛔ nạp rule · ⛔ khoá thật · ⛔ mô hình |
| **Riêng tư** | chỉ tên cột · số đếm; tệp ra của lượt chạy thật ở `/tmp`, đã XOÁ sau khi đếm |

**Chạy lại chuỗi kỳ 09 (dòng đầu, như `KQ-462`): A3 chạy với khoá TẠM (`secrets.token_bytes` trong tiến trình), 0 rule, `ncc=None` ⇒ số A3 là NỀN; HD1 dưới đây là HD1 mới (danh sách AS-IS trượt SỐNG).**

## S1 · `_hinh_a` vế (i) = ô `N` có giá trị
| | trước | sau |
|---|---|---|
| nguồn ô `N` của A2 thật, dòng hình A kỳ 09 | `RI` 83/83 · `ENGINE` 0 | (đo, không đổi) |
| `_hinh_a` trên A2 thật | vế `ENGINE` ⇒ **0**/83 | ô `N` có giá trị ⇒ **83** (mong 83 ✓) |
Bài: `test_S1_A2_that_*` chạy trên `dung_itl_raw` THẬT (bank A · C×2 · B; đo `dong_theo_hinh = {A 1 · B 1 · C 2}` ⇒ bốn dòng cùng có `ID PMLine`, chỉ MỘT là hình A). Đột biến M1 (khôi phục vế `ENGINE`) ⇒ ĐỎ.

## S2 · AS-IS trượt từ MỘT bản khai SỐNG
- **Một bản khai:** `tools/do_a2_voi_raw.py::loi_15_hang` (AS-IS lỗi cả 15 cột H…V) + `dong_as_is_truot` (∧ ô `N` có giá trị, trong kỳ) + cờ `--ghi-as-is-truot <tệp>` (JSON 600 `{ky, n, khoa_ghep}`). `_ung_vien_truot` (vế Classifying-ảnh 23/11) **XOÁ** khỏi `a4_soat.py` (bài kiểm `"_ung_vien_truot" not in vars(s4)`).
- **Nối:** `chay_4a --as-is-truot <tệp>` đọc TRƯỚC hai cửa sổ cách ly (⛔ vào A2/A3/mô hình) ⇒ `soat(khac_as_is={MA_TRUOT: khoá}, as_is_truot_mong=n)`; mã gán qua đường `khac_as_is` sẵn có cho cả 7 khối của dòng (đúng `COT_CUA_MA` của công cụ đo: cột H…V · Y · AB…AK).
- **Đ5:** có đáp án HD1 mà ⛔ danh sách sống ⇒ `chua_do` "`A2-02_AS_IS_TRUOT` chưa đo" (ĐỎ, ⛔ gán 0 im lặng); khoá `A2-02_AS_IS_TRUOT` mà A2 tự mang trong `kq_a2` ⛔ tính là "đã đo"; có danh sách mà ⛔ `mong` ⇒ `chua_do`; gán ≠ mong ⇒ `chua_do` (in cả hai số); gán > hình A của kỳ ⇒ `chua_do`; có dòng gán mà ⛔ chỉ mục `pm` ⇒ `chua_do`. `chay_4a`: tệp sai kỳ / sai cấu trúc ⇒ thoát 2.
- **Đo sống (cùng lượt, `do_a2_voi_raw --ky 2026-09`):** `22.847 ô = khớp 22.610 + lệch có tên 237 + chưa giải thích 0` · AS-IS trượt **0**/737 dòng kỳ; **mẫu số Đ3:** AS-IS lỗi cả 15 cột **643** dòng · FLS có `ID PMLine` **83** dòng · giao **0**. `mong` (`n` trong tệp) = **0** = gán **0** (cạnh nhau trong BAO_CAO §4).
- ⚠ **Đính chính (R1-09):** `6` của 4A2/`hop_dong_4a` đếm **TOÀN TẬP** (mọi tháng), `0` ở đây đếm **kỳ 09** — hai nhãn khác (Đ4). ⛔ khẳng định "sổ SỐNG đã đổi": [Inference] cả hai có thể cùng đúng (6 dòng nằm ở tháng khác; kỳ 10 theo `R1_4A_4A2.md` có ≥ 1 dòng). Nhánh S2 mang danh sách KHÁC rỗng **chưa chạy trên sổ sống lần nào** (0 = 0) — cần `do_a2_voi_raw --ky 2026-10 --ghi-as-is-truot` + `chay_4a --as-is-truot` (cần khoá SA).
- Đột biến: M2 (bỏ `chưa đo`) · M3 (bỏ so mong) · M4 (key của A2 coi là đã đo) · M5 (bỏ cổng gán > hình A) · M9 (gán không giao kỳ) · M13 (`chay_4a` bỏ mong) · M14 (bỏ kiểm kỳ) · M15 (`do_a2` bỏ điều kiện `N`) · M16 (chỉ cột H) ⇒ cả 9 ĐỎ.

## S3 · lọc theo `ky`
`Ctx.khoa_ky` = dòng L1 có ngày thuộc `ky`; L1 toàn tập vẫn là ngữ cảnh ghép (khớp chéo tháng giữ nguyên). Lọc: `ITL_ADJUST` (+`_NGUON`) · `L1` (+`_NGUON`) · `HANG_CHO` (A2/A3/A4) · `DE_XUAT` · `BAT_THUONG` (⛔ bỏ bất thường của dòng L1 NGOÀI kỳ; khoá lạ giữ) · `sua` · A4-14 (chỉ tháng lương = kỳ; nhãn HD1 vẫn gán mọi tháng) · hình A của kỳ. A4-01 giữ trên toàn tập (so L1↔ITL cả ngữ cảnh). BAO_CAO: "dòng L1 của kỳ **N** (ngữ cảnh toàn tập **M**)".
Đổi hành vi có chủ ý: dòng ngoài kỳ ⛔ còn là bất thường A4-07 của kỳ (bài `test_A4_07_dong_ngoai_ky_*` đổi theo).
| số đếm (kỳ 09) | trước (`KQ-462`) | sau |
|---|---|---|
| dòng L1/ITL ra | 13.153 | **737** (mong 737 ✓) |
| hình A của kỳ · hàng chờ `HINH_F` | 2.437 (mọi tháng) · 11 | **83** · **11** (mong 83 · 11 ✓) |
| hàng chờ tổng | 3.171 | **61** (`HINH_F` 11 · `A4_GO_GHEP` 50) |
| bất thường tổng | 15.224 | **107** (A4-03 17 · A4-07 40 · A4-09 50) |
| A4-09 (ĐỎ) · A4-07 · A4-10 · A4-14 · A4-15 | 1.396 · 12.456 · 389 · 17 · 114 | **50** · **40** · 0 · 0 · 0 |
Đột biến: M6 · M7 · M8 · M10 · M11 · M17 (A4-14 toàn tập) ⇒ ĐỎ.
Ngoài phạm vi (⛔ lọc): `H1000_CHI_TIET` (9.710 dòng, theo `Kỳ lương` của H1000, ⛔ theo ngày L1) và `PLT_LIEN_KET`.

## S4 · `Mã TK`
- (a) **Đo:** đường A1 thật `chuan_hoa` trên fixture sao kê `bank_transactions_sd1` + `sd4`: RI **48** dòng (2 × 24) · `Mã TK` **có 48 · không 0** ⇒ A1 điền `Mã TK` ở mọi dòng. Bài `test_S4_A1_that_dien_Ma_TK_*` ghim số đếm + mẫu số 48 (Đ3).
- (b) ⇒ **⛔ sửa tệp làn 4A1** (`fls/nap_csv/` đã dùng `MAU_TRICH` của hợp đồng). Lỗ ở lượt 1 nằm ở script dựng RI từ L1 NGOÀI repo (để `Mã TK` trống); lượt này script điền bằng `hd.MAU_MA_TK` ⇒ CCR 41 nhóm · 287 dòng (như `KQ-462`).
- (c) A4-07: kỳ có dòng mà `Mã TK` rỗng ở MỌI dòng ⇒ `CHUA_DO` + `chua_do` (⛔ "0 nhóm" xanh); chỉ một số dòng rỗng ⇒ vẫn đo (CHI_BAO từng dòng). Đột biến M12 ⇒ ĐỎ.

## Kết chạy lại kỳ 09 (A3 khoá TẠM · 0 rule)
`KẾT: ĐỎ` — duy nhất do A4-09 (cấu hình, ngoài phạm vi): 50 giá trị ngoài danh mục ảnh `tests/fixture/cau_hinh/` (48 `id_payee` · 2 `cdt1`). HD1: mẫu số **4.585** ô · khớp **39** · lệch **0** · FLS trống **4.546** ⇒ **0,85 %**; khác AS-IS có tên 574 (`A2-02_HANG_CHO_DEF` 63 · `A2-02_MA_DUNG_LAI` 14 · `A2-04_PAYEE_PI` 497); `A2-02_AS_IS_TRUOT` 0 (mong 0, hình A của kỳ 83). A4-01 XANH (4.269 nhóm = 4.269). V1 tự áp 17 · chờ người 0 · mô hình 0 lần. Cách ly ① 15 tệp · ② 12 tệp · vi phạm 0 · mạng 0.

## Cổng
| cổng | kết |
|---|---|
| 6 tệp lõi (`test_a4_wo463` · `test_a4_soat` · `test_chay_4a` · `test_chay_lo_goc_4a` · `test_do_a2_voi_raw` · `test_a2_itl_raw`) | xanh (202 bài ở bốn tệp đầu + `do_a2`) |
| `pytest` toàn bộ (cụm 5437, cụm TRỐNG) | **7.634 passed · 15 failed · 15 errors · 4 skipped · 2 xfailed** = 7.670 thu thập ≥ sàn `MONG_PYTEST_TOAN_BO` 7.654 |
| 15 failed | 12 bài `SO_THAT`/`oracle` cần dữ liệu thật trong kho (cụm 5437 trống) · 2 `test_03_dung_app` (`git archive` — clone nông) · 1 `test_S0_R3_02` (sàn của orchestrator) — ⛔ chạm `a4`/`chay_4a`/`do_a2` |
| 15 errors | 15 bài giao diện web/trình duyệt lỗi ở bước dựng (`ERROR at setup`: điều hướng phím · kéo xuống · hoàn tác · số kế toán · …) — ⛔ chạm làn; `pytest tests/staging` chạy riêng: **479 passed · 2 failed** (hai bài `test_03_dung_app`) · **0 errors** |
| `kiem_tai_lieu` · `lint-imports` · `quet_pii_repo` | ĐẠT (662 tệp · 3.756 bảng) · `11 kept, 0 broken` · `0 chỗ số TK cá nhân · 0 tệp` |

## Dở · rủi ro
- 15 failed / 15 errors **ngoài làn**, KHÔNG chạy lại trên nền sạch để so (hết thời gian) — [Inference] dữ liệu kho thật vắng (cụm 5437 trống) và môi trường trình duyệt; orchestrator đối chiếu bằng `--duong-nen`.
- Bản đo sống của S2 là SỐNG: một lượt đọc thiếu ⇒ cổng `mong` hàng thô của `do_a2_voi_raw` ĐỎ trước khi tính.
- **P2 BACKLOG** (orchestrator quyết 02/12: giữ, ⛔ sửa giờ): `chay_lo_goc` (lô) chưa truyền `--as-is-truot` ⇒ HD1 qua lô ra `chưa đo` (ĐỎ — Đ5 đúng) tới khi lô gọi `do_a2_voi_raw --ghi-as-is-truot`.
- Backlog: R1-05 · R1-06 · R1-10 · R1-11 (BG-459 §H) giữ nguyên.

## Vòng sửa sau R1 (`KQ-465` TRƯỢT P0 0 · P1 4 · P2 11 @ 8521ec8) — mã `0e49fc3`
Mỗi sửa: bài ĐỎ trước (R1-01/02 đo ĐỎ trước khi sửa; R1-03/04 là bài THIẾU ⇒ chạy xanh trên mã đúng, chứng minh bằng đột biến SỐNG → ĐỎ).
| mã R1 | đã làm | tệp:dòng | bài | đột biến → |
|---|---|---|---|---|
| `R1-01` (P1) | `soat`: `ky` có mà `khoa_ky` rỗng ⇒ `chua_do` "kỳ N không có dòng L1 nào (ngữ cảnh toàn tập M)" ⇒ `KẾT ĐỎ` (Đ3); `chay_4a` đi theo cùng đường | `a4_soat.py:950` | `test_a4_wo463::test_R1_01_ky_khong_co_dong_L1_nao_*` · `test_chay_4a::test_R1_01_ky_khong_co_dong_RI_nao_*` | MR01 ĐỎ |
| `R1-02` (P1) | Phương án **A** (khuyến nghị R1, Đ5): `Ctx.ngay_hong` = dòng có ngày rỗng / ⛔ `YYYY-MM-DD` ⇒ `chua_do` nêu SỐ dòng (⛔ in giá trị) + `dem["so_dong_ngay_hong"]`; ngày ISO hợp lệ ngoài kỳ = ngữ cảnh, ⛔ báo | `a4_soat.py:155` · `:263` · `:948` | `test_R1_02_*` ×6 tham số (`""` · `01/09/2026` · `2026-9-01` · `2026-13-40` · `hom nay` · `20260901`) + đối chứng ngoài kỳ hợp lệ | MR02 ĐỎ · MR02b (bỏ regex, chỉ `fromisoformat`) ĐỎ nhờ ca `20260901` |
| `R1-03` (P1) | bài cô lập từng vế của `_hinh_a` trên `Ctx` (⛔ sửa mã): (ii) `Số CT` trùng dòng ⛔ PMLine · (iii) cùng `ID PMLine` Số CT khác · ngữ cảnh toàn tập cho `ref_n` và `line_n` (dòng tháng 08) | `test_a4_wo463.py:234-` | `test_R1_03_dieu_kien_ii_*` · `_iii_*` · `_ngu_canh_toan_tap_ref_n_*` · `_line_n_*` | M22 · M23 · M26 · M27 ĐỎ (trước: SỐNG) |
| `R1-04` (P1) | hai bài cho nhánh Đ5 của A4-12: có danh sách mà ⛔ `mong`; gán > 0 mà `pm` rỗng (khẳng định đúng chuỗi "chỉ mục `pm`", ⛔ lẫn nhánh gán > hình A) | `a4_soat.py:850` · `:854` | `test_R1_04_co_danh_sach_ma_thieu_mong_*` · `test_R1_04_gan_lon_hon_0_ma_pm_trong_*` | M3b · Mpm ĐỎ (trước: SỐNG) |
| `R1-12` (P1, orchestrator nâng) | `KQ-462 §2`: bỏ Σ Nợ/Có theo tiền tệ, thay số DÒNG theo tiền tệ (VND 230 · USD 473 · SGD 25 · HKD 9 = 737). `BG-464` ⛔ có Σ. ⚠ lịch sử commit `5e708b1` còn bản cũ (⛔ viết lại) — orchestrator báo chủ | `KQ-462 §2` | `grep tỷ` = 0 ở KQ-462 · BG-464 | — |
Đột biến vòng này **9/9 ĐỎ** (M22 M23 M26 M27 M3b Mpm MR01 MR02 MR02b); cộng 17 của vòng trước.

### P2 → BACKLOG (⛔ sửa vòng này, theo lệnh orchestrator)
| mã | nội dung | ghi chú |
|---|---|---|
| `R1-05` | còn hai bản vị từ AS-IS trượt trong `do_a2_voi_raw` (hàng `:295` · ô `:438`); thêm một bản khác định nghĩa ở `test_a2_parity_anh.py:81` (4A2) | bản ô nên tra `k in tap_truot` |
| `R1-06` | cổng "gán > hình A" so SỐ, ⛔ so TẬP (dòng hình C với `mong` khớp qua cổng) | `set(khoa) <= hinh_a` hoặc ghi vào hợp đồng |
| `R1-07` | `ghi_as_is_truot` ghi đè tệp có sẵn giữ quyền cũ (0644); đường tệp ⛔ buộc ngoài repo | `os.fchmod(fd, 0o600)` + `thu_muc_ngoai_repo` |
| `R1-08` | `do_a2_voi_raw` ghi tệp danh sách TRƯỚC cổng "kỳ rỗng" | chuyển ghi xuống sau cổng |
| `R1-09` | đã ĐÍNH CHÍNH ở §S2 ⚠ (6 toàn tập ≠ 0 kỳ 09); nhánh danh sách KHÁC rỗng chưa chạy trên sổ sống | cần khoá SA |
| `R1-10` | bài yếu: `chay(lo) in (0, 1)` · `A or not B` · bài "kết" chỉ số đếm · bài cửa sổ chỉ `VI PHẠM 0` · `M4b` SỐNG | thay bằng khẳng định thật |
| `R1-11` | BAO_CAO §1 thiếu nhãn phạm vi (nhóm A4-01 toàn tập cạnh dòng ITL của kỳ) · `so_dong_itl` suy từ `khoa_ky` | thêm "(toàn tập)"; đo từ tệp ra |
| `R1-13` | lô `chay_lo_goc` ⛔ truyền `--as-is-truot` ⇒ HD1 "chưa đo" (Đ5 đúng) — **quyết orchestrator: giữ** | — |
| `R1-14` | hai chỗ lọc kỳ độc lập (`Ctx.khoa_ky` · `chay_4a.cua_ky`); A4-14 theo tháng lương | `chay_4a` lấy `khoa_ky` từ `Ctx` |
| `R1-15` | `test_S0_R3_02`: sàn `MONG_PYTEST_TOAN_BO` 7654 < thu thập — orchestrator nâng khi gộp (⛔ làn sửa sàn) | số thu thập mới: xem dòng Cổng |

### Cổng sau vòng sửa
| cổng | kết |
|---|---|
| `pytest tests/agent tests/adapters/test_sao_ke.py tests/nap_csv` (cụm 5437 trống) | **1661 passed · 0 failed · 0 error** (lượt đầu 1 failed + 22 errors do cụm PG 5437 tắt giữa chừng — dựng lại `--cong 5437` rồi chạy lại: xanh) |
| số bài thu thập toàn bộ (`--collect-only`, cộng theo tệp) | **7684** (7670 + 14 bài vòng sửa) ⇒ `R1-15`: sàn `MONG_PYTEST_TOAN_BO` cần 7654 → **7684** (⛔ làn sửa sàn — orchestrator nâng khi gộp) |
| `lint-imports` · `quet_pii_repo` · `kiem_tai_lieu` | `11 kept, 0 broken` · `0 chỗ số TK cá nhân · 0 tệp` · ĐẠT (664 tệp · 3.765 bảng) |
| `pytest` toàn bộ | ⛔ chạy lại (vòng trước: 7.634 passed · 15 failed · 15 errors ngoài làn; R1 đo nền 478f590 cũng 14 + 14) |
