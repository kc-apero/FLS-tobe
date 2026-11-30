# BG-392 — bàn giao `WO-391` · AP v3.2.0 + ISP v3.2.0: luồng vận hành đầu tiên của kế toán (tải CSV → agent → duyệt → ITL adjust + CCR ngày)

| | |
|---|---|
| **Thuộc** | `WO-391` *(orchestrator 30/11 · lời chủ 30/11)* |
| **Phát bởi** | `fls-ba` · 2026-11-30 *(phiên cloud · ⛔ viết mã hệ thống — chỉ tài liệu + bộ sinh tài liệu `docs/ITL/_tools/`)* |
| **Nhận** | `fls-test` *(R1 `KQ-393` · R2 cuối `KQ-394`)* + **chủ** *(câu C1–C8 · duyệt ISP)* · số trống kế **395** |
| **Commit** | `claude/bold-galileo-zukpaf-isp/AP32` *(nền `cc2c40f`; SHA ở tin nhắn cuối của phiên)* |

## Đã đổi
| Tệp | Vì sao |
|---|---|
| `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.0_Luong-Ke-toan-Tai-CSV_2026-11-30.html` | AP **gia tăng** trên v3.1.2 (đóng băng): cây mới **§4.5.1–§4.5.5**, 25 đơn vị `review` — §4.5.1 phạm vi + hình luồng một ngày (Figure 4.5.1.2) + hiện trạng đo · §4.5.2 tải CSV: lược đồ đo, phương án 1/4 tệp, soát T1–T8, ảnh chỉ-thêm + adapter H1000/PLT, wireframe F04 › Tải CSV · §4.5.3 job chạy A1→A4 trên lô, engine giữ / agent đề xuất theo khối (bộ tháng), A4 + chặn ca phải-người, mức G · §4.5.4 màn F10 Duyệt lô, sửa / ký lô / ký kỳ / quyền, ITL adjust (sổ + CSV khuôn `R:AT`), CCR ngày (`IX.CCR`) · §4.5.5 UF-3 (9 bước) · AC12–AC22 · lưới · câu chủ C1–C8 |
| `docs/ITL/02_BA/Artifacts/IncrementalStepPlan-FLS-Voi_v3.2.0.md` | ISP **23 bước** · 13 wave · 63–86 giờ-agent · làn BE 15 · DATA 4 · FE 2 · HẠ TẦNG 2 — bước gốc **R0 = WO-395** (G0 tay tháng 9, theo lời orchestrator) *(đếm máy in ở §1)*; ghim sha256 AP |
| `docs/ITL/02_BA/Artifacts/AP32_luong_co_ban.md` | **giai đoạn 1** (orchestrator 30/11, đẩy `61a5345`): spec ngắn cho WO-395 — lược đồ 4 CSV + khuôn ITL adjust (`ITL Ledge` hàng 7–8 đo: A–R + S–AT 7 khối × 4) + CCR (`2. CCR`), luồng 6 bước, cách ly CL1–CL4, thước X1–X5 (fleet eval 5 vòng/mô hình), C1–C8. Cùng số đo với AP |
| `docs/ITL/_tools/sinh_ap_voi_v320.py` | bộ sinh AP: chèn ở ranh giới trước Part 5, **chứng minh** đổi thân chỉ §1.4.1 · §1.4.2 (máy sinh), §4.5 hạ `review`, 63 đơn vị cũ còn `approved` băm khớp, lưới 9 × 11 kín |
| `docs/ITL/_tools/sinh_isp_voi_v32.py` | bộ sinh ISP: ĐỎ khi thiếu trường · phụ thuộc lạ · chu trình · trần > 4h · tệp trùng trong wave · găng khai ≠ máy tính |
| `docs/ITL/00_MASTER_INDEX.md` | `QĐ-ITL-151` · `CR#14` (ĐANG MỞ) · changelog v0.33 |
| `docs/ITL/01_Orchestrator/07_CHANGE_CONTROL.md` | `CR#14` ở sổ CR chính thức (K2 đòi hai sổ khớp) |

⚠ **Tên ISP lệch phiếu:** WO ghi `IncrementalStepPlan-FLS-Voi_v3.2.md`; tôi đặt **`…_v3.2.0.md`** vì `ap-isp-version-check.py` (§A.30 — luật chủ *"AP and ISP version must match"*) ĐỎ với `v3.2` ↔ AP `v3.2.0` *(đo: `1 failure — no version in a file name`; sau đổi: `0 failure(s)`)*.

## Cổng *(kết quả nguyên văn)*
| Lệnh | Kết quả |
|---|---|
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — … (557 file, 3223 bang, 1007 o ngay, 105 ma QD)` — lần chạy giữa chừng ĐỎ 2 lần, đã sửa: K3 dấu `\|` trần ở bảng ISP (thoát ở chỗ sinh) · K2 `CR#14` chỉ ở một sổ |
| `ap-status-check.py <AP>` | `89 units: approved=63 · review=26` · `0 failure(s).` |
| `toc-tree-check.py <AP>` | `94 headings · parts=5 · widest level=5 · 0 failure(s)` |
| `figure-section-check.py <AP>` | `12 figure captions, 6 diagrams … · 0 failure(s).` |
| `ap-isp-version-check.py <AP> <ISP>` | `ok … 0 failure(s)` |
| `style-check.py <AP>` | ⛔ CHƯA CHẠY ĐƯỢC — công cụ của skill thiếu tệp `references/ap-style-pulled.css` (`FileNotFoundError`); `<style>` chép nguyên từ v3.1.2 (đã qua cổng này lúc v3.1.x) |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `pytest` · `kiem_so_song` · `soi_bang_tuyen` · `lint-imports` · `pg_migrate` | ⛔ KHÔNG ÁP DỤNG — 0 tệp mã hệ thống đổi |
| bộ sinh tự chứng minh ĐỎ | AP: lần đầu ĐỎ đúng vì `s1-4-1` (bảng đếm trạng thái) đổi mà chưa khai ⇒ khai vào `mong`. ISP: phá 4 kiểu (trần 5h · phụ thuộc `ZZ` · chu trình · găng khai sai) ⇒ cả 4 ĐỎ |

## Bằng chứng từng câu của WO
| WO hỏi | Ở đâu · số đo |
|---|---|
| 1 · tải CSV, 1 hay 4 tệp, lược đồ đo | §4.5.2.1–2 · **đo 30/11 SA chỉ-đọc, chỉ tên cột + số đếm** — bảng ngay dưới; khuyến nghị **một lô = n tệp, nhận họ theo vân tay tiêu đề** (1 tệp RI ⛔ làm được: CSV chở một tab, và RI có **0** tab H1000/PLT trên **16** tab) |
| 2 · nạp → agent | §4.5.3 · nút `Chạy agent` → Cloud Run Job `--lo` (⛔ HTTP) · engine giữ 15.798 ô khớp · agent đề xuất đợt 1 = hd · cdt1 · pay_type = **29.878** ô trống / 74.385 · G1 |
| 3 · check · sửa · duyệt | §4.5.4.1–2 · F10 ba cột engine · agent · người · `ghi_tay.py` · ký lô / ký kỳ · quyền đề xuất **IAP + 2 vai** thay O11 |
| 4 · đầu ra | §4.5.4.3–4 · ITL adjust = sổ + CSV khuôn `ITL Ledge` `R:AT` (28 cột + khoá) · CCR ngày khuôn `2. CCR` + DIF (hàng 236) + bản ký `IX.CCR` |
| 5 · đo "xong" | §4.5.5.2 · AC12–AC23, mỗi câu khai `mong` (AC23 = cách ly chống overfit; AC21 thêm fleet eval N vòng/mô hình); AC21 X_p · X_c và AC22 T chờ chủ (C1) |
| 6 · userflow + màn | Figure 4.5.1.2 (4 tầng × 5 cột, mũi tên thẳng) · UF-3 9 bước 7 cột · wireframe F04 (Figure 4.5.2.5) · F10 (Figure 4.5.4.1) |

**Lược đồ CSV đo được 30/11** *(rộng = ô hàng tiêu đề · có tên = ô khác rỗng; ⛔ giá trị)*:

| Họ | Nguồn | Hàng tiêu đề | Rộng · có tên | Ghi chú |
|---|---|---|---|---|
| bank | RI › `Transaction Mapping L1` | 3 | 38 · 36 | dạng phụ: `Transaction Original` 7 · 7 · `Ledger 112` 8 · 8 · `Ledger 111` 9 · 9 |
| FPS | RI › `PM_Unpivot` (+ PE 23 · PI 24) | 2 | 28 · 28 | có `Email Address` ⇒ T2 bỏ trước khi đọc |
| H1000 | `H1000 Ledger` › `1.3 Ledger NIS/INT/COM 2025` · `PIT 2025` | 3 | 37 · 37 mỗi tab | cột 0–23 trùng L1 ⇒ dùng lại bộ đọc L1 |
| PLT | `Report I General Ledger` › `CFA2 \| MID 3 \| {GI,OMC} Platform Data Ledger` | 7 | 30 · 30 | tab **đã tính**, ⛔ nguồn thô · OMC ghi `Diễn OMCải` (lỗi AS-IS) |
| PC | RI › `PC11_Entry Data` | — | ⛔ đo được (1 ô chữ ở hàng 1–5) | ngoài v3.2 — Đ5: ĐỎ, ⛔ "0 cột" |

## Câu chủ *(mỗi câu kèm khuyến nghị — AP §4.5.5.4)*
| | Câu | Khuyến nghị |
|---|---|---|
| **C1** | Ngưỡng AC21–22 | **X_p 95 % · X_c 50 %** trên hd · cdt1 · pay_type (3 tháng 2025-03 · 2025-12 · 2026-10) · **T 60 phút** một ngày |
| **C2** | Đơn vị tải | **một lô = n tệp, nhận họ theo vân tay tiêu đề** (một tệp RI ⛔ làm được với CSV) |
| **C3** | Ai kích agent · trần | **nút `Chạy agent`** · trần **$1,50 / lô** |
| **C4** | Quyền (thay O11) | **danh tính IAP + vai `ke_toan` (sửa · ký lô) / `ke_toan_truong` (ký kỳ · ký bản)** |
| **C5** | Nguồn PLT | **v3.2 nhận + lưu tệp PLT, ⛔ nạp sổ**; chủ chỉ tệp thô Looker GI · OMC · SC · PS để đo (MID 3 là số đã phân bổ ⇒ vòng tròn) |
| **C6** | Mức G | **G1 gợi ý** |
| **C7** | Treasury cho DIF | **họ thứ năm tuỳ chọn: CSV `2. CCR`** (thiếu ⇒ "DIF chưa đo", ⛔ 0) |
| **C8** | `Email cấp quản lý/ liên quan PI` | **thêm vào `PM_COT_RIENG_TU`** |

**Một câu đã duyệt bị sửa nghĩa** *(⛔ sửa chữ)*: AP v3.1.2 §5.3.1 *"Agent chỉ vào sau khi HD1 và HD2 đạt"* ⇒ v3.2 cho agent vào ở G1 theo lời chủ 30/11; HD1/HD2 vẫn là cổng của G2+. Chủ xác nhận cùng C6.

## Kho thật
- `KHONG_CHAM` — chỉ đọc Sheets bằng SA (`spreadsheets.readonly`), lấy tên tab · tên cột hàng tiêu đề · số đếm ô khác rỗng; ⛔ giá trị ô nào vào repo/chat; bản tạm ở scratchpad phiên (ngoài repo).

## BA tự thấy còn yếu
- Số dòng **bank dạng 7** và **PLT** chưa đo (chỉ có bề rộng tiêu đề) — ghi `chưa đo` ở §4.5.2.1, ⛔ đoán.
- §4.5 đổi tiêu đề ⇒ hạ `review` dù thân giữ nguyên băm — chủ duyệt lại cùng 25 đơn vị mới.
- Wireframe `<pre>` lệch cột vài ký tự khi có dấu tiếng Việt (độ rộng glyph) — hình đọc được, ⛔ dùng làm thước pixel.
- ISP giả định WO-383 · WO-387 · WO-379 · WO-375 được gộp trước J1 · A1 · A2 — nếu một nhánh trượt, ba bước ấy `blocked`.
- `style-check.py` ⛔ chạy được (lỗi công cụ của skill) — R1 có thể soát `<style>` bằng tay.
- AP v3.2.0 + ISP v3.2.0 được **sinh lại** sau lần đẩy đầu `70fea56` (trước R1, chưa ai duyệt) theo hai tin orchestrator 30/11: thêm AC23 (cách ly chống overfit) + fleet eval nhiều vòng vào AC21 + khuôn `ITL Ledge` đo ở §4.5.4.3 + bước gốc R0 = WO-395. R1 đọc bản ở ngọn nhánh; `70fea56` là bản trung gian, ⛔ dùng.

---

## Vòng 2 — AP v3.2.1 + ISP v3.2.1: màn dự kiến cho cả luồng *(orchestrator 30/11, lời chủ: "trong AP cần có giao diện dự kiến cho luồng tôi đã mô tả")*

| Tệp | Vì sao |
|---|---|
| `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.1_Man-du-kien_2026-11-30.html` | §4.5.4 viết lại thành 5 mục / **7 hình SVG** theo khung + token app staging (`fls/web/tep/index.html` · `tokens.css` · `hinh.css`, khổ 1440). Gỡ hai wireframe `<pre>` của v3.2.0. v3.2.0 **đóng băng** |
| `docs/ITL/02_BA/Artifacts/IncrementalStepPlan-FLS-Voi_v3.2.1.md` | **26 bước** · 14 wave · 71–97 giờ-agent (BE 15 · DATA 4 · FE 5 · HẠ TẦNG 2); thêm FE **T4b** (Nạp) · **J3** (Agent chạy) · **O3** (Đầu ra); bảng *màn → bước* §1.1b; ghim sha256 AP v3.2.1 |
| `docs/ITL/_tools/ve_man_v321.py` | bộ vẽ màn: khung `.top` · `.ctl` · `.tabs` · `.card` của app, màu hex của `tokens.css`, chữ cắt theo bề rộng ô (⛔ tràn) · dữ liệu GIẢ (`kt.demo` · `ktt.demo` · TK-A01 …) |
| `docs/ITL/_tools/sinh_ap_voi_v321.py` · `sinh_isp_voi_v321.py` | bộ sinh v3.2.1 (bộ sinh v3.2.0 giữ nguyên) |

**Danh sách màn** *(mỗi màn một bảng trống · lỗi · chờ người)*:

| Figure | Màn | Bước của chủ | UF-3 | Bước ISP (FE) |
|---|---|---|---|---|
| 4.5.4.1 | bản đồ màn: tab → màn → nút nối (khớp Figure 4.5.1.2) | cả luồng | 3.1–3.9 | T4 · R1b |
| 4.5.4.2-a | ④ Nạp nguồn · F04 › Tải CSV — vùng thả, 4 họ, bảng tệp + chip T1–T8, dòng 🔒 `Email Address` | (a) tải lô | 3.1–3.3 | T4 |
| 4.5.4.2-b | F04 › Bước 2 Nạp — tiến độ, họ × dòng, tệp từ chối có tên luật, riêng tư, `Chạy agent` | (b) nạp | 3.4 | T4b |
| 4.5.4.3 | F04 › Bước 3 Agent chạy — A1→A4 trạng thái · thời gian · token · USD + nhãn nguồn, trần, ca phải-người D/E/F/L3 | (c) agent chạy | 3.5 | J2 · J3 |
| 4.5.4.4-a | ⑦ Duyệt lô · F10 › Kết quả · sửa — engine · agent · người, lọc khối/lớp, rail bằng chứng, hộp `Sửa…` (lý do + actor), hàng chờ người | (d) kết quả + sửa | 3.6–3.7 | R1b · R2 |
| 4.5.4.4-b | F10 › Duyệt — `Ký lô` theo điều kiện, `Ký kỳ` theo vai (C4 — vẽ theo khuyến nghị, chủ chưa chốt), trạng thái sau ký | (e) duyệt | 3.8 | K1 |
| 4.5.4.5 | F10 › Đầu ra — ITL adjust khuôn A–R + S:AT + `Tải ITL adjust`; CCR ngày + DIF + `CCR ngày` · `Ký bản` | (f) đầu ra | 3.9 | O3 |

**Nhất quán (§A.6/§A.12):** nút trên hình = nhãn UF-3 = nhãn AC12 · AC15 · AC16 · AC19 (đã đổi theo hình: `④ Nạp nguồn · F04`, `⑦ Duyệt lô · F10`, `Nhận` · `Sửa…` → `Lưu` · `Bỏ`, `Ký lô` · `Ký kỳ`). Mọi màn có ≥ 1 bước UF-3, mọi bước có Probe. Lưới: mọi ô ▢ được **kê tên** (máy sinh) kèm lý do theo cột — 5 ô L3 là lỗ thật, chờ R1 đề xuất câu.

**Đề xuất đổi app (để chủ thấy, ⛔ tự chốt):** tab `④ Nạp sao kê · F04` → `④ Nạp nguồn · F04` · thêm tab `⑦ Duyệt lô · F10` (gộp màn ⑦ kết quả agent của WO-383).

### Cổng vòng 2 *(nguyên văn)*
| Lệnh | Kết quả |
|---|---|
| bộ sinh AP v3.2.1 | `so v3.2.0: thêm [v321-4-1…5] · gỡ [v32-2-5, v32-4-1…4] · đổi thân [s1-4-2, v32-4, v32-5-1, v32-5-2, v32-5-3, v32-5-4]` = **đúng bản khai trước** (`MONG_*_V320`) · 63 đơn vị v3.1.2 `approved`, băm khớp |
| `ap-status-check.py` | `89 units: approved=63 · review=26` · `0 failure(s).` |
| `toc-tree-check.py` | `94 headings · parts=5 · widest level=5 · 0 failure(s)` |
| `figure-section-check.py` | `17 figure captions … · 0 failure(s).` |
| `ap-isp-version-check.py` v3.2.1 ↔ v3.2.1 | `0 failure(s)` |
| `kiem_tai_lieu.py` | `✅ cong tai lieu DAT — … (560 file, 3240 bang, 1007 o ngay, 105 ma QD)` |
| `quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| Playwright (deviceScaleFactor 1) | 7 màn chụp riêng + 2 lát trong AP, xem bằng mắt; phép đo `getBBox` chữ tràn khung SVG = **0** trên cả 7; đã sửa 3 chỗ sau lần xem đầu (nút đè viền thẻ ở 4.5.4.3 · nhãn chồng ở bản đồ · ô DIF bị cắt) |
| `<pre>` trong §4.5 | **0** (3 `<pre>` còn lại là công thức NOW ở §4.3, của v3.1.2) |

C1–C8 vẫn MỞ — hình F10 › Duyệt vẽ theo khuyến nghị A của C4 và ghi rõ *chủ chưa chốt*.

---

## Vòng 3 — gấp quyết định chủ 30/11 (C1–C8) vào AP v3.2.1 + ISP v3.2.1 *(sinh lại tại chỗ — v3.2.1 `d299474` chưa ai review; R1 đọc ngọn nhánh)*

Sổ: **`QĐ-ITL-152`** (master index). Câu chủ C1–C8 nay **ĐÃ CHỐT** — AP §4.5.1.1 (bảng 10 quyết định, lời chủ nguyên văn) · §4.5.5.4 (phán = `DECIDED · 2026-11-30`, phương án bị bác giữ lại).

| Quyết định chủ | Vào AP / màn | Vào ISP |
|---|---|---|
| P100 = FPS một họ | §4.5.2.1 · màn (a)(b) họ `FPS` | T1 · N0 |
| đầu ra **CCR tháng** (cột theo ngày) | §4.5.4.5 · Figure 4.5.4.5 (01/09 … 30/09) · AC20 | O2a `ccr_thang` · O2b `IX.CCR` theo tháng · O3 |
| chủ chạy agent · $1,50/lô | §4.5.3.1 DECIDED | J1 · J2 |
| A1 nhận họ (vân tay trước, mô hình khi mơ hồ) | §4.5.2.2 bảng phương án mới (★A RECOMMENDED cách làm) · cột *nhận bởi* ở màn (a) | **T1b** (mới) |
| **luật mượn kỳ liền trước** | §4.5.2.4 · **AC24** · **UF-3.10** · trạng thái màn (a)(b)(f) · cột cờ MƯỢN | **B1** (mới) · T4b-5 · O1-5 · I1-7 |
| vòng test 2 mô hình (Sonnet 5.5 · Opus 5.5) · fleet eval sau | §4.5.3.1 · AC21 (fleet eval = PROPOSED) · màn (c) có ô chọn mô hình | R0 · A2 `--mo-hinh` |
| 95 %/50 % · G1 · email PI cấm · **≤ 5 phút / một ngày** | AC21 · §4.5.3.4 DECIDED · T2 · **AC22 = 5 phút** | **NF1** (mới, cổng NFR có chứng minh ĐỎ) · T1-3 |
| **một tài khoản chung** HondurasGesha · SSO + vai sau | §4.5.4.4 bảng quyền (★A DECIDED, mất: ⛔ biết ai làm gì · B SSO = PROPOSED) · mọi màn hiện `HondurasGesha · tài khoản chung` | Q1 viết lại (actor = phiên `/login`, 1–2 h) · K1 bỏ kiểm vai |
| ⛔ tệp thứ 5 ⇒ EBT/EBA/DIF *chưa đo được* | Figure 4.5.4.5 · AC20 | O2a-2 · O3-3 |
| PLT = tệp chủ tải (⛔ MID 3) | §4.5.2.4 · màn (a)(b) | P1 viết lại (nạp, có bài chặn MID 3) |
| bỏ 2024-10..12 · MCP sau · GCP vào tổ chức Apero trước go-live · PR #2 sau duyệt | §4.5.1.1 dòng 9 | ISP §1 dòng *Chủ chốt 30/11* |

**Số mới:** ISP v3.2.1 = **29 bước** · 14 wave · 79–108 giờ-agent (BE 18 · DATA 5 · FE 5 · HẠ TẦNG 1); găng không đổi R0→N0→T1→T2→T5→J1→R1a→R1b→R2→K1→O2a→O2b→O3→I1. `AP32_luong_co_ban.md` thêm §0 *Chủ chốt 30/11* + X6 (≤ 5 phút) · X7 (luật mượn), X5 = PROPOSED.

**Cổng vòng 3:** bộ sinh AP lần đầu ĐỎ đúng 10 mục đổi do quyết định chủ (khai lại `MONG_DOI_V320` có lý do từng mục) rồi XANH · ap-status / toc / figure / ap-isp-version 0 lỗi · `kiem_tai_lieu` ĐẠT · `quet_pii_repo` 0 · 7 màn chụp lại, getBBox tràn = 0 (số ở dòng tin nhắn cuối).

---

## Vòng 4 — AP v3.2.2 + ISP v3.2.2 *(v3.2.1 ĐÓNG BĂNG = bản `d299474` chủ đã xem màn)*

> **Chủ duyệt layout v3.2.1 ngày 30/11** (*"duyệt các màn đề xuất"* + đổi tab ④ `Nạp nguồn` · thêm tab ⑦ `Duyệt lô`) — ghi sổ `QĐ-ITL-153`. Trạng thái đồng thuận các mục đã chỉnh vẫn `review` tới khi chủ xem v3.2.2 (tác giả ⛔ tự đóng `approved`).

**Sắp xếp phiên bản (§A.16):** lần đẩy `9647c24` đã sinh lại *tại chỗ* tệp v3.2.1 với quyết định C1–C8 — sai so với bản chủ đã xem. Vòng này trả `AP_FLS-Voi_v3.2.1_…html`, `IncrementalStepPlan-FLS-Voi_v3.2.1.md` và ba bộ sinh `*_v321.py` về **đúng `d299474`**; nội dung `9647c24` chuyển sang **v3.2.2** (`AP_FLS-Voi_v3.2.2_Quyet-chu-Vong-hoc_2026-11-30.html` · `IncrementalStepPlan-FLS-Voi_v3.2.2.md` · `sinh_ap_voi_v322.py` · `sinh_isp_voi_v322.py` · `ve_man_v322.py`). Sửa luôn 10 dấu `\”` lạc trong HTML của `9647c24`.

| Thêm ở v3.2.2 (so với nội dung `9647c24`) | Ở đâu |
|---|---|
| Rủi ro A2.04 đã đo — recall phải-nối 0,4483/0,4667/0,4828/0,4667 → 0,0/0,0333/0,0/0,0333, bar 0 đạt; **chủ CHẤP NHẬN** | AP §4.5.3.3 (bảng 4 ô, nguồn `MA_TRAN_OPENROUTER_2026-11-30_sau_WO379.md` @`6928467`) |
| **Vòng học** (phương án §A.15: ★A truy hồi lịch sử làm bằng chứng · B fine-tune REJECTED · C nhét toàn bộ REJECTED) — (a) `fls_hoc_noi` chỉ-thêm trỏ lớp sửa, ⛔ `fls_itl` · (b) chấm tách theo thời gian/lô + tháng giữ riêng, giao = ∅ · (c) ZDR + trường tối thiểu | AP **§4.5.3.5** (mới) · **AC25** · UF-3.7 |
| Bộ luật nối của chủ: skill A2 `06_luat_noi_chu.md`, version + checksum trên report — PROPOSED | AP §4.5.3.5 · ISP **LN1 `blocked`** |
| Trạng thái *mượn* trên màn (d) Kết quả · sửa (chip `MƯỢN 640` + hàng chờ) | Figure 4.5.4.4-a |
| ISP: ⛔ bước sửa recall trên găng; **VH1 · VH2 · VH3 · LN1 · LN2 sau I1**; găng tính tới I1 | ISP v3.2.2 — **34 bước** · 17 wave · 92–126 giờ-agent |

**Hash diff v3.2.2 ↔ v3.2.1 (khai trước, khớp ngay lần đầu):** thêm `v322-3-5` · gỡ ∅ · đổi thân 23 mục (`s1-4-1/2` máy sinh · `v32-1…1-3` · `v32-2-2/3/4` · `v32-3-1/3/4` · `v32-4` · `v321-4-1…5` · `v32-5…5-4`) · 63 đơn vị v3.1.2 vẫn `approved`, băm khớp.

**Màn (7, theo layout chủ đã duyệt):** 4.5.4.1 bản đồ · 4.5.4.2-a Tải lô (A1 nhận họ · hộp MƯỢN) · 4.5.4.2-b Nạp (hàng H1000 MƯỢN) · 4.5.4.3 Agent chạy (chọn mô hình) · 4.5.4.4-a Kết quả · sửa (chip + hàng chờ MƯỢN) · 4.5.4.4-b Duyệt (tài khoản chung) · 4.5.4.5 Đầu ra (cờ MƯỢN · CCR tháng · EBT/EBA/DIF chưa đo được).
