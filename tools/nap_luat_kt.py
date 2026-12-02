# -*- coding: utf-8 -*-
"""Nạp 447 rule khai thác của `WO-443` vào kho rule `IX.LUAT:<khối>` ở trạng thái `DE_XUAT` — `WO-449` 4A3 · A3-02.

    python tools/nap_luat_kt.py                                    # CHỈ ĐO: đếm theo nguồn · khối · đủ điều kiện, ⛔ ghi kho
    PG_DSN=… FLS_CHO_GHI_THAT=1 python tools/nap_luat_kt.py --ghi --nguoi-nap <tên.người>

⭐ Nguồn: `docs/ITL/02_BA/khai_thac_rule/ung_vien_kt{1,2,3}.json` (KT1 `rule` 197 · KT2 `rules` 90 · KT3 `ung_vien` 160 — đo 02/12).
   Ba công cụ khai thác ra ba hình JSON khác nhau; chỗ này ĐỔI HÌNH về 16 khoá hợp đồng `hop_dong_4a.KHOA_LUAT` + `phu`.
⛔ Điều kiện và nhãn đi vào kho NGUYÊN VĂN báo cáo (GIẢ ĐỊNH 4A3 Q4): ba công cụ đặt tên đặc trưng khác nhau (`token`/`tok`/`tu` · `dang_so`/`dang`
   · `ngay`/`ngay_trong_thang`) — chuẩn hoá tên và giá trị là việc lúc KHỚP (`fls.agent.a3_luat`), ⛔ sửa json KT.
⛔ Luật (cùng `tools/staging/nap_cau_hinh_ix.py`): GHI đòi `FLS_CHO_GHI_THAT=1` + `--nguoi-nap` (hành vi CÓ TÊN), thiếu ⇒ từ chối exit 2;
   rule ĐÃ có cùng danh tính ⇒ BỎ QUA (⛔ ghi đè duyệt của người); chỉ nạp ở `DE_XUAT` — duyệt là việc của người trên màn A3-06.
⛔ Riêng tư: rule chỉ mang tên đặc trưng, hạt giống rõ, mã cấu hình, `h:<10 hex>` — công cụ ⛔ đọc SA, ⛔ in giá trị ô.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path
from typing import Any

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))

from fls.agent import hop_dong_4a as H   # noqa: E402

THU_MUC = GOC / "docs" / "ITL" / "02_BA" / "khai_thac_rule"
BIEN_CHO_GHI = "FLS_CHO_GHI_THAT"
#: (nguồn, tệp, khoá danh sách) — `mong` 197 · 90 · 160 (đo 02/12).
NGUON = (("KT1", "ung_vien_kt1.json", "rule"), ("KT2", "ung_vien_kt2.json", "rules"), ("KT3", "ung_vien_kt3.json", "ung_vien"))
#: khoá phụ giữ lại của từng nguồn (số đo/nhãn mà 16 khoá hợp đồng ⛔ chứa).
KHOA_PHU = ("dich", "nhan_bam", "nguon_bank", "nhan_nguon", "ho_tro_giu_tat_ca", "ho_tro_them_tat_ca")


def _co_bam(g: dict[str, Any]) -> bool:
    return any(isinstance(x, dict) and str(x.get("gia_tri", "")).strip().lower().startswith("h:") for x in _dk_chuan(g))


def _dk_chuan(g: dict[str, Any]) -> list[Any]:
    """Điều kiện KT ở dạng `{dac_trung, gia_tri}` HOẶC chuỗi `đặc_trưng=giá_trị` (KT3 cũ) ⇒ danh sách `{dac_trung, gia_tri}`."""
    ra: list[Any] = []
    for x in g["dieu_kien"]:
        if isinstance(x, str) and "=" in x:
            a, b = x.split("=", 1)
            ra.append({"dac_trung": a, "gia_tri": b})
        else:
            ra.append(x)
    return ra


def _rule(nguon: str, g: dict[str, Any], bam_kiem: str) -> dict[str, Any]:
    khoi = g.get("khoi") or {"KT2": "plt", "KT3": "h1000"}[nguon]
    phu = {k: g[k] for k in KHOA_PHU if k in g}
    r = {"ma": g["ma"], "phien_ban": 1, "khoi": khoi, "dieu_kien": g["dieu_kien"], "nhan": g["nhan"],
         "ho_tro_hoc": g["ho_tro_hoc"], "khop_hoc": g["khop_hoc"], "ho_tro_giu": g["ho_tro_giu"], "khop_giu": g["khop_giu"],
         "ho_tro_them": g["ho_tro_them"], "khop_them": g["khop_them"], "ket": g["ket"],
         "trang_thai": "DE_XUAT", "nguon": nguon, "nguoi_duyet": None, "luc": None}
    if phu:
        r["phu"] = phu
    if _co_bam(g):
        r[H.KHOA_LUAT_BAM_KIEM] = bam_kiem      # 4A3-R1-01: rule băm mang `bam("FLS-KIEM-BAM")` của khoá đã băm nó
    return r


class LoiBamKiem(ValueError):
    """Ba JSON KT ⛔ cùng `bam_kiem` (hoặc thiếu) ⇒ ba phiên khai thác dùng ba khoá khác nhau — ĐỎ khi nạp."""


def doc_bam_kiem(d: dict[str, Any]) -> str | None:
    """`bam_kiem` của một JSON KT; KT3 ghi `bam_cheo` (cùng nghĩa) — chuẩn hoá một chỗ."""
    v = d.get("bam_kiem", d.get("bam_cheo"))
    return v if isinstance(v, str) and v.strip() else None


def chuyen(thu_muc: Path | str | None = None) -> list[dict[str, Any]]:
    """Ba tệp ứng viên ⇒ danh sách rule hợp đồng (xếp KT1 → KT2 → KT3, trong nguồn giữ thứ tự tệp)."""
    tm = Path(thu_muc) if thu_muc else THU_MUC
    tho = {nguon: json.loads((tm / tep).read_text(encoding="utf-8")) for nguon, tep, _ in NGUON}
    bk = {nguon: doc_bam_kiem(d) for nguon, d in tho.items()}
    if len(set(bk.values())) != 1 or None in bk.values():
        # ⛔ chép giá trị băm vào thông điệp — chỉ nói nguồn nào thiếu / có bao nhiêu giá trị khác nhau
        raise LoiBamKiem(f"ba JSON KT ⛔ cùng `bam_kiem`: thiếu ở {sorted(k for k, v in bk.items() if v is None)} · "
                         f"{len({v for v in bk.values() if v})} giá trị khác nhau — ba phiên dùng khoá khác nhau, ⛔ nạp")
    chung = next(iter(bk.values()))
    ra: list[dict[str, Any]] = []
    for nguon, _, khoa in NGUON:
        ra += [_rule(nguon, g, chung) for g in tho[nguon][khoa]]
    return ra


def nap(conn, luat: list[dict[str, Any]], *, nguoi_nap: str) -> dict[str, int]:
    from fls.repo import luat_repo as LR
    return LR.luu_luat(conn, luat, actor=nguoi_nap)


def tom_tat(luat: list[dict[str, Any]]) -> str:
    from fls.repo import luat_repo as LR
    dem_nguon = Counter(r["nguon"] for r in luat)
    dem_khoi = Counter(r["khoi"] for r in luat)
    du = Counter(r["nguon"] for r in luat if LR.du_dieu_kien(r))
    dong = [f"{len(luat)} rule (đếm: rule) · nguồn " + " · ".join(f"{k} {dem_nguon[k]}" for k in sorted(dem_nguon)),
            "theo khối (đếm: rule): " + " · ".join(f"{k} {dem_khoi[k]}" for k in LR.KHOI_LUAT if dem_khoi[k]),
            f"đủ điều kiện duyệt (tính lại từ số đo, đếm: rule) {sum(du.values())} = " + " · ".join(f"{k} {du[k]}" for k in sorted(du))]
    return "\n".join(dong)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ghi", action="store_true", help="GHI vào kho (đòi FLS_CHO_GHI_THAT=1 + --nguoi-nap)")
    ap.add_argument("--nguoi-nap", default="", help="actor của bản ghi — hành vi của NGƯỜI")
    ap.add_argument("--thu-muc", default=None, help="thư mục chứa ung_vien_kt{1,2,3}.json")
    a = ap.parse_args(argv)
    if a.ghi:
        if os.environ.get(BIEN_CHO_GHI) != "1":
            print(f"⛔ GHI đòi {BIEN_CHO_GHI}=1 (cùng cổng tools/dung_lai_so.py) — từ chối.", file=sys.stderr)
            return 2
        if not a.nguoi_nap.strip():
            print("⛔ GHI đòi --nguoi-nap <tên.người> (actor là hành vi của người).", file=sys.stderr)
            return 2
    luat = chuyen(a.thu_muc)
    print(tom_tat(luat))
    if not a.ghi:
        print("CHỈ ĐO — ⛔ ghi kho (thêm --ghi để nạp).")
        return 0
    import psycopg
    from fls.db.kho import dsn_that
    with psycopg.connect(dsn_that(), autocommit=True) as conn:
        kq = nap(conn, luat, nguoi_nap=a.nguoi_nap.strip())
    print(f"ĐÃ GHI: mới {kq['moi']} · bỏ qua (đã có) {kq['bo_qua']} — trạng thái DE_XUAT; duyệt ở màn A3-06.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
