# -*- coding: utf-8 -*-
"""Bài thử bước 13 — `WO-427` AC-D3: `tools/staging/13_job_lo.sh` + `app/lo_job.sh` (gcloud GIẢ có trạng thái, ⛔ GCP thật).

  ⓐ GCLOUD: lệnh GHI ⊆ tập cho phép · deploy đúng cờ/biến · IAM HẸP: vai chạy-có-ghi-đè gán ĐÚNG MỘT LẦN, ở MỨC JOB (bài đếm
     vai = đúng 1 job) · ⛔ khoá/mật khẩu trong argv · log · biến job · phá từng thứ ⇒ ĐÚNG tập mục ĐỎ (so `==`, Đ5).
  ⓑ `lo_job.sh` CHẠY (python GIẢ ghi lại argv/env; Secret Manager GIẢ): hai vai pgpass · khoá OpenRouter CHỈ khi THẬT và CHỈ
     trong env của tiến trình python · thiếu khoá ⇒ DỪNG TRƯỚC proxy · biến sai ⇒ exit 2 TRƯỚC khi đọc bí mật.
Giả ⛔ chứng được: tên vai `roles/run.jobsExecutorWithOverrides` · actAs của SA tự kích job ⇒ giả định có tên ở `BG-428`; BÁO CÁO của
13 ĐO tên vai (`iam roles describe`) để chủ thấy ĐỎ nếu sai.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys

import pytest

from tests.staging import ho_tro as H

S13 = H.STG / "13_job_lo.sh"
LO_JOB = H.STG / "app" / "lo_job.sh"
GCLOUD_GIA = H.GOC / "tests" / "staging" / "gcloud_gia.py"
TAG = "abc1234"
IMAGE = f"asia-southeast1-docker.pkg.dev/du-an-gia/fls/fls-app:{TAG}"
SA = "fls-staging-app@du-an-gia.iam.gserviceaccount.com"
SA_M = "serviceAccount:" + SA
VAI = "roles/run.jobsExecutorWithOverrides"
KHOA_GIA = "sk-or-DUMMY-" + "k" * 24
GHI_CHO_PHEP = ("services enable", "projects add-iam-policy-binding", "run jobs deploy", "run jobs add-iam-policy-binding",
                "secrets add-iam-policy-binding")
DOC = ("services list", "run services describe", "sql instances describe", "run jobs describe", "run jobs get-iam-policy",
       "projects get-iam-policy", "secrets get-iam-policy", "iam roles describe")
#: Số mục có `mong` của BÁO CÁO khi dựng lần đầu: 3 exit + 18 mục (thêm mục "env chốt THẬT" ở vòng sửa R1) = 21 ở GIẢ; mục khoá
#: OpenRouter chỉ có `mong` khi THẬT ⇒ 22 — đổi thì ghi lại bản khai.
MONG_DAT_GIA = 21
MONG_DAT_THAT = 22
#: Ba biến CHỐT của đường THẬT (`mo_hinh.kiem_chot_that`): lời cho phép + chọn đường + xác nhận dữ liệu đi qua OpenRouter — `R1-01`.
CHOT_THAT = {"FLS_CHO_GOI_API": "1", "FLS_NHA_CUNG_CAP": "openrouter", "FLS_OPENROUTER_DU_LIEU_XAC_NHAN": "1"}


def _svc():
    return {"spec": {"template": {"spec": {"containers": [{"image": IMAGE}]}}}}


def _bi_mat():
    iam = [{"role": "roles/secretmanager.secretAccessor", "members": [SA_M]}]
    return {"fls-staging-pg-fls_doc": {"versions": ["x"], "iam": list(iam)}, "fls-staging-pg-fls_ghi": {"versions": ["x"], "iam": list(iam)},
            "fls-staging-openrouter-key": {"versions": ["x"], "iam": []}}


class Gcp:
    def __init__(self, thu_muc, **them):
        self.dir = thu_muc
        self.tt = thu_muc / "trang_thai.json"
        self.log = thu_muc / "trang_thai.json.log"
        shutil.copy(GCLOUD_GIA, thu_muc / "gcloud")
        (thu_muc / "gcloud").chmod(0o755)
        s = {"apis": [], "conn": "du-an-gia:asia-southeast1:fls-staging", "anh_tags": [TAG], "quyen": [], "run": _svc(),
             "secrets": _bi_mat(), "crm_tat": True}
        s.update(them)
        self.dat(s)

    def doc(self):
        return json.loads(self.tt.read_text(encoding="utf-8"))

    def dat(self, s):
        self.tt.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")

    def sua(self, f):
        s = self.doc()
        f(s)
        self.dat(s)

    def lenh(self):
        if not self.log.exists():
            return []
        return [re.sub(r"^(--project=\S+ )?--quiet ", "", d) for d in self.log.read_text(encoding="utf-8").splitlines()]

    def chay(self, *args, env_them=None):
        env = dict(os.environ, PATH=f"{self.dir}{os.pathsep}{os.environ['PATH']}", FLS_GIA_TRANG_THAI=str(self.tt),
                   PYTHONUTF8="1", FLS_STG_CHO_GIAY="0")
        env.update(env_them or {})
        return subprocess.run(["bash", str(S13), "--project", "du-an-gia", *args], capture_output=True, text=True, env=env, timeout=300)


@pytest.fixture
def gcp(tmp_path):
    return Gcp(tmp_path)


def _ghi(lenh):
    return [l for l in lenh if not l.startswith(DOC)]


def _env_job(g):
    ct = g.doc()["job"]["spec"]["template"]["spec"]["template"]["spec"]["containers"][0]
    return {x["name"]: x["value"] for x in ct["env"]}


# ══ ⓐ GCLOUD ═════════════════════════════════════════════════════════════════════════════════════════════════════
def test_dung_tu_trong_ra_DAT_lenh_GA_va_condition_None(gcp):
    r = gcp.chay()
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]
    assert "KẾT: ĐẠT" in r.stdout and not H.muc_do(r.stdout)
    n_dat = len([k for k, v in H.dong_bao_cao(r.stdout).items() if v == "ĐẠT"])
    assert n_dat == MONG_DAT_GIA, f"số mục có `mong` = {n_dat} (mong {MONG_DAT_GIA}) — đổi thì ghi lại bản khai"
    lenh = gcp.lenh()
    ghi = _ghi(lenh)
    assert not [l for l in ghi if not l.startswith(GHI_CHO_PHEP)], ghi
    assert not [l for l in lenh if l.startswith(("beta ", "alpha "))], "⛔ track beta/alpha (G-10)"
    assert not [l for l in lenh if re.search(r"\b(compute|firewall|sql users|delete|run deploy|services update|jobs execute)\b", l)]
    iam = [l for l in ghi if l.startswith("projects add-iam-policy-binding")]
    assert iam and all("--condition=None" in l for l in iam) and all("--role=roles/cloudsql.client" in l for l in iam), iam
    dep = next(l for l in ghi if l.startswith("run jobs deploy"))
    assert dep.startswith("run jobs deploy fls-staging-lo ")
    for c in (f"--image={IMAGE}", f"--service-account={SA}", "--command=bash", "--args=/app/tools/staging/app/lo_job.sh",
              "--max-retries=0", "--tasks=1", "--memory=2Gi", "--task-timeout=1800s"):
        assert c in dep.split(), (c, dep)
    assert _env_job(gcp) == {"FLS_STG_PROJECT": "du-an-gia", "FLS_STG_CONN": "du-an-gia:asia-southeast1:fls-staging",
                             "FLS_NGON_MA": TAG, "FLS_LO_THAT": "0"}                  # ⛔ FLS_LO_ID · FLS_BUOC · khoá · mật khẩu


def test_R1_01_GIA_KHONG_dat_ba_bien_chot_va_bao_cao_noi_GIA(gcp):
    """`13` ⛔ `--that` ⇒ Job KHÔNG mang chốt nào (⛔ cho phép gọi API ngầm) và BÁO CÁO nói rõ chế độ GIẢ."""
    r = gcp.chay()
    assert r.returncode == 0, r.stdout[-1500:]
    assert [k for k in CHOT_THAT if k in _env_job(gcp)] == []
    assert "chế độ job: GIẢ" in r.stdout and "chế độ job: THẬT" not in r.stdout


def test_DO_THAT_02_12_gia_TU_CHOI_describe_vai_predefined_khi_co_project(tmp_path):
    """Lỗi THẬT chủ đo trên GCP: `gcloud --project=P iam roles describe roles/…` ⇒ lỗi (vai bị hiểu là vai TUỲ CHỈNH của dự án). Giả phải CẮN
    đúng như vậy (Đ5) — ⛔ thì bài dưới xanh vô nghĩa; KHÔNG `--project` ⇒ qua."""
    g = Gcp(tmp_path)
    env = dict(os.environ, FLS_GIA_TRANG_THAI=str(g.tt))
    cmd = [sys.executable, str(g.dir / "gcloud")]
    r = subprocess.run(cmd + ["--project=du-an-gia", "--quiet", "iam", "roles", "describe", VAI, "--format=json"],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "WITHOUT --project" in r.stderr and r.stdout == ""
    r2 = subprocess.run(cmd + ["--quiet", "iam", "roles", "describe", VAI, "--format=json"], capture_output=True, text=True, env=env)
    assert r2.returncode == 0 and "run.jobs.runWithOverrides" in json.loads(r2.stdout)["includedPermissions"]


def test_DO_THAT_02_12_13_goi_describe_vai_KHONG_project(gcp):
    """Dòng THÔ của nhật ký gcloud (còn nguyên `--project`): `iam roles describe` ⛔ mang `--project`; mọi lệnh khác của 13 vẫn có.
    Mẫu số: đúng 1 lần gọi; và BÁO CÁO đo ra `True` (⛔ `None`)."""
    r = gcp.chay()
    assert r.returncode == 0, r.stdout[-1500:]
    tho = gcp.log.read_text(encoding="utf-8").splitlines()
    vai = [l for l in tho if " iam roles describe " in " " + l + " "]
    assert len(vai) == 1 and "--project" not in vai[0], vai
    assert all("--project=du-an-gia" in l for l in tho if l not in vai), [l for l in tho if "--project" not in l]
    assert re.search(r"\[ĐẠT\] vai roles/run.jobsExecutorWithOverrides có quyền run.jobs.runWithOverrides .*True", r.stdout)


def test_IAM_HEP_vai_ghi_de_gan_DUNG_MOT_LAN_o_muc_JOB__bai_dem_vai_bang_1_job(gcp):
    assert gcp.chay().returncode == 0
    ghi = _ghi(gcp.lenh())
    vai = [l for l in ghi if f"--role={VAI}" in l]
    assert len(vai) == 1 and vai[0].startswith("run jobs add-iam-policy-binding fls-staging-lo "), vai
    assert f"--member={SA_M}" in vai[0].split() and "--region=asia-southeast1" in vai[0].split()
    s = gcp.doc()
    assert s["job_iam"] == [{"role": VAI, "members": [SA_M]}]                         # ĐÚNG 1 vai · 1 thành viên · ở job
    assert [q["role"] for q in s["quyen"]] == ["roles/cloudsql.client"], s["quyen"]   # mức PROJECT: ⛔ vai ghi-đè
    assert not [l for l in ghi if l.startswith("run services add-iam-policy-binding")]


def test_khoa_OpenRouter_secretAccessor_CHI_tren_dung_bi_mat(gcp):
    assert gcp.chay().returncode == 0
    s = gcp.doc()["secrets"]
    assert s["fls-staging-openrouter-key"]["iam"] == [{"role": "roles/secretmanager.secretAccessor", "members": [SA_M]}]
    assert len(s["fls-staging-pg-fls_doc"]["iam"]) == len(s["fls-staging-pg-fls_ghi"]["iam"]) == 1       # ⛔ đụng bí mật khác
    sm = [l for l in _ghi(gcp.lenh()) if l.startswith("secrets add-iam-policy-binding")]
    assert len(sm) == 1 and sm[0].split()[2] == "fls-staging-openrouter-key"


def test_that_mo_hinh_dat_bien_job_va_bao_cao_mong_dung(gcp):
    r = gcp.chay("--that", "--mo-hinh", "sonnet")
    assert r.returncode == 0, r.stdout[-2500:]
    assert _env_job(gcp)["FLS_LO_THAT"] == "1" and _env_job(gcp)["FLS_LO_MO_HINH"] == "sonnet"
    assert {k: _env_job(gcp).get(k) for k in CHOT_THAT} == CHOT_THAT                    # R1-01: đủ ba chốt trên Job
    assert "chế độ job: THẬT (sonnet)" in r.stdout
    assert len([k for k, v in H.dong_bao_cao(r.stdout).items() if v == "ĐẠT"]) == MONG_DAT_THAT


@pytest.mark.parametrize("args,mau", [(("--that",), "--mo-hinh"), (("--mo-hinh", "sonnet"), "--that"),
                                      (("--that", "--mo-hinh", "gpt"), "--mo-hinh"), (("--job", "Job_La"), "chỉ gồm"),
                                      (("--la",), "tham số lạ")])
def test_tham_so_xau_exit_2_va_0_lenh_gcloud(gcp, args, mau):
    r = gcp.chay(*args)
    assert r.returncode == 2 and mau in r.stderr, r.stderr
    assert gcp.lenh() == []


def test_khoa_KHONG_vao_argv_log_bien_job_hay_bao_cao(gcp):
    """Chủ có `OPENROUTER_API_KEY` trong shell Cloud Shell ⇒ script ⛔ chép nó đi đâu."""
    r = gcp.chay("--that", "--mo-hinh", "opus", env_them={"OPENROUTER_API_KEY": KHOA_GIA})
    assert r.returncode == 0, r.stdout[-1500:]
    toan = r.stdout + r.stderr + gcp.log.read_text(encoding="utf-8") + gcp.tt.read_text(encoding="utf-8")
    assert KHOA_GIA not in toan and "sk-or-" not in toan
    assert not [k for k in _env_job(gcp) if re.search(r"(?i)key|pass|secret|dsn|token", k)]


def test_kiem_CHI_DOC_0_lenh_ghi(gcp):
    assert gcp.chay().returncode == 0
    n, truoc = len(gcp.lenh()), gcp.doc()
    r = gcp.chay("--kiem")
    assert r.returncode == 0, r.stdout[-2500:]
    assert _ghi(gcp.lenh()[n:]) == [] and gcp.doc() == truoc
    assert "chế độ: --kiem" in r.stdout


def test_chua_co_web_thi_exit_2_va_0_lenh_ghi(tmp_path):
    g = Gcp(tmp_path, run=None)
    r = g.chay()
    assert r.returncode == 2 and "CHUA_CO_WEB" in r.stderr and _ghi(g.lenh()) == []


def test_chay_lai_bat_bien__job_iam_van_DUNG_tap_thanh_vien(gcp):
    assert gcp.chay().returncode == 0
    r2 = gcp.chay()
    assert r2.returncode == 0 and not H.muc_do(r2.stdout), r2.stdout[-1500:]
    assert {m for b in gcp.doc()["job_iam"] for m in b["members"]} == {SA_M}


def test_sa_tu_actas_chi_khi_xin__mac_dinh_0_lenh_service_accounts(gcp):
    assert gcp.chay().returncode == 0
    assert not [l for l in gcp.lenh() if l.startswith("iam service-accounts")]
    assert gcp.chay("--sa-tu-actas").returncode == 0
    a = [l for l in gcp.lenh() if l.startswith("iam service-accounts add-iam-policy-binding")]
    assert len(a) == 1 and f"--member={SA_M}" in a[0] and "--role=roles/iam.serviceAccountUser" in a[0]


def test_deploy_hong_thi_exit_1_bo_IAM_job_va_DO_dung_muc(tmp_path):
    g = Gcp(tmp_path, anh_tags=["khac"])
    r = g.chay()
    assert r.returncode == 1 and "JOB_DEPLOY_LOI" in r.stderr
    assert not [l for l in g.lenh() if l.startswith("run jobs add-iam-policy-binding")]
    assert "gcloud run jobs deploy (exit)" in H.muc_do(r.stdout) and "job tồn tại" in H.muc_do(r.stdout)


def test_ten_vai_SAI_thi_IAM_job_do_va_bao_cao_DO_dung_tap(gcp):
    """Giả định chưa kiểm của tên vai: nếu GCP không biết vai ấy ⇒ 13 ĐỎ (⛔ xanh suông)."""
    gcp.sua(lambda s: s.update(vai_ton_tai=["roles/run.invoker"], quyen_vai={"roles/run.invoker": ["run.jobs.run"]}))
    r = gcp.chay()
    assert r.returncode == 1 and "IAM_JOB_LOI" in r.stderr
    assert H.muc_do(r.stdout) == {"gcloud run jobs add-iam-policy-binding trên job (exit)",
                                  f"vai {VAI} có quyền run.jobs.runWithOverrides (đo `iam roles describe`)",
                                  "trên JOB: thành viên có vai chạy-có-ghi-đè = ĐÚNG {SA}"}, r.stdout


def _pha(g, f):
    assert g.chay("--that", "--mo-hinh", "sonnet").returncode == 0
    g.sua(f)
    r = g.chay("--kiem", "--that", "--mo-hinh", "sonnet")
    return H.muc_do(r.stdout)


@pytest.mark.parametrize("ten,pha,mong_do", [
    ("them_thanh_vien_job", lambda s: s["job_iam"].append({"role": VAI, "members": ["user:ke.la@vi-du.vn"]}),
     {"trên JOB: thành viên có vai chạy-có-ghi-đè = ĐÚNG {SA}"}),
    ("vai_muc_project", lambda s: s["quyen"].append({"lenh": "projects add-iam-policy-binding", "role": VAI, "member": SA_M}),
     {"mức PROJECT: ⛔ ai có vai chạy-có-ghi-đè (IAM hẹp — đếm)"}),
    ("vai_thieu_quyen", lambda s: s.update(quyen_vai={VAI: ["run.jobs.run"]}),
     {f"vai {VAI} có quyền run.jobs.runWithOverrides (đo `iam roles describe`)"}),
    ("mat_khoa_or", lambda s: s["secrets"]["fls-staging-openrouter-key"].update(iam=[]),
     {"SA đọc được khoá OpenRouter (fls-staging-openrouter-key)"}),
    ("job_mang_lo_id", lambda s: s["job"]["spec"]["template"]["spec"]["template"]["spec"]["containers"][0]["env"].append(
        {"name": "FLS_LO_ID", "value": "1"}), {"job ⛔ mang sẵn FLS_LO_ID · FLS_BUOC (web ghi đè lúc kích)"}),
    ("job_mang_khoa", lambda s: s["job"]["spec"]["template"]["spec"]["template"]["spec"]["containers"][0]["env"].append(
        {"name": "OPENROUTER_API_KEY", "value": "x"}),
     {"job ⛔ mang khoá/mật khẩu trong biến (tên chứa KEY · PASS · SECRET · DSN · TOKEN)"}),
    ("job_tu_thu_lai", lambda s: s["job"]["spec"]["template"]["spec"]["template"]["spec"].update(maxRetries=3),
     {"job ⛔ tự thử lại (maxRetries)"}),
    ("sai_diem_vao", lambda s: s["job"]["spec"]["template"]["spec"]["template"]["spec"]["containers"][0].update(args=["/x.sh"]),
     {"điểm vào = lo_job.sh"}),
    ("that_thieu_mot_chot", lambda s: [e for e in s["job"]["spec"]["template"]["spec"]["template"]["spec"]["containers"][0]["env"]
                                       if e["name"] == "FLS_OPENROUTER_DU_LIEU_XAC_NHAN"][0].update(value="0"),
     {"job · env chốt THẬT (cho phép gọi API · đường OpenRouter · xác nhận dữ liệu)"}),
    ("sai_mo_hinh", lambda s: s["job"]["spec"]["template"]["spec"]["template"]["spec"]["containers"][0]["env"].append(
        {"name": "FLS_LO_MO_HINH", "value": "opus"}) or [e.update(value="opus") for e in s["job"]["spec"]["template"]["spec"]["template"]["spec"]["containers"][0]["env"] if e["name"] == "FLS_LO_MO_HINH"],
     {"job · FLS_LO_MO_HINH"}),
])
def test_pha_mot_thu_thi_DUNG_tap_muc_DO(gcp, ten, pha, mong_do):
    assert _pha(gcp, pha) == mong_do, ten


def test_R1_01_GIA_ma_job_co_san_chot_THAT_thi_DO(gcp):
    """Job GIẢ mà mang sẵn `FLS_CHO_GOI_API=1` (ai đó bật tay) ⇒ BÁO CÁO ĐỎ đúng mục chốt (⛔ gọi mô hình ngầm)."""
    assert gcp.chay().returncode == 0
    gcp.sua(lambda s: s["job"]["spec"]["template"]["spec"]["template"]["spec"]["containers"][0]["env"].append(
        {"name": "FLS_CHO_GOI_API", "value": "1"}))
    r = gcp.chay("--kiem")
    assert H.muc_do(r.stdout) == {"job · env chốt THẬT (cho phép gọi API · đường OpenRouter · xác nhận dữ liệu)"}, r.stdout


def test_project_TRONG_thi_kiem_DO_het_khong_muc_nao_xanh_suong__D3_D5(tmp_path):
    g = Gcp(tmp_path, anh_tags=[], secrets={}, run=None)
    r = g.chay("--kiem")
    assert r.returncode == 1
    dat = [k for k, v in H.dong_bao_cao(r.stdout).items() if v == "ĐẠT"]
    # Đ3: job KHÔNG TỒN TẠI ⇒ mọi mục về job (kể cả "⛔ mang sẵn…" = tập rỗng) phải ĐỎ, ⛔ xanh trên tập rỗng. Mục duy nhất ĐẠT là
    # phép đo ĐỘC LẬP với job: vai predefined có quyền ghi-đè (`iam roles describe`).
    assert dat == [f"vai {VAI} có quyền run.jobs.runWithOverrides (đo `iam roles describe`)"], dat
    assert len(H.muc_do(r.stdout)) == 17, H.muc_do(r.stdout)


# ══ ⓑ lo_job.sh CHẠY — python GIẢ ghi lại argv/env; Secret Manager GIẢ ═══════════════════════════════════════════════
STUB = """#!/usr/bin/env bash
case "${1:-}" in *lay_bi_mat.py|-) exec "$FLS_PY_THAT" "$@" ;; esac
{ printf 'ARGV:%s\\n' "$*"
  env | grep -E '^(PG_DSN|PG_DSN_GHI|PGPASSFILE|FLS_XOA_PGPASSFILE|OPENROUTER_API_KEY)=' | sort
  echo PGPASS_BEGIN; cat "$PGPASSFILE"; echo PGPASS_END; } > "$FLS_GHI_LAI"
exit "${STUB_RC:-0}"
"""


def _chay_lo_job(tmp_path, them_env=None, thieu=frozenset(), bi_mat=None):
    from tests.staging.test_03_dung_app import _may_chu
    bm = dict(H.MK, **{"fls-staging-openrouter-key": KHOA_GIA}) if bi_mat is None else bi_mat
    sv = _may_chu(bm, thieu=thieu)
    stub = tmp_path / "py_gia"
    stub.write_text(STUB)
    stub.chmod(0o755)
    proxy = tmp_path / "proxy"
    proxy.write_text(f"#!/usr/bin/env bash\ntouch {tmp_path}/proxy_da_chay\nexec sleep 600\n")
    proxy.chmod(0o755)
    tam = tmp_path / "tam"
    tam.mkdir(exist_ok=True)
    ghi_lai = tmp_path / "ghi_lai.txt"
    env = {k: v for k, v in os.environ.items() if k not in ("PG_DSN", "PG_DSN_TEST", "PGPASSWORD", "PGPASSFILE", "OPENROUTER_API_KEY")}
    env.update(FLS_STG_PROJECT="du-an-gia", FLS_STG_CONN="du-an-gia:asia-southeast1:fls-staging", FLS_NGON_MA=TAG,
               FLS_LO_ID="7", FLS_BUOC="chay", FLS_STG_CONG_PROXY=str(H.cong_pg()), FLS_STG_KHO="fls_gia",
               FLS_STG_PYTHON=str(stub), FLS_PY_THAT=sys.executable, FLS_GHI_LAI=str(ghi_lai), FLS_STG_PROXY=str(proxy),
               CLOUD_RUN_EXECUTION="fls-staging-lo-thu01", TMPDIR=str(tam),
               FLS_STG_URL_METADATA=f"http://127.0.0.1:{sv.server_port}", FLS_STG_URL_SM=f"http://127.0.0.1:{sv.server_port}",
               PYTHONUTF8="1")
    env.update(them_env or {})
    try:
        r = subprocess.run(["bash", str(LO_JOB)], capture_output=True, text=True, env=env, timeout=120)
    finally:
        sv.shutdown()
    return r, sv, tam, ghi_lai, tmp_path / "proxy_da_chay"


def test_lo_job_GIA_argv_dung_hai_vai_pgpass_khong_khoa_va_tam_bi_xoa(tmp_path):
    r, sv, tam, ghi_lai, proxy = _chay_lo_job(tmp_path)
    ra = r.stdout + r.stderr
    assert r.returncode == 0, ra[-2500:]
    g = ghi_lai.read_text()
    assert "ARGV:tools/chay_lo_goc.py --lo-id 7 --buoc chay\n" in g
    assert "OPENROUTER_API_KEY" not in g and "--that" not in g                         # GIẢ ⇒ ⛔ khoá
    assert "FLS_XOA_PGPASSFILE=1" in g
    assert "PG_DSN=postgresql://fls_doc@127.0.0.1:" in g and "PG_DSN_GHI=postgresql://fls_ghi@127.0.0.1:" in g
    assert H.MK["fls-staging-pg-fls_doc"] not in g.split("PGPASS_BEGIN")[0]            # ⛔ mật khẩu trong env/argv
    pg = g.split("PGPASS_BEGIN\n")[1].split("PGPASS_END")[0].strip().splitlines()
    assert [x.split(":")[3] for x in pg] == ["fls_doc", "fls_ghi"] and len(pg) == 2    # mẫu số 2 dòng
    for mk in list(H.MK.values()) + [KHOA_GIA]:
        assert mk not in ra, "bí mật rò ra đầu ra"
    assert list(tam.iterdir()) == [], "thư mục tạm (PGPASSFILE) ⛔ bị xoá"
    assert {s for _, s in sv.da_doc} == {"fls-staging-pg-fls_doc", "fls-staging-pg-fls_ghi"}   # GIẢ ⛔ đọc khoá OpenRouter
    assert "lo_job.sh: lần=fls-staging-lo-thu01" in r.stdout and "lô=7 bước=chay that=0" in r.stdout


def test_lo_job_THAT_khoa_chi_trong_env_python_khong_argv(tmp_path):
    r, sv, tam, ghi_lai, _ = _chay_lo_job(tmp_path, {"FLS_LO_THAT": "1", "FLS_LO_MO_HINH": "sonnet", "FLS_BUOC": "de_xuat", **CHOT_THAT})
    assert r.returncode == 0, (r.stdout + r.stderr)[-2500:]
    g = ghi_lai.read_text()
    argv = g.splitlines()[0]
    assert argv == "ARGV:tools/chay_lo_goc.py --lo-id 7 --buoc de_xuat --that --mo-hinh sonnet", argv
    assert f"OPENROUTER_API_KEY={KHOA_GIA}" in g and KHOA_GIA not in argv             # CÓ trong env python, ⛔ argv
    assert KHOA_GIA not in r.stdout + r.stderr
    assert "fls-staging-openrouter-key" in {s for _, s in sv.da_doc}
    assert list(tam.iterdir()) == []


@pytest.mark.parametrize("thieu", sorted(CHOT_THAT))
def test_R1_01_lo_job_THAT_thieu_mot_chot_exit_2_truoc_khi_doc_bi_mat(tmp_path, thieu):
    """Job THẬT mà thiếu một biến chốt ⇒ DỪNG TRƯỚC khi đọc bí mật / mở proxy, nêu TÊN biến (⛔ chờ `CamGoiThat` ở lần bấm đầu)."""
    them = {"FLS_LO_THAT": "1", "FLS_LO_MO_HINH": "sonnet", **{k: v for k, v in CHOT_THAT.items() if k != thieu}}
    r, sv, _, ghi_lai, proxy = _chay_lo_job(tmp_path, them)
    assert r.returncode == 2 and thieu in r.stderr, r.stderr
    assert sv.da_doc == [] and not proxy.exists() and not ghi_lai.exists()


def test_R1_01_lo_job_THAT_chot_sai_gia_tri_exit_2(tmp_path):
    them = {"FLS_LO_THAT": "1", "FLS_LO_MO_HINH": "sonnet", **CHOT_THAT, "FLS_NHA_CUNG_CAP": "anthropic"}
    r, sv, _, _, _ = _chay_lo_job(tmp_path, them)
    assert r.returncode == 2 and "FLS_NHA_CUNG_CAP" in r.stderr and sv.da_doc == []


def test_lo_job_THAT_thieu_khoa_DUNG_truoc_proxy(tmp_path):
    r, _, _, ghi_lai, proxy = _chay_lo_job(tmp_path, {"FLS_LO_THAT": "1", "FLS_LO_MO_HINH": "sonnet", **CHOT_THAT},
                                           thieu={"fls-staging-openrouter-key"})
    assert r.returncode != 0 and not proxy.exists() and not ghi_lai.exists()


@pytest.mark.parametrize("them,mau", [({"FLS_BUOC": "xoa"}, "FLS_BUOC"), ({"FLS_LO_ID": "0"}, "FLS_LO_ID"),
                                      ({"FLS_LO_ID": "7; rm -rf /"}, "FLS_LO_ID"), ({"FLS_LO_ID": "-3"}, "FLS_LO_ID"),
                                      ({"FLS_LO_THAT": "2"}, "FLS_LO_THAT"), ({"FLS_LO_THAT": "1"}, "FLS_LO_MO_HINH"),
                                      ({"FLS_LO_THAT": "1", "FLS_LO_MO_HINH": "gpt"}, "FLS_LO_MO_HINH")])
def test_lo_job_bien_sai_exit_2_truoc_khi_doc_bi_mat(tmp_path, them, mau):
    r, sv, _, ghi_lai, proxy = _chay_lo_job(tmp_path, them)
    assert r.returncode == 2 and mau in r.stderr, r.stderr
    assert sv.da_doc == [] and not proxy.exists() and not ghi_lai.exists()


def test_lo_job_thieu_FLS_BUOC_do(tmp_path):
    r, sv, _, _, _ = _chay_lo_job(tmp_path, {"FLS_BUOC": ""})
    assert r.returncode != 0 and sv.da_doc == []


def test_lo_job_ma_thoat_cua_python_lan_ra_exit_3_cho_duyet(tmp_path):
    r, _, tam, _, _ = _chay_lo_job(tmp_path, {"STUB_RC": "3"})
    assert r.returncode == 3 and list(tam.iterdir()) == []


def test_lo_job_mat_khau_co_hai_cham_do_truoc_proxy(tmp_path):
    bm = dict(H.MK)
    bm["fls-staging-pg-fls_doc"] = "mk:co:hai:cham"
    r, _, _, _, proxy = _chay_lo_job(tmp_path, bi_mat=bm)
    assert r.returncode == 1 and not proxy.exists() and "mk:co:hai:cham" not in r.stdout + r.stderr


# ══ 07 đặt cấu hình cho `fls.agent.goi_job` ═══════════════════════════════════════════════════════════════════════════
def test_07_dat_FLS_STG_REGION_va_FLS_JOB_LO_cho_service_web_dung_ten_job_13(tmp_path):
    """`goi_job` đọc `FLS_STG_PROJECT` · `FLS_STG_REGION` · `FLS_JOB_LO` từ service web: 07 phải đặt ĐỦ ba và `FLS_JOB_LO` =
    tên job mà 13 dựng (mặc định `fls-staging-lo`) — ⛔ hai bản khai tên job lệch nhau."""
    from fls.agent import goi_job as gj
    from tests.staging.test_07_link_web import Gcp as Gcp07
    g = Gcp07(tmp_path)
    r = g.chay()
    assert r.returncode == 0, r.stdout[-1500:]
    env = {x["name"]: x["value"] for x in g.doc()["run"]["spec"]["template"]["spec"]["containers"][0]["env"]}
    assert {k: env.get(k) for k in gj.BIEN_CAU_HINH} == {"FLS_STG_PROJECT": "du-an-gia", "FLS_STG_REGION": "asia-southeast1",
                                                         "FLS_JOB_LO": "fls-staging-lo"}
    assert gj.doc_cau_hinh(env) == {k: env[k] for k in gj.BIEN_CAU_HINH}         # chính hàm của web chấp nhận cấu hình ấy
    assert re.search(r'^PROJECT="" ; REGION="asia-southeast1" ; JOB="(fls-staging-lo)"', S13.read_text(encoding="utf-8"), re.M)


# ══ R1-02 · ảnh Docker phải đủ `requests` cho đường THẬT (OpenRouter) ═════════════════════════════════════════════════
def _lenh_cai_goi_dockerfile() -> str:
    df = (H.GOC / "Dockerfile").read_text(encoding="utf-8")
    van = re.sub(r"\\\n\s*", " ", df)                                   # gộp dòng tiếp nối
    m = re.search(r"(grep [^\n]*?/tmp/requirements\.txt[^\n]*?) \| xargs pip install --prefix=/goi", van)
    assert m, "Dockerfile ⛔ còn dòng `grep … /tmp/requirements.txt … | xargs pip install --prefix=/goi`"
    return m.group(1).replace("/tmp/requirements.txt", str(H.GOC / "requirements.txt"))


def test_R1_02_Dockerfile_cai_psycopg_va_requests_tu_requirements_MOT_nguon_phien_ban():
    """Chạy ĐÚNG đường ống của Dockerfile (chỉ thay `xargs pip install` bằng in từng đối số): ĐÚNG hai gói, mỗi đối số là MỘT yêu cầu
    pip hợp lệ — ⛔ chú thích cuối dòng (`# AG2-R1-01 …`) lọt thành 'tên gói' (bản `grep | xargs` trần: pip nhận `#` · `AG2-R1-01:`…)."""
    r = subprocess.run(["bash", "-c", _lenh_cai_goi_dockerfile() + " | xargs -n1 printf '%s\\n'"], capture_output=True, text=True)
    dau = r.stdout.split()
    assert len(dau) == 2 and [re.match(r"[A-Za-z0-9_.\[\]-]+", x).group(0).lower() for x in dau] == ["psycopg[binary]", "requests"], dau
    assert all(re.fullmatch(r"[A-Za-z0-9_.\[\]-]+(>=|==|~=|<=|>|<)?[0-9A-Za-z.*]*", x) for x in dau), dau   # ⛔ `#` · chữ chú thích
    # đối chứng (Đ5): bản CŨ KHÔNG `sed` mà thêm `requests` ⇒ rác lọt ⇒ phép kiểm trên PHẢI cắn
    tho = subprocess.run(["bash", "-c", _lenh_cai_goi_dockerfile().split(" | sed")[0] + " | xargs -n1 printf '%s\\n'"],
                         capture_output=True, text=True).stdout.split()
    assert "#" in tho and len(tho) > 2, tho


IMPORT_CHAN = """
import importlib.abc, sys
class Chan(importlib.abc.MetaPathFinder):
    CAM = ("anthropic", "google", "pytest", "import_linter")
    def find_spec(self, ten, duong=None, muc_tieu=None):
        if ten.split(".")[0] in self.CAM:
            raise ImportError("ảnh ⛔ có " + ten)
sys.meta_path.insert(0, Chan())
sys.path[:0] = [%(goc)r, %(tools)r]
import requests, psycopg                       # hai gói Dockerfile cài
from fls.agent import mo_hinh as mh
from fls.nap_csv.de_xuat_anh_xa import dung_ncc_that
import chay_lo_goc, chay_ri_thang              # đường vào của Job
mt = dict(%(chot)r, OPENROUTER_API_KEY="sk-or-DUMMY")
ncc = mh.OpenRouterChat(mh.mo_hinh_openrouter("anthropic/claude-sonnet-5.5"), co_that=True, che_do="mo", moi_truong=mt)
print("OK", type(ncc).__name__)
"""


def test_R1_02_duong_THAT_OpenRouter_chay_duoc_khi_chan_anthropic_google_pytest():
    """Chứng minh bằng IMPORT (⛔ dựng ảnh — phiên ⛔ có docker): với `anthropic` · `google*` · `pytest` bị chặn như trong ảnh,
    dựng `OpenRouterChat` + nạp CLI Job vẫn qua ⇒ đường THẬT chỉ cần `requests` + `psycopg`. Đối chứng: chặn thêm `requests` ⇒ ĐỎ."""
    ma = IMPORT_CHAN % {"goc": str(H.GOC), "tools": str(H.GOC / "tools"), "chot": CHOT_THAT}
    env = {"PATH": os.environ["PATH"], "PYTHONUTF8": "1"}
    r = subprocess.run([sys.executable, "-c", ma], capture_output=True, text=True, env=env, cwd="/", timeout=120)
    assert r.returncode == 0 and r.stdout.strip() == "OK OpenRouterChat", r.stderr[-1500:]
    r2 = subprocess.run([sys.executable, "-c", ma.replace('CAM = ("anthropic",', 'CAM = ("requests", "anthropic",')],
                        capture_output=True, text=True, env=env, cwd="/", timeout=120)
    assert r2.returncode != 0 and "requests" in r2.stderr, r2.stderr[-500:]
