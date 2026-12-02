# -*- coding: utf-8 -*-
"""Dữ liệu BỊA RÕ RÀNG cho bài của `fls.agent.a4_soat` (WO-449 · làn 4A4) — ⛔ giá trị thật, ⛔ số TK, ⛔ tên người, ⛔ Số CT thật.

Số CT dạng `TEST-<n>`, Diễn giải `DG-bia-<n>`, Source `R | TESTACC_<n>`. Đầu vào A1 · A2 · A3 GIẢ LẬP đúng `hop_dong_4a` + bảng chữ ký §1 của
`WO-449`: hàng L1 khoá theo CHỮ CÁI canon `A…AL` + `khoa_ghep`/`Sổ`/`Mã TK` (hợp đồng c13c841); bài viết cột bằng TÊN cho dễ đọc ⇒ `k(tên)`.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from fls.canon.spec import CANON_COLS

#: Hàng L1 khoá theo CHỮ CÁI canon `A…AL` (hợp đồng `hop_dong_4a` c13c841). Bài viết cột bằng TÊN cho dễ đọc ⇒ `k(tên)` đổi sang chữ (tên TRÙNG ⇒ lỗi: dùng chữ).
_TEN_SANG_CHU: dict[str, str] = {}
for _c in CANON_COLS:
    if _c.name:
        _TEN_SANG_CHU[_c.name] = "" if _c.name in _TEN_SANG_CHU else _c.letter
CHU = {c.letter for c in CANON_COLS}


def k(ten: str) -> str:
    """Tên cột canon (duy nhất) hoặc chữ cái ⇒ chữ cái."""
    if ten in CHU:
        return ten
    chu = _TEN_SANG_CHU.get(ten)
    if not chu:
        raise KeyError(f"tên cột `{ten}` ⛔ duy nhất trong canon — dùng chữ cái")
    return chu


def hang(**d: str) -> dict[str, str]:
    return {(x if x in ("khoa_ghep", "Sổ", "Mã TK") else k(x)): v for x, v in d.items()}


KY = "2026-09"
KHOI = ("hd", "pay_type", "cdt1", "svc_start", "svc_end", "id_payee", "invoice")
NEED = "Need to manual input"


def khoa(n: int) -> str:
    return f"{n:016x}"


def dong_l1(n: int, ngay: str = "2026-09-01", no: str = "0", co: str = "1000000", cur: str = "VND", tk: str = "R | TESTACC_1",
            ma_tk: str = "TESTACC", so: str = "112", le: str = "LE1", **them: str) -> dict[str, str]:
    """MỘT dòng L1 (38 cột + 3 cột kỹ thuật) — mọi cột PM trống, `AK` = TRUE."""
    r: dict[str, str] = hang(**{
        "khoa_ghep": khoa(n), "Sổ": so, "Mã TK": ma_tk,
        "Ngày chứng từ": ngay, "Số chứng từ": f"TEST-{n}", "Diễn giải": f"DG-bia-{n}", "Đơn vị tiền tệ": cur,
        "PS Nợ": no, "PS Có": co, "Tài khoản": tk, "LE": le, "AK": "TRUE"})
    r.update(hang(**them))
    return r


def ghep_pm(r: dict[str, str], slip: str = "PM00001", line: str = "PM00001-1", hd: str = "HD-A", cdt1: str = "C1",
            pay: str = "Thanh toán (Advance)") -> dict[str, str]:
    r = dict(r)
    r.update(hang(**{"ID PMSlip": slip, "ID PMLine": line, "Budget Code (HDCode)": hd, "Chủ dự toán (CDT1)": cdt1,
                     "Loại giao dịch (Payment Type)": pay, "Status_Final": "Approve"}))
    return r


def a1(rows: list[dict[str, str]], **them: Any) -> dict[str, dict]:
    """`doi_chieu_a1` khớp CHÍNH XÁC L1 (một họ `bank`): gốc = RI, Σ khớp."""
    def so(v: str) -> Decimal:
        try:
            return Decimal(v or "0")
        except Exception:                                   # noqa: BLE001 — ô hỏng cố ý (bài ĐỎ): A1 vẫn "khớp" ở phần còn lại
            return Decimal(0)
    no = sum((so(r[k("PS Nợ")]) for r in rows), Decimal(0))
    co = sum((so(r[k("PS Có")]) for r in rows), Decimal(0))
    dc = {"ket": "XANH", "luat": [], "so_dong_goc": len(rows), "so_dong_ri": len(rows), "so_dong_rong": 0,
          "so_dong_co_tien_goc": len(rows), "so_dong_co_tien_ri": len(rows),
          "sigma": {"no_mong": format(no, "f"), "co_mong": format(co, "f"), "no_ri": format(no, "f"), "co_ri": format(co, "f")},
          "dong_bo": {"so": 0, "no": "0", "co": "0"}, "ngoai_ky": {"so": 0, "no": "0", "co": "0"},
          "va_cham": 0, "tien_am": 0, "ref_rong": 0, "ft_ngay": 0}
    dc.update(them)
    return {"bank": dc}


def a2(rows: list[dict[str, str]], nguon: list[dict[str, str]] | None = None, hang_cho: list[dict] | None = None,
       h1000: list[dict] | None = None, plt: list[dict] | None = None, **them: Any) -> dict[str, Any]:
    d = {"l1": rows, "l1_nguon": nguon or [], "hang_cho": hang_cho or [], "h1000": h1000 or [], "plt": plt or [], "dem": {}}
    d.update(them)
    return d


def a3(de_xuat: list[dict] | None = None, hang_cho: list[dict] | None = None) -> dict[str, Any]:
    return {"de_xuat": de_xuat or [], "hang_cho": hang_cho or [], "dem": {}}


def de_xuat(n: int, khoi: str, gia_tri: str, nguon: str = "RULE", ma: str = "R-1@1", ghi_final: str = "TRUE") -> dict[str, str]:
    return {"khoa_ghep": khoa(n), "khoi": khoi, "gia_tri": gia_tri, "nguon": nguon, "ma_luat": ma, "do_tin": "1",
            "ly_do": "bia", "ghi_final": ghi_final}
