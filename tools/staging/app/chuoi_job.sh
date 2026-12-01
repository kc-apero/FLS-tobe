#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════════════════════════
#  FLS STAGING — điểm vào Cloud Run Job `fls-staging-chuoi`: chạy chuỗi báo cáo (HD2 11 gói + HD1) rồi GHI vào kho · WO-387
# ══════════════════════════════════════════════════════════════════════════════════════════
#  Dựng bởi `tools/staging/12_chay_chuoi.sh` (CÙNG ảnh với web `fls-staging-web`, ⛔ VM, ⛔ HTTP):
#    gcloud run jobs deploy fls-staging-chuoi … --command=bash --args=/app/tools/staging/app/chuoi_job.sh
#
#  Biến (12 đặt trên job): FLS_STG_PROJECT · FLS_STG_CONN (project:region:instance) · FLS_STG_NGUOI_CHAY (tên
#    người bấm chạy — HÀNH VI có tên, ⛔ email) · FLS_NGON_MA (tag ảnh = git HEAD ngắn). Cloud Run đặt
#    CLOUD_RUN_EXECUTION (= mã lần chạy, hiện trên F03).
#    Chỉ để bài thử: FLS_STG_CONG_PROXY (5432) · FLS_STG_KHO (fls) · FLS_STG_PYTHON · FLS_STG_PROXY · FLS_STG_NOI_CHAY.
#
#  HAI vai, HAI việc (⛔ trộn): `fls_doc` (CHỈ-ĐỌC) chạy gói + đọc lại · `fls_ghi` CHỈ để `ket_qua_chuoi.ghi_lan`
#    INSERT hai bảng chỉ-thêm (`fls_ghi` bị THU UPDATE/DELETE trên chúng ở 02b).
#  ⛔ Mật khẩu ⛔ in, ⛔ argv, ⛔ biến môi trường của job: đọc LÚC CHẠY từ Secret Manager (`lay_bi_mat.py`, SA
#    `fls-staging-app` có `secretAccessor` trên ĐÚNG hai bí mật này — bước 01) vào HAI tệp 600 trong thư mục tạm
#    (xoá khi thoát). DSN ⛔ mang mật khẩu.
#  ⭐ `CHUOI-R1-01` (KQ-389): HAI tệp, ⛔ MỘT — `pgpass_doc` (CHỈ dòng `fls_doc`) = `PGPASSFILE` của tiến trình này + mọi
#    tiến trình con của gói; `pgpass_ghi` (CHỈ dòng `fls_ghi`) = `FLS_PGPASSFILE_GHI`: `chay_chuoi_kho.py` đọc mật khẩu
#    vào bộ nhớ rồi XOÁ tệp TRƯỚC khi sinh con. Bản cũ ghi cả hai vào MỘT `PGPASSFILE` ⇒ 13/13 con tự tra được `fls_ghi`
#    (libpq) ⇒ INSERT `fls_itl`. Biến libpq ngoài (`PGPASSWORD` · `PGSERVICE(FILE)`) bị bỏ ở đây và ở `env_con`.
# ══════════════════════════════════════════════════════════════════════════════════════════
set -euo pipefail

: "${FLS_STG_PROJECT:?⛔ thiếu FLS_STG_PROJECT}"
: "${FLS_STG_CONN:?⛔ thiếu FLS_STG_CONN (project:region:instance)}"
: "${FLS_STG_NGUOI_CHAY:?⛔ thiếu FLS_STG_NGUOI_CHAY (tên người bấm chạy)}"
: "${FLS_NGON_MA:?⛔ thiếu FLS_NGON_MA (git HEAD ngắn của ảnh)}"
case "$FLS_STG_NGUOI_CHAY" in *[!A-Za-z0-9._@-]*) echo "⛔ FLS_STG_NGUOI_CHAY chỉ [A-Za-z0-9._@-]" >&2; exit 2 ;; esac
CONG_PROXY="${FLS_STG_CONG_PROXY:-5432}"; KHO="${FLS_STG_KHO:-fls}"; PY="${FLS_STG_PYTHON:-python}"
PROXY="${FLS_STG_PROXY:-cloud-sql-proxy}"; NOI_CHAY="${FLS_STG_NOI_CHAY:-cloud_run_job}"
GOC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"

TAM="$(umask 077; mktemp -d)"
PROXY_PID=""
dep() { [ -n "$PROXY_PID" ] && kill "$PROXY_PID" 2>/dev/null || true; rm -rf "$TAM"; }
trap dep EXIT
trap 'exit 143' TERM INT

lay() { "$PY" "$GOC/tools/staging/app/lay_bi_mat.py" "$1"; }
# Thiếu bí mật ⇒ DỪNG TRƯỚC khi mở proxy/kho/chạy gói (⛔ 45 giây CPU rồi mới biết ⛔ ghi được).
MK_DOC="$(lay fls-staging-pg-fls_doc)"; [ -n "$MK_DOC" ] || { echo "⛔ mật khẩu fls_doc rỗng" >&2; exit 1; }
MK_GHI="$(lay fls-staging-pg-fls_ghi)"; [ -n "$MK_GHI" ] || { echo "⛔ mật khẩu fls_ghi rỗng" >&2; exit 1; }
case "$MK_DOC$MK_GHI" in *:*|*\\*) echo "⛔ mật khẩu có ':' hay '\\' — ⛔ ghi được vào PGPASSFILE an toàn" >&2; exit 1 ;; esac
printf '127.0.0.1:%s:%s:fls_doc:%s\n' "$CONG_PROXY" "$KHO" "$MK_DOC" > "$TAM/pgpass_doc"
printf '127.0.0.1:%s:%s:fls_ghi:%s\n' "$CONG_PROXY" "$KHO" "$MK_GHI" > "$TAM/pgpass_ghi"
chmod 600 "$TAM/pgpass_doc" "$TAM/pgpass_ghi"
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

echo "chuoi_job.sh: lần=${CLOUD_RUN_EXECUTION:-?} mã=$FLS_NGON_MA người chạy=$FLS_STG_NGUOI_CHAY kho=$KHO proxy=127.0.0.1:$CONG_PROXY"
cd "$GOC"
PGPASSFILE="$TAM/pgpass_doc" FLS_PGPASSFILE_GHI="$TAM/pgpass_ghi" PYTHONUTF8=1 \
  PG_DSN="postgresql://fls_doc@127.0.0.1:$CONG_PROXY/$KHO" PG_DSN_GHI="postgresql://fls_ghi@127.0.0.1:$CONG_PROXY/$KHO" \
  "$PY" tools/chay_chuoi_kho.py --nguoi-chay "$FLS_STG_NGUOI_CHAY" --noi-chay "$NOI_CHAY" --ngon-ma "$FLS_NGON_MA"
