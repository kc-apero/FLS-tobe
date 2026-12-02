# -*- coding: utf-8 -*-
"""Chuẩn hoá TẤT ĐỊNH tệp gốc → CSV RI: `chuan_hoa(noi_dung, ban, bang_tra=None) -> (csv_ri, doi_chieu)` · WO-415 · AX1 (Step 35).

⭐ MÃ áp bản ánh xạ đã DUYỆT (K1, `khuon_anh_xa.py`); mô hình chỉ CHỌN phép trong `PHEP` + quy tắc trong `QUY_TAC_DAU`.
   ⛔ Số tiền qua mô hình (QĐ-ITL-154) · ⛔ `float` (tiền là `Decimal`) · ⛔ chạm kho (thuần; `bang_tra` truyền vào).
⭐ Bảy phép: CHON · NGAY · SO · HANG · TRA · TRICH · BO. Hai cột PS Nợ / PS Có ⛔ khai bằng phép — đi qua `ap_quy_tac_dau`
   (`cot_no`/`cot_co`, hoặc `cot_tien_co_dau` cho SD-5) — chỉ với họ `bank` · `h1000`; họ `p100` có MỘT cột tiền, khai bằng SO.
⭐ TẤT ĐỊNH: cùng (noi_dung, ban, bang_tra) ⇒ cùng sha256 `csv_ri` (⛔ giờ · ⛔ thứ tự băm; mọi danh sách ra đều sắp).
⭐ Cột CẤM (`ri_thang.la_cot_cam`: `Email*` + `PM_COT_RIENG_TU`) bị gạt khỏi chỉ mục NGAY SAU khi đọc hàng tiêu đề — ⛔ giá trị của
   chúng được đọc vào bất kỳ biến nào; ánh xạ tới cột cấm ⇒ `R-ANHXA-09` + ô rỗng. Báo cáo chỉ nêu TÊN cột.
⭐ Cách xử lý ĐÃ CHỌN (AC-A1 — ghi rõ, ⛔ đoán lặng):
   · NGÀY `a/b/YYYY`: thứ tự `DM`|`MD` do NGƯỜI chọn khi duyệt (`thu_tu`); `YMD` chỉ nhận dạng năm-trước (ISO · `YYYY/M/D` · `YYYYMMDD` ·
     `YYYYMM`⇒ngày 1 · seri Sheets · `D-Mon-YY`); ô ngoài dạng/ngoài thứ tự đã chọn ⇒ ô rỗng + `R-ANHXA-08` (cột + số ô).
   · SỐ: đọc theo `dang_so` ĐÃ DUYỆT (`chuan_so_dang`): `US` = phẩy nghìn đúng nhóm 3 · chấm thập phân; `VN` = chấm nghìn đúng nhóm 3 · phẩy thập phân;
     `(1,500)` ÂM kế toán ⇒ −1500; ô ngoài dạng đã duyệt ⇒ rỗng + `R-ANHXA-08`. ⛔ mơ hồ: dạng do NGƯỜI duyệt chốt một lần mỗi khuôn.
   · TRA thiếu khoá / thiếu bảng ⇒ ô rỗng + `tra_thieu[<bảng>]`; TRICH ⛔ khớp ⇒ ô rỗng + `trich_khong_khop[<cột gốc>]` (⛔ ĐỎ — hợp đồng).
   · Cột gốc trùng tên ở tiêu đề ⇒ lấy lần xuất hiện CUỐI (như `ri_thang.doc_tep`).
   · Dòng RỖNG HẲN (mọi ô rỗng) bị bỏ + đếm `so_dong_rong`; mọi dòng khác ra đúng một dòng RI.
⭐ 4A1 (WO-449 · rules v2 §3): RI = `hop_dong_4a.RI_*` của họ (7 họ: bank · cash · p100 · pe · pi · h1000 · plt). Dạng số ĐỌC THEO BẢN ĐÃ DUYỆT
   (`dang_so` ở phần tử `SO` · `dang_so_tien[<cột gốc>]` ở cột tiền Nợ/Có/x): ⛔ suy lại từng lô; ô ngoài dạng ⇒ rỗng + `R-ANHXA-08`
   (cột + số ô, ⛔ giá trị). Ra MỘT dạng: tiền `-?[0-9]+(.[0-9]+)?` · ngày `YYYY-MM-DD`. Việc SUY dạng số nằm ở `de_xuat_anh_xa` (đề xuất, người duyệt).
   `Tài khoản` = NGUYÊN chuỗi Source (`CHON`) · `Mã TK` = `TRICH TK_TU_SOURCE` (⛔ khớp ⇒ rỗng + `trich_khong_khop` + cờ `R-A1-TK`, ⛔ đỏ) · `Sổ` = `HANG` 112/111.
Báo cáo `doi_chieu` = kết quả đường ĐỘC LẬP `doi_chieu_tep.doi_chieu` + phần của chính bước này (ô ngoài dạng · TRA/TRICH · cột cấm ·
cột thiếu); `ket` = ĐỎ nếu một trong hai có luật.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
from decimal import Decimal

from fls.agent.hop_dong_4a import DANG_SO, KHOA_DOI_CHIEU_THEO_NHOM, LOAI_SO_H1000, NHOM_PLT, SO_CUA_HO
from fls.nap_csv._doc_ri import LUOC_DO, chuan_so_dang, chuan_ten, la_cot_cam, phan_cach, phan_tich_ngay
from fls.nap_csv.doi_chieu_tep import HO_NGAY_BO, doi_chieu, mac_dinh_a1
from fls.nap_csv.khuon_anh_xa import HANG_KY_LO, MAU_TRICH, PHEP, PHIEN_BAN_LUOC_DO, THU_TU_NGAY, loi_tai_khoan_ma_tk
from fls.nap_csv.quy_tac_dau import LoiAnhXa, MA_QUY_TAC, ap_quy_tac_dau

HO_PS = ("bank", "cash", "h1000")                 # họ có HAI cột PS Nợ / PS Có (đi qua quy tắc dấu)
COT_PS = ("PS Nợ", "PS Có")
_SO_CHUAN = re.compile(r"^-?\d+(\.\d+)?$")
#: Cột HANG do NGƯỜI chọn (một khuôn dùng chung nhiều tab ⇒ ⛔ suy): họ → (cột RI, tập giá trị hợp lệ). Thiếu / ngoài tập ⇒ R-ANHXA-09.
HANG_NGUOI_CHON = {"h1000": ("Loại sổ", LOAI_SO_H1000), "plt": ("Nhóm", NHOM_PLT)}
KY_LO_RI = ("Kỳ lương",)
#: ô KHÔNG có chữ số (chữ giữ chỗ) ở các cột này ⇒ RỖNG + cờ `W-O-CHU` (đếm), ⛔ đỏ. [ĐO SA 02/12 `MID 3`: `PM Amount` 176/421 ô chữ giữ chỗ · `PE/PM Cash Date`
#: 90/421 chữ + 160 ô `0`] — nếu ĐỎ 08 thì MỌI lô PLT bị chặn. Ô CÓ chữ số mà sai dạng ĐÃ DUYỆT vẫn ĐỎ 08 (A1-05b). Chỉ họ `plt`.
CHO_PHEP_CHU = {"plt": frozenset({"PE Amount", "PM Amount", "PE Cash Date", "PM Cash Date"})}                                   # cột RI duy nhất nhận `{KY}`
#: ⭐ 4A1 · quyết định orchestrator 02/12 (KQ-451 6a): ô ngày NGOÀI dạng ở họ PHỤ `pe` · `pi` (cột ⛔ phải khoá, ⛔ phải tiền — vd kỳ dịch vụ; đo SA: PE M 13 ô nhiễu ·
#: PI H 6 ô) ⇒ ô RỖNG + cờ `R-ANHXA-08` (cột + số ô), ⛔ chặn lô. Họ `bank`/`cash`/`p100` và cột khoá/tiền ở MỌI họ: vẫn ĐỎ.
NGAY_MEM = {"pe": frozenset({"Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ"}),
            "pi": frozenset({"Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ"})}
_KY_LO = re.compile(r"^(\d{4})-?(0[1-9]|1[0-2])$")
_NAM_SAU = re.compile(r"^\d{1,2}/\d{1,2}/\d{4}")           # `a/b/YYYY` — ⛔ nhận ở thứ tự YMD
_GOC_CAN = ("CHON", "NGAY", "SO", "TRA", "TRICH", "BO")       # phép bắt buộc có `goc`
_MAU = {k: re.compile(v) for k, v in MAU_TRICH.items()}


def _hong(luat: list[str], **them) -> tuple[str, dict]:
    d = {"ket": "DO", "luat": sorted(set(luat)), "so_dong_goc": 0, "so_dong_ri": 0, "so_dong_rong": 0, "so_dong_co_tien_goc": 0,
         "so_dong_co_tien_ri": 0, "sigma": {}, "o_ngoai_dang": {}, "tra_thieu": {}, "trich_khong_khop": {}, "bo_cam": [],
         "cot_thieu": [], "mo_ho_so": 0, "dang_so": {}, "dang_so_xung": {}, "dong_goc_ri": [], KHOA_DOI_CHIEU_THEO_NHOM: {}, **mac_dinh_a1()}
    d.update(them)
    return "", d


def _kiem_ban(ban: dict) -> str | None:
    """Lý do ban ⛔ hợp lệ (⇒ R-ANHXA-09) hoặc None. Chỉ KHOÁ CHỨC NĂNG — khoá mô tả (ly_do · do_tin · …) không cần để áp."""
    if not isinstance(ban, dict):
        return "bản ⛔ phải là dict"
    for k in ("ho", "hang_tieu_de", "cot", "quy_tac_dau", "bo"):
        if k not in ban:
            return f"thiếu khoá `{k}`"
    if not isinstance(ban["ho"], str) or not isinstance(ban["quy_tac_dau"], (str, type(None))):
        return "`ho` · `quy_tac_dau` phải là chuỗi (hoặc quy_tac_dau rỗng)"      # A0212-R1-06: rác kiểu ⇒ 09, ⛔ ngoại lệ
    if ban.get("phien_ban_luoc_do") != PHIEN_BAN_LUOC_DO:
        return f"phiên bản lược đồ ⛔ phải {PHIEN_BAN_LUOC_DO} (bản cũ phải được duyệt lại)"
    if not isinstance(ban.get("dang_so_tien"), dict):
        return "thiếu khoá `dang_so_tien` (dict)"
    ho = {"fps": "p100"}.get(ban["ho"], ban["ho"])
    h = ban["hang_tieu_de"]
    if ho not in LUOC_DO:
        return "họ ngoài danh mục"
    if not isinstance(h, int) or isinstance(h, bool) or h < 1:
        return "hang_tieu_de phải là số nguyên ≥ 1"
    if not isinstance(ban["cot"], list) or not isinstance(ban["bo"], list):
        return "`cot` · `bo` phải là danh sách"
    da_co: set[str] = set()
    for c in ban["cot"]:
        if not isinstance(c, dict) or c.get("phep") not in PHEP or c.get("ri") not in LUOC_DO[ho]:
            return "phần tử `cot` có phép/cột RI ngoài danh mục"
        if ho in HO_PS and c["ri"] in COT_PS:
            return "PS Nợ/PS Có ⛔ khai bằng phép — đi qua quy tắc dấu"
        if c["ri"] in da_co:
            return "hai phép cùng đổ vào một cột RI"
        da_co.add(c["ri"])
        p = c["phep"]
        if p in _GOC_CAN and not (isinstance(c.get("goc"), str) and c["goc"]):
            return f"phép {p} thiếu `goc`"
        if p == "NGAY" and c.get("thu_tu") not in THU_TU_NGAY:
            return "NGAY thiếu thu_tu hợp lệ"
        if p == "HANG" and not isinstance(c.get("gia_tri"), str):
            return "HANG thiếu gia_tri"
        if p == "TRA" and not (isinstance(c.get("bang_tra"), str) and c["bang_tra"]):
            return "TRA thiếu bang_tra"
        if p == "TRICH" and not (isinstance(c.get("mau"), str) and c["mau"] in MAU_TRICH):
            return "TRICH có mẫu ngoài danh mục"
        if p == "SO":
            if c.get("dang_so") not in DANG_SO:                        # v2: dạng số BẮT BUỘC ở phép SO (A1-05a)
                return "SO thiếu `dang_so` hợp lệ (US/VN)"
        elif "dang_so" in c:
            return "`dang_so` chỉ cho phép ở phép SO và cột tiền"
        if p == "HANG" and c.get("gia_tri") == HANG_KY_LO and c["ri"] not in KY_LO_RI:
            return "`{KY}` chỉ dùng cho cột `Kỳ lương`"
    loi_tk = loi_tai_khoan_ma_tk(ban["cot"])                          # R1-02: A1-04 ở cả đường THỬ (cổng chung)
    if loi_tk:
        return loi_tk
    hang_cot = {c["ri"]: c.get("gia_tri") for c in ban["cot"] if c["phep"] == "HANG"}
    if ho in SO_CUA_HO and hang_cot.get("Sổ") != SO_CUA_HO[ho]:
        return f"họ {ho}: `Sổ` phải là HANG {SO_CUA_HO[ho]} (A1-04)"
    if ho in HANG_NGUOI_CHON:
        ri_n, tap = HANG_NGUOI_CHON[ho]
        if hang_cot.get(ri_n) not in tap:
            return f"họ {ho}: `{ri_n}` phải là HANG ∈ {list(tap)} (người chọn — ⛔ đoán)"
    if ho == "h1000" and hang_cot.get("Kỳ lương") != HANG_KY_LO:
        return "họ h1000: `Kỳ lương` phải là HANG `{KY}` (kỳ lô — A1-10)"
    if ho in HO_PS:
        if ban["quy_tac_dau"] not in MA_QUY_TAC:
            return "quy tắc dấu ngoài danh mục"
        nguon = ("cot_tien_co_dau",) if ban["quy_tac_dau"] == "SD-5" else ("cot_no", "cot_co")
        for k in nguon:
            if not (isinstance(ban.get(k), str) and ban[k]):
                return f"thiếu `{k}` cho {ban['quy_tac_dau']}"
        cot_tien = {ban[k] for k in nguon}
        dt = ban["dang_so_tien"]
        if set(dt) != cot_tien or any(v not in DANG_SO for v in dt.values()):
            return "`dang_so_tien` phải có đúng các cột tiền khai bằng quy tắc dấu, mỗi cột US/VN"
    elif ban["dang_so_tien"]:
        return "`dang_so_tien` chỉ cho họ có PS Nợ/PS Có"
    return None


def _ngay(s: str, tt: str) -> str | None:
    if tt == "YMD":
        if _NAM_SAU.match(s):
            return None
        return phan_tich_ngay(s, None)[0]
    return phan_tich_ngay(s, tt)[0]


def _so(s: str, dang: str):
    """Chữ số ⇒ (Decimal | None rỗng | False ngoài dạng ĐÃ DUYỆT). `dang` ∈ `US`/`VN` — ⛔ suy, ⛔ mơ hồ (`chuan_so_dang`)."""
    if not s:
        return None
    t = chuan_so_dang(s, dang)
    if t is None:
        return False
    return Decimal(t) if t else None


def _theo_nhom(ten_ri: tuple[str, ...], ra: list[list[str]]) -> dict[str, dict]:
    """A4-01 ở tầng RI (hợp đồng `KHOA_DOI_CHIEU_THEO_NHOM`): `{"<Tài khoản>|<tiền tệ>|<YYYY-MM-DD>": {"n": số dòng RI, "no": Σ PS Nợ, "co": Σ PS Có}}`.
    Tiền = chuỗi Decimal (⛔ float); ô PS rỗng = 0. CHỈ dòng ĐÃ vào RI (dòng bỏ · ngoài kỳ ⛔ vào). `Tài khoản` là nguyên chuỗi `Source` và CÓ THỂ
    chứa `|` ⇒ bên nhận tách TỪ PHẢI (`rsplit("|", 2)`)."""
    i_tk, i_tt, i_ng = (ten_ri.index(c) for c in ("Tài khoản", "Đơn vị tiền tệ", "Ngày chứng từ"))
    i_no, i_co = ten_ri.index("PS Nợ"), ten_ri.index("PS Có")
    nhom: dict[str, list] = {}
    for r in ra:
        g = nhom.setdefault(f"{r[i_tk]}|{r[i_tt]}|{r[i_ng]}", [0, Decimal(0), Decimal(0)])
        g[0] += 1
        g[1] += Decimal(r[i_no]) if r[i_no] else Decimal(0)
        g[2] += Decimal(r[i_co]) if r[i_co] else Decimal(0)
    return {k: {"n": n, "no": format(no, "f"), "co": format(co, "f")} for k, (n, no, co) in sorted(nhom.items())}


def chuan_hoa(noi_dung: bytes, ban: dict, bang_tra: dict | None = None, ky: str | None = None) -> tuple[str, dict]:
    """`ky` (`YYYY-MM` hoặc `YYYYMM`) CHỈ để thay `{KY}` ở phép `HANG` (cột `Kỳ lương` của H1000, A1-10); ⛔ quyết gì khác.
    Bản dùng `{KY}` mà ⛔ có `ky` hợp lệ ⇒ `R-ANHXA-09` (⛔ điền rỗng lặng)."""
    ly_do = _kiem_ban(ban)
    if ly_do:
        return _hong(["R-ANHXA-09"], loi=ly_do)
    ky_chuan = None
    if ky is not None:
        m_ky = _KY_LO.match(ky) if isinstance(ky, str) else None
        ky_chuan = f"{m_ky.group(1)}-{m_ky.group(2)}" if m_ky else None
    if any(c.get("phep") == "HANG" and c.get("gia_tri") == HANG_KY_LO for c in ban["cot"]) and ky_chuan is None:
        return _hong(["R-ANHXA-09"], loi="bản dùng `{KY}` mà ⛔ có kỳ lô hợp lệ")
    ho = {"fps": "p100"}.get(ban["ho"], ban["ho"])
    ban = {**ban, "ho": ho}
    try:
        van = noi_dung.decode("utf-8-sig")
    except UnicodeDecodeError:
        return _hong(["R-DOC-01"])
    try:
        bg = list(csv.reader(io.StringIO(van, newline=""), delimiter=phan_cach(van[:16384])))
    except csv.Error:
        return _hong(["R-DOC-02"])
    hang = ban["hang_tieu_de"]
    if hang > len(bg):
        return _hong(["R-ANHXA-01"])
    tieu = bg[hang - 1]
    # ── chỉ mục cột: cột CẤM bị gạt TRƯỚC khi đọc giá trị ──
    chi: dict[str, int] = {}
    bo_cam: set[str] = set()
    for i, c in enumerate(tieu):
        ten = chuan_ten(c)
        if not ten:
            continue
        if la_cot_cam(ten):
            bo_cam.add(ten)
            continue
        chi[ten.casefold()] = i                              # TRÙNG ⇒ lần CUỐI
    luat: list[str] = []
    thieu: list[str] = []
    cam_goc = False

    def vi_tri(goc: str) -> int | None:
        nonlocal cam_goc
        if la_cot_cam(goc):
            cam_goc = True
            return None
        j = chi.get(chuan_ten(goc).casefold())
        if j is None and goc not in thieu:
            thieu.append(goc)
        return j

    cot = {c["ri"]: c for c in ban["cot"] if c["phep"] != "BO"}
    plan = {ri: (c, vi_tri(c["goc"]) if "goc" in c and c["phep"] != "HANG" else None) for ri, c in cot.items()}
    tien_vt: dict[str, int | None] = {}
    if ho in HO_PS:
        for k in (("cot_tien_co_dau",) if ban["quy_tac_dau"] == "SD-5" else ("cot_no", "cot_co")):
            tien_vt[k] = vi_tri(ban[k])
    if cam_goc:
        luat.append("R-ANHXA-09")
    if thieu:
        luat.append("R-ANHXA-03")

    bang_tra = bang_tra or {}
    o_loi: dict[str, int] = {}
    tra_thieu: dict[str, int] = {}
    trich_kk: dict[str, int] = {}

    def dem(d: dict[str, int], k: str) -> None:
        d[k] = d.get(k, 0) + 1

    def o(rec: list[str], j: int | None) -> str:
        return rec[j].strip() if j is not None and j < len(rec) else ""

    ten_ri = LUOC_DO[ho]
    ra: list[list[str]] = []
    so_rong = 0
    du_lieu = bg[hang:]
    # ── dạng số ĐÃ DUYỆT (A1-05a): `dang_so` của phần tử SO · `dang_so_tien[<cột gốc>]` của cột tiền; ⛔ suy lại ở đây ──
    dang_so: dict[str, str] = {c["goc"]: c["dang_so"] for (c, _j) in plan.values() if c["phep"] == "SO"}
    for k in tien_vt:
        dang_so[ban[k]] = ban["dang_so_tien"][ban[k]]
    goc_cua_ri: list[int] = []                                   # số thứ tự BẢN GHI gốc của từng dòng RI (A1-13: cột `Dòng gốc` của màn Giao dịch)
    o_chu: dict[str, int] = {}                                   # ô chữ giữ chỗ ⇒ rỗng (CHO_PHEP_CHU)
    cho_chu = CHO_PHEP_CHU.get(ho, frozenset())
    ngay_mem = NGAY_MEM.get(ho, frozenset())
    o_mem: dict[str, int] = {}                                   # ô ngày lạ ở họ PHỤ ⇒ rỗng + cờ R-ANHXA-08 (NGAY_MEM)
    for k_goc, rec in enumerate(du_lieu, hang + 1):
        if not any(c.strip() for c in rec):
            so_rong += 1
            continue
        dong = {t: "" for t in ten_ri}
        bo_dong = False                                          # A1-06: dòng ⛔ ngày (ô ngày gốc rỗng) ⇒ DÒNG BỎ — ⛔ vào RI, ⛔ chặn
        for ri, (c, j) in plan.items():
            p = c["phep"]
            if p == "HANG":
                dong[ri] = ky_chuan if c["gia_tri"] == HANG_KY_LO else c["gia_tri"]
                continue
            s = o(rec, j)
            if p == "CHON":
                dong[ri] = s
            elif p == "NGAY":
                if s:
                    iso = _ngay(s, c["thu_tu"])
                    if iso is None:
                        if ri in cho_chu and (not any(x.isdigit() for x in s) or len(s) <= 1):
                            dem(o_chu, c["goc"])
                        elif ri in ngay_mem:
                            dem(o_mem, c["goc"])
                        else:
                            dem(o_loi, c["goc"])
                    else:
                        dong[ri] = iso
                elif ri == "Ngày chứng từ" and ho in HO_NGAY_BO:
                    bo_dong = True
            elif p == "SO":
                v = _so(s, dang_so[c["goc"]])
                if v is False and ri in cho_chu and not any(x.isdigit() for x in s):
                    dem(o_chu, c["goc"])
                elif v is False:
                    dem(o_loi, c["goc"])
                elif v is not None:
                    dong[ri] = format(v, "f")
            elif p == "TRA":
                if s:
                    r = (bang_tra.get(c["bang_tra"]) or {}).get(s)
                    if r is None:
                        dem(tra_thieu, c["bang_tra"])
                    else:
                        dong[ri] = str(r)
            elif p == "TRICH":
                if s:
                    m = _MAU[c["mau"]].search(s)
                    if m is None:
                        dem(trich_kk, c["goc"])
                    else:
                        dong[ri] = m.group(1)
        if ho in HO_PS:
            gt: dict[str, Decimal | None] = {}
            for k, j in tien_vt.items():
                v = _so(o(rec, j), dang_so[ban[k]])
                if v is False:
                    dem(o_loi, ban[k])
                    v = None
                gt[k] = v
            try:
                if ban["quy_tac_dau"] == "SD-5":
                    ps_no, ps_co = ap_quy_tac_dau("SD-5", None, None, gt["cot_tien_co_dau"])
                else:
                    ps_no, ps_co = ap_quy_tac_dau(ban["quy_tac_dau"], gt["cot_no"], gt["cot_co"])
            except LoiAnhXa as e:
                dem(o_loi, ban["cot_tien_co_dau"] if e.luat == "R-ANHXA-08" else "(quy tắc dấu)")
                ps_no = ps_co = None
                if e.luat != "R-ANHXA-08":
                    luat.append(e.luat)
            dong["PS Nợ"] = "" if ps_no is None else format(ps_no, "f")
            dong["PS Có"] = "" if ps_co is None else format(ps_co, "f")
        if bo_dong:
            continue
        if ky_chuan is not None and ho in HO_NGAY_BO and dong.get("Ngày chứng từ") and dong["Ngày chứng từ"][:7] != ky_chuan:
            continue                                             # A1-07: ngoài kỳ của lô ⇒ ⛔ vào RI kỳ (CHỈ báo ở `ngoai_ky`)
        ra.append([dong[t] for t in ten_ri])
        goc_cua_ri.append(k_goc)

    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(ten_ri)
    w.writerows(ra)
    csv_ri = b.getvalue()
    theo_nhom = _theo_nhom(ten_ri, ra) if ho in HO_NGAY_BO else {}

    d = doi_chieu(noi_dung, ban, csv_ri, ky=ky_chuan)         # đường ĐỘC LẬP — kết quả được GẮN, ⛔ tự chấm
    if o_loi:
        luat.append("R-ANHXA-08")
    for k, n in d.get("o_ngoai_dang", {}).items():
        o_loi[k] = max(o_loi.get(k, 0), n)
    d["luat"] = sorted(set(d["luat"]) | set(luat))
    d["ket"] = "DO" if d["luat"] else "XANH"
    doan: list[list[int]] = []                                   # nén thành các đoạn liền nhau `[đầu, cuối]` — ⛔ danh sách dài trong báo cáo
    for g in goc_cua_ri:
        if doan and doan[-1][1] == g - 1:
            doan[-1][1] = g
        else:
            doan.append([g, g])
    canh_bao = [{"ma": "R-A1-TK", "cot": c["goc"], "so_o": trich_kk[c["goc"]]} for c in ban["cot"]
                if c.get("phep") == "TRICH" and c.get("mau") == "TK_TU_SOURCE" and trich_kk.get(c["goc"])]
    canh_bao += [{"ma": "W-O-CHU", "cot": k_, "so_o": n_} for k_, n_ in sorted(o_chu.items())]
    canh_bao += [{"ma": "R-ANHXA-08", "cot": k_, "so_o": n_} for k_, n_ in sorted(o_mem.items())] + list(d.get("canh_bao") or [])
    d.update({"o_ngoai_dang": dict(sorted(o_loi.items())), "tra_thieu": dict(sorted(tra_thieu.items())),
              "trich_khong_khop": dict(sorted(trich_kk.items())), "bo_cam": sorted(bo_cam), "cot_thieu": sorted(thieu),
              "mo_ho_so": 0, "dang_so": dict(sorted(dang_so.items())), "dang_so_xung": {}, "dong_goc_ri": doan,
              # cờ KHÔNG đỏ (A1-04): Source ⛔ khớp mẫu `Mã TK` ⇒ ô rỗng + đếm — ⛔ chặn
              "canh_bao": canh_bao,
              "sha256_ri": hashlib.sha256(csv_ri.encode("utf-8")).hexdigest(),
              KHOA_DOI_CHIEU_THEO_NHOM: theo_nhom})
    return csv_ri, d
