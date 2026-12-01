# KQ-390 — R2 CUỐI CHUOI *(`WO-387` · `BG-388` §7: vòng sửa sau R1 `KQ-389` + cây gộp thử)*

| | |
|---|---|
| **Phán quyết** | **`ĐẠT`** — **0 CHẶN · 0 NÊN SỬA · 3 GHI NHẬN** *(`CHUOI-R2-01…03`, sổ `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_CHUOI.md` v0.4)* · **R1 đóng 3/3** *(`-R1-01` · `-R1-02` · `-R1-03`)* |
| **Gộp được chưa** | **CÓ** *(0 CHẶN · 0 NÊN SỬA)* — xung đột CHỈ ở hai tệp sàn, đã giải *(§1)*; sàn **5782 / web 696** là số THU THẬP THẬT của cây gộp thử này — ⚠ nếu `isp/RI9` gộp trước thì đo lại |
| **Chủ chạy `12` được chưa** | **CÓ** — điều kiện của `KQ-389` *(⛔ chạy khi 3 NÊN SỬA chưa sửa)* đã gỡ; ⚠ đọc `CHUOI-R2-01` trước khi nói với ai rằng *"con gói ⛔ còn đường nào"* |
| **Kiểm bởi** | `fls-test` *(phiên cloud · cụm PG **5445**)* · 2026-11-30 · độc lập với phiên viết mã và với R1 *(đầu dò riêng — ⛔ chép số từ `BG-388` §7)* |
| **Kiểm ở** | `isp/CHUOI` @ `f6fe562` *(mã `e2c622a`)* · cây gộp thử `thu/CHUOI` = `origin/claude/bold-galileo-zukpaf` @ `b37e9fd` ⊕ `isp/CHUOI` *(⛔ commit)* · mã **trước sửa** đối chứng = `bc78615` *(= mã bị R1 đo)* · đột biến + đầu dò trên bản sao `git archive` *(`sha256` trước = sau mỗi lượt)* |
| **Chạm** | `KHONG_CHAM` — ⛔ GCP · ⛔ `gcloud` thật · ⛔ kho thật · mật khẩu `MKGIA-…` của bộ giả; kho scratch trên cụm 5445 của phiên, dọn xong |

## 1 · Cây gộp thử
`git merge --no-ff isp/CHUOI` lên `origin/claude/bold-galileo-zukpaf` @ `b37e9fd` *(đã có `THANG` + `A204`)*: **2 tệp xung đột** — `tools/dung_moi_truong_isp.sh` *(hằng sàn)* · `tests/test_dung_moi_truong_isp.py` *(bài ghim sàn)*, ⛔ xung đột nào khác. Giải: **giữ CẢ HAI changelog**, hằng = số THU THẬP: `pytest --collect-only` trên cây gộp **5782** *(337 tệp)* · `tests/web` **696** *(61 tệp)* *(= 5719 của `isp/CHUOI` + 63 bài `A204` — khớp cộng, nhưng sàn đặt bằng số ĐO, ⛔ cộng tay)*. Dựng môi trường cụm 5445 ĐẠT *(28/28 di trú · `pg_verify` khớp · lint 11 kept)*.

## 2 · Ba NÊN SỬA của R1 — đóng 3/3
| Mã | Mong *(từ `KQ-389`)* | Đo được *(nhãn · mẫu số)* | Phán quyết |
|---|---|---|---|
| **`-R1-01`** | Con của gói ⛔ lấy được mật khẩu `fls_ghi` bằng BẤT KỲ đường THỪA HƯỞNG nào *(env · `PGPASSFILE` · `PGSERVICEFILE` · `~/.pgpass` · args)* | **Mẫu số 13 con** *(11 gói + HD1 + DR3)*, `chuoi_job.sh` THẬT, vai `fls_doc`/`fls_ghi` THẬT *(scram, qua 02)*, config nạp + 36 tháng đã ký bằng tuyến thật. **Trước sửa** `bc78615`: **13/13** con nối được bằng `fls_ghi` · quyền `INSERT` trên `fls_itl` = **true** *(đo bằng `has_table_privilege` — ⛔ chèn dòng)* · **13/13** thấy mật khẩu ghi trong tệp ở `TMPDIR`. **Sau sửa** `f6fe562`: **0/13** nối được `fls_ghi` · **13/13** nối được `fls_doc` *(đối chứng dương, Đ3 — đầu dò THẤY đường đọc)* · biến `PG*`/`FLS_PG*` của con = {`PGPASSFILE`, `PG_DSN`} · mật khẩu ghi trong env con / `environ`+`cmdline` của cha·ông / stdout·stderr của job / tệp trong `TMPDIR` = **0**; cha vẫn GHI được *(`dong_lan=1 dong_cong=12 doc_lai=…`, `dr3_moi=17`)*. Môi trường người gọi ĐẦU ĐỘC *(`PGPASSFILE` hai vai + dòng `*` · `PGSERVICE(FILE)` · `PGSYSCONFDIR` · `~/.pgpass` · `~/.pg_service.conf`)*: **0/12** *(DR3 ⛔ chạy ở chế độ này)* nối được `fls_ghi`; mã trước sửa **12/12**. Đột biến của R2: §4 | **ĐÓNG** *(phạm vi = đường THỪA HƯỞNG; đường chủ động cùng uid: §3)* |
| **`-R1-02`** | Nhãn F03 nói số xây từ ĐÂU; sổ rỗng ⇒ *"sổ ITL RỖNG"*, ⛔ xanh *"kho lần X"* | Qua tuyến THẬT `/gates` + `man_f03.js` *(node)*, ba trạng thái + HTML: **(A)** kho có lần, `fls_itl` = 0 ⇒ *"Nguồn số HD1 · HD2: [vàng] kết quả lưu ở kho lần … · đầu vào của số: ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp · [đỏ] sổ ITL RỖNG · 0 dòng"*, lớp chip = {`warn`,`crit`}, **0** chip `ok`, 23 thẻ cổng *(tập ⛔ rỗng)* · **(B)** CHÈN THẬT 3 dòng `fls_itl` ⇒ `so_dong_itl` = **3**, *"sổ ITL hiện 3 dòng (HD2 ⛔ đọc sổ)"*, chỉ chip `warn` · **(C)** kho ⛔ có lần ⇒ chip `lock` *"số đóng băng repo"*, ⛔ *"kho lần"* · **(D)** `nguoi_chay` = `<img src=x onerror=alert(1)>` ⇒ hiện CHỮ đã thoát *(`&lt;img…`)*, ⛔ thẻ thật. **Lời khai *"đầu vào ⛔ sổ ITL"* đo THẬT** *(Đ1·Đ3, kho scratch, 13 con)*: 0/11 tệp `tools/do_hd2*.py` + 4 module `fls/` mà gói nhập chỉ nhắc `fls_itl` trong chú thích *(`gl.py:99` · `pm_join.py:154` · `le.py:9` · `tien_te.py:13`)* — ⛔ SQL; động: bộ đếm `pg_stat_user_tables.fls_itl` **seq 16→16 · idx 0→0** trong cả lượt chạy, còn `fls_cau_hinh_ban` idx **+575** · `fls_cau_hinh_dong` idx **+507** *(đối chứng dương: bộ đếm có chuyển)* | **ĐÓNG** |
| **`-R1-03`** | `12` bật `cloudresourcemanager` TRƯỚC khi gọi IAM; hỏng thì NÊU nguyên nhân | `gcloud` giả của Dev, kịch bản + `mong` do R2 khai *(6 kịch bản, ⛔ mượn bài Dev)*: **S1** project mới: CRM tắt + policy CÓ binding điều kiện ⇒ `services enable` có CRM *trước* lệnh `projects …` đầu tiên · 1 lần `add-iam-policy-binding` mang `--condition=None` · **24/24** ĐẠT · exit 0 · **S2** CRM ⛔ bật được ⇒ exit 1, mục *"SA có cloudsql.client"* ĐỎ NÊU `SERVICE_DISABLED cloudresourcemanager.googleapis.com`, ⛔ `None (mong True)` · **S3** lan truyền trễ 2 lần ⇒ 3 lần gọi, ĐẠT · **S4** trễ 9 *(> 4 lần thử)* ⇒ ĐỎ có tên, 4 lần gọi · **S5** đối chứng CRM bật sẵn ⇒ 24/24, 1 lần gọi · **S6** `--kiem` + CRM tắt ⇒ **0** lệnh ghi, mục SA ĐỎ nêu nguyên nhân. Họ lệnh gcloud của `12` *(S1)*: `logging read` · `projects add-iam-policy-binding`/`get-iam-policy` · `run jobs`/`run services` · `secrets get-iam-policy` · `services enable`/`list` · `sql instances` — họ `projects` có API trong ① *(đếm / 3)*. Đột biến §4: 4/4 ĐỎ ở cả bài Dev lẫn bài R2 | **ĐÓNG** |

## 3 · Giới hạn còn lại §7.5 *(cùng uid)* — có phải đầu vào J1, có bị nói là đã sửa không *(Đ1·Đ4)*
| Câu hỏi | Đo được | Kết luận |
|---|---|---|
| Giới hạn CÓ THẬT không | 13/13 con chạy được `tools/staging/app/lay_bi_mat.py fls-staging-pg-fls_ghi` với môi trường con và nhận đúng mật khẩu ghi *(Secret Manager + metadata là bộ GIẢ của bài, địa chỉ thừa hưởng từ env job; ⛔ GCP thật — tiền đề SA `fls-staging-app` có `secretAccessor` trên cả hai bí mật là của bước 01, theo `BG-388` §7.5)* | Giới hạn **thật** |
| Có được GHI là đầu vào J1 không | `grep` `docs/`+`tools/`+`fls/`+`tests/`: nói giới hạn ở `BG-388:162` *(§7.5, kèm "danh tính/ảnh riêng cho tiến trình agent")* · `tools/chay_chuoi_kho.py:24` · sổ `-R1-01` trạng thái · `-R1-09` *(thêm (b) AC23 + uid chung)* | **CÓ** — là đầu vào J1; ⛔ ghi trong ISP v3.2.2 *(Step 9 chỉ liệt tệp; `grep` bốn cụm *cùng uid* · *ảnh riêng* · *danh tính riêng* · *secretAccessor* ở tệp ISP = **0**)* ⇒ orchestrator chép vào WO J1 |
| Có chỗ nào nói là ĐÃ SỬA không | **2 dòng hiện hành** khẳng định cách ly ⛔ kèm giới hạn *(đếm `grep`: 3 chỗ khẳng định — thêm 1 chú thích mã `chay_chuoi_kho.py:309` liệt kê kênh, cùng tệp với giới hạn ở `:24`)*: `08_CHANGELOG_RELEASE.md:19` *"⛔ còn đường nào tới mật khẩu `fls_ghi`"* · `tools/staging/README.md:86` *(liệt kê kênh thừa hưởng, ⛔ nhắc kênh chủ động)*. BG + mã + sổ ⛔ nói quá | `CHUOI-R2-01` **GHI NHẬN** — sửa chữ ở hai dòng |

## 4 · Đột biến của R2 *(Đ5 — phá, chạy, xem cắn, trả nguyên; runner từ chối mẫu khớp ≠ 1 lần; `sha256` trước = sau mỗi lượt)*
Bài của Dev = `tests/staging/test_12_chay_chuoi.py -k "R1_01 or chuoi_job_sh or goi_con or tach_dong"` *(R1-01)* · `-k "CRM or crm or CHUOI_R1_03"` *(R1-03)*; đầu dò R2 = `/proc` + phát lại môi trường con *(R1-01)* · 6 kịch bản `gcloud` giả *(R1-03)*, `mong` khai trước.
| # | Phá | Bài Dev | Đầu dò R2 |
|---|---|---|---|
| M1 | `env_con` ⛔ lọc theo vai *(giữ mọi dòng `PGPASSFILE`)* | **ĐỎ** | xanh *(lớp `chuoi_job.sh` che)* |
| M2 | `env_con` nhận cả dòng `*` | **ĐỎ** | xanh *(lớp ngoài che)* |
| M3 | ⛔ XOÁ tệp mật khẩu ghi | **ĐỎ** *(2 bài)* | **ĐỎ** |
| M4 | con ⛔ nhận `PGPASSFILE` lọc | **ĐỎ** *(2 bài)* | **ĐỎ** |
| M9 | bỏ `PGSERVICE` khỏi tập chặn | **ĐỎ** | xanh *(`chuoi_job.sh` đã `unset`)* |
| M10 | `chuoi_job.sh` ghi dòng ghi vào `pgpass_doc` | **ĐỎ** | **ĐỎ** |
| M11 | `chuoi_job.sh` ⛔ dọn `$TAM` | **ĐỎ** *(2 bài)* | **ĐỎ** |
| M5 | bỏ `PGSYSCONFDIR` khỏi tập chặn | **XANH — LỌT** | **ĐỎ** |
| M6 | bỏ `PGSSLCERT`+`PGSSLKEY` | **XANH — LỌT** | xanh |
| M7 | bỏ `PGKRB`+`PGGSS` | **XANH — LỌT** | xanh |
| M8 | bỏ `PGSSLPASSWORD` | **XANH — LỌT** | xanh |
| M17 | `dua_dr3` cho con DR3 `dict(os.environ)` | **XANH — LỌT** | **ĐỎ** |
| Q1 | `12` bỏ `cloudresourcemanager` khỏi `APIS_12` | **ĐỎ** *(2)* | **ĐỎ** |
| Q2 | `12` ⛔ thử lại `SERVICE_DISABLED` | **ĐỎ** | **ĐỎ** |
| Q3 | `12` lại nuốt lỗi `get-iam-policy` | **ĐỎ** *(2)* | **ĐỎ** |
| Q4 | `12` bỏ `--condition=None` | **ĐỎ** *(2)* | **ĐỎ** |
**16 đột biến · bài Dev bắt 11 · LỌT 5** *(M5 · M6 · M7 · M8 · M17 — đều ở R1-01, chốt phụ khai chặn mà ⛔ bài cắn riêng)* ⇒ `CHUOI-R2-02`. Mọi đột biến lọt ⛔ làm con nối được `fls_ghi` *(0/13 kết nối)*. Đột biến ép test ĐỎ ở đường chính: M3 · M4 · M10 · M11 làm `test_chuoi_job_sh_MOI_goi_con_THU_noi_bang_fls_ghi_deu_THAT_BAI__CHUOI_R1_01` ĐỎ. Thêm: đồ thử `Path.unlink` ném lỗi ⇒ `nap_mat_khau_ghi` trả `(mk, "")` và tệp CÒN ⇒ `CHUOI-R2-03`.

## 5 · Cổng trên cây gộp thử *(`--duong-nen` MỘT lần, một mình)*
`--duong-nen --cong 5445` **MỘT lần, một mình** trên cây gộp thử *(`b37e9fd` ⊕ `isp/CHUOI` @ `f6fe562` · hằng sàn 5782 / 696)*: **`KẾT: ĐẠT`** — 7 phép môi trường ĐẠT *(28/28 di trú · `pg_verify` khớp 29 bảng/view · lint 11 kept · HD1 `chay 9845 / co 9967` · `fls_itl` = 0)* · toàn bộ `12 failed, 5754 passed, 2 xfailed, 14 errors in 2355.52s` ⇒ **28 = 28** node id *(XFAIL 2 = 2 · thêm **0** · bớt **0** · chạy **5782** ≥ 5782 · skipped 0 · deselected 0)* · `tests/web` ⇒ **3 = 3** *(chạy **696** ≥ 696 · skipped 0)*. **Tập đỏ** *(CÓ SẴN — ⛔ do WO-387; 26 dòng `FAILED`/`ERROR` + 2 XFAIL)*: `tests/api/test_mui_thu_luoi.py` 11 lỗi · `tests/repo/test_wo051_trang_hang_cho_so_that_pg.py` 3 · `tests/repo/test_g_mod_3_phan_hoach_truong_pm.py` 3 · `tests/web` 3 *(`wo042` · `wo022_v2` · `wo022_tien`)* · `tests/nghiem_thu` 3 *(`kq019` · `kq021` · `kq041`)* · `tests/api` 3 *(`wo037` ×2 · `wo032`)*; **0/28** thuộc tệp của WO-387 *(`test_12_chay_chuoi` · `test_ket_qua_chuoi` · `test_f03_nguon_so` · `test_o_loi`)*. Floor = thu thập thật: `pytest --collect-only` **5782** *(337 tệp)* / web **696** *(61 tệp)* = hằng ở script **và** bài ghim `test_S0_R2_03`.
| Lệnh *(cây gộp thử)* | Đo |
|---|---|
| `.venv/bin/lint-imports` | **`Contracts: 11 kept, 0 broken.`** |
| `python tools/soi_bang_tuyen.py` | **`ban khai KHOP SQL that o ca 49 tuyen`** |
| `python tools/quet_pii_repo.py` | **`[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp`** |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | **`cong tai lieu DAT`** — K1–K6: *(a)* trên cây gộp thử có KQ-390 + sổ v0.4 bản đầu *(581 file · 3339 bảng · 1022 ô ngày · 107 mã QĐ)*; *(b)* LẠI trên cây `isp/CHUOI` với bản KQ + sổ CUỐI *(577 file · 3324 bảng · 1018 ô ngày · 107 mã QĐ)* — lượt *(b)* bắt 1 dấu `\|` trần trong ô bảng của chính KQ này ⇒ đã thoát |

## 6 · Phát hiện
**CHẶN — 0 · NÊN SỬA — 0.**
**GHI NHẬN — 3** *(⛔ chặn — vào backlog)*
- **`CHUOI-R2-01`** *(B1)* hai dòng hiện hành nói quá về cách ly — `08_CHANGELOG_RELEASE.md:19` · `tools/staging/README.md:86`; thêm mệnh đề *"⛔ chặn được đường chủ động cùng uid — `BG-388` §7.5"*. Gửi `DEV` *(chữ)*.
- **`CHUOI-R2-02`** *(B1)* 5/12 đột biến lọt ở R1-01: bốn tiền tố `BIEN_CHAN_CON` + vị trí `dua_dr3` ⛔ bài cắn riêng; bài cách ly chỉ phủ 12 con vì DR3 ⛔ chạy ở kho scratch. Gửi `DEV`.
- **`CHUOI-R2-03`** *(B1)* `nap_mat_khau_ghi` nuốt lỗi xoá tệp ⇒ cách ly "mở khi lỗi" *(hiếm — 0 lần thấy)*. Gửi `DEV`.
`-R1-04…09` + `-D-01` + `-D-02` + `-D-04…08`: **giữ nguyên** *(Dev ⛔ chạm — đúng lời giao)*; `-D-01` *(`0028` trùng `WO-383`)* vẫn MỞ: cây gộp thử này ⛔ có `isp/KQWEB` nên ⛔ thể hiện trùng.

## 7 · Việc kế cho orchestrator
1. **Gộp** `isp/CHUOI` vào nhánh làm việc được; xung đột sàn: giữ cả hai changelog, **đặt sàn = `pytest --collect-only` của cây gộp** *(5782 / 696 ở `b37e9fd`; đổi nếu `isp/RI9`/`isp/KQWEB` vào trước)*; khi gộp `KQWEB`: `CHUOI-D-01` *(đánh lại `0028` → `0029`)* + `-D-02`.
2. **J1**: đưa vào WO — (a)–(f) của `-R1-09` + giới hạn cùng uid `-R2-01` *(danh tính/ảnh riêng cho tiến trình agent, ⛔ chỉ lọc môi trường)* + `-R2-02` *(mỗi vị trí `_chay_con` một bài cách ly, DR3 phải nằm trong mẫu số)*; `-03` đã xong nên điều kiện (f) đủ.
3. Đầu dò + runner đột biến của R2 ở thư mục scratchpad của phiên *(⛔ commit — ⛔ đổi sàn)*; nếu muốn giữ thành bài nghiệm thu ⇒ làm ở J1 cùng bài `-R2-02`.
