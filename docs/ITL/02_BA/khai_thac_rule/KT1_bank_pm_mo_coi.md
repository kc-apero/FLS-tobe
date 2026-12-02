# KT1 — bank/PM mồ côi: khai thác rule bằng SA (BG-444 · WO-443 §5)

> **Dòng băm chéo** `bam("FLS-KIEM-BAM")` = `h:d810bc3415` — ba báo cáo KT1/KT2/KT3 PHẢI cùng giá trị (orchestrator so; khác ⇒ ĐỎ).
> Đây là phép ĐO — ⛔ bật rule nào, ⛔ sửa `fls/`, ⛔ ghi kho. Chủ duyệt từng rule sau. Mọi số kèm nhãn nó ĐẾM GÌ (Đ4).
> ⛔ Báo cáo này không mang giá trị ô tiền · Σ tiền · Số CT · nguyên văn Diễn giải · số TK · tên người · email; token ngoài hạt giống và mọi nhãn ngoài ảnh đã commit ở dạng `h:…` (băm).

## 0 · Nguồn đọc

| Nguồn | Vùng | Đếm |
|---|---|---|
| sổ RAW `1md85t…` · tab `Transaction Mapping L1` | `A5:AL`, hàng lưới 5… (đọc `2026-12-02T05:41+00:00` UTC) | 13153 dòng có ngày (hàng 3 = tiêu đề 38 vị trí) |
| sổ RAW · tab `[Importrange]PM_Unpivot` | `A` + `C:AC` từ hàng 3 (⛔ cột `B` = `Email Address` — bỏ trước khi đọc) | 3909 dòng lệnh có `ID PMLine` |
| nguồn nhãn Final | ẢNH ĐÃ COMMIT 23/11 `tests/fixture/itl_ledge_adjustment_song_<ngày>.json` (nhãn Final của 7 khối; ⛔ có Manual input) — sổ ADJUSTED sống `values.get` treo ngày 02/12 (ReadTimeout 60s ×2, `Index!A1:B3` cũng treo; RAW 0,8s) | 12722 dòng sổ |
| nối L1 ↔ sổ | khoá `_bo_ba_hd1.khoa_ghep` (băm 16 hex của Số CT·Nợ·Có·TK·tiền tệ) + thứ tự | nối được **12721** · L1 thừa **432** · sổ thừa **1** (dòng L1) |

Tách tháng (QC-3): HỌC 2024-10…2025-09 · GIỮ RIÊNG 2025-10…2025-12 · THÊM ≥ 2026-01 (báo riêng, ⛔ chọn rule). Dòng L1 theo tập: HOC 4015 · GIU 1530 · THEM 7608 · NGOAI 0 *(dòng giao dịch L1)*.

## 1 · Nền (§5.1) — mỗi tháng *(mong → đo)*

`mong`: AP: 2.700/9.967 dòng ghép chắc · 53.046 ô người gõ · 42% mặc định (BON_AGENT_RULES §5) — ⛔ chọn bên nào; ghi cả hai.

| Tháng | Tập | dòng L1 | có ID PMLine | mồ côi | mồ côi Nợ (vào) | mồ côi Có (ra) | mồ côi nối sổ | mồ côi có ≥1 khối Final ≠ mặc định |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| 2024-10 | HOC | 6 | 0 | 6 | 5 | 1 | 6 | 6 |
| 2024-11 | HOC | 3 | 0 | 3 | 2 | 1 | 3 | 3 |
| 2024-12 | HOC | 6 | 0 | 6 | 4 | 2 | 6 | 6 |
| 2025-01 | HOC | 748 | 158 | 590 | 75 | 515 | 590 | 590 |
| 2025-02 | HOC | 283 | 111 | 172 | 57 | 115 | 172 | 172 |
| 2025-03 | HOC | 297 | 163 | 134 | 54 | 80 | 134 | 134 |
| 2025-04 | HOC | 332 | 163 | 169 | 56 | 113 | 169 | 169 |
| 2025-05 | HOC | 408 | 251 | 157 | 56 | 100 | 157 | 157 |
| 2025-06 | HOC | 348 | 178 | 170 | 57 | 113 | 170 | 170 |
| 2025-07 | HOC | 546 | 260 | 286 | 94 | 192 | 286 | 286 |
| 2025-08 | HOC | 537 | 247 | 290 | 65 | 225 | 290 | 290 |
| 2025-09 | HOC | 501 | 187 | 314 | 69 | 245 | 314 | 314 |
| 2025-10 | GIU | 487 | 172 | 315 | 70 | 245 | 315 | 315 |
| 2025-11 | GIU | 477 | 139 | 338 | 72 | 266 | 338 | 338 |
| 2025-12 | GIU | 566 | 213 | 353 | 71 | 282 | 353 | 353 |
| 2026-01 | THEM | 471 | 133 | 338 | 86 | 252 | 338 | 338 |
| 2026-02 | THEM | 439 | 109 | 330 | 80 | 250 | 330 | 330 |
| 2026-03 | THEM | 584 | 124 | 460 | 89 | 371 | 460 | 460 |
| 2026-04 | THEM | 600 | 151 | 449 | 84 | 365 | 449 | 449 |
| 2026-05 | THEM | 537 | 176 | 361 | 79 | 282 | 361 | 361 |
| 2026-06 | THEM | 613 | 182 | 431 | 109 | 322 | 431 | 431 |
| 2026-07 | THEM | 686 | 164 | 522 | 168 | 353 | 522 | 522 |
| 2026-08 | THEM | 724 | 146 | 578 | 116 | 462 | 578 | 578 |
| 2026-09 | THEM | 737 | 94 | 643 | 129 | 514 | 643 | 643 |
| 2026-10 | THEM | 1038 | 24 | 1014 | 204 | 810 | 1013 | 1013 |
| 2026-11 | THEM | 1144 | 4 | 1140 | 172 | 968 | 744 | 744 |
| 2026-12 | THEM | 35 | 0 | 35 | 1 | 34 | 0 | 0 |
| **Σ** | | **13153** | **3549** | **9604** | 2124 | 7478 | 9172 | 9172 |

**Đo:** có ID PMLine = 3549/13153 (27.0%) *(dòng L1)*; mồ côi = 9604/13153 (73.0%). Mồ côi có ≥ 1 khối Final ≠ mặc định = 9172/9172 (100.0%) *(dòng mồ côi nối sổ — tập học thật theo ‘≥1 khối’)*.

**Theo khối × tập** *(dòng mồ côi nối sổ ⇒ học được / bị loại vì mặc định R3.5 · rỗng · lỗi · `Input here`)*:

| Khối | HỌC nối sổ | HỌC học được | HỌC loại | GIỮ nối sổ | GIỮ học được | GIỮ loại | THÊM nối sổ | THÊM học được | THÊM loại |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| HD (Budget Code) | 2297 | 1603 | 694 | 1006 | 859 | 147 | 5869 | 5008 | 861 |
| Loại GD | 2297 | 599 | 1698 | 1006 | 217 | 789 | 5869 | 1251 | 4618 |
| CDT1 | 2297 | 571 | 1726 | 1006 | 444 | 562 | 5869 | 3836 | 2033 |
| Ngày DV bắt đầu | 2297 | 2297 | 0 | 1006 | 1005 | 1 | 5869 | 5860 | 9 |
| Ngày DV kết thúc | 2297 | 2296 | 1 | 1006 | 1004 | 2 | 5869 | 5858 | 11 |
| ID Payee | 2297 | 715 | 1582 | 1006 | 551 | 455 | 5869 | 3603 | 2266 |
| Hoá đơn | 2297 | 1027 | 1270 | 1006 | 29 | 977 | 5869 | 0 | 5869 |

**Ô người gõ (Manual input):** CHƯA ĐO ĐƯỢC — nguồn nhãn là ảnh 23/11 ⛔ có cột Manual; cần đọc sống sổ ADJUSTED (AP khai 53.046 ô · 42% mặc định ⇒ chưa đối chiếu được).

## 2 · R2.9 — cột nào của L1 lấy từ PC (`PC11 Entry Data`)

Chữ công thức hàng 5 của `Transaction Mapping L1` (`valueRenderOption=FORMULA`); mong → đo: `mong` = một số cột L1 trỏ `PC11` · `đo` = **0 cột** trỏ `PC11`.

| Cột L1 | Tên cột | Dạng công thức | Tab nguồn | Cột tab nguồn | Khoá tra (cột L1) |
|---|---|---|---|---|---|
| A | Ngày chứng từ | `SORT` | Transaction Original | — | — |
| H | Loại giao dịch (Payment Type) | `ArrayFormula` | [Importrange]PM_Unpivot | C | B |
| I | ID PELine - Nội dung PE (Advance) | `ArrayFormula` | [Importrange]PM_Unpivot | D | B |
| J | ID PELine - Nội dung PE (Urgent) | `ArrayFormula` | [Importrange]PM_Unpivot | E | B |
| K | ID PILine - Nội dung PI | `ArrayFormula` | [Importrange]PM_Unpivot | F | B |
| L | Pháp nhân thanh toán | `ArrayFormula` | [Importrange]PM_Unpivot | G | B |
| M | ID PMSlip | `ArrayFormula` | [Importrange]PM_Unpivot | P | B |
| N | ID PMLine | `ArrayFormula` | [Importrange]PM_Unpivot | Q | B |
| O | ID PESlip | `ArrayFormula` | [Importrange]PM_Unpivot | R | B |
| P | ID PELine | `ArrayFormula` | [Importrange]PM_Unpivot | S | B |
| Q | ID PISlip | `ArrayFormula` | [Importrange]PM_Unpivot | T | B |
| R | ID PILine | `ArrayFormula` | [Importrange]PM_Unpivot | U | B |
| S | Budget Code (HDCode) | `ArrayFormula` | [Importrange]PM_Unpivot | V | B |
| T | Chủ dự toán (CDT1) | `ArrayFormula` | [Importrange]PM_Unpivot | W | B |
| U | Chủ dự toán * | `ArrayFormula` | [Importrange]PM_Unpivot | X | B |
| V | Status_Final | `ArrayFormula` | [Importrange]PM_Unpivot | Y | B |
| W | Thời điểm bắt đầu sử dụng dịch vụ | `ArrayFormula` | [Importrange]PI_Unpivot | H | P |
| X | Thời điểm kết thúc sử dụng dịch vụ | `ArrayFormula` | [Importrange]PI_Unpivot | I | P |
| Y | Mã đối tác (ID Payee) | `ArrayFormula` | [Importrange]PE_Unpivot | E | P |
| AB | Thời điểm bắt đầu sử dụng dịch vụ | `ArrayFormula` | [Importrange]PI_Unpivot | H | R |
| AC | Thời điểm kết thúc sử dụng dịch vụ | `ArrayFormula` | [Importrange]PI_Unpivot | I | R |
| AD | File đính kèm: Hóa đơn | `ArrayFormula` | [Importrange]PI_Unpivot | J | R |
| AE | File đính kèm: Khác | `ArrayFormula` | [Importrange]PI_Unpivot | K | R |
| AF | Ghi chú (nếu có) | `ArrayFormula` | [Importrange]PI_Unpivot | L | R |
| AG | LE | `ArrayFormula` | Mapping Master | — | G |
| AH, AK | MID I DoubleCheck LE | `ArrayFormula` | — | — | — |
| AL | No | `ARRAYFORMULA` | — | — | — |

**Quét toàn sổ RAW (16 tab, đếm ô công thức nhắc `PC11`):** `Index` 0/0 · `[RAW ITL]Data Management` 0/782 · `Mapping Master` 0/5 · `[Importrange]1.2 Ledger 112` 0/1 · `[Importrange]1.1 Ledger 111` 0/2 · `[Importrange]PE_Unpivot` 0/1 · `[Importrange]PI_Unpivot` 0/1 · `[Importrange]PM_Unpivot` 0/1 · `[Importrange]PC11_Entry Data` 0/1 · `Transaction Original` 0/1 · `Transaction Mapping L1` 0/28 · `Export Log` 0/318 · `Check list mapping` 0/0 · `[SGO1]Transaction Mapping L1` 0/1 · `[SGO2]Transaction Mapping L1` 0/1 · `[SGO2]Transaction Mapping L1_conflict…` 0/1. **Σ ô nhắc `PC11` = 0** ⇒ KHÔNG tab nào của sổ RAW (kể cả L1) lấy từ PC.
Tab `[Importrange]PC11_Entry Data`: tiêu đề hàng 1 ô A1 là lỗi `#REF!` (IMPORTRANGE đứt); 1 hàng cột A có giá trị *(đếm hàng đã đọc, kể cả ô lỗi)*.

## 3 · R3.1 — bốn nhóm US-KT-037 theo HỌC/GIỮ/THÊM

`mong` (US-KT-037, đo 09/2026 trên 9.808 dòng có Số CT): A 77 · B 56 · C 60 · D 136. Mã PM = `PM\d{5}(-\d+)?`. Định nghĩa A/B/C/D: xem hàm `phan_nhom_r31`.

| Nhóm | HỌC | GIỮ | THÊM | Σ (ba tập) |
|---|--:|--:|--:|--:|
| A · mã hợp lệ, PM chưa có Ref | 8 | 3 | 33 | 44 |
| B · xung đột (PM đã có Ref) | 33 | 22 | 64 | 119 |
| C · mã ⛔ tồn tại | 4 | 4 | 382 | 390 |
| D · đã ghép, diễn giải ghi mã khác | 38 | 34 | 103 | 175 |

**Nhóm A — Final AS-IS có bằng HD/CDT1 của PM được mã chỉ tới không** *(khớp/tổng dòng nhóm A có so sánh được; PM đơn trị HD/CDT1)*:

| Tập | dòng A | không nối sổ | HD: so được | HD: khớp | CDT1: so được | CDT1: khớp |
|---|--:|--:|--:|--:|--:|--:|
| HOC | 8 | 0 | 8 | 8/8 (100.0%) | 8 | 8/8 (100.0%) |
| GIU | 3 | 0 | 3 | 2/3 (66.7%) | 0 | 0/0 (mẫu số 0) |
| THEM | 33 | 2 | 27 | 24/27 (88.9%) | 20 | 16/20 (80.0%) |

## 4 · R3.2 — tab `Check list mapping` và 5 loại KHÔNG đi qua lệnh

Tab: tiêu đề hàng 1 = `STT`, `Vấn đề`, `Giải pháp`, `Thời gian`; **8 hàng** cột A có chữ; **0 ô công thức** *(đếm toàn tab 999×26)* ⇒ tab là VĂN BẢN kiểm tra tay, ⛔ phải bảng mẫu máy đọc. Nội dung các ô ⛔ trích (văn bản tự do).

Sổ ⛔ gắn nhãn 5 loại ⇒ ĐO gián tiếp: dòng mồ côi nối sổ khớp MẪU (từ hạt giống + chiều tiền) — độ THUẦN của Final `hd`/`pay_type` *(số nhãn khác nhau · nhãn phổ biến nhất / học được; mẫu thuần ⇔ 1 nhãn)*:

| Loại (mẫu) | Tập | dòng khớp mẫu | `hd`: học được | `hd`: số nhãn | `hd`: nhãn phổ biến | `pay_type`: học được | số nhãn | phổ biến |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| thu_tien | HOC | 19 | 11 | 4 | 8 | 19 | 1 | 19 |
| thu_tien | GIU | 14 | 6 | 3 | 4 | 14 | 1 | 14 |
| thu_tien | THEM | 61 | 54 | 4 | 47 | 61 | 1 | 61 |
| phi_bank | HOC | 1052 | 469 | 12 | 224 | 3 | 1 | 3 |
| phi_bank | GIU | 560 | 445 | 13 | 211 | 3 | 1 | 3 |
| phi_bank | THEM | 3192 | 2505 | 24 | 946 | 7 | 2 | 5 |
| lai | HOC | 118 | 115 | 4 | 112 | 118 | 1 | 118 |
| lai | GIU | 38 | 37 | 3 | 21 | 38 | 1 | 38 |
| lai | THEM | 141 | 136 | 6 | 128 | 141 | 1 | 141 |
| dieu_chuyen_noi_bo | HOC | 156 | 155 | 3 | 151 | 94 | 1 | 94 |
| dieu_chuyen_noi_bo | GIU | 40 | 40 | 4 | 33 | 33 | 1 | 33 |
| dieu_chuyen_noi_bo | THEM | 398 | 388 | 9 | 357 | 211 | 1 | 211 |
| doanh_thu_nen_tang | HOC | 92 | 82 | 3 | 77 | 92 | 1 | 92 |
| doanh_thu_nen_tang | GIU | 58 | 52 | 3 | 48 | 58 | 1 | 58 |
| doanh_thu_nen_tang | THEM | 367 | 352 | 8 | 320 | 364 | 1 | 364 |

Mẫu: `thu_tien` = token {THU} ∧ chiều NO · `phi_bank` = token {PHI, FEE, CHARGE} ∧ chiều CO · `lai` = token {LAI, INTEREST} ∧ chiều NO · `dieu_chuyen_noi_bo` = token {CHUYEN KHOAN, TRANSFER, NGOAI TE} · `doanh_thu_nen_tang` = token {GOOGLE, APPLE, PAYONEER, META…} ∧ chiều NO.

## 5 · R3.3 — quy nạp rule cho từng khối (dòng mồ côi nối sổ)

Đặc trưng: `tk`(băm) · `tien_te` · `chieu` · `source_loai`(băm) · `token`/bigram Diễn giải (§3) · `dang_so` · `ngay_trong_thang`. Tìm mức 1→2→3 đặc trưng, rule 100% THUẦN ở HỌC, hỗ trợ ≥ 5, phủ tham lam. **ĐỦ ĐIỀU KIỆN BẬT** ⇔ `khop_hoc = ho_tro_hoc ≥ 5` ∧ `ho_tro_giu ≥ 1` ∧ `khop_giu = ho_tro_giu`; `ho_tro_giu = 0` ⇒ CHƯA KIỂM ĐƯỢC.

| Khối | rule chọn | ĐỦ ĐIỀU KIỆN | trong đó còn 100% khi TÍNH CẢ dòng Final mặc định (nghiêm) | CHƯA KIỂM ĐƯỢC | TRƯỢT | HỌC: phủ (rule ĐỦ) | **GIỮ: dòng học được** | **GIỮ: phủ** | **GIỮ: đúng** | **GIỮ: còn lại cho người** | THÊM: dòng | THÊM: phủ | THÊM: đúng |
|---|--:|--:|--:|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|
| HD (Budget Code) | 58 | 22 | 19 | 16 | 20 | 508/1603 (31.7%) | 859 | 233 | 233 | 626 | 5008 | 791 | 759 |
| Loại GD | 2 | 2 | 1 | 0 | 0 | 599/599 (100.0%) | 217 | 217 | 217 | 0 | 1251 | 1250 | 1243 |
| CDT1 | 25 | 4 | 1 | 3 | 18 | 78/571 (13.7%) | 444 | 36 | 36 | 408 | 3836 | 47 | 41 |
| Ngày DV bắt đầu | 39 | 9 | 9 | 5 | 25 | 128/2297 (5.6%) | 1005 | 55 | 55 | 950 | 5860 | 302 | 241 |
| Ngày DV kết thúc | 40 | 3 | 3 | 8 | 29 | 80/2296 (3.5%) | 1004 | 8 | 8 | 996 | 5858 | 82 | 64 |
| ID Payee | 11 | 1 | 1 | 8 | 2 | 10/715 (1.4%) | 551 | 10 | 10 | 541 | 3603 | 57 | 51 |
| Hoá đơn | 22 | 9 | 0 | 11 | 2 | 164/1027 (16.0%) | 29 | 16 | 16 | 13 | 0 | 0 | 0 |

*(`phủ` = dòng có ≥ 1 rule ĐỦ ĐIỀU KIỆN khớp; `đúng` = rule khớp đầu theo thứ tự chọn cho đúng nhãn Final; số dòng đếm theo DÒNG GIAO DỊCH.)*

### 5.1 · Khối HD (Budget Code)

**Rule ĐỦ ĐIỀU KIỆN BẬT: 22** (bảng đầy đủ ở `ung_vien_kt1.json`; đây tối đa 25 rule hỗ trợ học lớn nhất).

| Mã | Điều kiện | ⇒ Nhãn | HỌC | GIỮ | THÊM |
|---|---|---|--:|--:|--:|
| KT1-hd-003 | token=`h:309fc1df08` | `NB \| Lưu chuyển nội bộ` | 86/86 | 20/20 | 193/198 |
| KT1-hd-004 | token=`h:d83a6bf7ea` | `LC \| License Cost` | 73/73 | 61/61 | 153/157 |
| KT1-hd-007 | token=`h:05d65b2ed5` | `LC \| License Cost` | 52/52 | 27/27 | 71/72 |
| KT1-hd-015 | source_loai=`h:f79d6e6f0a` ∧ token=`h:5f03eee49f` | `GI \| Gross Inflow` | 45/45 | 16/16 | 3/13 |
| KT1-hd-012 | token=`h:5e45e4059d` | `OMC \| Online Marketing Cost` | 36/36 | 3/3 | 0/0 |
| KT1-hd-014 | token=`h:252b09dfb3` | `LC \| License Cost` | 27/27 | 23/23 | 30/30 |
| KT1-hd-016 | token=`h:f619a5d8fb` | `LC \| License Cost` | 25/25 | 5/5 | 0/0 |
| KT1-hd-019 | tk=`h:40eb701880` ∧ chieu=`CO` ∧ token=`h:d632b48a9c` | `OMC \| Online Marketing Cost` | 23/23 | 5/5 | 12/13 |
| KT1-hd-020 | token=`h:4ad8e8c5bd` | `NB \| Lưu chuyển nội bộ` | 22/22 | 1/1 | 84/92 |
| KT1-hd-022 | token=`APPLE SEARCH` | `OMC \| Online Marketing Cost` | 18/18 | 1/1 | 0/0 |
| KT1-hd-023 | tk=`h:49e11a4de8` ∧ token=`h:5f03eee49f` | `GI \| Gross Inflow` | 17/17 | 11/11 | 33/33 |
| KT1-hd-024 | token=`h:4291d9c3ef` | `SC \| Server Cost` | 16/16 | 2/2 | 14/14 |
| KT1-hd-029 | token=`h:7b9ce5f882` | `BON \| Bonus` | 11/11 | 9/9 | 55/57 |
| KT1-hd-038 | token=`h:236b642e56` | `LC \| License Cost` | 8/8 | 4/4 | 25/25 |
| KT1-hd-039 | token=`h:9ae85a6dcf` | `HCC \| HR Culture Activities Cost` | 8/8 | 6/6 | 15/15 |
| KT1-hd-041 | token=`h:15839bce5d` | `SC \| Server Cost` | 7/7 | 7/7 | 8/8 |
| KT1-hd-044 | token=`h:dc6d95c0ec` | `OMC \| Online Marketing Cost` | 7/7 | 7/7 | 11/11 |
| KT1-hd-048 | chieu=`NO` ∧ token=`META` | `GI \| Gross Inflow` | 6/6 | 6/6 | 29/29 |
| KT1-hd-046 | token=`h:b488c11a70` | `LC \| License Cost` | 6/6 | 2/2 | 3/3 |
| KT1-hd-047 | token=`h:f0cb00d723` | `OMC \| Online Marketing Cost` | 6/6 | 4/4 | 3/3 |
| KT1-hd-049 | token=`h:172f859f8c` | `LC \| License Cost` | 5/5 | 10/10 | 25/26 |
| KT1-hd-051 | token=`h:3a29a62de1` | `LC \| License Cost` | 5/5 | 3/3 | 14/14 |

**Rule CHƯA KIỂM ĐƯỢC (`ho_tro_giu = 0`, ⛔ coi là đạt): 16** · TRƯỢT: 20 · khớp ở THÊM trong số CHƯA KIỂM ĐƯỢC: 18/21 *(dòng; chỉ báo thêm)*.

### 5.2 · Khối Loại GD

**Rule ĐỦ ĐIỀU KIỆN BẬT: 2** (bảng đầy đủ ở `ung_vien_kt1.json`; đây tối đa 25 rule hỗ trợ học lớn nhất).

| Mã | Điều kiện | ⇒ Nhãn | HỌC | GIỮ | THÊM |
|---|---|---|--:|--:|--:|
| KT1-pay_type-001 | chieu=`NO` | `Thu tiền` | 593/593 | 213/213 | 1240/1240 |
| KT1-pay_type-002 | chieu=`CO` | `Tạm ứng bình thường (Advance)` | 6/6 | 4/4 | 3/10 |

**Rule CHƯA KIỂM ĐƯỢC (`ho_tro_giu = 0`, ⛔ coi là đạt): 0** · TRƯỢT: 0 · khớp ở THÊM trong số CHƯA KIỂM ĐƯỢC: 0/0 *(dòng; chỉ báo thêm)*.

### 5.3 · Khối CDT1

**Rule ĐỦ ĐIỀU KIỆN BẬT: 4** (bảng đầy đủ ở `ung_vien_kt1.json`; đây tối đa 25 rule hỗ trợ học lớn nhất).

| Mã | Điều kiện | ⇒ Nhãn | HỌC | GIỮ | THÊM |
|---|---|---|--:|--:|--:|
| KT1-cdt1-004 | token=`h:5e45e4059d` | `COR \| TeraSofts` | 36/36 | 3/3 | 0/0 |
| KT1-cdt1-007 | source_loai=`h:f79d6e6f0a` ∧ dang_so=`NGUYEN` ∧ ngay_trong_thang=`DAU` | `SHQ1 \| Headquarters1` | 26/26 | 30/30 | 0/0 |
| KT1-cdt1-014 | token=`h:4291d9c3ef` | `SHQ1 \| Headquarters1` | 10/10 | 2/2 | 11/11 |
| KT1-cdt1-023 | ngay_trong_thang=`GIUA` ∧ token=`h:016cbf99f1` | `SHQ1 \| Headquarters1` | 6/6 | 1/1 | 30/36 |

**Rule CHƯA KIỂM ĐƯỢC (`ho_tro_giu = 0`, ⛔ coi là đạt): 3** · TRƯỢT: 18 · khớp ở THÊM trong số CHƯA KIỂM ĐƯỢC: 1/1 *(dòng; chỉ báo thêm)*.

### 5.4 · Khối Ngày DV bắt đầu

**Rule ĐỦ ĐIỀU KIỆN BẬT: 9** (bảng đầy đủ ở `ung_vien_kt1.json`; đây tối đa 25 rule hỗ trợ học lớn nhất).

| Mã | Điều kiện | ⇒ Nhãn | HỌC | GIỮ | THÊM |
|---|---|---|--:|--:|--:|
| KT1-svc_start-014 | dang_so=`TRON_TRIEU` ∧ ngay_trong_thang=`CUOI` | `K+0` | 43/43 | 11/11 | 82/93 |
| KT1-svc_start-029 | dang_so=`TRON_TRIEU` ∧ token=`h:7b1bf4e4dc` | `K+0` | 29/29 | 3/3 | 20/21 |
| KT1-svc_start-018 | tien_te=`SGD` ∧ chieu=`CO` | `K+0` | 24/24 | 11/11 | 88/112 |
| KT1-svc_start-027 | dang_so=`LE` ∧ ngay_trong_thang=`CUOI` ∧ token=`h:2cf1dface2` | `K-1` | 11/11 | 7/7 | 23/29 |
| KT1-svc_start-033 | chieu=`NO` ∧ ngay_trong_thang=`DAU` ∧ token=`APPLE` | `K-2` | 7/7 | 7/7 | 18/36 |
| KT1-svc_start-034 | token=`PHI UNITY` | `K-1` | 7/7 | 3/3 | 5/6 |
| KT1-svc_start-032 | token=`h:dc6d95c0ec` | `K-1` | 7/7 | 7/7 | 11/11 |
| KT1-svc_start-039 | ngay_trong_thang=`CUOI` ∧ token=`h:f0cb00d723` | `K-1` | 5/5 | 4/4 | 3/3 |
| KT1-svc_start-037 | token=`h:8966ffbe51` | `K+0` | 5/5 | 2/2 | 2/2 |

**Rule CHƯA KIỂM ĐƯỢC (`ho_tro_giu = 0`, ⛔ coi là đạt): 5** · TRƯỢT: 25 · khớp ở THÊM trong số CHƯA KIỂM ĐƯỢC: 0/0 *(dòng; chỉ báo thêm)*.

### 5.5 · Khối Ngày DV kết thúc

**Rule ĐỦ ĐIỀU KIỆN BẬT: 3** (bảng đầy đủ ở `ung_vien_kt1.json`; đây tối đa 25 rule hỗ trợ học lớn nhất).

| Mã | Điều kiện | ⇒ Nhãn | HỌC | GIỮ | THÊM |
|---|---|---|--:|--:|--:|
| KT1-svc_end-022 | chieu=`NO` ∧ dang_so=`NGUYEN` ∧ ngay_trong_thang=`DAU` | `K+0` | 70/70 | 5/5 | 62/80 |
| KT1-svc_end-037 | token=`h:8966ffbe51` | `K+0` | 5/5 | 2/2 | 1/2 |
| KT1-svc_end-039 | token=`h:69e3c79aa8` | `K-2` | 5/5 | 1/1 | 1/1 |

**Rule CHƯA KIỂM ĐƯỢC (`ho_tro_giu = 0`, ⛔ coi là đạt): 8** · TRƯỢT: 29 · khớp ở THÊM trong số CHƯA KIỂM ĐƯỢC: 1/1 *(dòng; chỉ báo thêm)*.

### 5.6 · Khối ID Payee

**Rule ĐỦ ĐIỀU KIỆN BẬT: 1** (bảng đầy đủ ở `ung_vien_kt1.json`; đây tối đa 25 rule hỗ trợ học lớn nhất).

| Mã | Điều kiện | ⇒ Nhãn | HỌC | GIỮ | THÊM |
|---|---|---|--:|--:|--:|
| KT1-id_payee-005 | chieu=`NO` ∧ token=`APPLE` | `VD428` | 10/10 | 10/10 | 51/57 |

**Rule CHƯA KIỂM ĐƯỢC (`ho_tro_giu = 0`, ⛔ coi là đạt): 8** · TRƯỢT: 2 · khớp ở THÊM trong số CHƯA KIỂM ĐƯỢC: 0/0 *(dòng; chỉ báo thêm)*.

### 5.7 · Khối Hoá đơn

**Rule ĐỦ ĐIỀU KIỆN BẬT: 9** (bảng đầy đủ ở `ung_vien_kt1.json`; đây tối đa 25 rule hỗ trợ học lớn nhất).

| Mã | Điều kiện | ⇒ Nhãn | HỌC | GIỮ | THÊM |
|---|---|---|--:|--:|--:|
| KT1-invoice-007 | source_loai=`h:6f2168d4c2` ∧ ngay_trong_thang=`CUOI` | `h:395a1d1383` | 49/49 | 4/4 | 0/0 |
| KT1-invoice-004 | token=`h:45718a7b3d` | `h:395a1d1383` | 40/40 | 2/2 | 0/0 |
| KT1-invoice-021 | token=`h:d83a6bf7ea` | `h:395a1d1383` | 21/21 | 3/3 | 0/0 |
| KT1-invoice-008 | tk=`h:3552cc4b66` ∧ dang_so=`NGUYEN` | `h:395a1d1383` | 13/13 | 1/1 | 0/0 |
| KT1-invoice-020 | token=`NGOAI` | `h:395a1d1383` | 12/12 | 2/2 | 0/0 |
| KT1-invoice-014 | tk=`h:7a6863b50c` | `h:395a1d1383` | 11/11 | 1/1 | 0/0 |
| KT1-invoice-010 | tk=`h:1edf6cdfe3` | `h:395a1d1383` | 10/10 | 1/1 | 0/0 |
| KT1-invoice-016 | token=`h:09149f137e` | `h:395a1d1383` | 9/9 | 4/4 | 0/0 |
| KT1-invoice-015 | token=`INTEREST` | `h:395a1d1383` | 8/8 | 1/1 | 0/0 |

**Rule CHƯA KIỂM ĐƯỢC (`ho_tro_giu = 0`, ⛔ coi là đạt): 11** · TRƯỢT: 2 · khớp ở THÊM trong số CHƯA KIỂM ĐƯỢC: 0/0 *(dòng; chỉ báo thêm)*.

## 6 · R3.4 — tiền RA mồ côi ↔ PM theo tiền tệ + số tiền bằng + ngày

Tiền RA mồ côi nối sổ; PM dùng được = 3908 dòng (có tiền + `Timestamp` số); PM chưa nối bank = 779 dòng *(`Reference number` rỗng hoặc ⛔ trùng Số CT nào của bank)*. `Số ứng viên` = số dòng PM cùng tiền tệ, số tiền bằng (làm tròn 2), `|ngày bank − Timestamp PM| ≤ dung sai`.

**Ứng viên trong TẤT CẢ PM** *(đơn vị: dòng bank tiền RA mồ côi)*

| Dung sai (ngày) | Tập | dòng | 0 ứng viên | 1 | ≥2 | (1) HD khớp | (1) CDT1 khớp | (1) cả hai khớp |
|--:|---|--:|--:|--:|--:|---|---|---|
| 0 | HOC | 1702 | 1679 | 20 | 3 | 13/19 (68.4%) | 2/6 (33.3%) | 1/20 (5.0%) |
| 0 | GIU | 793 | 784 | 6 | 3 | 3/6 (50.0%) | 1/5 (20.0%) | 1/6 (16.7%) |
| 0 | THEM | 4618 | 4577 | 38 | 3 | 11/37 (29.7%) | 2/30 (6.7%) | 1/38 (2.6%) |
| 3 | HOC | 1702 | 1607 | 73 | 22 | 61/70 (87.1%) | 19/29 (65.5%) | 19/73 (26.0%) |
| 3 | GIU | 793 | 751 | 23 | 19 | 13/23 (56.5%) | 9/13 (69.2%) | 6/23 (26.1%) |
| 3 | THEM | 4618 | 4472 | 120 | 26 | 37/105 (35.2%) | 6/93 (6.5%) | 4/120 (3.3%) |
| 7 | HOC | 1702 | 1562 | 91 | 49 | 80/87 (92.0%) | 23/32 (71.9%) | 23/91 (25.3%) |
| 7 | GIU | 793 | 674 | 81 | 38 | 48/78 (61.5%) | 27/46 (58.7%) | 20/81 (24.7%) |
| 7 | THEM | 4618 | 4370 | 170 | 78 | 57/149 (38.3%) | 16/121 (13.2%) | 10/170 (5.9%) |

**Ứng viên trong PM CHƯA nối bank** *(đơn vị: dòng bank tiền RA mồ côi)*

| Dung sai (ngày) | Tập | dòng | 0 ứng viên | 1 | ≥2 | (1) HD khớp | (1) CDT1 khớp | (1) cả hai khớp |
|--:|---|--:|--:|--:|--:|---|---|---|
| 0 | HOC | 1702 | 1687 | 13 | 2 | 10/13 (76.9%) | 2/5 (40.0%) | 1/13 (7.7%) |
| 0 | GIU | 793 | 787 | 4 | 2 | 3/4 (75.0%) | 1/3 (33.3%) | 1/4 (25.0%) |
| 0 | THEM | 4618 | 4591 | 25 | 2 | 8/25 (32.0%) | 2/19 (10.5%) | 1/25 (4.0%) |
| 3 | HOC | 1702 | 1642 | 49 | 11 | 41/45 (91.1%) | 12/18 (66.7%) | 11/49 (22.4%) |
| 3 | GIU | 793 | 774 | 13 | 6 | 8/13 (61.5%) | 7/9 (77.8%) | 4/13 (30.8%) |
| 3 | THEM | 4618 | 4515 | 86 | 17 | 29/73 (39.7%) | 5/67 (7.5%) | 3/86 (3.5%) |
| 7 | HOC | 1702 | 1609 | 63 | 30 | 56/59 (94.9%) | 14/21 (66.7%) | 13/63 (20.6%) |
| 7 | GIU | 793 | 708 | 68 | 17 | 43/65 (66.2%) | 25/41 (61.0%) | 18/68 (26.5%) |
| 7 | THEM | 4618 | 4436 | 131 | 51 | 50/114 (43.9%) | 14/95 (14.7%) | 8/131 (6.1%) |

## 7 · Tổng hợp rule theo kết

| Khối | ĐỦ ĐIỀU KIỆN | CHƯA KIỂM ĐƯỢC | TRƯỢT |
|---|--:|--:|--:|
| HD (Budget Code) | 22 | 16 | 20 |
| Loại GD | 2 | 0 | 0 |
| CDT1 | 4 | 3 | 18 |
| Ngày DV bắt đầu | 9 | 5 | 25 |
| Ngày DV kết thúc | 3 | 8 | 29 |
| ID Payee | 1 | 8 | 2 |
| Hoá đơn | 9 | 11 | 2 |

*(Rule `CHUA_KIEM_DUOC`/`TRUOT` đầy đủ ở `ung_vien_kt1.json`.)*

## 8 · Từ khoá hạt giống có phủ (chủ duyệt từng từ) — số DÒNG mồ côi nối sổ chứa từ · số rule ĐỦ dùng từ

| Từ (hạt giống) | số dòng phủ | số rule ĐỦ dùng |
|---|--:|--:|
| `CHARGE` | 3039 | 0 |
| `PHI` | 1262 | 0 |
| `PAYMENT` | 1259 | 0 |
| `FEE` | 758 | 0 |
| `GOOGLE` | 588 | 0 |
| `KHOAN` | 571 | 0 |
| `CHUYEN` | 515 | 0 |
| `THU` | 407 | 0 |
| `THU PHI` | 333 | 0 |
| `LAI` | 299 | 0 |
| `NGOAI` | 284 | 1 |
| `CHUYEN KHOAN` | 269 | 0 |
| `TE` | 249 | 0 |
| `NGOAI TE` | 247 | 0 |
| `CHARGE GOOGLE` | 202 | 0 |
| `META` | 140 | 1 |
| `HOAN` | 128 | 0 |
| `LUONG` | 123 | 0 |
| `PAYONEER` | 118 | 0 |
| `APPLE` | 112 | 2 |
| `THUE` | 108 | 0 |
| `GOOGLE PAYMENT` | 106 | 0 |
| `NOP` | 97 | 0 |
| `TRANSFER` | 78 | 0 |
| `TIKTOK` | 70 | 0 |
| `QUY` | 50 | 0 |
| `FACEBOOK` | 45 | 0 |
| `PHI CHUYEN` | 42 | 0 |
| `RUT` | 39 | 0 |
| `VAT` | 38 | 0 |
| `TNCN` | 36 | 0 |
| `NGOAI THU` | 34 | 0 |
| `INTEREST` | 33 | 1 |
| `NOP THUE` | 32 | 0 |
| `PAYMENT PHI` | 32 | 0 |
| `PHI TIKTOK` | 31 | 0 |
| `THUE TNCN` | 29 | 0 |
| `VU` | 26 | 0 |
| `ADS` | 24 | 0 |
| `UNITY` | 24 | 0 |
| `PHI PHI` | 22 | 0 |
| `PHI FACEBOOK` | 21 | 0 |
| `REFUND` | 21 | 0 |
| `VAT PHI` | 21 | 0 |
| `GOOGLE GOOGLE` | 20 | 0 |
| `STORE` | 20 | 0 |
| `APPLE SEARCH` | 19 | 1 |
| `DICH` | 19 | 0 |
| `SEARCH` | 19 | 0 |
| `SEARCH ADS` | 19 | 0 |
| `APPLOVIN` | 18 | 0 |
| `BHXH` | 17 | 0 |
| `CHARGE META` | 17 | 0 |
| `VAT FEE` | 17 | 0 |
| `MICROSOFT` | 16 | 0 |
| `PHI META` | 16 | 0 |
| `PHI UNITY` | 16 | 1 |
| `FEE PAYMENT` | 15 | 0 |
| `PAYMENT META` | 14 | 0 |
| `DICH VU` | 13 | 0 |
| `INVOICE` | 13 | 0 |
| `PAYMENT TRANSFER` | 13 | 0 |
| `BHYT` | 11 | 0 |
| `PHI APPLOVIN` | 11 | 0 |
| `GTGT` | 10 | 0 |
| `MICROSOFT STORE` | 10 | 0 |
| `THUE GTGT` | 10 | 0 |
| `SALARY` | 9 | 0 |
| `ADJUST` | 8 | 0 |
| `PHI DICH` | 8 | 0 |
| `BYTEDANCE` | 7 | 0 |
| `THU LAI` | 7 | 0 |
| `PAYMENT INVOICE` | 6 | 0 |
| `CHARGE CLOUDFLARE` | 5 | 0 |
| `CLOUDFLARE` | 5 | 0 |
| `PHI GOOGLE` | 5 | 0 |
| `PHI LUONG` | 5 | 0 |
| `PHI THUE` | 5 | 0 |
| `APPLE PHI` | 4 | 0 |
| `BIGO` | 4 | 0 |

Hạt giống rõ có ≥ 1 dòng phủ: **115** (token + bigram) / hạt giống đơn khai 73. Token/bigram ngoài hạt giống (chỉ BĂM): **6539** giá trị khác nhau.

### Đề xuất thêm vào hạt giống — chờ chủ duyệt *(chỉ băm + loại + số dòng; ⛔ chữ)*

| Băm | Loại · độ dài (tính cả dấu cách của bigram) | số dòng mồ côi nối sổ chứa |
|---|---|--:|
| `h:9a9ba4f892` | token · 4 ký tự | 2948 |
| `h:7233257e1c` | bigram · 11 ký tự | 2879 |
| `h:d2cc4e9316` | token · 2 ký tự | 1058 |
| `h:4a88fa6789` | token · 5 ký tự | 829 |
| `h:8f77028e7d` | token · 3 ký tự | 707 |
| `h:56dc0339d7` | token · 4 ký tự | 689 |
| `h:9edc975e2c` | token · 4 ký tự | 627 |
| `h:f12db306c5` | token · 5 ký tự | 624 |
| `h:1a8773fed8` | token · 8 ký tự | 588 |
| `h:700d3b8ce1` | bigram · 15 ký tự | 584 |
| `h:bedef471ac` | token · 5 ký tự | 549 |
| `h:742dd7a7aa` | token · 4 ký tự | 521 |
| `h:bffe1175c3` | bigram · 10 ký tự | 513 |
| `h:8878b70804` | token · 3 ký tự | 504 |
| `h:7100e3ea12` | token · 2 ký tự | 495 |
| `h:72f589e93d` | token · 4 ký tự | 491 |
| `h:1b91e9077b` | token · 4 ký tự | 482 |
| `h:924dbc4885` | token · 2 ký tự | 472 |
| `h:9730de8fec` | token · 3 ký tự | 457 |
| `h:03b3012edb` | token · 2 ký tự | 438 |

## 9 · GIẢ ĐỊNH · chỗ yếu · câu hỏi cho chủ

- GIẢ ĐỊNH: Ngưỡng hỗ trợ 5 dòng HỌC (WO-443 §4 — GIẢ ĐỊNH orchestrator).
- GIẢ ĐỊNH: Tập THÊM (tháng ≥ 2026-01) chỉ ĐO, ⛔ dùng chọn rule (GIẢ ĐỊNH orchestrator).
- GIẢ ĐỊNH: Điều kiện rule = hội ≤ 3 đặc trưng KHÁC TÊN nhau (⇒ tối đa MỘT token/bigram mỗi rule) — để không nổ tổ hợp.
- GIẢ ĐỊNH: Phủ tham lam dừng khi rule tốt nhất thêm < 5 dòng HỌC mới.
- GIẢ ĐỊNH: Mặc định CDT1 `SHQ2` nhận theo PHẦN MÃ của ô (`SHQ2 | <tên>`); các mặc định khác so nguyên ô.
- GIẢ ĐỊNH: Dòng Final là mặc định R3.5 · rỗng · lỗi · `Input here` ⇒ LOẠI khỏi cả ba tập (không phải nhãn); số loại in ở bảng nền.
- GIẢ ĐỊNH: Tiền RA = dòng L1 có PS Có > 0 và PS Nợ rỗng/0; tiền VÀO ngược lại.
- GIẢ ĐỊNH: Khối `svc_start`/`svc_end`: Final là KỲ `YYYYMM` ⇒ nhãn `K<±n>` = lệch tháng so với tháng bank (serial ngày, nếu có, ⇒ `T<±n>:<đầu/giữa/cuối>`) — ⛔ giá trị tuyệt đối.
- GIẢ ĐỊNH: R3.4: 'ngày TT PM' = cột `Timestamp` của `PM_Unpivot` (PM ⛔ có cột ngày thanh toán riêng ở bố cục hiện tại).
- GIẢ ĐỊNH: R3.1 nhóm A/B: ‘PM chưa có Ref’ = mọi dòng PM mà mã chỉ tới đều có `Reference number` rỗng sau `canon_ref`; mã đầu phiếu `PMnnnnn` chỉ tới mọi dòng của phiếu.
- Chỗ yếu (chọn lệch): nhãn Final = mặc định bị LOẠI khỏi học (WO §4) ⇒ rule học từ dòng ‘người đã điền’; cột ‘nghiêm’ ở §5 đếm rule ĐỦ ĐIỀU KIỆN còn 100% khi dòng GIỮ có Final mặc định cũng tính là sai.
- Chỗ yếu: rule một-token ở tập HỌC thường là TÊN RIÊNG/mã nội bộ viết dưới dạng băm — chủ ⛔ đọc được nhưng vẫn duyệt qua `ho_tro`/`khop`; rule ĐỦ ĐIỀU KIỆN chỉ chứng minh trên 3 tháng GIỮ RIÊNG (nhỏ).
- Chỗ yếu: nhãn Final của dòng mồ côi có thể do công thức MID suy ra từ Classifying (⛔ phải người gõ) — ô Manual chỉ đo được khi đọc sống ADJUSTED.
- Câu hỏi cho chủ: (1) có duyệt giữ ngưỡng 5? (2) rule chỉ mang BĂM — chủ duyệt theo số liệu hay cần bản giải mã có kiểm soát? (3) tháng ≥ 2026-01 có được dùng để HỌC thêm sau khi chốt rule? 
