-- 0028 · KẾT QUẢ CHẠY CHUỖI BÁO CÁO (HD2 11 gói + cổng HD1) — CHỈ-THÊM (WO-387 · AC-1).
--
-- ⭐ Vì sao có hai bảng này (lời chủ 30/11): *"thao tác nạp dữ liệu và cho chạy ra báo cáo như nào?"*.
--    Tới nay "chạy chuỗi" = LỆNH `docker exec` trên VM, kết quả vào `hd2_cong.json` TRONG container VM
--    ⇒ web Cloud Run (ảnh riêng, đọc `hd2_cong.json` ĐÓNG TRONG ẢNH) ⛔ thấy. Đường "nạp → chạy → xem"
--    ĐỨT ở khâu chạy→xem. Nay: Cloud Run Job `fls-staging-chuoi` chạy chuỗi rồi GHI kết quả vào kho;
--    cửa đọc LẦN MỚI NHẤT từ kho (⛔ có ⇒ như cũ, đọc tệp, nhãn "số đóng băng repo").
--
-- ⚠ TRÙNG SỐ với `WO-383` (`0028_ket_qua_agent.sql`, nhánh `isp/KQWEB` chạy song song): repo CẤM khe
--    số (`tests/db/test_migration_runner.py::test_so_thu_tu_tang_don_khong_trung_khong_ho`) ⇒ bản này giữ
--    `0028` trên nhánh của nó; nhánh GỘP SAU đổi tên tệp của mình thành `0029` TRƯỚC khi staging áp (checksum
--    tính trên NỘI DUNG, ⛔ tên ⇒ đổi số ⛔ đổi checksum). Kho đã áp `0028` của nhánh kia ⇒ ĐỎ có tên
--    ("da ap … KHONG con trong code") — đúng: phải đánh số lại, ⛔ áp mù.
--
-- ── Ba luật (chép khuôn `0027`) ─────────────────────────────────────────────────────────────
--   ⓐ CHỈ-THÊM: trigger chặn UPDATE/DELETE/TRUNCATE; vai `fls_ghi` cũng bị THU UPDATE/DELETE ở
--      tầng QUYỀN (`tools/staging/sql/02b_phan_quyen.sql` 2c'') — hai lớp. Chạy lại = LẦN MỚI.
--   ⓑ `ma_lan_chay` UNIQUE · `(lan_id, goi)` UNIQUE — một lần chạy hai khối cùng gói là hai câu trả lời.
--   ⓒ `luc` do MÁY đặt (`DEFAULT now()`); `bat_dau`/`xong` là lúc CHẠY (máy chạy chuỗi đo).
--   Một lần = MỘT giao dịch (`fls.repo.ket_qua_chuoi.ghi_lan`): dòng lần + mọi dòng cổng, ⛔ lần cụt.

CREATE TABLE IF NOT EXISTS fls_chuoi_lan (
  lan_id bigint NOT NULL DEFAULT nextval('seq_itl_id') PRIMARY KEY,
  ma_lan_chay text NOT NULL UNIQUE,
  bat_dau timestamptz NOT NULL,
  xong timestamptz NOT NULL,
  ngon_ma text NOT NULL,
  nguoi_chay text NOT NULL,
  noi_chay text NOT NULL,
  so_goi int NOT NULL,
  so_goi_dat int NOT NULL,
  luc timestamptz NOT NULL DEFAULT now()
);
-- >>>
COMMENT ON TABLE fls_chuoi_lan IS
  'WO-387: MOT dong = MOT lan chay chuoi bao cao (HD2 11 goi + cong HD1). Chay lai = dong MOI (chi-them)';
-- >>>
COMMENT ON COLUMN fls_chuoi_lan.ngon_ma IS
  'git HEAD ngan cua ANH chay chuoi (tag anh) — so nay do bang ma nao';
-- >>>
COMMENT ON COLUMN fls_chuoi_lan.nguoi_chay IS
  'ai bam chay — HANH VI co ten (tai khoan gcloud cua nguoi chay 12, ⛔ SA)';
-- >>>
CREATE INDEX IF NOT EXISTS ix_fls_chuoi_lan_xong
  ON fls_chuoi_lan (xong, lan_id);
-- >>>
CREATE TABLE IF NOT EXISTS fls_chuoi_cong (
  cong_id bigint NOT NULL DEFAULT nextval('seq_itl_id') PRIMARY KEY,
  lan_id bigint NOT NULL REFERENCES fls_chuoi_lan(lan_id),
  goi text NOT NULL,
  dat boolean,
  tong_o bigint,
  khop bigint,
  fx_chan int,
  ly_do text NOT NULL,
  khoi jsonb NOT NULL,
  luc timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT fls_chuoi_cong_lan_id_goi_uq UNIQUE (lan_id, goi)
);
-- >>>
COMMENT ON TABLE fls_chuoi_cong IS
  'WO-387: MOT khoi ket qua cua MOT goi (WP-C2 … WP-C5c) hoac cong HD1 trong mot lan chay. `khoi` = dung khuon hd2_cong.json / voi_so_luong.json';
-- >>>
COMMENT ON COLUMN fls_chuoi_cong.dat IS
  'NULL = ⛔ do duoc (⛔ xanh) — cung luat Cong.dat';
-- >>>
COMMENT ON COLUMN fls_chuoi_cong.fx_chan IS
  'thang (yyyymm) bi D1 chan vi ty gia CHUA KY; NULL = ⛔ bi chan';
-- >>>
CREATE INDEX IF NOT EXISTS ix_fls_chuoi_cong_lan
  ON fls_chuoi_cong (lan_id, goi);
-- >>>
CREATE OR REPLACE FUNCTION fls_chan_sua_chuoi() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION
    'INV-I08: `%` la so ket qua chuoi CHI-THEM — % bi cam. Chay lai chuoi = lan MOI '
    '(tools/chay_chuoi_kho.py), ⛔ sua lan cu.',
    TG_TABLE_NAME, TG_OP;
END $$ LANGUAGE plpgsql;
-- >>>
CREATE OR REPLACE FUNCTION fls_chan_truncate_chuoi() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION
    'INV-I08: `%` la so ket qua chuoi CHI-THEM — TRUNCATE bi cam. Dung lai kho TEST '
    'thi dung fls.db.kho.dung_lai_kho_test() (duong DROP DATABASE).',
    TG_TABLE_NAME;
END $$ LANGUAGE plpgsql;
-- >>>
DROP TRIGGER IF EXISTS trg_fls_chuoi_lan_chi_them ON fls_chuoi_lan;
-- >>>
CREATE TRIGGER trg_fls_chuoi_lan_chi_them
BEFORE UPDATE OR DELETE ON fls_chuoi_lan
FOR EACH ROW EXECUTE FUNCTION fls_chan_sua_chuoi();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_chuoi_lan_chan_truncate ON fls_chuoi_lan;
-- >>>
CREATE TRIGGER trg_fls_chuoi_lan_chan_truncate
BEFORE TRUNCATE ON fls_chuoi_lan
FOR EACH STATEMENT EXECUTE FUNCTION fls_chan_truncate_chuoi();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_chuoi_cong_chi_them ON fls_chuoi_cong;
-- >>>
CREATE TRIGGER trg_fls_chuoi_cong_chi_them
BEFORE UPDATE OR DELETE ON fls_chuoi_cong
FOR EACH ROW EXECUTE FUNCTION fls_chan_sua_chuoi();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_chuoi_cong_chan_truncate ON fls_chuoi_cong;
-- >>>
CREATE TRIGGER trg_fls_chuoi_cong_chan_truncate
BEFORE TRUNCATE ON fls_chuoi_cong
FOR EACH STATEMENT EXECUTE FUNCTION fls_chan_truncate_chuoi();
