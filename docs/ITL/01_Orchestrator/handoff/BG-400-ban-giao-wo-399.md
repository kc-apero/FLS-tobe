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
