# KQ-402 — R2 cuối `Q1` *(`WO-399` · `BG-400` vòng sửa sau `KQ-401`: `actor` = tên tài khoản `/login` · ISP v3.2.2 Step 16)*

| | |
|---|---|
| **Thuộc** | `BG-400` §"Vòng sửa sau R1" · `WO-399` · R1 = `KQ-401` |
| **Phán quyết** | **`ĐẠT`** — **0 CHẶN · 0 NÊN SỬA · 5 GHI NHẬN mới** *(`Q1-R2-01…05`; sổ `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.2_Q1.md` v0.2)*. **R1 đóng 7/9** *(`-01` CHẶN · `-02` NÊN SỬA · `-03` · `-04` · `-05` · `-07` · `-08` — mỗi cái có bài ĐỎ dưới đột biến của R2)*; còn `-06` *(R2 phán: cần một dòng AC/AP ⇒ `Q1-R2-04`, ⛔ cần mã)* và `-09` *(chờ máy có sổ thật)* |
| **Kiểm bởi** | `fls-test` *(phiên cloud · cụm PG **5447**)* · 2026-11-30. ⚠ Phiên bị ngắt giữa chừng ở hạn mức 5 giờ; container khởi động lại ⇒ cụm 5447 tắt ⇒ dựng lại bằng `tools/dung_moi_truong_isp.sh --cong 5447`; **mọi số dưới đây là số đo của phiên này** *(không số nào chép từ `BG`/`KQ-401`)* |
| **Kiểm ở** | `isp/Q1` @ `58ed4ba` *(mã vòng sửa `8b03fb7`, gộp `78b7a29`)* **gộp thử** vào nhánh làm việc `claude/bold-galileo-zukpaf` @ `b37e9fd` ⇒ cây `thu/Q1` *(merge `924a018`, ⛔ commit)* |
| **Chạm** | `KHONG_CHAM` — ⛔ GCP thật · ⛔ kho thật `5433` · ⛔ mật khẩu/băm/email thật *(JWT IAP · JWKS · Secret Manager: GIẢ)*. Dò + đột biến chạy NGOÀI repo *(bản sao `git archive` ở scratchpad; `diff -r` sau khi trả nguyên = 0 khác biệt, 19/19 lần)* |

## Kết luận một dòng
**Giả mạo `actor` — KHÔNG được**, ở cả hai chặng: *(i)* cửa BẬT `tai_khoan_phien` giờ **⛔ nghe ngoài loopback ngay lúc dựng** *(210 ca địa chỉ × kiểu bật + 21 ca CLI, không ca nào lọt)*; *(ii)* **37 kiểu header giả** qua cổng THẬT → cửa THẬT → kho TEST ⇒ **31 hàng, 31/31 `actor` = tên phiên, 0 hàng giả**. Hai chỗ bài còn hở nhưng mã THẬT đúng *(`Q1-R2-01` · `-02`)*, một lối vòng nội bộ không có đường thật *(`Q1-R2-03`)* — cả ba GHI NHẬN.

## 1 · ⭐ Câu hỏi bảo mật *(Đo trước, kết luận sau)*
| # | Kiểm | Đo được *(nhãn · mẫu số)* | Kết luận |
|---|---|---|---|
| **(1)** | `Q1-R1-01` CHẶN đóng chưa — `dung_may` ⛔ chạy khi cầu nối BẬT mà nghe ngoài loopback | **Hàm trực tiếp:** **30** dạng địa chỉ *(`0.0.0.0` · `""` · `::` · IP LAN thật `192.0.2.2` của máy này · tên máy `vm` · `example.com` · `localhost.localdomain` · `localhost.` · `LOCALHOST` · `127.0.0.2` · `127.1` · `::ffff:127.0.0.1` · `[::1]` · có dấu cách/xuống dòng · `127.0.0.1:8088` · `None` · `bytes` · `list`…)* × **7** kiểu bật *(`True` · `1` · `"1"` · `"yes"` · `"false"` · `[0]` · `object()` — mọi giá trị truthy)* = **210** ca ⇒ **196** `RuntimeError` có `tai_khoan_phien` · **14** còn lại = `localhost` ×7 *(sinh từ `getfqdn()` của máy này; ∈ `LOOPBACK` ⇒ dựng được là ĐÚNG)* + `list` ×7 *(`TypeError` không băm được — vẫn từ chối)*; đối chứng dương `127.0.0.1` · `localhost` dựng được. **CLI thật** `tools/chay_cua.py`: **7** địa chỉ *(`0.0.0.0` · IP LAN · tên máy · `::` · `""` · `192.0.2.7` · `LOCALHOST`)* × **3** đường bật *(cờ `--tai-khoan-phien` · biến `FLS_CUA_TAI_KHOAN_PHIEN=1` · cờ + `--cho-ghi --cho-web`)* = **21/21** thoát `rc=1` trong ≤ 8 s *(14 ca lời lỗi nêu `tai_khoan_phien`; 7 ca có `--cho-web` bị `kiem_phuc_vu_tep` cũ chặn trước — cùng `LOOPBACK`)*; đối chứng dương `127.0.0.1` + cờ ⇒ CHẠY. Biến `FLS_CUA_TAI_KHOAN_PHIEN` ∈ `{true, yes, 01, " 1", 0, ""}` ⇒ cờ TẮT *(chỉ đúng `"1"` bật — đóng đúng chiều: cửa TẮT ⇒ header từ cổng bị 400 — bài `…KHONG_bat_co…400` ghim)* | **ĐÓNG.** Đột biến **7/7 ĐỎ** *(mục 2: N01a…g)*. Lối vòng = dựng thẳng `cua._May` · tên `localhost` bị ánh xạ ra IP LAN *(đo trong namespace riêng, cần root)* ⇒ `Q1-R2-03` |
| **(2)** | Giả mạo qua CỔNG — mong **0** hàng actor giả | **37 kiểu** *(R2 tự viết, byte thô qua `socket`)*: tên header chuẩn · thường · HOA · lặp 2 · lặp 3 khác hoa-thường · cách/tab trước `:` · **gạch dưới ×3** · **gập dòng obs-fold ×3** *(cách · tab · gập vào `Accept`)* · `\r` trần · `\n` trần giữa giá trị · **`\n␠` · `\r␠` · `\r⇥` gập** · **VT · FF · FS · NEL · U+2028** giữa giá trị · `Connection: close, X-FLS-Tai-Khoan` · rỗng + lặp · `X-FLS-Actor`/`Nguoi-Ky`/`Tai-Khoan-2` · tiền tố giống `X-FLS-Tai-Khoanx`/`XX-FLS-…` · `Forwarded`/`X-Forwarded-For`/`X-HTTP-Method-Override`/`X-Original-URL` · `Tai-Khoản` Unicode · NUL trong tên · `Transfer-Encoding` identity/`chunked`/`␠:` · **`Content-Length` lặp + yêu cầu thứ hai GÀI TRONG THÂN** · **pipeline 2 yêu cầu một lần ghi** · URI tuyệt đối · `%0d%0a` ở query + 1 ca đối chứng dương *(header sạch)*. Đi **cổng THẬT** *(tiến trình riêng, JWKS + SM GIẢ)* → **cửa THẬT** `tai_khoan_phien=True` + ghi thật → kho TEST. Bằng chứng = hàng `fls_adjustment` | **`mong` 0 ⇒ đo 0.** **29** kiểu tới kho + đối chứng + yêu cầu thứ hai của pipeline = **31** hàng *(mẫu số ≠ 0, `Đ3`)*: `actor = tên phiên` **31/31** · `actor ≠ tên phiên` **0** · chứa `Forged` **0**. **8** kiểu bị chặn trước kho: gập dòng ×6 ⇒ **400** `FLS-HEADER-GAP-DONG` · `chunked` ⇒ **411** · `Content-Length` lặp + thân gài ⇒ **400** *(thân JSON hỏng; yêu cầu gài ⛔ chạy — 0 hàng giả)* |
| **(3)** | `-02` · `-08` · `-04` · `-05` · `-07` đóng chưa | xem mục 2 *(đột biến)* và dòng `-08` bên dưới | **ĐÓNG cả 5** — mỗi cái có ≥ 1 bài ĐỎ dưới đột biến của R2 |
| **(4)** | `-06` *(phạm vi chỉ chuỗi `/login`)* — cần dòng AP/AC? | `grep` *"đường VM"* ở `docs/ITL/02_BA` = **0** hit; *"chỉ chuỗi"* = **1** hit KHÔNG liên quan *(`PD-Now-Con-Voi-va-Giai-Doan.html:299`, nghĩa khác)*; cả hai ở `WO-399` = **0**; AP v3.2.2 `:1173` ghi C4 *"một tài khoản chung"* mà ⛔ nêu đường nào; giới hạn chỉ sống ở `BG-400` §6 + chú thích `vao_cloud_run.sh:27`. ISP Goal `:1180` nói *"từ phiên `/login`"*, Q1-3 `:1203` viết không điều kiện | **CẦN một dòng ở AC Q1-3 + AP §4.5.4.4** *(⛔ cần mã; ⛔ chọn phương án (b) "cửa NO khi `sub` có `@`" — phá đường kiểm thử của chủ)* ⇒ `Q1-R2-04`, GHI NHẬN gửi `fls-ba` |

**`-08` — `git grep` hai nơi, mỗi số nói nó đếm gì** *(`Đ1`)*: tên thật *(đủ chuỗi)* ở **mã + bài Q1** = `fls/api/tai_khoan_phien.py` **0** · `tests/api/test_actor_phien.py` **0** *(mẫu số 2 tệp; bài `-08` ghép hai mảnh nên chính nó ⛔ chứa)*. Ở **toàn cây gộp thử** = **28** tệp tài liệu/công cụ *(nền `454a8e3` = 25; chênh +3 = đúng `BG-400` · `KQ-401` · sổ — tài liệu của Q1 tự trích ⇒ `Q1-R2-05`)*. R2 ⛔ trích lại tên ở bất kỳ tệp nào.

## 2 · Đột biến của R2 — **19 phép · 16 CẮN · 3 SỐNG** *(bản sao `git archive` của cây gộp thử; mỗi phép chạy MỘT mình, trả nguyên, `diff -r` = 0)*
| # | Phá gì | Bài chạy | Kết quả |
|---|---|---|---|
| **N01a** | bỏ dòng gọi `kiem_tai_khoan_phien` ở `dung_may` | `-k R1_01` | **ĐỎ** — **8** *(6 `…NGOAI_loopback_…NO` + 2 CLI)* · 3 xanh *(2 dựng-được + hàm IPv6)* |
| **N01b** | cho phép riêng `0.0.0.0` | `-k R1_01` | **ĐỎ** — **4** |
| **N01c** | chỉ chặn đúng chuỗi `"0.0.0.0"` | `-k R1_01` | **ĐỎ** — **6** |
| **N01d** | chỉ kiểm khi `phuc_vu_tep is not None` | `-k R1_01` | **ĐỎ** — **8** |
| **N01e** | chỉ chặn `192.*` + `0.0.0.0` *(bản vá lười)* | `-k R1_01` | **ĐỎ** — **5** |
| **N01f** | `chay_cua.py` ⛔ đọc biến `FLS_CUA_TAI_KHOAN_PHIEN` | `-k "R1_01 or CLI"` | **ĐỎ** — **2** |
| **N01g** | `chay_cua.py` truyền `tai_khoan_phien=False` xuống `dung_may` | `-k "R1_01 or CLI"` | **ĐỎ** — **3** |
| **N02b** | M1 trung thành của R1: đọc thân TRƯỚC kiểm chế độ đọc *(đúng một lần)* | `-k "Q1_2 or R1_02"` + `test_cua_ghi_pg` + `test_cua_ghep_pg` | **ĐỎ** — đúng **4** bài mới `test_Q1_R1_02_*` · 4 xanh. *(Bản N02 thô của R2 — để lỗi `LoiCua` ⛔ bắt — cho 11 đỏ **giả**; bỏ, thay bằng N02b)* |
| **N03a** | cổng ⛔ gỡ header có `_` | `-k R1_03` | **ĐỎ** — **3** *(gạch dưới ×3)* |
| **N03b** | cổng ⛔ từ chối obs-fold | `-k R1_03` | **ĐỎ** — **2** |
| **N03c** | từ chối gập dòng chỉ kiểm `\r` | `-k R1_03` | ⛔ **SỐNG** — 13 passed ⇒ `Q1-R2-01` |
| **N03d** | từ chối gập dòng chỉ kiểm `\n` | `-k R1_03` | ⛔ **SỐNG** — 13 passed ⇒ `Q1-R2-01` |
| **N03e** | cổng ⛔ gỡ `x-fls-*` của khách | `-k R1_03` | **ĐỎ** — **3** |
| **N03f** | cửa nhận header lặp *(`len(gt) < 1`)* | `-k "LAP or R1_03 or Q1_1"` | **ĐỎ** — **1** *(`…header_LAP_hai_lan_thi_401`)* |
| **N03g** | cổng `setdefault` thay vì gán tên phiên | `-k "R1_03 or Q1_1"` | **SỐNG** — 25 passed · **tương đương** *(khách `X-FLS-*` đã bị gỡ trước ⇒ `setdefault` ≡ gán)*, ⛔ hở bài |
| **N04** | nhánh tệp tĩnh đưa header THÔ vào `phien.js` | `-k "R1_04 or R1_05"` | **ĐỎ** — **6** |
| **N05** | cửa BẬT thiếu header ⇒ rơi về `actor` đã dựng | `-k "R1_04 or R1_05"` | **ĐỎ** — **7** |
| **N07** | cổng chỉ gắn header khi ⛔ `GET` *(= M5 của R1)* | `-k R1_07` | **ĐỎ** — **1** |
| **N08** | thêm lại tên thật vào docstring `tai_khoan_phien.py` | `-k R1_08` | **ĐỎ** — **1** |

**19 phép ⇒ 16 CẮN · 3 SỐNG** *(2 hở bài thật: N03c · N03d; 1 tương đương: N03g)*. `diff -r` bản sao ↔ `git archive` sau mỗi lần trả nguyên = **0 khác biệt** *(19/19)*.

## 3 · Cổng trên cây gộp thử `thu/Q1`
| Cổng | Kết |
|---|---|
| **Gộp** | `git merge --no-ff isp/Q1` lên `b37e9fd`: xung đột **đúng 2 tệp sàn** *(`tools/dung_moi_truong_isp.sh` · `tests/test_dung_moi_truong_isp.py`)*. Giải: giữ CẢ HAI nhật ký; sàn = **thu thập thật cây gộp**. Nhánh làm việc **5710** *(đã có A204)* + 56 bài Q1 *(19 + 37)* = **5766** = `pytest --collect-only` đo **5766** ✓ *(web **690**, giữ)* |
| `pytest tests/api/test_actor_phien.py tests/test_dung_moi_truong_isp.py` | **116 passed** *(56 bài Q1 + bài ghim sàn)* trên cây đã giải xung đột |
| `bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5447` *(MỘT lần, một mình)* | **ĐẠT** — toàn bộ `12 failed, 5738 passed, 2 xfailed, 14 errors in 2018.36s (0:33:38)` ⇒ `[ĐẠT] … tập đỏ + XFAIL = đường nền: 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5766 bài (mong ≥ 5766) · skipped 0 · deselected 0` *(12 + 5738 + 2 + 14 = 5766)* · `tests/web`: `3 failed, 687 passed in 210.70s` ⇒ `[ĐẠT] … 3 = 3 node id (thêm 0 · bớt 0) · chạy 690 bài (mong ≥ 690) · skipped 0 · deselected 0`. ⚠ ĐẠT = *tập đỏ nền không đổi*, ⛔ nghĩa *mã đúng* — phần đúng của Q1 đo ở mục 1–2 |
| `lint-imports` | **11 kept, 0 broken** |
| `kiem_tai_lieu.py` | **ĐẠT** *(580 file · 3332 bảng · 1022 ô ngày · 107 mã QĐ)* *(cây thử, trước khi thêm phiếu này)*; trên `isp/Q1` + `KQ-402` + sổ v0.2: **ĐẠT** *(577 file · 3321 bảng · 1018 ô ngày · 107 mã QĐ)* |
| `soi_bang_tuyen.py` | **`✅ ban khai KHOP SQL that o ca 49 tuyen`** *(⛔ thêm tuyến)* |
| `quet_pii_repo.py` | **`[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp`** |

## 4 · Ghi nhận mới *(GHI NHẬN — ⛔ chặn gộp; vào backlog)*
- **`Q1-R2-01`** *(bài)* — hai nửa `\r` / `\n` của bộ từ chối gập dòng ⛔ có bài canh riêng: N03c · N03d SỐNG. Mã THẬT đúng *(LF trần + cách ⇒ 400 · `\r␠` ⇒ 400 · `\r⇥` ⇒ 400)*. Thêm 3 kiểu vào `BIEN_THE_TEN_HEADER`.
- **`Q1-R2-02`** *(cổng)* — chỉ `\r`/`\n` bị từ chối; VT · FF · FS · NEL · U+2028 trong giá trị **5/5 đi qua** tới cửa *(an toàn hôm nay: 0 hàng giả)* — cùng điều kiện ẩn *"cửa = `http.server`"* của `-03`. Từ chối mọi ký tự `< 0x20` trừ HTAB.
- **`Q1-R2-03`** *(mã)* — NO đứng ở `dung_may`; `cua._May(("0.0.0.0",0), …, tai_khoan_phien=True)` dựng thẳng được. Chỗ gọi thật = **1** *(`dung_may`)* ⇒ ⛔ đường đi. Lối thứ hai: `localhost` được tin THEO TÊN — với `/etc/hosts` ánh `localhost → 192.0.2.2` *(namespace riêng)* `dung_may("localhost", …)` nghe `192.0.2.2`; cần root ⇒ ngoài mô hình đe doạ. Dời NO vào `_May.__init__` và kiểm `server_address[0]` sau bind.
- **`Q1-R2-04`** *(BA)* — một dòng phạm vi ở AC Q1-3 / AP §4.5.4.4 *(xem mục 1 (4))*.
- **`Q1-R2-05`** *(tài liệu)* — `BG-400` · `KQ-401` · sổ trích tên thật *(28 tệp − nền 25 = +3)*; orchestrator quyết.

## Cho orchestrator
- **Gộp được** *(0 CHẶN · 0 NÊN SỬA)*: `git merge --no-ff isp/Q1` lên nhánh làm việc ⇒ **2 xung đột sàn** như mục 3; sàn = **thu thập thật cây gộp** *(đo 30/11 = **5766** · web **690** — đo lại nếu nhánh làm việc đã nhích)*. Công thức giải: giữ nhật ký của HAI bên, hai dòng `MONG_PYTEST_TOAN_BO=` và bài ghim `== ["…"]` cùng đặt = thu thập thật.
- Backlog: `Q1-R2-01…05` · còn mở `Q1-R1-06` *(→ `-R2-04`, BA)* · `Q1-R1-09` *(sổ thật)* · `Q1-D-01` *(làn FE)* · `Q1-D-02` *(BA-07 §5 · UAT U13)* · `Q1-D-04` *(WO K1/R2)*.
- Câu hỏi `Q-1` của Dev *(`07_link_web.sh --nguoi-ky`)*: R2 vẫn ủng hộ **bỏ ở WO K1/R2**.
