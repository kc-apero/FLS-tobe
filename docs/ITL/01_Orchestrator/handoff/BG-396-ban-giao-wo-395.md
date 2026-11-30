# BG-396 — bàn giao `WO-395` · R0 (ISP v3.2.2 Step 0) · lô 4 CSV ⇒ agent ⇒ ITL adjust + CCR tháng

| | |
|---|---|
| **Thuộc** | `WO-395` (ISP v3.2.2 Step 0 · R0 · làn DATA) |
| **Phát bởi** | `fls-dev` · 2026-11-30 |
| **Nhận** | `fls-test` (R1 → `KQ-397`; R2 cuối → `KQ-398`) · CHỦ (Cloud Shell — §B) |
| **Nhánh** | `claude/bold-galileo-zukpaf-isp/RI9` · nền = nhánh làm việc `98aeeff` (AP/ISP v3.2.2 + `isp/AP32` + `isp/OR`) ⊕ `isp/A204` ⊕ `isp/THANG` ⊕ WIP `2051ba8` |
| **Kho thật** | `KHONG_CHAM` — **0** lời gọi API thật · **0** lần chạm GCP từ phiên này (luật WO: CHỦ chạy `--that`) |

**Một câu:** `tools/chay_ri_thang.py --lo <thư mục CSV> --ky 2026-09 --ra <thư mục ra> [--kho-truoc <thư mục lô trước>] [--that --mo-hinh sonnet|opus]` — nhận 4 họ (bank · FPS = P100 · PLT · H1000) **bằng vân tay tiêu đề**, bỏ cột email trước khi đọc giá trị, **mượn** bản gần nhất trước đó khi thiếu họ/kỳ (cờ `MƯỢN`, ghi tệp + vân tay), chạy chuỗi A1→A4 cách ly (AC23) rồi ghi `ITL_ADJUST_<kỳ>.csv` (46 cột khuôn `ITL Ledge` + cờ) · `CCR_<kỳ>.csv` (một cột mỗi ngày; EBT·EBA·DIF = `chưa đo được`) · `BAO_CAO_<kỳ>.md` (một trang).

## A · Đã đổi

| Tệp | Vì sao |
|---|---|
| `tools/ri_thang.py` | lõi: lược đồ 4 họ (tên cột THẬT đã đo) · **vân tay nhận họ** (5 luật `NH-01…05`, tìm hàng tiêu đề trong 10 hàng đầu) · đọc CHỈ cột `LUOC_DO` (cột email ⛔ vào bộ nhớ) · ngày chuẩn hoá (ISO · `D/M/YYYY` · `D-Mon-YY` · `YYYYMM` · seri Sheets) · `lap_lo` = chọn dòng kỳ + **mượn** · kho TẠM (sqlite mặc định; pg tuỳ chọn) · khuôn ra ĐO `KHUON_ITL_DO` (46 cột) · `KHUON_CCR_NHAN` |
| `tools/chay_ri_thang.py` | CLI + luồng + `CanhDoc` (cách ly) + ITL/CCR/BÁO CÁO · chế độ THẬT = CÙNG đường `fleet_eval_voi.dung_ncc_ma_tran` (slug ghim, ZDR, trần) |
| `tools/sinh_lo_gia.py` | sinh lô 4 CSV GIẢ (giá trị tổng hợp, tiêu đề = chữ thật đo 30/11, tên tệp trung tính + XÁO thứ tự) |
| `fls/agent/skill_ri_thang/**` | bộ skill THÁNG (A1 4 họ · A3 bỏ `tu_sinh`/HD2 + `03_ccr_ngay` · A4 bỏ `cong_hd2`) — từ WIP, chữ CCR sửa theo quyết #9 |
| `fls/agent/chuoi.py` · `cong_skill.py` | từ WIP `2051ba8`: `goc_skill` (bộ skill theo agent) + cổng `khop_khai_thang` |
| `tests/agent/test_ri_thang.py` | **49** bài (§C) |
| `tools/dung_moi_truong_isp.sh` · `tests/test_dung_moi_truong_isp.py` | sàn `MONG_PYTEST_TOAN_BO` = thu thập THẬT (§E) |
| `docs/ITL/03_Dev/08_CHANGELOG_RELEASE.md` | một dòng |

**Gộp nhánh làm việc `98aeeff` vào RI9 KHÔNG sạch như dự kiến:** xung đột CHỈ ở sàn pytest (`tools/dung_moi_truong_isp.sh` + bài ghim) vì nhánh làm việc đã gộp `isp/OR` (5.594) còn RI9 gộp `isp/OR` riêng (5.485) ⇒ lấy bản nhánh làm việc rồi đặt lại = thu thập thật (§E). 0 xung đột ở `docs/`.

## B · Khối lệnh CHỦ (Cloud Shell `fp-a-project`) — chạy THẬT từng mô hình

**B0 · Đưa mã lên** (máy Windows, PowerShell, `C:\Users\Admin\Downloads\FLS-i2`):
```powershell
cd C:\Users\Admin\Downloads\FLS-i2
git fetch origin claude/bold-galileo-zukpaf-isp/RI9
git archive --format=tar.gz -o x.tar.gz FETCH_HEAD
git rev-parse --short FETCH_HEAD        # mong = sha cuối §G (tin nhắn của Dev). KHÁC ⇒ DỪNG, hỏi lại
```
Cloud Shell ⇒ ⋮ **Upload** `x.tar.gz` (vào `~`). Rồi **4 tệp CSV của lô** cũng Upload vào `~`, và (tuỳ chọn) các CSV của lô tháng trước vào `~/lo_truoc/`:
```bash
D=~/fls-ri9-$(date +%m%d-%H%M)                       # thư mục MỚI mỗi lần — ⛔ đè bản cũ (⛔ `set -e` trong Cloud Shell: một lệnh lỗi đóng cả phiên)
mkdir -p "$D" && tar -xzf ~/x.tar.gz -C "$D" && rm ~/x.tar.gz
[ -x ~/.fls-agent-venv/bin/python ] || python3 -m venv ~/.fls-agent-venv
~/.fls-agent-venv/bin/pip install -q requests         # đủ cho FAKE + THẬT (đo ở thư mục sạch: chỉ cần `requests`)
mkdir -p ~/lo_2026-09 ~/lo_truoc && chmod 700 ~/lo_2026-09 ~/lo_truoc
ls ~/*.csv                                            # mong: ĐÚNG 4 tệp lô (tên gì cũng được — nhận họ theo TIÊU ĐỀ)
mv ~/<tệp1>.csv ~/<tệp2>.csv ~/<tệp3>.csv ~/<tệp4>.csv ~/lo_2026-09/      # ⇐ gõ tên 4 tệp thật
cd "$D" && export PYTHONUTF8=1 && PY=~/.fls-agent-venv/bin/python
```
⛔ KHÔNG đặt CSV vào thư mục `$D` (đó là bản sao repo; lượt chạy từ chối thư mục lô/ra nằm trong repo).

**B1 · Tự thử máy (lô GIẢ, 0 đồng, ~2 giây)**
```bash
$PY tools/sinh_lo_gia.py --ra ~/lo_gia
$PY tools/chay_ri_thang.py --lo ~/lo_gia --ky 2026-09 --ra ~/ra_gia
```
`mong`: exit 0 · `chuỗi ĐẠT · ITL 60×47 (MƯỢN 0) · CCR 36×37 …` (36 = 6 nhóm LE×TK×tiền tệ × 6 dòng — vòng sửa `R0-R1-04`) · `cách ly: … vi phạm 0 · mạng vi phạm []` · `USD 0 USD — GIẢ: 0 lời gọi thật` · dòng cuối `KẾT: ĐẠT`. ĐỎ ở đây ⇒ môi trường (Python < 3.9? thiếu `requests`?) — dán lỗi nguyên văn.

**B2 · Lượt GIẢ trên 4 tệp THẬT của chủ (0 đồng — thấy ngay họ nào nhận · mượn gì · tệp nào đỏ TRƯỚC khi tốn tiền)**
```bash
$PY tools/chay_ri_thang.py --lo ~/lo_2026-09 --ky 2026-09 --ra ~/ra_2026-09_gia --kho-truoc ~/lo_truoc
sed -n '1,/^## 3/p' ~/ra_2026-09_gia/BAO_CAO_2026-09.md    # TỪ đầu ĐẾN trước §3: §1 bảng 4 họ · phạm vi · §2 MƯỢN · MỌI cảnh báo (⛔ cắt dòng — `R0-R1-09`)
```
`mong` (mỗi dòng PHẢI đúng, trừ chỗ ghi khác):
- stdout có **4 dòng `NHẬN <họ> ← <tệp> · luật NH-0x · hàng tiêu đề n · N dòng [· ngày D/M|M/D (suy từ N ô chắc)]`** (mỗi họ đúng một; dòng `ngày …` chỉ khi tệp có ngày dạng `a/b/YYYY` — thứ tự suy từ CẢ TỆP) và REPORT §1 có **4 hàng, mỗi hàng 1 tệp**, luật `NH-01`(bank) `NH-02`(FPS) `NH-03`(H1000) `NH-04`(PLT); cột `thuộc kỳ` + `MƯỢN` = `dùng`; cột `cột email đã bỏ` của FPS = `Email Address, Email cấp quản lý/ liên quan PI` (nếu tệp có).
- NẾU tệp H1000 / PLT của chủ ⛔ có dòng kỳ 2026-09 (đo 30/11 trên nguồn đọc được SA: **0 dòng** cả hai) ⇒ **mong thấy** dòng `MƯỢN h1000 <tháng sớm nhất-gần-nhất trước 2026-09> ← <tệp> · vân tay tiêu đề …` (và `MƯỢN plt …`); tháng mượn lấy từ chính tệp lô hoặc `~/lo_truoc`. ⛔ có tháng nào sớm hơn ⇒ `R-MUON-01` ĐỎ và NÊU HỌ: đưa tệp tháng trước vào `~/lo_truoc/` rồi chạy lại. Nếu tệp có dòng 2026-09 ⇒ ⛔ có dòng `MƯỢN` cho họ ấy (cũng đúng).
- `ITL N×47`: **N = số ở cột `dùng` của hàng bank** · `CCR …×37` (6 nhãn + 30 ngày + cờ) · dòng `CẢNH BÁO: họ bank: dòng của lô trải từ <ngày đầu> đến <ngày cuối>` — **so với ngày đầu/cuối tháng 9 bạn biết**: lô cụt đuôi lộ ở đây (`R0-R1-24`).
- REPORT có đoạn **Phạm vi vòng này**: H1000 · PLT **0 ô** ITL/CCR; ITL = **A–AT 46/64** cột, **AU–BL 18 cột ⛔ sinh** (ô trống ở đó là CHƯA LÀM, ⛔ lỗi).
- `cách ly: … vi phạm 0 · mạng vi phạm []` · `KẾT: ĐẠT` (chuỗi GIẢ ⇒ 0 lời gọi, 0 đồng).
- ĐỎ ⇒ bảng luật ở §B5. ⚠ **TRƯỚC khi chạy THẬT** (`R0-R1-10`): H1000 thật đo 30/11 có **0 dòng kỳ 2026-09** ⇒ đặt vào `~/lo_truoc/` một tệp H1000 có tháng **< 2026-09** (tháng 8/2026 nếu có, ⛔ thì tab 2025 ⇒ mượn 2025-12); PLT ĐỎ `R-NHAN-HO-01` ⇒ gửi TÊN cột (⛔ giá trị). Họ ĐỎ ⇒ **không** ghi ITL/CCR (đúng spec T8). Gửi lại `BAO_CAO_2026-09.md` (CHỈ số đếm + tên tệp + vân tay — ⛔ giá trị ô).

**B3 · THẬT — Sonnet 5.5 rồi Opus 5.5** (mỗi lượt trần **1,50 USD**; khoá đọc từ Secret Manager, ⛔ argv/echo):
```bash
export FLS_NHA_CUNG_CAP=openrouter FLS_CHO_GOI_API=1 FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1
unset ANTHROPIC_API_KEY FLS_GCP_PROJECT FLS_CLAUDE_WORKSPACE_ID
export OPENROUTER_API_KEY="$(gcloud secrets versions access latest --secret=fls-staging-openrouter-key --project=fp-a-project)"
for M in sonnet opus; do
  $PY tools/chay_ri_thang.py --lo ~/lo_2026-09 --ky 2026-09 --ra ~/ra_2026-09_$M --kho-truoc ~/lo_truoc \
      --that --mo-hinh $M --tran-usd 1.5
  echo "exit=$? ($M)"
done
unset OPENROUTER_API_KEY
```
`mong` — với MỖI mô hình:
- exit 0 và dòng cuối `KẾT: ĐẠT`; `chuỗi ĐẠT`.
- `USD … THẬT (usage.cost OpenRouter trả, N lời)` **≤ 1,5** (nhãn **THẬT** khi OpenRouter trả `usage.cost`; **ƯỚC** khi tính theo bảng giá — báo lại nhãn).
- dòng `…s / <D> ngày = <X>s/ngày` với **X ≤ 300** (chủ: ≤ 5 phút/ngày dữ liệu); REPORT §5 ghi `ĐẠT`.
- `cách ly: … vi phạm 0 · mạng vi phạm []` (mạng chỉ `openrouter.ai`).
- Số ô `AGENT` ở REPORT §4 (A2.04) **có thể 0 hoặc rất thấp** — recall A2.04 sau `WO-379` = 0,0–0,033 là **chủ đã chấp nhận** (#11), ⛔ coi là lỗi.
- ĐỎ vì `VuotTran` (chạm trần 1,50) ⇒ chuỗi dừng có tên, **ITL + CCR của máy vẫn ghi** (so được với kế toán), REPORT ghi lý do — gửi lại `BAO_CAO`.
- ĐỎ vì `CamGoiThat` ⇒ thiếu chốt/khoá (0 byte gửi đi): kiểm 3 biến `FLS_*` + khoá — ⛔ dán khoá.

**B4 · Kiểm đầu ra rồi tải về so với kế toán**
```bash
for M in gia sonnet opus; do R=~/ra_2026-09_$M
  echo "== $M"; ls -l $R | awk '{print $1, $5, $9}'
  head -1 $R/ITL_ADJUST_2026-09.csv | tr ',' '\n' | wc -l          # mong: 47 (46 khuôn + cờ MƯỢN)
  grep -c 'chưa đo được' $R/CCR_2026-09.csv                           # mong: ≥ 3 × số tài khoản (EBT·EBA·DIF mỗi dòng)
  grep -l '@' $R/*.csv || echo "0 tệp CSV chứa @"                     # mong: "0 tệp CSV chứa @"
done
for M in sonnet opus; do for F in ITL_ADJUST CCR BAO_CAO; do cloudshell download ~/ra_2026-09_$M/${F}_2026-09.$( [ $F = BAO_CAO ] && echo md || echo csv ); done; done   # hoặc ⋮ Download ở Cloud Shell
```
⛔ commit/dán lên chat tệp `ITL_ADJUST` · `CCR` (giá trị thật). Chỉ gửi `BAO_CAO_*.md` (CHỈ đếm). Cột `MƯỢN` ≠ rỗng = dòng dựng trên dữ liệu mượn (ITL: `MUON:bank` · `MUON:p100`; CCR: `MUON:bank:<ngày>;…`).

**B5 · ĐỎ nào = nghĩa gì**

| Dòng ĐỎ | Nghĩa · việc chủ làm |
|---|---|
| `R-NHAN-HO-01 … gần nhất họ X (… thiếu/thừa cột: [...])` | tệp ⛔ khớp vân tay họ nào; danh sách là TÊN cột còn thiếu so với họ gần nhất — kiểm xuất đúng tab, hàng tiêu đề trong 10 hàng đầu, mã hoá UTF-8 |
| `R-NHAN-HO-02` | tiêu đề khớp **≥ 2 họ** (tệp ghép hai bảng?) — ⛔ đoán; xuất lại từng bảng một tệp |
| `R-NGAY-01` | ngày `a/b/YYYY`: tệp TRỘN D/M và M/D, hoặc mọi ô ≤ 12 ⇒ ⛔ suy thứ tự — xuất ngày ISO `YYYY-MM-DD` (hoặc có ≥ 1 ô ngày > 12) |
| `R-TRUNG-01` | hai tệp CÙNG họ có dòng GIỐNG HỆT (vd. `bank (1).csv` tải hai lần) ⇒ tiền ×2 — bỏ một tệp |
| `DỪNG ở A2_PR_MAP/04… 0 ca trong công cụ` | lô ⛔ có giao dịch nào engine để trống mà có PM ứng viên (lô nhỏ). ITL + CCR **vẫn ghi và đúng**; chuỗi A3/A4 ⛔ chạy — gửi `BAO_CAO` (`R0-R1-11`) |
| `R-DOC-01` / `R-DOC-02` | tệp ⛔ UTF-8 / ⛔ phải CSV — xuất lại "CSV UTF-8" |
| `R-MUON-01 … họ H …` | thiếu họ/kỳ và ⛔ có bản trước ⇒ đưa tệp tháng trước vào `~/lo_truoc/` (hoặc nêu kỳ ⇒ tệp) rồi chạy lại |
| `R-KY-01` | dòng bank/FPS có ô ngày ⛔ đọc được — dòng CSV in kèm |
| `R-SO-01` | PS Nợ/Có ⛔ phải số — dòng CSV in kèm. Dạng hiển thị được CHUẨN HOÁ khi đọc: `500,000` · `1,234,567.89` (phẩy = nghìn) · `1.234.567,89` (chấm = nghìn) · `12,5` (thập phân); `1.234` (một chấm + 3 số) ⇒ coi NGHÌN + CẢNH BÁO mơ hồ. (⛔ để `parse_so` tự đoán: nó đọc `500,000` là **500** — sai 1000 lần, M19) |
| `CamGoiThat …` | thiếu chốt (`FLS_CHO_GOI_API` · `FLS_NHA_CUNG_CAP` · `FLS_OPENROUTER_DU_LIEU_XAC_NHAN` · khoá) — 0 byte đã gửi |
| `VuotTran …` | hết trần 1,50 USD giữa chừng |
| `CÁCH LY: …` | lượt đọc tệp/mạng ngoài danh sách cho phép (AC23) — dán dòng `VI PHẠM` ở REPORT §6 |

## C · Bằng chứng từng AC (`ISP v3.2.2 Step 0` mục 6: R0-1…R0-4 + quyết định chủ 30/11)

Đo trên **lô GIẢ** (`sinh_lo_gia.py --hat 7`: bank 60 · FPS 36 · H1000 12 · PLT 10 dòng; 4 tệp tên `tep_1…4.csv` xáo thứ tự; bài thêm: mượn FPS sổ mở · gộp nhiều tệp cùng họ · tiêu đề khác hoa/thường · 13 dạng số tiền hiển thị · Σ Nợ CCR = Σ Nợ tệp). Lượt GIẢ end-to-end (mô hình GIẢ): `chuỗi ĐẠT` · cổng A4 xanh cả 4 agent (A1 khớp 20/20 · A2 17/17 · A3 58/58 · A4 4/4) · `ITL 60×47` · `CCR 18×37` · cách ly **0 vi phạm** · 0 byte email ở đầu ra.

| AC / quyết định | Mong | Kết | Bài |
|---|---|---|---|
| R0-1 · bốn họ, đúng lược đồ (phần ĐỌC; phần XUẤT 4 CSV = `RI9-08`, bỏ) | 4 tệp ⇒ 4 họ đúng; hàng tiêu đề tìm trong 10 hàng đầu (đo: bank 3 · FPS 2 · H1000 3 · PLT 7) | **ĐẠT** | `test_nhan_ho_bang_van_tay_khong_theo_ten` (mẫu số 4 · luật `NH-01…04`) |
| #4 · nhận họ theo NỘI DUNG, ⛔ tên tệp | đổi tên bank thành `p100.csv` ⇒ vẫn bank | **ĐẠT** | `test_nhan_ho_doi_ten_tep_khong_doi_ket_qua` |
| #4 · tệp lạ ⇒ ĐỎ nêu luật | `R-NHAN-HO-01` + thoát 1 | **ĐẠT** | `test_nhan_ho_tep_la_do_co_ten_luat` · `test_nhan_ho_tieu_de_khuyet_cot_…` (bank dạng 7 = `NH-05`, đếm cột vắng) |
| #5 · MƯỢN tìm thấy | H1000 thiếu ⇒ mượn kỳ 2026-08 của lô trước: in tệp + vân tay, đúng 1 lần | **ĐẠT** | `test_muon_thang_h1000_tu_kho_truoc_tim_thay` · `test_muon_thang_trong_chinh_tep_lo` (tab năm: tháng 8 ngay trong tệp) |
| #5 · MƯỢN bank theo NGÀY + cờ | dòng ITL mượn = số dòng mượn, cờ `MUON:bank`; CCR cờ theo ngày | **ĐẠT** | `test_muon_ngay_bank_co_co_muon_o_itl_va_ccr` |
| #5 · ⛔ có bản trước ⇒ ĐỎ có tên | `R-MUON-01` nêu họ; ⛔ ghi ITL/CCR; kỳ SAU ⛔ mượn | **ĐẠT** | `test_muon_khong_co_ban_truoc_la_do_co_ten` (a: không khai · b: chỉ có kỳ 2026-10) |
| #7 · bỏ 2 cột email trước khi đọc giá trị | `bo_cam` = 2 tên · 0 byte email ở kho/ITL/CCR/BÁO CÁO/nhật ký/yêu cầu gửi mô hình | **ĐẠT** | `test_rieng_tu_*` (3) — mẫu số: tệp nguồn CÓ email giả (Đ3) |
| R0-3 · khuôn ITL = đo | **46** cột (A–R 18 + S…AT 28) + 1 cờ; khối j = `S`+4j; ghim `KHOI`/`TEN_KHOI` = `dung_bo_thang` | **ĐẠT** | `test_khuon_itl_do_46_cot_va_ghim_voi_bo_thang` · `test_khuon_itl_va_ccr_ghi_ra_dung_so_cot` |
| #2 · CCR một cột mỗi ngày | 6 nhãn + 30 ngày (`1-Sep-26`…`30-Sep-26`) + cờ | **ĐẠT** | `test_khuon_itl_va_ccr_ghi_ra_dung_so_cot` |
| #9 · EBT·EBA·DIF | `chưa đo được` ở MỌI ô ngày (⛔ `0`, ⛔ trống); mẫu số 3 TK × 3 dòng = 9 | **ĐẠT** | `test_ccr_ebt_eba_dif_la_chua_do_duoc_khong_phai_0_hay_trong` |
| R0-2 · cách ly (AC23) | tệp mở ⊆ cho phép; `docs/` · `tests/` bị chặn; mạng theo TÊN MÁY (DNS) | **ĐẠT** | `test_cach_ly_*` (4) — gồm canh CÓ RĂNG: một bước lén đọc `docs/…` ⇒ lượt ĐỎ `CÁCH LY` |
| #3/#6 · hai mô hình · trần 1,50 | `--that` đòi `--mo-hinh`; slug ghim đúng; trần 1,5; ⛔ lộ khoá; qua máy chủ OpenRouter GIẢ: cả A1·A2·A3 gọi ĐÚNG slug, nhật ký chỉ đếm, hết trần ⇒ ĐỎ nhưng vẫn ghi ITL/CCR | **ĐẠT** | `test_that_doi_mo_hinh_va_tran_mac_dinh` · `test_that_gia_hai_mo_hinh_chay_het_chuoi_va_ghi_nhat_ky[sonnet,opus]` · `test_that_gia_vuot_tran_dung_co_ten_…` |
| R0-4 · so đáp án ở tiến trình riêng | **KHÔNG LÀM** (ngoài lệnh orchestrator 30/11): lượt này ⛔ có đáp án trong tay — chủ so tay với kế toán; chuỗi chạy với `dap_an={"noi": {}}` | — | — |

## D · Bảng đột biến (Đ5 — phá → chạy bài canh → cắn → trả nguyên)

Script ngoài repo (`dot_bien.py` ở scratchpad): mỗi phép thay ĐÚNG 1 chỗ (mẫu khớp ≠ 1 lần ⇒ ĐỎ `⛔ đo được`), chạy bài canh, **trả byte gốc + xoá `__pycache__`** (⚠ bia: M12 thay `1.5 `→`5.0 ` cùng kích cỡ + cùng giây ⇒ Python dùng `.pyc` cũ ⇒ bài đỏ GIẢ sau khi đã trả nguyên — script nay xoá cache). Sau trả: **49 passed**. **19/19 CẮN**.

| # | Tệp | Phá | Bài canh cắn | Kết |
|---|---|---|---|---|
| M1 | `ri_thang.py` | nhận họ theo TÊN tệp (`p.stem`) | `test_nhan_ho_doi_ten_tep_khong_doi_ket_qua` | CẮN |
| M2 | `ri_thang.py` | bỏ ĐỎ tệp lạ | `test_nhan_ho_tep_la_do_co_ten_luat` | CẮN |
| M3 | `ri_thang.py` | tắt mượn THÁNG | `test_muon_thang_*` | CẮN |
| M4 | `ri_thang.py` | bỏ `R-MUON-01` (rỗng im lặng) | `test_muon_khong_co_ban_truoc_la_do_co_ten` | CẮN |
| M5 | `ri_thang.py` | tắt mượn NGÀY bank | `test_muon_ngay_bank_co_co_muon_o_itl_va_ccr` | CẮN |
| M6 | `chay_ri_thang.py` | không ghi cột cờ `MƯỢN` ở ITL | `test_muon_ngay_bank_…` | CẮN |
| M7 | `ri_thang.py` | giữ cột `Email Address` ở lược đồ FPS | `test_rieng_tu_bo_hai_cot_email_truoc_khi_doc` | CẮN |
| M8 | `ri_thang.py` | khối thiếu cột `MID` | `test_khuon_itl_do_46_cot_…` | CẮN |
| M9 | `ri_thang.py` | EBT/EBA/DIF ghi `0` | `test_ccr_ebt_eba_dif_la_chua_do_duoc_…` | CẮN |
| M10 | `chay_ri_thang.py` | gỡ cấm `docs/` `tests/` khỏi canh | `test_cach_ly_xet_cam_docs_tests_va_cho_phep_lo` | CẮN |
| M11 | `chay_ri_thang.py` | `--that` không đòi `--mo-hinh` | `test_that_doi_mo_hinh_va_tran_mac_dinh` | CẮN |
| M12 | `chay_ri_thang.py` | trần mặc định 5 USD | `test_that_doi_mo_hinh_va_tran_mac_dinh` | CẮN |
| M13 | `chay_ri_thang.py` | canh mạng bỏ tra DNS | `test_cach_ly_mang_ghi_ten_may_tu_dns_khong_phai_ip` | CẮN |
| M14 | `ri_thang.py` | tắt mượn FPS sổ mở | `test_muon_p100_so_mo_khi_lo_khong_co_tep_fps` | CẮN |
| M15 | `ri_thang.py` | bỏ cảnh báo GỘP nhiều tệp cùng họ | `test_nhieu_tep_cung_ho_duoc_gop_va_canh_bao` | CẮN |
| M16 | `chay_ri_thang.py` | CLI ⛔ in dòng `NHẬN <họ> ← <tệp>` | `test_cli_in_dong_nhan_ho_cho_chu_thay_ngay` | CẮN |
| M17 | `ri_thang.py` | phép CHIẾU cột phân biệt hoa/thường (vân tay thì không ⇒ nhận họ nhưng đọc ô rỗng) | `test_tieu_de_khac_hoa_thuong_va_khoang_trang_van_nhan_va_doc_dung_cot` | CẮN |
| M18 | `ri_thang.py` | bỏ chuẩn hoá tiền khi đọc | `test_so_tien_dang_hien_thi_vao_dung_ca_itl_va_ccr` | CẮN |
| M19 | `ri_thang.py` | `500,000` đọc thành thập phân (bia `parse_so`) | `test_chuan_so_phay_nghin_khong_bi_doc_thanh_thap_phan[…]` | CẮN |

⚠ **Bia đã bắt khi tự soi (ghi để R1 đừng tìm lại):** bản WIP canh mạng theo `socket.connect` (địa chỉ **IP**) ⇒ khi chủ chạy THẬT, `openrouter.ai` ⇒ IP lạ ⇒ lượt ĐỎ GIẢ. Nay canh theo **tên máy tra DNS** (`socket.getaddrinfo`); IP chỉ đếm. M13 chứng minh canh cắn.

## E · Cổng (container cloud, cụm PG 16 cổng **5435**)

Đo (vòng 1, trước R1) trên commit mã **`c49f968`**; **vòng sửa sau R1 đo lại ở mục H trên `1effd65`** (số dưới đây là của vòng 1). Lượt đường nền ĐẦU (trên `0532c61`, `5738` bài) ĐỎ `thêm 1` = `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` (`RI9-11`) ⇒ đã sửa MÃ (chuyển hằng), ⛔ sửa bài, ⛔ lấy số từ lượt ấy.

| cổng | kết | dán |
|---|---|---|
| `--duong-nen --cong 5435` (MỘT lần cuối, một mình) | **ĐẠT** | toàn bộ `12 failed, 5710 passed, 2 xfailed, 14 errors in 1892.25s` · `[ĐẠT] đường nền toàn bộ tập đỏ + XFAIL = đường nền: 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5738 bài (mong ≥ 5738) · skipped 0 · deselected 0` · web `3 failed, 687 passed in 205.37s` · `[ĐẠT] … 3 = 3 node id … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` |
| sàn | **5738** (toàn bộ) · **690** (web) | `pytest --collect-only` ⇒ `5738 tests collected` = nền nhánh làm việc `98aeeff` (5594) + `isp/A204` + `isp/THANG` + 49 (`test_ri_thang.py`); ghim ở `tools/dung_moi_truong_isp.sh` + `tests/test_dung_moi_truong_isp.py` CÙNG commit |
| `git status --porcelain` NGAY sau đường nền | **0** dòng | |
| `tests/agent/test_ri_thang.py` | **49 passed** | sau 19 đột biến trả nguyên: `49 passed` (§D) |
| `lint-imports` | **ĐẠT** | `Contracts: 11 kept, 0 broken.` |
| `quet_pii_repo.py` | **ĐẠT** | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `kiem_tai_lieu.py` | **ĐẠT** | `✅ cong tai lieu DAT — … (575 file, 3302 bang, 1018 o ngay, 107 ma QD)` — K1–K6 OK |
| `soi_bang_tuyen.py` | **ĐẠT** | `✅ ban khai KHOP SQL that o ca 49 tuyen` |
| `kiem_thuyet_minh.py` | **ĐẠT** | `✅ CONG THUYET MINH DAT — 35/35 nut co mat trong CA 2 ban` |
| `khop_owner.py --kiem` | **ĐỎ CÓ SẴN** | `A1 · B1 · C6 ⛔ DOI TRANG THAI … ⛔ khoi trong lo trinh LECH voi ban sinh lai` + `C5b ⛔ KHONG DO DUOC — so RONG … fls_itl` — **cùng đúng các dòng** khi chạy trên `98aeeff` (nhánh làm việc, ⛔ có mã của WO này) ⇒ ⛔ do WO-395 (kho 5435 `fls_itl` rỗng); 0 tệp `docs/` của bảng đối chiếu bị đổi |
| `kiem_so_song.py` · `dong_bo_so_song.py` | **⛔ CHƯA CHẠY** | `FileNotFoundError: …/.venv/Scripts/lint-imports.exe` (đường Windows cứng trong công cụ) — cũng đúng trên `98aeeff`; môi trường Linux của phiên |
| `pg_migrate` | ⛔ CHƯA CHẠY | WO ⛔ chạm schema |


## F · Sổ phát hiện (10 cột) — Dev tự thấy còn yếu

| # | Mã | Mức | Tệp:dòng | Hiện tượng | Đo | Nguyên nhân | Sửa | Bài canh | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `RI9-01` | NÊN | `ri_thang.py` `LUAT_NHAN` | Vân tay PLT `NH-04` = {`No Transactions Per Vendor` · `PE Amount` · `PM Amount` · `ITL ID`} dựng từ MID 3 (hàng 7) + CFA1 (`gi_cfa1.py`); PLT thật của chủ **chưa thấy** ⇒ có thể ĐỎ `R-NHAN-HO-01` | 0 tệp PLT thật đã mở (Đ3) | quyết #10: lược đồ PLT theo tệp chủ | `--kho-truoc`/gửi tên cột thiếu (REPORT nêu) ⇒ sửa 1 dòng | `test_nhan_ho_*` (tệp giả) | MỞ — chờ B2 của chủ |
| 2 | `RI9-02` | NÊN | `ri_thang.py` `phan_tich_ngay` · `chuan_so` | Ngày/số CSV chủ xuất ở dạng HIỂN THỊ theo locale: ngày `a/b/YYYY` mơ hồ (coi D/M, ĐÁNH DẤU + đếm); tiền `1.234` mơ hồ (coi NGHÌN, đếm). Bia đã vá: `parse_so` đọc `500,000` là 500 (⇒ tiền sai 1000 lần, im lặng; `engine_thang` còn bỏ PM line vì `Decimal("500,000")` lỗi) ⇒ chuẩn hoá khi ĐỌC | `test_phan_tich_ngay_*` · `test_chuan_so_*` (13 dạng) · `test_so_tien_dang_hien_thi_…` (Σ Nợ CCR = Σ Nợ tệp) | CSV hiển thị theo locale | cảnh báo `CẢNH BÁO` in kèm tệp | M18 · M19 | ĐÃ VÁ phần nghìn · GHI NHẬN phần mơ hồ |
| 3 | `RI9-03` | GHI | `ri_thang.py` `lap_lo` | Ngày bank KHÔNG có dòng ở lô lẫn lô trước ⇒ **cảnh báo + để trống** (⛔ ĐỎ): cuối tuần hợp lệ. Chỉ ĐỎ khi cả họ 0 dòng. Spec nói "dữ liệu ngày theo ngày; ⛔ có bản ⇒ ĐỎ" — Dev chọn phương án hẹp (giả định, chờ BA) | mẫu: 12/30 ngày ở lô giả | ngày không giao dịch ≠ thiếu tệp | đổi thành ĐỎ nếu BA muốn | `test_muon_khong_co_ban_truoc_…` (họ 0 dòng) | GIẢ ĐỊNH |
| 4 | `RI9-04` | GHI | `chay_ri_thang.py` `dung_itl` | H1000 · PLT được nhận · đếm · MƯỢN nhưng **chưa vào ô ITL nào** (ITL = một dòng mỗi giao dịch bank; engine `WO-375` chỉ dùng bank + FPS) ⇒ cờ `MƯỢN` ở ô chỉ có `bank`·`p100`; mượn H1000/PLT chỉ ghi ở REPORT §2 | REPORT ghi rõ | engine tháng ⛔ có dòng H1000/PLT | bước sau (T1·O1) | — | GIẢ ĐỊNH |
| 5 | `RI9-05` | GHI | `ri_thang.py` `ITL_A_R` | ~~`File đính kèm: Khác` · `No` luôn TRỐNG~~ — **ĐÃ ĐỌC** (29 cột bank; `R0-R1-15`); còn `ITL ID` (R) TRỐNG = công thức AS-IS | 1/46 cột | lược đồ đọc | thêm 2 tên | `test_R0_R1_15_…` | ĐÃ VÁ · `ITL ID` GHI NHẬN |
| 6 | `RI9-06` | GHI | `chay_ri_thang.py` `dung_ccr` | CCR nhãn `Bank` luôn rỗng (4 tệp ⛔ có ánh xạ TK → ngân hàng); `Entity` = `LE` nhiều nhất của cặp (TK, tiền tệ) | — | quyết #9 | tệp thứ 5 | — | GHI NHẬN |
| 7 | `RI9-07` | GHI | `sinh_lo_gia.py` | Lô GIẢ: A2.04 chỉ nhận 0 ca gửi mô hình (8 ca bị MÃ chặn `CHAN-L3`; 22 `khong_ung_vien`) ⇒ đường ô `AGENT` chạy trên GIẢ **chưa có ô AGENT**; ô `AGENT` thật chỉ thấy ở lượt THẬT của chủ | `a204: so_ca 8 · de_nguoi 8` | bể ca ghép tổng hợp nhỏ | chủ B3 | — | GHI NHẬN |
| 8 | `RI9-08` | GHI | — | `tools/xuat_ri_csv.py` **chưa viết** (ISP ghi sở hữu; chủ 30/11: "chủ tự chuẩn bị 4 tệp ⇒ tuỳ chọn, làm cuối hoặc bỏ") — bỏ | — | phạm vi | WO riêng nếu cần | — | BỎ (theo lệnh) |
| 9 | `RI9-09` | GHI | `chay_ri_thang.py` `dung_ca` | Dữ liệu RỜI MÁY khi `--that`: CHỈ ca A2.04 (≤ 400, hình A·B·C): số tiền · tiền tệ · ngày · mã TK sổ · **Diễn giải** · mã PM của ứng viên; A1/A3 chỉ nhận ĐẾM + vân tay. Đi qua OpenRouter **ZDR** (chủ duyệt 29/11). Email ⛔ tới đây (bài `…hai_mo_hinh…` soi từng thân yêu cầu) | bài soi `yeu_cau` | thiết kế `WO-379` | — | `test_that_gia_hai_mo_hinh_…` | GHI NHẬN |
| 10 | `RI9-10` | GHI | `test_ri_thang.py` | **Chưa chạy trên tệp THẬT** (⛔ trong phiên cloud): vân tay + định dạng ngày/số của chủ là phần RỦI RO DUY NHẤT còn lại của đường chắc chắn; B2 (lượt GIẢ 0 đồng) tồn tại để lộ nó TRƯỚC khi tốn tiền | — | luật WO | B2 | — | MỞ |
| 11 | `RI9-11` | GHI | `tools/ri_thang.py:123` | Bài `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` (quét `tools/*.py` tìm cặp chữ `Reference number` + nhãn tiền tệ) ĐỎ vì nhãn CCR `…Currency…` đứng cạnh cột FPS `Reference number` trong cùng tệp — đường nền lượt 1 (`5738` bài) báo `thêm 1` ⇒ chuyển `KHUON_CCR_NHAN` sang `chay_ri_thang.py` (bài ⛔ sửa, ⛔ miễn trừ) | đường nền: `29 (XFAIL 2) · thêm 1` | heuristic quét chữ, ⛔ phân biệt khai ánh xạ với nhãn CCR | chuyển hằng; chạy lại đường nền | bài gốc | ĐÃ VÁ |

## G · Báo lại orchestrator

- Mã `c49f968` (gate đo trên chính nó) · BG-396 ở commit kế (tài liệu). **SHA cuối** = ngọn nhánh `isp/RI9` trong tin nhắn `send_message` của Dev cho orchestrator (⛔ ghi trong tệp này: một tệp ⛔ chứa hash của chính commit chứa nó).
- Chủ so `git rev-parse --short FETCH_HEAD` (B0) với SHA ấy; KHÁC ⇒ DỪNG.
- Việc còn lại cho orchestrator: R1 `KQ-397` (fls-test) → vòng sửa nếu có → R2 cuối `KQ-398` → gộp bằng `isp-gop-buoc` (đường nền sàn đã = thu thập thật, ⛔ cộng tay).
- Câu chỉ chủ trả lời được: **4 tệp CSV thật có khớp vân tay không** (B2, 0 đồng). Mọi thứ khác Dev đã chọn phương án hẹp nhất (§F `GIẢ ĐỊNH`).

## H · Vòng sửa sau R1 (`KQ-397` · TRƯỢT · 1 CHẶN · 8 NÊN SỬA · 15 GHI NHẬN)

Nền `0b00a58` (fast-forward). Mỗi mục: bài viết TRƯỚC khi sửa ĐỎ vì đúng lý do (đột biến = đúng chỗ lỗi cũ) rồi xanh. Script đột biến `dot_bien.py` (ngoài repo): **39 phép, 39 CẮN**, sau trả nguyên **79 passed**. ⚠ Dấu vết `.pyc` cũ từng làm đột biến trả nguyên vẫn đỏ — script nay xoá `__pycache__` + đẩy mtime.

| Mã R1 | Mức | Thay đổi (tệp) | Bài canh | Đột biến ĐỎ | Trạng thái |
|---|---|---|---|---|---|
| `R0-R1-01` | **CHẶN** | `ri_thang.py` `suy_thu_tu_ngay` + `doc_tep` hai lượt: thứ tự `D/M`·`M/D` suy từ ô CHẮC CHẮN (`a>12` ⇒ D/M · `b>12` ⇒ M/D) của **CẢ TỆP**, rồi đọc mọi ô theo thứ tự ấy; có cả hai chiều ⇒ ĐỎ `R-NGAY-01` (trộn); ⛔ ô chắc mà còn ô mơ hồ ⇒ ĐỎ `R-NGAY-01` (⛔ đoán từng ô). In `ngày D/M\|M/D (suy từ N ô chắc)` ở stdout + REPORT. *Điều khoản "dòng rơi khỏi kỳ vì ô mơ hồ ⇒ ĐỎ" được **bao**: ô mơ hồ mà ⛔ bằng chứng đã ĐỎ ngay; có bằng chứng thì thứ tự cố định cho cả tệp ⇒ ⛔ còn ô "mơ hồ".* | `test_R0_R1_01_thu_tu_ngay_suy_tu_ca_tep_du_60_tren_60[VN,US]` (60/60 ⛔ 35) · `…toan_o_mo_ho_la_do_R_NGAY_01…` · `…tep_tron_hai_thu_tu_la_do` · `…iso_va_o_chac_chan_khong_can_suy` | R1-01a (đọc từng ô) · R1-01b (bỏ ĐỎ toàn mơ hồ) · R1-01c (bỏ ĐỎ trộn) | ĐÃ VÁ |
| `R0-R1-02` | NÊN SỬA | `_DMON` thử 4 số trước + `(?!\d)` | `test_phan_tich_ngay_cac_dang[02-Sep-2026,2-Sep-2026,02-Sep-26]` · `test_R0_R1_02_…` | R1-02 | ĐÃ VÁ |
| `R0-R1-03` | NÊN SỬA | `lap_lo`: hai tệp cùng họ có ≥ 1 dòng GIỐNG HỆT ⇒ ĐỎ `R-TRUNG-01` (nêu 2 tệp + số dòng); chữ cảnh báo "⛔ KHỬ trùng giữa các tệp" | `test_nhieu_tep_cung_ho_dong_giong_het_la_do_R_TRUNG_01…` (ITL 60 ⛔ 120; ⛔ ghi ITL/CCR) · `…khac_dong_duoc_gop…` (đối chứng: dòng KHÁC ⇒ cộng) | R1-03 | ĐÃ VÁ |
| `R0-R1-04` | NÊN SỬA | `tinh_ccr` khoá `(LE, TK, tiền tệ)`; `dung_ccr` nhãn `Entity` = LE của KHOÁ (⛔ "LE nhiều nhất"); B1 `mong` CCR **36×37** | `test_R0_R1_04_ccr_khoa_theo_phap_nhan_LE…` (3.000 và 40.000, ⛔ 43.000) | R1-04 | ĐÃ VÁ |
| `R0-R1-05` | NÊN SỬA | `nhan_ho`: **≥ 2 HỌ** khớp ⇒ `R-NHAN-HO-02` (⛔ xét số tên). Đối chứng: bank L1 khớp NH-01+NH-05 = cùng họ ⇒ ⛔ HO-02. ⚠ Bank THIẾU `Mã đối tác (ID Payee)` vẫn nhận là H1000 (H1000 ≡ L1 bỏ `ID Payee` — không phân biệt được bằng tiêu đề; bản chất thiết kế) | `test_R0_R1_05_tieu_de_khop_hai_ho_la_do_R_NHAN_HO_02` (bank+FPS · bank+PLT · FPS+PLT) · `test_R0_R1_07_mot_ho_cho_dung_…` | R1-05 (≡ N5) | ĐÃ VÁ |
| `R0-R1-06` | NÊN SỬA | REPORT mọi lượt (kể cả ĐỎ) có đoạn **Phạm vi vòng này**: H1000·PLT 0 ô ITL/CCR; ITL = A–AT 46/64, AU–BL 18 cột ⛔ sinh | `test_R0_R1_06_bao_cao_noi_thang_hai_dieu_khong_lam_o_MOI_luot` (lượt xanh + lượt ĐỎ) | R1-06 | ĐÃ VÁ |
| `R0-R1-07` | NÊN SỬA | 8 bài mới giết 8 đột biến sống sót của R1 (N2·N3·N5·N6·N7·N8·N9·N10); N7: thêm đột biến CẢ `chmod` (bản R1 chỉ đổi `open`, tương đương) | `test_R0_R1_07_N2/N3/N6/N7/N8/N9/N10` (N3/N10 có ≥ 2 ứng viên khác tháng/khác `mtime`) | N2 · N3 · R1-05 · N6 · N7a · N7b · N8 · N9 · N10 | ĐÃ VÁ |
| `R0-R1-08` | NÊN SỬA | `chuan_so`: nghìn = `[1-9]\d{0,2}(,\d{3})+`; `0,500` · `00,500` · `01,234` ⇒ thập phân + cờ; `1,234` · `500,000` cờ mơ hồ ĐỐI XỨNG với `1.234` (cảnh báo đếm, ⛔ ĐỎ) | `test_chuan_so_*` 25 dạng (liệt kê hết lớp nghìn↔thập phân) | R1-08 · M19 | ĐÃ VÁ |
| `R0-R1-09` | NÊN SỬA | B2: `sed -n '1,/^## 3/p'` (tới §3, ⛔ số dòng cố định) + CẢNH BÁO in ĐỦ (`R0-R1-17`) | `test_R0_R1_17_canh_bao_in_du_khong_cat` (đếm bullet = đếm stdout) | R1-17 | ĐÃ VÁ |
| `R0-R1-10` | GHI | khối lệnh §B2: đặt tệp H1000 tháng < 2026-09 vào `~/lo_truoc/` TRƯỚC khi chạy; PLT đỏ ⇒ gửi tên cột (đã thêm) | — | — | GIẢ ĐỊNH (spec) — cờ `--cho-thieu` để vòng sau |
| `R0-R1-11` | GHI | §B5 thêm hàng `DỪNG ở A2_PR_MAP… 0 ca` | — | — | ĐÃ VÁ (tài liệu) |
| `R0-R1-12` | GHI | nhật ký `--that` `chmod 0600` | `test_that_gia_hai_mo_hinh…` (mode `0o600`) | R1-12 | ĐÃ VÁ |
| `R0-R1-13` | GHI | `--that` 0 lời gọi ⇒ nhãn `THẬT: 0 lời gọi` | — (nhánh cần chốt qua + chuỗi dừng trước lời đầu) | — | ĐÃ VÁ (một dòng) |
| `R0-R1-14` | GHI | ghi nhận: canh AC23 = **đo mở tệp/tên máy của tiến trình Python**, ⛔ sandbox (mù với `subprocess` · `sqlite3.connect` · `os.listdir`); số `tệp DỮ LIỆU đã mở` lượt đầu có thể cao hơn (`.pyc` tạm) | — | — | GHI NHẬN |
| `R0-R1-15` | GHI | bank đọc 29 cột (`File đính kèm: Khác` · `No` ⇒ ITL `O` · `Q`) | `test_R0_R1_15_…` (60/60 ô `No`) | R1-15 | ĐÃ VÁ |
| `R0-R1-16` | GHI | chờ BA chốt "ngày thiếu ⇒ cùng ngày ở bản cũ hơn" (Dev đã nêu `RI9-03`) | — | — | GIẢ ĐỊNH (chờ BA) |
| `R0-R1-17` | GHI | cảnh báo in ĐỦ (stdout + REPORT `Cảnh báo (N)`) | `test_R0_R1_17_…` | R1-17 | ĐÃ VÁ |
| `R0-R1-18` | GHI | chuyển BA (`25·29` vs `64`) | — | — | CHUYỂN BA |
| `R0-R1-19` | GHI | REPORT nhãn "**trung bình** cả lô ÷ số ngày có dòng — ⛔ thời gian một ngày" | — | — | ĐÃ VÁ (nhãn) |
| `R0-R1-20` | GHI | thông điệp `kiem_chot_that` thuộc `fls/agent` (ngoài làn R0) — backlog | — | — | BACKLOG |
| `R0-R1-21` | GHI | ghi đúng nghĩa: bỏ cột email = **không GIỮ** (whitelist `LUOC_DO`), `csv.reader` vẫn phân tích hàng thô trong ≤ 10 hàng đầu + từng hàng rồi chiếu | — | — | GHI NHẬN |
| `R0-R1-22` | GHI | cảnh báo "N dòng thiếu `Tài khoản` ⇒ nhóm `Mã TK sổ` rỗng" | (qua `lap_lo`) | — | ĐÃ VÁ (một dòng) |
| `R0-R1-23` | GHI | dòng MA (⛔ ngày · ⛔ Số CT · Nợ · Có · TK) ⇒ bỏ + đếm, ⛔ ĐỎ (bank/FPS) | `test_R0_R1_23_dong_ma_…` (60/60, không ĐỎ) | R1-23 | ĐÃ VÁ |
| `R0-R1-24` | GHI | cảnh báo "dòng của lô trải từ ngày đầu đến ngày cuối (N ngày)" (lô cụt đuôi lộ ngay) | `test_R0_R1_17_…` (≥ 2 cảnh báo) | — | ĐÃ VÁ (một dòng) |

**Sổ phát hiện — cập nhật trạng thái (10 cột của sổ `SO_PHAT_HIEN_ISP-3.2_R0.md`; Dev ⛔ ghi vào sổ của `fls-test`, trạng thái đề xuất để R2 đóng):** `R0-R1-01 … 09` ⇒ **ĐÃ VÁ — chờ R2 đóng** · `R0-R1-12 · 13 · 15 · 17 · 19 · 22 · 23 · 24` ⇒ ĐÃ VÁ · `R0-R1-11` ⇒ ĐÃ VÁ (tài liệu) · `R0-R1-10 · 16` ⇒ GIẢ ĐỊNH · `R0-R1-14 · 21` ⇒ GHI NHẬN · `R0-R1-18` ⇒ CHUYỂN BA · `R0-R1-20` ⇒ BACKLOG.

**Cổng vòng sửa:** Đo trên commit mã **`1effd65`** (commit sau chỉ điền mục này — tài liệu):

| cổng | kết | dán |
|---|---|---|
| `--duong-nen --cong 5435` (MỘT lần, một mình) | **ĐẠT** | toàn bộ `12 failed, 5740 passed, 2 xfailed, 14 errors in 1977.78s` · `[ĐẠT] đường nền toàn bộ tập đỏ + XFAIL = đường nền: 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5768 bài (mong ≥ 5768) · skipped 0 · deselected 0` · web `3 failed, 687 passed in 211.62s` · `[ĐẠT] … 3 = 3 node id … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` |
| sàn | **5768** (toàn bộ) · **690** (web) | `pytest --collect-only` ⇒ `5768 tests collected` = 5738 − 49 + 79 (`test_ri_thang.py`); ghim cùng commit |
| `git status --porcelain` NGAY sau đường nền | **0** dòng | |
| `tests/agent/test_ri_thang.py` | **79 passed** | sau 39 đột biến trả nguyên |
| `lint-imports` | **ĐẠT** | `Contracts: 11 kept, 0 broken.` |
| `quet_pii_repo.py` | **ĐẠT** | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `kiem_tai_lieu.py` | **ĐẠT** | `✅ cong tai lieu DAT — … (577 file, 3310 bang, 1020 o ngay, 107 ma QD)` |
| `soi_bang_tuyen.py` · `kiem_thuyet_minh.py` | **ĐẠT** | `✅ ban khai KHOP SQL that o ca 49 tuyen` · `✅ CONG THUYET MINH DAT — 35/35 nut co mat trong CA 2 ban` |
| `khop_owner --kiem` · `kiem_so_song` · `dong_bo_so_song` | như §E | ĐỎ/⛔ CHƯA CHẠY **có sẵn trên nền `98aeeff`** (kho 5435 rỗng; đường Windows cứng) — ⛔ do vòng sửa; 0 tệp `docs/` bảng đối chiếu bị đổi |

