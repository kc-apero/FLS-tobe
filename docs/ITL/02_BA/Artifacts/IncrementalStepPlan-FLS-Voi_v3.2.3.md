# IncrementalStepPlan-FLS-Voi v3.2.3

> **ISP v3.2.3** — cùng số với AP v3.2.3 nó thực thi (apr-build-ap §A.30). Sinh bởi `docs/ITL/_tools/sinh_isp_voi_v323.py` (2026-11-30), dựng trên danh sách bước của v3.2.2; bộ sinh ĐỎ khi bước thiếu trường, phụ thuộc trỏ vào bước không có, DAG có chu trình, ước lượng trần > 4h, tệp sở hữu trùng trong một wave, đường găng khai ≠ máy tính, AC26–AC35 không bước nào phủ, hoặc AP ghim sai sha256.
> ⛔ **Chưa triển khai.** Bản chia bước để duyệt. ISP v3.2.2 **đóng băng** (bản chủ xem cùng AP v3.2.2); v3.2.3 = v3.2.2 + A1 nhận tệp gốc: **5 bước sửa** (R0 đã gộp · T1 · T1b · P1 · I1) + **16 bước mới** `AX0…AX15` (AX11–AX15 = **báo cáo đủ/thiếu so với RI + Bổ sung tệp** — lời chủ bổ sung 30/11). ISP 3.1.2 (HD1/HD2) giữ nguyên hiệu lực.

## 1. Phần đầu kế hoạch

| Mục | Giá trị |
|---|---|
| Project | FLS — sổ cái ITL code hoá · luồng vận hành đầu tiên của kế toán, nay nhận **TỆP GỐC**: A1 đề xuất bản ánh xạ → người duyệt → MÃ chuẩn hoá về RI → A4 đối chiếu Σ |
| Ngày lập | 2026-11-30 |
| AP baseline | `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html` · v3.2.3 · sha256 `cda75a174522d037d1581c8a4973f936b6d7770696166ab9b02944aba52ba23c` · thêm §4.5.1.4 · §4.5.1.5 · §4.5.2.5 · §4.5.5.5 · Figure 4.5.4.2-c / -d / -e · UF-3.11–3.16 · AC26–AC35 · 0 lỗi ở ap-status-check · toc-tree-check · figure-section-check |
| Phiên bản ISP | 3.2.3 (= AP 3.2.3). ISP 3.2.2 đóng băng. Trước đó: 3.2.2 = quyết định chủ C1–C8 + vòng học; 3.2.1 = 3 bước FE theo màn; 3.2.0 = luồng tải CSV. ISP 3.1.2 vẫn là kế hoạch HD1/HD2 |
| Lời chủ 30/11 (WO-403) | *"agent 1 xử lý việc này, tôi sẽ đưa lên các file như vậy và agents phải xử lý, duỗi và đưa về đúng định dạng. Đó là mục đích của agents 1."* ⇒ phương án A: *"Đồng ý phương án A"* (B · C bị bác — AP §4.5.1.4). **Bổ sung cùng ngày (qua orchestrator):** *"kế toán vẫn upload lên các file mà họ có, thiếu hay cần bổ sung file gì để đạt được RI thì agents trả kết quả và họ sẽ bổ sung"* ⇒ báo cáo đủ/thiếu + vòng bổ sung tệp (AP §4.5.1.5 · AX11–AX15) |
| `QĐ-ITL-154` | thay MỘT PHẦN `QĐ-ITL-109`: đổi — FLS chở phép chuẩn hoá cho đường TẢI TỆP dưới dạng bản ánh xạ đã duyệt + mã tất định, ⛔ mô hình chạm tiền; còn — đường Đọc sheet `R \|` (vùng CHUẨN) · F04 ⛔ màn dán · `GAP-SCR-11` đóng · `fls_khai_cot` (AP §4.5.1.4) |
| Project instructions | `CLAUDE.md` (Đ1–Đ5, cổng, bẫy, riêng tư) · `docs/ITL/01_Orchestrator/10_HOP_DONG_AGENT.md` (phiếu WO/HOI·TL/BG/KQ) |
| Repo / nhánh | `kc-apero/FLS-tobe` · nhánh làm việc `claude/bold-galileo-zukpaf` (nền đo `c34d067`) · nhánh bước `claude/bold-galileo-zukpaf-isp/<ID>` · main ⛔ |
| Trạng thái hệ thống (đo 30/11) | R0 = WO-395 **đã gộp `7ae0917`** (`tools/ri_thang.py`: 7 mẫu ngày · 4 mẫu số · 5 luật vân tay · bộ đọc 4 họ) · `fls_khai_cot` (DD-I10) cho 68 dòng chảy Sheets · A1 hiện chỉ chứng minh ảnh đủ dòng (`00_he_thong.md`) · 4 agent qua OpenRouter · F01–F04 · F08 · `ghi_tay.py`. Chưa gộp: `isp/OR` · `isp/THANG` · `isp/A204` · `isp/KQWEB`; WO-387 MO ⛔ mã. ⛔ có mã xuất `so-chi-pm` (grep 0 ở `c34d067`) |
| Phụ thuộc ngoài ISP | AX0 · AX10 cần **SA chỉ-đọc** ở máy chạy (`FLS_GSHEETS_SA_JSON_B64`, có ở phiên cloud) — **⛔ chờ tiêu đề của chủ**; 4 tệp chủ là lô thật đầu tiên · J1 cần WO-383 + WO-387 gộp · A1 cần WO-379 gộp · A2 cần WO-375 gộp |
| Nguồn đã đọc | AP v3.2.2 (nền) + v3.2.3 §4.5.1.4–5 · §4.5.2.5 · §4.5.5.5 · `WO-403` · `BG-392` · `tools/ri_thang.py` :66-93 · :235-390 · `fls/adapters/sao_ke.py` (mở đầu) · BA-05 DD-I06 · `Ra-soat-Cau-truc-R-va-ERD.md` §2.1 · `fls/db/migrations/0016_khai_cot.sql` · `fls/agent/skill/A1_RI/00_he_thong.md` · `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` · `docs/ITL/_tools/sinh_isp_voi_v322.py`. **Đo SA chỉ-đọc 30/11 (phiên này):** vị trí + bố cục 72 tab `R \|` · nguồn H1000 (AP §4.5.1.4). **Chưa đọc được:** 4 tệp CSV của chủ · mã xuất `so-chi-pm` · workbook HR chứa `H1350.Payroll` |
| agent_count | **4** — BE · FE · DATA · HẠ TẦNG; mỗi agent một bước đang chạy (luật ISP 3.1.2 §2.1) |
| review_rounds | **2** — R1 (KQ) quét toàn diff · R2 cuối chỉ phần đổi sau R1; gộp khi R2 ĐẠT 0 CHẶN · 0 NÊN SỬA (skill isp-gop-buoc) |
| Đơn vị ước lượng | giờ-agent; nửa ngày = 4 giờ (giả định ISP 3.1.2); ước lượng dựa trên mã đã đọc, độ tin vừa; bước AX0 · AX5 · AX10 độ tin thấp (chưa chạy với SA) |
| Tổng | 50 bước · 137–187 giờ-agent · 17 wave (máy xếp theo phụ thuộc) · theo làn: BE 31 · DATA 10 · FE 8 · HẠ TẦNG 1 |
| Đường găng | R0 → N0 → T1 → T2 → T5 → J1 → R1a → R1b → R2 → K1 → O2a → O2b → O3 → I1 (Σ trần 54 h — tới I1). **Chuỗi tệp gốc + đủ/thiếu** (đường dài nhất tới AX15, máy tính): R0 → N0 → T1 → T2 → AX4 → AX5 → T1b → AX6 → AX7 → AX12 → AX14 → AX15 = 46 h — **ngắn hơn găng 4 h** ⇒ đi SONG SONG với găng, ⛔ làm găng dài thêm (mọi con số do `kiem()` tính, ⛔ khai tay) |

### 1.1 Phạm vi

| | Gồm | Ngoài (lý do) |
|---|---|---|
| Vào | tải CSV bốn họ + soát T1–T8 + A1 nhận họ (T1 · T1b) + lô/ảnh chỉ-thêm (N0 · T2–T5) · luật mượn (B1) · H1000 qua bộ đọc L1 (H1) · PLT nạp tệp chủ (P1) | đồng bộ tự động FPS/H1000/PLT · sao kê thô ngoài đường tải tệp (đường Sheets `QĐ-ITL-109` giữ) |
| **Tệp gốc (v3.2.3)** | nhận khuôn · A1 đề xuất ánh xạ (T1b) · lưu chỉ-thêm (AX4) · nhận khuôn/lệch tiêu đề (AX5) · lõi áp (AX1 · AX2) · đối chiếu Σ (AX3) · duyệt (AX6 · AX9) · nối vào lô (AX7 · AX8) · chấm khuôn giữ riêng (AX10) · đo bố cục `R \|` bằng SA (AX0) · **báo cáo đủ/thiếu so với RI + Bổ sung tệp** (AX11 tính · AX12 lưu · AX13 gợi ý nguồn · AX14 API + khoá chạy · AX15 màn) | phép `DUOI` (duỗi bảng rộng) · bút toán Nợ/Có từ khoản lương (Q3 = A: kế toán khai bảng hạch toán) · đồng bộ tự động |
| Agent | job theo lô (J1 · J2) · A3 đề xuất 3 khối hd · cdt1 · pay_type + đo (A1 · A2) · G1 (G1) | svc_start/end (đợt 2) · id_payee · invoice (⛔ agent) · G2+ |
| Người | F10 đọc · sửa (R1a · R1b · R2) · actor = tài khoản chung (Q1) · ký lô/kỳ (K1) · **duyệt ánh xạ (AX6 · AX9)** | SSO + vai · maker-checker |
| Ra | ITL adjust CSV khuôn A–R + S:AT + cờ MƯỢN (O1) · CCR tháng + IX.CCR (O2a · O2b · O3) | ghi ngược Sheets (QĐ-ITL-34) · PDF · tệp thứ 5 Treasury |

### 1.1b Màn dự kiến → bước (AP v3.2.3 §4.5.4)

| Màn (Figure) | UF-3 | Bước FE | Bước BE nuôi nó |
|---|---|---|---|
| Bản đồ màn (4.5.4.1) | 3.1–3.16 | T4 (đổi tab ④) · AX9 (hộp thứ bảy) · R1b (thêm tab ⑦) | — |
| F04 › Tải lô (4.5.4.2-a) | 3.1–3.3 · 3.10 | T4 | T1 · T1b · T3 · B1 |
| **F04 › Tải lô, khuôn mới (4.5.4.2-c)** | 3.11 · 3.13 · 3.14 | AX8 | AX5 · AX7 · AX3 · AX4 |
| **Duyệt ánh xạ (4.5.4.2-d)** | 3.12 | AX9 | AX6 · T1b · AX2 · AX3 |
| **F04 › báo cáo đủ/thiếu + Bổ sung tệp (4.5.4.2-e)** | 3.15 · 3.16 | AX15 | AX11 · AX12 · AX13 · AX14 |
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
| D5 | Fixture | chỉ giá trị tổng hợp; tiêu đề đúng chữ đo; `quet_pii_repo` 0 (⛔ bản thô vào repo) | N0 · AX0 · AX1 |
| D6 | `fls_adjustment.actor` hiện có hàng mang email (UAT 01/10, QĐ-ITL-150) | từ Q1 trở đi actor = tên tài khoản phiên; ⛔ sửa hàng cũ (chỉ-thêm) — ghi lại ở BG | Q1 |
| D7 | `nap_that` nằm ở `tools/` — `fls/` có được import không (`lint-imports`) | tách lõi thuần sang `fls/nap/` trong T5 nếu hợp đồng tầng cấm; xác minh đầu bước | T5 |
| D8 | Hàm ngày/số của R0 (`phan_tich_ngay` · `suy_thu_tu_ngay` · `chuan_so`) nằm ở `tools/ri_thang.py` (WO-395, đã gộp) — `fls/nap_csv/anh_xa.py` dùng thế nào | tách hàm thuần sang `fls/nap_csv/doc_o.py`, để `tools/ri_thang.py` import lại (một sửa nhỏ, ghi ở BG) + bài canh MỘT bản duy nhất (như `test_CHI_MOT_BAN_KHAI`); ⛔ chép hai bản | AX1 |
| D9 | Số di trú cho 3 bảng ánh xạ | `0035_anh_xa.sql` (0029–0034 đã dành cho các bước v3.2.2); xác minh `ls fls/db/migrations` đầu AX4 | AX4 |
| D10 | Trần USD cho lời gọi A1 đề xuất ánh xạ (xảy ra TRƯỚC khi có lô) | tính vào trần C3 của lô gây ra nó; xem trước khuôn chưa có lô: trần riêng nhỏ do cấu hình (đề xuất $0,10 / khuôn — chủ đổi được) | T1b |
| D11 | Ngưỡng giống S và heuristic hàng tiêu đề | tham số BẮT BUỘC (không đặt ⇒ ĐỎ); đo bằng SA trên 72 tab `R \|` (AX0) — đề xuất khởi đầu 0,6 (Jaccard), ⛔ coi là đã đo | AX5 |
| D12 | Danh mục nguồn đã đo (lời nhắc + gợi ý) lấy ở đâu — chép tay hay sinh từ AP/BA-05 | dữ liệu (`nguon_da_do`) KÈM bài đối chiếu với bảng AP §4.5.2.1 (đếm cột); ⛔ chép tên cột lần hai ngoài khai sẵn có | AX11 |

Quyết định **chủ 30/11** *("đồng ý các đề xuất", qua orchestrator — `QĐ-ITL-155`)*: **C9** A1 đọc TÊN CỘT + hồ sơ + vài dòng mẫu đã che tiền (B · C bác) → T1b · AX10 · **Q1** `so-chi-pm` = tệp THỬ khuôn, ⛔ FPS thật, ⛔ tập giữ riêng → AX10 · **Q2** màn Duyệt ánh xạ = phân đoạn thứ ba của tab ④ → AX9 · **Q3** tệp lương: đổi tên/duỗi, bảng hạch toán do kế toán khai, ⛔ mô hình đề xuất TK → AX1. **Q4** cột nào BẮT BUỘC để một họ ĐỦ RI: **A** chỉ khoá giao dịch (bank 6 · FPS 2 · H1000 KEY7; PLT chờ chủ khai) *(chủ 30/11: "đồng ý khuyến nghị")* → AX11. C1–C8 đã chốt trước (AP §4.5.1.1 · §4.5.5.4).

## 2. Dependency và lịch thực hiện

### 2.1 Cạnh phụ thuộc và wave

```
                   (gốc)  →  R0   wave 1
                      R0  →  N0   wave 2
                      N0  →  T1   wave 3
                T3 + AX5  →  T1b  wave 7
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
          T1b + T5 + AX6  →  P1   wave 9
                      J1  →  A1   wave 7
                      A1  →  A2   wave 8
                 A2 + R2  →  G1   wave 10
                 J3 + B1  →  NF1  wave 9
T4b + J3 + K1 + O3 + H1 + P1 + G1 + NF1 + AX9 + AX15  →  I1   wave 14
                      I1  →  VH1  wave 15
                     VH1  →  VH2  wave 16
                     VH1  →  VH3  wave 16
                      I1  →  LN1  wave 15
         LN1 + VH2 + VH3  →  LN2  wave 17
                      R0  →  AX0  wave 2
                      N0  →  AX1  wave 3
                     AX1  →  AX2  wave 4
                     AX2  →  AX3  wave 5
                AX1 + T2  →  AX4  wave 5
                AX4 + T1  →  AX5  wave 6
               T1b + AX3  →  AX6  wave 8
                AX6 + T3  →  AX7  wave 9
                AX7 + T4  →  AX8  wave 10
                     AX8  →  AX9  wave 11
               T1b + AX0  →  AX10 wave 8
               AX1 + AX4  →  AX11 wave 6
              AX11 + AX7  →  AX12 wave 10
              AX11 + T1b  →  AX13 wave 8
        AX12 + J2 + AX13  →  AX14 wave 11
              AX14 + AX8  →  AX15 wave 12
```

### 2.2 Bảng phân công

| Bước | Tên | Làn (owner) | Phụ thuộc | Wave | Tệp sở hữu | Ước lượng | AP | AC | Trạng thái | Review |
|---|---|---|---|---|---|---|---|---|---|---|
| **R0** | G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR tháng (= WO-395 · chủ chạy · Sonnet 5.5 + Opus 5.5) — ĐÃ GỘP `7ae0917` | DATA | — | 1 | `tools/xuat_ri_csv.py`<br>`tools/chay_ri_thang.py` | 3–4 h | §4.5.2.1 · §4.5.4.3–4 · AP32_luong_co_ban.md §1–§4 | AC23 · AC21 (một tháng) | done — đã gộp `7ae0917` (R2 cuối KQ-398 ĐẠT CÓ ĐIỀU KIỆN) | R1 · R2 |
| **N0** | Bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật) | DATA | R0 | 2 | `tests/fixture/csv_lo/`<br>`tools/sinh_csv_mau.py`<br>`fls/nap_csv/khai_ho.py` | 2–3 h | §4.5.2.1 · §4.5.2.3 | AC13 · AC14 · AC18 | planned | R1 · R2 |
| **T1** | Soát CSV thuần T1–T8 (⛔ kho) | BE | N0 | 3 | `fls/nap_csv/soat.py`<br>`tests/nap_csv/test_soat.py` | 3–4 h | §4.5.2.3 | AC14 · AC18 | planned | R1 · R2 |
| **T1b** | A1 nhận khuôn lạ và ĐỀ XUẤT bản ánh xạ — hồ sơ cột bằng mã, ⛔ giá trị tiền, canh 0 tiền (AC26); giữ việc nhận họ khi mơ hồ | BE | T3, AX5 | 7 | `fls/agent/skill/A1_RI/05_nhan_ho.md`<br>`fls/agent/skill/A1_RI/06_de_xuat_anh_xa.md`<br>`fls/nap_csv/nhan_ho_a1.py`<br>`fls/nap_csv/de_xuat_anh_xa.py`<br>`tests/nap_csv/test_nhan_ho_a1.py`<br>`tests/nap_csv/test_de_xuat_anh_xa.py` | 3–4 h | §4.5.2.5 ② · §4.5.2.2 · C2 | AC26 · AC30 · AC31 | planned | R1 · R2 |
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
| **P1** | PLT: nạp tệp PLT chủ tải (C5 chủ 30/11) — họ do A1 nhận lần đầu, bản khai chủ ký | BE | T1b, T5, AX6 | 9 | `tests/nap_csv/test_nap_plt_pg.py` | 3–4 h | §4.5.2.4 · C5 | AC13 | planned | R1 · R2 |
| **A1** | A3 đề xuất ô hd · cdt1 · pay_type có lý do · độ tin · nguồn | BE | J1 | 7 | `fls/agent/skill/A3_SI_ITL/05_de_xuat_o.md`<br>`tests/agent/test_de_xuat_o.py` | 3–4 h | §4.5.3.2 · §4.5.3.3 | AC17 · AC21 | blocked — chờ gộp nhánh ngoài ISP | R1 · R2 |
| **A2** | Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối) | DATA | A1 | 8 | `tools/chay_thang_voi.py`<br>`tests/tools/test_chay_thang_de_xuat.py` | 3–4 h | §4.5.3.2 · AC21 | AC21 | blocked — chờ gộp nhánh ngoài ISP | R1 · R2 |
| **G1** | Bật G1 trên staging + nhãn Nhận/Sửa/Bỏ vào phép đo | BE | A2, R2 | 10 | `tests/repo/test_muc_g.py` | 2–3 h | §4.5.3.4 · C6 | AC21 | planned | R1 · R2 |
| **NF1** | Cổng NFR: xử lý dữ liệu một ngày ≤ 5 phút (chủ 30/11) — đo, in theo bước + mô hình | DATA | J3, B1 | 9 | `tools/do_thoi_gian_lo.py`<br>`tests/tools/test_do_thoi_gian_lo.py` | 2–3 h | AC22 · §4.5.4.3 | AC22 | planned | R1 · R2 |
| **I1** | Tích hợp cuối UF-3.1 → 3.9 trên kho test | BE | T4b, J3, K1, O3, H1, P1, G1, NF1, AX9, AX15 | 14 | `tests/tich_hop/test_uf3.py` | 3–4 h | §4.5.5 · AC12–AC35 | AC12–AC20 · AC23 · AC24 · AC26–AC29 · AC31–AC35 | planned | R1 · R2 |
| **VH1** | Lịch sử nối chỉ-thêm `fls_hoc_noi` — mỗi cú Nhận/Sửa/Bỏ thành một ca học có vân tay lô | BE | I1 | 15 | `fls/db/migrations/0034_hoc_noi.sql`<br>`fls/repo/hoc_noi.py`<br>`tests/repo/test_hoc_noi_pg.py` | 3–4 h | §4.5.3.5 (a) | AC25 | planned | R1 · R2 |
| **VH2** | A2/A3 đọc K ca lịch sử cùng khoá làm bằng chứng (ZDR, trường tối thiểu, mốc cắt) | BE | VH1 | 16 | `fls/agent/truy_hoi_hoc.py`<br>`tests/agent/test_truy_hoi_hoc.py` | 3–4 h | §4.5.3.5 (★A · c) | AC17 · AC25 | planned | R1 · R2 |
| **VH3** | Chấm tách theo thời gian/lô + tháng giữ riêng — agent ⛔ tự chấm trên ca đã học | DATA | VH1 | 16 | `tests/tools/test_cham_theo_phien.py` | 3–4 h | §4.5.3.5 (b) · AC25 | AC25 | planned | R1 · R2 |
| **LN1** | Bộ luật nối của chủ vào skill A2 — version + checksum (CHỜ TỆP CỦA CHỦ) | DATA | I1 | 15 | `fls/agent/skill/A2_PR_MAP/06_luat_noi_chu.md`<br>`tests/agent/test_luat_noi_chu.py` | 2–3 h | §4.5.3.5 (bộ luật nối — PROPOSED) | AC25 | blocked — chờ chủ gửi bộ luật nối | R1 · R2 |
| **LN2** | Vòng test sau luật nối + lịch sử: recall / nối sai / phải-người theo phiên, 2 mô hình | DATA | LN1, VH2, VH3 | 17 | `docs/ITL/05_FleetEval/vong/` | 2–3 h | §4.5.3.3 (rủi ro ACCEPTED) · §4.5.3.5 | AC21 · AC25 | planned | R1 · R2 |
| **AX0** | Đo bố cục `R \|` bằng SA chỉ-đọc (72 tab) → khuôn thử `dev`/`giu_rieng` + đáp án; ⛔ chờ tiêu đề của chủ | DATA | R0 | 2 | `tests/fixture/khuon_goc/`<br>`tools/do_khuon_goc.py`<br>`tests/tools/test_do_khuon_goc.py` | 3–4 h | §4.5.1.4 (số đo SA) · §4.5.2.5 ⑦ · ⑨ · §4.5.5.5 | AC30 | ready — SA chỉ-đọc (⛔ chờ tiêu đề của chủ) | R1 · R2 |
| **AX1** | Lõi chuẩn hoá tất định: CHON · NGAY · SO · HANG · TRA · BO (Decimal, ⛔ float) | BE | N0 | 3 | `fls/nap_csv/anh_xa.py`<br>`tests/nap_csv/test_anh_xa.py`<br>`tests/fixture/csv_goc/` | 3–4 h | §4.5.2.5 ③ · ⑤ | AC26 · AC27 | planned | R1 · R2 |
| **AX2** | Quy tắc dấu SD-1…SD-5 — mỗi quy tắc một bài (AC28) | BE | AX1 | 4 | `fls/nap_csv/quy_tac_dau.py`<br>`tests/nap_csv/test_quy_tac_dau.py` | 2–3 h | §4.5.2.5 ④ | AC28 | planned | R1 · R2 |
| **AX3** | A4 đối chiếu Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá — đường ĐỘC LẬP (AC27) | BE | AX2 | 5 | `fls/nap_csv/doi_chieu_tep.py`<br>`fls/agent/cong_skill.py`<br>`tests/nap_csv/test_doi_chieu_tep.py` | 3–4 h | §4.5.2.5 ⑧ | AC27 | planned | R1 · R2 |
| **AX4** | Bản ánh xạ chỉ-thêm + vân tay khuôn (di trú 0035) | BE | AX1, T2 | 5 | `fls/db/migrations/0035_anh_xa.sql`<br>`fls/db/schema.py`<br>`fls/repo/anh_xa.py`<br>`tests/repo/test_anh_xa_pg.py` | 3–4 h | §4.5.2.5 ① · ⑥ | AC29 | planned | R1 · R2 |
| **AX5** | Nhận khuôn: trùng đúng · giống nhưng khác ⇒ ĐỎ R-ANHXA-03 · khuôn mới R-ANHXA-02 · hàng tiêu đề lạ R-ANHXA-01 | BE | AX4, T1 | 6 | `fls/nap_csv/khuon_goc.py`<br>`tests/nap_csv/test_khuon_goc.py` | 3–4 h | §4.5.2.5 ⑦ · ① (trạng thái 2 · 3 · 8) | AC29 | planned | R1 · R2 |
| **AX6** | API ánh xạ: đề xuất → duyệt (chỉ-thêm, tick từng quy tắc dấu) → áp theo lô | BE | T1b, AX3 | 8 | `fls/api/bang_tuyen.py`<br>`fls/api/xu_ly.py`<br>`tests/api/test_anh_xa.py` | 3–4 h | §4.5.2.5 ① · UF-3.12 | AC27 · AC28 · AC31 | planned | R1 · R2 |
| **AX7** | Nối vào tải lô: tệp gốc → (áp ánh xạ \| chờ duyệt \| ĐỎ) → đường T1/T2 | BE | AX6, T3 | 9 | `fls/nap_csv/vao_lo_goc.py`<br>`tests/nap_csv/test_vao_lo_goc_pg.py` | 2–3 h | §4.5.2.5 ① · ⑧ · UF-3.11 · 3.13 · 3.14 | AC27 · AC29 | planned | R1 · R2 |
| **AX8** | F04 › Tải lô — khuôn mới chờ duyệt · lệch tiêu đề ĐỎ · đối chiếu gốc ↔ chuẩn hoá (Figure 4.5.4.2-c) | FE | AX7, T4 | 10 | `fls/web/tep/man_f04_khuon.js`<br>`tests/web/test_f04_khuon.py` | 3–4 h | §4.5.4.2 · Figure 4.5.4.2-c · UF-3.11 · 3.13 · 3.14 | AC27 · AC29 · AC31 | planned | R1 · R2 |
| **AX9** | Màn Duyệt ánh xạ — tick quy tắc dấu · đối chiếu thử · Duyệt (Figure 4.5.4.2-d) | FE | AX8 | 11 | `fls/web/tep/man_f04_anh_xa.js`<br>`tests/web/test_f04_anh_xa.py` | 3–4 h | §4.5.4.2 · Figure 4.5.4.2-d · UF-3.12 | AC27 · AC28 · AC31 | planned | R1 · R2 |
| **AX10** | Chấm đề xuất ánh xạ trên khuôn GIỮ RIÊNG — so ĐẦU CUỐI với khối chuẩn hoá cùng tab (Sonnet 5.5 · Opus 5.5) (AC30) | DATA | T1b, AX0 | 8 | `tools/cham_de_xuat_anh_xa.py`<br>`tests/tools/test_cham_de_xuat_anh_xa.py` | 3–4 h | §4.5.2.5 ⑨ · AC30 | AC30 | planned | R1 · R2 |
| **AX11** | Bản khai RI-cần + tính ĐỦ/THIẾU bằng MÃ (phủ cột · phủ kỳ) — báo cáo đủ/thiếu so với RI (AC35) | BE | AX1, AX4 | 6 | `fls/nap_csv/ri_can.py`<br>`fls/nap_csv/du_thieu.py`<br>`tests/nap_csv/test_du_thieu.py` | 3–4 h | §4.5.1.5 ①–④ · UF-3.15 | AC32 · AC35 | planned | R1 · R2 |
| **AX12** | Sự kiện lô chỉ-thêm + báo cáo đủ/thiếu có phiên bản (di trú 0036) — Bổ sung tệp giữ lịch sử (AC34) | BE | AX11, AX7 | 10 | `fls/db/migrations/0036_lo_su_kien.sql`<br>`fls/db/schema.py`<br>`fls/repo/lo_bao_cao.py`<br>`tests/repo/test_lo_bao_cao_pg.py` | 3–4 h | §4.5.1.5 ⑤ · ⑥ · UF-3.16 | AC34 | planned | R1 · R2 |
| **AX13** | A1 gợi ý NGUỒN lấp lỗ — chỉ trong danh mục nguồn đã đo, kèm lý do; ⛔ tiền; mô hình lỗi ⇒ vẫn có lời nhắc bằng mã (AC35) | BE | AX11, T1b | 8 | `fls/agent/skill/A1_RI/07_goi_y_nguon.md`<br>`fls/nap_csv/goi_y_nguon.py`<br>`tests/nap_csv/test_goi_y_nguon.py` | 2–3 h | §4.5.1.5 ③ · ④ | AC35 | planned | R1 · R2 |
| **AX14** | API báo cáo đủ/thiếu · Bổ sung tệp · khoá Chạy agent theo đủ/thiếu (thay điều kiện T8 của J2) (AC33) | BE | AX12, J2, AX13 | 11 | `fls/api/bang_tuyen.py`<br>`fls/agent/goi_job.py`<br>`tests/api/test_du_thieu.py` | 3–4 h | §4.5.1.5 ⑤ · UF-3.15 · 3.16 | AC33 · AC34 · AC35 | planned | R1 · R2 |
| **AX15** | F04 › báo cáo đủ/thiếu so với RI + Bổ sung tệp (Figure 4.5.4.2-e) | FE | AX14, AX8 | 12 | `fls/web/tep/man_f04_du_thieu.js`<br>`tests/web/test_f04_du_thieu.py` | 3–4 h | §4.5.4.2 · Figure 4.5.4.2-e · UF-3.15 · 3.16 | AC32 · AC33 · AC34 | planned | R1 · R2 |

## 3. Các bước

## Step 0 · R0 — G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR tháng (= WO-395 · chủ chạy · Sonnet 5.5 + Opus 5.5) — ĐÃ GỘP `7ae0917`

**Traceability:** AP v3.2.3 §4.5.2.1 · §4.5.4.3–4 · AP32_luong_co_ban.md §1–§4 · AC23 · AC21 (một tháng).  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** không có.  
**Ownership:** R0 · làn DATA · wave 1 · tệp: `tools/xuat_ri_csv.py`, `tools/chay_ri_thang.py` · review R1 + R2 (fls-test).

### 1. Step name

G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR tháng (= WO-395 · chủ chạy · Sonnet 5.5 + Opus 5.5) — ĐÃ GỘP `7ae0917`

### 2. Goal

`tools/xuat_ri_csv.py` xuất 4 CSV (bank · FPS · H1000 · PLT) đúng lược đồ `AP32_luong_co_ban.md` §1; `tools/chay_ri_thang.py --thang 2026-09` chạy chuỗi agent CÁCH LY (chỉ 4 CSV + config ≤ tháng) ra `ITL_ADJUST_2026-09.csv` + `CCR_2026-09.csv` theo khuôn §2 để chủ so tay với kế toán.

### 3. Scope

- **Gồm:** phiếu WO-395 (orchestrator 30/11, nhánh `isp/RI9`); **chủ tự chuẩn bị 4 tệp và tự chạy**, vòng test 2 mô hình Sonnet 5.5 · Opus 5.5 (chủ 30/11) — ISP chỉ ghi nó làm gốc đường găng: lược đồ + khuôn đầu ra mà N0 · T1 · O1 · O2a dùng lại
- **Ngoài:** màn · ký · lô trong kho (các bước sau)
- **Khái niệm mới:** cách ly đầu vào chống overfit (AC23)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 0 · R0 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 1 · N0 — Bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật)

**Traceability:** AP v3.2.3 §4.5.2.1 · §4.5.2.3 · AC13 · AC14 · AC18.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 1 · N0 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 2 · T1 — Soát CSV thuần T1–T8 (⛔ kho)

**Traceability:** AP v3.2.3 §4.5.2.3 · AC14 · AC18.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** N0.  
**Ownership:** T1 · làn BE · wave 3 · tệp: `fls/nap_csv/soat.py`, `tests/nap_csv/test_soat.py` · review R1 + R2 (fls-test).

### 1. Step name

Soát CSV thuần T1–T8 (⛔ kho)

### 2. Goal

`soat_tep(bytes) → BaoCaoSoat` trả họ RI nhận ra + danh sách (luật, họ, số dòng/cột) đúng cho 4 tệp hợp lệ (0 ĐỎ); tệp có hàng tiêu đề nhưng ⛔ khớp họ RI nào ⇒ KHÔNG ĐỎ T1 mà trả `khuon_goc` (đường ánh xạ — AX5); ĐỎ chỉ khi ≥ 2 họ khớp hoặc ⛔ tìm ra hàng tiêu đề.

### 3. Scope

- **Gồm:** tìm hàng tiêu đề trong 10 hàng đầu bằng vân tay · nhận họ TẤT ĐỊNH (đường 1 của A1 — tệp mơ hồ đánh dấu `can_A1`, xem T1b) · bỏ cột `PM_COT_RIENG_TU` (thêm `Email cấp quản lý/ liên quan PI` — C8 chủ chốt 30/11) TRƯỚC khi đọc giá trị · kiểu/kỳ/trùng trong tệp · trần kích thước · **v3.2.3:** `0 họ khớp` đổi nghĩa — tệp đi đường khuôn gốc (§4.5.2.5), ⛔ ĐỎ ngay; ĐỎ T1 còn khi ≥ 2 họ (R-NHAN-HO-02) hoặc ⛔ có hàng tiêu đề (R-ANHXA-01)
- **Ngoài:** trùng với kho (T2) · ghi ảnh
- **Khái niệm mới:** đọc CSV tải lên (một khái niệm)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/nap_csv/soat.py` (thuần, ⛔ import `fls.db`). DB/FE: N/A.

### 5. Preconditions

N0 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- T1-1 · 4 tệp hợp lệ ⇒ 0 ĐỎ, họ đúng
- T1-2 · tệp lỗi: ≥ 2 họ khớp ⇒ ĐỎ R-NHAN-HO-02 · ⛔ hàng tiêu đề ⇒ ĐỎ R-ANHXA-01 · cột cấm T2 · … (các luật T3–T8 giữ nguyên)
- T1-3 · cột `Email Address` + `Email cấp quản lý/ liên quan PI`: giá trị ⛔ xuất hiện ở bất kỳ trường nào của BaoCaoSoat (bài canh chuỗi)
- T1-4 · hàng tiêu đề ở hàng 3 (L1) và hàng 7 (PLT) đều tìm ra; ⛔ tìm thấy ⇒ ĐỎ (Đ5)
- T1-5 · tệp có tiêu đề lạ (0 họ khớp) ⇒ `khuon_goc=True`, ⛔ ĐỎ T1 (đổi nghĩa ở v3.2.3)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module thuần + 4 nhóm bài.

### 8. Exit criteria

- T1-1…5 xanh; cổng được chứng minh ĐỎ: xoá luật T2 ⇒ T1-3 đỏ, trả nguyên
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T1-1, T1-2, T1-3, T1-4, T1-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/soat.py`, `tests/nap_csv/test_soat.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** trùng với kho (T2) · ghi ảnh; mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 2 · T1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 3 · T1b — A1 nhận khuôn lạ và ĐỀ XUẤT bản ánh xạ — hồ sơ cột bằng mã, ⛔ giá trị tiền, canh 0 tiền (AC26); giữ việc nhận họ khi mơ hồ

**Traceability:** AP v3.2.3 §4.5.2.5 ② · §4.5.2.2 · C2 · AC26 · AC30 · AC31.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T3, AX5.  
**Ownership:** T1b · làn BE · wave 7 · tệp: `fls/agent/skill/A1_RI/05_nhan_ho.md`, `fls/agent/skill/A1_RI/06_de_xuat_anh_xa.md`, `fls/nap_csv/nhan_ho_a1.py`, `fls/nap_csv/de_xuat_anh_xa.py`, `tests/nap_csv/test_nhan_ho_a1.py`, `tests/nap_csv/test_de_xuat_anh_xa.py` · review R1 + R2 (fls-test).

### 1. Step name

A1 nhận khuôn lạ và ĐỀ XUẤT bản ánh xạ — hồ sơ cột bằng mã, ⛔ giá trị tiền, canh 0 tiền (AC26); giữ việc nhận họ khi mơ hồ

### 2. Goal

Khuôn lạ (AX5 trả KHUON_MOI) ⇒ A1 trả `DE_XUAT` {ánh xạ theo lược đồ đóng, lý do một câu, độ tin}; hồ sơ cột do MÃ tính (hình dạng · % rỗng · kiểu đoán); lời gọi mang TÊN CỘT + hồ sơ + k = 3 dòng mẫu ĐÃ CHE tiền (ô tiền/số → hình dạng; số dạng tiền trong ô chữ → hình dạng; số TK/tên TK → hình dạng; chủ chốt C9 = A); canh (lược đồ · tập tiền ∩ (lời gọi ∪ đầu ra) = ∅ · chuỗi số) ĐỎ R-ANHXA-04; ghi `fls_anh_xa` trạng thái DE_XUAT. Họ mơ hồ (PLT lần đầu) ⇒ A1 nhận họ có lý do như v3.2.2.

### 3. Scope

- **Gồm:** skill `A1_RI/06_de_xuat_anh_xa.md` (+ `05_nhan_ho.md` giữ chức năng nhận họ) · `de_xuat_anh_xa.py` (hồ sơ cột · dựng lời gọi · canh · ghi DE_XUAT) · gọi mô hình có trần
- **Ngoài:** duyệt (AX6) · áp (AX1) · đối chiếu (AX3) · chấm khuôn giữ riêng (AX10)
- **Khái niệm mới:** mô hình đề xuất ánh xạ (chỉ khi khuôn mới)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/agent/skill/A1_RI/05_nhan_ho.md` · `06_de_xuat_anh_xa.md` · `fls/nap_csv/nhan_ho_a1.py` · `de_xuat_anh_xa.py`. DB: dùng AX4. FE: N/A.

### 5. Preconditions

T3 · AX5 done · mô hình GIẢ cho test · quyết D10 (trần USD lời gọi đề xuất). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- T1b-1 · khuôn đã duyệt (DA_DUYET) ⇒ 0 lời gọi mô hình (đếm)
- T1b-2 · khuôn lạ + mô hình GIẢ ⇒ DE_XUAT có lý do + độ tin + nguồn `a1:<mô hình>`
- T1b-3 · mô hình GIẢ chép một ô tiền (giá trị MỐC) vào đầu ra ⇒ ĐỎ R-ANHXA-04, đề xuất bị bỏ (AC26 — chiều ra)
- T1b-4 · quét lời gọi (kể cả dòng mẫu): tập giá trị tiền MỐC của tệp thử ∩ lời gọi = ∅ (AC26 — chiều vào)
- T1b-7 · phép che: mốc ở ô tiền VÀ ở ô chữ (ba dạng `1.234.567` · `1,234,567.89` · `1234567`) ⇒ 0 trong lời gọi; số TK/tên TK → hình dạng; bỏ bước che ⇒ T1b-4 đỏ (chứng minh cổng)
- T1b-5 · đầu ra ngoài lược đồ (phép / SD / dạng ngày ngoài danh mục) ⇒ ĐỎ
- T1b-6 · họ mơ hồ + mô hình GIẢ ⇒ họ + lý do; họ lạ / thiếu lý do ⇒ ĐỎ T1, ⛔ đoán

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

skill + 2 module + bài (chứng minh cổng ĐỎ: bỏ canh (b) ⇒ T1b-3 · T1b-4 đỏ, trả nguyên).

### 8. Exit criteria

- T1b-1…7 xanh; canh và phép che được chứng minh ĐỎ
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** T1b-1, T1b-2, T1b-3, T1b-4, T1b-7, T1b-5, T1b-6 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/agent/skill/A1_RI/05_nhan_ho.md`, `fls/agent/skill/A1_RI/06_de_xuat_anh_xa.md`, `fls/nap_csv/nhan_ho_a1.py`, `fls/nap_csv/de_xuat_anh_xa.py`, `tests/nap_csv/test_nhan_ho_a1.py`, `tests/nap_csv/test_de_xuat_anh_xa.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** duyệt (AX6) · áp (AX1) · đối chiếu (AX3) · chấm khuôn giữ riêng (AX10); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 3 · T1b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 4 · T2 — Lô + ảnh chỉ-thêm có vân tay

**Traceability:** AP v3.2.3 §4.5.2.4 · AC13.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 4 · T2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 5 · T3 — API tải lô: xem trước → nạp → đọc

**Traceability:** AP v3.2.3 §4.5.2 · UF-3.2–3.4 · AC13 · AC14.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 5 · T3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 6 · T4 — F04 › Tải CSV — tải lô (Figure 4.5.4.2-a) + đổi tab ④ Nạp nguồn · F04

**Traceability:** AP v3.2.3 §4.5.4.2 · Figure 4.5.4.2-a · AC12 · AC18.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 6 · T4 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 7 · T5 — Nạp lô → sổ: bank (L1 · dạng 7) + FPS (PM)

**Traceability:** AP v3.2.3 §4.5.2.4 · AC13.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 7 · T5 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 8 · B1 — Luật mượn kỳ liền trước — báo, mượn bản gần nhất, cờ MƯỢN, lưu nguồn + vân tay

**Traceability:** AP v3.2.3 §4.5.2.4 (luật mượn) · UF-3.10 · AC24.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 8 · B1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 9 · J1 — Job chạy chuỗi A1→A4 trên một lô

**Traceability:** AP v3.2.3 §4.5.3.1 · AC15 · AC23.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 9 · J1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 10 · J2 — Nút Chạy agent → tạo lượt + gọi Job

**Traceability:** AP v3.2.3 §4.5.3.1 · UF-3.5 · AC15.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 10 · J2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 11 · T4b — F04 › Bước 2 Nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư, dòng MƯỢN (Figure 4.5.4.2-b)

**Traceability:** AP v3.2.3 §4.5.4.2 · Figure 4.5.4.2-b · UF-3.4 · AC13 · AC14.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 11 · T4b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 12 · J3 — F04 › Bước 3 Agent chạy — dòng thời gian A1→A4, USD có nhãn nguồn, trần, ca phải-người (Figure 4.5.4.3)

**Traceability:** AP v3.2.3 §4.5.4.3 · Figure 4.5.4.3 · UF-3.5 · AC15.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 12 · J3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 13 · R1a — Tuyến đọc kết quả lô theo khối (engine | agent | người)

**Traceability:** AP v3.2.3 §4.5.4.4 · AC17.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 13 · R1a và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 14 · R1b — F10 › Kết quả · sửa (chỉ đọc) — Figure 4.5.4.4-a + tab ⑦ Duyệt lô · F10

**Traceability:** AP v3.2.3 §4.5.4.4 · Figure 4.5.4.4-a · AC12 · AC17.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 14 · R1b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 15 · R2 — Nhận · Sửa · Bỏ từ F10 qua lớp sửa có actor

**Traceability:** AP v3.2.3 §4.5.4.4 · Figure 4.5.4.4-a (rail + hộp Sửa…) · UF-3.7 · AC16.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 15 · R2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 16 · Q1 — Actor = tài khoản đăng nhập /login (một tài khoản chung — C4 chủ 30/11)

**Traceability:** AP v3.2.3 §4.5.4.4 · C4 · AC12 · AC16 · AC19.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 16 · Q1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 17 · K1 — Ký lô · Ký kỳ (BE + phân đoạn Duyệt — Figure 4.5.4.4-b)

**Traceability:** AP v3.2.3 §4.5.4.4 · Figure 4.5.4.4-b · UF-3.8 · AC19.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 17 · K1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 18 · O1 — Xuất ITL adjust CSV khuôn ITL Ledge A–R + S:AT + cột cờ MƯỢN

**Traceability:** AP v3.2.3 §4.5.4.5 · UF-3.9 · AC20.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 18 · O1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 19 · O2a — CCR tháng: ma trận Accounting theo từng ngày của tháng; EBT · EBA · DIF 'chưa đo được'

**Traceability:** AP v3.2.3 §4.5.4.5 · AC20.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 19 · O2a và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 20 · O2b — IX.CCR bản ký theo tháng + nút F10

**Traceability:** AP v3.2.3 §4.5.4.5 · AC20.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 20 · O2b và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 21 · O3 — F10 › Đầu ra — xem khuôn R:AT + cờ MƯỢN + CCR tháng + nút tải/ký (Figure 4.5.4.5)

**Traceability:** AP v3.2.3 §4.5.4.5 · Figure 4.5.4.5 · UF-3.9 · AC20.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 21 · O3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 22 · H1 — Adapter H1000 qua bộ đọc L1 (bỏ ID Payee)

**Traceability:** AP v3.2.3 §4.5.2.4 · §4.5 PR.HR · AC13.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 22 · H1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 23 · P1 — PLT: nạp tệp PLT chủ tải (C5 chủ 30/11) — họ do A1 nhận lần đầu, bản khai chủ ký

**Traceability:** AP v3.2.3 §4.5.2.4 · C5 · AC13.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T1b, T5, AX6.  
**Ownership:** P1 · làn BE · wave 9 · tệp: `tests/nap_csv/test_nap_plt_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

PLT: nạp tệp PLT chủ tải (C5 chủ 30/11) — họ do A1 nhận lần đầu, bản khai chủ ký

### 2. Goal

Tệp PLT chủ tải (⛔ MID 3) được A1 đề xuất ánh xạ lần đầu (T1b), chủ duyệt (AX6), MÃ áp (AX1–AX3) ⇒ nạp vào sổ theo loại · vendor · ngày + Combine Code; Σ tiền theo loại × tháng = Σ tệp; chủ chịu trách nhiệm tệp là số thô (ghi ở lô).

### 3. Scope

- **Gồm:** adapter PLT từ bản khai đã ký + kiểm Σ
- **Ngoài:** phân bổ AL.PLT (ISP 3.1.2)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 23 · P1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 24 · A1 — A3 đề xuất ô hd · cdt1 · pay_type có lý do · độ tin · nguồn

**Traceability:** AP v3.2.3 §4.5.3.2 · §4.5.3.3 · AC17 · AC21.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 24 · A1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 25 · A2 — Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối)

**Traceability:** AP v3.2.3 §4.5.3.2 · AC21 · AC21.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 25 · A2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 26 · G1 — Bật G1 trên staging + nhãn Nhận/Sửa/Bỏ vào phép đo

**Traceability:** AP v3.2.3 §4.5.3.4 · C6 · AC21.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 26 · G1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 27 · NF1 — Cổng NFR: xử lý dữ liệu một ngày ≤ 5 phút (chủ 30/11) — đo, in theo bước + mô hình

**Traceability:** AP v3.2.3 AC22 · §4.5.4.3 · AC22.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 27 · NF1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 28 · I1 — Tích hợp cuối UF-3.1 → 3.9 trên kho test

**Traceability:** AP v3.2.3 §4.5.5 · AC12–AC35 · AC12–AC20 · AC23 · AC24 · AC26–AC29 · AC31–AC35.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T4b, J3, K1, O3, H1, P1, G1, NF1, AX9, AX15.  
**Ownership:** I1 · làn BE · wave 14 · tệp: `tests/tich_hop/test_uf3.py` · review R1 + R2 (fls-test).

### 1. Step name

Tích hợp cuối UF-3.1 → 3.9 trên kho test

### 2. Goal

Một bài Playwright + PG đi trọn UF-3.1→3.16 với fixture tổng hợp và Job/mô hình GIẢ, kèm các nhánh lỗi: tệp có cột cấm · job LỖI rồi chạy lại · sửa sau ký · tệp gốc khuôn mới (CHỜ → duyệt → áp → Σ XANH) · khuôn đổi tiêu đề ⇒ ĐỎ · lô thiếu cột khoá ⇒ chuỗi ⛔ chạy, Bổ sung tệp ⇒ báo cáo đủ ⇒ chạy.

### 3. Scope

- **Gồm:** bài xuyên suốt + bảng phủ AC
- **Ngoài:** mô hình thật · Cloud Run thật (chủ chạy staging)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
- I1-8 · tệp gốc: khuôn mới ⇒ CHỜ → duyệt → áp → Σ XANH → nạp → đầu ra (UF-3.11–3.14)
- I1-9 · khuôn đã duyệt đổi tiêu đề ⇒ ĐỎ R-ANHXA-03, 0 dòng vào sổ (AC29)
- I1-10 · cài lệch 0,01 sau chuẩn hoá ⇒ ĐỎ R-ANHXA-05/06, Nạp lô khoá (AC27)
- I1-11 · lô thiếu cột khoá FPS ⇒ Chạy agent khoá nêu họ · cột; Bổ sung tệp ⇒ báo cáo r+1 đủ ⇒ chạy; lịch sử r1…rN còn (UF-3.15–3.16 · AC32–AC35)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- I1-5 · ảnh màn F04/F10 mỗi trạng thái (deviceScaleFactor 1)

### 7. Expected artifacts

bài tích hợp + bảng AC → bài.

### 8. Exit criteria

- I1-1…5 · 8…10 xanh · cổng CLAUDE.md đủ
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** I1-1, I1-2, I1-3, I1-4, I1-7, I1-6, I1-8, I1-9, I1-10, I1-11, I1-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/tich_hop/test_uf3.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** mô hình thật · Cloud Run thật (chủ chạy staging); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 28 · I1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 29 · VH1 — Lịch sử nối chỉ-thêm `fls_hoc_noi` — mỗi cú Nhận/Sửa/Bỏ thành một ca học có vân tay lô

**Traceability:** AP v3.2.3 §4.5.3.5 (a) · AC25.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 29 · VH1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 30 · VH2 — A2/A3 đọc K ca lịch sử cùng khoá làm bằng chứng (ZDR, trường tối thiểu, mốc cắt)

**Traceability:** AP v3.2.3 §4.5.3.5 (★A · c) · AC17 · AC25.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 30 · VH2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 31 · VH3 — Chấm tách theo thời gian/lô + tháng giữ riêng — agent ⛔ tự chấm trên ca đã học

**Traceability:** AP v3.2.3 §4.5.3.5 (b) · AC25 · AC25.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 31 · VH3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 32 · LN1 — Bộ luật nối của chủ vào skill A2 — version + checksum (CHỜ TỆP CỦA CHỦ)

**Traceability:** AP v3.2.3 §4.5.3.5 (bộ luật nối — PROPOSED) · AC25.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 32 · LN1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 33 · LN2 — Vòng test sau luật nối + lịch sử: recall / nối sai / phải-người theo phiên, 2 mô hình

**Traceability:** AP v3.2.3 §4.5.3.3 (rủi ro ACCEPTED) · §4.5.3.5 · AC21 · AC25.  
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
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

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
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 33 · LN2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 34 · AX0 — Đo bố cục `R |` bằng SA chỉ-đọc (72 tab) → khuôn thử `dev`/`giu_rieng` + đáp án; ⛔ chờ tiêu đề của chủ

**Traceability:** AP v3.2.3 §4.5.1.4 (số đo SA) · §4.5.2.5 ⑦ · ⑨ · §4.5.5.5 · AC30.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** R0.  
**Ownership:** AX0 · làn DATA · wave 2 · tệp: `tests/fixture/khuon_goc/`, `tools/do_khuon_goc.py`, `tests/tools/test_do_khuon_goc.py` · review R1 + R2 (fls-test).

### 1. Step name

Đo bố cục `R |` bằng SA chỉ-đọc (72 tab) → khuôn thử `dev`/`giu_rieng` + đáp án; ⛔ chờ tiêu đề của chủ

### 2. Goal

`tools/do_khuon_goc.py --sa` đọc CHỈ-ĐỌC 72 tab `R |` (64 ở `P100 | Bank Transactions`, 8 ở `P100 | Cash Ledger`): hàng tiêu đề (hàng 2) · dòng 1 khai ánh xạ · tên cột (ô lỗi/số/ngày → lớp ô) · số hàng lưới; ghi `tests/fixture/khuon_goc/K-nn.json` {ten_cot[], hang_td, khai_dong1, the: dev|giu_rieng}; in SỐ ĐẾM: số khuôn · khuôn phủ bởi 7 dạng ngày + 4 dạng số · số tab `*(-1)` tách SD-2/3/4; ⛔ tên tab (chứa số TK) và ⛔ giá trị ô vào repo.

### 3. Scope

- **Gồm:** đọc bằng `FLS_GSHEETS_SA_JSON_B64` (scope `spreadsheets.readonly`) · đổi tên tab → `K-nn` · thẻ `dev`/`giu_rieng` chốt TRƯỚC khi tinh chỉnh skill, ghi băm · đáp án = khối chuẩn hoá cùng tab (khai dòng 1: 62/64 + 6/8 tab đo 30/11)
- **Ngoài:** giá trị ô (CẤM vào repo/chat) · 4 tệp chủ (là lô thật đầu tiên, ⛔ điều kiện của bước này)
- **Khái niệm mới:** không có — chỉ fixture + công cụ đo
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

DATA: `tests/fixture/khuon_goc/` · `tools/do_khuon_goc.py`. BE/FE: N/A.

### 5. Preconditions

R0 done · SA chỉ-đọc ở máy chạy (có ở phiên cloud: `FLS_GSHEETS_SA_JSON_B64`; mạng `sheets.googleapis.com`) — **⛔ chờ tiêu đề của chủ** (chủ 30/11: *"tiêu đề thật để làm gì?"*). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX0-1 · JSON chỉ có tên cột: 0 ô số / ngày; ô lỗi (`#REF!`) · số · ngày ở hàng tiêu đề đã thành LỚP Ô (đo 30/11: ≥ 10 · ≥ 13 · ≥ 16 tab)
- AX0-2 · ≥ 1/3 số khuôn là `giu_rieng`; băm ghi trước khi tinh chỉnh skill
- AX0-3 · `quet_pii_repo` = 0 và ⛔ chuỗi `R |` / số TK trong fixture (tên tab → `K-nn`)
- AX0-4 · một tab ⛔ đọc được ⇒ ĐỎ nêu `K-nn`, ⛔ bỏ qua im lặng (Đ5)
- AX0-5 · mẫu số: số tab đọc = số tab liệt kê (đo 30/11: 64 + 8); lệch ⇒ ĐỎ; 0 tab ⇒ ĐỎ (Đ3)
- AX0-6 · bài canh cấu hình: scope = `spreadsheets.readonly`, ⛔ khoá trong log / tệp

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

fixture khuôn + công cụ đo + số đo ghi vào BG (S · phủ ngày/số · tách SD).

### 8. Exit criteria

- AX0-1…6 xanh; số đo thật chạy với SA
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX0-1, AX0-2, AX0-3, AX0-4, AX0-5, AX0-6 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tests/fixture/khuon_goc/`, `tools/do_khuon_goc.py`, `tests/tools/test_do_khuon_goc.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** giá trị ô (CẤM vào repo/chat) · 4 tệp chủ (là lô thật đầu tiên, ⛔ điều kiện của bước này); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 34 · AX0 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 35 · AX1 — Lõi chuẩn hoá tất định: CHON · NGAY · SO · HANG · TRA · BO (Decimal, ⛔ float)

**Traceability:** AP v3.2.3 §4.5.2.5 ③ · ⑤ · AC26 · AC27.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** N0.  
**Ownership:** AX1 · làn BE · wave 3 · tệp: `fls/nap_csv/anh_xa.py`, `tests/nap_csv/test_anh_xa.py`, `tests/fixture/csv_goc/` · review R1 + R2 (fls-test).

### 1. Step name

Lõi chuẩn hoá tất định: CHON · NGAY · SO · HANG · TRA · BO (Decimal, ⛔ float)

### 2. Goal

`ap_anh_xa(noi_dung, hang[]) → (hang_ri[], bao_cao)` thuần: đọc 7 dạng ngày + thứ tự DM|MD người chọn, 3 dạng số, hằng, tra `fls_mapping_master`, bỏ cột (kể cả cột cấm TRƯỚC khi đọc giá trị); ô ngoài dạng ⇒ ĐỎ R-ANHXA-08 nêu cột + số ô; cùng đầu vào ⇒ cùng sha256.

### 3. Scope

- **Gồm:** lõi thuần ở `fls/nap_csv/anh_xa.py` · dùng lại hàm ngày/số của R0 (`tools/ri_thang.py`: `phan_tich_ngay` · `suy_thu_tu_ngay` · `chuan_so`) — xem D8 · fixture `tests/fixture/csv_goc/` (tên cột = tiêu đề đã đo, giá trị tổng hợp)
- **Ngoài:** quy tắc dấu (AX2) · đối chiếu (AX3) · lưu (AX4)
- **Khái niệm mới:** áp bản ánh xạ lên tệp gốc (lõi)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/nap_csv/anh_xa.py` (thuần, ⛔ import `fls.db`). DB/FE: N/A.

### 5. Preconditions

N0 done · quyết D8 (đặt hàm ngày/số ở `fls/` hay import `tools/`). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX1-1 · mỗi dạng ngày một bài (NG-1…NG-7), kết quả ISO đúng
- AX1-2 · `a/b/YYYY` mơ hồ: thứ tự DM vs MD người chọn ⇒ hai kết quả khác nhau, đúng theo lựa chọn; tệp trộn hai chiều ⇒ ĐỎ
- AX1-3 · SO-1…SO-3 mỗi dạng một bài (Decimal); `1.234` mơ hồ ⇒ theo lựa chọn, ⛔ đoán lặng
- AX1-4 · ô ngày/số ngoài dạng ⇒ ĐỎ R-ANHXA-08 nêu cột + số ô, ⛔ giá trị trong lời
- AX1-5 · HANG · TRA · BO đúng; cột `Email*` bỏ TRƯỚC khi đọc giá trị (0 byte ở đầu ra + bộ nhớ lô)
- AX1-6 · tất định: áp 2 lần ⇒ cùng sha256
- AX1-7 · bài canh: module ⛔ chứa `float(`

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module thuần + fixture csv_goc + bài.

### 8. Exit criteria

- AX1-1…7 xanh; `lint-imports` 11 hợp đồng xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX1-1, AX1-2, AX1-3, AX1-4, AX1-5, AX1-6, AX1-7 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/anh_xa.py`, `tests/nap_csv/test_anh_xa.py`, `tests/fixture/csv_goc/`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** quy tắc dấu (AX2) · đối chiếu (AX3) · lưu (AX4); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 35 · AX1 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 36 · AX2 — Quy tắc dấu SD-1…SD-5 — mỗi quy tắc một bài (AC28)

**Traceability:** AP v3.2.3 §4.5.2.5 ④ · AC28.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX1.  
**Ownership:** AX2 · làn BE · wave 4 · tệp: `fls/nap_csv/quy_tac_dau.py`, `tests/nap_csv/test_quy_tac_dau.py` · review R1 + R2 (fls-test).

### 1. Step name

Quy tắc dấu SD-1…SD-5 — mỗi quy tắc một bài (AC28)

### 2. Goal

`ap_quy_tac_dau(ma, no_goc, co_goc | x)` trả (PS Nợ, PS Có) Decimal đúng dấu và đúng vế cho SD-1…SD-5; ô rỗng ⇒ rỗng (⛔ 0); SD-5 với x = 0 ⇒ ĐỎ R-ANHXA-08; quy tắc ngoài danh mục ⇒ ĐỎ R-ANHXA-09.

### 3. Scope

- **Gồm:** `quy_tac_dau.py` + bảng đại số cho A4 (hệ số +1/−1 mỗi quy tắc) khai Ở MỘT CHỖ
- **Ngoài:** đối chiếu (AX3) · chọn quy tắc (T1b · AX9)
- **Khái niệm mới:** không có (dùng AX1)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/nap_csv/quy_tac_dau.py`. DB/FE: N/A.

### 5. Preconditions

AX1 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- SD1-a/b/c · GIỮ: tiền vào ⇒ ra đúng vế + dấu · rỗng ⇒ rỗng · Σ khớp đại số
- SD2-a/b/c · HOÁN VẾ
- SD3-a/b/c · HOÁN VẾ + ĐỔI DẤU VẾ CÓ (mẫu đo: Credit = −cột thô nợ, Debit = cột thô có)
- SD4-a/b/c · ĐỔI DẤU VẾ CÓ, KHÔNG HOÁN
- SD5-a/b/c/d · MỘT CỘT CÓ DẤU: x > 0 · x < 0 · rỗng · x = 0 ⇒ ĐỎ
- AX2-6 · bài canh: số nhóm bài `SDn-*` ≥ số quy tắc trong danh mục (thêm quy tắc không bài ⇒ ĐỎ)
- AX2-7 · quy tắc ngoài danh mục ⇒ ĐỎ R-ANHXA-09

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module + bảng đại số + 5 nhóm bài.

### 8. Exit criteria

- AX2-1…7 xanh; chứng minh ĐỎ: đảo một dấu ở SD3 ⇒ SD3-a đỏ, trả nguyên
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** SD1-a/b/c, SD2-a/b/c, SD3-a/b/c, SD4-a/b/c, SD5-a/b/c/d, AX2-6, AX2-7 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/quy_tac_dau.py`, `tests/nap_csv/test_quy_tac_dau.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** đối chiếu (AX3) · chọn quy tắc (T1b · AX9); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 36 · AX2 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 37 · AX3 — A4 đối chiếu Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá — đường ĐỘC LẬP (AC27)

**Traceability:** AP v3.2.3 §4.5.2.5 ⑧ · AC27.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX2.  
**Ownership:** AX3 · làn BE · wave 5 · tệp: `fls/nap_csv/doi_chieu_tep.py`, `fls/agent/cong_skill.py`, `tests/nap_csv/test_doi_chieu_tep.py` · review R1 + R2 (fls-test).

### 1. Step name

A4 đối chiếu Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá — đường ĐỘC LẬP (AC27)

### 2. Goal

`doi_chieu_tep(tep_goc, hang_ri, anh_xa) → XANH | ĐỎ(luật, chênh)`: số dòng · Σ Nợ · Σ Có bằng đại số quy tắc dấu tính TRỰC TIẾP từ tệp gốc, dung sai 0, Decimal; ĐỎ R-ANHXA-05/06/07; dòng có tiền bị loại ⇒ ĐỎ; ⛔ import `anh_xa` / `quy_tac_dau` (đường độc lập).

### 3. Scope

- **Gồm:** `doi_chieu_tep.py` + gắn vào cổng A4 (phép soát mới) + ghi `fls_anh_xa_ap_dung` qua AX4 khi có
- **Ngoài:** lưu (AX4) · màn (AX8 · AX9)
- **Khái niệm mới:** không có (cổng A4 có sẵn)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/nap_csv/doi_chieu_tep.py` · `fls/agent/cong_skill.py` (A4 — thêm phép soát). DB/FE: N/A.

### 5. Preconditions

AX2 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX3-1 · tệp khớp ⇒ XANH, chênh 0 cả ba phép
- AX3-2 · cài lệch 0,01 ở một ô Nợ ⇒ ĐỎ R-ANHXA-05; ở một ô Có ⇒ R-ANHXA-06 (chứng minh cổng)
- AX3-3 · bỏ im lặng một dòng có tiền ⇒ ĐỎ R-ANHXA-07
- AX3-4 · dòng rỗng đếm riêng, Σ ⛔ đổi
- AX3-5 · bài canh AST: `doi_chieu_tep` ⛔ import `anh_xa` · `quy_tac_dau` (chống vòng tròn — INV-I18)
- AX3-6 · phá `anh_xa` (đảo dấu) ⇒ AX3-1 ĐỎ (cổng thật sự cắn)
- AX3-7 · mẫu số: tệp 0 dòng ⇒ ĐỎ 'chưa đo được', ⛔ XANH (Đ3)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module + phép soát A4 + bài.

### 8. Exit criteria

- AX3-1…7 xanh; `lint-imports` xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX3-1, AX3-2, AX3-3, AX3-4, AX3-5, AX3-6, AX3-7 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/doi_chieu_tep.py`, `fls/agent/cong_skill.py`, `tests/nap_csv/test_doi_chieu_tep.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** lưu (AX4) · màn (AX8 · AX9); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 37 · AX3 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 38 · AX4 — Bản ánh xạ chỉ-thêm + vân tay khuôn (di trú 0035)

**Traceability:** AP v3.2.3 §4.5.2.5 ① · ⑥ · AC29.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX1, T2.  
**Ownership:** AX4 · làn BE · wave 5 · tệp: `fls/db/migrations/0035_anh_xa.sql`, `fls/db/schema.py`, `fls/repo/anh_xa.py`, `tests/repo/test_anh_xa_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Bản ánh xạ chỉ-thêm + vân tay khuôn (di trú 0035)

### 2. Goal

3 bảng `fls_khuon_goc` · `fls_anh_xa` · `fls_anh_xa_ap_dung` chỉ-thêm (trigger cấm UPDATE/DELETE); `van_tay_khuon(ten_cot[])` ổn định (NFC · casefold · đúng thứ tự); duyệt ⇒ vN; sửa ⇒ vN+1, vN còn.

### 3. Scope

- **Gồm:** di trú `0035_anh_xa.sql` · `fls/db/schema.py` · `fls/repo/anh_xa.py` (tạo khuôn · lưu DE_XUAT · duyệt · tra phiên bản hiệu lực · ghi bản ghi áp)
- **Ngoài:** so khớp / lệch (AX5) · API (AX6)
- **Khái niệm mới:** persistence của ánh xạ
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

DB: `fls/db/migrations/0035_anh_xa.sql` · `fls/db/schema.py`. BE: `fls/repo/anh_xa.py`. FE: N/A.

### 5. Preconditions

AX1 · T2 done (T2 cũng sửa `fls/db/schema.py` — tuần tự, ⛔ cùng wave; bộ sinh đỏ khi trùng) · PG test :5433 · quyết D9 (số di trú). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX4-1 · cùng tên cột ⇒ cùng `van_tay_td` 2 lần; đổi thứ tự ⇒ khác
- AX4-2 · DE_XUAT → DUYET v1 → sửa ⇒ v2; v1 còn nguyên
- AX4-3 · 0 UPDATE/DELETE trên 3 bảng (bẫy trigger)
- AX4-4 · actor rỗng ⇒ lỗi có tên, 0 dòng
- AX4-5 · ⛔ cột chứa giá trị ô (quét `information_schema`: không cột tên tiền/ngày/giá trị)
- AX4-6 · `pg_verify` xanh; ERD/golden sinh lại
- AX4-7 · ô tiêu đề là lỗi (`#REF!`) / số / ngày ⇒ chuẩn hoá thành LỚP Ô trước khi băm: đổi ngày ở ô tiêu đề ⇒ CÙNG `van_tay_td` (đo SA 30/11: ≥ 16 tab có ô ngày ở hàng tiêu đề)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

di trú 0035 + repo + ERD/golden sinh lại.

### 8. Exit criteria

- AX4-1…6 xanh · `python -m fls.db.pg_migrate` xanh · `lint-imports` 11 hợp đồng
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX4-1, AX4-2, AX4-3, AX4-4, AX4-5, AX4-6, AX4-7 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/db/migrations/0035_anh_xa.sql`, `fls/db/schema.py`, `fls/repo/anh_xa.py`, `tests/repo/test_anh_xa_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** so khớp / lệch (AX5) · API (AX6); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 38 · AX4 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 39 · AX5 — Nhận khuôn: trùng đúng · giống nhưng khác ⇒ ĐỎ R-ANHXA-03 · khuôn mới R-ANHXA-02 · hàng tiêu đề lạ R-ANHXA-01

**Traceability:** AP v3.2.3 §4.5.2.5 ⑦ · ① (trạng thái 2 · 3 · 8) · AC29.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX4, T1.  
**Ownership:** AX5 · làn BE · wave 6 · tệp: `fls/nap_csv/khuon_goc.py`, `tests/nap_csv/test_khuon_goc.py` · review R1 + R2 (fls-test).

### 1. Step name

Nhận khuôn: trùng đúng · giống nhưng khác ⇒ ĐỎ R-ANHXA-03 · khuôn mới R-ANHXA-02 · hàng tiêu đề lạ R-ANHXA-01

### 2. Goal

`nhan_khuon(tep) → DA_DUYET(vN) | KHUON_MOI | LECH_KHUON(thiếu, thừa, đổi chỗ, phiên bản)`; khuôn đã duyệt mà tiêu đề đổi ⇒ ĐỎ R-ANHXA-03 nêu TÊN CỘT; ⛔ áp im lặng; tham số S bắt buộc (không đặt ⇒ ĐỎ, Đ5).

### 3. Scope

- **Gồm:** tìm hàng tiêu đề (heuristic) · độ giống Jaccard · phân loại ba kết cục · ĐỎ có tên
- **Ngoài:** đề xuất (T1b) · duyệt (AX6)
- **Khái niệm mới:** không có (dùng AX4 · T1)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/nap_csv/khuon_goc.py`. DB: đọc AX4. FE: N/A.

### 5. Preconditions

AX4 · T1 done · S do cấu hình (đo thật ở AX0 khi có tiêu đề). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX5-1 · tiêu đề trùng đúng ⇒ DA_DUYET(vN), ⛔ gọi mô hình
- AX5-2 · bốn kiểu đổi (thiếu · thừa · đổi chỗ · đổi tên một cột) ⇒ 4 ĐỎ R-ANHXA-03 đúng tên cột (AC29)
- AX5-3 · giống < S với mọi khuôn đã duyệt ⇒ KHUON_MOI (R-ANHXA-02)
- AX5-4 · LECH_KHUON ⇒ vN ⛔ bị áp và ⛔ bị sửa (đếm dòng trước/sau)
- AX5-5 · S không đặt ⇒ ĐỎ 'chưa đo S', ⛔ mặc định im lặng (Đ5)
- AX5-6 · không tìm ra hàng tiêu đề trong 10 hàng đầu ⇒ ĐỎ R-ANHXA-01
- AX5-7 · đổi giá trị ô lỗi/số/ngày ở hàng tiêu đề của khuôn đã duyệt ⇒ DA_DUYET, ⛔ ĐỎ R-ANHXA-03 giả (AC29)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module + bài.

### 8. Exit criteria

- AX5-1…6 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX5-1, AX5-2, AX5-3, AX5-4, AX5-5, AX5-6, AX5-7 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/khuon_goc.py`, `tests/nap_csv/test_khuon_goc.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** đề xuất (T1b) · duyệt (AX6); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 39 · AX5 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 40 · AX6 — API ánh xạ: đề xuất → duyệt (chỉ-thêm, tick từng quy tắc dấu) → áp theo lô

**Traceability:** AP v3.2.3 §4.5.2.5 ① · UF-3.12 · AC27 · AC28 · AC31.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T1b, AX3.  
**Ownership:** AX6 · làn BE · wave 8 · tệp: `fls/api/bang_tuyen.py`, `fls/api/xu_ly.py`, `tests/api/test_anh_xa.py` · review R1 + R2 (fls-test).

### 1. Step name

API ánh xạ: đề xuất → duyệt (chỉ-thêm, tick từng quy tắc dấu) → áp theo lô

### 2. Goal

`GET /khuon` · `GET /khuon/{id}` · `POST /khuon/{id}/duyet` · `…/tu-choi` · `…/de-xuat-lai`; `duyet` ⇒ 409 khi thiếu tick quy tắc dấu hoặc đối chiếu thử ĐỎ; người duyệt = tài khoản phiên (Q1); chế độ `doc` ⇒ 403; sửa ⇒ phiên bản mới.

### 3. Scope

- **Gồm:** 5 tuyến + tính đối chiếu thử (AX3) trên tệp của khuôn + ghi `fls_anh_xa` qua AX4
- **Ngoài:** màn (AX8 · AX9) · nối vào lô (AX7)
- **Khái niệm mới:** không có (dùng T1b · AX3 · AX4)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/api/bang_tuyen.py` · `fls/api/xu_ly.py`. DB: dùng AX4. FE: N/A.

### 5. Preconditions

T1b · AX3 done · Q1 (actor phiên) đã làm hoặc dùng tài khoản chung. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX6-1 · thiếu tick một quy tắc dấu ⇒ 409 đếm cái còn thiếu
- AX6-2 · đối chiếu thử ĐỎ ⇒ 409 có tên luật
- AX6-3 · duyệt đủ ⇒ 201 vN · người · giờ · băm
- AX6-4 · sửa ⇒ v2, v1 còn
- AX6-5 · chế độ `doc` ⇒ 403
- AX6-6 · `soi_bang_tuyen` = số tuyến + 5

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

5 tuyến + bài API.

### 8. Exit criteria

- AX6-1…6 xanh · `tools/soi_bang_tuyen.py` xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX6-1, AX6-2, AX6-3, AX6-4, AX6-5, AX6-6 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/api/bang_tuyen.py`, `fls/api/xu_ly.py`, `tests/api/test_anh_xa.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** màn (AX8 · AX9) · nối vào lô (AX7); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 40 · AX6 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 41 · AX7 — Nối vào tải lô: tệp gốc → (áp ánh xạ | chờ duyệt | ĐỎ) → đường T1/T2

**Traceability:** AP v3.2.3 §4.5.2.5 ① · ⑧ · UF-3.11 · 3.13 · 3.14 · AC27 · AC29.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX6, T3.  
**Ownership:** AX7 · làn BE · wave 9 · tệp: `fls/nap_csv/vao_lo_goc.py`, `tests/nap_csv/test_vao_lo_goc_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Nối vào tải lô: tệp gốc → (áp ánh xạ | chờ duyệt | ĐỎ) → đường T1/T2

### 2. Goal

`POST /lo/xem-truoc` nhận cả tệp gốc: khuôn đã duyệt ⇒ chuẩn hoá + đối chiếu XANH ⇒ đi tiếp T1/T2 (ảnh lưu TỆP CHUẨN HOÁ + vân tay tệp gốc); khuôn mới ⇒ lô CHO_DUYET_ANH_XA, 0 dòng ảnh; ĐỎ ⇒ 0 dòng.

### 3. Scope

- **Gồm:** `vao_lo_goc.py` nối AX5 → AX1–AX3 → T1/T2 · cờ trạng thái lô · báo cáo mỗi tệp thêm cột ánh xạ + đối chiếu
- **Ngoài:** màn (AX8)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/nap_csv/vao_lo_goc.py`. DB: `fls_anh_xa_ap_dung` (AX4).

### 5. Preconditions

AX6 · T3 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX7-1 · lô 1 tệp RI + 1 tệp gốc đã duyệt ⇒ cả hai vào, tệp gốc chuẩn hoá trước T1
- AX7-2 · khuôn mới ⇒ CHO_DUYET_ANH_XA, 0 dòng ảnh
- AX7-3 · ĐỎ R-ANHXA-03/05/06/07 ⇒ 0 dòng ảnh
- AX7-4 · chạy lại cùng tệp ⇒ `khong_doi`
- AX7-5 · bản ghi áp ↔ ảnh truy ngược được (vân tay tệp gốc)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

module nối + bài PG.

### 8. Exit criteria

- AX7-1…5 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX7-1, AX7-2, AX7-3, AX7-4, AX7-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/vao_lo_goc.py`, `tests/nap_csv/test_vao_lo_goc_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** màn (AX8); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 41 · AX7 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 42 · AX8 — F04 › Tải lô — khuôn mới chờ duyệt · lệch tiêu đề ĐỎ · đối chiếu gốc ↔ chuẩn hoá (Figure 4.5.4.2-c)

**Traceability:** AP v3.2.3 §4.5.4.2 · Figure 4.5.4.2-c · UF-3.11 · 3.13 · 3.14 · AC27 · AC29 · AC31.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX7, T4.  
**Ownership:** AX8 · làn FE · wave 10 · tệp: `fls/web/tep/man_f04_khuon.js`, `tests/web/test_f04_khuon.py` · review R1 + R2 (fls-test).

### 1. Step name

F04 › Tải lô — khuôn mới chờ duyệt · lệch tiêu đề ĐỎ · đối chiếu gốc ↔ chuẩn hoá (Figure 4.5.4.2-c)

### 2. Goal

Bảng tệp F04 có cột `ánh xạ` và `đối chiếu gốc ↔ chuẩn hoá`; hàng KHUÔN MỚI mở `Mở Duyệt ánh xạ →`; ĐỎ R-ANHXA-03 nêu cột thiếu/thừa/đổi chỗ; ĐỎ -05/06/07 nêu chênh; `Nạp lô` khoá có lý do; đủ ba trạng thái trống · lỗi · chờ.

### 3. Scope

- **Gồm:** `man_f04_khuon.js` + bảng trạng thái
- **Ngoài:** màn Duyệt ánh xạ (AX9)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

FE: `fls/web/tep/man_f04_khuon.js`. BE: AX7.

### 5. Preconditions

AX7 · T4 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- AX8-1 · Playwright: 4 tệp mẫu ⇒ 4 kết cục đúng chip (đã duyệt · khuôn mới · tiêu đề đổi · Σ lệch)
- AX8-2 · hàng ĐỎ -03 hiện tên cột thiếu/thừa; ⛔ giá trị ô
- AX8-3 · `Nạp lô` disabled + lý do khi còn CHỜ hoặc ĐỎ
- AX8-4 · trạng thái trống · lỗi · chờ đúng bảng AP
- AX8-5 · thẻ cũ vẫn qua bài F04 hiện có

### 7. Expected artifacts

phần màn + bài headless.

### 8. Exit criteria

- AX8-1…5 xanh · bài F04 cũ xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX8-1, AX8-2, AX8-3, AX8-4, AX8-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f04_khuon.js`, `tests/web/test_f04_khuon.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** màn Duyệt ánh xạ (AX9); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 42 · AX8 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 43 · AX9 — Màn Duyệt ánh xạ — tick quy tắc dấu · đối chiếu thử · Duyệt (Figure 4.5.4.2-d)

**Traceability:** AP v3.2.3 §4.5.4.2 · Figure 4.5.4.2-d · UF-3.12 · AC27 · AC28 · AC31.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX8.  
**Ownership:** AX9 · làn FE · wave 11 · tệp: `fls/web/tep/man_f04_anh_xa.js`, `tests/web/test_f04_anh_xa.py` · review R1 + R2 (fls-test).

### 1. Step name

Màn Duyệt ánh xạ — tick quy tắc dấu · đối chiếu thử · Duyệt (Figure 4.5.4.2-d)

### 2. Goal

Màn Duyệt ánh xạ hiện bảng cột gốc → cột RI (hồ sơ · cách đọc · lý do · độ tin), ô tick RIÊNG từng quy tắc dấu, đối chiếu thử, `Xem 3 dòng mẫu`; `Duyệt ánh xạ` chỉ mở khi mọi dòng ✓ · mọi quy tắc dấu đã tick · đối chiếu thử XANH; sau duyệt hiện vN · người · giờ · băm.

### 3. Scope

- **Gồm:** `man_f04_anh_xa.js` (phân đoạn thứ ba của thẻ ở tab ④ — Q2) + bảng trạng thái
- **Ngoài:** đề xuất lại bằng mô hình thật (T1b)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

FE: `fls/web/tep/man_f04_anh_xa.js`. BE: AX6.

### 5. Preconditions

AX8 done · Q2 (vị trí màn) hoặc dùng khuyến nghị A. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- AX9-1 · Playwright: `Duyệt ánh xạ` disabled tới khi đủ ba điều kiện (mỗi điều kiện thiếu ⇒ một ca)
- AX9-2 · đối chiếu thử ĐỎ ⇒ khoá + tên luật
- AX9-3 · mọi dòng có lý do + độ tin (0 dòng thiếu — AC31)
- AX9-4 · quy tắc dấu hiện bằng chữ + phép tính; tick riêng từng quy tắc
- AX9-5 · sửa ⇒ v2; v1 còn ở lịch sử
- AX9-6 · trạng thái trống · lỗi (R-ANHXA-04) · chờ đúng bảng AP

### 7. Expected artifacts

màn + bài headless.

### 8. Exit criteria

- AX9-1…6 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX9-1, AX9-2, AX9-3, AX9-4, AX9-5, AX9-6 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f04_anh_xa.js`, `tests/web/test_f04_anh_xa.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** đề xuất lại bằng mô hình thật (T1b); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 43 · AX9 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 44 · AX10 — Chấm đề xuất ánh xạ trên khuôn GIỮ RIÊNG — so ĐẦU CUỐI với khối chuẩn hoá cùng tab (Sonnet 5.5 · Opus 5.5) (AC30)

**Traceability:** AP v3.2.3 §4.5.2.5 ⑨ · AC30 · AC30.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** T1b, AX0.  
**Ownership:** AX10 · làn DATA · wave 8 · tệp: `tools/cham_de_xuat_anh_xa.py`, `tests/tools/test_cham_de_xuat_anh_xa.py` · review R1 + R2 (fls-test).

### 1. Step name

Chấm đề xuất ánh xạ trên khuôn GIỮ RIÊNG — so ĐẦU CUỐI với khối chuẩn hoá cùng tab (Sonnet 5.5 · Opus 5.5) (AC30)

### 2. Goal

`tools/cham_de_xuat_anh_xa.py --mo-hinh {sonnet-5.5,opus-5.5}` chỉ chấm khuôn `giu_rieng`; máy kiểm băm tiêu đề giu_rieng ∩ (skill + ví dụ + fixture) = ∅ (khác ⇒ ĐỎ); chấm HAI lớp: (a) đề xuất ↔ khai dòng 1 + công thức của người (vai cột · NG · SO · SD — sai SD = lỗi cứng); (b) ĐẦU CUỐI: áp ánh xạ lên khối thô rồi so từng dòng với khối chuẩn hoá cùng tab bằng MÃ (ngày · Nợ · Có · Reference); report chỉ SỐ ĐẾM; `mong` SD 100 % · NG/SO 100 % · vai cột ≥ 95 %.

### 3. Scope

- **Gồm:** công cụ chấm + kiểm giao + so đầu cuối (đọc SA tại chỗ, ⛔ ghi giá trị ra đĩa) + report theo mô hình
- **Ngoài:** tinh chỉnh skill · 4 tệp chủ (lô thật, ⛔ vào tập giữ riêng; `so-chi-pm` cũng ⛔ — QĐ-ITL-155)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

DATA: `tools/cham_de_xuat_anh_xa.py` · `docs/ITL/06_Agent/`.

### 5. Preconditions

AX0 · T1b done · SA chỉ-đọc ở máy chạy (có ở phiên cloud) — **⛔ chờ tiêu đề của chủ**. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX10-1 · mô hình GIẢ 'đúng hết' ⇒ đạt; 'sai một SD' ⇒ ĐỎ lỗi cứng (chứng minh cổng)
- AX10-2 · cài một khuôn giu_rieng vào ví dụ ⇒ ĐỎ 'giao ≠ ∅'
- AX10-3 · 0 khuôn giu_rieng ⇒ ĐỎ (Đ3), ⛔ đạt
- AX10-4 · report in số khuôn giữ riêng + từng mô hình riêng
- AX10-5 · dấu rò tiền = 0 ở mọi lời gọi (kể cả dòng mẫu đã che)
- AX10-6 · so đầu cuối: ánh xạ đúng ⇒ số dòng lệch = 0; cài SD sai ⇒ lệch > 0 ⇒ ĐỎ (cổng thật sự cắn)
- AX10-7 · report ⛔ chứa giá trị ô (quét chuỗi; chỉ số đếm + `K-nn`)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

công cụ chấm + report.

### 8. Exit criteria

- AX10-1…7 xanh; số thật chạy với SA
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX10-1, AX10-2, AX10-3, AX10-4, AX10-5, AX10-6, AX10-7 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`tools/cham_de_xuat_anh_xa.py`, `tests/tools/test_cham_de_xuat_anh_xa.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** tinh chỉnh skill · 4 tệp chủ (lô thật, ⛔ vào tập giữ riêng; `so-chi-pm` cũng ⛔ — QĐ-ITL-155); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 44 · AX10 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 45 · AX11 — Bản khai RI-cần + tính ĐỦ/THIẾU bằng MÃ (phủ cột · phủ kỳ) — báo cáo đủ/thiếu so với RI (AC35)

**Traceability:** AP v3.2.3 §4.5.1.5 ①–④ · UF-3.15 · AC32 · AC35.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX1, AX4.  
**Ownership:** AX11 · làn BE · wave 6 · tệp: `fls/nap_csv/ri_can.py`, `fls/nap_csv/du_thieu.py`, `tests/nap_csv/test_du_thieu.py` · review R1 + R2 (fls-test).

### 1. Step name

Bản khai RI-cần + tính ĐỦ/THIẾU bằng MÃ (phủ cột · phủ kỳ) — báo cáo đủ/thiếu so với RI (AC35)

### 2. Goal

`tinh_du_thieu(tep_da_tai[], ky) → BaoCaoDuThieu` thuần: mỗi (họ × cột RI) hoặc (họ × kỳ) ∈ {ĐỦ, THIẾU, THIẾU NÊN CÓ, CHỜ DUYỆT, ĐỦ-NHỜ-MƯỢN, KHÔNG ĐO ĐƯỢC}; họ có 0 dòng trong kỳ ⇒ THIẾU kỳ (Đ3, ⛔ ĐỦ); bản khai RI-cần (BẮT BUỘC = khoá T3 + KEY7; còn lại NÊN CÓ; PLT chưa khai ⇒ KHÔNG ĐO ĐƯỢC, ĐỎ R-DU-06) là DỮ LIỆU sinh từ khai sẵn có; dòng THIẾU có lời nhắc theo khuôn mã: họ · cột · cần tệp/tab · ví dụ.

### 3. Scope

- **Gồm:** `ri_can.py` (bản khai RI-cần, sinh từ khai sẵn có — ⛔ chép tên cột lần hai) · `du_thieu.py` (luật R-DU-01…06) · danh mục nguồn đã đo (dữ liệu, sinh từ AP §4.5.2.1 + BA-05 DD-I06, có bài đối chiếu) · lời nhắc tra danh mục khi cột có đúng MỘT nguồn
- **Ngoài:** lưu báo cáo (AX12) · gợi ý nguồn bằng mô hình (AX13) · API + khoá chạy (AX14) · màn (AX15)
- **Khái niệm mới:** báo cáo đủ/thiếu so với RI (tính bằng mã)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/nap_csv/ri_can.py` · `fls/nap_csv/du_thieu.py` (thuần, ⛔ import `fls.db`). DB/FE: N/A.

### 5. Preconditions

AX1 · AX4 done · Q4 đã chốt A (BẮT BUỘC = chỉ khoá giao dịch; PLT chờ chủ khai). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX11-1 · 4 tệp đủ khoá ⇒ mọi dòng BẮT BUỘC ĐỦ
- AX11-2 · bỏ cột khoá `PS Có` khỏi ánh xạ ⇒ THIẾU nêu họ bank + cột `PS Có` (R-DU-01)
- AX11-3 · H1000 không có dòng nào trong kỳ ⇒ THIẾU kỳ (R-DU-02), mẫu số in rõ, ⛔ ĐỦ (Đ3)
- AX11-4 · ánh xạ DE_XUAT chưa duyệt ⇒ CHỜ DUYỆT (R-DU-04), ⛔ ĐỦ
- AX11-5 · H1000 kỳ trước có ⇒ ĐỦ-NHỜ-MƯỢN + cờ MƯỢN (R-DU-05); ⛔ có bản trước ⇒ THIẾU (R-MUON-01)
- AX11-6 · PLT chưa có bản khai RI-cần ⇒ KHÔNG ĐO ĐƯỢC, ĐỎ R-DU-06 (Đ5), ⛔ ĐỦ
- AX11-7 · bài canh: tên cột RI lấy từ khai sẵn có — `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` xanh
- AX11-8 · tất định: hai lần ⇒ cùng băm; mọi dòng THIẾU có đủ họ · cột/kỳ · tệp/tab · ví dụ (AC32)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

2 module thuần + dữ liệu RI-cần + danh mục nguồn + bài.

### 8. Exit criteria

- AX11-1…8 xanh; chứng minh ĐỎ: bỏ luật R-DU-02 ⇒ AX11-3 đỏ, trả nguyên
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX11-1, AX11-2, AX11-3, AX11-4, AX11-5, AX11-6, AX11-7, AX11-8 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/nap_csv/ri_can.py`, `fls/nap_csv/du_thieu.py`, `tests/nap_csv/test_du_thieu.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** lưu báo cáo (AX12) · gợi ý nguồn bằng mô hình (AX13) · API + khoá chạy (AX14) · màn (AX15); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 45 · AX11 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 46 · AX12 — Sự kiện lô chỉ-thêm + báo cáo đủ/thiếu có phiên bản (di trú 0036) — Bổ sung tệp giữ lịch sử (AC34)

**Traceability:** AP v3.2.3 §4.5.1.5 ⑤ · ⑥ · UF-3.16 · AC34.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX11, AX7.  
**Ownership:** AX12 · làn BE · wave 10 · tệp: `fls/db/migrations/0036_lo_su_kien.sql`, `fls/db/schema.py`, `fls/repo/lo_bao_cao.py`, `tests/repo/test_lo_bao_cao_pg.py` · review R1 + R2 (fls-test).

### 1. Step name

Sự kiện lô chỉ-thêm + báo cáo đủ/thiếu có phiên bản (di trú 0036) — Bổ sung tệp giữ lịch sử (AC34)

### 2. Goal

Hai bảng chỉ-thêm `fls_lo_su_kien` · `fls_lo_bao_cao` (trigger cấm UPDATE/DELETE); `bo_sung(lo_id, tep, actor)` thêm tệp vào CÙNG lô, một sự kiện + báo cáo r+1; r cũ còn; tệp cùng vân tay ⇒ `khong_doi`; `thay_tep(...)` là hành động riêng, tệp cũ còn.

### 3. Scope

- **Gồm:** di trú `0036_lo_su_kien.sql` · `fls/db/schema.py` · `fls/repo/lo_bao_cao.py` · mặc định CỘNG THÊM (⛔ thay im lặng)
- **Ngoài:** API (AX14) · màn (AX15)
- **Khái niệm mới:** persistence của sự kiện lô + báo cáo
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

DB: `fls/db/migrations/0036_lo_su_kien.sql` · `fls/db/schema.py`. BE: `fls/repo/lo_bao_cao.py`. FE: N/A.

### 5. Preconditions

AX11 · AX7 done (T2 · AX4 đã sửa `fls/db/schema.py` ở wave trước) · PG test :5433 · quyết D9 (số di trú). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX12-1 · thả tệp thứ hai vào CÙNG lo_id ⇒ 1 sự kiện BO_SUNG, báo cáo r2, r1 còn nguyên
- AX12-2 · cùng vân tay ⇒ `khong_doi`, 0 sự kiện mới, 0 báo cáo mới
- AX12-3 · 0 UPDATE/DELETE trên 2 bảng (bẫy trigger)
- AX12-4 · khác vân tay cùng khuôn + kỳ ⇒ CỘNG THÊM; `thay_tep` ghi sự kiện THAY_TEP có tham chiếu tệp bị thay, tệp cũ còn
- AX12-5 · actor rỗng ⇒ lỗi có tên, 0 dòng
- AX12-6 · ⛔ giá trị ô trong `noi_dung` (quét); `pg_verify` xanh; ERD/golden sinh lại

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

di trú 0036 + repo + ERD/golden sinh lại.

### 8. Exit criteria

- AX12-1…6 xanh · `python -m fls.db.pg_migrate` xanh · `lint-imports` 11 hợp đồng
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX12-1, AX12-2, AX12-3, AX12-4, AX12-5, AX12-6 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/db/migrations/0036_lo_su_kien.sql`, `fls/db/schema.py`, `fls/repo/lo_bao_cao.py`, `tests/repo/test_lo_bao_cao_pg.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** API (AX14) · màn (AX15); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 46 · AX12 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 47 · AX13 — A1 gợi ý NGUỒN lấp lỗ — chỉ trong danh mục nguồn đã đo, kèm lý do; ⛔ tiền; mô hình lỗi ⇒ vẫn có lời nhắc bằng mã (AC35)

**Traceability:** AP v3.2.3 §4.5.1.5 ③ · ④ · AC35.  
**Estimate:** 2–3 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX11, T1b.  
**Ownership:** AX13 · làn BE · wave 8 · tệp: `fls/agent/skill/A1_RI/07_goi_y_nguon.md`, `fls/nap_csv/goi_y_nguon.py`, `tests/nap_csv/test_goi_y_nguon.py` · review R1 + R2 (fls-test).

### 1. Step name

A1 gợi ý NGUỒN lấp lỗ — chỉ trong danh mục nguồn đã đo, kèm lý do; ⛔ tiền; mô hình lỗi ⇒ vẫn có lời nhắc bằng mã (AC35)

### 2. Goal

`goi_y_nguon(dong_thieu[]) → {dòng: (id nguồn trong danh mục, lý do một câu) | 'chưa rõ — hỏi kế toán'}`: mô hình CHỌN trong danh mục khi cột có ≥ 2 nguồn hoặc tệp lạ; gợi ý ngoài danh mục bị loại; lời gọi chỉ mang họ · cột thiếu + danh mục (⛔ giá trị ô, ⛔ tiền); mô hình lỗi / hết giờ ⇒ báo cáo vẫn đủ phần mã.

### 3. Scope

- **Gồm:** skill `A1_RI/07_goi_y_nguon.md` · `goi_y_nguon.py` (dựng lời gọi · lọc danh mục · dự phòng bằng mã)
- **Ngoài:** API (AX14) · màn (AX15)
- **Khái niệm mới:** mô hình gợi ý nguồn lấp lỗ (chỉ khi mơ hồ)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/agent/skill/A1_RI/07_goi_y_nguon.md` · `fls/nap_csv/goi_y_nguon.py`. DB/FE: N/A.

### 5. Preconditions

AX11 · T1b done · mô hình GIẢ cho test · quyết D10 (trần USD). Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX13-1 · mô hình GIẢ chọn id trong danh mục + lý do ⇒ hiện trên dòng
- AX13-2 · mô hình GIẢ nêu nguồn ngoài danh mục ⇒ loại, lời nhắc chỉ còn phần mã (`chưa rõ — hỏi kế toán`)
- AX13-3 · mô hình ném lỗi / hết giờ ⇒ báo cáo vẫn đủ phần mã, ⛔ chặn, ⛔ trống
- AX13-4 · quét lời gọi: tập giá trị tiền MỐC ∩ lời gọi = ∅ (AC35 — dấu rò = 0)
- AX13-5 · cột THIẾU không có nguồn trong danh mục ⇒ `chưa rõ — hỏi kế toán`, ⛔ bịa tên tệp

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

skill + module + bài (chứng minh ĐỎ: bỏ lọc danh mục ⇒ AX13-2 đỏ, trả nguyên).

### 8. Exit criteria

- AX13-1…5 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX13-1, AX13-2, AX13-3, AX13-4, AX13-5 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/agent/skill/A1_RI/07_goi_y_nguon.md`, `fls/nap_csv/goi_y_nguon.py`, `tests/nap_csv/test_goi_y_nguon.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** API (AX14) · màn (AX15); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 47 · AX13 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 48 · AX14 — API báo cáo đủ/thiếu · Bổ sung tệp · khoá Chạy agent theo đủ/thiếu (thay điều kiện T8 của J2) (AC33)

**Traceability:** AP v3.2.3 §4.5.1.5 ⑤ · UF-3.15 · 3.16 · AC33 · AC34 · AC35.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX12, J2, AX13.  
**Ownership:** AX14 · làn BE · wave 11 · tệp: `fls/api/bang_tuyen.py`, `fls/agent/goi_job.py`, `tests/api/test_du_thieu.py` · review R1 + R2 (fls-test).

### 1. Step name

API báo cáo đủ/thiếu · Bổ sung tệp · khoá Chạy agent theo đủ/thiếu (thay điều kiện T8 của J2) (AC33)

### 2. Goal

`GET /lo/{id}/du-thieu` trả báo cáo rN mới nhất; `POST /lo/{id}/bo-sung` (multipart) thêm tệp vào CÙNG lô ⇒ sự kiện + r+1; `POST /lo/{id}/chay` ⇒ 409 nêu họ · cột khi còn THIẾU / CHỜ DUYỆT / KHÔNG ĐO ĐƯỢC; đủ-nhờ-mượn ⇒ 202 kèm cờ MƯỢN.

### 3. Scope

- **Gồm:** 2 tuyến mới + sửa điều kiện `409` của J2 (T8 → báo cáo đủ/thiếu) trong `goi_job.py` · gắn gợi ý nguồn (AX13) vào lời nhắc, lỗi mô hình ⇒ bỏ phần gợi ý
- **Ngoài:** màn (AX15)
- **Khái niệm mới:** không có (dùng AX12 · AX13 · J2)
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

BE: `fls/api/bang_tuyen.py` · `fls/agent/goi_job.py`. DB: dùng AX12.

### 5. Preconditions

AX12 · J2 · AX13 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- AX14-1 · `GET du-thieu` trả báo cáo r mới nhất; lô chưa có tệp ⇒ bốn họ THIẾU kỳ
- AX14-2 · `POST bo-sung` ⇒ 201 sự kiện + r+1; cùng vân tay ⇒ 200 `khong_doi`
- AX14-3 · `POST chay` khi còn THIẾU / CHỜ DUYỆT / KHÔNG ĐO ĐƯỢC ⇒ 409 nêu họ · cột (AC33, ba loại thiếu)
- AX14-4 · đủ-nhờ-mượn ⇒ 202, đầu ra có cờ MƯỢN (AC24); THIẾU NÊN CÓ ⇒ 202 + VÀNG
- AX14-5 · chế độ `doc` ⇒ 403
- AX14-6 · `soi_bang_tuyen` = số tuyến + 2; bài J2 cũ vẫn xanh (T8 là trường hợp riêng)

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)

### 7. Expected artifacts

2 tuyến + sửa điều kiện J2 + bài API.

### 8. Exit criteria

- AX14-1…6 xanh · `tools/soi_bang_tuyen.py` xanh · bài J2 xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX14-1, AX14-2, AX14-3, AX14-4, AX14-5, AX14-6 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/api/bang_tuyen.py`, `fls/agent/goi_job.py`, `tests/api/test_du_thieu.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** màn (AX15); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 48 · AX14 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## Step 49 · AX15 — F04 › báo cáo đủ/thiếu so với RI + Bổ sung tệp (Figure 4.5.4.2-e)

**Traceability:** AP v3.2.3 §4.5.4.2 · Figure 4.5.4.2-e · UF-3.15 · 3.16 · AC32 · AC33 · AC34.  
**Estimate:** 3–4 giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** AX14, AX8.  
**Ownership:** AX15 · làn FE · wave 12 · tệp: `fls/web/tep/man_f04_du_thieu.js`, `tests/web/test_f04_du_thieu.py` · review R1 + R2 (fls-test).

### 1. Step name

F04 › báo cáo đủ/thiếu so với RI + Bổ sung tệp (Figure 4.5.4.2-e)

### 2. Goal

F04 hiện bảng họ × (kỳ phủ · BẮT BUỘC · NÊN CÓ · trạng thái · nguồn phủ) và các dòng cần làm với lời nhắc nêu họ · cột · tệp/tab · ví dụ; nút `Bổ sung tệp`; `Chạy agent` khoá có lý do; bốn trạng thái dòng (thiếu · chờ duyệt ánh xạ · đủ · đủ-nhờ-mượn); dòng ĐỦ thu gọn; lịch sử r1…rN.

### 3. Scope

- **Gồm:** `man_f04_du_thieu.js` + bảng trạng thái (trống · lỗi · chờ)
- **Ngoài:** gợi ý nguồn bằng mô hình thật (AX13 đã có bộ giả)
- **Khái niệm mới:** không có
- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)

### 4. Components touched

FE: `fls/web/tep/man_f04_du_thieu.js`. BE: AX14.

### 5. Preconditions

AX14 · AX8 done. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.

### 6. Test cases

**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:

- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc

**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):

- AX15-1 · Playwright: bốn trạng thái dòng hiện đúng chip (thiếu · chờ duyệt ánh xạ · đủ · đủ-nhờ-mượn)
- AX15-2 · mỗi dòng THIẾU có họ · cột · cần tệp/tab · ví dụ — 0 dòng thiếu một phần (AC32)
- AX15-3 · `Bổ sung tệp` ⇒ tệp vào cùng lô, báo cáo r+1, lịch sử còn (AC34)
- AX15-4 · `Chạy agent` disabled + lý do nêu họ · cột khi còn THIẾU (AC33)
- AX15-5 · dòng ĐỦ thu gọn, mở ra được
- AX15-6 · ba trạng thái màn trống · lỗi · chờ; mô hình lỗi ⇒ lời nhắc bằng mã vẫn hiện

### 7. Expected artifacts

phần màn + bài headless.

### 8. Exit criteria

- AX15-1…6 xanh · bài F04 cũ xanh
- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0
- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã

### Substep 1 — Test cases và handoff cho một thay đổi nhỏ

1. **Test cases:** AX15-1, AX15-2, AX15-3, AX15-4, AX15-5, AX15-6 — phủ đủ exit criteria trên.
2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu (`fls/web/tep/man_f04_du_thieu.js`, `tests/web/test_f04_du_thieu.py`); ⛔ chạm tệp của bước khác cùng wave.
3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.
4. **Known limitations:** gợi ý nguồn bằng mô hình thật (AX13 đã có bộ giả); mô hình/Job/phiên giả trong test.
5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.

### Substep 2 — Hợp đồng strict TDD của bước này

Gắn với Step 49 · AX15 và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.

## 4. Phần cuối kế hoạch

- **Tích hợp cuối:** I1 đi trọn UF-3.1 → 3.16 + các nhánh lỗi (cột cấm · job LỖI · sửa sau ký · khuôn mới chờ duyệt · tiêu đề đổi ĐỎ · Σ lệch ĐỎ · lô thiếu ⇒ Bổ sung tệp); phủ AC12–AC20 · AC23 · AC24 · AC26–AC29 · AC31–AC35 bằng bài. AC21 · AC22 · **AC30** (độ đúng đề xuất ánh xạ trên khuôn giữ riêng) đo bằng **vòng thật do chủ chạy** (A2 `--that` · một ngày thật trên staging · AX10 `--that`) — biên còn mô phỏng: mô hình, Cloud Run Job, IAP.
- **Biên mô phỏng:** mô hình GIẢ · Job giả · header IAP giả · fixture tổng hợp (⛔ giá trị thật). **Chưa đo được:** phủ 7 dạng ngày / 4 dạng số trên các tab `R |` bóc ngày bằng công thức · tách tab `*(-1)` thành SD-2/3/4 · ngưỡng S — đều đo bằng SA ở AX0 · AX5, ⛔ chờ chủ · `H1350.Payroll` (AP §4.5.5.5).
- **Rủi ro còn lại (nói thẳng):** Σ chứng minh MÃ áp đúng quy tắc đã duyệt, ⛔ chứng minh quy tắc ĐÚNG — một hoán vế sai nhưng áp nhất quán vẫn khớp Σ; vòng này ⛔ tệp thứ 5 nên ⛔ có DIF CCR đứng sau. Chốt cuối của dấu là NGƯỜI duyệt (tick riêng từng quy tắc + 3 dòng mẫu).
- **Chặn bởi chủ:** v3.2.3 ⛔ còn câu mở (Q4 chốt A 30/11); chờ chủ **ký khai PLT** → phần PLT của AX11 (AX0 · AX10 không còn chặn chờ tiêu đề); C1 → A2 · G1 · C4 → Q1 → K1 · C5 → P1 · C7 → O2a — mọi câu có khuyến nghị (AP §4.5.5.4–5).
- **Vòng học (sau I1, QĐ-ITL-153):** VH1 lịch sử chỉ-thêm → VH2 truy hồi làm bằng chứng · VH3 chấm tách theo thời gian → LN2 vòng test; LN1 **blocked** chờ bộ luật nối. Rủi ro recall A2.04 (0–0,033) chủ CHẤP NHẬN ⇒ ⛔ bước sửa recall trên găng.
- **Chặn bởi gộp nhánh ngoài ISP:** WO-383 · WO-387 → J1 · WO-379 → A1 · WO-375 → A2.
- ⛔ Chưa chạy bước nào. Xin xác nhận breakdown trước khi orchestrator phát WO đầu (AX1 hoặc N0).
