# -*- coding: utf-8 -*-
"""AC-C4 (`WO-423`) — màn `man_lo.js` chạy THẬT: máy chủ thử (`cua.dung_may`, kho TEST, cửa GHI mở) phục vụ chính `index.html` +
`man_lo.js`; Chromium headless (Playwright của node) bấm như người.

⭐ Luồng đủ: tải 2 tệp GIẢ ⇒ thấy nhận diện ⇒ đề xuất ⇒ duyệt (nút KHOÁ khi đối chiếu ĐỎ) ⇒ chạy (Job GIẢ, bất đồng bộ) ⇒ tiến độ tự
làm mới ⇒ thấy liên kết tải ⇒ tải về ĐÚNG byte. Hàm làn A + Job làn D là bản GIẢ ĐÚNG CHỮ KÝ (`tests/nap_csv_gia.py`).
⛔ Màn ⛔ gửi `actor` (quét mọi thân POST). Luật ký hiệu của `man_lo.js` được canh ở `test_luat_ky_hieu_man_hinh.py`.
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import threading
import time

import psycopg
import pytest

from fls.api import cua, the, xu_ly
from fls.db.kho import dsn_test, noi_chi_doc
from fls.nap_csv import khuon_anh_xa as K
from fls.repo import lo_repo as L
from fls.web.phuc_vu import THU_MUC, lam_nguoi_phuc_vu
from tests.nap_csv_gia import _van_tay, gia_chuan_hoa, gia_doi_chieu, gia_nhan
from tests.web.than_sinh import than_sinh

pytestmark = pytest.mark.pg

KHOA = "khoa-thu-man-lo-wo423-dai-hon-ba-muoi-hai-ky-tu-oke"
NGUOI = "ke.toan.lo.web@vi-du.invalid"
NODE = shutil.which("node")
can_node = pytest.mark.skipif(NODE is None, reason="⛔ máy ⛔ có `node` — cổng BỎ QUA, ⛔ đạt")


class JobGiaGhiKho:
    """Job GIẢ: GHI VÀO KHO đúng như Job thật sẽ làm (qua `lo_repo`), để màn thấy kết quả THẬT."""

    def __init__(self):
        self.goi: list[tuple[int, str]] = []

    def _ghi(self):
        return psycopg.connect(dsn_test(), autocommit=True)

    def __call__(self, lo_id: int, buoc: str):
        self.goi.append((lo_id, buoc))
        if buoc == "de_xuat":
            with self._ghi() as c:
                vts = []
                for g in L.tep_goc_cua_lo(c, lo_id):
                    n = gia_nhan(g["noi_dung"], g["ten"], L.ban_da_duyet(c))
                    if n["ket"] != "KHUON_MOI":
                        continue
                    do = b"EP_DO" in g["noi_dung"]
                    cb = b"CANH_BAO" in g["noi_dung"]
                    ban = {"phien_ban_luoc_do": 2, "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": n["van_tay_khuon"],
                           "ten_cot_goc": n["ten_cot_goc"],
                           "cot": [{"ri": "Ngày chứng từ", "phep": "NGAY", "goc": n["ten_cot_goc"][0], "thu_tu": "DM"},
                                   {"ri": "Diễn giải", "phep": "CHON", "goc": n["ten_cot_goc"][-1]}],
                           "quy_tac_dau": "SD-1", "cot_no": n["ten_cot_goc"][1], "cot_co": n["ten_cot_goc"][2],
                           "cot_tien_co_dau": None, "bo": [],
                           "dang_so_tien": {n["ten_cot_goc"][1]: "US", n["ten_cot_goc"][2]: "US"},
                           "ly_do": {"Ngày chứng từ": "tên cột gốc nói rõ là ngày", **({"EP_DO": "giả lập ĐỎ"} if do else {}),
                                  **({"CANH_BAO": "giả lập số mơ hồ"} if cb else {})},
                           "do_tin": {"Ngày chứng từ": 0.9}, "nguon_de_xuat": "gia", "trang_thai": "DE_XUAT"}
                    L.luu_ban_anh_xa(c, ban, actor="job-gia")
                    vts.append(n["van_tay_khuon"])
                L.them_su_kien(c, lo_id, "DE_XUAT_XONG", {"van_tay_s": vts}, actor="job-gia")
            return f"gia-de-xuat-{lo_id}"

        def sau():                                         # BẤT ĐỒNG BỘ: màn phải tự làm mới mới thấy
            time.sleep(0.6)
            with self._ghi() as c:
                L.them_su_kien(c, lo_id, "CHAY", {}, actor="job-gia")
                for ten, nd in (("ITL_ADJUST_202609.csv", "a,b\n1,2\n".encode("utf-8")),
                                ("ITL_ADJUST_202609_NGUON.csv", b"nguon\n1\n"),
                                ("CCR_202609.csv", "ccr,ngày\n1,01/09\n".encode("utf-8")),
                                ("BAO_CAO_202609.md", "# Báo cáo\n".encode("utf-8"))):
                    L.them_tep(c, lo_id, "ra", ten, nd + os.urandom(4).hex().encode(), actor="job-gia")
                L.them_su_kien(c, lo_id, "XONG", {}, actor="job-gia")
        threading.Thread(target=sau, daemon=True).start()
        return f"gia-chay-{lo_id}"


@contextlib.contextmanager
def _may():
    cu = os.environ.get(the.BIEN_KHOA)
    os.environ[the.BIEN_KHOA] = KHOA

    @contextlib.contextmanager
    def mo_doc():
        c = noi_chi_doc(dsn_test())
        try:
            yield c
        finally:
            c.close()

    @contextlib.contextmanager
    def mo_ghi():
        c = psycopg.connect(dsn_test(), autocommit=True)
        try:
            yield c
        finally:
            c.close()

    job = JobGiaGhiKho()
    tok = the.dong_the({"sub": NGUOI, "exp": int(time.time()) + 900, "vai": ["ke_toan"]}, KHOA.encode())
    m = cua.dung_may(mo_doc, cong=0, mo_ghi=mo_ghi, goi_job=job, phuc_vu_tep=lam_nguoi_phuc_vu(
        {"the": tok, "actor": NGUOI, "cho_ghi": True}, than_sinh=than_sinh()))
    threading.Thread(target=m.serve_forever, daemon=True).start()
    try:
        yield m, job
    finally:
        m.shutdown()
        m.server_close()
        if cu is None:
            os.environ.pop(the.BIEN_KHOA, None)
        else:
            os.environ[the.BIEN_KHOA] = cu


@pytest.fixture(autouse=True)
def _tiem(monkeypatch):
    monkeypatch.setitem(xu_ly.NAP_CSV, "nhan", gia_nhan)
    monkeypatch.setitem(xu_ly.NAP_CSV, "chuan_hoa", gia_chuan_hoa)
    monkeypatch.setitem(xu_ly.NAP_CSV, "doi_chieu", gia_doi_chieu)


_DAU = r"""
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const goc = process.env.GOC, anh = process.env.ANH_DIR || '';
  const b = await chromium.launch();
  const ctx = await b.newContext({ acceptDownloads: true });
  const p = await ctx.newPage();
  await p.setViewportSize({ width: 1180, height: 900 });
  const post = [];
  p.on('request', r => { if (r.method() === 'POST') post.push({ u: r.url().replace(goc, ''), than: r.postData() }); });
  const loi_trang = [];
  p.on('pageerror', e => loi_trang.push(String(e)));
  await p.goto(goc + '/');
  await p.click('button[data-s="man-lo"]');
  await p.waitForSelector('.lo-ky');
  await p.evaluate(() => { window.__lam_moi_mac_dinh = LO.cau_hinh.lam_moi_ms; LO.cau_hinh.lam_moi_ms = 150; });
  const chup = async ten => { if (anh) await p.screenshot({ path: anh + '/' + ten + '.png', fullPage: true }); };
  const tep = (ten, nd) => ({ name: ten, mimeType: 'text/csv', buffer: Buffer.from(nd, 'utf-8') });
  const text = sel => p.$$eval(sel, es => es.map(e => e.textContent.replace(/\s+/g, ' ').trim()));
  let kq = {};
"""
_CUOI = r"""
  kq.post = post;
  kq.loi_trang = loi_trang;
  console.log(JSON.stringify(kq));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
"""

KB_LUONG = r"""
  const A = process.env.TEP_A, B = process.env.TEP_B, C = process.env.TEP_C;
  await p.fill('.lo-ky', '202609');
  await p.setInputFiles('.lo-tep-chon', [tep('sao_ke_a.csv', A), tep('sao_ke_b.csv', B), tep('ri.csv', C)]);
  kq.sau_chon = (await text('.lo-kq-tai'))[0];
  await p.click('button.lo-tai');
  await p.waitForSelector('[data-khoi="nhan-dien"] tr[data-tep]');
  await p.waitForFunction(() => document.querySelectorAll('[data-khoi="nhan-dien"] tr[data-tep]').length === 3);
  kq.tai = await text('.lo-dong-tai');
  kq.nhan = await p.$$eval('[data-khoi="nhan-dien"] tr[data-tep]', es => es.map(e => ({ ket: e.dataset.ket, txt: e.textContent.replace(/\s+/g, ' ').trim() })));
  kq.chay_truoc = await p.$eval('button.lo-chay', e => e.disabled);
  kq.chay_ly_do = (await text('[data-khoi="chay"] .note'))[0];
  kq.them_vao_lo = await p.$eval('button.lo-tai-them', e => e.disabled);
  kq.dau_lo = (await text('[data-khoi="dau-lo"]'))[0];
  kq.anh_xa_truoc = (await text('[data-khoi="anh-xa"]'))[0];
  await chup('lo_1_nhan_dien');
  await p.click('button.lo-de-xuat');
  await p.waitForSelector('.lo-anh-xa button.lo-duyet');
  await p.waitForFunction(() => document.querySelectorAll('.lo-anh-xa button.lo-duyet').length === 2);
  kq.duyet = await p.$$eval('.lo-anh-xa', es => es.map(e => ({ tat: e.querySelector('button.lo-duyet').disabled,
      txt: e.textContent.replace(/\s+/g, ' ').trim(), qt: (e.querySelector('[data-khoi="quy-tac-dau"]') || {}).textContent })));
  await chup('lo_2_duyet_anh_xa');
  for (let i = 1; i <= 2; i++) {
    await p.click('.lo-anh-xa button.lo-duyet:not([disabled])');
    await p.waitForFunction(n => document.querySelectorAll('[data-khoi="nhan-dien"] tr[data-ket="DA_DUYET"]').length >= n, i);
  }
  kq.nhan_sau = await p.$$eval('[data-khoi="nhan-dien"] tr[data-tep]', es => es.map(e => e.dataset.ket));
  kq.chay_sau = await p.$eval('button.lo-chay', e => e.disabled);
  await p.click('button.lo-chay');
  await p.waitForSelector('[data-khoi="tien-do"][data-trang-thai="CHO_CHAY"], [data-khoi="tien-do"][data-trang-thai="CHAY"], [data-khoi="tien-do"][data-trang-thai="XONG"]');
  await p.waitForSelector('a.lo-tai-ve', { timeout: 8000 });
  kq.tien_do = await p.$eval('[data-khoi="tien-do"]', e => ({ tt: e.dataset.trangThai, txt: e.textContent.replace(/\s+/g, ' ').trim() }));
  kq.lien_ket = await text('a.lo-tai-ve');
  await chup('lo_3_dau_ra');
  const [dl] = await Promise.all([p.waitForEvent('download'), p.click('a.lo-tai-ve')]);
  kq.tai_ve = { ten: dl.suggestedFilename(), noi_dung: fs.readFileSync(await dl.path(), 'utf-8') };
  kq.mac_dinh_lam_moi = await p.evaluate(() => window.__lam_moi_mac_dinh);
"""

KB_QUA_HAN = r"""
  await p.evaluate(id => { LO.cau_hinh.lam_moi_ms = 120; return LO.mo(Number(id)); }, process.env.LO_ID);
  await p.waitForSelector('[data-khoi="tien-do"]');
  await p.waitForSelector('[data-khoi="qua-han"]');
  kq.qua_han = (await text('[data-khoi="qua-han"]'))[0];
  kq.chay_tat = await p.$eval('button.lo-chay', e => e.disabled);
  const so_nhe = () => post.length;           // POST đếm; GET nhẹ đếm riêng bên dưới
  const dem = { n: 0 };
  p.on('request', r => { if (r.url().includes('nhe=1')) dem.n++; });
  await p.waitForTimeout(900);
  kq.get_nhe_sau_qua_han = dem.n;              // quá hạn ⇒ DỪNG tự làm mới: 0 yêu cầu `?nhe=1` trong 900 ms (≈ 7 nhịp 120 ms)
  kq.tu_lam_moi_ghi = (await text('[data-khoi="tien-do"]'))[0];
"""

KB_DO = r"""
  await p.fill('.lo-ky', '202609');
  await p.setInputFiles('.lo-tep-chon', [tep('do.csv', process.env.TEP_DO)]);
  await p.click('button.lo-tai');
  await p.waitForSelector('[data-khoi="nhan-dien"] tr[data-tep]');
  await p.click('button.lo-de-xuat');
  await p.waitForSelector('.lo-anh-xa button.lo-duyet');
  kq.duyet_tat = await p.$eval('.lo-anh-xa button.lo-duyet', e => ({ tat: e.disabled, tieu_de: e.title }));
  kq.luat_do = (await text('[data-khoi="luat-do"]'))[0];
  kq.chay_tat = await p.$eval('button.lo-chay', e => e.disabled);
  await chup('lo_4_doi_chieu_do');
  // ép bấm một nút đang khoá: ⛔ có POST /duyet
  await p.$eval('.lo-anh-xa button.lo-duyet', e => e.click());
  await p.waitForTimeout(300);
"""

KB_LOI = r"""
  await p.fill('.lo-ky', '2026-09');
  await p.setInputFiles('.lo-tep-chon', [tep('x.csv', process.env.TEP_A)]);
  await p.click('button.lo-tai');
  kq.ky_sai = (await text('.lo-kq-tai'))[0];
  await p.fill('.lo-ky', '202609');
  await p.setInputFiles('.lo-tep-chon', []);
  await p.click('button.lo-tai');
  kq.khong_tep = (await text('.lo-kq-tai'))[0];
  // tải cùng một tệp hai lần vào MỘT lô ⇒ chữ tiếng Việt, ⛔ mã thô
  await p.setInputFiles('.lo-tep-chon', [tep('x.csv', process.env.TEP_A)]);
  await p.click('button.lo-tai');
  await p.waitForSelector('[data-khoi="nhan-dien"] tr[data-tep]');
  await p.setInputFiles('.lo-tep-chon', [tep('x2.csv', process.env.TEP_A)]);
  await p.click('button.lo-tai-them');
  await p.waitForSelector('.lo-dong-tai [data-loi]');
  kq.trung = (await text('.lo-kq-tai'))[0];
"""


def _chay(kb: str, cong: int, env_them: dict, anh_dir: str = "") -> dict:
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    env = dict(os.environ, NODE_PATH=npm, GOC=f"http://127.0.0.1:{cong}", ANH_DIR=anh_dir, **env_them)
    r = subprocess.run([NODE, "-e", _DAU + kb + _CUOI], capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)
    assert r.returncode == 0, f"⛔ playwright NỔ:\n{r.stdout}\n{r.stderr}"
    return json.loads(r.stdout.strip().splitlines()[-1])


def _tep_moi() -> dict:
    u = os.urandom(5).hex()
    return {"TEP_A": f"NgayA{u},NoA,CoA,Dien giai\n01/09,1,0,x\n", "TEP_B": f"NgayB{u},NoB,CoB,Dien giai CANH_BAO\n01/09,0,2,y\n",
            "TEP_C": f"RI{u},tieu,de\n1,2,3\n", "TEP_DO": f"NgayD{u},NoD,CoD,EP_DO\n01/09,1,0,z\n"}


@can_node
def test_AC_C4_tai_hai_tep_gia_thay_nhan_dien_duyet_chay_job_gia_roi_thay_lien_ket_tai():
    env = _tep_moi()
    with _may() as (m, job):
        kq = _chay(KB_LUONG, m.server_address[1], env, os.environ.get("LO_ANH_DIR", ""))
    # ① tải: 3 tệp chọn ⇒ 3 dòng "Đã nhận"
    assert "3 tệp đã chọn" in kq["sau_chon"], kq["sau_chon"]
    assert len(kq["tai"]) == 3 and all("Đã nhận" in t for t in kq["tai"]), kq["tai"]
    # ② nhận diện: 2 khuôn mới + 1 RI khớp; Chạy KHOÁ và nói vì sao (mẫu số 3 ≠ 0 — Đ3)
    assert sorted(x["ket"] for x in kq["nhan"]) == ["KHUON_MOI", "KHUON_MOI", "RI_KHOP"], kq["nhan"]
    assert any("Khuôn mới" in x["txt"] and "R-ANHXA-02" in x["txt"] for x in kq["nhan"]), kq["nhan"]
    assert kq["chay_truoc"] is True and "Duyệt ánh xạ" in kq["chay_ly_do"], kq["chay_ly_do"]
    assert kq["them_vao_lo"] is False                                            # đã có lô đang mở
    assert kq["dau_lo"].startswith("Lô ") and "kỳ 202609" in kq["dau_lo"] and NGUOI in kq["dau_lo"]
    assert "Chưa có bản đề xuất" in kq["anh_xa_truoc"], kq["anh_xa_truoc"]
    # ③ duyệt: hai khối, đối chiếu XANH ⇒ nút MỞ; quy tắc dấu hiện BẰNG CHỮ
    assert len(kq["duyet"]) == 2 and all(x["tat"] is False for x in kq["duyet"]), kq["duyet"]
    assert all("Đối chiếu XANH" in x["txt"] and "Giữ nguyên" in x["qt"] for x in kq["duyet"]), kq["duyet"]
    # R1-01: cảnh báo số mơ hồ hiện TRÊN nút Duyệt cho khuôn có cảnh báo (b), ⛔ cho khuôn không có (a); ⛔ khoá nút
    assert sum("Ô số mơ hồ" in x["txt"] and "đang được coi là nghìn" in x["txt"] for x in kq["duyet"]) == 1, kq["duyet"]
    assert all(x["tat"] is False for x in kq["duyet"])
    assert all("Từ tệp gốc" in x["txt"] and "Sau chuẩn hoá" in x["txt"] for x in kq["duyet"])   # Σ gốc ↔ chuẩn hoá
    # sigma PHẲNG của hàm làn A thật `{no_mong, no_ri, co_mong, co_ri}` ⇒ ghép thành hai HÀNG `no` · `co` (⛔ bốn hàng lẻ)
    assert all(re.search(r"no\s*10\.00\s*10\.00", x["txt"]) and re.search(r"co\s*7\.50\s*7\.50", x["txt"])
               and "no_mong" not in x["txt"] for x in kq["duyet"]), kq["duyet"]
    # ④ sau duyệt: cả 3 tệp nhận được ⇒ Chạy MỞ
    assert sorted(kq["nhan_sau"]) == ["DA_DUYET", "DA_DUYET", "RI_KHOP"], kq["nhan_sau"]
    assert kq["chay_sau"] is False
    # ⑤ tiến độ (Job giả chạy bất đồng bộ ⇒ màn tự làm mới) · ⑥ liên kết tải
    assert kq["tien_do"]["tt"] == "XONG" or "Xong" in kq["tien_do"]["txt"], kq["tien_do"]
    assert [t.split(" ")[1].split("_")[0] for t in kq["lien_ket"]] == ["ITL", "ITL", "CCR", "BAO"], kq["lien_ket"]
    assert kq["tai_ve"]["ten"] == "ITL_ADJUST_202609.csv" and kq["tai_ve"]["noi_dung"].startswith("a,b\n1,2\n")
    assert kq["mac_dinh_lam_moi"] == 5000                                         # mặc định 5 giây (WO-423 §4 ⑤)
    # Job được gọi ĐÚNG hai bước, đúng thứ tự
    assert [b for _, b in job.goi] == ["de_xuat", "chay"]
    # ⛔ gửi `actor`; thân POST chỉ gồm {ky} · {ten, noi_dung_b64} · {ban} · {}
    assert kq["post"] and all('"actor"' not in (x["than"] or "") for x in kq["post"]), kq["post"]
    duong = [x["u"].split("/api/fls/v1")[1] for x in kq["post"]]
    assert sum(1 for d in duong if d.endswith("/duyet")) == 2 and kq["loi_trang"] == [], (duong, kq["loi_trang"])


@can_node
def test_AC_C4_duyet_KHOA_khi_doi_chieu_DO_hien_luat_chu_va_khong_POST_duyet():
    env = _tep_moi()
    with _may() as (m, job):
        kq = _chay(KB_DO, m.server_address[1], env, os.environ.get("LO_ANH_DIR", ""))
    assert kq["duyet_tat"]["tat"] is True and "ĐỎ" in kq["duyet_tat"]["tieu_de"], kq["duyet_tat"]
    assert "R-ANHXA-05" in kq["luat_do"] and "Tổng Nợ" in kq["luat_do"], kq["luat_do"]      # luật ĐỎ bằng CHỮ, ⛔ mã trần
    assert kq["chay_tat"] is True
    assert not any(x["u"].endswith("/duyet") for x in kq["post"]), kq["post"]               # nút khoá ⇒ ⛔ POST
    assert kq["loi_trang"] == []


@can_node
def test_AC_C4_loi_hien_chu_tieng_viet_ky_sai_khong_tep_va_tep_trung():
    env = _tep_moi()
    with _may() as (m, _):
        kq = _chay(KB_LOI, m.server_address[1], env)
    assert "6 chữ số" in kq["ky_sai"] and "Chưa chọn tệp" in kq["khong_tep"], kq
    assert "Đã có trong lô" in kq["trung"] and "đã nằm trong lô rồi" in kq["trung"], kq["trung"]
    assert "FLS-LO-TEP-TRUNG" not in kq["trung"].split("đã nằm trong lô rồi")[0].split("Đã có trong lô")[1][:40], kq["trung"]
    assert not any('"actor"' in (x["than"] or "") for x in kq["post"])


def test_moi_ma_luat_cua_hop_dong_co_cau_chu_trong_man_lo():
    js = open(os.path.join(THU_MUC, "man_lo.js"), encoding="utf-8").read()
    assert len(K.LUAT) == 9
    thieu = [m for m in K.LUAT if f"'{m}'" not in js]
    assert thieu == [], f"⛔ mã luật ⛔ có câu tiếng Việt trong man_lo.js: {thieu}"


def test_quy_tac_dau_cua_man_khop_hop_dong():
    js = open(os.path.join(THU_MUC, "man_lo.js"), encoding="utf-8").read()
    assert [q for q in K.QUY_TAC_DAU if f"'{q}'" not in js] == []


def test_man_lo_noi_vao_vo_va_duoc_phuc_vu():
    html = open(os.path.join(THU_MUC, "index.html"), encoding="utf-8").read()
    assert 'data-s="man-lo"' in html and 'id="man-lo"' in html and 'id="than-lo"' in html
    assert '<script src="/man_lo.js"></script>' in html
    ud = open(os.path.join(THU_MUC, "ung_dung.js"), encoding="utf-8").read()
    assert "'man-lo'" in ud and "LO.ve" in ud


def _bo_chu_thich(js: str) -> str:
    import re
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", js, flags=re.S)


def test_man_lo_khong_hex_go_tay():
    import re
    ma = _bo_chu_thich(open(os.path.join(THU_MUC, "man_lo.js"), encoding="utf-8").read())
    assert re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", ma) == [], "màn ⛔ gõ tay mã màu — dùng lớp chip/note"


def test_man_lo_chi_doc_actor_de_HIEN_ten_nguoi_khong_bao_gio_gui_no():
    """`actor` xuất hiện trong mã màn CHỈ ở dạng ĐỌC (`d.actor`, `l.actor`, `s.actor`) — ⛔ một khoá `actor:` trong thân gửi đi."""
    import re
    ma = _bo_chu_thich(open(os.path.join(THU_MUC, "man_lo.js"), encoding="utf-8").read())
    assert re.findall(r"""['"]?actor['"]?\s*:""", ma) == []
    assert sorted(set(re.findall(r"\b(\w+)\.actor\b", ma))) == ["d", "l", "s"]


@can_node
def test_R1_04_lo_ket_qua_han_hien_qua_han_bam_lai_nut_chay_mo_va_DUNG_tu_lam_moi(monkeypatch):
    import datetime as dt
    env = _tep_moi()
    with _may() as (m, job):
        with psycopg.connect(dsn_test(), autocommit=True) as c:
            lo = L.tao_lo(c, "202609", actor="k")
            L.them_tep(c, lo, "goc", "ri.csv", env["TEP_C"].encode(), actor="k")
            L.them_su_kien(c, lo, "CHO_CHAY", {"buoc": "chay"}, actor="k")
        monkeypatch.setattr(xu_ly, "_bay_gio", lambda: dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=45))
        kq = _chay(KB_QUA_HAN, m.server_address[1], {**env, "LO_ID": str(lo)})
    assert "Quá hạn" in kq["qua_han"] and "bấm lại" in kq["qua_han"] and "45" in kq["qua_han"], kq["qua_han"]
    assert kq["chay_tat"] is False                                                   # cho bấm lại ⇒ cửa ghi LOI QUA_HAN rồi kích
    assert kq["get_nhe_sau_qua_han"] == 0, kq["get_nhe_sau_qua_han"]
    assert "tự làm mới" not in kq["tu_lam_moi_ghi"]
    assert kq["loi_trang"] == []
