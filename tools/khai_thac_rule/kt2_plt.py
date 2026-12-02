# -*- coding: utf-8 -*-
"""`kt2_plt` — M2 của `WO-443` · khai thác RULE mapping cho **PLT** *(Platform Data Ledger: GI · OMC · SC · PS)* bằng khoá SA chỉ-đọc.

    python tools/khai_thac_rule/kt2_plt.py            # đọc SA ⇒ bộ nhớ ⇒ in báo cáo ⇒ ghi 2 tệp (xem `RA_*`)
    python tools/khai_thac_rule/kt2_plt.py --kiem     # đọc lại ⇒ so với 2 tệp ĐÃ COMMIT; khác ⇒ mã thoát ≠ 0

⭐ Đây là phép ĐO, ⛔ dựng agent, ⛔ ghi kho, ⛔ sửa `fls/`. Ra: (a) công cụ này · (b) rule ỨNG VIÊN kèm độ phủ + độ khớp ·
(c) báo cáo `docs/ITL/02_BA/khai_thac_rule/KT2_plt.md`. Chủ duyệt từng rule SAU.

⛔ RIÊNG TƯ *(WO-443 §1 — CỨNG)*: bản thô CHỈ ở bộ nhớ *(không tệp tạm)*. Báo cáo chỉ có tên cột · tên tab · chữ công thức · số đếm ·
mã cấu hình có trong repo · từ HẠT GIỐNG · giá trị BĂM `h:…`. Hàm `soat_rieng_tu` là cổng cuối trước khi ghi tệp.

⛔ Chép HÀM BĂM theo `WO-443 §2` *(⛔ import chéo với phiên M1/M3 — tránh xung đột gộp)*: `tao_bam` ở đây là bản của M2.

Phần 1 = LÕI THUẦN *(⛔ biết mạng — bài `tests/khai_thac_rule/test_kt2_loi.py` chạy trên dữ liệu TỔNG HỢP)*.
Phần 2 = đọc SA + dựng báo cáo *(⛔ có bài — cần mạng + khoá; cổng của nó là `--kiem`)*.
"""
from __future__ import annotations

import datetime
import hashlib
import hmac
import re
import unicodedata
from collections import Counter, defaultdict
from typing import Any, Callable, Iterable, Mapping, Sequence

# ═════════════════════════════ PHẦN 1 · LÕI THUẦN ═════════════════════════════

#: QC-1 *(GIẢ ĐỊNH orchestrator — WO-443 §4)*: rule cần ≥ 5 dòng khớp ở tập HỌC.
NGUONG_HO_TRO = 5
#: QC-1: điều kiện là hội (AND) ≤ 3 đặc trưng.
TOI_DA_DK = 3

#: QC-3 *(chủ chốt 02/12)*: HỌC 2024-10…2025-09 · GIỮ RIÊNG 2025-10…2025-12 · THÊM ≥ 2026-01 *(GIẢ ĐỊNH orchestrator: KIỂM THÊM, ⛔ chọn rule)*.
HOC_TU, HOC_DEN = "2024-10", "2025-09"
GIU_TU, GIU_DEN = "2025-10", "2025-12"

#: WO-443 §3 — HẠT GIỐNG in RÕ được *(thuật ngữ ngân hàng/kế toán + tên nền tảng lớn)*. Mục `DICH VU` · `TAM UNG` · `NGOAI TE` là CỤM
#: *(ngăn cách bằng `·` trong WO)* — ⛔ tách từng từ: `TAM` · `UNG` · `NGOAI` · `TE` đứng một mình ⇒ vẫn BĂM.
_HAT_DON_NGHIEP_VU = ("THU PHI LAI CHUYEN KHOAN NOP RUT HOAN LUONG BHXH BHYT BHTN THUE TNCN GTGT VAT PIT SWF SWIFT IBFT NAPAS "
                      "PAYMENT FEE CHARGE INTEREST TRANSFER REFUND SALARY TAX INVOICE ADVANCE QUY")
_HAT_CUM = ("DICH VU", "TAM UNG", "NGOAI TE")
_HAT_NEN_TANG = ("GOOGLE APPLE PAYONEER META FACEBOOK TIKTOK BYTEDANCE UNITY APPLOVIN IRONSOURCE MINTEGRAL AMAZON AWS MICROSOFT AZURE "
                 "CLOUDFLARE ADMOB APPSFLYER ADJUST MOLOCO PANGLE")
HAT_GIONG: frozenset[str] = frozenset((_HAT_DON_NGHIEP_VU + " " + _HAT_NEN_TANG).split()) | frozenset(_HAT_CUM)

_PAT_VD = re.compile(r"VD[0-9]+")
_PAT_ITL = re.compile(r"ITL#[0-9]+")
_EPOCH = datetime.date(1899, 12, 30)


def chuan(x: Any) -> str:
    """`WO-443 §2`: NFC · strip · HOA."""
    return unicodedata.normalize("NFC", str(x)).strip().upper()


def tao_bam(private_key_id: str) -> Callable[[Any], str]:
    """`WO-443 §2` *(chép NGUYÊN — ba phiên phải ra CÙNG giá trị)*:
        khoa  = sha256(b"FLS-KT-v1|" + private_key_id).digest()
        bam(x) = "h:" + hmac.new(khoa, chuan(x).encode("utf-8"), sha256).hexdigest()[:10]
    ⛔ in `khoa` / `private_key_id`."""
    khoa = hashlib.sha256(b"FLS-KT-v1|" + private_key_id.encode()).digest()

    def bam(x: Any) -> str:
        return "h:" + hmac.new(khoa, chuan(x).encode("utf-8"), hashlib.sha256).hexdigest()[:10]
    return bam


# ── §3 · từ khoá Diễn giải ──
def _bo_dau(s: str) -> str:
    s = s.replace("Đ", "D").replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def tach_token(text: Any) -> list[str]:
    """Bỏ dấu *(NFD, bỏ `Mn`, `Đ→D`)* · HOA · cắt theo `[^A-Z0-9]+` · bỏ token có chữ số · giữ token dài ≥ 2."""
    s = _bo_dau(unicodedata.normalize("NFC", str(text))).upper()
    return [t for t in re.split(r"[^A-Z0-9]+", s) if len(t) >= 2 and not any(c.isdigit() for c in t)]


def tach_bigram(tokens: Sequence[str]) -> list[str]:
    return [tokens[i] + " " + tokens[i + 1] for i in range(len(tokens) - 1)]


def tap_token(text: Any) -> set[str]:
    t = tach_token(text)
    return set(t) | set(tach_bigram(t))


def la_hat(tok: str, hat: frozenset[str] | None = None) -> bool:
    """Token ĐƯỢC in rõ: chính nó là hạt/cụm hạt giống, hoặc là bigram mà CẢ HAI thành phần là hạt đơn. Hạt đơn một mình của một CỤM
    *(`TAM` của `TAM UNG`)* ⛔ là hạt."""
    hat = HAT_GIONG if hat is None else hat
    return tok in hat or (" " in tok and all(p in hat for p in tok.split()))


def hien_token(tok: str, bam: Callable[[Any], str], hat: frozenset[str] | None = None) -> str:
    """Dạng ĐƯỢC IN: hạt giống ⇒ rõ *(bigram: chính nó là cụm hạt giống hoặc CẢ HAI thành phần là hạt đơn)* · còn lại ⇒ `h:…`.
    ⛔ in token gốc."""
    return tok if la_hat(tok, hat) else bam(tok)


def hat_tu_ten(*ten: Any) -> frozenset[str]:
    """Token của tên vendor/network trong fixture ⇒ vào hạt giống *(WO-443 §3)*."""
    out: set[str] = set()
    for t in ten:
        out.update(tach_token(t))
    return frozenset(out)


# ── QC-3 · tách tháng ──
def thang_cua(x: Any) -> str | None:
    """`'YYYY-MM'` từ số-ngày Google *(1899-12-30)* · số `yyyymm` · chuỗi `yyyymm`/`yyyy-mm`. Lỗi/rỗng ⇒ `None`."""
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        if float(x) != int(x):
            x = int(x)                                  # serial có phần ngày lẻ (giờ) ⇒ lấy ngày
        v = int(x)
        if 190001 <= v <= 299912:
            y, m = divmod(v, 100)
            return "%04d-%02d" % (y, m) if 1 <= m <= 12 else None
        if 1 <= v <= 120000:
            d = _EPOCH + datetime.timedelta(days=v)
            return d.strftime("%Y-%m")
        return None
    s = str(x).strip()
    m = re.fullmatch(r"(\d{4})-?(\d{2})", s)
    if m and 1 <= int(m.group(2)) <= 12:
        return "%s-%s" % (m.group(1), m.group(2))
    return None


def tap_cua(thang: str | None) -> str | None:
    if not thang:
        return None
    if HOC_TU <= thang <= HOC_DEN:
        return "HOC"
    if GIU_TU <= thang <= GIU_DEN:
        return "GIU"
    if thang > GIU_DEN:
        return "THEM"
    return None


def dem_theo_tap(ban_ghi: Iterable[Mapping[str, Any]]) -> dict[str, int]:
    c = Counter(tap_cua(r.get("thang")) or "NGOAI" for r in ban_ghi)
    return {k: c.get(k, 0) for k in ("HOC", "GIU", "THEM", "NGOAI")}


# ── QC-1 · tiêu chí ──
def ket_luan(ho_tro_hoc: int, khop_hoc: int, ho_tro_giu: int, khop_giu: int, nguong: int = NGUONG_HO_TRO) -> str:
    """ĐỦ ĐIỀU KIỆN BẬT ⇔ `khop_hoc = ho_tro_hoc ≥ nguong` ∧ `ho_tro_giu ≥ 1` ∧ `khop_giu = ho_tro_giu`.
    `ho_tro_giu = 0` ⇒ CHƯA KIỂM ĐƯỢC *(Đ3 — ⛔ coi là đạt)*. Còn lại ⇒ TRƯỢT."""
    if not (ho_tro_hoc >= nguong and khop_hoc == ho_tro_hoc):
        return "TRUOT"
    if ho_tro_giu == 0:
        return "CHUA_KIEM_DUOC"
    return "DU_DIEU_KIEN" if khop_giu == ho_tro_giu else "TRUOT"


# ── quy nạp rule (tham lam, hội ≤ 3 đặc trưng, bitset) ──
def _pop(m: int) -> int:
    return m.bit_count()


def khop_dieu_kien(dac_trung: Mapping[str, Iterable[Any]], dieu_kien: Sequence[Mapping[str, Any]]) -> bool:
    return all(d["gia_tri"] in dac_trung.get(d["dac_trung"], ()) for d in dieu_kien)


def quy_nap(ban_ghi: Iterable[Mapping[str, Any]], nhan_muc_tieu: Sequence[Any], *, nguong: int = NGUONG_HO_TRO,
            toi_da_dk: int = TOI_DA_DK, toi_da_rule: int = 60, toi_da_atom: int = 400, tien_to_ma: str = "R") -> list[dict[str, Any]]:
    """Tìm rule `ĐIỀU KIỆN ⇒ NHÃN`. `ban_ghi[i] = {id, thang, nhan, dac_trung: {tên: set giá trị}}` — giá trị ĐÃ ở dạng ĐƯỢC IN
    *(rõ nếu hạt giống / mã cấu hình · băm nếu không)*.

    Thuật toán *(WO-443 §5.5)*: rule 1 đặc trưng → 2 → 3; giữ rule THUẦN 100% ở HỌC với ≥ `nguong` dòng; phủ THAM LAM theo số dòng HỌC
    chưa phủ *(hoà: ít điều kiện hơn → ho_tro rộng hơn → thứ tự chữ)*. Mỗi rule được tính ĐỦ 3 tập *(HỌC · GIỮ · THÊM)* và `ket`
    theo `ket_luan`. Dòng ngoài vùng tháng *(trước 2024-10 / ⛔ tháng)* bị LOẠI khỏi mọi phép đếm *(đếm riêng bằng `dem_theo_tap`)*."""
    if not 1 <= toi_da_dk <= TOI_DA_DK:
        raise ValueError(f"toi_da_dk phải trong 1..{TOI_DA_DK} (QC-1: hội ≤ 3 đặc trưng), nhận {toi_da_dk}")
    rows = [r for r in ban_ghi if tap_cua(r.get("thang"))]
    if not rows:
        return []
    mtap = {"HOC": 0, "GIU": 0, "THEM": 0}
    for i, r in enumerate(rows):
        mtap[tap_cua(r["thang"])] |= 1 << i
    atoms: dict[tuple[str, Any], int] = defaultdict(int)
    for i, r in enumerate(rows):
        for f, vs in r["dac_trung"].items():
            for v in vs:
                atoms[(f, v)] |= 1 << i
    mlab = {L: sum(1 << i for i, r in enumerate(rows) if r["nhan"] == L) for L in nhan_muc_tieu}
    out: list[dict[str, Any]] = []
    for L in nhan_muc_tieu:
        ml = mlab[L]
        mlh = ml & mtap["HOC"]
        if _pop(mlh) < nguong:
            continue
        # atom hữu ích: chứa ≥ nguong dòng nhãn L ở HỌC *(rule thuần cần ≥ nguong dòng L ở HỌC — mọi atom của nó cũng vậy)*
        cand_atoms = [(a, m) for a, m in atoms.items() if _pop(m & mlh) >= nguong]
        cand_atoms.sort(key=lambda am: (-_pop(am[1] & mlh), str(am[0])))
        cand_atoms = cand_atoms[:toi_da_atom]
        thuan: list[tuple[tuple[tuple[str, Any], ...], int]] = []
        toan = (1 << len(rows)) - 1
        frontier: list[tuple[tuple[tuple[str, Any], ...], int, int]] = [((), toan, -1)]    # (điều kiện, mask, vị trí atom cuối)
        for _ in range(toi_da_dk):
            moi: list[tuple[tuple[tuple[str, Any], ...], int, int]] = []
            for dk, m, pos in frontier:
                dung = {a[0] for a in dk}
                for j in range(pos + 1, len(cand_atoms)):
                    a, am = cand_atoms[j]
                    if a[0] in dung:
                        continue
                    mm = m & am
                    mh = mm & mtap["HOC"]
                    if _pop(mh & mlh) < nguong:
                        continue
                    nd = dk + (a,)
                    if mh & ~ml == 0:
                        thuan.append((nd, mm))
                    else:
                        moi.append((nd, mm, j))
            frontier = moi
        # phủ tham lam
        chua = mlh
        da_chon: list[tuple[tuple[tuple[str, Any], ...], int]] = []
        con = list(thuan)
        while con and chua and len(da_chon) < toi_da_rule:
            best = max(con, key=lambda c: (_pop(c[1] & chua), -len(c[0]), _pop(c[1] & mtap["HOC"]), tuple(str(x) for x in c[0])[::-1]))
            moi_phu = _pop(best[1] & chua)
            if moi_phu == 0:
                break
            da_chon.append(best)
            chua &= ~best[1]
            con = [c for c in con if c is not best]
        for k, (dk, m) in enumerate(da_chon, 1):
            hs = {t: _pop(m & mtap[t]) for t in mtap}
            kh = {t: _pop(m & mtap[t] & ml) for t in mtap}
            out.append({
                "ma": f"{tien_to_ma}-{L}-{k:02d}",
                "nhan": L,
                "dieu_kien": [{"dac_trung": f, "gia_tri": v} for f, v in sorted(dk, key=lambda a: (a[0], str(a[1])))],
                "ho_tro_hoc": hs["HOC"], "khop_hoc": kh["HOC"], "ho_tro_giu": hs["GIU"], "khop_giu": kh["GIU"],
                "ho_tro_them": hs["THEM"], "khop_them": kh["THEM"],
                "ket": ket_luan(hs["HOC"], kh["HOC"], hs["GIU"], kh["GIU"], nguong),
            })
    return out


def do_phu(rules: Sequence[Mapping[str, Any]], ban_ghi: Iterable[Mapping[str, Any]], nhan: Any, *, tap: str) -> dict[str, int]:
    """Số dòng nhãn `nhan` ở `tap` mà ≥ 1 rule ĐỦ ĐIỀU KIỆN BẬT *(cùng nhãn)* phủ. `con_lai` = dòng còn cho người."""
    bat = [r["dieu_kien"] for r in rules if r["nhan"] == nhan and r["ket"] == "DU_DIEU_KIEN"]
    tong = phu = 0
    for r in ban_ghi:
        if r["nhan"] != nhan or tap_cua(r.get("thang")) != tap:
            continue
        tong += 1
        if any(khop_dieu_kien(r["dac_trung"], dk) for dk in bat):
            phu += 1
    return {"tong": tong, "phu": phu, "con_lai": tong - phu}


# ── R2.15 · phủ ITL ID ──
def la_itl_id(x: Any) -> bool:
    return isinstance(x, str) and bool(_PAT_ITL.fullmatch(x.strip()))


def phu_itl_id(plt: Iterable[Mapping[str, Any]], gl_id: Mapping[str, int]) -> dict[tuple[str, str], dict[str, int]]:
    """Mỗi (tab, tháng): `dong` · `co_itl` (dòng có ID dạng `ITL#n`) · `noi_duoc` (dòng có ID mà GL có) · `id_tro_gt1_gl` (ID PHÂN BIỆT
    mà GL có > 1 dòng) · `id_lap_gt1_plt` (ID phân biệt xuất hiện ở > 1 dòng PLT trong nhóm)."""
    nhom: dict[tuple[str, str], list[Mapping[str, Any]]] = defaultdict(list)
    for r in plt:
        nhom[(r["tab"], r["thang"])].append(r)
    return {k: _phu_nhom(v, gl_id) for k, v in nhom.items()}


def _phu_nhom(rows: Sequence[Mapping[str, Any]], gl_id: Mapping[str, int]) -> dict[str, int]:
    ids = [r["itl_id"] for r in rows if la_itl_id(r.get("itl_id"))]
    c = Counter(ids)
    return {"dong": len(rows), "co_itl": len(ids), "noi_duoc": sum(1 for i in ids if i in gl_id),
            "id_tro_gt1_gl": sum(1 for i in c if gl_id.get(i, 0) > 1), "id_lap_gt1_plt": sum(1 for v in c.values() if v > 1)}


def phu_itl_id_tong(plt: Iterable[Mapping[str, Any]], gl_id: Mapping[str, int]) -> dict[str, dict[str, int]]:
    nhom: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for r in plt:
        nhom[r["tab"]].append(r)
    return {k: _phu_nhom(v, gl_id) for k, v in nhom.items()}


# ── R3.8 · độ thuần vendor ⇒ giá trị ──
def do_thuan(rows: Iterable[tuple[str, str | None, Any]], mac_dinh: Iterable[Any] = ()) -> dict[str, int]:
    """`rows = (vendor, tháng, giá trị)`. Giá trị `None`/rỗng và giá trị MẶC ĐỊNH *(R3.5)* bị bỏ.
    `thuan_hoc` = vendor có ĐÚNG 1 giá trị ở HỌC · rồi: `giu_nguyen` (≥ 1 dòng GIỮ, mọi dòng GIỮ = giá trị đó) · `doi` (có dòng GIỮ khác) ·
    `chua_kiem_duoc` (⛔ dòng GIỮ nào — Đ3)."""
    md = set(mac_dinh)
    hoc: dict[str, set] = defaultdict(set)
    giu: dict[str, set] = defaultdict(set)
    ven: set[str] = set()
    for v, th, val in rows:
        if val is None or val == "" or val in md:
            continue
        ven.add(v)
        t = tap_cua(th)
        if t == "HOC":
            hoc[v].add(val)
        elif t == "GIU":
            giu[v].add(val)
    thuan = [v for v in hoc if len(hoc[v]) == 1]
    gn = doi = ck = 0
    for v in thuan:
        if not giu.get(v):
            ck += 1
        elif giu[v] == hoc[v]:
            gn += 1
        else:
            doi += 1
    return {"vendor": len(ven), "co_hoc": len(hoc), "thuan_hoc": len(thuan), "giu_nguyen": gn, "doi": doi, "chua_kiem_duoc": ck,
            "khong_thuan_hoc": len(hoc) - len(thuan), "chi_co_giu": len([v for v in ven if v not in hoc and v in giu])}


# ── R3.9 · chiều × tab × dấu ──
def dau_cua(x: Any) -> str:
    if x is None or x == "":
        return "rong"
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return "chu"
    return "+" if x > 0 else ("-" if x < 0 else "0")


def bang_chieu_dau(plt: Iterable[Mapping[str, Any]]) -> dict[tuple[str, str, str, str], int]:
    c: Counter = Counter()
    for r in plt:
        c[(r["tab"], r.get("chieu") or "chua_noi", dau_cua(r.get("pe")), dau_cua(r.get("pm")))] += 1
    return dict(c)


# ── R4.9 · vendor ngoài IX.VEN ──
def vendor_ngoai_ix_ven(ven_plt: Mapping[str, Iterable[str]], ix: Mapping[str, set[str]]) -> dict[str, dict[str, Any]]:
    """Mỗi tab: `phan_bo` vendor PHÂN BIỆT · `ngoai` = mã `VD…` không có trong IX.VEN của tab ấy. ⛔ in tên ngoài fixture: giá trị
    không có dạng `VD<số>` chỉ được ĐẾM (`ngoai_khong_phai_ma_vd`)."""
    out: dict[str, dict[str, Any]] = {}
    for tab, vs in ven_plt.items():
        d = {str(v).strip() for v in vs if str(v).strip() != ""}
        ngoai = sorted(v for v in d if v not in ix.get(tab, set()))
        ma = [v for v in ngoai if _PAT_VD.fullmatch(v)]
        r: dict[str, Any] = {"phan_biet": len(d), "ngoai": ma}
        if len(ngoai) - len(ma):
            r["ngoai_khong_phai_ma_vd"] = len(ngoai) - len(ma)
        out[tab] = r
    return out


# ── riêng tư — cổng cuối ──
_PAT_HASH = re.compile(r"h:[0-9a-f]{10}")


def soat_rieng_tu(text: str, token_dang_ro: Sequence[str] = ("tu_khoa=", "token=", "tok="), hat: frozenset[str] | None = None) -> list[str]:
    """Vi phạm trong văn bản sắp ghi: chuỗi ≥ 6 chữ số liền *(sau khi bỏ `h:…`)* · `@` · giá trị sau mỗi tiền tố `token_dang_ro`
    mà ⛔ hạt giống/⛔ băm."""
    hat = HAT_GIONG if hat is None else hat
    v: list[str] = []
    t = _PAT_HASH.sub("h:", text)
    for m in re.finditer(r"[0-9]{6,}", t):
        v.append(f"6+ chữ số liền: {m.group(0)}")
        break
    if "@" in text:
        v.append("ký tự @")
    for pre in token_dang_ro:
        for m in re.finditer(r"(?<![A-Za-z_])" + re.escape(pre) + r"([^\s`·⇒|,;)]+)", text):
            g = m.group(1)
            if not (g.startswith("h:") or la_hat(g.replace("_", " "), hat)):
                v.append(f"token ngoài hạt giống: {g}")
    return v


def soat_rules(rules: Iterable[Mapping[str, Any]], hat: frozenset[str] | None = None) -> list[str]:
    """Cổng cuối cho JSON: điều kiện `tok` phải là hạt giống hoặc `h:…`; `tk` phải là `h:…`."""
    hat = HAT_GIONG if hat is None else hat
    v = []
    for r in rules:
        for d in r["dieu_kien"]:
            g = str(d["gia_tri"])
            if d["dac_trung"] == "tok" and not (g.startswith("h:") or la_hat(g, hat)):
                v.append(f"{r['ma']}: tok ngoài hạt giống: {g}")
            if d["dac_trung"] == "tk" and not g.startswith("h:"):
                v.append(f"{r['ma']}: tk không băm: {g}")
    return v


# ═════════════════════════════ PHẦN 2 · ĐỌC SA + ĐO + BÁO CÁO ═════════════════════════════
import argparse
import json
import os
import pathlib
import sys
import time
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[2]
RA_MD = ROOT / "docs/ITL/02_BA/khai_thac_rule/KT2_plt.md"
RA_JSON = ROOT / "docs/ITL/02_BA/khai_thac_rule/ung_vien_kt2.json"
FIXTURE_IX_VEN = ROOT / "tests/fixture/cau_hinh/ix_ven.json"

ID_PL = "19NNTbXJ6SmwA8AFnaUQlc0-WKjM_YPAkUaa2-shEU2g"            # `[COPY] Report I General Ledger | P&L Report`
SO_NGUON = {                                                       # bốn sổ AS-IS `[COPY] …` — SA đọc được 02/12 *(tìm bằng Drive `files.list`)*
    "GI": "1rciS4fMaBAWsqfQYVPeCZ45E1PNRP2b0BkWRq6kO1z4",
    "OMC": "1-blt0rXDehze-Hbpzeswmvr5LrCsUyngHPLn62mHDb8",
    "SC": "1X54eYj5SjLcN_mqDTn67uY8eUsZ9LbAysa6rG911wHg",
    "PS": "1QRfU5gS36sA_P7987UWCY3T-0j_3PdkcwB2Su7nGJz0",
}
SO_GOC_SC = "1rx3GLK0Uv8fS8t0uTVaxJF3gEb-HBKk9CMGYcvhjaDQ"          # `[COPY] Chi phí Service Apero` — nguồn IMPORTRANGE của SC
SO_GOC_PS = "1Z_nVRQwIn088VvZFG96KwCdtqDJix9lUgQ6Jvkxgwgs"          # `[COPY] AperoGroup_Payment` — nguồn IMPORTRANGE của PS
TAB = ("GI", "OMC", "SC", "PS")
TAB_MID3 = {t: f"CFA2 | MID 3 | {t} Platform Data Ledger" for t in TAB}
TAB_GL = "Report I General Ledger"
TAB_NGUON_LOOKER = "Source (Looker)"
TAB_MAPPING = {"GI": "Vendor & Network Mapping", "OMC": "Vendor & Channel Mapping", "SC": "Vendor & Network Mapping", "PS": "Vendor & Network Mapping"}
TAB_IMPORT_GL = "[Import]Report I General Ledger"
#: HD ↔ nhóm — NHÃN ĐO được ở MID3 cột D *(1 giá trị/tab)*; ở đây KHAI TRƯỚC để cổng `mong` bắt lệch.
HD_NHOM = {"GI | Gross Inflow": "GI", "OMC | Online Marketing Cost": "OMC", "SC | Server Cost": "SC", "PS | Profit Share": "PS", "API | API": "API"}
NHAN_METHOD = {"GI Ledger": "GI", "OMC Ledger": "OMC", "SC Ledger": "SC", "PS Ledger": "PS", "API Ledger": "API", "H1000 Ledger": "HR"}
HD_MAC_DINH = frozenset({"OGA | GAC - Other"})           # R3.5
PAY_MAC_DINH = frozenset({"Thanh toán (Regular)"})
PAYEE_MAC_DINH = frozenset({"VD0"})
NHOM_MUC_TIEU = ("GI", "OMC", "SC", "PS", "API")
CHUA_GIA_TRI_BI_AN = "(ẩn — ⛔ trong danh sách trắng)"

#: ⭐ Đ5 — đo 02/12 rồi khai; khác ⇒ ĐỎ cả hai chiều. Mỗi số kèm NHÃN nó đếm gì (Đ4).
MONG: dict[str, Any] = {
    "mid3_dong_chi_tiet": {"GI": 408, "OMC": 890, "SC": 749, "PS": 1215},          # hàng lưới cột A ≠ rỗng và ≠ `TOTAL yyyymm`
    "mid3_dong_total": {"GI": 11, "OMC": 10, "SC": 9, "PS": 9},                    # hàng `TOTAL yyyymm`
    "mid3_co_itl": {"GI": 232, "OMC": 331, "SC": 131, "PS": 146},                  # dòng có ID dạng `ITL#n`
    "gl_dong_co_ngay": 7883,                                                       # hàng GL có ô A
    "gl_method": {"GI Ledger": 378, "OMC Ledger": 637, "SC Ledger": 367, "PS Ledger": 297, "H1000 Ledger": 422, "API Ledger": 0},
    "gl_final_hd": {"GI": 378, "OMC": 637, "SC": 367, "PS": 297, "API": 20},       # dòng GL theo Final HD (cột V)
    "gl_final_hd_mac_dinh": 1383,
    "khoa_noi_dong_B": {"GI": 408, "OMC": 890, "SC": 740, "PS": 1215},             # dòng MID3 có `Diễn giải = H-F-No<L>` (SC: 9 hàng ⛔ F/L ⇒ ⛔ dựng được khoá)
    "khoa_B_du_H_F_L": {"GI": 408, "OMC": 890, "SC": 740, "PS": 1215},             # dòng MID3 có đủ H · F số · L số
    "mid3_o_cong_thuc_A_AD_hang_ge9": {"GI": 0, "OMC": 0, "SC": 0, "PS": 0},       # A:AD là GIÁ TRỊ DÁN
    "mid3_o_importrange": {"GI": 0, "OMC": 0, "SC": 0, "PS": 0},
    "mid3_noi_duoc_gl": {"GI": 232, "OMC": 331, "SC": 131, "PS": 146},             # dòng có ITL#n mà GL có
    "gl_itl_tro_gt1_dong": 0,                                                      # ID phân biệt mà GL có > 1 dòng
    "khoa_noi_payee_bang_vendor": {"GI": 225, "OMC": 327, "SC": 115, "PS": 135},   # dòng nối được có GL!AP = MID3!H
    "r49_vendor_ngoai": {"GI": [], "OMC": [], "SC": [], "PS": []},                 # mã VD ở MID3 ⛔ có trong IX.VEN
    "final_hd_trung_method": {"GI": True, "OMC": True, "SC": True, "PS": True, "API": False},   # Final HD ⇔ `Method`: API không có `API Ledger`
}


# ── đọc SA ──
def _cs():
    sys.path.insert(0, str(ROOT))
    from tools.staging import cred_sheets as cs
    return cs


def _get(path: str, **params: Any) -> Any:
    import requests
    cs = _cs()
    for k in range(6):
        try:
            r = requests.get(cs.api_goc() + path, params=params, headers={"Authorization": "Bearer " + cs.lay_token()}, timeout=420)
        except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectionError):
            time.sleep(3 * (k + 1))
            continue
        if r.status_code in (429, 500, 502, 503):
            time.sleep(5 * (k + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise SystemExit(f"⛔ không đọc được `{path[:60]}` sau 6 lần — phép đo ⛔ có tập ⇒ ĐỎ (Đ5)")


def _vals(sid: str, rng: str, render: str = "UNFORMATTED_VALUE") -> list[list[Any]]:
    return _get(sid + "/values/" + urllib.parse.quote(rng, safe=""), valueRenderOption=render).get("values", [])


def _meta(sid: str) -> list[tuple[str, int, int]]:
    m = _get(sid, fields="sheets.properties(title,gridProperties)")
    return [(s["properties"]["title"], s["properties"]["gridProperties"].get("rowCount", 0), s["properties"]["gridProperties"].get("columnCount", 0))
            for s in m["sheets"]]


def private_key_id() -> str:
    _, info = _cs()._khoa_sa() or (None, None)
    if not info or "private_key_id" not in info:
        raise SystemExit("⛔ thiếu khoá SA (FLS_GSHEETS_SA_JSON_B64) — không băm được ⇒ ĐỎ (Đ5)")
    return info["private_key_id"]


def an_ten_nguoi(t: str) -> str:
    """Tên người nằm trong TIÊU ĐỀ tab/sổ nguồn *(`… (<tên>'s File)` · `MID | Source (<tên>)`)* ⇒ ẩn trước khi in."""
    t = re.sub(r"\([^)]*'s File\)", "(<tên người>)", t)
    t = re.sub(r"(MID \| Source \()(?!AperoGroup_Payment)[^)]*\)", r"\1<tên người>)", t)
    return t


def ten_tab_an(t: str) -> str:
    """Tên tab = `yyyymm` ⇒ in `YYYY-MM (tab yyyymm)` — cổng riêng tư cấm 6 chữ số LIỀN; tên người ⇒ ẩn."""
    t = an_ten_nguoi(t)
    return f"{t[:4]}-{t[4:]} (tab yyyymm)" if re.fullmatch(r"\d{6}", t) else t


def _chia(rows: int, buoc: int) -> list[tuple[int, int]]:
    return [(a, min(a + buoc - 1, rows)) for a in range(1, rows + 1, buoc)]


def doc_tho(cache: pathlib.Path | None = None) -> dict[str, Any]:
    """MỘT lượt đọc SA ⇒ bản thô trong BỘ NHỚ. `cache` *(tuỳ chọn, CHỈ để lặp dev — ở /tmp, chmod 600, ⛔ commit)*."""
    if cache is not None:
        cache.mkdir(parents=True, exist_ok=True)

    def lay(ten: str, f: Callable[[], Any]) -> Any:
        if cache is not None and (cache / f"{ten}.json").exists():
            return json.load((cache / f"{ten}.json").open(encoding="utf-8"))
        v = f()
        if cache is not None:
            p = cache / f"{ten}.json"
            p.write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")
            os.chmod(p, 0o600)
        return v

    tho: dict[str, Any] = {"doc_luc": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    tho["pl_meta"] = lay("pl_meta", lambda: _meta(ID_PL))
    tho["mid3"] = {t: lay(f"mid3_{t}", lambda t=t: {
        "V": _vals(ID_PL, f"'{TAB_MID3[t]}'!A1:AH2100"), "F": _vals(ID_PL, f"'{TAB_MID3[t]}'!A1:AH14", "FORMULA")}) for t in TAB}
    for t in TAB:                                            # công thức TOÀN lưới `A1:BK` — để ĐO "A:AD là giá trị dán", ⛔ khẳng định suông
        tho["mid3"][t]["F_full"] = lay(f"mid3f_{t}", lambda t=t: _vals(ID_PL, f"'{TAB_MID3[t]}'!A1:BK2100", "FORMULA"))

    def gl() -> list[list[Any]]:
        out: list[list[Any]] = []
        for a, b in _chia(21300, 3000):
            if b < 10:
                continue
            out += _vals(ID_PL, f"'{TAB_GL}'!A{max(a, 10)}:AW{b}")
        return out
    tho["gl"] = lay("gl", gl)
    tho["gl_hdr"] = lay("gl_hdr", lambda: {
        "r2": _vals(ID_PL, f"'{TAB_GL}'!CH2:CM2", "FORMULA"), "r7_8": _vals(ID_PL, f"'{TAB_GL}'!CB7:DD8", "FORMULA"),
        "f10": _vals(ID_PL, f"'{TAB_GL}'!CB10:DD10", "FORMULA"), "hdr78": _vals(ID_PL, f"'{TAB_GL}'!A7:AW8", "FORMULA")})
    tho["index"] = lay("index", lambda: _vals(ID_PL, "'Index'!A41:F44", "FORMULA"))

    tho["books"] = {}
    for t in TAB:
        sid = SO_NGUON[t]
        tho["books"][t] = lay(f"book_{t}", lambda t=t, sid=sid: {
            "meta": _meta(sid),
            "src_hdr": _vals(sid, f"'{TAB_NGUON_LOOKER}'!A1:Y1", "FORMULA"),
            "src_f2": _vals(sid, f"'{TAB_NGUON_LOOKER}'!A2:Y2", "FORMULA"),
            "src_net": _vals(sid, f"'{TAB_NGUON_LOOKER}'!I2:J"),
            "map_hdr": _vals(sid, f"'{TAB_MAPPING[t]}'!A3:BZ3", "FORMULA"),
            "imp_filter": _vals(sid, f"'{TAB_IMPORT_GL}'!A4:B4", "FORMULA"),
            "imp_f10": _vals(sid, f"'{TAB_IMPORT_GL}'!AU10:BC10", "FORMULA"),
            "imp_col_a": _vals(sid, f"'{TAB_IMPORT_GL}'!A10:A20000"),
            "imp_ci": _vals(sid, f"'{TAB_IMPORT_GL}'!AU10:AU20000"),
            "cfa1_f10": _vals(sid, "'CFA1 | %s Platform Data Ledger'!R10:R10" % t, "FORMULA"),
        })
    tho["goc_sc"] = lay("goc_sc", lambda: {"meta": _meta(SO_GOC_SC)})
    tho["goc_ps"] = lay("goc_ps", lambda: {"meta": _meta(SO_GOC_PS)})
    src_tab = {"SC": [m[0] for m in tho["books"]["SC"]["meta"] if m[0].startswith("MID | Source")][0],
               "PS": [m[0] for m in tho["books"]["PS"]["meta"] if m[0].startswith("MID | Source")][0]}
    tho["src_tab"] = {t: an_ten_nguoi(n) for t, n in src_tab.items()}
    for t in ("SC", "PS"):
        tho["books"][t]["mid_src"] = lay(f"midsrc_{t}", lambda t=t: {
            "ab": _vals(SO_NGUON[t], f"'{src_tab[t]}'!A1:B30", "FORMULA"), "c2": _vals(SO_NGUON[t], f"'{src_tab[t]}'!C2:C2", "FORMULA")})
    return tho


# ── đo ──
def _ix(c: str) -> int:
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n - 1


def _col(n: int) -> str:
    out = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(65 + r) + out
    return out


def _cell(r: Sequence[Any], c: str) -> Any:
    i = _ix(c)
    return r[i] if len(r) > i else ""


def _num(x: Any) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def tap_chuoi_fixture() -> frozenset[str]:
    """Mọi chuỗi ngắn trong fixture repo — danh sách TRẮNG: mã/nhãn cấu hình đã có trong repo thì ĐƯỢC in *(WO-443 §1.2)*."""
    out: set[str] = set()

    def walk(o: Any) -> None:
        if isinstance(o, str):
            if len(o) < 90:
                out.add(o.strip())
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for p in (ROOT / "tests/fixture").rglob("*.json"):
        try:
            walk(json.loads(p.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            continue
    return frozenset(out)


def doc_ix_ven() -> dict[str, Any]:
    d = json.loads(FIXTURE_IX_VEN.read_text(encoding="utf-8"))

    def v(x: Any) -> Any:
        return x["chu"] if isinstance(x, dict) else x
    ven: dict[str, set[str]] = defaultdict(set)
    net: dict[tuple[str, str], set[str]] = defaultdict(set)
    acc: dict[str, set[str]] = defaultdict(set)
    neta: dict[str, set[str]] = defaultdict(set)
    for r in d["dong"]:
        so = v(r["so"])
        ven[so].add(v(r["vendor"]))
        if r.get("network") is not None:
            net[(so, v(r["vendor"]))].add(v(r["network"]))
            neta[so].add(v(r["network"]))
        if r.get("account") is not None:
            acc[so].add(v(r["account"]))
    return {"ven": dict(ven), "net": dict(net), "acc": dict(acc), "neta": dict(neta), "so_dong": len(d["dong"])}


def hat_day_du(ix: Mapping[str, Any]) -> frozenset[str]:
    """Hạt giống ĐẦY ĐỦ = WO §3 + token trong tên vendor/network của fixture `IX.VEN`."""
    return HAT_GIONG | hat_tu_ten(*[n for so in ix["neta"].values() for n in so], *[v for so in ix["ven"].values() for v in so])


def gl_dong(tho: Mapping[str, Any]) -> list[dict[str, Any]]:
    out = []
    for i, r in enumerate(tho["gl"], 10):
        a = _cell(r, "A")
        if _num(a) is None:
            continue
        itl = _cell(r, "R")
        out.append({
            "hang": i, "ngay": int(a), "thang": thang_cua(a), "ccy": str(_cell(r, "D")), "no": _num(_cell(r, "E")) or 0.0, "co": _num(_cell(r, "F")) or 0.0,
            "tk": str(_cell(r, "G")), "itl": itl if la_itl_id(itl) else None, "hd": str(_cell(r, "V")), "pay": str(_cell(r, "Z")),
            "cdt1": str(_cell(r, "AD")), "svc": thang_cua(_cell(r, "AH")), "payee": str(_cell(r, "AP")), "method": str(_cell(r, "AW")),
            "dien_giai": str(_cell(r, "C")),
        })
    return out


_PAT_TOTAL = re.compile(r"TOTAL ?\d{6}")


def plt_dong(tho: Mapping[str, Any]) -> tuple[dict[str, list[dict[str, Any]]], dict[str, int]]:
    out: dict[str, list[dict[str, Any]]] = {}
    totals: dict[str, int] = {}
    for t in TAB:
        rows = []
        totals[t] = 0
        for i, r in enumerate(tho["mid3"][t]["V"], 1):
            if i < 9:
                continue
            a = _cell(r, "A")
            if str(a).strip() == "":
                continue
            if _PAT_TOTAL.fullmatch(str(a)):
                totals[t] += 1
                continue
            f, l, h, m = _cell(r, "F"), _cell(r, "L"), str(_cell(r, "H")), _cell(r, "M")
            du_khoa = _num(f) is not None and _num(l) is not None and h != ""
            khoa_ok = du_khoa and str(_cell(r, "B")) == f"{h}-{int(f)}-No{int(l)}"
            rows.append({
                "tab": t, "hang": i, "thang": thang_cua(f), "vendor": h, "no": l, "hd": str(_cell(r, "D")), "cdt1": str(_cell(r, "E")),
                "itl_id": m if la_itl_id(m) else None, "itl_loai": "itl" if la_itl_id(m) else ("rong" if str(m).strip() == "" else "khong_tim_thay"),
                "ccy": str(_cell(r, "N")), "pe": _cell(r, "O"), "pm": _cell(r, "P"), "pm_date": _num(_cell(r, "R")), "khoa_ok": khoa_ok, "du_khoa": du_khoa, "khoa_b": str(_cell(r, "B")),
            })
        out[t] = rows
    return out, totals


def nhom_cua(hd: str) -> str:
    if hd in HD_NHOM:
        return HD_NHOM[hd]
    if hd == "":
        return "RONG"
    if hd in HD_MAC_DINH:
        return "MAC_DINH"
    return "KHAC"


def dang_so(a: float) -> str:
    if a != int(a):
        return "le"
    return "tron_trieu" if a % 1_000_000 == 0 else ("tron_nghin" if a % 1000 == 0 else "nguyen")


def dac_trung_bank(g: Mapping[str, Any], bam: Callable[[Any], str], hat: frozenset[str]) -> dict[str, set[str]]:
    """Đặc trưng của dòng ngân hàng — ⛔ `source_loai` *(GL ⛔ có cột Source)*. Giá trị ĐÃ ở dạng ĐƯỢC IN: `tk`/token lạ ⇒ băm."""
    no, co = g["no"], g["co"]
    a = no if no > 0 else co
    day = (_EPOCH + datetime.timedelta(days=g["ngay"])).day
    return {
        "chieu": {"NO" if (no > 0 and co == 0) else ("CO" if (co > 0 and no == 0) else "KHAC")},
        "tien_te": {g["ccy"]},
        "tk": {bam(g["tk"])},
        "dang_so": {dang_so(abs(a))} if a else {"khong"},
        "ngay": {"dau" if day <= 10 else ("giua" if day <= 20 else "cuoi")},
        "tok": {hien_token(t, bam, hat) for t in tap_token(g["dien_giai"])},
    }


def _bang_dem(c: Mapping[Any, int]) -> dict[str, int]:
    return {str(k): v for k, v in sorted(c.items(), key=lambda kv: str(kv[0]))}


def dung_ket_qua(tho: Mapping[str, Any], bam: Callable[[Any], str], wl: frozenset[str], ix: Mapping[str, Any]) -> dict[str, Any]:
    kq: dict[str, Any] = {}
    glr = gl_dong(tho)
    plt, totals = plt_dong(tho)
    hat = hat_day_du(ix)
    kq["hat_giong_n"] = len(hat)
    gl_cnt = Counter(g["itl"] for g in glr if g["itl"])
    gl_by = {g["itl"]: g for g in glr if g["itl"]}

    def in_ra(x: str) -> str:
        return x if x in wl else CHUA_GIA_TRI_BI_AN

    # ── nền PLT ──
    nen = {}
    for t in TAB:
        R = plt[t]
        th = sorted({r["thang"] for r in R if r["thang"]})
        nen[t] = {"chi_tiet": len(R), "total": totals[t], "thang_min": th[0] if th else None, "thang_max": th[-1] if th else None, "so_thang": len(th),
                  "theo_tap": dem_theo_tap(R), "hd": sorted({in_ra(r["hd"]) if r["hd"] in wl else "ẩn" for r in R}), "hd_so_gia_tri": len({r["hd"] for r in R}),
                  "cdt1": sorted({r["cdt1"] if r["cdt1"] in wl else "ẩn" for r in R}), "cdt1_so_gia_tri": len({r["cdt1"] for r in R}),
                  "vendor_phan_biet": len({r["vendor"] for r in R}), "dong_theo_thang": _bang_dem(Counter(r["thang"] for r in R)),
                  "co_itl": sum(1 for r in R if r["itl_id"]), "itl_loai": _bang_dem(Counter(r["itl_loai"] for r in R)),
                  "khoa_B_du": sum(1 for r in R if r["du_khoa"]), "khoa_B_dung": sum(1 for r in R if r["khoa_ok"])}
    kq["nen"] = nen

    # ── nhóm ở GL ──
    meth = Counter(g["method"] for g in glr)
    fh = Counter(nhom_cua(g["hd"]) for g in glr)
    kq["gl"] = {
        "dong_co_ngay": len(glr), "dong_co_itl": sum(1 for g in glr if g["itl"]), "itl_phan_biet": len(gl_cnt),
        "itl_tro_gt1_dong": sum(1 for v in gl_cnt.values() if v > 1),
        "method": {k: meth.get(k, 0) for k in NHAN_METHOD}, "method_khac_so_nhan": sum(1 for k in meth if k not in NHAN_METHOD),
        "method_khac_trong_whitelist": {k: v for k, v in meth.items() if k not in NHAN_METHOD and k in wl},
        "method_khac_dong_ngoai_whitelist": sum(v for k, v in meth.items() if k not in NHAN_METHOD and k not in wl),
        "final_hd": {k: fh.get(k, 0) for k in NHOM_MUC_TIEU}, "final_hd_mac_dinh": fh.get("MAC_DINH", 0), "final_hd_rong": fh.get("RONG", 0),
        "final_hd_khac": fh.get("KHAC", 0),
    }
    cross: dict[str, dict[str, int]] = {}
    for hd, nh in HD_NHOM.items():
        c = Counter(NHAN_METHOD.get(g["method"], "khac") for g in glr if g["hd"] == hd)
        cross[nh] = _bang_dem(c)
    kq["gl"]["final_hd_x_method"] = cross
    ap_nhom = {}
    for nh in NHOM_MUC_TIEU:
        R = [g for g in glr if nhom_cua(g["hd"]) == nh]
        ap_nhom[nh] = {"theo_tap": dem_theo_tap(R), "no": sum(1 for g in R if g["no"] > 0 and g["co"] == 0), "co": sum(1 for g in R if g["co"] > 0 and g["no"] == 0),
                       "payee_la_ma_vd": sum(1 for g in R if _PAT_VD.fullmatch(g["payee"])), "co_itl": sum(1 for g in R if g["itl"]), "dong": len(R)}
    kq["gl"]["nhom"] = ap_nhom

    # ── công thức vùng ALLOCATED STATUS: ô đếm của từng nhóm trỏ danh sách nào ──
    f10 = {}
    row = (tho["gl_hdr"]["f10"] or [[]])[0]
    for ten, c in (("HR", "CD"), ("GI", "CI"), ("OMC", "CN"), ("PS", "CS"), ("API", "CX"), ("SC", "DC")):
        i = _ix(c) - _ix("CB")
        txt = str(row[i]) if len(row) > i else ""
        m = re.search(r"countif\(([^,]+),", txt, re.I)
        f10[ten] = {"o": c + "10", "dem_tren": m.group(1).replace("'", "") if m else "(⛔ có công thức)"}
    r8 = (tho["gl_hdr"]["r7_8"] or [[], []])
    kq["gl"]["vung_allocated_f10"] = f10
    kq["gl"]["vung_allocated_hang2"] = [str(x) for x in ((tho["gl_hdr"]["r2"] or [[]])[0])]
    kq["gl"]["khoi_hang7"] = sorted({str(x) for x in (r8[0] if r8 else []) if str(x) in ("HR", "GI", "OMC", "PS", "API", "SC")})

    # ── R2.15 · phủ ITL ID ──
    allp = [r for t in TAB for r in plt[t]]
    ct = phu_itl_id(allp, gl_cnt)
    kq["r215_tab_thang"] = {f"{k[0]}|{k[1]}": v for k, v in sorted(ct.items(), key=lambda kv: (kv[0][0], str(kv[0][1])))}
    tong_tab = phu_itl_id_tong(allp, gl_cnt)
    kq["r215_tab"] = {t: tong_tab.get(t, {"dong": 0, "co_itl": 0, "noi_duoc": 0, "id_tro_gt1_gl": 0, "id_lap_gt1_plt": 0}) for t in TAB}   # tab RỖNG vẫn có hàng 0 (Đ3)
    lk = []
    for r in allp:
        if r["itl_id"] and r["itl_id"] in gl_by:
            lk.append((r, gl_by[r["itl_id"]]))
    cap = {t: {"noi": 0, "payee_bang_vendor": 0, "svc_bang_F": 0, "hd_bang_D": 0, "method_dung_tab": 0} for t in TAB}
    for r, g in lk:
        c = cap[r["tab"]]
        c["noi"] += 1
        c["payee_bang_vendor"] += g["payee"] == r["vendor"]
        c["svc_bang_F"] += g["svc"] == r["thang"]
        c["hd_bang_D"] += g["hd"] == r["hd"]
        c["method_dung_tab"] += NHAN_METHOD.get(g["method"]) == r["tab"]
    kq["khoa_noi"] = cap
    id_mid3 = {t: {r["itl_id"] for r in plt[t] if r["itl_id"]} for t in TAB}
    kq["gl_nhom_trong_mid3"] = {t: {"dong_gl_nhom": ap_nhom[t]["dong"], "co_dong_mid3": sum(1 for g in glr if nhom_cua(g["hd"]) == t and g["itl"] in id_mid3[t]),
                                    "thieu_o_mid3": sum(1 for g in glr if nhom_cua(g["hd"]) == t and g["itl"] not in id_mid3[t])} for t in TAB}
    ids_nhieu_tab = Counter(r["itl_id"] for r in allp if r["itl_id"])
    kq["r215_id_lap_giua_tab"] = sum(1 for k, v in ids_nhieu_tab.items() if v > 1)
    # VLOOKUP lấy dòng ĐẦU ⇒ khoá lặp có thể trỏ nhầm: (1) khoá `B` lặp ở MID3 (2) Diễn giải lặp ở GL *(orchestrator hỏi 02/12)*
    kt = {}
    for t in TAB:
        c = Counter(r["khoa_b"] for r in plt[t] if r["du_khoa"])
        lap = {k for k, v in c.items() if v > 1}
        kt[t] = {"khoa_phan_biet": len(c), "khoa_lap_gt1_dong": len(lap), "dong_trong_khoa_lap": sum(c[k] for k in lap),
                 "dong_co_itl_trong_khoa_lap": sum(1 for r in plt[t] if r["du_khoa"] and r["khoa_b"] in lap and r["itl_id"])}
    kq["khoa_trung_mid3"] = kt
    dg = Counter(g["dien_giai"].strip() for g in glr if g["dien_giai"].strip())
    nhom_dg = {k for k, v in dg.items() if v > 1}
    kq["dien_giai_gl_trung"] = {
        "dong_co_dien_giai": sum(dg.values()), "nhom_trung": len(nhom_dg), "dong_trong_nhom_trung": sum(dg[k] for k in nhom_dg),
        "mid3_dong_noi_vao_nhom_trung": {t: sum(1 for r in plt[t] if r["itl_id"] in gl_by and gl_by[r["itl_id"]]["dien_giai"].strip() in nhom_dg) for t in TAB}}
    # cặp tiền / ngày
    pair = {t: {"cung_tien_te": 0, "khac_tien_te": 0, "tien_bang": 0, "tien_lech": 0, "ngay": Counter()} for t in TAB}
    for r, g in lk:
        p = pair[r["tab"]]
        pm = _num(r["pm"])
        a = g["no"] if g["no"] > 0 else g["co"]
        if g["ccy"] == r["ccy"] and pm is not None:
            p["cung_tien_te"] += 1
            if abs(abs(a) - abs(pm)) <= 0.01:
                p["tien_bang"] += 1
            else:
                p["tien_lech"] += 1
        else:
            p["khac_tien_te"] += 1
        d = abs(g["ngay"] - r["pm_date"]) if r["pm_date"] is not None else None
        p["ngay"]["khong_co" if d is None else ("0" if d < 1 else ("1-3" if d <= 3 else ("4-7" if d <= 7 else ">7")))] += 1
    kq["cap_tien_ngay"] = {t: {**{k: v for k, v in p.items() if k != "ngay"}, "ngay": _bang_dem(p["ngay"])} for t, p in pair.items()}

    # ── R3.7 · quy nạp rule: đặc trưng ngân hàng ⇒ nhóm / vendor ──
    bam_cache: dict[int, dict[str, set[str]]] = {}
    ban_ghi_tab, loai = [], Counter()
    for g in glr:
        n = nhom_cua(g["hd"])
        if n in ("MAC_DINH", "RONG"):
            loai[n] += 1
            continue
        ban_ghi_tab.append({"id": g["hang"], "thang": g["thang"], "nhan": n, "dac_trung": dac_trung_bank(g, bam, hat)})
    rules_tab = quy_nap(ban_ghi_tab, list(NHOM_MUC_TIEU), tien_to_ma="PLT-TAB", toi_da_atom=250)
    for r in rules_tab:
        r["dich"] = "plt_tab"
    ban_ghi_ven, loai_ven = [], Counter()
    for g in glr:
        n = nhom_cua(g["hd"])
        if n in ("GI", "OMC", "SC", "PS") and g["payee"] in PAYEE_MAC_DINH:
            loai_ven["MAC_DINH_VD0"] += 1                       # R3.5: `VD0` là giá trị "Input here", loại khỏi tập học
            continue
        if n in ("GI", "OMC", "SC", "PS") and _PAT_VD.fullmatch(g["payee"]):
            ban_ghi_ven.append({"id": g["hang"], "thang": g["thang"], "nhan": g["payee"], "dac_trung": dac_trung_bank(g, bam, hat)})
    dem_ven = Counter(b["nhan"] for b in ban_ghi_ven if tap_cua(b["thang"]) == "HOC")
    muc_ven = sorted(v for v, c in dem_ven.items() if c >= NGUONG_HO_TRO)
    rules_ven = quy_nap(ban_ghi_ven, muc_ven, tien_to_ma="PLT-VEN", toi_da_atom=200)
    for r in rules_ven:
        r["dich"] = "plt_vendor"
    ket_t = Counter((r["nhan"], r["ket"]) for r in rules_tab)
    kq["r37"] = {
        "tab": {"bo_loai": _bang_dem(loai), "dem_theo_tap": dem_theo_tap(ban_ghi_tab),
                "theo_nhan": {L: {"rule": sum(v for (n, k), v in ket_t.items() if n == L),
                                  "du_dieu_kien": ket_t.get((L, "DU_DIEU_KIEN"), 0), "chua_kiem_duoc": ket_t.get((L, "CHUA_KIEM_DUOC"), 0), "truot": ket_t.get((L, "TRUOT"), 0),
                                  "dong_hoc": sum(1 for b in ban_ghi_tab if b["nhan"] == L and tap_cua(b["thang"]) == "HOC"),
                                  "phu_giu": do_phu(rules_tab, ban_ghi_tab, L, tap="GIU"), "phu_them": do_phu(rules_tab, ban_ghi_tab, L, tap="THEM")}
                              for L in NHOM_MUC_TIEU}},
        "vendor": {"bo_loai": _bang_dem(loai_ven), "dem_theo_tap": dem_theo_tap(ban_ghi_ven), "so_vendor": len({b["nhan"] for b in ban_ghi_ven}), "so_vendor_du_hoc": len(muc_ven),
                   "ket": _bang_dem(Counter(r["ket"] for r in rules_ven)),
                   "phu_giu": {"tong": sum(1 for b in ban_ghi_ven if tap_cua(b["thang"]) == "GIU"),
                               "phu": sum(do_phu(rules_ven, ban_ghi_ven, L, tap="GIU")["phu"] for L in muc_ven)},
                   "phu_them": {"tong": sum(1 for b in ban_ghi_ven if tap_cua(b["thang"]) == "THEM"),
                                "phu": sum(do_phu(rules_ven, ban_ghi_ven, L, tap="THEM")["phu"] for L in muc_ven)}},
    }
    kq["_rules"] = rules_tab + rules_ven
    # hạt giống có phủ (đếm DÒNG ngân hàng có token ấy) · thông tin token BĂM dùng trong rule *(⛔ in chữ)*
    phu_hat: Counter = Counter()
    info_bam: dict[str, dict[str, Any]] = {}
    for g in glr:
        n = nhom_cua(g["hd"])
        if n in ("MAC_DINH", "RONG"):
            continue
        for t in tap_token(g["dien_giai"]):
            h = hien_token(t, bam, hat)
            if h == t:
                phu_hat[t] += 1
            else:
                i = info_bam.setdefault(h, {"do_dai": len(t), "bigram": " " in t, "so_dong": 0, "tk": set()})
                i["so_dong"] += 1
                i["tk"].add(g["tk"])
    kq["hat_phu"] = {k: v for k, v in sorted(phu_hat.items(), key=lambda kv: (-kv[1], kv[0]))}
    dung_trong_rule = {d["gia_tri"] for r in kq["_rules"] for d in r["dieu_kien"] if d["dac_trung"] == "tok" and str(d["gia_tri"]).startswith("h:")}
    kq["tok_bam_trong_rule"] = {h: {"do_dai_chu": info_bam[h]["do_dai"], "bigram": info_bam[h]["bigram"], "so_dong": info_bam[h]["so_dong"],
                                    "so_tai_khoan": len(info_bam[h]["tk"])} for h in sorted(dung_trong_rule) if h in info_bam}
    # network: duy nhất theo (so, vendor)?
    so_ven_net = {k: len(v) for k, v in ix["net"].items()}
    kq["r37"]["network"] = {"so_ven_co_net": len(so_ven_net), "dung_1_network": sum(1 for v in so_ven_net.values() if v == 1),
                            "nhieu_network": sum(1 for v in so_ven_net.values() if v > 1)}

    # ── R3.8 · độ thuần vendor ⇒ giá trị *(vendor = ID Payee Final của dòng GL thuộc 4 nhóm; tháng = svc_start Final)* ──
    nhom4 = [g for g in glr if nhom_cua(g["hd"]) in ("GI", "OMC", "SC", "PS") and _PAT_VD.fullmatch(g["payee"]) and g["payee"] not in PAYEE_MAC_DINH]
    kq["r38"] = {
        "dong": len(nhom4), "vendor_phan_biet": len({g["payee"] for g in nhom4}),
        "vendor_hd": do_thuan([(g["payee"], g["svc"], g["hd"]) for g in nhom4], mac_dinh=HD_MAC_DINH),
        "vendor_loai_gd": do_thuan([(g["payee"], g["svc"], g["pay"]) for g in nhom4], mac_dinh=PAY_MAC_DINH),
        "vendor_cdt1": do_thuan([(g["payee"], g["svc"], g["cdt1"]) for g in nhom4], mac_dinh=frozenset({"SHQ2 | Headquarters2"})),
        "vendor_payee_bam": do_thuan([(g["payee"], g["svc"], bam(g["payee"])) for g in nhom4], mac_dinh=frozenset({bam("VD0")})),
        "vendor_nhieu_nhom": sum(1 for v, s in _nhom_cua_vendor(nhom4).items() if len(s) > 1),
        "dong_svc_ngoai_vung": sum(1 for g in nhom4 if tap_cua(g["svc"]) is None),
    }
    # ── R3.9 ──
    rows39 = []
    for r in allp:
        g = gl_by.get(r["itl_id"]) if r["itl_id"] else None
        ch = None
        if g:
            ch = "NO" if (g["no"] > 0 and g["co"] == 0) else ("CO" if (g["co"] > 0 and g["no"] == 0) else "KHAC")
        rows39.append({"tab": r["tab"], "chieu": ch, "pe": r["pe"], "pm": r["pm"]})
    b39 = bang_chieu_dau(rows39)
    kq["r39"] = {"|".join(k): v for k, v in sorted(b39.items())}
    kq["r39_gl_chieu_theo_nhom"] = {nh: {"no": ap_nhom[nh]["no"], "co": ap_nhom[nh]["co"], "dong": ap_nhom[nh]["dong"]} for nh in NHOM_MUC_TIEU}

    # ── R4.9 ──
    ven_plt = {t: [r["vendor"] for r in plt[t]] for t in TAB}
    r49 = vendor_ngoai_ix_ven(ven_plt, ix["ven"])
    kq["r49_vendor"] = r49
    ven_gl = {t: [g["payee"] for g in glr if nhom_cua(g["hd"]) == t and g["payee"] not in PAYEE_MAC_DINH] for t in TAB}
    r49gl = vendor_ngoai_ix_ven(ven_gl, ix["ven"])
    for t in TAB:
        ngoai = set(r49gl[t]["ngoai"])
        r49gl[t]["dong_gl_ngoai"] = sum(1 for g in glr if nhom_cua(g["hd"]) == t and g["payee"] in ngoai)
        r49gl[t]["dong_gl_payee_khong_phai_vd"] = sum(1 for g in glr if nhom_cua(g["hd"]) == t and g["payee"] not in PAYEE_MAC_DINH and not _PAT_VD.fullmatch(g["payee"]))
    kq["r49_gl"] = r49gl
    src = {}
    for t in TAB:
        pairs = tho["books"][t]["src_net"]
        net = Counter(str(_cell(r, "A")) for r in pairs if str(_cell(r, "A")).strip() != "")
        acc = Counter(str(_cell(r, "B")) for r in pairs if str(_cell(r, "B")).strip() != "")
        nt = ix["neta"].get(t, set())
        ac = ix["acc"].get(t, set())
        src[t] = {"dong_co_net": sum(net.values()), "net_phan_biet": len(net),
                  "fixture_co_ten_net": bool(nt),                 # SC/PS: fixture CỐ Ý ⛔ mang network (ghi chú khuôn ix_ven) ⇒ ⛔ so được
                  "net_ngoai_fixture_so_gia_tri": (sum(1 for k in net if k not in nt) if nt else None),
                  "net_ngoai_fixture_so_dong": (sum(v for k, v in net.items() if k not in nt) if nt else None),
                  "acc_phan_biet": len(acc), "fixture_co_ten_acc": bool(ac),
                  "acc_ngoai_fixture_so_gia_tri": (sum(1 for k in acc if k not in ac) if ac else None),
                  "acc_ngoai_fixture_so_dong": (sum(v for k, v in acc.items() if k not in ac) if ac else None)}
    kq["r49_nguon"] = src
    kq["ix_ven"] = {"so_dong": ix["so_dong"], "vendor": {k: len(v) for k, v in sorted(ix["ven"].items())}}
    ct = {}
    for t in TAB:
        o_ad = o_ae = o_ir = 0
        cot_ae: set[str] = set()
        for i, r in enumerate(tho["mid3"][t]["F_full"], 1):
            if i < 9:
                continue
            for j, c in enumerate(r):
                if isinstance(c, str) and c.startswith("="):
                    if j <= _ix("AD"):
                        o_ad += 1
                    else:
                        o_ae += 1
                        cot_ae.add(_col(j))
                    o_ir += "IMPORTRANGE" in c.upper()
        ct[t] = {"o_cong_thuc_A_AD_hang_ge9": o_ad, "o_cong_thuc_ngoai_AD_hang_ge9": o_ae, "cot_cong_thuc_ngoai_AD": sorted(cot_ae, key=_ix), "o_importrange": o_ir}
    kq["mid3_cong_thuc"] = ct
    kq["quet_tu"] = _quet_tu(tho)
    kq["sc_server_cot_D"] = sum(1 for i, r in enumerate(tho["mid3"]["SC"]["V"], 1) if i >= 9 and re.search(r"\bserver\b", str(_cell(r, "D")), re.I))
    kq["nguon"] = _nguon(tho)
    return kq


def _nhom_cua_vendor(rows: Iterable[Mapping[str, Any]]) -> dict[str, set[str]]:
    d: dict[str, set[str]] = defaultdict(set)
    for g in rows:
        d[g["payee"]].add(nhom_cua(g["hd"]))
    return d


def _quet_tu(tho: Mapping[str, Any]) -> dict[str, Any]:
    """Đếm ô chứa TỪ `API` · `PLATFORM` · `SERVER` ở vùng đã đọc — ⛔ in nội dung ô."""
    pat = re.compile(r"\b(API|PLATFORM|SERVER)\b", re.I)
    out: dict[str, Counter] = {}

    def quet(ten: str, grid: Iterable[Sequence[Any]]) -> None:
        c: Counter = Counter()
        for r in grid:
            for x in r:
                if isinstance(x, str):
                    for m in pat.finditer(x):
                        c[m.group(1).upper()] += 1
        out[ten] = c
    for t in TAB:
        quet(f"MID3 {t} (A1:AH2100)", tho["mid3"][t]["V"])
    quet("GL (A10:AW)", tho["gl"])
    quet("GL hàng 2 · 7 · 8 vùng CB:DD", [x for k in ("r2", "r7_8", "f10") for x in tho["gl_hdr"][k]])
    for t in TAB:
        quet(f"{t} · Source (Looker) tiêu đề", tho["books"][t]["src_hdr"])
        quet(f"{t} · tab Mapping hàng 3", tho["books"][t]["map_hdr"])
    return {k: {w: c.get(w, 0) for w in ("API", "PLATFORM", "SERVER")} for k, c in out.items()}


def _nguon(tho: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {"index": [{"tab": str(_cell(r, "C")), "ten_so_nguon": an_ten_nguoi(str(_cell(r, "E")))} for r in tho["index"]]}
    b = {}
    for t in TAB:
        B = tho["books"][t]
        meta = B["meta"]
        thang = sorted(m[0] for m in meta if re.fullmatch(r"\d{6}", m[0]))
        f2 = {}
        for j, c in enumerate(B["src_f2"][0] if B["src_f2"] else []):
            if str(c).startswith("="):
                f2[chr(65 + j)] = an_ten_nguoi(str(c))
        a2 = f2.get("A")
        b[t] = {
            "so_id": SO_NGUON[t], "n_tab": len(meta),
            "tab": [{"ten": ten_tab_an(m[0]), "hang_luoi": m[1], "cot_luoi": m[2]} for m in meta
                    if m[0] in (TAB_NGUON_LOOKER, TAB_MAPPING[t], TAB_IMPORT_GL, "Index") or m[0].startswith(("MID | Source", "CFA1", "CFA2")) or m[0].startswith("[Formula]")],
            "tab_thang": {"so": len(thang), "dau": thang_cua(thang[0]) if thang else None, "cuoi": thang_cua(thang[-1]) if thang else None},
            "looker_tieu_de": [str(x) for x in (B["src_hdr"][0] if B["src_hdr"] else [])],
            "looker_A2": (a2[:240] if a2 else None), "looker_cong_thuc_cot": sorted(f2),
            "mapping_tieu_de_hang3": [" ".join(str(x).split()) for x in (B["map_hdr"][0] if B["map_hdr"] else []) if str(x).strip() and not str(x).startswith("=")],
            "import_bo_loc": [str(x) for x in (B["imp_filter"][0] if B["imp_filter"] else [])],
            "import_AU_BC_hang10": [an_ten_nguoi(str(x))[:200] for x in (B["imp_f10"][0] if B["imp_f10"] else [])],
            "import_dong_co_ngay": sum(1 for r in B["imp_col_a"] if _num(_cell(r, "A")) is not None),
            "import_dong_co_khoa_AU": sum(1 for r in B["imp_ci"] if re.fullmatch(r"VD[0-9]+-[0-9]{6}", str(_cell(r, "A")).strip())),
            "cfa1_R10": (str(B["cfa1_f10"][0][0])[:230] if B["cfa1_f10"] and B["cfa1_f10"][0] else None),
        }
        if "mid_src" in B:
            ab = B["mid_src"]["ab"]
            b[t]["mid_source_vung"] = [str(_cell(r, "B")) for r in ab if str(_cell(r, "A")) == "Zone"]
            b[t]["mid_source_so_tab"] = sum(1 for r in ab if str(_cell(r, "A")) == "Sheet")
            b[t]["mid_source_so_importrange"] = str(B["mid_src"]["c2"][0][0]).upper().count("IMPORTRANGE") if B["mid_src"]["c2"] else 0
            b[t]["mid_source_ten_tab"] = tho["src_tab"][t]
    out["books"] = b
    for k in ("goc_sc", "goc_ps"):
        meta = tho[k]["meta"]
        out[k] = {"n_tab": len(meta), "tab_thang_dang_YYYYMM": sum(1 for m in meta if re.fullmatch(r"\d{6}", m[0])),
                  "tab_Data": sum(1 for m in meta if re.match(r"^\s*Data ?T", m[0])), "tab_Server": sum(1 for m in meta if re.match(r"^\s*(TH CP )?[Ss]erver", m[0])),
                  "tab_Index": sum(1 for m in meta if m[0].startswith("Index")), "tab_ty_le_share": sum(1 for m in meta if "ty le share" in m[0]),
                  "tab_Audit": sum(1 for m in meta if m[0].lstrip().startswith("Chốt Audit"))}
    return out


# ── kiểm `mong` — Đ5: khai trước, NO cả hai chiều ──
def kiem_mong(kq: Mapping[str, Any]) -> list[tuple[str, Any, Any, bool]]:
    g = kq["gl"]
    do = {
        "mid3_dong_chi_tiet": {t: kq["nen"][t]["chi_tiet"] for t in TAB},
        "mid3_dong_total": {t: kq["nen"][t]["total"] for t in TAB},
        "mid3_co_itl": {t: kq["nen"][t]["co_itl"] for t in TAB},
        "gl_dong_co_ngay": g["dong_co_ngay"],
        "gl_method": g["method"],
        "gl_final_hd": g["final_hd"],
        "gl_final_hd_mac_dinh": g["final_hd_mac_dinh"],
        "khoa_noi_dong_B": {t: kq["nen"][t]["khoa_B_dung"] for t in TAB},
        "khoa_B_du_H_F_L": {t: kq["nen"][t]["khoa_B_du"] for t in TAB},
        "mid3_o_cong_thuc_A_AD_hang_ge9": {t: kq["mid3_cong_thuc"][t]["o_cong_thuc_A_AD_hang_ge9"] for t in TAB},
        "mid3_o_importrange": {t: kq["mid3_cong_thuc"][t]["o_importrange"] for t in TAB},
        "mid3_noi_duoc_gl": {t: kq["r215_tab"][t]["noi_duoc"] for t in TAB},
        "gl_itl_tro_gt1_dong": g["itl_tro_gt1_dong"],
        "khoa_noi_payee_bang_vendor": {t: kq["khoa_noi"][t]["payee_bang_vendor"] for t in TAB},
        "r49_vendor_ngoai": {t: kq["r49_vendor"][t]["ngoai"] for t in TAB},
        "final_hd_trung_method": {x: (g["final_hd_x_method"][x].get(x, 0) == g["final_hd"][x] and g["final_hd"][x] > 0) for x in NHOM_MUC_TIEU},
    }
    return [(k, m, do[k], m == do[k]) for k, m in MONG.items()]


# ── dựng báo cáo ──
def fm(x: Any) -> str:
    """Số ≥ 100.000 in có dấu chấm nghìn *(`124.280`)* — cổng riêng tư cấm chuỗi ≥ 6 chữ số LIỀN."""
    return f"{x:,}".replace(",", ".") if isinstance(x, int) and not isinstance(x, bool) and abs(x) >= 100000 else str(x)


def esc(x: Any) -> str:
    return fm(x).replace("|", "\\|").replace("\n", " ")


def bang(tieu_de: Sequence[str], hang: Iterable[Sequence[Any]]) -> str:
    L = ["| " + " | ".join(esc(h) for h in tieu_de) + " |", "|" + "|".join("---" for _ in tieu_de) + "|"]
    for r in hang:
        L.append("| " + " | ".join(esc(c) for c in r) + " |")
    return "\n".join(L)


def _khop(a: Any, b: Any) -> str:
    return "khớp" if a == b else f"**LỆCH** (mong {a})"


def _rule_txt(r: Mapping[str, Any]) -> str:
    return " ∧ ".join(f"`{d['dac_trung']}={d['gia_tri']}`" for d in r["dieu_kien"])


def ve_md(kq: Mapping[str, Any], rules: Sequence[Mapping[str, Any]], bam_kiem: str, doc_luc: str) -> str:
    n, g = kq["nen"], kq["gl"]
    L: list[str] = []
    A = L.append
    A("# KT2 · PLT — khai thác rule bằng SA (`WO-443` M2 · `BG-445`)")
    A("")
    A(f"> **Dòng băm chéo** `bam(\"FLS-KIEM-BAM\")` = `{bam_kiem}` *(WO-443 §2 — ba phiên PHẢI cùng giá trị; orchestrator so)*.")
    A(f"> **Đọc lúc** {doc_luc} · khoá SA chỉ-đọc · ⛔ giá trị ô / Σ tiền / Số CT / nguyên văn Diễn giải / số TK / tên người / email trong báo cáo này — chỉ tên cột · tên tab · chữ công thức · số đếm · mã cấu hình có trong fixture · từ hạt giống · giá trị băm.")
    A("> Báo cáo do `python tools/khai_thac_rule/kt2_plt.py` sinh; `--kiem` đọc lại và so với tệp này *(khác ⇒ mã thoát ≠ 0)*. Rule ứng viên máy đọc: `docs/ITL/02_BA/khai_thac_rule/ung_vien_kt2.json`.")
    A("> ⛔ Đây là phép ĐO — ⛔ bật rule nào, ⛔ sửa `fls/`, ⛔ ghi kho. Chủ duyệt từng rule sau.")
    A("")
    # ── 0
    A("## 0 · Hai câu chủ chưa có đáp án — trả lời bằng bằng chứng")
    A("")
    A("**(a) \"Bộ thống kê để mapping\" của PLT là sheet nào?** — *có hai ứng viên, bằng chứng ngang nhau về tên gọi; ⛔ kết luận hộ chủ* (§1.4):")
    A("1. tab **`Source (Looker)`** của từng sổ nguồn = xuất BI thô *(date · pnl · category · partner · network/channel/provider · USD · VND…)* — \"thống kê\" theo nghĩa số liệu Looker;")
    A("2. tab **`Vendor & Network Mapping`** *(OMC: `Vendor & Channel Mapping`)* = bảng tra *(Network/Provider → No Transactions Per Vendor → Vendor → % → Cash In Flow Time → pnl → CDT1)* — nguồn của fixture `IX.VEN`.")
    A("")
    A("**(b) `GI · OMC · Platform · Server · API` ↔ `GI · OMC · SC · PS`:**")
    A("")
    A(bang(["Tên chủ gọi", "AS-IS (sổ/tab)", "Bằng chứng trong sổ", "Kết"],
           [["GI", "GI", "`Budget Code (HDCode)` của MID3 GI = 1 giá trị `GI | Gross Inflow`; GL: Final HD = đó ⇔ `Method` = `GI Ledger` (%d/%d)" % (g["final_hd_x_method"]["GI"].get("GI", 0), g["final_hd"]["GI"]), "ĐÃ ĐO"],
            ["OMC", "OMC", "MID3 OMC: HD = `OMC | Online Marketing Cost`; Final HD ⇔ `OMC Ledger` (%d/%d)" % (g["final_hd_x_method"]["OMC"].get("OMC", 0), g["final_hd"]["OMC"]), "ĐÃ ĐO"],
            ["Server", "SC", "MID3 SC: HD = `SC | Server Cost`; Final HD ⇔ `SC Ledger` (%d/%d); từ `SERVER` có ở %d ô CỘT D của MID3 SC (cả lưới A1:AH2100: %d ô)" % (g["final_hd_x_method"]["SC"].get("SC", 0), g["final_hd"]["SC"], kq["sc_server_cot_D"], kq["quet_tu"]["MID3 SC (A1:AH2100)"]["SERVER"]), "ĐÃ ĐO"],
            ["Profit Share", "PS", "**Chủ xác nhận 02/12 (QC-5): \"PS là profit share\"** — khớp HD `PS | Profit Share` ở MID3 PS và Final HD ⇔ `PS Ledger` (%d/%d)" % (g["final_hd_x_method"]["PS"].get("PS", 0), g["final_hd"]["PS"]), "CHỦ CHỐT + ĐÃ ĐO"],
            ["Platform", "(⛔ có HD/tab tên Platform)", "⛔ có chữ `Platform` trong HD nào của 4 tab *(PS đã được chủ gọi Profit Share ⇒ Platform ⛔ phải PS)*. Chữ `Platform` chỉ có ở hậu tố TÊN TAB `… Platform Data Ledger` (cả 4 tab) và ở tên sổ nguồn ở GL hàng 8 (%d ô vùng CB:DD)" % kq["quet_tu"]["GL hàng 2 · 7 · 8 vùng CB:DD"]["PLATFORM"], "**CHƯA ĐO ĐƯỢC — hỏi chủ**"],
            ["API", "(không có tab MID3)", "GL có khối `API` ở vùng ALLOCATED STATUS (hàng 2 · hàng 7) và HD `API | API` có trong fixture; Final HD = `API | API` ở **%d** dòng GL; `Method` = `API Ledger` ở **%d** dòng; ⛔ tab `… API Platform Data Ledger` · ⛔ sổ nguồn `API …` trong Drive của SA" % (g["final_hd"]["API"], g["method"]["API Ledger"]), "API = NHÓM CÓ KHAI nhưng chưa có sổ PLT (nguồn thứ 5 **chưa có** ở bản `[COPY]`)"]]))
    A("")
    A("Sổ P&L khai **6 nhóm** ở vùng ALLOCATED STATUS của tab `Report I General Ledger`: " + " · ".join("`%s`" % x for x in g["vung_allocated_hang2"]) + " *(hàng 2, CH:CM)* — gồm `HR` (H1000) và `API`; 4 nhóm còn lại = bốn tab MID3.")
    A("")
    # ── 1
    A("## 1 · Nguồn gốc *(§6.1)*")
    A("")
    A("### 1.1 Chuỗi dẫn xuất — đọc CHỮ CÔNG THỨC")
    A("")
    A("Tab `CFA2 | MID 3 | {GI,OMC,SC,PS} Platform Data Ledger` của sổ P&L `%s` — đọc `FORMULA` toàn lưới `A1:BK`, đếm ô bắt đầu bằng `=` ở HÀNG ≥ 9 *(hàng 1–8 là tiêu đề/đánh số)*:" % ID_PL)
    A("")
    A(bang(["Tab", "Ô công thức ở cột `A:AD`", "Ô công thức ngoài `A:AD`", "Cột có công thức ngoài `A:AD`", "Ô chứa `IMPORTRANGE`"],
           [[t, kq["mid3_cong_thuc"][t]["o_cong_thuc_A_AD_hang_ge9"], kq["mid3_cong_thuc"][t]["o_cong_thuc_ngoai_AD_hang_ge9"], ", ".join(kq["mid3_cong_thuc"][t]["cot_cong_thuc_ngoai_AD"]), kq["mid3_cong_thuc"][t]["o_importrange"]] for t in TAB]))
    A("")
    A("⇒ cột `A:AD` của MID3 là **GIÁ TRỊ DÁN** *(0 ô công thức ở hàng dữ liệu)*; công thức chỉ ở vùng kiểm *(CHECK ALLOCATE · tra `Vendor & {Network|Channel} Mapping`)*. MID3 ⛔ có tham chiếu ngược ⇒ nguồn phải lần qua **tên sổ ghi ở tab `Index` (hàng 41–44)**:")
    A("")
    A(bang(["Tab ở `Index`", "Tên sổ nguồn ghi ở cột E"], [[r["tab"], r["ten_so_nguon"]] for r in kq["nguon"]["index"]]))
    A("")
    A("Bốn sổ này đều là bản `[COPY]` **SA đọc được** *(tìm bằng Drive `files.list` metadata)*; id + chuỗi trong từng sổ:")
    A("")
    for t in TAB:
        b = kq["nguon"]["books"][t]
        A(f"#### 1.1.{TAB.index(t) + 1} · {t} — sổ `{b['so_id']}` ({b['n_tab']} tab)")
        A("")
        A(bang(["Tab", "Hàng lưới", "Cột lưới"], [[x["ten"], x["hang_luoi"], x["cot_luoi"]] for x in b["tab"]]))
        A("")
        A(f"- **Tab tháng `yyyymm`**: {b['tab_thang']['so']} tab" + (f" ({b['tab_thang']['dau']} … {b['tab_thang']['cuoi']})" if b['tab_thang']['so'] else "") + " *(đếm tên tab khớp `^\\d{6}$`)*.")
        A(f"- **`Source (Looker)` hàng 1 ({len(b['looker_tieu_de'])} cột có tên)**: " + " · ".join(f"`{x}`" for x in b["looker_tieu_de"]))
        if b["looker_A2"]:
            A(f"- **`Source (Looker)!A2`** = công thức *(cột A là công thức)*: `{esc(b['looker_A2'])}`")
        else:
            A(f"- **`Source (Looker)`** hàng 2 cột `A` là HẰNG *(dán xuất Looker)*; công thức ở cột: " + ", ".join(b["looker_cong_thuc_cot"]))
        if "mid_source_ten_tab" in b:
            A(f"- Tab trung gian **`{b['mid_source_ten_tab']}`**: {b['mid_source_so_importrange']} lời gọi `IMPORTRANGE` ở `C2` · vùng `{', '.join(b['mid_source_vung'])}` · {b['mid_source_so_tab']} tab nguồn liệt kê ở cột `B`.")
        A(f"- **Tab Mapping `{TAB_MAPPING[t]}` hàng 3** (tên cột có chữ): " + " · ".join(f"`{x}`" for x in b["mapping_tieu_de_hang3"]))
        A(f"- **`[Import]Report I General Ledger`**: bộ lọc `{' = '.join(b['import_bo_loc'])}` *(A4:B4)*; {b['import_dong_co_ngay']} dòng có ngày ở cột A; {b['import_dong_co_khoa_AU']} dòng có khoá `VD…-yyyymm` ở `AU`. Công thức `AU…BC` hàng 10: " + " ; ".join(f"`{esc(x)}`" for x in b["import_AU_BC_hang10"][:9]))
        A(f"- **`CFA1 | {t} Platform Data Ledger!R10`** (ITL ID): `{esc(b['cfa1_R10'])}`")
        A("")
    A("### 1.2 Hai sổ nguồn của SC · PS *(IMPORTRANGE)*")
    A("")
    gs, gp = kq["nguon"]["goc_sc"], kq["nguon"]["goc_ps"]
    A(bang(["Sổ", "id", "Số tab", "Tab `yyyymm`", "Tab `Data T…`", "Tab `Server …`", "Tab `Index…`", "Tab `Chốt Audit…`", "Tab `ty le share`"],
           [["`Chi phí Service Apero` (nguồn SC)", SO_GOC_SC, gs["n_tab"], gs["tab_thang_dang_YYYYMM"], gs["tab_Data"], gs["tab_Server"], gs["tab_Index"], gs["tab_Audit"], gs["tab_ty_le_share"]],
            ["`AperoGroup_Payment` (nguồn PS)", SO_GOC_PS, gp["n_tab"], gp["tab_thang_dang_YYYYMM"], gp["tab_Data"], gp["tab_Server"], gp["tab_Index"], gp["tab_Audit"], gp["tab_ty_le_share"]]]))
    A("")
    A("GI · OMC: ⛔ có sổ nguồn thứ hai — nguồn là **tab tháng dán xuất Looker** ngay trong sổ GI/OMC *(OMC: `Source (Looker)!A2` = `QUERY` gộp các tab tháng)*.")
    A("")
    A("### 1.3 Cách ITL ID được gán *(đã đo — nguồn của §3)*")
    A("")
    A("`MID3` cột `B` *(Diễn giải)* **= `<ID Payee>-<yyyymm>-No<n>`** trên **mọi** dòng có đủ `H` · `F` · `L` *(`H`=Mã đối tác · `F`=tháng · `L`=No Transactions Per Vendor; số dòng đủ khoá / số dòng đúng — bảng ở §3, cột \"Dòng đủ\" · \"có `B` =\")*. `CFA1!R` = `VLOOKUP(khoá, {Import!AY, Import!R})`; `Import!AU` = `AP & \"-\" & AH` *(= **Final ID Payee & \"-\" & Final thời điểm bắt đầu DV** của dòng ngân hàng)*, `AX` = thứ tự trong cùng khoá, `AY` = `AU & \"-No\" & AX`. ⇒ **ITL ID của PLT KHÔNG ghép bằng tiền/ngày; nó ghép bằng `ID Payee` + tháng dịch vụ + số thứ tự** — cả hai vế do kế toán điền ở khối Manual input của `ITL Ledge`. *(R2.15)*")
    A("")
    A("### 1.4 Ứng viên \"bộ thống kê để mapping\"")
    A("")
    A(bang(["Ứng viên", "Bằng chứng (tên tab · tiêu đề · công thức)", "Sức mạnh"],
           [["`Source (Looker)` (4 sổ)", "Tiêu đề: `date · pnl · category · partner · … · USD · VND · VND_ex · MID …`; GI `Source (Looker)` %s hàng lưới, OMC %s; `CFA1!E` = `SUMIFS('Source (Looker)'!K …)` (PE theo CDT1)" % (
                fm([x["hang_luoi"] for x in kq["nguon"]["books"]["GI"]["tab"] if x["ten"] == TAB_NGUON_LOOKER][0]), fm([x["hang_luoi"] for x in kq["nguon"]["books"]["OMC"]["tab"] if x["ten"] == TAB_NGUON_LOOKER][0])), "Mạnh về chữ \"thống kê/Looker\" (BI); ⛔ phải chỗ gán vendor"],
            ["`Vendor & Network Mapping` / `Vendor & Channel Mapping` (4 sổ)", "Tên có chữ `Mapping`; `Vlookup Table` ở hàng 1; `CFA1!E` VLOOKUP vào cột `N:O` · `N:Q` của nó; là nguồn của fixture `IX.VEN` (%d dòng)" % kq["ix_ven"]["so_dong"], "Mạnh về chữ \"mapping\"; ⛔ phải số liệu thống kê"],
            ["`[Import]Report I General Ledger` (4 sổ)", "Có `Filter = <HD>` + cột `Vendor Transactions` · `PE Amount` · `PM Amount` · `Diff` · `MID 4 | Name of Vendor` — bảng đối chiếu **PE (thống kê) ↔ PM (ngân hàng)** theo vendor-tháng", "Yếu — ⛔ gọi là thống kê/mapping, nhưng là nơi so PE ↔ PM"]]))
    A("")
    A("⇒ **Khuyến nghị**: hỏi chủ chọn 1 trong 2 dòng đầu. Cả hai đã đo ở bảng trên; ⛔ kết luận khi chỉ có bằng chứng tên gọi.")
    A("")
    # ── 2
    A("## 2 · Tên nhóm *(§6.2)*")
    A("")
    A(bang(["Tab MID3", "Hàng chi tiết (cột A ≠ rỗng, ≠ `TOTAL`)", "Hàng `TOTAL yyyymm`", "HD (cột D) — số giá trị khác nhau", "HD (in nếu có trong fixture)", "CDT1 (cột E) — số giá trị", "CDT1"],
           [[t, n[t]["chi_tiet"], n[t]["total"], n[t]["hd_so_gia_tri"], ", ".join(n[t]["hd"]), n[t]["cdt1_so_gia_tri"], ", ".join(n[t]["cdt1"])] for t in TAB]))
    A("")
    A("Số dòng GL *(7.883 dòng có ngày ở tab `Report I General Ledger`)* theo **`Method` (AW)** và theo **Final HD (V)** — số đếm = DÒNG GL:")
    A("")
    A(bang(["Nhóm", "Final HD (V) = HD nhóm", "`Method` (AW) = `<nhóm> Ledger`", "Dòng có Final HD = nhóm mà `Method` ≠ nhóm", "Chiều Nợ (E>0, F=0)", "Chiều Có (F>0, E=0)", "ID Payee Final có dạng `VD<số>`"],
           [[x, g["final_hd"][x], g["method"].get(x + " Ledger", "—"), sum(v for k, v in g["final_hd_x_method"][x].items() if k != x), g["nhom"][x]["no"], g["nhom"][x]["co"], g["nhom"][x]["payee_la_ma_vd"]] for x in NHOM_MUC_TIEU]))
    A("")
    A(f"- `Method` khác: {g['method_khac_so_nhan']} nhãn khác — trong danh sách trắng repo: " + ", ".join(f"`{k}` {v}" for k, v in g["method_khac_trong_whitelist"].items()) + f"; còn {g['method_khac_dong_ngoai_whitelist']} dòng nhãn ngoài danh sách trắng *(⛔ in)*; `H1000 Ledger` {g['method']['H1000 Ledger']}.")
    A(f"- Final HD = mặc định R3.5 `OGA | GAC - Other`: **{g['final_hd_mac_dinh']}** dòng · rỗng **{g['final_hd_rong']}** · HD khác ngoài 5 nhóm **{g['final_hd_khac']}** dòng.")
    A("- **Đếm chữ `API`/`PLATFORM`/`SERVER` ở vùng đã đọc** *(đếm Ô chứa từ nguyên; ⛔ in nội dung)*:")
    A("")
    A(bang(["Vùng", "API", "PLATFORM", "SERVER"], [[k, v["API"], v["PLATFORM"], v["SERVER"]] for k, v in kq["quet_tu"].items()]))
    A("")
    A("*Ghi chú: ô `API`/`SERVER` ở GL gồm cả ô HD (`SC | Server Cost`, `API | API`) lẫn Diễn giải ngân hàng; ⛔ coi là bằng chứng nhóm.*")
    A("")
    A("**AS-IS lệch — công thức vùng ALLOCATED STATUS** *(đọc `FORMULA` hàng 10, cột đếm của từng nhóm: nó `COUNTIF` vào danh sách nào)*:")
    A("")
    A(bang(["Nhóm", "Ô", "`COUNTIF` đếm trên"], [[k, v["o"], v["dem_tren"]] for k, v in g["vung_allocated_f10"].items()]))
    A("")
    A("⇒ `PS` và `API` đếm \"Đã/Cần được Allocate\" trên **danh sách của OMC** (`$CK$10:$CK`) thay vì danh sách của chính nhóm — lỗi AS-IS *(⛔ chép — R4)*.")
    A("")
    # ── 3
    A("## 3 · R2.15 — dòng PLT nối về ngân hàng qua `ITL ID` *(§6.3)*")
    A("")
    A("`mong` *(WO §6.3 / R2.15 \"⚠ độ phủ chưa đo\")*: mỗi dòng có `ITL#n` nối được 1 dòng GL; ⛔ ID lặp ở 2 dòng PLT; ⛔ ID trỏ > 1 dòng GL. Số đếm = DÒNG PLT (tab × tháng `F`); `id…` = ID phân biệt.")
    A("")
    tot = kq["r215_tab"]
    A(bang(["Tab", "Dòng PLT", "Dòng có `ITL#n`", "…nối được GL", "Dòng `Ko tìm thấy`", "Dòng ITL rỗng", "ID trỏ >1 dòng GL", "ID lặp >1 dòng PLT", "Dòng đủ `H`·`F`·`L`", "…có `B` = `H-F-No<L>`"],
           [[t, tot[t]["dong"], tot[t]["co_itl"], tot[t]["noi_duoc"], n[t]["itl_loai"].get("khong_tim_thay", 0), n[t]["itl_loai"].get("rong", 0), tot[t]["id_tro_gt1_gl"], tot[t]["id_lap_gt1_plt"], n[t]["khoa_B_du"], n[t]["khoa_B_dung"]] for t in TAB]))
    A("")
    A(f"GL: {g['dong_co_ngay']} dòng có ngày · {g['dong_co_itl']} dòng có `ITL#n` · {g['itl_phan_biet']} ID phân biệt · **{g['itl_tro_gt1_dong']}** ID trỏ >1 dòng GL · ID lặp giữa HAI tab PLT: **{kq['r215_id_lap_giua_tab']}**.")
    A("")
    A("Khớp khoá nối *(trên dòng PLT nối được GL)* — đếm DÒNG:")
    A("")
    A(bang(["Tab", "Nối được", "ID Payee Final (GL AP) = `H`", "Final svc_start (GL AH) = `F`", "Final HD (GL V) = HD của tab", "`Method` = `<tab> Ledger`"],
           [[t, kq["khoa_noi"][t]["noi"], kq["khoa_noi"][t]["payee_bang_vendor"], kq["khoa_noi"][t]["svc_bang_F"], kq["khoa_noi"][t]["hd_bang_D"], kq["khoa_noi"][t]["method_dung_tab"]] for t in TAB]))
    A("")
    A("**Khoá lặp ⇒ `VLOOKUP` lấy dòng ĐẦU ⇒ có thể trỏ nhầm** *(orchestrator hỏi 02/12 theo giả thuyết khoá = Diễn giải; khoá thật đo ở §1.3 là `B` = `<Payee>-<yyyymm>-No<n>`, nên đo CẢ HAI)*:")
    A("")
    A(bang(["Tab", "Khoá `B` phân biệt", "Khoá `B` lặp > 1 dòng MID3", "Dòng MID3 nằm trong khoá lặp", "…trong đó có ITL ID"],
           [[t, v["khoa_phan_biet"], v["khoa_lap_gt1_dong"], v["dong_trong_khoa_lap"], v["dong_co_itl_trong_khoa_lap"]] for t, v in kq["khoa_trung_mid3"].items()]))
    A("")
    d_ = kq["dien_giai_gl_trung"]
    A(f"Diễn giải ở GL *(đếm theo chuỗi, ⛔ in)*: {d_['dong_co_dien_giai']} dòng có Diễn giải · **{d_['nhom_trung']}** nhóm Diễn giải xuất hiện > 1 dòng · {d_['dong_trong_nhom_trung']} dòng GL nằm trong nhóm trùng · dòng MID3 có ITL ID nối vào dòng GL thuộc nhóm trùng: " + " · ".join(f"{t} **{v}**" for t, v in d_["mid3_dong_noi_vao_nhom_trung"].items()) + ".")
    A("")
    A("Chiều ngược lại — dòng GL thuộc nhóm *(Final HD)* mà MID3 của nhóm **có** / **⛔ có** dòng mang ITL ID đó *(độ phủ của PLT trên phía ngân hàng; đếm DÒNG GL)*:")
    A("")
    A(bang(["Nhóm", "Dòng GL Final HD = nhóm", "…có dòng MID3 cùng ITL ID", "…⛔ có ở MID3"], [[t, v["dong_gl_nhom"], v["co_dong_mid3"], v["thieu_o_mid3"]] for t, v in kq["gl_nhom_trong_mid3"].items()]))
    A("")
    A("Chi tiết tab × tháng *(cột `F` = tháng bắt đầu sử dụng dịch vụ)*:")
    A("")
    A(bang(["Tab", "Tháng", "Dòng", "Có ITL#", "Nối được GL", "ID trỏ >1 GL", "ID lặp >1 PLT"],
           [[k.split("|")[0], k.split("|")[1], v["dong"], v["co_itl"], v["noi_duoc"], v["id_tro_gt1_gl"], v["id_lap_gt1_plt"]] for k, v in kq["r215_tab_thang"].items()]))
    A("")
    A("Cặp ngân hàng ↔ PLT: số tiền và ngày *(đặc trưng thêm R3.7; đếm CẶP đã nối; tiền so bằng giá trị tuyệt đối ± 0,01 khi cùng tiền tệ)*:")
    A("")
    ct_ = kq["cap_tien_ngay"]
    A(bang(["Tab", "Cùng tiền tệ", "Khác tiền tệ", "Tiền ngân hàng = `PM Amount`", "Tiền lệch", "`|ngày − PM Cash Date|` = 0", "1–3", "4–7", ">7", "không có ngày"],
           [[t, ct_[t]["cung_tien_te"], ct_[t]["khac_tien_te"], ct_[t]["tien_bang"], ct_[t]["tien_lech"], ct_[t]["ngay"].get("0", 0), ct_[t]["ngay"].get("1-3", 0), ct_[t]["ngay"].get("4-7", 0), ct_[t]["ngay"].get(">7", 0), ct_[t]["ngay"].get("khong_co", 0)] for t in TAB]))
    A("")
    # ── 4
    r37 = kq["r37"]
    A("## 4 · R3.7 — quy nạp rule `đặc trưng ngân hàng ⇒ nhóm PLT / vendor` *(§6.4)*")
    A("")
    A("**Cách làm** *(GIẢ ĐỊNH ghi ở §10)*: nhãn đích = **Final HD** của dòng GL ↔ nhóm PLT *(đã đo 100% trùng `Method` ở §2)* và **ID Payee Final** = vendor *(khoá nối ở §1.3)*; đặc trưng = `chieu` · `tien_te` · `tk`(băm) · `dang_so` · `ngay` (đầu 1–10 / giữa 11–20 / cuối 21+) · `tok` (token + bigram Diễn giải — §3 WO; lạ ⇒ băm); ⛔ `source_loai` *(GL ⛔ có cột Source)*. Tháng = **tháng ngày chứng từ** của dòng ngân hàng. Tập: HỌC 2024-10…2025-09 · GIỮ 2025-10…2025-12 · THÊM ≥ 2026-01 *(KIỂM THÊM, ⛔ chọn rule)*. Ngưỡng QC-1: `ho_tro_hoc ≥ 5`, thuần 100%, `ho_tro_giu ≥ 1`, `khop_giu = ho_tro_giu`.")
    A("")
    A(f"Dòng loại khỏi tập học *(Final = mặc định R3.5 / rỗng)*: mặc định **{r37['tab']['bo_loai'].get('MAC_DINH', 0)}** · rỗng **{r37['tab']['bo_loai'].get('RONG', 0)}**. Số DÒNG GL dùng: HỌC **{r37['tab']['dem_theo_tap']['HOC']}** · GIỮ **{r37['tab']['dem_theo_tap']['GIU']}** · THÊM **{r37['tab']['dem_theo_tap']['THEM']}**.")
    A("")
    A("### 4.1 Nhãn = nhóm PLT *(đếm: rule · dòng GL)*")
    A("")
    A(bang(["Nhóm", "Dòng HỌC nhãn này", "Rule thuần ở HỌC", "ĐỦ ĐIỀU KIỆN BẬT", "CHƯA KIỂM ĐƯỢC (`ho_tro_giu`=0)", "TRƯỢT", "Dòng GIỮ nhãn", "…phủ bởi rule ĐỦ", "…còn cho người", "Dòng THÊM nhãn", "…phủ", "…còn"],
           [[x, v["dong_hoc"], v["rule"], v["du_dieu_kien"], v["chua_kiem_duoc"], v["truot"], v["phu_giu"]["tong"], v["phu_giu"]["phu"], v["phu_giu"]["con_lai"], v["phu_them"]["tong"], v["phu_them"]["phu"], v["phu_them"]["con_lai"]] for x, v in r37["tab"]["theo_nhan"].items()]))
    A("")
    A("`API`: HỌC chỉ có %d dòng GL ⇒ không đủ ngưỡng 5 để có rule *(Đ3: ⛔ coi là đạt)*." % r37["tab"]["theo_nhan"]["API"]["dong_hoc"])
    A("")
    vd = r37["vendor"]
    A("### 4.2 Nhãn = vendor *(= ID Payee Final, dạng `VD<số>`; chỉ dòng thuộc 4 nhóm)*")
    A("")
    A(f"Dòng loại khỏi tập học *(ID Payee Final = mặc định R3.5 `VD0`)*: **{vd['bo_loai'].get('MAC_DINH_VD0', 0)}**. Dòng dùng: HỌC **{vd['dem_theo_tap']['HOC']}** · GIỮ **{vd['dem_theo_tap']['GIU']}** · THÊM **{vd['dem_theo_tap']['THEM']}** · vendor phân biệt: **{vd['so_vendor']}** · vendor có ≥ 5 dòng HỌC *(đủ ngưỡng để có rule)*: **{vd['so_vendor_du_hoc']}** · kết quả rule: ĐỦ **{vd['ket'].get('DU_DIEU_KIEN', 0)}** · CHƯA KIỂM ĐƯỢC **{vd['ket'].get('CHUA_KIEM_DUOC', 0)}** · TRƯỢT **{vd['ket'].get('TRUOT', 0)}** · dòng GIỮ {vd['phu_giu']['tong']}, phủ bởi rule ĐỦ **{vd['phu_giu']['phu']}** · dòng THÊM {vd['phu_them']['tong']}, phủ **{vd['phu_them']['phu']}**.")
    A("")
    nw = r37["network"]
    A(f"`network`: trong `IX.VEN` có {nw['so_ven_co_net']} cặp (tab, vendor) mang tên network; **{nw['dung_1_network']}** có đúng 1 network, **{nw['nhieu_network']}** có > 1 ⇒ `(tab, vendor, network)` suy từ vendor *(không học thêm)* cho {nw['dung_1_network']} cặp; {nw['nhieu_network']} cặp cần đặc trưng khác *(chưa đo được — GL ⛔ có Source/network)*.")
    A("")
    # ── 5
    r38 = kq["r38"]
    A("## 5 · R3.8 — độ thuần `vendor ⇒ giá trị` *(§6.5)*")
    A("")
    A(f"Vendor = ID Payee Final của dòng GL thuộc 4 nhóm *(dạng `VD<số>`, ⛔ `VD0` mặc định R3.5)*: {r38['dong']} dòng · {r38['vendor_phan_biet']} vendor phân biệt. Tháng = **Final thời điểm bắt đầu DV** *(cùng đồng hồ với `F` của PLT)*; {r38['dong_svc_ngoai_vung']} dòng có tháng ngoài vùng HỌC/GIỮ/THÊM bị bỏ. Giá trị mặc định R3.5 bị loại. Số đếm = VENDOR.")
    A("")
    rows5 = []
    for ten, k in (("vendor ⇒ HD (Final)", "vendor_hd"), ("vendor ⇒ Loại GD (Final)", "vendor_loai_gd"), ("vendor ⇒ CDT1 (Final)", "vendor_cdt1"), ("vendor ⇒ Payee (băm) — TẦM THƯỜNG (vendor = payee)", "vendor_payee_bam")):
        v = r38[k]
        rows5.append([ten, v["vendor"], v["co_hoc"], v["thuan_hoc"], v["giu_nguyen"], v["doi"], v["chua_kiem_duoc"], v["khong_thuan_hoc"], v["chi_co_giu"]])
    A(bang(["Giá trị", "Vendor có giá trị", "…có dòng HỌC", "Thuần ở HỌC (đúng 1 giá trị)", "…giữ nguyên ở GIỮ", "…ĐỔI ở GIỮ", "…CHƯA KIỂM ĐƯỢC (⛔ dòng GIỮ)", "Không thuần ở HỌC", "Chỉ có ở GIỮ"], rows5))
    A("")
    A(f"Vendor xuất hiện ở **> 1 nhóm** PLT: **{r38['vendor_nhieu_nhom']}** *(⇒ `vendor ⇒ HD` KHÔNG thuần theo định nghĩa; HD PHẢI đi kèm network/tab)*. `vendor ⇒ HD` ở phía PLT (cột D của MID3) là TẦM THƯỜNG: mỗi tab đúng 1 HD *(§2)*.")
    A("")
    # ── 6
    A("## 6 · R3.9 — chiều Nợ/Có × tab × dấu PE/PM Amount *(§6.6)*")
    A("")
    A("Chiều lấy từ dòng GL nối qua `ITL ID` *(Nợ = `PS Nợ` > 0 ∧ `PS Có` = 0; Có ngược lại; `chua_noi` = dòng PLT ⛔ ITL ID nối được)*; dấu `PE Amount` (O) · `PM Amount` (P): `+ − 0` · `rong` (ô trống) · `chu` (ô chữ/lỗi). Đếm = DÒNG PLT.")
    A("")
    A(bang(["Tab", "Chiều", "Dấu PE", "Dấu PM", "Số dòng"], [list(k.split("|")) + [v] for k, v in kq["r39"].items()]))
    A("")
    A("Toàn bộ dòng GL theo nhóm *(Final HD)* và chiều tiền *(đếm DÒNG GL, không chỉ dòng đã nối)*:")
    A("")
    A(bang(["Nhóm", "Dòng GL", "Nợ", "Có", "Khác"], [[k, v["dong"], v["no"], v["co"], v["dong"] - v["no"] - v["co"]] for k, v in kq["r39_gl_chieu_theo_nhom"].items()]))
    A("")
    A("*(Nợ/Có theo cột `PS Nợ`/`PS Có` của sổ; ⛔ gán nghĩa \"thu/chi\" — GI gần như toàn Nợ, ba nhóm chi phí gần như toàn Có.)*")
    A("")
    # ── 7
    A("## 7 · R4.9 — vendor/network/tài khoản MID3 ⛔ có trong `IX.VEN` *(§6.7)*")
    A("")
    A(bang(["Tab", "Vendor phân biệt ở MID3 (cột H)", "…⛔ có trong IX.VEN (mã `VD…`)", "…tên ⛔ phải mã VD (chỉ đếm)"],
           [[t, kq["r49_vendor"][t]["phan_biet"], ", ".join(kq["r49_vendor"][t]["ngoai"]) or "0", kq["r49_vendor"][t].get("ngoai_khong_phai_ma_vd", 0)] for t in TAB]))
    A("")
    A("Phía ngân hàng *(ID Payee Final của dòng GL có Final HD = HD của tab; ⛔ `VD0` mặc định)* so với `IX.VEN` của cùng tab:")
    A("")
    A(bang(["Tab", "Vendor phân biệt ở GL", "…⛔ có trong IX.VEN (mã `VD…`)", "Dòng GL mang vendor ngoài IX.VEN", "Dòng GL có Payee Final ⛔ dạng `VD<số>` (chỉ đếm)"],
           [[t, kq["r49_gl"][t]["phan_biet"], ", ".join(kq["r49_gl"][t]["ngoai"]) or "0", kq["r49_gl"][t]["dong_gl_ngoai"], kq["r49_gl"][t]["dong_gl_payee_khong_phai_vd"]] for t in TAB]))
    A("")
    A("Network / tài khoản: MID3 **⛔ có** cột network/tài khoản *(`AG`·`AH` = `Vendor Name`·`Network & Acc` là lỗi `#REF!`/`#N/A` ở bản `[COPY]`: 0 giá trị dùng được)* ⇒ đo từ `Source (Looker)` của từng sổ:")
    A("")
    rr = []
    for t in TAB:
        s_ = kq["r49_nguon"][t]
        rr.append([t, s_["dong_co_net"], s_["net_phan_biet"], ("n/a — fixture ⛔ mang network của %s" % t) if s_["net_ngoai_fixture_so_gia_tri"] is None else f"{s_['net_ngoai_fixture_so_gia_tri']} giá trị ({s_['net_ngoai_fixture_so_dong']} dòng)",
                   s_["acc_phan_biet"], ("n/a — fixture ⛔ mang tài khoản của %s" % t) if s_["acc_ngoai_fixture_so_gia_tri"] is None else f"{s_['acc_ngoai_fixture_so_gia_tri']} giá trị ({s_['acc_ngoai_fixture_so_dong']} dòng)"])
    A(bang(["Tab", "Dòng có network/channel/provider", "Giá trị phân biệt", "…⛔ có trong fixture IX.VEN", "Tài khoản phân biệt", "…⛔ có trong fixture"], rr))
    A("")
    A("*PS: `Source (Looker)` ở bản `[COPY]` 0 dòng có provider (IMPORTRANGE đứt) ⇒ PS **CHƯA ĐO ĐƯỢC** network/tài khoản. SC: 326 dòng, fixture cố ý ⛔ mang provider. OMC: cột J của `Source (Looker)` là `channel_account_currency` (tiền tệ), ⛔ phải tài khoản.*")
    A("")
    # ── 8 rules
    A("## 8 · Rule ỨNG VIÊN")
    A("")
    for ket, ten in (("DU_DIEU_KIEN", "ĐỦ ĐIỀU KIỆN BẬT"), ("CHUA_KIEM_DUOC", "CHƯA KIỂM ĐƯỢC (`ho_tro_giu` = 0 — Đ3)")):
        sel = [r for r in rules if r["ket"] == ket]
        A(f"### 8.{1 if ket == 'DU_DIEU_KIEN' else 2} {ten} — {len(sel)} rule")
        A("")
        A(bang(["Mã", "Điều kiện", "⇒ Nhãn", "hoc (khớp/hỗ trợ)", "giữ (khớp/hỗ trợ)", "thêm (khớp/hỗ trợ)"],
               [[r["ma"], _rule_txt(r), r["nhan"], f"{r['khop_hoc']}/{r['ho_tro_hoc']}", f"{r['khop_giu']}/{r['ho_tro_giu']}", f"{r['khop_them']}/{r['ho_tro_them']}"] for r in sel]))
        A("")
    tr = [r for r in rules if r["ket"] == "TRUOT"]
    A(f"### 8.3 TRƯỢT — {len(tr)} rule *(thuần 100% ở HỌC nhưng GIỮ sai; đầy đủ ở `ung_vien_kt2.json`)*")
    A("")
    # ── 9 hạt giống
    A("## 9 · Từ khoá hạt giống có phủ *(để chủ duyệt lại từng từ)*")
    A("")
    A(f"Hạt giống = WO §3 + token trong tên vendor/network `IX.VEN`: **{kq['hat_giong_n']}** từ. Số = DÒNG GL *(thuộc 5 nhóm + HD khác, ⛔ mặc định/rỗng)* có token ở Diễn giải:")
    A("")
    A(bang(["Từ", "Dòng GL có từ"], [[k, v] for k, v in kq["hat_phu"].items()]))
    A("")
    A("### Từ NGOÀI hạt giống dùng trong rule *(chờ chủ duyệt — chỉ dạng băm, ⛔ in chữ)*")
    A("")
    A("[Unverified] `thuật ngữ chung` hay `tên riêng` — máy ⛔ phân biệt được; cột `số TK` (số tài khoản ngân hàng phân biệt có dòng chứa từ) CHỈ là gợi ý *(từ chung thường rải nhiều TK)*.")
    A("")
    A(bang(["Băm", "Độ dài chữ", "Cụm 2 từ?", "Dòng GL có từ", "Số TK"], [[h, v["do_dai_chu"], "có" if v["bigram"] else "không", v["so_dong"], v["so_tai_khoan"]] for h, v in kq["tok_bam_trong_rule"].items()]))
    A("")
    # ── 10..13
    A("## 10 · `mong` → `đo` *(Đ5 — khai trước, NO cả hai chiều; khác ⇒ công cụ thoát ≠ 0 và ⛔ ghi tệp)*")
    A("")
    A(bang(["Phép đo", "mong (khai trong mã)", "đo", "Kết"], [[k, m, d, "khớp" if ok else "**LỆCH**"] for k, m, d, ok in kiem_mong(kq)]))
    A("")
    A("## 11 · GIẢ ĐỊNH")
    A("")
    A("1. **Phía ngân hàng = tab `Report I General Ledger` của sổ P&L** *(bản dán GIÁ TRỊ, 7.883 dòng; chính bảng mà `CFA1!R` tra vào)*, ⛔ phải tab `ITL Ledge` của sổ ADJUSTED sống — sổ sống trả lời 74 giây cho 3 hàng (đo 02/12) nên ⛔ đọc được trong hạn. Nối ITL ID: 100% ID của MID3 có trong bảng này *(§3)*. Nếu `ITL Ledge` sống khác bản dán ⇒ báo cáo lệch.")
    A("2. **Nhãn Final = cột `V` (HD) · `Z` (Loại GD) · `AD` (CDT1) · `AH` (svc_start) · `AP` (ID Payee) của GL**, cùng bố cục khối `R:AT` của `ITL Ledge` *(WO §4)*. `Method` (AW) ⇔ Final HD trùng 100% ở 4 nhóm *(§2)*.")
    A("3. **Tháng cho R3.7 = tháng ngày chứng từ ngân hàng; cho R3.8 = tháng bắt đầu sử dụng dịch vụ (Final)**; cho nền PLT = cột `F`. WO ghi \"tháng\" mà ⛔ nói đồng hồ nào.")
    A("4. **Đặc trưng R3.7 ⛔ có `source_loai`** *(GL ⛔ có cột Source)*; đặc trưng \"tiền ngân hàng = `PM Amount`\" và \"|ngày − PM Cash Date|\" là đặc trưng CỦA CẶP đã nối ⇒ báo ở §3, ⛔ đưa vào rule ngân hàng⇒nhóm *(lúc dự đoán chưa biết cặp)*.")
    A("5. **Ngưỡng 5 · hội ≤ 3 · HỌC/GIỮ/THÊM** theo WO §4 *(ngưỡng 5 và THÊM = KIỂM THÊM là GIẢ ĐỊNH orchestrator)*; hạt giống = WO §3 + token tên vendor/network của `IX.VEN`.")
    A("6. **Thuật toán quy nạp**: tham lam 1→2→3 đặc trưng, tối đa 250 atom/nhãn *(nhãn nhóm)* và 200 *(vendor)*, tối đa 60 rule/nhãn; rule ⛔ thuần ở HỌC bị bỏ; phủ chọn theo số dòng HỌC chưa phủ. Đây là một cách tìm, ⛔ phải cách duy nhất.")
    A("")
    A("## 12 · Chỗ yếu")
    A("")
    A("- **Sổ `[COPY]` ngày 13/11**: PS và SC có `Source (Looker)` gần rỗng (IMPORTRANGE đứt) ⇒ network/tài khoản PS **CHƯA ĐO ĐƯỢC**; GI/OMC đo được.")
    A("- **ITL ID là khoá ghép bằng chữ** `<ID Payee>-<yyyymm>-No<n>` ⇒ \"phủ ITL ID\" đo độ phủ của **kế toán điền Payee + tháng**, ⛔ phải độ phủ của một thuật toán ghép; số lệch `ID Payee Final ≠ H` ở §3 là dòng mà bản dán MID3 và GL không cùng thời điểm.")
    A("- **Rule băm** `tok=h:…` ⛔ đọc được bằng mắt: chủ duyệt qua `--tra` *(chỉ chạy ở máy chủ, `FLS_KT_CHO_TRA=1`)* hoặc nhờ phiên khác tra; ⛔ in chữ vào repo.")
    A("- **API chỉ có 20 dòng GL** (HỌC %d) ⇒ không thể có rule; \"API là nguồn thứ 5?\" cần chủ trả lời, không phải đo thêm." % kq["r37"]["tab"]["theo_nhan"]["API"]["dong_hoc"])
    A("- Độ phủ rule còn thấp: nhóm — GIỮ phủ %d/%d dòng · vendor — GIỮ phủ %d/%d dòng *(§4)*; phần còn lại cho người." % (
        sum(v["phu_giu"]["phu"] for v in kq["r37"]["tab"]["theo_nhan"].values()), sum(v["phu_giu"]["tong"] for v in kq["r37"]["tab"]["theo_nhan"].values()),
        kq["r37"]["vendor"]["phu_giu"]["phu"], kq["r37"]["vendor"]["phu_giu"]["tong"]))
    A("")
    A("## 13 · Câu hỏi cho chủ")
    A("")
    A("1. **\"Bộ thống kê để mapping\"** là `Source (Looker)` *(số liệu BI)* hay `Vendor & Network Mapping` *(bảng tra)*? — khuyến nghị: bảng tra, vì nó là nơi quyết vendor/HD/CDT1 *(R3.8)*; nhưng ⛔ tự quyết.")
    A("2. **\"Platform\"** trong `GI · OMC · Platform · Server · API` là gì? *(PS = Profit Share đã chốt 02/12; trong sổ `Platform` chỉ là hậu tố tên tab.)*")
    A("3. **`API`** có sổ nguồn riêng không? *(GL khai khối `API` + HD `API | API` 20 dòng; ⛔ sổ nguồn trong Drive của SA)* — nếu có, cấp quyền SA để đo như 4 nhóm kia.")
    A("4. Duyệt **từng từ** hạt giống ở §9 và các từ ngoài hạt giống *(dạng băm)* dùng trong rule.")
    A("5. Có chấp nhận **ITL ID = khoá chữ do kế toán điền** *(§1.3)* làm khoá ghép PLT↔ngân hàng của A2/A3 không? *(khuyến nghị: có, kèm cờ khi `ID Payee Final ≠ H`)*")
    A("")
    return "\n".join(L)


# ── điều phối ──
def _json_text(kq: Mapping[str, Any], rules: Sequence[Mapping[str, Any]], bam_kiem: str) -> str:
    out = {
        "bao_cao": "docs/ITL/02_BA/khai_thac_rule/KT2_plt.md", "phieu": "WO-443 M2 · BG-445", "bam_kiem": bam_kiem,
        "qc": {"nguong_ho_tro_hoc": NGUONG_HO_TRO, "dieu_kien_toi_da": TOI_DA_DK, "hoc": [HOC_TU, HOC_DEN], "giu_rieng": [GIU_TU, GIU_DEN], "them": f"> {GIU_DEN}",
               "ghi_chu": "ho_tro_giu = 0 ⇒ CHUA_KIEM_DUOC (Đ3); ngưỡng 5 là GIẢ ĐỊNH orchestrator; THÊM chỉ để báo, ⛔ chọn rule"},
        "so_rule": {k: sum(1 for r in rules if r["ket"] == k) for k in ("DU_DIEU_KIEN", "CHUA_KIEM_DUOC", "TRUOT")},
        "rules": [{k: r[k] for k in ("ma", "dich", "nhan", "dieu_kien", "ho_tro_hoc", "khop_hoc", "ho_tro_giu", "khop_giu", "ho_tro_them", "khop_them", "ket")} for r in rules],
    }
    return json.dumps(out, ensure_ascii=False, indent=1) + "\n"


def an_yyyymm(text: str) -> str:
    """Mọi `yyyymm` đứng riêng (tên tab · tháng trong chữ công thức) ⇒ `yyyy-mm`: cổng riêng tư cấm ≥ 6 chữ số LIỀN; id sổ (lẫn chữ) không bị đụng."""
    return re.sub(r"(?<![0-9A-Za-z_])(20\d{2})(0[1-9]|1[0-2])(?![0-9A-Za-z_])", r"\1-\2", text)


def _bo_dong_doc_luc(md: str) -> str:
    return "\n".join(l for l in md.split("\n") if "**Đọc lúc**" not in l)


def tinh(cache: pathlib.Path | None) -> tuple[str, str, dict[str, Any], list[Any]]:
    tho = doc_tho(cache)
    bam = tao_bam(private_key_id())
    kq = dung_ket_qua(tho, bam, tap_chuoi_fixture(), doc_ix_ven())
    rules = kq.pop("_rules")
    bam_kiem = bam("FLS-KIEM-BAM")
    md = an_yyyymm(ve_md(kq, rules, bam_kiem, tho["doc_luc"]))
    return md, _json_text(kq, rules, bam_kiem), kq, rules


def tra_bam(bam_can_tra: Iterable[str], cache: pathlib.Path | None = None) -> dict[str, str]:
    """CHỈ cho chủ chạy ở máy chủ *(`FLS_KT_CHO_TRA=1`)*: băm ⇒ token gốc, tìm trong Diễn giải GL. ⛔ ghi kết quả vào repo/log của phiên."""
    can = set(bam_can_tra)
    bam = tao_bam(private_key_id())
    out: dict[str, str] = {}
    cot_c: list[Any] = []
    for a, b in _chia(21300, 3000):
        if b < 10:
            continue
        cot_c += [r[0] if r else "" for r in _vals(ID_PL, f"'{TAB_GL}'!C{max(a, 10)}:C{b}")]
    for dg in cot_c:
        for t in tap_token(dg):
            h = bam(t)
            if h in can and h not in out:
                out[h] = t
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="WO-443 M2 · khai thác rule PLT bằng SA chỉ-đọc")
    ap.add_argument("--kiem", action="store_true", help="đọc lại và so với báo cáo + json ĐÃ COMMIT; khác ⇒ mã thoát 1")
    ap.add_argument("--cache", type=pathlib.Path, default=None, help="thư mục bản thô tạm (CHỈ để lặp dev; ở /tmp, ⛔ commit)")
    ap.add_argument("--tra", nargs="+", metavar="h:…", help="CHỦ tra băm ⇒ token (cần FLS_KT_CHO_TRA=1; ⛔ chạy trong phiên của agent)")
    a = ap.parse_args(argv)
    if a.tra:
        if os.environ.get("FLS_KT_CHO_TRA") != "1":
            print("⛔ --tra in chữ gốc của từ khoá (có thể là tên riêng) — chỉ chủ chạy ở máy của chủ với FLS_KT_CHO_TRA=1", file=sys.stderr)
            return 4
        for h, t in tra_bam(a.tra, a.cache).items():
            print(h, t)
        return 0
    md, js, kq, rules = tinh(a.cache)
    mong = kiem_mong(kq)
    sai = [m for m in mong if not m[3]]
    for k, m, d, ok in mong:
        print(("khớp  " if ok else "LỆCH  ") + f"mong[{k}] = {m}" + ("" if ok else f"  ≠  đo = {d}"))
    if sai:
        print(f"⛔ ĐỎ: {len(sai)}/{len(mong)} `mong` lệch (Đ5) — KHÔNG ghi tệp", file=sys.stderr)
        return 2
    hat = hat_day_du(doc_ix_ven())
    vp = soat_rieng_tu(md, hat=hat) + soat_rieng_tu(js, hat=hat) + soat_rules(rules, hat)
    if vp:
        print("⛔ ĐỎ: soát riêng tư — KHÔNG ghi tệp:", *vp, sep="\n  ", file=sys.stderr)
        return 3
    if a.kiem:
        cu_md = RA_MD.read_text(encoding="utf-8") if RA_MD.exists() else None
        cu_js = RA_JSON.read_text(encoding="utf-8") if RA_JSON.exists() else None
        if cu_md is None or cu_js is None:
            print("⛔ ĐỎ: chưa có báo cáo đã commit để so", file=sys.stderr)
            return 1
        khac = []
        if _bo_dong_doc_luc(cu_md) != _bo_dong_doc_luc(md):
            khac.append("KT2_plt.md")
        if cu_js != js:
            khac.append("ung_vien_kt2.json")
        print("KẾT: " + ("ĐẠT — báo cáo + json khớp lượt đọc lại" if not khac else "ĐỎ — khác: " + ", ".join(khac)))
        return 0 if not khac else 1
    RA_MD.parent.mkdir(parents=True, exist_ok=True)
    RA_MD.write_text(md, encoding="utf-8")
    RA_JSON.write_text(js, encoding="utf-8")
    print(f"đã ghi {RA_MD.relative_to(ROOT)} ({len(md.splitlines())} dòng) · {RA_JSON.relative_to(ROOT)} ({len(rules)} rule: "
          + ", ".join(f"{k} {sum(1 for r in rules if r['ket'] == k)}" for k in ("DU_DIEU_KIEN", "CHUA_KIEM_DUOC", "TRUOT")) + ")")
    print("KẾT: ĐẠT — mọi `mong` khớp · soát riêng tư sạch")
    return 0


if __name__ == "__main__":
    sys.exit(main())
