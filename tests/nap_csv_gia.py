# -*- coding: utf-8 -*-
"""Bản GIẢ ĐÚNG CHỮ KÝ của hàm làn A (`nhan` · `chuan_hoa` · `doi_chieu`) và `goi_job` làn D — dùng chung bài API + bài web `WO-423`.
⛔ Không phải bài (tên tệp không `test_`). Tệp là chuỗi GIẢ: ⛔ tiền thật, ⛔ tên người."""
from __future__ import annotations

import hashlib

def _van_tay(noi_dung: bytes) -> str:
    return hashlib.sha256(noi_dung.split(b"\n")[0]).hexdigest()


def gia_nhan(noi_dung: bytes, ten: str, ban_da_duyet: dict, ho: str | None = None) -> dict:
    """GIẢ đúng chữ ký sau R1-01 (4A1): `ban_da_duyet` khoá `<họ>:<vân tay>` hoặc khoá CŨ chỉ-vân-tay; `ho` (họ chủ chọn) ⛔ lọc ở bản giả."""
    if noi_dung.startswith(b"RI"):
        return {"ket": "RI_KHOP", "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": None, "ten_cot_goc": [], "luat": [], "cot_khac": []}
    if noi_dung.startswith(b"LOI"):
        return {"ket": "DO", "ho": None, "hang_tieu_de": None, "van_tay_khuon": None, "ten_cot_goc": [],
                "luat": ["R-ANHXA-01"], "cot_khac": []}
    vt = _van_tay(noi_dung)
    ket = "DA_DUYET" if any(k == vt or k.endswith(":" + vt) for k in ban_da_duyet) else "KHUON_MOI"
    return {"ket": ket, "ho": "bank", "hang_tieu_de": 1, "van_tay_khuon": vt,
            "ten_cot_goc": noi_dung.split(b"\n")[0].decode().split(","), "luat": ["R-ANHXA-02"] if ket == "KHUON_MOI" else [],
            "cot_khac": []}


def gia_chuan_hoa(noi_dung: bytes, ban: dict, ky: str | None = None):
    do = "EP_DO" in (ban.get("ly_do") or {})
    cb = [{"ma": "W-SO-MO-HO", "cot": "Nợ", "so_o": 1}] if "CANH_BAO" in (ban.get("ly_do") or {}) else []
    return "csv-ri-gia", {"ket": "DO" if do else "XANH", "canh_bao": cb, "luat": ["R-ANHXA-05"] if do else [], "so_dong_goc": 3, "so_dong_ri": 3,
                          "so_dong_rong": 0, "sigma": {"no_mong": "10.00", "co_mong": "7.50", "no_ri": "10.00", "co_ri": "7.50"}}


def gia_doi_chieu(noi_dung: bytes, ban: dict, csv_ri: str, ky: str | None = None) -> dict:
    return {"ket": "XANH", "luat": [], "so_dong_goc": 3, "so_dong_ri": 3, "so_dong_rong": 0, "sigma": {}}


class JobGia:
    def __init__(self):
        self.goi: list[tuple[int, str]] = []
        self.loi: Exception | None = None

    def __call__(self, lo_id: int, buoc: str):
        if self.loi:
            raise self.loi
        self.goi.append((lo_id, buoc))
        return f"exec-{lo_id}-{buoc}"


