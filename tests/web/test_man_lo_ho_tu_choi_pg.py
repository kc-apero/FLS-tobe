# -*- coding: utf-8 -*-
"""WO-431 (4A1 hoàn tất) — màn `man_lo.js`: CHỌN HỌ khi tải · ĐỔI HỌ · ĐỀ XUẤT LẠI · TỪ CHỐI bản ánh xạ — chạy THẬT (cửa THẬT + kho TEST 5434 +
hàm làn A THẬT, ⛔ giả; Chromium headless). Dữ liệu BỊA. Mỗi bài dùng tiêu đề cột RIÊNG (kho TEST chỉ-thêm giữ bản DA_DUYET của bài trước).

Canh: ô Họ theo từng tệp ở khối ① (mặc định "để máy đoán") · `ho_goi_y` chỉ có trong thân POST KHI người chọn · cột "Họ chủ chọn" ở khối ② ·
Đổi họ ⇒ `POST /lo/{id}/tep/{tep_id}/ho` · Từ chối bản này (hộp xác nhận) ⇒ `POST …/tu-choi` rồi tệp về KHUON_MOI · ⛔ gửi `actor`."""
from __future__ import annotations

import csv
import io
import json
import os
import shutil
import subprocess
import uuid

import psycopg
import pytest

from fls.db.kho import dsn_test
from fls.nap_csv import de_xuat_anh_xa as dx
from fls.repo import lo_repo as L
from tests.web.test_man_lo_pg import _may

pytestmark = pytest.mark.pg

NODE = shutil.which("node")
can_node = pytest.mark.skipif(NODE is None, reason="⛔ máy ⛔ có `node` — cổng BỎ QUA, ⛔ đạt")
TD = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num"]


def _tep() -> str:
    nhan = f"Ghi chu {uuid.uuid4().hex[:10]}"
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([TD + [nhan],
        ["09/01/2026", "giả A", "VND", "1,000", "", "FAKE-1", "R | SYNA_alpha", "1", ""],
        ["09/02/2026", "giả B", "VND", "", "500", "FAKE-2", "R | SYNA_beta", "2", ""]])
    return b.getvalue()


def _luu_ban_duyet(nd: str) -> str:
    ban = dx.de_xuat(nd.encode("utf-8"), "x.csv", "202609", None, ho="bank")
    ban["trang_thai"] = "DA_DUYET"
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        L.luu_ban_anh_xa(c, ban, actor="job-gia")
    return ban["van_tay_khuon"]


_DAU = r"""
const { chromium } = require('playwright');
(async () => {
  const goc = process.env.GOC;
  const b = await chromium.launch();
  const p = await (await b.newContext()).newPage();
  await p.setViewportSize({ width: 1280, height: 900 });
  const post = [];
  p.on('request', r => { if (r.method() !== 'GET') post.push({ pt: r.method(), u: r.url().replace(goc, '').split('/api/fls/v1')[1], than: r.postData() }); });
  const loi_trang = [];
  p.on('pageerror', e => loi_trang.push(String(e)));
  await p.goto(goc + '/');
  await p.click('button[data-s="man-lo"]');
  await p.waitForSelector('.lo-ky');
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

KB_HO = r"""
  await p.fill('.lo-ky', '202609');
  await p.setInputFiles('.lo-tep-chon', [tep('a.csv', process.env.TEP_A), tep('b.csv', process.env.TEP_B)]);
  kq.o_ho = await p.$$eval('.lo-ho-chon .lo-ho', es => es.map(e => ({ ten: e.dataset.ten, gia_tri: e.value, so_chon: e.options.length, nhan: e.getAttribute('aria-label') })));
  await p.selectOption('.lo-ho[data-ten="a.csv"]', 'bank');
  await p.click('button.lo-tai');
  await p.waitForSelector('[data-khoi="nhan-dien"] tr[data-tep]');
  await p.waitForFunction(() => document.querySelectorAll('[data-khoi="nhan-dien"] tr[data-tep]').length === 2);
  kq.cot_nhan_dien = await text('[data-khoi="nhan-dien"] thead th');
  kq.ho_chu_chon = await p.$$eval('[data-khoi="nhan-dien"] tbody tr', es => es.map(e => e.children[2].textContent.trim()));
  kq.ten_tep = await p.$$eval('[data-khoi="nhan-dien"] tbody tr', es => es.map(e => e.children[0].textContent.trim()));
  // Đổi họ của a.csv sang cash
  await p.selectOption('[data-khoi="nhan-dien"] tbody tr:nth-child(1) .lo-doi-ho-chon', 'cash');
  await p.click('[data-khoi="nhan-dien"] tbody tr:nth-child(1) button.lo-doi-ho');
  await p.waitForFunction(() => { const r = document.querySelectorAll('[data-khoi="nhan-dien"] tbody tr')[0]; return !!r && r.children[2].textContent.includes('111'); });
  kq.ho_sau_doi = await p.$$eval('[data-khoi="nhan-dien"] tbody tr', es => es.map(e => e.children[2].textContent.trim()));
  // Đổi về "để máy đoán"
  await p.selectOption('[data-khoi="nhan-dien"] tbody tr:nth-child(1) .lo-doi-ho-chon', '');
  await p.click('[data-khoi="nhan-dien"] tbody tr:nth-child(1) button.lo-doi-ho');
  await p.waitForFunction(() => { const r = document.querySelectorAll('[data-khoi="nhan-dien"] tbody tr')[0]; return !!r && r.children[2].textContent.includes('để máy đoán'); });
  kq.dem_post_truoc_tai_lai = post.length;
"""

KB_TU_CHOI = r"""
  await p.fill('.lo-ky', '202609');
  await p.setInputFiles('.lo-tep-chon', [tep('a.csv', process.env.TEP_A)]);
  await p.selectOption('.lo-ho[data-ten="a.csv"]', 'bank');            // R1-01: bank ≡ cash ⇒ bản đã duyệt CHỈ áp cho tệp có họ xác định
  await p.click('button.lo-tai');
  await p.waitForSelector('[data-khoi="nhan-dien"] tr[data-ket="DA_DUYET"]');
  kq.truoc = await p.$$eval('[data-khoi="nhan-dien"] tr[data-tep]', es => es.map(e => e.dataset.ket));
  kq.nut = await p.$$eval('.lo-anh-xa button.lo-tu-choi', es => es.length);
  kq.de_xuat_lai_tat = await p.$eval('[data-khoi="nhan-dien"] button.lo-de-xuat-lai', e => e.disabled);
  await p.click('.lo-anh-xa button.lo-tu-choi');
  await p.waitForSelector('#dlg-b');
  kq.hop = (await text('#dlg-t'))[0] + ' | ' + (await text('#dlg-b'))[0];
  // bấm "Thôi" ⇒ ⛔ POST
  await p.click('#dlg-f button:not(.pri)');
  await p.waitForTimeout(250);
  kq.post_sau_thoi = post.filter(x => x.u.includes('tu-choi')).length;
  await p.click('.lo-anh-xa button.lo-tu-choi');
  await p.waitForSelector('#dlg-b');
  await p.click('#dlg-f button.pri');
  await p.waitForSelector('[data-khoi="nhan-dien"] tr[data-ket="KHUON_MOI"]');
  kq.sau = await p.$$eval('[data-khoi="nhan-dien"] tr[data-tep]', es => es.map(e => e.dataset.ket));
  kq.de_xuat_lai_mo = await p.$eval('[data-khoi="nhan-dien"] button.lo-de-xuat-lai', e => !e.disabled);
  kq.trang_thai_ban = (await text('.lo-anh-xa'))[0];
  kq.nut_tu_choi_sau = await p.$$eval('.lo-anh-xa button.lo-tu-choi', es => es.length);
"""


def _chay(kb: str, cong: int, env_them: dict) -> dict:
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    env = dict(os.environ, NODE_PATH=npm, GOC=f"http://127.0.0.1:{cong}", **env_them)
    r = subprocess.run([NODE, "-e", _DAU + kb + _CUOI], capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)
    assert r.returncode == 0, f"⛔ playwright NỔ:\n{r.stdout}\n{r.stderr}"
    return json.loads(r.stdout.strip().splitlines()[-1])


@can_node
def test_chon_ho_khi_tai_doi_ho_va_cot_ho_chu_chon():
    env = {"TEP_A": _tep(), "TEP_B": _tep()}
    with _may() as (m, _):
        kq = _chay(KB_HO, m.server_address[1], env)
    assert kq["loi_trang"] == [], kq["loi_trang"]
    assert [x["ten"] for x in kq["o_ho"]] == ["a.csv", "b.csv"] and all(x["gia_tri"] == "" and x["so_chon"] == 8 for x in kq["o_ho"]), kq["o_ho"]   # 1 "để máy đoán" + 7 họ
    tai = [x for x in kq["post"] if x["u"].endswith("/tep")]
    assert len(tai) == 2
    than_a = next(json.loads(x["than"]) for x in tai if json.loads(x["than"])["ten"] == "a.csv")
    than_b = next(json.loads(x["than"]) for x in tai if json.loads(x["than"])["ten"] == "b.csv")
    assert than_a["ho_goi_y"] == "bank" and "ho_goi_y" not in than_b                       # CHỈ gửi khi người chọn; vắng = để máy đoán
    assert kq["cot_nhan_dien"][:3] == ["Tệp", "Họ máy thấy", "Họ chủ chọn"], kq["cot_nhan_dien"]
    assert dict(zip(kq["ten_tep"], kq["ho_chu_chon"])) == {"a.csv": "Sao kê ngân hàng (sổ 112)", "b.csv": "để máy đoán"}
    doi = [x for x in kq["post"] if x["u"].endswith("/ho")]
    assert [json.loads(x["than"]) for x in doi] == [{"ho_goi_y": "cash"}, {"ho_goi_y": None}], doi      # đổi sang cash, rồi về "để máy đoán" (null)
    assert kq["ho_sau_doi"][0].startswith("Sổ quỹ tiền mặt") and "để máy đoán" in kq["ho_sau_doi"][1]
    assert all('"actor"' not in (x["than"] or "") for x in kq["post"])                         # ⛔ gửi actor


@can_node
def test_tu_choi_ban_da_duyet_qua_hop_xac_nhan_tep_ve_khuon_moi_va_thoi_khong_gui_gi():
    nd = _tep()
    _luu_ban_duyet(nd)
    with _may() as (m, _):
        kq = _chay(KB_TU_CHOI, m.server_address[1], {"TEP_A": nd})
    assert kq["loi_trang"] == [] and kq["truoc"] == ["DA_DUYET"] and kq["nut"] == 1, kq
    assert kq["de_xuat_lai_tat"] is True                                                       # khuôn đã duyệt ⇒ phải từ chối bản trước
    assert "Từ chối bản ánh xạ này?" in kq["hop"] and "khuôn mới" in kq["hop"] and "chỉ thêm" in kq["hop"], kq["hop"]
    assert kq["post_sau_thoi"] == 0                                                            # "Thôi" ⇒ ⛔ POST
    tc = [x for x in kq["post"] if x["u"].endswith("/tu-choi")]
    assert len(tc) == 1 and json.loads(tc[0]["than"] or "{}") == {"ho": "bank"} and "actor" not in (tc[0]["than"] or "")
    assert kq["sau"] == ["KHUON_MOI"] and kq["de_xuat_lai_mo"] is True
    assert "TU_CHOI" in kq["trang_thai_ban"] and kq["nut_tu_choi_sau"] == 0                    # bản mới nhất là TU_CHOI ⇒ ⛔ từ chối lần hai
