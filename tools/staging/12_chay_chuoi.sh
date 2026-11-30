#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════════════════════════
#  FLS STAGING · bước 12 — CHẠY CHUỖI BÁO CÁO (HD2 11 gói + cổng HD1) bằng Cloud Run Job, kết quả HIỆN trên link web · WO-387
# ══════════════════════════════════════════════════════════════════════════════════════════
#
#  AI CHẠY: CHỦ dự án, trong Google Cloud Shell (repo đã có), SAU 01 · 02 (đã áp di trú `0028_ket_qua_chuoi`) · 05 · 07.
#  ⛔ Claude KHÔNG vào GCP — chủ chạy, rồi gửi lại PHẦN "BÁO CÁO" ở cuối (⛔ mật khẩu/khoá, ⛔ email).
#
#    bash tools/staging/12_chay_chuoi.sh --project <P> --kiem                       # chỉ ĐỌC — lần chạy mới nhất
#    bash tools/staging/12_chay_chuoi.sh --project <P> --nguoi-chay <tên>           # tạo/cập nhật job ⇒ CHẠY ⇒ báo cáo
#
#  Tuỳ chọn: --region (asia-southeast1) · --job (fls-staging-chuoi) · --service (fls-staging-web: lấy ẢNH của web)
#            --instance (fls-staging)
#
#  ── VÌ SAO Cloud Run Job, ⛔ VM, ⛔ HTTP (lời chủ 30/11 "thao tác nạp dữ liệu và cho chạy ra báo cáo như nào?") ──
#   Chuỗi trên VM (`docker exec … chay_chuoi.sh --ghi`) ghi `hd2_cong.json` TRONG container VM ⇒ web Cloud Run (ảnh
#   riêng, tệp đóng băng trong ảnh) ⛔ thấy: đường "nạp → chạy → xem" ĐỨT ở khâu chạy→xem. Chuỗi nặng (~45 s CPU ·
#   ~800 MB đỉnh — BG-326) ⇒ ⛔ nhét vào một yêu cầu HTTP của web (`--timeout 300`, 1 GiB, `max-instances 1` dùng chung
#   với người xem). Job = CÙNG ảnh với web (⛔ dựng ảnh thứ hai), chạy MỘT lần rồi tắt (≈ 0 USD khi ⛔ chạy), GHI kết quả
#   vào kho (`fls_chuoi_lan`/`fls_chuoi_cong`, chỉ-thêm) ⇒ F03 đọc LẦN MỚI NHẤT ngay ở yêu cầu kế (⛔ deploy lại web).
#
#  LÀM GÌ (mỗi việc: có rồi ⇒ cập nhật, ⛔ phá gì đã có):
#   ① bật API run · logging · cloudresourcemanager (⭐ `CHUOI-R1-03`: ③ và BÁO CÁO gọi `projects add-iam-policy-binding`
#      / `projects get-iam-policy` — cả hai đi qua Cloud Resource Manager; project MỚI để API ấy TẮT ⇒ `SERVICE_DISABLED`;
#      cùng lỗi THẬT 30/11 lần 2 của 07)
#   ② ẢNH = ảnh service web `--service` đang chạy (tag = git HEAD ngắn ⇒ `FLS_NGON_MA`); ⛔ có service ⇒ DỪNG (chạy 07 trước)
#   ③ SA `fls-staging-app` có `cloudsql.client` mức project — gán lại `--condition=None` (project có binding ĐIỀU KIỆN:
#      gcloud ⛔ tương tác từ chối binding thiếu `--condition` — `STG-WEB-R1-03`). API vừa bật CHƯA lan truyền ⇒ thử lại
#      ≤ 4 lần (như 07). Bí mật fls_doc/fls_ghi: CHỈ ĐO (01 cấp).
#   ④ `gcloud run jobs deploy` (GA) — `--command=bash --args=…/chuoi_job.sh` · `--max-retries=0` (chạy lại = lần MỚI do
#      NGƯỜI bấm, ⛔ máy tự nhân đôi) · `--tasks=1` · `--task-timeout=1800s` · `--memory=2Gi` · biến: project · conn ·
#      người chạy · ngọn mã. ⛔ mật khẩu nào trong biến (job đọc Secret Manager LÚC CHẠY).
#   ⑤ `gcloud run jobs execute --wait` (GA) — chờ XONG; rồi `run jobs executions list` lấy lần mới nhất
#   ⑥ đọc nhật ký Cloud Logging của ĐÚNG lần ấy (`resource.type="cloud_run_job"` · `labels.execution_name`); nhật ký trễ
#      ⇒ thử lại ≤ FLS_STG_LAN_DOC_NK lần, mỗi lần chờ FLS_STG_CHO_GIAY giây
#   ⑥b AC-6: job đưa bản Daily Report 3 (IX.TMP, FS1_FS2_gop) mỗi kỳ có dữ liệu phần ngày — CHỈ khi WP-C5c ĐẠT;
#      actor `engine-chuoi:<lần>`; chạy lại ⇒ `khong_doi` (⛔ phiên bản mới). Ký ở F08 (07 `--che-do ghi`).
#   ⑦ BÁO CÁO: mỗi mục khai `mong`; ĐẠT/ĐỎ HAI CHIỀU; exit 1 khi ĐỎ. Tỷ giá chưa ký ⇒ ĐỎ "gói HD2 ĐẠT" + "tháng CHƯA ký"
#      kèm TÊN tháng — ký ở F08 (07 `--che-do ghi --nguoi-ky <tên>`) rồi chạy lại 12.
#
#  ⭐ Tra tài liệu 30/11 (docs.cloud.google.com/sdk/gcloud/reference/run/jobs/{deploy,execute,executions/list}): ba lệnh có
#     ở track MẶC ĐỊNH (trang liệt kê `alpha`/`beta` là "variants also available") và có đủ cờ dùng ở đây. Bài học G-10
#     (`services identity` CHỈ có ở beta — 30/11): giả gcloud của bài thử TỪ CHỐI `beta run jobs …` ⇒ script ⛔ dùng beta.
#     Nhật ký job: `resource.type=cloud_run_job` · `resource.labels.job_name` · `labels.execution_name` (trang "Logging
#     and viewing logs" của Cloud Run) — khoá CHƯA đo trên GCP ⇒ giả định G-12 (BG-388).
#
#  ⛔ KHÔNG làm ở bước 12: đổi quyền Cloud SQL (02) · nạp (04/05) · ký tỷ giá (F08 qua 07 `--che-do ghi`) · đụng service web.
#  Luật đo (CLAUDE.md Đ3·Đ5): mục ⛔ ĐO ĐƯỢC ⇒ ĐỎ (⛔ "không thấy lệch").
# ══════════════════════════════════════════════════════════════════════════════════════════
set -euo pipefail

PROJECT="" ; REGION="asia-southeast1" ; JOB="fls-staging-chuoi" ; SVC="fls-staging-web" ; INSTANCE="fls-staging"
KIEM=0 ; NGUOI_CHAY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --project)    PROJECT="$2"; shift 2 ;;
    --region)     REGION="$2"; shift 2 ;;
    --job)        JOB="$2"; shift 2 ;;
    --service)    SVC="$2"; shift 2 ;;
    --instance)   INSTANCE="$2"; shift 2 ;;
    --nguoi-chay) NGUOI_CHAY="$2"; shift 2 ;;
    --kiem)       KIEM=1; shift ;;
    -h|--help)    sed -n 2,45p "$0"; exit 0 ;;
    *) echo "⛔ tham số lạ: $1" >&2; exit 2 ;;
  esac
done
[ -n "$PROJECT" ] || { echo "⛔ thiếu --project <PROJECT_ID>" >&2; exit 2; }
case "$JOB$SVC$REGION$INSTANCE" in *[!a-z0-9-]*) echo "⛔ --job/--service/--region/--instance chỉ gồm [a-z0-9-]" >&2; exit 2 ;; esac
if [ "$KIEM" -eq 0 ]; then
  [ -n "$NGUOI_CHAY" ] || { echo "⛔ thiếu --nguoi-chay <tên> (tên người bấm chạy — hiện trên F03; ⛔ mặc định)" >&2; exit 2; }
fi
case "$NGUOI_CHAY" in thu@apero.vn|*[!A-Za-z0-9._@-]*) echo "⛔ --nguoi-chay chỉ [A-Za-z0-9._@-] và ⛔ là thu@apero.vn" >&2; exit 2 ;; esac
command -v gcloud  >/dev/null || { echo "⛔ không có gcloud — chạy trong Cloud Shell" >&2; exit 2; }
command -v python3 >/dev/null || { echo "⛔ không có python3" >&2; exit 2; }

SA_EMAIL="fls-staging-app@${PROJECT}.iam.gserviceaccount.com"
DIEM_VAO="/app/tools/staging/app/chuoi_job.sh"
#: = len(tools.do_hd2.GOI_BIET) — bài `test_12_chay_chuoi` ghim hai số bằng nhau (⛔ import do_hd2 ở Cloud Shell).
MONG_GOI=11
CHO_GIAY="${FLS_STG_CHO_GIAY:-15}" ; LAN_DOC_NK="${FLS_STG_LAN_DOC_NK:-8}"
G=(gcloud --project="$PROJECT" --quiet)
#: ⭐ `CHUOI-R1-03` — API mà MỌI lệnh gcloud của script dùng cần: run (jobs) · logging (đọc nhật ký) ·
#: cloudresourcemanager (`projects add-iam-policy-binding` / `get-iam-policy`). Đổi họ lệnh ⇒ đổi ở ĐÂY + mục API đếm.
APIS_12=(run.googleapis.com logging.googleapis.com cloudresourcemanager.googleapis.com)
buoc() { printf '\n── %s\n' "$*"; }
iam_thu_lai() {   # chạy lệnh gcloud; API vừa bật CHƯA lan truyền (SERVICE_DISABLED) ⇒ chờ rồi thử lại (≤ 4 lần); lỗi khác ⇒ trả ngay
  local out i
  for i in 1 2 3 4; do
    if out="$("$@" 2>&1 >/dev/null)"; then return 0; fi
    case "$out" in *SERVICE_DISABLED*|*"has not been used"*) [ "$i" -lt 4 ] && { echo "   (API vừa bật chưa lan truyền — chờ ${CHO_GIAY}s, lần $i/4)"; sleep "$CHO_GIAY"; continue; } ;; esac
    printf '%s\n' "$out" >&2; return 1
  done
  printf '%s\n' "$out" >&2; return 1
}
js_get() {   # $1 = biểu thức python trên `o` (JSON stdin) — in "" khi JSON hỏng/vắng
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

  buoc "① bật API run · logging · cloudresourcemanager"
  "${G[@]}" services enable "${APIS_12[@]}"

  buoc "② ảnh = ảnh web $SVC: $IMAGE (ngọn mã $NGON_MA)"
  CONN="$("${G[@]}" sql instances describe "$INSTANCE" --format='value(connectionName)')"
  [ -n "$CONN" ] || { echo "⛔ không đọc được connectionName của $INSTANCE — bước 01 chưa chạy?" >&2; exit 2; }

  buoc "③ SA $SA_EMAIL: cloudsql.client (mức project, --condition=None)"
  iam_thu_lai "${G[@]}" projects add-iam-policy-binding "$PROJECT" --member="serviceAccount:$SA_EMAIL" \
      --role=roles/cloudsql.client --condition=None \
    || { echo "⛔ IAM_LOI: không gán được cloudsql.client cho SA (lời gcloud ở trên) — sang BÁO CÁO" >&2; }

  buoc "④ Cloud Run Job $JOB ($REGION) — tạo/cập nhật"
  R_DEPLOY_RC=0
  "${G[@]}" run jobs deploy "$JOB" --region="$REGION" --image="$IMAGE" --service-account="$SA_EMAIL" \
      --command=bash --args="$DIEM_VAO" \
      --set-env-vars="FLS_STG_PROJECT=$PROJECT,FLS_STG_CONN=$CONN,FLS_STG_NGUOI_CHAY=$NGUOI_CHAY,FLS_NGON_MA=$NGON_MA" \
      --cpu=1 --memory=2Gi --tasks=1 --parallelism=1 --max-retries=0 --task-timeout=1800s || R_DEPLOY_RC=$?
  if [ "$R_DEPLOY_RC" -ne 0 ]; then
    echo "⛔ JOB_DEPLOY_LOI: gcloud run jobs deploy exit $R_DEPLOY_RC — bỏ ⑤, sang BÁO CÁO" >&2
  else
    buoc "⑤ CHẠY — gcloud run jobs execute --wait (chuỗi ~1 phút khi đủ chữ ký; vài giây khi FX_CHAN)"
    R_EXEC_RC=0
    "${G[@]}" run jobs execute "$JOB" --region="$REGION" --wait || R_EXEC_RC=$?
    [ "$R_EXEC_RC" -eq 0 ] || echo "⛔ JOB_CHAY_LOI: gcloud run jobs execute exit $R_EXEC_RC — xem BÁO CÁO + nhật ký" >&2
  fi
fi

# ══════════════════════════════ BÁO CÁO — gửi lại phần này ══════════════════════════════
buoc "BÁO CÁO (KHÔNG chứa mật khẩu/khoá/email) — chép từ dòng này tới hết, gửi lại"
export PROJECT REGION JOB SVC SA_EMAIL DIEM_VAO KIEM NGUOI_CHAY IMAGE NGON_MA MONG_GOI
export R_DEPLOY_RC="${R_DEPLOY_RC:-}" R_EXEC_RC="${R_EXEC_RC:-}"
export R_APIS="$("${G[@]}" services list --enabled --format='value(config.name)' 2>/dev/null | tr '\n' ' ' || true)"
export R_JOB="$("${G[@]}" run jobs describe "$JOB" --region="$REGION" --format=json 2>/dev/null || echo '')"
PIAM_LOI="$(mktemp)"                                  # ⛔ nuốt lỗi: `SERVICE_DISABLED` ⇒ mục SA ĐỎ phải NÊU nguyên nhân (⛔ "None")
export R_PIAM="$("${G[@]}" projects get-iam-policy "$PROJECT" --format=json 2>"$PIAM_LOI" || echo '')"
export R_PIAM_LOI="$(tr '\n' ' ' < "$PIAM_LOI" | cut -c1-1500)"; rm -f "$PIAM_LOI"
export R_SDOC="$("${G[@]}" secrets get-iam-policy fls-staging-pg-fls_doc --format=json 2>/dev/null || echo '')"
export R_SGHI="$("${G[@]}" secrets get-iam-policy fls-staging-pg-fls_ghi --format=json 2>/dev/null || echo '')"
export R_EXECS="$("${G[@]}" run jobs executions list --job="$JOB" --region="$REGION" --format=json 2>/dev/null || echo '')"
EXEC="$(printf '%s' "$R_EXECS" | js_get 'sorted(o, key=lambda x: (x.get("metadata",{}).get("creationTimestamp",""), x.get("metadata",{}).get("name","")))[-1]["metadata"]["name"]')"
export EXEC
R_NK=""
if [ -n "$EXEC" ]; then
  for i in $(seq 1 "$LAN_DOC_NK"); do
    R_NK="$("${G[@]}" logging read "resource.type=\"cloud_run_job\" AND resource.labels.job_name=\"$JOB\" AND labels.execution_name=\"$EXEC\" AND textPayload:\"CHUOI_\"" \
        --limit=100 --freshness=2d --format='value(textPayload)' 2>/dev/null || true)"
    printf '%s\n' "$R_NK" | grep -q '^CHUOI_KQ ' && break
    [ "$i" -lt "$LAN_DOC_NK" ] && { echo "   (nhật ký lần $EXEC chưa có dòng CHUOI_KQ — chờ ${CHO_GIAY}s, lần $i/$LAN_DOC_NK)"; sleep "$CHO_GIAY"; }
  done
fi
export R_NK

python3 - <<'PY'
import json, os, re
e = os.environ
def js(k):
    try: return json.loads(e[k]) if e[k].strip() else None
    except ValueError: return None
def tim(o, khoa):
    """Giá trị ĐẦU TIÊN của `khoa` ở bất kỳ độ sâu nào — khuôn `describe` của job (v1 Job lồng 4 tầng template) ⛔ ghim
    đường dẫn: đổi khuôn ⇒ vẫn đọc được; ⛔ có ⇒ None ⇒ mục ĐỎ (Đ5)."""
    if isinstance(o, dict):
        if khoa in o: return o[khoa]
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = tim(x, khoa)
            if v is not None: return v
    return None
job = js("R_JOB")
ct = (tim(job, "containers") or [{}])[0] if job else {}
env = {x.get("name"): x.get("value") for x in ct.get("env", []) or []}
def thanh_vien(pol, vai, dieu_kien_ok=True):
    if pol is None: return None
    return {m for b in pol.get("bindings", []) or [] if b.get("role") == vai and (dieu_kien_ok or not b.get("condition"))
            for m in b.get("members", [])}
sa = f'serviceAccount:{e["SA_EMAIL"]}'
# ⭐ `CHUOI-R1-03`: ⛔ nuốt lỗi (`2>/dev/null` cũ ⇒ "None (mong True)" ⛔ nói gì). Nêu NGUYÊN NHÂN: `reason` + `service` của
#   ErrorInfo (vd `SERVICE_DISABLED cloudresourcemanager.googleapis.com`), ⛔ có ⇒ 200 ký tự đầu của lời gcloud.
_loi_piam = " ".join(e.get("R_PIAM_LOI", "").split())
_m_ly, _m_dv = re.search(r"reason: (\S+)", _loi_piam), re.search(r"service: (\S+)", _loi_piam)
nguyen_nhan_piam = f"{_m_ly.group(1)} {_m_dv.group(1)}" if _m_ly and _m_dv else (_loi_piam[:200] or "gcloud ⛔ trả JSON (⛔ lời lỗi)")
sql_cl = thanh_vien(js("R_PIAM"), "roles/cloudsql.client", dieu_kien_ok=False)
s_doc = thanh_vien(js("R_SDOC"), "roles/secretmanager.secretAccessor")
s_ghi = thanh_vien(js("R_SGHI"), "roles/secretmanager.secretAccessor")
ex = js("R_EXECS")
lan = None
if isinstance(ex, list) and ex:
    lan = sorted(ex, key=lambda x: (x.get("metadata", {}).get("creationTimestamp", ""), x.get("metadata", {}).get("name", "")))[-1]
lan_st = (lan or {}).get("status", {}) or {}
nk = [l.strip() for l in e["R_NK"].splitlines() if l.strip()]
kq_dong = [l for l in nk if l.startswith("CHUOI_KQ ")]
kq = dict(x.split("=", 1) for x in kq_dong[-1].split()[1:] if "=" in x) if kq_dong else {}
goi = [l for l in nk if l.startswith("CHUOI_GOI ")]
dr3_ky = [l.split()[1].split("=", 1)[1] for l in nk if l.startswith("CHUOI_DR3 ")]
def so(v):
    try: return int(v)
    except (TypeError, ValueError): return None
goi_chay = so((kq.get("goi_hd2") or "").split("/")[0]) if kq else None
hang = [
  ("project · vùng · job", f'{e["PROJECT"]} · {e["REGION"]} · {e["JOB"]}', None),
  ("ảnh của web (nguồn ảnh job)", e["IMAGE"] or "— (⛔ đọc được service web)", None),
  ("API bật: run · logging · cloudresourcemanager (đếm / 3)",
   len({"run.googleapis.com", "logging.googleapis.com", "cloudresourcemanager.googleapis.com"} & set(e["R_APIS"].split())), 3),
  ("job tồn tại", bool(job), True),
  ("job chạy ĐÚNG ảnh của web (cùng ảnh)", ct.get("image") if job else None, e["IMAGE"] or "(ảnh web)"),
  ("job chạy bằng SA", tim(job, "serviceAccountName") if job else None, e["SA_EMAIL"]),
  ("điểm vào = chuoi_job.sh", " ".join((ct.get("command") or []) + (ct.get("args") or [])) if job else None,
   "bash " + e["DIEM_VAO"]),
  ("job ⛔ tự thử lại (maxRetries)", tim(job, "maxRetries") if job else None, 0),
  ("job · ngọn mã (FLS_NGON_MA) = tag ảnh web", env.get("FLS_NGON_MA"), e["NGON_MA"] or "(tag ảnh web)"),
  ("job · người chạy (FLS_STG_NGUOI_CHAY)" + (" (thông tin)" if e["KIEM"] == "1" else ""), env.get("FLS_STG_NGUOI_CHAY"),
   None if e["KIEM"] == "1" else e["NGUOI_CHAY"]),
  ("SA có cloudsql.client mức project (binding ⛔ điều kiện)",
   ("⛔ đọc được chính sách IAM project — " + nguyen_nhan_piam) if sql_cl is None else sa in sql_cl, True),
  ("SA đọc được bí mật fls-staging-pg-fls_doc", None if s_doc is None else sa in s_doc, True),
  ("SA đọc được bí mật fls-staging-pg-fls_ghi", None if s_ghi is None else sa in s_ghi, True),
  ("lần chạy mới nhất (execution — thông tin)", e["EXEC"] or "— (chưa chạy lần nào)", None),
  ("lần chạy mới nhất XONG thành công (succeededCount = 1)", (lan_st.get("succeededCount") == 1) if lan else None, True),
  ("nhật ký · dòng CHUOI_KQ của lần này", bool(kq), True),
  (f"gói HD2 đã CHẠY (đếm / {e['MONG_GOI']})", goi_chay, int(e["MONG_GOI"])),
  ("khối HD1 đã chạy", kq.get("hd1"), "co"),
  ("dòng thêm vào fls_chuoi_lan (đếm)", so(kq.get("dong_lan")), 1),
  (f"dòng thêm vào fls_chuoi_cong (đếm = {e['MONG_GOI']} gói + HD1)", so(kq.get("dong_cong")), int(e["MONG_GOI"]) + 1),
  ("lần mới nhất ĐỌC LẠI qua hàm của cửa (vai fls_doc) = lần này", kq.get("doc_lai"), e["EXEC"] or "(lần này)"),
  ("ngọn mã của lần = tag ảnh job", kq.get("ngon_ma"), env.get("FLS_NGON_MA") or "(tag ảnh job)"),
  (f"gói HD2 ĐẠT (đếm / {e['MONG_GOI']})", so(kq.get("hd2_dat")), int(e["MONG_GOI"])),
  ("tháng IX.FX CHƯA ký (đếm, từ kho — ⛔ kể tháng LẠC)", so(kq.get("chua_ky")), 0),
  ("tháng IX.FX trong kho (mẫu số — thông tin)", kq.get("thang_fx", "—"), None),
  ("tháng CHƯA ký (thông tin — ký ở F08 rồi chạy lại 12)", kq.get("chua_ky_ds", "—"), None),
  ("FX_CHAN — tháng chặn gói (thông tin)", kq.get("fx_chan", "—"), None),
  # ── AC-6: bản Daily Report 3 (IX.TMP) mỗi kỳ có dữ liệu phần NGÀY — người ký ký ở F08 (chế độ ghi) ──
  ("Daily Report 3 · mọi kỳ có dữ liệu đã có bản IX.TMP (mới + ⛔ đổi = số kỳ > 0)",
   (so(kq.get("dr3_ky")) or 0) > 0 and (so(kq.get("dr3_moi")) or 0) + (so(kq.get("dr3_khong_doi")) or 0) == so(kq.get("dr3_ky"))
   if kq else None, True),
  ("Daily Report 3 · kỳ có dữ liệu / bản MỚI / ⛔ đổi (thông tin)",
   f'{kq.get("dr3_ky", "—")} / {kq.get("dr3_moi", "—")} / {kq.get("dr3_khong_doi", "—")}', None),
  ("Daily Report 3 · kỳ đã đưa (thông tin)", ",".join(dr3_ky) or "—", None),
  ("Daily Report 3 · lý do ⛔ đưa (thông tin)", (kq.get("dr3_ly_do") or "—").replace("_", " "), None),
]
for l in goi:                                   # mỗi gói một dòng thông tin (⛔ mong — ĐẠT/ĐỎ ở hai mục đếm trên)
    p = l.split(" ly_do=", 1)
    hang.append((f"  · {p[0].split()[1]}", " ".join(p[0].split()[2:]) + (f" · {p[1][:140]}" if len(p) > 1 and p[1] != "-" else ""), None))
if e["KIEM"] != "1":
    hang[2:2] = [("gcloud run jobs deploy (exit)", so(e["R_DEPLOY_RC"]), 0),
                 ("gcloud run jobs execute --wait (exit)", so(e["R_EXEC_RC"]), 0)]
do = 0
for ten, gt, mong in hang:
    if mong is None:
        print(f"   {ten:72}  {gt}")
    else:
        ok = gt == mong
        do += not ok
        print(f"   [{'ĐẠT' if ok else 'ĐỎ'}] {ten:70}  {gt!r}  (mong {mong!r})")
print(f"\n   ⭐ XEM: mở link web (07) ⇒ F03 'Cổng hôm nay' ⇒ dòng 'Nguồn số HD1 · HD2: kết quả lưu ở kho lần {e['EXEC'] or '…'}' (⛔ 'kho' ⇒ số tính từ sổ: đầu vào là ảnh đóng băng + config)")
print(f"\n══ chế độ: {'--kiem (chỉ đọc)' if e['KIEM'] == '1' else 'chạy'} · KẾT: {'ĐẠT' if do == 0 else f'ĐỎ — {do} mục khác mong'}")
raise SystemExit(1 if do else 0)
PY
