# -*- coding: utf-8 -*-
"""Nhận khuôn tệp: `nhan(noi_dung, ten, ban_da_duyet) -> dict` · WO-415 · AX5 rút (Step 39) · bốn kết cục `KET_NHAN`.

Thứ tự (WO-415 việc 4):
  ① hàng nào trong 10 hàng đầu khớp VÂN TAY RI (`ri_thang.nhan_ho`)        ⇒ `RI_KHOP`   (tệp đã là RI — đi thẳng, ⛔ ánh xạ)
     ≥ 2 họ khớp cùng lúc (`R-NHAN-HO-02`)                                 ⇒ `DO`
  ② tìm hàng TIÊU ĐỀ: hàng đầu tiên trong 10 hàng đầu có ≥ 3 ô CHỮ mà hàng liền sau có ≥ 1 ô số/ngày;
     ⛔ có                                                                  ⇒ `DO` `R-ANHXA-01`
  ③ `van_tay_khuon` (sha256 tên cột NFC · casefold · đúng thứ tự) có trong bản đã duyệt ⇒ `DA_DUYET`
  ④ khác                                                                   ⇒ `KHUON_MOI` `R-ANHXA-02` (+ `R-ANHXA-03` nếu có bản đã duyệt để so)
     `cot_khac` = {so_voi, thieu, thua, doi_cho} so với bản đã duyệt GẦN NHẤT (ít cột khác nhất; hoà ⇒ vân tay nhỏ nhất ⇒ tất định).
⛔ `ten` (tên tệp) KHÔNG dùng để quyết (bài `NK_ten_tep_khong_anh_huong_ket_qua`). ⛔ giá trị ô: kết quả chỉ mang TÊN cột.
⚠ GIẢ ĐỊNH: "cùng họ gần nhất" — họ của tệp thô chưa biết, nên "gần nhất" đo trên TẤT CẢ bản đã duyệt có ≥ 1 tên cột chung.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import unicodedata

from fls.nap_csv._doc_ri import SO_HANG_TIM_TIEU_DE, chuan_so, chuan_ten, nhan_ho, phan_cach, phan_tich_ngay


def van_tay_khuon(ten_cot: list[str]) -> str:
    """sha256 của danh sách tên cột (NFC · gộp khoảng trắng · casefold), ĐÚNG THỨ TỰ — 64 hex.
    Cùng công thức với `tools/sinh_csv_goc.van_tay_khuon` (bài canh)."""
    chuan = [" ".join(unicodedata.normalize("NFC", t or "").split()).casefold() for t in ten_cot]
    return hashlib.sha256(json.dumps(chuan, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def _la_so_hoac_ngay(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    t, _ = chuan_so(s)
    if t.lstrip("-").replace(".", "", 1).isdigit():
        return True
    return phan_tich_ngay(s, None)[0] is not None


def _la_chu(s: str) -> bool:
    s = (s or "").strip()
    return bool(s) and not _la_so_hoac_ngay(s)


def _cat_duoi_rong(hang: list[str]) -> list[str]:
    ten = [chuan_ten(c) for c in hang]
    while ten and not ten[-1]:
        ten.pop()
    return ten


def _tim_hang_tieu_de(dau: list[list[str]]) -> int | None:
    for i in range(min(len(dau) - 1, SO_HANG_TIM_TIEU_DE)):
        if sum(1 for c in dau[i] if _la_chu(c)) >= 3 and any(_la_so_hoac_ngay(c) for c in dau[i + 1]):
            return i
    return None


def _khac(moi: list[str], cu: list[str]) -> dict:
    m, c = [t.casefold() for t in moi], [t.casefold() for t in cu]
    ms, cs = set(m), set(c)
    chung_m = [t for t in m if t in cs]
    chung_c = [t for t in c if t in ms]
    doi = sorted({t for i, t in enumerate(chung_m) if chung_c[i] != t})
    ten_goc = {t.casefold(): t for t in cu + moi}
    return {"thieu": sorted(ten_goc[t] for t in cs - ms), "thua": sorted(ten_goc[t] for t in ms - cs),
            "doi_cho": sorted(ten_goc[t] for t in doi)}


def _kq(ket, ho=None, hang=None, vt=None, ten=None, luat=None, khac=None) -> dict:
    return {"ket": ket, "ho": ho, "hang_tieu_de": hang, "van_tay_khuon": vt, "ten_cot_goc": ten or [],
            "luat": luat or [], "cot_khac": khac}


def nhan(noi_dung: bytes, ten: str, ban_da_duyet: dict[str, dict]) -> dict:
    try:
        van = noi_dung.decode("utf-8-sig")
    except UnicodeDecodeError:
        return _kq("DO", luat=["R-DOC-01"])
    try:
        rd = csv.reader(io.StringIO(van, newline=""), delimiter=phan_cach(van[:16384]))
        dau = []
        for _ in range(SO_HANG_TIM_TIEU_DE + 1):                   # +1: hàng liền sau tiêu đề ở hàng 10
            try:
                dau.append(next(rd))
            except StopIteration:
                break
    except csv.Error:
        return _kq("DO", luat=["R-DOC-02"])
    # ① vân tay RI
    h, _, ho, loi = nhan_ho(dau[:SO_HANG_TIM_TIEU_DE])
    if not loi:
        td = _cat_duoi_rong(dau[h])
        return _kq("RI_KHOP", ho, h + 1, van_tay_khuon(td), td)
    if any(x.startswith("R-NHAN-HO-02") for x in loi):
        return _kq("DO", luat=["R-NHAN-HO-02"])
    # ② hàng tiêu đề
    i = _tim_hang_tieu_de(dau)
    if i is None:
        return _kq("DO", luat=["R-ANHXA-01"])
    td = _cat_duoi_rong(dau[i])
    vt = van_tay_khuon(td)
    # ③ đã duyệt
    if vt in ban_da_duyet:
        return _kq("DA_DUYET", ban_da_duyet[vt].get("ho"), i + 1, vt, td)
    # ④ khuôn mới
    khac, luat = None, ["R-ANHXA-02"]
    moi = {t.casefold() for t in td}
    ung = []
    for k in sorted(ban_da_duyet):
        cu = list(ban_da_duyet[k].get("ten_cot_goc") or [])
        if moi & {t.casefold() for t in cu}:
            d = _khac(td, cu)
            ung.append((len(d["thieu"]) + len(d["thua"]) + len(d["doi_cho"]), k, d))
    if ung:
        _, k, d = min(ung, key=lambda x: (x[0], x[1]))
        khac = {"so_voi": k, **d}
        luat.append("R-ANHXA-03")
    return _kq("KHUON_MOI", None, i + 1, vt, td, luat, khac)
