# -*- coding: utf-8 -*-
"""Bài `WO-383` — kết quả chạy agent XEM ĐƯỢC trên staging: di trú `0028` + quyền · bước 11 đẩy · màn `man_agent.js`.

Cách chứng minh (như bài 02/05 — `ho_tro.py`): `gcloud` + `cloud-sql-proxy` GIẢ; kho scratch THẬT đã qua bước 02
(vai `fls_ghi`/`fls_doc` với quyền PostgreSQL THẬT). Tệp báo cáo MẪU sinh bằng CHÍNH ba công cụ (`mau_ket_qua_agent.py`
— ⛔ dữ liệu thật, ⛔ mạng). Màn: cửa THẬT (`cua.dung_may`) đọc kho scratch bằng vai `fls_doc` + Chromium headless.
Mỗi bài khai `mong` (Đ5); bài canh đã được chứng minh ĐỎ bằng đột biến (BG-384 §đột biến).

⭐ Mục cuối tệp = VÒNG SỬA SAU R1 `KQ-385` (`KQWEB-R1-01/02/03/04/08`): bài canh cho từng nhánh mà R1 phá sống sót (11/12 đột
biến của R1 KHÔNG bị bài vòng đầu bắt) — mỗi bài ghi `đột biến` đã làm nó ĐỎ ở BG-384 §"Vòng sửa sau R1".
"""
from __future__ import annotations

import contextlib
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import psycopg
import pytest

from tests.staging import ho_tro as H
from tests.staging.mau_ket_qua_agent import sinh as sinh_mau
from tests.staging.test_cong_iap import cong_chay  # noqa: F401 — fixture dùng chung (cổng IAP + /login THẬT)

GOC = H.GOC
S11 = "11_day_ket_qua_agent.sh"
NODE = shutil.which("node")
can_node = pytest.mark.skipif(NODE is None, reason="⛔ máy ⛔ có `node` — cổng BỎ QUA, ⛔ đạt")
sys.path.insert(0, str(GOC / "tools" / "staging"))
import day_ket_qua_agent as D  # noqa: E402


def _dsn(vai: str, kho: str) -> str:
    return f"postgresql://{vai}:{H.MK['fls-staging-pg-' + vai]}@127.0.0.1:{H.cong_pg()}/{kho}"


def _dem(kho: str) -> tuple[int, int]:
    return tuple(int(x) for x in H.chay_quan_tri(
        "SELECT (SELECT count(*) FROM fls_agent_vong) || ',' || (SELECT count(*) FROM fls_agent_goi)", kho).split(","))


@pytest.fixture(scope="module")
def mau(tmp_path_factory):
    ra = tmp_path_factory.mktemp("mau")
    sinh_mau(ra)
    return ra


def _chay11(kho_san, goc: Path, *args, env_them=None):
    return H.chay_script(S11, kho_san["gia"], kho_san["kho"], kho_san["qt"], "--goc", str(goc), *args,
                         env_them=env_them, thoi_gian=300)


def _ghi_that():
    return {"FLS_CHO_GHI_THAT": "1"}


@pytest.fixture(scope="module")
def da_day(kho_san, mau):
    """Đẩy MẪU MỘT lần (nền cho các bài đọc). Trả (kết quả lần 1, lần 2 — chạy lại)."""
    r1 = _chay11(kho_san, mau, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    r2 = _chay11(kho_san, mau, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    return r1, r2


# ══ AC-1 · di trú + quyền (PostgreSQL THẬT) ═════════════════════════════════════════════════════════════════════
def test_AC1_fls_ghi_INSERT_duoc__UPDATE_DELETE_bi_chan__fls_doc_chi_SELECT(kho_san):
    kho = kho_san["kho"]
    with psycopg.connect(_dsn("fls_ghi", kho), autocommit=True) as c:
        with c.transaction(force_rollback=True):
            vid = c.execute(
                "INSERT INTO fls_agent_vong (loai, van_tay, thoi_diem, ngon_ma, checksum_skill, che_do, ket, ly_do, chi_so,"
                " so_goi, usd_that, usd_uoc, tep_nguon, actor) VALUES ('thang','vt-thu-quyen',now(),'abc1234','x','gia',"
                "'ĐẠT','[]','{}',0,0,0,'t.json','bai') RETURNING vong_id").fetchone()[0]
            c.execute("INSERT INTO fls_agent_goi (vong_id, tep_nhat_ky, van_tay_tep, thu_tu, mo_hinh, token_vao, token_ra,"
                      " cache_doc, cache_ghi, giay, usd, nguon_usd, stop_reason, van_tay_yeu_cau, van_tay_dap)"
                      " VALUES (%s,'n.json','vtt',0,'m',1,1,0,0,1,0,'ƯỚC','end_turn','a','b')", (vid,))
        for b in ("fls_agent_vong", "fls_agent_goi"):
            for sql in (f"UPDATE {b} SET luc = luc WHERE false", f"DELETE FROM {b} WHERE false", f"TRUNCATE {b}"):
                with pytest.raises(psycopg.errors.InsufficientPrivilege):
                    c.execute(sql)
    with psycopg.connect(_dsn("fls_doc", kho), autocommit=True) as c:
        assert c.execute("SELECT count(*) >= 0 FROM fls_agent_vong").fetchone()[0] is True
        assert c.execute("SELECT count(*) >= 0 FROM fls_agent_goi").fetchone()[0] is True
        c.execute("SET default_transaction_read_only = off")          # tường THẬT là GRANT (lớp 2)
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            c.execute("INSERT INTO fls_agent_vong (loai) VALUES ('x')")


def test_AC1_trigger_CHI_THEM_chan_ca_chu_bang(kho_san, da_day):
    """Lớp thứ hai: kể cả vai CÓ quyền (chủ bảng / siêu quyền) ⇒ trigger `fls_chan_sua_agent` từ chối."""
    assert _dem(kho_san["kho"])[0] > 0, "Đ3: tập rỗng — trigger ⛔ được thử trên dòng nào"
    for sql in ("UPDATE fls_agent_vong SET ket = 'ĐẠT'", "DELETE FROM fls_agent_goi", "TRUNCATE fls_agent_vong CASCADE"):
        with pytest.raises(RuntimeError, match="INV-I08"):
            H.chay_quan_tri(sql, kho_san["kho"])


# ══ AC-2 · đẩy · chạy lại ⛔ nhân đôi · BÁO CÁO mong hai chiều ═════════════════════════════════════════════════
def test_AC2_day_mau_3_loai_DAT__chay_lai_TRUNG_khong_nhan_doi(kho_san, da_day):
    r1, r2 = da_day
    assert r1.returncode == 0 and "KẾT: ĐẠT" in r1.stdout, r1.stdout + r1.stderr
    b1 = H.dong_bao_cao(r1.stdout)
    assert set(b1.values()) == {"ĐẠT"} and len(b1) == 8, b1      # 8 mục CHẤM (Đ4: đếm đúng; 7 + `vòng mồ côi THÊM mà 0 lời MỚI` — `KQWEB-R1-01`)
    assert "[ĐẠT] vòng · THÊM (đo kho trước→sau)                            4  (mong 4)" in r1.stdout
    assert "[ĐẠT] lời gọi · THÊM (đo kho trước→sau)                         7  (mong 7)" in r1.stdout
    assert r2.returncode == 0 and "KẾT: ĐẠT" in r2.stdout, r2.stdout
    assert "[ĐẠT] vòng · THÊM (đo kho trước→sau)                            0  (mong 0)" in r2.stdout
    assert "[ĐẠT] vòng · TRÙNG bỏ qua (RETURNING rỗng)                      4  (mong 4)" in r2.stdout
    assert "[ĐẠT] lời gọi · TRÙNG bỏ qua (RETURNING rỗng)                   7  (mong 7)" in r2.stdout
    assert _dem(kho_san["kho"]) == (4, 7)
    for r in (r1, r2):                                         # ⛔ rò mật khẩu
        assert H.MK["fls-staging-pg-fls_ghi"] not in r.stdout + r.stderr
    gl = kho_san["gia"]["gcloud_log"].read_text(encoding="utf-8")
    assert "secrets versions access latest --secret=fls-staging-pg-fls_ghi" in gl


def test_AC2_noi_dung_KHO_dung_loai_ket_usd_va_noi_loi_goi(kho_san, da_day):
    q = ("SELECT v.loai, v.ket, v.che_do, v.so_goi, v.usd_that::text, (SELECT count(*) FROM fls_agent_goi g"
         " WHERE g.vong_id = v.vong_id), v.actor, length(v.ngon_ma) >= 7 FROM fls_agent_vong v ORDER BY v.loai, v.so_goi")
    hang = [x.split("|") for x in H.chay_quan_tri(q, kho_san["kho"]).splitlines()]
    assert [h[:4] for h in hang] == [["ma_tran", "ĐẠT", "that", "4"], ["thang", "ĐẠT", "gia", "0"],
                                     ["thang", "ĐỎ", "that", "3"], ["vong_that", "ĐỎ", "gia", "0"]], hang
    assert [h[5] for h in hang] == ["4", "0", "3", "0"], "lời gọi nối ĐÚNG vòng (vân tay `tong`)"
    assert {h[6] for h in hang} == {"nguoi.thu"} and {h[7] for h in hang} == {"t"}
    assert hang[1][4] == "0" and hang[3][4] == "0", "GIẢ ⇒ USD THẬT 0 (⛔ số máy chủ giả mang nhãn THẬT)"
    ly = H.chay_quan_tri("SELECT ly_do::text FROM fls_agent_vong WHERE loai = 'vong_that'", kho_san["kho"])
    assert "thiếu ANTHROPIC_API_KEY" in ly, "ĐỎ CÓ TÊN = lý do của chính `vong_that_voi.ket`"


def test_AC2_kiem_CHI_DOC_khong_ghi_dong_nao(kho_san, mau, da_day, tmp_path):
    moi = tmp_path / "moi"
    shutil.copytree(mau, moi)
    p = moi / D.TEP_BAO_CAO["thang"]
    d = json.loads(p.read_text(encoding="utf-8"))
    d["ngay"] = "2026-01-02"                                   # nội dung khác ⇒ vân tay mới ⇒ kế hoạch thêm 1
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    truoc = _dem(kho_san["kho"])
    r = _chay11(kho_san, moi, "--kiem")
    assert r.returncode == 0 and "KẾ HOẠCH · vòng sẽ THÊM                                     1" in r.stdout, r.stdout
    assert _dem(kho_san["kho"]) == truoc


@pytest.mark.parametrize("ten,pha", [
    ("khoa_la_trong_thang", lambda d: d["thang"][0].update({"noi_dung_gd": "x"})),
    ("khoa_la_sau_trong_dap_an", lambda d: d["thang"][0]["dap_an"]["o"].update({"dien_giai": "x"})),
    ("chuoi_dai_mang_noi_dung", lambda d: d["thang"][0].update({"chuoi": "A" * 301})),
    ("kieu_la", lambda d: d["thang"][0]["ac4"].update({"lot": ["x"]})),
])
def test_AC1_khoa_LA_hay_noi_dung_thi_TU_CHOI_ca_luot_0_dong(kho_san, mau, da_day, tmp_path, ten, pha):
    moi = tmp_path / ten
    shutil.copytree(mau, moi)
    p = moi / D.TEP_BAO_CAO["thang"]
    d = json.loads(p.read_text(encoding="utf-8"))
    d["ngay"] = "2026-02-03"                                   # vân tay mới — nếu lọt thì SẼ thêm dòng
    pha(d)
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    truoc = _dem(kho_san["kho"])
    r = _chay11(kho_san, moi, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    assert r.returncode == 1 and "KẾT: ĐỎ" in r.stdout and "⛔ TỪ CHỐI docs/ITL/06_Agent/thang/REPORT_THANG.json" in r.stdout
    assert H.muc_do(r.stdout) == {"tệp bị TỪ CHỐI (khoá lạ · hỏng · nhãn lạ; đếm)"}, r.stdout
    assert _dem(kho_san["kho"]) == truoc, "khoá lạ ⇒ CẢ LƯỢT ⛔ ghi"


def test_AC1_nhat_ky_mang_khoa_noi_dung_thi_TU_CHOI(kho_san, mau, da_day, tmp_path):
    moi = tmp_path / "nk"
    shutil.copytree(mau, moi)
    p = sorted((moi / D.TM_NHAT_KY).glob("*_thang_*.json"))[0]
    d = json.loads(p.read_text(encoding="utf-8"))
    d["goi"][0]["tra_loi"] = "phản hồi mô hình"
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    truoc = _dem(kho_san["kho"])
    r = _chay11(kho_san, moi, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    assert r.returncode == 1 and "khoá LẠ `tra_loi`" in r.stdout, r.stdout
    assert _dem(kho_san["kho"]) == truoc


def test_AC2_tap_RONG_la_DO__D3(kho_san, tmp_path):
    r = _chay11(kho_san, tmp_path, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    assert r.returncode == 1 and "[ĐỎ] tệp tìm thấy ≠ 0 (Đ3)" in r.stdout, r.stdout


@pytest.mark.parametrize("args,env", [
    (("--nguoi-day", "nguoi.thu"), {}),                                  # thiếu FLS_CHO_GHI_THAT
    (("--nguoi-day", "a@b.vn"), {"FLS_CHO_GHI_THAT": "1"}),              # email
    (("--nguoi-day", ""), {"FLS_CHO_GHI_THAT": "1"}),
    (("--la",), {}),
])
def test_AC2_tham_so_xau_exit_2_va_KHONG_doc_bi_mat(kho_san, tmp_path, args, env):
    gl = kho_san["gia"]["gcloud_log"]
    truoc = gl.read_text(encoding="utf-8") if gl.exists() else ""
    r = _chay11(kho_san, tmp_path, *args, env_them=env)
    assert r.returncode == 2, r.stdout + r.stderr
    assert (gl.read_text(encoding="utf-8") if gl.exists() else "") == truoc


# ══ AC-4 · màn qua cổng IAP + /login (⛔ tuyến mới bỏ qua cổng) ══════════════════════════════════════════════════
def test_AC4_tuyen_agent_KHONG_phien_thi_401_303_va_CUA_KHONG_bi_cham(cong_chay):
    import tests.staging.test_cong_iap as T
    p, cong, cua = cong_chay()
    jwt = T.ky(T.than_dung())
    for duong in ("/api/fls/v1/agent/vong", "/api/fls/v1/agent/vong/1"):
        ma, than, _ = T._goi(cong, duong, {T.C.HEADER_IAP: jwt, "Authorization": "Bearer the-fls"})
        assert ma == 401 and json.loads(than)["error"]["code"] == "FLS-CHUA-DANG-NHAP", (duong, ma)
        assert T._goi(cong, duong)[0] == 403, "⛔ JWT IAP ⇒ 403"
    ma, _, hd = T._goi(cong, "/man_agent.js", {T.C.HEADER_IAP: jwt})
    assert ma == 303 and hd["Location"] == "/login"
    assert cua.thay == [], cua.thay
    ma, _, hd = T._dang_nhap(cong, jwt)
    ck, _ = T._cookie(hd)
    assert T._goi(cong, "/api/fls/v1/agent/vong", {T.C.HEADER_IAP: jwt, "Cookie": ck})[0] == 207
    assert [x[1] for x in cua.thay] == ["/api/fls/v1/agent/vong"]


# ══ AC-3 · màn: cửa THẬT đọc kho scratch bằng vai fls_doc + Chromium headless ═══════════════════════════════════
@contextlib.contextmanager
def _may(dsn: str):
    from fls.api import cua, the
    from fls.web.phuc_vu import lam_nguoi_phuc_vu
    from tests.web.than_sinh import than_sinh
    khoa = "khoa-thu-man-ket-qua-agent-dai-hon-ba-muoi-hai-ky-tu-ok"
    cu = os.environ.get(the.BIEN_KHOA)
    os.environ[the.BIEN_KHOA] = khoa

    @contextlib.contextmanager
    def mo_doc():
        c = psycopg.connect(dsn, autocommit=True)
        try:
            yield c
        finally:
            c.close()

    tok = the.dong_the({"sub": "nguoi.xem@vi-du.invalid", "exp": int(time.time()) + 600, "vai": ["ke_toan"]},
                       khoa.encode())
    m = cua.dung_may(mo_doc, cong=0, phuc_vu_tep=lam_nguoi_phuc_vu(
        {"the": tok, "actor": "nguoi.xem@vi-du.invalid", "cho_ghi": False}, than_sinh=than_sinh()))
    m.tok = tok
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


KB = r"""
const { chromium } = require('playwright');
(async () => {
  const goc = process.env.GOC, anh = process.env.ANH_DIR || '';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: anh ? 2 : 1 });
  const loi = [];
  p.on('pageerror', e => loi.push(String(e)));
  const chup = async ten => { if (anh) await p.screenshot({ path: anh + '/' + ten + '.png', fullPage: true }); };
  const kq = { loi };
  await p.goto(goc + '/');
  await p.click('button[data-s="man-agent"]');
  await p.waitForSelector('#ds-agent tr[data-vong]');
  kq.ds = await p.$$eval('#ds-agent tbody tr', rs => rs.map(r => [...r.querySelectorAll('td')].map(t => t.textContent.trim())));
  kq.tieu_de = await p.$$eval('#ds-agent thead th', t => t.map(x => x.textContent.trim()));
  await chup('agent_1_danh_sach');
  const khoi = async () => p.$$eval('#ct-agent [data-khoi]', k => k.map(x => x.dataset.khoi));
  const txt = async s => p.$$eval(s, k => k.map(x => x.textContent.replace(/\s+/g, ' ').trim()));
  const mo = async (i, ten) => {
    await p.click('#ds-agent tbody tr:nth-child(' + i + ') a[data-vong]');
    await p.waitForSelector('#ct-agent [data-khoi="goi"]');
    const r = { khoi: await khoi(), ly_do: await txt('#ct-agent [data-khoi="ly-do"] li'),
      bang: await p.$$eval('#ct-agent [data-khoi] table', ts => ts.map(t => ({
        th: [...t.querySelectorAll('thead th')].map(x => x.textContent.trim()),
        td: [...t.querySelectorAll('tbody tr')].map(r => [...r.querySelectorAll('td')].map(x => x.textContent.trim())) }))),
      o_trong_crit: await p.$$eval('#ct-agent .chip.crit', c => c.filter(x => !x.textContent.trim()).length),
      nhan_dem: await txt('#ct-agent [data-khoi="nhan-dem"]') };
    await chup('agent_' + ten);
    return r;
  };
  const n = kq.ds.length;
  kq.ct = {};
  for (let i = 1; i <= n; i++) {
    const loai = kq.ds[i - 1][1], ket = kq.ds[i - 1][2];
    kq.ct[loai + '|' + ket] = await mo(i, (i + 1) + '_' + ['vong_that','ma_tran','thang'][['Vòng thật (chuỗi 4 agent)','Ma trận mô hình','Bộ thử theo tháng'].indexOf(loai)] + '_' + (ket === 'ĐẠT' ? 'dat' : ket === 'ĐỎ' ? 'do' : 'nk'));
  }
  console.log(JSON.stringify(kq));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def _chay_kb(cong: int, anh_dir: str = "") -> dict:
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    env = dict(os.environ, NODE_PATH=npm, GOC=f"http://127.0.0.1:{cong}", ANH_DIR=anh_dir)
    r = subprocess.run([NODE, "-e", KB], capture_output=True, text=True, encoding="utf-8", env=env, timeout=180)
    assert r.returncode == 0, f"⛔ playwright NỔ:\n{r.stdout}\n{r.stderr}"
    return json.loads(r.stdout.strip().splitlines()[-1])


@can_node
def test_AC3_man_danh_sach_va_4_khoi_chi_tiet_DO_co_ten(kho_san, da_day):
    with _may(_dsn("fls_doc", kho_san["kho"])) as m:
        kq = _chay_kb(m.server_address[1], os.environ.get("KQA_ANH_DIR", ""))
    assert kq["loi"] == [], kq["loi"]
    assert kq["tieu_de"][:5] == ["Thời điểm chạy (UTC)", "Loại", "KẾT", "Mô hình", "USD THẬT"]
    assert len(kq["ds"]) == 4, kq["ds"]
    loai_ket = sorted((r[1], r[2]) for r in kq["ds"])
    assert loai_ket == [("Bộ thử theo tháng", "ĐẠT"), ("Bộ thử theo tháng", "ĐỎ"), ("Ma trận mô hình", "ĐẠT"),
                        ("Vòng thật (chuỗi 4 agent)", "ĐỎ")], loai_ket
    gia = [r for r in kq["ds"] if r[3] == "GIẢ"]
    assert gia and all(r[4] == "GIẢ — ⛔ tiền" for r in gia), "GIẢ ⛔ mang nhãn tiền THẬT"
    # ⓐ vòng thật — chuỗi 4 agent + G0; ĐỎ có tên
    vt = kq["ct"]["Vòng thật (chuỗi 4 agent)|ĐỎ"]
    assert {"dau", "ly-do", "chuoi", "g0", "goi"} <= set(vt["khoi"]), vt["khoi"]
    assert any("thiếu ANTHROPIC_API_KEY" in x for x in vt["ly_do"]), vt["ly_do"]
    chuoi = next(b for b in vt["bang"] if "A4: agent ĐẠT/tổng" in b["th"])
    assert chuoi["td"][0][:4] == ["GIẢ · tập nhỏ", "4/4", "557/557", "74/74"], chuoi["td"]
    g0 = next(b for b in vt["bang"] if "Phải-để-người bị nối" in b["th"])
    assert g0["td"][0][:4] == ["GIẢ · tập nhỏ", "12", "6", "0"], g0["td"]
    # ⓑ ma trận — mô hình × bể
    mt = kq["ct"]["Ma trận mô hình|ĐẠT"]
    bmt = next(b for b in mt["bang"] if "Nối ĐÚNG" in b["th"])
    assert sorted(r[0] for r in bmt["td"]) == ["anthropic/claude-opus-5.5", "anthropic/claude-sonnet-5.5"]
    assert all(r[1] == "dung" and r[3] == "6" and r[4] == "0" for r in bmt["td"]), bmt["td"]
    # ⓒ theo tháng — + nhãn ĐẾM GÌ
    th = kq["ct"]["Bộ thử theo tháng|ĐẠT"]
    bth = next(b for b in th["bang"] if "Ô KHỚP/ô so" in b["th"])
    assert bth["td"][0][0] == "2025-03" and bth["td"][0][3:6] == ["4/4", "0/4", "2/28"], bth["td"]
    assert th["nhan_dem"] and "Ô KHỚP/ô so:" in th["nhan_dem"][0] and "Ô máy ⛔ trả lời:" in th["nhan_dem"][0]
    # ⓓ lời gọi — bảng + tổng theo mô hình/agent/skill
    goi = next(b for b in mt["bang"] if "stop_reason" in b["th"])
    assert len(goi["td"]) == 4
    tong = [b for b in mt["bang"] if b["th"] == ["Khoá", "Lời", "Token vào", "Token ra", "Giây", "USD"]]
    assert len(tong) == 4 and sorted(r[0] for r in tong[0]["td"]) == ["anthropic/claude-opus-5.5", "anthropic/claude-sonnet-5.5"]
    # vòng CHỈ từ nhật ký (VuotTran) — ĐỎ có tên
    nk = kq["ct"]["Bộ thử theo tháng|ĐỎ"]
    assert "chi-nhat-ky" in nk["khoi"] and any("VuotTran" in x for x in nk["ly_do"])
    for v in kq["ct"].values():
        assert v["o_trong_crit"] == 0, "⛔ ô lỗi trống"


def test_AC3_tuyen_CHI_DOC_400_404_run_id_va_KHONG_POST(kho_san, da_day):
    import http.client
    with _may(_dsn("fls_doc", kho_san["kho"])) as m:
        def goi(ph, duong):
            c = http.client.HTTPConnection("127.0.0.1", m.server_address[1], timeout=20)
            c.request(ph, "/api/fls/v1" + duong, body=b"{}" if ph == "POST" else None,
                      headers={"Authorization": "Bearer " + m.tok, "Content-Type": "application/json"})
            r = c.getresponse()
            b = r.read()
            c.close()
            return r.status, json.loads(b or b"{}")
        ma, d = goi("GET", "/agent/vong")
        assert ma == 200 and len(d["data"]["vong"]) >= 4 and "chi_so" not in d["data"]["vong"][0]
        vid = d["data"]["vong"][0]["vong_id"]
        ma, d1 = goi("GET", f"/agent/vong/{vid}")
        assert ma == 200 and set(d1["data"]["tong_goi"]) == {"mo_hinh", "agent", "skill", "nguon_usd"}
        assert goi("GET", "/agent/vong/abc")[0] == 400
        assert goi("GET", "/agent/vong/999999999")[0] == 404
        assert goi("GET", "/agent/vong?run_id=1")[0] == 400
        assert goi("POST", "/agent/vong")[0] in (404, 405), "⛔ tuyến GHI nào cho sổ agent ở cửa"


@can_node
def test_AC3_kho_RONG_thi_man_noi_RO_chua_co_vong(tmp_path):
    """Đ3: sổ rỗng ⇒ trạng thái RỖNG có chữ (⛔ bảng trống im lặng). Kho riêng, chỉ di trú."""
    kho = f"fls_kqa_rong_{os.getpid()}"
    H.chay_quan_tri(f"DROP DATABASE IF EXISTS {kho}")
    H.chay_quan_tri(f"CREATE DATABASE {kho} OWNER fls")
    try:
        dsn = f"postgresql://fls:fls@127.0.0.1:{H.cong_pg()}/{kho}"
        r = subprocess.run([sys.executable, "-m", "fls.db.pg_migrate"], cwd=GOC, capture_output=True, text=True,
                           env=dict(os.environ, PG_DSN=dsn), timeout=180)
        assert r.returncode == 0, r.stdout + r.stderr
        with psycopg.connect(dsn, autocommit=True) as c:
            assert c.execute("SELECT count(*) FROM fls_agent_vong").fetchone()[0] == 0
        with _may(dsn + "?options=-c%20default_transaction_read_only%3Don") as m:   # cửa đòi kết nối CHỈ ĐỌC
            kb = r"""
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto(process.env.GOC + '/'); await p.click('button[data-s="man-agent"]');
  await p.waitForSelector('#ds-agent .tt-rong, #ds-agent .tt-loi');
  console.log(JSON.stringify({ t: await p.$eval('#ds-agent', x => x.textContent.replace(/\s+/g, ' ').trim()) }));
  await b.close(); })().catch(e => { console.error(e); process.exit(1); });"""
            npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
            r = subprocess.run([NODE, "-e", kb], capture_output=True, text=True, encoding="utf-8", timeout=120,
                               env=dict(os.environ, NODE_PATH=npm, GOC=f"http://127.0.0.1:{m.server_address[1]}"))
        assert r.returncode == 0, r.stderr
        t = json.loads(r.stdout.strip().splitlines()[-1])["t"]
        assert "Kho ⛔ có vòng chạy agent nào" in t and "LỖI" not in t, t
    finally:
        H.chay_quan_tri(f"DROP DATABASE IF EXISTS {kho} WITH (FORCE)")


# ── mong HAI CHIỀU — gọi thẳng `chay` (cùng kho, vai fls_ghi) với một hỏng cài vào ──────────────────────────────
@pytest.mark.parametrize("ten", ["ghi_THEM_thua", "ghi_THIEU_loi_goi", "ke_hoach_noi_doi"])
def test_AC2_bao_cao_DO_HAI_CHIEU_khi_ghi_lech_mong(kho_san, mau, da_day, tmp_path, monkeypatch, capsys, ten):
    moi = tmp_path / ten
    shutil.copytree(mau, moi)
    p = moi / D.TEP_BAO_CAO["ma_tran"]
    d = json.loads(p.read_text(encoding="utf-8"))
    d["ngay"] = {"ghi_THEM_thua": "2026-03-01", "ghi_THIEU_loi_goi": "2026-03-02", "ke_hoach_noi_doi": "2026-03-03"}[ten]
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    goc_ghi = D.ghi
    if ten == "ghi_THEM_thua":
        def ghi(conn, kh, actor, ngon):
            n = goc_ghi(conn, kh, actor, ngon)
            kh2 = {"vong": [dict(kh["vong"][0], van_tay=kh["vong"][0]["van_tay"] + "-x")], "goi": []}
            goc_ghi(conn, kh2, actor, ngon)                    # một dòng LẠ ⇒ kho thêm 1 nhiều hơn mong
            return n
        monkeypatch.setattr(D, "ghi", ghi)
    elif ten == "ghi_THIEU_loi_goi":
        q = sorted((moi / D.TM_NHAT_KY).glob("*_thang_*.json"))[0]     # nhật ký mới ⇒ kế hoạch THÊM 3 lời
        x = json.loads(q.read_text(encoding="utf-8"))
        x["loi"] = "VuotTran: lượt khác"
        q.write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")
        monkeypatch.setattr(D, "ghi", lambda conn, kh, a, n: goc_ghi(conn, dict(kh, goi=[]), a, n))
    else:
        goc_kh = D.ke_hoach
        monkeypatch.setattr(D, "ke_hoach", lambda conn, kh: dict(goc_kh(conn, kh), vong_them=99))
    rc = D.chay(moi, _dsn("fls_ghi", kho_san["kho"]), kiem=False, actor="nguoi.thu", ngon_ma="abc1234", vai_mong="fls_ghi")
    out = capsys.readouterr().out
    assert rc == 1 and "KẾT: ĐỎ" in out, out
    do = H.muc_do(out)
    mong = {"ghi_THEM_thua": {"vòng · THÊM (đo kho trước→sau)"},
            "ghi_THIEU_loi_goi": {"lời gọi · THÊM (đo kho trước→sau)", "lời gọi · TRÙNG bỏ qua (RETURNING rỗng)"},
            "ke_hoach_noi_doi": {"vòng · THÊM (đo kho trước→sau)"}}[ten]
    assert do == mong, out


def test_AC2_vai_KHAC_fls_ghi_thi_DO(kho_san, mau, da_day, capsys):
    rc = D.chay(mau, _dsn("fls_doc", kho_san["kho"]), kiem=True, actor="k", ngon_ma="abc1234", vai_mong="fls_ghi")
    assert rc == 1 and "vai nối kho" in H.muc_do(capsys.readouterr().out)


# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ══ VÒNG SỬA SAU R1 `KQ-385` ═════════════════════════════════════════════════════════════════════════════════════
# R1 phá bằng 12 đột biến KHÁC bảng Dev: bài vòng đầu bắt 1, 11 sống sống (`KQWEB-R1-08`). Từng nhánh dưới đây có bài canh
# riêng; mỗi bài đã được chứng minh ĐỎ bằng đột biến (BG-384 §"Vòng sửa sau R1") — phá nguồn, chạy, xem cắn, trả nguyên.
# Hai loại bài: (a) ĐƠN VỊ trên `D.doc_tat_ca` (không kho, không mạng — chính xác, nhanh); (b) kho scratch + Chromium.
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def _nk(goc: Path, nhan: str) -> Path:
    """Tệp nhật ký theo nhãn (`fleet_ma_tran_openrouter` · `thang_2025-03`)."""
    ds = sorted((goc / D.TM_NHAT_KY).glob(f"*_{nhan}.json"))
    assert len(ds) == 1, (nhan, ds)                              # Đ5: mẫu khớp 0 hay ≥ 2 ⇒ ĐỎ
    return ds[0]


def _duong_tep(goc: Path, loai: str) -> Path:
    return _nk(goc, loai[3:]) if loai.startswith("nk:") else goc / D.TEP_BAO_CAO[loai]


def _sua(goc: Path, loai: str, f) -> None:
    p = _duong_tep(goc, loai)
    d = json.loads(p.read_text(encoding="utf-8"))
    f(d)
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")        # cho NaN/Infinity (⛔ allow_nan=False)


def _ban_sao_sach(mau: Path, ra: Path, ten: str) -> Path:
    moi = ra / ten
    shutil.copytree(mau, moi)
    kh = D.doc_tat_ca(moi)             # Đ3: nền SẠCH phải KHÔNG rỗng — nếu không, "0 tệp bị từ chối" là xanh trên tập rỗng
    assert (len(kh["vong"]), len(kh["goi"]), kh["tim_thay"], kh["tu_choi"]) == (4, 7, 5, []), kh["tu_choi"]
    return moi


# ── R1-02 · tầng GIÁ TRỊ: email / số TK ở trường ĐƯỢC PHÉP ⇒ TỪ CHỐI (R1 đo: lọt 12/12) ────────────────────────────
EMAIL, DAY9 = "GIÁ TRỊ giống EMAIL", "GIÁ TRỊ có dãy ≥ 9 chữ số"
SO_LON, KHONG_HUU_HAN = "SỐ ≥ 10⁸", "SỐ ⛔ hữu hạn"
_CA_NHAY = [
    # (id, tệp, hàm cài, đoạn lời TỪ CHỐI mong, giá trị cài — ⛔ được lọt vào BÁO CÁO; "" = không có giá trị nhạy để rò)
    ("email__that_loi_api", "vong_that", lambda d: d["that"].update(loi_api="nguoi.dung@vi-du.vn"), EMAIL, "nguoi.dung@vi-du.vn"),
    ("so_tk__thang__vi_sao", "thang", lambda d: d.update(_vi_sao="CK TK 123456789012"), DAY9, "123456789012"),
    ("so_tk__nhat_ky_request_id", "nk:fleet_ma_tran_openrouter", lambda d: d["goi"][0].update(request_id="123456789012"), DAY9, "123456789012"),
    ("so_tk__nhat_ky_agent", "nk:fleet_ma_tran_openrouter", lambda d: d["goi"][0].update(agent="9704123456789"), DAY9, "9704123456789"),
    ("email__nhat_ky_loi", "nk:thang_2025-03", lambda d: d.update(loi="a.b@vi-du.vn"), EMAIL, "a.b@vi-du.vn"),
    ("email__muc1_be", "vong_that", lambda d: d.update(be="x.y@vi-du.vn"), EMAIL, "x.y@vi-du.vn"),
    ("email__muc2_gia_chuoi_dung_o", "vong_that", lambda d: d["gia"]["chuoi"].update(dung_o="x.y@vi-du.vn"), EMAIL, "x.y@vi-du.vn"),
    ("email__muc3_gia_chuoi_g0_be", "vong_that", lambda d: d["gia"]["chuoi"].setdefault("g0", {}).update(be="x.y@vi-du.vn"), EMAIL, "x.y@vi-du.vn"),
    ("khoa_dong_ma_o_toan_so", "thang", lambda d: d["thang"][0]["o_chep_thang"]["do"].update({"123456789012": 1}), "khoá động <ẩn>", "123456789012"),
    ("khoa_dong_mo_hinh_toan_so", "ma_tran", lambda d: d["nhat_ky"]["theo_mo_hinh"].update({"123456789012": {"so_goi": 1}}), "khoá động <ẩn>", "123456789012"),
    ("khoa_dong_be_toan_so", "vong_that", lambda d: d["gia"].setdefault("be", {}).update({"123456789": {}}), "khoá động <ẩn>", "123456789"),
    ("khoa_LA_email_khong_in_khoa", "thang", lambda d: d["thang"][0]["o_chep_thang"]["do"].update({"a.b@vi-du.vn": 1}), "khoá LẠ <ẩn>", "a.b@vi-du.vn"),
    ("van_tay_KHONG_hex_van_bi_quet", "thang", lambda d: d["thang"][0]["van_tay"].update(dap_an="TK 123456789012"), DAY9, "123456789012"),
    ("so_12_chu_so__truong_SO", "ma_tran", lambda d: d["nhat_ky"].update(token_vao=123456789012), SO_LON, "123456789012"),
    ("so_9_chu_so__truong_SO_bien", "ma_tran", lambda d: d.update(tran_usd=123456789), SO_LON, "123456789"),
    ("NaN__truong_SO", "nk:fleet_ma_tran_openrouter", lambda d: d["goi"][0].update(giay=float("nan")), KHONG_HUU_HAN, ""),
    ("vo_cuc__truong_SO", "ma_tran", lambda d: d["nhat_ky"].update(token_vao=float("inf")), KHONG_HUU_HAN, ""),
]


@pytest.mark.parametrize("ten,loai,pha,mong,gia_tri", _CA_NHAY, ids=[c[0] for c in _CA_NHAY])
def test_R1_02_gia_tri_nhay_o_truong_DUOC_PHEP_thi_TU_CHOI_co_ten_khong_lo_gia_tri(mau, tmp_path, ten, loai, pha, mong, gia_tri):
    moi = _ban_sao_sach(mau, tmp_path, ten)
    _sua(moi, loai, pha)
    tc = D.doc_tat_ca(moi)["tu_choi"]
    assert len(tc) == 1 and mong in tc[0], tc                  # đúng MỘT tệp bị từ chối, đúng LÝ DO (⛔ tên lỗi khác)
    assert not gia_tri or gia_tri not in tc[0], "⛔ BÁO CÁO (được chép lại cho Dev) lộ chính thứ đang chặn"


_CA_SACH = [
    # (id, tệp, hàm cài) — đối chứng DƯƠNG: thứ HỢP LỆ mà luật quét có thể chặn nhầm
    ("van_tay_hex_64_co_day_10_chu_so", "thang", lambda d: d["thang"][0]["van_tay"].update(dap_an="0123456789" * 6 + "abcd")),
    ("checksum_hex_toan_chu_so", "ma_tran", lambda d: d.update(checksum_prompt="1234567890123456")),
    ("van_tay_yeu_cau_hex_toan_chu_so", "nk:fleet_ma_tran_openrouter", lambda d: d["goi"][0].update(van_tay_yeu_cau="1234567890123456")),
    ("request_id_OpenRouter_gen_epoch", "nk:fleet_ma_tran_openrouter", lambda d: d["goi"][0].update(request_id="gen-1731234567-AbCdEfGhIjKl")),
    ("so_dem_va_USD_binh_thuong", "nk:thang_2025-03", lambda d: (d["tong"].update(token_vao=99_999_999), d["goi"][0].update(chi_phi_usd=1234.5))),
]


@pytest.mark.parametrize("ten,loai,pha", _CA_SACH, ids=[c[0] for c in _CA_SACH])
def test_R1_02_doi_chung_DUONG_thu_hop_le_KHONG_bi_chan_nham(mau, tmp_path, ten, loai, pha):
    moi = _ban_sao_sach(mau, tmp_path, ten)
    _sua(moi, loai, pha)
    kh = D.doc_tat_ca(moi)
    assert kh["tu_choi"] == [] and (len(kh["vong"]), len(kh["goi"])) == (4, 7), kh["tu_choi"]


def test_R1_02_bao_cao_THAT_da_commit_trong_repo_KHONG_bi_chan_nham():
    """Dữ liệu THẬT đã commit (`REPORT_THANG.json` · `REPORT_GIA_THAT.json` — chạy thật của công cụ) qua tầng giá trị."""
    kh = D.doc_tat_ca(GOC)
    assert kh["tim_thay"] >= 2, "Đ3: tập rỗng — ⛔ có báo cáo thật nào để đối chứng"
    assert kh["tu_choi"] == [] and len(kh["vong"]) >= 2, kh["tu_choi"]


def test_R1_02_day_that_gia_tri_nhay_exit_1_kho_dung_yen_BAO_CAO_khong_lo_gia_tri(kho_san, mau, da_day, tmp_path):
    moi = tmp_path / "day_nhay"
    shutil.copytree(mau, moi)
    _sua(moi, "ma_tran", lambda d: d.update(ngay="2026-05-05"))               # tệp TỐT, vân tay MỚI (⛔ để lọt qua vì trùng)
    _sua(moi, "thang", lambda d: d.update(_vi_sao="CK TK 123456789012"))     # tệp NHIỄM — cài ở trường được phép
    truoc = _dem(kho_san["kho"])
    r = _chay11(kho_san, moi, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    assert r.returncode == 1 and DAY9 in r.stdout, r.stdout + r.stderr
    assert "123456789012" not in r.stdout + r.stderr
    assert _dem(kho_san["kho"]) == truoc, "tệp nhiễm ⇒ CẢ LƯỢT ⛔ ghi (kể cả tệp tốt mới)"


# ── R1-08 (nhánh sống sót) · khoá động · kiểu SỐ · khoá bắt buộc ─────────────────────────────────────────────────────
_KHOA_DONG_LA = [
    ("ma_o", "thang", lambda d: d["thang"][0]["o_chep_thang"]["do"].update({"Nguyen Van A": 1})),
    ("mo_hinh", "ma_tran", lambda d: d["nhat_ky"]["theo_mo_hinh"].update({"Nguyen Van A": {"so_goi": 1}})),
    ("be", "vong_that", lambda d: d["gia"].setdefault("be", {}).update({"Nguyen Van A": {}})),
    ("agent", "vong_that", lambda d: d.setdefault("mo_hinh", {}).update({"Nguyen Van A": "x"})),
    ("khoi", "thang", lambda d: d["thang"][0]["dap_an"]["o_theo_khoi"].update({"Nguyen Van A": {}})),
    ("nguon", "ma_tran", lambda d: d["nhat_ky"]["usd_theo_nguon"].update({"XANH": 1})),
]


@pytest.mark.parametrize("ten,loai,pha", _KHOA_DONG_LA, ids=[c[0] for c in _KHOA_DONG_LA])
def test_R1_08_khoa_DONG_la_khong_khop_mau_thi_TU_CHOI(mau, tmp_path, ten, loai, pha):
    """N3: `*ma_o` (và 5 họ khoá động khác) nhận MỌI chuỗi ⇒ khoá mang chữ tự do lọt. Khoá dùng dấu cách ⇒ chỉ MẪU chặn."""
    moi = _ban_sao_sach(mau, tmp_path, "kd_" + ten)
    _sua(moi, loai, pha)
    tc = D.doc_tat_ca(moi)["tu_choi"]
    assert len(tc) == 1 and "khoá LẠ" in tc[0], tc


def test_R1_08_truong_SO_nhan_chuoi_thi_TU_CHOI(mau, tmp_path):
    """N4: trường SỐ nhận chuỗi `"12"` ⇒ chữ tự do vào cột số."""
    moi = _ban_sao_sach(mau, tmp_path, "so_chuoi")
    _sua(moi, "ma_tran", lambda d: d["nhat_ky"].update(so_goi="12"))
    tc = D.doc_tat_ca(moi)["tu_choi"]
    assert len(tc) == 1 and "mong SỐ, gặp str" in tc[0], tc


_THIEU = [
    ("vong_that_thieu_gia", "vong_that", lambda d: d.pop("gia"), "thiếu khoá bắt buộc ['gia']"),
    ("ma_tran_thieu_nhat_ky", "ma_tran", lambda d: d.pop("nhat_ky"), "thiếu khoá bắt buộc ['nhat_ky']"),   # `cham` dùng `.get` ⇒ ⛔ KeyError cứu
    ("thang_thieu_che_do", "thang", lambda d: d.pop("che_do"), "thiếu khoá bắt buộc ['che_do']"),
    ("nhat_ky_thieu_tong", "nk:thang_2025-03", lambda d: d.pop("tong"), "thiếu `tong`/`goi` hay 0 lời gọi"),
]


@pytest.mark.parametrize("ten,loai,pha,mong", _THIEU, ids=[c[0] for c in _THIEU])
def test_R1_08_thieu_khoa_BAT_BUOC_thi_TU_CHOI_dung_ten_lieu(mau, tmp_path, ten, loai, pha, mong):
    """N12: `BAT_BUOC` rỗng ⇒ báo cáo thiếu khoá vẫn lọt (ma trận thiếu `nhat_ky` ⇒ vòng không tiền) hay nổ `KeyError` MÙ TÊN."""
    moi = _ban_sao_sach(mau, tmp_path, ten)
    _sua(moi, loai, pha)
    tc = D.doc_tat_ca(moi)["tu_choi"]
    assert len(tc) == 1 and mong in tc[0] and "KeyError" not in tc[0], tc


# ── R1-08 N9/N2 · tiền: tổng NHIỀU tháng + THẬT ≠ ƯỚC ≠ 0 (mẫu vòng đầu: 1 tháng, ƯỚC = 0 — hoán nhãn ⛔ ai thấy) ─────
def _thang_3_thang(d: dict) -> None:
    """3 tháng, mỗi tháng THẬT ≠ ƯỚC ≠ 0 và khác nhau (luỹ thừa 2 ⇒ cộng nhị phân CHÍNH XÁC): tổng THẬT 0,6875 · ƯỚC 0,34375 · 6 lời."""
    m1 = d["thang"][0]
    m2, m3 = copy.deepcopy(m1), copy.deepcopy(m1)
    cp = lambda n, th, uoc: {"so_goi": n, "chi_phi_usd": th + uoc, "usd_theo_nguon": {"THẬT": th, "ƯỚC": uoc}}
    m1["chi_phi"] = cp(3, 0.5, 0.25)
    m2.update(thang="2025-04", chuoi="DỪNG: A3", chi_phi=cp(2, 0.125, 0.0625))
    m3.update(thang="2025-05", chi_phi=cp(1, 0.0625, 0.03125))
    m3["dap_an"]["dong"].update(ghep=0, khop=0, mau_so=0)                   # mẫu số 0 — màn PHẢI nói "⛔ đo được", ⛔ "0/0"
    m3["dap_an"]["o"].update(so=0, KHOP=0)
    d["thang"] = [m1, m2, m3]
    d["che_do"] = "that"


def test_R1_08_tong_tien_nhieu_thang_la_TONG_va_THAT_khac_UOC(mau, tmp_path):
    moi = _ban_sao_sach(mau, tmp_path, "3_thang")
    _sua(moi, "thang", _thang_3_thang)
    kh = D.doc_tat_ca(moi)
    v = next(x for x in kh["vong"] if x["tep_nguon"] == "REPORT_THANG.json")
    assert kh["tu_choi"] == [] and v["che_do"] == "that" and v["ket"] == "ĐỎ", (kh["tu_choi"], v["ket"])
    assert (v["so_goi"], v["usd_that"], v["usd_uoc"]) == (6, 0.6875, 0.34375), \
        "tổng 3 tháng; THẬT 0,6875 ≠ ƯỚC 0,34375 (⛔ tháng cuối 0,0625 · ⛔ hoán nhãn)"


def test_R1_08_che_do_GIA_thi_tien_bang_0_du_bao_cao_co_so(mau, tmp_path):
    """Nhánh đối: chế độ GIẢ ⇒ (0, 0) dù `usd_theo_nguon` có số (bia `OR-THAT-01`)."""
    moi = _ban_sao_sach(mau, tmp_path, "gia_co_so")

    def pha(d):
        _thang_3_thang(d)
        d["che_do"] = "gia"
    _sua(moi, "thang", pha)
    v = next(x for x in D.doc_tat_ca(moi)["vong"] if x["tep_nguon"] == "REPORT_THANG.json")
    assert (v["che_do"], v["usd_that"], v["usd_uoc"], v["so_goi"]) == ("gia", 0.0, 0.0, 6), v


# ── R1-08 N5 · tệp hỏng + tệp tốt MỚI ⇒ kho +0 (bài vòng đầu xanh vì tệp tốt toàn TRÙNG — Đ3) ─────────────────────────
def test_R1_08_tep_hong_cung_tep_tot_MOI_thi_kho_dung_yen(kho_san, mau, da_day, tmp_path):
    tot = tmp_path / "chi_tot"
    shutil.copytree(mau, tot)
    _sua(tot, "ma_tran", lambda d: d.update(ngay="2026-04-04"))               # tệp TỐT, vân tay MỚI
    r0 = _chay11(kho_san, tot, "--kiem")
    assert r0.returncode == 0 and re.search(r"KẾ HOẠCH · vòng sẽ THÊM\s+1\b", r0.stdout), \
        "Đ3: tập MỚI ⛔ rỗng — nếu ghi được, kho PHẢI +1 (không thì bài 'kho +0' xanh trên tập rỗng)\n" + r0.stdout
    moi = tmp_path / "tot_va_hong"
    shutil.copytree(tot, moi)
    _sua(moi, "thang", lambda d: d["thang"][0].update(noi_dung_gd="x"))        # + MỘT tệp hỏng (khoá lạ)
    truoc = _dem(kho_san["kho"])
    r = _chay11(kho_san, moi, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    assert r.returncode == 1 and "⛔ TỪ CHỐI docs/ITL/06_Agent/thang/REPORT_THANG.json" in r.stdout, r.stdout
    assert _dem(kho_san["kho"]) == truoc, "có tệp bị từ chối ⇒ CẢ LƯỢT ⛔ ghi — kể cả tệp tốt MỚI"


# ── R1-01 · chạy lại vòng ⇒ nhật ký cũ ⛔ thành vòng mồ côi nhân USD ─────────────────────────────────────────────────
def _doi_bao_cao(mau: Path, ra: Path, them_giay: float) -> Path:
    """Báo cáo ma trận bị lượt chạy SAU ghi đè: tổng nhật ký trong báo cáo đổi ⇒ tệp nhật ký cũ (đã đẩy) ⛔ còn khớp."""
    shutil.copytree(mau, ra)
    _sua(ra, "ma_tran", lambda d: d["nhat_ky"].update(giay=round(d["nhat_ky"]["giay"] + them_giay, 3)))
    return ra


def _so(kho: str, sql: str) -> float:
    return float(H.chay_quan_tri(sql, kho))


def test_R1_01_chay_lai_bao_cao_doi_thi_nhat_ky_cu_KHONG_thanh_vong_mo_coi_nhan_USD(kho_san, mau, da_day, tmp_path):
    kho = kho_san["kho"]
    moi = _doi_bao_cao(mau, tmp_path / "doi", 1.5)
    n0 = _dem(kho)
    usd0 = _so(kho, "SELECT coalesce(sum(usd), 0) FROM fls_agent_goi")
    mc0 = _so(kho, "SELECT count(*) FROM fls_agent_vong WHERE chi_so ? 'nhan'")
    assert n0[1] >= 7 and mc0 >= 1, "Đ3: nền rỗng"
    r = _chay11(kho_san, moi, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    assert r.returncode == 0 and "KẾT: ĐẠT" in r.stdout, r.stdout + r.stderr
    assert _dem(kho) == (n0[0] + 1, n0[1]), "CHỈ báo cáo mới (+1 vòng) · 0 lời MỚI · ⛔ vòng mồ côi (trước: +2 vòng)"
    assert _so(kho, "SELECT coalesce(sum(usd), 0) FROM fls_agent_goi") == usd0, "Σ USD lời gọi ⛔ đổi"
    assert _so(kho, "SELECT count(*) FROM fls_agent_vong WHERE chi_so ? 'nhan'") == mc0, "⛔ vòng mồ côi mới"
    assert H.dong_bao_cao(r.stdout)["KẾ HOẠCH · vòng mồ côi THÊM mà 0 lời MỚI (nhân USD)"] == "ĐẠT"
    assert re.search(r"vòng CHỈ-nhật-ký BỎ vì lời ĐÃ ở kho dưới vòng khác \(đếm\)\s+1\s*$", r.stdout, re.M), r.stdout
    r2 = _chay11(kho_san, moi, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())          # chạy lại lần nữa: THÊM 0
    assert r2.returncode == 0 and _dem(kho) == (n0[0] + 1, n0[1]), r2.stdout


def test_R1_01_vong_mo_coi_CHINH_tep_do_day_truoc_van_la_TRUNG_khong_bi_bo(kho_san, mau, da_day, tmp_path):
    """Đối chứng: mồ côi đẩy từ trước (`thang ĐỎ` chỉ-nhật-ký của mẫu) chạy lại ⇒ TRÙNG, ⛔ BỎ (bỏ ⇒ số TRÙNG lệch)."""
    r = _chay11(kho_san, mau, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    assert r.returncode == 0 and "KẾT: ĐẠT" in r.stdout, r.stdout
    assert "[ĐẠT] vòng · TRÙNG bỏ qua (RETURNING rỗng)                      4  (mong 4)" in r.stdout, r.stdout
    assert re.search(r"vòng CHỈ-nhật-ký BỎ vì lời ĐÃ ở kho dưới vòng khác \(đếm\)\s+0\s*$", r.stdout, re.M), r.stdout


def test_R1_01_cong_mo_coi_DO_khi_viec_bo_hong__mong_0_do_doc_lap(kho_san, mau, da_day, tmp_path, monkeypatch, capsys):
    """Đ5: cổng `mồ côi THÊM mà 0 lời MỚI (mong 0)` phải CẮN khi `bo_mo_coi_da_day` hỏng — kế hoạch tự nhất quán (ghi đúng
    kế hoạch) nên BÁO CÁO vòng đầu vẫn ĐẠT; chỉ phép đo độc lập này thấy. `--kiem` ⇒ ⛔ ghi."""
    moi = _doi_bao_cao(mau, tmp_path / "doi2", 2.5)
    monkeypatch.setattr(D, "bo_mo_coi_da_day", lambda conn, kh: 0)
    truoc = _dem(kho_san["kho"])
    rc = D.chay(moi, _dsn("fls_ghi", kho_san["kho"]), kiem=True, actor="k", ngon_ma="abc1234", vai_mong="fls_ghi")
    out = capsys.readouterr().out
    assert rc == 1 and H.muc_do(out) == {"KẾ HOẠCH · vòng mồ côi THÊM mà 0 lời MỚI (nhân USD)"}, out
    assert _dem(kho_san["kho"]) == truoc


# ── (b) MÀN trên kho NHIỀU DẠNG — N1 thứ tự · N6 chip khai≠kho · N7 mẫu số 0 · N8 CHỈ NHẬT KÝ · N10 chip Chuỗi · R1-03 ───
def _mau_nhieu(mau: Path, ra: Path) -> Path:
    """Mẫu 2: 5 vòng thời điểm KHÁC nhau (thứ tự xác định) · tháng nhiều dạng · vòng CHỈ NHẬT KÝ sạch · báo cáo khai ≠ kho."""
    shutil.copytree(mau, ra)
    _sua(ra, "vong_that", lambda d: d.update(ngay="2026-11-01"))
    _sua(ra, "ma_tran", lambda d: d.update(ngay="2026-11-03"))
    _sua(ra, "thang", lambda d: (_thang_3_thang(d), d.update(ngay="2026-11-02")))
    tm = ra / D.TM_NHAT_KY
    nk_mt, nk_th = _nk(ra, "fleet_ma_tran_openrouter"), _nk(ra, "thang_2025-03")
    sach = json.loads(nk_th.read_text(encoding="utf-8"))
    sach.pop("loi")
    sach["tong"]["giay"] = round(sach["tong"]["giay"] + 7, 3)                    # tổng KHÁC ⇒ ⛔ khớp báo cáo nào
    (tm / "2026-11-15T101500Z_thang_2025-06.json").write_text(json.dumps(sach, ensure_ascii=False), encoding="utf-8")
    nk_mt.rename(tm / "2026-11-03T120000Z_fleet_ma_tran_openrouter.json")
    nk_th.rename(tm / "2026-11-20T080000Z_thang_2025-03.json")
    return ra


@pytest.fixture(scope="module")
def kho_nhieu(mt):
    """Kho scratch THỨ HAI (cùng cụm + vai của `mt`, đã qua bước 02) — nền cho bài màn đọc-chỉ, ⛔ đụng `kho_san`."""
    kho = f"fls_kqa_nhieu_{os.getpid()}"
    H.chay_quan_tri(f"DROP DATABASE IF EXISTS {kho}")
    H.chay_quan_tri(f"CREATE DATABASE {kho} OWNER {mt['qt']}")
    try:
        r = H.chay_script("02_di_tru_phan_quyen.sh", mt["gia"], kho, mt["qt"])
        assert r.returncode == 0, r.stdout + r.stderr
        yield dict(mt, kho=kho)
    finally:
        H.chay_quan_tri(f"DROP DATABASE IF EXISTS {kho} WITH (FORCE)")


@pytest.fixture(scope="module")
def da_day_nhieu(kho_nhieu, mau, tmp_path_factory):
    goc = _mau_nhieu(mau, tmp_path_factory.mktemp("nhieu") / "g")
    r = _chay11(kho_nhieu, goc, "--nguoi-day", "nguoi.thu", env_them=_ghi_that())
    assert r.returncode == 0 and "KẾT: ĐẠT" in r.stdout, r.stdout + r.stderr
    assert _dem(kho_nhieu["kho"])[0] == 5, "Đ3: 5 vòng (3 báo cáo + 2 vòng CHỈ nhật ký)"
    return goc


KB2 = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const loi = []; p.on('pageerror', e => loi.push(String(e)));
  const kq = { loi, ct: [] };
  await p.goto(process.env.GOC + '/');
  await p.click('button[data-s="man-agent"]');
  await p.waitForSelector('#ds-agent tr[data-vong]');
  const chip = s => [...s.querySelectorAll('.chip')].map(c => ({ cls: c.className, t: c.textContent.trim() }));
  kq.ds = await p.$$eval('#ds-agent tbody tr', rs => rs.map(r => ({
    td: [...r.querySelectorAll('td')].map(t => t.textContent.trim()),
    chip: [...r.querySelectorAll('.chip')].map(c => ({ cls: c.className, t: c.textContent.trim() })) })));
  for (let i = 1; i <= kq.ds.length; i++) {
    await p.click('#ds-agent tbody tr:nth-child(' + i + ') a[data-vong]');
    await p.waitForSelector('#ct-agent [data-khoi="goi"]');
    kq.ct.push(await p.$eval('#ct-agent', ct => ({
      khoi: [...ct.querySelectorAll('[data-khoi]')].map(x => x.dataset.khoi),
      dat: [...ct.querySelectorAll('[data-khoi="dat-la-gi"]')].map(x => x.textContent.replace(/\s+/g, ' ').trim()),
      chip: [...ct.querySelectorAll('.chip')].map(c => ({ cls: c.className, t: c.textContent.trim() })),
      bang: [...ct.querySelectorAll('[data-khoi] table')].map(t => ({
        th: [...t.querySelectorAll('thead th')].map(x => x.textContent.trim()),
        td: [...t.querySelectorAll('tbody tr')].map(r => [...r.querySelectorAll('td')].map(x => x.textContent.trim())) })) })));
  }
  console.log(JSON.stringify(kq));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


@pytest.fixture(scope="module")
def man_nhieu(kho_nhieu, da_day_nhieu):
    if NODE is None:
        pytest.skip("⛔ máy ⛔ có `node` — cổng BỎ QUA, ⛔ đạt")
    with _may(_dsn("fls_doc", kho_nhieu["kho"])) as m:
        npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        r = subprocess.run([NODE, "-e", KB2], capture_output=True, text=True, encoding="utf-8", timeout=180,
                           env=dict(os.environ, NODE_PATH=npm, GOC=f"http://127.0.0.1:{m.server_address[1]}"))
    assert r.returncode == 0, f"⛔ playwright NỔ:\n{r.stdout}\n{r.stderr}"
    kq = json.loads(r.stdout.strip().splitlines()[-1])
    assert kq["loi"] == [] and len(kq["ds"]) == 5 and len(kq["ct"]) == 5, kq["ds"]      # Đ3: 5 vòng thật, ⛔ rỗng
    return kq


def _i(man, tep: str) -> int:
    """Chỉ số hàng (cũng là chỉ số `ct`) của vòng có tệp nguồn chứa `tep` — ⛔ dựa thứ tự (thứ tự là việc của bài N1)."""
    ix = [i for i, r in enumerate(man["ds"]) if tep in r["td"][7]]
    assert len(ix) == 1, (tep, [r["td"][7] for r in man["ds"]])
    return ix[0]


@can_node
def test_R1_08_N1_danh_sach_MOI_truoc__thoi_diem_giam_dan_va_khac_nhau(man_nhieu):
    ts = [r["td"][0] for r in man_nhieu["ds"]]
    assert len(set(ts)) == 5 and ts == sorted(ts, reverse=True), ts           # `ORDER BY … ASC` ⇒ đảo
    assert [(r["td"][1], r["td"][2]) for r in man_nhieu["ds"]] == [
        ("Bộ thử theo tháng", "ĐỎ"), ("Bộ thử theo tháng", "CHỈ NHẬT KÝ"), ("Ma trận mô hình", "ĐẠT"),
        ("Bộ thử theo tháng", "ĐỎ"), ("Vòng thật (chuỗi 4 agent)", "ĐỎ")], "thứ tự giao: mới nhất trước"


@can_node
def test_R1_08_N8_vong_CHI_NHAT_KY_la_chip_VANG_khong_xanh(man_nhieu):
    i = _i(man_nhieu, "_thang_2025-06.json")
    ket = [c for c in man_nhieu["ds"][i]["chip"] if c["t"] == "CHỈ NHẬT KÝ"]
    assert man_nhieu["ds"][i]["td"][2] == "CHỈ NHẬT KÝ" and len(ket) == 1 and ket[0]["cls"] == "chip warn", ket   # ⛔ `chip ok`
    assert [c for c in man_nhieu["ct"][i]["chip"] if c["t"] == "KẾT: CHỈ NHẬT KÝ"][0]["cls"] == "chip warn"
    assert man_nhieu["ct"][i]["dat"] == [] and "chi-nhat-ky" in man_nhieu["ct"][i]["khoi"]


@can_node
def test_R1_08_N6_chip_vang_khi_so_loi_khai_khac_so_loi_trong_kho(man_nhieu):
    th = man_nhieu["ds"][_i(man_nhieu, "REPORT_THANG.json")]                    # vòng báo cáo 3 tháng: khai 6 · kho 0
    chip = [c for c in th["chip"] if "khai" in c["t"]]
    assert [c["t"] for c in chip] == ["6 khai · 0 trong kho"] and chip[0]["cls"] == "chip warn", th
    mt = man_nhieu["ds"][_i(man_nhieu, "MA_TRAN_OPENROUTER.json")]
    assert mt["td"][6] == "4" and [c for c in mt["chip"] if "khai" in c["t"]] == [], "khai = kho ⇒ ⛔ chip"


@can_node
def test_R1_08_N7_N10_thang_mau_so_0_noi_RO_va_chip_Chuoi_dung_theo_tung_thang(man_nhieu):
    ct = man_nhieu["ct"][_i(man_nhieu, "REPORT_THANG.json")]                   # vòng thang 3 tháng
    b = next(x for x in ct["bang"] if "Ô KHỚP/ô so" in x["th"])
    assert [r[0] for r in b["td"]] == ["2025-03", "2025-04", "2025-05"], b["td"]
    chuoi = {c["t"]: c["cls"] for c in ct["chip"] if c["t"] in ("ĐẠT", "⛔ DỪNG: A3")}
    assert chuoi == {"ĐẠT": "chip ok", "⛔ DỪNG: A3": "chip crit"}, "N10: tháng DỪNG ⇒ chip ĐỎ có tên (⛔ luôn ĐẠT)"
    t5 = b["td"][2]                                                            # 2025-05: mẫu số 0
    assert t5[3] == "⛔ đo được (mẫu số 0)" and t5[5] == "⛔ đo được (mẫu số 0)", t5
    assert "0/0" not in " ".join(" ".join(r) for r in b["td"]), "N7: ⛔ in `0/0` (đọc như xanh — Đ3)"


@can_node
def test_R1_03_chip_DAT_canh_so_do_MUC_PHU_kem_cau_DAT_la_gi__moi_loai_vong(man_nhieu):
    """`KQWEB-R1-03`: màn tháng `KẾT: ĐẠT` cạnh `Dòng KHỚP 0/4` · `Ô KHỚP 2/28` — nhãn phải nói ĐẠT đếm cái gì."""
    i_th, i_mt, i_vt = (_i(man_nhieu, t) for t in ("REPORT_THANG.json", "MA_TRAN_OPENROUTER.json", "REPORT_GIA_THAT.json"))
    thang = man_nhieu["ct"][i_th]["dat"]
    assert len(thang) == 1 and thang[0].startswith("ĐẠT = MỌI tháng: agent chép đúng ô công cụ"), thang
    assert "⛔ NGHĨA là engine phủ ô người làm" in thang[0] and "Dòng KHỚP" in thang[0] and "Ô KHỚP" in thang[0], thang
    assert "ĐỎ = có ≥ 1 điều trên không đạt" in thang[0]
    mt, vt = man_nhieu["ct"][i_mt]["dat"], man_nhieu["ct"][i_vt]["dat"]
    assert len(mt) == 1 and mt[0].startswith("ĐẠT = MỌI ô mô hình × bể CHẠY") and "⛔ NGHĨA là mô hình nối ĐÚNG nhiều" in mt[0], mt
    assert len(vt) == 1 and vt[0].startswith("ĐẠT = phần THẬT chạy được") and "⛔ NGHĨA là mô hình đúng mọi ô" in vt[0], vt
    for i in (i_mt, i_th, i_vt):                                               # câu nằm NGAY dưới chip KẾT, trong khối đầu
        assert man_nhieu["ct"][i]["khoi"][:2] == ["dau", "dat-la-gi"], man_nhieu["ct"][i]["khoi"][:3]
    b = next(x for x in man_nhieu["ct"][i_th]["bang"] if "Ô KHỚP/ô so" in x["th"])
    assert b["th"][:2] == ["Tháng", "Chuỗi (A4)"], b["th"]                      # nhãn cột nói rõ cửa nào (A4)


# ── R1-08 N1/N2/N9 phía KHO: danh sách API + cột tiền ────────────────────────────────────────────────────────────────
def test_R1_08_kho_tien_THAT_khac_UOC_tong_3_thang_va_thu_tu_API(kho_nhieu, da_day_nhieu):
    kho = kho_nhieu["kho"]
    r = H.chay_quan_tri("SELECT so_goi, usd_that::float8, usd_uoc::float8, che_do FROM fls_agent_vong "
                        "WHERE tep_nguon = 'REPORT_THANG.json'", kho).split("|")
    assert (int(r[0]), float(r[1]), float(r[2]), r[3]) == (6, 0.6875, 0.34375, "that"), r
    with _may(_dsn("fls_doc", kho)) as m:
        import http.client
        c = http.client.HTTPConnection("127.0.0.1", m.server_address[1], timeout=20)
        c.request("GET", "/api/fls/v1/agent/vong", headers={"Authorization": "Bearer " + m.tok})
        d = json.loads(c.getresponse().read())["data"]["vong"]
        c.close()
    ts = [v["thoi_diem"] for v in d]
    assert len(d) == 5 and len(set(ts)) == 5 and ts == sorted(ts, reverse=True), ts


# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ══ SỬA TÍCH HỢP SAU R2 `KQ-386` ═════════════════════════════════════════════════════════════════════════════════
# R2 (fls-test, KHÔNG sửa mã): vòng sửa R1 đóng 4/4, nhưng ⓐ gộp nhánh làm việc ⇒ bản khai khoá của bộ đẩy TỪ CHỐI chính
# báo cáo mà công cụ của nhánh làm việc sinh ra (`KQWEB-R2-01` CHẶN) ⓑ SỐ TIỀN trên màn ⛔ có bài so CHỮ (`R2-02`, 9/9 đột biến
# sống sót) ⓒ báo cáo không-UTF-8 / số nguyên khổng lồ nổ traceback (`R2-06`).
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def test_R2_01_KHAI_THANG_phu_MOI_khoa_cap1_cua_sinh_report_THAT__khoa_moi_cua_cong_cu_thi_DO(mau):
    """Bản khai dựng TỪ đầu ra THẬT của `chay_thang_voi.sinh_report` (⛔ chép tay danh sách khoá): khoá cấp 1 của công cụ phải
    BẰNG khoá cấp 1 của `KHAI_THANG` hai chiều — công cụ thêm khoá mà bộ đẩy ⛔ khai ⇒ ĐỎ ở ĐÂY (có tên), ⛔ im lặng từ chối."""
    import chay_thang_voi as t
    ms = json.loads((mau / D.TEP_BAO_CAO["thang"]).read_text(encoding="utf-8"))["thang"]
    assert len(ms) >= 1, "Đ3: mẫu số 0 tháng — ⛔ có gì để dựng báo cáo"
    _md, js = t.sinh_report(ms, "gia", "2026-11-30")
    assert set(js) == set(D.KHAI_THANG), (sorted(set(js) - set(D.KHAI_THANG)), sorted(set(D.KHAI_THANG) - set(js)))
    assert set(js["ket_chep"]) == set(D.KHAI_THANG["ket_chep"]), js["ket_chep"]
    D.kiem_khai(json.loads(json.dumps(js, ensure_ascii=False)), D.KHAI_THANG)           # cả cây, ⛔ chỉ cấp 1
    thang_that = json.loads((GOC / D.TEP_BAO_CAO["thang"]).read_text(encoding="utf-8"))
    assert len(thang_that["thang"]) >= 1 and set(thang_that) <= set(D.KHAI_THANG), sorted(set(thang_that) - set(D.KHAI_THANG))
    for m in ms + thang_that["thang"]:                                                  # khoá cấp THÁNG: mẫu + báo cáo THẬT đã commit
        assert set(m) <= set(D.KHAI_MOT_THANG), sorted(set(m) - set(D.KHAI_MOT_THANG))


def test_R2_01_ba_cong_cu_THAT_sinh_mau_qua_ban_khai_0_tu_choi_co_ten(mau):
    kh = D.doc_tat_ca(mau)
    assert kh["tim_thay"] == 5 and kh["tu_choi"] == [], kh["tu_choi"]      # khoá mới của bất kỳ công cụ nào ⇒ ĐỎ + TÊN đường khoá


def test_R2_01_vong_that_CO_be_giu_rieng_qua_ban_khai__chan_co_hinh_nhom_ca_dong(tmp_path, monkeypatch):
    """`vong_that_voi` CÓ bể giữ riêng (mẫu `mau` ⛔ có bể ⇒ vòng sửa R1 ⛔ thấy): A204 thêm `chan` · `chan_so_ca` ·
    `bo_dau_ra_mo_hinh` (bể) · `co_hinh` + nhóm ca ĐỘNG `theo_nhom` (tập nhỏ). Dựng bể giả bằng CHÍNH `dung_be_giu_rieng`."""
    import chay_agent_voi as cav
    import dung_be_giu_rieng as dbg
    import vong_that_voi as vt
    from tests.agent.test_be_giu_rieng import CHOT_GIA, KY_MO, nguon_gia
    ng = nguon_gia()
    for ten in ("a", "b"):
        dbg.ghi_be(tmp_path, dbg.dung_be(ng, ten=ten, ky_chot_dong_bang=CHOT_GIA, ky_mo_ngay_chay=KY_MO))
    monkeypatch.setenv(cav.BIEN_HELDOUT, str(tmp_path))
    kq = vt.chay(co_that=False)
    kq.pop("_ncc", None)
    rep = json.loads(json.dumps(kq, ensure_ascii=False, default=str))
    assert sorted(rep["gia"]["be"]) == ["a", "b"] and "chan" in rep["gia"]["be"]["a"], "Đ3: bể ⛔ có — bài vô nghĩa"
    assert {"chua_chot", "l3"} <= set(rep["tap_nho"]["theo_nhom"]) and rep["tap_nho"]["co_hinh"] > 0
    D.kiem_khai(rep, D.KHAI_VONG_THAT)


@pytest.mark.parametrize("ten,noi_dung", [
    ("khong_UTF8", b'{"ngay": "2026-01-01", "che_do": "gia", "thang": []}\xff\xfe'),
    ("so_nguyen_5000_chu_so", b'{"ngay": "2026-01-01", "che_do": "gia", "thang": [], "x": ' + b"9" * 5000 + b"}"),
])
def test_R2_06_bao_cao_khong_UTF8_hay_so_khong_lo_la_TU_CHOI_co_ten_khong_traceback(mau, tmp_path, ten, noi_dung):
    moi = _ban_sao_sach(mau, tmp_path, ten)
    (moi / D.TEP_BAO_CAO["thang"]).write_bytes(noi_dung)
    tc = D.doc_tat_ca(moi)["tu_choi"]                         # ⛔ ném ngoại lệ (R2: traceback ở `11.sh`)
    assert len(tc) == 1 and ("UnicodeDecodeError" in tc[0] or "ValueError" in tc[0]), tc


# ── R2-02 · SỐ TIỀN trên màn: so CHỮ trên màn với số ở KHO, từng nơi tiền hiện ────────────────────────────────────────
def _gan(a: float, b: float) -> bool:
    return abs(a - b) <= 1e-9 + 1e-9 * abs(b)


def _kho_goi(kho: str) -> dict:
    """Từng lời gọi THÔ trong kho (⛔ qua `tong_goi` của cửa) gom theo `tep_nguon` của vòng."""
    q = ("SELECT v.tep_nguon, g.tep_nhat_ky, g.thu_tu, g.mo_hinh, coalesce(g.agent, '—'), coalesce(g.skill, '—'), g.nguon_usd,"
         " g.token_vao, g.token_ra, g.giay::float8, g.usd::float8 FROM fls_agent_goi g JOIN fls_agent_vong v USING (vong_id)"
         " ORDER BY v.tep_nguon, g.tep_nhat_ky, g.thu_tu")
    kq: dict[str, list] = {}
    for dong in H.chay_quan_tri(q, kho).splitlines():
        c = dong.split("|")
        kq.setdefault(c[0], []).append({"tep": c[1], "thu_tu": int(c[2]), "mo_hinh": c[3], "agent": c[4], "skill": c[5],
                                        "nguon": c[6], "tv": int(c[7]), "tr": int(c[8]), "giay": float(c[9]), "usd": float(c[10])})
    return kq


def _gom(ds: list, khoa: str) -> dict:
    kq: dict[str, list] = {}
    for g in ds:
        kq.setdefault(g[khoa], []).append(g)
    return {k: (len(v), sum(x["tv"] for x in v), sum(x["tr"] for x in v), sum(x["giay"] for x in v), sum(x["usd"] for x in v))
            for k, v in kq.items()}


@can_node
def test_R2_02_SO_TIEN_tren_man_khop_kho__danh_sach_khoi_dau_4_bang_tong_bang_loi_o_ma_tran_o_thang(
        kho_nhieu, da_day_nhieu, man_nhieu):
    """Từng nơi TIỀN hiện trên màn (R2 `Y22 Y41 Y42 Y43 Y44 Y45` ở màn · `Y23 Y46 Y47` ở kho) phải KHỚP số ở kho / báo cáo.
    Mẫu 2 có: THẬT 0,6875 ≠ ƯỚC 0,34375 ≠ 0 · nhóm ≥ 2 lời khác USD (⇒ sum ≠ max) · nhóm ≥ 2 lời CÙNG USD (⇒ count ≠ count
    distinct) · token vào ≠ token ra · giây ≠ USD (⇒ hoán cột ⛔ lọt)."""
    kho, man = kho_nhieu["kho"], man_nhieu
    vong = {r.split("|")[0]: r.split("|") for r in H.chay_quan_tri(
        "SELECT tep_nguon, che_do, usd_that::float8, usd_uoc::float8, so_goi FROM fls_agent_vong", kho).splitlines()}
    goi = _kho_goi(kho)
    # ── Đ3: mẫu số KHÔNG rỗng — nếu không, "khớp" là xanh trên tập rỗng ────────────────────────────────────────────
    assert len(vong) == 5 and sum(len(v) for v in goi.values()) == 10, (len(vong), {k: len(v) for k, v in goi.items()})
    that = [v for v in vong.values() if v[1] == "that" and float(v[2]) > 0 and float(v[3]) > 0 and float(v[2]) != float(v[3])]
    assert that, "cần ≥ 1 vòng THẬT có USD THẬT ≠ USD ƯỚC ≠ 0"
    grp = [gs for ds in goi.values() for gs in ([g for g in ds if g["mo_hinh"] == m] for m in {g["mo_hinh"] for g in ds})]
    assert any(len({g["usd"] for g in gs}) >= 2 for gs in grp), "cần ≥ 1 nhóm ≥ 2 lời KHÁC USD (sum ≠ max)"
    assert any(len(gs) > len({g["usd"] for g in gs}) for gs in grp), "cần ≥ 1 nhóm ≥ 2 lời CÙNG USD (count ≠ count distinct)"
    assert any(sum(g["tv"] for g in gs) != sum(g["tr"] for g in gs) for gs in grp), "cần token vào ≠ token ra"
    assert any(not _gan(g["giay"], g["usd"]) for gs in grp for g in gs), "cần giây ≠ USD (hoán cột)"
    bao_cao = {k: json.loads((da_day_nhieu / rel).read_text(encoding="utf-8"))
               for k, rel in (("ma_tran", D.TEP_BAO_CAO["ma_tran"]), ("thang", D.TEP_BAO_CAO["thang"]))}
    for i, hang in enumerate(man["ds"]):
        tep = hang["td"][7]
        ct = man["ct"][i]
        v = vong[tep]
        ngu = f"[{tep}]"
        # ① DANH SÁCH: USD THẬT / USD ƯỚC (Y41 hoán hai cột) · ② KHỐI ĐẦU chi tiết (Y22)
        dau = next(b for b in ct["bang"] if b["th"][:1] == ["Thời điểm chạy (UTC)"])
        if v[1] == "that":
            for nhan, cot in (("danh sách", hang["td"]), ("khối đầu", dau["td"][0])):
                assert _gan(float(cot[4]), float(v[2])) and _gan(float(cot[5]), float(v[3])), (ngu, nhan, cot[4:6], v[2:4])
        else:
            assert hang["td"][4] == hang["td"][5] == "GIẢ — ⛔ tiền" and dau["td"][0][4] == dau["td"][0][5] == "GIẢ — ⛔ tiền", ngu
        # ③ 4 BẢNG TỔNG (Y42 hoán Giây↔USD · Y23 sum→max · Y46 token · Y47 count) + ④ BẢNG TỪNG LỜI (Y43)
        ds = goi.get(tep, [])
        tong = [b for b in ct["bang"] if b["th"] == ["Khoá", "Lời", "Token vào", "Token ra", "Giây", "USD"]]
        loi = [b for b in ct["bang"] if b["th"][:1] == ["#"]]
        if not ds:
            assert tong == [] and loi == [], ngu
        else:
            assert len(tong) == 4 and len(loi) == 1, ngu
            for b, khoa in zip(tong, ("mo_hinh", "agent", "skill", "nguon")):
                hien = {r[0]: (int(r[1]), int(r[2]), int(r[3]), float(r[4]), float(r[5])) for r in b["td"]}
                mong = _gom(ds, khoa)
                assert set(hien) == set(mong), (ngu, khoa, hien, mong)
                for k, m in mong.items():
                    h = hien[k]
                    assert h[:3] == m[:3] and _gan(h[3], m[3]) and _gan(h[4], m[4]), (ngu, khoa, k, h, m)
            assert len(loi[0]["td"]) == len(ds), ngu
            for r, g in zip(loi[0]["td"], ds):
                assert (int(r[0]), r[1], r[2], r[5], r[8]) == (g["thu_tu"], g["tep"], g["mo_hinh"], f"{g['tv']}/{g['tr']}", g["nguon"]), (ngu, r)
                assert _gan(float(r[6]), g["giay"]) and _gan(float(r[7]), g["usd"]), (ngu, "lời", r[6:8], g["giay"], g["usd"])
        # ⑤ Ô MA TRẬN (Y44 USD lấy từ cột giay) · ⑥ Ô THÁNG (Y45 USD lấy từ so_goi)
        mt = next((b for b in ct["bang"] if "USD + nguồn" in b["th"]), None)
        if tep == "MA_TRAN_OPENROUTER.json":
            assert mt and len(mt["td"]) == 2, ngu
            for r in mt["td"]:
                x = bao_cao["ma_tran"]["o"][r[0]][r[1]]
                assert int(r[9]) == x["so_goi"] and _gan(float(r[10].split(" · ")[0]), x["usd"]), (ngu, r[9:], x["so_goi"], x["usd"])
        th = next((b for b in ct["bang"] if "Ô KHỚP/ô so" in b["th"]), None)
        if tep == "REPORT_THANG.json":
            assert th and len(th["td"]) == 3, ngu
            for r, m in zip(th["td"], bao_cao["thang"]["thang"]):
                assert int(r[-2]) == m["chi_phi"]["so_goi"] and _gan(float(r[-1]), m["chi_phi"]["chi_phi_usd"]), (ngu, r[-2:], m["chi_phi"])
