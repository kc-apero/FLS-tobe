# IncrementalStepPlan-FLS-Voi v3.2.2

> **ISP v3.2.2** — cùng số với AP v3.2.2 nó thực thi (apr-build-ap §A.30). Sinh bởi `docs/ITL/_tools/sinh_isp_voi_v32.py` (2026-11-30); bộ sinh ĐỎ khi bước thiếu trường, phụ thuộc trỏ vào bước không có, DAG có chu trình, ước lượng trần > 4h, tệp sở hữu trùng trong một wave, đường găng khai ≠ máy tính, hoặc AP ghim sai sha256.
> ⛔ **Chưa triển khai.** Bản chia bước để duyệt. ISP 3.1.2 (48 bước, HD1/HD2) **giữ nguyên hiệu lực**; v3.2 là **gia tăng**: chỉ các bước của luồng kế toán tải CSV.

## 1. Phần đầu kế hoạch

| Mục | Giá trị |
|---|---|
| Project | FLS — sổ cái ITL code hoá · luồng vận hành đầu tiên của kế toán (tải CSV → nạp → 4 agent → check · sửa · duyệt → ITL adjust + CCR tháng) |
| Ngày lập | 2026-11-30 |
| AP baseline | `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.2_Quyet-chu-Vong-hoc_2026-11-30.html` · v3.2.2 · sha256 `d0d2b3d98d50ed11ed83286e0a1de0b4d4daaeae06710654f2ae75fd944b46b1` · cây §4.5.1–§4.5.5 (26 đơn vị `review`) · §4.5.4 = 7 hình màn dự kiến · 0 lỗi ở ap-status-check · toc-tree-check · figure-section-check |
| Phiên bản ISP | 3.2.2 (= AP 3.2.2). ISP 3.2.1 đóng băng (bản chủ xem cùng AP v3.2.1 `d299474`); v3.2.2 = quyết định chủ C1–C8 (T1b · B1 · NF1; Q1 · K1 · O2a · P1 viết lại) + vòng học VH1–VH3 · LN1–LN2 sau I1. Trước đó v3.2.1 = ISP 3.2.0 đóng băng (22→23 bước gốc + R0); v3.2.1 thêm 3 bước FE theo màn (T4b · J3 · O3) + bảng màn → bước §1.3. ISP 3.1.2 vẫn là kế hoạch HD1/HD2 |
| Chủ chốt 30/11 (C1–C8, `QĐ-ITL-152`) | FPS = P100 một họ · đầu ra ITL adjust + **CCR tháng** · chủ tự chuẩn bị 4 tệp và tự chạy agent (trần $1,50/lô) · một lô = n tệp, **A1 nhận họ** (T1 + T1b) · **luật mượn kỳ liền trước** (B1) · vòng 1 = test 2 mô hình Sonnet 5.5 · Opus 5.5 (fleet eval sau) · 95 %/50 % · G1 · **≤ 5 phút / một ngày** (NF1) · **một tài khoản chung** HondurasGesha (Q1; SSO + vai sau) · ⛔ tệp thứ 5 ⇒ EBT/EBA/DIF chưa đo được · PLT nạp tệp chủ (P1) · bỏ 2024-10..12 · MCP sau · chuyển GCP vào tổ chức Apero trước go-live · **PR #2 vào main sau khi chủ duyệt AP/ISP v3.2.1** |
| Lời chủ 30/11 | *"kế toán đẩy file csv lên (có bank txns, FPS, PLT và H1000) -> hệ thống nạp -> đẩy cho agents xử lý -> agents trả output -> kế toán check, sửa và duyệt -> ITL adjust và daily CCR."* |
| Project instructions | `CLAUDE.md` (Đ1–Đ5, cổng, bẫy, riêng tư) · `docs/ITL/01_Orchestrator/10_HOP_DONG_AGENT.md` (phiếu WO/HOI·TL/BG/KQ) |
| Repo / nhánh | `kc-apero/FLS-tobe` · nhánh làm việc `claude/bold-galileo-zukpaf` (nền đo `cc2c40f`) · nhánh bước `claude/bold-galileo-zukpaf-isp/<ID>` · main ⛔ |
| Trạng thái hệ thống (đo 30/11) | đang có: bước 05 nạp Sheets (L1 14.265 · PM 3.909) · 4 agent chạy qua OpenRouter (chỉ chép số engine) · F01–F04 · F08 · lớp sửa `ghi_tay.py` · ký C7/F5 · C13/F7. Chưa gộp: `isp/OR` · `isp/THANG` (WO-375) · `isp/A204` (WO-379) · `isp/KQWEB` (WO-383); WO-387 MO ⛔ mã |
| Phụ thuộc ngoài ISP | R0 = WO-395 (G0 tay tháng 9, `isp/RI9`, đang làm — gốc đường găng; lược đồ chung ở `AP32_luong_co_ban.md`) · J1 cần WO-383 + WO-387 gộp · A1 cần WO-379 gộp · A2 cần WO-375 gộp — orchestrator gộp trước khi giao các bước ấy |
| Nguồn đã đọc | AP v3.2.2 §4.5.1–§4.5.5 (gồm 7 hình §4.5.4) · `fls/web/tep/index.html` + `tokens.css` + `hinh.css` (khung) (bản này viết) + v3.1.2 §4.1 · §4.4 · §4.5 · §5.3 · ISP 3.1.2 §1 · WO-375/BG-376/KQ-377 · WO-379/BG-380 · WO-383/BG-384 · WO-387 · `fls/repo/ghi_tay.py` · `fls/repo/chup.py` · `fls/api/bang_tuyen.py` (tuyến ký) · `fls/web/tep/man_f04.js` · `06_SCREEN_SPEC.md` §7 · đo SA chỉ-đọc 30/11 (tên cột + số đếm) |
| agent_count | **4** — BE · FE · DATA · HẠ TẦNG; mỗi agent một bước đang chạy (luật ISP 3.1.2 §2.1) |
| review_rounds | **2** — R1 (KQ) quét toàn diff · R2 cuối chỉ phần đổi sau R1; gộp khi R2 ĐẠT 0 CHẶN · 0 NÊN SỬA (skill isp-gop-buoc) |
| Đơn vị ước lượng | giờ-agent; nửa ngày = 4 giờ (giả định ISP 3.1.2); ước lượng dựa trên mã đã đọc, độ tin vừa |
| Tổng | 34 bước · 92–126 giờ-agent · 17 wave (máy xếp theo phụ thuộc) · theo làn: BE 20 · DATA 8 · FE 5 · HẠ TẦNG 1 |
| Đường găng | R0 → N0 → T1 → T2 → T5 → J1 → R1a → R1b → R2 → K1 → O2a → O2b → O3 → I1 (Σ trần 54 h — tới I1 = luồng cơ bản; vòng học VH1–VH3 · LN1–LN2 đi sau I1) |

### 1.1 Phạm vi

| | Gồm | Ngoài (lý do) |
|---|---|---|
| Vào | tải CSV bốn họ + soát T1–T8 + A1 nhận họ (T1 · T1b) + lô/ảnh chỉ-thêm (N0 · T2–T5) · luật mượn (B1) · H1000 qua bộ đọc L1 (H1) · PLT nạp tệp chủ (P1) | đồng bộ tự động FPS/H1000/PLT (mục tiêu kế tiếp — cùng hợp đồng lô) · sao kê thô (QĐ-ITL-109 giữ) |
| Agent | job theo lô (J1 · J2) · A3 đề xuất 3 khối hd · cdt1 · pay_type + đo (A1 · A2) · G1 (G1) | svc_start/end (đợt 2) · id_payee · invoice (⛔ agent) · G2+ |
| Người | F10 đọc · sửa (R1a · R1b · R2) · actor = tài khoản chung (Q1) · ký lô/kỳ (K1) | SSO + vai (chủ: giai đoạn sau) · maker-checker |
| Ra | ITL adjust CSV khuôn A–R + S:AT + cờ MƯỢN (O1) · CCR tháng + IX.CCR (O2a · O2b · O3) | ghi ngược Sheets (QĐ-ITL-34) · PDF · tệp thứ 5 Treasury (vòng sau) |

### 1.1b Màn dự kiến → bước (AP v3.2.2 §4.5.4)

| Màn (Figure) | UF-3 | Bước FE | Bước BE nuôi nó |
|---|---|---|---|
| Bản đồ màn (4.5.4.1) | 3.1–3.9 | T4 (đổi tab ④) · R1b (thêm tab ⑦) | — |
| F04 › Tải lô (4.5.4.2-a) | 3.1–3.3 · 3.10 | T4 | T1 · T1b · T3 · B1 |
| F04 › Nạp (4.5.4.2-b) | 3.4 · 3.10 | T4b | T2 · T5 · B1 · H1 · P1 |
| F04 › Agent chạy (4.5.4.3) | 3.5 | J2 (nút) · J3 | J1 · A1 · NF1 |
| F10 › Kết quả · sửa (4.5.4.4-a) | 3.6–3.7 | R1b · R2 (nút + hộp Sửa…) | R1a · R2 · G1 |
| F10 › Duyệt (4.5.4.4-b) | 3.8 | K1 (phân đoạn Duyệt) | K1 · Q1 |
| F10 › Đầu ra (4.5.4.5) | 3.9 · 3.10 | O3 | O1 · O2a · O2b · B1 |

### 1.2 Câu cho Dev / Test — mỗi câu có khuyến nghị

| Mã | Câu | Khuyến nghị | Chặn |
|---|---|---|---|
| D1 | Trần thân yêu cầu Cloud Run (32 MiB HTTP/1) vs tệp L1 một tháng | giữ T7 ≤ 20 MB/tệp; lớn hơn ⇒ tải từng tệp, cùng lô_id | T3 |
| D2 | Web gọi Job thế nào | SA của web có `roles/run.developer` thu hẹp ở job `fls-staging-chuoi` (`run.jobs.runWithOverrides`); cục bộ: bộ gọi giả cùng giao diện | J2 |
| D3 | `lo_id` nằm trên `fls_chup` hay bảng nối | cột null-được trên `fls_chup` (ảnh cũ null) — một di trú, truy ngược ảnh → lô một bước | T2 |
| D4 | CSV Google xuất có BOM / dấu phân cách theo locale | chấp nhận UTF-8 có/không BOM, chỉ dấu phẩy; khác ⇒ ĐỎ T7 kèm hướng dẫn xuất | T1 |
| D5 | Fixture | chỉ giá trị tổng hợp; tiêu đề đúng chữ đo; `quet_pii_repo` 0 (⛔ bản thô vào repo) | N0 |
| D6 | `fls_adjustment.actor` hiện có hàng mang email (UAT 01/10, QĐ-ITL-150) | từ Q1 trở đi actor = tên tài khoản phiên (vòng này HondurasGesha); ⛔ sửa hàng cũ (chỉ-thêm) — ghi lại ở BG | Q1 |
| D7 | `nap_that` nằm ở `tools/` — `fls/` có được import không (`lint-imports`) | tách lõi thuần sang `fls/nap/` trong T5 nếu hợp đồng tầng cấm; xác minh đầu bước | T5 |

Câu cho **chủ** C1–C8 **đã chốt 30/11** (AP v3.2.2 §4.5.1.1 · §4.5.5.4); bước chịu ảnh hưởng: C1 → A2 · NF1 · C2 → T1 · T1b · C3 → J1 · J2 · C4 → Q1 · K1 · C5 → P1 · C6 → G1 · C7 → O2a · C8 → T1.

## 2. Dependency và lịch thực hiện

### 2.1 Cạnh phụ thuộc và wave

```
                   (gốc)  →  R0   wave 1
                      R0  →  N0   wave 2
                      N0  →  T1   wave 3
                      T3  →  T1b  wave 6
                      T1  →  T2   wave 4
                      T2  →  T3   wave 5
                      T3  →  T4   wave 6
                      T2  →  T5   wave 5
                      T5  →  B1   wave 6
                      T5  →  J1   wave 6
                 J1 + T4  →  J2   wave 7
                 T4 + B1  →  T4b  wave 7
                      J2  →  J3   wave 8
                      J1  →  R1a  wave 7
                     R1a  →  R1b  wave 8
                     R1b  →  R2   wave 9
                   (gốc)  →  Q1   wave 1
                 R2 + Q1  →  K1   wave 10
                 K1 + B1  →  O1   wave 11
                      K1  →  O2a  wave 11
                     O2a  →  O2b  wave 12
                O1 + O2b  →  O3   wave 13
                      T5  →  H1   wave 6
                T1b + T5  →  P1   wave 7
                      J1  →  A1   wave 7
                      A1  →  A2   wave 8
                 A2 + R2  →  G1   wave 10
                 J3 + B1  →  NF1  wave 9
T4b + J3 + K1 + O3 + H1 + P1 + G1 + NF1  →  I1   wave 14
                      I1  →  VH1  wave 15
                     VH1  →  VH2  wave 16
                     VH1  →  VH3  wave 16
                      I1  →  LN1  wave 15
         LN1 + VH2 + VH3  →  LN2  wave 17
```

### 2.2 Bảng phân công

| Bước | Tên | Làn (owner) | Phụ thuộc | Wave | Tệp sở hữu | Ước lượng | AP | AC | Trạng thái | Review |
|---|---|---|---|---|---|---|---|---|---|---|
| **R0** | G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR tháng (= WO-395 · chủ chạy · Sonnet 5.5 + Opus 5.5) | DATA | — | 1 | `tools/xuat_ri_csv.py`<br>`tools/chay_ri_thang.py` | 3–4 h | §4.5.2.1 · §4.5.4.3–4 · AP32_luong_co_ban.md §1–§4 | AC23 · AC21 (một tháng) | in_progress — WO-395 (isp/RI9) | R1 · R2 |
| **N0** | Bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật) | DATA | R0 | 2 | `tests/fixture/csv_lo/`<br>`tools/sinh_csv_mau.py`<br>`fls/nap_csv/khai_ho.py` | 2–3 h | §4.5.2.1 · §4.5.2.3 | AC13 · AC14 · AC18 | planned | R1 · R2 |
| **T1** | Soát CSV thuần T1–T8 (⛔ kho) | BE | N0 | 3 | `fls/nap_csv/soat.py`<br>`tests/nap_csv/test_soat.py` | 3–4 h | §4.5.2.3 | AC14 · AC18 | planned | R1 · R2 |
| **T1b** | A1 nhận họ khi vân tay mơ hồ — mô hình có lý do, kết quả lên màn (a) | BE | T3 | 6 | `fls/agent/skill/A1_RI/05_nhan_ho.md`<br>`fls/nap_csv/nhan_ho_a1.py`<br>`tests/nap_csv/test_nhan_ho_a1.py` | 3–4 h | §4.5.2.2 · Figure 4.5.4.2-a · C2 | AC18 | planned | R1 · R2 |
| **T2** | Lô + ảnh chỉ-thêm có vân tay | BE | T1 | 4 | `fls/db/migrations/0029_lo_csv.sql`<br>`fls/db/schema.py`<br>`fls/repo/lo_csv.py`<br>`tests/repo/test_lo_csv_pg.py` | 3–4 h | §4.5.2.4 | AC13 | planned | R1 · R2 |
| **T3** | API tải lô: xem trước → nạp → đọc | BE | T2 | 5 | `fls/api/bang_tuyen.py`<br>`fls/api/xu_ly.py`<br>`tests/api/test_lo_csv.py` | 3–4 h | §4.5.2 · UF-3.2–3.4 | AC13 · AC14 | planned | R1 · R2 |
| **T4** | F04 › Tải CSV — tải lô (Figure 4.5.4.2-a) + đổi tab ④ Nạp nguồn · F04 | FE | T3 | 6 | `fls/web/tep/man_f04.js`<br>`fls/web/tep/man_f04_csv.js`<br>`tests/web/test_f04_csv.py` | 3–4 h | §4.5.4.2 · Figure 4.5.4.2-a | AC12 · AC18 | planned | R1 · R2 |
| **T5** | Nạp lô → sổ: bank (L1 · dạng 7) + FPS (PM) | BE | T2 | 5 | `fls/nap_csv/nap_lo.py`<br>`tests/nap_csv/test_nap_lo_pg.py` | 3–4 h | §4.5.2.4 | AC13 | planned | R1 · R2 |
| **B1** | Luật mượn kỳ liền trước — báo, mượn bản gần nhất, cờ MƯỢN, lưu nguồn + vân tay | BE | T5 | 6 | `fls/nap_csv/muon_ky.py`<br>`fls/db/migrations/0031b_lo_muon.sql`<br>`tests/nap_csv/test_muon_ky_pg.py` | 3–4 h | §4.5.2.4 (luật mượn) · UF-3.10 | AC24 | planned | R1 · R2 |
| **J1** | Job chạy chuỗi A1→A4 trên một lô | HẠ TẦNG | T5 | 6 | `fls/agent/chuoi_lo.py`<br>`fls/db/migrations/0030_agent_vong_lo.sql`<br>`tools/staging/12_chay_chuoi.sh`<br>`tests/agent/test_chuoi_lo.py` | 3–4 h | §4.5.3.1 | AC15 · AC23 | blocked — chờ gộp nhánh ngoài ISP | R1 · R2 |
| **J2** | Nút Chạy agent → tạo lượt + gọi Job | BE | J1, T4 | 7 | `fls/agent/goi_job.py`<br>`tests/api/test_lo_chay.py` | 2–3 h | §4.5.3.1 · UF-3.5 | AC15 | planned | R1 · R2 |
| **T4b** | F04 › Bước 2 Nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư, dòng MƯỢN (Figure 4.5.4.2-b) | FE | T4, B1 | 7 | `fls/web/tep/man_f04_nap.js`<br>`tests/web/test_f04_nap.py` | 2–3 h | §4.5.4.2 · Figure 4.5.4.2-b · UF-3.4 | AC13 · AC14 | planned | R1 · R2 |
| **J3** | F04 › Bước 3 Agent chạy — dòng thời gian A1→A4, USD có nhãn nguồn, trần, ca phải-người (Figure 4.5.4.3) | FE | J2 | 8 | `fls/web/tep/man_f04_agent.js`<br>`tests/web/test_f04_agent.py` | 3–4 h | §4.5.4.3 · Figure 4.5.4.3 · UF-3.5 | AC15 | planned | R1 · R2 |
| **R1a** | Tuyến đọc kết quả lô theo khối (engine \| agent \| người) | BE | J1 | 7 | `fls/repo/ket_qua_lo.py`<br>`tests/repo/test_ket_qua_lo_pg.py` | 3–4 h | §4.5.4.4 | AC17 | planned | R1 · R2 |
| **R1b** | F10 › Kết quả · sửa (chỉ đọc) — Figure 4.5.4.4-a + tab ⑦ Duyệt lô · F10 | FE | R1a | 8 | `fls/web/tep/man_f10.js`<br>`tests/web/test_f10.py` | 3–4 h | §4.5.4.4 · Figure 4.5.4.4-a | AC12 · AC17 | planned | R1 · R2 |
| **R2** | Nhận · Sửa · Bỏ từ F10 qua lớp sửa có actor | BE | R1b | 9 | `tests/api/test_lo_sua.py` | 3–4 h | §4.5.4.4 · Figure 4.5.4.4-a (rail + hộp Sửa…) · UF-3.7 | AC16 | planned | R1 · R2 |
| **Q1** | Actor = tài khoản đăng nhập /login (một tài khoản chung — C4 chủ 30/11) | BE | — | 1 | `tests/api/test_actor_phien.py` | 1–2 h | §4.5.4.4 · C4 | AC12 · AC16 · AC19 | ready | R1 · R2 |
| **K1** | Ký lô · Ký kỳ (BE + phân đoạn Duyệt — Figure 4.5.4.4-b) | BE | R2, Q1 | 10 | `fls/repo/ky_lo.py`<br>`fls/db/migrations/0033_ky_lo.sql`<br>`tests/repo/test_ky_lo_pg.py` | 3–4 h | §4.5.4.4 · Figure 4.5.4.4-b · UF-3.8 | AC19 | planned | R1 · R2 |
| **O1** | Xuất ITL adjust CSV khuôn ITL Ledge A–R + S:AT + cột cờ MƯỢN | BE | K1, B1 | 11 | `fls/xuat/itl_adjust.py`<br>`tests/xuat/test_itl_adjust.py` | 3–4 h | §4.5.4.5 · UF-3.9 | AC20 | planned | R1 · R2 |
| **O2a** | CCR tháng: ma trận Accounting theo từng ngày của tháng; EBT · EBA · DIF 'chưa đo được' | BE | K1 | 11 | `fls/bao_cao/ccr_thang.py`<br>`tests/bao_cao/test_ccr_thang.py` | 3–4 h | §4.5.4.5 | AC20 | planned | R1 · R2 |
| **O2b** | IX.CCR bản ký theo tháng + nút F10 | BE | O2a | 12 | `tests/api/test_ccr_ky.py` | 2–3 h | §4.5.4.5 | AC20 | planned | R1 · R2 |
| **O3** | F10 › Đầu ra — xem khuôn R:AT + cờ MƯỢN + CCR tháng + nút tải/ký (Figure 4.5.4.5) | FE | O1, O2b | 13 | `fls/web/tep/man_f10_dau_ra.js`<br>`tests/web/test_f10_dau_ra.py` | 3–4 h | §4.5.4.5 · Figure 4.5.4.5 · UF-3.9 | AC20 | planned | R1 · R2 |
| **H1** | Adapter H1000 qua bộ đọc L1 (bỏ ID Payee) | DATA | T5 | 6 | `tests/nap_csv/test_nap_h1000_pg.py` | 3–4 h | §4.5.2.4 · §4.5 PR.HR | AC13 | planned | R1 · R2 |
| **P1** | PLT: nạp tệp PLT chủ tải (C5 chủ 30/11) — họ do A1 nhận lần đầu, bản khai chủ ký | BE | T1b, T5 | 7 | `tests/nap_csv/test_nap_plt_pg.py` | 3–4 h | §4.5.2.4 · C5 | AC13 | planned | R1 · R2 |
| **A1** | A3 đề xuất ô hd · cdt1 · pay_type có lý do · độ tin · nguồn | BE | J1 | 7 | `fls/agent/skill/A3_SI_ITL/05_de_xuat_o.md`<br>`tests/agent/test_de_xuat_o.py` | 3–4 h | §4.5.3.2 · §4.5.3.3 | AC17 · AC21 | blocked — chờ gộp nhánh ngoài ISP | R1 · R2 |
| **A2** | Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối) | DATA | A1 | 8 | `tools/chay_thang_voi.py`<br>`tests/tools/test_chay_thang_de_xuat.py` | 3–4 h | §4.5.3.2 · AC21 | AC21 | blocked — chờ gộp nhánh ngoài ISP | R1 · R2 |
| **G1** | Bật G1 trên staging + nhãn Nhận/Sửa/Bỏ vào phép đo | BE | A2, R2 | 10 | `tests/repo/test_muc_g.py` | 2–3 h | §4.5.3.4 · C6 | AC21 | planned | R1 · R2 |
| **NF1** | Cổng NFR: xử lý dữ liệu một ngày ≤ 5 phút (chủ 30/11) — đo, in theo bước + mô hình | DATA | J3, B1 | 9 | `tools/do_thoi_gian_lo.py`<br>`tests/tools/test_do_thoi_gian_lo.py` | 2–3 h | AC22 · §4.5.4.3 | AC22 | planned | R1 · R2 |
| **I1** | Tích hợp cuối UF-3.1 → 3.9 trên kho test | BE | T4b, J3, K1, O3, H1, P1, G1, NF1 | 14 | `tests/tich_hop/test_uf3.py` | 3–4 h | §4.5.5 · AC12–AC24 | AC12–AC20 · AC23 · AC24 | planned | R1 · R2 |
| **VH1** | Lịch sử nối chỉ-thêm `fls_hoc_noi` — mỗi cú Nhận/Sửa/Bỏ thành một ca học có vân tay lô | BE | I1 | 15 | `fls/db/migrations/0034_hoc_noi.sql`<br>`fls/repo/hoc_noi.py`<br>`tests/repo/test_hoc_noi_pg.py` | 3–4 h | §4.5.3.5 (a) | AC25 | planned | R1 · R2 |
| **VH2** | A2/A3 đọc K ca lịch sử cùng khoá làm bằng chứng (ZDR, trường tối thiểu, mốc cắt) | BE | VH1 | 16 | `fls/agent/truy_hoi_hoc.py`<br>`tests/agent/test_truy_hoi_hoc.py` | 3–4 h | §4.5.3.5 (★A · c) | AC17 · AC25 | planned | R1 · R2 |
| **VH3** | Chấm tách theo thời gian/lô + tháng giữ riêng — agent ⛔ tự chấm trên ca đã học | DATA | VH1 | 16 | `tests/tools/test_cham_theo_phien.py` | 3–4 h | §4.5.3.5 (b) · AC25 | AC25 | planned | R1 · R2 |
| **LN1** | Bộ luật nối của chủ vào skill A2 — version + checksum (CHỜ TỆP CỦA CHỦ) | DATA | I1 | 15 | `fls/agent/skill/A2_PR_MAP/06_luat_noi_chu.md`<br>`tests/agent/test_luat_noi_chu.py` | 2–3 h | §4.5.3.5 (bộ luật nối — PROPOSED) | AC25 | blocked — chờ chủ gửi bộ luật nối | R1 · R2 |
| **LN2** | Vòng test sau luật nối + lịch sử: recall / nối sai / phải-người theo phiên, 2 mô hình | DATA | LN1, VH2, VH3 | 17 | `docs/ITL/05_FleetEval/vong/` | 2–3 h | §4.5.3.3 (rủi ro ACCEPTED) · §4.5.3.5 | AC21 · AC25 | planned | R1 · R2 |

## 3. Các bước

## Step 0 · R0 — G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR tháng (= WO-395 · chủ chạy · Sonnet 5.5 + Opus 5.5)

**Traceability:** AP v3.2.2 §4.5.2.1 · §4.5.4.3–4 · AP32_luong_co_ban.md §1–§4 · AC23 · AC21 (một tháng).  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** không có.  
**Ownership:** R0 · làn DATA · wave 1 · tệp: `tools/xuat_ri_csv.py`, `tools/chay_ri_thang.py` · review R1 + R2 (fls-test).

### 1. Step name

G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR tháng (= WO-395 · chủ chạy · Sonnet 5.5 + Opus 5.5)

### 2. Goal

`tools/xuat_ri_csv.py` xuất 4 CSV (bank · FPS · H1000 · PLT) đúng lược đồ `AP32_luong_co_ban.md` §1; `tools/chay_ri_thang.py --thang 2026-09` chạy chuỗi agent CÁCH LY (chỉ 4 CSV + config ≤ tháng) ra `ITL_ADJUST_2026-09.csv` + `CCR_2026-09.csv` theo khuôn §2 để chủ so tay với kế toán.

### 3. Scope

- **Gồm:** phiếu WO-395 (orchestrator 30/11, nhánh `isp/RI9`); **chủ tự chuẩn bị 4 tệp và tự chạy**, vòng test 2 mô hình Sonnet 5.5 · Opus 5.5 (chủ 30/11) — ISP chỉ ghi nó làm gốc đường găng: lược đồ + khuôn đầu ra mà N0 · T1 · O1 · O2a dùng lại
- **Ngoài:** màn · ký · lô trong kho (các bước sau)
- **Khái niệm mới:** cách ly đầu vào chống overfit (AC23)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** màn · ký · lô trong kho (các bước sau); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 0 · R0 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 1 · N0 — Bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật)

**Traceability:** AP v3.2.2 §4.5.2.1 · §4.5.2.3 · AC13 · AC14 · AC18.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: `tests/fixture/csv_lo/*` · `tools/sinh_csv_mau.py` · `fls/nap_csv/khai_ho.py`. FE/BE: N/A (fixture).

### 5. Preconditions

AP v3.2.2 §4.5.2.1 (tên cột đo) · `quet_pii_repo` chạy được. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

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
4. **Known limitations:** đọc Sheets (đã đo ở AP) · giá trị thật (CẤM); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 1 · N0 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 2 · T1 — Soát CSV thuần T1–T8 (⛔ kho)

**Traceability:** AP v3.2.2 §4.5.2.3 · AC14 · AC18.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** N0.  
**Ownership:** T1 · làn BE · wave 3 · tệp: `fls/nap_csv/soat.py`, `tests/nap_csv/test_soat.py` · review R1 + R2 (fls-test).

### 1. Step name

Soát CSV thuần T1–T8 (⛔ kho)

### 2. Goal

`soat_tep(bytes) → BaoCaoSoat` trả họ nhận ra + danh sách (luật, họ, số dòng/cột) đúng cho 4 tệp hợp lệ (0 ĐỎ) và 8 tệp lỗi (đúng 1 luật mỗi tệp).

### 3. Scope

- **Gồm:** tìm hàng tiêu đề trong 10 hàng đầu bằng vân tay · nhận họ TẤT ĐỊNH (đường 1 của A1 — tệp mơ hồ đánh dấu `can_A1`, xem T1b) · bỏ cột `PM_COT_RIENG_TU` (thêm `Email cấp quản lý/ liên quan PI` — C8 chủ chốt 30/11) TRƯỚC khi đọc giá trị · kiểu/kỳ/trùng trong tệp · trần kích thước
- **Ngoài:** trùng với kho (T2) · ghi ảnh
- **Khái niệm mới:** đọc CSV tải lên (một khái niệm)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/nap_csv/soat.py` (thuần, ⛔ import `fls.db`). DB/FE: N/A.

### 5. Preconditions

N0 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- T1-1 · 4 tệp hợp lệ ⇒ 0 ĐỎ, họ đúng
- T1-2 · 8 tệp lỗi ⇒ mỗi tệp đúng luật khai (T1 0 họ / ≥2 họ · T2 cột cấm · … · T8 thiếu FPS)
- T1-3 · cột `Email Address` + `Email cấp quản lý/ liên quan PI`: giá trị ⛔ xuất hiện ở bất kỳ trường nào của BaoCaoSoat (bài canh chuỗi)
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
4. **Known limitations:** trùng với kho (T2) · ghi ảnh; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 2 · T1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 3 · T1b — A1 nhận họ khi vân tay mơ hồ — mô hình có lý do, kết quả lên màn (a)

**Traceability:** AP v3.2.2 §4.5.2.2 · Figure 4.5.4.2-a · C2 · AC18.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T3.  
**Ownership:** T1b · làn BE · wave 6 · tệp: `fls/agent/skill/A1_RI/05_nhan_ho.md`, `fls/nap_csv/nhan_ho_a1.py`, `tests/nap_csv/test_nhan_ho_a1.py` · review R1 + R2 (fls-test).

### 1. Step name

A1 nhận họ khi vân tay mơ hồ — mô hình có lý do, kết quả lên màn (a)

### 2. Goal

Tệp T1 đánh `can_A1` (0 hoặc ≥ 2 họ khớp, hoặc họ chưa có bản khai như PLT chủ tải lần đầu) được A1 (mô hình) trả {họ, lý do một câu, độ tin}; F04 hiện cột `nhận bởi` = `A1 · mô hình ⓘ`; chủ chấp nhận ⇒ ký bản khai mới (IX.KHAI) ⇒ lần sau là vân tay.

### 3. Scope

- **Gồm:** skill `A1_RI/05_nhan_ho.md` + gọi mô hình có trần + ghi bản khai sau khi chủ chấp nhận
- **Ngoài:** nạp (T5)
- **Khái niệm mới:** mô hình trong đường nạp (chỉ khi mơ hồ)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/agent/skill/A1_RI/05_nhan_ho.md` · `fls/nap_csv/nhan_ho_a1.py` · tuyến `POST /lo/xem-truoc` trả thêm `nhan_boi`.

### 5. Preconditions

T3 done · mô hình GIẢ cho test. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- T1b-1 · tệp quen ⇒ 0 lời gọi mô hình (đếm)
- T1b-2 · tệp mơ hồ + mô hình GIẢ ⇒ họ + lý do + độ tin
- T1b-3 · mô hình trả họ lạ / thiếu lý do ⇒ ĐỎ T1, ⛔ đoán
- T1b-4 · ⛔ giá trị ô trong lời gọi — chỉ tên cột + 3 dòng che

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

skill + module + bài.

### 8. Exit criteria

- T1b-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T1b-1, T1b-2, T1b-3, T1b-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/agent/skill/A1_RI/05_nhan_ho.md`, `fls/nap_csv/nhan_ho_a1.py`, `tests/nap_csv/test_nhan_ho_a1.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** nạp (T5); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 3 · T1b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 4 · T2 — Lô + ảnh chỉ-thêm có vân tay

**Traceability:** AP v3.2.2 §4.5.2.4 · AC13.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** nạp sổ (T5) · API (T3); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 4 · T2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 5 · T3 — API tải lô: xem trước → nạp → đọc

**Traceability:** AP v3.2.2 §4.5.2 · UF-3.2–3.4 · AC13 · AC14.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** nạp sổ · nút chạy agent; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 5 · T3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 6 · T4 — F04 › Tải CSV — tải lô (Figure 4.5.4.2-a) + đổi tab ④ Nạp nguồn · F04

**Traceability:** AP v3.2.2 §4.5.4.2 · Figure 4.5.4.2-a · AC12 · AC18.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** Bước 2 Nạp (T4b) · nút Chạy agent (J2); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 6 · T4 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 7 · T5 — Nạp lô → sổ: bank (L1 · dạng 7) + FPS (PM)

**Traceability:** AP v3.2.2 §4.5.2.4 · AC13.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** H1000 (H1) · PLT (P1); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 7 · T5 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 8 · B1 — Luật mượn kỳ liền trước — báo, mượn bản gần nhất, cờ MƯỢN, lưu nguồn + vân tay

**Traceability:** AP v3.2.2 §4.5.2.4 (luật mượn) · UF-3.10 · AC24.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T5.  
**Ownership:** B1 · làn BE · wave 6 · tệp: `fls/nap_csv/muon_ky.py`, `fls/db/migrations/0031b_lo_muon.sql`, `tests/nap_csv/test_muon_ky_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Luật mượn kỳ liền trước — báo, mượn bản gần nhất, cờ MƯỢN, lưu nguồn + vân tay

### 2. Goal

`muon_ky_truoc(lo)`: họ H1000 / PLT thiếu tháng m ⇒ chọn bản gần nhất < m đã nạp (theo tháng; dữ liệu theo ngày ⇒ ngày gần nhất trước); ghi `fls_lo_muon(lo_id, ho, ky_muon, lo_nguon, van_tay)` chỉ-thêm; dòng dựng từ nó mang cờ `MUON`; ⛔ có bản trước ⇒ ĐỎ có tên, 0 đầu ra.

### 3. Scope

- **Gồm:** bảng chỉ-thêm `fls_lo_muon` (di trú 0031b) · cờ `muon` trên dòng nạp từ bản mượn · `GET /lo/{id}` trả danh sách mượn
- **Ngoài:** màn (T4b · O3 hiện)
- **Khái niệm mới:** không có (dùng ảnh + lô có sẵn)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/nap_csv/muon_ky.py`. DB: `fls/db/migrations/0031b_lo_muon.sql`.

### 5. Preconditions

T5 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- B1-1 · fixture thiếu H1000-09, có 08 ⇒ mượn 08, dòng cờ MUON = dòng bản 08
- B1-2 · thiếu cả 08 lẫn 07, có 06 ⇒ mượn 06 (gần nhất, ⛔ 'tháng trước' cứng)
- B1-3 · chưa từng nạp H1000 ⇒ ĐỎ 'chưa từng nạp H1000', 0 dòng
- B1-4 · lịch sử lô ghi lo_nguon + van_tay; chạy lại ⇒ ⛔ nhân đôi

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module + bảng + bài.

### 8. Exit criteria

- B1-1…4 xanh · pg_verify xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** B1-1, B1-2, B1-3, B1-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/muon_ky.py`, `fls/db/migrations/0031b_lo_muon.sql`, `tests/nap_csv/test_muon_ky_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** màn (T4b · O3 hiện); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 8 · B1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 9 · J1 — Job chạy chuỗi A1→A4 trên một lô

**Traceability:** AP v3.2.2 §4.5.3.1 · AC15 · AC23.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** nút web (J2) · đề xuất ô (A1); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 9 · J1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 10 · J2 — Nút Chạy agent → tạo lượt + gọi Job

**Traceability:** AP v3.2.2 §4.5.3.1 · UF-3.5 · AC15.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** F10; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 10 · J2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 11 · T4b — F04 › Bước 2 Nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư, dòng MƯỢN (Figure 4.5.4.2-b)

**Traceability:** AP v3.2.2 §4.5.4.2 · Figure 4.5.4.2-b · UF-3.4 · AC13 · AC14.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T4, B1.  
**Ownership:** T4b · làn FE · wave 7 · tệp: `fls/web/tep/man_f04_nap.js`, `tests/web/test_f04_nap.py` · review R1 + R2 (fls-test).

### 1. Step name

F04 › Bước 2 Nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư, dòng MƯỢN (Figure 4.5.4.2-b)

### 2. Goal

Sau `Nạp lô`, F04 hiện thanh tiến độ job nạp, bảng họ × (dòng tệp · dòng ảnh · vào sổ · trùng bỏ qua · loại) + hàng Σ, thẻ tệp bị từ chối có tên luật, dòng riêng tư, và nút `Chạy agent`.

### 3. Scope

- **Gồm:** phần Bước 2 của `man_f04_csv.js` + thăm dò `GET /lo/{id}`
- **Ngoài:** dòng thời gian agent (J3)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
- T4b-5 · lô mượn H1000-08 ⇒ hàng VÀNG 'MƯỢN' + hộp 'đang dùng H1000 tháng 08 thay tháng 09' (UF-3.10)

### 7. Expected artifacts

phần màn + bài.

### 8. Exit criteria

- T4b-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T4b-1, T4b-2, T4b-3, T4b-4, T4b-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f04_nap.js`, `tests/web/test_f04_nap.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** dòng thời gian agent (J3); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 11 · T4b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 12 · J3 — F04 › Bước 3 Agent chạy — dòng thời gian A1→A4, USD có nhãn nguồn, trần, ca phải-người (Figure 4.5.4.3)

**Traceability:** AP v3.2.2 §4.5.4.3 · Figure 4.5.4.3 · UF-3.5 · AC15.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** F10; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 12 · J3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 13 · R1a — Tuyến đọc kết quả lô theo khối (engine | agent | người)

**Traceability:** AP v3.2.2 §4.5.4.4 · AC17.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** ghi; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 13 · R1a và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 14 · R1b — F10 › Kết quả · sửa (chỉ đọc) — Figure 4.5.4.4-a + tab ⑦ Duyệt lô · F10

**Traceability:** AP v3.2.2 §4.5.4.4 · Figure 4.5.4.4-a · AC12 · AC17.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** nút ghi (R2); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 14 · R1b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 15 · R2 — Nhận · Sửa · Bỏ từ F10 qua lớp sửa có actor

**Traceability:** AP v3.2.2 §4.5.4.4 · Figure 4.5.4.4-a (rail + hộp Sửa…) · UF-3.7 · AC16.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** ký; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 15 · R2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 16 · Q1 — Actor = tài khoản đăng nhập /login (một tài khoản chung — C4 chủ 30/11)

**Traceability:** AP v3.2.2 §4.5.4.4 · C4 · AC12 · AC16 · AC19.  
**Estimate:** 1–2 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** không có.  
**Ownership:** Q1 · làn BE · wave 1 · tệp: `tests/api/test_actor_phien.py` · review R1 + R2 (fls-test).

### 1. Step name

Actor = tài khoản đăng nhập /login (một tài khoản chung — C4 chủ 30/11)

### 2. Goal

Mọi ghi (Nhận · Sửa… · Bỏ · Ký lô · Ký kỳ · Ký bản) lấy actor từ phiên `/login` đang có (vòng này = `HondurasGesha`); chế độ `doc` ⇒ 403; F04/F10 hiện tên tài khoản góc phải.

### 3. Scope

- **Gồm:** nối actor phiên → `ghi_tay` + bảng ký; ⛔ bảng vai
- **Ngoài:** SSO + vai `ke_toan`/`ke_toan_truong` — PROPOSED giai đoạn sau (chủ 30/11)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: lớp phiên sẵn có (`/login`, BG-364) → `fls/api/xu_ly.py`.

### 5. Preconditions

không. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- Q1-1 · phiên HondurasGesha ⇒ actor ghi đúng tên tài khoản
- Q1-2 · chế độ doc ⇒ 403 mọi tuyến ghi
- Q1-3 · ⛔ email trong `fls_adjustment.actor` (bài canh)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

nối actor + bài.

### 8. Exit criteria

- Q1-1…3 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** Q1-1, Q1-2, Q1-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/api/test_actor_phien.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** SSO + vai `ke_toan`/`ke_toan_truong` — PROPOSED giai đoạn sau (chủ 30/11); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 16 · Q1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 17 · K1 — Ký lô · Ký kỳ (BE + phân đoạn Duyệt — Figure 4.5.4.4-b)

**Traceability:** AP v3.2.2 §4.5.4.4 · Figure 4.5.4.4-b · UF-3.8 · AC19.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** R2, Q1.  
**Ownership:** K1 · làn BE · wave 10 · tệp: `fls/repo/ky_lo.py`, `fls/db/migrations/0033_ky_lo.sql`, `tests/repo/test_ky_lo_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Ký lô · Ký kỳ (BE + phân đoạn Duyệt — Figure 4.5.4.4-b)

### 2. Goal

`Ký lô` khoá khi còn ô cần người hoặc A4 ĐỎ; sửa sau ký ⇒ lô `CHUA_KY`; `Ký kỳ` đòi mọi lô ký + ký tháng tỷ giá; người ký = tài khoản đăng nhập (C4: một tài khoản chung).

### 3. Scope

- **Gồm:** bảng `fls_ky_lo` chỉ-thêm (vân tay tập giá trị người) · tuyến + nút F10
- **Ngoài:** đầu ra
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/repo/ky_lo.py` · tuyến. DB: di trú 0033. FE: `man_f10.js`.

### 5. Preconditions

R2 · Q1 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- K1-1 · còn ô cần người ⇒ 409 đếm
- K1-2 · sửa sau ký ⇒ CHUA_KY, chữ ký cũ còn
- K1-3 · Ký kỳ khi còn lô chưa ký ⇒ 409 đếm lô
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
4. **Known limitations:** đầu ra; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 17 · K1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 18 · O1 — Xuất ITL adjust CSV khuôn ITL Ledge A–R + S:AT + cột cờ MƯỢN

**Traceability:** AP v3.2.2 §4.5.4.5 · UF-3.9 · AC20.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** K1, B1.  
**Ownership:** O1 · làn BE · wave 11 · tệp: `fls/xuat/itl_adjust.py`, `tests/xuat/test_itl_adjust.py` · review R1 + R2 (fls-test).

### 1. Step name

Xuất ITL adjust CSV khuôn ITL Ledge A–R + S:AT + cột cờ MƯỢN

### 2. Goal

`GET /ky/{ky}/itl-adjust.csv` (chỉ kỳ đã ký) trả khoá A–G + 28 cột 7 khối × (Classifying · Manual input · MID · Final); xuất lại ⇒ cùng sha256.

### 3. Scope

- **Gồm:** bộ xuất thuần + tuyến + nút F10
- **Ngoài:** ghi Sheets (QĐ-ITL-34)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
- O1-5 · dòng dựng từ bản mượn có cờ MUON; số dòng cờ = số dòng bản mượn (AC24)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

bộ xuất.

### 8. Exit criteria

- O1-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** O1-1, O1-2, O1-3, O1-4, O1-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/xuat/itl_adjust.py`, `tests/xuat/test_itl_adjust.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** ghi Sheets (QĐ-ITL-34); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 18 · O1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 19 · O2a — CCR tháng: ma trận Accounting theo từng ngày của tháng; EBT · EBA · DIF 'chưa đo được'

**Traceability:** AP v3.2.2 §4.5.4.5 · AC20.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** K1.  
**Ownership:** O2a · làn BE · wave 11 · tệp: `fls/bao_cao/ccr_thang.py`, `tests/bao_cao/test_ccr_thang.py` · review R1 + R2 (fls-test).

### 1. Step name

CCR tháng: ma trận Accounting theo từng ngày của tháng; EBT · EBA · DIF 'chưa đo được'

### 2. Goal

`ccr_thang(ky)` trả ma trận (thực thể × ngân hàng × tiền tệ × loại TK) × mỗi ngày của tháng từ sổ đã ký; vòng này ⛔ tệp thứ 5 ⇒ hàng EBT · EBA · DIF = `chua_do_duoc` ở mọi ô (⛔ 0); có tệp `2. CCR` (lựa chọn sau) ⇒ DIF.

### 3. Scope

- **Gồm:** tính từ sổ đã ký; khung sẵn cho tệp thứ 5
- **Ngoài:** bản ký (O2b) · tệp thứ 5 (chủ: vòng sau)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/bao_cao/ccr_thang.py`.

### 5. Preconditions

K1 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- O2a-1 · fixture tháng 30 ngày ⇒ 30 cột, Accounting = đầu kỳ + Σ Nợ − Σ Có từng ngày
- O2a-2 · ⛔ Treasury ⇒ 100 % ô EBT/EBA/DIF 'chua_do_duoc', 0 ô số 0 (Đ5)
- O2a-3 · (khung tệp 5) cài lệch 1.001 ⇒ ĐỎ có tên TK · ngày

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
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/bao_cao/ccr_thang.py`, `tests/bao_cao/test_ccr_thang.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** bản ký (O2b) · tệp thứ 5 (chủ: vòng sau); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 19 · O2a và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 20 · O2b — IX.CCR bản ký theo tháng + nút F10

**Traceability:** AP v3.2.2 §4.5.4.5 · AC20.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** O2a.  
**Ownership:** O2b · làn BE · wave 12 · tệp: `tests/api/test_ccr_ky.py` · review R1 + R2 (fls-test).

### 1. Step name

IX.CCR bản ký theo tháng + nút F10

### 2. Goal

`POST /report/ccr/{ky}/sign` dùng cơ chế `ban_ky` (BANG=`IX.CCR`, theo tháng): ký lại ⇒ 409, ⛔ bản ⇒ 404; bản ký ghi danh sách mượn (họ · kỳ · vân tay); F10 `CCR tháng` tải + `Ký bản`.

### 3. Scope

- **Gồm:** tái dùng `fls/cau_hinh/ban_ky.py` với bảng mới
- **Ngoài:** PDF
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/cau_hinh/ban_ky.py` (thêm hằng bảng) · tuyến. FE: nút.

### 5. Preconditions

O2a done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- O2b-1 · 409 / 404 như IX.TMP
- O2b-2 · người ký = tài khoản phiên (Q1)
- O2b-4 · bản ký chứa danh sách mượn khi có

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- O2b-3 · nút Ký bản mở khi kỳ đã ký

### 7. Expected artifacts

tuyến + nút.

### 8. Exit criteria

- O2b-1…3 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** O2b-1, O2b-2, O2b-4, O2b-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/api/test_ccr_ky.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** PDF; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 20 · O2b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 21 · O3 — F10 › Đầu ra — xem khuôn R:AT + cờ MƯỢN + CCR tháng + nút tải/ký (Figure 4.5.4.5)

**Traceability:** AP v3.2.2 §4.5.4.5 · Figure 4.5.4.5 · UF-3.9 · AC20.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** O1, O2b.  
**Ownership:** O3 · làn FE · wave 13 · tệp: `fls/web/tep/man_f10_dau_ra.js`, `tests/web/test_f10_dau_ra.py` · review R1 + R2 (fls-test).

### 1. Step name

F10 › Đầu ra — xem khuôn R:AT + cờ MƯỢN + CCR tháng + nút tải/ký (Figure 4.5.4.5)

### 2. Goal

Phân đoạn `Đầu ra` hiện xem trước ITL adjust đúng khuôn (A–R + S:AT, cột nguồn Final) + `Tải ITL adjust`; ma trận CCR tháng một cột mỗi ngày, hàng EBT · EBA · DIF `chưa đo được` + `CCR tháng` + `Ký bản`; thẻ VÀNG dữ liệu mượn.

### 3. Scope

- **Gồm:** phân đoạn Đầu ra trong `man_f10.js`
- **Ngoài:** PDF
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

FE: `fls/web/tep/man_f10_dau_ra.js`. BE: O1 · O2a · O2b.

### 5. Preconditions

O1 · O2b done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- O3-1 · kỳ chưa ký ⇒ hai thẻ 'chờ Ký kỳ', nút khoá
- O3-2 · lô có mượn ⇒ cột cờ MƯỢN + thẻ VÀNG kê họ · kỳ · số dòng
- O3-3 · ⛔ tệp thứ 5 ⇒ 'chưa đo được' ở EBT/EBA/DIF, ⛔ 0
- O3-4 · CCR tháng đủ cột ngày của tháng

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
4. **Known limitations:** PDF; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 21 · O3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 22 · H1 — Adapter H1000 qua bộ đọc L1 (bỏ ID Payee)

**Traceability:** AP v3.2.2 §4.5.2.4 · §4.5 PR.HR · AC13.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** báo cáo HR (Q3: ngoài GĐ1); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 22 · H1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 23 · P1 — PLT: nạp tệp PLT chủ tải (C5 chủ 30/11) — họ do A1 nhận lần đầu, bản khai chủ ký

**Traceability:** AP v3.2.2 §4.5.2.4 · C5 · AC13.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T1b, T5.  
**Ownership:** P1 · làn BE · wave 7 · tệp: `tests/nap_csv/test_nap_plt_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

PLT: nạp tệp PLT chủ tải (C5 chủ 30/11) — họ do A1 nhận lần đầu, bản khai chủ ký

### 2. Goal

Tệp PLT chủ tải (⛔ MID 3) được A1 nhận họ lần đầu, chủ ký bản khai ⇒ nạp vào sổ theo loại · vendor · ngày + Combine Code; Σ tiền theo loại × tháng = Σ tệp; chủ chịu trách nhiệm tệp là số thô (ghi ở lô).

### 3. Scope

- **Gồm:** adapter PLT từ bản khai đã ký + kiểm Σ
- **Ngoài:** phân bổ AL.PLT (ISP 3.1.2)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/nap_csv/nap_lo.py` (nhánh PLT) · `khai_ho.py`.

### 5. Preconditions

T1b · T5 done · tệp PLT mẫu của chủ (tên cột) để khai fixture. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- P1-1 · fixture PLT (tên cột theo tệp chủ) ⇒ dòng sổ = dòng tệp
- P1-2 · Σ tiền loại × tháng = Σ tệp
- P1-3 · tệp có tiêu đề MID 3 (đã phân bổ) ⇒ VÀNG 'số đã phân bổ — vòng tròn' (⛔ nạp im lặng)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

adapter + bài.

### 8. Exit criteria

- P1-1…3 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** P1-1, P1-2, P1-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/nap_csv/test_nap_plt_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** phân bổ AL.PLT (ISP 3.1.2); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 23 · P1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 24 · A1 — A3 đề xuất ô hd · cdt1 · pay_type có lý do · độ tin · nguồn

**Traceability:** AP v3.2.2 §4.5.3.2 · §4.5.3.3 · AC17 · AC21.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** svc_start/end (đợt 2) · id_payee · invoice; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 24 · A1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 25 · A2 — Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối)

**Traceability:** AP v3.2.2 §4.5.3.2 · AC21 · AC21.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** A1.  
**Ownership:** A2 · làn DATA · wave 8 · tệp: `tools/chay_thang_voi.py`, `tests/tools/test_chay_thang_de_xuat.py` · review R1 + R2 (fls-test).

### 1. Step name

Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối)

### 2. Goal

`chay_thang_voi.py --de-xuat --mo-hinh {sonnet-5.5,opus-5.5}` in theo tháng × khối × mô hình: đề xuất / ô trống · khớp / đề xuất · ca phải-người bị nối; `mong` X_p 95 % · X_c 50 % (chủ 30/11), ĐỎ khi khác. Fleet eval 5 vòng = PROPOSED giai đoạn sau.

### 3. Scope

- **Gồm:** mở rộng report WO-375 (nhánh `isp/THANG` phải gộp trước)
- **Ngoài:** chạy thật (chủ chạy `--that`)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: `tools/chay_thang_voi.py` · `docs/ITL/06_Agent/thang/`.

### 5. Preconditions

A1 done · WO-375 gộp (bộ thử bỏ 2024-10..12 — chủ 30/11). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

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
4. **Known limitations:** chạy thật (chủ chạy `--that`); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 25 · A2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 26 · G1 — Bật G1 trên staging + nhãn Nhận/Sửa/Bỏ vào phép đo

**Traceability:** AP v3.2.2 §4.5.3.4 · C6 · AC21.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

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
4. **Known limitations:** G2; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 26 · G1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 27 · NF1 — Cổng NFR: xử lý dữ liệu một ngày ≤ 5 phút (chủ 30/11) — đo, in theo bước + mô hình

**Traceability:** AP v3.2.2 AC22 · §4.5.4.3 · AC22.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** J3, B1.  
**Ownership:** NF1 · làn DATA · wave 9 · tệp: `tools/do_thoi_gian_lo.py`, `tests/tools/test_do_thoi_gian_lo.py` · review R1 + R2 (fls-test).

### 1. Step name

Cổng NFR: xử lý dữ liệu một ngày ≤ 5 phút (chủ 30/11) — đo, in theo bước + mô hình

### 2. Goal

`tools/do_thoi_gian_lo.py --lo <id>` in thời gian nạp + A1 + A2 + A3 + A4 của một lô MỘT NGÀY, theo mô hình; `mong` tổng ≤ 300 s, khác ⇒ ĐỎ nêu bước chậm nhất; dữ liệu từ `fls_agent_vong` (đồng hồ của lượt), ⛔ đồng hồ tay.

### 3. Scope

- **Gồm:** công cụ đo + bài canh với Job/mô hình GIẢ có độ trễ cài sẵn
- **Ngoài:** tối ưu (bước khác nếu ĐỎ)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: `tools/do_thoi_gian_lo.py`.

### 5. Preconditions

J3 · B1 done; số thật do chủ chạy trên staging. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- NF1-1 · mô hình GIẢ trễ 10 s/bước ⇒ tổng đúng, XANH
- NF1-2 · cài trễ 400 s ở A3 ⇒ ĐỎ 'A3 chậm nhất' (chứng minh cổng)
- NF1-3 · lô ⛔ có lượt ⇒ ĐỎ 'chưa đo được', ⛔ 0

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

công cụ + bài.

### 8. Exit criteria

- NF1-1…3 xanh; số thật ghi vào BG khi chủ chạy
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** NF1-1, NF1-2, NF1-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tools/do_thoi_gian_lo.py`, `tests/tools/test_do_thoi_gian_lo.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** tối ưu (bước khác nếu ĐỎ); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 27 · NF1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 28 · I1 — Tích hợp cuối UF-3.1 → 3.9 trên kho test

**Traceability:** AP v3.2.2 §4.5.5 · AC12–AC24 · AC12–AC20 · AC23 · AC24.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T4b, J3, K1, O3, H1, P1, G1, NF1.  
**Ownership:** I1 · làn BE · wave 14 · tệp: `tests/tich_hop/test_uf3.py` · review R1 + R2 (fls-test).

### 1. Step name

Tích hợp cuối UF-3.1 → 3.9 trên kho test

### 2. Goal

Một bài Playwright + PG đi trọn UF-3.1→3.9 với fixture tổng hợp và Job/mô hình GIẢ, kèm ba nhánh lỗi: tệp có cột cấm · job LỖI rồi chạy lại · sửa sau ký.

### 3. Scope

- **Gồm:** bài xuyên suốt + bảng phủ AC
- **Ngoài:** mô hình thật · Cloud Run thật (chủ chạy staging)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

Test: `tests/nghiem_thu/` là của fls-test ⇒ bài đặt ở `tests/tich_hop/test_uf3.py`.

### 5. Preconditions

mọi bước phụ thuộc done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- I1-1 · UF-3 trọn ⇒ CSV ITL adjust + CCR tháng đã ký
- I1-2 · cột cấm ⇒ dừng ở 3.3
- I1-3 · LỖI → chạy lại ⇒ 1 lượt XONG, đề xuất ⛔ nhân đôi
- I1-4 · sửa sau ký ⇒ CHUA_KY, đầu ra khoá
- I1-7 · lô thiếu H1000 ⇒ mượn kỳ trước, đầu ra có cờ MƯỢN (UF-3.10)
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

1. **Test cases:** I1-1, I1-2, I1-3, I1-4, I1-7, I1-6, I1-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/tich_hop/test_uf3.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** mô hình thật · Cloud Run thật (chủ chạy staging); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 28 · I1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 29 · VH1 — Lịch sử nối chỉ-thêm `fls_hoc_noi` — mỗi cú Nhận/Sửa/Bỏ thành một ca học có vân tay lô

**Traceability:** AP v3.2.2 §4.5.3.5 (a) · AC25.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** I1.  
**Ownership:** VH1 · làn BE · wave 15 · tệp: `fls/db/migrations/0034_hoc_noi.sql`, `fls/repo/hoc_noi.py`, `tests/repo/test_hoc_noi_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Lịch sử nối chỉ-thêm `fls_hoc_noi` — mỗi cú Nhận/Sửa/Bỏ thành một ca học có vân tay lô

### 2. Goal

Mỗi lần `ghi_tay` ghi từ F10 ⇒ thêm một dòng `fls_hoc_noi(adjustment_id, lo_id, van_tay_lo, khoa_ca, khoi, gia_tri_chot, ly_do, luc)` chỉ-thêm; sửa lại ⇒ dòng mới; ⛔ ghi `fls_itl` (INV-I08).

### 3. Scope

- **Gồm:** di trú bảng chỉ-thêm + ghi trong cùng giao dịch với `ghi_tay`
- **Ngoài:** agent đọc (VH2) · chấm (VH3)
- **Khái niệm mới:** không có (persistence đã có)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DB: `fls/db/migrations/0034_hoc_noi.sql`. BE: `fls/repo/hoc_noi.py` (gọi từ tuyến R2).

### 5. Preconditions

I1 done (luồng cơ bản chạy trọn). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- VH1-1 · một cú Nhận ⇒ đúng 1 dòng hoc_noi trỏ đúng adjustment_id
- VH1-2 · sửa lại ⇒ 2 dòng, dòng cũ còn
- VH1-3 · 0 UPDATE/DELETE trên fls_hoc_noi · fls_itl (bẫy trigger)
- VH1-4 · ⛔ cột email / số tài khoản trong bảng

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

bảng + repo + bài.

### 8. Exit criteria

- VH1-1…4 xanh · pg_verify · ERD sinh lại
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** VH1-1, VH1-2, VH1-3, VH1-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/db/migrations/0034_hoc_noi.sql`, `fls/repo/hoc_noi.py`, `tests/repo/test_hoc_noi_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** agent đọc (VH2) · chấm (VH3); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 29 · VH1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 30 · VH2 — A2/A3 đọc K ca lịch sử cùng khoá làm bằng chứng (ZDR, trường tối thiểu, mốc cắt)

**Traceability:** AP v3.2.2 §4.5.3.5 (★A · c) · AC17 · AC25.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** VH1.  
**Ownership:** VH2 · làn BE · wave 16 · tệp: `fls/agent/truy_hoi_hoc.py`, `tests/agent/test_truy_hoi_hoc.py` · review R1 + R2 (fls-test).

### 1. Step name

A2/A3 đọc K ca lịch sử cùng khoá làm bằng chứng (ZDR, trường tối thiểu, mốc cắt)

### 2. Goal

Lời gọi A2.04 / A3 nhận thêm tối đa K ca `fls_hoc_noi` cùng đối tác / khoá, chỉ ca có `luc` < mốc cắt của lượt; trường gửi = khoá đối tác · nội dung rút · giá trị chốt · lý do; định tuyến OpenRouter `zdr: true`; lý do đề xuất trích ca nào đã dùng.

### 3. Scope

- **Gồm:** bộ truy hồi + khuôn đưa vào lời gọi + trích ca trong lý do
- **Ngoài:** fine-tune (REJECTED)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

BE: `fls/agent/truy_hoi_hoc.py` · skill A2.04 / A3 05.

### 5. Preconditions

VH1 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- VH2-1 · ca có `luc` ≥ mốc cắt ⇒ ⛔ vào lời gọi
- VH2-2 · lời gọi ⛔ chứa `PM_COT_RIENG_TU` / Số tài khoản / Tên tài khoản (bài canh)
- VH2-3 · định tuyến zdr bật (bài canh cấu hình)
- VH2-4 · bar 0 giữ: mô hình GIẢ 'nối hết' ⇒ 0 phải-người · 0 L3

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module + bài.

### 8. Exit criteria

- VH2-1…4 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** VH2-1, VH2-2, VH2-3, VH2-4 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/agent/truy_hoi_hoc.py`, `tests/agent/test_truy_hoi_hoc.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** fine-tune (REJECTED); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 30 · VH2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 31 · VH3 — Chấm tách theo thời gian/lô + tháng giữ riêng — agent ⛔ tự chấm trên ca đã học

**Traceability:** AP v3.2.2 §4.5.3.5 (b) · AC25 · AC25.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** VH1.  
**Ownership:** VH3 · làn DATA · wave 16 · tệp: `tests/tools/test_cham_theo_phien.py` · review R1 + R2 (fls-test).

### 1. Step name

Chấm tách theo thời gian/lô + tháng giữ riêng — agent ⛔ tự chấm trên ca đã học

### 2. Goal

`fleet_eval_voi.py --theo-phien --moc-cat <ngày>` chỉ chấm lô sau mốc cắt; máy kiểm băm khoá ca lịch sử ∩ tập chấm = ∅ (khác ⇒ ĐỎ); một tháng giữ riêng khai trong cấu hình; report in mốc cắt · số ca loại · checksum skill + checksum luật nối.

### 3. Scope

- **Gồm:** tách tập + kiểm giao + report theo phiên
- **Ngoài:** chạy thật (chủ)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: `tools/fleet_eval_voi.py` (nhánh isp/OR · THANG gộp trước).

### 5. Preconditions

VH1 done · WO-375 + isp/OR gộp. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- VH3-1 · cài 1 ca lịch sử vào tập chấm ⇒ ĐỎ 'giao ≠ ∅' (chứng minh cổng)
- VH3-2 · tháng giữ riêng ⛔ xuất hiện ở lịch sử
- VH3-3 · report thiếu checksum ⇒ ĐỎ

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

cổng chấm + report.

### 8. Exit criteria

- VH3-1…3 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** VH3-1, VH3-2, VH3-3 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/tools/test_cham_theo_phien.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** chạy thật (chủ); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 31 · VH3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 32 · LN1 — Bộ luật nối của chủ vào skill A2 — version + checksum (CHỜ TỆP CỦA CHỦ)

**Traceability:** AP v3.2.2 §4.5.3.5 (bộ luật nối — PROPOSED) · AC25.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** I1.  
**Ownership:** LN1 · làn DATA · wave 15 · tệp: `fls/agent/skill/A2_PR_MAP/06_luat_noi_chu.md`, `tests/agent/test_luat_noi_chu.py` · review R1 + R2 (fls-test).

### 1. Step name

Bộ luật nối của chủ vào skill A2 — version + checksum (CHỜ TỆP CỦA CHỦ)

### 2. Goal

Tệp luật nối chủ gửi được đặt ở `fls/agent/skill/A2_PR_MAP/06_luat_noi_chu.md` (hoặc bảng IX nếu dạng bảng) có version; checksum in trên report eval; luật ⛔ nới chặn tất định WO-379 (bài canh).

### 3. Scope

- **Gồm:** đặt tệp + checksum + bài canh 'luật ⛔ mở ca phải-người'
- **Ngoài:** viết luật thay chủ
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: skill A2 + `fls/agent/cong_skill.py` (checksum).

### 5. Preconditions

**BLOCKED — chờ chủ gửi bộ luật nối** (chủ 30/11: “Tôi sẽ chuẩn bị thêm 1 bộ rules nối cho agents và gửi lại”). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- LN1-1 · checksum tệp luật xuất hiện trên report
- LN1-2 · luật cố mở ca dạng D/E/F/L3 ⇒ chặn tất định vẫn thắng (0 bị nối)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

skill luật + bài.

### 8. Exit criteria

- LN1-1…2 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** LN1-1, LN1-2 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/agent/skill/A2_PR_MAP/06_luat_noi_chu.md`, `tests/agent/test_luat_noi_chu.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** viết luật thay chủ; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 32 · LN1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 33 · LN2 — Vòng test sau luật nối + lịch sử: recall / nối sai / phải-người theo phiên, 2 mô hình

**Traceability:** AP v3.2.2 §4.5.3.3 (rủi ro ACCEPTED) · §4.5.3.5 · AC21 · AC25.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** LN1, VH2, VH3.  
**Ownership:** LN2 · làn DATA · wave 17 · tệp: `docs/ITL/05_FleetEval/vong/` · review R1 + R2 (fls-test).

### 1. Step name

Vòng test sau luật nối + lịch sử: recall / nối sai / phải-người theo phiên, 2 mô hình

### 2. Goal

Chủ chạy vòng test Sonnet 5.5 · Opus 5.5 trên tập giữ riêng: in recall phải-nối so với mốc 0,45–0,48 (trước WO-379) và 0,0–0,033 (sau), giữ bar 0; ⛔ đặt ngưỡng recall thay chủ — báo số để chủ quyết.

### 3. Scope

- **Gồm:** lệnh chạy + trang report
- **Ngoài:** fleet eval 5 vòng (PROPOSED)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0

### 4. Components touched

DATA: `tools/fleet_eval_voi.py --theo-phien` · `docs/ITL/05_FleetEval/vong/`.

### 5. Preconditions

LN1 · VH2 · VH3 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- LN2-1 · report có 4 ô (2 mô hình × 2 bể) + mốc trước/sau
- LN2-2 · bar 0 ĐỎ nếu > 0 (chứng minh bằng mô hình GIẢ)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

report vòng test.

### 8. Exit criteria

- LN2-1…2 xanh; số thật do chủ chạy
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** LN2-1, LN2-2 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`docs/ITL/05_FleetEval/vong/`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** fleet eval 5 vòng (PROPOSED); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 33 · LN2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## 4. Phần cuối kế hoạch

- **Tích hợp cuối:** I1 đi trọn UF-3.1 → 3.9 + ba nhánh lỗi; phủ AC12–AC20 + AC23 bằng bài. AC21 (độ đúng thật) và AC22 (thời gian thật) đo bằng **vòng thật do chủ chạy** (A2 `--that` trên 3 tháng · một ngày thật trên staging) — biên còn mô phỏng trong ISP: mô hình, Cloud Run Job, IAP.
- **Biên mô phỏng:** mô hình GIẢ · Job giả · header IAP giả · fixture tổng hợp (⛔ giá trị thật).
- **Chặn bởi chủ:** C1 (X_p · X_c · T) → A2 · G1 · C4 → Q1 → K1 · C5 → P1 · C7 → O2a — mọi câu có khuyến nghị (AP §4.5.5.4).
- **Vòng học (sau I1, QĐ-ITL-153):** VH1 lịch sử chỉ-thêm → VH2 truy hồi làm bằng chứng · VH3 chấm tách theo thời gian → LN2 vòng test; LN1 **blocked** chờ bộ luật nối của chủ. Rủi ro recall A2.04 (0–0,033) chủ CHẤP NHẬN ⇒ ⛔ bước sửa recall trên găng.
- **Chặn bởi gộp nhánh ngoài ISP:** WO-383 · WO-387 → J1 · WO-379 → A1 · WO-375 → A2.
- ⛔ Chưa chạy bước nào. Xin xác nhận breakdown trước khi orchestrator phát WO đầu (N0).
