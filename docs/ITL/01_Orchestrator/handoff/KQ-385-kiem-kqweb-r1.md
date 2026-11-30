# KQ-385 — kiểm R1 · `WO-383` KQWEB *(kết quả chạy agent lưu kho + màn trên link web)*

| | |
|---|---|
| **Thuộc** | `BG-384` · `WO-383` |
| **Kiểm bởi** | `fls-test` · 2026-11-30 · `isp/KQWEB` ngọn `06ede71` · cụm PG 16 cổng 5444 *(đường nền)* + 5445 *(đột biến — cụm riêng, ⛔ đụng vai của đường nền)* |
| **Phán quyết** | **TRƯỢT R1** — **0 CHẶN · 4 NÊN SỬA · 5 GHI NHẬN** *(sổ `SO_PHAT_HIEN_ISP-3.1_KQWEB.md` v0.1: `KQWEB-R1-01…09`)* |

> Vai KIỂM: ⛔ sửa mã · ⛔ GCP *(gcloud/proxy GIẢ)* · ⛔ API thật *(0 lời ra ngoài)*. Probe/đột biến ngoài repo, trả nguyên *(`cmp` = gốc)*.

## Kết quả theo trọng tâm
| # | Hỏi | Đo | Kết |
|---|---|---|---|
| 1 | Nội dung lọt kho/màn? | **32** ca cài *(tệp mẫu sạch + MỘT chỗ cài)*: khoá lạ `noi_dung`·`prompt`·`tra_loi`·unicode·xuống dòng·chuỗi 301·sai kiểu ⇒ **TỪ CHỐI 16/16**, đẩy thật ⇒ kho `(0,0)` trước = sau. **Nhưng GIÁ TRỊ email/số TK 9+ chữ số ở trường được phép lọt 12/12** *(`loi_api` · `_vi_sao` · `request_id` · `agent` · khoá `*ma_o`/`*mo_hinh` toàn chữ số · trường SỐ)*; đẩy thật rc 0 KẾT ĐẠT ⇒ **kho: 2/4 vòng chứa email · 2/4 chứa số 9+ · 1 lời `agent` = TK; màn: 1 email · 3 số TK** | **ĐỎ** — `R1-02` |
| 2 | Quyền | `fls_ghi`: INSERT được; UPDATE/DELETE/TRUNCATE/`ON CONFLICT DO UPDATE`/FOR UPDATE/ALTER/DROP/DISABLE TRIGGER/replication_role/COPY PROGRAM **23/23 bị chặn**; `fls_doc`: SELECT được, ghi **23/23 bị chặn** *(kể cả `read_only=off`)*. ⚠ `fls_ghi` INSERT thẳng nội dung/`loai='zzz'`/số âm **được** *(chủ ý 0028)* | ĐẠT · `R1-05` |
| 3 | Chạy lại ⛔ nhân đôi | đẩy lại nguyên · bản sao đường khác · định dạng JSON khác · actor khác · nhật ký đổi tên · 3 tiến trình song song ⇒ kho **không nhân đôi** *(6/6)*. **Trừ** báo cáo bị chạy lại ghi đè + tệp nhật ký cũ còn ⇒ **vòng mồ côi, Σ USD ×3** *(0,064644 vs 0,021548 trong lời gọi)*, BÁO CÁO vẫn ĐẠT | **ĐỎ** — `R1-01` |
| 4 | Màn | cổng: **19 đường × 4 kiểu** *(không JWT · JWT · cookie rác · Bearer)* ⇒ 403/401/303, **cửa chạm 0**; có phiên: GET→cửa, PUT/DELETE 501. 4 khối đúng: **37/37 ô** khớp nguồn *(vòng thật · ma trận ·  tháng · 7 lời gọi = 7 nhật ký)*, 0 lỗi trang, 0 chip ĐỎ trống, ĐỎ có tên. ⚠ tháng: `KẾT: ĐẠT` cạnh `Dòng KHỚP 0/4`·`Ô KHỚP 2/28` mà ⛔ nói ĐẠT đếm gì | số ĐẠT · nhãn **ĐỎ** — `R1-03` |
| 5 | Tuyến · ERD | `soi_bang_tuyen` **51/51** · ERD/`sync_erd_doc`/`sinh_ban_do_tang` sinh lại ⇒ **0 lệch** · `kiem_thuyet_minh` **35/35** | ĐẠT |
| 6 | 11_day *(gcloud/proxy GIẢ)* | BÁO CÁO `mong` ĐỎ **7/7 hai chiều** *(ghi thừa lời · `--kiem` bị ghi xen · ghi 0 dù kế hoạch 1 · kho tắt · kho chưa di trú · tập rỗng · tệp hỏng+tệp tốt ⇒ kho +0)*. `FLS_CHO_GHI_THAT` ∈ {0,true,rỗng,yes} ⇒ rc 2 *(4/4)*; `--nguoi-day` 8 dạng xấu ⇒ rc 2 *(7/7; 60 ký tự ⇒ 0)*. Mật khẩu: **0** trong argv gcloud/proxy/python, DSN ⛔ mật khẩu, `PGPASSWORD` chỉ trong env; mật khẩu SAI ⇒ ĐỎ `OperationalError`, ⛔ lộ. ⚠ `NaN`/`1e999`/int4 ⇒ nổ giữa lượt, kho đứng yên | ĐẠT · `R1-04` |
| 7 | Đột biến khác Dev | **12** đột biến, bản sao sạch 23/23 xanh trước phá: **bắt 1 · sống sót 11** *(thứ tự danh sách · hoán THẬT↔ƯỚC · khoá động · kiểu SỐ · ghi-khi-từ-chối · chip khai≠kho · 0/0 · CHỈ NHẬT KÝ · tổng USD tháng · chip Chuỗi · BAT_BUOC)* | **ĐỎ** — `R1-08` |
| 8 | Cổng | **tập đỏ toàn bộ `28 = 28`** *(12 failed + 14 errors + 2 xfailed; thêm 0 · bớt 0)* · chạy **5670** *(mong ≥ 5670)* · **web `3 = 3`** · chạy **693** *(mong ≥ 693)* · 7 phép môi trường ĐẠT *(28/28 di trú · `pg_verify` 29 bảng 0 lệch)* · `kiem_tai_lieu` ĐẠT *(563 file)* · `lint-imports` 11 kept · `quet_pii_repo` **0** · `git status` sau = **0** *(chỉ 2 tệp của phiếu)* | ĐẠT |

## Cho orchestrator
Gửi **vòng sửa** `R1-01` *(vòng mồ côi nhân USD)*, `R1-02` *(quét GIÁ TRỊ email/TK trong `kiem_khai`)*, `R1-03` *(câu "ĐẠT = gì" ở màn tháng)*, `R1-08` *(bài canh cho 11 nhánh sống sót)*. `R1-02` có thể nâng CHẶN nếu chủ coi *"email/TK ⛔ vào kho"* áp cho sổ này — đường lùi = ⛔ *(sổ chỉ-THÊM)* ⇒ **sửa TRƯỚC khi chủ chạy bước ② `FLS_CHO_GHI_THAT=1`** trên tệp thật. `R1-04…07,09` vào backlog. Đo vẫn ở dữ liệu **MẪU**; G-1…G-5 của `BG-384` §F *(GCP)* ⛔ đo được ở đây.
