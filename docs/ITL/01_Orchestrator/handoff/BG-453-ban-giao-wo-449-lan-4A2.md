# BG-453 — bàn giao `WO-449` · làn 4A2 · Agent 2 ITL raw (`fls/agent/a2_itl_raw.py`)

| | |
|---|---|
| **Thuộc** | `WO-449` §3 (làn 4A2) · rules v2 §4 (A2-01 … A2-11) |
| **Phát bởi** | phiên `session_015KvjqKUMZs7d8zPuoC427z` (4A2) · phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-test` (R1 → `KQ-454`; R2 → `KQ-455`) |
| **Nhánh** | `isp/4A2` → `claude/bold-galileo-zukpaf-isp/4A2` · nền `b695176`, đã gộp hợp đồng `claude/bold-galileo-zukpaf` @ `b0fad1f` (`c13c841` · `9c068f7` · `5a7bd0d` · `b0fad1f`) |
| **Kho thật · SA** | kho thật `KHONG_CHAM`. **SA: ĐỌC chỉ-đọc** sổ RAW `1md85t…` (5 tab) + sổ H1000 (6 tab `1.3 Ledger`) — `tools/do_a2_voi_raw.py`: MỌI dòng in qua hàm `in_canh` từ lệnh đầu, bản thô ở `/tmp` chmod 700 rồi xoá, chỉ in tên tab / tên cột / số đếm. **0 lần in giá trị** (hàm canh chặn 1 dòng dài; không lộ). Cụm PG riêng cổng **5435** |
| **Trạng thái** | **XONG** A2-01…A2-11 + 3 khoá mới của hợp đồng (`pm` · `plt_phan_bo` · `khac_as_is`) + phép đo SA kỳ 9/2026. **DỞ** §H |

**Một câu:** `dung_itl_raw(ri, mapping_master, ky, *, pe_cdt1=None)` trả 9 khoá `hop_dong_4a.KHOA_KQ_A2`; trên sổ RAW thật kỳ **2026-09** (737 dòng L1 × 31 cột H…AL = **22.847 ô**):
khớp **22.610** · lệch có tên **237** · **lệch chưa giải thích 0**; trên ảnh repo (S·T, 12.601 dòng) khớp **11.954**, lệch **647** (642 có tên · 5 `ANH-LECH-CHUA-GIAI-THICH`).

## A · Việc đã làm (rule → bài)

| Rule | Kết | Bài (`tests/agent/test_a2_itl_raw.py`) |
|---|---|---|
| A2-01 khoá dòng | **ĐẠT** — `khoa_dong` = đúng phép băm của `tools/khuon_dong_bang/_bo_ba_hd1.khoa_ghep` (bài KHOÁ hai bản bằng nhau); Cash luôn `#n`; bank thêm `#n` chỉ khi trùng + `dem["trung_khoa"]`; `AL` = số thứ tự dòng sau `SORT(ngày)`, ⛔ làm khoá | `test_A2_01_*` ×4 |
| A2-02 ghép | **ĐẠT** — hình A/B/C ghép · D/E/F hàng chờ; mã dùng lại Σ ⛔ khớp ⇒ F (⛔ dòng đầu); VND 1.000 / ngoại tệ 0; nối `ID PMLine` (bài PE00012/PI00012 cùng `PMSlip`) | `test_A2_02_*` ×10 |
| A2-03 B nhiều HD | **ĐẠT** — `B_NHIEU_HD` khối `hd`/`cdt1`; H…V để TRỐNG | `test_A2_03_*` ×2 |
| A2-04 Payee 2 đường | **ĐẠT** — đường 2 ⇒ `A2-04:DUONG-2-PI` (đo SA: 71 ô ở kỳ 9) | `test_A2_04_*` ×3 |
| A2-05 PI | **ĐẠT** — AB…AF theo `RI_PI[3:8]` (⛔ gõ cứng tên); W/X ⛔ dựng (SA: AS-IS W/X có giá trị = 0 ô kỳ 9) | `test_A2_05_*` ×2 · `test_ten_cot_RI_PE_PI_doc_qua_hop_dong…` |
| A2-06 LE · AK | **ĐẠT, sửa 2 chỗ nhờ SA** (xem §E): `SPLIT` Sheets = tách theo TỪNG KÝ TỰ của `" - "`; AK chỉ có khi dòng đã có pháp nhân trả | `test_A2_06_*` ×5 |
| A2-07 H1000 | **ĐẠT** trên dữ liệu bịa **và** đo trên sổ H1000 thật (§F); sửa 1 chỗ nhờ đo: tiền tệ RỖNG = không biết | `test_A2_07_*` ×9 |
| A2-08 PLT | **ĐẠT trên dữ liệu bịa** — ⛔ chưa đo trên MID 3 thật (§H) | `test_A2_08_*` ×7 · `test_plt_phan_bo_*` |
| A2-09 Classifying | **ĐẠT** — `classifying_khoi(l1_hang, nguon_hang)`; địa chỉ = `hop_dong_4a.COT_KHOI_L1` (bài khoá nó = `classifying.VI_TRI_CLASSIFYING`) | `test_A2_09_*` ×3 |
| A2-10 `R-A2-LE` · A2-11 | **ĐẠT** — `dem["luat"]` luôn đủ 4 mã A2 (0 là kết quả) | `test_A2_10_*` ×2 · `test_A2_11_*` |
| Khoá hợp đồng mới | **ĐẠT** — `pm` (`COT_PM_CHI_MUC`, `da_ghep` theo A/B/C, B nhiều HD ⇒ False) · `plt_phan_bo` (`COT_PLT_PHAN_BO`; `pe`/`pm` = Σ PE/PM của vendor-tháng, `chia_*` theo CDT1; rỗng khi ⛔ `pe_cdt1`) · `khac_as_is` {mã: [khoa_ghep]} (5 mã A2) | `test_pm_chi_muc_*` · `test_khac_as_is_*` · `test_plt_phan_bo_*` |
| Parity ảnh repo | **MỘT PHẦN** — S·T ô-theo-ô | `tests/agent/test_a2_parity_anh.py` ×5 |
| Hàm canh của công cụ đo | **ĐẠT** | `tests/agent/test_do_a2_voi_raw.py` ×9 |

## B · Tệp

| Tệp | Việc |
|---|---|
| `fls/agent/a2_itl_raw.py` *(mới)* | `dung_itl_raw` · `dung_itl_raw_chi_tiet` (+ danh sách ô "khác AS-IS" có tên) · `classifying_khoi` · `khoa_dong` · `KHAC_AS_IS` · `HD_DONG_TONG` · `NHOM_PLT_HD`. Khoá hàng `l1` = chữ cái `CANON_COLS` (⛔ hằng riêng) |
| `tools/do_a2_voi_raw.py` *(mới)* | đo A2 ↔ L1 AS-IS mọi cột H…AL một kỳ (`--ky`), `--h1000` (A2-07), `--liet-ke-tab`. `in_canh` + `sys.excepthook` |
| `tests/agent/a2_gia.py` · `test_a2_itl_raw.py` · `test_a2_parity_anh.py` · `test_do_a2_voi_raw.py` *(mới)* | RI bịa đúng `RI_*` · 62 · 5 · 9 bài |
| `fls/agent/hop_dong_4a.py` | ⛔ KHÔNG sửa (chỉ gộp bản của orchestrator) |

## C · Hình dạng kết quả (đúng `KHOA_KQ_A2`, theo thứ tự)

`l1` · `l1_nguon` · `hang_cho` · `h1000` · `plt` · `plt_phan_bo` · `pm` · `khac_as_is` · `dem`.
- `l1[i]` khoá = chữ cái canon `A…AL` + `khoa_ghep` · `Sổ` · `Mã TK`; ô ⛔ có = `None`. `l1_nguon[i]` = `{khoa_ghep, A…AL}` → `RI` · `ENGINE` · `H1000` · `PLT` · `TRONG`. `TRONG` = máy ⛔ trả lời (AS-IS `#N/A`) ≠ `RI` + `None` (tra được, ô rỗng).
- A4 lấy `Classifying` bằng `a2_itl_raw.classifying_khoi(l1[i], l1_nguon[i])` (⛔ có cột riêng trong hợp đồng).
- `dem` — số đếm, mỗi khoá nói nó đếm gì: `hinh` (đếm **nhóm mã**) · `dong_theo_hinh` (đếm **dòng bank**) · `luat` (4 mã A2) · `khac_as_is_o` (đếm **ô** theo tên chi tiết) · `classifying_ntmi` (dòng) · `h1000_*` · `plt_*` · `pm_chua_duyet_khoa` (băm 16 hex) · `source_thieu_le` (tên Source — chỉ khi chạy THẬT, ⛔ vào repo).

## D · Trả lời tin orchestrator (09:00–09:05) và GIẢ ĐỊNH còn lại

Q1 (a) · Q2 (a) · Q3 (có bổ sung) — **làm đúng như duyệt**; ảnh PM/PE/PI đủ cột = §H-1 "xin lượt sau". Hợp đồng nhận thêm `pm` · `plt_phan_bo` · `khac_as_is` · tên cột `RI_PE`/`RI_PI` theo tiêu đề thật — đã gộp, bài khoá.

GIẢ ĐỊNH (⛔ đã hỏi):
1. `HD_DONG_TONG = NIS·INT·COM·PIT` = tiền tố trước `|` của HD ⇒ **ĐÃ ĐO**: 228 dòng tổng (COM 22 · INT 69 · NIS 86 · PIT 51) trên 12.074 dòng H1000 có ngày; mã dạng `NIS | …` (khớp `kt3.loai_tu_hd`).
2. Σ H1000 ↔ bank = `Σ(PS Nợ + PS Có)` của **dòng tổng** ↔ `tien = Nợ + Có`. ĐO: 168/176 Số CT khớp (≤ 1.000 VND). [Inference] `Có` thuần ⛔ dùng được: 176/176 lệch (dòng tổng H1000 ghi ở **PS Nợ**).
3. H1000/PLT chỉ điền ô **TRỐNG**, ⛔ đè PM. ĐO: 19 dòng bank có HD/CDT1 của PM ≠ H1000 (đếm, xem §F).
4. PLT: HD nhóm từ KT2 §0; `T` chỉ điền khi RATE còn 1 CDT1; `plt_phan_bo.pe`/`.pm` = Σ vendor-tháng (hợp đồng ⛔ nói rõ).
5. Classifying: ô tra được mà rỗng GIỮ RỖNG (luật B 100% ở `classifying.py`); ô `TRONG` ⇒ `Need to manual input`.
6. Hình D/E/F ⇒ `A2-02_MA_DUNG_LAI` ở `khac_as_is` — **hợp đồng ⛔ có mã riêng cho E (tiền tệ khác nhau) và D**. SA đo kỳ 8/2026: `HINH-E` 58 ô; kỳ 9: 0. Đề xuất thêm mã `A2-02_TIEN_TE_KHAC`/`A2-02_N_BANK_M_PM`, hoặc xác nhận gộp.
7. Dòng L1 do H1000 gán nhãn là **khác AS-IS** nhưng `MA_KHAC_AS_IS` ⛔ có mã (`A2-07_H1000`). **Đề xuất orchestrator thêm** — ⛔ thì A4-12 tính chúng vào trượt HD1. (Kỳ 9: 0 ô nằm trong 737 dòng; toàn tập: 6 dòng bank được gán HD từ H1000.)
8. Bank + cash cùng vào phép ghép PM (AS-IS VLOOKUP trên mọi dòng L1). Đo SA ⛔ tách được 111/112 (L1 ⛔ có cột sổ) ⇒ RI dựng từ L1 đều là `bank`.

## E · Phép đo SA — sổ RAW · kỳ 2026-09 (đếm Ô; mỗi dòng = một cột H…AL)

Mẫu số: **13.153** dòng L1 có ngày (⛔ vào RI: 1.112 hàng ngày ⛔ phải số) · **737** thuộc kỳ · PM 3.909 dòng · PE 2.956 · PI 3.464 · Mapping Master 76 Source. Hình (dòng bank): A 2.437 · B 30 · C 377 · D 27 · E 200 · F 490 · ⛔ mã 100 · ⛔ thấy PM 9.492. Luật ĐỎ toàn tập: `R-A2-LE` 129 · `R-A2-B-NHIEU-HD` 14 · `R-A2-PM-CHUA-DUYET` 79.

| Cột | AS-IS có giá trị | khớp | lệch có tên | lệch chưa giải thích |
|---|---:|---:|---:|---:|
| H | 94 | 726 | 11 | **0** |
| I · O · P | 13 | 736 | 1 | **0** |
| J · W · X · Z · AA · AF | 0 | 737 | 0 | **0** |
| K · Q · R | 81 | 727 | 10 | **0** |
| L · M · N · AH | 94 | 726 | 11 | **0** |
| S | 93 | 726 | 11 | **0** |
| T · U | 87 | 727 | 10 | **0** |
| V | 86 | 727 | 10 | **0** |
| Y | 13 | 665 | 72 *(F 1 · `A2-04:DUONG-2-PI` 71)* | **0** |
| AB · AC | 77 | 729 | 8 | **0** |
| AD | 40 | 730 | 7 | **0** |
| AE | 50 | 736 | 1 | **0** |
| AG | 702 | 737 | 0 | **0** |
| AI | 77 | 734 | 3 | **0** |
| AJ | 28 | 735 | 2 | **0** |
| AK | 86 | 730 | 7 | **0** |
| AL *(chỉ so CÓ/KHÔNG — `ITL#No` = số thứ tự lưới, A2-01)* | 702 | 737 | 0 | **0** |
| **Tổng 31 cột** | | **22.610** | **237** | **0** |

Lệch có tên theo tên: `A2-02:HINH-F` 166 ô · `A2-04:DUONG-2-PI` 71 ô. Cột I·O·P/K·Q·R/AB·AC… ghép cặp vì cùng nguồn một dòng PM/PI (con số giống nhau là CÓ CHỦ Ý, ⛔ trùng hợp).

**Hai lỗi của FLS do phép đo bắt (đã sửa + bài ghim):**
1. `AI`/`AJ` lệch 26 ô: `SPLIT(L, " - ")` của Google Sheets tách theo **từng ký tự** của chuỗi (`split_by_each` mặc định) — mỗi khoảng trắng và gạch nối là dấu tách. Tách đúng chuỗi `" - "` ⇒ 26 ô lệch; tách từng ký tự ⇒ 0. (`_split_sheets`, bài `test_A2_06_SPLIT_Sheets…`.) Hệ quả: `AK = (AG = AH)` so LE với **mảnh đầu**.
2. `AK` lệch 616 ô: AS-IS chỉ có `AK` ở dòng đã có pháp nhân trả (86); FLS cũ ghi `FALSE` cho dòng ⛔ PM (702). Sửa: `AK` chỉ khi `AH` ≠ rỗng (bài `test_A2_06_AK_chi_co_khi…`).

**Kỳ khác (cùng công cụ, đo thêm):** 2026-08: 22.444 ô = khớp 22.023 + có tên 421 + **chưa giải thích 0** (`HINH-F` 267 · `HINH-E` 58 · `DUONG-2-PI` 96). 2026-10: 32.178 ô = khớp 32.021 + có tên 143 + **chưa giải thích 14** — đều là MỘT dòng L1 (14 ô) mà FLS ghép PM còn AS-IS L1 `#N/A`; cùng kiểu với 5 dòng trong ảnh (§G). [Inference] AS-IS chưa tính lại sau khi PM thêm dòng; ⛔ kiểm chứng được.

## F · Phép đo SA — H1000 (A2-07) — sổ H1000, 6 tab `1.3 Ledger`

Đếm dòng có ngày theo tab: 969 · 7.585 · 588 · 412 · 2.520 · 0 = **12.074** — **khớp từng tab** với KT3 §1. Số đếm A2-07 (kỳ ⛔ lọc — H1000 nối theo Số CT):

| Phép đo | Số | Đếm gì |
|---|---:|---|
| dòng TỔNG theo tiền tố HD | 228 | dòng H1000 (COM 22 · INT 69 · NIS 86 · PIT 51) |
| Số CT khác nhau có dòng tổng | 176 | Số CT *(KT3 nói 172 — lệch 4, [Unverified] KT3 dùng băm + điều kiện khác)* |
| … Σ khớp bank (≤ 1.000 VND) | **168** | Số CT *(KT3: 165/172 = 95,9% — FLS 168/176 = 95,5%)* |
| dòng bank hàng chờ `H1000_SIGMA` | 10 | dòng bank (8 Số CT) |
| dòng bank hàng chờ `CHO_NGUOI` (nhiều HD tổng) | 0 | dòng bank |
| dòng bank được gán HD từ H1000 | 6 | dòng bank (ô S trống ở PM) |
| xung đột với PM (HD/CDT1 PM ≠ H1000) | 19 | dòng bank |
| dòng H1000 ⛔ Số CT | 701 | dòng *(KT3: 701 — khớp)* |
| Số CT H1000 ⛔ có ở bank | 0 | Số CT |
| chi tiết phân bổ ra file 2/2 | 9.710 | dòng H1000 (⛔ cộng vào file 1/2) |

**Lỗi đo bắt:** 9/176 Số CT dòng tổng ⛔ ghi `Đơn vị tiền tệ` mà Σ vẫn khớp bank; coi "rỗng ≠ VND" ⇒ 17 Số CT lệch; coi rỗng = không biết (như `pm_join._cur`) ⇒ 8. Sửa + 2 bài (`test_A2_07_tien_te_H1000_*`).
**Việc dở A2-07:** 19 dòng xung đột HD/CDT1 giữa PM và H1000 ⇒ cần chủ/BA quyết bên nào thắng (hiện PM thắng, đếm).

## G · Parity trên ảnh 23/11 repo (`test_a2_parity_anh.py`)

12.601 dòng × 3.909 PM; ngày hằng, `PS Có` = `tien`. Chỉ S·T đo được ô-theo-ô (ảnh PM ⛔ mang `Loại GD` · PE/PI · payee). Hình theo dòng bank: A 2.438 · B 30 · C 404 · D 27 · E 201 · F 438 · ⛔ mã 100 · ⛔ thấy PM 8.963.

| Phép so (dòng mà S **và** T) | Số |
|---|---:|
| trùng AS-IS | **11.954** |
| `A2-02:HINH-F` 410 · `HINH-E` 190 · `HINH-D` 27 · `A2-03:B-NHIEU-HD` 14 | 641 |
| `A2-02:CANON-REF` (FLS ghép nhờ `canon_ref`; chuỗi ⛔ trùng ngoài hoa/thường · khoảng trắng) | 1 |
| `ANH-LECH-CHUA-GIAI-THICH` (ref y hệt ở PM, AS-IS L1 `#N/A`) | 5 |
| `KHONG-GIAI-THICH` | **0** *(bài ĐỎ nếu ≠ 0)* |

Cột H·Y·AB·AC·AD khai `KHONG_DO_DUOC_TREN_ANH` (ảnh L1 có giá trị ở 5 vị trí ấy, ảnh PM ⛔ có nguồn) — **đã được phép đo SA §E thay thế**; bài ảnh giữ để chạy offline.

## H · Đột biến (chứng minh bài ĐỎ — trả nguyên sau mỗi lượt)

M01 Cash ⛔ `#n` · M02 nối `PMSlip` · M03 bỏ B nhiều HD · M04 lọc `Status_Final` · M05 bỏ Payee đường 2 · M06 dung sai H1000 ×10 · M07 PLT `n` theo thứ tự dòng · M08 H1000 đè PM · M09 bỏ đếm `R-A2-LE` · M10 `AL` khi AG rỗng · M11 Classifying ⛔ phân biệt `TRONG` · M12 khoá bỏ Source · M13 lấy dòng đầu ở D/E/F · M14 AK luôn TRUE · M15 PI tra theo `ID PELine` · M16 PI luồng ⛔ tra PE · M17 `SPLIT` theo chuỗi · M18 AK ⛔ cần AH · M19 `da_ghep` luôn True · M20 `chia_pe` = 0 · P1 parity D/E/F lấy dòng đầu · P2 parity `canon_ref` → chuỗi thô · G1 hàm canh bỏ điều kiện chặn. **24/24 ĐỎ**; lượt đầu M02 (đột biến `line=` ở `DongPM`) **sống** — vô nghĩa vì `N` lấy từ hàng RI; đổi thành "dòng đầu cùng slip" thì ĐỎ.

## I · Cổng

| Lệnh | Dòng KẾT nguyên văn |
|---|---|
| `pytest tests/agent/test_a2_itl_raw.py tests/agent/test_a2_parity_anh.py tests/agent/test_do_a2_voi_raw.py` | `76 passed` |
| `pytest tests/agent tests/adapters tests/bao_cao tests/canon tests/ledger` | xem §K |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 59 tuyen` |
| `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 39/39 nut co mat trong CA 2 ban` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (634 file, 3589 bang, 1038 o ngay, 109 ma QD), khong chi 'khong thay loi'` |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `docs/ITL/_tools/khop_owner.py --kiem` | **LỆCH ở nền `b695176` y hệt** (đo 2 lượt: nền và nhánh — `B1`/`C6` "ĐỔI TRẠNG THÁI"); ⛔ do làn này |
| `tools/kiem_so_song.py` | ⛔ chạy được ở container Linux (`FileNotFoundError: .venv/Scripts/lint-imports.exe` — đường Windows cứng) |
| `pytest` toàn bộ · `--duong-nen` | **CHƯA chạy** — pytest toàn bộ ≈ 40 phút ở máy này (đã chạy dở 60% lượt đầu: có bài đỏ ở nhóm ⛔ thuộc làn); orchestrator chạy khi gộp |

## J · Chỗ yếu · việc dở

1. **A2-08 PLT chưa đo trên MID 3 thật.** Phía bank dựng khoá từ `Y` + `AB` của L1 (đường PM/PI) — AS-IS dùng `ID Payee`/kỳ DV ở **ITL Ledge** (gồm Manual input) ⇒ kỳ vọng nhiều dòng MID 3 ⛔ khớp ở A2 (⇒ chạy lại sau A3). Cần lượt đo: đọc 4 tab MID 3 (cột B/F/H/L) rồi đếm khớp/lệch khoá.
2. **Ảnh PM/PE/PI đủ cột + L1 đủ 38 cột** vẫn chưa đóng băng trong repo (phép đo SA thay, nhưng bài offline chỉ S·T).
3. 19 dòng bank PM-vs-H1000 xung đột HD/CDT1 (§F).
4. `R-A2-LE`: `LY_DO_HANG_CHO` ⛔ có mã LE ⇒ ĐỎ chỉ ở `dem["luat"]` + `source_thieu_le`.
5. 14 ô kỳ 10 + 5 dòng ảnh "AS-IS `#N/A` mà FLS ghép được" chưa giải thích được nguồn.
6. `ten_cot_l1()` đã BỎ (hợp đồng: CSV tiêu đề = chữ cái canon rồi cột kỹ thuật).
7. Hiệu năng: 13.153 × 3.909 + H1000 12.074 chạy ≈ vài giây; chưa thử ≥ 10⁵ dòng.

## K · pytest nhóm liên quan

(điền sau lượt chạy)
