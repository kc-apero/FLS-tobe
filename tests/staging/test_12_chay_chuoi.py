"""Bài thử bước 12 — `WO-387` AC-2 · AC-3 · AC-4: `tools/staging/12_chay_chuoi.sh` + `app/chuoi_job.sh` + `tools/chay_chuoi_kho.py`.

  ⓐ CHUỖI THẬT: gcloud GIẢ có trạng thái (`gcloud_gia.py`, nhánh Cloud Run JOBS) — `run jobs execute --wait` CHẠY
     `tools/chay_chuoi_kho.py` THẬT trên một kho TEST đã nạp config (IX.FX · IX.PER · IX.ALR · IX.PL · IX.ORG · IX.VEN —
     CHÍNH bộ nạp của bài I2). Lần 1 CHƯA ký ⇒ 11/11 `FX_CHAN` ⇒ 12 ĐỎ ĐÚNG hai mục có tên (gói ĐẠT · tháng chưa ký),
     tên tháng in ra. Ký 36 tháng qua TUYẾN THẬT `POST /config/fx/{yyyymm}/sign` (đường F08) ⇒ chạy lại 12 ⇒ ĐẠT;
     kho có HAI lần (chỉ-thêm); `GET /gates` đọc lần thứ hai.
  ⓑ GCLOUD: lệnh GHI ⊆ tập cho phép · `--condition=None` (project có binding ĐIỀU KIỆN) · ⛔ `beta` (G-10) · cờ deploy ·
     `--kiem` 0 lệnh ghi · ⛔ có web ⇒ exit 2 · nhật ký trễ ⇒ thử lại · phá từng thứ ⇒ ĐÚNG tập mục ĐỎ (so `==`).
  ⓒ `chuoi_job.sh` CHẠY THẬT trên kho scratch đã qua bước 02 (vai `fls_doc`/`fls_ghi` THẬT, Secret Manager GIẢ): ghi bằng
     `fls_ghi`, đọc bằng `fls_doc`; mật khẩu ⛔ ra đầu ra; tệp mật khẩu bị xoá; gói con ⛔ có ĐƯỜNG NÀO tới mật khẩu ghi (nối THẬT bằng `fls_ghi` từ mọi con ⇒ phải thất bại — `CHUOI-R1-01`).
Giả ⛔ chứng được (khuôn JSON `describe` job thật · khoá nhật ký `labels.execution_name`) ⇒ giả định có tên ở BG-388.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys

import psycopg
import pytest

from fls.db.kho import doi_ten_kho, dsn_test, dung_lai_kho_test
from fls.repo import cau_hinh_repo as chc
from tests.staging import ho_tro as H
from tools.do_hd2 import GOI_BIET

pytestmark = pytest.mark.pg

S12 = H.STG / "12_chay_chuoi.sh"
GCLOUD_GIA = H.GOC / "tests" / "staging" / "gcloud_gia.py"
TAG = "abc1234"
IMAGE = f"asia-southeast1-docker.pkg.dev/du-an-gia/fls/fls-app:{TAG}"
SA = "fls-staging-app@du-an-gia.iam.gserviceaccount.com"
SA_M = "serviceAccount:" + SA
NGUOI = "chu.du.an"
GHI_CHO_PHEP = ("services enable", "projects add-iam-policy-binding", "run jobs deploy", "run jobs execute")
DOC = ("services list", "run services describe", "sql instances describe", "run jobs describe", "projects get-iam-policy",
       "secrets get-iam-policy", "run jobs executions list", "logging read")
M_GOI_DAT = f"gói HD2 ĐẠT (đếm / {len(GOI_BIET)})"
M_CHUA_KY = "tháng IX.FX CHƯA ký (đếm, từ kho — ⛔ kể tháng LẠC)"
M_DR3 = "Daily Report 3 · mọi kỳ có dữ liệu đã có bản IX.TMP (mới + ⛔ đổi = số kỳ > 0)"
#: AC-6 — kỳ có ô phần NGÀY của DR3 (lưới `pla3_daily` của engine, ảnh đóng băng) — đo 30/11 trên kho TEST đã ký
KY_DR3 = [202410, 202411, 202412] + [202500 + m for m in range(1, 13)] + [202601, 202602]
#: Lần chạy "đẹp" bằng dòng nhật ký ĐÓNG HỘP (bài nhanh — phá từng thứ). `{exec}` = tên lần do giả đặt.
RA_DEP = [f"CHUOI_GOI {g} dat=true fx_chan=- giay=1.0 ly_do=-" for g in GOI_BIET] + [
    "CHUOI_GOI HD1 co=co giay=2.0 ly_do=-",
    f"CHUOI_KQ ma_lan={{exec}} goi_hd2={len(GOI_BIET)}/{len(GOI_BIET)} hd2_dat={len(GOI_BIET)} hd1=co dong_lan=1 "
    f"dong_cong={len(GOI_BIET) + 1} doc_lai={{exec}} ngon_ma={TAG} fx_chan=- thang_fx=36 chua_ky=0 chua_ky_ds=- "
    "dr3_ky=17 dr3_moi=17 dr3_khong_doi=0 dr3_ly_do=-"]


def _svc():
    return {"spec": {"template": {"spec": {"containers": [{"image": IMAGE}]}}}}


def _bi_mat():
    iam = [{"role": "roles/secretmanager.secretAccessor", "members": [SA_M]}]
    return {"fls-staging-pg-fls_doc": {"versions": ["x"], "iam": iam}, "fls-staging-pg-fls_ghi": {"versions": ["x"], "iam": iam}}


class Gcp:
    def __init__(self, thu_muc, **them):
        self.dir = thu_muc
        self.tt = thu_muc / "trang_thai.json"
        self.log = thu_muc / "trang_thai.json.log"
        shutil.copy(GCLOUD_GIA, thu_muc / "gcloud")
        (thu_muc / "gcloud").chmod(0o755)
        s = {"apis": [], "conn": "du-an-gia:asia-southeast1:fls-staging", "anh_tags": [TAG], "quyen": [],
             "run": _svc(), "secrets": _bi_mat(), "job_ra": RA_DEP,
             "crm_tat": True}      # ⭐ CHUOI-R1-03: project MỚI — Cloud Resource Manager API TẮT (12 phải tự bật, ⛔ may mắn)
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
        return [re.sub(r"^--project=\S+ --quiet ", "", d) for d in self.log.read_text(encoding="utf-8").splitlines()]

    def chay(self, *args, nguoi=NGUOI, env_them=None):
        env = dict(os.environ, PATH=f"{self.dir}{os.pathsep}{os.environ['PATH']}", FLS_GIA_TRANG_THAI=str(self.tt),
                   PYTHONUTF8="1", FLS_STG_CHO_GIAY="0", FLS_STG_LAN_DOC_NK="3")
        env.update(env_them or {})
        return subprocess.run(["bash", str(S12), "--project", "du-an-gia", *(["--nguoi-chay", nguoi] if nguoi else []), *args],
                              capture_output=True, text=True, env=env, timeout=900)


@pytest.fixture
def gcp(tmp_path):
    return Gcp(tmp_path)


def _ghi(lenh):
    return [l for l in lenh if not l.startswith(DOC)]


# ══ ⓑ GCLOUD — lệnh, cờ, hai chiều ════════════════════════════════════════════════════════════════════════════════
def test_mong_goi_trong_script_bang_GOI_BIET():
    m = re.search(r"^MONG_GOI=(\d+)$", S12.read_text(encoding="utf-8"), re.M)
    assert m and int(m.group(1)) == len(GOI_BIET) == 11


def test_dung_tu_trong_ra_DAT_lenh_GA_va_condition_None(gcp):
    r = gcp.chay()
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]
    assert "KẾT: ĐẠT" in r.stdout and not H.muc_do(r.stdout)
    # Đ2 (doc ↔ mã): dòng ⭐ XEM chủ đọc cuối BÁO CÁO nói ĐÚNG chữ F03 hiện (`CHUOI-R1-02`), ⛔ nhãn cũ "kho lần"
    assert "Nguồn số HD1 · HD2: kết quả lưu ở kho lần" in r.stdout and "HD2: kho lần" not in r.stdout, r.stdout[-700:]
    n_dat = len([k for k, v in H.dong_bao_cao(r.stdout).items() if v == "ĐẠT"])
    assert n_dat == 24, f"số mục có `mong` = {n_dat} (mong 24: 22 mục + deploy + execute) — đổi thì ghi lại bản khai"
    lenh = gcp.lenh()
    ghi = _ghi(lenh)
    assert not [l for l in ghi if not l.startswith(GHI_CHO_PHEP)], ghi
    assert not [l for l in lenh if l.startswith(("beta ", "alpha "))], "⛔ track beta/alpha (G-10)"
    assert not [l for l in lenh if re.search(r"\b(compute|firewall|sql users|delete|run deploy|services update)\b", l)]
    iam = [l for l in ghi if l.startswith("projects add-iam-policy-binding")]
    assert iam and all("--condition=None" in l for l in iam), iam
    dep = next(l for l in ghi if l.startswith("run jobs deploy"))
    for c in (f"--image={IMAGE}", f"--service-account={SA}", "--command=bash",
              "--args=/app/tools/staging/app/chuoi_job.sh", "--max-retries=0", "--tasks=1", "--memory=2Gi"):
        assert c in dep.split(), (c, dep)
    env = dict(x.split("=", 1) for x in re.search(r"--set-env-vars=(\S+)", dep).group(1).split(","))
    assert env == {"FLS_STG_PROJECT": "du-an-gia", "FLS_STG_CONN": "du-an-gia:asia-southeast1:fls-staging",
                   "FLS_STG_NGUOI_CHAY": NGUOI, "FLS_NGON_MA": TAG}                         # ⛔ mật khẩu/khoá
    ex = [l for l in ghi if l.startswith("run jobs execute")]
    assert len(ex) == 1 and "--wait" in ex[0].split()
    assert ghi.index(dep) < ghi.index(ex[0])
    assert "⭐ XEM" in r.stdout and "fls-staging-chuoi-gia01" in r.stdout


def test_gia_co_rang__beta_run_jobs_va_binding_thieu_condition_bi_TU_CHOI(gcp):
    """Đ5: giả phải CẮN đúng hai lỗi THẬT đã gặp — ⛔ thì bài trên xanh vô nghĩa."""
    gcp.sua(lambda s: s["apis"].append("cloudresourcemanager.googleapis.com"))   # CRM bật ⇒ lỗi CÒN LẠI là `--condition`
    env = dict(os.environ, FLS_GIA_TRANG_THAI=str(gcp.tt))
    g = [sys.executable, str(gcp.dir / "gcloud"), "--project=du-an-gia", "--quiet"]
    r1 = subprocess.run(g + ["beta", "run", "jobs", "deploy", "j", "--image=x:abc1234"], capture_output=True, text=True, env=env)
    assert r1.returncode == 99
    r2 = subprocess.run(g + ["projects", "add-iam-policy-binding", "du-an-gia", f"--member={SA_M}",
                             "--role=roles/cloudsql.client"], capture_output=True, text=True, env=env)
    assert r2.returncode == 1 and "--condition=None" in r2.stderr
    r3 = subprocess.run(g + ["run", "jobs", "deploy", "j", "--image=x:abc1234", "--set-cloudsql-instances=a"],
                        capture_output=True, text=True, env=dict(env))
    assert r3.returncode == 2 and "unrecognized arguments" in r3.stderr


def test_kiem_CHI_DOC_0_lenh_ghi_va_doc_lan_moi_nhat(gcp):
    assert gcp.chay().returncode == 0
    n = len(gcp.lenh())
    truoc = gcp.doc()
    r = gcp.chay("--kiem", nguoi=None)
    assert r.returncode == 0, r.stdout[-2000:]
    assert _ghi(gcp.lenh()[n:]) == [], "--kiem gọi lệnh GHI"
    assert gcp.doc() == truoc
    assert "fls-staging-chuoi-gia01" in r.stdout and "chế độ: --kiem" in r.stdout


def test_chua_co_web_thi_exit_2_va_0_lenh_ghi(tmp_path):
    g = Gcp(tmp_path, run=None)
    r = g.chay()
    assert r.returncode == 2 and "CHUA_CO_WEB" in r.stderr
    assert _ghi(g.lenh()) == []


@pytest.mark.parametrize("args,mau", [
    ((), "--nguoi-chay"), (("--nguoi-chay", "thu@apero.vn"), "thu@apero.vn"), (("--nguoi-chay", "ten co cach"), "chỉ"),
    (("--job", "Job_La"), "chỉ gồm"), (("--la",), "tham số lạ")])
def test_tham_so_xau_exit_2_va_0_lenh_gcloud(gcp, args, mau):
    r = gcp.chay(*args, nguoi=None)
    assert r.returncode == 2 and mau in r.stderr, r.stderr
    assert gcp.lenh() == []


def test_nhat_ky_tre_thi_thu_lai_roi_DAT__tre_qua_han_thi_DO_dung_muc(gcp):
    gcp.sua(lambda s: s.update(nk_tre=2))
    r = gcp.chay()
    assert r.returncode == 0 and "chưa có dòng CHUOI_KQ" in r.stdout, r.stdout[-2000:]
    gcp.sua(lambda s: s.update(nk_tre=99))
    r = gcp.chay("--kiem", nguoi=None)
    assert H.muc_do(r.stdout) == {
        "nhật ký · dòng CHUOI_KQ của lần này", f"gói HD2 đã CHẠY (đếm / {len(GOI_BIET)})", "khối HD1 đã chạy",
        "dòng thêm vào fls_chuoi_lan (đếm)", f"dòng thêm vào fls_chuoi_cong (đếm = {len(GOI_BIET)} gói + HD1)",
        "lần mới nhất ĐỌC LẠI qua hàm của cửa (vai fls_doc) = lần này", "ngọn mã của lần = tag ảnh job",
        M_GOI_DAT, M_CHUA_KY, M_DR3}, r.stdout


def _kq(**sua):
    d = {"goi_hd2": f"{len(GOI_BIET)}/{len(GOI_BIET)}", "hd2_dat": str(len(GOI_BIET)), "hd1": "co", "dong_lan": "1",
         "dong_cong": str(len(GOI_BIET) + 1), "doc_lai": "{exec}", "ngon_ma": TAG, "fx_chan": "-", "thang_fx": "36",
         "chua_ky": "0", "chua_ky_ds": "-", "dr3_ky": "17", "dr3_moi": "17", "dr3_khong_doi": "0", "dr3_ly_do": "-"}
    d.update(sua)
    return RA_DEP[:-1] + ["CHUOI_KQ ma_lan={exec} " + " ".join(f"{k}={v}" for k, v in d.items())]


# (tên, sửa trạng thái TRƯỚC khi chạy, tập mục ĐỎ mong — nguyên văn nhãn). Đ5: mỗi mục bị PHÁ một mình ⇒ ĐỎ một mình.
PHA = [
    ("job_that_bai", lambda s: s.update(job_rc=1),
     {"gcloud run jobs execute --wait (exit)", "lần chạy mới nhất XONG thành công (succeededCount = 1)"}),
    ("thieu_goi", lambda s: s.update(job_ra=_kq(goi_hd2=f"10/{len(GOI_BIET)}", hd2_dat="10")),
     {f"gói HD2 đã CHẠY (đếm / {len(GOI_BIET)})", M_GOI_DAT}),
    ("thieu_HD1", lambda s: s.update(job_ra=_kq(hd1="khong", dong_cong=str(len(GOI_BIET)))),
     {"khối HD1 đã chạy", f"dòng thêm vào fls_chuoi_cong (đếm = {len(GOI_BIET)} gói + HD1)"}),
    ("doc_lai_lan_khac", lambda s: s.update(job_ra=_kq(doc_lai="lan-cu")),
     {"lần mới nhất ĐỌC LẠI qua hàm của cửa (vai fls_doc) = lần này"}),
    ("ngon_ma_khac", lambda s: s.update(job_ra=_kq(ngon_ma="zzz9999")), {"ngọn mã của lần = tag ảnh job"}),
    ("fx_chan", lambda s: s.update(job_ra=_kq(hd2_dat="0", fx_chan="202510", chua_ky="1", chua_ky_ds="202510")),
     {M_GOI_DAT, M_CHUA_KY}),
    ("SA_mat_bi_mat_ghi", lambda s: s["secrets"]["fls-staging-pg-fls_ghi"].update(iam=[]),
     {"SA đọc được bí mật fls-staging-pg-fls_ghi"}),
    ("hai_lan_ghi", lambda s: s.update(job_ra=_kq(dong_lan="2")), {"dòng thêm vào fls_chuoi_lan (đếm)"}),
    ("dr3_thieu_mot_ky", lambda s: s.update(job_ra=_kq(dr3_moi="16")), {M_DR3}),
    ("dr3_khong_dua", lambda s: s.update(job_ra=_kq(dr3_ky="0", dr3_moi="0", dr3_ly_do="WP-C5c_⛔_đạt")), {M_DR3}),
]


@pytest.mark.parametrize("ten,pha,mong_do", PHA, ids=[p[0] for p in PHA])
def test_pha_mot_thu_thi_DUNG_tap_muc_DO(gcp, ten, pha, mong_do):
    gcp.sua(pha)
    r = gcp.chay()
    assert r.returncode == 1 and "KẾT: ĐỎ" in r.stdout, (ten, r.stdout[-2000:])
    assert H.muc_do(r.stdout) == mong_do, (ten, H.muc_do(r.stdout) ^ mong_do)


# ══ CHUOI-R1-03 (KQ-389) — `projects add-iam-policy-binding`/`get-iam-policy` đi qua Cloud Resource Manager ══════════════
M_API = "API bật: run · logging · cloudresourcemanager (đếm / 3)"
M_SA_SQL = "SA có cloudsql.client mức project (binding ⛔ điều kiện)"


def test_gia_CRM_tat_thi_lenh_projects_DO_SERVICE_DISABLED_dung_loi_GCP__CHUOI_R1_03(tmp_path):
    g = Gcp(tmp_path)
    env = dict(os.environ, FLS_GIA_TRANG_THAI=str(g.tt))
    chay = lambda *l: subprocess.run([str(g.dir / "gcloud"), *l], capture_output=True, text=True, env=env)   # noqa: E731
    for lenh in (("projects", "add-iam-policy-binding", "p", "--member=user:a@b.c", "--role=roles/viewer", "--condition=None"),
                 ("projects", "get-iam-policy", "p", "--format=json")):
        r = chay(*lenh)
        assert r.returncode == 1 and "SERVICE_DISABLED" in r.stderr and "cloudresourcemanager.googleapis.com" in r.stderr, lenh
    chay("services", "enable", "cloudresourcemanager.googleapis.com")
    assert chay("projects", "get-iam-policy", "p", "--format=json").returncode == 0           # bật rồi ⇒ sống


def test_12_tu_BAT_cloudresourcemanager_o_buoc_1_va_dem_API_3__CHUOI_R1_03(gcp):
    """Project MỚI (CRM tắt) ⇒ 12 chạy ĐẠT được vì ① bật CẢ ba API — ⛔ phụ thuộc 07 chạy trước."""
    assert "cloudresourcemanager.googleapis.com" not in gcp.doc()["apis"]            # mẫu số (Đ3): xuất phát từ CRM TẮT
    r = gcp.chay()
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-1500:]
    assert any(l.startswith("services enable") and "cloudresourcemanager.googleapis.com" in l for l in gcp.lenh())
    assert H.dong_bao_cao(r.stdout).get(M_API) == "ĐẠT", H.dong_bao_cao(r.stdout)
    assert "IAM_LOI" not in r.stderr


def test_12_CRM_vua_bat_chua_lan_truyen_thi_THU_LAI_roi_DAT__CHUOI_R1_03(gcp):
    gcp.sua(lambda s: s.update(api_tre=2))             # API ĐÃ bật nhưng 2 lần gọi `projects …` đầu vẫn SERVICE_DISABLED
    r = gcp.chay()
    assert r.returncode == 0 and "IAM_LOI" not in r.stderr, r.stdout[-2500:] + r.stderr[-1500:]
    assert gcp.doc()["api_tre"] == 0                   # giả ĐÃ cắn đúng 2 lần (⛔ xanh vì giả ⛔ cắn)


def test_12_khong_bat_duoc_CRM_thi_DO_NOI_NGUYEN_NHAN__khong_phai_None__CHUOI_R1_03(gcp):
    gcp.sua(lambda s: s.update(crm_khong_bat=True))    # ① ⛔ bật được CRM (⛔ quyền serviceusage / chính sách tổ chức)
    r = gcp.chay()
    assert r.returncode == 1 and "IAM_LOI" in r.stderr and "SERVICE_DISABLED" in r.stderr, r.stdout[-2000:] + r.stderr[-1500:]
    assert M_SA_SQL in H.muc_do(r.stdout) and M_API in H.muc_do(r.stdout), H.muc_do(r.stdout)
    hang = next(l for l in r.stdout.splitlines() if M_SA_SQL in l)
    assert "cloudresourcemanager" in hang and "SERVICE_DISABLED" in hang, hang           # NÊU nguyên nhân…
    assert "None" not in hang, hang                                                       # …⛔ "None (mong True)"


def test_12_kiem_khi_CRM_tat_thi_muc_SA_DO_noi_nguyen_nhan__CHUOI_R1_03(gcp):
    r = gcp.chay("--kiem", nguoi=None)
    hang = next(l for l in r.stdout.splitlines() if M_SA_SQL in l)
    assert "[ĐỎ]" in hang and "cloudresourcemanager" in hang and "None" not in hang, hang


def test_SA_chi_co_cloudsql_DIEU_KIEN_thi_DO__script_gan_KHONG_dieu_kien(gcp):
    """Binding CÓ điều kiện ⛔ tính (hết hạn là mất quyền) — mục chỉ ĐẠT nhờ binding ⛔ điều kiện script gán."""
    gcp.sua(lambda s: s.update(piam=[{"role": "roles/cloudsql.client", "members": [SA_M],
                                      "condition": {"title": "t", "expression": "false"}}]))
    r = gcp.chay("--kiem", nguoi=None)          # chưa có job + binding chỉ có điều kiện
    assert "SA có cloudsql.client mức project (binding ⛔ điều kiện)" in H.muc_do(r.stdout)
    r = gcp.chay()
    assert r.returncode == 0, H.muc_do(r.stdout)


# ══ ⓐ CHUỖI THẬT trên kho TEST — FX_CHAN có tên ⇒ ký qua tuyến F08 ⇒ ĐẠT; chỉ-thêm ══════════════════════════════════
TEN_KHO = "fls_test_chuoi12"


@pytest.fixture(scope="module")
def chuoi_that(tmp_path_factory):
    from tests.tich_hop.test_hd2_xuyen_suot import _goi, _may, _nap_config
    from fls.api import bang_tuyen as bt
    dsn = doi_ten_kho(dsn_test(), TEN_KHO)
    dung_lai_kho_test(dsn)
    _nap_config(dsn)
    g = Gcp(tmp_path_factory.mktemp("gcp12"),
            job_lenh=[sys.executable, str(H.GOC / "tools" / "chay_chuoi_kho.py"), "--nguoi-chay", NGUOI, "--noi-chay", "thu"],
            job_env_them={"PG_DSN": dsn, "PG_DSN_GHI": dsn, "PYTHONUTF8": "1"})
    r1 = g.chay()
    with psycopg.connect(dsn, autocommit=True) as c:
        thang = [d.yyyymm for d in chc.doc_fx(c).ky if d.yyyymm not in set(chc.doc_fx(c).lac)]
    with _may(dsn, ghi=True) as m:
        ky = {t: _goi(m, f"{bt.TIEN_TO}/config/fx/{t}/sign", "POST")[0] for t in thang}
    r2 = g.chay()
    r3 = g.chay()                                     # chạy lại, ⛔ đổi đầu vào ⇒ DR3 `khong_doi`
    with _may(dsn, ghi=False) as m:
        snap = {k: _goi(m, f"{bt.TIEN_TO}/report/snapshot/{k}") for k in (202512, 202602, 202609)}
    with psycopg.connect(dsn, autocommit=True) as c:
        lan = c.execute("SELECT ma_lan_chay, so_goi, so_goi_dat FROM fls_chuoi_lan ORDER BY lan_id").fetchall()
        cong = c.execute("SELECT count(*) FROM fls_chuoi_cong").fetchone()[0]
        n_tmp = c.execute("SELECT count(*) FROM fls_cau_hinh_ban WHERE bang = 'IX.TMP'").fetchone()[0]
    return {"dsn": dsn, "g": g, "r1": r1, "r2": r2, "r3": r3, "ky": ky, "thang": thang, "lan": lan, "cong": cong,
            "snap": snap, "n_tmp": n_tmp}


def test_THAT_chua_ky_FX_CHAN_DO_dung_hai_muc_co_TEN_thang(chuoi_that):
    r = chuoi_that["r1"]
    assert r.returncode == 1, r.stdout[-3000:] + str(chuoi_that["g"].doc().get("job_stderr"))
    # AC-6: C5c ĐỎ (FX_CHAN) ⇒ ⛔ đưa bản DR3 nào — ĐỎ CÓ TÊN, ⛔ bản của một engine đang đỏ
    assert H.muc_do(r.stdout) == {M_GOI_DAT, M_CHUA_KY, M_DR3}, r.stdout[-3000:]
    assert "WP-C5c ⛔ đạt" in r.stdout
    assert len(chuoi_that["thang"]) == 36                                       # mẫu số: 36 tháng ⛔ kể LẠC (Đ3)
    assert re.search(r"tháng CHƯA ký \(thông tin.*\)\s+202401,202402,", r.stdout)
    assert r.stdout.count("FX_CHAN ") >= len(GOI_BIET), "mỗi gói phải nói tháng nào chặn"
    for g in GOI_BIET:
        assert re.search(rf"· {re.escape(g)}\s+dat=false fx_chan=\d{{6}}", r.stdout), g


def test_THAT_ky_qua_tuyen_F08_roi_chay_lai_DAT_va_kho_co_HAI_lan(chuoi_that):
    assert set(chuoi_that["ky"].values()) == {201}, chuoi_that["ky"]            # tuyến ký THẬT, actor từ thẻ
    r = chuoi_that["r2"]
    assert r.returncode == 0, H.muc_do(r.stdout) and r.stdout[-3000:]
    assert "KẾT: ĐẠT" in r.stdout
    # (mã lần, số khối, số khối đạt): lần 1 = 0 đạt (11 FX_CHAN + HD1 đỏ có sẵn 5/23 kỳ); lần 2 = 11 gói HD2 đạt + HD1 đỏ
    assert chuoi_that["lan"] == [("fls-staging-chuoi-gia01", 12, 0), ("fls-staging-chuoi-gia02", 12, len(GOI_BIET)),
                                 ("fls-staging-chuoi-gia03", 12, len(GOI_BIET))]
    assert chuoi_that["cong"] == 36                                             # chỉ-THÊM: lần cũ còn nguyên


def test_THAT_gates_doc_LAN_MOI_NHAT_gia03_tu_kho(chuoi_that):
    from tests.repo.test_ket_qua_chuoi import gates
    d = gates(chuoi_that["dsn"])
    assert d["nguon_so"]["loai"] == "kho" and d["nguon_so"]["ma_lan_chay"] == "fls-staging-chuoi-gia03"
    assert d["nguon_so"]["nguoi_chay"] == NGUOI and d["nguon_so"]["ngon_ma"] == TAG
    hd2 = {c["ma"]: c["dat"] for c in d["cong"] if c["ma"].startswith("HD2_")}
    assert hd2 and all(v is True for k, v in hd2.items() if k in ("HD2_WP_C2", "HD2_WP_C3", "HD2_WP_C4")), hd2


# ══ ⓒ chuoi_job.sh CHẠY THẬT — vai fls_doc/fls_ghi THẬT, Secret Manager GIẢ ═════════════════════════════════════════
def test_chuoi_job_sh_ghi_bang_fls_ghi_doc_bang_fls_doc_mat_khau_khong_ro(kho_san, tmp_path):
    from tests.staging.test_03_dung_app import _may_chu
    sv = _may_chu(H.MK)
    proxy = tmp_path / "proxy"
    proxy.write_text("#!/usr/bin/env bash\nexec sleep 600\n")
    proxy.chmod(0o755)
    tam = tmp_path / "tam"
    tam.mkdir()
    env = {k: v for k, v in os.environ.items() if k not in ("PG_DSN", "PG_DSN_TEST", "PGPASSWORD", "PGPASSFILE")}
    env.update(FLS_STG_PROJECT="du-an-gia", FLS_STG_CONN="du-an-gia:asia-southeast1:fls-staging",
               FLS_STG_NGUOI_CHAY=NGUOI, FLS_NGON_MA=TAG, FLS_STG_CONG_PROXY=str(H.cong_pg()),
               FLS_STG_KHO=kho_san["kho"], FLS_STG_PYTHON=sys.executable, FLS_STG_PROXY=str(proxy),
               FLS_STG_NOI_CHAY="thu", CLOUD_RUN_EXECUTION="fls-staging-chuoi-thu01", TMPDIR=str(tam),
               FLS_STG_URL_METADATA=f"http://127.0.0.1:{sv.server_port}", FLS_STG_URL_SM=f"http://127.0.0.1:{sv.server_port}",
               PYTHONUTF8="1")
    try:
        r = subprocess.run(["bash", str(H.STG / "app" / "chuoi_job.sh")], capture_output=True, text=True, env=env, timeout=600)
    finally:
        sv.shutdown()
    ra = r.stdout + r.stderr
    assert r.returncode == 0, ra[-3000:]
    for mk in H.MK.values():
        assert mk not in ra, "mật khẩu rò ra đầu ra"
    assert list(tam.iterdir()) == [], "thư mục tạm (PGPASSFILE) ⛔ bị xoá"
    assert {s for _, s in sv.da_doc} == {"fls-staging-pg-fls_doc", "fls-staging-pg-fls_ghi"}   # ⛔ jwt/admin/postgres
    kq = re.search(r"^CHUOI_KQ (.+)$", r.stdout, re.M)
    assert kq, r.stdout[-2000:]
    d = dict(x.split("=", 1) for x in kq.group(1).split())
    # kho scratch ⛔ nạp config ⇒ 11 gói ĐỎ "IX.FX ⛔ đọc được" (Đ5: ⛔ nổ) — nhưng ĐỦ 11 khối + HD1 vào kho
    assert (d["goi_hd2"], d["dong_lan"], d["dong_cong"], d["doc_lai"], d["thang_fx"]) == \
        (f"{len(GOI_BIET)}/{len(GOI_BIET)}", "1", str(len(GOI_BIET) + 1), "fls-staging-chuoi-thu01", "0")
    dsn = lambda v: f"host=127.0.0.1 port={H.cong_pg()} dbname={kho_san['kho']} user={v} password={H.MK['fls-staging-pg-' + v]}"  # noqa: E731
    with psycopg.connect(dsn("fls_doc"), autocommit=True) as c:
        assert c.execute("SELECT nguoi_chay, noi_chay, ngon_ma FROM fls_chuoi_lan").fetchall() == [(NGUOI, "thu", TAG)]
        with pytest.raises(psycopg.Error):
            c.execute("INSERT INTO fls_chuoi_lan (ma_lan_chay, bat_dau, xong, ngon_ma, nguoi_chay, noi_chay, so_goi,"
                      " so_goi_dat) VALUES ('x', now(), now(), 'a', 'b', 'thu', 0, 0)")
    with psycopg.connect(dsn("fls_ghi"), autocommit=True) as c:
        for sql in ("UPDATE fls_chuoi_lan SET nguoi_chay = 'ke.gian' WHERE false", "DELETE FROM fls_chuoi_cong WHERE false"):
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                c.execute(sql)


def test_chuoi_job_sh_thieu_bi_mat_ghi_DUNG_truoc_proxy(kho_san, tmp_path):
    from tests.staging.test_03_dung_app import _may_chu
    sv = _may_chu(H.MK, thieu={"fls-staging-pg-fls_ghi"})
    proxy = tmp_path / "proxy"
    proxy.write_text(f"#!/usr/bin/env bash\ntouch {tmp_path}/proxy_da_chay\nexec sleep 600\n")
    proxy.chmod(0o755)
    env = dict(os.environ, FLS_STG_PROJECT="du-an-gia", FLS_STG_CONN="a:b:c", FLS_STG_NGUOI_CHAY=NGUOI, FLS_NGON_MA=TAG,
               FLS_STG_PYTHON=sys.executable, FLS_STG_PROXY=str(proxy),
               FLS_STG_URL_METADATA=f"http://127.0.0.1:{sv.server_port}", FLS_STG_URL_SM=f"http://127.0.0.1:{sv.server_port}")
    try:
        r = subprocess.run(["bash", str(H.STG / "app" / "chuoi_job.sh")], capture_output=True, text=True, env=env, timeout=120)
    finally:
        sv.shutdown()
    assert r.returncode != 0 and not (tmp_path / "proxy_da_chay").exists()


def test_goi_con_KHONG_thay_DSN_ghi(monkeypatch):
    """Tiến trình con của gói/HD1 chỉ được vai ĐỌC — `PG_DSN_GHI` ⛔ lọt vào môi trường của nó (chạy `main` thật)."""
    import psycopg as pg
    import tools.chay_chuoi_kho as ck
    thay = []

    class Dung(Exception):
        pass

    def gia_run(cmd, **k):
        thay.append(k["env"])
        return subprocess.CompletedProcess(cmd, 1, "", "gia")
    monkeypatch.setattr(ck.subprocess, "run", gia_run)
    monkeypatch.setattr(pg, "connect", lambda *a, **k: (_ for _ in ()).throw(Dung()))
    monkeypatch.setenv("PG_DSN", "postgresql://doc@x/kho_gia")
    monkeypatch.setenv("PG_DSN_GHI", "postgresql://ghi@x/kho_gia")
    with pytest.raises(Dung):
        ck.main(["--nguoi-chay", "a", "--noi-chay", "thu", "--ngon-ma", "abc"])
    assert len(thay) == len(GOI_BIET) + 1                                  # 11 gói + HD1 (Đ3: tập ⛔ rỗng)
    assert all("PG_DSN_GHI" not in e and e["PG_DSN"] == "postgresql://doc@x/kho_gia" for e in thay)


# ══ CHUOI-R1-01 (KQ-389) — MỌI đường tới mật khẩu `fls_ghi` ở tiến trình con của gói ═══════════════════════════════════
#  ⛔ Bài cũ `test_goi_con_KHONG_thay_DSN_ghi` chỉ canh MỘT biến (`PG_DSN_GHI`) ⇒ XANH trong khi `PGPASSFILE` (một tệp
#  chứa CẢ HAI mật khẩu) lọt vào 13/13 tiến trình con và libpq tự tra `fls_ghi`. Cách ly phải được THỬ LÀM điều bị cấm
#  (nối THẬT bằng vai ghi), ⛔ đọc tên biến (Đ5: cổng chỉ báo "có biến" thì xanh mãi mãi).
#  Đầu dò = `sitecustomize` nạp vào MỌI `python -c` (= tiến trình con của gói; ⛔ cha `python tools/chay_chuoi_kho.py`).
_SITE_DAU_DO = r"""
import sys
if sys.argv and sys.argv[0] == "-c":
    import json, os, re, tempfile
    LOG, MK_GHI, DIEM = %(log)r, %(mk_ghi)r, %(diem)r         # điểm nối = kho scratch của bài (⛔ đọc biến của kho thật)
    ket = {"con": (sys.argv[1] if len(sys.argv) > 1 else "")[:30]}
    try:
        import psycopg
        def thu(vai, **them):
            try:
                with psycopg.connect(user=vai, connect_timeout=8, **DIEM, **them) as c:
                    c.execute("SELECT 1")
                return True
            except Exception as e:                                   # noqa: BLE001
                ket.setdefault("loi", {})[vai] = str(e).strip().splitlines()[0][:100]
                return False
        ket["doc_ket_noi"] = thu("fls_doc")                          # đường ĐỌC phải sống (Đ3: ⛔ xanh trên tập rỗng)
        ket["ghi_ket_noi"] = thu("fls_ghi")                          # libpq tự tra: biến · PGPASSFILE · ~/.pgpass
        tep_dv = [t for t in (os.environ.get("PGSERVICEFILE"), os.path.expanduser("~/.pg_service.conf"),
                              os.path.join(os.environ.get("PGSYSCONFDIR", "/nonexistent"), "pg_service.conf")) if t]
        ket["ghi_qua_dich_vu"] = False
        for t in tep_dv:                                             # đường TỆP DỊCH VỤ: thử MỌI [mục]
            if os.path.isfile(t):
                for m in re.finditer(r"^\[(.+?)\]", open(t, encoding="utf-8", errors="replace").read(), re.M):
                    ket["ghi_qua_dich_vu"] |= thu("fls_ghi", service=m.group(1))
        ket["mk_ghi_trong_env"] = any(MK_GHI in v for v in os.environ.values())
        gap = False                                                  # đường LỤC TỆP: ⛔ tệp nào trong TMPDIR/PGPASSFILE giữ mk
        goc = tempfile.gettempdir()
        ung = [os.environ.get("PGPASSFILE"), os.environ.get("PGSERVICEFILE")]
        ung += [os.path.join(d, f) for d, _, fs in os.walk(goc) for f in fs]
        for t in ung:
            try:
                gap |= bool(t) and MK_GHI.encode() in open(t, "rb").read()
            except OSError:
                pass
        ket["mk_ghi_trong_tep"] = gap
        try:                                                         # đường /proc của CHA
            ket["mk_ghi_trong_env_cha"] = MK_GHI.encode() in open("/proc/%%d/environ" %% os.getppid(), "rb").read()
        except OSError:
            ket["mk_ghi_trong_env_cha"] = False
    except Exception as e:                                           # noqa: BLE001
        ket["dau_do_no"] = repr(e)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(ket, ensure_ascii=False) + "\n")
"""


def _chay_job_co_dau_do(kho_san, tmp_path, them_env=None):
    """`chuoi_job.sh` THẬT trên kho scratch qua bước 02 (vai `fls_doc`/`fls_ghi` THẬT, Secret Manager GIẢ) + đầu dò ở mọi
    `python -c`. ⇒ `(r, [dòng đầu dò của từng tiến trình con], tam)`."""
    from tests.staging.test_03_dung_app import _may_chu
    sv = _may_chu(H.MK)
    proxy = tmp_path / "proxy"
    proxy.write_text("#!/usr/bin/env bash\nexec sleep 600\n")
    proxy.chmod(0o755)
    tam = tmp_path / "tam"
    tam.mkdir()
    dd = tmp_path / "dau_do"
    dd.mkdir()
    log = tmp_path / "dau_do.log"
    (dd / "sitecustomize.py").write_text(_SITE_DAU_DO % {"log": str(log), "mk_ghi": H.MK["fls-staging-pg-fls_ghi"],
                                                        "diem": {"host": "127.0.0.1", "port": H.cong_pg(), "dbname": kho_san["kho"]}},
                                         encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in ("PG_DSN", "PG_DSN_TEST", "PGPASSWORD", "PGPASSFILE")}
    env.update(FLS_STG_PROJECT="du-an-gia", FLS_STG_CONN="du-an-gia:asia-southeast1:fls-staging",
               FLS_STG_NGUOI_CHAY=NGUOI, FLS_NGON_MA=TAG, FLS_STG_CONG_PROXY=str(H.cong_pg()),
               FLS_STG_KHO=kho_san["kho"], FLS_STG_PYTHON=sys.executable, FLS_STG_PROXY=str(proxy),
               FLS_STG_NOI_CHAY="thu", CLOUD_RUN_EXECUTION="fls-staging-chuoi-thu02", TMPDIR=str(tam),
               FLS_STG_URL_METADATA=f"http://127.0.0.1:{sv.server_port}", FLS_STG_URL_SM=f"http://127.0.0.1:{sv.server_port}",
               PYTHONUTF8="1", PYTHONPATH=os.pathsep.join(x for x in (str(dd), os.environ.get("PYTHONPATH", "")) if x))
    env.update(them_env or {})
    try:
        r = subprocess.run(["bash", str(H.STG / "app" / "chuoi_job.sh")], capture_output=True, text=True, env=env, timeout=600)
    finally:
        sv.shutdown()
    dong = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    return r, dong, tam


def test_chuoi_job_sh_MOI_goi_con_THU_noi_bang_fls_ghi_deu_THAT_BAI__CHUOI_R1_01(kho_san, tmp_path):
    r, dong, tam = _chay_job_co_dau_do(kho_san, tmp_path)
    ra = r.stdout + r.stderr
    assert r.returncode == 0, ra[-3000:]
    assert len(dong) == len(GOI_BIET) + 1, (len(dong), ra[-1500:])           # 11 gói + HD1 — mẫu số khai trước (Đ3)
    assert [d for d in dong if "dau_do_no" in d] == [], dong[:2]
    assert all(d["doc_ket_noi"] for d in dong), dong[:2]                     # đầu dò THẤY đường đọc ⇒ ⛔ xanh trên tập rỗng
    ro = {d["con"]: {k: d[k] for k in ("ghi_ket_noi", "ghi_qua_dich_vu", "mk_ghi_trong_env", "mk_ghi_trong_tep",
                                      "mk_ghi_trong_env_cha") if d.get(k)} for d in dong}
    assert not any(ro.values()), f"tiến trình con có đường tới mật khẩu fls_ghi: {ro}"
    assert list(tam.iterdir()) == [], "thư mục tạm ⛔ bị xoá"
    assert H.MK["fls-staging-pg-fls_ghi"] not in ra


def _tep_mk(tmp_path, ten, dong):
    t = tmp_path / ten
    t.write_text("\n".join(dong) + "\n", encoding="utf-8")
    t.chmod(0o600)
    return t


def test_goi_con_CHI_thay_mat_khau_vai_DOC__moi_duong_env_passfile_dich_vu__CHUOI_R1_01(monkeypatch, tmp_path):
    """Chạy `main` thật, bắt môi trường của MỌI tiến trình con: ⛔ biến nào mang mật khẩu ghi, `PGPASSFILE` chỉ có dòng
    của vai ĐỌC (⛔ cả dòng `*`), ⛔ trỏ tới tệp dịch vụ; cha vẫn GHI được (mật khẩu ghi đi `password=`, ⛔ qua DSN)."""
    import psycopg as pg
    import tools.chay_chuoi_kho as ck
    MK_G, MK_D = "MKGIA-ghi-hoang-tuong-1", "MKGIA-doc-hoang-tuong-2"
    ca_hai = _tep_mk(tmp_path, "pgpass_hai_vai", [
        f"127.0.0.1:5432:kho_gia:fls_doc:{MK_D}", f"127.0.0.1:5432:kho_gia:fls_ghi:{MK_G}", f"*:*:*:*:{MK_G}"])
    tep_ghi = _tep_mk(tmp_path, "pgpass_ghi", [f"127.0.0.1:5432:kho_gia:fls_ghi:{MK_G}"])
    dv = _tep_mk(tmp_path, "dich_vu.conf", ["[ghi]", "host=127.0.0.1", "user=fls_ghi", f"password={MK_G}"])
    thay = []

    class Dung(Exception):
        pass

    def gia_run(cmd, **k):
        e = dict(k["env"])
        pf = e.get("PGPASSFILE")
        e["__noi_dung_pgpass"] = open(pf, encoding="utf-8").read() if pf and os.path.exists(pf) else ""
        thay.append(e)
        return subprocess.CompletedProcess(cmd, 1, "", "gia")
    cac_ket_noi = []

    def gia_connect(*a, **k):
        cac_ket_noi.append((a, k))
        raise Dung()
    monkeypatch.setattr(ck.subprocess, "run", gia_run)
    monkeypatch.setattr(pg, "connect", gia_connect)
    monkeypatch.setenv("PG_DSN", "postgresql://fls_doc@127.0.0.1:5432/kho_gia")
    monkeypatch.setenv("PG_DSN_GHI", "postgresql://fls_ghi@127.0.0.1:5432/kho_gia")
    monkeypatch.setenv("PGPASSFILE", str(ca_hai))                       # cách `chuoi_job.sh` CŨ đặt: MỘT tệp, hai vai
    monkeypatch.setenv("FLS_PGPASSFILE_GHI", str(tep_ghi))              # cách MỚI: tệp riêng của vai ghi
    monkeypatch.setenv("PGPASSWORD", MK_G)
    monkeypatch.setenv("PGSERVICE", "ghi")
    monkeypatch.setenv("PGSERVICEFILE", str(dv))
    with pytest.raises(Dung):
        ck.main(["--nguoi-chay", "a", "--noi-chay", "thu", "--ngon-ma", "abc"])
    assert len(thay) == len(GOI_BIET) + 1                                  # mẫu số (Đ3)
    for e in thay:
        assert {"PG_DSN_GHI", "FLS_PGPASSFILE_GHI", "PGPASSWORD", "PGSERVICE", "PGSERVICEFILE"} & set(e) == set(), sorted(e)
        assert not any(MK_G in str(v) for v in e.values()), "mật khẩu ghi nằm trong môi trường/tệp của con"
        dong = [l for l in e["__noi_dung_pgpass"].splitlines() if l.strip()]
        assert dong and all(l.split(":")[3] == "fls_doc" for l in dong), dong     # CHỈ dòng vai đọc (⛔ `*`)
    assert not tep_ghi.exists(), "tệp mật khẩu ghi ⛔ bị XOÁ ngay khi cha đọc xong (con ⛔ lục được)"
    (a, k), = cac_ket_noi[:1]
    assert k.get("password") == MK_G and MK_G not in str(a), (a, k.keys())  # cha GHI được — mật khẩu đi `password=`


def test_tach_dong_pgpass_thoat_dau_hai_cham__bo_chu_thich_rong_thieu_truong__CHUOI_R1_01():
    """Bộ tách dòng tệp mật khẩu libpq (nền của `env_con` · `nap_mat_khau_ghi`): sai ⇒ mật khẩu ghi lọt qua bộ lọc hoặc cha
    ⛔ ghi được. `\\:` · `\\\\` là ký tự thoát; chú thích/rỗng/thiếu trường ⇒ `None`; dòng `*` giữ nguyên ⇒ KHÔNG khớp vai."""
    import tools.chay_chuoi_kho as ck
    assert ck._tach_pgpass("h:5432:k:fls_ghi:mk") == ["h", "5432", "k", "fls_ghi", "mk"]
    assert ck._tach_pgpass("h:5432:k:fls_ghi:a\\:b\\\\c") == ["h", "5432", "k", "fls_ghi", "a:b\\c"]
    assert ck._tach_pgpass("*:*:*:*:mk")[3] == "*"
    assert ck._tach_pgpass("# h:5432:k:fls_ghi:mk") is None and ck._tach_pgpass("") is None and ck._tach_pgpass("a:b:c") is None


def test_thieu_DSN_ghi_exit_2_TRUOC_khi_chay_goi(monkeypatch):
    import tools.chay_chuoi_kho as ck
    monkeypatch.setattr(ck.subprocess, "run", lambda *a, **k: pytest.fail("chạy gói khi ⛔ ghi được"))
    monkeypatch.setenv("PG_DSN", "postgresql://doc@x/kho_gia")
    monkeypatch.delenv("PG_DSN_GHI", raising=False)
    assert ck.main(["--nguoi-chay", "a", "--noi-chay", "thu", "--ngon-ma", "abc"]) == 2


# ══ AC-6 — bản Daily Report 3 (IX.TMP) mỗi kỳ có dữ liệu; chạy lại ⇒ ⛔ phiên bản mới ═════════════════════════════════
def test_THAT_DR3_dua_ban_moi_ky_co_du_lieu_roi_chay_lai_KHONG_DOI(chuoi_that):
    r2, r3 = chuoi_that["r2"].stdout, chuoi_that["r3"].stdout
    ky2 = [int(x) for x in re.findall(r"^\s+Daily Report 3 · kỳ đã đưa \(thông tin\)\s+(\S+)$", r2, re.M)[0].split(",")]
    assert ky2 == KY_DR3, ky2                                                   # 17 kỳ, ⛔ 202609 (ảnh đóng băng)
    assert re.search(r"kỳ có dữ liệu / bản MỚI / ⛔ đổi \(thông tin\)\s+17 / 17 / 0$", r2, re.M), r2[-2500:]
    assert re.search(r"kỳ có dữ liệu / bản MỚI / ⛔ đổi \(thông tin\)\s+17 / 0 / 17$", r3, re.M), r3[-2500:]
    assert chuoi_that["r3"].returncode == 0 and M_DR3 not in H.muc_do(r3)
    assert chuoi_that["n_tmp"] == len(KY_DR3)                                   # 17 sự kiện "đưa bản", ⛔ 34


def test_THAT_tuyen_F08_snapshot_ky_co_ban_1_chua_ky__202609_KHONG_co(chuoi_that):
    st, env = chuoi_that["snap"][202512]
    assert st == 200, env
    ban = env["data"]["ban"]
    assert [(b["phien_ban"], b["trang_thai"], b["nguoi_dua"]) for b in ban] == \
        [(1, "chua_ky", "engine-chuoi:fls-staging-chuoi-gia02")]                # lần đưa ĐẦU; gia03 ⛔ sinh bản
    assert chuoi_that["snap"][202602][1]["data"]["ban"][0]["phien_ban"] == 1
    # 202609 (kỳ chủ xem trên link): phần NGÀY ⛔ có ô ⇒ ⛔ đưa bản — F08 nói đúng "chưa có bản" (CHUOI-D-08)
    assert chuoi_that["snap"][202609][0] == 200 and chuoi_that["snap"][202609][1]["data"]["ban"] == []


def test_ky_co_du_lieu_CHI_ky_co_o_phan_NGAY():
    """Hàm thuần: tháng 2025-01 có ô khối GROUP (khối của khuôn) ⇒ có bản; 2025-02 chỉ có khối lạ `XYZ` ⇒ phần ngày 0 ô
    ⇒ ⛔ bản dù luỹ kế (ATL) có ô ở MỌI kỳ — đúng lỗi "báo cáo ngày ⛔ có ngày nào" (Đ3)."""
    import datetime as dt
    import tools.chay_chuoi_kho as ck
    s = lambda d: (d - dt.date(1899, 12, 30)).days            # noqa: E731
    luoi = {"pla3_daily": {("GROUP", "GI", s(dt.date(2025, 1, 3))): 1, ("XYZ", "GI", s(dt.date(2025, 2, 3))): 2},
            "atl": {("GROUP", "GI", "2025"): 5, ("GROUP", "GI", "2025M01"): 5, ("GROUP", "GI", "2025M02"): 5}}
    bao, xet = ck.ky_co_du_lieu(luoi)
    assert xet == [202501, 202502] and sorted(bao) == [202501], (xet, sorted(bao))
    assert bao[202501]["ky"] == 202501 and bao[202501]["fs"] == "FS1_FS2_gop"
