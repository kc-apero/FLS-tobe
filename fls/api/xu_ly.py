"""Cac ham xu ly cua `P4` (doc) + `P5` (ghi). ⛔ **Khong luat nghiep vu o day.**

`03_Dev/03` §5.8 ①: *"router mong, ⛔ khong chua luat — luat o `ledger`/`canon`"*.
Nen moi ham o day chi lam ba viec: doc tham so, goi `fls.repo.*`, don hinh dang
cho JSON. Neu mot ham o day bat dau tinh toan gi thi phep tinh do dat sai cho.

★ Pham vi khong phai tham so cua nguoi goi. Nguoi goi ⛔ khong duoc chon doc
ca kho — `pham_vi_cua_yeu_cau` chi tra hai kha nang: ban trang, hay mot lan nap
CU THE (van qua ban trang). Xem `pham_vi.py`.

★★ **`actor` den TU THE, ⛔ khong tu than yeu cau.** Ham ghi lay `yc.actor` —
tang cua da boc no ra tu the truoc khi goi. Neu de nguoi goi tu khai `actor`
trong than yeu cau thi nhat ky khong con la nhat ky (`AUD-1`), va sau khi
`QĐ-ITL-27` khai tu vai nguoi hau kiem thi do la **lop kiem soat duy nhat con
lai**.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any, Callable

from fls.adapters.pm_join import canon_ref
from fls.cau_hinh import ban_ky, fx, hd, ky, luat_pb, vendor
from fls.cau_hinh import driver as drv_mod
from fls.repo import cau_hinh_repo as chc
from fls.repo import do_mau_so as dms
from fls.repo import ket_qua_agent as kqa
from fls.repo import doc_bao_cao as bc
from fls.repo import lenh_cho as lc
from fls.repo import man_ghep as mg
from fls.repo import ghi_tay as gt
from fls.repo.pham_vi import PhamVi, chi_nap_that, mot_lan_nap


class LoiCua(Exception):
    """Loi mang san ma cua `bao.MA_LOI` + phan `them` de tra ra ngoai."""

    def __init__(self, ma: str, chi_tiet: str = "", **them: Any) -> None:
        super().__init__(ma)
        self.ma = ma
        self.chi_tiet = chi_tiet
        self.them = them


@dataclass(frozen=True)
class YeuCau:
    """Moi thu mot ham xu ly duoc phep biet. ⛔ Khong hon."""

    conn: Any
    pv: PhamVi
    q: dict[str, str]
    tham: dict[str, str]
    actor: str = ""
    than: dict[str, Any] = field(default_factory=dict)
    # ⭐ ISP 3.1.2 · Step 7 · CG1 (`WO-101`): đường dẫn TỆP ĐO của cổng HD1 (`FINAL` ·
    #   `HD1_THANG` — ảnh đóng băng do `tools/do_voi_so_luong.py --ghi` sinh). ⛔⛔ TRUYỀN VÀO, y
    #   khuôn `conn`: tầng cửa ⛔ tự chọn tệp nào để đo, cũng như ⛔ tự mở được kết nối (hợp đồng
    #   tầng 7). `None` ⇒ hai cổng ấy `dat=None` *"CHƯA ĐO ĐƯỢC"* kèm lý do — ⛔ bao giờ "xanh".
    tep_do: Any = None
    # ⭐ CG2 (`WO-208`): đường dẫn `hd2_cong.json` — TRUYỀN VÀO như `tep_do`. `None` ⇒ 4 cổng HD2
    #   cha khai sẵn `dat=None` kèm lý do (⛔ "0 lệch").
    tep_hd2: Any = None
    # ⭐ LÁT 02/12 · `WO-423`: hàm TIÊM `goi_job(lo_id, buoc) -> str | None` của làn D (Cloud Run Job `fls-staging-lo`) — TRUYỀN VÀO
    #   như `conn`/`tep_do`: tầng cửa ⛔ tự biết Job ở đâu. `None` ⇒ tuyến cần Job trả 503 `FLS-JOB-CHUA-CAU-HINH` (⛔ im lặng).
    goi_job: Any = None


def pham_vi_cua_yeu_cau(q: dict[str, str]) -> PhamVi:
    """⛔ Chi hai kha nang. `?run_id=` la giao voi ban trang, khong thay the no.

    ⛔ ⛔ Khong co `?pham_vi=ca_kho`. Doc ca kho la viec cua cong cu soi kho,
    ⛔ khong bao gio la viec cua mot cua HTTP — day la duong ma 194 dong dau
    test se di ra man hinh.
    """
    run = (q.get("run_id") or "").strip()
    return mot_lan_nap(run) if run else chi_nap_that()


# ── boc tham so ───────────────────────────────────────────────────────────
def _so_nguyen(nguon: dict[str, Any], ten: str) -> int | None:
    v = nguon.get(ten)
    v = "" if v is None else str(v).strip()
    if not v:
        return None
    try:
        return int(v)
    except ValueError:
        raise LoiCua("FLS-BAD-REQUEST", f"{ten}={v!r} khong phai so nguyen") from None


def _bat_buoc_int(tham: dict[str, str], ten: str) -> int:
    try:
        return int(tham[ten])
    except (KeyError, ValueError):
        raise LoiCua("FLS-BAD-REQUEST", f"{ten} phai la so nguyen") from None


def _thap_phan(q: dict[str, str], ten: str) -> Decimal | None:
    v = (q.get(ten) or "").strip()
    if not v:
        return None
    try:
        return Decimal(v)
    except InvalidOperation:
        raise LoiCua("FLS-BAD-REQUEST", f"{ten}={v!r} khong phai so") from None


def _chu(than: dict[str, Any], ten: str, *, bat_buoc: bool = True) -> str:
    v = than.get(ten)
    if v is None:
        v = ""
    if not isinstance(v, (str, int, float)):
        raise LoiCua("FLS-BAD-REQUEST", f"`{ten}` phai la chuoi")
    v = str(v).strip()
    if bat_buoc and not v:
        raise LoiCua("FLS-BAD-REQUEST", f"thieu `{ten}`")
    return v


def _co(q: dict[str, str], than: dict[str, Any], ten: str) -> bool:
    """Co bat/tat: nhan tu ca URL lan than. ⛔ Chi `true`/`1` la bat."""
    v = str(q.get(ten, than.get(ten, ""))).strip().lower()
    return v in {"true", "1", "yes"}


def _co_flash(dong: list[dict[str, Any]]) -> str:
    """⛔ Mac dinh `flash`. Chi len `reconciled` khi CHUNG MINH duoc ca trang
    da khong con co flash — va trang rong thi ⛔ khong chung minh duoc gi."""
    if not dong or any(d.get("is_flash", True) for d in dong):
        return "flash"
    return "reconciled"


def _trang_ra(t: bc.Trang) -> dict[str, Any]:
    return {"rows": t.dong, "next_cursor": t.con_tro, "count": len(t.dong)}


def _dich_loi_ghi(e: gt.LoiGhi) -> LoiCua:
    """Loi tang ghi → ma HTTP. ⛔ Ma nam o tang ghi, ⛔ khong doan lai o day."""
    return LoiCua(e.ma, str(e), **e.them)


# ── P4 · doc ──────────────────────────────────────────────────────────────
def so(yc: YeuCau):
    try:
        t = bc.doc_so(yc.conn, yc.pv, period=yc.q.get("period") or None,
                      le=yc.q.get("le") or None,
                      status=yc.q.get("status") or None,
                      con_tro=yc.q.get("cursor") or None,
                      limit=_so_nguyen(yc.q, "limit"))
    except ValueError as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    return _trang_ra(t), _co_flash(t.dong)


def mot_dong(yc: YeuCau):
    i = _bat_buoc_int(yc.tham, "itl_id")
    d = bc.doc_mot_dong(yc.conn, yc.pv, i)
    if d is None:
        # ⛔ Cung mot cau tra loi cho "khong co" va "co nhung ngoai pham vi".
        raise LoiCua("FLS-NOT-FOUND", f"itl_id={i} ngoai {yc.pv.mo_ta()}")
    return d, _co_flash([d])


def hang_cho(yc: YeuCau):
    try:
        t = bc.doc_hang_cho(yc.conn, yc.pv, curr=yc.q.get("curr") or None,
                            den_pct=_thap_phan(yc.q, "den_pct"),
                            con_tro=yc.q.get("cursor") or None,
                            limit=_so_nguyen(yc.q, "limit"))
    except ValueError as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    return _trang_ra(t), "flash"


def hang_cho_tom(yc: YeuCau):
    # ⛔ Tra danh sach theo tung tien te, ⛔ khong co dong "tong".
    return {"theo_tien_te": bc.dem_hang_cho(yc.conn, yc.pv)}, "flash"


def do_phu(yc: YeuCau):
    """Do phu hang cho theo TUNG tien te (`P6·B3`).

    `?muc_pct=` mac dinh **90**. ⛔ Gia tri la ⇒ `400`, ⛔ khong am tham quay ve
    90: mot man hinh hoi *"phu 150 phan tram can may dong"* dang hoi nham, va
    tra ve con so cua 90 thi ⛔ khong ai biet cau hoi da bi doi.
    """
    tho = str(yc.q.get("muc_pct", "")).strip()
    try:
        muc = Decimal(tho) if tho else Decimal(90)
    except InvalidOperation:
        raise LoiCua("FLS-BAD-REQUEST",
                     f"`muc_pct={tho}` khong phai mot so") from None
    try:
        hang = bc.do_phu_hang_cho(yc.conn, yc.pv, muc)
    except ValueError as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    # ⛔⛔ ⛔ Khong co dong "tong" — cong hai don vi tien te ra mot con so la vo
    # nghia (`dem_hang_cho`). Va `muc_pct` tra ra CUNG, de man hinh noi duoc no
    # dang ve muc NAO thay vi ngam dinh 90 tren nhan.
    return {"muc_pct": str(muc), "theo_tien_te": hang}, "flash"


def nhat_ky(yc: YeuCau):
    i = _so_nguyen(yc.q, "itl_id")
    if i is None:
        raise LoiCua("FLS-BAD-REQUEST", "thieu ?itl_id=")
    return {"rows": bc.doc_nhat_ky(yc.conn, yc.pv, i)}, "flash"


def cong(yc: YeuCau):
    c, nguon = bc.doc_cong_va_nguon(yc.conn, yc.pv, tep_do=yc.tep_do, tep_hd2=yc.tep_hd2)
    ra = [{"ma": x.ma, "ten": x.ten, "dat": x.dat, "nhan": x.nhan,
           "da_do": x.da_do, "ly_do": x.ly_do,
           "lat_bo_nguon": x.lat_bo_nguon,                   # ⭐ CG2-R1-01: chỉ THÊM
           "lech_co_chu_dich": x.lech_co_chu_dich,           # ⭐ ITE-R1-01 (KQ-231): chỉ THÊM · số Ô
           "nguon_so": x.nguon_so} for x in c]               # ⭐ WO-387: chỉ THÊM — HD1/HD2 từ kho lần X hay tệp
    return {"cong": ra,
            # ⭐ WO-387 (AC-1): nguồn số HD1/HD2 — `loai` kho (lần chạy chuỗi mới nhất) | tep (số đóng băng repo).
            "nguon_so": nguon,
            "dat": sum(1 for x in c if x.dat is True),
            "khong_dat": sum(1 for x in c if x.dat is False),
            # ⛔ Con so nay PHAI ra cung cho: mot man hinh noi "2/2 xanh" trong
            # khi 4 cong ke toan chua he do la con so noi doi.
            "chua_do_duoc": sum(1 for x in c if x.dat is None)}, "flash"


# ── P5 · ghi ──────────────────────────────────────────────────────────────
def truoc_khi_go(yc: YeuCau):
    """*"Nguon noi gi"* — man hinh goi TRUOC khi cho nguoi go (`US-025`)."""
    i = _bat_buoc_int(yc.tham, "itl_id")
    try:
        t = gt.truoc_khi_go(yc.conn, yc.pv, i, yc.tham.get("field", ""))
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e
    d = t.pop("dong")
    t["period_state"] = d["period_state"]
    t["work_status"] = d["work_status"]
    return t, "flash"


def sua(yc: YeuCau):
    """Nguoi go mot trong 10 truong. `409` neu khac nguon ma chua `force`."""
    i = _bat_buoc_int(yc.tham, "itl_id")
    truong = _chu(yc.than, "field")
    # `value` duoc phep RONG (xoa gia tri), nen ⛔ khong dung `_chu` bat buoc.
    gia_tri = yc.than.get("value")
    if gia_tri is not None and not isinstance(gia_tri, (str, int, float)):
        raise LoiCua("FLS-BAD-REQUEST", "`value` phai la chuoi hay so")
    gia_tri = None if gia_tri is None else str(gia_tri)
    try:
        k = gt.ghi_but_toan(yc.conn, yc.pv, i, truong, gia_tri,
                            actor=yc.actor, reason=_chu(yc.than, "reason"),
                            force=_co(yc.q, yc.than, "force"))
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e
    return {"adj_id": k.adj_id, "jrn_id": k.jrn_id, "da_co": k.da_co,
            "value_before": k.value_before, "value_source": k.value_source,
            "actor": yc.actor}, "flash"


def dao(yc: YeuCau):
    """Dao but toan = THEM mot dong. ⛔ Khong sua, ⛔ khong xoa (`INV-I08`)."""
    a = _bat_buoc_int(yc.tham, "adj_id")
    try:
        k = gt.dao_but_toan(yc.conn, yc.pv, a, actor=yc.actor,
                            reason=_chu(yc.than, "reason"))
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e
    return {"adj_id": k.adj_id, "jrn_id": k.jrn_id, "dao_cua": a,
            "value_before": k.value_before, "actor": yc.actor}, "flash"


def ly_do(yc: YeuCau):
    i = _bat_buoc_int(yc.tham, "itl_id")
    try:
        k = gt.ghi_ly_do(yc.conn, yc.pv, i, reason=_chu(yc.than, "reason"),
                         actor=yc.actor)
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e
    return {"evt_id": k.evt_id, "actor": yc.actor}, "flash"


def hoan(yc: YeuCau):
    """Hoan CO HAN. ⛔ Khong leo cap — lan thu ba chi DOI MAU tren man hinh."""
    i = _bat_buoc_int(yc.tham, "itl_id")
    try:
        k = gt.ghi_hoan(yc.conn, yc.pv, i, den_ngay=_chu(yc.than, "until"),
                        reason=_chu(yc.than, "reason"), actor=yc.actor)
        lan = gt.dem_hoan(yc.conn, i)
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e
    return {"evt_id": k.evt_id, "so_lan_hoan": lan,
            # ⛔ Man hinh doi mau, ⛔ khong ai bi bao cao len cap tren
            # (`QĐ-ITL-24`: khong co cap tren trong luong nay).
            "doi_mau": lan >= 3, "actor": yc.actor}, "flash"


def ung_vien(yc: YeuCau):
    """Ung vien ghep lenh cho MOT dong so (`OP-02`, `QĐ-ITL-48`).

    ⛔ Duong nay ⛔ khong ghi gi — no chi **hien de nguoi chon**. Phep ghep that
    la mot duong `POST` rieng, va Σ duoc cong lai o do.
    """
    i = _bat_buoc_int(yc.tham, "itl_id")
    d = bc.ung_vien_pm(yc.conn, yc.pv, i, n=_so_nguyen(yc.q, "limit")
                       or bc.UNG_VIEN_MAC_DINH)
    if d is None:
        raise LoiCua("FLS-NOT-FOUND", f"itl_id={i} ngoai {yc.pv.mo_ta()}")
    return d, "flash"


def ghep(yc: YeuCau):
    """Ghep tay mot dong so voi N dong lenh chi (`OP-02`, `QĐ-ITL-48`).

    ⛔ `actor` den TU THE, ⛔ khong tu than yeu cau — cua da chan `actor` trong
    than bang `400` truoc khi vao day.
    """
    i = _bat_buoc_int(yc.tham, "itl_id")
    ds = yc.than.get("pm_line_ids")
    if not isinstance(ds, list):
        raise LoiCua(
            "FLS-BAD-REQUEST",
            "than phai co `pm_line_ids` la MOT DANH SACH ma DONG lenh — ⛔ khong "
            "phai ma PHIEU: 526 phieu mang 2–36 reference khac nhau, ghep vao "
            "phieu thi may phai tu chon dong nao (`CR#6`)")
    # ⭐⭐ `reason` TUY Y (`BA-07` v3.4 `§4h ⓼`, `QĐ-ITL-149` — owner: *"bo yeu
    #   cau ly do cho cu Ghep"*). Truoc 01/10 dong nay goi `_chu(…)` BAT BUOC
    #   ⇒ than man gui `{pm_line_ids:[…]}` bi **400** — nut `Gan` tren may that
    #   ⛔ bao gio ghi duoc (`KQ-002 F-1`). Van kiem KIEU (`bat_buoc=False`);
    #   thieu thi `ghep_lenh` dien ly do mac dinh co nhan o TANG REPO.
    try:
        return gt.ghep_lenh(yc.conn, yc.pv, i, ds, actor=yc.actor,
                            reason=_chu(yc.than, "reason", bat_buoc=False),
                            force=_co(yc.q, yc.than, "force")), "flash"
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e


def mau_so(yc: YeuCau):
    """`B0` — MAU SO cua tac vu ① + doi chieu hai cau *"chua ghep"*.

    ⛔⛔ **Vi sao con so nay phai co mot CUA chu ⛔ khong chi mot cong cu.** Moi
    ty le do phu tu 27/08 den nay deu chia cho **10.030** *(ca so)*, va con so
    ay di vao bang dieu khien, vao tep moc, vao ban ve. Neu phep do dung chi
    song trong mot lenh terminal thi ban do man hinh se **tiep tuc** in mot ty
    le do tren mau so sai — im lang, va ⛔ khong ai doi chieu.

    ⭐⭐⭐ **Va tu 09/09 no cho luon `phia_pm` (`QĐ-ITL-122`).** Owner chot
    chieu do la **`Trans` map vao `PM`**, va *"⛔ ko can question cac Trans
    khong duoc map"* ⇒ mau so THAT la so **DONG LENH CHI**. Hai con so nam
    **cung mot cua**, co y: neu man hinh phai goi hai cua de hoi *"con bao
    nhieu viec"* thi som muon no chi goi **mot** cai, va no se chon cai
    ⛔ khong dung.
    """
    d = dms.do_mau_so(yc.conn, yc.pv)
    return dict(d, phia_pm=dms.do_phu_pm(yc.conn, yc.pv)), "flash"


def tu_chung_ds(yc: YeuCau):
    """`B2` — danh sach dong **TU CHUNG** *(cua ghep LO nhan duoc ngay)*.

    ⛔ Duong nay ⛔ khong ghi gi. Va no tra **ca ly do TU CHOI** cho nhung dong
    co ma ma ⛔ khong tu chung: mot man hinh chi thay *"68 dong ghep duoc"* ma
    ⛔ khong thay *"584 dong co ma ma 516 dong bi tu choi vi sao"* la mot man
    hinh **an di dung phan viec con lai**.
    """
    d = dms.ds_tu_chung(yc.conn, yc.pv)
    return {
        "tu_chung": [{"itl_id": i, "pm_line_ids": v}
                     for i, v in sorted(d["tu_chung"].items())],
        "khong": [{"itl_id": i, "ly_do": v, "cau": dms.LY_DO_KHONG_TU_CHUNG[v]}
                  for i, v in sorted(d["khong"].items())],
        "so_dong_xet": d["so_dong_xet"],
        "vi_sao": d["vi_sao"],
        "pham_vi": d["pham_vi"],
    }, "flash"


def ghep_lo(yc: YeuCau):
    """⭐⭐⭐ `B2` — ghep **CA LO**, va **CHI** dong TU CHUNG (`QĐ-ITL-118`).

    ⛔⛔ **Than yeu cau ⛔ KHONG nhan `pm_line_ids`** — cung luat voi cua khai
    thu tu LO (`QĐ-ITL-117`): may **do lai phia may chu** roi ghep dung cai no
    do ra. Neu nguoi goi dua san dong lenh thi cu bam LO tro thanh **N phep
    ghep tay ⛔ khong ai xem** — va luc do no ⛔ khong con la "tu chung", no la
    "tin loi nguoi goi".

    ⛔ **Tu choi CA LO** neu co bat ky dong ⛔ khong tu chung: mot cu bam LO
    ⛔ khong duoc ghep **mot phan** roi de nguoi doan xem phan nao da chay.
    """
    ds = yc.than.get("itl_ids")
    if not isinstance(ds, list) or not ds:
        raise LoiCua(
            "FLS-BAD-REQUEST",
            "than phai co `itl_ids` la MOT DANH SACH ⛔ khong rong. ⛔ Cua nay "
            "⛔ KHONG nhan `pm_line_ids`: no do lai phia may chu roi ghep dung "
            "cai no do ra — xem `GET /queue/tu-chung`")
    if yc.than.get("pm_line_ids") is not None:
        raise LoiCua(
            "FLS-BAD-REQUEST",
            "⛔ cua LO ⛔ KHONG nhan `pm_line_ids` — muon tu chi dinh dong "
            "lenh thi dung `POST /queue/{itl_id}/match` cho TUNG dong")
    if _co(yc.q, yc.than, "force"):
        raise LoiCua(
            "FLS-BAD-REQUEST",
            "⛔ cua LO ⛔ KHONG bao gio nhan `force`: `force` la cach nguoi ghi "
            "de ket luan cua may cho MOT dong co ly do cu the (`ghep_lenh` ⓖ) "
            "— rai no len ca lo la bo cong duyet cho N dong bang mot cu bam")
    try:
        so = [int(x) for x in ds]
    except (TypeError, ValueError) as e:
        raise LoiCua("FLS-BAD-REQUEST",
                     f"`itl_ids` phai la so nguyen: {ds[:5]}") from e

    # ⛔⛔ `reason` **BAT BUOC** o cua LO — GIU NGUYEN co y (`BA-07 §4h ⓼`,
    #   `WO-003`): owner chi noi ve **cu Ghep tren man**; cua lo ⛔ co nguoi
    #   chon dong (`§4g ⓓ`). ⚠ `ghep_lenh` nay tu dien ly do mac dinh khi
    #   rong, nhung o day ly do ⛔ bao gio rong (co hau to `· ghep LO…`) — nen
    #   phep chan PHAI dung o tang cua. Noi luat nay ⇒ bai
    #   `tests/api/test_cua_ghep_lo_pg.py::test_cua_LO_thieu_ly_do_VAN_400…` DO.
    reason = _chu(yc.than, "reason")
    d = dms.ds_tu_chung(yc.conn, yc.pv, itl_ids=so)
    xau = sorted(set(so) - set(d["tu_chung"]))
    if xau:
        raise LoiCua(
            "FLS-GHEP-KHONG-TU-CHUNG",
            f"{len(xau)} trong {len(so)} dong ⛔ KHONG tu chung ⇒ ⛔ khong ghep "
            f"mot dong nao. Xem `khac.dong` de biet tung dong vuong cong nao",
            # ⛔ `khac` la khoa DUY NHAT `bao.KHOA_THEM` cho phep cho phan cau
            #    truc — ⛔ khong tu them khoa moi o day: cong `dong_goi_loi` NO
            #    ngay, va no NO dung ("mot truong noi bo di ra ngoai trong im
            #    lang la mot cho ro").
            khac={
                "dong": [{"itl_id": i,
                          "ly_do": ("ngoai_pham_vi_hay_da_noi"
                                    if i in d["ngoai"] else
                                    d["khong"].get(
                                        i, "khong_co_ung_vien_bac_ma")),
                          "cau": dms.LY_DO_KHONG_TU_CHUNG.get(
                              d["khong"].get(i, ""), "")}
                         for i in xau[:50]],
                "so_dong_xau": len(xau), "so_dong_yeu_cau": len(so),
                # ⚠ Khai ra khi danh sach bi CAT: mot man hinh hien 50 dong ma
                #    ⛔ khong biet con 500 dong nua la mot man hinh noi doi.
                "con_bi_cat": max(0, len(xau) - 50)})

    # ⛔⛔ MOT giao dich cho ca lo: `ghep_lenh` tu mo giao dich con (savepoint),
    # nen mot dong no la CA LO lui. Ghep nua vo la trang thai ⛔ khong ai doc
    # duoc — cung ly le voi cua nap LO va cua khai thu tu LO.
    ket: list[dict[str, Any]] = []
    try:
        with yc.conn.transaction():
            for i, pm in sorted(d["tu_chung"].items()):
                kq = gt.ghep_lenh(
                    yc.conn, yc.pv, i, pm, actor=yc.actor,
                    reason=f"{reason} · ghep LO tu chung (`QĐ-ITL-118`)")
                ket.append({"itl_id": i, "pm_line_ids": pm,
                            "tien_bank": kq["tien_bank"],
                            "tong_lenh": kq["tong_lenh"],
                            "evt_id": kq["evt_id"],
                            "but_toan": kq["but_toan"]})
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e
    return {"so_dong_yeu_cau": len(so), "so_dong_da_ghep": len(ket),
            "so_moi_noi": sum(len(x["pm_line_ids"]) for x in ket),
            "dong": ket, "pham_vi": yc.pv.mo_ta()}, "flash"


def bo_ghep(yc: YeuCau):
    """Bo TOAN BO moi noi cua mot dong so (`GAP-JOIN-05`, `QĐ-ITL-69`).

    ⛔ Than yeu cau CHI co `reason` — ⛔ khong co danh sach dong lenh de bo le.
    Bo le mot trong N moi noi lam `Σ moi noi != tien bank`, tuc **tao ra dung
    cai trang thai sai** ma cong `SIGMA_MOI_NOI` dung ra de bat. Muon doi mot
    dong lenh thi: bo ca chum -> ghep lai.
    """
    i = _bat_buoc_int(yc.tham, "itl_id")
    if yc.than.get("pm_line_ids") is not None:
        raise LoiCua(
            "FLS-BAD-REQUEST",
            "⛔ duong nay ⛔ khong nhan `pm_line_ids`: no bo TOAN BO moi noi cua "
            "dong. Bo le mot moi noi lam Σ lech tien bank ⇒ tao ra mot trang "
            "thai sai (`QĐ-ITL-69`). Muon doi mot dong lenh: bo ca chum roi "
            "ghep lai")
    # ⭐⭐ `reason` TUY Y — `BA-07 §4h ⓻ⓑ` da khai tu v3.0, `§4h ⓼` v3.4 thong
    #   nhat. Nut `Bo gan` gui `{}` ⇒ truoc 01/10 la **400** (`KQ-002 F-1`).
    try:
        return gt.bo_moi_noi(yc.conn, yc.pv, i, actor=yc.actor,
                             reason=_chu(yc.than, "reason", bat_buoc=False)
                             ), "flash"
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e


def xong(yc: YeuCau):
    """NGUOI bam **xong** ⇒ dong roi hang cho (`QĐ-ITL-71`).

    ⚠ `reason` **tuy y** o day — cua tang kho tu doi ly do khi con thieu truong
    hay ky da chot. ⛔ Khong bat ly do o TANG CUA: bat o day thi thao tac pho
    bien nhat (bam xong mot dong da du) cung phai go mot cau, va nguoi ta se go
    bua mot chu roi bam — mot cai ma sat khong thu duoc gi.
    """
    i = _bat_buoc_int(yc.tham, "itl_id")
    try:
        return gt.danh_dau_xong(yc.conn, yc.pv, i, actor=yc.actor,
                                reason=yc.than.get("reason")), "flash"
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e


def mo_lai(yc: YeuCau):
    """Mo lai mot dong da bam xong. `reason` **BAT BUOC** (`QĐ-ITL-71`)."""
    i = _bat_buoc_int(yc.tham, "itl_id")
    try:
        return gt.mo_lai(yc.conn, yc.pv, i, actor=yc.actor,
                         reason=_chu(yc.than, "reason")), "flash"
    except gt.LoiGhi as e:
        raise _dich_loi_ghi(e) from e


HAM: dict[str, Callable[[YeuCau], Any]] = {
    # P4 · doc
    "so": so, "mot_dong": mot_dong, "hang_cho": hang_cho,
    "hang_cho_tom": hang_cho_tom, "nhat_ky": nhat_ky, "cong": cong,
    "do_phu": do_phu,
    # P5 · ghi
    "truoc_khi_go": truoc_khi_go, "sua": sua, "dao": dao,
    "ly_do": ly_do, "hoan": hoan,
    # ghep lenh
    "ung_vien": ung_vien, "ghep": ghep, "bo_ghep": bo_ghep,
    # ⭐⭐⭐ `B0` do lai MAU SO + `B2` ghep CA LO (`QĐ-ITL-118`)
    "mau_so": mau_so, "tu_chung_ds": tu_chung_ds, "ghep_lo": ghep_lo,
    # hang cho: NGUOI bam xong (`QĐ-ITL-71`)
    "xong": xong, "mo_lai": mo_lai,
}


# ⭐⭐⭐ NHOM NAP (`CR#11` task `4`, `BA-07` §4b) — cua VAO dau tien cua he.
#
# ⚠ Ba ham nay o `fls/api/nap_cua.py` chu ⛔ khong o day: chung goi sang
#   `fls.adapters` + `fls.kiem` — hai tang ma moi ham `P4`/`P5` o tep nay
#   ⛔ khong he cham. Tron chung vao day lam **do thi phu thuoc cua tep nay**
#   rong ra cho mot nhom ⛔ khong lien quan gi den phep DOC va phep SUA.
#
# ⛔ Import DAT O CUOI, ⛔ khong o dau tep: `nap_cua` import nguoc ve day
#   (`LoiCua`, `YeuCau`, hai ham doc tham so) ⇒ dat o dau la VONG IMPORT.
#
# ⭐ Va viec ba ham nay o mot tep KHAC vua lam lo ra mot **diem mu cua cong**
#   `tools/soi_bang_tuyen.py`: no neo cung vao `fls.api.xu_ly` de bat dau bam
#   do thi goi ⇒ mot ham o tep khac se duoc do la **cham 0 bang**. Da va: cong
#   nay bat dau tu **dung tep ham that su o**.
from fls.api import nap_cua  # noqa: E402

HAM.update({"ghi_khai": nap_cua.ghi_khai, "xem_truoc": nap_cua.xem_truoc,
            "nap": nap_cua.nap,
            # ⭐⭐ Nhom ANH CHUP (`QĐ-ITL-110`, task `9d`) — bon cua ma man
            #    `F04` can va truoc 08/09 ⛔ KHONG TON TAI. `BA-07` §4c.
            "nguon_ds": nap_cua.nguon_ds,
            "khai_cua_nguon": nap_cua.khai_cua_nguon,
            "chup_ds": nap_cua.chup_ds,
            "chup_mot": nap_cua.chup_mot,
            "thu_tu_ds": nap_cua.thu_tu_ds,
            "ghi_thu_tu": nap_cua.ghi_thu_tu,
            # ⭐ khai thu tu CA LO — CHI nguon TU CHUNG (`QĐ-ITL-117`)
            "khai_thu_tu_lo": nap_cua.khai_thu_tu_lo,
            # ⭐ NAP CA LO (`QĐ-ITL-111`/`112`)
            "lo_xem_truoc": nap_cua.lo_xem_truoc,
            "lo_nap": nap_cua.lo_nap})


# ══ ⭐⭐⭐ `GAP-SCR-14` — HANG CHO PHIA LENH CHI (09/09) ══
#
# ⛔⛔⛔ **Ba cua nay lam mot viec: doi CAU HOI cua man ghep.**
#
# Owner chot *"`Trans` map vao `PM`; ⛔ ko can question cac Trans khong duoc
# map"* *(`QĐ-ITL-122`)*. Do tren bang tuyen cung ngay: **10** cua khoa
# `itl_id`, ⛔ **0** cua khoa dong lenh ⇒ he ⛔ **khong co duong nao** hoi
# *"lenh chi nao ⛔ chua tim duoc tien"*, tuc **dung cau hoi cua viec**.
#
# ★ Hai con so cua cung mot kho, doc canh nhau:
#   · hoi phia TIEN : **5.684** dong chua noi · **799** dong de phu 90% tien
#   · hoi phia LENH : **1.345** dong chua co tien · ⭐ **69** dong de phu 90%
#
# ⇒ **69** thay vi **799**: chenh **11,6 lan**, va cung mot du lieu.
#
# ⛔⛔ **Va ba cua nay ⛔ KHONG mo mot duong GHI thu hai.** Phep ghep van la
#    `POST /queue/{itl_id}/match` — mot chuyen. Man hinh phia lenh chi chi
#    **doi thu tu hoi**: chon dong lenh truoc, roi chon dong tien, roi goi
#    **dung cai cua ghi cu**. Mo duong ghi thu hai se lam cong quet ma nguon
#    *(chi-mot-cho-ghi-tay)* do — dung nhu no phai do.
def lenh_cho(yc: YeuCau):
    """Dong lenh chi **⛔ CHUA tim duoc tien**, xep theo tien trong TUNG te.

    `?duyet=1` chi lay dong `Approve`; `?duyet=0` chi lay dong ⛔ chua duyet.
    ⛔ **Mac dinh HIEN CA HAI** — an dong ⛔ chua duyet theo mac dinh la mot
    **mac dinh im lang** *(`INV-I16`)*: ke toan biet phieu ay ton tai, ⛔ khong
    thay no, va se ket luan **he mat du lieu**.
    """
    tho = str(yc.q.get("duyet", "")).strip()
    if tho and tho not in ("0", "1"):
        raise LoiCua("FLS-BAD-REQUEST",
                     f"`duyet={tho}` phai la `0` hay `1`")
    ro = str(yc.q.get("ro", "")).strip()
    tc = str(yc.q.get("tu_chung", "")).strip()
    if tc and tc not in ("0", "1"):
        raise LoiCua("FLS-BAD-REQUEST",
                     f"`tu_chung={tc}` phai la `0` hay `1`")
    if tc and not ro:
        # ⛔ `tu_chung` chi co nghia TRONG ro `may`. Nhan im lang mot bo loc
        #    ⛔ khong lam gi la de nguoi doc tin mot danh sach **⛔ khong phai
        #    cai ho vua yeu cau** (`INV-I16`).
        raise LoiCua("FLS-BAD-REQUEST",
                     "`tu_chung` chi dung kem `ro=may`")
    try:
        if ro:
            t = lc.doc_lenh_cho_theo_ro(
                yc.conn, yc.pv, ro,
                tu_chung=(None if not tc else tc == "1"),
                con_tro=yc.q.get("cursor") or None,
                limit=_so_nguyen(yc.q, "limit"))
        else:
            t = lc.doc_lenh_cho(
                yc.conn, yc.pv, curr=yc.q.get("curr") or None,
                chi_duyet=(None if not tho else tho == "1"),
                den_pct=_thap_phan(yc.q, "den_pct"),
                con_tro=yc.q.get("cursor") or None,
                limit=_so_nguyen(yc.q, "limit"))
    except ValueError as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    # ⭐ `G2` — gan RO cho tung dong (`BA-12 §2`). ⛔ Lam o day chu ⛔ khong de
    #   man hinh tu suy: phep chia doi `canon_ref` tren CA HAI ve, va mot ban
    #   thu hai bang JS se lech **dung o cho no hay lech nhat**.
    lc.xep_ro(t.dong, lc.chi_muc_ma(yc.conn, yc.pv),
              lc.tap_tu_chung(yc.conn, yc.pv))
    # ⭐ SAU `xep_ro` — no la cho sinh ra `ung_vien_itl` va `ma_canon`, tuc hai
    #   thu `_gan_gd` can. Goi truoc thi hang van ⛔ chua co gi de nam.
    _gan_gd(t.dong, yc.conn, yc.pv)
    # ⭐⭐ `22/09` — moi hang mang them `the`: khuon **11 truong** cua man ghep.
    #
    # ⛔⛔ **Vi sao THEM chu ⛔ khong THAY.** Lan `F01` cu doc thang
    #    `pm_line_id`/`tho`/`ro`/`vi_sao`/`hang`/`luy_ke_pct` — bo chung di la
    #    pha mot man dang chay de phuc vu mot man moi. ⭐ Va vi sao ⛔ khong mot
    #    cua RIENG: hai cua tra cung mot danh sach voi hai hinh dang la hai ban
    #    su that, va chung se lech.
    #
    # ⭐ Phep anh xa nam o TANG DOC (`man_ghep.khuon_the_lenh`) chu ⛔ khong o
    #   day va tuyet ⛔ khong o JS: **6/11** truong cua the chi song trong tui
    #   `tho`, khoa theo **ten cot cua Google Sheets** — thu da doi ten roi.
    for d in t.dong:
        d["the"] = mg.khuon_the_lenh(d)
    _gd_vao_the(t.dong)
    return _trang_ra(t), "flash"


# ⭐⭐⭐ Cot `Giao dich da gan` · `So tien GD` · `Bac` cua **BANG SO**.
#
# ⛔⛔ Ban dung co **hai view**: bang so `12` cot khi ⛔ chua mo lenh nao, va
#    rail ＋ ban lam viec khi da mo. Ba cot cuoi cua bang can **giao dich**
#    cua tung dong — ma ca hai cua danh sach chi tra **ID**
#    *(`ung_vien_itl = [47298]`, `itl_da_gan = [28338]`)*.
#
# ⭐ ⇒ **MOT** truy van cho ca trang *(`lc.gd_theo_itl`)*, ⛔ khong `738` luot.
#
# ⭐⭐ Va **bac tinh o day** chu ⛔ khong o JS: phep chia bac dung `canon_ref`
#   — mot ban thu hai bang JS se lech **dung o cho no hay lech nhat**
#   *(da do: `regexp` trong SQL lech **17,9%** so voi `canon_ref`)*.
def _gan_gd(dong, conn, pv):
    """Them `gd` cho tung hang: giao dich **da gan**, hoac **de xuat dau**.

    ⛔ `None` la mot **cau tra loi** — *"dong nay ⛔ chua co giao dich nao"*.
      Thieu khoa la *"FLS ⛔ khong biet"*, va hai cau ay khac nhau (`INV-I16`).
    """
    can: dict[str, int] = {}
    # ⭐⭐ `gd_ds` — **MOI** dong tien da gan, ⛔ khong chi dong dau.
    #    ⛔⛔ Do `23/09` tren `2.219` lenh da gan: **`23` (1,0%)** gan nhieu
    #       hon mot dong tien, nhieu nhat **`7`**. Mot `1,0%` la co de **⛔
    #       khong bay hop thoai xac nhan** (`QĐ-ITL-148 ⓔ`) — ⛔ **khong**
    #       phai co de **giau mat sau dong tien**: hien dong dau va im ve
    #       `6` dong con lai thi cua dang **noi sai** ve mot phep gan that.
    #    ⭐ Gia: tap `id` tang tu ~`500` len ~`505` moi trang — **mot** truy
    #      van van la **mot**.
    chum: dict[str, list[int]] = {}
    for d in dong:
        da = d.get("itl_da_gan") or []
        ds = da or d.get("ung_vien_itl") or []
        if ds:
            can[d["pm_line_id"]] = ds[0]
        if da:
            chum[d["pm_line_id"]] = list(da)
    moi_id = set(can.values())
    for v in chum.values():
        moi_id.update(v)
    kho = lc.gd_theo_itl(conn, pv, moi_id)
    for d in dong:
        i = can.get(d["pm_line_id"])
        r = kho.get(i) if i is not None else None
        if r is None:
            d["gd"] = None
            continue
        try:
            u = _khuon_gd(r, d)
        except ValueError as e:
            # ⛔⛔ **MOT dong hong ⛔ KHONG duoc lam sap ca trang.** `tach_nguon`
            #    NO khi `source_sheet` sai khuon — dung the, do la `INV-I16` o
            #    tang doc. ⛔ Nhung o day ta dang dung **mot danh sach**, va
            #    mot ngoai le se tra `500` cho ca trang ⇒ ke toan mat **ca
            #    738 dong** vi mot dong.
            # ⭐ `loi_nguon` da la mot trong **ba duong ra** cua `DUONG_RA` —
            #   no la mot trang thai da co ten, ⛔ khong phai mot cho vá.
            d["gd"] = {"loi_nguon": str(e), "itl_id": r.get("itl_id")}
            continue
        # ⭐ `da_gan` phan biet *"da chot"* voi *"may de xuat"* — hai thu
        #   ⛔ KHONG duoc trong giong nhau (`§6.3` cua hop dong).
        u["da_gan"] = bool(d.get("itl_da_gan"))
        d["gd"] = u
        # ⭐ `gd_ds` chi co mat khi dong lenh **da gan** — voi mot dong
        #   ⛔ chua gan, `ung_vien_itl` la **de xuat cua may** (toi `20`
        #   dong), va cho ca `20` vao day la tron *"da chot"* voi *"may
        #   doan"* — dung thu `§6.3` cam.
        ids = chum.get(d["pm_line_id"])
        if ids:
            d["gd_ds"] = [x for x in (_mot_gd(kho.get(i), d) for i in ids)
                          if x is not None]


def _mot_gd(r, d):
    """Mot hang ITL ⇒ khuon ung vien, hoac `None` neu ⛔ khong doc duoc.

    ⛔ Cung phep **⛔ khong lam sap ca trang** nhu `_gan_gd`: mot dong hong
      trong mot chum `7` dong ⛔ khong duoc lam mat `6` dong kia.
    """
    if r is None:
        return None
    try:
        u = _khuon_gd(r, d)
    except ValueError as e:
        return {"loi_nguon": str(e), "itl_id": r.get("itl_id")}
    u["da_gan"] = True
    return u


def _khuon_gd(r, d):
    """Một phần tử `gd` / `gd_ds` — ⭐ **ĐÚNG khuôn `⓵`**, đủ trường.

    ⭐⭐ `BA-07` **v3.7** §4h ⓵' *(`KQ-031` `F-2` + `F-3`, `WO-032` (b)(c))*:
      ⓐ `lech` so với dòng lệnh **của chính thẻ** *(`d.amount`/`d.curr`)* bằng
         **cùng** hàm `mg.lech_ung_vien` mà ba cửa kia dùng — trước: ép `None`
         ở **mọi** dòng;
      ⓑ `khoa_to` — **cùng** `mg.khoa_bang_chung(thẻ lệnh, ứng viên)` mà
         `_gan_khoa_to` gắn cho hai cửa ứng viên. Trước: sổ thật **0 / 768**
         `gd` mang khoá ⇒ khối *"✓ Đang gán với giao dịch"* `F01G.ve_dang_gan`
         ⛔ bao giờ tô `<mark>` bằng chứng — và bài màn của khối ấy **tự
         nhét** `khoa_to` *(lần thứ ba của lớp *"khuôn thử tự nhét"*)*.
    ⛔ Một khuôn *"rút gọn cho danh sách"*: màn có **một** hàm vẽ bằng chứng,
      và nó ⛔ được biết thân đến từ cửa nào.
    """
    u = mg.khuon_ung_vien(dict(r, bac=_bac(d, r)), lenh=d)
    u["khoa_to"] = mg.khoa_bang_chung(mg.khuon_the_lenh(d), u)
    return u


def _gd_vao_the(dong):
    """⭐ `gd` phai nam **TRONG** `the` — man doc `the`, ⛔ khong doc hang tho.

    ⛔⛔ Bai thu bat duoc: man lay `r.the` roi bo phan con lai cua hang ⇒ `gd`
       **roi mat tren duong**, va ba cot cuoi cua bang so ⛔ khong bao gio co
       gi de ve. ⭐ Sua o CUA chu ⛔ khong o JS: mot phep ghep o man la mot
       ban su that thu hai ve *"mot hang gom nhung gi"*.
    """
    for d in dong:
        if isinstance(d.get("the"), dict):
            d["the"]["gd"] = d.get("gd")
            if d.get("gd_ds") is not None:
                d["the"]["gd_ds"] = d["gd_ds"]
            # ⭐⭐ `WO-037` *(`BA-06` v4.16 §4.5 — câu thứ sáu; `HOI-038` phương
            #   án B)*: lệnh khớp mã **chỉ** ở tiền tệ khác ⇒ `gd = null` *(máy
            #   ⛔ đề xuất cặp cửa ghi từ chối)* ⇒ ô `Giao dịch đã gán` in **câu
            #   `vi_sao` của cửa**. Màn đọc `the`, ⛔ hàng thô *(cùng lý do `gd`
            #   ở trên)* ⇒ chở câu ấy vào `the`.
            #   ⛔⛔ **CHỈ CÓ** ở nhánh ấy, vắng ở mọi hàng khác *(cùng kiểu
            #   `loi_nguon` / `dien_giai_vi_sao`)*: chép `vi_sao` cho **mọi**
            #   hàng thì **532** lệnh ⛔ số chứng từ *(sổ thật 02/10)* đổi câu
            #   *"— chưa chọn"* — `BA-06` v4.16 *"⛔ đổi năm câu kia"*, `WO-037`
            #   chỉ đếm **84** ô đổi. Quyết ở **Python** *(hỏi đúng nhánh của
            #   `xep_ro`)*, ⛔ để JS so chuỗi câu.
            if d.get("gd") is None and lc.la_khop_ma_chi_khac_tien_te(d):
                d["the"]["vi_sao"] = d.get("vi_sao")


def _bac(d, r):
    """Bac cua mot giao dich so voi dong lenh — cung ten hai chieu.

    ⭐⭐ `WO-037` *(`BA-07` v3.9 §4h ⓵ dòng `bac`)* — thứ tự chia **giống hệt**
      cửa `/so` *(`man_ghep.so_theo_lenh`)*: `ma` *(khớp mã, **mọi** tiền tệ)*
      › **khác tiền tệ** ⇒ `khac_tien_te` › `tien` › `cung_tien_te`.
      ⓐ `KQ-036 F-2`: nhánh cuối cũ trả `cung_tien_te` cho **mọi** dòng còn
         lại — kể cả dòng USD dưới lệnh VND ⇒ chip *"④ cùng đơn vị tiền"* cạnh
         `lech = null` *(lỗi `(d)` của `WO-032` sống ở cửa thứ hai)*. Sổ thật
         02/10: **0 / 2.262** mối nối khác tiền tệ ⇒ ca biên *(mối nối dựng
         ngoài cửa ghi — bộ nạp `chen_moi_noi`)*.
      ⓑ `KQ-036 F-1`: so tiền tệ bằng **cùng** `mg.ma_tien_te` *(`trim` + chữ
         hoa)* mà `lech_ung_vien` dùng — bản cũ `str(curr).upper()` ⛔ `trim`
         ⇒ `' vnd '` ↔ `VND` lệch `0` mà bậc `cung_tien_te`. Bài quét
         `tests/api/test_wo037_ro_may_theo_cua_ghi_pg.py` cấm mọi phép so
         `.upper() ==` trong tệp này.
    """
    if d.get("ma_canon") and canon_ref(r.get("doc_no")) == d["ma_canon"]:
        return "ma"
    if mg.ma_tien_te(r.get("curr")) != mg.ma_tien_te(d.get("curr")):
        return "khac_tien_te"
    try:
        if Decimal(str(r.get("tien"))) == Decimal(str(d.get("amount"))):
            return "tien"
    except (InvalidOperation, TypeError, ValueError):
        pass
    return "cung_tien_te"


def lenh_da_gan(yc: YeuCau):
    """Dong lenh chi **DA** tim duoc tien — bu cua `/queue/lenh-cho`.

    ⛔⛔ `GAP-API-08`: truoc cua nay, `/queue/lenh-cho` loc cung
       `NOT EXISTS (fls_moi_noi)` nen he ⛔ **khong co duong nao** hoi *"lenh
       chi nao DA co tien"* — va nua *"da gan"* cua man ghep chet theo day
       chuyen.

    ⭐ Moi hang mang `itl_da_gan[]` — mot **DANH SACH**: `23/2.219 = 1,0%`
      lenh gan nhieu hon mot dong tien.
    """
    try:
        t = lc.doc_lenh_da_gan(
            yc.conn, yc.pv,
            con_tro=yc.q.get("cursor") or None,
            limit=_so_nguyen(yc.q, "limit"))
    except ValueError as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    # ⭐⭐ `WO-032` vòng 2 `(i)` *(`BA-07` v3.8 §4h ⓵', `HOI-033`)*: gắn mã
    #   dòng lệnh **TRƯỚC** `_gan_gd` — `_bac` đọc `ma_canon` để chia bậc `ma`.
    #   ⛔ Thiếu dòng này *(trước 02/10)*: cửa này ⛔ chạy `xep_ro` nên ⛔ bao
    #   giờ có `ma_canon` ⇒ sổ thật **0 / 2.262** mối nối khớp số chứng từ
    #   được trả `ma`, chip *"✓ Đang gán"* `①` **0 / 2.219** lệnh.
    #   ⛔ Gọi `canon_ref` thẳng ở đây là bản thứ hai — dùng **cùng** hàm của
    #   `xep_ro`.
    lc.gan_ma_canon(t.dong)
    _gan_gd(t.dong, yc.conn, yc.pv)
    for d in t.dong:
        d["the"] = mg.khuon_the_lenh(d)
    _gd_vao_the(t.dong)
    return _trang_ra(t), "flash"


def lenh_cho_ro(yc: YeuCau):
    """Dem dong lenh cho theo **RO** — `may` · `nguoi` · `khong` (`BA-12 §2`).

    ⛔⛔ **Vi sao la mot cua RIENG chu ⛔ khong nhet vao `/lenh-cho/summary`.**
       Cai kia dem theo **don vi tien te** *(`QĐ-ITL-58`)*, cai nay dem theo
       **ai tra loi duoc**. Gop hai truc vao mot cua se ra mot bang hai chieu
       ma ⛔ khong ai hoi, va lam ca hai kho doc.

    ⭐ Tra ca `tong` de nguoi doc **cong lai duoc**: ba ro phai khep ve `tong`.
      Mot bang phan loai ⛔ khong cong ve tong la mot bang ⛔ khong kiem duoc.
    """
    try:
        return lc.dem_theo_ro(yc.conn, yc.pv), "flash"
    except ValueError as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e


def mot_dong_lenh(yc: YeuCau):
    """**Toan bo** mot dong lenh chi — 8 truong + ca 28 cot THO + ca phieu.

    ⛔ `404` neu ⛔ khong co, **cung mot cau** cho *"khong ton tai"* va *"ngoai
      pham vi"* — noi ra su khac biet la ro thong tin ve cai kho.
    """
    pid = yc.tham.get("pm_line_id") or ""
    d = lc.doc_mot_dong_lenh(yc.conn, yc.pv, pid)
    if d is None:
        raise LoiCua("FLS-NOT-FOUND",
                     f"pm_line_id={pid!r} ngoai {yc.pv.mo_ta()}")
    return d, "flash"


def lenh_cho_tom(yc: YeuCau):
    """Chan man phia lenh chi — **theo tung tien te**, ⛔ khong co dong "tong".

    ⭐ Tra ca `so_dong_duyet` va `so_dong_chua_duyet`: hai loai viec **khac
      nhau**, va mot con so gop lai se lam ke toan tuong ho con **1.345** viec
      trong khi phan ho lam duoc chi la **1.070**.
    """
    tho = str(yc.q.get("muc_pct", "")).strip()
    try:
        muc = Decimal(tho) if tho else Decimal(90)
    except InvalidOperation:
        raise LoiCua("FLS-BAD-REQUEST",
                     f"`muc_pct={tho}` khong phai mot so") from None
    try:
        return {"theo_tien_te": lc.dem_lenh_cho(yc.conn, yc.pv, muc)}, "flash"
    except ValueError as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e


# ⭐⭐ Bo khoa **BANG CHUNG** — to cai gi trong dien giai sao ke.
#
# ⛔⛔ Gan o TANG CUA chu ⛔ khong o `lenh_cho.py`: `man_ghep` DA nhap
#    `lenh_cho`, nen goi nguoc lai la mot **vong nhap** — va cong
#    `import-linter` se do ngay. Hai cua deu tra cung khuon
#    `{dong_lenh, ung_vien}`, nen mot ham dung chung o day la du.
#
# ⛔ Va **⛔ khong** de JS tu tinh: bo tu rac la mot **luat nghiep vu**
#   *(tu nao la ten phap ly vo nghia khi doi chieu)*, ⛔ khong phai mot meo
#   hien thi. De o JS thi ⛔ khong bai thu Python nao cham toi no.
def _gan_khoa_to(d):
    """Them `khoa_to[]` cho tung ung vien. ⛔ Sua tai cho, tra lai chinh `d`."""
    if not isinstance(d, dict) or not d.get("ung_vien"):
        return d
    lenh = d.get("dong_lenh")
    if not lenh:
        return d
    the = mg.khuon_the_lenh(lenh)
    for u in d["ung_vien"]:
        u["khoa_to"] = mg.khoa_bang_chung(the, u)
    return d


def ung_vien_tien(yc: YeuCau):
    """Dong TIEN ung vien cho MOT dong lenh — chieu NGUOC cua `ung_vien`.

    ⛔ Duong nay ⛔ khong ghi gi. Bon bac **soi guong** chieu thuan
      *(`ma`/`tien`/`gan_tien`/`cung_tien_te`)*, va ten bac giu **y nguyen** de
      hai man hinh noi **cung mot tu** cho cung mot y.
    """
    ma = str(yc.tham.get("pm_line_id", "")).strip()
    if not ma:
        raise LoiCua("FLS-BAD-REQUEST", "thieu `pm_line_id`")
    d = lc.ung_vien_itl(yc.conn, yc.pv, ma,
                        n=_so_nguyen(yc.q, "limit") or bc.UNG_VIEN_MAC_DINH)
    if d is None:
        raise LoiCua("FLS-NOT-FOUND",
                     f"pm_line_id={ma!r} ⛔ khong co trong anh chup hieu luc "
                     f"cua {yc.pv.mo_ta()}")
    # ⭐⭐⭐ **NAN KHUON** — truoc `23/09` cua nay tra **hang THO** tu SQL
    #    (`tien` · `ps_no` · `ps_co` · `source_sheet`) trong khi man doc
    #    `amount` · `chieu` · `nguon` ⇒ **hai cot rong**, va `khop_dung_tien`
    #    so `Number(undefined)` ⇒ **MOI ung vien deu thanh "lech"** ⇒ nut
    #    `Gan` luon di duong canh bao. Mot phep khop DUNG trinh bay nhu SAI.
    # ⛔⛔ Bai thu cu song sot vi no chi hoi `bac` va `itl_id` — dung **hai
    #    khoa ma hang tho TINH CO cung co**.
    # ⭐ `/so` (Toan so) **da** nan khuon tu truoc ⇒ hai cua nuoi **mot** ham
    #   ve ma noi **hai** thu tieng.
    # ⭐ `WO-032`: `lech` tính lại bằng `mg.lech_ung_vien` so với `dong_lenh`
    #   *(mọi bậc — trước: bậc `ma` luôn `null`)*.
    d["ung_vien"] = [mg.khuon_ung_vien(u, lenh=d["dong_lenh"])
                     for u in d.get("ung_vien", [])]
    return _gan_khoa_to(d), "flash"


# ⭐⭐⭐ `GAP-SCR-14` — ghi danh ba cua PHIA LENH CHI.
#
# ⛔⛔ **Ba ham nay dinh nghia SAU so dang ky `HAM` o tren, nen chung phai
#    duoc `update` vao — va cong `soi_bang_tuyen` da bat dung dieu do o lan
#    chay dau: *"⛔ khong co ham `lenh_cho`"* × 3.** Ham **ton tai** trong
#    module *(`hasattr` = True)* nhung **⛔ chua duoc ghi danh** ⇒ ba tuyen se
#    la ba duong **404 im lang** neu chi doc `hasattr` ma tin.
#    ⇒ Cong ay do vi no soi **so dang ky**, ⛔ khong soi module.
#    ⭐ Và nó bắt lại **đúng lần nữa** ngày `11/09`: thêm `lenh_cho_ro`
#      *(`G2`)*, quên dòng dưới đây, cổng đỏ ngay với cùng một câu. Một bài
#      học nằm trong chú thích ⛔ **không** ngăn được lần sau — **cổng** thì có.
def so_theo_lenh(yc: YeuCau):
    """TOAN SO nhin tu MOT dong lenh — `QĐ-ITL-148` · `BA-07 §4h ⓹`.

    ⭐⭐ Voi lenh may ⛔ khong tim duoc ung vien nao *(**768** dong)*, day la
      duong duy nhat de nguoi lam tiep ⇒ man **⛔ khong bao gio la ngo cut**.
    """
    ma = str(yc.tham.get("pm_line_id", "")).strip()
    if not ma:
        raise LoiCua("FLS-BAD-REQUEST", "thieu `pm_line_id`")
    d = mg.so_theo_lenh(yc.conn, yc.pv, ma, q=yc.q.get("q"),
                        n=_so_nguyen(yc.q, "limit") or mg.SO_MAC_DINH)
    if not d:
        raise LoiCua("FLS-NOT-FOUND",
                     f"pm_line_id={ma!r} ⛔ khong co trong anh chup hieu luc "
                     f"cua {yc.pv.mo_ta()}")
    # ⭐ CA HAI cua ung vien deu phai mang `khoa_to` — man ⛔ khong duoc biet
    #   *"dang o che do Toan so hay khong"* de quyet co to bang chung hay khong.
    return _gan_khoa_to(d), "flash"


def chum_moi_noi(yc: YeuCau):
    """Cac dong lenh mot cu `Bo gan` se go — ⭐ **KEM TEN**.

    ⛔ Cua `unmatch` bo **TOAN BO** moi noi cua dong tien *(`QĐ-ITL-69`)*.
      Owner chot `21/09`: **giu cua, MAN noi ra thiet hai**.
    ⭐ Do: chi **25/2.222 = 1,1%** dong tien mang chum ⇒ man **chi hoi o `1,1%`
      ca ay**; hoi ca `2.222` lan la cach nhanh nhat day nguoi ta bam `OK`
      ⛔ khong doc.
    """
    i = _so_nguyen(yc.tham, "itl_id")
    if i is None:
        raise LoiCua("FLS-BAD-REQUEST", "thieu `itl_id`")
    ds = mg.chum_cua_dong_tien(yc.conn, yc.pv, i)
    return {"itl_id": i, "dong_lenh": ds, "so_dong": len(ds),
            "can_hoi": len(ds) > 1}, "flash"


HAM.update({"lenh_cho": lenh_cho, "lenh_cho_tom": lenh_cho_tom,
            "lenh_cho_ro": lenh_cho_ro, "ung_vien_tien": ung_vien_tien,
            "mot_dong_lenh": mot_dong_lenh,
            "so_theo_lenh": so_theo_lenh, "chum_moi_noi": chum_moi_noi,
            # ⭐ `GAP-API-08` — tuyen 40. ⛔ Quen dong nay la mot duong
            #   **404 im lang**, va cong `soi_bang_tuyen` da bat dung
            #   loi ay **hai lan** roi.
            "lenh_da_gan": lenh_da_gan})


# ══ ⭐⭐ ISP 3.1.2 · `C1` (`WO-075`) — LÕI CONFIG: `IX.FX` tỷ giá tháng ══
#
# ⛔ Hàm này chỉ ĐỌC + DỌN HÌNH: nạp/kiểm *(một dòng/tháng · VND = 1 · 5 tiền tệ ·
#   thiếu/trùng/lạc)* nằm ở `fls/cau_hinh/fx.py` — đúng luật đầu tệp *"router mỏng,
#   ⛔ chứa luật"*. Tỷ giá đi ra là `Decimal` ⇒ vỏ `bao.py` in thành **CHUỖI**
#   *(⛔ `float`)*.
# ⚠ `yc.conn` ⛔ dùng: số đến từ nguồn TĨNH *(4 tháng TỔNG HỢP)* cho tới `C5`.
#   Cửa vẫn mở một kết nối CHỈ ĐỌC cho mọi tuyến — vô hại, và ⛔ đáng một nhánh
#   riêng trong `cua.py` *(tệp đã qua rà soát `P4`)* cho một tuyến sống tới `C5`.
# ⚠ Nguồn tĩnh hỏng ⇒ `fx.LoiFX` lọt lên `cua.py` ⇒ `500 FLS-INTERNAL` + một
#   dòng nhật ký mang đủ lý do: tệp đi cùng mã hỏng là lỗi CỦA MÁY, ⛔ của người
#   gọi — và `MA_LOI` ⛔ có mã riêng cho nó *(thêm mã là việc của `BA-07` §5)*.
# ⭐ `data_status = flash`: số tổng hợp ⛔ được khoác `reconciled`/`signed`
#   *(`INV-I14`)*; ký tháng là `C7`.
# ⛔⛔ Vòng sửa sau R1 *(`C1-R1-07`, `KQ-077`)* — R1 gọi máy thật
#    `GET /config/fx?run_id=NAP-2026-01-01-X` ⇒ `200`, `meta.pham_vi = 'lan nap
#    NAP-2026-01-01-X'` · `meta.run_id = 'NAP-2026-01-01-X'`, mà `data` TRÙNG KHÍT
#    lượt trơn: bảng tỷ giá ⛔ theo lần nạp, nên `meta` *(lời khai VỀ số — `INV-I14`)*
#    nói một phạm vi **⛔ được áp**. Hai cách chữa; chọn **TỪ CHỐI** `run_id`
#    *(`400 FLS-BAD-REQUEST`)*, ⛔ trả `pham_vi = 'tinh'`, vì:
#      ⓐ người gọi gửi `run_id` là đang hỏi *"số của LẦN NẠP này"* — trả số chung kèm
#         200 là trả lời một câu KHÁC, im lặng; 400 nói thẳng câu ấy ⛔ có nghĩa ở đây;
#      ⓑ `meta.pham_vi` do `cua.py` dựng từ `PhamVi` *(ba kiểu, "va chi ba" —
#         `fls/repo/pham_vi.py`)*: thêm kiểu `tinh` là đổi hai tệp ngoài làn BE-CF, đã
#         qua rà soát `P4`;
#      ⓒ vẫn đúng sau `C5`: kho config chỉ-thêm cũng ⛔ theo lần nạp.
#    ⚠ Còn lại *(ngoài làn, ghi ở `BG-076`)*: lượt TRƠN vẫn mang `meta.pham_vi = 'chi
#      lan nap that'` — nhãn mặc định của MỌI tuyến, cũng ⛔ áp lên bảng tĩnh.
def ty_gia(yc: YeuCau):
    """`GET /config/fx` — hợp đồng ISP 3.1.2 Step 2 mục 2, **nguyên văn**:
    `{bang, nguon, ky:[{yyyymm, USD, SGD, COP, VND, HKD, trang_thai}], thieu,
    trung, lac}`.

    ⭐⭐ `C5` (`WO-142`): đọc từ **KHO** `fls_cau_hinh_*` *(⛔ còn ảnh tĩnh)* qua
       `cau_hinh_repo.doc_fx(yc.conn)`. Hợp đồng ra ⛔ đổi — chỉ đổi NGUỒN.
    ⛔ Kho RỖNG *(chưa nạp)* ⇒ `409 FLS-CAUHINH-CHUA-KHAI` *(có TÊN)*, ⛔ rơi về
       ảnh tĩnh, ⛔ trả bản mặc định *(AC-5)*.
    """
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"bang ty gia ⛔ theo lan nap — bo `run_id` "
                     f"({yc.pv.mo_ta()}): `meta` ⛔ duoc khai mot pham vi ⛔ ap")
    try:
        b = chc.doc_fx(yc.conn)
    except chc.ChuaKhai as e:
        raise LoiCua("FLS-CAUHINH-CHUA-KHAI", str(e)) from e
    except chc.BangLa as e:      # ⛔ xảy ra (`bang` cố định) — ⛔ nuốt lỗi
        raise LoiCua("FLS-CAUHINH-BANG-LA", str(e)) from e
    except chc.BanHong as e:     # bản bẩn ⇒ lỗi CÓ TÊN, ⛔ 500 FLS-INTERNAL (C5-R1-04)
        raise LoiCua("FLS-CAUHINH-BAN-HONG",
                     "ban cau hinh trong kho ⛔ doc ra duoc — bao nguoi dung he") from e
    # ⭐ `C7`: `da_ky` CHỈ khi chữ ký còn phủ đúng tỷ giá hiện hành; dòng đã ký mang thêm
    #   `actor` + `ky_luc` *(dòng chưa ký ⛔ đổi một byte so với C1)*.
    da_ky = chc.doc_ky_fx(yc.conn)

    def _dong(d):
        k = da_ky.get(d.yyyymm)
        r = {"yyyymm": d.yyyymm, **{te: d.ty_gia[te] for te in fx.TIEN_TE},
             "trang_thai": d.trang_thai}
        if k is not None and k.dau_van_tay == fx.dau_van_tay(d):
            r.update(trang_thai="da_ky", actor=k.actor, ky_luc=k.ky_luc)
        return r
    return {"bang": fx.BANG, "nguon": b.nguon,
            "ky": [_dong(d) for d in b.ky],
            "thieu": list(b.thieu), "trung": list(b.trung),
            "lac": list(b.lac)}, "flash"


# ⛔ Quên dòng dưới là một đường **404 im lặng** — lỗi `soi_bang_tuyen` đã bắt
#   ba lần ở tệp này *(xem trên)*.
HAM.update({"ty_gia": ty_gia})


# ⭐⭐ `C7` (`WO-212`) — `POST /config/fx/{yyyymm}/sign`: niêm phong một tháng (D1).
# `actor` = `yc.actor` = TỪ THẺ *(`the.kiem` → `Nguoi`; cửa còn từ chối `actor` trong
# thân)* — ⛔ đọc từ `yc.than`. Mọi thẻ hợp lệ đều ký được *(O11, `GAP-WEB-01`)*.
def ky_thang_fx(yc: YeuCau):
    """`POST /config/fx/{yyyymm}/sign` ⇒ 201 `{bang, yyyymm, trang_thai:'da_ky', actor,
    ky_luc}`; `yyyymm` hỏng ⇒ 400 · tháng ⛔ có trong IX.FX ⇒ 404 · đã ký ⇒ 409."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"ky thang ⛔ theo lan nap — bo `run_id` ({yc.pv.mo_ta()})")
    try:
        k = chc.ky_fx(yc.conn, yc.tham["yyyymm"], actor=yc.actor)
    except fx.LoiFX as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    except chc.ThangKhongCo as e:
        raise LoiCua("FLS-NOT-FOUND", str(e)) from e
    except chc.DaKy as e:
        raise LoiCua("FLS-CAUHINH-DA-KY", str(e)) from e
    except chc.ChuaKhai as e:
        raise LoiCua("FLS-CAUHINH-CHUA-KHAI", str(e)) from e
    except chc.BanHong as e:
        raise LoiCua("FLS-CAUHINH-BAN-HONG",
                     "ban cau hinh trong kho ⛔ doc ra duoc — bao nguoi dung he") from e
    return {"bang": fx.BANG, "yyyymm": k.yyyymm, "trang_thai": "da_ky",
            "actor": k.actor, "ky_luc": k.ky_luc}, "flash"


HAM.update({"ky_thang_fx": ky_thang_fx})


# ⭐⭐ `C13` (`WO-257`) — bản báo cáo KÝ có phiên bản. `actor` = `yc.actor` TỪ THẺ.
def _dong_ban_ky(b: "chc.BanKy") -> dict:
    r = {"phien_ban": b.phien_ban, "checksum": b.checksum, "trang_thai": b.trang_thai,
         "nguoi_dua": b.nguoi_dua, "dua_luc": b.dua_luc}
    if b.trang_thai == "da_ky":
        r.update(actor=b.actor, ky_luc=b.ky_luc)
    return r


def ban_ky_ds(yc: YeuCau):
    """`GET /report/snapshot/{ky}` ⇒ `{ky, ban:[{phien_ban, checksum, trang_thai, nguoi_dua,
    dua_luc; da_ky thêm actor · ky_luc}]}` cũ → mới. Kỳ chưa có bản ⇒ `ban: []`."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"ban bao cao ky ⛔ theo lan nap — bo `run_id` ({yc.pv.mo_ta()})")
    try:
        ds = chc.doc_ban_ky(yc.conn, yc.tham["ky"])
    except ban_ky.LoiBanKy as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    return {"ky": ban_ky.kiem_ky(yc.tham["ky"]), "ban": [_dong_ban_ky(b) for b in ds]}, "flash"


def ban_ky_ky(yc: YeuCau):
    """`POST /report/snapshot/{ky}/sign` ⇒ 201 `{ky, phien_ban, checksum, trang_thai:'da_ky',
    actor, ky_luc}`; `ky` hỏng ⇒ 400 · chưa có bản ⇒ 404 · bản mới nhất đã ký ⇒ 409."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"ban bao cao ky ⛔ theo lan nap — bo `run_id` ({yc.pv.mo_ta()})")
    try:
        b = chc.ky_ban(yc.conn, yc.tham["ky"], actor=yc.actor)
    except ban_ky.LoiBanKy as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    except chc.ThangKhongCo as e:
        raise LoiCua("FLS-NOT-FOUND", str(e)) from e
    except chc.DaKy as e:
        raise LoiCua("FLS-CAUHINH-DA-KY", str(e)) from e
    return {"ky": b.ky, "phien_ban": b.phien_ban, "checksum": b.checksum,
            "trang_thai": "da_ky", "actor": b.actor, "ky_luc": b.ky_luc}, "flash"


HAM.update({"ban_ky_ds": ban_ky_ds, "ban_ky_ky": ban_ky_ky})


# ══ ⭐⭐ ISP 3.1.2 · `C4` (`WO-122`) — LÕI CONFIG: cây `IX.HD` (hợp đồng) ══
#
# ⛔ Hàm này chỉ ĐỌC + DỌN HÌNH: nạp ảnh ATL + kiểm cha–con *(cha có thật · ⛔ chu
#   trình · cấp ⛔ nhảy)* nằm ở `fls/cau_hinh/hd.py` — đúng luật *"router mỏng, ⛔
#   chứa luật"*. ⛔⛔ `cha = Σ con` là việc engine **H5**; ⛔ hoà giải `74 ↔ 73` —
#   chỉ **liệt kê** `chenh_mapping_master` *(ràng buộc WO-122; `BG-107`: `{NCF}`)*.
# ⭐⭐ `C5` (`WO-142`): đọc từ **KHO** qua `cau_hinh_repo.doc_hd`/`doc_mm` *(⛔ còn
#   ảnh tĩnh)*. `yc.conn` nay CÓ dùng — cửa mở kết nối CHỈ ĐỌC cho mọi tuyến.
# ⭐ `data_status = flash`: config ⛔ được khoác `reconciled`/`signed` *(`INV-I14`)*.
# ⛔ Vòng `?run_id=` ⇒ `400` — CÙNG lý do `C1-R1-07` *(`ty_gia` trên)*: kho config
#   chỉ-thêm cũng ⛔ theo lần nạp, nên `meta` nói một phạm vi ⛔ được áp. Từ chối.
def cay_hd(yc: YeuCau):
    """`GET /config/hd` — cây IX.HD từ kho + đối chiếu Mapping Master.

    Trả `{bang:'IX.HD', nguon, nguon_mm, so_atl (74), so_mapping_master (73),
    chenh_mapping_master:[mã ATL ⛔ có ở MM], goc:[mã gốc], nhom:[6 nhóm],
    nut:[{ma, ten, cha, cap, nhom, dong_sheet, con_cua:[mã con], la}]}`.

    ⛔ Kho RỖNG ⇒ `409 FLS-CAUHINH-CHUA-KHAI` *(có TÊN)*, ⛔ rơi về ảnh tĩnh *(AC-5)*.
    """
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"cay IX.HD ⛔ theo lan nap — bo `run_id` "
                     f"({yc.pv.mo_ta()}): `meta` ⛔ duoc khai mot pham vi ⛔ ap")
    try:
        cay = chc.doc_hd(yc.conn)
        mm = chc.doc_mm(yc.conn)
    except chc.ChuaKhai as e:
        raise LoiCua("FLS-CAUHINH-CHUA-KHAI", str(e)) from e
    except chc.BangLa as e:      # ⛔ xảy ra (`bang` cố định) — ⛔ nuốt lỗi
        raise LoiCua("FLS-CAUHINH-BANG-LA", str(e)) from e
    except chc.BanHong as e:     # bản bẩn ⇒ lỗi CÓ TÊN, ⛔ 500 FLS-INTERNAL (C5-R1-04)
        raise LoiCua("FLS-CAUHINH-BAN-HONG",
                     "ban cau hinh trong kho ⛔ doc ra duoc — bao nguoi dung he") from e
    atl_ma = {n.ma for n in cay.nut}
    return {"bang": hd.BANG, "nguon": cay.nguon, "nguon_mm": mm.nguon,
            "so_atl": len(cay.nut), "so_mapping_master": len(mm.ma),
            # ⛔ CHỈ liệt kê — ⛔ hoà giải. `sorted` cho tất định.
            "chenh_mapping_master": sorted(atl_ma - set(mm.ma)),
            "goc": list(cay.goc), "nhom": list(cay.nhom),
            "nut": [{"ma": n.ma, "ten": n.ten, "cha": n.cha, "cap": n.cap,
                     "nhom": n.nhom, "dong_sheet": n.dong_sheet,
                     "con_cua": list(cay.con_cua(n.ma)), "la": cay.la(n.ma)}
                    for n in cay.nut]}, "flash"


HAM.update({"cay_hd": cay_hd})


# ══ ⭐⭐ ISP 3.1.2 · `C6` (`WO-152`) — `IX.PER`: lịch kỳ ══
# Ngày đầu + luật ghi nhận ĐỌC TỪ KHO `fls_cau_hinh_*` (⛔ gõ cứng ở mã). `GET`, ⛔ ghi.
# `?run_id=` ⇒ `400` — cùng lý do `C1-R1-07` (config ⛔ theo lần nạp).
def cau_hinh_per(yc: YeuCau):
    """`GET /config/per` ⇒ `{bang, nguon, ngay_dau, ky_dau, luat:{ma,ten}, luat_chua_ky}`.
    Kho chưa nạp ⇒ `409 FLS-CAUHINH-CHUA-KHAI`; luật `B` trong kho ⇒ `409 LUAT_CHUA_KY`."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"lich ky IX.PER ⛔ theo lan nap — bo `run_id` "
                     f"({yc.pv.mo_ta()}): `meta` ⛔ duoc khai mot pham vi ⛔ ap")
    try:
        lich = chc.doc_per(yc.conn)
    except chc.ChuaKhai as e:
        raise LoiCua("FLS-CAUHINH-CHUA-KHAI", str(e)) from e
    except chc.BangLa as e:
        raise LoiCua("FLS-CAUHINH-BANG-LA", str(e)) from e
    except chc.BanHong as e:
        raise LoiCua("FLS-CAUHINH-BAN-HONG",
                     "ban cau hinh trong kho ⛔ doc ra duoc — bao nguoi dung he") from e
    except ky.LoiKy as e:
        raise LoiCua("FLS-CAUHINH-LUAT-CHUA-KY", str(e)) from e
    k = ky.ky_cua(lich.ngay_dau)
    return {"bang": ky.BANG, "nguon": lich.nguon, "ngay_dau": lich.ngay_dau.isoformat(),
            "ky_dau": {"nam": k.nam, "nua": k.nua, "quy": k.quy, "thang": k.thang},
            "luat": {"ma": lich.luat, "ten": ky.TEN_LUAT[lich.luat]},
            "luat_chua_ky": list(ky.LUAT_CHUA_MO)}, "flash"


HAM.update({"cau_hinh_per": cau_hinh_per})


# ══ ⭐⭐ ISP 3.1.2 · `C9` (`WO-172`) — LÕI CONFIG: `IX.VEN` vendor · network · cách tính ══
# Khuôn `ty_gia`/`cay_hd`: đọc KHO, `run_id` ⇒ 400, lỗi có TÊN. `cach_tinh` chỉ là NHÃN
# *(phép tính riêng ở `H10`)*.
def cau_hinh_ven(yc: YeuCau):
    """`GET /config/ven` — `{bang, nguon, so_dong, dong:[…], nhan_rieng, cdt1}`."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"bang IX.VEN ⛔ theo lan nap — bo `run_id` "
                     f"({yc.pv.mo_ta()}): `meta` ⛔ duoc khai mot pham vi ⛔ ap")
    try:
        b = chc.doc_ven(yc.conn)
    except chc.ChuaKhai as e:
        raise LoiCua("FLS-CAUHINH-CHUA-KHAI", str(e)) from e
    except chc.BangLa as e:
        raise LoiCua("FLS-CAUHINH-BANG-LA", str(e)) from e
    except chc.BanHong as e:
        raise LoiCua("FLS-CAUHINH-BAN-HONG",
                     "ban cau hinh trong kho ⛔ doc ra duoc — bao nguoi dung he") from e
    return {"bang": vendor.BANG, "nguon": b.nguon, "so_dong": len(b.dong),
            "dong": [{"thu_tu": d.thu_tu, "dong_sheet": d.dong_sheet, "No": d.no,
                      "vendor": d.vendor, "network": d.network, "account": d.account,
                      "pct": d.pct, "cashin_month": d.cashin_month,
                      "cashin_day": d.cashin_day, "cach_tinh": d.cach_tinh,
                      "so": d.so}                                  # DT9b: chỉ THÊM trường
                     for d in b.dong],
            "nhan_rieng": list(b.nhan_rieng), "cdt1": list(b.cdt1)}, "flash"


HAM.update({"cau_hinh_ven": cau_hinh_ven})


# ══ ⭐⭐ ISP 3.1.2 · `C11` (`WO-180`) — `IX.ALR`: luật phân bổ hiệu lực theo kỳ + cờ TẮT ══
# Khuôn `cau_hinh_ven`: đọc KHO, `run_id` ⇒ 400, lỗi có TÊN. `GET`, ⛔ ghi — ⛔ tuyến bật cờ (D2).
def cau_hinh_alr(yc: YeuCau):
    """`GET /config/alr` — `{bang, nguon, so_luat, dem_phuong_phap, so_bat, luat:[…]}`."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"bang IX.ALR ⛔ theo lan nap — bo `run_id` "
                     f"({yc.pv.mo_ta()}): `meta` ⛔ duoc khai mot pham vi ⛔ ap")
    try:
        b = chc.doc_alr(yc.conn)
    except chc.ChuaKhai as e:
        raise LoiCua("FLS-CAUHINH-CHUA-KHAI", str(e)) from e
    except chc.BangLa as e:
        raise LoiCua("FLS-CAUHINH-BANG-LA", str(e)) from e
    except chc.BanHong as e:
        raise LoiCua("FLS-CAUHINH-BAN-HONG",
                     "ban cau hinh trong kho ⛔ doc ra duoc — bao nguoi dung he") from e
    dem: dict[str, int] = {}
    for x in b.luat:
        dem[x.phuong_phap] = dem.get(x.phuong_phap, 0) + 1
    return {"bang": luat_pb.BANG, "nguon": b.nguon, "so_luat": len(b.luat),
            "dem_phuong_phap": dem, "so_bat": sum(1 for x in b.luat if x.bat),
            "luat": [{"hd": x.hd, "tu_ky": x.tu_ky, "phuong_phap": x.phuong_phap,
                      "nhan_mm": x.nhan_mm, "driver": x.driver, "bat": x.bat,
                      "khong_qua_allocate": x.khong_qua_allocate,
                      "ngoai_le": list(x.ngoai_le_cdt1)} for x in b.luat]}, "flash"


HAM.update({"cau_hinh_alr": cau_hinh_alr})


# ══ ⭐⭐ ISP 3.1.2 · `C10` (`WO-295`) — `IX.DRV`: driver theo (loại, CDT1, tháng) ══
# Khuôn `cau_hinh_alr`: đọc KHO, `run_id` ⇒ 400, lỗi có TÊN. `GET`, ⛔ ghi. Lọc `?loai=` · `?ky=`.
def cau_hinh_drv(yc: YeuCau):
    """`GET /config/drv` — `{bang, nguon, so_o_so, so_o_thieu, loai, cdt1, o_thieu_theo_ly_do,
    luoi:[{loai, cdt1, nam, thang:{yyyymm: số|null}}], o_thieu:[…], nb_le_so_dong}`."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST",
                     f"bang IX.DRV ⛔ theo lan nap — bo `run_id` "
                     f"({yc.pv.mo_ta()}): `meta` ⛔ duoc khai mot pham vi ⛔ ap")
    loai = yc.q.get("loai")
    if loai is not None and loai not in drv_mod.LOAI:
        raise LoiCua("FLS-BAD-REQUEST", f"loai={loai!r} ⛔ thuoc {list(drv_mod.LOAI)}")
    ky = yc.q.get("ky")
    if ky is not None and (not ky.isdigit() or not 1 <= int(ky) % 100 <= 12
                           or not 190001 <= int(ky) <= 299912):
        raise LoiCua("FLS-BAD-REQUEST", f"ky={ky!r} ⛔ yyyymm")
    try:
        b = chc.doc_drv(yc.conn)
    except chc.ChuaKhai as e:
        raise LoiCua("FLS-CAUHINH-CHUA-KHAI", str(e)) from e
    except chc.BangLa as e:
        raise LoiCua("FLS-CAUHINH-BANG-LA", str(e)) from e
    except chc.BanHong as e:
        raise LoiCua("FLS-CAUHINH-BAN-HONG",
                     "ban cau hinh trong kho ⛔ doc ra duoc — bao nguoi dung he") from e
    ok = lambda l, t: (loai is None or l == loai) and (ky is None or int(ky) == t)   # noqa: E731
    luoi, thieu_ngoai = [], []
    for (l, c), r in sorted(b.luoi.items()):
        if loai is not None and l != loai:
            continue
        th = {int(r["nam"]) * 100 + i: r[drv_mod.THANG[i - 1]] for i in range(1, 13)}
        if ky is not None:
            th = {t: v for t, v in th.items() if t == int(ky)}
            if not th:      # `C10-R1-02`: kỳ ⛔ có trong lưới ⇒ null (thiếu) + dòng `o_thieu` CÓ TÊN, ⛔ rỗng
                th = {int(ky): None}
                thieu_ngoai.append({"loai": l, "cdt1": c, "thang": int(ky),
                                    "ly_do": f"nguồn ⛔ có driver năm {int(ky) // 100} "
                                             f"(ảnh DT10 chỉ có {r['nam']})"})
        luoi.append({"loai": l, "cdt1": c, "nam": r["nam"], "thang": {str(t): v for t, v in th.items()}})
    thieu = [{"loai": l, "cdt1": c, "thang": t, "ly_do": ly}
             for (l, c, t), ly in sorted(b.thieu.items()) if ok(l, t)] + thieu_ngoai
    dem: dict[str, int] = {}
    for x in thieu:
        dem[x["ly_do"]] = dem.get(x["ly_do"], 0) + 1
    return {"bang": drv_mod.BANG, "nguon": b.nguon,
            "so_o_so": sum(1 for x in luoi for v in x["thang"].values() if v is not None),
            "so_o_thieu": len(thieu), "loai": list(drv_mod.LOAI),
            "cdt1": list(drv_mod.CDT1_LUOI), "luoi": luoi, "o_thieu": thieu,
            "o_thieu_theo_ly_do": dem,
            "nb_le_so_dong": len(b.nb_le)}, "flash"      # NB theo LE: ⛔ trong lưới CDT1 (AC-4)


HAM.update({"cau_hinh_drv": cau_hinh_drv})


# ⭐⭐ `WO-383` (AC-3): KẾT QUẢ CHẠY AGENT — hai tuyến CHỈ ĐỌC trên hai sổ chỉ-THÊM `0028`. ⛔ phạm vi lần nạp (sổ này ⛔ gắn
#    lần nạp nào) ⇒ `run_id` ⇒ 400 như các tuyến config. Màn staging chạy bằng `fls_doc`; ghi CHỈ qua bộ đẩy (`fls_ghi`).
def agent_vong_ds(yc: YeuCau):
    """`GET /agent/vong` ⇒ `{vong:[{vong_id, loai, thoi_diem, ket, che_do, so_goi, so_loi_goi_kho, usd_that, usd_uoc,
    tep_nguon, ngon_ma, actor, luc}], gioi_han}` mới → cũ. Sổ rỗng ⇒ `vong: []`."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST", f"so ket qua agent ⛔ theo lan nap — bo `run_id` ({yc.pv.mo_ta()})")
    return {"vong": kqa.ds_vong(yc.conn), "gioi_han": kqa.GIOI_HAN_DS}, "flash"


def agent_vong_ct(yc: YeuCau):
    """`GET /agent/vong/{vong_id}` ⇒ một vòng (+ `ly_do` · `chi_so` · `checksum_skill`) + `goi[]` + `tong_goi{mo_hinh,
    agent, skill, nguon_usd}`. `vong_id` ⛔ số ⇒ 400 · ⛔ có ⇒ 404."""
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST", f"so ket qua agent ⛔ theo lan nap — bo `run_id` ({yc.pv.mo_ta()})")
    t = yc.tham["vong_id"]
    if not t.isdigit() or len(t) > 18:
        raise LoiCua("FLS-BAD-REQUEST", f"vong_id={t[:20]!r} ⛔ phai so nguyen duong")
    try:
        return kqa.mot_vong(yc.conn, int(t)), "flash"
    except kqa.KhongCo as e:
        raise LoiCua("FLS-NOT-FOUND", str(e)) from e


HAM.update({"agent_vong_ds": agent_vong_ds, "agent_vong_ct": agent_vong_ct})


# ══ ⭐⭐ LÁT 02/12 · làn C · `WO-423` — LÔ TỆP GỐC: tải · nhận diện · duyệt ánh xạ · chạy · tải đầu ra ══
# ⛔ Luật nghiệp vụ ở ĐÂY = 0: nhận khuôn · chuẩn hoá · đối chiếu là hàm của LÀN A (`fls.nap_csv.*`); gọi Job là hàm TIÊM
#   `goi_job(lo_id, buoc)` của LÀN D; ghi/đọc kho là `fls.repo.lo_repo`. Tuyến chỉ: boc tham số → gọi → dịch lỗi CÓ TÊN.
# ⛔ `actor` = `yc.actor` (Q1). ⛔ tuyến ⛔ trả nội dung tệp trong JSON — chỉ tuyến TẢI VỀ trả (`TepTai`).
import base64 as _b64
import binascii as _binascii
import importlib as _importlib
import re as _re
import urllib.parse as _urlparse

from fls.nap_csv import khuon_anh_xa as _kax
from fls.repo import lo_repo as lor
from fls.repo import luat_repo as lur

#: Tên hàm của làn A — `(module, hàm)`. Bài TIÊM bản giả qua `NAP_CSV`; ⛔ cả hai ⇒ `FLS-NAP-CSV-CHUA-NOI` (503 CÓ TÊN, ⛔ im lặng).
_TEN_MODUL_NAP_CSV: dict[str, tuple[str, str]] = {
    "nhan": ("fls.nap_csv.nhan_khuon", "nhan"),
    "chuan_hoa": ("fls.nap_csv.chuan_hoa", "chuan_hoa"),
    "doi_chieu": ("fls.nap_csv.doi_chieu_tep", "doi_chieu"),
    "luoi": ("fls.nap_csv.luoi_giao_dich", "dung_luoi"),              # 4A1 · A1-13 — lưới Giao dịch của lô
}
NAP_CSV: dict[str, Callable[..., Any]] = {}
_KHOA_NHAN = ("ket", "ho", "hang_tieu_de", "van_tay_khuon", "ten_cot_goc", "luat", "cot_khac")
_KET_CAN_ANH_XA = ("KHUON_MOI", "DO")       # chặn `chay`
_ID_TOI_DA = 2 ** 62
#: ⭐ R1-04 (`C0212-R1-04`): hạn của MỘT bước Job (phút) = `--task-timeout=1800s` của `tools/staging/13_job_lo.sh` (đọc 02/12). Sự kiện cuối là
#:   `CHO_*`/`CHAY` CŨ hơn hạn ⇒ Job coi như CHẾT cứng (⛔ kịp ghi `LOI`): `de-xuat`/`chay` ghi `LOI{luat:QUA_HAN}` rồi cho kích lại.
HAN_JOB_PHUT = 30
_DANG_CHO = ("CHO_DE_XUAT", "CHO_CHAY", "CHAY")


def _bay_gio():
    """Đồng hồ của cửa (UTC, có múi) — MỘT chỗ để bài đặt đồng hồ giả (`monkeypatch.setattr(xu_ly, "_bay_gio", …)`)."""
    import datetime as _dt
    return _dt.datetime.now(_dt.timezone.utc)


def _het_han(d: dict[str, Any]) -> tuple[bool, int | None]:
    """`(quá hạn?, tuổi phút)` của dòng sự kiện CUỐI khi trạng thái là `CHO_*`/`CHAY`; trạng thái khác ⇒ `(False, None)`."""
    sk = [x for x in d["su_kien"] if x["loai"] not in lor.SU_KIEN_KHONG_DOI_TRANG_THAI]      # WO-431: `DOI_HO` ⛔ làm mới tuổi
    if d["trang_thai"] not in _DANG_CHO or not sk:
        return False, None
    tuoi = (_bay_gio() - sk[-1]["luc"]).total_seconds() / 60
    return tuoi > HAN_JOB_PHUT, int(tuoi)


def _ghi_neu_het_han(yc: "YeuCau", d: dict[str, Any], *, actor: str) -> None:
    """Job chết cứng ⇒ ghi `LOI{buoc, luat:QUA_HAN, tuoi_phut}` (chỉ-thêm) để lô thoát CHO_*/CHAY; ⛔ làm gì nếu chưa hết hạn."""
    het, tuoi = _het_han(d)
    if het:
        buoc = "de_xuat" if d["trang_thai"] == "CHO_DE_XUAT" else "chay"
        lor.them_su_kien(yc.conn, d["lo_id"], "LOI", {"buoc": buoc, "luat": "QUA_HAN", "tuoi_phut": tuoi}, actor=actor)
        d["trang_thai"], d["buoc_loi"] = "LOI", buoc


def _ma_job_ngan(r: Any) -> str | None:
    """R1-07: CHỈ tên lần chạy NGẮN (đoạn sau `/executions/`); `dict` của D ⇒ khoá `execution`; số/lạ ⇒ `None` (⛔ lộ project/vùng)."""
    if isinstance(r, dict):
        r = r.get("execution")
    if not isinstance(r, str) or not r:
        return None
    ten = r.rsplit("/executions/", 1)[-1] if "/executions/" in r else r.rsplit("/", 1)[-1]
    return ten if _re.fullmatch(r"[A-Za-z0-9._-]{1,80}", ten) else None


@dataclass(frozen=True)
class TepTai:
    """Câu trả lời THÔ của tuyến tải về — `cua.py` ghi nguyên byte với `Content-Disposition` (⛔ bọc JSON)."""

    kieu: str
    ten: str
    than: bytes


def _ham_nap_csv(ten: str) -> Callable[..., Any]:
    f = NAP_CSV.get(ten)
    if f is not None:
        return f
    modul, ham = _TEN_MODUL_NAP_CSV[ten]
    try:
        return getattr(_importlib.import_module(modul), ham)
    except (ImportError, AttributeError):
        raise LoiCua("FLS-NAP-CSV-CHUA-NOI", f"ham `{modul}.{ham}` (lan A) chua co trong ban nay") from None


def _id(yc: YeuCau, ten: str) -> int:
    t = yc.tham.get(ten, "")
    if not t.isdigit() or not 0 < int(t) < _ID_TOI_DA:
        raise LoiCua("FLS-BAD-REQUEST", f"{ten} phai la so nguyen duong")
    return int(t)


def _khong_run_id(yc: YeuCau) -> None:
    if yc.pv.kieu != "nap_that":
        raise LoiCua("FLS-BAD-REQUEST", f"lo tep goc ⛔ theo lan nap — bo `run_id` ({yc.pv.mo_ta()})")


def _dich_lo(e: Exception) -> LoiCua:
    if isinstance(e, lor.KhongCoLo):
        return LoiCua("FLS-LO-KHONG-CO", str(e))
    if isinstance(e, lor.TepTrung):
        return LoiCua("FLS-LO-TEP-TRUNG", f"tep cung noi dung da co trong lo (tep_id={e.tep_id}) — ⛔ nhan doi")
    return LoiCua("FLS-BAD-REQUEST", str(e))


def _nhan_tep(nhan, nd: bytes, ten: str, da_duyet: dict, ho: str | None = None) -> dict[str, Any]:
    """Kết cục nhận MỘT tệp. Hàm làn A nổ ⇒ `DO` CÓ TÊN (⛔ 500, ⛔ lộ thông báo — nó có thể mang một giá trị ô).
    ⭐ R1-01: `ho` = họ CHỦ chọn (chỉ truyền khi CÓ); `da_duyet` khoá `<họ>:<vân tay>`."""
    try:
        r = nhan(nd, ten, da_duyet) if ho is None else nhan(nd, ten, da_duyet, ho=ho)
    except Exception as e:                                                  # noqa: BLE001
        return {"ket": "DO", "ho": None, "hang_tieu_de": None, "van_tay_khuon": None, "ten_cot_goc": [],
                "luat": [f"NHAN-LOI: {type(e).__name__}"], "cot_khac": []}
    ra = {k: r.get(k) for k in _KHOA_NHAN}
    if ra["ket"] not in _kax.KET_NHAN:
        return {**ra, "ket": "DO", "luat": [f"NHAN-KET-LA: {ra['ket']!r}"]}
    return ra


_KHOA_A1 = ("dong_bo", "ngoai_ky", "va_cham", "tien_am", "ref_rong", "ft_ngay", "sigma_goc", "id_trung")      # 4A1 A1-06/07/14–17: số đếm + Σ, ⛔ giá trị


def _doi_chieu_thu(chuan_hoa, doi_chieu, nd: bytes, ban: dict, ky: str | None = None) -> dict[str, Any]:
    """Đối chiếu THỬ MỘT tệp với MỘT bản: `chuan_hoa` (đường chính) + `doi_chieu` (đường ĐỘC LẬP). XANH ⇔ CẢ HAI XANH;
    hàm nổ / kết lạ ⇒ ĐỎ CÓ TÊN (Đ5: ⛔ đo được ⇒ ĐỎ, ⛔ "không thấy lệch"). ⛔ trả `csv_ri` (nội dung tiền)."""
    try:
        csv_ri, dc = chuan_hoa(nd, ban) if ky is None else chuan_hoa(nd, ban, ky=ky)       # `ky` CHỈ để thay `{KY}` (H1000) + lọc ngoài kỳ
    except Exception as e:                                                  # noqa: BLE001
        return {"ket": "DO", "luat": [f"CHUAN-HOA-LOI: {type(e).__name__}"], "so_dong_goc": None, "so_dong_ri": None,
                "so_dong_rong": None, "sigma": None, "canh_bao": []}
    luat = [str(x) for x in (dc.get("luat") or [])]
    ket = dc.get("ket")
    if ket not in ("XANH", "DO"):
        ket, luat = "DO", luat + [f"DOI-CHIEU-KET-LA: {ket!r}"]
    try:
        dc2 = doi_chieu(nd, ban, csv_ri) if ky is None else doi_chieu(nd, ban, csv_ri, ky=ky)
        if dc2.get("ket") != "XANH":
            ket = "DO"
            luat += [str(x) for x in (dc2.get("luat") or [])] or [f"DOI-CHIEU-DOC-LAP: {dc2.get('ket')!r}"]
    except Exception as e:                                                  # noqa: BLE001
        ket, luat = "DO", luat + [f"DOI-CHIEU-DOC-LAP-LOI: {type(e).__name__}"]
    # ⭐ R1-01: `canh_bao` (W-SO-MO-HO — ô số mơ hồ `1.234` bị coi là NGHÌN) KHÔNG đỏ nhưng người duyệt PHẢI thấy trước khi chạy.
    return {"ket": ket, "luat": list(dict.fromkeys(luat)), "so_dong_goc": dc.get("so_dong_goc"),
            "so_dong_ri": dc.get("so_dong_ri"), "so_dong_rong": dc.get("so_dong_rong"), "sigma": dc.get("sigma"),
            "canh_bao": [dict(x) for x in (dc.get("canh_bao") or []) if isinstance(x, dict)],
            **{k: dc.get(k) for k in _KHOA_A1 if k in dc}}


def _gop_canh_bao(ds: list[list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Gộp cảnh báo của NHIỀU tệp cùng khuôn: cùng `(ma, cot)` ⇒ cộng `so_o`. Thứ tự tất định."""
    gop: dict[tuple[Any, Any], int] = {}
    for d in ds:
        for x in d:
            k = (x.get("ma"), x.get("cot"))
            gop[k] = gop.get(k, 0) + int(x.get("so_o") or 0)
    return [{"ma": m, "cot": c, "so_o": n} for (m, c), n in sorted(gop.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1])))]


def ds_lo(yc: YeuCau):
    """`GET /lo` ⇒ `{lo:[{lo_id, ky, actor, luc, so_tep, trang_thai}], gioi_han}` mới → cũ."""
    _khong_run_id(yc)
    return {"lo": lor.ds_lo(yc.conn), "gioi_han": lor.GIOI_HAN_DS}, "flash"


def tao_lo(yc: YeuCau):
    """`POST /lo {ky}` ⇒ 201 `{lo_id, ky}`."""
    _khong_run_id(yc)
    ky = _chu(yc.than, "ky")
    try:
        return {"lo_id": lor.tao_lo(yc.conn, ky, actor=yc.actor), "ky": ky}, "flash"
    except lor.LoLa as e:
        raise _dich_lo(e) from e


def tai_tep(yc: YeuCau):
    """`POST /lo/{lo_id}/tep {ten, noi_dung_b64}` ⇒ 201 `{tep_id, sha256, kich_thuoc, ten}` (trần thân 8 MiB — ở bảng tuyến)."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    ten = _chu(yc.than, "ten")
    b64 = yc.than.get("noi_dung_b64")
    if not isinstance(b64, str) or not b64:
        raise LoiCua("FLS-BAD-REQUEST", "thieu `noi_dung_b64` (chuoi base64 khong rong)")
    try:
        nd = _b64.b64decode(b64, validate=True)
    except (_binascii.Error, ValueError):
        raise LoiCua("FLS-BAD-REQUEST", "`noi_dung_b64` ⛔ phai base64 hop le") from None
    try:
        r = lor.them_tep_ct(yc.conn, lo_id, "goc", ten, nd, actor=yc.actor, ho_goi_y=yc.than.get("ho_goi_y"))      # WO-431: họ CHỦ chọn (⛔ `fps`)
    except (lor.LoLa, lor.KhongCoLo, lor.TepTrung) as e:
        raise _dich_lo(e) from e
    return {k: r[k] for k in ("tep_id", "sha256", "kich_thuoc", "ten")}, "flash"


def doi_ho(yc: YeuCau):
    """`POST /lo/{lo_id}/tep/{tep_id}/ho {ho_goi_y}` ⇒ 200 `{tep_id, ho_goi_y}` — ghi sự kiện `DOI_HO` (⛔ đổi trạng thái lô). `ho_goi_y: null` = để máy đoán;
    thiếu khoá ⇒ 400 (⛔ coi vắng là null — đổi họ là hành vi CÓ CHỦ Ý)."""
    _khong_run_id(yc)
    lo_id, tep_id = _id(yc, "lo_id"), _id(yc, "tep_id")
    if "ho_goi_y" not in yc.than:
        raise LoiCua("FLS-BAD-REQUEST", "thieu `ho_goi_y` (ten ho hoac null = de may doan)")
    try:
        lor.doi_ho(yc.conn, lo_id, tep_id, yc.than["ho_goi_y"], actor=yc.actor)
    except (lor.LoLa, lor.KhongCoLo) as e:
        raise _dich_lo(e) from e
    return {"tep_id": tep_id, "ho_goi_y": yc.than["ho_goi_y"]}, "flash"


def _anh_xa_cua_lo(yc: YeuCau, tep: list[dict[str, Any]], tep_noi: dict[int, bytes], nhan_theo_tep: dict[int, dict], ky: str | None = None,
                   ho_chon: dict[int, str | None] | None = None):
    """Gom tệp theo (HỌ, VÂN TAY) khuôn ⇒ bản mới nhất + đối chiếu thử. Chỉ tệp KHUON_MOI / DA_DUYET có vân tay.
    ⭐ R1-01: họ của nhóm = họ chủ chọn · họ của bản đã duyệt · ⛔ có ⇒ chỉ vân tay (bản mới nhất qua mọi họ)."""
    ho_chon = ho_chon or {}
    nhom: dict[str, list[dict[str, Any]]] = {}
    for t in tep:
        n = nhan_theo_tep.get(t["tep_id"])
        if n and n["ket"] in ("KHUON_MOI", "DA_DUYET") and n["van_tay_khuon"]:
            ho = ho_chon.get(t["tep_id"]) or (n.get("ho") if n["ket"] == "DA_DUYET" else None)
            nhom.setdefault(_kax.khoa_ban(ho, n["van_tay_khuon"]) if ho else n["van_tay_khuon"], []).append(t)
    ban = lor.ban_moi_nhat(yc.conn, list(nhom)) if nhom else {}
    ch = _ham_nap_csv("chuan_hoa") if ban else None
    dc = _ham_nap_csv("doi_chieu") if ban else None
    ra = []
    for vt, ts in nhom.items():
        b = ban.get(vt)
        doi = None
        if b is not None:
            theo = [(t["ten"], _doi_chieu_thu(ch, dc, tep_noi[t["tep_id"]], b["ban"], ky)) for t in ts]
            doi = dict(theo[0][1])
            doi["ket"] = "XANH" if all(x[1]["ket"] == "XANH" for x in theo) else "DO"
            doi["luat"] = list(dict.fromkeys(l for x in theo for l in x[1]["luat"]))
            doi["canh_bao"] = _gop_canh_bao([x[1]["canh_bao"] for x in theo])
            doi["theo_tep"] = [{"ten": n, "ket": x["ket"]} for n, x in theo]
        ra.append({"van_tay": vt[-64:], "ho": None if b is None else _kax.ho_cua_ban(b["ban"]), "ket_nhan": nhan_theo_tep[ts[0]["tep_id"]]["ket"], "ten_tep": [t["ten"] for t in ts],
                   "ten_cot_goc": nhan_theo_tep[ts[0]["tep_id"]]["ten_cot_goc"],
                   "ban": None if b is None else b["ban"], "phien_ban": None if b is None else b["phien_ban"],
                   "trang_thai": None if b is None else b["ban"].get("trang_thai"), "doi_chieu": doi})
    return ra


def mot_lo(yc: YeuCau):
    """`GET /lo/{lo_id}[?nhe=1]` ⇒ lô + `tep[…nhan]` + `su_kien` + `ban_de_xuat` + `anh_xa[…doi_chieu]`. `?nhe=1` ⛔ chạy hàm làn A."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    try:
        d = lor.doc_lo(yc.conn, lo_id)
    except lor.KhongCoLo as e:
        raise _dich_lo(e) from e
    d["qua_han"], d["tuoi_phut"] = _het_han(d)
    d["han_phut"] = HAN_JOB_PHUT
    if _co(yc.q, yc.than, "nhe"):
        d["anh_xa"] = []
        return d, "flash"
    goc = lor.tep_goc_cua_lo(yc.conn, lo_id)
    tep_noi = {g["tep_id"]: g["noi_dung"] for g in goc}
    nhan = _ham_nap_csv("nhan") if goc else None
    da_duyet = lor.ban_da_duyet(yc.conn) if goc else {}
    ho_chon = lor.ho_goi_y_cua_lo(yc.conn, lo_id) if goc else {}
    nhan_theo: dict[int, dict] = {g["tep_id"]: _nhan_tep(nhan, g["noi_dung"], g["ten"], da_duyet, ho_chon.get(g["tep_id"])) for g in goc}
    for t in d["tep"]:
        if t["tep_id"] in nhan_theo:
            t["nhan"] = nhan_theo[t["tep_id"]]
    d["anh_xa"] = _anh_xa_cua_lo(yc, d["tep"], tep_noi, nhan_theo, d.get("ky"), ho_chon)
    return d, "flash"


def _goi_job(yc: YeuCau, lo_id: int, buoc: str, *, actor: str) -> str | None:
    """Ghi sự kiện CHỜ rồi gọi Job. Job nổ ⇒ ghi `LOI` (buoc · luat) + 502 CÓ TÊN (⛔ lộ thông báo)."""
    loai = "CHO_DE_XUAT" if buoc == "de_xuat" else "CHO_CHAY"
    lor.them_su_kien(yc.conn, lo_id, loai, {"buoc": buoc}, actor=actor)
    try:
        r = yc.goi_job(lo_id, buoc)
    except Exception as e:                                                  # noqa: BLE001
        if type(e).__name__ == "ChuaCauHinhJob":      # R1-02: theo TÊN lớp (`fls.api` ⛔ import `fls.agent`); `str(e)` chỉ mang TÊN biến (D)
            lor.them_su_kien(yc.conn, lo_id, "LOI", {"buoc": buoc, "luat": "FLS-JOB-CHUA-CAU-HINH"}, actor=actor)
            raise LoiCua("FLS-JOB-CHUA-CAU-HINH", str(e)[:300]) from None
        lor.them_su_kien(yc.conn, lo_id, "LOI", {"buoc": buoc, "luat": "FLS-JOB-LOI", "loai_loi": type(e).__name__},
                         actor=actor)
        raise LoiCua("FLS-JOB-LOI", f"goi Job `{buoc}` cho lo {lo_id} no ({type(e).__name__}) — da ghi su kien LOI") from None
    return _ma_job_ngan(r)


def de_xuat(yc: YeuCau):
    """`POST /lo/{lo_id}/de-xuat` ⇒ 202 `{buoc, ma_job}` — gọi Job `de_xuat` cho các tệp KHUON_MOI."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    try:
        goc = lor.tep_goc_cua_lo(yc.conn, lo_id)
        d = lor.doc_lo(yc.conn, lo_id)
    except lor.KhongCoLo as e:
        raise _dich_lo(e) from e
    da_duyet = lor.ban_da_duyet(yc.conn)
    nhan = _ham_nap_csv("nhan")
    ho_chon = lor.ho_goi_y_cua_lo(yc.conn, lo_id)
    moi = [g["ten"] for g in goc if _nhan_tep(nhan, g["noi_dung"], g["ten"], da_duyet, ho_chon.get(g["tep_id"]))["ket"] == "KHUON_MOI"]
    if not moi:
        raise LoiCua("FLS-LO-KHONG-CAN-DE-XUAT", f"lo {lo_id} ({len(goc)} tep goc) ⛔ co tep nao la KHUON_MOI")
    if yc.goi_job is None:
        raise LoiCua("FLS-JOB-CHUA-CAU-HINH", "cua ⛔ duoc cap ham goi Job `de_xuat` (`goi_job`)")
    _ghi_neu_het_han(yc, d, actor=yc.actor)          # R1-04: Job chết cứng ⇒ LOI QUA_HAN rồi cho kích lại
    return {"buoc": "de_xuat", "ma_job": _goi_job(yc, lo_id, "de_xuat", actor=yc.actor), "tep_moi": moi}, "flash"


def duyet_anh_xa(yc: YeuCau):
    """`POST /lo/{lo_id}/anh-xa/{van_tay}/duyet {ban}` ⇒ 201 `{van_tay, phien_ban, trang_thai}`; đối chiếu thử ĐỎ ⇒ 409 + luật."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    vt = yc.tham["van_tay"]
    if not _re.fullmatch(r"[0-9a-f]{64}", vt):
        raise LoiCua("FLS-BAD-REQUEST", "van_tay phai sha256 hex thuong 64 ky tu")
    ban = yc.than.get("ban")
    if not isinstance(ban, dict):
        raise LoiCua("FLS-BAD-REQUEST", "thieu `ban` (doi tuong JSON ban anh xa K1)")
    ban = {**ban, "trang_thai": "DA_DUYET"}
    loi = lor.kiem_ban(ban)
    if loi:
        raise LoiCua("FLS-BAD-REQUEST", "ban anh xa ⛔ hop le: " + "; ".join(loi))
    if ban["van_tay_khuon"] != vt:
        raise LoiCua("FLS-BAD-REQUEST", "`ban.van_tay_khuon` ⛔ khop van_tay tren duong")
    try:
        goc = lor.tep_goc_cua_lo(yc.conn, lo_id)
    except lor.KhongCoLo as e:
        raise _dich_lo(e) from e
    nhan = _ham_nap_csv("nhan")
    ch, dc = _ham_nap_csv("chuan_hoa"), _ham_nap_csv("doi_chieu")
    cua_khuon = [g for g in goc if _nhan_tep(nhan, g["noi_dung"], g["ten"], {})["van_tay_khuon"] == vt]
    if not cua_khuon:
        raise LoiCua("FLS-LO-KHUON-LA", f"lo {lo_id} ⛔ co tep nao mang khuon {vt[:12]}…")
    ho_ban = _kax.ho_cua_ban(ban)
    ho_chon = lor.ho_goi_y_cua_lo(yc.conn, lo_id)
    # ⭐ R1-01: bản khoá (họ, vân tay) ⇒ ⛔ đối chiếu thử tệp mà họ BỊ MÂU THUẪN: chủ chọn họ KHÁC, hoặc ⛔ chọn mà tên tệp (bank/cash) phân xử ra họ KHÁC.
    #   Tệp ⛔ chọn họ + tên ⛔ phân xử ⇒ vẫn đối chiếu (nghiêm hơn, ⛔ lọt) — `nhan` sau đó ⛔ áp bản cho tệp ấy (họ chưa xác định ⇒ R-HO-02).
    def _mau_thuan(g) -> bool:
        chon = ho_chon.get(g["tep_id"])
        if chon:
            return _kax.ho_cua_ban({"ho": chon}) != ho_ban
        ten_ho = _kax.ho_theo_ten_tep(g["ten"])
        return ten_ho is not None and ho_ban in ("bank", "cash") and ten_ho != ho_ban
    cua_khuon = [g for g in cua_khuon if not _mau_thuan(g)]
    if not cua_khuon:
        raise LoiCua("FLS-LO-KHUON-LA", f"lo {lo_id} ⛔ co tep nao (ho {ho_ban}) mang khuon {vt[:12]}… — chon HO o tep roi duyet lai")
    ky_lo = lor.doc_lo(yc.conn, lo_id)["ky"]                                # `{KY}` (H1000) + ngoài kỳ — lô có thật (vừa đọc `goc`)
    do: list[str] = []
    luat: list[str] = []
    canh_bao: list[list[dict[str, Any]]] = []
    for g in cua_khuon:
        r = _doi_chieu_thu(ch, dc, g["noi_dung"], ban, ky_lo)
        canh_bao.append(r["canh_bao"])
        if r["ket"] != "XANH":
            do.append(g["ten"])
            luat += r["luat"]
    if do:
        luat = list(dict.fromkeys(luat))
        raise LoiCua("FLS-LO-ANH-XA-DO", f"doi chieu thu DO o {len(do)}/{len(cua_khuon)} tep ({', '.join(do)}): "
                     + (", ".join(luat) or "⛔ co luat"), luat=luat)
    try:
        pb = lor.luu_ban_anh_xa(yc.conn, ban, actor=yc.actor)
        lor.them_su_kien(yc.conn, lo_id, "DUYET", {"van_tay": vt, "phien_ban": pb}, actor=yc.actor)
    except (lor.LoLa, lor.KhongCoLo) as e:
        raise _dich_lo(e) from e
    return {"van_tay": vt, "phien_ban": pb, "trang_thai": "DA_DUYET", "canh_bao": _gop_canh_bao(canh_bao)}, "flash"


def tu_choi_anh_xa(yc: YeuCau):
    """`POST /lo/{lo_id}/anh-xa/{van_tay}/tu-choi {}` ⇒ 200 `{van_tay, phien_ban, trang_thai: TU_CHOI}` — WO-431: bản ĐÃ DUYỆT hoặc ĐỀ XUẤT sai ⇒ thu hồi
    (bản MỚI `TU_CHOI`, chỉ-thêm); tệp cùng khuôn sau đó nhận `KHUON_MOI`. Khuôn ⛔ thuộc tệp nào của lô ⇒ 404 `FLS-LO-KHUON-LA`; chưa có bản ⇒ 404
    `FLS-LO-CHUA-CO-BAN`; đã `TU_CHOI` ⇒ 409 `FLS-LO-DA-TU-CHOI`. Người từ chối = THẺ."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    vt = yc.tham["van_tay"]
    if not _re.fullmatch(r"[0-9a-f]{64}", vt):
        raise LoiCua("FLS-BAD-REQUEST", "van_tay phai sha256 hex thuong 64 ky tu")
    try:
        goc = lor.tep_goc_cua_lo(yc.conn, lo_id)
    except lor.KhongCoLo as e:
        raise _dich_lo(e) from e
    nhan = _ham_nap_csv("nhan")
    if not [g for g in goc if _nhan_tep(nhan, g["noi_dung"], g["ten"], {})["van_tay_khuon"] == vt]:
        raise LoiCua("FLS-LO-KHUON-LA", f"lo {lo_id} ⛔ co tep nao mang khuon {vt[:12]}…")
    ho = yc.than.get("ho")
    if ho is not None and not isinstance(ho, str):
        raise LoiCua("FLS-BAD-REQUEST", "`ho` phai la chuoi (ten ho) hoac vang")
    try:
        pb = lor.tu_choi_ban(yc.conn, vt, actor=yc.actor, ho=ho)          # ⛔ sự kiện lô: `SU_KIEN_LO` ⛔ có "từ chối" — vết = phiên bản mới ở kho config (actor = thẻ)
    except lor.KhongCoBan as e:
        raise LoiCua("FLS-LO-CHUA-CO-BAN", str(e)) from e
    except lor.DaTuChoi as e:
        raise LoiCua("FLS-LO-DA-TU-CHOI", str(e)) from e
    except (lor.LoLa, lor.KhongCoLo) as e:
        raise _dich_lo(e) from e
    return {"van_tay": vt, "phien_ban": pb, "trang_thai": "TU_CHOI"}, "flash"


def giao_dich(yc: YeuCau):
    """`GET /lo/{lo_id}/giao-dich` ⇒ lưới Giao dịch (A1-13): MỌI dòng RI của lô, 11 cột cố định, chỉ đọc (`luoi_giao_dich.dung_luoi`).
    Nguồn = chuẩn hoá lại tệp gốc bằng bản ĐÃ DUYỆT (tất định ⇒ y hệt RI Job ghi) + tệp RI sẵn; ⛔ ghi gì. Tệp ⛔ nhận được ⇒ `tep_do` (tên tệp)."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    try:
        d = lor.doc_lo(yc.conn, lo_id)
        goc = lor.tep_goc_cua_lo(yc.conn, lo_id)
    except lor.KhongCoLo as e:
        raise _dich_lo(e) from e
    nhan = _ham_nap_csv("nhan") if goc else None
    da_duyet = lor.ban_da_duyet(yc.conn) if goc else {}
    ch = _ham_nap_csv("chuan_hoa") if goc else None
    ri: list[dict[str, Any]] = []
    do: list[str] = []
    ho_chon = lor.ho_goi_y_cua_lo(yc.conn, lo_id) if goc else {}
    for g in goc:
        n = _nhan_tep(nhan, g["noi_dung"], g["ten"], da_duyet, ho_chon.get(g["tep_id"]))
        ban_g = da_duyet.get(_kax.khoa_ban(_kax.ho_cua_ban({"ho": n.get("ho")}), n["van_tay_khuon"] or "")) if n["ket"] == "DA_DUYET" else None
        if n["ket"] == "RI_KHOP":
            ri.append({"ten": g["ten"], "csv_ri": g["noi_dung"].decode("utf-8-sig", errors="replace"), "dong_goc": None})
        elif n["ket"] == "DA_DUYET" and ban_g:
            try:
                csv_ri, dc = ch(g["noi_dung"], ban_g, ky=d["ky"])
            except Exception:                                               # noqa: BLE001 — có TÊN tệp, ⛔ thông báo (có thể mang giá trị ô)
                do.append(g["ten"])
                continue
            if csv_ri and (dc or {}).get("ket") == "XANH":
                ri.append({"ten": g["ten"], "csv_ri": csv_ri, "dong_goc": (dc or {}).get("dong_goc_ri")})
            else:
                do.append(g["ten"])
        else:
            do.append(g["ten"])
    r = _ham_nap_csv("luoi")(ri)
    r["tep_do"] = list(dict.fromkeys(list(r.get("tep_do") or []) + do))
    r.update({"lo_id": lo_id, "ky": d["ky"], "so_tep_goc": len(goc)})
    return r, "flash"


def chay_lo(yc: YeuCau):
    """`POST /lo/{lo_id}/chay` ⇒ 202 `{buoc, ma_job}`; còn tệp KHUON_MOI/DO ⇒ 409; lô rỗng ⇒ 409; đang chạy ⇒ 409."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    try:
        d = lor.doc_lo(yc.conn, lo_id)
        goc = lor.tep_goc_cua_lo(yc.conn, lo_id)
    except lor.KhongCoLo as e:
        raise _dich_lo(e) from e
    if not goc:
        raise LoiCua("FLS-LO-RONG", f"lo {lo_id} chua co tep goc nao — ⛔ co gi de chay")
    _ghi_neu_het_han(yc, d, actor=yc.actor)          # R1-04 (CHỈ ghi khi quá hạn); sau đó trạng thái = LOI ⇒ ⛔ chặn DANG-CHAY
    if d["trang_thai"] in ("CHO_CHAY", "CHAY"):
        raise LoiCua("FLS-LO-DANG-CHAY", f"lo {lo_id} dang o trang thai {d['trang_thai']} — cho XONG/LOI roi chay lai")
    nhan = _ham_nap_csv("nhan")
    da_duyet = lor.ban_da_duyet(yc.conn)
    ho_chon = lor.ho_goi_y_cua_lo(yc.conn, lo_id)
    chua = [(g["ten"], n["ket"]) for g in goc
            for n in (_nhan_tep(nhan, g["noi_dung"], g["ten"], da_duyet, ho_chon.get(g["tep_id"])),) if n["ket"] in _KET_CAN_ANH_XA]
    if chua:
        raise LoiCua("FLS-LO-CON-KHUON-MOI", f"con {len(chua)}/{len(goc)} tep chua duoc nhan: "
                     + ", ".join(f"{t} ({k})" for t, k in chua))
    if yc.goi_job is None:
        raise LoiCua("FLS-JOB-CHUA-CAU-HINH", "cua ⛔ duoc cap ham goi Job `chay` (`goi_job`)")
    return {"buoc": "chay", "ma_job": _goi_job(yc, lo_id, "chay", actor=yc.actor)}, "flash"


def tai_tep_ve(yc: YeuCau):
    """`GET /lo/{lo_id}/tep/{tep_id}` ⇒ `TepTai` (byte NGUYÊN, `text/csv` · `text/markdown`, `Content-Disposition`)."""
    _khong_run_id(yc)
    lo_id, tep_id = _id(yc, "lo_id"), _id(yc, "tep_id")
    try:
        t = lor.doc_tep(yc.conn, tep_id, lo_id=lo_id)
    except lor.KhongCoLo as e:
        raise _dich_lo(e) from e
    duoi = t["ten"].rsplit(".", 1)[-1].lower() if "." in t["ten"] else ""
    kieu = {"csv": "text/csv; charset=utf-8", "md": "text/markdown; charset=utf-8"}.get(duoi, "application/octet-stream")
    return TepTai(kieu, t["ten"], t["noi_dung"]), "flash"


def dau_tai_ve(ten: str) -> str:
    """`Content-Disposition` AN TOÀN cho tên tệp: bản ASCII (mọi ký tự ngoài `[A-Za-z0-9._-]` ⇒ `_`) + `filename*` UTF-8.
    ⛔ chèn header qua tên (`\\r\\n`) — repo đã chặn ký tự điều khiển; đây là lớp thứ hai."""
    an = _re.sub(r"[^A-Za-z0-9._-]", "_", ten) or "tep"
    return f"attachment; filename=\"{an}\"; filename*=UTF-8''{_urlparse.quote(ten, safe='')}"


HAM.update({"ds_lo": ds_lo, "tao_lo": tao_lo, "tai_tep": tai_tep, "mot_lo": mot_lo, "de_xuat": de_xuat,
            "duyet_anh_xa": duyet_anh_xa, "chay_lo": chay_lo, "tai_tep_ve": tai_tep_ve,
            "doi_ho": doi_ho, "tu_choi_anh_xa": tu_choi_anh_xa, "giao_dich": giao_dich})


# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ⭐⭐ `WO-449` 4A3 — AGENT 3: duyệt rule (A3-06) + duyệt đề xuất Nhận/Sửa/Bỏ (A3-05). Router mỏng: luật ở `fls.repo.luat_repo`.
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
import csv as _csv
import io as _io

from fls.agent import hop_dong_4a as _h4a

_MA_LUAT = _re.compile(r"[A-Za-z0-9._-]{1,64}")
KICH_THUOC_TRANG_MAC_DINH = 100
KICH_THUOC_TRANG_TOI_DA = 200
QUYET_TOI_DA_MOT_LAN = 400                 # thân tuyến mặc định 64 KiB — 400 ô × ~150 byte còn dư
_LOC_DE_XUAT = ("co_de_xuat", "trong", "tat_ca")
_NGUON_DE_XUAT = ("RULE", "MODEL", "TRONG")
# Hàng tiêu đề CSV L1 = CHỮ CÁI canon (hợp đồng `hop_dong_4a` 02/12): A Ngày chứng từ · C Diễn giải · D Đơn vị tiền tệ · E PS Nợ · F PS Có.
# Bài `test_chu_cai_cot_l1_khop_canon_spec` (tests/agent/test_a3_luat.py) ghim các chữ cái vào TÊN cột canon.
_COT_NGU_CANH = {"ngay": "A", "dien_giai": "C", "tien_te": "D", "no": "E", "co": "F"}


def _loai_dieu_kien(r: dict[str, Any]) -> list[dict[str, Any]]:
    """Mỗi điều kiện: tên đặc trưng · giá trị · `ma_hoa` (giá trị là mã băm `h:<10 hex>` — màn hiện `h:…`, ⛔ giải mã được)."""
    return [{"dac_trung": x["dac_trung"], "gia_tri": x["gia_tri"], "ma_hoa": str(x["gia_tri"]).startswith("h:")}
            for x in r["dieu_kien"]]


def _luat_ra(r: dict[str, Any]) -> dict[str, Any]:
    luc = r.get("luc")
    return {"ma": r["ma"], "phien_ban": r["phien_ban"], "khoi": r["khoi"], "nhan": r["nhan"],
            "dieu_kien": _loai_dieu_kien(r), "ho_tro_hoc": r["ho_tro_hoc"], "khop_hoc": r["khop_hoc"],
            "ho_tro_giu": r["ho_tro_giu"], "khop_giu": r["khop_giu"], "ho_tro_them": r["ho_tro_them"],
            "khop_them": r["khop_them"], "ket": r["ket"], "trang_thai": r["trang_thai"], "nguon": r["nguon"],
            "nguoi_duyet": r.get("nguoi_duyet"), "luc": luc.isoformat() if hasattr(luc, "isoformat") else luc,
            "ly_do_ha": r.get("ly_do_ha"), "phu": r.get("phu") or {}, "du_dieu_kien": lur.du_dieu_kien(r)}


def ds_luat(yc: YeuCau):
    """`GET /luat[?khoi=&trang_thai=]` ⇒ `{luat:[…], nguong:{hoc, giu}, dem:{tong, du_dieu_kien, theo_trang_thai}}` xếp theo `ma`."""
    _khong_run_id(yc)
    try:
        ds = lur.doc_luat(yc.conn, khoi=yc.q.get("khoi") or None, trang_thai=yc.q.get("trang_thai") or None)
    except lur.LuatLa as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e
    ra = [_luat_ra(r) for r in ds]
    tt: dict[str, int] = {}
    for r in ra:
        tt[r["trang_thai"]] = tt.get(r["trang_thai"], 0) + 1
    # `nguong` = hằng HỢP ĐỒNG (⛔ web gõ số: 4A3-R1-03) — đúng hai số mà `luat_repo.du_dieu_kien` dùng để khoá nút Duyệt
    return {"luat": ra, "nguong": {"hoc": _h4a.NGUONG_HO_TRO_HOC, "giu": _h4a.NGUONG_HO_TRO_GIU},
            "dem": {"tong": len(ra), "du_dieu_kien": sum(1 for r in ra if r["du_dieu_kien"]), "theo_trang_thai": tt}}, "flash"


def _ma_luat(yc: YeuCau) -> str:
    ma = yc.tham.get("ma", "")
    if not _MA_LUAT.fullmatch(ma):
        raise LoiCua("FLS-BAD-REQUEST", "ma rule chi gom chu, so, `.`, `_`, `-` (toi da 64 ky tu)")
    return ma


def _dich_luat(e: Exception) -> LoiCua:
    if isinstance(e, lur.KhongCoLuat):
        return LoiCua("FLS-LUAT-KHONG-CO", str(e))
    if isinstance(e, lur.KhongDuDieuKien):
        return LoiCua("FLS-LUAT-CHUA-DU-DIEU-KIEN", str(e))
    msg = str(e)
    if "đã DA_DUYET" in msg or "đã TU_CHOI" in msg:
        return LoiCua("FLS-LUAT-TRANG-THAI", msg)
    return LoiCua("FLS-BAD-REQUEST", msg)


def _doi_trang_thai_luat(yc: YeuCau, lam) -> dict[str, Any]:
    """`lam(ma)` do handler dựng — `actor=yc.actor` nằm Ở handler (cổng AST `test_Q1_1_…` canh từng handler ghi)."""
    _khong_run_id(yc)
    ma = _ma_luat(yc)
    try:
        lam(ma)
        r = next(x for x in lur.doc_luat(yc.conn) if x["ma"] == ma)
    except (lur.LuatLa, lur.KhongCoLuat) as e:
        raise _dich_luat(e) from e
    return {"ma": ma, "trang_thai": r["trang_thai"], "phien_ban": r["phien_ban"], "nguoi_duyet": r.get("nguoi_duyet")}


def duyet_luat(yc: YeuCau):
    """`POST /luat/{ma}/duyet` ⇒ 201 `{ma, trang_thai, phien_ban, nguoi_duyet}`; chưa đủ điều kiện ⇒ 409 (⛔ ghi)."""
    return _doi_trang_thai_luat(yc, lambda ma: lur.duyet(yc.conn, ma, actor=yc.actor)), "flash"


def tu_choi_luat(yc: YeuCau):
    """`POST /luat/{ma}/tu-choi` ⇒ 201 (từ `DA_DUYET` = THU HỒI); đã `TU_CHOI` ⇒ 409."""
    return _doi_trang_thai_luat(yc, lambda ma: lur.tu_choi(yc.conn, ma, actor=yc.actor)), "flash"


# ── đề xuất của lô ──
def _tep_ra_moi_nhat(d: dict[str, Any], mau: str) -> dict[str, Any] | None:
    ds = [t for t in d["tep"] if t["vai"] == "ra" and _re.fullmatch(mau, t["ten"])]
    return max(ds, key=lambda t: t["tep_id"]) if ds else None


def _doc_csv(nd: bytes) -> tuple[list[str], list[dict[str, str]]]:
    r = _csv.DictReader(_io.StringIO(nd.decode("utf-8-sig")))
    return list(r.fieldnames or []), list(r)


def _de_xuat_cua_lo(yc: YeuCau, lo_id: int):
    """`(lô, [hàng DE_XUAT], {khoa_ghep: ngữ cảnh} | None, tên tệp)`; lỗi có tên: 404 · `CHUA-CO-DE-XUAT` · `TEP-HONG`."""
    try:
        d = lor.doc_lo(yc.conn, lo_id)
    except lor.KhongCoLo as e:
        raise _dich_lo(e) from e
    t = _tep_ra_moi_nhat(d, r"DE_XUAT_[0-9-]+\.csv")
    if t is None:
        raise LoiCua("FLS-DX-CHUA-CO-DE-XUAT", f"lo {lo_id} ⛔ co tep DE_XUAT_*.csv nao (vai `ra`)")
    cot, hang = _doc_csv(lor.doc_tep(yc.conn, t["tep_id"], lo_id=lo_id)["noi_dung"])
    if tuple(cot) != tuple(_h4a.COT_DE_XUAT):
        raise LoiCua("FLS-DX-TEP-HONG", f"tep {t['ten']}: cot {cot} ≠ hop dong {list(_h4a.COT_DE_XUAT)}")
    nc: dict[str, dict[str, Any]] | None = None
    l1 = _tep_ra_moi_nhat(d, r"L1_[0-9-]+\.csv")
    if l1 is not None:
        c1, h1 = _doc_csv(lor.doc_tep(yc.conn, l1["tep_id"], lo_id=lo_id)["noi_dung"])
        if "khoa_ghep" in c1:
            nc = {r["khoa_ghep"]: {k: r.get(v) for k, v in _COT_NGU_CANH.items()} for r in h1}
    return d, hang, nc, t["ten"]


def _so_nguyen_q(yc: YeuCau, ten: str, mac_dinh: int, toi_da: int | None = None) -> int:
    v = yc.q.get(ten)
    if v is None or v == "":
        return mac_dinh
    if not v.isdigit() or (toi_da is not None and int(v) > toi_da) or (ten == "kich_thuoc" and int(v) < 1):
        raise LoiCua("FLS-BAD-REQUEST", f"{ten} phai la so nguyen" + (f" ≤ {toi_da}" if toi_da else ""))
    return int(v)


def de_xuat_a3(yc: YeuCau):
    """`GET /lo/{lo_id}/de-xuat-a3` ⇒ `{lo_id, ky, tep, ngu_canh, dem, so_dong_loc, trang, kich_thuoc, dong:[…]}` (mặc định: ô CÓ đề xuất)."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    khoi, nguon = yc.q.get("khoi") or None, yc.q.get("nguon") or None
    loc = yc.q.get("loc") or "co_de_xuat"
    if khoi is not None and khoi not in lur.KHOI_QUYET:
        raise LoiCua("FLS-BAD-REQUEST", f"khoi phai thuoc {list(lur.KHOI_QUYET)}")
    if nguon is not None and nguon not in _NGUON_DE_XUAT:
        raise LoiCua("FLS-BAD-REQUEST", f"nguon phai thuoc {list(_NGUON_DE_XUAT)}")
    if loc not in _LOC_DE_XUAT:
        raise LoiCua("FLS-BAD-REQUEST", f"loc phai thuoc {list(_LOC_DE_XUAT)}")
    trang = _so_nguyen_q(yc, "trang", 0)
    kt = _so_nguyen_q(yc, "kich_thuoc", KICH_THUOC_TRANG_MAC_DINH, KICH_THUOC_TRANG_TOI_DA)
    d, hang, nc, ten = _de_xuat_cua_lo(yc, lo_id)
    quyet = lur.doc_quyet(yc.conn, d["ky"])
    theo_khoi: dict[str, int] = {}
    theo_nguon: dict[str, int] = {}
    for r in hang:
        theo_khoi[r["khoi"]] = theo_khoi.get(r["khoi"], 0) + 1
        n = r["nguon"].split(":", 1)[0]
        theo_nguon[n] = theo_nguon.get(n, 0) + 1
    dem = {"tong_o": len(hang), "co_de_xuat": sum(1 for r in hang if r["gia_tri"] != ""), "trong": sum(1 for r in hang if r["gia_tri"] == ""),
           "da_quyet": sum(1 for r in hang if (r["khoa_ghep"], r["khoi"]) in quyet), "ghi_final": sum(1 for r in hang if r["ghi_final"] == "1"),
           "theo_khoi": theo_khoi, "theo_nguon": theo_nguon}

    def giu(r: dict[str, str]) -> bool:
        if khoi is not None and r["khoi"] != khoi:
            return False
        if nguon is not None and r["nguon"].split(":", 1)[0] != nguon:
            return False
        if loc == "co_de_xuat" and r["gia_tri"] == "":
            return False
        if loc == "trong" and r["gia_tri"] != "":
            return False
        return not (_co(yc.q, yc.than, "chua_quyet") and (r["khoa_ghep"], r["khoi"]) in quyet)

    loc_ds = [r for r in hang if giu(r)]
    dong = []
    for r in loc_ds[trang * kt:(trang + 1) * kt]:
        q = quyet.get((r["khoa_ghep"], r["khoi"]))
        ctx = (nc or {}).get(r["khoa_ghep"]) or {}
        luc = q["luc"] if q else None
        dong.append({**{k: r[k] for k in _h4a.COT_DE_XUAT}, **{k: ctx.get(k) for k in _COT_NGU_CANH},
                     "quyet": None if q is None else {"quyet": q["quyet"], "gia_tri_cuoi": q["gia_tri_cuoi"], "actor": q["actor"],
                                                      "luc": luc.isoformat() if hasattr(luc, "isoformat") else luc}})
    return {"lo_id": lo_id, "ky": d["ky"], "tep": ten, "ngu_canh": nc is not None, "dem": dem, "so_dong_loc": len(loc_ds),
            "trang": trang, "kich_thuoc": kt, "dong": dong}, "flash"


def quyet_a3(yc: YeuCau):
    """`POST /lo/{lo_id}/quyet-a3 {quyet:[{khoa_ghep, khoi, quyet, gia_tri_cuoi?}]}` ⇒ 201 `{ghi}`. Nhận lấy giá trị của TỆP."""
    _khong_run_id(yc)
    lo_id = _id(yc, "lo_id")
    ds = yc.than.get("quyet")
    if not isinstance(ds, list) or not ds:
        raise LoiCua("FLS-BAD-REQUEST", "thieu `quyet` (danh sach o khong rong)")
    if len(ds) > QUYET_TOI_DA_MOT_LAN:
        raise LoiCua("FLS-BAD-REQUEST", f"qua {QUYET_TOI_DA_MOT_LAN} o mot lan ({len(ds)})")
    cho_phep = {"khoa_ghep", "khoi", "quyet", "gia_tri_cuoi"}
    for i, x in enumerate(ds):
        if not isinstance(x, dict) or set(x) - cho_phep:
            raise LoiCua("FLS-BAD-REQUEST", f"quyet[{i}] phai {{khoa_ghep, khoi, quyet, gia_tri_cuoi?}} — ⛔ khoa la")
    # kiểm HÌNH trước (400), rồi mới đối chiếu với tệp (409): Nhận ⛔ cần `gia_tri_cuoi` của người gọi ⇒ điền chỗ trống bằng chữ giữ chỗ
    th = [{**x, "gia_tri_cuoi": ("x" if x.get("quyet") == "NHAN" else x.get("gia_tri_cuoi"))} for x in ds]
    th = [{**x, "gia_tri_cuoi": None if x.get("quyet") == "BO" else x["gia_tri_cuoi"]} for x in th]
    loi = [m for i, x in enumerate(th) for m in lur._kiem_quyet(i, x)]
    khoa = [(x.get("khoa_ghep"), x.get("khoi")) for x in th]
    if loi or len(set(khoa)) != len(khoa):
        raise LoiCua("FLS-BAD-REQUEST", "quyet dinh ⛔ hop le: " + ("; ".join(loi) or "o trung trong mot lan gui"))
    d, hang, _nc, _ten = _de_xuat_cua_lo(yc, lo_id)
    chi_muc = {(r["khoa_ghep"], r["khoi"]): r for r in hang}
    ra = []
    for x in ds:
        r = chi_muc.get((x["khoa_ghep"], x["khoi"]))
        if r is None:
            raise LoiCua("FLS-DX-O-NGOAI-DE-XUAT", "co o khong nam trong tep DE_XUAT cua lo")
        if x["quyet"] == "NHAN" and r["gia_tri"] == "":
            raise LoiCua("FLS-DX-NHAN-O-TRONG", f"o ({r['khoi']}) dang TRONG — dung Sua")
        cuoi = r["gia_tri"] if x["quyet"] == "NHAN" else (x.get("gia_tri_cuoi") if x["quyet"] == "SUA" else None)
        ra.append({"khoa_ghep": r["khoa_ghep"], "khoi": r["khoi"], "quyet": x["quyet"], "gia_tri_cuoi": cuoi,
                   "de_xuat": r["gia_tri"], "nguon": r["nguon"], "ma_luat": r["ma_luat"]})
    try:
        return lur.ghi_quyet(yc.conn, d["ky"], ra, actor=yc.actor, lo_id=lo_id), "flash"
    except lur.LuatLa as e:
        raise LoiCua("FLS-BAD-REQUEST", str(e)) from e


HAM.update({"ds_luat": ds_luat, "duyet_luat": duyet_luat, "tu_choi_luat": tu_choi_luat, "de_xuat_a3": de_xuat_a3, "quyet_a3": quyet_a3})
