# -*- coding: utf-8 -*-
"""HỒ SƠ CỘT bằng MÃ — `WO-419` (làn B · lát 02/12) · AP v3.2.3 §4.5.2.5 ② *(hợp đồng mô hình A1: đầu vào do MÃ dựng)*.

⭐ Mô hình A1 ⛔ tự đo gì cả: kiểu đoán · % ô rỗng · số giá trị khác nhau · tỉ lệ âm · dạng ngày · dạng số · cặp cột bù nhau đều do
   MÃ tính ở đây, rồi đưa vào lời gọi dưới dạng CON SỐ ĐẾM + HÌNH DẠNG *(⛔ giá trị ô)*.
⭐ Đ4 — mỗi con số nói nó đếm gì: `so_dong` = dòng DỮ LIỆU *(sau hàng tiêu đề, bỏ dòng rỗng hoàn toàn; ⛔ hàng đệm / tiêu đề)* ·
   `pct_rong` = % ô rỗng trên `so_dong` · `so_khac_nhau` = số giá trị khác nhau trong ô KHÔNG rỗng · `ti_le_am` = ô âm / ô SỐ không rỗng.
⭐ Cột CẤM *(`khai_ho.COT_CAM_CHINH` + mọi tên bắt đầu `email`)*: chỉ giữ `{vi_tri, ten, cam: True}` — ⛔ kiểu · mẫu · số khác nhau.
⭐ Tỉ lệ/phần trăm là chuỗi `Decimal` đã làm tròn *(⛔ float — luật dự án)*.
⭐ `van_tay_khuon` = hàm của làn A `nhan_khuon.van_tay_khuon` *(sha256 64 hex; orchestrator 02/12)* — nhập lại ở đây, ⛔ chép công thức.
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


# `doc_csv` · `dang_ngay_cua` · `la_so` · `ten_cot` SỐNG Ở `nhan_khuon` (MỘT bản dùng chung `nhan` ↔ `de_xuat` — lỗi đo thật 02/12).
from fls.nap_csv import nhan_khuon  # noqa: E402
from fls.nap_csv.nhan_khuon import dang_ngay_cua, la_so, ten_cot  # noqa: E402,F401
from fls.nap_csv.nhan_khuon import doc_dau as doc_csv  # noqa: E402,F401


# ───────────────────────────── nhận dạng ô ─────────────────────────────
_NGHIN_PHAY = re.compile(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$")
_NGHIN_CHAM = re.compile(r"^-?\d{1,3}(\.\d{3})+(,\d+)?$")
_THAP_PHAN_CHAM = re.compile(r"^-?\d+\.\d+$")
_THAP_PHAN_PHAY = re.compile(r"^-?\d+,\d+$")
_NGUYEN = re.compile(r"^-?\d+$")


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
    """Hàng tiêu đề — QUY TẮC của `nhan_khuon.tim_hang_tieu_de` (MỘT bản). ⛔ tìm ra ⇒ `KhongThayTieuDe` (R-ANHXA-01)."""
    h = nhan_khuon.tim_hang_tieu_de(rows)
    if h is None:
        raise KhongThayTieuDe("R-ANHXA-01: ⛔ tìm ra hàng tiêu đề trong 10 hàng đầu (cần ≥ 3 ô chữ và còn dòng dữ liệu phía sau)")
    return h


# `van_tay_khuon`: DÙNG hàm của làn A (`fls.nap_csv.nhan_khuon`) — sha256 64 hex, MỘT công thức cho `nhan` lẫn `de_xuat`
#   (orchestrator 02/12: ⛔ `ri_thang.van_tay` 16 hex, ⛔ chép công thức). Bài ghim: `de_xuat(…)["van_tay_khuon"] == nhan(…)["van_tay_khuon"]`.
from fls.nap_csv.nhan_khuon import van_tay_khuon  # noqa: E402,F401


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
