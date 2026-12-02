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

## G · Vòng sửa sau R1 (`KQ-417` TRƯỢT P0 0 · P1 2 · P2 10 + N0 P2 3 @ `add7412`)

Mỗi mục ĐỎ trước, rồi sửa. Bài mới (số thu thập): **+12** ở `tests/nap_csv` (177 → 189) và **+3** ca tham số ở `tests/agent/test_ri_thang.py` ⇒ **+15** so với `22fc508` (sàn: 6177 → 6192 nếu ⛔ làn khác).

| Mã | Việc | ĐỎ trước (bằng chứng) | Sau sửa |
|---|---|---|---|
| **R1-01** (P1) | `tools/ri_thang.py:304` chỉ MỘT dòng regex: `_SO_NGHIN_CHAM` = `^-?[1-9]\d{0,2}(\.\d{3})+(,\d+)?$` (chuỗi nghìn ⛔ bắt đầu bằng 0 ⇒ `0.500` = 0,5, đối xứng `0,500`). Bài `0.500` · `0.123` · `-0.500` ở bài R0 `test_chuan_so_phay_nghin…` VÀ ca `0.500`/`0.123` ở `test_phep_SO_…` + `test_R1_01_o_tien_0_500…` (sigma `0.500`/`0.123`, ⛔ `500`/`123`). `doi_chieu` (kết quả của `chuan_hoa`) thêm `canh_bao: [{"ma":"W-SO-MO-HO","cot":<tên cột gốc>,"so_o":n}]` khi `mo_ho_so > 0` (kể cả cột tiền), `ket`/`luat` KHÔNG đổi; rỗng ⇒ `[]` | stash regex ⇒ `3 failed, 19 passed` (3 ca `0.ddd`); cũ ⇒ `canh_bao` chưa có khoá | `22 passed` (R0 `chuan_so`); `canh_bao` có bài dương (cột `Số`, cột `Nợ`) + bài rỗng |
| **R1-02** (P1) | bài `test_R1_02_nhanh_dong_co_tien_bi_loai_…`: tệp `0.00` + `100`, xoá ô PS Nợ của dòng `0.00` ở RI (đủ số dòng, Σ `100.00 = 100`) ⇒ đúng `luat == ["R-ANHXA-07"]`, `so_dong_co_tien_goc − so_dong_co_tien_ri == 1` | **đột biến M09** (`if co_tien_goc != co_tien_ri …` ⇒ `if False:`) trước sửa: `177 passed` (sống); sau thêm bài: `1 failed, 93 passed` (đúng bài R1-02 ĐỎ), đã trả nguyên | `189 passed` (`tests/nap_csv`) |
| **R1-03** (P2) | **QUYẾT ĐỊNH CÓ CHỦ Ý (phương án A):** tệp gốc chỉ có tiêu đề (`so_dong_goc == 0`) ⇒ `XANH`, kèm `so_dong_goc = 0`, `sigma` `0` — ⛔ ĐỎ. Lô rỗng bị chặn ở HẠ NGUỒN (T5 · 0 dòng trong kỳ). Trái chữ Đ5 *"tập rỗng ⇒ ĐỎ"* vì Đ3 *"mẫu số 0 là kết quả"*; bài `test_doi_chieu_tep_goc_khong_co_dong_du_lieu…` giữ nguyên. Phương án B (luật mới ⇒ ĐỎ) cần mã luật ở K1 — để orchestrator | — | — |
| **R1-06** (P2, làm vì < 10 phút) | `ho`/`quy_tac_dau` kiểu `list`/`dict`/số ⇒ `R-ANHXA-09` ở CẢ `chuan_hoa` lẫn `doi_chieu` (trước: `TypeError: unhashable type`) | 4/6 ca tham số đỏ `TypeError` (đo ở lượt chạy đầu của bài) | `6 passed` |
| **R1-09** (P2) | **phương án A:** giữ heuristic; người duyệt thấy `ten_cot_goc` (đã có trong kết quả `nhan`). B (chọn hàng nhiều ô chữ nhất) → backlog | — | — |

**Backlog (không làm ở vòng này, mỗi mục đã có chỗ trong `KQ-417`):** R1-04 (bài tự chứng minh ĐỎ của cổng độc lập là vòng tròn; import bắc cầu) · R1-05 (`van_tay_khuon` ⛔ tự cắt ô rỗng ĐUÔI — việc cắt nằm ở người gọi; công thức chép ở `tools/sinh_csv_goc.py`) · R1-07 (`(0)`/`-0` ⇒ `-0` ở SD-1/SD-2; ngữ cảnh 28 chữ số của `_am`) · R1-08 (câu chữ "gạt cột cấm TRƯỚC khi đọc" chỉ đúng nghĩa ở ĐẦU RA) · R1-10 (3 đột biến sống: M14 · M21 · M35) · N0-R1-01 (`NH-05` 4/4 tên "PHẢI KHÔNG" ⛔ bài) · N0-R1-02 (`sys.path` ba nơi; vòng `fls ↔ tools`) · N0-R1-03 (đột biến tương đương).

**Cổng sau vòng sửa** :

| Lệnh | Dòng KẾT nguyên văn |
|---|---|
| `.venv/bin/python -m pytest tests/agent tests/nap_csv tests/adapters` | `863 passed in 183.41s (0:03:03)` |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |

⚠ `tools/ri_thang.py` bị chạm ĐÚNG MỘT dòng regex (+ chú thích cùng dòng) — làn D cũng sửa tệp này (cờ D3): xung đột khi gộp, nếu có, chỉ ở dòng 304. Lượt toàn bộ `pytest` KHÔNG chạy lại ở vòng sửa (R2 chỉ quét phần sửa); sàn `MONG_PYTEST_TOAN_BO` tăng thêm số bài mới của vòng này.

## H · Sửa lỗi đo thật 02/12 (lô 43582) — MỘT heuristic tiêu đề cho `nhan` ↔ `de_xuat`

**Lỗi:** Job `de_xuat` ĐỎ `LOI_HOP_DONG`, `de_xuat`.van_tay ≠ `nhan`.van_tay ở Bank và Payroll. **Gốc (đã đọc mã + tái hiện):** `nhan` chọn hàng ĐẦU có ≥ 3 ô chữ + hàng sau có số/ngày; B chọn hàng NHIỀU ô chữ nhất — tệp xuất Sheets có hàng ghi chú ≥ 3 ô chữ trên tiêu đề thật làm hai bên khác hàng.

| Việc | Chi tiết |
|---|---|
| Một hàm | `fls/nap_csv/nhan_khuon.py`: `doc_dau(noi_dung) -> (rows, phan_cach)` · `tim_hang_tieu_de(rows) -> int \| None` (quy tắc của B: NHIỀU ô chữ nhất · ≥ 3 · ≥ 70 % chữ · còn dữ liệu sau · hoà ⇒ hàng đầu; `chữ·10 < 7·ô` thay `Decimal`) · `ten_cot(rows, h)` (cắt ô rỗng ĐUÔI) · `dang_ngay_cua` · `la_so`. `nhan` dùng chúng; UTF-8 hỏng vẫn `R-DOC-01` ở cửa riêng của `nhan` (B đọc `errors="replace"`) |
| B nhập lại | `ho_so_cot.py`: `doc_csv` = `nhan_khuon.doc_dau` · `dang_ngay_cua` · `la_so` · `ten_cot` nhập lại (cùng ĐỐI TƯỢNG); `tim_hang_tieu_de` còn là vỏ MỎNG: gọi `nhan_khuon.tim_hang_tieu_de`, `None` ⇒ `KhongThayTieuDe` (giữ ngoại lệ của B). Đã xoá regex ngày/số + `_phan_cach` + vòng chọn tiêu đề ở B |
| Fixture mới | `bank_hang_phu_phia_tren.csv` (hàng ghi chú 3 ô chữ + hàng "Từ ngày" trên tiêu đề thật) · `bank_duoi_cot_rong.csv` (3 ô rỗng ĐUÔI mọi hàng) — `tools/sinh_csv_goc.py` (csv_goc: 9 csv + 4 json = 13 tệp) |
| Bài ghim chung | `tests/nap_csv/test_nhan_de_xuat_cung_van_tay.py` (**19 bài**): MỌI tệp `csv_goc/*.csv` (9) + `csv_lo/hop_le/*.csv` (5) = **14** ⇒ `de_xuat(…, None)` và `nhan(…)` cùng `hang_tieu_de` · `van_tay_khuon` · `ten_cot_goc` (tệp `nhan` = DO ⇒ B ném `KhongThayTieuDe`); (f) ⇒ hàng 3 không phải hàng ghi chú; (g) cùng vân tay tệp không đuôi; `hs.doc_csv is nk.doc_dau` (MỘT đối tượng) |
| ĐỎ trước | trước refactor: `4 failed, 15 passed` — `…[bank_hang_phu_phia_tren.csv]` ĐỎ (vân tay `de_xuat` ≠ `nhan` — đúng lỗi đo thật), `…hang_phu_phia_tren_nhan_chon…`, `…MOT_ham…`, `…ghim_CAN_do…` |
| Đột biến (trả nguyên) | `nhan_khuon.tim_hang_tieu_de`: bỏ "nhiều ô chữ nhất" (`if tot is None or len(chu) > tot[0]` ⇒ `if tot is None`, tức lấy hàng đầu thoả điều kiện) ⇒ `2 failed, 38 passed` (`…hang_phu_phia_tren_nhan_chon…`, `…ghim_CAN_do…`). ⚠ Do `nhan` VÀ B giờ dùng CÙNG hàm, phép so `de_xuat == nhan` KHÔNG tự bắt đột biến này (cả hai cùng đổi) — bắt bởi bài tính chất (hàng 3) |
| Bài đổi | `test_nhan_khuon.py::test_hang_tieu_de_can_hang_sau_co_o_so_hoac_ngay` (đòi hàng sau có số/ngày — luật CŨ) ⇒ `…theo_quy_tac_chung_can_con_du_lieu_phia_sau_va_70_phan_tram_chu`; `test_csv_goc_fixture.py` mẫu số 11 → 13 tệp, 7 → 9 csv |
| Cổng | `.venv/bin/python -m pytest tests/nap_csv tests/agent/test_chay_lo_goc*.py` ⇒ `324 passed` · `tests/nap_csv` ⇒ `277 passed` · `lint-imports` ⇒ `Contracts: 11 kept, 0 broken.` · `kiem_tai_lieu` ĐẠT · `quet_pii_repo` `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` · `soi_bang_tuyen` `✅ ban khai KHOP SQL that o ca 59 tuyen` |

⚠ Hệ quả đã biết: luật CŨ của `nhan` (đòi hàng sau có số/ngày) bỏ ⇒ tệp toàn chữ (tiêu đề + dữ liệu chữ) nay nhận `KHUON_MOI` thay vì `DO`. ⚠ `de_xuat`/`nhan` vẫn lệch ở Payroll nếu nguyên nhân KHÔNG phải hàng tiêu đề (chưa tái hiện tệp thật — tệp thật ⛔ vào repo): bài ghim chỉ phủ 14 tệp tổng hợp.

## I · Sửa lỗi đo thật #3 (02/12, tệp Cash Ledger xuất Sheets định dạng MỸ): dạng số THEO CỘT

**Lỗi:** `chuan_so` quyết TỪNG Ô ⇒ `1.234` trong tệp Mỹ (chấm = thập phân) bị đọc 1234 (×1000); `doi_chieu` dùng cùng hàm ⇒ Σ XANH. Màn báo W-SO-MO-HO (Credit 16 ô · Debit 9 ô). **Không đổi hợp đồng K1.**

| Việc | Chi tiết |
|---|---|
| `tools/ri_thang.py` | `suy_dang_so(gia_tri) -> ("US"\|"VN"\|"XUNG"\|None, so_o_US, so_o_VN)` cạnh `suy_thu_tu_ngay`. Bằng chứng US = phẩy nghìn ĐÚNG nhóm 3 (`1,234,567` · `1,234` · `1,234.5`) hoặc chấm thập phân có phần lẻ ≠ 3 chữ số / phần nguyên bắt đầu bằng 0 (`1206.35` · `0.500`). Bằng chứng VN = chấm nghìn ≥ 2 nhóm · chấm nghìn + phẩy thập phân · phẩy thập phân phần lẻ ≠ 3 chữ số / bắt đầu bằng 0. `1.234` MỘT mình ⇒ ⛔ bằng chứng. `chuan_so(s, dang=None)`: `US` ⇒ `1.234` = 1,234 · `1,234` = 1234; `VN` ⇒ `1.234` = 1234 · `1,234` = 1,234; `None` ⇒ hành vi CŨ + đếm mơ hồ (chữ ký cũ giữ nguyên) |
| `chuan_hoa` | MỖI cột số/tiền (`cot_no` · `cot_co` · `cot_tien_co_dau` + cột phép `SO`) suy dạng trên TOÀN tệp rồi đọc mọi ô cột ấy theo dạng ấy; kết quả mang `dang_so: {<tên cột gốc>: "US"\|"VN"\|None}`. Cột TRỘN US+VN ⇒ `R-ANHXA-08` + `dang_so_xung: {<cột>: {"US": n, "VN": m}}` (⛔ giá trị), cột ấy đọc như `None`. `canh_bao` W-SO-MO-HO CHỈ còn cho cột dạng `None` |
| `doi_chieu_tep` | suy dạng ĐỘC LẬP theo cột từ tệp gốc (cùng hàm của R0) rồi đọc ô tiền theo dạng ấy; cột trộn ⇒ `R-ANHXA-08` |

**Bài (ĐỎ trước: `29 failed` trên cây trước sửa, đo ở lượt chạy đầu của bài):** R0 `test_ri_thang.py` +22 ca (`suy_dang_so` 9 · `chuan_so(dang)` 12 · chữ ký cũ 1); `test_chuan_hoa.py` +7 `test_dang3_*` (cột US `1.234`=1.234 ⛔ cảnh báo · cột VN ⇒ 1234 · trộn ⇒ ĐỎ nêu cột · ⛔ bằng chứng ⇒ cảnh báo như cũ · mỗi cột tiền suy riêng · SD-5 · đường độc lập bắt RI đọc sai ×1000 · đột biến). **Đột biến:** (a) `monkeypatch ch.suy_dang_so → (None,0,0)` ⇒ `doi_chieu` ĐỎ `R-ANHXA-05` (đường độc lập vẫn suy US); (b) trên TỆP: `suy_dang_so` luôn trả `(None,0,0)` ⇒ ĐỎ, trả nguyên. Dòng KẾT (b): `19 failed, 188 passed`; trả nguyên ⇒ `207 passed` (test_chuan_hoa + test_ri_thang).

**Bài cũ đổi (hành vi MỚI, có chủ ý):** `(1,500)` · `1,234` · `500,000` là BẰNG CHỨNG US của cột ⇒ `mo_ho_so` 0 (trước: 1); fixture (a) ⇒ `mo_ho_so == 0`, `canh_bao == []`, `dang_so == {Credit: US, Debit: US}`; bài `canh_bao` viết lại dùng ô `1.234`/`2.345` (cột ⛔ bằng chứng).

**Cổng:** `.venv/bin/python -m pytest tests/agent tests/nap_csv tests/adapters` ⇒ `1040 passed` (+ 6 error là PG 5434 TẮT giữa chừng, dựng lại bằng `dung_moi_truong_isp.sh --cong 5434` ⇒ `tests/agent/test_chay_lo_goc_pg.py` + `test_chay_lo_goc.py` + `tests/nap_csv` ⇒ `332 passed`) · `lint-imports` ⇒ `Contracts: 11 kept, 0 broken.`
⚠ Giới hạn: cột có CẢ `1,234` (US) lẫn `12,5` (VN) ⇒ XUNG ⇒ ĐỎ (cố ý); `1,234` MỘT nhóm luôn là bằng chứng US (theo lời orchestrator) — tệp VN có `1,234` = 1,234 thập phân sẽ bị đọc 1234 nếu cột không có bằng chứng VN nào khác. ⚠ `tools/ri_thang.py` bị chạm ở khối `chuan_so`/`suy_dang_so` (làn D cũng sửa tệp này).
