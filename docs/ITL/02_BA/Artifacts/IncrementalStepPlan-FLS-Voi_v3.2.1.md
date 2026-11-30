# IncrementalStepPlan-FLS-Voi v3.2.1

> **ISP v3.2.1** — cùng số với AP v3.2.1 nó thực thi (apr-build-ap §A.30). Sinh bởi `docs/ITL/_tools/sinh_isp_voi_v32.py` (2026-11-30); bộ sinh ĐỎ khi bước thiếu trường, phụ thuộc trỏ vào bước không có, DAG có chu trình, ước lượng trần > 4h, tệp sở hữu trùng trong một wave, đường găng khai ≠ máy tính, hoặc AP ghim sai sha256.
> ⛔ **Chưa triển khai.** Bản chia bước để duyệt. ISP 3.1.2 (48 bước, HD1/HD2) **giữ nguyên hiệu lực**; v3.2 là **gia tăng**: chỉ các bước của luồng kế toán tải CSV.

## 1. Phần đầu kế hoạch

| Mục | Giá trị |
|---|---|
| Project | FLS — sổ cái ITL code hoá · luồng vận hành đầu tiên của kế toán (tải CSV → nạp → 4 agent → check · sửa · duyệt → ITL adjust + CCR ngày) |
| Ngày lập | 2026-11-30 |
| AP baseline | `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.1_Man-du-kien_2026-11-30.html` · v3.2.1 · sha256 `ba70a0cd18bede2e921c672a2cf18e7877cbbcaefc3cc800186e8fe88e08aff6` · cây §4.5.1–§4.5.5 (25 đơn vị `review`) · §4.5.4 = 7 hình màn dự kiến · 0 lỗi ở ap-status-check · toc-tree-check · figure-section-check |
| Phiên bản ISP | 3.2.1 (= AP 3.2.1). ISP 3.2.0 đóng băng (22→23 bước gốc + R0); v3.2.1 thêm 3 bước FE theo màn (T4b · J3 · O3) + bảng màn → bước §1.3. ISP 3.1.2 vẫn là kế hoạch HD1/HD2 |
| Lời chủ 30/11 | *"kế toán đẩy file csv lên (có bank txns, FPS, PLT và H1000) -> hệ thống nạp -> đẩy cho agents xử lý -> agents trả output -> kế toán check, sửa và duyệt -> ITL adjust và daily CCR."* |
| Project instructions | `CLAUDE.md` (Đ1–Đ5, cổng, bẫy, riêng tư) · `docs/ITL/01_Orchestrator/10_HOP_DONG_AGENT.md` (phiếu WO/HOI·TL/BG/KQ) |
| Repo / nhánh | `kc-apero/FLS-tobe` · nhánh làm việc `claude/bold-galileo-zukpaf` (nền đo `cc2c40f`) · nhánh bước `claude/bold-galileo-zukpaf-isp/<ID>` · main ⛔ |
| Trạng thái hệ thống (đo 30/11) | đang có: bước 05 nạp Sheets (L1 14.265 · PM 3.909) · 4 agent chạy qua OpenRouter (chỉ chép số engine) · F01–F04 · F08 · lớp sửa `ghi_tay.py` · ký C7/F5 · C13/F7. Chưa gộp: `isp/OR` · `isp/THANG` (WO-375) · `isp/A204` (WO-379) · `isp/KQWEB` (WO-383); WO-387 MO ⛔ mã |
| Phụ thuộc ngoài ISP | R0 = WO-395 (G0 tay tháng 9, `isp/RI9`, đang làm — gốc đường găng; lược đồ chung ở `AP32_luong_co_ban.md`) · J1 cần WO-383 + WO-387 gộp · A1 cần WO-379 gộp · A2 cần WO-375 gộp — orchestrator gộp trước khi giao các bước ấy |
| Nguồn đã đọc | AP v3.2.1 §4.5.1–§4.5.5 (gồm 7 hình §4.5.4) · `fls/web/tep/index.html` + `tokens.css` + `hinh.css` (khung) (bản này viết) + v3.1.2 §4.1 · §4.4 · §4.5 · §5.3 · ISP 3.1.2 §1 · WO-375/BG-376/KQ-377 · WO-379/BG-380 · WO-383/BG-384 · WO-387 · `fls/repo/ghi_tay.py` · `fls/repo/chup.py` · `fls/api/bang_tuyen.py` (tuyến ký) · `fls/web/tep/man_f04.js` · `06_SCREEN_SPEC.md` §7 · đo SA chỉ-đọc 30/11 (tên cột + số đếm) |
| agent_count | **4** — BE · FE · DATA · HẠ TẦNG; mỗi agent một bước đang chạy (luật ISP 3.1.2 §2.1) |
| review_rounds | **2** — R1 (KQ) quét toàn diff · R2 cuối chỉ phần đổi sau R1; gộp khi R2 ĐẠT 0 CHẶN · 0 NÊN SỬA (skill isp-gop-buoc) |
| Đơn vị ước lượng | giờ-agent; nửa ngày = 4 giờ (giả định ISP 3.1.2); ước lượng dựa trên mã đã đọc, độ tin vừa |
| Tổng | 26 bước · 71–97 giờ-agent · 14 wave (máy xếp theo phụ thuộc) · theo làn: BE 15 · DATA 4 · FE 5 · HẠ TẦNG 2 |
| Đường găng | R0 → N0 → T1 → T2 → T5 → J1 → R1a → R1b → R2 → K1 → O2a → O2b → O3 → I1 (Σ trần 54 h) |

### 1.1 Phạm vi

| | Gồm | Ngoài (lý do) |
|---|---|---|
| Vào | tải CSV bốn họ + soát T1–T8 + lô/ảnh chỉ-thêm (N0 · T1–T5) · H1000 qua bộ đọc L1 (H1) · PLT nhận + lưu (P1) | đồng bộ tự động FPS/H1000/PLT (mục tiêu kế tiếp — cùng hợp đồng lô) · sao kê thô (QĐ-ITL-109 giữ) |
| Agent | job theo lô (J1 · J2) · A3 đề xuất 3 khối hd · cdt1 · pay_type + đo (A1 · A2) · G1 (G1) | svc_start/end (đợt 2) · id_payee · invoice (⛔ agent) · G2+ |
| Người | F10 đọc · sửa (R1a · R1b · R2) · danh tính + vai (Q1) · ký lô/kỳ (K1) | maker-checker (C4 B) |
| Ra | ITL adjust CSV khuôn R:AT (O1) · CCR ngày + IX.CCR (O2a · O2b) | ghi ngược Sheets (QĐ-ITL-34) · PDF |

### 1.1b Màn dự kiến → bước (AP v3.2.1 §4.5.4)

| Màn (Figure) | UF-3 | Bước FE | Bước BE nuôi nó |
|---|---|---|---|
| Bản đồ màn (4.5.4.1) | 3.1–3.9 | T4 (đổi tab ④) · R1b (thêm tab ⑦) | — |
| F04 › Tải lô (4.5.4.2-a) | 3.1–3.3 | T4 | T1 · T3 |
| F04 › Nạp (4.5.4.2-b) | 3.4 | T4b | T2 · T5 · H1 · P1 |
| F04 › Agent chạy (4.5.4.3) | 3.5 | J2 (nút) · J3 | J1 · A1 |
| F10 › Kết quả · sửa (4.5.4.4-a) | 3.6–3.7 | R1b · R2 (nút + hộp Sửa…) | R1a · R2 · G1 |
| F10 › Duyệt (4.5.4.4-b) | 3.8 | K1 (phân đoạn Duyệt) | K1 · Q1 |
| F10 › Đầu ra (4.5.4.5) | 3.9 | O3 | O1 · O2a · O2b |

### 1.2 Câu cho Dev / Test — mỗi câu có khuyến nghị

| Mã | Câu | Khuyến nghị | Chặn |
|---|---|---|---|
| D1 | Trần thân yêu cầu Cloud Run (32 MiB HTTP/1) vs tệp L1 một tháng | giữ T7 ≤ 20 MB/tệp; lớn hơn ⇒ tải từng tệp, cùng lô_id | T3 |
| D2 | Web gọi Job thế nào | SA của web có `roles/run.developer` thu hẹp ở job `fls-staging-chuoi` (`run.jobs.runWithOverrides`); cục bộ: bộ gọi giả cùng giao diện | J2 |
| D3 | `lo_id` nằm trên `fls_chup` hay bảng nối | cột null-được trên `fls_chup` (ảnh cũ null) — một di trú, truy ngược ảnh → lô một bước | T2 |
| D4 | CSV Google xuất có BOM / dấu phân cách theo locale | chấp nhận UTF-8 có/không BOM, chỉ dấu phẩy; khác ⇒ ĐỎ T7 kèm hướng dẫn xuất | T1 |
| D5 | Fixture | chỉ giá trị tổng hợp; tiêu đề đúng chữ đo; `quet_pii_repo` 0 (⛔ bản thô vào repo) | N0 |
| D6 | `fls_adjustment.actor` hiện có hàng mang email (UAT 01/10, QĐ-ITL-150) | từ Q1 trở đi actor = tên.người từ `fls_vai`; ⛔ sửa hàng cũ (chỉ-thêm) — ghi lại ở BG | Q1 |
| D7 | `nap_that` nằm ở `tools/` — `fls/` có được import không (`lint-imports`) | tách lõi thuần sang `fls/nap/` trong T5 nếu hợp đồng tầng cấm; xác minh đầu bước | T5 |

Câu cho **chủ** (C1–C8) ở AP v3.2.1 §4.5.5.4 và BG-392; bước chịu ảnh hưởng: C1 → A2 · C3 → J1 · C4 → Q1 · C5 → P1 · C6 → G1 · C7 → O2a · C8 → T1.

## 2. Dependency và lịch thực hiện

### 2.1 Cạnh phụ thuộc và wave

```
                   (gốc)  →  R0   wave 1
                      R0  →  N0   wave 2
                      N0  →  T1   wave 3
                      T1  →  T2   wave 4
                      T2  →  T3   wave 5
                      T3  →  T4   wave 6
                      T2  →  T5   wave 5
                      T5  →  J1   wave 6
                 J1 + T4  →  J2   wave 7
                 T4 + T5  →  T4b  wave 7
                      J2  →  J3   wave 8
                      J1  →  R1a  wave 7
                     R1a  →  R1b  wave 8
                     R1b  →  R2   wave 9
                   (gốc)  →  Q1   wave 1
                 R2 + Q1  →  K1   wave 10
                      K1  →  O1   wave 11
                      K1  →  O2a  wave 11
                     O2a  →  O2b  wave 12
                O1 + O2b  →  O3   wave 13
                      T5  →  H1   wave 6
                      T2  →  P1   wave 5
                      J1  →  A1   wave 7
                      A1  →  A2   wave 8
                 A2 + R2  →  G1   wave 10
T4b + J3 + K1 + O3 + H1 + P1 + G1  →  I1   wave 14
```

### 2.2 Bảng phân công

| Bước | Tên | Làn (owner) | Phụ thuộc | Wave | Tệp sở hữu | Ước lượng | AP | AC | Trạng thái | Review |
|---|---|---|---|---|---|---|---|---|---|---|
| **R0** | G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR (= WO-395, đang làm) | DATA | — | 1 | `tools/xuat_ri_csv.py`<br>`tools/chay_ri_thang.py` | 3–4 h | §4.5.2.1 · §4.5.4.3–4 · AP32_luong_co_ban.md §1–§4 | AC23 · AC21 (một tháng) | in_progress — WO-395 (isp/RI9) | R1 · R2 |
| **N0** | Bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật) | DATA | R0 | 2 | `tests/fixture/csv_lo/`<br>`tools/sinh_csv_mau.py`<br>`fls/nap_csv/khai_ho.py` | 2–3 h | §4.5.2.1 · §4.5.2.3 | AC13 · AC14 · AC18 | planned | R1 · R2 |
| **T1** | Soát CSV thuần T1–T8 (⛔ kho) | BE | N0 | 3 | `fls/nap_csv/soat.py`<br>`tests/nap_csv/test_soat.py` | 3–4 h | §4.5.2.3 | AC14 · AC18 | planned | R1 · R2 |
| **T2** | Lô + ảnh chỉ-thêm có vân tay | BE | T1 | 4 | `fls/db/migrations/0029_lo_csv.sql`<br>`fls/db/schema.py`<br>`fls/repo/lo_csv.py`<br>`tests/repo/test_lo_csv_pg.py` | 3–4 h | §4.5.2.4 | AC13 | planned | R1 · R2 |
| **T3** | API tải lô: xem trước → nạp → đọc | BE | T2 | 5 | `fls/api/bang_tuyen.py`<br>`fls/api/xu_ly.py`<br>`tests/api/test_lo_csv.py` | 3–4 h | §4.5.2 · UF-3.2–3.4 | AC13 · AC14 | planned | R1 · R2 |
| **T4** | F04 › Tải CSV — tải lô (Figure 4.5.4.2-a) + đổi tab ④ Nạp nguồn · F04 | FE | T3 | 6 | `fls/web/tep/man_f04.js`<br>`fls/web/tep/man_f04_csv.js`<br>`tests/web/test_f04_csv.py` | 3–4 h | §4.5.4.2 · Figure 4.5.4.2-a | AC12 · AC18 | planned | R1 · R2 |
| **T5** | Nạp lô → sổ: bank (L1 · dạng 7) + FPS (PM) | BE | T2 | 5 | `fls/nap_csv/nap_lo.py`<br>`tests/nap_csv/test_nap_lo_pg.py` | 3–4 h | §4.5.2.4 | AC13 | planned | R1 · R2 |
| **J1** | Job chạy chuỗi A1→A4 trên một lô | HẠ TẦNG | T5 | 6 | `fls/agent/chuoi_lo.py`<br>`fls/db/migrations/0030_agent_vong_lo.sql`<br>`tools/staging/12_chay_chuoi.sh`<br>`tests/agent/test_chuoi_lo.py` | 3–4 h | §4.5.3.1 | AC15 · AC23 | blocked — chờ gộp nhánh ngoài ISP | R1 · R2 |
| **J2** | Nút Chạy agent → tạo lượt + gọi Job | BE | J1, T4 | 7 | `fls/agent/goi_job.py`<br>`tests/api/test_lo_chay.py` | 2–3 h | §4.5.3.1 · UF-3.5 | AC15 | planned | R1 · R2 |
| **T4b** | F04 › Bước 2 Nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư (Figure 4.5.4.2-b) | FE | T4, T5 | 7 | `fls/web/tep/man_f04_nap.js`<br>`tests/web/test_f04_nap.py` | 2–3 h | §4.5.4.2 · Figure 4.5.4.2-b · UF-3.4 | AC13 · AC14 | planned | R1 · R2 |
| **J3** | F04 › Bước 3 Agent chạy — dòng thời gian A1→A4, USD có nhãn nguồn, trần, ca phải-người (Figure 4.5.4.3) | FE | J2 | 8 | `fls/web/tep/man_f04_agent.js`<br>`tests/web/test_f04_agent.py` | 3–4 h | §4.5.4.3 · Figure 4.5.4.3 · UF-3.5 | AC15 | planned | R1 · R2 |
| **R1a** | Tuyến đọc kết quả lô theo khối (engine \| agent \| người) | BE | J1 | 7 | `fls/repo/ket_qua_lo.py`<br>`tests/repo/test_ket_qua_lo_pg.py` | 3–4 h | §4.5.4.4 | AC17 | planned | R1 · R2 |
| **R1b** | F10 › Kết quả · sửa (chỉ đọc) — Figure 4.5.4.4-a + tab ⑦ Duyệt lô · F10 | FE | R1a | 8 | `fls/web/tep/man_f10.js`<br>`tests/web/test_f10.py` | 3–4 h | §4.5.4.4 · Figure 4.5.4.4-a | AC12 · AC17 | planned | R1 · R2 |
| **R2** | Nhận · Sửa · Bỏ từ F10 qua lớp sửa có actor | BE | R1b | 9 | `tests/api/test_lo_sua.py` | 3–4 h | §4.5.4.4 · Figure 4.5.4.4-a (rail + hộp Sửa…) · UF-3.7 | AC16 | planned | R1 · R2 |
| **Q1** | Danh tính IAP + hai vai (thay O11) | HẠ TẦNG | — | 1 | `fls/api/danh_tinh.py`<br>`fls/db/migrations/0032_vai.sql`<br>`tests/api/test_danh_tinh.py` | 3–4 h | §4.5.4.4 · C4 | AC12 · AC19 | ready · chờ câu chủ | R1 · R2 |
| **K1** | Ký lô · Ký kỳ (BE + phân đoạn Duyệt — Figure 4.5.4.4-b) | BE | R2, Q1 | 10 | `fls/repo/ky_lo.py`<br>`fls/db/migrations/0033_ky_lo.sql`<br>`tests/repo/test_ky_lo_pg.py` | 3–4 h | §4.5.4.4 · Figure 4.5.4.4-b · UF-3.8 | AC19 | planned | R1 · R2 |
| **O1** | Xuất ITL adjust CSV khuôn ITL Ledge R:AT | BE | K1 | 11 | `fls/xuat/itl_adjust.py`<br>`tests/xuat/test_itl_adjust.py` | 3–4 h | §4.5.4.5 · UF-3.9 | AC20 | planned | R1 · R2 |
| **O2a** | CCR ngày: ma trận Accounting + DIF khi có Treasury | BE | K1 | 11 | `fls/bao_cao/ccr_ngay.py`<br>`tests/bao_cao/test_ccr_ngay.py` | 3–4 h | §4.5.4.5 | AC20 | planned · chờ câu chủ | R1 · R2 |
| **O2b** | IX.CCR bản ký theo ngày + nút F10 | BE | O2a | 12 | `tests/api/test_ccr_ky.py` | 2–3 h | §4.5.4.5 | AC20 | planned | R1 · R2 |
| **O3** | F10 › Đầu ra — xem khuôn R:AT + CCR ngày có DIF + nút tải/ký (Figure 4.5.4.5) | FE | O1, O2b | 13 | `fls/web/tep/man_f10_dau_ra.js`<br>`tests/web/test_f10_dau_ra.py` | 3–4 h | §4.5.4.5 · Figure 4.5.4.5 · UF-3.9 | AC20 | planned | R1 · R2 |
| **H1** | Adapter H1000 qua bộ đọc L1 (bỏ ID Payee) | DATA | T5 | 6 | `tests/nap_csv/test_nap_h1000_pg.py` | 3–4 h | §4.5.2.4 · §4.5 PR.HR | AC13 | planned | R1 · R2 |
| **P1** | PLT: nhận + lưu tệp, ⛔ nạp sổ | BE | T2 | 5 | `tests/nap_csv/test_plt_luu.py` | 1–2 h | §4.5.2.4 · C5 | AC13 | planned · chờ câu chủ | R1 · R2 |
| **A1** | A3 đề xuất ô hd · cdt1 · pay_type có lý do · độ tin · nguồn | BE | J1 | 7 | `fls/agent/skill/A3_SI_ITL/05_de_xuat_o.md`<br>`tests/agent/test_de_xuat_o.py` | 3–4 h | §4.5.3.2 · §4.5.3.3 | AC17 · AC21 | blocked — chờ gộp nhánh ngoài ISP | R1 · R2 |
| **A2** | Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối) | DATA | A1 | 8 | `tools/chay_thang_voi.py`<br>`tests/tools/test_chay_thang_de_xuat.py` | 3–4 h | §4.5.3.2 · AC21 | AC21 | blocked — chờ gộp nhánh ngoài ISP | R1 · R2 |
| **G1** | Bật G1 trên staging + nhãn Nhận/Sửa/Bỏ vào phép đo | BE | A2, R2 | 10 | `tests/repo/test_muc_g.py` | 2–3 h | §4.5.3.4 · C6 | AC21 | planned · chờ câu chủ | R1 · R2 |
| **I1** | Tích hợp cuối UF-3.1 → 3.9 trên kho test | BE | T4b, J3, K1, O3, H1, P1, G1 | 14 | `tests/tich_hop/test_uf3.py` | 3–4 h | §4.5.5 · AC12–AC23 | AC12–AC20 · AC23 | planned | R1 · R2 |

## 3. Các bước

## Step 0 · R0 — G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR (= WO-395, đang làm)

**Traceability:** AP v3.2.1 §4.5.2.1 · §4.5.4.3–4 · AP32_luong_co_ban.md §1–§4 · AC23 · AC21 (một tháng).  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** không có.  
**Ownership:** R0 · làn DATA · wave 1 · tệp: `tools/xuat_ri_csv.py`, `tools/chay_ri_thang.py` · review R1 + R2 (fls-test).

### 1. Step name

G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR (= WO-395, đang làm)

### 2. Goal

`tools/xuat_ri_csv.py` xuất 4 CSV (bank · P100/FPS · H1000 · PLT) đúng lược đồ `AP32_luong_co_ban.md` §1; `tools/chay_ri_thang.py --thang 2026-09` chạy chuỗi agent CÁCH LY (chỉ 4 CSV + config ≤ tháng) ra `ITL_ADJUST_2026-09.csv` + `CCR_2026-09.csv` theo khuôn §2 để chủ so tay với kế toán.

### 3. Scope

- **Gồm:** phiếu WO-395 (orchestrator 30/11, nhánh `isp/RI9`) — ISP chỉ ghi nó làm gốc đường găng: lược đồ + khuôn đầu ra mà N0 · T1 · O1 · O2a dùng lại
- **Ngoài:** màn · ký · lô trong kho (các bước sau)
- **Khái niệm mới:** cách ly đầu vào chống overfit (AC23)
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: `tools/xuat_ri_csv.py` · `tools/chay_ri_thang.py` (sở hữu bởi WO-395, ⛔ bước khác chạm). FE: N/A (G0 bằng lệnh).

### 5. Preconditions

WO-395 đã phát · SA chỉ-đọc ở máy chủ chạy. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- R0-1 · 4 CSV xuất có tiêu đề = §1 (đếm cột có tên)
- R0-2 · chạy trong thư mục rỗng chỉ có 4 CSV + kho config ⇒ chạy được; tệp mở ngoài danh sách = 0 (AC23)
- R0-3 · đầu ra đúng khuôn §2 (A–R + S–AT · CCR có hàng DIF hoặc 'chưa đo')
- R0-4 · so đáp án ở tiến trình riêng, sau khi đầu ra đã ghi

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

2 công cụ + 2 tệp đầu ra tháng 9 (ngoài repo — giá trị thật).

### 8. Exit criteria

- theo BG/KQ của WO-395; ISP này chỉ dùng hợp đồng lược đồ + khuôn đã chứng minh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** R0-1, R0-2, R0-3, R0-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tools/xuat_ri_csv.py`, `tools/chay_ri_thang.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** màn · ký · lô trong kho (các bước sau); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 0 · R0 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 1 · N0 — Bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật)

**Traceability:** AP v3.2.1 §4.5.2.1 · §4.5.2.3 · AC13 · AC14 · AC18.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** R0.  
**Ownership:** N0 · làn DATA · wave 2 · tệp: `tests/fixture/csv_lo/`, `tools/sinh_csv_mau.py`, `fls/nap_csv/khai_ho.py` · review R1 + R2 (fls-test).

### 1. Step name

Bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật)

### 2. Goal

`tests/fixture/csv_lo/` có 4 tệp hợp lệ (bank L1 38 cột · bank dạng 7 · PM 28 · H1000 37) + 1 tệp PLT 30 cột + 8 tệp cài lỗi (mỗi luật T1–T8 một), tiêu đề đúng chữ đo 30/11, giá trị TỔNG HỢP; một bài canh đếm tiêu đề khớp bản khai.

### 3. Scope

- **Gồm:** sinh tệp bằng script từ bản khai tiêu đề (AP §4.5.2.1) + giá trị giả tất định; bản khai vân tay tiêu đề `fls/nap_csv/khai_ho.py` (dữ liệu, ⛔ logic)
- **Ngoài:** đọc Sheets (đã đo ở AP) · giá trị thật (CẤM)
- **Khái niệm mới:** không có — chỉ fixture
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: `tests/fixture/csv_lo/*` · `tools/sinh_csv_mau.py` · `fls/nap_csv/khai_ho.py`. FE/BE: N/A (fixture).

### 5. Preconditions

AP v3.2.1 §4.5.2.1 (tên cột đo) · `quet_pii_repo` chạy được. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N0-1 · mỗi tệp hợp lệ: số cột có tên = bản khai (L1 36/38 · dạng 7 7/7 · PM 28/28 · H1000 37/37 · PLT 30/30) — pytest, đỏ trước vì chưa có tệp
- N0-2 · 8 tệp lỗi, mỗi tệp đúng một khiếm khuyết khai trong tên tệp — pytest
- N0-3 · `quet_pii_repo` = 0 trên thư mục fixture

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

16 tệp fixture + bản khai họ + script sinh lại tất định.

### 8. Exit criteria

- N0-1…3 xanh; sinh lại 2 lần ⇒ cùng sha256
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** N0-1, N0-2, N0-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/fixture/csv_lo/`, `tools/sinh_csv_mau.py`, `fls/nap_csv/khai_ho.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** đọc Sheets (đã đo ở AP) · giá trị thật (CẤM); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 1 · N0 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 2 · T1 — Soát CSV thuần T1–T8 (⛔ kho)

**Traceability:** AP v3.2.1 §4.5.2.3 · AC14 · AC18.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** N0.  
**Ownership:** T1 · làn BE · wave 3 · tệp: `fls/nap_csv/soat.py`, `tests/nap_csv/test_soat.py` · review R1 + R2 (fls-test).

### 1. Step name

Soát CSV thuần T1–T8 (⛔ kho)

### 2. Goal

`soat_tep(bytes) → BaoCaoSoat` trả họ nhận ra + danh sách (luật, họ, số dòng/cột) đúng cho 4 tệp hợp lệ (0 ĐỎ) và 8 tệp lỗi (đúng 1 luật mỗi tệp).

### 3. Scope

- **Gồm:** tìm hàng tiêu đề trong 10 hàng đầu bằng vân tay · nhận họ · bỏ cột `PM_COT_RIENG_TU` TRƯỚC khi đọc giá trị · kiểu/kỳ/trùng trong tệp · trần kích thước
- **Ngoài:** trùng với kho (T2) · ghi ảnh
- **Khái niệm mới:** đọc CSV tải lên (một khái niệm)
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/nap_csv/soat.py` (thuần, ⛔ import `fls.db`). DB/FE: N/A.

### 5. Preconditions

N0 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- T1-1 · 4 tệp hợp lệ ⇒ 0 ĐỎ, họ đúng
- T1-2 · 8 tệp lỗi ⇒ mỗi tệp đúng luật khai (T1 0 họ / ≥2 họ · T2 cột cấm · … · T8 thiếu FPS)
- T1-3 · cột `Email Address`: giá trị ⛔ xuất hiện ở bất kỳ trường nào của BaoCaoSoat (bài canh chuỗi)
- T1-4 · hàng tiêu đề ở hàng 3 (L1) và hàng 7 (PLT) đều tìm ra; ⛔ tìm thấy ⇒ ĐỎ T1 (Đ5)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module thuần + 4 nhóm bài.

### 8. Exit criteria

- T1-1…4 xanh; cổng được chứng minh ĐỎ: xoá luật T2 ⇒ T1-3 đỏ, trả nguyên
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T1-1, T1-2, T1-3, T1-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/soat.py`, `tests/nap_csv/test_soat.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** trùng với kho (T2) · ghi ảnh; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 2 · T1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 3 · T2 — Lô + ảnh chỉ-thêm có vân tay

**Traceability:** AP v3.2.1 §4.5.2.4 · AC13.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T1.  
**Ownership:** T2 · làn BE · wave 4 · tệp: `fls/db/migrations/0029_lo_csv.sql`, `fls/db/schema.py`, `fls/repo/lo_csv.py`, `tests/repo/test_lo_csv_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Lô + ảnh chỉ-thêm có vân tay

### 2. Goal

`tao_lo(tep[], ky, actor)` ghi `fls_lo` + ảnh lằn `CSV-*` trong `fls_chup*`; gọi lại cùng tệp ⇒ trả lô cũ `khong_doi`, 0 dòng mới.

### 3. Scope

- **Gồm:** di trú `0029_lo_csv.sql` (`fls_lo`: lo_id · ky · actor · trang_thai · van_tay; `fls_chup.lo_id` cột mới, null với ảnh cũ) · lằn CSV-BANK/FPS/H1000/PLT
- **Ngoài:** nạp sổ (T5) · API (T3)
- **Khái niệm mới:** persistence của lô
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DB: `fls/db/migrations/0029_lo_csv.sql` · `fls/db/schema.py`. BE: `fls/repo/lo_csv.py`. FE: N/A.

### 5. Preconditions

T1 done · PG test :5433 · quyết D3. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- T2-1 · lô mới ⇒ 1 `fls_lo` + n ảnh, dòng ảnh = dòng tệp theo họ
- T2-2 · cùng vân tay ⇒ `khong_doi`, Δ dòng = 0 ở `fls_lo` · `fls_chup*`
- T2-3 · actor rỗng ⇒ lỗi có tên, 0 dòng
- T2-4 · `pg_verify` xanh; ERD/golden sinh lại

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

di trú 0029 + repo + ERD/golden sinh lại.

### 8. Exit criteria

- T2-1…4 xanh · `python -m fls.db.pg_migrate` xanh · `lint-imports` 11 hợp đồng
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T2-1, T2-2, T2-3, T2-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/db/migrations/0029_lo_csv.sql`, `fls/db/schema.py`, `fls/repo/lo_csv.py`, `tests/repo/test_lo_csv_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** nạp sổ (T5) · API (T3); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 3 · T2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 4 · T3 — API tải lô: xem trước → nạp → đọc

**Traceability:** AP v3.2.1 §4.5.2 · UF-3.2–3.4 · AC13 · AC14.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T2.  
**Ownership:** T3 · làn BE · wave 5 · tệp: `fls/api/bang_tuyen.py`, `fls/api/xu_ly.py`, `tests/api/test_lo_csv.py` · review R1 + R2 (fls-test).

### 1. Step name

API tải lô: xem trước → nạp → đọc

### 2. Goal

`POST /lo/xem-truoc` (multipart) trả BaoCaoSoat; `POST /lo` ghi lô khi 0 ĐỎ; `GET /lo/{id}` trả họ · số dòng · trạng thái; chế độ `doc` ⇒ 403.

### 3. Scope

- **Gồm:** 3 tuyến trong `bang_tuyen.py` · actor từ token · trần kích thước trước khi đọc thân
- **Ngoài:** nạp sổ · nút chạy agent
- **Khái niệm mới:** không có (dùng T1 · T2)
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/api/bang_tuyen.py` · `fls/api/xu_ly.py`. DB: dùng T2. FE: N/A (T4).

### 5. Preconditions

T2 done · quyết D1 (trần multipart Cloud Run). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- T3-1 · xem trước 4 tệp ⇒ 200 + 0 ĐỎ, ⛔ ghi
- T3-2 · nạp ⇒ 201 lo_id; nạp lại ⇒ 200 `khong_doi`
- T3-3 · tệp có ĐỎ ⇒ 422 tên luật, 0 dòng
- T3-4 · chế độ `doc` ⇒ 403
- T3-5 · `soi_bang_tuyen` = số tuyến + 3

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

3 tuyến + bài API.

### 8. Exit criteria

- T3-1…5 xanh · `tools/soi_bang_tuyen.py` xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T3-1, T3-2, T3-3, T3-4, T3-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/api/bang_tuyen.py`, `fls/api/xu_ly.py`, `tests/api/test_lo_csv.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** nạp sổ · nút chạy agent; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 4 · T3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 5 · T4 — F04 › Tải CSV — tải lô (Figure 4.5.4.2-a) + đổi tab ④ Nạp nguồn · F04

**Traceability:** AP v3.2.1 §4.5.4.2 · Figure 4.5.4.2-a · AC12 · AC18.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T3.  
**Ownership:** T4 · làn FE · wave 6 · tệp: `fls/web/tep/man_f04.js`, `fls/web/tep/man_f04_csv.js`, `tests/web/test_f04_csv.py` · review R1 + R2 (fls-test).

### 1. Step name

F04 › Tải CSV — tải lô (Figure 4.5.4.2-a) + đổi tab ④ Nạp nguồn · F04

### 2. Goal

F04 có thẻ `Tải CSV`: kéo-thả/`Chọn tệp…` → họ nhận ra → bảng báo cáo soát → `Nạp lô` → lô # ĐÃ NẠP; ĐỎ khoá nút.

### 3. Scope

- **Gồm:** `man_f04.js` thêm thẻ Tải CSV đúng Figure 4.5.4.2-a (vùng thả · 4 họ · bảng tệp + chip luật · dòng 🔒) + đổi nhãn tab `④ Nạp sao kê · F04` → `④ Nạp nguồn · F04`; thẻ `Đọc sheet R |` giữ nguyên
- **Ngoài:** Bước 2 Nạp (T4b) · nút Chạy agent (J2)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

FE: `fls/web/tep/man_f04.js` (+ `man_f04_csv.js`). BE: tuyến T3.

### 5. Preconditions

T3 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- T4-1 · Playwright: thả 4 tệp mẫu ⇒ 4 hàng họ XANH
- T4-2 · thả tệp T2 ⇒ hàng luật 'cột cấm đã bỏ', ⛔ chuỗi email trên DOM
- T4-3 · ĐỎ ⇒ `Nạp lô` disabled + tên luật
- T4-4 · nạp lại ⇒ 'không đổi'
- T4-5 · thẻ cũ vẫn qua bài F04 hiện có

### 7. Expected artifacts

thẻ mới + 5 bài headless.

### 8. Exit criteria

- T4-1…5 xanh · bài F04 cũ xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T4-1, T4-2, T4-3, T4-4, T4-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f04.js`, `fls/web/tep/man_f04_csv.js`, `tests/web/test_f04_csv.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** Bước 2 Nạp (T4b) · nút Chạy agent (J2); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 5 · T4 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 6 · T5 — Nạp lô → sổ: bank (L1 · dạng 7) + FPS (PM)

**Traceability:** AP v3.2.1 §4.5.2.4 · AC13.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T2.  
**Ownership:** T5 · làn BE · wave 5 · tệp: `fls/nap_csv/nap_lo.py`, `tests/nap_csv/test_nap_lo_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Nạp lô → sổ: bank (L1 · dạng 7) + FPS (PM)

### 2. Goal

`nap_lo(lo_id)` đưa ảnh CSV vào `fls_itl` / `fls_reject` / `fls_pm_line` qua đúng bộ đọc của `nap_that`; chạy lại ⇒ `bo_qua_trung` = số dòng, 0 dòng mới.

### 3. Scope

- **Gồm:** bộ chuyển ảnh CSV → lưới mà `nap_that.chay_that` nhận · dạng 7 cột map vào cột 0–6 của L1
- **Ngoài:** H1000 (H1) · PLT (P1)
- **Khái niệm mới:** không có (đường nạp có sẵn)
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/nap_csv/nap_lo.py` gọi `tools/nap_that` lõi (cần tách hàm thuần nếu đang ở tools — xác minh). DB: `fls_itl` chỉ-thêm.

### 5. Preconditions

T2 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- T5-1 · lô mẫu ⇒ dòng sổ = dòng canon của tệp, dòng loại có lý do
- T5-2 · chạy lại ⇒ Δ `fls_itl` = 0, `bo_qua_trung` = n
- T5-3 · `Email Address` ⛔ có ở bất kỳ bảng nào (đếm cột `information_schema` + quét giá trị mẫu)
- T5-4 · dạng 7 và dạng L1 cùng giao dịch ⇒ cùng `content_key`

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module nạp lô + bài PG.

### 8. Exit criteria

- T5-1…4 xanh · `pytest` toàn bộ xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T5-1, T5-2, T5-3, T5-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/nap_lo.py`, `tests/nap_csv/test_nap_lo_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** H1000 (H1) · PLT (P1); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 6 · T5 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 7 · J1 — Job chạy chuỗi A1→A4 trên một lô

**Traceability:** AP v3.2.1 §4.5.3.1 · AC15 · AC23.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T5.  
**Ownership:** J1 · làn HẠ TẦNG · wave 6 · tệp: `fls/agent/chuoi_lo.py`, `fls/db/migrations/0030_agent_vong_lo.sql`, `tools/staging/12_chay_chuoi.sh`, `tests/agent/test_chuoi_lo.py` · review R1 + R2 (fls-test).

### 1. Step name

Job chạy chuỗi A1→A4 trên một lô

### 2. Goal

`python -m fls.agent.chuoi_lo --lo <id>` (entrypoint Job) chạy A1→A4 trên đúng lô, ghi `fls_agent_vong(lo_id, trang_thai CHO→CHAY→XONG|LOI(bước), usd)`; chạy lại ⇒ lượt mới.

### 3. Scope

- **Gồm:** tham số `--lo` cho Job `fls-staging-chuoi` (WO-387) · cột `lo_id` trên `fls_agent_vong` (WO-383) · trần USD
- **Ngoài:** nút web (J2) · đề xuất ô (A1)
- **Khái niệm mới:** async job theo lô
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/agent/chuoi_lo.py`. DB: di trú `0030_agent_vong_lo.sql`. HẠ TẦNG: `tools/staging/12_chay_chuoi.sh --lo`.

### 5. Preconditions

T5 done · WO-383 + WO-387 đã gộp (ngoài ISP này) · mô hình GIẢ cho test. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- J1-1 · lô mẫu + mô hình GIẢ ⇒ XONG, 4 gói
- J1-2 · A2 ném lỗi ⇒ LOI(A2), các gói trước giữ
- J1-3 · vượt trần ⇒ LOI(tran_usd)
- J1-4 · ⛔ dữ liệu đáp án trong lời gọi (đếm dấu, như WO-375 AC-4)
- J1-5 · cách ly: job chỉ đọc ảnh của lô + config hiệu lực ≤ kỳ; mở `tests/fixture/**` hoặc đáp án ⇒ ĐỎ (AC23)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

entrypoint + di trú + script staging.

### 8. Exit criteria

- J1-1…4 xanh với GIẢ; chủ chạy `12_chay_chuoi.sh --lo --kiem` trên staging (ngoài phiên cloud)
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** J1-1, J1-2, J1-3, J1-4, J1-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/agent/chuoi_lo.py`, `fls/db/migrations/0030_agent_vong_lo.sql`, `tools/staging/12_chay_chuoi.sh`, `tests/agent/test_chuoi_lo.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** nút web (J2) · đề xuất ô (A1); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 7 · J1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 8 · J2 — Nút Chạy agent → tạo lượt + gọi Job

**Traceability:** AP v3.2.1 §4.5.3.1 · UF-3.5 · AC15.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** J1, T4.  
**Ownership:** J2 · làn BE · wave 7 · tệp: `fls/agent/goi_job.py`, `tests/api/test_lo_chay.py` · review R1 + R2 (fls-test).

### 1. Step name

Nút Chạy agent → tạo lượt + gọi Job

### 2. Goal

`POST /lo/{id}/chay` tạo `fls_agent_vong` CHO và gọi API Cloud Run Job (cục bộ: tiến trình con giả), trả 202 ngay; F04 hiện CHO → CHAY → XONG bằng thăm dò `GET /lo/{id}`.

### 3. Scope

- **Gồm:** tuyến + bộ gọi Job có giao diện để thay giả · nút + thanh trạng thái F04
- **Ngoài:** F10
- **Khái niệm mới:** không có (J1)
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/api/bang_tuyen.py` · `fls/agent/goi_job.py`. FE: `man_f04_csv.js`. HẠ TẦNG: quyền `run.jobs.runWithOverrides` (D2).

### 5. Preconditions

J1 · T4 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- J2-1 · ⛔ bank+FPS (T8) ⇒ 409 lý do
- J2-2 · trả 202 < 2 s với Job giả chạy 30 s
- J2-3 · chế độ `doc` ⇒ 403

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- J2-4 · Playwright: bấm ⇒ thanh CHO→XONG với Job giả

### 7. Expected artifacts

tuyến + nút.

### 8. Exit criteria

- J2-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** J2-1, J2-2, J2-3, J2-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/agent/goi_job.py`, `tests/api/test_lo_chay.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** F10; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 8 · J2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 9 · T4b — F04 › Bước 2 Nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư (Figure 4.5.4.2-b)

**Traceability:** AP v3.2.1 §4.5.4.2 · Figure 4.5.4.2-b · UF-3.4 · AC13 · AC14.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T4, T5.  
**Ownership:** T4b · làn FE · wave 7 · tệp: `fls/web/tep/man_f04_nap.js`, `tests/web/test_f04_nap.py` · review R1 + R2 (fls-test).

### 1. Step name

F04 › Bước 2 Nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư (Figure 4.5.4.2-b)

### 2. Goal

Sau `Nạp lô`, F04 hiện thanh tiến độ job nạp, bảng họ × (dòng tệp · dòng ảnh · vào sổ · trùng bỏ qua · loại) + hàng Σ, thẻ tệp bị từ chối có tên luật, dòng riêng tư, và nút `Chạy agent`.

### 3. Scope

- **Gồm:** phần Bước 2 của `man_f04_csv.js` + thăm dò `GET /lo/{id}`
- **Ngoài:** dòng thời gian agent (J3)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

FE: `fls/web/tep/man_f04_nap.js`. BE: `GET /lo/{id}` (T3) mở rộng số đếm theo họ (T5).

### 5. Preconditions

T4 · T5 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- T4b-1 · Playwright lô mẫu ⇒ bảng 4 họ + Σ khớp số đếm API
- T4b-2 · nạp lại ⇒ dòng 'không đổi'
- T4b-3 · tệp ĐỎ ⇒ thẻ từ chối có tên luật
- T4b-4 · ⛔ chuỗi email trên DOM

### 7. Expected artifacts

phần màn + bài.

### 8. Exit criteria

- T4b-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T4b-1, T4b-2, T4b-3, T4b-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f04_nap.js`, `tests/web/test_f04_nap.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** dòng thời gian agent (J3); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 9 · T4b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 10 · J3 — F04 › Bước 3 Agent chạy — dòng thời gian A1→A4, USD có nhãn nguồn, trần, ca phải-người (Figure 4.5.4.3)

**Traceability:** AP v3.2.1 §4.5.4.3 · Figure 4.5.4.3 · UF-3.5 · AC15.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** J2.  
**Ownership:** J3 · làn FE · wave 8 · tệp: `fls/web/tep/man_f04_agent.js`, `tests/web/test_f04_agent.py` · review R1 + R2 (fls-test).

### 1. Step name

F04 › Bước 3 Agent chạy — dòng thời gian A1→A4, USD có nhãn nguồn, trần, ca phải-người (Figure 4.5.4.3)

### 2. Goal

F04 hiện bốn hộp A1–A4 (trạng thái · thời gian · token · USD + nhãn nguồn), thanh chi phí so trần, thẻ ca phải-để-người theo dạng D · E · F · L3, nhật ký job, `Chạy lại` và `Mở Duyệt lô →` mở đúng điều kiện.

### 3. Scope

- **Gồm:** `GET /lo/{id}/vong/{n}` (đọc `fls_agent_vong` · `fls_agent_goi`) + màn
- **Ngoài:** F10
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

FE: `fls/web/tep/man_f04_agent.js`. BE: tuyến đọc lượt (repo WO-383 + cột lo_id J1).

### 5. Preconditions

J2 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- J3-1 · tuyến đọc lượt trả 4 hộp + số ca phải-người theo dạng

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- J3-2 · Playwright với Job giả: CHỜ→ĐANG CHẠY→XONG
- J3-3 · LỖI(A2) ⇒ hộp đỏ + Chạy lại mở
- J3-4 · nhãn nguồn USD có ở mọi hộp mô hình

### 7. Expected artifacts

tuyến + màn + bài.

### 8. Exit criteria

- J3-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** J3-1, J3-2, J3-3, J3-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f04_agent.js`, `tests/web/test_f04_agent.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** F10; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 10 · J3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 11 · R1a — Tuyến đọc kết quả lô theo khối (engine | agent | người)

**Traceability:** AP v3.2.1 §4.5.4.4 · AC17.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** J1.  
**Ownership:** R1a · làn BE · wave 7 · tệp: `fls/repo/ket_qua_lo.py`, `tests/repo/test_ket_qua_lo_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Tuyến đọc kết quả lô theo khối (engine | agent | người)

### 2. Goal

`GET /lo/{id}/o?khoi=hd&loc=can_nguoi` trả mỗi ô: engine (giá trị, nguồn) · agent (giá trị, lý do, độ tin, lượt) · người (`fls_sua_tay`) · cờ phải-người.

### 3. Scope

- **Gồm:** view/truy vấn ghép `fls_itl` × `fls_agent_goi` × `fls_sua_tay` theo lô
- **Ngoài:** ghi
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/repo/ket_qua_lo.py` · tuyến. DB: view `fls_o_lo` (di trú 0031) nếu cần.

### 5. Preconditions

J1 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- R1a-1 · ô engine đã điền ⇒ agent rỗng (agent ⛔ đè)
- R1a-2 · ô phải-người ⇒ agent rỗng + cờ
- R1a-3 · ô đề xuất thiếu lý do/độ tin/nguồn = 0 (AC17)
- R1a-4 · phân trang ổn định

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

tuyến + repo.

### 8. Exit criteria

- R1a-1…4 xanh · `soi_bang_tuyen` xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** R1a-1, R1a-2, R1a-3, R1a-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/repo/ket_qua_lo.py`, `tests/repo/test_ket_qua_lo_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** ghi; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 11 · R1a và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 12 · R1b — F10 › Kết quả · sửa (chỉ đọc) — Figure 4.5.4.4-a + tab ⑦ Duyệt lô · F10

**Traceability:** AP v3.2.1 §4.5.4.4 · Figure 4.5.4.4-a · AC12 · AC17.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** R1a.  
**Ownership:** R1b · làn FE · wave 8 · tệp: `fls/web/tep/man_f10.js`, `tests/web/test_f10.py` · review R1 + R2 (fls-test).

### 1. Step name

F10 › Kết quả · sửa (chỉ đọc) — Figure 4.5.4.4-a + tab ⑦ Duyệt lô · F10

### 2. Goal

F10 hiện ba cột engine · agent · người theo khối, lọc `cần người`, `ⓘ lý do`, bấm dòng mở truy ngược.

### 3. Scope

- **Gồm:** `man_f10.js` dựng trên `man_agent.js` (WO-383) · đăng ký mã F10 ở `06_SCREEN_SPEC` (fls-ba)
- **Ngoài:** nút ghi (R2)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

FE: `fls/web/tep/man_f10.js`. BE: R1a.

### 5. Preconditions

R1a done · mã F10 đăng ký. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- R1b-1 · Playwright: khối hd lô mẫu ⇒ đúng số ô cần người
- R1b-2 · ô phải-người ⛔ có nút Nhận
- R1b-3 · ⓘ hiện lý do + nguồn
- R1b-4 · phím (theo khuôn F02)

### 7. Expected artifacts

màn + bài.

### 8. Exit criteria

- R1b-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** R1b-1, R1b-2, R1b-3, R1b-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f10.js`, `tests/web/test_f10.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** nút ghi (R2); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 12 · R1b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 13 · R2 — Nhận · Sửa · Bỏ từ F10 qua lớp sửa có actor

**Traceability:** AP v3.2.1 §4.5.4.4 · Figure 4.5.4.4-a (rail + hộp Sửa…) · UF-3.7 · AC16.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** R1b.  
**Ownership:** R2 · làn BE · wave 9 · tệp: `tests/api/test_lo_sua.py` · review R1 + R2 (fls-test).

### 1. Step name

Nhận · Sửa · Bỏ từ F10 qua lớp sửa có actor

### 2. Goal

Ba nút ghi đúng một lời gọi `ghi_tay.py` mỗi cú (Nhận ⇒ giá trị agent `nguon=agent:<lượt>` · Sửa ⇒ giá trị người · Bỏ ⇒ nhãn từ chối, ô trống); F02 thấy cùng giá trị.

### 3. Scope

- **Gồm:** tuyến `POST /lo/{id}/o/{itl_id}/{khoi}` + nút FE
- **Ngoài:** ký
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: tuyến gọi `fls/repo/ghi_tay.py` (⛔ sửa lõi). FE: `man_f10.js`.

### 5. Preconditions

R1b done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- R2-1 · mỗi cú = 1 dòng `fls_adjustment` + 1 `fls_journal`
- R2-2 · 0 UPDATE/DELETE trên `fls_itl` (bẫy trigger test)
- R2-3 · Nhận ô phải-người ⇒ 409

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- R2-4 · sửa ở F10 ⇒ F02 cùng giá trị sau tải lại

### 7. Expected artifacts

tuyến + nút.

### 8. Exit criteria

- R2-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** R2-1, R2-2, R2-3, R2-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/api/test_lo_sua.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** ký; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 13 · R2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 14 · Q1 — Danh tính IAP + hai vai (thay O11)

**Traceability:** AP v3.2.1 §4.5.4.4 · C4 · AC12 · AC19.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** không có.  
**Ownership:** Q1 · làn HẠ TẦNG · wave 1 · tệp: `fls/api/danh_tinh.py`, `fls/db/migrations/0032_vai.sql`, `tests/api/test_danh_tinh.py` · review R1 + R2 (fls-test).

### 1. Step name

Danh tính IAP + hai vai (thay O11)

### 2. Goal

Actor = người thật từ header IAP qua bảng vai (`ke_toan` · `ke_toan_truong`); thiếu vai ⇒ chỉ đọc; ⛔ lưu email thô vào bảng nghiệp vụ.

### 3. Scope

- **Gồm:** bảng `fls_vai` (tên.người · vai · băm danh tính) · middleware đọc header IAP · cục bộ: header giả trong test
- **Ngoài:** danh sách người (chủ giữ)
- **Khái niệm mới:** auth theo vai
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/api/danh_tinh.py`. DB: di trú `0032_vai.sql`. HẠ TẦNG: `07_link_web.sh` bật truyền header.

### 5. Preconditions

C4 chủ chốt (khuyến nghị A) · D6. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- Q1-1 · header IAP hợp lệ + vai ⇒ actor = tên.người
- Q1-2 · không vai ⇒ ghi 403
- Q1-3 · email ⛔ xuất hiện ở `fls_adjustment.actor` (bài canh)
- Q1-4 · chế độ token cũ vẫn chạy cục bộ (tương thích)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

middleware + bảng vai.

### 8. Exit criteria

- Q1-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** Q1-1, Q1-2, Q1-3, Q1-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/api/danh_tinh.py`, `fls/db/migrations/0032_vai.sql`, `tests/api/test_danh_tinh.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** danh sách người (chủ giữ); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 14 · Q1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 15 · K1 — Ký lô · Ký kỳ (BE + phân đoạn Duyệt — Figure 4.5.4.4-b)

**Traceability:** AP v3.2.1 §4.5.4.4 · Figure 4.5.4.4-b · UF-3.8 · AC19.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** R2, Q1.  
**Ownership:** K1 · làn BE · wave 10 · tệp: `fls/repo/ky_lo.py`, `fls/db/migrations/0033_ky_lo.sql`, `tests/repo/test_ky_lo_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Ký lô · Ký kỳ (BE + phân đoạn Duyệt — Figure 4.5.4.4-b)

### 2. Goal

`Ký lô` (vai ke_toan) khoá khi còn ô cần người hoặc A4 ĐỎ; sửa sau ký ⇒ lô `CHUA_KY`; `Ký kỳ` chỉ `ke_toan_truong`, đòi mọi lô ký + ký tháng tỷ giá.

### 3. Scope

- **Gồm:** bảng `fls_ky_lo` chỉ-thêm (vân tay tập giá trị người) · tuyến + nút F10
- **Ngoài:** đầu ra
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/repo/ky_lo.py` · tuyến. DB: di trú 0033. FE: `man_f10.js`.

### 5. Preconditions

R2 · Q1 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- K1-1 · còn ô cần người ⇒ 409 đếm
- K1-2 · sửa sau ký ⇒ CHUA_KY, chữ ký cũ còn
- K1-3 · ke_toan ký kỳ ⇒ 403
- K1-4 · thiếu ký tháng FX ⇒ 409

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- K1-5 · nút khoá/mở đúng trạng thái

### 7. Expected artifacts

bảng + tuyến + nút.

### 8. Exit criteria

- K1-1…5 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** K1-1, K1-2, K1-3, K1-4, K1-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/repo/ky_lo.py`, `fls/db/migrations/0033_ky_lo.sql`, `tests/repo/test_ky_lo_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** đầu ra; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 15 · K1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 16 · O1 — Xuất ITL adjust CSV khuôn ITL Ledge R:AT

**Traceability:** AP v3.2.1 §4.5.4.5 · UF-3.9 · AC20.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** K1.  
**Ownership:** O1 · làn BE · wave 11 · tệp: `fls/xuat/itl_adjust.py`, `tests/xuat/test_itl_adjust.py` · review R1 + R2 (fls-test).

### 1. Step name

Xuất ITL adjust CSV khuôn ITL Ledge R:AT

### 2. Goal

`GET /ky/{ky}/itl-adjust.csv` (chỉ kỳ đã ký) trả khoá A–G + 28 cột 7 khối × (Classifying · Manual input · MID · Final); xuất lại ⇒ cùng sha256.

### 3. Scope

- **Gồm:** bộ xuất thuần + tuyến + nút F10
- **Ngoài:** ghi Sheets (QĐ-ITL-34)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/xuat/itl_adjust.py`. FE: nút.

### 5. Preconditions

K1 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- O1-1 · kỳ chưa ký ⇒ 409
- O1-2 · tiêu đề = khuôn `ITL Ledge` hàng 7–8 (bản khai)
- O1-3 · trên tháng bộ thử (fixture tổng hợp): mọi ô người chốt khớp
- O1-4 · tất định 2 lần

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

bộ xuất.

### 8. Exit criteria

- O1-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** O1-1, O1-2, O1-3, O1-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/xuat/itl_adjust.py`, `tests/xuat/test_itl_adjust.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** ghi Sheets (QĐ-ITL-34); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 16 · O1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 17 · O2a — CCR ngày: ma trận Accounting + DIF khi có Treasury

**Traceability:** AP v3.2.1 §4.5.4.5 · AC20.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** K1.  
**Ownership:** O2a · làn BE · wave 11 · tệp: `fls/bao_cao/ccr_ngay.py`, `tests/bao_cao/test_ccr_ngay.py` · review R1 + R2 (fls-test).

### 1. Step name

CCR ngày: ma trận Accounting + DIF khi có Treasury

### 2. Goal

`ccr_ngay(ky, ngay)` trả ma trận (pháp nhân × ngân hàng × tiền tệ) × ngày; có họ `2. CCR` ⇒ hàng DIF; thiếu ⇒ `DIF chưa đo` (⛔ 0).

### 3. Scope

- **Gồm:** tính từ sổ đã ký + họ thứ năm tuỳ chọn (cần T1 nhận họ `2. CCR` — thêm bản khai)
- **Ngoài:** bản ký (O2b)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/bao_cao/ccr_ngay.py` · bản khai họ CCR ở `khai_ho.py`.

### 5. Preconditions

K1 done · C7 chủ chốt. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- O2a-1 · fixture: DIF ≤ 1.000 mọi ô có Treasury
- O2a-2 · thiếu Treasury ⇒ 'chưa đo', ⛔ 0 (Đ5)
- O2a-3 · cài lệch 1.001 ⇒ ĐỎ có tên TK · ngày

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module + bài.

### 8. Exit criteria

- O2a-1…3 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** O2a-1, O2a-2, O2a-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/bao_cao/ccr_ngay.py`, `tests/bao_cao/test_ccr_ngay.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** bản ký (O2b); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 17 · O2a và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 18 · O2b — IX.CCR bản ký theo ngày + nút F10

**Traceability:** AP v3.2.1 §4.5.4.5 · AC20.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** O2a.  
**Ownership:** O2b · làn BE · wave 12 · tệp: `tests/api/test_ccr_ky.py` · review R1 + R2 (fls-test).

### 1. Step name

IX.CCR bản ký theo ngày + nút F10

### 2. Goal

`POST /report/ccr/{ngay}/sign` dùng cơ chế `ban_ky` (BANG=`IX.CCR`): ký lại ⇒ 409, ⛔ bản ⇒ 404; F10 `CCR ngày` tải bản + `Ký bản` (ke_toan_truong).

### 3. Scope

- **Gồm:** tái dùng `fls/cau_hinh/ban_ky.py` với bảng mới
- **Ngoài:** PDF
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/cau_hinh/ban_ky.py` (thêm hằng bảng) · tuyến. FE: nút.

### 5. Preconditions

O2a done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- O2b-1 · 409 / 404 như IX.TMP
- O2b-2 · người ký từ danh tính Q1

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- O2b-3 · nút chỉ hiện với ke_toan_truong

### 7. Expected artifacts

tuyến + nút.

### 8. Exit criteria

- O2b-1…3 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** O2b-1, O2b-2, O2b-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/api/test_ccr_ky.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** PDF; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 18 · O2b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 19 · O3 — F10 › Đầu ra — xem khuôn R:AT + CCR ngày có DIF + nút tải/ký (Figure 4.5.4.5)

**Traceability:** AP v3.2.1 §4.5.4.5 · Figure 4.5.4.5 · UF-3.9 · AC20.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** O1, O2b.  
**Ownership:** O3 · làn FE · wave 13 · tệp: `fls/web/tep/man_f10_dau_ra.js`, `tests/web/test_f10_dau_ra.py` · review R1 + R2 (fls-test).

### 1. Step name

F10 › Đầu ra — xem khuôn R:AT + CCR ngày có DIF + nút tải/ký (Figure 4.5.4.5)

### 2. Goal

Phân đoạn `Đầu ra` hiện xem trước ITL adjust đúng khuôn (A–R + S:AT, cột nguồn Final) + `Tải ITL adjust`; ma trận CCR ngày với hàng DIF (xanh/đỏ/‘chưa đo’) + `CCR ngày` + `Ký bản` theo vai.

### 3. Scope

- **Gồm:** phân đoạn Đầu ra trong `man_f10.js`
- **Ngoài:** PDF
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

FE: `fls/web/tep/man_f10_dau_ra.js`. BE: O1 · O2a · O2b.

### 5. Preconditions

O1 · O2b done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- O3-1 · kỳ chưa ký ⇒ hai thẻ 'chờ Ký kỳ', nút khoá
- O3-2 · DIF vượt ⇒ ô đỏ có tên TK · ngày
- O3-3 · thiếu 2. CCR ⇒ 'DIF chưa đo', ⛔ 0
- O3-4 · Ký bản chỉ hiện với ke_toan_truong

### 7. Expected artifacts

phân đoạn + bài.

### 8. Exit criteria

- O3-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** O3-1, O3-2, O3-3, O3-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f10_dau_ra.js`, `tests/web/test_f10_dau_ra.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** PDF; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 19 · O3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 20 · H1 — Adapter H1000 qua bộ đọc L1 (bỏ ID Payee)

**Traceability:** AP v3.2.1 §4.5.2.4 · §4.5 PR.HR · AC13.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T5.  
**Ownership:** H1 · làn DATA · wave 6 · tệp: `tests/nap_csv/test_nap_h1000_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Adapter H1000 qua bộ đọc L1 (bỏ ID Payee)

### 2. Goal

Tệp H1000 (NIS · PIT) nạp vào sổ qua bộ đọc L1 với bản khai bỏ cột 24; Σ Có = Σ Nợ mỗi đợt; tháng trùng · thiếu = 0 trên fixture.

### 3. Scope

- **Gồm:** bản khai H1000 + kiểm đợt (5 pháp nhân × 5 loại)
- **Ngoài:** báo cáo HR (Q3: ngoài GĐ1)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/nap_csv/nap_lo.py` (nhánh H1000) · `khai_ho.py`.

### 5. Preconditions

T5 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- H1-1 · fixture NIS + PIT ⇒ dòng sổ = dòng tệp
- H1-2 · cài lệch Σ Có ≠ Σ Nợ một đợt ⇒ ĐỎ tên đợt
- H1-3 · cột 0–23 trùng L1 ⇒ cùng hàm đọc (bài canh ⛔ chép luật)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

nhánh nạp + bài.

### 8. Exit criteria

- H1-1…3 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** H1-1, H1-2, H1-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/nap_csv/test_nap_h1000_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** báo cáo HR (Q3: ngoài GĐ1); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 20 · H1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 21 · P1 — PLT: nhận + lưu tệp, ⛔ nạp sổ

**Traceability:** AP v3.2.1 §4.5.2.4 · C5 · AC13.  
**Estimate:** 1–2 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T2.  
**Ownership:** P1 · làn BE · wave 5 · tệp: `tests/nap_csv/test_plt_luu.py` · review R1 + R2 (fls-test).

### 1. Step name

PLT: nhận + lưu tệp, ⛔ nạp sổ

### 2. Goal

Tệp PLT (30 cột MID 3 hoặc dạng thô khi chủ chỉ) được nhận họ, lưu ảnh lằn `CSV-PLT`, F04 ghi 'lưu, chưa nạp (C5)'.

### 3. Scope

- **Gồm:** bản khai PLT trong `khai_ho.py` (cả biến thể `Diễn OMCải`)
- **Ngoài:** nạp sổ PLT — chờ C5
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `khai_ho.py` · `lo_csv.py`.

### 5. Preconditions

T2 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- P1-1 · tệp GI · OMC (fixture) ⇒ họ PLT
- P1-2 · ⛔ dòng `fls_itl` mới từ tệp PLT

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

bản khai + bài.

### 8. Exit criteria

- P1-1…2 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** P1-1, P1-2 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/nap_csv/test_plt_luu.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** nạp sổ PLT — chờ C5; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 21 · P1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 22 · A1 — A3 đề xuất ô hd · cdt1 · pay_type có lý do · độ tin · nguồn

**Traceability:** AP v3.2.1 §4.5.3.2 · §4.5.3.3 · AC17 · AC21.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** J1.  
**Ownership:** A1 · làn BE · wave 7 · tệp: `fls/agent/skill/A3_SI_ITL/05_de_xuat_o.md`, `tests/agent/test_de_xuat_o.py` · review R1 + R2 (fls-test).

### 1. Step name

A3 đề xuất ô hd · cdt1 · pay_type có lý do · độ tin · nguồn

### 2. Goal

Skill A3 mới trả cho mỗi ô engine trống (3 khối) {giá trị, lý do một câu, độ tin ∈ {cao, vừa, thấp}, nguồn[]}; A4 loại đề xuất trên ô engine đã điền hoặc ca phải-người (WO-379).

### 3. Scope

- **Gồm:** `fls/agent/skill/A3_SI_ITL/05_de_xuat_o.md` + bộ kiểm khuôn đầu ra + A4 phép soát mới
- **Ngoài:** svc_start/end (đợt 2) · id_payee · invoice
- **Khái niệm mới:** đầu ra đề xuất của mô hình
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/agent/skill/A3_SI_ITL/` · `fls/agent/cong_skill.py` · A4.

### 5. Preconditions

J1 done · WO-379 đã gộp. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- A1-1 · mô hình GIẢ 'đề xuất mọi ô' ⇒ ô engine đã điền / phải-người: 0 đề xuất lọt
- A1-2 · đề xuất thiếu trường ⇒ A4 ĐỎ
- A1-3 · ⛔ đáp án trong lời gọi (0 dấu)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

skill + cổng.

### 8. Exit criteria

- A1-1…3 xanh với GIẢ
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** A1-1, A1-2, A1-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/agent/skill/A3_SI_ITL/05_de_xuat_o.md`, `tests/agent/test_de_xuat_o.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** svc_start/end (đợt 2) · id_payee · invoice; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 22 · A1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 23 · A2 — Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối)

**Traceability:** AP v3.2.1 §4.5.3.2 · AC21 · AC21.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** A1.  
**Ownership:** A2 · làn DATA · wave 8 · tệp: `tools/chay_thang_voi.py`, `tests/tools/test_chay_thang_de_xuat.py` · review R1 + R2 (fls-test).

### 1. Step name

Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối)

### 2. Goal

`chay_thang_voi.py --de-xuat` in theo tháng × khối: đề xuất / ô trống · khớp / đề xuất · ca phải-người bị nối; khai `mong` X_p · X_c trước, ĐỎ khi khác.

### 3. Scope

- **Gồm:** mở rộng report WO-375 (nhánh `isp/THANG` phải gộp trước)
- **Ngoài:** chạy thật (chủ chạy `--that`)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: `tools/chay_thang_voi.py` · `docs/ITL/06_Agent/thang/`.

### 5. Preconditions

A1 done · WO-375 gộp · C1 chủ chốt X. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- A2-1 · mô hình GIẢ 'đúng hết' ⇒ X đạt; 'sai hết' ⇒ ĐỎ (chứng minh cổng)
- A2-2 · mẫu số = số ô engine trống, ≠ 0 (Đ3)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

report đề xuất.

### 8. Exit criteria

- A2-1…2 xanh; số thật do chủ chạy
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** A2-1, A2-2 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tools/chay_thang_voi.py`, `tests/tools/test_chay_thang_de_xuat.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** chạy thật (chủ chạy `--that`); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 23 · A2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 24 · G1 — Bật G1 trên staging + nhãn Nhận/Sửa/Bỏ vào phép đo

**Traceability:** AP v3.2.1 §4.5.3.4 · C6 · AC21.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** A2, R2.  
**Ownership:** G1 · làn BE · wave 10 · tệp: `tests/repo/test_muc_g.py` · review R1 + R2 (fls-test).

### 1. Step name

Bật G1 trên staging + nhãn Nhận/Sửa/Bỏ vào phép đo

### 2. Goal

Cờ cấu hình `muc_g=G1` bật đề xuất trên F10; báo cáo tuần đếm Nhận/Sửa/Bỏ theo khối = độ đúng thật.

### 3. Scope

- **Gồm:** cờ + truy vấn đếm nhãn
- **Ngoài:** G2
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: cờ cấu hình · `fls/repo/ket_qua_lo.py`.

### 5. Preconditions

A2 · R2 done · C6. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- G1-1 · cờ tắt ⇒ cột agent ẩn, ⛔ gọi mô hình
- G1-2 · đếm nhãn khớp số dòng `fls_adjustment` nguon=agent

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

cờ + báo cáo.

### 8. Exit criteria

- G1-1…2 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** G1-1, G1-2 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/repo/test_muc_g.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** G2; mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 24 · G1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 25 · I1 — Tích hợp cuối UF-3.1 → 3.9 trên kho test

**Traceability:** AP v3.2.1 §4.5.5 · AC12–AC23 · AC12–AC20 · AC23.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T4b, J3, K1, O3, H1, P1, G1.  
**Ownership:** I1 · làn BE · wave 14 · tệp: `tests/tich_hop/test_uf3.py` · review R1 + R2 (fls-test).

### 1. Step name

Tích hợp cuối UF-3.1 → 3.9 trên kho test

### 2. Goal

Một bài Playwright + PG đi trọn UF-3.1→3.9 với fixture tổng hợp và Job/mô hình GIẢ, kèm ba nhánh lỗi: tệp có cột cấm · job LỖI rồi chạy lại · sửa sau ký.

### 3. Scope

- **Gồm:** bài xuyên suốt + bảng phủ AC
- **Ngoài:** mô hình thật · Cloud Run thật (chủ chạy staging)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + header IAP giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

Test: `tests/nghiem_thu/` là của fls-test ⇒ bài đặt ở `tests/tich_hop/test_uf3.py`.

### 5. Preconditions

mọi bước phụ thuộc done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- I1-1 · UF-3 trọn ⇒ CSV ITL adjust + CCR ngày đã ký
- I1-2 · cột cấm ⇒ dừng ở 3.3
- I1-3 · LỖI → chạy lại ⇒ 1 lượt XONG, đề xuất ⛔ nhân đôi
- I1-4 · sửa sau ký ⇒ CHUA_KY, đầu ra khoá
- I1-6 · cách ly: chạy UF-3 trong thư mục không có `tests/fixture/` ⇒ vẫn xanh (AC23)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- I1-5 · ảnh màn F04/F10 mỗi trạng thái (deviceScaleFactor 1)

### 7. Expected artifacts

bài tích hợp + bảng AC → bài.

### 8. Exit criteria

- I1-1…5 xanh · cổng CLAUDE.md đủ
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** I1-1, I1-2, I1-3, I1-4, I1-6, I1-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/tich_hop/test_uf3.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** mô hình thật · Cloud Run thật (chủ chạy staging); mô hình/Job/IAP giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.1; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 25 · I1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## 4. Phần cuối kế hoạch

- **Tích hợp cuối:** I1 đi trọn UF-3.1 → 3.9 + ba nhánh lỗi; phủ AC12–AC20 + AC23 bằng bài. AC21 (độ đúng thật) và AC22 (thời gian thật) đo bằng **vòng thật do chủ chạy** (A2 `--that` trên 3 tháng · một ngày thật trên staging) — biên còn mô phỏng trong ISP: mô hình, Cloud Run Job, IAP.
- **Biên mô phỏng:** mô hình GIẢ · Job giả · header IAP giả · fixture tổng hợp (⛔ giá trị thật).
- **Chặn bởi chủ:** C1 (X_p · X_c · T) → A2 · G1 · C4 → Q1 → K1 · C5 → P1 · C7 → O2a — mọi câu có khuyến nghị (AP §4.5.5.4).
- **Chặn bởi gộp nhánh ngoài ISP:** WO-383 · WO-387 → J1 · WO-379 → A1 · WO-375 → A2.
- ⛔ Chưa chạy bước nào. Xin xác nhận breakdown trước khi orchestrator phát WO đầu (N0).
