-- 0028 · KẾT QUẢ CHẠY AGENT — CHỈ-THÊM (WO-383 · AC-1).
--
-- ⭐ Vì sao có hai bảng này (lời chủ 30/11): *"Kết quả test này cũng cần được xem được trên
--    staging"*. Tới nay kết quả vòng thật · ma trận mô hình · bộ thử theo tháng CHỈ nằm ở tệp
--    `.json` trong Cloud Shell của chủ — web staging đọc Cloud SQL bằng vai `fls_doc`, ⛔ đọc tệp
--    ⇒ phải có chỗ trong kho.
--
-- ⛔⛔ CHỈ SỐ ĐẾM + VÂN TAY. ⛔ nội dung giao dịch, ⛔ phản hồi mô hình, ⛔ khoá — y luật cứng WO-355
--    của chính các tệp nguồn. Chặn ở TẦNG GHI (`tools/staging/day_ket_qua_agent.py`: danh sách
--    khoá CHO PHÉP theo loại báo cáo; khoá lạ ⇒ cả tệp bị TỪ CHỐI, 0 dòng) — ⛔ ở đây bằng `CHECK`
--    (cả repo ⛔ có `CHECK` enum — tiền lệ `0027`).
--
-- ── Ba luật (chép khuôn `0027`) ─────────────────────────────────────────────────────────────
--   ⓐ CHỈ-THÊM: trigger chặn UPDATE/DELETE/TRUNCATE; vai `fls_ghi` cũng bị THU UPDATE/DELETE ở
--      tầng QUYỀN (`tools/staging/sql/02b_phan_quyen.sql`) — hai lớp.
--   ⓑ ⛔ nhân đôi khi đẩy lại: `fls_agent_vong.van_tay` UNIQUE (sha256 nội dung đã chuẩn hoá của
--      báo cáo / tệp nhật ký) · `fls_agent_goi (van_tay_tep, thu_tu)` UNIQUE.
--   ⓒ `luc` do MÁY đặt (`DEFAULT now()`); `thoi_diem` là lúc CHẠY (đọc từ báo cáo/tên tệp).

CREATE TABLE IF NOT EXISTS fls_agent_vong (
  vong_id bigint NOT NULL DEFAULT nextval('seq_itl_id') PRIMARY KEY,
  loai text NOT NULL,
  van_tay text NOT NULL UNIQUE,
  thoi_diem timestamptz NOT NULL,
  ngon_ma text NOT NULL,
  checksum_skill text NOT NULL,
  che_do text NOT NULL,
  ket text NOT NULL,
  ly_do jsonb NOT NULL,
  chi_so jsonb NOT NULL,
  so_goi int NOT NULL,
  usd_that numeric NOT NULL,
  usd_uoc numeric NOT NULL,
  tep_nguon text NOT NULL,
  actor text NOT NULL,
  luc timestamptz NOT NULL DEFAULT now()
);
-- >>>
COMMENT ON TABLE fls_agent_vong IS
  'WO-383: MOT dong = MOT bao cao vong agent (vong_that | ma_tran | thang) hoac MOT tep nhat ky ⛔ khop bao cao nao. CHI so dem + van tay';
-- >>>
COMMENT ON COLUMN fls_agent_vong.van_tay IS
  'sha256 noi dung chuan hoa cua tep nguon — day lai cung tep ⇒ trung ⇒ bo qua (⛔ nhan doi)';
-- >>>
COMMENT ON COLUMN fls_agent_vong.usd_that IS
  'USD THAT (usage.cost nha cung cap tra); che do GIA ⇒ 0 — ⛔ so may chu gia mang nhan THAT';
-- >>>
CREATE INDEX IF NOT EXISTS ix_fls_agent_vong_thoi_diem
  ON fls_agent_vong (thoi_diem, vong_id);
-- >>>
CREATE TABLE IF NOT EXISTS fls_agent_goi (
  goi_id bigint NOT NULL DEFAULT nextval('seq_itl_id') PRIMARY KEY,
  vong_id bigint NOT NULL REFERENCES fls_agent_vong(vong_id),
  tep_nhat_ky text NOT NULL,
  van_tay_tep text NOT NULL,
  thu_tu int NOT NULL,
  mo_hinh text NOT NULL,
  agent text,
  skill text,
  token_vao int NOT NULL,
  token_ra int NOT NULL,
  cache_doc int NOT NULL,
  cache_ghi int NOT NULL,
  giay numeric NOT NULL,
  usd numeric NOT NULL,
  nguon_usd text NOT NULL,
  stop_reason text NOT NULL,
  nha_cung_cap text,
  duong text,
  vung text,
  van_tay_yeu_cau text NOT NULL,
  van_tay_dap text NOT NULL,
  luc timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT fls_agent_goi_van_tay_tep_thu_tu_uq UNIQUE (van_tay_tep, thu_tu)
);
-- >>>
COMMENT ON TABLE fls_agent_goi IS
  'WO-383: MOT loi goi mo hinh — mo hinh · token · giay · USD + nguon · stop_reason · nha cung cap. ⛔ noi dung yeu cau/dap';
-- >>>
CREATE INDEX IF NOT EXISTS ix_fls_agent_goi_vong
  ON fls_agent_goi (vong_id, thu_tu);
-- >>>
CREATE OR REPLACE FUNCTION fls_chan_sua_agent() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION
    'INV-I08: `%` la so ket qua agent CHI-THEM — % bi cam. Day lai bao cao = dong MOI '
    '(tools/staging/day_ket_qua_agent.py), ⛔ sua dong cu.',
    TG_TABLE_NAME, TG_OP;
END $$ LANGUAGE plpgsql;
-- >>>
CREATE OR REPLACE FUNCTION fls_chan_truncate_agent() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION
    'INV-I08: `%` la so ket qua agent CHI-THEM — TRUNCATE bi cam. Dung lai kho TEST '
    'thi dung fls.db.kho.dung_lai_kho_test() (duong DROP DATABASE).',
    TG_TABLE_NAME;
END $$ LANGUAGE plpgsql;
-- >>>
DROP TRIGGER IF EXISTS trg_fls_agent_vong_chi_them ON fls_agent_vong;
-- >>>
CREATE TRIGGER trg_fls_agent_vong_chi_them
BEFORE UPDATE OR DELETE ON fls_agent_vong
FOR EACH ROW EXECUTE FUNCTION fls_chan_sua_agent();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_agent_vong_chan_truncate ON fls_agent_vong;
-- >>>
CREATE TRIGGER trg_fls_agent_vong_chan_truncate
BEFORE TRUNCATE ON fls_agent_vong
FOR EACH STATEMENT EXECUTE FUNCTION fls_chan_truncate_agent();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_agent_goi_chi_them ON fls_agent_goi;
-- >>>
CREATE TRIGGER trg_fls_agent_goi_chi_them
BEFORE UPDATE OR DELETE ON fls_agent_goi
FOR EACH ROW EXECUTE FUNCTION fls_chan_sua_agent();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_agent_goi_chan_truncate ON fls_agent_goi;
-- >>>
CREATE TRIGGER trg_fls_agent_goi_chan_truncate
BEFORE TRUNCATE ON fls_agent_goi
FOR EACH STATEMENT EXECUTE FUNCTION fls_chan_truncate_agent();
