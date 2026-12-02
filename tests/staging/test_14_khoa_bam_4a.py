# -*- coding: utf-8 -*-
"""WO-449 · làn 4A4 · staging: khoá BĂM đặc trưng A3 (D4). Ba mảng:
  ⓐ `tools/in_khoa_bam.py` — công thức `WO-443` §2 · `--in-khoa` CHỈ chạy khi `FLS_KT_CHO_TRA=1` · ⛔ in `private_key_id`/`private_key`.
  ⓑ `tools/staging/14_khoa_bam_4a.sh` (gcloud GIẢ, ⛔ GCP thật) — khoá CHỈ qua STDIN · ⛔ argv/log · IAM mức bí mật · Job mang TÊN bí mật.
  ⓒ `tools/staging/app/lo_job.sh` — đọc khoá lúc chạy CHỈ khi Job có `FLS_4A_KHOA_BAM_BI_MAT` + bước `chay`; mặc định hành vi CŨ.
Khoá/SA ở đây là DỮ LIỆU BỊA (`key-id-bia-…`) — ⛔ khoá thật.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import shutil
import stat
import subprocess
import sys
import textwrap
import unicodedata
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "tools"))

import in_khoa_bam as ik  # noqa: E402

from tests.staging import ho_tro as H  # noqa: E402

KEY_ID = "key-id-bia-0123456789abcdef"
KHOA = hashlib.sha256(b"FLS-KT-v1|" + KEY_ID.encode()).digest()
KHOA_HEX = KHOA.hex()
PRIVATE_KEY_BIA = "-----BEGIN PRIVATE KEY-----\nTUFULEtFWS1CSUE=\n-----END PRIVATE KEY-----\n"
SA_JSON = {"type": "service_account", "private_key_id": KEY_ID, "private_key": PRIVATE_KEY_BIA, "client_email": "sa-bia@du-an-gia.iam.gserviceaccount.com"}
SCRIPT14 = H.STG / "14_khoa_bam_4a.sh"
LO_JOB = H.STG / "app" / "lo_job.sh"


# ───────────────────────────── ⓐ in_khoa_bam ─────────────────────────────
@pytest.fixture
def sa_tep(tmp_path):
    p = tmp_path / "sa.json"
    p.write_text(json.dumps(SA_JSON), encoding="utf-8")
    return p


def chay_ik(*args, env=None):
    e = {k: v for k, v in os.environ.items() if k not in ("FLS_KT_CHO_TRA", "FLS_GSHEETS_SA_JSON_B64")}
    e.update(PYTHONUTF8="1", **(env or {}))
    return subprocess.run([sys.executable, str(GOC / "tools" / "in_khoa_bam.py"), *args], capture_output=True, text=True, env=e, timeout=60)


def bam_tay(x: str) -> str:
    """Công thức WO-443 §2 viết LẠI độc lập ở bài (hai nguồn)."""
    chuan = unicodedata.normalize("NFC", str(x)).strip().upper()
    return "h:" + hmac.new(KHOA, chuan.encode("utf-8"), hashlib.sha256).hexdigest()[:10]


def test_cong_thuc_khoa_va_bam_trung_WO443_viet_tay():
    assert ik.khoa_tu_key_id(KEY_ID) == KHOA
    for x in ("FLS-KIEM-BAM", "  abc ", "Tiếng Việt", "x"):
        assert ik.bam(KHOA, x) == bam_tay(x)
    assert ik.bam(KHOA, "  abc ") == ik.bam(KHOA, "ABC")                  # chuẩn hoá: NFC · strip · HOA
    assert len(ik.bam(KHOA, "x")) == 2 + 10


def test_in_khoa_THIEU_FLS_KT_CHO_TRA_exit_2_khong_in_khoa_khong_doc_khoa_SA(tmp_path):
    r = chay_ik("--in-khoa", "--sa-json", str(tmp_path / "khong_ton_tai.json"))
    assert r.returncode == 2 and "FLS_KT_CHO_TRA" in r.stderr and r.stdout == ""
    assert "đọc được tệp" not in r.stderr                                   # chốt chạy TRƯỚC khi chạm tệp khoá SA


def test_in_khoa_CO_loi_chu_in_dung_mot_dong_64_hex_va_khong_lo_gi_khac(sa_tep):
    r = chay_ik("--in-khoa", "--sa-json", str(sa_tep), env={"FLS_KT_CHO_TRA": "1"})
    assert r.returncode == 0 and r.stdout == KHOA_HEX + "\n"
    for bi_mat in (KEY_ID, PRIVATE_KEY_BIA.strip(), "sa-bia@"):
        assert bi_mat not in r.stdout + r.stderr, bi_mat
    assert bam_tay("FLS-KIEM-BAM") in r.stderr                              # dấu kiểm chéo (stderr), ⛔ khoá


def test_in_khoa_chi_nhan_dung_gia_tri_1(sa_tep):
    for v in ("0", "true", "", "2"):
        r = chay_ik("--in-khoa", "--sa-json", str(sa_tep), env={"FLS_KT_CHO_TRA": v})
        assert r.returncode == 2 and r.stdout == "", v


def test_kiem_chi_in_dau_kiem_cheo_khong_in_khoa_va_KHAC_WO443_thi_exit_1(sa_tep):
    r = chay_ik("--kiem", "--sa-json", str(sa_tep))
    assert r.returncode == 1 and "KHÁC" in r.stdout and bam_tay("FLS-KIEM-BAM") in r.stdout and KHOA_HEX not in r.stdout + r.stderr
    assert ik.DAU_KIEM_CHEO_WO443 == "h:d810bc3415"


def test_kiem_KHOP_khi_dau_kiem_bang_WO443(sa_tep, monkeypatch, capsys):
    monkeypatch.setattr(ik, "DAU_KIEM_CHEO_WO443", bam_tay("FLS-KIEM-BAM"))
    assert ik.main(["--kiem", "--sa-json", str(sa_tep)]) == 0
    assert "KHỚP" in capsys.readouterr().out


def test_khoa_SA_tu_bien_base64_va_loi_chi_neu_ten_khong_in_gia_tri():
    b64 = base64.b64encode(json.dumps(SA_JSON).encode()).decode()
    r = chay_ik("--in-khoa", env={"FLS_KT_CHO_TRA": "1", "FLS_GSHEETS_SA_JSON_B64": b64})
    assert r.stdout == KHOA_HEX + "\n"
    r = chay_ik("--in-khoa", env={"FLS_KT_CHO_TRA": "1", "FLS_GSHEETS_SA_JSON_B64": base64.b64encode(b'{"private_key":"BI-MAT-SECRET"}').decode()})
    assert r.returncode == 2 and "private_key_id" in r.stderr and "BI-MAT-SECRET" not in r.stderr + r.stdout
    r = chay_ik("--in-khoa", env={"FLS_KT_CHO_TRA": "1"})
    assert r.returncode == 2 and "thiếu" in r.stderr


# ───────────────────────────── ⓑ 14_khoa_bam_4a.sh — gcloud GIẢ ─────────────────────────────
GCLOUD_STUB = r'''#!/usr/bin/env python3
import json, os, sys
tt, log = os.environ["FLS_GIA14_TT"], os.environ["FLS_GIA14_LOG"]
a = [x for x in sys.argv[1:] if not x.startswith(("--project=", "--quiet"))]
open(log, "a", encoding="utf-8").write(" ".join(a) + "\n")
s = json.load(open(tt, encoding="utf-8"))
def luu(): json.dump(s, open(tt, "w", encoding="utf-8"))
def co(*p): return a[:len(p)] == list(p)
SA = "serviceAccount:fls-staging-app@du-an-gia.iam.gserviceaccount.com"
if co("services", "enable"): sys.exit(0)
if co("secrets", "describe"): sys.exit(0 if a[2] in s["secrets"] else 1)
if co("secrets", "create"):
    s["secrets"][a[2]] = {"versions": 0, "iam": []}; luu(); sys.exit(0)
if co("secrets", "versions", "add"):
    nd = sys.stdin.read()
    open(os.environ["FLS_GIA14_STDIN"], "a", encoding="utf-8").write(nd + "\n")
    s["secrets"][a[3]]["versions"] += 1; luu(); sys.exit(0)
if co("secrets", "versions", "list"):
    print("\n".join(str(i + 1) for i in range(s["secrets"].get(a[3], {"versions": 0})["versions"]))); sys.exit(0)
if co("secrets", "add-iam-policy-binding"):
    m = [x.split("=", 1)[1] for x in a if x.startswith("--member=")][0]
    r = [x.split("=", 1)[1] for x in a if x.startswith("--role=")][0]
    s["secrets"][a[2]]["iam"].append({"role": r, "members": [m]}); luu(); sys.exit(0)
if co("secrets", "get-iam-policy"):
    if a[2] not in s["secrets"]: sys.exit(1)
    print(json.dumps({"bindings": s["secrets"][a[2]]["iam"]})); sys.exit(0)
if co("run", "jobs", "update"):
    if not s.get("job"): print("ERROR: job không có", file=sys.stderr); sys.exit(1)
    for x in a:
        if x.startswith("--update-env-vars="):
            k, v = x.split("=", 2)[1:]
            s["job"]["env"][k] = v
    luu(); sys.exit(0)
if co("run", "jobs", "describe"):
    if not s.get("job"): sys.exit(1)
    print(json.dumps({"spec": {"template": {"spec": {"template": {"spec": {"containers": [{"env": [{"name": k, "value": v} for k, v in s["job"]["env"].items()]}]}}}}}})); sys.exit(0)
print("lệnh gcloud GIẢ chưa hỗ trợ: " + " ".join(a), file=sys.stderr); sys.exit(97)
'''
KHOA_NHAP = "ab" * 32


class G14:
    def __init__(self, tm: Path, job: bool = True, secrets: dict | None = None):
        self.dir = tm
        p = tm / "gcloud"
        p.write_text(GCLOUD_STUB, encoding="utf-8")
        p.chmod(0o755)
        self.tt, self.log, self.stdin = tm / "tt.json", tm / "log.txt", tm / "stdin.txt"
        self.tt.write_text(json.dumps({"secrets": secrets or {}, "job": {"env": {"FLS_STG_PROJECT": "du-an-gia"}} if job else None}), encoding="utf-8")

    def doc(self):
        return json.loads(self.tt.read_text(encoding="utf-8"))

    def lenh(self):
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []

    def chay(self, *args, nhap: str = ""):
        env = dict(os.environ, PATH=f"{self.dir}{os.pathsep}{os.environ['PATH']}", FLS_GIA14_TT=str(self.tt), FLS_GIA14_LOG=str(self.log),
                   FLS_GIA14_STDIN=str(self.stdin), PYTHONUTF8="1")
        return subprocess.run(["bash", str(SCRIPT14), "--project", "du-an-gia", *args], input=nhap, capture_output=True, text=True, env=env, timeout=120)


@pytest.fixture
def g14(tmp_path):
    return G14(tmp_path)


def _doc_lenh(l):
    return l.startswith(("secrets describe", "secrets versions list", "secrets get-iam-policy", "run jobs describe"))


def test_dung_lan_dau_DAT_khoa_di_STDIN_khong_o_argv_log_man_hinh(g14):
    r = g14.chay(nhap=KHOA_NHAP + "\n")
    assert r.returncode == 0, r.stdout[-2500:] + r.stderr[-1500:]
    assert "KẾT: ĐẠT" in r.stdout and "0 mục ĐỎ" in r.stdout
    lenh = g14.lenh()
    assert "secrets create fls-staging-khoa-bam --replication-policy=automatic" in lenh
    assert "secrets versions add fls-staging-khoa-bam --data-file=-" in lenh
    assert KHOA_NHAP not in "\n".join(lenh) + r.stdout + r.stderr                    # ⛔ argv · log · màn hình
    assert g14.stdin.read_text(encoding="utf-8").strip() == KHOA_NHAP               # khoá đến gcloud qua STDIN, nguyên vẹn
    s = g14.doc()
    assert s["secrets"]["fls-staging-khoa-bam"]["versions"] == 1
    assert s["job"]["env"]["FLS_4A_KHOA_BAM_BI_MAT"] == "fls-staging-khoa-bam"
    assert KHOA_NHAP not in json.dumps(s)                                           # ⛔ khoá trong biến Job


def test_IAM_secretAccessor_CHI_tren_bi_mat_khong_muc_project(g14):
    g14.chay(nhap=KHOA_NHAP + "\n")
    iam = [l for l in g14.lenh() if "add-iam-policy-binding" in l]
    assert iam == ["secrets add-iam-policy-binding fls-staging-khoa-bam --member=serviceAccount:fls-staging-app@du-an-gia.iam.gserviceaccount.com "
                   "--role=roles/secretmanager.secretAccessor"]
    assert not [l for l in g14.lenh() if l.startswith("projects ")]


def test_lenh_ghi_nam_trong_tap_cho_phep_khong_xoa_khong_compute(g14):
    g14.chay(nhap=KHOA_NHAP + "\n")
    ghi = [l for l in g14.lenh() if not _doc_lenh(l)]
    cho = ("services enable", "secrets create", "secrets versions add", "secrets add-iam-policy-binding", "run jobs update")
    assert ghi and not [l for l in ghi if not l.startswith(cho)], ghi
    assert not [l for l in g14.lenh() if any(t in l for t in ("delete", "destroy", "compute", "firewall"))]


def test_kiem_lan_dau_DO_chi_doc_khong_ghi_gi(g14):
    r = g14.chay("--kiem")
    assert r.returncode == 1 and "KẾT: ĐỎ" in r.stdout and "(4 mục ĐỎ)" in r.stdout                  # R1-07: `mong` = 4 (đo), ⛔ chỉ "ĐỎ"
    assert all(_doc_lenh(l) for l in g14.lenh()), g14.lenh()
    assert not g14.stdin.exists()


def test_chay_lai_khong_hoi_khoa_khong_them_phien_ban(g14):
    assert g14.chay(nhap=KHOA_NHAP + "\n").returncode == 0
    r = g14.chay(nhap="")                                                            # ⛔ đọc stdin: bí mật đã có
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-1000:]
    assert g14.doc()["secrets"]["fls-staging-khoa-bam"]["versions"] == 1
    r = g14.chay("--kiem")
    assert r.returncode == 0 and "KẾT: ĐẠT" in r.stdout


def test_doi_khoa_them_phien_ban_moi(g14):
    g14.chay(nhap=KHOA_NHAP + "\n")
    r = g14.chay("--doi-khoa", nhap="cd" * 32 + "\n")
    assert r.returncode == 0 and g14.doc()["secrets"]["fls-staging-khoa-bam"]["versions"] == 2
    assert "cd" * 32 not in "\n".join(g14.lenh()) + r.stdout + r.stderr


@pytest.mark.parametrize("sai", ["", "ab" * 31, "AB" * 32, "zz" * 32, "ab" * 32 + "0", "ab cd " * 10])
def test_khoa_sai_dang_exit_2_truoc_khi_ghi_va_khong_in_lai_khoa(g14, sai):
    r = g14.chay(nhap=sai + "\n")
    assert r.returncode == 2 and ("KHOA_SAI" in r.stderr)
    assert not [l for l in g14.lenh() if l.startswith(("secrets create", "secrets versions add"))]
    if sai:
        assert sai not in r.stdout + r.stderr


def test_doi_khoa_cung_kiem_exit_2(g14):
    assert g14.chay("--kiem", "--doi-khoa").returncode == 2


def test_job_chua_co_thi_bao_cao_DO_co_ten(tmp_path):
    g = G14(tmp_path, job=False)
    r = g.chay(nhap=KHOA_NHAP + "\n")
    assert r.returncode == 1 and "JOB_UPDATE_LOI" in r.stderr and "KẾT: ĐỎ" in r.stdout
    assert g.doc()["secrets"]["fls-staging-khoa-bam"]["versions"] == 1            # bí mật vẫn được nạp (chạy 13 rồi chạy lại)


def test_phia_doc_thua_nguoi_doc_la_DO_hai_chieu(g14):
    g14.chay(nhap=KHOA_NHAP + "\n")
    def them(s):
        s["secrets"]["fls-staging-khoa-bam"]["iam"][0]["members"].append("user:ai-do@example.invalid")
    s = g14.doc()
    them(s)
    g14.tt.write_text(json.dumps(s), encoding="utf-8")
    r = g14.chay("--kiem")
    assert r.returncode == 1 and "bí mật chỉ có đúng MỘT người đọc" in r.stdout and "| ĐỎ" in r.stdout


def test_job_mang_khoa_dang_gia_tri_la_DO(g14):
    g14.chay(nhap=KHOA_NHAP + "\n")
    s = g14.doc()
    s["job"]["env"]["FLS_KHOA_BAM_HEX"] = KHOA_NHAP
    g14.tt.write_text(json.dumps(s), encoding="utf-8")
    r = g14.chay("--kiem")
    assert r.returncode == 1 and KHOA_NHAP not in r.stdout + r.stderr


def test_bao_cao_mau_so_6_muc_va_thieu_tham_so_exit_2(g14):
    r = g14.chay(nhap=KHOA_NHAP + "\n")
    muc = [l for l in r.stdout.splitlines() if " | " in l and not l.startswith("MỤC")]
    assert len(muc) == 6 and sum(1 for l in muc if l.endswith("| ĐẠT")) == 5 and sum(1 for l in muc if l.endswith("THÔNG TIN")) == 1
    p = subprocess.run(["bash", str(SCRIPT14)], capture_output=True, text=True)
    assert p.returncode == 2


# ───────────────────────────── ⓒ lo_job.sh ─────────────────────────────
STUB_LO = """#!/usr/bin/env bash
case "${1:-}" in *lay_bi_mat.py|-) exec "$FLS_PY_THAT" "$@" ;; esac
{ printf 'ARGV:%s\\n' "$*"
  env | grep -E '^(FLS_KHOA_BAM_HEX|OPENROUTER_API_KEY)=' | sort
  echo '---'; } > "$FLS_GHI_LAI"
exit "${STUB_RC:-0}"
"""


def _chay_lo(tmp_path, monkeypatch, env_them=None, bi_mat=None):
    from tests.staging import test_13_job_lo as T
    monkeypatch.setattr(T, "STUB", STUB_LO)
    bm = dict(H.MK, **(bi_mat or {}))
    return T._chay_lo_job(tmp_path, env_them, bi_mat=bm)


def test_lo_job_mac_dinh_KHONG_doc_khoa_bam_va_env_rong(tmp_path, monkeypatch):
    r, sv, tam, ghi_lai, _ = _chay_lo(tmp_path, monkeypatch, bi_mat={"fls-staging-khoa-bam": KHOA_HEX})
    assert r.returncode == 0, (r.stdout + r.stderr)[-2000:]
    assert {s for _, s in sv.da_doc} == {"fls-staging-pg-fls_doc", "fls-staging-pg-fls_ghi"}      # hành vi CŨ nguyên
    assert "FLS_KHOA_BAM_HEX=\n" in ghi_lai.read_text() and KHOA_HEX not in ghi_lai.read_text()


def test_lo_job_co_bien_va_buoc_chay_doc_khoa_chi_trong_env_python_khong_argv(tmp_path, monkeypatch):
    r, sv, tam, ghi_lai, _ = _chay_lo(tmp_path, monkeypatch, {"FLS_4A_KHOA_BAM_BI_MAT": "fls-staging-khoa-bam"}, {"fls-staging-khoa-bam": KHOA_HEX})
    assert r.returncode == 0, (r.stdout + r.stderr)[-2000:]
    g = ghi_lai.read_text()
    assert f"FLS_KHOA_BAM_HEX={KHOA_HEX}\n" in g and KHOA_HEX not in g.splitlines()[0]
    assert KHOA_HEX not in r.stdout + r.stderr
    assert "fls-staging-khoa-bam" in {s for _, s in sv.da_doc}
    assert list(tam.iterdir()) == []


def test_lo_job_buoc_de_xuat_khong_doc_khoa_bam(tmp_path, monkeypatch):
    r, sv, tam, ghi_lai, _ = _chay_lo(tmp_path, monkeypatch, {"FLS_4A_KHOA_BAM_BI_MAT": "fls-staging-khoa-bam", "FLS_BUOC": "de_xuat"},
                                      {"fls-staging-khoa-bam": KHOA_HEX})
    assert r.returncode == 0 and "fls-staging-khoa-bam" not in {s for _, s in sv.da_doc}


@pytest.mark.parametrize("gia_tri", ["ab" * 31, "AB" * 32, "ab" * 32 + "z", "", "khoa-bia-khong-hex"])
def test_lo_job_khoa_sai_dang_DUNG_truoc_proxy_va_khong_in_khoa(tmp_path, monkeypatch, gia_tri):
    r, sv, tam, ghi_lai, proxy = _chay_lo(tmp_path, monkeypatch, {"FLS_4A_KHOA_BAM_BI_MAT": "fls-staging-khoa-bam"}, {"fls-staging-khoa-bam": gia_tri})
    assert r.returncode != 0 and not proxy.exists() and not ghi_lai.exists()
    if gia_tri:
        assert gia_tri not in r.stdout + r.stderr


def test_lo_job_ten_bi_mat_la_exit_2_truoc_khi_doc_bi_mat(tmp_path, monkeypatch):
    r, sv, *_ = _chay_lo(tmp_path, monkeypatch, {"FLS_4A_KHOA_BAM_BI_MAT": "a b;rm"})
    assert r.returncode == 2 and sv.da_doc and "fls-staging-khoa-bam" not in {s for _, s in sv.da_doc}


def test_lo_job_thieu_bi_mat_tren_may_chu_la_loi_khong_chay(tmp_path, monkeypatch):
    r, sv, tam, ghi_lai, proxy = _chay_lo(tmp_path, monkeypatch, {"FLS_4A_KHOA_BAM_BI_MAT": "fls-staging-khoa-bam"})
    assert r.returncode != 0 and not proxy.exists() and not ghi_lai.exists()
