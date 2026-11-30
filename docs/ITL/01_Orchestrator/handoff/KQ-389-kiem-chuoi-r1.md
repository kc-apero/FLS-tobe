# KQ-389 — R1 CHUOI *(`WO-387` · `BG-388`: chạy chuỗi báo cáo bằng Cloud Run Job, kết quả vào kho, F03 nói nguồn số)*

| | |
|---|---|
| **Phán quyết** | **`ĐẠT CÓ ĐIỀU KIỆN`** — **0 CHẶN · 3 NÊN SỬA · 6 GHI NHẬN** *(`CHUOI-R1-01…09`, sổ `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_CHUOI.md` v0.2 — thêm vào 9 dòng `-D-` của Dev)* |
| **Chủ chạy `12` được chưa** | **CÓ** *(0 CHẶN)* — 3 NÊN SỬA đưa vào vòng sửa trước R2 cuối; ⛔ phải chờ sửa mới chạy |
| **Kiểm bởi** | `fls-test` *(phiên cloud · cụm PG **5447**)* · 2026-11-30 |
| **Kiểm ở** | `isp/CHUOI` @ `cf5f24e` *(= `origin/claude/bold-galileo-zukpaf-isp/CHUOI`)* · đột biến trên bản `git archive` *(`diff -r -x __pycache__` = 0 dòng sau mỗi lượt)* · hai kịch bản E2E dựng trong thư mục tạm, ⛔ commit |
| **Chạm** | `KHONG_CHAM` — ⛔ GCP · ⛔ `gcloud` thật · ⛔ kho thật *(chỉ kho scratch `fls_r1_e2e` · `fls_test_r1_z1` trên cụm 5447 của phiên)* · ⛔ mật khẩu thật *(mật khẩu `MKGIA-…` của bộ giả)* |

## Bảng AC *(tái đo bằng đường của mình, ⛔ chép số từ BG)*
| AC | Mong | Đo được *(nhãn · mẫu số)* | Phán quyết |
|---|---|---|---|
| AC-1 | Kết quả mỗi lần chạy lưu bảng CHỈ-THÊM ở kho · cửa đọc lần mới nhất, ⛔ có ⇒ tệp · F03 hiện NGUỒN | Di trú `0028` áp *(28/28, `pg_verify` 29 bảng/view)*; trigger + 02b ⇒ `fls_ghi` quyền `INSERT,SELECT` trên 2 sổ; E2E vai THẬT: `doc_lai` = lần vừa ghi; `/gates` hai nhánh *(17 bài `test_ket_qua_chuoi` xanh)*. ⚠ nhãn nhánh kho nói thiếu nguồn ĐẦU VÀO ⇒ `-02` | **ĐẠT** *(+ `-02` NÊN SỬA)* |
| AC-2 | Cloud Run Job `fls-staging-chuoi` cùng ảnh web, ⛔ VM ⛔ HTTP + `12_chay_chuoi.sh [--kiem]`; cờ GA tra tài liệu | Đối chiếu độc lập `docs.cloud.google.com/sdk/gcloud/reference/run/jobs/{deploy,execute}`: **12/12** cờ của `deploy` có ở track mặc định, `execute` có `--wait` · `--args`/`--update-env-vars` theo lần; 12 ⛔ gọi `beta`/`alpha`. Giả gcloud CÓ binding điều kiện: mọi `projects add-iam-policy-binding` mang `--condition=None`; ⛔ `services identity` ở 12 *(0 chỗ)*. Job chạy THẬT từ cây giống ảnh Docker *(chỉ `requirements.txt` · `fls` · `tools` · `docs/ITL/_tools` · `tests/fixture`)* ⇒ 11/11 gói + DR3 ra kết quả. ⚠ CRM tắt ⇒ `-03` | **ĐẠT** *(+ `-03` NÊN SỬA)* |
| AC-3 | Ký tháng tỷ giá qua web chế độ `ghi`; chuỗi ⛔ `FX_CHAN`; ĐỎ có tên tháng | `test_THAT_chua_ky…`: 11/11 `FX_CHAN` ⇒ ĐỎ đúng 3 mục *(gói ĐẠT · tháng chưa ký · DR3)* kèm `202401,202402,…`, mẫu số **36** *(⛔ kể tháng LẠC)*; E2E R1: ký 36 tháng qua tuyến THẬT `POST /config/fx/{t}/sign` *(36 × 201)* ⇒ 11/11 ĐẠT | **ĐẠT** |
| AC-4 | pytest di trú + quyền · cửa hai nhánh · job giả · gcloud giả · Playwright F03 · đột biến ≥ 6 | 88 bài ở 5 tệp liên quan **88 passed** *(250 s)*; Dev 17/17 đột biến bị bắt. R1 thêm **14** đột biến của riêng mình: **8 bắt · 6 lọt** *(bảng dưới)* — 0 CHẶN, lọt ⇒ `-04/05/06` | **ĐẠT** |
| AC-5 | `--duong-nen` ĐẠT · cổng giấy · hiện vật ERD · `quet_pii_repo` 0 | §Cổng: `--duong-nen` **ĐẠT** 28 = 28 · web 3 = 3; `kiem_tai_lieu` ĐẠT · `quet_pii_repo` 0 · ERD sinh lại `diff` = 0 | **ĐẠT** |
| AC-6 | Chuỗi cũng đưa bản Daily Report 3 vào IX.TMP theo kỳ có dữ liệu · chỉ-thêm · trùng ⇒ `khong_doi` | E2E vai THẬT *(`fls_doc` đọc · `fls_ghi` ghi)*: **17** kỳ 202410…202602 ⇒ `dr3_moi=17`, IX.TMP `17` bản `actor=engine-chuoi:r1-lan-01`; `fls_cau_hinh_ban` 43→60, `fls_cau_hinh_dong` 1200→1234; bài `test_THAT_DR3_…` *(R1 chạy lại, xanh)*: chạy lại ⇒ `khong_doi`, IX.TMP vẫn **17** *(⛔ 34)*; 202609 `ban: []` *(`-D-08`)* | **ĐẠT** |

## Ba lăng kính
| Lăng kính | Kết luận | Căn cứ |
|---|---|---|
| **Logic** | Đúng spec; hai chỗ nói quá | Job chỉ ghi vào bảng của nó + IX.TMP: đếm dòng **mọi** bảng `public` trước/sau E2E ⇒ đổi đúng `{fls_chuoi_lan 0→1 · fls_chuoi_cong 0→12 · fls_cau_hinh_ban 43→60 · fls_cau_hinh_dong 1200→1234}`, **`fls_itl` 0→0** *(INV-I08 giữ)*. Nhưng *"gói con ⛔ có đường ghi kho"* sai: `-01` |
| **Dữ liệu** | Số khớp; nhãn nguồn nói thiếu | `fls_itl` = **0** dòng mà 11/11 gói HD2 ĐẠT *(Đ3: mẫu số 0 là KẾT QUẢ — HD2 ⛔ phụ thuộc sổ)*; 0/11 tệp `tools/do_hd2*.py` nhắc `fls_itl` *(Đ1 `tools/`)* ⇒ `-02` |
| **Màn hình** | F03 đúng chuỗi tuyến trả, 390 px ⛔ tràn | 4 bài `test_f03_nguon_so` *(node + Chromium thật)* xanh; đảo nhãn kho↔tệp bị bắt *(Z5)*; thoát HTML ⛔ bài *(Z15 ⇒ `-05`)* |

## Phát hiện
**CHẶN — 0.**

**NÊN SỬA — 3** *(đưa vào vòng sửa; ⛔ chặn chủ)*
- **`CHUOI-R1-01`** *(B1)* PGPASSFILE rò mật khẩu `fls_ghi` vào tiến trình con của gói. **Tái hiện:** `r1_e2e_vai.py` *(thư mục tạm)* — dựng kho scratch qua 02 *(vai THẬT)*, nạp config, ký 36 tháng, chạy `chuoi_job.sh` với `PYTHONPATH` có `sitecustomize` thử `psycopg.connect(user='fls_ghi')` trong mọi `python -c` ⇒ **13/13** con nối được · `INSERT fls_itl = true`; bài `test_goi_con_KHONG_thay_DSN_ghi` xanh vì chỉ canh biến `PG_DSN_GHI`. Gửi `DEV`.
- **`CHUOI-R1-02`** *(A1)* Nhãn F03 *"kho lần X"* xanh nhưng đầu vào = ảnh đóng băng + config; `fls_itl`=0 vẫn 11/11 ĐẠT. **Tái hiện:** cùng E2E *(dòng `fls_itl truoc/sau: 0 0` · `hd2_dat=11`)* + `grep -c fls_itl tools/do_hd2*.py` = 0 ở cả 11. Gửi `DEV` *(chữ)* + `BA` *(chốt câu)*.
- **`CHUOI-R1-03`** *(B1)* 12 gọi `projects …` mà ① ⛔ bật `cloudresourcemanager`; giả ⛔ mô hình. **Tái hiện:** `r1_gcloud_kich_ban.py` — bản sao `gcloud_gia.py` + nhánh `crm_tat`: 12 ⇒ `IAM_LOI` + 1 mục ĐỎ `SA có cloudsql.client … None`, exit 1; đối chứng CRM bật ⇒ exit 0 · 24/24. Gửi `DEV`.

**GHI NHẬN — 6** *(⛔ chặn)*
`-04` đột biến Z1 *(bỏ `conn.transaction()` ⇒ 17/17 xanh; repro autocommit + `fx_chan=2**40` ⇒ (0,0) gốc vs (1,1) đột biến)* · `-05` Z11/Z15 *(nhãn kho khi lần thiếu HD2 · thoát HTML)* · `-06` Z3/Z7/Z14 *(chốt phụ ⛔ bài riêng)* · `-07` changelog `23/21` ≠ `24/22` · `-08` `--nguoi-chay` nhận `@` · **`-09` J1 dùng lại — xem dưới.**

## J1 *(ISP v3.2.2 Step 9)* — thiết kế job của WO-387 có dùng lại được không
**Được, kèm 6 điều chỉnh** *(ghi nhận, ⛔ chặn nhánh này)*. **Dùng lại:** job cùng ảnh · `--max-retries=0` · GA `run jobs deploy/execute --wait` · `--args`/`--update-env-vars` theo lần ⇒ `--lo <id>` · BÁO CÁO hai chiều + giả gcloud có binding điều kiện · hai vai doc/ghi + PGPASSFILE tạm · ghi kho rồi đọc lại bằng hàm cửa. **Phải làm khác:** (a) `ghi_lan` ghi MỘT lần SAU khi xong ⇒ ⛔ có `CHO→CHAY` / `LOI` khi bị kill·OOM·timeout; `fls_ghi` bị thu UPDATE ⇒ `0030` cần bảng SỰ KIỆN chỉ-thêm; (b) ảnh job có `tests/fixture` *(ảnh ĐÁP ÁN, `Dockerfile:51`)* + `-01` ⇒ J1-5 *(AC23)* ⛔ thoả với ảnh này; (c) "lần mới nhất" toàn cục ⇒ nhiều lô cùng lúc nhận nhầm; (d) 1800 s/2 GiB đo cho 11 gói, ⛔ cho A1→A4 + vai `aiplatform.user`; (e) `0030` cần `CHUOI-D-01` xong trước; (f) `-03` nên xong trước khi J1 sửa `12`. **Sửa `-01` + `-03` trước khi giao J1.**

## Đột biến của R1 *(Đ5 — phá, chạy, xem cắn, trả nguyên)*
| # | Phá | Kết |
|---|---|---|
| Z2 | `xong_chu` in UTC mà dán nhãn *(giờ VN)* | **BẮT** `test_chay_lai_la_lan_MOI…` |
| Z4 | `execute --wait` → `--async` | **BẮT** `test_dung_tu_trong_ra_DAT…` |
| Z5 | F03 đảo nhãn kho↔tệp | **BẮT** `test_F03_vm_nhanh_KHO…` |
| Z8 | `doc_lan_moi_nhat` bỏ chốt bảng vắng | **BẮT** `test_kho_rong_va_kho_chua_di_tru_thi_None` |
| Z9 | `ma_lan_chay` nhận mọi ký tự | **BẮT** `test_lan_khong_hop_le…[ma_lan_chay]` |
| Z12 | 02b thu quyền nhầm vai `fls_doc` | **BẮT** `test_lam_tren_kho_rong_ra_DAT_exit_0` |
| Z13 | `/gates` bỏ khối `nguon_so` | **BẮT** `test_tuyen_gates_HAI_NHANH…` |
| Z16 | tuyến `/gates` quên khai 2 bảng chuỗi | **BẮT** `soi_bang_tuyen` *("SQL chạm … mà `bang` ⛔ khai")* |
| Z1 | `ghi_lan` bỏ giao dịch | **LỌT** 17/17 ⇒ `-04` |
| Z3 | gốc serial ngày lệch 1 | **LỌT** 5/5 *(144 s)* ⇒ `-06` |
| Z7 | bỏ chốt mật khẩu `:`/`\` | **LỌT** 2/2 ⇒ `-06` |
| Z11 | lần thiếu HD2 lấy tệp, nhãn *"kho"* | **LỌT** 17/17 ⇒ `-05` |
| Z14 | bỏ chốt ngọn mã rỗng | **LỌT** 2/2 ⇒ `-06` |
| Z15 | F03 ⛔ thoát HTML `nguoi_chay` | **LỌT** 4/4 ⇒ `-05` |
**14 đột biến · 8 bắt · 6 lọt**; `diff -r -x __pycache__ orig mut` = 0 dòng sau trả nguyên. Không có đột biến nào lọt ở đường chặn quyền/IAM/`--condition=None` *(Z4 · Z12 · Z16 bắt)*.

## Cổng
`--duong-nen --cong 5447` **MỘT lần, một mình**: **`KẾT: ĐẠT`** — toàn bộ `12 failed, 5518 passed, 2 xfailed, 14 errors in 2167 s` ⇒ **28 = 28** node id *(XFAIL 2 = 2 · thêm 0 · bớt 0 · chạy **5546** ≥ 5546 · skipped 0 · deselected 0)* · `tests/web` `3 failed, 691 passed` ⇒ **3 = 3** *(chạy **694**)* · 7 phép môi trường ĐẠT *(28/28 di trú · `pg_verify` 29 bảng/view · lint 11 kept · HD1 `chay 9845 / co 9967` · `fls_itl` = 0)* — **khớp BG-388 §1.1** *(R1 ⛔ chép: tái đo ở cụm 5447)*; `pytest --collect-only` **5546** / `tests/web` **694** = sàn.
`kiem_tai_lieu` ĐẠT *(K1–K6 · 558 file · 3234 bảng · 1003 ô ngày · 104 mã QĐ — chạy trên bản có đủ KQ-389 + sổ v0.2)* · `lint-imports` **11 kept, 0 broken** · `soi_bang_tuyen` **49/49** · `kiem_thuyet_minh` **35/35** · `quet_pii_repo` **0 chỗ · 0 tệp** *(+ quét dòng THÊM của WO-387: ⛔ khoá/DSN có mật khẩu/email cá nhân; `thu@apero.vn` · `ke.toan@apero.vn` là actor mẫu có tiền lệ ở repo)* · hiện vật ERD sinh lại trên bản sao `git archive` *(`erd_export --write` · `sync_erd_doc` · `sinh_ban_do_tang`)* ⇒ `diff` = **0 dòng**.
**Đỏ CÓ SẴN** *(`-D-07`, R1 xác nhận trên cây này)*: `khop_owner --kiem` đỏ A1 · B1 · C6 · `kiem_so_song` `FileNotFoundError …/.venv/Scripts/lint-imports.exe` — ⛔ do WO-387.
**Ngoài mã:** `-D-01` *(`0028` trùng `WO-383`)* và `-D-02` *(xung đột gộp `isp/KQWEB`)* vẫn MỞ — orchestrator đánh lại số khi gộp; ⛔ đo lại ở R1.
