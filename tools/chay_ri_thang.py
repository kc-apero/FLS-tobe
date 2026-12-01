# -*- coding: utf-8 -*-
"""CHẠY MỘT LÔ 4 HỌ CSV ⇒ 4 agent ⇒ ITL ADJUST + CCR THÁNG ra TỆP — `WO-395` (ISP v3.2.2 Step 0 · R0 · chủ chạy).

    python tools/chay_ri_thang.py --lo <thư mục 4 CSV> --ky 2026-09 --ra <thư mục ra> [--kho-truoc <thư mục lô trước>] \\
        [--that --mo-hinh sonnet|opus [--tran-usd 1.5]]

Lời chủ 30/11: *"Agents đang có dấu hiệu bị overfit với data quá khứ, tôi muốn chạy data tháng 9 … cho agents chạy và ra
được ITL adjust và CCR. Tôi sẽ tự check với output của kế toán"* + quyết định 30/11 (`AP32_luong_co_ban.md` §0):
   · 4 họ = bank txns · FPS (= P100 = `PM_Unpivot`) · PLT · H1000; chủ TỰ chuẩn bị 4 tệp.
   · NHẬN HỌ bằng VÂN TAY TIÊU ĐỀ (⛔ tên tệp) — tệp ⛔ nhận ⇒ ĐỎ nêu TÊN LUẬT (`R-NHAN-HO-0n`).
   · THIẾU họ/kỳ ⇒ BÁO + MƯỢN bản gần nhất trước đó từ `--kho-truoc` (in kỳ/tệp/vân tay); cột cờ `MƯỢN`; ⛔ có bản ⇒ ĐỎ.
   · bỏ cột `Email Address` + `Email cấp quản lý/ liên quan PI` TRƯỚC khi đọc giá trị (0 byte).
   · vòng TEST: 2 mô hình `anthropic/claude-sonnet-5.5` · `anthropic/claude-opus-5.5` qua OpenRouter, trần 1,50 USD / lô.

⭐ LUỒNG: lô ⇒ nhận họ + chọn dòng kỳ + mượn (`tools/ri_thang.lap_lo`) ⇒ kho TẠM riêng của lượt ⇒ `dau_vao` ĐỌC LẠI từ kho
   ⇒ engine tất định (`chay_thang_voi.engine_thang` — CHÍNH hàm của `WO-375`, chỉ nhận `dau_vao`) ⇒ chuỗi A1→A4
   (`fls.agent.chuoi`; bộ skill THÁNG `fls/agent/skill_ri_thang/` cho A1 · A3 · A4; A2 bộ mặc định) ⇒ ba tệp NGOÀI repo (700/600):
   · `ITL_ADJUST_<kỳ>.csv` — MỘT dòng mỗi giao dịch bank của kỳ × 46 cột A–R + S…AT (khuôn `ITL Ledge`, ĐO) + cột cờ `MƯỢN`
     + `ITL_ADJUST_<kỳ>_NGUON.csv` (cùng lưới; mỗi ô = `RI` chép tệp · `ENGINE` · `AGENT` · `TRONG`).
   · `CCR_<kỳ>.csv` — vế Accounting theo (tài khoản · tiền tệ) × NGÀY (một cột mỗi ngày của tháng); `EBT` · `EBA` · `DIF` =
     `chưa đo được` (⛔ 0; ⛔ tệp thứ 5 — quyết chủ #9) + cột cờ `MƯỢN`.
   · `BAO_CAO_<kỳ>.md` — MỘT trang: đếm theo họ · mục mượn · thời gian / ngày dữ liệu (chủ ≤ 5 phút/ngày) · token · USD nhãn THẬT/ƯỚC.
⭐ Ô ⛔ điền được ⇒ TRỐNG + đánh dấu (`TRONG` ở tệp NGUON) — ⛔ bịa. MID = phần NGƯỜI ⇒ luôn TRỐNG.
⭐ AGENT điền ô ở ĐÚNG MỘT chỗ: A2.04 (ghép theo nội dung) chọn một PM line cho giao dịch mà engine ⛔ ra HD/CDT1 — qua cổng luật
   cứng (`cong_luat_ghep`) ⇒ HD/CDT1 của PM line ấy. Ca phải-để-người (D·E·F · L3) bị MÃ chặn TRƯỚC mô hình (`chan_phai_nguoi`).
   Recall A2.04 thấp (0,0–0,033) là CHẤP NHẬN của chủ (#11) — ⛔ coi là lỗi lượt này.

⭐⭐ CÁCH LY chống overfit (AC23) — ĐO, ⛔ hứa: `CanhDoc` (`sys.addaudithook`) ghi MỌI sự kiện `open` + `socket.connect` trong lượt;
   tệp đọc phải ⊆ CHO PHÉP = thư mục lô · thư mục lô trước · thư mục ra · mã `fls/` `tools/` · bộ skill · thư viện Python · tệp
   hệ thống. ⛔ `docs/` (gồm `voi_so_luong.json` · `hd2_cong.json`) · ⛔ `tests/` (gồm `tests/fixture/**`) · ⛔ `$FLS_BO_THANG` ·
   ⛔ `$FLS_HELDOUT_NOI_DUNG`. Tệp/URL ngoài danh sách ⇒ lượt ĐỎ có tên. Mạng: tên máy tra DNS (`socket.getaddrinfo`) chỉ máy kho (`--kho pg`) + `openrouter.ai` khi `--that` (⛔ IP — IP của openrouter.ai đổi).
⛔ Khoá OpenRouter ⛔ argv/log: chỉ đọc từ biến môi trường `OPENROUTER_API_KEY` bởi `fls.agent.mo_hinh`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import time
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

import ri_thang as rt  # noqa: E402

SKILL_THANG = GOC / "fls" / "agent" / "skill_ri_thang"
SKILL_MAC_DINH = GOC / "fls" / "agent" / "skill"
GOC_SKILL = {"A1_RI": SKILL_THANG, "A3_SI_ITL": SKILL_THANG, "A4_AUDITOR": SKILL_THANG}
SO_UNG_VIEN = 6
TOI_DA_CA = 400
#: Vòng TEST chủ 30/11 #6: ĐÚNG hai mô hình (slug OpenRouter, ghim ở `fls/agent/openrouter_mo_hinh.json`).
SLUG_MO_HINH = {"sonnet": "anthropic/claude-sonnet-5.5", "opus": "anthropic/claude-opus-5.5"}
#: Nhãn A…F của `CCR_<kỳ>.csv` (khuôn `A-CCR ▸ 2. CCR` hàng 3; ⛔ E = số TK ngân hàng). Khai Ở ĐÂY, ⛔ `ri_thang.py` (xem ghi chú ở đó).
KHUON_CCR_NHAN = ("Entity", "Bank", "Currency", "Mã TK sổ", "Account type", "Dòng")
TRAN_USD_LO = 1.5                 # chủ 30/11 #3: trần MỖI LÔ
MONG_GIAY_MOT_NGAY = 300          # chủ 30/11 #7: xử lý một ngày dữ liệu ≤ 5 phút


# ───────────────────────────── CANH ĐỌC (AC-3) ─────────────────────────────
class CanhDoc:
    """Ghi mọi `open` (đường) + `socket.connect` (địa chỉ) trong lượt — qua `sys.addaudithook` (⛔ gỡ được ⇒ một hook
    chung, bật/tắt bằng `dang_bat`). Chỉ ĐƯỜNG + địa chỉ — ⛔ nội dung."""
    _hook_da_gan = False
    _dang: "CanhDoc | None" = None

    def __init__(self) -> None:
        self.tep: Counter = Counter()
        self.mang: Counter = Counter()        # TÊN MÁY tra DNS (`socket.getaddrinfo`) — căn cứ cho "mạng vi phạm"
        self.ip: Counter = Counter()          # địa chỉ IP đã `connect` (chỉ ĐẾM, ⛔ phán: IP ≠ tên máy, openrouter.ai ⇒ IP lạ)

    @classmethod
    def _hook(cls, ev: str, args: tuple) -> None:
        c = cls._dang
        if c is None:
            return
        if ev == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
            p = os.fsdecode(args[0])
            c.tep[os.path.abspath(p)] += 1
        elif ev == "socket.getaddrinfo" and args:
            h = args[0].decode(errors="replace") if isinstance(args[0], bytes) else args[0]
            if isinstance(h, str) and h:
                c.mang[h] += 1
        elif ev == "socket.connect" and len(args) >= 2:
            a = args[1]
            c.ip[a[0] if isinstance(a, tuple) else str(a)] += 1

    def __enter__(self) -> "CanhDoc":
        if not CanhDoc._hook_da_gan:
            sys.addaudithook(CanhDoc._hook)
            CanhDoc._hook_da_gan = True
        CanhDoc._dang = self
        return self

    def __exit__(self, *a: Any) -> None:
        CanhDoc._dang = None


def cho_phep(tep_vao: list[Path], thu_muc: list[Path]) -> Callable[[str], str | None]:
    """→ hàm `đường ⇒ None (cho phép) | lý do (VI PHẠM)`. Cấm đứng TRƯỚC cho phép (⛔ `tools/` che `docs/`)."""
    vao = {str(p.resolve()) for p in tep_vao}
    cam = [GOC / "docs", GOC / "tests", GOC / "hien_vat", GOC / "sao_luu"]
    for b in ("FLS_BO_THANG", "FLS_HELDOUT_NOI_DUNG"):
        if os.environ.get(b):
            cam.append(Path(os.environ[b]))
    cho = [GOC / "fls", GOC / "tools", Path(sys.prefix), Path(sys.base_prefix), Path(sys.exec_prefix)]
    cho += [Path(p) for p in sys.path if p and Path(p).is_absolute() and "site-packages" in p]
    cho += [Path(x) for x in ("/dev", "/proc", "/sys", "/etc", "/usr/lib", "/usr/local/lib", "/usr/share", "/lib",
                              "/lib64", "/tmp/pymp", "/root/.ccr", Path.home() / ".netrc")]    # `requests` đọc ~/.netrc nếu có
    for b in ("REQUESTS_CA_BUNDLE", "SSL_CERT_FILE", "CURL_CA_BUNDLE"):
        if os.environ.get(b):
            cho.append(Path(os.environ[b]))
    cho += thu_muc

    def duoi(p: Path, g: Path) -> bool:
        try:
            p.relative_to(g)
            return True
        except ValueError:
            return False

    def xet(duong: str) -> str | None:
        if duong in vao:
            return None
        p = Path(duong)
        for g in cam:
            if duoi(p, g.resolve()) or duoi(p, g):
                return f"CẤM ({g.name if g.is_relative_to(GOC) else '$' + next((b for b in ('FLS_BO_THANG', 'FLS_HELDOUT_NOI_DUNG') if os.environ.get(b) and Path(os.environ[b]) == g), g.name)})"
        if p.name == "pyvenv.cfg" or p.suffix in (".py", ".pyc", ".so", ".pth") and any(duoi(p, g) for g in cho):
            return None
        if any(duoi(p, g) or duoi(p, g.resolve()) for g in cho):
            return None
        return "ngoài danh sách cho phép"
    return xet


def phan_loai_doc(canh: CanhDoc, xet: Callable[[str], str | None], may_cho: set[str]) -> dict[str, Any]:
    vi = {p: xet(p) for p in canh.tep}
    vi = {p: l for p, l in vi.items() if l}
    nhom = Counter()
    for p in canh.tep:
        q = Path(p)
        if q.is_relative_to(GOC):
            nhom["repo:" + "/".join(q.relative_to(GOC).parts[:2])] += 1
        else:
            nhom["ngoài repo"] += 1
    mang_vi = sorted(h for h in canh.mang if h not in may_cho)
    return {"so_tep": len(canh.tep), "vi_pham": vi, "theo_nhom": dict(sorted(nhom.items())),
            "mang": dict(canh.mang), "mang_vi_pham": mang_vi, "so_ket_noi_ip": sum(canh.ip.values()),
            "doc_du_lieu": sorted(p for p in canh.tep if not p.endswith((".py", ".pyc", ".so"))
                                  and Path(p).is_relative_to(GOC))}


# ───────────────────────────── CA ghép nội dung (A2.04) từ dữ liệu THÁNG ─────────────────────────────
def dung_ca(dv: dict, du_doan: dict[int, dict], toi_da: int = TOI_DA_CA) -> tuple[dict, dict[str, Any]]:
    """Giao dịch bank engine ⛔ ra HD hoặc CDT1 mà có ≥ 1 PM line cùng tiền tệ, |lệch| ≤ dung sai ⇒ MỘT ca. `hinh` =
    hình `pm_join` của dòng (⛔ có nhóm ⇒ `L3`). Ca GHÉP ĐƯỢC vượt `toi_da` ⇒ ⛔ gửi (đếm `vuot_tran`)."""
    from chay_thang_voi import _d
    theo_cur: dict[str, list] = defaultdict(list)
    for p in dv["pm"]:
        t = _d((p["tien"] or "").replace(",", "")) if p["tien"] else None
        if p["line"] and p["cur"] and t is not None:
            theo_cur[p["cur"]].append((t, p))
    ca: dict[str, dict] = {}
    dem = Counter()
    for x in dv["ri"]:
        d = du_doan.get(x["dong"])
        if d is None or all(d["final"].get(k) is not None for k in ("hd", "cdt1")):
            continue
        a, b = _d(x["no"]), _d(x["co"])
        if a is None or b is None or not x["cur"]:
            continue
        tien = a + b
        ds = Decimal(1000) if x["cur"] == "VND" else Decimal(0)
        uv = [(t, p) for t, p in theo_cur.get(x["cur"], []) if abs(t - tien) <= ds]
        if not uv:
            dem["khong_ung_vien"] += 1
            continue
        nb = dt.date.fromisoformat(x["ngay"])

        def xa(q: tuple) -> tuple:
            try:
                return (abs((dt.date.fromisoformat(q[1]["ngay"]) - nb).days), q[1]["line"])
            except ValueError:
                return (10 ** 6, q[1]["line"])
        uv = sorted(uv, key=xa)[:SO_UNG_VIEN]
        hinh = d["hinh"] if d["hinh"] in ("A", "B", "C", "D", "E", "F") else "L3"
        if hinh in ("A", "B", "C"):
            if dem["gui"] >= toi_da:
                dem["vuot_tran"] += 1
                continue
            dem["gui"] += 1
        else:
            dem["chan"] += 1
        ca[f"d{x['dong']}"] = {"tien": float(tien), "cur": x["cur"], "ngay": x["ngay"], "tk": x["tk"],
                               "noi_dung": x.get("noi_dung"), "hinh": hinh,
                               "ung_vien": [{"pm": p["line"], "tien": float(t), "cur": p["cur"], "ngay": p["ngay"]}
                                            for t, p in uv]}
    return {"ca": ca}, dict(dem)




# ───────────────────────────── CCR theo ngày ─────────────────────────────
def tinh_ccr(dv: dict) -> dict[str, Any]:
    """Vế ACCOUNTING của CCR từ giao dịch bank của kỳ: **(pháp nhân LE, tài khoản, tiền tệ)** × ngày ⇒ Σ PS Nợ · Σ PS Có · ròng
    (R0-R1-04: AP32 §2 — ma trận THỰC THỂ × … × ngày; ⛔ gộp hai pháp nhân cùng TK vào một dòng). `LE` rỗng ⇒ nhóm `""`.
    `muon` = ngày mà ô dựng trên dòng bank MƯỢN."""
    from chay_thang_voi import _d
    dau, cuoi = rt.kiem_thang(dv["thang"])
    ngay = [(dau + dt.timedelta(days=i)).isoformat() for i in range((cuoi - dau).days + 1)]
    chi = {n: i for i, n in enumerate(ngay)}
    o: dict[tuple, dict[str, list]] = {}
    so_gd, muon = Counter(), defaultdict(set)
    for x in dv["ri"]:
        a, b = _d(x["no"]), _d(x["co"])
        if a is None or b is None or x["ngay"] not in chi:
            continue
        k = (x.get("le") or "", x["tk"] or "", x["cur"] or "")
        m = o.setdefault(k, {"no": [Decimal(0)] * len(ngay), "co": [Decimal(0)] * len(ngay)})
        j = chi[x["ngay"]]
        m["no"][j] += a
        m["co"][j] += b
        so_gd[x["ngay"]] += 1
        if x.get("muon"):
            muon[k].add(x["ngay"])
    tk = sorted(o)
    return {"ngay": ngay, "tk": tk, "o": o,
            "muon": {k: sorted(muon[k]) for k in tk},
            "ccr": {"tong": {"so_ngay": len(ngay), "so_ngay_co_gd": len(so_gd), "so_gd": sum(so_gd.values()),
                             "so_tai_khoan": len(tk), "o_accounting": len(tk) * 3 * len(ngay),
                             "o_trong": len(tk) * 3 * len(ngay)},
                    "theo_ngay": {n: {"so_gd": so_gd.get(n, 0)} for n in ngay}}}


# ───────────────────────────── công cụ + số máy ─────────────────────────────
# ───────────────────────────── công cụ + số máy ─────────────────────────────
def cong_cu_va_may(kho: rt.KhoTam, dv_fn: Callable[[], dict], cho_rong: set[str], so_dong_tep: dict[str, int],
                   ca: dict) -> tuple[dict[str, Callable[[], dict]], dict[str, Any]]:
    """Công cụ agent gọi (dựng `dau_vao` từ KHO lần 1) + số MÁY cho cửa A4 (dựng LẦN 2, độc lập)."""
    from chay_agent_voi import o_ca
    from chay_thang_voi import engine_thang
    from fls.agent.o import gia_tri, mo_rong
    from fls.agent.skill import nap_bo

    def so_may() -> dict:
        dv = dv_fn()
        e = engine_thang(dv)
        return {"voi": e["voi"], "nguon": dv["nguon"], "ccr": tinh_ccr(dv)["ccr"]}

    dem: dict[str, Any] = {}

    def du() -> dict:
        if "d" not in dem:
            dem["d"] = so_may()
        return dem["d"]

    def theo_mau(ag: str, sk: str) -> Callable[[], dict]:
        def f() -> dict:
            s = [x for x in nap_bo(ag, GOC_SKILL.get(ag, SKILL_MAC_DINH)) if x.ma == sk][0]
            d = du()
            return {m: gia_tri(m, d) for mau in s.mau_o for m in mo_rong(mau, d)}
        return f

    cc: dict[str, Callable[[], dict]] = {}
    for i, ho in enumerate(rt.HO, 1):
        cc[f"nguon_{ho}"] = theo_mau("A1_RI", f"0{i}_nguon_{ho}")
    for ten, ag, sk in (("dong_chuan", "A2_PR_MAP", "01_dong_chuan"), ("ghep_ref", "A2_PR_MAP", "02_ghep_ref"),
                        ("hang_cho", "A2_PR_MAP", "03_hang_cho_nguoi"), ("final_7_khoi", "A3_SI_ITL", "01_final_7_khoi"),
                        ("vung_sua", "A3_SI_ITL", "02_vung_sua"), ("ccr_ngay", "A3_SI_ITL", "03_ccr_ngay"),
                        ("cong_hd1", "A4_AUDITOR", "02_cong_hd1")):
        cc[ten] = theo_mau(ag, sk)
    cc["ung_vien_ghep"] = lambda: o_ca(ca)
    return cc, so_may()


# ───────────────────────────── ĐẦU RA ─────────────────────────────
def chon_agent(kc: Any) -> tuple[dict[str, str], dict[str, Any]]:
    """Lựa chọn A2.04 ĐÃ QUA cổng luật cứng ⇒ `{ca: PM line}` (⛔ `DE_NGUOI`)."""
    a2 = [a for a in kc.agents if a.dn.ma == "A2_PR_MAP"]
    ks = [k for k in (a2[0].skills if a2 else []) if k.skill.loai == "bong"]
    if not ks or ks[0].ra is None or not ks[0].dat_cong:
        return {}, {"chay": bool(ks and ks[0].ra is not None), "dat_cong": bool(ks and ks[0].dat_cong),
                    "ly_do": (ks[0].ly_do or ks[0].loi) if ks else "A2.04 ⛔ chạy (chuỗi dừng trước)"}
    k = ks[0]
    chon = {m.split(":")[1].split(".")[0]: v for m, v in k.ra.items() if m.endswith(".chon")}
    return ({c: v for c, v in chon.items() if v != "DE_NGUOI"},
            {"chay": True, "dat_cong": True, "ly_do": k.ly_do, "so_ca": len(chon),
             "de_nguoi": sum(1 for v in chon.values() if v == "DE_NGUOI"), "bi_chan": dict(Counter(k.bi_chan.values())),
             "mo_hinh_tra_ca_bi_chan_bo": len(k.bo_dau_ra_mo_hinh)})




def pm_muon_theo_dong(dv: dict) -> dict[int, bool]:
    """Dòng bank ⇒ True khi ≥ 1 PM line NỐI ĐƯỢC (`pm_join`, CÙNG phép của `engine_thang`) là dòng MƯỢN. Không có PM mượn ⇒ {}."""
    if not any(p.get("muon") for p in dv["pm"]):
        return {}
    from chay_thang_voi import _d
    from fls.adapters.pm_join import DongBank, DongPM, canon_ref, moi_noi, xep_ca_lat
    bank = []
    for x in dv["ri"]:
        a, b = _d(x["no"]), _d(x["co"])
        if a is not None and b is not None:
            bank.append(DongBank(x["dong"], canon_ref(x["so_ct"] or ""), a + b, x["cur"] or ""))
    pm = [DongPM(p["dong"], p["slip"] or "", p["line"] or "", _d(p["tien"]), p["cur"] or "", p["status"] or "",
                 canon_ref(p["ref_tho"] or ""), p["hd"] or None, p["cdt1"] or None) for p in dv["pm"]]
    nhom, _ = xep_ca_lat(bank, pm)
    ra: dict[int, bool] = {}
    muon_line = {p["line"] for p in dv["pm"] if p.get("muon") and p["line"]}
    for n in nhom:
        if n.ghep_duoc:
            for dong_b, line, _t in moi_noi(n):
                if line in muon_line:
                    ra[dong_b] = True
    return ra


def dung_itl(dv: dict, du_doan: dict[int, dict], chon: dict[str, str], ca: dict) -> tuple[list[str], list, list, dict]:
    """→ (tiêu đề = 46 cột khuôn + cột cờ, hàng giá trị, hàng nguồn, đếm nguồn theo khối)."""
    from chay_thang_voi import KHOI
    td0 = [t for _, t in rt.KHUON_ITL_DO]
    vt = {t: i for i, t in enumerate(td0)}
    td = td0 + [rt.COT_CO_MUON]
    pm_line = {p["line"]: p for p in dv["pm"] if p["line"]}
    pm_muon = pm_muon_theo_dong(dv)
    dem = {k: Counter() for k in KHOI}
    gia, ngu = [], []
    for x in sorted(dv["ri"], key=lambda r: r["dong"]):
        g = [""] * len(td)
        n = ["TRONG"] * len(td)
        muon: set[str] = {"bank"} if x.get("muon") else set()
        for t, v in rt.BANK_SANG_ITL(x).items():
            if t in vt:
                g[vt[t]], n[vt[t]] = v, "RI"
        d = du_doan.get(x["dong"]) or {"final": {}}
        line = chon.get(f"d{x['dong']}")
        for k in KHOI:
            cls = x["cls"].get(k)
            if cls is not None:
                g[vt[rt.cot_khoi(k, "Classifying")]], n[vt[rt.cot_khoi(k, "Classifying")]] = cls, "RI"
            v, src = d["final"].get(k), "ENGINE"
            if v is not None and k in ("hd", "cdt1") and pm_muon.get(x["dong"]):
                muon.add("p100")
            if v is None and k in ("hd", "cdt1") and line and line in pm_line and pm_line[line].get(k):
                uv = [u["pm"] for u in ca["ca"].get(f"d{x['dong']}", {}).get("ung_vien", [])]
                if line in uv:
                    v, src = pm_line[line][k], "AGENT"
                    if pm_line[line].get("muon"):
                        muon.add("p100")
            c = vt[rt.cot_khoi(k, "Final")]
            if v is not None:
                g[c], n[c] = v, src
                dem[k][src] += 1
            else:
                dem[k]["TRONG"] += 1
        if muon:
            g[-1], n[-1] = "MUON:" + "+".join(sorted(muon)), "RI"
        gia.append(g)
        ngu.append(n)
    return td, gia, ngu, {k: dict(v) for k, v in dem.items()}


def dung_ccr(c: dict) -> tuple[list[str], list[list[Any]], Counter]:
    """CCR tháng: nhãn + MỘT cột mỗi ngày + cột cờ. EBT · EBA · DIF = `chưa đo được` MỌI ô ngày (⛔ 0, ⛔ trống)."""
    ngay = [dt.date.fromisoformat(n) for n in c["ngay"]]
    td = list(KHUON_CCR_NHAN) + [rt.nhan_ngay_ccr(d) for d in ngay] + [rt.COT_CO_MUON]
    hang, dem = [], Counter()
    for le, tk, cur in c["tk"]:
        m = c["o"][(le, tk, cur)]
        no, co = m["no"], m["co"]
        cờ = ("MUON:bank:" + ";".join(rt.nhan_ngay_ccr(dt.date.fromisoformat(n)) for n in c["muon"][(le, tk, cur)])
              if c["muon"].get((le, tk, cur)) else "")
        for ten, ds in zip(rt.CCR_DONG_ACCOUNTING, (no, co, [a - b for a, b in zip(no, co)])):
            hang.append(rt.nhan_ccr(tk, cur, ten, le) + [rt.chu_tien(v) for v in ds] + [cờ])
            dem["ENGINE"] += len(ds)
        for ten in rt.CCR_DONG_TRONG:
            hang.append(rt.nhan_ccr(tk, cur, ten, le) + [rt.CCR_CHUA_DO] * len(ngay) + [""])
            dem["CHUA_DO"] += len(ngay)
    return td, hang, dem


def sinh_bao_cao(b: dict) -> str:
    """MỘT trang. CHỈ số đếm + tên tệp + vân tay (⛔ giá trị ô)."""
    ky = b["ky"]
    h = [f"# BÁO CÁO lô kỳ {ky} — `WO-395` · {b['luc']} · mô hình **{b['che_do']}**", "",
         f"**KẾT: {'ĐẠT' if not b['do'] else 'ĐỎ'}**", ""]
    if b["do"]:
        h += ["**Lý do ĐỎ** (mỗi dòng: luật · họ · số):", ""] + [f"- {x}" for x in b["do"][:20]] + [""]
    h += ["## 1 · Bốn họ vào (đếm dòng DỮ LIỆU; ⛔ giá trị)", "",
          "| họ | tệp · luật vân tay | dòng tệp | thuộc kỳ | MƯỢN | dùng | cột email đã bỏ |", "|---|---|---|---|---|---|---|"]
    r = b.get("lo")
    for ho in rt.HO:
        ts = [t for t in (r.tep if r else []) if t["ho"] == ho]
        dong = r.dong.get(ho, []) if r else []
        muon = sum(1 for d in dong if d.muon)
        h.append(f"| `{ho}` {rt.TEN_HO[ho]} | " + (" · ".join(f"`{t['ten']}` ({t['luat']}, vân tay `{t['van_tay_td']}`)" for t in ts)
                                                  or "— ⛔ có tệp") +
                 f" | {sum(t['so_dong_tho'] for t in ts)} | {len(dong) - muon} | {muon} | {len(dong)} | "
                 f"{', '.join(sorted(set((r.bo_cam.get(ho, []) if r else [])))) or '—'} |")
    h += ["", f"**Phạm vi vòng này (cố định):** ① H1000 · PLT được nhận · đếm · mượn nhưng **0 ô** ITL/CCR dựng trên chúng (engine tháng chỉ dùng "
          f"bank + FPS) — cột `dùng` ở trên là số dòng ĐỌC, ⛔ số dòng đã vào ô nào; ② ITL xuất **A–AT = 46** trong **64** cột có tên của "
          f"`ITL Ledge`; **AU–BL (18 cột: ALLOCATE 3 · AUDIT 15) ⛔ sinh** — ô trống ở đó là CHƯA LÀM, ⛔ lỗi.", "",
          "## 2 · MƯỢN bản trước", ""]
    if r and r.muon:
        for m in r.muon:
            if m["kieu"] == "thang":
                h.append(f"- MƯỢN `{m['ho']}` kỳ **{m['ky_muon']}** (cần {m['ky_can']}) ← `{m['tep']}` · vân tay tiêu đề "
                         f"`{m['van_tay_td']}` · {m['so_dong']} dòng")
            elif m["kieu"] == "ngay":
                h.append(f"- MƯỢN `{m['ho']}` ngày **{m['ngay']}** ← `{m['tep']}` · vân tay tiêu đề `{m['van_tay_td']}` · {m['so_dong']} dòng")
            else:
                h.append(f"- MƯỢN `{m['ho']}` sổ mở {m['ngay']} ← `{m['tep']}` · vân tay tiêu đề `{m['van_tay_td']}` · {m['so_dong']} dòng")
        h.append("")
        h.append(f"Ô dựng trên dữ liệu mượn mang cờ `{rt.COT_CO_MUON}` (ITL: {b.get('itl_muon', 0)} dòng · CCR: {b.get('ccr_muon', 0)} dòng). "
                 "H1000/PLT chưa vào ô nào ở vòng này ⇒ mượn chỉ ghi ở đây.")
    else:
        h.append("Không mượn gì (đủ 4 họ, đủ kỳ).")
    if r and r.canh_bao:
        h += ["", f"Cảnh báo ({len(r.canh_bao)}):"] + [f"- {w}" for w in r.canh_bao]
    if "agents" in b:
        h += ["", "## 3 · Chuỗi agent", "", f"Chuỗi: **{b['chuoi']}** · " + " · ".join(
            f"`{a['ma']}` cổng A4 {a['dat_a4']} · khớp {a['khop']}/{a['mau_so']}" for a in b["agents"]),
              f"A2.04 ghép theo NỘI DUNG (recall thấp = chấp nhận chủ #11): ca dựng {b['ca_dem']} · "
              f"{json.dumps(b['a204'], ensure_ascii=False, sort_keys=True)}", "",
              "## 4 · Đầu ra", "",
              f"- `ITL_ADJUST_{ky}.csv`: {b['itl_dong']} dòng × {b['itl_cot']} cột (46 khuôn + cờ). Nguồn ô Final theo khối "
              f"(ENGINE/AGENT/TRONG): {json.dumps(b['itl_khoi'], ensure_ascii=False, sort_keys=True)}. MID · Manual input = NGƯỜI ⇒ TRONG.",
              f"- `CCR_{ky}.csv`: {b['ccr_dong']} dòng × {b['ccr_cot']} cột ({len(KHUON_CCR_NHAN)} nhãn + {b['ccr_ngay']} ngày + cờ). "
              f"EBT · EBA · DIF = `{rt.CCR_CHUA_DO}` — {rt.CCR_LY_DO_TRONG}.", "",
              "## 5 · Thời gian · chi phí", "",
              f"- Thời gian: **{b['giay']:.1f} s** cho **{b['so_ngay_du_lieu']}** ngày CÓ dòng bank ⇒ **{b['giay_mot_ngay']:.1f} s/ngày** "
              f"(**trung bình** cả lô ÷ số ngày có dòng bank — ⛔ phải thời gian một ngày; mong ≤ {MONG_GIAY_MOT_NGAY} s = 5 phút/ngày: "
              f"**{'ĐẠT' if b['giay_mot_ngay'] <= MONG_GIAY_MOT_NGAY else 'KHÔNG ĐẠT'}**).",
              f"- Token vào/ra: {b['chi_phi']['token_vao']}/{b['chi_phi']['token_ra']} · {b['chi_phi']['so_goi']} lời gọi · "
              f"USD: {b['usd_nhan']} · trần {TRAN_USD_LO if b['che_do'] == 'THẬT' else '—'} USD/lô.", "",
              "## 6 · Cách ly (AC23)", "",
              f"Tệp mở: **{b['canh']['so_tep']}** · VI PHẠM: **{len(b['canh']['vi_pham'])}** · mạng: "
              f"tên máy tra DNS {json.dumps(b['canh']['mang'], ensure_ascii=False)} · mạng VI PHẠM: {b['canh']['mang_vi_pham']} · "
              f"tệp DỮ LIỆU trong repo đã mở: {len(b['canh']['doc_du_lieu'])}"]
        if b["canh"]["vi_pham"]:
            h += [f"- `{p}` — {l}" for p, l in list(b["canh"]["vi_pham"].items())[:10]]
        h += ["", "## 7 · Vân tay đầu ra", ""] + [f"- `{k}`: `{v}`" for k, v in b["van_tay_ra"].items()]
    return "\n".join(h) + "\n"


# ───────────────────────────── LƯỢT ─────────────────────────────
def dung_ncc_that(mo_hinh: str, tran_usd: float, nk: list, moi_truong: dict | None = None,
                  goc_api: str | None = None) -> dict[str, Any]:
    """Nhà cung cấp THẬT (OpenRouter, ZDR) cho ĐÚNG mô hình chủ chọn — CÙNG đường `fleet_eval_voi.dung_ncc_ma_tran`
    (`thay_cho` = mã nội bộ của A2 ⇒ ô trả lời bằng slug). Mọi chốt `mo_hinh.kiem_chot_that` chạy TRƯỚC khi gửi 1 byte."""
    import fleet_eval_voi as fev
    from fls.agent import chuoi as ch
    from fls.agent import mo_hinh as mh
    # `moi_truong`/`goc_api` CHỈ cho bài thử (máy chủ GIẢ 127.0.0.1); chủ chạy THẬT ⇒ cả hai vắng ⇒ `os.environ` + openrouter.ai
    dung = fev.dung_ncc_ma_tran(tran_usd, moi_truong=moi_truong, goc_api=goc_api or mh.GOC_API_OPENROUTER)
    slug = SLUG_MO_HINH[mo_hinh]
    return {dn.ma: dung(slug, nk) for dn in ch.AGENT if ch.can_mo_hinh(dn.ma)}


def chay(a: argparse.Namespace) -> tuple[int, dict]:
    t0 = time.monotonic()
    ra = rt.thu_muc_ngoai_repo(a.ra)
    lo_dir = rt.thu_muc_ngoai_repo(a.lo, tao=False)
    kt_dir = rt.thu_muc_ngoai_repo(a.kho_truoc, tao=False) if a.kho_truoc else None
    tam = Path(tempfile.mkdtemp(prefix=".kho_tam_", dir=ra))
    os.chmod(tam, 0o700)
    xet = cho_phep([], [ra, lo_dir] + ([kt_dir] if kt_dir else []))
    may_cho = {"127.0.0.1", "::1", "localhost"} | ({"openrouter.ai"} if a.that else set())
    if a.kho == "pg" and a.dsn:
        from urllib.parse import urlparse
        may_cho.add(urlparse(a.dsn).hostname or "localhost")
    b: dict[str, Any] = {"ky": a.ky, "che_do": "THẬT" if a.that else "GIẢ", "kho": a.kho, "do": [],
                         "luc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "lo": None}
    kho = None
    with CanhDoc() as canh:
        try:
            lo_docs, cb1 = rt.doc_thu_muc(lo_dir)
            truoc_docs, cb2 = rt.doc_thu_muc(kt_dir, True) if kt_dir else ([], [])
            nhan_duoc = [t for t in truoc_docs if t.ho]
            r = rt.lap_lo(lo_docs, nhan_duoc, a.ky, kt_dir is not None, tuple(getattr(a, "cho_thieu", ()) or ()))
            r.canh_bao = cb1 + cb2 + r.canh_bao
            if len(truoc_docs) - len(nhan_duoc):
                r.canh_bao.append(f"`--kho-truoc`: {len(truoc_docs) - len(nhan_duoc)} tệp ⛔ nhận họ — bỏ qua")
            b["lo"] = r
            if r.loi:
                b["do"] += r.loi
                b["canh"] = phan_loai_doc(canh, xet, may_cho)
                return 1, b
            kho = rt.KhoTam(a.kho, thu_muc=tam, dsn=a.dsn, ky=a.ky)
            so_dong_chon = {}
            for ho in rt.HO:
                kho.nap(ho, r.dong[ho])
                so_dong_chon[ho] = len(r.dong[ho])

            def dv_fn() -> dict:
                return rt.dung_dau_vao(kho, a.ky, so_dong_chon, frozenset(getattr(a, "cho_thieu", ()) or ()))

            import chay_agent_voi as cav
            from chay_thang_voi import engine_thang
            from fls.agent import chuoi as ch
            from fls.agent import doi_chieu as dc
            from fls.agent import mo_hinh as mh
            dv = dv_fn()
            e = engine_thang(dv)
            ca, ca_dem = dung_ca(dv, e["du_doan"], a.toi_da_ca)
            cc, may = cong_cu_va_may(kho, dv_fn, set(), so_dong_chon, ca)
            nk: list = []
            try:
                ncc = dung_ncc_that(a.mo_hinh, a.tran_usd, nk) if a.that else cav.ncc_cho("gia", False)
            except (mh.CamGoiThat, mh.ChuaDung) as ex:
                b["do"].append(f"{type(ex).__name__}: {ex}")
                b["canh"] = phan_loai_doc(canh, xet, may_cho)
                return 2, b
            try:
                kc = ch.chay_chuoi(ncc, cc, may, dap_an={"noi": {}}, goc_skill=GOC_SKILL)
            finally:
                if a.that:
                    nk_tep = cav.ghi_nhat_ky(ncc, f"ri_thang_{a.ky}", tm=ra)
                    if nk_tep:
                        os.chmod(nk_tep, 0o600)                 # R0-R1-12: nhật ký cùng quyền với ITL/CCR/BAO_CAO
            b["chuoi"] = "ĐẠT" if kc.dat else ("DỪNG: " + (kc.dung_o or "?"))[:300]
            if not kc.dat:
                b["do"].append(b["chuoi"])
            b["agents"] = [{"ma": x.dn.ma, "checksum": x.checksum, "dat_a4": x.dat_a4,
                            "khop": dc.tom_tat(x.o)[dc.KHOP], "mau_so": dc.tom_tat(x.o)["mau_so"]} for x in kc.agents]
            chon, b["a204"] = chon_agent(kc)
            b["ca_dem"] = ca_dem
            td, gia, ngu, b["itl_khoi"] = dung_itl(dv, e["du_doan"], chon, ca)
            b["itl_dong"], b["itl_cot"] = len(gia), len(td)
            b["itl_muon"] = sum(1 for h in gia if h[-1])
            c = tinh_ccr(dv)
            tdc, hc, b["ccr_nguon"] = dung_ccr(c)
            b["ccr_dong"], b["ccr_cot"], b["ccr_ngay"] = len(hc), len(tdc), len(c["ngay"])
            b["ccr_muon"] = sum(1 for h in hc if h[-1])
            m = a.ky
            rt.ghi_csv(ra / f"ITL_ADJUST_{m}.csv", td, gia)
            rt.ghi_csv(ra / f"ITL_ADJUST_{m}_NGUON.csv", td, ngu)
            rt.ghi_csv(ra / f"CCR_{m}.csv", tdc, hc)
            b["van_tay_ra"] = {f"ITL_ADJUST_{m}.csv": rt.van_tay([td, gia]), f"ITL_ADJUST_{m}_NGUON.csv": rt.van_tay([td, ngu]),
                               f"CCR_{m}.csv": rt.van_tay([tdc, hc])}
            b["so_ngay_du_lieu"] = len({x["ngay"] for x in dv["ri"]})
            b["chi_phi"] = mh.tong_nhat_ky(nk) if nk else {"so_goi": 0, "token_vao": 0, "token_ra": 0, "chi_phi_usd": 0}
            b["usd_nhan"] = (cav.nhan_usd(b["chi_phi"]) if nk else
                             ("0 USD — THẬT: 0 lời gọi (chuỗi dừng trước lời đầu)" if a.that else "0 USD — GIẢ: 0 lời gọi thật"))
        finally:
            if kho is not None:
                kho.dong()
            shutil.rmtree(tam, ignore_errors=True)
    b["giay"] = time.monotonic() - t0
    b["giay_mot_ngay"] = b["giay"] / max(1, b.get("so_ngay_du_lieu", 0))
    b["canh"] = phan_loai_doc(canh, xet, may_cho)
    if b["canh"]["vi_pham"]:
        b["do"].append(f"CÁCH LY: {len(b['canh']['vi_pham'])} tệp đọc ngoài danh sách cho phép")
    if b["canh"]["mang_vi_pham"]:
        b["do"].append(f"CÁCH LY: mạng ngoài danh sách {b['canh']['mang_vi_pham']}")
    return (0 if not b["do"] else 1), b


def _duong(p: str) -> str:
    return str(Path(p).expanduser().resolve())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="chay_ri_thang.py")
    ap.add_argument("--lo", required=True, help="thư mục chứa các tệp CSV của lô (nhận họ bằng VÂN TAY tiêu đề)")
    ap.add_argument("--ky", required=True, help="kỳ YYYY-MM (vd. 2026-09)")
    ap.add_argument("--ra", required=True, help="thư mục ra, NGOÀI repo (tạo 700)")
    ap.add_argument("--kho-truoc", help="thư mục các lô TRƯỚC (đệ quy) — nguồn MƯỢN khi lô thiếu họ/kỳ")
    ap.add_argument("--kho", choices=("sqlite", "pg"), default="sqlite")
    ap.add_argument("--dsn", default=os.environ.get("FLS_RI_KHO_DSN"), help="DSN PostgreSQL cho `--kho pg` (⛔ kho thật)")
    ap.add_argument("--toi-da-ca", type=int, default=TOI_DA_CA, help="trần ca ghép-được gửi mô hình (A2.04)")
    ap.add_argument("--cho-thieu", default="", help="họ được PHÉP thiếu (quyết chủ D3 · lát 02/12): `h1000`, `plt` hoặc `h1000,plt` — "
                    "thiếu mà ⛔ mượn được ⇒ CẢNH BÁO `W-THIEU-01`, vẫn ra ITL/CCR. MẶC ĐỊNH rỗng = R0 nguyên (thiếu ⇒ `R-MUON-01` ĐỎ). "
                    "Do `tools/chay_lo_goc.py` bật")
    ap.add_argument("--that", action="store_true", help="API THẬT qua OpenRouter — CHỦ chạy; cần `--mo-hinh`")
    ap.add_argument("--mo-hinh", choices=sorted(SLUG_MO_HINH), help="mô hình của lượt THẬT: sonnet | opus")
    ap.add_argument("--tran-usd", type=float, default=TRAN_USD_LO, help=f"trần USD của cả lô (mặc định {TRAN_USD_LO})")
    a = ap.parse_args(argv)
    if a.that and not a.mo_hinh:
        print("⛔ `--that` đòi `--mo-hinh sonnet|opus` (vòng test chỉ 2 mô hình)")
        return 2
    a.cho_thieu = tuple(x.strip() for x in a.cho_thieu.split(",") if x.strip())
    sai = [h for h in a.cho_thieu if h not in rt.HO_CHO_THIEU]
    if sai:
        print(f"⛔ `--cho-thieu` chỉ nhận {','.join(rt.HO_CHO_THIEU)}; ⛔ nhận {sai} (bank · FPS thiếu vẫn ĐỎ)")
        return 2
    a.lo, a.ra = _duong(a.lo), _duong(a.ra)
    a.kho_truoc = _duong(a.kho_truoc) if a.kho_truoc else None
    try:
        rt.kiem_thang(a.ky)
        ma, b = chay(a)
    except rt.LoiRi as e:
        print(f"⛔ {e}")
        return 2
    ra = Path(a.ra)
    if "giay" not in b:
        b["giay"] = 0.0
    if "agents" not in b:
        b.setdefault("chuoi", "⛔ chạy (dừng trước chuỗi)")
        b.setdefault("canh", {"so_tep": 0, "vi_pham": {}, "mang": {}, "mang_vi_pham": [], "doc_du_lieu": []})
    rt.ghi_600(ra / f"BAO_CAO_{a.ky}.md", sinh_bao_cao(b))
    r = b.get("lo")
    if r:
        for t in r.tep:
            print(f"NHẬN {t['ho']} ← {t['ten']} · luật {t['luat']} · hàng tiêu đề {t['dong_td']} · {t['so_dong_tho']} dòng"
                  f"{' · ngày ' + ('D/M' if t['thu_tu_ngay'] == 'DM' else 'M/D') + ' (suy từ ' + str(t['bang_chung_ngay']) + ' ô chắc)' if t['thu_tu_ngay'] else ''}"
                  f"{' · bỏ cột ' + ' + '.join(t['bo_cam']) if t['bo_cam'] else ''}")
        for m in r.muon:
            print(f"MƯỢN {m['ho']} {m.get('ky_muon') or m.get('ngay')} ← {m['tep']} · vân tay tiêu đề {m['van_tay_td']} · {m['so_dong']} dòng")
        for w in r.canh_bao:                                       # R0-R1-17: in ĐỦ, ⛔ cắt
            print(f"CẢNH BÁO: {w}")
    if "agents" in b:
        print(f"đã ghi {ra}/ITL_ADJUST_{a.ky}.csv · CCR_{a.ky}.csv · BAO_CAO_{a.ky}.md")
        print(f"chuỗi {b['chuoi'][:80]} · ITL {b['itl_dong']}×{b['itl_cot']} (MƯỢN {b['itl_muon']}) · CCR {b['ccr_dong']}×{b['ccr_cot']} "
              f"· {b['giay']:.1f}s / {b['so_ngay_du_lieu']} ngày = {b['giay_mot_ngay']:.1f}s/ngày · USD {b['usd_nhan']}")
        print(f"cách ly: {b['canh']['so_tep']} tệp mở · vi phạm {len(b['canh']['vi_pham'])} · mạng vi phạm {b['canh']['mang_vi_pham']}")
    else:
        print(f"đã ghi {ra}/BAO_CAO_{a.ky}.md (lượt dừng trước khi ra ITL/CCR)")
    for x in b["do"]:
        print(f"ĐỎ: {x}")
    print(f"KẾT: {'ĐẠT' if ma == 0 else 'ĐỎ'}")
    return ma


if __name__ == "__main__":
    raise SystemExit(main())
