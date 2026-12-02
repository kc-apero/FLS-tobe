# -*- coding: utf-8 -*-
"""AGENT 4 — AUDITOR 2 VÒNG (`A4-01` … `A4-15`) — `WO-449` làn 4A4 · rules v2 chủ duyệt 02/12/2026.

    soat(doi_chieu_a1, kq_a2, kq_a3, ncc=None, *, ky=None, lich_su=(), tham_chieu=None, dap_an_hd1=None, khac_as_is=None,
         mo_hinh_a4=None, mo_hinh_lam=(), tu_ap=True) -> dict

⭐ Chữ ký theo bảng §1 của `WO-449` (bốn tham số đầu); phần sau là THAM SỐ TỪ KHOÁ thêm (⛔ đổi tham số đầu):
   `lich_su` = quyết định NGƯỜI (cột Manual input) · `tham_chieu` = danh mục IX.* + Mapping Master (A4-09 · A4-15) ·
   `dap_an_hd1` = đáp án AS-IS (A4-12, ⛔ đi vào mô hình) · `khac_as_is` = `{tên: [khoa_ghep]}` ô "khác AS-IS có tên" ·
   `mo_hinh_a4` + `mo_hinh_lam` = luật HAI MÔ HÌNH (A4-11) · `tu_ap=False` = chỉ liệt kê, ⛔ sửa (bài thử / chế độ chỉ-đọc).

⭐ Vào: `doi_chieu_a1` = `{họ: dict của chuan_hoa}` · `kq_a2` (L1 + `l1_nguon` + `hang_cho` + `h1000` + `plt`) · `kq_a3` (`de_xuat`).
   Ra (khoá hợp đồng): `bat_thuong` · `sua` · `itl_adjust` · `itl_adjust_nguon` · `ccr` · `hd1` · `bao_cao` — mỗi bảng `{"cot", "hang"}`.
   Thêm: `ket` (`DAT`/`DO`) · `chua_do` · `trang_thai_phep` · `dem` · `hang_cho_a4` (hàng chờ A4 thêm — cùng hình `COT_HANG_CHO`).

⭐ HAI VÒNG (A4-11, C-A4-11): V1 = mã chạy mọi phép soát ⇒ bất thường; mô hình KHÁC A1–A3 (`ncc`) giải thích + đề xuất phép sửa ∈
   `PHEP_SUA_A4`; MÃ kiểm phép hợp lệ rồi TỰ ÁP `GO_GHEP` + `DUA_HANG_CHO`; `DOI_NHAN` luôn qua NGƯỜI. V2 = chạy lại các phép
   cấp-dòng CHỈ trên dòng vừa sửa; còn lỗi ⇒ hàng chờ. ⛔ vòng 3 (`dem["vong_toi_da"] == 2`).
⭐ `ncc=None` ⇒ GIẢ tất định: phép sửa = bảng `PHEP_MAC_DINH` (0 lời gọi).
⛔ Mô hình KHÔNG thấy: Diễn giải · Số chứng từ · Source/TK · tiền · đáp án HD1 — chỉ mã phép soát, tên khối, nhãn nguồn ô, gợi ý của mã.
⛔ Danh sách bất thường / báo cáo KHÔNG chép Diễn giải · Số CT · Source (chỉ băm 8 hex của Số CT, mã, số đếm).
⛔ Tầng: `fls.agent.*` ⛔ biết kho/tuyến/web (bài `tests/agent/test_skill_tang.py`) — I/O ở `tools/chay_4a.py`.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable

from fls.adapters.pm_join import canon_ref
from fls.adapters.sao_ke import SO_TRUONG
from fls.agent import che as che_mod
from fls.agent import hop_dong_4a as hd
from fls.agent.chuoi import doc_json_tra_loi
from fls.canon.o_loi import la_o_loi
from fls.canon.spec import CANON_COLS
from fls.cau_hinh.vendor import NHAN_RIENG, NHAN_THUONG
from fls.ledger.final_rule import KHONG_TRA_LOI, MAC_DINH_THEO_KHOI, tinh_final, tinh_mid

MAC_DINH = MAC_DINH_THEO_KHOI                      # MỘT chỗ khai (hop_dong_4a.py:10) — bài `is`
NEED = KHONG_TRA_LOI
SO_VONG_TOI_DA = 2
LO_MO_HINH = 25
DUNG_SAI_VND = Decimal(1000)                       # QĐ-ITL-57 (A2-02) · A2-07 · A4-10
DUNG_SAI_PLT = Decimal("0.000001")                 # A4-08 — TOL cổng DT8 (`fls.bao_cao.phan_bo.TOL`)
TRANG_THAI_SUA = ("DA_SUA", "HANG_CHO", "CHO_NGUOI", "CHI_BAO", "CHUA_SUA")
NGUON_DUNG_DE_XUAT_TAY = ("RULE", "MODEL")         # nguồn ô do MÃ/MÔ HÌNH điền ở A3 (khác ô chép từ dữ liệu)
NGUON_DU_LIEU = ("RI", "ENGINE", "H1000", "PLT")   # ô lấy từ dữ liệu thật

# ───────────────────────────── khuôn (hai nguồn: bài `test_pin_khuon…` so với `tools/ri_thang.py`) ─────────────────────────────
KHOI = ("hd", "pay_type", "cdt1", "svc_start", "svc_end", "id_payee", "invoice")
TEN_KHOI = {"hd": "Budget Code (HDCode)", "pay_type": "Loại giao dịch (Payment Type)", "cdt1": "Chủ dự toán (CDT1)",
            "svc_start": "Thời điểm bắt đầu sử dụng dịch vụ", "svc_end": "Thời điểm kết thúc sử dụng dịch vụ",
            "id_payee": "Mã đối tác (ID Payee)", "invoice": "File đính kèm: Hóa đơn"}
LOAI_COT_KHOI = ("Classifying", "Manual input", "MID", "Final")
ITL_A_R = ("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản",
           "Loại giao dịch (Payment Type)", "Budget Code (HDCode)", "Chủ dự toán (CDT1)",
           "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "Mã đối tác (ID Payee)",
           "File đính kèm: Hóa đơn", "File đính kèm: Khác", "LE", "No", "ITL ID")
COT_ITL = tuple(ITL_A_R) + tuple(f"{TEN_KHOI[k]} | {l}" for k in KHOI for l in LOAI_COT_KHOI)      # 18 + 28 = 46
#: ⭐ Tên cột lấy từ MỘT bản khai (⛔ gõ trần hai tên cột của sao kê trong cùng một tệp ⇒ `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` ĐỎ):
#: `Currency` = trường 3 của sao kê (`sao_ke.SO_TRUONG`); `Reference number` của dòng PM = cột thứ 2 của `hd.COT_PM_CHI_MUC` (bài `test_a4_soat` ghim hai nơi khớp nhau).
NHAN_TIEN_TE = SO_TRUONG["3"]
COT_PM_REF = hd.COT_PM_CHI_MUC[1]
CCR_NHAN = ("Entity", "Bank", NHAN_TIEN_TE, "Mã TK sổ", "Account type", "Dòng")
CCR_DONG_ACCOUNTING = ("Accounting — PS Nợ trong ngày", "Accounting — PS Có trong ngày", "Accounting — Ròng trong ngày (Nợ − Có)")
CCR_DONG_LUY_KE = "Accounting — Lũy kế biến động từ đầu kỳ"
CCR_DONG_TRONG = ("EBT — số dư cuối ngày (Treasury)", "EBA — số dư cuối ngày (Accounting)", "DIF = Treasury − Accounting")
CCR_CHUA_DO = "chưa đo được"
THANG_ANH = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
COT_BAT_THUONG = ("ma", "muc_do", "khoa_ghep", "khoi", "chi_tiet", "phep_goi_y", "trang_thai", "nguon_de_xuat", "ly_do_de_xuat")
COT_HD1 = ("khoi", "so_o", "khop", "lech", "trong", "khac_as_is", "ty_le")
MA_PHEP = ("A4-01", "A4-02", "A4-03", "A4-04", "A4-05", "A4-06", "A4-07", "A4-08", "A4-09", "A4-10", "A4-12", "A4-13", "A4-14", "A4-15")
#: Phép sửa mặc định của MÃ theo mã bất thường (bảng — ⛔ nằm trong prompt). Phép hợp lệ xem `_hop_le`.
PHEP_MAC_DINH = {"A4-02": "GO_GHEP", "A4-03": "GO_GHEP", "A4-06": "GO_GHEP"}
MA_SUA_DUOC = ("A4-02", "A4-03", "A4-04", "A4-05", "A4-06")                   # A4-09 = lỗi CẤU HÌNH ⇒ ⛔ tự sửa (R1-02)

# ───────────────────────────── cột L1 ─────────────────────────────
_CHU_HOP_LE = frozenset(c.letter for c in CANON_COLS)


def cot_l1(chu: str) -> str:
    """Khoá của cột L1 = CHỮ CÁI canon `A…AL` (hợp đồng `hop_dong_4a` c13c841, quyết orchestrator 02/12: ⛔ khoá theo tên — tên TRÙNG ở W/X≡AB/AC · AH–AK)."""
    if chu not in _CHU_HOP_LE:
        raise LoiA4(f"chữ cột `{chu}` ⛔ thuộc canon A…AL")
    return chu


def _lay(r: dict, chu: str) -> tuple[bool, str]:
    """(có cột?, giá trị đã rửa) — CHỈ khoá chữ cái."""
    k = cot_l1(chu)
    return (True, _s(r[k])) if k in r else (False, "")


def _s(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    return str(v).strip()


def _g(r: dict, chu: str) -> str:
    return _lay(r, chu)[1]


CHU_NGAY, CHU_SO_CT, CHU_DG, CHU_CUR, CHU_NO, CHU_CO, CHU_TK = "A", "B", "C", "D", "E", "F", "G"
CHU_PM_SLIP, CHU_PM_LINE, CHU_LE, CHU_AK, CHU_NO_DONG = "M", "N", "AG", "AK", "AL"
CHU_KHOI = hd.COT_KHOI_L1                       # MỘT chỗ khai (hợp đồng)
CHU_ITL_A_R = ("A", "B", "C", "D", "E", "F", "G", "H", "S", "T", "AB", "AC", "Y", "AD", "AE", "AG", "AL", None)
CHU_GO_GHEP = tuple(_l for _l in (c.letter for c in CANON_COLS[7:22])) + ("AH", "AI", "AJ", "AK")       # H…V + AH…AK
CHU_GO_GHEP_NEU_ENGINE = ("Y", "AB", "AC", "AD", "AE", "AF")
_RE_MA_PM = re.compile(r"\bPM\d{3,}\b")
_RE_SO = re.compile(r"^-?\d+(\.\d+)?$")
_RE_KHOA_B = re.compile(r"^(?P<payee>.+)-(?P<ym>\d{6})-No(?P<n>\d+)$")
_RE_KG = re.compile(r"^(?P<b>.*?)(?:#(?P<n>\d+))?$")


class LoiA4(RuntimeError):
    """Lỗi CÓ TÊN của Auditor (⛔ giá trị ô trong lời)."""


def nhan_ngay(d: dt.date) -> str:
    return f"{d.day}-{THANG_ANH[d.month - 1]}-{d:%y}"


def _so(v: str) -> Decimal | None:
    t = v.strip()
    if not t:
        return Decimal(0)
    return Decimal(t) if _RE_SO.match(t) else None


def _chu_tien(d: Decimal) -> str:
    return "0" if d == 0 else format(d.normalize(), "f")


def _bam8(x: str) -> str:
    return "h:" + hashlib.sha256(x.encode("utf-8")).hexdigest()[:8]


def _ngay(v: str) -> dt.date | None:
    try:
        return dt.date.fromisoformat(v[:10])
    except ValueError:
        return None


_RE_NGAY_ISO = re.compile(r"\d{4}-\d{2}-\d{2}")


def _la_dung(v: Any) -> bool:
    return _s(v).lower() in ("1", "true", "có", "co", "yes")


# ───────────────────────────── mô hình dữ liệu ─────────────────────────────
@dataclass
class Dong:
    i: int
    kg: str
    r: dict
    ngay: str
    so_ct: str
    ref: str
    cur: str
    no: Decimal | None
    co: Decimal | None
    tk: str
    ma_tk: str
    le: str
    nguon: dict
    pm_line: str
    pm_slip: str


@dataclass
class State:
    go_ghep: set = field(default_factory=set)       # {kg} — bỏ 15 cột PM (+ ô dẫn xuất ENGINE)
    bo_o: set = field(default_factory=set)          # {(kg, khối)} — rút ô máy điền khỏi ITL


@dataclass
class BatThuong:
    ma: str
    muc_do: str                                      # "DO" | "CO"
    kg: str = ""
    khoi: str = ""
    chi_tiet: str = ""
    phep_goi_y: str = ""
    trang_thai: str = "CHI_BAO"
    nguon_o: str = ""                                # nguồn ô (cho chọn phép)
    nguon_de_xuat: str = ""                          # R1-04: AI đề xuất phép (`MA` | `MODEL`) — ghi ra BAT_THUONG vì `sua` ⛔ có tệp ra
    ly_do_de_xuat: str = ""
    co_pm: bool = False

    def khoa(self) -> tuple[str, str, str]:
        return (self.ma, self.kg, self.khoi)

    def hang(self) -> list[str]:
        return [self.ma, self.muc_do, self.kg, self.khoi, self.chi_tiet, self.phep_goi_y, self.trang_thai, self.nguon_de_xuat, self.ly_do_de_xuat]


@dataclass
class O:
    cls: str = NEED
    cls_nguon: str = "ENGINE"
    manual: str = ""
    mid: str = ""
    mid_nguon: str = "TRONG"
    final: str = ""
    final_nguon: str = "TRONG"


def _nhan_nguon(v: Any, mac_dinh: str) -> str:
    t = _s(v)
    return t if t and t.split(":")[0] in hd.NGUON_O else mac_dinh


def _nguon_de_xuat(x: dict) -> str:
    n, ma = _s(x.get("nguon")), _s(x.get("ma_luat"))
    if n.split(":")[0] == "RULE":
        return n if ":" in n else (f"RULE:{ma}" if ma else "RULE")
    return n if n.split(":")[0] in hd.NGUON_O else "RULE"


class Ctx:
    """Đầu vào đã chuẩn bị + cấu trúc chỉ số. ⛔ sửa đầu vào (mọi sửa nằm ở `State`)."""

    def __init__(self, doi_chieu_a1, kq_a2, kq_a3, ky, lich_su, tham_chieu, khac_as_is):
        self.dc1 = doi_chieu_a1 or {}
        self.k2, self.k3 = kq_a2 or {}, kq_a3 or {}
        self.tc = tham_chieu
        self.chua_do: list[str] = []
        self.dem: Counter = Counter()
        self.so_hong: list[str] = []                 # lỗi cấu trúc L1 → A4-01
        rows = list(self.k2.get("l1") or [])
        nguon_rows = list(self.k2.get("l1_nguon") or [])
        nguon_theo_kg = {_s(n.get("khoa_ghep")): n for n in nguon_rows}
        self.dongs: list[Dong] = []
        for i, r in enumerate(rows):
            kg = _s(r.get("khoa_ghep"))
            no, co = _so(_g(r, CHU_NO)), _so(_g(r, CHU_CO))
            if no is None or co is None:
                self.so_hong.append(f"ô tiền không phải số ở dòng #{i + 1}")
            so_ct = _g(r, CHU_SO_CT)
            self.dongs.append(Dong(i, kg, r, _g(r, CHU_NGAY), so_ct, canon_ref(so_ct) or so_ct.upper(), _g(r, CHU_CUR).upper(),
                                   no, co, _g(r, CHU_TK), _s(r.get("Mã TK")), _g(r, CHU_LE), nguon_theo_kg.get(kg, {}),
                                   _g(r, CHU_PM_LINE), _g(r, CHU_PM_SLIP)))
        kgs = [d.kg for d in self.dongs]
        self.trung_kg = [k for k, n in Counter(kgs).items() if n > 1 or not k]
        self.theo_kg = {d.kg: d for d in self.dongs}
        self.ky = ky or self._suy_ky()
        #: ⭐ WO-463 S3 — dòng L1 THUỘC kỳ (ngày `YYYY-MM` = `ky`). L1 toàn tập vẫn là NGỮ CẢNH ghép (khớp chéo tháng giữ nguyên); đầu ra · bất thường · số đếm "của tháng" chỉ cho tập này.
        self.khoa_ky = {d.kg for d in self.dongs if (not self.ky) or d.ngay[:7] == self.ky}
        self.truot_mong: int | None = None
        #: KQ-465 R1-02: dòng có ngày RỖNG / ⛔ `YYYY-MM-DD` ⛔ thuộc kỳ nào ⇒ ⛔ lọc im lặng — đếm riêng, `soat` ghi `chua_do` (Đ5). Ngày ISO hợp lệ NGOÀI kỳ = ngữ cảnh (⛔ báo).
        self.ngay_hong = [d.kg for d in self.dongs if not (_RE_NGAY_ISO.fullmatch(d.ngay[:10]) and _ngay(d.ngay))]
        self.de_xuat: dict[tuple[str, str], dict] = {}
        for x in self.k3.get("de_xuat") or []:
            if _la_dung(x.get("ghi_final")) and _s(x.get("khoi")) in KHOI:
                self.de_xuat[(_s(x.get("khoa_ghep")), _s(x["khoi"]))] = x
        self.manual: dict[tuple[str, str], str] = {}
        for x in lich_su or []:
            if _s(x.get("loai")) == "manual" and _s(x.get("khoi")) in KHOI:
                self.manual[(_s(x.get("khoa_ghep")), _s(x["khoi"]))] = _s(x.get("gia_tri"))
        self.khac_as_is_hang: dict[str, set[str]] = defaultdict(set)
        for ten, ds in {**(self.k2.get("khac_as_is") or {}), **(khac_as_is or {})}.items():
            self.khac_as_is_hang[ten] |= {_s(k) for k in ds}
        #: WO-463 S2: `A2-02_AS_IS_TRUOT` CHỈ do danh sách SỐNG của `do_a2_voi_raw` (tham số `khac_as_is`); A2 ⛔ biết AS-IS ⇒ khoá cùng tên trong `kq_a2` (nếu có) ⛔ tính là "đã đo".
        self.truot_do_duoc = MA_TRUOT in (khac_as_is or {})
        if not self.truot_do_duoc:
            self.khac_as_is_hang.pop(MA_TRUOT, None)
        for h in self.k2.get("hang_cho") or []:
            if _s(h.get("ly_do")) == "B_NHIEU_HD":
                self.khac_as_is_hang["A2-03_B_NHIEU_HD"].add(_s(h.get("khoa_ghep")))
        self.khac_as_is_la = sorted(set(self.khac_as_is_hang) - set(hd.MA_KHAC_AS_IS))

    def _suy_ky(self) -> str:
        c = Counter(d.ngay[:7] for d in self.dongs if _ngay(d.ngay))
        return c.most_common(1)[0][0] if c else ""


# ───────────────────────────── dựng ITL (khung 46 cột) ─────────────────────────────
def _hang_l1(d: Dong, st: State) -> dict:
    """Dòng L1 sau `GO_GHEP` (bản SAO; ⛔ sửa đầu vào)."""
    if d.kg not in st.go_ghep:
        return d.r
    r = dict(d.r)
    for chu in CHU_GO_GHEP:
        if chu in r:
            r[chu] = ""
    for chu in CHU_GO_GHEP_NEU_ENGINE:
        if chu in r and _nhan_nguon(d.nguon.get(chu), "ENGINE") == "ENGINE":
            r[chu] = ""
    return r


def _nguon_o_l1(d: Dong, chu: str, v: str) -> str:
    if not v:
        return "TRONG"
    return _nhan_nguon(d.nguon.get(chu), "RI" if chu in ("A", "B", "C", "D", "E", "F", "G") else "ENGINE")


def dung_o(ctx: Ctx, d: Dong, k: str, st: State, r: dict) -> O:
    rut = (d.kg, k) in st.bo_o
    raw = "" if rut else _g(r, CHU_KHOI[k])
    if la_o_loi(raw):
        raw = ""                                         # `iferror(…, "Need to manual input")` — MỘT luật ô lỗi: `fls.canon.o_loi` (bài `test_CHI_MOT_BAN_KHAI…`)
    o = O(cls=raw or NEED, cls_nguon=_nguon_o_l1(d, CHU_KHOI[k], raw) if raw else "ENGINE")
    o.manual = ctx.manual.get((d.kg, k), "")
    a3 = None if rut else ctx.de_xuat.get((d.kg, k))
    if a3 is not None and not raw and not o.manual:
        o.mid, o.mid_nguon = _s(a3.get("gia_tri")), _nguon_de_xuat(a3)
    else:
        o.mid = tinh_mid(o.cls, o.manual, MAC_DINH[k]) or ""
        o.mid_nguon = ("NGUOI" if o.manual else (o.cls_nguon if raw else "TRONG")) if o.mid else "TRONG"
    o.final = tinh_final(o.cls, o.mid) or ""
    o.final_nguon = o.cls_nguon if raw else (o.mid_nguon if o.final else "TRONG")
    return o


def dung_view(ctx: Ctx, st: State) -> dict[str, dict]:
    """kg → {"r": L1 sau sửa, "o": {khối: O}}."""
    ra = {}
    for d in ctx.dongs:
        r = _hang_l1(d, st)
        ra[d.kg] = {"r": r, "o": {k: dung_o(ctx, d, k, st, r) for k in KHOI}}
    return ra


def dung_itl(ctx: Ctx, view: dict[str, dict], chi_ky: bool = False) -> tuple[list[list[str]], list[list[str]]]:
    """`chi_ky=True` ⇒ chỉ dòng THUỘC kỳ (đầu ra xuất, WO-463 S3); mặc định toàn tập (A4-01 so L1↔ITL trên cả ngữ cảnh)."""
    gia, ngu = [], []
    for d in ctx.dongs:
        if chi_ky and d.kg not in ctx.khoa_ky:
            continue
        v = view[d.kg]
        r, o = v["r"], v["o"]
        g_, n_ = [], []
        for chu in CHU_ITL_A_R:
            if chu is None:
                no_dong = _g(r, CHU_NO_DONG)
                val = f"ITL#{no_dong}" if no_dong else ""
                g_.append(val)
                n_.append("ENGINE" if val else "TRONG")
                continue
            val = _g(r, chu)
            g_.append(val)
            n_.append(_nguon_o_l1(d, chu, val))
        for k in KHOI:
            x = o[k]
            g_ += [x.cls, x.manual, x.mid, x.final]
            n_ += ["ENGINE" if x.cls == NEED else x.cls_nguon, "NGUOI" if x.manual else "TRONG", x.mid_nguon, x.final_nguon]
        gia.append(g_)
        ngu.append(n_)
    return gia, ngu


# ───────────────────────────── các phép soát ─────────────────────────────
def _nhom_key(tk: str, cur: str, ngay: str) -> str:
    return f"{tk}|{cur}|{ngay}"


def _tong_nhom(rows: Iterable[tuple[str, str, str, Decimal, Decimal]]) -> dict[str, list]:
    t: dict[str, list] = {}
    for tk, cur, ngay, no, co in rows:
        a = t.setdefault(_nhom_key(tk, cur, ngay), [0, Decimal(0), Decimal(0)])
        a[0] += 1
        a[1] += no
        a[2] += co
    return t


def phep_a4_01(ctx: Ctx, itl: list[list[str]]) -> tuple[list[BatThuong], str]:
    """A4-01 — Σ + số dòng: tệp gốc = RI = L1 = ITL_ADJUST. ĐỎ ⇒ CHẶN xuất ITL_ADJUST."""
    bt: list[BatThuong] = []

    def do(ct: str) -> None:
        bt.append(BatThuong("A4-01", "DO", chi_tiet=ct))

    ho = [h for h in ("bank", "cash") if h in ctx.dc1]
    if not ho:
        ctx.chua_do.append("A4-01: `doi_chieu_a1` ⛔ có họ bank/cash — ⛔ đo được RI (mẫu số 0)")
        return bt, "CHUA_DO"
    ri_n, ri_no, ri_co = 0, Decimal(0), Decimal(0)
    for h in ho:
        dc = ctx.dc1[h] or {}
        sg = dc.get("sigma") or {}
        try:
            n_goc, n_ri, n_rong = int(dc["so_dong_goc"]), int(dc["so_dong_ri"]), int(dc.get("so_dong_rong", 0))
            no_ri, co_ri = Decimal(str(sg["no_ri"])), Decimal(str(sg["co_ri"]))
        except (KeyError, ValueError, InvalidOperation, TypeError):
            ctx.chua_do.append(f"A4-01: `doi_chieu_a1[{h}]` thiếu `so_dong_goc`/`so_dong_ri`/`sigma.no_ri`/`sigma.co_ri` — ⛔ đo được")
            return bt, "CHUA_DO"
        bo, ng = dc.get("dong_bo") or {}, dc.get("ngoai_ky") or {}
        n_bo, n_ng = int(bo.get("so", 0) or 0), int(ng.get("so", 0) or 0)
        if n_goc != n_ri + n_rong + n_bo + n_ng:
            do(f"{h}: số dòng gốc ≠ RI + rỗng + bỏ + ngoài kỳ ({n_goc} ≠ {n_ri}+{n_rong}+{n_bo}+{n_ng})")
        try:
            for ve, mong, ri_v in (("no", sg.get("no_mong"), no_ri), ("co", sg.get("co_mong"), co_ri)):
                if mong is None:                         # R1-01: vế Σ gốc↔RI ⛔ được biến mất im lặng ⇒ `chưa đo được` (Đ5)
                    ctx.chua_do.append(f"A4-01: `doi_chieu_a1[{h}]` thiếu `sigma.{ve}_mong` — ⛔ đo được vế Σ gốc↔RI")
                    return bt, "CHUA_DO"
                phu = Decimal(str(bo.get(ve, 0) or 0)) + Decimal(str(ng.get(ve, 0) or 0))
                if Decimal(str(mong)) != ri_v + phu:
                    do(f"{h}: Σ {'Nợ' if ve == 'no' else 'Có'} gốc ≠ RI + bỏ + ngoài kỳ (lệch khác 0)")
        except InvalidOperation:
            ctx.chua_do.append(f"A4-01: `doi_chieu_a1[{h}]` Σ ⛔ phải số — ⛔ đo được")
            return bt, "CHUA_DO"
        ri_n, ri_no, ri_co = ri_n + n_ri, ri_no + no_ri, ri_co + co_ri
    if ctx.so_hong:
        do(f"{len(ctx.so_hong)} dòng L1 có ô tiền ⛔ phải số")
    if ctx.trung_kg:
        do(f"{len(ctx.trung_kg)} khoá ghép trùng hoặc rỗng ở L1 (⛔ nối được)")
    if ctx.so_hong or ctx.trung_kg:
        return bt, "BAT_THUONG"
    l1 = [(d.tk, d.cur, d.ngay, d.no, d.co) for d in ctx.dongs]
    l1_no, l1_co = sum((x[3] for x in l1), Decimal(0)), sum((x[4] for x in l1), Decimal(0))
    if len(l1) != ri_n:
        do(f"số dòng L1 ≠ RI ({len(l1)} ≠ {ri_n})")
    if l1_no != ri_no:
        do("Σ Nợ L1 ≠ RI (lệch khác 0)")
    if l1_co != ri_co:
        do("Σ Có L1 ≠ RI (lệch khác 0)")
    # ITL (đọc LẠI từ lưới ITL đã dựng — độc lập với L1)
    i_ngay, i_cur, i_no, i_co, i_tk = (COT_ITL.index(x) for x in ("Ngày chứng từ", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản"))
    try:
        itl_r = [(h[i_tk], h[i_cur].upper(), h[i_ngay], _so(h[i_no]), _so(h[i_co])) for h in itl]
        if any(x[3] is None or x[4] is None for x in itl_r):
            raise ValueError
    except ValueError:
        do("ITL_ADJUST có ô tiền ⛔ phải số")
        return bt, "BAT_THUONG"
    if len(itl_r) != len(l1):
        do(f"số dòng ITL_ADJUST ≠ L1 ({len(itl_r)} ≠ {len(l1)})")
    g_l1, g_itl = _tong_nhom(l1), _tong_nhom(itl_r)
    ctx.dem["a4_01_nhom"] = len(g_l1)
    for k in sorted(set(g_l1) | set(g_itl)):
        if g_l1.get(k) != g_itl.get(k):
            do(f"nhóm {_bam8(k)}: L1 ≠ ITL_ADJUST (số dòng · Σ Nợ · Σ Có)")
    nhom_ri = {}
    for h in ho:
        nhom_ri.update(ctx.dc1[h].get(hd.KHOA_DOI_CHIEU_THEO_NHOM) or {})
    if nhom_ri:
        ctx.dem["a4_01_nhom_ri"] = len(nhom_ri)
        for k in sorted(set(nhom_ri) | set(g_l1)):
            a = nhom_ri.get(k)
            b = g_l1.get(k)
            mong = None if a is None else [int(a["n"]), Decimal(str(a["no"])), Decimal(str(a["co"]))]
            if mong != b:
                do(f"nhóm {_bam8(k)}: RI ≠ L1 (số dòng · Σ Nợ · Σ Có)")
    else:
        ctx.dem["a4_01_nhom_ri"] = 0
    return bt, ("BAT_THUONG" if bt else "XANH")


def phep_a4_02(ctx: Ctx, view, chi: set | None) -> list[BatThuong]:
    """A4-02 — OP-03: một Reference number ↔ một ID PMLine."""
    theo_ref: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for d in ctx.dongs:
        line = _g(view[d.kg]["r"], CHU_PM_LINE)
        if d.ref and line:
            theo_ref[d.ref][line].append(d.kg)
    ra = []
    for ref, lines in theo_ref.items():
        if len(lines) > 1:
            for kgs in lines.values():
                for kg in kgs:
                    if chi is None or kg in chi:
                        ra.append(BatThuong("A4-02", "CO", kg, "", f"ref {_bam8(ref)}: {len(lines)} ID PMLine khác nhau", "GO_GHEP", co_pm=True))
    return ra


def phep_a4_03(ctx: Ctx, view, chi: set | None) -> tuple[list[BatThuong], str]:
    """A4-03 — AK = FALSE (LE của PM ≠ LE của Source)."""
    co_cot = [_lay(view[d.kg]["r"], CHU_AK)[0] for d in ctx.dongs]
    if ctx.dongs and not any(co_cot):
        if chi is None:
            ctx.chua_do.append("A4-03: L1 ⛔ có cột AK (`MID I DoubleCheck LE [AK]`) — ⛔ đo được")
        return [], "CHUA_DO"
    ra = [BatThuong("A4-03", "CO", d.kg, "", "AK = FALSE", "GO_GHEP", co_pm=bool(_g(view[d.kg]["r"], CHU_PM_LINE)))
          for d in ctx.dongs if _g(view[d.kg]["r"], CHU_AK).upper() == "FALSE" and (chi is None or d.kg in chi)]
    return ra, ("BAT_THUONG" if ra else "XANH")


def phep_a4_04(ctx: Ctx, view, chi: set | None) -> list[BatThuong]:
    """A4-04 — ô có Manual mà Final ≠ Manual vì Classifying ưu tiên (INV-I16)."""
    ra = []
    for d in ctx.dongs:
        if chi is not None and d.kg not in chi:
            continue
        for k in KHOI:
            o = view[d.kg]["o"][k]
            if o.manual and o.manual != "Input here" and o.cls != NEED and o.final != o.manual:
                ra.append(BatThuong("A4-04", "CO", d.kg, k, "Classifying ưu tiên: Manual ≠ Final", "DOI_NHAN", o.final_nguon,
                                    co_pm=bool(_g(view[d.kg]["r"], CHU_PM_LINE))))
    return ra


def phep_a4_05(ctx: Ctx, view, chi: set | None) -> list[BatThuong]:
    """A4-05 — Final = mặc định cũ (TO-BE phải 0). GIẢ ĐỊNH 5: chỉ ĐỎ khi nguồn ô là RULE/MODEL/NGUOI; nguồn dữ liệu ⇒ ĐẾM."""
    ra = []
    for d in ctx.dongs:
        if chi is not None and d.kg not in chi:
            continue
        for k in KHOI:
            o = view[d.kg]["o"][k]
            if MAC_DINH[k] is None or o.final != MAC_DINH[k]:
                continue
            ng = o.final_nguon.split(":")[0]
            if ng in NGUON_DU_LIEU:
                if chi is None:
                    ctx.dem["a4_05_mac_dinh_tu_nguon_that"] += 1
                continue
            phep = "DUA_HANG_CHO" if ng in NGUON_DUNG_DE_XUAT_TAY else "DOI_NHAN"
            ra.append(BatThuong("A4-05", "DO", d.kg, k, f"Final = mặc định cũ của khối (nguồn {ng})", phep, ng,
                                co_pm=bool(_g(view[d.kg]["r"], CHU_PM_LINE))))
    return ra


def phep_a4_06(ctx: Ctx, view, chi: set | None) -> list[BatThuong]:
    """A4-06 — mã PM trong Diễn giải mâu thuẫn dòng đã ghép (ID PMSlip)."""
    ra = []
    for d in ctx.dongs:
        if chi is not None and d.kg not in chi:
            continue
        slip = _g(view[d.kg]["r"], CHU_PM_SLIP)
        ma = set(_RE_MA_PM.findall(_g(d.r, CHU_DG)))
        if slip and ma and slip not in ma:
            ra.append(BatThuong("A4-06", "CO", d.kg, "", f"Diễn giải nêu {len(ma)} mã PM ≠ ID PMSlip của dòng ghép", "GO_GHEP", co_pm=True))
    return ra


def phep_a4_07(ctx: Ctx, view) -> tuple[list[BatThuong], dict, str]:
    """A4-07 — CCR vế Accounting theo `Mã TK`: dư(ngày) = dư(ngày−1) + Σ Nợ − Σ Có. Treasury · EBA · DIF = `chưa đo được` (D8)."""
    bt: list[BatThuong] = []
    if not ctx.ky:
        ctx.chua_do.append("A4-07: ⛔ xác định kỳ (`ky`) — ⛔ dựng cột ngày")
        return bt, {"cot": [], "hang": []}, "CHUA_DO"
    co_so = [d for d in ctx.dongs if d.kg in ctx.khoa_ky and d.no is not None and d.co is not None]
    if co_so and not any(d.ma_tk for d in co_so):                              # WO-463 S4: ⛔ "0 nhóm" xanh khi mọi dòng của kỳ thiếu Mã TK
        ctx.chua_do.append(f"A4-07: `Mã TK` rỗng ở MỌI dòng ({len(co_so)}/{len(co_so)} dòng kỳ {ctx.ky}) — ⛔ dựng được CCR (RI dựng từ `hd.MAU_MA_TK`?)")
        return bt, {"cot": [], "hang": []}, "CHUA_DO"
    y, m = int(ctx.ky[:4]), int(ctx.ky[5:7])
    d0 = dt.date(y, m, 1)
    d1 = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))
    ngay = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    chi = {n.isoformat(): j for j, n in enumerate(ngay)}
    o: dict[tuple, dict] = {}
    for d in ctx.dongs:
        if d.no is None or d.co is None:
            continue
        if not d.ma_tk:
            bt.append(BatThuong("A4-07", "CO", d.kg, "", "dòng ⛔ có Mã TK (Source ⛔ khớp mẫu) — ra khỏi CCR", "", co_pm=False))
            continue
        if d.ngay[:10] not in chi:
            bt.append(BatThuong("A4-07", "CO", d.kg, "", "ngày ngoài kỳ — ra khỏi CCR", ""))
            continue
        a = o.setdefault((d.le, d.ma_tk, d.cur), {"no": [Decimal(0)] * len(ngay), "co": [Decimal(0)] * len(ngay), "dong": []})
        j = chi[d.ngay[:10]]
        a["no"][j] += d.no
        a["co"][j] += d.co
        a["dong"].append((j, d.no - d.co))
    cot = list(CCR_NHAN) + [nhan_ngay(n) for n in ngay]
    hang = []
    for (le, ma_tk, cur) in sorted(o):
        a = o[(le, ma_tk, cur)]
        rong = [x - y_ for x, y_ in zip(a["no"], a["co"])]
        luy, c = [], Decimal(0)
        for x in rong:
            c += x
            luy.append(c)
        for j in range(len(ngay)):                                   # đường ĐỘC LẬP: lũy kế đọc thẳng từ dòng, so với lũy kế chạy
            doc_lap = sum((v for (jj, v) in a["dong"] if jj <= j), Decimal(0))
            if doc_lap != luy[j]:
                bt.append(BatThuong("A4-07", "DO", "", "", f"lũy kế ngày {j + 1} của một Mã TK ≠ dư(ngày−1) + Σ Nợ − Σ Có", ""))
                break
        for ten, vs in zip(CCR_DONG_ACCOUNTING + (CCR_DONG_LUY_KE,), (a["no"], a["co"], rong, luy)):
            hang.append([le, "", cur, ma_tk, "Accounting", ten] + [_chu_tien(v) for v in vs])
        for ten in CCR_DONG_TRONG:
            hang.append([le, "", cur, ma_tk, "Treasury/DIF", ten] + [CCR_CHUA_DO] * len(ngay))
    ctx.dem["ccr_ma_tk"] = len(o)
    ctx.dem["ccr_dong"] = len(hang)
    return bt, {"cot": cot, "hang": hang}, ("BAT_THUONG" if bt else "XANH")


def phep_a4_08(ctx: Ctx) -> tuple[list[BatThuong], str]:
    """A4-08 — Σ phân bổ PLT = PE / PM từng vendor-tháng (1e-6). Đọc `kq_a2["plt_phan_bo"]` (`COT_PLT_PHAN_BO`); rỗng mà lô có hàng PLT ⇒ `chưa đo được` (ĐỎ — Đ5)."""
    plt = ctx.k2.get("plt") or []
    pb = ctx.k2.get("plt_phan_bo") or []
    ctx.dem["a4_08_vendor_thang"] = 0
    if not plt and not pb:
        return [], "KHONG_AP_DUNG"
    if not pb:
        ctx.chua_do.append(f"A4-08: {len(plt)} hàng PLT mà `plt_phan_bo` RỖNG — ⛔ đo được (A2 chưa có `pe_cdt1`; Đ5)")
        return [], "CHUA_DO"
    cot_can = hd.COT_PLT_PHAN_BO
    if not all(all(c in r for c in cot_can) for r in pb):
        ctx.chua_do.append(f"A4-08: `plt_phan_bo` thiếu cột trong {list(cot_can)} — ⛔ đo được")
        return [], "CHUA_DO"
    nhom: dict[tuple, list] = defaultdict(list)
    for r in pb:
        nhom[(_s(r["Mã đối tác (ID Payee)"]), _s(r["yyyymm"]))].append(r)
    ra = []
    try:
        for k, rs in sorted(nhom.items()):
            pe, pm = {Decimal(_s(r["pe"])) for r in rs}, {Decimal(_s(r["pm"])) for r in rs}
            s_pe = sum((Decimal(_s(r["chia_pe"])) for r in rs), Decimal(0))
            s_pm = sum((Decimal(_s(r["chia_pm"])) for r in rs), Decimal(0))
            if len(pe) > 1 or len(pm) > 1:
                ra.append(BatThuong("A4-08", "DO", chi_tiet=f"vendor-tháng {_bam8('|'.join(k))}: PE/PM khai ⛔ nhất quán giữa các hàng"))
            elif abs(s_pe - next(iter(pe))) > DUNG_SAI_PLT or abs(s_pm - next(iter(pm))) > DUNG_SAI_PLT:
                ra.append(BatThuong("A4-08", "DO", chi_tiet=f"vendor-tháng {_bam8('|'.join(k))}: Σ phân bổ ≠ PE/PM (> 1e-6)"))
    except InvalidOperation:
        ctx.chua_do.append("A4-08: cột phân bổ PLT ⛔ phải số — ⛔ đo được")
        return [], "CHUA_DO"
    ctx.dem["a4_08_vendor_thang"] = len(nhom)
    return ra, ("BAT_THUONG" if ra else "XANH")


def phep_a4_09(ctx: Ctx, view) -> tuple[list[BatThuong], str]:
    """A4-09 — lỗi CẤU HÌNH có tên (ĐỎ), ⛔ tự sửa (R1-02: `DUA_HANG_CHO` dòng L1 ⛔ xoá được lỗi cấu hình; ⛔ V2; `ket` ⛔ DAT tới khi cấu hình sửa).
    · (a) vendor của hàng PLT ∉ IX.VEN · (b) dòng IX.VEN có `cach_tinh` ∉ {Max · VD341 · VD428 · VD444 · VD62 · thường} hay CDT1 ∉ danh sách CDT1
      — `cach_tinh` là thuộc tính của dòng IX.VEN (⛔ cột PLT; quyết orchestrator R1-03, ⛔ đổi hợp đồng) nên TRA theo vendor.
    · (c) ô Final có vendor ∉ IX.VEN hoặc CDT1 ∉ danh sách (chỉ báo, kèm `khoa_ghep`).
    `tham_chieu`: `ven` = {vendor: [cach_tinh của các dòng IX.VEN]} · `cdt1` · `cach_tinh` (tập hợp lệ; vắng ⇒ `NHAN_RIENG` + `thường`) · `ven_cdt1` (tuỳ chọn)."""
    tc = ctx.tc or {}
    ctx.dem["a4_09_ven_dong"] = ctx.dem["a4_09_plt_dong"] = 0
    ven = tc.get("ven")
    if not isinstance(ven, Mapping) or not ven or tc.get("cdt1") is None:
        ctx.chua_do.append("A4-09: ⛔ có danh mục `ven` ({vendor: [cach_tinh]}, không rỗng) · `cdt1` (`--tham-chieu` hay ảnh cấu hình) — ⛔ đo được")
        return [], "CHUA_DO"
    hop_le = set(tc.get("cach_tinh") or (*NHAN_RIENG, NHAN_THUONG))
    ra: list[BatThuong] = []
    for v, cts in sorted(ven.items()):                                   # (b) cấu hình IX.VEN
        for ct in sorted(set(map(str, cts or ()))):
            ctx.dem["a4_09_ven_dong"] += 1
            if ct not in hop_le:
                ra.append(BatThuong("A4-09", "DO", chi_tiet=f"IX.VEN: vendor {v} có cach_tinh ngoài tập hợp lệ: {ct}"))
    for v, cs in sorted((tc.get("ven_cdt1") or {}).items()):
        for c in sorted(set(map(str, cs or ()))):
            if c not in tc["cdt1"]:
                ra.append(BatThuong("A4-09", "DO", chi_tiet=f"IX.VEN: vendor {v} có cdt1 ngoài danh sách CDT1: {c}"))
    for r in ctx.k2.get("plt") or []:                                    # (a) vendor của hàng PLT
        ctx.dem["a4_09_plt_dong"] += 1
        pv = _s(r.get("Mã đối tác (ID Payee)"))
        if pv and pv not in ven:
            ra.append(BatThuong("A4-09", "DO", _s(r.get("khoa_ghep")), "", f"PLT: vendor ngoài IX.VEN: {pv}"))
    for d in ctx.dongs:                                                  # (c) ô Final
        for k, ten, ds in (("cdt1", "cdt1", tc["cdt1"]), ("id_payee", "vendor", ven)):
            o = view[d.kg]["o"][k]
            if o.final and o.final not in ds:
                ra.append(BatThuong("A4-09", "DO", d.kg, k, f"{ten} ngoài danh mục: {o.final}", "", nguon_o=o.final_nguon.split(":")[0]))
    return ra, ("BAT_THUONG" if ra else "XANH")


def phep_a4_10(ctx: Ctx) -> tuple[list[BatThuong], str]:
    """A4-10 — H1000: Σ H1000 = tiền bank theo Số CT (VND 1.000; ngoại tệ 0). GIẢ ĐỊNH: tiền = PS Nợ + PS Có (cùng phép `pm_join`)."""
    h1 = ctx.k2.get("h1000") or []
    if not h1:
        return [], "KHONG_AP_DUNG"
    theo_ref: dict[str, Decimal] = defaultdict(Decimal)
    kg_ref: dict[str, str] = {}
    for d in ctx.dongs:
        if d.no is not None and d.co is not None:
            theo_ref[d.ref] += d.no + d.co
            kg_ref.setdefault(d.ref, d.kg)
    tong_h: dict[str, Decimal] = defaultdict(Decimal)
    for r in h1:
        ref = canon_ref(_s(r.get("Số chứng từ"))) or _s(r.get("Số chứng từ")).upper()
        a, b = _so(_s(r.get("PS Nợ"))), _so(_s(r.get("PS Có")))
        if a is None or b is None:
            ctx.chua_do.append("A4-10: ô tiền H1000 ⛔ phải số — ⛔ đo được")
            return [], "CHUA_DO"
        tong_h[ref] += a + b
    ra = []
    cur_ref = {d.ref: d.cur for d in ctx.dongs}
    # `R-A2-PM-H1000-LECH` (A2-07): HD/CDT1 của dòng bank (từ PM) ≠ nhãn H1000 cùng Số CT — PM THẮNG, A4 chỉ LIỆT KÊ (⛔ sửa)
    bank_theo_ref: dict[str, list[Dong]] = defaultdict(list)
    for d in ctx.dongs:
        bank_theo_ref[d.ref].append(d)
    da_bao: set[tuple[str, str]] = set()
    for r in h1:
        ref = canon_ref(_s(r.get("Số chứng từ"))) or _s(r.get("Số chứng từ")).upper()
        for d in bank_theo_ref.get(ref, []):
            for ten, chu, cot in (("HD", CHU_KHOI["hd"], "Budget Code (HDCode)"), ("CDT1", CHU_KHOI["cdt1"], "Chủ dự toán (CDT1)")):
                pm, hk = _g(d.r, chu), _s(r.get(cot))
                if pm and hk and pm != hk and (d.kg, ten) not in da_bao:
                    da_bao.add((d.kg, ten))
                    ra.append(BatThuong("A4-10", "CO", d.kg, "hd" if ten == "HD" else "cdt1", f"R-A2-PM-H1000-LECH: {ten} từ PM ≠ nhãn H1000 cùng Số CT (PM thắng)"))
    for ref, t in sorted(tong_h.items()):
        if ref not in theo_ref:
            ra.append(BatThuong("A4-10", "CO", chi_tiet=f"H1000 Số CT {_bam8(ref)} ⛔ có ở bank"))
            continue
        ds = DUNG_SAI_VND if cur_ref.get(ref) == "VND" else Decimal(0)
        if abs(t - theo_ref[ref]) > ds:
            ra.append(BatThuong("A4-10", "CO", kg_ref[ref], "", f"Σ H1000 ≠ tiền bank theo Số CT {_bam8(ref)} (> {ds})"))
    return ra, ("BAT_THUONG" if ra else "XANH")


def phep_a4_13(ctx: Ctx) -> tuple[list[BatThuong], str]:
    """A4-13 — `ITL ID` PLT trỏ đúng dòng GL cùng vendor · tháng (· tiền khi hàng PLT mang `PM Amount`)."""
    plt = ctx.k2.get("plt") or []
    if not plt:
        return [], "KHONG_AP_DUNG"
    ra = []
    for r in plt:
        kg = _s(r.get("khoa_ghep"))
        d = ctx.theo_kg.get(kg)
        if d is None:
            ra.append(BatThuong("A4-13", "CO", kg, "", "PLT trỏ dòng GL ⛔ có ở L1"))
            continue
        m = _RE_KHOA_B.match(_s(r.get("Khoá B")))
        payee_dong = _g(d.r, CHU_KHOI["id_payee"])
        if not _la_dung(r.get("co_lech_payee")) and payee_dong != _s(r.get("Mã đối tác (ID Payee)")):
            ra.append(BatThuong("A4-13", "CO", kg, "", "vendor của dòng GL ≠ vendor PLT"))
        if m:
            bd = _g(d.r, CHU_KHOI["svc_start"]).replace("-", "")[:6]
            if bd and bd != m["ym"]:
                ra.append(BatThuong("A4-13", "CO", kg, "", "tháng bắt đầu dịch vụ của dòng GL ≠ tháng ở `Khoá B`"))
    return ra, ("BAT_THUONG" if ra else "XANH")


def phep_a4_14(ctx: Ctx) -> tuple[list[BatThuong], str]:
    """A4-14 — tháng lương nạp hai lần (AS-IS PIT 2025-6 · 2025-9) ⇒ cờ "khác AS-IS có tên"."""
    h1 = ctx.k2.get("h1000") or []
    if not h1:
        return [], "KHONG_AP_DUNG"
    nhom: dict[tuple, Counter] = defaultdict(Counter)
    for r in h1:
        nhom[(_s(r.get("Loại sổ")), _s(r.get("Kỳ lương")))][tuple(_s(r.get(c)) for c in ("Số chứng từ", "PS Nợ", "PS Có", "Budget Code (HDCode)",
                                                                                   "Chủ dự toán (CDT1)", "LE"))] += 1
    ra = []
    for (loai, ky), c in sorted(nhom.items()):
        lap = sum(n - 1 for n in c.values() if n > 1)
        if lap:
            if ky == ctx.ky:                                    # WO-463 S3: bất thường CỦA KỲ — tháng lương khác ⇒ chỉ gán nhãn dưới (HD1), ⛔ đếm vào kỳ này
                ra.append(BatThuong("A4-14", "CO", chi_tiet=f"{loai} {ky}: {lap} dòng H1000 nạp lặp (khác AS-IS)"))
            for r in h1:                                       # dòng bank mà dòng H1000 lặp trỏ tới ⇒ ô "khác AS-IS có tên" của HD1
                if (_s(r.get("Loại sổ")), _s(r.get("Kỳ lương"))) == (loai, ky) and _s(r.get("khoa_ghep")):
                    ctx.khac_as_is_hang["A4-14_LUONG_HAI_LAN"].add(_s(r["khoa_ghep"]))
    return ra, ("BAT_THUONG" if ra else "XANH")


def phep_a4_15(ctx: Ctx, view) -> tuple[list[BatThuong], str]:
    """A4-15 — HD cần phân bổ mà ⛔ Method (`API | API` · `BUT | Travel Cost`) — `Mapping Master` K/L."""
    tc = ctx.tc or {}
    if tc.get("hd_can_phan_bo") is None:
        ctx.chua_do.append("A4-15: ⛔ có `hd_can_phan_bo` (`--tham-chieu`) — ⛔ đo được")
        return [], "CHUA_DO"
    ra = [BatThuong("A4-15", "CO", d.kg, "hd", "HD cần phân bổ mà thiếu Method", "")
          for d in ctx.dongs if view[d.kg]["o"]["hd"].final in tc["hd_can_phan_bo"] and not tc["hd_can_phan_bo"][view[d.kg]["o"]["hd"].final]]
    return ra, ("BAT_THUONG" if ra else "XANH")


def phep_nguon(ctx: Ctx) -> list[BatThuong]:
    """C-02 — mỗi ô ra có NGUỒN ∈ `NGUON_O` (nhãn lạ ở `l1_nguon` ⇒ bất thường)."""
    ra = []
    for d in ctx.dongs:
        for ten, lb in d.nguon.items():
            if ten != "khoa_ghep" and _s(lb) and _s(lb).split(":")[0] not in hd.NGUON_O:
                ra.append(BatThuong("C-02", "DO", d.kg, "", "nhãn nguồn ô ngoài `NGUON_O`"))
                break
    return ra


# ───────────────────────────── A4-12 HD1 ─────────────────────────────
def _goc_khoa(kg: str) -> tuple[str, int]:
    m = _RE_KG.match(kg)
    return (m["b"], int(m["n"])) if m and m["n"] else (kg, 1)


MA_TRUOT = "A2-02_AS_IS_TRUOT"                        # WO-463 S2: danh sách dòng do `tools/do_a2_voi_raw.py` đo trên sổ RAW SỐNG (một bản khai)


def _hinh_a(ctx: Ctx) -> set[str]:
    """`khoa_ghep` của dòng FLS ghép HÌNH A (R2-05 · WO-463 S1): (i) ô `N` (`ID PMLine`) CÓ GIÁ TRỊ — A2 thật gán nguồn ô ấy là `RI`, ⛔ `ENGINE` (KQ-462: 83/83 · 0) · (ii) `Số CT` chỉ MỘT dòng L1 (⛔ N bank × PM) ·
    (iii) `ID PMLine` chỉ MỘT dòng L1 · (iv) chỉ mục `kq_a2["pm"]` có ĐÚNG MỘT dòng PM mang `Reference number` ấy (⛔ 1 bank × N PM = hình B). Thiếu `pm` ⇒ rỗng."""
    ref_n = Counter(d.ref for d in ctx.dongs if d.ref)
    line_n = Counter(d.pm_line for d in ctx.dongs if d.pm_line)
    pm_n = Counter((canon_ref(_s(r.get(COT_PM_REF))) or _s(r.get(COT_PM_REF)).upper()) for r in ctx.k2.get("pm") or [])
    return {d.kg for d in dongs_ghep(ctx) if ref_n[d.ref] == 1 and line_n[d.pm_line] == 1 and pm_n.get(d.ref, 0) == 1}


def dongs_ghep(ctx: Ctx) -> list[Dong]:
    return [d for d in ctx.dongs if d.pm_line]


def phep_a4_12(ctx: Ctx, view, dap_an) -> tuple[dict, str]:
    """A4-12 — % ô Final 7 khối khớp đáp án AS-IS; ô "khác AS-IS có tên" ⛔ tính trượt, in riêng theo tên."""
    if dap_an is None:
        return {"cot": [], "hang": [], "tom_tat": {}}, "KHONG_AP_DUNG"
    if ctx.khac_as_is_la:
        ctx.chua_do.append(f"A4-12: {len(ctx.khac_as_is_la)} nhãn `khac_as_is` ⛔ thuộc `MA_KHAC_AS_IS` ({', '.join(ctx.khac_as_is_la)}) — ⛔ đo được")
    theo: dict[str, list[dict]] = defaultdict(list)
    for x in dap_an:
        if not ctx.ky or _s(x.get("ky")) == ctx.ky:
            theo[_s(x.get("khoa_ghep"))].append(x)
    so, khop, lech, trong = Counter(), Counter(), Counter(), Counter()
    khac: Counter = Counter()
    khac_theo_khoi: Counter = Counter()
    n_dong = 0
    hinh_a = _hinh_a(ctx) & ctx.khoa_ky                                    # hình A CỦA KỲ (KQ-462: 2.437 toàn tập vs 83 kỳ 09)
    do_duoc = ctx.truot_do_duoc
    gan = len(ctx.khac_as_is_hang.get(MA_TRUOT, set()) & ctx.khoa_ky) if do_duoc else 0
    ten_cua: dict[str, list[str]] = defaultdict(list)
    for ten, ks in ctx.khac_as_is_hang.items():
        for k_ in ks:
            ten_cua[k_].append(ten)
    for d in ctx.dongs:
        b, n = _goc_khoa(d.kg)
        ds = theo.get(b) or []
        if n > len(ds):
            continue
        x = ds[n - 1]
        n_dong += 1
        for k in KHOI:
            mong = x["final"].get(k) if isinstance(x.get("final"), dict) else None
            if mong in (None, ""):
                continue
            o = view[d.kg]["o"][k]
            ten = list(ten_cua.get(d.kg, []))
            if (o.cls_nguon == "PLT" and o.cls != NEED) or (o.final and o.final_nguon == "PLT"):
                ten.append("A2-08_PLT_N")
            elif (o.cls_nguon == "H1000" and o.cls != NEED) or (o.final and o.final_nguon == "H1000"):
                ten.append("A2-07_H1000")
            if ten:
                khac[ten[0]] += 1
                khac_theo_khoi[k] += 1
                continue
            so[k] += 1
            if o.final == _s(mong):
                khop[k] += 1
            elif not o.final:
                trong[k] += 1
            else:
                lech[k] += 1
    n_hinh_a = len(hinh_a)
    ctx.dem["a4_12_as_is_truot_dong"], ctx.dem["a4_12_hinh_a_dong"] = gan, n_hinh_a            # in vào HD1 (BAO_CAO)
    ctx.dem["a4_12_as_is_truot_do_duoc"] = int(do_duoc)
    ctx.dem["a4_12_as_is_truot_mong"] = -1 if ctx.truot_mong is None else ctx.truot_mong
    if not do_duoc:
        ctx.chua_do.append(f"A4-12: `{MA_TRUOT}` chưa đo — ⛔ có danh sách AS-IS trượt SỐNG (`tools/do_a2_voi_raw.py --ghi-as-is-truot`); ⛔ gán 0 im lặng (Đ5)")
    elif ctx.truot_mong is None:
        ctx.chua_do.append(f"A4-12: `{MA_TRUOT}` có danh sách sống mà ⛔ khai `mong` (số của chính lượt `do_a2_voi_raw`) — ⛔ so được (Đ5)")
    elif gan != ctx.truot_mong:
        ctx.chua_do.append(f"A4-12: `{MA_TRUOT}` gán {gan} dòng thuộc kỳ ≠ mong {ctx.truot_mong} (số của chính lượt `do_a2_voi_raw`) — khoá lệch/ngoài L1 hoặc sổ sống đổi")
    if gan and not (ctx.k2.get("pm") or []):
        ctx.chua_do.append(f"A4-12: {gan} dòng `{MA_TRUOT}` mà `kq_a2` ⛔ có chỉ mục `pm` — ⛔ xác định hình A ⇒ ⛔ gán (Đ5)")
    elif gan > n_hinh_a:
        ctx.chua_do.append(f"A4-12: số dòng `{MA_TRUOT}` {gan} > số dòng hình A của kỳ {n_hinh_a} ⇒ danh sách rộng quá — ⛔ tin HD1")
    if n_dong == 0:
        ctx.chua_do.append("A4-12: 0 dòng L1 nối được đáp án — ⛔ đo được (Đ3)")
        return {"cot": list(COT_HD1), "hang": [], "tom_tat": {"mau_so": 0, "so_dong_noi": 0}}, "CHUA_DO"
    hang = []
    for k in KHOI:
        hang.append([k, str(so[k]), str(khop[k]), str(lech[k]), str(trong[k]), str(khac_theo_khoi[k]),
                     (format((Decimal(100) * khop[k] / so[k]).quantize(Decimal("0.01")), "f") if so[k] else "")])
    T = lambda c: sum(c.values())  # noqa: E731
    hang.append(["TONG", str(T(so)), str(T(khop)), str(T(lech)), str(T(trong)), str(T(khac_theo_khoi)),
                 format((Decimal(100) * T(khop) / T(so)).quantize(Decimal("0.01")), "f") if T(so) else ""])
    if T(so) == 0:
        ctx.chua_do.append("A4-12: mẫu số 0 (mọi ô đáp án đều thuộc `khác AS-IS` hoặc rỗng) — ⛔ đo được (Đ3)")
        return ({"cot": list(COT_HD1), "hang": hang, "tom_tat": {"mau_so": 0, "khac_as_is": dict(khac), "so_dong_noi": n_dong}}, "CHUA_DO")
    return ({"cot": list(COT_HD1), "hang": hang,
             "tom_tat": {"mau_so": T(so), "khop": T(khop), "lech": T(lech), "trong": T(trong), "khac_as_is": dict(khac), "so_dong_noi": n_dong}},
            "XANH")


# ───────────────────────────── A4-11 mô hình ─────────────────────────────
HE_THONG_A4 = (
    "Bạn là Auditor (Agent 4) của sổ ITL. Bạn KHÁC mô hình của Agent 1–3. Mỗi mục là MỘT bất thường do MÃ phát hiện, kèm mã phép soát, "
    "tên khối, nhãn nguồn ô và `goi_y_ma`. Chọn cho mỗi mục MỘT phép sửa trong {GO_GHEP, DUA_HANG_CHO, DOI_NHAN} và nói lý do ngắn "
    "(không chép lại số liệu). GO_GHEP = gỡ dòng khỏi dòng lệnh PM đã ghép; DUA_HANG_CHO = rút ô máy điền, đưa hàng chờ người; "
    "DOI_NHAN = đề xuất đổi nhãn, luôn do người duyệt. Trả đúng MỘT đối tượng JSON {<id>: {\"phep\": \"...\", \"ly_do\": \"...\"}} — "
    "không có chữ nào ngoài JSON.")


def _hop_le(phep: str, b: BatThuong) -> bool:
    return (phep == "DUA_HANG_CHO") or (phep == "GO_GHEP" and b.co_pm) or (phep == "DOI_NHAN" and bool(b.khoi))


def _phep_ma(b: BatThuong) -> str:
    return PHEP_MAC_DINH.get(b.ma) or b.phep_goi_y or "DUA_HANG_CHO"


def _hoi_mo_hinh(ctx: Ctx, ncc, ma_mo_hinh: str, ds: list[BatThuong], che_do: str | None) -> dict[int, dict]:
    """→ {chỉ số: {phep, ly_do}}. Lỗi nhà cung cấp/che/JSON ⇒ lô ấy KHÔNG có phép của mô hình (mã dùng phép mặc định) + `ctx.chua_do` ⇒ `ket` ĐỎ (Đ5)."""
    ra: dict[int, dict] = {}
    for j in range(0, len(ds), LO_MO_HINH):
        lo = list(enumerate(ds[j:j + LO_MO_HINH], j))
        nd = {"bat_thuong": [{"id": f"x{i + 1}", "ma": b.ma, "khoi": b.khoi, "nguon": b.nguon_o, "goi_y_ma": _phep_ma(b)} for i, b in lo]}
        yc = {"model": ma_mo_hinh, "max_tokens": 4000, "system": HE_THONG_A4,
              "messages": [{"role": "user", "content": json.dumps(nd, ensure_ascii=False)}]}
        try:
            yc_che, _ = che_mod.che_yeu_cau(yc, che_do or che_mod.CHE_DO_MAC_DINH)
            tl = ncc.goi(yc_che)
            ctx.dem["a4_goi_mo_hinh"] += 1
            if tl.get("stop_reason") != "end_turn":
                raise LoiA4(f"mô hình dừng `{tl.get('stop_reason')}`")
            van = "".join(k.get("text", "") for k in tl.get("content", []) if k.get("type") == "text")
            kq = doc_json_tra_loi(van, "end_turn")
        except Exception as e:  # noqa: BLE001 — mọi lỗi nhà cung cấp/che/JSON ⇒ phép mặc định của MÃ + ĐỎ có tên
            ctx.chua_do.append(f"A4-11: lô mô hình {j // LO_MO_HINH + 1} lỗi `{type(e).__name__}` — dùng phép mặc định của mã")
            continue
        for i, _b in lo:
            x = kq.get(f"x{i + 1}")
            if isinstance(x, dict):
                ra[i] = {"phep": _s(x.get("phep")), "ly_do": _s(x.get("ly_do"))[:200]}
    return ra


# ───────────────────────────── chạy các phép ─────────────────────────────
def chay_phep_cap_dong(ctx: Ctx, view, chi: set | None) -> tuple[list[BatThuong], dict[str, str]]:
    bt: list[BatThuong] = []
    tt: dict[str, str] = {}
    bt += phep_a4_02(ctx, view, chi)
    r03, tt["A4-03"] = phep_a4_03(ctx, view, chi)
    bt += r03
    bt += phep_a4_04(ctx, view, chi)
    bt += phep_a4_05(ctx, view, chi)
    bt += phep_a4_06(ctx, view, chi)
    return bt, tt


def _tt_phep(bt: list[BatThuong], ma: str) -> str:
    return "BAT_THUONG" if any(b.ma == ma for b in bt) else "XANH"


def soat(doi_chieu_a1: dict, kq_a2: dict, kq_a3: dict, ncc=None, *, ky: str | None = None, lich_su: Iterable[dict] = (),
         tham_chieu: dict | None = None, dap_an_hd1: list[dict] | None = None, khac_as_is: dict | None = None,
         mo_hinh_a4: str | None = None, mo_hinh_lam: Iterable[str] = (), tu_ap: bool = True, che_do: str | None = None,
         as_is_truot_mong: int | None = None) -> dict:
    mo_hinh_lam = tuple(mo_hinh_lam)
    if ncc is not None:
        if not mo_hinh_a4 or not mo_hinh_lam:
            raise LoiA4("có nhà cung cấp mà ⛔ khai `mo_hinh_a4` + `mo_hinh_lam` — ⛔ kiểm luật hai mô hình")
        if mo_hinh_a4 in mo_hinh_lam:
            raise LoiA4(f"luật hai mô hình: A4 `{mo_hinh_a4}` trùng mô hình agent làm {sorted(mo_hinh_lam)}")
    ctx = Ctx(doi_chieu_a1, kq_a2, kq_a3, ky, list(lich_su), tham_chieu, khac_as_is)
    ctx.truot_mong = as_is_truot_mong
    if ctx.ngay_hong:
        ctx.chua_do.append(f"A4: {len(ctx.ngay_hong)} dòng L1 có ngày rỗng hoặc ⛔ dạng ISO `YYYY-MM-DD` — ⛔ xác định thuộc kỳ nào ⇒ ⛔ đo được (Đ5; ⛔ in giá trị ô)")
    if ctx.ky and not ctx.khoa_ky:                                                 # KQ-465 R1-01 (Đ3): mẫu số 0 ⇒ ĐỎ, ⛔ "0 dòng · KẾT ĐẠT"
        ctx.chua_do.append(f"A4: kỳ {ctx.ky} không có dòng L1 nào (ngữ cảnh toàn tập {len(ctx.dongs)}) — ⛔ đo được (Đ3: `ky` sai hoặc RI ⛔ chứa tháng ấy)")
    ctx.dem["so_dong_ngay_hong"] = len(ctx.ngay_hong)
    tt_phep: dict[str, str] = {m: "XANH" for m in MA_PHEP}
    st = State()
    view = dung_view(ctx, st)
    gia, ngu = dung_itl(ctx, view)
    ctx.dem["so_dong_l1"], ctx.dem["so_dong_itl"], ctx.dem["so_dong_l1_nen"] = len(ctx.khoa_ky), len(ctx.khoa_ky), len(ctx.dongs)    # kỳ · kỳ · toàn tập (ngữ cảnh)

    # ── V1 ──
    bt: list[BatThuong] = []
    r01, tt_phep["A4-01"] = phep_a4_01(ctx, gia)
    bt += r01
    cap_dong, t_cd = chay_phep_cap_dong(ctx, view, None)
    bt += cap_dong
    tt_phep.update(t_cd)
    r09, tt_phep["A4-09"] = phep_a4_09(ctx, view)
    bt += r09
    r07, ccr, tt_phep["A4-07"] = phep_a4_07(ctx, view)
    bt += r07
    r08, tt_phep["A4-08"] = phep_a4_08(ctx)
    bt += r08
    for ma, fn in (("A4-10", phep_a4_10), ("A4-13", phep_a4_13), ("A4-14", phep_a4_14)):
        r, tt_phep[ma] = fn(ctx)
        bt += r
    r15, tt_phep["A4-15"] = phep_a4_15(ctx, view)
    bt += r15
    bt += phep_nguon(ctx)
    bt = [b for b in bt if b.kg not in ctx.theo_kg or b.kg in ctx.khoa_ky]     # WO-463 S3: bỏ bất thường của dòng L1 NGOÀI kỳ (kiểm vẫn chạy trên toàn tập — ngữ cảnh); khoá lạ/rỗng giữ
    for ma in ("A4-02", "A4-04", "A4-05", "A4-06"):
        tt_phep[ma] = _tt_phep(bt, ma)
    for ma in ("A4-03", "A4-09", "A4-07", "A4-08", "A4-10", "A4-13", "A4-14", "A4-15", "A4-01"):
        if tt_phep[ma] in ("XANH", "BAT_THUONG"):
            tt_phep[ma] = _tt_phep(bt, ma)

    # ── A4-11: sửa ──
    sua: list[dict] = []
    hang_cho: list[list[str]] = []
    sua_duoc = [b for b in bt if b.ma in MA_SUA_DUOC and b.kg]
    ctx.dem["vong_toi_da"] = SO_VONG_TOI_DA
    phep_mh: dict[int, dict] = {}
    if ncc is not None and sua_duoc and tu_ap:
        phep_mh = _hoi_mo_hinh(ctx, ncc, mo_hinh_a4, sua_duoc, che_do)
    da_ap: set[tuple] = set()
    chon: dict[tuple, dict] = {}
    for i, b in enumerate(sua_duoc):
        if not tu_ap:
            b.trang_thai = "CHUA_SUA"
            continue
        x = phep_mh.get(i)
        if x and x["phep"] in hd.PHEP_SUA_A4 and _hop_le(x["phep"], b):
            phep, nguon, ly = x["phep"], "MODEL", x["ly_do"]
        else:
            phep, nguon, ly = _phep_ma(b), "MA", "phép mặc định của mã"
            if not _hop_le(phep, b):
                phep = "DUA_HANG_CHO"
        k = (b.kg, b.khoi if phep != "GO_GHEP" else "", phep)
        s = chon.setdefault(k, {"vong": 1, "khoa_ghep": b.kg, "khoi": k[1], "phep": phep, "ma_bat_thuong": [], "nguon_de_xuat": nguon,
                                "ly_do": ly, "trang_thai": "DA_AP" if phep in hd.PHEP_SUA_A4_TU_AP else "CHO_NGUOI"})
        if b.ma not in s["ma_bat_thuong"]:
            s["ma_bat_thuong"].append(b.ma)
        b.trang_thai = "DA_SUA" if phep in hd.PHEP_SUA_A4_TU_AP else "CHO_NGUOI"
        b.phep_goi_y, b.nguon_de_xuat, b.ly_do_de_xuat = phep, nguon, ly
        if phep == "GO_GHEP":
            st.go_ghep.add(b.kg)
            da_ap.add(b.kg)
        elif phep == "DUA_HANG_CHO":
            for kk in ([b.khoi] if b.khoi else list(KHOI)):
                st.bo_o.add((b.kg, kk))
            da_ap.add(b.kg)
    sua = list(chon.values())
    ctx.dem["v1_tu_ap"] = sum(1 for s in sua if s["trang_thai"] == "DA_AP")
    ctx.dem["v1_cho_nguoi"] = sum(1 for s in sua if s["trang_thai"] == "CHO_NGUOI")

    # ── V2: chạy lại CHỈ trên dòng vừa sửa; còn lỗi ⇒ hàng chờ (⛔ vòng 3) ──
    view2 = dung_view(ctx, st) if da_ap else view
    ctx.dem["v2_dong_chay_lai"] = len(da_ap)
    if da_ap:
        con, _ = chay_phep_cap_dong(ctx, view2, da_ap)
        con_khoa = {(x.ma, x.kg, x.khoi) for x in con}
        for b in bt:
            if b.trang_thai == "DA_SUA" and b.kg in da_ap and (b.khoa() in con_khoa or any(
                    c.ma == b.ma and c.kg == b.kg and (not c.khoi or not b.khoi) for c in con)):
                b.trang_thai = "HANG_CHO"
                for kk in ([b.khoi] if b.khoi else list(KHOI)):
                    hang_cho.append([b.kg, kk, "CHO_NGUOI", f"{b.ma}: V2 vẫn còn lỗi", "A4"])
        for x in con:                                        # lỗi MỚI do chính phép sửa gây ra ⇒ cũng hàng chờ
            if not any(b.ma == x.ma and b.kg == x.kg and (b.khoi == x.khoi or not b.khoi or not x.khoi) for b in bt):
                x.trang_thai = "HANG_CHO"
                bt.append(x)
                hang_cho.append([x.kg, x.khoi or KHOI[0], "CHO_NGUOI", f"{x.ma}: lỗi mới sau V1", "A4"])
    for s in sua:
        if s["phep"] == "GO_GHEP":                           # ô mất giá trị sau gỡ ghép ⇒ hàng chờ A4_GO_GHEP
            d = ctx.theo_kg[s["khoa_ghep"]]
            for k in KHOI:
                if view[d.kg]["o"][k].final and not view2[d.kg]["o"][k].final:
                    hang_cho.append([d.kg, k, "A4_GO_GHEP", ",".join(s["ma_bat_thuong"]), "A4"])
        elif s["phep"] == "DUA_HANG_CHO":
            for k in ([s["khoi"]] if s["khoi"] else list(KHOI)):
                if view[s["khoa_ghep"]]["o"][k].final and not view2[s["khoa_ghep"]]["o"][k].final:
                    hang_cho.append([s["khoa_ghep"], k, "A4_DUA_HANG_CHO", ",".join(s["ma_bat_thuong"]), "A4"])

    hd1, tt_phep["A4-12"] = phep_a4_12(ctx, view2, dap_an_hd1)               # trên BẢN ĐÃ XUẤT (sau V2), ⛔ trên bản V1

    # ── chặn xuất + đầu ra ──
    chan = [m for m in ("A4-01",) if tt_phep[m] in ("BAT_THUONG", "CHUA_DO")]
    if chan:
        gia_ra, ngu_ra = [], []
    else:
        gia_ra, ngu_ra = dung_itl(ctx, view2, chi_ky=True)
    ds_chua_do = list(ctx.chua_do)
    for b in bt:
        if b.ma == "A4-01":
            b.trang_thai = "CHI_BAO"
    chua_xong_do = [b for b in bt if b.muc_do == "DO" and b.trang_thai not in ("DA_SUA", "HANG_CHO")]
    ket = "DO" if (chua_xong_do or ds_chua_do) else "DAT"
    for m, v in tt_phep.items():
        if any(c.startswith(m) for c in ds_chua_do) and v != "KHONG_AP_DUNG":
            tt_phep[m] = "CHUA_DO"
    dem = dict(ctx.dem)
    for k in ("a4_12_as_is_truot_dong", "a4_12_hinh_a_dong", "a4_12_as_is_truot_do_duoc", "so_dong_ngay_hong"):
        dem.setdefault(k, 0)
    dem.setdefault("a4_12_as_is_truot_mong", -1)
    for k in ("v1_tu_ap", "v1_cho_nguoi", "v2_dong_chay_lai", "a4_goi_mo_hinh", "a4_05_mac_dinh_tu_nguon_that", "a4_08_vendor_thang",
              "a4_01_nhom", "a4_01_nhom_ri", "ccr_ma_tk", "ccr_dong"):
        dem.setdefault(k, 0)
    out = {
        "bat_thuong": {"cot": list(COT_BAT_THUONG), "hang": [b.hang() for b in bt]},
        "sua": sua,
        "itl_adjust": {"cot": list(COT_ITL), "hang": gia_ra, "chan": chan},
        "itl_adjust_nguon": {"cot": list(COT_ITL), "hang": ngu_ra, "chan": chan},
        "ccr": ccr, "hd1": hd1,
        "hang_cho_a4": {"cot": list(hd.COT_HANG_CHO), "hang": hang_cho},
        "ket": ket, "chua_do": ds_chua_do, "trang_thai_phep": tt_phep, "dem": dem,
    }
    out["bao_cao"] = sinh_bao_cao(ctx, out, bt, view2)
    return out


# ───────────────────────────── BAO_CAO (chỉ số đếm — ⛔ giá trị, ⛔ Diễn giải) ─────────────────────────────
def sinh_bao_cao(ctx: Ctx, out: dict, bt: list[BatThuong], view) -> str:
    dem = out["dem"]
    h = [f"# BÁO CÁO Auditor (Agent 4) — kỳ {ctx.ky or '?'}", "", f"**KẾT: {'ĐẠT' if out['ket'] == 'DAT' else 'ĐỎ'}**", ""]
    if out["chua_do"]:
        h += ["**Phép ⛔ đo được (ĐỎ — Đ5):**", ""] + [f"- {x}" for x in out["chua_do"][:30]] + [""]
    if out["itl_adjust"]["chan"]:
        h += [f"**ITL_ADJUST bị CHẶN XUẤT** bởi {', '.join(out['itl_adjust']['chan'])}.", ""]
    h += ["## 1 · Mẫu số", "", f"- dòng L1 của kỳ: **{dem['so_dong_l1']}** (ngữ cảnh toàn tập **{dem['so_dong_l1_nen']}**) · dòng ITL_ADJUST: **{dem['so_dong_itl']}** · nhóm `Tài khoản × tiền tệ × ngày` "
          f"(A4-01): L1↔ITL **{dem['a4_01_nhom']}** · RI↔L1 **{dem['a4_01_nhom_ri']}**",
          f"- CCR: **{dem['ccr_ma_tk']}** nhóm (LE · Mã TK · tiền tệ) · **{dem['ccr_dong']}** dòng · Treasury · EBA · DIF = `{CCR_CHUA_DO}` (D8)", ""]
    h += ["## 2 · Phép soát (mã · trạng thái · số bất thường)", "", "| mã | trạng thái | bất thường | còn mở |", "|---|---|---|---|"]
    for m in MA_PHEP:
        xs = [b for b in bt if b.ma == m]
        mo = sum(1 for b in xs if b.trang_thai not in ("DA_SUA", "HANG_CHO"))
        h.append(f"| {m} | {out['trang_thai_phep'].get(m, '—')} | {len(xs)} | {mo} |")
    h += ["", "## 3 · Hai vòng (A4-11)", "",
          f"- V1 tự áp (`GO_GHEP` · `DUA_HANG_CHO`): **{dem['v1_tu_ap']}** · chờ người (`DOI_NHAN`): **{dem['v1_cho_nguoi']}** · lời gọi mô hình A4: "
          f"**{dem['a4_goi_mo_hinh']}** · V2 chạy lại trên **{dem['v2_dong_chay_lai']}** dòng · số vòng tối đa **{SO_VONG_TOI_DA}** (⛔ vòng 3)",
          f"- Hàng chờ A4 thêm: **{len(out['hang_cho_a4']['hang'])}** · A4-05 mặc định cũ từ NGUỒN THẬT (chỉ đếm): **{dem['a4_05_mac_dinh_tu_nguon_that']}**", ""]
    tom = out["hd1"].get("tom_tat") or {}
    h += ["## 4 · HD1 (A4-12)", ""]
    if out["trang_thai_phep"]["A4-12"] == "KHONG_AP_DUNG":
        h.append("Tháng này ⛔ có đáp án AS-IS ⇒ KHÔNG ÁP DỤNG.")
    else:
        h.append(f"Mẫu số **{tom.get('mau_so', 0)}** ô · khớp **{tom.get('khop', 0)}** · lệch **{tom.get('lech', 0)}** · để trống **{tom.get('trong', 0)}** · "
                 f"khác AS-IS có tên (⛔ tính trượt): {json.dumps(tom.get('khac_as_is', {}), ensure_ascii=False, sort_keys=True)}")
        for r in out["hd1"]["hang"]:
            h.append(f"- `{r[0]}`: {r[2]}/{r[1]} khớp ({r[6] or '—'}%)")
        if dem["a4_12_as_is_truot_do_duoc"]:
            mong = dem["a4_12_as_is_truot_mong"]
            h.append(f"- `A2-02_AS_IS_TRUOT` gán cho **{dem['a4_12_as_is_truot_dong']}** dòng (mong **{mong if mong >= 0 else '—'}** từ `do_a2_voi_raw` · "
                     f"hình A của kỳ: **{dem['a4_12_hinh_a_dong']}**; lệch mong · gán > hình A ⇒ ĐỎ)")
        else:
            h.append("- `A2-02_AS_IS_TRUOT` **chưa đo** (⛔ có danh sách AS-IS trượt sống) ⇒ ĐỎ")
    nguon: Counter = Counter()
    for v in view.values():
        for k in KHOI:
            nguon[v["o"][k].final_nguon.split(":")[0]] += 1
    h += ["", "## 5 · Nguồn ô Final (7 khối × dòng)", "", " · ".join(f"{k} {n}" for k, n in sorted(nguon.items())), ""]
    return "\n".join(h) + "\n"
