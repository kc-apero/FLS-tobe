# -*- coding: utf-8 -*-
"""HỒ SƠ CỘT bằng MÃ — `WO-419` (làn B · lát 02/12) · AP v3.2.3 §4.5.2.5 ② *(hợp đồng mô hình A1: đầu vào do MÃ dựng)*.

⭐ Mô hình A1 ⛔ tự đo gì cả: kiểu đoán · % ô rỗng · số giá trị khác nhau · tỉ lệ âm · dạng ngày · dạng số · cặp cột bù nhau đều do
   MÃ tính ở đây, rồi đưa vào lời gọi dưới dạng CON SỐ ĐẾM + HÌNH DẠNG *(⛔ giá trị ô)*.
⭐ Đ4 — mỗi con số nói nó đếm gì: `so_dong` = dòng DỮ LIỆU *(sau hàng tiêu đề, bỏ dòng rỗng hoàn toàn; ⛔ hàng đệm / tiêu đề)* ·
   `pct_rong` = % ô rỗng trên `so_dong` · `so_khac_nhau` = số giá trị khác nhau trong ô KHÔNG rỗng · `ti_le_am` = ô âm / ô SỐ không rỗng.
⭐ Cột CẤM *(`khai_ho.COT_CAM_CHINH` + mọi tên bắt đầu `email`)*: chỉ giữ `{vi_tri, ten, cam: True}` — ⛔ kiểu · mẫu · số khác nhau.
⭐ Tỉ lệ/phần trăm là chuỗi `Decimal` đã làm tròn *(⛔ float — luật dự án)*.
⭐ `van_tay_khuon` = ĐÚNG thuật toán `tools/ri_thang.van_tay` trên tên đã chuẩn hoá *(bài `test_van_tay_khuon_cung_thuat_toan_R0` so hai nguồn)*;
   ⛔ nhập `tools/` từ `fls/` nên chép thuật toán MỘT dòng và có bài canh.
"""
from __future__ import annotations

import csv
import hashlib
import io
import itertools
import json
import re
import unicodedata
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal

from fls.nap_csv.khai_ho import COT_CAM_CHINH

SO_HANG_TIM_TIEU_DE = 10          # R-ANHXA-01: hàng tiêu đề nằm trong 10 hàng đầu (= `ri_thang.SO_HANG_TIM_TIEU_DE`)
NGUONG_KIEU = Decimal("0.8")      # ≥ 80% ô không rỗng cùng dạng ⇒ kiểu của cột
NGUONG_BU_NHAU = Decimal("0.95")  # ≥ 95% dòng có ĐÚNG MỘT trong hai cột số ⇒ cặp bù nhau


class KhongThayTieuDe(RuntimeError):
    """`R-ANHXA-01` — ⛔ tìm ra hàng tiêu đề trong 10 hàng đầu."""


# ───────────────────────────── đọc CSV ─────────────────────────────
def chuan_ten(s: str) -> str:
    return " ".join(unicodedata.normalize("NFC", s or "").split())


def la_cot_cam(ten: str) -> bool:
    n = chuan_ten(ten).casefold()
    return n in {chuan_ten(c).casefold() for c in COT_CAM_CHINH} or n.startswith("email")


def _phan_cach(mau: str) -> str:
    dong = [d for d in mau.splitlines() if d.strip()][:SO_HANG_TIM_TIEU_DE]
    dem = {c: sum(d.count(c) for d in dong) for c in (",", ";", "\t")}
    return max(dem, key=lambda c: dem[c]) if any(dem.values()) else ","


def doc_csv(noi_dung: bytes) -> tuple[list[list[str]], str]:
    """Bytes ⇒ (mọi hàng, dấu phân cách). `utf-8-sig` bóc BOM; ký tự lạ thay `�` (⛔ ngoại lệ — đếm ở nơi dùng)."""
    van = noi_dung.decode("utf-8-sig", errors="replace")
    ph = _phan_cach(van[:16384])
    return [list(r) for r in csv.reader(io.StringIO(van, newline=""), delimiter=ph)], ph


# ───────────────────────────── nhận dạng ô ─────────────────────────────
_NGAY = (
    ("YMD", "9999-99-99", re.compile(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?$")),
    ("DMY", "99/99/9999", re.compile(r"^(\d{1,2})[/.](\d{1,2})[/.](\d{4})(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?$")),
    ("DMON", "99-Aaa-9999", re.compile(r"^(\d{1,2})-([A-Za-z]{3})-(\d{2}|\d{4})$")),
)
_SO = re.compile(r"^\(?-?\d[\d.,]*\)?$")
_NGHIN_PHAY = re.compile(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$")
_NGHIN_CHAM = re.compile(r"^-?\d{1,3}(\.\d{3})+(,\d+)?$")
_THAP_PHAN_CHAM = re.compile(r"^-?\d+\.\d+$")
_THAP_PHAN_PHAY = re.compile(r"^-?\d+,\d+$")
_NGUYEN = re.compile(r"^-?\d+$")


def dang_ngay_cua(o: str) -> tuple[str, str, tuple[int, int] | None] | None:
    """Ô → (loại, hình dạng, (a, b) của `a/b/YYYY`) | None. Loại ∈ YMD · DMY · DMON."""
    t = (o or "").strip()
    for loai, hinh, mau in _NGAY:
        m = mau.match(t)
        if m:
            return loai, hinh, ((int(m.group(1)), int(m.group(2))) if loai == "DMY" else None)
    return None


def la_so(o: str) -> bool:
    t = (o or "").strip().replace(" ", "")
    return bool(_SO.match(t)) and dang_ngay_cua(t) is None


def dang_so_cua(o: str) -> str:
    t = (o or "").strip().replace(" ", "").strip("()")
    if _NGHIN_PHAY.match(t):
        return "nghin_phay"
    if _NGHIN_CHAM.match(t):
        return "nghin_cham"
    if _THAP_PHAN_CHAM.match(t):
        return "thap_phan_cham"
    if _THAP_PHAN_PHAY.match(t):
        return "thap_phan_phay"
    if _NGUYEN.match(t):
        return "nguyen"
    return "la"


def la_am(o: str) -> bool:
    t = (o or "").strip().replace(" ", "")
    return t.startswith("-") or (t.startswith("(") and t.endswith(")"))


def hinh_dang(o: str, toi_da: int = 40) -> str:
    """Hình dạng: chữ số → `9` · chữ cái → `a`/`A` · còn lại giữ. Cắt `toi_da` ký tự. ⛔ giá trị."""
    s = "".join("9" if c.isdigit() else ("A" if c.isupper() else "a") if c.isalpha() else c for c in (o or "").strip())
    return s[:toi_da]


# ───────────────────────────── hàng tiêu đề ─────────────────────────────
def tim_hang_tieu_de(rows: list[list[str]]) -> int:
    """Chỉ số (0-based) hàng tiêu đề trong 10 hàng đầu: hàng có NHIỀU ô chữ nhất, ≥ 3 ô, ≥ 70% ô là chữ (⛔ số/ngày), và còn ít nhất
    một hàng có dữ liệu phía sau. Hoà ⇒ hàng ĐẦU. ⛔ tìm ra ⇒ `KhongThayTieuDe` (R-ANHXA-01). ⛔ nhận theo tên tệp."""
    tot: tuple[int, int] | None = None
    for i, r in enumerate(rows[:SO_HANG_TIM_TIEU_DE]):
        co = [c.strip() for c in r if c.strip()]
        if len(co) < 3:
            continue
        chu = [c for c in co if not la_so(c) and dang_ngay_cua(c) is None]
        if len(chu) < 3 or Decimal(len(chu)) / len(co) < Decimal("0.7"):
            continue
        if not any(any(c.strip() for c in r2) for r2 in rows[i + 1:]):
            continue
        if tot is None or len(chu) > tot[0]:
            tot = (len(chu), i)
    if tot is None:
        raise KhongThayTieuDe("R-ANHXA-01: ⛔ tìm ra hàng tiêu đề trong 10 hàng đầu (cần ≥ 3 ô chữ và còn dòng dữ liệu phía sau)")
    return tot[1]


def ten_cot(rows: list[list[str]], h: int) -> list[str]:
    """Tên cột theo VỊ TRÍ (ô trống giữ `""`; đuôi trống bị cắt). Đã chuẩn hoá khoảng trắng."""
    t = [chuan_ten(c) for c in rows[h]]
    while t and not t[-1]:
        t.pop()
    return t


def van_tay_khuon(ten: list[str]) -> str:
    """16 hex — CÙNG thuật toán `tools/ri_thang.van_tay` trên `[chuan_ten(c) …]` (có ô trống, có thứ tự)."""
    return hashlib.sha256(json.dumps([chuan_ten(c) for c in ten], ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()[:16]


# ───────────────────────────── hồ sơ ─────────────────────────────
def _pct(tu: int, mau: int, so_le: str = "0.01") -> str:
    return str((Decimal(tu) * 100 / Decimal(mau)).quantize(Decimal(so_le), ROUND_HALF_UP)) if mau else "0.00"


def ho_so(rows: list[list[str]], h: int) -> dict:
    """Hồ sơ mọi cột của MỘT tệp: `{so_dong, so_cot, cot: [...], cap_bu_nhau: [[i, j, "pct"]]}`. Mẫu số `so_dong` có thể 0 (khai)."""
    ten = ten_cot(rows, h)
    du_lieu = [r for r in rows[h + 1:] if any(c.strip() for c in r)]
    n = len(du_lieu)
    cot: list[dict] = []
    kieu_cot: dict[int, str] = {}
    for i, t in enumerate(ten):
        if not t:
            continue
        if la_cot_cam(t):
            cot.append({"vi_tri": i, "ten": t, "cam": True})
            continue
        o = [(r[i].strip() if i < len(r) else "") for r in du_lieu]
        co = [x for x in o if x]
        ng = [dang_ngay_cua(x) for x in co]
        so_ng = sum(1 for x in ng if x)
        so_so = sum(1 for x in co if la_so(x))
        if co and Decimal(so_ng) / len(co) >= NGUONG_KIEU:
            kieu = "ngay"
        elif co and Decimal(so_so) / len(co) >= NGUONG_KIEU:
            kieu = "so"
        elif co:
            kieu = "chu"
        else:
            kieu = "rong"
        kieu_cot[i] = kieu
        d: dict = {"vi_tri": i, "ten": t, "cam": False, "kieu": kieu, "pct_rong": _pct(n - len(co), n),
                   "so_khac_nhau": len(set(co)), "ti_le_am": None, "dang_ngay": None, "dang_so": None,
                   "hinh_dang_pho_bien": Counter(hinh_dang(x) for x in co).most_common(1)[0][0] if co else ""}
        if kieu == "so":
            so_o = [x for x in co if la_so(x)]
            d["ti_le_am"] = str((Decimal(sum(1 for x in so_o if la_am(x))) / len(so_o)).quantize(Decimal("0.0001"), ROUND_HALF_UP))
            dem = Counter(dang_so_cua(x) for x in so_o)
            d["dang_so"] = dem.most_common(1)[0][0] if len(dem) == 1 else "hon_hop"
        if kieu == "ngay":
            hinh = Counter(x[1] for x in ng if x)
            uv: list[str] = []
            dmy = [x for x in ng if x and x[0] == "DMY"]
            if any(x and x[0] in ("YMD", "DMON") for x in ng) and not dmy:
                uv = ["YMD"]
            elif dmy:
                a_lon = sum(1 for x in dmy if x[2][0] > 12 and x[2][1] <= 12)
                b_lon = sum(1 for x in dmy if x[2][1] > 12 and x[2][0] <= 12)
                uv = ["DM"] if a_lon and not b_lon else ["MD"] if b_lon and not a_lon else ["DM", "MD"]   # bằng chứng ĐỦ một chiều ⇒ chắc; ⛔/xung ⇒ MƠ HỒ
            d["dang_ngay"] = {"mau": hinh.most_common(1)[0][0], "thu_tu_ung_vien": uv,
                              "bang_chung": {"a_lon_hon_12": sum(1 for x in dmy if x[2][0] > 12),
                                             "b_lon_hon_12": sum(1 for x in dmy if x[2][1] > 12), "so_o_dmy": len(dmy)}}
        cot.append(d)
    cap = []
    cot_so = [i for i, k in kieu_cot.items() if k == "so"]
    for a, b in itertools.combinations(cot_so, 2):
        mot = sum(1 for r in du_lieu if bool((r[a] if a < len(r) else "").strip()) != bool((r[b] if b < len(r) else "").strip()))
        if n and Decimal(mot) / n >= NGUONG_BU_NHAU:
            cap.append([a, b, _pct(mot, n)])
    return {"so_dong": n, "so_cot": len(ten), "cot": cot, "cap_bu_nhau": cap}
