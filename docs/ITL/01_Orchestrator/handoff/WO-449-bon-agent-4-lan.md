# WO-449 — Dựng 4 agent theo rules v2 (4 làn song song: 4A1 · 4A2 · 4A3 · 4A4)

| | |
|---|---|
| **Trạng thái** | `MO` — 02/12 08:55 UTC |
| **Phát bởi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` · chủ 02/12: *"duyệt khuyến nghị, ghi v2 và giao 4 làn."* |
| **Đích** | `docs/ITL/01_Orchestrator/isp-3.1/BON_AGENT_RULES_v2_2026-12-02.md` — ĐỌC TRỌN. Mỗi việc dưới đây trỏ mã rule ở đó |
| **Hợp đồng** | `fls/agent/hop_dong_4a.py` (DỮ LIỆU, ⛔ tự sửa — hỏi orchestrator) + bảng chữ ký hàm §1 |
| **Nền** | `origin/claude/bold-galileo-zukpaf` (sha orchestrator ghi trong prompt) |
| **Nhánh** | `isp/4A1` … `isp/4A4` → push `refs/heads/claude/bold-galileo-zukpaf-isp/4A<n>` (⛔ force · ⛔ PR · ⛔ nhánh khác) |
| **Cụm PG** | `bash tools/dung_moi_truong_isp.sh --cong <cổng>` — 4A1 5434 · 4A2 5435 · 4A3 5436 · 4A4 5437 |
| **Dải phiếu** | 4A1 `BG-450` · R1 `KQ-451` · R2 `KQ-452` — 4A2 `BG-453` · `KQ-454` · `KQ-455` — 4A3 `BG-456` · `KQ-457` · `KQ-458` — 4A4 `BG-459` · `KQ-460` · `KQ-461`. Số trống kế **462** |
| **Hạn bàn giao** | ~~16:00 UTC~~ ⇒ **18:30 UTC (01:30 VN 03/12)** — dời 02/12 13:25 UTC bù ~2 giờ 24 phút cả cụm dừng vì hết hạn mức (429, ~10:57–13:21 UTC); bàn giao ĐÚNG GIỜ dù dở |
| **Mô hình** | Sonnet 5.5 · effort high (D9) |

## 0 · Đọc trước (mọi làn)
`CLAUDE.md` (Đ1–Đ5) · rules v2 · `fls/agent/hop_dong_4a.py` · `fls/nap_csv/khuon_anh_xa.py` · `docs/ITL/01_Orchestrator/handoff/LAT-0212-luat-chung.md`
(luật chung, áp nguyên trừ phần đã đổi ở đây) · `LAT-0212-mau-R1-R2.md` · `docs/ITL/02_BA/Artifacts/FLS-Process-PM-den-ITL.md` chặng 3 · 6 · 7 · §6.
Script AS-IS đã đọc: mô tả + mã nguyên văn ở sổ `[FS2] PD Now – Logic & Rules script (Claude 1311)` (thư mục Drive chủ gửi 02/12, SA đọc được) —
cột 113 LOGIC · 114 CONFLICT · 116 mã. Làn cần mã nguyên văn của bước nào thì đọc bằng SA, CHỈ cột đó, qua hàm canh in.

## 1 · Chữ ký hàm chung (mỗi làn tạo đúng hàm của mình; làn khác GIẢ LẬP đúng chữ ký, ⛔ chép logic)
| Làn | Hàm / công cụ | Chữ ký |
|---|---|---|
| 4A1 | `fls.nap_csv.chuan_hoa.chuan_hoa` | `(noi_dung: bytes, ban: dict) -> tuple[str, dict]` — CSV RI tiêu đề = `hop_dong_4a.RI_*` của họ; `doi_chieu` thêm `dong_bo` · `ngoai_ky` · `va_cham` · `tien_am` · `ref_rong` · `ft_ngay` (số đếm + Σ) |
| 4A1 | `fls.nap_csv.khuon_anh_xa` | `PHIEN_BAN_LUOC_DO = 2`; `KHOA_COT` thêm `dang_so` (∈ `hop_dong_4a.DANG_SO`, chỉ cho phép `SO` và cột tiền). Bản v1 ⇒ `nhan` trả `KHUON_MOI` (người duyệt lại) |
| 4A2 | `fls.agent.a2_itl_raw.dung_itl_raw` | `(ri: dict[str, list[dict]], mapping_master: dict[str, str], ky: str) -> dict` khoá `l1` · `l1_nguon` · `hang_cho` · `h1000` · `plt` · `dem` (hàng theo `hop_dong_4a.COT_*`) |
| 4A3 | `fls.agent.a3_luat.de_xuat` | `(kq_a2: dict, luat: list[dict], khoa_bam: bytes, ncc=None) -> dict` khoá `de_xuat` (hàng `COT_DE_XUAT`) · `hang_cho` · `dem` |
| 4A3 | `fls.repo.luat_repo` | `luu_luat · doc_luat(khoi=None, trang_thai=None) · duyet(ma, actor) · tu_choi(ma, actor) · ha(ma, ly_do)` — chỉ-thêm trên `fls_cau_hinh_ban` bảng `IX.LUAT:<khối>` |
| 4A4 | `fls.agent.a4_soat.soat` | `(doi_chieu_a1: dict, kq_a2: dict, kq_a3: dict, ncc=None) -> dict` khoá `bat_thuong` · `sua` · `itl_adjust` · `itl_adjust_nguon` · `ccr` · `hd1` · `bao_cao` |
| 4A4 | `tools/chay_4a.py` | `--thu-muc <RI> --ky YYYY-MM --ra <dir> [--that --mo-hinh sonnet]` — gọi A2 → A3 → A4, ghi `hop_dong_4a.TEP_RA`; `tools/chay_lo_goc.py --buoc chay` gọi nó thay `chay_ri_thang` |

`fls.agent.*` ⛔ import `fls.db` · `fls.repo` · `fls.api` · `fls.web` (bài `tests/agent/test_skill_tang.py`); I/O kho đi qua `tools/` hoặc `fls.repo`.

## 2 · Làn 4A1 — Agent 1 (A1-01 … A1-17) · cổng 5434
1. Gộp vào nhánh làn: `claude/bold-galileo-zukpaf-isp/A0212` (`0e28084`, dạng số theo cột — R2c còn 2 đột biến sống: bổ bài cho chúng TRƯỚC) và WIP `WO-431`: `…-isp/B0212` (`5d693ae`) · `…-isp/C0212` (`e7370f3`, 14 bài ĐỎ cố ý) · `…-isp/D0212` (`bcb9b77`) — đọc `WO-431-…md` + BG của chúng; hoàn tất A1-01 (chọn họ).
2. **A1-04**: RI `Tài khoản` = nguyên Source; `Mã TK` = REGEX; `Sổ`. Sửa `MAU_TRICH`/bản đề xuất đang ghi REGEX vào `Tài khoản`. Bài: tệp tổng hợp 2 Source khác nhau cùng Mã TK.
3. **A1-05a…d**: `dang_so` trong bản ánh xạ (`khuon_anh_xa` v2), đề xuất suy cả cột, đọc theo dạng đã duyệt, ra một dạng RI.
4. Họ mới `cash` · `pe` · `pi` + đổi họ `bank`/`p100`/`h1000`/`plt` sang `hop_dong_4a.RI_*` (A1-01 · A1-09 · A1-10 · A1-11); đo tiêu đề thật bằng SA (hàng tiêu đề, qua hàm canh) cho cột `[GIẢ THUYẾT]`.
5. A1-06 · A1-07 · A1-14 · A1-15 · A1-16 · A1-17 vào `doi_chieu` (số đếm + Σ, ⛔ giá trị).
6. **A1-13 màn Giao dịch** (`fls/web/tep/` + tuyến ở `fls/api/bang_tuyen.py` + thuyết minh nút + luật ký hiệu).
Ưu tiên khi thiếu giờ: 2 → 3 → 4 → 1 → 5 → 6.

## 3 · Làn 4A2 — Agent 2 (A2-01 … A2-11) · cổng 5435
1. `fls/agent/a2_itl_raw.py` dùng lại `fls/adapters/pm_join.py` (⛔ chép); khoá dòng A2-01 (Cash `#n`); ghép tới `ID PMLine` (A2-02); B nhiều HD ⇒ hàng chờ (A2-03); Payee hai đường (A2-04); PI (A2-05); LE + AK (A2-06); Classifying (A2-09); `R-A2-LE` (A2-10); cờ PM ≠ Approve (A2-11).
2. **H1000** (A2-07) và **PLT** (A2-08: n cố định theo (ngày, `khoa_ghep`); RATE qua `fls/bao_cao/phan_bo.py`).
3. Bài parity: L1 tháng 9/2026 dựng từ RI ⇔ L1 AS-IS từng ô H…AL trên ảnh repo (`tests/fixture/` — ⛔ đọc ADJUSTED sống); mọi ô lệch phải thuộc danh sách "khác AS-IS" có tên.
Ưu tiên: 1 → bài parity → 2.

## 4 · Làn 4A3 — Agent 3 (A3-01 … A3-10) · cổng 5436
1. `fls/repo/luat_repo.py` (A3-01) + `tools/nap_luat_kt.py` nạp 447 rule từ `ung_vien_kt{1,2,3}.json` (nhánh `…-isp/KT1` `749667e` · `KT2` `618a152` · `KT3` `0cbbef0` — gộp 3 nhánh này vào nhánh làn TRƯỚC) ở `DE_XUAT` (A3-02).
2. `fls/agent/a3_luat.py`: đặc trưng + băm (A3-03, cùng phép `WO-443` §2; bài chéo `bam("FLS-KIEM-BAM")`) · chuỗi ①…⑥ (A3-04) · `K±n` (A3-08) · PLT/H1000 (A3-09). Mô hình: `fls.agent.mo_hinh` hiện có; `ncc=None` ⇒ GIẢ tất định.
3. A3-07 đo lại rule + A3-10 loại dòng AUDIT FALSE (đọc từ ảnh repo).
4. **Màn duyệt rule** (A3-06) + **màn duyệt đề xuất** Nhận/Sửa/Bỏ (A3-05) + tuyến API.
Ưu tiên: 1 → 2 → 4 → 3.

## 5 · Làn 4A4 — Agent 4 + chuỗi chạy + staging (A4-01 … A4-15) · cổng 5437
1. `fls/agent/a4_soat.py`: A4-01 … A4-10 · A4-13 … A4-15 bằng mã; V1/V2 (A4-11) — mô hình KHÁC A1–A3 (`fls/agent/chuoi.kiem_a4_khac_mo_hinh`); HD1 (A4-12) trên ảnh `tests/fixture/itl_ledge_adjustment_song_20261123.json` nối `khoa_ghep`.
2. `tools/chay_4a.py` + nối vào `tools/chay_lo_goc.py --buoc chay` (giữ đường `chay_ri_thang` sau cờ cũ cho tới khi chủ bỏ).
3. Xuất `ITL_ADJUST` (A–R + 7 khối × Classifying/Manual/MID/Final) · CCR daily (A4-07, theo `Mã TK`) · BAO_CAO (chỉ số đếm).
4. Staging: script cho CHỦ chạy (Cloud Shell, ⛔ Claude vào GCP): tạo secret `FLS_KHOA_BAM_HEX` (chủ tự tính khoá từ khoá SA trên máy chủ — công cụ in khoá CHỈ chạy khi `FLS_KT_CHO_TRA=1`) + nạp vào Job `fls-staging-lo`; khối lệnh deploy theo mẫu `LAT-0212-deploy-staging.md`.
Ưu tiên: 1 → 2 → 3 → 4.

## 6 · Luật · cổng · vòng kiểm
- `LAT-0212-luat-chung.md` §"Luật" nguyên văn (TDD ĐỎ trước · đột biến chứng minh ĐỎ · tiền `Decimal` · ⛔ tiền qua mô hình · ⛔ sửa `tests/nghiem_thu/` · ⛔ sửa sàn `MONG_PYTEST_*` · ⛔ `docker compose down` · tuyến mới ở `bang_tuyen` · luật ký hiệu màn).
- **Riêng tư (C-04):** phiên nào đọc SA ⇒ MỌI lệnh in qua hàm canh TỪ LỆNH ĐẦU; lỡ in giá trị ⇒ báo orchestrator ngay + ghi BG (⛔ chép lại). ⛔ giá trị ô / số TK / tên người / Số CT thật vào repo — kể cả trong bài (dữ liệu bịa rõ ràng).
- Cổng cuối làn: bài của làn + `.venv/bin/lint-imports` (11 kept) + `python tools/soi_bang_tuyen.py` + `python docs/ITL/_tools/kiem_tai_lieu.py` + `python tools/kiem_thuyet_minh.py`; `--duong-nen` MỘT lần nếu còn ≥ 35 phút trước hạn, ⛔ kịp ⇒ ghi "đường nền CHƯA chạy".
- Bàn giao `BG-<n>`: việc · tệp · bài (số · ĐỎ trước) · đột biến · cổng (lệnh + dòng KẾT nguyên văn) · GIẢ ĐỊNH · chỗ yếu · việc dở. Commit ① mã + bài · ② BG (trailer = hai dòng của CHÍNH phiên). Push. `send_message` orchestrator: "BG-<n> xong @ <sha>" + ≤ 15 dòng.
- Vòng kiểm: R1 toàn diff làn → sửa → R2 chỉ phần sửa (`LAT-0212-mau-R1-R2.md`, tệp `docs/ITL/04_Test/review/R{1,2}_4A_<làn>.md`) → ĐẠT ⇒ orchestrator gộp.
- Hỏi: spec thiếu/mâu thuẫn ⇒ `send_message` tới `session_015KvjqM1x8KQUwywqYDqfCD`: câu hỏi · 2–3 phương án · khuyến nghị; ⛔ đứng chờ (làm theo khuyến nghị, ghi GIẢ ĐỊNH); ⛔ AskUserQuestion.
