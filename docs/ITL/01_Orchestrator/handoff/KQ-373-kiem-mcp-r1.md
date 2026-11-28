# KQ-373 — biên bản kiểm R1 `BG-372` *(`WO-371` · cổng MCP FLS chỉ đọc)*

| | |
|---|---|
| **Thuộc** | `BG-372` · `WO-371` |
| **Kiểm bởi** | `fls-test` · 2026-11-28 · `isp/MCP` ngọn `a226249` *(mã đo `e0077a6`)* · cụm PG 16 cổng 5446 |
| **Phán quyết** | **ĐẠT có sửa** — **0 CHẶN · 1 NÊN SỬA · 4 GHI NHẬN** *(`MCP-R1-01…05`; sổ `SO_PHAT_HIEN_ISP-3.1_MCP.md` v0.1, 10 cột)* |

> Vai KIỂM: ⛔ sửa mã · ⛔ GCP thật · ⛔ khoá/email thật *(email bịa `@vi.du`, gcloud GIẢ)*. Script đo ở scratchpad, ⛔ commit.

## 1 · Chỉ đọc thật sự — 50 câu tự viết *(khác bảng Dev 19 câu)*
Mẫu số: 50 câu *(DML trong CTE lồng · `FOR UPDATE/SHARE SKIP LOCKED` · `pg_advisory_*` · `lo_import/export` · `dblink` · `COPY…PROGRAM` · `SET ROLE/SESSION AUTHORIZATION` · `RESET ALL` · `BEGIN;…;COMMIT` · `;` giấu trong `/* */`, `--`, `$a$…$a$`, `E'\''` · `；` toàn-rộng · hàm giả chữ toàn-rộng · hàm tự tạo · `DO` · `CALL` · `EXPLAIN ANALYZE DELETE` · `pg_read_file/_binary` · `pg_ls_dir` · `pg_terminate/cancel_backend` · NUL · `U&"…"` · `query_to_xml('delete…')` · 2 bom tài nguyên…)*.

| Lớp | Chặn | Còn lại |
|---|---|---|
| Ứng dụng `chan_sql.kiem` | **46/50** | 4 lọt: 2 bom *(thiết kế — hạn giờ cắt)* · 1 hàm không tồn tại *(vô hại)* · **`pg_stat_reset()`** *(thật — `MCP-R1-02`)* |
| Vai PG `fls_doc` *(câu TRẦN, lớp 1 tắt)* | **38/50** | 12 chạy được *(khoá phiên · `set_config` · `NOTIFY` · cancel cùng vai…)*; hậu kiểm: **0 dòng ghi · 0 khoá còn** |
| **Hợp hai lớp** | **50/50** | 0 câu qua cả hai |

Hạn/trần: `count(*) from generate_series(1,1e10)` ⇒ `57014` sau 1,6 s; 100.000 dòng yêu cầu 5.000 ⇒ cắt 1.000 `tran_dong`; `set_config('statement_timeout','0')+pg_sleep(3)` ⇒ hạn vẫn cắt 1,0 s. **Tài nguyên: `MCP-R1-01`** — nạp TRỌN kết quả trước khi cắt: RSS +405 MB *(4 triệu dòng, `gioi_han=10`)* / +858 MB *(2×200 MB một dòng)* trên service `1Gi`. Vai: không đọc được `pg_authid`/`pg_shadow`/`pg_largeobject` *(3/3 `42501`)*.

## 2 · Xác thực *(tra lại 28/11/2026)*
Nguồn: đặc tả MCP *(trang `draft`, MCP-Protocol-Version 2026-07-28)* + `claude.com/docs/connectors/building/authentication`.
**Khớp tài liệu:** 401 bắt buộc + `resource_metadata` · `resource` = URL nhập · `authorization_servers` 1 mục · DCR *(Claude "supported by default"; spec nay gọi DCR là deprecated nhưng vẫn cho)* · PKCE `S256` *(metadata `['S256']`)* · `aud` = URL MCP · token ⛔ trong query *(401)* · loopback mọi cổng · authless ⛔ *(`--http` thiếu biến ⇒ máy từ chối)*. **Lệch nhỏ:** ⛔ `iss` RFC 9207 · ⛔ `scope` ở challenge · redirect `claude.com` thừa · refresh ⛔ xoay *(`MCP-R1-03/04/05`)*.

Ca từ chối — **35/35** *(+3 đối chứng đi qua đúng: chủ hợp lệ 200 · luồng chủ cấp mã · verifier đúng đổi 200)*: không token · token rác · hết hạn · `aud` sai · `aud` thêm `/` · email ngoài danh sách *(thường + HOA)* · token `rt`/`cid`/`st` dùng làm access *(chéo loại)* · khoá ký khác · JWT `alg=none` · JWT HS256 cùng khoá · token Google trần · phạm vi rỗng · `Origin` lạ · `Host` lạ · token trong query · `iss` Google lạ · PKCE thiếu · PKCE `plain` · verifier sai · verifier rỗng · mã dùng lại · mã của client khác · refresh của client khác · refresh sau khi gỡ email · access sau khi gỡ email · refresh làm access · redirect lạ ×4 *(https lạ · http lạ · `localhost@evil` · đuôi `claude.ai.evil`)* · `authorize` redirect lạ · `resource` lạ. *(Lần đo đầu có 1 "lọt" `X34`: hai client cùng metadata ⇒ cùng `client_id` — lỗi bài đo, đã sửa dùng hai tên khác ⇒ 400.)*

## 3 · Công cụ *(kho `fls_test`)*
`liet_ke_bang` khớp `count(*)` **27/27** bảng, lệch **0**; mô tả 208 cột; cột *email* **0/208** · `Email Address` trong `tho` **0/14** dòng PM *(mẫu số 14 ≠ 0 — Đ3)*; `truy_van_doc` đếm run mẫu = 3; `liet_ke_tuyen` **31**; `cong` trả khoá `cong·dat·khong_dat·chua_do_duoc`. `goi_tuyen`: `cong_cu.py:298` gọi `HAM[t.ham]` *(grep `fls/mcp`: 1 chỗ)*, ⛔ SQL `fls_itl` trong `fls/mcp` *(đếm 0)*.

## 4 · `10_mcp.sh` *(gcloud GIẢ)*
Tham chiếu **39/39 ĐẠT** · 55 lệnh gcloud · email chủ ở argv **0** · bí mật ở argv/log **0** · lệnh ngoài `fls-*` **0** · `delete/remove/set-iam-policy/update` **0** · `--condition=None` **0**, binding có điều kiện **1** *(`cloudsql.client` chỉ `fls-staging`)*. BÁO CÁO ĐỎ **8/8** *(`mong` hai chiều: thừa — SA thêm `editor` mức dự án *(2 vs 1)* · SA đọc `jwt`; thiếu/sai — `aud` sai 200 · số bảng 0 · email rò 1/5 · không token 200 · INSERT lọt · người ngoài 200)*, mỗi ca ĐỎ **đúng mục**.

## 5 · Nhật ký
`FLS_MCP_GOI` đủ 6 trường *(ai · công cụ · băm SQL 16 hex · số dòng · ms · kết quả)*, ⛔ nội dung — bài Dev xanh *(146/146)*; đo thêm: người ngoài ⇒ `ai=null`.

## 6 · Đột biến — 13 chỗ KHÁC bảng Dev *(chạy `tests/mcp` + 150 bài của KIỂM; hoàn nguyên sau mỗi lần)*
**10/13 bị bắt:** bỏ họ `pg_*advisory*` *(3 đỏ)* · bỏ `iss` Google *(1)* · bỏ `email_verified` *(1)* · bỏ kiểm `typ` *(2)* · bỏ `FOR UPDATE` *(2)* · bỏ kiểm `;` *(4)* · bỏ trần dòng *(1)* · bỏ chặn `U&` *(vòng lặp vô hạn ⇒ treo >90 s — bị bắt bằng hạn giờ)* · bỏ trần byte *(1)* · refresh ⛔ kiểm `cid` *(1)*. **3 sống — đều là lớp dự phòng:** bỏ hạn `exp` access *(SDK `bearer_auth.py:71` cũng kiểm)* · bỏ gắn mã↔client *(SDK `token.py:145` cũng kiểm)* · bỏ kiểm email ở `load_refresh_token` *(`exchange_refresh_token` kiểm lần hai; **gỡ cả hai ⇒ ĐỎ**)*. ⛔ sót lớp đơn.

## 7 · Cổng
| Lệnh | Mong | Đo |
|---|---|---|
| `--duong-nen --cong 5446` *(một mình, một lần)* | 28 = 28 · web 3 = 3 | **28 = 28** *(XFAIL 2 = 2 · thêm 0 · bớt 0)* · chạy 5535 · `12 failed · 5507 passed · 2 xfailed · 14 errors` · web **3 = 3** *(690 bài)* · KẾT ĐẠT |
| `tests/mcp` + `test_10_mcp` | 146 | **146 passed** |
| `kiem_tai_lieu` | ĐẠT | 548 file · 3196 bảng · 1002 ô ngày · 104 mã QĐ — ĐẠT |
| `lint-imports` | 11 kept | `11 kept, 0 broken` |
| `quet_pii_repo` | 0 | `0 chỗ số TK cá nhân · 0 tệp` |
| `git status --porcelain` sau đường nền, trước phiếu | 0 | **0** dòng *(sau đó chỉ 2 tệp: phiếu này + sổ)* |
