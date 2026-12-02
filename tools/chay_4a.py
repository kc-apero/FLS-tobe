# -*- coding: utf-8 -*-
"""CHUỖI BỐN AGENT THEO RULES v2: RI chuẩn (A1) ⇒ ITL raw (A2) ⇒ rule (A3) ⇒ Auditor 2 vòng (A4) ⇒ tệp ra — `WO-449` làn 4A4.

    python tools/chay_4a.py --thu-muc <RI> --ky 2026-09 --ra <dir ngoài repo> --mapping-master <json|csv> \\
        [--luat <json>] [--tham-chieu <json>] [--lich-su <json>] [--doi-chieu <json>] [--dap-an-hd1 <ảnh>] \\
        [--that --mo-hinh sonnet|opus [--tran-usd 1.5]]

⭐ Vào: thư mục CSV RI (tiêu đề = `hop_dong_4a.RI_*`; họ nhận bằng TẬP CỘT, ⛔ tên tệp). Ra: ĐÚNG `hop_dong_4a.TEP_RA` (kỳ `YYYY-MM`) +
   `HANG_CHO` gộp A2 + A3 + A4. ITL_ADJUST bị CHẶN khi A4-01 ĐỎ (tệp ⛔ ghi; BAO_CAO nói vì sao).
⭐ Hai cửa sổ cách ly (`chay_ri_thang.CanhDoc` — CÙNG hàm): ① A2 · A3 chỉ thấy thư mục RI + tệp cấu hình khai ở dòng lệnh; ② A4 thêm ĐÚNG MỘT
   tệp đáp án HD1 (`--dap-an-hd1`) — nạp SAU khi A2/A3 xong, ⛔ vào mô hình nào (bài `test_chay_4a`). Tệp mở ngoài danh sách ⇒ ĐỎ.
⭐ `--that --mo-hinh X` chọn mô hình của A2/A3 (agent LÀM); A4 dùng mô hình KHÁC (luật hai mô hình `chuoi.kiem_a4_khac_mo_hinh`): sonnet ⇒ A4 = opus ·
   opus ⇒ A4 = sonnet (GIẢ ĐỊNH 9, BG-459). Không `--that` ⇒ GIẢ tất định, 0 lời gọi.
⭐ Phía RI của A4-01 TÍNH LẠI ở đây từ chính CSV RI (đường độc lập); phía gốc lấy từ `--doi-chieu` (kết quả `chuan_hoa` của A1) — vắng ⇒ gốc := RI
   (BAO_CAO ghi `gốc = RI (tự tính)`; ⛔ coi là A1 đã đối chiếu).
⛔ Khoá khoá-băm A3 chỉ từ biến `FLS_KHOA_BAM_HEX` (⛔ argv · ⛔ log). ⛔ Khoá OpenRouter chỉ từ `OPENROUTER_API_KEY` (bởi `fls.agent.mo_hinh`).
⛔ Đầu ra in ra màn hình CHỈ tên tệp + số đếm.
Mã thoát: `0` ĐẠT · `1` ĐỎ (A4 hoặc cách ly) · `2` ĐỎ đầu vào/cấu hình.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import os
import sys
import time
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

import chay_ri_thang as crt  # noqa: E402
import ri_thang as rt  # noqa: E402
from fls.agent import a4_soat  # noqa: E402
from fls.agent import hop_dong_4a as hd  # noqa: E402

#: Tiêm được (bài thử / làn chưa gộp): `A2(ri, mapping_master, ky) -> dict` · `A3(kq_a2, luat, khoa_bam, ncc) -> dict`.
A2: Callable[..., dict] | None = None
A3: Callable[..., dict] | None = None
DUNG_NCC: Callable[..., Any] | None = None          # bài tiêm: (slug, thay_cho, nk) ⇒ nhà cung cấp; None ⇒ OpenRouter thật

KET_THOAT = {"DAT": 0, "DO": 1, "DO_DAU_VAO": 2}
THU_TU_NHAN_HO = ("h1000", "plt", "p100", "pi", "pe", "tien")                  # đặc thù trước, `tien` (bank/cash) sau cùng
RI_THEO_HO = {"h1000": hd.RI_H1000, "plt": hd.RI_PLT, "p100": hd.RI_P100, "pi": hd.RI_PI, "pe": hd.RI_PE, "tien": hd.RI_TIEN}
MA_MO_HINH = {"sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5"}         # mã NỘI BỘ (`fls.agent.mo_hinh`)
SO_BANK, SO_CASH = "112", "111"


class LoiChay4A(RuntimeError):
    """Lỗi CÓ TÊN (⛔ giá trị ô trong lời)."""


# ───────────────────────────── nạp ─────────────────────────────
def nan_ho(tieu_de: list[str]) -> str | None:
    """Họ theo TẬP CỘT: tập tiêu đề ⊇ `RI_*` của đúng MỘT họ ⇒ họ ấy; ⊇ nhiều họ hoặc 0 ⇒ `None` (`R-HO-02`)."""
    t = {x.strip() for x in tieu_de}
    khop = [h for h in THU_TU_NHAN_HO if set(RI_THEO_HO[h]) <= t]
    if len(khop) <= 1:
        return khop[0] if khop else None
    # tập cột bao nhau (H1000 ⊇ TIEN) — lấy họ có tập RI LỚN NHẤT nếu nó bao mọi họ còn lại
    lon = max(khop, key=lambda h: len(RI_THEO_HO[h]))
    return lon if all(set(RI_THEO_HO[h]) <= set(RI_THEO_HO[lon]) for h in khop) else None


def doc_csv(p: Path) -> tuple[list[str], list[dict[str, str]]]:
    with p.open(encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        try:
            tieu = [x.strip() for x in next(rd)]
        except StopIteration:
            return [], []
        cam = {i for i, x in enumerate(tieu) if rt.la_cot_cam(x)}                # bỏ cột email TRƯỚC khi giữ giá trị (C-04)
        gi = [(i, x) for i, x in enumerate(tieu) if i not in cam]
        dong = [{x: (r[i] if i < len(r) else "") for i, x in gi} for r in rd if any(c.strip() for c in r)]
    return [x for _, x in gi], dong


def doc_ri(thu_muc: Path) -> tuple[dict[str, list[dict]], list[dict], list[str], list[str]]:
    """→ (ri theo họ, thông tin từng tệp, ĐỎ, cảnh báo). Họ `tien` tách `bank`/`cash` theo cột `Sổ`."""
    ri: dict[str, list[dict]] = defaultdict(list)
    tin, do, cb = [], [], []
    tep = sorted(p for p in thu_muc.iterdir() if p.is_file() and p.suffix.lower() == ".csv" and not p.name.startswith("."))
    if not tep:
        return {}, [], [f"thư mục RI ⛔ có tệp CSV nào (0 tệp — ⛔ coi là 'không lệch')"], []
    for i, p in enumerate(tep, 1):
        tieu, dong = doc_csv(p)
        ho = nan_ho(tieu)
        if ho is None:
            do.append(f"R-HO-02: tệp #{i} ⛔ nhận họ (tập cột ⛔ khớp đúng một `RI_*` của `hop_dong_4a`; {len(tieu)} cột)")
            continue
        if ho == "tien":
            so = Counter(r.get("Sổ", "") for r in dong)
            la = sorted(set(so) - {SO_BANK, SO_CASH})
            if la:
                do.append(f"R-HO-02: tệp #{i} có {sum(so[x] for x in la)} dòng `Sổ` ⛔ thuộc {{{SO_BANK}, {SO_CASH}}}")
            for r in dong:
                if r.get("Sổ") in (SO_BANK, SO_CASH):
                    ri["bank" if r["Sổ"] == SO_BANK else "cash"].append(r)
            tin.append({"ho": "bank+cash", "so_dong": len(dong)})
        else:
            ri[ho] += dong
            tin.append({"ho": ho, "so_dong": len(dong)})
    for h in hd.HO_BAT_BUOC_4A:
        if not ri.get(h):
            do.append(f"A1-12: thiếu họ BẮT BUỘC `{h}` (0 dòng)")
    for h in hd.HO_4A:
        if h not in hd.HO_BAT_BUOC_4A and not ri.get(h):
            cb.append(f"W-THIEU: họ `{h}` ⛔ có (cột phụ thuộc để TRỐNG)")
    return dict(ri), tin, do, cb


def doc_json(p: Path, ten: str) -> Any:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise LoiChay4A(f"{ten}: ⛔ đọc được JSON ({type(e).__name__})") from e


def doc_mapping(p: Path) -> dict[str, str]:
    """`{Bank Sheet (Source): LE}` — JSON đối tượng HOẶC CSV hai cột (tiêu đề `Bank Sheet`, `LE`)."""
    if p.suffix.lower() == ".json":
        d = doc_json(p, "--mapping-master")
        if not isinstance(d, dict):
            raise LoiChay4A("--mapping-master: JSON phải là đối tượng {Source: LE}")
        return {str(k).strip(): str(v).strip() for k, v in d.items()}
    tieu, dong = doc_csv(p)
    if not {"Bank Sheet", "LE"} <= set(tieu):
        raise LoiChay4A("--mapping-master: CSV phải có cột `Bank Sheet` và `LE`")
    return {r["Bank Sheet"].strip(): r["LE"].strip() for r in dong if r["Bank Sheet"].strip()}


def doc_tham_chieu(p: Path) -> dict:
    d = doc_json(p, "--tham-chieu")
    try:
        if not isinstance(d["ven"], dict):
            raise TypeError("ven ⛔ phải {vendor: [cach_tinh]}")
        tc = {"ven": {str(k): [str(x) for x in v] for k, v in d["ven"].items()}, "cdt1": set(d["cdt1"]),
              "hd_can_phan_bo": {str(k): str(v or "") for k, v in dict(d["hd_can_phan_bo"]).items()}}
        if d.get("cach_tinh") is not None:
            tc["cach_tinh"] = set(d["cach_tinh"])
        if d.get("ven_cdt1") is not None:
            tc["ven_cdt1"] = {str(k): [str(x) for x in v] for k, v in d["ven_cdt1"].items()}
        return tc
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise LoiChay4A(f"--tham-chieu: thiếu/sai khoá `ven` ({{vendor: [cach_tinh]}}) · `cdt1` · `hd_can_phan_bo` ({type(e).__name__})") from e


def tham_chieu_tu_fixture() -> dict | None:
    """Danh mục A4-09/A4-15 từ ẢNH cấu hình ĐÃ CÓ trong repo (`tests/fixture/cau_hinh/` — không PII; có trong ảnh Docker): {vendor: [cach_tinh]} ← `ix_ven.json` ·
    CDT1 ← `cdt_correct.json` (`cdt1_chuan` khác nhau) · HD cần phân bổ + Method ← `mapping_master_cfg.json`. Đọc TRƯỚC hai cửa sổ cách ly (đây là
    cấu hình của A4, ⛔ dữ liệu của A2/A3). Thiếu tệp ⇒ `None` (⇒ A4-09/A4-15 `chưa đo được`). `--tham-chieu` đè."""
    d = GOC / "tests" / "fixture" / "cau_hinh"
    try:
        ven = json.loads((d / "ix_ven.json").read_text(encoding="utf-8"))["dong"]
        cdt = json.loads((d / "cdt_correct.json").read_text(encoding="utf-8"))["dong"]
        mm = json.loads((d / "mapping_master_cfg.json").read_text(encoding="utf-8"))["dong"]
    except (OSError, ValueError, KeyError):
        return None

    def chu(o: Any) -> str:
        return str((o or {}).get("chu") or "").strip() if isinstance(o, dict) else ""
    theo_ven: dict[str, set[str]] = {}
    for r in ven:
        if chu(r.get("vendor")):
            theo_ven.setdefault(chu(r.get("vendor")), set()).add(chu(r.get("cach_tinh")))
    return {"ven": {v: sorted(c - {""}) for v, c in theo_ven.items()},             # vendor → cach_tinh của các dòng IX.VEN (A4-09 b)
            "cdt1": {chu(r.get("cdt1_chuan")) for r in cdt} - {""},
            "hd_can_phan_bo": {chu(r.get("hd_code")): chu(r.get("method_cfa2")) for r in mm
                               if chu(r.get("need_cfa2")).lower() == "need to allocate to cfa2" and chu(r.get("hd_code"))}}


def doc_dap_an_hd1(p: Path, ky: str) -> list[dict]:
    """Ảnh `itl_ledge_adjustment_song_*.json` ⇒ `[{khoa_ghep, ky, final:{khối: giá trị}, classifying:{khối: giá trị}}]` — CHỈ kỳ `ky` (⛔ giữ cả 12.722 dòng)."""
    d = doc_json(p, "--dap-an-hd1")
    ra = []
    for x in d.get("dong") or []:
        if (x.get("ky") or {}).get("chu") != ky:
            continue
        ra.append({"khoa_ghep": (x.get("khoa_ghep") or {}).get("chu"), "ky": ky,
                   "final": {k: (x.get(f"{k}_final") or {}).get("chu") for k in a4_soat.KHOI},
                   "classifying": {k: (x.get(f"{k}_classifying") or {}).get("chu") for k in a4_soat.KHOI}})   # A2-02_AS_IS_TRUOT
    return ra


def doc_as_is_truot(p: Path, ky: str) -> tuple[list[str], int]:
    """WO-463 S2 — danh sách dòng `A2-02_AS_IS_TRUOT` do `tools/do_a2_voi_raw.py --ghi-as-is-truot` đo trên sổ RAW SỐNG: `{ky, n, khoa_ghep}`.
    `n` = số của CHÍNH lượt đo (mong); lệch với số khoá thuộc L1 của kỳ ⇒ A4-12 ĐỎ. Sai kỳ / sai cấu trúc ⇒ `LoiChay4A` (⛔ giá trị trong lời)."""
    d = doc_json(p, "--as-is-truot")
    if not isinstance(d, dict) or d.get("ky") != ky:
        raise LoiChay4A("`--as-is-truot`: tệp ⛔ phải `{ky, n, khoa_ghep}` và `ky` ⛔ khớp kỳ chạy (⛔ in giá trị)")
    ks, n = d.get("khoa_ghep"), d.get("n")
    if not isinstance(ks, list) or not all(isinstance(k, str) for k in ks) or not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise LoiChay4A("`--as-is-truot`: `khoa_ghep` ⛔ phải list chuỗi và `n` ⛔ phải số nguyên ≥ 0")
    return ks, n


def khoa_bam() -> bytes:
    h = os.environ.get(hd.BIEN_KHOA_BAM, "").strip()
    if not h:
        return b""
    try:
        return bytes.fromhex(h)
    except ValueError as e:
        raise LoiChay4A(f"`{hd.BIEN_KHOA_BAM}` ⛔ phải chuỗi hex (⛔ in giá trị)") from e


def nap_a2() -> Callable[..., dict]:
    if A2 is not None:
        return A2
    try:
        from fls.agent.a2_itl_raw import dung_itl_raw
    except ImportError as e:
        raise LoiChay4A(f"LAN_CHUA_GOP: thiếu `fls.agent.a2_itl_raw.dung_itl_raw` (làn 4A2) ({e.name or e}) — gộp `isp/4A2` vào nhánh này, "
                        "hoặc tiêm `chay_4a.A2` (bài thử)") from e
    return dung_itl_raw


def nap_a3() -> Callable[..., dict]:
    if A3 is not None:
        return A3
    try:
        from fls.agent.a3_luat import de_xuat
    except ImportError as e:
        raise LoiChay4A(f"LAN_CHUA_GOP: thiếu `fls.agent.a3_luat.de_xuat` (làn 4A3) ({e.name or e}) — gộp `isp/4A3` vào nhánh này, "
                        "hoặc tiêm `chay_4a.A3` (bài thử)") from e
    return de_xuat


# ───────────────────────────── phía RI của A4-01 (tính LẠI từ CSV RI) ─────────────────────────────
def _d(v: str) -> Decimal | None:
    t = (v or "").strip()
    if not t:
        return Decimal(0)
    try:
        return Decimal(t)
    except InvalidOperation:
        return None


def dung_doi_chieu_a1(ri: dict[str, list[dict]], a1: dict | None) -> tuple[dict, list[str]]:
    """`{họ: doi_chieu}` cho `soat`: phía RI = TÍNH LẠI từ `ri`; phía gốc = của A1 (`a1[họ]`) nếu có, ngược lại = RI (ghi nhận)."""
    ra: dict[str, dict] = {}
    ghi: list[str] = []
    for ho in ("bank", "cash"):
        dong = ri.get(ho)
        if not dong:
            continue
        n_no = n_co = Decimal(0)
        nhom: dict[str, dict] = {}
        xau = 0
        for r in dong:
            a, b = _d(r.get("PS Nợ", "")), _d(r.get("PS Có", ""))
            if a is None or b is None:
                xau += 1
                continue
            n_no, n_co = n_no + a, n_co + b
            g = nhom.setdefault(f"{r.get('Tài khoản', '')}|{(r.get('Đơn vị tiền tệ') or '').upper()}|{r.get('Ngày chứng từ', '')[:10]}",
                                {"n": 0, "no": Decimal(0), "co": Decimal(0)})
            g["n"] += 1
            g["no"] += a
            g["co"] += b
        dc = {"so_dong_ri": len(dong), "sigma": {"no_ri": format(n_no, "f"), "co_ri": format(n_co, "f")},
              hd.KHOA_DOI_CHIEU_THEO_NHOM: {k: {"n": v["n"], "no": format(v["no"], "f"), "co": format(v["co"], "f")} for k, v in nhom.items()}}
        if xau:
            ghi.append(f"họ `{ho}`: {xau} dòng RI có ô tiền ⛔ phải số (bỏ khỏi Σ RI)")
        g1 = (a1 or {}).get(ho)
        if g1:
            sg = g1.get("sigma") or {}
            dc.update({k: g1[k] for k in ("so_dong_goc", "so_dong_rong", "dong_bo", "ngoai_ky", "va_cham", "tien_am", "ref_rong", "ft_ngay")
                       if k in g1})
            dc["sigma"].update({k: sg[k] for k in ("no_mong", "co_mong") if k in sg})
            dc.setdefault("so_dong_rong", 0)
        else:
            dc.update({"so_dong_goc": len(dong), "so_dong_rong": 0})
            dc["sigma"].update({"no_mong": dc["sigma"]["no_ri"], "co_mong": dc["sigma"]["co_ri"]})
            ghi.append(f"họ `{ho}`: gốc = RI (tự tính — ⛔ có `--doi-chieu` của A1)")
        ra[ho] = dc
    return ra, ghi


# ───────────────────────────── nhà cung cấp THẬT ─────────────────────────────
def chon_mo_hinh_a4(mo_hinh_lam: str) -> str:
    """Mô hình A4 KHÁC mô hình agent LÀM. Kiểm bằng CHÍNH `chuoi.kiem_a4_khac_mo_hinh` trên bộ định nghĩa tại thời điểm chạy."""
    from dataclasses import replace
    from fls.agent import chuoi as ch
    from fls.agent import mo_hinh as mh
    kieu = {"sonnet": mh.SONNET_5_5, "opus": mh.OPUS_5_5}
    khac = "opus" if mo_hinh_lam == "sonnet" else "sonnet"
    agent = tuple(replace(a, mo_hinh=kieu[khac] if a.ma == "A4_AUDITOR" else kieu[mo_hinh_lam]) for a in ch.AGENT)
    ch.kiem_a4_khac_mo_hinh(agent)                         # ⛔ trùng ⇒ LoiChuoi
    return khac


def dung_ncc_that(slug_ma: str, thay_cho: str, tran_usd: float, nk: list) -> Any:
    """OpenRouter ZDR cho ĐÚNG mô hình `slug_ma` (khoá `sonnet`/`opus`). `thay_cho` = mã nội bộ skill/A4 gửi trong yêu cầu."""
    if DUNG_NCC is not None:
        return DUNG_NCC(slug_ma, thay_cho, nk)
    from fls.agent import mo_hinh as mh
    import fleet_eval_voi as fev
    return mh.OpenRouterChat(mh.mo_hinh_openrouter(crt.SLUG_MO_HINH[slug_ma]), co_that=True, che_do=fev.CHE_CHINH, tran_usd=tran_usd,
                             tran_usd_mo_hinh=tran_usd, nhat_ky=nk, thay_cho=thay_cho)


# ───────────────────────────── ghi tệp ─────────────────────────────
def _cot_tu_hang(hang: list[dict], mac_dinh: tuple[str, ...]) -> list[str]:
    if not hang:
        return list(mac_dinh)
    cot: list[str] = []
    for r in hang:
        for k in r:
            if k not in cot:
                cot.append(k)
    return cot


def ghi_dict_csv(p: Path, hang: list[dict], mac_dinh: tuple[str, ...]) -> None:
    cot = _cot_tu_hang(hang, mac_dinh)
    rt.ghi_csv(p, cot, [[r.get(c, "") for c in cot] for r in hang])


def ghi_ra(ra: Path, ky: str, kq2: dict, kq3: dict, kq4: dict) -> dict[str, str]:
    """Ghi các tệp `TEP_RA` (600). → {khoá `TEP_RA`: tên tệp ĐÃ ghi}. HD1 ⛔ áp dụng / ITL bị chặn ⇒ ⛔ ghi tệp ấy."""
    ten = {k: v.format(ky=ky) for k, v in hd.TEP_RA.items()}
    da: dict[str, str] = {}
    # ⭐ WO-463 S3: L1 toàn tập là NGỮ CẢNH ghép; tệp ra chỉ cho dòng có ngày thuộc `ky` (khoá lạ — không thuộc L1 — giữ)
    moi_khoa = {str(r.get("khoa_ghep", "")) for r in kq2.get("l1") or []}
    khoa_ky = {str(r.get("khoa_ghep", "")) for r in kq2.get("l1") or [] if a4_soat._g(r, a4_soat.CHU_NGAY)[:7] == ky}

    def cua_ky(rows):
        return [r for r in rows if str(r.get("khoa_ghep", "")) in khoa_ky or str(r.get("khoa_ghep", "")) not in moi_khoa]

    def ghi(khoa: str, tieu: list[str], hang: list[list[Any]]) -> None:
        rt.ghi_csv(ra / ten[khoa], tieu, hang)
        da[khoa] = ten[khoa]

    for khoa, nguon, mac_dinh in (("l1", cua_ky(kq2.get("l1") or []), hd.COT_KY_THUAT_L1), ("l1_nguon", cua_ky(kq2.get("l1_nguon") or []), hd.COT_KY_THUAT_L1),
                                  ("h1000", kq2.get("h1000") or [], hd.COT_H1000_CHI_TIET), ("plt", kq2.get("plt") or [], hd.COT_PLT_LIEN_KET),
                                  ("de_xuat", cua_ky(kq3.get("de_xuat") or []), hd.COT_DE_XUAT)):
        ghi_dict_csv(ra / ten[khoa], list(nguon), tuple(mac_dinh))
        os.chmod(ra / ten[khoa], 0o600)
        da[khoa] = ten[khoa]
    hc = [{c: r.get(c, "") for c in hd.COT_HANG_CHO} for r in cua_ky(list(kq2.get("hang_cho") or []) + list(kq3.get("hang_cho") or []))]
    hc += [dict(zip(hd.COT_HANG_CHO, h)) for h in kq4["hang_cho_a4"]["hang"]]
    ghi_dict_csv(ra / ten["hang_cho"], hc, hd.COT_HANG_CHO)
    os.chmod(ra / ten["hang_cho"], 0o600)
    da["hang_cho"] = ten["hang_cho"]
    if not kq4["itl_adjust"]["chan"]:
        ghi("itl_adjust", kq4["itl_adjust"]["cot"], kq4["itl_adjust"]["hang"])
        ghi("itl_adjust_nguon", kq4["itl_adjust_nguon"]["cot"], kq4["itl_adjust_nguon"]["hang"])
    if kq4["ccr"].get("cot"):
        ghi("ccr", kq4["ccr"]["cot"], kq4["ccr"]["hang"])
    ghi("bat_thuong", kq4["bat_thuong"]["cot"], kq4["bat_thuong"]["hang"])
    if kq4["hd1"].get("hang"):
        ghi("hd1", kq4["hd1"]["cot"], kq4["hd1"]["hang"])
    return da


# ───────────────────────────── lượt ─────────────────────────────
def chay(a: argparse.Namespace) -> tuple[int, dict]:
    t0 = time.monotonic()
    ra = rt.thu_muc_ngoai_repo(a.ra)
    ri_dir = rt.thu_muc_ngoai_repo(a.thu_muc, tao=False)
    tep_cfg = [Path(p) for p in (a.mapping_master, a.luat, a.tham_chieu, a.lich_su, a.doi_chieu) if p]
    truot = doc_as_is_truot(Path(a.as_is_truot), a.ky) if a.as_is_truot else None            # đọc TRƯỚC hai cửa sổ (⛔ vào A2/A3 · ⛔ mô hình)
    may_cho = {"127.0.0.1", "::1", "localhost"} | ({"openrouter.ai"} if a.that else set())
    b: dict[str, Any] = {"ky": a.ky, "che_do": "THẬT" if a.that else "GIẢ", "do": [], "canh_bao": [], "ghi_nhan": [],
                         "luc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    nk: list = []
    ncc3 = ncc4 = None
    mo_hinh_lam = (MA_MO_HINH[a.mo_hinh],) if a.that else ()
    mo_hinh_a4 = MA_MO_HINH[chon_mo_hinh_a4(a.mo_hinh)] if a.that else None
    if a.that:
        ncc3 = dung_ncc_that(a.mo_hinh, MA_MO_HINH[a.mo_hinh], a.tran_usd, nk)
        ncc4 = dung_ncc_that(chon_mo_hinh_a4(a.mo_hinh), mo_hinh_a4, a.tran_usd, nk)
    # ── cửa sổ ①: A2 · A3 ──
    tc_mac_dinh = tham_chieu_tu_fixture() if not a.tham_chieu else None
    if tc_mac_dinh is not None:
        b["ghi_nhan"].append("danh mục A4-09/A4-15 lấy từ ảnh cấu hình `tests/fixture/cau_hinh/` (⛔ `--tham-chieu`)")
    xet1 = crt.cho_phep(tep_cfg, [ra, ri_dir])
    with crt.CanhDoc() as canh1:
        ri, b["tep_ri"], do, cb = doc_ri(ri_dir)
        b["do"] += do
        b["canh_bao"] += cb
        if b["do"]:
            b["canh1"] = crt.phan_loai_doc(canh1, xet1, may_cho)
            return KET_THOAT["DO_DAU_VAO"], b
        mm = doc_mapping(Path(a.mapping_master))
        luat = doc_json(Path(a.luat), "--luat") if a.luat else []
        kb = khoa_bam()
        if luat and not kb:
            raise LoiChay4A(f"có luật mà ⛔ có `{hd.BIEN_KHOA_BAM}` — ⛔ băm đặc trưng (A3-03)")
        a1 = doc_json(Path(a.doi_chieu), "--doi-chieu") if a.doi_chieu else None
        lich_su = doc_json(Path(a.lich_su), "--lich-su") if a.lich_su else []
        tc = doc_tham_chieu(Path(a.tham_chieu)) if a.tham_chieu else tc_mac_dinh
        kq2 = nap_a2()(ri, mm, a.ky)
        kq3 = nap_a3()(kq2, luat, kb, ncc3)
    b["canh1"] = crt.phan_loai_doc(canh1, xet1, may_cho)
    # ── cửa sổ ②: A4 (+ ĐÚNG MỘT tệp đáp án HD1) ──
    xet2 = crt.cho_phep(tep_cfg + ([Path(a.dap_an_hd1)] if a.dap_an_hd1 else []), [ra, ri_dir])
    with crt.CanhDoc() as canh2:
        dap_an = doc_dap_an_hd1(Path(a.dap_an_hd1), a.ky) if a.dap_an_hd1 else None
        dc1, gn = dung_doi_chieu_a1(ri, a1)
        b["ghi_nhan"] += gn
        kq4 = a4_soat.soat(dc1, kq2, kq3, ncc4, ky=a.ky, lich_su=lich_su, tham_chieu=tc, dap_an_hd1=dap_an,
                           khac_as_is={a4_soat.MA_TRUOT: truot[0]} if truot else None, as_is_truot_mong=truot[1] if truot else None,
                           mo_hinh_a4=mo_hinh_a4, mo_hinh_lam=mo_hinh_lam)
        b["da_ghi"] = ghi_ra(ra, a.ky, kq2, kq3, kq4)
    b["canh2"] = crt.phan_loai_doc(canh2, xet2, may_cho)
    b["kq4"], b["dem_ri"] = kq4, {h: len(v) for h, v in sorted(ri.items())}
    b["giay"] = time.monotonic() - t0
    if a.that:
        from fls.agent import mo_hinh as mh
        b["chi_phi"] = mh.tong_nhat_ky(nk) if nk else {"so_goi": 0, "token_vao": 0, "token_ra": 0, "chi_phi_usd": 0}
        if nk:
            import chay_agent_voi as cav
            p = cav.ghi_nhat_ky({"a4": ncc4, "a3": ncc3}, f"chay_4a_{a.ky}", tm=ra)
            if p:
                os.chmod(p, 0o600)
    if kq4["ket"] != "DAT":
        b["do"].append(f"A4 ĐỎ: {len(kq4['chua_do'])} phép ⛔ đo được · "
                       f"{sum(1 for x in kq4['bat_thuong']['hang'] if x[1] == 'DO' and x[6] not in ('DA_SUA', 'HANG_CHO'))} bất thường ĐỎ còn mở")
    for ten, c in (("canh1", b["canh1"]), ("canh2", b["canh2"])):
        if c["vi_pham"]:
            b["do"].append(f"CÁCH LY ({ten}): {len(c['vi_pham'])} tệp đọc ngoài danh sách cho phép")
        if c["mang_vi_pham"]:
            b["do"].append(f"CÁCH LY ({ten}): mạng ngoài danh sách {c['mang_vi_pham']}")
    return (KET_THOAT["DAT"] if not b["do"] else KET_THOAT["DO"]), b


def bao_cao_cuoi(b: dict) -> str:
    """BAO_CAO = trang của A4 + phần chuỗi · cách ly (chỉ số đếm)."""
    kq4 = b["kq4"]
    van = kq4["bao_cao"].rstrip("\n").split("\n")
    van[2] = f"**KẾT: {'ĐẠT' if not b['do'] else 'ĐỎ'}** · mô hình **{b['che_do']}**"
    h = ["", "## 6 · Chuỗi · cách ly", "",
         f"- họ vào (số dòng RI): {json.dumps(b['dem_ri'], ensure_ascii=False, sort_keys=True)}"]
    if b["canh_bao"]:
        h += [f"- cảnh báo ({len(b['canh_bao'])}): " + " · ".join(b["canh_bao"])]
    if b["ghi_nhan"]:
        h += [f"- ghi nhận: " + " · ".join(b["ghi_nhan"])]
    for ten in ("canh1", "canh2"):
        c = b[ten]
        h.append(f"- cách ly {'①' if ten == 'canh1' else '②'}: tệp mở **{c['so_tep']}** · VI PHẠM **{len(c['vi_pham'])}** · mạng VI PHẠM {c['mang_vi_pham']}")
    h.append(f"- tệp ra: {', '.join(sorted(b['da_ghi'].values()))}")
    h.append(f"- thời gian **{b['giay']:.1f} s**")
    if "chi_phi" in b:
        cp = b["chi_phi"]
        h.append(f"- token vào/ra {cp['token_vao']}/{cp['token_ra']} · {cp['so_goi']} lời gọi · USD ước {cp['chi_phi_usd']}")
    for x in b["do"]:
        h.append(f"- ĐỎ: {x}")
    return "\n".join(van + h) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="chay_4a.py")
    ap.add_argument("--thu-muc", required=True, help="thư mục CSV RI (tiêu đề = `hop_dong_4a.RI_*`)")
    ap.add_argument("--ky", required=True, help="kỳ YYYY-MM")
    ap.add_argument("--ra", required=True, help="thư mục ra NGOÀI repo (tạo 700)")
    ap.add_argument("--mapping-master", required=True, help="`{Source: LE}` — JSON hoặc CSV (`Bank Sheet`, `LE`)")
    ap.add_argument("--luat", help="JSON danh sách rule (khoá `hop_dong_4a.KHOA_LUAT`); vắng ⇒ không rule")
    ap.add_argument("--tham-chieu", help="JSON `{ven, cdt1, cach_tinh, hd_can_phan_bo}` (A4-09 · A4-15) ĐÈ ảnh cấu hình trong repo; vắng cả hai ⇒ hai phép ĐỎ `chưa đo được`")
    ap.add_argument("--lich-su", help="JSON quyết định NGƯỜI `[{khoa_ghep, khoi, loai:'manual', gia_tri}]`")
    ap.add_argument("--doi-chieu", help="JSON `{họ: doi_chieu}` của A1 (phía gốc của A4-01); vắng ⇒ gốc := RI")
    ap.add_argument("--dap-an-hd1", help="ảnh đáp án HD1 (`tests/fixture/itl_ledge_adjustment_song_*.json`) — nạp SAU A2/A3 (A4-12)")
    ap.add_argument("--as-is-truot", help="JSON `{ky, n, khoa_ghep}` — dòng AS-IS trượt đo trên sổ RAW SỐNG (`do_a2_voi_raw --ghi-as-is-truot`); vắng ⇒ A4-12 `chưa đo` (ĐỎ)")
    ap.add_argument("--that", action="store_true", help="API THẬT qua OpenRouter; cần `--mo-hinh`")
    ap.add_argument("--mo-hinh", choices=sorted(crt.SLUG_MO_HINH), help="mô hình agent LÀM (A2/A3); A4 dùng mô hình KHÁC")
    ap.add_argument("--tran-usd", type=float, default=crt.TRAN_USD_LO, help=f"trần USD cả lượt (mặc định {crt.TRAN_USD_LO})")
    a = ap.parse_args(argv)
    if a.that and not a.mo_hinh:
        print("⛔ `--that` đòi `--mo-hinh sonnet|opus`")
        return KET_THOAT["DO_DAU_VAO"]
    for ten in ("thu_muc", "ra", "mapping_master", "luat", "tham_chieu", "lich_su", "doi_chieu", "dap_an_hd1"):
        v = getattr(a, ten)
        if v:
            setattr(a, ten, str(Path(v).expanduser().resolve()))
    try:
        rt.kiem_thang(a.ky)
        ma, b = chay(a)
    except (LoiChay4A, rt.LoiRi, a4_soat.LoiA4) as e:
        print(f"⛔ {e}")
        return KET_THOAT["DO_DAU_VAO"]
    except Exception as e:  # noqa: BLE001 — CamGoiThat · ChuaDung (khoá/chốt): tên lớp, ⛔ nội dung
        if type(e).__name__ in ("CamGoiThat", "ChuaDung", "LoiChuoi"):
            print(f"⛔ {type(e).__name__}: {e}")
            return KET_THOAT["DO_DAU_VAO"]
        raise
    if "kq4" not in b:
        for x in b["do"]:
            print(f"ĐỎ: {x}")
        print("KẾT: ĐỎ")
        return ma
    ra = Path(a.ra)
    rt.ghi_600(ra / hd.TEP_RA["bao_cao"].format(ky=a.ky), bao_cao_cuoi(b))
    for ten in sorted(b["da_ghi"].values()):
        print(f"đã ghi {ten}")
    kq4 = b["kq4"]
    d = kq4["dem"]
    print(f"A4: L1 của kỳ {d['so_dong_l1']} dòng (ngữ cảnh toàn tập {d['so_dong_l1_nen']}) → ITL {d['so_dong_itl']} dòng · bất thường {len(kq4['bat_thuong']['hang'])} "
          f"(V1 tự áp {d['v1_tu_ap']} · chờ người {d['v1_cho_nguoi']} · V2 chạy lại {d['v2_dong_chay_lai']}) · "
          f"hàng chờ A4 {len(kq4['hang_cho_a4']['hang'])} · chưa đo được {len(kq4['chua_do'])}")
    for c in kq4["chua_do"]:
        print(f"CHƯA ĐO ĐƯỢC: {c}")
    for ten in ("canh1", "canh2"):
        print(f"cách ly {ten}: {b[ten]['so_tep']} tệp mở · vi phạm {len(b[ten]['vi_pham'])} · mạng vi phạm {b[ten]['mang_vi_pham']}")
    for x in b["do"]:
        print(f"ĐỎ: {x}")
    print(f"KẾT: {'ĐẠT' if ma == 0 else 'ĐỎ'}")
    return ma


if __name__ == "__main__":
    raise SystemExit(main())
