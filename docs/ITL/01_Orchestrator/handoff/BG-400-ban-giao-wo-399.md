# BG-400 — bàn giao `WO-399` · ISP v3.2.2 Step 16 · **Q1**: actor = tài khoản đăng nhập `/login` (một tài khoản chung)

| | |
|---|---|
| **Thuộc** | `WO-399` |
| **Phát bởi** | `fls-dev` · 2026-11-30 *(phiên cloud · cụm PG **5436**)* |
| **Nhận** | `fls-test` *(R1 `KQ-401` · R2 cuối `KQ-402`)* |
| **Commit** | nhánh `claude/bold-galileo-zukpaf-isp/Q1` — **mã + bài `71d5a99`** *(nền `454a8e3`)* · BG = ngọn nhánh *(đã đẩy)* |

## Kết luận một dòng
**Q1-1 · Q1-2 · Q1-3 + UI đủ bài, mỗi bài canh chứng minh ĐỎ bằng đột biến (21/21 bị bắt).** `--duong-nen --cong 5436` = **`KẾT: ĐẠT`** (28 = 28 · chạy **5613**/690). ⛔ không chạm kho thật · ⛔ GCP · ⛔ bảng vai/SSO.

## ⭐ Phát hiện đầu bài *(đo trước khi viết — ISP giả định có "lớp phiên → `xu_ly.py`")*
ISP §Step 16 mục 4 viết *"lớp phiên sẵn có (`/login`, BG-364) → `fls/api/xu_ly.py`"*. Đo: **`xu_ly.py` không cần đổi** — cả **16** tuyến ghi *(đếm từ `bang_tuyen.BANG_TUYEN`, `ghi=True`)* đã `actor=yc.actor`, và `yc.actor` ⇐ `sub` của MỘT thẻ cửa phát lúc dựng (`tools/chay_cua.py --actor` ⇐ `FLS_STG_ACTOR`/`--nguoi-ky`). Lớp `/login` nằm ở **cổng** `tools/staging/app/cong_iap.py` và giữ phiên theo **email IAP** — tên tài khoản (`fls-staging-login`) **không tới cửa**. Nên "nối actor" = dựng một **cầu nối cổng → cửa**, không phải sửa handler. *(Giả định — §Giả định G1.)*

## Đã đổi
| Tệp | Vì sao |
|---|---|
| `fls/api/tai_khoan_phien.py` *(mới)* | Hằng `HEADER = X-FLS-Tai-Khoan` · mẫu tên `[A-Za-z0-9._-]{1,64}` **(⛔ `@`)** · `doc_tai_khoan(headers)`: ĐÚNG MỘT giá trị hợp lệ, ⛔ `TheKhongHopLe` nếu thiếu/lặp/sai. Docstring ghi luật ⓐ…ⓓ. |
| `fls/api/cua.py` | `dung_may(..., tai_khoan_phien=False)`. **Bật** ⇒ sau thẻ, trước định tuyến: `actor` = header (thiếu/sai/lặp ⇒ **401**). **Tắt** ⇒ `sub` của thẻ như cũ, và CÓ header ⇒ **400**. Chế độ đọc (`mo_ghi=None`) ⇒ **403 `FLS-CHE-DO-DOC`** (trước: 405 `FLS-METHOD`). `phuc_vu_tep(duong, tai_khoan)` khi bật. |
| `fls/api/bao.py` | `FLS-CHE-DO-DOC → 403`. |
| `fls/web/phuc_vu.py` | `phien.js` nhận tên tài khoản (tham số tuỳ chọn) ⇒ `FLS_PHIEN.actor` = tên tài khoản; `ung_dung.js:61-64` (khung đã có chỗ góc phải) in `kế toán · <tên>` — **⛔ dựng màn mới**. |
| `fls/web/tep/goi_cua.js` | +5 dòng: câu tiếng Việt cho `FLS-CHE-DO-DOC` (bài phủ mã lỗi `tests/web/test_goi_cua_phu_het_ma_loi.py` đòi mọi mã của `bao.py` có câu). ⚠ **tệp của làn FE** — xem G3. |
| `tools/staging/app/cong_iap.py` | `HEADER_TAI_KHOAN`; sau phiên hợp lệ: **GỠ mọi `X-FLS-*` khách gửi**, gắn tên tài khoản của phiên; tên hỏng ⇒ ⛔ gắn (+ dòng stderr). Docstring ⓓ viết lại. |
| `tools/staging/app/dang_nhap.py` | `MAU_TEN_TAI_KHOAN` · `ten_hop_le` · `--bam --ten <email>` ⇒ exit 2 *(`08_dat_dang_nhap.sh` đã ép cùng mẫu ở `--ten`; nay mã cũng ép)*. |
| `tools/chay_cua.py` | `--tai-khoan-phien` (mặc định đọc `FLS_CUA_TAI_KHOAN_PHIEN=1`, ⛔ bật mặc định). |
| `tools/staging/app/vao_cloud_run.sh` | `export FLS_CUA_TAI_KHOAN_PHIEN=1` **chỉ ở đây** *(cửa sau cổng `/login`)*; `vao.sh` ⛔ nhắc tới — đường VM/đường hầm giữ cửa cũ. |
| `tests/api/test_actor_phien.py` *(mới, **19 bài**)* | §1. |
| `tests/api/test_cua_ghi_pg.py` · `test_cua_ghep_pg.py` · `tests/web/test_vong_f01_pg.py` · `test_vong_f02_pg.py` · `tests/staging/test_03_dung_app.py` | **5 bài cũ chỉ đổi mã 405 → 403 `FLS-CHE-DO-DOC`** (tên bài đổi `…_405` → `…_403`; docstring ghi lý do). **Lo gốc giữ nguyên** — *"cửa chỉ đọc ⛔ cho nút ghi nào tới được kho"*; chỉ đổi *cái mã* nói điều ấy theo Q1-2/AP §4.5.4.4. ⛔ không sửa cho xanh: mỗi bài xanh trở lại vì spec đổi, và bài `test_actor_phien.py::test_Q1_2_*` canh cả 16 tuyến. |
| `tools/dung_moi_truong_isp.sh` · `tests/test_dung_moi_truong_isp.py` | Sàn `MONG_PYTEST_TOAN_BO` **5594 → 5613** = thu thập thật (`pytest --collect-only`: *5613 tests collected*) + bài ghim cùng commit; `MONG_PYTEST_WEB` **690** giữ. |
| `docs/ITL/03_Dev/08_CHANGELOG_RELEASE.md` | dòng 30/11. |

## 1 · Kết quả bài *(đánh số — `pytest tests/api/test_actor_phien.py` = **19 passed**)*
**RED trước** *(lưu `…/scratchpad/RED_q1.txt`, 15 bài lúc ấy)*: **`13 failed, 2 passed`**. Lý do đỏ: `TypeError: dung_may() got an unexpected keyword argument 'tai_khoan_phien'` ×9 · `AttributeError: module 'cong_iap' has no attribute 'HEADER_TAI_KHOAN'` ×2 · `ImportError: cannot import name 'tai_khoan_phien'` ×1 · **Q1-2 `[False]` đỏ bằng HÀNH VI** *(mẫu số 16)*: `⛔ 16/16 tuyến ghi ⛔ trả 403 FLS-CHE-DO-DOC ở chế độ doc: [('sua', 405, 'FLS-METHOD'), …, ('ban_ky_ky', 405, 'FLS-METHOD')]` ×1 *(9 + 2 + 1 + 1 = 13; `[True]` đỏ bằng `AttributeError` vì cần hằng của cổng)*. 2 bài xanh sẵn là **bài canh** (#8 AST · #11 chiều ngược) — chứng minh ĐỎ bằng đột biến (§2). 4 bài biên (#16–#19) viết SAU khi xanh, chứng minh ĐỎ bằng đột biến, ⛔ RED-trước *(trung thực)*.

| # | Bài | Q | Đo |
|---|---|---|---|
| 1 | `test_Q1_1_MOI_tuyen_ghi_nhan_actor_la_TEN_TAI_KHOAN_phien_qua_cong_that` | Q1-1 | **16/16** tuyến ghi *(lấy TỪ BẢNG TUYẾN; sàn ≥ 16)* qua cổng THẬT → cửa THẬT: `YeuCau.actor == TaiKhoanGiaQ1`, ⛔ email IAP, ⛔ `sub` thẻ; gồm ký C7/F5 `ky_thang_fx` + C13/F7 `ban_ky_ky` |
| 2 | `…ghi_that_Sua_Bo_Xong_actor_trong_kho_la_TEN_TAI_KHOAN__khong_phai_email_hay_sub` | Q1-1 | ghi THẬT kho TEST: `adjust`+`reverse` ⇒ `fls_adjustment.actor` = `[TaiKhoanGiaQ1, TaiKhoanGiaQ1]` · `done` ⇒ `fls_queue_event.actor` |
| 3 | `…cua_BAT_tai_khoan_phien_thi_THIEU_hay_SAI_header_deu_401_va_0_hang_ghi` | Q1-1 | 10 kiểu thiếu/rỗng/email/`@`/trắng/lạ/xuống dòng/dài/`/`/`'` ⇒ 401 · `GET` cũng 401 · `fls_adjustment` = 0 hàng |
| 4 | `…header_LAP_hai_lan_thi_401` | Q1-1 | header lặp ⇒ 401 |
| 5 | `…cua_KHONG_bat_co_thi_cua_cu_y_nguyen__actor_la_sub_va_header_la_bi_TU_CHOI_400` | Q1-1 | mặc định TẮT: `actor`=`sub`; header ⇒ 400; chỉ cú ghi không header vào sổ |
| 6 | `…header_khach_tu_gui_bi_cong_THAY_bang_ten_phien…` | Q1-1 | khách gửi `X-FLS-Tai-Khoan` 3 kiểu hoa/thường ⇒ actor vẫn là tên phiên *(3/3 hàng)* |
| 7 | `…cong_KHONG_gui_header_khi_ten_tai_khoan_trong_bi_mat_la_email__cua_dong_401` | Q1-3 | bí mật sửa tay thành email ⇒ cửa 401, 0 hàng |
| 8 | `…moi_handler_ghi_chi_nhan_actor_TU_yc_actor__quet_AST_tu_bang_tuyen` | Q1-1 | AST: 16/16 handler truyền `actor=<yc>.actor` ≥ 1 lần, ⛔ `actor=` nào khác |
| 9–10 | `test_Q1_2_che_do_DOC_moi_tuyen_ghi_tra_403_FLS_CHE_DO_DOC[False/True]` | Q1-2 | **16/16** tuyến ghi ⇒ **403** `FLS-CHE-DO-DOC` ở cả hai chế độ cờ |
| 11 | `test_Q1_2_che_do_DOC_KHONG_chan_nham_tuyen_doc…` | Q1-2 | chiều ngược: `GET /gates` 200 · `POST /nap/xem-truoc` (đọc thân, ⛔ ghi) ⇒ ⛔ 403 *(mẫu số ≥ 1)* |
| 12 | `test_Q1_2_che_do_DOC_qua_cong_dang_nhap_van_403_va_0_hang_ghi` | Q1-2 | qua chuỗi thật |
| 13 | `test_Q1_3_hang_MOI_qua_chuoi_phien_KHONG_mang_email_hay_dau_a_cong` | Q1-3 | 3 cú ghi ⇒ `(3, 0)` = *mẫu số 3 (⛔ rỗng) · hàng có `@` 0*; ⛔ bằng email IAP |
| 14 | `test_Q1_3_tai_khoan_hop_le_MOT_mau_o_ca_hai_dau…` | Q1-3 | **hai nguồn** (`Đ2`): mẫu cổng ↔ cửa · tên header cổng ↔ cửa · 9 tên mẫu hai phía · `dang_nhap.py --bam --ten <email>` exit 2 |
| 15 | `test_UI_phien_js_qua_cong_hien_TEN_TAI_KHOAN…` | UI | `phien.js` sau đăng nhập: `actor == TaiKhoanGiaQ1`, ⛔ email IAP, ⛔ tên thẻ chung |
| 16 | `test_Q1_1_cong_gan_DUNG_ten_phien_va_KHONG_gan_gi_khi_ten_la_email__soi_o_phia_cua_GIA` | Q1-1/3 | cửa GIẢ ghi header: tên hợp lệ ⇒ `[TaiKhoanGiaQ1]` *(đối chứng dương)*; tên email ⇒ `[]`; email IAP ⛔ rò |
| 17–18 | `test_Q1_1_chay_cua_CLI_bat_tai_khoan_phien_CHI_khi_biet_FLS_CUA_TAI_KHOAN_PHIEN_1[…]` | Q1-1 | TIẾN TRÌNH `chay_cua.py` thật: không biến ⇒ `(200, 400)`; `=1` ⇒ `(401, 200)` |
| 19 | `test_Q1_1_script_Cloud_Run_BAT_biến_TRUOC_khi_goi_vao_sh_con_vao_sh_KHONG_bat` | Q1-1 | `export` đúng MỘT lần trước dòng gọi `vao.sh`; `vao.sh` ⛔ nhắc biến |

## 2 · Đột biến *(Đ5 — phá, chạy, xem cắn, trả nguyên; `git status` y hệt trước/sau)* — **21/21 bị bắt**
| Đột biến | Bài ĐỎ |
|---|---|
| M01 cổng gắn **email IAP** thay tên | 7 |
| M02 cửa kiểm header nhưng `actor` vẫn = `sub` | 3 |
| M03 chế độ doc trả lại 405 `FLS-METHOD` | 3 |
| M03b mã `FLS-CHE-DO-DOC` map về 405 | 3 |
| M03c 403 chặn nhầm cả `POST` đọc-thân | 1 *(#11)* |
| M04 mẫu tên của cửa nhận `@` *(một mình)* | 2 |
| M04b cổng gắn email **và** cửa nhận `@` ⇒ email vào `fls_adjustment.actor` | **8** *(gồm #13 — bài dữ liệu Q1-3)* |
| M05 cổng ⛔ gỡ `X-FLS-*` khách | 2 |
| M06 cửa bật mà thiếu/sai header ⇒ rơi về `sub` | 4 |
| M07 handler `ky_ban` tự gõ `actor="may@fls"` *(ống ghi ở #1 KHÔNG thấy — AST #8 thấy)* | 1 |
| M08 cửa tắt mà có header ⇒ im lặng bỏ qua | 2 |
| M09 cửa chấp nhận header lặp | 1 |
| M10 / M10b `phien.js` ⛔ nhận tên / cửa ⛔ truyền tên | 1 / 1 |
| M11 cổng ⛔ lọc tên email trước khi gắn *(cửa thật vẫn chặn — bài soi ở phía cửa GIẢ bắt)* | 1 |
| M12 `dang_nhap.py --bam` nhận email | 1 |
| M13 mẫu tên cổng lệch cửa *(`{1,63}`)* | 1 |
| M14 tên header cổng lệch cửa | 11 |
| M15 `vao_cloud_run.sh` ⛔ bật biến | 1 |
| M16 `chay_cua.py` ⛔ đọc biến · M17 ⛔ truyền cờ | 1 / 1 |

## 3 · Cổng *(kết quả nguyên văn — cụm 5436)*
| Lệnh | Kết quả |
|---|---|
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5436` *(MỘT lần, một mình, trên commit `71d5a99`)* | **`KẾT: ĐẠT`** — `12 failed, 5585 passed, 2 xfailed, 14 errors in 1973.55s (0:32:53)` ⇒ `[ĐẠT] … tập đỏ + XFAIL = đường nền: 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5613 bài (mong ≥ 5613) · skipped 0 · deselected 0` · `tests/web`: `3 failed, 687 passed in 210.37s` ⇒ `[ĐẠT] … 3 = 3 node id (thêm 0 · bớt 0) · chạy 690 bài (mong ≥ 690) · skipped 0 · deselected 0` |
| `pytest --collect-only` | **5613** tests collected · `tests/web` **690** |
| `pytest tests/api tests/web tests/staging` *(trước khi đổi 2 bài còn sót — lượt dò vùng ảnh hưởng)* | `8 failed, 1524 passed, 11 errors`: 6 + 11 là tập đỏ nền; **2 đỏ MỚI** (`test_cua_ghep_pg::…_405` · `test_03_dung_app::…_405_ghi`) do Q1-2 ⇒ đã đổi như 3 bài kia; sau đó cả hai xanh |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (568 file, 3272 bang, 1015 o ngay, 107 ma QD), khong chi 'khong thay loi'` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 49 tuyen` *(⛔ thêm tuyến)* |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 35/35 nut co mat trong CA 2 ban` |
| `python -m fls.db.pg_migrate` | `khong co gi de ap` · `pg_verify: khop` *(⛔ chạm schema)* |
| `python docs/ITL/_tools/khop_owner.py --kiem` | ⛔ **ĐỎ CÓ SẴN** — `A1` · `B1` · `C6 ⛔ DOI TRANG THAI: mong KHOP, do duoc LECH` *(y hệt `BG-364`: kho cục bộ rỗng; WO ⛔ chạm tài liệu audit)* |
| `python tools/kiem_so_song.py` | ⛔ **ĐỎ CÓ SẴN** — `FileNotFoundError: …/.venv/Scripts/lint-imports.exe` *(đường Windows gắn cứng — y hệt `BG-364`)* |
| `docker compose down` | ⛔ ⛔ chạy |

## 4 · Bằng chứng từng AC
| AC | Bằng chứng |
|---|---|
| **Q1-1** | bài #1–#8 · #16–#19. Chuỗi: IAP JWT *(giả, ES256)* → cổng `cong_iap.py` THẬT *(tiến trình riêng + Secret Manager giả)* → `/login` bằng tên giả `TaiKhoanGiaQ1` → cửa THẬT + kho TEST. Ba nguồn ứng viên `actor` là chuỗi KHÁC NHAU *(tên tài khoản · email IAP `nguoi.iap.gia@vi-du.invalid` · `sub` thẻ `the-chung-lucdung-gia`)* ⇒ bài phân biệt được. ⛔ ghim tên thật. |
| **Q1-2** | #9–#12: số tuyến ghi lấy từ bảng tuyến = **16** *(sàn `≥ 16`: thêm tuyến ⇒ bài tự phủ, bớt ⇒ ĐỎ)* ⇒ 16/16 `403`; chiều ngược #11 *(mẫu số ≥ 1)*. |
| **Q1-3** | #13 *(`(3, 0)`)* · #14 · #7 · #3 · #16 · M04b. **Hàng CŨ:** chỉ-THÊM, ⛔ sửa. Đếm (`SELECT count(*), count(*) FILTER (WHERE actor ~ '@') FROM fls_adjustment`) trên kho scratch cụm 5436 = **`(0, 0)`** — *tập rỗng = KẾT QUẢ, ⛔ nền (`Đ3`): **số hàng cũ mang email trên SỔ THẬT: ⛔ ĐO ĐƯỢC ở container**. Lệnh cho nơi có sổ thật (chỉ đọc): `SELECT actor, count(*) FROM fls_adjustment WHERE actor ~ '@' GROUP BY 1 ORDER BY 2 DESC;` — ⚠ `may@fls` (**4.424** `may_goi_y` — `danh_muc_actor.py`) là actor MÁY, ⛔ phải email người; người = `ACTOR_MAY` trừ đi.* |
| **UI** | #15. Khung `ung_dung.js:61-64` đã có chỗ ⇒ ⛔ màn mới. F04 hiện tên; **F10 chưa có** (bước sau). |
| **Cổng** | §3 · đột biến §2 · sàn = thu thập thật cùng commit. |

## 5 · Giả định *(spec mơ hồ ⇒ phương án hẹp nhất — chọn rồi, ⛔ chờ)*
- **G1 — cầu nối cổng→cửa bằng header `X-FLS-Tai-Khoan`, cửa BẬT được, mặc định TẮT.** Hai phương án đã loại: *(a)* cổng phát thẻ theo phiên — cổng ⛔ giữ khoá ký, luật BG-364 *"cổng ⛔ phát thẻ"*; *(b)* `vao.sh` đọc tên từ bí mật rồi `--actor` — tên đổi ở `08` thì `actor` cũ còn tới khi dựng lại service, và ⛔ gắn với PHIÊN. Cái giá của chọn: cửa tin một header từ **loopback** — hàng rào = cổng gỡ `X-FLS-*` của khách + cửa chỉ nghe `127.0.0.1` + cờ ⛔ bật ở đường VM. *Khuyến nghị: giữ.*
- **G2 — 405 → 403 là đổi hợp đồng** *(AP §4.5.4.4 bảng lỗi: "403 chế độ đọc")*: mã `FLS-CHE-DO-DOC` mới; `FLS-METHOD` vẫn 405 cho `PUT`/`DELETE`/`PATCH` và `POST` vào tuyến chỉ-GET *(6 tệp `test_isp_config_{alr,drv,fx,hd,per,ven}` + `test_cua_pg` vẫn xanh, ⛔ sửa)*.
- **G3 — chạm 1 tệp FE (`goi_cua.js`, +5 dòng)** vì bài phủ mã lỗi web buộc; ⛔ đổi chữ nào khác của FE.

## 6 · Giới hạn · Dev tự thấy còn yếu
- **C7/C13 ghi THẬT qua chuỗi chưa có**: #1 dùng ống ghi lại `actor` ở 16 tuyến *(đường nối cổng→cửa→handler)*, #8 AST *(handler dùng `yc.actor`)*, #2 ghi thật `adjust`/`reverse`/`done`; `ky_thang_fx`/`ban_ky_ky` ghi thật đã có bài riêng ở `tests/cau_hinh/` nhưng ⛔ qua cổng. *Khuyến nghị R1:* ép một đột biến `actor` ở `chc.ky_fx`/`chc.ky_ban` để xem bài nào bắt.
- **Chỉ đúng cho chuỗi Cloud Run + `/login`.** Đường VM/đường hầm SSH (`vao.sh` thẳng) **không** có tài khoản phiên ⇒ `actor` vẫn là `FLS_STG_ACTOR`. Cố ý *(§G1)*.
- **`07_link_web.sh --che-do ghi` vẫn đòi `--nguoi-ky`** *(⛔ đổi — ngoài WO)*; ở chuỗi mới tên ấy chỉ còn là `sub` của thẻ chung, ⛔ phải `actor`. → câu hỏi Q-1 bên dưới.
- **Một tài khoản chung ⇒ ⛔ biết AI** *(C4 — chấp nhận)*; SSO + vai ⛔ làm.
- **Chữ "405" còn ở nơi KHÔNG thuộc làn BE** — ledger dưới.
- 4 bài biên (#16–#19) ⛔ RED-trước (đột biến thay thế).
- ⛔ đo ở GCP: giả định "IAP chuyển nguyên header `X-FLS-*` khách gửi tới container" ⛔ cần đúng — nếu IAP/Cloud Run **xoá** chúng thì cổng vẫn gắn của mình *(cổng GỠ rồi gắn)* ⇒ ⛔ ảnh hưởng.

### Sổ phát hiện của Dev *(10 cột — `SO_PHAT_HIEN_ISP-3.1.md`; chờ reviewer xác nhận/gộp)*
| Mã | Bước | Vòng | Lớp | Mức | Tệp:dòng | Mô tả | Khuyến nghị | Luật phòng tái phạm | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| `Q1-D-01` | Q1 | dev | B2 | GHI NHẬN | `fls/web/tep/man_f01.js:42` · `man_f01_lenh.js:65,79-84` · `tests/web/test_wo045_luot_moi_nhat_cua_that.py:44` | Tooltip nút ghi ở chế độ chỉ đọc vẫn nói *"Mọi thao tác ghi bị trả 405"*, cửa nay trả **403**. Bài web ghim nguyên văn câu (`CAU_405`) và mã dặn *"⛔ Đổi câu 405"* ⇒ làn BE ⛔ đổi. Đếm: `grep -rn "405" fls/web/tep/*.js` = 5 dòng ở nền *(6 sau Q1: +1 chú thích của `goi_cua.js`)*. | Làn FE đổi chữ + `CAU_405` cùng commit. | `Đ2` *(mã trong chú thích ↔ mã của cửa: hai nguồn)* | MỞ |
| `Q1-D-02` | Q1 | dev | A2 | GHI NHẬN | `docs/ITL/04_Test/UAT_STAGING_E2E.md:24,77` *(U13)* · `docs/ITL/02_BA/07_API_CONTRACT.md:881` | UAT U13 *"nút ghi trả 405"* và dòng `FLS-METHOD` của BA-07 *("mọi `POST` về đây")* lệch Q1-2; chưa có dòng `FLS-CHE-DO-DOC`. Tệp thuộc `fls-test`/`fls-ba` (⛔ Dev sửa tay). | `fls-ba` thêm `FLS-CHE-DO-DOC` 403 vào BA-07 §5; `fls-test` sửa U13. | `Đ2` | MỞ |
| `Q1-D-03` | Q1 | dev | B1 | GHI NHẬN | `tests/api/test_actor_phien.py` *(#1)* | Ký C7/C13 chưa ghi THẬT qua cổng — xem §6. | R1 chạy đột biến `actor` ở `chc.ky_fx`/`chc.ky_ban`. | `Đ5` | MỞ |
| `Q1-D-04` | Q1 | dev | A2 | GHI NHẬN | `tools/staging/07_link_web.sh` *(`--nguoi-ky`)* · `tools/staging/app/vao.sh:37-39` | `--che-do ghi` vẫn đòi `--nguoi-ky` dù `actor` không còn lấy từ đó ở chuỗi `/login` ⇒ người chạy có thể tưởng chữ ký mang tên ấy. | Câu hỏi Q-1. | `Đ4` *(một con số/tên phải nói nó đếm gì)* | MỞ |

## 7 · Cách chạy để xem *(chạm UI — chỉ đọc, cụm riêng)*
`PG_DSN=… FLS_JWT_SECRET=<≥32 ký tự> python tools/chay_cua.py --cho-web --tai-khoan-phien --cong 8088` rồi
`curl -s -H "Authorization: Bearer $(python tools/chay_cua.py --the-tam 60)" -H 'X-FLS-Tai-Khoan: TaiKhoanGia' http://127.0.0.1:8088/phien.js` ⇒ `"actor": "TaiKhoanGia"`; bỏ `-H 'X-FLS-Tai-Khoan…'` ở `GET /api/fls/v1/gates` ⇒ 401. *(Chạy trước cổng `/login` thật cần GCP — ⛔ trong phạm vi.)*

## 8 · Kho thật
`KHONG_CHAM`. Bài ghi kho **TEST** `fls_test` (PG thật, ⛔ mock). Cụm 5436 = cụm riêng của phiên; ⛔ 5433.

## 9 · Câu hỏi cho orchestrator
- **Q-1** *(khuyến nghị: làn sau)* `07_link_web.sh --nguoi-ky` còn đòi ở chế độ `ghi` — bỏ yêu cầu khi chuỗi `/login` bật, hay giữ làm `sub` của thẻ chung? Dev đề xuất **bỏ** ở bước K1/R2 (sửa 07 + bài `test_07`), ⛔ trong WO này.
- **Q-2** gộp: `goi_cua.js` (FE lane) + `tools/dung_moi_truong_isp.sh`/`tests/test_dung_moi_truong_isp.py` (sàn — ba làn kia cũng nâng) sẽ **xung đột**; theo luật 17/11 đặt sàn = thu thập thật của cây gộp.

---

## Vòng sửa sau R1 (`KQ-401`) — *chỉ THÊM; các mục trên giữ nguyên*

| | |
|---|---|
| **Phát bởi** | `fls-dev` · 2026-11-30 *(cùng cụm PG **5436**)* |
| **Nền** | `535be90` *(R1: `KQ-401` + sổ `SO_PHAT_HIEN_ISP-3.2_Q1.md`)* → gộp `origin/claude/bold-galileo-zukpaf` @ `dbe672d` *(có `isp/THANG`)* = **`78b7a29`** *(xung đột đúng **2 tệp sàn** — `tools/dung_moi_truong_isp.sh` · `tests/test_dung_moi_truong_isp.py`; giữ CẢ HAI nhật ký, sàn = thu thập thật)* → mã vòng sửa **`8b03fb7`** |
| **Kết luận** | **4 bắt buộc đóng** *(`-01` CHẶN · `-02` · `-03` · `-08`)* + **`-04` · `-05` · `-07`** sửa luôn; backlog có lý do: `-06` *(quyết định orchestrator/BA)* · `-09` *(cần sổ thật)* + `Q1-D-01/02/04` *(làn/tệp khác)*. **Mỗi bài canh mới ĐỎ trước bản sửa** *(hoặc, khi mã hôm nay đã đúng, chứng minh ĐỎ bằng đột biến — ghi rõ từng mục)*. `--duong-nen --cong 5436` = **`KẾT: ĐẠT`**. |

### Từng phát hiện *(phát hiện · thay đổi · bài · đột biến ĐỎ)*
| Mã | Thay đổi | Bài *(`tests/api/test_actor_phien.py`)* | RED-trước | Đột biến ⇒ ĐỎ |
|---|---|---|---|---|
| **`Q1-R1-01` CHẶN** | `fls/api/cua.py`: `kiem_tai_khoan_phien(dia_chi)` *(cùng `LOOPBACK` với `kiem_phuc_vu_tep`)* gọi ở ĐẦU `dung_may` khi `tai_khoan_phien`; lời lỗi nêu `tai_khoan_phien` + địa chỉ. `""` (mọi giao diện) · `::` · `LOCALHOST` cũng NO. **Không đổi `chay_cua.py`**: cờ CLI lẫn `FLS_CUA_TAI_KHOAN_PHIEN=1` (đường Cloud Run) đều đi qua `dung_may` ⇒ cùng một cổng chặn | **11 bài** `test_Q1_R1_01_*`: NO × 6 địa chỉ *(`0.0.0.0` · `192.0.2.7` · `10.1.2.3` · `""` · `::` · `LOCALHOST`)* · dựng được × 2 *(`127.0.0.1` · `localhost` — chiều ngược)* · `kiem_tai_khoan_phien` nhận `::1` + từ chối 4 địa chỉ lạ *(mẫu số: `::1` ∈ `LOOPBACK`)* · CLI × 2 *(cờ · biến môi trường)* `--dia-chi 0.0.0.0` ⇒ thoát ≠ 0, lời lỗi có `tai_khoan_phien` | **9 đỏ**: `Failed: DID NOT RAISE RuntimeError` ×3 · `OSError: [Errno 99] Cannot assign requested address` ×2 · `socket.gaierror` ×1 · `AttributeError … no attribute 'kiem_tai_khoan_phien'` ×1 · `⛔ cửa vẫn CHẠY khi bật tai_khoan_phien trên 0.0.0.0 (không thoát sau 60 s)` ×2 | **N01** bỏ dòng gọi ở `dung_may` ⇒ **8** · **N01b** hàm luôn cho qua ⇒ **9** · **N01c** so khớp không phân biệt hoa thường ⇒ **1** *(`LOCALHOST`)* |
| **`Q1-R1-02`** | Chỉ bài *(mã hôm nay đã đúng — R1 đo 64/64)* | `test_Q1_R1_02_che_do_DOC_403_TRUOC_khi_doc_than__16_tuyen_x_moi_kieu_than_xau[…]` ×4: không thân · JSON hỏng `{x` · `text/plain` · 70.000 byte > 64 KB ⇒ **16 tuyến × 4 = 64 ca** đều 403 `FLS-CHE-DO-DOC`; `_goi_tho` thử lại ≤ 3 lần **chỉ** khi nối bị ngắt *(cửa 403 rồi đóng khi thân chưa đọc ⇒ RST có thể tới trước câu trả lời)* | ⛔ đỏ trước *(xanh sẵn — đúng chiều: bài canh hành vi ĐÃ CÓ)* | **M1 trung thành của R1** *(chuyển `_doc_than()` lên trước kiểm chế độ đọc, vẫn đọc thân đúng MỘT lần)* ⇒ **đúng 4 đỏ · 52 xanh** *(chỉ 4 bài mới)*; **N02** *(đọc thân hai lần)* ⇒ 10 |
| **`Q1-R1-03`** | `tools/staging/app/cong_iap.py`: ① GỠ **mọi** header có `_` trong tên *(ngoài tiền tố `x-fls-`)*; ② giá trị header mang `\r`/`\n` *(gập dòng, obs-fold)* ⇒ **400** `FLS-HEADER-GAP-DONG` TRƯỚC mọi chuyển tiếp *(RFC 7230 §3.2.4)* | `test_Q1_R1_03_cong_GO_moi_cach_viet_header…` ×**13** biến thể *(chuẩn · thường · HOA · lặp · cách/tab trước `:` · `X-FLS-Actor`/`Nguoi-Ky` · `Connection: close, X-FLS-Tai-Khoan` · gạch dưới ×3 · obs-fold cách/tab)*, byte THÔ qua cổng THẬT → cửa GIẢ ghi **mọi cặp** header: đúng **MỘT** header tên-chuẩn-hoá `x-fls-tai-khoan` = tên phiên, **không** tên chứa `fls` nào khác, **không** giá trị chứa `\r`/`\n`/tên giả; obs-fold ⇒ 400 + cửa nhận **0** yêu cầu. Đối chứng dương: `chuan` vẫn tới | **5 đỏ** *(gạch dưới ×3 · obs-fold ×2)*; 8 biến thể còn lại xanh sẵn *(khớp R1: 8/8 sạch)* | **N03a** bỏ lọc gạch dưới ⇒ **3** · **N03b** bỏ từ chối obs-fold ⇒ **2** *(+ M05 vòng 1: bỏ lọc `x-fls-` ⇒ 2)* |
| **`Q1-R1-04`** | Chỉ bài | `test_Q1_R1_04_phien_js_KHONG_in_ten_sai_mau__…` ×6 *(`<img src=x onerror=1>` · `a"b` · `a b` · email · 65 ký tự · `</script><script>…`)*: ⛔ chuỗi ấy trong `phien.js` | đỏ ×6 *(vì `-05`: còn `actor` dựng; phần "⛔ phản chiếu" xanh sẵn)* | **N04** nhánh tệp tĩnh đưa header THÔ ⇒ **6** |
| **`Q1-R1-05`** | `fls/web/phuc_vu.py`: sentinel `KHONG_PHIEN` — cửa TẮT ⇒ `actor` dựng như cũ; tên hợp lệ ⇒ tên ấy; cửa BẬT mà **không có header hợp lệ ⇒ BỎ `actor`** ⇒ khung in `⛔ chưa biết ai đang làm` *(`ung_dung.js:63`)* | `test_Q1_R1_05_phien_js_cua_BAT_ma_THIEU_header…` *(3 trạng thái)* | đỏ: `AssertionError: {… 'actor': 'the-chung-lucdung-gia' …}` | **N05** ⇒ **7** *(6 của `-04` + 1)* |
| **`Q1-R1-07`** | Chỉ bài | `test_Q1_R1_07_GET_qua_chuoi_phien_200__…`: `GET /gates` · `GET /ledger?limit=1` qua cổng ⇒ 200; cùng cửa không qua cổng ⇒ 401 | xanh sẵn *(mã đúng; R1 đã tự chứng M5 sống)* | **N07** *(= M5 của R1: cổng chỉ gắn header khi ⛔ GET)* ⇒ **2** *(+ bài UI #15)* |
| **`Q1-R1-08`** | `tai_khoan_phien.py:5` → *"ví dụ `TaiKhoanGia`"*; `test_actor_phien.py` ca dương `HondurasGesha` → `TaiKhoanGia` | `test_Q1_R1_08_ma_va_bai_Q1_KHONG_ghim_ten_that…` *(dựng tên từ HAI mảnh để chính bài ⛔ chứa nó; mẫu số = 2 tệp, `is_file()`)* | đỏ: `⛔ tên thật ghim ở: ['tai_khoan_phien.py', 'test_actor_phien.py']` | **N08** thêm lại tên vào docstring ⇒ **1** |

**`Đ1` — đếm kèm phủ định *(`git grep -l`, hai nơi `docs/` lẫn `fls/`+`tools/`+`tests/`)*:** tệp chứa tên thật: nền `454a8e3` = **25** · `f52b654` = **27** *(R1 đo)* · ngọn `8b03fb7` = **27**. Chênh `+2` ở ngọn so nền **không còn là mã/bài của Q1** mà là `KQ-401-kiem-q1-r1.md` + `SO_PHAT_HIEN_ISP-3.2_Q1.md` *(reviewer trích lại phát hiện)* — `fls/api/tai_khoan_phien.py` · `tests/api/test_actor_phien.py` = **0** *(mã+bài Q1 do Dev thêm: 2 → 0)*.

### Còn lại *(backlog có lý do — ⛔ sửa ở vòng này)*
| Mã | Vì sao ⛔ sửa ở đây | Việc kế |
|---|---|---|
| `Q1-R1-06` | AC Q1-3 viết chung *"mọi tuyến"*; phương án *(b)* "cửa NO khi `sub` có `@` ⛔ thuộc `ACTOR_MAY`" sẽ phá `ACTOR_CHAY_CUA = thu@apero.vn` *(mặc định `chay_cua.py`, thuộc `ACTOR_MAY`)* và đường kiểm thử của chủ ⇒ **quyết định của orchestrator/BA**. Dev nghiêng **(a)**: ghi phạm vi *"chuỗi `/login` ⇒ 100% hàng MỚI; đường VM ⇒ 0%"* vào AC/AP §4.5.4.4 | orchestrator → `fls-ba` |
| `Q1-R1-09` | Số hàng cũ mang email trên SỔ THẬT ⛔ đo được ở container *(kho scratch `(0, 0)`, mẫu số 0)* | máy có sổ thật chạy lệnh ở §4 *(chỉ đọc)* |
| `Q1-D-01` | Chữ "405" ở tooltip FE bị bài web ghim nguyên văn (`CAU_405`) — tệp làn FE | làn FE |
| `Q1-D-02` | `07_API_CONTRACT.md` *(BA)* · `UAT_STAGING_E2E.md` *(fls-test)* — ⛔ Dev sửa tay | `fls-ba` · `fls-test` |
| `Q1-D-04` | `07_link_web.sh --nguoi-ky` — ngoài WO | WO K1/R2 *(đồng ý R1)* |
| `Q1-D-03` | **R1 đã ĐÓNG** | — |

### Sổ phát hiện *(10 cột — trạng thái cập nhật sau vòng sửa; sổ gốc `SO_PHAT_HIEN_ISP-3.2_Q1.md` là của `fls-test`, ⛔ Dev sửa)*
| Mã | Bước | Vòng | Lớp | Mức | Tệp:dòng | Mô tả | Khuyến nghị | Luật phòng tái phạm | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| `Q1-R1-01` | Q1 | R1 | B1 | CHẶN | `fls/api/cua.py` *(`kiem_tai_khoan_phien` · `dung_may`)* | Cửa bật `tai_khoan_phien` + nghe ngoài loopback ⇒ ai có thẻ tự khai `actor` | NO trong mã | `Đ5` | **ĐÃ SỬA ở `8b03fb7`** — 11 bài; đột biến N01/N01b/N01c ĐỎ |
| `Q1-R1-02` | Q1 | R1 | B1 | NÊN SỬA | `tests/api/test_actor_phien.py` `test_Q1_R1_02_*` | Bài Q1-2 ⛔ ghim "403 trước đọc thân" | 16 × 4 kiểu thân xấu | `Đ5` | **ĐÃ SỬA ở `8b03fb7`** — M1 trung thành ⇒ 4 ĐỎ |
| `Q1-R1-03` | Q1 | R1 | B1 | GHI NHẬN *(nâng bắt buộc theo orchestrator)* | `tools/staging/app/cong_iap.py` | Cổng chuyển header gạch dưới + obs-fold | gỡ `_`, 400 obs-fold | `Đ1` | **ĐÃ SỬA ở `8b03fb7`** — 13 biến thể; N03a/N03b ĐỎ |
| `Q1-R1-04` | Q1 | R1 | B1 | GHI NHẬN | `fls/api/cua.py` *(nhánh tệp tĩnh)* | Đường HIỂN THỊ tên ⛔ bài ca xấu | bài ×6 | — | **ĐÃ SỬA ở `8b03fb7`** — N04 ĐỎ |
| `Q1-R1-05` | Q1 | R1 | A2 | GHI NHẬN | `fls/web/phuc_vu.py` | Thiếu header ⇒ khung in tên dựng (có thể email) | bỏ `actor` | `Đ4` | **ĐÃ SỬA ở `8b03fb7`** — N05 ĐỎ |
| `Q1-R1-06` | Q1 | R1 | B1 | GHI NHẬN | `vao.sh:39` · `chay_cua.py:148` | Q1-3 chỉ phủ chuỗi `/login` | orchestrator quyết *(a)* phạm vi vào AC/AP | `Đ4` | **BACKLOG** — quyết định orchestrator/BA |
| `Q1-R1-07` | Q1 | R1 | B1 | GHI NHẬN | `tests/api/test_actor_phien.py` | 19 bài ⛔ phủ `GET` qua chuỗi | thêm bài | — | **ĐÃ SỬA ở `8b03fb7`** — N07 ĐỎ |
| `Q1-R1-08` | Q1 | R1 | A1 | GHI NHẬN | `tai_khoan_phien.py:5` · `test_actor_phien.py:388` | Ghim tên thật | tên giả | `Đ1` | **ĐÃ SỬA ở `8b03fb7`** — N08 ĐỎ; 2 → 0 chỗ mã/bài |
| `Q1-R1-09` | Q1 | R1 | B1 | GHI NHẬN | `BG-400` §4 | Số hàng cũ có email ⛔ đo được | máy có sổ thật | `Đ3` | **MỞ** — chờ máy có sổ thật |
| `Q1-D-01` | Q1 | dev→R1 | A1 | GHI NHẬN | `man_f01*.js` · `test_wo045…:44` | Tooltip FE nói 405 | làn FE | `Đ2` | **BACKLOG** — làn FE |
| `Q1-D-02` | Q1 | dev→R1 | B1 | GHI NHẬN | `UAT_STAGING_E2E.md` · `07_API_CONTRACT.md:881` | UAT/BA-07 còn 405 | `fls-ba`/`fls-test` | `Đ2` | **BACKLOG** — tệp không phải của Dev |
| `Q1-D-03` | Q1 | dev→R1 | B1 | GHI NHẬN | `test_actor_phien.py` #1 | Ký C7/C13 chưa ghi thật qua cổng | — | `Đ5` | **ĐÓNG** *(R1)* |
| `Q1-D-04` | Q1 | dev→R1 | B1 | GHI NHẬN | `07_link_web.sh:65` | `--nguoi-ky` còn đòi | WO K1/R2 | `Đ4` | **BACKLOG** — ngoài WO |

### Cổng sau vòng sửa *(kết quả nguyên văn — cụm 5436, trên `8b03fb7`)*
| Lệnh | Kết quả |
|---|---|
| `pytest tests/api/test_actor_phien.py` | **56 passed** *(19 cũ + 37 mới)* |
| `pytest --collect-only` · `tests/web` | **5703** · **690** *(= `MONG_PYTEST_TOAN_BO` · `MONG_PYTEST_WEB`; 5666 gộp `isp/THANG` + 37)* |
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5436` *(MỘT lần, một mình)* | **`KẾT: ĐẠT`** — `12 failed, 5675 passed, 2 xfailed, 14 errors in 2070.72s (0:34:30)` ⇒ `[ĐẠT] … 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5703 bài (mong ≥ 5703) · skipped 0 · deselected 0` · `tests/web`: `3 failed, 687 passed in 210.92s` ⇒ `[ĐẠT] … 3 = 3 node id (thêm 0 · bớt 0) · chạy 690 bài (mong ≥ 690) · skipped 0 · deselected 0` |
| `lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (576 file, 3312 bang, 1018 o ngay, 107 ma QD), khong chi 'khong thay loi'` |
| `soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 49 tuyen` |
| `quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 35/35 nut co mat trong CA 2 ban` |
| `pytest tests/staging/test_cong_iap.py tests/staging/test_03_dung_app.py tests/web/test_phuc_vu.py tests/api/test_cua_pg.py tests/api/test_the.py` *(lượt dò sau khi sửa cổng/cửa)* | `161 passed in 81.62s` |

⚠ *Giữa chừng cụm PG 5436 tắt* (`Connection refused`; container khởi động lại) — lượt RED đầu bị loại, bật lại bằng `tools/dung_moi_truong_isp.sh --cong 5436` *(postmaster mới)* rồi chạy RED lại; ⛔ ảnh hưởng kết quả đã ghi.
