# -*- coding: utf-8 -*-
"""4A1 · A1-13 — màn `man_giao_dich.js` chạy THẬT: cửa THẬT (`cua.dung_may`, kho TEST 5434, hàm làn A THẬT — ⛔ giả) phục vụ chính `index.html` +
`man_giao_dich.js`; Chromium headless (Playwright của node) bấm như người.

Dữ liệu BỊA (`SYN…` · `FAKE-…`). Trạng thái lô dựng bằng `lo_repo` (chỉ-thêm), ⛔ bằng đường tắt khác.
⭐ Canh: 11 cột cố định · tiêu đề cố định · lọc/sắp từng cột (sắp số bằng CHUỖI) · ô tìm · số kiểu kế toán · phím ←→↑↓ + Enter · nạp thêm khi cuộn ·
chip lọc nhanh · chỉ đọc (0 yêu cầu POST) · lô rỗng nói thẳng."""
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
KY = "202609"
TD = ["Transaction date", "Description", "Currency", "Debit", "Credit", "Reference number", "Source", "Num"]


def _tep(dong: list[list[str]]) -> bytes:
    nhan = f"Ghi chu {uuid.uuid4().hex[:10]}"
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([TD + [nhan], *[d + [""] for d in dong]])
    return b.getvalue().encode("utf-8")


DONG = [["09/01/2026", "giả A", "VND", "1,000", "", "FT26244AAA111", "R | SYNA_alpha", "1"],
        ["09/02/2026", "giả B", "VND", "", "2,500.50", "FAKE-2", "R | SYNA_beta", "2"],
        ["09/03/2026", "giả C", "USD", "30.25", "", "FAKE-3", "Sheet lạ", "3"],
        ["09/04/2026", "giả D", "VND", "250,000", "", "FAKE-4", "R | SYNA_alpha", "4"],
        ["09/05/2026", "giả E", "VND", "-75", "", "FAKE-5", "R | SYNA_alpha", "5"]]


def _dung_lo(dong: list[list[str]], ten: str = "sao-ke-gia.csv", duyet: bool = True) -> int:
    nd = _tep(dong)
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        if duyet:
            ban = dx.de_xuat(nd, "x.csv", KY, None, ho="bank")
            ban["trang_thai"] = "DA_DUYET"
            L.luu_ban_anh_xa(c, ban, actor="job-gia")
        lo = L.tao_lo(c, KY, actor="job-gia")
        L.them_tep(c, lo, "goc", ten, nd, actor="job-gia", ho_goi_y="bank" if duyet else None)    # R1-01: bank ≡ cash ⇒ họ do NGƯỜI chọn
    return lo


_DAU = r"""
const { chromium } = require('playwright');
(async () => {
  const goc = process.env.GOC;
  const b = await chromium.launch();
  const p = await (await b.newContext()).newPage();
  await p.setViewportSize({ width: 1280, height: 900 });
  const post = [];
  p.on('request', r => { if (r.method() !== 'GET') post.push(r.method() + ' ' + r.url().replace(goc, '')); });
  const loi_trang = [];
  p.on('pageerror', e => loi_trang.push(String(e)));
  await p.goto(goc + '/');
  await p.click('button[data-s="man-gd"]');
  await p.waitForSelector('.gd-chon-lo option[value="' + process.env.LO_ID + '"]', { state: 'attached' });
  const text = sel => p.$$eval(sel, es => es.map(e => e.textContent.replace(/\s+/g, ' ').trim()));
  const mo = async () => { await p.selectOption('.gd-chon-lo', process.env.LO_ID); await p.click('button.gd-mo'); await p.waitForSelector('.gd-luoi tbody tr'); };
  let kq = {};
"""
_CUOI = r"""
  kq.post = post;
  kq.loi_trang = loi_trang;
  console.log(JSON.stringify(kq));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
"""

KB_LUOI = r"""
  await mo();
  kq.cot = await text('.gd-luoi thead tr:first-child th');
  kq.so_hang = await p.$$eval('.gd-luoi tbody tr', es => es.length);
  kq.dem = (await text('.gd-dem'))[0];
  kq.hang0 = await text('.gd-luoi tbody tr:first-child td');
  kq.tom_tat = (await text('[data-khoi="tom-tat"]'))[0];
  kq.chip_tt = await p.$$eval('.gd-chip-tt', es => es.map(e => e.dataset.tt));
  kq.tong = (await text('[data-khoi="tong-tien-te"]'))[0];
  kq.tep_do = (await text('[data-khoi="tep-do"]')).length;
  kq.sticky = await p.$eval('.gd-luoi thead th', e => getComputedStyle(e).position);
  kq.so_o_nhap = await p.$$eval('.gd-luoi input, .gd-cong input', es => es.length);
  kq.chi_doc = await p.$eval('.gd-luoi table', e => e.getAttribute('aria-readonly'));
  // số kiểu kế toán: lớp `num`; âm có lớp `neg`
  kq.so_num = await p.$$eval('.gd-luoi tbody td.num', es => es.length);
  kq.am = await p.$$eval('.gd-luoi tbody td.neg', es => es.map(e => e.textContent));
  // sắp theo PS Nợ (cột 4) bằng CHUỖI: tăng ⇒ âm trước; giảm ⇒ 250.000 trước
  await p.click('.gd-luoi thead th[data-c="4"]');
  kq.sap_tang = (await p.$$eval('.gd-luoi tbody tr', es => es.map(e => e.children[4].textContent)));
  await p.click('.gd-luoi thead th[data-c="4"]');
  kq.sap_giam = (await p.$$eval('.gd-luoi tbody tr', es => es.map(e => e.children[4].textContent)));
  kq.aria_sort = await p.$eval('.gd-luoi thead th[data-c="4"]', e => e.getAttribute('aria-sort'));
  await p.click('button.gd-xoa-loc');
  kq.sau_xoa = await p.$$eval('.gd-luoi tbody tr', es => es.length);
  // lọc cột Tiền tệ = USD
  await p.fill('.gd-loc[data-c="3"]', 'usd');
  kq.loc_usd = await p.$$eval('.gd-luoi tbody tr', es => es.length);
  await p.click('button.gd-xoa-loc');
  // tìm chung: 'giả D'
  await p.fill('.gd-tim', 'giả d');
  kq.tim = await p.$$eval('.gd-luoi tbody tr', es => es.map(e => e.children[2].textContent));
  await p.fill('.gd-tim', 'khong-co-gi-nhu-vay');
  kq.tim_rong = { hang: await p.$$eval('.gd-luoi tbody tr', es => es.length), thong_bao: await p.$eval('.gd-rong', e => getComputedStyle(e).display) };
  await p.click('button.gd-xoa-loc');
  // chip lọc nhanh theo trạng thái
  await p.click('.gd-chip-tt[data-tt="MA_TK_RONG"]');
  kq.chip_loc = await p.$$eval('.gd-luoi tbody tr', es => es.length);
  await p.click('button.gd-xoa-loc');
  // gõ NHÃN tiếng Việt vào ô lọc cột Trạng thái (cột 10) ⇒ cùng kết quả với chip (mã `MA_TK_RONG` ⛔ ai gõ)
  await p.fill('.gd-loc[data-c="10"]', 'mã tk rỗng');
  kq.loc_nhan_tt = await p.$$eval('.gd-luoi tbody tr', es => es.length);
  await p.click('button.gd-xoa-loc');
  await p.fill('.gd-loc[data-c="10"]', 'bình thường');
  kq.loc_nhan_ok = await p.$$eval('.gd-luoi tbody tr', es => es.length);
  await p.click('button.gd-xoa-loc');
  // phím: chọn ô (0,0) ⇒ → ⇒ ↓ ⇒ Enter mở chi tiết ⇒ Enter đóng
  await p.click('.gd-luoi td[data-r="0"][data-c="0"]');
  await p.keyboard.press('ArrowRight');
  await p.keyboard.press('ArrowDown');
  await p.keyboard.press('ArrowDown');
  kq.o_chon = await p.$$eval('.gd-luoi td[aria-selected="true"]', es => es.map(e => e.dataset.r + ',' + e.dataset.c));
  await p.keyboard.press('Enter');
  kq.chi_tiet = (await text('[data-khoi="chi-tiet-dong"]'))[0];
  await p.keyboard.press('Enter');
  kq.chi_tiet_dong = await p.$$eval('[data-khoi="chi-tiet-dong"]', es => es.length);
  await p.keyboard.press('ArrowLeft'); await p.keyboard.press('ArrowLeft'); await p.keyboard.press('ArrowUp'); await p.keyboard.press('ArrowUp'); await p.keyboard.press('ArrowUp');
  kq.o_bien = await p.$$eval('.gd-luoi td[aria-selected="true"]', es => es.map(e => e.dataset.r + ',' + e.dataset.c));   // ⛔ ra ngoài lưới
"""

KB_CUON = r"""
  await p.evaluate(() => { GD.cau_hinh.luot_ve = 40; });
  await mo();
  kq.dau = await p.$$eval('.gd-luoi tbody tr', es => es.length);
  kq.dem = (await text('.gd-dem'))[0];
  await p.$eval('.gd-luoi', e => { e.scrollTop = e.scrollHeight; });
  await p.waitForFunction(() => document.querySelectorAll('.gd-luoi tbody tr').length > 40);
  for (let i = 0; i < 8; i++) { await p.$eval('.gd-luoi', e => { e.scrollTop = e.scrollHeight; }); await p.waitForTimeout(50); }
  kq.sau = await p.$$eval('.gd-luoi tbody tr', es => es.length);
  // phím ↓ ở cuối nạp tiếp: nhảy tới dòng 150 bằng bàn phím
  await p.click('.gd-luoi td[data-r="0"][data-c="0"]');
  for (let i = 0; i < 75; i++) await p.keyboard.press('ArrowDown');
  kq.o_75 = await p.$$eval('.gd-luoi td[aria-selected="true"]', es => es.map(e => e.dataset.r));
"""

KB_RONG = r"""
  await p.selectOption('.gd-chon-lo', process.env.LO_ID);
  await p.click('button.gd-mo');
  await p.waitForSelector('.gd-vung');
  await p.waitForFunction(() => document.querySelector('.gd-vung').textContent.includes('chưa có'));
  kq.thong_bao = (await text('.gd-vung'))[0];
  kq.so_luoi = await p.$$eval('.gd-luoi', es => es.length);
"""

KB_TEP_DO = r"""
  await mo();
  kq.tep_do = (await text('[data-khoi="tep-do"]'))[0];
  kq.so_hang = await p.$$eval('.gd-luoi tbody tr', es => es.length);
"""

KB_TU_LO = r"""
  await p.click('button[data-s="man-lo"]');
  await p.waitForSelector('.lo-ky');
  await p.click('#lo-ds a.lo-mo');
  await p.waitForSelector('button.lo-xem-giao-dich');
  await p.click('button.lo-xem-giao-dich');
  await p.waitForSelector('.gd-luoi tbody tr');
  kq.man_gd_dang_mo = await p.$eval('#man-gd', e => e.classList.contains('on'));
  kq.so_hang = await p.$$eval('.gd-luoi tbody tr', es => es.length);
"""


def _chay(kb: str, cong: int, lo_id: int) -> dict:
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    env = dict(os.environ, NODE_PATH=npm, GOC=f"http://127.0.0.1:{cong}", LO_ID=str(lo_id))
    r = subprocess.run([NODE, "-e", _DAU + kb + _CUOI], capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)
    assert r.returncode == 0, f"⛔ playwright NỔ:\n{r.stdout}\n{r.stderr}"
    return json.loads(r.stdout.strip().splitlines()[-1])


@can_node
def test_luoi_11_cot_so_ke_toan_sap_loc_tim_phim_va_chi_doc():
    lo = _dung_lo(DONG)
    with _may() as (m, _):
        kq = _chay(KB_LUOI, m.server_address[1], lo)
    assert kq["loi_trang"] == [] and kq["post"] == [], (kq["loi_trang"], kq["post"])                  # CHỈ ĐỌC: 0 yêu cầu ngoài GET
    assert kq["cot"] == ["Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản", "Họ", "Tệp", "Dòng gốc", "Trạng thái"]
    assert kq["so_hang"] == 5 and "Hiện 5 / 5 dòng" in kq["dem"], (kq["so_hang"], kq["dem"])          # mẫu số 5 ≠ 0
    assert kq["hang0"][:4] == ["2026-09-01", "FT26244AAA111", "giả A", "VND"] and kq["hang0"][7] == "Sao kê ngân hàng"
    assert kq["hang0"][8] == "sao-ke-gia.csv" and kq["hang0"][9] == "2"
    assert "5 dòng giao dịch" in kq["tom_tat"] and "Sao kê ngân hàng 5" in kq["tom_tat"]
    assert set(kq["chip_tt"]) == {"OK", "MA_TK_RONG"} and "VND · Nợ" in kq["tong"] and "USD · Nợ" in kq["tong"] and "Sao kê ngân hàng (sổ 112)" in kq["tong"], kq["tong"]   # R1-05: Σ nhãn theo HỌ
    assert kq["tep_do"] == 0
    assert kq["sticky"] == "sticky" and kq["so_o_nhap"] == 12, kq["so_o_nhap"]            # 11 ô lọc + 1 ô tìm; ⛔ ô nhập dữ liệu giao dịch
    assert kq["chi_doc"] == "true" and kq["so_num"] >= 10 and kq["am"] == ["-75"], (kq["so_num"], kq["am"])
    assert kq["sap_tang"][0] == "-75" and kq["sap_giam"][0] == "250.000" and kq["aria_sort"] == "descending", (kq["sap_tang"], kq["sap_giam"])
    assert kq["sau_xoa"] == 5 and kq["loc_usd"] == 1 and kq["tim"] == ["giả D"] and kq["tim_rong"] == {"hang": 0, "thong_bao": "block"}
    assert kq["chip_loc"] == 1                                                                 # một dòng `Sheet lạ` ⇒ Mã TK rỗng
    assert kq["loc_nhan_tt"] == 1 and kq["loc_nhan_ok"] == kq["so_hang"] - 1             # nhãn gõ tay ≡ chip; mẫu số khai: 5 dòng, 1 Mã TK rỗng
    assert kq["o_chon"] == ["2,1"] and "Chi tiết dòng 3" in kq["chi_tiet"] and kq["chi_tiet_dong"] == 0
    assert kq["o_bien"] == ["0,0"]                                                             # kẹp ở mép lưới (⛔ ra ngoài)


@can_node
def test_luoi_lon_nap_them_khi_cuon_va_phim_xuong_toi_duoc_dong_cuoi():
    dong = [[f"09/{1 + i % 9:02d}/2026", f"giả {i}", "VND", str(1000 + i), "", f"FAKE-{i}", "R | SYNA_alpha", str(i)] for i in range(130)]
    lo = _dung_lo(dong)
    with _may() as (m, _):
        kq = _chay(KB_CUON, m.server_address[1], lo)
    assert kq["loi_trang"] == [] and kq["post"] == []
    assert kq["dau"] == 40 and "Hiện 130 / 130 dòng" in kq["dem"], (kq["dau"], kq["dem"])         # vẽ 40 trước, đếm 130
    assert kq["sau"] == 130, kq["sau"]                                                         # cuộn ⇒ MỌI dòng tới được
    assert kq["o_75"] == ["75"]                                                                # bàn phím ↓ 75 lần ⇒ dòng 75 (nạp thêm khi cần)


@can_node
def test_lo_chua_co_tep_noi_thang_khong_ve_luoi():
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        lo = L.tao_lo(c, KY, actor="job-gia")
    with _may() as (m, _):
        kq = _chay(KB_RONG, m.server_address[1], lo)
    assert "chưa có" in kq["thong_bao"] and "lô chưa có tệp gốc nào" in kq["thong_bao"] and kq["so_luoi"] == 0, kq
    assert kq["loi_trang"] == [] and kq["post"] == []


@can_node
def test_tep_chua_duyet_hien_ten_tep_do_khong_vao_luoi_va_khong_hien_gia_tri():
    lo = _dung_lo(DONG, ten="chua-duyet.csv", duyet=False)
    with _may() as (m, _):
        # lô KHÔNG có dòng RI ⇒ màn nói "chưa có dòng"; tên tệp đỏ hiện ở tóm tắt khi có ít nhất một dòng ⇒ thêm một tệp RI sẵn
        with psycopg.connect(dsn_test(), autocommit=True) as c:
            ri = ",".join(("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản", "Mã TK", "Sổ", "Num")) + \
                 "\n2026-09-01,FAKE-9,giả,VND,100,,R | SYNZ_z,SYNZ,112,1\n"
            L.them_tep(c, lo, "goc", "ri-san.csv", ri.encode("utf-8"), actor="job-gia")
        kq = _chay(KB_TEP_DO, m.server_address[1], lo)
    assert kq["so_hang"] == 1 and "chua-duyet.csv" in kq["tep_do"] and "máy chưa đưa được về RI" in kq["tep_do"], kq
    assert "FAKE-1" not in kq["tep_do"] and kq["loi_trang"] == []


@can_node
def test_nut_xem_giao_dich_o_man_lo_chuyen_tab_va_mo_dung_lo():
    lo = _dung_lo(DONG)
    with _may() as (m, _):
        kq = _chay(KB_TU_LO, m.server_address[1], lo)
    assert kq["man_gd_dang_mo"] is True and kq["so_hang"] == 5 and kq["loi_trang"] == [] and kq["post"] == []
