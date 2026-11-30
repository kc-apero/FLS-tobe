# KQ-397 — biên bản kiểm `BG-396` · R1 *(ISP v3.2.2 Step 0 · R0 · `WO-395`)*

| | |
|---|---|
| **Thuộc** | `BG-396` · `WO-395` *(⚠ tệp `WO-395-*.md` ⛔ có trên nhánh — spec = ISP v3.2.2 `## Step 0` · `AP32_luong_co_ban.md` §0–§2 · AP v3.2.2 §4.5.2–§4.5.4 · `BG-396`)* |
| **Kiểm bởi** | `fls-test` *(phiên con cloud · R1 vòng 1/2)* · 2026-11-30 |
| **Mã đo** | `isp/RI9` @ `ecd02dd`; mã của Dev đo ở `c49f968` — `git diff --stat c49f968 ecd02dd` = **1 tệp** *(`BG-396`, tài liệu)* ⇒ mã **giống hệt** |
| **Phán quyết** | **`TRƯỢT`** — **1 CHẶN · 8 NÊN SỬA · 15 GHI NHẬN** *(sổ: `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.2_R0.md` — `R0-R1-01…24`)*. ISP Step 0 mục 8 đòi R1+R2 **0 CHẶN · 0 NÊN SỬA** trước khi gộp. |
| **Hôm nay, chủ chạy được không?** | **B1 + B2 (0 đồng): được.** **B3 (THẬT, tốn tiền): chỉ khi B2 sạch** — điều kiện ở §"Điều kiện chạy hôm nay" cuối biên bản. |

> ⭐ **Điều đo được là ĐÚNG** *(đừng đọc "TRƯỢT" thành "hỏng")*: 3 ô CCR dựng tay độc lập khớp · khuôn ITL 46 + cờ khớp `BA-05 §DD-I04` · EBT/EBA/DIF `chưa đo được` 270/270 ô · mượn "gần nhất TRƯỚC, ⛔ bao giờ SAU" · 0 byte email · THẬT-giả: trần dừng lời KẾ + vẫn ghi ITL/CCR · thiếu chốt ⇒ 0 byte. Cái TRƯỢT là **một đường đọc ngày** *(R0-R1-01)* và bảy chỗ nhỏ hơn quanh nó.

## Cổng chạy lại *(Test tự chạy — ⛔ chép số từ `BG`)*

Môi trường: `dung_moi_truong_isp.sh --cong 5446` ⇒ cụm PG 16 cổng **5446** *(27/27 di trú · `pg_verify` 27 bảng · `fls_itl` = 0 dòng)*, `PG_DSN`/`PG_DSN_TEST`/`PYTHONUTF8=1`.

| Lệnh | `BG` nói | Test đo | Khớp |
|---|---|---|:-:|
| `python -m pytest tests/agent/test_ri_thang.py` | **49 passed** | **49 passed in 4,28 s** | ✅ |
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5446` *(MỘT lần, một mình)* | `28 = 28` node id *(XFAIL 2)* · chạy **5738** · web `3 = 3` · **690** | **ĐẠT** — toàn bộ `12 failed, 5710 passed, 2 xfailed, 14 errors in 2057.81s` · `28 = 28 node id (XFAIL 2 = 2 · thêm 0 · bớt 0)` · chạy **5738** *(mong ≥ 5738)* · skipped 0 · deselected 0 · web `3 failed, 687 passed in 211.14s` · `3 = 3` · chạy **690** *(mong ≥ 690)* · `══ KẾT: ĐẠT` · `git status --porcelain` ngay sau = **0** dòng | ✅ *(số đếm **trùng từng con**; chỉ thời gian khác: 2057 s so với 1892 s)* |
| `lint-imports` | `11 kept, 0 broken` | `Contracts: 11 kept, 0 broken.` | ✅ |
| `docs/ITL/_tools/kiem_tai_lieu.py` | `575 file, 3302 bảng, 1018 ô ngày, 107 mã QĐ` | `575 file, 3.303 bảng, 1.018 ô ngày, 107 mã QĐ` — **+1 bảng** = bảng mới của chính `BG-396` *(commit `ecd02dd` thêm 23 dòng tài liệu)* | ✅ |
| `tools/quet_pii_repo.py` | `0 chỗ số TK cá nhân · 0 tệp` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` | ✅ |
| 17 đột biến của R1 *(bản sao `git archive`, trả nguyên `diff -r` = 0)* | Dev: 19/19 cắn *(M1–M19)* | **8 cắn · 8 sống sót · 1 tương đương** | ⛔ → `R0-R1-07` |
| `kiem_so_song` · `dong_bo_so_song` · `khop_owner --kiem` · `soi_bang_tuyen` · `kiem_thuyet_minh` · `pg_migrate` | *(Dev: chưa chạy / đỏ có sẵn)* | **⛔ chạy** — ngoài danh sách cổng R1 của orchestrator; WO ⛔ chạm schema/tuyến/màn | — |

## Bảng AC *(ISP Step 0 mục 6 + quyết định chủ 30/11)*

| AC | Mong | Đo được *(nhãn · mẫu số)* | Phán quyết |
|---|---|---|---|
| R0-1 | 4 tệp ⇒ 4 họ đúng lược đồ; hàng tiêu đề trong 10 hàng đầu *(phần XUẤT `xuat_ri_csv` = `RI9-08` bỏ theo lệnh)* | lô giả: 4/4 họ đúng · hàng tiêu đề 3/3/7/2; **22 tiêu đề** tự dựng *(xáo cột + 2 cột thừa · HOA/thường · `;` · tab · hàng 10 ✓ hàng 11 ⇒ ĐỎ · rỗng · 1 cột lạ · thiếu cột khoá)* ⇒ đúng/ĐỎ có tên **17/22**; **5/22 sai IM LẶNG** *(4 tiêu đề hỗn hợp 2 họ ⇒ nhận một họ · 1 bank thiếu `Mã đối tác (ID Payee)` ⇒ nhận `h1000`)* ✗ | **TRƯỢT** *(`R0-R1-05`)* |
| R0-2 | cách ly AC23: mở tệp ⊆ cho phép; `docs/` `tests/` chặn | **ĐỎ đúng 6/6** vi phạm mô phỏng *(`docs/` · `tests/fixture` · `tests/*.py` · `/home/user/…` · GHI `docs/` · mạng `evil.example.invalid`)*; lượt sạch **0** vi phạm; 30 tệp DỮ LIỆU trong repo đều `.md` skill, **0** dòng `2026-09`. Mù với `subprocess`/`sqlite3`/`listdir` *(3/3 lượt ĐẠT — đúng spec "đếm mở tệp")* | **ĐẠT** *(`R0-R1-14` ghi nhận)* |
| R0-3 | khuôn ITL = đo; CCR có hàng DIF/"chưa đo" | `len(KHUON_ITL_DO)` = **46** *(A–R 18/18 tên khớp `BA-05 §DD-I04` · S–AT 7 khối × 4, `S/W/AA/AE/AI/AM/AQ`→`V/Z/AD/AH/AL/AP/AT`)* + cờ ⇒ **47**; `AU–BL` (18 cột có tên: ALLOCATE 3 + AUDIT 15) ⛔ sinh — **đúng phạm vi** *(AP32 §2 · AP §4.5.4.5 "A–R + S:AT")*, nhưng REPORT ⛔ nói. CCR `18 × 37`; `chưa đo được` **270/270** ô EBT·EBA·DIF *(0 ô `0`, 0 ô trống)* | **ĐẠT** *(`R0-R1-06` NÊN SỬA: nói thẳng)* |
| R0-4 | so đáp án ở tiến trình riêng | **KHÔNG LÀM** theo lệnh orchestrator 30/11 *(`dap_an={"noi": {}}`)* — chủ so tay | n/a |
| #4 | nhận họ theo NỘI DUNG, ⛔ tên tệp | đổi tên bank ⇒ vẫn bank ✓ *(tên `bank (1).csv`, `tep_2.csv`, `bank.csv` đều nhận NH-01)* | **ĐẠT** |
| #5 | thiếu ⇒ báo + mượn **gần nhất TRƯỚC**, cờ MƯỢN, in nguồn + vân tay, ⛔ bản ⇒ ĐỎ có tên | 9 kịch bản *(b–j)*: tháng SAU duy nhất ⇒ `R-MUON-01` ✓ · gần nhất trước ✓ *(08 thắng 06/07; 08 trong lô thắng 06 ở kho trước)* · đủ kỳ ⇒ ⛔ mượn ✓ · FPS sổ mở ✓ *(dòng 2026-12-01 ⛔ vào)* · bank theo ngày ✓ · cờ ITL `MUON:bank`/`MUON:p100` ✓ · cờ CCR `MUON:bank:1-Sep-26;4-Sep-26` ✓. **H1000/PLT mượn ⇒ 0 ô ITL/CCR** *(RI9-04 — xác nhận)*; REPORT nói chuyện này **chỉ khi có mượn** | **ĐẠT** *(`R0-R1-06`: REPORT phải nói mọi lượt)* |
| #7 | bỏ 2 cột email trước khi đọc giá trị | `0 tệp CSV chứa @` ở 3 thư mục ra · 0 chuỗi email giả ở nhật ký + **0/20** thân yêu cầu của lượt Opus-giả *(soi `@` · `example.invalid` · `Email` · `Số tài khoản` · khoá; mẫu số: tệp nguồn **có** 2 cột email giả — `Đ3`)*; whitelist cột *(bank 27 · FPS 15 · H1000 9 · PLT 8)*; `--ra`/`--lo`/`--kho-truoc` trong repo bị từ chối *(exit 2, 0 tệp tạo)* | **ĐẠT** *(`R0-R1-21` ghi nhận nghĩa "trước khi đọc")* |
| #2 · #9 | CCR một cột mỗi ngày; EBT·EBA·DIF `chưa đo được` | 6 nhãn + **30** ngày + cờ = 37 ✓; 3 phép ô dựng tay khớp *(§Đo tay)* | **ĐẠT** |
| #3 · #6 | hai mô hình · trần 1,50 USD · USD nhãn THẬT/ƯỚC · `CamGoiThat` 0 byte | Sonnet: 20 lời · 0,0297 USD `THẬT`; ⛔ `usage.cost` ⇒ `ƯỚC`; trần `0,35 × tổng` ⇒ dừng sau 9 lời, vượt đúng 1 lời, `VuotTran` có tên, ITL+CCR **vẫn ghi**; thiếu từng chốt/`NHA_CUNG_CAP=anthropic`/`CHO_GOI_API=0` ⇒ **0/6** yêu cầu tới máy chủ giả | **ĐẠT** |
| X6 · X7 *(AP32 §5)* | ≤ 5 phút/ngày · mượn 100 % | X6 đo bằng trung bình cả lô ÷ ngày có dòng *(`R0-R1-19`)*; X7 theo bảng #5 | **ĐẠT** *(ghi nhận)* |
| **Đúng số** *(trọng tâm R1)* | tiền · ngày · CCR | ô dựng tay ✓; **đọc ngày `M/D` ✗ (60→35, ĐẠT)** · `02-Sep-2026` ✗ · hai tệp trùng ×2 ✗ · CCR trộn LE ✗ · `0,500` ✗ | **TRƯỢT** *(`R0-R1-01…04 · 08`)* |

## Đo tay *(lô tự dựng — ⛔ `sinh_lo_gia.py`; tiêu đề chép `AP32 §1`; hai biến thể hiển thị cho **cùng** kết quả)*

Bank 8 dòng: 6 trong kỳ 2026-09 + `2026-08-31` (888.000) + `2026-10-01` (777.000). Mong tính tay từ chữ trong tệp, đọc `CCR_2026-09.csv` bằng `csv`:

| Ô CCR | Tay | Máy | |
|---|---|---|:-:|
| `1121.01`/VND · 2-Sep · Nợ | 500.000 | `500000` | ✅ |
| `1121.01`/VND · 2-Sep · Có · ròng | 1.234.567 · −734.567 | `1234567` · `-734567` | ✅ |
| `1122.01`/USD · 3-Sep Nợ · 30-Sep Nợ | 1.250,75 · 12,5 | `1250.75` · `12.5` | ✅ |
| `1121.02`/VND · 30-Sep · Có | 99.000 | `99000` | ✅ |
| dòng 08-31 và 10-01 | ⛔ vào | ⛔ vào *(CẢNH BÁO `NGOÀI kỳ {'2026-08': 1, '2026-10': 1}`)* | ✅ |

Biến thể **US** *(ISO · `500,000` · `1,250.75`)* và **VN** *(`02/09/2026` · `500.000` · `1.250,75` · `12,5`)* ⇒ cùng 6 dòng ITL, cùng ô CCR; cờ `mơ hồ` đếm `5 ngày` + `5 ô tiền 1.234` ở bản VN ✓ *(đúng cảnh báo)*.

## Phát hiện *(chi tiết · tái hiện — mọi lệnh chạy từ gốc bản sao `git archive`, `$L`/`$O` = thư mục tạm NGOÀI repo)*

| F | Mức | Nơi | Tái hiện | Gửi |
|---|---|---|---|---|
| **F-1** = `R0-R1-01` | **CHẶN** | `ri_thang.py:256-263` | ① `python tools/sinh_lo_gia.py --ra $L` ② `python tools/chay_ri_thang.py --lo $L --ky 2026-09 --ra $O/iso` ⇒ `ITL 60×47 · KẾT: ĐẠT` ③ đổi ngày ISO → `M/D/YYYY` ở `tep_1.csv` (H1000) + `tep_2.csv` (bank): `python - "$L" <<'EOF'` `import re,sys,glob` `for p in glob.glob(sys.argv[1]+"/tep_[12].csv"):` `  s=open(p,encoding="utf-8").read()` `  s=re.sub(r"^2026-(\d\d)-(\d\d),",lambda m:f"{int(m[1])}/{int(m[2])}/2026,",s,flags=re.M)` `  open(p,"w",encoding="utf-8").write(s)` `EOF` ④ chạy lại ⇒ **`ITL 35×47` · `KẾT: ĐẠT`** · stdout `25 ngày dạng a/b/YYYY mơ hồ` · `25 dòng NGOÀI kỳ … {'2026-02': 8, …}`. Mong: 60/60 hoặc ĐỎ. | `DEV` |
| **F-2** = `R0-R1-02` | NÊN SỬA | `ri_thang.py:238` | `python -c "import sys;sys.path.insert(0,'tools');import ri_thang as r;print(r.phan_tich_ngay('02-Sep-2026'))"` ⇒ `('2020-09-02', False)` *(mong `2026-09-02`)*. | `DEV` |
| **F-3** = `R0-R1-03` | NÊN SỬA | `ri_thang.py:503-505` | `cp $L/tep_2.csv "$L/bank (1).csv"` rồi chạy ⇒ `ITL 120×47` · Σ Nợ VND CCR `24.602.000` *(gốc `12.301.000`)* · `KẾT: ĐẠT`. | `DEV` |
| **F-4** = `R0-R1-04` | NÊN SỬA | `chay_ri_thang.py:226` | lô giả: `awk`/`csv` đếm `(Tài khoản, Tiền tệ)` có > 1 `LE` ở `tep_2.csv` ⇒ **3/3**; CCR `18` dòng = 3 cặp × 6 ⇒ mọi cặp trộn. Lô tối giản: 3 dòng cùng TK/VND, `LE_A` 1.000+2.000, `LE_B` 40.000 ⇒ MỘT dòng `Entity=LE_A` = 43.000. | `DEV` *(+ `BA` xác nhận khoá hàng CCR)* |
| **F-5** = `R0-R1-05` | NÊN SỬA | `ri_thang.py:348-354` | tiêu đề = cột bank + cột FPS ⇒ `doc_tep(...)` trả `ho='bank', luat='NH-01', loi=[]` *(mong `R-NHAN-HO-02`)*; tiêu đề bank **trừ** `Mã đối tác (ID Payee)` ⇒ `ho='h1000'`. | `DEV` |
| **F-6** = `R0-R1-06` | NÊN SỬA | `chay_ri_thang.py:423-426` | lượt đủ 4 họ đủ kỳ ⇒ REPORT §2 = `Không mượn gì (đủ 4 họ, đủ kỳ).`; §1 `dùng = 12 / 10` cho H1000/PLT; ⛔ nói "0 ô ITL/CCR", ⛔ nói `AU–BL`. | `DEV` |
| **F-7** = `R0-R1-07` | NÊN SỬA | `tests/agent/test_ri_thang.py` | `dotbien.py` *(scratchpad, 17 phép: N2 N3 N5 N6 N7 N8 N9 N10 sống)* — mỗi phép thay đúng 1 chỗ, ghi trong sổ. | `DEV` |
| **F-8** = `R0-R1-08` | NÊN SỬA | `ri_thang.py:283` | `chuan_so('0,500')` ⇒ `('0500', False)` *(mong 0.5 hoặc cờ)*. | `DEV` |
| **F-9** = `R0-R1-09` | NÊN SỬA | `BG-396:60` | lô tự dựng thiếu FPS + 2 ngày bank mượn ⇒ `grep -n 'Cảnh báo' BAO_CAO…md` = dòng **28** > 25. | `DEV` |
| F-10…F-24 | GHI NHẬN | xem sổ `R0-R1-10…24` | — | `DEV` · `BA` *(R0-R1-16, R0-R1-18)* · **orchestrator** *(R0-R1-10: báo chủ)* |

## Bài thử mới *(`tests/nghiem_thu/`)*

**Không thêm bài** vòng này: R1 ⛔ sửa mã, và các phát hiện đỏ *(F-1…F-5, F-8)* chỉ đo được trên **mã lỗi hiện tại** — bài nghiệm thu viết bây giờ sẽ ĐỎ ở nhánh Dev, chứng minh ĐỎ rồi mới là bài thật. Đề xuất cho vòng sửa *(Dev viết, R2 chứng minh ĐỎ bằng đột biến)*: `test_ngay_mo_ho_theo_ca_tep` *(F-1)* · `test_d_mon_yyyy` *(F-2)* · `test_hai_tep_trung_la_do` *(F-3)* · `test_ccr_khoa_co_le` *(F-4)* · `test_tieu_de_hon_hop_la_ho02` *(F-5)* — và 8 bài canh của F-7.

## Điều kiện chạy hôm nay *(cho orchestrator chuyển chủ; mã chưa sửa)*

1. **B1 + B2 (GIẢ, 0 đồng): chạy.** Đọc **toàn bộ** stdout, đừng chỉ `KẾT`.
2. **DỪNG, gửi `BAO_CAO` + 3 dòng đầu mỗi tệp, ⛔ giá trị** nếu stdout có: `ngày dạng a/b/YYYY mơ hồ` *(nghĩa: ngày `M/D` sẽ bị đọc `D/M` — F-1)* · `NGOÀI kỳ` liệt kê tháng **≠ kề kỳ** *(vd `2026-02`, `2026-03`)* · `GỘP dòng` *(F-3)* · `R-NHAN-HO-01` ở PLT *(lược đồ PLT chưa thấy tệp thật, RI9-01)*.
3. `ls ~/*.csv` đúng **4** tệp **trước** `mv`; ⛔ `bank (1).csv`.
4. Tệp H1000 **phải có** tháng < 2026-09 *(trong tệp lô hoặc `~/lo_truoc/`)*, nếu ⛔ ⇒ `R-MUON-01` và **0 byte** ITL/CCR *(F-10)*.
5. B3 (THẬT) chỉ sau khi B2 có `ITL N×47` với **N = số dòng bank trong kỳ chủ biết** *(đối chiếu với kế toán: số giao dịch bank tháng 9)* — `Đ3`: mẫu số do **chủ** đưa, ⛔ lấy từ chính lượt.
6. Dòng `CCR`: nếu một tài khoản `Mã TK sổ` dùng cho > 1 pháp nhân ⇒ số CCR của dòng đó là **tổng các pháp nhân** *(F-4)*.

## Dòng nhật ký §5

R1 `KQ-397` — `TRƯỢT` · 1 CHẶN · 8 NÊN SỬA · 15 GHI NHẬN · 17 đột biến (8 cắn). Vòng sửa ⇒ R2 cuối `KQ-398` trên cây gộp thử.
