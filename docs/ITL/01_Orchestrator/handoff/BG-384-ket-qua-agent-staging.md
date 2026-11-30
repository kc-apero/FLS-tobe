# BG-384 — bàn giao `WO-383` · kết quả chạy agent XEM ĐƯỢC trên link staging

| | |
|---|---|
| **Thuộc** | `WO-383` |
| **Phát bởi** | `fls-dev` · 2026-11-30 *(phiên cloud · cụm PG **5437**)* |
| **Nhận** | `fls-test` *(R1 `KQ-385` · R2 cuối `KQ-386`)* + **chủ** *(khối lệnh Cloud Shell §D)* |
| **Commit** | `claude/bold-galileo-zukpaf-isp/KQWEB` ngọn nhánh = commit BG-384 *(mã + sàn @ `d79ae94`; đã đẩy)* |
| **Nền** | `isp/KQWEB` = nhánh làm việc `38795f6` ⊕ gộp `isp/STG-WEB` *(cổng IAP + `/login` — màn mới phải nằm SAU nó)* ⊕ `isp/THANG` ⊕ `isp/OR` *(định dạng 3 loại báo cáo + mã sinh tệp mẫu)* ⊕ gộp lại nhánh làm việc @ `785b2ed` trước bàn giao. Xung đột: CHỈ sàn pytest (`tools/dung_moi_truong_isp.sh` + bài ghim) ⇒ bản nhánh làm việc rồi đặt = thu thập thật |

## Kết luận một dòng
Hai sổ CHỈ-THÊM `fls_agent_vong` · `fls_agent_goi` (di trú `0028`) + bước **11** đẩy 3 loại báo cáo + nhật ký lời gọi bằng `fls_ghi` (khoá lạ ⇒ cả lượt ⛔ ghi; chạy lại ⛔ nhân đôi; BÁO CÁO `mong` hai chiều) + 2 tuyến `GET` + màn **⑦ Kết quả agent** sau IAP/`/login`; **AC 6/6** có bằng chứng; **12/12** đột biến bị bắt; ⛔ chạy ở GCP — giả định có tên ở §F.

## Đã đổi
| Tệp | Vì sao |
|---|---|
| `fls/db/migrations/0028_ket_qua_agent.sql` *(mới)* · `fls/db/schema.py` · `fls/db/erd_policy.py` | Hai bảng + trigger `fls_chan_sua_agent`/`fls_chan_truncate_agent` (UPDATE/DELETE/TRUNCATE ⇒ `INV-I08`). `van_tay` UNIQUE · `(van_tay_tep, thu_tu)` UNIQUE. Đảo ERD (⛔ gắn dòng sổ nào). Dòng đầu `schema.py` 20 → **22** bảng |
| `tools/staging/sql/02b_phan_quyen.sql` · `tools/staging/02_di_tru_phan_quyen.sh` | `fls_ghi`: REVOKE UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER trên hai sổ (như `fls_itl`). BÁO CÁO 02 **+6** mục: `quyền trên fls_agent_vong/goi` = `INSERT,SELECT` · `UPDATE …/DELETE … bị chặn`; mục "thiếu DML" trừ thêm 2 sổ (nhãn đổi theo — Đ4) |
| `tools/staging/day_ket_qua_agent.py` *(mới)* | Bộ đẩy: bản khai khoá CHO PHÉP theo loại (`KHAI_*` — đọc từ mã sinh tệp: `vong_that_voi.chay` · `fleet_eval_voi.chay_ma_tran_tron` · `chay_thang_voi.sinh_report` · `NhatKyGoi.dict`); khoá lạ / chuỗi > 300 / kiểu lạ ⇒ TỪ CHỐI có tên đường khoá, **cả lượt ⛔ ghi**. KẾT = hàm chấm của CHÍNH công cụ (`vt.ket` · `fe.ket_ma_tran` · `t.dat_thang`). Nối lời gọi ↔ vòng bằng vân tay `tong` (⛔ đoán giờ); nhật ký ⛔ khớp báo cáo nào ⇒ vòng riêng `CHỈ NHẬT KÝ` (hay `ĐỎ` nếu có `loi`). USD THẬT = `usd_theo_nguon.THẬT`; chế độ GIẢ ⇒ 0. BÁO CÁO: kế hoạch đo từ kho TRƯỚC khi ghi, đo SAU bằng kết nối MỚI |
| `tools/staging/11_day_ket_qua_agent.sh` *(mới)* | Vỏ Cloud Shell (khuôn 05): Secret Manager `fls-staging-pg-fls_ghi` (⛔ in) → Auth Proxy → `day_ket_qua_agent.py`; `FLS_CHO_GHI_THAT=1` + `--nguoi-day` ⛔ email; `--goc` = repo chứa tệp JSON; ngọn mã = `git rev-parse` của repo mã (**lúc ĐẨY**) |
| `fls/repo/ket_qua_agent.py` *(mới)* · `fls/api/xu_ly.py` · `fls/api/bang_tuyen.py` | `GET /agent/vong` (≤ 500, mới trước, `so_loi_goi_kho` đếm dòng THẬT) · `GET /agent/vong/{vong_id}` (+ `goi[]` + `tong_goi{mo_hinh, agent, skill, nguon_usd}` cộng ở KHO); `run_id` ⇒ 400 · id ⛔ số ⇒ 400 · ⛔ có ⇒ 404. `BANG_CHO_PHEP` +2 |
| `fls/web/tep/man_agent.js` *(mới)* · `index.html` · `ung_dung.js` · `fls/web/phuc_vu.py` | Tab **⑦ Kết quả agent**: danh sách ⇒ chi tiết ⓐ chuỗi 4 agent + G0 · ⓑ ma trận · ⓒ tháng + khối "Mỗi cột ĐẾM GÌ" · ⓓ lời gọi + 4 bảng tổng. ĐỎ = khối `ly-do` chữ nguyên văn; mẫu số 0 ⇒ "⛔ đo được (mẫu số 0)"; GIẢ ⇒ "GIẢ — ⛔ tiền". ⛔ nút (liên kết `a[data-vong]`) ⇒ `kiem_thuyet_minh` ⛔ đổi |
| `docs/ITL/02_BA/07_API_CONTRACT.md` **v3.28** | `§4i` +2 dòng (dev KHAI — tiền lệ v3.23; BA/PO duyệt khi gộp). Bắt buộc: `test_ba07_phu_het_tuyen` đỏ nếu thiếu |
| `tests/staging/test_11_day_ket_qua_agent.py` *(mới, 23 bài)* · `tests/staging/mau_ket_qua_agent.py` *(mới)* · `tests/staging/test_02_di_tru_phan_quyen.py` *(+3 phép phá)* | §B |
| Hiện vật ERD *(`erd_export --write` · `sync_erd_doc` · `sinh_ban_do_tang` · golden `ddl.sql`)* · `tests/test_ban_do_tang.py` · `tests/test_ban_do_khau.py` | Ghim 27 → **29** thực thể · 25 → **26** FK (`fls_agent_goi.vong_id`) — biên bản giữ dòng cũ |
| `tools/staging/README.md` · `docs/ITL/03_Dev/08_CHANGELOG_RELEASE.md` | Bước 11 · dòng 30/11 |
| `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_OR.md` *(1 dòng)* | `kiem_tai_lieu` K1 ĐỎ CÓ SẴN từ `isp/OR` (header v0.2 < changelog v0.3) ⇒ bump header (`KQWEB-02`) |
| `tools/dung_moi_truong_isp.sh` · `tests/test_dung_moi_truong_isp.py` | Sàn = thu thập thật cây gộp: **5670** · web **693** (§A) |

## A · Cổng *(nguyên văn — cụm 5437)*
| Lệnh | Kết quả |
|---|---|
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5437` *(MỘT lần, một mình, @ `d79ae94`)* | **`KẾT: ĐẠT`** — toàn bộ `12 failed, 5642 passed, 2 xfailed, 14 errors in 1942.75s` ⇒ `28 = 28 node id (XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5670 bài (mong ≥ 5670)`; `tests/web` `3 failed, 690 passed` ⇒ `3 = 3 · chạy 693 (mong ≥ 693)`; 7 phép kiểm môi trường ĐẠT *(28/28 di trú · `pg_verify` 29 bảng/view 0 lệch · lint 11 kept · HD1 `chay 9845 / co 9967` · `fls_itl` = 0)* |
| `pytest --collect-only` | **5670** tests collected · `tests/web` **693** *(base `38795f6` khai 5486/690; +26 bài của WO này; web 690 → 693 KHÔNG do WO này — 0 tệp `tests/web` đổi, `git diff 38795f6 -- tests/web` = 0 dòng ⇒ `KQWEB-01`)* |
| `pytest tests/staging/test_11_day_ket_qua_agent.py` | `23 passed` |
| `pytest tests/staging/test_02_*` | `40 passed` *(37 cũ + 3 phép phá mới)* |
| `pytest tests/web` | `3 failed, 690 passed` — 3 = đúng 3 node đường nền |
| `pytest tests/db tests/test_ban_do_*.py …` | `177 passed` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — … (560 file, 3244 bang, 1006 o ngay, 104 ma QD)` |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 51 tuyen` *(49 + 2)* |
| `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 35/35 nut co mat trong CA 2 ban` |
| `python tools/quet_pii_repo.py` | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| `python -m fls.db.pg_migrate` | `da ap 1 migration: [28]` · `pg_verify: khop` *(lần sau: `khong co gi de ap`)* |
| `kiem_so_song.py` · `khop_owner.py --kiem` | ⛔ CHƯA CHẠY — BG-364 §1 đã đo ĐỎ CÓ SẴN *(đường `.venv/Scripts/lint-imports.exe` Windows · kho cục bộ rỗng)*; WO này ⛔ chạm hai thứ ấy |

## B · Bằng chứng từng AC
| AC | Bằng chứng |
|---|---|
| **AC-1** lưu | Di trú `0028` + `pg_verify: khop`. `test_AC1_fls_ghi_INSERT_duoc__UPDATE_DELETE_bi_chan__fls_doc_chi_SELECT` *(vai THẬT sau bước 02 trên kho scratch: INSERT 2 bảng được; UPDATE/DELETE/TRUNCATE ⇒ `InsufficientPrivilege` ×6; `fls_doc` SELECT được, INSERT ⇒ `InsufficientPrivilege` kể cả sau `SET default_transaction_read_only = off`)* · `test_AC1_trigger_CHI_THEM_chan_ca_chu_bang` *(siêu quyền ⇒ `INV-I08` ×3)* · `test_02 …ghi_duoc_UPDATE_agent_vong / ghi_duoc_DELETE_agent_goi / ghi_het_INSERT_agent_goi` *(BÁO CÁO 02 ĐỎ ĐÚNG tập mục)*. Bài canh khoá lạ: `test_AC1_khoa_LA_hay_noi_dung_thi_TU_CHOI_ca_luot_0_dong` ×4 (khoá lạ mức tháng · khoá lạ sâu trong `dap_an.o` · chuỗi 301 ký tự · kiểu lạ) + `test_AC1_nhat_ky_mang_khoa_noi_dung_thi_TU_CHOI` (`goi[].tra_loi`) ⇒ exit 1 · ĐỎ đúng mục `tệp bị TỪ CHỐI` · kho trước = sau |
| **AC-2** đẩy | `test_AC2_day_mau_3_loai_DAT__chay_lai_TRUNG_khong_nhan_doi` *(11.sh qua gcloud/proxy GIẢ ⇒ lần 1 THÊM 4 vòng · 7 lời, 7/7 mục ĐẠT; lần 2 TRÙNG 4 · 7, THÊM 0; kho = (4, 7); mật khẩu `fls_ghi` ⛔ trong stdout/stderr)* · `test_AC2_noi_dung_KHO_…` *(loại/KẾT/chế độ/số lời: `ma_tran ĐẠT that 4` · `thang ĐẠT gia 0` · `thang ĐỎ that 3` (chỉ nhật ký, VuotTran) · `vong_that ĐỎ gia 0`; lời gọi nối ĐÚNG vòng 4/0/3/0; GIẢ ⇒ USD THẬT 0; ĐỎ có tên "thiếu ANTHROPIC_API_KEY")* · `test_AC2_kiem_CHI_DOC_…` (kế hoạch THÊM 1, kho ⛔ đổi) · `test_AC2_tap_RONG_la_DO__D3` · `test_AC2_tham_so_xau_exit_2_va_KHONG_doc_bi_mat` ×4 · **mong hai chiều** `test_AC2_bao_cao_DO_HAI_CHIEU_khi_ghi_lech_mong` ×3 *(ghi THỪA 1 vòng ⇒ ĐỎ `vòng · THÊM`; ghi THIẾU lời gọi ⇒ ĐỎ `lời gọi · THÊM` + `TRÙNG`; kế hoạch nói dối ⇒ ĐỎ)* · `test_AC2_vai_KHAC_fls_ghi_thi_DO` |
| **AC-3** màn | `test_AC3_man_danh_sach_va_4_khoi_chi_tiet_DO_co_ten` *(cửa THẬT đọc kho scratch bằng vai `fls_doc` + Chromium headless: 4 hàng; GIẢ ⇒ "GIẢ — ⛔ tiền"; ⓐ `4/4 · 557/557 · 74/74` + G0 `12 · 6 · 0`; ⓑ 2 mô hình × bể `dung`, nối đúng 6 · sai 0; ⓒ `2025-03` `4/4 · 0/4 · 2/28` + khối "Mỗi cột ĐẾM GÌ"; ⓓ 4 lời + 4 bảng tổng; vòng CHỈ NHẬT KÝ ĐỎ có `VuotTran`; **0** chip ĐỎ trống; 0 lỗi trang)* · `test_AC3_tuyen_CHI_DOC_400_404_run_id_va_KHONG_POST` · `test_AC3_kho_RONG_thi_man_noi_RO_chua_co_vong` (Đ3). Ảnh: `anh_BG-384/` (5 ảnh, 2×, dữ liệu MẪU) |
| **AC-4** an toàn | `test_AC4_tuyen_agent_KHONG_phien_thi_401_303_va_CUA_KHONG_bi_cham` *(cổng `cong_iap.py` THẬT: `/api/fls/v1/agent/vong` · `/agent/vong/1` ⛔ phiên ⇒ **401** `FLS-CHUA-DANG-NHAP`, ⛔ JWT ⇒ **403**; `/man_agent.js` ⇒ **303 /login**; cửa ghi **0** yêu cầu; đăng nhập ⇒ đi qua đúng 1)*. Tuyến khai trong `bang_tuyen` — `soi_bang_tuyen` 51/51. `quet_pii_repo` 0 |
| **AC-5** bài | 23 + 3 bài như trên; mẫu sinh bằng CHÍNH `vong_that_voi.main --ghi` · `fleet_eval_voi.main_ma_tran(--that, máy chủ OpenRouter GIẢ)` · `dung_bo_thang`+`chay_thang_voi.main --ghi` (bộ GIẢ) · `NhatKyGoi`+`ghi_nhat_ky`. Đột biến §C |
| **AC-6** | §A |

## C · Đột biến *(Đ5 — phá nguồn, chạy bài canh, xem cắn, trả nguyên; script `dot_bien.py` chép bản lưu trả lại)*
| # | Phá | Bài cắn | Kết |
|---|---|---|---|
| M1 | khoá lạ lọt (`kiem_khai` bỏ `raise`) | `test_AC1_khoa_LA…` | BẮT · 2 failed |
| M2 | chuỗi dài lọt (trần 300 → ∞) | `test_AC1_khoa_LA…[chuoi_dai…]` | BẮT · 1 failed |
| M3 | nhân đôi (vân tay vòng + hạt ngẫu nhiên) | `test_AC2_day_mau…chay_lai…` | BẮT · 1 failed |
| M4 | bỏ cổng đăng nhập cho `/api/fls/v1/agent*` + `/man_agent.js` | `test_AC4_…` | BẮT · 1 failed |
| M5 | nhãn USD sai (GIẢ in số như tiền) | `test_AC3_man…` | BẮT · 1 failed |
| M6 | mất nhãn ĐẾM GÌ khối tháng | `test_AC3_man…` | BẮT · 1 failed |
| M7 | ĐỎ ⛔ có tên (bỏ khối lý do) | `test_AC3_man…` | BẮT · 1 failed |
| M8 | KẾT luôn ĐẠT (bỏ hàm chấm công cụ) | `test_AC2_noi_dung_KHO…` | BẮT · 1 failed |
| M9 | lời gọi ⛔ nối vòng (luôn mồ côi) | `test_AC2_noi_dung_KHO…` | BẮT · 1 failed |
| M10 | `--kiem` vẫn ghi | `test_AC2_kiem_CHI_DOC…` | BẮT · 1 failed |
| M11 | 02b ⛔ thu UPDATE/DELETE sổ agent | `test_AC1_fls_ghi…` | BẮT · 1 error *(fixture `kho_san`: bước 02 ĐỎ ngay — cắn sớm hơn bài)* |
| M12 | BÁO CÁO ⛔ so mong (luôn ĐẠT) | `test_AC2_bao_cao_DO_HAI_CHIEU…` | BẮT · 3 failed |

**12/12** bị bắt.

## D · Khối lệnh CHỦ *(Cloud Shell · `fp-a-project`)*
> Tệp JSON kết quả nằm trong repo `~/fls` của chủ (`REPORT_*.json` là tệp git THEO DÕI ⇒ ⛔ `git switch` lên đó). Dùng worktree RIÊNG cho mã mới, trỏ `--goc ~/fls`.
```bash
git -C ~/fls fetch origin claude/bold-galileo-zukpaf-isp/KQWEB
git -C ~/fls worktree add ~/fls-kqweb origin/claude/bold-galileo-zukpaf-isp/KQWEB
cd ~/fls-kqweb && git log --oneline -1                         # mong: ngọn nhánh KQWEB (commit "BG-384 …")

# ① bước 02 trên ngọn có di trú 0028 (áp di trú + quyền chỉ-THÊM)
bash tools/staging/02_di_tru_phan_quyen.sh --project fp-a-project --kiem
#   mong: KẾT: ĐỎ — 8 mục (di trú đã áp = số tệp · pg_verify · 6 mục fls_agent_vong/goi) — CHƯA kiểm ở GCP (§F G-1)
bash tools/staging/02_di_tru_phan_quyen.sh --project fp-a-project
#   mong: KẾT: ĐẠT · gửi lại phần BÁO CÁO

# ② đẩy kết quả (đọc tệp ở ~/fls)
bash tools/staging/11_day_ket_qua_agent.sh --project fp-a-project --goc ~/fls --kiem
#   mong: KẾT: ĐẠT · "tệp bị TỪ CHỐI … 0" · KẾ HOẠCH = số vòng/lời sẽ THÊM
FLS_CHO_GHI_THAT=1 bash tools/staging/11_day_ket_qua_agent.sh --project fp-a-project --goc ~/fls --nguoi-day <tên.người>
#   mong: KẾT: ĐẠT · vòng THÊM = kế hoạch · chạy lại ⇒ THÊM 0, TRÙNG = lần trước. Gửi lại TOÀN BỘ phần BÁO CÁO
#   ĐỎ "TỪ CHỐI" ⇒ gửi dòng `⛔ TỪ CHỐI …` (chỉ tên đường khoá, ⛔ giá trị) — ⛔ sửa tay tệp

# ③ dựng lại ảnh web (tag = HEAD mới ⇒ Cloud Build 3–6 phút) rồi mở link
bash tools/staging/07_link_web.sh --project fp-a-project
#   mong: KẾT: ĐẠT · ⭐ LINK … → Google → /login → tab "⑦ Kết quả agent"
```

## E · Kho thật
`KHONG_CHAM` — mọi bài chạy trên kho scratch `fls_stg_<pid>` / `fls_kqa_rong_<pid>` của cụm 5437; ⛔ cổng 5433; ⛔ GCP. Ghi THẬT chỉ khi chủ chạy ② với `FLS_CHO_GHI_THAT=1` — CHỈ-THÊM, đường lùi = ⛔ (sổ chỉ-thêm; vòng sai thì đẩy báo cáo đúng làm vòng MỚI, màn xếp mới trước).

## F · Giả định CHƯA kiểm *(⛔ GCP)*
| # | Giả định | Đo bằng |
|---|---|---|
| G-1 | 02 `--kiem` trên Cloud SQL trước di trú ĐỎ đúng 8 mục (con số suy từ cục bộ) | §D ① |
| G-2 | Tệp JSON trong `~/fls` của chủ khớp bản khai khoá (đọc từ mã ngọn `OR`/`THANG`; bản chủ chạy cũ hơn — vd `nhat_ky` thiếu `nguon_usd` — VẪN qua vì khoá ấy tuỳ chọn; khoá MỚI hơn mã ⇒ TỪ CHỐI có tên) | §D ② `--kiem` |
| G-3 | `~/.fls-staging-venv` có `psycopg` (bước 05 đã dựng) — bộ đẩy còn nhập `vong_that_voi`/`fleet_eval_voi`/`chay_thang_voi` + `fls.agent` (đo cục bộ: CHỈ thư viện chuẩn + `fls`) | §D ② |
| G-4 | Ảnh web dựng lại ở 07 mang `man_agent.js` (ảnh lấy `fls/web/tep/` như mọi màn) | §D ③ |
| G-5 | Báo cáo nhiều tháng (23 tháng ~2,9k dòng JSON) vào `chi_so jsonb` + màn vẽ dưới 1 giây | mở chi tiết vòng tháng |

## G · Dev tự thấy còn yếu
- Thời điểm chạy của vòng CHỈ có báo cáo = ngày `00:00 UTC` (báo cáo chỉ ghi `ngay`); có nhật ký thì lấy giờ trên tên tệp nhật ký (`KQWEB-03`).
- Cột `agent`/`skill` của lời gọi hôm nay luôn `—`: `NhatKyGoi` ⛔ mang hai khoá ấy (`KQWEB-04`) — bộ đẩy + kho + màn đã sẵn, cần công cụ ghi thêm.
- `ngọn mã` = lúc ĐẨY, ⛔ lúc CHẠY (báo cáo ⛔ ghi git sha) — nhãn trên màn nói rõ (`KQWEB-05`).
- Ảnh MẪU ma trận chạy chế độ `that` tới máy chủ OpenRouter GIẢ ⇒ USD "THẬT" trên ảnh là SỐ GIẢ (`KQWEB-08`) — chỉ ở ảnh/bài; dữ liệu chủ đẩy mang đúng nhãn công cụ.

## H · Sổ phát hiện (10 cột)
| # | Mã | Mức | Tệp:dòng | Hiện tượng | Đo | Nguyên nhân | Sửa | Bài canh | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `KQWEB-01` | GHI NHẬN | `tools/dung_moi_truong_isp.sh` `MONG_PYTEST_WEB` | cây gộp thu thập `tests/web` **693** ≠ hằng **690** ⇒ `test_S0_R3_02` ĐỎ trước khi đặt sàn | `pytest tests/web --collect-only` = 693; `git diff 38795f6 -- tests/web` = 0 dòng | ⛔ rõ (⛔ do WO này — 0 bài web mới) | đặt = thu thập (693) | `test_S0_R3_02_…` | ĐÃ ĐẶT · orchestrator soi nguồn 3 bài |
| 2 | `KQWEB-02` | NÊN SỬA (có sẵn) | `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_OR.md:3` | `kiem_tai_lieu` K1 ĐỎ: header v0.2 < changelog v0.3 | K1 `(da do: 560 file)` 1 lỗi | `KQ-370b` thêm changelog, ⛔ bump header (nhánh `OR`) | bump header v0.3 · 2026-11-29 (1 dòng) | K1 | ĐÃ SỬA · fls-test xác nhận |
| 3 | `KQWEB-03` | GHI NHẬN | `tools/staging/day_ket_qua_agent.py` `_luc_tu_ngay` | thời điểm vòng chỉ-báo-cáo chính xác tới NGÀY | mẫu: 2 vòng `00:00:00` | báo cáo chỉ có `ngay` | công cụ ghi `luc` ISO (ngoài WO) | — | MỞ |
| 4 | `KQWEB-04` | GHI NHẬN | `fls/agent/mo_hinh.py` `NhatKyGoi` | lời gọi ⛔ có agent/skill ⇒ tổng theo agent/skill = "—" | 7/7 lời `agent` NULL | dataclass ⛔ có trường | thêm trường ở công cụ (ngoài WO) | — | MỞ |
| 5 | `KQWEB-05` | GHI NHẬN | `11_day_ket_qua_agent.sh` `NGON` | ngọn mã = lúc đẩy | — | báo cáo ⛔ ghi sha | nhãn "Ngọn mã lúc ĐẨY" | `test_AC2_noi_dung_KHO…` (len ≥ 7) | ĐÃ NHÃN |
| 6 | `KQWEB-06` | HỎI BA | `docs/ITL/02_BA/07_API_CONTRACT.md` §4i · `06_SCREEN_SPEC` | 2 tuyến do dev khai; màn ⛔ có mã `SCR-*` | `test_ba07_phu_het_tuyen` đòi có dòng | WO mở tuyến mới | khai v3.28 (tiền lệ v3.23) | `test_ba07_phu_het_tuyen` | CHỜ BA đăng ký mã màn + duyệt |
| 7 | `KQWEB-07` | GHI NHẬN | `day_ket_qua_agent.py` `checksum_skill` | checksum skill của vòng thật/tháng = lúc ĐẨY (ma trận lấy từ báo cáo) | mẫu: `(lúc đẩy)` 3/4 vòng | báo cáo `vong_that`/`thang` ⛔ ghi checksum | nhãn ` (lúc đẩy)` / ` (báo cáo)` trong chuỗi | — | ĐÃ NHÃN |
| 8 | `KQWEB-08` | GHI NHẬN | `tests/staging/mau_ket_qua_agent.py` | ảnh mẫu ma trận "USD THẬT" là số máy chủ GIẢ | 0.021548 | đường duy nhất sinh nhật ký có `nguon_usd` mà ⛔ mạng | ghi rõ ở BG + docstring mẫu | — | ĐÃ GHI |
| 9 | `KQWEB-09` | NÊN SỬA (đã sửa trước commit) | `test_11…::test_AC2_bao_cao_DO_HAI_CHIEU[ghi_THIEU_loi_goi]` | bản nháp mong ĐỎ `lời gọi · THÊM` nhưng kế hoạch THÊM = 0 (mọi lời đã có) ⇒ ĐỎ ở mục TRÙNG | chạy bài: tập ĐỎ ≠ mong | phép phá trên tập ⛔ có lời MỚI (Đ3) | dựng nhật ký MỚI trong bài ⇒ kế hoạch THÊM 3 | chính bài | ĐÃ SỬA |
| 10 | `KQWEB-10` | GHI NHẬN | `fls/web/tep/man_agent.js` | màn ⛔ nút (liên kết) ⇒ `kiem_thuyet_minh` ⛔ đòi dòng BA-13 | 35/35 nút | chủ ý: màn chỉ xem | — | — | BA quyết có thêm dòng BA-13 |
