# -*- coding: utf-8 -*-
"""Bài `WO-383` — kết quả chạy agent XEM ĐƯỢC trên staging: di trú `0028` + quyền · bước 11 đẩy · màn `man_agent.js`.

Cách chứng minh (như bài 02/05 — `ho_tro.py`): `gcloud` + `cloud-sql-proxy` GIẢ; kho scratch THẬT đã qua bước 02
(vai `fls_ghi`/`fls_doc` với quyền PostgreSQL THẬT). Tệp báo cáo MẪU sinh bằng CHÍNH ba công cụ (`mau_ket_qua_agent.py`
— ⛔ dữ liệu thật, ⛔ mạng). Màn: cửa THẬT (`cua.dung_may`) đọc kho scratch bằng vai `fls_doc` + Chromium headless.
Mỗi bài khai `mong` (Đ5); bài canh đã được chứng minh ĐỎ bằng đột biến (BG-384 §đột biến).
"""
from __future__ import annotations

import contextlib
import json
import os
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
    assert set(b1.values()) == {"ĐẠT"} and len(b1) == 7, b1      # 7 mục CHẤM (Đ4: đếm đúng)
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
