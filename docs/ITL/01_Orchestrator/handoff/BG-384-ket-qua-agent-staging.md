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

## I · Vòng sửa sau R1 (KQ-385)

> `fls-dev` · 2026-11-30 · cụm PG **5437** · commit ① `f8e7572` *(code + bài + sàn)* · nền = `isp/KQWEB` ⊕ gộp lại nhánh làm việc `454a8e3` *(`3ef1270`; xung đột CHỈ hai tệp sàn ⇒ giữ CẢ HAI changelog, sàn = thu thập thật; tệp `tests/` khác trong gộp = **0**)*.
> R1 `KQ-385` = TRƯỢT *(0 CHẶN · 4 NÊN SỬA · 5 GHI NHẬN)*. Vòng này đóng **4/4 NÊN SỬA** *(R2 là CUỐI)*; GHI NHẬN: **3 đóng** *(R1-04 kéo theo R1-02 · R1-06 chú thích · R1-07 README)* + **2 vào backlog** *(R1-05 · R1-09)*.

### I.1 · Từng phát hiện — đổi gì · bằng chứng · đột biến ĐỎ
Mỗi bài canh dưới đây đã được chứng minh ĐỎ **trước khi tin** *(Đ5: phá nguồn, chạy `tests/staging/test_11_day_ket_qua_agent.py`, xem cắn, trả nguyên — sha256 trước = sau; mẫu phá khớp ≠ 1 lần ⇒ ĐỎ)*.

| Phát hiện | Đổi gì | Bằng chứng / bài | Đột biến ĐỎ |
|---|---|---|---|
| **R1-01** NÊN SỬA · vòng mồ côi nhân USD | `day_ket_qua_agent.bo_mo_coi_da_day`: tệp nhật ký mồ côi mà lời gọi ĐÃ ở kho dưới vòng **khác** ⇒ bỏ cả vòng lẫn lời; vòng mồ côi do CHÍNH tệp ấy đẩy trước đó vẫn là TRÙNG. Cổng mới `KẾ HOẠCH · vòng mồ côi THÊM mà 0 lời MỚI (nhân USD)` **mong 0** — đo độc lập với hàm bỏ *(kế hoạch tự nhất quán nên cổng vòng đầu vẫn ĐẠT — R1 đã chứng)* + dòng đếm `vòng CHỈ-nhật-ký BỎ …`. BÁO CÁO 7 → **8** mục chấm *(bài vòng đầu `len(b1)` 7 → 8 — Đ4)* | `test_R1_01_chay_lai_bao_cao_doi_thi_nhat_ky_cu_…` *(kho thật, 11.sh GIẢ: đẩy → đổi `nhat_ky.giay` của báo cáo → đẩy lại ⇒ vòng THÊM **1** · lời THÊM **0** · Σ `fls_agent_goi.usd` ⛔ đổi · vòng mồ côi `chi_so ? 'nhan'` ⛔ đổi; chạy lại lần nữa ⇒ 0)* · `…vong_mo_coi_CHINH_tep_do_day_truoc_van_la_TRUNG…` *(đối chứng: mồ côi đẩy từ trước ⇒ TRÙNG 4, bỏ 0)* · `…cong_mo_coi_DO_khi_viec_bo_hong…` *(Đ5: bỏ hàm hỏng ⇒ ĐÚNG mục ấy ĐỎ, `--kiem` ⇒ kho ⛔ đổi)* | **M-C1a** hàm không bỏ gì ⇒ 2 ĐỎ · **M-C1b** phép đo cứng 0 ⇒ 1 ĐỎ *(bài `cong_mo_coi`)* · **M-C1c** bỏ điều kiện `<>` ⇒ 3 ĐỎ |
| **R1-02** NÊN SỬA · email / số TK lọt kho | Tầng **GIÁ TRỊ** `_nhay` trong `kiem_khai`: MỌI chuỗi + MỌI khoá động khớp email hay `\d{9,}` *(đúng luật `quet_pii_repo`)* ⇒ TỪ CHỐI; SỐ ≥ **10⁸** *(= 9 chữ số)* · NaN · vô cực ⇒ TỪ CHỐI. Miễn trừ **chỉ**: giá trị HEX dưới khoá `van_tay*`/`checksum*` *(dãy ≥ 9 chữ số xuất hiện tự nhiên trong hex 64)* và `request_id` dạng `gen-1<9 chữ số>-` *(epoch OpenRouter)*. Lời TỪ CHỐI mang **tên đường khoá, ⛔ giá trị** *(cả khoá động/khoá lạ nhạy ⇒ `<ẩn>`)* | `test_R1_02_gia_tri_nhay_…` **17 ca** *(email ở `that.loi_api` · `_vi_sao` · `loi` · 3 mức sâu; số TK ở `request_id` · `agent`; khoá `*ma_o`/`*mo_hinh`/`*be` toàn chữ số; khoá lạ email; số 12 và **9** chữ số ở trường SỐ; NaN; vô cực; `van_tay` KHÔNG hex)* — mỗi ca: nền sạch **4 vòng · 7 lời · 5 tệp · 0 từ chối** *(Đ3)* → cài → đúng MỘT tệp từ chối đúng lý do · giá trị cài ⛔ có trong lời · `test_R1_02_doi_chung_DUONG_…` **5 đối chứng DƯƠNG** *(hex 64 có dãy 10 chữ số · checksum hex toàn số · `van_tay_yeu_cau` hex toàn số · `request_id` `gen-<epoch>-…` · số đếm 99.999.999 + USD 1234,5 ⇒ ⛔ chặn nhầm)* · `…bao_cao_THAT_da_commit_…` *(2 báo cáo THẬT đã commit — `REPORT_THANG.json` max số 7266 · `REPORT_GIA_THAT.json` max 557 — qua tầng giá trị, tập ≥ 2)* · `…day_that_gia_tri_nhay_exit_1_…` *(11.sh: tệp TỐT mới + tệp nhiễm ⇒ rc 1, kho +0, BÁO CÁO ⛔ có `123456789012`)* | **M-A1** tầng tắt ⇒ **14** ĐỎ · **M-A2** SỐ ≥ 10⁸ tắt ⇒ 2 · **M-A3** NaN/vô cực tắt ⇒ 2 · **M-A4** gỡ miễn trừ hex ⇒ 56 *(vân tay thật bị quét — chặn nhầm cả tệp mẫu)* · **M-A5** miễn trừ hex thành mù ⇒ 1 · **M-A6** gỡ miễn trừ `request_id` ⇒ 1 · **M-A7** quét khoá tắt ⇒ 4 |
| **R1-03** NÊN SỬA · màn tháng `ĐẠT` mà ⛔ nói đếm gì | `man_agent.js`: dòng `data-khoi="dat-la-gi"` **ngay dưới chip KẾT** của cả **3 loại** *(chép từ hàm chấm của công cụ: `vt.ket` · `fe.ket_ma_tran` · `t.dat_thang`)*: tháng = *"ĐẠT = MỌI tháng: agent chép đúng ô công cụ (Chuỗi — cửa A4) + AC-4 lọt 0 + 0 phải-để-người bị nối + mẫu số > 0. ⛔ NGHĨA là engine phủ ô người làm — xem Dòng KHỚP và Ô KHỚP (0/4 dòng · 2/28 ô vẫn có thể ĐẠT). ĐỎ = …"*; nhãn cột `Chuỗi` → `Chuỗi (A4)`; vòng `CHỈ NHẬT KÝ` ⛔ có dòng này | `test_R1_03_chip_DAT_canh_so_do_MUC_PHU_kem_cau_DAT_la_gi__moi_loai_vong` *(Chromium + cửa THẬT + kho mẫu-2: 3 loại có câu, nằm ngay sau khối đầu, nhãn cột đúng; CHỈ NHẬT KÝ ⛔ có)* | **M-E3a** bỏ câu ⇒ 1 · **M-E3b** nhãn cột cũ ⇒ 1 · **M-E3c** câu tháng mất `⛔ NGHĨA …` ⇒ 1 |
| **R1-08** NÊN SỬA · 11/12 đột biến sống sót | Bài canh cho **từng nhánh** *(bảng I.2)* — kho NHIỀU DẠNG thứ hai `kho_nhieu` + mẫu 2 *(5 vòng thời điểm khác nhau · tháng 3 dạng · vòng CHỈ NHẬT KÝ sạch · báo cáo khai ≠ kho · THẬT 0,6875 ≠ ƯỚC 0,34375, luỹ thừa 2 ⇒ cộng chính xác)* | **+19** bài `test_R1_08_*` *(R1-08 ×19 trong 47)* | **12/12** đột biến của R1 đều bị bắt *(N1–N10 · N12 mới; N11 giữ — **M-N11** 1 ĐỎ)* |
| **R1-04** GHI NHẬN · `NaN`/`1e999`/int4 nổ giữa lượt | Đóng **kéo theo R1-02** *(SỐ hữu hạn + < 10⁸ ⇒ `TỪ CHỐI` có tên, ⛔ chạm kho)*. Đo lại: `NaN`/`Infinity`/`123456789012` ⇒ TỪ CHỐI ở bước đọc, kho +0 | ca `NaN__`/`vo_cuc__`/`so_12_chu_so__`/`so_9_chu_so__` | M-A2 · M-A3 |
| **R1-06** GHI NHẬN · `noi_dung` trùng tên khoá cấm | Chú thích ở `KHAI_O_MA_TRAN`: *SỐ ĐẾM "ô nối ĐÚNG", ⛔ nội dung*; kiểu SỐ + ≥ 10⁸ ⇒ TỪ CHỐI giữ nó là số đếm | ca `so_12_chu_so__`, `so_9_chu_so__` | — *(chú thích)* |
| **R1-07** GHI NHẬN · 3 lượt song song ⇒ 1/3 BÁO CÁO ĐỎ giả | `tools/staging/README.md` bước 11: **⛔ chạy hai lượt đồng thời** *(kho vẫn đúng)* + "8 mục chấm" | — | — *(tài liệu)* |
| **R1-05** GHI NHẬN · PG ⛔ chặn NỘI DUNG | ⛔ đổi — **BACKLOG**: `CHECK` enum cần di trú `0029` + quyết BA/ĐT *(Dev đã khai ở `0028`: "tiền lệ `0027`")*. Nay ghi RÕ: **cổng bộ đẩy (hai tầng khoá + giá trị) là lớp NỘI DUNG DUY NHẤT**; lớp PG chỉ chống SỬA/XOÁ *(R1: 23/23 chặn)* | — | — |
| **R1-09** GHI NHẬN · khối `Theo agent`/`Theo skill` rỗng | ⛔ đổi — **BACKLOG**: gốc là `KQWEB-04` *(`NhatKyGoi` ⛔ mang agent/skill)*; ẩn khối chỉ che hiện tượng, sửa tận gốc ở công cụ ghi *(ngoài WO)* | — | — |

### I.2 · 12 đột biến của R1 ⇒ bài bắt *(đối chiếu `KQ-385` §7)*
| # | Đột biến *(R1)* | Bài canh mới | Đột biến của Dev | ĐỎ |
|---|---|---|---|---|
| N1 | danh sách `ORDER BY … ASC` | `test_R1_08_N1_danh_sach_MOI_truoc__…` *(5 vòng, `thoi_diem` giảm dần, khác nhau, đúng chuỗi loại/KẾT)* · `test_R1_08_kho_tien_…_thu_tu_API` | **M-D1** | 2 |
| N2 | hoán `THẬT`↔`ƯỚC` ở `_usd` | `test_R1_08_tong_tien_nhieu_thang_la_TONG_va_THAT_khac_UOC` *(`usd_that` 0,6875 ≠ `usd_uoc` 0,34375, cả bộ đẩy lẫn cột kho)* | **M-B2** | 2 |
| N3 | khoá động `*ma_o` nhận mọi chuỗi | `test_R1_08_khoa_DONG_la_…[ma_o·mo_hinh·be·agent·khoi·nguon]` *(khoá `Nguyen Van A` — chỉ MẪU chặn, tầng giá trị ⛔ thấy)* | **M-B3a** `*ma_o` · **M-B3b** cả 6 họ | 2 · 7 |
| N4 | trường SỐ nhận chuỗi | `test_R1_08_truong_SO_nhan_chuoi_thi_TU_CHOI` | **M-B4b** *(hẹp: nhận thêm chuỗi — đúng dạng R1 đo)* · **M-B4** *(xoá hẳn kiểm kiểu)* | **1** *(chỉ bài mới — 2 bài vòng đầu ⛔ thấy, như R1)* · 3 |
| N5 | vẫn GHI khi có tệp bị từ chối | `test_R1_08_tep_hong_cung_tep_tot_MOI_thi_kho_dung_yen` *(Đ3: `--kiem` tệp tốt MỚI ⇒ THÊM 1 trước; rồi + tệp hỏng ⇒ kho +0)* | **M-B5** | 2 |
| N6 | bỏ chip `khai ≠ kho` | `test_R1_08_N6_chip_vang_…` *("6 khai · 0 trong kho" = `chip warn`; khai = kho ⇒ ⛔ chip)* | **M-D6** | 1 |
| N7 | mẫu số 0 in `0/0` | `test_R1_08_N7_N10_thang_mau_so_0_…` *(`⛔ đo được (mẫu số 0)`, ⛔ `0/0` ở bảng)* | **M-D7** | 1 |
| N8 | `CHỈ NHẬT KÝ` tô xanh | `test_R1_08_N8_vong_CHI_NHAT_KY_la_chip_VANG_…` *(`chip warn`)* | **M-D8** | 1 |
| N9 | tổng USD nhiều tháng = tháng cuối | cùng bài N2 *(3 tháng ⇒ `so_goi` 6 · `usd_that` 0,6875 ⇒ tháng cuối chỉ 1 · 0,0625)* + `…che_do_GIA_…` | **M-B9** | 4 |
| N10 | chip `Chuỗi` luôn ĐẠT | bài N7 *(tháng `DỪNG: A3` ⇒ `⛔ DỪNG: A3` = `chip crit`)* | **M-D10** | 1 |
| N11 | bỏ nhóm `nguon_usd` *(R1: đã BẮT)* | bài vòng đầu `test_AC3_man…` *(4 bảng tổng)* | **M-N11** | 1 |
| N12 | `BAT_BUOC` rỗng | `test_R1_08_thieu_khoa_BAT_BUOC_…` ×4 *(ma trận thiếu `nhat_ky` — ⛔ có `KeyError` cứu; còn lại khẳng định ⛔ `KeyError` mù tên)* | **M-B12** | 4 |

**27 đột biến** *(M-A1…A7 · M-B2/3a/3b/4/4b/5/9/12 · M-C1a/b/c · M-D1/6/7/8/10 · M-E3a/b/c · M-N11 — 12 là bản R1 đo, 15 là của vòng sửa)*: **27/27 bị bắt** *(≥ 1 bài ĐỎ mỗi cái)*, bản trả nguyên *(sha256 trước = sau mỗi lượt)*; mẫu khớp ≠ 1 lần ⇒ ĐỎ.

### I.3 · Cổng *(cụm 5437)*
| Lệnh | Kết quả |
|---|---|
| `pytest tests/staging/test_11_day_ket_qua_agent.py` | **70 passed** *(23 cũ + 47 mới)* |
| `pytest --collect-only` | **5717** *(5670 + 47)* · `tests/web` **693** *(0 tệp `tests/web` đổi)* — sàn đặt = thu thập, bài ghim cùng commit |
| `pytest tests/test_dung_moi_truong_isp.py` | 60 passed |
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5437` *(MỘT lần, một mình; mã @ `f8e7572` — sau đó CHỈ đổi tài liệu)* | **`KẾT: ĐẠT`** — toàn bộ `12 failed, 5689 passed, 2 xfailed, 14 errors in 1997.47s` ⇒ `28 = 28 node id (XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5717 bài (mong ≥ 5717) · skipped 0 · deselected 0`; `tests/web` `3 failed, 690 passed` ⇒ `3 = 3 · chạy 693 (mong ≥ 693)`; 7 phép môi trường ĐẠT *(28/28 di trú · `pg_verify` 29 bảng 0 lệch · lint 11 kept · HD1 `chay 9845 / co 9967` · `fls_itl` = 0)*. Tập đỏ **28 = 28**: cùng tập R1 đo ở `KQ-385` §8 — vòng sửa ⛔ thêm, ⛔ bớt |
| `.venv/bin/lint-imports` · `kiem_tai_lieu.py` · `soi_bang_tuyen.py` · `quet_pii_repo.py` | `11 kept, 0 broken` · ✅ *(573 file)* · ✅ **51/51** tuyến · `[ĐẠT] 0 chỗ số TK cá nhân` |

### I.4 · Quyết định thiết kế · giả định CHƯA đo
- **Ngưỡng SỐ ≥ 10⁸** *(9 chữ số — cùng luật `\d{9,}` của chuỗi)*: số lớn nhất ở 2 báo cáo thật đã commit = **7266** *(tháng)* · **557** *(vòng thật)*; đủ chỗ cho tổng token một lượt thật. Nếu lần chạy thật vượt ⇒ TỪ CHỐI **có tên**, ⛔ ghi sai — chủ gửi dòng `⛔ TỪ CHỐI`, Dev nâng ngưỡng có chủ đích.
- **G-6 *(mới)*** — `request_id` thật của OpenRouter: tôi giả định `gen-<epoch 10 chữ số>-<ngẫu nhiên>` *(suy từ tài liệu nhà cung cấp)*. **Chưa đo ở repo**: `grep -E "gen-[0-9a-zA-Z]"` trong `tools/` · `fls/` · `docs/ITL/` *(`*.py`, `*.md`, ⛔ `tests/`)* = **2 dòng** — `openrouter_gia.py:87` *(`gen-gia-NNNN`, máy chủ GIẢ)* và chính dòng regex của bản sửa. Dạng thật khác *(vd. chứa dãy ≥ 9 chữ số khác)* ⇒ tệp bị TỪ CHỐI **có tên** `request_id` *(an toàn, ⛔ tệ hơn)*; đo bằng §D ② `--kiem` trên dữ liệu chủ.
- **Dư lượng R1-02**: số 10 chữ số bắt đầu `1` đặt sau tiền tố `gen-` ở `request_id` được miễn *(giả dạng epoch)* — chấp nhận, nêu ở đây; mọi trường/khoá khác ⛔ có miễn trừ.
- **Một bài vòng đầu đổi**: `test_AC2_day_mau…chay_lai_TRUNG…` `len(b1) == 7` → **8** *(thêm đúng một mục chấm của R1-01 — Đ4)*; ⛔ bài nào khác bị sửa.
- Bài mới ở **cùng tệp** `test_11_…` *(+ kho scratch thứ hai `fls_kqa_nhieu_<pid>`, dọn khi xong; cụm + vai dùng chung với `mt`)*; mẫu 2 sinh từ `mau` bằng sửa JSON *(⛔ đoán hình — mọi tệp qua CHÍNH `doc_tat_ca`)*.
- ⛔ chạy ở GCP: G-1…G-5 của §F giữ nguyên + **G-6**.

## J · Sửa tích hợp sau R2 (KQ-386)

> `fls-dev` · 2026-11-30 · cụm PG **5437** · commit code `bb29c86` · nền = `isp/KQWEB` @ `e882cde` *(R2)* ⊕ gộp lại nhánh làm việc @ `b37e9fd` *(mang `isp/THANG` sau vòng sửa R1 `KQ-377` + `isp/A204`; merge `0ecd102`; xung đột CHỈ hai tệp sàn ⇒ giữ CẢ HAI changelog, sàn = thu thập thật **5787** · web **693**)*.
> R2 cuối `KQ-386` = TRƯỢT *(1 CHẶN · 1 NÊN SỬA · 5 GHI NHẬN)*; chủ giới hạn 2 vòng ⇒ đây là sửa **tích hợp hẹp**, ⛔ vòng kiểm thứ ba — orchestrator kiểm bằng cổng đầy đủ trên cây gộp thật.

### J.1 · Từng phát hiện — đổi gì · bài · đột biến ĐỎ
| Phát hiện | Đổi gì | Bài | Đột biến ĐỎ *(phá nguồn, chạy `test_11_…`, xem cắn, trả nguyên — sha256 trước = sau; mẫu khớp ≠ 1 lần ⇒ ĐỎ)* |
|---|---|---|---|
| **R2-01** CHẶN · `KHAI_THANG` từ chối báo cáo tháng của THANG | `KHAI_THANG` + `ket_chep: {dat, so_thang}` · `do_phu_khong_phai_diem_agent` *(đúng 2 khoá R2 đo)* | `test_R2_01_KHAI_THANG_phu_MOI_khoa_cap1_cua_sinh_report_THAT__…`: dựng báo cáo bằng **`chay_thang_voi.sinh_report` THẬT** *(⛔ chép tay danh sách khoá)* trên các tháng của mẫu ⇒ khoá cấp 1 **BẰNG** `KHAI_THANG` hai chiều *(công cụ thêm khoá mà bộ đẩy ⛔ khai — HAY bộ đẩy khai khoá công cụ ⛔ còn)* + `kiem_khai` cả cây + khoá cấp THÁNG của mẫu **và** `REPORT_THANG.json` THẬT đã commit *(23 tháng)* ⊆ `KHAI_MOT_THANG` · `test_R2_01_ba_cong_cu_THAT_sinh_mau_qua_ban_khai_0_tu_choi_co_ten` *(mẫu sinh bằng CHÍNH 3 công cụ: 5 tệp, 0 từ chối — mẫu số 5)* | **M-R2a** gỡ `ket_chep` ⇒ **60** ĐỎ *(gồm bài trên)* · **M-R2b** gỡ `do_phu_…` ⇒ 60 · **M-R2c** *công cụ thêm khoá `khoa_moi_cua_cong_cu` ở `sinh_report` — mô phỏng "khoá kế tiếp"* ⇒ 59 *(bài trên ĐỎ có tên khoá thừa)* |
| **R2-01+** *(cùng gốc — R2 ⛔ thấy vì cây thử CŨ hơn ngọn nhánh làm việc)* | Đo lại trên cây gộp thật `b37e9fd`, duyệt TOÀN BỘ đầu ra của 3 công cụ + vòng thật **CÓ bể giữ riêng** *(mẫu `mau` ⛔ có bể)* bằng bộ duyệt khoá: còn **9 đường khoá** *(7 khoá cố định + 2 tên nhóm ca động)* bị từ chối ngoài 2 khoá tháng: ma trận `o.<mô hình>.<bể>`: `chan` · `chan_theo_luat{CHAN-…}` · `bo_dau_ra_mo_hinh`; vòng thật `tap_nho`: `co_hinh` · `theo_nhom` *(nhóm ca ĐỘNG: `chua_chot` · `l3` · …, bản khai cũ chỉ 2 khoá cố định)*; bể `gia.be.<bể>`: `chan{so_ca, theo_luat, bo_dau_ra_mo_hinh}` · `chan_so_ca` · `bo_dau_ra_mo_hinh` *(A204)*. Thêm `KHAI_CHAN` · khoá động `*luat` `^CHAN-[A-Z0-9-]{1,40}$` · `*nhom` `^[a-z0-9_]{1,30}$`. **Hệ quả cho chủ nếu bỏ sót**: vòng thật chạy VỚI bể giữ riêng *(`--be`)* ⇒ cả lượt ⛔ ghi ở bước ② | `test_R2_01_vong_that_CO_be_giu_rieng_qua_ban_khai__chan_co_hinh_nhom_ca_dong` *(dựng bể a+b bằng `dung_be_giu_rieng.dung_be/ghi_be`, `FLS_HELDOUT_NOI_DUNG` ⇒ `vong_that_voi.chay` GIẢ ⇒ `kiem_khai` cả cây; Đ3: bể có `a`,`b`, nhóm `chua_chot`/`l3`, `co_hinh` > 0)* · bài mẫu 3 công cụ ở trên *(ma trận `chan*`)* | **M-R2d** gỡ `co_hinh` ⇒ 59 *(gồm bài bể)* · **M-R2e** gỡ `chan` khỏi `KHAI_BE` ⇒ **1** *(chỉ bài bể)* · **M-R2i** `theo_nhom` về 2 khoá cố định ⇒ **1** *(chỉ bài bể)* · **M-R2f** gỡ `chan_theo_luat` ô ma trận ⇒ 58 |
| **R2-02** NÊN SỬA · SỐ TIỀN trên màn ⛔ có bài so CHỮ *(9/9 sống sót)* | ⛔ đổi mã *(R2: "mã đúng, lỗ ở bài")* | `test_R2_02_SO_TIEN_tren_man_khop_kho__danh_sach_khoi_dau_4_bang_tong_bang_loi_o_ma_tran_o_thang` *(kho nhiều dạng + Chromium + cửa THẬT)*: với **mỗi** vòng *(5)* so CHỮ trên màn ↔ số ở **kho thô** `fls_agent_goi` / báo cáo: ① danh sách `USD THẬT`/`USD ƯỚC` ② khối đầu ③ **4** bảng tổng *(lời · token vào · token ra · giây · USD theo mô hình/agent/skill/nguồn — cộng lại ở Python từ từng lời)* ④ bảng từng lời *(giây · USD · token vào/ra)* ⑤ ô ma trận *(số lời · USD)* ⑥ ô tháng *(lời · USD)*; GIẢ ⇒ `GIẢ — ⛔ tiền`. Đ3 *(mẫu số)*: 5 vòng · 10 lời; ≥ 1 vòng THẬT 0,6875 ≠ ƯỚC 0,34375 ≠ 0; ≥ 1 nhóm ≥ 2 lời KHÁC USD *(sum ≠ max)*; ≥ 1 nhóm ≥ 2 lời CÙNG USD *(count ≠ count distinct)*; token vào ≠ ra; giây ≠ USD | **Cả 9** của R2, mỗi cái ⇒ **đúng 1** bài ĐỎ *(bài trên)*: **Y22** khối đầu hoán THẬT↔ƯỚC · **Y41** danh sách hoán · **Y42** 4 bảng tổng hoán Giây↔USD · **Y43** bảng lời hoán Giây↔USD · **Y44** ô ma trận USD ← `giay` · **Y45** ô tháng USD ← `so_goi` · **Y23** `sum(usd)`→`max(usd)` · **Y46** `sum(token_vao)`→`sum(token_ra)` · **Y47** `count(*)`→`count(DISTINCT usd)` |
| **R2-06** GHI NHẬN · 2 dạng nổ traceback *(một dòng ⇒ làm)* | `ValueError` vào `except` đọc báo cáo *(`UnicodeDecodeError` ⊂ `ValueError`; nhánh nhật ký đã có)* | `test_R2_06_bao_cao_khong_UTF8_hay_so_khong_lo_la_TU_CHOI_co_ten_khong_traceback` ×2 *(không-UTF-8 · số nguyên 5000 chữ số; nền sạch 4 vòng · 7 lời trước phá)* | **M-R2g** bỏ `ValueError` ⇒ **2** ĐỎ |
| **R2-07** GHI NHẬN · chú thích sai | Sửa chú thích `RE_SO_DAI`: *"cùng TINH THẦN, ⛔ cùng MẪU"* — đo `grep -c '\\d{9' tools/quet_pii_repo.py` = **0** *(các mẫu ở đó gắn ngữ cảnh `\d{6,}`/`\d{8,16}`)*; cổng bộ đẩy RỘNG hơn; ⛔ bắt số có dấu phân cách. *(Nêu lại: câu "ĐÚNG luật `quet_pii_repo`" ở §I.1 hàng R1-02 SAI — chú thích đã đính chính)* | — *(chú thích)* | — |
| **R2-03 · R2-04 · R2-05** GHI NHẬN | ⛔ đổi — **BACKLOG** *(orchestrator: chỉ R2-01 · -02 · -06 nếu một dòng)* | — | — |

### J.2 · Cổng *(cụm 5437)*
| Lệnh | Kết quả |
|---|---|
| Trước vá, cây gộp `b37e9fd` | `pytest tests/staging/test_11_day_ket_qua_agent.py` ⇒ **ĐỎ** *(tái hiện `R2-01`: mẫu 3 công cụ bị từ chối — vòng thật `$.tap_nho: khoá LẠ co_hinh`, ma trận `…dung: khoá LẠ bo_dau_ra_mo_hinh`, tháng `khoá LẠ …`)* |
| `pytest tests/staging/test_11_day_ket_qua_agent.py` *(sau vá)* | **76 passed** *(70 + 6)* |
| `pytest --collect-only` | **5793** *(5787 gộp + 6)* · `tests/web` **693** — sàn đặt = thu thập, bài ghim cùng commit |
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5437` *(MỘT lần, một mình; mã @ `bb29c86` — sau đó CHỈ đổi tài liệu)* | **`KẾT: ĐẠT`** — toàn bộ `12 failed, 5765 passed, 2 xfailed, 14 errors in 2014.80s` ⇒ `28 = 28 node id (XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5793 bài (mong ≥ 5793) · skipped 0 · deselected 0`; `tests/web` `3 failed, 690 passed` ⇒ `3 = 3 · chạy 693 (mong ≥ 693)`; 7 phép môi trường ĐẠT. **Tập đỏ 28 = 28** *(R2 đo cây gộp thử CŨ: 83 = 28 + 55; nay 55 → 0, `test_11` 76/76)* |
| `.venv/bin/lint-imports` · `kiem_tai_lieu.py` · `soi_bang_tuyen.py` · `quet_pii_repo.py` | `11 kept, 0 broken` · ✅ *(581 file)* · ✅ **51/51** tuyến · `[ĐẠT] 0 chỗ số TK cá nhân` |

### J.3 · Giả định · còn mở
- **Bản khai khoá đuổi theo công cụ**: bài `R2-01` + bể giữ riêng chỉ phủ phần công cụ sinh được **offline**. Phần THẬT của vòng thật *(`that.*`)* dùng CHÍNH `chay_chuoi_tap`/`chay_be` như phần GIẢ nên cùng hình; hình chỉ-có-khi-chạy-thật *(vd. `loi_api`)* đã có khoá. Khoá mới của công cụ ở nhánh sau ⇒ bài `R2-01` ĐỎ có tên *(đo: M-R2c)*, ⛔ im lặng từ chối ở bước ② của chủ.
- Ngưỡng/giả định G-1…G-6 giữ nguyên *(⛔ GCP)*.
