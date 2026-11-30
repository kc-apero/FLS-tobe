# BG-404 — bàn giao `WO-403` · AP v3.2.3 + ISP v3.2.3: **A1 nhận TỆP GỐC → bản ánh xạ (mô hình đề xuất · người duyệt) → MÃ chuẩn hoá về RI → A4 đối chiếu Σ**

| | |
|---|---|
| **Thuộc** | `WO-403` *(orchestrator 30/11 · lời chủ 30/11: phương án A)* |
| **Phát bởi** | `fls-ba` · 2026-11-30 *(phiên cloud · ⛔ viết mã hệ thống — chỉ tài liệu + bộ sinh tài liệu `docs/ITL/_tools/`)* |
| **Nhận** | `fls-test` *(R1 `KQ-405` · R2 cuối `KQ-406`)* + **chủ** *(3 câu Q1–Q3 · duyệt AP/ISP)* · số trống kế **407** |
| **Commit** | nhánh `claude/bold-galileo-zukpaf-isp/AP323` *(nền `c34d067`; SHA ở tin nhắn cuối của phiên)* |

## Đã đổi
| Tệp | Vì sao |
|---|---|
| `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html` | AP **gia tăng** trên v3.2.2 *(ĐÓNG BĂNG, ⛔ chạm)*. **4 đơn vị mới** `review`: §4.5.1.4 *(vai A1 trước/sau · `QĐ-ITL-154` thay MỘT PHẦN `QĐ-ITL-109` · số đo Đ1)* · §4.5.1.5 *(ba phương án A/B/C — A DECIDED, B · C REJECTED, falsifier)* · §4.5.2.5 *(bản ánh xạ: vòng đời 8 trạng thái · hợp đồng mô hình · danh mục phép · quy tắc dấu SD-1…SD-5 · ngày/số · 3 bảng · vân tay khuôn · đối chiếu A4 · chấm khuôn giữ riêng)* · §4.5.5.5 *(chưa đo được · Q1–Q3)*. **Hình mới** 4.5.4.2-c · 4.5.4.2-d; bản đồ 4.5.4.1 thêm hộp thứ bảy. **UF-3.11–3.14** · **AC26–AC31** · lưới 14 bước × 5 cấp. Dòng `Changes in v3.2.3` + lịch sử gấp 14 dòng |
| `docs/ITL/02_BA/Artifacts/IncrementalStepPlan-FLS-Voi_v3.2.3.md` | ISP **45 bước** = 34 cũ + **11 mới** `AX0…AX10`; sửa 5 bước cũ (R0 `done` — đã gộp `7ae0917` · T1 · T1b · P1 · I1); ghim sha256 AP `3352c09d…0365`; găng R0→N0→T1→T2→T5→J1→R1a→R1b→R2→K1→O2a→O2b→O3→I1 **Σ 54 h không đổi**, chuỗi tệp gốc tới AX9 = 42 h *(ngắn hơn găng 8 h — máy tính)* |
| `docs/ITL/_tools/sinh_ap_voi_v323.py` · `ve_man_v323.py` · `sinh_isp_voi_v323.py` | bộ sinh: AP đọc NGUYÊN v3.2.2, chèn ở ranh giới + sửa tại chỗ có khai `mong`; ISP dựng trên danh sách bước v3.2.2 + `kiem()` cũ + 2 phép thử mới |
| `docs/ITL/00_MASTER_INDEX.md` · `01_Orchestrator/07_CHANGE_CONTROL.md` | `QĐ-ITL-154` · `CR#15` (K2 đòi hai sổ khớp) · changelog v0.34 |
| `docs/ITL/01_Orchestrator/06_ORCHESTRATOR_DASHBOARD.md` §5 · `handoff/README.md` | một dòng nhật ký + hai hàng phiếu mở |
| `docs/ITL/02_BA/Artifacts/AP32_luong_co_ban.md` | một dòng cảnh báo đầu tệp: §0 dòng 2 *(chủ tự chuẩn bị 4 tệp RI)* bị thay bởi v3.2.3; §1 lược đồ RI giờ là **ĐÍCH** của ánh xạ |
| `handoff/anh_BG-404/` | 3 ảnh Playwright của hình mới |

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
| băm lại các đơn vị `review` đã sửa | `data-st-hash` = băm sống, `data-st-on` **giữ nguyên** *(re-hash ⛔ phải re-decision)* |

## Cổng *(kết quả nguyên văn)*
| Lệnh | Kết quả |
|---|---|
| `ap-status-check.py <AP>` | `94 units: approved=63 · review=31` · `0 failure(s).` |
| `toc-tree-check.py <AP>` | `99 headings · parts=5 · widest level=5 · 0 failure(s)` |
| `figure-section-check.py <AP>` | `19 figure captions, 6 diagrams (svg + picture tables) · 0 failure(s).` |
| `ap-isp-version-check.py <AP> <ISP>` | `ok   AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html <-> IncrementalStepPlan-FLS-Voi_v3.2.3.md` · `0 failure(s)` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (584 file, 3352 bang, 1029 o ngay, 108 ma QD), khong chi 'khong thay loi'` — K1–K6 `OK`. **Lần chạy giữa chừng ĐỎ thật 1 lần:** `K3` ở `IncrementalStepPlan-…v3.2.3.md` hàng `QĐ-ITL-154` + hàng *Phụ thuộc ngoài ISP* — dấu gạch đứng trần (pipe) trong chữ `R` + gạch đứng ở ô bảng ⇒ đã thoát Ở CHỖ SINH (hàm `esc`) |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| Playwright `deviceScaleFactor: 1` | 3 hình của AP chụp bằng `svg[aria-label=…]` trên chính AP v3.2.3, **đã nhìn từng ảnh**; đo bằng `getBBox`: chữ vượt `viewBox` = **0 / 49 · 0 / 79 · 0 / 159** ô chữ *(bản đồ · -c · -d)*; trang không cuộn ngang |
| `style-check.py` | ⛔ CHƯA CHẠY — như `BG-392`: công cụ thiếu `references/ap-style-pulled.css`; `<style>` giữ nguyên từ v3.2.2 *(đã qua cổng ở v3.1.x)* |
| `khop_owner.py --kiem` | ⛔ KHÔNG CHẠY ĐƯỢC trong phiên: `ModuleNotFoundError: No module named 'psycopg'` *(cần kho PG; ⛔ thuộc cổng của WO-403)*; đổi 0 tệp mã/0 con số sống |
| `pytest` · `kiem_so_song` · `soi_bang_tuyen` · `lint-imports` · `pg_migrate` | ⛔ KHÔNG ÁP DỤNG — 0 tệp mã hệ thống đổi |
| **bộ sinh tự chứng minh ĐỎ** *(Đ5: cổng mới phải bị phá rồi thấy nó cắn)* | **ISP — 6/6 ĐỎ:** trần AX3 = 5 h → `⛔ AX3 ước lượng trần 5h > 4h` · AX5 phụ thuộc `ZZ` → `⛔ AX5 phụ thuộc ZZ không có` · chu trình AX1↔AX2 → `⛔ chu trình qua AX1` · AX4 bỏ phụ thuộc T2 → `⛔ fls/db/schema.py thuộc T2 và AX4 cùng wave 4` · AC29 không bước nào phủ → `⛔ AC chưa bước nào phủ: ['AC29']` · AX2 thiếu `goal` → `⛔ AX2 thiếu trường ['goal']`. **AP — 4/4 ĐỎ:** thiếu `v32-1` ở `MONG_DOI` · thừa `v32-9-9` · thiếu `v323-5-5` ở `MONG_THEM` · UF-3.13 trỏ AC99. *(Lần chạy thật đầu cũng ĐỎ đúng 2 lần: `s1-4-1/2` approved do máy sinh lại chưa khai; `AX4` trùng `fls/db/schema.py` với T2 cùng wave ⇒ đã nối AX4 sau T2)* |

## Hình mới *(đủ ba trạng thái trống · lỗi · chờ ở bảng dưới hình; chữ ⛔ tràn khung)*
| Figure | Là gì | Ảnh |
|---|---|---|
| **4.5.4.2-c** | F04 › Tải lô — **khuôn mới, chờ duyệt ánh xạ**: bốn tệp gốc, bốn kết cục *(áp tất định · KHUÔN MỚI chờ duyệt `R-ANHXA-02` · tiêu đề đổi ĐỎ `R-ANHXA-03` · Σ lệch ĐỎ `R-ANHXA-06`)*, cột `ánh xạ` + `đối chiếu gốc ↔ chuẩn hoá`, nút `Mở Duyệt ánh xạ →`, `Nạp lô` khoá | `handoff/anh_BG-404/fig_4.5.4.2-c_khuon_moi.png` |
| **4.5.4.2-d** | **Màn Duyệt ánh xạ** *(phân đoạn thứ ba của thẻ ở tab ④ — Q2)*: bảng cột gốc → cột RI (hồ sơ · cách đọc · lý do · độ tin), **tick RIÊNG quy tắc dấu**, đối chiếu thử Σ Nợ · Σ Có · số dòng, `Xem 3 dòng mẫu`, `Duyệt ánh xạ` khoá tới đủ ba điều kiện | `…/fig_4.5.4.2-d_duyet_anh_xa.png` |
| 4.5.4.1 *(đổi)* | bản đồ màn thêm hộp thứ bảy *Duyệt ánh xạ*; 7 tab giữ nguyên | `…/fig_4.5.4.1_ban_do.png` |

⚠ Tên cột trong hình ⛔ bịa: dùng **tiêu đề đã đo** của `P100 ▸ Bank Transactions` *(BA-05 DD-I06 Adapter B, 07/09)* làm ví dụ, nói rõ ở chú thích hình; giá trị (tên tệp, băm, số tiền) là GIẢ. Khi 4 tiêu đề thật về, hình ⛔ phải vẽ lại vì khuôn là **dữ liệu** (`fls_khuon_goc`).

## Câu cho chủ — mỗi câu có khuyến nghị *(AP §4.5.5.5, có bảng được/mất + điều sẽ làm đổi ý)*
| | Câu | Khuyến nghị |
|---|---|---|
| **Q1** | `so-chi-pm-30-11-26-15-39.csv` *(bản xuất từ chính FLS)* dùng làm gì? | **A — tệp THỬ khuôn "xuất từ FLS"** để thử đường ánh xạ; ⛔ làm tệp FPS thật của kỳ (FLS nhận lại chính số FLS đã xuất — vòng tròn, INV-I18), ⛔ vào tập chấm khuôn giữ riêng. Đường đúng nguồn: chủ đưa tệp FPS **gốc** *(xuất từ sheet `PM_Unpivot`)* |
| **Q2** | Màn Duyệt ánh xạ đặt ở đâu? | **A — phân đoạn thứ ba của thẻ ở tab ④** (7 tab chủ đã duyệt `QĐ-ITL-153` giữ nguyên); B tab riêng ⑧ đổi layout đã duyệt. Đổi ý khi khuôn mới > 1 cái/tuần |
| **Q3** | Tệp lương `H1350/H1360` — ánh xạ chỉ đổi tên / duỗi cột, hay còn phải sinh bút toán Nợ/Có? | **Chờ tiêu đề thật; A** — chỉ đổi tên / duỗi (phép `DUOI`) nếu mỗi dòng đã là một bút toán; nếu là bảng rộng theo khoản thì **bảng hạch toán (khoản → TK Nợ/Có) do kế toán khai**, ⛔ mô hình đề xuất TK *(B bị đề xuất bác: mô hình quyết hạch toán, trái AC26)* |

**Mặc định nếu chủ không nói** *(không phải câu)*: ngưỡng chấm khuôn giữ riêng = quy tắc dấu **100 %** (lỗi cứng) · dạng ngày/số **100 %** · vai cột **≥ 95 %** *(theo C1)*; ngưỡng giống khuôn `S` = tham số **bắt buộc, đề xuất 0,6, ⛔ coi là đã đo**.

**Cần từ chủ (dữ liệu, không phải quyết định):** tiêu đề thật 4 tệp gốc *(qua orchestrator)* — mở khoá `AX0` · `AX10`; nếu muốn đo phủ 36 nguồn bóc ngày + tách 23/60: chủ chạy SA chỉ-đọc lấy công thức + vài ô mẫu mỗi nguồn *(bước `AX0` có công cụ)*.

## Điều chủ nên biết — rủi ro còn lại *(AP §4.5.1.5 cột "mất" của A · §4.5.2.5 ⑧)*
**Σ Nợ · Σ Có · số dòng chứng minh MÃ áp đúng quy tắc đã duyệt, ⛔ chứng minh QUY TẮC đúng.** Hoán vế sai nhưng áp nhất quán thì Σ vẫn khớp. Vòng này ⛔ tệp thứ 5 ⇒ EBT · EBA · DIF *chưa đo được* ⇒ **không có chốt chặn ở hạ nguồn**; chốt cuối của dấu là **người duyệt** (tick riêng từng quy tắc + 3 dòng mẫu gốc ↔ chuẩn hoá cạnh nhau, chỉ người thấy). Đã viết vào AP, `QĐ-ITL-154` ⓓ và ISP §4.

## Chưa đo được *(Đ3 — ⛔ coi là 0; AP §4.5.5.5)*
| Cái gì | Vì sao · cần gì | Bước |
|---|---|---|
| **tiêu đề thật 4 tệp gốc** | chủ gửi qua orchestrator; thiết kế để cắm vào: khuôn là DỮ LIỆU | `AX0` |
| phủ của **7 dạng ngày + 4 dạng số** (R0) trên **36/60** nguồn bóc ngày bằng công thức riêng | cần công thức + ô mẫu mỗi nguồn *(SA chỉ-đọc — phiên cloud ⛔ có khoá)* | `AX0` |
| tách **23/60** nguồn `*(-1)` thành hoán vế · hoán vế + đổi dấu · chỉ đổi dấu | như trên ⇒ quyết SD-2 / SD-4 có giữ trong danh mục | `AX0` |
| ngưỡng giống `S` · heuristic hàng tiêu đề của khuôn lạ | cần tiêu đề + tệp thật | `AX5` |
| token / USD của một lời gọi đề xuất ánh xạ | chạy thật | `T1b` |
| **tiêu đề + mã xuất của `so-chi-pm`** | grep **0** ở `fls/ tools/ tests/ docs/` (chuỗi `so-chi-pm`/`so_chi_pm`) · **0** `text/csv`/`Content-Disposition`/`attachment; filename` ở `fls/ tools/` · **1** `.csv` ở `fls/**/*.py\|*.js` (lời văn `nap_cua.py`) ⇒ nhánh `c34d067` ⛔ có mã xuất CSV; WO nói "tiêu đề nằm trong mã" — **không tìm ra** | Q1 |
| cấu trúc tệp lương H1350/H1360 | chủ | Q3 |

## Phát hiện ngoài phạm vi *(ghi, ⛔ tự sửa nơi không thuộc tôi)*
- ⚠ **`109`/`151` viết *"60 phép biến đổi"*; đo ở `Ra-soat-Cau-truc-R-va-ERD.md` §2.1 thì 60 là số NGUỒN** bank `R |` (36/60 bóc ngày · 23/60 `*(-1)`; hai tập ⛔ phân hoạch: 36 + 23 = 59 ≠ 60) — lớp lỗi `Đ4`; đã đính chính ở AP §4.5.1.4 và `QĐ-ITL-154`. Câu gốc ở sổ `109`/`151` giữ nguyên (biên bản — `Đ2`).
- ⚠ AP v3.2.2 §4.5.5.3 kê *"L3 thiếu ở 3.1 · 3.4 · 3.5 · 3.8 · 3.9 · 3.10"* — **thiếu 3.7**; bản v3.2.3 kê **từ lưới bằng máy** (đã ghi đính chính tại chỗ).
- ⚠ Hình 4.5.4.2-a của v3.2.2 còn hàng `bang_ke_cu.csv` *"ĐỎ T1 · 0 họ khớp"*: từ v3.2.3 tệp không khớp họ RI nào đi **đường khuôn gốc** — đã ghi ở §4.5.2.3 (T1) và ghi chú hình; **ISP `T1` đổi nghĩa** (`0 họ khớp` ⇒ `khuon_goc`, ĐỎ chỉ còn ≥ 2 họ hoặc ⛔ hàng tiêu đề); `N0` **không đổi** — `fls-test` lưu ý bài `T1-2`.
- ⚠ `tools/ri_thang.py` (WO-395, đã gộp) chứa hàm ngày/số cần tái dùng; `lint-imports` có thể cấm `fls/` import `tools/` ⇒ câu `D8` cho Dev: **tách lõi sang `fls/nap_csv/doc_o.py` và để `tools/ri_thang.py` import lại** (một sửa nhỏ, ghi ở BG) + bài canh MỘT bản duy nhất (như `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he`, bài này quét cặp chữ `"Reference number"` + `"Currency"` ở `.py`).
- `INV-I23 — tiền ⛔ qua mô hình` **đề xuất, chưa đăng ký** ở `11_INVARIANTS.md` (đăng ký khi chủ duyệt).

## Cho R1 *(`fls-test`)* — nên soi
1. Hash diff ở AP: 4 thêm · 13 đổi · 63 `approved` nguyên băm — chạy lại `python docs/ITL/_tools/sinh_ap_voi_v323.py --kho`.
2. `AC26`–`AC31` ↔ UF-3.11–3.14 ↔ lưới ↔ bước ISP (`AX*`): mỗi AC có bước phủ; bộ sinh ISP ĐỎ khi thiếu.
3. Đường găng ISP **không đổi**; chuỗi AX ngắn hơn 8 h — kiểm lại bằng `python docs/ITL/_tools/sinh_isp_voi_v323.py`.
4. Mọi con số ở AP §4.5.1.4 bảng *"Đã đo trước khi viết"* nói nó đếm gì; số `14 % ≈ 1/7` · `10 % = 1/10` là **suy ngược từ mã** (`ri_thang.py:364-390`), ⛔ có tệp để chạy lại.
