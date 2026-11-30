# KQ-377 — R1 `fls-test` · `WO-375` / `BG-376` · bộ thử theo THÁNG

| | |
|---|---|
| **Kết** | **ĐẠT CÓ ĐIỀU KIỆN** — **0 CHẶN · 4 NÊN SỬA · 2 GHI NHẬN** *(sổ: `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_THANG.md`, mã `THANG-R1-01…06`)* |
| **Kiểm** | `isp/THANG` @ `7c5cc11` · 30/11 · `fls-test`: ⛔ sửa mã · ⛔ API thật · ⛔ GCP · ⛔ ghi sheet (chỉ ĐỌC bằng SA môi trường) |
| **Cho chủ** | **chạy THẬT tháng 9 được** — không thấy chỗ làm SAI số hay LỘ đáp án; nhưng đọc cột đáp án như **độ phủ của engine**, ⛔ như điểm của agent (§2) |

## 1 · AC-1 đo sống lại (SA CHỈ-ĐỌC · CHỈ số đếm · 38 s)
Đọc 3 workbook, kiểm kê **26** tháng; dựng thử `2025-03` · `2025-09` · `2026-09` vào dir **700** ngoài repo (tệp **600**); bản khai ghi ra **scratchpad**, repo ⛔ đổi.

| tháng | RI dòng | ITL dòng sổ | CCR gd (BT+CL) | khoá RI↔ITL | khoá RI↔CCR | RI thiếu CCR · CCR thừa | DIF ngày ≤1.000/số | vân tay dau_vao · dap_an |
|---|---|---|---|---|---|---|---|---|
| `2025-03` | 297 | 297 | 297 | 297/297 | 297/297 | 0 · 0 | 31/31 | `433e3145909ade4e` · `bd27c2b44a951741` |
| **`2025-09`** | **501** | **501** | **501** | 501/501 | 501/501 | 0 · 0 | 30/30 | `b6d9272361c13973` · `7e6e8f84b604ca98` |
| **`2026-09`** | **737** | **737** | **737** | 737/737 | 737/737 | 0 · 0 | 30/30 | `23e3eb9b5a2635d9` · `4d86d3f14378ca70` |
| Σ 26 tháng | **12.909** | **12.909** | **12.909** | **12.909/12.909** | **12.909/12.909** | 0 · 0 | 23/26 tháng đủ ba | |

Khớp `BG-376` §B **từng ô** (mẫu số ≠ 0 mọi cột — Đ3); 3 vân tay = bản khai repo ⇒ nguồn ⛔ đổi sau 29/11; 3 tháng `2024-10/11/12` vẫn "thiếu CCR DIF ngày" (có tên). Không dòng nào `ĐỎ vân tay`.

## 2 · Ý nghĩa phép so (Đ4) — nhãn ĐÚNG, nhưng dễ đọc nhầm
GIẢ 3 tháng: `KẾT: 3/3 ĐẠT` · chép·tháng `56/56` · `56/56` · `53/53` · chép·toàn cục `121/121`.
| | `2025-09` | `2026-09` |
|---|---|---|
| ô so (= dòng × 7 khối = ô Final ≠ rỗng) | 3.507 | 5.159 |
| KHỚP · LỆCH | 877 · **0** | 460 · **0** |
| máy ⛔ trả lời | 2.630 (**75,0 %**) | 4.699 (**91,1 %**) |
| dòng khớp trọn 7 ô | 0/501 | 0/737 |

- ✅ Nhãn từng cột **đúng**: KHỚP + LỆCH + máy⛔ + rỗng = ô so (2/2 tháng); khi máy trả lời thì KHỚP, LỆCH = 0.
- ⚠ **`THANG-R1-01`** `--that` **⛔ làm đổi** các cột này: `so_dap_an` chỉ ăn `engine_thang(dau_vao)` (2/7 khối = engine FLS · 5/7 = VLOOKUP AS-IS có sẵn ở RI · MID = `None`). LLM chỉ **chép** ⇒ tiền thật chỉ mua thêm cột *chép*. Chủ muốn "agent so với người làm" ⇒ hiểu nhầm.
- ⚠ **`THANG-R1-02`** report có `ĐẠT` cạnh `dòng khớp 0/737`; câu "khoảng trống = độ phủ, ⛔ agent sai" chỉ ở `BG-376` §D (`grep "phủ\|MID" REPORT_THANG.md` = **0**).
- `THANG-09` (mã ô giữ chữ, đổi nghĩa): `NHAN_O_THANG` trong report **đúng**; prompt mô hình (`A2/01_dong_chuan.md:8`) vẫn nói *"dòng sổ AS-IS"* — mô hình chỉ chép ⇒ ⛔ đổi số ⇒ `THANG-R1-06` GHI NHẬN.

## 3 · AC-4 đáp án lọt vào lời gọi · AC-5 · chốt `--that`
- **0 cột/tệp đáp án** trong thân: 24 yêu cầu/tháng (≈ 49 KB), khoá `dap_an|itl_adj|ADJUSTED|ccr` = **0/24** ở cả 2 tháng; lọt **0/82** (`2025-09`) · **0/98** (`2026-09`).
- Phá: công cụ trả kèm 1 dấu đáp án ⇒ lọt **1** ⇒ **ĐỎ** ✔ (2/2 tháng). ⚠ Phá bằng giá trị Final **có ở `dau_vao`** ⇒ lọt **0** (điểm mù, `THANG-R1-05`): dấu loại `97/180` · `62/162` giá trị; ô Final trong tập dấu `800/3.507` (22,8 %) · `1.568/5.159` (30,4 %).
- ⚠ **`THANG-R1-03`** `dat_thang` ĐẠT khi `so_yeu_cau = 0` (Đ3).
- AC-5: bộ 700/600 ngoài repo ✔; `FLS_BO_THANG` tương đối / trong repo (kể cả `.claude/`) ⇒ `LoiBo` ✔; `FT[0-9]{8,}` ở bản khai+report = **0**; chuỗi ≥ 9 chữ số = 2 = dải trong vân tay hex; bản khai: 23 tháng × **10** khoá; report chỉ số đếm.
- Chốt `--that`, 5 tổ hợp thiếu (không gì · chỉ `openrouter` · +`FLS_CHO_GOI_API` · +xác nhận dữ liệu · thiếu `openrouter`): **5/5** `CamGoiThat` exit **2**, tên đúng thứ còn thiếu, **0** nhật ký, cây sạch ⇒ gọi mạng **0** (chốt chặn trước mọi lời gọi). Trần tổng + trần tháng: `min(tháng, tổng − đã tiêu)`; bỏ trần tổng (N4) ⇒ bài **CẮN**.

## 4 · Đột biến (≥ 6) — phá đúng 1 chuỗi, `pytest tests/agent/test_chay_thang_voi.py test_bo_thang.py -x`, trả nguyên (sha256 sau = trước; `git status` 0)
| # | Tệp · phá | Kết |
|---|---|---|
| N1 | `so_dap_an` `all`→`any` (dòng khớp) | CẮN |
| N2 | `lop_o` đảo MÁY_KHÔNG_TRẢ_LỜI ↔ MÁY_ĐIỀN | CẮN |
| N4 | `main` bỏ trần TỔNG | CẮN |
| N5 | `GhiYeuCau.goi` ⛔ ghi yêu cầu | CẮN *(chỉ bài; cổng chạy thật ⛔ — `R1-03`)* |
| N6 | `ghep_ri_ccr` `min`→`max` | CẮN |
| N8 | `ngay_ccr` `>` → `>=` | CẮN |
| N9 | `dau_dap_an` bỏ loại chữ có ở dau_vao | CẮN |
| **N3** | `dat_thang` bỏ cổng "mẫu số đáp án 0" | **SỐNG ⛔** — 46 passed |
| **N7** | `khoa_ccr` bỏ tiền tệ *(RI `2025-09`: VND 200 · USD 298 · HKD 2 · SGD 1)* | **SỐNG ⛔** |
| **N10** | `ky["chay"]` + 1 | **SỐNG ⛔** |

**7/10 cắn · 3 sống** ⇒ `THANG-R1-04`: thêm bài (a) `dat_thang` với `mau_so = 0` ⇒ ĐỎ; (b) 2 dòng cùng ngày/Nợ/Có khác tiền tệ ⇒ `ghep_ri_ccr` ⛔ ghép; (c) ghim `ky["chay"]` = số dòng engine dựng.

## 5 · Cổng — cụm PG `5446`, container R1
| cổng | kết |
|---|---|
| `--duong-nen --cong 5446` MỘT lần | **ĐẠT** · toàn bộ `12 failed, 5494 passed, 2 xfailed, 14 errors in 1988.98s` · **28 = 28** node id (XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy **5522** (≥ 5522) · web `3 failed, 687 passed` ⇒ **3 = 3** · chạy **690** (≥ 690) |
| `kiem_tai_lieu` | ĐẠT *(553 file · 3.218 bảng · 104 mã QĐ — trước khi thêm 2 tệp này)* |
| `lint-imports` | `11 kept, 0 broken` |
| `git status --porcelain` sau đường nền | **0** |
| `quet_pii_repo` (SAU `git add`, `THANG-08`) | **ĐẠT** · `0` chỗ số TK cá nhân · `0` tệp · `kiem_tai_lieu` sau thêm 2 tệp: ĐẠT (555 file · 3.224 bảng) |

## 6 · Việc kế
1. Dev sửa `R1-01`…`R1-04` *(≤ 1 lượt, ⛔ đổi skill/prompt)* — `R1-01/02` chỉ là chú giải report + bài; **chủ KHÔNG cần chờ** để chạy tháng 9, miễn đọc đúng §2.
2. Khi chủ chạy THẬT `2025-09` + `2026-09`: kỳ vọng cột đáp án = **số §2** (giống GIẢ); khác ⇒ báo lỗi.
