# -*- coding: utf-8 -*-
"""Đo lại rule `DA_DUYET` của Agent 3 sau khi người duyệt xong một tháng — A3-07 *(`WO-449` 4A3)*.

    FLS_KHOA_BAM_HEX=… PG_DSN=… python tools/a3_do_lai.py --lo <lo_id> [--audit-false <tệp.json>]            # CHỈ ĐO, ⛔ ghi
    FLS_KHOA_BAM_HEX=… PG_DSN=… FLS_CHO_GHI_THAT=1 python tools/a3_do_lai.py --lo <lo_id> --ghi                # đo + HẠ rule sai

⭐ Việc làm (rules v2 §5 A3-07): sau khi người Nhận · Sửa · Bỏ xong một lô/tháng (`IX.CAHOC:<kỳ>`), dựng CA từ KHO — quyết định của người +
   tệp `DE_XUAT_*.csv` + `L1_*.csv` của lô (vai `ra`) — rồi `fls.agent.a3_do_lai.do_lai_luat` đo lại MỌI rule `DA_DUYET`; rule sai ≥ 1 ô ⇒
   `luat_repo.ha` (bản ghi MỚI, `DE_XUAT`, actor `a3.do_lai`, lý do chỉ mang SỐ Ô + KỲ) và in khối BÁO CHỦ (mã rule + số đếm, ⛔ giá trị).
⭐ Ca: Nhận ⇒ `dung` = giá trị đề xuất · Sửa ⇒ `dung` = giá trị người gõ · Bỏ ⇒ `dung = None`, `sai = [giá trị đề xuất]`. Chỉ 7 khối (`KHOI_4A`);
   ghép PM · PLT · H1000 là gợi ý, ⛔ đo ở đây.
⭐ A3-10: `--audit-false` = tệp JSON danh sách `khoa_ghep` có ô AUDIT = FALSE (nguồn ngoài cấp — ảnh repo ⛔ có cột AUDIT theo dòng). ⛔ cấp ⇒
   báo cáo ghi `audit_da_nap = False` — ⛔ đọc là "đã loại dòng AUDIT".
⛔ Luật: GHI đòi `FLS_CHO_GHI_THAT=1` (cùng cổng `tools/staging/nap_cau_hinh_ix.py`); khoá băm ở `FLS_KHOA_BAM_HEX` — ⛔ in khoá, ⛔ in giá trị ô.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterable

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))

from fls.agent import a3_do_lai as D          # noqa: E402
from fls.agent import a3_luat as A            # noqa: E402
from fls.agent import hop_dong_4a as H        # noqa: E402

BIEN_CHO_GHI = "FLS_CHO_GHI_THAT"
ACTOR_HA = "a3.do_lai"


class LoiDoLai(RuntimeError):
    """Việc đo ⛔ làm được — thông báo nêu TÊN thứ thiếu (⛔ giá trị)."""


def doc_audit_false(duong: Path | str) -> set[str]:
    """Tệp JSON `["khoa_ghep", …]` ⇒ tập khoá bị loại (A3-10)."""
    try:
        d = json.loads(Path(duong).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise LoiDoLai(f"tệp audit-false ⛔ đọc được ({type(e).__name__})") from None
    if not isinstance(d, list) or not all(isinstance(x, str) for x in d):
        raise LoiDoLai("tệp audit-false phải là danh sách chuỗi `khoa_ghep` (JSON)")
    return set(d)


def _tep_ra(d: dict[str, Any], mau: str) -> dict[str, Any] | None:
    ds = [t for t in d["tep"] if t["vai"] == "ra" and re.fullmatch(mau, t["ten"])]
    return max(ds, key=lambda t: t["tep_id"]) if ds else None


def _doc_csv(nd: bytes) -> tuple[list[str], list[dict[str, str]]]:
    r = csv.DictReader(io.StringIO(nd.decode("utf-8-sig")))
    return list(r.fieldnames or []), list(r)


def dung_ca(conn, lo_id: int) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Dựng ca đo của lô từ KHO ⇒ `(ca, info)`. Lỗi có tên: lô lạ · thiếu tệp `DE_XUAT` · (có quyết định mà) thiếu tệp `L1`."""
    from fls.repo import lo_repo as lor
    from fls.repo import luat_repo as lur
    try:
        d = lor.doc_lo(conn, lo_id)
    except lor.KhongCoLo:
        raise LoiDoLai(f"⛔ không có lô lo_id={lo_id}") from None
    dx = _tep_ra(d, r"DE_XUAT_[0-9-]+\.csv")
    if dx is None:
        raise LoiDoLai(f"lô {lo_id} ⛔ có tệp DE_XUAT_*.csv (vai `ra`) — Agent 3 chưa chạy")
    cot, hang = _doc_csv(lor.doc_tep(conn, dx["tep_id"], lo_id=lo_id)["noi_dung"])
    if tuple(cot) != tuple(H.COT_DE_XUAT):
        raise LoiDoLai(f"tệp {dx['ten']}: cột ⛔ đúng hợp đồng COT_DE_XUAT")
    de_xuat = {(r["khoa_ghep"], r["khoi"]): r for r in hang}
    quyet = lur.doc_quyet(conn, d["ky"])
    info = {"ky": d["ky"], "lo_id": lo_id, "so_quyet": len(quyet), "bo_khoi_ngoai_7": 0, "khong_co_trong_de_xuat": 0, "khong_co_dong_l1": 0}
    can = {k: q for k, q in quyet.items() if k[1] in H.KHOI_4A}
    info["bo_khoi_ngoai_7"] = len(quyet) - len(can)
    l1: dict[str, dict[str, str]] = {}
    if can:
        t1 = _tep_ra(d, r"L1_[0-9-]+\.csv")
        if t1 is None:
            raise LoiDoLai(f"lô {lo_id} ⛔ có tệp L1_*.csv (vai `ra`) — ⛔ có đặc trưng dòng để đo")
        c1, h1 = _doc_csv(lor.doc_tep(conn, t1["tep_id"], lo_id=lo_id)["noi_dung"])
        if "khoa_ghep" not in c1:
            raise LoiDoLai(f"tệp {t1['ten']} ⛔ có cột khoa_ghep")
        l1 = {r["khoa_ghep"]: r for r in h1}
    cas: list[dict[str, Any]] = []
    for (kg, khoi), q in sorted(can.items()):
        r = de_xuat.get((kg, khoi))
        if r is None:
            info["khong_co_trong_de_xuat"] += 1
            continue
        dong = l1.get(kg)
        if dong is None:
            info["khong_co_dong_l1"] += 1
            continue
        if q["quyet"] == "NHAN":
            dung, sai = (q.get("gia_tri_cuoi") or r["gia_tri"] or None), []
        elif q["quyet"] == "SUA":
            dung, sai = q.get("gia_tri_cuoi"), []
        else:                                                     # BO — người ⛔ cho nhãn đúng; nhãn đề xuất BIẾT là sai
            dung, sai = None, ([r["gia_tri"]] if r["gia_tri"] else [])
        cas.append({"khoa_ghep": kg, "khoi": khoi, "dong": dong, "dung": dung, "sai": sai})
    return cas, info


def chay(conn, lo_id: int, khoa_bam: bytes, *, audit_false: Iterable[str] | None = None, ghi: bool = False) -> dict[str, Any]:
    """Đo lại rule `DA_DUYET` trên lô ⇒ kết quả `do_lai_luat` + `info` + `da_ghi` + `so_ha` + `ha_loi`. `ghi=True` ⇒ HẠ rule sai (bản ghi mới)."""
    from fls.repo import luat_repo as lur
    cas, info = dung_ca(conn, lo_id)
    luat = lur.doc_luat(conn, trang_thai="DA_DUYET")
    try:
        kq = D.do_lai_luat(cas, luat, khoa_bam, ky=info["ky"], audit_false=audit_false)
    except D.LoiCa as e:
        raise LoiDoLai(f"ca ⛔ đúng hình: {e}") from None
    kq["info"] = info
    kq["so_ha"] = 0
    kq["ha_loi"] = []
    kq["da_ghi"] = False
    if ghi:
        for h in kq["ha"]:
            try:
                lur.ha(conn, h["ma"], h["ly_do"], actor=ACTOR_HA)
                kq["so_ha"] += 1
            except lur.LuatLa as e:                               # rule đã đổi trạng thái giữa lúc đo và lúc ghi
                kq["ha_loi"].append({"ma": h["ma"], "loi": type(e).__name__})
        kq["da_ghi"] = kq["so_ha"] > 0
    else:
        kq["so_ha"] = 0
    return kq


def bao_chu(kq: dict[str, Any]) -> str:
    """Khối BÁO CHỦ: mã rule + số đếm. ⛔ giá trị nhãn · ⛔ Diễn giải · ⛔ số TK."""
    d, i = kq["dem"], kq["info"]
    dong = [f"A3-07 kỳ {kq['ky']} · lô {i['lo_id']} · kết {kq['ket']}",
            f"quyết định của người {i['so_quyet']} ô (đo được {d['ca_do']} ca; loại AUDIT FALSE {d['loai_audit_false']}; "
            f"khối ngoài 7: {i['bo_khoi_ngoai_7']}; ⛔ có trong đề xuất: {i['khong_co_trong_de_xuat']}; ⛔ có dòng L1: {i['khong_co_dong_l1']})",
            f"rule DA_DUYET {d['luat_da_duyet']}: đo được {d['luat_do_duoc']} · chưa đo được {d['luat_chua_do_duoc']} · cần HẠ {d['luat_ha']}",
            "AUDIT: " + ("đã nạp tập khoá FALSE" if d["audit_da_nap"] else "CHƯA nạp tập khoá FALSE — chưa loại dòng AUDIT")]
    for x in kq["theo_luat"]:
        if x["ket"] == "HA":
            dong.append(f"  HA {x['ma']} ({x['khoi']}): sai {x['sai']}/{x['ho_tro']} ô")
    if kq.get("da_ghi"):
        dong.append(f"ĐÃ HẠ {kq['so_ha']} rule về DE_XUAT (bản ghi mới, actor {ACTOR_HA}).")
    for x in kq.get("ha_loi", []):
        dong.append(f"  ⛔ không hạ được {x['ma']} ({x['loi']}) — trạng thái đã đổi.")
    return "\n".join(dong)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lo", type=int, required=True, help="lo_id của lô đã được người duyệt đề xuất")
    ap.add_argument("--audit-false", default=None, help="tệp JSON danh sách khoa_ghep có ô AUDIT = FALSE (A3-10)")
    ap.add_argument("--ghi", action="store_true", help=f"HẠ rule sai (đòi {BIEN_CHO_GHI}=1)")
    a = ap.parse_args(argv)
    if a.ghi and os.environ.get(BIEN_CHO_GHI) != "1":
        print(f"⛔ GHI đòi {BIEN_CHO_GHI}=1 — từ chối.", file=sys.stderr)
        return 2
    try:
        khoa = A.khoa_tu_moi_truong()
    except A.LoiKhoaBam as e:
        print(f"⛔ {e}", file=sys.stderr)
        return 2
    import psycopg
    from fls.db.kho import dsn_that, noi_chi_doc
    try:
        audit = doc_audit_false(a.audit_false) if a.audit_false else None
        conn = psycopg.connect(dsn_that(), autocommit=True) if a.ghi else noi_chi_doc(dsn_that())
        with conn:
            kq = chay(conn, a.lo, khoa, audit_false=audit, ghi=a.ghi)
    except LoiDoLai as e:
        print(f"⛔ {e}", file=sys.stderr)
        return 1
    print(bao_chu(kq))
    return 0


if __name__ == "__main__":
    sys.exit(main())
