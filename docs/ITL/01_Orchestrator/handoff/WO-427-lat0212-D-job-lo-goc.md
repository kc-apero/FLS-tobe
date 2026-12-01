# WO-427 — Lát 02/12 · Làn D · Job `fls-staging-lo` + kích từ web + CLI `chay_lo_goc.py` (J1 · J2 · AX7 · B1 dùng lại R0)

| | |
|---|---|
| **Trạng thái** | `MO` — 01/12 19:30 UTC |
| **Phát bởi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-dev` làn HẠ TẦNG — Sonnet 5.5 · effort high · nhánh `isp/D0212` → `claude/bold-galileo-zukpaf-isp/D0212` · cổng PG **5437** |
| **Dải phiếu** | `BG-428` · `KQ-429` (R1) · `KQ-430` (R2) |
| **Đọc trước** | `LAT-0212-luat-chung.md` · `fls/nap_csv/khuon_anh_xa.py` · `tools/chay_ri_thang.py` (TRỌN: `chay` · `CanhDoc` · `cho_phep` · `dung_ncc_that`) · `tools/ri_thang.py` · CHUOI: `tools/staging/app/chuoi_job.sh` · `tools/staging/12_chay_chuoi.sh` · `tools/chay_chuoi_kho.py` · `tests/staging/test_12_chay_chuoi.py` · `tests/staging/gcloud_gia.py` · `tools/staging/01_dung_staging_gcp.sh` · `03_dung_app.sh` · `07_link_web.sh` · `app/lay_bi_mat.py` |

## Việc
1. **`tools/chay_lo_goc.py` — CLI (mốc M1, làm TRƯỚC)**: chế độ thư mục `--thu-muc <dir> --ky YYYY-MM --ra <dir> [--anh-xa <json>…] [--kho-truoc <dir>] [--that --mo-hinh sonnet|opus]`: mỗi tệp ⇒ `nhan_khuon.nhan` ⇒ `RI_KHOP` chép · `DA_DUYET` `chuan_hoa` (đối chiếu ĐỎ ⇒ dừng, luật có tên) · `KHUON_MOI` ⇒ `de_xuat` ⇒ ghi `DE_XUAT_<tệp>.json` vào `--ra`, exit 3 *"chờ duyệt"* ⇒ đủ RI ⇒ gọi `chay_ri_thang.chay` trên thư mục RI (cách ly `CanhDoc` giữ nguyên). Chế độ kho `--lo-id N --buoc de_xuat|chay` qua `fls.repo.lo_repo` (làn C): đọc tệp `goc` vào thư mục tạm 700, ghi `ri`/`ra` + sự kiện. Hàm làn A/B/C chưa có ⇒ giả ĐÚNG chữ ký (bảng ở luật chung).
2. **Quyết chủ D3:** thiếu H1000/PLT mà ⛔ có bản trước ⇒ **CẢNH BÁO có tên, vẫn ra ITL/CCR** (hai họ ⛔ vào ô ITL nào — `RI9-04`). Sửa HẸP ở `ri_thang.lap_lo`/`chay_ri_thang` sau một cờ (`--cho-thieu h1000,plt` — mặc định giữ hành vi R0), cờ do `chay_lo_goc` bật; bài R0 hiện có giữ xanh.
3. **Job**: `tools/staging/app/lo_job.sh` (khuôn `chuoi_job.sh`: hai `pgpass`, Auth Proxy, bí mật từ Secret Manager; THÊM khoá `fls-staging-openrouter-key` ⇒ biến `OPENROUTER_API_KEY` CHỈ cho tiến trình python) ⇒ `python tools/chay_lo_goc.py --lo-id "$FLS_LO_ID" --buoc "$FLS_BUOC" [--that --mo-hinh sonnet]`. `tools/staging/13_job_lo.sh` (khuôn `12_chay_chuoi.sh`): `run jobs deploy fls-staging-lo` cùng ảnh web · IAM: SA web được chạy-có-ghi-đè ĐÚNG job này · SA job `secretAccessor` trên khoá OpenRouter · báo cáo `mong`/đo.
4. **`fls/agent/goi_job.py`** — `goi_job(lo_id, buoc)`: token từ máy chủ metadata ⇒ `POST https://run.googleapis.com/v2/projects/{p}/locations/{r}/jobs/{job}:run` ghi đè env `FLS_LO_ID`/`FLS_BUOC`; cấu hình từ env `FLS_STG_PROJECT` · `FLS_STG_REGION` · `FLS_JOB_LO`; thiếu ⇒ `ChuaCauHinhJob` (làn C trả 503). Thêm ba env vào dịch vụ web (`03_dung_app.sh`/`07_link_web.sh`).
5. Bài: `tests/staging/test_13_job_lo.py` với `gcloud_gia.py` · bài `goi_job` với máy chủ HTTP giả · bài CLI thư mục đầu-cuối trên fixture tổng hợp (GIẢ, 0 đồng).

## AC
- **AC-D1 (M1, hạn 05:00 VN)** `python tools/chay_lo_goc.py --thu-muc <fixture tệp gốc + RI FPS> --anh-xa <json> --ky 2026-09 --ra /tmp/x` ⇒ `KẾT: ĐẠT` + `ITL_ADJUST_2026-09.csv` + `CCR_2026-09.csv` (GIẢ). Báo NGAY cho orchestrator khi đạt.
- **AC-D2** `KHUON_MOI` ⇒ exit 3 + tệp đề xuất; ĐỎ đối chiếu ⇒ exit 2 + luật.
- **AC-D3** `13_job_lo.sh` trên gcloud GIẢ: đúng lệnh deploy + IAM hẹp (bài đếm vai = đúng 1 job); ⛔ khoá trong argv/log.
- **AC-D4** `goi_job` gửi đúng URL + ghi đè; thiếu env ⇒ `ChuaCauHinhJob`.
