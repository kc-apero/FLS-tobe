#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════════════════════════
#  FLS STAGING · bước 13 — DỰNG Cloud Run Job `fls-staging-lo` (A1 đề xuất ánh xạ · chạy lô tệp gốc), web KÍCH được · WO-427
# ══════════════════════════════════════════════════════════════════════════════════════════
#
#  AI CHẠY: CHỦ dự án, trong Google Cloud Shell (repo đã có), SAU 01 · 02 (di trú lô — làn C) · 07 · 09 (khoá OpenRouter).
#  ⛔ Claude KHÔNG vào GCP — chủ chạy, rồi gửi lại PHẦN "BÁO CÁO" ở cuối (⛔ mật khẩu/khoá, ⛔ email).
#
#    bash tools/staging/13_job_lo.sh --project <P> --kiem                          # chỉ ĐỌC
#    bash tools/staging/13_job_lo.sh --project <P> [--that --mo-hinh sonnet|opus]  # tạo/cập nhật job + IAM ⇒ báo cáo
#
#  Tuỳ chọn: --region (asia-southeast1) · --job (fls-staging-lo) · --service (fls-staging-web: lấy ẢNH của web) ·
#            --instance (fls-staging) · --that --mo-hinh (job gọi mô hình THẬT; mặc định GIẢ, 0 USD)
#
#  Khác bước 12: ⛔ CHẠY job ở đây — web kích (`fls/agent/goi_job.py`, ghi đè FLS_LO_ID · FLS_BUOC) khi người bấm ở màn Lô.
#  LÀM GÌ (mỗi việc: có rồi ⇒ cập nhật, ⛔ phá gì đã có):
#   ① bật API run · secretmanager · cloudresourcemanager
#   ② ẢNH = ảnh service web `--service` (⛔ có service ⇒ DỪNG — chạy 07 trước; job dùng CÙNG ảnh với web)
#   ③ SA `fls-staging-app` có `cloudsql.client` mức project (`--condition=None`, thử lại khi API chưa lan truyền) — như 12
#   ④ `gcloud run jobs deploy` (GA) — `--command=bash --args=/app/tools/staging/app/lo_job.sh` · `--max-retries=0` · `--tasks=1` ·
#      `--task-timeout=1800s` · `--memory=2Gi`; biến: project · conn · ngọn mã · FLS_LO_THAT (· FLS_LO_MO_HINH + BA biến chốt THẬT khi `--that`:
#      FLS_CHO_GOI_API · FLS_NHA_CUNG_CAP=openrouter · FLS_OPENROUTER_DU_LIEU_XAC_NHAN — lời xác nhận của CHỦ). ⛔ mật khẩu/khoá trong biến.
#   ⑤ IAM HẸP: SA web được CHẠY-CÓ-GHI-ĐÈ (`roles/run.jobsExecutorWithOverrides`) trên ĐÚNG job này (`run jobs add-iam-policy-binding`,
#      ⛔ mức project/service). Bước này ⛔ động tới vai nào khác.
#   ⑥ SA job đọc được khoá OpenRouter (`secretAccessor` trên ĐÚNG `fls-staging-openrouter-key`; bí mật CHƯA có ⇒ báo, chạy 09)
#   ⑦ BÁO CÁO: mỗi mục khai `mong`; ĐẠT/ĐỎ HAI CHIỀU; exit 1 khi ĐỎ.
#
#  ⚠ [Chưa kiểm — Đ3] tên vai `roles/run.jobsExecutorWithOverrides` và việc kích job bằng CHÍNH SA runtime có cần thêm
#    `iam.serviceAccounts.actAs` ⛔ tra được từ container (tài liệu GCP bị chặn mạng). BÁO CÁO ĐO cả hai:
#    mục "vai … có quyền run.jobs.runWithOverrides" (`gcloud iam roles describe`) ĐỎ nếu tên vai sai; nếu `:run` từ web trả 403
#    `iam.serviceaccounts.actAs`, chạy ĐÚNG MỘT lệnh ở cuối BÁO CÁO (`--sa-tu-actas`, ⛔ mặc định).
#  Luật đo (CLAUDE.md Đ3·Đ5): mục ⛔ ĐO ĐƯỢC ⇒ ĐỎ (⛔ "không thấy lệch").
# ══════════════════════════════════════════════════════════════════════════════════════════
set -euo pipefail

PROJECT="" ; REGION="asia-southeast1" ; JOB="fls-staging-lo" ; SVC="fls-staging-web" ; INSTANCE="fls-staging"
KIEM=0 ; THAT=0 ; MO_HINH="" ; SA_TU_ACTAS=0
while [ $# -gt 0 ]; do
  case "$1" in
    --project)  PROJECT="$2"; shift 2 ;;
    --region)   REGION="$2"; shift 2 ;;
    --job)      JOB="$2"; shift 2 ;;
    --service)  SVC="$2"; shift 2 ;;
    --instance) INSTANCE="$2"; shift 2 ;;
    --that)     THAT=1; shift ;;
    --mo-hinh)  MO_HINH="$2"; shift 2 ;;
    --sa-tu-actas) SA_TU_ACTAS=1; shift ;;
    --kiem)     KIEM=1; shift ;;
    -h|--help)  sed -n 2,45p "$0"; exit 0 ;;
    *) echo "⛔ tham số lạ: $1" >&2; exit 2 ;;
  esac
done
[ -n "$PROJECT" ] || { echo "⛔ thiếu --project <PROJECT_ID>" >&2; exit 2; }
case "$JOB$SVC$REGION$INSTANCE" in *[!a-z0-9-]*) echo "⛔ --job/--service/--region/--instance chỉ gồm [a-z0-9-]" >&2; exit 2 ;; esac
if [ "$THAT" -eq 1 ]; then
  case "$MO_HINH" in sonnet|opus) ;; *) echo "⛔ --that đòi --mo-hinh sonnet|opus" >&2; exit 2 ;; esac
elif [ -n "$MO_HINH" ]; then
  echo "⛔ --mo-hinh chỉ đi với --that" >&2; exit 2
fi
command -v gcloud  >/dev/null || { echo "⛔ không có gcloud — chạy trong Cloud Shell" >&2; exit 2; }
command -v python3 >/dev/null || { echo "⛔ không có python3" >&2; exit 2; }

SA_EMAIL="fls-staging-app@${PROJECT}.iam.gserviceaccount.com"
DIEM_VAO="/app/tools/staging/app/lo_job.sh"
VAI_GHI_DE="roles/run.jobsExecutorWithOverrides"
QUYEN_GHI_DE="run.jobs.runWithOverrides"
BI_MAT_OR="fls-staging-openrouter-key"
CHOT_THAT="FLS_CHO_GOI_API=1,FLS_NHA_CUNG_CAP=openrouter,FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1"
CHO_GIAY="${FLS_STG_CHO_GIAY:-15}"
G=(gcloud --project="$PROJECT" --quiet)
APIS_13=(run.googleapis.com secretmanager.googleapis.com cloudresourcemanager.googleapis.com)
buoc() { printf '\n── %s\n' "$*"; }
iam_thu_lai() {   # API vừa bật CHƯA lan truyền (SERVICE_DISABLED) ⇒ chờ rồi thử lại (≤ 4 lần); lỗi khác ⇒ trả ngay
  local out i
  for i in 1 2 3 4; do
    if out="$("$@" 2>&1 >/dev/null)"; then return 0; fi
    case "$out" in *SERVICE_DISABLED*|*"has not been used"*) [ "$i" -lt 4 ] && { echo "   (API vừa bật chưa lan truyền — chờ ${CHO_GIAY}s, lần $i/4)"; sleep "$CHO_GIAY"; continue; } ;; esac
    printf '%s\n' "$out" >&2; return 1
  done
  printf '%s\n' "$out" >&2; return 1
}
js_get() {
  python3 -c 'import json,sys
try: o=json.load(sys.stdin)
except ValueError: o=None
try: v=eval(sys.argv[1])
except Exception: v=""
print("" if v is None else v)' "$1"
}

IMAGE="$("${G[@]}" run services describe "$SVC" --region="$REGION" --format=json 2>/dev/null \
         | js_get '(o["spec"]["template"]["spec"]["containers"][0]["image"])' || true)"
NGON_MA="${IMAGE##*:}"; [ "$NGON_MA" != "$IMAGE" ] || NGON_MA=""

if [ "$KIEM" -eq 0 ]; then
  [ -n "$IMAGE" ] && [ -n "$NGON_MA" ] || { echo "⛔ CHUA_CO_WEB: ⛔ đọc được ảnh của service $SVC ($REGION) — chạy 07 trước (job dùng CÙNG ảnh với web)" >&2; exit 2; }

  buoc "① bật API run · secretmanager · cloudresourcemanager"
  "${G[@]}" services enable "${APIS_13[@]}"

  buoc "② ảnh = ảnh web $SVC: $IMAGE (ngọn mã $NGON_MA)"
  CONN="$("${G[@]}" sql instances describe "$INSTANCE" --format='value(connectionName)')"
  [ -n "$CONN" ] || { echo "⛔ không đọc được connectionName của $INSTANCE — bước 01 chưa chạy?" >&2; exit 2; }

  buoc "③ SA $SA_EMAIL: cloudsql.client (mức project, --condition=None)"
  iam_thu_lai "${G[@]}" projects add-iam-policy-binding "$PROJECT" --member="serviceAccount:$SA_EMAIL" \
      --role=roles/cloudsql.client --condition=None \
    || { echo "⛔ IAM_LOI: không gán được cloudsql.client cho SA (lời gcloud ở trên) — sang BÁO CÁO" >&2; }

  buoc "④ Cloud Run Job $JOB ($REGION) — tạo/cập nhật"
  ENV_JOB="FLS_STG_PROJECT=$PROJECT,FLS_STG_CONN=$CONN,FLS_NGON_MA=$NGON_MA,FLS_LO_THAT=$THAT"
  # ⭐ `D0212-R1-01`: Job THẬT cần BA biến chốt của `mo_hinh.kiem_chot_that` (cho phép gọi API · đường OpenRouter · lời xác nhận của
#    NGƯỜI VẬN HÀNH rằng dữ liệu sổ đi qua OpenRouter — tiền lệ BG-376). Cờ `--that` do CHỦ bật khi deploy = lời xác nhận ấy; ⛔ cờ ⇒ ⛔ ba biến.
[ "$THAT" -eq 0 ] || ENV_JOB="$ENV_JOB,FLS_LO_MO_HINH=$MO_HINH,$CHOT_THAT"
  R_DEPLOY_RC=0
  "${G[@]}" run jobs deploy "$JOB" --region="$REGION" --image="$IMAGE" --service-account="$SA_EMAIL" \
      --command=bash --args="$DIEM_VAO" --set-env-vars="$ENV_JOB" \
      --cpu=1 --memory=2Gi --tasks=1 --parallelism=1 --max-retries=0 --task-timeout=1800s || R_DEPLOY_RC=$?
  if [ "$R_DEPLOY_RC" -ne 0 ]; then
    echo "⛔ JOB_DEPLOY_LOI: gcloud run jobs deploy exit $R_DEPLOY_RC — bỏ ⑤, sang BÁO CÁO" >&2
  else
    buoc "⑤ IAM HẸP: $SA_EMAIL chạy-có-ghi-đè ($VAI_GHI_DE) trên ĐÚNG job $JOB"
    R_IAM_JOB_RC=0
    "${G[@]}" run jobs add-iam-policy-binding "$JOB" --region="$REGION" --member="serviceAccount:$SA_EMAIL" \
        --role="$VAI_GHI_DE" >/dev/null || R_IAM_JOB_RC=$?
    [ "$R_IAM_JOB_RC" -eq 0 ] || echo "⛔ IAM_JOB_LOI: gán $VAI_GHI_DE trên job exit $R_IAM_JOB_RC — sang BÁO CÁO" >&2
  fi

  buoc "⑥ SA đọc được khoá OpenRouter ($BI_MAT_OR)"
  R_SM_RC=0
  "${G[@]}" secrets add-iam-policy-binding "$BI_MAT_OR" --member="serviceAccount:$SA_EMAIL" \
      --role=roles/secretmanager.secretAccessor >/dev/null || R_SM_RC=$?
  [ "$R_SM_RC" -eq 0 ] || echo "⛔ KHOA_CHUA_CO: bí mật $BI_MAT_OR ⛔ gán được (exit $R_SM_RC) — chạy 09 để nạp khoá TRƯỚC" >&2

  if [ "$SA_TU_ACTAS" -eq 1 ]; then
    buoc "⑥b (--sa-tu-actas) SA tự actAs CHÍNH NÓ (iam.serviceAccountUser trên SA, member = SA)"
    "${G[@]}" iam service-accounts add-iam-policy-binding "$SA_EMAIL" --member="serviceAccount:$SA_EMAIL" \
        --role=roles/iam.serviceAccountUser >/dev/null || echo "⛔ ACTAS_LOI" >&2
  fi
fi

# ══════════════════════════════ BÁO CÁO — gửi lại phần này ══════════════════════════════
buoc "BÁO CÁO (KHÔNG chứa mật khẩu/khoá/email) — chép từ dòng này tới hết, gửi lại"
export PROJECT REGION JOB SVC SA_EMAIL DIEM_VAO KIEM THAT MO_HINH IMAGE NGON_MA VAI_GHI_DE QUYEN_GHI_DE BI_MAT_OR CHOT_THAT
export R_DEPLOY_RC="${R_DEPLOY_RC:-}" R_IAM_JOB_RC="${R_IAM_JOB_RC:-}" R_SM_RC="${R_SM_RC:-}"
export R_APIS="$("${G[@]}" services list --enabled --format='value(config.name)' 2>/dev/null | tr '\n' ' ' || true)"
export R_JOB="$("${G[@]}" run jobs describe "$JOB" --region="$REGION" --format=json 2>/dev/null || echo '')"
export R_JIAM="$("${G[@]}" run jobs get-iam-policy "$JOB" --region="$REGION" --format=json 2>/dev/null || echo '')"
PIAM_LOI="$(mktemp)"
export R_PIAM="$("${G[@]}" projects get-iam-policy "$PROJECT" --format=json 2>"$PIAM_LOI" || echo '')"
export R_PIAM_LOI="$(tr '\n' ' ' < "$PIAM_LOI" | cut -c1-1500)"; rm -f "$PIAM_LOI"
export R_SDOC="$("${G[@]}" secrets get-iam-policy fls-staging-pg-fls_doc --format=json 2>/dev/null || echo '')"
export R_SGHI="$("${G[@]}" secrets get-iam-policy fls-staging-pg-fls_ghi --format=json 2>/dev/null || echo '')"
export R_SOR="$("${G[@]}" secrets get-iam-policy "$BI_MAT_OR" --format=json 2>/dev/null || echo '')"
# ⭐ ĐO THẬT 02/12 (chủ chạy trên GCP): vai PREDEFINED (`roles/…`) phải `describe` KHÔNG `--project` — có `--project` gcloud hiểu là vai TUỲ CHỈNH của
#    dự án ⇒ lỗi ⇒ rỗng ⇒ mục "vai … có quyền" = None. Vì vậy ⛔ dùng `"${G[@]}"` ở dòng này.
export R_VAI="$(gcloud --quiet iam roles describe "$VAI_GHI_DE" --format=json 2>/dev/null || echo '')"

python3 - <<'PY'
import json, os, re
e = os.environ
def js(k):
    try: return json.loads(e[k]) if e[k].strip() else None
    except ValueError: return None
def tim(o, khoa):
    """Giá trị ĐẦU TIÊN của `khoa` ở bất kỳ độ sâu nào (khuôn `describe` job ⛔ ghim đường dẫn — như 12)."""
    if isinstance(o, dict):
        if khoa in o: return o[khoa]
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = tim(x, khoa)
            if v is not None: return v
    return None
def thanh_vien(pol, vai, dieu_kien_ok=True):
    if pol is None: return None
    return {m for b in pol.get("bindings", []) or [] if b.get("role") == vai and (dieu_kien_ok or not b.get("condition"))
            for m in b.get("members", [])}
job = js("R_JOB")
ct = (tim(job, "containers") or [{}])[0] if job else {}
env = {x.get("name"): x.get("value") for x in ct.get("env", []) or []}
sa = f'serviceAccount:{e["SA_EMAIL"]}'
_loi = " ".join(e.get("R_PIAM_LOI", "").split())
_ly, _dv = re.search(r"reason: (\S+)", _loi), re.search(r"service: (\S+)", _loi)
nguyen_nhan = f"{_ly.group(1)} {_dv.group(1)}" if _ly and _dv else (_loi[:200] or "gcloud ⛔ trả JSON (⛔ lời lỗi)")
sql_cl = thanh_vien(js("R_PIAM"), "roles/cloudsql.client", dieu_kien_ok=False)
ghi_de_job = thanh_vien(js("R_JIAM"), e["VAI_GHI_DE"])
ghi_de_proj = thanh_vien(js("R_PIAM"), e["VAI_GHI_DE"])
s_doc, s_ghi = thanh_vien(js("R_SDOC"), "roles/secretmanager.secretAccessor"), thanh_vien(js("R_SGHI"), "roles/secretmanager.secretAccessor")
s_or = thanh_vien(js("R_SOR"), "roles/secretmanager.secretAccessor")
vai = js("R_VAI")
co_quyen = None if vai is None else e["QUYEN_GHI_DE"] in (vai.get("includedPermissions") or [])
def so(v):
    try: return int(v)
    except (TypeError, ValueError): return None
that = e["THAT"] == "1"
chot = dict(x.split("=", 1) for x in e["CHOT_THAT"].split(","))
hang = [
  ("project · vùng · job", f'{e["PROJECT"]} · {e["REGION"]} · {e["JOB"]}', None),
  ("ảnh của web (nguồn ảnh job)", e["IMAGE"] or "— (⛔ đọc được service web)", None),
  ("API bật: run · secretmanager · cloudresourcemanager (đếm / 3)",
   len({"run.googleapis.com", "secretmanager.googleapis.com", "cloudresourcemanager.googleapis.com"} & set(e["R_APIS"].split())), 3),
  ("job tồn tại", bool(job), True),
  ("job chạy ĐÚNG ảnh của web (cùng ảnh)", ct.get("image") if job else None, e["IMAGE"] or "(ảnh web)"),
  ("job chạy bằng SA", tim(job, "serviceAccountName") if job else None, e["SA_EMAIL"]),
  ("điểm vào = lo_job.sh", " ".join((ct.get("command") or []) + (ct.get("args") or [])) if job else None, "bash " + e["DIEM_VAO"]),
  ("job ⛔ tự thử lại (maxRetries)", tim(job, "maxRetries") if job else None, 0),
  ("job · ngọn mã (FLS_NGON_MA) = tag ảnh web", env.get("FLS_NGON_MA"), e["NGON_MA"] or "(tag ảnh web)"),
  ("job · FLS_LO_THAT (1 = mô hình THẬT · 0 = GIẢ)", env.get("FLS_LO_THAT"), "1" if that else "0"),
  ("job · FLS_LO_MO_HINH", (env.get("FLS_LO_MO_HINH") or "—") if job else None, e["MO_HINH"] if that else "—"),
  ("job · env chốt THẬT (cho phép gọi API · đường OpenRouter · xác nhận dữ liệu)",
   {k: env[k] for k in chot if k in env} if job else None, chot if that else {}),
  ("job ⛔ mang sẵn FLS_LO_ID · FLS_BUOC (web ghi đè lúc kích)", sorted(k for k in env if k in ("FLS_LO_ID", "FLS_BUOC")) if job else None, []),
  ("job ⛔ mang khoá/mật khẩu trong biến (tên chứa KEY · PASS · SECRET · DSN · TOKEN)",
   sorted(k for k in env if re.search(r"(?i)key|pass|secret|dsn|token", k or "")) if job else None, []),
  ("SA có cloudsql.client mức project (binding ⛔ điều kiện)",
   ("⛔ đọc được chính sách IAM project — " + nguyen_nhan) if sql_cl is None else sa in sql_cl, True),
  (f'vai {e["VAI_GHI_DE"]} có quyền {e["QUYEN_GHI_DE"]} (đo `iam roles describe`)', co_quyen, True),
  ("trên JOB: thành viên có vai chạy-có-ghi-đè = ĐÚNG {SA}", None if ghi_de_job is None else sorted(ghi_de_job), [sa]),
  ("mức PROJECT: ⛔ ai có vai chạy-có-ghi-đè (IAM hẹp — đếm)", None if ghi_de_proj is None else len(ghi_de_proj), 0),
  ("SA đọc được bí mật fls-staging-pg-fls_doc", None if s_doc is None else sa in s_doc, True),
  ("SA đọc được bí mật fls-staging-pg-fls_ghi", None if s_ghi is None else sa in s_ghi, True),
  (f'SA đọc được khoá OpenRouter ({e["BI_MAT_OR"]})', None if s_or is None else sa in s_or, True if that else None),
]
if e["KIEM"] != "1":
    hang[2:2] = [("gcloud run jobs deploy (exit)", so(e["R_DEPLOY_RC"]), 0),
                 ("gcloud run jobs add-iam-policy-binding trên job (exit)", so(e["R_IAM_JOB_RC"]), 0),
                 ("gcloud secrets add-iam-policy-binding khoá OpenRouter (exit)", so(e["R_SM_RC"]), 0)]
_cd = "(job chưa có)" if not job else ("THẬT (" + (env.get("FLS_LO_MO_HINH") or "?") + ")" if env.get("FLS_LO_THAT") == "1" else "GIẢ")
print(f"   chế độ job: {_cd}   (GIẢ = 0 USD, mô hình giả · THẬT = gọi OpenRouter; chốt ở mục 'env chốt THẬT')\n")
do = 0
for ten, gt, mong in hang:
    if mong is None:
        print(f"   {ten:72}  {gt}")
    else:
        ok = gt == mong
        do += not ok
        print(f"   [{'ĐẠT' if ok else 'ĐỎ'}] {ten:70}  {gt!r}  (mong {mong!r})")
print("\n   ⭐ DÙNG: mở link web ⇒ màn Lô ⇒ tải tệp gốc ⇒ 'Đề xuất' / 'Chạy' (web kích job qua goi_job).")
print("   ⚠ Nếu web báo 403 `iam.serviceaccounts.actAs` khi kích job: chạy lại script này với --sa-tu-actas (MỘT lần).")
print(f"\n══ chế độ: {'--kiem (chỉ đọc)' if e['KIEM'] == '1' else 'chạy'} · KẾT: {'ĐẠT' if do == 0 else f'ĐỎ — {do} mục khác mong'}")
raise SystemExit(1 if do else 0)
PY
