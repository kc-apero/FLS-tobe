# -*- coding: utf-8 -*-
"""Agent 2 — ITL raw: ghép giao dịch ↔ lệnh (WO-449 làn 4A2 · rules v2 §4 · A2-01 … A2-11).

    dung_itl_raw(ri, mapping_master, ky) -> {l1, l1_nguon, hang_cho, h1000, plt, dem}

⭐ Vào: `ri[họ]` = danh sách dòng `dict` khoá theo TÊN CỘT `hop_dong_4a.RI_*` (họ `bank` · `cash` · `p100` · `pe` · `pi` · `h1000` ·
   `plt`; bắt buộc `bank` ⛔ rỗng); `mapping_master` = `Mapping Master!A:B` (Source ⇒ LE); `ky` = `YYYY-MM`.
⭐ Ra:
   · `l1`        — một `dict` mỗi dòng giao dịch, xếp `SORT(ngày, 112 trước 111 sau)`. Khoá = CHỮ CÁI canon `A…AL` (38 vị trí,
                   `fls.canon.spec` — tên cột L1 TRÙNG ở W/X≡AB/AC và AH–AK nên ⛔ khoá theo tên) + `khoa_ghep` · `Sổ` · `Mã TK`.
                   Ô ⛔ có giá trị = `None`.
   · `l1_nguon`  — song song với `l1`: `{khoa_ghep, A…AL}` → nhãn ∈ `hop_dong_4a.NGUON_O` (C-02). `TRONG` = "máy ⛔ trả lời"
                   (AS-IS: `#N/A`), khác `RI` + ô `None` = "tra được nhưng ô rỗng" (AS-IS: ô rỗng) — hai thứ ⛔ gộp (xem
                   `classifying_khoi`).
   · `hang_cho`  — hàng `hop_dong_4a.COT_HANG_CHO`; `h1000` — `COT_H1000_CHI_TIET`; `plt` — `COT_PLT_LIEN_KET`.
   · `dem`       — số đếm (⛔ giá trị) + mã luật ĐỎ ở `dem["luat"]`.
⭐ `dung_itl_raw_chi_tiet` trả thêm danh sách ô "khác AS-IS" có tên `[(khoa_ghep, chữ cái, tên)]` cho bài parity.

⛔ Tầng: `fls.agent.*` ⛔ biết `fls.db`/`fls.repo`/`fls.api`/`fls.web`. Dùng lại `fls.adapters.pm_join` (xếp hình A–F, dung sai Σ,
   `canon_ref`) · `fls.bao_cao.phan_bo` (RATE, `KS.AL`) · `fls.ledger.classifying` (địa chỉ 7 khối) — ⛔ chép.
⛔ Tiền là `Decimal` (C-01) · ⛔ tiền qua mô hình · ⛔ giá trị ô vào thông điệp lỗi (C-04: chỉ tên cột / số đếm).

GIẢ ĐỊNH (ghi ở BG-453): ① `HD_DONG_TONG` = tiền tố HD của dòng tổng H1000 (KT3: "HD ∈ NIS·INT·COM·PIT") · ② Σ H1000 so với bank =
Σ(PS Nợ + PS Có) của DÒNG TỔNG, cùng phép `tien = Nợ + Có` của `_bank_tu_canon` · ③ H1000 chỉ điền ô L1 còn TRỐNG, PM thắng + cờ `R-A2-PM-H1000-LECH` *(chủ chốt 02/12 `C-A2-07`)* ·
④ PLT điền `S` (HD nhóm) và `T` (khi RATE chỉ còn đúng 1 CDT1) vào ô TRỐNG · ⑤ Classifying: ô tra được mà rỗng GIỮ RỖNG (luật B đo
100% ở `fls.ledger.classifying`), chỉ ô `TRONG` mới `Need to manual input`.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable, Mapping, Sequence

from fls.adapters.pm_join import (DUNG_SAI_MAC_DINH, DongBank, DongPM, canon_ref, dung_sai_cua, xep_ca_lat)
from fls.agent import hop_dong_4a as hd
from fls.bao_cao.phan_bo import LoiPhanBo, chia_nen_tang
from fls.canon.o_loi import la_o_loi
from fls.canon.tien_te import ma_tien_te
from fls.canon.spec import CANON_COLS
from fls.canon.validate import parse_so
from fls.cau_hinh.vendor import NHAN_RIENG, NHAN_THUONG, BangVen, DongVen
from fls.ledger.final_rule import KHONG_TRA_LOI

#: 38 chữ cái canon `A…AL` = `fls.canon.spec.CANON_COLS[i].letter` — khoá của hàng `l1` (quyết orchestrator 02/12: ⛔ hằng riêng
#: ở hợp đồng; nội bộ, bài so với spec).
_LETTERS: tuple[str, ...] = tuple(c.letter for c in CANON_COLS)

#: A2-03 — 15 cột `H…V` lấy từ dòng PM: chữ cái canon ← tên cột RI `p100`.
PM_VAO_L1: dict[str, str] = {
    "H": "Loại giao dịch (Payment Type)", "I": "ID PELine - Nội dung PE (Advance)", "J": "ID PELine - Nội dung PE (Urgent)",
    "K": "ID PILine - Nội dung PI", "L": "Pháp nhân thanh toán", "M": "ID PMSlip", "N": "ID PMLine", "O": "ID PESlip",
    "P": "ID PELine", "Q": "ID PISlip", "R": "ID PILine", "S": "Budget Code (HDCode)", "T": "Chủ dự toán (CDT1)",
    "U": "Chủ dự toán *", "V": "Status_Final"}
#: A2-05 — PI_Unpivot (khoá `ID PILine` ← L1 `R`) vào `AB…AF`.
#: ⭐ Tên cột đọc THEO VỊ TRÍ `hop_dong_4a.RI_PI` (⛔ gõ cứng — hợp đồng đổi tên theo tiêu đề THẬT 02/12): [3]=bắt đầu · [4]=kết thúc ·
#: [5]=hoá đơn · [6]=khác · [7]=ghi chú.
PI_VAO_L1: dict[str, str] = dict(zip(("AB", "AC", "AD", "AE", "AF"), hd.RI_PI[3:8]))
_PI_KHOA, _PI_PELINE = hd.RI_PI[1], hd.RI_PI[2]                 # ID PILine · ID PELine
_PE_PELINE, _PE_PAYEE = hd.RI_PE[1], hd.RI_PE[2]                # ID PELine · Mã đối tác (ID Payee)
assert set(PM_VAO_L1.values()) <= set(hd.RI_P100)
_TIEN_BAT_BUOC = ("Ngày chứng từ", "Số chứng từ", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản")
_PM_BAT_BUOC = ("Reference number", "Đơn vị tiền tệ (Currency)", "Tổng số tiền thanh toán (Transaction Amount)", "ID PMLine")
_KY = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

#: A2-07 — tiền tố HD của DÒNG TỔNG H1000 (KT3 §1: "200 dòng tổng (HD ∈ NIS·INT·COM·PIT)"). [GIẢ ĐỊNH ① — mã HD chính xác đo sau]
HD_DONG_TONG = ("NIS", "INT", "COM", "PIT")
#: A2-08 — HD của nhóm PLT (KT2 §0: Budget Code của MID3 mỗi tab = đúng một giá trị).
NHOM_PLT_HD: dict[str, str] = {"GI": "GI | Gross Inflow", "OMC": "OMC | Online Marketing Cost", "SC": "SC | Server Cost",
                               "PS": "PS | Profit Share", "API": "API | API"}
assert set(NHOM_PLT_HD) == set(hd.NHOM_PLT)

#: Ô "khác AS-IS" CÓ TÊN (rules v2 §4 "Xong A2"). `A2-05:W-X` cố định cho MỌI dòng nên ⛔ đếm từng ô.
KHAC_AS_IS: dict[str, str] = {
    "A2-02:HINH-D": "AS-IS VLOOKUP lấy dòng PM đầu; FLS: N bank × M PM ⇒ hàng chờ",
    "A2-02:HINH-E": "AS-IS ghép bất kể tiền tệ; FLS: tiền tệ khác nhau ⇒ hàng chờ",
    "A2-02:HINH-F": "AS-IS lấy dòng đầu của mã dùng lại / Σ lệch quá dung sai; FLS: hàng chờ",
    "A2-03:B-NHIEU-HD": "AS-IS lấy dòng PM đầu; FLS: hình B có HD/CDT1 khác nhau ⇒ hàng chờ",
    "A2-04:DUONG-2-PI": "Payee qua đường PI (PILine → PI_Unpivot → PELine → PE_Unpivot); AS-IS chỉ có đường PE",
    "A2-05:W-X": "W/X ⛔ dựng (cặp CHẾT, ITL Ledge ⛔ lấy)",
    "A2-08:PLT": "nhãn từ khoá PLT `<Payee>-<yyyymm>-No<n>` với n cố định; AS-IS n theo thứ tự dòng GL",
    "A2-07:H1000": "nhãn HD/CDT1/LE của dòng bank lấy từ H1000 theo Số CT",
}
_LY_DO_SANG_TEN = {"HINH_D": "A2-02:HINH-D", "HINH_E": "A2-02:HINH-E", "HINH_F": "A2-02:HINH-F", "B_NHIEU_HD": "A2-03:B-NHIEU-HD"}
_O_PM = tuple(PM_VAO_L1) + ("Y",) + tuple(PI_VAO_L1)

LUAT_A2 = ("R-A2-LE", "R-A2-B-NHIEU-HD", "R-A2-H1000-SIGMA", "R-A2-PM-CHUA-DUYET", "R-A2-PM-H1000-LECH")
assert all(m in hd.LUAT_4A for m in LUAT_A2)


# ───────────────────────────── tiện ích ─────────────────────────────
def _c(v: Any) -> str | None:
    if v is None:
        return None
    s = str(v).strip()
    return s or None


def _dec(v: Any, cot: str, *, rong_la_0: bool = True) -> Decimal | None:
    s = _c(v)
    if s is None:
        return Decimal(0) if rong_la_0 else None
    d: Decimal | None
    try:
        d = Decimal(s)
    except InvalidOperation:
        d = None
    if d is None:
        try:                                               # dạng kế toán `1,234.50` — qua cùng parser của khuôn HD1
            d = Decimal(str(parse_so(s)))
        except (ValueError, InvalidOperation):
            d = None
    if d is None or not d.is_finite():                     # `NaN`/`Infinity` ⛔ là tiền (R1-07)
        raise ValueError(f"cột {cot!r}: có ô ⛔ phải số hữu hạn (⛔ nêu giá trị — C-04)")
    return d


def _chu_so(d: Decimal) -> str:
    return str(int(d)) if d == d.to_integral_value() else format(d.normalize(), "f")


def _tien_khoa(v: Any) -> str:
    """= `_bo_ba_hd1._tien` — rỗng ≡ 0; `Decimal.normalize`."""
    s = parse_so(v)
    if s is None:
        return "0"
    d = Decimal(str(s))
    return "0" if d == 0 else format(d.normalize(), "f")


def khoa_dong(so_ct: Any, no: Any, co: Any, tk: Any, cur: Any) -> str:
    """A2-01 — `khoa_ghep` gốc = sha256 *(16 hex)* của `[Số CT · PS Nợ · PS Có · Tài khoản(=Source) · tiền tệ]` ĐÃ chuẩn hoá.

    ⚠ CÙNG phép với `tools/khuon_dong_bang/_bo_ba_hd1.khoa_ghep` *(nơi sinh cột `khoa_ghep` của ảnh HD1)* — `fls.agent` ⛔ import
    `tools/`, nên phép được dựng lại ở đây và bài `test_A2_01_khoa_bang_phep_bam_cua_khuon_HD1` KHÓA hai bản bằng nhau."""
    tk_c = "" if _c(tk) is None else " ".join(str(tk).split())
    phan = [canon_ref(so_ct) or "", _tien_khoa(no), _tien_khoa(co), tk_c, " ".join(str(cur or "").split()).upper()]
    return hashlib.sha256(json.dumps(phan, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()[:16]


def bam_ten(ten: Any) -> str:
    """`h:<10 hex>` — mã băm xác định của MỘT tên (Source `R | <số TK>_…` · Payee). `dem` · lời lỗi · báo cáo ⛔ mang tên rõ (R1-05, C-04):
    chỉ số đếm hoặc mã này; người cần tra ngược băm TÊN họ có trong tay (`bam_ten("…") == mã`)."""
    return "h:" + hashlib.sha256(" ".join(str(ten).split()).encode("utf-8")).hexdigest()[:10]


def _dem_cot(ri_ho: Sequence[Mapping[str, Any]], ho: str, cot: Iterable[str]) -> None:
    if not ri_ho:
        return
    thieu = [c for c in cot if c not in ri_ho[0]]
    if thieu:
        raise ValueError(f"RI {ho!r} thiếu cột: {thieu}")


class _D:
    """Một dòng giao dịch (bank/cash) đã đọc."""
    __slots__ = ("ho", "i", "ngay", "so_ct", "dien_giai", "cur", "no", "co", "tk", "ma_tk", "no_s", "co_s", "khoa")

    def __init__(self, ho: str, i: int, r: Mapping[str, Any]) -> None:
        self.ho, self.i = ho, i
        self.ngay, self.so_ct, self.dien_giai = _c(r.get("Ngày chứng từ")), _c(r.get("Số chứng từ")), _c(r.get("Diễn giải"))
        self.cur, self.tk, self.ma_tk = _c(r.get("Đơn vị tiền tệ")), _c(r.get("Tài khoản")), _c(r.get("Mã TK"))
        self.no, self.co = _dec(r.get("PS Nợ"), "PS Nợ"), _dec(r.get("PS Có"), "PS Có")
        self.no_s, self.co_s = _c(r.get("PS Nợ")), _c(r.get("PS Có"))
        self.khoa = ""

    @property
    def tien(self) -> Decimal:
        return self.no + self.co


# ───────────────────────────── lõi ─────────────────────────────
def dung_itl_raw(ri: Mapping[str, Sequence[Mapping[str, Any]]], mapping_master: Mapping[str, str], ky: str, *,
                 pe_cdt1: Mapping[tuple[str, str], Mapping[str, Decimal]] | None = None) -> dict[str, Any]:
    """Chữ ký WO-449 §1. `pe_cdt1` (tuỳ chọn, GIẢ ĐỊNH ở BG) = `{(Payee, yyyymm): {CDT1: PE}}` — đầu vào RATE của A2-08."""
    return dung_itl_raw_chi_tiet(ri, mapping_master, ky, pe_cdt1=pe_cdt1)[0]


def dung_itl_raw_chi_tiet(ri: Mapping[str, Sequence[Mapping[str, Any]]], mapping_master: Mapping[str, str], ky: str, *,
                          pe_cdt1: Mapping[tuple[str, str], Mapping[str, Decimal]] | None = None
                          ) -> tuple[dict[str, Any], list[tuple[str, str, str]]]:
    if not isinstance(ky, str) or not _KY.match(ky):
        raise ValueError("ky phải dạng YYYY-MM")
    ho_la = sorted(set(ri) - set(hd.HO_4A))
    if ho_la:
        raise ValueError(f"RI có họ lạ: {ho_la}")
    bank_r, cash_r, p100_r = ri.get("bank") or [], ri.get("cash") or [], ri.get("p100") or []
    if not bank_r:
        raise ValueError("RI 'bank' rỗng — họ BẮT BUỘC (A1-12), ⛔ chạy trên tập rỗng (Đ3)")
    _dem_cot(bank_r, "bank", _TIEN_BAT_BUOC)
    _dem_cot(cash_r, "cash", _TIEN_BAT_BUOC)
    _dem_cot(p100_r, "p100", _PM_BAT_BUOC)
    dem: dict[str, Any] = {"ky": ky, "luat": {m: 0 for m in LUAT_A2}}
    khac: list[tuple[str, str, str]] = []

    # ── A2-01 khoá dòng ──
    dong = [_D("bank", i, r) for i, r in enumerate(bank_r)] + [_D("cash", i, r) for i, r in enumerate(cash_r)]
    thay: dict[str, int] = defaultdict(int)
    trung = 0
    for d in dong:
        base = khoa_dong(d.so_ct, d.no_s, d.co_s, d.tk, d.cur)
        thay[(d.ho, base)] += 1
        n = thay[(d.ho, base)]
        if d.ho == "cash":
            d.khoa = f"{base}#{n}"                      # Cash LUÔN có #n: Ref Cash (PT/PC + STT) đổi khi chèn/xoá dòng
        else:
            d.khoa = base if n == 1 else f"{base}#{n}"
            trung += n > 1
    dem.update(so_dong_bank=len(bank_r), so_dong_cash=len(cash_r), so_dong_l1=len(dong), trung_khoa=trung,
               ngoai_ky=sum(1 for d in dong if (d.ngay or "")[:7] != ky))

    # ── tra cứu PM / PE / PI ──
    pm_hang: dict[int, Mapping[str, Any]] = {}
    pm: list[DongPM] = []
    for j, r in enumerate(p100_r, start=1):
        pm_hang[j] = r
        pm.append(DongPM(dong_sheet=j, slip=_c(r.get("ID PMSlip")) or "", line=_c(r.get("ID PMLine")) or "",
                         tien=_dec(r.get("Tổng số tiền thanh toán (Transaction Amount)"), "Tổng số tiền thanh toán", rong_la_0=False),
                         cur=_c(r.get("Đơn vị tiền tệ (Currency)")) or "", status=_c(r.get("Status_Final")) or "",
                         ref=canon_ref(r.get("Reference number")), hd=_c(r.get("Budget Code (HDCode)")),
                         cdt1=_c(r.get("Chủ dự toán (CDT1)")), ref_tho=_c(r.get("Reference number"))))
    dem["pm_line_trung"] = _so_trung(r.get("ID PMLine") for r in p100_r)
    pe_payee, dem["pe_trung"] = _tra_cuu(ri.get("pe") or [], _PE_PELINE, _PE_PAYEE)
    pi_hang, dem["pi_trung"] = _tra_cuu_hang(ri.get("pi") or [], _PI_KHOA)

    # ── A2-02 ghép tới ID PMLine (⛔ PMSlip) ──
    bank_pm = [DongBank(dong_sheet=k, ref=canon_ref(d.so_ct), tien=d.tien, cur=d.cur or "") for k, d in enumerate(dong, start=1)]
    nhom, tk = xep_ca_lat(bank_pm, pm)
    dem.update(khong_co_ma=tk.khong_co_ma, khong_thay_ma_pm=tk.khong_thay_ma_PM, hinh={k: v for k, v in sorted(tk.theo_hinh.items())},
               dong_theo_hinh={k: v for k, v in sorted(tk.dong_theo_hinh.items())})
    chon: dict[int, Mapping[str, Any]] = {}         # dòng giao dịch (1-based) → hàng RI p100 được chọn
    chua_duyet: set[int] = set()
    pm_da_ghep: set[int] = set()                   # dòng PM (1-based) đã ghép vào ≥ 1 dòng bank ở hình A/B/C
    hang_cho: list[dict[str, str]] = []
    ly_do_dong: dict[int, str] = {}
    ma_cho: dict[str, str] = {}                    # khoa_ghep → mã `MA_KHAC_AS_IS` của dòng hình D/E/F

    def cho(khoa: str, khoi: str, ly: str, chi_tiet: str) -> None:
        assert ly in hd.LY_DO_HANG_CHO
        hang_cho.append({"khoa_ghep": khoa, "khoi": khoi, "ly_do": ly, "chi_tiet": chi_tiet, "lam_boi": "A2"})

    for n in nhom:
        if n.ghep_duoc:
            kh = {(p.hd or "", p.cdt1 or "") for p in n.pm}
            sai_khoi = [k for k, i in (("hd", 0), ("cdt1", 1)) if len({x[i] for x in kh}) > 1] if n.hinh == "B" else []
            if sai_khoi:
                for b in n.bank:
                    for k in sai_khoi:
                        cho(dong[b.dong_sheet - 1].khoa, k, "B_NHIEU_HD", f"hình B: {len(n.pm)} dòng PM khác {k}")
                    ly_do_dong[b.dong_sheet] = "B_NHIEU_HD"
                dem["luat"]["R-A2-B-NHIEU-HD"] += len(n.bank)
                continue
            pm_da_ghep.update(p.dong_sheet for p in n.pm)
            dau = n.pm[0]                                  # A/C: đúng 1 dòng PM · B (HD, CDT1 giống nhau): dòng đầu = AS-IS
            for b in n.bank:
                chon[b.dong_sheet] = pm_hang[dau.dong_sheet]
                if any((p.status or "").strip().lower() != "approve" for p in n.pm):     # A2-11: ⛔ lọc, chỉ cờ
                    chua_duyet.add(b.dong_sheet)
        else:
            for b in n.bank:
                cho(dong[b.dong_sheet - 1].khoa, hd.KHOI_CA_DONG, f"HINH_{n.hinh}", f"{len(n.bank)} dòng bank × {len(n.pm)} dòng PM · {n.ly_do}")
                ly_do_dong[b.dong_sheet] = f"HINH_{n.hinh}"
                # mã dùng lại (≥ 2 dòng PM cùng mã mà Σ ⛔ khớp) tách khỏi hàng chờ mặc định D/E/F (orchestrator 02/12 09:32)
                ma_cho[dong[b.dong_sheet - 1].khoa] = ("A2-02_MA_DUNG_LAI" if n.hinh == "F" and len(n.pm) >= 2
                                                       else "A2-02_HANG_CHO_DEF")
    dem["luat"]["R-A2-PM-CHUA-DUYET"] = len(chua_duyet)
    dem["pm_chua_duyet_khoa"] = [dong[k - 1].khoa for k in sorted(chua_duyet)]

    # ── dựng hàng L1 (chưa sắp) ──
    hang: list[dict[str, Any]] = []
    nguon: list[dict[str, str]] = []
    for k, d in enumerate(dong, start=1):
        h: dict[str, Any] = dict.fromkeys(_LETTERS)
        ng: dict[str, str] = dict.fromkeys(_LETTERS, "TRONG")
        h.update(A=d.ngay, B=d.so_ct, C=d.dien_giai, D=d.cur, E=d.no_s, F=d.co_s, G=d.tk)
        for c in "ABCDEFG":
            ng[c] = "RI"
        p = chon.get(k)
        if p is not None:
            for c, cot in PM_VAO_L1.items():
                h[c], ng[c] = _c(p.get(cot)), "RI"
            _payee_va_pi(h, ng, p, pe_payee, pi_hang, dong[k - 1].khoa, khac)
        hang.append(h)
        nguon.append(ng)

    # ── A2-06 LE + AK (AL sau khi SORT) ──
    thieu_src: dict[str, int] = defaultdict(int)
    for k, d in enumerate(dong):
        h, ng = hang[k], nguon[k]
        le = mapping_master.get(d.tk) if d.tk is not None else None
        if _c(le) is None:                                 # A2-10: Source ⛔ có ở Mapping Master ⇒ ĐỎ
            dem["luat"]["R-A2-LE"] += 1
            thieu_src[d.tk or ""] += 1
        else:
            h["AG"], ng["AG"] = _c(le), "RI"
        _le_phan_nhan(h, ng)
    dem["so_source_thieu_le"], dem["source_thieu_le"] = len(thieu_src), sorted(bam_ten(t) for t in thieu_src)   # R1-05: ⛔ tên Source (= số TK)

    # ── A2-07 H1000 · A2-08 PLT — chỉ điền ô TRỐNG, ⛔ đè PM ──
    h1000_ra = _h1000(ri.get("h1000") or [], dong, hang, nguon, dem, cho)
    plt_ra, plt_phan_bo = _plt(ri.get("plt") or [], dong, hang, nguon, dem, cho, pe_cdt1)

    # ── hàng chờ ⇒ ô PM `Y`/`AB…` vốn TRONG; khác AS-IS có tên ──
    for k, d in enumerate(dong, start=1):
        ten = _LY_DO_SANG_TEN.get(ly_do_dong.get(k, ""))
        if ten:
            for c in _O_PM:
                khac.append((d.khoa, c, ten))
    # ── SORT(ngày) ổn định: 112 trước, 111 sau (A1-06) ──
    thu_tu = sorted(range(len(dong)), key=lambda k: dong[k].ngay or "9999-99-99")
    l1, l1_nguon = [], []
    for pos, k in enumerate(thu_tu, start=1):
        h, ng, d = hang[k], nguon[k], dong[k]
        if h["AG"] is not None:
            h["AL"], ng["AL"] = str(pos), "ENGINE"          # `ITL#No` = số thứ tự dòng: giữ để đối chiếu, ⛔ làm khoá
        h.update(khoa_ghep=d.khoa, **{"Sổ": hd.SO_CUA_HO[d.ho], "Mã TK": d.ma_tk})
        l1.append(h)
        l1_nguon.append({"khoa_ghep": d.khoa, **ng})
    dem["khac_as_is_o"] = {t: sum(1 for x in khac if x[2] == t) for t in sorted({x[2] for x in khac})}   # đếm Ô theo tên chi tiết
    dem["classifying_ntmi"] = {kh: sum(1 for h, n in zip(l1, l1_nguon) if classifying_khoi(h, n)[kh] == KHONG_TRA_LOI)
                               for kh in hd.KHOI_4A}
    dem["luat"] = dict(dem["luat"])
    pm_chi_muc = [{"ID PMLine": _c(r.get("ID PMLine")) or "", "Reference number": _c(r.get("Reference number")) or "",
                   "Tổng số tiền thanh toán (Transaction Amount)": _c(r.get("Tổng số tiền thanh toán (Transaction Amount)")) or "",
                   "Đơn vị tiền tệ (Currency)": _c(r.get("Đơn vị tiền tệ (Currency)")) or "",
                   "Status_Final": _c(r.get("Status_Final")) or "", "da_ghep": j in pm_da_ghep,
                   "Timestamp": _c(r.get("Timestamp")) or "", "Budget Code (HDCode)": _c(r.get("Budget Code (HDCode)")) or "",
                   "Chủ dự toán (CDT1)": _c(r.get("Chủ dự toán (CDT1)")) or ""}
                  for j, r in sorted(pm_hang.items())]
    kq = {"l1": l1, "l1_nguon": l1_nguon, "hang_cho": hang_cho, "h1000": h1000_ra, "plt": plt_ra, "plt_phan_bo": plt_phan_bo,
          "pm": pm_chi_muc, "khac_as_is": _khac_theo_ma(dong, hang_cho, khac, plt_ra, ma_cho, dem), "dem": dem}
    assert tuple(kq) == tuple(k for k in hd.KHOA_KQ_A2 if k in kq) and set(kq) == set(hd.KHOA_KQ_A2)
    return kq, khac


def _khac_theo_ma(dong, hang_cho, khac, plt_ra, ma_cho, dem) -> dict[str, list[str]]:
    """`khac_as_is` = {mã ∈ `MA_KHAC_AS_IS`: [khoa_ghep]} — dòng CỐ Ý khác AS-IS (A4-12 ⛔ tính trượt HD1). `A4-14` thuộc A4."""
    ra = {m: set() for m in hd.MA_KHAC_AS_IS if m.startswith("A2-")}
    ra["A2-01_KHOA"] = {d.khoa for d in dong if d.ho == "cash" or "#" in d.khoa}
    for x in hang_cho:
        if x["ly_do"] == "B_NHIEU_HD":
            ra["A2-03_B_NHIEU_HD"].add(x["khoa_ghep"])
    for k, m in ma_cho.items():
        ra[m].add(k)
    ra["A2-07_H1000"] = set(dem["h1000_gan_khoa"])
    ra["A2-04_PAYEE_PI"] = {k for k, c, t in khac if t == "A2-04:DUONG-2-PI"}
    ra["A2-08_PLT_N"] = {x["khoa_ghep"] for x in plt_ra}
    return {m: sorted(v) for m, v in ra.items()}


class _Gia:
    """Dòng giả cho `_plt` khi chạy lại sau A3 (chỉ cần `ngay` · `khoa` · `ho`)."""
    __slots__ = ("ngay", "khoa", "ho")

    def __init__(self, ngay: str | None, khoa: str, ho: str) -> None:
        self.ngay, self.khoa, self.ho = ngay, khoa, ho


def noi_plt(kq_a2: Mapping[str, Any], ri_plt: Sequence[Mapping[str, Any]], y_ab: Mapping[str, tuple[str, str]], *,
            hd_final: Mapping[str, str] | None = None,
            pe_cdt1: Mapping[tuple[str, str], Mapping[str, Decimal]] | None = None) -> dict[str, Any]:
    """A2-08 CHẠY LẠI SAU A3 — "dòng chưa có Payee ⇒ chạy lại sau A3" (rules v2 §4).

    ĐO 02/12 sổ RAW: chỉ 2/13.153 dòng L1 có CẢ `Y` (Payee) lẫn `AB` (kỳ DV) từ đường PM/PI ⇒ khoá bank `<Payee>-<yyyymm>-No<n>` ⛔ dựng
    được ở A2; Payee/tháng cuối cùng (Final) đến từ A3. `y_ab` = `{khoa_ghep: (Payee, tháng)}` với tháng `YYYYMM` hoặc `YYYY-MM-DD`; chỉ
    điền ô `Y`/`AB` còn TRỐNG của dòng `l1` (⛔ đè PM/PI). `hd_final` = `{khoa_ghep: HD Final}` (A3): có ⇒ `n` đếm RIÊNG từng nhóm
    (dòng cùng Payee-tháng khác HD ⛔ chiếm số thứ tự). ⛔ sửa `kq_a2` — trả bản liên kết MỚI: `{plt, plt_phan_bo, hang_cho, dem, l1, l1_nguon, khac_as_is}` — `l1`/`l1_nguon` = bản ĐÃ điền nhãn `Y`·`AB`·`S`·`T` của dòng vừa nối (A4 dùng thay `kq_a2["l1"]`), `khac_as_is["A2-08_PLT_N"]` làm tươi.
    """
    hang = [dict(h) for h in kq_a2["l1"]]
    nguon = [dict(n) for n in kq_a2["l1_nguon"]]
    dong = [_Gia(h["A"], h["khoa_ghep"], "bank" if h["Sổ"] == "112" else "cash") for h in hang]
    dem: dict[str, Any] = {}
    hang_cho: list[dict[str, str]] = []

    def cho(khoa: str, khoi: str, ly: str, chi_tiet: str) -> None:
        assert ly in hd.LY_DO_HANG_CHO
        hang_cho.append({"khoa_ghep": khoa, "khoi": khoi, "ly_do": ly, "chi_tiet": chi_tiet, "lam_boi": "A2"})

    dien = 0
    for k, h in enumerate(hang):
        v = y_ab.get(h["khoa_ghep"])
        if v is None:
            continue
        payee, th = _c(v[0]), _c(v[1])
        if th and re.fullmatch(r"\d{6}", th):
            th = f"{th[:4]}-{th[4:]}-01"
        if payee and th and re.match(r"^\d{4}-\d{2}", th):
            if h["Y"] is None and h["AB"] is None:
                h["Y"], nguon[k]["Y"] = payee, "RULE"
                h["AB"], nguon[k]["AB"] = th, "RULE"
                dien += 1
    hd_loc = None if hd_final is None else [_c(hd_final.get(h["khoa_ghep"])) or h["S"] for h in hang]
    plt_ra, phan_bo = _plt(ri_plt, dong, hang, nguon, dem, cho, pe_cdt1, hd_loc)
    dem["y_ab_dien"] = dien
    khac = {m: list(v) for m, v in kq_a2.get("khac_as_is", {}).items()}
    khac["A2-08_PLT_N"] = sorted({x["khoa_ghep"] for x in plt_ra})            # làm tươi: các dòng VỪA nối
    l1_nguon = [{"khoa_ghep": h["khoa_ghep"], **{c: n[c] for c in _LETTERS}} for h, n in zip(hang, nguon)]
    return {"plt": plt_ra, "plt_phan_bo": phan_bo, "hang_cho": hang_cho, "dem": dem, "l1": hang, "l1_nguon": l1_nguon,
            "khac_as_is": khac}


def _so_trung(xs: Iterable[Any]) -> int:
    v = [c for c in (_c(x) for x in xs) if c is not None]
    return len(v) - len(set(v))


def _tra_cuu(rows: Sequence[Mapping[str, Any]], khoa: str, lay: str) -> tuple[dict[str, str | None], int]:
    """`VLOOKUP(khoá, {khoa, lay}, 2, FALSE)` — DÒNG ĐẦU thắng (= AS-IS); đếm khoá trùng."""
    ra: dict[str, str | None] = {}
    for r in rows:
        k = _c(r.get(khoa))
        if k is not None and k not in ra:
            ra[k] = _c(r.get(lay))
    return ra, _so_trung(r.get(khoa) for r in rows)


def _tra_cuu_hang(rows: Sequence[Mapping[str, Any]], khoa: str) -> tuple[dict[str, Mapping[str, Any]], int]:
    ra: dict[str, Mapping[str, Any]] = {}
    for r in rows:
        k = _c(r.get(khoa))
        if k is not None and k not in ra:
            ra[k] = r
    return ra, _so_trung(r.get(khoa) for r in rows)


def _payee_va_pi(h, ng, p, pe_payee, pi_hang, khoa, khac) -> None:
    """A2-04 Payee hai đường · A2-05 PI → AB…AF. W/X ⛔ dựng."""
    pe_line, pi_line = _c(p.get("ID PELine")), _c(p.get("ID PILine"))
    y = pe_payee.get(pe_line) if pe_line else None
    if pe_line and pe_line in pe_payee:                       # (1) AS-IS: `ID PELine` (P) → PE_Unpivot!S → E
        h["Y"], ng["Y"] = y, "RI"
    elif pi_line and pi_line in pi_hang:                      # (2) khác AS-IS: PILine → PI_Unpivot!T → R (ID PELine) → PE
        pl = _c(pi_hang[pi_line].get(_PI_PELINE))
        if pl and pl in pe_payee:
            h["Y"], ng["Y"] = pe_payee[pl], "RI"
            khac.append((khoa, "Y", "A2-04:DUONG-2-PI"))
    if pi_line and pi_line in pi_hang:
        for c, cot in PI_VAO_L1.items():
            h[c], ng[c] = _c(pi_hang[pi_line].get(cot)), "RI"


def _split_sheets(van: str, delim: str) -> list[str]:
    """`SPLIT(van, delim)` của Google Sheets với mặc định `split_by_each = TRUE` · `remove_empty_text = TRUE`: MỖI KÝ TỰ của `delim` là một
    dấu tách (`" - "` ⇒ tách ở mọi khoảng trắng VÀ mọi gạch nối, dấu liền nhau gộp một). ⚠ ĐO 02/12 trên sổ RAW kỳ 2026-09: tách đúng
    chuỗi `" - "` lệch AS-IS ở 26 ô `AI`/`AJ`; tách theo từng ký tự thì 0 (xem `tools/do_a2_voi_raw.py`)."""
    return [t for t in re.split("[" + re.escape(delim) + "]+", van) if t]


def _le_phan_nhan(h, ng) -> None:
    """A2-06 `AH:AJ` = tách `Pháp nhân thanh toán` theo `" - "` · `AK` = (AG = AH)."""
    le, pn = h["AG"], h["L"]
    if pn is not None:
        for c, v in zip(("AH", "AI", "AJ"), _split_sheets(pn, " - ")):       # mảnh thứ i ⇒ ô thứ i (⛔ dồn phần dư vào AJ)
            h[c], ng[c] = v, "ENGINE"
    if le is not None and h["AH"] is not None:             # AS-IS đo 02/12: AK chỉ có giá trị ở dòng ĐÃ có pháp nhân trả (AH); ⛔ FALSE cho dòng ⛔ PM
        h["AK"], ng["AK"] = "TRUE" if le == h["AH"] else "FALSE", "ENGINE"


def classifying_khoi(l1_hang: Mapping[str, Any], nguon_hang: Mapping[str, str]) -> dict[str, str | None]:
    """A2-09 — `Classifying` của 7 khối = `iferror(<ô L1>, "Need to manual input")` (địa chỉ = `hop_dong_4a.COT_KHOI_L1`).

    Ô `TRONG` (máy ⛔ trả lời — AS-IS `#N/A`) ⇒ `Need to manual input`. Ô tra được mà rỗng ⇒ GIỮ RỖNG: `fls.ledger.classifying`
    đo luật B khớp 100,0000% cả 7 khối (luật A — rỗng cũng thành NTMI — chỉ 84,87%…99,97%). [GIẢ ĐỊNH ⑤]"""
    ra: dict[str, str | None] = {}
    for khoi, c in hd.COT_KHOI_L1.items():
        v = l1_hang.get(c)
        ra[khoi] = KHONG_TRA_LOI if (nguon_hang.get(c) == "TRONG" or la_o_loi(v)) else _c(v)
    return ra


# ───────────────────────────── A2-07 H1000 ─────────────────────────────
def _la_dong_tong(hd_code: str | None) -> bool:
    return bool(hd_code) and hd_code.split("|")[0].strip() in HD_DONG_TONG        # đúng như `kt3.loai_tu_hd` (⛔ hạ/hoa — HD mã sẵn viết hoa)


def _h1000(rows, dong, hang, nguon, dem, cho) -> list[dict[str, str]]:
    ra: list[dict[str, str]] = []
    dem.update(h1000_dong_tong_khop=0, h1000_khong_so_ct=0, h1000_khong_co_bank=0, h1000_xung_dot_pm=0, h1000_so_dong=len(rows),
               h1000_gan_khoa=[], pm_h1000_lech_khoa=[])
    if not rows:
        return ra
    thieu = [c for c in ("Số chứng từ", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Budget Code (HDCode)") if c not in rows[0]]
    if thieu:
        raise ValueError(f"RI 'h1000' thiếu cột: {thieu}")
    theo: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for r in rows:
        k = canon_ref(r.get("Số chứng từ"))
        if k is None:
            dem["h1000_khong_so_ct"] += 1
        else:
            theo[k].append(r)
    bank_theo: dict[str, list[int]] = defaultdict(list)
    for k, d in enumerate(dong):
        if d.so_ct and canon_ref(d.so_ct):
            bank_theo[canon_ref(d.so_ct)].append(k)
    dem["h1000_khong_co_bank"] = len([k for k in theo if k not in bank_theo])
    for so, ks in sorted(bank_theo.items()):
        hr = theo.get(so)
        if not hr:
            continue
        tong = [r for r in hr if _la_dong_tong(_c(r.get("Budget Code (HDCode)")))]
        if not tong:
            continue
        hds = {(_c(r.get("Budget Code (HDCode)")) or "") for r in tong}
        if len(hds) > 1:
            for k in ks:
                cho(dong[k].khoa, "hd", "CHO_NGUOI", f"H1000: {len(hds)} HD tổng khác nhau cùng Số CT")
            continue
        s_h = sum((_dec(r.get("PS Nợ"), "PS Nợ") + _dec(r.get("PS Có"), "PS Có") for r in tong), Decimal(0))
        s_b = sum((dong[k].tien for k in ks), Decimal(0))
        # Tiền tệ RỖNG = ⛔ biết (⛔ phải "khác") — như `pm_join._cur`. ĐO 02/12 sổ H1000: 9/176 Số CT dòng tổng ⛔ ghi tiền tệ
        # mà Σ vẫn khớp bank; tính "rỗng ≠ VND" ⇒ 17 Số CT lệch, tính đúng ⇒ 8.
        cb = {m for m in (ma_tien_te(dong[k].cur) for k in ks) if m}
        ch = {m for m in (ma_tien_te(_c(r.get("Đơn vị tiền tệ"))) for r in tong) if m}
        khac_tien = bool(cb and ch and not (cb & ch))
        ds = DUNG_SAI_MAC_DINH if khac_tien else dung_sai_cua(cb | ch)
        if khac_tien or abs(s_h - s_b) > ds:
            dem["luat"]["R-A2-H1000-SIGMA"] += len(ks)
            for k in ks:
                cho(dong[k].khoa, hd.KHOI_CA_DONG, "H1000_SIGMA", "tiền tệ H1000 ≠ bank" if khac_tien else f"Σ H1000 − tiền bank = {s_h - s_b}")
            continue
        dem["h1000_dong_tong_khop"] += 1
        t0 = tong[0]
        for k in ks:
            xung = False
            for c, v in (("S", _c(t0.get("Budget Code (HDCode)"))), ("T", _c(t0.get("Chủ dự toán (CDT1)"))),
                         ("AG", _c(t0.get("LE")))):
                if v is None:
                    continue
                if hang[k][c] is None:
                    hang[k][c], nguon[k][c] = v, "H1000"
                    if dong[k].khoa not in dem["h1000_gan_khoa"]:
                        dem["h1000_gan_khoa"].append(dong[k].khoa)
                elif c in ("S", "T") and hang[k][c] != v:
                    xung = True
            dem["h1000_xung_dot_pm"] += xung                 # đếm DÒNG bank, ⛔ đếm ô
            if xung:                                         # PM thắng + báo: `R-A2-PM-H1000-LECH` (A4 liệt kê)
                dem["luat"]["R-A2-PM-H1000-LECH"] += 1
                dem["pm_h1000_lech_khoa"].append(dong[k].khoa)
        id_tong = {id(r) for r in tong}
        for r in hr:                                        # chi tiết phân bổ → ITL file 2/2 (⛔ cộng vào file 1/2)
            if id(r) in id_tong:
                continue
            ra.append({"khoa_ghep": dong[ks[0]].khoa, "Số chứng từ": _c(r.get("Số chứng từ")) or "",
                       "Kỳ lương": _c(r.get("Kỳ lương")) or "", "Loại sổ": _c(r.get("Loại sổ")) or "",
                       "Budget Code (HDCode)": _c(r.get("Budget Code (HDCode)")) or "",
                       "Chủ dự toán (CDT1)": _c(r.get("Chủ dự toán (CDT1)")) or "", "LE": _c(r.get("LE")) or "",
                       "PS Nợ": _chu_so(_dec(r.get("PS Nợ"), "PS Nợ")), "PS Có": _chu_so(_dec(r.get("PS Có"), "PS Có"))})
    return ra


# ───────────────────────────── A2-08 PLT ─────────────────────────────
def _thang(ngay: str | None) -> str | None:
    return f"{ngay[:4]}{ngay[5:7]}" if ngay and re.match(r"^\d{4}-\d{2}", ngay) else None


def _plt(rows, dong, hang, nguon, dem, cho, pe_cdt1, hd_loc: Sequence[str | None] | None = None
         ) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    dem.update(plt_so_dong=len(rows), plt_khong_co_bank=0, plt_dong_cho_payee=0,
               plt_rate={"vendor_thang": 0, "loi": []})
    if not rows:
        return [], []
    thieu = [c for c in ("Nhóm", "Khoá B", "Mã đối tác (ID Payee)", "PE Amount", "PM Amount") if c not in rows[0]]
    if thieu:
        raise ValueError(f"RI 'plt' thiếu cột: {thieu}")
    mid3_all: dict[str, Mapping[str, Any]] = {}
    for r in rows:
        k = _c(r.get("Khoá B"))
        if k is not None and k not in mid3_all:
            mid3_all[k] = r
    # `hd_loc` (HD Final từ A3) ⇒ n đếm RIÊNG từng nhóm: AS-IS `COUNTIF` chạy trên tab GL đã LỌC theo HD của nhóm (`Filter = OMC | …`),
    # nên dòng cùng Payee-tháng nhưng khác HD ⛔ chiếm số thứ tự. ⛔ `hd_loc` ⇒ đếm mọi dòng cùng Payee-tháng.
    luot: list[tuple[str | None, dict[str, Mapping[str, Any]]]] = [(None, mid3_all)]
    if hd_loc is not None:
        luot = []
        for x in sorted({_c(r.get("Nhóm")) or "" for r in rows}):
            luot.append((x, {k: r for k, r in mid3_all.items() if (_c(r.get("Nhóm")) or "") == x}))
    # AS-IS GL = ITL Ledge = 112 + 111 ⇒ dòng cash CÓ vào đếm `n` và CÓ vào số dòng còn thiếu Payee/tháng (orchestrator chốt 02/12, R1-08)
    chua_payee = sum(1 for h in hang if not (h["Y"] and _thang(h["AB"])))
    ra, da_khop = [], set()
    linked: list[tuple[int, str, str, Mapping[str, Any]]] = []
    for nhom_x, mid3 in luot:
        # n CỐ ĐỊNH theo (ngày, khoa_ghep) trong nhóm Payee-tháng (AS-IS: theo thứ tự dòng GL ⇒ trôi)
        nhom: dict[tuple[str, str], list[int]] = defaultdict(list)
        for k, h in enumerate(hang):
            th = _thang(h["AB"])
            if h["Y"] and th and (nhom_x is None or hd_loc[k] == NHOM_PLT_HD.get(nhom_x)):
                nhom[(h["Y"], th)].append(k)
        _noi_nhom(nhom, mid3, dong, hang, nguon, cho, ra, da_khop, linked)
    dem["plt_khong_co_bank"] = len({k for k in mid3_all} - da_khop)
    dem["plt_dong_cho_payee"] = dem["plt_khong_co_bank"] if chua_payee else 0
    phan_bo = _rate(linked, hang, nguon, dem, pe_cdt1) if pe_cdt1 is not None and linked else []
    return ra, phan_bo


def _noi_nhom(nhom, mid3, dong, hang, nguon, cho, ra, da_khop, linked) -> None:
    for (payee, th), ks in sorted(nhom.items()):
        ks.sort(key=lambda k: (dong[k].ngay or "", dong[k].khoa))
        for n, k in enumerate(ks, start=1):
            khoa_b = f"{payee}-{th}-No{n}"
            r = mid3.get(khoa_b)
            if r is None:
                continue
            da_khop.add(khoa_b)
            lech = (_c(r.get("Mã đối tác (ID Payee)")) or payee) != payee
            ra.append({"khoa_ghep": dong[k].khoa, "Khoá B": khoa_b, "Nhóm": _c(r.get("Nhóm")) or "",
                       "Mã đối tác (ID Payee)": payee, "co_lech_payee": "TRUE" if lech else "FALSE"})
            if lech:
                cho(dong[k].khoa, "id_payee", "PLT_PAYEE_LECH", "Payee của dòng bank ≠ Payee của dòng MID 3 cùng khoá")
            linked.append((k, payee, th, r))
            hd_nhom = NHOM_PLT_HD.get(_c(r.get("Nhóm")) or "")
            if hd_nhom and hang[k]["S"] is None:
                hang[k]["S"], nguon[k]["S"] = hd_nhom, "PLT"


def _giau_payee(van: str, payee: Iterable[str]) -> str:
    """Thay mọi Payee xuất hiện trong lời lỗi của `phan_bo` bằng mã băm (dài trước — ⛔ `VD-1` ăn một phần `VD-10`). R1-05."""
    for p in sorted(payee, key=len, reverse=True):
        van = van.replace(p, bam_ten(p))
    return van


def _rate(linked, hang, nguon, dem, pe_cdt1) -> list[dict[str, str]]:
    """RATE_cdt = PE_cdt ÷ Σ PE theo Vendor-tháng — qua `fls.bao_cao.phan_bo.chia_nen_tang` (⛔ chép) + `KS.AL`."""
    o: dict[tuple[str, str], Decimal] = defaultdict(lambda: Decimal(0))
    p: dict[tuple[str, str], Decimal] = defaultdict(lambda: Decimal(0))
    loi: list[str] = []
    for _k, payee, th, r in linked:
        o[(payee, th)] += _dec(r.get("PE Amount"), "PE Amount")
        p[(payee, th)] += _dec(r.get("PM Amount"), "PM Amount")
    dung = {k for k in o if k in pe_cdt1}
    for k in sorted(set(o) - dung):
        loi.append(f"{bam_ten(k[0])} · {k[1]}: ⛔ có PE theo CDT1 để chia RATE")
    pe = {k: dict(pe_cdt1[k]) for k in sorted(dung)}
    cdt = tuple(sorted({c for d in pe.values() for c in d}))
    rate: dict[tuple[str, str], dict[str, Decimal]] = {}
    kq_chia: dict = {}
    if pe and cdt:
        ven = BangVen(nguon="a2-plt", cdt1=cdt, nhan_rieng=NHAN_RIENG, dong=tuple(
            DongVen(thu_tu=i, dong_sheet=str(i), no="1", vendor=v, network=None, account=None, pct=None, cashin_month=0,
                    cashin_day=0, cach_tinh=NHAN_THUONG) for i, v in enumerate(sorted({k[0] for k in pe})))
        )
        try:
            kq = chia_nen_tang(pe, {k: o[k] for k in pe}, {k: p[k] for k in pe}, ven, cdt1=cdt)
            rate, kq_chia = kq.rate, kq.chia
            dem["plt_rate"]["vendor_thang"] = len(kq.chia)
        except LoiPhanBo as e:
            loi.extend(_giau_payee(x, {k[0] for k in o}) for x in e.ly_do)
    dem["plt_rate"]["loi"] = loi
    phan_bo = [{"Mã đối tác (ID Payee)": k[0], "yyyymm": k[1], "cdt1": c, "pe": format(o[k], "f"), "pm": format(p[k], "f"),
                "chia_pe": format(kq_chia[k][c][0], "f"), "chia_pm": format(kq_chia[k][c][1], "f")}
               for k in sorted(kq_chia) for c in cdt]
    for k, payee, th, _r in linked:
        r = rate.get((payee, th)) or {}
        co = [c for c, v in r.items() if v > 0]
        if len(co) == 1 and hang[k]["T"] is None:           # 2 CDT1 trở lên ⇒ ⛔ chọn hộ
            hang[k]["T"], nguon[k]["T"] = co[0], "PLT"
    return phan_bo
