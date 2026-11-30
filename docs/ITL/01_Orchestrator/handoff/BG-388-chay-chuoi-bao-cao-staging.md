# BG-388 — bàn giao `WO-387` · trên staging: nạp ⇒ CHẠY chuỗi báo cáo ⇒ kết quả HIỆN trên link web

| | |
|---|---|
| **Thuộc** | `WO-387` |
| **Phát bởi** | `fls-dev` · 2026-11-30 *(phiên cloud · cụm PG **5436**)* |
| **Nhận** | `fls-test` *(R1 `KQ-389` · R2 `KQ-390`)* + **chủ** *(Cloud Shell `fp-a-project` — §⭐ dưới)* |
| **Bổ sung giữa chừng** | orchestrator 30/11 ~03:00 (bằng chứng chủ: F08 *"IX.TMP · kỳ 202609 chưa có bản báo cáo nào"*): **AC-6** — chuỗi phải ĐƯA bản Daily Report 3 mỗi kỳ có dữ liệu (`dua_ban_ky`, actor = engine + mã lần, chỉ-thêm). `--duong-nen` lượt 1 bị DỪNG giữa chừng (mã sắp đổi), chạy lại MỘT lần ở cuối |
| **Commit** | nhánh `claude/bold-galileo-zukpaf-isp/CHUOI` *(= `isp/CHUOI`: nhánh làm việc ⊕ ngọn `isp/STG-WEB`)* — SHA ở dòng nhật ký `WO-387` |

## ⭐ Chủ làm gì, theo thứ tự *(Cloud Shell · `fp-a-project`)*

```bash
# ⓪ mã: tarball từ máy bạn (C:\Users\Admin\Downloads\FLS-i2) — git archive của NGỌN nhánh CHUOI
cd ~ && rm -rf ~/fls-web && mkdir ~/fls-web && tar -xzf fls-chuoi.tar.gz -C ~/fls-web && cd ~/fls-web
git init -q && git add -A && git -c user.email=x -c user.name=x commit -qm snap     # 07 cần git (tag ảnh)
test -f tools/staging/12_chay_chuoi.sh && echo "cây đúng"                          # mong: in "cây đúng"

# ① 02 — áp di trú 0028_ket_qua_chuoi + quyền chỉ-thêm của hai sổ chuỗi (fls_ghi INSERT,SELECT · ⛔ UPDATE/DELETE)
bash tools/staging/02_di_tru_phan_quyen.sh --project fp-a-project
#   mong: KẾT: ĐẠT — có 6 mục mới "fls_ghi · quyền trên fls_chuoi_lan/…_cong = 'INSERT,SELECT'" · "UPDATE/DELETE … bị chặn"
#   ⚠ nếu nhánh KQWEB (WO-383) đã gộp + áp TRƯỚC: xem CHUOI-D-01 — di trú phải đánh lại 0029 trước bước này

# ② 07 — dựng ẢNH MỚI (mã có job + F03 nhãn nguồn) ở chế độ GHI để ký tỷ giá
bash tools/staging/07_link_web.sh --project fp-a-project --che-do ghi --nguoi-ky <tên.người.ký>
#   mong: KẾT: ĐẠT (35 mục) · ⭐ LINK

# ③ CHẠY chuỗi lần 1 — mong ĐỎ đúng 2 mục (tỷ giá chưa ký) + danh sách tháng phải ký
bash tools/staging/12_chay_chuoi.sh --project fp-a-project --nguoi-chay <tên.người.chạy>
#   mong: KẾT: ĐỎ — 3 mục: "gói HD2 ĐẠT (đếm / 11)" · "tháng IX.FX CHƯA ký" · "Daily Report 3 · …" (WP-C5c ⛔ đạt); dòng "tháng CHƯA ký … 202401,202402,…"
#   ⇒ mở LINK ⇒ F03 đã hiện "Nguồn số HD1 · HD2: kho lần fls-staging-chuoi-xxxxx lúc …" — 11 thẻ HD2 ĐỎ "FX_CHAN <tháng>"

# ④ KÝ: mở LINK ⇒ F08 "Cấu hình" ⇒ "Ký tháng" cho từng tháng trong danh sách ③ (tên ký = --nguoi-ky của ②)
#   (lần ③ ⛔ đưa bản Daily Report 3 nào — WP-C5c ĐỎ FX_CHAN ⇒ mục "Daily Report 3 · …" ĐỎ có tên)

# ⑤ CHẠY chuỗi lần 2 — mong ĐẠT
bash tools/staging/12_chay_chuoi.sh --project fp-a-project --nguoi-chay <tên.người.chạy>
#   mong: KẾT: ĐẠT (24 mục) · "Daily Report 3 · kỳ có dữ liệu / bản MỚI / ⛔ đổi  17 / 17 / 0" · gửi lại TOÀN BỘ từ "── BÁO CÁO" tới "KẾT: …" (⛔ email/mật khẩu — script ⛔ in)

# ⑥ XEM: mở LINK ⇒ F03 — dòng "Nguồn số HD1 · HD2: kho lần <mã lần ⑤> lúc <giờ VN>"; thẻ HD2 ĐẠT
#   gửi lại: 1 câu "F03 hiện kho lần …" hoặc ảnh chụp

# ⑥b (tuỳ) F08 "Bản Daily Report 3 · IX.TMP" ⇒ chọn kỳ 202410…202602 ⇒ phiên bản 1 · chưa ký ⇒ KÝ (chế độ ghi)
#     ⚠ kỳ 202609 VẪN "chưa có bản" — engine dựng từ ẢNH đóng băng, phần ngày chỉ có 202410…202602 (CHUOI-D-08)
# ⑦ về chế độ CHỈ ĐỌC (⛔ dựng lại ảnh — tag đã có)
bash tools/staging/07_link_web.sh --project fp-a-project
```
- Chạy lại chuỗi bất cứ lúc nào: lặp ⑤ — mỗi lần là một dòng MỚI trong kho, F03 đọc lần mới nhất; ⛔ deploy lại web.
- Chỉ đo, ⛔ chạy: `12 … --kiem` *(22 mục, đọc lần mới nhất)*. Job ≈ 0 USD khi ⛔ chạy.

## Kết luận một dòng
Đường đứt "chạy → xem" được nối qua KHO: Cloud Run Job `fls-staging-chuoi` (CÙNG ảnh web, ⛔ VM, ⛔ HTTP) chạy 11 gói HD2 + HD1, GHI một lần vào hai bảng CHỈ-THÊM, cửa `/gates` đọc lần MỚI NHẤT và F03 NÓI nguồn; **AC-6**: đưa bản Daily Report 3 của **17 kỳ có dữ liệu (202410…202602)** vào IX.TMP — ⛔ 202609 (ảnh đóng băng, `CHUOI-D-08`); +56 bài, **17/17** đột biến bị bắt; ⛔ chạy ở GCP — 5 giả định có tên (G-12 … G-16).

## Đã đổi
| Tệp | Vì sao |
|---|---|
| `fls/db/migrations/0028_ket_qua_chuoi.sql` *(mới)* | `fls_chuoi_lan` (một lần: `ma_lan_chay` UNIQUE · `bat_dau`/`xong` · `ngon_ma` · `nguoi_chay` · `noi_chay` · `so_goi`/`so_goi_dat`) + `fls_chuoi_cong` (một khối/gói: `dat` · `tong_o` · `khop` · `fx_chan` · `ly_do` · `khoi jsonb` khuôn `hd2_cong.json`/`voi_so_luong.json`; UNIQUE `(lan_id, goi)`). Trigger chặn UPDATE/DELETE/TRUNCATE (khuôn `0027`). ⚠ số trùng `WO-383` — `CHUOI-D-01` |
| `fls/db/schema.py` · `erd_policy.py` · `tools/sinh_ban_do_tang.py` + hiện vật ERD/golden *(sinh lại)* · `tests/test_ban_do_{khau,tang}.py` | 2 bảng tầng 7 hạ tầng; 27 → **29** thực thể · 25 → **26** FK |
| `fls/repo/ket_qua_chuoi.py` *(mới)* | `ghi_lan` (MỘT giao dịch; `LanLa` khi tên khối lạ/khối ⛔ khớp tên/0 khối/`noi_chay` lạ ⇒ 0 dòng) · `doc_lan_moi_nhat` (`xong` lớn nhất; bảng vắng ⇒ `None`) · dựng lại khuôn `hd2_cong.json`. ⛔ import `psycopg` (hợp đồng tầng 1 — `::jsonb`) |
| `fls/repo/doc_bao_cao.py` | `cong_hd`: kho có lần ⇒ CẢ HD1 lẫn HD2 từ lần ấy (⛔ trộn — lần thiếu HD1 ⇒ `dat=None` có tên), ⛔ có ⇒ tệp như cũ; `Cong.nguon_so` *(trường THÊM)*; `doc_cong_va_nguon`; tách `doc_cong_tep_do_dict` · `doc_cong_hd2_dict` (MỘT luật đọc cho tệp lẫn kho) |
| `fls/api/xu_ly.py` · `bang_tuyen.py` | `GET /gates`: mỗi cổng + khối `nguon_so` *(chỉ THÊM)*; tuyến khai thêm `fls_chuoi_lan`/`_cong` (`soi_bang_tuyen` 49/49) |
| `fls/web/tep/man_f03.js` | dòng `#f03-nguon`: *"kho lần X lúc Y · mã · người chạy · n/m khối đạt"* hoặc *"số đóng băng repo — chạy chuỗi (bước 12)"*; ⛔ khối ⇒ ⛔ vẽ |
| `tools/chay_chuoi_kho.py` *(mới)* | **AC-6**: `dua_dr3` — CHỈ khi WP-C5c ĐẠT: tiến trình con dựng lại lưới engine C5c (`nguon_engine`, tỷ giá kho) ⇒ `ky_co_du_lieu` (hàm thuần: kỳ có ô phần NGÀY) ⇒ `rp_pl(kỳ, FS1_FS2_gop)` ⇒ `chc.dua_ban_ky(actor=engine-chuoi:<lần>)` sau `ghi_lan`; dòng `CHUOI_DR3` + `dr3_*` trong `CHUOI_KQ`. 11 gói (`chay_goi(fx="kho")`, mỗi gói một tiến trình con CHỈ thấy DSN đọc) + HD1 ⇒ `ghi_lan` bằng `PG_DSN_GHI` ⇒ đọc lại bằng `fls_doc` + đếm tháng chưa ký ⇒ `CHUOI_GOI …` / `CHUOI_KQ …`. Gói nổ ⇒ khối ĐỎ `GOI_NO` (⛔ bỏ gói) |
| `tools/staging/app/chuoi_job.sh` *(mới)* | điểm vào job: 2 mật khẩu Secret Manager ⇒ `PGPASSFILE` 600 tạm (xoá khi thoát) ⇒ Auth Proxy ⇒ `chay_chuoi_kho.py`. Thiếu bí mật ⇒ dừng TRƯỚC proxy |
| `tools/staging/12_chay_chuoi.sh` *(mới)* | §AC-2 |
| `tools/staging/02_di_tru_phan_quyen.sh` · `sql/02b_phan_quyen.sql` | 2c'': thu UPDATE/DELETE/TRUNCATE của `fls_ghi` trên hai sổ chuỗi; +6 mục BÁO CÁO |
| `tests/staging/gcloud_gia.py` | nhánh `run jobs deploy/describe/execute/executions list` (GA, cờ ngoài tập ⇒ "unrecognized arguments", `beta run jobs` ⇒ 99) · `projects get-iam-policy` CÓ binding điều kiện · `logging read` theo `labels.execution_name` + nhật ký trễ |
| `tests/repo/test_ket_qua_chuoi.py` (17) · `tests/staging/test_12_chay_chuoi.py` (32) · `tests/web/test_f03_nguon_so.py` (4) · `test_02` +3 phép phá | §AC-4 |
| `tools/dung_moi_truong_isp.sh` · `tests/test_dung_moi_truong_isp.py` | sàn 5490 → **5546** = thu thập thật; web 690 → **694** |
| `tools/staging/README.md` · `03_Dev/08_CHANGELOG_RELEASE.md` · `04_Test/review/SO_PHAT_HIEN_ISP-3.1_CHUOI.md` | bước 12 · giới hạn ① gỡ · G-12…G-16 · dòng 30/11 · 7 phát hiện |

## 1 · Cổng *(cụm 5436)*
| Lệnh | Kết quả |
|---|---|
| bài mới + liên quan *(45 tệp chạm `doc_cong`/`/gates`/`tep_hd2`/`bang_tuyen`)* | **876 passed** in 260 s |
| `pytest tests/staging/test_02_di_tru_phan_quyen.py` | **32 passed** *(+3 phép phá hai sổ chuỗi)* |
| `pytest tests/repo/test_ket_qua_chuoi.py tests/staging/test_12_chay_chuoi.py tests/web/test_f03_nguon_so.py` | 17 + 32 + 4 **passed** |
| `pytest --collect-only` | **5546** · `tests/web` **694** |
| `--duong-nen --cong 5436` *(MỘT lần, một mình)* | §1.1 |
| `kiem_tai_lieu.py` | `✅ cong tai lieu DAT — … (555 file, 3224 bang, 1002 o ngay, 104 ma QD)` *(lượt trước commit BG)* |
| `lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 49 tuyen` |
| `kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 35/35 nut` |
| `quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `pg_migrate` | `da ap 1 migration: [28]` rồi `khong co gi de ap` · `pg_verify: khop` |
| hiện vật ERD | `erd_export --write` · `sync_erd_doc` · `sinh_ban_do_tang` · `--update-golden` — sinh lại, commit |
| `khop_owner.py --kiem` · `kiem_so_song.py` | ⛔ **ĐỎ CÓ SẴN** — đo trên nền `4818b54` (worktree tạm): giống hệt *(`CHUOI-D-07`)* |

### 1.1 · `--duong-nen`
- Lượt 1 @ `ea7e7c6`: **DỪNG giữa chừng** (AC-6 bổ sung — mã sắp đổi).
- Lượt 2 @ `2cd316f`: `KẾT: ĐỎ` — 7 phép kiểm môi trường ĐẠT (28/28 di trú · `pg_verify` 29 bảng/view) · web **3 = 3** ĐẠT (694 bài) · toàn bộ `15 failed, 5515 passed, 2 xfailed, 14 errors` ⇒ 31 ≠ 28: **THÊM 3** node *(`test_khong_ai_tro_lai_kho_that::test_khong_file_test_nao_ghi_cung_dia_chi_kho_that` · `test_iam_dieu_kien` ×2)* — cổng có sẵn bắt mã của WO ⇒ sửa (`CHUOI-D-10`).
- **Lượt 3 @ `e564b5d` (MỘT lần, một mình, cụm 5436): `KẾT: ĐẠT`** — toàn bộ `12 failed, 5518 passed, 2 xfailed, 14 errors in 2062 s` ⇒ `[ĐẠT] 28 = 28 node id (XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5546 bài (mong ≥ 5546) · skipped 0` · `tests/web` `3 failed, 691 passed` ⇒ `[ĐẠT] 3 = 3 · chạy 694` · 7 phép kiểm môi trường ĐẠT (28/28 di trú · `pg_verify` 29 bảng/view · lint 11 kept · HD1 `chay 9845 / co 9967` · `fls_itl` = 0) ⇒ **0** bài mới của WO trong tập đỏ. `git status` sau = 0 dòng.

## 2 · Bằng chứng từng AC

| AC | Bằng chứng |
|---|---|
| **AC-1** nơi giữ kết quả | Bảng + quyền: di trú `0028` (trên); trigger chặn UPDATE/DELETE/TRUNCATE ⇒ `test_di_tru_hai_bang_co_va_trigger_chan…` (6 câu, cả `RaiseException INV-I08`); quyền: 02 BÁO CÁO `fls_ghi · quyền trên fls_chuoi_* = INSERT,SELECT` + UPDATE/DELETE "permission denied" + 3 phép phá ĐÚNG mục ĐỎ; bài job thật: `fls_doc` INSERT ⇒ lỗi, `fls_ghi` UPDATE/DELETE ⇒ `InsufficientPrivilege`. Cửa: `test_KHOI_KHO_doc_ra_DUNG_cong_HD2_cua_TEP` — 11 khối của `hd2_cong.json` commit vào kho ⇒ cổng HD2 từ kho **==** từ tệp (Đ2, trừ `nguon_so`) · `test_kho_khong_lan_thi_NGUON_TEP…` nhánh tệp == hành vi CŨ · `test_tuyen_gates_HAI_NHANH…` tuyến THẬT: mọi khoá cũ còn, cùng tập cổng, nhãn kho/tệp. |
| **AC-2** chạy ở đâu | `12_chay_chuoi.sh`: ảnh = ảnh service web; `run jobs deploy` (GA) `--command=bash --args=…/chuoi_job.sh --max-retries=0 --tasks=1 --memory=2Gi --task-timeout=1800s`, biến chỉ project/conn/người chạy/ngọn mã (bài so `==`); `projects add-iam-policy-binding … --condition=None`; `run jobs execute --wait`; `executions list` ⇒ lần mới nhất; `logging read resource.type="cloud_run_job" … labels.execution_name` thử lại khi trễ. BÁO CÁO **24** mục `mong` (22 `--kiem`): 11 gói chạy · 1 + 12 dòng thêm · đọc lại qua hàm cửa = lần này · 11 gói ĐẠT · 0 tháng chưa ký … **Tra tài liệu 30/11**: `docs.cloud.google.com/sdk/gcloud/reference/run/jobs/deploy` · `/execute` · `/executions/list` (track mặc định, `alpha`/`beta` là "variants also available"; đủ cờ dùng) · `docs.cloud.google.com/run/docs/logging` (`cloud_run_job` · `resource.labels.job_name` · `labels.execution_name`). Giả: `beta run jobs` ⇒ 99 · cờ ngoài tập ⇒ "unrecognized arguments" · binding thiếu `--condition` ⇒ lời gcloud THẬT (`test_gia_co_rang…`). |
| **AC-3** tỷ giá | `test_THAT_chua_ky_FX_CHAN_DO_dung_hai_muc_co_TEN_thang`: chuỗi THẬT trên kho TEST đã nạp config ⇒ 12 ĐỎ đúng `{gói HD2 ĐẠT, tháng chưa ký}`, danh sách `202401,202402,…` (mẫu số 36, ⛔ kể LẠC), mỗi gói một dòng `fx_chan=<tháng>`. Ký 36 tháng qua **tuyến THẬT** `POST /config/fx/{t}/sign` (đường F08, actor từ thẻ, 36 × 201) ⇒ chạy lại ⇒ **ĐẠT**, kho `[(gia01, 12, 0), (gia02, 12, 11)]` (HD1 đỏ có sẵn 5/23 kỳ), 24 dòng khối (chỉ-thêm), `/gates` đọc `gia02`. Khối lệnh chủ: §⭐ ②–⑦. |
| **AC-6** Daily Report 3 | Đo 30/11 kho TEST đã ký (lưới engine `pla3_daily` · `atl`): phần ngày có ô ở **17 kỳ 202410…202602**; luỹ kế FS2 15.257 ô ở MỌI kỳ ⇒ luật = phần NGÀY ≥ 1 ô (`ky_co_du_lieu`). Chạy THẬT (`chuoi_that`, 3 lần qua gcloud giả): lần 1 (chưa ký) ⇒ ⛔ bản nào, ĐỎ `Daily Report 3 · …` + *"WP-C5c ⛔ đạt"*; lần 2 ⇒ `17 / 17 / 0`, kỳ = danh sách đo; lần 3 ⇒ `17 / 0 / 17` (⛔ phiên bản mới; IX.TMP = **17** sự kiện, ⛔ 34). Tuyến THẬT `GET /report/snapshot/202512` ⇒ `[(1, chua_ky, engine-chuoi:fls-staging-chuoi-gia02)]` · `202602` ⇒ phiên bản 1 · **`202609` ⇒ `ban: []`** (`CHUOI-D-08`). Thời gian cục bộ: chuỗi + DR3 **60 giây**. |
| **AC-4** bài | 56 bài *(trên)*; Playwright `test_F03_CHROMIUM_that_hien_nguon_kho_lan_khong_tran_390px` (Chromium thật, 390 px: dòng nguồn = chuỗi tuyến trả, ⛔ tràn); ảnh 2× `anh_BG-388/f03_nguon_kho.png` · `f03_nguon_tep.png` (kho TEST). Đột biến §3. |
| **AC-5** | §1 + §1.1. |

## 3 · Đột biến *(Đ5 — phá, chạy, xem cắn, trả nguyên; runner từ chối mẫu khớp ≠ 1 lần)*
M1 đọc lần theo `lan_id` (⛔ `xong`) ⇒ 1 · M2 cửa bỏ qua kho ⇒ 5 · M3 dựng hd2 mất khối WP-C2 gốc ⇒ 1 · M4 lần thiếu HD1 lặng lẽ lấy tệp ⇒ 2 · M5 12 bỏ `--condition=None` ⇒ 1 · M6 12 `beta run jobs` ⇒ 1 · M7 `--max-retries=3` ⇒ 1 · M8 gói con thấy DSN ghi ⇒ 1 · M9 F03 ⛔ vẽ nguồn ⇒ 3 *(node + Chromium)* · M10 job ⛔ xoá tệp mật khẩu ⇒ 1 · M11 `ghi_lan` bỏ khối HD1 ⇒ 2 · M12 mục "tháng chưa ký" đọc hằng 0 ⇒ 1 · M13 02b ⛔ thu UPDATE/DELETE hai sổ ⇒ 1 · **AC-6:** M14 đưa DR3 cả khi C5c ĐỎ ⇒ 1 · M15 actor ⛔ mã lần ⇒ 1 · M16 12 ⛔ tính bản ⛔ đổi ⇒ 1 · M17 kỳ = mọi kỳ có ô (cả luỹ kế) ⇒ **LỌT lần đầu** (bộ lọc trùng nguồn kỳ) ⇒ thêm `test_ky_co_du_lieu_CHI_ky_co_o_phan_NGAY` ⇒ 1 (`CHUOI-D-09`). **17/17 bị bắt** (sau vá lỗ bài); mã trả nguyên.

## 4 · Giả định CHƯA đo ở GCP
| # | Giả định | Lộ ở |
|---|---|---|
| G-12 | `run jobs describe --format=json` khuôn v1 Job (đọc bằng tìm khoá mọi độ sâu) | 12: mục "job …" ĐỎ dù console đúng |
| G-13 | nhật ký job: `resource.type="cloud_run_job"` · `labels.execution_name`; stdout ⇒ `textPayload` | "nhật ký · dòng CHUOI_KQ" ĐỎ sau 8 lần đọc |
| G-14 | `executions list` mang `metadata.creationTimestamp` · `status.succeededCount` | "lần … XONG thành công" ĐỎ dù console Succeeded |
| G-15 | job ra được Cloud SQL (Auth Proxy, như web G-8) + có `CLOUD_RUN_EXECUTION` | lần ⛔ thành công / `doc_lai` ≠ lần này |
| G-16 | 2 GiB đủ (đỉnh ~800 MB một gói, tuần tự) | lần ⛔ thành công, `Memory limit exceeded` |

## 5 · Phát hiện
`SO_PHAT_HIEN_ISP-3.1_CHUOI.md` — 9 dòng; ⭐ **`CHUOI-D-08`** (202609 ⛔ có bản: engine đọc ẢNH, ⛔ kho sống — cần WO nối engine với kho) · ⭐ **`CHUOI-D-01`** (di trú trùng số với `WO-383` — orchestrator đánh lại khi gộp) · `-02` xung đột gộp chắc chắn với `isp/KQWEB` · `-04` agent vẫn đọc tệp · `-05` HD1 đo trên ảnh đóng băng.

## 6 · Kho thật
`KHONG_CHAM` — ⛔ kho THẬT, ⛔ gcloud thật, ⛔ GCP. Kho TEST riêng: `fls_test_kqc` · `fls_test_chuoi12` · `fls_test_f03_*` · scratch `fls_stg_<pid>` (cụm 5436).
