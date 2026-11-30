# BG-408 — bàn giao `WO-407` · ISP v3.2.3 Step 1 · **N0** · bộ CSV mẫu bốn họ + tám tệp cài lỗi

| | |
|---|---|
| **Thuộc** | `WO-407` (ISP v3.2.3 Step 1 · N0 · làn DATA) |
| **Phát bởi** | `fls-dev` · 2026-11-30 *(phiên con cloud của orchestrator ISP)* |
| **Nhận** | `fls-test` (R1 → `KQ-409`; R2 cuối → `KQ-410`) |
| **Nhánh** | `claude/bold-galileo-zukpaf-isp/N0` · nền = nhánh làm việc `cb5b07b` (đã có R0 `7ae0917`) |
| **Commit mã** | `6e90a11` *(đã đẩy)* — commit ② = tờ này |
| **Kho thật** | `KHONG_CHAM` — 0 lần chạm kho thật · 0 lần đọc Sheets · 0 giá trị thật. Cụm PG riêng cổng **5435** *(⛔ 5433: ISP ghi 5433, container cloud dùng 5435)* |

**Một câu:** `tests/fixture/csv_lo/` có **13 tệp** *(5 hợp lệ: bank L1 · bank dạng 7 · FPS · H1000 · PLT + 8 lỗi `T1…T8`, mỗi luật một tệp, mỗi tệp đúng một khiếm khuyết khai trong tên)*; **bản khai họ + vân tay tiêu đề nay sống ở MỘT chỗ — `fls/nap_csv/khai_ho.py`** *(dữ liệu, ⛔ logic)* và `tools/ri_thang.py` · `tools/sinh_lo_gia.py` nhập từ đó; `python tools/sinh_csv_mau.py` sinh lại tất định *(2 lần ⇒ cùng sha256, kể cả `PYTHONHASHSEED` khác)*.

## A · Đã đổi

| Tệp | Vì sao |
|---|---|
| `fls/nap_csv/__init__.py` · `fls/nap_csv/khai_ho.py` *(MỚI)* | **bản khai MỘT chỗ**: `HO` · `DANG` *(5 dạng)* · tiêu đề đã đo `TD_L1` `TD_PM` `TD_H1000` `TD_PLT` `KEY7` · `SO_HANG_TREN` · `RONG_CO_TEN` *(rộng · có tên, gõ ĐỘC LẬP với danh sách)* · `COT_CAM_CHINH` · `LUAT_NHAN` *(vân tay `NH-01…05`)*. Chỉ phép gán hằng — bài đọc cây AST canh |
| `tools/ri_thang.py` | **bỏ** khai `HO` · `TEN_HO` · `COT_CAM_CHINH` · `KEY7` · `LUAT_NHAN` *(−15 dòng)*, **nhập** từ `khai_ho` *(+8 dòng; thêm `sys.path` gốc repo để chạy từ thư mục nào cũng nhập được `fls`)*. Logic `nhan_ho` · `LUOC_DO` giữ nguyên |
| `tools/sinh_lo_gia.py` | **bỏ** bản sao tiêu đề `TD_*` · `SO_HANG_TREN` · `TIEU_DE` *(+14 −32 dòng)*, nhập từ `khai_ho`; `sinh_cac_ho(..., cot_email_quan_ly=True)` thêm tham số *(mặc định = hành vi R0)* để N0 xin FPS đúng 28 cột |
| `tools/sinh_csv_mau.py` *(MỚI)* | sinh tất định 13 tệp; **dùng lại** `sinh_lo_gia.sinh_cac_ho` cho giá trị. Thêm 2 hàm dựng lỗi TRONG BỘ NHỚ `lam_sai_ma_hoa` · `lam_vuot_tran_dong` *(vế T7 không commit được — §F-1)* |
| `tests/fixture/csv_lo/{hop_le,loi}/*.csv` *(MỚI, 13 tệp · 90.462 byte)* | bộ mẫu — §B |
| `tests/nap_csv/{__init__,conftest,test_csv_mau}.py` *(MỚI)* | **41** bài — §B |
| `tools/dung_moi_truong_isp.sh` · `tests/test_dung_moi_truong_isp.py` | sàn `MONG_PYTEST_TOAN_BO` **5873 → 5914** *(= thu thập thật `pytest --collect-only`; web **693** giữ)* + bài ghim, cùng commit |

## B · Kết quả đánh số

**N0-1 · đếm cột = bản khai** *(18 bài)* — đo trên **tệp**, so với CẢ `khai_ho.RONG_CO_TEN` LẪN chữ ISP:

| dạng | tệp | hàng tiêu đề | **rộng** | **có tên** | khai · ISP |
|---|---|---|---|---|---|
| bank L1 | `hop_le/bank_l1.csv` | 3 *(2 hàng đệm)* | 38 | 36 | 36/38 ✓ |
| bank dạng 7 | `hop_le/bank_dang7.csv` | 2 | 7 | 7 | 7/7 ✓ |
| FPS (PM) | `hop_le/fps_pm.csv` | 2 | 28 | 28 | 28/28 ✓ |
| H1000 | `hop_le/h1000.csv` | 3 | 37 | 37 | 37/37 ✓ |
| PLT | `hop_le/plt.csv` | 7 *(6 hàng đệm)* | 30 | 30 | 30/30 ✓ |

*(Đ4: **rộng** = số ô của hàng tiêu đề kể cả ô trống; **có tên** = ô khác rỗng; L1 có 2 ô trống ở vị trí 25–26 ⇒ 38 ≠ 36.)* Thêm: tiêu đề **đúng chữ từng vị trí** với `TIEU_DE_DANG` · mỗi tệp nhận đúng họ bằng vân tay `LUAT_NHAN` ở đúng hàng · mẫu số *(Đ3)* 5 dạng, mỗi tệp ≥ 10 dòng · **AP §4.5.2.1 ↔ `khai_ho`** *(Đ2, hai nguồn)*: bài đọc bảng HTML của AP v3.2.x mới nhất trong repo, so hàng tiêu đề · `rộng · có tên` của cả 5 dạng.

**N0-2 · tám tệp lỗi, mỗi tệp đúng MỘT khiếm khuyết** *(13 bài)* — tên tệp mang mã luật; bài đo bằng *thước của fixture* *(⛔ `soat_tep` — bước T1; thước dùng lại hàm R0 `nhan_ho` · `la_cot_cam` · `chuan_so` · `phan_tich_ngay`)* và đòi `set(luật bắt) == {luật của tệp}` + loại + số đo khai TRƯỚC:

| luật | tệp `loi/…` | một khiếm khuyết (suy từ MỘT tệp hợp lệ bằng MỘT phép sửa) | thước bắt |
|---|---|---|---|
| T1 | `T1_hai_ho_khop_cung_luc.csv` | tiêu đề ghép bank L1 + tên chỉ-FPS | `R-NHAN-HO-02` *(≥ 2 họ: bank + p100)* |
| T2 | `T2_them_cot_cam_email_quan_ly.csv` | FPS 28 cột + `Email cấp quản lý/ liên quan PI` **ở cuối** | `cot_cam_ngoai_khai` × 1 |
| T3 | `T3_doi_cho_ps_no_ps_co.csv` | L1 đổi chỗ `PS Nợ` ⇄ `PS Có` *(tiêu đề + dữ liệu — tệp tự nhất quán, chỉ THỨ TỰ sai)* | `doi_cho` × 2 vị trí |
| T4 | `T4_o_tien_khong_phai_so.csv` | đúng một ô `PS Nợ` không phải số | `o_hong` × 1 |
| T5 | `T5_moi_dong_ngoai_ky_2026-08.csv` | 60 dòng đều thuộc 2026-08, lô khai kỳ 2026-09 | `0_dong_trong_ky` *(0 trong · 60 ngoài — Đ3: tệp CÓ dòng)* |
| T6 | `T6_dong_trung_trong_tep.csv` | một dòng lặp y hệt dòng liền trước | `dong_trung` × 1 |
| T7 | `T7_dau_phan_cach_cham_phay.csv` | ngăn cột bằng `;` | `dau_phan_cach_khac_phay` |
| T8 | `T8_lo_chi_co_bank_thieu_fps.csv` | **luật của LÔ**: một bank hợp lệ đứng một mình ⇒ lô thiếu FPS *(byte sạch: T1…T7 im)* | `thieu_ho` = `(p100,)` |

Mặt kia *(Đ5 hai chiều)*: **5 tệp hợp lệ ⇒ 0 luật bắt, 0 dòng ngoài kỳ**; bộ 4 họ đủ ⇒ T8 im, bỏ bank ⇒ T8 báo `bank`. **Luật T1…T8 của AP §4.5.2.3** = đúng 8 luật của bộ tệp *(bài đọc bảng AP — Đ2)*.

**N0-3 · PII** *(5 bài)* — `quet_van_ban` + `so_cn` của `tools/quet_pii_repo.py` trên **13/13 tệp đã đọc** ⇒ **0 chỗ**; máy quét tự chứng minh ĐỎ *(cài số GIẢ dạng `<13 số 0>-010926-CK` vào bản sao ⇒ ≥ 1 chỗ)*; email chỉ ở `@example.invalid` *(≥ 30 địa chỉ giả)*; ⛔ dãy ≥ 8 chữ số liền; **mọi ô ngoài hàng tiêu đề khớp một mẫu tổng hợp** *(> 5.000 ô)*, thước tự chứng minh bắt `Nguyen Van A` · số 13 chữ số · email `gmail`. Cổng thật: `python tools/quet_pii_repo.py` ⇒ **`[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp`** trên 1.606 tệp theo dõi *(gồm 13 tệp fixture và tờ này)*.

**Sinh lại tất định** *(2 bài)*: chạy `tools/sinh_csv_mau.py` ở **hai tiến trình với `PYTHONHASHSEED` = 0 và 4242** ⇒ sha256 của 13 tệp **bằng nhau** và **bằng bản đã commit**; tập tệp trên đĩa = tập sinh ra *(⛔ tệp thừa/thiếu)*.

**MỘT bản khai họ** *(3 bài)*: `rt.LUAT_NHAN is khai_ho.LUAT_NHAN` *(cùng MỘT đối tượng — cũng `KEY7` · `HO` · `TEN_HO` · `COT_CAM_CHINH` · `sinh.TD_*`)* · quét AST `fls/` + `tools/`: ⛔ tệp nào ngoài `khai_ho.py` GÁN lại 14 tên của bản khai · `khai_ho.py` ⛔ `def`/`class`/`if`/`for`/gọi hàm/import · `LUOC_DO` của R0 *(cột R0 đọc)* chỉ gọi tên có trong tiêu đề đã khai.

**R0 giữ nguyên:** `tests/agent/test_ri_thang.py` **80 passed** sau khi chuyển bản khai *(trước: 80)*. Chạy CLI R0 bằng `python3` hệ thống **không có `psycopg`** *(giống Cloud Shell của chủ: chỉ `requests`)* — §E.

## C · Đột biến *(Đ5 — phá nguồn, chạy `tests/nap_csv`, xem bài ĐỎ, trả nguyên, kiểm sha 13 tệp không đổi)*

**31/31 đột biến ⇒ ≥ 1 bài ĐỎ.** *(công cụ chạy: `chay_dot_bien.py` ở scratchpad của phiên; mỗi dòng dưới là bài đỏ đầu tiên + số bài đỏ)*

| # | phá gì | bài ĐỎ |
|---|---|---|
| M1a | `khai_ho`: bỏ cột `No` khỏi `TD_L1` | 10 · `…tieu_de_dung_chu_ban_khai_tung_vi_tri[bank]` |
| M1b | `khai_ho`: bỏ 1 tên khỏi `TD_H1000` + sinh lại | 2 · `…so_cot_co_ten_va_rong…[h1000]` |
| M2a | T4 mang thêm khiếm khuyết T3 | 1 · `…vi_pham_DUNG_luat…[T4]` |
| M2b | T5 có dòng trong kỳ | 2 · `…vi_pham_DUNG_luat…[T5]` + `T5_tep_loi_co_dong…` |
| M2c | T6 không có dòng trùng | 1 · `[T6]` |
| M2d | T8 là tệp FPS | 2 · `T8_la_luat_cua_LO…` |
| M2e | T1 là bank thường | 1 · `[T1]` |
| M2f | T2 thêm cột KHÔNG phải cột cấm | 1 · `[T2]` |
| M2g | T3 không đổi chỗ | 1 · `[T3]` |
| M2h | T7 ngăn cột bằng `,` | 1 · `[T7]` |
| M2i | tệp **hợp lệ** có một ô tiền hỏng | 6 · `tep_hop_le_khong_luat_nao_bat…` |
| M3a | `Diễn giải` = tên người | 1 · `…moi_o_cua_13_tep_la_gia_tri_tong_hop` |
| M3b | số TK dạng `<số>-ddmmyy-CK` | 3 · `quet_pii_repo_0_tren_thu_muc_fixture…` |
| M3c | email `@gmail.com` | 2 · `khong_email_that…` |
| M4a | sinh lại phụ thuộc thứ tự băm *(`set`)* | 1 · `sinh_lai_hai_lan_cung_sha256…` |
| M4b | sinh lại phụ thuộc giờ *(hạt)* | 1 · cùng bài |
| M5a | `ri_thang` gán lại `LUAT_NHAN` | 1 · `CHI_MOT_BAN_KHAI_HO…` |
| M5b | `sinh_lo_gia` gán lại `TD_L1` | 1 · cùng bài |
| M5c | tệp MỚI trong `tools/` khai lại `KEY7` | 1 · cùng bài |
| M6 | `khai_ho` thêm một `def` | 1 · `khai_ho_chi_la_du_lieu…` |
| M7 | `LUOC_DO` gọi tên cột không có | 1 · `luoc_do_doc_cua_R0…` |
| M8a | **AP** §4.5.2.1 `38 · 36` → `38 · 35` | 1 · `ban_khai_hai_nguon_tai_lieu_AP…` |
| M8b | **AP** §4.5.2.3 luật `T8` → `T9` | 1 · `luat_T1_T8_cua_AP…` |
| M9 | `lam_sai_ma_hoa` không đổi mã hoá | 1 · `T7_hai_ve_con_lai…` |
| M12 | tệp thừa trong `loi/` | 4 · `dung_8_tep_loi…` |
| M13 | `SO_BANK_MAU` 60 → 9 *(mẫu số nhỏ — Đ3)* | 4 · `mau_so_5_dang…` |
| M14 | 1 byte thêm vào `bank_l1.csv` đã commit | 1 · `sinh_lai_…_khop_tep_da_commit` |
| M15 | thước giá trị tổng hợp thêm mẫu `.*` | 1 · `thuoc_do_gia_tri_tong_hop_bat_duoc…` |
| M16 | `quet_pii_repo` mù mẫu `dien_giai_CK` | 1 · `may_quet_bat_duoc_so_TK…` |
| M17 | vân tay `NH-01` đòi tên cột không có | 9 · `nhan_dung_ho…[bank]` |
| M18 | `khai_ho`: hàng đệm PLT 6 → 5 | 7 · `…[plt]` ×3 + AP |

*(M13 lần đầu đặt `= 5` làm chính generator `IndexError` ở T6 — đột biến vô nghĩa; đổi `= 9`. Mọi nguồn bị phá đều trả nguyên: `git diff` chỉ còn thay đổi có chủ đích, sha 13 tệp trước = sau.)*

**TDD — hai lần ĐỎ trước khi viết mã** *(giữ ở scratchpad phiên; trích)*: **RED#1** `ModuleNotFoundError: No module named 'sinh_csv_mau'` *(1 lỗi thu thập — chưa có bản khai, chưa có generator)*. **RED#2** *(sau khi chuyển bản khai + khung generator rỗng)*: `32 failed, 8 passed` — 32 bài đỏ đúng lý do `0 tệp / len({}) = 0 ≠ 13`, 8 bài xanh = bài về bản khai + đối chiếu AP. Rồi viết generator ⇒ **39 passed, 2 failed** *(2 lỗi của chính bài: `loi` là danh sách; máy quét đếm 2 lần một số cài)* ⇒ sửa bài ⇒ **41 passed**.

**Một lỗi do cổng bắt, đã sửa:** lần chạy `quet_pii_repo` đầu báo `[ĐỎ] 3 chỗ · 1 tệp` — đó là **chính `tests/nap_csv/test_csv_mau.py`**: số TK GIẢ tôi cài để chứng minh máy quét ĐỎ viết nguyên văn trong mã nguồn, khớp mẫu `dien_giai_CK`. Sửa: dựng chuỗi lúc chạy `"0" * 13 + …`. ⇒ `[ĐẠT] 0 chỗ`.

## D · Cổng *(kết quả nguyên văn)*

| Lệnh | Kết quả |
|---|---|
| `python -m pytest tests/nap_csv tests/agent/test_ri_thang.py tests/kiem/test_quet_pii_repo.py tests/test_dung_moi_truong_isp.py` | `198 passed in 63.75s (0:01:03)` *(41 bài N0 + 80 R0 + bài máy quét PII + bài ghim sàn)* |
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5435` — **MỘT lần**, chạy MỘT MÌNH, trên `6e90a11` | `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` *(exit 0)* — dòng nguyên văn dưới bảng |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` *(chạy sau khi tờ này vào cây)* | xem khối dưới |
| `python tools/quet_pii_repo.py` *(sau `git add`)* | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` — `quét 1606 tệp theo dõi · ĐÃ ĐỌC 1639 mục (kể cả ruột zip) · 3 mẫu (mong 3) · 0 số đã biết` |
| sàn | `MONG_PYTEST_TOAN_BO` **5873 → 5914** = `pytest --collect-only` thật *(+41 = `tests/nap_csv`)*; `MONG_PYTEST_WEB` **693** giữ *(đo `tests/web --collect-only` = 693)*; bài ghim `test_S0_R2_03` · `test_S0_R3_02` cùng commit |
| ⛔ CHƯA CHẠY | `kiem_so_song` · `dong_bo_so_song` · `khop_owner --kiem` · `soi_bang_tuyen` · `kiem_thuyet_minh` — ngoài danh sách cổng của phiên; bước ⛔ chạm số sống · tuyến · nút |

`--duong-nen` (cụm riêng **5435**, ⛔ 5433) — nguyên văn:

```
  [ĐẠT] venv + 3 gói              psycopg 3.3.9 · pytest 9.2.0 · import-linter 2.17
  [ĐẠT] cụm PG localhost:5435    cụm CỦA MÌNH: pg_ctl status 0 · postmaster.pid cổng 5435 · pg_isready 0 · PG_DSN phục vụ bởi postmaster 470
  [ĐẠT] role fls LOGIN + CREATEDB  đăng nhập bằng PG_DSN được · rolcreatedb = t
  [ĐẠT] di trú + pg_verify        28/28 di trú áp · pg_verify khớp 29 bảng/view (0 lệch)
  [ĐẠT] lint-imports               Contracts: 11 kept, 0 broken. (exit 0)
  [ĐẠT] HD1 do_voi_so_luong        chay 9845 / co 9967 (exit 0)
  [ĐẠT] kho fls RỖNG             fls_itl = 0 dòng (kết nối chỉ đọc)
══ ĐƯỜNG NỀN pytest (bài đỏ CÓ SẴN ≠ lỗi môi trường — SO theo node id với duong_nen_bai_do.txt)
  ── pytest toàn bộ · exit 1 · log /tmp/fls_isp_pytest.cWQrIL
     12 failed, 5886 passed, 2 xfailed, 14 errors in 2045.88s (0:34:05)
  [ĐẠT] đường nền toàn bộ tập đỏ + XFAIL = đường nền: 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5914 bài (mong ≥ 5914) · skipped 0 · deselected 0
  ── pytest tests/web · exit 1 · log /tmp/fls_isp_pytest.nODWnr
     3 failed, 690 passed in 209.14s (0:03:29)
  [ĐẠT] đường nền tests/web  tập đỏ + XFAIL = đường nền: 3 = 3 node id (trong đó XFAIL 0 = 0 · thêm 0 · bớt 0) · chạy 693 bài (mong ≥ 693) · skipped 0 · deselected 0
══ KẾT: ĐẠT — mọi phép kiểm khớp mong
```
*(28 = 12 failed + 14 errors + 2 xfailed của toàn bộ, và 3 của `tests/web`: **đỏ CÓ SẴN của đường nền** — container cloud ⛔ có `docker`/`gcloud` thật…; cổng so theo node id với `duong_nen_bai_do.txt`: **thêm 0 · bớt 0** ⇒ N0 ⛔ làm đỏ thêm bài nào.)*

`kiem_tai_lieu` nguyên văn:

```
quet 588 file .md · 3367 bang markdown

OK K1 version header vs changelog  (da do: 588 file)
OK K2 so CR khop 2 file            (da do: MASTER_INDEX vs 07 §5)
OK K3 bang markdown khong lech     (da do: 3367 bang)
OK K4 CR dong co chung cu do duoc  (da do: 07 §5)
OK K5 khong ngay CHUA XAY RA       (da do: 1029 o ngay)
OK K6 ma QD khong bi cap hai lan   (da do: 107 ma)

✅ cong tai lieu DAT — va no da do duoc that (588 file, 3367 bang, 1029 o ngay, 107 ma QD), khong chi 'khong thay loi'
```

## E · Cloud Shell của chủ vẫn chạy được R0

`/usr/local/bin/python` *(Python 3.13 **không có `psycopg`**, có `requests` — giống `~/.fls-agent-venv` của chủ ở `BG-396` §B)*, chạy từ thư mục `/tmp` *(⛔ gốc repo)*:

```
python tools/sinh_lo_gia.py --ra <thư mục ngoài repo>/lo_gia
python tools/chay_ri_thang.py --lo <…>/lo_gia --ky 2026-09 --ra <…>/ra_gia
```
⇒ `NHẬN h1000 ← tep_1.csv · luật NH-03 · hàng tiêu đề 3 · 12 dòng` · `NHẬN bank ← tep_2.csv · luật NH-01 · … 60 dòng` · `NHẬN plt ← tep_3.csv · luật NH-04 · hàng tiêu đề 7 · 10 dòng` · `NHẬN p100 ← tep_4.csv · luật NH-02 · … 36 dòng · bỏ cột Email Address + Email cấp quản lý/ liên quan PI` · `chuỗi ĐẠT · ITL 60×47 (MƯỢN 0) · CCR 36×37` · `cách ly: 70 tệp mở · vi phạm 0 · mạng vi phạm []` · `KẾT: ĐẠT` — **đúng khối B1 của `BG-396`**: chuyển bản khai sang `fls/nap_csv/khai_ho.py` ⛔ làm hỏng đường Cloud Shell. `khai_ho.py` ⛔ import gì ngoài `__future__`; `fls/` nằm trong danh sách cho phép của `CanhDoc` *(AC23)*. Chủ chuyển mã bằng `git archive` CẢ repo ⇒ có `fls/nap_csv/`.

## F · Giả định *(spec mơ hồ ⇒ chọn phương án hẹp nhất; kèm khuyến nghị — ⛔ đã chờ)*

1. **T7 chỉ commit vế "dấu phân cách".** Luật T7 *(AP §4.5.2.3)* có ba vế: UTF-8 · dấu phân cách · trần 20 MB / 50.000 dòng. Vế **mã hoá** ⛔ commit được: một `.csv` ⛔ UTF-8 làm `tools/quet_pii_repo.py` **ĐỎ** *(`khong_doc_la` — `tests/kiem/test_quet_pii_repo.py:128` khoá "đuôi ⛔ khai + ⛔ đọc được ⇒ ĐỎ")* ⇒ cổng `quet_pii_repo 0` của chính WO này vỡ. Vế **trần** cần ≥ 50.001 dòng. Hai vế ấy dựng **trong bộ nhớ**: `sinh_csv_mau.lam_sai_ma_hoa(raw)` *(cp1258)* · `lam_vuot_tran_dong(raw)`, có bài chứng minh thước T7 ĐỎ ở cả ba vế. *Khuyến nghị:* bước **T1** dùng hai hàm này trong `test_soat.py`; ⛔ sửa `quet_pii_repo` (đang canh đúng).
2. **T8 là luật của LÔ, ⛔ của byte** *(AP: "đủ họ cho chuỗi: bank + FPS")* — một tệp không thể thiếu họ khác. Tệp T8 là **bank hợp lệ đứng một mình** *(dữ liệu khác tệp hợp lệ — hạt riêng, 12 dòng)* ⇒ lô `[tệp]` thiếu FPS. Bài chốt: byte sạch (T1…T7 im) **và** `thieu_ho == (p100,)`. *Khuyến nghị:* T1/AX14 gọi T8 trên lô, ⛔ trên tệp.
3. **T2 "cột cấm" = cột cấm THỨ HAI ngoài khai.** `Email Address` **nằm trong 28 cột** của FPS (đo 30/11) nên tệp hợp lệ **có** nó — T2 bỏ nó và báo `đã bỏ 1 cột`, ⛔ lỗi. Khiếm khuyết của tệp T2 = thêm `Email cấp quản lý/ liên quan PI` *(C8 chủ chốt 30/11)* **ở cuối** *(⛔ chèn giữa: vị trí 28 cột đã khai giữ nguyên ⇒ ⛔ dính T3)*. Tệp này có CẢ HAI cột cấm với giá trị `@example.invalid` ⇒ đúng tệp cho bài canh chuỗi `T1-3` của bước T1.
4. **T1 chọn vế "≥ 2 họ khớp" `R-NHAN-HO-02`.** ISP T1 còn một vế ĐỎ nữa *(⛔ hàng tiêu đề — `R-ANHXA-01`)* và một vế KHÔNG ĐỎ *(0 họ khớp ⇒ `khuon_goc`)*: cả hai dựng được từ tệp hợp lệ bằng cách cắt/đổi hàng tiêu đề ngay trong bài T1 ⇒ ⛔ tệp thứ 9 *(WO: "8 tệp lỗi")*.
5. **13 tệp, ⛔ 16.** ISP mục 7 *"16 tệp fixture"* ≠ mục 2 *"4 hợp lệ + 1 PLT + 8 lỗi"* = **13** *(Đ4: hai con số đếm hai thứ khác nhau — mục 2 trùng bài N0-1)*. Làm theo mục 2 + N0-1 *("dạng 7 7/7")*. Hai biến thể dạng 7 *(Ledger 112: 8 · 8 · Ledger 111: 9 · 9, AP §4.5.2.1)* mới ghi ở chú thích `khai_ho.py`, **chưa** sinh tệp. *Khuyến nghị:* BA đính chính số 16 ở lượt ISP kế.
6. **Thước T1…T8 của fixture ở trong bài, ⛔ ở `fls/`.** Chúng chỉ đo "tệp mẫu có đúng một khiếm khuyết không"; luật thật là `fls/nap_csv/soat.py` *(T1)*.

## G · Dev tự thấy còn yếu *(Test soi chỗ này trước)*

1. **Giá trị mẫu rất "sạch"**: chỉ ngày ISO · số nguyên thuần · không có dạng hiển thị của bảng tính (`1,234,567` · `02-Sep-2026` · `0,500`). Cố ý — dạng hiển thị là việc của `tests/fixture/csv_goc/` ở **AX1** *(ISP D8)*; R0 đã có bài cho `chuan_so` · `phan_tich_ngay`. Nhưng nghĩa là N0 **không** bắt lỗi "bộ đọc vỡ trên dữ liệu bẩn".
2. **Phụ thuộc bố cục AP**: bài `…ban_khai_hai_nguon_tai_lieu_AP…` · `…luat_T1_T8_cua_AP…` đọc bảng HTML tại `id="v32-2-1"` · `id="v32-2-3"` của **AP v3.2.x mới nhất trong repo** *(hôm nay v3.2.2; v3.2.3 đang ở nhánh `…-isp/AP323` chưa gộp — bảng giống hệt, đã so)*. BA đổi mã mục ⇒ bài ĐỎ *(Đ5: ⛔ đo được là ĐỎ)* — cố ý, nhưng sẽ làm phiền một lần.
3. **`fls.nap_csv` chưa nằm trong hợp đồng `.importlinter`** *(11 hợp đồng, không thêm)* — N0 chỉ có dữ liệu, ⛔ import gì ngoài `__future__`. Bước **T1** *(`soat.py` "thuần, ⛔ `fls.db`")* là chỗ thêm hợp đồng.
4. **Thước fixture dùng `ri_thang.nhan_ho` của R0** *(công cụ chủ chạy tay)*: nếu T1 viết `nhan_ho` mới ở `fls/nap_csv/soat.py` rồi gỡ bản R0, các bài N0-2 phải đổi sang hàm mới *(một dòng nhập)*. Chấp nhận: đỡ nhân đôi logic khớp vân tay.
5. **Tên `HO` ⛔ nằm trong quét AST** "ai gán lại tên bản khai": `tools/do_ro_ri_che.py` dùng `HO` cho một tập họ tên NGƯỜI. `HO` chỉ được canh bằng danh tính đối tượng *(`rt.HO is kh.HO`)* — đủ cho R0, ⛔ đủ cho một công cụ mới tự khai `HO = (...)` các họ CSV.
6. **Sinh lại ghi đè, ⛔ xoá tệp thừa** *(`ghi()` không dọn)* — bài canh tập tệp trên đĩa = tập sinh ra *(M12 đỏ)*, nhưng người đổi tên tệp phải xoá tệp cũ tay.
7. **Không chạy**: `kiem_so_song` · `dong_bo_so_song` · `khop_owner --kiem` · `soi_bang_tuyen` · `kiem_thuyet_minh` — ⛔ CHƯA CHẠY: ngoài danh sách cổng orchestrator giao cho phiên; bước ⛔ chạm số sống · tuyến · nút · schema. `--duong-nen` đã chạy `pg_migrate` *(khong co gi de ap · pg_verify khớp)* + `lint-imports` + toàn bộ pytest.
