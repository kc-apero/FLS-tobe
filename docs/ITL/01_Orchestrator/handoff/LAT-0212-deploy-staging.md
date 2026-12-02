# LÁT 02/12 — khối lệnh CHỦ deploy staging (Cloud Shell)

> ⛔ Claude không vào GCP (quyết chủ 20/11) — phiên điều phối `session_015KvjqM1x8KQUwywqYDqfCD` đo 02/12: container này `gcloud auth list` = *No credentialed accounts*.
> Nguồn lệnh: `BG-428` §F (làn D, đã qua R1 `KQ-429` · R2 `KQ-430` · R2b `KQ-430b`) + `tools/staging/README.md`. Mỗi lệnh có `mong`; gửi lại CHỈ phần `BÁO CÁO` (⛔ mật khẩu/khoá/email).
> Dự án staging: `fp-a-project` · vùng `asia-southeast1` · instance `fls-staging` · link `https://fls-staging-web-b5zad5vm5q-as.a.run.app`.
> **Nhánh deploy:** `claude/bold-galileo-zukpaf-isp/NEN` (cây gộp A + B + C + D). Cổng `--duong-nen` cây cuối chạy SONG SONG ở phiên con; đỏ ⇒ orchestrator báo ngay.

## 0 · Lấy mã (thư mục repo của bạn trên Cloud Shell — `~/FLS-tobe` hoặc `~/fls`)

```bash
cd ~/FLS-tobe
git fetch origin claude/bold-galileo-zukpaf-isp/NEN
git checkout -B lat0212 FETCH_HEAD
git log --oneline -1          # mong: sha orchestrator báo trong chat
git status --short            # mong: rỗng
```

## 1 · Di trú `0030` (bảng lô chỉ-thêm) + quyền `fls_ghi`/`fls_doc`

```bash
bash tools/staging/02_di_tru_phan_quyen.sh --project fp-a-project --kiem   # mong: mục "di trú đã áp = số tệp" ĐỎ (0030 chưa áp — đúng); ⛔ ghi gì
bash tools/staging/02_di_tru_phan_quyen.sh --project fp-a-project          # mong: KẾT: ĐẠT (gồm quyền ba sổ lô 0030)
```

## 2 · Dựng lại web (ảnh mới có màn Lô + `goi_job`; đặt `FLS_STG_REGION` · `FLS_JOB_LO`)

```bash
bash tools/staging/07_link_web.sh --project fp-a-project --che-do ghi --nguoi-ky HondurasGesha
# mong: KẾT: ĐẠT · in URL https://fls-staging-web-…run.app
# chế độ ghi: tuyến tải tệp ghi vào kho (BG-428 G6)
```

## 3 · Đo trước khi dựng Job (chỉ đọc)

```bash
bash tools/staging/13_job_lo.sh --project fp-a-project --kiem
# mong: KẾT: ĐỎ — ĐỎ ĐÚNG vì "job tồn tại" chưa có.
#       Mục "vai roles/run.jobsExecutorWithOverrides có quyền run.jobs.runWithOverrides" PHẢI [ĐẠT];
#       nó [ĐỎ] ⇒ tên vai sai ⇒ DỪNG, gửi BÁO CÁO cho orchestrator, ⛔ chạy bước 4.
```

## 4 · Dựng Job + IAM hẹp, mô hình THẬT (Sonnet 5.5)

Cờ `--that` **là lời xác nhận của chủ** rằng dữ liệu sổ đi qua OpenRouter (bên thứ ba, ZDR) — đặt trên Job `FLS_CHO_GOI_API=1` · `FLS_NHA_CUNG_CAP=openrouter` · `FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1`. ⛔ cờ ⇒ Job chạy GIẢ (0 USD).

```bash
bash tools/staging/13_job_lo.sh --project fp-a-project --that --mo-hinh sonnet
# mong: KẾT: ĐẠT — 0 mục khác mong · dòng "chế độ job: THẬT (sonnet)"
# "SA đọc được khoá OpenRouter" [ĐỎ] ⇒ chạy 09 (nạp khoá) rồi chạy lại bước 4
```

## 5 · Chạy trọn luồng trên link (tháng 9)

Chuẩn bị tệp (máy bạn): `Bank Transactions_Sep26 - Bank Transactions.csv` (tệp GỐC) · `Cash Ledger txns - Cash Ledger Transactions.csv` (tệp GỐC, nếu có) · tệp **FPS = `PM_Unpivot` dạng RI** tháng 9. H1000/PLT: có thì tải; ⛔ có ⇒ hệ thống CẢNH BÁO có tên, vẫn ra ITL/CCR (quyết D3).

1. Link → đăng nhập `HondurasGesha` → thẻ **Lô** (`man_lo.js`).
2. ① Tải lô: chọn kỳ `2026-09` + các tệp → **Tải**.
3. ② Nhận diện: tệp RI ⇒ `RI_KHOP`; tệp gốc ⇒ `KHUON_MOI` ⇒ **Đề xuất** (Job chế độ `de_xuat`, A1 Sonnet, trần 0,20 USD/tệp).
4. ③ Duyệt ánh xạ: soát bảng cột gốc → RI (`Tài khoản` = TRÍCH từ `Source`, mẫu `TK_TU_SOURCE`) · quy tắc dấu (Debit/Credit ⇒ `SD-1`) · **Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá** phải XANH ⇒ **Duyệt**.
5. ④ **Chạy agent** (Job chế độ `chay`: chuẩn hoá ⇒ 4 CSV RI ⇒ engine + A1→A4, trần 1,50 USD/lô).
6. ⑤ Tiến độ: `TAO → TAI_TEP → CHO_DE_XUAT → DE_XUAT_XONG → DUYET → CHO_CHAY → CHAY → XONG` (hoặc `LOI(<bước>)` có tên luật).
7. ⑥ Đầu ra: tải `ITL_ADJUST_2026-09.csv` (A–R = ITL raw · S–AT = Mapping) · `…_NGUON.csv` · `CCR_2026-09.csv` · `BAO_CAO_2026-09.md`.

```bash
gcloud run jobs executions list --job fls-staging-lo --region asia-southeast1 --format='value(name,succeededCount,failedCount)'
# mong: mỗi lần bấm Đề xuất/Chạy ⇒ một dòng, succeededCount=1
```

## 6 · Chỉ khi bấm Đề xuất/Chạy báo 403 `iam.serviceaccounts.actAs`

```bash
bash tools/staging/13_job_lo.sh --project fp-a-project --that --mo-hinh sonnet --sa-tu-actas    # mong: KẾT: ĐẠT; bấm lại
```

## Gửi lại cho orchestrator
BÁO CÁO của 02 · 07 · 13 (--kiem) · 13 (--that) + ảnh màn ⑥ (hoặc dòng sự kiện cuối) + `BAO_CAO_2026-09.md` phần đếm (⛔ giá trị tiền).
