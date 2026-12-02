"""Cua HTTP — **mong**: doc yeu cau, tra loi, ⛔ khong mot luat nghiep vu nao.

★ Dung thu vien chuan (`http.server`), ⛔ khong khung web. Ly do: kho nay co
**ba** goi phu thuoc va cua doc `P4` chi can dinh tuyen + JSON. Doi lai: ⛔ khong
co ASGI, ⛔ khong co tai lieu tu sinh. Neu ve sau can chung thi thay `cua.py`,
⛔ dung nhoi vao no.

⛔⛔ **Ba dieu file nay tu choi, va chung la thiet ke chu khong phai su cham tre:**

  ⓐ **Khong co chia khoa thi khong mo cua.** `FLS_JWT_SECRET` trong ⇒ may **tu
    choi chay**. ⛔ Khong co che do "cho qua tam thoi".
  ⓑ **Ket noi phai bi PostgreSQL chan ghi.** Truoc khi nhan yeu cau dau tien,
    may kiem `default_transaction_read_only = on`; khong phai thi **tu choi
    chay**. Mot cua doc chi-doc-vi-quy-uoc la mot cua se ghi vao mot ngay nao
    do — meo nay da bat that mot bai test dang `CREATE TABLE` len so that.
  ⓒ **Khong lay `run_id` "ca kho" tu nguoi goi.** Xem `xu_ly.pham_vi_cua_yeu_cau`.
  ⓓ ⭐ **HAI duong noi kho, va duong nao dung cho tuyen nao la do BANG TUYEN
    quyet, ⛔ khong do ham xu ly quyet.** Duong DOC bi PostgreSQL chan ghi;
    duong GHI thi khong. Mot tuyen khai `ghi=False` ⇒ ham cua no **khong bao gio
    nhin thay** ket noi ghi duoc. Nho vay `P5` mo cua ghi ma ⛔ khong lam yeu
    dieu ⓑ cua `P4` mot chut nao.

★ `fls/api` ⛔ khong duoc import `fls.db` (co rang buoc `import-linter`): ket noi
duoc **truyen vao** tu ngoai (`tools/chay_cua.py`). Nho vay cua doc khong co
duong nao tu mo ket noi ghi duoc, ke ca khi ai do go nham.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, ContextManager

from fls.api import bao, bang_tuyen, tai_khoan_phien
from fls.api.the import Nguoi, TheKhongHopLe, khoa, kiem, tu_dau_de
from fls.api.xu_ly import (HAM, LoiCua, TepTai, YeuCau, dau_tai_ve,
                           pham_vi_cua_yeu_cau)

# Kieu cua ham mo ket noi: mot `with` cho ra doi tuong ket noi DB.
MoKetNoi = Callable[[], ContextManager[Any]]

# ⭐ `P6`: ham phuc vu TEP TINH. `duong` → `(kieu_noi_dung, than)`, hay `None`.
# ⛔⛔ Cung khuon "ket noi duoc truyen vao": tang cua ⛔ khong biet `fls.web` ton
# tai, no chi goi cai duoc dua cho. Nho vay ⓐ rang buoc `import-linter` giu
# duoc mui ten mot chieu, va ⓑ mac dinh `None` ⇒ cua `P4`/`P5` chay **y het**
# nhu truoc, ⛔ khong mot byte khac.
# ⭐ Q1 (`WO-399`): khi cua BAT `tai_khoan_phien`, ham nhan THEM MOT doi so — ten tai khoan phien (hay `None`) — de
#   `phien.js` hien dung ten o goc phai; `None` = ⛔ co ten hop le ⇒ `phien.js` BO `actor` (`Q1-R1-05`).
#   Cua TAT ⇒ van goi `pv_tep(duong)` MOT doi so, y nhu truoc.
PhucVuTep = Callable[..., "tuple[str, bytes] | None"]

# ⛔ Dia chi may DUOC phep kiem nhiem phuc vu tep. Ban TRANG.
LOOPBACK: frozenset[str] = frozenset({"127.0.0.1", "::1", "localhost"})


def _trong_vung_cua(duong: str) -> bool:
    """⛔ `True` neu duong thuoc vung cua API — tep tinh ⛔ khong duoc cham vao.

    ⚠ Phai chan ca `/api/fls/v1` **tran** lan `/api/fls/v1/...`: neu chi chan
    dang co gach cheo thi mot tep khai o dung `/api/fls/v1` se **gia lam mot
    cau tra loi that**, va no se ⛔ khong co `meta`/`error` — man hinh doc no
    thanh du lieu.
    """
    t = bang_tuyen.TIEN_TO
    return duong == t or duong.startswith(t + "/")


# Than yeu cau toi da. 64 KB du cho moi phep ghi that (mot gia tri + ly do).
THAN_TOI_DA = 64 * 1024


class _May(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, dia_chi, xu_ly, mo_doc: MoKetNoi,
                 mo_ghi: MoKetNoi | None, k: bytes,
                 phuc_vu_tep: PhucVuTep | None = None,
                 tep_do: str | os.PathLike | None = None,
                 tep_hd2: str | os.PathLike | None = None,
                 tai_khoan_phien: bool = False,
                 goi_job: Callable[..., Any] | None = None):
        super().__init__(dia_chi, xu_ly)
        # ⭐ LAT 02/12 · `WO-423`: ham TIEM `goi_job(lo_id, buoc)` cua lan D — cua ⛔ tu biet Job o dau. `None` ⇒ tuyen can Job
        # tra 503 `FLS-JOB-CHUA-CAU-HINH` (⛔ im lang).
        self.goi_job = goi_job
        self.mo_doc = mo_doc
        # ⭐ Q1 (`WO-399`): `True` ⇒ `actor` = ten tai khoan phien cong `/login` gan (`X-FLS-Tai-Khoan`), ⛔ `sub` cua
        # the. MAC DINH `False` ⇒ cua cu y nguyen. Xem `fls/api/tai_khoan_phien.py` (luat ⓐ…ⓓ).
        self.tai_khoan_phien = tai_khoan_phien
        # ⭐ CG1 (`WO-101`): tệp đo của cổng HD1 — TRUYỀN VÀO như `mo_doc`, ⛔ cửa tự chọn.
        # `None` ⇒ `FINAL` + `HD1_THANG` "CHƯA ĐO ĐƯỢC" (⛔ xanh). Xem `xu_ly.YeuCau.tep_do`.
        self.tep_do = tep_do
        self.tep_hd2 = tep_hd2          # ⭐ CG2 (`WO-208`): `hd2_cong.json`, TRUYỀN VÀO như `tep_do`
        # `None` ⇒ may chay o che do CHI DOC: moi tuyen ghi tra 405. Khai tuong
        # minh, ⛔ khong am tham cho ghi bang ket noi doc (se loi kho, kho hieu).
        self.mo_ghi = mo_ghi
        self.khoa = k
        # `None` ⇒ ⛔ KHONG phuc vu tep tinh nao. Mac dinh, va do la mac dinh
        # dung: mot cua doc so tien that ⛔ khong nen kiem nhiem may chu web
        # tru khi ai do go tuong minh.
        self.phuc_vu_tep = phuc_vu_tep


class _Tay(BaseHTTPRequestHandler):
    # ⛔ Khong khoe ten/phien ban may chu.
    server_version = "fls"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    # ── cac phuong thuc ─────────────────────────────────────────────────
    def do_GET(self) -> None:          # noqa: N802
        self._di("GET")

    def do_POST(self) -> None:         # noqa: N802
        self._di("POST")

    def do_PUT(self) -> None:          # noqa: N802
        self._di("PUT")

    def do_DELETE(self) -> None:       # noqa: N802
        self._di("DELETE")

    def do_PATCH(self) -> None:        # noqa: N802
        self._di("PATCH")

    # ── loi ────────────────────────────────────────────────────────────
    def log_message(self, dinh_dang: str, *doi_so) -> None:
        """Ghi gon ra stderr. ⛔ Khong ghi de `Authorization`.

        ⛔⛔ **Khong ghi duoc nhat ky thi ⛔ KHONG duoc keo cua chet theo.**
        Ngay `03/09` may dang chay bi mat dau ra *(phien nen ket thuc, dau kia
        cua ong dan dong lai)*: moi yeu cau vao la `log_message` **no
        `BrokenPipeError`** truoc khi kip tra loi ⇒ cong **van MO** nen nhin
        nhu dang song, ma ⛔ khong tra loi gi ca. Owner bao *"toi khong mo
        duoc"*, va `netstat` van bao `LISTENING`.

        ⇒ Do la lop hong te nhat: **im lang va trong nhu binh thuong**. Mot cai
        cua ⛔ khong ghi duoc nhat ky van phai **tra loi**; mat nhat ky la mat
        mot lop kiem soat, con mat cau tra loi la mat ca cai cua.

        ⚠ Va ⛔ khong nuot **moi** loi: chi nuot loi cua **duong ghi nhat ky**
        (`OSError`/`ValueError` khi dau ra da dong). Mot loi khac lot vao day
        van phai noi.
        """
        try:
            sys.stderr.write("fls-api %s\n" % (dinh_dang % doi_so))
        except (BrokenPipeError, ValueError, OSError):
            # ⛔ ⛔ Khong thu ghi lai, ⛔ khong doi sang `stdout` — dau ra kia co
            # the cung da dong, va mot vong thu-lai o day se lam chet dung cai
            # thu no dang cuu.
            pass

    def _tra(self, http: int, than: bytes) -> None:
        self.send_response(http)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(than)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(than)

    # ── ⭐ `P6` · tep tinh ──────────────────────────────────────────────
    def _tra_tep(self, kieu: str, than: bytes) -> None:
        self.send_response(200)
        self.send_header("Content-Type", kieu)
        self.send_header("Content-Length", str(len(than)))
        # ⛔ `no-store` ke ca cho tep tinh: sau mot lan trien khai, mot man
        # hinh cu nam trong bo nho dem trinh duyet se goi cua MOI bang ma CU —
        # va no se trong nhu dang chay dung.
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        # ⛔⛔ ⛔ Khong tep ngoai nao. Man hinh nay ⛔ khong co thu vien
        # (`QĐ-ITL-66`) va ⛔ khong nhung font tu mang ⇒ `'self'` la du, va no
        # chan luon moi duong ma mot doan ma la co the goi ra ngoai. `style`
        # phai cho `unsafe-inline` vi ban ve dung thuoc tinh `style=` tai cho.
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; font-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; "
            "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(than)

    def _loi(self, ma: str, pham_vi: str = "-", chi_tiet: str = "",
             **them) -> None:
        # ⛔⛔ Tu choi mot yeu cau CO THAN ma chua doc than thi ket noi
        # keep-alive con du byte ⇒ yeu cau SAU bi doc lech (bo test bat duoc:
        # log in ra mot "dong yeu cau" chinh la than cua yeu cau truoc).
        # Chua o MOT CHO nay, de moi duong tu choi — ke ca duong them ve sau —
        # deu duoc chua.
        if not getattr(self, "_than_da_doc", False):
            try:
                if int(self.headers.get("Content-Length") or 0) > 0:
                    self.close_connection = True
            except ValueError:
                self.close_connection = True
        http, than = bao.dong_goi_loi(ma, bao.meta(pham_vi), chi_tiet, **them)
        self._tra(http, than)

    # ── than yeu cau ───────────────────────────────────────────────────
    def _tra_tai(self, t: TepTai) -> None:
        """⭐ `WO-423`: tuyen TAI VE — byte NGUYEN, ⛔ boc JSON. `attachment` + `nosniff`: trinh duyet ⛔ doan kieu / ⛔ mo tai cho."""
        self.send_response(200)
        self.send_header("Content-Type", t.kieu)
        self.send_header("Content-Length", str(len(t.than)))
        self.send_header("Content-Disposition", dau_tai_ve(t.ten))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(t.than)

    def _doc_than(self, toi_da: int = THAN_TOI_DA) -> dict:
        """Doc + kiem than JSON. ⛔ Mac dinh la TU CHOI, khong phai "coi nhu rong".

        ⛔ `Content-Length` khong doc duoc, qua to, khong phai JSON, hay khong
        phai mot doi tuong ⇒ **400**. Mot phep ghi doan y nguoi goi la mot phep
        ghi ⛔ khong truy duoc ve sau.
        """
        # ⛔ Tu choi mot than ma **khong doc het** thi ket noi keep-alive con
        # du byte cua yeu cau cu ⇒ yeu cau SAU bi doc lech. Nen moi duong tu
        # choi o day deu **dong ket noi**. (Bo test in ra "Exception occurred
        # during processing of request" — khong bai nao do, nhung mot client
        # THAT se nhan mot loi vo nghia.)
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self.close_connection = True
            raise LoiCua("FLS-BAD-REQUEST",
                         "Content-Length khong doc duoc") from None
        if n <= 0:
            self.close_connection = True
            raise LoiCua("FLS-BAD-REQUEST", "phep ghi phai co than JSON")
        if n > toi_da:
            # ⛔ ⛔ KHONG doc het roi moi tu choi — doc het la lam dung cai viec
            # ma gioi han nay dung ra de tranh.
            self.close_connection = True
            raise LoiCua("FLS-TOO-LARGE",
                         f"than {n} byte > {toi_da} — qua to cho mot phep ghi")
        ct = (self.headers.get("Content-Type") or "").split(";")[0].strip()
        if ct != "application/json":
            self.close_connection = True
            raise LoiCua("FLS-BAD-REQUEST",
                         f"Content-Type={ct!r}, phai la application/json")
        try:
            tho = self.rfile.read(n)
            self._than_da_doc = True
            d = json.loads(tho)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            raise LoiCua("FLS-BAD-REQUEST", f"than khong phai JSON: {e}") from e
        if not isinstance(d, dict):
            raise LoiCua("FLS-BAD-REQUEST", "than phai la mot doi tuong JSON")
        # ⛔⛔ `actor` ⛔ KHONG duoc den tu than yeu cau — no den TU THE. Neu ai
        # gui `actor` thi NO, chu ⛔ khong am tham bo qua: mot cai nut gui
        # `actor` roi thay no bi bo qua la mot ky vong sai da hinh thanh.
        if "actor" in d:
            raise LoiCua("FLS-BAD-REQUEST",
                         "⛔ `actor` khong duoc gui trong than — no lay TU THE "
                         "(`AUD-1`: nhat ky ma nguoi goi tu khai thi vo nghia)")
        return d

    # ── duong di chinh ─────────────────────────────────────────────────
    def _di(self, phuong_thuc: str) -> None:
        self._than_da_doc = False
        p = urllib.parse.urlparse(self.path)
        duong = p.path.rstrip("/") or p.path
        q = {k: v[0] for k, v in urllib.parse.parse_qs(p.query).items()}

        # ⓪ ⭐ `P6` · TEP TINH — **truoc** phep kiem the, va **chi** ngoai vung
        #    cua. Mot trinh duyet ⛔ khong the gan dau de `Authorization` vao
        #    lan tai trang dau tien, nen vo man hinh phai ra duoc truoc the.
        #
        # ⛔⛔ Ba hang rao giu cho phep ngoai le nay ⛔ khong lam yeu cua:
        #   ⓐ **⛔ khong bao gio cham vung cua** — `_trong_vung_cua` chan tuyet
        #     doi, nen `404` vs `405` cua tang cua van ⛔ khong lo mot duong nao.
        #   ⓑ **chi `GET`** — moi phep ghi van di het duong the.
        #   ⓒ **tat mac dinh**, va `dung_may` ⛔ TU CHOI bat no khi may nghe ra
        #     ngoai loopback (xem `dung_may`).
        pv_tep = self.server.phuc_vu_tep
        if (pv_tep is not None and phuong_thuc == "GET"
                and not _trong_vung_cua(duong)):
            if self.server.tai_khoan_phien:
                # ⭐ Q1: ten tai khoan phien (neu cong gan) → `phien.js` hien o goc phai. Thieu/sai ⇒ `None` (⛔ 401 o day:
                # vo man hinh ra TRUOC the; cong da chan nguoi chua dang nhap).
                try:
                    tk: str | None = tai_khoan_phien.doc_tai_khoan(self.headers)
                except TheKhongHopLe:
                    tk = None
                co = pv_tep(duong, tk)
            else:
                co = pv_tep(duong)
            if co is None:
                return self._loi("FLS-NOT-FOUND")
            return self._tra_tep(*co)

        # ⓐ the TRUOC dinh tuyen — nguoi khong co the ⛔ khong duoc biet duong
        #    nao ton tai (404 vs 405 la mot ban do he thong).
        try:
            nguoi: Nguoi = kiem(tu_dau_de(self.headers.get("Authorization")),
                                self.server.khoa)
        except TheKhongHopLe as e:
            self.log_message("401 %s %s (%s)", phuong_thuc, duong, e.chi_tiet)
            return self._loi("FLS-UNAUTHORIZED")

        # ⭐⭐ Q1 (`WO-399`) — `actor`. Sau the, TRUOC dinh tuyen (cung ly do: nguoi chua xac thuc ⛔ duoc biet duong nao
        #    ton tai). BAT ⇒ ten tai khoan phien tu cong `/login`, thieu/sai/lap ⇒ 401 (⛔ roi ve `sub` cua the). TAT ⇒
        #    `sub` cua the nhu truoc, va CO header ⇒ 400 (⛔ im lang bo qua). Xem `fls/api/tai_khoan_phien.py`.
        actor = nguoi.actor
        if self.server.tai_khoan_phien:
            try:
                actor = tai_khoan_phien.doc_tai_khoan(self.headers)
            except TheKhongHopLe as e:
                self.log_message("401 %s %s (%s)", phuong_thuc, duong, e.chi_tiet)
                return self._loi("FLS-UNAUTHORIZED")
        elif self.headers.get(tai_khoan_phien.HEADER) is not None:
            return self._loi("FLS-BAD-REQUEST", chi_tiet=(
                f"⛔ {tai_khoan_phien.HEADER} chi nhan khi cua chay sau cong dang nhap (`tai_khoan_phien`) — "
                f"cua nay lay `actor` tu the"))

        tim = bang_tuyen.tim(phuong_thuc, duong)
        if tim is None:
            if bang_tuyen.duong_ton_tai(duong):
                # Duong co, phuong thuc khong. `P4` chi doc nen moi PUT/DELETE
                # deu ve day — va do la cau tra loi dung, khong phai 501.
                return self._loi("FLS-METHOD")
            return self._loi("FLS-NOT-FOUND")
        tuyen, tham = tim

        try:
            pv = pham_vi_cua_yeu_cau(q)
        except ValueError as e:
            return self._loi("FLS-BAD-REQUEST", chi_tiet=str(e))

        # ⭐ Ket noi do BANG TUYEN chon, ⛔ khong do ham xu ly chon.
        if tuyen.ghi:
            if self.server.mo_ghi is None:
                # ⭐ Q1-2 (`WO-399`): **403** `FLS-CHE-DO-DOC` (⛔ 405 `FLS-METHOD` nhu truoc `v3.2.2`).
                return self._loi("FLS-CHE-DO-DOC", pv.mo_ta(),
                                 "cua nay dang chay o che do CHI DOC")
            mo = self.server.mo_ghi
        else:
            mo = self.server.mo_doc

        try:
            # ⭐ `can_than` ⛔ KHONG phai `ghi`: `POST /nap/xem-truoc`
            #    doc ca mot lo trong than ma ⛔ khong ghi mot dong nao
            #    — va no van chay tren ket noi **bi kho chan ghi**.
            than = self._doc_than(tuyen.than_toi_da or THAN_TOI_DA) if tuyen.can_than else {}
        except LoiCua as e:
            return self._loi(e.ma, pv.mo_ta(), e.chi_tiet)

        try:
            with mo() as conn:
                data, trang_thai = HAM[tuyen.ham](YeuCau(
                    conn=conn, pv=pv, q=q, tham=tham, actor=actor,
                    than=than, tep_do=self.server.tep_do,
                    tep_hd2=self.server.tep_hd2, goi_job=self.server.goi_job))
        except LoiCua as e:
            return self._loi(e.ma, pv.mo_ta(), e.chi_tiet, **e.them)
        except Exception as e:                                   # noqa: BLE001
            # ⛔ Loi trong may ⛔ khong duoc ra ngoai: mot vet ngan xep la mot
            # ban do duong dan + phien ban thu vien. Ghi vao log, tra ma tron.
            self.log_message("500 %s %s: %r", phuong_thuc, duong, e)
            return self._loi("FLS-INTERNAL", pv.mo_ta())

        m = bao.meta(pv.mo_ta(), data_status=trang_thai,
                     run_id=pv.run_id)
        self.log_message("%d %s %s actor=%s", tuyen.http_ok, phuong_thuc, duong,
                         actor)
        if isinstance(data, TepTai):                 # ⭐ `WO-423`: tuyen TAI VE tra byte nguyen, ⛔ JSON
            return self._tra_tai(data)
        self._tra(tuyen.http_ok, bao.dong_goi(data, m))


def kiem_truoc_khi_mo(conn) -> None:
    """⛔ NO neu ket noi con ghi duoc. Goi mot lan luc dung may."""
    from fls.repo.doc_bao_cao import la_chi_doc

    if not la_chi_doc(conn):
        raise RuntimeError(
            "⛔ ket noi cua cua doc con GHI duoc. Truyen vao mot ham mo ket noi "
            "co `SET default_transaction_read_only = on` (xem "
            "`fls.db.kho.noi_chi_doc`). Mot cua doc chi-doc-vi-quy-uoc la mot "
            "cua se ghi vao mot ngay nao do.")


def kiem_duong_ghi(conn) -> None:
    """⛔ NO neu duong GHI lai la mot ket noi chi-doc — loi kho se rat kho hieu."""
    from fls.repo.doc_bao_cao import la_chi_doc

    if la_chi_doc(conn):
        raise RuntimeError(
            "⛔ duong GHI dang la ket noi CHI DOC. Truyen hai ham mo ket noi "
            "KHAC NHAU: `mo_doc` (chi doc) va `mo_ghi` (ghi duoc).")


def kiem_phuc_vu_tep(dia_chi: str) -> None:
    """⛔ NO neu ai do vua bat man hinh tren mot may nghe RA NGOAI.

    ⛔⛔ **Vi sao day la mot cai NO chu ⛔ khong phai mot canh bao.** Vo man hinh
    ra duoc **truoc the** *(trinh duyet ⛔ khong gan duoc dau de o lan tai dau)*,
    va `phien.js` **cho mot cai the**. Tren `127.0.0.1` dieu do co nghia la
    *"ai dang ngoi truoc may nay"* — mot cau tra loi that. Mo ra mang thi no
    thanh *"bat ky ai cham toi cong nay"*, va luc do cai the la mot cai the
    **phat khong cho nguoi la**.

    ⇒ Chua co dang nhap thi ⛔ khong duoc mo ra mang. Day la **`GAP-WEB-01`**:
      *khi nao FLS chay cho nhieu hon mot may, phai co duong dang nhap that*.
    """
    if dia_chi not in LOOPBACK:
        raise RuntimeError(
            f"⛔ dia chi {dia_chi!r} ⛔ khong phai loopback, nen ⛔ khong duoc "
            f"phuc vu man hinh: vo man hinh ra duoc TRUOC the, va `phien.js` "
            f"cho mot cai the. Tren mang do la phat the cho nguoi la. "
            f"⇒ Bo `--cho-web`, hay chay tren 127.0.0.1 (`GAP-WEB-01`).")


def kiem_tai_khoan_phien(dia_chi: str) -> None:
    """⛔ NO neu `tai_khoan_phien` bat ma may nghe RA NGOAI loopback · ISP v3.2.2 Q1, `Q1-R1-01` (R1 `KQ-401`, CHAN).

    ⛔⛔ **Vi sao day la mot cai NO chu ⛔ khong phai loi dan.** Bat `tai_khoan_phien` bien header `X-FLS-Tai-Khoan` thanh
    **GOC TIN CAY cua `actor`** — nhat ky chi con la *"nguoi goi tu khai"* neu ai cham duoc cua ma ⛔ qua cong `/login`.
    R1 do: cua nghe `0.0.0.0` + bat co, tu IP ngoai loopback `192.0.2.2`, the hop le (the nam san trong `phien.js`) +
    header gia ⇒ **200**, kho luu `actor` gia. O cau hinh da giao `vao.sh:70` ep `127.0.0.1`, nhung do la **quy uoc dung**,
    ⛔ la ma — mot header MANG DANH TINH phai doi dieu kien MANH HON mot cai the. Cung khuon `kiem_phuc_vu_tep` (cung
    `LOOPBACK`): cau hinh sai ⇒ ĐO ngay luc dung, ⛔ cho BAO CAO `nghe_cua` sau deploy.

    `""` (moi giao dien — `http.server` coi nhu `0.0.0.0`) cung NO; ⛔ so khop khong phan biet hoa thuong (`LOCALHOST` NO).
    """
    if dia_chi not in LOOPBACK:
        raise RuntimeError(
            f"⛔ tai_khoan_phien bat ma dia chi {dia_chi!r} ⛔ khong phai loopback: header `X-FLS-Tai-Khoan` la GOC TIN CAY "
            f"cua `actor`, nen cua chi duoc nghe {sorted(LOOPBACK)} (sau cong `/login`); mo ra mang thi bat ky ai co the "
            f"(the nam san trong `phien.js`) tu khai minh la ai ⇒ nhat ky vo nghia. ⇒ Bo `tai_khoan_phien`/"
            f"`FLS_CUA_TAI_KHOAN_PHIEN`, hay nghe 127.0.0.1 (`Q1-R1-01`).")


def dung_may(mo_doc: MoKetNoi, cong: int = 8088,
             dia_chi: str = "127.0.0.1",
             mo_ghi: MoKetNoi | None = None,
             phuc_vu_tep: PhucVuTep | None = None,
             tep_do: str | os.PathLike | None = None,
             tep_hd2: str | os.PathLike | None = None,
             tai_khoan_phien: bool = False,
             goi_job: Callable[..., Any] | None = None) -> _May:
    """Dung may (chua chay). ⛔ NO neu thieu khoa hay ket noi sai loai.

    `mo_ghi=None` ⇒ che do **CHI DOC**: moi tuyen ghi tra **`403` `FLS-CHE-DO-DOC`**
    *(Q1-2, `WO-399` — truoc day `405`)*. Khai tuong minh, ⛔ khong am tham cho ghi bang duong doc.

    ⭐ `tai_khoan_phien` *(ISP v3.2.2 · Q1, `WO-399`)*: `True` ⇒ `actor` = ten tai khoan phien ma cong `/login` gan vao
    `X-FLS-Tai-Khoan` *(thieu/sai ⇒ 401)*, ⛔ `sub` cua the. Mac dinh `False` ⇒ cua cu y nguyen. ⛔ Bat khi cua KHONG
    nam sau cong `/login`: ai cham duoc loopback cung tu khai duoc ten. Xem `fls/api/tai_khoan_phien.py`.

    ⭐ `tep_do` *(ISP 3.1.2 · Step 7 · CG1)*: đường dẫn tệp đo của cổng HD1 *(`FINAL` ·
    `HD1_THANG` trong `GET /gates`)*. ⛔ Mặc định nào ở tầng này — `None` ⇒ hai cổng
    ấy `dat=None` kèm lý do. Tệp vắng/hỏng lúc chạy ⛔ làm máy từ chối chạy: đó là
    một trạng thái ĐO ĐƯỢC của cổng *("chưa đo được")*, ⛔ phải lỗi cấu hình của cửa.

    ⭐ `tep_hd2` *(Step 30 · CG2)*: đường dẫn `hd2_cong.json` của cổng HD2 theo gói — cùng luật
    với `tep_do` (`None`/vắng/hỏng ⇒ cổng `dat=None`, ⛔ máy từ chối chạy).

    ⛔ Mac dinh chi nghe `127.0.0.1`: cua nay chua qua ra soat an ninh nao va
    dang doc so tien that. Muon mo ra mang thi phai go tuong minh.
    """
    # ⛔⛔ Phep tu choi RE NHAT va DUT KHOAT NHAT dung dau tien. Ban dau toi dat
    # no sau phep mo ket noi — va bai
    # `test_dung_may_TU_CHOI_khi_vua_mo_man_hinh_vua_nghe_ra_mang` **do** vi
    # may di mo mot ket noi vao SO THAT roi moi phat hien no se tu choi. Mot
    # cai NO ma phai cham vao so truoc la mot cai NO dat hon can thiet.
    if phuc_vu_tep is not None:
        kiem_phuc_vu_tep(dia_chi)    # ⛔ NO neu may nghe ra ngoai loopback
    if tai_khoan_phien:
        kiem_tai_khoan_phien(dia_chi)    # ⛔ NO neu header danh tinh ma cua nghe ra ngoai loopback (`Q1-R1-01`)
    k = khoa()                       # ⛔ NO neu thieu FLS_JWT_SECRET
    with mo_doc() as conn:
        kiem_truoc_khi_mo(conn)      # ⛔ NO neu duong DOC con ghi duoc
    if mo_ghi is not None:
        with mo_ghi() as conn:
            kiem_duong_ghi(conn)     # ⛔ NO neu duong GHI lai chi doc
    loi = bang_tuyen.kiem_bang_tuyen()
    if loi:
        raise RuntimeError("⛔ bang tuyen vi pham:\n  - " + "\n  - ".join(loi))
    return _May((dia_chi, cong), _Tay, mo_doc, mo_ghi, k, phuc_vu_tep, tep_do,
                tep_hd2, tai_khoan_phien, goi_job)


def _in_bang_tuyen() -> str:
    return json.dumps(
        [{"phuong_thuc": t.phuong_thuc, "duong": t.duong, "ghi": t.ghi,
          "bang": list(t.bang), "mo_ta": t.mo_ta} for t in bang_tuyen.BANG_TUYEN],
        ensure_ascii=False, indent=2)
