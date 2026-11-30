# BG-376 — bàn giao `WO-375` · **bộ thử theo THÁNG** (RI → ITL đã điều chỉnh + CCR) + chạy 4 agent Voi trên từng tháng

| | |
|---|---|
| **Thuộc** | `WO-375` |
| **Phát bởi** | `fls-dev` làn DATA · 2026-11-29 |
| **Nhận** | `fls-test` (R1 → `KQ-377`) · CHỦ (Cloud Shell — §C) |
| **Nhánh** | `claude/bold-galileo-zukpaf-isp/THANG` · nền `e6d07af` + **gộp `origin/…-isp/OR`** (`e3083f4`, merge `67d1e65` — cần đường `openrouter` cho `--that`; 0 xung đột) |
| **Kho thật** | `KHONG_CHAM` · **0** lời gọi API mô hình thật (luật WO: CHỦ chạy `--that`) · **0** lệnh ghi sheet · đọc sheet bằng SA môi trường CHỈ-ĐỌC (`FLS_GSHEETS_SA_JSON_B64` có mặt — ⛔ in) |
| **Dữ liệu thật** | bộ 23 tháng ở `$FLS_BO_THANG=/tmp/fls_bo_thang` của phiên (dir 700 · tệp 600) — ⛔ repo; bản thô `/tmp/wo375` xoá cuối lượt |

**Một câu:** `tools/dung_bo_thang.py` đọc MỘT lượt ba workbook (RAW · ADJUSTED · `A-CCR_V2_Working`), chia theo tháng, dựng bộ `{dau_vao: RI_m, dap_an: {itl_adj_m (ô Final), ccr_m (giao dịch + DIF ngày)}, van_tay, ngay_dong_bang}` NGOÀI repo, repo chỉ có bản khai số đếm `docs/ITL/05_FleetEval/bo_thang/KHAI_BO_THANG.json`; `tools/chay_thang_voi.py` chạy chuỗi A1→A2→A3 (cửa A4 MÃ) trên `dau_vao` từng tháng rồi A4 so **từng dòng/ô** dự đoán của máy với ô `Final` người chốt + giao dịch/DIF của CCR, đo AC-4 bằng **dấu đáp án lọt vào yêu cầu mô hình** (mong 0), report MỘT trang `docs/ITL/06_Agent/thang/REPORT_THANG.md`.

## A · AC → bằng chứng

| AC | Mong | Bằng chứng | Kết |
|---|---|---|---|
| **AC-1** kiểm kê | bảng THÁNG × nguồn, khoá ghép ĐO, tháng thiếu có tên | §B — 26 tháng có RI; **23/26** đủ ba nguồn; **3** thiếu có tên (`2024-10` · `2024-11` · `2024-12`: 0 cột ngày DIF SỐ ở `2. CCR`). Khoá RI↔ITL **12.909/12.909** · RI↔CCR giao dịch **12.909/12.909** (đếm hai chiều: RI thiếu CCR 0 · CCR thừa 0). Bài `test_kiem_ke_bang_thang_nguon_dem_hai_chieu` · `test_kiem_ke_thieu_so_va_thieu_ccr_gd_co_ten` | ĐẠT (đo sống) |
| **AC-2** bộ theo tháng | `dung_bo_thang.py --doc-song [--thang …]`; ngoài repo 700; repo chỉ bản khai; chạy lại ⛔ nhân đôi; nguồn đổi ⇒ ĐỎ có tên; quyền đọc 3 đường | lượt sống 29/11 ~18:17Z (28 s): **23** tệp `<tháng>.json` (600) dưới dir 700 · lượt 2 `--tu-tep` cùng bản thô ⇒ *"vân tay KHÔNG đổi ⇒ ⛔ ghi"* × 23 · `--kiem` ⇒ `KIỂM: ĐẠT`. Bài `test_dung_ghi_ngoai_repo_600_va_khai_chi_so_dem` · `test_chay_lai_khong_nhan_doi_va_nguon_doi_do_co_ten` (sửa 1 ô Final ⇒ exit 1 *"vân tay dap_an ĐỔI … ⛔ ghi đè"*, mtime giữ; `--dong-bang-lai` ⇒ 0) · `test_ky_dang_mo_chua_chot_duoc_dung_lai` · `test_kiem_khai_va_bo` · `test_thieu_quyen_doc_sheet_exit_2`. Quyền đọc = CHÍNH `dung_be_giu_rieng._phien` (`FLS_SHEETS_TOKEN` · `FLS_SHEETS_SA_JSON_TEP` · `FLS_GSHEETS_SA_JSON(_B64)`) | ĐẠT |
| **AC-3** chạy theo tháng | `chay_thang_voi.py --bo … [--that] [--tran-usd X]`; A1→A2→A3 trên `dau_vao` ⇒ A4 so từng dòng/ô; report MỘT trang; GIẢ mặc định; `--that` mọi chốt + trần tổng + trần tháng + nhật ký mọi lối thoát | GIẢ trọn **23/23** tháng: chuỗi ĐẠT 23/23 · §D. `--that` qua máy chủ OpenRouter GIẢ 127.0.0.1: `test_that_gia_hai_thang_nhat_ky_moi_thang` (2 tháng ⇒ 2 nhật ký, Σ lời = lời máy chủ nhận) · `test_that_gia_vuot_tran_dung_co_ten_va_ghi_nhat_ky` (trần tổng ⇒ tháng 1 DỪNG `VuotTran` có nhật ký `loi`, tháng 2 ⛔ chạy có tên) · `test_main_that_thieu_chot_exit_2` (`CamGoiThat`) | ĐẠT (GIẢ) · THẬT = CHỦ |
| **AC-4** ⛔ vòng tròn | đáp án ⛔ vào lời gọi mô hình — bài canh ĐẾM; ô vòng tròn tách riêng | ① cấu trúc: `engine_thang(dv)` · `cong_cu_thang(dv, tc, ca)` · `may_thang(dv, tc)` ⛔ có tham số đáp án (`test_engine_va_cong_cu_chi_nhan_dau_vao`); ② đo: mọi yêu cầu gửi mô hình được bọc ghi; dấu = ô Final ≠ rỗng ⛔ có ở `dau_vao` (dài ≥ 4) — trọn 23 tháng **lọt 0 / 1.859 dấu** trên **552** yêu cầu; PHÁ (công cụ trả kèm 1 ô Final) ⇒ lọt ≥ 1 ⇒ ĐỎ (`test_ac4_dau_dap_an_lot_vao_yeu_cau_la_do`); tập dấu rỗng ⇒ ĐỎ *"⛔ đo được"* (`test_ac4_tap_dau_rong_la_khong_do_duoc`). ③ bộ: `dap_an.itl` chỉ `{dong, thang, khoa, final}` — Classifying/Manual/MID của SỔ ⛔ vào bộ (`test_bo_dau_vao_chi_ri_dap_an_chi_final`). ④ ô CHÉP tách hai mẫu số: **tháng** 1.271/1.271 · **toàn cục** 2.783/2.783 (§H `THANG-01`) | ĐẠT |
| **AC-5** an toàn | bộ ⛔ repo; bài canh đường ngoài repo; report chỉ số đếm + vân tay | `thu_muc_bo` từ chối tương đối / dưới gốc repo, tạo 700 (`test_thu_muc_bo_ngoai_repo`); bản khai + report ⛔ mang `TAYNGUOI-`/Số CT/tiền giả (`test_dung_ghi_…` · `test_report_chi_so_dem`); bản khai THẬT: 0 chuỗi `FT` + ≥ 8 chữ số, khoá mỗi tháng đúng 10 trường số/vân tay (`test_ban_khai_repo_neu_co_chi_so_dem`); `quet_pii_repo` §G | ĐẠT |
| **AC-6** | `--duong-nen` · `kiem_tai_lieu` · `lint-imports` · `requirements.txt` | §G. `requirements.txt` ⛔ đổi — 2 công cụ chỉ dùng gói có sẵn (`google-auth` · `requests` · thư viện chuẩn) | §G |

## B · AC-1 — THÁNG × NGUỒN (đo sống 29/11, CHỈ số đếm)

Nguồn (tên đọc từ API, ⛔ đoán): **RI** = `Copy of ITL I Input Transaction Ledger File 1/2 (RAW)` ▸ `Transaction Mapping L1` (+ `[Importrange]PM_Unpivot` chiếu 14 cột) · **ITL đã điều chỉnh** = `ITL I Input Transaction Ledger File 2/2 (ADJUSTED)` ▸ `ITL Ledge` (ô `Final` 7 khối) · **CCR** = `A-CCR_V2_Working` ▸ `Bank Transactions` + `Cash Ledger Transactions` + `2. CCR` hàng `DIF = Treasury - Accounting`.

Khoá ghép (đo, ⛔ đoán — Đ1 đã đọc `BA-05` §DD-I04 hàng 5 · `tools/khuon_dong_bang/_bo_ba_hd1.py` `khoa_ghep` · `tools/do_voi_so_luong.py` `ghep_theo_khoa` · `tools/do_khoa_ghep.py` · `tools/do_trong_tai.py` trước khi đo):
- **RI ↔ ITL** = `khoa_ghep` (sha256 Số CT · PS Nợ · PS Có · TK · tiền tệ) + thứ tự trùng ⇒ **12.909/12.909** ghép, lệch tháng **0**.
- **RI ↔ CCR giao dịch** = (ngày · tiền tệ · PS Nợ ≡ `Debit` · PS Có ≡ `Credit`), đếm bội ⇒ **12.909/12.909**. Đo dò trước (29/11, CHỈ `Bank Transactions`): khoá có `Reference number` ↔ `Số chứng từ` **10.732**/10.765 · đảo Nợ/Có **109** ⇒ chọn khoá không ref, chiều Nợ≡Debit. `Bank Transactions` **10.765** + `Cash Ledger Transactions` **2.144** = **12.909** = RI.
- **RI ↔ CCR số dư** = NGÀY (hàng 5 `2. CCR`); ma trận tài khoản × ngày ⛔ ghép dòng-dòng. Ngày sống cuối CCR **2026-11-26** (max ngày giao dịch) ⇒ cắt **35** cột ngày tương lai (dựng sẵn tới 2026-12-31, ô DIF vẫn SỐ nhờ công thức chuyển tiếp).

| tháng | RI dòng L1 | ITL adj dòng sổ | ô Final ≠ rỗng | khoá RI↔ITL (cùng tháng) | CCR gd (BT+CL) | khoá RI↔CCR | RI thiếu CCR · CCR thừa | CCR ngày ≤ sống cuối | ngày DIF số | DIF ≤ 1.000 | đủ ba? | vân tay dau_vao · dap_an |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-10 | 6 | 6 | 42 | 6/6 | 6 | 6/6 | 0 · 0 | 0 | 0 | 0 | ⛔ THIẾU: CCR DIF ngày (0 cột ngày SỐ ở `2. CCR`) | — |
| 2024-11 | 3 | 3 | 21 | 3/3 | 3 | 3/3 | 0 · 0 | 0 | 0 | 0 | ⛔ THIẾU: CCR DIF ngày (0 cột ngày SỐ ở `2. CCR`) | — |
| 2024-12 | 6 | 6 | 42 | 6/6 | 6 | 6/6 | 0 · 0 | 1 | 0 | 0 | ⛔ THIẾU: CCR DIF ngày (0 cột ngày SỐ ở `2. CCR`) | — |
| 2025-01 | 748 | 748 | 5236 | 748/748 | 748 | 748/748 | 0 · 0 | 31 | 31 | 31 | ✅ | `4559705f12728ae3` · `a265d0817e84d0fb` |
| 2025-02 | 283 | 283 | 1981 | 283/283 | 283 | 283/283 | 0 · 0 | 28 | 28 | 28 | ✅ | `bbb0ff9e814f2e5f` · `093a839cd52fcb63` |
| 2025-03 | 297 | 297 | 2079 | 297/297 | 297 | 297/297 | 0 · 0 | 31 | 31 | 31 | ✅ | `433e3145909ade4e` · `bd27c2b44a951741` |
| 2025-04 | 332 | 332 | 2324 | 332/332 | 332 | 332/332 | 0 · 0 | 30 | 30 | 30 | ✅ | `eaafcf5243e2d5c4` · `7605fcaf3a185981` |
| 2025-05 | 408 | 408 | 2855 | 408/408 | 408 | 408/408 | 0 · 0 | 31 | 31 | 31 | ✅ | `808a87152d51640d` · `3d6e348869c1f6a9` |
| 2025-06 | 348 | 348 | 2436 | 348/348 | 348 | 348/348 | 0 · 0 | 30 | 30 | 30 | ✅ | `7161b3ca97080cb3` · `e6f41a5f00e7eb5f` |
| 2025-07 | 546 | 546 | 3821 | 546/546 | 546 | 546/546 | 0 · 0 | 31 | 31 | 31 | ✅ | `8b46a7d4be576c4a` · `0acc8490ec5c78f2` |
| 2025-08 | 537 | 537 | 3759 | 537/537 | 537 | 537/537 | 0 · 0 | 31 | 31 | 31 | ✅ | `8c232321c8d6c2c3` · `3dc9518a10ea8822` |
| 2025-09 | 501 | 501 | 3507 | 501/501 | 501 | 501/501 | 0 · 0 | 30 | 30 | 30 | ✅ | `b6d9272361c13973` · `7e6e8f84b604ca98` |
| 2025-10 | 487 | 487 | 3406 | 487/487 | 487 | 487/487 | 0 · 0 | 31 | 31 | 31 | ✅ | `7f0eb6f98641dd9f` · `ee97aa23b54b51b5` |
| 2025-11 | 477 | 477 | 3339 | 477/477 | 477 | 477/477 | 0 · 0 | 30 | 30 | 30 | ✅ | `e5532515eb2ccb7f` · `e98de08a944b24c1` |
| 2025-12 | 566 | 566 | 3960 | 566/566 | 566 | 566/566 | 0 · 0 | 31 | 31 | 31 | ✅ | `0f4cc58150c1f96a` · `6429cf0bb266d38e` |
| 2026-01 | 471 | 471 | 3297 | 471/471 | 471 | 471/471 | 0 · 0 | 31 | 31 | 31 | ✅ | `522d3091512e6066` · `1ecc8ca1838a8c4b` |
| 2026-02 | 439 | 439 | 3073 | 439/439 | 439 | 439/439 | 0 · 0 | 28 | 28 | 28 | ✅ | `ae4c544cc00689af` · `2626fceae2e55ab9` |
| 2026-03 | 584 | 584 | 4088 | 584/584 | 584 | 584/584 | 0 · 0 | 31 | 31 | 31 | ✅ | `2bcec6174dd5e426` · `fee0f0b87562d1fb` |
| 2026-04 | 600 | 600 | 4185 | 600/600 | 600 | 600/600 | 0 · 0 | 30 | 30 | 30 | ✅ | `fb3897bdfd7cb56a` · `1c2cb5fcf58c9413` |
| 2026-05 | 537 | 537 | 3741 | 537/537 | 537 | 537/537 | 0 · 0 | 31 | 31 | 31 | ✅ | `eab2591b22733eea` · `ea2622b0b0408878` |
| 2026-06 | 613 | 613 | 4291 | 613/613 | 613 | 613/613 | 0 · 0 | 30 | 30 | 30 | ✅ | `6427b40fd363036b` · `4974e98950d1fda0` |
| 2026-07 | 686 | 686 | 4768 | 686/686 | 686 | 686/686 | 0 · 0 | 31 | 31 | 31 | ✅ | `75a55198aaee86f8` · `b66744843dfa831f` |
| 2026-08 | 724 | 724 | 5068 | 724/724 | 724 | 724/724 | 0 · 0 | 31 | 31 | 31 | ✅ | `039038836bc55a4f` · `a30235a5c8714113` |
| 2026-09 | 737 | 737 | 5159 | 737/737 | 737 | 737/737 | 0 · 0 | 30 | 30 | 30 | ✅ | `23e3eb9b5a2635d9` · `4d86d3f14378ca70` |
| 2026-10 | 1038 | 1038 | 7266 | 1038/1038 | 1038 | 1038/1038 | 0 · 0 | 31 | 31 | 31 | ✅ | `ac70fd3e7696cf2b` · `6b5cf89f445638e5` |
| 2026-11 | 935 | 935 | 6545 | 935/935 | 935 | 935/935 | 0 · 0 | 26 | 26 | 26 | ✅ *(chua_chot)* | `bd50521d800f9745` · `2c0371e3cce6e36a` |
| **Σ 26 tháng** | **12909** | **12909** | **90289** | **12909/12909** | **12909** | **12909/12909** | 0 · 0 | 696 | 695 | 695 | **23/26** | |

Nhãn (Đ4): *RI dòng L1* = hàng L1 có ngày SỐ ở cột A · *ITL adj dòng sổ* = hàng `ITL Ledge` có ngày SỐ ở cột A · *ô Final ≠ rỗng* = ô `Final` 7 khối khác rỗng · *CCR gd* = dòng `Bank Transactions` + `Cash Ledger Transactions` · *CCR ngày* = cột ngày ≤ ngày sống cuối · *ngày DIF số* = cột có ô DIF là SỐ · *DIF ≤ 1.000* = |DIF| ≤ 1.000 VND (`QĐ-ITL-57`). Mẫu số khác 0 ở mọi cột của 23 tháng đủ ba nguồn (Đ3); hàng L1/sổ có cột A ⛔ phải ngày: **0/0**.

- **Tháng thiếu (C2):** `2024-10` (6 dòng) · `2024-11` (3) · `2024-12` (6) — có RI + sổ + giao dịch CCR nhưng `2. CCR` bắt đầu cột `31-Dec-24` với ô DIF ⛔ số ⇒ **0** ngày DIF đo được ⇒ ⛔ dựng.
- **Tháng `2026-11`** dựng với nhãn `chua_chot` (≥ tháng đọc): sổ có thể còn đổi; chạy lại ⇒ dựng lại (⛔ ĐỎ); ⛔ tính như tháng đã chốt.
- ⚠ Đ4: bộ = **23** tháng `2025-01`→`2026-11`; `voi_so_luong.json` `theo_ky` = **23** kỳ `2024-10`→`2026-08` — CÙNG số 23, KHÁC tập (giao **20** tháng).

## C · Khối lệnh CHỦ (Cloud Shell `fp-a-project`) — dán nguyên

**C0 · mã lên Cloud Shell bằng tarball** (máy Windows, PowerShell, bản sao `C:\Users\Admin\Downloads\FLS-i2` — như `BG-368` §A):
```powershell
cd C:\Users\Admin\Downloads\FLS-i2
git fetch origin claude/bold-galileo-zukpaf-isp/THANG
git archive --format=tar.gz -o fls-thang.tar.gz FETCH_HEAD
git rev-parse --short FETCH_HEAD        # ghi lại sha — mong = sha ở §G
```
Cloud Shell ⇒ ⋮ **Upload** `fls-thang.tar.gz`, rồi:
```bash
rm -rf ~/fls-thang && mkdir -p ~/fls-thang && tar -xzf ~/fls-thang.tar.gz -C ~/fls-thang && rm ~/fls-thang.tar.gz
cd ~/fls-thang && python3 -m venv ~/.fls-agent-venv && ~/.fls-agent-venv/bin/pip install -q -r requirements.txt
```

**C1 · dựng bộ tháng (CHỈ đọc sheet — MƯỢN DANH SA, chủ đã có quyền Token Creator)**
```bash
cd ~/fls-thang && PY=~/.fls-agent-venv/bin/python && export PYTHONUTF8=1
T="$(gcloud auth print-access-token \
  --impersonate-service-account=fls-sheets-reader@fp-a-project.iam.gserviceaccount.com \
  --scopes=https://www.googleapis.com/auth/spreadsheets.readonly,https://www.googleapis.com/auth/drive.metadata.readonly)"
[ -n "$T" ] && echo "token: co" || echo "⛔ token RỖNG — DỪNG, ⛔ chạy dòng dưới"
export FLS_SHEETS_TOKEN="$T" FLS_BO_THANG=$HOME/fls_bo_thang      # bộ NGOÀI repo (dir 700)
$PY tools/dung_bo_thang.py --doc-song
#   mong: exit 0 · "KIỂM KÊ: RI … · ghép RI↔sổ … (lệch tháng 0)" · mỗi tháng một dòng · 3 dòng "⛔ dựng — thiếu CCR DIF ngày"
#         · "ghi" hoặc "vân tay KHÔNG đổi" cho 23 tháng · "đã xoá bản thô"
#   exit 1 + "vân tay … ĐỔI so với bản khai" ⇒ nguồn đã sửa SAU 29/11 ở tháng ấy: gửi lại TÊN tháng (⛔ tự `--dong-bang-lai`)
$PY tools/dung_bo_thang.py --kiem            # mong: "KIỂM: ĐẠT"
unset FLS_SHEETS_TOKEN T
```

**C2 · chạy GIẢ trọn mọi tháng (0 USD) — xem bảng trước khi tiêu tiền**
```bash
$PY tools/chay_thang_voi.py                  # mong: "KẾT ① chép: 23/23 tháng ĐẠT mong" · exit 0
```

**C3 · chạy THẬT các tháng câu C1 (OpenRouter — như `BG-368` §B)**
```bash
export FLS_NHA_CUNG_CAP=openrouter FLS_CHO_GOI_API=1
export OPENROUTER_API_KEY="$(gcloud secrets versions access latest --secret=fls-staging-openrouter-key --project=fp-a-project)"
export FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1     # lời XÁC NHẬN của người vận hành (dữ liệu tháng đi nguyên văn — chủ 23/11)
unset ANTHROPIC_API_KEY FLS_GCP_PROJECT FLS_CLAUDE_WORKSPACE_ID
$PY tools/chay_thang_voi.py --bo 2025-03 2025-12 2026-10 --that --tran-usd 5 --tran-usd-thang 1.5 --ghi
#   mong: exit 0 · "KẾT ① chép: 3/3 tháng ĐẠT mong" · mỗi tháng "chuỗi ĐẠT · … · lọt 0/N"
#   trần: TỔNG 5 USD · MỖI tháng 1,5 USD — chặn lời KẾ (⛔ cắt lời đang chạy, `AG2-R1-03`)
unset OPENROUTER_API_KEY
```
- Gửi lại: `docs/ITL/06_Agent/thang/REPORT_THANG.md` + các tệp `docs/ITL/06_Agent/nhat_ky/*_thang_*.json` (CHỈ số đếm + vân tay). **⛔ commit từ Cloud Shell.** Bộ `~/fls_bo_thang` GIỮ ở Cloud Shell (dữ liệu thật — ⛔ tải về máy, ⛔ repo).
- Ước tiền: vòng 1 THẬT 29/11 = **24** lời · **~0,667 USD** (`REPORT_GIA_THAT_2026-11-29_vong1_openrouter.md:49`); GIẢ đo **24** yêu cầu/tháng (552/23) ⇒ ~0,7 USD/tháng nếu token tương đương (tool_result tháng là SỐ ĐẾM, cỡ như vòng 1) — ⇒ trần 1,5/tháng.

## D · Chạy GIẢ trọn 23 tháng (phiên này, `FLS_BO_THANG=/tmp/fls_bo_thang`)

`python tools/chay_thang_voi.py --ghi` ⇒ `KẾT: 23/23 tháng ĐẠT mong` · exit 0. Report: `docs/ITL/06_Agent/thang/REPORT_THANG.md` (+ `.json`).

| phép | đo (Σ 23 tháng) | nhãn |
|---|---|---|
| chuỗi A1→A4 | **23/23** ĐẠT | cửa A4 MÃ, skill + prompt ⛔ đổi (checksum giữ) |
| ô CHÉP · tháng | **1.271/1.271** | `voi` (trừ `tu_sinh`) + `nguon:bank·so_asis·fps` — agent ↔ `engine_thang` lần 2 trên CÙNG `dau_vao` ⇒ CHỈ bắt lỗi chép |
| ô CHÉP · toàn cục | **2.783/2.783** | `voi:tu_sinh` · `hd2` · `cong` · hr/plt — khối ⛔ theo tháng |
| dòng sổ ghép RI | **12.894/12.894** | mẫu số = dòng sổ của 23 tháng; RI thừa 0 · sổ thiếu RI 0 |
| **dòng khớp trọn 7 ô** | **1/12.894** | mọi ô ∈ {KHỚP, cả hai rỗng} |
| ô KHỚP / ô so | **15.798/90.258** | dự đoán = Final người |
| ô LỆCH | **1** | cả hai có chữ, khác nhau (khối `cdt1`, tháng `2025-01`) |
| ô máy ⛔ trả lời | **74.385** | dự đoán rỗng, Final có chữ (người điền) |
| ô máy điền, người bỏ trống | **0** | |
| ô cả hai rỗng | **74** | |
| ô lỗi Sheets ở Final | **0** | |
| ca phải-để-người bị nối | **0** | dòng nhóm `D·E·F` (pm_join) mà engine FLS dự đoán HD/CDT1 |
| CCR giao dịch khớp RI | **12.894/12.894** | |
| DIF ngày ≤ 1.000 | **695/695** | 0 ngày ngoài dung sai |
| AC-4 dấu lọt | **0/1.859** · 552 yêu cầu | |

Theo khối (Σ 23 tháng — `REPORT_THANG.md` §Lệch theo lớp × khối):

| khối | nguồn dự đoán | KHỚP | LỆCH | máy ⛔ trả lời | cả hai rỗng |
|---|---|---|---|---|---|
| `hd` | FLS `pm_join` | 2.778 | 0 | 10.115 | 1 |
| `pay_type` | Classifying AS-IS của RI (L1 cột H) | 3.549 | 0 | 9.343 | 2 |
| `cdt1` | FLS `pm_join` | 2.466 | 1 | 10.420 | 7 |
| `svc_start` | Classifying AS-IS (AB) | 2.525 | 0 | 10.362 | 7 |
| `svc_end` | Classifying AS-IS (AC) | 2.518 | 0 | 10.368 | 8 |
| `id_payee` | Classifying AS-IS (Y) | 463 | 0 | 12.423 | 8 |
| `invoice` | Classifying AS-IS (AD) | 1.499 | 0 | 11.354 | 41 |

Đọc: khi máy TRẢ LỜI thì gần như luôn đúng (15.798 KHỚP · 1 LỆCH); khoảng trống là **ĐỘ PHỦ** — 82,4 % ô (74.385/90.258) người phải điền. Đây là số máy (engine + VLOOKUP AS-IS, MID = None) ⛔ phải số của mô hình.

## E · Bảng đột biến (phá → chạy bài canh → cắn → trả nguyên)

Script ở scratchpad phiên (⛔ repo): mỗi đột biến thay ĐÚNG một chuỗi (mẫu khớp ≠ 1 lần ⇒ ĐỎ "⛔ đặt được"), chạy bài canh `-x`, trả nguyên trong `finally`. sha256 sau = trước: `dung_bo_thang.py` `f78d499a…` · `chay_thang_voi.py` `b53af033…`.

| # | Tệp | Phá | Bài canh cắn | Kết |
|---|---|---|---|---|
| M1 | `dung_bo_thang.py` `kiem_tieu_de` | luôn trả `[]` | `test_tieu_de_lech_do_co_ten` | CẮN |
| M2 | `tim_hang_dif` | `!= 1` → `< 1` (nhận ≥ 2 hàng DIF) | `test_hang_dif_phai_dung_mot` | CẮN |
| M3 | `ghi_cac_bo` | bỏ chặn vân tay đổi ⇒ ghi đè | `test_chay_lai_khong_nhan_doi_va_nguon_doi_do_co_ten` | CẮN |
| M4 | `thu_muc_bo` | bỏ chặn thư mục TRONG repo | `test_thu_muc_bo_ngoai_repo` | CẮN |
| M5 | `ngay_ccr` | bỏ cắt ngày > sống cuối | `test_ngay_ccr_cat_o_ngay_song_cuoi` | CẮN |
| M6 | `gd_ccr` | đảo `Debit`/`Credit` | `test_khoa_ri_ccr_no_bang_debit` | CẮN |
| M7 | `dong_itl` | mang cả lưới `R:AT` (Classifying sổ) vào bộ | `test_bo_dau_vao_chi_ri_dap_an_chi_final` | CẮN |
| M8 | `ghi_cac_bo` | bỏ chặn tháng thiếu ⇒ dựng | `test_dung_ghi_ngoai_repo_600_va_khai_chi_so_dem` | CẮN |
| M9 | `chay_thang_voi.py` `dem_lot` | luôn 0 | `test_ac4_dau_dap_an_lot_vao_yeu_cau_la_do` | CẮN |
| M10 | `dat_thang` | bỏ "0 dấu ⇒ ⛔ đo được" | `test_ac4_tap_dau_rong_la_khong_do_duoc` | CẮN |
| M11 | `dau_dap_an` | bỏ loại chữ có ở `dau_vao` | `test_chay_gia_mot_thang_so_tung_o` (`so_dau` 7) | CẮN |
| M12 | `chay_mot_thang` | chấm đáp án cả khi chuỗi dừng | `test_chuoi_dung_o_a1_thi_khong_cham` | CẮN |
| M13 | `dat_thang` | bỏ "phải-người bị nối ⇒ ĐỎ" | `test_phai_nguoi_bi_noi_dem_va_do` | CẮN |
| M14 | `main` | bỏ "vân tay bộ ≠ khai ⇒ ĐỎ" | `test_main_thieu_bo_va_van_tay_lech` | CẮN |
| M15 | `engine_thang` | dự đoán HD/CDT1 luôn rỗng | `test_chay_gia_mot_thang_so_tung_o` | CẮN |
| M16 | `main` | bỏ trần TỔNG (chỉ trần tháng) | `test_that_gia_vuot_tran_dung_co_ten_va_ghi_nhat_ky` | CẮN |
| M17 | `main` | nhật ký lối thoát DỪNG ⛔ mang `loi` | `test_that_gia_vuot_tran_dung_co_ten_va_ghi_nhat_ky` | CẮN |
| M18 | `nhom_thang` | `voi:tu_sinh` tính vào CHÉP · tháng | `test_chay_gia_mot_thang_so_tung_o` (52/52) | CẮN |

**18/18 cắn.**

## F · Câu chủ (Dev ⛔ tự quyết)

- **C1 · chạy THẬT bao nhiêu tháng trước, trần mỗi tháng?** Khuyến nghị **3 tháng** đã chốt: `2025-03` (cũ · 297 dòng) · `2025-12` (giữa · 566) · `2026-10` (gần nhất đã chốt · 1.038 — ô KHỚP thấp nhất 117/7.266, §H `THANG-04`); trần **1,5 USD/tháng · 5 USD tổng** (§C3). ⛔ `2026-11` (`chua_chot`).
- **C2 · 3 tháng thiếu CCR DIF (`2024-10` · `2024-11` · `2024-12`, Σ 15 dòng RI)** — khuyến nghị **BỎ**: `2. CCR` bắt đầu `31-Dec-24`; bổ sung = dựng số dư ngày cho quý IV/2024 ở A-CCR (việc kế toán, ⛔ của FLS). Giao dịch CCR của 3 tháng ấy VẪN khớp RI 15/15. **⇒ CHỦ ĐÃ QUYẾT 30/11: BỎ** (đồng ý khuyến nghị nhóm C — `TIEN_DO` 30/11; `R2-05` của `KQ-378`, orchestrator ghi lúc gộp).

## G · Cổng (dán thật — container cloud, cụm PG 16 cổng **5447**)

Đo trên commit mã **`e5f71eb`** (commit sau chỉ thêm §G này + `THANG-11` — tài liệu).

| cổng | kết | dán |
|---|---|---|
| `--duong-nen --cong 5447` lượt 1 (trên `ab1082f`) | **ĐỎ** | toàn bộ `13 failed, 5493 passed, 2 xfailed, 14 errors in 2101.14s` · `[ĐỎ] … đo: 29 (XFAIL 2) · thêm 1 · bớt 0 · chạy 5522` · `+ THÊM tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` ⇒ §H `THANG-11` |
| `--duong-nen --cong 5447` lượt 2 (trên `e5f71eb`, MỘT mình) | **ĐẠT** | toàn bộ `12 failed, 5494 passed, 2 xfailed, 14 errors in 2067.70s` · `[ĐẠT] … 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5522 bài (mong ≥ 5522) · skipped 0 · deselected 0` · web `3 failed, 687 passed` · `[ĐẠT] … 3 = 3 node id … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` |
| sàn | **5522** (toàn bộ) · **690** (web) | `pytest --collect-only` ⇒ `5522 tests collected` = 5476 + **46** bài mới (19 + 27); ghim `tools/dung_moi_truong_isp.sh` + `tests/test_dung_moi_truong_isp.py` CÙNG commit |
| `git status --porcelain` NGAY sau đường nền | **0** dòng | |
| `kiem_tai_lieu.py` | **ĐẠT** | `✅ cong tai lieu DAT — va no da do duoc that (553 file, 3217 bang, 1003 o ngay, 104 ma QD)` |
| `lint-imports` | **ĐẠT** | `Contracts: 11 kept, 0 broken.` |
| `quet_pii_repo.py` (SAU `git add` — `THANG-08`) | **ĐẠT** | `quét 1498 tệp theo dõi` (= 1.489 + 9 tệp mới) · `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| chuỗi `FT` + ≥ 8 chữ số ở bản khai + report | **0** | `grep -rnE "FT[0-9]{8,}" docs/ITL/05_FleetEval/bo_thang docs/ITL/06_Agent/thang` |
| `dung_bo_thang.py --kiem` | **ĐẠT** | `KIỂM: ĐẠT` (23 tháng, vân tay tính lại = bản khai) |
| bản thô `/tmp/wo375` | **đã xoá** | cuối phiên |

## H · Sổ phát hiện (10 cột)

| # | Mã | Mức | Tệp:dòng | Hiện tượng | Đo | Nguyên nhân | Sửa | Bài canh | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `THANG-01` | NÊN SỬA (đã sửa trước commit) | `tools/chay_thang_voi.py` `nhom_thang` | bản nháp in cột "ĐỘC LẬP 103/103" theo nhóm của `doi_chieu.nhom_o` — ở chế độ tháng hai đường cùng gọi `engine_thang` (⛔ tệp đo) và **57/103** ô là `voi:tu_sinh` TOÀN CỤC | Counter ô cửa A4 tháng `2025-03`: `voi:tu_sinh` 57 · `voi` khác 46 | nhóm theo TIỀN TỐ nguồn của report cũ | hai mẫu số mới: CHÉP · tháng / CHÉP · toàn cục; docstring + report nói rõ "CHỈ bắt lỗi chép" | `test_nhom_o_thang` (6 ca) · `test_chay_gia_mot_thang_so_tung_o` (52/52) · M18 | ĐÃ SỬA |
| 2 | `THANG-02` | GHI NHẬN | `tools/do_trong_tai.py:58` | `DONG_DIF = 226`; đo 29/11 nhãn `DIF = Treasury - Accounting` ở hàng **236** (hàng 226 nay là dòng một tài khoản); `SID` của tệp ấy (`1axCTQ…`) trả **HTTP 403** | `tim_hang_dif` khớp 1 hàng = 236 · metadata `1axCTQ…` 403 | lưới `2. CCR` dời (239 hàng; 07/09: 229) | `dung_bo_thang` tìm theo NHÃN (đúng 1 hàng, ⛔ ⇒ ĐỎ); `do_trong_tai.py` ⛔ sửa (ngoài phạm vi WO) | `test_hang_dif_phai_dung_mot` · M2 | MỞ (`do_trong_tai.py`) |
| 3 | `THANG-03` | GHI NHẬN | `2. CCR` hàng 5 | cột ngày dựng tới `2026-12-31`; **35** cột sau ngày sống cuối `2026-11-26` đều có DIF SỐ | `ccr_cot_ngay_bi_cat` = 35 | công thức chuyển tiếp (bẫy `do_trong_tai` ⓷) | cắt ở max ngày giao dịch BT ∪ CL | `test_ngay_ccr_cat_o_ngay_song_cuoi` · M5 | ĐÃ XỬ |
| 4 | `THANG-04` | NÊN BIẾT (BA) | L1 cột H · Y · AB–AD · N | Classifying AS-IS của RI cạn dần: ô 5 khối AS-IS có giá trị — `2025-05` **814/2.040** · `2026-08` **361/3.620** · `2026-10` **83/5.190** · `2026-11` **15/4.675**; ô lỗi Sheets `#N/A`… tăng 1.054 → 5.106; `ID PMLine` có: 251/408 → 24/1.038 → 4/935 | đếm trên bộ tháng (CHỈ số) | VLOOKUP AS-IS của `Mapping L1` ⛔ trả lời cho tháng gần — nguồn PM chưa đổ hay công thức gãy: ⛔ đo được từ RI | ⛔ (việc BA/kế toán) | — | MỞ |
| 5 | `THANG-05` | GHI NHẬN | `REPORT_THANG.md` | dòng khớp trọn 7 ô **1/12.894**; ô máy ⛔ trả lời **74.385/90.258** (82,4 %); LỆCH **1** | §D | máy chỉ có engine `pm_join` (HD/CDT1) + VLOOKUP AS-IS; MID (phần người) ⛔ có ở RI | ⛔ — đây là KẾT QUẢ đo, mẫu số ≠ 0 (Đ3) | `test_dong_khop_khi_moi_o_khop` (chứng minh `dong.khop` ⛔ chết ở 0) | GHI NHẬN |
| 6 | `THANG-06` | GHI NHẬN | `A-CCR_V2_Working` | `L1` = `Bank Transactions` ∪ `Cash Ledger Transactions` ĐÚNG từng dòng | 10.765 + 2.144 = 12.909 = RI · khớp 12.909/12.909 | `A-CCR` hút cùng giao dịch | khoá (ngày · tiền tệ · Nợ · Có) | `test_khoa_ri_ccr_no_bang_debit` · M6 | ĐÃ XỬ |
| 7 | `THANG-07` | GHI NHẬN (Đ4) | `docs/ITL/_tools/voi_so_luong.json` | "23 kỳ" của Voi ≠ "23 tháng" của bộ | Voi `2024-10`→`2026-08` · bộ `2025-01`→`2026-11` · giao 20 | hai phép, hai tập | nhãn ở §B | — | GHI NHẬN |
| 8 | `THANG-08` | GHI NHẬN (Đ3) | `tools/quet_pii_repo.py:118` | máy quét PII chỉ đọc `git ls-files` ⇒ tệp MỚI chưa `git add` = tập rỗng, xanh suông | lượt trước `git add`: 1.489 tệp theo dõi (tệp mới ⛔ trong tập) | thiết kế WO-234 | chạy SAU `git add` (§G) | — | GHI NHẬN |
| 9 | `THANG-09` | GHI NHẬN | `tools/chay_thang_voi.py` `NHAN_O_THANG` | mã ô skill GIỮ chữ, NGHĨA theo tháng khác (vd `co` = dòng RI, ⛔ dòng sổ) | 20 mã khai nghĩa | skill ⛔ được sửa (checksum agent) | report in bảng nghĩa | — | GHI NHẬN |
| 10 | `THANG-10` | GHI NHẬN | `tools/chay_thang_voi.py` `--that` | VuotTran giữa chuỗi bị `chuoi.chay_skill` BẮT (là `RuntimeError`) ⇒ ⛔ nổ tới `main`; tháng DỪNG có tên | bài vượt trần: chuỗi `DỪNG … VuotTran` | khuôn chuỗi có sẵn | nhật ký tháng mang `loi` = tên lối dừng; tháng kế ⛔ chạy khi trần tổng hết | `test_that_gia_vuot_tran_…` · M16 · M17 | ĐÃ XỬ |

| 11 | `THANG-11` | NÊN SỬA (đã sửa) | `tools/dung_bo_thang.py` `CCR_TIEU_DE` | bản đầu CHÉP 7 tên cột `Bank Transactions` — đã khai ở `fls/adapters/sao_ke.py` `KHUON_RA` | đường nền lượt 1: thêm 1 node đỏ `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` | ⛔ grep `fls/` trước khi khai hằng (Đ1) | `CCR_TIEU_DE = KHUON_RA[:7]` (`e5f71eb`) | chính bài ấy (có sẵn) | ĐÃ SỬA |

## I · Giả định CHƯA kiểm · tự thấy yếu

1. **Chi phí THẬT mỗi tháng** ước theo vòng 1 (24 lời ~0,667 USD); token thật của tháng ⛔ đo được ở phiên này (0 lời thật).
2. **Classifying AS-IS = cột L1** H · S · T · Y · AB · AC · AD theo `BA-05` §DD-I04 hàng 5 + tên hàng 3 đo 29/11 (Đ5: tên lệch ⇒ ĐỎ). Bằng chứng dương: khi máy trả lời, `pay_type` KHỚP **3.549/3.549** ô — ánh xạ cột đúng.
3. **Dự đoán HD/CDT1** = MỘT giá trị khác rỗng trên các lệnh chi `moi_noi`; ≥ 2 giá trị (hình B) ⇒ máy ⛔ trả lời (chọn chặt — ⛔ đoán).
4. **Bộ dựng ở phiên này** sống trong `/tmp` của container (mất khi container thu hồi) — bộ chủ dùng là bộ chủ tự dựng ở Cloud Shell (§C1); vân tay của chủ so với bản khai repo ⇒ nguồn đổi sau 29/11 hiện ĐỎ có tên tháng.

## J · Vòng sửa sau R1 `KQ-377` (MỘT lượt — orchestrator 30/11) — ⛔ đổi skill/prompt (checksum giữ)

| Mã | Sửa | Ở đâu | Bài canh (mới) | Đột biến |
|---|---|---|---|---|
| `THANG-R1-01` | khung ĐẦU trang report: *"DỰ ĐOÁN SO VỚI `Final` NGƯỜI = `engine_thang` (2/7 khối = engine FLS `pm_join` · 5/7 khối = VLOOKUP AS-IS CÓ SẴN ở RI · MID = `None`). MÔ HÌNH CHỈ CHÉP … ⇒ chạy `--that` ⛔ ĐỔI các cột ĐỘ PHỦ"*; report tách **① AGENT CHÉP ĐÚNG?** và **② ENGINE/FLS PHỦ ĐƯỢC BAO NHIÊU Ô NGƯỜI LÀM?** | `tools/chay_thang_voi.py` `KHUNG_DAU` · `sinh_report` | `test_R1_01_02_05_report_khung_dau_va_hai_phan` | M20 CẮN |
| `THANG-R1-02` | ⛔ chữ ĐẠT/ĐỎ ở phần ② (KẾT chỉ ở ①, nhãn *"KẾT ① (chép + an toàn)"*); câu *"Khoảng trống = ĐỘ PHỦ của engine/FLS, ⛔ agent sai"* ở khung đầu + đầu phần ②; dòng in CLI tách `KẾT ① chép … ║ ② ĐỘ PHỦ (⛔ điểm agent)`; JSON thêm `ket_chep` + `do_phu_khong_phai_diem_agent` | như trên · `main` | cùng bài (phần ② ⛔ có `ĐẠT`/`ĐỎ`; `**KẾT ①` đúng 1 lần) · `grep "phủ\|MID" REPORT_THANG.md` = **3** dòng (R1: 0) | M21 CẮN |
| `THANG-R1-03` | `dat_thang`: `so_yeu_cau = 0` ⇒ ĐỎ *"AC-4 ⛔ đo được (0 yêu cầu gửi mô hình được ghi)"* | `dat_thang` | `test_R1_03_khong_yeu_cau_nao_la_do` | M19 CẮN |
| `THANG-R1-04` | 3 bài giết 3 đột biến SỐNG của R1 | — | (a) `test_R1_04a_mau_so_dap_an_0_la_do` · (b) `test_R1_04b_khac_tien_te_khong_ghep_ccr` · (c) `test_R1_04c_chay_bang_so_dong_engine_dung` | N3 · N7 · N10 CẮN |
| `THANG-R1-05` | GHI NHẬN ⇒ ghi giới hạn vào report: *"Điểm mù AC-4: … giá trị `Final` TRÙNG chữ có sẵn ở RI ⛔ là dấu ⇒ lọt loại ấy ⛔ đo được"* + cột `dấu AC-4 / ô Final ≠ rỗng` ở phần ② | `KHUNG_DAU` · `sinh_report` | `test_R1_01_02_05_…` | M20 |
| `THANG-R1-06` | GHI NHẬN — prompt skill (vd. `A2_PR_MAP/01_dong_chuan.md:8` *"dòng sổ AS-IS"*) giữ nghĩa CŨ; ⛔ sửa (checksum) ⇒ report ghi ngay trên bảng `NHAN_O_THANG` | `sinh_report` | — | — |

**Đột biến sau vòng sửa: 24/24 CẮN** (18 cũ + N3 · N7 · N10 của R1 + M19 · M20 · M21). Report sinh lại trên 23 tháng thật: `KẾT ① chép: 23/23 tháng ĐẠT mong (② độ phủ ⛔ có KẾT)`; số phần ② = §D (⛔ đổi). Sàn **5522 → 5527** (+5 bài, thu thập thật).

### J2 · Cổng sau vòng sửa

Đo trên commit mã **`ac70772`** (commit sau chỉ thêm §J2 — tài liệu).

| cổng | kết | dán |
|---|---|---|
| `--duong-nen --cong 5447` lượt 3 | **ĐỎ** | `13 failed, 5498 passed, 2 xfailed, 14 errors in 1989.81s` · `đo: 29 (XFAIL 2) · thêm 1 · bớt 0 · chạy 5527` · `+ THÊM tests/staging/test_01_iam_lan_truyen.py::test_chinh_sach_IAM_khong_doc_duoc_thi_ĐỎ_khong_phai_sach` ⇒ `THANG-12` |
| bài ấy chạy riêng | xanh 3/3 | `tests/staging/test_01_iam_lan_truyen.py` ⇒ `9 passed` × 3; `tests/staging/` + `tools/staging/` 0 dòng đổi so với nền |
| `--duong-nen --cong 5447` lượt 4 (một mình, cùng `ac70772`) | **ĐẠT** | `12 failed, 5499 passed, 2 xfailed, 14 errors in 1959.30s` · `[ĐẠT] … 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5527 bài (mong ≥ 5527) · skipped 0 · deselected 0` · web `3 failed, 687 passed` · `[ĐẠT] … 3 = 3 … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT` |
| sàn | **5527 / 690** | thu thập thật, ghim cùng commit |
| `git status --porcelain` sau đường nền | **0** | |
| `kiem_tai_lieu` · `lint-imports` · `quet_pii_repo` (sau `git add`) | ĐẠT · 11 kept · 0 | `555 file, 3226 bang` · `Contracts: 11 kept, 0 broken.` · `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |

| # | Mã | Mức | Tệp:dòng | Hiện tượng | Đo | Nguyên nhân | Sửa | Bài canh | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| 12 | `THANG-12` | GHI NHẬN | `tests/staging/test_01_iam_lan_truyen.py:142` | bài ĐỎ ở 1/4 lượt đường nền, xanh khi chạy riêng | lượt 3 ĐỎ · lượt 4 ĐẠT · riêng 3/3 xanh | nghi chập chờn khi tải nặng: script con `timeout=120` (dòng 68) + vòng chờ IAM ≤ 12 × 5 s; log `-q` ⛔ có traceback ⇒ ⛔ chứng minh được | ⛔ (ngoài phạm vi WO) | — | MỞ |
