# BG-420 — bàn giao `WO-419` · Lát 02/12 · làn B · A1 đề xuất bản ánh xạ + đo RR1

| | |
|---|---|
| **Thuộc** | `WO-419` (lát 02/12 · làn B) |
| **Phát bởi** | `fls-dev` làn AGENT · phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-test` (R1 → `KQ-421`; R2 → `KQ-422`) |
| **Nhánh** | `isp/B0212` → `claude/bold-galileo-zukpaf-isp/B0212` · nền `NEN` @ `f7716ce`, rồi gộp `NEN` @ `9dc345f` (TRICH + MAU_TRICH) |
| **Kho thật** | `KHONG_CHAM` — 0 lần chạm kho thật; cụm PG riêng cổng **5435**. Sheets: chỉ-đọc, xem §RR1 |
| **Hạn bàn giao** | 03:45 UTC 02/12 (hạn mới do orchestrator) |

**Một câu:** `de_xuat(noi_dung, ten, ky, ncc)` dựng bản K1 `DE_XUAT` bằng từ đồng nghĩa (ncc=None) hoặc bằng mô hình (tên cột + hồ sơ + 3 dòng
ĐÃ CHE), canh tiền hai chiều bằng mã, lùi về heuristic với MÃ LÙI có tên; `Tài khoản` đi bằng phép `TRICH` mẫu `TK_TU_SOURCE`.

## A · RR1 — `Tài khoản` dựng từ đâu *(đo 01/12, SA chỉ-đọc; CHỈ tên cột · chữ công thức · số đếm — ⛔ giá trị ô)*

| Đo | Kết quả | Đếm gì (Đ4) |
|---|---|---|
| `1.2 Ledger 112` hàng 2 (workbook CCR) | `Ngày chứng từ · Số chứng từ · Diễn giải · Đơn vị tiền tệ · PS Nợ · PS Có · Source · Tài khoản` | 8 ô tiêu đề có tên |
| `Bank Transactions` hàng 2 (tệp gốc) | `Transaction date · Description · Currency · Debit · Credit · Reference number · Source · Num · Check trùng` | 9 ô có tên (+ ô `,` thứ 10 ở `KHUON_RA`) |
| `1.2 Ledger 112`!A3 | `FILTER(SORT({'Bank Transactions'!A3:A, F3:F, B3:E, G3:G},1,TRUE), …)` ⇒ ngày ← `Transaction date` · số CT ← `Reference number` · diễn giải/ĐV/Nợ/Có ← B:E · Source ← G | 1 ô công thức |
| `1.2 Ledger 112`!H3 (`Tài khoản`) | `=ARRAYFORMULA(IF(G3:G="", "", REGEXEXTRACT(G3:G, "\|\s*([A-Z0-9]+)_") & ""))` | 1 ô công thức |
| `1.1 Ledger 111` | cùng cột `Tài khoản`; nguồn `Cash Ledger Transactions` | — |
| Hình `Source` (che chữ/số) | `a \| 99999999_aaa aaa_aaaaaaaaa` | 1 hình |
| `Source` ↔ `Tài khoản`, 398 dòng đầu | 398 ô ↔ 398 ô · **13** Source khác nhau ↔ **13** TK khác nhau · **0** Source ứng > 1 TK | ô · giá trị khác nhau |
| `Transaction Mapping L1` G (`Tài khoản`) | A4 = `SORT('Transaction Original'!A3:G)` ⇒ chỉ chép, ⛔ tính lại | — |
| `Mapping Master` hàng 3 | `Bank Sheet · LE · HD · COA1 · COA2 · Need to Allocate to CFA2 · Method to Allocate to CFA2 · Code HR Allocate · LE · No` ⇒ `Bank Sheet` → `LE` (pháp nhân), ⛔ ra Tài khoản | 10 ô có tên |

⇒ **Luật: `Tài khoản` = regex trên `Source`, ⛔ bảng tra.** Orchestrator chốt phương án (a): phép `TRICH` + `mau` ∈ `MAU_TRICH`.
**CHƯA đo** (Sheets quá giờ lần đo): giao `Mapping Master!Bank Sheet` ∩ `Source` — không cần cho luật này.

## B · Đã đổi

| Tệp | Vì sao |
|---|---|
| `fls/nap_csv/ho_so_cot.py` *(MỚI)* | đọc CSV (BOM · phân cách) · tìm hàng tiêu đề (R-ANHXA-01) · hồ sơ cột: kiểu · % rỗng · số khác nhau · tỉ lệ âm · dạng ngày (+ bằng chứng DM/MD) · dạng số · cặp cột bù nhau · cột CẤM chỉ `{vi_tri, ten, cam}` · `van_tay_khuon` |
| `fls/nap_csv/de_xuat_anh_xa.py` *(MỚI)* | `de_xuat` · `de_xuat_heuristic` · `kiem_ban` · `che_o` · `dau_ro` · `dau_ro_dau_ra` · `dung_ncc_that` · `BAT_BUOC` · `TRAN_USD_MOI_TEP = 0.20` |
| `fls/nap_csv/prompt/A1_de_xuat_anh_xa.md` *(MỚI)* | prompt A1 (⛔ trong `skill_ri_thang/` ⇒ checksum agent R0 ⛔ đổi) |
| `tests/nap_csv/test_ho_so_cot.py` *(13 bài)* · `test_de_xuat_anh_xa.py` *(44 bài)* · `test_de_xuat_anh_xa_r1.py` *(12 bài, vòng sửa R1)* · `fixture_goc_b.py` | bài + fixture TỔNG HỢP (mốc tiền 5 giá trị × 3 dạng) |

⛔ KHÔNG sửa: `khuon_anh_xa.py` (bài `test_K1_khong_bi_sua…` canh `git diff` rỗng so với `NEN`) · `skill_ri_thang/` · `tests/nghiem_thu/` · sàn `MONG_PYTEST_*`.

## C · AC

| AC | Kết | Bằng chứng |
|---|---|---|
| **B1** heuristic bank đủ cột bắt buộc | **ĐẠT** | fixture `Bank Transactions` (tiêu đề = `KHUON_RA`, tự sinh vì làn A chưa đưa fixture): phủ **6/6** khoá bank *(Ngày · Số CT · ĐV · PS Nợ · PS Có từ `Debit/Credit`+SD-1 · Tài khoản bằng `TRICH`)*, `thieu == []`; `Source` < 90% khớp mẫu ⇒ `thieu == ["Tài khoản"]` (kết quả, ⛔ nền) |
| **B2** canh tiền chứng minh ĐỎ; dấu rò = 0 | **ĐẠT** | rò = **0** trên 5 fixture (nghìn-phẩy · nghìn-chấm · liền · trong chữ · dấu đơn SD-5 · `;`), mẫu số = 1 lời gọi/fixture; đột biến ĐỎ ở §D |
| **B3** mô hình GIẢ hỏng ⇒ vẫn có đề xuất + lý do có tên | **ĐẠT** | 12 ca hỏng (JSON · `ri` ngoài lược đồ · phép · SD · cột gốc · họ · thiếu `thu_tu` · `do_tin` · mẫu TRICH bịa/tự viết/thiếu · gốc không phải object) + `VuotTran`/`LoiApi`/`CamGoiThat` + USD THẬT 0,31 > 0,20 + ƯỚC ≥ trần ⇒ MÃ LÙI ∈ `MA_LUI`, `ly_do` mang mã |
| **B4** một lượt THẬT, USD nhãn THẬT ≤ 0,20 | **CHƯA chạy THẬT** | phiên ⛔ có `OPENROUTER_API_KEY` (đo `test -n` = thiếu). Bài thay thế: adapter `OpenRouterChat` THẬT ↔ phiên HTTP GIẢ: trần 0,20 · `zdr: true` · slug ghim · nhãn `THẬT` từ `usage.cost` ⇒ `{so_goi:1, usd:0.0121, nguon_usd:"THẬT"}`. **Việc dở:** chủ/orchestrator chạy `de_xuat(bank_tep_tong_hop, …, dung_ncc_that())` một lần có khoá |

## D · Đột biến chứng minh ĐỎ *(phá nguồn → chạy → xem ĐỎ → trả nguyên; `git status` sạch sau mỗi lần)*

| # | Phá | Bài ĐỎ |
|---|---|---|
| M1 | `che_o` kiểu số trả nguyên giá trị | `test_B2_ma_tran_che_o…` · `…bo_canh_dau_ra…` · `test_B4_ncc_that…` (canh VÀO chặn 0 byte ⇒ không còn lời gọi) |
| M2 | `dau_ro` luôn `0` | `test_B2_dau_ro_bat_duoc_o_tap_co_ro` · `test_B2_CHUNG_MINH_DO_bo_buoc_che…` |
| M3 | bỏ luật ≥ 4 chữ số ở đầu ra | `test_B2_chuoi_so_dai_hoac_co_dau_phan_cach…` |
| M4 | bỏ trần USD sau lời gọi | `test_B3_usd_that_vuot_tran_020…` |
| M5 | bỏ kiểm `ri ∈ LUOC_DO` | `test_B3_mo_hinh_tra_hong…[ri_ngoai_luoc_do]` |
| M6/M7 *(trong bài, `monkeypatch`)* | thay `che_o` bằng hàm đồng nhất / `dau_ro_dau_ra` ⇒ 0 | `test_B2_CHUNG_MINH_DO_bo_buoc_che…` (canh VÀO bắt, 0 lời gọi) · `…bo_canh_dau_ra…` (mốc LỌT vào bản ⇒ canh RA là thứ chặn nó) |

## E · Cổng *(cụm 5435)*

| Lệnh | Kết (nguyên văn dòng cuối) |
|---|---|
| `pytest tests/nap_csv` | `246 passed` *(sau gộp A0212 + vòng sửa R1; 13 + 44 + 12 = 69 bài của làn B)* |
| `pytest` toàn bộ | xem mục G |
| `lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 51 tuyen` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (605 file, 3442 bang, 1037 o ngay, 109 ma QD)…` |
| `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 35/35 nut co mat trong CA 2 ban` |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| đường nền `--duong-nen` | **CHƯA chạy** *(không còn ≥ 35 phút khoảng đệm khi chốt BG)* — orchestrator chạy khi gộp |

## F · GIẢ ĐỊNH · chỗ yếu · việc dở

**GIẢ ĐỊNH** *(làm tiếp theo khuyến nghị, chưa có phản hồi)*:
1. `hang_tieu_de` **1-based** *(= `TepDoc.dong_td = h + 1` của R0, = `nhan_khuon`)*. **[SỬA 02/12 theo orchestrator]** `van_tay_khuon` = CHÍNH hàm `fls.nap_csv.nhan_khuon.van_tay_khuon` của làn A *(sha256 64 hex; `ho_so_cot` nhập lại, ⛔ chép công thức)*; bài ghim `de_xuat(…)["van_tay_khuon"] == nhan(…)["van_tay_khuon"]` + `ten_cot_goc` + `hang_tieu_de` trên 3 tệp. Đã gộp `origin/…/A0212` vào nhánh.
1b. **[SỬA 02/12]** `ly_do` = `{tên cột RI: một câu}` + `ly_do["*"]` = lý do chung *(mã lùi · lý do cả bản)*; `do_tin` = `{tên cột RI: số ∈ [0,1]}` — nhãn cao/vừa/thấp ⇒ 0,9/0,6/0,3 *(GIẢ ĐỊNH: thang 0–1, ⛔ 0–100; nhãn chung ở `canh.do_tin_chung`)*. Mô hình trả `ly_do` là chữ ⇒ coi là `{"*": chữ}`; `do_tin` là nhãn ⇒ gán mọi cột RI đã chọn. Khoá `ly_do`/`do_tin` ngoài tên cột RI của họ (ngoại lệ `*` ở `ly_do`) ⇒ `SAI_LUOC_DO`.
2. Bản trả có thêm khoá ngoài K1: `trang_thai` · `thieu` · `canh` · `chi_phi`. Bản chỉ-K1 = lọc `KHOA_BAN`.
3. `thieu = None` ở họ PLT (chưa khai bản khai RI-cần ⇒ KHÔNG ĐO ĐƯỢC, R-DU-06) — ⛔ coi là đủ.
4. `BAT_BUOC` khai trong `de_xuat_anh_xa.py` *(`ri_can.py` của AX11 chưa có)*: bank = `KEY7` trừ `Diễn giải` (= 6) · p100 = `ID PMLine` + `Reference number` · h1000 = `KEY7`. Cần đối chiếu với `ri_can.py` khi AX11 tới.
5. Phép `SO` không có chỗ ghi biến thể `SO-1…3` trong `KHOA_COT` ⇒ bản đề xuất ⛔ mang nó *(chỉ dùng cho `Tổng số tiền thanh toán` của FPS)*.
6. `Source` được dùng cho `TRICH` thì ⛔ vào `bo`; còn lại cột gốc ⛔ ánh xạ ⇒ `bo`.

**Chỗ yếu** *(⛔ che bớt)*:
- **Mâu thuẫn dữ liệu có sẵn:** `BAT_BUOC["h1000"] = KEY7` gồm `Số chứng từ` · `Diễn giải` mà `LUOC_DO["h1000"]` (9 cột) **không** có hai cột ấy ⇒ với luật "`ri` ∈ `LUOC_DO[ho]`" thì `thieu` của H1000 **luôn ≥ 2**. Cần BA/orchestrator chọn: mở rộng `LUOC_DO["h1000"]` hay rút `BAT_BUOC`. Không tự sửa.
- Canh VÀO trừ "số an toàn" do mã chèn *(đếm dòng · vị trí · kỳ)*: nếu giá trị tiền của tệp **trùng đúng** số dòng/vị trí thì ⛔ phân biệt được *(chỉ số ≥ 4 chữ số được xét)*.
- Số tiền ≤ 3 chữ số trong ô CHỮ *(diễn giải)* ⛔ bị che — ngưỡng cố ý ≥ 4 chữ số *(≤ 3 không phân biệt được với chữ thường)*; cột SỐ thì che theo hình dạng với mọi độ dài.
- `che_o` kiểu chữ dùng lại `fls/agent/che.che_noi_dung` *(tên người theo họ Việt phổ biến — lớp ĐEN, có thể lọt tên lạ; `Description` là dữ liệu thật ⇒ chỉ qua OpenRouter ZDR — C9 chủ chốt 30/11)*.
- Heuristic chọn họ theo từ đồng nghĩa, mặc định `bank`; họ `p100`/`plt` mới chỉ khớp tên cột ĐÃ có trong `DONG_NGHIA` *(chưa đo khuôn lạ thật của hai họ này)*.
- Ước USD trước khi gửi dùng cận trên thô *(ký tự/3 · `max_tokens` đầy)* ⇒ có thể chặn oan tệp rất rộng; không phải nhãn THẬT.
- Tên cột trùng *(L1 có 2 cặp)*: `goc` chỉ mang TÊN; vị trí ⛔ khai ở K1 ⇒ chọn theo lần xuất hiện ĐẦU trong heuristic.

**Việc dở / bước kế:** (1) lượt THẬT B4 khi có khoá; (2) đối chiếu `van_tay_khuon` với `nhan_khuon` của làn A khi gộp; (3) nối `de_xuat` vào `lo_repo` (làn C) / `chay_lo_goc --buoc de_xuat` (làn D) — hai làn gọi đúng chữ ký `(noi_dung, ten, ky, ncc)`; (4) đường nền; (5) fixture `Bank Transactions` của làn A thay bản tự sinh `tests/nap_csv/fixture_goc_b.py`.


## G · `pytest` toàn bộ

Lượt chạy `.venv/bin/python -m pytest` (toàn kho, cụm 5435) bắt đầu 01:13 UTC 02/12 **chưa kết thúc** lúc chốt vòng sửa (> 25 phút; tệp `web/` chậm) — dòng KẾT
**CHƯA có**. Lượt đầu bằng `python` hệ thống hỏng ở khâu thu thập (140 lỗi `No module named 'psycopg'` — môi trường, ⛔ mã). Cổng thay thế đã chạy: `tests/nap_csv` = `246 passed`.

## H · Vòng sửa sau R1 *(`KQ-421` @ `6fd6106`; mã sửa @ `25931f2`)*

Mỗi sửa: bài viết ĐỎ trước *(R1-01·02·05·07 ĐỎ thật trước khi sửa: 6 bài đỏ; R1-03·04 xanh ngay vì MÃ đã đúng — bài là bài GHIM, bằng chứng là đột biến cắn)*.

| Mã R1 | Đã làm | Tệp:dòng | Bài | Đột biến → ĐỎ |
|---|---|---|---|---|
| **R1-01** P1 | `BAT_BUOC[ho]` = nguồn ∩ `LUOC_DO[ho]` dẫn xuất bằng mã + dòng nguồn *(H1000 còn 5 cột)* | `de_xuat_anh_xa.py:47-64`, `:87` | `test_R1_01_bat_buoc_la_tap_con…` · `…h1000_la_KEY7_giao_LUOC_DO_va_dem_5` | bỏ phép ∩ ⇒ 3 bài ĐỎ |
| **R1-02** P1 | `kiem_ban` loại `PS Nợ`/`PS Có` khỏi `cot` ⇒ `SAI_LUOC_DO` (R-ANHXA-09) ⇒ lùi heuristic | `:274-275` | `test_R1_02_ps_no_co_trong_cot…[PS Nợ]` · `[PS Có]` | bỏ chặn ⇒ 2 bài ĐỎ |
| **R1-03** P1 | ba bài ghim: (1) tệp có đủ `Source` đi nhánh mô hình, cột CẤM tự vào `bo`; (2) `CHON`/`cot_no` = cột CẤM ⇒ `SAI_LUOC_DO`; (3) ô cột cấm KHÔNG phải email ⛔ vào lời gọi | `:284` · `:559` · `:516` *(mã không đổi)* + `fixture_goc_b.bank_tep_co_cam` | `test_R1_03_cot_cam_tu_vao_bo…` · `…mo_hinh_chon_cot_cam…` · `…o_cot_cam_khong_phai_email…` | **X7 · X8 · X15 nay ĐỎ** *(trước đó SỐNG SÓT)* |
| **R1-04** P1 | bài ghim: tệp toàn số nguyên liền + `che_o` đồng nhất ⇒ 0 lời gọi + R-ANHXA-04; đối chứng che đúng ⇒ rò = 0 | `:451` *(mã không đổi)* + `fixture_goc_b.bank_tep_so_lien` | `test_R1_04_so_tien_nguyen_lien_chan…` · `…che_dung_thi_so_nguyen_lien…` | **X3 nay ĐỎ** |
| **R1-05** P2→làm | `uoc_usd` không biết giá ⇒ `None` ⇒ `VUOT_TRAN`, 0 byte | `:462` · `:~508` | `test_R1_05_slug_ngoai_bang_gia…` | `None → 0.0` ⇒ ĐỎ |
| **R1-07** P2→làm | lớp ký tự gom nhóm MỘT chỗ `_NHOM` thêm `'` · `’` · NBSP · NNBSP cho `che_o`, `tap_ro`, `dau_ro` | `:93-94` | `test_R1_07_dau_nhay_don…` | bỏ dấu nháy ⇒ ĐỎ |
| **R1-08** P2→làm | bỏ `or True` (assert `ket == "KHUON_MOI"`) · bài `5,000`/`5.000` ở đầu ra *(X11 nay ĐỎ)* · bài ngày TRONG chữ *(X14 nay ĐỎ)* · `dang_so == "hon_hop"` | `test_de_xuat_anh_xa.py` · `test_ho_so_cot.py` | các bài kể trên | X11 · X14 ĐỎ |
| **R1-09** P2→làm | số bài `42 → 44 (+12 R1)`; §E trỏ mục G — nay CÓ mục G | BG này | — | — |

Cổng sau sửa: `tests/nap_csv` = `246 passed in 1.47s` · `Contracts: 11 kept, 0 broken.` · `✅ ban khai KHOP SQL that o ca 51 tuyen` · `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp`.
Đột biến: 10/10 ĐỎ *(X3 · X7 · X8 · X11 · X14 · X15 · R1-01 · R1-02 · R1-05 · R1-07)*; mã trả nguyên *(`cmp` với bản trước đột biến)*.

**Backlog P2** *(không làm trong vòng sửa này)*:
- **R1-06** `_chon_ho` ⛔ bao giờ trả `h1000`; tiêu đề L1 · KEY7+ID PMLine · H1000 ra `p100` với `chac = True`; `DONG_NGHIA["h1000"]` là dữ liệu chết. Dạng RI-khớp được `nhan_khuon` xếp `RI_KHOP` nên ít tới `de_xuat` — chưa xác minh. Việc: `chac = False` khi vắng `Reference number` ở `p100`, hoặc nhận `h1000` qua `Budget Code (HDCode)` + `LE`.
- **R1-07 phần còn lại** số ≤ 3 chữ số trong cột bị đoán "chữ" *(dưới 80% ô là số)* hiện nguyên ở mẫu — giới hạn đã khai ở §F.
