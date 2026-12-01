"""ISP v3.2.2 · Step 16 · **Q1** (`WO-399`) — actor = tài khoản đăng nhập `/login` (MỘT tài khoản chung, C4 chủ 30/11).

⭐ Bài chạy qua **CHUỖI THẬT**: cổng `tools/staging/app/cong_iap.py` (tiến trình riêng, JWKS + Secret Manager GIẢ — cùng
   khung `tests/staging/test_cong_iap.py`) → cửa `fls/api/cua.py` (trong tiến trình bài, kho TEST thật). ⛔ Mock kho.
   Tên tài khoản, email IAP, `sub` của thẻ chung đều là chuỗi GIẢ **khác nhau** — một bài đòi `actor == TEN_TK` phải
   phân biệt được ba nguồn ứng viên: tên tài khoản phiên · email IAP · `sub` của thẻ (`--nguoi-ky` lúc dựng).

⛔⛔ **Vì sao cần cầu nối mới** (đo, ⛔ giả định): trước Q1, `actor` của MỌI tuyến ghi = `sub` của MỘT thẻ cửa phát lúc dựng
   (`tools/chay_cua.py --actor` ⇐ `FLS_STG_ACTOR`/`--nguoi-ky`), còn cổng `/login` chỉ giữ phiên theo EMAIL IAP — tên tài
   khoản ⛔ tới cửa. Cầu nối: cổng gắn `X-FLS-Tai-Khoan: <tên tài khoản phiên>` (thay mọi giá trị khách tự gửi); cửa **bật
   được** `tai_khoan_phien` (mặc định TẮT ⇒ cửa cũ y nguyên) thì lấy `actor` từ đó — thẻ vẫn phải hợp lệ.

Mỗi bài canh có **đột biến** chứng minh ĐỎ (`Đ5`) — bảng ở `BG-400`.
"""
from __future__ import annotations

import ast
import contextlib
import http.client
import inspect
import json
import os
import re
import socket
import subprocess
import sys
import textwrap
import threading
import time
import uuid
from decimal import Decimal as D

import psycopg
import pytest

from fls.api import bang_tuyen, cua, the
from fls.db.kho import dsn_test, noi_chi_doc
from fls.web import phuc_vu as web_phuc_vu
from tests.staging import test_cong_iap as G          # cổng THẬT + SM giả + JWKS giả (⛔ bài `test_*` của nó ⛔ nhập vào đây)

pytestmark = pytest.mark.pg

# fixture của cổng — nhập NGUYÊN, ⛔ chép
cong_chay = G.cong_chay

# ══ tên GIẢ — ba nguồn ứng viên của `actor` phải KHÁC NHAU ═══════════════════════════════════════════════
TEN_TK = "TaiKhoanGiaQ1"                       # tên tài khoản /login (giả)
MK_GIA = "mat-khau-gia-chi-cho-bai-q1-5c2e"
EMAIL_IAP = "nguoi.iap.gia@vi-du.invalid"      # email Google IAP (giả) — ⛔ BAO GIỜ thành `actor`
SUB_THE = "the-chung-lucdung-gia"              # `sub` của thẻ cửa phát lúc dựng (giả) — ⛔ còn là `actor` khi có phiên
KHOA = "khoa-thu-actor-phien-q1-dai-hon-ba-muoi-hai-ky-tu"
V = bang_tuyen.TIEN_TO

# ⭐ MỌI tuyến GHI lấy TỪ BẢNG TUYẾN — ⛔ danh sách gõ tay. Sàn `16` = số đo lúc viết (`Đ5`: thêm tuyến ghi ⇒ bài vẫn
#    phủ nó, tự động; BỚT tuyến ⇒ ĐỎ).
TUYEN_GHI = tuple(t for t in bang_tuyen.BANG_TUYEN if t.ghi)
SAN_TUYEN_GHI = 16
# Tuyến ĐỌC THÂN nhưng ⛔ ghi (`POST /nap/xem-truoc`): chứng minh bài 403 KHÔNG chặn nhầm (phân biệt được hai chiều).
TUYEN_DOC_THAN = tuple(t for t in bang_tuyen.BANG_TUYEN if not t.ghi and t.doc_than)


def _duong(t) -> str:
    return re.sub(r"\{[^}]+\}", "1", t.duong)


# ══ cửa THẬT trong tiến trình (kho TEST) ═════════════════════════════════════════════════════════════════
def _mo_doc():
    @contextlib.contextmanager
    def mo():
        conn = noi_chi_doc(dsn_test())
        try:
            yield conn
        finally:
            conn.close()
    return mo


def _mo_ghi():
    @contextlib.contextmanager
    def mo():
        conn = psycopg.connect(dsn_test(), autocommit=True)
        try:
            yield conn
        finally:
            conn.close()
    return mo


def _the(sub: str = SUB_THE) -> str:
    return the.dong_the({"sub": sub, "exp": int(time.time()) + 300}, KHOA.encode())


@contextlib.contextmanager
def _cua_that(*, ghi: bool = True, tai_khoan_phien: bool = False, phuc_vu=None):
    """Cửa THẬT. `tai_khoan_phien=False` ⇒ ⛔ truyền cờ (mặc định của cửa — bài kiểm CHÍNH mặc định ấy)."""
    cu = os.environ.get(the.BIEN_KHOA)
    os.environ[the.BIEN_KHOA] = KHOA
    kw = {"tai_khoan_phien": True} if tai_khoan_phien else {}
    m = None
    try:
        m = cua.dung_may(_mo_doc(), cong=0, mo_ghi=_mo_ghi() if ghi else None, phuc_vu_tep=phuc_vu, **kw)
        threading.Thread(target=m.serve_forever, daemon=True).start()
        yield m
    finally:
        if m is not None:
            m.shutdown()
            m.server_close()
        if cu is None:
            os.environ.pop(the.BIEN_KHOA, None)
        else:
            os.environ[the.BIEN_KHOA] = cu


def _goi(may, pt: str, duong: str, than: dict | None = None, dau: dict | None = None, the_gui: bool = True):
    c = http.client.HTTPConnection(*may.server_address, timeout=15)
    de = dict(dau or {})
    if the_gui:
        de.setdefault("Authorization", f"Bearer {_the()}")
    body = json.dumps(than).encode() if than is not None else None
    if body is not None:
        de["Content-Type"] = "application/json"
    try:
        c.request(pt, duong, body=body, headers=de)
        r = c.getresponse()
        d = r.read()
        try:
            return r.status, json.loads(d) if d else {}
        except ValueError:
            return r.status, {"_tho": d.decode("utf-8", "replace")}
    finally:
        c.close()


# ══ dữ liệu TEST thật ════════════════════════════════════════════════════════════════════════════════════
@pytest.fixture()
def du_lieu():
    with psycopg.connect(dsn_test(), autocommit=True) as c, c.cursor() as cur:
        run = f"NAP-2000-01-01-Q1{uuid.uuid4().hex[:8].upper()}"
        cur.execute("INSERT INTO fls_run (run_id, contract_version, canon_version, mapping_version)"
                    " VALUES (%s,'v1.0','v1.0','v1.0')", (run,))
        ra = {"run": run}
        for ten in ("sua", "xong"):
            co = {"content_key": uuid.uuid4().hex, "source_system": "RAW", "source_sheet": "L1", "source_row": 1,
                  "run_id": run, "contract_version": "v1.0", "canon_version": "v1.0", "mapping_version": "v1.0",
                  "raw_frozen": False, "canon": "{}", "curr": "VND", "ps_co": D("1000"), "work_status": "UNMAPPED"}
            cur.execute(f"INSERT INTO fls_itl ({', '.join(co)}) VALUES (" + ", ".join(["%s"] * len(co))
                        + ") RETURNING itl_id", list(co.values()))
            ra[ten] = cur.fetchone()[0]
    return ra


def _truy_van(sql: str, *tham):
    with psycopg.connect(dsn_test(), autocommit=True) as c, c.cursor() as cur:
        cur.execute(sql, tham)
        return cur.fetchall()


def _adj_actor(itl: int) -> list[str]:
    return [r[0] for r in _truy_van("SELECT actor FROM fls_adjustment WHERE itl_id=%s ORDER BY adj_id", itl)]


# ══ CHUỖI: cổng THẬT → cửa THẬT ══════════════════════════════════════════════════════════════════════════
class Chuoi:
    """Một phiên `/login` ĐÃ đăng nhập qua cổng thật. `goi` đi qua cổng với JWT IAP + cookie phiên + thẻ cửa."""

    def __init__(self, cong: int, jwt: str, cookie: str):
        self.cong, self.jwt, self.cookie = cong, jwt, cookie

    def goi(self, pt: str, duong: str, than: dict | None = None, them: dict | None = None, the_gui: bool = True):
        dau = {G.C.HEADER_IAP: self.jwt, "Cookie": self.cookie}
        if the_gui:
            dau["Authorization"] = f"Bearer {_the()}"
        if than is not None:
            dau["Content-Type"] = "application/json"
        dau.update(them or {})
        ma, b, hd = G._goi(self.cong, duong, dau, pt, json.dumps(than).encode() if than is not None else None)
        try:
            return ma, json.loads(b) if b else {}
        except ValueError:
            return ma, {"_tho": b.decode("utf-8", "replace")}


@contextlib.contextmanager
def _chuoi(cong_chay, *, ghi: bool = True, phuc_vu=None, ten: str = TEN_TK):
    ban_ghi = json.dumps({"ten": ten, "bam": G.DN.bam(MK_GIA)})
    with _cua_that(ghi=ghi, tai_khoan_phien=True, phuc_vu=phuc_vu) as may:
        p, cong, _ = cong_chay(cua=may, ban_ghi=ban_ghi)
        jwt = G.ky(G.than_dung(email=EMAIL_IAP))
        ma, _, hd = G._dang_nhap(cong, jwt, ten=ten, mk=MK_GIA)
        assert ma == 303, f"đăng nhập giả ⛔ vào được ({ma})"
        ck, _ = G._cookie(hd)
        yield Chuoi(cong, jwt, ck), may, p


# ══ Q1-1 · actor = tên tài khoản phiên ═══════════════════════════════════════════════════════════════════
def test_Q1_1_MOI_tuyen_ghi_nhan_actor_la_TEN_TAI_KHOAN_phien_qua_cong_that(cong_chay, monkeypatch):
    """Mọi tuyến GHI (lấy TỪ BẢNG TUYẾN) — kể cả ký C7/F5 `ky_thang_fx`, C13/F7 `ban_ky_ky` — nhận `YeuCau.actor` =
    tên tài khoản phiên, ⛔ email IAP, ⛔ `sub` của thẻ. Handler được thay bằng ống ghi lại `actor`: bài này canh
    ĐƯỜNG NỐI cổng→cửa→handler ở cả 16 tuyến; tầng ghi thật ở bài kế."""
    assert len(TUYEN_GHI) >= SAN_TUYEN_GHI, f"⛔ bảng tuyến chỉ còn {len(TUYEN_GHI)} tuyến ghi (< {SAN_TUYEN_GHI})"
    thay: dict[str, str] = {}

    def ong(ham):
        def f(yc):
            thay[ham] = yc.actor
            return {"ong": True}, "flash"
        return f

    for t in TUYEN_GHI:
        monkeypatch.setitem(cua.HAM, t.ham, ong(t.ham))
    with _chuoi(cong_chay) as (ch, may, _):
        for t in TUYEN_GHI:
            ma, ra = ch.goi("POST", _duong(t), {})
            assert ma == t.http_ok, (t.ham, ma, ra)
    assert set(thay) == {t.ham for t in TUYEN_GHI}, "có tuyến ghi KHÔNG chạy tới handler"
    sai = {h: a for h, a in thay.items() if a != TEN_TK}
    assert not sai, f"⛔ actor ≠ tên tài khoản phiên ({TEN_TK!r}): {sai}"


def test_Q1_1_ghi_that_Sua_Bo_Xong_actor_trong_kho_la_TEN_TAI_KHOAN__khong_phai_email_hay_sub(cong_chay, du_lieu):
    """Tầng ghi THẬT (`ghi_tay`): `adjust` · `reverse` → `fls_adjustment.actor`; `done` → `fls_queue_event.actor`."""
    i, j = du_lieu["sua"], du_lieu["xong"]
    with _chuoi(cong_chay) as (ch, may, _):
        # ⛔ Bằng chứng là HÀNG TRONG KHO (dưới), ⛔ thân trả lời — `adjust`/`reverse` không trả `actor` trong thân.
        ma, ra = ch.goi("POST", f"{V}/ledger/{i}/adjust", {"field": "hd", "value": "A", "reason": "q1"})
        assert ma == 200, (ma, ra)
        adj = ra["data"]["adj_id"]
        ma, ra = ch.goi("POST", f"{V}/adjustments/{adj}/reverse", {"reason": "q1 go"})
        assert ma == 200, (ma, ra)
        ma, ra = ch.goi("POST", f"{V}/queue/{j}/done", {})
        assert ma == 200, (ma, ra)
    assert _adj_actor(i) == [TEN_TK, TEN_TK], "mỗi cú ghi đúng MỘT hàng `fls_adjustment`, actor = tên tài khoản"
    ev = [r[0] for r in _truy_van("SELECT actor FROM fls_queue_event WHERE itl_id=%s", j)]
    assert ev and set(ev) == {TEN_TK}, ev
    for ban_sai in (EMAIL_IAP, SUB_THE):
        assert ban_sai not in _adj_actor(i) + ev


def test_Q1_1_cua_BAT_tai_khoan_phien_thi_THIEU_hay_SAI_header_deu_401_va_0_hang_ghi(du_lieu):
    """Cửa bật `tai_khoan_phien` mà yêu cầu ⛔ mang tên hợp lệ ⇒ **401**, ⛔ rơi về `sub` của thẻ (đó là một lỗ: người
    chạm thẳng cửa — không qua cổng — ghi được dưới tên thẻ chung)."""
    i = du_lieu["sua"]
    xau = {"thiếu": None, "rỗng": "", "email": "ke.toan@apero.vn", "có @ giữa": "a@b", "khoảng trắng": "Tai Khoan",
           "ký tự lạ": "tk;drop", "xuống dòng": "TK\nX-Khac: 1", "quá dài": "a" * 65, "gạch chéo": "a/b", "dấu nháy": "a'b"}
    with _cua_that(ghi=True, tai_khoan_phien=True) as may:
        for ten, gt in xau.items():
            dau = {} if gt is None else {G.C.HEADER_TAI_KHOAN: gt}
            try:
                ma, ra = _goi(may, "POST", f"{V}/ledger/{i}/adjust",
                              {"field": "hd", "value": "A", "reason": "q1"}, dau)
            except (http.client.HTTPException, ValueError, OSError):
                continue          # tiêu đề xuống dòng bị ngăn ngay ở thư viện khách — cũng là một cách "401"
            assert ma == 401, (ten, ma, ra)
            assert ra.get("error", {}).get("code") == "FLS-UNAUTHORIZED", (ten, ra)
        ma, _ = _goi(may, "GET", f"{V}/gates")
        assert ma == 401, "tuyến ĐỌC cũng đòi tên tài khoản khi cửa bật `tai_khoan_phien`"
    assert _adj_actor(i) == [], "⛔ bị từ chối mà vẫn ghi một hàng"


def test_Q1_1_cua_BAT_nhung_header_LAP_hai_lan_thi_401(du_lieu):
    i = du_lieu["sua"]
    with _cua_that(ghi=True, tai_khoan_phien=True) as may:
        c = http.client.HTTPConnection(*may.server_address, timeout=15)
        c.putrequest("POST", f"{V}/ledger/{i}/adjust")
        c.putheader("Authorization", f"Bearer {_the()}")
        c.putheader("Content-Type", "application/json")
        c.putheader(G.C.HEADER_TAI_KHOAN, TEN_TK)
        c.putheader(G.C.HEADER_TAI_KHOAN, "KeKhac")
        c.putheader("Content-Length", "2")
        c.endheaders(b"{}")
        r = c.getresponse()
        r.read()
        c.close()
        assert r.status == 401
    assert _adj_actor(i) == []


def test_Q1_1_cua_KHONG_bat_co_thi_cua_cu_y_nguyen__actor_la_sub_va_header_la_bi_TU_CHOI_400(du_lieu):
    """Mặc định TẮT: cửa cũ (`--actor` lúc dựng) chạy y như trước — ghim bằng hành vi. Và ⛔ im lặng bỏ qua một
    header mà người gọi tưởng có tác dụng (cùng tinh thần `actor` ở thân yêu cầu ⇒ 400)."""
    i = du_lieu["sua"]
    with _cua_that(ghi=True, tai_khoan_phien=False) as may:
        ma, ra = _goi(may, "POST", f"{V}/ledger/{i}/adjust", {"field": "hd", "value": "A", "reason": "q1"})
        assert ma == 200 and ra["data"]["actor"] == SUB_THE, (ma, ra)
        ma, ra = _goi(may, "POST", f"{V}/ledger/{i}/adjust", {"field": "hd", "value": "B", "reason": "q1"},
                      {G.C.HEADER_TAI_KHOAN: TEN_TK})
        assert ma == 400 and ra["error"]["code"] == "FLS-BAD-REQUEST", (ma, ra)
    assert _adj_actor(i) == [SUB_THE], "chỉ cú ghi KHÔNG header được vào sổ"


def test_Q1_1_header_khach_tu_gui_bi_cong_THAY_bang_ten_phien__khong_bao_gio_thanh_actor(cong_chay, du_lieu):
    """Khách (đã có phiên) tự gửi `X-FLS-Tai-Khoan` — kể cả viết thường — để mạo danh: cổng GỠ rồi mới gắn tên phiên."""
    i = du_lieu["sua"]
    with _chuoi(cong_chay) as (ch, may, _):
        for kieu in (G.C.HEADER_TAI_KHOAN, G.C.HEADER_TAI_KHOAN.lower(), G.C.HEADER_TAI_KHOAN.upper()):
            ma, ra = ch.goi("POST", f"{V}/ledger/{i}/adjust", {"field": "hd", "value": kieu, "reason": "q1"},
                            {kieu: "NguoiMaoDanh"})
            assert ma == 200 and ra["data"]["actor"] == TEN_TK, (kieu, ma, ra)
    assert _adj_actor(i) == [TEN_TK] * 3


def test_Q1_1_cong_KHONG_gui_header_khi_ten_tai_khoan_trong_bi_mat_la_email__cua_dong_401(cong_chay, du_lieu):
    """Bí mật `fls-staging-login` bị sửa tay thành tên có `@`: cổng ⛔ gắn header ⇒ cửa 401 (ĐÓNG), ⛔ ghi dưới email."""
    i = du_lieu["sua"]
    with _chuoi(cong_chay, ten="ke.toan@apero.vn") as (ch, may, _):
        ma, ra = ch.goi("POST", f"{V}/ledger/{i}/adjust", {"field": "hd", "value": "A", "reason": "q1"})
        assert ma == 401, (ma, ra)
    assert _adj_actor(i) == []


def test_Q1_1_moi_handler_ghi_chi_nhan_actor_TU_yc_actor__quet_AST_tu_bang_tuyen():
    """Spy ở bài đầu thay handler nên ⛔ thấy một handler tự gõ `actor="may@fls"`. Quét AST: mỗi handler của MỖI tuyến
    ghi (từ bảng tuyến) phải truyền `actor=<yc>.actor` ≥ 1 lần và ⛔ truyền `actor=` nào khác."""
    loi = []
    for t in TUYEN_GHI:
        fn = ast.parse(textwrap.dedent(inspect.getsource(cua.HAM[t.ham]))).body[0]
        p = fn.args.args[0].arg
        ok = 0
        for n in ast.walk(fn):
            if isinstance(n, ast.Call):
                for k in n.keywords:
                    if k.arg == "actor":
                        v = k.value
                        if (isinstance(v, ast.Attribute) and v.attr == "actor" and isinstance(v.value, ast.Name)
                                and v.value.id == p):
                            ok += 1
                        else:
                            loi.append(f"{t.ham}: actor={ast.unparse(v)}")
        if ok < 1:
            loi.append(f"{t.ham}: ⛔ không truyền `actor={p}.actor` lần nào")
    assert len(TUYEN_GHI) >= SAN_TUYEN_GHI and not loi, loi


# ══ Q1-2 · chế độ `doc` ⇒ 403 ở MỌI tuyến ghi ════════════════════════════════════════════════════════════
@pytest.mark.parametrize("tai_khoan_phien", [False, True])
def test_Q1_2_che_do_DOC_moi_tuyen_ghi_tra_403_FLS_CHE_DO_DOC(tai_khoan_phien):
    """`mo_ghi=None` (= `FLS_STG_CHE_DO=doc`) ⇒ **403** ở từng tuyến `ghi` lấy từ BẢNG TUYẾN (⛔ 405 như cũ) — cả khi cửa
    chạy ở chế độ tài khoản phiên."""
    assert len(TUYEN_GHI) >= SAN_TUYEN_GHI, f"⛔ tập tuyến ghi rỗng/hụt ({len(TUYEN_GHI)}): bài xanh trên tập rỗng"
    dau = {G.C.HEADER_TAI_KHOAN: TEN_TK} if tai_khoan_phien else None
    sai = []
    with _cua_that(ghi=False, tai_khoan_phien=tai_khoan_phien) as may:
        for t in TUYEN_GHI:
            ma, ra = _goi(may, t.phuong_thuc, _duong(t), {}, dau)
            if not (ma == 403 and ra.get("error", {}).get("code") == "FLS-CHE-DO-DOC"):
                sai.append((t.ham, ma, ra.get("error", {}).get("code")))
    assert not sai, f"⛔ {len(sai)}/{len(TUYEN_GHI)} tuyến ghi ⛔ trả 403 FLS-CHE-DO-DOC ở chế độ doc: {sai}"


def test_Q1_2_che_do_DOC_KHONG_chan_nham_tuyen_doc_ke_ca_POST_chi_doc_than():
    """Chiều ngược (`Đ5`): 403 chỉ dành cho tuyến GHI. `GET` + `POST /nap/xem-truoc` (đọc thân, ⛔ ghi) vẫn chạy."""
    assert TUYEN_DOC_THAN, "⛔ không còn tuyến POST-đọc-thân nào để đối chứng — bài xanh trên tập rỗng"
    with _cua_that(ghi=False) as may:
        ma, _ = _goi(may, "GET", f"{V}/gates")
        assert ma == 200
        for t in TUYEN_DOC_THAN:
            ma, ra = _goi(may, t.phuong_thuc, _duong(t), {})
            assert ma != 403 and ra.get("error", {}).get("code") != "FLS-CHE-DO-DOC", (t.ham, ma, ra)


def test_Q1_2_che_do_DOC_qua_cong_dang_nhap_van_403_va_0_hang_ghi(cong_chay, du_lieu):
    i = du_lieu["sua"]
    with _chuoi(cong_chay, ghi=False) as (ch, may, _):
        ma, ra = ch.goi("POST", f"{V}/ledger/{i}/adjust", {"field": "hd", "value": "A", "reason": "q1"})
        assert ma == 403 and ra["error"]["code"] == "FLS-CHE-DO-DOC", (ma, ra)
    assert _adj_actor(i) == []


# ══ Q1-3 · ⛔ email trong `fls_adjustment.actor` cho hàng MỚI ═════════════════════════════════════════════
def test_Q1_3_hang_MOI_qua_chuoi_phien_KHONG_mang_email_hay_dau_a_cong(cong_chay, du_lieu):
    """Canh DỮ LIỆU: cú ghi qua chuỗi phiên ⇒ `fls_adjustment.actor` ⛔ khớp `@` (email), và ⛔ bằng email IAP — dù cổng
    biết email ấy (nó là khoá phiên)."""
    i = du_lieu["sua"]
    with _chuoi(cong_chay) as (ch, may, _):
        for k in range(3):
            ma, ra = ch.goi("POST", f"{V}/ledger/{i}/adjust", {"field": "hd", "value": f"G{k}", "reason": "q1"})
            assert ma == 200, (ma, ra)
    thay = _truy_van("SELECT count(*), count(*) FILTER (WHERE actor ~ '@') FROM fls_adjustment WHERE itl_id=%s", i)[0]
    assert thay == (3, 0), f"mẫu số {thay[0]} (mong 3 — ⛔ rỗng) · số hàng có '@' = {thay[1]} (mong 0)"
    assert EMAIL_IAP not in _adj_actor(i)


def test_Q1_3_tai_khoan_hop_le_MOT_mau_o_ca_hai_dau_cong_va_cua__dang_nhap_CLI_tu_choi_email():
    """Hai nguồn (`Đ2`): mẫu tên ở cổng (`dang_nhap.py`, stdlib thuần) ↔ cửa (`fls/api`) ⛔ lệch; email bị CẢ HAI chặn;
    và `dang_nhap.py --bam` ⛔ tạo bản ghi cho một tên có `@`."""
    from fls.api import tai_khoan_phien as TK
    assert G.DN.MAU_TEN_TAI_KHOAN == TK.MAU_TEN_TAI_KHOAN, "mẫu tên cổng ↔ cửa LỆCH"
    assert G.C.HEADER_TAI_KHOAN == TK.HEADER, "tên header cổng ↔ cửa LỆCH"
    for ten, dung in (("TaiKhoanGia", True), ("tai.khoan_1-A", True), ("a" * 64, True), ("a" * 65, False),
                      ("ke.toan@apero.vn", False), ("", False), ("a b", False), ("a\nb", False), ("tên-có-dấu", False)):
        assert G.DN.ten_hop_le(ten) is dung, ("cổng", ten)
        assert TK.ten_hop_le(ten) is dung, ("cửa", ten)
    p = subprocess.run([sys.executable, "-I", str(G.APP / "dang_nhap.py"), "--bam", "--ten", "ke.toan@apero.vn"],
                       input=MK_GIA, capture_output=True, text=True, timeout=60)
    assert p.returncode == 2 and p.stdout == "" and "--ten" in p.stderr, (p.returncode, p.stdout, p.stderr)


# ══ UI · khung đã có chỗ ở góc phải (`ung_dung.js` đọc `FLS_PHIEN.actor`) ═════════════════════════════════
def test_UI_phien_js_qua_cong_hien_TEN_TAI_KHOAN__khong_phai_email_hay_ten_the_chung(cong_chay):
    """Khung (`fls/web/tep/ung_dung.js`) in `kế toán · <FLS_PHIEN.actor>` ở góc phải. `phien.js` bake `actor` lúc dựng
    (ở staging = `--nguoi-ky`); qua phiên đăng nhập, `actor` trong `phien.js` phải là TÊN TÀI KHOẢN."""
    pv = web_phuc_vu.lam_nguoi_phuc_vu(
        {"the": _the(), "actor": SUB_THE, "cho_ghi": True, "pham_vi": "lan nap that",
         "the_het_luc": int(time.time()) + 300},
        than_sinh={n: b"//" for n in web_phuc_vu.SINH_TU_NGOAI})
    with _chuoi(cong_chay, phuc_vu=pv) as (ch, may, _):
        ma, ra = ch.goi("GET", "/phien.js", the_gui=False)
        js = ra.get("_tho", "")
        assert ma == 200 and js.startswith("// ⛔ SINH TRONG BO NHO"), (ma, js[:80])
        phien = json.loads(js.split("window.FLS_PHIEN = ", 1)[1].rstrip().rstrip(";"))
        assert phien["actor"] == TEN_TK, phien["actor"]
        assert EMAIL_IAP not in js and SUB_THE not in js
        # thẻ trong phien.js vẫn là thẻ cửa phát (cửa còn xét nó) — ⛔ đổi
        assert phien["the"] == _the() or phien["the"].count(".") == 2


# ══ đường nối ở BIÊN: cổng ⛔ chuyển tên hỏng · CLI cửa đọc biến · script Cloud Run bật biến ═══════════════════
def test_Q1_1_cong_gan_DUNG_ten_phien_va_KHONG_gan_gi_khi_ten_la_email__soi_o_phia_cua_GIA(cong_chay):
    """Soi phía CỬA GIẢ (ghi lại header nhận được) — ⛔ dựa vào bước từ chối của cửa thật: cổng ⛔ được chuyển một tên có
    `@` cho cửa, kể cả khi cửa sẽ chặn (hai lớp, mỗi lớp một bài). Có đối chứng DƯƠNG: tên hợp lệ ⇒ header đúng giá trị."""
    for ten, mong in ((TEN_TK, [TEN_TK]), ("ke.toan@apero.vn", [])):
        cua_gia = G._cua_gia()
        p, cong, _ = cong_chay(cua=cua_gia, ban_ghi=json.dumps({"ten": ten, "bam": G.DN.bam(MK_GIA)}))
        jwt = G.ky(G.than_dung(email=EMAIL_IAP))
        ma, _, hd = G._dang_nhap(cong, jwt, ten=ten, mk=MK_GIA)
        assert ma == 303
        ck, _ = G._cookie(hd)
        dau = {G.C.HEADER_IAP: jwt, "Cookie": ck, "Authorization": "Bearer the-gia", "Content-Type": "application/json",
               G.C.HEADER_TAI_KHOAN.lower(): "NguoiMaoDanh"}
        ma, _, _ = G._goi(cong, f"{V}/ledger/1/adjust", dau, "POST", b"{}")
        assert ma == 207 and len(cua_gia.thay) == 1, "yêu cầu phải tới cửa giả đúng MỘT lần"
        nhan = [v for k, v in cua_gia.thay[0][2].items() if k.lower() == G.C.HEADER_TAI_KHOAN.lower()]
        assert nhan == mong, (ten, nhan)
        assert EMAIL_IAP not in json.dumps(cua_gia.thay[0][2]), "email IAP ⛔ rò sang cửa"


def _chay_cua_cli(env_them: dict, cong: int, *them_doi_so: str):
    env = dict(os.environ, PYTHONUTF8="1", FLS_JWT_SECRET=KHOA, PG_DSN=dsn_test())      # ⛔ kho THẬT — chỉ kho TEST
    env.pop("FLS_CUA_TAI_KHOAN_PHIEN", None)
    env.update(env_them)
    return subprocess.Popen([sys.executable, str(G.H.GOC / "tools" / "chay_cua.py"), "--cong", str(cong),
                             "--actor", SUB_THE, *them_doi_so], env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)


@pytest.mark.parametrize("bien,mong_khong_header,mong_co_header", [
    ({}, 200, 400),                                  # cửa cũ: `sub` của thẻ; header lạ ⇒ 400
    ({"FLS_CUA_TAI_KHOAN_PHIEN": "1"}, 401, 200),    # bật: thiếu header ⇒ 401; có ⇒ 200
])
def test_Q1_1_chay_cua_CLI_bat_tai_khoan_phien_CHI_khi_biet_FLS_CUA_TAI_KHOAN_PHIEN_1(bien, mong_khong_header, mong_co_header):
    """Dây nối `FLS_CUA_TAI_KHOAN_PHIEN` → `--tai-khoan-phien` → `dung_may(tai_khoan_phien=…)` đo bằng TIẾN TRÌNH `chay_cua.py`
    THẬT (kho TEST, chỉ đọc). Cả hai chiều: không biến ⇒ cửa cũ; biến = 1 ⇒ chế độ tài khoản phiên."""
    cong = G._cong_trong()
    p = _chay_cua_cli(bien, cong)
    try:
        assert G._doi(cong, 60), p.communicate(timeout=5)
        d = {"Authorization": f"Bearer {_the()}"}
        ma, _, _ = G._goi(cong, f"{V}/gates", d)
        assert ma == mong_khong_header, ma
        ma, _, _ = G._goi(cong, f"{V}/gates", {**d, G.C.HEADER_TAI_KHOAN: TEN_TK})
        assert ma == mong_co_header, ma
    finally:
        p.terminate()
        p.communicate(timeout=15)


def test_Q1_1_script_Cloud_Run_BAT_biến_TRUOC_khi_goi_vao_sh_con_vao_sh_KHONG_bat():
    """Đường VM (`vao.sh` thẳng, không cổng `/login`) ⛔ được bật chế độ tài khoản phiên (ai chạm loopback cũng tự khai được
    tên) ⇒ biến chỉ ở `vao_cloud_run.sh`, đặt TRƯỚC dòng gọi `vao.sh`; `vao.sh` ⛔ nhắc tới nó."""
    cr = (G.APP / "vao_cloud_run.sh").read_text(encoding="utf-8").splitlines()
    ban = [i for i, d in enumerate(cr) if d.strip() == "export FLS_CUA_TAI_KHOAN_PHIEN=1"]
    goi = [i for i, d in enumerate(cr) if "tools/staging/app/vao.sh" in d and d.lstrip().startswith("FLS_STG_CONG=")]
    assert len(ban) == 1 and len(goi) == 1 and ban[0] < goi[0], (ban, goi)
    assert "FLS_CUA_TAI_KHOAN_PHIEN" not in (G.APP / "vao.sh").read_text(encoding="utf-8")


# ══════════════════════════════════════════════════════════════════════════════════════════════════════
# VÒNG SỬA SAU R1 (`KQ-401`) — mỗi bài dưới đây ĐỎ trước bản sửa, rồi chứng minh ĐỎ bằng đột biến (`BG-400` §"Vòng sửa")
# ══════════════════════════════════════════════════════════════════════════════════════════════════════
def _dung_may_voi(dia_chi: str, **kw):
    cu = os.environ.get(the.BIEN_KHOA)
    os.environ[the.BIEN_KHOA] = KHOA
    try:
        return cua.dung_may(_mo_doc(), cong=0, dia_chi=dia_chi, mo_ghi=_mo_ghi(), tai_khoan_phien=True, **kw)
    finally:
        if cu is None:
            os.environ.pop(the.BIEN_KHOA, None)
        else:
            os.environ[the.BIEN_KHOA] = cu


# ── Q1-R1-01 (CHẶN) · header mang DANH TÍNH chỉ được tin khi cửa CHỈ nghe loopback — NO trong MÃ ──────────
@pytest.mark.parametrize("dia_chi", ["0.0.0.0", "192.0.2.7", "10.1.2.3", "", "::", "LOCALHOST"])
def test_Q1_R1_01_cua_BAT_tai_khoan_phien_ma_nghe_NGOAI_loopback_thi_dung_may_NO(dia_chi):
    """`tai_khoan_phien=True` biến header `X-FLS-Tai-Khoan` thành GỐC TIN CẬY của `actor` — một cửa lỡ nghe `0.0.0.0` cho
    BẤT KỲ ai có thẻ (thẻ nằm sẵn trong `phien.js`) tự khai mình là ai. R1 đo: từ IP ngoài loopback `192.0.2.2`, thẻ hợp lệ +
    header giả ⇒ 200, kho lưu `actor` giả. Hàng rào phải là NO trong MÃ (cùng khuôn `kiem_phuc_vu_tep`), ⛔ quy ước dựng.
    `""` = mọi giao diện (⛔ `http.server` coi như `0.0.0.0`) ⇒ cũng NO."""
    with pytest.raises(RuntimeError) as e:
        m = _dung_may_voi(dia_chi)
        m.server_close()          # (nếu `dung_may` ⛔ NO thì đóng ổ cắm trước khi bài đỏ — ⛔ để rò cổng)
    assert "tai_khoan_phien" in str(e.value) and repr(dia_chi) in str(e.value), str(e.value)


@pytest.mark.parametrize("dia_chi", ["127.0.0.1", "localhost"])
def test_Q1_R1_01_cua_BAT_tai_khoan_phien_tren_loopback_thi_dung_duoc(dia_chi):
    """Chiều ngược (`Đ5`): NO chỉ dành cho địa chỉ ngoài loopback — `127.0.0.1` · `localhost` vẫn dựng được."""
    m = _dung_may_voi(dia_chi)
    m.server_close()


def test_Q1_R1_01_kiem_tai_khoan_phien_nhan_ca_IPv6_loopback_va_tu_choi_dia_chi_la():
    """`::1` ⛔ bind được bằng `http.server` mặc định (AF_INET) ⇒ đo thẳng hàm kiểm — cùng `LOOPBACK` với `kiem_phuc_vu_tep`."""
    for ok in sorted(cua.LOOPBACK):
        cua.kiem_tai_khoan_phien(ok)
    assert "::1" in cua.LOOPBACK, "mẫu số: bài phải có ca IPv6 loopback"
    for sai in ("0.0.0.0", "::", "192.0.2.7", ""):
        with pytest.raises(RuntimeError):
            cua.kiem_tai_khoan_phien(sai)


@pytest.mark.parametrize("bien,co", [({}, ["--tai-khoan-phien"]), ({"FLS_CUA_TAI_KHOAN_PHIEN": "1"}, [])],
                         ids=["co_CLI", "bien_moi_truong_Cloud_Run"])
def test_Q1_R1_01_CLI_chay_cua_dia_chi_0_0_0_0_cung_tai_khoan_phien_thi_KHONG_chay(bien, co):
    """Cả hai đường bật (cờ CLI · biến `FLS_CUA_TAI_KHOAN_PHIEN=1` mà `vao_cloud_run.sh` đặt) + `--dia-chi 0.0.0.0` ⇒ tiến
    trình THOÁT ≠ 0 ngay lúc dựng, lời lỗi gọi tên `tai_khoan_phien` — ⛔ chờ BÁO CÁO `nghe_cua` sau deploy."""
    cong = G._cong_trong()
    p = _chay_cua_cli(bien, cong, "--dia-chi", "0.0.0.0", *co)
    try:
        try:
            _, loi = p.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate(timeout=15)
            pytest.fail("⛔ cửa vẫn CHẠY khi bật tai_khoan_phien trên 0.0.0.0 (không thoát sau 60 s)")
    finally:
        if p.poll() is None:
            p.kill()
    assert p.returncode != 0 and "tai_khoan_phien" in loi, (p.returncode, loi[-600:])


# ── Q1-R1-02 (NÊN SỬA) · 403 chế độ đọc đứng TRƯỚC khi đọc thân — với đầu vào XẤU, ⛔ chỉ `{}` sạch ───────────
THAN_XAU = [("khong_than", None, None),
            ("json_hong", b"{x", "application/json"),
            ("text_plain", b"{}", "text/plain"),
            ("qua_64KB", b'{"a":"' + b"x" * 70000 + b'"}', "application/json")]


def _goi_tho(may, pt: str, duong: str, tho: bytes | None, ct: str | None, dau: dict | None = None):
    """Như `_goi` nhưng thân THÔ + `Content-Type` tuỳ ý. Thử lại ≤ 3 lần CHỈ khi nối bị ngắt (cửa 403 rồi đóng khi thân còn
    chưa đọc ⇒ RST có thể tới trước câu trả lời — ⛔ phải một bản vá thoái lui mới cho 403 sạch)."""
    loi = None
    for _ in range(3):
        c = http.client.HTTPConnection(*may.server_address, timeout=15)
        de = {"Authorization": f"Bearer {_the()}", **(dau or {})}
        if ct:
            de["Content-Type"] = ct
        try:
            c.request(pt, duong, body=tho, headers=de)
            r = c.getresponse()
            d = r.read()
            return r.status, (json.loads(d) if d else {})
        except ConnectionError as e:
            loi = e
        finally:
            c.close()
    raise loi


@pytest.mark.parametrize("ten_than,tho,ct", THAN_XAU, ids=[x[0] for x in THAN_XAU])
def test_Q1_R1_02_che_do_DOC_403_TRUOC_khi_doc_than__16_tuyen_x_moi_kieu_than_xau(ten_than, tho, ct):
    """Đột biến R1 `M1` (đọc thân TRƯỚC kiểm chế độ đọc) sống vì mọi ca cũ gửi `{}` sạch. Cùng 16 tuyến × 4 kiểu thân xấu
    (không thân · JSON hỏng · `text/plain` · 70.000 byte > 64 KB) ⇒ vẫn **403** `FLS-CHE-DO-DOC` — ⛔ 400/413."""
    assert len(TUYEN_GHI) >= SAN_TUYEN_GHI
    sai = []
    with _cua_that(ghi=False) as may:
        for t in TUYEN_GHI:
            ma, ra = _goi_tho(may, t.phuong_thuc, _duong(t), tho, ct)
            if not (ma == 403 and ra.get("error", {}).get("code") == "FLS-CHE-DO-DOC"):
                sai.append((t.ham, ma, ra.get("error", {}).get("code")))
    assert not sai, f"⛔ {len(sai)}/{len(TUYEN_GHI)} tuyến ⛔ 403 với thân «{ten_than}»: {sai}"


# ── Q1-R1-03 · cổng GỠ/GHI ĐÈ mọi cách viết tên header mà BÊN NHẬN có thể coi là `X-FLS-Tai-Khoan` ───────────
def _cua_ghi_lai():
    """Cửa GIẢ ghi lại TOÀN BỘ cặp (tên, giá trị) — kể cả header lặp (⛔ `dict(headers)` nuốt lặp)."""
    class T(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _di(self):
            n = int(self.headers.get("Content-Length") or 0)
            self.server.thay.append((self.command, self.path, list(self.headers.items())))
            if n:
                self.rfile.read(n)
            b = b'{"data":"tu-cua"}'
            self.send_response(207)
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        do_GET = do_POST = _di
    sv = G._May(("127.0.0.1", 0), T)
    sv.thay = []
    threading.Thread(target=sv.serve_forever, daemon=True).start()
    return sv


def _tho_qua_cong(cong: int, jwt: str, ck: str, dong_them: bytes):
    """Gửi MỘT yêu cầu `POST` bằng byte THÔ (⛔ `http.client` — nó chuẩn hoá tên header) qua cổng; trả (mã, thân)."""
    yeu = (b"POST /api/fls/v1/ledger/1/adjust HTTP/1.1\r\nHost: x\r\n"
           + f"{G.C.HEADER_IAP}: {jwt}\r\nCookie: {ck}\r\n".encode()
           + b"Authorization: Bearer the-gia\r\nContent-Type: application/json\r\nContent-Length: 2\r\n"
           + dong_them + b"\r\n{}")
    s = socket.create_connection(("127.0.0.1", cong), timeout=15)
    try:
        s.sendall(yeu)
        buf = b""
        while b"\r\n\r\n" not in buf:
            d = s.recv(65536)
            if not d:
                break
            buf += d
        dau, _, thân = buf.partition(b"\r\n\r\n")
        ma = int(dau.split(b" ", 2)[1])
        m = re.search(rb"(?i)content-length:\s*(\d+)", dau)
        n = int(m.group(1)) if m else 0
        while len(thân) < n:
            d = s.recv(65536)
            if not d:
                break
            thân += d
        return ma, thân
    finally:
        s.close()


MA = b"NguoiMaoDanh"
BIEN_THE_TEN_HEADER = [
    ("chuan", b"X-FLS-Tai-Khoan: " + MA + b"\r\n", 207),
    ("thuong", b"x-fls-tai-khoan: " + MA + b"\r\n", 207),
    ("HOA", b"X-FLS-TAI-KHOAN: " + MA + b"\r\n", 207),
    ("lap_hai_lan", b"X-FLS-Tai-Khoan: " + MA + b"\r\nX-FLS-Tai-Khoan: KeKhac\r\n", 207),
    ("cach_truoc_dau_hai_cham", b"X-FLS-Tai-Khoan : " + MA + b"\r\n", 207),
    ("tab_truoc_dau_hai_cham", b"X-FLS-Tai-Khoan\t: " + MA + b"\r\n", 207),
    ("X_FLS_khac", b"X-FLS-Actor: " + MA + b"\r\nX-FLS-Nguoi-Ky: " + MA + b"\r\n", 207),
    ("Connection_liet_ke_ten", b"Connection: close, X-FLS-Tai-Khoan\r\nX-FLS-Tai-Khoan: " + MA + b"\r\n", 207),
    ("gach_duoi_toan_bo", b"X_FLS_Tai_Khoan: " + MA + b"\r\n", 207),
    ("gach_duoi_lai", b"X-FLS_Tai-Khoan: " + MA + b"\r\n", 207),
    ("gach_duoi_thuong", b"x_fls_tai_khoan: " + MA + b"\r\n", 207),
    ("obs_fold_cach", b"X-Dem: a\r\n X-FLS-Tai-Khoan: " + MA + b"\r\n", 400),
    ("obs_fold_tab", b"X-Dem: a\r\n\tX-FLS-Tai-Khoan: " + MA + b"\r\n", 400),
]


@pytest.mark.parametrize("ten,dong,mong_ma", BIEN_THE_TEN_HEADER, ids=[x[0] for x in BIEN_THE_TEN_HEADER])
def test_Q1_R1_03_cong_GO_moi_cach_viet_header_ten_tai_khoan_cua_khach__cua_chi_thay_DUNG_MOT_cua_cong(cong_chay, ten, dong, mong_ma):
    """12+ cách viết (hoa/thường · lặp · dấu cách/tab trước `:` · GẠCH DƯỚI · gập dòng obs-fold · `Connection` liệt kê tên).
    Cửa GIẢ ghi lại MỌI cặp header nó nhận: ⛔ còn header nào mà (tên thường, `_`→`-`) = `x-fls-tai-khoan` ngoài MỘT cái
    cổng gắn; ⛔ còn tên chứa `fls` nào khác; ⛔ giá trị nào mang `\\r`/`\\n`/tên giả. Gập dòng ⇒ cổng TỪ CHỐI 400 (RFC 7230
    §3.2.4: proxy phải từ chối hoặc thay), cửa nhận 0 yêu cầu. Đối chứng DƯƠNG: `chuan` ⇒ vẫn tới cửa, đúng MỘT header."""
    cua_gia = _cua_ghi_lai()
    ban_ghi = json.dumps({"ten": TEN_TK, "bam": G.DN.bam(MK_GIA)})
    p, cong, _ = cong_chay(cua=cua_gia, ban_ghi=ban_ghi)
    jwt = G.ky(G.than_dung(email=EMAIL_IAP))
    ma, _, hd = G._dang_nhap(cong, jwt, ten=TEN_TK, mk=MK_GIA)
    assert ma == 303
    ck, _ = G._cookie(hd)
    ma, than = _tho_qua_cong(cong, jwt, ck, dong)
    assert ma == mong_ma, (ten, ma, than[:200])
    if mong_ma != 207:
        assert cua_gia.thay == [], f"⛔ yêu cầu bị từ chối vẫn tới cửa: {cua_gia.thay}"
        return
    assert len(cua_gia.thay) == 1, cua_gia.thay
    items = cua_gia.thay[0][2]
    ten_tk = [v for k, v in items if k.lower().replace("_", "-") == "x-fls-tai-khoan"]
    assert ten_tk == [TEN_TK], (ten, items)
    assert [k for k, _ in items if "fls" in k.lower()] == [G.C.HEADER_TAI_KHOAN], (ten, items)
    assert not [v for _, v in items if "\r" in v or "\n" in v or MA.decode() in v or "KeKhac" in v], (ten, items)


# ── Q1-R1-04 · đường HIỂN THỊ tên (`phien.js`) cũng cần bài ca XẤU + Q1-R1-05 · thiếu header ⇒ KHÔNG in tên đã dựng ──
def _phien_tu_js(js: str) -> dict:
    return json.loads(js.split("window.FLS_PHIEN = ", 1)[1].rstrip().rstrip(";"))


def _pv_phien():
    return web_phuc_vu.lam_nguoi_phuc_vu(
        {"the": _the(), "actor": SUB_THE, "cho_ghi": True, "pham_vi": "lan nap that",
         "the_het_luc": int(time.time()) + 300},
        than_sinh={n: b"//" for n in web_phuc_vu.SINH_TU_NGOAI})


@pytest.mark.parametrize("gt", ['<img src=x onerror=1>', 'a"b', "a b", "ke.toan@apero.vn", "x" * 65, "</script><script>1</script>"])
def test_Q1_R1_04_phien_js_KHONG_in_ten_sai_mau__va_KHONG_roi_ve_ten_da_dung(gt):
    """Tên SAI mẫu ở `X-FLS-Tai-Khoan` ⇒ `FLS_PHIEN.actor` ⛔ bằng chuỗi ấy (R1 `M6`: nhánh tệp tĩnh đưa header THÔ vào)
    và (R1-05) ⛔ rơi về `actor` đã dựng — khung in `⛔ chưa biết ai đang làm`."""
    with _cua_that(ghi=False, tai_khoan_phien=True, phuc_vu=_pv_phien()) as may:
        ma, ra = _goi(may, "GET", "/phien.js", None, {G.C.HEADER_TAI_KHOAN: gt}, the_gui=False)
    js = ra.get("_tho", "")
    assert ma == 200 and js.startswith("// ⛔ SINH TRONG BO NHO"), (ma, js[:80])
    assert gt not in js, "tên sai mẫu lọt vào phien.js"
    assert "actor" not in _phien_tu_js(js), _phien_tu_js(js)


def test_Q1_R1_05_phien_js_cua_BAT_ma_THIEU_header_thi_bo_actor__cua_TAT_van_in_actor_da_dung():
    """Cờ BẬT + `phien.js` đến KHÔNG header (cổng ⛔ gắn được tên — bí mật hỏng): `FLS_PHIEN` ⛔ có `actor` ⇒ khung in câu
    sẵn có `⛔ chưa biết ai đang làm` (`ung_dung.js:63`), ⛔ một địa chỉ email đã dựng trong lúc API trả 401. Chiều ngược:
    cờ TẮT ⇒ `actor` đã dựng như cũ; header HỢP LỆ ⇒ đúng tên đó."""
    with _cua_that(ghi=False, tai_khoan_phien=True, phuc_vu=_pv_phien()) as may:
        ma, ra = _goi(may, "GET", "/phien.js", None, None, the_gui=False)
        assert ma == 200 and "actor" not in _phien_tu_js(ra["_tho"])
        ma, ra = _goi(may, "GET", "/phien.js", None, {G.C.HEADER_TAI_KHOAN: TEN_TK}, the_gui=False)
        assert _phien_tu_js(ra["_tho"])["actor"] == TEN_TK
    with _cua_that(ghi=False, tai_khoan_phien=False, phuc_vu=_pv_phien()) as may:
        ma, ra = _goi(may, "GET", "/phien.js", None, None, the_gui=False)
        assert _phien_tu_js(ra["_tho"])["actor"] == SUB_THE


# ── Q1-R1-07 · đường ĐỌC qua chuỗi (GET) cũng phải mang tên — ⛔ dựa vào một bài CŨ ───────────────────────────
def test_Q1_R1_07_GET_qua_chuoi_phien_200__cung_cua_ay_ma_khong_header_thi_401(cong_chay):
    """Đột biến R1 `M5` (cổng chỉ gắn header khi ⛔ GET) sống ở 19 bài Q1 vì chúng chỉ `POST` + `GET /phien.js`. Nếu thoái
    lui, MỌI `GET` API qua cổng ⇒ 401 ⇒ màn chết."""
    with _chuoi(cong_chay) as (ch, may, _):
        for duong in (f"{V}/gates", f"{V}/ledger?limit=1"):
            ma, ra = ch.goi("GET", duong)
            assert ma == 200, (duong, ma, ra)
        ma, _ = _goi(may, "GET", f"{V}/gates")          # cùng cửa, ⛔ qua cổng ⇒ thiếu tên ⇒ 401
        assert ma == 401


# ── Q1-R1-08 · ⛔ ghim TÊN THẬT của tài khoản vào mã/bài Q1 ──────────────────────────────────────────────────
def test_Q1_R1_08_ma_va_bai_Q1_KHONG_ghim_ten_that_cua_tai_khoan():
    """WO-399: *"⛔ ghim tên thật trong repo nếu bài không cần"*. Bài này dựng chuỗi từ HAI mảnh để chính nó ⛔ chứa tên."""
    that = "Honduras" + "Gesha"
    tep = [G.H.GOC / "fls" / "api" / "tai_khoan_phien.py", G.H.GOC / "tests" / "api" / "test_actor_phien.py"]
    assert len(tep) == 2 and all(t.is_file() for t in tep), tep          # mẫu số (Đ3)
    co = [t.name for t in tep if that in t.read_text(encoding="utf-8")]
    assert not co, f"⛔ tên thật ghim ở: {co}"
