#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════════════════════════
#  FLS STAGING · bước 11 — ĐẨY KẾT QUẢ CHẠY AGENT (vòng thật · ma trận · theo tháng · nhật ký lời gọi) lên Cloud SQL · WO-383 AC-2
# ══════════════════════════════════════════════════════════════════════════════════════════
#
#  AI CHẠY: CHỦ dự án, trong Google Cloud Shell, ở thư mục repo NƠI các công cụ agent đã ghi tệp JSON
#  (`docs/ITL/06_Agent/vong_that/` · `docs/ITL/05_FleetEval/vong/` · `docs/ITL/06_Agent/thang/` · `docs/ITL/06_Agent/nhat_ky/`),
#  SAU khi bước 02 đã chạy LẠI trên ngọn có di trú `0028` (hai sổ `fls_agent_vong` · `fls_agent_goi` + quyền chỉ-THÊM).
#  ⛔ Claude KHÔNG vào GCP — chủ chạy, rồi gửi lại PHẦN "BÁO CÁO" (chỉ SỐ ĐẾM).
#
#    bash tools/staging/11_day_ket_qua_agent.sh --project <ID> --kiem                       # CHỈ ĐỌC: kiểm tệp + kế hoạch
#    FLS_CHO_GHI_THAT=1 bash tools/staging/11_day_ket_qua_agent.sh --project <ID> --nguoi-day <tên.người>
#
#  Tuỳ chọn: --region · --instance (fls-staging) · --kho (fls) · --cong-proxy (5432) · --proxy <cloud-sql-proxy> · --goc <thư mục>
#  Biến: FLS_STG_PYTHON (python có `psycopg`; mặc định tự dựng venv ~/.fls-staging-venv)
#
#  LÀM GÌ: ① Auth Proxy → Cloud SQL, mật khẩu `fls_ghi` từ Secret Manager (⛔ in) ② `day_ket_qua_agent.py`: kiểm MỌI tệp theo
#    bản khai khoá CHO PHÉP (khoá lạ ⇒ CẢ LƯỢT ⛔ ghi), tính KẾT bằng hàm chấm của chính công cụ, INSERT chỉ-THÊM bằng `fls_ghi`
#    ③ BÁO CÁO: `mong` khai trước (kế hoạch đo từ kho), đo sau bằng kết nối mới — khác cả hai chiều là ĐỎ.
#  Chạy lại được: vân tay nội dung ⇒ lần 2 ⛔ nhân đôi (BÁO CÁO nói bao nhiêu dòng TRÙNG bỏ qua).
#  ⛔ UPDATE/DELETE (kho cũng ⛔ cho: trigger + quyền) · ⛔ nội dung giao dịch/phản hồi mô hình · ⛔ kho `fls-pg-1` (5433).
# ══════════════════════════════════════════════════════════════════════════════════════════
set -euo pipefail

PROJECT="" ; REGION="asia-southeast1" ; INSTANCE="fls-staging" ; KHO="fls" ; KIEM=0 ; NGUOI=""
CONG_PROXY=5432 ; PROXY_BIN="" ; GOC_TEP=""
while [ $# -gt 0 ]; do
  case "$1" in
    --project)    PROJECT="$2"; shift 2 ;;
    --region)     REGION="$2"; shift 2 ;;
    --instance)   INSTANCE="$2"; shift 2 ;;
    --kho)        KHO="$2"; shift 2 ;;
    --cong-proxy) CONG_PROXY="$2"; shift 2 ;;
    --proxy)      PROXY_BIN="$2"; shift 2 ;;
    --nguoi-day)  NGUOI="$2"; shift 2 ;;
    --goc)        GOC_TEP="$2"; shift 2 ;;
    --kiem)       KIEM=1; shift ;;
    -h|--help)    sed -n 2,24p "$0"; exit 0 ;;
    *) echo "⛔ tham số lạ: $1" >&2; exit 2 ;;
  esac
done
[ -n "$PROJECT" ] || { echo "⛔ thiếu --project <PROJECT_ID>" >&2; exit 2; }
case "$CONG_PROXY" in ''|*[!0-9]*) echo "⛔ --cong-proxy phải là số" >&2; exit 2 ;; esac
case "$KHO" in ''|*[!a-z0-9_]*) echo "⛔ --kho chỉ gồm [a-z0-9_]" >&2; exit 2 ;; esac
if [ "$KIEM" -eq 0 ]; then
  [ "${FLS_CHO_GHI_THAT:-}" = "1" ] || { echo "⛔ đẩy kết quả là GHI vào kho — đòi FLS_CHO_GHI_THAT=1" >&2; exit 2; }
  case "$NGUOI" in ''|*@*|*[!A-Za-z0-9._-]*) echo "⛔ cần --nguoi-day <tên.người> (chỉ [A-Za-z0-9._-]; ⛔ email, ⛔ rỗng)" >&2; exit 2 ;; esac
fi
command -v gcloud  >/dev/null || { echo "⛔ không có gcloud — chạy trong Cloud Shell" >&2; exit 2; }
command -v python3 >/dev/null || { echo "⛔ không có python3" >&2; exit 2; }
[ -n "$PROXY_BIN" ] || PROXY_BIN="$(command -v cloud-sql-proxy || true)"
[ -n "$PROXY_BIN" ] && [ -x "$PROXY_BIN" ] || {
  echo "⛔ không thấy cloud-sql-proxy (bản v2). Tải một lần rồi chạy lại với --proxy <đường dẫn>:" >&2
  echo "   https://cloud.google.com/sql/docs/postgres/sql-proxy#install  (tệp linux.amd64, chmod +x)" >&2
  exit 2; }

GOC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
[ -n "$GOC_TEP" ] || GOC_TEP="$GOC"
[ -d "$GOC_TEP" ] || { echo "⛔ --goc không phải thư mục: $GOC_TEP" >&2; exit 2; }
# Ngọn mã lúc ĐẨY (Đ4: ⛔ phải ngọn lúc CHẠY agent — nhãn ở màn nói rõ). ⛔ git ⇒ dừng, ⛔ đoán.
NGON="$(git -C "$GOC" rev-parse --short=12 HEAD 2>/dev/null || true)"
case "$NGON" in ''|*[!0-9a-f]*) echo "⛔ ⛔ đọc được git HEAD ở $GOC — chạy trong bản sao repo" >&2; exit 2 ;; esac
G=(gcloud --project="$PROJECT" --quiet)
HOST=127.0.0.1 ; VAI="fls_ghi"
buoc() { printf '\n── %s\n' "$*"; }

MK="$("${G[@]}" secrets versions access latest --secret=fls-staging-pg-fls_ghi 2>/dev/null)" \
  || { echo "⛔ không đọc được bí mật fls-staging-pg-fls_ghi — bước 01 đã ĐẠT chưa?" >&2; exit 1; }

buoc "① Cloud SQL Auth Proxy → $INSTANCE ($REGION)"
CONN="$("${G[@]}" sql instances describe "$INSTANCE" --format='value(connectionName)')"
[ -n "$CONN" ] || { echo "⛔ không đọc được connectionName của $INSTANCE" >&2; exit 2; }
PROXY_LOG="$(mktemp)"
"$PROXY_BIN" --address "$HOST" --port "$CONG_PROXY" "$CONN" >"$PROXY_LOG" 2>&1 &
PROXY_PID=$!
tat_proxy() { kill "$PROXY_PID" 2>/dev/null || true; wait "$PROXY_PID" 2>/dev/null || true; rm -f "$PROXY_LOG"; }
trap tat_proxy EXIT
sang=0
for _ in $(seq 1 40); do
  if (exec 3<>"/dev/tcp/$HOST/$CONG_PROXY") 2>/dev/null; then sang=1; break; fi
  kill -0 "$PROXY_PID" 2>/dev/null || break
  sleep 0.5
done
[ "$sang" -eq 1 ] || { echo "⛔ proxy ⛔ lên cổng $CONG_PROXY" >&2; sed -n 1,20p "$PROXY_LOG" >&2; exit 2; }
echo "   proxy lên ở $HOST:$CONG_PROXY"

tim_python() {
  if [ -n "${FLS_STG_PYTHON:-}" ]; then printf '%s' "$FLS_STG_PYTHON"; return; fi
  local venv="$HOME/.fls-staging-venv"
  if [ ! -x "$venv/bin/python" ]; then python3 -m venv "$venv" >&2; fi
  "$venv/bin/python" -c "import psycopg" >/dev/null 2>&1 || \
    "$venv/bin/pip" install --quiet "$(grep -i '^psycopg' "$GOC/requirements.txt" | head -1)" >&2
  printf '%s' "$venv/bin/python"
}
PY="$(tim_python)"
export PYTHONUTF8=1
DSN="postgresql://$VAI@$HOST:$CONG_PROXY/$KHO"

if [ "$KIEM" -eq 1 ]; then
  buoc "② CHỈ ĐỌC (--kiem; ⛔ ghi một dòng) · ngọn mã lúc đẩy $NGON"
  ( cd "$GOC" && PG_DSN="$DSN" PGPASSWORD="$MK" "$PY" tools/staging/day_ket_qua_agent.py --kiem \
      --goc "$GOC_TEP" --ngon-ma "$NGON" ) || rc=$?
else
  buoc "② đẩy kết quả agent (người đẩy: $NGUOI · ngọn mã $NGON) + BÁO CÁO"
  ( cd "$GOC" && PG_DSN="$DSN" PGPASSWORD="$MK" FLS_CHO_GHI_THAT=1 "$PY" tools/staging/day_ket_qua_agent.py \
      --goc "$GOC_TEP" --actor "$NGUOI" --ngon-ma "$NGON" ) || rc=$?
fi
echo
echo "══ chế độ: $([ "$KIEM" -eq 1 ] && echo '--kiem (chỉ đọc)' || echo 'đẩy') · thoát: ${rc:-0}  (0 = BÁO CÁO ĐẠT; 1 = có mục ĐỎ có tên — gửi lại BÁO CÁO)"
exit "${rc:-0}"
