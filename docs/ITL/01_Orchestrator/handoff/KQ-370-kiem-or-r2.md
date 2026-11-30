# KQ-370 — biên bản kiểm vòng sửa `BG-368` §J *(R2 cuối · `WO-367` OpenRouter + fleet eval)*

| | |
|---|---|
| **Thuộc** | `BG-368` §J · soát sau `KQ-369` |
| **Kiểm bởi** | `fls-test` · 2026-11-28 · `isp/OR` ngọn `3014293` *(mã sửa `9459d94`)* · cây gộp thử `thu/OR` = `origin/claude/bold-galileo-zukpaf` `63f2e1a` + `isp/OR` *(gộp **không xung đột**)* · cụm PG 16 cổng 5444 |
| **Phán quyết** | **TRƯỢT nhẹ** — **0 CHẶN · 1 NÊN SỬA · 2 GHI NHẬN** *(`OR-R2-01` bề mặt mới của chính bản sửa; cả 5 NÊN SỬA của R1 đã đóng)* |

> Vai KIỂM: ⛔ sửa mã · ⛔ gọi API thật *(0 lời ra ngoài: chỉ máy chủ GIẢ `127.0.0.1`)* · ⛔ GCP · ⛔ khoá. Sổ: `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_OR.md` v0.2 *(cùng MỘT bảng 10 cột)*.

## Cổng *(cây gộp thử, MỘT lần đường nền — xem ghi chú lần đầu)*
| Lệnh | Mong | Đo | |
|---|---|---|:-:|
| `--duong-nen --cong 5444` | 28 = 28 · web 3 = 3 · sàn 5476/690 | **28 = 28** *(XFAIL 2 = 2 · thêm 0 · bớt 0)* · chạy **5476** *(`12 failed, 5448 passed, 2 xfailed, 14 errors`)* · web **3 = 3** · chạy **690** · `KẾT: ĐẠT` | ✅ |
| `kiem_tai_lieu` | ĐẠT | 548 file · 3199 bảng · 1002 ô ngày · 104 mã QĐ | ✅ |
| `lint-imports` | 11 kept | `11 kept, 0 broken` | ✅ |
| `quet_pii_repo` | 0 | 0 chỗ số TK cá nhân · 0 tệp | ✅ |
| `sk-or-<≥16 ký tự>` ngoài `tests/` | 0 | **0** tệp *(đối chứng dương: 1 tệp trong `tests/`)* | ✅ |
| `git status --porcelain` sau đường nền | 0 | **0** | ✅ |

⚠ Lần đường nền ĐẦU ra **30 = 28 + 2** *(2 bài DB không dính `OR`: `test_cua_chup_pg …409…` · `test_kq029 …F1…`)* vì tôi chạy đột biến **song song** trên cùng máy; hai bài xanh khi chạy riêng, lần chạy lại một mình **28 = 28** — số liệu ở bảng là lần sau. Ghi ở `OR-R2-03`.

## Soát
1. **`OR-R1-01…05` đóng 5/5** — mỗi cái có bài cắn đúng đột biến *(V1–V3 · V4–V5 · V6 · N1/N1b/N4/N5/N5b/N9 · V7, theo BG §J)* **và** probe độc lập của tôi: 402+`in_flight`+`Retry-After` ⇒ 2 lời rồi ĐẠT · hết lượt ⇒ tên **"NGÂN SÁCH ĐANG CHẠY"** *(không "HẾT CREDIT")* · thiếu header ⇒ 1 lời · 402 trơn ⇒ "HẾT CREDIT" 1 lời · `limit_source` khác ⇒ 1 lời · `curl 127.0.0.1:1` qua `goi()` của 09 ⇒ **`[000]`** *(không `000000`)* · §I trích nguyên văn từ BG, chạy ⇒ `KQ §I: ĐẠT · 4 lời` · `--ung-vien …fable-5.2` ⇒ `UngVienSai` + CLI exit 2, 0 byte *(danh mục: đúng **1/9** slug 0 ZDR = Fable, và đúng 1/9 bị chặn)*.
2. **Mặc định không đổi** *(chủ đang chạy thật)*: so `b219484` ↔ `3014293` — mọi hằng HOA `mo_hinh` + `fleet_eval_voi`, ứng viên/vai, sha `openrouter_mo_hinh.json` *(tệp không đổi)*, đường tệp ra: **giống hệt** *(khác duy nhất: dòng `GOC_API="$FLS_OPENROUTER_GOC_API_THU"` mới → `OR-R2-01`)*; bài cũ: `git diff` chỉ xoá đúng 2 dòng ghim sàn; BÁO CÁO 09 vẫn **14** mục.
3. **Đột biến 14 chỗ khác vòng sửa**: **8 CẮN** *(M1 M2 M4 M6 M7 M9 M10 M14)* · **6 SỐNG SÓT** *(M3 M5 M8 M11 M12 M13)* → `OR-R2-01` *(M13)* · `OR-R2-02` *(còn lại)*. Bản sao `git archive` ngoài repo, 87 bài xanh trước, trả nguyên.
4. **Hồi quy**: không thấy — 87 bài `OR` = 52 + 14 + 21 *(= 65 + 22 như BG)*.

## Cho orchestrator
`OR-R2-01` *(NÊN SỬA, rẻ: một mẫu `case` + 1 bài)* chặn gộp theo luật 0 NÊN SỬA; `OR-R2-02/03` vào backlog.
