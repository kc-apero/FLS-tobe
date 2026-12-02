# BG-459 — bàn giao `WO-449` · làn 4A4 · Agent 4 (Auditor 2 vòng) + chuỗi chạy `chay_4a` + staging khoá băm

| | |
|---|---|
| **Thuộc** | `WO-449` làn 4A4 (A4-01 … A4-15) |
| **Phát bởi** | phiên con 4A4 của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` (Sonnet 5.5 · effort high) |
| **Nhận** | `fls-test` (R1 → `KQ-460`; R2 → `KQ-461`) |
| **Nhánh** | `isp/4A4` → `claude/bold-galileo-zukpaf-isp/4A4` · nền `b695176`, ĐÃ gộp `claude/bold-galileo-zukpaf` @ `f53e58f` (hợp đồng c13c841 · 9c068f7 · 5a7bd0d · b0fad1f · 434ded6 · f53e58f) |
| **Kho thật · GCP thật · SA** | `KHONG_CHAM` — 0 lệnh `gcloud` thật · 0 lần đọc SA · cụm PG riêng cổng **5437** |
| **Hạn bàn giao** | 16:00 UTC 02/12 — bàn giao ~10:15 UTC |
| **Trạng thái** | **XONG** việc 1 · 2 · 3 · 4 của §5 (có GIẢ ĐỊNH §F + việc dở §H) |

**Một câu:** `fls.agent.a4_soat.soat` soát A4-01…A4-15 bằng mã (hai vòng V1/V2, mô hình KHÁC A1–A3 chỉ đề xuất; MÃ tự áp `GO_GHEP` + `DUA_HANG_CHO`,
`DOI_NHAN` ⇒ người, ⛔ vòng 3), xuất `ITL_ADJUST` (46 cột) · CCR theo `Mã TK` · HD1 · BAT_THUONG · BAO_CAO; `tools/chay_4a.py` gọi A2 → A3 → A4 và ghi
`hop_dong_4a.TEP_RA`; `chay_lo_goc` đi đường 4A mặc định (đường cũ sau `--duong-cu`); staging có khoá băm D4 (`in_khoa_bam.py` + `14_khoa_bam_4a.sh` + `lo_job.sh`).

## A · Việc đã làm

| Việc (WO §5) | Kết | Bằng chứng |
|---|---|---|
| 1 · `a4_soat.soat` A4-01…10 · 13…15 bằng mã | **XONG** | `test_a4_soat.py` 105 bài; mỗi phép có bài ĐỎ (dữ liệu hỏng đúng 1 chỗ) + bài XANH (mẫu số in cạnh, Đ3) |
| 1 · V1/V2 (A4-11) mô hình KHÁC; tự áp gỡ ghép + đưa hàng chờ; đổi nhãn ⇒ người; ⛔ vòng 3 | **XONG** | `LoiA4` nếu `mo_hinh_a4 ∈ mo_hinh_lam`; `chay_4a.chon_mo_hinh_a4` kiểm bằng CHÍNH `chuoi.kiem_a4_khac_mo_hinh`; `dem["vong_toi_da"]==2` |
| 1 · HD1 (A4-12) trên ảnh `…song_20261123.json` nối `khoa_ghep` | **XONG** | `doc_dap_an_hd1` (chỉ kỳ cần) + `phep_a4_12`; ô "khác AS-IS có tên" tách riêng, ⛔ tính trượt; đáp án ⛔ vào mô hình (bài `test_A4_12_hd1_khong_vao_mo_hinh`) |
| 2 · `tools/chay_4a.py` + nối `chay_lo_goc --buoc chay` | **XONG** | `test_chay_4a.py` 41 · `test_chay_lo_goc_4a.py` 18; đường cũ còn (`--duong-cu` · `FLS_DUONG_CU=1`) |
| 3 · ITL_ADJUST A–R + 7 khối × Cls/Manual/MID/Final · CCR · BAO_CAO | **XONG** | 46 cột = 18 + 28; nguồn ô cùng lưới (`itl_adjust_nguon`); CCR Treasury · EBA · DIF = `chưa đo được` (D8) |
| 4 · khối lệnh staging cho CHỦ | **XONG** (⛔ chạy GCP thật) | `docs/ITL/01_Orchestrator/handoff/LAT-0212-4a-staging.md` · `tools/staging/14_khoa_bam_4a.sh` · `tools/in_khoa_bam.py` · `lo_job.sh`; `test_14_khoa_bam_4a.py` 34 bài |

## B · Tệp

| Tệp | Việc |
|---|---|
| `fls/agent/a4_soat.py` *(mới)* | `soat` · `cot_l1` · hằng khuôn (`COT_ITL` 46 · `CCR_*` · `COT_BAT_THUONG`) · `LoiA4`; ⛔ import `fls.db/repo/api/web` |
| `tools/chay_4a.py` *(mới)* | CLI `--thu-muc --ky --ra --mapping-master [--luat --tham-chieu --lich-su --doi-chieu --dap-an-hd1 --that --mo-hinh --tran-usd]`; hai cửa sổ cách ly `CanhDoc`; nhận họ theo TẬP CỘT RI; tính LẠI phía RI của A4-01 từ CSV |
| `tools/chay_lo_goc.py` | đường 4A mặc định; `nap_cau_hinh_4a` (Mapping Master · IX.VEN · `fls_mapping_master` K/L từ KHO) · `nap_luat_4a` · `gop_doi_chieu` · cờ `--duong-cu` |
| `tools/in_khoa_bam.py` *(mới)* | `--kiem` in dấu kiểm chéo · `--in-khoa` CHỈ khi `FLS_KT_CHO_TRA=1` |
| `tools/staging/14_khoa_bam_4a.sh` *(mới)* | secret `fls-staging-khoa-bam` (STDIN, `read -s`) · `secretAccessor` mức BÍ MẬT · Job mang TÊN bí mật · BÁO CÁO 6 mục |
| `tools/staging/app/lo_job.sh` | đọc khoá băm CHỈ khi Job có `FLS_4A_KHOA_BAM_BI_MAT` + bước `chay`; mặc định hành vi cũ nguyên |
| `docs/ITL/01_Orchestrator/handoff/LAT-0212-4a-staging.md` *(mới)* | khối lệnh CHỦ (0→6) + bảng `LOI(chay)` thường gặp |
| `tests/agent/{a4_gia,test_a4_soat,test_chay_4a,test_chay_lo_goc_4a}.py` · `tests/staging/test_14_khoa_bam_4a.py` *(mới)* | 198 bài |
| `tests/agent/{test_chay_lo_goc,test_chay_lo_goc_pg,chay_lo_goc_gia}.py` | thêm fixture/dòng đặt `DUONG_MAC_DINH = "cu"` — các bài WO-427 canh ĐƯỜNG CŨ (⛔ đổi nội dung bài nào) |

## C · Bài (số mới · ĐỎ trước)

| Tệp bài | Số | ĐỎ trước |
|---|---|---|
| `tests/agent/test_a4_soat.py` | 105 | `ImportError: cannot import name 'a4_soat'` trước khi có mã; sau đó 2 bài ĐỎ thật ở lượt xanh đầu (`A4-09` thiếu danh mục · `A4-12` mẫu số 0) ⇒ sửa mã/bài |
| `tests/agent/test_chay_4a.py` | 41 | viết sau mã; lượt đầu xanh ⇒ chứng minh ĐỎ bằng đột biến (§D) |
| `tests/agent/test_chay_lo_goc_4a.py` | 18 | lượt đầu ĐỎ 2 bài (thiếu `FLS_4A_THAM_CHIEU` ⇒ A4-09/15 `chưa đo được` — ĐÚNG; p100 một dòng rỗng) ⇒ sửa bài |
| `tests/staging/test_14_khoa_bam_4a.py` | 34 | lượt đầu ĐỎ 1 bài (đếm mục BÁO CÁO) ⇒ sửa bản khai |
| Tổng mới | **198** (105 + 41 + 18 + 34) | |

## D · Đột biến chứng minh ĐỎ — 62/62 bị bài cắn (phá nguồn, chạy, xem, trả nguyên)

Vòng đầu (trước khi gộp hợp đồng mới): 5/47 SỐNG (A4-01 ba vế · số Σ dòng · `chua_do` mô hình lỗi · Số CT chuẩn hoá lọt kiểm riêng tư · một đột biến vô nghĩa) ⇒ bổ bài
(`..._chi_lech_SO_DONG…` · `..._chi_lech_SIGMA_CO…` · `..._builder_sai…` · quét `TEST` thay `TEST-1`) và thay đột biến vô nghĩa; chạy lại 48/48 ĐỎ. Sau gộp hợp đồng chữ-cái: thêm 7 đột biến (HD1 đọc bản V1 · `A4_DUA_HANG_CHO` ghi sai · A4-08 bỏ vế PM · bỏ nhãn `A2-08_PLT_N` · bỏ nhãn `A4-14_LUONG_HAI_LAN` · L1 nhận cả khoá tên · ảnh cấu hình đè/không dùng) ⇒ 55/55 ĐỎ; hai đột biến (prompt/BAO_CAO chứa Diễn giải) lúc đầu SỐNG vì viết theo khoá TÊN — sửa sang chữ `C` rồi ĐỎ. Lỗi thật bắt được: HD1 từng tính trên bản V1 thay vì bản đã xuất (đã sửa + bài).

| Nhóm | Đột biến (đều có bài ĐỎ) |
|---|---|
| A4-01 | bỏ so số dòng L1↔RI · bỏ so Σ Có L1↔RI · bỏ so nhóm L1↔ITL (đọc lại lưới) · không chặn xuất |
| A4-02…06 | ngưỡng OP-03 · đảo `AK=FALSE` · bỏ điều kiện Classifying (A4-04) · nguồn ô A4-05 bỏ/đủ · bỏ so mã PM |
| A4-07/08/10/13 | đảo dấu ròng CCR · Treasury ghi `0` · dung sai PLT 1e-6→1e-3 · dung sai H1000 0 / 1e6 · bỏ so vendor PLT |
| A4-12 | so ngược · tính ô "khác AS-IS" vào trượt |
| A4-11 | tự áp `DOI_NHAN` (đổi `hop_dong_4a`, trả nguyên) · bỏ V2 · prompt chứa Diễn giải · bỏ luật hai mô hình · mặc định `GO_GHEP`→`DUA_HANG_CHO` · nhận phép mô hình không hợp lệ · bỏ `chua_do` khi mô hình lỗi · BAO_CAO chứa Diễn giải · BAT_THUONG chứa Số CT |
| `chay_4a` | bỏ báo vi phạm cửa sổ ① · đáp án vào cửa sổ ① · A4 cùng mô hình A3 · RI theo A1 khai (⛔ tính lại) · không bỏ cột email · `Sổ` lạ không đỏ · ghi 0644 |
| `chay_lo_goc` | mặc định đường cũ · thiếu Mapping Master không đỏ · gộp doi_chieu không cộng · `hd_can_phan_bo` mọi HD |
| staging | `lo_job` bỏ kiểm hex / đọc khoá cả bước `de_xuat` · `in_khoa` bỏ chốt `FLS_KT_CHO_TRA` / đổi công thức / `--kiem` in khoá · `14` khoá qua argv / bỏ kiểm độ dài / IAM mức project / Job mang khoá giá trị |

## E · Cổng (lệnh + dòng KẾT nguyên văn)

Cổng cục bộ (cụm PG cổng 5437). Lệnh · dòng KẾT nguyên văn:

```
python -m pytest tests/agent/test_a4_soat.py tests/agent/test_chay_4a.py tests/agent/test_chay_lo_goc_4a.py tests/agent/test_chay_lo_goc.py \
  tests/agent/test_skill_tang.py tests/canon/test_o_loi.py tests/staging/test_14_khoa_bam_4a.py tests/staging/test_13_job_lo.py   → 308 passed in 44.97s   (sau vòng sửa R1; 9 tệp)
.venv/bin/lint-imports                        → Contracts: 11 kept, 0 broken.
python tools/soi_bang_tuyen.py                → ✅ ban khai KHOP SQL that o ca 59 tuyen
python docs/ITL/_tools/kiem_tai_lieu.py       → ✅ cong tai lieu DAT — va no da do duoc that (633 file, 3572 bang, 1038 o ngay, 109 ma QD), khong chi 'khong thay loi'
python tools/kiem_thuyet_minh.py              → ✅ CONG THUYET MINH DAT — 39/39 nut co mat trong CA 2 ban
```

**`--duong-nen` MỘT lần** (`bash tools/dung_moi_truong_isp.sh --cong 5437 --duong-nen`, cây @ `45bf5f1`, 41 phút): `KẾT: ĐỎ — 1 phép kiểm khác mong hoặc ⛔ đo được`:
`6666 passed · 16 failed · 14 errors · 5 skipped` · tập đỏ đo 32 (XFAIL 2) so với 28 của `duong_nen_bai_do.txt` ⇒ **THÊM 4 · bớt 0**; tests/web: `3 = 3` `[ĐẠT]`. Bốn bài THÊM, nguyên nhân đã đo:

| Bài THÊM | Nguyên nhân | Xử lý |
|---|---|---|
| `tests/canon/test_o_loi.py::test_CHI_MOT_BAN_KHAI_trong_ca_he` | **DO LÀN NÀY**: `a4_soat.py` viết lại luật ô lỗi `startswith("#")` | **ĐÃ SỬA** (dùng `fls.canon.o_loi.la_o_loi`) + bài `test_o_L1_la_o_loi_N_A_…`; chạy lại XANH |
| `tests/test_dung_moi_truong_isp.py::test_S0_R3_02_hang_mau_so_bang_so_bai_THU_THAP` | sàn `MONG_PYTEST_TOAN_BO = 6528` ≠ thu thập 6703 (làn này thêm 176 bài; gộp 4 làn còn thêm) | **⛔ sửa sàn** (luật WO §6) — orchestrator nâng `MONG_PYTEST_TOAN_BO` khi gộp (`isp-gop-buoc`) |
| `tests/staging/test_03_dung_app.py::test_gia_bo_build_CU_tu_choi_RUN_mount_dung_chu_docker` · `::test_gia_gcloudignore_khop_so_do_THAT_GCP_398_ra_292_va_thieu_Dockerfile` | `git archive c4a0f39 …` exit 128: sha `c4a0f39` ⛔ có trong bản clone này (`git rev-parse --is-shallow-repository` = `true`; `git cat-file -t c4a0f39` = fatal) | **Môi trường (clone nông), ⛔ do làn này**; ở clone đủ lịch sử dự kiến xanh — chưa kiểm được ở đây |

Đường nền CHƯA chạy lại sau sửa `test_o_loi` + gộp `f53e58f` (≈ 41 phút/lượt); chỉ chạy lại bài của làn + 4 tệp liên quan (xanh, dòng đầu).


## F · GIẢ ĐỊNH (đã `send_message` orchestrator lúc bắt đầu; lệch ⇒ báo, ⛔ chặn)

1. ~~Khoá L1 theo tên~~ → **orchestrator SỬA (c13c841): khoá CHỮ CÁI canon `A…AL`** (`a4_soat.cot_l1` chỉ nhận chữ; ⛔ đọc khoá tên). Khối → chữ: `hop_dong_4a.COT_KHOI_L1` (một chỗ). Thiếu cột `AK` ở MỌI dòng ⇒ A4-03 `chưa đo được` ⇒ ĐỎ. Đã thử tích hợp với A2 THẬT @ `b6aa5d6` (tạm, ⛔ commit): `dung_itl_raw` ⇒ `soat` chạy, `ket` ĐẠT, 9 khoá, L1 41 khoá chữ cái.
2. **`doi_chieu_a1`** = `{họ: doi_chieu của chuan_hoa}`; khoá `theo_nhom` = `hop_dong_4a.KHOA_DOI_CHIEU_THEO_NHOM` (orchestrator DUYỆT); `chay_4a` TÍNH LẠI phía RI từ CSV (số dòng · Σ · `theo_nhom` theo `Tài khoản|tiền tệ|ngày`) và lấy phía gốc từ `--doi-chieu`
   (`chay_lo_goc` gộp `kq.doi_chieu` theo họ). Tệp RI_KHOP ⛔ qua `chuan_hoa` ⇒ gốc := RI và BAO_CAO GHI "gốc = RI (tự tính)". `dong_bo` · `ngoai_ky` là `{so, no, co}`.
3. **A4-08** đọc `kq_a2["plt_phan_bo"]` với `COT_PLT_PHAN_BO` (orchestrator DUYỆT); rỗng mà lô có hàng PLT ⇒ ĐỎ `chưa đo được`; PE/PM khai ⛔ nhất quán trong một vendor-tháng ⇒ ĐỎ.
4. `DUA_HANG_CHO` ⇒ `ly_do = A4_DUA_HANG_CHO` (orchestrator thêm); `GO_GHEP` ⇒ `A4_GO_GHEP`; dòng còn lỗi sau V2 ⇒ `CHO_NGUOI`.
5. **A4-05**: ĐỎ khi Final = mặc định cũ VÀ nguồn ô ∈ {RULE, MODEL, NGUOI}; nguồn RI/ENGINE/H1000/PLT (PM line thật mang đúng chuỗi, vd `Thanh toán (Regular)`) chỉ ĐẾM (`a4_05_mac_dinh_tu_nguon_that`).
6. Ô "khác AS-IS có tên": mã ∈ `hop_dong_4a.MA_KHAC_AS_IS` (nhãn lạ ⇒ ĐỎ); A4 nhận `kq_a2["khac_as_is"]` + TỰ gắn `A2-07_H1000` / `A2-08_PLT_N` (ô có nguồn H1000/PLT), `A2-03_B_NHIEU_HD` (hàng chờ `B_NHIEU_HD`) và `A4-14_LUONG_HAI_LAN` (dòng H1000 nạp lặp).
7. **A4-09/A4-15** danh mục (orchestrator SỬA): mặc định đọc ảnh cấu hình ĐÃ CÓ trong repo `tests/fixture/cau_hinh/{ix_ven,cdt_correct,mapping_master_cfg}.json` (91 vendor · 7 CDT1 · HD cần phân bổ + Method; đọc TRƯỚC hai cửa sổ cách ly); `--tham-chieu` đè; chế độ kho dựng từ kho (`doc_ven` + `fls_mapping_master`). Thiếu cả hai ⇒ ĐỎ `chưa đo được`. Ảnh Docker cần `tests/fixture/cau_hinh/`.
8. **A4-10** tiền = `PS Nợ + PS Có` cả hai phía (cùng phép `pm_join`); dung sai VND 1.000, ngoại tệ 0.
9. `--mo-hinh sonnet|opus` chọn mô hình A2/A3; **A4 = mô hình KHÁC** (sonnet ⇒ opus · opus ⇒ sonnet), kiểm bằng `chuoi.kiem_a4_khac_mo_hinh`. Trần USD là MỘT trần cho cả lượt (`--tran-usd`, mặc định 1,50).
   Nhà cung cấp A3 dựng với `thay_cho` = mã nội bộ của mô hình làm (giả định A3 gửi `model` = mã đó).
10. `luat_repo.doc_luat(cn, *, trang_thai)` (chữ ký làn 4A3 chưa gộp): A3 nhận rule `DA_DUYET` + `DE_XUAT`, ⛔ `TU_CHOI`. Lệch chữ ký ⇒ `LoiLo CAU_HINH_4A` có tên; `luat_repo` chưa gộp ⇒ A3 chạy KHÔNG rule.
11. Mặc định `chay_lo_goc` = đường 4A (đọc WO "gọi nó thay chay_ri_thang"); đường cũ giữ đủ sau cờ — các bài WO-427 chạy với `DUONG_MAC_DINH = "cu"`.
12. Mapping Master `{Source: LE}` lấy từ `IX.ORG.tk_le` của kho (`cau_hinh_repo.doc_org`) — A2-06 nói `Mapping Master!A:B`; giả định `tk_le` chính là cặp ấy (`fls/cau_hinh/to_chuc.py`).
13. `R-A2-PM-H1000-LECH` (434ded6): HD/CDT1 của dòng bank (từ PM) ≠ nhãn H1000 cùng Số CT ⇒ A4 LIỆT KÊ (mã `A4-10`, chi tiết ghi tên luật; cờ — PM thắng, ⛔ sửa).
14. ITL_ADJUST bỏ cột `MƯỢN` (đường mới ⛔ có mượn). MID = giá trị A3 ghi (`ghi_final`) hoặc theo công thức `DD-I06`; Final = công thức `V` (Classifying ưu tiên — `INV-I16`).

## G · Chỗ yếu

1. A2/A3 CHƯA gộp: `chay_4a` chạy với A2/A3 GIẢ đúng chữ ký ở bài; hợp đồng dòng L1 (F.1) là điểm lệch dễ nhất khi gộp.
2. A4-01 theo nhóm ở tầng RI chỉ chạy khi có RI (luôn có — tính lại từ CSV); tầng GỐC theo nhóm ⛔ có (A1 chưa khai `theo_nhom` ở gốc) ⇒ chỉ so tổng ở gốc↔RI.
3. `lich_su` (Manual input của người) CHƯA nối kho ở chế độ Job ⇒ Job luôn `lich_su = []` ⇒ A4-04 chỉ chạy được ở chế độ thư mục (`--lich-su`).
4. A4-14 chỉ cờ theo (Loại sổ, Kỳ lương) — ⛔ gắn được `khoa_ghep` ⇒ ô HD1 của các dòng ấy chưa mang nhãn "khác AS-IS" riêng (chỉ nhãn `A2-07` qua `l1_nguon`).
5. A4-13 kiểm vendor · tháng; **tiền** chỉ kiểm khi hàng PLT mang `PM Amount` — hiện ⛔.
6. Chi phí/thời gian THẬT của A4 (Opus 5.5 khi `--mo-hinh sonnet`) chưa đo — ⛔ chạy `--that`.
7. Khối lệnh staging ⛔ chạy GCP thật; script 14 mới thử bằng gcloud GIẢ.

## H · Việc dở · bước kế

0. Chạy lại `--duong-nen` ở clone ĐỦ lịch sử sau gộp 4 làn; orchestrator nâng `MONG_PYTEST_TOAN_BO`.
1. Gộp 4 làn rồi chạy `chay_4a` THẬT trên tháng 9 (mong `HD1` ≥ ngưỡng chủ đặt; BAO_CAO mục 4).
2. 4A1 xuất `theo_nhom` ở `doi_chieu`; A4 chưa đọc `kq_a2["pm"]` (A4-02 dùng L1 — đủ).
3. Nối `lich_su` từ kho (bản ghi Manual của người) vào `chay_kho`.
4. Chủ chạy khối `LAT-0212-4a-staging.md` (bước 4 tính khoá + 14).

## I · Vòng sửa sau R1 (`KQ-460` TRƯỢT P0 0 · P1 3 · P2 9 @ `4916dea`)

Mỗi sửa: bài ĐỎ trước (8 bài mới ĐỎ ở lượt đầu: R1-01 ×2 · R1-02/03 ×6), rồi sửa mã, rồi XANH. Hợp đồng `f53e58f`, ⛔ đổi.

| Mã R1 | Đã làm | Tệp:dòng | Bài (ĐỎ trước) | Đột biến ĐỎ |
|---|---|---|---|---|
| **R1-01** (P1) | vắng `sigma.no_mong`/`co_mong` ⇒ `ctx.chua_do` + `CHUA_DO` (cùng khuôn `so_dong_goc` vắng) ⇒ `ket=DO`, chặn xuất | `a4_soat.py:388` | `test_A4_01_vang_sigma_no_mong_hoac_co_mong_la_chua_do_DO_R1_01[no_mong ; co_mong]` | M56 (đổi lại `continue`) |
| **R1-02** (P1) | A4-09 = lỗi CẤU HÌNH có tên: ⛔ thuộc `MA_SUA_DUOC`, ⛔ chạy ở V2, trạng thái `CHI_BAO` ⇒ `ket` DO cho tới khi cấu hình sửa; ô Final ⛔ bị xoá, 0 hàng chờ A4 | `a4_soat.py:77` · `:603` | `test_A4_09_vendor_cdt1_ngoai_danh_muc_la_loi_CAU_HINH_co_ten_khong_tu_sua_va_ket_DO_R1_02` | M57 |
| **R1-03** (P1, quyết orchestrator) | A4-09 = (a) vendor của hàng PLT ∉ IX.VEN · (b) dòng IX.VEN có `cach_tinh` ∉ {Max · VD341 · VD428 · VD444 · VD62 · thường} (= `vendor.NHAN_RIENG` + `NHAN_THUONG`) hoặc CDT1 ∉ danh sách · (c) ô Final vendor/CDT1 lạ (chỉ báo). `cach_tinh` TRA theo vendor: `tham_chieu["ven"]` = `{vendor: [cach_tinh]}`; ⛔ đọc cột PLT. Mẫu số in: `a4_09_ven_dong` · `a4_09_plt_dong`; `ven` rỗng/không phải ánh xạ ⇒ `CHUA_DO`. `chay_4a` (`--tham-chieu` + ảnh repo) và `chay_lo_goc.nap_cau_hinh_4a` (từ kho) đổi sang hình mới; bài chạy A4-09 trên ảnh THẬT: 91 vendor, mọi `cach_tinh` ⊆ tập hợp lệ | `a4_soat.py:603-650` · `chay_4a.py:139,155` · `chay_lo_goc.py:382` | `test_A4_09_a_…` · `_b_cach_tinh_…` · `_b_cdt1_…` · `_ven_khong_phai_anh_xa_…` · `_khong_doc_cot_cach_tinh_o_hang_PLT` · `test_a4_09_tren_anh_cau_hinh_that_…` · `test_tham_chieu_cli_ven_la_danh_sach_…` | M58 · M59 · M60 · M62 |
| R1-04 (P2) | LÀM: `BAT_THUONG` thêm hai cột `nguon_de_xuat` (`MA`/`MODEL`) · `ly_do_de_xuat` (≤ 200 ký tự của mô hình) | `a4_soat.py:72` · `:946` | `test_BAT_THUONG_ghi_nguon_de_xuat_va_ly_do_cua_mo_hinh_R1_04` | M61 |
| R1-07 (P2) | LÀM: `LAT-0212-4a-staging.md` ghi `mong` = **4** mục ĐỎ + tên (đo); `13 --kiem` ghi rõ "⛔ có `mong` số" (chưa đo ở GCP thật) | `LAT-0212-4a-staging.md` bước 3 · 4 | `test_kiem_lan_dau_DO_chi_doc_khong_ghi_gi` khẳng định `(4 mục ĐỎ)` | — |
| R1-08 (P2) | LÀM: bước 6 thêm lệnh `14 --kiem` (BẮT BUỘC sau khi chạy lại `13`) | `LAT-0212-4a-staging.md` bước 6 | — (tài liệu) | — |
| R1-09 (P2) | LÀM: dòng KẾT pytest nguyên văn (`308 passed in 44.97s`); `test_chay_4a.py` viết SAU mã — GHI NHẬN (bù bằng đột biến); đường nền chưa chạy lại | BG §E | — | — |
| R1-12 (P2) | LÀM: bỏ vòng no-op · `MA_CAP_DONG` · tham số `co` của `_tt_phep` · `a.mo_hinh = a.mo_hinh` · khoá chết `o_tien_xau` (nay là dòng GHI NHẬN "N dòng RI có ô tiền ⛔ phải số") · docstring `a4_gia.py` | `a4_soat.py` · `chay_4a.py` · `a4_gia.py:4-5` | `test_dung_doi_chieu_a1_ghi_nhan_dong_RI_o_tien_khong_phai_so` | — |
| R1-05 (P2) | **BACKLOG**: mã vendor/CDT1 nguyên văn trong `BAT_THUONG` — chờ chủ quyết "danh mục hay danh tính?"; hiện tệp 600 ngoài repo, khối lệnh dặn ⛔ gửi lại nội dung | — | — | — |
| R1-06 (P2) | **BACKLOG**: nghĩa "tháng nạp hai lần" (cả tháng vs dòng lặp) — chờ BA một câu; hiện gắn cả (Loại sổ, Kỳ lương) | `a4_soat.py` A4-14 | — | — |
| R1-10 (P2) | **BACKLOG**: A4-05 ô KHÔNG nhãn nguồn rơi `ENGINE` ⇒ chỉ đếm — xác nhận lại GIẢ ĐỊNH 5 khi A2 thật gộp (ô không nhãn có nên `chưa đo được`?) | `a4_soat.py:287,493` | — | — |
| R1-11 (P2) | **BACKLOG**: bài tích hợp "rule `DE_XUAT` ⇒ `ghi_final = FALSE`" ở R2 lượt gộp 4 làn (cần A3 thật) | `chay_lo_goc.py` `nap_luat_4a` | — | — |

Cổng sau vòng sửa (cụm PG 5437): `308 passed in 44.97s` (9 tệp §E) · `Contracts: 11 kept, 0 broken.` · `✅ ban khai KHOP SQL that o ca 59 tuyen` · `✅ cong tai lieu DAT …` · `✅ CONG THUYET MINH DAT — 39/39 nut co mat trong CA 2 ban`. Đường nền KHÔNG chạy lại (41 phút/lượt) — số "THÊM 4" của §E vẫn là của cây `45bf5f1`.

### I.2 · Thêm sau R1 — `A2-02_AS_IS_TRUOT` (hợp đồng `fb8ca96`) + `C-A2-07` (rules v2 `45cbb26`)

| Việc | Đã làm | Tệp | Bài (ĐỎ trước) · đột biến |
|---|---|---|---|
| `A2-02_AS_IS_TRUOT` | A4-12 TỰ gán mã cho ba khối PM (`hd` · `pay_type` · `cdt1`) của dòng mà FLS ghép (L1 GỐC có `ID PMLine`, trước V1) và Classifying AS-IS của CẢ BA khối = `Need to manual input` (= `#N/A`); ⛔ tính các ô đó vào trượt HD1, in riêng theo tên. `chay_4a.doc_dap_an_hd1` mang thêm `classifying` của 7 khối. **GIẢ ĐỊNH 15:** ảnh ⛔ mang 15 cột H…V (chỉ 7 Classifying) ⇒ ba khối PM là đại diện của cột H·S·T; đáp án vắng `classifying` ⇒ ⛔ gán | `a4_soat.py` `_as_is_truot` · `KHOI_PM` · `phep_a4_12` · `chay_4a.py` `doc_dap_an_hd1` | `test_A2_02_AS_IS_TRUOT_ghep_hinh_A_…` · `…_khong_gan_khi_AS_IS_co_gia_tri_hoac_FLS_khong_ghep` · `…_can_ca_ba_khoi_PM_…` · `…_vang_classifying_…` · `…_do_tren_dong_goc_ghep_truoc_V1_…` · `test_doc_dap_an_hd1_mang_theo_classifying_…` (3 ĐỎ trước, 4 bài âm bắt bằng đột biến) · M63…M68 (6/6 ĐỎ) |
| `C-A2-07` | ĐÃ khớp từ trước: `R-A2-PM-H1000-LECH` chỉ LIỆT KÊ (mã `A4-10`, cờ, PM thắng, ⛔ ĐỎ, ⛔ sửa) — bài `test_R_A2_PM_H1000_LECH_…`. ⛔ đọc `kq_a2["dem"]["pm_h1000_lech_khoa"]` (A4 tự tính từ L1 + H1000) | — | — |

Đột biến tổng: **68/68 ĐỎ** (đợt này 6 mới). Cổng: `314 passed in 44.11s` (9 tệp) · `Contracts: 11 kept, 0 broken.`

### I.3 · R2-05 BẮT BUỘC SỬA (orchestrator nâng sau `KQ-461` ĐẠT P0 0 · P1 0 · P2 6 @ `a1d35a8`) — vị từ `A2-02_AS_IS_TRUOT` quá rộng

Vấn đề đo được: vị từ cũ (L1 gốc có `ID PMLine` ∧ Classifying AS-IS ba khối PM = `Need to manual input`) thoả **643/737** dòng tháng 2026-09 trong khi 4A2 đo thật **6** dòng ⇒ giấu ~87% trượt HD1. Sửa (bài ĐỎ trước — 7 bài ĐỎ ở lượt đầu, gồm ca 643-vs-6):

| Điều kiện (mã chỉ gán khi CẢ…) | Cách đo | Bài · đột biến ĐỎ |
|---|---|---|
| (a) dòng FLS ghép **hình A bởi ENGINE** | `_hinh_a`: nguồn ô `N` (`ID PMLine`) của `l1_nguon` = `ENGINE` ∧ Số CT chỉ MỘT dòng L1 ∧ `ID PMLine` chỉ MỘT dòng L1 ∧ chỉ mục `kq_a2["pm"]` có ĐÚNG MỘT dòng PM mang `Reference number` ấy (⛔ 1 bank × N PM = hình B; ⛔ N bank × 1 PM = hình C) | `test_R2_05_ca_643_vs_6_…` (6 dòng đều NEED + PMLine, CHỈ 2 hình A ENGINE ⇒ gán 2, 4 dòng còn lại × 3 ô VẪN nằm trong mẫu số) · `…hinh_C_N_bank_mot_PM_…` (cô lập từng vế) · M67 (bỏ hình A) · M69 (bỏ ENGINE) · M70 (bỏ ref duy nhất) · M71 (bỏ PMLine duy nhất) · M72 (bỏ chỉ mục pm) |
| (b) AS-IS Classifying ba khối PM = `Need to manual input` | như trước (GIẢ ĐỊNH 15, đã chấp nhận) | M65 (`any` thay `all`) · M66 (áp mọi khối) |
| (c) AS-IS ⛔ có ID PMLine cho dòng ấy — KHI ảnh có cột | khoá `pm_line` của đáp án (ảnh hiện tại ⛔ có cột ấy ⇒ vế ⛔ cắn; `doc_dap_an_hd1` ⛔ đọc khoá này vì ảnh ⛔ có) | `test_A2_02_AS_IS_TRUOT_AS_IS_co_ID_PMLine_…` · M75 |

Thêm: **in số dòng gán vào HD1** (`dem["a4_12_as_is_truot_dong"]` · `dem["a4_12_hinh_a_dong"]`, BAO_CAO §4 dòng "`A2-02_AS_IS_TRUOT` gán cho N dòng (hình A của tháng theo A2: M …)"); **cổng**: số dòng gán > số dòng hình A (`kq_a2["dem"]["dong_theo_hinh"]["A"]`, vắng ⇒ tự đếm `_hinh_a`) ⇒ `chua_do` ĐỎ (M73, M76); có ứng viên mà `kq_a2["pm"]` rỗng ⇒ `chưa đo được` ĐỎ, ⛔ gán (M74). Đột biến tổng **77 phép**: 76 ĐỎ + 1 tương đương (M64: bỏ `bool(d.pm_line)` ở `_ung_vien_truot` — dư vì `_hinh_a` đã đòi PMLine).
Cổng: `256 passed in 42.82s` (6 tệp làn + PG) + `3 tệp còn lại xanh` · `Contracts: 11 kept, 0 broken.` [Ghi: một lượt chạy đầu `6 failed · 7 errors` do cụm PG 5437 bị tắt giữa lượt (`pg_isready` = no response); bật lại bằng `dung_moi_truong_isp.sh --cong 5437`, chạy lại xanh.]

## I.4 · Sửa tích hợp sau khi 4A2 + 4A3 gộp (đo trên nhánh THỬ cục bộ `isp/4A4` + `4A2` fd0f26f + `4A3` a14ee43)

Đo: `5 failed · 54 passed` trong `test_chay_4a.py` + `test_chay_lo_goc_4a.py` ⇒ sau sửa `60 passed` (59 cũ + 1 bài mới).

| Bài | Nguyên nhân (đo) | Sửa |
|---|---|---|
| `test_chay_4a::test_lan_chua_gop_ten_ro_khi_khong_tiem` | chỉ gán `c4.A2 = None`; khi `fls.agent.a2_itl_raw` CÓ THẬT thì `nap_a2` nạp được ⇒ không còn `LAN_CHUA_GOP` | thêm `sys.modules["fls.agent.a2_itl_raw"] = None` |
| (mới) `test_lan_4A3_chua_gop_ten_ro_khi_khong_tiem` | bài tương đương cho A3 chưa có | cùng cách, `fls.agent.a3_luat` |
| 4 bài `test_chay_lo_goc_4a::…nap_cau_hinh_4a…` | `from fls.repo import luat_repo` lấy THUỘC TÍNH của gói `fls.repo` (có thật sau khi 4A3 gộp) ⇒ bỏ qua `sys.modules` đã tiêm giả/`None` ⇒ chạm `luat_repo` thật với con trỏ giả ⇒ `ValueError: not enough values to unpack (expected 5, got 3)` | `importlib.import_module("fls.repo.luat_repo")` |

GIẢ ĐỊNH 10 (chữ ký `doc_luat`) — **ĐÃ ĐO**: `fls/repo/luat_repo.py` ở `isp/4A3` khai `doc_luat(conn, khoi=None, trang_thai=None)`. `trang_thai=` gọi bằng từ khoá vẫn đúng ⇒ mã gọi giữ nguyên; thông báo lỗi chữ ký cập nhật theo chữ ký đo.
Quét "làn chưa gộp" còn lại: `LAN_CHUA_GOP` ở `tools/chay_4a.py:207,218` (A2/A3 — bài đã được sửa) · `tools/chay_lo_goc.py:93,104,257` (làn A/B/C của WO-428, ngoài phạm vi 4A4).

Bổ sung I.4: sau đổi `importlib`, bài `…dung_hai_tep_700…` vẫn ĐỎ trên nhánh THỬ vì nó không tiêm `luat_repo` mà trước đây dựa vào việc mô-đun VẮNG — nay `luat_repo` thật chạy với con trỏ giả (`ValueError: not enough values to unpack (expected 5, got 3)`). Sửa: bài tự khoá `sys.modules["fls.repo.luat_repo"] = None`. Nhánh THỬ cũng gộp `4A1` thử: XUNG ĐỘT ở `tests/web/test_luat_ky_hieu_man_hinh.py` ⇒ bỏ, ⛔ đo 4A1.

**I.4 · bổ sung 2** — `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` ĐỎ trên cây gộp: `fls/agent/a4_soat.py` mang CẢ hai chuỗi trần của sao kê (một ở `CCR_NHAN`, một ở khoá đọc dòng PM). Sửa: `NHAN_TIEN_TE = sao_ke.SO_TRUONG["3"]` · `COT_PM_REF = hd.COT_PM_CHI_MUC[1]`; bài `test_ten_cot_lay_tu_mot_ban_khai_khop_nguyen_van_cu` ghim hai nơi khớp nhau (đột biến `[1]→[0]`: 3 bài ĐỎ). ⚠ Chú thích giải thích cũng bị phép quét chữ đếm (Đ2) — đã diễn đạt lại không dùng chuỗi trần.
