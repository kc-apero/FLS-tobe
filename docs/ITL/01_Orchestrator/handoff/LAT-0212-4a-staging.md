# LÁT 02/12 · BỐN AGENT (rules v2) — khối lệnh CHỦ deploy staging (Cloud Shell) · `WO-449` làn 4A4

> ⛔ Claude không vào GCP (quyết chủ 20/11). Mọi lệnh dưới đây do **chủ** chạy, mỗi lệnh có `mong`; gửi lại CHỈ phần `BÁO CÁO` (⛔ khoá, ⛔ mật khẩu, ⛔ email).
> Nguồn: `tools/staging/14_khoa_bam_4a.sh` (mới) · `tools/staging/13_job_lo.sh` · `tools/staging/app/lo_job.sh` · mẫu `LAT-0212-deploy-staging.md`.
> Dự án staging: `fp-a-project` · vùng `asia-southeast1` · instance `fls-staging` · Job `fls-staging-lo`.
> **Nhánh deploy:** nhánh orchestrator báo sau khi gộp 4 làn (`4A1`…`4A4`) — dưới đây ghi `<NHÁNH>` · `<SHA>`.

## Cái gì khác lát trước

| Việc | Trước | Nay |
|---|---|---|
| Đường chạy của Job `chay` | `chay_ri_thang` (engine tháng) | **`tools/chay_4a.py`**: RI ⇒ A2 ⇒ A3 ⇒ **A4 Auditor 2 vòng** ⇒ `L1_` · `HANG_CHO_` · `DE_XUAT_` · `ITL_ADJUST_` (+ `_NGUON`) · `CCR_` · `BAT_THUONG_` · `HD1_` · `BAO_CAO_` |
| Cấu hình đường 4A trong Job | — | **dựng từ kho** lúc chạy (IX.ORG `tk_le` ⇒ Mapping Master · IX.VEN · `fls_mapping_master` K/L · rule `DA_DUYET`+`DE_XUAT`) — ⛔ biến nào cần đặt ngoài khoá băm |
| Khoá băm đặc trưng A3 (D4) | — | bí mật Secret Manager `fls-staging-khoa-bam` (chủ tự tính trên máy chủ); Job đọc lúc chạy, **chỉ bước `chay`** |
| Mô hình | A1–A4 cùng cấu hình | `--mo-hinh sonnet` ⇒ A2/A3 = Sonnet 5.5, **A4 = Opus 5.5** (luật hai mô hình); `--mo-hinh opus` ⇒ ngược lại. Trần **1,50 USD/lô** chung cho cả hai |
| Đường cũ | — | còn, sau cờ: `gcloud run jobs update fls-staging-lo --region asia-southeast1 --update-env-vars FLS_DUONG_CU=1` (chạy lại `13` ⇒ biến mất — `--set-env-vars`) |

## 0 · Lấy mã (thư mục repo trên Cloud Shell)

```bash
cd ~/FLS-tobe
git fetch origin <NHÁNH>
git checkout -B lat0212_4a FETCH_HEAD
git log --oneline -1          # mong: <SHA> orchestrator báo trong chat
git status --short            # mong: rỗng
```

## 1 · Di trú + quyền (nếu làn 4A3 thêm bảng — kho rule dùng `fls_cau_hinh_ban`, ⛔ bảng mới ⇒ bước này chỉ để chắc)

```bash
bash tools/staging/02_di_tru_phan_quyen.sh --project fp-a-project --kiem   # mong: KẾT: ĐẠT (không còn di trú chưa áp) — ĐỎ ⇒ chạy bước dưới
bash tools/staging/02_di_tru_phan_quyen.sh --project fp-a-project          # mong: KẾT: ĐẠT
```

## 2 · Dựng lại web (ảnh mới chứa `chay_4a.py` · màn Giao dịch · màn duyệt rule)

```bash
bash tools/staging/07_link_web.sh --project fp-a-project --che-do ghi --nguoi-ky HondurasGesha
# mong: KẾT: ĐẠT · in URL https://fls-staging-web-…run.app
```

## 3 · Dựng lại Job (CÙNG ảnh với web) — mô hình THẬT

Cờ `--that` **là lời xác nhận của chủ** rằng dữ liệu sổ đi qua OpenRouter (bên thứ ba, ZDR).

```bash
bash tools/staging/13_job_lo.sh --project fp-a-project --kiem                       # chỉ ĐỌC; ⛔ có `mong` số mục ĐỎ (chưa đo ở GCP thật) — gửi nguyên BÁO CÁO cho orchestrator đối chiếu
bash tools/staging/13_job_lo.sh --project fp-a-project --that --mo-hinh sonnet      # mong: KẾT: ĐẠT · "chế độ job: THẬT (sonnet)"
```

## 4 · Khoá BĂM đặc trưng A3 (D4) — ⭐ chủ tự tính, ⛔ dán chat

**Trên MÁY CỦA CHỦ** (nơi có tệp khoá SA đọc-sheet; công cụ ⛔ chạy trong phiên Claude/CI):

```bash
python tools/in_khoa_bam.py --kiem --sa-json <tệp khoá SA>
# mong: "dấu kiểm chéo = h:d810bc3415 … KHỚP"  — KHÁC ⇒ ĐỎ: khoá SA này ⛔ cùng khoá đã khai thác 447 rule (WO-443) ⇒ DỪNG, báo orchestrator
FLS_KT_CHO_TRA=1 python tools/in_khoa_bam.py --in-khoa --sa-json <tệp khoá SA>
# mong: MỘT dòng 64 ký tự hex ⇒ chép vào bộ nhớ đệm (⛔ chat, ⛔ tệp). Thiếu FLS_KT_CHO_TRA=1 ⇒ exit 2, ⛔ in
```

**Trên Cloud Shell:**

```bash
bash tools/staging/14_khoa_bam_4a.sh --project fp-a-project --kiem
# mong lần đầu: KẾT: ĐỎ (4 mục ĐỎ) — ĐÚNG ở "bí mật có ≥ 1 phiên bản" (0), và ba mục ⛔ đo được vì bí mật chưa có/Job chưa mang biến: "SA là người đọc" · "chỉ có đúng MỘT người đọc" · "Job mang biến FLS_4A_KHOA_BAM_BI_MAT"
bash tools/staging/14_khoa_bam_4a.sh --project fp-a-project
# hỏi khoá bằng `read -s` (⛔ hiện): dán 64 hex. mong: KẾT: ĐẠT · "0 mục ĐỎ" · 6 mục (1 thông tin + 5 ĐẠT)
bash tools/staging/14_khoa_bam_4a.sh --project fp-a-project --kiem
# mong: KẾT: ĐẠT (chạy lại ⛔ hỏi khoá, ⛔ thêm phiên bản)
```

Đổi khoá về sau: thêm `--doi-khoa` (thêm PHIÊN BẢN mới, ⛔ xoá bản cũ). Xoá khoá khỏi bộ nhớ đệm / lịch sử shell sau khi nạp.

## 5 · Chạy trọn luồng trên link (tháng 9)

Chuẩn bị tệp (máy bạn): `Bank Transactions_Sep26 - Bank Transactions.csv` · `Cash Ledger txns - Cash Ledger Transactions.csv` (nếu có) · tệp **FPS = `PM_Unpivot`** · PE · PI · H1000 · PLT: có thì tải; ⛔ có ⇒ BÁO CÁO nêu họ thiếu (cột phụ thuộc để trống), vẫn ra ITL/CCR; ⛔ thiếu `bank` hoặc `p100` ⇒ ĐỎ `A1-12`.

1. Link → đăng nhập `HondurasGesha` → thẻ **Lô** → ① Tải lô (`2026-09`) → ② Nhận diện → (khuôn mới) ③ Duyệt ánh xạ.
2. ④ **Chạy agent** (Job `chay`): chuẩn hoá ⇒ RI ⇒ A2 ⇒ A3 ⇒ A4 ⇒ ghi `hop_dong_4a.TEP_RA`.
3. ⑤ Tiến độ: `… → CHAY → XONG` hoặc `LOI(<bước>)` có tên luật (xem bảng dưới).
4. ⑥ Đầu ra tải về: `ITL_ADJUST_2026-09.csv` (A–R + 7 khối × Classifying · Manual input · MID · Final) · `…_NGUON.csv` · `CCR_2026-09.csv` · `BAT_THUONG_2026-09.csv` · `HD1_2026-09.csv` · `BAO_CAO_2026-09.md`.

```bash
gcloud run jobs executions list --job fls-staging-lo --region asia-southeast1 --format='value(name,succeededCount,failedCount)'
# mong: mỗi lần bấm Đề xuất/Chạy ⇒ một dòng, succeededCount=1
```

### `LOI(chay)` thường gặp — đọc `luat` của sự kiện (⛔ giá trị)

| `luat` | Nghĩa | Chủ làm |
|---|---|---|
| `CAU_HINH_4A: kho … (mẫu số 0)` | kho chưa nạp IX.ORG / IX.VEN / Mapping Master | chạy `04_nap_du_lieu.sh` (config IX.*) rồi chạy lại |
| `A1-12: thiếu họ BẮT BUỘC` | thiếu `bank` hoặc `p100` | tải thêm tệp |
| `R-HO-02` | tệp ⛔ nhận họ (tập cột ⛔ khớp `RI_*`) | sửa tiêu đề hoặc duyệt ánh xạ |
| `có luật mà ⛔ có FLS_KHOA_BAM_HEX` | có rule trong kho mà Job ⛔ có khoá băm | chạy bước 4 |
| `A4 ĐỎ: n phép ⛔ đo được · m bất thường ĐỎ còn mở` | A4-01 (Σ/số dòng) · A4-05 (Final = mặc định cũ) · A4-08 · A4-09 · hoặc phép `chưa đo được` | mở `BAO_CAO` mục 2 (bảng phép soát) + `BAT_THUONG_` |
| `CÁCH LY (canh1/canh2)` | A2/A3 mở tệp ngoài danh sách | báo orchestrator (lỗi mã, ⛔ lỗi dữ liệu) |

## 6 · Chỉ khi bấm Đề xuất/Chạy báo 403 `iam.serviceaccounts.actAs`

```bash
bash tools/staging/13_job_lo.sh --project fp-a-project --that --mo-hinh sonnet --sa-tu-actas    # mong: KẾT: ĐẠT; bấm lại
bash tools/staging/14_khoa_bam_4a.sh --project fp-a-project --kiem     # ⭐ BẮT BUỘC sau khi chạy lại 13 (`--set-env-vars` xoá FLS_4A_KHOA_BAM_BI_MAT); mong KẾT: ĐẠT
# ĐỎ ở "Job mang biến …" ⇒ chạy `14` KHÔNG `--kiem` (bí mật còn ⇒ ⛔ hỏi lại khoá, ⛔ thêm phiên bản)
```

## Gửi lại cho orchestrator
BÁO CÁO của 02 · 07 · 13 (`--kiem` và `--that`) · **14 (`--kiem` sau khi nạp)** + dòng cuối `BAO_CAO_2026-09.md` mục 6 (đếm họ · cách ly · token · USD) + mục 2 bảng phép soát (mã · trạng thái · số bất thường). ⛔ giá trị tiền · ⛔ nội dung `BAT_THUONG_` (có mã vendor/CDT1).
