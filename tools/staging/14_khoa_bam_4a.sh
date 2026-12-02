#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════════════════════════
#  FLS STAGING · bước 14 — khoá BĂM đặc trưng của A3 (D4): nạp Secret Manager + gắn vào Job `fls-staging-lo` · WO-449 (làn 4A4)
# ══════════════════════════════════════════════════════════════════════════════════════════
#
#  AI CHẠY: CHỦ dự án, trong Google Cloud Shell, SAU 13 (đã có Job `fls-staging-lo`). ⛔ Claude KHÔNG vào GCP, ⛔ thấy khoá — chủ chạy rồi
#  gửi lại PHẦN "BÁO CÁO" (chỉ tên · số đếm — ⛔ khoá, ⛔ email).
#
#    # MÁY CỦA CHỦ (có tệp khoá SA đọc-sheet) — tính khoá, ⛔ dán vào chat:
#    python tools/in_khoa_bam.py --kiem  --sa-json <tệp khoá SA>                       # dấu kiểm chéo, mong KHỚP h:d810bc3415
#    FLS_KT_CHO_TRA=1 python tools/in_khoa_bam.py --in-khoa --sa-json <tệp khoá SA>    # in 64 hex ⇒ chép
#    # CLOUD SHELL:
#    bash tools/staging/14_khoa_bam_4a.sh --project <P> --kiem        # chỉ ĐỌC — mong ĐỎ lần đầu (chưa có bí mật)
#    bash tools/staging/14_khoa_bam_4a.sh --project <P>               # hỏi khoá bằng `read -s` ⇒ Secret Manager + IAM + Job
#    bash tools/staging/14_khoa_bam_4a.sh --project <P> --doi-khoa    # thêm PHIÊN BẢN bí mật mới (đổi khoá)
#
#  Tuỳ chọn: --region (asia-southeast1) · --job (fls-staging-lo) · --bi-mat (fls-staging-khoa-bam) · --sa (fls-staging-app)
#
#  LÀM GÌ (mỗi việc: có rồi ⇒ bỏ qua, ⛔ phá gì đã có):
#   ① bật `secretmanager.googleapis.com`.
#   ② bí mật `--bi-mat`: CHƯA có (hoặc `--doi-khoa`) ⇒ hỏi khoá bằng `read -s` (⛔ vọng ra màn hình, ⛔ argv, ⛔ lịch sử shell); kiểm ĐÚNG 64 hex thường;
#      đưa vào `gcloud secrets create|versions add --data-file=-` qua STDIN (`printf` là lệnh DỰNG SẴN ⇒ ⛔ hiện ở `ps`).
#   ③ `roles/secretmanager.secretAccessor` cho SA CHỈ trên bí mật ấy (MỨC BÍ MẬT — ⛔ project).
#   ④ Job: `gcloud run jobs update --update-env-vars FLS_4A_KHOA_BAM_BI_MAT=<tên bí mật>` — biến mang TÊN bí mật, ⛔ giá trị; `lo_job.sh` đọc khoá lúc chạy
#      (CHỈ bước `chay`) và đặt `FLS_KHOA_BAM_HEX` cho MỘT lệnh python.
#   ⑤ BÁO CÁO — mỗi mục khai `mong`; ĐẠT/ĐỎ hai chiều; exit 1 khi ĐỎ.
#  Luật đo (CLAUDE.md Đ3·Đ5): mục ⛔ ĐO ĐƯỢC ⇒ ĐỎ.
# ══════════════════════════════════════════════════════════════════════════════════════════
set -euo pipefail

PROJECT="" ; REGION="asia-southeast1" ; JOB="fls-staging-lo" ; BI_MAT="fls-staging-khoa-bam" ; SA_NAME="fls-staging-app"
KIEM=0 ; DOI_KHOA=0
while [ $# -gt 0 ]; do
  case "$1" in
    --project)  PROJECT="$2"; shift 2 ;;
    --region)   REGION="$2"; shift 2 ;;
    --job)      JOB="$2"; shift 2 ;;
    --bi-mat)   BI_MAT="$2"; shift 2 ;;
    --sa)       SA_NAME="$2"; shift 2 ;;
    --doi-khoa) DOI_KHOA=1; shift ;;
    --kiem)     KIEM=1; shift ;;
    -h|--help)  sed -n 2,32p "$0"; exit 0 ;;
    *) echo "⛔ tham số lạ: $1" >&2; exit 2 ;;
  esac
done
[ -n "$PROJECT" ] || { echo "⛔ thiếu --project <PROJECT_ID>" >&2; exit 2; }
case "$REGION$JOB$BI_MAT$SA_NAME" in *[!A-Za-z0-9_-]*) echo "⛔ --region/--job/--bi-mat/--sa chỉ gồm [A-Za-z0-9_-]" >&2; exit 2 ;; esac
[ "$KIEM" -eq 0 ] || [ "$DOI_KHOA" -eq 0 ] || { echo "⛔ --kiem ⛔ đi với --doi-khoa (--kiem chỉ ĐỌC)" >&2; exit 2; }
command -v gcloud  >/dev/null || { echo "⛔ không có gcloud — chạy trong Cloud Shell" >&2; exit 2; }
command -v python3 >/dev/null || { echo "⛔ không có python3" >&2; exit 2; }

SA_EMAIL="${SA_NAME}@${PROJECT}.iam.gserviceaccount.com"
BIEN_JOB="FLS_4A_KHOA_BAM_BI_MAT"
G=(gcloud --project="$PROJECT" --quiet)
buoc() { printf '\n── %s\n' "$*"; }
co_bi_mat() { "${G[@]}" secrets describe "$BI_MAT" >/dev/null 2>&1; }

if [ "$KIEM" -eq 0 ]; then
  buoc "① bật secretmanager.googleapis.com"
  "${G[@]}" services enable secretmanager.googleapis.com

  if ! co_bi_mat || [ "$DOI_KHOA" -eq 1 ]; then
    buoc "② khoá băm → bí mật $BI_MAT (read -s ⇒ STDIN, ⛔ vọng ra màn hình)"
    printf 'Dán KHOÁ 64 hex (từ `FLS_KT_CHO_TRA=1 python tools/in_khoa_bam.py --in-khoa …` trên máy của chủ; ⛔ hiện): ' >&2
    read -rs KHOA; printf '\n' >&2
    case "$KHOA" in *[!0-9a-f]*|'') unset KHOA; echo "⛔ KHOA_SAI_DANG: khoá chỉ gồm hex thường 0-9a-f (⛔ in giá trị)" >&2; exit 2 ;; esac
    [ "${#KHOA}" -eq 64 ] || { L="${#KHOA}"; unset KHOA; echo "⛔ KHOA_SAI_DO_DAI: cần 64 ký tự hex, nhận $L" >&2; exit 2; }
    co_bi_mat || "${G[@]}" secrets create "$BI_MAT" --replication-policy=automatic >/dev/null
    printf '%s' "$KHOA" | "${G[@]}" secrets versions add "$BI_MAT" --data-file=- >/dev/null
    unset KHOA
  else
    buoc "② bí mật $BI_MAT đã có — bỏ qua (đổi khoá: --doi-khoa)"
  fi

  buoc "③ SA $SA_EMAIL: secretAccessor CHỈ trên $BI_MAT"
  R_IAM_RC=0
  "${G[@]}" secrets add-iam-policy-binding "$BI_MAT" --member="serviceAccount:$SA_EMAIL" \
      --role=roles/secretmanager.secretAccessor >/dev/null || R_IAM_RC=$?
  [ "$R_IAM_RC" -eq 0 ] || echo "⛔ IAM_LOI: gán secretAccessor trên $BI_MAT exit $R_IAM_RC — sang BÁO CÁO" >&2

  buoc "④ Job $JOB ($REGION): $BIEN_JOB=$BI_MAT (TÊN bí mật, ⛔ giá trị)"
  R_JOB_RC=0
  "${G[@]}" run jobs update "$JOB" --region="$REGION" --update-env-vars="$BIEN_JOB=$BI_MAT" >/dev/null || R_JOB_RC=$?
  [ "$R_JOB_RC" -eq 0 ] || echo "⛔ JOB_UPDATE_LOI: exit $R_JOB_RC (đã chạy 13 chưa?) — sang BÁO CÁO" >&2
fi

buoc "BÁO CÁO (KHÔNG chứa khoá/mật khẩu/email) — chép từ dòng này tới hết, gửi lại"
export BI_MAT SA_EMAIL BIEN_JOB JOB KIEM PROJECT REGION
export R_VER="$("${G[@]}" secrets versions list "$BI_MAT" --filter='state=ENABLED' --format='value(name)' 2>/dev/null | tr '\n' ' ' || true)"
export R_SIAM="$("${G[@]}" secrets get-iam-policy "$BI_MAT" --format=json 2>/dev/null || echo '')"
export R_JOB="$("${G[@]}" run jobs describe "$JOB" --region="$REGION" --format=json 2>/dev/null || echo '')"

python3 - <<'PY'
import json, os
e = os.environ
def js(k):
    try: return json.loads(e[k]) if e[k].strip() else None
    except ValueError: return None
def tim(o, khoa):
    if isinstance(o, dict):
        if khoa in o: return o[khoa]
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = tim(x, khoa)
            if v is not None: return v
    return None
pol, job = js("R_SIAM"), js("R_JOB")
mem = None if pol is None else {m for b in pol.get("bindings", []) or [] if b.get("role") == "roles/secretmanager.secretAccessor" for m in b.get("members", [])}
ct = (tim(job, "containers") or [{}])[0] if job else {}
env = {x.get("name"): x.get("value") for x in ct.get("env", []) or []}
n_ver = len(e["R_VER"].split())
sa = f'serviceAccount:{e["SA_EMAIL"]}'
hang = [
  ("project · vùng · job · bí mật", f'{e["PROJECT"]} · {e["REGION"]} · {e["JOB"]} · {e["BI_MAT"]}', None),
  ("bí mật có ≥ 1 phiên bản ENABLED", n_ver, "≥ 1"),
  ("SA là người đọc (secretAccessor) CỦA bí mật này", None if mem is None else sa in mem, True),
  ("bí mật chỉ có đúng MỘT người đọc (⛔ rộng hơn SA app)", None if mem is None else len(mem), 1),
  (f'Job mang biến {e["BIEN_JOB"]} = tên bí mật', env.get(e["BIEN_JOB"]) if job else None, e["BI_MAT"]),
  ("Job ⛔ mang khoá dạng giá trị (biến FLS_KHOA_BAM_HEX / giá trị 64 hex trong env)", None if job is None else
   ("FLS_KHOA_BAM_HEX" in env or any(isinstance(v, str) and len(v) == 64 and all(c in "0123456789abcdef" for c in v) for v in env.values())), False),
]
do = 0
print("MỤC | MONG | THỰC | KẾT")
for ten, thuc, mong in hang:
    if mong is None:
        print(f"{ten} | — | {thuc} | THÔNG TIN"); continue
    if thuc is None:
        do += 1; print(f"{ten} | {mong} | ⛔ đo được | ĐỎ"); continue
    ok = thuc == mong or (mong == "≥ 1" and thuc >= 1)
    do += 0 if ok else 1
    print(f"{ten} | {mong} | {thuc} | {'ĐẠT' if ok else 'ĐỎ'}")
print(f"══ chế độ: {'--kiem (chỉ đọc)' if e['KIEM'] == '1' else 'dựng'} · KẾT: {'ĐẠT' if do == 0 else 'ĐỎ'} ({do} mục ĐỎ)")
raise SystemExit(0 if do == 0 else 1)
PY
