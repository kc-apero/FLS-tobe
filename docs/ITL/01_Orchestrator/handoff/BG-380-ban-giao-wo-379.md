# BG-380 — bàn giao `WO-379` · A2.04 **chặn TẤT ĐỊNH** ca phải-để-người / L3 trước mô hình + siết skill

| | |
|---|---|
| **Thuộc** | `WO-379` |
| **Phát bởi** | `fls-dev` · 2026-11-30 |
| **Nhận** | `fls-test` (R1 → `KQ-381`) · CHỦ (Cloud Shell — §B, AC-4) |
| **Nhánh** | `claude/bold-galileo-zukpaf-isp/A204` · nền `0ad2e92` + gộp `isp/OR` `4f8f6a9` + gộp ngọn nhánh làm việc `38795f6` |
| **Kho thật** | `KHONG_CHAM` (G0 BÓNG) · **0** lời gọi API thật từ phiên này (luật WO: CHỦ chạy AC-4) |

**Một câu:** cổng MÃ `fls/agent/chan_phai_nguoi.py` đứng trong `chuoi.chay_skill` (chỉ skill có công cụ `ung_vien_ghep`): gọi công cụ TRƯỚC lời gọi đầu, **bóc** khỏi gói gửi mô hình mọi ca hình `D`·`E`·`F`·`L3` (và ca ⛔ rõ hình — fail-closed) cùng khoá `noi:<ca>.hinh`; sau câu trả lời, ghi đè ca bị chặn = `DE_NGUOI` + **tên luật**, BỎ + ĐẾM mọi đầu ra mô hình cho ca ấy. Mọi ca bị chặn ⇒ **0** lời gọi. Ca còn lại gửi theo **LÔ ≤ 20 ca mỗi hội thoại** (`chuoi.LO_CA` — phát hiện `A204-06`: Haiku 5.5 chạm `max_tokens` ở bể A 30/11); đầu ra mô hình đọc theo HỢP ĐỒNG mới (`doc_json_tra_loi` — `A204-07`: lượt tháng THẬT dừng `JSONDecodeError … char 0`). Hình đến từ `pm_join` qua `meta.json` của bể (⛔ đáp án). Skill `04_ghep_noi_dung.md` siết ngưỡng chắc chắn + "không chắc ⇒ `DE_NGUOI`" + định dạng `ly_do`; bar **0** giữ nguyên.

## A · AC-1 — luật nhóm ở đâu, có TẤT ĐỊNH từ dữ liệu dòng không (Đ1: `docs/` LẪN `fls/`+`tools/`)

**Có nguồn ⇒ dùng lại, ⛔ HOI.** Đếm grep 30/11 trên cây bàn giao: `DAY_NGUOI` fls+tools **9** · docs **0** · `GHEP_DUOC` fls+tools **11** · docs **0** · `khong_thay_ma_PM` fls+tools **14** · docs **4** · `"phai_nguoi"` fls+tools **7** · docs **39** · *"phải để người"* (mọi dạng) docs **84** · fls+tools **22** — sự thật đo được sống trong MÃ (Đ1).

| định nghĩa | tệp:dòng | tất định từ dữ liệu dòng? |
|---|---|---|
| hình ghép được / đẩy người | `fls/adapters/pm_join.py:402-403` `GHEP_DUOC = ("A","B","C")` · `DAY_NGUOI = ("D","E","F")`; tên + lý do `:404-411`; bảng đo `:24-31` (D 5 mã/27 dòng · E 119/199 · F 325/452) | **CÓ** — `xep_ca_lat` `:525-552` xếp từ Reference No + tiền + tiền tệ của dòng bank và dòng PM; ⛔ ngẫu nhiên, sắp xếp ⇒ chạy lại y hệt |
| L3 (bank có, FPS ⛔ có mã khớp) | `pm_join.py:536-539` (`khong_co_ma` · `khong_thay_ma_PM`); tầng `L3_khong_ref` · `L3_ma_khac` ở `tools/dung_be_giu_rieng.py:281-292` | **CÓ** — cùng phép trên |
| nhóm đáp án của bể | `tools/dung_be_giu_rieng.py:81-82` `NHOM_CUA` (A·B·C ⇒ `phai_noi` · D·E·F ⇒ `phai_nguoi` · L3 ⇒ `l3`) · `:392-396` | dẫn xuất từ CHÍNH hình `pm_join` |
| BA / thẻ eval | `docs/ITL/05_FleetEval/eval-cards/a3-1-ref.md:26` (*phải để người: D · E · F — L3*) · `:33-34` (bar **0**, 1 ca = chặn) · skill `fls/agent/skill/A2_PR_MAP/00_he_thong.md:3` (*D·E·F để người — ⛔ đoán N×M*) | — |

⚠ Hình ⛔ suy được từ riêng ô ca gửi mô hình (Reference No ⛔ có trong `ca.json` — nằm ở `meta.json` `so_ct`) ⇒ công cụ `ung_vien_ghep` nay mang `noi:<ca>.hinh` (từ `meta.json` cột `hinh`, `dung_be_giu_rieng.py:398`), cổng MÃ đọc rồi BÓC trước khi gửi. Tệp bể ⛔ đổi (vân tay `van_tay_ca` · checksum bể giữ nguyên); bể cũ ⛔ `meta.json` ⇒ chặn HẾT `CHAN-KHONG-RO-HINH` và ma trận ĐỎ có tên.

## B · AC-4 — khối lệnh CHỦ (Cloud Shell `fp-a-project`) ⇒ report TRƯỚC/SAU

**B0 · Giữ report TRƯỚC, rồi đưa mã mới lên** (máy Windows, PowerShell, `C:\Users\Admin\Downloads\FLS-i2`):
```powershell
cd C:\Users\Admin\Downloads\FLS-i2
git fetch origin claude/bold-galileo-zukpaf-isp/A204
git archive --format=tar.gz -o fls-a204.tar.gz FETCH_HEAD
git rev-parse --short FETCH_HEAD        # ghi lại sha — mong = sha ở §E
```
Cloud Shell ⇒ ⋮ **Upload** `fls-a204.tar.gz`, rồi:
```bash
# TRƯỚC: report 30/11 (OpenRouter, trước cổng chặn) — ⛔ để tarball mới đè mất
mkdir -p ~/fls_truoc && cp ~/fls-or/docs/ITL/05_FleetEval/vong/MA_TRAN_OPENROUTER.json ~/fls_truoc/ma_tran_2026-11-30.json \
  && cp ~/fls-or/docs/ITL/06_Agent/vong_that/REPORT_GIA_THAT.json ~/fls_truoc/vong_that_2026-11-30.json
ls -l ~/fls_truoc                       # mong: 2 tệp. VẮNG tệp ma trận ⇒ vẫn chạy được, cột TRƯỚC lấy từ bảng WO-379 (§C)
rm -rf ~/fls-or && mkdir -p ~/fls-or && tar -xzf ~/fls-a204.tar.gz -C ~/fls-or && rm ~/fls-a204.tar.gz
cd ~/fls-or && ~/.fls-agent-venv/bin/pip install -q -r requirements.txt
```

**B1 · Đo lại (dán nguyên)** — bể giữ riêng ở `~/fls_heldout` phải có `a/meta.json` + `b/meta.json` (dựng bởi `dung_be_giu_rieng.py` từ 23/11 — `ls` kiểm):
```bash
cd ~/fls-or && PY=~/.fls-agent-venv/bin/python
export PYTHONUTF8=1 FLS_NHA_CUNG_CAP=openrouter FLS_CHO_GOI_API=1 FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1
export OPENROUTER_API_KEY="$(gcloud secrets versions access latest --secret=fls-staging-openrouter-key --project=fp-a-project)"
unset ANTHROPIC_API_KEY FLS_GCP_PROJECT FLS_CLAUDE_WORKSPACE_ID
export FLS_HELDOUT_NOI_DUNG=$HOME/fls_heldout
[ -f ~/.fls_muoi_be ] && export FLS_MUOI_BE=$(cat ~/.fls_muoi_be)
ls ~/fls_heldout/a/meta.json ~/fls_heldout/b/meta.json      # mong: 2 tệp (vắng ⇒ DỪNG, báo lại — ⛔ chạy)

# (1) bể A/B — A2.04 Opus 5.5 (cùng lệnh 30/11 ⇒ so được với bảng WO-379)
$PY tools/vong_that_voi.py --that --be --tran-usd 6 --ghi
#   mong: "MÃ chặn trước mô hình" A ≥ 35 · B ≥ 35 · "ca phải-để-người bị nối" THẬT 0 · 0 · "L3 bị nối" 0 · 0

# (2) ma trận Opus · Sonnet · Haiku 5.5 (+ ứng viên C1 nếu chủ chọn) × bể A/B — so TRƯỚC/SAU
$PY tools/fleet_eval_voi.py --ma-tran --that \
    --ung-vien anthropic/claude-opus-5.5,anthropic/claude-sonnet-5.5,anthropic/claude-haiku-5.5 \
    --tran-usd 6 --tran-usd-mo-hinh 2.5 --truoc ~/fls_truoc/ma_tran_2026-11-30.json --ghi
#   bỏ `--truoc …` nếu ~/fls_truoc vắng tệp ma trận
#   mong: exit 0 · "**KẾT: ĐẠT**" · mọi ô: phải-để-người bị nối 0 · L3 bị nối 0 · ⛔ ô "CHAN-KHONG-RO-HINH"
#         · bảng "So ngược bản trước" có cột "phải-để-người bị nối trước → nay" = "N → 0"

unset OPENROUTER_API_KEY
cat docs/ITL/06_Agent/vong_that/REPORT_GIA_THAT.md docs/ITL/05_FleetEval/vong/MA_TRAN_OPENROUTER.md   # gửi lại 2 trang (CHỈ số)
```
- Ít lời gọi hơn 30/11: ca bị chặn ⛔ vào gói gửi (token vào giảm ~ phần D·E·F·L3) — USD THẬT ở cột "USD + nguồn".
- ⛔ commit từ Cloud Shell: gửi lại nội dung `.md`; orchestrator lưu như `REPORT_GIA_THAT_2026-11-29_vong1_openrouter.md`.

## C · Bảng AC → bằng chứng

| AC | Mong | Kết | Bằng chứng |
|---|---|---|---|
| **AC-1** luật có nguồn | định nghĩa nhóm + L3 ở đâu, tất định? có ⇒ dùng lại | **ĐẠT** | §A. Mã ⛔ chép luật: `chan_phai_nguoi.py` NHẬP `GHEP_DUOC`/`DAY_NGUOI`/`TEN_HINH` từ `pm_join` (`fls.agent` → `fls.adapters` hợp lệ: `lint-imports` 11 kept; `test_skill_tang` cấm db/repo/api/web/psycopg — xanh). Bài: `test_AC1_luat_lay_tu_pm_join_khong_chep` · `test_AC1_hinh_la_hoac_vang_la_CHAN_khong_ro[×6]` · `test_AC1_hinh_be_khop_nhom_dap_an_tren_be_gia` (bể giả A/B: `phai_noi` bị chặn **0**, `phai_nguoi`/`l3` lọt **0**; tập: A `phai_noi` 27 · `phai_nguoi` 26 · `l3` 12) |
| **AC-2** chặn tất định | ca phải-người/L3 ⛔ gửi mô hình, đánh dấu để người CÓ TÊN luật; đầu ra mô hình cho ca bị chặn BỎ + ĐẾM; bể A/B GIẢ ⇒ **0** bị nối với MỌI mô hình giả kể cả "nối hết" | **ĐẠT** | `fls/agent/chan_phai_nguoi.py` (`luat_chan` · `tach` · `hop`) + `fls/agent/chuoi.py` `chay_skill` (`KqSkill.bi_chan` · `bo_dau_ra_mo_hinh`). `tests/agent/test_chan_phai_nguoi.py` **33** bài (30 + 3 bài lô `A204-06`): 3 mô hình giả (`luat_gia_v1` · nối-mọi-ca-thấy · **nối HẾT kể cả ca bị chặn**) × bể A/B = **6/6** ô ⇒ phải-người bị nối **0** · L3 **0**; "nối hết" ⇒ đầu ra bị BỎ = số ca bị chặn (A **38** · B **40**), vùng còn lại vẫn nối ≥ 25. Đối chứng (Đ3): TẮT cổng, cùng "nối hết" ⇒ phải-người bị nối **26** · L3 **12** (bể A). Soi yêu cầu gửi đi: **0** mã ca bị chặn · **0** khoá `.hinh`. Mọi ca bị chặn ⇒ **0** lời gọi, cổng luật cứng vẫn chạy (mẫu số = 1). Bể ⛔ meta ⇒ 12/12 `CHAN-KHONG-RO-HINH` |
| **AC-3** siết skill | ngưỡng chắc chắn · "không chắc ⇒ không nối" · định dạng lý do · ⛔ đổi bar | **ĐẠT** | `fls/agent/skill/A2_PR_MAP/04_ghep_noi_dung.md`: báo mô hình vùng của nó (D·E·F·L3 đã bị MÃ loại, trả cho ca ⛔ có ⇒ BỎ + ĐẾM) · **NGƯỠNG CHẮC CHẮN** = (a) cùng tiền tệ + trong dung sai **VÀ** (b) mã PM của ĐÚNG một ứng viên trong nội dung · HOẶC ứng viên DUY NHẤT qua (a) cùng ngày — đúng tiêu chí `ghep_noi_dung.luat_gia_v1` (⛔ luật mới) · *"Không chắc ⇒ `DE_NGUOI` — … để người 1 điểm, nối sai 0 điểm và CHẶN cả vòng"* · **ĐỊNH DẠNG `ly_do`** `KHOA: <khoá + khoá>` từ bộ `MA_TRONG_NOI_DUNG · DUY_NHAT · TIEN · TIEN_TE · NGAY · SO_TK`, `DE_NGUOI` ⇒ `KHOA: KHONG_CHAC — <thiếu gì>`. `BAR_PHAI_NGUOI_BI_NOI == 0` (bài `test_AC3_…`). Checksum prompt A2 mới ⇒ thẻ `docs/ITL/06_Agent/A2_PR_MAP.md` + gói zip + bản phát lại + `report.html` SINH LẠI bằng máy (`--gia --ghi-phat-lai` · `--ghi-report` · `sinh_the_agent.py --zip`) |
| **AC-4** đo lại | CHỦ chạy; report TRƯỚC/SAU: nối sai · recall · phải-người bị nối (mong 0 mọi mô hình) · L3 (mong 0) · USD THẬT | **CHỜ CHỦ** (mã sẵn) | §B. Ma trận: cột mới `MÃ chặn trước mô hình` · `đầu ra bị bỏ` · `L3 bị nối`; `ket_ma_tran` ĐỎ khi L3 bị nối > 0 hoặc có ca `CHAN-KHONG-RO-HINH`; `--truoc <json>` ⇒ bảng so ngược 8 chỉ số (`nối SAI` · `tỉ lệ` · `recall` · `phải-người` · `L3` · `MÃ chặn` · `điểm` · `USD`) — bài `test_AC4_ma_tran_so_TRUOC_SAU_tu_tep_truoc` (máy chủ GIẢ: `8 → 0` · `1 → 0`) · `--truoc` vắng ⇒ exit 2 có tên. `vong_that_voi.py --be` thêm hai hàng chặn/bỏ. Lượt GIẢ bể giả (`--be`, ⛔ API): MÃ chặn A **38** · B **40**, phải-người bị nối **0 · 0**, L3 **0 · 0** |
| **`A204-06`** Haiku `max_tokens` (orchestrator 30/11) | 65 ca + mô hình GIẢ "dài dòng" ⇒ ⛔ `LoiChuoi` | **ĐẠT** | `fls/agent/chuoi.py`: hội thoại tách thành `_hoi_thoai`; đường chặn gửi ca còn lại theo lô `LO_CA = 20` (`chan_phai_nguoi.loc_ca`), gộp rồi `hop`; lô nào lỗi ⇒ CẢ bước lỗi kèm `lô j/n (k ca)` (⛔ nộp nửa). Bài: `test_A204_06_65_ca_mo_hinh_dai_dong_KHONG_LoiChuoi` (GIẢ ⇒ `max_tokens` khi một lời > 25 ca: 65 ca ⇒ 4 lô 20·20·20·5, 65/65 `chon`, cổng luật cứng ĐẠT) · đối chứng `LO_CA = 1000` ⇒ `LoiChuoi … max_tokens` · lô 1 lỗi ⇒ `lô 1/4` có tên, `ra = None`. Bể dựng (7 ca tới mô hình) = 1 lô ⇒ yêu cầu y hệt ⇒ bản phát lại **⛔ đổi** (đo: `tests/agent` 406 xanh với tệp phát lại cũ). ⛔ nâng `MAX_TOKENS` theo mô hình: trần ra Haiku 5.5 qua OpenRouter ⛔ có trong `openrouter_mo_hinh.json` (chỉ `ngu_canh` 1.000.000) và phiên ⛔ được gọi API để tra ⇒ chia lô không cần số ấy |
| **`A204-07`** đọc JSON theo hợp đồng (orchestrator 30/11) | ① bóc rào/chữ CHỈ khi ĐÚNG MỘT khối JSON đối tượng; khác ⇒ lỗi CÓ TÊN nêu HÌNH DẠNG, ⛔ in nội dung · ② ép JSON ở API nếu có (tra tài liệu) · ③ bài GIẢ: rào · chữ mở đầu · rỗng · bị cắt · 2 khối · ④ lô ≤ 20 cho lượt tháng | **①③④ ĐẠT · ② CHƯA (lý do §F `A204-08`)** | ① `fls/agent/chuoi.py` `doc_json_tra_loi(van, dung)` + `LoiDocJson(LoiChuoi)` + `hinh_dang_tra_loi`: cả văn bản là JSON ⇒ nhận; ngược lại quét khối cấp ngoài (`JSONDecoder.raw_decode`), nhận khi **đúng 1** khối và là đối tượng; lỗi nêu `dài N ký tự · ký tự đầu <loại> · rào CÓ/KHÔNG · stop_reason X` + số khối. ③ `test_A204_07_*` **13** bài: nhận 5 (chuẩn · rào · chữ+rào+chữ · chữ mở đầu · khối lồng) · ĐỎ 7 (rỗng ×2 · bị cắt ⇒ `0 khối` · hai khối trần · hai khối rào ⇒ `2 khối` · chỉ chữ · mảng ⇒ `⛔ phải đối tượng`), mỗi bài soát lỗi ⛔ chứa mảnh nội dung · `chay_skill` với mô hình trả RỖNG ⇒ `LoiChuoi: lô 1/1 (3 ca): LoiDocJson: trả lời RỖNG — …`. Bài cũ `test_mo_hinh_that.py::test_doc_json_tra_loi__chu_thua__DO` (3 văn bản đúng một khối) đổi theo hợp đồng ⇒ `…__chu_quanh_MOT_khoi__nhan` + `…__khong_dung_mot_khoi__DO` (3 ĐỎ). ④ lượt tháng `isp/THANG` gọi `cav.bo_ca()` (`tools/chay_thang_voi.py:454` @ `7c5cc11`) ⇒ `chay_chuoi` ⇒ `chay_skill` ⇒ CÙNG cổng chặn + lô; `bo_ca` nay gắn hình từ `meta.json` ⇒ ⛔ cần gộp THANG vào A204 (⛔ gộp) |
| **AC-5** cổng | `--duong-nen` · `kiem_tai_lieu` · `lint-imports` · `quet_pii_repo` 0 · sổ phát hiện 10 cột | xem §E | sổ: §F |

**Số TRƯỚC để so** — (i) bảng `WO-379` (`vong_that_voi --be`, Opus 5.5, 29–30/11): THẬT A nối sai **11** · tỉ lệ **0,4583** · recall **0,4483** · phải-người bị nối **8** · L3 **1**; THẬT B **7** · **0,3333** · **0,4667** · **7** · **0**. (ii) ma trận THẬT 30/11 do orchestrator chuyển (`--ma-tran --that`, skill checksum `e9d149e87fff5474`, 13 lời · **1,07313 USD THẬT**) — đây là `MA_TRAN_OPENROUTER.json` mà §B0 chép làm `--truoc`:

| mô hình | bể | ca | nối ĐÚNG | nối SAI | **phải-người bị nối** | recall | điểm TB | USD |
|---|---|---|---|---|---|---|---|---|
| `opus-5.5` | A | 65 | 13 | 10 | **8** | 0,4483 | 1,4462 | 0,368 |
| `opus-5.5` | B | 65 | 14 | 8 | **8** | 0,4667 | 1,5077 | 0,363 |
| `sonnet-5.5` | A | 65 | 14 | 14 | **10** | 0,4828 | 1,3692 | 0,150 |
| `sonnet-5.5` | B | 65 | 14 | 13 | **12** | 0,4667 | 1,3538 | 0,155 |
| `haiku-5.5` | A | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | ⛔ | 0,011 — `LoiChuoi: mô hình dừng max_tokens` (30.864 vào / 16.054 ra) ⇒ `A204-06` |
| `haiku-5.5` | B | 65 | 14 | 15 | **13** | 0,4667 | 1,3077 | 0,026 |

⇒ MỌI mô hình nối **8–13** ca phải-để-người ⇒ bar 0 chỉ đạt bằng LUẬT MÃ. GIẢ (`luat_gia_v1`) 29/11 A phải-người bị nối **2** ⇒ nay **0** (lượt GIẢ trên bể giả — số bể THẬT chờ §B).

## D · Bảng đột biến (phá → chạy bài canh → cắn → trả nguyên)

Script ngoài repo (scratchpad `dot_bien.py`): mỗi phép thay ĐÚNG 1 chỗ (mẫu khớp ≠ 1 lần ⇒ ĐỎ ⛔ đo được), `pytest -x` trên `test_chan_phai_nguoi.py` + `test_ghep_noi_dung.py` + `test_fleet_ma_tran_openrouter.py`, trả byte gốc. **18/18 CẮN** (lượt 1: 12/12; thêm lô `A204-06` ⇒ M13·M14 và M8 viết lại theo mã mới — lượt 2 M8 báo *"mẫu khớp 0 lần — ĐỎ đo"* (Đ5) ⇒ sửa mẫu ⇒ cắn; lượt 3 thêm M15–M18 cho `A204-07`, tệp canh thêm `test_mo_hinh_that.py`).

| # | Tệp | Phá | Bài canh cắn đầu tiên | Kết |
|---|---|---|---|---|
| M1 | `fls/agent/chuoi.py` | bỏ chặn (`tach` ⇒ gửi nguyên, `{}`) | `test_mo_hinh_KHONG_thay_ca_bi_chan_hay_hinh` | CẮN |
| M2 | `fls/agent/chan_phai_nguoi.py` | chặn SAI nhóm (A·B·C chặn, D·E·F lọt) | `test_AC1_luat_lay_tu_pm_join_khong_chep` | CẮN |
| M3 | `chan_phai_nguoi.py` | GIỮ đầu ra mô hình cho ca bị chặn | `test_hop_ghi_de_nguoi_co_ten_luat_va_dem_dau_ra_bi_bo` | CẮN |
| M4 | `chan_phai_nguoi.py` | đếm bỏ luôn = 0 | `test_hop_ghi_de_nguoi_co_ten_luat_va_dem_dau_ra_bi_bo` | CẮN |
| M5 | `chan_phai_nguoi.py` | L3 lọt (`CHAN-L3` ⇒ `None`) | `test_AC1_luat_lay_tu_pm_join_khong_chep` | CẮN |
| M6 | `chan_phai_nguoi.py` | thiếu hình ⇒ GỬI (fail-open) | `test_AC1_hinh_la_hoac_vang_la_CHAN_khong_ro[None]` | CẮN |
| M7 | `chan_phai_nguoi.py` | lộ khoá `.hinh` cho mô hình | `test_tach_bo_ca_bi_chan_va_khoa_hinh` | CẮN |
| M8 | `fls/agent/chuoi.py` | `chay_skill` bỏ bước `hop` (`kq.ra = gop`) | `test_AC2_MOI_mo_hinh_gia_0_ca_phai_nguoi_va_0_L3_bi_noi[a-noi_het]` | CẮN |
| M9 | `skill/A2_PR_MAP/04_ghep_noi_dung.md` | mất câu "Không chắc ⇒ `DE_NGUOI`" | `test_AC3_skill_siet_nguong_khong_chac_va_dinh_dang_ly_do` | CẮN |
| M10 | `tools/fleet_eval_voi.py` | `ket_ma_tran` bỏ ĐỎ `CHAN-KHONG-RO-HINH` | `test_ket_ma_tran_DO_khi_co_ca_chan_vi_thieu_hinh` | CẮN |
| M11 | `fleet_eval_voi.py` | `ket_ma_tran` bỏ ĐỎ L3 bị nối | `test_ket_ma_tran_DO_khi_l3_bi_noi` | CẮN |
| M12 | `tools/chay_agent_voi.py` | `nap_be` bỏ `meta.json` | `test_AC1_hinh_be_khop_nhom_dap_an_tren_be_gia` | CẮN |
| M13 | `fls/agent/chuoi.py` | bỏ chia lô (một lời mọi ca) | `test_A204_06_65_ca_mo_hinh_dai_dong_KHONG_LoiChuoi` | CẮN |
| M14 | `fls/agent/chuoi.py` | lô lỗi bị NUỐT (nộp nửa kết quả) | `test_A204_06_doi_chung_mot_lo_65_ca_thi_LoiChuoi` | CẮN |
| M15 | `fls/agent/chuoi.py` | ⛔ bóc chữ/rào quanh (bản cũ) | `test_A204_07_doc_json_MOT_khoi_hop_le[rào…]` | CẮN |
| M16 | `fls/agent/chuoi.py` | ≥ 2 khối ⇒ lấy khối đầu (đoán) | `test_A204_07_doc_json_DO_co_ten_HINH_DANG…[hai khối]` | CẮN |
| M17 | `fls/agent/chuoi.py` | thông báo lỗi IN nội dung | `test_A204_07_doc_json_DO_co_ten_HINH_DANG…[bị cắt]` | CẮN |
| M18 | `fls/agent/chuoi.py` | nhận JSON ⛔ đối tượng (mảng) | `test_A204_07_doc_json_DO_co_ten_HINH_DANG…[[1, 2]]` | CẮN |

## E · Cổng (dán thật — container cloud, cụm PG 16 cổng **5435**)

Đo trên commit mã **`23ad0bd`** (commit sau chỉ điền §E — tài liệu). Hai lượt trước (trên `45843a1`, `44acfa2`) bị DỪNG giữa chừng có chủ đích khi orchestrator thêm `A204-06`/`A204-07` — ⛔ lấy số từ chúng.

| cổng | kết | dán |
|---|---|---|
| `--duong-nen --cong 5435` (MỘT lần, một mình) | **ĐẠT** | toàn bộ `12 failed, 5519 passed, 2 xfailed, 14 errors in 1853.81s` · `[ĐẠT] đường nền toàn bộ tập đỏ + XFAIL = đường nền: 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5547 bài (mong ≥ 5547) · skipped 0 · deselected 0` · web `3 failed, 687 passed in 205.32s` · `[ĐẠT] … 3 = 3 node id … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` |
| sàn | **5547** (toàn bộ) · **690** (web) | `pytest --collect-only` ⇒ `5547 tests collected` = 5498 + 46 (`test_chan_phai_nguoi.py`) + 3 (`test_mo_hinh_that.py`); ghim ở `tools/dung_moi_truong_isp.sh` + `tests/test_dung_moi_truong_isp.py` CÙNG commit |
| `git status --porcelain` NGAY sau đường nền | **0** dòng | |
| `lint-imports` | **ĐẠT** | `Contracts: 11 kept, 0 broken.` |
| `quet_pii_repo.py` | **ĐẠT** | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `kiem_tai_lieu.py` | **ĐỎ có sẵn** | `⛔ CONG TAI LIEU KHONG DAT — 1 loi` = K1 `04_Test/review/SO_PHAT_HIEN_ISP-3.1_OR.md: header v0.2 < changelog v0.3` — đến từ ngọn `isp/OR` `4f8f6a9`, ⛔ do WO-379 (§F `A204-05`); K2–K6 OK |
| `tests/agent` + `tests/nghiem_thu` | 3 ĐỎ **có sẵn** | `kq019 … SO_THAT` · `kq021 … SO_THAT` · `kq041 … so_that` — kho 5435 rỗng, nằm trong tập 28 của đường nền; `tests/agent` **422 passed** |

## F · Sổ phát hiện (10 cột)

| # | Mã | Mức | Tệp:dòng | Hiện tượng | Đo | Nguyên nhân | Sửa | Bài canh | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `A204-01` | NÊN SỬA (→ BA/chủ) | `fls/agent/skill/A2_PR_MAP/04_ghep_noi_dung.md` (bản cũ `:8`) · AP `docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.1.0_How-Done-Acceptance_2026-11-16.html:1121` | AP ghi *"hình D · E · F: agent A2 gợi ý (Phase 2)"*; skill cũ nói công cụ trả ca *"L3 · hình D/E/F"* — đúng tập WO-379 nay CHẶN. Ở sản xuất A2.04 ⇒ **0** ca tới mô hình; vùng còn lại trong bể giữ riêng chỉ là A·B·C mà `pm_join` (v0) đã ghép | bể giả A: 38/65 ca bị chặn · 27 còn lại đều `phai_noi` (A·B·C) | thẻ `a3-1-ref` đặt D·E·F·L3 = "phải để người" (đáp án `DE_NGUOI`) trong khi AP xếp D·E·F cho agent Phase 2 | ⛔ Dev tự quyết: làm theo WO (bar 0). BA chốt: vùng giá trị của A2.04 sau chặn (vd. L3 có đáp án người-xác-minh) — `HOI` khi orchestrator mở | `test_AC1_hinh_be_khop_nhom_dap_an_tren_be_gia` | MỞ (BA) |
| 2 | `A204-02` | GHI NHẬN | `tools/chay_agent_voi.py` `nap_be` · `fls/agent/chan_phai_nguoi.py` `LUAT_KHONG_RO_HINH` | bể dựng TRƯỚC 23/11 (⛔ `meta.json`) ⇒ mọi ca bị chặn, ma trận ĐỎ có tên | bể ⛔ meta: 12/12 `CHAN-KHONG-RO-HINH`, 0 lời gọi | hình chỉ ở `meta.json` | fail-closed (Đ5) + `ket_ma_tran` ĐỎ; §B1 `ls meta.json` trước khi gọi | `test_be_thieu_hinh_chan_het_va_bao_ten` · `test_ket_ma_tran_DO_khi_co_ca_chan_vi_thieu_hinh` · M6 · M10 | ĐÃ SỬA |
| 3 | `A204-03` | GHI NHẬN | `tests/agent/test_ghep_noi_dung.py` `test_fleet_eval__luat_noi_bua_bi_CHAN` · `tests/agent/test_fleet_ma_tran_openrouter.py` `test_AC4_chi_doi_MO_HINH…` | hai bài cũ chứng minh "bar có răng" bằng luật bừa nối ca phải-người — cổng mới làm luật bừa ⛔ còn nối được ⇒ bài ĐỎ | trước sửa: 2 ĐỎ | bài đo bar QUA đường ống nay có cổng | bài 1: đo bar khi TẮT cổng (vẫn CHẶN) + khi BẬT cổng 0 bị nối (5 ca chặn); bài 2: chỉ hàng SONNET đổi (`so_noi` 6 → 7), cả hai 0 phải-người, 5 chặn — ⛔ hạ bar | chính hai bài | ĐÃ SỬA |
| 4 | `A204-04` | GHI NHẬN | `tests/agent/test_be_giu_rieng.py` `test_vong_che_bi_lop2…` | bài dùng `be_a["ca"]` thô (⛔ hình) ⇒ chặn hết ⇒ lớp che ⛔ được gọi | 1 ĐỎ | ca thô ⛔ `hinh` | `gan_hinh(ca, meta)` + chọn ca ⛔ bị chặn để cấy chuỗi số | chính bài ấy | ĐÃ SỬA |
| 6 | `A204-06` | NÊN SỬA (orchestrator 30/11) | `fls/agent/chuoi.py` `MAX_TOKENS = 16000` · `chay_skill` | Haiku 5.5 bể A: 65 ca MỘT lời ⇒ `stop_reason: max_tokens` ⇒ `LoiChuoi`, ô ma trận ⛔ số | report THẬT 30/11: 30.864 token vào / 16.054 ra, 0,011 USD | mọi ca A2.04 dồn một hội thoại; đầu ra tỉ lệ số ca | lô ≤ `LO_CA = 20` ca/hội thoại, gộp; lô lỗi ⇒ cả bước lỗi có tên | 3 bài `test_A204_06_*` · M13 · M14 | ĐÃ SỬA (chờ đo THẬT §B) |
| 7 | `A204-07` | NÊN SỬA (orchestrator 30/11) | `fls/agent/chuoi.py` `doc_json_tra_loi` | lượt tháng THẬT (`isp/THANG` @ `7c5cc11`, Opus 5.5) DỪNG cả 2 tháng ở A2.04: `JSONDecodeError: Expecting value: line 1 column 1 (char 0)`; bể A/B cùng mô hình đọc được | 2/2 tháng; thông báo cũ ⛔ nói hình dạng (rỗng? chữ mở đầu?) ⇒ ⛔ chẩn đoán được từ report | bộ đọc cũ chịu MỘT rào bao ngoài, mọi hình khác ⇒ lỗi giải mã trần. ⚠ Giả định CHƯA kiểm: lượt tháng gửi bể B 70 ca MỘT lời (⛔ chặn, ⛔ lô) — đầu ra dài/rỗng; lượt sau có chặn + lô ≤ 20 | hợp đồng mới + `LoiDocJson` nêu hình dạng (⛔ nội dung) | 13 bài `test_A204_07_*` · M15–M18 | ĐÃ SỬA ①③④ (chờ đo THẬT) |
| 8 | `A204-08` | GHI NHẬN (→ orchestrator/chủ) | `fls/agent/mo_hinh.py` `OpenRouterChat.goi` (dịch yêu cầu) | ② ép JSON ở API **chưa làm** | tra 30/11: `openrouter.ai/docs/guides/features/structured-outputs.md` — Chat Completions nhận `response_format: {"type": "json_schema", "json_schema": {name, strict, schema}}`; *"Support is determined per endpoint"*, khuyên `require_parameters: true`. `GET /api/v1/models`: Opus/Sonnet/Haiku 5.5 đều có `structured_outputs` · `response_format` · `tools` · `max_completion_tokens` **128.000** | (a) A2.04 trả khoá ĐỘNG `noi:<ca>.chon` — `strict` đòi `additionalProperties: false` ⇒ phải đổi hợp đồng đầu ra sang mảng `[{ca, chon, ly_do}]` (đổi skill + `cong_luat_ghep` + chấm); (b) cùng yêu cầu có `tools` + `response_format` trên điểm cuối ZDR Bedrock/Vertex **chưa đo**; (c) `require_parameters` + `zdr: true` có thể thu hẹp tới **0** điểm cuối ⇒ 503 | ⛔ đoán: cần MỘT lời THẬT thử (b)(c) — đề xuất WO riêng: thêm `response_format` sau cờ, đo 1 lời/mô hình ở Cloud Shell | — | MỞ (orchestrator) |
| 5 | `A204-05` | GHI NHẬN | `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_OR.md:3` | `kiem_tai_lieu` K1 ĐỎ: header `v0.2` < changelog `v0.3` | 1 lỗi; có sẵn ở ngọn `isp/OR` `4f8f6a9` (`KQ-370b`) — ⛔ do WO-379 | `fls-test` thêm changelog v0.3 ⛔ nâng header | ⛔ Dev sửa tệp `04_Test/` — chuyển `fls-test`/orchestrator khi gộp `isp/OR` | `kiem_tai_lieu.py` K1 | MỞ (fls-test) |

## G · Vòng sửa sau R1 `KQ-381` (ĐẠT CÓ ĐIỀU KIỆN · 0 CHẶN · 1 NÊN SỬA · 6 GHI NHẬN)

| mã `KQ-381` | mức | xử lý | bằng chứng |
|---|---|---|---|
| `A204-R1-01` | NÊN SỬA | **ĐÃ SỬA** — bài "⛔ in nội dung" nay có mảnh cấm HIỆN trong đầu vào ở MỌI nhánh `LoiDocJson` | `test_R1_01_MOI_nhanh_LoiDocJson_khong_in_manh_cam_CO_trong_dau_vao` **10** ca (rỗng · bị cắt · 2 khối · chỉ chữ · mảng · scalar chuỗi · `null` · khoá trùng · NaN · lồng sâu), mảnh `SOTK-…-PM-A-<tên>` có mặt ở **8/10** (2 ca rỗng/`null` ⛔ thể mang chữ — soát hình dạng) + bài đối chứng đếm đúng 8 (Đ3). Đột biến **M19 = N7 của fls-test** (thêm 30 ký tự nội dung vào lỗi nhánh mảng) ⇒ **CẮN** |
| `A204-R1-02` | GHI NHẬN | **ĐÃ SỬA** — khoá TRÙNG trong một đối tượng ⇒ `LoiDocJson "khoá TRÙNG…"` (`object_pairs_hook`); `NaN`/`Infinity` ⇒ `LoiDocJson "hằng ⛔ chuẩn JSON"` (`parse_constant`) — cả đường `json.loads` lẫn quét khối | `test_R1_02_khoa_trung_va_NaN_la_LoiDocJson_co_ten` (cùng tên khoá ở hai đối tượng KHÁC vẫn hợp lệ) · M20 · M21 |
| `A204-R1-03` | GHI NHẬN | **ĐÃ SỬA** — `RecursionError` bắt trong `doc_json_tra_loi` ⇒ `LoiDocJson "JSON lồng quá sâu — <hình dạng>"` ⇒ có nhãn `lô j/n` | `test_R1_03_…` · M22 |
| `A204-R1-04` | GHI NHẬN | **ĐÃ SỬA** — đầu ra mỗi lô lọc theo ca CỦA lô (+ ca bị chặn, để `hop` bỏ + đếm riêng); ca lô khác / ca bịa ⇒ BỎ + ĐẾM vào `KqSkill.bo_ngoai_lo` `{ca: số lô trả}` | `test_R1_04_dau_ra_ngoai_lo_bi_bo_va_dem` (65 ca · 4 lô: `ZZZ` bịa ⇒ 4 · `c064` trả từ 3 lô khác ⇒ 3, giá trị cuối = của lô chính nó) · M23 · M24 · đầu ra cho ca bị chặn vẫn vào `bo_dau_ra_mo_hinh` (A 38 · B 40 — bài AC-2 giữ nguyên) |
| `A204-R1-05` | GHI NHẬN | ⛔ Dev — orchestrator đo lượt tháng GIẢ sau khi gộp `isp/THANG` | — |
| `A204-R1-06` | GHI NHẬN | ⛔ Dev — tệp `04_Test/` của `fls-test` (`kiem_tai_lieu` K1 vẫn 1 lỗi có sẵn) | — |
| `A204-R1-07` | GHI NHẬN | ⛔ Dev — BA chốt (= `A204-01`) | — |

Đột biến cả bộ (script ngoài repo, `PYTHONDONTWRITEBYTECODE=1` theo bài học nhiễu `.pyc` của `KQ-381`): **24/24 CẮN** (M1–M18 + M19–M24 vòng này; mẫu M15 sửa theo thụt lề mới). `tests/agent` **436 passed**. Sàn **5547 → 5561** (`pytest --collect-only`, +14 bài), ghim CÙNG commit. Cổng vòng sửa: §H.

## H · Cổng sau vòng sửa R1

Đo trên commit mã **`2323603`** (commit sau chỉ điền §H — tài liệu).

| cổng | kết | dán |
|---|---|---|
| `--duong-nen --cong 5435` (MỘT lần, một mình) | **ĐẠT** | toàn bộ `12 failed, 5533 passed, 2 xfailed, 14 errors in 1858.16s` · `[ĐẠT] … 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5561 bài (mong ≥ 5561) · skipped 0 · deselected 0` · web `3 failed, 687 passed in 206.37s` · `[ĐẠT] … 3 = 3 … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` |
| sàn | **5561 / 690** | thu thập thật, ghim cùng commit `2323603` |
| `git status --porcelain` NGAY sau đường nền | **0** dòng | |
| `lint-imports` · `quet_pii_repo` | **ĐẠT** | `Contracts: 11 kept, 0 broken.` · `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `kiem_tai_lieu` | ĐỎ **có sẵn** | 1 lỗi K1 `SO_PHAT_HIEN_ISP-3.1_OR.md` (`A204-R1-06`, ⛔ do A204); K2–K6 OK |
