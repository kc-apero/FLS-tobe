# BG-450 — Bàn giao `WO-449` · làn **4A1** (Agent 1 · `A1-01 … A1-17`)

| | |
|---|---|
| **Nhánh** | `isp/4A1` → `refs/heads/claude/bold-galileo-zukpaf-isp/4A1` @ `<<SHA>>` (nền `b695176`; ⛔ force · ⛔ PR) |
| **Phiên** | `session_015KvjqPHybaxNiVNKSNqPQH` · Sonnet 5.5 · cụm PG `5434` |
| **Trạng thái** | ⚠ **BẢN NHÁP (WIP đẩy lên để khỏi mất)** — mục §3 · §4 · §5 còn giữ chỗ `<<…>>` chờ pytest toàn bộ + cổng trên mã đã đóng băng. ⛔ Coi là BG-450 chỉ khi có tin `send_message` "BG-450 xong @ <sha>". Mã `A1-01…A1-17` đã đẩy: `662f641` |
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

<<BAI>>

## 4 · Đột biến — phá nguồn → chạy → ĐỎ → trả nguyên *(`git status` sạch sau mỗi lượt)*

<<DOT_BIEN>>

## 5 · Cổng — lệnh + dòng KẾT nguyên văn

<<CONG>>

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
* `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` **ĐỎ từ nền `b695176`** *(chính `hop_dong_4a.py` mang cặp `"Reference number"` + `"Currency"`)* — đo trên `b695176` sạch; tôi giữ để `de_xuat_anh_xa.py` · `luoi_giao_dich.py` ⛔ thêm ca ĐỎ mới *(khoá tiền tệ nháy ĐƠN)*; orchestrator cần miễn `hop_dong_4a.py` ở bài ấy.
* `khop_owner.py --kiem` ĐỎ từ nền *(đo ở worktree `b695176`)*; `kiem_so_song` cần kho thật *(⛔ chạy ở cụm 5434)*.
* Bài ĐỎ-trước: ghi bằng số lần chạy *(§3)* trên cây TRƯỚC khi thêm mã, ⛔ có commit riêng "chỉ bài" *(1 commit ① mã + bài theo mẫu WO)*.

## 9 · Việc dở / bước kế

1. R1 → sửa → R2 *(`fls-test`)*; gộp.
2. **Chạy `--duong-nen`**: <<DUONG_NEN>>
3. Quyết 3 điểm §8 *(đường cũ vs `chay_4a` · ô lạ PE/PI · miễn `hop_dong_4a.py` ở bài sao kê)*.
4. Màn: ô sửa `Loại sổ` · `Nhóm` · thứ tự ngày *(UI)*; A1-12 *(bắt buộc bank+p100, cảnh báo thiếu họ)* vẫn ở đường cũ `lap_lo`.
5. `H1000`: đọc nguyên sổ `1.3 Ledger` của từng file lương tháng *(đã có họ)* — chưa đo file THÁNG *(chỉ đo sổ gộp)*: khối "No-sheet" NIS/INT/COM ↔ PIT ở `Payroll A8–A9 · C1–C3` ⛔ đọc.

Commit ① mã + bài · ② BG. Trailer = hai dòng của CHÍNH phiên.
