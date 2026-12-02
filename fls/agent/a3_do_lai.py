# -*- coding: utf-8 -*-
"""Agent 3 — ĐO LẠI rule `DA_DUYET` sau khi người duyệt xong một tháng (A3-07) + loại dòng AUDIT = FALSE khỏi tập đo (A3-10) *(`WO-449` 4A3)*.

⭐ A3-07 (rules v2 §5): sau khi người Nhận/Sửa/Bỏ xong một tháng, ĐO LẠI mọi rule `DA_DUYET` trên nhãn mà NGƯỜI đã chốt của tháng ấy;
   sai ≥ 1 ô ⇒ HẠ về `DE_XUAT` (bản ghi mới — `fls.repo.luat_repo.ha`, việc của `tools/a3_do_lai.py`) + báo chủ. Hàm này THUẦN: nhận ca đã
   dựng sẵn, trả danh sách hạ — ⛔ biết kho (`fls.agent.*` ⛔ import `fls.repo`).
   Một CA = một ô `(khoa_ghep, khối)` mà người đã quyết:
     · `dung` = nhãn người chốt (Nhận ⇒ giá trị đề xuất; Sửa ⇒ giá trị người gõ);
     · Bỏ (người ⛔ cho nhãn đúng) ⇒ `dung = None` + `sai = [giá trị đề xuất]` — nhãn BIẾT là sai.
   Rule dự đoán `P` cho ca mà nó KHỚP: `dung` có ⇒ đúng ⇔ `P == dung`; `dung` ⛔ có ⇒ sai ⇔ `P ∈ sai`; còn lại ⇒ ⛔ đo được (đếm `khong_do_duoc`).
⭐ Đ3 (mẫu số): `ho_tro = 0` ⇒ rule `CHUA_DO_DUOC`, ⛔ hạ, ⛔ tính là đạt. Không rule nào đo được ⇒ kết quả chung `KHONG_DO_DUOC`, ⛔ `DAT`.
⭐ A3-10 (C-A3-10 · LOGIC bước 314 · script 315): dòng vùng AUDIT của `ITL Ledge` = FALSE ⇒ nhãn có thể TRƯỢT DÒNG ⇒ loại khỏi tập đo.
   ⛔ Ảnh repo ⛔ có cột AUDIT theo dòng (`itl_ledge_adjustment_song_20261123.json` chỉ giữ `R:AT`; `doi_soat_gl.json` là bảng tổng hợp theo cặp)
   ⇒ `dong_audit_false` nhận `{khoa_ghep: ô AUDIT}` do nguồn ngoài cấp. ⛔ Chưa nạp tập ⇒ `dem.audit_da_nap = False` — ⛔ đọc "0 dòng bị loại" là "đã soát AUDIT".
⛔ Riêng tư: lý do hạ chỉ mang SỐ Ô + KỲ; ⛔ giá trị nhãn · ⛔ Diễn giải · ⛔ số TK.
"""
from __future__ import annotations

import re
from typing import Any, Iterable, Mapping, Sequence

from fls.agent import a3_luat as A
from fls.agent import hop_dong_4a as H

_MA_KY = re.compile(r"\d{4}(0[1-9]|1[0-2])")


class LoiCa(ValueError):
    """Ca đo ⛔ đúng hình — nêu tên khoá sai (⛔ nội dung)."""


# ═════════════════════════════ A3-10 ═════════════════════════════
def _phan_loai_o(v: Any) -> str:
    if v is None:
        return "rong"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        t = v.strip()
        t = t.upper()
        return {"FALSE": "false", "TRUE": "true", "": "rong"}.get(t, "la")
    return "la"


def _phan_loai_dong(v: Any) -> str:
    if isinstance(v, Mapping):
        ds = {_phan_loai_o(x) for x in v.values()}
        if "false" in ds:
            return "false"
        if "true" in ds:
            return "true"
        return "rong" if ds <= {"rong"} else "la"
    return _phan_loai_o(v)


def dong_audit_false(audit: Mapping[str, Any]) -> tuple[set[str], dict[str, int]]:
    """`{khoa_ghep: ô AUDIT | {phép kiểm: ô}}` ⇒ `(tập khoa_ghep BỊ LOẠI, đếm {false, true, rong, la})`.
    `FALSE` (bool · chữ, ⛔ phân biệt hoa thường) ⇒ loại; nhiều phép kiểm: MỘT phép FALSE là loại. Ô rỗng ⇒ GIỮ + đếm `rong`; ô lạ (`#N/A`, số)
    ⇒ GIỮ + đếm `la` — ⛔ im lặng (Đ5: ⛔ đo được ⇒ nói ra). Đếm phân hoạch đủ: Σ = số dòng."""
    dem = {"false": 0, "true": 0, "rong": 0, "la": 0}
    loai: set[str] = set()
    for k, v in audit.items():
        c = _phan_loai_dong(v)
        dem[c] += 1
        if c == "false":
            loai.add(k)
    return loai, dem


# ═════════════════════════════ A3-07 ═════════════════════════════
def _kiem_ca(cas: Sequence[Mapping[str, Any]]) -> None:
    thay: set[tuple[str, str]] = set()
    for i, c in enumerate(cas):
        if not isinstance(c, Mapping):
            raise LoiCa(f"ca[{i}] phải đối tượng")
        kg = c.get("khoa_ghep")
        if not isinstance(kg, str) or not kg:
            raise LoiCa(f"ca[{i}] khoa_ghep rỗng")
        if c.get("khoi") not in H.KHOI_4A:
            raise LoiCa(f"ca[{i}] khoi={c.get('khoi')!r} ⛔ thuộc {list(H.KHOI_4A)}")
        if not isinstance(c.get("dong"), Mapping):
            raise LoiCa(f"ca[{i}] dong phải đối tượng (đặc trưng của dòng L1)")
        if c.get("dung") is not None and not isinstance(c["dung"], str):
            raise LoiCa(f"ca[{i}] dung phải chuỗi hoặc None")
        if not isinstance(c.get("sai", []), (list, tuple)) or not all(isinstance(x, str) for x in c.get("sai", [])):
            raise LoiCa(f"ca[{i}] sai phải danh sách chuỗi")
        k = (kg, c["khoi"])
        if k in thay:
            raise LoiCa(f"ca[{i}] trùng ô (khoa_ghep, khoi)")
        thay.add(k)


def do_lai_luat(cas: Sequence[Mapping[str, Any]], luat: Sequence[Mapping[str, Any]], khoa_bam: bytes, *, ky: str,
                audit_false: Iterable[str] | None = None) -> dict[str, Any]:
    """Đo lại mọi rule `DA_DUYET` trên các ca của kỳ `ky` (`yyyymm`) ⇒ `{ky, theo_luat, ha, ket, dem}`. `audit_false` = tập `khoa_ghep` bị loại (A3-10)."""
    khoa = A._khoa(khoa_bam)
    if not isinstance(ky, str) or not _MA_KY.fullmatch(ky):
        raise LoiCa(f"ky={ky!r} ⛔ phải yyyymm (tháng 01–12)")
    _kiem_ca(cas)
    loai = set(audit_false) if audit_false is not None else set()
    khoa_trong_ca = {c["khoa_ghep"] for c in cas}
    dem: dict[str, Any] = {"ca_vao": len(cas), "audit_da_nap": audit_false is not None,
                           "loai_audit_false": sum(1 for c in cas if c["khoa_ghep"] in loai),
                           "audit_khoa_khong_co_trong_ca": len(loai - khoa_trong_ca)}
    ca_do = [c for c in cas if c["khoa_ghep"] not in loai]
    dem["ca_do"] = len(ca_do)

    ds: list[A._Luat] = []
    for r in luat:
        A._kiem_luat_vao(r)
        if r["trang_thai"] == "DA_DUYET":
            ds.append(A._Luat(r, A.chuan_dieu_kien(r), str(r.get("nguon") or "")))
    ds.sort(key=lambda lu: lu.ma)

    bam_nhan: dict[str, dict[str, str]] = {k: {} for k in H.KHOI_4A}
    for c in cas:
        for v in ([c["dung"]] if c.get("dung") else []) + list(c.get("sai", [])):
            bam_nhan[c["khoi"]][A.bam(v, khoa)] = v
    dt_cache: dict[str, A.DacTrungKhop] = {}

    def dac_trung(c: Mapping[str, Any]) -> A.DacTrungKhop:
        if c["khoa_ghep"] not in dt_cache:
            dt_cache[c["khoa_ghep"]] = A.dac_trung_khop(c["dong"], khoa)
        return dt_cache[c["khoa_ghep"]]

    theo_luat = []
    ha = []
    for lu in ds:
        ho_tro = khop = sai = khong_do = khong_giai = 0
        for c in ca_do:
            if c["khoi"] != lu.r["khoi"] or not A._khop_chuan(lu.dk, lu.nguon, dac_trung(c)):
                continue
            nhan = lu.r["nhan"]
            if c["khoi"] in A.KHOI_SVC:
                du_doan = A.nhan_ky_dv(nhan, A._ngay(A._cot(c["dong"], "ngay")))
            elif isinstance(nhan, str) and nhan.startswith("h:"):
                du_doan = bam_nhan[c["khoi"]].get(nhan)
            else:
                du_doan = nhan.strip() if isinstance(nhan, str) else None
            if du_doan is None:
                khong_giai += 1
                continue
            if c.get("dung") is not None:
                ho_tro += 1
                if du_doan == c["dung"]:
                    khop += 1
                else:
                    sai += 1
            elif du_doan in c.get("sai", []):
                ho_tro += 1
                sai += 1
            else:
                khong_do += 1
        ket = "HA" if sai >= 1 else ("DUNG" if ho_tro > 0 else "CHUA_DO_DUOC")
        theo_luat.append({"ma": lu.ma, "khoi": lu.r["khoi"], "ho_tro": ho_tro, "khop": khop, "sai": sai,
                          "khong_do_duoc": khong_do, "nhan_khong_giai_duoc": khong_giai, "ket": ket})
        if ket == "HA":
            ha.append({"ma": lu.ma, "ly_do": f"đo lại kỳ {ky}: sai {sai}/{ho_tro} ô người đã chốt"})
    dem.update({"luat_da_duyet": len(ds), "luat_do_duoc": sum(1 for r in theo_luat if r["ho_tro"] > 0),
                "luat_chua_do_duoc": sum(1 for r in theo_luat if r["ho_tro"] == 0), "luat_ha": len(ha)})
    ket = "CO_HA" if ha else ("DAT" if dem["luat_do_duoc"] > 0 else "KHONG_DO_DUOC")
    return {"ky": ky, "theo_luat": theo_luat, "ha": ha, "ket": ket, "dem": dem}
