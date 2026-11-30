# -*- coding: utf-8 -*-
"""`WO-387` AC-1 · AC-4 — F03 'Cổng hôm nay' NÓI nguồn số HD1/HD2: *kho lần X lúc Y* hay *số đóng băng repo*.

Đi QUA máy chủ thử THẬT (`fls/web/phuc_vu.py` + `fls/api/cua.py`) như `test_isp_f03_hd` (vòng tròn B2: tuyến ĐO, màn VẼ):
  · node headless (`khung_node`) nuôi `man_f03.js` bằng envelope THẬT của `GET /gates` — hai nhánh (kho có lần · kho rỗng);
  · Chromium THẬT, 390 px: dòng `#f03-nguon` hiện đúng chuỗi tuyến trả + ⛔ tràn khung nhìn.
⛔ có node/Chromium ⇒ BỎ QUA (⛔ xanh giả) — `--duong-nen` bắt skip.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import json
import os
import re
import subprocess
import threading
import time

import psycopg
import pytest

from fls.api import cua, the
from fls.db.kho import doi_ten_kho, dsn_test, dung_lai_kho_test, noi_chi_doc
from fls.repo import ket_qua_chuoi as kqc
from fls.web.phuc_vu import lam_nguoi_phuc_vu
from tests.repo.test_ket_qua_chuoi import TEP_DO, TEP_HD2, _tach_khoi
from tests.web import khung_node as kn
from tests.web.test_isp_f03_hd import CHROME, NODE, PW, TEP_F03, _gates, can_browser
from tests.web.than_sinh import than_sinh

pytestmark = pytest.mark.pg

KHOA = "khoa-thu-f03-nguon-so-wo387-dai-hon-ba-muoi-hai-ky-tu"
MA_LAN = "fls-staging-chuoi-x7k2q"


@pytest.fixture(scope="module")
def hai_kho():
    co, rong = doi_ten_kho(dsn_test(), "fls_test_f03_nguon"), doi_ten_kho(dsn_test(), "fls_test_f03_rong")
    for d in (co, rong):
        dung_lai_kho_test(d)
    khoi = _tach_khoi()
    khoi["HD1"] = json.loads(TEP_DO.read_text(encoding="utf-8"))
    t = dt.datetime(2026, 11, 30, 8, 15, 42, tzinfo=dt.timezone.utc)
    with psycopg.connect(co) as c:
        kqc.ghi_lan(c, ma_lan_chay=MA_LAN, bat_dau=t - dt.timedelta(seconds=60), xong=t, ngon_ma="abc1234",
                    nguoi_chay="chu.du.an", noi_chay="cloud_run_job", khoi=khoi)
        c.commit()
    return {"co": co, "rong": rong}


@contextlib.contextmanager
def _may(dsn):
    cu = os.environ.get(the.BIEN_KHOA)
    os.environ[the.BIEN_KHOA] = KHOA

    @contextlib.contextmanager
    def mo():
        c = noi_chi_doc(dsn)
        try:
            yield c
        finally:
            c.close()
    tok = the.dong_the({"sub": "ke.toan@apero.vn", "exp": int(time.time()) + 600, "vai": ["ke_toan"]}, KHOA.encode())
    m = cua.dung_may(mo, cong=0, tep_do=str(TEP_DO), tep_hd2=str(TEP_HD2),
                     phuc_vu_tep=lam_nguoi_phuc_vu({"the": tok, "actor": "ke.toan@apero.vn", "cho_ghi": False},
                                                   than_sinh=than_sinh()))
    threading.Thread(target=m.serve_forever, daemon=True).start()
    try:
        yield m, tok
    finally:
        m.shutdown()
        m.server_close()
        os.environ.pop(the.BIEN_KHOA, None) if cu is None else os.environ.__setitem__(the.BIEN_KHOA, cu)


def _ve(data: dict) -> dict:
    kb = ("_TRA['/gates'] = {data: %s};"
          "const o = document.createElement('div'); o.id = 'than-f03'; document.body.appendChild(o);"
          "await F03.ve_cong(o);"
          "const n = document.getElementById('f03-nguon');"
          "return {nguon: n ? n.textContent : null, so_the: document.querySelectorAll('.gate').length};"
          % json.dumps(data, ensure_ascii=False))
    ra = kn._chay(kb, tep=TEP_F03, vo="")
    ra["html"] = ra["nguon"]                          # HTML thô — để canh LỚP chip (xanh `ok` = khẳng định đã đo)
    if ra["nguon"] is not None:                       # `dom_gia.js`: textContent = HTML thô ⇒ bóc thẻ
        ra["nguon"] = " ".join(re.sub(r"<[^>]+>", "", ra["nguon"]).split())
    return ra


@kn.can_node
def test_F03_vm_nhanh_KHO_hien_ma_lan_gio_nguoi_chay(hai_kho):
    with _may(hai_kho["co"]) as (m, tok):
        env = _gates(m, tok)
    ng = env["data"]["nguon_so"]
    assert ng["loai"] == "kho" and ng["ma_lan_chay"] == MA_LAN
    ve = _ve(env["data"])
    assert ve["so_the"] == len(env["data"]["cong"]) > 0                     # tập ⛔ rỗng (Đ3)
    n = ve["nguon"]
    assert n is not None and n.startswith("Nguồn số HD1 · HD2: kết quả lưu ở kho"), n
    for chu in (f"lần {MA_LAN}", "lúc 2026-11-30 15:15:42 (giờ VN)", "mã abc1234", "người chạy chu.du.an",
                f"{ng['so_goi_dat']}/12 khối đạt",
                # ⭐ CHUOI-R1-02 (Đ4): nói NGUỒN ĐẦU VÀO + (Đ3) sổ ITL rỗng là KẾT QUẢ, ⛔ lặng
                "đầu vào của số: ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp", "sổ ITL RỖNG · 0 dòng"):
        assert chu in n, (chu, n)
    # chip XANH `ok` = "đã đo" — ⛔ dán cho nơi LƯU kết quả (đầu vào ⛔ phải sổ); sổ rỗng ⇒ chip crit
    assert 'class="chip ok"' not in ve["html"] and 'class="chip warn"' in ve["html"] and 'class="chip crit"' in ve["html"], ve["html"]


@kn.can_node
@pytest.mark.parametrize("so_dong,mong", [
    (8387, ["sổ ITL hiện 8387 dòng", "HD2 ⛔ đọc sổ"]),
    (None, ["⛔ đọc được sổ ITL"]),
], ids=["so_co_dong", "so_khong_doc_duoc"])
def test_F03_nhan_kho_so_ITL_khac_0_va_None__khong_chip_xanh_khong_RONG__CHUOI_R1_02(hai_kho, so_dong, mong):
    """Ba trạng thái của sổ ITL đều NÓI (Đ3): 0 (bài trên) · N > 0 · ⛔ đọc được — ⛔ trạng thái nào tô xanh `ok`,
    ⛔ trạng thái nào lặng. Có dòng ⇒ ⛔ chip "RỖNG" nhưng vẫn nói HD2 ⛔ đọc sổ (nhãn ⛔ ám chỉ số tính TỪ sổ)."""
    with _may(hai_kho["co"]) as (m, tok):
        d = dict(_gates(m, tok)["data"])
    d["nguon_so"] = {**d["nguon_so"], "so_dong_itl": so_dong}
    ve = _ve(d)
    assert ve["nguon"] and all(chu in ve["nguon"] for chu in mong), (mong, ve["nguon"])
    assert "RỖNG" not in ve["nguon"] and 'class="chip ok"' not in ve["html"], ve["html"]


@kn.can_node
def test_F03_vm_nhanh_TEP_noi_so_dong_bang_repo(hai_kho):
    with _may(hai_kho["rong"]) as (m, tok):
        env = _gates(m, tok)
    assert env["data"]["nguon_so"]["loai"] == "tep"
    n = _ve(env["data"])["nguon"]
    assert n and "số đóng băng repo" in n and "chạy chuỗi (bước 12)" in n and "kho lần" not in n, n


@kn.can_node
def test_F03_vm_cua_CU_khong_nguon_thi_KHONG_ve_doan(hai_kho):
    with _may(hai_kho["co"]) as (m, tok):
        env = _gates(m, tok)
    d = dict(env["data"])
    d.pop("nguon_so")
    assert _ve(d)["nguon"] is None


def _chromium_nguon(url: str, w: int) -> dict:
    mjs = (
        "import pkg from %(pw)s; const { chromium } = pkg;\n"
        "const b = await chromium.launch({ executablePath: %(cr)s, args: ['--no-sandbox'], headless: true });\n"
        "const pg = await b.newPage({ viewport: { width: %(w)d, height: 820 }, deviceScaleFactor: 1 });\n"
        "await pg.goto(%(url)s);\n"
        "await pg.waitForSelector('#f03-nguon', { timeout: 15000 });\n"
        "const res = await pg.evaluate(() => { const n = document.getElementById('f03-nguon');\n"
        "  const rc = n.getBoundingClientRect();\n"
        "  return { iw: window.innerWidth, txt: n.textContent, r: rc.right, l: rc.left,\n"
        "           over: n.scrollWidth > n.clientWidth, gates: document.querySelectorAll('#than-f03 .gate').length }; });\n"
        "console.log(JSON.stringify(res));\nawait b.close();\n"
        % {"pw": json.dumps(PW), "cr": json.dumps(CHROME), "w": w, "url": json.dumps(url)})
    r = subprocess.run([NODE, "--input-type=module", "-e", mjs], capture_output=True, text=True, encoding="utf-8", timeout=90)
    assert r.returncode == 0, f"⛔ node/chromium NO:\n{r.stdout}\n{r.stderr}"
    return json.loads(r.stdout.strip().splitlines()[-1])


@can_browser
def test_F03_CHROMIUM_that_hien_nguon_kho_lan_khong_tran_390px(hai_kho):
    with _may(hai_kho["co"]) as (m, tok):
        url = "http://%s:%d/" % m.server_address
        env = _gates(m, tok)
        res = _chromium_nguon(url, 390)
    assert res["gates"] == len(env["data"]["cong"]) > 0
    txt = " ".join(res["txt"].split())
    assert f"kết quả lưu ở kho lần {MA_LAN} lúc {env['data']['nguon_so']['xong']}" in txt, txt
    assert "đầu vào của số: ảnh đóng băng + config kho" in txt and "sổ ITL RỖNG · 0 dòng" in txt, txt
    assert res["over"] is False and res["r"] <= res["iw"] and res["l"] >= 0, res
