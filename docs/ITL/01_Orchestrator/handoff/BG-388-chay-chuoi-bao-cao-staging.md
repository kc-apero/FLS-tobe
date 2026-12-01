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
#   ⇒ mở LINK ⇒ F03 đã hiện "Nguồn số HD1 · HD2: [vàng] kết quả lưu ở kho lần fls-staging-chuoi-xxxxx lúc …" + "đầu vào của số: ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp" + [đỏ] "sổ ITL RỖNG · 0 dòng" (nếu 05 chưa nạp) — 11 thẻ HD2 ĐỎ "FX_CHAN <tháng>"   (nhãn đổi ở vòng sửa R1: §7)

# ④ KÝ: mở LINK ⇒ F08 "Cấu hình" ⇒ "Ký tháng" cho từng tháng trong danh sách ③ (tên ký = --nguoi-ky của ②)
#   (lần ③ ⛔ đưa bản Daily Report 3 nào — WP-C5c ĐỎ FX_CHAN ⇒ mục "Daily Report 3 · …" ĐỎ có tên)

# ⑤ CHẠY chuỗi lần 2 — mong ĐẠT
bash tools/staging/12_chay_chuoi.sh --project fp-a-project --nguoi-chay <tên.người.chạy>
#   mong: KẾT: ĐẠT (24 mục) · "Daily Report 3 · kỳ có dữ liệu / bản MỚI / ⛔ đổi  17 / 17 / 0" · gửi lại TOÀN BỘ từ "── BÁO CÁO" tới "KẾT: …" (⛔ email/mật khẩu — script ⛔ in)

# ⑥ XEM: mở LINK ⇒ F03 — dòng "Nguồn số HD1 · HD2: kết quả lưu ở kho lần <mã lần ⑤> lúc <giờ VN>" + "đầu vào của số: ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp" + "sổ ITL hiện N dòng (HD2 ⛔ đọc sổ)" hoặc [đỏ] "RỖNG · 0 dòng"; thẻ HD2 ĐẠT
#   gửi lại: 1 câu "F03 hiện kết quả lưu ở kho lần …, sổ ITL <N dòng | RỖNG>" hoặc ảnh chụp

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

## 7 · Vòng sửa sau R1 `KQ-389` — 3 NÊN SỬA đóng · 6 GHI NHẬN giữ *(R2 `KQ-390` là CUỐI)*

| | |
|---|---|
| **Phát bởi** | `fls-dev` · 2026-11-30 *(phiên cloud · cụm PG **5444**)* — vòng sửa theo lời giao orchestrator: đóng **cả 3** `NÊN SỬA` *(`CHUOI-R1-01/02/03`)*, mỗi cái một bài **chứng minh ĐỎ bằng đột biến** *(Đ5)*; `GHI NHẬN` `-04…-08` giữ nguyên, `-09` ghi lại ở §7.5 làm đầu vào cho J1 |
| **Nền** | `isp/CHUOI` @ `39173f5` ⊕ `origin/claude/bold-galileo-zukpaf` *(merge `bc78615`)*. Xung đột **CHỈ** ở `tools/dung_moi_truong_isp.sh` + `tests/test_dung_moi_truong_isp.py` *(sàn)* ⇒ giữ **CẢ HAI** changelog, sàn = thu thập THẬT cây gộp **5708** *(5647 nhánh làm việc + 5 bài `test_07` + 56 bài WO-387)* · web **694** — ⛔ xung đột nào khác |
| **Commit** | `f03cd45` *(mã + bài)* · `d9d9332` *(dòng ⭐ XEM của 12 + bài ghim)* · `e2c622a` *(sửa `test_o_loi` do lượt cổng 1 bắt + bài ghim bộ tách `pgpass`)* · BG + sổ: commit kế *(SHA ở tin nhắn bàn giao)* |

### 7.1 · Ba phát hiện — việc · đổi gì · bài · đột biến
| Mã | Đổi gì | Bài *(tên ngắn)* | Đột biến — RED |
|---|---|---|---|
| **`CHUOI-R1-01`** *(B1)* con của gói thừa hưởng `PGPASSFILE` có mật khẩu `fls_ghi` | **Hai lớp.** ⓐ `chuoi_job.sh`: ghi **hai** tệp 600 — `pgpass_doc` *(CHỈ dòng `fls_doc` = `PGPASSFILE`)* · `pgpass_ghi` *(CHỈ dòng `fls_ghi` = `FLS_PGPASSFILE_GHI`)*; bỏ `PGPASSWORD`/`PGSERVICE(FILE)` ở shell. ⓑ `chay_chuoi_kho.py`: `nap_mat_khau_ghi` đọc mật khẩu ghi vào **bộ nhớ cha rồi XOÁ tệp** *(TRƯỚC khi sinh con)*; cha nối ghi bằng `password=` *(`noi_ghi`)* — ⛔ biến, ⛔ DSN, ⛔ tệp; `env_con` = môi trường cha **trừ** họ biến mật khẩu/dịch vụ libpq *(`BIEN_CHAN_CON`: `PGPASS*` · `PGSERVICE*` · `PGSYSCONFDIR` · `PGSSL{CERT,KEY,PASSWORD}` · `PGKRB*` · `PGGSS*` · `PG_DSN_GHI` · `FLS_PGPASSFILE_GHI`)* và `PGPASSFILE` của con = **bản lọc chỉ dòng vai đọc** *(⛔ dòng `*`)* — kể cả khi người gọi vẫn truyền tệp hai vai | **`test_chuoi_job_sh_MOI_goi_con_THU_noi_bang_fls_ghi_deu_THAT_BAI__CHUOI_R1_01`**: `chuoi_job.sh` THẬT trên kho scratch qua 02 *(vai `fls_doc`/`fls_ghi` THẬT, scram)*, đầu dò `sitecustomize` trong **mọi** `python -c` = tiến trình con: nối `fls_ghi` **không đưa mật khẩu** *(libpq tự tra)* · thử mọi `[mục]` của tệp dịch vụ · quét env · quét MỌI tệp trong `TMPDIR` · `/proc/<cha>/environ`; mẫu số **12 = 11 gói + HD1** *(Đ3)* và đầu dò THẤY đường đọc *(`fls_doc` nối được 12/12 ⇒ ⛔ xanh trên tập rỗng)*. **`test_goi_con_CHI_thay_mat_khau_vai_DOC__moi_duong_env_passfile_dich_vu__CHUOI_R1_01`**: `main` thật, bắt env của 12 con khi người gọi truyền `PGPASSWORD` · `PGSERVICE(FILE)` · `PG_DSN_GHI` · `PGPASSFILE` hai vai có dòng `*` · `FLS_PGPASSFILE_GHI` ⇒ không biến nào mang, `PGPASSFILE` con chỉ dòng `fls_doc`, tệp ghi bị XOÁ, cha vẫn ghi được *(`password=`)* | **Trước sửa** *(= bản R1)*: bài thật **ĐỎ — 12/12 con `ghi_ket_noi: True` + `mk_ghi_trong_tep: True`**; bài đơn vị ĐỎ. Sau sửa, **7 đột biến đều ĐỎ**: `Z01a` con giữ `PGPASSFILE` hai vai ⇒ ĐỎ · `Z01b` bỏ `PGSERVICE` khỏi chặn ⇒ ĐỎ · `Z01c` bỏ `PG_DSN_GHI` ⇒ ĐỎ · `Z01d` ⛔ xoá tệp ghi ⇒ **2 bài ĐỎ** *(con lục được trong `TMPDIR`)* · `Z01e` cha nối ghi thiếu `password=` ⇒ 2 ĐỎ · `Z01f` tệp dịch vụ giữ mk ghi trong `TMPDIR` ⇒ 2 ĐỎ · `Z01g` cả hai lớp hỏng *(= lỗi R1)* ⇒ 2 ĐỎ |
| **`CHUOI-R1-02`** *(A1)* nhãn F03 *"kho lần X"* xanh nhưng đầu vào = ảnh đóng băng + config; 11/11 ĐẠT dù `fls_itl` = 0 | `cong_hd`: nhãn = *"kết quả chạy chuỗi lưu ở kho: lần X lúc Y · **đầu vào của số: ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp** · sổ ITL trong kho: **n dòng** / **0 dòng (RỖNG)** / ⛔ đọc được"*; `nguon_so` THÊM `dau_vao` + `so_dong_itl` *(đếm TỪ KHO; bảng vắng ⇒ `None`, ⛔ đoán 0 — Đ3)*; F03: chip **VÀNG `warn`** *(⛔ xanh `ok` = khẳng định đã đo)*, sổ RỖNG ⇒ chip **`crit` "sổ ITL RỖNG · 0 dòng"**, có dòng ⇒ *"sổ ITL hiện N dòng (HD2 ⛔ đọc sổ)"*. Dòng ⭐ XEM cuối BÁO CÁO của 12 nói cùng chữ *(Đ2, pin bằng bài)* | `test_cong_hd_kho_co_lan_thi_NGUON_KHO…` *(nhãn nguyên văn)* · `test_nhan_kho_DEM_so_dong_itl_tu_KHO__co_so…` *(0 dòng **và** 3 dòng `fls_itl` THẬT — hai chiều Đ3)* · `test_tuyen_gates_HAI_NHANH…` · web: `test_F03_vm_nhanh_KHO…` *(+ lớp chip: ⛔ `ok`, có `warn` + `crit`)* · `test_F03_nhan_kho_so_ITL_khac_0_va_None…[so_co_dong · so_khong_doc_duoc]` · Chromium 390 px · `test_dung_tu_trong_ra_DAT…` *(dòng XEM)* | **Trước sửa**: 7 bài ĐỎ. Sau sửa **7 đột biến ĐỎ**: `Z02a` chip lại `ok` ⇒ 4 ĐỎ · `Z02b` nhãn lại *"kho lần X"* ⇒ 3 ĐỎ · `Z02c` đếm cứng 0 ⇒ ĐỎ *(3 ≠ 0)* · `Z02d` ⛔ vẽ chip RỖNG ⇒ 2 ĐỎ · `Z02e` bỏ *"(RỖNG)"* ⇒ 2 ĐỎ · `Z02f` bỏ câu *"đầu vào của số"* ⇒ 3 ĐỎ · `Z02g` dòng XEM lại nhắc nhãn cũ ⇒ ĐỎ |
| **`CHUOI-R1-03`** *(B1)* 12 gọi `projects add-iam-policy-binding`/`get-iam-policy` mà ⛔ bật `cloudresourcemanager` | `12`: ① bật **ba** API *(`APIS_12`: run · logging · **cloudresourcemanager**)*, mục API đếm **/ 3**; ③ qua `iam_thu_lai` *(≤ 4 lần khi `SERVICE_DISABLED` — API vừa bật chưa lan truyền, như 07)*; BÁO CÁO: `get-iam-policy` ⛔ nuốt lỗi ⇒ mục *"SA có cloudsql.client"* ĐỎ phải NÊU nguyên nhân *("⛔ đọc được chính sách IAM project — **SERVICE_DISABLED cloudresourcemanager.googleapis.com**")*, ⛔ `None (mong True)`. Giả `gcloud_gia.py`: mô hình **CRM tắt** cho MỌI `projects …` *(`crm_tat`: Gcp của bài 12 đặt MẶC ĐỊNH; `api_tre`; `crm_khong_bat` = ① ⛔ bật được)* | `test_gia_CRM_tat_thi_lenh_projects_DO_SERVICE_DISABLED…` · `test_12_tu_BAT_cloudresourcemanager_o_buoc_1_va_dem_API_3` *(xuất phát từ CRM TẮT — Đ3)* · `test_12_CRM_vua_bat_chua_lan_truyen_thi_THU_LAI_roi_DAT` · `test_12_khong_bat_duoc_CRM_thi_DO_NOI_NGUYEN_NHAN__khong_phai_None` · `test_12_kiem_khi_CRM_tat_thi_muc_SA_DO_noi_nguyen_nhan` | **Trước sửa**: 4 bài ĐỎ *(script cũ + giả mới)*. Sau sửa **5 đột biến ĐỎ**: `Z03a` bỏ CRM khỏi ① ⇒ 2 ĐỎ · `Z03b` ③ ⛔ thử lại ⇒ ĐỎ · `Z03c` lại nuốt lỗi `get-iam-policy` ⇒ 2 ĐỎ · `Z03d` giả ⛔ mô hình CRM tắt ⇒ 4 ĐỎ · `Z03e` mục API đếm lại ⛔ kể CRM ⇒ 2 ĐỎ |

**Tổng: 21 đột biến · 21 BẮT · 0 LỌT** *(19 ở bảng trên + `Z01h` bỏ bước bỏ chú thích `#` · `Z01i` ⛔ hiểu ký tự thoát `\\` của bộ tách dòng `pgpass` — cùng bài ghim `test_tach_dong_pgpass_…`)* *(runner từ chối mẫu khớp ≠ 1 lần; `sha256` các tệp trước = sau mỗi lượt — "TRẢ NGUYÊN: ĐÚNG")*. Đột biến chạy lại trên mã bài CUỐI *(sau khi đổi đầu dò sang điểm nối nhúng sẵn — cổng `test_khong_file_test_nao_doc_PG_DSN_truc_tiep` bắt bài đọc `PG_DSN` trực tiếp, đã sửa)*.

### 7.2 · Sàn *(thu thập THẬT, ⛔ cộng tay)*
`5708` *(sau gộp nhánh làm việc)* → **`5719`** = + **11** bài: `test_12_chay_chuoi` **+8** *(2 cách ly vai ghi · 1 bộ tách `pgpass` · 5 CRM)* · `test_ket_qua_chuoi` **+1** · `test_f03_nguon_so` **+2** *(tham số hoá)*; bài ghim dòng ⭐ XEM *(Z02g)* thêm vào bài CÓ SẴN ⇒ 0 bài mới. `tests/web` `694` → **`696`**. Sàn cũ *(R1)*: `5546` / `694` — chênh `5546 → 5708` là nhánh làm việc `isp/OR` +109 · `isp/THANG` +53 và 5 bài `test_07` của STG-WEB. Sàn + bài ghim `test_S0_R2_03_hang_mau_so_khai_MOT_cho` đổi **cùng commit** với bài thêm *(`f03cd45` 5718 → `e2c622a` 5719)*.

### 7.3 · Cổng *(cụm 5444)*
| Lệnh | Kết quả |
|---|---|
| `--duong-nen --cong 5444` **lượt 1** @ `d9d9332` | `KẾT: ĐỎ` — 7 phép môi trường ĐẠT · web **3 = 3** ĐẠT *(696 bài)* · toàn bộ `13 failed, 5689 passed, 2 xfailed, 14 errors` ⇒ 29 ≠ 28: **THÊM 1** node `tests/canon/test_o_loi.py::test_CHI_MOT_BAN_KHAI_trong_ca_he` — cổng CÓ SẴN bắt mã của vòng này *(chuỗi `startswith("#")` trong `tools/chay_chuoi_kho.py`, luật "một bản khai" ô lỗi)* ⇒ sửa ở `e2c622a` *(+ bài ghim bộ tách `pgpass`, đột biến `Z01h`/`Z01i` bắt)* |
| **`--duong-nen --cong 5444` lượt 2** @ `e2c622a` *(MỘT lần, một mình)* | **`KẾT: ĐẠT`** — toàn bộ `12 failed, 5691 passed, 2 xfailed, 14 errors in 2049.82s` ⇒ **28 = 28** node id *(XFAIL 2 = 2 · thêm **0** · bớt **0** · chạy **5719** ≥ 5719 · skipped 0 · deselected 0)* · `tests/web` `3 failed, 693 passed` ⇒ **3 = 3** *(chạy **696** ≥ 696)* · 7 phép môi trường ĐẠT *(28/28 di trú · `pg_verify` 29 bảng/view · lint 11 kept · HD1 `chay 9845 / co 9967` · `fls_itl` = 0)* ⇒ **0** bài mới của vòng này trong tập đỏ |
| bài của vòng + lân cận *(trước cổng)* | `test_12_chay_chuoi` **40 passed** *(39 + bài tách `pgpass`)* · `test_ket_qua_chuoi` + `test_f03_nguon_so` **24 passed** · 15 tệp lân cận *(`/gates` · `doc_cong` · staging 03/05/07/08 · F03 · `test_khong_ai_tro_lai_kho_that`)* **396 passed** *(+ cổng `test_khong_file_test_nao_doc_PG_DSN_truc_tiep` bắt đầu dò đọc `PG_DSN` trực tiếp ⇒ đã sửa, xanh)* |
| `lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 49 tuyen` |
| `quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 35/35 nut` |
| `kiem_tai_lieu.py` | `✅ cong tai lieu DAT — … (576 file, 3319 bang, 1018 o ngay, 107 ma QD)` *(chạy trên bản có đủ §7 + sổ v0.3)* |
| `khop_owner.py --kiem` · `kiem_so_song.py` | ⛔ chạy lại — `ĐỎ CÓ SẴN` `CHUOI-D-07` *(⛔ do WO-387, ⛔ do vòng này)* |

### 7.4 · ⚠ Chữ chủ thấy đã đổi *(đọc trước khi chạy ③ · ⑤ · ⑥ của §⭐ ở đầu BG)*
- F03 không còn hiện *"kho lần …"* trần mà: **`Nguồn số HD1 · HD2: [vàng] kết quả lưu ở kho` lần `<mã>` lúc `<giờ VN>` · … · `đầu vào của số: ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp`** rồi **`[đỏ] sổ ITL RỖNG · 0 dòng`** *(kho chưa nạp 05)* hoặc *"sổ ITL hiện N dòng (HD2 ⛔ đọc sổ)"*. ⇒ ở ③ · ⑥ gửi lại câu *"F03 hiện kết quả lưu ở kho lần …"* + số dòng sổ ITL.
- 12 ① bật **3** API; BÁO CÁO mục API *"(đếm / 3)"* *(còn **24** mục có `mong`; ⛔ đổi)*.
- Gói con ⛔ còn đường tới mật khẩu ghi qua libpq/biến/tệp — ⚠ xem §7.5 *(giới hạn còn lại)*.

### 7.5 · `GHI NHẬN` `-04…-09` — giữ, ghi lại làm đầu vào cho **J1** *(ISP v3.2.2 Step 9 — ⛔ làm ở đây)*
- **Giới hạn còn lại của `-01` *(thêm — Đ1: đo bằng `grep` mã, ⛔ phủ định suông)***: hôm nay con của gói là MÃ REPO ⇒ ⛔ khai thác được. Nhưng cách ly ở đây chặn đường **thừa hưởng** *(biến · `PGPASSFILE` · tệp dịch vụ · tệp trong `TMPDIR` · `/proc/<cha>/environ`)* — ⛔ chặn **đường chủ động cùng uid**: con vẫn gọi được `lay_bi_mat.py fls-staging-pg-fls_ghi` *(SA `fls-staging-app` có `secretAccessor` trên CẢ HAI bí mật — bước 01 — và token SA có sẵn ở metadata server của Cloud Run)* hoặc đọc bộ nhớ cha. Với J1 *(bước agent do MÔ HÌNH điều khiển trong cùng khuôn)* ⇒ **danh tính/ảnh riêng cho tiến trình agent** *(SA không có `secretAccessor` trên `fls_ghi`)*, ⛔ chỉ lọc môi trường.
- **`-09` J1** *(R1 đối chiếu; vòng này: `-01` + `-03` đã sửa ⇒ điều kiện (f) đủ — chờ R2 xác nhận)*: **(a)** `ghi_lan` ghi MỘT lần SAU khi xong ⇒ ⛔ trạng thái `CHO→CHAY→XONG|LOI` khi bị kill/OOM/`task-timeout`; `fls_ghi` bị thu UPDATE ⇒ `0030` cần bảng **SỰ KIỆN chỉ-thêm** *(mỗi chuyển trạng thái một dòng)*, ⛔ chép `0028` y nguyên. **(b)** AC23: ảnh job = ảnh web có `COPY tests/fixture` *(`Dockerfile:51` — ảnh ĐÁP ÁN)* + uid chung *(giới hạn trên)* ⇒ J1-5 *"mở `tests/fixture/**`/đáp án ⇒ ĐỎ"* ⛔ thoả với ảnh này ⇒ cần ảnh riêng hoặc tiến trình ⛔ chung hệ tệp. **(c)** "lần mới nhất" **toàn cục** *(`doc_lan_moi_nhat` · `executions list` theo `creationTimestamp`)* ⇒ hai lô cùng lúc nhận nhầm lần ⇒ mã lần theo `lo_id` + đọc theo lô. **(d)** `--task-timeout=1800s`/`--memory=2Gi` đo cho 11 gói ~45 s CPU, ⛔ đo cho A1→A4 gọi mô hình; SA cần `aiplatform.user` *(06)* — BÁO CÁO 12 ⛔ đo vai ấy; thời gian/bộ nhớ ⛔ đo ở GCP *(G-16)*. **(e)** `0030` kế `0029` ⇒ `CHUOI-D-01` *(đánh lại số `WO-383`/`WO-387`)* phải xong TRƯỚC. **(f)** `12_chay_chuoi.sh --lo` sửa CHÍNH script này ⇒ `-03` xong trước — **đã xong ở vòng này**; ⚠ `iam_thu_lai`/`APIS_12`/`PIAM_LOI` là chỗ nối khi thêm cờ.
- `-04` *(`ghi_lan` ⛔ bài ép lỗi giữa giao dịch)* · `-05` *(Z11/Z15)* · `-06` *(Z3/Z7/Z14)* · `-07` *(changelog `23/21`)* · `-08` *(`--nguoi-chay` nhận `@`)*: **giữ `GHI NHẬN`** — ⛔ chạm vòng này *(R2 là cuối; ⛔ mở rộng phạm vi)*.

## 8 · Sửa tích hợp sau R2 `KQ-390` — gộp `RI9` + `KQWEB` vào `isp/CHUOI` *(orchestrator 30/11 — R2 cuối ĐẠT 0 · 0 trên `8c53b83`; nhánh làm việc đã đi tiếp tới `ad55a29`)*

| | |
|---|---|
| **Phạm vi** | **HẸP** — chỉ tích hợp; ⛔ đổi hành vi WO-387. Chủ trì: orchestrator xác minh bằng cổng đầy đủ trên cây gộp THẬT |
| **Làm** | `git merge --ff-only origin/…/CHUOI` ⇒ `8c53b83` · `git merge origin/claude/bold-galileo-zukpaf` *(`ad55a29` = nhánh làm việc + `isp/RI9` R0 + `isp/KQWEB`)* ⇒ **16 tệp xung đột** *(đúng số orchestrator báo)* ⇒ merge commit **`a15c15a`** |
| **Đánh lại số di trú** | `0028_ket_qua_chuoi.sql` ⇒ **`0029_ket_qua_chuoi.sql`** *(`git mv`; nội dung SQL ⛔ đổi — chỉ lời chú thích đầu tệp nói "đã đánh lại số"; chưa kho nào áp)*. `0028_ket_qua_agent.sql` của KQWEB **giữ nguyên**, cùng mọi chỗ nhắc nó. Nơi nhắc `0028` của CHUOI đã đổi: `schema.py` ×2 · `bang_tuyen.py` · `ket_qua_chuoi.py` ×2 · `test_ket_qua_chuoi.py` ×2 · `12_chay_chuoi.sh` · `02_di_tru_phan_quyen.sh` · `02b_phan_quyen.sql` · `tools/staging/README.md` · changelog 08 *(hàng WO-387)* · lời chú thích `test_ban_do_*` · tiêu đề `CHUOI-D-01` giải quyết *(đánh số lại lúc gộp)* |
| **Cổng cuối** | `--duong-nen --cong 5444` **MỘT lần, một mình**: **`KẾT: ĐẠT`** *(chi tiết §8.4)* |

### 8.1 · 16 tệp xung đột — cách giải *(luật: giữ CẢ HAI phía; ⛔ nuốt bảng/tuyến/quyền của bên nào)*
| Tệp | Giải |
|---|---|
| `fls/db/schema.py` *(3 khối)* | giữ **cả hai** cụm bảng — `fls_agent_vong`/`fls_agent_goi` *(KQWEB, `0028`)* rồi `fls_chuoi_lan`/`fls_chuoi_cong` *(CHUOI, `0029`)* — ở khai bảng · `TABLES` · danh sách BẢNG; dòng đầu **22 ⇒ 24** bảng *(+ 7 view; có cổng canh ở `test_ban_do_tang`)* |
| `fls/db/erd_policy.py` · `fls/api/bang_tuyen.py` | giữ cả hai nhóm *(đảo/đảo: `soi_bang_tuyen` **51/51** = 49 của CHUOI + 2 tuyến `agent` của KQWEB)* |
| `tools/sinh_ban_do_tang.py` | giữ cả bốn bảng ở bảng khai tầng 7 hạ tầng |
| `tools/staging/02_di_tru_phan_quyen.sh` *(5 khối)* · `sql/02b_phan_quyen.sql` | **loại trừ `R_GHI_THIEU_DML` = CẢ hai cụm** *(`$CHI_THEM_SQL,$CHUOI_SQL`)* · vòng kiểm quyền/UPDATE/DELETE lặp trên **cả bốn bảng** · BÁO CÁO 12 mục mới *(4 bảng × 3)* · nhãn *"trừ fls_itl, fls_migration, 2 sổ agent, 2 sổ kết quả chuỗi"* · 02b: hai `REVOKE UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER` *(2c' agent · 2c'' chuỗi)* — ⛔ một câu `REVOKE` nào của KQWEB mất |
| `tests/staging/test_02_di_tru_phan_quyen.py` | giữ cả sáu phép phá *(3 của agent + 3 của chuỗi)* · nhãn khớp bản mới |
| `tests/test_ban_do_khau.py` · `tests/test_ban_do_tang.py` | số đếm đặt **bằng đo**: thực thể **31** *(27 nền + 2 + 2)* · FK **27** *(25 + 1 KQWEB `fls_agent_goi.vong_id` + 1 CHUOI `fls_chuoi_cong.lan_id`)* |
| `tools/staging/README.md` | giữ cả hàng **11** *(đẩy kết quả agent — KQWEB)* lẫn hàng **12** *(chạy chuỗi — CHUOI)* |
| `docs/ITL/03_Dev/08_CHANGELOG_RELEASE.md` | giữ cả hai nhóm hàng; hàng WO-387 sửa `0028_ket_qua_chuoi` ⇒ `0029` |
| `tools/dung_moi_truong_isp.sh` · `tests/test_dung_moi_truong_isp.py` *(sàn)* | giữ **cả hai** changelog; sàn = thu thập THẬT *(§8.3)* |
| `docs/ITL/02_BA/05_DATA_DICTIONARY_ERD.md` · `…/Ban-do-Kien-truc-7-Tang.html` · `tests/golden/ddl.sql` | ⛔ **gộp tay** — lấy một phía cho hết dấu xung đột rồi **sinh lại bằng công cụ** *(§8.2)* |

### 8.2 · Hiện vật sinh lại bằng công cụ *(⛔ gộp tay)*
`python -m fls.db.erd_export --write` · `python tools/sync_erd_doc.py docs/ITL/02_BA/05_DATA_DICTIONARY_ERD.md` · `python tools/sinh_ban_do_tang.py` · `pytest tests/db/test_schema_fls_itl.py --update-golden` *(golden DDL +45 dòng: 4 bảng + trigger)*. **Chạy lại cả bốn lần nữa SAU commit ⇒ `git status` = 0 dòng** *(hiện vật ổn định, ⛔ trôi)*. Đo kho scratch: **29/29** di trú áp trên kho SẠCH *(kho cũ đã áp `0028`-chuỗi bị `DROP`/`CREATE` lại — kho riêng cụm 5444, `fls_itl` = 0)* · `python -m fls.db.pg_migrate` ⇒ `da ap 29 migration: [1…29]` · `pg_verify: khop` **0 lệch** · chạy lại ⇒ `khong co gi de ap` · `pg_verify` **31 bảng/view** *(24 + 7)*.

### 8.3 · Sàn *(thu thập THẬT cây gộp, ⛔ cộng tay)*
`ad55a29` = **5873** *(web 693)* ⇒ cây gộp `pytest --collect-only` = **`5944`** *(web **`699`**)*. So **tập node id** ba cây *(`ad55a29` · `8c53b83` · cây gộp, `-o addopts= --collect-only -q`)*: ⛔ bài nào của CHUOI bị mất; chênh với hợp hai nhánh chỉ gồm **3** bài `test_mo_hinh_that::test_doc_json_tra_loi__chu_thua__DO` *(nhánh làm việc đã thay ở `WO-379` A204-07 — ⛔ do CHUOI)* và id tham số mang **đường dẫn tuyệt đối** *(đổi theo thư mục, cùng số bài)*. Sàn + bài ghim `test_S0_R2_03_hang_mau_so_khai_MOT_cho` đổi cùng commit.

### 8.4 · Cổng *(cụm 5444)*
| Lệnh | Kết quả |
|---|---|
| bài cách ly `CHUOI-R1-01` sau gộp *(`test_12_chay_chuoi` + `test_f03_nguon_so` + `test_02_di_tru_phan_quyen` + `test_11_day_ket_qua_agent`)* | **157 passed** — gồm `test_chuoi_job_sh_MOI_goi_con_THU_noi_bang_fls_ghi_deu_THAT_BAI` *(**12/12** con = 11 gói + HD1 ⛔ nối được `fls_ghi`; con DR3 dùng CHÍNH `env_con` ⇒ cùng luật)* + 02 phủ **cả bốn** sổ chỉ-thêm *(`test_02` 6 phép phá: UPDATE/DELETE lọt ⇒ ĐÚNG mục ĐỎ; mất INSERT ⇒ ĐỎ)* |
| **`--duong-nen --cong 5444`** @ `a15c15a` *(MỘT lần, một mình)* | **`KẾT: ĐẠT`** — toàn bộ `12 failed, 5916 passed, 2 xfailed, 14 errors in 2321.82s` ⇒ **28 = 28** node id *(XFAIL 2 = 2 · thêm **0** · bớt **0** · chạy **5944** ≥ 5944 · skipped 0 · deselected 0)* · `tests/web` `3 failed, 696 passed` ⇒ **3 = 3** *(chạy **699** ≥ 699)* · 7 phép môi trường ĐẠT *(**29/29** di trú · `pg_verify` **31** bảng/view · lint 11 kept · HD1 `chay 9845 / co 9967` · `fls_itl` = 0)* |
| `python -m fls.db.pg_migrate` | `da ap 29 migration` rồi `khong co gi de ap` · `pg_verify: khop` *(0 lệch)* |
| `lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 51 tuyen` |
| `quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `kiem_thuyet_minh.py` | `35` nút đọc được từ mã *(cổng ĐẠT)* |
| `kiem_tai_lieu.py` | `✅ cong tai lieu DAT — … (590 file, 3386 bang, 1030 o ngay, 107 ma QD)` *(trên bản có đủ §8)* |
| lưu ý | một lượt chạy HỖN HỢP *(7 tệp, trước cổng)* có 1 `ERROR` ở fixture `test_KHOI_KHO_doc_ra_DUNG_cong_HD2_cua_TEP` — **⛔ tái hiện** khi chạy riêng *(18 passed)* · cùng `tests/db` *(139 passed)* · ⛔ có trong cổng đầy đủ *(thêm 0)*; ghi lại, ⛔ coi là xong |
