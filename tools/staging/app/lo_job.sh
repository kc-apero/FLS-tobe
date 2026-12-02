#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════════════════════════
#  FLS STAGING — điểm vào Cloud Run Job `fls-staging-lo`: A1 ĐỀ XUẤT ánh xạ / CHẠY MỘT LÔ tệp gốc ⇒ ITL_ADJUST + CCR · WO-427
# ══════════════════════════════════════════════════════════════════════════════════════════
#  Dựng bởi `tools/staging/13_job_lo.sh` (CÙNG ảnh với web, khuôn `chuoi_job.sh`):
#    gcloud run jobs deploy fls-staging-lo … --command=bash --args=/app/tools/staging/app/lo_job.sh
#  Web (`fls/agent/goi_job.py`) kích Job và GHI ĐÈ HAI biến: FLS_LO_ID (số nguyên > 0) · FLS_BUOC (`de_xuat` | `chay`).
#
#  Biến (13 đặt trên job): FLS_STG_PROJECT · FLS_STG_CONN (project:region:instance) · FLS_NGON_MA (tag ảnh) ·
#    FLS_LO_THAT (`1` ⇒ gọi mô hình THẬT; mặc định `0` = GIẢ, 0 USD) · FLS_LO_MO_HINH (`sonnet`|`opus`; bắt buộc khi THẬT).
#    Chỉ để bài thử: FLS_STG_CONG_PROXY (5432) · FLS_STG_KHO (fls) · FLS_STG_PYTHON · FLS_STG_PROXY.
#
#  ⛔ Mật khẩu ⛔ in, ⛔ argv, ⛔ biến môi trường của job: đọc LÚC CHẠY từ Secret Manager (`lay_bi_mat.py`) vào MỘT tệp 600 trong
#    thư mục tạm (xoá khi thoát) — vai `fls_doc` (đọc lô) + `fls_ghi` (ghi `ri`/`ra`/sự kiện). Python MỞ HAI kết nối rồi XOÁ tệp
#    (`FLS_XOA_PGPASSFILE=1`, `chay_lo_goc.chay_kho`) TRƯỚC khi chạy chuỗi agent ⇒ tiến trình con của chuỗi ⛔ tra được mật khẩu ghi.
#  ⛔ `WO-449` — khoá BĂM đặc trưng của A3 (D4): CHỈ khi Job có biến `FLS_4A_KHOA_BAM_BI_MAT` (tên bí mật — `14_khoa_bam_4a.sh` đặt) VÀ bước = `chay`; đọc từ
#    Secret Manager (64 hex, thiếu/sai dạng ⇒ DỪNG TRƯỚC proxy) rồi đặt thành `FLS_KHOA_BAM_HEX` CHỈ cho MỘT lệnh python (tiền tố gán biến — ⛔ argv, ⛔ log).
#    Job KHÔNG mang biến ấy (mặc định) ⇒ hành vi cũ NGUYÊN (⛔ đọc thêm bí mật nào).
#  ⛔ Khoá OpenRouter: CHỈ khi THẬT; đọc từ Secret Manager vào biến shell rồi đặt thành `OPENROUTER_API_KEY` CHỈ cho MỘT lệnh python
#    (tiền tố gán biến — ⛔ argv, ⛔ `env VAR=…`); thiếu khoá ⇒ DỪNG TRƯỚC khi mở proxy (⛔ 1 phút rồi mới biết).
# ══════════════════════════════════════════════════════════════════════════════════════════
set -euo pipefail

: "${FLS_STG_PROJECT:?⛔ thiếu FLS_STG_PROJECT}"
: "${FLS_STG_CONN:?⛔ thiếu FLS_STG_CONN (project:region:instance)}"
: "${FLS_NGON_MA:?⛔ thiếu FLS_NGON_MA (git HEAD ngắn của ảnh)}"
: "${FLS_LO_ID:?⛔ thiếu FLS_LO_ID (web ghi đè khi kích job)}"
: "${FLS_BUOC:?⛔ thiếu FLS_BUOC (web ghi đè khi kích job)}"
case "$FLS_LO_ID" in ''|*[!0-9]*|0|0[0-9]*) echo "⛔ FLS_LO_ID phải là số nguyên > 0" >&2; exit 2 ;; esac
case "$FLS_BUOC" in de_xuat|chay) ;; *) echo "⛔ FLS_BUOC chỉ de_xuat | chay" >&2; exit 2 ;; esac
THAT="${FLS_LO_THAT:-0}"; MO_HINH="${FLS_LO_MO_HINH:-}"
case "$THAT" in 0|1) ;; *) echo "⛔ FLS_LO_THAT chỉ 0 | 1" >&2; exit 2 ;; esac
if [ "$THAT" = 1 ]; then
  case "$MO_HINH" in sonnet|opus) ;; *) echo "⛔ FLS_LO_THAT=1 đòi FLS_LO_MO_HINH = sonnet | opus" >&2; exit 2 ;; esac
  # ⭐ `D0212-R1-01`: BA biến chốt của `mo_hinh.kiem_chot_that` (13 `--that` đặt trên job) — thiếu ⇒ DỪNG TRƯỚC khi đọc bí mật/mở proxy,
  #    ⛔ đợi `CamGoiThat` ở lần bấm đầu. Chúng KHÔNG phải bí mật (cho phép · đường · xác nhận của người vận hành).
  [ "${FLS_CHO_GOI_API:-}" = 1 ] || { echo "⛔ FLS_LO_THAT=1 đòi FLS_CHO_GOI_API=1 (13 --that đặt)" >&2; exit 2; }
  [ "${FLS_NHA_CUNG_CAP:-}" = openrouter ] || { echo "⛔ FLS_LO_THAT=1 đòi FLS_NHA_CUNG_CAP=openrouter (13 --that đặt)" >&2; exit 2; }
  [ "${FLS_OPENROUTER_DU_LIEU_XAC_NHAN:-}" = 1 ] || { echo "⛔ FLS_LO_THAT=1 đòi FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1 (lời xác nhận của người vận hành; 13 --that đặt)" >&2; exit 2; }
fi
CONG_PROXY="${FLS_STG_CONG_PROXY:-5432}"; KHO="${FLS_STG_KHO:-fls}"; PY="${FLS_STG_PYTHON:-python}"
PROXY="${FLS_STG_PROXY:-cloud-sql-proxy}"
GOC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"

TAM="$(umask 077; mktemp -d)"
PROXY_PID=""
dep() { [ -n "$PROXY_PID" ] && kill "$PROXY_PID" 2>/dev/null || true; rm -rf "$TAM"; }
trap dep EXIT
trap 'exit 143' TERM INT

lay() { "$PY" "$GOC/tools/staging/app/lay_bi_mat.py" "$1"; }
# Thiếu bí mật ⇒ DỪNG TRƯỚC khi mở proxy/kho/chạy.
MK_DOC="$(lay fls-staging-pg-fls_doc)"; [ -n "$MK_DOC" ] || { echo "⛔ mật khẩu fls_doc rỗng" >&2; exit 1; }
MK_GHI="$(lay fls-staging-pg-fls_ghi)"; [ -n "$MK_GHI" ] || { echo "⛔ mật khẩu fls_ghi rỗng" >&2; exit 1; }
case "$MK_DOC$MK_GHI" in *:*|*\\*) echo "⛔ mật khẩu có ':' hay '\\' — ⛔ ghi được vào PGPASSFILE an toàn" >&2; exit 1 ;; esac
KHOA_OR=""
if [ "$THAT" = 1 ]; then
  KHOA_OR="$(lay fls-staging-openrouter-key)"; [ -n "$KHOA_OR" ] || { echo "⛔ khoá OpenRouter rỗng" >&2; exit 1; }
fi
KHOA_BAM=""
if [ -n "${FLS_4A_KHOA_BAM_BI_MAT:-}" ] && [ "$FLS_BUOC" = chay ]; then
  case "$FLS_4A_KHOA_BAM_BI_MAT" in *[!A-Za-z0-9_-]*) echo "⛔ FLS_4A_KHOA_BAM_BI_MAT chỉ gồm [A-Za-z0-9_-]" >&2; exit 2 ;; esac
  KHOA_BAM="$(lay "$FLS_4A_KHOA_BAM_BI_MAT")"
  case "$KHOA_BAM" in *[!0-9a-f]*) echo "⛔ khoá băm ⛔ phải 64 ký tự hex thường (bí mật $FLS_4A_KHOA_BAM_BI_MAT)" >&2; exit 1 ;; esac
  [ "${#KHOA_BAM}" -eq 64 ] || { echo "⛔ khoá băm ⛔ phải 64 ký tự hex (bí mật $FLS_4A_KHOA_BAM_BI_MAT, độ dài ${#KHOA_BAM})" >&2; exit 1; }
fi
{ printf '127.0.0.1:%s:%s:fls_doc:%s\n' "$CONG_PROXY" "$KHO" "$MK_DOC"
  printf '127.0.0.1:%s:%s:fls_ghi:%s\n' "$CONG_PROXY" "$KHO" "$MK_GHI"; } > "$TAM/pgpass"
chmod 600 "$TAM/pgpass"
unset MK_DOC MK_GHI PGPASSWORD PGPASSFILE PGSERVICE PGSERVICEFILE

"$PROXY" --address 127.0.0.1 --port "$CONG_PROXY" "$FLS_STG_CONN" &
PROXY_PID=$!
"$PY" - "$CONG_PROXY" <<'PYEOF'
import socket, sys, time
cong = int(sys.argv[1]); han = time.time() + 30
while time.time() < han:
    try:
        socket.create_connection(("127.0.0.1", cong), timeout=1).close(); sys.exit(0)
    except OSError:
        time.sleep(0.5)
sys.exit("⛔ Cloud SQL Auth Proxy ⛔ lên cổng %d sau 30 giây" % cong)
PYEOF

echo "lo_job.sh: lần=${CLOUD_RUN_EXECUTION:-?} mã=$FLS_NGON_MA lô=$FLS_LO_ID bước=$FLS_BUOC that=$THAT kho=$KHO proxy=127.0.0.1:$CONG_PROXY"
cd "$GOC"
ARGS=(tools/chay_lo_goc.py --lo-id "$FLS_LO_ID" --buoc "$FLS_BUOC")
if [ "$THAT" = 1 ]; then
  ARGS+=(--that --mo-hinh "$MO_HINH")
  PGPASSFILE="$TAM/pgpass" FLS_XOA_PGPASSFILE=1 PYTHONUTF8=1 \
    PG_DSN="postgresql://fls_doc@127.0.0.1:$CONG_PROXY/$KHO" PG_DSN_GHI="postgresql://fls_ghi@127.0.0.1:$CONG_PROXY/$KHO" \
    OPENROUTER_API_KEY="$KHOA_OR" FLS_KHOA_BAM_HEX="$KHOA_BAM" "$PY" "${ARGS[@]}"
else
  PGPASSFILE="$TAM/pgpass" FLS_XOA_PGPASSFILE=1 PYTHONUTF8=1 \
    PG_DSN="postgresql://fls_doc@127.0.0.1:$CONG_PROXY/$KHO" PG_DSN_GHI="postgresql://fls_ghi@127.0.0.1:$CONG_PROXY/$KHO" \
    FLS_KHOA_BAM_HEX="$KHOA_BAM" "$PY" "${ARGS[@]}"
fi
