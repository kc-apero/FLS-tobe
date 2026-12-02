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
    """Khối ngày dịch vụ ⇒ nhãn TƯƠNG ĐỐI (⛔ ngày/kỳ tuyệt đối của giao dịch).

    ⛔ Lỗi đã xảy ra (orchestrator soát BG-444 @ 614ca9c): Final của `svc_start`/`svc_end` là KỲ `YYYYMM` (số 6 chữ số — đo ảnh 23/11:
    12.709/12.720 ô `svc_start` có đúng 6 chữ số), ⛔ phải serial ngày; đọc `202503` như serial ngày ⇒ nhãn lệch ~5.145 tháng.
    · `YYYYMM` (năm 2000–2100, tháng 1–12) ⇒ `K<±n>` = lệch tháng so với tháng bank.
    · serial ngày Sheets (30.000–70.000) ⇒ `T<±n>:<D1|GK|CK>` (lệch tháng + đầu/giữa/cuối tháng).
    · còn lại (chữ, `Input here`, lỗi, số lạ) ⇒ None."""
    if isinstance(final, bool) or not serial_hop_le(ngay_bank):
        return None
    if isinstance(final, str):
        t = final.strip()
        if not re.fullmatch(r"\d+(\.0+)?", t):
            return None
        final = float(t)
    if not isinstance(final, (int, float)) or final != int(final):
        return None
    n = int(final)
    b = EPOCH + datetime.timedelta(days=int(ngay_bank))
    if 200001 <= n <= 210012 and 1 <= n % 100 <= 12:
        return f"K{(n // 100 - b.year) * 12 + n % 100 - b.month:+d}"
    if 30000 <= n <= 70000:
        d = EPOCH + datetime.timedelta(days=n)
        off = (d.year - b.year) * 12 + d.month - b.month
        pos = "D1" if d.day == 1 else "CK" if (d + datetime.timedelta(days=1)).month != d.month else "GK"
        return f"T{off:+d}:{pos}"
    return None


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


# ───────────────────────────── ĐO · BÁO CÁO ─────────────────────────────
GIA_DINH = (
    "Ngưỡng hỗ trợ 5 dòng HỌC (WO-443 §4 — GIẢ ĐỊNH orchestrator).",
    "Tập THÊM (tháng ≥ 2026-01) chỉ ĐO, ⛔ dùng chọn rule (GIẢ ĐỊNH orchestrator).",
    "Điều kiện rule = hội ≤ 3 đặc trưng KHÁC TÊN nhau (⇒ tối đa MỘT token/bigram mỗi rule) — để không nổ tổ hợp.",
    "Phủ tham lam dừng khi rule tốt nhất thêm < 5 dòng HỌC mới.",
    "Mặc định CDT1 `SHQ2` nhận theo PHẦN MÃ của ô (`SHQ2 | <tên>`); các mặc định khác so nguyên ô.",
    "Dòng Final là mặc định R3.5 · rỗng · lỗi · `Input here` ⇒ LOẠI khỏi cả ba tập (không phải nhãn); số loại in ở bảng nền.",
    "Tiền RA = dòng L1 có PS Có > 0 và PS Nợ rỗng/0; tiền VÀO ngược lại.",
    "Khối `svc_start`/`svc_end`: Final là KỲ `YYYYMM` ⇒ nhãn `K<±n>` = lệch tháng so với tháng bank (serial ngày, nếu có, ⇒ `T<±n>:<đầu/giữa/cuối>`) — ⛔ giá trị tuyệt đối.",
    "R3.4: 'ngày TT PM' = cột `Timestamp` của `PM_Unpivot` (PM ⛔ có cột ngày thanh toán riêng ở bố cục hiện tại).",
    "R3.1 nhóm A/B: ‘PM chưa có Ref’ = mọi dòng PM mà mã chỉ tới đều có `Reference number` rỗng sau `canon_ref`; mã đầu phiếu `PMnnnnn` chỉ tới mọi dòng của phiếu.",
)


def an_toan_in(x: Any, khoa: bytes) -> str:
    """⛔ in thẳng chuỗi mang ≥ 6 chữ số liền hay `@` — thay bằng băm."""
    s = str(x)
    return bam(s, khoa) if ("@" in s or re.search(r"\d{6,}", s)) else s


def nhan_in(khoi: str, nhan: str, cho_phep: dict[str, frozenset[str]], khoa: bytes) -> str:
    """Nhãn ra chữ RÕ chỉ khi (a) khối ngày (đã là dạng tương đối) hoặc (b) giá trị đã có trong ảnh ĐÃ COMMIT; còn lại BĂM."""
    if khoi in ("svc_start", "svc_end"):
        return nhan
    if khoi != "invoice" and nhan in cho_phep.get(khoi, frozenset()):
        return an_toan_in(nhan, khoa)
    return bam(nhan, khoa)


def tap_cho_phep(duong: Path) -> dict[str, frozenset[str]]:
    d = json.loads(duong.read_text(encoding="utf-8"))
    u = lambda v: v.get("chu") if isinstance(v, dict) else v          # noqa: E731
    ra: dict[str, set[str]] = {k: set() for k in KHOI}
    for r in d["dong"]:
        for k in KHOI:
            v = u(r[f"{k}_final"])
            if isinstance(v, str) and v.strip():
                ra[k].add(v.strip())
    return {k: frozenset(v) for k, v in ra.items()}


def dung_hang_hoc(dong: Sequence[dict], hat: frozenset[str], khoa: bytes) -> list[dict]:
    """Dòng MỒ CÔI có nhãn Final (ITL nối được) ⇒ dòng quy nạp `{tap, items, nhan}`."""
    ra = []
    for d in dong:
        tap = tap_cua_thang(d["thang"])
        if not d["mo_coi"] or d.get("itl") is None or tap == "NGOAI":
            continue
        ra.append({"tap": tap, "items": dac_trung_dong(d, hat, khoa), "nhan": nhan_cua_dong(d["itl"]["final"], d["ngay"]),
                   "dong": d})
    return ra


def bang_nen(dong: Sequence[dict], hang_hoc: Sequence[dict]) -> dict[str, Any]:
    """§5.1 — mỗi tháng: L1 · có ID PMLine · mồ côi (Nợ/Có) · mồ côi nối được ITL · mồ côi có ≥ 1 khối Final ≠ mặc định."""
    co_nhan = {id(h["dong"]): any(v is not None for v in h["nhan"].values()) for h in hang_hoc}
    ra: dict[str, dict[str, int]] = defaultdict(lambda: Counter())
    for d in dong:
        r = ra[d["thang"] or "?"]
        r["l1"] += 1
        if not d["mo_coi"]:
            r["co_pmline"] += 1
            continue
        r["mo_coi"] += 1
        r["mo_coi_" + d["chieu"].lower()] += 1
        if d.get("itl") is not None:
            r["mo_coi_noi_itl"] += 1
            r["mo_coi_final_khac_md"] += co_nhan.get(id(d), False)
    return {t: dict(v) for t, v in sorted(ra.items())}


def loai_theo_khoi(hang_hoc: Sequence[dict]) -> dict[str, dict[str, Counter]]:
    """Mỗi khối × tập: số dòng mồ côi nối ITL · số học được · số bị loại (và lý do gộp)."""
    ra: dict[str, dict[str, Counter]] = {k: {t: Counter() for t in TAP_DO} for k in KHOI}
    for h in hang_hoc:
        for k in KHOI:
            c = ra[k][h["tap"]]
            c["noi_itl"] += 1
            c["hoc_duoc" if h["nhan"][k] is not None else "loai"] += 1
    return ra


def do_manual(itl: Sequence[dict]) -> dict[str, Any] | None:
    """Ô Manual input người gõ (chỉ khi đọc sống): số ô có chữ · % bằng mặc định R3.5 của khối."""
    if not itl or itl[0].get("manual") is None:
        return None
    tong = md = 0
    theo: dict[str, list[int]] = {k: [0, 0] for k in KHOI}
    for x in itl:
        for k in KHOI:
            v = x["manual"].get(k)
            if v is None or str(v).strip() == "":
                continue
            tong += 1
            theo[k][0] += 1
            if str(v).strip() in MAC_DINH_KHOI[k]:
                md += 1
                theo[k][1] += 1
    return {"o_co_chu": tong, "bang_mac_dinh": md, "theo_khoi": theo}


def do_r31(dong: Sequence[dict], tra: dict[str, list[dict]]) -> dict[str, Any]:
    """R3.1 — bốn nhóm theo tập; nhóm A: Final HD/CDT1 của dòng có bằng HD/CDT1 của PM (đơn trị) mã chỉ tới không."""
    n: dict[str, Counter] = {g: Counter() for g in "ABCD"}
    kh = {t: Counter() for t in TAP_DO}
    for d in dong:
        tap = tap_cua_thang(d["thang"])
        if tap == "NGOAI":
            continue
        g = phan_nhom_r31(ma_pm_trong_dien_giai(d["dien_giai"]), d["mo_coi"], d["id_pmline"], d["id_pmslip"], tra)
        if g is None:
            continue
        n[g][tap] += 1
        if g != "A":
            continue
        ma = ma_pm_trong_dien_giai(d["dien_giai"])
        muc = next(tra[c] for c in ma if c in tra and all(x["ref"] is None for x in tra[c]))
        fin = d["itl"]["final"] if d.get("itl") is not None else None
        kh[tap]["A_tong"] += 1
        if fin is None:
            kh[tap]["khong_noi_itl"] += 1
            continue
        for ten, khoi, key in (("hd", "hd", "hd"), ("cdt1", "cdt1", "cdt1")):
            gt = {x[key] for x in muc}
            nhan = nhan_hop_le(khoi, fin.get(khoi))
            if len(gt) != 1 or None in gt:
                kh[tap][f"{ten}_pm_khong_don_tri"] += 1
            elif nhan is None:
                kh[tap][f"{ten}_final_khong_hoc_duoc"] += 1
            else:
                kh[tap][f"{ten}_co_so_sanh"] += 1
                kh[tap][f"{ten}_khop"] += nhan == next(iter(gt))
    return {"nhom": {g: {t: n[g][t] for t in TAP_DO} for g in "ABCD"}, "nhom_a_khop": {t: dict(kh[t]) for t in TAP_DO}}


#: R3.2 — 5 loại KHÔNG đi qua lệnh (UC-KT-04) ⇒ từ khoá hạt giống + chiều tiền để thử tách. Nhãn loại ⛔ có trong sổ ⇒ chỉ đo
#: độ THUẦN của Final (hd · pay_type) trong nhóm dòng mồ côi khớp mẫu.
MAU_R32: dict[str, dict[str, Any]] = {
    "thu_tien": {"token": ("THU",), "chieu": "NO"},
    "phi_bank": {"token": ("PHI", "FEE", "CHARGE"), "chieu": "CO"},
    "lai": {"token": ("LAI", "INTEREST"), "chieu": "NO"},
    "dieu_chuyen_noi_bo": {"token": ("CHUYEN KHOAN", "TRANSFER", "NGOAI TE"), "chieu": None},
    "doanh_thu_nen_tang": {"token": tuple(HAT_GIONG_NEN_TANG), "chieu": "NO"},
}


def do_r32(hang_hoc: Sequence[dict]) -> dict[str, Any]:
    ra: dict[str, Any] = {}
    for ten, mau in MAU_R32.items():
        tk = {("token", t) for t in mau["token"]}
        ch = ("chieu", mau["chieu"]) if mau["chieu"] else None
        o: dict[str, Any] = {"n": {t: 0 for t in TAP_DO}}
        dem = {k: {t: Counter() for t in TAP_DO} for k in ("hd", "pay_type")}
        for h in hang_hoc:
            if not (tk & h["items"]) or (ch and ch not in h["items"]):
                continue
            o["n"][h["tap"]] += 1
            for k in dem:
                if h["nhan"][k] is not None:
                    dem[k][h["tap"]][h["nhan"][k]] += 1
        for k in dem:
            o[k] = {t: {"hoc_duoc": sum(dem[k][t].values()), "so_nhan": len(dem[k][t]),
                        "nhan_pho_bien": max(dem[k][t].values(), default=0)} for t in TAP_DO}
        ra[ten] = o
    return ra


def do_r34(dong: Sequence[dict], pm: Sequence[dict]) -> dict[str, Any]:
    """R3.4 — tiền RA mồ côi ↔ PM theo tiền tệ + số tiền + ngày; dung sai 0/3/7; hai tập PM: tất cả · chưa nối bank."""
    so_ct_bank = {d["so_ct_canon"] for d in dong if d["so_ct_canon"]}
    bank = []
    for d in dong:
        tap = tap_cua_thang(d["thang"])
        if not (d["mo_coi"] and d["chieu"] == "CO") or d.get("itl") is None or tap == "NGOAI":
            continue
        nh = nhan_cua_dong(d["itl"]["final"], d["ngay"])
        bank.append({"cur": d["cur"], "tien": d["co"], "ngay": d["ngay"], "final_hd": nh["hd"], "final_cdt1": nh["cdt1"], "tap": tap})
    pm_ok = [x for x in pm if x["tien"] and serial_hop_le(x["ngay"])]
    pm_chua = [x for x in pm_ok if x["ref"] is None or x["ref"] not in so_ct_bank]
    ra: dict[str, Any] = {"so_pm_dung_duoc": len(pm_ok), "so_pm_chua_noi_bank": len(pm_chua)}
    for ten, tap_pm in (("tat_ca_pm", pm_ok), ("pm_chua_noi_bank", pm_chua)):
        ra[ten] = {str(ds): ghep_tien_ra(bank, tap_pm, ds) for ds in (0, 3, 7)}
    return ra


# ───────────────────────────── DỰNG BÁO CÁO ─────────────────────────────
KHOI_TEN = {"hd": "HD (Budget Code)", "pay_type": "Loại GD", "cdt1": "CDT1", "svc_start": "Ngày DV bắt đầu", "svc_end": "Ngày DV kết thúc",
            "id_payee": "ID Payee", "invoice": "Hoá đơn"}
THOAT = lambda x: str(x).replace("|", "\\|")                                        # noqa: E731 — dấu `|` trần vỡ bảng markdown
AP_NEN = "AP: 2.700/9.967 dòng ghép chắc · 53.046 ô người gõ · 42% mặc định (BON_AGENT_RULES §5)"


def _tl(a: int, b: int) -> str:
    return f"{a}/{b}" + (f" ({100 * a / b:.1f}%)" if b else " (mẫu số 0)")


def tho_nap(tho: Path) -> dict[str, Any]:
    d: dict[str, Any] = {}
    for ten in ("l1", "l1_cong_thuc", "pm", "meta", "khoa_id"):
        d[ten] = json.loads((tho / f"{ten}.json").read_text(encoding="utf-8"))
    if (tho / "itl.json").exists():
        d["itl"] = json.loads((tho / "itl.json").read_text(encoding="utf-8"))
    return d


def cong_thuc_l1(hang5: Sequence[Any], tieu_de: Sequence[Any]) -> list[dict]:
    """R2.9 — cột L1 ⇒ tab nguồn: đọc CHỮ công thức hàng 5 (⛔ lưu chữ công thức dài — chỉ tab + cột + khoá)."""
    ra = []
    for j, c in enumerate(hang5):
        c = str(c)
        if not c.startswith("="):
            continue
        tabs = re.findall(r"'([^']+)'!", c)
        cot = re.findall(r"'[^']+'!\$?([A-Z]{1,2}):\$?[A-Z]{1,2}\)?", c)
        mau = re.search(r"\{'[^']+'!\$?[A-Z]+:\$?[A-Z]+,'([^']+)'!\$?([A-Z]+):\$?[A-Z]+\}", c)
        khoa = re.search(r"VLOOKUP\(\$([A-Z]+)\d+:", c)
        ra.append({"cot_l1": _cot(j), "ten": " ".join(str(tieu_de[j] if j < len(tieu_de) else "").split()),
                   "tab": sorted(set(tabs)), "cot_nguon": mau.group(2) if mau else "", "khoa_l1": khoa.group(1) if khoa else "",
                   "pc11": "PC11" in c.upper(), "dang": c.split("(")[0].lstrip("=")})
    return ra


def chay(tho: Path, nguon_itl: str | None = None) -> tuple[str, dict[str, Any]]:
    """⇒ `(markdown, json)` từ bản thô. `nguon_itl`: `song` · `anh` (None ⇒ sống nếu có, ⛔ thì ảnh)."""
    D = tho_nap(tho)
    khoa = tao_khoa(D["khoa_id"]["private_key_id"])
    hat = hat_giong()
    cho_phep = tap_cho_phep(GOC / ANH_ITL)
    dong = l1_dong(D["l1"])
    pm = pm_dong(D["pm"])
    song = nguon_itl == "song" or (nguon_itl is None and "itl" in D)
    itl = itl_tu_song(D["itl"]) if song else itl_tu_anh(GOC / ANH_ITL)
    ket_noi = ghep_l1_itl(dong, itl)
    hang = dung_hang_hoc(dong, hat, khoa)
    nen = bang_nen(dong, hang)
    loai = loai_theo_khoi(hang)
    tra = chi_muc_pm(pm)
    r31 = do_r31(dong, tra)
    r32 = do_r32(hang)
    r34 = do_r34(dong, pm)
    manual = do_manual(itl)
    rules: dict[str, list[dict]] = {k: quy_nap(hang, k) for k in KHOI}
    for k in KHOI:
        for i, r in enumerate(rules[k], 1):
            r["ma"] = f"KT1-{k}-{i:03d}"
    phu = {k: {t: do_phu(rules[k], [h for h in hang if h["tap"] == t], k) for t in ("GIU", "THEM")} for k in KHOI}
    phu_hoc = {k: do_phu(rules[k], [h for h in hang if h["tap"] == "HOC"], k) for k in KHOI}
    cong = cong_thuc_l1(D["l1_cong_thuc"]["hang5"], D["l1"]["tieu_de"])
    kiem_bam = bam(MAU_KIEM_BAM, khoa)
    L: list[str] = []
    w = L.append
    w("# KT1 — bank/PM mồ côi: khai thác rule bằng SA (BG-444 · WO-443 §5)\n")
    w(f"> **Dòng băm chéo** `bam(\"{MAU_KIEM_BAM}\")` = `{kiem_bam}` — ba báo cáo KT1/KT2/KT3 PHẢI cùng giá trị (orchestrator so; khác ⇒ ĐỎ).")
    w("> Đây là phép ĐO — ⛔ bật rule nào, ⛔ sửa `fls/`, ⛔ ghi kho. Chủ duyệt từng rule sau. Mọi số kèm nhãn nó ĐẾM GÌ (Đ4).")
    w("> ⛔ Báo cáo này không mang giá trị ô tiền · Σ tiền · Số CT · nguyên văn Diễn giải · số TK · tên người · email; "
      "token ngoài hạt giống và mọi nhãn ngoài ảnh đã commit ở dạng `h:…` (băm).\n")
    w("## 0 · Nguồn đọc\n")
    w("| Nguồn | Vùng | Đếm |\n|---|---|---|")
    w(f"| sổ RAW `{RAW_ID[:6]}…` · tab `Transaction Mapping L1` | `A5:AL`, hàng lưới 5… (đọc `{D['meta'].get('doc_luc', '?')}` UTC) | {len(dong)} dòng có ngày (hàng 3 = tiêu đề 38 vị trí) |")
    w(f"| sổ RAW · tab `[Importrange]PM_Unpivot` | `A` + `C:AC` từ hàng 3 (⛔ cột `B` = `Email Address` — bỏ trước khi đọc) | {len(pm)} dòng lệnh có `ID PMLine` |")
    ten_itl = ("sổ ADJUSTED `ITL Ledge` ĐỌC SỐNG (`A:B` · `D:G` · `R:AT`, ⛔ `C`, hàng dữ liệu từ 10)" if song else
               f"ẢNH ĐÃ COMMIT 23/11 `{re.sub(r"\d{6,}", "<ngày>", ANH_ITL)}` (nhãn Final của 7 khối; ⛔ có Manual input) — sổ ADJUSTED sống `values.get` treo ngày 02/12 (ReadTimeout 60s ×2, `Index!A1:B3` cũng treo; RAW 0,8s)")
    w(f"| nguồn nhãn Final | {ten_itl} | {ket_noi['itl']} dòng sổ |")
    w(f"| nối L1 ↔ sổ | khoá `_bo_ba_hd1.khoa_ghep` (băm 16 hex của Số CT·Nợ·Có·TK·tiền tệ) + thứ tự | nối được **{ket_noi['noi_duoc']}** · L1 thừa **{ket_noi['l1_thua']}** · sổ thừa **{ket_noi['itl_thua']}** (dòng L1) |")
    w(f"\nTách tháng (QC-3): HỌC 2024-10…2025-09 · GIỮ RIÊNG 2025-10…2025-12 · THÊM ≥ 2026-01 (báo riêng, ⛔ chọn rule). Dòng L1 theo tập: "
      + " · ".join(f"{t} {sum(1 for d in dong if tap_cua_thang(d['thang']) == t)}" for t in ("HOC", "GIU", "THEM", "NGOAI")) + " *(dòng giao dịch L1)*.\n")
    # ── nền
    w("## 1 · Nền (§5.1) — mỗi tháng *(mong → đo)*\n")
    w(f"`mong`: {AP_NEN} — ⛔ chọn bên nào; ghi cả hai.\n")
    w("| Tháng | Tập | dòng L1 | có ID PMLine | mồ côi | mồ côi Nợ (vào) | mồ côi Có (ra) | mồ côi nối sổ | mồ côi có ≥1 khối Final ≠ mặc định |\n|---|---|--:|--:|--:|--:|--:|--:|--:|")
    tong = Counter()
    for t, v in nen.items():
        w(f"| {t} | {tap_cua_thang(t if t != '?' else None)} | {v.get('l1', 0)} | {v.get('co_pmline', 0)} | {v.get('mo_coi', 0)} | "
          f"{v.get('mo_coi_no', 0)} | {v.get('mo_coi_co', 0)} | {v.get('mo_coi_noi_itl', 0)} | {v.get('mo_coi_final_khac_md', 0)} |")
        tong.update(v)
    w(f"| **Σ** | | **{tong['l1']}** | **{tong['co_pmline']}** | **{tong['mo_coi']}** | {tong['mo_coi_no']} | {tong['mo_coi_co']} | {tong['mo_coi_noi_itl']} | {tong['mo_coi_final_khac_md']} |\n")
    w(f"**Đo:** có ID PMLine = {_tl(tong['co_pmline'], tong['l1'])} *(dòng L1)*; mồ côi = {_tl(tong['mo_coi'], tong['l1'])}. "
      f"Mồ côi có ≥ 1 khối Final ≠ mặc định = {_tl(tong['mo_coi_final_khac_md'], tong['mo_coi_noi_itl'])} *(dòng mồ côi nối sổ — tập học thật theo ‘≥1 khối’)*.\n")
    w("**Theo khối × tập** *(dòng mồ côi nối sổ ⇒ học được / bị loại vì mặc định R3.5 · rỗng · lỗi · `Input here`)*:\n")
    w("| Khối | HỌC nối sổ | HỌC học được | HỌC loại | GIỮ nối sổ | GIỮ học được | GIỮ loại | THÊM nối sổ | THÊM học được | THÊM loại |\n|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for k in KHOI:
        c = loai[k]
        w(f"| {KHOI_TEN[k]} | " + " | ".join(f"{c[t]['noi_itl']} | {c[t]['hoc_duoc']} | {c[t]['loai']}" for t in TAP_DO) + " |")
    w("")
    if manual is None:
        w("**Ô người gõ (Manual input):** CHƯA ĐO ĐƯỢC — nguồn nhãn là ảnh 23/11 ⛔ có cột Manual; cần đọc sống sổ ADJUSTED "
          "(AP khai 53.046 ô · 42% mặc định ⇒ chưa đối chiếu được).\n")
    else:
        w(f"**Ô người gõ (Manual input, 7 khối, mọi dòng sổ):** {manual['o_co_chu']} ô có chữ · {_tl(manual['bang_mac_dinh'], manual['o_co_chu'])} bằng mặc định R3.5 "
          f"*(đếm ô)*; theo khối: " + " · ".join(f"{KHOI_TEN[k]} {v[0]} (MĐ {v[1]})" for k, v in manual["theo_khoi"].items()) + ".\n")
    # ── R2.9
    w("## 2 · R2.9 — cột nào của L1 lấy từ PC (`PC11 Entry Data`)\n")
    w("Chữ công thức hàng 5 của `Transaction Mapping L1` (`valueRenderOption=FORMULA`); mong → đo: `mong` = một số cột L1 trỏ `PC11` · `đo` = **" +
      str(sum(c["pc11"] for c in cong)) + " cột** trỏ `PC11`.\n")
    w("| Cột L1 | Tên cột | Dạng công thức | Tab nguồn | Cột tab nguồn | Khoá tra (cột L1) |\n|---|---|---|---|---|---|")
    nhom: dict[tuple, list[str]] = defaultdict(list)
    for c in cong:
        nhom[(c["ten"], c["dang"], tuple(c["tab"]), c["cot_nguon"], c["khoa_l1"])].append(c["cot_l1"])
    for (ten, dang, tab, cn, kh), cs in nhom.items():
        w(f"| {', '.join(cs)} | {THOAT(ten) or '(trống)'} | `{dang}` | {THOAT('; '.join(tab)) or '—'} | {cn or '—'} | {kh or '—'} |")
    qc = D["meta"]["quet_cong_thuc"]
    w(f"\n**Quét toàn sổ RAW ({len(qc)} tab, đếm ô công thức nhắc `PC11`):** " + " · ".join(f"`{re.sub(r'\d{6,}', '…', t)}` {v['o_nhac_pc11']}/{v['o_cong_thuc']}" for t, v in qc.items()) +
      f". **Σ ô nhắc `PC11` = {sum(v['o_nhac_pc11'] for v in qc.values())}** ⇒ KHÔNG tab nào của sổ RAW (kể cả L1) lấy từ PC.")
    pc = D["meta"]["[Importrange]PC11_Entry Data"]
    w(f"Tab `[Importrange]PC11_Entry Data`: tiêu đề hàng 1 ô A1 {'là lỗi `#REF!` (IMPORTRANGE đứt)' if str(pc['tieu_de'][0][0] if pc['tieu_de'] and pc['tieu_de'][0] else '').startswith('#REF') else 'không phải `#REF!`'}; "
      f"{pc['so_hang']} hàng cột A có giá trị *(đếm hàng đã đọc, kể cả ô lỗi)*.\n")
    # ── R3.1
    w("## 3 · R3.1 — bốn nhóm US-KT-037 theo HỌC/GIỮ/THÊM\n")
    w("`mong` (US-KT-037, đo 09/2026 trên 9.808 dòng có Số CT): A 77 · B 56 · C 60 · D 136. Mã PM = `PM\\d{5}(-\\d+)?`. Định nghĩa A/B/C/D: xem hàm `phan_nhom_r31`.\n")
    w("| Nhóm | HỌC | GIỮ | THÊM | Σ (ba tập) |\n|---|--:|--:|--:|--:|")
    for g, ten in (("A", "A · mã hợp lệ, PM chưa có Ref"), ("B", "B · xung đột (PM đã có Ref)"), ("C", "C · mã ⛔ tồn tại"), ("D", "D · đã ghép, diễn giải ghi mã khác")):
        v = r31["nhom"][g]
        w(f"| {ten} | {v['HOC']} | {v['GIU']} | {v['THEM']} | {sum(v.values())} |")
    w("\n**Nhóm A — Final AS-IS có bằng HD/CDT1 của PM được mã chỉ tới không** *(khớp/tổng dòng nhóm A có so sánh được; PM đơn trị HD/CDT1)*:\n")
    w("| Tập | dòng A | không nối sổ | HD: so được | HD: khớp | CDT1: so được | CDT1: khớp |\n|---|--:|--:|--:|--:|--:|--:|")
    for t in TAP_DO:
        v = r31["nhom_a_khop"][t]
        w(f"| {t} | {v.get('A_tong', 0)} | {v.get('khong_noi_itl', 0)} | {v.get('hd_co_so_sanh', 0)} | {_tl(v.get('hd_khop', 0), v.get('hd_co_so_sanh', 0))} | "
          f"{v.get('cdt1_co_so_sanh', 0)} | {_tl(v.get('cdt1_khop', 0), v.get('cdt1_co_so_sanh', 0))} |")
    w("")
    # ── R3.2
    ck = D["meta"]["Check list mapping"]
    w("## 4 · R3.2 — tab `Check list mapping` và 5 loại KHÔNG đi qua lệnh\n")
    w(f"Tab: tiêu đề hàng 1 = {', '.join('`' + THOAT(str(x).strip()) + '`' for x in ck['tieu_de'][0] if str(x).strip())}; **{ck['so_hang']} hàng** cột A có chữ; "
      f"**{qc['Check list mapping']['o_cong_thuc']} ô công thức** *(đếm toàn tab {qc['Check list mapping']['hang']}×{qc['Check list mapping']['cot']})* ⇒ tab là VĂN BẢN kiểm tra tay, ⛔ phải bảng mẫu máy đọc. Nội dung các ô ⛔ trích (văn bản tự do).\n")
    w("Sổ ⛔ gắn nhãn 5 loại ⇒ ĐO gián tiếp: dòng mồ côi nối sổ khớp MẪU (từ hạt giống + chiều tiền) — độ THUẦN của Final `hd`/`pay_type` *(số nhãn khác nhau · nhãn phổ biến nhất / học được; mẫu thuần ⇔ 1 nhãn)*:\n")
    w("| Loại (mẫu) | Tập | dòng khớp mẫu | `hd`: học được | `hd`: số nhãn | `hd`: nhãn phổ biến | `pay_type`: học được | số nhãn | phổ biến |\n|---|---|--:|--:|--:|--:|--:|--:|--:|")
    for ten, v in r32.items():
        for t in TAP_DO:
            h, p = v["hd"][t], v["pay_type"][t]
            w(f"| {ten} | {t} | {v['n'][t]} | {h['hoc_duoc']} | {h['so_nhan']} | {h['nhan_pho_bien']} | {p['hoc_duoc']} | {p['so_nhan']} | {p['nhan_pho_bien']} |")
    w("\nMẫu: " + " · ".join(f"`{k}` = token {{{', '.join(m['token'][:4])}{'…' if len(m['token']) > 4 else ''}}}" + (f" ∧ chiều {m['chieu']}" if m['chieu'] else "") for k, m in MAU_R32.items()) + ".\n")
    # ── R3.3
    w("## 5 · R3.3 — quy nạp rule cho từng khối (dòng mồ côi nối sổ)\n")
    w(f"Đặc trưng: `tk`(băm) · `tien_te` · `chieu` · `source_loai`(băm) · `token`/bigram Diễn giải (§3) · `dang_so` · `ngay_trong_thang`. Tìm mức 1→2→3 đặc trưng, rule 100% THUẦN ở HỌC, hỗ trợ ≥ {NGUONG_HO_TRO}, phủ tham lam. "
      "**ĐỦ ĐIỀU KIỆN BẬT** ⇔ `khop_hoc = ho_tro_hoc ≥ 5` ∧ `ho_tro_giu ≥ 1` ∧ `khop_giu = ho_tro_giu`; `ho_tro_giu = 0` ⇒ CHƯA KIỂM ĐƯỢC.\n")
    w("| Khối | rule chọn | ĐỦ ĐIỀU KIỆN | trong đó còn 100% khi TÍNH CẢ dòng Final mặc định (nghiêm) | CHƯA KIỂM ĐƯỢC | TRƯỢT | HỌC: phủ (rule ĐỦ) | **GIỮ: dòng học được** | **GIỮ: phủ** | **GIỮ: đúng** | **GIỮ: còn lại cho người** | THÊM: dòng | THÊM: phủ | THÊM: đúng |\n"
      "|---|--:|--:|--:|--:|--:|---|--:|--:|--:|--:|--:|--:|--:|")
    for k in KHOI:
        c = Counter(r["ket"] for r in rules[k])
        ng = sum(1 for r in rules[k] if r["ket"] == "DU_DIEU_KIEN" and r["ho_tro_giu_tat_ca"] == r["khop_giu"])
        g, e, h = phu[k]["GIU"], phu[k]["THEM"], phu_hoc[k]
        w(f"| {KHOI_TEN[k]} | {len(rules[k])} | {c['DU_DIEU_KIEN']} | {ng} | {c['CHUA_KIEM_DUOC']} | {c['TRUOT']} | {_tl(h['phu'], h['so_dong'])} | {g['so_dong']} | {g['phu']} | {g['dung']} | {g['con_lai']} | "
          f"{e['so_dong']} | {e['phu']} | {e['dung']} |")
    w("\n*(`phủ` = dòng có ≥ 1 rule ĐỦ ĐIỀU KIỆN khớp; `đúng` = rule khớp đầu theo thứ tự chọn cho đúng nhãn Final; số dòng đếm theo DÒNG GIAO DỊCH.)*\n")
    for k in KHOI:
        w(f"### 5.{KHOI.index(k) + 1} · Khối {KHOI_TEN[k]}\n")
        du = [r for r in rules[k] if r["ket"] == "DU_DIEU_KIEN"]
        w(f"**Rule ĐỦ ĐIỀU KIỆN BẬT: {len(du)}** (bảng đầy đủ ở `ung_vien_kt1.json`; đây tối đa 25 rule hỗ trợ học lớn nhất).\n")
        if du:
            w("| Mã | Điều kiện | ⇒ Nhãn | HỌC | GIỮ | THÊM |\n|---|---|---|--:|--:|--:|")
            for r in sorted(du, key=lambda r: (-r["ho_tro_hoc"], str(r["dieu_kien"])))[:25]:
                dk = " ∧ ".join(f"{a}=`{THOAT(an_toan_in(b, khoa))}`" for a, b in r["dieu_kien"])
                w(f"| {r['ma']} | {dk} | `{THOAT(nhan_in(k, r['nhan'], cho_phep, khoa))}` | {r['khop_hoc']}/{r['ho_tro_hoc']} | {r['khop_giu']}/{r['ho_tro_giu']} | {r['khop_them']}/{r['ho_tro_them']} |")
            w("")
        ck_ = [r for r in rules[k] if r["ket"] == "CHUA_KIEM_DUOC"]
        w(f"**Rule CHƯA KIỂM ĐƯỢC (`ho_tro_giu = 0`, ⛔ coi là đạt): {len(ck_)}** · TRƯỢT: {sum(r['ket'] == 'TRUOT' for r in rules[k])}"
          f" · khớp ở THÊM trong số CHƯA KIỂM ĐƯỢC: {sum(r['khop_them'] for r in ck_)}/{sum(r['ho_tro_them'] for r in ck_)} *(dòng; chỉ báo thêm)*.\n")
    # ── R3.4
    w("## 6 · R3.4 — tiền RA mồ côi ↔ PM theo tiền tệ + số tiền bằng + ngày\n")
    w(f"Tiền RA mồ côi nối sổ; PM dùng được = {r34['so_pm_dung_duoc']} dòng (có tiền + `Timestamp` số); PM chưa nối bank = {r34['so_pm_chua_noi_bank']} dòng *(`Reference number` rỗng hoặc ⛔ trùng Số CT nào của bank)*. "
      "`Số ứng viên` = số dòng PM cùng tiền tệ, số tiền bằng (làm tròn 2), `|ngày bank − Timestamp PM| ≤ dung sai`.\n")
    for ten, nhan_t in (("tat_ca_pm", "Ứng viên trong TẤT CẢ PM"), ("pm_chua_noi_bank", "Ứng viên trong PM CHƯA nối bank")):
        w(f"**{nhan_t}** *(đơn vị: dòng bank tiền RA mồ côi)*\n")
        w("| Dung sai (ngày) | Tập | dòng | 0 ứng viên | 1 | ≥2 | (1) HD khớp | (1) CDT1 khớp | (1) cả hai khớp |\n|--:|---|--:|--:|--:|--:|---|---|---|")
        for ds in ("0", "3", "7"):
            for t in TAP_DO:
                v = r34[ten][ds][t]
                w(f"| {ds} | {t} | {v['so_dong']} | {v['0']} | {v['1']} | {v['nhieu']} | {_tl(v['khop_hd'], v['co_nhan_hd'])} | {_tl(v['khop_cdt1'], v['co_nhan_cdt1'])} | {_tl(v['khop_ca_hai'], v['1'])} |")
        w("")
    # ── rule ĐỦ / CHƯA
    w("## 7 · Tổng hợp rule theo kết\n")
    w("| Khối | ĐỦ ĐIỀU KIỆN | CHƯA KIỂM ĐƯỢC | TRƯỢT |\n|---|--:|--:|--:|")
    for k in KHOI:
        c = Counter(r["ket"] for r in rules[k])
        w(f"| {KHOI_TEN[k]} | {c['DU_DIEU_KIEN']} | {c['CHUA_KIEM_DUOC']} | {c['TRUOT']} |")
    w("\n*(Rule `CHUA_KIEM_DUOC`/`TRUOT` đầy đủ ở `ung_vien_kt1.json`.)*\n")
    # ── hạt giống
    w("## 8 · Từ khoá hạt giống có phủ (chủ duyệt từng từ) — số DÒNG mồ côi nối sổ chứa từ · số rule ĐỦ dùng từ\n")
    phu_tu: Counter = Counter()
    ban_ham: Counter = Counter()
    dung_tu: Counter = Counter()
    for h in hang:
        for dt, v in h["items"]:
            if dt != "token":
                continue
            if v.startswith("h:"):
                ban_ham[v] += 1
            else:
                phu_tu[v] += 1
    for k in KHOI:
        for r in rules[k]:
            if r["ket"] == "DU_DIEU_KIEN":
                for dt, v in r["dieu_kien"]:
                    if dt == "token":
                        dung_tu[v] += 1
    w("| Từ (hạt giống) | số dòng phủ | số rule ĐỦ dùng |\n|---|--:|--:|")
    for t, n in sorted(phu_tu.items(), key=lambda x: (-x[1], x[0]))[:80]:
        w(f"| `{THOAT(t)}` | {n} | {dung_tu.get(t, 0)} |")
    w(f"\nHạt giống rõ có ≥ 1 dòng phủ: **{len(phu_tu)}** (token + bigram) / hạt giống đơn khai {len(hat)}. Token/bigram ngoài hạt giống (chỉ BĂM): **{len(ban_ham)}** giá trị khác nhau.\n")
    w("### Đề xuất thêm vào hạt giống — chờ chủ duyệt *(chỉ băm + loại + số dòng; ⛔ chữ)*\n")
    w("| Băm | Loại · độ dài (tính cả dấu cách của bigram) | số dòng mồ côi nối sổ chứa |\n|---|---|--:|")
    # độ dài/số từ tính trên dòng khớp mẫu hàng 1: không giữ chữ ⇒ chỉ đưa ra số dòng; loại = bigram/đơn do có cách ghi băm không phân biệt ⇒ ghi 'chưa rõ'
    mo_ta: dict[str, tuple[int, int]] = {}
    for h in hang:
        for tok in dac_trung_token(h["dong"]["dien_giai"]):
            k = ten_token_in(tok, hat, khoa)
            if k.startswith("h:") and k not in mo_ta:
                mo_ta[k] = (len(tok), tok.count(" ") + 1)
    for t, n in sorted(ban_ham.items(), key=lambda x: (-x[1], x[0]))[:20]:
        dl, nt = mo_ta[t]
        w(f"| `{t}` | {'bigram' if nt > 1 else 'token'} · {dl} ký tự | {n} |")
    # ── giả định · chỗ yếu · câu hỏi
    w("\n## 9 · GIẢ ĐỊNH · chỗ yếu · câu hỏi cho chủ\n")
    for g in GIA_DINH:
        w(f"- GIẢ ĐỊNH: {g}")
    w("- Chỗ yếu (chọn lệch): nhãn Final = mặc định bị LOẠI khỏi học (WO §4) ⇒ rule học từ dòng ‘người đã điền’; cột ‘nghiêm’ ở §5 đếm rule ĐỦ ĐIỀU KIỆN còn 100% khi dòng GIỮ có Final mặc định cũng tính là sai.")
    w("- Chỗ yếu: rule một-token ở tập HỌC thường là TÊN RIÊNG/mã nội bộ viết dưới dạng băm — chủ ⛔ đọc được nhưng vẫn duyệt qua `ho_tro`/`khop`; rule ĐỦ ĐIỀU KIỆN chỉ chứng minh trên 3 tháng GIỮ RIÊNG (nhỏ).")
    w("- Chỗ yếu: nhãn Final của dòng mồ côi có thể do công thức MID suy ra từ Classifying (⛔ phải người gõ) — ô Manual chỉ đo được khi đọc sống ADJUSTED.")
    w("- Câu hỏi cho chủ: (1) có duyệt giữ ngưỡng 5? (2) rule chỉ mang BĂM — chủ duyệt theo số liệu hay cần bản giải mã có kiểm soát? (3) tháng ≥ 2026-01 có được dùng để HỌC thêm sau khi chốt rule? ")
    md = "\n".join(L) + "\n"
    js = {"phien": "KT1", "bam_kiem": kiem_bam, "nguong": NGUONG_HO_TRO, "nguon_nhan": "song" if song else "anh_23_11",
          "gia_dinh": list(GIA_DINH), "ket_noi": ket_noi,
          "rule": [dict(r, khoi=k, nhan_bam=bam(r["nhan"], khoa),
                        nhan=nhan_in(k, r["nhan"], cho_phep, khoa),
                        dieu_kien=[{"dac_trung": a, "gia_tri": an_toan_in(b, khoa)} for a, b in r["dieu_kien"]])
                 for k in KHOI for r in rules[k]],
          "r3_4": r34, "r3_1": r31, "r3_2": r32}
    return md, js


def soat_rieng_tu(md: str, js: dict[str, Any], hat: frozenset[str]) -> list[str]:
    """Cổng riêng tư trên BẢN SẼ GHI (WO-443 §9): ⛔ chuỗi ≥ 6 chữ số liền (sau khi gạt băm `h:…`) · ⛔ `@` · ⛔ token ngoài hạt giống
    ở dạng rõ · ⛔ `tk`/`source_loai` rõ. Trả danh sách LỖI (chỉ đếm — ⛔ in giá trị)."""
    loi: list[str] = []
    van = md + json.dumps(js, ensure_ascii=False)
    gat = re.sub(r"h:[0-9a-f]{10}", "", van)
    n6 = len(re.findall(r"\d{6,}", gat))
    if n6:
        loi.append(f"{n6} chuỗi ≥ 6 chữ số liền")
    if "@" in van:
        loi.append(f"{van.count('@')} dấu @")

    def la_ro_ngoai_hat(v: str) -> bool:
        return not (v.startswith("h:") or all(x in hat for x in v.split(" ")))
    bad = 0
    for r in js.get("rule", []):
        for c in r["dieu_kien"]:
            v = str(c["gia_tri"])
            if (c["dac_trung"] == "token" and la_ro_ngoai_hat(v)) or (c["dac_trung"] in ("tk", "source_loai") and not v.startswith("h:")):
                bad += 1
    bad += sum(la_ro_ngoai_hat(v) for v in re.findall(r"token=`([^`]+)`", md))
    bad += sum(not v.startswith("h:") for v in re.findall(r"(?:tk|source_loai)=`([^`]+)`", md))
    if bad:
        loi.append(f"{bad} mục token/tk/source_loai rõ ngoài hạt giống")
    return loi


# ───────────────────────────── CLI ─────────────────────────────
BAO_CAO = GOC / "docs/ITL/02_BA/khai_thac_rule/KT1_bank_pm_mo_coi.md"
UNG_VIEN = GOC / "docs/ITL/02_BA/khai_thac_rule/ung_vien_kt1.json"


def _json_text(js: dict) -> str:
    return json.dumps(js, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("lenh", nargs="?", choices=("doc", "chay"))
    p.add_argument("--tho", default=THO_MAC_DINH)
    p.add_argument("--phan", nargs="*", default=["raw", "adj"], choices=["raw", "adj"])
    p.add_argument("--itl", choices=("song", "anh"))
    p.add_argument("--ghi", action="store_true")
    p.add_argument("--kiem", action="store_true", help="chạy lại ⇒ so với báo cáo đã commit (khác ⇒ mã thoát 1)")
    p.add_argument("--doc-lai", action="store_true", help="với --kiem: đọc lại SA trước")
    a = p.parse_args(argv)
    tho = Path(a.tho)
    if a.lenh == "doc" or (a.kiem and a.doc_lai):
        doc_nguon(tho, tuple(a.phan))
        if a.lenh == "doc":
            return 0
    if not (a.lenh == "chay" or a.kiem):
        p.print_help()
        return 2
    md, js = chay(tho, a.itl)
    loi_rt = soat_rieng_tu(md, js, hat_giong())
    if loi_rt:
        print("KẾT: ĐỎ riêng tư — " + " · ".join(loi_rt) + " ⇒ ⛔ ghi")
        return 1
    if a.kiem:
        loi = []
        for duong, moi in ((BAO_CAO, md), (UNG_VIEN, _json_text(js))):
            if not duong.exists():
                loi.append(f"{duong.name}: ⛔ có bản đã commit (phép ⛔ đo được là ĐỎ)")
            elif duong.read_text(encoding="utf-8") != moi:
                loi.append(f"{duong.name}: KHÁC bản đã commit")
        print("KẾT: " + ("ĐẠT — chạy lại khớp báo cáo đã commit" if not loi else "ĐỎ — " + " · ".join(loi)))
        return 1 if loi else 0
    if a.ghi:
        BAO_CAO.parent.mkdir(parents=True, exist_ok=True)
        BAO_CAO.write_text(md, encoding="utf-8")
        UNG_VIEN.write_text(_json_text(js), encoding="utf-8")
        print(f"đã ghi {BAO_CAO.relative_to(GOC)} ({len(md)} ký tự) · {UNG_VIEN.relative_to(GOC)}")
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
