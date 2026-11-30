# -*- coding: utf-8 -*-
"""CHẠY MỘT THÁNG chỉ từ ĐÚNG 4 tệp CSV RI ⇒ 4 agent ⇒ ITL ADJUST + CCR của tháng ra TỆP — `WO-395` (AC-2 · AC-3 · AC-4).

    python tools/chay_ri_thang.py --thang 2026-09 --bank a.csv --p100 b.csv --plt c.csv --h1000 d.csv \\
        --ra ~/fls_ra_thang/2026-09 [--cho-ho-rong h1000 plt] [--kho sqlite|pg --dsn …] [--that --tran-usd X]

Lời chủ 30/11: *"Agents đang có dấu hiệu bị overfit với data quá khứ, tôi muốn chạy data tháng 9, làm đúng 4 file RI
(bank txns, P100, PLT và H1000), cho agents chạy và ra được ITL adjust và CCR. Tôi sẽ tự check với output của kế toán"*.

⭐ LUỒNG: 4 CSV ⇒ SOÁT có tên (`tools/ri_thang.soat`) ⇒ kho TẠM riêng của lượt ⇒ `dau_vao` ĐỌC LẠI từ kho ⇒ engine tất định
   (`chay_thang_voi.engine_thang` — CHÍNH hàm của `WO-375`, chỉ nhận `dau_vao`) ⇒ chuỗi A1→A4 (`fls.agent.chuoi`) với bộ
   skill THÁNG (`fls/agent/skill_ri_thang/` cho A1 · A3 · A4; A2 bộ mặc định) ⇒ ba tệp NGOÀI repo (700/600):
   · `ITL_ADJUST_<tháng>.csv` — MỘT dòng mỗi giao dịch bank của tháng × cột của khuôn `ITL Ledge` (ADJUSTED, hàng 7·8 — ĐO)
     + `ITL_ADJUST_<tháng>_NGUON.csv` (cùng lưới; mỗi ô = `RI` chép tệp · `ENGINE` · `AGENT` · `TRONG`).
   · `CCR_<tháng>.csv` — khuôn `A-CCR_V2_Working ▸ 2. CCR` (nhãn A…J hàng 3 + một cột mỗi NGÀY — ĐO): mỗi (tài khoản ·
     tiền tệ) các dòng `PS Nợ` · `PS Có` · `Ròng` của vế Accounting (máy điền) + `EBT` · `EBA` · `DIF` (⛔ điền được từ 4
     tệp ⇒ TRỐNG, ghi rõ vì sao).
   · `BAO_CAO_<tháng>.md` — nguồn từng ô (đếm) · cổng từng agent · token · USD · ca phải-để-người còn lại · TỆP/URL đã đọc.
⭐ Ô ⛔ điền được ⇒ TRỐNG + đánh dấu (`TRONG` ở tệp NGUON) — ⛔ bịa. MID = phần NGƯỜI ⇒ luôn TRỐNG.
⭐ AGENT điền ô ở ĐÚNG MỘT chỗ: A2.04 (ghép theo nội dung) chọn một PM line cho giao dịch mà engine ⛔ ra HD/CDT1 —
   chọn qua cổng luật cứng (`cong_luat_ghep`: ứng viên · tiền · tiền tệ · ⛔ dùng lại) ⇒ HD/CDT1 của PM line ấy. Ca
   phải-để-người (D·E·F · L3) bị MÃ chặn TRƯỚC mô hình (`chan_phai_nguoi`, `WO-379`) ⇒ `DE_NGUOI` ⇒ ô TRỐNG.

⭐⭐ CÁCH LY chống overfit (AC-3) — ĐO, ⛔ hứa: `CanhDoc` (`sys.addaudithook`) ghi MỌI sự kiện `open` + `socket.connect`
   trong lượt; tệp đọc phải ⊆ CHO PHÉP = 4 tệp CSV · thư mục ra · mã `fls/` `tools/` · bộ skill · thư viện Python · tệp hệ
   thống (`/dev` `/proc` `/etc` · CA bundle). ⛔ `docs/` (gồm `voi_so_luong.json` · `hd2_cong.json`) · ⛔ `tests/` (gồm
   `tests/fixture/**`) · ⛔ `$FLS_BO_THANG` · ⛔ `$FLS_HELDOUT_NOI_DUNG`. Tệp/URL ngoài danh sách ⇒ lượt ĐỎ có tên + in ở
   BÁO CÁO. Mạng: chỉ máy kho (`--kho pg`) + `openrouter.ai` khi `--that`. Config `IX.*`: lượt này đọc **0** (engine tháng
   ⛔ cần) — in ra để chủ thấy.
⛔ Khoá OpenRouter ⛔ argv/log: chỉ đọc từ biến môi trường bởi `fls.agent.mo_hinh` (đường `--that` của `chay_agent_voi`).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys
import tempfile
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

#: Khuôn `ITL Ledge` (ADJUSTED `… 2/2`) — ĐO 30/11 bằng SA chỉ-đọc, hàng 7 + 8 (CHỈ tên). Xem `KHUON_ITL_DO` ở `ri_thang`.
#: Khuôn `2. CCR` (A-CCR) — ĐO 30/11: hàng 3 nhãn A…J (⛔ E: số tài khoản ngân hàng), hàng 5 ngày từ cột K.


# ───────────────────────────── CANH ĐỌC (AC-3) ─────────────────────────────
class CanhDoc:
    """Ghi mọi `open` (đường) + `socket.connect` (địa chỉ) trong lượt — qua `sys.addaudithook` (⛔ gỡ được ⇒ một hook
    chung, bật/tắt bằng `dang_bat`). Chỉ ĐƯỜNG + địa chỉ — ⛔ nội dung."""
    _hook_da_gan = False
    _dang: "CanhDoc | None" = None

    def __init__(self) -> None:
        self.tep: Counter = Counter()
        self.mang: Counter = Counter()

    @classmethod
    def _hook(cls, ev: str, args: tuple) -> None:
        c = cls._dang
        if c is None:
            return
        if ev == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
            p = os.fsdecode(args[0])
            c.tep[os.path.abspath(p)] += 1
        elif ev == "socket.connect" and len(args) >= 2:
            a = args[1]
            c.mang[a[0] if isinstance(a, tuple) else str(a)] += 1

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
                              "/lib64", "/tmp/pymp", "/root/.ccr")]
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
            "mang": dict(canh.mang), "mang_vi_pham": mang_vi,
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
    """Vế ACCOUNTING của CCR từ giao dịch bank tháng: (tài khoản, tiền tệ) × ngày ⇒ Σ PS Nợ · Σ PS Có · ròng."""
    from chay_thang_voi import _d
    dau, cuoi = rt.kiem_thang(dv["thang"])
    ngay = [(dau + dt.timedelta(days=i)).isoformat() for i in range((cuoi - dau).days + 1)]
    o: dict[tuple, dict[str, list]] = {}
    so_gd = Counter()
    for x in dv["ri"]:
        a, b = _d(x["no"]), _d(x["co"])
        if a is None or b is None:
            continue
        k = (x["tk"] or "", x["cur"] or "")
        m = o.setdefault(k, {"no": [Decimal(0)] * len(ngay), "co": [Decimal(0)] * len(ngay)})
        j = ngay.index(x["ngay"])
        m["no"][j] += a
        m["co"][j] += b
        so_gd[x["ngay"]] += 1
    tk = sorted(o)
    return {"ngay": ngay, "tk": tk, "o": o,
            "ccr": {"tong": {"so_ngay": len(ngay), "so_ngay_co_gd": len(so_gd), "so_gd": sum(so_gd.values()),
                             "so_tai_khoan": len(tk), "o_accounting": len(tk) * 3 * len(ngay),
                             "o_trong": len(tk) * 3 * len(ngay)},
                    "theo_ngay": {n: {"so_gd": so_gd.get(n, 0)} for n in ngay}}}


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


def dung_itl(dv: dict, du_doan: dict[int, dict], chon: dict[str, str], ca: dict) -> tuple[list[str], list, list, dict]:
    """→ (tiêu đề khuôn, hàng giá trị, hàng nguồn, đếm nguồn theo khối)."""
    from chay_thang_voi import KHOI
    td = [t for _, t in rt.KHUON_ITL_DO]
    vt = {t: i for i, t in enumerate(td)}
    pm_line = {p["line"]: p for p in dv["pm"] if p["line"]}
    dem = {k: Counter() for k in KHOI}
    gia, ngu = [], []
    for x in sorted(dv["ri"], key=lambda r: r["dong"]):
        g = [""] * len(td)
        n = ["TRONG"] * len(td)
        goc = rt.BANK_SANG_ITL(x)
        for t, v in goc.items():
            if t in vt and v not in (None, ""):
                g[vt[t]], n[vt[t]] = v, "RI"
        d = du_doan.get(x["dong"]) or {"final": {}}
        line = chon.get(f"d{x['dong']}")
        for k in KHOI:
            cls = x["cls"].get(k)
            if cls is not None:
                g[vt[rt.cot_khoi(k, "Classifying")]], n[vt[rt.cot_khoi(k, "Classifying")]] = cls, "RI"
            v, src = d["final"].get(k), "ENGINE"
            if v is None and k in ("hd", "cdt1") and line and line in pm_line and pm_line[line].get(k):
                uv = [u["pm"] for u in ca["ca"].get(f"d{x['dong']}", {}).get("ung_vien", [])]
                if line in uv:
                    v, src = pm_line[line][k], "AGENT"
            c = vt[rt.cot_khoi(k, "Final")]
            if v is not None:
                g[c], n[c] = v, src
                dem[k][src] += 1
            else:
                dem[k]["TRONG"] += 1
        gia.append(g)
        ngu.append(n)
    return td, gia, ngu, {k: dict(v) for k, v in dem.items()}


def dung_ccr(c: dict) -> tuple[list[str], list[list[Any]], Counter]:
    td = list(rt.KHUON_CCR_NHAN) + [dt.date.fromisoformat(n).strftime("%-d-%b-%y") for n in c["ngay"]]
    hang, dem = [], Counter()
    for tk, cur in c["tk"]:
        m = c["o"][(tk, cur)]
        no, co = m["no"], m["co"]
        for ten, ds in (("Accounting — PS Nợ trong ngày", no), ("Accounting — PS Có trong ngày", co),
                        ("Accounting — Ròng trong ngày (Nợ − Có)", [a - b for a, b in zip(no, co)])):
            hang.append(rt.nhan_ccr(tk, cur, ten) + [rt.chu_tien(v) for v in ds])
            dem["ENGINE"] += len(ds)
        for ten in rt.CCR_DONG_TRONG:
            hang.append(rt.nhan_ccr(tk, cur, ten) + [""] * len(no))
            dem["TRONG"] += len(no)
    return td, hang, dem


def sinh_bao_cao(b: dict) -> str:
    h = [f"# BÁO CÁO tháng {b['thang']} — chạy từ 4 tệp CSV RI (`WO-395`)", "",
         f"Sinh bởi `tools/chay_ri_thang.py` · {b['luc']} · mô hình **{b['che_do']}** · kho TẠM `{b['kho']}` · "
         "CHỈ số đếm + vân tay (⛔ giá trị ô).", "",
         f"**KẾT: {'ĐẠT' if not b['do'] else 'ĐỎ'}**" + ("" if not b["do"] else " — " + " · ".join(b["do"][:8])), "",
         "## 1 · Bốn tệp vào", "", "| họ | tệp (tên) | dòng tệp | dòng kho | vân tay kho | cho rỗng |", "|---|---|---|---|---|---|"]
    for ho in rt.HO:
        n = b["nguon"].get(ho) or {}
        h.append(f"| `{ho}` {rt.TEN_HO[ho]} | `{b['ten_tep'].get(ho, '—')}` | {n.get('so_dong')} | {n.get('dem_dong')} | "
                 f"`{n.get('van_tay')}` | {'có' if n.get('cho_rong') else '—'} |")
    h += ["", "## 2 · Chuỗi 4 agent", "", f"Chuỗi: **{b['chuoi']}**", "", "| agent | checksum prompt | bộ skill | cổng A4 | ô so · khớp |",
          "|---|---|---|---|---|"]
    for a in b["agents"]:
        h.append(f"| `{a['ma']}` | `{a['checksum']}` | `{a['bo']}` | {a['dat_a4']} | {a['khop']}/{a['mau_so']} |")
    g = b["a204"]
    h += ["", f"A2.04 ghép theo NỘI DUNG: ca dựng {b['ca_dem']} · {json.dumps(g, ensure_ascii=False, sort_keys=True)}", "",
          "## 3 · ITL ADJUST — nguồn từng ô Final (đếm theo khối)", "",
          "| khối | ENGINE | AGENT | TRONG |", "|---|---|---|---|"]
    for k, v in b["itl_khoi"].items():
        h.append(f"| `{k}` | {v.get('ENGINE', 0)} | {v.get('AGENT', 0)} | {v.get('TRONG', 0)} |")
    h += ["", f"Lưới `ITL_ADJUST_{b['thang']}.csv`: {b['itl_dong']} dòng × {b['itl_cot']} cột khuôn · ô theo nguồn "
          f"(cả lưới, tệp `_NGUON`): {json.dumps(b['itl_nguon'], ensure_ascii=False, sort_keys=True)}. "
          "MID · Manual input = phần NGƯỜI ⇒ luôn TRONG.", "",
          "## 4 · CCR theo ngày", "",
          f"`CCR_{b['thang']}.csv`: {b['ccr_dong']} dòng × {b['ccr_cot']} cột (nhãn {len(rt.KHUON_CCR_NHAN)} + "
          f"{b['ccr_ngay']} ngày) · ô ngày theo nguồn {json.dumps(dict(b['ccr_nguon']), ensure_ascii=False, sort_keys=True)}.",
          f"⛔ điền được từ 4 tệp ⇒ TRỐNG: {' · '.join(f'`{x}`' for x in rt.CCR_DONG_TRONG)} — {rt.CCR_LY_DO_TRONG}", "",
          "## 5 · Chi phí mô hình", "", f"{json.dumps(b['chi_phi'], ensure_ascii=False, sort_keys=True)}", "",
          "## 6 · Cách ly (AC-3) — tệp/URL lượt chạy ĐÃ đọc", "",
          f"Tệp mở: **{b['canh']['so_tep']}** · VI PHẠM: **{len(b['canh']['vi_pham'])}** · mạng: "
          f"{json.dumps(b['canh']['mang'], ensure_ascii=False)} · mạng VI PHẠM: {b['canh']['mang_vi_pham']} · config IX.* đọc: **0**", "",
          "| nhóm | số tệp |", "|---|---|"]
    h += [f"| `{k}` | {v} |" for k, v in b["canh"]["theo_nhom"].items()]
    h += ["", "Tệp DỮ LIỆU trong repo đã mở (⛔ mã `.py`): " + (", ".join(f"`{Path(p).relative_to(GOC)}`" for p in
                                                                    b["canh"]["doc_du_lieu"]) or "—")]
    if b["canh"]["vi_pham"]:
        h += ["", "VI PHẠM:"] + [f"- `{p}` — {l}" for p, l in list(b["canh"]["vi_pham"].items())[:20]]
    h += ["", "## 7 · Vân tay đầu ra", ""] + [f"- `{k}`: `{v}`" for k, v in b["van_tay_ra"].items()]
    return "\n".join(h) + "\n"


# ───────────────────────────── LƯỢT ─────────────────────────────
def chay(a: argparse.Namespace) -> tuple[int, dict]:
    ra = rt.thu_muc_ngoai_repo(a.ra)
    tep = {ho: (Path(getattr(a, ho)).expanduser().resolve() if getattr(a, ho) else None) for ho in rt.HO}
    for ho, p in tep.items():
        if p is not None and (p == GOC or GOC in p.parents):
            raise rt.LoiRi(f"tệp `{ho}` nằm TRONG repo ⇒ ⛔ (dữ liệu thật — AC-4)")
    cho_rong = set(a.cho_ho_rong or [])
    tam = Path(tempfile.mkdtemp(prefix=".kho_tam_", dir=ra))
    os.chmod(tam, 0o700)
    xet = cho_phep([p for p in tep.values() if p], [ra])
    may_cho = {"127.0.0.1", "::1", "localhost"} | ({"openrouter.ai"} if a.that else set())
    if a.kho == "pg" and a.dsn:
        from urllib.parse import urlparse
        may_cho.add(urlparse(a.dsn).hostname or "localhost")
    b: dict[str, Any] = {"thang": a.thang, "che_do": "THẬT" if a.that else "GIẢ", "kho": a.kho, "do": [],
                         "luc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                         "ten_tep": {h: (p.name if p else "—") for h, p in tep.items()}}
    kho = None
    with CanhDoc() as canh:
        try:
            du, loi = rt.doc_bon_tep(tep, a.thang, cho_rong)
            if loi:
                b["do"] += loi
                b["canh"] = phan_loai_doc(canh, xet, may_cho)
                return 1, b
            kho = rt.KhoTam(a.kho, thu_muc=tam, dsn=a.dsn, thang=a.thang)
            for ho in rt.HO:
                kho.nap(ho, du[ho]["td"], du[ho]["hang"])
            so_dong_tep = {ho: len(du[ho]["hang"]) for ho in rt.HO}
            del du

            def dv_fn() -> dict:
                return rt.dung_dau_vao(kho, a.thang, so_dong_tep, cho_rong)

            import chay_agent_voi as cav
            from chay_thang_voi import engine_thang
            from fls.agent import chuoi as ch
            from fls.agent import doi_chieu as dc
            from fls.agent import mo_hinh as mh
            dv = dv_fn()
            e = engine_thang(dv)
            ca, ca_dem = dung_ca(dv, e["du_doan"], a.toi_da_ca)
            cc, may = cong_cu_va_may(kho, dv_fn, cho_rong, so_dong_tep, ca)
            nk: list = []
            try:
                ncc = cav.ncc_cho("that", True, tran_usd=a.tran_usd, nhat_ky=nk) if a.that else cav.ncc_cho("gia", False)
            except (mh.CamGoiThat, mh.ChuaDung) as ex:
                b["do"].append(f"{type(ex).__name__}: {ex}")
                b["canh"] = phan_loai_doc(canh, xet, may_cho)
                return 2, b
            try:
                kc = ch.chay_chuoi(ncc, cc, may, dap_an={"noi": {}}, goc_skill=GOC_SKILL)
            finally:
                if a.that:
                    cav.ghi_nhat_ky(ncc, f"ri_thang_{a.thang}", tm=ra)
            b["chuoi"] = "ĐẠT" if kc.dat else ("DỪNG: " + (kc.dung_o or "?"))[:300]
            if not kc.dat:
                b["do"].append(b["chuoi"])
            b["agents"] = [{"ma": x.dn.ma, "checksum": x.checksum,
                            "bo": "skill_ri_thang" if x.dn.ma in GOC_SKILL else "skill (mặc định)",
                            "dat_a4": x.dat_a4, "khop": dc.tom_tat(x.o)[dc.KHOP], "mau_so": dc.tom_tat(x.o)["mau_so"]}
                           for x in kc.agents]
            chon, b["a204"] = chon_agent(kc)
            b["ca_dem"] = ca_dem
            td, gia, ngu, b["itl_khoi"] = dung_itl(dv, e["du_doan"], chon, ca)
            b["itl_dong"], b["itl_cot"] = len(gia), len(td)
            b["itl_nguon"] = dict(Counter(c for h in ngu for c in h))
            c = tinh_ccr(dv)
            tdc, hc, b["ccr_nguon"] = dung_ccr(c)
            b["ccr_dong"], b["ccr_cot"], b["ccr_ngay"] = len(hc), len(tdc), len(c["ngay"])
            m = a.thang
            rt.ghi_csv(ra / f"ITL_ADJUST_{m}.csv", td, gia)
            rt.ghi_csv(ra / f"ITL_ADJUST_{m}_NGUON.csv", td, ngu)
            rt.ghi_csv(ra / f"CCR_{m}.csv", tdc, hc)
            b["van_tay_ra"] = {f"ITL_ADJUST_{m}.csv": rt.van_tay([td, gia]), f"ITL_ADJUST_{m}_NGUON.csv": rt.van_tay([td, ngu]),
                               f"CCR_{m}.csv": rt.van_tay([tdc, hc])}
            b["nguon"] = dv["nguon"]
            b["chi_phi"] = mh.tong_nhat_ky(nk) if nk else {"so_goi": 0, "token_vao": 0, "token_ra": 0,
                                                           "chi_phi_usd": 0, "nhan": "GIẢ — 0 lời gọi thật · 0 USD"}
        finally:
            if kho is not None:
                kho.dong()
            shutil.rmtree(tam, ignore_errors=True)
    b["canh"] = phan_loai_doc(canh, xet, may_cho)
    if b["canh"]["vi_pham"]:
        b["do"].append(f"CÁCH LY: {len(b['canh']['vi_pham'])} tệp đọc ngoài danh sách cho phép")
    if b["canh"]["mang_vi_pham"]:
        b["do"].append(f"CÁCH LY: mạng ngoài danh sách {b['canh']['mang_vi_pham']}")
    return (0 if not b["do"] else 1), b


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="chay_ri_thang.py")
    ap.add_argument("--thang", default="2026-09")
    for ho in rt.HO:
        ap.add_argument(f"--{ho}", help=f"tệp CSV họ {rt.TEN_HO[ho]}")
    ap.add_argument("--ra", required=True, help="thư mục ra TUYỆT ĐỐI, NGOÀI repo (tạo 700)")
    ap.add_argument("--cho-ho-rong", nargs="*", choices=rt.HO, help="họ được phép 0 dòng ở tháng này (khai, Đ3)")
    ap.add_argument("--kho", choices=("sqlite", "pg"), default="sqlite")
    ap.add_argument("--dsn", default=os.environ.get("FLS_RI_KHO_DSN"), help="DSN PostgreSQL cho `--kho pg` (⛔ kho thật)")
    ap.add_argument("--toi-da-ca", type=int, default=TOI_DA_CA, help="trần ca ghép-được gửi mô hình (A2.04)")
    ap.add_argument("--that", action="store_true", help="API THẬT — mọi chốt `mo_hinh` (CHỦ chạy)")
    ap.add_argument("--tran-usd", type=float, default=2.0, help="trần USD ƯỚC của cả lượt")
    a = ap.parse_args(argv)
    try:
        rt.kiem_thang(a.thang)
        ma, b = chay(a)
    except rt.LoiRi as e:
        print(f"⛔ {e}")
        return 2
    ra = Path(a.ra).expanduser().resolve()
    if "canh" in b and "agents" not in b:
        b.setdefault("chuoi", "⛔ chạy (soát ĐỎ)")
    if "agents" in b:
        rt.ghi_600(ra / f"BAO_CAO_{a.thang}.md", sinh_bao_cao(b))
        print(f"đã ghi {ra}/ITL_ADJUST_{a.thang}.csv · CCR_{a.thang}.csv · BAO_CAO_{a.thang}.md")
        print(f"chuỗi {b['chuoi'][:80]} · ITL {b['itl_dong']}×{b['itl_cot']} · CCR {b['ccr_dong']}×{b['ccr_cot']} · "
              f"nguồn Final {json.dumps(b['itl_khoi'], ensure_ascii=False, sort_keys=True)}")
        print(f"cách ly: {b['canh']['so_tep']} tệp mở · vi phạm {len(b['canh']['vi_pham'])} · mạng vi phạm "
              f"{b['canh']['mang_vi_pham']}")
    for x in b["do"]:
        print(f"ĐỎ: {x}")
    print(f"KẾT: {'ĐẠT' if ma == 0 else 'ĐỎ'}")
    return ma


if __name__ == "__main__":
    raise SystemExit(main())
