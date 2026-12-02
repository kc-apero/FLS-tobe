# BG-448 — Voi mapping ITL (AP v3.3.0 · Part 7 · §7.1.1) — `WO-447`

| | |
|---|---|
| **Trạng thái** | NHÁP 2 — số repo + KT1 (`BG-444`) + KT3 (`BG-446`) đã tích hợp; **KT2 (PLT) còn chờ** — ô `CHỜ KT` còn lại đều là KT2 |
| **Phiên** | VOI (BA/kiến trúc) · orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nền** | `claude/bold-galileo-zukpaf` @ `cefe1ed`, gộp (merge) thêm `1ee7f84` để có QC-5 · nhánh cục bộ `isp/VOI` → `claude/bold-galileo-zukpaf-isp/VOI` |
| **Lời chủ 02/12** | *"Vẽ VOI mapping ITL — 7.1.1. Các loại giao dịch, các workflow (scan -> output các KR đã map), quy tắc cũ và mỡi (theo tháng), input & output, các giá trị trước và sau khi map. Thống kê tổng số lượng giao dịch đã mapping và training, agents đang chưa mapping được những loại giao dịch nào và tại sao?"* |
| **Số trống kế** | **449** |

## 1 · Đã làm

| Tệp | Gì |
|---|---|
| `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.3.0_Mapping-ITL_2026-12-02.html` | v3.2.3 GIỮ NGUYÊN + **Part 7 — MAP · Mapping ITL** (9 đơn vị mới, mọi cái `review`); Part 6 để trống (orchestrator duyệt phương án A 02/12) |
| `docs/ITL/02_BA/Artifacts/Voi-Mapping-ITL-7.1.1_2026-12-02.html` | tệp TỰ ĐỨNG chỉ Part 7 (CSS nhúng, đã lọc theo lớp dùng) — **74.798 byte** ≤ 80 KB — để orchestrator đọc trọn / xuất bản |
| `docs/ITL/_tools/sinh_ap_voi_v330.py` | bộ sinh cả hai tệp: đọc v3.2.3 đóng băng, chèn Part 7 ở ranh giới, tính số từ `voi_so_luong.json`, khai `MONG_SO` (Đ5), chứng minh hash diff, soát riêng tư |
| `docs/ITL/01_Orchestrator/handoff/BG-448-voi-mapping-itl.md` | phiếu này |
| artifact riêng tư | **CHƯA xuất bản** — lệnh xuất bản bị bộ phân loại quyền tự động của phiên từ chối (lý do ghi: *Sensitive Information Leakage*); ⛔ lách. Orchestrator 02/12: xuất bản từ tệp tự đứng ở phía orchestrator |

Part 7 trả lời sáu ý ở năm mục:

| Ý chủ | Mục | Nội dung |
|---|---|---|
| 1 loại giao dịch | §7.1.1.1 | 5 nhóm (① bank RA có lệnh · ② RA mồ côi · ③ ⛔ qua lệnh · ④ H1000 · ⑤ PLT) · **12 lá**: 9 có số đo · 3 chờ KT2 |
| 2 + 4 workflow · vào/ra | §7.1.1.2 | Figure 7.1.1.2: 5 tầng × AS-IS ↔ TO-BE (10 hộp · 13 mũi tên thẳng · 0 chéo) + bảng vào · ra · rule · nguồn từng hộp + vào/ra theo loại |
| 3 quy tắc cũ/mới theo tháng | §7.1.1.3 | loại × AS-IS × rule mới × đo theo tháng; khối × (cột L1 · mặc định · gõ/mđ HỌC/GIỮ/THÊM); **rule ứng viên KT1 (7 khối) + KT3 (4 loại H1000)**; 23 tháng × 6 phép đếm |
| 5 giá trị trước/sau | §7.1.1.4 | 5 ca chuyển giá trị S/T/U/V (số ô) · phân bố mặc định 7 khối · một ô trước → sau (**ví dụ tổng hợp**) |
| 6 thống kê · chưa map được | §7.1.1.5 | tổng theo ba nghĩa “đã mapping” + rule ứng viên + QC-1; **15 lý do** trong 5 nhóm, mỗi lý do số + nguồn; 1 còn chờ KT2 |
| — | §7.1.2 · §7.1.3 | trạng thái KT1–KT3 + nguồn (gấp) · câu chủ **M1–M4** (M2 orchestrator đã duyệt A) |

## 2 · Nguồn từng số (Đ4 — đếm gì)

| Số | Đếm gì | Nguồn |
|---|---|---|
| 9.967 · 3.341 · 2.700 · 654 | dòng sổ `ITL Ledge` · dòng Classifying HD có mã · dòng ghép chắc A·B·C · dòng đẩy người D·E·F — 23 kỳ ảnh 26/08 | `docs/ITL/_tools/voi_so_luong.json` `tong` (định nghĩa `tools/do_voi_so_luong.py:641–656 · 706–719`) |
| **30.756** · 22.290 | ô Final người gõ giá trị thật (training) · ô nhận mặc định | như trên `o_go_that` · `o_mac_dinh`; Σ = 53.046 = số AP v3.1.0 |
| HỌC 10.635 · GIỮ 4.330 · THÊM 15.791 | ô gõ thật theo QC-3 (12 · 3 · 8 kỳ) | tính trong bộ sinh từ `theo_ky` · `khoi_theo_ky` |
| A 2.272 · B 29 · C 400 · D 27 · E 199 · F 428 | dòng bank theo hình (ảnh 26/08) | `voi_so_luong.json` `bank_tong` |
| 4.940 · 1.493 · 3.301/9.767 | dòng RA ⛔ ghép · dòng VÀO ⛔ ghép · dòng ghép, đọc L1 live | `FLS-Process-PM-den-ITL.md:664–676` |
| 509/3.674 · 75 mã ⇒ 289 dòng | dòng PM chưa Reference number · mã dùng lại | `FLS-Process-PM-den-ITL.md:193` |
| 77 · 56 · 60 · 136 | dòng theo bốn nhóm mã PM trong Diễn giải | `Ket-qua-US-KT-037-Ma-lenh-trong-dien-giai.md:20–23` |
| 13.153 · 3.549 · 9.604 (Có 7.478 · Nợ 2.124) | dòng L1 sống 02/12 · có ID PMLine · mồ côi | KT1 `KT1_bank_pm_mo_coi.md` §1 (nhánh `…-isp/KT1` @ `749667e`) |
| 197 = 50 · 51 · 96 | rule ứng viên KT1: ĐỦ · CHƯA KIỂM · TRƯỢT | KT1 §7 · `ung_vien_kt1.json` (đếm lại 02/12: khớp) |
| 575/4.109 (14,0%) | ô (dòng mồ côi nối sổ × khối) ở GIỮ phủ đúng bởi rule ĐỦ — Σ 7 khối | tính từ KT1 §5 (233 · 217 · 36 · 55 · 8 · 10 · 16 trên 859 · 217 · 444 · 1.005 · 1.004 · 551 · 29) |
| A 44 · B 119 · C 390 · D 175 | dòng R3.1 đo lại, Σ ba tập | KT1 §3 |
| 0 cột | cột L1 trỏ `PC11` (R2.9) | KT1 §2 |
| 91/1.702 · 81/793 · HD 80/87 · 48/78 | R3.4 ± 7 ngày: dòng có đúng 1 ứng viên PM (HỌC · GIỮ) · HD khớp | KT1 §6 |
| 696 · 200/200 · 165/172 · 9/70 | dòng bank HD lương · dòng tổng H1000 có Số CT ở bank · Số CT Σ khớp · cặp tháng × loại Σ khớp | KT3 `KT3_h1000.md` §3–5 (nhánh `…-isp/KT3` @ `0cbbef0`) |
| ĐỦ 11 · CHƯA 7 · TRƯỢT 0 | rule bank ⇒ loại H1000 (NIS 8 · INT 2 · COM 0 · PIT 1 ĐỦ), biến thể nhãn “Final HD ảnh 23/11” | KT3 §3–5 dòng 173–176 |
| 969 · 7.585 · 588 · 412 · 2.520 · 293 | hàng theo tab H1000 (293 = PIT 2026 ⛔ ngày) | KT3 §1 |
| PS = Profit Share | quyết định chủ | `BON_AGENT_RULES_2026-12-02.md:22` (QC-5, bản `1ee7f84`) |

**Đính chính có số:** `BON_AGENT_RULES_2026-12-02.md:76` ghi tập học “[Inference] ≈ 30.800 (chưa đo trực tiếp)”. Số đo trực tiếp đã có: **30.756 ô** (`voi_so_luong.json` `tong.o_go_that`) — Đ2: bằng chứng dương.

**KT3 có hai biến thể nhãn bank** (Final HD ảnh 23/11 · HDCode của PM). AP dùng biến thể đầu; `ung_vien_kt3.json` đếm 160 rule (118 · 28 · 14) — gồm cả nhãn `KHAC` và hai biến thể, ⛔ dùng trong AP vì chưa tách được (Đ4).

## 3 · Phần chờ KT2

KT2 `BG-445` chưa bàn giao ⇒ ô `CHỜ KT` ở: §7.1.1.1 ⑤ (số dòng 4 tab MID 3) + ② chi nền tảng · §7.1.1.3 dòng ⑤ · §7.1.1.5 dòng PLT. Số KT2 tự báo (4 Budget Code · API 0/7.883 · ITL ID = VLOOKUP) ghi nhãn “chưa đối chiếu”. “Platform” = câu mở (`BON_AGENT_RULES:24`), ⛔ gán.

## 4 · Cổng

| Lệnh | Kết |
|---|---|
| `python docs/ITL/_tools/sinh_ap_voi_v330.py` | `✅ thêm đúng 9 đơn vị · đổi thân ['s1-4-1', 's1-4-2', 's5-5'] (máy sinh) · 94 approved nguyên · số khớp MONG_SO` · ghi hai tệp (618.187 · 74.798 byte) |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (631 file, 3568 bang, 1038 o ngay, 109 ma QD)` |
| `ap-status-check.py` | `103 units: approved=94 · review=9` · `0 failure(s).` |
| `style-check.py` · `figure-section-check.py` | `0 failure(s)` · `21 figure captions, 6 diagrams … 0 failure(s).` |
| `toc-tree-check.py` | **ĐỎ có tên — 2 failure(s)**: `top level: 6 children (max 5)` · `children numbered [1, 2, 3, 4, 5, 7]` — Part 7 theo số chủ gọi (orchestrator duyệt A) |
| soát riêng tư Part 7 (cả hai tệp) | 0 chuỗi ≥ 6 chữ số (ngoài SVG/băm) · 0 `@` — cổng nằm trong bộ sinh (≥ 7 chữ số · `@` ⇒ ĐỎ) + grep tay ≥ 6 |

Hash diff v3.2.3 → v3.3.0: thêm đúng 9 (`v330-*`); đổi thân `s1-4-1` · `s1-4-2` (máy sinh lại bảng đếm + chỉ mục) · `s5-5` (đơn vị cuối, thân chạy tới hết tệp ⇒ mất đuôi `</main>`+script — bộ sinh so chữ, khớp, giữ `approved` + ngày). 94 `approved` giữ nguyên.

## 5 · GIẢ ĐỊNH

1. **KR** = Budget Code khối 1 ở mức đo; KR suy qua cây `BGC` (`ERD-P100-Ledger.md:95 · :169 · :172`) — [Inference], chưa có phép đo KR riêng.
2. Tập **THÊM** 01–08/2026 (ảnh 26/08) theo `WO-443` §4 (GIẢ ĐỊNH orchestrator).
3. ISP giữ v3.2.3 — Part 7 ⛔ thêm bước dựng; lệch §A.30 (AP/ISP cùng số) có tên.
4. Nền `1ee7f84` (chỉ thêm QC-5 vào RULES) được **gộp** vào nhánh VOI (⛔ rebase, ⛔ force) để trích số dòng RULES đúng bản mới.

## 6 · Câu cho chủ (AP §7.1.3)

- **M1** KPI “đã mapping” = dòng ghép chắc FLS (khuyến nghị) / NOW VLOOKUP / ô Final ≠ mặc định?
- **M3** dòng RA mồ côi: rule ứng viên đã duyệt trước rồi mô hình đề xuất + người (khuyến nghị; rule ĐỦ phủ đúng 14,0% ô GIỮ) / mô hình ngay / người gắn nhãn mẫu?
- **M4** H1000 ≡ bank lương (KT3): dòng bank làm dòng ITL, H1000 cấp nhãn ghép theo Số CT (khuyến nghị) / dòng H1000 làm dòng ITL / giữ cả hai (đếm hai lần)?
