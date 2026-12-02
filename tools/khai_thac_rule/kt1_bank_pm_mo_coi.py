# -*- coding: utf-8 -*-
"""KT1 — khai thác RULE cho dòng bank/PM MỒ CÔI bằng SA chỉ-đọc (`WO-443` §5 · `BG-444`).

⭐ Đây là phép ĐO, ⛔ dựng agent: ra báo cáo rule ỨNG VIÊN (chỉ số đếm) — chủ duyệt từng rule sau.

    python tools/khai_thac_rule/kt1_bank_pm_mo_coi.py doc            # SA ⇒ bản thô /tmp/kt1 (chmod 600, ⛔ commit)
    python tools/khai_thac_rule/kt1_bank_pm_mo_coi.py chay           # bản thô ⇒ báo cáo (in stdout)
    python tools/khai_thac_rule/kt1_bank_pm_mo_coi.py chay --ghi     # …và ghi KT1_*.md + ung_vien_kt1.json
    python tools/khai_thac_rule/kt1_bank_pm_mo_coi.py --kiem         # chạy lại ⇒ so với báo cáo đã commit (khác ⇒ mã thoát 1)

⛔⛔ Riêng tư (WO-443 §1): bản thô CHỈ ở `/tmp/kt1`. Báo cáo chỉ mang tên cột · tên tab · chữ công thức · số đếm · mã cấu hình ·
   từ hạt giống · giá trị BĂM. ⛔ giá trị ô tiền · Σ tiền · Số CT · nguyên văn Diễn giải · số TK · tên người · email.
⛔ Không import lẫn giữa ba phiên KT1/KT2/KT3 — hàm băm chép theo §2 của WO (cổng chéo: `bam("FLS-KIEM-BAM")`).
"""
from __future__ import annotations

import base64
import datetime
import hashlib
import hmac
import itertools
import json
import math
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Sequence

GOC = Path(__file__).resolve().parents[2]

# ───────────────────────────── §2 · BĂM (chung ba phiên — phải ra CÙNG giá trị) ─────────────────────────────
TIEN_TO_KHOA = b"FLS-KT-v1|"


def tao_khoa(private_key_id: str) -> bytes:
    """`khoa = sha256(b"FLS-KT-v1|" + private_key_id)`. ⛔ in khoá / private_key_id."""
    return hashlib.sha256(TIEN_TO_KHOA + private_key_id.encode()).digest()


def chuan(x: Any) -> str:
    """`chuan(x) = NFC(str(x)).strip().upper()` — WO-443 §2."""
    return unicodedata.normalize("NFC", str(x)).strip().upper()


def bam(x: Any, khoa: bytes) -> str:
    """`bam(x) = "h:" + HMAC-SHA256(khoa, chuan(x))[:10 hex]`."""
    return "h:" + hmac.new(khoa, chuan(x).encode("utf-8"), hashlib.sha256).hexdigest()[:10]


MAU_KIEM_BAM = "FLS-KIEM-BAM"

# ───────────────────────────── §3 · TỪ KHOÁ DIỄN GIẢI (QC-2 phương án A) ─────────────────────────────
#: HẠT GIỐNG in RÕ được — thuật ngữ ngân hàng/kế toán + tên nền tảng lớn (WO-443 §3). Chủ duyệt lại từng từ.
HAT_GIONG_THUAT_NGU = (
    "THU PHI DICH VU LAI CHUYEN KHOAN NOP RUT HOAN LUONG BHXH BHYT BHTN THUE TNCN GTGT VAT PIT SWF SWIFT IBFT NAPAS "
    "PAYMENT FEE CHARGE INTEREST TRANSFER REFUND SALARY TAX INVOICE ADVANCE QUY NGOAI TE"
).split() + ["TAM UNG"]
HAT_GIONG_NEN_TANG = (
    "GOOGLE APPLE PAYONEER META FACEBOOK TIKTOK BYTEDANCE UNITY APPLOVIN IRONSOURCE MINTEGRAL AMAZON AWS MICROSOFT AZURE "
    "CLOUDFLARE ADMOB APPSFLYER ADJUST MOLOCO PANGLE"
).split()
DAU_NHAN_RIENG = "h:"          # tiền tố của mọi giá trị BĂM — để phân biệt chữ rõ với băm khi in


def bo_dau(s: str) -> str:
    """NFD · bỏ `Mn` · `Đ→D` · HOA (WO-443 §3)."""
    s = unicodedata.normalize("NFD", str(s).replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").upper()


def tach_token(dien_giai: Any) -> list[str]:
    """Cắt theo `[^A-Z0-9]+` · bỏ token có chữ số · giữ token dài ≥ 2. Thứ tự giữ nguyên (để ghép bigram)."""
    if dien_giai is None:
        return []
    t = re.split(r"[^A-Z0-9]+", bo_dau(dien_giai))
    return [x for x in t if len(x) >= 2 and not any(ch.isdigit() for ch in x)]


def dac_trung_token(dien_giai: Any) -> set[str]:
    """Tập token ∪ bigram liền của MỘT dòng (tập — một dòng đếm một lần). Bigram nối bằng một dấu cách."""
    t = tach_token(dien_giai)
    return set(t) | {a + " " + b for a, b in zip(t, t[1:])}


def hat_giong(them: Iterable[str] = ()) -> frozenset[str]:
    """Hạt giống rõ = thuật ngữ + nền tảng + token tên vendor/network `ix_ven.json` (+ `them`, dùng ở bài thử)."""
    h = {bo_dau(x) for x in HAT_GIONG_THUAT_NGU + HAT_GIONG_NEN_TANG}
    h |= {bo_dau(x) for x in them}
    p = GOC / "tests" / "fixture" / "cau_hinh" / "ix_ven.json"
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        for r in d.get("dong", []):
            for k in ("vendor", "network"):
                v = r.get(k)
                v = v.get("chu") if isinstance(v, dict) else v
                if v:
                    h |= set(tach_token(v))
    return frozenset(h)


def ten_token_in(tok: str, hat: frozenset[str], khoa: bytes) -> str:
    """Token in được: hạt giống ⇒ chữ rõ; bigram ⇒ rõ CHỈ khi cả hai nửa là hạt giống; còn lại ⇒ `h:…`."""
    return tok if all(p in hat for p in tok.split(" ")) else bam(tok, khoa)


# ───────────────────────────── §4 · TÁCH THÁNG (QC-3) ─────────────────────────────
HOC = ("2024-10", "2025-09")
GIU = ("2025-10", "2025-12")
EPOCH = datetime.date(1899, 12, 30)


def thang_cua_serial(serial: Any) -> str | None:
    """Serial ngày Sheets (số) ⇒ `YYYY-MM`; không phải số nguyên dương hợp lệ ⇒ None."""
    if isinstance(serial, bool) or not isinstance(serial, (int, float)) or serial < 1:
        return None
    d = EPOCH + datetime.timedelta(days=int(serial))
    return f"{d.year}-{d.month:02d}"


def tap_cua_thang(thang: str | None) -> str:
    """`HOC` 2024-10…2025-09 · `GIU` 2025-10…2025-12 · `THEM` ≥ 2026-01 (KIỂM THÊM — ⛔ dùng để chọn rule) · `NGOAI` < 2024-10/⛔ ngày."""
    if not thang:
        return "NGOAI"
    if HOC[0] <= thang <= HOC[1]:
        return "HOC"
    if GIU[0] <= thang <= GIU[1]:
        return "GIU"
    if thang >= "2026-01":
        return "THEM"
    return "NGOAI"


# ───────────────────────────── §5.3 · ĐẶC TRƯNG DÒNG ─────────────────────────────
_MAU_TK = re.compile(r"\|\s*([A-Z0-9]+)_")            # R1.3 — `REGEXEXTRACT(Source, "\|\s*([A-Z0-9]+)_")`
_LOI = re.compile(r"^#(N/A|REF!|VALUE!|DIV/0!|NAME\?|NULL!|NUM!|ERROR!)", re.I)


def tk_tu_source(source: Any) -> str | None:
    """Mã TK trong Source theo mẫu R1.3; ⛔ khớp ⇒ None (đếm ở báo cáo)."""
    if source is None:
        return None
    m = _MAU_TK.search(str(source))
    return m.group(1) if m else None


def source_loai(source: Any) -> str:
    """Phần CHỮ của Source sau khi bỏ mã TK: bỏ tiền tố `… | `, bỏ `<TK>_`, bỏ dấu, bỏ chữ số, gộp khoảng trắng/gạch dưới."""
    if source is None:
        return ""
    s = str(source)
    s = s.split("|", 1)[1] if "|" in s else s
    m = re.match(r"\s*[A-Za-z0-9]+_(.*)$", s, re.S)
    rest = m.group(1) if m else s
    rest = re.sub(r"\d+", " ", bo_dau(rest))
    return " ".join(x for x in re.split(r"[^A-Z]+", rest) if x)


def dang_so(tien: Any) -> str:
    """Dạng số tiền: `TRON_TRIEU` (chia hết 10^6) · `TRON_NGHIN` (chia hết 10^3) · `NGUYEN` · `LE` (có phần thập phân)."""
    from decimal import Decimal
    d = Decimal(str(tien))
    if d != d.to_integral_value():
        return "LE"
    i = int(d)
    return "TRON_TRIEU" if i % 1_000_000 == 0 else "TRON_NGHIN" if i % 1000 == 0 else "NGUYEN"


def ngay_trong_thang(serial: Any) -> str | None:
    """`DAU` 1–10 · `GIUA` 11–20 · `CUOI` 21–31; ⛔ phải số ⇒ None."""
    if isinstance(serial, bool) or not isinstance(serial, (int, float)) or serial < 1:
        return None
    d = (EPOCH + datetime.timedelta(days=int(serial))).day
    return "DAU" if d <= 10 else "GIUA" if d <= 20 else "CUOI"


def _so(v: Any) -> float | int | None:
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        return v
    try:
        return float(str(v).replace(",", ""))
    except ValueError:
        return None


def dac_trung_dong(dong: dict, hat: frozenset[str], khoa: bytes) -> frozenset[tuple[str, str]]:
    """Tập mục `(đặc_trưng, giá_trị)` của MỘT dòng giao dịch. `dong`: `source · cur · no · co · ngay · dien_giai`.
    ⛔ số TK ra chữ — `tk` luôn BĂM; `source_loai` BĂM (có thể mang tên đơn vị); token: hạt giống rõ, còn lại BĂM."""
    it: set[tuple[str, str]] = set()
    tk = tk_tu_source(dong.get("source"))
    if tk:
        it.add(("tk", bam(tk, khoa)))
    cur = str(dong.get("cur") or "").strip().upper()
    if cur:
        it.add(("tien_te", cur))
    no, co = _so(dong.get("no")), _so(dong.get("co"))
    if co and not no:
        it.add(("chieu", "CO"))
    elif no and not co:
        it.add(("chieu", "NO"))
    sl = source_loai(dong.get("source"))
    if sl:
        it.add(("source_loai", bam(sl, khoa)))
    tien = co or no
    if tien:
        it.add(("dang_so", dang_so(tien)))
    n = ngay_trong_thang(dong.get("ngay"))
    if n:
        it.add(("ngay_trong_thang", n))
    for t in dac_trung_token(dong.get("dien_giai")):
        it.add(("token", ten_token_in(t, hat, khoa)))
    return frozenset(it)


# ───────────────────────────── mồ côi · nhãn Final · ghép L1 ↔ ITL Ledge ─────────────────────────────
def la_mo_coi(id_pmline: Any) -> bool:
    """Mồ côi ⇔ `ID PMLine` rỗng hoặc ô lỗi (`#N/A …`) — L1 giữ nguyên `#N/A` là CÂU TRẢ LỜI "chưa ghép" (`QĐ-ITL-50`)."""
    if id_pmline is None:
        return True
    s = str(id_pmline).strip()
    return s == "" or bool(_LOI.match(s))


#: R3.5 — mặc định kỹ thuật theo KHỐI (`FPM §6.1–6.2`, `BON_AGENT_RULES` R3.5) + giá trị "Input here" của sổ.
MAC_DINH_KHOI: dict[str, tuple[str, ...]] = {
    "hd": ("OGA | GAC - Other",), "pay_type": ("Thanh toán (Regular)",), "cdt1": ("SHQ2",),
    "svc_start": (), "svc_end": (), "id_payee": ("VD0",), "invoice": ("Nợ hoá đơn",),
}
KHOI = ("hd", "pay_type", "cdt1", "svc_start", "svc_end", "id_payee", "invoice")


def nhan_hop_le(khoi: str, final: Any) -> str | None:
    """Final của khối ⇒ nhãn HỌC được, hoặc None nếu: rỗng · ô lỗi · `Input here` · = mặc định R3.5 CỦA KHỐI ĐÓ."""
    if final is None:
        return None
    s = final if isinstance(final, str) else (str(int(final)) if isinstance(final, float) and final == int(final) else str(final))
    s = s.strip()
    if not s or _LOI.match(s) or s.lower() == "input here":
        return None
    # CDT1 trong sổ ghi `<mã> | <tên>` (vd mã mặc định `SHQ2` đi kèm tên đơn vị) ⇒ so mã mặc định với PHẦN MÃ (trước `|`)
    ma = s.split("|", 1)[0].strip() if khoi == "cdt1" else s
    return None if ma in MAC_DINH_KHOI[khoi] else s


def ghep_theo_khoa(khoa_l1: Sequence[str], khoa_itl: Sequence[str]) -> tuple[list[tuple[int, int]], list[int], list[int]]:
    """Ghép hai danh sách khoá theo `khoá + thứ tự xuất hiện` (seq trùng — `_bo_ba_hd1.khoa_ghep`).
    Trả `(cặp (i_l1, i_itl), l1 thừa, itl thừa)`."""
    ds: dict[str, list[int]] = defaultdict(list)
    for j, k in enumerate(khoa_itl):
        ds[k].append(j)
    dem: Counter = Counter()
    cap, l1_thua = [], []
    for i, k in enumerate(khoa_l1):
        n = dem[k]
        dem[k] += 1
        if n < len(ds.get(k, ())):
            cap.append((i, ds[k][n]))
        else:
            l1_thua.append(i)
    dung = {j for _, j in cap}
    return cap, l1_thua, [j for j in range(len(khoa_itl)) if j not in dung]


# ───────────────────────────── QC-1 · QUY NẠP RULE (§4–§5.5) ─────────────────────────────
NGUONG_HO_TRO = 5          # GIẢ ĐỊNH orchestrator (WO-443 §4) — ⛔ chủ chốt
THU_TU_DAC_TRUNG = ("tk", "tien_te", "chieu", "source_loai", "dang_so", "ngay_trong_thang", "token")
TAP_DO = ("HOC", "GIU", "THEM")


def ket_qua_ung_vien(ho_tro_hoc: int, khop_hoc: int, ho_tro_giu: int, khop_giu: int, nguong: int = NGUONG_HO_TRO) -> str:
    """QC-1 (WO-443 §4): `DU_DIEU_KIEN` ⇔ `khop_hoc = ho_tro_hoc ≥ nguong` ∧ `ho_tro_giu ≥ 1` ∧ `khop_giu = ho_tro_giu`.
    `ho_tro_giu = 0` ⇒ `CHUA_KIEM_DUOC` (Đ3 — ⛔ coi là đạt). Còn lại ⇒ `TRUOT`."""
    if ho_tro_hoc < nguong or khop_hoc != ho_tro_hoc:
        return "TRUOT"
    if ho_tro_giu == 0:
        return "CHUA_KIEM_DUOC"
    return "DU_DIEU_KIEN" if khop_giu == ho_tro_giu else "TRUOT"


def _hang(dt: str) -> int:
    return THU_TU_DAC_TRUNG.index(dt) if dt in THU_TU_DAC_TRUNG else len(THU_TU_DAC_TRUNG)


def _khoa_muc(m: tuple[str, str]) -> tuple[int, str, str]:
    return (_hang(m[0]), m[0], m[1])


def _do_rule(dk: Sequence[tuple[str, str]], nhan: str, rows: Sequence[dict], khoi: str, nguong: int) -> dict:
    """Đo MỘT rule trên cả ba tập (chỉ dòng có nhãn HỌC được — `nhan_hop_le`)."""
    cd = frozenset(dk)
    ra: dict[str, Any] = {"dieu_kien": [list(x) for x in dk], "nhan": nhan}
    for tap, ten in (("HOC", "hoc"), ("GIU", "giu"), ("THEM", "them")):
        ht = kh = tc = 0
        for r in rows:
            if r["tap"] != tap or not cd <= r["items"]:
                continue
            tc += 1                                          # mọi dòng khớp điều kiện — kể cả Final mặc định/rỗng/lỗi
            if r["nhan"].get(khoi) is None:
                continue
            ht += 1
            kh += r["nhan"][khoi] == nhan
        ra[f"ho_tro_{ten}"], ra[f"khop_{ten}"] = ht, kh
        if tap != "HOC":
            ra[f"ho_tro_{ten}_tat_ca"] = tc
    ra["ket"] = ket_qua_ung_vien(ra["ho_tro_hoc"], ra["khop_hoc"], ra["ho_tro_giu"], ra["khop_giu"], nguong)
    return ra


def quy_nap(rows: Sequence[dict], khoi: str, nguong: int = NGUONG_HO_TRO, do_sau: int = 3, toi_da: int | None = None) -> list[dict]:
    """Quy nạp rule `ĐIỀU KIỆN ⇒ NHÃN` cho MỘT khối. `rows`: `{tap, items: frozenset[(đặc_trưng, giá_trị)], nhan: {khối: nhãn|None}}`.

    Tìm theo mức (apriori): rule MỘT đặc trưng ⇒ hai ⇒ ba (`do_sau`), điều kiện là hội của các đặc trưng KHÁC TÊN nhau.
    Chỉ giữ rule 100% THUẦN ở tập HỌC với hỗ trợ ≥ `nguong`, tối giản (⛔ có tập con thuần). Chọn THAM LAM theo số dòng HỌC
    chưa phủ (hoà ⇒ ít đặc trưng hơn, rồi thứ tự chữ) cho tới khi rule tốt nhất thêm < `nguong` dòng mới.
    Tập GIỮ/THÊM ⛔ vào việc chọn — chỉ ĐO (`_do_rule`)."""
    import heapq
    hoc = [r for r in rows if r["tap"] == "HOC" and r["nhan"].get(khoi) is not None]
    if len(hoc) < nguong:
        return []
    nhan_hoc = [r["nhan"][khoi] for r in hoc]
    bit_nhan: dict[str, int] = defaultdict(int)
    bit_muc: dict[tuple[str, str], int] = defaultdict(int)
    for i, r in enumerate(hoc):
        bit_nhan[nhan_hoc[i]] |= 1 << i
        for m in r["items"]:
            bit_muc[m] |= 1 << i
    muc = sorted((m for m, b in bit_muc.items() if b.bit_count() >= nguong), key=_khoa_muc)

    def thuan(b: int) -> str | None:
        i = (b & -b).bit_length() - 1
        return nhan_hoc[i] if b & ~bit_nhan[nhan_hoc[i]] == 0 else None

    thuan_ds: dict[tuple, tuple[str, int]] = {}
    tien: list[tuple[tuple, int]] = []
    for m in muc:
        b = bit_muc[m]
        lab = thuan(b)
        if lab is not None:
            thuan_ds[(m,)] = (lab, b)
        else:
            tien.append(((m,), b))
    for _ in range(max(0, do_sau - 1)):
        moi: list[tuple[tuple, int]] = []
        for dk, b in tien:
            ten_da_dung = {x[0] for x in dk}
            hang_cuoi = _hang(dk[-1][0])
            for m in muc:
                if _hang(m[0]) <= hang_cuoi or m[0] in ten_da_dung:
                    continue
                nb = b & bit_muc[m]
                if nb.bit_count() < nguong:
                    continue
                lab = thuan(nb)
                if lab is not None:
                    thuan_ds[dk + (m,)] = (lab, nb)
                else:
                    moi.append((dk + (m,), nb))
        tien = moi
        if not tien:
            break
    # tối giản: bỏ rule có tập con thuần
    ung = {}
    for dk, (lab, b) in thuan_ds.items():
        if len(dk) > 1 and any(sub in thuan_ds for k in range(1, len(dk)) for sub in itertools.combinations(dk, k)):
            continue
        ung[dk] = (lab, b)
    # phủ tham lam (lazy)
    chua = (1 << len(hoc)) - 1
    heap = [(-b.bit_count(), len(dk), tuple(map(_khoa_muc, dk)), dk) for dk, (_, b) in ung.items()]
    heapq.heapify(heap)
    chon: list[tuple] = []
    while heap:
        _, nd, kk, dk = heapq.heappop(heap)
        gain = (ung[dk][1] & chua).bit_count()
        if gain < nguong:
            continue
        if heap and gain < -heap[0][0]:
            heapq.heappush(heap, (-gain, nd, kk, dk))
            continue
        chon.append(dk)
        chua &= ~ung[dk][1]
        if toi_da and len(chon) >= toi_da:
            break
    return [_do_rule(dk, ung[dk][0], rows, khoi, nguong) for dk in chon]


def do_phu(rules: Sequence[dict], rows_giu: Sequence[dict], khoi: str) -> dict[str, int]:
    """Độ phủ của rule `DU_DIEU_KIEN` trên các dòng của MỘT tập (khớp đầu tiên theo thứ tự chọn): `so_dong` (dòng có nhãn học được) ·
    `phu` (≥ 1 rule khớp) · `dung` (rule khớp đầu cho đúng nhãn) · `con_lai` (cho người)."""
    bat = [(frozenset(map(tuple, r["dieu_kien"])), r["nhan"]) for r in rules if r["ket"] == "DU_DIEU_KIEN"]
    n = phu = dung = 0
    for r in rows_giu:
        if r["nhan"].get(khoi) is None:
            continue
        n += 1
        for cd, lab in bat:
            if cd <= r["items"]:
                phu += 1
                dung += lab == r["nhan"][khoi]
                break
    return {"so_dong": n, "phu": phu, "dung": dung, "con_lai": n - phu}


# ───────────────────────────── §5.6 · GHÉP TIỀN RA ↔ PM ─────────────────────────────
def ghep_tien_ra(bank: Sequence[dict], pm: Sequence[dict], dung_sai: int | float) -> dict[str, dict[str, int]]:
    """Dòng bank tiền RA mồ côi ↔ dòng PM CÙNG tiền tệ, số tiền BẰNG, `|ngày bank − ngày PM| ≤ dung_sai`: đếm 0 / 1 / ≥2 ứng viên;
    với đúng 1 ứng viên — `hd` · `cdt1` của PM có bằng Final AS-IS không. Theo `tap` HOC/GIU/THEM (tập NGOAI bỏ).
    `bank`: `{cur, tien, ngay, final_hd, final_cdt1, tap}`; `pm`: `{cur, tien, ngay, hd, cdt1}`."""
    import bisect
    idx: dict[tuple, list[tuple]] = defaultdict(list)
    for p in pm:
        if p.get("ngay") is None or p.get("tien") is None:
            continue
        idx[(str(p["cur"]).strip().upper(), round(float(p["tien"]), 2))].append((math.floor(float(p["ngay"])), p.get("hd"), p.get("cdt1")))
    ngay_idx = {}
    for k, v in idx.items():
        v.sort(key=lambda x: x[0])
        ngay_idx[k] = [x[0] for x in v]
    ra = {t: {"so_dong": 0, "0": 0, "1": 0, "nhieu": 0, "co_nhan_hd": 0, "khop_hd": 0, "co_nhan_cdt1": 0, "khop_cdt1": 0,
              "khop_ca_hai": 0} for t in TAP_DO}
    for b in bank:
        if b["tap"] not in ra:
            continue
        o = ra[b["tap"]]
        o["so_dong"] += 1
        k = (str(b["cur"]).strip().upper(), round(float(b["tien"]), 2))
        ds = ngay_idx.get(k)
        if not ds:
            o["0"] += 1
            continue
        ng = math.floor(float(b["ngay"]))              # so theo NGÀY — Timestamp PM mang phần giờ (đo: dung sai 0 ⇒ 0 ứng viên nếu so cả giờ)
        lo = bisect.bisect_left(ds, ng - dung_sai)
        hi = bisect.bisect_right(ds, ng + dung_sai)
        n = hi - lo
        if n == 0:
            o["0"] += 1
        elif n >= 2:
            o["nhieu"] += 1
        else:
            o["1"] += 1
            _, hd, cdt1 = idx[k][lo]
            kh = kc = False
            if b.get("final_hd") is not None:
                o["co_nhan_hd"] += 1
                kh = hd == b["final_hd"]
                o["khop_hd"] += kh
            if b.get("final_cdt1") is not None:
                o["co_nhan_cdt1"] += 1
                kc = cdt1 == b["final_cdt1"]
                o["khop_cdt1"] += kc
            o["khop_ca_hai"] += kh and kc
    return ra



# ───────────────────────────── DỰNG DỮ LIỆU (bản thô ⇒ bảng dòng) ─────────────────────────────
#: vị trí 0-based trong lưới `R:AT` của `ITL Ledge` — khối j: Classifying `1+4j` · Manual `2+4j` · MID `3+4j` · Final `4+4j`
#: (= `tools/khuon_dong_bang/itl_ledge_adjustment.py:_VT`; ô Manual của khối = `1 + 4j + 1`, WO-443 §4).
def vt_final(j: int) -> int:
    return 4 + 4 * j


def vt_manual(j: int) -> int:
    return 2 + 4 * j


ANH_ITL = "tests/fixture/itl_ledge_adjustment_song_20261123.json"      # ảnh đã COMMIT 23/11 (12.722 dòng) — nguồn nhãn dự phòng
_RE_MA_PM = re.compile(r"PM\s?(\d{5})(?:\s?-\s?(\d{1,3}))?", re.I)


def _khoa_ghep():
    sys.path.insert(0, str(GOC))
    from tools.khuon_dong_bang._bo_ba_hd1 import khoa_ghep         # DÙNG LẠI (WO-443 §5) — ⛔ viết lại
    return khoa_ghep


def serial_hop_le(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 1


def l1_dong(l1: dict) -> list[dict]:
    """L1 thô ⇒ dòng giao dịch (hàng có `Ngày chứng từ` là số). Giữ `khoa` (băm 16 hex qua `_bo_ba_hd1.khoa_ghep`) — ⛔ giữ Số CT."""
    kg = _khoa_ghep()
    from fls.adapters.pm_join import canon_ref
    ra = []
    for i, h in enumerate(l1["values"]):
        h = list(h) + [None] * (38 - len(h))
        if not serial_hop_le(h[0]):
            continue
        no, co = _so(h[4]), _so(h[5])
        ra.append({"hang_sheet": l1["dau"] + i, "ngay": h[0], "thang": thang_cua_serial(h[0]), "cur": str(h[3] or "").strip().upper(),
                   "no": no, "co": co, "source": h[6], "dien_giai": h[2], "id_pmline": h[13], "id_pmslip": h[12],
                   "hd_pm": h[18], "cdt1_pm": h[19], "khoa": kg(h[:7]), "so_ct_canon": canon_ref(h[1]),
                   "chieu": "CO" if co and not no else "NO" if no and not co else "KHAC", "mo_coi": la_mo_coi(h[13])})
    return ra


def itl_tu_song(itl: dict) -> list[dict]:
    """`itl.json` (đọc sống) ⇒ dòng sổ: `khoa` · `final{khối}` · `manual{khối}` · `ky`."""
    kg = _khoa_ghep()
    ra = []
    for ab, dg, r in zip(itl["AB"], itl["DG"], itl["RAT"]):
        a = ab[0] if ab else None
        if not serial_hop_le(a):
            continue
        h7 = (list(ab) + [None] * 2)[:2] + [None] + (list(dg) + [None] * 4)[:4]
        r = list(r) + [None] * 46
        ra.append({"khoa": kg(h7), "ky": thang_cua_serial(a),
                   "final": {k: r[vt_final(j)] for j, k in enumerate(KHOI)}, "manual": {k: r[vt_manual(j)] for j, k in enumerate(KHOI)}})
    return ra


def itl_tu_anh(duong: Path) -> list[dict]:
    """Ảnh đã commit (23/11) ⇒ dòng sổ cùng dạng; `manual = None` (ảnh ⛔ có Manual input)."""
    d = json.loads(duong.read_text(encoding="utf-8"))
    u = lambda v: v.get("chu") if isinstance(v, dict) else v          # noqa: E731
    ra = []
    for r in d["dong"]:
        fin = {}
        for k in KHOI:
            v = u(r[f"{k}_final"])
            if k in ("svc_start", "svc_end") and v is not None:
                try:
                    v = float(v)
                except ValueError:
                    pass
            fin[k] = v
        ra.append({"khoa": u(r["khoa_ghep"]), "ky": u(r["ky"]), "final": fin, "manual": None})
    return ra


def nhan_svc(final: Any, ngay_bank: Any) -> str | None:
    """Khối ngày dịch vụ ⇒ nhãn TƯƠNG ĐỐI (⛔ ngày tuyệt đối của giao dịch): `T<±n tháng so với tháng bank>:<D1|GK|CK>`."""
    if not serial_hop_le(final) or not serial_hop_le(ngay_bank):
        return None
    d = EPOCH + datetime.timedelta(days=int(final))
    b = EPOCH + datetime.timedelta(days=int(ngay_bank))
    off = (d.year - b.year) * 12 + d.month - b.month
    pos = "D1" if d.day == 1 else "CK" if (d + datetime.timedelta(days=1)).month != d.month else "GK"
    return f"T{off:+d}:{pos}"


def nhan_cua_dong(final: dict, ngay_bank: Any) -> dict[str, str | None]:
    ra = {}
    for k in KHOI:
        ra[k] = nhan_svc(final.get(k), ngay_bank) if k in ("svc_start", "svc_end") else nhan_hop_le(k, final.get(k))
    return ra


def ghep_l1_itl(dong: list[dict], itl: list[dict]) -> dict[str, int]:
    """Gắn `itl` (nhãn Final) vào `dong` theo `khoa + thứ tự`; trả số đếm nối được/thừa."""
    cap, l1_thua, itl_thua = ghep_theo_khoa([d["khoa"] for d in dong], [x["khoa"] for x in itl])
    for d in dong:
        d["itl"] = None
    for i, j in cap:
        dong[i]["itl"] = itl[j]
    return {"l1": len(dong), "itl": len(itl), "noi_duoc": len(cap), "l1_thua": len(l1_thua), "itl_thua": len(itl_thua)}


def pm_dong(pm: dict) -> list[dict]:
    """PM thô (đã bỏ `Email Address` lúc đọc) ⇒ dòng lệnh: tra cột theo TÊN."""
    sys.path.insert(0, str(GOC))
    from fls.adapters.pm_join import canon_ref
    td = [" ".join(str(x or "").split()) for x in pm["tieu_de"]]
    ix = {t: i for i, t in enumerate(td) if t}
    can = ["Timestamp", "Đơn vị tiền tệ (Currency)", "Tổng số tiền thanh toán (Transaction Amount)", "ID PMSlip", "ID PMLine",
           "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Reference number"]
    thieu = [c for c in can if c not in ix]
    if thieu:
        raise SystemExit(f"⛔ PM_Unpivot đổi tiêu đề, thiếu {thieu}")
    g = lambda h, t: (h[ix[t]] if ix[t] < len(h) else None)             # noqa: E731
    ra = []
    for h in pm["values"]:
        line = g(h, "ID PMLine")
        if line in (None, ""):
            continue
        ref = g(h, "Reference number")
        ra.append({"ngay": g(h, "Timestamp"), "cur": str(g(h, "Đơn vị tiền tệ (Currency)") or "").strip().upper(),
                   "tien": _so(g(h, "Tổng số tiền thanh toán (Transaction Amount)")), "slip": str(g(h, "ID PMSlip") or "").strip().upper(),
                   "line": str(line).strip().upper(), "hd": nhan_hop_le("hd", g(h, "Budget Code (HDCode)")),
                   "cdt1": nhan_hop_le("cdt1", g(h, "Chủ dự toán (CDT1)")), "ref": canon_ref(ref)})
    return ra


def ma_pm_trong_dien_giai(dien_giai: Any) -> list[str]:
    """Mã PM trong Diễn giải: `PM00147` (đầu phiếu) hoặc `PM00147-1` (dòng lệnh); thứ tự xuất hiện, bỏ trùng."""
    if dien_giai is None:
        return []
    ra: list[str] = []
    for m in _RE_MA_PM.finditer(str(dien_giai)):
        c = "PM" + m.group(1) + (("-" + str(int(m.group(2)))) if m.group(2) else "")
        if c not in ra:
            ra.append(c)
    return ra


def phan_nhom_r31(ma: Sequence[str], mo_coi: bool, id_pmline: Any, id_pmslip: Any, tra: dict[str, list[dict]]) -> str | None:
    """R3.1 (US-KT-037): `A` mã hợp lệ + PM chưa có Ref (mồ côi) · `B` mã hợp lệ + PM đã có Ref (mồ côi) · `C` mã ⛔ tồn tại (mồ côi) ·
    `D` ĐÃ ghép mà diễn giải ghi mã KHÁC. `tra`: mã ⇒ các dòng PM. Không có mã PM ⇒ None."""
    if not ma:
        return None
    if not mo_coi:
        day = {str(id_pmline or "").strip().upper(), str(id_pmslip or "").strip().upper()}
        return "D" if not (set(ma) & day) else None
    hop_le = [c for c in ma if c in tra]
    if not hop_le:
        return "C"
    return "A" if any(all(x["ref"] is None for x in tra[c]) for c in hop_le) else "B"


def chi_muc_pm(pm: Sequence[dict]) -> dict[str, list[dict]]:
    """mã ⇒ dòng PM: `PM00147` ⇒ mọi dòng của phiếu; `PM00147-1` ⇒ đúng dòng đó."""
    tra: dict[str, list[dict]] = defaultdict(list)
    for x in pm:
        tra[x["line"]].append(x)
        if x["slip"]:
            tra[x["slip"]].append(x)
    return tra


# ───────────────────────────── ĐỌC SA (chỉ-đọc) ⇒ bản thô /tmp ─────────────────────────────
RAW_ID = "1md85t5too5drScNYlqsLALqFkWjwYZm7tE8H1p91_4E"      # = fls.oracle.nguon.BAN_SAO_RAW
ADJ_ID = "1r4WemIbazqYQLtin6FbUn3VghIi3WiskjhAtMGk1yXA"      # = fls.oracle.nguon.SO_GOC_ADJUSTED
THO_MAC_DINH = "/tmp/kt1"
LAT = 2500


def _cot(n: int) -> str:
    s = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


class DocSA:
    """Một phiên đọc `values.get`. ⛔ ghi sheet. Token qua `tools.staging.cred_sheets` (khoá ở biến môi trường)."""

    def __init__(self) -> None:
        sys.path.insert(0, str(GOC))
        from tools.staging.cred_sheets import api_goc, lay_token
        import requests
        self._rq = requests
        self._goc = api_goc()
        self._h = {"Authorization": "Bearer " + lay_token()}

    #: sổ ADJUSTED có lúc `values.get` treo (đo 02/12 05:40Z: `Index!A1:B3` ReadTimeout; orchestrator: `'ITL Ledge'!A10:A200` đọc được trong ~42s ⇒ đọc KHỐI HẸP, hạn 300s) ⇒ hạn ngắn + ít lần cho nó
    HAN = {"1r4WemIbazqYQLtin6FbUn3VghIi3WiskjhAtMGk1yXA": (300, 4)}

    def _get(self, sid: str, rng: str, **p: str) -> list[list]:
        import time
        import urllib.parse
        u = f"{self._goc}{sid}/values/{urllib.parse.quote(rng)}"
        han, lan = self.HAN.get(sid, (300, 5))
        for i in range(1, lan + 1):
            try:
                r = self._rq.get(u, headers=self._h, params=p, timeout=han)
                if r.status_code == 200:
                    return r.json().get("values", [])
                print(f"  {rng[:50]:50s} lần {i} HTTP {r.status_code}", file=sys.stderr)
            except Exception as e:                                   # noqa: BLE001 — mạng chập
                print(f"  {rng[:50]:50s} lần {i} {type(e).__name__}", file=sys.stderr)
            time.sleep(4 * i)
        raise SystemExit(f"⛔ đọc {rng} hỏng {lan} lần")

    def so(self, sid: str, tab: str, vung: str) -> list[list]:
        return self._get(sid, f"'{tab}'!{vung}", valueRenderOption="UNFORMATTED_VALUE", dateTimeRenderOption="SERIAL_NUMBER")

    def cong_thuc(self, sid: str, tab: str, vung: str) -> list[list]:
        return self._get(sid, f"'{tab}'!{vung}", valueRenderOption="FORMULA")

    def lat(self, sid: str, tab: str, a: str, b: str, dau: int, n: int, lat: int = LAT) -> list[list]:
        """Đọc `n` hàng từ `dau`, đệm hàng rỗng cuối lát (API cắt hàng cuối rỗng ⇒ lệch số hàng IM LẶNG)."""
        hang: list[list] = []
        lo = dau
        while lo < dau + n:
            hi = min(lo + lat - 1, dau + n - 1)
            v = self.so(sid, tab, f"{a}{lo}:{b}{hi}")
            hang.extend(v + [[] for _ in range(hi - lo + 1 - len(v))])
            lo = hi + 1
        return hang

    def so_hang(self, sid: str, tab: str, cot: str, dau: int, toi: int = 40000) -> int:
        return len(self.so(sid, tab, f"{cot}{dau}:{cot}{toi}"))


def _ghi(tho: Path, ten: str, d: Any) -> None:
    fd = os.open(tho / ten, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    print(f"  [bản thô] {ten}", file=sys.stderr)


def quet_cong_thuc(s: DocSA, sid: str) -> dict[str, dict[str, int]]:
    """R2.9 — quét CHỮ CÔNG THỨC mọi tab của sổ: số ô công thức · số ô nhắc `PC11`. ⛔ lưu chữ công thức (chỉ đếm)."""
    meta = s._rq.get(f"{s._goc}{sid}", headers=s._h, params={"fields": "sheets.properties(title,gridProperties)"}, timeout=120).json()
    ra: dict[str, dict[str, int]] = {}
    for sh in meta["sheets"]:
        t, g = sh["properties"]["title"], sh["properties"]["gridProperties"]
        nr, nc = g["rowCount"], g["columnCount"]
        ct = pc = 0
        lo = 1
        while lo <= nr:
            hi = min(lo + 4999, nr)
            for h in s.cong_thuc(sid, t, f"A{lo}:{_cot(nc - 1)}{hi}"):
                for c in h:
                    if isinstance(c, str) and c.startswith("="):
                        ct += 1
                        pc += "PC11" in c.upper()
            lo = hi + 1
        ra[t] = {"hang": nr, "cot": nc, "o_cong_thuc": ct, "o_nhac_pc11": pc}
    return ra


def doc_nguon(tho: Path, phan: Sequence[str] = ("raw", "adj")) -> None:
    """Đọc: L1 `A5:AL` · `ITL Ledge` `A:B` `D:G` `R:AT` (⛔ `C`) · PM_Unpivot (⛔ cột `Email Address` — đọc theo dải bỏ cột B) ·
    công thức hàng 5 của L1 · quét công thức 16 tab · tiêu đề các tab. Bản thô CHỈ ở `tho` (700/600).
    `phan`: `raw` (sổ RAW) · `adj` (sổ ADJUSTED — có lúc treo, xem `DocSA.HAN`)."""
    tho.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(tho, 0o700)
    s = DocSA()
    if "raw" in phan:
        n_l1 = s.so_hang(RAW_ID, "Transaction Mapping L1", "A", 5)
        _ghi(tho, "l1.json", {"dau": 5, "tieu_de": s.so(RAW_ID, "Transaction Mapping L1", "A3:AL3")[0],
                              "values": s.lat(RAW_ID, "Transaction Mapping L1", "A", "AL", 5, n_l1)})
        _ghi(tho, "l1_cong_thuc.json", {"hang5": s.cong_thuc(RAW_ID, "Transaction Mapping L1", "A5:AL5")[0]})
        # PM: header hàng 2 (bỏ cột B = Email Address), dữ liệu từ hàng 3 — hai dải A + C:AC
        td = s.so(RAW_ID, "[Importrange]PM_Unpivot", "A2:AC2")[0]
        assert td[1] == "Email Address", "cột B không còn là Email Address — ⛔ đọc"
        n_pm = s.so_hang(RAW_ID, "[Importrange]PM_Unpivot", "A", 3)
        a = s.lat(RAW_ID, "[Importrange]PM_Unpivot", "A", "A", 3, n_pm)
        c = s.lat(RAW_ID, "[Importrange]PM_Unpivot", "C", "AC", 3, n_pm)
        _ghi(tho, "pm.json", {"dau": 3, "tieu_de": [td[0]] + td[2:], "values": [(x[:1] or [None]) + y for x, y in zip(a, c)]})
        meta: dict[str, Any] = {}
        for tab in ("Check list mapping", "[Importrange]PC11_Entry Data"):
            meta[tab] = {"tieu_de": s.so(RAW_ID, tab, "A1:Z1"), "so_hang": s.so_hang(RAW_ID, tab, "A", 1, 5000)}
        meta["quet_cong_thuc"] = quet_cong_thuc(s, RAW_ID)
        meta["doc_luc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")
        _ghi(tho, "meta.json", meta)
        sa = base64.b64decode(os.environ["FLS_GSHEETS_SA_JSON_B64"]).decode()
        _ghi(tho, "khoa_id.json", {"private_key_id": json.loads(sa)["private_key_id"]})   # ⛔ in / commit — chỉ để băm
    if "adj" in phan:
        # số hàng lấy từ metadata lưới (nhanh) — ⛔ `so_hang` đọc cả cột A (nặng, treo)
        g = s._rq.get(f"{s._goc}{ADJ_ID}", headers=s._h, params={"fields": "sheets.properties(title,gridProperties)"}, timeout=120).json()
        n_so = next(x["properties"]["gridProperties"]["rowCount"] for x in g["sheets"] if x["properties"]["title"] == "ITL Ledge") - 9
        tai = {"dau": 10, "tieu_de": s.so(ADJ_ID, "ITL Ledge", "A7:AT8")}
        for ten, a, b in (("AB", "A", "B"), ("DG", "D", "G"), ("RAT", "R", "AT")):
            tai[ten] = s.lat(ADJ_ID, "ITL Ledge", a, b, 10, n_so, 2000)
        tai["doc_luc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")
        _ghi(tho, "itl.json", tai)
