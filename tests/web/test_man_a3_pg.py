# -*- coding: utf-8 -*-
"""`WO-449` 4A3 · A3-05 · A3-06 — hai màn của Agent 3 chạy THẬT: máy chủ thử (`cua.dung_may`, kho TEST, cửa GHI mở) phục vụ chính
`index.html` + `man_luat.js` + `man_de_xuat.js`; Chromium headless (Playwright của node) bấm như người.

⭐ Luồng `man_luat`: thấy rule · nút Duyệt KHOÁ khi chưa đủ điều kiện (GIỮ = 0 nói rõ "chưa kiểm được") · Duyệt ⇒ DA_DUYET + tên người từ THẺ ·
   Từ chối · lọc "chỉ rule đủ điều kiện" · giá trị băm hiện `h:…` kèm chip. ⭐ Luồng `man_de_xuat`: Nhận (⛔ gửi giá trị) · Sửa · Bỏ · theo trang ·
   ô trống ⇒ Nhận khoá nhưng Sửa được · lô chưa có đề xuất ⇒ lỗi tiếng Việt. ⛔ Màn ⛔ gửi `actor` (quét mọi thân POST).
⭐ Dữ liệu BỊA (mã `T-…`, kỳ năm ≥ 3000, nhãn bịa).
"""
from __future__ import annotations

import contextlib
import csv
import io
import json
import os
import re
import shutil
import subprocess
import threading
import time
import uuid

import psycopg
import pytest

from fls.agent import hop_dong_4a as H
from fls.api import cua, the
from fls.db.kho import dsn_test, noi_chi_doc
from fls.repo import lo_repo as L
from fls.repo import luat_repo as LR
from fls.web.phuc_vu import THU_MUC, lam_nguoi_phuc_vu
from tests.web.than_sinh import than_sinh

pytestmark = pytest.mark.pg

KHOA = "khoa-thu-man-a3-wo449-dai-hon-ba-muoi-hai-ky-tu-oke-ok"
NGUOI = "ke.toan.a3.web@vi-du.invalid"
NODE = shutil.which("node")
can_node = pytest.mark.skipif(NODE is None, reason="⛔ máy ⛔ có `node` — cổng BỎ QUA, ⛔ đạt")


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

    tok = the.dong_the({"sub": NGUOI, "exp": int(time.time()) + 900, "vai": ["ke_toan"]}, KHOA.encode())
    m = cua.dung_may(mo_doc, cong=0, mo_ghi=mo_ghi, phuc_vu_tep=lam_nguoi_phuc_vu(
        {"the": tok, "actor": NGUOI, "cho_ghi": True}, than_sinh=than_sinh()))
    threading.Thread(target=m.serve_forever, daemon=True).start()
    try:
        yield m
    finally:
        m.shutdown()
        m.server_close()
        if cu is None:
            os.environ.pop(the.BIEN_KHOA, None)
        else:
            os.environ[the.BIEN_KHOA] = cu


_DAU = r"""
const { chromium } = require('playwright');
(async () => {
  const goc = process.env.GOC, anh = process.env.ANH_DIR || '';
  const b = await chromium.launch();
  const ctx = await b.newContext();
  const p = await ctx.newPage();
  await p.setViewportSize({ width: 1280, height: 900 });
  const post = [];
  p.on('request', r => { if (r.method() === 'POST') post.push({ u: r.url().replace(goc, ''), than: r.postData() }); });
  const loi_trang = [];
  p.on('pageerror', e => loi_trang.push(String(e)));
  await p.goto(goc + '/');
  const chup = async ten => { if (anh) await p.screenshot({ path: anh + '/' + ten + '.png', fullPage: true }); };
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

KB_LUAT = r"""
  await p.click('button[data-s="man-luat"]');
  const A = process.env.MA_A, B = process.env.MA_B, C = process.env.MA_C;
  await p.waitForSelector('tr[data-ma="' + A + '"]');
  const hang = ma => 'tr[data-ma="' + ma + '"]';
  kq.truoc = {};
  for (const [k, ma] of [['A', A], ['B', B], ['C', C]]) {
    kq.truoc[k] = await p.$eval(hang(ma), e => ({
      tt: e.dataset.trangThai, du: e.dataset.duDieuKien,
      duyet_tat: e.querySelector('button.luat-duyet').disabled,
      duyet_title: e.querySelector('button.luat-duyet').title,
      tu_choi_tat: e.querySelector('button.luat-tu-choi').disabled,
      txt: e.textContent.replace(/\s+/g, ' ').trim()
    }));
  }
  kq.tom = (await text('.luat-tom'))[0];
  kq.chip_bam = await p.$$eval(hang(A) + ' .luat-dk .chip', es => es.map(e => e.textContent));
  kq.mono_a = await p.$$eval(hang(A) + ' .luat-dk .mono', es => es.map(e => e.textContent));
  await chup('luat_1');
  // lọc: chỉ rule đủ điều kiện ⇒ B (GIỮ = 0) biến mất khỏi bảng, A còn
  await p.check('.luat-chi-du');
  await p.click('button.luat-loc-nut');
  await p.waitForSelector(hang(A));
  kq.loc_du = { a: await p.$(hang(A)) !== null, b: await p.$(hang(B)) !== null };
  await p.uncheck('.luat-chi-du');
  await p.selectOption('.luat-khoi', 'plt');
  await p.click('button.luat-loc-nut');
  await p.waitForFunction(() => document.querySelectorAll('.luat-ds tr[data-ma]').length === 0 || document.querySelector('.luat-ds .note'));
  kq.loc_plt_a = await p.$(hang(A)) !== null;
  await p.selectOption('.luat-khoi', '');
  await p.click('button.luat-loc-nut');
  await p.waitForSelector(hang(A));
  // Duyệt A
  await p.click(hang(A) + ' button.luat-duyet');
  await p.waitForSelector(hang(A) + '[data-trang-thai="DA_DUYET"]');
  kq.sau_duyet = await p.$eval(hang(A), e => ({ txt: e.textContent.replace(/\s+/g, ' ').trim(),
      duyet_tat: e.querySelector('button.luat-duyet').disabled, tu_choi_tat: e.querySelector('button.luat-tu-choi').disabled }));
  // Từ chối C
  await p.click(hang(C) + ' button.luat-tu-choi');
  await p.waitForSelector(hang(C) + '[data-trang-thai="TU_CHOI"]');
  kq.sau_tu_choi = await p.$eval(hang(C), e => ({ txt: e.textContent.replace(/\s+/g, ' ').trim(), tu_choi_tat: e.querySelector('button.luat-tu-choi').disabled }));
  // thu hồi A (từ DA_DUYET)
  await p.click(hang(A) + ' button.luat-tu-choi');
  await p.waitForSelector(hang(A) + '[data-trang-thai="TU_CHOI"]');
  kq.thu_hoi = await p.$eval(hang(A), e => e.dataset.trangThai);
  await chup('luat_2');
"""

KB_DE_XUAT = r"""
  await p.click('button[data-s="man-de-xuat"]');
  const LO = process.env.LO_ID, LO_RONG = process.env.LO_RONG;
  await p.waitForFunction(id => Array.from(document.querySelectorAll('.dx-lo option')).some(o => o.value === id), LO);
  kq.lo_opts = await p.$$eval('.dx-lo option', es => es.map(e => e.value));
  await p.selectOption('.dx-lo', LO);
  await p.click('button.dx-mo');
  await p.waitForSelector('tr[data-khoa-ghep="kb1"]');
  const hang = (kg, kh) => 'tr[data-khoa-ghep="' + kg + '"][data-khoi="' + kh + '"]';
  const row = async (kg, kh) => p.$eval(hang(kg, kh), e => ({ q: e.dataset.quyet, txt: e.textContent.replace(/\s+/g, ' ').trim(),
      nhan_tat: e.querySelector('button.dx-nhan').disabled }));
  kq.tom = (await text('.dx-tom'))[0];
  kq.so_hang = (await p.$$('.dx-ds tr[data-khoa-ghep]')).length;
  kq.kb1 = await row('kb1', 'hd');
  await chup('dx_1');
  // Nhận kb1
  await p.click(hang('kb1', 'hd') + ' button.dx-nhan');
  await p.waitForSelector(hang('kb1', 'hd') + '[data-quyet="NHAN"]');
  kq.kb1_sau = await row('kb1', 'hd');
  // Sửa kb2
  await p.click(hang('kb2', 'hd') + ' button.dx-sua');
  await p.fill(hang('kb2', 'hd') + ' .dx-sua-gia-tri', 'HD-NGUOI-SUA | Bia');
  await p.click(hang('kb2', 'hd') + ' button.dx-luu-sua');
  await p.waitForSelector(hang('kb2', 'hd') + '[data-quyet="SUA"]');
  kq.kb2_sau = await row('kb2', 'hd');
  // Sửa rỗng ⇒ chữ nhắc, ⛔ gọi cửa
  await p.selectOption('.dx-loc', 'trong');
  await p.click('button.dx-mo');
  await p.waitForSelector(hang('kb3', 'cdt1'));
  kq.kb3 = await row('kb3', 'cdt1');
  const n_post_truoc = post.length;
  await p.click(hang('kb3', 'cdt1') + ' button.dx-sua');
  await p.fill(hang('kb3', 'cdt1') + ' .dx-sua-gia-tri', '   ');
  await p.click(hang('kb3', 'cdt1') + ' button.dx-luu-sua');
  kq.sua_rong = (await text(hang('kb3', 'cdt1') + ' .note'))[0];
  kq.sua_rong_hien = await p.isVisible(hang('kb3', 'cdt1') + ' .note');
  kq.post_sua_rong = post.length - n_post_truoc;
  await p.click(hang('kb3', 'cdt1') + ' button.dx-thoi');
  kq.hop_sua_con = (await p.$$(hang('kb3', 'cdt1') + ' .dx-sua-hop')).length;
  // Bỏ cả trang (chỉ ô chưa quyết của bộ lọc hiện tại = kb3)
  await p.click('button.dx-bo-het');
  await p.waitForSelector(hang('kb3', 'cdt1') + '[data-quyet="BO"]');
  kq.kb3_sau = await row('kb3', 'cdt1');
  // chỉ ô chưa quyết ⇒ 0 ô
  await p.selectOption('.dx-loc', 'tat_ca');
  await p.check('.dx-chua-quyet');
  await p.click('button.dx-mo');
  await p.waitForSelector('.dx-ds .tt-rong');
  kq.het_chua_quyet = (await text('.dx-ds .tt-rong'))[0];
  // lô chưa có đề xuất ⇒ lỗi tiếng Việt
  await p.uncheck('.dx-chua-quyet');
  await p.selectOption('.dx-lo', LO_RONG);
  await p.click('button.dx-mo');
  await p.waitForSelector('.dx-ds .tt-loi');
  kq.loi_lo_rong = (await text('.dx-ds .tt-loi'))[0];
  await chup('dx_2');
"""

KB_NHAN_TRANG_CO_O_TRONG = r"""
  await p.click('button[data-s="man-de-xuat"]');
  const LO = process.env.LO_ID;
  await p.waitForFunction(id => Array.from(document.querySelectorAll('.dx-lo option')).some(o => o.value === id), LO);
  await p.selectOption('.dx-lo', LO);
  await p.selectOption('.dx-loc', 'tat_ca');
  await p.click('button.dx-mo');
  await p.waitForSelector('.dx-ds tr[data-khoa-ghep]');
  kq.so_hang = (await p.$$('.dx-ds tr[data-khoa-ghep]')).length;
  kq.nhan_het_title = await p.$eval('button.dx-nhan-het', e => e.title);
  await p.click('button.dx-nhan-het');
  await p.waitForFunction(() => document.querySelectorAll('.dx-ds tr[data-quyet="NHAN"]').length === 2);
  kq.quyet = await p.$$eval('.dx-ds tr[data-khoa-ghep]', es => es.map(e => [e.dataset.khoaGhep, e.dataset.quyet]));
  kq.loi_hien = (await p.$$('.dx-ds [data-loi]')).length;
  kq.bo_het_title = await p.$eval('button.dx-bo-het', e => e.title);
"""

KB_THEO_LO = r"""
  await p.click('button[data-s="man-de-xuat"]');
  const LO = process.env.LO_ID;
  await p.waitForFunction(id => Array.from(document.querySelectorAll('.dx-lo option')).some(o => o.value === id), LO);
  await p.selectOption('.dx-lo', LO);
  await p.click('button.dx-mo');
  await p.waitForSelector('.dx-ds tr[data-khoa-ghep]');
  kq.trang1 = { so_hang: (await p.$$('.dx-ds tr[data-khoa-ghep]')).length, truoc_tat: await p.$eval('button.dx-truoc', e => e.disabled),
      sau_tat: await p.$eval('button.dx-sau', e => e.disabled), txt: (await text('.dx-trang'))[0] };
  await p.click('button.dx-nhan-het');
  await p.waitForFunction(() => document.querySelectorAll('.dx-ds tr[data-quyet="NHAN"]').length === 100);
  kq.sau_nhan_het = (await text('.dx-tom'))[0];
  await p.click('button.dx-sau');
  await p.waitForFunction(() => { const e = document.querySelector('.dx-trang'); return e && /Trang 2/.test(e.textContent); });
  kq.trang2 = { so_hang: (await p.$$('.dx-ds tr[data-khoa-ghep]')).length, truoc_tat: await p.$eval('button.dx-truoc', e => e.disabled),
      sau_tat: await p.$eval('button.dx-sau', e => e.disabled), da_quyet: (await p.$$('.dx-ds tr[data-quyet="NHAN"]')).length };
"""


def _chay(kb: str, port: int, env: dict) -> dict:
    ma = _DAU + kb + _CUOI
    r = subprocess.run([NODE, "-e", ma], capture_output=True, text=True, encoding="utf-8", timeout=120,
                       env={**os.environ, "GOC": f"http://127.0.0.1:{port}", **env})
    assert r.returncode == 0, r.stderr[-1500:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def _ma() -> str:
    return "T-" + uuid.uuid4().hex[:10]


def _ky() -> str:
    n = uuid.uuid4().int
    return f"{3000 + n % 7000}{(n // 7000) % 12 + 1:02d}"


def _luat(ma, **sua):
    r = {"ma": ma, "phien_ban": 1, "khoi": "hd",
         "dieu_kien": [{"dac_trung": "chieu", "gia_tri": "NO"}, {"dac_trung": "token", "gia_tri": "h:0123456789"}],
         "nhan": "NHAN-BIA", "ho_tro_hoc": 12, "khop_hoc": 12, "ho_tro_giu": 3, "khop_giu": 3, "ho_tro_them": 4, "khop_them": 4,
         "ket": "DU_DIEU_KIEN", "trang_thai": "DE_XUAT", "nguon": "KT1", "nguoi_duyet": None, "luc": None}
    r.update(sua)
    return r


def _csv(cot, dong) -> bytes:
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(cot)
    w.writerows(dong)
    return f.getvalue().encode("utf-8")


def _dx(kg, khoi="hd", gt="HD-BIA | Bia", nguon="MODEL", ma="", tin="TB", ly="MODEL: một câu", ff="0"):
    return [kg, khoi, gt, nguon, ma, tin, ly, ff]


def _lo_de_xuat(c, rows, ky=None):
    ky = ky or _ky()
    lo = L.tao_lo(c, ky, actor="job-gia")
    kd = f"{ky[:4]}-{ky[4:]}"
    L.them_tep(c, lo, "ra", H.TEP_RA["de_xuat"].format(ky=kd), _csv(H.COT_DE_XUAT, rows), actor="job-gia")
    cot = ["khoa_ghep", "A", "C", "D", "E", "F"]                 # hàng tiêu đề CSV L1 = chữ cái canon
    L.them_tep(c, lo, "ra", H.TEP_RA["l1"].format(ky=kd),
               _csv(cot, [[k, f"{kd}-05", f"Diễn giải bịa của {k}", "VND", "0", "1000000"] for k in sorted({r[0] for r in rows})]), actor="job-gia")
    return lo, ky


@can_node
def test_man_luat_duyet_chi_khi_du_dieu_kien_tu_choi_thu_hoi_loc_va_khong_gui_actor():
    a, b, c_ = _ma(), _ma(), _ma()
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        LR.luu_luat(c, [_luat(a), _luat(b, ho_tro_giu=0, khop_giu=0, ket="CHUA_KIEM_DUOC"), _luat(c_)], actor="a3.nap")
    with _may() as m:
        kq = _chay(KB_LUAT, m.server_address[1], {"MA_A": a, "MA_B": b, "MA_C": c_})
    t = kq["truoc"]
    assert (t["A"]["du"], t["A"]["duyet_tat"], t["A"]["tt"]) == ("1", False, "DE_XUAT")
    assert (t["B"]["du"], t["B"]["duyet_tat"]) == ("0", True) and "chưa kiểm được" in t["B"]["duyet_title"].lower(), t["B"]
    assert t["C"]["tu_choi_tat"] is False
    assert "12/12" in t["A"]["txt"] and "3/3" in t["A"]["txt"] and "0/0" in t["B"]["txt"] and "Từ khoá" in t["A"]["txt"]
    assert kq["chip_bam"] == ["băm"] and "h:0123456789" in kq["mono_a"], kq                    # giá trị băm hiện `h:…` kèm chip "băm"
    assert re.search(r"\d+ rule · \d+ đủ điều kiện duyệt", kq["tom"]), kq["tom"]
    assert kq["loc_du"] == {"a": True, "b": False}                                               # lọc "chỉ đủ điều kiện" bỏ B
    assert kq["loc_plt_a"] is False                                                              # lọc khối `plt` bỏ A (khối hd)
    assert "Đã duyệt" in kq["sau_duyet"]["txt"] and NGUOI in kq["sau_duyet"]["txt"] and kq["sau_duyet"]["duyet_tat"] is True
    assert kq["sau_duyet"]["tu_choi_tat"] is False                                              # rule đã duyệt thu hồi được
    assert "Từ chối" in kq["sau_tu_choi"]["txt"] and kq["sau_tu_choi"]["tu_choi_tat"] is True
    assert kq["thu_hoi"] == "TU_CHOI"
    assert kq["loi_trang"] == []
    posts = [x for x in kq["post"] if x["u"].startswith("/api/fls/v1/luat/")]
    assert [x["u"].rsplit("/", 1)[-1] for x in posts] == ["duyet", "tu-choi", "tu-choi"]
    assert all(json.loads(x["than"] or "{}") == {} for x in posts)                               # thân LUÔN rỗng — ⛔ `actor`
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        got = {x["ma"]: x for x in LR.doc_luat(c, khoi="hd")}
    assert got[a]["trang_thai"] == "TU_CHOI" and got[a]["nguoi_duyet"] == NGUOI and got[b]["trang_thai"] == "DE_XUAT"


@can_node
def test_man_de_xuat_nhan_sua_bo_theo_trang_o_trong_va_lo_chua_co_de_xuat():
    rows = [_dx("kb1", "hd", "HD-A | Bia"), _dx("kb2", "hd", "HD-B | Bia", "RULE:T-1@1", "T-1", "CAO", "DA_DUYET · HỌC 12/12", "1"),
            _dx("kb3", "cdt1", "", "TRONG", "", "", "CHO_NGUOI")]
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        lo, ky = _lo_de_xuat(c, rows)
        lo_rong = L.tao_lo(c, _ky(), actor="job-gia")
    with _may() as m:
        kq = _chay(KB_DE_XUAT, m.server_address[1], {"LO_ID": str(lo), "LO_RONG": str(lo_rong)})
    assert str(lo) in kq["lo_opts"] and kq["so_hang"] == 2                                       # mặc định: ô CÓ đề xuất (2/3)
    assert f"Lô {lo} · kỳ {ky}" in kq["tom"] and "3 ô" in kq["tom"] and "1 trống" in kq["tom"] and "1 đã ghi Final" in kq["tom"], kq["tom"]
    assert kq["kb1"]["q"] == "" and "Diễn giải bịa của kb1" in kq["kb1"]["txt"] and "HD-A | Bia" in kq["kb1"]["txt"] and "Mô hình" in kq["kb1"]["txt"]
    assert kq["kb1_sau"]["q"] == "NHAN" and "Đã nhận" in kq["kb1_sau"]["txt"] and NGUOI in kq["kb1_sau"]["txt"]
    assert kq["kb2_sau"]["q"] == "SUA" and "Đã sửa" in kq["kb2_sau"]["txt"] and "HD-NGUOI-SUA | Bia" in kq["kb2_sau"]["txt"]
    assert kq["kb3"]["nhan_tat"] is True and "(trống)" in kq["kb3"]["txt"]                      # ô trống ⇒ Nhận khoá
    assert "Chưa gõ giá trị" in kq["sua_rong"] and kq["sua_rong_hien"] is True and kq["post_sua_rong"] == 0 and kq["hop_sua_con"] == 0
    assert kq["kb3_sau"]["q"] == "BO" and "Đã bỏ" in kq["kb3_sau"]["txt"]
    assert "Không có ô nào khớp bộ lọc" in kq["het_chua_quyet"]                                  # mẫu số nói thẳng: 0 ô chưa quyết
    assert "chưa có đề xuất" in kq["loi_lo_rong"] and "FLS-DX-CHUA-CO-DE-XUAT" in kq["loi_lo_rong"]
    assert kq["loi_trang"] == []
    posts = [json.loads(x["than"]) for x in kq["post"] if x["u"].endswith("/quyet-a3")]
    assert len(posts) == 3 and all("actor" not in json.dumps(x) for x in posts)
    assert posts[0] == {"quyet": [{"khoa_ghep": "kb1", "khoi": "hd", "quyet": "NHAN"}]}          # Nhận ⛔ gửi giá trị
    assert posts[1] == {"quyet": [{"khoa_ghep": "kb2", "khoi": "hd", "quyet": "SUA", "gia_tri_cuoi": "HD-NGUOI-SUA | Bia"}]}
    assert posts[2] == {"quyet": [{"khoa_ghep": "kb3", "khoi": "cdt1", "quyet": "BO"}]}
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        q = LR.doc_quyet(c, ky)
    assert q[("kb1", "hd")]["gia_tri_cuoi"] == "HD-A | Bia" and q[("kb2", "hd")]["gia_tri_cuoi"] == "HD-NGUOI-SUA | Bia"
    assert q[("kb3", "cdt1")]["quyet"] == "BO" and all(x["actor"] == NGUOI for x in q.values())


@can_node
def test_man_de_xuat_nhan_ca_trang_100_o_mot_lan_gui_va_chuyen_trang():
    rows = [_dx(f"k{i:03d}", "hd", f"V-{i:03d}") for i in range(130)]
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        lo, ky = _lo_de_xuat(c, rows)
    with _may() as m:
        kq = _chay(KB_THEO_LO, m.server_address[1], {"LO_ID": str(lo)})
    assert kq["trang1"] == {"so_hang": 100, "truoc_tat": True, "sau_tat": False, "txt": "Trang 1 · 130 ô khớp bộ lọc"}
    assert "100 đã quyết" in kq["sau_nhan_het"]
    assert kq["trang2"] == {"so_hang": 30, "truoc_tat": False, "sau_tat": True, "da_quyet": 0}  # trang 2: 30 ô còn lại, ⛔ ô nào bị Nhận hộ
    posts = [json.loads(x["than"]) for x in kq["post"] if x["u"].endswith("/quyet-a3")]
    assert len(posts) == 1 and len(posts[0]["quyet"]) == 100                                   # MỘT lần gửi cho cả trang
    assert all(set(x) == {"khoa_ghep", "khoi", "quyet"} and x["quyet"] == "NHAN" for x in posts[0]["quyet"])
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        assert len(LR.doc_quyet(c, ky)) == 100


@can_node
def test_man_de_xuat_nhan_ca_trang_bo_qua_o_trong_khong_gui_nhan_o_trong():
    rows = [_dx("ka1", "hd", "HD-A | Bia"), _dx("ka2", "hd", "HD-B | Bia"), _dx("ka3", "cdt1", "", "TRONG", "", "", "CHO_NGUOI")]
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        lo, ky = _lo_de_xuat(c, rows)
    with _may() as m:
        kq = _chay(KB_NHAN_TRANG_CO_O_TRONG, m.server_address[1], {"LO_ID": str(lo)})
    assert kq["so_hang"] == 3 and "Nhận 2 ô" in kq["nhan_het_title"] and "Bỏ 1 ô" in kq["bo_het_title"], kq
    assert dict(kq["quyet"]) == {"ka1": "NHAN", "ka2": "NHAN", "ka3": ""} and kq["loi_hien"] == 0   # ô trống KHÔNG bị gửi Nhận (máy chủ sẽ 409)
    posts = [json.loads(x["than"]) for x in kq["post"] if x["u"].endswith("/quyet-a3")]
    assert len(posts) == 1 and {x["khoa_ghep"] for x in posts[0]["quyet"]} == {"ka1", "ka2"}


def _doc(ten: str) -> str:
    return open(os.path.join(THU_MUC, ten), encoding="utf-8").read()


def test_hai_man_noi_vao_vo_va_duoc_phuc_vu():
    html, ud = _doc("index.html"), _doc("ung_dung.js")
    for s, than, js, ve in (("man-luat", "than-luat", "man_luat.js", "LUAT.ve"), ("man-de-xuat", "than-de-xuat", "man_de_xuat.js", "DXA3.ve")):
        assert f'data-s="{s}"' in html and f'id="{s}"' in html and f'id="{than}"' in html
        assert f'<script src="/{js}"></script>' in html
        assert f"'{s}'" in ud and ve in ud
    from fls.web import phuc_vu as pv
    assert {"/man_luat.js", "/man_de_xuat.js"} <= {t.duong for t in pv.BANG_TEP}


def _bo_chu_thich(js: str) -> str:
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", js, flags=re.S)


@pytest.mark.parametrize("ten", ["man_luat.js", "man_de_xuat.js"])
def test_khong_hex_go_tay_khong_actor_trong_than_khong_innerHTML(ten):
    ma = _bo_chu_thich(_doc(ten))
    assert re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", ma) == []
    assert re.findall(r"""['"]?actor['"]?\s*:""", ma) == []                                   # ⛔ khoá `actor:` trong thân gửi đi
    assert "innerHTML" not in ma                                                                # giá trị rule/nhãn/Diễn giải ⛔ qua HTML
    assert "FLS.ghi(" in ma


def test_man_de_xuat_nhan_khong_gui_gia_tri_chi_sua_moi_gui():
    ma = _bo_chu_thich(_doc("man_de_xuat.js"))
    hm = re.search(r"function _mot\(.*?\n  }", ma, re.S).group(0)
    assert re.search(r"if \(quyet === 'SUA'\) x\.gia_tri_cuoi = gia_tri_cuoi;", hm)         # chỉ gán khi SUA
    assert "gia_tri_cuoi:" not in hm                                                           # ⛔ khoá nằm sẵn trong đối tượng gửi đi


@pytest.mark.parametrize("ten", ["man_luat.js", "goi_cua.js"])
def test_R1_03_web_khong_go_cung_nguong_dong_trong_chu_giai_thich(ten):
    """4A3-R1-03: ngưỡng HỌC/GIỮ do máy chủ trả (`GET /luat` ⇒ `nguong`); chữ ở web ⛔ chứa `từ <số> dòng` gõ tay.
    `man_luat.js` chỉ được ghép số từ biến `_nguong`; `goi_cua.js` (lời lỗi tĩnh) ⛔ nêu số."""
    ma = _bo_chu_thich(_doc(ten))
    assert len(ma) > 1000                                                    # mẫu số ≠ 0 (Đ3): đã đọc được mã
    assert re.findall(r"từ\s+\d+\s+dòng", ma) == []
    if ten == "man_luat.js":
        assert "_nguong.hoc" in ma and "_nguong.giu" in ma and "d.nguong" in ma
