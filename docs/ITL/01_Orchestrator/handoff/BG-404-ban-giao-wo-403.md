# BG-404 — bàn giao `WO-403` · AP v3.2.3 + ISP v3.2.3: **A1 nhận TỆP GỐC → báo cáo ĐỦ/THIẾU so với RI → bản ánh xạ (mô hình đề xuất · người duyệt) → MÃ chuẩn hoá về RI → A4 đối chiếu Σ**

| | |
|---|---|
| **Thuộc** | `WO-403` *(orchestrator 30/11 · lời chủ 30/11: phương án A)* |
| **Phát bởi** | `fls-ba` · 2026-11-30 *(phiên cloud · ⛔ viết mã hệ thống — chỉ tài liệu + bộ sinh tài liệu `docs/ITL/_tools/`)* |
| **Nhận** | `fls-test` *(R1 `KQ-405` · R2 cuối `KQ-406`)* + **orchestrator** *(đóng dấu `approved` + gộp `AP323` — mục «Duyệt AP» bên dưới)* · số trống kế **407** |
| **Commit** | nhánh `claude/bold-galileo-zukpaf-isp/AP323` *(nền `c34d067`; SHA ở tin nhắn cuối của phiên)* |
| **Vòng** | **3 lần đẩy**: `d558b89` (lời chủ: phương án A) · `a7b9d8e` (**lời chủ BỔ SUNG**: báo cáo ĐỦ/THIẾU so với RI + vòng Bổ sung tệp) · **vòng 3** (chủ *"tiêu đề thật để làm gì?"* ⇒ bỏ chặn AX0/AX10 + **chủ chốt "đồng ý các đề xuất"**: C9 · Q1–Q3 ⇒ `QĐ-ITL-155` + **số đo SA chỉ-đọc**). · **vòng 4** (chủ *"duyệt AP và bắt đầu triển khai, đồng ý khuyến nghị"* ⇒ **Q4 = A DECIDED**; ⛔ BA tự đóng dấu `approved`). Lời chủ nhận qua tin của phiên orchestrator, tôi ⛔ có bản gốc của chủ |

## Đã đổi
| Tệp | Vì sao |
|---|---|
| `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html` | AP **gia tăng** trên v3.2.2 *(ĐÓNG BĂNG, ⛔ chạm)*. **4 đơn vị mới** `review`: §4.5.1.4 *(vai A1 trước/sau · `QĐ-ITL-154` thay MỘT PHẦN `QĐ-ITL-109` · số đo Đ1 · ba phương án A/B/C — A DECIDED, B · C REJECTED, falsifier)* · **§4.5.1.5 *(A1 báo cáo ĐỦ/THIẾU so với RI + vòng Bổ sung tệp — lời chủ bổ sung: 6 trạng thái dòng · bản khai RI-cần · danh mục nguồn đã đo · mã/mô hình · vòng lặp lô · dữ liệu)*** · §4.5.2.5 *(bản ánh xạ: vòng đời 8 trạng thái · hợp đồng mô hình · danh mục phép · quy tắc dấu SD-1…SD-5 · ngày/số · 3 bảng · vân tay khuôn · đối chiếu A4 · chấm khuôn giữ riêng)* · §4.5.5.5 *(chưa đo được · Q1–Q4)*. **Hình mới** 4.5.4.2-c · 4.5.4.2-d · **4.5.4.2-e**; bản đồ 4.5.4.1 thêm hộp thứ bảy. **UF-3.11–3.16** · **AC26–AC35** · lưới 16 bước × 5 cấp *(24 câu AC12–AC35 phủ kín)*. §4.5.1 và §4.5.2 đã đủ 5 h4 (toc-tree ≤ 5) ⇒ phương án gộp vào §4.5.1.4 để nhường chỗ cho chương đủ/thiếu Dòng `Changes in v3.2.3` + lịch sử gấp 14 dòng |
| `docs/ITL/02_BA/Artifacts/IncrementalStepPlan-FLS-Voi_v3.2.3.md` | ISP **50 bước** = 34 cũ + **16 mới** `AX0…AX15` *(AX0–AX10 tệp gốc — **AX0 · AX10 `ready`, ⛔ chặn chờ tiêu đề**;  **AX11–AX15 báo cáo đủ/thiếu**: tính bằng mã · lưu chỉ-thêm · gợi ý nguồn · API + khoá Chạy agent · màn)*; sửa 5 bước cũ (R0 `done` — đã gộp `7ae0917` · T1 · T1b · P1 · I1); ghim sha256 AP (in ở đầu ISP); găng R0→N0→T1→T2→T5→J1→R1a→R1b→R2→K1→O2a→O2b→O3→I1 **Σ 54 h không đổi**, chuỗi tệp gốc + đủ/thiếu tới AX15 = **46 h** *(ngắn hơn găng 4 h — máy tính)* |
| `docs/ITL/_tools/sinh_ap_voi_v323.py` · `ve_man_v323.py` · `sinh_isp_voi_v323.py` | bộ sinh: AP đọc NGUYÊN v3.2.2, chèn ở ranh giới + sửa tại chỗ có khai `mong`; ISP dựng trên danh sách bước v3.2.2 + `kiem()` cũ + 2 phép thử mới |
| `docs/ITL/00_MASTER_INDEX.md` · `01_Orchestrator/07_CHANGE_CONTROL.md` | `QĐ-ITL-154` · `CR#15` (K2 đòi hai sổ khớp) · changelog v0.34 |
| `docs/ITL/01_Orchestrator/06_ORCHESTRATOR_DASHBOARD.md` §5 · `handoff/README.md` | một dòng nhật ký + hai hàng phiếu mở |
| `docs/ITL/02_BA/Artifacts/AP32_luong_co_ban.md` | một dòng cảnh báo đầu tệp: §0 dòng 2 *(chủ tự chuẩn bị 4 tệp RI)* bị thay bởi v3.2.3; §1 lược đồ RI giờ là **ĐÍCH** của ánh xạ |
| `handoff/anh_BG-404/` | 4 ảnh Playwright của hình mới |

## `QĐ-ITL-154` thay MỘT PHẦN `QĐ-ITL-109` — phần nào còn *(AP §4.5.1.4, bảng 6 dòng)*
| | |
|---|---|
| **THAY** *(chỉ đường TẢI TỆP)* | `109` ⓑ *(FLS ⛔ chở phép chuẩn hoá)* · `151` ⓵ *(F04 chỉ nhận tệp đã chuẩn hoá dạng RI)* ⇒ FLS chở phép chuẩn hoá **dưới dạng bản ánh xạ đã duyệt**, MÃ tất định áp, ⛔ mô hình chạm tiền |
| **CÒN NGUYÊN** | `109` ⓐ *(đường `Đọc sheet R \|` đọc VÙNG CHUẨN, công thức ở lại Sheets)* · `109` ⓒ *(F04 ⛔ màn dán)* · `GAP-SCR-11` **vẫn đóng** · `fls_khai_cot` (DD-I10, khoá theo `source_id` của 68 dòng chảy) ⛔ sửa |
| Nỗi lo của 109 *("sai một phép là sai dấu tiền")* | đổi thành **bốn chốt**: tick riêng từng quy tắc dấu (UF-3.12) · mỗi quy tắc dấu một bài (AC28) · Σ Nợ · Σ Có · số dòng khớp tuyệt đối bằng đường tính ĐỘC LẬP (AC27) · khuôn đổi tiêu đề ⇒ ĐỎ có tên (AC29) |

⚠ Cách chia "đổi / còn" là của BA — **chủ xác nhận khi duyệt AP v3.2.3** (mọi đơn vị còn `review`; ⛔ tự đánh `approved`).

## Hash diff từng đơn vị *(v3.2.2 → v3.2.3, bộ sinh in và ĐỎ nếu khác bản khai `mong`)*
| | |
|---|---|
| đơn vị | **90 → 94** |
| **thêm** *(đúng `MONG_THEM`)* | `v323-1-4` · `v323-1-5` · `v323-2-5` · `v323-5-5` — cả bốn `review` |
| **mất** | ∅ |
| **đổi thân** *(đúng `MONG_DOI`, 13)* | **11 `review` sửa tay:** `v32-1` · `v32-2` · `v32-2-2` · `v32-2-3` *(con trỏ v3.2.3, câu cũ gạch `<del>`; T1 "0 họ khớp" đổi nghĩa)* · `v32-4` · `v321-4-1` *(bản đồ 7 hộp)* · `v321-4-2` *(hình -c -d + bảng trạng thái)* · `v32-5-1` *(UF)* · `v32-5-2` *(AC26–AC31)* · `v32-5-3` *(lưới)* · `v32-5-4` *(trỏ ISP v3.2.3)* · **2 `approved` do MÁY sinh lại:** `s1-4-1` · `s1-4-2` *(bảng đếm trạng thái + chỉ mục còn nợ — như v3.2.2)* |
| `approved` | **63 → 63**, băm khớp; ⛔ approved nào bị hạ; chỉ `s1-4-1/2` đổi thân vì máy sinh lại |
| *(vòng 2 không đổi tập đơn vị: vẫn 4 thêm · 13 đổi)* · băm lại các đơn vị `review` đã sửa | `data-st-hash` = băm sống, `data-st-on` **giữ nguyên** *(re-hash ⛔ phải re-decision)* |

## Cổng *(kết quả nguyên văn)*
| Lệnh | Kết quả |
|---|---|
| `ap-status-check.py <AP>` | `94 units: approved=63 · review=31` · `0 failure(s).` *(chạy lại sau vòng 4)* |
| `toc-tree-check.py <AP>` | `99 headings · parts=5 · widest level=5 · 0 failure(s)` |
| `figure-section-check.py <AP>` | `20 figure captions, 6 diagrams (svg + picture tables) · 0 failure(s).` |
| `ap-isp-version-check.py <AP> <ISP>` | `ok   AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html <-> IncrementalStepPlan-FLS-Voi_v3.2.3.md` · `0 failure(s)` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (584 file, 3353 bang, 1030 o ngay, 109 ma QD), khong chi 'khong thay loi'` — K1–K6 `OK`. **Lần chạy giữa chừng ĐỎ thật 1 lần:** `K3` ở `IncrementalStepPlan-…v3.2.3.md` hàng `QĐ-ITL-154` + hàng *Phụ thuộc ngoài ISP* — dấu gạch đứng trần (pipe) trong chữ `R` + gạch đứng ở ô bảng ⇒ đã thoát Ở CHỖ SINH (hàm `esc`) |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| Playwright `deviceScaleFactor: 1` | 4 hình của AP chụp bằng `svg[aria-label=…]` trên chính AP v3.2.3, **đã nhìn từng ảnh** *(vòng 2 bắt được 1 lời nhắc bị cắt `ID P…` ở Figure -e ⇒ sửa bề rộng cột, chụp lại)*; đo bằng `getBBox`: chữ vượt `viewBox` = **0 / 49 · 0 / 79 · 0 / 159 · 0 / 100** ô chữ *(bản đồ · -c · -d · -e)*; trang không cuộn ngang |
| `style-check.py` | ⛔ CHƯA CHẠY — như `BG-392`: công cụ thiếu `references/ap-style-pulled.css`; `<style>` giữ nguyên từ v3.2.2 *(đã qua cổng ở v3.1.x)* |
| `khop_owner.py --kiem` | ⛔ KHÔNG CHẠY ĐƯỢC trong phiên: `ModuleNotFoundError: No module named 'psycopg'` *(cần kho PG; ⛔ thuộc cổng của WO-403)*; đổi 0 tệp mã/0 con số sống |
| `pytest` · `kiem_so_song` · `soi_bang_tuyen` · `lint-imports` · `pg_migrate` | ⛔ KHÔNG ÁP DỤNG — 0 tệp mã hệ thống đổi |
| **bộ sinh tự chứng minh ĐỎ** *(Đ5: cổng mới phải bị phá rồi thấy nó cắn)* | **ISP — 6/6 ĐỎ (vòng 1):** trần AX3 = 5 h → `⛔ AX3 ước lượng trần 5h > 4h` · AX5 phụ thuộc `ZZ` → `⛔ AX5 phụ thuộc ZZ không có` · chu trình AX1↔AX2 → `⛔ chu trình qua AX1` · AX4 bỏ phụ thuộc T2 → `⛔ fls/db/schema.py thuộc T2 và AX4 cùng wave 4` · AC29 không bước nào phủ → `⛔ AC chưa bước nào phủ: ['AC29']` · AX2 thiếu `goal` → `⛔ AX2 thiếu trường ['goal']`. **AP — 4/4 ĐỎ:** thiếu `v32-1` ở `MONG_DOI` · thừa `v32-9-9` · thiếu `v323-5-5` ở `MONG_THEM` · UF-3.13 trỏ AC99. **Vòng 2 (bước AX11–AX15 + AC32–AC35): ISP 5/5 ĐỎ hợp lệ** *(trần AX11 5 h → `⛔ AX11 ước lượng trần 5h > 4h` · AX14 phụ thuộc `J9` → `⛔ AX14 phụ thuộc J9 không có` · chu trình AX12↔AX14 → `⛔ chu trình qua AX14` · AC34 không bước nào phủ → `⛔ AC chưa bước nào phủ: ['AC34']` · AX13 thiếu `exit` → `⛔ AX13 thiếu trường ['exit']`)*, **AP 3/3 ĐỎ** *(UF-3.16 trỏ AC99 · thừa `v32-9-9` ở `MONG_DOI` · thiếu `v323-1-5` ở `MONG_THEM`)*. ⚠ Một phép phá thứ sáu **KHÔNG ĐỎ và không phải lỗi cổng**: bỏ phụ thuộc AX7 của AX12 để gây trùng `fls/db/schema.py` — phép phá ⛔ hợp lệ vì AX12 vốn đã nằm SAU AX4 qua AX11; cổng trùng-tệp đã được chứng minh ĐỎ ở trường hợp thật vòng 1 (AX4 ↔ T2). *(Lần chạy thật đầu cũng ĐỎ đúng 2 lần: `s1-4-1/2` approved do máy sinh lại chưa khai; `AX4` trùng `fls/db/schema.py` với T2 cùng wave ⇒ đã nối AX4 sau T2)* |

## Hình mới *(đủ ba trạng thái trống · lỗi · chờ ở bảng dưới hình; chữ ⛔ tràn khung)*
| Figure | Là gì | Ảnh |
|---|---|---|
| **4.5.4.2-c** | F04 › Tải lô — **khuôn mới, chờ duyệt ánh xạ**: bốn tệp gốc, bốn kết cục *(áp tất định · KHUÔN MỚI chờ duyệt `R-ANHXA-02` · tiêu đề đổi ĐỎ `R-ANHXA-03` · Σ lệch ĐỎ `R-ANHXA-06`)*, cột `ánh xạ` + `đối chiếu gốc ↔ chuẩn hoá`, nút `Mở Duyệt ánh xạ →`, `Nạp lô` khoá | `handoff/anh_BG-404/fig_4.5.4.2-c_khuon_moi.png` |
| **4.5.4.2-d** | **Màn Duyệt ánh xạ** *(phân đoạn thứ ba của thẻ ở tab ④ — Q2)*: bảng cột gốc → cột RI (hồ sơ · cách đọc · lý do · độ tin), **tick RIÊNG quy tắc dấu**, đối chiếu thử Σ Nợ · Σ Có · số dòng, `Xem 3 dòng mẫu`, `Duyệt ánh xạ` khoá tới đủ ba điều kiện | `…/fig_4.5.4.2-d_duyet_anh_xa.png` |
| **4.5.4.2-e** | F04 › Tải lô — **báo cáo ĐỦ/THIẾU so với RI + `Bổ sung tệp`** *(lời chủ bổ sung)*: bảng bốn họ *(kỳ phủ · BẮT BUỘC có/cần · NÊN CÓ có/cần · trạng thái · nguồn phủ)*, các dòng cần làm với lời nhắc nêu họ · cột · tệp/tab · ví dụ, bốn trạng thái dòng *(thiếu · chờ duyệt ánh xạ · đủ · đủ-nhờ-mượn)*, dòng ĐỦ thu gọn, lịch sử r1→r3, `Chạy agent` khoá | `…/fig_4.5.4.2-e_du_thieu.png` |
| 4.5.4.1 *(đổi)* | bản đồ màn thêm hộp thứ bảy *Duyệt ánh xạ*; 7 tab giữ nguyên | `…/fig_4.5.4.1_ban_do.png` |

⚠ Tên cột trong hình ⛔ bịa: dùng **tiêu đề đã đo** của `P100 ▸ Bank Transactions` *(BA-05 DD-I06 Adapter B, 07/09)* làm ví dụ, nói rõ ở chú thích hình; giá trị (tên tệp, băm, số tiền) là GIẢ. Khi 4 tiêu đề thật về, hình ⛔ phải vẽ lại vì khuôn là **dữ liệu** (`fls_khuon_goc`).

## Quyết định chủ 30/11 (`QĐ-ITL-155`) — C9 · Q1–Q4 đã chốt, ⛔ còn câu mở *(AP §4.5.5.5 · §4.5.2.5 ②b — bảng được/mất, phương án bị bác giữ kèm lý do)*
Chủ: *"đồng ý các đề xuất"* (C9 · Q1–Q3) rồi, sau khi xem Figure 4.5.4.2-c/-d/-e và AP/ISP ở `6f38f5c`: *"duyệt AP và bắt đầu triển khai, đồng ý khuyến nghị"* (Q4 + duyệt AP) — cả hai **qua orchestrator**. Đơn vị AP trong bản BA đẩy vẫn `review` *(xem «Duyệt AP»)*.
| | Câu | Chốt |
|---|---|---|
| **C9** | A1 đọc gì khi đề xuất ánh xạ? | **A — DECIDED 2026-11-30**: TÊN CỘT + hồ sơ do mã tính + vài dòng mẫu **đã che tiền** *(ô tiền/số → hình dạng; số dạng tiền trong ô chữ → hình dạng; số TK/tên TK → hình dạng; cột cấm bỏ)*; mã làm mọi phép biến đổi và mọi số tiền. **B** *(dòng đầy đủ kể cả tiền)* · **C** *(chỉ tên cột + hồ sơ)* **BỊ BÁC**. AC26 đổi thành *"0 giá trị tiền ở ĐẦU VÀO (đã che) lẫn ĐẦU RA"* + bài canh che |
| **Q1** | `so-chi-pm-*.csv` dùng làm gì? | **A — DECIDED**: tệp THỬ khuôn; ⛔ FPS thật; ⛔ tập chấm giữ riêng. B *(FPS thật)* bị bác; FPS thật lấy từ `PM_Unpivot` |
| **Q2** | Màn Duyệt ánh xạ đặt ở đâu? | **A — DECIDED**: phân đoạn thứ ba của tab ④, 7 tab giữ nguyên. B *(tab riêng ⑧)* bị bác |
| **Q3** | Tệp lương `H1350/H1360` | **A — DECIDED**: đổi tên/duỗi nếu mỗi dòng đã là một bút toán; nếu là bảng rộng theo khoản thì **kế toán khai bảng hạch toán**, ⛔ mô hình đề xuất TK. B · C bị bác |
| **Q4** | Cột nào **BẮT BUỘC** để một họ ĐỦ RI? | **A — DECIDED 2026-11-30** *("đồng ý khuyến nghị")*: BẮT BUỘC = chỉ **KHOÁ giao dịch** *(bank 6 · FPS 2 · H1000 KEY7 7)*; **PLT chờ chủ ký khai**; cột khác NÊN CÓ, ⛔ chặn. B *(mọi cột bộ đọc)* bị bác — chặn oan; C *(kế toán khai từng họ)* giữ như bước làm mịn sau, ⛔ trên đường găng. Đổi ý khi thiếu một cột NÊN CÓ làm bar AC21 tụt *(đổi một dòng dữ liệu, ⛔ đổi mã)* |

**Mặc định nếu chủ không nói** *(không phải câu)*: **Bổ sung tệp = CỘNG THÊM** vào cùng lô, **thay tệp là hành động riêng** `Thay tệp…` (mặc định thay ⇒ mất IM LẶNG dữ liệu tài khoản khác — sai tiền) · mô hình lỗi ⇒ báo cáo bằng mã vẫn hiện · ngưỡng chấm khuôn giữ riêng: quy tắc dấu **100 %** (lỗi cứng) · dạng ngày/số **100 %** · vai cột **≥ 95 %** *(theo C1)* · ngưỡng giống khuôn `S` = tham số **bắt buộc, đề xuất 0,6, ⛔ coi là đã đo**.

**⛔ Không còn câu chặn bước nào chờ chủ gửi tiêu đề** *(chủ: "tiêu đề thật để làm gì?")*: AX0 · AX10 `ready` — dùng SA chỉ-đọc; 4 tệp chủ tải lên = lô thật đầu tiên.

## Duyệt AP — dấu `approved` do orchestrator đóng, ⛔ BA tự đóng *(vòng 4)*
Orchestrator chuyển lời chủ 30/11 *(nguyên văn, sau khi xem 3 ảnh Fig 4.5.4.2-c · -d · -e và AP/ISP v3.2.3 ở `6f38f5c`)*: **"duyệt AP và bắt đầu triển khai, đồng ý khuyến nghị"**, kèm lệnh đóng dấu `approved` `data-st-on=2026-11-30`.
- **Đã làm:** Q4 = A ghi **DECIDED 2026-11-30** (AP §4.5.5.5 · `QĐ-ITL-155` · `CR#15` · ISP). Hai bộ sinh chạy lại; AP có chữ mới nên **chốt dấu SAU bản này**, ⛔ trước.
- **Chưa làm — và vì sao:** BA **⛔ tự đóng** `approved` *(ràng buộc của phiếu `WO-403`: "⛔ self-stamp approved")*; dấu `approved` là lời khẳng định *"người đọc đã duyệt"*, mà tôi chỉ có lời chuyển qua một phiên khác, ⛔ có bản gốc. Nên bản đẩy này giữ `approved=63 · review=31`; người nắm lời duyệt thật *(orchestrator, hoặc chủ)* đóng bằng một lệnh.
- **Công thức đóng dấu — ĐÃ THỬ trên BẢN SAO, tệp thật ⛔ bị đụng** *(94 đơn vị → `approved=94`, `0 failure(s)`, toc-tree 0, figure-section 0)*:
```bash
SK=<thư mục references của skill apr-build-ap> ; AP=docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html
IDS=$(grep -o '<h[2-6][^>]*data-st="review"[^>]*>' $AP | grep -o ' id="[^"]*"' | cut -d'"' -f2 | sed 's/$/=approved/' | paste -sd,)   # 31 đơn vị
python3 $SK/ap-status-check.py $AP --stamp "$IDS"                       # ghi data-st-on = ngày chạy lệnh (30/11 nếu chạy hôm nay)
python3 $SK/ap-status-check.py $AP --restamp s1-4-1,s1-4-2              # HAI đơn vị do MÁY sinh (chỉ mục + số đếm) đổi thân khi chỉ mục đổi; --restamp giữ ngày gốc
python3 $SK/ap-status-check.py $AP                                      # mong: 94 units: approved=94 · 0 failure(s)
python3 docs/ITL/_tools/sinh_isp_voi_v323.py                            # BẮT BUỘC sau khi đóng dấu: ISP ghim sha256 của AP — đóng dấu đổi băm
python3 $SK/ap-isp-version-check.py $AP docs/ITL/02_BA/Artifacts/IncrementalStepPlan-FLS-Voi_v3.2.3.md   # mong: ok · 0 failure(s)
```
- ⚠ **Bẫy đã gặp khi thử:** chỉ `--stamp` mà ⛔ `--restamp` hai đơn vị trên ⇒ `2 failure(s) [stale-approval] s1-4-1 · s1-4-2` *(chỉ mục "còn lại" đổi từ 31 xuống 0 dòng nên băm của chúng đổi)*. Đó không phải lỗi nội dung.
- ⚠ `--stamp` ghi `data-st-on` = **ngày chạy lệnh** *(công cụ lấy `date.today()`)*: chạy sau 30/11 thì ngày ≠ `2026-11-30`.
- ⚠ **Đóng dấu đổi băm tệp AP** ⇒ `ap-isp-version-check` ĐỎ `ISP does not pin the AP sha256` cho tới khi chạy lại bộ sinh ISP *(đã đọc mã: bộ sinh lấy sha256 của tệp AP đang có trên đĩa; công cụ kiểm so đúng sha đó)*. Thứ tự: **đóng dấu → sinh lại ISP → kiểm phiên bản**.

## Đo SA chỉ-đọc 30/11 — phiên này *(`FLS_GSHEETS_SA_JSON_B64` có ở container; chỉ tên tab · tên cột · số đếm; ⛔ giá trị; tên tab chứa số TK ⛔ in)*
| Phép đo | Kết quả *(nhãn nó đếm gì)* |
|---|---|
| **`R \|` nằm ở đâu** *(đính chính tiền đề bàn giao)* | workbook RI `RAW`: **16** tab, **0** `R \|` · `ADJUSTED` (`ITL Ledge`): **12** tab, **0** · `P100 \| Bank Transactions`: **71** tab, **64** `R \|` · `P100 \| Cash Ledger`: **32** tab, **8** `R \|` *(số TAB; đo 07/09 = 60 nguồn bank)* |
| bố cục `R \|` | hàng tiêu đề = **hàng 2** ở **72/72** · dòng 1 khai ánh xạ **62/64** + **6/8** · chuỗi khối THÔ trước cột `Date`: **15** (bank) · **8** (cash) · chuỗi hàng tiêu đề đầy đủ: **56** · **8** · đủ 6 tên chuẩn: **20/64** bank, **0/8** cash |
| nhiễu hàng tiêu đề | ô `#REF!` ≥ **10** tab · ô `0` ≥ **13** · ô dạng ngày ≥ **16** (`11/11/2026` ở 9, `11/27/2026` ở 7) ⇒ vân tay phải chuẩn hoá **lớp ô** (đã vào AP §4.5.2.5 ⑦ · AX4-7 · AX5-7) |
| tên cột lặp | `Currency` 72 · `Debit`/`Credit`/`Date` 64 · `Số bút toán/Reference number_adjust` 60 · `Description` 30 · `Ngày giao dịch/Transaction date` 21 · cặp song ngữ `Nợ/Debit` · `Có/Credit` · `Diễn giải/Description` · `Số dư/Running balance` mỗi tên 16 tab · 91 tên chỉ ở ≤ 2 tab |
| nguồn H1000 (`H1000 Ledger`) | 108 tab; **47** tab nguồn `NIS#/INT#/PIT#` MỘT khuôn *(hàng tiêu đề 4, 10 ô có tên, MỘT cột tiền `Amount (VND)`, 0 tab có `PS Nợ`/`PS Có`)* ⇒ mỗi dòng một khoản phân bổ, ⛔ bảng rộng theo khoản; `H1350.Payroll` **⛔ ở workbook này** (chỉ tab `Estimate Payroll` khớp) ⇒ chưa đo |

Công cụ đo ở scratchpad phiên (⛔ vào repo); bước `AX0` mang công cụ chính thức `tools/do_khuon_goc.py --sa`.

## Điều chủ nên biết — rủi ro còn lại *(AP §4.5.1.5 cột "mất" của A · §4.5.2.5 ⑧)*
**Σ Nợ · Σ Có · số dòng chứng minh MÃ áp đúng quy tắc đã duyệt, ⛔ chứng minh QUY TẮC đúng.** Hoán vế sai nhưng áp nhất quán thì Σ vẫn khớp. Vòng này ⛔ tệp thứ 5 ⇒ EBT · EBA · DIF *chưa đo được* ⇒ **không có chốt chặn ở hạ nguồn**; chốt cuối của dấu là **người duyệt** (tick riêng từng quy tắc + 3 dòng mẫu gốc ↔ chuẩn hoá cạnh nhau, chỉ người thấy). Đã viết vào AP, `QĐ-ITL-154` ⓓ và ISP §4.

## Chưa đo được *(Đ3 — ⛔ coi là 0; AP §4.5.5.5)*
| Cái gì | Vì sao · cần gì | Bước |
|---|---|---|
| phủ của **7 dạng ngày + 4 dạng số** (R0) trên các tab `R \|` bóc ngày bằng công thức | SA đọc được 72 tab; ⛔ chưa chạy ở phiên này — cần công thức + ô mẫu, chỉ in SỐ ĐẾM | `AX0` |
| tách tab có `*(-1)` thành hoán vế · hoán vế + đổi dấu · chỉ đổi dấu *(đo 07/09 trên 60 nguồn; nay 64 + 8 tab)* | đọc công thức bằng SA ⇒ quyết SD-2 / SD-4 có giữ trong danh mục | `AX0` |
| ngưỡng giống `S` · heuristic hàng tiêu đề của khuôn lạ | đo trên 72 tab, ⛔ cần tiêu đề của chủ | `AX5` |
| token / USD của một lời gọi đề xuất | chạy thật | `T1b` |
| cấu trúc `H1350.Payroll.csv` | workbook `H1000 Ledger` ⛔ chứa nó; cần biết workbook HR chứa nó | Q3 đã chốt A — đo khi có |
| **BẮT BUỘC** của PLT *(bản khai RI-cần)* | chủ ký khai; tới lúc đó `R-DU-06` ĐỎ, ⛔ coi là ĐỦ *(Q4 đã chốt bank 6 · FPS 2 · H1000 KEY7)* | `AX11` *(phần PLT)* |
| danh mục nguồn đã đo có phủ hết các cột bộ đọc (29 + 15 + 9 + 8) không | ⛔ kiểm từng cột; cột ngoài danh mục ⇒ lời nhắc *chưa rõ* | `AX11` · `AX13` |
| chi phí / độ trễ của gợi ý nguồn lấp lỗ | chạy thật | `AX13` |
| mã xuất `so-chi-pm` | grep **0** ở `fls/ tools/ tests/ docs/` · **0** `text/csv`/`Content-Disposition` ở `fls/ tools/` · **1** `.csv` ở `fls/**/*.py\|*.js` (lời văn) ⇒ `c34d067` ⛔ có mã xuất; **không cần** nữa (Q1 = tệp thử) | — |

## Phát hiện ngoài phạm vi *(ghi, ⛔ tự sửa nơi không thuộc tôi)*
- ⚠ **`109`/`151` viết *"60 phép biến đổi"*; đo ở `Ra-soat-Cau-truc-R-va-ERD.md` §2.1 thì 60 là số NGUỒN** bank `R |` (36/60 bóc ngày · 23/60 `*(-1)`; hai tập ⛔ phân hoạch: 36 + 23 = 59 ≠ 60) — lớp lỗi `Đ4`; đã đính chính ở AP §4.5.1.4 và `QĐ-ITL-154`. Câu gốc ở sổ `109`/`151` giữ nguyên (biên bản — `Đ2`).
- ⚠ AP v3.2.2 §4.5.5.3 kê *"L3 thiếu ở 3.1 · 3.4 · 3.5 · 3.8 · 3.9 · 3.10"* — **thiếu 3.7**; bản v3.2.3 kê **từ lưới bằng máy** (đã ghi đính chính tại chỗ).
- ⚠ Hình 4.5.4.2-a của v3.2.2 còn hàng `bang_ke_cu.csv` *"ĐỎ T1 · 0 họ khớp"*: từ v3.2.3 tệp không khớp họ RI nào đi **đường khuôn gốc** — đã ghi ở §4.5.2.3 (T1) và ghi chú hình; **ISP `T1` đổi nghĩa** (`0 họ khớp` ⇒ `khuon_goc`, ĐỎ chỉ còn ≥ 2 họ hoặc ⛔ hàng tiêu đề); `N0` **không đổi** — `fls-test` lưu ý bài `T1-2`.
- ⚠ `tools/ri_thang.py` (WO-395, đã gộp) chứa hàm ngày/số cần tái dùng; `lint-imports` có thể cấm `fls/` import `tools/` ⇒ câu `D8` cho Dev: **tách lõi sang `fls/nap_csv/doc_o.py` và để `tools/ri_thang.py` import lại** (một sửa nhỏ, ghi ở BG) + bài canh MỘT bản duy nhất (như `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he`, bài này quét cặp chữ `"Reference number"` + `"Currency"` ở `.py`).
- `INV-I23 — tiền ⛔ qua mô hình` **đề xuất, chưa đăng ký** ở `11_INVARIANTS.md` (đăng ký khi chủ duyệt).
- **T8** (đủ họ cho chuỗi — bank + FPS) từ v3.2.3 là **trường hợp riêng** của báo cáo đủ/thiếu; bước `AX14` sửa điều kiện `409` của `J2` (T8 → báo cáo đủ/thiếu) — `fls-test` lưu ý bài `J2-1`.
- Kiến trúc: **§4.5.1 · §4.5.2 · §4.5.3 · §4.5.4 · §4.5.5 đều đã đủ 5 h4** (toc-tree ≤ 5) — chương đủ/thiếu phải nhường chỗ bằng cách gộp *ba phương án* vào §4.5.1.4; lần thêm kế tiếp vào §4.5 sẽ phải tách cây (promote hoặc gộp).

## Cho R1 *(`fls-test`)* — nên soi
1. Hash diff ở AP: 4 thêm · 13 đổi · 63 `approved` nguyên băm — chạy lại `python docs/ITL/_tools/sinh_ap_voi_v323.py --kho`.
2. `AC26`–`AC35` ↔ UF-3.11–3.16 ↔ lưới ↔ bước ISP (`AX*`): mỗi AC có bước phủ; bộ sinh ISP ĐỎ khi thiếu.
3. Đường găng ISP **không đổi**; chuỗi AX (tới AX15) ngắn hơn 4 h — kiểm lại bằng `python docs/ITL/_tools/sinh_isp_voi_v323.py`.
4. Mọi con số ở AP §4.5.1.4 bảng *"Đã đo trước khi viết"* nói nó đếm gì; số `14 % ≈ 1/7` · `10 % = 1/10` là **suy ngược từ mã** (`ri_thang.py:364-390`), ⛔ có tệp để chạy lại.
