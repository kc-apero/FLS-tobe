# KQ-401 — R1 `Q1` *(`WO-399` · `BG-400`: `actor` = tên tài khoản `/login` — một tài khoản chung · ISP v3.2.2 Step 16)*

| | |
|---|---|
| **Thuộc** | `BG-400` · `WO-399` |
| **Phán quyết** | **`TRƯỢT`** — **1 CHẶN · 1 NÊN SỬA · 7 GHI NHẬN mới** *(`Q1-R1-01…09`; `-01` CHẶN theo orchestrator 30/11, `-02` NÊN SỬA)* + 4 GHI NHẬN của Dev `Q1-D-01…04` *(3 xác nhận · 1 đóng)* — sổ `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.2_Q1.md` v0.1 |
| **Kiểm bởi** | `fls-test` *(phiên cloud · cụm PG **5436**)* · 2026-11-30 |
| **Kiểm ở** | `isp/Q1` @ `f52b654` *(mã `71d5a99`, nền `454a8e3`)* · đột biến trên bản sao `git archive` *(`diff -r` sau khi trả nguyên = 0 khác biệt)* |
| **Chạm** | `KHONG_CHAM` — ⛔ GCP thật · ⛔ kho thật `5433` · ⛔ mật khẩu/băm/email thật *(IAP JWT, khoá ES256, Secret Manager: GIẢ)* |

## Kết luận một dòng
**Client KHÔNG giả mạo được `actor` qua con đường đã giao** *(trình duyệt → cổng `/login` → cửa: 12 kiểu header giả, 11/11 hàng ghi thật mang đúng tên phiên)*. Còn một **lỗ ở MÃ** *(không ở cấu hình đã giao)*: cửa bật `tai_khoan_phien` mà **⛔ NO khi nghe ngoài loopback** ⇒ `Q1-R1-01` **CHẶN** *(R1 đo xếp NÊN SỬA; orchestrator xếp lại CHẶN — đường giả mạo mở ở mã ⛔ được phụ thuộc cấu hình dựng; sửa 1 dòng)*.

## ⭐ Câu hỏi bảo mật — giả mạo `actor`
| # | Kiểm | Đo được *(nhãn · mẫu số)* | Kết luận |
|---|---|---|---|
| **(a)** | Yêu cầu thẳng vào CỬA với `X-FLS-Tai-Khoan` giả | **Cờ TẮT** *(mặc định)*: header chuẩn · thường · rỗng ⇒ **400** 3/3, hàng ghi **0**. **Cờ BẬT + loopback + thẻ hợp lệ**: header được tin *(thiết kế `G1`)* ⇒ 200, actor = tên khai; ⛔ thẻ ⇒ **401** *(2/2: thiếu · rác)*. **Cờ BẬT + nghe `0.0.0.0`**: `dung_may` **⛔ NO**; CLI `--dia-chi 0.0.0.0 --tai-khoan-phien --cho-ghi` khởi động; từ IP ngoài loopback `192.0.2.2` + thẻ hợp lệ + header giả ⇒ **200**, kho lưu actor = `KeMaoTuNgoai` *(1/1 hàng)* | **Không có đường ngoài chạm tới ở cấu hình đã giao** *(`vao.sh:70` ép `127.0.0.1`; Cloud Run chỉ mở `$PORT` của cổng; 07 BÁO CÁO `nghe_cua`)*. **Nhưng mã ⛔ ép** ⇒ `Q1-R1-01` **CHẶN** |
| **(b)** | Qua CỔNG với header giả của trình duyệt | 12 kiểu *(chuẩn · thường · HOA · lặp 2 · dấu cách/tab trước `:` · `X-FLS-Actor`/`Nguoi-Ky` · `Connection: …, X-FLS-Tai-Khoan` · gạch dưới · obs-fold ×2 · kiểu đối chứng `Forwarded`…)* → cổng THẬT → cửa GIẢ ghi header: đúng **một** `X-FLS-Tai-Khoan` = tên phiên ở **12/12**, **0** giá trị giả; → cửa THẬT + kho TEST: **11/11** hàng `fls_adjustment.actor` = `TaiKhoanGiaQ1`, **0** hàng tên giả | **KHÔNG giả mạo được.** Còn 3/12 kiểu *(gạch dưới ×2 · obs-fold ×2)* **lọt qua cổng** nhưng cửa stdlib ⛔ coi là cùng header ⇒ `Q1-R1-03` GHI NHẬN |
| **(c)** | Cờ TẮT | Cửa TẮT: `actor` = `sub` thẻ *(bài #5 chạy lại: ĐẠT)*; header ⇒ 400. Tổ hợp cổng MỚI + cửa TẮT *(script mất `export`)* ⇒ `GET /gates` **400** · `POST adjust` **400** · hàng **0** — đóng đúng chiều, ồn | **Như trước** khi ⛔ có cổng; fail-closed khi lệch cờ |
| **(d)** | `doc` ⇒ 403 ở MỌI tuyến ghi | Đếm từ `bang_tuyen.BANG_TUYEN` `ghi=True` = **16** *(bảng **49** tuyến)* ⇒ 16/16 **403** `FLS-CHE-DO-DOC` *(gồm `/` cuối: 32/32; thân xấu 16×4 = **64**/64; `PUT`/`PATCH`/`DELETE` ⇒ 405 12/12; chiều ngược: `GET` 200, 2 `POST …xem-truoc` ⛔ 403)* | **ĐẠT** — nhưng thứ tự *"403 trước đọc thân"* ⛔ có bài ⇒ `Q1-R1-02` |
| **(e)** | Hàng MỚI ⛔ email | Quét **8** cột kiểu `actor` ở kho TEST sau 7 cú ghi qua chuỗi: 4 bảng nhận hàng *(3 · 3 · 3 · 1)*, **0** có `@`, mọi hàng = tên phiên. Hàng CŨ: `git diff` chạm **0** tệp `fls/db` · `fls/repo`; số hàng cũ có email ở kho scratch = `(0, 0)` *(mẫu số 0 ⇒ KẾT QUẢ, ⛔ nền)* | **ĐẠT** cho chuỗi `/login`; phạm vi + số thật ⇒ `Q1-R1-06` · `-09` |
| **(f)** | 5 bài cũ 405 → 403 | Đọc diff từng bài: cả 5 **giữ lo gốc** *(cửa chỉ đọc ⛔ cho nút ghi nào tới được kho)* và chỉ đổi *cái mã*; 4/5 vẫn kiểm `error.code` *(nay `FLS-CHE-DO-DOC`)*, bài `test_03_dung_app` kiểm mã HTTP qua tiến trình `vao.sh` thật; 7 chỗ `405` còn lại ở `tests/api` cho `PUT`/`DELETE`/`PATCH`/`POST` vào tuyến chỉ-GET *(⛔ chế độ doc)* ⇒ ⛔ bài nào bị che | **HỢP LỆ — ⛔ che lỗi** |
| **(g)** | UI hiện tên ở khung | Chromium headless: `#p-nguoi` = `kế toán · TenKeToanXyz` *(x 1086–1260/1280)*, 3/3 API 200, 0 lỗi console; ⛔ tệp mới ở `fls/web/tep` | **ĐẠT**; F10 chưa có *(bước sau)*. Fallback khi thiếu header ⇒ `Q1-R1-05` |

## Cổng chạy lại *(Test tự chạy — so với `BG`)*
| Lệnh | `BG` nói | Test đo | Khớp |
|---|---|---|:-:|
| `pytest tests/api/test_actor_phien.py` | 19 passed | **19 passed** ×2 lần *(17 s · 17 s)* | ✅ |
| `pytest --collect-only` · `tests/web` | **5613** · **690** | **5613** · **690** *(= `MONG_PYTEST_TOAN_BO` · `MONG_PYTEST_WEB`)* | ✅ |
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5436` *(MỘT lần, một mình)* | `KẾT: ĐẠT` — 28 = 28 · chạy 5613 · web 3 = 3 · chạy 690 | **`KẾT: ĐẠT`** — `12 failed, 5585 passed, 2 xfailed, 14 errors in 2101.85s (0:35:01)` ⇒ `[ĐẠT] … 28 = 28 node id (XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5613 bài (mong ≥ 5613) · skipped 0 · deselected 0`; `tests/web`: `3 failed, 687 passed in 208.80s` ⇒ `[ĐẠT] 3 = 3 · chạy 690 bài (mong ≥ 690)` | ✅ |
| `lint-imports` | 11 kept, 0 broken | **11 kept, 0 broken** | ✅ |
| `kiem_tai_lieu.py` | ĐẠT *(568 file · 3272 bảng)* | **ĐẠT** *(569 file · 3280 bảng · 1015 ô ngày · 107 mã QĐ — +1 file/+8 bảng = chính `BG-400`, vì `BG` đo ở `71d5a99`)* | ✅ |
| `soi_bang_tuyen.py` | khớp 49 tuyến | **khớp SQL thật ở cả 49 tuyến** | ✅ |
| `quet_pii_repo.py` | 0 | **`[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp`** | ✅ |
| `kiem_thuyet_minh.py` | 35/35 | **35/35 nút, cả 2 bản** | ✅ |
| `pg_migrate` | `khong co gi de ap` · `pg_verify: khop` | `27/27` di trú áp, `pg_verify` khớp **27** bảng/view *(lúc dựng cụm — ⛔ `fls/db` đổi)* | ✅ |
| `khop_owner.py --kiem` | ĐỎ CÓ SẴN *(A1 · B1 · C6)* | **ĐỎ — y hệt ở nền `454a8e3`**: A1 · B1 · C6 *(đổi trạng thái)* + B3 · B4 · C5 · C5b *(⛔ đo được: kho rỗng)* — cùng tập ở nền và ngọn | ✅ *(có sẵn)* |
| `kiem_so_song.py` | ĐỎ CÓ SẴN | **ĐỎ — y hệt ở nền**: `FileNotFoundError …/.venv/Scripts/lint-imports.exe` *(đường Windows gắn cứng)* | ✅ *(có sẵn)* |

## Đột biến của R1 *(trên bản sao `git archive`; mỗi cái chạy MỘT mình — lần đầu chạy chung với thăm dò khác cho kết quả nhiễu ở M6, bỏ, chạy lại)*
| # | Phá gì | Bộ bài chạy | Kết quả |
|---|---|---|---|
| M1 | **403 chế độ doc đứng SAU đọc thân** *(đổi thứ tự `cua.py:327-340`)* | `test_actor_phien` · `test_cua_ghi_pg` · `test_cua_ghep_pg` | ⛔ **SỐNG** — 57 passed ⇒ `Q1-R1-02` |
| M2 | cửa: `fullmatch` → `match` ở `ten_hop_le` *(tên `ke.toan@apero.vn` khớp tiền tố ⇒ lọt)* | `test_actor_phien` | **ĐỎ** — `test_Q1_1_cua_BAT_…THIEU_hay_SAI_header_deu_401…` |
| M3 | cổng: cùng đột biến ở `dang_nhap.ten_hop_le` | `test_actor_phien` | **ĐỎ** — `test_Q1_3_tai_khoan_hop_le_MOT_mau_o_ca_hai_dau…` |
| M4 | ký C7 `ky_fx` ghi actor MÁY *(`may@fls`)* ở 2 chỗ *(`Q1-D-03`)* | `test_actor_phien` · `tests/cau_hinh` · `tests/web` f08 | **ĐỎ** — `test_ky_fx_pg::test_C7_B1_ky_thang_201_…actor_tu_THE` |
| M5 | cổng chỉ gắn header khi ⛔ `GET` *(trừ `/phien.js`)* | `test_actor_phien` · `test_cong_iap` | **ĐỎ nhờ bài CŨ** `test_cong_iap::test_vao_cloud_run_cua_that_TU_DO…`; 19 bài Q1 **sống** ⇒ `Q1-R1-07` |
| M6 | nhánh tệp tĩnh đưa header THÔ vào `phien.js` | `test_actor_phien` · `test_cua_pg` | ⛔ **SỐNG** — 40 passed ⇒ `Q1-R1-04` |
| M7 | hạ sàn `MONG_PYTEST_TOAN_BO` 5613 → 5612 ở script, bài ghim ⛔ đổi | `test_dung_moi_truong_isp` | **ĐỎ** — `test_S0_R2_03_hang_mau_so_khai_MOT_cho` |
| M8 | ký C13 `ky_ban` ghi actor MÁY | `test_actor_phien` · `test_ban_ky_pg` · `test_isp_f08_ky_ban_pg` | **ĐỎ** — `test_ban_ky_pg::test_C13_B1_…nguoi_ky_tu_THE` |

**8 đột biến ⇒ 6 bị bắt · 2 sống** *(M1 · M6)*. `diff -r` bản sao ↔ `git archive HEAD` sau khi trả nguyên = **0 khác biệt**. *(Đột biến của Dev `21/21` — R1 ⛔ chép, đo 8 cái KHÁC.)*

## CHẶN *(⛔ gộp trước khi sửa)*
- **`Q1-R1-01`** `dung_may` ⛔ NO khi `tai_khoan_phien and dia_chi not in LOOPBACK` *(3 dòng, cùng khuôn `kiem_phuc_vu_tep`)* + bài 3 ca + bài CLI + đột biến chứng minh ĐỎ. R1 đã báo orchestrator sớm bằng `send_message`; orchestrator xếp **CHẶN**. Vòng sửa phải có bài + đột biến bỏ dòng NO ⇒ ĐỎ; R2 cuối kiểm lại.

## NÊN SỬA *(vào vòng sửa, ⛔ gộp trước khi sửa)*
- **`Q1-R1-02`** tham số hoá bài Q1-2 thêm 3 kiểu thân xấu *(không thân · JSON hỏng · quá 64 KB)* — đột biến M1 phải ĐỎ.

## GHI NHẬN
`-03` cổng chuyển tiếp header gạch dưới + obs-fold *(an toàn dựa vào "cửa = `http.server` stdlib")* · `-04` M6 sống: mẫu tên ⛔ có bài ở đường HIỂN THỊ · `-05` khung in email đã dựng khi thiếu header · `-06` Q1-3 chỉ phủ chuỗi `/login` *(đường VM ghi được email)* · `-07` M5: 19 bài Q1 ⛔ phủ `GET` qua chuỗi · `-08` tên thật `HondurasGesha` ghim ở 2 chỗ mã/bài · `-09` AC Q1-3 phần *"số hàng cũ mang email"* ⛔ đo được ở container — kho scratch `(0, 0)` = mẫu số 0.

## Đã đo mà ĐẠT *(mỗi dòng có mẫu số)*
`Đ1` — phủ định của Dev **đúng**: *"`xu_ly.py` ⛔ cần đổi"* — AST bài #8 chạy lại + 16 tuyến ghi tự đếm từ bảng tuyến ⇒ 16/16 `actor=<yc>.actor` · `Đ2` — hai nguồn mẫu tên *(cổng `dang_nhap.py` ↔ cửa `tai_khoan_phien.py`)* ghim bài #14 *(M2 · M3 cắn)* · `Đ3` — Q1-3 bài #13 `(3, 0)` mẫu số 3; quét 8 cột của R1 `n = 3 · 3 · 3 · 1` · `Đ4` — Dev nhãn đúng `0` của đếm hàng cũ *(⛔ nền)* · `Đ5` — Dev 21 đột biến; R1 thêm 8, 2 sống.

## Cổng cuối *(luật C — MỘT lần, một mình)*
`bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5436` *(MỘT lần, một mình, trên `f52b654` + 2 tệp R1 chưa commit)*: **`KẾT: ĐẠT`** — toàn bộ **28 = 28** *(XFAIL 2 = 2 · thêm 0 · bớt 0 · chạy **5613** · skipped 0 · deselected 0)* · web **3 = 3** *(chạy **690**)* · sàn 5613 giữ. ⚠ Cổng ĐẠT nghĩa *tập đỏ nền không đổi* — ⛔ có nghĩa lỗ `Q1-R1-01` ⛔ tồn tại *(không bài nào chạm nó)*.
