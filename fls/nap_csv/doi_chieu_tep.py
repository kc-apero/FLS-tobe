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
import datetime as dt
import hashlib
import io
import re
from decimal import Decimal, InvalidOperation

from fls.agent.hop_dong_4a import DANG_SO
from fls.nap_csv._doc_ri import LUOC_DO, chuan_so_dang, chuan_ten, phan_cach, phan_tich_ngay
from fls.nap_csv.khuon_anh_xa import QUY_TAC_DAU

HO_PS = ("bank", "cash", "h1000")                           # họ có hai cột PS Nợ / PS Có
#: Họ MỘT cột tiền (RI) ⇒ Σ gộp `tong_mong`/`tong_ri` (luật 05). PLT (hai cột PE/PM Amount) chỉ đối chiếu SỐ DÒNG.
COT_TIEN_MOT = {"p100": "Tổng số tiền thanh toán (Transaction Amount)", "pe": "Số tiền cần thanh toán", "pi": "Số tiền cần thanh toán"}
_BAD = object()
_SO_CHUAN = re.compile(r"^-?\d+(\.\d+)?$")


HO_NGAY_BO = ("bank", "cash")                               # A1-06/07: sổ Transaction Original (112 · 111) có phép BỎ dòng ⛔ ngày / lọc kỳ
_NAM_SAU = re.compile(r"^\d{1,2}/\d{1,2}/\d{4}")
_FT = re.compile(r"^FT(\d{2})(\d{3})")                       # A1-17 [GIẢ THUYẾT] Số CT `FT<yy><ddd>` (ddd = ngày thứ mấy trong năm)
_KY = re.compile(r"^(\d{4})-?(0[1-9]|1[0-2])$")


def _nhom_dem(so_dong: int = 0, no: str = "0", co: str = "0") -> dict:
    return {"so_dong": so_dong, "sigma": {"no": no, "co": co}}


def mac_dinh_a1() -> dict:
    """Khoá A1-06/07/14/15/16/17 — LUÔN có mặt (hình báo cáo ổn định, kể cả khi ĐỎ sớm). Số đếm + Σ, ⛔ giá trị ô."""
    return {"dong_bo": _nhom_dem(), "ngoai_ky": _nhom_dem(), "va_cham": {"so_nhom": 0, "so_dong": 0}, "tien_am": _nhom_dem(),
            "ref_rong": {"so_dong": 0, "sigma": "0"}, "ft_ngay": {"so_dong_co_ft": 0, "so_lech": 0}, "sigma_goc": {"no": "0", "co": "0"},
            "id_trung": {"cot": None, "so_id_trung": 0, "so_dong": 0}, "canh_bao": []}


def _rong(luat: list[str], **kw) -> dict:
    d = {"ket": "DO", "luat": sorted(set(luat)), "so_dong_goc": 0, "so_dong_ri": 0, "so_dong_rong": 0,
         "so_dong_co_tien_goc": 0, "so_dong_co_tien_ri": 0, "sigma": {}, "o_ngoai_dang": {}, **mac_dinh_a1()}
    d.update(kw)
    return d


def _ngay_iso(s: str, thu_tu: str) -> str | None:
    """Đọc ngày ĐỘC LẬP với `chuan_hoa._ngay` (cùng hàm đọc R0 `phan_tich_ngay`; `YMD` ⛔ nhận `a/b/YYYY`)."""
    if thu_tu == "YMD":
        return None if _NAM_SAU.match(s) else phan_tich_ngay(s, None)[0]
    return phan_tich_ngay(s, thu_tu)[0]


def _ngay_tu_ft(yy: str, ddd: str) -> str | None:
    n = int(ddd)
    nam = 2000 + int(yy)
    if not 1 <= n <= (366 if nam % 4 == 0 and (nam % 100 != 0 or nam % 400 == 0) else 365):
        return None
    return (dt.date(nam, 1, 1) + dt.timedelta(days=n - 1)).isoformat()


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


def doi_chieu(noi_dung: bytes, ban: dict, csv_ri: str, ky: str | None = None) -> dict:
    """`ky` (`YYYY-MM` | `YYYYMM`) — CHỈ để tách dòng ngoài kỳ của lô (A1-07, bank/cash); ⛔ có ⇒ ⛔ khái niệm ngoài kỳ."""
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
    # ── A1-06/07/14–17: cột nguồn theo bản (⛔ giá trị ra ngoài; chỉ ĐẾM + Σ) ──
    cot_ban = {c.get("ri"): c for c in ban.get("cot") or [] if isinstance(c, dict)}

    def vi_tri_ri(ri: str) -> int | None:
        c = cot_ban.get(ri)
        return vt.get(chuan_ten(c["goc"]).casefold()) if c and isinstance(c.get("goc"), str) else None

    c_ngay = cot_ban.get("Ngày chứng từ")
    j_ngay = vi_tri_ri("Ngày chứng từ") if ho in HO_NGAY_BO and c_ngay and c_ngay.get("phep") == "NGAY" else None
    tt_ngay = c_ngay.get("thu_tu") if c_ngay else None
    m_ky = _KY.match(ky) if isinstance(ky, str) else None
    ky_chuan = f"{m_ky.group(1)}-{m_ky.group(2)}" if m_ky else None
    j_ref = vi_tri_ri("Số chứng từ") if ho in HO_NGAY_BO else (vi_tri_ri("Reference number") if ho == "p100" else None)
    j_src = vi_tri_ri("Tài khoản") if ho == "bank" else None
    j_id = vi_tri_ri("ID PMLine") if ho == "p100" else None                 # A1-09 (R1-03): `ID PMLine` trùng ⇒ ĐỎ
    dem_id: dict[str, int] = {}
    j_no_raw = chi.get("no") if ho in HO_PS else None
    j_co_raw = chi.get("co") if ho in HO_PS else None
    so_bo = so_ngoai = 0
    bo_no = bo_co = ng_no = ng_co = Decimal(0)
    goc_no = goc_co = Decimal(0)
    am_n, am_no, am_co = 0, Decimal(0), Decimal(0)
    ref_n, ref_tong = 0, Decimal(0)
    ft_n = ft_lech = 0
    va_cham: dict[tuple, set[str]] = {}
    va_cham_dong: dict[tuple, int] = {}
    for rec in du_lieu:
        if not any(c.strip() for c in rec):
            so_rong += 1
            continue
        if j_id is not None and _o(rec, j_id):
            dem_id[_o(rec, j_id)] = dem_id.get(_o(rec, j_id), 0) + 1       # ô rỗng ⛔ tính trùng
        if thieu or not can:
            continue
        v: dict[str, object] = {}
        for k in can:
            gt = _tien(_o(rec, chi[k]), dang[k])
            if gt is _BAD:
                o_loi[cot_goc[k]] = o_loi.get(cot_goc[k], 0) + 1
                gt = None
            elif k == "x" and gt is not None and gt == 0 and ma == "SD-5":
                o_loi[cot_goc[k]] = o_loi.get(cot_goc[k], 0) + 1       # SD-5 x = 0 ⇒ 08
                gt = None
            v[k] = gt

        def lay(nguon: str):
            if nguon == "x+":
                return v["x"] if v["x"] is not None and v["x"] > 0 else None
            if nguon == "x-":
                return v["x"] if v["x"] is not None and v["x"] < 0 else None
            return v.get(nguon)

        if ho in COT_TIEN_MOT:
            a, b = v["x"], None
            ps_no, ps_co = (v["x"] or Decimal(0)), Decimal(0)
        else:
            a, b = lay(src_no), lay(src_co)
            ps_no = hs_no * a if a is not None else Decimal(0)
            ps_co = hs_co * b if b is not None else Decimal(0)
        goc_no += ps_no
        goc_co += ps_co
        # A1-16: dòng PM `Reference number` rỗng (CHỈ đếm; Σ = tiền dòng ấy)
        if ho == "p100" and j_ref is not None and not _o(rec, j_ref):
            ref_n += 1
            ref_tong += ps_no
        # A1-15: dòng Cash không có tiền > 0 (AS-IS bỏ im lặng)
        if ho == "cash" and j_no_raw is not None and j_co_raw is not None and not any(x is not None and x > 0 for x in (v.get("no"), v.get("co"))):
            am_n += 1
            am_no += v.get("no") or Decimal(0)
            am_co += v.get("co") or Decimal(0)
        # ngày của dòng — A1-06 (⛔ ngày ⇒ BỎ) · A1-07 (ngoài kỳ ⇒ chỉ báo, ⛔ vào RI) · A1-17 (FT ↔ ngày)
        iso = None
        if j_ngay is not None:
            s_ngay = _o(rec, j_ngay)
            if not s_ngay:
                so_bo += 1
                bo_no += ps_no
                bo_co += ps_co
                continue
            iso = _ngay_iso(s_ngay, tt_ngay) if isinstance(tt_ngay, str) else None
            if iso is None:
                o_loi[c_ngay["goc"]] = o_loi.get(c_ngay["goc"], 0) + 1       # ô ngày ngoài dạng đã duyệt ⇒ 08 (⛔ nuốt vào dòng bỏ)
            elif ky_chuan is not None and iso[:7] != ky_chuan:
                so_ngoai += 1
                ng_no += ps_no
                ng_co += ps_co
                continue
        if ho in HO_NGAY_BO and j_ref is not None and iso is not None:
            m = _FT.match(_o(rec, j_ref))
            if m:
                ft_n += 1
                if _ngay_tu_ft(m.group(1), m.group(2)) != iso:
                    ft_lech += 1
        # A1-14: va chạm khoá BANK (cùng ngày·Debit·Credit·Ref ở ≥ 2 Source)
        if ho == "bank" and None not in (j_ngay, j_ref, j_src, j_no_raw, j_co_raw):
            khoa = (_o(rec, j_ngay), _o(rec, j_no_raw), _o(rec, j_co_raw), _o(rec, j_ref))
            va_cham.setdefault(khoa, set()).add(_o(rec, j_src))
            va_cham_dong[khoa] = va_cham_dong.get(khoa, 0) + 1
        if any(x is not None for x in v.values()):
            co_tien_goc += 1
        mong_no += ps_no
        mong_co += ps_co
    if o_loi:
        luat.append("R-ANHXA-08")
    trung = {k_: n_ for k_, n_ in dem_id.items() if n_ >= 2}
    if trung:
        luat.append("R-A1-PMLINE-TRUNG")                                    # A1-09: ID đánh số lại ở nguồn ⇒ gắn nhầm trạng thái duyệt — ĐỎ có tên
    luat = sorted(set(luat))

    # ── RI ──
    ri = list(csv.reader(io.StringIO(csv_ri, newline=""))) if csv_ri else []
    ban_a1 = mac_dinh_a1()
    ban_a1.update({"dong_bo": _nhom_dem(so_bo, _chu(bo_no), _chu(bo_co)), "ngoai_ky": _nhom_dem(so_ngoai, _chu(ng_no), _chu(ng_co)),
                   "va_cham": {"so_nhom": sum(1 for x in va_cham.values() if len(x) >= 2),
                               "so_dong": sum(va_cham_dong[k] for k, x in va_cham.items() if len(x) >= 2)},
                   "tien_am": _nhom_dem(am_n, _chu(am_no), _chu(am_co)), "ref_rong": {"so_dong": ref_n, "sigma": _chu(ref_tong)},
                   "ft_ngay": {"so_dong_co_ft": ft_n, "so_lech": ft_lech}, "sigma_goc": {"no": _chu(goc_no), "co": _chu(goc_co)},
                   "id_trung": {"cot": cot_ban["ID PMLine"]["goc"] if j_id is not None else None, "so_id_trung": len(trung),
                                "so_dong": sum(trung.values())}})
    canh: list[dict] = []
    if ban_a1["va_cham"]["so_dong"]:
        canh.append({"ma": "R-A1-VA-CHAM", "cot": cot_ban["Tài khoản"]["goc"], "so_o": ban_a1["va_cham"]["so_dong"]})
    if am_n:
        canh.append({"ma": "R-A1-TIEN-AM", "cot": f"{cot_goc['no']}/{cot_goc['co']}", "so_o": am_n})
    if ref_n:
        canh.append({"ma": "R-A1-REF-RONG", "cot": cot_ban["Reference number"]["goc"], "so_o": ref_n})
    if ft_lech:
        canh.append({"ma": "R-A1-FT-NGAY", "cot": cot_ban["Số chứng từ"]["goc"], "so_o": ft_lech})
    ban_a1["canh_bao"] = canh
    if not ri:
        luat.append("R-ANHXA-07")                                    # RI rỗng ⇒ ⛔ đo được ⇒ ĐỎ
        return _rong(luat, so_dong_goc=so_goc, so_dong_rong=so_rong, so_dong_co_tien_goc=co_tien_goc, o_ngoai_dang=o_loi,
                     sigma=_sigma(ho, mong_no, mong_co, None, None), **ban_a1)
    rh = _cot_chi_so(ri[0])
    ri_dong = ri[1:]
    so_ri = len(ri_dong)
    if so_goc != so_ri + so_rong + so_bo + so_ngoai:                # A1-08: gốc = RI + rỗng + bỏ + ngoài kỳ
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
            "sha256_ri": hashlib.sha256(csv_ri.encode("utf-8")).hexdigest(), **ban_a1}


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
