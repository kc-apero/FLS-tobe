"""Cac cau DOC cho cua `P4`. ⛔ Chi doc — khong ham nao o day ghi mot o nao.

★ **Moi ham nhan `PhamVi` lam doi so DAU, khong mac dinh.** Xem `pham_vi.py`:
1.204 dong dau test tung lan vao so that va 194 dong trong so do ngay trong
hang cho. Cho hong khong phai "loc sai" ma la "khong gi bat buoc phai loc".

⛔⛔ **Vi sao phep xep hang cho nam o DAY chu khong con o khung xem
`fls_queue_xep_tien`** (khung xem do dung 27/08, bo 27/08 — migration `0009`):

Khung xem SQL ⛔ khong nhan tham so. Nen no chi co hai duong, va **ca hai deu
sai**:

  ⓐ Khong loc gi (ban dung 27/08) → `hang` va `luy_ke_pct` duoc tinh **truoc**
    khi ai kip loc. Loc o dau ra ⛔ **khong sua duoc thu tu da xep sai**: 194
    dong dau test mang **1.285.475.949** tien bia se day % luy ke cua moi dong
    that lech di, ma ban thanh chung khong con trong danh sach ⇒ **con so sai
    ma khong con dau vet giai thich vi sao**. Day dung la loai sai im lang ca
    he nay dung ra de chan.
  ⓑ Nhet ban trang `NAP-yyyy-mm-dd-NGUON` vao trong khung xem → kho TEST khong
    duoc phep dung `run_id` hinh do (neu dung thi cong `kiem_kho` **mu**: mot
    lan test ghi lan vao so that se trong nhu lan nap that) ⇒ khung xem tra
    **rong** trong moi bai test ⇒ phep xep khong con bai nao do duoc.

⇒ Pham vi phai la **tham so**, nen phep xep phai nam trong mot **cau co tham
so**. Doi lai duoc mot thu khung xem ⛔ khong bao gio kiem duoc: bai
`test_dong_cua_run_LA_khong_lam_lech_luy_ke` — voi khung xem, bai do **khong
viet duoc**.

★ Luat `PARTITION BY curr` giu nguyen (`QĐ-ITL-58`): xep va luy ke **trong tung
tien te**. Gop hai tien te lai la con so trong hinh ma vo nghia — hang cho co
USD 4.492 dong vs VND 2.987, gop lai thi toan bo dong USD bi dim xuong duoi.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path
from typing import Any

from fls.adapters.mapping_master import TRUONG as TRUONG_MM
from fls.adapters.pm_join import canon_ref, dung_sai_ghep_tay
from fls.canon.tien_te import ma_tien_te
# ⭐ Luat suy vung PHAN BO. ⛔ Mot BAN DUY NHAT, va no o `fls/ledger/` — tang
# doc chi **goi** no. ⛔ Man hinh ⛔ KHONG duoc tu tinh lai: `suy_allocate` co
# hai bay ngu nghia cua Sheets *(o `Method` rong that ⇒ `VLOOKUP` cho **`0`**;
# `#N/A` la "khong tra duoc" chu ⛔ khong phai rong)* va mot ban thu hai bang
# JS se lech o dung hai cho ay.
from fls.canon.spec import CANON_COLS
from fls.ledger.allocate import suy_allocate
# ⭐ CG1 (`WO-101`): bảy khối vùng chỉnh tay — để cổng `FINAL` NÓI được nó đếm ô của mấy khối
# (Đ4). ⛔ Một danh sách thứ hai: đây là bản luật mà `tinh_final` chạy trên đó.
from fls.ledger.final_rule import BAY_KHOI
# ⚠ Chi lay HANG SO (`TRUONG_HOP_DONG`), ⛔ khong ham ghi nao — luat
# ranh gioi cua `import-linter`: tang doc ⛔ khong duoc goi tang ghi.
from fls.repo import ket_qua_chuoi as kqc    # ⭐ WO-387 — muc module: `soi_bang_tuyen` bam do thi goi tu day
from fls.repo.anh_pm import anh_pm_hieu_luc
from fls.repo.ghi_tay import TRUONG_HOP_DONG
from fls.repo.pham_vi import PhamVi

# `BA-07` §1: trang mac dinh 50, ⛔ toi da 500 — luoi ke toan can trang to hon
# cockpit, nhung mot cau khong gioi han la mot cau co the keo ca so ra.
TRANG_MAC_DINH = 50
TRANG_TOI_DA = 500

# 14 truong hop dong + danh tinh + lineage.
#
# ⛔⛔ **Ban truoc bo `canon` khoi danh sach voi ly do: *"36 cot jsonb × 500
# dong la mot cau tra ve **vai MB** ma man hinh khong dung"*. Con so ay
# ⛔ CHUA AI DO.** Do that 2026-09-03 tren 10.030 dong: `length(canon::text)`
# trung binh **393 byte**, lon nhat **1.970** ⇒ 500 dong ~ **192 KB**, ⛔ khong
# phai vai MB — **sai 10–20 lan**. Va ve *"man hinh khong dung"* thi owner tra
# loi thang ngay 03/09: *"bang So ITL can du cac truong thong tin"*.
#
# ⇒ `canon` **vao danh sach**, va man bung 27 vi tri chua co cot ra luoi
#   (`fls/api/cot_so.CANON_LEN_LUOI`). ⭐ Bai hoc lap lai lan thu ba trong du
#   an nay: mot con so uoc luong nam trong mot chu thich thi **⛔ khong ai do
#   lai**, va no cat mot tinh nang trong im lang.
_COT_SO = (
    "i.itl_id", "i.doc_date", "i.doc_no", "i.memo", "i.curr",
    "i.ps_no", "i.ps_co", "i.acct", "i.le", "i.le_payer",
    "i.hd", "i.pay_type", "i.cdt1", "i.svc_start", "i.svc_end",
    "i.work_status", "i.pm_hinh", "i.is_flash", "i.period_state",
    "i.run_id", "i.source_system", "i.source_sheet", "i.source_row",
    "i.canon",
)


# ⭐⭐ Nam truong `doc_so`/`doc_mot_dong` THEM vao ngoai `_COT_SO` — vung
# PHAN BO suy tu `cdt1` + `hd` + `Mapping Master` *(`QĐ-ITL-70`)*.
#
# ⛔⛔ **Vi sao khai ra thanh mot HANG SO chu ⛔ khong de no an trong ham.**
# Cong `fls/api/cot_so.kiem_bang_cot` doi chieu **hai chieu** giua bang cot cua
# luoi va tap truong cua tra. Neu tap ay phai go tay o cong thi cong dang canh
# mot tam ban do, ⛔ khong canh cua — dung lop hong cua `GAP-API-05`.
TRUONG_ALLOC: tuple[str, ...] = (
    "alloc_cfa1", "alloc_cfa2", "alloc_method", "alloc_can_phan_bo",
    "alloc_na")


def bang_mapping_master(conn) -> dict[str, dict[str, Any]]:
    """Ca danh muc `Mapping Master` thanh mot tra bang, khoa **ha chu**.

    ⛔⛔ **Vi sao doc ca bang chu ⛔ khong `LEFT JOIN` trong cau lay dong so.**
    Khoa `hd_code` la PK **phan biet hoa thuong**, con phep tra cua Sheets thi
    **⛔ khong** *(`VLOOKUP`)*. Nen mot ngay nao do danh muc co ca `NB` va `nb`
    thi mot phep `JOIN` tren `lower()` se **nhan doi dong so** — im lang, va
    `count` cua trang van "dung" vi no dem dong da nhan doi. ⇒ Doc thanh mot
    tra bang: 73 dong, mot cau, va **hai dong cung khoa thi NO ngay**.

    ⚠ NO chu ⛔ khong lay dong dau nhu `VLOOKUP`: lay dong dau la **may tu
    chon** giua hai cau tra loi *(`INV-I16`)*, va o cot phan bo thi hai cau tra
    loi ay ⛔ khong nhat thiet giong nhau.
    """
    with conn.cursor() as cur:
        cur.execute(f"SELECT {', '.join(TRUONG_MM)} FROM fls_mapping_master")
        dong = [dict(zip(TRUONG_MM, r)) for r in cur.fetchall()]
    bang: dict[str, dict[str, Any]] = {}
    for d in dong:
        k = str(d["hd_code"] or "").strip().lower()
        if k in bang:
            raise ValueError(
                f"⛔ `fls_mapping_master` co HAI dong cung ma {k!r} khi bo qua "
                f"hoa/thuong ({bang[k]['hd_code']!r} va {d['hd_code']!r}). "
                f"Phep tra cua Sheets ⛔ khong phan biet hoa thuong, nen may "
                f"⛔ khong biet dong nao la dong dung. Sua danh muc roi chay "
                f"lai `tools/nap_mapping_master.py --ghi`")
        bang[k] = d
    return bang


def _gan_alloc(dong: list[dict[str, Any]],
               mm: dict[str, dict[str, Any]]) -> None:
    """Gan **nam** truong `alloc_*` vao tung dong. Sua TAI CHO."""
    for d in dong:
        hd = d.get("hd")
        k = str(hd or "").strip().lower()
        v = suy_allocate(d.get("cdt1"), hd, mm.get(k))
        d["alloc_cfa1"] = v.cfa1
        d["alloc_cfa2"] = v.cfa2
        d["alloc_method"] = v.method
        d["alloc_can_phan_bo"] = v.can_phan_bo
        # ⛔ `#N/A` la mot CAU TRA LOI *("dong nay ⛔ khong tra duoc `hd`")*,
        # ⛔ khong phai mot loi. Man hinh phai hien dung `#N/A`, ⛔ khong chua
        # cho dep thanh rong — hai chuyen khac nhau (`INV-I16`).
        d["alloc_na"] = v.khong_tra_duoc


# ⭐ 27 vi tri canon di ra luoi. ⛔ Bang chu cai nay la BAN SAO cua
#   `fls/api/cot_so.CANON_LEN_LUOI` — tang kho ⛔ khong duoc import tang cua
#   *(`import-linter` luat 7 di nguoc lai, va mot vong import la mot vong)*.
#   ⇒ Co mot phep thu giu hai ban khong lech; hai ban ma ⛔ khong ai canh thi
#   mot ngay nao do luoi se **thieu mot cot ma trong nhu du**.
CANON_RA_LUOI: tuple[str, ...] = (
    "H", "I", "J", "K", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V",
    "W", "X", "Y", "AB", "AC", "AD", "AE", "AF", "AH", "AI", "AJ", "AK", "AL",
)
_VI_TRI = {c.letter: c.pos for c in CANON_COLS}


def _gan_canon(dong: list[dict[str, Any]]) -> None:
    """Bung mang `canon` thanh `canon_<chu cai>` roi **bo mang goc**.

    ⭐ Bung o tang kho chu ⛔ khong de man tu cat: cong `kiem_bang_cot` doi
    **moi truong cua tra** phai co mot cot khai san — mot **mang** thi cong ay
    ⛔ khong soi duoc, va 27 cot se di ra man **ngoai tam kiem**.

    ⛔ Bo mang goc di vi neu giu ca hai thi moi dong chay **hai ban** cung mot
    du lieu — dung cai lang phi ma phep do 393 byte/dong vua can nhac.
    """
    for d in dong:
        v = d.pop("canon", None) or []
        for x in CANON_RA_LUOI:
            i = _VI_TRI[x]
            o = v[i] if i < len(v) else None
            # ⛔ `None` giu nguyen `None`: *"o trong"* va *"⛔ khong co o"* la
            # hai chuyen, va man se hien chung khac nhau (`INV-I16`).
            d["canon_" + x] = None if o is None or o == "" else str(o)


def _trang(limit: int | None) -> int:
    """Chan tren CUNG. ⛔ Khong tin con so tu ngoai gui vao."""
    if limit is None:
        return TRANG_MAC_DINH
    n = int(limit)
    if n < 1:
        raise ValueError(f"limit={n} phai >= 1")
    return min(n, TRANG_TOI_DA)


def _dong(cur) -> list[dict[str, Any]]:
    ten = [d.name for d in cur.description]
    return [dict(zip(ten, r)) for r in cur.fetchall()]


@dataclass(frozen=True)
class Trang:
    """Mot trang ket qua + con tro trang sau. `con_tro=None` la het."""

    dong: list[dict[str, Any]]
    con_tro: str | None
    pham_vi: str


# ── so ITL ────────────────────────────────────────────────────────────────
def doc_so(conn, pv: PhamVi, *, period: str | None = None,
           le: str | None = None, status: str | None = None,
           con_tro: str | None = None, limit: int | None = None) -> Trang:
    """Dong `fls_itl` theo pham vi. Phan trang KHOA (keyset) tren `itl_id`.

    ⚠ Phan trang bang `OFFSET` se **bo sot hoac lap dong** khi co lan nap moi
    chen vao giua luc nguoi dang lat trang. `itl_id` la SEQUENCE dong bang
    (`INV-I04a`) nen khoa tren no la thu tu ben.
    """
    n = _trang(limit)
    dk, ts = pv.dieu_kien("i.run_id")
    dieu = [dk]
    if period:
        dieu.append("to_char(i.doc_date, 'YYYY-MM') = %s")
        ts.append(period)
    if le:
        dieu.append("i.le = %s")
        ts.append(le)
    if status:
        dieu.append("i.work_status = %s")
        ts.append(status)
    if con_tro:
        dieu.append("i.itl_id > %s")
        ts.append(int(con_tro))
    sql = (f"SELECT {', '.join(_COT_SO)} FROM fls_itl i WHERE "
           + " AND ".join(dieu) + " ORDER BY i.itl_id LIMIT %s")
    with conn.cursor() as cur:
        cur.execute(sql, [*ts, n + 1])
        dong = _dong(cur)
    con = str(dong[n - 1]["itl_id"]) if len(dong) > n else None
    ra = dong[:n]
    # ⭐ Vung PHAN BO — mot cau cho ca trang, ⛔ khong mot cau moi dong.
    _gan_alloc(ra, bang_mapping_master(conn))
    # ⭐ 27 vi tri canon ra luoi (owner chot 03/09) — xem `_gan_canon`.
    _gan_canon(ra)
    return Trang(dong=ra, con_tro=con, pham_vi=pv.mo_ta())


# ★★ UNG VIEN GHEP LENH — them 2026-08-27, dong `GAP-API-04` duong (a).
#
# ⛔⛔ **Bon BAC CO TEN, ⛔ khong phai mot diem so mo.** Man `F01` can noi duoc
# *"vi sao phieu nay dung dau danh sach"*, va mot con so 0..1 thi ⛔ khong tra loi
# duoc cau do. Nen moi ung vien mang mot **bac** doc len thanh cau:
#
#   `ma`            ma tham chieu KHOP     -> chip xanh, day la ca gan chac
#   `tien`          cung tien te + tien BANG DUNG
#   `gan_tien`      cung tien te + lech <= dung sai cua tien te do
#   `cung_tien_te`  chi cung tien te       -> danh sach de nguoi tu doc
#
# ⛔⛔ **Va day la cho phai noi thang mot GIOI HAN, ⛔ khong de nguoi doc tu suy:**
# `BA-07` §2 mong xep theo *"reference / tien / **ngay** / **payee**"*. Hai truc
# sau ⛔ **KHONG do duoc**: anh chup `fls_pm_line` co y ⛔ khong mang PII (Ten tai
# khoan, So tai khoan) va ⛔ khong mang ngay. ⇒ chi con **hai** truc that. Muon co
# `ngay`/`payee` thi phai **mo pham vi doc nguon** — quyet dinh cua chu so, ⛔
# khong phai cua code (`GAP-JOIN-04`).
#
# ⛔ Dong `Reject` / `status` RONG **VAN hien**, kem `canh_bao`. An chung di la
# **mac dinh im lang** (`INV-I16`): nguoi go se khong hieu vi sao phieu minh biet
# la co thi khong thay trong danh sach.
BAC_UNG_VIEN: tuple[str, ...] = ("ma", "tien", "gan_tien", "cung_tien_te")
UNG_VIEN_MAC_DINH = 20
UNG_VIEN_TOI_DA = 200

_COT_UV = ("l.pm_line_id", "l.pm_slip_id", "l.ref_tho", "l.ref_canon",
           "l.amount", "l.curr", "l.status", "l.hd", "l.cdt1", "l.source_row")


def _canh_bao(status: str | None) -> str:
    """⛔ RONG la KHONG BIET, ⛔ khong phai 'da duyet' (`INV-I16`)."""
    s = (status or "").strip()
    if not s:
        return "status RONG — nguon KHONG NOI da duyet hay chua"
    if s.lower() != "approve":
        return f"status = {s!r} — ⛔ KHONG phai 'Approve'"
    return ""


# ⚠ Ep KIEU cho moi tham so (`::text`, `::numeric`): khong ep thi PostgreSQL
# ⛔ khong suy duoc kieu cua `%(ma)s IS NOT NULL` va NO ngay lan chay dau
# (`IndeterminateDatatype`) — da mac 27/08.
#
# ⚠ Bac tinh MOT LAN trong `q`, roi moi xep o ngoai. Viet lai ca khoi `CASE` lan
# thu hai trong `ORDER BY` la **hai cho khai cung mot luat** — chung se lech.
# ⭐⭐ MENH DE bac `ma` — khai **MOT LAN**, dung o **BA cho**: hai lan trong
# cau duoi day (`CASE` va `WHERE`) va mot lan o `do_mau_so._SQL_UNG_VIEN_LO`
# *(cua ghep LO, `B2`)*.
#
# ⛔⛔ **Vi sao no phai la mot hang so chu ⛔ khong phai ba lan go giong nhau.**
# Cua ghep LO nhan tap *"tu chung"* — dong co **dung mot** ung vien bac `ma` —
# va no ghep **⛔ khong hoi nguoi mot cau nao**. Neu ban khai bac `ma` o cua lo
# lech mot chut so voi ban o day, thi man hinh se hien mot danh sach ung vien
# **khac** cai ma cu bam LO thuc su ghep: mot cau tra loi sai ma ⛔ khong bao
# loi. Cung lop loi voi *"hai ban chuan hoa la hai ban su that"* ngay ben duoi.
DK_BAC_MA = "{s}.ma IS NOT NULL AND {l}.ref_canon = {s}.ma"

_SQL_UNG_VIEN = """
WITH s AS (
  SELECT %(ma)s::text AS ma, %(cur)s::text AS cur,
         %(tien)s::numeric AS tien, %(ds)s::numeric AS ds
), q AS (
  SELECT {cot},
         -- ⚠ `fls_moi_noi`, ⛔ KHONG `fls_pm_link`: bang goc giu ca cac moi
         -- noi DA BO (migration `0013`), nen dem tren bang goc se hien mot
         -- dong lenh vua duoc go la **da ghep** va ke toan ⛔ khong ghep lai
         -- duoc — mot cau tra loi sai ma ⛔ khong bao loi.
         (SELECT count(*) FROM fls_moi_noi k
           WHERE k.pm_line_id = l.pm_line_id) AS da_ghep,
         CASE
           WHEN {bac_ma}                                           THEN 'ma'
           WHEN upper(l.curr) = s.cur AND l.amount = s.tien         THEN 'tien'
           WHEN upper(l.curr) = s.cur
                AND abs(l.amount - s.tien) <= s.ds                 THEN 'gan_tien'
           ELSE 'cung_tien_te' END AS bac,
         abs(COALESCE(l.amount, 0) - s.tien) AS lech_tuyet_doi
  FROM fls_pm_line l CROSS JOIN s
  WHERE l.run_id = %(run)s
    AND (({bac_ma})
         OR upper(l.curr) = s.cur)
)
SELECT * FROM q
ORDER BY array_position(%(bac)s::text[], q.bac), q.lech_tuyet_doi, q.pm_line_id
LIMIT %(n)s"""


def ung_vien_pm(conn, pv: PhamVi, itl_id: int, n: int = UNG_VIEN_MAC_DINH
                ) -> dict[str, Any] | None:
    """Dong lenh chi ung vien cho MOT dong so. `None` neu dong ngoai pham vi.

    ★ Tra ve **ca TUOI cua anh chup** (`anh_chup`). Cau tra loi cho *"ban luu gia
    di thi sao"* ⛔ khong phai *"no khong gia"* — ma la **noi ra no gia bao nhieu**,
    de nguoi go tu quyet. Man hinh PHAI hien con so nay.

    ⛔⛔ **Anh chup lay theo `anh_pm_hieu_luc` — ANH DOC GAN NHAT, ⛔ KHONG con
    theo `i.run_id`** *(sua 2026-09-09, `QĐ-ITL-119`)*.

    ⚠ Ban truoc lay theo **lan nap cua chinh dong so** voi ly le: *"mot dong so
    cua lan nap thang truoc phai duoc ghep voi dong lenh nhu no da la luc do,
    khong thi lineage `INV-I05` dut"*. Ly le ay **nghe dung** va no da song 13
    ngay — nhung no co mot he qua ⛔ **khong ai viet ra**: **du lieu lenh chi
    MOI ⛔ KHONG BAO GIO giup duoc dong tien CU**. Va dong tien cu chinh la
    **6.577 dong** ma moc `A3` duoc dat ra de go.

    ⭐ Do that 09/09: nap mot dong lenh mang **dung ma** vao mot `run_id` moi ⇒
    ham nay tra **0 ung vien**. ⇒ `A3` se chay xong, bao thanh cong, va
    ⛔ **khong dich mot dong nao**. Ca doan ly le + phep do: `fls/repo/anh_pm.py`.

    ⇒ Vet truy ⛔ khong dut ma **RO HON**: `fls_pm_link.run_id` nay mang **chinh
      anh PM da dung**, thay vi de nguoi doc **suy** rang no bang `run_id` cua
      dong tien *(dung, nhung chi vi hom nay ITL va PM duoc nap cung mot lan)*.
    """
    n = max(1, min(int(n), UNG_VIEN_TOI_DA))
    dk, ts = pv.dieu_kien("i.run_id")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT i.itl_id, i.run_id, i.doc_no, i.curr, i.work_status,"
            " COALESCE(i.ps_no,0) + COALESCE(i.ps_co,0) AS tien"
            f" FROM fls_itl i WHERE i.itl_id = %s AND {dk}", [itl_id, *ts])
        d = _dong(cur)
        if not d:
            return None
        so = d[0]

    run_pm = anh_pm_hieu_luc(conn, pv)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT count(*), min(read_at), max(read_at)"
            " FROM fls_pm_line WHERE run_id = %s", (run_pm,))
        sl, som, muon = cur.fetchone()

        # ⚠ Ma tham chieu duoc chuan hoa BEN PYTHON roi moi so — ⛔ khong viet lai
        # `canon_ref` bang SQL: hai ban chuan hoa la hai ban su that, va ban SQL
        # se lech dan trong im lang.
        ma = canon_ref(so["doc_no"])
        tien = so["tien"]
        # ⭐ `WO-042 (c)` *(`BA-07` v3.11)*: **cùng** `ma_tien_te` *(tập 30 ký tự
        #   `TAP_TRANG_TIEN_TE`)* — trước: `strip().upper()` viết tay *(29, thiếu
        #   `U+FEFF`)*: cửa ghi coi ``U+FEFF`+`VND`` là một mã **khác** VND.
        cur_so = ma_tien_te(so["curr"])
        # ⛔ Phai dung dung sai cua cua GHEP TAY (`QĐ-ITL-63`), ⛔ khong
        # phai cua ghep tu dong: danh sach nay la danh sach cho NGUOI ghep tay.
        # Neu o day noi `1.000` ma cua chi cho `0,5%` thi man hinh xep mot ung
        # vien vao bac "gan tien" roi cua **tu choi** no — mot cai bay.
        ds = (dung_sai_ghep_tay({cur_so}, Decimal(str(so["tien"] or 0)))
              if cur_so else Decimal(0))

        cur.execute(_SQL_UNG_VIEN.format(cot=", ".join(_COT_UV),
                                         bac_ma=DK_BAC_MA.format(s="s", l="l")),
                    {"ma": ma, "cur": cur_so, "tien": tien, "ds": ds,
                     "run": run_pm, "bac": list(BAC_UNG_VIEN), "n": n})
        uv = _dong(cur)

    for x in uv:
        x["canh_bao"] = _canh_bao(x.get("status"))
        x["lech_tien"] = (None if x["amount"] is None
                          else x["amount"] - Decimal(str(tien or 0)))
    return {
        "dong_so": so,
        "ma_da_chuan_hoa": ma,
        "dung_sai": ds,
        "ung_vien": uv,
        # ★ Luat ⓑ: TUOI cua anh chup di kem moi danh sach.
        #
        # ⭐⭐ `run_id` o day nay la anh **PM** dang hieu luc, ⛔ khong con la
        #    lan nap cua dong tien. Va do la mot con so man hinh PHAI hien:
        #    hai anh khac nhau cho **hai danh sach ung vien khac nhau**, nen
        #    mot man ⛔ khong noi no dang nhin anh nao la mot man ⛔ khong giai
        #    thich duoc vi sao danh sach doi.
        # ⛔ `co_anh = False` ⛔ KHONG duoc doc thanh "0 ung vien": no nghia la
        #    **⛔ chua ai nap dong lenh nao**, mot cau tra loi KHAC han.
        "anh_chup": {"run_id": run_pm, "co_anh": run_pm is not None,
                     "so_dong": int(sl or 0),
                     "doc_luc_som_nhat": som, "doc_luc_muon_nhat": muon,
                     "run_dong_tien": so["run_id"]},
        # ⛔ Khai thang thu KHONG do duoc, ⛔ khong de man hinh tu suy.
        "khong_xep_duoc_theo": ["ngay", "payee"],
        "vi_sao": ("anh chup ⛔ khong mang PII va ⛔ khong mang ngay "
                   "(`GAP-JOIN-04`) — muon hai truc do phai mo pham vi doc nguon"),
        "pham_vi": pv.mo_ta(),
    }


def doc_mot_dong(conn, pv: PhamVi, itl_id: int) -> dict[str, Any] | None:
    """Mot dong + 36 cot `canon` + moi noi lenh chi. `None` neu ngoai pham vi.

    ⛔ `None` cho ca hai truong hop *"khong co dong nay"* va *"co nhung ngoai
    pham vi"* — co y: cua doc ⛔ khong duoc de nguoi ngoai pham vi biet dong do
    ton tai.
    """
    dk, ts = pv.dieu_kien("i.run_id")
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT {', '.join(_COT_SO)}, i.canon, i.hd_thyt, i.pay_type_thyt,"
            " i.cdt1_thyt, i.svc_start_thyt, i.svc_end_thyt, i.id_payee,"
            " i.invoice, i.itl_id_sheet, i.content_key, i.created_at,"
            " i.contract_version, i.canon_version, i.mapping_version"
            f" FROM fls_itl i WHERE i.itl_id = %s AND {dk}",
            [itl_id, *ts])
        d = _dong(cur)
        if not d:
            return None
        ra = d[0]
        _gan_alloc([ra], bang_mapping_master(conn))
        # ⚠ Khung xem hieu luc — ⛔ khong phai `fls_pm_link` (co ca moi noi da bo).
        cur.execute(
            "SELECT link_id, pm_line_id, amount, hinh, lan FROM fls_moi_noi"
            " WHERE itl_id = %s ORDER BY pm_line_id", (itl_id,))
        ra["moi_noi"] = _dong(cur)
        # ⭐ Lich su BO moi noi — man hinh phai noi duoc *"dong nay da ghep lai
        #   2 lan"*, ⛔ khong de mot lan go bien mat khong dau vet.
        cur.execute(
            "SELECT u.unlink_id, u.link_id, l.pm_line_id, l.lan, u.at,"
            " e.actor, e.reason"
            "  FROM fls_pm_unlink u"
            "  JOIN fls_pm_link l ON l.link_id = u.link_id"
            "  JOIN fls_queue_event e ON e.evt_id = u.evt_id"
            " WHERE u.itl_id = %s ORDER BY u.unlink_id", (itl_id,))
        ra["moi_noi_da_bo"] = _dong(cur)
        # ⭐ Gia tri NGUOI GO dang co hieu luc. ⛔ KHONG tron vao cac cot nguon
        # o tren: man hinh phai noi duoc *"nguon noi X, nguoi go Y"*, va tron
        # hai thu do lai la lam mat dung cai phan biet ay (`QĐ-ITL-35`).
        cur.execute(
            "SELECT field, value_after, adj_id, actor, at FROM fls_sua_tay"
            " WHERE itl_id = %s ORDER BY field", (itl_id,))
        ra["sua_tay"] = {d["field"]: d for d in _dong(cur)}
        # ⭐ `QĐ-ITL-71`: dong nay da co NGUOI bam xong chua. ⛔ Phai hien,
        # ⛔ khong an: mot dong "xong" ma man hinh ⛔ khong noi ai bam va luc
        # nao thi nut do la mot cai nut khong ai chiu trach nhiem.
        cur.execute(
            "SELECT evt_id, actor, at, reason FROM fls_da_xong"
            " WHERE itl_id = %s", (itl_id,))
        x = _dong(cur)
        ra["da_xong"] = x[0] if x else None
        # Ca lich su but toan (ke ca ban dao) — de drawer dao dung but toan nao.
        # ⭐ `WO-023` `(g)` *(`BA-07` v3.6 · `BA-06` v4.12 dong "F02 · hoan
        #   tac")*: `nguon` = LOP cua **chinh** but toan *(`may_goi_y` · `sua_tay`)*
        #   ⇒ hop `Dao` noi dung hau qua. ⛔⛔ Truoc: hop hua *"gia tri lui ve…"*
        #   cho **moi** but toan — ke ca goi y may, noi dao **⛔ doi Final**
        #   *(`QĐ-ITL-149`; tam **4.424** nut tren so that)*.
        cur.execute(
            "SELECT adj_id, field, value_after, state, reversal_of, actor, at,"
            " nguon"
            " FROM fls_adjustment WHERE itl_id = %s ORDER BY adj_id", (itl_id,))
        ra["but_toan"] = _dong(cur)
    return ra


# ── hang cho, xep theo TIEN ───────────────────────────────────────────────
# ⛔⛔ Pham vi nam TRONG cau con `q`, tuc la TRUOC khi xep hang. Doi cho no ra
# ngoai (loc o dau ra) la loi ⓐ trong docstring dau file: thu tu da xep sai roi.
# ⭐⭐ Khoi `WITH` nay dung CHUNG cho hai cau: danh sach hang cho, va phep do DO
# PHU (`/queue/coverage`). ⛔⛔ Chep no ra lam ban thu hai la khai **cung mot
# luat hang cho o hai cho** — va chinh chu thich ben trong day da canh dieu do
# mot lan roi *(dieu kien `fls_da_xong` phai giong `dem_hang_cho`)*. Hai ban se
# lech, va luc do man hinh se noi *"con N dong"* tren mot danh sach do dai khac.
_CTE_HANG_CHO = """
WITH q AS (
  SELECT i.itl_id, i.doc_date, i.doc_no, i.curr, i.le, i.memo,
         COALESCE(i.ps_no, 0) + COALESCE(i.ps_co, 0) AS tien
  FROM fls_itl i
  WHERE i.work_status = 'UNMAPPED' AND {dk}
    -- ⭐⭐ `QĐ-ITL-71`: NGUOI bam xong moi roi hang cho. `work_status` bi DONG
    -- BANG luc nap va ⛔ khong gi tinh lai no (moi cua ghi deu ⛔ khong dung
    -- vao `fls_itl` — `INV-I08`), nen ⛔ khong co dieu kien nay thi mot dong
    -- da chua xong **nam trong hang cho MAI MAI** (`GAP-JOIN-06`).
    -- ⛔⛔ Va no PHAI nam TRONG cau con `q`: hang cho xep theo phan tram luy
    -- ke tien, nen loc o dau ra se de nhung dong da xong **day phan tram cua
    -- moi dong con lai** — cung lop loi voi `CR#4`.
    -- ⚠ Va ⛔ dung viet dau phan tram trong chu thich SQL: psycopg doc no thanh
    --   mot cho dien tham so va NO ngay ("incomplete placeholder") — da mac 28/08.
    AND NOT EXISTS (SELECT 1 FROM fls_da_xong x WHERE x.itl_id = i.itl_id)
), x AS (
  SELECT q.*,
         row_number() OVER w AS hang,
         round(100.0 * SUM(q.tien) OVER (PARTITION BY q.curr
                                         ORDER BY q.tien DESC, q.itl_id
                                         ROWS UNBOUNDED PRECEDING)
               / NULLIF(SUM(q.tien) OVER (PARTITION BY q.curr), 0), 2)
           AS luy_ke_pct
  FROM q
  WINDOW w AS (PARTITION BY q.curr ORDER BY q.tien DESC, q.itl_id)
)
"""

# ⛔⛔⛔ **CHỐT TRANG TRƯỚC · TÍNH `fls_queue_state` ĐÚNG MỘT LẦN · NỐI SAU.**
#    *(`WO-051`, `KQ-050 F-1` · `BA-08` v1.4 `NFR-I30`: một trang ≤ `2 s`)*
#
#    Bản trước *(đến `9af99c4`)* viết `FROM x LEFT JOIN fls_queue_state s …
#    WHERE TRUE {them} ORDER BY … LIMIT` — nối **trước**, cắt trang **sau**.
#    Sổ thật 05–06/10: trang 2 `VND` *(`cursor=VND:50`)* mất **104,33 s**
#    *(`fls-ba`)* · **89,15 s** · **97,98 s** *(`fls-dev`, hàm thật, kết nối
#    mới)*; 18 trang khác **0,07–0,74 s**. `EXPLAIN (ANALYZE, BUFFERS)` 06/10
#    *(`BG-064` dán trọn)*:
#      · bộ lập kế hoạch ước `ROW(x.curr, x.hang) > ROW('VND', 50)` còn
#        **`rows=1`** *(thật **4.192**)* — `VND` là tiền tệ **cuối** theo thứ
#        tự chữ nên giá trị con trỏ nằm ở **mép trên** biểu đồ thống kê;
#      · ⇒ chọn `Nested Loop Left Join` với view `fls_queue_state` *(một
#        `GroupAggregate` + `Incremental Sort` trên **110.349** dòng
#        `fls_queue_event`)* làm vế **trong** ⇒ view bị tính lại
#        **`loops=4192`** lần × **26,5 ms** = **111,9 s**, `Buffers: shared
#        hit=182.573.086`. Con trỏ `USD:50` ước `rows=2013` ⇒ `Hash Right
#        Join`, view tính **một** lần ⇒ **0,10 s**.
#    ⇒ Lỗi ⛔ phải của riêng `VND`: **mọi** con trỏ mà ước ra nhỏ đều dính
#      *(`curr=None` gãy ở trang **84**, con trỏ `VND:5`)*, và nó **chậm thêm**
#      theo mỗi `fls_queue_event` mới *(mỗi cú ghép / lý do / hoãn)*.
#
#    ⭐ Cách sửa **⛔ phụ thuộc ước lượng hàng** *(`WO-051` Rủi ro 3 — một cách
#    sửa "nhờ may" ước lượng hôm nay sẽ hỏng lại khi dữ liệu trôi)*:
#      ⓐ `st` = **toàn bộ** view, `MATERIALIZED` ⇒ PostgreSQL tính nó **đúng
#         một lần** mỗi câu *(CTE vật chất hoá ⛔ bị tính lại theo vòng nối —
#         đó là **lời hứa của ngữ nghĩa**, ⛔ phải của bộ ước lượng)*. Giá:
#         **~60 ms** mỗi trang trên 110.349 sự kiện, tăng **tuyến tính** theo
#         `fls_queue_event` *(chạm `2 s` ở cỡ ~3,6 triệu sự kiện — ⛔ phải
#         nhân theo số hàng ngoài như lỗi cũ)*.
#      ⓑ `trang` = lọc + xếp + `LIMIT` **trên `x` một mình** — tập hàng của
#         trang **chốt xong** *(≤ `limit + 1` hàng)* trước khi chạm `st`.
#      ⓒ nối `trang ⟕ st` theo `itl_id` — vòng nối nào cũng chỉ quét **bảng
#         tạm** `st` *(8.387 hàng)*, ⛔ gom lại `fls_queue_event`.
#    Đo sau sửa *(06/10, `tools/do_trang_hang_cho.py`, kết nối mới mỗi trang)*:
#    trang chậm nhất **~0,1 s** mọi tiền tệ; oracle lệch **0 / 8.387** — xem
#    `BG-064`.
#
#    ⛔⛔ **Vì sao ⛔ dùng cách nhanh hơn — `LEFT JOIN LATERAL (… WHERE v.itl_id
#    = t.itl_id OFFSET 0)` — dù nó đo được 0,021 s/trang.** Cách ấy đẩy điều
#    kiện xuống **dưới** `GROUP BY` của view ⇒ mỗi `itl_id` gom **riêng** ⇒
#    **đổi cột `reason`** ở **398 / 8.387** hàng *(đo 06/10 — oracle của
#    `tools/do_trang_hang_cho.py`)*. Gốc **⛔ ở cách nối** mà ở **view**:
#    `fls_queue_state.reason` = `(ARRAY_AGG(reason ORDER BY at DESC))[1]`, và
#    lần dựng lại sổ 10/09 chèn ~13 sự kiện `reason` **cùng một `at`** cho
#    **8.387 / 8.387** dòng *(một giao dịch ⇒ `now()` trùng)* ⇒ "lý do mới
#    nhất" **⛔ xác định** — nó là phần tử nào kế hoạch gom đưa ra trước.
#    Gom **toàn bảng** *(như mã cũ ở mọi trang **nhanh**, như oracle)* cho
#    **cùng** câu trả lời; gom **từng `itl_id`** cho câu khác. `WO-051` đòi
#    kết quả **⛔ đổi một byte** ⇒ giữ cách gom của mã cũ. Sửa thật là cho view
#    một **khoá phụ** *(`at DESC, evt_id DESC`)* — đổi view = migration =
#    **NGOÀI** phiếu ⇒ **`HOI-063`**. Sau khi view xác định, `LATERAL` là
#    đường O(một trang) ⛔ phụ thuộc cỡ `fls_queue_event`.
#    ⛔ Và **`OFFSET 0` trong `LATERAL` ⛔ phải trang trí** *(bia cho người thử
#    lại)*: thiếu nó, câu con bị **kéo phẳng** thành `LEFT JOIN` thường ⇒ điều
#    kiện thành `Join Filter` ⇒ view gom **cả bảng** cho mỗi hàng, `loops=51`
#    ⇒ **1,05–1,31 s** — **dưới** `2 s` nên bài ngân sách vẫn **XANH**.
#
#    ⛔ **Kết quả ⛔ đổi một byte** *(`WO-051` `AC-4`)*: view gom `GROUP BY
#      itl_id` ⇒ **≤ 1** hàng mỗi `itl_id` ⇒ `LEFT JOIN` trước hay sau `LIMIT`
#      cho **cùng** tập hàng; `(curr, hang)` duy nhất *(`hang` = `row_number()`
#      trong `PARTITION BY curr`)* ⇒ thứ tự xác định. Tập bảng chạm ⛔ đổi
#      *(`fls_itl` · `fls_da_xong` · `fls_queue_state`)* ⇒ `soi_bang_tuyen` giữ
#      khớp. `_CTE_HANG_CHO` ⛔ đổi ⇒ `do_phu_hang_cho` ra **cùng** số.
#    ⚠ Bẫy đo *(bia cho lượt sau)*: đo nhiều trang trên **một** kết nối là đo
#      **sai** — `psycopg` tự `prepare` câu sau 5 lần cùng chữ ⇒ kế hoạch chung
#      ⇒ trang 2 `VND` mã cũ báo **0,088 s** *(xanh giả)*; cửa thật mở kết nối
#      mới mỗi lượt. Xem `tools/do_trang_hang_cho.py::ket_noi_moi`.
_SQL_HANG_CHO = _CTE_HANG_CHO + """
, st AS MATERIALIZED (
  SELECT v.itl_id, v.reason, v.defer_until, v.defer_count
  FROM fls_queue_state v
), cl AS MATERIALIZED (
  -- `C8` (WO-176): CDT lạ — sự kiện `CDT_LA`, ⛔ `reason` (không trộn máy vào cú bấm người)
  SELECT e.itl_id, (ARRAY_AGG(e.reason ORDER BY e.at DESC, e.evt_id DESC))[1] AS cdt_la
  FROM fls_queue_event e WHERE e.evt_type = 'CDT_LA' GROUP BY e.itl_id
), trang AS MATERIALIZED (
  SELECT x.* FROM x
  WHERE TRUE {them}
  ORDER BY x.curr, x.hang
  LIMIT %s
)
SELECT t.itl_id, t.doc_date, t.doc_no, t.curr, t.le, t.memo, t.tien,
       t.hang, t.luy_ke_pct,
       s.reason, s.defer_until, s.defer_count, c.cdt_la
FROM trang t
LEFT JOIN st s ON s.itl_id = t.itl_id
LEFT JOIN cl c ON c.itl_id = t.itl_id
ORDER BY t.curr, t.hang
"""

# ⭐⭐ DO PHU — *"xem toi day la phu bao nhieu phan tram TIEN"*.
#
# ⛔⛔ **Vi sao con so nay phai tinh TRONG KHO, ⛔ khong dem o man hinh.** Cach
# dang dung *(`tools/verify_cua_that.py`)* la keo `/queue?den_pct=90&limit=500`
# roi **dem so dong tra ve**. Chan tren cua mot trang la **500**
# (`TRANG_TOI_DA`), nen ngay nao do phu 90% can **hon 500 dong** thi con so ay
# **im lang dung o 500** — no ⛔ khong bao loi, ⛔ khong bao thieu, no chi nho
# di. Hom nay USD can **444** dong: con cach **56 dong** la sai.
# ⇒ Dem bang `count(*)` trong SQL. ⛔ Khong co chan tren nao de cham vao.
# ⛔⛔ **VA mot cau hoi ngu nghia ma bo test lat ra, ⛔ khong phai mot chi tiet
# ky thuat.** *"Xem toi day phu 90 phan tram tien"* co HAI cach doc, va chung
# lech **dung mot dong**:
#   ⓐ so dong co luy ke **<= 90**  — khop danh sach `?den_pct=90` dang co
#   ⓑ so dong **NHO NHAT de luy ke DAT hay VUOT 90** — cau tra loi that cho
#     cau hoi *"toi phai xem bao nhieu dong thi da nhin qua 90 phan tram tien"*
# Vi du do duoc: 9 dong bang nhau ⇒ ⓐ tra **8** *(luy ke 88,89)*, ⓑ tra **9**.
# ⇒ Chon ⓑ, vi ⓐ **NOI QUA**: nhan ghi *"phu 90"* trong khi that ra moi 88,89.
# ⚠ Va tra ra luon `pct_that` — phan tram THAT tai dong ay — de cai nhan ⛔
#   khong the noi doi du chon cach nao: man hinh in *"9 dong ⇒ 100,00 phan tram"*.
#
# ⭐⭐ `so_dong_phu` co the la **NULL**: khi ca hang cho cua mot tien te co Σ
# tien = 0 thi *"phu bao nhieu phan tram tien"* ⛔ khong co nghia. NULL o day la
# **"⛔ khong do duoc"**, va man hinh PHAI ve no khac 0 — dung luat so mot cua
# du an. ⛔ Tra 0 la noi rang *"xem 0 dong la du"*.
_SQL_DO_PHU = _CTE_HANG_CHO + """
, tong AS (SELECT count(*)::int AS n FROM x)
SELECT x.curr,
       count(*)::int  AS so_dong_cho,
       SUM(x.tien)    AS tien_cho,
       min(x.hang) FILTER (WHERE x.luy_ke_pct >= %s)::int  AS so_dong_phu,
       min(x.luy_ke_pct) FILTER (WHERE x.luy_ke_pct >= %s)  AS pct_that,
       count(*) FILTER (WHERE x.luy_ke_pct <= %s)::int
                      AS so_dong_trong_danh_sach,
       round(100.0 * count(*) / NULLIF((SELECT n FROM tong), 0), 1)
                      AS pct_dong
FROM x
GROUP BY x.curr
ORDER BY 2 DESC
"""


def doc_hang_cho(conn, pv: PhamVi, *, curr: str | None = None,
                 den_pct: Decimal | float | None = None,
                 con_tro: str | None = None, limit: int | None = None) -> Trang:
    """Hang cho `UNMAPPED`, xep theo tien GIAM **trong tung tien te**.

    `den_pct` = *"chi lay den khi phu bao nhieu % tien"* — cach mot man hinh noi
    duoc *"xem toi day la phu 90% tien"* ⛔ ma khong can mot quy dinh nao ve
    khoan nao can lenh chi (`QĐ-ITL-56`: khong co quy dinh do).

    Con tro phan trang la `"<tien te>:<hang>"` — khoa doi, vi thu tu la
    (tien te, hang).
    """
    n = _trang(limit)
    dk, ts = pv.dieu_kien("i.run_id")
    them: list[str] = []
    if curr:
        them.append("AND x.curr = %s")
        ts.append(curr)
    if den_pct is not None:
        them.append("AND x.luy_ke_pct <= %s")
        ts.append(Decimal(str(den_pct)))
    if con_tro:
        c, h = con_tro.split(":", 1)
        them.append("AND (x.curr, x.hang) > (%s, %s)")
        ts += [c, int(h)]
    sql = _SQL_HANG_CHO.format(dk=dk, them=" ".join(them))
    with conn.cursor() as cur:
        cur.execute(sql, [*ts, n + 1])
        dong = _dong(cur)
    con = (f"{dong[n - 1]['curr']}:{dong[n - 1]['hang']}"
           if len(dong) > n else None)
    return Trang(dong=dong[:n], con_tro=con, pham_vi=pv.mo_ta())


def do_phu_hang_cho(conn, pv: PhamVi,
                    muc_pct: Decimal | float = 90) -> list[dict[str, Any]]:
    """*"Xem den dong thu may thi da nhin qua `muc_pct` phan tram TIEN"* —
    **theo tung tien te**, ⛔ khong co dong "tong".

    Moi dong tra ve:
      `so_dong_cho` · `tien_cho` — quy mo hang cho cua tien te do
      `so_dong_phu` — ⭐ so dong **nho nhat** de luy ke **dat hay vuot**
                      `muc_pct`. Co the **NULL** = ⛔ **khong do duoc**
                      (Σ tien = 0 ⇒ cau hoi ⛔ khong co nghia)
      `pct_that`    — phan tram THAT tai dong ay ⇒ nhan ⛔ khong the noi qua
      `so_dong_trong_danh_sach` — so dong `?den_pct=<muc>` se hien
                      *(luy ke **<=** muc)*. ⚠ Thuong **it hon `so_dong_phu`
                      dung mot dong**, va do ⛔ khong phai loi: hai cau hoi khac
                      nhau. Tra ca hai de man hinh ⛔ khong phai doan
      `pct_dong`    — ty le so DONG cua tien te nay trong ca hang cho

    ⛔ Cong hai don vi tien te ra mot con so la dung cai sai da de ra con so
    *"310 dong phu 90 phan tram tien"* (that ra **799**) — xem `dem_hang_cho`.

    ⚠ `muc_pct` phai nam trong `(0, 100]`. ⛔ `0` bi tu choi chu ⛔ khong tra ve
    0 dong: mot man hinh hoi *"phu 0 phan tram can may dong"* la mot man hinh
    dang hoi nham, va tra `0` cho no thi ⛔ khong ai biet.
    """
    p = Decimal(str(muc_pct))
    if not (Decimal(0) < p <= Decimal(100)):
        raise ValueError(f"muc_pct={p} phai nam trong (0, 100]")
    dk, ts = pv.dieu_kien("i.run_id")
    with conn.cursor() as cur:
        # `p` dung BA lan trong cau (dat/vuot · phan tram that · <= muc).
        cur.execute(_SQL_DO_PHU.format(dk=dk), [*ts, p, p, p])
        return _dong(cur)


def dem_xong_du_thieu(conn, pv: PhamVi) -> dict[str, Any]:
    """Dem cac dong **da bam xong MA van thieu truong hop dong** (`QĐ-ITL-71`).

    ⛔⛔ **Vi sao phai co phep dem nay, va vi sao no ⛔ KHONG phai mot cong.**
    Cua `danh_dau_xong` CO Y cho bam xong khi con thieu truong — co the la mot
    khoan phi bank that su ⛔ khong can 5 truong. Nhung mot cai cua "cho" ma
    ⛔ khong ai dem thi som muon thanh **duong tat de lam sach hang cho**: bam
    xong het, hang cho ve 0, va ⛔ khong con dau vet nao noi rang 4.000 dong da
    bi dong ma chua ai tra loi.

    ⇒ Dem, va **dem kem LY DO** *(cua nay bat buoc ly do khi con thieu)*. ⛔ Va
      ⛔ khong dat nguong: bao nhieu la "nhieu qua" thi ⛔ chua ai chot, va bia
      ra mot cai nguong o day la bia ra mot quyet dinh nghiep vu.
    """
    dk, ts = pv.dieu_kien("i.run_id")
    thieu = " OR ".join(
        f"COALESCE(s_{f}.value_after, i.{f}) IS NULL"
        f" OR btrim(COALESCE(s_{f}.value_after, i.{f})) = ''"
        for f in TRUONG_HOP_DONG)
    noi = " ".join(
        f"LEFT JOIN fls_sua_tay s_{f} ON s_{f}.itl_id = i.itl_id"
        f" AND s_{f}.field = '{f}'" for f in TRUONG_HOP_DONG)
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT count(*)::int AS so_dong,"
            f" count(*) FILTER (WHERE x.reason IS NULL)::int AS khong_ly_do"
            f" FROM fls_itl i JOIN fls_da_xong x ON x.itl_id = i.itl_id {noi}"
            f" WHERE {dk} AND ({thieu})", ts)
        d = _dong(cur)[0]
    return {"xong_du_con_thieu": d["so_dong"],
            # ⭐ PHAI la 0: cua ghi bat buoc ly do khi con thieu. Khac 0 nghia
            # la co duong ghi khac di vao `fls_queue_event` — mot lo.
            "khong_ly_do": d["khong_ly_do"], "pham_vi": pv.mo_ta()}


def dem_hang_cho(conn, pv: PhamVi) -> list[dict[str, Any]]:
    """So dong + Σ tien hang cho **theo tung tien te**. ⛔ Khong co dong "tong".

    Vi sao khong co dong tong: cong hai so khac don vi tien te ra mot con so la
    dung cai sai da tao ra con so *"310 dong phu 90% tien"* (thuc te 799 dong).
    Neu ham nay tra mot con so tong thi cho nao doc no cung se cong lai.
    """
    dk, ts = pv.dieu_kien("i.run_id")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT i.curr, count(*)::int AS so_dong,"
            " SUM(COALESCE(i.ps_no,0)+COALESCE(i.ps_co,0)) AS tien"
            f" FROM fls_itl i WHERE i.work_status='UNMAPPED' AND {dk}"
            # ⭐ Cung dieu kien voi `_SQL_HANG_CHO` (`QĐ-ITL-71`) — hai cho khai
            # cung mot luat thi chung se lech, nen neu them dieu kien thu ba
            # thi phai gom lai mot cho.
            " AND NOT EXISTS (SELECT 1 FROM fls_da_xong x"
            " WHERE x.itl_id = i.itl_id)"
            " GROUP BY 1 ORDER BY 2 DESC", ts)
        return _dong(cur)


# ── nhat ky ───────────────────────────────────────────────────────────────
def doc_nhat_ky(conn, pv: PhamVi, itl_id: int) -> list[dict[str, Any]]:
    """Nhat ky `AUD-1` cua mot dong. Ngoai pham vi ⇒ rong.

    ⚠ Cau nay **noi qua `fls_itl`** chu khong doc thang `fls_journal`: nhat ky
    khong mang `run_id`, nen doc thang la mot duong khac vong pham vi.

    ⭐⭐ `WO-023` `(f)` *(`BA-07` v3.6 · `BA-06` v4.12 dong "F02 · nhat ky",
    `KQ-025 F-3`)*: moi dong mang `la_ban_dao` = **co** mot `fls_adjustment`
    cung `(itl_id, field, at, actor)` voi `reversal_of IS NOT NULL`. ⛔⛔ Truoc:
    man ⑦ in ban dao gia tri NGUOI `X → (trong) · nguoi sua` — **y het** cu
    nguoi xoa o, trong khi sau dao Final lui ve lop duoi.
    ⭐ Vi sao khoa **bon** cot ⛔ nhap nhang: `fls_journal` ⛔ co cot tro but
    toan *(⛔ migration — `WO-023` NGOAI)*, nhung `_them` chen **hai** dong
    trong **mot** giao dich ⇒ `at` (`now()` = gio BAT DAU giao dich) trung
    nhau. Ke ca duong ghi chen nhieu dong mot giao dich *(`ghep_lenh` →
    `ghi_goi_y` ×2 · `bo_moi_noi` dao moi lop)* thi cac dong **cung**
    `(itl_id, field, actor)` trong mot giao dich deu **cung loai** *(`ghep`:
    hai `field` khac nhau, ⛔ ban dao · `bo_moi_noi`: **toan** ban dao)* ⇒
    ⛔ duong ghi nao chen ca ban dao lan but toan thuong cung khoa *(liet ke
    `BG-057`; so that 02/10: nhap nhang **0** / 4.428)*. ⛔⛔ Thieu `at` *(chi
    `itl_id, field, actor`)* ⇒ ca *dao roi xoa cung o* in *"dao"* cho cu xoa
    *(bai `test_AC8_DAO_roi_XOA_cung_o…`)*.
    """
    dk, ts = pv.dieu_kien("i.run_id")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT j.jrn_id, j.itl_id, j.field, j.value_before, j.value_after,"
            " j.actor, j.at, j.value_source, j.reason,"
            " EXISTS (SELECT 1 FROM fls_adjustment a"
            "         WHERE a.itl_id = j.itl_id AND a.field = j.field"
            "           AND a.at = j.at AND a.actor = j.actor"
            "           AND a.reversal_of IS NOT NULL) AS la_ban_dao"
            " FROM fls_journal j JOIN fls_itl i USING (itl_id)"
            f" WHERE j.itl_id = %s AND {dk} ORDER BY j.at, j.jrn_id",
            [itl_id, *ts])
        return _dong(cur)


# ── cong ──────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Cong:
    """Mot cong. ⛔ `dat=None` la **chua do duoc**, ⛔ KHONG phai "xanh".

    Cong chung #7: *cong phai chung minh no DA DO DUOC GI*. Nen `dat=True` ma
    `da_do` rong la mot loi lap trinh — `__post_init__` NO. Do la cach duy nhat
    chan lai chuyen `verify_parity_all.py` da lam 26/08: doc 0 dong, so 0 o,
    roi in *"dung 100% tung o"* va tra PASS.
    """

    ma: str
    ten: str
    dat: bool | None
    da_do: str = ""
    ly_do: str = ""
    # ⭐ CG2-R1-01 (`KQ-210`) — chỉ cổng HD2: khoá `lat_bo` của tệp đo ở trạng thái nào?
    #   "khai" (có, số nguyên ≥ 0) · "vang" (⛔ có khoá ⇒ coi 0) · "sai_kieu" (có nhưng hỏng ⇒ `dat=None`)
    #   · "" (cổng ⛔ đọc khoá này: cổng khác / gói chưa đo). Trường THÊM — hợp đồng `/gates` cũ giữ.
    lat_bo_nguon: str = ""
    # ⭐ ITE-R1-01 (`KQ-231`, Đ4) — chỉ cổng HD2: số Ô lệch CÓ CHỦ ĐÍCH đã khai mong (⛔ cộng vào tử số `khop`).
    #   Cổng lá đọc từ khối gói (`lech_co_chu_dich`, vắng ⇒ 0); cổng cha = Σ con. Trường THÊM — hợp đồng cũ giữ.
    lech_co_chu_dich: int = 0
    # ⭐ `WO-387` (AC-1) — chỉ cổng HD1/HD2: số này đến từ ĐÂU. `"kết quả chạy chuỗi lưu ở kho: lần <mã> lúc <giờ> · đầu
    #   vào của số: ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp · sổ ITL trong kho: <n> dòng"` = lần chạy chuỗi mới nhất
    #   trong kho (`fls_chuoi_lan`) — ⛔ "kho lần X" trần: "kho" là nơi LƯU kết quả, ĐẦU VÀO là ảnh + config (`CHUOI-R1-02`,
    #   Đ4) · `"tệp <tên> — số đóng băng repo"` = tệp đóng trong ảnh/repo · `""` = cổng khác (đo trên kho đang mở).
    #   Trường THÊM — hợp đồng `/gates` cũ giữ (tiền lệ `lat_bo_nguon`).
    nguon_so: str = ""

    def __post_init__(self) -> None:
        if self.dat is True and not self.da_do.strip():
            raise ValueError(
                f"cong {self.ma}: dat=True ma khong noi DA DO DUOC GI — "
                f"cong chung #7 cam (mot cong khong do gi thi tat nhien "
                f"'khong thay loi')")
        if self.dat is None and not self.ly_do.strip():
            raise ValueError(
                f"cong {self.ma}: chua do duoc thi phai noi VI SAO chua do "
                f"duoc (`INV-I16` — khong mac dinh im lang)")

    @property
    def nhan(self) -> str:
        return {True: "DAT", False: "KHONG DAT", None: "CHUA DO DUOC"}[self.dat]


# Bon cong ke toan cua `BA-07` §2. FLS ⛔ chua do duoc cai nao vi ca bon deu can
# nguon ngoai chua noi vao. ⇒ Khai TUONG MINH la "chua do duoc" kem ly do, ⛔
# khong de chung xuat hien nhu cong xanh, va ⛔ khong an chung di.
#
# ⭐ CG1 (ISP 3.1.2 · Step 7 · `WO-101`, 16/11): `FINAL` RỜI danh sách này. Nó từng nằm ở
#   đây với lý do *"cong nay chay ngoai kho tren anh chup so goc (`fls/oracle/cong_parity.py`),
#   ⛔ khong doc duoc tu mot cau SQL"* — lý do ấy VẪN đúng, nên cổng ⛔ chuyển sang SQL: nó đọc
#   TỆP ĐO được truyền vào (`doc_cong_tep_do`). Tệp vắng/hỏng ⇒ nó VẪN `dat=None` kèm lý do.
#   ⇒ Luật *"⛔ bao giờ toàn xanh"* giữ nguyên: ba cổng kế toán còn lại + `BON_DUONG` LUÔN `None`.
_CHUA_DO_DUOC: tuple[tuple[str, str, str], ...] = (
    ("DIF_BANK", "DIF ngan hang (dong 226)",
     "can ket qua A-CCR tren BigQuery — chua noi (`GAP-ORA-05`)"),
    ("VI", "So du vi",
     "can nguon vi/P100 — FLS chi doc `fls_*`, chua co adapter (`QĐ-ITL-45`)"),
    ("DONG_BO", "Dong bo nguon",
     "can bang `fls_source` co du lieu — pipeline chua ghi manifest"),
    # ⭐ Them 27/08 sau khi phat hien cong "bon duong" cu la mot phep so vong
    # tron. Bon duong la `vao = so + loai + RONG + TRUNG`, ma **`rong` va
    # `trung` ⛔ khong duoc luu o dau ca** — chung chi ton tai trong bien in ra
    # luc chay `nap_that.py`. ⇒ Tu kho ⛔ khong the tai lap phep can nay.
    # `GAP-API-03`: muon co cong nay thi phai ghi bon con so vao `fls_run`.
    ("BON_DUONG", "Bon duong can nhau (vao = so + loai + rong + trung)",
     "`rong` va `trung` ⛔ khong duoc luu o bang nao — chung chi in ra luc chay"
     " `nap_that.py` roi mat. Tu kho ⛔ khong tai lap duoc phep can (`GAP-API-03`)"),
)


# ── cổng đọc từ TỆP ĐO (ngoài kho) — ISP 3.1.2 · Step 7 · CG1 · `WO-101` ─────────────────
#
# ⭐ Hai cổng HD1 *(AP v3.1.2 §5.3.1 HD1 ★ · §5.3.2 AC10)* ⛔ đọc được từ một câu SQL: số của
#   chúng là phép chạy MÃ FLS lên ẢNH ĐÓNG BĂNG của sổ AS-IS (`tools/do_voi_so_luong.py` — cổng
#   `mong` riêng của nó, lệch ⇒ ⛔ ghi tệp). Cổng ở đây chỉ ĐỌC tệp đo ấy.
#
# ⛔⛔ Đường dẫn tệp đo TRUYỀN VÀO (`tep_do`) — y khuôn kết nối kho (hợp đồng tầng 7 của
#   `.importlinter`): `tools/chay_cua.py` → `cua.dung_may(tep_do=…)` → `YeuCau.tep_do` → đây.
#   ⛔ Mặc định nào ở `fls/`: một đường gõ cứng là một cổng TỰ CHỌN "đo bản nào" — và một bài
#   thử truyền tệp khác sẽ ⛔ bao giờ biết tuyến có đọc tệp ấy hay không.
#
# ⛔ CG1 ⛔ tự tính lại luật kỳ (`WO-101` §Hợp đồng với H2): `HD1_THANG` chỉ ĐỌC
#   `dat_hd1.so_ky_dat` · `mau_so.so_ky` · `theo_ky[k].dat` · `theo_ky[k].thieu` · `ky_dat`
#   (+ `nguon.so_dong_bang` = ngày ảnh). Luật phán kỳ là của H2 — vòng sửa `H2-R1-01` đổi LUẬT
#   ⛔ đổi HÌNH, nên cổng này ⛔ phải sửa theo. Nhưng ⛔ tin MÙ: một tệp TỰ MÂU THUẪN *(số đếm ≠
#   danh sách)* hay SAI KIỂU ⇒ `dat=None` kèm lý do (Đ5: phép ⛔ đo được là ĐỎ, ⛔ "không thấy lệch").
#
# ⚠⚠ Đ4 — `FINAL` đếm Ô GÌ. `tong.o_parity_khop / tong.o_parity` = ô Final FLS tính lại
#   (`final_rule.tinh_final`) khớp Final AS-IS, trên 7 khối × các dòng GIỮ sau tự soi
#   (`tu_soi.soi_mot_dong`) — ⛔ trên MỌI dòng sổ. Đo lại 16/11 bằng script độc lập đọc thẳng
#   `tests/fixture/itl_ledge_adjustment.json` *(⛔ qua tool)*: **69.510/69.510** = 7 × **9.930**
#   dòng giữ *(9.967 dòng sổ − **37** tự soi loại, cả 37 ở 2026-07; ô lỗi Sheets 0)*; CÙNG phép
#   trên MỌI dòng: **69.706/69.769** *(= `KQ-092` đo (b))*. Hai mẫu số, hai con số, cùng "Final"
#   ⇒ nhãn đi CÙNG con số trong `da_do`, phần bị bỏ khỏi mẫu số NÓI RA trong `ly_do`.
_TEN_FINAL = "Luat Final tai hien tung o"
_TEN_HD1 = ("HD1 theo tháng: dòng 1-1 + ô Final 100 %, hoặc mỗi lệch có tên lý do"
            " và owner ký")


class _TepDoHong(ValueError):
    """Tệp đo đọc được mà ⛔ dùng được — mang MỘT câu lý do, ⛔ vết ngăn xếp."""


def _vn(n: int) -> str:
    """Số kiểu tài liệu (`69.510`). ⛔ Chỉ đổi dấu trên CON SỐ, ⛔ trên câu đã ghép —
    bài học `tools/don_ly_do_sai.vn`: quét cả câu thì ăn luôn dấu phẩy của câu văn."""
    return f"{n:,}".replace(",", ".")


def _dem(khoi: dict, ten: str, *, vang_la_0: bool = False) -> int:
    """Một số ĐẾM của tệp đo: `int` ≥ 0. ⛔ `bool` (`True` là `1` trong Python) · chuỗi · âm.

    `vang_la_0` CHỈ cho khối `tong`: tool dựng nó bằng `dict(Counter)` — khoá đếm chỉ sinh ra
    khi > 0, nên VẮNG đúng nghĩa là `0` của tool *(và `0` ô thì cổng ra "chưa đo được", Đ3)*.
    """
    v = khoi.get(ten)
    if v is None and vang_la_0:
        return 0
    if type(v) is not int or v < 0:
        raise _TepDoHong(f"`{ten}` = {v!r} ⛔ phải một số đếm")
    return v


def _doc_tep_do(tep_do) -> tuple[dict | None, str]:
    """`(nội dung, lý do ⛔ dùng được)`.

    ⚠ Lý do đi ra HTTP *(`GET /gates`)* ⇒ chỉ TÊN tệp, ⛔ đường dẫn: một đường dẫn tuyệt đối là
    một mẩu bản đồ máy — cùng lý do `cua._di` ⛔ trả vết ngăn xếp ra ngoài.
    """
    if tep_do is None:
        return None, ("tệp đo ⛔ được truyền vào (`dung_may(tep_do=…)` · "
                      "`tools/chay_cua.py --tep-do`) ⇒ ⛔ đo được gì")
    p = Path(os.fspath(tep_do))
    try:
        tho = p.read_bytes()
    except FileNotFoundError:
        return None, f"tệp đo vắng: `{p.name}` ⇒ ⛔ đo được gì"
    except OSError as e:
        return None, f"tệp đo `{p.name}` ⛔ đọc được ({type(e).__name__})"
    try:
        d = json.loads(tho.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        return None, f"tệp đo `{p.name}` ⛔ phải JSON UTF-8 ({type(e).__name__})"
    if not isinstance(d, dict):
        return None, f"tệp đo `{p.name}` ⛔ phải một đối tượng JSON"
    return d, ""


def _ngay_anh(d: dict) -> str:
    """ISP §3: *"số là của ảnh 26/08 — `ly_do` ghi ngày ảnh"*. Vắng ⇒ NÓI vắng, ⛔ im."""
    nguon = d.get("nguon")
    n = nguon.get("so_dong_bang") if isinstance(nguon, dict) else None
    if isinstance(n, str) and n.strip():
        return f"số của ảnh sổ đóng băng ngày {n.strip()} (⛔ kho sống)"
    return ("ngày ảnh: ⛔ tệp đo ⛔ ghi (`nguon.so_dong_bang`) — ⛔ biết số này"
            " của lúc nào")


def _cong_final(d: dict, ngay: str) -> Cong:
    t = d.get("tong")
    k = len(BAY_KHOI)
    try:
        if not isinstance(t, dict):
            raise _TepDoHong("thiếu khối `tong`")
        o = _dem(t, "o_parity", vang_la_0=True)
        khop = _dem(t, "o_parity_khop", vang_la_0=True)
        co = _dem(t, "co", vang_la_0=True)
        loai = _dem(t, "loai_tu_soi", vang_la_0=True)
        giu = co - loai
        o_loi = giu * k - o            # ô lỗi Sheets bị bỏ trên các dòng giữ
        # ⛔ tính lại parity — chỉ đòi bốn số ĐẾM của tệp nói cùng một chuyện
        if khop > o or giu < 0 or o_loi < 0:
            raise _TepDoHong(
                f"tự mâu thuẫn: khớp {khop} · ô so {o} · {co} dòng − {loai} tự soi"
                f" loại, × {k} khối")
    except _TepDoHong as e:
        return Cong(ma="FINAL", ten=_TEN_FINAL, dat=None,
                    ly_do=f"tệp đo hỏng ở khối `tong`: {e} · {ngay}")
    if o == 0:
        return Cong(ma="FINAL", ten=_TEN_FINAL, dat=None,
                    ly_do=f"0 ô Final được so ⇒ ⛔ đo được gì (Đ3: 0/0 ⛔ phải"
                          f" 100 %) · {ngay}")
    ly_do = (f"{ngay} · sổ có {_vn(co * k)} ô = {_vn(co)} dòng × {k} khối;"
             f" {_vn(co * k - o)} ô ⛔ vào mẫu số = {_vn(loai)} dòng tự soi loại"
             f" × {k} + {_vn(o_loi)} ô lỗi Sheets")
    if khop != o:
        ly_do = f"{_vn(o - khop)}/{_vn(o)} ô LỆCH · {ly_do}"
    return Cong(
        ma="FINAL", ten=_TEN_FINAL, dat=khop == o,
        da_do=(f"{_vn(khop)}/{_vn(o)} ô (ô Final FLS tính lại = Final AS-IS · {k} khối"
               f" × {_vn(giu)} dòng giữ sau tự soi)"),
        ly_do=ly_do)


def _cap_o(v, ten: str) -> tuple[int, int]:
    """`[khớp, tổng]` ô của MỘT kỳ ở `tu_sinh.theo_ky[k].{ten}` — hai số đếm, khớp ≤ tổng."""
    if (not isinstance(v, list) or len(v) != 2
            or not all(type(x) is int and x >= 0 for x in v) or v[0] > v[1]):
        raise _TepDoHong(f"`tu_sinh.theo_ky[..].{ten}` = {v!r} ⛔ phải `[khớp, tổng]` số đếm")
    return v[0], v[1]


def _ky_tu_sinh(d: dict, ky_cong: set[str]) -> dict[str, bool] | None:
    """`I1-R1-01` — kỳ CÓ ẢNH của `tu_sinh` *(H15, 26 kỳ)* ⇒ `{kỳ: ô+HD khớp 100 %}`; `None` ⇒ tệp
    ⛔ có khối `tu_sinh` *(khoá CG1: tệp chỉ có `dat_hd1` ⇒ mẫu số cũ)*. Khối CÓ mà hỏng / tự mâu
    thuẫn ⇒ `_TepDoHong` (Đ5: ⛔ lặng lẽ rơi về 23)."""
    t = d.get("tu_sinh")
    if t is None:
        return None
    if not isinstance(t, dict) or not isinstance(t.get("theo_ky"), dict):
        raise _TepDoHong("`tu_sinh.theo_ky` ⛔ phải bảng theo kỳ")
    n = _dem(t, "so_ky_co_anh")
    if n != len(t["theo_ky"]):
        raise _TepDoHong(f"tự mâu thuẫn: `tu_sinh.so_ky_co_anh` {n} ≠ {len(t['theo_ky'])} kỳ"
                         f" trong `tu_sinh.theo_ky`")
    if not ky_cong <= set(t["theo_ky"]):
        raise _TepDoHong("tự mâu thuẫn: kỳ của `dat_hd1` ⛔ có ảnh ở `tu_sinh`: "
                         + ", ".join(sorted(ky_cong - set(t["theo_ky"]))))
    ra = {}
    for k, v in t["theo_ky"].items():
        if not isinstance(v, dict):
            raise _TepDoHong(f"`tu_sinh.theo_ky[{k}]` ⛔ phải bảng")
        o, hd = _cap_o(v.get("o"), "o"), _cap_o(v.get("hd"), "hd")
        ra[k] = o[0] == o[1] and hd[0] == hd[1]
    return ra


def _nhan_dt1b(h: dict) -> str:
    """`I1-R1-02` — TÊN nhãn DT1b + số dòng *(`dat_hd1.theo_nhan`)*; ⛔ có nhãn ⇒ NÓI "chưa có
    nhãn DT1b" kèm tên tệp nhãn *(Đ3: ⛔ im như thể không có gì để nói)*."""
    nhan = h.get("theo_nhan")
    if isinstance(nhan, dict) and nhan:
        ds = []
        for ten, v in sorted(nhan.items()):
            if not isinstance(v, dict) or type(v.get("so_dong")) is not int:
                raise _TepDoHong(f"`theo_nhan[{ten}].so_dong` ⛔ phải một số đếm")
            ds.append(f"{ten} {_vn(v['so_dong'])} dòng ({'đã ký' if v.get('da_ky') else 'chưa ký'})")
        return "nhãn DT1b: " + " · ".join(ds)
    tn = h.get("tep_nhan")
    ten = tn.get("duong") if isinstance(tn, dict) else None
    return (f"chưa có nhãn DT1b (tệp nhãn {ten if isinstance(ten, str) else '⛔ khai'}"
            f" {'có nhưng 0 nhãn' if isinstance(tn, dict) and tn.get('co') else 'VẮNG'})")


def _cong_hd1(d: dict, ngay: str) -> Cong:
    h = d.get("dat_hd1")
    try:
        if not isinstance(h, dict):
            raise _TepDoHong("thiếu khối `dat_hd1` (H2 · `tools/do_voi_so_luong.py --ghi`)")
        ms = h.get("mau_so")
        if not isinstance(ms, dict):
            raise _TepDoHong("thiếu `mau_so`")
        so_ky = _dem(ms, "so_ky")
        so_dat = _dem(h, "so_ky_dat")
        ky_dat, theo_ky = h.get("ky_dat"), h.get("theo_ky")
        if not isinstance(ky_dat, list) or not all(isinstance(x, str) for x in ky_dat):
            raise _TepDoHong("`ky_dat` ⛔ phải danh sách kỳ")
        if not isinstance(theo_ky, dict):
            raise _TepDoHong("`theo_ky` ⛔ phải bảng theo kỳ")
        ky: dict[str, tuple[bool, int, int]] = {}
        for x, v in theo_ky.items():
            if not isinstance(v, dict) or type(v.get("dat")) is not bool:
                raise _TepDoHong(f"`theo_ky[{x}].dat` ⛔ phải true/false")
            ky[x] = (v["dat"], _dem(v, "thieu"), _dem(v, "co_nhan") if "co_nhan" in v else 0)
        # ⛔ tính lại luật kỳ — chỉ đòi các phần ĐẾM của khối nói cùng một chuyện
        dat_ky = {x for x, (dat, _n, _c) in ky.items() if dat}
        if len(ky) != so_ky:
            raise _TepDoHong(f"tự mâu thuẫn: `mau_so.so_ky` {so_ky} ≠ {len(ky)} kỳ"
                             f" trong `theo_ky`")
        if (so_dat != len(ky_dat) or len(set(ky_dat)) != len(ky_dat)
                or set(ky_dat) != dat_ky):
            raise _TepDoHong(f"tự mâu thuẫn: `so_ky_dat` {so_dat} · `ky_dat`"
                             f" {len(ky_dat)} kỳ · `theo_ky` {len(dat_ky)} kỳ đạt")
        anh = _ky_tu_sinh(d, set(ky))
        nhan_ly_do = _nhan_dt1b(h)
    except _TepDoHong as e:
        return Cong(ma="HD1_THANG", ten=_TEN_HD1, dat=None,
                    ly_do=f"tệp đo hỏng ở khối `dat_hd1`/`tu_sinh`: {e} · {ngay}")
    if so_ky == 0:
        return Cong(ma="HD1_THANG", ten=_TEN_HD1, dat=None,
                    ly_do=f"0 kỳ trong mẫu số ⇒ ⛔ đo được gì (Đ3) · {ngay}")
    # Kỳ đỏ theo thời gian, mỗi kỳ kèm SỐ DÒNG THIẾU *(dòng sổ ⛔ ghép 1-1)* và, nếu có, số dòng
    # mang nhãn DT1b. Một kỳ đỏ với 0 dòng thiếu *(đỏ ở vế ô — sau `H2-R1-01` là có thể)* VẪN
    # được kể tên: ⛔ lọc theo `thieu`.
    do_ = sorted((x, n, c) for x, (dat, n, c) in ky.items() if not dat)
    phan = []
    if do_:
        phan.append(f"kỳ đỏ {len(do_)}/{so_ky} — kỳ: số dòng thiếu (sổ ⛔ ghép 1-1) — "
                    + " · ".join(f"{x}: {n}" + (f" ({c} có nhãn)" if c else "") for x, n, c in do_)
                    + f" (Σ {_vn(sum(n for _x, n, _c in do_))} dòng)")
        phan.append(nhan_ly_do)
    so_anh, da_do = so_ky, f"{so_dat}/{so_ky} kỳ đạt"
    dat = so_dat == so_ky
    if anh is not None:
        # ⭐ `I1-R1-01` (orchestrator): cổng phán MỌI kỳ có ảnh. Kỳ chỉ-ở-`tu_sinh` ⛔ có vế dòng
        # ghép 1-1 ⇒ `khong_do_duoc` CÓ TÊN vế ấy: ⛔ tính đạt, ⛔ bỏ khỏi mẫu số im lặng.
        so_anh = len(anh)
        khong = sorted(set(anh) - set(ky))
        o_lech = [k for k in khong if not anh[k]]
        da_do = f"{so_dat} kỳ đạt / {so_ky} kỳ đo được / {so_anh} kỳ có ảnh"
        if khong:
            phan.append(f"{len(khong)}/{so_anh} kỳ ⛔ đo được vế dòng ghép 1-1 (`tu_sinh` chỉ có ô·HD·MID):"
                        f" {' · '.join(khong)}")
        if o_lech:
            phan.append(f"{len(o_lech)} kỳ trong đó ô lệch: {' · '.join(o_lech)}")
        dat = False if (so_dat < so_ky or o_lech) else (None if khong else True)
    phan += [ngay, "⛔ gồm chế độ tự sinh (H15) — luật kỳ do H2 phán, cổng này chỉ"
                   " đọc `dat_hd1` + `tu_sinh`"]
    return Cong(ma="HD1_THANG", ten=_TEN_HD1, dat=dat, da_do=da_do, ly_do=" · ".join(phan))


def doc_cong_tep_do(tep_do) -> list[Cong]:
    """`[FINAL, HD1_THANG]` đọc từ tệp đo `tep_do` *(`None` / vắng / hỏng ⇒ cả hai `dat=None`
    kèm lý do)*. Hàm thuần — ⛔ chạm kho; hai cổng hai khối, hỏng khối này ⛔ kéo cổng kia."""
    d, ly = _doc_tep_do(tep_do)
    return doc_cong_tep_do_dict(d, ly)


def doc_cong_tep_do_dict(d: dict | None, ly: str = "") -> list[Cong]:
    """`[FINAL, HD1_THANG]` từ NỘI DUNG tệp đo đã đọc *(`WO-387`: cùng hàm cho tệp đóng băng LẪN khối `HD1` của
    một lần chạy chuỗi trong kho — ⛔ hai luật đọc)*. `d=None` ⇒ cả hai `dat=None` với lý do `ly`."""
    if d is None:
        return [Cong(ma="FINAL", ten=_TEN_FINAL, dat=None, ly_do=ly),
                Cong(ma="HD1_THANG", ten=_TEN_HD1, dat=None, ly_do=ly)]
    ngay = _ngay_anh(d)
    return [_cong_final(d, ngay), _cong_hd1(d, ngay)]


# ── cổng HD2 theo gói — ISP 3.1.2 · Step 30 · CG2 · `WO-208` ──────────────────────────────────
#
# ⭐ Đọc `hd2_cong.json` (ghi bởi `tools/do_hd2.py --goi … --ghi`; khuôn CG1: đường dẫn TRUYỀN VÀO
#   `tep_hd2`, ⛔ mặc định ở `fls/`). Mỗi gói là MỘT khối: `WP-C2` nằm ở cấp CAO NHẤT của tệp
#   (khoá `goi`), gói con (`WP-C3a` · `WP-C3b` · về sau `WP-C3c` · `WP-C4a`…) là khoá lồng tên gói.
#
# ⭐ Cổng = HỢP của (a) bốn gói cha KHAI SẴN `_GOI_CHA_KHAI_SAN` — luôn có mặt, chưa đo ⇒ `dat=None`
#   — và (b) mọi gói có trong tệp khớp `WP-C<số>[chữ thường]`. Gói con mới tự hiện, ⛔ sửa mã.
#   Cha gộp con (cộng cả khối riêng của cha nếu có — `WP-C2`): một phần `False` ⇒ `False`
#   (⛔ bị `None` che); còn phần `None` ⇒ `None`; còn lại `True`. Không phần nào ⇒ `None`.
#
# ⚠ Đ4 — số đếm gì: cổng LÁ (gói đo được) đếm Ô đáp án khớp (`khop/tong_o`); cổng CHA có con đếm GÓI
#   CON đạt (+ Σ ô của các con đã đo); số cổng của tuyến = 4 cha + số gói con có trong tệp.
# ⛔ ⛔ tin mù (Đ3 · Đ5): `dat=true` mà thiếu `khop`/`tong_o`, `tong_o=0`, `khop≠tong_o`, `goi`≠khoá,
#   `lat_bo` sai kiểu ⇒ `None` kèm lý do. `lat_bo > 0` (lát bị bỏ — có lỗ trong phép đo) ⇒ `False`.
_GOI_CHA_KHAI_SAN = ("WP-C2", "WP-C3", "WP-C4", "WP-C5")
_MAU_GOI = re.compile(r"WP-C(\d+)([a-z]*)")
_LOI_LAT_VANG = "lat_bo vắng ⇒ coi 0 (phép đo HD2 ⛔ cắt lát)"


def _ma_hd2(goi: str) -> str:
    return "HD2_" + goi.upper().replace("-", "_")


def _ten_hd2(goi: str) -> str:
    return f"HD2 {goi}: parity ô đáp án"


def _doc_hd2(tep_hd2) -> tuple[dict | None, str]:
    if tep_hd2 is None:
        return None, ("tệp cổng HD2 ⛔ được truyền vào (`dung_may(tep_hd2=…)` · "
                      "`tools/chay_cua.py --tep-hd2`) ⇒ ⛔ đo được gì")
    p = Path(os.fspath(tep_hd2))
    try:
        d = json.loads(p.read_bytes().decode("utf-8"))
    except FileNotFoundError:
        return None, f"tệp cổng HD2 vắng: `{p.name}` ⇒ ⛔ đo được gì"
    except OSError as e:
        return None, f"tệp cổng HD2 `{p.name}` ⛔ đọc được ({type(e).__name__})"
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        return None, f"tệp cổng HD2 `{p.name}` ⛔ phải JSON UTF-8 ({type(e).__name__})"
    if not isinstance(d, dict):
        return None, f"tệp cổng HD2 `{p.name}` ⛔ phải một đối tượng JSON"
    return d, ""


def _goi_la(goi: str, b: dict, ten: str) -> Cong:
    """Một gói đo được ⇒ một cổng LÁ. Hỏng/mâu thuẫn ⇒ `None` có lý do, ⛔ nổ."""
    ma, tn = _ma_hd2(goi), _ten_hd2(goi)

    def chua(ly: str, nguon: str = "") -> Cong:
        return Cong(ma=ma, ten=tn, dat=None, lat_bo_nguon=nguon,
                    ly_do=f"tệp `{ten}` hỏng ở gói {goi}: {ly}")

    if not isinstance(b, dict):                          # CG2-R1-02: khối mang KIỂU HỎNG
        return chua(f"khối `{goi}` kiểu {type(b).__name__} ⛔ phải đối tượng JSON")

    if b.get("goi") != goi:
        return chua(f"`goi` = {b.get('goi')!r} ⛔ khớp khoá `{goi}`")
    dat = b.get("dat")
    # ⭐ `H14-R1-01` (KQ-313, Đ3 · Đ5): khoá THÊM `khong_do_duoc` = danh sách CÓ TÊN các đáp án ô so = 0 *(DỪNG chưa ký)*.
    #   `dat=null` + danh sách ⛔ rỗng ⇒ cổng `None` NÓI THẲNG từng đáp án *(⛔ "tệp hỏng")*; `dat=true` mà danh sách ⛔
    #   rỗng ⇒ tự mâu thuẫn ⇒ `None`. Vắng ⇒ [] *(gói cũ)*. `phu_mot_phan` *(tuỳ chọn)* = câu độ phủ, chỉ IN.
    kdd = b.get("khong_do_duoc", [])
    phu = b.get("phu_mot_phan", [])
    ky = b.get("dung_co_ky", [])      # H14 (23/11): đáp án DỪNG ĐÃ có chữ ký chủ — IN ở chuỗi cổng, ⛔ biến mất im lặng
    for k, v in (("khong_do_duoc", kdd), ("phu_mot_phan", phu), ("dung_co_ky", ky)):
        if not isinstance(v, list) or not all(isinstance(x, str) and x for x in v):
            return chua(f"`{k}` = {v!r} ⛔ phải danh sách chuỗi")
    if dat is True and kdd:
        return chua(f"`dat=true` mà {len(kdd)} đáp án ⛔ đo được (`khong_do_duoc`) ⇒ tự mâu thuẫn")
    if dat is None and not kdd:
        return chua("`dat` = None ⛔ phải bool (chưa có phán quyết)")
    if type(dat) is not bool and dat is not None:
        return chua(f"`dat` = {dat!r} ⛔ phải bool (chưa có phán quyết)")
    # ⭐ CG2-R1-01: `do_hd2.py` ⛔ cắt lát ⇒ khoá `lat_bo` VẮNG ở tệp thật (0 lần). Vắng ⇒ coi 0 NHƯNG
    #   cổng NÓI THẲNG (`da_do` + `lat_bo_nguon="vang"`), ⛔ `true` im lặng. Có khoá mà ⛔ phải số ≥ 0 ⇒ null.
    nguon = "khai" if "lat_bo" in b else "vang"
    lat = b.get("lat_bo", 0)
    if type(lat) is not int or lat < 0:
        return chua(f"`lat_bo` = {lat!r} ⛔ phải số đếm ≥ 0", "sai_kieu")
    o, khop = b.get("tong_o"), b.get("khop")
    co_dem = type(o) is int and type(khop) is int
    if co_dem and (o < 0 or khop < 0 or khop > o):
        return chua(f"tự mâu thuẫn: khớp {khop} · ô so {o}")
    # ⭐ ITE-R1-01: hai khoá THÊM, vắng ⇒ 0 (gói cũ ⛔ khai lệch); có mà ⛔ số nguyên ≥ 0 ⇒ null có tên.
    sl = {}
    for k in ("lech_co_chu_dich", "mong_lech_co_chu_dich"):
        sl[k] = b.get(k, 0)
        if type(sl[k]) is not int or sl[k] < 0:
            return chua(f"`{k}` = {sl[k]!r} ⛔ phải số đếm ô ≥ 0")
    lech, mong_lech = sl["lech_co_chu_dich"], sl["mong_lech_co_chu_dich"]
    if o == 0 and co_dem:
        return chua("0 ô được so ⇒ ⛔ đo được gì (Đ3: 0/0 ⛔ phải 100 %)")
    # ⭐ H7-R1-02 (KQ-247, Đ4): ba khoá THÊM tách ô CÓ SỐ khỏi ô `0 = 0` — vắng cả ba ⇒ như cũ; có thì phải
    #   số nguyên ≥ 0 và `khop_co_so + o_0_0 = khop` · `o_co_so + o_0_0 = tong_o` ⇒ lệch ⇒ `null` có tên.
    tach = {k: b.get(k) for k in ("o_co_so", "khop_co_so", "o_0_0") if k in b}
    ct = ""
    if tach:
        if len(tach) != 3 or any(type(v) is not int or v < 0 for v in tach.values()):
            return chua(f"`o_co_so`/`khop_co_so`/`o_0_0` phải khai CẢ BA, số đếm ô ≥ 0: {tach!r}")
        if co_dem and (tach["khop_co_so"] + tach["o_0_0"] != khop or tach["o_co_so"] + tach["o_0_0"] != o):
            return chua(f"nhãn ô tự mâu thuẫn: khớp có số {tach['khop_co_so']} + 0=0 {tach['o_0_0']} ≠ khớp {khop} "
                        f"· có số {tach['o_co_so']} + 0=0 ≠ ô so {o}")
        ct = (f" [khớp thật {tach['khop_co_so']}/{tach['o_co_so']} ô có số · {tach['o_0_0']} ô 0 = 0]")
    ly = [str(x) for x in (b.get("ly_do") or []) if isinstance(x, str)]
    cum_lech = f"{ct} + {lech} lệch có chủ đích" if lech else ct          # Đ4: nói thẳng ở chỗ in
    vang = f" · {_LOI_LAT_VANG}" if nguon == "vang" else ""
    if dat is None and lat == 0:                         # H14-R1-01: ⛔ đo được CÓ TÊN — ⛔ true, ⛔ "hỏng"
        if not co_dem:
            return chua("`dat=null` mà ⛔ khai `khop`/`tong_o`")
        return Cong(ma=ma, ten=tn, dat=None, lat_bo_nguon=nguon, lech_co_chu_dich=lech,
                    da_do=f"{khop}/{o} ô đáp án khớp{cum_lech} (gói {goi}){vang}",
                    ly_do=f"{len(kdd)} đáp án ô so = 0 ⇒ ⛔ đo được: " + " · ".join(kdd)
                          + "".join(f" · độ phủ {x}" for x in phu))
    if lat > 0:
        ly.insert(0, f"{lat} lát bị bỏ ⇒ có lỗ trong phép đo, ⛔ kết luận cho CẢ SỐ")
    if lat > 0 or not dat:
        if co_dem and khop + lech != o:
            ly.append(f"{o - khop - lech}/{o} ô LỆCH")
        return Cong(ma=ma, ten=tn, dat=False,
                    da_do=(f"{khop}/{o} ô đáp án khớp{cum_lech}" if co_dem else "") + vang,
                    lat_bo_nguon=nguon, lech_co_chu_dich=lech,
                    ly_do=" · ".join(ly) or f"gói {goi} `dat=false` (tệp ⛔ ghi lý do)")
    if not co_dem:
        return chua("`dat=true` mà ⛔ khai `khop`/`tong_o` ⇒ ⛔ biết đã đo gì")
    if khop + lech != o:
        return chua(f"`dat=true` mà khớp {khop} + lệch có chủ đích {lech} ≠ ô so {o}")
    if lech != mong_lech:                          # Đ5: lệch có chủ đích phải KHỚP khai trước, hai chiều
        return Cong(ma=ma, ten=tn, dat=False, lat_bo_nguon=nguon, lech_co_chu_dich=lech,
                    da_do=f"{khop}/{o} ô đáp án khớp{cum_lech}{vang}",
                    ly_do=f"lệch có chủ đích {lech} ≠ mong {mong_lech} (`mong_lech_co_chu_dich`) ⇒ ⛔ đã khai trước")
    return Cong(ma=ma, ten=tn, dat=True, lat_bo_nguon=nguon, lech_co_chu_dich=lech,
                da_do=f"{khop}/{o} ô đáp án khớp{cum_lech} (gói {goi}){vang}"
                      + "".join(f" · {x}" for x in ky) + "".join(f" · độ phủ {x}" for x in phu))


def _nguon_cha(phan) -> str:
    """Nguồn `lat_bo` của cha: có phần nào còn "vang" ⇒ "vang" (⛔ cha xanh hơn con); ⛔ thì "khai"."""
    ng = {c.lat_bo_nguon for _, c, _ in phan}
    return "vang" if "vang" in ng else "sai_kieu" if "sai_kieu" in ng else "khai" if "khai" in ng else ""


def _goi_cha(goi: str, phan: list[tuple[str, Cong, dict | None]]) -> Cong:
    """Cha gộp các phần (con và/hoặc khối riêng). `phan` = (tên gói, cổng lá, khối)."""
    ma, tn = _ma_hd2(goi), _ten_hd2(goi)
    if not phan:
        return Cong(ma=ma, ten=tn, dat=None,
                    ly_do=f"chưa đo: tệp ⛔ có gói nào của {goi} (⛔ 0 lệch)")
    nguon = _nguon_cha(phan)
    sai = [(g, c) for g, c, _ in phan if c.dat is False]
    chua = [(g, c) for g, c, _ in phan if c.dat is None]
    lech_cha = sum(c.lech_co_chu_dich for _, c, _ in phan)
    if sai:
        return Cong(ma=ma, ten=tn, dat=False, lat_bo_nguon=nguon, lech_co_chu_dich=lech_cha,
                    ly_do=" | ".join(f"{g}: {c.ly_do}" for g, c in sai)
                    + ("".join(f" | {g}: chưa đo ({c.ly_do})" for g, c in chua)))
    if chua:
        return Cong(ma=ma, ten=tn, dat=None, lat_bo_nguon=nguon, lech_co_chu_dich=lech_cha,
                    ly_do=" | ".join(f"{g}: {c.ly_do}" for g, c in chua))
    tong = sum(b["tong_o"] for _, _, b in phan)
    nguon = _nguon_cha(phan)
    lech = sum(c.lech_co_chu_dich for _, c, _ in phan)
    return Cong(ma=ma, ten=tn, dat=True, lat_bo_nguon=nguon, lech_co_chu_dich=lech,
                da_do=f"{len(phan)}/{len(phan)} gói con đạt ({' · '.join(g for g, _, _ in phan)})"
                      f" · Σ {tong - lech}/{tong} ô đáp án khớp"
                      + (f" + {lech} lệch có chủ đích" if lech else "")
                      + (f" · {_LOI_LAT_VANG}" if nguon == "vang" else ""))


def doc_cong_hd2(tep_hd2) -> list[Cong]:
    """Cổng HD2 theo gói từ `hd2_cong.json` *(cách gộp: xem khối chú thích phía trên)*.

    Tệp vắng/hỏng ⇒ chỉ 4 cha khai sẵn, cả 4 `dat=None` kèm lý do có TÊN tệp (⛔ đường dẫn).
    Hàm thuần — ⛔ chạm kho.
    """
    d, ly = _doc_hd2(tep_hd2)
    return doc_cong_hd2_dict(d, Path(os.fspath(tep_hd2)).name if tep_hd2 is not None else "", ly)


def doc_cong_hd2_dict(d: dict | None, ten: str, ly: str = "") -> list[Cong]:
    """Cổng HD2 từ NỘI DUNG khuôn `hd2_cong.json` *(`WO-387`: tệp đóng băng HOẶC khối dựng lại từ `fls_chuoi_cong`
    — cùng một luật gộp)*. `ten` = tên nguồn in trong lý do hỏng. `d=None` ⇒ 4 cha `dat=None` với lý do `ly`."""
    if d is None:
        return [Cong(ma=_ma_hd2(g), ten=_ten_hd2(g), dat=None, ly_do=ly)
                for g in _GOI_CHA_KHAI_SAN]
    goi_co: dict[str, dict] = {}                         # tên gói → khối
    g0 = d.get("goi")
    if isinstance(g0, str) and _MAU_GOI.fullmatch(g0):
        goi_co[g0] = d                                   # khối riêng ở cấp cao nhất
    for k, v in d.items():
        if _MAU_GOI.fullmatch(k):                        # CG2-R1-02: ⛔ lọc theo kiểu — khối hỏng
            goi_co[k] = v                                #   vẫn HIỆN (`_goi_la` ⇒ null + lý do)
    la = {g: _goi_la(g, b, ten) for g, b in goi_co.items()}
    cha_so = lambda g: int(_MAU_GOI.fullmatch(g).group(1))   # noqa: E731
    cha = {f"WP-C{cha_so(g)}" for g in goi_co} | set(_GOI_CHA_KHAI_SAN)
    ra: list[Cong] = []
    for c in sorted(cha, key=cha_so):
        con = sorted(g for g in goi_co if cha_so(g) == cha_so(c) and g != c)
        rieng = [c] if c in goi_co else []
        if rieng and not con:
            ra.append(la[c])                             # cha chỉ có khối riêng = chính cổng lá
            continue
        ra.append(_goi_cha(c, [(g, la[g], goi_co[g]) for g in rieng + con]))
        ra += [la[g] for g in con]
    return ra


def nguon_cong_hd(conn, tep_do, tep_hd2) -> dict[str, Any]:
    """Nguồn số của các cổng HD1/HD2 *(`WO-387` · AC-1)* — khối `nguon_so` của `GET /gates` (THÊM, hợp đồng cũ giữ).

    `{"loai": "kho", "ma_lan_chay", "xong", "ngon_ma", "nguoi_chay", "noi_chay", "so_goi", "so_goi_dat", "dau_vao",
    "so_dong_itl", "nhan"}` khi kho có ≥ 1 lần chạy chuỗi *(`dau_vao` = nguồn ĐẦU VÀO của số, ⛔ phải sổ · `so_dong_itl` =
    số dòng `fls_itl` lúc đọc, `None` khi bảng vắng — `CHUOI-R1-02`)*; ⛔ thì `{"loai": "tep", "tep_do", "tep_hd2", "nhan": "… số đóng băng repo"}`."""
    return cong_hd(conn, tep_do, tep_hd2)[1]


def _ten_tep(t) -> str:
    return Path(os.fspath(t)).name if t is not None else "(⛔ truyền)"


#: ⭐ `CHUOI-R1-02` (KQ-389, Đ4) — ĐẦU VÀO thật của số HD1/HD2/DR3 mà chuỗi tính: ảnh đóng băng `tests/fixture/**` + config
#: `IX.*` trong kho. R1 đo (Đ1, `tools/`): **0/11** tệp `tools/do_hd2*.py` nhắc `fls_itl`; `do_voi_so_luong.py` ⛔ đọc kho ⇒
#: nạp sổ ở bước 05 ⛔ đổi số HD2. "Kho" ở nhãn chỉ là nơi LƯU kết quả. Khi BA nối engine với kho sống (`CHUOI-D-08`) ⇒ đổi.
DAU_VAO_KHO = "ảnh đóng băng + config kho, ⛔ sổ ITL đã nạp"


def _dem_so_itl(conn) -> int | None:
    """Số dòng `fls_itl` trong kho lúc đọc; bảng vắng ⇒ `None` (⛔ đoán 0 — Đ3: mẫu số 0 là KẾT QUẢ, ⛔ nền)."""
    with conn.cursor() as cur:
        cur.execute("SELECT to_regclass('fls_itl') IS NOT NULL")
        if not cur.fetchone()[0]:
            return None
        cur.execute("SELECT count(*) FROM fls_itl")
        return int(cur.fetchone()[0])


def cong_hd(conn, tep_do, tep_hd2) -> tuple[list[Cong], dict[str, Any]]:
    """`(cổng HD1 + HD2, nguồn)` — lần chạy chuỗi MỚI NHẤT trong kho nếu có, ⛔ thì tệp *(`WO-387`)*.

    ⛔⛔ ⛔ trộn hai nguồn trong một lần đọc: kho có lần ⇒ CẢ HD1 lẫn HD2 từ lần ấy *(lần thiếu khối `HD1` ⇒ hai cổng
    HD1 `dat=None` CÓ TÊN, ⛔ lặng lẽ lấy tệp)*. Ghép số của hai thời điểm dưới một nhãn là một con số ⛔ ai chạy."""
    lan = kqc.doc_lan_moi_nhat(conn)
    if lan is None:
        nhan = (f"tệp `{_ten_tep(tep_hd2)}` + `{_ten_tep(tep_do)}` — số đóng băng repo "
                f"(kho chưa có lần chạy chuỗi nào)")
        ra = doc_cong_tep_do(tep_do) + doc_cong_hd2(tep_hd2)
        ng = {"loai": "tep", "tep_do": _ten_tep(tep_do), "tep_hd2": _ten_tep(tep_hd2), "nhan": nhan}
    else:
        n_itl = _dem_so_itl(conn)                        # Đ3: sổ rỗng là KẾT QUẢ in ra, ⛔ lặng
        so_itl = "⛔ đọc được" if n_itl is None else f"{n_itl} dòng" + (" (RỖNG)" if n_itl == 0 else "")
        nhan = (f"kết quả chạy chuỗi lưu ở kho: lần {lan.ma_lan_chay} lúc {lan.xong_chu} · đầu vào của số: {DAU_VAO_KHO}"
                f" · sổ ITL trong kho: {so_itl}")
        ten = f"kho lần {lan.ma_lan_chay}"
        ra = (doc_cong_tep_do_dict(lan.hd1, f"lần {lan.ma_lan_chay} ⛔ có khối HD1 ⇒ ⛔ đo được gì")
              + doc_cong_hd2_dict(lan.hd2, ten, f"lần {lan.ma_lan_chay} ⛔ có khối HD2 nào ⇒ ⛔ đo được gì"))
        ng = {"loai": "kho", "ma_lan_chay": lan.ma_lan_chay, "xong": lan.xong_chu, "ngon_ma": lan.ngon_ma,
              "nguoi_chay": lan.nguoi_chay, "noi_chay": lan.noi_chay, "so_goi": lan.so_goi,
              "so_goi_dat": lan.so_goi_dat, "dau_vao": DAU_VAO_KHO, "so_dong_itl": n_itl, "nhan": nhan}
    return [replace(c, nguon_so=nhan) for c in ra], ng


def doc_cong(conn, pv: PhamVi, tep_do: str | os.PathLike | None = None,
             tep_hd2: str | os.PathLike | None = None) -> list[Cong]:
    """Danh sách cổng — xem `doc_cong_va_nguon` (hàm này bỏ khối nguồn; chữ ký cũ giữ cho người gọi cũ)."""
    return doc_cong_va_nguon(conn, pv, tep_do, tep_hd2)[0]


def doc_cong_va_nguon(conn, pv: PhamVi, tep_do: str | os.PathLike | None = None,
                      tep_hd2: str | os.PathLike | None = None) -> tuple[list[Cong], dict[str, Any]]:
    """Cac cong doc duoc tu kho, cong bon cong ke toan khai la **chua do duoc**.

    ⛔ Ham nay ⛔ khong bao gio tra danh sach toan xanh: bon cong `_CHUA_DO_DUOC`
    luon co mat voi `dat=None`. Mot man hinh *"4/4 cong xanh"* trong khi bon
    cong ke toan chua he do la con so noi doi tho nhat cua ca he.

    ⭐ CG1 (`WO-101`): `tep_do` = đường dẫn tệp đo của hai cổng HD1 (`FINAL` · `HD1_THANG`,
    xem `doc_cong_tep_do`) — TRUYỀN VÀO như `conn`, ⛔ mặc định. `None` ⇒ hai cổng ấy
    `dat=None`, nên `chua_do_duoc` của tuyến tăng ĐÚNG 2 so với lúc tệp đọc được.
    """
    from fls.repo import kho_sach

    ra: list[Cong] = []

    # ⓐ kho sach — cong nay dung tren KHO DANG MO, khong theo pham vi
    px = kho_sach.kiem(conn)
    if px.da_do:
        ra.append(Cong(ma="KHO_SACH", ten="Kho chi chua dong lan nap that",
                       dat=px.dat, da_do=" · ".join(px.da_do),
                       ly_do=" | ".join(px.ly_do)))
    else:
        ra.append(Cong(
            ma="KHO_SACH", ten="Kho chi chua dong lan nap that", dat=None,
            ly_do="khong dem duoc bang nao — ⛔ khong do duoc gi thi khong "
                  "phai 'sach'"))

    # ⓑ Σ moi noi = tien dong bank (`kiem_tong_moi_noi`, nhung tren KHO)
    dk, ts = pv.dieu_kien("i.run_id")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT count(*)::int AS so_dong,"
            " count(*) FILTER (WHERE z.s <> z.t)::int AS lech,"
            " COALESCE(SUM(abs(z.s - z.t)), 0) AS tong_lech FROM ("
            "  SELECT l.itl_id, SUM(l.amount) AS s,"
            "         MAX(COALESCE(i.ps_no,0)+COALESCE(i.ps_co,0)) AS t"
            # ⚠ Do tren `fls_moi_noi`: mot dong da bo HET moi noi thi ⛔ khong
            # con trong khung xem ⇒ tu roi khoi phep do (dung — no khong con
            # moi noi nao de can). Do tren `fls_pm_link` thi mot dong vua go
            # van bi cong nay do va bao **DAT** — mot cai xanh GIA.
            "  FROM fls_moi_noi l JOIN fls_itl i USING (itl_id)"
            f"  WHERE {dk} GROUP BY l.itl_id) z", ts)
        d = _dong(cur)[0]
    if d["so_dong"] == 0:
        ra.append(Cong(ma="SIGMA_MOI_NOI", ten="Σ moi noi = tien dong bank",
                       dat=None,
                       ly_do=f"khong co dong nao co moi noi trong {pv.mo_ta()}"
                             f" ⇒ ⛔ khong do duoc gi"))
    else:
        ra.append(Cong(
            ma="SIGMA_MOI_NOI", ten="Σ moi noi = tien dong bank",
            dat=d["lech"] == 0,
            da_do=f"{d['so_dong']} dong co moi noi",
            ly_do=("" if d["lech"] == 0 else
                   f"{d['lech']} dong lech, tong lech {d['tong_lech']}")))

    # ⓒ ⛔⛔ `row_count` cua `fls_run` DEM TU BANG (xem `chay_nap.dong_run`), nen
    # so no voi `count(fls_itl)` la mot **phep so vong tron**: no khong bao gio
    # do duoc gi luc nap. Nhung no **do duoc mot thu khac**: kho co bi doi sau
    # lan nap khong. Voi mot cai so append-only thi con so phai giu nguyen mai
    # mai, nen lech = co ai da doi so bang tay.
    #
    # ⚠ Ban dau toi de cong nay so `row_count` voi `vao_so + loai` roi goi no la
    # *"bon duong can nhau"*. Lan chay that dau tien (27/08) no **DO** — va do
    # la **do GIA**: 10.030 vs 10.030 + 19. Cong thuc tu suy ra tu chu "bon
    # duong" trong tai lieu ma ⛔ khong doc xem cot do THUC SU chua gi.
    # ⛔⛔⛔ **Va cong nay tung DEM SAI BANG — bat 11/09, tren MAN HINH.**
    #
    # ⚠ Ban truoc do `count(fls_itl)` cho **moi** lan nap. Nhung mot lan chup
    #   `PM` ⛔ **khong ghi mot dong nao** vao `fls_itl` — no ghi vao
    #   `fls_pm_line`. ⇒ Moi lan chup PM deu bi cong nay to la *"co ai doi so"*.
    #   Do that: **13/16** lan nap bi bao oan *(`chot 3772 != nay 0`)*, va no
    #   sai nhu the tu lan chup PM dau tien **09/09**.
    #
    # ⛔ Cai hong **⛔ khong phai** con so — no la **cau hoi**: cong hoi *"so co
    #   bi doi khong"* nhung do **mot bang duy nhat**, trong khi `fls_run` chua
    #   **hai lan** ghi vao **hai bang**. Dung lop loi voi `GAP-NAP-01` *(cau
    #   ly do dung cho ca lo)* va voi `su_kien_cho` *(dem ca dong MAY ghi)*:
    #   **mot phep do dung, dat tren mot tap sai**.
    #
    # ⇒ Phan biet bang `fls_chup.lan` — **da khai**, ⛔ khong suy tu hinh chuoi
    #   `run_id`. Do 11/09: `16/16` lan nap deu co `chup_id` ⇒ ⛔ khong lan nao
    #   roi vao nhanh `NULL`. Nhanh `NULL` van giu va van dem `fls_itl`, vi mot
    #   lan nap ⛔ khong biet lan nao la mot lan nap ⛔ khong ai giai thich duoc.
    dkr, tsr = pv.dieu_kien("r.run_id")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT r.run_id, r.row_count, coalesce(c.lan,'?') AS lan,"
            " CASE WHEN c.lan = 'PM'"
            "      THEN (SELECT count(*) FROM fls_pm_line p"
            "             WHERE p.run_id = r.run_id)"
            "      ELSE (SELECT count(*) FROM fls_itl i"
            "             WHERE i.run_id = r.run_id) END::int AS trong_so"
            "  FROM fls_run r LEFT JOIN fls_chup c ON c.chup_id = r.chup_id"
            f" WHERE {dkr} ORDER BY r.started_at DESC", tsr)
        runs = _dong(cur)
    if not runs:
        ra.append(Cong(ma="RUN_DEM_KHOP", ten="So dong moi lan nap khong bi doi",
                       dat=None,
                       ly_do=f"khong co lan nap nao trong {pv.mo_ta()}"))
    else:
        xau = [r for r in runs
               if r["row_count"] is not None
               and r["row_count"] != r["trong_so"]]
        ra.append(Cong(
            ma="RUN_DEM_KHOP", ten="So dong moi lan nap khong bi doi",
            dat=not xau, da_do=f"{len(runs)} lan nap",
            ly_do="; ".join(
                f"{r['run_id']} (lan {r['lan']}): chot {r['row_count']}"
                f" != nay {r['trong_so']}"
                f" — co ai doi so sau khi nap (`INV-I08`)" for r in xau)))

    # ⓓ ⭐ CG1 — hai cổng HD1 đọc từ TỆP ĐO truyền vào (ngoài kho, ⛔ theo phạm vi lần nạp:
    #    số của ẢNH đóng băng, `ly_do` ghi ngày ảnh).
    # ⓔ ⭐ CG2 (`WO-208`) — cổng HD2 theo gói từ `hd2_cong.json` truyền vào.
    # ⭐ `WO-387`: kho có LẦN CHẠY CHUỖI ⇒ ⓓ ⓔ đọc lần MỚI NHẤT từ kho (`fls_chuoi_lan`), ⛔ tệp; ⛔ có ⇒ như cũ.
    #   Mỗi cổng mang `nguon_so` nói thẳng nguồn — xem `nguon_cong_hd`.
    hd, nguon = cong_hd(conn, tep_do, tep_hd2)
    ra += hd

    ra += [Cong(ma=m, ten=t, dat=None, ly_do=l) for m, t, l in _CHUA_DO_DUOC]
    return ra, nguon


def la_chi_doc(conn) -> bool:
    """Ket noi nay co bi PostgreSQL chan ghi khong?

    ⭐ Dung cho cua doc `P4`: no **tu choi chay** neu ket noi con ghi duoc. Mot
    cua doc chi-doc-vi-quy-uoc la mot cua se ghi vao mot ngay nao do. Chinh meo
    nay (`SET default_transaction_read_only = on`) da bat duoc that mot bai test
    dang `CREATE TABLE` len so that ngay 27/08 — no bat o tang kho, ⛔ khong dua
    vao ky luat nguoi viet.
    """
    with conn.cursor() as cur:
        cur.execute("show default_transaction_read_only")
        return cur.fetchone()[0] == "on"
