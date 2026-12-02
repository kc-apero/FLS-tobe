# BG-428 — bàn giao `WO-427` · Lát 02/12 · làn D · CLI `chay_lo_goc.py` + Job `fls-staging-lo` + `goi_job`

| | |
|---|---|
| **Thuộc** | `WO-427` (lát 02/12 · làn D hạ tầng) |
| **Phát bởi** | `fls-dev` làn HẠ TẦNG · phiên con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-test` (R1 → `KQ-429`; R2 → `KQ-430`) |
| **Nhánh** | `isp/D0212` → `claude/bold-galileo-zukpaf-isp/D0212` · nền `NEN` @ `9dc345f`, đã gộp `A0212` @ `ba703d1` · `B0212` @ `4577b18` · `C0212` @ `541ca46` |
| **Kho thật · GCP thật** | `KHONG_CHAM` — 0 lần chạm kho thật, 0 lệnh `gcloud` thật (gcloud GIẢ có trạng thái); cụm PG riêng cổng **5437** |
| **Hạn bàn giao** | 03:45 UTC 02/12 (hạn mới do orchestrator) |

**Một câu:** `python tools/chay_lo_goc.py --thu-muc … --ky … --ra …` (hoặc `--lo-id N --buoc de_xuat` hoặc `chay` ở chế độ kho) đi từ tệp gốc đến
`ITL_ADJUST_<kỳ>.csv` + `CCR_<kỳ>.csv` bằng `nhan_khuon` → `de_xuat`/`chuan_hoa` → `chay_ri_thang`; Cloud Run Job `fls-staging-lo` chạy đúng lệnh đó;
web kích Job bằng `fls.agent.goi_job`.

## A · Việc đã làm (AC)

| AC | Kết | Bằng chứng (bài) |
|---|---|---|
| **AC-D1** (M1) | **ĐẠT** — hai lượt: GIẢ và THẬT | GIẢ: `test_chay_lo_goc.py::test_ac_d1_*` (gốc bank + RI FPS ⇒ `KẾT: ĐẠT`, ITL 40 dòng = 40 dòng bank gốc, CCR). THẬT: `test_chay_lo_goc_pg.py` — hàm THẬT làn A (`nhan`, `chuan_hoa`) · B (`de_xuat`) · C (`lo_repo` + di trú `0030`) trên PG thật: `de_xuat` ⇒ duyệt CHÍNH bản đề xuất ⇒ `chay` ⇒ ITL 1+40 dòng; và với bản ánh xạ viết tay của A: Σ PS Nợ và Σ PS Có = Σ tệp gốc (Decimal, đọc lại độc lập, mẫu số Σ > 0) |
| **AC-D2** | **ĐẠT** | `KHUON_MOI` ⇒ exit 3 + `DE_XUAT_<tệp>.json` (đủ `KHOA_BAN`), ⛔ chạy engine; đối chiếu ĐỎ ⇒ exit 2 + tên luật (`R-ANHXA-05`, `R-ANHXA-07`) + tên tệp, ⛔ ITL |
| **AC-D3** | **ĐẠT** (trên gcloud GIẢ) | `test_13_job_lo.py`: deploy đúng cờ · lệnh GHI ⊆ tập cho phép · vai chạy-có-ghi-đè gán ĐÚNG 1 lần, ở MỨC JOB (`job_iam` đúng 1 vai · 1 thành viên; mức dự án chỉ `cloudsql.client`) · ⛔ khoá trong argv · log · biến job · 9 phép phá ⇒ ĐÚNG tập mục ĐỎ |
| **AC-D4** | **ĐẠT** | `test_goi_job.py` (máy chủ HTTP giả): `POST /v2/projects/{p}/locations/{r}/jobs/{job}:run`, Bearer từ metadata, ghi đè đúng `FLS_LO_ID` · `FLS_BUOC`; thiếu một trong ba biến ⇒ `ChuaCauHinhJob` nêu tên biến (3/3 biến), 0 byte ra mạng |
| D3 (quyết chủ) | **ĐẠT** | `lap_lo(cho_thieu=)` + `dung_dau_vao(cho_rong=)`; mặc định = R0 nguyên (bài R0 135 xanh); `W-THIEU-01` có tên họ + `RI9-04` |

## B · Tệp

| Tệp | Việc |
|---|---|
| `tools/chay_lo_goc.py` *(mới)* | CLI hai chế độ (thư mục / kho) · `HamLan` + `HAM` · `LO_REPO` · `KET_NOI` tiêm được · `phan_loai` · `kiem_hop_dong_de_xuat` · `ky_tu_lo` · `xoa_pgpass` |
| `tools/ri_thang.py` · `tools/chay_ri_thang.py` | cờ D3 `--cho-thieu` (mặc định rỗng = R0); `HO_CHO_THIEU = (h1000, plt)`; `dung_dau_vao(cho_rong=)` |
| `fls/agent/goi_job.py` *(mới)* | `goi_job(lo_id, buoc)` · `ChuaCauHinhJob` · `LoiGoiJob` — thư viện chuẩn (hợp đồng tầng cấm `fls.agent` import db/repo/api) |
| `tools/staging/app/lo_job.sh` *(mới)* | điểm vào Job (khuôn `chuoi_job.sh`): 1 tệp pgpass hai vai, xoá sau khi python mở 2 kết nối; khoá OpenRouter CHỈ khi `FLS_LO_THAT=1`, CHỈ trong env tiến trình python |
| `tools/staging/13_job_lo.sh` *(mới)* | deploy Job · IAM hẹp mức job · `secretAccessor` trên đúng khoá OpenRouter · BÁO CÁO có `mong` |
| `tools/staging/07_link_web.sh` | thêm `FLS_STG_REGION` · `FLS_JOB_LO` (cùng `FLS_STG_PROJECT` có sẵn) cho `goi_job`; đặt TRƯỚC `FLS_IAP_AUD` (bài 07 pop biến cuối) |
| `tests/staging/gcloud_gia.py` | thêm `run jobs add-iam-policy-binding` · `run jobs get-iam-policy` · `iam roles describe` · `iam service-accounts add-iam-policy-binding` |
| `tests/staging/test_iam_dieu_kien.py` | khai `13_job_lo.sh` ở `KHAI_BINDING_DU_AN` (bản khai tập trung — bài chính nó đòi) |
| `tests/agent/ham_lan_gia.py` · `chay_lo_goc_gia.py` | hàm làn A/B GIẢ đúng chữ ký + vỏ chạy tiến trình riêng (cách ly `CanhDoc` thật) |

## C · Bài (số mới · ĐỎ trước)

| Tệp bài | Số | ĐỎ trước |
|---|---|---|
| `tests/agent/test_chay_lo_goc.py` | 46 | `ModuleNotFoundError: chay_lo_goc` trước khi có mã; bài kho bắt được lỗi thật `a.ky=None` ngay lần chạy đầu |
| `tests/agent/test_chay_lo_goc_pg.py` | 7 | bài viết sau khi nối hàm thật; bắt 3 lệch hợp đồng (mục G) |
| `tests/agent/test_goi_job.py` | 18 | viết cùng mã (⛔ có lượt ĐỎ riêng); ĐỎ chứng minh bằng 5 đột biến |
| `tests/staging/test_13_job_lo.py` | 51 | viết cùng mã; số mục `mong` sai ở lần chạy đầu (đoán 23, đo 20) ⇒ sửa bản khai; ĐỎ chứng minh bằng đột biến |
| Tổng mới | **122** (sau vòng sửa R1 và R2; bàn giao đầu là 90) | |

## D · Đột biến chứng minh ĐỎ (phá nguồn, chạy, xem cắn, trả nguyên)

| Đột biến | Bài ĐỎ |
|---|---|
| CLI bỏ `--cho-thieu` · `cho_rong` luôn False · `lap_lo` luôn `R-MUON-01` | 6 · 5 · 7 |
| CLI bỏ dừng khi đối chiếu ĐỎ · `KHUON_MOI` vẫn chạy engine | 1 · 1 |
| `goi_job`: đổi `:run` · bỏ Bearer · thêm `args` vào ghi đè · lời lỗi mang `message` · bỏ kiểm tên | 1 · 1 · 1 · 1 · 1 |
| `13`: IAM ở mức dự án · bỏ IAM job · khoá vào env job | ≥ 1 mỗi cái (mỗi lần có bài ĐỎ) |
| `lo_job.sh`: đọc khoá cả khi GIẢ · khoá qua argv · bỏ kiểm `FLS_BUOC` · bỏ `FLS_XOA_PGPASSFILE` | 1 · 1 · 1 · 1 |
| chế độ kho: bỏ `van_tay_s` · bỏ đổi kỳ `YYYYMM→YYYY-MM` · `TepTrung` thành lỗi · bỏ kiểm hợp đồng vân tay · bước `chay` vẫn gọi `de_xuat` · `luat` là list · bỏ xoá pgpass | 1 · 4 · 2 · 2 · 1 · 4 · 1 |

## E · Cổng (lệnh + dòng KẾT nguyên văn)

| Lệnh | Kết |
|---|---|
| `pytest tests/agent tests/nap_csv tests/staging tests/repo/test_lo_repo_pg.py` (chạy TRƯỚC khi gộp lần hai B/C) | `2 failed, 1315 passed in 738.17s` — 2 bài là `test_iam_dieu_kien` (đòi khai `13_job_lo.sh`); đã khai, chạy lại `3 passed` |
| 4 tệp bài của làn D sau gộp B/C lần hai | `90 passed in 28.03s` (trước khi thêm bài PG luồng trọn vẹn); sau đó `tests/agent/test_chay_lo_goc_pg.py` `4 passed` hai lần liền |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 59 tuyen` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `⛔ CONG TAI LIEU KHONG DAT — 1 loi` — `02_BA/07_API_CONTRACT.md: header v3.28 < changelog v3.29` là tệp của làn C, ⛔ của D |
| `python tools/kiem_thuyet_minh.py` | `⛔ 4 nut ⛔ KHONG co dong thuyet minh` — nút `Chạy lô` · `Thêm vào lô đang mở` … của `man_lo.js` (làn C), ⛔ của D |
| `bash tools/dung_moi_truong_isp.sh --cong 5437 --duong-nen` | ĐANG CHẠY lúc lập BG (cụm + di trú 30/30 + `pg_verify` + `lint-imports` + `HD1` + kho RỖNG đều `[ĐẠT]`; mục pytest chưa có kết quả). Kết quả đường nền: xem dòng bổ sung ở cuối nếu kịp, ⛔ kịp ⇒ **đường nền CHƯA chạy xong** — orchestrator chạy khi gộp |
| `pytest` toàn bộ | **CHƯA chạy xong** — một lượt toàn bộ ở đầu phiên dừng ở ~6% sau 12 phút (≈ 6.000 bài) nên bỏ, chạy theo nhóm như trên. Sàn `MONG_PYTEST_*` ⛔ chạm |

## F · Khối lệnh CHỦ chạy ở Cloud Shell (nguyên văn — `mong` ghi cạnh mỗi lệnh)

⛔ Claude không chạy gcloud thật; chủ chạy, rồi gửi lại PHẦN "BÁO CÁO" của mỗi lệnh (⛔ mật khẩu/khoá, ⛔ email).
Điều kiện có sẵn: bước 01 · 02 · 07 · 09 đã `KẾT: ĐẠT`; repo trong Cloud Shell ở nhánh gộp của orchestrator (đã có `A0212` · `B0212` · `C0212` · `D0212`).

```bash
cd ~/FLS-tobe && git status --short                       # mong: không có thay đổi chưa commit

# 1) áp di trú 0030 (bảng lô) + quyền cho vai fls_ghi / fls_doc
bash tools/staging/02_di_tru_phan_quyen.sh --project <P>
#    mong: dòng cuối "KẾT: ĐẠT"

# 2) dựng lại web: ảnh mới (có màn Lô + goi_job) và 3 biến FLS_STG_PROJECT / FLS_STG_REGION / FLS_JOB_LO
bash tools/staging/07_link_web.sh --project <P> --che-do ghi --nguoi-ky <tên>
#    mong: "KẾT: ĐẠT"   (chế độ ghi vì tuyến tải tệp ghi vào kho — [Inference], xác nhận ở BG-424)

# 3) đo TRƯỚC khi dựng Job (chỉ đọc)
bash tools/staging/13_job_lo.sh --project <P> --kiem
#    mong: "KẾT: ĐỎ" — ĐỎ ĐÚNG vì Job chưa có: mục "job tồn tại" = ĐỎ. Mục
#          "vai roles/run.jobsExecutorWithOverrides có quyền run.jobs.runWithOverrides" phải [ĐẠT]; nếu nó [ĐỎ] ⇒ TÊN VAI SAI,
#          DỪNG, gửi lại BÁO CÁO, ⛔ chạy bước 4

# 4) dựng Job + IAM hẹp, mô hình THẬT (Sonnet). Cờ --that LÀ lời xác nhận của chủ rằng dữ liệu sổ đi qua OpenRouter (bên thứ ba):
#    13 đặt trên Job FLS_CHO_GOI_API=1 · FLS_NHA_CUNG_CAP=openrouter · FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1; ⛔ cờ ⇒ ⛔ ba biến, Job chạy GIẢ
bash tools/staging/13_job_lo.sh --project <P> --that --mo-hinh sonnet
#    mong: "KẾT: ĐẠT — 0 mục khác mong"; 22 dòng [ĐẠT], 0 dòng [ĐỎ] (GIẢ, không --that: 21 dòng [ĐẠT]); dòng "chế độ job: THẬT (sonnet)"
#    nếu "SA đọc được khoá OpenRouter" [ĐỎ] ⇒ chạy 09 trước (nạp khoá), rồi chạy lại bước 4

# 5) kiểm tra bằng web: màn Lô → tải tệp gốc + tệp RI FPS → "Đề xuất" → "Duyệt" → "Chạy"
#    mong: sự kiện lô đi TAO → TAI_TEP → DE_XUAT_XONG → CHAY → XONG; liên kết tải ITL_ADJUST_<kỳ>.csv · CCR_<kỳ>.csv
gcloud run jobs executions list --job fls-staging-lo --region asia-southeast1 --format='value(name,succeededCount,failedCount)'
#    mong: mỗi lần bấm ⇒ một dòng, succeededCount=1 failedCount rỗng/0

# 6) CHỈ khi bước 5 báo 403 "iam.serviceaccounts.actAs" khi kích Job:
bash tools/staging/13_job_lo.sh --project <P> --that --mo-hinh sonnet --sa-tu-actas
#    mong: "KẾT: ĐẠT"; sau đó bấm lại "Chạy"
```

## G · GIẢ ĐỊNH (không kiểm được từ container)

| # | Giả định | Cách chủ thấy nếu sai |
|---|---|---|
| G1 | Tên vai `roles/run.jobsExecutorWithOverrides` gồm quyền `run.jobs.runWithOverrides` — [Unverified]: tài liệu GCP bị chặn mạng nên chưa đọc được | `13` đo bằng `gcloud iam roles describe`; mục tương ứng ĐỎ ngay ở bước 3 |
| G2 | SA runtime tự kích Job của chính nó có thể cần thêm `iam.serviceAccounts.actAs` trên chính SA — [Unverified] | web trả 403 `actAs` ⇒ bước 6 (`--sa-tu-actas`, mặc định TẮT để IAM hẹp) |
| G3 | Thân `:run` đúng khuôn `overrides.containerOverrides[].env` (REST v2) và token từ metadata đủ scope — [Unverified], chưa gọi GCP thật | bấm "Chạy" ở bước 5 báo `LoiGoiJob: … HTTP <mã>` (đã lọc `message`, ⛔ token) |
| G4 | `--mo-hinh` chỉ chọn mô hình của CHUỖI `chay_ri_thang`; bước ĐỀ XUẤT dùng mô hình do làn B ghim (`de_xuat_anh_xa.dung_ncc_that`: Sonnet 5.5, trần 0,20 USD mỗi tệp) | — |
| G5 | Chữ ký `lo_repo` do orchestrator duyệt 01/12 (phương án 1); bản THẬT của làn C khớp, ghi nhận bằng bài PG | bài `test_chay_lo_goc_pg.py` ĐỎ |
| G6 | Web phải ở `--che-do ghi` vì tuyến tải tệp ghi vào kho — [Inference] | tải tệp báo lỗi quyền ở bước 5 |
| G7 | Job mặc định GIẢ (`FLS_LO_THAT=0`, 0 USD); THẬT chỉ khi `13 --that` | báo cáo 13 in `chế độ job` |

## H · Chỗ yếu

- **Chuỗi agent cần lô có ≥ 1 ca ghép theo nội dung.** Fixture bank 24 dòng của làn A (`tests/fixture/csv_goc/`) cho ra: cổng `luat_ghep` ĐỎ `0 ca trong công cụ ⇒ ⛔ đo được (Đ3)`; khi tự dựng 1 ca thì A4 ĐỎ `KHONG_DO_DUOC` ở `voi:bank_tong.dong_theo_hinh.*`. Bài THẬT vì vậy dùng 40 dòng bank của `sinh_lo_gia` đổi sang tiêu đề kiểu làn A (dòng `Reference number` khớp FPS). Đây là ràng buộc CÓ SẴN của `chay_ri_thang`, ⛔ của D; nhưng dữ liệu thật ngày 02/12 có thể dính — nếu Job báo `chuỗi DỪNG` ở `A2_PR_MAP/04_ghep_noi_dung` hay `A4 TRƯỢT`, đó là nguyên nhân.
- ~~Lỗi kho giữa chừng ⇒ ⛔ sự kiện `LOI`~~ — ĐÃ SỬA ở vòng R1 (mục K, `D0212-R1-03`).
- Kho chỉ-thêm: chạy lại `chay` cho ra `BAO_CAO` khác (có giờ) ⇒ được thêm thêm một tệp mới mỗi lần; các tệp giống hệt bị `TepTrung` bỏ qua.
- `FLS_XOA_PGPASSFILE` xoá tệp mật khẩu sau khi mở 2 kết nối: kết nối rớt giữa lượt (Cloud SQL Proxy) ⇒ không nối lại được. Chấp nhận (lượt ≤ vài phút).
- Hai cổng giấy/thuyết minh ĐỎ ở trên thuộc làn C; đường nền và pytest toàn bộ chưa có (mục E).
- `tests/agent/ham_lan_gia.py` vẫn là hàm GIẢ cho các bài đơn vị của CLI dù hàm thật đã có — chủ ý (bài canh DÂY, ⛔ canh phép chuẩn hoá).

## I · Lệch hợp đồng đo được khi nối ba làn (đã báo orchestrator; đã xử lý)

| Lệch | Quyết |
|---|---|
| `nhan` trả `van_tay_khuon` sha256 64 hex còn `de_xuat` trả 16 hex ⇒ bản đề xuất không tra ngược được, `lo_repo` từ chối | orchestrator chọn (a): B sửa; D ĐỎ `LOI_HOP_DONG` nêu hai giá trị rút gọn nếu lệch, ⛔ ghi đè. B đã sửa (`B0212` @ `4577b18`), bài PG luồng trọn vẹn xanh |
| `de_xuat` trả `ly_do` là chuỗi, `lo_repo.kiem_ban` đòi `{cột RI: câu}` | như trên; D kiểm `ly_do` là map, ĐỎ `LOI_HOP_DONG` nếu không |
| `fls_lo.ky` lưu `YYYYMM`, `ri_thang`/`chay_ri_thang` dùng `YYYY-MM` | D đổi ở MỘT chỗ (`ky_tu_lo`), dạng lạ ⇒ ĐỎ có tên |
| `doc_lo` tìm `ban_de_xuat` theo vân tay nêu ở sự kiện lô | Job `de_xuat` ghi `DE_XUAT_XONG` kèm `van_tay_s` (bài canh) |

## J · Việc dở · bước kế

1. Ghi kết quả `--duong-nen` khi xong (orchestrator chạy nếu chưa).
2. R1 (`fls-test`) quét toàn diff làn D → `docs/ITL/04_Test/review/R1_LAT0212_D0212.md`.
3. Chủ chạy khối lệnh mục F; gửi lại BÁO CÁO của `13` — đặc biệt hai mục G1 (tên vai) và G2 (`actAs`).
4. Bọc lỗi kho giữa chừng thành sự kiện `LOI` (mục H, dòng 2) nếu R1 yêu cầu.

## K · Vòng sửa sau R1 (`KQ-429` TRƯỢT P0 2 · P1 1 · P2 5 @ `8efc16e`)

| Mã | Việc | Bài (ĐỎ trước → xanh) | Đột biến ĐỎ |
|---|---|---|---|
| `D0212-R1-01` P0 | `13 --that` đặt trên Job BA biến chốt `FLS_CHO_GOI_API=1` · `FLS_NHA_CUNG_CAP=openrouter` · `FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1` (lời xác nhận của chủ khi bật cờ — tiền lệ BG-376); ⛔ cờ ⇒ ⛔ ba biến. BÁO CÁO thêm mục "job · env chốt THẬT" (mong: ba cặp khi THẬT, rỗng khi GIẢ) và in dòng `chế độ job: GIẢ` hoặc `THẬT (mô hình)`. `lo_job.sh` ở `FLS_LO_THAT=1` kiểm đủ ba biến TRƯỚC khi đọc bí mật/mở proxy, nêu TÊN biến thiếu (exit 2) | `test_13_job_lo.py`: `test_R1_01_*` (GIẢ ⛔ chốt · chế độ GIẢ · job GIẢ mang sẵn chốt ⇒ ĐỎ · THẬT thiếu một chốt ×3 · chốt sai giá trị) + 1 ca phá `that_thieu_mot_chot`; số mục `mong` 20/21 ⇒ 21/22 | ⛔ đặt chốt khi `--that` ⇒ 2 ĐỎ · GIẢ cũng đặt ⇒ 2 ĐỎ · `lo_job.sh` bỏ kiểm ⇒ 1 ĐỎ |
| `D0212-R1-02` P0 | `Dockerfile` tầng gói cài thêm `requests` từ `requirements.txt` (cùng cơ chế grep, MỘT nguồn phiên bản): `grep -iE "^(psycopg\|requests)" … \| sed 's/[[:space:]]*#.*$//' \| xargs pip install`. **Phát hiện thêm khi viết bài:** dòng `requests` trong `requirements.txt` mang chú thích cuối dòng `# AG2-R1-01 …` — chỉ thêm `requests` vào `grep` thì `xargs` đưa `#` · `AG2-R1-01:` … cho pip như TÊN GÓI ⇒ build lỗi; nên thêm `sed` bỏ chú thích. ⛔ cài anthropic/google-auth | `test_R1_02_*`: (a) chạy ĐÚNG đường ống của Dockerfile (thay `xargs pip install` bằng in đối số) ⇒ đúng 2 yêu cầu hợp lệ, có đối chứng bản không `sed` ⇒ `#` lọt (Đ5); (b) import: chặn `anthropic` · `google*` · `pytest` · `import_linter` như trong ảnh ⇒ dựng `OpenRouterChat` + nạp `chay_lo_goc` · `chay_ri_thang` · `de_xuat_anh_xa` vẫn qua (đối chứng: chặn thêm `requests` ⇒ ĐỎ); bài BuildKit có sẵn `test_03_dung_app.py` xanh | bỏ `requests` khỏi `grep` ⇒ 1 ĐỎ · bỏ `sed` ⇒ 1 ĐỎ |
| `D0212-R1-03` P1 | `chay_kho` bọc mọi `Exception` sau khi mở kho: ghi sự kiện `LOI` với `buoc` + `luat = JOB_NGOAI_LE: <tên lớp> @ <tệp:dòng>` (⛔ lời lỗi · ⛔ traceback ở đầu ra/kho) rồi exit 1. Ghi `LOI` hỏng ⇒ in thêm `GHI_LOI_THAT_BAI`, ⛔ che lỗi gốc. `CamGoiThat` ở chế độ kho (ca R1 đo) cũng thành `LOI` | `test_chay_lo_goc.py`: `test_R1_03_*` (3 điểm nổ × giá trị nhạy cảm ⛔ lọt · `CamGoiThat` · ghi `LOI` hỏng · lỗi có tên không ghi hai lần); PG: `test_R1_03_ngoai_le_giua_chung_lo_ve_trang_thai_LOI…` — lô đang `CHO_CHAY` ⇒ sau lỗi `doc_lo.trang_thai = LOI`, `buoc_loi = chay` | bỏ `except` ⇒ 6 ĐỎ · in lời lỗi ⇒ 4 ĐỎ · không ghi `LOI` ⇒ 6 ĐỎ |
| P2 chuỗi ĐỎ khi 0 ca A2.04 | **GIỮ ĐỎ** (khuyến nghị R1 phương án A; theo orchestrator) | — | — |

**Backlog (P2, ⛔ làm ở vòng này):** `R1-05` bài canh cách ly `CanhDoc` đi qua `chay_lo_goc` (R1 đã đo E3: vi phạm 1 ⇒ `KẾT: ĐỎ`) · `R1-06` exit 3 "chờ duyệt" ⇒ Cloud Run đánh FAILED (cân nhắc ánh xạ exit 3 ⇒ 0 ở `lo_job.sh`) · `R1-07` SA riêng cho Job (hiện chung `fls-staging-app` với web) và xác minh tên vai · trap ghi `LOI` khi python bị giết (OOM/timeout) — `ngoai_le` chỉ phủ ngoại lệ Python.

**Cổng sau sửa:** `pytest` 4 tệp bài của D + `test_iam_dieu_kien.py` + `test_03_dung_app.py` = `158 passed in 69.41s`; `lint-imports` = `Contracts: 11 kept, 0 broken.`.
⚠ **Đường nền `--duong-nen` bị nhiễu:** nó chạy `pytest` toàn bộ trên cụm 5437 SONG SONG với các lượt pytest của vòng sửa; mỗi phiên pytest dựng lại `fls_test` ở đầu phiên (`tests/conftest.py`) ⇒ lượt đường nền có thể đỏ oan ở bài PG. Orchestrator nên chạy lại đường nền MỘT mình trên cụm không bị chạm.

## L · Vòng sửa sau R2 (`KQ-430` TRƯỢT P1 1 · P2 1 @ `26e0c08`; P0-01 · P0-02 ĐÃ SỬA ĐÚNG)

| Mã | Việc | Bài (ĐỎ trước → xanh) | Đột biến ĐỎ |
|---|---|---|---|
| `D0212-R2-N1` P1 | `chay_kho`: định nghĩa `sk` · `them_tep` lên ngay sau `doc_lo`, rồi mở `try` NGAY SAU ĐÓ ⇒ kỳ (`ky_tu_lo`) · `tep_goc_cua_lo` · `ban_da_duyet` · `mkdtemp` · thân đều nằm trong `try`; lỗi ở mỗi chỗ ⇒ `LOI` (`JOB_NGOAI_LE: <lớp> @ tệp:dòng`). `doc_lo` cố ý ngoài: lô chưa có thì ⛔ khoá ngoại để ghi sự kiện (giữ `LoiLo` + exit 2 cũ). `rmtree` chỉ khi đã tạo thư mục tạm | `test_chay_lo_goc.py`: `test_R2_N1_loi_o_ba_cho_doc_dau_tien_*` (3 chỗ) · `test_R2_N1_lo_khong_ton_tai_*`; PG: `test_R2_N1_ban_da_duyet_no_tren_kho_that_lo_ve_LOI` (ca E5a của R2; lô `CHO_CHAY` ⇒ `LOI`). Lần ĐỎ đầu: 6 bài | `ban_da_duyet` ra ngoài `try` ⇒ 2 ĐỎ · `mkdtemp` ra ngoài ⇒ 1 ĐỎ |
| `D0212-R2-N2` P2 | `except LoiLo` đứng TRƯỚC `except Exception`: `luat` = chính lời của `LoiLo` (cắt 300 ký tự), in nguyên câu, ghi `LOI`, exit 2; ngoại lệ lạ giữ `JOB_NGOAI_LE: <lớp> @ tệp:dòng` + exit 1. Hệ quả tốt: kỳ lô lạ ⇒ `LOI` có tên (trước chỉ in) | `test_R2_N2_*` (4 bài: câu chỉ đường `LAN_CHUA_GOP` ≤ 300 · kỳ lạ ghi `LOI` · lỗi lạ vẫn `JOB_NGOAI_LE`) | bỏ clause ⇒ 3 ĐỎ · bỏ cắt 300 ⇒ 1 ĐỎ |

**Cổng sau sửa:** `pytest tests/agent/test_chay_lo_goc.py tests/agent/test_chay_lo_goc_pg.py` = `47 passed in 2.07s` (gốc, sau khi trả đột biến). Các tệp bài còn lại ⛔ đổi trong vòng này.

## M · Sửa lỗi ĐO THẬT trên GCP 02/12 (`13`: mục "vai … có quyền" = `None`)

| Việc | Chi tiết |
|---|---|
| Triệu chứng | chủ chạy `13` trên GCP: mục `vai roles/run.jobsExecutorWithOverrides có quyền run.jobs.runWithOverrides` = `None`. Chủ chạy tay `gcloud iam roles describe roles/run.jobsExecutorWithOverrides --format='value(name,includedPermissions)'` (KHÔNG `--project`) ⇒ `run.executions.cancel;run.jobs.run;run.jobs.runWithOverrides` ⇒ **tên vai ĐÚNG — giả định G1 đã được xác minh** |
| Nguyên nhân [Inference, khớp phép đo của chủ] | `13_job_lo.sh` gọi lệnh qua `G=(gcloud --project=… --quiet)`; có `--project` thì gcloud hiểu `roles/…` là vai TUỲ CHỈNH của dự án ⇒ lỗi ⇒ rỗng ⇒ `None`. Giả cũ của tôi nhận cả hai cách gọi ⇒ bài xanh trên khai SAI (Đ5) |
| Sửa HẸP | `13_job_lo.sh`: lệnh `iam roles describe` gọi `gcloud --quiet …` KHÔNG `--project` (chú thích nêu lý do). ⛔ đổi gì khác |
| Bài (ĐỎ trước) | `gcloud_gia.py` TỪ CHỐI `iam roles describe roles/…` khi có `--project` (exit 1, lời nêu "WITHOUT --project") ⇒ bản `13` cũ ĐỎ 15 bài như GCP thật. Bài mới: `test_DO_THAT_02_12_gia_TU_CHOI_describe_vai_predefined_khi_co_project` (giả cắn + không project thì qua) · `test_DO_THAT_02_12_13_goi_describe_vai_KHONG_project` (dòng THÔ của nhật ký gcloud: đúng 1 lệnh `iam roles describe`, ⛔ `--project`; mọi lệnh khác vẫn có; BÁO CÁO ra `[ĐẠT] … True`). Bộ lọc `Gcp.lenh()` của bài nhận thêm dạng `--quiet …` không tiền tố `--project` |
| Kết | `test_13_job_lo.py` = `51 passed in 23.13s` |
| Bài học (Đ5) | một giả phải CẮN đúng lỗi thật đã gặp: bản giả đầu nhận `--project` nên mục này xanh trên máy và `None` trên GCP |

## N · Sửa lỗi ĐO THẬT #2 (staging ảnh `4c0893b`, lô 43582, 4 tệp gốc): MỘT tệp hỏng làm chết CẢ lượt `de_xuat`

| Việc | Chi tiết |
|---|---|
| Triệu chứng | Job `de_xuat` ⇒ `LOI` `JOB_NGOAI_LE: LoLa @ lo_repo.py:293` (`luu_ban_anh_xa` ⇒ `kiem_ban` từ chối). Bản đề xuất của Bank + Cash ĐÃ lưu; HR (h1000, bảng lương rộng ⇒ `quy_tac_dau=None`) ném `LoLa` ⇒ tệp `so-chi-pm` (đứng SAU theo thứ tự tên) ⛔ được đề xuất |
| Nguyên nhân [Inference, khớp phép đo] | vòng lặp lưu bản ở `chay_kho` không bắt lỗi THEO TỪNG TỆP; lỗi đầu tiên thoát cả lượt (R1-03 chỉ lo lô khỏi kẹt, ⛔ lo các tệp còn lại) |
| Sửa | hàm mới `buoc_de_xuat`: ① kiểm bản bằng CHÍNH `lo_repo.kiem_ban` (nhập, ⛔ chép) TRƯỚC khi lưu; ⛔ hợp lệ ⇒ tệp ĐỎ có tên "`<tệp>`: đề xuất ⛔ hợp lệ — <lỗi>" (≤ 300 ký tự), ĐI TIẾP tệp sau; ② `ValueError` (`LoLa`) lúc lưu bắt THEO TỪNG TỆP, lỗi KHÁC (kho đứt) vẫn nổ ⇒ `JOB_NGOAI_LE`; ③ sự kiện cuối `DE_XUAT_XONG` nếu ≥ 1 bản lưu được (kèm `so_tep_do` + `tep_do`), chỉ `LOI` khi 0 bản nào lưu được mà có tệp ĐỎ. Lỗi đã nêu ở `phan_loai` (nhận khuôn `DO`, `LOI_HOP_DONG`…) cũng thành tệp ĐỎ, ⛔ chết cả lượt. Bước `chay` ⛔ đổi |
| Bài (ĐỎ trước: 5 bài) | `test_chay_lo_goc.py`: tệp giữa hỏng ⇒ 2 bản lưu + 1 ĐỎ có tên + `DE_XUAT_XONG` · mọi tệp hỏng ⇒ `LOI` exit 2 · `LoLa` lúc lưu theo từng tệp + kho đứt vẫn `JOB_NGOAI_LE` · tệp rác nhận `DO` ⇒ 3 tệp kia vẫn đề xuất · lỗi dài cắt 300. PG: `test_de_xuat_that_tep_giua_h1000_quy_tac_dau_None_2_ban_luu_1_do` (kho THẬT: `doc_lo.ban_de_xuat` thấy đúng 2 bản, trạng thái lô `DE_XUAT_XONG`) |
| Đột biến ĐỎ | bỏ `kiem_ban` ⇒ 2 ĐỎ · bỏ `except ValueError` ⇒ 1 · luôn `LOI` khi có tệp ĐỎ ⇒ 4 · sự kiện thiếu `tep_do` ⇒ 4 · bỏ cắt 300 ⇒ 1 (sau khi thêm bài cắt; lần đầu đột biến này SỐNG ⇒ bổ sung bài) |
| Bài học (Đ5) | hàm làn A/B GIẢ của tôi (`ham_lan_gia.py`) dùng vân tay 16 hex nên bản giả ⛔ bao giờ qua `kiem_ban` thật (đòi 64 hex) — lệch hợp đồng mà bài không thấy. Đã sửa giả dùng `sha256` 64 hex đúng hợp đồng |
| Kết | `test_chay_lo_goc.py` + `test_chay_lo_goc_pg.py` + `test_goi_job.py` = `71 passed in 9.12s` |
