# -*- coding: utf-8 -*-
"""Lõi CHẠY MỘT THÁNG TỪ 4 TỆP CSV RI — `WO-395` (AC-1 · AC-2 · AC-3).

Hai công cụ dùng chung module này:
    tools/xuat_ri_csv.py   — RI (Gsheet, SA CHỈ-ĐỌC) ⇒ ĐÚNG 4 tệp CSV của tháng (khi chủ chưa có tệp kế toán)
    tools/chay_ri_thang.py — 4 tệp CSV ⇒ kho TẠM ⇒ A1→A4 ⇒ ITL_ADJUST_<tháng>.csv · CCR_<tháng>.csv · BAO_CAO_<tháng>.md

⭐ LƯỢC ĐỒ 4 HỌ — ĐO 30/11 bằng SA chỉ-đọc (CHỈ tên cột + số đếm; ⛔ giá trị). Đ1: đã tìm lược đồ của BA `WO-391`
   (nhánh `…-isp/AP32`) ⇒ nhánh **⛔ có trên origin** 30/11 (`git fetch` ⇒ `couldn't find remote ref`) ⇒ lược đồ dưới
   đây là bản ĐO của Dev, BA đối chiếu khi `WO-391` có.
   · `bank`  = RI `… 1/2 (RAW)` ▸ `Transaction Mapping L1`, hàng 3 = tên cột (38 cột A…AL đo được, 36 ô tên khác rỗng).
     Lấy **27** cột: A…V · Y · AB · AC · AD · AG. ⛔ W·X (trùng TÊN với AB·AC — `Thời điểm …` hai lần; đường PE đo 0 %,
     `fls/oracle/nguon.py` R-ORA-07d) · ⛔ Z·AA (⛔ tên) · ⛔ AE·AF (`File đính kèm: Khác` · `Ghi chú`) · ⛔ AH…AL
     (`MID I DoubleCheck` — phần NGƯỜI). Tháng `2026-09`: **737** hàng có ngày (đo 30/11 = `BG-376` §B).
   · `p100`  = RI ▸ `[Importrange]PM_Unpivot`, hàng 2 = tên cột (28 tên A…AB). Lấy **15**: `Timestamp` + **14** vị trí
     `pm_join.PM_TIEU_DE_MONG_DOI` (CHÍNH hợp đồng chiếu của `doc_bo_ba_hd1.chieu_pm`). ⛔ `Email Address`
     (`PM_COT_RIENG_TU`) · ⛔ `Số tài khoản` · ⛔ `Nội dung giao dịch nhập khi lập lệnh ở bank`. P100 là SỔ lệnh chi mở
     ⇒ tệp tháng = mọi PM line `Timestamp` ≤ cuối tháng (lệnh lập tháng trước được chi tháng này); đo 30/11: 3.909 hàng
     có Timestamp, **106** trong `2026-09`.
   · `h1000` = `H1000 Ledger (APERO-HR Allocate HD_FS1)` ▸ `1.3 Ledger NIS/INT/COM <năm>` + `1.3 Ledger PIT <năm>`,
     hàng 3 = tên (CÙNG khuôn L1). Lấy **10**: `Tab` (NIS/PIT) + 9 cột A·D·E·F·G·H·S·T·AG của khuôn
     `tools/khuon_dong_bang/hr_ledger_2024.py` (⛔ B Số CT · C Diễn giải — sổ lương). ⚠ Đo 30/11: tab 2026 có ngày
     `2026-10` **452** · `2026-11` **136** · PIT 2026 **0** ⇒ tháng `2026-09` = **0 dòng** ở nguồn (kết quả, Đ3).
   · `plt`   = `GI Platform Data Ledger` ▸ `CFA1 | GI Platform Data Ledger`, hàng 7 = tên. Lấy **7**: `Nền tảng` + 6 cột
     M·K·Q·T·S·R của khuôn `tools/khuon_dong_bang/gi_cfa1.py`. ⚠ Đo 30/11: cột K chỉ có `202502`…`202512`
     (**408** hàng) ⇒ `202609` = **0 dòng**; OMC · SC · PS chỉ có ở MID1/MID3 = ĐÁP ÁN ⇒ ⛔ đọc (chống overfit).

⭐ SOÁT (AC-1) — mỗi lỗi một câu CÓ TÊN (họ · cột · số dòng CSV · số đếm), ⛔ giá trị ô:
   thiếu họ · cột thiếu · cột thừa · tên cột trùng · cột CẤM (`Email Address`) · kỳ ngoài tháng · ngày ⛔ đọc được ·
   dòng TRÙNG TRỌN (mọi cột bằng nhau) · PS Nợ/Có ⛔ số · họ 0 dòng mà ⛔ khai `cho_rong` (Đ3).
⭐ KHO TẠM (AC-2): SQLite trong thư mục tạm 700 của lượt (mặc định — Cloud Shell ⛔ có PostgreSQL) hoặc PostgreSQL
   (`--kho pg --dsn …`) với SCHEMA RIÊNG `ri_tam_<yyyymm>_<8 hex>`, DROP cuối lượt. ⛔ kho có `public.fls_itl` ≥ 1
   dòng (kho staging / sổ thật) ⇒ ĐỎ trước khi tạo gì.
"""
from __future__ import annotations

import calendar
import csv
import datetime as dt
import hashlib
import json
import os
import re
import secrets
import sqlite3
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

GOC = Path(__file__).resolve().parents[1]

HO = ("bank", "p100", "h1000", "plt")
TEN_HO = {"bank": "Bank txns", "p100": "P100 (FPS)", "h1000": "H1000", "plt": "PLT"}
COT_CAM = frozenset({"Email Address"})        # = `PM_COT_RIENG_TU` (CLAUDE.md) — ⛔ bao giờ vào kho
THANG_RE = re.compile(r"(20[0-9]{2})-(0[1-9]|1[0-2])")

#: Lược đồ MỖI họ — (tên cột CSV, nguồn ở RI). Thứ tự = thứ tự cột tệp xuất; tệp vào ĐỌC THEO TÊN (thứ tự tự do).
LUOC_DO: dict[str, tuple[tuple[str, str], ...]] = {
    "bank": (
        ("Ngày chứng từ", "A"), ("Số chứng từ", "B"), ("Diễn giải", "C"), ("Đơn vị tiền tệ", "D"), ("PS Nợ", "E"),
        ("PS Có", "F"), ("Tài khoản", "G"), ("Loại giao dịch (Payment Type)", "H"),
        ("ID PELine - Nội dung PE (Advance)", "I"), ("ID PELine - Nội dung PE (Urgent)", "J"),
        ("ID PILine - Nội dung PI", "K"), ("Pháp nhân thanh toán", "L"), ("ID PMSlip", "M"), ("ID PMLine", "N"),
        ("ID PESlip", "O"), ("ID PELine", "P"), ("ID PISlip", "Q"), ("ID PILine", "R"),
        ("Budget Code (HDCode)", "S"), ("Chủ dự toán (CDT1)", "T"), ("Chủ dự toán *", "U"), ("Status_Final", "V"),
        ("Mã đối tác (ID Payee)", "Y"), ("Thời điểm bắt đầu sử dụng dịch vụ", "AB"),
        ("Thời điểm kết thúc sử dụng dịch vụ", "AC"), ("File đính kèm: Hóa đơn", "AD"), ("LE", "AG")),
    "p100": (
        ("Timestamp", "A"), ("ID PELine - Nội dung PE (Advance)", "D"), ("ID PELine - Nội dung PE (Urgent)", "E"),
        ("Đơn vị tiền tệ (Currency)", "I"), ("Tổng số tiền thanh toán (Transaction Amount)", "J"), ("ID PMSlip", "P"),
        ("ID PMLine", "Q"), ("ID PESlip", "R"), ("ID PELine", "S"), ("ID PISlip", "T"), ("ID PILine", "U"),
        ("Budget Code (HDCode)", "V"), ("Chủ dự toán (CDT1)", "W"), ("Status_Final", "Y"), ("Reference number", "Z")),
    "h1000": (
        ("Tab", "-"), ("Ngày chứng từ", "A"), ("Đơn vị tiền tệ", "D"), ("PS Nợ", "E"), ("PS Có", "F"),
        ("Tài khoản", "G"), ("Loại giao dịch (Payment Type)", "H"), ("Budget Code (HDCode)", "S"),
        ("Chủ dự toán (CDT1)", "T"), ("LE", "AG")),
    "plt": (
        ("Nền tảng", "-"), ("Mã đối tác (ID Payee)", "M"), ("Thời điểm bắt đầu sử dụng dịch vụ", "K"),
        ("No Transactions Per Vendor", "Q"), ("PE Amount", "T"), ("PM Amount", "S"), ("ITL ID", "R")),
}
#: Cột KỲ của mỗi họ + cách đọc: `ngay` = ISO `YYYY-MM-DD` phải thuộc tháng · `den_het` = ISO ngày/giờ ≤ cuối tháng
#: (sổ mở) · `yyyymm` = chữ `YYYYMM` = tháng.
COT_KY = {"bank": ("Ngày chứng từ", "ngay"), "p100": ("Timestamp", "den_het"), "h1000": ("Ngày chứng từ", "ngay"),
          "plt": ("Thời điểm bắt đầu sử dụng dịch vụ", "yyyymm")}
COT_SO = {"bank": ("PS Nợ", "PS Có"), "h1000": ("PS Nợ", "PS Có")}
TAP_DONG = {("h1000", "Tab"): {"NIS", "PIT"}, ("plt", "Nền tảng"): {"GI", "OMC", "SC", "PS"}}

#: Classifying AS-IS 7 khối ở tệp bank (= `dung_bo_thang.L1_VT_KHOI`, theo TÊN thay vị trí).
COT_KHOI_BANK = {"pay_type": "Loại giao dịch (Payment Type)", "hd": "Budget Code (HDCode)",
                 "cdt1": "Chủ dự toán (CDT1)", "id_payee": "Mã đối tác (ID Payee)",
                 "svc_start": "Thời điểm bắt đầu sử dụng dịch vụ", "svc_end": "Thời điểm kết thúc sử dụng dịch vụ",
                 "invoice": "File đính kèm: Hóa đơn"}


class LoiRi(RuntimeError):
    """Lỗi CÓ TÊN của lượt tháng (⛔ giá trị ô trong lời)."""


def ten_cot(ho: str) -> list[str]:
    return [t for t, _ in LUOC_DO[ho]]


def kiem_thang(thang: str) -> tuple[dt.date, dt.date]:
    m = THANG_RE.fullmatch(thang or "")
    if not m:
        raise LoiRi(f"tháng `{thang}` ⛔ theo khuôn YYYY-MM")
    y, mo = int(m.group(1)), int(m.group(2))
    return dt.date(y, mo, 1), dt.date(y, mo, calendar.monthrange(y, mo)[1])


def van_tay(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


# ───────────────────────────── thư mục NGOÀI repo (AC-4) ─────────────────────────────
def thu_muc_ngoai_repo(p: Path | str, tao: bool = True) -> Path:
    """Tuyệt đối · ⛔ nằm dưới gốc repo · tạo 700. Vi phạm ⇒ `LoiRi` có tên (⛔ tự sửa đường)."""
    p = Path(p).expanduser()
    if not p.is_absolute():
        raise LoiRi(f"thư mục `{p}` phải TUYỆT ĐỐI (⛔ tương đối — dễ rơi vào repo)")
    r = p.resolve()
    if r == GOC or GOC in r.parents:
        raise LoiRi("thư mục nằm TRONG repo ⇒ ⛔ (dữ liệu thật — AC-4)")
    if tao:
        r.mkdir(parents=True, exist_ok=True)
        os.chmod(r, 0o700)
    return r


def ghi_600(p: Path, van: str) -> None:
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(van)
    os.chmod(p, 0o600)


def ghi_csv(p: Path, tieu_de: list[str], hang: list[list[Any]]) -> None:
    import io
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(tieu_de)
    for h in hang:
        w.writerow(["" if v is None else v for v in h])
    ghi_600(p, b.getvalue())


# ───────────────────────────── đọc + SOÁT tệp CSV (AC-1) ─────────────────────────────
def doc_csv(p: Path) -> tuple[list[str], list[list[str]]]:
    """→ (tiêu đề, hàng dữ liệu). UTF-8 (có/không BOM). Hàng rỗng TRỌN bị bỏ (⛔ đếm là dòng)."""
    with open(p, encoding="utf-8-sig", newline="") as f:
        r = list(csv.reader(f))
    if not r:
        return [], []
    td = [c.strip() for c in r[0]]
    hang = [list(h) + [""] * (len(td) - len(h)) for h in r[1:] if any(c.strip() for c in h)]
    return td, hang


def _iso_ngay(s: str) -> dt.date | None:
    s = (s or "").strip()
    try:
        return dt.date.fromisoformat(s[:10]) if len(s) >= 10 else None
    except ValueError:
        return None


def _so(s: str) -> Decimal | None:
    s = (s or "").strip().replace(",", "")
    if s == "":
        return Decimal(0)
    try:
        return Decimal(s)
    except InvalidOperation:
        return None


def soat(ho: str, td: list[str], hang: list[list[str]], thang: str, cho_rong: bool = False) -> list[str]:
    """Đ5 — lỗi CÓ TÊN của MỘT họ; `[]` ⇔ ĐẠT. Dòng CSV đánh số như mở bằng bảng tính (tiêu đề = dòng 1)."""
    dau, cuoi = kiem_thang(thang)
    mong = ten_cot(ho)
    loi: list[str] = []
    cam = sorted(set(td) & COT_CAM)
    if cam:
        loi.append(f"{ho}: cột CẤM {cam} (PM_COT_RIENG_TU — ⛔ vào kho)")
    trung_td = sorted(t for t, n in Counter(td).items() if n > 1)
    if trung_td:
        loi.append(f"{ho}: tên cột TRÙNG {trung_td}")
    thieu = [t for t in mong if t not in td]
    thua = [t for t in td if t not in mong and t not in COT_CAM]
    if thieu:
        loi.append(f"{ho}: thiếu cột {thieu}")
    if thua:
        loi.append(f"{ho}: thừa cột {thua}")
    if thieu or trung_td:
        return loi                                       # ⛔ đọc hàng theo tên khi khuôn hỏng
    vt = {t: td.index(t) for t in mong}
    if not hang and not cho_rong:
        loi.append(f"{ho}: 0 dòng dữ liệu (Đ3) — ⛔ khai `--cho-ho-rong {ho}`")
    cot_ky, kieu = COT_KY[ho]
    ngoai, hong, so_hong = [], [], []
    tap_la: Counter = Counter()
    for i, h in enumerate(hang):
        so_dong = i + 2
        v = h[vt[cot_ky]].strip()
        if kieu == "yyyymm":
            if not re.fullmatch(r"20[0-9]{2}(0[1-9]|1[0-2])", v):
                hong.append(so_dong)
            elif v != thang.replace("-", ""):
                ngoai.append(so_dong)
        else:
            d = _iso_ngay(v)
            if d is None:
                hong.append(so_dong)
            elif (kieu == "ngay" and not (dau <= d <= cuoi)) or (kieu == "den_het" and d > cuoi):
                ngoai.append(so_dong)
        for c in COT_SO.get(ho, ()):
            if _so(h[vt[c]]) is None:
                so_hong.append((so_dong, c))
        for (hh, c), tap in TAP_DONG.items():
            if hh == ho and h[vt[c]].strip() not in tap:
                tap_la[c] += 1
    if hong:
        loi.append(f"{ho}: {len(hong)} dòng cột `{cot_ky}` ⛔ đọc được ({'YYYYMM' if kieu == 'yyyymm' else 'ISO YYYY-MM-DD'})"
                   f" — dòng {hong[:5]}")
    if ngoai:
        loi.append(f"{ho}: {len(ngoai)} dòng KỲ NGOÀI tháng {thang} (cột `{cot_ky}`"
                   f"{' > cuối tháng' if kieu == 'den_het' else ''}) — dòng {ngoai[:5]}")
    if so_hong:
        loi.append(f"{ho}: {len(so_hong)} ô PS Nợ/Có ⛔ phải số — dòng {[d for d, _ in so_hong[:5]]}")
    for c, n in tap_la.items():
        loi.append(f"{ho}: {n} ô `{c}` ngoài tập {sorted(TAP_DONG[(ho, c)])}")
    goc: dict[tuple, int] = {}
    trung = []
    for i, h in enumerate(hang):
        k = tuple(h[vt[t]].strip() for t in mong)
        if k in goc:
            trung.append((goc[k], i + 2))
        else:
            goc[k] = i + 2
    if trung:
        loi.append(f"{ho}: {len(trung)} dòng TRÙNG TRỌN (mọi cột bằng nhau) — cặp dòng {trung[:3]}")
    return loi


def doc_bon_tep(tep: dict[str, Path | None], thang: str, cho_rong: set[str]) -> tuple[dict[str, Any], list[str]]:
    """4 họ → ({họ: {td, hang}}, lỗi có tên). Thiếu tệp ⇒ ĐỎ có tên; ⛔ đọc tệp ngoài 4 tệp được trao."""
    ra, loi = {}, []
    for ho in HO:
        p = tep.get(ho)
        if p is None:
            loi.append(f"thiếu họ {ho} ({TEN_HO[ho]}) — ⛔ có `--{ho}`")
            continue
        if not Path(p).is_file():
            loi.append(f"thiếu họ {ho}: tệp ⛔ tồn tại")
            continue
        td, hang = doc_csv(Path(p))
        loi += soat(ho, td, hang, thang, ho in cho_rong)
        ra[ho] = {"td": td, "hang": hang}
    return ra, loi


# ───────────────────────────── KHO TẠM (AC-2) ─────────────────────────────
class KhoTam:
    """Kho RIÊNG của MỘT lượt: SQLite (tệp trong thư mục tạm 700) hoặc PostgreSQL (schema riêng, DROP cuối lượt).
    Bảng `ri_<họ>(dong INTEGER, c0 … cN TEXT)` + `ri_khai(ho, vt, ten)`. ⛔ chạm bảng nào khác."""

    def __init__(self, loai: str = "sqlite", thu_muc: Path | None = None, dsn: str | None = None, thang: str = ""):
        self.loai, self.giu = loai, False
        if loai == "sqlite":
            if thu_muc is None:
                raise LoiRi("kho sqlite cần thư mục tạm")
            self.tep = Path(thu_muc) / "kho_tam.sqlite"
            if self.tep.exists():
                self.tep.unlink()
            self.cn = sqlite3.connect(self.tep)
            self.sc = ""
            self.ph = "?"
        elif loai == "pg":
            import psycopg
            if not dsn:
                raise LoiRi("kho pg cần `--dsn` (⛔ đoán)")
            self.cn = psycopg.connect(dsn, autocommit=True)
            self._chan_kho_that()
            self.sc = f"ri_tam_{thang.replace('-', '')}_{secrets.token_hex(4)}"
            self.cn.execute(f'CREATE SCHEMA "{self.sc}"')
            self.ph = "%s"
        else:
            raise LoiRi(f"kho `{loai}` ⛔ thuộc (sqlite, pg)")

    def _chan_kho_that(self) -> None:
        """⛔ kho staging / sổ thật: `public.fls_itl` tồn tại VÀ có ≥ 1 dòng ⇒ ĐỎ (⛔ tạo schema nào)."""
        r = self.cn.execute("SELECT to_regclass('public.fls_itl') IS NOT NULL").fetchone()[0]
        if r:
            n = self.cn.execute("SELECT count(*) FROM (SELECT 1 FROM public.fls_itl LIMIT 1) x").fetchone()[0]
            if n:
                self.cn.close()
                raise LoiRi("kho đích có `public.fls_itl` ≥ 1 dòng ⇒ kho THẬT/staging ⇒ ⛔ dùng làm kho TẠM")

    def _b(self, ten: str) -> str:
        return f'"{self.sc}"."{ten}"' if self.sc else f'"{ten}"'

    def _x(self, sql: str, tham: tuple | list = ()) -> Any:
        if self.loai == "sqlite":
            return self.cn.execute(sql, tham)
        return self.cn.execute(sql, tham)

    def nap(self, ho: str, td: list[str], hang: list[list[str]]) -> None:
        if ho not in HO:
            raise LoiRi(f"họ `{ho}` ⛔ thuộc {HO}")
        mong = ten_cot(ho)
        vt = [td.index(t) for t in mong]
        if "ri_khai" not in self._bang():
            self._x(f"CREATE TABLE {self._b('ri_khai')} (ho TEXT, vt INTEGER, ten TEXT)")
        cot = ", ".join(f"c{i} TEXT" for i in range(len(mong)))
        self._x(f"CREATE TABLE {self._b('ri_' + ho)} (dong INTEGER, {cot})")
        for i, t in enumerate(mong):
            self._x(f"INSERT INTO {self._b('ri_khai')} VALUES ({self.ph}, {self.ph}, {self.ph})", (ho, i, t))
        sql = (f"INSERT INTO {self._b('ri_' + ho)} VALUES ({', '.join([self.ph] * (len(mong) + 1))})")
        rows = [[i + 2] + [h[j].strip() for j in vt] for i, h in enumerate(hang)]
        if self.loai == "sqlite":
            self.cn.executemany(sql, rows)
            self.cn.commit()
        else:
            with self.cn.cursor() as cur:
                cur.executemany(sql, rows)

    def _bang(self) -> set[str]:
        if self.loai == "sqlite":
            return {r[0] for r in self.cn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        return {r[0] for r in self.cn.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = %s", (self.sc,))}

    def doc(self, ho: str) -> list[dict[str, str]]:
        """Họ ⇒ [{`dong`, tên cột: giá trị}] theo thứ tự dòng — ĐỌC LẠI từ kho (⛔ từ tệp)."""
        ten = [r[0] for r in self._x(f"SELECT ten FROM {self._b('ri_khai')} WHERE ho = {self.ph} ORDER BY vt", (ho,))]
        if not ten:
            return []
        ra = []
        for r in self._x(f"SELECT * FROM {self._b('ri_' + ho)} ORDER BY dong").fetchall():
            ra.append({"dong": int(r[0]), **{t: (r[i + 1] or "") for i, t in enumerate(ten)}})
        return ra

    def dem(self, ho: str) -> int:
        if "ri_" + ho not in self._bang():
            return 0
        return int(self._x(f"SELECT count(*) FROM {self._b('ri_' + ho)}").fetchone()[0])

    def dong(self) -> None:
        try:
            if self.loai == "pg" and not self.giu:
                self.cn.execute(f'DROP SCHEMA IF EXISTS "{self.sc}" CASCADE')
            self.cn.close()
        finally:
            if self.loai == "sqlite" and not self.giu and self.tep.exists():
                self.tep.unlink()


# ───────────────────────────── ĐẦU VÀO tháng từ KHO ─────────────────────────────
def _o(v: str) -> str | None:
    v = (v or "").strip()
    return v or None


def dung_dau_vao(kho: KhoTam, thang: str, so_dong_tep: dict[str, int], cho_rong: set[str]) -> dict[str, Any]:
    """Kho TẠM ⇒ `dau_vao` CÙNG hình `tools/dung_bo_thang.py` (để `chay_thang_voi.engine_thang` chạy nguyên) + 4 họ.
    ⛔ tham số đáp án · ⛔ đọc gì ngoài kho."""
    from tools.khuon_dong_bang import _bo_ba_hd1 as BB
    bank = kho.doc("bank")
    ri = []
    for x in bank:
        h7 = [x["Ngày chứng từ"], x["Số chứng từ"], None, x["Đơn vị tiền tệ"], x["PS Nợ"], x["PS Có"], x["Tài khoản"]]
        try:
            no, co = BB._tien(x["PS Nợ"]), BB._tien(x["PS Có"])
        except ValueError:
            no = co = "LOI"
        ri.append({"dong": x["dong"], "thang": thang, "ngay": x["Ngày chứng từ"][:10], "so_ct": _o(x["Số chứng từ"]),
                   "cur": BB._tk(x["Đơn vị tiền tệ"]) or None, "no": no, "co": co, "tk": BB._tk(x["Tài khoản"]) or None,
                   "khoa": BB.khoa_ghep(h7), "id_pmline": _o(x["ID PMLine"]), "noi_dung": _o(x["Diễn giải"]),
                   "cls": {k: _o(x[c]) for k, c in COT_KHOI_BANK.items()}})
    pm = [{"dong": x["dong"], "slip": _o(x["ID PMSlip"]), "line": _o(x["ID PMLine"]),
           "tien": _o(x["Tổng số tiền thanh toán (Transaction Amount)"]), "cur": _o(x["Đơn vị tiền tệ (Currency)"]),
           "status": _o(x["Status_Final"]), "ref_tho": _o(x["Reference number"]), "hd": _o(x["Budget Code (HDCode)"]),
           "cdt1": _o(x["Chủ dự toán (CDT1)"]), "ngay": x["Timestamp"][:10]} for x in kho.doc("p100")]
    ho_khac = {h: kho.doc(h) for h in ("h1000", "plt")}
    nguon = {}
    for h, ds in (("bank", bank), ("p100", kho.doc("p100")), ("h1000", ho_khac["h1000"]), ("plt", ho_khac["plt"])):
        nguon[h] = {"so_dong": int(so_dong_tep.get(h, 0)), "dem_dong": kho.dem(h),
                    "van_tay": van_tay([{k: v for k, v in x.items()} for x in ds]), "cho_rong": h in cho_rong}
    return {"thang": thang, "khai": {"so_dong_ri": len(ri), "so_dong_pm": len(pm)}, "ri": ri, "pm": pm,
            "h1000": ho_khac["h1000"], "plt": ho_khac["plt"], "nguon": nguon}
