# -*- coding: utf-8 -*-
"""Nhận khuôn tệp: `nhan(noi_dung, ten, ban_da_duyet) -> dict` · WO-415 · AX5 rút (Step 39) · bốn kết cục `KET_NHAN`.

Thứ tự (WO-415 việc 4):
  ① hàng nào trong 10 hàng đầu khớp VÂN TAY RI (`ri_thang.nhan_ho`)        ⇒ `RI_KHOP`   (tệp đã là RI — đi thẳng, ⛔ ánh xạ)
     ≥ 2 họ khớp cùng lúc (`R-NHAN-HO-02`)                                 ⇒ `DO`
  ② tìm hàng TIÊU ĐỀ bằng `tim_hang_tieu_de` (CÙNG hàm với `de_xuat`): hàng NHIỀU ô chữ nhất trong 10 hàng đầu (≥ 3 ô · ≥ 70 % chữ · còn dữ liệu sau; hoà ⇒ hàng đầu);
     ⛔ có                                                                  ⇒ `DO` `R-ANHXA-01`
  ③ `van_tay_khuon` (sha256 tên cột NFC · casefold · đúng thứ tự) có trong bản đã duyệt ⇒ `DA_DUYET` — CHỈ khi bản ấy cùng
     `PHIEN_BAN_LUOC_DO` (v2, 4A1); bản v1 ⇒ `KHUON_MOI` + `cot_khac.phien_ban_cu` (người duyệt lại, A1-03)
  ④ khác                                                                   ⇒ `KHUON_MOI` `R-ANHXA-02` (+ `R-ANHXA-03` nếu có bản đã duyệt để so)
     `cot_khac` = {so_voi, thieu, thua, doi_cho} so với bản đã duyệt GẦN NHẤT (ít cột khác nhất; hoà ⇒ vân tay nhỏ nhất ⇒ tất định).
⛔ `ten` (tên tệp) KHÔNG dùng để quyết — TRỪ MỘT chỗ (orchestrator 02/12, R1-01): bản đã duyệt là bank/cash (tiêu đề ≡ nhau) mà chủ ⛔ chọn họ ⇒
   phân xử bank/cash theo tên (`khuon_anh_xa.ho_theo_ten_tep`). ⛔ giá trị ô: kết quả chỉ mang TÊN cột.
⭐ 4A1 · R1-01 (P0): bản đã duyệt khoá theo (HỌ, vân tay) — `ban_da_duyet` = `{"<họ>:<vân tay>": bản}` (khoá CŨ chỉ-vân-tay vẫn đọc được: họ = họ của bản,
   ⛔ có ⇒ `bank`). `nhan(…, ho=None)`: `ho` = họ chủ chọn. CHỈ áp bản CÙNG họ với họ của tệp; họ ⛔ xác định ⇒ ⛔ áp ⇒ `KHUON_MOI` (⇒ `R-HO-02` ở `de_xuat`).
⚠ GIẢ ĐỊNH: "cùng họ gần nhất" — họ của tệp thô chưa biết, nên "gần nhất" đo trên TẤT CẢ bản đã duyệt có ≥ 1 tên cột chung.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import unicodedata

from fls.nap_csv._doc_ri import SO_HANG_TIM_TIEU_DE, chuan_ten, nhan_ho, phan_cach
from fls.nap_csv.khuon_anh_xa import PHIEN_BAN_LUOC_DO, ho_cua_ban, ho_theo_ten_tep


def van_tay_khuon(ten_cot: list[str]) -> str:
    """sha256 của danh sách tên cột (NFC · gộp khoảng trắng · casefold), ĐÚNG THỨ TỰ — 64 hex.
    Cùng công thức với `tools/sinh_csv_goc.van_tay_khuon` (bài canh)."""
    chuan = [" ".join(unicodedata.normalize("NFC", t or "").split()).casefold() for t in ten_cot]
    return hashlib.sha256(json.dumps(chuan, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


# ───────────────────────────── MỘT bộ đọc đầu tệp + tìm hàng tiêu đề (dùng chung `nhan` ↔ `de_xuat`) ─────────────────────────────
# ⭐ Lỗi đo thật 02/12 (lô 43582): `nhan` và `ho_so_cot` (làn B) mỗi bên giữ MỘT heuristic ⇒ vân tay `de_xuat` ≠ `nhan` ⇒ Job ĐỎ
#    `LOI_HOP_DONG`. Nay chỉ còn bản dưới đây; `ho_so_cot.py` NHẬP LẠI (⛔ hai bản). Bài ghim: `test_nhan_de_xuat_cung_van_tay.py`.
_NGAY = (
    ("YMD", "9999-99-99", re.compile(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?$")),
    ("DMY", "99/99/9999", re.compile(r"^(\d{1,2})[/.](\d{1,2})[/.](\d{4})(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?$")),
    ("DMON", "99-Aaa-9999", re.compile(r"^(\d{1,2})-([A-Za-z]{3})-(\d{2}|\d{4})$")),
)
_SO = re.compile(r"^\(?-?\d[\d.,]*\)?$")


def dang_ngay_cua(o: str) -> tuple[str, str, tuple[int, int] | None] | None:
    """Ô → (loại, hình dạng, (a, b) của `a/b/YYYY`) | None. Loại ∈ YMD · DMY · DMON."""
    t = (o or "").strip()
    for loai, hinh, mau in _NGAY:
        m = mau.match(t)
        if m:
            return loai, hinh, ((int(m.group(1)), int(m.group(2))) if loai == "DMY" else None)
    return None


def la_so(o: str) -> bool:
    t = (o or "").strip().replace(" ", "").replace("\u00a0", "")
    return bool(_SO.match(t)) and dang_ngay_cua(t) is None


def doc_dau(noi_dung: bytes) -> tuple[list[list[str]], str]:
    """Bytes ⇒ (MỌI hàng, dấu phân cách). `utf-8-sig` bóc BOM; ký tự lạ thay `�` (⛔ ngoại lệ — `nhan` tự chặn UTF-8 hỏng ở cửa riêng)."""
    van = noi_dung.decode("utf-8-sig", errors="replace")
    ph = phan_cach(van[:16384])
    return [list(r) for r in csv.reader(io.StringIO(van, newline=""), delimiter=ph)], ph


def tim_hang_tieu_de(rows: list[list[str]]) -> int | None:
    """Chỉ số (0-based) hàng tiêu đề trong 10 hàng đầu: hàng có NHIỀU ô chữ nhất, ≥ 3 ô, ≥ 70 % ô là chữ (⛔ số/ngày), và còn ít nhất
    một hàng có dữ liệu phía sau. Hoà ⇒ hàng ĐẦU. ⛔ có ⇒ `None` (R-ANHXA-01). ⛔ nhận theo tên tệp."""
    tot: tuple[int, int] | None = None
    for i, r in enumerate(rows[:SO_HANG_TIM_TIEU_DE]):
        co = [c.strip() for c in r if c.strip()]
        if len(co) < 3:
            continue
        chu = [c for c in co if not la_so(c) and dang_ngay_cua(c) is None]
        if len(chu) < 3 or len(chu) * 10 < 7 * len(co):                       # ≡ chu/co < 0,7 (số nguyên, ⛔ Decimal)
            continue
        if not any(any(c.strip() for c in r2) for r2 in rows[i + 1:]):
            continue
        if tot is None or len(chu) > tot[0]:
            tot = (len(chu), i)
    return None if tot is None else tot[1]


def ten_cot(rows: list[list[str]], h: int) -> list[str]:
    """Tên cột theo VỊ TRÍ (ô trống giữa giữ `""`; ĐUÔI trống bị cắt). Đã chuẩn hoá khoảng trắng."""
    t = [chuan_ten(c) for c in rows[h]]
    while t and not t[-1]:
        t.pop()
    return t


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


def _ban_cua_van_tay(ban_da_duyet: dict[str, dict], vt: str) -> dict[str, dict]:
    """`{họ: bản}` — mọi bản đã duyệt mang vân tay `vt` (khoá `<họ>:<vân tay>` hoặc khoá CŨ chỉ-vân-tay)."""
    ra: dict[str, dict] = {}
    for k, b in ban_da_duyet.items():
        if k == vt:
            ra.setdefault(ho_cua_ban(b), b)                       # khoá CŨ: họ = họ của bản (⛔ có ⇒ bank)
        elif k.endswith(":" + vt):
            ra[k[:-len(vt) - 1]] = b
    return ra


def nhan(noi_dung: bytes, ten: str, ban_da_duyet: dict[str, dict], ho: str | None = None) -> dict:
    try:
        noi_dung.decode("utf-8-sig")                              # cửa riêng của `nhan`: UTF-8 hỏng ⇒ ĐỎ (B đọc `replace` — chỉ chạy SAU cửa này)
    except UnicodeDecodeError:
        return _kq("DO", luat=["R-DOC-01"])
    try:
        rows, _ = doc_dau(noi_dung)
    except csv.Error:
        return _kq("DO", luat=["R-DOC-02"])
    # ① vân tay RI
    h, _, ho_ri, loi = nhan_ho(rows[:SO_HANG_TIM_TIEU_DE])      # ⛔ đè tham số `ho` (họ chủ chọn) — R1-01
    if not loi:
        td = ten_cot(rows, h)
        return _kq("RI_KHOP", ho_ri, h + 1, van_tay_khuon(td), td)
    if any(x.startswith("R-NHAN-HO-02") for x in loi):
        return _kq("DO", luat=["R-NHAN-HO-02"])
    # ② hàng tiêu đề — MỘT hàm dùng chung với `de_xuat`
    i = tim_hang_tieu_de(rows)
    if i is None:
        return _kq("DO", luat=["R-ANHXA-01"])
    td = ten_cot(rows, i)
    vt = van_tay_khuon(td)
    # ③ đã duyệt — CHỈ bản CÙNG họ với họ của tệp (R1-01): họ chủ chọn · bank/cash hoà ⇒ theo tên tệp · bản DUY NHẤT ngoài cặp bank/cash
    ung_vien = _ban_cua_van_tay(ban_da_duyet, vt)
    if ung_vien:
        ho_tep = ho_cua_ban({"ho": ho}) if ho else None
        if ho_tep is None:
            if set(ung_vien) & {"bank", "cash"}:
                ho_tep = ho_theo_ten_tep(ten)                      # bank ≡ cash (cùng tiêu đề) ⇒ ⛔ đoán: tên tệp hoặc người chọn
            elif len(ung_vien) == 1:
                ho_tep = next(iter(ung_vien))                      # họ khác: tiêu đề tự nói (bản duy nhất)
        if ho_tep in ung_vien:
            ban = ung_vien[ho_tep]
            cu = ban.get("phien_ban_luoc_do")
            if cu == PHIEN_BAN_LUOC_DO:
                return _kq("DA_DUYET", ho_tep, i + 1, vt, td)
            # ⭐ 4A1 (A1-03/05): bản đã duyệt ở lược đồ CŨ (v1 ⛔ có `dang_so`) ⇒ người duyệt LẠI một lần (cùng vân tay, khác phiên bản)
            return _kq("KHUON_MOI", None, i + 1, vt, td, ["R-ANHXA-02"],
                       {"so_voi": vt, "thieu": [], "thua": [], "doi_cho": [], "phien_ban_cu": cu})
        # họ ⛔ xác định HOẶC kho ⛔ có bản của họ ấy ⇒ khuôn mới (bản của họ KHÁC ⛔ được dùng thay)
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
        khac = {"so_voi": k[-64:], **d}                          # khoá `<họ>:<vân tay>` ⇒ chỉ vân tay (hình `cot_khac` ⛔ đổi)
        luat.append("R-ANHXA-03")
    return _kq("KHUON_MOI", None, i + 1, vt, td, luat, khac)
