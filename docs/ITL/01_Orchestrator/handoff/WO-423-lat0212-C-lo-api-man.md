# WO-423 — Lát 02/12 · Làn C · Lô chỉ-thêm + API + màn `man_lo.js` (T2 · T3 · AX4 · AX6 · T4 · AX8 · AX9 · J3 · O3 — rút)

| | |
|---|---|
| **Trạng thái** | `MO` — 01/12 19:30 UTC |
| **Phát bởi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhận** | `fls-dev` làn BE→FE — Sonnet 5.5 · effort high · nhánh `isp/C0212` → `claude/bold-galileo-zukpaf-isp/C0212` · cổng PG **5436** |
| **Dải phiếu** | `BG-424` · `KQ-425` (R1) · `KQ-426` (R2) |
| **Đọc trước** | `LAT-0212-luat-chung.md` · `fls/nap_csv/khuon_anh_xa.py` · `fls/api/cua.py` (thẻ → `actor` Q1 → `bang_tuyen.tim` → `HAM[...]`; `THAN_TOI_DA = 64 KiB`) · `fls/api/bang_tuyen.py` · `fls/api/xu_ly.py` · `tools/staging/app/cong_iap.py` (`THAN_TOI_DA = 1 MiB`; JWT/phiên kiểm TRƯỚC khi đọc thân — `STG-WEB-R1-05`) · di trú `0027_cau_hinh_chi_them.sql` · `0028_ket_qua_agent.sql` · `0029` (CHUOI) · `fls/web/tep/ung_dung.js` · `goi_cua.js` · `man_agent.js` (khuôn màn gần nhất) |

## Việc — BE TRƯỚC (bắt buộc), màn SAU
1. **Di trú `0030_lo.sql`** — `fls_lo` (lo_id · ky · actor · luc) · `fls_lo_tep` (tep_id · lo_id · vai ∈ `VAI_TEP` · ten · sha256 · kich_thuoc · noi_dung bytea · actor · luc; UNIQUE(lo_id, vai, sha256)) · `fls_lo_su_kien` (sk_id · lo_id · loai ∈ `SU_KIEN_LO` · chi_tiet jsonb · actor · luc). Chỉ-thêm: trigger `BEFORE UPDATE OR DELETE` + `BEFORE TRUNCATE` như `0027`. `luc DEFAULT now()`. Quyền `tools/staging/sql/02b_phan_quyen.sql`: `fls_ghi` INSERT · `fls_doc` SELECT. Sinh lại hiện vật bằng công cụ (`CLAUDE.md` ⚠): `erd_export --write` · `sync_erd_doc` · `sinh_ban_do_tang` · `--update-golden`.
2. **`fls/repo/lo_repo.py`** — `tao_lo · them_tep · them_su_kien · doc_lo · doc_tep · luu_ban_anh_xa · ban_da_duyet`. Bản ánh xạ vào `fls_cau_hinh_ban`/`fls_cau_hinh_dong` (`bang = TIEN_TO_BANG_CAU_HINH + van_tay_khuon`, phiên bản tăng, `khoa = 'ban'`, `gia_tri` = JSON K1 có `trang_thai`) — ⛔ bảng mới.
3. **Tuyến** (khai `bang_tuyen`, hàm ở `xu_ly`): `GET /lo` · `POST /lo` `{ky}` · `POST /lo/{lo_id}/tep` `{ten, noi_dung_b64}` (trần riêng `THAN_TOI_DA_TAI_TEP` = 8 MiB CHỈ tuyến này, cả ở `cua.py` lẫn `cong_iap.py`; JWT/phiên vẫn kiểm TRƯỚC khi đọc thân) · `GET /lo/{lo_id}` (tệp + kết cục nhận + sự kiện + bản đề xuất + đối chiếu) · `POST /lo/{lo_id}/de-xuat` · `POST /lo/{lo_id}/anh-xa/{van_tay}/duyet` `{ban}` (409 khi đối chiếu thử ĐỎ) · `POST /lo/{lo_id}/chay` (409 khi còn tệp `KHUON_MOI`/`DO`) · `GET /lo/{lo_id}/tep/{tep_id}` (tải về, `text/csv`/`text/markdown`, `Content-Disposition`). `actor` = `yc.actor` (Q1). Gọi Job qua hàm TIÊM `goi_job(lo_id, buoc)` (làn D sở hữu `fls/agent/goi_job.py`; bài dùng giả) — Job ⛔ cấu hình ⇒ 503 có tên.
4. **Màn `fls/web/tep/man_lo.js`** + thẻ trong `index.html` + tuyến `'man-lo'` ở `ung_dung.js`: sáu khối của đề xuất §0 — ① Tải lô (chọn n tệp + kỳ; trình duyệt đọc tệp, gửi base64) · ② Nhận diện (bảng tệp · họ · kết cục · luật) · ③ Duyệt ánh xạ (bảng cột gốc → RI · phép · quy tắc dấu bằng chữ · Σ gốc ↔ chuẩn hoá; nút **Duyệt** khoá khi đối chiếu ĐỎ — quyết chủ D4) · ④ Chạy agent · ⑤ Tiến độ (sự kiện lô, tự làm mới 5 giây khi `CHAY`) · ⑥ Đầu ra (liên kết tải ITL_ADJUST · NGUON · CCR · BAO_CAO). Lỗi qua `goi_cua.js`; ⛔ gửi `actor`.

## AC
- **AC-C1** di trú áp được trên cụm sạch; UPDATE/DELETE/TRUNCATE ⇒ lỗi (bài PG); `pg_verify` khớp.
- **AC-C2** mỗi tuyến ≥ 1 bài 2xx + 1 bài lỗi có tên; thân 8 MiB + 1 byte ⇒ 413; tuyến khác vẫn 64 KiB.
- **AC-C3** `duyet` khi đối chiếu ĐỎ ⇒ 409 + luật; `chay` khi còn `KHUON_MOI` ⇒ 409.
- **AC-C4** bài web headless (khuôn `tests/web/`): tải 2 tệp GIẢ → thấy nhận diện → duyệt → chạy (Job giả) → thấy liên kết tải. Luật ký hiệu xanh.
