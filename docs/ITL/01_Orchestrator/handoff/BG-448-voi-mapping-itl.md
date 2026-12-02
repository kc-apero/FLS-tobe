# BG-448 — Voi mapping ITL (AP v3.3.0 · Part 7 · §7.1.1) — `WO-447`

| | |
|---|---|
| **Trạng thái** | NHÁP 1 — số repo; chờ kết quả `WO-443` (KT1 · KT2 · KT3, hạn 09:45 UTC) để điền ô `CHỜ KT` |
| **Phiên** | VOI (BA/kiến trúc) · orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nền** | `claude/bold-galileo-zukpaf` @ `cefe1ed` · nhánh cục bộ `isp/VOI` → `claude/bold-galileo-zukpaf-isp/VOI` |
| **Lời chủ 02/12** | *"Vẽ VOI mapping ITL — 7.1.1. Các loại giao dịch, các workflow (scan -> output các KR đã map), quy tắc cũ và mỡi (theo tháng), input & output, các giá trị trước và sau khi map. Thống kê tổng số lượng giao dịch đã mapping và training, agents đang chưa mapping được những loại giao dịch nào và tại sao?"* |
| **Số trống kế** | **449** |

## 1 · Đã làm

| Tệp | Gì |
|---|---|
| `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.3.0_Mapping-ITL_2026-12-02.html` | v3.2.3 GIỮ NGUYÊN + **Part 7 — MAP · Mapping ITL** (9 đơn vị mới, mọi cái `review`) |
| `docs/ITL/_tools/sinh_ap_voi_v330.py` | bộ sinh: đọc v3.2.3 đóng băng, chèn Part 7 ở ranh giới, tính số từ `voi_so_luong.json`, khai `MONG_SO` (Đ5), chứng minh hash diff + soát riêng tư |
| `docs/ITL/01_Orchestrator/handoff/BG-448-voi-mapping-itl.md` | phiếu này |
| artifact riêng tư | **CHƯA xuất bản** — lệnh xuất bản bị bộ phân loại quyền tự động của phiên từ chối (lý do ghi: *Sensitive Information Leakage*); ⛔ lách. Chủ / orchestrator quyết: cho phép rồi chạy lại, hoặc chủ tự mở tệp HTML trong repo |

Part 7 trả lời sáu ý ở năm mục:

| Ý chủ | Mục | Nội dung |
|---|---|---|
| 1 loại giao dịch | §7.1.1.1 | 5 nhóm (① bank RA có lệnh · ② RA mồ côi · ③ ⛔ qua lệnh · ④ H1000 · ⑤ PLT) · 14 lá; mỗi lá: nhận ra bằng · số đo · nhãn ra · agent TO-BE |
| 2 + 4 workflow · vào/ra | §7.1.1.2 | Figure 7.1.1.2: 5 tầng × AS-IS ↔ TO-BE (10 hộp · 13 mũi tên thẳng · 0 chéo) + bảng vào · ra · rule · nguồn từng hộp + vào/ra theo loại |
| 3 quy tắc cũ/mới theo tháng | §7.1.1.3 | bảng loại × AS-IS × rule mới × đo theo tháng; bảng khối × (cột L1 · mặc định · gõ/mđ ở HỌC/GIỮ/THÊM); bảng 23 tháng × 6 phép đếm nhóm theo QC-3 |
| 5 giá trị trước/sau | §7.1.1.4 | 5 ca chuyển giá trị S/T/U/V (có số ô) · phân bố mặc định 7 khối · một ô trước → sau (**ví dụ tổng hợp**) |
| 6 thống kê · chưa map được | §7.1.1.5 | tổng theo ba nghĩa “đã mapping” · tập training · đo live khác ảnh · QC-1; 13 lý do chưa map trong 5 nhóm, mỗi lý do số + tệp:dòng hoặc “chưa đo” + ai đo |
| — | §7.1.2 · §7.1.3 | phần chờ KT1–KT3 + nguồn (gấp) · câu chủ M1–M3 có phương án |

## 2 · Nguồn từng số (Đ4 — đếm gì)

| Số | Đếm gì | Nguồn |
|---|---|---|
| 9.967 · 3.341 · 2.700 · 654 | dòng sổ `ITL Ledge` · dòng Classifying HD có mã · dòng ghép chắc A·B·C · dòng đẩy người D·E·F — 23 kỳ ảnh 26/08 | `docs/ITL/_tools/voi_so_luong.json` `tong` (định nghĩa `tools/do_voi_so_luong.py:641–656 · 706–719`) |
| **30.756** · 22.290 | ô Final người gõ giá trị thật (training) · ô nhận mặc định | như trên `o_go_that` · `o_mac_dinh`; Σ = 53.046 = số AP v3.1.0 |
| HỌC 10.635 · GIỮ 4.330 · THÊM 15.791 (ô gõ); 4.020 · 1.530 · 4.417 (dòng) | chia theo QC-3 (12 · 3 · 8 kỳ) | tính trong bộ sinh từ `theo_ky` · `khoi_theo_ky` |
| A 2.272 · B 29 · C 400 · D 27 · E 199 · F 428 | dòng bank theo hình (9.992 dòng bank, 147 ⛔ gán kỳ) | `voi_so_luong.json` `bank_tong` |
| A 2.438 · B 30 · C 404 · D 27 · E 201 · F 438 | dòng theo hình, staging 30/11 | `BON_AGENT_RULES_2026-12-02.md:62` |
| 4.940 · 1.493 · 3.301/9.767 | dòng RA ⛔ ghép · dòng VÀO ⛔ ghép · dòng ghép, đọc L1 live | `FLS-Process-PM-den-ITL.md:664–676` |
| 509/3.674 · 75 mã ⇒ 289 dòng | dòng PM chưa Reference number · mã dùng lại | `FLS-Process-PM-den-ITL.md:193` |
| 77 · 56 · 60 · 136 · 3.344/9.808 · 530/3.703 | dòng theo bốn nhóm mã PM trong Diễn giải | `Ket-qua-US-KT-037-Ma-lenh-trong-dien-giai.md:10–23` |
| 7.585 · 2.520 | dòng H1000 2025 NIS · PIT | `AP32_luong_co_ban.md:33` |
| 463/12.886 · 11.354 · 83/5.190 | ô engine khớp Payee · ô hoá đơn engine ⛔ điền · ô VLOOKUP còn trả 2026-10 | AP v3.2.3 §4.5.3.2 |
| 0/23 · 5/23 | tháng đạt HD1 · kỳ dòng 1-1 đủ | AP v3.2.3 §5.3.3 · `voi_so_luong.json` `dat_hd1.so_ky_dat` |
| 297 · 179 · 1.210 · 22 · 22 · 1.624 · 3.489 (Σ 6.843) | “lần dùng mặc định” — phép đo KHÁC (một lần đọc live) | `FLS-Process-PM-den-ITL.md:507–518` |

**Đính chính có số:** `BON_AGENT_RULES_2026-12-02.md:75` ghi tập học “[Inference] ≈ 30.800 (chưa đo trực tiếp)”. Số đo trực tiếp đã có: **30.756 ô** (`voi_so_luong.json` `tong.o_go_that`) — Đ2: bằng chứng dương.

## 3 · Phần chờ số KT (ô `CHỜ KT` trong AP)

| Phiếu | Điền vào |
|---|---|
| KT1 `BG-444` | chia 4.940 RA mồ côi + 1.493 VÀO theo loại (R3.2) · rule 7 khối (R3.3) · R3.4 tiền + ngày · R3.1 theo HỌC/GIỮ/THÊM · R2.9 PC |
| KT2 `BG-445` | số dòng 4 tab MID 3 · tên nhóm GI·OMC·SC·PS ↔ GI·OMC·Platform·Server·API · độ phủ ITL ID · R3.7–R3.9 · R4.9 |
| KT3 `BG-446` | tháng H1000 · đếm hai lần · R3.10 · R4.10 |

Số KT2/KT3 orchestrator chuyển giữa chặng (4 Budget Code MID 3 · API 0/7.883 · ITL ID = VLOOKUP · H1000 sớm nhất 2024-11 · cột 0–23 khớp 24/24) đã ghi trong AP với nhãn “tự báo, chưa đối chiếu”.

## 4 · Cổng

| Lệnh | Kết |
|---|---|
| `python docs/ITL/_tools/sinh_ap_voi_v330.py` | `✅ thêm đúng 9 đơn vị · đổi thân ['s1-4-1', 's1-4-2', 's5-5'] (máy sinh) · 94 approved nguyên · số khớp MONG_SO` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (630 file, 3562 bang, 1038 o ngay, 109 ma QD)` |
| `ap-status-check.py` | `103 units: approved=94 · review=9` · `0 failure(s).` |
| `style-check.py` · `figure-section-check.py` | `0 failure(s)` · `21 figure captions, 6 diagrams … 0 failure(s).` |
| `toc-tree-check.py` | **ĐỎ có tên — 2 failure(s)**: `top level: 6 children (max 5)` · `children numbered [1, 2, 3, 4, 5, 7]` — do Part 7 theo số chủ gọi (GIẢ ĐỊNH A, §5) |
| soát riêng tư Part 7 | 0 chuỗi ≥ 6 chữ số (ngoài SVG/băm) · 0 `@` |

Hash diff v3.2.3 → v3.3.0: thêm đúng 9 (`v330-*`); đổi thân `s1-4-1` · `s1-4-2` (máy sinh lại bảng đếm + chỉ mục) · `s5-5` (đơn vị cuối, thân chạy tới hết tệp ⇒ mất đuôi `</main>`+script — bộ sinh so chữ, khớp, giữ `approved` + ngày). 94 `approved` giữ nguyên.

## 5 · GIẢ ĐỊNH

1. **Part 7, Part 6 trống** (phương án A, đã `send_message` orchestrator 02/12 kèm B · C) — cổng `toc-tree-check` ĐỎ có tên.
2. **KR** = Budget Code khối 1 ở mức đo; KR suy qua cây `BGC` (`ERD-P100-Ledger.md:95 · :169 · :172`) — [Inference], chưa có phép đo KR riêng.
3. Tập **THÊM** 01–08/2026 theo `WO-443` §4 (GIẢ ĐỊNH orchestrator).
4. ISP giữ v3.2.3 — Part 7 ⛔ thêm bước dựng; lệch §A.30 (AP/ISP cùng số) có tên.

## 6 · Câu cho chủ (AP §7.1.3)

- **M1** KPI “đã mapping” = dòng ghép chắc FLS (khuyến nghị) / NOW VLOOKUP / ô Final ≠ mặc định?
- **M2** Part 7 (khuyến nghị, số chủ gọi) / Part 6 / dồn v4.0.0?
- **M3** 4.940 dòng RA mồ côi: rule ứng viên WO-443 trước rồi mô hình (khuyến nghị) / mô hình ngay / người gắn nhãn mẫu?
