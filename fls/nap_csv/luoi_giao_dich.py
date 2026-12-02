# -*- coding: utf-8 -*-
"""Lưới GIAO DỊCH của một lô — `dung_luoi(tep_ri) -> dict` · 4A1 · A1-13 (WO-449 · rules v2 §3).

⭐ Màn Giao dịch = MỘT lưới CHỈ ĐỌC mọi dòng RI của lô (mọi họ). Hàm này THUẦN (⛔ kho · ⛔ mạng · ⛔ mô hình): nhận các RI đã chuẩn hoá,
   trả `{cot, dong, …}` để cửa API (`GET /lo/{lo_id}/giao-dich`) đưa cho màn. ⛔ tính tiền bằng `float` (tổng là `Decimal` ⇒ chuỗi).
⭐ Cột CỐ ĐỊNH 11 = 7 cột lõi (`COT_7` = KEY7: ngày · số CT · diễn giải · tiền tệ · PS Nợ · PS Có · tài khoản) + `Họ` + `Tệp` + `Dòng gốc` + `Trạng thái`.
   Họ ⛔ có đủ 7 cột lõi (p100 · pe · pi · plt) ⇒ `ANH_XA_7` chọn cột RI nào đứng ở cột lõi nào (⚠ GIẢ ĐỊNH ghi BG-450: `p100` PS Nợ = tổng số
   tiền · `plt` PS Nợ/PS Có = PE/PM Amount — nhãn `Họ` + `Trạng thái` giúp người đọc ⛔ nhầm đó là Nợ/Có kế toán); ô ⛔ có nguồn ⇒ rỗng.
⭐ `Trạng thái` tính CHỈ từ chính dòng RI (⛔ cần tệp gốc): `OK` · `MA_TK_RONG` · `VA_CHAM` · `FT_LECH` · `TIEN_AM` · `REF_RONG` (ghép bằng ` · `).
⭐ `Dòng gốc` = số thứ tự BẢN GHI của tệp gốc (tính cả dòng tiêu đề/đệm) — `chuan_hoa` trả `dong_goc_ri` (các đoạn `[đầu, cuối]`); tệp RI sẵn (⛔ có
   gốc) ⇒ `Dòng gốc` = số thứ tự dòng dữ liệu của chính tệp (⚠ khai ở BG-450).
Trần `GIOI_HAN_DONG` dòng: vượt ⇒ cắt + `bi_cat = True` + `so_dong_tong` (Đ3: ⛔ im lặng bỏ).
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import re
from decimal import Decimal, InvalidOperation

from fls.agent import hop_dong_4a as H

COT_7 = ("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản")
COT_LUOI = COT_7 + ("Họ", "Tệp", "Dòng gốc", "Trạng thái")
GIOI_HAN_DONG = 20000
TRANG_THAI = ("OK", "MA_TK_RONG", "VA_CHAM", "FT_LECH", "TIEN_AM", "REF_RONG")
RI_THEO_HO = {"bank": H.RI_TIEN, "cash": H.RI_TIEN, "p100": H.RI_P100, "pe": H.RI_PE, "pi": H.RI_PI, "h1000": H.RI_H1000, "plt": H.RI_PLT}
#: cột lõi → cột RI nguồn, THEO HỌ (`None` = ⛔ nguồn ⇒ ô rỗng). bank · cash · h1000 có đủ 7 cột lõi.
_CUNG = {c: c for c in COT_7}
ANH_XA_7: dict[str, dict[str, str | None]] = {
    "bank": _CUNG, "cash": _CUNG, "h1000": _CUNG,
    "p100": {"Ngày chứng từ": "Timestamp", "Số chứng từ": "Reference number", "Diễn giải": "ID PMLine",
             "Đơn vị tiền tệ": "Đơn vị tiền tệ (Currency)", "PS Nợ": "Tổng số tiền thanh toán (Transaction Amount)", "PS Có": None, "Tài khoản": None},
    "pe": {"Ngày chứng từ": "Thời điểm bắt đầu sử dụng dịch vụ", "Số chứng từ": "ID PELine", "Diễn giải": "Loại giao dịch (Payment Type)",
           "Đơn vị tiền tệ": "Đơn vị tiền tệ (Currency)", "PS Nợ": "Số tiền cần thanh toán", "PS Có": None, "Tài khoản": None},
    "pi": {"Ngày chứng từ": "Thời điểm bắt đầu sử dụng dịch vụ", "Số chứng từ": "ID PILine", "Diễn giải": "Ghi chú (nếu có)",
           "Đơn vị tiền tệ": None, "PS Nợ": "Số tiền cần thanh toán", "PS Có": None, "Tài khoản": None},
    "plt": {"Ngày chứng từ": "Thời điểm bắt đầu sử dụng dịch vụ", "Số chứng từ": "Khoá B", "Diễn giải": "ITL ID",
            "Đơn vị tiền tệ": None, "PS Nợ": "PE Amount", "PS Có": "PM Amount", "Tài khoản": None},
}
_FT = re.compile(r"^FT(\d{2})(\d{3})")


def nhan_ho_ri(tieu_de: list[str], dong_dau: dict[str, str] | None = None) -> str | None:
    """Họ của MỘT tệp RI theo TIÊU ĐỀ (khớp NGUYÊN `RI_*`). `RI_TIEN` dùng chung bank/cash ⇒ phân bằng `Sổ` (111 ⇒ cash, còn lại ⇒ bank).
    ⛔ khớp ⇒ `None` (người gọi ĐỎ có tên, ⛔ đoán)."""
    t = tuple(tieu_de)
    if t == H.RI_TIEN:
        return "cash" if (dong_dau or {}).get("Sổ") == H.SO_CUA_HO["cash"] else "bank"
    for ho in ("p100", "pe", "pi", "h1000", "plt"):
        if t == RI_THEO_HO[ho]:
            return ho
    return None


def _so(s: str) -> Decimal | None:
    try:
        return Decimal(s) if s else None
    except InvalidOperation:
        return None


def _ngay_ft(yy: str, ddd: str) -> str | None:
    n, nam = int(ddd), 2000 + int(yy)
    if not 1 <= n <= (366 if nam % 4 == 0 and (nam % 100 != 0 or nam % 400 == 0) else 365):
        return None
    return (dt.date(nam, 1, 1) + dt.timedelta(days=n - 1)).isoformat()


def _doc(csv_ri: str) -> tuple[list[str], list[list[str]]]:
    r = list(csv.reader(io.StringIO(csv_ri, newline="")))
    return (r[0], r[1:]) if r else ([], [])


def _mo_rong_doan(doan: list[list[int]] | None, n: int) -> list[int]:
    """`[[đầu, cuối], …]` ⇒ danh sách số dòng gốc; ⛔ khớp số dòng RI ⇒ lùi về số thứ tự 1…n (⛔ bịa số dòng)."""
    if doan:
        ds = [i for a, b in doan for i in range(int(a), int(b) + 1)]
        if len(ds) == n:
            return ds
    return list(range(1, n + 1))


def dung_luoi(tep_ri: list[dict], gioi_han: int = GIOI_HAN_DONG) -> dict:
    """`tep_ri` = `[{ten, csv_ri, ho?, dong_goc?}]`. Trả `{cot, dong, so_dong, so_dong_tong, bi_cat, dem_theo_ho, dem_theo_trang_thai, tong_theo_tien_te,
    tep_do}`; `dong` = danh sách hàng, mỗi hàng là list đủ `COT_LUOI` (chuỗi). Tệp có tiêu đề ⛔ nhận ra ⇒ vào `tep_do` (tên tệp, ⛔ giá trị)."""
    dong: list[list[str]] = []
    dem_ho: dict[str, int] = {}
    dem_tt: dict[str, int] = {}
    tong: dict[str, dict[str, dict[str, Decimal]]] = {}              # {họ: {tiền tệ: {no, co}}}
    tep_do: list[str] = []
    tong_dong = 0
    for t in tep_ri:
        tieu, hang = _doc(t.get("csv_ri") or "")
        chi = {c: i for i, c in enumerate(tieu)}
        dau = dict(zip(tieu, hang[0])) if hang else None
        ho = t.get("ho") or nhan_ho_ri(tieu, dau)
        if ho not in RI_THEO_HO or tuple(tieu) != RI_THEO_HO[ho]:
            tep_do.append(str(t.get("ten")))
            continue
        goc = _mo_rong_doan(t.get("dong_goc"), len(hang))
        nguon = ANH_XA_7[ho]
        ps = []
        # ── trạng thái theo dòng ──
        theo_khoa: dict[tuple, set[str]] = {}
        if ho == "bank":
            for r in hang:
                theo_khoa.setdefault((r[chi["Ngày chứng từ"]], r[chi["PS Nợ"]], r[chi["PS Có"]], r[chi["Số chứng từ"]]), set()).add(r[chi["Tài khoản"]])
        for k, r in enumerate(hang):
            v = {c: (r[chi[nguon[c]]] if nguon[c] is not None and chi.get(nguon[c]) is not None and chi[nguon[c]] < len(r) else "") for c in COT_7}
            tt: list[str] = []
            if ho in H.SO_CUA_HO and not r[chi["Mã TK"]]:
                tt.append("MA_TK_RONG")
            if ho == "bank" and len(theo_khoa[(r[chi["Ngày chứng từ"]], r[chi["PS Nợ"]], r[chi["PS Có"]], r[chi["Số chứng từ"]])]) >= 2:
                tt.append("VA_CHAM")
            if ho in H.SO_CUA_HO:
                m = _FT.match(v["Số chứng từ"])
                if m and v["Ngày chứng từ"] and _ngay_ft(m.group(1), m.group(2)) != v["Ngày chứng từ"]:
                    tt.append("FT_LECH")
            if ho == "cash" and not any((x := _so(v[c])) is not None and x > 0 for c in ("PS Nợ", "PS Có")):
                tt.append("TIEN_AM")
            if ho == "p100" and not r[chi["Reference number"]].strip():
                tt.append("REF_RONG")
            ma_tt = " · ".join(tt) if tt else "OK"
            for c in tt or ["OK"]:
                dem_tt[c] = dem_tt.get(c, 0) + 1
            dem_ho[ho] = dem_ho.get(ho, 0) + 1
            tong_dong += 1
            no, co = _so(v["PS Nợ"]), _so(v["PS Có"])
            if ho in H.SO_CUA_HO or ho == "h1000":                                  # Σ Nợ/Có CHỈ ở họ có cặp Nợ/Có kế toán
                te = v["Đơn vị tiền tệ"] or "—"
                s = tong.setdefault(ho, {}).setdefault(te, {"no": Decimal(0), "co": Decimal(0)})        # R1-05: Σ KHOÁ THEO (họ, tiền tệ) — ⛔ cộng chéo bank/cash/h1000
                s["no"] += no or Decimal(0)
                s["co"] += co or Decimal(0)
            if len(dong) < gioi_han:
                dong.append([v[c] for c in COT_7] + [ho, str(t.get("ten")), str(goc[k]), ma_tt])
    return {"cot": list(COT_LUOI), "dong": dong, "so_dong": len(dong), "so_dong_tong": tong_dong, "bi_cat": tong_dong > len(dong),
            "dem_theo_ho": dict(sorted(dem_ho.items())), "dem_theo_trang_thai": dict(sorted(dem_tt.items())),
            "tong_theo_ho": {h_: {te: {"no": format(s["no"], "f"), "co": format(s["co"], "f")} for te, s in sorted(tt_.items())}
                             for h_, tt_ in sorted(tong.items())},
            "tep_do": tep_do}
