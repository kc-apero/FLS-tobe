# BG-453 — bàn giao `WO-449` · làn 4A2 · Agent 2 ITL raw (`fls/agent/a2_itl_raw.py`)

| | |
|---|---|
| **Thuộc** | `WO-449` §3 (làn 4A2) · rules v2 §4 (A2-01 … A2-11) |
| **Phát bởi** | phiên `session_015KvjqKUMZs7d8zPuoC427z` (4A2) · phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-test` (R1 → `KQ-454`; R2 → `KQ-455`) |
| **Nhánh** | `isp/4A2` → `claude/bold-galileo-zukpaf-isp/4A2` · nền `b695176`, đã gộp hợp đồng `claude/bold-galileo-zukpaf` @ `f53e58f` (`c13c841` · `9c068f7` · `5a7bd0d` · `b0fad1f` · `434ded6` · `f53e58f`) |
| **Kho thật · SA** | kho thật `KHONG_CHAM`. **SA: ĐỌC chỉ-đọc** sổ RAW `1md85t…` (5 tab) + sổ H1000 (6 tab `1.3 Ledger`) — `tools/do_a2_voi_raw.py`: MỌI dòng in qua hàm `in_canh` từ lệnh đầu, bản thô ở `/tmp` chmod 700 rồi xoá, chỉ in tên tab / tên cột / số đếm. **0 lần in giá trị** (hàm canh chặn 1 dòng dài; không lộ). Cụm PG riêng cổng **5435** |
| **Trạng thái** | **XONG** A2-01…A2-11 + 3 khoá mới của hợp đồng (`pm` · `plt_phan_bo` · `khac_as_is`) + `noi_plt` (A2-08 chạy lại sau A3) + 3 phép đo SA (L1 kỳ 9/2026 · H1000 · MID 3). **DỞ** §J |

**Một câu:** `dung_itl_raw(ri, mapping_master, ky, *, pe_cdt1=None)` trả 9 khoá `hop_dong_4a.KHOA_KQ_A2`; trên sổ RAW thật kỳ **2026-09** (737 dòng L1 × 31 cột H…AL = **22.847 ô**):
khớp **22.610** · lệch có tên **237** · **lệch chưa giải thích 0**; trên ảnh repo (S·T, 12.601 dòng) khớp **11.954**, lệch **647**, **cả 647 đều có tên** (5 dòng là `A2-02_AS_IS_TRUOT`).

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
| A2-08 PLT | **ĐẠT** — khoá `<Payee>-<yyyymm>-No<n>` (n theo (ngày, `khoa_ghep`)); **đo MID 3 thật: ở A2 một mình dựng được khoá bank cho 2/13.153 dòng** ⇒ `noi_plt(kq_a2, ri_plt, y_ab, hd_final=None, pe_cdt1=None)` CHẠY LẠI SAU A3 (§E3) | `test_A2_08_*` ×11 · `test_plt_phan_bo_*` |
| A2-09 Classifying | **ĐẠT** — `classifying_khoi(l1_hang, nguon_hang)`; địa chỉ = `hop_dong_4a.COT_KHOI_L1` (bài khoá nó = `classifying.VI_TRI_CLASSIFYING`) | `test_A2_09_*` ×3 |
| A2-10 `R-A2-LE` · A2-11 | **ĐẠT** — `dem["luat"]` luôn đủ 4 mã A2 (0 là kết quả) | `test_A2_10_*` ×2 · `test_A2_11_*` |
| Khoá hợp đồng mới | **ĐẠT** — `pm` (`COT_PM_CHI_MUC`, `da_ghep` theo A/B/C, B nhiều HD ⇒ False) · `plt_phan_bo` (`COT_PLT_PHAN_BO`; `pe`/`pm` = Σ PE/PM của vendor-tháng, `chia_*` theo CDT1; rỗng khi ⛔ `pe_cdt1`) · `khac_as_is` {mã: [khoa_ghep]} (5 mã A2) | `test_pm_chi_muc_*` · `test_khac_as_is_*` · `test_plt_phan_bo_*` |
| Parity ảnh repo | **MỘT PHẦN** — S·T ô-theo-ô | `tests/agent/test_a2_parity_anh.py` ×5 |
| Hàm canh của công cụ đo | **ĐẠT** | `tests/agent/test_do_a2_voi_raw.py` ×9 |

## B · Tệp

| Tệp | Việc |
|---|---|
| `fls/agent/a2_itl_raw.py` *(mới)* | `dung_itl_raw` · `dung_itl_raw_chi_tiet` (+ danh sách ô "khác AS-IS" có tên) · `noi_plt` · `classifying_khoi` · `khoa_dong` · `KHAC_AS_IS` · `HD_DONG_TONG` · `NHOM_PLT_HD`. Khoá hàng `l1` = chữ cái `CANON_COLS` (⛔ hằng riêng) |
| `tools/do_a2_voi_raw.py` *(mới)* | đo A2 ↔ L1 AS-IS mọi cột H…AL một kỳ (`--ky`), `--h1000` (A2-07), `--plt` (A2-08), `--liet-ke-tab`. `in_canh` + `sys.excepthook` |
| `tests/agent/a2_gia.py` · `test_a2_itl_raw.py` · `test_a2_parity_anh.py` · `test_do_a2_voi_raw.py` *(mới)* | RI bịa đúng `RI_*` · 88 · 5 · 20 bài (**113**) |
| `fls/agent/hop_dong_4a.py` | ⛔ KHÔNG sửa (chỉ gộp bản của orchestrator) |

## C · Hình dạng kết quả (đúng `KHOA_KQ_A2`, theo thứ tự)

`l1` · `l1_nguon` · `hang_cho` · `h1000` · `plt` · `plt_phan_bo` · `pm` · `khac_as_is` · `dem`.
- `l1[i]` khoá = chữ cái canon `A…AL` + `khoa_ghep` · `Sổ` · `Mã TK`; ô ⛔ có = `None`. `l1_nguon[i]` = `{khoa_ghep, A…AL}` → `RI` · `ENGINE` · `H1000` · `PLT` · `TRONG`. `TRONG` = máy ⛔ trả lời (AS-IS `#N/A`) ≠ `RI` + `None` (tra được, ô rỗng).
- A4 lấy `Classifying` bằng `a2_itl_raw.classifying_khoi(l1[i], l1_nguon[i])` (⛔ có cột riêng trong hợp đồng).
- `dem` — số đếm, mỗi khoá nói nó đếm gì: `hinh` (đếm **nhóm mã**) · `dong_theo_hinh` (đếm **dòng bank**) · `luat` (4 mã A2) · `khac_as_is_o` (đếm **ô** theo tên chi tiết) · `classifying_ntmi` (dòng) · `h1000_*` · `plt_*` · `pm_chua_duyet_khoa` (băm 16 hex) · `source_thieu_le` (BĂM `h:…` của tên Source — R1-05).

## D · Trả lời tin orchestrator (09:00–09:05) và GIẢ ĐỊNH còn lại

Q1 (a) · Q2 (a) · Q3 (có bổ sung) — **làm đúng như duyệt**; ảnh PM/PE/PI đủ cột = §H-1 "xin lượt sau". Hợp đồng nhận thêm `pm` · `plt_phan_bo` · `khac_as_is` · tên cột `RI_PE`/`RI_PI` theo tiêu đề thật — đã gộp, bài khoá.

GIẢ ĐỊNH (⛔ đã hỏi):
1. `HD_DONG_TONG = NIS·INT·COM·PIT` = tiền tố trước `|` của HD ⇒ **ĐÃ ĐO**: 228 dòng tổng (COM 22 · INT 69 · NIS 86 · PIT 51) trên 12.074 dòng H1000 có ngày; mã dạng `NIS | …` (khớp `kt3.loai_tu_hd`).
2. Σ H1000 ↔ bank = `Σ(PS Nợ + PS Có)` của **dòng tổng** ↔ `tien = Nợ + Có`. ĐO: 168/176 Số CT khớp (≤ 1.000 VND). [Inference] `Có` thuần ⛔ dùng được: 176/176 lệch (dòng tổng H1000 ghi ở **PS Nợ**).
3. H1000/PLT chỉ điền ô **TRỐNG**, ⛔ đè PM. **chủ chốt `C-A2-07`** ("PM thắng, giữ nguyên", rules v2 `45cbb26`; PM thắng + báo): 19 dòng bank có HD/CDT1 của PM ≠ H1000 ⇒ cờ `R-A2-PM-H1000-LECH` (`dem["luat"]`) + `dem["pm_h1000_lech_khoa"]` (băm `khoa_ghep`) cho A4 liệt kê.
4. PLT: HD nhóm từ KT2 §0; `T` chỉ điền khi RATE còn 1 CDT1; `plt_phan_bo.pe`/`.pm` = Σ vendor-tháng (hợp đồng ⛔ nói rõ).
5. Classifying: ô tra được mà rỗng GIỮ RỖNG (luật B 100% ở `classifying.py`); ô `TRONG` ⇒ `Need to manual input`.
6. **ĐÃ DUYỆT** (orchestrator 09:32, hợp đồng `434ded6`): `A2-02_HANG_CHO_DEF` = dòng hình D/E/F; `A2-02_MA_DUNG_LAI` tách riêng. Hiện thực: `MA_DUNG_LAI` = hình **F có ≥ 2 dòng PM cùng mã** (mã dùng lại mà Σ ⛔ khớp, đúng chữ A2-02); mọi dòng D/E/F còn lại (D · E · F chỉ 1 dòng PM) = `HANG_CHO_DEF`. [GIẢ ĐỊNH] ranh giới `≥ 2 dòng PM` — orchestrator ⛔ định nghĩa; đổi ở một chỗ (`ma_cho`).
7. **ĐÃ DUYỆT**: `A2-07_H1000` = dòng bank được gán ô nào đó (S · T · AG) từ H1000 — `kq["khac_as_is"]["A2-07_H1000"]` = `dem["h1000_gan_khoa"]` (kỳ 9: 0 ô nằm trong 737 dòng; toàn tập 6 dòng bank được gán HD).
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
| Y | 13 | 665 | 72 *(`HANG_CHO_DEF` 1 · `A2-04_PAYEE_PI` 71)* | **0** |
| AB · AC | 77 | 729 | 8 | **0** |
| AD | 40 | 730 | 7 | **0** |
| AE | 50 | 736 | 1 | **0** |
| AG | 702 | 737 | 0 | **0** |
| AI | 77 | 734 | 3 | **0** |
| AJ | 28 | 735 | 2 | **0** |
| AK | 86 | 730 | 7 | **0** |
| AL *(chỉ so CÓ/KHÔNG — `ITL#No` = số thứ tự lưới, A2-01)* | 702 | 737 | 0 | **0** |
| **Tổng 31 cột** | | **22.610** | **237** | **0** |

Lệch có tên theo MÃ hợp đồng (`MA_KHAC_AS_IS`): `A2-02_HANG_CHO_DEF` 136 ô · `A2-02_MA_DUNG_LAI` 30 ô · `A2-04_PAYEE_PI` 71 ô (= 237). Cột I·O·P/K·Q·R/AB·AC… ghép cặp vì cùng nguồn một dòng PM/PI (con số giống nhau là CÓ CHỦ Ý, ⛔ trùng hợp).

**Hai lỗi của FLS do phép đo bắt (đã sửa + bài ghim):**
1. `AI`/`AJ` lệch 26 ô: `SPLIT(L, " - ")` của Google Sheets tách theo **từng ký tự** của chuỗi (`split_by_each` mặc định) — mỗi khoảng trắng và gạch nối là dấu tách. Tách đúng chuỗi `" - "` ⇒ 26 ô lệch; tách từng ký tự ⇒ 0. (`_split_sheets`, bài `test_A2_06_SPLIT_Sheets…`.) Hệ quả: `AK = (AG = AH)` so LE với **mảnh đầu**.
2. `AK` lệch 616 ô: AS-IS chỉ có `AK` ở dòng đã có pháp nhân trả (86); FLS cũ ghi `FALSE` cho dòng ⛔ PM (702). Sửa: `AK` chỉ khi `AH` ≠ rỗng (bài `test_A2_06_AK_chi_co_khi…`).

**Kỳ khác (cùng công cụ, đo thêm):** 2026-08: 22.444 ô = khớp 22.023 + có tên 421 + **chưa giải thích 0** (`HANG_CHO_DEF` 283 · `MA_DUNG_LAI` 42 · `PAYEE_PI` 96). 2026-10: 32.178 ô = khớp 32.021 + có tên 157 (`HANG_CHO_DEF` 118 · `MA_DUNG_LAI` 15 · `PAYEE_PI` 10 · `AS_IS_TRUOT` 14) + **chưa giải thích 0** — 14 ô `AS_IS_TRUOT` là MỘT dòng L1 mà FLS ghép PM còn AS-IS L1 `#N/A`; cùng kiểu với 5 dòng trong ảnh (§G). Đo nguyên nhân (lượt sau, §E4): đây là 1 trong **6** dòng toàn tập — FLS ghép được, AS-IS `#N/A` ở **cả 15/15 cột H…V**.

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

## E4 · 14 ô chưa giải thích ở kỳ 10 = 1 trong 6 dòng "FLS ghép, AS-IS `#N/A`" toàn tập (đo SA, đếm — ⛔ giá trị)

Toàn tập 13.153 dòng L1: **6** dòng mà FLS ghép PM (hình A: 1 bank × 1 PM) còn AS-IS cột H = lỗi — khớp 5 dòng ở ảnh repo + 1 dòng kỳ 10.
- AS-IS lỗi **15/15** cột H…V (và 10 cột W…AL): `VLOOKUP` trượt hẳn, ⛔ phải một cột lẻ.
- Mã tham chiếu: `str` ở cả L1 `B` lẫn `PM_Unpivot!Z` (⛔ kiểu số/chữ lệch — 2.591 dòng khớp cũng `str`/`str`); ⛔ ký tự ngoài ASCII; mỗi mã đúng 1 dòng PM; chuỗi y hệt (⛔ chuẩn hoá mới khớp).
- 5 dòng PM `Status_Final = Approve` ở vị trí PM < 3.800; dòng thứ 6 (kỳ 10) `Status_Final` rỗng, PM dòng ≥ 3.800 (gần cuối: PM có 3.909 dòng, dòng ghép khớp lớn nhất 3.902).
- ⇒ ⛔ giải thích được từ dữ liệu; [Unverified] nguyên nhân nằm ở trạng thái tính của L1/`IMPORTRANGE` lúc AS-IS chạy. FLS ghép hình A đúng khoá; đây là AS-IS **trượt** — mã `A2-02_AS_IS_TRUOT` (orchestrator duyệt, hợp đồng `fb8ca96`). A2 ⛔ biết AS-IS nên `kq["khac_as_is"]["A2-02_AS_IS_TRUOT"]` luôn `[]` ở A2; công cụ đo (`do_a2_voi_raw`) và bài parity gán mã; A4-12 (nối ảnh AS-IS) gán khi chấm HD1.
- ⚠ Độ ổn định của phép đo: dữ liệu SA là sổ SỐNG. Kỳ 9 nhiều lượt liền cho đúng 22.610/237/0; MỘT lượt cho 22.414/213/220 (HANG_CHO_DEF 118 thay vì 136) rồi 3 lượt sau lại 22.610 — [Unverified] một lần đọc tab `[Importrange]` trả dữ liệu thiếu; công cụ in số hàng thô để so, ⛔ có cổng chặn.

## E3 · Phép đo SA — PLT (A2-08) — sổ P&L, 4 tab `CFA2 | MID 3 | {GI,OMC,SC,PS} Platform Data Ledger`

MID 3 dòng có Khoá B dạng `<Payee>-<yyyymm>-No<n>`: GI 408 · OMC 890 · SC 741 · PS 1.215 = **3.254** *(khớp 4A1/KT2 ở GI·OMC·PS; SC 741 vs KT2 740 — lệch 1, ⛔ truy)*.

| Phép đo | Số | Đếm gì |
|---|---:|---|
| dòng L1 có CẢ `Y` (Payee) lẫn `AB` (kỳ DV) từ đường PM/PI | **2** / 13.153 | dòng L1 — khoá bank ⛔ dựng được ở A2 |
| dòng MID 3 có nhóm Payee-tháng ở L1 sau A2 | 0 / 3.254 | dòng MID 3 |
| **A3 LÝ TƯỞNG** (Payee · tháng Final lấy từ ảnh `ITL Ledge` 23/11, nối `khoa_ghep`): dòng L1 có Payee+tháng | 12.705 / 13.153 | dòng L1 |
| … liên kết PLT ra (khoá `Khoá B` trùng) | **1.459** / 3.254 *(GI 209/408 · OMC 354/890 · SC 217/741 · PS 842/1.215)* | dòng MID 3; 0 lệch Payee |
| … có nhóm Payee-tháng nhưng `n` vượt cỡ nhóm bank-side | 877 *(GI 109 · OMC 377 · SC 377 · PS 14)* | dòng MID 3 |
| … ⛔ có nhóm Payee-tháng | 755 *(GI 90 · OMC 159 · SC 147 · PS 359)* | dòng MID 3 |
| biến thể "n đếm RIÊNG từng nhóm (lọc HD Final)" | 339 / 3.254 | dòng MID 3 — **tệ hơn** 1.459 ⇒ AS-IS `n` ⛔ lọc HD |

Số khoá khớp CHỈ phụ thuộc cỡ nhóm Payee-tháng (cùng tập `No1…No<c>`): đã thử đếm ngược và hoà-ngày-theo-thứ-tự-dòng ⇒ cùng 1.459 *(công cụ đã gỡ hai biến thể)*. ⇒ "n cố định theo (ngày, `khoa_ghep`)" ⛔ làm mất khớp với MID 3 — chỉ làm `n` ổn định.
**Kết luận đo:** A2-08 chỉ có nghĩa SAU A3 — 4A4 phải gọi `a2_itl_raw.noi_plt(kq_a2, ri_plt, y_ab={khoa_ghep: (Payee Final, tháng Final)}, hd_final=None)` sau khi A3 ghi `id_payee`/`svc_start` Final. [Inference] 877 + 755 dòng MID 3 ⛔ khớp còn lại do MID 3 chứa tháng/dòng mà L1 23/11 ⛔ có (cỡ nhóm lớn hơn) hoặc kế toán gõ Payee-tháng khác Final — ⛔ kiểm chứng được từ ảnh.

## G · Parity trên ảnh 23/11 repo (`test_a2_parity_anh.py`)

12.601 dòng × 3.909 PM; ngày hằng, `PS Có` = `tien`. Chỉ S·T đo được ô-theo-ô (ảnh PM ⛔ mang `Loại GD` · PE/PI · payee). Hình theo dòng bank: A 2.438 · B 30 · C 404 · D 27 · E 201 · F 438 · ⛔ mã 100 · ⛔ thấy PM 8.963.

| Phép so (dòng mà S **và** T) | Số |
|---|---:|
| trùng AS-IS | **11.954** |
| `A2-02:HINH-F` 410 · `HINH-E` 190 · `HINH-D` 27 · `A2-03:B-NHIEU-HD` 14 | 641 |
| `A2-02:CANON-REF` (FLS ghép nhờ `canon_ref`; chuỗi ⛔ trùng ngoài hoa/thường · khoảng trắng) | 1 |
| `A2-02_AS_IS_TRUOT` (ref y hệt ở PM, AS-IS L1 `#N/A`) | 5 |
| `KHONG-GIAI-THICH` | **0** *(bài ĐỎ nếu ≠ 0)* |

Cột H·Y·AB·AC·AD khai `KHONG_DO_DUOC_TREN_ANH` (ảnh L1 có giá trị ở 5 vị trí ấy, ảnh PM ⛔ có nguồn) — **đã được phép đo SA §E thay thế**; bài ảnh giữ để chạy offline.

## H · Đột biến (chứng minh bài ĐỎ — trả nguyên sau mỗi lượt)

M01 Cash ⛔ `#n` · M02 nối `PMSlip` · M03 bỏ B nhiều HD · M04 lọc `Status_Final` · M05 bỏ Payee đường 2 · M06 dung sai H1000 ×10 · M07 PLT `n` theo thứ tự dòng · M08 H1000 đè PM · M09 bỏ đếm `R-A2-LE` · M10 `AL` khi AG rỗng · M11 Classifying ⛔ phân biệt `TRONG` · M12 khoá bỏ Source · M13 lấy dòng đầu ở D/E/F · M14 AK luôn TRUE · M15 PI tra theo `ID PELine` · M16 PI luồng ⛔ tra PE · M17 `SPLIT` theo chuỗi · M18 AK ⛔ cần AH · M19 `da_ghep` luôn True · M20 `chia_pe` = 0 · P1 parity D/E/F lấy dòng đầu · P2 parity `canon_ref` → chuỗi thô · G1 hàm canh bỏ điều kiện chặn. **30/30 ĐỎ** *(thêm M24 `ma_cho` luôn `HANG_CHO_DEF` · M25 ⛔ đếm lệch H1000 · M26 `A2-07_H1000` rỗng · M27 `pm` bỏ `Timestamp` · M21 `noi_plt` đè Y/AB · M22 bỏ `hd_final` · M23 sửa `kq_a2`)*; lượt đầu M02 (đột biến `line=` ở `DongPM`) **sống** — vô nghĩa vì `N` lấy từ hàng RI; đổi thành "dòng đầu cùng slip" thì ĐỎ.

## I · Cổng

| Lệnh | Dòng KẾT nguyên văn |
|---|---|
| `pytest tests/agent/test_a2_itl_raw.py tests/agent/test_a2_parity_anh.py tests/agent/test_do_a2_voi_raw.py` | `113 passed` |
| `pytest tests/agent tests/adapters tests/bao_cao tests/canon tests/ledger` (lượt giữa — trước `noi_plt`) | `1128 passed in 213.85s (0:03:33)` |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 59 tuyen` |
| `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 39/39 nut co mat trong CA 2 ban` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (635 file, 3591 bang, 1038 o ngay, 109 ma QD), khong chi 'khong thay loi'` |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `docs/ITL/_tools/khop_owner.py --kiem` | **LỆCH ở nền `b695176` y hệt** (đo 2 lượt: nền và nhánh — `B1`/`C6` "ĐỔI TRẠNG THÁI"); ⛔ do làn này |
| `tools/kiem_so_song.py` | ⛔ chạy được ở container Linux (`FileNotFoundError: .venv/Scripts/lint-imports.exe` — đường Windows cứng) |
| `pytest` toàn bộ (@ `a00eec2`) | `17 failed, 6569 passed, 5 skipped, 2 xfailed, 14 errors in 2263.99s (0:37:43)` — phân tích §K |
| `--duong-nen` | **CHƯA chạy** (≈ 40 phút/lượt ở máy này) — orchestrator chạy khi gộp |

## J · Chỗ yếu · việc dở

1. **A2-08 chỉ có nghĩa SAU A3** (§E3): 4A4 phải gọi `noi_plt` với Payee/tháng Final; trên A3 lý tưởng cũng chỉ khớp 1.459/3.254 dòng MID 3. `pe_cdt1` (RATE) ⛔ đo trên dữ liệu thật — MID 3 ⛔ có cột CDT1 ở RI_PLT, nguồn `pe_cdt1` chưa có (hỏi orchestrator Q2 đã duyệt keyword, nhưng ai cấp dữ liệu?).
2. **Ảnh PM/PE/PI đủ cột + L1 đủ 38 cột** vẫn chưa đóng băng trong repo (phép đo SA thay; bài offline chỉ S·T). Xin lượt sau.
3. ~~19 dòng PM ≠ H1000~~ — đã duyệt PM thắng + cờ (§D-3). 4. ~~`MA_KHAC_AS_IS` thiếu mã~~ — đã thêm (§D-6, §D-7).
5. `R-A2-LE`: `LY_DO_HANG_CHO` ⛔ có mã LE ⇒ ĐỎ chỉ ở `dem["luat"]` + `source_thieu_le` (băm — tra ngược bằng `bam_ten(<tên Source>)`).
6. 14 ô kỳ 10 + 5 dòng ảnh = **6 dòng** "AS-IS `#N/A` mà FLS ghép được": đã đo đặc điểm (§E4), nguyên nhân vẫn [Unverified].
7. `tests/test_dung_moi_truong_isp.py::test_S0_R3_02…` ĐỎ vì sàn `MONG_PYTEST_TOAN_BO = 6528` ≠ thu thập **6641** (= 6528 + **113** bài của làn này: `pytest --collect-only` đo @ vòng sửa R1). ⛔ sửa sàn (WO-449 §6) ⇒ orchestrator đặt khi gộp (cộng bài các làn khác).
8. Hiệu năng: 13.153 × 3.909 + H1000 12.074 chạy ≈ vài giây; chưa thử ≥ 10⁵ dòng.

## K · pytest toàn bộ @ `a00eec2` — phân tích tập đỏ

`17 failed · 14 errors · 2 xfailed`; `docs/ITL/03_Dev/isp-3.1/duong_nen_bai_do.txt` ghi **28** bài đỏ/XFAIL nền. Danh sách = 26 bài đỏ + 2 XFAIL. **26/26 bài đỏ đều có mặt** lượt này (2 XFAIL nằm ở mục `2 xfailed`); thêm **5** bài đỏ ngoài danh sách, đã tra từng bài:

| Bài | Nguyên nhân (đo) |
|---|---|
| `tests/staging/test_03_dung_app.py` ×2 | ĐỎ cả ở nền `b695176` (chạy riêng ở worktree nền: `2 failed, 58 passed`) — `git archive c4a0f39` ⛔ có commit trong bản sao nông của container |
| `tests/staging/test_01_iam_lan_truyen.py::test_secretAccessor…` | ĐỎ trong lượt đầy đủ, **XANH khi chạy riêng** (nền · nhánh đều) — [Unverified] phụ thuộc thứ tự/trạng thái |
| `tests/test_dung_moi_truong_isp.py::test_S0_R3_02…` | sàn 6528 ≠ thu thập 6607 lúc đo — **do làn này** (+79 bài lúc đo, nay +83), §J-7 |
| `tests/web/test_wo042_mot_tap_ky_tu_trang.py::test_AC9_QUET_strip_upper…` | **do làn này** — `_la_dong_tong` dùng `.strip().upper()`; đã sửa ở `327e438` (HD so đúng chuỗi như `kt3.loai_tu_hd`); chạy lại: `tests/agent` + file này = `732 passed, 1 failed` (bài đỏ còn lại = `AC11…`, thuộc 28 bài nền) |

## L · Vòng sửa sau R1 (`KQ-454` TRƯỢT P0 0 · P1 3 · P2 8 (+ R1-12 · R1-13 thêm sau mốc) @ `9358eb7` / `6dfd765`) — bài ĐỎ trước, đột biến ĐỎ

| Mã | Việc | Kết |
|---|---|---|
| R1-01 | hết sau gộp hợp đồng (`pm` 9 cột · `A2-07_H1000` · `HANG_CHO_DEF` · `R-A2-PM-H1000-LECH`); bổ bài KHOÁ ba triệu chứng + mọi danh sách ra đúng `COT_*` (`test_R1_01_*` ×2) | ĐÃ SỬA |
| R1-02 | `noi_plt` TRẢ thêm `l1` · `l1_nguon` (đã điền `Y`·`AB`·`S`·`T`, nguồn `RULE`/`PLT`) · `khac_as_is["A2-08_PLT_N"]` làm tươi; ⛔ sửa `kq_a2`; ô đã có từ PM/PI ⛔ đổi (`test_R1_02_*` ×2; 2 đột biến ĐỎ) | ĐÃ SỬA |
| R1-03 | 4 bài diệt 4 đột biến SỐNG: ngoại tệ dung sai 0 · dòng tổng ghi PS Nợ · bank PS Nợ · HD `NIS \| …` cần `.strip()` (`test_R1_03_*`; 4 đột biến ĐỎ) | ĐÃ SỬA |
| R1-04 | `hd.KHOI_CA_DONG` thay chuỗi `"*"`; bài khoá miền `khoi` | ĐÃ SỬA |
| R1-05 | `dem` và lời lỗi ⛔ mang tên Source (`R \| <số TK>_…`) hay Payee rõ — **orchestrator 13:27: ⛔ backlog, làm ngay**: `bam_ten()` = `h:<10 hex>` (sha256 chuẩn hoá khoảng trắng); `dem["source_thieu_le"]` = danh sách băm; `plt_rate.loi` thay mọi Payee bằng băm (kể cả lời của `phan_bo` — `_giau_payee`, dài trước). Hàng chờ `chi_tiet` ⛔ mang tên (đã soát). Dữ liệu LEDGER (`l1.G`/`Y` · `plt` · `h1000`) vẫn mang Source/Payee/Số CT — là chính sổ ITL, ⛔ phải báo cáo (`test_R1_05_*` ×3; 4 đột biến ĐỎ) | ĐÃ SỬA |
| R1-06 | công cụ đo ⛔ ghi bản thô ra đĩa (xoá vòng ghi; bản thô chỉ ở RAM); `in_canh` gộp dấu cách/chấm/phẩy giữa hai chữ số trước khi đếm; bài HÀNH VI chạy `do()` với phiên giả: stdout ⛔ mang giá trị/`@`, ⛔ tệp mới (`test_do_chay_hanh_vi_*`; 4 đột biến ĐỎ). Còn kẽ: tên người ⛔ chặn được bằng quy tắc — công cụ chỉ in tên tab/cột/số đếm | ĐÃ SỬA (kẽ tên người ghi nhận) |
| R1-07 | `_dec` chặn `NaN`/`sNaN`/`Infinity` ⇒ `ValueError` có tên cột, ⛔ giá trị (đột biến ĐỎ) | ĐÃ SỬA |
| R1-08 | **chốt orchestrator: Cash CÓ vào đếm `n`** (AS-IS GL = 112 + 111) — `chua_payee` đếm cả cash; bài khoá (đột biến ĐỎ) | ĐÃ SỬA |
| R1-09 | tên "khác AS-IS" gán theo CỘT (`COT_CUA_MA`: H…V · Y · AB…AF · AH…AK; ⛔ `AG`/`AL`); `A2-02_AS_IS_TRUOT` đòi lỗi ở **cả 15 cột H…V**; `ANH-LECH-CHUA-GIAI-THICH` đã thành mã hợp đồng (orchestrator duyệt). Số đo sau sửa: kỳ 9 = 22.610 / **237** / 0; kỳ 10 = 32.021 / **157** / 0 | ĐÃ SỬA; ảnh repo vẫn chỉ 2/31 cột (đã khai) |
| R1-10 | BG: `76 passed` → số thật; §D-6 · §D-7 · §J-4 theo hợp đồng; `khop_owner` đo là **A1·B1·C6** (y hệt nền) | ĐÃ SỬA |
| R1-11 | `dem["ngoai_ky"]` có bài (`test_R1_11_*`; đột biến ĐỎ) | ĐÃ SỬA |
| R1-12 | công cụ đo có cổng `mong` số hàng thô MỖI tab (L1 14.267 · PM 3.910 · PE 2.957 · PI 3.465 · MM 76 · H1000 12.074 · MID3 3.254 = 408+890+741+1.215): thiếu/thừa ⇒ ĐỎ có số, ⛔ tính kết quả; ghi đè bằng `--mong` sau khi xem. [Inference] lượt 22.414/220 sáng nay là đọc thiếu — cổng này bắt kiểu đó | ĐÃ SỬA |
| R1-13 | F nhiều bank × 1 PM ⇒ `HANG_CHO_DEF` (trả nhiều lần lệch Σ ⛔ mã dùng lại) — **giữ**; thêm bài khoá | ĐÃ GHIM |

**Đột biến thêm ở vòng sửa:** 9 ở `a2_itl_raw.py` (R03a–d · R07 · R08 · R02a · R02b · R11) + 4 ở công cụ (T1 bỏ gộp dấu · T2 cổng `mong` luôn True · T3 ghi đĩa lại · T4 `AG` nhận tên hàng chờ) = **13/13 ĐỎ**; cộng lượt trước **43/43 ĐỎ**; R1-05 thêm 4 đột biến (S1–S4: tên Source/Payee rõ ở `source_thieu_le` · lời `thiếu PE` · lời `phan_bo` · băm cắt còn 1 hex) = **47/47 ĐỎ**.
**Số đo SA sau sửa** (`do_a2_voi_raw`, qua cổng `mong`): kỳ 9 `22.847 ô = khớp 22.610 + lệch có tên 237 + chưa giải thích 0`; kỳ 10 `32.178 ô = khớp 32.021 + lệch có tên 157 + chưa giải thích 0`; `--ky 2026-09 --mong L1=14000` ⇒ `[ĐỎ] hàng thô L1: mong 14000 · đọc 14267 · THỪA 267`.
**Backlog còn:** 14 ô kỳ 10 nguyên nhân [Unverified] · ảnh PM/PE/PI đủ cột · `pe_cdt1` chưa có nguồn · `--duong-nen` chưa chạy.

**pytest toàn bộ sau vòng sửa @ `853ab09`:** `15 failed, 6602 passed, 5 skipped, 2 xfailed, 14 errors in 2445.33s (0:40:45)`. Ngoài danh sách nền `duong_nen_bai_do.txt` chỉ còn **3** bài: `tests/staging/test_03_dung_app.py` ×2 (đỏ cả ở nền `b695176` — `git archive` commit ⛔ có trong bản sao nông) và `tests/test_dung_moi_truong_isp.py::test_S0_R3_02…` (sàn 6528 ≠ thu thập 6638 = 6528 + 110 — orchestrator đặt sàn khi gộp). `test_01_iam…` và `test_AC9_QUET…` (lượt trước) **hết đỏ**. `--duong-nen` vẫn CHƯA chạy.
