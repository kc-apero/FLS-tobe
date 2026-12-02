# BG-424 — bàn giao `WO-423` · Lát 02/12 · Làn C · lô tệp gốc + API + màn `man_lo.js`

| | |
|---|---|
| **Thuộc** | `WO-423` (T2 · T3 · AX4 · AX6 · T4 · AX8 · AX9 · J3 · O3 — rút) |
| **Phát bởi** | `fls-dev` làn BE→FE · 2026-12-02 *(phiên con cloud của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`)* |
| **Nhận** | `fls-test` (R1 → `KQ-425`; R2 → `KQ-426`) |
| **Nhánh** | `claude/bold-galileo-zukpaf-isp/C0212` · nền NEN `f7716ce` + đã gộp `9dc345f` (K1 thêm phép `TRICH`) |
| **Kho thật** | `KHONG_CHAM` — cụm PG riêng cổng **5436**; tệp trong bài là chuỗi GIẢ (⛔ tiền thật · ⛔ tên người) |

**Một câu:** BE đủ — di trú `0030_lo` (3 bảng chỉ-thêm) + `fls.repo.lo_repo` (chữ ký ĐÚNG như orchestrator chốt) + **8 tuyến `/lo*`** + trần 8 MiB riêng ở cả cửa lẫn cổng IAP; màn đủ **sáu khối ①–⑥** (kể cả ⑤ tự làm mới) chạy được trên Chromium headless; AC-C1…C4 ĐẠT.

## A · Đã làm

| Tệp | Việc |
|---|---|
| `fls/db/migrations/0030_lo.sql` · `fls/db/schema.py` · `erd_policy.py` | `fls_lo` · `fls_lo_tep` (UNIQUE `lo_id,vai,sha256`) · `fls_lo_su_kien`; trigger `BEFORE UPDATE OR DELETE` + `BEFORE TRUNCATE` (`INV-I08`); `luc DEFAULT now()`; ⛔ `CHECK` (miền chặn ở `lo_repo`, tiền lệ `0027`) |
| `tools/staging/sql/02b_phan_quyen.sql` (2c''') · `02_di_tru_phan_quyen.sh` · `tests/staging/test_02_…` | `fls_ghi` INSERT+SELECT, thu UPDATE/DELETE; `fls_doc` SELECT (đã có). Thêm 3 bảng vào phép đo quyền + 3 bài phá |
| hiện vật | `erd_export --write` · `sync_erd_doc` · `sinh_ban_do_tang` · `--update-golden`; ghim số bảng 31→34, FK 27→29 ở `test_ban_do_tang/khau` |
| `fls/repo/lo_repo.py` *(MỚI)* | `tao_lo(conn, ky, *, actor)->int` · `them_tep(conn, lo_id, vai, ten, noi_dung, *, actor)->int` · `them_su_kien(conn, lo_id, loai, chi_tiet, *, actor)->int` · `doc_lo` (có `ban_de_xuat`) · `doc_tep(conn, tep_id, *, lo_id=None)` · `luu_ban_anh_xa(conn, ban, *, actor)->int` (= phiên bản) · `ban_da_duyet(conn)`; thêm `them_tep_ct` (trả dict cho cửa) · `ds_lo` · `tep_goc_cua_lo` · `ban_moi_nhat` · `kiem_ban` |
| `fls/repo/cau_hinh_repo.py` | `_soi_bang` nhận `IX.ANHXA:<sha256 hex 64>` (⛔ bảng mới — quyết chủ D6) |
| `fls/api/bang_tuyen.py` · `xu_ly.py` · `cua.py` · `bao.py` | 8 tuyến; `Tuyen.than_toi_da` + cổng `kiem_bang_tuyen` ⓖ; `YeuCau.goi_job`/`dung_may(goi_job=)`; `TepTai` (tuyến tải về trả byte nguyên); 11 mã lỗi CÓ TÊN; `KHOA_THEM += luat` |
| `tools/staging/app/cong_iap.py` | `than_toi_da_cho()`: 8 MiB CHỈ `POST /api/fls/v1/lo/<số>/tep`, còn lại 1 MiB; JWT/phiên vẫn kiểm TRƯỚC khi đọc thân |
| `tools/chay_cua.py` | `_tim_goi_job()`: nối `fls.agent.goi_job.goi_job` của làn D nếu có; chưa có ⇒ `None` ⇒ 503 có tên |
| `fls/web/tep/man_lo.js` *(MỚI)* · `goi_cua.js` · `index.html` · `ung_dung.js` · `phuc_vu.py` | màn 6 khối; `FLS.tai()` (tải byte có thẻ); 11 câu tiếng Việt; thẻ `⑧ Lô tệp gốc` |
| `docs/ITL/02_BA/07_API_CONTRACT.md` (v3.29) · `13_THUYET_MINH_MAN_HINH.md` §6c · `Ban-ve-TOBE-Man-Ghep-PM.html` | dev KHAI (tiền lệ `WO-383`), BA/PO duyệt khi gộp — buộc bởi `test_ba07_phu_het_tuyen` · `kiem_tai_lieu` · `kiem_thuyet_minh` |

## B · Tuyến (59 tuyến ở bảng; `soi_bang_tuyen` ✅ khớp SQL thật)

`GET /lo` · `POST /lo {ky}` 201 · `POST /lo/{id}/tep {ten, noi_dung_b64}` 201 (trần 8 MiB) · `GET /lo/{id}[?nhe=1]` · `POST /lo/{id}/de-xuat` 202 · `POST /lo/{id}/anh-xa/{van_tay}/duyet {ban}` 201 · `POST /lo/{id}/chay` 202 · `GET /lo/{id}/tep/{tep_id}` (`text/csv` · `text/markdown` + `Content-Disposition` + `nosniff`).
Mã lỗi: `FLS-LO-KHONG-CO` 404 · `-TEP-TRUNG` 409 · `-KHUON-LA` 404 · `-ANH-XA-DO` 409 (+`error.luat[]`) · `-CON-KHUON-MOI` 409 · `-KHONG-CAN-DE-XUAT` 409 · `-RONG` 409 · `-DANG-CHAY` 409 · `FLS-JOB-CHUA-CAU-HINH` 503 · `FLS-JOB-LOI` 502 · `FLS-NAP-CSV-CHUA-NOI` 503.

## C · AC

| AC | Kết | Bằng chứng |
|---|---|---|
| **C1** di trú áp được trên cụm sạch; UPDATE/DELETE/TRUNCATE lỗi; `pg_verify` khớp | ĐẠT | `tests/db/test_lo_chi_them_pg.py` (14 bài: 6 UPDATE/DELETE · 3 TRUNCATE kể cả CASCADE · UNIQUE · FK · NOT NULL · ghim miền); `pg_migrate` ⇒ `pg_verify: khop`; `tests/staging/test_02_…` **38 ✓** |
| **C2** mỗi tuyến ≥1 2xx + ≥1 lỗi có tên; 8 MiB+1 ⇒ 413; tuyến khác 64 KiB | ĐẠT | `tests/api/test_lo_tuyen_pg.py` **36 ✓**; 413 đo bằng socket thô (⛔ gửi thân); biên **đúng 8 MiB** ⇒ 201; `tests/staging/test_cong_iap_tai_tep.py` **4 ✓** (9 đường/phương thức khác vẫn 413 ở 1 MiB+1; JWT thiếu ⇒ 403 <1 s) |
| **C3** duyệt khi ĐỎ ⇒ 409 + luật; chạy khi còn `KHUON_MOI` ⇒ 409 | ĐẠT | `test_AC_C3_*` (+ đối chiếu ĐỘC LẬP ĐỎ cũng chặn; hai tệp cùng khuôn một ĐỎ ⇒ ĐỎ; `DO` cũng chặn `chay`; Job ⛔ bị gọi) |
| **C4** web headless: tải 2 tệp GIẢ → nhận diện → duyệt → chạy (Job giả) → thấy liên kết tải; luật ký hiệu xanh | ĐẠT | `tests/web/test_man_lo_pg.py` **8 ✓** (Job giả GHI KHO THẬT, `chay` bất đồng bộ 0,6 s ⇒ màn tự làm mới 150 ms thấy `XONG`; tải về đúng byte; ĐỎ ⇒ nút khoá + luật bằng chữ + 0 POST `/duyet`; ⛔ `actor` trong mọi thân POST); `man_lo.js` đã vào `THEO_LUAT` ở `test_luat_ky_hieu_man_hinh.py` ✓ |

## D · Đột biến chứng minh ĐỎ (Đ5) — phá nguồn, chạy, xem cắn, trả nguyên (`git checkout`)

| # | Phá | Bài ĐỎ |
|---|---|---|
| M1 | `cong_iap.than_toi_da_cho` luôn 1 MiB | `test_tuyen_tai_tep_nhan_than_tren_1MiB…` |
| M2 | `cua._doc_than` bỏ trần riêng | `test_than_dung_8MiB_duoc_nhan_tuyen_tai_tep` |
| M3 | `cua._doc_than` 8 MiB cho MỌI tuyến | `test_than_8MiB_cong_1_byte_413…` |
| M4 | `duyet` bỏ chặn đối chiếu ĐỎ | `test_AC_C3_duyet_khi_doi_chieu_DO…` |
| M5 | `chay` bỏ chặn tệp chưa nhận | `test_AC_C3_chay_khi_con_KHUON_MOI…` |
| M6 | màn: nút Duyệt ⛔ khoá khi ĐỎ | `test_AC_C4_duyet_KHOA_khi_doi_chieu_DO…` |
| M7 | `duyet` tin `trang_thai` từ thân client | `test_duyet_201_luu_DA_DUYET…` |

## E · Cổng (lệnh → kết)

| Lệnh | Kết |
|---|---|
| `python -m pytest` (toàn bộ, 34 phút, kho **rỗng**) | `13 failed, 6121 passed, 2 xfailed, 14 errors` — **xem F** |
| `lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/soi_bang_tuyen.py` | `✅ ban khai KHOP SQL that o ca 59 tuyen` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT … (605 file, 3443 bang, 1038 o ngay, 109 ma QD)` |
| `python tools/kiem_thuyet_minh.py` | `✅ CONG THUYET MINH DAT — 39/39 nut co mat trong CA 2 ban` |
| `python -m fls.db.pg_migrate` | `da ap 1 migration: [30]` · `pg_verify: khop` |
| `--duong-nen` | **CHƯA chạy** (orchestrator chạy khi gộp) |
| `kiem_so_song.py` · `khop_owner.py --kiem` | **⛔ đo được ở container này**: `kiem_so_song` gọi `.venv/Scripts/lint-imports.exe` (Windows) ⇒ `FileNotFoundError`; `khop_owner` ĐỎ vì kho rỗng (`C5 ⛔ KHONG DO DUOC — so RONG`) — ⛔ do bước này, chưa đối chiếu với nền |

## F · Tập đỏ của `pytest` toàn bộ (27 mục) — phân loại

- **1 do bước gộp, ⛔ sửa ở đây:** `test_dung_moi_truong_isp.py::test_S0_R3_02_hang_mau_so…` — sàn `MONG_PYTEST_TOAN_BO=6041 · WEB=699` ≠ thu thập thật **6150 · web 713** (⛔ động tới sàn — việc orchestrator khi gộp: đặt **6150 / 713** hoặc số đo lại sau gộp làn khác).
- **26 do kho dev RỖNG** (`fls_itl` = 0 dòng; bài đòi "SỐ THẬT" ≥ 1): `test_mui_thu_luoi.py` (11 ERROR) · `test_g_mod_3_phan_hoach_truong_pm.py` (3 ERROR) · 3×`*_SO_THAT_chi_doc_*` ở `tests/api` · 3×`tests/nghiem_thu/*SO_THAT*` · 3×`test_wo051_*so_that*` · 3×`tests/web/*SO_THAT*|AC5_KHU_HOI|AC11_chuoi`. Không bài nào chạm lô/`man_lo`/tuyến mới; CHƯA chạy riêng 26 bài ấy trên NEN không có làn C để so — **[Inference]** cùng đỏ ở NEN vì thông báo đều nói "kho không có dòng…".

## G · GIẢ ĐỊNH (mỗi mục: nếu sai, sửa ở đâu)

1. **Hàm làn A** gọi lười qua `xu_ly.NAP_CSV` / `importlib`: `fls.nap_csv.nhan_khuon.nhan` · `chuan_hoa.chuan_hoa` · `doi_chieu_tep.doi_chieu`; thiếu ⇒ 503 `FLS-NAP-CSV-CHUA-NOI`. Đối chiếu thử = **cả** `chuan_hoa().ket` **và** `doi_chieu().ket` đều `XANH`; kết khác `XANH|DO` ⇒ ĐỎ. `doi_chieu.sigma` hiện nguyên: dạng `{khoá: {goc, ri}}` (hoặc giá trị trần) — màn ⛔ tính.
2. **`goi_job(lo_id, buoc) -> str|None`** (`buoc ∈ de_xuat|chay`) do `fls.agent.goi_job.goi_job`; gọi **đồng bộ** trong luồng yêu cầu ⇒ phải trả nhanh (chỉ KÍCH Job). Cửa ghi sự kiện `CHO_DE_XUAT`/`CHO_CHAY` TRƯỚC khi gọi; Job nổ ⇒ ghi `LOI{buoc, luat:"FLS-JOB-LOI"}` + 502.
3. **Job `de_xuat` báo bản đề xuất** bằng sự kiện `DE_XUAT_XONG` mang `chi_tiet.van_tay_s:[…]` (hoặc `van_tay`/`van_tay_khuon`) + `luu_ban_anh_xa(ban có trang_thai=DE_XUAT)`. Màn ③ ⛔ cần sự kiện ấy (tra bản theo vân tay của tệp), chỉ `doc_lo.ban_de_xuat` cần.
4. **Job `chay`** ghi `CHAY` → tệp `vai=ra` (tên bắt đầu `ITL_ADJUST` · `NGUON` · `CCR` · `BAO_CAO`, màn xếp theo thứ tự ấy) → `XONG`; lỗi ⇒ `LOI{buoc, luat}`.
5. `luu_ban_anh_xa` đòi **đủ `KHOA_BAN` + `trang_thai`** (kể cả khoá `None`); thiếu ⇒ `LoLa`. Làn B xuất bản thiếu khoá ⇒ lỗi ở đây.
6. Duyệt: `trang_thai` do **máy chủ** đặt `DA_DUYET` (⛔ tin thân); phiên bản MỚI NHẤT quyết định (một `TU_CHOI` sau thu hồi); chưa có tuyến từ chối.
7. Tải tệp trùng nội dung (cùng lô, cùng vai) ⇒ **409 `FLS-LO-TEP-TRUNG`** (⛔ idempotent 200). Trần thân 8 MiB ⇒ tệp ≲ **6 MiB** (base64 ×4/3); màn chặn trước khi gửi.
8. `chay` khi trạng thái `CHO_CHAY|CHAY` ⇒ 409 `FLS-LO-DANG-CHAY`; **Job chết ⛔ báo LOI ⇒ lô kẹt `CHAY`** (⛔ có tuyến "huỷ").
9. Tải về: `Content-Type` theo đuôi `.csv`/`.md`, khác ⇒ `octet-stream`.

## H · Chỗ yếu (nói thẳng)

- Chưa chạy với hàm làn A/D THẬT — chỉ bản giả đúng chữ ký (`tests/nap_csv_gia.py`); tích hợp là việc gộp.
- `GET /lo/{id}` (đầy đủ) chạy `nhan` + `chuan_hoa` + `doi_chieu` trên **mọi** tệp gốc mỗi lần mở: tệp ~6 MiB × nhiều tệp có thể chậm; màn dùng `?nhe=1` khi tự làm mới. Chưa đo thời gian trên tệp thật.
- Nội dung tệp nằm `bytea` trong kho và qua RAM cửa (≤ 8 MiB/yêu cầu); ⛔ phân quyền theo vai (cùng tài khoản chung của Q1).
- Duyệt ⛔ có hộp xác nhận (chỉ một nút, theo quyết chủ D4); duyệt ⛔ huỷ được (chỉ-thêm).
- Màn ⛔ cho SỬA bản ánh xạ — chỉ duyệt/khoá. Ảnh màn: 4 ảnh toàn trang 1180 px (DSF 1) đều **> 300 KB** (311–458 KB) nên ⛔ commit — mô tả: ĐỎ (`lo_4`) hiện chip *"Đối chiếu ĐỎ"*, khung đỏ *"R-ANHXA-05 — Tổng Nợ sau chuẩn hoá khác tổng Nợ tính từ tệp gốc"*, nút **Duyệt ánh xạ này** mờ; ④ nút **Chạy lô** mờ kèm *"Còn 1/1 tệp chưa nhận được: do.csv"*. Luồng đủ (`lo_3`): ② hai *"Khuôn đã duyệt"* + một *"Đúng khuôn RI"*; ③ hai khối *"Đối chiếu XANH"* nút *"Đã duyệt"*; ⑤ chip *"Xong"* + 10 sự kiện; ⑥ bốn liên kết `Tải ITL_ADJUST_… · …NGUON · CCR_… · BAO_CAO_…`. Tạo lại: `LO_ANH_DIR=<thư mục> pytest tests/web/test_man_lo_pg.py`.

## I · Việc dở / bước kế

- **Dở: không.** Làm đủ BE + ①②③④⑤⑥.
- Gộp: ① đặt sàn `MONG_PYTEST_*` (6150/713 + phần các làn khác); ② nối `fls.agent.goi_job` (làn D) — `tools/chay_cua.py::_tim_goi_job` tự nhận khi module có; ③ chạy `--duong-nen`; ④ **sinh lại hiện vật nếu gộp làn đổi `schema.py`** (`erd_export` · `sync_erd_doc` · `sinh_ban_do_tang` · `--update-golden`) — số bảng 34 / FK 29 là của RIÊNG làn C trên NEN.
- `tools/staging/` cần chạy lại bước 02 (quyền) sau `pg_migrate` — `02b` đã thu UPDATE/DELETE cho 3 bảng lô.

---

## J · Vòng sửa sau R1 (`KQ-425` TRƯỢT P0 0 · P1 4 · P2 6 @ `20f132c`) — 02/12

Mỗi mục: bài ĐỎ trước → sửa → XANH → **đột biến** (phá nguồn, chạy, xem ĐỎ, trả nguyên) — 7/7 đột biến ĐỎ (kịch bản `scratchpad/mut.py`, ⛔ vào repo).

| Mã | Sửa | Bài | Đột biến ĐỎ |
|---|---|---|---|
| **R1-01** P1 | `_doi_chieu_thu` giữ `canh_bao` của A; `_anh_xa_cua_lo` + `duyet` gộp theo `(ma, cot)` cộng `so_o`; màn ③ khung `note warn` *"Ô số mơ hồ — kiểm lại trước khi duyệt: Cột Nợ: N ô dạng 1.234 đang được coi là nghìn"* TRÊN nút Duyệt, ⛔ khoá nút | `test_R1_01_*` (2 bài API: cộng 2 tệp; rỗng = `[]` ⛔ vắng khoá) + web `AC_C4` (đúng 1/2 khối có cảnh báo, nút ⛔ khoá) | M8 (API bỏ `canh_bao`) · M14 (màn bỏ khung) |
| **R1-02** P1 | `_goi_job` nhận `ChuaCauHinhJob` THEO TÊN LỚP ⇒ **503 `FLS-JOB-CHUA-CAU-HINH`**, `detail` = `str(e)` (tên biến); vẫn ghi `LOI{luat:FLS-JOB-CHUA-CAU-HINH}` (theo orchestrator — lô ⛔ kẹt `CHO_*`; sửa biến xong chạy lại được); lỗi khác giữ 502 | `test_R1_02_*` (2) | M12 |
| **R1-03** P1 | sigma phẳng: màn ghép `X_mong`↔`X_ri` (`no`·`co`·`tong`); bản giả trả ĐÚNG hình A; bài ghim hình giả ⊂ hình `_sigma` THẬT (hai nguồn, Đ2) | `test_R1_03_*` + web `AC_C4` (hai hàng `no`/`co`, ⛔ `no_mong` lẻ) | *(sửa từ `c8439d3`; đột biến hình ở bài ghim)* |
| **R1-04** P1 | `HAN_JOB_PHUT = 30` (`13_job_lo.sh --task-timeout=1800s`, đọc ở `D0212`); `GET` trả `qua_han`·`tuoi_phut`·`han_phut`; `de-xuat`/`chay` khi sự kiện cuối `CHO_*`/`CHAY` > hạn ⇒ ghi `LOI{buoc, luat:QUA_HAN, tuoi_phut}` rồi kích lại; chưa hạn ⇒ vẫn 409; `XONG` cũ ⛔ bị coi quá hạn. Màn: *"Quá hạn — bấm lại … N phút"*, nút Chạy/Đề xuất MỞ, **DỪNG tự làm mới** | `test_R1_04_*` (3, đồng hồ giả `xu_ly._bay_gio`: 29' ⇒ 409, 31' ⇒ ghi LOI+202) + web `R1_04` (0 yêu cầu `?nhe=1` trong 900 ms) | M13 · M11 |
| R1-06 P2 | bài tải về: khẳng định DƯƠNG (`filename` ASCII `[A-Za-z0-9._-]+`; `filename*` giải mã = `a"b;c ñ.csv`) | `test_tai_ve_ten_tep_doc_hai_khong_chen_header` | M10 (tên thô) — trước sửa **sống sót**, nay ĐỎ |
| R1-07 P2 | `ma_job` = đoạn sau `/executions/` (dict D ⇒ khoá `execution`); số/lạ ⇒ `None`; ⛔ `projects/…` | `test_R1_07_*` | M9 |
| R1-10 P2 | lời hướng dẫn: *"Bấm Đề xuất ánh xạ để máy soạn lại, hoặc tải tệp đúng hơn."* (`goi_cua.js` + tooltip nút) | — (chữ) | — |
| ngoài R1 | `lo_repo.kiem_ban`: `ho` nhận `p100`; `quy_tac_dau=None` hợp lệ cho họ ⛔ có cặp Nợ/Có (`p100`·`fps`·`plt`) — **bank/h1000 mà `None` vẫn 400** (orchestrator) | `test_ban_THAT_*` · `test_ho_co_PS_No_Co_*` | — |

**Backlog P2 (không làm lượt này, theo orchestrator):** `R1-05` (cổng IAP kiểm phiên FLS trước khi đọc thân) · `R1-08` (khoá tư vấn giữa kiểm-trạng-thái và ghi `CHO_*`) · `R1-09` (`chay` chặn khi đối chiếu ĐỎ của khuôn `DA_DUYET` trên tệp lô này). **P2 mới (orchestrator):** bỏ lần gọi `doi_chieu` thứ hai ở cửa (`chuan_hoa` thật đã gọi nó bên trong).
**Cổng sau sửa:** `tests/api` + `tests/web` + `tests/repo/test_lo_repo_pg.py` + `tests/db` + `test_cong_iap_tai_tep` + `test_ban_do_*` — số cuối ở tin nhắn; `lint-imports` 11 kept · `soi_bang_tuyen` 59 khớp · `kiem_tai_lieu` ✅ · `kiem_thuyet_minh` 39/39 ✅. *(⛔ sót: bẫy `|` trần trong ô bảng ở `07_API_CONTRACT.md` — cổng `K3` bắt, đã thoát.)*
**Đo hàm A/B THẬT** *(02/12, `BG` nhắn orchestrator)*: ba chữ ký khớp; hai chênh lệch (`ho=p100`/`quy_tac_dau=None`, sigma phẳng) đã sửa như trên.
