# BG-453 — bàn giao `WO-449` · làn 4A2 · Agent 2 ITL raw (`fls/agent/a2_itl_raw.py`)

| | |
|---|---|
| **Thuộc** | `WO-449` §3 (làn 4A2) · rules v2 §4 (A2-01 … A2-11) |
| **Phát bởi** | phiên `session_015KvjqKUMZs7d8zPuoC427z` (4A2) · phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-test` (R1 → `KQ-454`; R2 → `KQ-455`) |
| **Nhánh** | `isp/4A2` → `claude/bold-galileo-zukpaf-isp/4A2` · nền `claude/bold-galileo-zukpaf` @ `b695176` |
| **Kho thật · SA** | `KHONG_CHAM` — 0 lần đọc SA, 0 lần chạm kho thật; cụm PG riêng cổng **5435**; mọi bài dùng RI BỊA (`FAKE`/`LE-TEST`) hoặc ảnh có sẵn trong repo, đọc trong bộ nhớ, ⛔ in giá trị |
| **Trạng thái** | **XONG** A2-01…A2-11 ở mức hàm thuần + parity trên ảnh. **DỞ**: parity ô-theo-ô 5/7 ô `Classifying` (ảnh thiếu cột — §E) · A2-07/A2-08 chưa đo trên dữ liệu thật (§D) |

**Một câu:** `dung_itl_raw(ri, mapping_master, ky)` nhận RI theo `hop_dong_4a.RI_*` và trả `{l1, l1_nguon, hang_cho, h1000, plt, dem}`; ghép bank/cash ↔ PM tới `ID PMLine` bằng
`pm_join.xep_ca_lat` (⛔ chép), B nhiều HD / D / E / F / H1000 lệch Σ / PLT lệch Payee ⇒ hàng chờ có mã lý do, và trên ảnh 23/11 **12.601 dòng L1** có S·T:
**11.954** trùng AS-IS, **647** lệch — **642** có tên, **5** còn `ANH-LECH-CHUA-GIAI-THICH` *(§E)*.

## A · Việc đã làm (rule → bài)

| Rule | Kết | Bài `tests/agent/test_a2_itl_raw.py` (trừ ghi chú) |
|---|---|---|
| A2-01 khoá dòng | **ĐẠT** — `khoa_dong` = đúng phép băm của `tools/khuon_dong_bang/_bo_ba_hd1.khoa_ghep` (bài KHOÁ hai bản bằng nhau trên 3 mẫu); Cash luôn `#n`; bank thêm `#n` chỉ khi trùng + đếm `dem["trung_khoa"]`; `AL` = số thứ tự dòng sau `SORT(ngày)`, ⛔ làm khoá (chèn lùi ngày: khoá giữ, AL đổi) | `test_A2_01_*` ×3 · `test_xep_112_truoc_111_sau…` |
| A2-02 ghép | **ĐẠT** — hình A/B/C ghép; D/E/F hàng chờ `HINH_D/E/F`; mã dùng lại Σ ⛔ khớp ⇒ F, ⛔ lấy dòng đầu; dung sai VND 1.000 / ngoại tệ 0; nối tới `ID PMLine` (bài PE00012/PI00012 cùng `PMSlip`); mã chuẩn hoá bằng `canon_ref` | `test_A2_02_*` ×10 |
| A2-03 B nhiều HD | **ĐẠT** — HD khác ⇒ `B_NHIEU_HD` khối `hd`; CDT1 khác ⇒ khối `cdt1`; 15 cột H…V để TRỐNG; `R-A2-B-NHIEU-HD` đếm theo dòng bank | `test_A2_03_*` ×2 |
| A2-04 Payee 2 đường | **ĐẠT** — đường 1 AS-IS ⇒ ⛔ vào "khác AS-IS"; đường 2 (PILine→PI→PELine→PE) ⇒ `A2-04:DUONG-2-PI` | `test_A2_04_*` ×3 |
| A2-05 PI | **ĐẠT** — AB…AF từ `PI_Unpivot` theo `ID PILine`; W/X ⛔ dựng | `test_A2_05_*` ×2 |
| A2-06 LE · AK | **ĐẠT** — LE tra theo `Tài khoản` = nguyên Source (⛔ `Mã TK`); AH:AJ tách `" - "`; AK = (AG = AH), `None` khi AG ⛔ tra được | `test_A2_06_*` ×3 |
| A2-09 Classifying | **ĐẠT** — `classifying_khoi(l1_hang, nguon_hang)`: ô `TRONG` ⇒ `Need to manual input`; ô tra được mà rỗng giữ rỗng (luật B, §F-⑤) | `test_A2_09_*` ×2 |
| A2-10 `R-A2-LE` | **ĐẠT** — `dem["luat"]["R-A2-LE"]` (dòng) · `so_source_thieu_le` · `source_thieu_le`; AG/AL rỗng | `test_A2_10_*` ×2 |
| A2-11 PM ≠ Approve | **ĐẠT** — ⛔ lọc; `R-A2-PM-CHUA-DUYET` + `dem["pm_chua_duyet_khoa"]` (băm) cho A4 | `test_A2_11_*` |
| A2-07 H1000 | **ĐẠT trên dữ liệu bịa** — dòng bank vẫn là dòng ITL (⛔ đếm hai lần); nhãn S/T/AG từ dòng tổng cùng Số CT, chỉ ô TRỐNG; Σ lệch > 1.000 VND (hoặc tiền tệ lệch) ⇒ `H1000_SIGMA`; nhiều HD tổng ⇒ `CHO_NGUOI`; chi tiết phân bổ ⇒ `h1000` (file 2/2); H1000 ⛔ Số CT / Số CT ⛔ có ở bank ⇒ đếm | `test_A2_07_*` ×7 |
| A2-08 PLT | **ĐẠT trên dữ liệu bịa** — khoá `<Payee>-<yyyymm>-No<n>`, n theo (ngày, `khoa_ghep`) — bài xáo thứ tự dòng 6 hạt giống ⇒ MỘT kết quả; `PLT_PAYEE_LECH`; HD nhóm điền S; RATE qua `phan_bo.chia_nen_tang` + `KS.AL`, lỗi có tên (Σ PE = 0 ⇒ lỗi, ⛔ im) | `test_A2_08_*` ×7 |
| Parity (mục 2) | **MỘT PHẦN** — S·T đo được ô-theo-ô; `H·Y·AB·AC·AD` ⛔ đo được trên ảnh | `tests/agent/test_a2_parity_anh.py` ×5 |

## B · Tệp

| Tệp | Việc |
|---|---|
| `fls/agent/a2_itl_raw.py` *(mới)* | `dung_itl_raw` · `dung_itl_raw_chi_tiet` (thêm danh sách ô "khác AS-IS" có tên) · `classifying_khoi` · `khoa_dong` · `COT_L1` (38 chữ cái) · `ten_cot_l1()` · `KHAC_AS_IS` |
| `tests/agent/a2_gia.py` *(mới)* | dựng RI GIẢ đúng `hop_dong_4a.RI_*` (dữ liệu bịa) |
| `tests/agent/test_a2_itl_raw.py` *(mới)* | 52 bài |
| `tests/agent/test_a2_parity_anh.py` *(mới)* | 5 bài parity trên `l1_canon_song_20261123.json` + `pm_join_song_20261123.json` |
| `fls/agent/hop_dong_4a.py` | ⛔ KHÔNG sửa (hợp đồng của orchestrator) |

## C · Hình dạng kết quả (để 4A3 · 4A4 đọc — hợp đồng thực tế, ⛔ có `COT_L1` trong `hop_dong_4a`)

- `l1[i]` khoá = **chữ cái canon `A…AL`** + `khoa_ghep` · `Sổ` · `Mã TK`. Đọc: `S`=HD · `T`=CDT1 · `H`=Loại GD · `Y`=Payee · `AB`/`AC`=kỳ DV · `AD`=hoá đơn · `AG`=LE · `AK` · `AL`=No. Ô ⛔ có = `None`.
- `l1_nguon[i]` = `{khoa_ghep, A…AL}` → `RI` · `ENGINE` · `H1000` · `PLT` · `TRONG`. `TRONG` = máy ⛔ trả lời (AS-IS `#N/A`) ≠ `RI` + `None` (tra được, ô rỗng).
- `hang_cho[i]` = `COT_HANG_CHO`, `lam_boi="A2"`, `khoi` ∈ `hd`·`cdt1`·`id_payee`·`*` (cả dòng). `h1000[i]` = `COT_H1000_CHI_TIET`. `plt[i]` = `COT_PLT_LIEN_KET` (`co_lech_payee` ∈ `TRUE`/`FALSE`).
- `dem` — **số đếm** (Đ4, mỗi khoá nói nó đếm gì): `so_dong_l1` · `hinh` (đếm **nhóm mã**) · `dong_theo_hinh` (đếm **dòng bank**) · `luat` (4 mã A2, luôn đủ khoá, 0 là kết quả) · `khac_as_is` · `classifying_ntmi` (dòng) · `h1000_*` · `plt_*` · `pm_chua_duyet_khoa` (băm 16 hex).
- A4 gọi `a2_itl_raw.classifying_khoi(l1[i], l1_nguon[i])` để có `Classifying` 7 khối (A2-09 ⛔ có cột riêng trong `COT_KY_THUAT_L1`).

## D · GIẢ ĐỊNH (làm theo khuyến nghị, đã hỏi orchestrator Q1–Q3 lúc 09:00 — chưa có trả lời tại lúc bàn giao)

1. **Q1** khoá hàng `l1` = chữ cái canon (PA a). Khác ⇒ đổi ở `COT_L1` + một chỗ dựng hàng.
2. **Q2** RATE nhận `pe_cdt1=` (keyword tuỳ chọn); `None` ⇒ ⛔ RATE, ⛔ CDT1 từ PLT. Chữ ký 3 tham số vị trí giữ nguyên.
3. **Q3** parity chỉ S·T trên ảnh; các cột khác khai `KHONG_DO_DUOC_TREN_ANH`.
4. `HD_DONG_TONG = NIS·INT·COM·PIT` = tiền tố HD (phần trước `|`) của dòng tổng H1000 *(KT3: "HD ∈ NIS·INT·COM·PIT")* — [GIẢ THUYẾT] mã HD chính xác đo trước (rules v2 A2-07), **chưa đo bằng SA**.
5. Σ H1000 ↔ bank so trên **dòng tổng**, `Σ(PS Nợ + PS Có)` ↔ `tien = Nợ + Có` (cùng phép `_bank_tu_canon`); dòng phân bổ ⛔ vào Σ.
6. H1000 / PLT chỉ điền ô **TRỐNG**, ⛔ đè giá trị PM; xung đột đếm `h1000_xung_dot_pm`.
7. PLT: HD nhóm lấy từ KT2 §0 (`GI | Gross Inflow` · `OMC | Online Marketing Cost` · `SC | Server Cost` · `PS | Profit Share` · `API | API`); `T` chỉ điền khi RATE còn đúng **1** CDT1.
8. `dem["plt_dong_cho_payee"]` = số dòng MID 3 chưa khớp **khi còn dòng bank thiếu Payee/tháng** (có thể khớp sau A3); ⛔ đếm theo từng dòng bank.
9. Mã dùng lại mà Σ ⛔ khớp ⇒ F nhờ `pm_join.xep_hinh` — sổ `A2-02` nói "(⛔ dòng đầu)": FLS không lấy dòng đầu ở D/E/F; ở **B cùng HD/CDT1** lấy dòng PM đầu (= AS-IS VLOOKUP) và `N`/`M`… lấy theo dòng đó.
10. Bank + cash cùng vào phép ghép PM (AS-IS `VLOOKUP` trên mọi dòng L1, cả 111 lẫn 112).

## E · Parity trên ảnh 23/11 — số đo (mỗi số nói nó đếm gì)

Mẫu số: **12.601** dòng L1 AS-IS (ảnh) × **3.909** dòng PM (ảnh). Ngày hằng, `PS Có` = `tien` (ảnh ⛔ có ngày/Nợ-Có tách). Hình theo **dòng bank**: A 2.438 · B 30 · C 404 · D 27 · E 201 · F 438 · ⛔ có mã 100 · ⛔ thấy mã PM 8.963 *(cân = 12.601)*.

| Phép so (đếm DÒNG L1 mà S **và** T) | Số |
|---|---:|
| trùng AS-IS (kể cả cùng "máy ⛔ trả lời") | **11.954** *(2.758 dòng ghép thật có S = AS-IS — mẫu số ≠ 0)* |
| `A2-02:HINH-F` — AS-IS lấy dòng PM đầu, FLS hàng chờ | 410 |
| `A2-02:HINH-E` — tiền tệ khác nhau | 190 |
| `A2-02:HINH-D` — N bank × M PM | 27 |
| `A2-03:B-NHIEU-HD` | 14 |
| `A2-02:CANON-REF` — FLS ghép nhờ `canon_ref`, AS-IS `VLOOKUP` nguyên chuỗi ⛔ ghép (1 dòng, chuỗi khác ngoài hoa/thường · khoảng trắng) | 1 |
| **`ANH-LECH-CHUA-GIAI-THICH`** — FLS ghép (chuỗi ref **y hệt** ở PM), AS-IS L1 `#N/A` | **5** |
| `KHONG-GIAI-THICH` | **0** (bài ĐỎ nếu ≠ 0) |

[Inference] 5 dòng cuối: ảnh L1 và ảnh PM chụp lệch thời điểm (PM thêm dòng sau lần L1 tính lại) — **⛔ kiểm chứng được từ ảnh**; được đặt tên riêng thay vì nhét vào mục "có giải thích".
**Ô ⛔ đo được trên ảnh (khai `KHONG_DO_DUOC_TREN_ANH`):** `H` (canon_pos_7) · `Y` (24) · `AB` (27) · `AC` (28) · `AD` (29) — ảnh PM ⛔ mang `Loại giao dịch` · PE/PI · payee, trong khi ảnh L1 **có** giá trị ở 5 vị trí ấy (bài đếm > 0 mới tin khoảng trống). Cột còn lại H…AL (I…R, W…X, AE…AL) ⛔ có trong ảnh L1 (`VI_TRI_GIU` giữ 7 vị trí). ⇒ "L1 khớp AS-IS từng ô H…AL" **CHƯA chứng minh**; cần ảnh PM_Unpivot/PE_Unpivot/PI_Unpivot đủ cột + L1 đủ 38 cột.

## F · Đột biến (chứng minh bài ĐỎ — `scratchpad/dot_bien.py`, trả nguyên sau mỗi lượt)

| # | Phá | Bài bắt |
|---|---|---|
| M01 | Cash ⛔ thêm `#n` | `test_A2_01_cash_them_thu_tu_n…` |
| M02 | nối tới `PMSlip` (dòng đầu cùng slip) | `test_A2_02_PMSlip_trung_giua_PE_va_PI…` |
| M03 | bỏ hàng chờ B nhiều HD | `test_A2_03_B_HD_khac_nhau…` |
| M04 | lọc `Status_Final` | `test_A2_11_KHONG_loc…` |
| M05 | bỏ Payee đường 2 | `test_A2_04_duong_2…` |
| M06 | dung sai H1000 ×10 | `test_A2_07_sigma_lech_tren_1000…` |
| M07 | PLT `n` theo thứ tự dòng | `test_A2_08_n_co_dinh…` |
| M08 | H1000 đè PM | `test_A2_07_H1000_chi_dien_o_TRONG…` |
| M09 | bỏ đếm `R-A2-LE` | `test_A2_10_Source_khong_co…` |
| M10 | `AL` cả khi AG rỗng | `test_A2_10_Source_khong_co…` |
| M11 | Classifying ⛔ phân biệt `TRONG` | `test_A2_09_classifying…` |
| M12 | khoá bỏ Source | `test_A2_01_khoa_bang_phep_bam…` |
| M13 | lấy dòng PM đầu ở D/E/F | `test_A2_02_hinh_D_E_F…` **và** parity `test_parity_L1_S_T…` |
| M14 | AK luôn TRUE | `test_A2_06_AK_false…` |
| M15 | PI tra theo `ID PELine` | `test_A2_05_PI_vao…` |
| M16 | PI luồng ⛔ tra PE | `test_A2_04_duong_2…` |
| P2 | `canon_ref` → chuỗi thô viết hoa | parity `test_parity_mau_so_va_hinh…` |

17/17 ĐỎ; lượt đầu M02 (đột biến `line=` ở `DongPM`) **sống** — bài ghim đúng chỗ nhưng đột biến vô nghĩa; đổi thành "dòng đầu cùng slip" thì ĐỎ.

## G · Cổng

| Lệnh | Dòng KẾT nguyên văn |
|---|---|
| `pytest tests/agent/test_a2_itl_raw.py tests/agent/test_a2_parity_anh.py` | `57 passed` |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 59 tuyen` |
| `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 39/39 nut co mat trong CA 2 ban` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | xem dòng cuối ở §H |
| `bash tools/dung_moi_truong_isp.sh --cong 5435 --duong-nen` | **đường nền CHƯA chạy** — orchestrator chạy khi gộp |

## H · Chỗ yếu · việc dở

1. **Parity ô-theo-ô chỉ 2/7 ô** *(§E)* — cần việc đóng băng ảnh PM/PE/PI đủ cột (đề xuất ở tin nhắn Q3).
2. A2-07 / A2-08 **chưa đo trên dữ liệu thật**: `HD_DONG_TONG`, HD nhóm PLT, phép Σ (giả định 4/5/7) đều từ KT2/KT3, ⛔ từ SA.
3. `ten_cot_l1()` có tên TRÙNG — người ghi CSV phải ghi theo VỊ TRÍ (cùng cách `fls.canon.spec`).
4. `ITL ID` của PLT (`A4-13`) ⛔ thuộc A2 — `plt[i]` chỉ có `Khoá B`.
5. `hang_cho` cho `R-A2-LE`: `LY_DO_HANG_CHO` ⛔ có mã LE ⇒ ĐỎ chỉ ở `dem["luat"]` + `source_thieu_le` (tên Source chạy-thật, ⛔ vào repo); nếu A4 cần hàng chờ ⇒ xin orchestrator thêm mã vào hợp đồng.
6. Ngày dòng ⛔ nằm trong kỳ: chỉ đếm `dem["ngoai_ky"]` (C-A1-07 chỉ báo), ⛔ lọc.
7. Hiệu năng: 12.601 × 3.909 chạy ≈ 1 s — chưa thử 10⁵ dòng.
