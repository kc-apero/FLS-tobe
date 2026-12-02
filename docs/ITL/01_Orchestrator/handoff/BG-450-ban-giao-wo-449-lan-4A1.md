# BG-450 — Bàn giao `WO-449` · làn **4A1** (Agent 1 · `A1-01 … A1-17`)

| | |
|---|---|
| **Nhánh** | `isp/4A1` → `refs/heads/claude/bold-galileo-zukpaf-isp/4A1` @ `7581019` (nền `b695176`; đã merge hợp đồng `85f767c`; ⛔ force · ⛔ PR) |
| **Phiên** | `session_015KvjqPHybaxNiVNKSNqPQH` · cụm PG `5434` · hạn dời 18:30 UTC *(cụm dừng 429 ~10:57–13:21)* |
| **Trạng thái** | **XONG** `A1-01…A1-17` ở mức mã + bài + màn *(§1)*. **Một cổng ĐỎ** = sàn `MONG_PYTEST_*` thấp hơn số bài thu thập *(⛔ tôi sửa sàn — §5)*. Việc dở ở §9 |
| **Câu hỏi đã gửi orchestrator** | 1 tin lúc đo SA *(RI_PE/RI_PI lệch 4 tên + `Khoá B`)*; phần còn lại ở §7 *(GIẢ ĐỊNH — làm theo khuyến nghị)* |

## 1 · Việc — theo đúng §2 của `WO-449`

| # | Việc | Kết |
|---|---|---|
| 1 | Gộp `A0212` (`0e28084`) + `B0212` (`5d693ae`) + `C0212` (`e7370f3`) + `D0212` (`bcb9b77`) — 4 merge sạch, ⛔ xung đột. Hoàn tất A1-01 *(chọn họ khi tải · từ chối bản)* | **XONG** — 14 bài ĐỎ cố ý của C → xanh; API `POST /lo/{id}/tep` nhận `ho_goi_y`, `POST /lo/{id}/tep/{tep_id}/ho`, `POST /lo/{id}/anh-xa/{vân tay}/tu-choi` + màn *(ô Họ khi tải · Đổi họ · Đề xuất lại · Từ chối bản này + hộp xác nhận)*; `R-HO-02` hoà/thấp ở Job `de_xuat` |
| 2 | **A1-04** `Tài khoản` = nguyên `Source` · `Mã TK` = REGEX · `Sổ` 112/111 | **XONG** — `de_xuat` ra `Tài khoản` `CHON` + `Mã TK` `TRICH TK_TU_SOURCE` + `Sổ` `HANG`; `chuan_hoa` đòi đúng `Sổ` theo họ; bài 2 Source khác nhau cùng Mã TK |
| 3 | **A1-05a…d** `dang_so` · `khuon_anh_xa` v2 | **XONG** — `PHIEN_BAN_LUOC_DO = 2`; `KHOA_COT` + `dang_so`; `KHOA_BAN` + `dang_so_tien`; đề xuất suy CẢ cột; `chuan_hoa`/`doi_chieu` ĐỌC theo dạng đã duyệt; ô ngoài dạng ⇒ `R-ANHXA-08`; bản v1 ⇒ `nhan` trả `KHUON_MOI` |
| 4 | Họ `cash` · `pe` · `pi` mới; `bank`/`p100`/`h1000`/`plt` sang `hop_dong_4a.RI_*`; đo tiêu đề SA | **XONG** — 7 họ; bảng đối chiếu tên ở §6; `h1000` đọc `1.3 Ledger` từng file *(`Kỳ lương` = `{KY}` = kỳ lô · `Loại sổ` người chọn)* |
| 5 | A1-06 · 07 · 14 · 15 · 16 · 17 vào `doi_chieu` | **XONG** — `dong_bo` · `ngoai_ky` · `va_cham` · `tien_am` · `ref_rong` · `ft_ngay` · `sigma_goc` (số đếm + Σ, ⛔ giá trị) + đồng nhất thức A1-08 *(gốc = RI + rỗng + bỏ + ngoài kỳ)* |
| 6 | **A1-13** màn Giao dịch | **XONG** — `GET /lo/{id}/giao-dich` + `fls/web/tep/man_giao_dich.js` + tab `⑨ Giao dịch` + thuyết minh nút + luật ký hiệu |

## 2 · Tệp chính *(50 tệp, +4.026 −315; liệt kê theo vai)*

| Vai | Tệp |
|---|---|
| Hợp đồng K1 | `fls/nap_csv/khuon_anh_xa.py` *(v2 · `dang_so` · `dang_so_tien` · `HANG_KY_LO`)* · `fls/nap_csv/_doc_ri.py` *(`LUOC_DO` của gói = `hop_dong_4a.RI_*` theo họ; `ri_thang.LUOC_DO` của đường cũ ⛔ đổi)* |
| Đọc/ghi RI | `fls/nap_csv/chuan_hoa.py` · `doi_chieu_tep.py` *(đường ĐỘC LẬP, ⛔ import `chuan_hoa`)* · `nhan_khuon.py` · `de_xuat_anh_xa.py` · `prompt/A1_de_xuat_anh_xa.md` · **mới** `luoi_giao_dich.py` |
| Đọc số/ngày R0 | `tools/ri_thang.py` *(`chuan_so_dang` · `phan_tich_ngay` + `M/YYYY` + `YYYY-MM` · đọc `Mã TK` thay `Tài khoản` cho đường cũ)* |
| Lô · API | `fls/repo/lo_repo.py` *(7 họ · v2 · `tu_choi_ban`)* · `fls/api/xu_ly.py` · `bang_tuyen.py` *(+3 tuyến ⇒ 62)* · `bao.py` *(+2 mã lỗi)* · `tools/chay_lo_goc.py` *(`ky` vào `chuan_hoa` · `R-HO-02`)* |
| Màn | **mới** `fls/web/tep/man_giao_dich.js` · `man_lo.js` · `index.html` · `ung_dung.js` · `goi_cua.js` · `fls/web/phuc_vu.py` |
| Tài liệu | `docs/ITL/02_BA/07_API_CONTRACT.md` *(3 tuyến + 2 mã)* · `13_THUYET_MINH_MAN_HINH.md` + `Ban-ve-TOBE-Man-Ghep-PM.html` *(6 nút mới, `§6d`)* |
| Bài | **mới** `tests/nap_csv/test_4a1_{ri_4a,dang_so,doi_chieu_a1,luoi_giao_dich}.py` · `tests/api/test_giao_dich_pg.py` · `tests/web/test_man_giao_dich_pg.py` · `tests/web/test_man_lo_ho_tu_choi_pg.py` · sửa `test_chuan_hoa.py` · `test_de_xuat_anh_xa*.py` · `test_lo_tuyen_pg.py` · fixture `tests/fixture/csv_goc/anh_xa/*.json` *(sinh lại bằng `tools/sinh_csv_goc.py`)* |

## 3 · Bài — số · ĐỎ trước

**Bài mới của làn** *(số xanh đo trên HEAD; "ĐỎ trước" = chạy CHÍNH các tệp bài ấy trên cây `f801104` = nền + 4 merge, ⛔ có mã 4A1 — `tests/` chép từ HEAD)*:

| Tệp | Xanh nay | ĐỎ trước *(cây `f801104`)* |
|---|---|---|
| `tests/nap_csv/test_4a1_ri_4a.py` | 33 | 29 đỏ · 4 xanh |
| `tests/nap_csv/test_4a1_dang_so.py` | 36 | 19 đỏ · 17 xanh |
| `tests/nap_csv/test_4a1_doi_chieu_a1.py` | 22 *(19 + 3 bài `theo_nhom` viết ĐỎ trước: 3/3 ĐỎ)* | 17 đỏ · 2 xanh *(19 bài lúc đo)* |
| `tests/nap_csv/test_4a1_luoi_giao_dich.py` | 12 | lỗi thu thập *(module `luoi_giao_dich` chưa có)* |
| `tests/api/test_giao_dich_pg.py` | 6 | lỗi thu thập *(cùng lý do)* |
| `tests/web/test_man_giao_dich_pg.py` | 5 | 5 đỏ |
| `tests/web/test_man_lo_ho_tu_choi_pg.py` | 2 | 2 đỏ |
| **Cộng 7 tệp mới** | **116** | — |

Bài ĐỎ-cố-ý của làn C *(WO-431, 14 bài API)*: xanh. ⚠ "ĐỎ trước" của hai tệp lỗi thu thập là đỏ do THIẾU MODULE, ⛔ do phép so sai — ghi đúng chữ.

**Bài cũ SỬA** *(lý do)*: `test_chay_lo_goc_pg.py` 3 bài *(bank ≡ cash trùng tiêu đề ⇒ hoà ⇒ `R-HO-02`; bài chọn họ `bank` khi tải; bài "không gợi ý" nay kỳ vọng exit 2 + `R-HO-02` + 0 bản lưu)* · `test_wo022_tien_theo_tien_te.py` *(tập tệp gọi `TP.tien` +`man_giao_dich.js`, hai đối số)* · `test_chuan_hoa.py` · `test_de_xuat_anh_xa*.py` · `test_lo_tuyen_pg.py` *(họ 7 · v2)* · bài K1 *(§7.10)*.

## 4 · Đột biến — phá nguồn → chạy → ĐỎ → trả nguyên *(`git status` sạch sau mỗi lượt)*

**52 lượt, 0 sống** *(đo lại TOÀN BỘ trên mã đã merge `85f767c`)*:

| Đợt | Phạm vi | Chết / tổng |
|---|---|---|
| 1 | `chuan_so_dang` (3) · `chuan_hoa` Sổ · dang_so · phiên bản lược đồ · bỏ dòng · ngoài kỳ · Σ dấu · `doi_chieu` A1-06/07/14–17 · năm nhuận · dạng số · `de_xuat` gan_dang_so · Tài khoản · Sổ · cash MD · `nhan_khuon` v1 · `luoi` va chạm · Σ cắt · bank/cash | 25/26 *(M21 \"không tìm thấy đoạn gốc\" — mã đã đổi chỗ ghi MD; thay bằng M21b: `THU_TU_NGAY_CO_DINH[cash]=DM` ⇒ ĐỎ ✓)* |
| 2 | M04 · M06 · M21 · M21b · M27 `{KY}` rỗng · M28 `Loại sổ` | 6/6 |
| 3 | `lo_repo.tu_choi_ban` · `doi_ho` · `tu_choi` · `giao_dich` (`ky` · `dong_goc`) · `R-HO-02` · shim `Mã TK` · `M/YYYY` · `CHO_PHEP_CHU` · bank MD · màn: ô rỗng xếp cuối · gửi `ho_goi_y` · hộp xác nhận · lọc theo NHÃN trạng thái · `GIOI_HAN` | 15/15 *(M43 SỐNG ở lượt đầu ⇒ thêm bài lọc nhãn `mã tk rỗng`/`bình thường` ⇒ chết)* |
| 4 | `theo_nhom`: n+=2 · co→no · khoá bỏ tiền tệ · họ khác cũng tính · tiền qua float | 5/5 |

Đã sống ở lượt đầu rồi chết sau khi thêm bài: Sổ HANG · phiên bản lược đồ · cash MD *(đợt 1)* · lọc nhãn *(đợt 3)*. Mọi lượt trả nguyên: `git status` rỗng sau cùng.

## 5 · Cổng — lệnh + dòng KẾT nguyên văn

Chạy ở cụm `5434`, mã đã merge `85f767c` *(commit BG chỉ thêm tài liệu BG sau `7581019`)*:

| Cổng | Lệnh | Dòng KẾT nguyên văn |
|---|---|---|
| Đường nền | `bash tools/dung_moi_truong_isp.sh --cong 5434 --duong-nen` *(14:12 UTC)* | toàn bộ: `13 failed, 6716 passed, 2 xfailed, 14 errors in 2584.31s (0:43:04)` · `[ĐỎ]  đường nền toàn bộ mong: tập đỏ + XFAIL = 28 node id (XFAIL 2) … · chạy ≥ 6528 bài … — đo: 29 (XFAIL 2) · thêm 1 · bớt 0 · chạy 6745` · `+ THÊM  tests/test_dung_moi_truong_isp.py::test_S0_R3_02_hang_mau_so_bang_so_bai_THU_THAP` · web: `[ĐẠT] đường nền tests/web  tập đỏ + XFAIL = đường nền: 3 = 3 node id … chạy 727 bài (mong ≥ 714)` · **`══ KẾT: ĐỎ — 1 phép kiểm khác mong hoặc ⛔ đo được`** |
| lint-imports | `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| soi_bang_tuyen | `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 62 tuyen` |
| kiem_tai_lieu | `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (633 file, 3577 bang, 1038 o ngay, 109 ma QD), khong chi 'khong thay loi'` |
| kiem_thuyet_minh | `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 45/45 nut co mat trong CA 2 ban` |

**Cổng ĐỎ duy nhất** — `test_S0_R3_02`: `MONG_PYTEST_TOAN_BO = 6528 · MONG_PYTEST_WEB = 714 ≠ thu thập 6745 (366 tệp) · tests/web 727`. [Inference] Nguyên nhân: các bài làn 4A1 thêm *(116 ở 7 tệp mới, đo; phần còn lại ở tệp cũ ⛔ đo riêng)* — số thu thập 6745 hơn sàn 6528 là **217**, ⛔ quy hết cho làn. ⛔ Tôi sửa sàn *(luật WO)* ⇒ **orchestrator nâng sàn lên 6745 / 727 khi gộp**. Tập đỏ còn lại = ĐÚNG đường nền *(13 `failed` + 14 `errors` = nhóm `SO_THAT` kho thật · `test_mui_thu_luoi` · `test_g_mod_3_*`; đã chạy cùng danh sách trên worktree `b695176` ⇒ cùng đỏ).*
**Chưa chạy:** `kiem_so_song` · `dong_bo_so_song` · `khop_owner` *(cần kho thật / đỏ từ nền — §8)*.

## 6 · Đo SA 02/12 *(hàm canh — ⛔ 0 giá trị ô in; chỉ tên tab/cột · số đếm · HÌNH DẠNG ô: chữ số → `9`, chữ → `a`)*

**Bảng đối chiếu tên cột** *(`[GIẢ THUYẾT]` của hợp đồng ⇒ đo)*:

| Nguồn | Hàng tiêu đề | Kết |
|---|---|---|
| `Bank Transactions` · `Cash Ledger Transactions` | 2 | `Transaction date · Description · Currency · Debit · Credit · Reference number · Source · Num · Check trùng…` ⇒ khớp A1-04 |
| `[Importrange]PM_Unpivot` | 2 (28 cột) | **19/19** tên `RI_P100` khớp |
| `[Importrange]PE_Unpivot` | 2 (23 cột) | *(đã chốt (b))* `RI_PE` từng lệch 4 tên: `Payment Type` ↔ thật `Loại giao dịch (Payment Type)` · `Budget Code` ↔ `Budget Code (HDCode)` · `CDT1` ↔ `Chủ dự toán (CDT1)` · `Currency` ↔ `Đơn vị tiền tệ (Currency)` |
| `[Importrange]PI_Unpivot` | 2 (24 cột) | *(đã chốt (b))* `RI_PI` từng lệch 4 tên: `Ghi chú` ↔ `Ghi chú (nếu có)` · `Budget Code_PI` ↔ `Budget Code (HDCode)_PI` · `CDT1` ↔ `Chủ dự toán (CDT1)` · `Số tiền` ↔ **hai** cột thật `Số tiền cần thanh toán` (idx 20) và `Tổng số tiền phát sinh (Transaction Amount)` (idx 6) |
| `1.3 Ledger NIS/INT/COM 2025` (sổ gộp H1000) | 3 (37 cột) | 37/37 khớp `khai_ho.TD_H1000` |
| `CFA2 \| MID 3 \| GI Platform Data Ledger` | 7 (30 cột) | `Khoá B` = cột B, tiêu đề **`Diễn giải`**: **408/408** ô khớp `-\d{6}-No\d+$`; `ITL ID` (cột M): **0/409** khớp ⇒ GIẢ THUYẾT `Khoá B` ĐÚNG |

**Số đếm / hình dạng dùng để chọn mặc định** *(cột nào, bao nhiêu ô)*:

| Phép đo | Kết |
|---|---|
| Thứ tự ngày `a/b/YYYY` — `Bank Transactions` A · `Cash Ledger` A · `PM_Unpivot` A | chắc **MD** 6.244 · 1.349 · 2.185; chắc **DM** **0 · 0 · 0**; mơ hồ 4.732 · 829 · 1.724 ⇒ mặc định ô mơ hồ = **MD** (locale en_US) |
| `A1-17` `FT<yy><ddd>` ↔ ngày dòng — `Bank Transactions` | 10.976 dòng · **3.146** Ref dạng FT · ngày = ngày suy từ FT khi đọc **MD**: **3.119/3.146** (99,1%) · đọc DM: 130 *(chỉ khi ngày = tháng)* ⇒ GIẢ THUYẾT A1-17 **ĐÚNG**; 27 dòng lệch sẽ bị cờ `R-A1-FT-NGAY` |
| Kỳ dịch vụ `PE_Unpivot` M · N | hình `999999` (`YYYYMM`) **2.943/2.956** · **2.921/2.956**; còn lại nhiễu `9999` · `99999` · `9/9999` … |
| Kỳ dịch vụ `PI_Unpivot` H | `999999` 1.577 · **`9/9999` (M/YYYY) 1.080** · rỗng 798 · lạ 6 ⇒ thêm `M/YYYY` vào `phan_tich_ngay` |
| `MID 3` F · G (kỳ) · Q · R (ngày tiền) | F · G `999999` **408/408**; Q `M/dd/yyyy` ~96% + `dd-Mon-yy` 24; R `9` (ô `0`) 160 · chữ giữ chỗ 90 |
| `MID 3` O · P (`PE Amount` · `PM Amount`) | O số kiểu US 421/421; **P: 176/421 ô là chữ giữ chỗ**, còn lại `9999.99` (thập phân chấm, ⛔ nghìn) |
| `1.3 Ledger` A (ngày) · E · F | `dd-Mon-yy` 7.585/7.585 *(`_DMON` đọc được)*; E · F số kiểu US |

## 7 · GIẢ ĐỊNH *(làm theo khuyến nghị; orchestrator đổi được)*

1. **Tên RI của `RI_PE`/`RI_PI` = tiêu đề THẬT** — orchestrator chọn (b) @ `b0fad1f`; đã merge `f53e58f` và đổi `de_xuat_anh_xa.DONG_NGHIA` · `COT_SO` · `doi_chieu_tep.COT_TIEN_MOT` · `luoi_giao_dich.ANH_XA_7` + bài. Tiền PILine = `Số tiền cần thanh toán` *(⛔ `Tổng số tiền phát sinh`)*.
1b. **`theo_nhom`** *(hợp đồng `5a7bd0d`)*: khoá `"<Tài khoản>|<tiền tệ>|<YYYY-MM-DD>"` với `Tài khoản` = cột RI `Tài khoản` (nguyên chuỗi `Source`, CÓ THỂ chứa `|` ⇒ tách từ phải) · CHỈ `bank`/`cash` (họ khác `{}`) · CHỈ dòng đã vào RI · tiền chuỗi Decimal. Đột biến 5/5 chết. ⚠ nếu A4-01 muốn khoá theo `Mã TK` thay `Tài khoản` ⇒ đổi một dòng `_theo_nhom`.
2. **`dang_so`**: phần tử `SO` mang `dang_so`; cột tiền Nợ/Có/x khai ở `dang_so_tien: {tên cột gốc: US|VN}` *(WO chỉ nói "KHOA_COT thêm `dang_so`" — cột tiền ⛔ phải phần tử `cot`)*. Không có bằng chứng trong cột ⇒ mặc định **US** + `do_tin` ≤ 0,6 + lý do; cột trộn ⇒ dạng nhiều ô hơn + lý do, ô dạng kia ĐỎ `R-ANHXA-08`.
3. **`Tài khoản` Source không khớp REGEX ⇒ `Mã TK` rỗng + đếm + cờ `R-A1-TK`, ⛔ ĐỎ** *(đọc A1-04: "Mã TK rỗng + đếm")*.
4. **A1-06 dòng bỏ** = dòng KHÔNG có ô ngày *(ô ngày có chữ mà ngoài dạng ⇒ `R-ANHXA-08` ĐỎ, ⛔ nuốt vào dòng bỏ)*; **A1-07 ngoài kỳ** CHỈ khi `ky` truyền vào; cả hai ⛔ vào RI, ⛔ chặn. Áp cho `bank` · `cash`.
5. **`Loại sổ` (H1000) và `Nhóm` (PLT)** do NGƯỜI chọn *(một khuôn dùng chung NIS/INT/COM và PIT; PLT bốn tab cùng tiêu đề)* — đề xuất để TRỐNG ⇒ `chuan_hoa` ĐỎ `R-ANHXA-09` tới khi người điền ở bản gửi lên `POST …/duyet` *(chưa có ô sửa trên màn — §9)*.
6. **PLT**: `Khoá B` ← cột `Diễn giải`; ô KHÔNG có chữ số ở `PE/PM Amount` · `PE/PM Cash Date` (và ngày `0`) ⇒ RỖNG + cờ `W-O-CHU` *(đo: 176/421 · 90/421 chữ giữ chỗ — nếu ĐỎ thì MỌI lô PLT bị chặn)*. Ô CÓ chữ số mà sai dạng vẫn ĐỎ.
7. **`R-HO-02`** = hoà/thấp khi chủ ⛔ chọn họ *(bản đoán ⛔ lưu)*; nghĩa cũ của D *(gợi ý họ ⛔ thuộc danh mục)* giữ nguyên mã — ⚠ hai nghĩa chung một mã.
8. **Màn Giao dịch**: họ ⛔ đủ 7 cột lõi *(p100 · pe · pi · plt)* ⇒ `ANH_XA_7` *(`p100` PS Nợ = tổng số tiền · `plt` PS Nợ/Có = PE/PM Amount)*; `Dòng gốc` = số thứ tự BẢN GHI tệp gốc *(tiêu đề = 1)*, tệp RI sẵn ⇒ số thứ tự dòng; trần 20.000 dòng, Σ tính trên MỌI dòng.
9. `ri_thang.doc_tep` đọc `Mã TK` thay `Tài khoản` khi tệp mang cả `Mã TK` + `Sổ` *(đường cũ ⛔ gãy trong lúc chờ `chay_4a`; gỡ khi A4 thay)*.
10. `test_K1_khong_bi_sua_trong_nhanh_lan` *(so `git diff` với ref `NEN`)* **ĐỎ ngay từ khi C0212 thêm `DOI_HO`** ⇒ thay bằng bài ghim NỘI DUNG hợp đồng K1 *(đỏ khi ai đổi tập khoá)*.

## 8 · Chỗ yếu

* **Đường cũ `chay_ri_thang` ⛔ nuốt được RI mới của `cash` · `pe` · `pi` · `h1000`** *(không có vân tay cũ ⇒ `R-NHAN-HO-01`; `cash` trùng vân tay `bank`)*. Lô chỉ có `bank` + `p100` + `plt` vẫn chạy đường cũ *(đã đo ở `test_chay_lo_goc_pg`)*; lô có họ mới cần `chay_4a` của 4A4.
* **PE/PI thật sẽ ĐỎ `R-ANHXA-08` ở vài chục ô kỳ dịch vụ** *(PE M: 13 ô nhiễu `9999`/`99999`/`9/9999`/chữ+số; PI H: 6)* — đúng luật A1-05b nhưng chặn duyệt; cần quyết: ô lạ ⇒ rỗng + cờ *(như PLT)* hay sửa nguồn.
* **Màn duyệt ⛔ có ô sửa** `Loại sổ` · `Nhóm` · thứ tự ngày · `dang_so` — người chỉ DUYỆT/TỪ CHỐI *(gửi `ban` đã sửa qua API được, màn chưa có ô)*.
* `nhan` nhận RI_KHOP bằng vân tay CŨ *(`khai_ho.LUAT_NHAN`)*: RI mới của `h1000` · `pe` · `pi` · `cash` ⛔ có vân tay ⇒ tệp RI sạch của họ ấy đi đường `KHUON_MOI`.
* `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI…` — ĐỎ lúc đo ở `b695176`; **XANH ở đường nền `85f767c`** *(⛔ nằm trong tập đỏ)*; sau khi chuyển RI_PE về tên thật, `de_xuat_anh_xa.py` ⛔ cần nháy đơn nữa.
* **Bank ≡ cash trùng tiêu đề** *(đo SA: cả hai `Transaction date · Description · Currency · Debit · Credit · Reference number · Source · Num …`)* ⇒ `chon_ho` luôn HOÀ ⇒ MỌI tệp bank/cash tải không chọn họ đều ĐỎ `R-HO-02`; ⛔ có đường tự quyết *(đúng luật "⛔ mặc định bank")*. Hệ quả: 3 bài `test_chay_lo_goc_pg` của C/D phải sửa *(§3)*; người dùng PHẢI chọn Họ ở ô khi tải. Nếu orchestrator muốn tự quyết bank khi hoà bank/cash ⇒ đổi `chon_ho` một chỗ + đảo bài.
* `khop_owner.py --kiem` ĐỎ từ nền *(đo ở worktree `b695176`)*; `kiem_so_song` cần kho thật *(⛔ chạy ở cụm 5434)*.
* Bài ĐỎ-trước: ghi bằng số lần chạy *(§3)* trên cây TRƯỚC khi thêm mã, ⛔ có commit riêng "chỉ bài" *(1 commit ① mã + bài theo mẫu WO)*.

## 9 · Việc dở / bước kế

1. R1 → sửa → R2 *(`fls-test`)*; gộp.
2. **Đã chạy `--duong-nen`** *(§5)*; chỉ còn nâng sàn `MONG_PYTEST_*` ở bước gộp.
3. Quyết 3 điểm §8 *(đường cũ vs `chay_4a` · ô lạ PE/PI · miễn `hop_dong_4a.py` ở bài sao kê)*.
4. Màn: ô sửa `Loại sổ` · `Nhóm` · thứ tự ngày *(UI)*; A1-12 *(bắt buộc bank+p100, cảnh báo thiếu họ)* vẫn ở đường cũ `lap_lo`.
5. `H1000`: đọc nguyên sổ `1.3 Ledger` của từng file lương tháng *(đã có họ)* — chưa đo file THÁNG *(chỉ đo sổ gộp)*: khối "No-sheet" NIS/INT/COM ↔ PIT ở `Payroll A8–A9 · C1–C3` ⛔ đọc.

Commit ① mã + bài · ② BG. Trailer = hai dòng của CHÍNH phiên.
