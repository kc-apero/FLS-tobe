# KQ-398 — R2 CUỐI `fls-test` · `WO-395` / `BG-396` · R0 *(ISP v3.2.2 Step 0)* · trên CÂY GỘP THỬ

| | |
|---|---|
| **Kết** | **ĐẠT CÓ ĐIỀU KIỆN** *(⛔ ĐẠT thuần)* — **0 CHẶN · 1 NÊN SỬA · 5 GHI NHẬN** *(sổ: `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.2_R0.md`, mã `R0-R2-01…06`)*. NÊN SỬA duy nhất **chỉ thiếu bài canh — mã ĐÚNG** *(bài **P1** §3 đã đo: xanh trên mã gốc · ĐỎ khi cắt cảnh báo)* — cùng tiền lệ `KQ-378`. |
| **Hôm nay, chủ chạy được không?** | **B1 + B2: được.** **B3 (THẬT, tốn tiền): được sau khi B2 sạch** — kèm hai dòng cảnh báo ở §4 và **sha mới** ở `R0-R2-06`. |
| **Kiểm** | `isp/RI9` @ `c2c7fb4` *(mã đo của Dev `1effd65`; `git diff 1effd65 c2c7fb4` = `BG-396`)* ⊕ ngọn nhánh làm việc `dbe672d` *(cây gộp thử `thu/RI9`, ⛔ commit)* · 30/11 · `fls-test`: ⛔ sửa mã · ⛔ API thật · ⛔ dữ liệu thật · cụm PG `5445` |
| **R1 đóng** | **8/9** *(`R0-R1-01` CHẶN + `02…08` NÊN SỬA)* bằng bài ĐỎ-khi-đột-biến; **`R0-R1-09`** đóng ở **mã** *(đo 17/17/17)* mà bài canh ⛔ cắn ⇒ `R0-R2-01`. |
| **CHẶN `R0-R1-01`** | dựng tay lại 7 lô: **`M/D` · `D/M` · ISO · ISO+`M/D` ⇒ 6/6** dòng đúng, đúng PS Nợ · **toàn mơ hồ ⇒ ĐỎ `R-NGAY-01`** *(2 lô)* · **hai chiều ⇒ ĐỎ** — 0 dòng rời kỳ im lặng *(§2)*. |
| **Đột biến** | **38** phép của R2 *(mẫu khớp đúng 1 lần; trả nguyên `diff -r` = 0)* ⇒ **32 cắn · 6 sống** = 1 tương đương + 2 thật *(`R0-R2-01`)* + 3 nhãn *(`R0-R2-05`)*. |
| **H1000 ↔ bank** | tái hiện **3/3** kịch bản — rủi ro cho tệp chủ **thấp** *(tab bank thật CÓ cột `ID Payee`)*, chủ **thấy** *(`mong` "mỗi họ đúng một `NHẬN`")* ⇒ **GHI NHẬN** + 1 dòng cảnh báo cho chủ *(§4)*. |
| **`mong` B1 + B2 + B4** | chạy **nguyên văn**, mọi dòng `mong` **khớp** in ra *(§5)* — ⛔ có `mong` sai. |
| **Sàn** | **5775 / 690** = `pytest --collect-only` thật cây gộp *(⛔ 5768 của RI9; +7 = THANG mới hơn)* — `R0-R2-04`. |

## 1 · Dựng cây gộp thử — 2 xung đột, cả hai là sàn
`git merge --no-ff isp/RI9` lên `origin/claude/bold-galileo-zukpaf` @ `dbe672d` ⇒ **2 xung đột** *(cùng cơ chế mọi bước trước)*:

| tệp | xung đột | gộp |
|---|---|---|
| `tools/dung_moi_truong_isp.sh:424-432` | `MONG_PYTEST_TOAN_BO` nhánh làm việc **5647** ↔ RI9 **5768** | giữ **cả hai** changelog *(đoạn `isp/THANG ⇒ 5647` + đoạn `WO-395`)*; hằng = **5775** |
| `tests/test_dung_moi_truong_isp.py:417-431` | docstring changelog dài + `assert == ["5647"]` ↔ `["5768"]` | giữ changelog RI9 và **nối** `· + isp/THANG ⇒ 5647 (nhánh làm việc)` trước đoạn `WO-395`; assert `["5775"]` |

Sàn đặt = **thu thập thật** *(⛔ cộng tay)*: `5775` toàn bộ · `690` web. **5775 = 5768 + 7**: bản THANG nằm trong RI9 cũ hơn nhánh làm việc; `git diff isp/RI9 HEAD -- tests` = **7** hàm `def test_` mới ở `test_chay_thang_voi.py` *(5 vòng sửa `KQ-377` + P1 · P2 của `KQ-378`)*. 0 xung đột ở `docs/`. Orchestrator lặp đúng hai bước khi gộp thật.

## 2 · Đóng R1 — mỗi mục CHỨNG MINH ĐỎ bằng đột biến *(R2 tự phá, ⛔ chép bảng của Dev)*

| mục R1 | Mức | đột biến R2 *(cắn / thử)* | Kết |
|---|---|---|---|
| `01` ngày theo thứ tự CẢ TỆP | **CHẶN** | đọc từng ô · bỏ `XUNG` · bỏ ĐỎ toàn mơ hồ · bằng chứng M/D chết · bằng chứng chỉ 5 dòng đầu · bằng chứng chỉ trong kỳ · bỏ hậu tố `ngày` ở `NHẬN` · đổi nhãn D/M↔M/D ở `NHẬN` — **8/8** | ✅ đóng |
| `02` `D-Mon-YYYY` | NÊN SỬA | neo `\d{2}` cũ — **1/1** | ✅ |
| `03` hai tệp trùng | NÊN SỬA | bỏ `R-TRUNG-01` · so 3 cột đầu · bỏ cảnh báo GỘP — **3/3** | ✅ |
| `04` CCR khoá `LE` | NÊN SỬA | khoá bỏ `LE` — **1/1** | ✅ |
| `05` ≥ 2 họ ⇒ `HO-02` | NÊN SỬA | bỏ `HO-02` · chỉ khi 3 họ — **2/2** | ✅ |
| `06` REPORT phạm vi | NÊN SỬA | chỉ lượt xanh · bỏ câu `AU–BL` — **2/2** | ✅ |
| `07` 8 bài giết 8 sống | NÊN SỬA | **N2** ròng đảo dấu · **N3** mượn tháng sớm nhất · **N5** *(= `05`)* · **N6** thư mục trong repo + đường tương đối · **N7** `chmod` + thư mục `0755` · **N8** bỏ `R-SO-01` · **N9** bỏ `R-KY-01` · **N10** mượn ngày tệp cũ — **9 phép / 8 mục** | ✅ *(N7 `os.open` đơn thuần = tương đương: `chmod` ngay sau)* |
| `08` `0,500` · nghìn↔thập phân | NÊN SỬA | bỏ nhánh `0,ddd` · `1,234` ⛔ cờ · `0,500` ⛔ cờ — **3/3** | ✅ |
| **`09`** cảnh báo cắt | NÊN SỬA | stdout `[:12]` · REPORT `[:10]` — **0/2** *(`79 passed` cả hai)* | ⚠ **mã đúng, bài ⛔ cắn** ⇒ `R0-R2-01` |

Ngoài mục: `R1-15` bank đọc 29 cột 1/1 · `R1-23` dòng MA 1/1 · mượn tháng ⛔ lấy tháng *sau* kỳ 1/1. 15 GHI NHẬN của R1: `15 · 17 · 19 · 22 · 23 · 24` ĐÃ VÁ — R2 **đo** *(`17` in đủ: 17/17/17 · `19` REPORT §5 nói "trung bình cả lô ÷ số ngày có dòng" · `22` lô có 1 dòng TK rỗng ⇒ `CẢNH BÁO … 1 dòng thiếu Tài khoản` · `24` dòng `trải từ … đến`)*; `12 · 13` R2 chỉ **đọc mã**.

### Dựng tay lại CHẶN `R0-R1-01` — bank 8 dòng tự viết *(⛔ `sinh_lo_gia` cho bank; 3 họ kia chép từ lô giả)*
6 dòng trong kỳ `2026-09` + `2026-08-31` + `2026-10-01`; mong tính tay: **ITL 6 dòng**, PS Nợ = `500000 · 0 · 1250.75 · 0 · 10000 · 20000`.

| lô *(kiểu ngày hiển thị)* | ITL | PS Nợ | Kết đo được |
|---|:-:|:-:|---|
| `M/D` — có ô chắc (`9/30/2026` · `9/15/2026` · `8/31/2026`) | **6** | ✅ khớp | `NHẬN bank … ngày M/D (suy từ 3 ô chắc)`; `CẢNH BÁO … 5 ô mơ hồ đọc theo thứ tự ấy`; `2 dòng NGOÀI kỳ … {'2026-08': 1, '2026-10': 1}` |
| `D/M` — có ô chắc (`30/9/2026` · `15/9/2026` · `31/8/2026`) | **6** | ✅ | `… ngày D/M (suy từ 3 ô chắc)` |
| ISO | **6** | ✅ | không hậu tố `ngày`; `2 dòng NGOÀI kỳ` |
| ISO + `M/D` trộn **kiểu hiển thị** | **6** | ✅ | `ngày M/D (suy từ 3 ô chắc)` — 4 ô mơ hồ đọc cùng thứ tự |
| `M/D` **toàn mơ hồ** *(5 ô, ⛔ ô chắc)* | — | — | **ĐỎ `R-NGAY-01: 5 ô … MƠ HỒ … ⛔ đoán từng ô`**, 0 byte ITL/CCR |
| `D/M` **toàn mơ hồ** | — | — | ĐỎ `R-NGAY-01` *(như trên)* |
| trộn hai chiều *(2 ô chắc D/M ∧ 1 ô chắc M/D)* | — | — | **ĐỎ `R-NGAY-01: tệp TRỘN hai thứ tự … (2 ô chắc D/M · 1 ô chắc M/D)`** |

Dạng khác — **⛔ im lặng**: `9/2/26` · `Sep 2, 2026` · `2.9.2026` ⇒ ĐỎ `R-KY-01` *(8/8 dòng ⛔ đọc được kỳ)*; `9/30/2026 14:05:00` ⇒ 6/6 ✓; `02-Sep-2026` ⇒ 6/6 ✓. Mẫu số: **8** dòng bank mỗi lô *(hai lô toàn mơ hồ: **5** dòng — chỉ các hàng mơ hồ; Đ3: tập ⛔ rỗng)*. *(KẾT ở các lô 6 dòng ĐỎ vì `0 ca` ghép — `R0-R1-11`, §B5 của BG đã có hàng; ITL 6 dòng vẫn ghi.)*

## 3 · Đột biến — 38 phép *(bản sao `git archive isp/RI9`; `pytest tests/agent/test_ri_thang.py -x`; `PYTHONDONTWRITEBYTECODE=1` + xoá `__pycache__` mỗi phép)*
**32 CẮN** *(bảng §2 + `R1-15` · `R1-23` · mượn tháng)*. **6 SỐNG** *(`79 passed`)*:

| sống | chỗ phá | Loại | Sổ |
|---|---|---|---|
| **M09** | `chay_ri_thang.py:611` stdout `r.canh_bao[:12]` | thật | `R0-R2-01` NÊN SỬA |
| **M09b** | `chay_ri_thang.py:428` REPORT `r.canh_bao[:10]` | thật | `R0-R2-01` |
| X3 | REPORT §1 cột `thuộc kỳ` = `dùng` *(⛔ trừ MƯỢN)* | thật | `R0-R2-05` |
| X4 | đổi nhãn `NGÀY/THÁNG` ↔ `THÁNG/NGÀY` ở dòng `CẢNH BÁO` | thật | `R0-R2-05` |
| X6 | đếm ô `a == b ≤ 12` là mơ hồ | thật | `R0-R2-05` |
| N7 | `os.open(..., 0o644)` rồi `os.chmod(0o600)` | **tương đương** | — |

**Đ1** *(trước khi viết "bài ⛔ vượt ngưỡng cắt")*: `grep -n "CẢNH BÁO\|canh_bao" tests/agent/test_ri_thang.py` ⇒ **5** chỗ, trong đó **1** bài đếm cảnh báo ở stdout/REPORT *(`:673`)* với `n_stdout >= 2` — `lo_day_du` cho **2** cảnh báo *(đo ở B1)*; `grep -rln "Cảnh báo (\|canh_bao\[:" tests tools` ⇒ `test_ri_thang.py` + `chay_ri_thang.py` — **0** bài khác. `grep -rn "thuộc kỳ" tests` ⇒ **1** chỗ, ⛔ liên quan `REPORT §1` *(docstring `tests/oracle/test_do_voi_hd1.py:862`)* ⇒ `X3` ⛔ bài giữ. `COT_SO` khai **một** chỗ `tools/ri_thang.py:99` = bank + H1000 *(⛔ `p100`)*; 3 chỗ dùng *(`:504 · :586 · :612`)*.

**P1** *(chạy ở bản sao scratchpad — ⛔ vào repo; Dev/orchestrator chép vào `tests/agent/test_ri_thang.py`, dùng `sinh`/`chay_cli`/`doc_csv`/`KY` có sẵn)* — **xanh trên mã gốc · ĐỎ khi M09 · ĐỎ khi M09b** *(3/3 đo)*:
```python
def test_P1_canh_bao_nhieu_hon_12_in_du_stdout_va_report(tmp_path):      # R0-R2-01 · giết M09 + M09b
    d = tmp_path / "lo14"
    d.mkdir()
    for i in range(14):                                                    # 14 tệp bank, mỗi tệp vắng 1 cột đọc ⇒ ≥ 14 cảnh báo
        src = tmp_path / f"h{i}"
        sinh.ghi_lo(src, KY, hat=10 + i, bo_ho=("p100", "h1000", "plt"))
        rows = doc_csv(next(src.iterdir()))
        hdr = next(r for r in rows if "Chủ dự toán *" in r)
        j = hdr.index("Chủ dự toán *")
        rows = [r[:j] + r[j + 1:] if len(r) == len(hdr) else r for r in rows]
        with open(d / f"bank_{i}.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
    cp = chay_cli(d, tmp_path / "ra")
    n = sum(1 for l in cp.stdout.splitlines() if l.startswith("CẢNH BÁO: "))
    bc = (tmp_path / "ra" / f"BAO_CAO_{KY}.md").read_text(encoding="utf-8")
    muc = bc.split(f"Cảnh báo ({n}):")[1].split("\n## ")[0]
    assert n >= 14 and sum(1 for l in muc.splitlines() if l.startswith("- ")) == n, (n, cp.stdout[-300:])
```
Đo trên mã gốc: stdout **17** = REPORT bullet **17** = tiêu đề `Cảnh báo (17)`; trên cây đột biến: stdout **12** · REPORT **10** · tiêu đề **17**.

## 4 · H1000 ↔ bank — tệp bank thiếu `Mã đối tác (ID Payee)` được nhận là H1000
**Cơ sở của vân tay:** `BA-05 §Adapter D` *(cột **Y**: `Transaction Mapping L1` = `Mã đối tác (ID Payee)` ↔ H1000 `1.3 Ledger NISINTCOM 2025` = `File đính kèm: Hóa đơn`)* · `AP32 §1` dòng 43 + 65 *(H1000 = L1 bỏ `ID Payee`)* · `tools/nap_that.py:121` · `fls/oracle/doc_du.py:109` *(cột có thật: 463 giá trị, đo 23/11)* ⇒ **tab bank thật CÓ cột**; hai họ chỉ phân biệt được bằng đúng cột này *(NH-01 đòi `ID Payee`; NH-03 cấm)*.

**Tái hiện** *(lô tự dựng; bank = L1 bỏ đúng cột đó; 3 họ kia từ lô giả)*:

| kịch bản | thấy gì | ITL/CCR |
|---|---|---|
| **(a)** bank thiếu cột, ⛔ `--kho-truoc` | **2** dòng `NHẬN h1000` · **0** `NHẬN bank` · `CẢNH BÁO: họ h1000: 2 tệp (…) ⇒ dòng được CỘNG` · `ĐỎ: R-MUON-01: họ bank … lô ⛔ có tệp họ này` · exit 1 | **0 byte** |
| **(b)** như (a) + `--kho-truoc` có bản bank **cũ** phủ các ngày | 2 `NHẬN h1000` · 0 `NHẬN bank` · cảnh báo như (a) · 6 dòng `MƯỢN bank <ngày> ← <bản cũ>` · **chạy tiếp** | `ITL 6×47 (MƯỢN 6)` — **toàn bộ** dòng bank từ bản **cũ**; bank mới nằm trong họ h1000 *(0 ô)* |
| **(c)** đối chứng bank đủ cột | 4 `NHẬN` đúng họ *(NH-03 · NH-01 · NH-04 · NH-02)* | ghi bình thường |
| **(d)** chiều ngược *(đo bằng tiêu đề)*: H1000 + thêm cột `ID Payee` | `nhan_ho` ⇒ `NH-01` = **bank** *(H1000 thật ⛔ có cột — `BA-05 §Adapter D`)* | — |

**Phán:** **GHI NHẬN** `R0-R2-02` — ⛔ NÊN SỬA/CHẶN vì (1) tab bank của chủ là `Transaction Mapping L1`, **có** cột *(4 nguồn ở trên; chủ chỉ mất cột nếu tự xoá/ẩn khi xuất)*; (2) lượt **hiện ra**: `BG-396 §B2 mong` đòi *"4 dòng `NHẬN` … mỗi họ đúng một"* — (a) và (b) đều vi phạm ngay ở stdout, ⛔ cần mở REPORT; (3) ở (a) lượt ĐỎ, 0 byte. Nguy hiểm duy nhất là (b) — **chủ đưa bản bank cũ vào `~/lo_truoc/` để "cho qua"** — nên có dòng cảnh báo ở thông điệp:

> ⚠ **B2 — đọc dòng `NHẬN`:** mỗi họ ĐÚNG MỘT dòng. Nếu thấy **2 dòng `NHẬN h1000` và 0 dòng `NHẬN bank`** ⇒ DỪNG: tệp bank của bạn **thiếu cột `Mã đối tác (ID Payee)`** *(vân tay H1000 = bank bỏ cột này)*. Xuất lại bank từ tab `Transaction Mapping L1` *(có cột)*; ⛔ đưa bản bank cũ vào `~/lo_truoc/` để cho qua.

Backlog *(không chặn)*: cảnh báo có tên khi *0 bank ∧ ≥ 2 h1000* nói rõ `ID Payee`.

## 5 · Khối lệnh chủ `BG-396 §B` — chạy NGUYÊN VĂN, đối chiếu từng `mong` *(R2: `git archive isp/RI9` + venv chỉ có `requests`; B2 trên lô giả: bank hiển thị `M/D` + H1000/PLT chỉ có tháng 8)*

| `mong` của BG | In ra | |
|---|---|:-:|
| **B1** exit 0 | `exit=0` | ✅ |
| B1 `chuỗi ĐẠT · ITL 60×47 (MƯỢN 0) · CCR 36×37 …` | `chuỗi ĐẠT · ITL 60×47 (MƯỢN 0) · CCR 36×37 · 0.2s / 18 ngày = 0.0s/ngày · USD 0 USD — GIẢ: 0 lời gọi thật` | ✅ |
| B1 `cách ly: … vi phạm 0 · mạng vi phạm []` · `USD 0 USD — GIẢ: 0 lời gọi thật` · `KẾT: ĐẠT` | `cách ly: 128 tệp mở · vi phạm 0 · mạng vi phạm []` · `… USD 0 USD — GIẢ: 0 lời gọi thật` · `KẾT: ĐẠT` | ✅ |
| **B2** 4 dòng `NHẬN <họ> ← <tệp> · luật NH-0x · hàng tiêu đề n · N dòng [· ngày D/M\|M/D (suy từ N ô chắc)]`, mỗi họ đúng một | `NHẬN p100 ← fps.csv · luật NH-02 · hàng tiêu đề 2 · 36 dòng · bỏ cột …` · `NHẬN h1000 ← h1000_t8.csv · luật NH-03 · hàng tiêu đề 3 · 12 dòng` · `NHẬN bank ← ngan_hang.csv · luật NH-01 · hàng tiêu đề 3 · 60 dòng · ngày M/D (suy từ 33 ô chắc)` · `NHẬN plt ← plt_t8.csv · luật NH-04 · hàng tiêu đề 7 · 10 dòng` — hậu tố `ngày` **chỉ** ở bank | ✅ |
| B2 REPORT §1: 4 hàng, mỗi hàng 1 tệp; `NH-01/02/03/04`; `thuộc kỳ + MƯỢN = dùng` | bank 60+0=**60** · FPS 36+0=**36** · H1000 0+12=**12** · PLT 0+10=**10** | ✅ *(X3 sống: ⛔ bài giữ — `R0-R2-05`)* |
| B2 cột `cột email đã bỏ` của FPS = `Email Address, Email cấp quản lý/ liên quan PI` | đúng chuỗi ấy | ✅ |
| B2 H1000/PLT ⛔ dòng kỳ ⇒ `MƯỢN h1000 <tháng> ← <tệp> · vân tay tiêu đề …` *(và `plt`)* | `MƯỢN h1000 2026-08 ← h1000_t8.csv · vân tay tiêu đề 35efde9d27063933 · 12 dòng` · `MƯỢN plt 2026-08 ← plt_t8.csv · vân tay … · 10 dòng` | ✅ |
| B2 `ITL N×47`, N = cột `dùng` của hàng bank · `CCR …×37` | `ITL 60×47 (MƯỢN 0)` *(N = 60 = `dùng` bank)* · `CCR 36×37` | ✅ |
| B2 `CẢNH BÁO: họ bank: dòng của lô trải từ <ngày đầu> đến <ngày cuối>` | `… trải từ **2026-09-02** đến **2026-09-30** (18 ngày có dòng; 60 dòng) — so với kỳ 2026-09: đầu 2026-09-01 · cuối 2026-09-30` | ✅ |
| B2 REPORT có **Phạm vi vòng này**: H1000·PLT **0 ô**; ITL **A–AT 46/64**; **AU–BL 18 cột ⛔ sinh** | đoạn `**Phạm vi vòng này (cố định):** … **0 ô** ITL/CCR … **A–AT = 46** trong **64** … **AU–BL (18 cột …) ⛔ sinh**` | ✅ |
| B2 `cách ly: … vi phạm 0 · mạng vi phạm []` · `KẾT: ĐẠT` | `cách ly: 72 tệp mở · vi phạm 0 · mạng vi phạm []` · `KẾT: ĐẠT` | ✅ |
| B2 dòng 2 `sed -n '1,/^## 3/p'` in §1 · phạm vi · §2 · **mọi** cảnh báo | in từ đầu **tới và gồm** dòng `## 3 · Chuỗi agent`; `Cảnh báo (5):` + 5 bullet đủ | ✅ *(gồm dòng `## 3` — `R0-R2-06`)* |
| **B4** `head -1 … \| wc -l` mong 47 | **47** | ✅ |
| B4 `grep -c 'chưa đo được'` mong ≥ 3 × số tài khoản | **18** *(= 3 × 6 nhóm LE × TK × tiền tệ; ≥ 9)* | ✅ |
| B4 `0 tệp CSV chứa @` | `0 tệp CSV chứa @` *(quét cả `ITL_ADJUST_…_NGUON.csv`)* | ✅ |

⇒ **0 `mong` sai.** *(KẾT ở lô nhỏ 6–8 dòng có thể ĐỎ vì `0 ca` ghép — `R0-R1-11`, §B5 đã có hàng.)* R2 ⛔ chạy được **B3** *(THẬT)*; đường `--that` được R2 thử qua bài của Dev trong `--duong-nen` *(§6)* và qua máy chủ OpenRouter **giả** ở R1.

## 6 · Cổng — cây gộp thử, cụm PG `5445`
| cổng | kết |
|---|---|
| `--duong-nen --cong 5445` **MỘT lần, một mình** *(trên `thu/RI9`, sàn đặt 5775)* | **ĐẠT** · toàn bộ `12 failed, 5747 passed, 2 xfailed, 14 errors in 2082.37s` · **28 = 28** node id *(XFAIL 2 = 2 · thêm 0 · bớt 0)* · chạy **5775** *(mong ≥ 5775)* · skipped 0 · deselected 0 · web `3 failed, 687 passed in 212.47s` ⇒ **3 = 3** · chạy **690** *(≥ 690)* · `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` |
| `git status --porcelain` cây thử sau đường nền | chỉ **2** tệp sửa tay *(sàn 5775: `tools/dung_moi_truong_isp.sh` + `tests/test_dung_moi_truong_isp.py`)*, ⛔ tệp nào khác đổi |
| `lint-imports` *(`$R/.venv/bin/lint-imports`)* | `Contracts: 11 kept, 0 broken.` |
| `kiem_tai_lieu` — cây thử | K1–K6 OK · `579 file · 3.323 bảng · 1.021 ô ngày · 107 mã QĐ` |
| `quet_pii_repo` — cây thử | **ĐẠT** · `0` chỗ số TK cá nhân · `0` tệp |
| `kiem_tai_lieu` · `quet_pii_repo` — **sau khi thêm 2 tệp R2** *(worktree `isp/RI9`)* | `kiem_tai_lieu`: K1–K6 OK · `578 file · 3.319 bảng · 1.021 ô ngày · 107 mã QĐ` · `quet_pii_repo`: **ĐẠT** · `0` chỗ số TK cá nhân · `0` tệp *(cả hai chạy sau `git add` 2 tệp; sổ: 30 hàng × đúng 10 ô — đếm riêng bằng script, ⛔ chỉ tin K3)* |
| `test_ri_thang.py` bản sao đột biến sau trả nguyên | **79 passed** *(`diff -r` bản sao ↔ `git archive` tươi = 0)* |

*(Không chạy: `kiem_so_song` · `dong_bo_so_song` · `khop_owner --kiem` · `soi_bang_tuyen` · `kiem_thuyet_minh` · `pg_migrate` — ngoài danh sách cổng R2; WO ⛔ chạm schema/tuyến/màn. `kiem_so_song` đòi `.venv/Scripts/lint-imports.exe` — đường Windows cứng, đã ghi ở `BG-396 §E`.)*

## 7 · Việc kế *(cho orchestrator)*
1. **Gộp:** lặp 2 xung đột §1, sàn **5775 / 690**; thêm **P1** *(§3)* ⇒ sàn **5776** *(đo lại bằng `--collect-only`, ⛔ cộng tay)* **hoặc** ghi lý do chấp nhận `R0-R2-01`.
2. **Báo chủ:** ① **sha mới** của nhánh — chủ so `git rev-parse --short FETCH_HEAD` ở B0 *(`R0-R2-06`; mã giống hệt `c2c7fb4`, chỉ thêm 2 tệp `docs/`)*; ② dòng cảnh báo `NHẬN` ở §4; ③ trước B2: kiểm cột tiền của FPS *(`R0-R2-03`)*; ④ lô nhỏ ĐỎ `0 ca` = bình thường *(§B5)*.
3. **Backlog:** `R0-R2-02` *(cảnh báo tên cho 0 bank ∧ ≥ 2 h1000)* · `R0-R2-03` *(FPS tiền ⛔ đọc được ⇒ đếm/ĐỎ)* · `R0-R2-05` *(3 bài nhãn)* · `R0-R1-16/18/20` giữ.
4. Chủ chạy THẬT: số ô `AGENT` 0 hoặc thấp = chấp nhận *(#11)*; ĐỎ `VuotTran`/`CamGoiThat` theo §B5.

*(Ghi chú phương pháp: một lệnh `cd` vào cây thử lúc đo sàn đầu phiên — ⛔ ảnh hưởng số đo; mọi lệnh sau dùng `env -C`/`git -C`. R2 ⛔ mở dữ liệu thật · ⛔ gọi API thật.)*

## Dòng nhật ký §5
R2 cuối `KQ-398` — `ĐẠT CÓ ĐIỀU KIỆN` · 0 CHẶN · 1 NÊN SỬA *(thiếu bài, mã đúng)* · 5 GHI NHẬN · 38 đột biến *(32 cắn)* · R1 đóng 8/9 · sàn 5775/690.
