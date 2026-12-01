# LÁT 02/12 — luật chung cho 4 làn (WO-415 · WO-419 · WO-423 · WO-427)

> Orchestrator = phiên `session_015KvjqM1x8KQUwywqYDqfCD` (chủ 01/12: *"Phiên này là phiên điều phối chính"*). Chủ duyệt D1–D7 của
> `docs/ITL/01_Orchestrator/isp-3.1/DE_XUAT_LAT_STAGING_2026-12-02.md` (đọc TRỌN §0–§5 trước khi code).
> Mục tiêu: **02/12 08:30 giờ VN** chạy trọn trên staging: tải TỆP GỐC → A1 đề xuất ánh xạ → người duyệt → MÃ chuẩn hoá về RI →
> `chay_ri_thang` (engine + A1→A4) → tải `ITL_ADJUST` (A–R = ITL raw · S–AT = Mapping) + `CCR`.

## Nền · nhánh · máy

| | |
|---|---|
| Nền | `origin/claude/bold-galileo-zukpaf-isp/NEN` (gộp Q1 + CHUOI + N0 + hợp đồng `fls/nap_csv/khuon_anh_xa.py`) |
| Nhánh làn | `isp/<ID>` → push `isp/<ID>:refs/heads/claude/bold-galileo-zukpaf-isp/<ID>` (⛔ nhánh khác · ⛔ force · ⛔ PR) |
| Cụm PG | `bash tools/dung_moi_truong_isp.sh --cong <cổng làn>` — A 5434 · B 5435 · C 5436 · D 5437. LUÔN `export PG_DSN=… PG_DSN_TEST=… PYTHONUTF8=1` theo dòng script in ra |
| Mô hình | Sonnet 5.5 · effort high (chủ 01/12) |
| Hạn bàn giao | **22:15 UTC (05:15 VN)** — bàn giao ĐÚNG GIỜ dù dở; BG ghi rõ xong · dở · bước kế |

## Hợp đồng K1–K4 (⛔ tự sửa)
`fls/nap_csv/khuon_anh_xa.py` là hợp đồng DỮ LIỆU chung. Cần đổi ⇒ `send_message` cho orchestrator (mục Hỏi dưới), ⛔ sửa trong nhánh làn.
Tên hàm chung (mỗi làn tạo đúng hàm của mình, đúng chữ ký):

| Làn | Hàm | Chữ ký |
|---|---|---|
| A | `fls.nap_csv.chuan_hoa.chuan_hoa` | `(noi_dung: bytes, ban: dict) -> tuple[str, dict]` — CSV RI (tiêu đề = `ri_thang.LUOC_DO[ho]`), `doi_chieu` `{ket: "XANH"\|"DO", luat: [..], so_dong_goc, so_dong_ri, so_dong_rong, sigma: {...}}` |
| A | `fls.nap_csv.doi_chieu_tep.doi_chieu` | `(noi_dung: bytes, ban: dict, csv_ri: str) -> dict` — đường ĐỘC LẬP (⛔ import `chuan_hoa`/`quy_tac_dau`) |
| A | `fls.nap_csv.nhan_khuon.nhan` | `(noi_dung: bytes, ten: str, ban_da_duyet: dict[str, dict]) -> dict` `{ket ∈ KET_NHAN, ho, hang_tieu_de, van_tay_khuon, ten_cot_goc, luat, cot_khac}` |
| B | `fls.nap_csv.de_xuat_anh_xa.de_xuat` | `(noi_dung: bytes, ten: str, ky: str, ncc) -> dict` — bản K1 trạng thái `DE_XUAT`; `ncc=None` ⇒ GIẢ tất định |
| C | `fls.repo.lo_repo` | `tao_lo · them_tep · them_su_kien · doc_lo · doc_tep · luu_ban_anh_xa · ban_da_duyet` |
| D | `tools/chay_lo_goc.py` | `--lo-id N --buoc de_xuat\|chay` (đọc/ghi kho qua `fls.repo.lo_repo`) · `--thu-muc <dir> --anh-xa <json>` (dòng lệnh thuần, ⛔ kho) |

Làn chưa có hàm của làn khác ⇒ **giả lập ĐÚNG chữ ký** trong bài của mình (⛔ chép logic); orchestrator nối khi gộp.

## Luật (giữ nguyên)
`CLAUDE.md` Đ1–Đ5 · TDD (ĐỎ trước) · mỗi phép đo khai `mong` · ⛔ `docker compose down` · ⛔ giá trị thật / tên người / số TK vào repo
(tiêu đề cột thì được) · tiền là `Decimal` (⛔ float) · ⛔ tiền qua mô hình · ⛔ sửa `tests/nghiem_thu/` · ⛔ sửa sàn `MONG_PYTEST_*`
(orchestrator đặt khi gộp — sàn là MỨC TỐI THIỂU nên bài mới ⛔ làm đỏ) · tuyến mới khai ở `fls/api/bang_tuyen.py` (cổng
`soi_bang_tuyen` + `kiem_bang_tuyen`) · màn theo luật ký hiệu (`tests/web/test_luat_ky_hieu_man_hinh.py`).

Cổng cuối của làn: bài của làn + `lint-imports` (11 kept) + `python tools/soi_bang_tuyen.py` + `python docs/ITL/_tools/kiem_tai_lieu.py`
+ `python tools/kiem_thuyet_minh.py`. `bash tools/dung_moi_truong_isp.sh --cong <cổng> --duong-nen` MỘT lần nếu còn ≥ 35 phút trước hạn;
⛔ kịp ⇒ ghi "đường nền CHƯA chạy" trong BG (orchestrator chạy khi gộp).

## Hỏi orchestrator
Spec thiếu / mâu thuẫn ⇒ `send_message` tới `session_015KvjqM1x8KQUwywqYDqfCD`: **câu hỏi · 2–3 phương án · khuyến nghị của bạn**.
⛔ đứng chờ: làm tiếp theo khuyến nghị của bạn, ghi `GIẢ ĐỊNH` trong BG; orchestrator trả lời bằng tin nhắn (chủ đã uỷ quyền duyệt
khuyến nghị tới 07:00 VN). ⛔ AskUserQuestion.

## Bàn giao
`docs/ITL/01_Orchestrator/handoff/BG-<n>-…md`: việc đã làm · tệp · bài (số · ĐỎ trước) · đột biến chứng minh ĐỎ · cổng (lệnh + dòng KẾT
nguyên văn) · GIẢ ĐỊNH · chỗ yếu · việc dở. Commit ① mã + bài · ② BG (trailer = hai dòng của CHÍNH phiên bạn). Push.
TIN NHẮN CUỐI ≤ 15 dòng: kết luận · AC đạt/trượt · tập đỏ · sha.

## Vòng kiểm (chủ 01/12)
R1 quét TOÀN BỘ diff của làn → tệp `docs/ITL/04_Test/review/R1_LAT0212_<ID>.md` theo phương pháp `process-issues` (⛔ AP mới) →
Dev sửa → R2 CHỈ quét phần sửa của R1 → ĐẠT ⇒ orchestrator gộp.
