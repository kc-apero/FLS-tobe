-- ══════════════════════════════════════════════════════════════════════════════════════════
--  STAGING bước 02 · phần (b) — CHẠY BẰNG `fls_admin` (chủ kho), SAU `pg_migrate`
-- ══════════════════════════════════════════════════════════════════════════════════════════
--  Biến psql (truyền `-v`): ghi · doc · so (= `fls_itl`) · so_di_tru (= `fls_migration`)
--
--  ⭐ NGUYÊN TẮC: **không cấp thừa rồi thu lại** cho cả kho — cấp từng nhóm, nhóm chỉ-THÊM thu
--  riêng. Và ⛔ KHÔNG `ALTER DEFAULT PRIVILEGES`: bảng mới do di trú sau thêm vào sẽ ⛔ thấy với
--  `fls_ghi`/`fls_doc` cho tới khi chạy LẠI bước 02 — vỡ về phía AN TOÀN, và BÁO CÁO báo ĐỎ
--  ngay (“bảng thiếu quyền ≠ 0”) thay vì để một bảng append-only mới được cấp UPDATE trong im lặng.
--
--  Chạy lại được (GRANT/REVOKE idempotent).
\set ON_ERROR_STOP on

-- ── 0 · gỡ sạch quyền cũ của hai vai ứng dụng rồi cấp lại — để chạy-lại ⇒ quyền = ĐÚNG khai báo,
--        ⛔ cộng dồn với một lần chạy sai trước đó (vd ai đó từng `GRANT UPDATE ON fls_itl`).
REVOKE ALL ON ALL TABLES    IN SCHEMA public FROM PUBLIC, :"ghi", :"doc";
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC, :"ghi", :"doc";
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO :"ghi", :"doc";

-- ── 1 · fls_doc — chỉ ĐỌC: SELECT trên mọi bảng/view/sequence (view nằm trong "ALL TABLES")
GRANT SELECT ON ALL TABLES    IN SCHEMA public TO :"doc";
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO :"doc";

-- ── 2 · fls_ghi — đường GHI của ứng dụng
--   2a · DML trên mọi bảng/view …
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO :"ghi";
--   2b · … TRỪ sổ `fls_itl`: CHỈ-THÊM (`INV-I08`; trigger `INV-I03` chặn thêm một lớp ở dòng đã
--        `raw_frozen`). Thu UPDATE/DELETE ở tầng QUYỀN: một câu UPDATE lạc vào bị từ chối TRƯỚC
--        khi trigger kịp xét. (⛔ TRUNCATE: `GRANT … ALL` không cấp nó, nhưng thu cho rõ.)
REVOKE UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE :"so" FROM :"ghi";
--   2c · … và sổ di trú `fls_migration`: ứng dụng ⛔ có lý do sửa lịch sử di trú ⇒ chỉ ĐỌC.
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON TABLE :"so_di_tru" FROM :"ghi";
--   2c' · … và hai sổ KẾT QUẢ AGENT (`WO-383`, di trú `0028`): CHỈ-THÊM như `fls_itl` — bộ đẩy
--        `tools/staging/day_ket_qua_agent.py` chỉ INSERT; trigger `fls_chan_sua_agent` chặn thêm một lớp.
--        Tên GÕ thẳng (⛔ biến psql): hai bảng do di trú tạo, bước 02 chạy SAU `pg_migrate` ⇒ luôn có.
REVOKE UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE fls_agent_vong, fls_agent_goi FROM :"ghi";
--   2c'' · … và hai sổ KẾT QUẢ CHUỖI (`WO-387`, di trú `0029_ket_qua_chuoi`): CHỈ-THÊM như `fls_itl` — job
--        `fls-staging-chuoi` chỉ INSERT (`fls.repo.ket_qua_chuoi.ghi_lan`); trigger `fls_chan_sua_chuoi` chặn thêm
--        một lớp. Tên GÕ thẳng (⛔ biến psql): hai bảng do di trú tạo, bước 02 chạy SAU `pg_migrate` ⇒ luôn có.
REVOKE UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE fls_chuoi_lan, fls_chuoi_cong FROM :"ghi";
--   2c''' · … và ba sổ LÔ TỆP GỐC (`WO-423`, di trú `0030_lo`): CHỈ-THÊM như `fls_itl` — `fls_ghi` INSERT + SELECT (tuyến `POST /lo*` ·
--        Job `fls-staging-lo`), `fls_doc` chỉ SELECT (đã có ở mục 1); trigger `fls_chan_sua_lo` chặn thêm một lớp. Tên GÕ thẳng
--        (⛔ biến psql): ba bảng do di trú tạo, bước 02 chạy SAU `pg_migrate` ⇒ luôn có.
REVOKE UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE fls_lo, fls_lo_tep, fls_lo_su_kien FROM :"ghi";
--   2d · sequence (cấp `itl_id`…): dùng được
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO :"ghi";
