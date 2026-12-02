-- 0030 · LÔ TỆP GỐC — CHỈ-THÊM (LÁT 02/12 · làn C · WO-423 · AC-C1).
--
-- ⭐ Vì sao có ba bảng này (lời chủ 01/12 *"tải tệp gốc, agents đọc và đưa về RI chuẩn → ra ITL raw → Mapping"*): tới nay
--    mọi tệp vào FLS đi bằng DÒNG LỆNH trên máy người dựng hệ; web staging ⛔ có chỗ nào để người kế toán ĐẶT tệp gốc, xem máy
--    nhận ra nó là gì, duyệt bản ánh xạ, bấm chạy, rồi TẢI đầu ra. Một **lô** = một lần tải n tệp cho một kỳ; tệp nằm trong kho
--    (`bytea`) để Cloud Run Job (đọc kho bằng vai `fls_doc`, ghi bằng `fls_ghi`) đọc đúng tệp người đã tải — ⛔ qua đĩa.
--
-- ⛔⛔ BẢN ÁNH XẠ ⛔ ở đây. Nó vào kho config CHỈ-THÊM CÓ SẴN `fls_cau_hinh_ban`/`fls_cau_hinh_dong` (`0027`) dưới tên bảng
--    `IX.ANHXA:<vân tay khuôn>` (quyết chủ D6 — ⛔ di trú 0035, ⛔ ba bảng riêng): `fls.repo.lo_repo.luu_ban_anh_xa`.
--
-- ── Ba luật (chép khuôn `0027`/`0029`) ───────────────────────────────────────────────────────────────────────
--   ⓐ CHỈ-THÊM: trigger `BEFORE UPDATE OR DELETE` + `BEFORE TRUNCATE` (bẫy `0015`: `INV-I03` chặn DELETE mà ⛔ TRUNCATE) trên
--      CẢ BA bảng; vai `fls_ghi` còn bị THU UPDATE/DELETE ở tầng QUYỀN (`tools/staging/sql/02b_phan_quyen.sql` 2c''') — hai lớp.
--      Một lô hỏng ⇒ lô MỚI (tệp sai ⇒ tải tệp khác, sự kiện `LOI` là một dòng THÊM), ⛔ sửa dòng cũ.
--   ⓑ `UNIQUE(lo_id, vai, sha256)` — cùng nội dung hai lần trong CÙNG một vai của MỘT lô là một tệp, ⛔ hai (tải lại cùng tệp
--      ⇒ `FLS-LO-TEP-TRUNG`, ⛔ nhân đôi). Vai khác / lô khác cùng nội dung thì ĐƯỢC.
--   ⓒ `luc` do MÁY đặt (`DEFAULT now()`), ⛔ người gọi truyền vào. `actor` NOT NULL — tải tệp là HÀNH VI CỦA NGƯỜI.
--
-- ⚠ ⛔ `CHECK` miền giá trị (`vai` ∈ VAI_TEP · `loai` ∈ SU_KIEN_LO): cả repo ⛔ có `CHECK` enum (tiền lệ `0027`) — miền là
--    lời văn ở `fls/nap_csv/khuon_anh_xa.py` + chặn ở TẦNG GHI (`fls/repo/lo_repo.py`). Bài `tests/db/test_lo_chi_them_pg.py`
--    ghim điều này (ai thêm `CHECK` ⇒ bài đỏ ⇒ có người ký).
-- ⛔ Nội dung tệp là SỐ THẬT/TÊN NGƯỜI của kế toán: bảng ở kho staging/prod, ⛔ vào repo; `GET /lo/{id}` ⛔ trả `noi_dung`,
--    chỉ tuyến TẢI VỀ trả (sau cổng IAP + `/login`).

CREATE TABLE IF NOT EXISTS fls_lo (
  lo_id bigint NOT NULL DEFAULT nextval('seq_itl_id') PRIMARY KEY,
  ky text NOT NULL,
  actor text NOT NULL,
  luc timestamptz NOT NULL DEFAULT now()
);
-- >>>
COMMENT ON TABLE fls_lo IS
  'LAT 02/12: MOT dong = MOT lo tep goc cua mot ky (nguoi ke toan tai len). CHI-THEM; trang thai lo = su kien moi nhat o fls_lo_su_kien';
-- >>>
COMMENT ON COLUMN fls_lo.ky IS
  'ky yyyymm cua lo — kiem o tang ghi (lo_repo.tao_lo), ⛔ CHECK';
-- >>>
COMMENT ON COLUMN fls_lo.actor IS
  'tai lo la HANH VI CUA NGUOI, phai co ten — lay TU THE/tai khoan phien (Q1), ⛔ tu than yeu cau';
-- >>>
COMMENT ON COLUMN fls_lo.luc IS
  'moc do MAY dat (now()), ⛔ nguoi goi truyen vao';
-- >>>
CREATE INDEX IF NOT EXISTS ix_fls_lo_luc ON fls_lo (luc DESC, lo_id DESC);
-- >>>
CREATE TABLE IF NOT EXISTS fls_lo_tep (
  tep_id bigint NOT NULL DEFAULT nextval('seq_itl_id') PRIMARY KEY,
  lo_id bigint NOT NULL REFERENCES fls_lo(lo_id),
  vai text NOT NULL,
  ten text NOT NULL,
  sha256 text NOT NULL,
  kich_thuoc bigint NOT NULL,
  noi_dung bytea NOT NULL,
  actor text NOT NULL,
  luc timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT fls_lo_tep_lo_id_vai_sha256_uq UNIQUE (lo_id, vai, sha256)
);
-- >>>
COMMENT ON TABLE fls_lo_tep IS
  'LAT 02/12: MOT dong = MOT tep trong lo — goc (nguoi tai) | ri (RI do ma chuan hoa) | ra (dau ra lan chay: ITL_ADJUST · NGUON · CCR · BAO_CAO)';
-- >>>
COMMENT ON COLUMN fls_lo_tep.vai IS
  'goc | ri | ra (VAI_TEP, fls/nap_csv/khuon_anh_xa.py) — chan o tang ghi';
-- >>>
COMMENT ON COLUMN fls_lo_tep.sha256 IS
  'sha256 hex cua noi_dung — van tay tep: tai lai cung tep ⇒ UNIQUE(lo_id, vai, sha256) chan';
-- >>>
COMMENT ON COLUMN fls_lo_tep.kich_thuoc IS
  'so BYTE cua noi_dung (⛔ so dong, ⛔ so ky tu)';
-- >>>
COMMENT ON COLUMN fls_lo_tep.noi_dung IS
  'byte NGUYEN VEN cua tep — SO THAT cua ke toan; ⛔ vao repo/log, ⛔ qua mo hinh';
-- >>>
CREATE INDEX IF NOT EXISTS ix_fls_lo_tep_lo ON fls_lo_tep (lo_id, tep_id);
-- >>>
CREATE TABLE IF NOT EXISTS fls_lo_su_kien (
  sk_id bigint NOT NULL DEFAULT nextval('seq_itl_id') PRIMARY KEY,
  lo_id bigint NOT NULL REFERENCES fls_lo(lo_id),
  loai text NOT NULL,
  chi_tiet jsonb,
  actor text NOT NULL,
  luc timestamptz NOT NULL DEFAULT now()
);
-- >>>
COMMENT ON TABLE fls_lo_su_kien IS
  'LAT 02/12: nhat ky CHI-THEM cua lo — TAO · TAI_TEP · CHO_DE_XUAT · DE_XUAT_XONG · DUYET · CHO_CHAY · CHAY · XONG · LOI(buoc, luat). Trang thai lo = dong MOI NHAT';
-- >>>
COMMENT ON COLUMN fls_lo_su_kien.loai IS
  'SU_KIEN_LO (fls/nap_csv/khuon_anh_xa.py) — chan o tang ghi';
-- >>>
COMMENT ON COLUMN fls_lo_su_kien.chi_tiet IS
  'jsonb: TAI_TEP {tep_id,ten,sha256,kich_thuoc} · DUYET {van_tay,phien_ban} · LOI {buoc,luat} — ⛔ gia tri o tien';
-- >>>
CREATE INDEX IF NOT EXISTS ix_fls_lo_su_kien_lo ON fls_lo_su_kien (lo_id, sk_id);
-- >>>
-- ── Trigger CHI-THEM (cung khuon `0027`/`0029`) ──────────────────────────────────────────────────────────────
CREATE OR REPLACE FUNCTION fls_chan_sua_lo() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION
    'INV-I08: `%` la so LO tep goc CHI-THEM — % bi cam. Lo sai ⇒ tai lo MOI '
    '(fls.repo.lo_repo), ⛔ sua dong cu.',
    TG_TABLE_NAME, TG_OP;
END $$ LANGUAGE plpgsql;
-- >>>
CREATE OR REPLACE FUNCTION fls_chan_truncate_lo() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION
    'INV-I08: `%` la so LO tep goc CHI-THEM — TRUNCATE bi cam. Dung lai kho TEST '
    'thi dung fls.db.kho.dung_lai_kho_test() (duong DROP DATABASE).',
    TG_TABLE_NAME;
END $$ LANGUAGE plpgsql;
-- >>>
DROP TRIGGER IF EXISTS trg_fls_lo_chi_them ON fls_lo;
-- >>>
CREATE TRIGGER trg_fls_lo_chi_them
BEFORE UPDATE OR DELETE ON fls_lo
FOR EACH ROW EXECUTE FUNCTION fls_chan_sua_lo();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_lo_chan_truncate ON fls_lo;
-- >>>
CREATE TRIGGER trg_fls_lo_chan_truncate
BEFORE TRUNCATE ON fls_lo
FOR EACH STATEMENT EXECUTE FUNCTION fls_chan_truncate_lo();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_lo_tep_chi_them ON fls_lo_tep;
-- >>>
CREATE TRIGGER trg_fls_lo_tep_chi_them
BEFORE UPDATE OR DELETE ON fls_lo_tep
FOR EACH ROW EXECUTE FUNCTION fls_chan_sua_lo();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_lo_tep_chan_truncate ON fls_lo_tep;
-- >>>
CREATE TRIGGER trg_fls_lo_tep_chan_truncate
BEFORE TRUNCATE ON fls_lo_tep
FOR EACH STATEMENT EXECUTE FUNCTION fls_chan_truncate_lo();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_lo_su_kien_chi_them ON fls_lo_su_kien;
-- >>>
CREATE TRIGGER trg_fls_lo_su_kien_chi_them
BEFORE UPDATE OR DELETE ON fls_lo_su_kien
FOR EACH ROW EXECUTE FUNCTION fls_chan_sua_lo();
-- >>>
DROP TRIGGER IF EXISTS trg_fls_lo_su_kien_chan_truncate ON fls_lo_su_kien;
-- >>>
CREATE TRIGGER trg_fls_lo_su_kien_chan_truncate
BEFORE TRUNCATE ON fls_lo_su_kien
FOR EACH STATEMENT EXECUTE FUNCTION fls_chan_truncate_lo();
