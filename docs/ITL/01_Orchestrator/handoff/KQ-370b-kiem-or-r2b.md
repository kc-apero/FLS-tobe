# KQ-370b — kiểm nhẹ vòng sửa sau R2 `KQ-370` *(R2b · `WO-367` OpenRouter)*

| | |
|---|---|
| **Thuộc** | `BG-368` §K · soát sau `KQ-370` |
| **Kiểm bởi** | `fls-test` · 2026-11-29 · `isp/OR` ngọn `259bfb7` *(mã sửa `b08de5b`)* · cây gộp thử = `origin/claude/bold-galileo-zukpaf` + `isp/OR` *(gộp **không xung đột**)* · cụm PG 16 cổng 5444 |
| **Phán quyết** | **ĐẠT** — **0 CHẶN · 0 NÊN SỬA · 1 GHI NHẬN** *(`OR-R2b-01`, vô hại)* |

> Vai KIỂM: ⛔ sửa mã · ⛔ gọi API thật *(0 lời ra ngoài)* · ⛔ GCP · ⛔ khoá. Sổ: `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_OR.md` v0.3 *(cùng bảng 10 cột)*. Probe nằm ngoài repo, ⛔ commit.

## Soát
1. **`OR-R2-01`** — **15/15** dạng URL độc *(khác 10 dạng Dev)* ⇒ exit 2 · **0** lệnh. Đối chứng dương: 2 dạng đúng được nhận. Biến vắng ⇒ curl tới `https://openrouter.ai/api/v1` **1/1** · BÁO CÁO **14** mục.
2. **`OR-THAT-01`** — 24/24 THẬT ⇒ **0** chữ "ước" ở mục chi phí · trộn `3+2`, `23+1`, `1+23` ⇒ 2 cột · toàn ƯỚC ⇒ cột ƯỚC.
3. **M3** — **16** giá trị `Retry-After` *(âm · `inf` · `nan` · `1e400` · rỗng · ngày HTTP · 3600 · …)* ⇒ chờ ∈ [0, 30] s · hết lượt ⇒ `LoiApi` **3/3** · **0** `ValueError`.
4. **Mặc định giữ** — `openrouter_mo_hinh.json` đổi **0** tệp; 109 bài `OR` xanh *(test_09 + mo_hinh + fleet)*; slug · chốt · trần · đường tệp ra giữ.
5. **Cổng cây gộp** — đường nền **28 = 28** *(XFAIL 2 = 2)* · chạy **5498** · web **3 = 3** · chạy **690** · `kiem_tai_lieu` ĐẠT *(551 file)* · `lint-imports` 11 kept · `quet_pii_repo` 0 · `sk-or-` ngoài `tests/` 0 · `git status` 0.

⚠ Lần đường nền đầu bị tôi cắt ở mốc 590 s của công cụ *(chưa ra kết quả, không tính)*; chạy lại **một** lần đầy đủ 1975 s ⇒ số trên.

## Cho orchestrator
Gộp được theo luật 0 CHẶN · 0 NÊN SỬA. `OR-R2b-01` *(cổng > 65535 lọt mẫu; chỉ loopback)* vào backlog.
