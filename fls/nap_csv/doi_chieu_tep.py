# -*- coding: utf-8 -*-
"""A4 — đối chiếu CSV RI ↔ TỆP GỐC bằng đường ĐỘC LẬP: `doi_chieu(noi_dung, ban, csv_ri) -> dict` · WO-415 · AX3 (Step 37 · AC27).

⛔⛔ ĐƯỜNG ĐỘC LẬP: tệp này ⛔ import `chuan_hoa` · ⛔ import `quy_tac_dau` (bài AST `test_doi_chieu_tep_khong_import_…` canh).
   Σ mong tính TRỰC TIẾP từ tệp gốc bằng bảng ĐẠI SỐ `khuon_anh_xa.QUY_TAC_DAU` (hệ số +1/−1), còn bộ áp dấu `quy_tac_dau.py`
   dùng mã tường minh khác. Hai nguồn chỉ chia sẻ HÀM ĐỌC số/dấu phân cách của R0 (`_doc_ri`): lỗi đọc số, nếu có, nằm ở R0 và
   đã có bài riêng ở đó. Đột biến một hệ số trong `quy_tac_dau.py` ⇒ Σ lệch ⇒ ĐỎ (AC-A3; bài `test_AC_A3_…`).

Đo (⛔ in giá trị ô — chỉ ĐẾM · TÊN CỘT · Σ gộp theo hợp đồng):
  `so_dong_goc`        = số BẢN GHI CSV sau hàng tiêu đề (kể cả dòng rỗng)                       (Đ4)
  `so_dong_rong`       = bản ghi mà MỌI ô (kể cả cột cấm) rỗng
  `so_dong_ri`         = số bản ghi RI sau hàng tiêu đề
  `so_dong_co_tien_*`  = số dòng có ≥ 1 ô tiền đọc được (gốc) / PS Nợ|PS Có khác rỗng (RI)
  `sigma`              = {no_mong · no_ri · co_mong · co_ri} (chuỗi `Decimal`); dung sai 0
Luật: 05 Σ PS Nợ lệch · 06 Σ PS Có lệch · 07 `so_goc ≠ so_ri + so_rong` hoặc số dòng có tiền lệch (dòng có tiền bị loại) ·
08 ô tiền ngoài dạng / SD-5 x = 0 · 09 quy tắc ngoài bảng đại số · 03 cột gốc ⛔ có ở tiêu đề · 01 ⛔ có hàng tiêu đề · R-DOC-01/02 ⛔ đọc được.
Phép ⛔ đo được là ĐỎ (Đ5): RI rỗng ⇒ 07 · thiếu cột PS Nợ/PS Có ở RI ⇒ 05 + 06.
⚠ GIẢ ĐỊNH: họ MỘT cột tiền (`p100` · `pe` · `pi`, `COT_TIEN_MOT`) đối chiếu `tong_mong`/`tong_ri` (luật 05); họ `plt` chỉ đối chiếu SỐ DÒNG.
⭐ 4A1 (WO-449): dạng số = dạng ĐÃ DUYỆT của bản (`dang_so_tien` · `dang_so` ở phần tử SO) — đường độc lập ⛔ suy lại; ô ngoài dạng ⇒ 08.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
from decimal import Decimal, InvalidOperation

from fls.agent.hop_dong_4a import DANG_SO
from fls.nap_csv._doc_ri import LUOC_DO, chuan_so_dang, chuan_ten, phan_cach
from fls.nap_csv.khuon_anh_xa import QUY_TAC_DAU

HO_PS = ("bank", "cash", "h1000")                           # họ có hai cột PS Nợ / PS Có
#: Họ MỘT cột tiền (RI) ⇒ Σ gộp `tong_mong`/`tong_ri` (luật 05). PLT (hai cột PE/PM Amount) chỉ đối chiếu SỐ DÒNG.
COT_TIEN_MOT = {"p100": "Tổng số tiền thanh toán (Transaction Amount)", "pe": "Số tiền cần thanh toán", "pi": "Số tiền"}
_BAD = object()
_SO_CHUAN = re.compile(r"^-?\d+(\.\d+)?$")


def _rong(luat: list[str], **kw) -> dict:
    d = {"ket": "DO", "luat": sorted(set(luat)), "so_dong_goc": 0, "so_dong_ri": 0, "so_dong_rong": 0,
         "so_dong_co_tien_goc": 0, "so_dong_co_tien_ri": 0, "sigma": {}, "o_ngoai_dang": {}}
    d.update(kw)
    return d


def _tien(s: str, dang: str):
    """Chữ tiền ⇒ Decimal | None (rỗng) | _BAD. Đọc theo dạng ĐÃ DUYỆT (`US`/`VN` của bản — A1-05d), ô ngoài dạng ⇒ `_BAD`."""
    s = (s or "").strip()
    if not s:
        return None
    t = chuan_so_dang(s, dang)
    return Decimal(t) if t and _SO_CHUAN.match(t) else _BAD


def _chu(d: Decimal) -> str:
    return format(d, "f")


def _cot_chi_so(tieu: list[str]) -> dict[str, int]:
    """tên (NFC · casefold) → vị trí; TRÙNG ⇒ lần CUỐI (cùng quy ước `ri_thang.doc_tep`)."""
    r: dict[str, int] = {}
    for i, c in enumerate(tieu):
        if chuan_ten(c):
            r[chuan_ten(c).casefold()] = i
    return r


def _o(rec: list[str], j: int | None) -> str:
    return rec[j].strip() if j is not None and j < len(rec) else ""


def doi_chieu(noi_dung: bytes, ban: dict, csv_ri: str) -> dict:
    ho, ma = ban.get("ho"), ban.get("quy_tac_dau")
    if not isinstance(ho, str) or not isinstance(ma, (str, type(None))):
        return _rong(["R-ANHXA-09"])                          # A0212-R1-06: rác kiểu (list/dict/số) ⇒ 09, ⛔ ngoại lệ
    ho = {"fps": "p100"}.get(ho, ho)
    hang = ban.get("hang_tieu_de")
    if ho not in LUOC_DO or not isinstance(hang, int) or isinstance(hang, bool) or hang < 1:
        return _rong(["R-ANHXA-09"])
    if ho in HO_PS and ma not in QUY_TAC_DAU:
        return _rong(["R-ANHXA-09"])
    dang_tien = ban.get("dang_so_tien")
    if not isinstance(dang_tien, dict) or any(v not in DANG_SO for v in dang_tien.values()):
        return _rong(["R-ANHXA-09"])                          # v2: dạng số ĐÃ DUYỆT là đầu vào BẮT BUỘC của đường độc lập
    try:
        van = noi_dung.decode("utf-8-sig")
    except UnicodeDecodeError:
        return _rong(["R-DOC-01"])
    try:
        bg = list(csv.reader(io.StringIO(van, newline=""), delimiter=phan_cach(van[:16384])))
    except csv.Error:
        return _rong(["R-DOC-02"])
    if hang > len(bg):
        return _rong(["R-ANHXA-01"])
    vt = _cot_chi_so(bg[hang - 1])
    du_lieu = bg[hang:]

    luat: list[str] = []
    o_loi: dict[str, int] = {}
    # ── nguồn tiền ở tệp gốc ──
    if ho in HO_PS:
        cot_goc = {"no": ban.get("cot_no"), "co": ban.get("cot_co"), "x": ban.get("cot_tien_co_dau")}
        can = ("x",) if ma == "SD-5" else ("no", "co")
    elif ho in COT_TIEN_MOT:
        item = next((c for c in ban.get("cot") or [] if isinstance(c, dict) and c.get("ri") == COT_TIEN_MOT[ho] and c.get("phep") == "SO"), None)
        cot_goc = {"x": item.get("goc") if item else None}
        can = ("x",)
    else:
        cot_goc, can = {}, ()
    chi: dict[str, int | None] = {}
    thieu = []
    for k in can:
        ten = cot_goc.get(k)
        j = vt.get(chuan_ten(ten).casefold()) if isinstance(ten, str) else None
        chi[k] = j
        if j is None:
            thieu.append(k)
    if thieu:
        luat.append("R-ANHXA-03" if all(isinstance(cot_goc.get(k), str) for k in thieu) else "R-ANHXA-09")

    # dạng số ĐÃ DUYỆT theo cột (A1-05a/d): `dang_so_tien[<cột gốc>]` (cột tiền Nợ/Có/x) · `dang_so` của phần tử SO; thiếu ⇒ 09 (⛔ suy lại)
    dang: dict[str, str] = {}
    for k in can:
        if chi.get(k) is None:
            continue
        d_ = dang_tien.get(cot_goc[k]) if ho in HO_PS else (item.get("dang_so") if item else None)
        if d_ not in DANG_SO:
            return _rong(["R-ANHXA-09"])
        dang[k] = d_
    so_goc, so_rong, co_tien_goc = len(du_lieu), 0, 0
    mong_no = mong_co = Decimal(0)
    if ho in HO_PS and not thieu:
        (src_no, hs_no), (src_co, hs_co) = QUY_TAC_DAU[ma]
    for rec in du_lieu:
        if not any(c.strip() for c in rec):
            so_rong += 1
            continue
        if thieu or not can:
            continue
        v: dict[str, object] = {}
        for k in can:
            gt = _tien(_o(rec, chi[k]), dang.get(k))
            if gt is _BAD:
                o_loi[cot_goc[k]] = o_loi.get(cot_goc[k], 0) + 1
                gt = None
            elif k == "x" and gt is not None and gt == 0 and ma == "SD-5":
                o_loi[cot_goc[k]] = o_loi.get(cot_goc[k], 0) + 1       # SD-5 x = 0 ⇒ 08
                gt = None
            v[k] = gt
        if any(x is not None for x in v.values()):
            co_tien_goc += 1
        if ho in COT_TIEN_MOT:
            if v["x"] is not None:
                mong_no += v["x"]
            continue

        def lay(nguon: str):
            if nguon == "x+":
                return v["x"] if v["x"] is not None and v["x"] > 0 else None
            if nguon == "x-":
                return v["x"] if v["x"] is not None and v["x"] < 0 else None
            return v.get(nguon)

        a, b = lay(src_no), lay(src_co)
        if a is not None:
            mong_no += hs_no * a
        if b is not None:
            mong_co += hs_co * b
    if o_loi:
        luat.append("R-ANHXA-08")
    luat = sorted(set(luat))

    # ── RI ──
    ri = list(csv.reader(io.StringIO(csv_ri, newline=""))) if csv_ri else []
    if not ri:
        luat.append("R-ANHXA-07")                                    # RI rỗng ⇒ ⛔ đo được ⇒ ĐỎ
        return _rong(luat, so_dong_goc=so_goc, so_dong_rong=so_rong, so_dong_co_tien_goc=co_tien_goc, o_ngoai_dang=o_loi,
                     sigma=_sigma(ho, mong_no, mong_co, None, None))
    rh = _cot_chi_so(ri[0])
    ri_dong = ri[1:]
    so_ri = len(ri_dong)
    if so_goc != so_ri + so_rong:
        luat.append("R-ANHXA-07")
    ri_no = ri_co = Decimal(0)
    co_tien_ri = 0
    do_ri: set[str] = set()
    if ho in HO_PS:
        j_no, j_co = rh.get("ps nợ"), rh.get("ps có")
        if j_no is None:
            do_ri.add("R-ANHXA-05")
        if j_co is None:
            do_ri.add("R-ANHXA-06")
        for rec in ri_dong:
            a, b = _o(rec, j_no), _o(rec, j_co)
            if a or b:
                co_tien_ri += 1
            for gt, ten, ma_luat in ((a, "no", "R-ANHXA-05"), (b, "co", "R-ANHXA-06")):
                if gt:
                    try:
                        d = Decimal(gt)
                    except InvalidOperation:
                        do_ri.add(ma_luat)
                        continue
                    if ten == "no":
                        ri_no += d
                    else:
                        ri_co += d
    elif ho in COT_TIEN_MOT:
        j = rh.get(COT_TIEN_MOT[ho].casefold())
        if j is None:
            do_ri.add("R-ANHXA-05")
        for rec in ri_dong:
            gt = _o(rec, j)
            if gt:
                co_tien_ri += 1
                try:
                    ri_no += Decimal(gt)
                except InvalidOperation:
                    do_ri.add("R-ANHXA-05")
    if co_tien_goc != co_tien_ri and (ho in HO_PS or ho in COT_TIEN_MOT):
        luat.append("R-ANHXA-07")                                    # dòng có tiền bị loại (hoặc thừa)
    if ho in HO_PS or ho in COT_TIEN_MOT:
        if mong_no != ri_no:
            luat.append("R-ANHXA-05")
        if ho in HO_PS and mong_co != ri_co:
            luat.append("R-ANHXA-06")
    luat += sorted(do_ri)
    luat = sorted(set(luat))
    return {"ket": "DO" if luat else "XANH", "luat": luat, "so_dong_goc": so_goc, "so_dong_ri": so_ri, "so_dong_rong": so_rong,
            "so_dong_co_tien_goc": co_tien_goc, "so_dong_co_tien_ri": co_tien_ri,
            "sigma": _sigma(ho, mong_no, mong_co, ri_no, ri_co), "o_ngoai_dang": o_loi,
            "sha256_ri": hashlib.sha256(csv_ri.encode("utf-8")).hexdigest()}


def _sigma(ho: str, mno: Decimal, mco: Decimal, rno: Decimal | None, rco: Decimal | None) -> dict[str, str]:
    if ho in HO_PS:
        s = {"no_mong": _chu(mno), "co_mong": _chu(mco)}
        if rno is not None:
            s.update({"no_ri": _chu(rno), "co_ri": _chu(rco)})
        return s
    if ho in COT_TIEN_MOT:
        s = {"tong_mong": _chu(mno)}
        if rno is not None:
            s["tong_ri"] = _chu(rno)
        return s
    return {}
