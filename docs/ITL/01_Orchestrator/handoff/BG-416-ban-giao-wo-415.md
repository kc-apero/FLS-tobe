# BG-416 — bàn giao `WO-415` · Lát 02/12 · làn A · chuẩn hoá tất định tệp gốc → RI

| | |
|---|---|
| **Thuộc** | `WO-415` (lát 02/12 · làn A · AX1 · AX2 · AX3 · AX5 rút + R1 của N0) |
| **Phát bởi** | `fls-dev` làn BE · phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-test` (R1 → `KQ-417`; R2 → `KQ-418`) |
| **Nhánh** | `isp/A0212` → `claude/bold-galileo-zukpaf-isp/A0212` · nền `NEN @ f7716ce`, đã gộp `NEN @ 9dc345f` (phép `TRICH`) |
| **Kho thật** | `KHONG_CHAM` — cụm PG riêng cổng **5434**; 0 lần chạm kho thật · 0 giá trị thật |
| **Hợp đồng** | `fls/nap_csv/khuon_anh_xa.py` ⛔ sửa trong nhánh (đã nhận bản `9dc345f` từ orchestrator) |

**Một câu:** `fls/nap_csv/` có thêm bốn mô-đun thuần — `quy_tac_dau` (SD-1…SD-5) · `chuan_hoa` (7 phép `CHON · NGAY · SO · HANG · TRA · TRICH · BO`) · `doi_chieu_tep` (A4, đường độc lập) · `nhan_khuon` (4 kết cục) — cùng bộ tệp gốc tổng hợp `tests/fixture/csv_goc/` (7 csv + 4 json); AC-A1…A5 đều có bài; đột biến AC-A3 chứng minh ĐỎ.

## A · Tệp

| Tệp | Vai |
|---|---|
| `fls/nap_csv/quy_tac_dau.py` | `ap_quy_tac_dau(ma, no, co, x) -> (ps_no, ps_co)`; chỉ `decimal`; `LoiAnhXa.luat` ∈ {`R-ANHXA-08` (SD-5 x = 0), `R-ANHXA-09` (mã lạ)}; kiểu ngoài `Decimal`/`None` ⇒ `TypeError` |
| `fls/nap_csv/chuan_hoa.py` | `chuan_hoa(noi_dung, ban, bang_tra=None) -> (csv_ri, doi_chieu)`; tiêu đề ra = `ri_thang.LUOC_DO[ho]`; gọi `doi_chieu_tep.doi_chieu` ở cuối |
| `fls/nap_csv/doi_chieu_tep.py` | `doi_chieu(noi_dung, ban, csv_ri) -> dict`; ⛔ import `chuan_hoa`/`quy_tac_dau` (bài AST canh); Σ mong bằng bảng đại số `QUY_TAC_DAU`, dung sai 0 |
| `fls/nap_csv/nhan_khuon.py` | `nhan(noi_dung, ten, ban_da_duyet)` + `van_tay_khuon(ten_cot)` |
| `fls/nap_csv/_doc_ri.py` | MỘT cầu nối nhập `tools/ri_thang.py` (`chuan_so` · `phan_tich_ngay` · `nhan_ho` · `la_cot_cam` · `LUOC_DO` · dò dấu phân cách) |
| `tools/sinh_csv_goc.py` | sinh tất định `tests/fixture/csv_goc/` (⛔ chép tay); tiêu đề lấy theo CHỈ SỐ của `sao_ke.KHUON_RA` (bài `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` cấm chép chữ ở `tools/`) |
| `tests/fixture/csv_goc/` | (a) `bank_transactions_sd1.csv` · (b) `…_sd4.csv` · (c) `mot_cot_co_dau_sd5.csv` · (e) `bank_khuon_doi.csv` · (d) `loi_tieu_de_la` · `loi_ngay_ngoai_dang` · `loi_sd5_x_bang_0` + `anh_xa/{bank_sd1,bank_sd4,mot_cot_sd5,bang_tra}.json` |
| `tests/nap_csv/test_{quy_tac_dau,chuan_hoa,nhan_khuon,csv_goc_fixture}.py` | **136 bài mới** (24 · 82 · 21 · 9); bài N0 `test_csv_mau.py` 41 giữ nguyên |

Fixture (a): `Source` theo hình `a | SYN00n_aaa aaa_aaaaaaaaa` (⛔ số TK thật; `quet_pii_repo` 0). Bản ánh xạ chuẩn họ bank dùng `TRICH TK_TU_SOURCE` cho `Source → Tài khoản` đúng lời orchestrator; tệp (c) giữ phép `TRA` (+ `bang_tra.json`) để phép `TRA` có bài đầu-cuối.

## B · Bài (ĐỎ trước) — đếm có nhãn (Đ4)

ĐỎ trước: mỗi nhóm bài được viết trước mã và chạy trên cây KHÔNG có mô-đun ⇒ `ImportError` lúc thu thập (`quy_tac_dau`: dòng ĐỎ đã đọc; ba mô-đun còn lại: bài đẩy trước mã ở `b13926e`/`5b24c75`, mã ở `7a7800f`). ⚠ Riêng `test_csv_goc_fixture.py` viết SAU script sinh (không có ĐỎ thật) — nó canh tính tất định/PII/hình dạng, không canh logic.

| AC | Bài (số = bài, không phải tham số) | Phủ |
|---|---|---|
| **A1** | 6 phép × ≥ 1 bài: `CHON` 1 · `NGAY` 15 (DM/MD/YMD · NG-1…7 · thứ tự chọn sai ⇒ 08 · `a/b/YYYY` ở YMD ⇒ 08 · rỗng) · `SO` 10 (SO-1/2/3 · `(1,500)` âm kế toán · `1.234`/`1,234` mơ hồ · ngoài dạng) · `HANG` 1 · `TRA` 1 (khoá thiếu + bảng vắng) · `BO` 2 (cột cấm bỏ TRƯỚC khi đọc + 0 byte email ở đầu ra; cột cấm thứ hai) · `TRICH` 4 (3 + 1 đầu-cuối trên fixture; ≥ 1 khớp, ≥ 1 ⛔ khớp, mẫu ngoài danh mục ⇒ 09) | ✓ |
| **A2** | `SD1-a/b/c` · `SD2-a/b/c` · `SD3-a/b/c` · `SD4-a/b/c` · `SD5-a/b/c/d/e` (+ đầu-cuối qua `chuan_hoa` cho SD-1/4/5); `AX2_6` đếm bài theo `QUY_TAC_DAU`, `AX2_6b` chứng minh ĐỎ khi thêm `SD-6` giả; `AX2_8` so hai nguồn (mã ↔ bảng đại số) trên lưới âm·0·dương·rỗng | ✓ |
| **A3** | `test_AC_A3_…` ×3 (đột biến bằng `monkeypatch` + chạy `doi_chieu` THẲNG); đột biến TRÊN TỆP THẬT ở §C | ✓ |
| **A4** | 4 kết cục mỗi cái ≥ 1 bài; `tests/fixture/csv_lo/hop_le/*` ⇒ `RI_KHOP` **5/5** (mẫu số 5 khai trong bài); `R-NHAN-HO-02` (T1) ⇒ `DO` | ✓ |
| **A5** | `test_AC_A5_…` ×3 (a·b·c): `chuan_hoa` → `csv_ri` → `ri_thang.nhan_ho` ⇒ `(0, "bank", [])`, mã luật `NH-01`/`NH-05` | ✓ |

## C · Đột biến AC-A3 (trên tệp thật, trong worktree riêng, trả nguyên)

Lệnh: chạy `chuan_hoa` trên `bank_transactions_sd4.csv` + `bank_sd4.json`.

| Trạng thái | Kết |
|---|---|
| nguyên | `XANH []` · `co_mong = co_ri = 24202823.70` |
| `quy_tac_dau.py` SD-4: `return no, _am(co)` → `return no, co` | **`DO ['R-ANHXA-06']`** · `co_mong 24202823.70 ≠ co_ri -24202823.70`; Σ Nợ vẫn khớp ⇒ chỉ 06 |
| trả nguyên (`git checkout`) | `XANH []` |
| (thêm, Step 36) `quy_tac_dau.py` SD-3: `return co, _am(no)` → `return co, no` | `test_SD3_a` · `test_SD3_c` · `test_AX2_8` ĐỎ (3 đỏ / 24) |

## D · Cổng (lệnh + dòng KẾT nguyên văn)

Môi trường: `export PG_DSN='postgresql://fls:fls@localhost:5434/fls' PG_DSN_TEST='…/fls_test' PYTHONUTF8=1`; pytest chạy bằng `.venv/bin/python` (python hệ thống thiếu `psycopg`).

| Lệnh | Dòng KẾT nguyên văn |
|---|---|
| `.venv/bin/python -m pytest tests/nap_csv` | `177 passed in 1.21s` |
| `.venv/bin/python -m pytest` (toàn bộ, `@ 7a7800f`) | `13 failed, 6148 passed, 2 xfailed, 14 errors in 1919.71s (0:31:59)` — thu thập 6177 = 6148 + 13 + 2 + 14 |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 51 tuyen` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (605 file, 3442 bang, 1037 o ngay, 109 ma QD), khong chi 'khong thay loi'` |
| `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 35/35 nut co mat trong CA 2 ban` |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |

**Tập đỏ của lượt toàn bộ (13 F + 14 E) — phân loại có đo:**
- **12 F + 14 E = ĐỎ Ở NỀN, không do làn này.** Chạy riêng 12 tệp chứa chúng trên worktree sạch `NEN @ f7716ce` (cùng cụm 5434) ⇒ `12 failed, 61 passed, 14 errors` — đúng cùng tập. Bài mang chữ `SO_THAT` / `mui_thu_luoi` / `g_mod_3_phan_hoach_truong_pm` (cần kho có số thật). [Inference] nguyên nhân là cụm 5434 không chứa số thật; ⛔ đã kiểm từng bài.
- **1 F do làn này, ĐÚNG HƯỚNG:** `tests/test_dung_moi_truong_isp.py::test_S0_R3_02_hang_mau_so_bang_so_bai_THU_THAP` — `MONG_PYTEST_TOAN_BO = 6041 ≠ thu thập 6177`. Chênh `6177 − 6041 = 136` = đúng số bài mới của làn. ⛔ sửa sàn (luật chung); **orchestrator đặt sàn = 6177 + bài các làn khác khi gộp** (số thu thập cây gộp, ⛔ cộng tay).
- `--duong-nen`: **CHƯA chạy** (orchestrator chạy khi gộp).

## E · GIẢ ĐỊNH (⛔ hỏi orchestrator — làm theo khuyến nghị, ghi ở đây)

1. **`fls/` nhập `tools/ri_thang.py`** qua MỘT cầu `fls/nap_csv/_doc_ri.py` (chèn đường `tools/` vào `sys.path`). Khuyến nghị: ảnh Job/app PHẢI chứa `tools/`; nếu không, chuyển `phan_tich_ngay · chuan_so · nhan_ho` về `fls/` (câu D8 của ISP Step 35) và đổi MỘT dòng ở `_doc_ri.py`. **Việc cho làn D/orchestrator kiểm.**
2. **Số mơ hồ `1.234`/`1,234`** (một dấu + đúng 3 số): K1 `KHOA_COT` ⛔ có chỗ khai lựa chọn của người duyệt ⇒ giữ quy ước R0 (coi là NGHÌN) và ĐẾM vào `doi_chieu["mo_ho_so"]`, ⛔ ĐỎ. Hệ quả: `100,000` (số tiền thường) cũng được đếm là mơ hồ.
3. **Khoá bản ánh xạ**: chỉ khoá CHỨC NĂNG (`ho · hang_tieu_de · cot · quy_tac_dau · bo` + `cot_no`/`cot_co`/`cot_tien_co_dau` theo quy tắc) là bắt buộc; khoá mô tả (`ly_do · do_tin · nguon_de_xuat · ten_cot_goc …`) ⛔ bắt buộc. Thiếu khoá chức năng ⇒ `("", {ket: DO, luat: [R-ANHXA-09]})`. Phần tử `cot` chỉ cần khoá theo phép (K1 mẫu của orchestrator bỏ khoá thừa).
4. **Họ**: chấp nhận `fps` là bí danh `p100`. Họ `p100` có MỘT cột tiền ⇒ khai bằng `SO`, `quy_tac_dau` bị bỏ qua; `doi_chieu` đối chiếu `tong_mong`/`tong_ri` (luật 05). Họ `plt`: chỉ đối chiếu SỐ DÒNG (⛔ có cột PS). `h1000` như `bank`.
5. **`TRA` thiếu khoá/bảng và `TRICH` ⛔ khớp**: ô rỗng + đếm (`tra_thieu` · `trich_khong_khop`, khoá = tên bảng / tên cột gốc), `ket` KHÔNG đỏ (đúng lời hợp đồng cho `TRICH`; suy rộng cho `TRA`).
6. **`doi_chieu` mang thêm khoá** ngoài hợp đồng (`so_dong_co_tien_goc/ri` · `o_ngoai_dang` · `tra_thieu` · `trich_khong_khop` · `bo_cam` · `cot_thieu` · `mo_ho_so` · `sha256_ri`); `sigma` = chuỗi `Decimal` `{no_mong, no_ri, co_mong, co_ri}`.
7. **SD-5**: vế còn lại để RỖNG (⛔ 0). `chuan_hoa` cột gốc trùng tên ⇒ lần CUỐI.
8. **`nhan`**: "cùng họ gần nhất" đo trên MỌI bản đã duyệt có ≥ 1 tên cột chung (họ của tệp thô chưa biết), ít cột khác nhất, hoà ⇒ vân tay nhỏ nhất. `ten` (tên tệp) ⛔ dùng. Luật `KHUON_MOI` = `R-ANHXA-02` (+ `R-ANHXA-03` khi có bản để so). `van_tay_khuon` = sha256 64 hex của JSON tên cột (NFC · gộp trắng · casefold · đúng thứ tự, cắt ô rỗng ở ĐUÔI) — **làn B phải dùng đúng hàm `nhan_khuon.van_tay_khuon`** (khác `ri_thang.van_tay` 16 hex).
9. `ban_da_duyet` của `nhan` tra theo KHOÁ = `van_tay_khuon`; `DA_DUYET.ho` lấy từ `ban["ho"]`.

## F · Chỗ yếu · việc dở

- **Chưa chạy** `--duong-nen` (orchestrator chạy khi gộp). Sàn `MONG_PYTEST_*` ⛔ sửa (orchestrator đặt): làn này thêm **136 bài**.
- `doi_chieu` và `chuan_hoa` CHIA SẺ hàm đọc số của R0 (`chuan_so`): lỗi đọc số sẽ lọt cả hai đường. Độc lập chỉ ở đại số dấu · đếm dòng · chọn cột.
- Ô ngày sai KHÔNG qua đường độc lập (`doi_chieu` không đọc ngày); chỉ `chuan_hoa` tự đếm (`o_ngoai_dang`).
- Dòng chỉ có cột cấm (ví dụ chỉ email) vẫn là dòng KHÔNG rỗng ⇒ ra một dòng RI toàn rỗng.
- Tệp có ô CSV chứa xuống dòng trong dấu nháy: `so_dong_goc` đếm BẢN GHI, ⛔ dòng vật lý (Đ4).
- Không có R1/R2 ở phiên này (do `fls-test`).
