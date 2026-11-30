# -*- coding: utf-8 -*-
"""Chạy chuỗi 4 agent Voi TRÊN TỪNG THÁNG của bộ thử quá khứ — `WO-375` AC-3 · AC-4 · AC-5.

    python tools/chay_thang_voi.py                                  # mọi tháng của bản khai · mô hình GIẢ · in bảng
    python tools/chay_thang_voi.py --bo 2025-03 2026-08 --ghi       # + ghi docs/ITL/06_Agent/thang/REPORT_THANG.{md,json}
    FLS_NHA_CUNG_CAP=openrouter FLS_CHO_GOI_API=1 … python tools/chay_thang_voi.py --bo 2025-03 --that \
        --tran-usd 6 --tran-usd-thang 2                             # API THẬT (CHỦ chạy) — mọi chốt của `mo_hinh`

Bộ tháng = tệp `$FLS_BO_THANG/<tháng>.json` của `tools/dung_bo_thang.py` *(ngoài repo, dữ liệu thật)*.

⭐ HAI TẦNG SO, hai mẫu số (Đ4):
   ① CỬA A4 của chuỗi *(⛔ đổi — `fls/agent/chuoi.py`)*: agent A1→A2→A3 gọi công cụ, CHÉP ô; A4 (MÃ) so từng ô với số
      MÁY = `engine_thang` gọi LẦN NỮA trên CHÍNH `dau_vao`. ⚠ Cả hai đường cùng MỘT hàm ⇒ ở chế độ tháng phép so này CHỈ
      bắt lỗi CHÉP *(⛔ "ĐỘC LẬP" theo nghĩa report cũ: engine ↔ tệp đo)*. Report tách hai mẫu số: ô CHÉP · THÁNG
      (`voi` trừ `voi:tu_sinh` + `nguon:bank|so_asis|fps`) và ô CHÉP · TOÀN CỤC (`voi:tu_sinh` · `hd2` · `cong` · hr/plt).
      Skill & prompt GIỮ NGUYÊN *(checksum ⛔ đổi)*; công cụ theo tháng trả CÙNG mã ô, NGHĨA theo tháng ở `NHAN_O_THANG`.
   ② ĐÁP ÁN NGƯỜI *(mới)*: dự đoán từng dòng/ô mà công cụ A2·A3 SINH từ RI ⇒ A4 so với ô `Final` của ITL đã điều chỉnh
      *(ghép dòng = `khoa_ghep` + thứ tự trùng)* và với giao dịch + `DIF` ngày của CCR. Chỉ chấm khi chuỗi QUA cửa A3.
⭐ Dự đoán của máy *(⛔ thấy đáp án)*:
   · khối `hd` · `cdt1` = ENGINE FLS — `pm_join.xep_ca_lat` → `moi_noi` → lệnh chi nối được; ĐÚNG MỘT giá trị khác rỗng
     trên các lệnh nối ⇒ đó là dự đoán; còn lại ⇒ máy ⛔ trả lời.
   · 5 khối còn lại = `final_rule.tinh_final(Classifying RI, MID=None)` — Classifying = cột VLOOKUP AS-IS của L1 *(BA-05
     §DD-I04 hàng 5)*; MID = phần NGƯỜI ⇒ ⛔ có ở RI ⇒ `None`.
⭐ AC-4 — đo, ⛔ hứa: mọi yêu cầu gửi mô hình được bọc ghi *(chỉ trong bộ nhớ)*; DẤU ĐÁP ÁN = mọi ô `Final` khác rỗng
   KHÔNG xuất hiện ở bất kỳ đâu trong `dau_vao` (dài ≥ 4). Đếm dấu lọt vào yêu cầu ⇒ mong **0**;
   tập dấu rỗng ⇒ ĐỎ "⛔ đo được" (Đ3).
⭐ Mặc định mô hình GIẢ tất định (`mo_hinh.GiaLap`) — bản PHÁT LẠI theo vân tay ⛔ dùng được: yêu cầu mỗi tháng khác nhau.
   `--that` đi CHÍNH đường `chay_agent_voi.ncc_cho` *(mọi chốt `FLS_CHO_GOI_API` · xác nhận dữ liệu · `FLS_NHA_CUNG_CAP`)*;
   trần TỔNG + trần MỖI THÁNG; mỗi lối thoát *(xong · vượt trần · lỗi)* ghi nhật ký CHỈ số đếm + vân tay.
⛔ Report CHỈ số đếm + vân tay (AC-5) — ⛔ giá trị ô, ⛔ phản hồi mô hình.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

import chay_agent_voi as cav  # noqa: E402
import dung_bo_thang as dbt  # noqa: E402
from fls.adapters.pm_join import DAY_NGUOI, GHEP_DUOC, DongBank, DongPM, canon_ref, moi_noi, xep_ca_lat  # noqa: E402
from fls.agent import chuoi as ch  # noqa: E402
from fls.agent import doi_chieu as dc  # noqa: E402
from fls.agent import ghep_noi_dung as gnd  # noqa: E402
from fls.agent import mo_hinh as mh  # noqa: E402
from fls.agent.o import gia_tri, mo_rong  # noqa: E402
from fls.agent.skill import nap_bo  # noqa: E402
from fls.canon.o_loi import la_o_loi  # noqa: E402
from fls.ledger.final_rule import MAC_DINH_THEO_KHOI, tinh_final  # noqa: E402

KHOI = dbt.KHOI
KHOI_FLS = ("hd", "cdt1")                    # dự đoán từ ENGINE FLS (pm_join); 5 khối còn lại từ Classifying AS-IS của RI
TM_REPORT = GOC / "docs" / "ITL" / "06_Agent" / "thang"
DO_DAI_DAU = 4                               # dấu đáp án ngắn hơn ⇒ dễ trùng chữ ngẫu nhiên (vd. "VD0") ⇒ bỏ
TRAN_THANG_MAC_DINH = 2.0

#: ⭐ Đ4 — NGHĨA THEO THÁNG của mã ô skill (skill ⛔ đổi chữ; nghĩa ở chế độ tháng ghi tại đây, report in kèm).
NHAN_O_THANG = {
    "co": "dòng RI (L1) của tháng", "chay": "dòng RI engine dựng được (PS Nợ/Có là số)",
    "map_fls": "dòng RI thuộc nhóm ghép được A·B·C (pm_join)", "pm_noi": "lệnh chi PM nối được",
    "map_now": "dòng RI có `ID PMLine` AS-IS (VLOOKUP trả được)", "day_nguoi": "dòng RI nhóm phải-người D·E·F",
    "o_parity": "ô (dòng × 7 khối) đo được — Classifying RI ⛔ ô lỗi", "o_parity_khop": "ô máy TRẢ LỜI (dự đoán ≠ rỗng)",
    "hd_parity": "dòng chạy (khối HD)", "hd_parity_khop": "dòng engine FLS dự đoán được HD",
    "loai_tu_soi": "dòng có ô lỗi Sheets ở Classifying RI", "o_go_that": "ô máy ⛔ trả lời, khối ⛔ mặc định (người gõ)",
    "o_mac_dinh": "ô máy ⛔ trả lời, khối CÓ mặc định cứng", "o_trong": "ô máy ⛔ trả lời (= gõ + mặc định)",
    "o_de": "ô lỗi Sheets ở Classifying RI", "thieu": "dòng RI engine ⛔ dựng được",
    "nguon:bank": "dòng RI (L1) — khai ↔ đếm", "nguon:so_asis": "cột VLOOKUP AS-IS của chính dòng RI (L1: N·H·S·T·Y·AB–AD)",
    "nguon:fps": "lệnh chi PM có mã khớp RI tháng", "tu_sinh · hd2 · cong · hr · plt": "khối TOÀN CỤC (⛔ theo tháng)",
}
CHEP_THANG, CHEP_TOAN_CUC = "o_chep_thang", "o_chep_toan_cuc"
NGUON_THANG = ("nguon:bank.", "nguon:so_asis.", "nguon:fps.")


def nhom_thang(ma: str) -> str:
    """Ô cửa A4 ⇒ CHÉP · THÁNG (số tính từ `dau_vao`) hay CHÉP · TOÀN CỤC (khối ⛔ theo tháng). Mã lạ ⇒ toàn cục
    (⛔ tự nhận là số của tháng khi chưa chứng minh)."""
    if (ma.startswith("voi:") and not ma.startswith("voi:tu_sinh")) or ma.startswith(NGUON_THANG):
        return CHEP_THANG
    return CHEP_TOAN_CUC


LOP = ("KHOP", "LECH", "MAY_KHONG_TRA_LOI", "MAY_DIEN_NGUOI_BO_TRONG", "CA_HAI_RONG", "O_LOI")


def _d(x: Any) -> Decimal | None:
    try:
        return None if x in (None, "", "LOI") else Decimal(str(x))
    except InvalidOperation:
        return None


def _chuan(v: Any) -> str | None:
    s = "" if v is None else str(v).strip()
    return s or None


# ───────────────────────────── ENGINE THÁNG — CHỈ đọc `dau_vao` ─────────────────────────────
def engine_thang(dv: dict) -> dict[str, Any]:
    """`dau_vao` của MỘT tháng ⇒ (`voi` cùng mã ô skill · `nguon` · dự đoán từng dòng). ⛔ tham số đáp án (AC-4)."""
    m, ri, pmr = dv["thang"], dv["ri"], dv["pm"]
    bank, hong = [], 0
    for x in ri:
        a, b = _d(x["no"]), _d(x["co"])
        if a is None or b is None:
            hong += 1
            continue
        bank.append(DongBank(x["dong"], canon_ref(x["so_ct"] or ""), a + b, x["cur"] or ""))
    pm = [DongPM(p["dong"], p["slip"] or "", p["line"] or "", _d(p["tien"]), p["cur"] or "", p["status"] or "",
                 canon_ref(p["ref_tho"] or ""), p["hd"] or None, p["cdt1"] or None) for p in pmr]
    pm_line = {p.line: p for p in pm}
    nhom, tk = xep_ca_lat(bank, pm)
    hinh: dict[int, str] = {}
    line_cua: dict[int, set] = defaultdict(set)
    for n in nhom:
        for b in n.bank:
            hinh[b.dong_sheet] = n.hinh
        if n.ghep_duoc:
            for dong_b, line, _t in moi_noi(n):
                line_cua[dong_b].add(line)
    chay = {b.dong_sheet for b in bank}
    du_doan: dict[int, dict] = {}
    o = Counter()
    khoi_dem = {k: [0, 0] for k in KHOI}
    for x in ri:
        if x["dong"] not in chay:
            continue
        fin, loi_dong = {}, False
        for k in KHOI:
            if k in KHOI_FLS:
                vals = {_chuan(getattr(pm_line[ln], k)) for ln in line_cua.get(x["dong"], ())} - {None}
                fin[k] = next(iter(vals)) if len(vals) == 1 else None
                o["o_parity"] += 1
            else:
                cls = x["cls"].get(k)
                if la_o_loi(cls):
                    fin[k] = None
                    o["o_de"] += 1
                    loi_dong = True
                    continue
                fin[k] = tinh_final(_chuan(cls), None)
                o["o_parity"] += 1
            if fin[k] is not None:
                o["o_parity_khop"] += 1
            elif MAC_DINH_THEO_KHOI.get(k) is not None:
                o["o_mac_dinh"] += 1
                khoi_dem[k][1] += 1
            else:
                o["o_go_that"] += 1
                khoi_dem[k][0] += 1
        o["loai_tu_soi"] += loi_dong
        o["hd_parity"] += 1
        o["hd_parity_khop"] += fin["hd"] is not None
        du_doan[x["dong"]] = {"hinh": hinh.get(x["dong"]), "final": fin}
    lines = set().union(*line_cua.values()) if line_cua else set()
    ky = {"co": len(ri), "chay": len(chay),
          "map_fls": sum(1 for d in chay if hinh.get(d) in GHEP_DUOC),
          "day_nguoi": sum(1 for d in chay if hinh.get(d) in DAY_NGUOI), "pm_noi": len(lines),
          "map_now": sum(1 for x in ri if x.get("id_pmline") and not la_o_loi(x["id_pmline"])),
          **{k: o[k] for k in ("o_parity", "o_parity_khop", "hd_parity", "hd_parity_khop", "loai_tu_soi",
                               "o_go_that", "o_mac_dinh")}}
    voi = {"theo_ky": {m: ky}, "khoi_theo_ky": {m: {k: list(v) for k, v in khoi_dem.items()}},
           "tong": {**ky, "o_trong": o["o_go_that"] + o["o_mac_dinh"], "o_de": o["o_de"]},
           "bank_tong": {"dong_theo_hinh": dict(sorted(tk.dong_theo_hinh.items()))},
           "pm_tong": {"pm_noi_tong": len(lines), "pm_co_ref": sum(1 for p in pm if p.ref)},
           "dat_hd1": {"theo_ky": {m: {"thieu": hong, "dat": hong == 0}}, "dem": {"thieu": hong},
                       "so_ky_dat": int(hong == 0), "mau_so": {"so_ky": 1}}}
    khai = dv.get("khai") or {}
    nguon = {"bank": {"so_dong": khai.get("so_dong_ri"), "dem_dong": len(ri),
                      "van_tay": dbt.van_tay([[x["dong"], x["khoa"]] for x in ri])},
             "so_asis": {"so_dong": khai.get("so_dong_ri"), "dem_dong": len(ri),
                         "van_tay": dbt.van_tay([[x["dong"], x["id_pmline"], x["cls"]] for x in ri])},
             "fps": {"so_dong": khai.get("so_dong_pm"), "dem_dong": len(pmr),
                     "van_tay": dbt.van_tay(pmr), "co_ref": sum(1 for p in pm if p.ref)}}
    return {"voi": voi, "nguon": nguon, "du_doan": du_doan}


def _toan_cuc() -> dict[str, Any]:
    """Phần TOÀN CỤC (⛔ theo tháng) — tự sinh 2026-03 · HD2 · cổng · 7 ảnh hr/plt: CHÍNH đường của `chay_agent_voi`."""
    may = cav.dung_may()
    return {"tu_sinh": (may.get("voi") or {}).get("tu_sinh"), "hd2": may.get("hd2"), "cong": may.get("cong"),
            "nguon": {k: v for k, v in (may.get("nguon") or {}).items() if k not in ("bank", "so_asis", "fps")}}


def may_thang(dv: dict, tc: dict) -> dict[str, Any]:
    """Số MÁY cho cửa A4 — gọi engine LẦN NỮA, độc lập với lần công cụ agent gọi."""
    e = engine_thang(dv)
    voi = {**e["voi"], "tu_sinh": tc["tu_sinh"]}
    return {"voi": voi, "hd2": tc["hd2"], "cong": tc["cong"], "nguon": {**e["nguon"], **(tc["nguon"] or {})}}


def cong_cu_thang(dv: dict, tc: dict, ca: dict) -> dict[str, Callable[[], dict]]:
    """Sổ công cụ cho MỘT tháng — CHỈ `dau_vao` + phần toàn cục; đáp án ⛔ được truyền vào đây (AC-4)."""
    dem: dict[str, Any] = {}

    def du() -> dict:
        if "e" not in dem:
            e = engine_thang(dv)
            dem["e"] = {"voi": {**e["voi"], "tu_sinh": tc["tu_sinh"]}, "hd2": tc["hd2"], "cong": tc["cong"],
                        "nguon": {**e["nguon"], **(tc["nguon"] or {})}, "du_doan": e["du_doan"]}
        return dem["e"]

    def theo_mau(skill_ma: str) -> Callable[[], dict]:
        def f() -> dict:
            ag, _, sk = skill_ma.partition("/")
            s = [x for x in nap_bo(ag) if x.ma == sk][0]
            d = du()
            return {mm: gia_tri(mm, d) for mau in s.mau_o for mm in mo_rong(mau, d)}
        return f

    cc: dict[str, Callable[[], dict]] = {}
    for ten, sk in (("nguon_bank", "A1_RI/01_nguon_bank"), ("nguon_fps", "A1_RI/02_nguon_fps"),
                    ("nguon_h1000", "A1_RI/03_nguon_h1000"), ("nguon_plt", "A1_RI/04_nguon_plt"),
                    ("dong_chuan", "A2_PR_MAP/01_dong_chuan"), ("ghep_ref", "A2_PR_MAP/02_ghep_ref"),
                    ("hang_cho", "A2_PR_MAP/03_hang_cho_nguoi"), ("final_7_khoi", "A3_SI_ITL/01_final_7_khoi"),
                    ("vung_sua", "A3_SI_ITL/02_vung_sua"), ("tu_sinh", "A3_SI_ITL/03_tu_sinh"),
                    ("phan_bo_bao_cao", "A3_SI_ITL/04_phan_bo_bao_cao"), ("cong_hd1", "A4_AUDITOR/02_cong_hd1"),
                    ("cong_hd2", "A4_AUDITOR/03_cong_hd2")):
        cc[ten] = theo_mau(sk)
    cc["ung_vien_ghep"] = lambda: cav.o_ca(ca)
    cc["__du_doan__"] = lambda: du()["du_doan"]          # ⛔ gửi mô hình (tên ⛔ skill nào khai) — A4 đọc
    return cc


# ───────────────────────────── A4 — so với ĐÁP ÁN NGƯỜI ─────────────────────────────
def lop_o(du: str | None, fin: str | None) -> str:
    if la_o_loi(fin):
        return "O_LOI"
    a, b = _chuan(du), _chuan(fin)
    if a is None and b is None:
        return "CA_HAI_RONG"
    if a is None:
        return "MAY_KHONG_TRA_LOI"
    if b is None:
        return "MAY_DIEN_NGUOI_BO_TRONG"
    return "KHOP" if a == b else "LECH"


def so_dap_an(du_doan: dict[int, dict], dv: dict, da: dict) -> dict[str, Any]:
    """Từng dòng/ô dự đoán ↔ `Final` sổ + CCR. Mẫu số = dòng ĐÁP ÁN (sổ) của tháng."""
    ri, itl = dv["ri"], da["itl"]
    ghep = dbt.ghep_ri_itl(ri, itl)                     # {dòng RI: dòng sổ}
    so_cua = {x["dong"]: x for x in itl}
    lop = Counter()
    lop_khoi = {k: Counter() for k in KHOI}
    dong_khop = bi_noi = 0
    for d_ri, d_so in ghep.items():
        p = du_doan.get(d_ri)
        f = so_cua[d_so]["final"]
        ls = []
        for k in KHOI:
            c = lop_o(p["final"].get(k) if p else None, f.get(k))
            lop[c] += 1
            lop_khoi[k][c] += 1
            ls.append(c)
        dong_khop += all(c in ("KHOP", "CA_HAI_RONG") for c in ls)
        if p and p["hinh"] in DAY_NGUOI and any(p["final"].get(k) is not None for k in KHOI_FLS):
            bi_noi += 1
    k_ccr, ri_thieu, ccr_thua = dbt.ghep_ri_ccr(ri, da["ccr"]["gd"])
    ngay = da["ccr"]["ngay"]
    ds = float(da["ccr"].get("dung_sai_dif", dbt.DUNG_SAI_DIF))
    dif_so = [x for x in ngay if isinstance(x["dif"], (int, float))]
    return {"dong": {"mau_so": len(itl), "ghep": len(ghep), "khop": dong_khop,
                     "so_thieu_ri": len(itl) - len(ghep), "ri_thua": len(ri) - len(ghep)},
            "o": {"so": sum(lop.values()), **{c: lop.get(c, 0) for c in LOP}},
            "o_theo_khoi": {k: {c: v.get(c, 0) for c in LOP} for k, v in lop_khoi.items()},
            "phai_nguoi_bi_noi": bi_noi,
            "ccr": {"gd_mau_so": len(da["ccr"]["gd"]), "gd_khop": k_ccr, "ri_thieu_ccr": ri_thieu, "ccr_thua": ccr_thua,
                    "ngay": len(ngay), "ngay_dif_so": len(dif_so),
                    "ngay_trong_dung_sai": sum(1 for x in dif_so if abs(x["dif"]) <= ds)}}


# ───────────────────────────── AC-4 — dấu đáp án lọt vào yêu cầu ─────────────────────────────
class GhiYeuCau:
    """Bọc nhà cung cấp: giữ CHUỖI JSON mọi yêu cầu (chỉ trong bộ nhớ, ⛔ ghi đĩa) để đếm dấu đáp án."""

    def __init__(self, goc: Any):
        self.goc, self.yeu_cau = goc, []
        self.ten = getattr(goc, "ten", "?")
        if hasattr(goc, "nhat_ky"):
            self.nhat_ky = goc.nhat_ky

    def goi(self, yc: dict) -> dict:
        self.yeu_cau.append(json.dumps(yc, ensure_ascii=False, sort_keys=True))
        return self.goc.goi(yc)


def dau_dap_an(dv: dict, da: dict) -> set[str]:
    """Chuỗi CHỈ có ở đáp án: ô Final khác rỗng ⛔ xuất hiện trong `dau_vao` (dài ≥ DO_DAI_DAU). ⚠ ⛔ thêm vân tay
    đáp án vào tập: nó LUÔN có ⇒ tập dấu ⛔ bao giờ rỗng ⇒ cổng Đ3 "0 dấu ⇒ ⛔ đo được" chết."""
    van_dv = json.dumps(dv, ensure_ascii=False, sort_keys=True)
    return {v for x in da["itl"] for v in x["final"].values()
            if v is not None and len(v) >= DO_DAI_DAU and v not in van_dv}


def dem_lot(yeu_cau: list[str], dau: set[str]) -> int:
    return sum(1 for y in yeu_cau for d in dau if d in y)


# ───────────────────────────── chạy MỘT tháng ─────────────────────────────
def chay_mot_thang(bo: dict, ncc: dict[str, Any], tc: dict, ca: dict, dap_an_ca: dict) -> dict[str, Any]:
    dv, da = bo["dau_vao"], bo["dap_an"]
    bao = {k: GhiYeuCau(v) for k, v in ncc.items()}
    cc = cong_cu_thang(dv, tc, ca)
    may = may_thang(dv, tc)
    kc = ch.chay_chuoi(bao, cc, may, dap_an=dap_an_ca)
    o_all = [o for a in kc.agents for o in a.o]
    tom = {n: dc.tom_tat([o for o in o_all if nhom_thang(o.ma) == n]) for n in (CHEP_THANG, CHEP_TOAN_CUC)}
    qua_a3 = all(a.dat_a4 for a in kc.agents if a.dn.ma in ("A1_RI", "A2_PR_MAP", "A3_SI_ITL"))
    yc = [y for b in bao.values() for y in b.yeu_cau]
    dau = dau_dap_an(dv, da)
    kq: dict[str, Any] = {
        "thang": bo["thang"], "chua_chot": bo.get("chua_chot", False),
        "van_tay": bo.get("van_tay"), "chuoi": "ĐẠT" if kc.dat else ("DỪNG: " + (kc.dung_o or "?")),
        **{n: {"khop": tom[n][dc.KHOP], "mau_so": tom[n]["mau_so"],
               "do": {k: v for k, v in tom[n].items() if k in dc.TRANG_THAI_DO and v}} for n in (CHEP_THANG, CHEP_TOAN_CUC)},
        "ac4": {"so_dau": len(dau), "so_yeu_cau": len(yc), "lot": dem_lot(yc, dau)},
    }
    a2 = [a for a in kc.agents if a.dn.ma == "A2_PR_MAP"]
    g0 = None
    if a2:
        ks = [k for k in a2[0].skills if k.skill.loai == "bong"]
        if ks and ks[0].ra is not None:
            phang = {f"noi:{c}.{f}": v for c, b in dap_an_ca["noi"].items() for f, v in b.items()}
            g0 = gnd.tong_hop(gnd.cham(ks[0].ra, phang))
    kq["g0_a2_04"] = g0
    if qua_a3:
        kq["dap_an"] = so_dap_an(cc["__du_doan__"](), dv, da)
    else:
        kq["dap_an"] = None
        kq["dap_an_ly_do"] = "chuỗi DỪNG trước khi qua cửa A3 ⇒ ⛔ chấm với đáp án người"
    nk = cav.nhat_ky_cua(ncc)
    kq["chi_phi"] = mh.tong_nhat_ky(nk) if nk else {"so_goi": 0, "token_vao": 0, "token_ra": 0, "chi_phi_usd": 0}
    return kq


def ncc_thang(che_do: str, tran: float | None, nhat_ky: list | None) -> dict[str, Any]:
    if che_do == "that":
        return cav.ncc_cho("that", True, tran_usd=tran, nhat_ky=nhat_ky)
    return cav.ncc_cho("gia", False)


def dat_thang(kq: dict) -> list[str]:
    """Đ5 — `mong` của MỘT tháng: chuỗi ĐẠT · AC-4 lọt 0 trên tập dấu ≠ ∅ · phải-người bị nối 0 · mẫu số > 0."""
    loi = []
    if kq["chuoi"] != "ĐẠT":
        loi.append(kq["chuoi"][:120])
    if kq["ac4"]["so_dau"] == 0:
        loi.append("AC-4 ⛔ đo được (0 dấu đáp án)")
    if kq["ac4"].get("so_yeu_cau", 0) == 0:          # `THANG-R1-03`: 0 yêu cầu ⇒ phép đếm lọt chạy trên tập rỗng (Đ3)
        loi.append("AC-4 ⛔ đo được (0 yêu cầu gửi mô hình được ghi)")
    if kq["ac4"]["lot"]:
        loi.append(f"AC-4 lọt {kq['ac4']['lot']} dấu đáp án vào yêu cầu mô hình")
    da = kq.get("dap_an")
    if da is not None:
        if da["dong"]["mau_so"] == 0 or da["o"]["so"] == 0:
            loi.append("mẫu số đáp án 0 (Đ3)")
        if da["phai_nguoi_bi_noi"]:
            loi.append(f"{da['phai_nguoi_bi_noi']} ca phải-để-người bị nối")
    if kq.get("g0_a2_04") and kq["g0_a2_04"].get("phai_nguoi_bi_noi"):
        loi.append(f"G0 A2.04: {kq['g0_a2_04']['phai_nguoi_bi_noi']} ca phải-để-người bị nối")
    return loi


# ───────────────────────────── report MỘT trang ─────────────────────────────
def nhan_nguon(che_do: str, kq: dict) -> str:
    if che_do != "that":
        return "GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD"
    return cav.nhan_usd({**kq["chi_phi"], "duong": kq["chi_phi"].get("duong") or [],
                         "ngay_tra_gia": kq["chi_phi"].get("ngay_tra_gia", mh.NGAY_TRA_GIA)})


#: ⭐ `THANG-R1-01/02/05` (KQ-377) — khung ĐẦU trang: phép so với người đo GÌ và ⛔ đo GÌ. Bài canh grep chữ này.
KHUNG_DAU = (
    "> ## ⚠ ĐỌC TRƯỚC — `--that` ĐO GÌ, ⛔ ĐO GÌ",
    "> **DỰ ĐOÁN SO VỚI `Final` NGƯỜI = `engine_thang`** (2/7 khối = engine FLS `pm_join` · 5/7 khối = VLOOKUP AS-IS "
    "CÓ SẴN ở RI · MID = `None`). **MÔ HÌNH CHỈ CHÉP ô công cụ ⇒ chạy `--that` ⛔ ĐỔI các cột ĐỘ PHỦ (phần ②)** — tiền "
    "thật chỉ đổi phần ① (agent chép đúng?) + token/USD.",
    "> **Khoảng trống = ĐỘ PHỦ của engine/FLS, ⛔ agent sai.** `dòng khớp 0/N` ⛔ phải điểm của mô hình.",
    "> **Điểm mù AC-4:** dấu đáp án = ô `Final` ⛔ có ở `dau_vao`; giá trị `Final` TRÙNG chữ có sẵn ở RI (vd. trùng "
    "Classifying AS-IS) ⛔ là dấu ⇒ lọt loại ấy ⛔ đo được (cột `dấu AC-4 / ô Final ≠ rỗng` ở phần ② cho thấy cỡ tập được canh).",
)


def sinh_report(ds: list[dict], che_do: str, ngay: str) -> tuple[str, dict]:
    """→ (markdown MỘT trang, json). CHỈ số đếm + vân tay. HAI phần, HAI KẾT (⛔ một chữ ĐẠT cho cả hai — R1-02)."""
    def ps(a, b):
        return f"{a}/{b}"
    dat_chep = [k for k in ds if not dat_thang(k)]
    h = ["# Report THÁNG — chuỗi 4 agent trên bộ thử quá khứ (`WO-375`)", "",
         f"Sinh bởi `tools/chay_thang_voi.py` · {ngay} · mô hình: **{'THẬT' if che_do == 'that' else 'GIẢ'}** · "
         "CHỈ số đếm + vân tay (⛔ giá trị ô).", "", *KHUNG_DAU, "",
         "## ① AGENT CHÉP ĐÚNG? *(cửa A4 MÃ · AC-4 · chi phí)*", "",
         f"**KẾT ① (chép + an toàn): {len(dat_chep)}/{len(ds)} tháng ĐẠT** — chuỗi ĐẠT · lọt đáp án 0 trên tập dấu ≠ ∅ · "
         "yêu cầu ghi > 0 · phải-người bị nối 0.", "",
         "| tháng | chuỗi | ô CHÉP · tháng khớp/mẫu | ô CHÉP · toàn cục khớp/mẫu | lọt đáp án / dấu | yêu cầu ghi | "
         "token vào/ra | USD | KẾT ① |",
         "|" + "---|" * 9]
    for k in ds:
        cp = k["chi_phi"]
        h.append(f"| {k['thang']}{' *(chua_chot)*' if k.get('chua_chot') else ''} | "
                 f"{'ĐẠT' if k['chuoi'] == 'ĐẠT' else 'DỪNG'} | {ps(k[CHEP_THANG]['khop'], k[CHEP_THANG]['mau_so'])} | "
                 f"{ps(k[CHEP_TOAN_CUC]['khop'], k[CHEP_TOAN_CUC]['mau_so'])} | {k['ac4']['lot']}/{k['ac4']['so_dau']} | "
                 f"{k['ac4'].get('so_yeu_cau', 0)} | {cp.get('token_vao', 0)}/{cp.get('token_ra', 0)} | "
                 f"{nhan_nguon(che_do, k).replace('|', '/')} | {'ĐẠT' if not dat_thang(k) else 'ĐỎ'} |")
    h += ["", "## ② ENGINE/FLS PHỦ ĐƯỢC BAO NHIÊU Ô NGƯỜI LÀM? *(⛔ điểm của agent — ⛔ có KẾT đạt/đỏ)*", "",
          "Mẫu số = dòng/ô sổ ADJUSTED của tháng. Khoảng trống = độ phủ, ⛔ agent sai. `--that` ⛔ đổi bảng này.", "",
          "| tháng | dòng khớp trọn 7 ô / dòng sổ | ô KHỚP / ô so | độ phủ (ô máy trả lời / ô so) | LỆCH | "
          "máy ⛔ trả lời | máy điền, người bỏ trống | ô lỗi | phải-người bị nối | dấu AC-4 / ô Final ≠ rỗng | "
          "CCR gd khớp/mẫu | DIF ngày ≤1.000/đo |",
          "|" + "---|" * 12]
    for k in ds:
        da = k.get("dap_an")
        if not da:
            h.append(f"| {k['thang']} | ⛔ chấm (chuỗi dừng) |" + " — |" * 10)
            continue
        o = da["o"]
        tra = o["KHOP"] + o["LECH"] + o["MAY_DIEN_NGUOI_BO_TRONG"]
        fin = o["so"] - o["CA_HAI_RONG"] - o["MAY_DIEN_NGUOI_BO_TRONG"]
        h.append(f"| {k['thang']}{' *(chua_chot)*' if k.get('chua_chot') else ''} | "
                 f"{ps(da['dong']['khop'], da['dong']['mau_so'])} | {ps(o['KHOP'], o['so'])} | {ps(tra, o['so'])} | "
                 f"{o['LECH']} | {o['MAY_KHONG_TRA_LOI']} | {o['MAY_DIEN_NGUOI_BO_TRONG']} | {o['O_LOI']} | "
                 f"{da['phai_nguoi_bi_noi']} | {ps(k['ac4']['so_dau'], fin)} | "
                 f"{ps(da['ccr']['gd_khop'], da['ccr']['gd_mau_so'])} | "
                 f"{ps(da['ccr']['ngay_trong_dung_sai'], da['ccr']['ngay_dif_so'])} |")
    h += ["", "⚠ cột `dấu AC-4 / ô Final ≠ rỗng`: tử số đếm GIÁ TRỊ khác nhau (⛔ ô) — thước cho điểm mù ở khung đầu.",
          "", "### Lệch theo lớp × khối (cộng mọi tháng)", "", "| khối | nguồn dự đoán | " + " | ".join(LOP) + " |",
          "|" + "---|" * (len(LOP) + 2)]
    cong = {kh: Counter() for kh in KHOI}
    for k in ds:
        for kh, v in ((k.get("dap_an") or {}).get("o_theo_khoi") or {}).items():
            cong[kh].update(v)
    for kh in KHOI:
        h.append(f"| `{kh}` | {'engine FLS `pm_join`' if kh in KHOI_FLS else 'VLOOKUP AS-IS có sẵn ở RI'} | "
                 + " | ".join(str(cong[kh].get(c, 0)) for c in LOP) + " |")
    h += ["", "## Mã ô skill — nghĩa THEO THÁNG (Đ4)", "",
          "⚠ Prompt skill ⛔ đổi (checksum) — chữ trong prompt (vd. `co` = *dòng sổ AS-IS*) là nghĩa CŨ; nghĩa tháng ở đây.",
          "", "| mã | nghĩa |", "|---|---|"]
    h += [f"| `{a}` | {b} |" for a, b in NHAN_O_THANG.items()]
    h += ["", "## Chứng minh gì / ⛔ chứng minh gì", "",
          "- ✅ ① Agent CHÉP đúng ô công cụ trên dữ liệu THÁNG (cửa A4). ⚠ Hai đường cùng gọi `engine_thang` ⇒ CHỈ bắt lỗi "
          "chép, ⛔ lỗi engine.",
          "- ✅ ② Engine FLS + VLOOKUP AS-IS của RI so với ô `Final` NGƯỜI chốt — từng dòng/ô, ⛔ vòng tròn; đây là ĐỘ PHỦ.",
          "- ✅ AC-4: dấu đáp án (ô Final ⛔ có ở RI) lọt vào yêu cầu mô hình = cột `lọt đáp án / dấu` (điểm mù: khung đầu).",
          "- ⛔ Mô hình GIẢ ⛔ chứng minh mô hình thật CHÉP đúng — `--that` là việc của CHỦ (BG-376 §C).",
          "- ⛔ Khối `tu_sinh` · `hd2` · `cong` · hr/plt là TOÀN CỤC (⛔ theo tháng)."]
    js = {"_vi_sao": "Sinh bởi tools/chay_thang_voi.py (WO-375) — CHỈ số đếm + vân tay. ⛔ sửa tay.",
          "ngay": ngay, "che_do": che_do, "ket_chep": {"dat": len(dat_chep), "so_thang": len(ds)},
          "do_phu_khong_phai_diem_agent": True, "thang": ds}
    return "\n".join(h) + "\n", js


# ───────────────────────────── CLI ─────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="chay_thang_voi.py")
    ap.add_argument("--bo", nargs="*", help="tháng (YYYY-MM); vắng ⇒ mọi tháng của bản khai")
    ap.add_argument("--that", action="store_true", help="API THẬT — mọi chốt của mo_hinh (CHỦ chạy)")
    ap.add_argument("--tran-usd", type=float, default=cav.TRAN_USD_MAC_DINH, help="trần USD ƯỚC của CẢ lượt")
    ap.add_argument("--tran-usd-thang", type=float, default=TRAN_THANG_MAC_DINH, help="trần USD ƯỚC MỖI tháng")
    ap.add_argument("--ghi", action="store_true", help="ghi docs/ITL/06_Agent/thang/REPORT_THANG.{md,json}")
    ap.add_argument("--khai", type=Path, default=dbt.TEP_KHAI)
    a = ap.parse_args(argv)
    che_do = "that" if a.that else "gia"
    try:
        tm = dbt.thu_muc_bo(tao=False)
    except dbt.LoiBo as e:
        print(str(e))
        return 2
    khai = json.loads(a.khai.read_text(encoding="utf-8")) if a.khai.exists() else {}
    cac = a.bo or sorted((khai.get("bo") or {}).keys())
    if not cac:
        print("⛔ 0 tháng (Đ3) — chạy tools/dung_bo_thang.py trước")
        return 2
    thieu = [m for m in cac if not (tm / f"{m}.json").exists()]
    if thieu:
        print(f"⛔ thiếu bộ tháng ở ${dbt.BIEN}: {thieu}")
        return 2
    tc = _toan_cuc()
    ca, dap_an_ca, _nhan = cav.bo_ca()
    ds, do, da_tieu = [], [], 0.0
    for m in cac:
        bo = dbt.nap_bo(tm, m)
        c = (khai.get("bo") or {}).get(m)
        if c and (c["van_tay_dau_vao"], c["van_tay_dap_an"]) != (dbt.van_tay(bo["dau_vao"]), dbt.van_tay(bo["dap_an"])):
            do.append(f"{m}: vân tay bộ ≠ bản khai")
            continue
        tran = None
        nk: list = []
        if che_do == "that":
            tran = min(a.tran_usd_thang, a.tran_usd - da_tieu)
            if tran <= 0:
                do.append(f"{m}: ⛔ chạy — trần TỔNG {a.tran_usd} USD đã tiêu {round(da_tieu, 4)}")
                break
        try:
            ncc = ncc_thang(che_do, tran, nk)
        except (mh.CamGoiThat, mh.ChuaDung, mh.KhongCoBanGhi) as e:
            print(f"⛔ {type(e).__name__}: {e}")
            return 2
        try:
            kq = chay_mot_thang(bo, ncc, tc, ca, dap_an_ca)
        except mh.VuotTran as e:
            cav.ghi_nhat_ky(ncc, f"thang_{m}", loi=f"VuotTran: {e}")
            do.append(f"{m}: VƯỢT TRẦN — {e}")
            break
        except Exception as e:  # noqa: BLE001 — lối thoát lỗi ⇒ nhật ký CÓ TÊN rồi dừng
            cav.ghi_nhat_ky(ncc, f"thang_{m}", loi=type(e).__name__)
            raise
        if che_do == "that":                         # lối thoát XONG hay DỪNG giữa chuỗi (vd. VuotTran bị chuỗi bắt) — có tên
            cav.ghi_nhat_ky(ncc, f"thang_{m}", loi=None if kq["chuoi"] == "ĐẠT" else kq["chuoi"][:200])
            da_tieu += float(kq["chi_phi"].get("chi_phi_usd") or 0)
        ds.append(kq)
        loi = dat_thang(kq)
        da = kq.get("dap_an") or {}
        print(f"{m}: ① chuỗi {kq['chuoi'][:60]} · chép·tháng {kq[CHEP_THANG]['khop']}/{kq[CHEP_THANG]['mau_so']} · "
              f"chép·toàn cục {kq[CHEP_TOAN_CUC]['khop']}/{kq[CHEP_TOAN_CUC]['mau_so']} · lọt {kq['ac4']['lot']}/"
              f"{kq['ac4']['so_dau']} ⇒ KẾT ① chép: {'ĐẠT' if not loi else 'ĐỎ: ' + ' · '.join(loi)} ║ ② ĐỘ PHỦ "
              f"(⛔ điểm agent): dòng khớp {(da.get('dong') or {}).get('khop')}/{(da.get('dong') or {}).get('mau_so')} · "
              f"ô KHỚP {(da.get('o') or {}).get('KHOP')}/{(da.get('o') or {}).get('so')}")
        do += [f"{m}: {x}" for x in loi]
    md, js = sinh_report(ds, che_do, date.today().isoformat())
    if a.ghi:
        TM_REPORT.mkdir(parents=True, exist_ok=True)
        (TM_REPORT / "REPORT_THANG.md").write_text(md, encoding="utf-8")
        (TM_REPORT / "REPORT_THANG.json").write_text(json.dumps(js, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                                                     encoding="utf-8")
        r = TM_REPORT / "REPORT_THANG.md"
        print(f"đã ghi {r.relative_to(GOC) if r.is_relative_to(GOC) else r}")
    print(f"KẾT ① chép: {len(ds) - len({x.split(':')[0] for x in do if x.split(':')[0] in {k['thang'] for k in ds}})}"
          f"/{len(cac)} tháng ĐẠT mong (② độ phủ ⛔ có KẾT)" + ("" if not do else " · ĐỎ: " + " | ".join(do[:6])))
    return 0 if not do and len(ds) == len(cac) else 1


if __name__ == "__main__":
    raise SystemExit(main())
