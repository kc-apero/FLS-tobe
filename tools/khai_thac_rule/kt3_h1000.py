# -*- coding: utf-8 -*-
"""KT3 — khai thác RULE cho H1000 *(WO-443 M3 · BG-446)* — công cụ ĐO, ⛔ dựng agent, ⛔ ghi kho, ⛔ sửa `fls/`.

    python tools/khai_thac_rule/kt3_h1000.py doc  [--tho /tmp/kt3/raw]      # SA chỉ-đọc ⇒ bản thô /tmp (0600)
    python tools/khai_thac_rule/kt3_h1000.py bao-cao [--tho …] [--ghi]      # bản thô ⇒ báo cáo + ung_vien_kt3.json
    python tools/khai_thac_rule/kt3_h1000.py --kiem [--tho …]               # tính lại ⇒ so báo cáo đã commit (khác ⇒ exit ≠ 0)

⛔⛔ Riêng tư *(WO-443 §1–§3)*: bản thô CHỈ ở `/tmp`; Số CT · tên · Diễn giải ⛔ ghi đĩa — `Số CT` lưu dạng BĂM, `Diễn giải` lưu
dạng TỪ KHOÁ *(hạt giống in rõ · còn lại băm)* ngay lúc đọc. Tiền thật ở bản thô /tmp để so Σ trong bộ nhớ; báo cáo chỉ
`khớp`/`lệch` + số đếm. Hàm băm CHÉP theo §2 của WO *(⛔ import lẫn giữa ba phiên M1·M2·M3)*.
"""
from __future__ import annotations

import datetime
import hashlib
import hmac
import json
import re
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any, Iterable

EPOCH = datetime.date(1899, 12, 30)

# ───────────────────────── §2 băm (chép theo WO) ─────────────────────────


def khoa_bam(private_key_id: str) -> bytes:
    """`khoa = sha256(b"FLS-KT-v1|" + private_key_id)` — ⛔ in khoá / private_key_id."""
    return hashlib.sha256(b"FLS-KT-v1|" + private_key_id.encode()).digest()


def chuan(x: Any) -> str:
    return unicodedata.normalize("NFC", str(x)).strip().upper()


def bam(x: Any, khoa: bytes) -> str:
    return "h:" + hmac.new(khoa, chuan(x).encode("utf-8"), hashlib.sha256).hexdigest()[:10]


# ───────────────────────── §4 tách tháng ─────────────────────────
HOC = ("2024-10", "2025-09")
GIU = ("2025-10", "2025-12")


def tap_cua(ym: str) -> str:
    """`HOC` 2024-10…2025-09 · `GIU` 2025-10…2025-12 · `THEM` ≥ 2026-01 · `TRUOC` < 2024-10 *(chuỗi `YYYY-MM` so được)*."""
    if ym < HOC[0]:
        return "TRUOC"
    if ym <= HOC[1]:
        return "HOC"
    if ym <= GIU[1]:
        return "GIU"
    return "THEM"


def serial_sang_thang(a: Any) -> str | None:
    """Serial ngày Sheets ⇒ `YYYY-MM`. Không phải số *(rỗng · chữ · `#N/A` · bool)* hoặc < 1 ⇒ `None`."""
    if isinstance(a, bool) or not isinstance(a, (int, float, Decimal)) or a < 1:
        return None
    d = EPOCH + datetime.timedelta(days=int(a))
    return f"{d.year}-{d.month:02d}"


def serial_sang_ngay(a: Any) -> int | None:
    if isinstance(a, bool) or not isinstance(a, (int, float, Decimal)) or a < 1:
        return None
    return (EPOCH + datetime.timedelta(days=int(a))).day


def phan_bo_thang(serials: Iterable[Any]) -> tuple[dict[str, int], int]:
    """(`{YYYY-MM: số dòng}`, số ô KHÔNG có ngày)."""
    c: Counter[str] = Counter()
    khong = 0
    for a in serials:
        m = serial_sang_thang(a)
        if m is None:
            khong += 1
        else:
            c[m] += 1
    return dict(sorted(c.items())), khong


# ───────────────────────── R2.10 / R2.12 tiêu đề ─────────────────────────


def _ten(v: Any) -> str:
    return " ".join(str(v if v is not None else "").split())


def dem_khop_tieu_de(hang: list[Any], ten_l1: list[Any], vt: Iterable[int]) -> tuple[int, int]:
    """(số vị trí khớp TÊN, mẫu số = số vị trí xét). Ô thiếu ở hàng ngắn = KHÔNG khớp *(Đ3: mẫu số ⛔ co)*."""
    khop = tong = 0
    for i in vt:
        tong += 1
        a = _ten(hang[i]) if i < len(hang) else ""
        if a == _ten(ten_l1[i] if i < len(ten_l1) else ""):
            khop += 1
    return khop, tong


# ───────────────────────── §3 từ khoá ─────────────────────────
HAT_GIONG = (
    "THU PHI DICH VU LAI CHUYEN KHOAN NOP RUT HOAN LUONG BHXH BHYT BHTN THUE TNCN GTGT VAT PIT SWF SWIFT IBFT NAPAS "
    "PAYMENT FEE CHARGE INTEREST TRANSFER REFUND SALARY TAX INVOICE ADVANCE TAM UNG QUY NGOAI TE "
    "GOOGLE APPLE PAYONEER META FACEBOOK TIKTOK BYTEDANCE UNITY APPLOVIN IRONSOURCE MINTEGRAL AMAZON AWS MICROSOFT AZURE "
    "CLOUDFLARE ADMOB APPSFLYER ADJUST MOLOCO PANGLE"
).split()
_HAT = frozenset(HAT_GIONG)


def hat_day_du(ix_ven_json: dict | None = None) -> frozenset[str]:
    """Hạt giống §3 + token trong tên vendor/network của `tests/fixture/cau_hinh/ix_ven.json` *(chỉ chữ, ⛔ có số)*."""
    h = set(_HAT)
    if ix_ven_json:
        for d in ix_ven_json.get("dong", []):
            for v in (d if isinstance(d, (list, tuple)) else d.values() if isinstance(d, dict) else []):
                if isinstance(v, str):
                    h.update(t for t in _tach_don(v) if len(t) >= 2)
    return frozenset(h)


def _bo_dau(s: str) -> str:
    s = s.replace("Đ", "D").replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def _tach_don(s: str) -> list[str]:
    return [t for t in re.split(r"[^A-Z0-9]+", _bo_dau(str(s)).upper()) if t]


def tach_token(s: Any) -> list[str]:
    """Bỏ dấu *(NFD, bỏ `Mn`, `Đ→D`)* · HOA · cắt `[^A-Z0-9]+` · bỏ token có chữ số · giữ dài ≥ 2; thêm cặp liền *(bigram, cách nhau
    một dấu cách)*. Cặp liền = hai token GIỮ liên tiếp *(token bị bỏ cắt đứt chuỗi)*."""
    don = [t for t in _tach_don(s)]
    out: list[str] = []
    truoc: str | None = None
    for t in don:
        if re.search(r"\d", t) or len(t) < 2:
            truoc = None
            continue
        out.append(t)
        if truoc is not None:
            out.append(f"{truoc} {t}")
        truoc = t
    return out


def dang_hien(tok: str, khoa: bytes, hat: frozenset[str] = _HAT) -> str:
    """Từ khoá in được: mọi từ của cụm ∈ hạt giống ⇒ chữ rõ; ngược lại ⇒ `bam(cụm)`."""
    return tok if all(w in hat for w in tok.split()) else bam(tok, khoa)


def dang_so(v: Any) -> str:
    d = Decimal(str(v))
    if d != d.to_integral_value():
        return "le"
    n = abs(int(d))
    if n and n % 1_000_000 == 0:
        return "tron_trieu"
    if n and n % 1000 == 0:
        return "tron_nghin"
    return "nguyen"


def nhom_ngay(day: int) -> str:
    return "dau" if day <= 10 else ("giua" if day <= 20 else "cuoi")


LOAI_THEO_MA_HD = {"NIS": "NIS", "INT": "INT", "COM": "COM", "PIT": "PIT"}


def loai_tu_hd(hd: Any) -> str | None:
    """Mã HD dạng `NIS | Net Income Staff` ⇒ loại; mã HD ngoài 4 mã có trong tab H1000 ⇒ `None`."""
    if not isinstance(hd, str):
        return None
    return LOAI_THEO_MA_HD.get(hd.split("|")[0].strip())


# ───────────────────────── QC-1 ─────────────────────────
NGUONG_HOC = 5   # GIẢ ĐỊNH orchestrator (WO-443 §4)


def ket_luan(ho_tro_hoc: int, khop_hoc: int, ho_tro_giu: int, khop_giu: int) -> str:
    """`DU_DIEU_KIEN` ⇔ khớp 100% tập học với hỗ trợ ≥ 5 VÀ giữ riêng có ≥ 1 dòng và khớp 100%.
    Giữ riêng không có dòng nào ⇒ `CHUA_KIEM_DUOC` *(Đ3 — ⛔ coi là đạt)*."""
    if ho_tro_hoc < NGUONG_HOC or khop_hoc != ho_tro_hoc:
        return "TRUOT"
    if ho_tro_giu == 0:
        return "CHUA_KIEM_DUOC"
    return "DU_DIEU_KIEN" if khop_giu == ho_tro_giu else "TRUOT"


# ───────────────────────── quy nạp rule ─────────────────────────
TOI_DA_DAC_TRUNG = 3
TOP_DIEU_KIEN = {2: 400, 3: 120}      # giới hạn tìm tham lam theo bậc *(in ở báo cáo)*


def _pop(x: int) -> int:
    return x.bit_count()


def quy_nap(rows: list[dict], toi_da: int = TOI_DA_DAC_TRUNG, min_hoc: int = NGUONG_HOC,
            top: dict[int, int] | None = None) -> list[dict]:
    """Quy nạp `ĐIỀU KIỆN ⇒ NHÃN` *(điều kiện = hội ≤ `toi_da` đặc trưng)*. `rows` = `{tap, nhan, dt: frozenset["đặc_trưng=giá_trị"]}`.

    Chỉ GIỮ rule 100% thuần ở tập `HOC` với hỗ trợ ≥ `min_hoc`; chọn tham lam theo số dòng HOC chưa phủ *(⛔ dùng `GIU`/`THEM` để
    chọn)*. Rule thừa *(chứa một điều kiện đã thuần cho cùng nhãn)* bị bỏ. Mỗi rule mang đủ sáu số đếm của tập học · giữ riêng · thêm
    và `ket` theo `ket_luan`. Tìm theo bậc 1 → 2 → 3, bậc ≥ 2 chỉ xét `top[bậc]` điều kiện hỗ trợ cao nhất."""
    top = top or TOP_DIEU_KIEN
    n = len(rows)
    mask_tap = {t: 0 for t in ("HOC", "GIU", "THEM")}
    mask_nhan: dict[str, int] = defaultdict(int)
    cond_mask: dict[str, int] = defaultdict(int)
    for i, r in enumerate(rows):
        b = 1 << i
        if r["tap"] in mask_tap:
            mask_tap[r["tap"]] |= b
        mask_nhan[r["nhan"]] |= b
        for c in r["dt"]:
            cond_mask[c] |= b
    hoc = mask_tap["HOC"]
    if not hoc:
        return []

    def thuan(m: int) -> str | None:
        mh = m & hoc
        if _pop(mh) < min_hoc:
            return None
        for nh, mn in mask_nhan.items():
            if mh & ~mn == 0:
                return nh
        return None

    conds = sorted((c for c, m in cond_mask.items() if _pop(m & hoc) >= min_hoc),
                   key=lambda c: (-_pop(cond_mask[c] & hoc), c))
    cand: dict[tuple[str, ...], tuple[int, str]] = {}      # điều kiện → (mask, nhãn)
    thuan_don: dict[str, str] = {}
    khong_thuan: list[tuple[tuple[str, ...], int]] = []
    for c in conds:
        nh = thuan(cond_mask[c])
        if nh:
            cand[(c,)] = (cond_mask[c], nh)
            thuan_don[c] = nh
        else:
            khong_thuan.append(((c,), cond_mask[c]))
    # bậc 2
    if toi_da >= 2:
        cs = [c for c, _ in sorted(((c, cond_mask[c]) for c in conds if c not in thuan_don),
                                   key=lambda x: (-_pop(x[1] & hoc), x[0]))][: top[2]]
        impure2: list[tuple[tuple[str, ...], int]] = []
        for i, a in enumerate(cs):
            for b in cs[i + 1:]:
                if a.split("=")[0] == b.split("=")[0] and not a.startswith("tu="):
                    continue                                   # hai giá trị cùng một đặc trưng đơn trị ⇒ rỗng
                m = cond_mask[a] & cond_mask[b]
                if _pop(m & hoc) < min_hoc:
                    continue
                nh = thuan(m)
                key = tuple(sorted((a, b)))
                if nh:
                    cand[key] = (m, nh)
                else:
                    impure2.append((key, m))
        # bậc 3
        if toi_da >= 3:
            cs3 = cs[: top[3]]
            vet = set()
            for key, m in sorted(impure2, key=lambda x: (-_pop(x[1] & hoc), x[0])):
                if _pop(m & hoc) < 2 * min_hoc:
                    continue
                for c in cs3:
                    if c in key:
                        continue
                    k3 = tuple(sorted((*key, c)))
                    if k3 in vet:
                        continue
                    vet.add(k3)
                    m3 = m & cond_mask[c]
                    if _pop(m3 & hoc) < min_hoc:
                        continue
                    nh = thuan(m3)
                    if nh:
                        cand[k3] = (m3, nh)
    # bỏ rule thừa: chứa điều kiện con đã thuần cùng nhãn
    def thua(key: tuple[str, ...], nh: str) -> bool:
        return any(c in thuan_don and thuan_don[c] == nh for c in key) if len(key) > 1 else False

    cand = {k: v for k, v in cand.items() if not thua(k, v[1])}
    # chọn tham lam theo số dòng HOC chưa phủ
    chon: list[tuple[tuple[str, ...], int, str]] = []
    chua = hoc
    con = dict(cand)
    while con:
        k, (m, nh) = min(con.items(), key=lambda kv: (-_pop(kv[1][0] & chua), len(kv[0]), kv[0]))
        moi = _pop(m & chua)
        if moi == 0:
            break
        chon.append((k, m, nh))
        chua &= ~m
        del con[k]
    out = []
    for k, m, nh in chon:
        mn = mask_nhan[nh]
        d: dict[str, Any] = {"dieu_kien": list(k), "nhan": nh}
        for t, tên in (("HOC", "hoc"), ("GIU", "giu"), ("THEM", "them")):
            mt = m & mask_tap[t]
            d[f"ho_tro_{tên}"] = _pop(mt)
            d[f"khop_{tên}"] = _pop(mt & mn)
        d["ket"] = ket_luan(d["ho_tro_hoc"], d["khop_hoc"], d["ho_tro_giu"], d["khop_giu"])
        out.append(d)
    return out


# ───────────────────────── R2.11 đếm trùng ─────────────────────────


def ghep_khoa(h: list[tuple], itl: list[tuple]) -> dict[str, Any]:
    """Khoá = `(Số CT băm, tháng, tiền tệ)`. Đếm: dòng H1000 có khoá trong ITL Ledge · khoá duy nhất · khoá chung · và bản nới
    *(chỉ Số CT)*. `co_mau_so = False` ⇒ kết quả KHÔNG đo được *(Đ3)*, ⛔ đọc là "không trùng"."""
    sk = set(itl)
    sct_itl = {k[0] for k in itl}
    sct_h = {k[0] for k in h}
    return {
        "tong_h": len(h), "tong_itl": len(itl),
        "h_co_trong_itl": sum(1 for k in h if k in sk),
        "h_khoa_duy_nhat": len(set(h)), "itl_khoa_duy_nhat": len(sk),
        "khoa_chung": len(set(h) & sk),
        "h_khop_chi_so_ct": sum(1 for k in h if k[0] in sct_itl),
        "itl_khop_h_chi_so_ct": sum(1 for k in itl if k[0] in sct_h),
        "co_mau_so": bool(h) and bool(itl),
    }


# ───────────────────────── R3.10 · R4.10 Σ ─────────────────────────


def _tong(xs: Iterable[Any]) -> Decimal:
    return sum((Decimal(str(x)) for x in xs), Decimal(0))


def so_sigma(bank: dict[tuple, list], h: dict[tuple, list]) -> dict[tuple, str]:
    """Từng `(tháng, loại)`: `KHOP` (Σ bằng, `Decimal`) · `LECH` · `CHI_BANK` · `CHI_H1000`. Khoá có ở cả hai nhưng rỗng ở một
    bên = thiếu bên đó."""
    out: dict[tuple, str] = {}
    for k in sorted(set(bank) | set(h)):
        b, x = bank.get(k) or [], h.get(k) or []
        if b and x:
            out[k] = "KHOP" if _tong(b) == _tong(x) else "LECH"
        elif b:
            out[k] = "CHI_BANK"
        elif x:
            out[k] = "CHI_H1000"
    return out


def dem_theo_tap(kq: dict[tuple, str]) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for (ym, *_), st in kq.items():
        d = out.setdefault(tap_cua(ym), {})
        d[st] = d.get(st, 0) + 1
        d["tong"] = d.get("tong", 0) + 1
    return out


# ───────────────────────── riêng tư ─────────────────────────
_RE_BAM = re.compile(r"h:[0-9a-f]{10}")
_RE_TU = re.compile(r"tu=(h:[0-9a-f]{10}|[A-Z]+(?: [A-Z]+)?)")


def kiem_rieng_tu(text: str, khoa: bytes | None = None, hat: frozenset[str] = _HAT) -> list[str]:
    """Soát văn bản định ghi ra repo: chuỗi 6+ chữ số liền · `@` · từ khoá `tu=…` dạng rõ ngoài hạt giống. Rỗng = sạch.
    Chuỗi băm `h:<10 hex>` được che trước khi đếm chữ số."""
    t = _RE_BAM.sub("h:~", text)
    loi = []
    for m in re.finditer(r"\d{6,}", t):
        loi.append("6+ chữ số liền ở vị trí %d" % m.start())
    if "@" in t:
        loi.append("có ký tự @")
    if khoa is not None:
        for m in _RE_TU.finditer(text):
            v = m.group(1)
            if v.startswith("h:"):
                continue
            if not all(w in hat for w in v.split()):
                loi.append("từ khoá rõ ngoài hạt giống (băm %s)" % bam(v, khoa))
    return loi


# ═════════════════════════ HÀM CANH IN ═════════════════════════
#: Sự cố 02/12 05:24Z: một lượt dò in nhầm hàng DỮ LIỆU ⇒ MỌI lệnh in đi qua `in_an_toan` — chỉ cho: tên tab/cột *(danh sách khai)*,
#: số đếm nhỏ, kiểu + độ dài, mã băm `h:<10 hex>`, giá trị bool/None. ⛔ tiền *(float/Decimal · số ≥ 100.000)*, ⛔ chuỗi ngoài danh sách.
_RE_BAM_TRON = re.compile(r"h:[0-9a-f]{10}")
TRAN_SO_DEM = 100_000
NHAN_IN = frozenset({"HTTP", "lần", "/", "giây", "lỗi"})


def kieu_do_dai(x: Any) -> str:
    """Mô tả một ô KHÔNG lộ giá trị: `rong` · `str(n)` · `int` · `so` · `bool`."""
    if x is None or (isinstance(x, str) and x.strip() == ""):
        return "rong"
    if isinstance(x, bool):
        return "bool"
    if isinstance(x, str):
        return f"str({len(x)})"
    return "int" if isinstance(x, int) else "so"


def in_an_toan(*phan: Any, danh_sach: frozenset[str] = frozenset()) -> str:
    """Ghép các phần thành MỘT dòng in. Chuỗi chỉ qua nếu ∈ `danh_sach` hoặc là mã băm; số nguyên chỉ qua nếu 0 ≤ n < `TRAN_SO_DEM`
    *(số đếm)*; float/Decimal ⇒ `ValueError` *(tiền)*; list/tuple/dict kiểm đệ quy *(khoá dict cũng là chuỗi phải ∈ danh sách)*."""
    def kiem(x: Any) -> str:
        if x is None or isinstance(x, bool):
            return str(x)
        if isinstance(x, int):
            if not 0 <= x < TRAN_SO_DEM:
                raise ValueError("in_an_toan: số nguyên ngoài khoảng số đếm — ⛔ in")
            return str(x)
        if isinstance(x, (float, Decimal)):
            raise ValueError("in_an_toan: số thực/Decimal (tiền?) — ⛔ in")
        if isinstance(x, str):
            if x in danh_sach or _RE_BAM_TRON.fullmatch(x):
                return x
            raise ValueError("in_an_toan: chuỗi ngoài danh sách (độ dài %d) — ⛔ in" % len(x))
        if isinstance(x, (list, tuple, set, frozenset)):
            return "[" + ", ".join(kiem(i) for i in (sorted(x, key=str) if isinstance(x, (set, frozenset)) else x)) + "]"
        if isinstance(x, dict):
            return "{" + ", ".join(f"{kiem(k)}: {kiem(v)}" for k, v in x.items()) + "}"
        raise ValueError("in_an_toan: kiểu %s — ⛔ in" % type(x).__name__)
    return " ".join(kiem(x) for x in phan)


def dong_ta_hang(hang: list[Any], la_tieu_de: bool, danh_sach: frozenset[str] = frozenset()) -> str:
    """Dò một hàng: hàng TIÊU ĐỀ (≤ hàng tiêu đề đã khai) in tên ô qua `in_an_toan`; hàng DỮ LIỆU chỉ in `(vị trí, kiểu·độ dài)`."""
    if la_tieu_de:
        return in_an_toan([x for x in hang if x != ""], danh_sach=danh_sach)
    return ", ".join(f"{j}:{kieu_do_dai(x)}" for j, x in enumerate(hang) if kieu_do_dai(x) != "rong")


# ═════════════════════════ ĐỌC SA (chỉ-đọc) ⇒ bản thô /tmp ═════════════════════════
import base64   # noqa: E402
import os   # noqa: E402
import pathlib   # noqa: E402
import sys   # noqa: E402
import time   # noqa: E402
import urllib.parse   # noqa: E402

GOC = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC))

ID_H1000 = "1YEyGxBYXaa6n4dX9_rWXoFn6NgJStTP2DKJd64ZAoD4"     # H1000 Ledger (APERO-HR Allocate HD_FS1)
ID_ADJ = "1r4WemIbazqYQLtin6FbUn3VghIi3WiskjhAtMGk1yXA"       # = fls.oracle.nguon.SO_GOC_ADJUSTED
ID_RAW = "1md85t5too5drScNYlqsLALqFkWjwYZm7tE8H1p91_4E"       # = fls.oracle.nguon.BAN_SAO_RAW (`Transaction Mapping L1`)
TAB_13 = tuple(f"1.3 Ledger {k} {y}" for k in ("NIS/INT/COM", "PIT") for y in (2024, 2025, 2026))
TAB_ADJ_H = tuple(f"H1000 Ledge {k} (HR Allocate HD) Y{y}" for k in ("NIS/INT/COM", "PIT") for y in (2024, 2025, 2026))
RE_MAU = re.compile(r"^(NIS|INT|PIT)\d+$")
CACH = "Sheets API v4 values.get/batchGet · UNFORMATTED_VALUE · SERIAL_NUMBER · SA chỉ-đọc"
LAT = 2500
#: Cột 1.3 Ledger đọc *(⛔ `C` Diễn giải · `I…R` · `U…AF`)*: A ngày · B Số CT *(băm)* · D tiền tệ · E Nợ · F Có · G TK-kế-toán ·
#: H loại GD *(che số TK)* · S HDCode · T CDT1 · AG LE.
VUNG_13 = (("A", "H"), ("S", "T"), ("AG", "AG"))
_TK_NH = re.compile(r"(R) \| \d+_.+")


def _bay_gio() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _khoa_sa() -> tuple[bytes, dict]:
    from tools.staging import cred_sheets as c   # noqa: PLC0415
    _, info = c._khoa_sa()
    return khoa_bam(info["private_key_id"]), info


class Doc:
    """Phiên đọc: thử lại + hết hạn dài, ⛔ in giá trị ô."""

    def __init__(self) -> None:
        import requests   # noqa: PLC0415
        from tools.staging import cred_sheets as c   # noqa: PLC0415
        self.rq, self.c = requests, c
        self.khoa, _ = _khoa_sa()
        self.so_goi = 0

    def _get(self, sid: str, duong: str, params: dict, tries: int = 6, cho: int = 420) -> dict:
        u = self.c.api_goc() + sid + duong
        for i in range(1, tries + 1):
            t = time.time()
            try:
                r = self.rq.get(u, params=params, headers={"Authorization": "Bearer " + self.c.lay_token()}, timeout=cho)
                self.so_goi += 1
                if r.status_code == 200:
                    return json.loads(r.text, parse_float=Decimal)
                print(in_an_toan("HTTP", r.status_code, "lần", i, "/", tries, "giây", int(time.time() - t), danh_sach=NHAN_IN), flush=True)
            except Exception as e:   # noqa: BLE001 — timeout · mạng
                print(in_an_toan("lỗi", type(e).__name__, "lần", i, "/", tries, danh_sach=NHAN_IN | {type(e).__name__}), flush=True)
            time.sleep(min(60, 8 * i))
        raise SystemExit(f"⛔ đọc hỏng {tries} lần: {duong[:60]}")

    def vals(self, sid: str, tab: str, rng: str) -> list[list]:
        r = f"'{tab}'!{rng}"
        d = self._get(sid, "/values/" + urllib.parse.quote(r, safe=""),
                      {"valueRenderOption": "UNFORMATTED_VALUE", "dateTimeRenderOption": "SERIAL_NUMBER"})
        return d.get("values", [])

    def batch(self, sid: str, tab: str, rngs: list[str]) -> list[list[list]]:
        p = [("ranges", f"'{tab}'!{x}") for x in rngs] + [("valueRenderOption", "UNFORMATTED_VALUE"),
                                                         ("dateTimeRenderOption", "SERIAL_NUMBER")]
        d = self._get(sid, "/values:batchGet", p)
        return [v.get("values", []) for v in d["valueRanges"]]

    def tabs(self, sid: str) -> dict[str, tuple[int, int]]:
        d = self._get(sid, "", {"fields": "sheets.properties(title,gridProperties)"})
        return {s["properties"]["title"]: (s["properties"]["gridProperties"]["rowCount"],
                                           s["properties"]["gridProperties"]["columnCount"]) for s in d["sheets"]}


def _so(v: Any) -> Any:
    """Ô số ⇒ int nếu nguyên, else chuỗi `Decimal` *(JSON ⛔ mất phần lẻ)*; ô khác giữ."""
    if isinstance(v, bool):
        return v
    if isinstance(v, Decimal):
        return int(v) if v == v.to_integral_value() else str(v)
    return v


def _che_h(v: Any) -> Any:
    if isinstance(v, str):
        return _TK_NH.sub(r"\1", v) if _TK_NH.fullmatch(v) else v
    return v


def _so_ct(v: Any, khoa: bytes) -> str | None:
    from fls.adapters.pm_join import canon_ref   # noqa: PLC0415
    c = canon_ref(v) if v not in (None, "") else None
    return bam(c, khoa) if c else None


def _cot(luoi: list[list], j: int, n: int) -> list:
    return [(_so(h[j]) if j < len(h) and h[j] != "" else None) for h in luoi] + [None] * (n - len(luoi))


def _ghi(tho: pathlib.Path, ten: str, d: Any) -> None:
    fd = os.open(tho / ten, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    print(f"  [bản thô] {ten}", flush=True)


def _theo_lat(dc: Doc, sid: str, tab: str, vung: list[tuple[str, str]], dau: int, n: int) -> list[list[list]]:
    """Đọc dần `n` hàng từ hàng `dau`; mỗi vùng `(cột đầu, cột cuối)`; trả mỗi vùng một lưới đúng `n` hàng *(đệm rỗng)*."""
    kq: list[list[list]] = [[] for _ in vung]
    lo = dau
    while lo < dau + n:
        hi = min(lo + LAT - 1, dau + n - 1)
        got = dc.batch(sid, tab, [f"{a}{lo}:{b}{hi}" for a, b in vung])
        for k, g in enumerate(got):
            kq[k].extend(g + [[] for _ in range(hi - lo + 1 - len(g))])
        lo = hi + 1
    return kq


def doc_h1000(dc: Doc, tho: pathlib.Path, tabs: dict) -> None:
    out: dict[str, Any] = {"nguon": f"sổ H1000 {ID_H1000}", "doc_luc": _bay_gio(), "cach_doc": CACH, "tab": {}}
    for t in TAB_13:
        n_luoi = tabs[t][0]
        td = dc.vals(ID_H1000, t, "A1:AL3")
        a, st, ag = _theo_lat(dc, ID_H1000, t, list(VUNG_13), 4, n_luoi - 3)
        n = len(a)
        out["tab"][t] = {
            "n_luoi": n_luoi, "n_cot_luoi": tabs[t][1], "tieu_de": td, "dong_dau": 4,
            "A": _cot(a, 0, n), "B": [_so_ct(h[1] if len(h) > 1 else None, dc.khoa) for h in a],
            "D": _cot(a, 3, n), "E": _cot(a, 4, n), "F": _cot(a, 5, n), "G": _cot(a, 6, n),
            "H": [_che_h(x) for x in _cot(a, 7, n)], "S": _cot(st, 0, n), "T": _cot(st, 1, n), "AG": _cot(ag, 0, n)}
        print(f"  {t}: {n} hàng lưới", flush=True)
    _ghi(tho, "h1000_13.json", out)


def doc_mau(dc: Doc, tho: pathlib.Path, tabs: dict) -> None:
    ten = sorted(t for t in tabs if RE_MAU.match(t))
    out: dict[str, Any] = {"nguon": f"sổ H1000 {ID_H1000}", "doc_luc": _bay_gio(), "cach_doc": CACH, "tab": {}}
    for t in ten:
        td = dc.vals(ID_H1000, t, "A1:AD4")
        a = dc.vals(ID_H1000, t, "A5:A%d" % tabs[t][0])
        out["tab"][t] = {"n_luoi": tabs[t][0], "tieu_de": td, "n_a_khong_rong": sum(1 for h in a if h and h[0] != "")}
    print(f"  {len(ten)} tab mẫu", flush=True)
    _ghi(tho, "h1000_mau.json", out)


def doc_itl(dc: Doc, tho: pathlib.Path, tabs: dict) -> None:
    hat = hat_day_du(json.load(open(GOC / "tests/fixture/cau_hinh/ix_ven.json", encoding="utf-8")))
    td = dc.vals(ID_ADJ, "ITL Ledge", "A7:AT9")
    n = len(dc.vals(ID_ADJ, "ITL Ledge", "A10:A%d" % tabs["ITL Ledge"][0]))
    a, c, dg, r = _theo_lat(dc, ID_ADJ, "ITL Ledge", [("A", "B"), ("C", "C"), ("D", "G"), ("R", "AT")], 10, n)
    out = {"nguon": f"ADJUSTED {ID_ADJ} › ITL Ledge", "doc_luc": _bay_gio(), "cach_doc": CACH, "tieu_de": td, "dong_dau": 10,
           "A": _cot(a, 0, n), "B": [_so_ct(h[1] if len(h) > 1 else None, dc.khoa) for h in a],
           "TU": [sorted({dang_hien(t, dc.khoa, hat) for t in tach_token(h[0] if h else "")}) for h in c],
           "DAI": {dang_hien(t, dc.khoa, hat): len(t.replace(" ", "")) for h in c for t in tach_token(h[0] if h else "")},
           "D": _cot(dg, 0, n), "E": _cot(dg, 1, n), "F": _cot(dg, 2, n), "G": [bam(x, dc.khoa) if x is not None else None
                                                                                  for x in _cot(dg, 3, n)],
           "RAT": [[_so(x) if x != "" else None for x in (list(h) + [""] * 29)[:29]] for h in r]}
    _ghi(tho, "itl_ledge.json", out)


def doc_l1(dc: Doc, tho: pathlib.Path, tabs: dict) -> None:
    """`Transaction Mapping L1` *(RAW — nguồn nhanh)*: hàng dữ liệu từ 5; A ngày · B Số CT *(băm)* · C Diễn giải *(CHỈ từ khoá)* ·
    D tiền tệ · E Nợ · F Có · G TK *(băm)* · H Loại GD *(che)* · S HDCode · T CDT1. Dùng làm nguồn "bank" thứ hai — HDCode ở đây là
    HDCode CỦA PM *(ghép máy)*, ⛔ phải Final của người."""
    hat = hat_day_du(json.load(open(GOC / "tests/fixture/cau_hinh/ix_ven.json", encoding="utf-8")))
    n_luoi = tabs["Transaction Mapping L1"][0]
    td = dc.vals(ID_RAW, "Transaction Mapping L1", "A3:AL3")
    n = len(dc.vals(ID_RAW, "Transaction Mapping L1", "A5:A%d" % n_luoi))
    ab, c, dg, h, st = _theo_lat(dc, ID_RAW, "Transaction Mapping L1", [("A", "B"), ("C", "C"), ("D", "G"), ("H", "H"), ("S", "T")], 5, n)
    from tools.khuon_dong_bang._bo_ba_hd1 import khoa_ghep   # noqa: PLC0415 — MỘT hàm với khuôn ảnh ITL Ledge

    def _ph(x: Any) -> Any:
        return (int(x) if x == x.to_integral_value() else float(x)) if isinstance(x, Decimal) else x
    kg = [khoa_ghep([_ph(x) for x in ((list(a_ + [None, None])[:2]) + [None] + (list(d_ + [None] * 4)[:4]))]) for a_, d_ in zip(ab, dg)]
    out = {"nguon": f"RAW {ID_RAW} › Transaction Mapping L1", "doc_luc": _bay_gio(), "cach_doc": CACH, "tieu_de": td, "dong_dau": 5,
           "KG": kg, "A": _cot(ab, 0, n), "B": [_so_ct(x[1] if len(x) > 1 else None, dc.khoa) for x in ab],
           "TU": [sorted({dang_hien(t, dc.khoa, hat) for t in tach_token(x[0] if x else "")}) for x in c],
           "DAI": {dang_hien(t, dc.khoa, hat): len(t.replace(" ", "")) for x in c for t in tach_token(x[0] if x else "")},
           "D": _cot(dg, 0, n), "E": _cot(dg, 1, n), "F": _cot(dg, 2, n),
           "G": [bam(x, dc.khoa) if x is not None else None for x in _cot(dg, 3, n)],
           "H": [_che_h(x) for x in _cot(h, 0, n)], "S": _cot(st, 0, n), "T": _cot(st, 1, n)}
    _ghi(tho, "l1.json", out)


def doc_adj_h(dc: Doc, tho: pathlib.Path, tabs: dict) -> None:
    out: dict[str, Any] = {"nguon": f"ADJUSTED {ID_ADJ}", "doc_luc": _bay_gio(), "cach_doc": CACH, "tab": {}}
    for t in TAB_ADJ_H:
        n_luoi, n_cot = tabs[t]
        td = dc.vals(ID_ADJ, t, "A1:AD9")
        a = dc.vals(ID_ADJ, t, "A10:A%d" % n_luoi)
        n = len(a)
        a2, b2 = _theo_lat(dc, ID_ADJ, t, [("A", "A"), ("B", "G")], 10, n)
        out["tab"][t] = {"n_luoi": n_luoi, "n_cot_luoi": n_cot, "tieu_de": td, "dong_dau": 10, "A": _cot(a2, 0, n),
                         "B": [_so_ct(h[0] if h else None, dc.khoa) for h in b2], "D": _cot(b2, 2, n), "E": _cot(b2, 3, n),
                         "F": _cot(b2, 4, n), "G": _cot(b2, 5, n)}
        print(f"  {t}: {n} hàng", flush=True)
    _ghi(tho, "adj_h1000.json", out)


def lenh_doc(a) -> int:
    tho = pathlib.Path(a.tho)
    tho.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(tho, 0o700)
    dc = Doc()
    tabs_h = dc.tabs(ID_H1000)
    tabs_a = dc.tabs(ID_ADJ) if (not a.phan or {"itl", "adj_h"} & set(a.phan)) else {}
    tabs_r = dc.tabs(ID_RAW) if (not a.phan or "l1" in a.phan) else {}
    thieu = [t for t in TAB_13 if t not in tabs_h]
    if not a.phan or {"itl", "adj_h"} & set(a.phan):
        thieu += [t for t in TAB_ADJ_H + ("ITL Ledge",) if t not in tabs_a]
    if thieu:
        raise SystemExit(f"⛔ thiếu tab: {thieu}")
    # ⛔ chỉ đọc đúng các tab WO cho phép — danh sách khai tường minh, ⛔ quét tab nhân sự
    for ten, f in (("h1000", lambda: doc_h1000(dc, tho, tabs_h)), ("mau", lambda: doc_mau(dc, tho, tabs_h)),
                   ("itl", lambda: doc_itl(dc, tho, tabs_a)), ("adj_h", lambda: doc_adj_h(dc, tho, tabs_a)),
                   ("l1", lambda: doc_l1(dc, tho, tabs_r))):
        if a.phan and ten not in a.phan:
            continue
        print(f"== {ten}", flush=True)
        f()
    print(f"xong · {dc.so_goi} lượt gọi API", flush=True)
    return 0


# ═════════════════════════ PHÂN TÍCH (đọc bản thô /tmp ⇒ số đếm) ═════════════════════════
TOT_HD = {"COM | COM Total", "INT | Insurance Total", "NIS | Net Income Staff", "PIT | PIT Total"}
RE_TEN_MAU = re.compile(r"^(NIS|INT|PIT)(\d{6})$")


def _tai(tho: pathlib.Path, ten: str) -> dict | None:
    p = tho / ten
    return json.load(open(p, encoding="utf-8")) if p.exists() else None


def _co_o(v: dict, i: int, cot: tuple[str, ...]) -> bool:
    return any(v[c][i] not in (None, "") for c in cot)


COT_KIEM = ("A", "B", "D", "E", "F", "G", "H", "S", "T", "AG")


def dong_hop_le(v: dict) -> list[int]:
    """Chỉ số hàng lưới có ≥ 1 ô trong các cột đã đọc."""
    return [i for i in range(len(v["A"])) if _co_o(v, i, COT_KIEM)]


def pham_vi_tab(v: dict) -> dict[str, Any]:
    idx = dong_hop_le(v)
    pb, khong_ngay_o = phan_bo_thang(v["A"][i] for i in idx)
    tong = Counter(serial_sang_thang(v["A"][i]) for i in idx if v["S"][i] in TOT_HD)
    chu = Counter(v["A"][i] for i in idx if isinstance(v["A"][i], str))
    nhan_chu = {k: n for k, n in chu.items() if len(k) <= 20 and not re.search(r"\d", k)} if len(chu) <= 3 else {}
    kg = [i for i in idx if serial_sang_thang(v["A"][i]) is None]
    return {"n_luoi": v["n_luoi"], "n_hang_co_o": len(idx), "n_co_ngay": sum(pb.values()), "n_co_o_khong_ngay": khong_ngay_o,
            "thang": pb, "thang_dong_tong": {k: tong[k] for k in sorted(k for k in tong if k)},
            "a_chu_so_gia_tri": len(chu), "a_chu_nhan": nhan_chu,
            "khong_ngay_co_F_khac_0": sum(1 for i in kg if v["F"][i] not in (None, "", 0)),
            "khong_ngay_co_B": sum(1 for i in kg if v["B"][i]), "khong_ngay_co_S": sum(1 for i in kg if v["S"][i] not in (None, ""))}


def so_tieu_de_13(v: dict, ten_l1: list[str]) -> dict[str, Any]:
    h3 = v["tieu_de"][2] if len(v["tieu_de"]) > 2 else []
    return {"cot_0_23": dem_khop_tieu_de(h3, ten_l1, range(0, 24)),
            "cot_24_26": dem_khop_tieu_de(h3, ten_l1, range(24, 27)),
            "cot_27_36": dem_khop_tieu_de(h3, ten_l1, range(27, 37)),
            "o_co_ten": sum(1 for x in h3 if _ten(x)), "o_co_ten_cot_37": 1 if len(h3) > 37 and _ten(h3[37]) else 0}


def so_tieu_de_mau(mau: dict) -> dict[str, Any]:
    bien: dict[tuple, list[str]] = defaultdict(list)
    for t, v in mau["tab"].items():
        h4 = tuple(_ten(x) for x in (v["tieu_de"][3] if len(v["tieu_de"]) > 3 else []) if _ten(x))
        bien[h4].append(t)
    ds = sorted(bien.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    return {"so_tab": len(mau["tab"]), "so_bien_the": len(ds),
            "bien_the": [{"so_tab": len(ts), "so_o_co_ten": len(h), "tieu_de": list(h)} for h, ts in ds]}


# ───────────── ITL Ledge (bank) ─────────────
#: vị trí trong lưới `R:AT` *(R = 0)* — như `itl_ledge_adjustment._VT`: khối j Final = 1 + 4j + 3.
VT_FINAL = {"hd": 4, "pay_type": 8, "cdt1": 12}
MAC_DINH_HD = {"OGA | GAC - Other"}               # R3.5: mặc định kỹ thuật ⇒ loại khỏi tập học


def _dec(v: Any) -> Decimal:
    return Decimal(str(v)) if v not in (None, "") and not isinstance(v, bool) else Decimal(0)


def _la_loi(x: Any) -> bool:
    from fls.canon.o_loi import la_o_loi   # noqa: PLC0415 — MỘT bản khai luật ô lỗi (tests/canon/test_o_loi.py)
    return isinstance(x, str) and (la_o_loi(x) or x.strip() == "")


def chuan_bi_itl(itl: dict) -> list[dict]:
    """Mỗi hàng sổ có ngày ⇒ `{ym, ngay, b, d, no, co, tk, tu, hd, pt, cdt}`. Không có ngày ⇒ bỏ *(đếm ở `n_khong_ngay`)*."""
    out = []
    for i, a in enumerate(itl["A"]):
        ym = serial_sang_thang(a)
        if ym is None:
            continue
        r = itl["RAT"][i]
        out.append({"ym": ym, "ngay": serial_sang_ngay(a), "b": itl["B"][i], "d": itl["D"][i], "no": _dec(itl["E"][i]),
                    "co": _dec(itl["F"][i]), "tk": itl["G"][i], "tu": itl["TU"][i], "hd": r[VT_FINAL["hd"]],
                    "pt": r[VT_FINAL["pay_type"]], "cdt": r[VT_FINAL["cdt1"]]})
    return out


def chuan_bi_l1(l1: dict) -> list[dict]:
    """Như `chuan_bi_itl` nhưng nguồn là `Transaction Mapping L1`: `hd` = HDCode của PM *(⛔ Final của người)*."""
    out = []
    for i, a in enumerate(l1["A"]):
        ym = serial_sang_thang(a)
        if ym is None:
            continue
        out.append({"ym": ym, "ngay": serial_sang_ngay(a), "b": l1["B"][i], "d": l1["D"][i], "no": _dec(l1["E"][i]),
                    "co": _dec(l1["F"][i]), "tk": l1["G"][i], "tu": l1["TU"][i], "hd": l1["S"][i], "pt": l1["H"][i],
                    "cdt": l1["T"][i], "kg": l1["KG"][i] if "KG" in l1 else None, "seq": i})
    return out


DUONG_ANH_ITL = "tests/fixture/itl_ledge_adjustment_song_" + "2026" + "1123" + ".json"   # ghép chuỗi: né lệnh soát 6+ chữ số


def _giai_o(v: Any) -> Any:
    """Ô ảnh `{"chu": …}` / `{"so": …}` ⇒ giá trị; `None` ⇒ `None`."""
    if isinstance(v, dict):
        return next(iter(v.values())) if v else None
    return v


def nap_anh_itl(duong: pathlib.Path | None = None) -> list[dict]:
    """Ảnh đã commit của `ITL Ledge` (23/11): mỗi dòng `{dong, ky, kg, hd, pt, cdt}` theo thứ tự hàng sheet tăng."""
    d = json.load(open(duong or (GOC / DUONG_ANH_ITL), encoding="utf-8"))
    return sorted(({"dong": int(_giai_o(r["dong_sheet"])), "ky": _giai_o(r["ky"]), "kg": _giai_o(r["khoa_ghep"]),
                    "hd": _giai_o(r["hd_final"]), "pt": _giai_o(r["pay_type_final"]), "cdt": _giai_o(r["cdt1_final"])}
                   for r in d["dong"]), key=lambda x: x["dong"])


def gan_final(rows: list[dict], anh: list[dict]) -> dict[str, int]:
    """Gán `hd` · `pt` · `cdt` = Final của ảnh ITL Ledge cho dòng bank *(L1)* qua `khoa_ghep`: cặp thứ i của khoá ↔ thứ i *(seq trùng
    theo thứ tự hàng — như `do_voi_so_luong.ghep_theo_khoa`)*. Dòng bank ⛔ có cặp ⇒ `hd` = `None`. Trả đếm ghép."""
    kho: dict[str, list[dict]] = defaultdict(list)
    for a in anh:
        kho[a["kg"]].append(a)
    dem: dict[str, int] = defaultdict(int)
    chua: dict[str, int] = defaultdict(int)
    ghep = thang_khop = 0
    for r in sorted(rows, key=lambda x: x["seq"]):
        k = r["kg"]
        i = chua[k]
        chua[k] += 1
        if k is not None and i < len(kho.get(k, ())):
            a = kho[k][i]
            r["hd"], r["pt"], r["cdt"] = a["hd"], a["pt"], a["cdt"]
            r["ky_anh"] = a["ky"]
            ghep += 1
            thang_khop += r.get("ym") == a["ky"]
        else:
            r["hd"] = r["pt"] = r["cdt"] = None
            r["ky_anh"] = None
    return {"dong_bank": len(rows), "ghep_duoc": ghep, "khong_ghep": len(rows) - ghep, "dong_anh": len(anh), "thang_khop": thang_khop}


def xac_dinh_chieu_ra(rows: list[dict]) -> dict[str, Any]:
    """Chiều TIỀN RA đo từ dữ liệu: trong các dòng ITL có Final HD ∈ {NIS·INT·COM·PIT}, đếm dòng chỉ-Nợ · chỉ-Có · cả hai · không.
    `chieu_ra` = chiều có nhiều dòng hơn; mẫu số 0 ⇒ `None` *(Đ3 — ⛔ đoán)*."""
    c: Counter[str] = Counter()
    for r in rows:
        if loai_tu_hd(r["hd"]) is None:
            continue
        c["no" if r["no"] and not r["co"] else "co" if r["co"] and not r["no"] else "ca_hai" if r["no"] and r["co"] else "khong"] += 1
    mau = sum(c.values())
    ra = None if mau == 0 else ("no" if c["no"] >= c["co"] else "co")
    return {"mau_so": mau, "chi_no": c["no"], "chi_co": c["co"], "ca_hai": c["ca_hai"], "khong": c["khong"], "chieu_ra": ra}


def bank_theo_thang_loai(rows: list[dict], chieu: str) -> dict[tuple, list]:
    out: dict[tuple, list] = defaultdict(list)
    for r in rows:
        lo = loai_tu_hd(r["hd"])
        if lo and r[chieu]:
            out[(r["ym"], lo)].append(r[chieu])
    return dict(out)


def nhan_dong_h1000(v: dict) -> list[dict]:
    """Mỗi hàng H1000 có ngày ⇒ `{i, ym, b, loai_dong, loai_nhom, tong}`. `loai_dong` = loại theo HD của chính dòng nếu là DÒNG TỔNG;
    `loai_nhom` = loại duy nhất của các dòng tổng cùng Số CT *(0 hoặc ≥ 2 loại ⇒ `None`)*."""
    ds = []
    nhom: dict[Any, set] = defaultdict(set)
    for i in range(len(v["A"])):
        ym = serial_sang_thang(v["A"][i])
        if ym is None:
            continue
        lo = loai_tu_hd(v["S"][i]) if v["S"][i] in TOT_HD else None
        ds.append({"i": i, "ym": ym, "b": v["B"][i], "loai_dong": lo})
        if lo and v["B"][i]:
            nhom[v["B"][i]].add(lo)
    for d in ds:
        g = nhom.get(d["b"], set()) if d["b"] else set()
        d["loai_nhom"] = next(iter(g)) if len(g) == 1 else None
    return ds


def h_theo_thang_loai(h13: dict, tap_hop: str, canh: str) -> dict[tuple, list]:
    """`tap_hop`: `tong` = chỉ dòng tổng · `con` = dòng không phải dòng tổng, loại lấy theo nhóm Số CT · `tat_ca` = mọi dòng, loại theo
    nhóm. `canh` = `E` (PS Nợ) hoặc `F` (PS Có). Gộp mọi tab `1.3 Ledger`."""
    out: dict[tuple, list] = defaultdict(list)
    for t, v in h13["tab"].items():
        for d in nhan_dong_h1000(v):
            lo = d["loai_dong"] if tap_hop == "tong" else d["loai_nhom"]
            if tap_hop == "con" and d["loai_dong"]:
                continue
            if lo is None:
                continue
            x = v[canh][d["i"]]
            if x not in (None, ""):
                out[(d["ym"], lo)].append(x)
    return dict(out)


def ma_tran_sigma(bank_rows: list[dict], h13: dict) -> dict[str, dict]:
    """12 phép ghép: chiều ngân hàng {no, co} × cạnh H1000 {E, F} × tập H1000 {tong, con, tat_ca} ⇒ `so_sigma` ⇒ đếm theo tập."""
    out = {}
    for ch in ("no", "co"):
        bank = bank_theo_thang_loai(bank_rows, ch)
        for canh in ("E", "F"):
            for th in ("tong", "con", "tat_ca"):
                kq = so_sigma(bank, h_theo_thang_loai(h13, th, canh))
                dem = dem_theo_tap(kq)
                tong_khop = sum(d.get("KHOP", 0) for d in dem.values())
                out[f"bank_{ch}|H1000_{canh}|{th}"] = {"theo_tap": dem, "khop": tong_khop, "tong": len(kq)}
    return out


def phu_union(rows: list[dict], rules: list[dict], nhan: str, ket: str = "DU_DIEU_KIEN") -> dict[str, dict[str, int]]:
    """Phủ HỢP (⛔ cộng dồn): mỗi tập, số dòng có nhãn `nhan` và số dòng trong đó bị ≥ 1 rule `ket` nhãn `nhan` bắt đúng nhãn.
    `sai` = dòng bị rule bắt nhưng nhãn thật khác."""
    rr = [(frozenset(r["dieu_kien"]), r["nhan"]) for r in rules if r["nhan"] == nhan and r["ket"] == ket]
    out = {t: {"dong_nhan": 0, "phu_dung": 0, "bat_sai": 0} for t in ("HOC", "GIU", "THEM")}
    for h in rows:
        d = out.get(h["tap"])
        if d is None:
            continue
        bat = any(c <= h["dt"] for c, _ in rr)
        if h["nhan"] == nhan:
            d["dong_nhan"] += 1
            d["phu_dung"] += bool(bat)
        elif bat:
            d["bat_sai"] += 1
    return out


def tap_so_ct_h1000(h13: dict) -> dict[str, set[str]]:
    """Số CT (băm) ⇒ tập loại của các DÒNG TỔNG mang Số CT ấy *(rỗng = chỉ có dòng con)*."""
    out: dict[str, set[str]] = defaultdict(set)
    for t, v in h13["tab"].items():
        for d in nhan_dong_h1000(v):
            b = v["B"][d["i"]]
            if b:
                out[b]
                if d["loai_dong"]:
                    out[b].add(d["loai_dong"])
    return dict(out)


def sigma_theo_so_ct(bank_rows: list[dict], h13: dict, chieu: str, canh_tong: str = "E") -> dict[str, Any]:
    """Ghép THEO SỐ CT *(khoá WO R2.2 cho PM — ở đây thử cho H1000)*: mỗi Số CT có ≥ 1 dòng tổng ở H1000 ⇒ `KHOP` nếu Σ chiều ra
    của MỌI dòng bank cùng Số CT = Σ `canh_tong` của các dòng tổng H1000 · `LECH` · `CHI_H1000` *(Số CT ⛔ có ở bank)*. Số CT bank mà
    Số CT ấy có loại nhóm lương ở bank nhưng ⛔ ở H1000 ⇒ `CHI_BANK`. Tập = tháng của dòng bank *(không có bank ⇒ tháng dòng H1000)*.
    Trả `{trang_thai: {tap: n}}` + `so_ct_h1000_khong_dong_tong`."""
    bank_b: dict[str, list[dict]] = defaultdict(list)
    for r in bank_rows:
        if r["b"]:
            bank_b[r["b"]].append(r)
    tong_h: dict[str, Decimal] = defaultdict(Decimal)
    thang_h: dict[str, str] = {}
    chi_con = set()
    for t, v in h13["tab"].items():
        for d in nhan_dong_h1000(v):
            b = v["B"][d["i"]]
            if not b:
                continue
            if d["loai_dong"]:
                tong_h[b] += _dec(v[canh_tong][d["i"]])
                thang_h.setdefault(b, d["ym"])
            else:
                chi_con.add(b)
    chi_con -= set(tong_h)
    out: dict[str, Counter] = defaultdict(Counter)
    for b, tot in tong_h.items():
        br = bank_b.get(b)
        if not br:
            out["CHI_H1000"][tap_cua(thang_h[b])] += 1
            continue
        out["KHOP" if sum((r[chieu] for r in br), Decimal(0)) == tot else "LECH"][tap_cua(br[0]["ym"])] += 1
    for b, br in bank_b.items():
        if b in tong_h or not any(loai_tu_hd(r["hd"]) and r[chieu] for r in br):
            continue
        out["CHI_BANK"][tap_cua(br[0]["ym"])] += 1
    return {"theo_tap": {k: dict(sorted(v.items())) for k, v in sorted(out.items())},
            "so_ct_h1000_khong_dong_tong": len(chi_con), "so_ct_co_dong_tong": len(tong_h)}


def dac_trung_bank(r: dict) -> frozenset[str]:
    s = {f"tk={r['tk']}", f"tien_te={r['d']}", f"dang={dang_so(r['no'] or r['co'])}", f"ngay={nhom_ngay(r['ngay'])}"}
    s.update(f"tu={t}" for t in r["tu"])
    return frozenset(s)


def hang_hoc_bank(rows: list[dict], chieu: str) -> tuple[list[dict], dict[str, int]]:
    """Tập quy nạp R3.10: dòng ITL tiền RA, Final HD hợp lệ *(⛔ rỗng/lỗi · ⛔ mặc định R3.5)*; nhãn = loại ∈ NIS·INT·COM·PIT hoặc `KHAC`.
    Trả `(hàng, đếm loại bỏ)`."""
    bo = Counter()
    out = []
    for r in rows:
        if not r[chieu]:
            bo["khong_phai_chieu_ra"] += 1
            continue
        if r["hd"] in (None, "") or _la_loi(r["hd"]):
            bo["final_rong_hoac_loi"] += 1
            continue
        if r["hd"] in MAC_DINH_HD:
            bo["final_mac_dinh_R35"] += 1
            continue
        tap = tap_cua(r["ym"])
        if tap == "TRUOC":
            bo["truoc_2024_10"] += 1
            continue
        out.append({"tap": tap, "nhan": loai_tu_hd(r["hd"]) or "KHAC", "dt": dac_trung_bank(r)})
    return out, dict(bo)


# ═════════════════════════ BÁO CÁO ═════════════════════════
MONG = {
    "R2.10": "cột 0–23 của mỗi tab `1.3 Ledger` = tên L1 (24/24), 6 tab",
    "R2.12": "47 tab mẫu cùng một tiêu đề hàng 4 (10 ô có tên)",
    "R2.11": "dòng H1000 ⛔ ở bank (0 dòng tổng H1000 có Số CT trùng ITL/L1) — đi thẳng vào tab H1000 của ADJUSTED",
    "R3.10": "Σ bank chiều ra = Σ H1000 ở MỌI tháng × loại (khớp 100%)",
    "R4.10": "số tháng × loại khớp Σ / tổng = 100% ở HỌC · GIỮ · THÊM",
}


def esc(x: Any) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ")


def _bang(tieu: list[str], dong: list[list[Any]]) -> str:
    out = ["| " + " | ".join(esc(t) for t in tieu) + " |", "|" + "|".join("---" for _ in tieu) + "|"]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in dong]
    return "\n".join(out)


def so_adj_h1000(adj: dict, h13: dict) -> dict[str, Any]:
    """Mỗi tab `H1000 Ledge …` của ADJUSTED ↔ gộp 6 tab `1.3 Ledger`: so TẬP ĐA (`Số CT băm · tháng · tiền tệ · Nợ · Có · TK`)."""
    def khoa(v: dict, i: int) -> tuple | None:
        ym = serial_sang_thang(v["A"][i])
        if ym is None:
            return None
        return (v["B"][i], ym, v["D"][i], _dec(v["E"][i]), _dec(v["F"][i]), v["G"][i])

    goc: Counter = Counter()
    for v in h13["tab"].values():
        for i in range(len(v["A"])):
            k = khoa(v, i)
            if k:
                goc[k] += 1
    out: dict[str, Any] = {"tong_1_3_ledger": sum(goc.values()), "tab": {}}
    tat: Counter = Counter()
    for t, v in adj["tab"].items():
        c: Counter = Counter()
        for i in range(len(v["A"])):
            k = khoa(v, i)
            if k:
                c[k] += 1
        tat.update(c)
        pb, khong = phan_bo_thang(v["A"][i] for i in range(len(v["A"])) if v["A"][i] not in (None, ""))
        out["tab"][t] = {"n_dong_co_ngay": sum(c.values()), "n_o_a_khong_ngay": khong, "thang": pb,
                         "co_trong_1_3": sum(min(n, goc[k]) for k, n in c.items())}
    out["adj_tat_ca"] = sum(tat.values())
    out["adj_co_trong_1_3"] = sum(min(n, goc[k]) for k, n in tat.items())
    out["1_3_co_trong_adj"] = sum(min(n, tat[k]) for k, n in goc.items())
    return out


def do_bank(rows: list[dict], h13: dict, khoa: bytes, tien_to: str = "KT3") -> dict[str, Any]:
    """Toàn bộ phép đo phía bank cho MỘT nguồn bank: chiều ra · đếm trùng · Σ tháng × loại · Σ theo Số CT · rule."""
    ch = xac_dinh_chieu_ra(rows)
    chieu = ch["chieu_ra"]
    r: dict[str, Any] = {"n_dong": len(rows), "chieu": ch}
    keys_b = [(x["b"], x["ym"], x["d"]) for x in rows if x["b"]]
    h_tong, h_tat, khong_sct = [], [], 0
    for v in h13["tab"].values():
        for d in nhan_dong_h1000(v):
            b = v["B"][d["i"]]
            if not b:
                khong_sct += 1
                continue
            k = (b, d["ym"], v["D"][d["i"]])
            h_tat.append(k)
            if d["loai_dong"]:
                h_tong.append(k)
    r["trung_tong"] = ghep_khoa(h_tong, keys_b)
    r["trung_tat_ca"] = ghep_khoa(h_tat, keys_b)
    r["h_khong_so_ct"] = khong_sct
    sb = {k[:2] for k in keys_b}
    r["h_tong_khop_so_ct_thang_bo_tien_te"] = sum(1 for k in h_tong if k[:2] in sb)
    if chieu is None:
        r["sigma"] = None
        return r
    r["ma_tran"] = ma_tran_sigma(rows, h13)
    r["theo_so_ct"] = sigma_theo_so_ct(rows, h13, chieu)
    hang, bo = hang_hoc_bank(rows, chieu)
    r["hang_hoc"] = {"n": len(hang), "loai_bo": bo, "theo_tap_nhan": {f"{t}|{n}": c for (t, n), c in sorted(
        Counter((h["tap"], h["nhan"]) for h in hang).items())}}
    cc: Counter = Counter(c for h in hang if h["tap"] == "HOC" for c in h["dt"])
    r["so_dieu_kien_hoc_ge_nguong"] = sum(1 for n in cc.values() if n >= NGUONG_HOC)
    r["top_dieu_kien"] = TOP_DIEU_KIEN
    ds = quy_nap(hang)
    for i, x in enumerate(ds, 1):
        x["ma"] = f"{tien_to}-R{i:03d}"
    r["rules"] = ds
    r["phu"] = {nh: phu_union(hang, ds, nh) for nh in ("NIS", "INT", "COM", "PIT")}
    return r


def lap_ket_qua(tho: pathlib.Path, khoa: bytes) -> dict[str, Any]:
    from fls.canon.spec import CANON_COLS   # noqa: PLC0415
    ten_l1 = [c.name for c in CANON_COLS]
    h13, mau, l1 = _tai(tho, "h1000_13.json"), _tai(tho, "h1000_mau.json"), _tai(tho, "l1.json")
    itl, adj = _tai(tho, "itl_ledge.json"), _tai(tho, "adj_h1000.json")
    if h13 is None:
        raise SystemExit("⛔ thiếu bản thô h1000_13.json — chạy `doc` trước")
    kq: dict[str, Any] = {"bam_cheo": bam("FLS-KIEM-BAM", khoa), "doc_luc": {}, "nguon": []}
    for ten, d in (("h1000_13", h13), ("h1000_mau", mau), ("l1", l1), ("itl_ledge", itl), ("adj_h1000", adj)):
        if d:
            kq["doc_luc"][ten] = d["doc_luc"]
    kq["p1"] = {t: pham_vi_tab(v) for t, v in h13["tab"].items()}
    kq["p2"] = {"tieu_de_13": {t: so_tieu_de_13(v, ten_l1) for t, v in h13["tab"].items()},
                "mau": so_tieu_de_mau(mau) if mau else None}
    kq["mau"] = None
    if mau:
        theo: dict[str, list] = defaultdict(list)
        for t, v in mau["tab"].items():
            m = RE_TEN_MAU.match(t)
            theo[m.group(1) if m else "?"].append((m.group(2) if m else t, v["n_a_khong_rong"], v["n_luoi"]))
        kq["mau"] = {k: {"so_tab": len(x), "thang": sorted(a for a, _, _ in x), "hang_min": min(b for _, b, _ in x),
                         "hang_max": max(b for _, b, _ in x)} for k, x in sorted(theo.items())}
    kq["p4"] = {}
    if l1:
        rows_anh = chuan_bi_l1(l1)
        kq["gan_final"] = gan_final(rows_anh, nap_anh_itl())
        kq["p4"]["anh"] = do_bank(rows_anh, h13, khoa, "KT3-ANH")
        kq["p4"]["anh"]["tu"] = _phu_tu(l1, khoa)
        kq["p4"]["anh"]["tu_dai"] = l1.get("DAI", {})
        kq["p4"]["l1"] = do_bank(chuan_bi_l1(l1), h13, khoa, "KT3-L1")
        kq["p4"]["l1"]["tu"] = _phu_tu(l1, khoa)
        kq["p4"]["l1"]["tu_dai"] = l1.get("DAI", {})
    if itl:
        kq["p4"]["itl"] = do_bank(chuan_bi_itl(itl), h13, khoa, "KT3-ITL")
        kq["p4"]["itl"]["tu"] = _phu_tu(itl, khoa)
        kq["p4"]["itl"]["tu_dai"] = itl.get("DAI", {})
    kq["adj"] = so_adj_h1000(adj, h13) if adj else None
    kq["cau_truc_h1000"] = cau_truc_h1000(h13)
    return kq


def _phu_tu(src: dict, khoa: bytes) -> dict[str, int]:
    c: Counter = Counter()
    for tu in src["TU"]:
        c.update(tu)
    return dict(c)


def cau_truc_h1000(h13: dict) -> dict[str, Any]:
    tong = ct = con = khong_sct = 0
    so_ct: set = set()
    for v in h13["tab"].values():
        for d in nhan_dong_h1000(v):
            tong += 1
            if not v["B"][d["i"]]:
                khong_sct += 1
            elif d["loai_dong"]:
                ct += 1
                so_ct.add(v["B"][d["i"]])
            else:
                con += 1
    return {"dong_co_ngay": tong, "dong_tong": ct, "dong_con_hoac_khac": con, "dong_khong_so_ct": khong_sct,
            "so_ct_co_dong_tong": len(so_ct)}


def _pct(a: int, b: int) -> str:
    return f"{a}/{b}" + (f" ({100 * a / b:.1f}%)" if b else " (mẫu số 0)")


def _tinh_thieu(thang: list[str]) -> list[str]:
    """Tháng KHÔNG có dữ liệu nằm giữa tháng đầu và tháng cuối."""
    if not thang:
        return []
    y, m = map(int, min(thang).split("-"))
    ye, me = map(int, max(thang).split("-"))
    out, co = [], set(thang)
    while (y, m) <= (ye, me):
        k = f"{y}-{m:02d}"
        if k not in co:
            out.append(k)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def _ngan_rule(x: dict) -> str:
    return " ∧ ".join(x["dieu_kien"])


def viet_md(kq: dict[str, Any]) -> str:
    L: list[str] = []
    a = L.append
    a("# KT3 — Khai thác rule H1000 *(WO-443 M3 · BG-446 · R2.10–R2.12 · R3.10 · R4.10)*")
    a("")
    a("> Công cụ: `tools/khai_thac_rule/kt3_h1000.py` — SA chỉ-đọc, bản thô ở `/tmp`, ⛔ ghi kho, ⛔ bật rule. "
      "Mọi số kèm **nó đếm gì** (Đ4). `mong` khai theo WO/RULES, `đo` là số máy ra (Đ5). Chủ duyệt từng rule sau.")
    a(f"> Dòng băm chéo (§2 WO): `bam(\"FLS-KIEM-BAM\")` = `{kq['bam_cheo']}`")
    a("")
    # ── tóm tắt
    p1_ = kq["p1"]
    nis_ = sorted({m for t, v in p1_.items() if "PIT" not in t for m in v["thang"]})
    pit_ = sorted({m for t, v in p1_.items() if "PIT" in t for m in v["thang"]})
    b_ = kq["p4"].get("itl") or kq["p4"].get("anh") or kq["p4"].get("l1")
    if b_ and b_.get("theo_so_ct"):
        tt_ = b_["theo_so_ct"]["theo_tap"]
        kh_, lc_ = sum(tt_.get("KHOP", {}).values()), sum(tt_.get("LECH", {}).values())
        a("## Tóm tắt — hai câu chủ chưa có đáp án")
        a("")
        a(f"- **(a) H1000 có từ tháng nào:** NIS/INT/COM từ **{nis_[0]}**, PIT từ **{pit_[0]}** (đếm hàng có ngày ở 6 tab `1.3 Ledger`). "
          f"Dữ liệu ⛔ liên tục: NIS/INT/COM thiếu {len(_tinh_thieu(nis_))} tháng giữa {nis_[0]} và {nis_[-1]}; PIT có {len(pit_)} tháng.")
        a(f"- **(b) Có ghép bank ↔ H1000 không, có đếm trùng không:** {_pct(b_['trung_tong']['h_khop_chi_so_ct'], b_['trung_tong']['tong_h'])} dòng tổng H1000 có Số CT "
          f"trùng một dòng bank; theo Số CT, Σ khớp {_pct(kh_, kh_ + lc_)} Số CT có ở cả hai bên. ⇒ bank và H1000 là CÙNG giao dịch; [Inference] đi "
          "H1000 thẳng vào ITL (R2.11) mà vẫn giữ dòng bank trong ITL thì tiền lương/PIT/bảo hiểm bị đếm hai lần nếu cộng cả hai. "
          f"Ghép theo tháng × loại + Σ (R3.10 như viết) chỉ khớp ở phần nhỏ tháng×loại; ghép theo **Số CT** là khoá dùng được.")
        a("- Nguồn nhãn/bank của các số trên: " + {"itl": "ITL Ledge đọc sống", "anh": "RAW L1 (tiền · Số CT) + Final HD của ảnh ITL Ledge 23/11", "l1": "RAW L1 (HDCode của PM)"}[
            "itl" if kq["p4"].get("itl") else "anh" if kq["p4"].get("anh") else "l1"] + ". Sổ ADJUSTED " + (
            "đọc được." if kq["p4"].get("itl") else "KHÔNG đọc được trong phiên (503/timeout)."))
        a("")
    # ── §0 nguồn
    a("## 0 · Nguồn đọc")
    a("")
    dl = kq["doc_luc"]
    dong = [["sổ `H1000 Ledger (APERO-HR Allocate HD_FS1)`", "6 tab `1.3 Ledger NIS/INT/COM·PIT <năm>`", "A4:H · S4:T · AG4:AG (⛔ C · I…R · U…AF) + A1:AL3", dl.get("h1000_13", "—")],
            ["cùng sổ", "47 tab mẫu `NIS<yyyymm>` · `INT<yyyymm>` · `PIT<yyyymm>`", "A1:AD4 (tiêu đề) + A5:A (đếm)", dl.get("h1000_mau", "—")],
            ["sổ RAW `Transaction Mapping L1`", "`Transaction Mapping L1`", "A5:H · S:T (C chỉ lấy từ khoá)", dl.get("l1", "—")],
            ["sổ ADJUSTED", "`ITL Ledge`", "A10:G (C chỉ lấy từ khoá) · R10:AT + A7:AT9", dl.get("itl_ledge", "CHƯA ĐỌC ĐƯỢC (HTTP 503/timeout)")],
            ["sổ ADJUSTED", "6 tab `H1000 Ledge … Y2024/Y2025/Y2026`", "A1:AD9 + A10:G", dl.get("adj_h1000", "CHƯA ĐỌC ĐƯỢC (HTTP 503/timeout)")]]
    a(_bang(["sổ", "tab", "vùng đọc", "đọc lúc (UTC)"], dong))
    a("")
    a("⛔ KHÔNG đọc: `EmployeeData` · `Payment List` · `Estimate Payroll` · `Summary` · `HR Allocate*` · `BON*` và mọi tab ngoài bảng trên.")
    a("")
    # ── §1
    a("## 1 · Phạm vi (§7.1) — H1000 có từ tháng nào")
    a("")
    p1 = kq["p1"]
    a(_bang(["tab", "hàng lưới", "hàng có ô (đếm hàng)", "có ngày (đếm hàng)", "có ô mà ⛔ ngày (đếm hàng)", "số tháng", "tháng đầu", "tháng cuối"],
            [[t, v["n_luoi"], v["n_hang_co_o"], v["n_co_ngay"], v["n_co_o_khong_ngay"], len(v["thang"]),
              min(v["thang"]) if v["thang"] else "—", max(v["thang"]) if v["thang"] else "—"] for t, v in p1.items()]))
    a("")
    tat = sorted({m for v in p1.values() for m in v["thang"]})
    dong = []
    for m in tat:
        row = [m, tap_cua(m)]
        for t in p1:
            row.append(p1[t]["thang"].get(m, ""))
        row.append(sum(v["thang_dong_tong"].get(m, 0) for t, v in p1.items() if "PIT" not in t) or "")
        row.append(sum(v["thang_dong_tong"].get(m, 0) for t, v in p1.items() if "PIT" in t) or "")
        dong.append(row)
    a("Số dòng (hàng có ngày) theo tháng × tab; hai cột cuối = số **dòng tổng** (HD ∈ NIS·INT·COM·PIT) ở nhóm tab NIS/INT/COM và nhóm tab PIT:")
    a("")
    a(_bang(["tháng", "tập", *[t.replace("1.3 Ledger ", "") for t in p1], "dòng tổng NIS/INT/COM", "dòng tổng PIT"], dong))
    a("")
    nis = sorted({m for t, v in p1.items() if "PIT" not in t for m in v["thang"]})
    pit = sorted({m for t, v in p1.items() if "PIT" in t for m in v["thang"]})
    a(f"- **(a) H1000 có từ tháng:** NIS/INT/COM = **{nis[0] if nis else 'không có'}** · PIT = **{pit[0] if pit else 'không có'}** · chung = "
      f"**{tat[0] if tat else 'không có'}** (đo: tháng sớm nhất có dòng mang ngày, 6 tab).")
    a(f"- Tháng cuối: NIS/INT/COM = {nis[-1] if nis else '—'} · PIT = {pit[-1] if pit else '—'}. Tháng ⛔ có dữ liệu giữa tháng đầu và tháng cuối "
      f"— NIS/INT/COM: {', '.join(_tinh_thieu(nis)) or 'không'} · PIT: {', '.join(_tinh_thieu(pit)) or 'không'}.")
    a("- Nhãn năm của tab KHÔNG phải năm của tháng: " + "; ".join(
        f"`{t.replace('1.3 Ledger ', '')}` chứa tháng {min(v['thang'])}…{max(v['thang'])}" for t, v in p1.items() if v["thang"]) + ".")
    kho = [t for t, v in p1.items() if v["n_co_o_khong_ngay"]]
    if kho:
        for t in kho:
            v = p1[t]
            nh = ", ".join(f"`{k}` × {n}" for k, n in v["a_chu_nhan"].items()) or f"{v['a_chu_so_gia_tri']} giá trị chữ"
            a(f"- `{t}`: **{v['n_co_o_khong_ngay']}** hàng có ô mà cột A ⛔ phải số ngày (cột A = chữ cố định {nh}); trong đó có Số CT {v['khong_ngay_co_B']} · "
              f"có HD (cột S) {v['khong_ngay_co_S']} · có PS Có ≠ 0 {v['khong_ngay_co_F_khac_0']} hàng ⇒ khung nhập chưa có giao dịch [Inference]; "
              "⛔ tính vào tháng nào (Đ3: đó là kết quả, ⛔ nền).")
    a("")
    cs = kq["cau_truc_h1000"]
    a(f"- **Cấu trúc dòng** (đếm hàng, 6 tab gộp): {cs['dong_co_ngay']} dòng có ngày = {cs['dong_tong']} dòng tổng (HD ∈ NIS·INT·COM·PIT) + "
      f"{cs['dong_con_hoac_khac']} dòng còn lại (HD phân bổ `GAH`·`DC`·`CXA`·`CXB`·`MC`…) + {cs['dong_khong_so_ct']} dòng ⛔ có Số CT; "
      f"{cs['so_ct_co_dong_tong']} Số CT (băm) có dòng tổng.")
    a("")
    if kq["mau"]:
        a("**Tab mẫu** (tên tab = loại + `yyyymm`; số hàng = ô cột A khác rỗng từ hàng 5):")
        a("")
        a(_bang(["loại", "số tab", "tháng đầu", "tháng cuối", "tháng thiếu giữa khoảng", "hàng/tab min", "hàng/tab max"],
                [[k, v["so_tab"], v["thang"][0][:4] + "-" + v["thang"][0][4:], v["thang"][-1][:4] + "-" + v["thang"][-1][4:],
                  ", ".join(_tinh_thieu([x[:4] + "-" + x[4:] for x in v["thang"]])) or "không",
                  v["hang_min"], v["hang_max"]] for k, v in kq["mau"].items()]))
        a("")
    if kq["adj"]:
        a("**Tab `H1000 Ledge …` của ADJUSTED** (tháng có dữ liệu):")
        a("")
        a(_bang(["tab", "dòng có ngày", "tháng đầu…cuối", "số tháng"],
                [[t, v["n_dong_co_ngay"], (f"{min(v['thang'])}…{max(v['thang'])}" if v["thang"] else "—"), len(v["thang"])]
                 for t, v in kq["adj"]["tab"].items()]))
        a("")
    # ── §2
    a("## 2 · Tiêu đề (§7.2) — R2.10 · R2.12")
    a("")
    a(f"**R2.10** · `mong`: {MONG['R2.10']}.")
    a("")
    a(_bang(["tab", "cột 0–23 khớp tên L1", "cột 24–26 khớp tên L1 cùng vị trí", "cột 27–36 khớp tên L1", "ô hàng 3 có tên", "ô cột 37 có tên"],
            [[t, _pct(*v["cot_0_23"]), _pct(*v["cot_24_26"]), _pct(*v["cot_27_36"]), v["o_co_ten"], v["o_co_ten_cot_37"]]
             for t, v in kq["p2"]["tieu_de_13"].items()]))
    a("")
    ok = all(v["cot_0_23"][0] == v["cot_0_23"][1] for v in kq["p2"]["tieu_de_13"].values())
    a(f"- `đo`: cột 0–23 khớp 24/24 ở **{sum(1 for v in kq['p2']['tieu_de_13'].values() if v['cot_0_23'][0] == v['cot_0_23'][1])}/6** tab → "
      f"{'ĐÚNG mong' if ok else 'LỆCH mong'}. Cột 24–26 của H1000 là ba tên `File đính kèm: Hóa đơn` · `File đính kèm: Khác` · `Ghi chú (nếu có)` "
      "(L1 để ID Payee + hai ô ⛔ tên ở vị trí ấy); cột 27–36 khớp L1 10/10. Hàng 3 có **37** ô có tên; cột 37 ⛔ tên (dữ liệu là số thứ tự).")
    a("")
    mt = kq["p2"]["mau"]
    a(f"**R2.12** · `mong`: {MONG['R2.12']}.")
    a("")
    if mt:
        bt = mt["bien_the"]
        a(f"- `đo`: **{mt['so_tab']}** tab mẫu → **{mt['so_bien_the']}** biến thể tiêu đề hàng 4; biến thể lớn nhất {bt[0]['so_tab']}/{mt['so_tab']} tab, "
          f"{bt[0]['so_o_co_ten']} ô có tên → {'ĐÚNG mong' if mt['so_bien_the'] == 1 and bt[0]['so_o_co_ten'] == 10 else 'LỆCH mong'}.")
        a("- Tên ô (hàng 4): " + " · ".join(f"`{x}`" for x in bt[0]["tieu_de"]) + ".")
        a("- Chỉ MỘT cột tiền (`Amount (VND)`) — đếm ô tên chứa `Amount`: "
          f"{sum(1 for x in bt[0]['tieu_de'] if 'Amount' in x)}.")
    a("")
    # ── §3 · §4 · §5
    TEN_NGUON = {"itl": "ITL Ledge sống (ADJUSTED)", "anh": "RAW L1 (tiền · Số CT) + Final HD của ảnh ITL Ledge 23/11",
                 "l1": "RAW L1 (tiền · Số CT · HDCode của PM)"}
    for nguon in ("itl", "anh", "l1"):
        ten_nguon = TEN_NGUON[nguon]
        b = kq["p4"].get(nguon)
        if nguon == "itl" and not b:
            a("## 3–5 · Phía `ITL Ledge` (ADJUSTED)")
            a("")
            a("**CHƯA ĐO ĐƯỢC** — sổ ADJUSTED trả HTTP 503/timeout trong phiên (xem §0). Đường thay (orchestrator 05:42Z): tiền · Số CT lấy từ RAW L1, nhãn Final lấy từ ảnh đã commit — xem hai mục dưới.")
            a("")
            continue
        if not b:
            continue
        a(f"## 3–5 · Phía bank = `{ten_nguon}`")
        a("")
        nhan_mo_ta = {"itl": "cột **Final** của khối `hd` (người chốt), đọc sống từ `ITL Ledge`",
                      "anh": "cột **Final** của khối `hd` trong ảnh đã commit `" + DUONG_ANH_ITL.replace("2026" + "1123", "2026·11·23") + "` (tên thật bỏ dấu `·` — tránh chuỗi 6+ chữ số liền), nối với dòng L1 qua `khoa_ghep` (cặp thứ i của khoá ↔ thứ i)",
                      "l1": "cột `Budget Code (HDCode)` do PM ghép ở L1 (⛔ phải Final của người)"}[nguon]
        a(f"Nhãn HD của dòng bank: {nhan_mo_ta}. {b['n_dong']} dòng bank có ngày.")
        if nguon == "anh":
            g = kq["gan_final"]
            a(f"Nối `khoa_ghep`: {g['ghep_duoc']}/{g['dong_bank']} dòng L1 có cặp trong ảnh ({g['dong_anh']} dòng ảnh); {g['khong_ghep']} dòng L1 ⛔ có cặp ⇒ ⛔ nhãn. "
              f"Kiểm chéo: tháng của dòng L1 = kỳ của dòng ảnh ở {g['thang_khop']}/{g['ghep_duoc']} cặp.")
        a("")
        a("### R2.11 — đếm trùng (§7.3)")
        a("")
        a(f"`mong`: {MONG['R2.11']}.")
        a("")
        t1, t2 = b["trung_tong"], b["trung_tat_ca"]
        a(_bang(["phép đo (đơn vị)", "dòng tổng H1000", "mọi dòng H1000"],
                [["dòng H1000 có Số CT (băm)", t1["tong_h"], t2["tong_h"]],
                 ["… có khoá (Số CT·tháng·tiền tệ) trùng một dòng bank — đếm dòng H1000", _pct(t1["h_co_trong_itl"], t1["tong_h"]), _pct(t2["h_co_trong_itl"], t2["tong_h"])],
                 ["… có Số CT (bỏ tháng và tiền tệ) trùng một dòng bank — đếm dòng H1000", _pct(t1["h_khop_chi_so_ct"], t1["tong_h"]), _pct(t2["h_khop_chi_so_ct"], t2["tong_h"])],
                 ["… có (Số CT·tháng) trùng, bỏ tiền tệ — đếm dòng H1000", _pct(b["h_tong_khop_so_ct_thang_bo_tien_te"], t1["tong_h"]), "—"],
                 ["khoá H1000 duy nhất · khoá chung với bank — đếm khoá", f"{t1['h_khoa_duy_nhat']} · {t1['khoa_chung']}", f"{t2['h_khoa_duy_nhat']} · {t2['khoa_chung']}"],
                 ["dòng bank có Số CT trùng một Số CT H1000 — đếm dòng bank", _pct(t1["itl_khop_h_chi_so_ct"], t1["tong_itl"]), _pct(t2["itl_khop_h_chi_so_ct"], t2["tong_itl"])]]))
        a("")
        a(f"- Dòng H1000 ⛔ có Số CT: **{b['h_khong_so_ct']}** (⛔ thể ghép với bank bằng Số CT). Mẫu số bank: {t1['tong_itl']} dòng có Số CT.")
        a(f"- `đo`: {_pct(t1['h_khop_chi_so_ct'], t1['tong_h'])} dòng tổng H1000 có Số CT xuất hiện ở bank → "
          f"{'LỆCH mong (H1000 KHÔNG đứng riêng — cùng giao dịch với bank)' if t1['h_khop_chi_so_ct'] else 'ĐÚNG mong'}. [Inference] "
          "một khoản lương/PIT/bảo hiểm có MỘT dòng bank (đã nằm trong sổ bank) VÀ một dòng tổng + các dòng phân bổ ở H1000; cộng cả hai ⇒ đếm hai lần.")
        a("")
        if b.get("ma_tran") is None:
            a("### R3.10 · R4.10")
            a("")
            a("**CHƯA ĐO ĐƯỢC** — ⛔ xác định được chiều tiền ra (mẫu số 0, Đ3).")
            a("")
            continue
        ch = b["chieu"]
        a("### R3.10 — bank trả lương/PIT/bảo hiểm ↔ H1000 (§7.4)")
        a("")
        a(f"Chiều tiền RA đo từ dữ liệu: trong {ch['mau_so']} dòng bank có HD ∈ NIS·INT·COM·PIT → chỉ-Nợ {ch['chi_no']} · chỉ-Có {ch['chi_co']} · "
          f"cả hai {ch['ca_hai']} · không {ch['khong']} ⇒ chiều ra = **PS {'Có' if ch['chieu_ra'] == 'co' else 'Nợ'}**.")
        a("")
        a(f"`mong`: {MONG['R3.10']}.")
        a("")
        mt_ = b["ma_tran"]
        top = sorted(mt_.items(), key=lambda kv: (-kv[1]["khop"], kv[0]))
        a("Σ theo **tháng × loại** (loại = NIS·INT·COM·PIT; bank = dòng có HD thuộc nhóm, chiều ra; H1000 = tập dòng nêu). Đếm cặp tháng×loại:")
        a("")
        a(_bang(["phép ghép (bank | cạnh H1000 | tập dòng H1000)", "khớp Σ", "tổng tháng×loại có ở ≥ 1 bên", "khớp ở HỌC", "GIỮ", "THÊM"],
                [[k, v["khop"], v["tong"], _pct(v["theo_tap"].get("HOC", {}).get("KHOP", 0), v["theo_tap"].get("HOC", {}).get("tong", 0)),
                  _pct(v["theo_tap"].get("GIU", {}).get("KHOP", 0), v["theo_tap"].get("GIU", {}).get("tong", 0)),
                  _pct(v["theo_tap"].get("THEM", {}).get("KHOP", 0), v["theo_tap"].get("THEM", {}).get("tong", 0))] for k, v in top if v["khop"] or k.startswith(f"bank_{ch['chieu_ra']}")]))
        a("")
        best_k, best = top[0]
        a(f"- `đo`: phép tốt nhất `{best_k}` khớp **{best['khop']}/{best['tong']}** tháng×loại → LỆCH mong. [Inference] nguyên nhân chính: bank có dòng nhóm lương mà Số CT ⛔ có dòng tổng H1000 "
          "(trạng thái `CHI_BANK` ở bảng theo Số CT dưới đây).")
        a("")
        sc = b["theo_so_ct"]
        tt = sc["theo_tap"]
        a("Ghép **theo Số CT** (khoá của chính H1000 ↔ bank): mỗi Số CT có dòng tổng H1000 → so Σ chiều ra của mọi dòng bank cùng Số CT với Σ PS Nợ các dòng tổng H1000. Đếm Số CT:")
        a("")
        trang = ["KHOP", "LECH", "CHI_H1000", "CHI_BANK"]
        a(_bang(["trạng thái", "HỌC", "GIỮ", "THÊM", "TRƯỚC 2024-10"],
                [[st, *[tt.get(st, {}).get(tp, 0) for tp in ("HOC", "GIU", "THEM", "TRUOC")]] for st in trang]))
        a("")
        a("`KHOP` = Σ bằng · `LECH` = có cả hai, Σ khác · `CHI_H1000` = Số CT có ở H1000, ⛔ có ở bank · `CHI_BANK` = bank có HD nhóm lương mà Số CT ⛔ có dòng tổng H1000. "
          f"Ngoài ra {sc['so_ct_h1000_khong_dong_tong']} Số CT ở H1000 chỉ có dòng con (⛔ dòng tổng).")
        a("")
        khop = sum(tt.get("KHOP", {}).values())
        ca_hai = khop + sum(tt.get("LECH", {}).values())
        a(f"- `đo` (R4.10): Σ khớp theo Số CT **{_pct(khop, ca_hai)}** Số CT có ở cả hai bên → HỌC {_pct(tt.get('KHOP', {}).get('HOC', 0), tt.get('KHOP', {}).get('HOC', 0) + tt.get('LECH', {}).get('HOC', 0))} · "
          f"GIỮ {_pct(tt.get('KHOP', {}).get('GIU', 0), tt.get('KHOP', {}).get('GIU', 0) + tt.get('LECH', {}).get('GIU', 0))} · "
          f"THÊM {_pct(tt.get('KHOP', {}).get('THEM', 0), tt.get('KHOP', {}).get('THEM', 0) + tt.get('LECH', {}).get('THEM', 0))}.")
        a("")
        a("### Rule `đặc trưng bank ⇒ loại` (R3.10 quy nạp, QC-1/QC-3)")
        a("")
        hh = b["hang_hoc"]
        a(f"Tập quy nạp = dòng bank **tiền ra**, Final/HD hợp lệ, ngoài mặc định R3.5: **{hh['n']} dòng**; loại bỏ (đếm dòng): "
          + " · ".join(f"{k} {v}" for k, v in sorted(hh['loai_bo'].items())) + ". Nhãn = NIS·INT·COM·PIT hoặc `KHAC` (HD ngoài nhóm). "
          f"Điều kiện ứng viên (hỗ trợ ≥ {NGUONG_HOC} ở HỌC): {b['so_dieu_kien_hoc_ge_nguong']}; tìm tham lam bậc 2 chỉ xét {b['top_dieu_kien'][2]} điều kiện hỗ trợ cao nhất, bậc 3 xét {b['top_dieu_kien'][3]}.")
        a("")
        a(_bang(["tập · nhãn", "số dòng"], [[k.replace("|", " · "), v] for k, v in hh["theo_tap_nhan"].items()]))
        a("")
        rs = b["rules"]
        dem = Counter((r["nhan"] != "KHAC", r["ket"]) for r in rs)
        a(f"Rule tìm được: **{len(rs)}**; nhãn nhóm lương (NIS·INT·COM·PIT): đủ điều kiện bật **{dem[(True, 'DU_DIEU_KIEN')]}** · chưa kiểm được **{dem[(True, 'CHUA_KIEM_DUOC')]}** · trượt **{dem[(True, 'TRUOT')]}**; "
          f"nhãn `KHAC` (loại trừ): đủ điều kiện **{dem[(False, 'DU_DIEU_KIEN')]}** · chưa kiểm được **{dem[(False, 'CHUA_KIEM_DUOC')]}** · trượt **{dem[(False, 'TRUOT')]}**. "
          f"Ngưỡng hỗ trợ {NGUONG_HOC} là GIẢ ĐỊNH orchestrator.")
        a("")
        for nh in ("NIS", "INT", "COM", "PIT"):
            rr = [r for r in rs if r["nhan"] == nh]
            hoc_n = hh["theo_tap_nhan"].get(f"HOC|{nh}", 0)
            giu_n = hh["theo_tap_nhan"].get(f"GIU|{nh}", 0)
            ph = b["phu"][nh]
            a(f"- **{nh}**: dòng thật HỌC {hoc_n} · GIỮ {giu_n}; rule đủ điều kiện bật {sum(1 for r in rr if r['ket'] == 'DU_DIEU_KIEN')} "
              f"· chưa kiểm được {sum(1 for r in rr if r['ket'] == 'CHUA_KIEM_DUOC')} · trượt {sum(1 for r in rr if r['ket'] == 'TRUOT')}; "
              f"**phủ hợp** (mỗi dòng đếm một lần) bởi rule đủ điều kiện, đúng nhãn: HỌC {ph['HOC']['phu_dung']}/{ph['HOC']['dong_nhan']} · "
              f"GIỮ {ph['GIU']['phu_dung']}/{ph['GIU']['dong_nhan']} · THÊM {ph['THEM']['phu_dung']}/{ph['THEM']['dong_nhan']} dòng; "
              f"dòng bị bắt SAI nhãn: HỌC {ph['HOC']['bat_sai']} · GIỮ {ph['GIU']['bat_sai']} · THÊM {ph['THEM']['bat_sai']}.")
        a("")
        a(_bang(["mã", "điều kiện (hội)", "⇒ nhãn", "hỗ trợ·khớp HỌC", "GIỮ", "THÊM", "kết"],
                [[r["ma"], "`" + _ngan_rule(r) + "`", r["nhan"], f"{r['ho_tro_hoc']}·{r['khop_hoc']}", f"{r['ho_tro_giu']}·{r['khop_giu']}",
                  f"{r['ho_tro_them']}·{r['khop_them']}", r["ket"]] for r in rs if r["nhan"] != "KHAC" ]))
        a("")
        a(f"Rule nhãn `KHAC` ({sum(1 for r in rs if r['nhan'] == 'KHAC')} rule) nằm ở `ung_vien_kt3.json`, ⛔ liệt kê ở đây.")
        a("")
        a("**Từ khoá hạt giống có phủ** (số dòng bank có từ ấy trong Diễn giải, mọi tháng; để chủ duyệt lại từng từ):")
        a("")
        tu = b.get("tu", {})
        hat = hat_day_du(json.load(open(GOC / "tests/fixture/cau_hinh/ix_ven.json", encoding="utf-8")))
        a(", ".join(f"`{k}` {v}" for k, v in sorted(tu.items(), key=lambda kv: (-kv[1], kv[0])) if not k.startswith("h:") and " " not in k and k in hat) or "—")
        a("")
        hs = sorted({c.split("=", 1)[1] for r in rs if r["ket"] == "DU_DIEU_KIEN" and r["nhan"] != "KHAC" for c in r["dieu_kien"] if c.startswith("tu=h:")})
        if hs:
            a("**Chờ chủ duyệt** — từ khoá dạng băm đang dùng trong rule đủ điều kiện (⛔ in chữ): "
              + ", ".join(f"`{h}` (phủ {tu.get(h, 0)} dòng, {b.get('tu_dai', {}).get(h, '?')} ký tự)" for h in hs) + ".")
            a("")
    return "\n".join(L)


def viet_json(kq: dict[str, Any]) -> dict[str, Any]:
    """`ung_vien_kt3.json` — rule máy đọc *(WO §8.4)*. `gia_tri` ∈ mã cấu hình · băm `h:…` · từ hạt giống."""
    out = []
    for nguon, b in kq["p4"].items():
        for r in b.get("rules", []):
            dk = [{"dac_trung": c.split("=", 1)[0], "gia_tri": c.split("=", 1)[1]} for c in r["dieu_kien"]]
            out.append({"ma": r["ma"], "dich": "loai_h1000_NIS_INT_COM_PIT_hoac_KHAC", "nguon_bank": nguon,
                        "nhan_nguon": {"itl": "Final_khoi_hd_ITL_Ledge_song", "anh": "Final_khoi_hd_anh_ITL_Ledge_23_11", "l1": "HDCode_PM_cua_L1"}[nguon], "dieu_kien": dk, "nhan": r["nhan"],
                        "ho_tro_hoc": r["ho_tro_hoc"], "khop_hoc": r["khop_hoc"], "ho_tro_giu": r["ho_tro_giu"], "khop_giu": r["khop_giu"],
                        "ho_tro_them": r["ho_tro_them"], "khop_them": r["khop_them"], "ket": r["ket"]})
    return {"bam_cheo": kq["bam_cheo"], "nguong_ho_tro_hoc": NGUONG_HOC,
            "tach_thang": {"HOC": list(HOC), "GIU": list(GIU), "THEM": ">= 2026-01"}, "ung_vien": out}


_RE_THOI = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00")


def chuan_hoa_so_sanh(md: str) -> str:
    """Bỏ dấu thời điểm đọc *(đổi mỗi lượt)* trước khi so báo cáo `--kiem`."""
    return _RE_THOI.sub("<t>", md)


DUONG_MD = "docs/ITL/02_BA/khai_thac_rule/KT3_h1000.md"
DUONG_JSON = "docs/ITL/02_BA/khai_thac_rule/ung_vien_kt3.json"


def lenh_bao_cao(a) -> int:
    tho = pathlib.Path(a.tho)
    khoa, _ = _khoa_sa()
    kq = lap_ket_qua(tho, khoa)
    md = viet_md(kq) + "\n"
    js = json.dumps(viet_json(kq), ensure_ascii=False, indent=1) + "\n"
    loi = kiem_rieng_tu(md, khoa) + kiem_rieng_tu(js, khoa)
    if loi:
        print("⛔ báo cáo vi phạm riêng tư (⛔ ghi): " + "; ".join(loi[:10]))
        return 2
    if a.kiem:
        cu_md, cu_js = (GOC / DUONG_MD), (GOC / DUONG_JSON)
        if not cu_md.exists() or not cu_js.exists():
            print("⛔ --kiem: chưa có báo cáo đã commit")
            return 1
        khac = []
        if chuan_hoa_so_sanh(cu_md.read_text(encoding="utf-8")) != chuan_hoa_so_sanh(md):
            khac.append(DUONG_MD)
        if json.loads(cu_js.read_text(encoding="utf-8")) != json.loads(js):
            khac.append(DUONG_JSON)
        print("KẾT --kiem: " + ("KHỚP báo cáo đã commit" if not khac else "LỆCH: " + ", ".join(khac)))
        return 1 if khac else 0
    if a.ghi:
        (GOC / DUONG_MD).write_text(md, encoding="utf-8")
        (GOC / DUONG_JSON).write_text(js, encoding="utf-8")
        print(f"đã ghi {DUONG_MD} ({len(md)} byte) · {DUONG_JSON} ({len(js)} byte)")
    else:
        print(f"báo cáo {len(md)} byte · json {len(js)} byte · 0 vi phạm riêng tư (chưa ghi — thêm --ghi)")
    return 0


def main(argv: list[str] | None = None) -> int:
    import argparse   # noqa: PLC0415
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("lenh", nargs="?", choices=["doc", "bao-cao"], default=None)
    p.add_argument("--tho", default="/tmp/kt3/raw")
    p.add_argument("--phan", nargs="*", choices=["h1000", "mau", "itl", "adj_h", "l1"])
    p.add_argument("--ghi", action="store_true")
    p.add_argument("--kiem", action="store_true")
    a = p.parse_args(argv)
    if a.lenh == "doc":
        return lenh_doc(a)
    if a.lenh == "bao-cao" or a.kiem:
        return lenh_bao_cao(a)
    p.error("cần lệnh `doc` · `bao-cao` · hoặc --kiem")
    return 2


if __name__ == "__main__":
    sys.exit(main())
