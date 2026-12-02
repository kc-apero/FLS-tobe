# -*- coding: utf-8 -*-
"""Kho RULE của Agent 3 — chỉ-THÊM trên kho config có sẵn, bảng `IX.LUAT:<khối>` *(`WO-449` làn 4A3 · A3-01 · rules v2 §5)*.

⭐ Vì sao có tệp này: rule mồ côi (`ĐIỀU KIỆN ⇒ NHÃN`, 447 ứng viên của `WO-443`) phải sống ở KHO — người DUYỆT từng rule trên màn A3
   (A3-06, D3), Job đọc rule `DA_DUYET` lúc chạy (A3-04 ②), và A3-07 HẠ rule khi đo lại thấy sai. Cùng khuôn `lo_repo.luu_ban_anh_xa`:
   ⛔ bảng mới (quyết chủ D6) — dùng CHÍNH `cau_hinh_repo.nap` (khoá tư vấn · phiên bản tăng · checksum · chỉ-thêm).

⛔⛔ Năm luật:
  · CHỈ-THÊM (C-03 · INV-I08): duyệt · từ chối · hạ = MỘT BẢN GHI MỚI. Bản MỚI NHẤT của mỗi `ma` quyết định; một `TU_CHOI` đến SAU
    một `DA_DUYET` thu hồi nó — kho ⛔ có đường xoá.
  · MỖI KHỐI MỘT `bang` (`IX.LUAT:hd` …). Mỗi phiên bản của `bang` mang CÁC rule vừa đổi (⛔ cả khối): `khoa = ma`, `gia_tri` = rule.
    Đọc = bản mới nhất của từng `ma`. (Nạp 197 rule + một lần duyệt = 2 phiên bản, ⛔ chép 197 dòng mỗi lần bấm.)
  · `luc` do MÁY đặt (cột `fls_cau_hinh_ban.luc`), ⛔ người gọi truyền vào được — `doc_luat` điền từ đó, bản lưu ⛔ mang `luc`.
  · `actor` ĐẾN TỪ NGƯỜI GỌI, ⛔ mặc định, ⛔ rỗng. Kể cả `ha` (A3-07 chạy bằng mã ⇒ `actor="a3.do_lai"`, vẫn có tên).
  · Nút Duyệt CHỈ cho rule ĐỦ ĐIỀU KIỆN (A3-06 · QC-1 · D3): `khop_hoc = ho_tro_hoc ≥ 5` VÀ `ho_tro_giu ≥ 1` VÀ `khop_giu = ho_tro_giu`.
    ⛔ tin nhãn `ket` của công cụ khai thác — kho TÍNH LẠI từ số đo. `ho_tro_giu = 0` ⇒ CHƯA KIỂM ĐƯỢC (Đ3), ⛔ coi là đạt.
⭐ KHỐI: 7 khối của hợp đồng `hop_dong_4a.KHOI_4A` + `KHOI_LUAT_THEM` (`plt` · `h1000`) — A3-09: rule nhóm/vendor của KT2 và rule
   bank⇒loại lương của KT3 cũng cần chỗ ở. Quyết orchestrator 02/12: khai Ở HỢP ĐỒNG, một chỗ.
⛔ `psycopg` ⛔ import ở đây (`.importlinter` 1): `conn` truyền vào.
"""
from __future__ import annotations

import copy
import re
from typing import Any, Mapping, Sequence

from fls.agent import hop_dong_4a as H
from fls.repo import cau_hinh_repo as chc

TIEN_TO_BANG = H.TIEN_TO_BANG_LUAT
KHOI_LUAT = tuple(H.KHOI_4A) + tuple(H.KHOI_LUAT_THEM)
KET_LUAT = ("DU_DIEU_KIEN", "CHUA_KIEM_DUOC", "TRUOT")
#: Khoá phụ được phép đi kèm 16 khoá hợp đồng — `phu` = số đo/nhãn phụ của công cụ khai thác (`dich` · `nhan_bam` · …).
KHOA_PHU = ("phu",)
#: Khoá TÙY CHỌN ở đỉnh rule: `bam_kiem` = `bam("FLS-KIEM-BAM")` của khoá đã băm các điều kiện `h:` của rule (4A3-R1-01) —
#: `a3_luat.de_xuat` so nó với khoá chạy; lệch/thiếu ⇒ ĐỎ `R-A3-KHOA-BAM`. Rule không băm ⛔ cần.
KHOA_TUY_CHON = KHOA_PHU + (H.KHOA_LUAT_BAM_KIEM,)
_RE_BAM_KIEM = re.compile(r"h:[0-9a-f]{10}")
_SO = ("ho_tro_hoc", "khop_hoc", "ho_tro_giu", "khop_giu", "ho_tro_them", "khop_them")
#: Khoá quản trị — `luc` do máy đặt ⇒ ⛔ nhận từ người gọi (bỏ khi lưu); `ly_do_ha` chỉ do `ha` đặt.
_KHOA_LUU_BO = ("luc",)


#: Quyết định của NGƯỜI trên đề xuất (A3-05): `IX.CAHOC:<yyyymm>` — GIẢ ĐỊNH 4A3 (kho config có sẵn). Khối quyết = 7 khối + 4 khối ngoài 7 mà A3 ghi ra.
TIEN_TO_BANG_QUYET = "IX.CAHOC:"
QUYET = ("NHAN", "SUA", "BO")
KHOI_QUYET = tuple(H.KHOI_4A) + ("ghep_pm", "plt_nhom", "plt_vendor", "h1000_loai")
QUYET_TOI_DA = 2000                     # ô mỗi lần gọi — ⛔ vượt ⇒ LuatLa (một lần bấm "cả trang" ≤ trang)
GIA_TRI_TOI_DA = 120
_MA_KY = re.compile(r"\d{4}(0[1-9]|1[0-2])")


class LuatLa(ValueError):
    """Đầu vào ⛔ ghi được. Thông điệp NÊU TÊN trường sai; ⛔ ghi dòng nào."""


class KhongCoLuat(LookupError):
    """`ma` rule ⛔ có trong kho — cửa dịch 404."""


class KhongDuDieuKien(LuatLa):
    """Nút Duyệt ⛔ cho rule chưa đủ điều kiện (A3-06) — kèm số đo để màn nói rõ vì sao."""


def _actor(actor: Any) -> str:
    if not isinstance(actor, str) or not actor.strip():
        raise LuatLa("⛔ thiếu `actor` — duyệt/nạp/hạ rule là HÀNH VI CÓ TÊN; một bản ghi ⛔ ai đứng tên thì ⛔ ai giải thích được")
    return actor.strip()


def _so(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def du_dieu_kien(r: Mapping[str, Any]) -> bool:
    """QC-1 · D3 — TÍNH LẠI từ số đo, ⛔ tin `ket`."""
    return (r["ho_tro_hoc"] >= H.NGUONG_HO_TRO_HOC and r["khop_hoc"] == r["ho_tro_hoc"]
            and r["ho_tro_giu"] >= H.NGUONG_HO_TRO_GIU and r["khop_giu"] == r["ho_tro_giu"])


def kiem_luat(r: Any) -> list[str]:
    """Danh sách LỖI HÌNH của một rule *(rỗng = hợp lệ)*. ⛔ kiểm ngữ nghĩa điều kiện — đó là việc của `a3_luat`."""
    if not isinstance(r, Mapping):
        return ["rule phải là một đối tượng JSON"]
    loi: list[str] = []
    thieu = [k for k in H.KHOA_LUAT if k not in r]
    if thieu:
        loi.append(f"thiếu khoá hợp đồng {thieu}")
    la = sorted(set(r) - set(H.KHOA_LUAT) - set(KHOA_TUY_CHON))
    if la:
        loi.append(f"khoá lạ {la}")
    if thieu:
        return loi
    if not isinstance(r["ma"], str) or not r["ma"].strip():
        loi.append("ma rỗng")
    if not _so(r["phien_ban"]) or r["phien_ban"] < 1:
        loi.append("phien_ban phải số nguyên ≥ 1")
    if r["khoi"] not in KHOI_LUAT:
        loi.append(f"khoi={r['khoi']!r} ⛔ thuộc {list(KHOI_LUAT)}")
    dk = r["dieu_kien"]
    if not isinstance(dk, list) or not dk:
        loi.append("dieu_kien phải là danh sách KHÔNG rỗng")
    else:
        for i, x in enumerate(dk):
            if not (isinstance(x, Mapping) and set(x) == {"dac_trung", "gia_tri"}
                    and isinstance(x["dac_trung"], str) and x["dac_trung"].strip()
                    and isinstance(x["gia_tri"], str) and x["gia_tri"].strip()):
                loi.append(f"dieu_kien[{i}] phải {{dac_trung, gia_tri}} chuỗi không rỗng")
    if not isinstance(r["nhan"], str) or not r["nhan"].strip():
        loi.append("nhan rỗng")
    for k in _SO:
        if not _so(r[k]):
            loi.append(f"{k} phải số nguyên ≥ 0")
    if all(_so(r[k]) for k in _SO):
        for a, b in (("khop_hoc", "ho_tro_hoc"), ("khop_giu", "ho_tro_giu"), ("khop_them", "ho_tro_them")):
            if r[a] > r[b]:
                loi.append(f"{a}={r[a]} > {b}={r[b]} (khớp ⛔ vượt hỗ trợ)")
    if r["ket"] not in KET_LUAT:
        loi.append(f"ket={r['ket']!r} ⛔ thuộc {list(KET_LUAT)}")
    if r["trang_thai"] not in H.TRANG_THAI_LUAT:
        loi.append(f"trang_thai={r['trang_thai']!r} ⛔ thuộc {list(H.TRANG_THAI_LUAT)}")
    if not isinstance(r["nguon"], str) or not r["nguon"].strip():
        loi.append("nguon rỗng")
    if r["nguoi_duyet"] is not None and not isinstance(r["nguoi_duyet"], str):
        loi.append("nguoi_duyet phải chuỗi hoặc null")
    if "phu" in r and not isinstance(r["phu"], Mapping):
        loi.append("phu phải đối tượng")
    bk = r.get(H.KHOA_LUAT_BAM_KIEM)
    if H.KHOA_LUAT_BAM_KIEM in r and not (isinstance(bk, str) and _RE_BAM_KIEM.fullmatch(bk)):
        loi.append(f"{H.KHOA_LUAT_BAM_KIEM} phải dạng h:<10 hex thường> (giá trị ⛔ chép vào thông điệp)")
    return loi


def _bang(khoi: str) -> str:
    return TIEN_TO_BANG + khoi


def _khoa_dinh_danh(r: Mapping[str, Any]) -> tuple:
    """Danh tính rule = khối · nhãn · TẬP điều kiện (⛔ thứ tự, ⛔ số đo — số đo đổi theo tháng, danh tính thì ⛔)."""
    return (r["khoi"], r["nhan"], tuple(sorted((x["dac_trung"], x["gia_tri"]) for x in r["dieu_kien"])))


def _doc_moi_nhat(conn, khoi: str | None = None, ma: Sequence[str] | None = None) -> dict[tuple[str, str], dict[str, Any]]:
    """`{(khối, ma): rule}` — bản MỚI NHẤT của mỗi rule, kèm `luc` · `ghi_boi` từ bản ghi kho."""
    khoi_ds = list(KHOI_LUAT) if khoi is None else [khoi]
    cau = "WHERE b.bang = ANY(%s)"
    tham: list[Any] = [[_bang(k) for k in khoi_ds]]
    if ma is not None:
        cau += " AND d.khoa = ANY(%s)"
        tham.append(list(ma))
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT ON (b.bang, d.khoa) b.bang, d.khoa, d.gia_tri, b.luc, b.actor "
            "FROM fls_cau_hinh_ban b JOIN fls_cau_hinh_dong d ON d.ban_id = b.ban_id " + cau +
            " ORDER BY b.bang, d.khoa, b.phien_ban DESC", tham)
        ra: dict[tuple[str, str], dict[str, Any]] = {}
        for bang, khoa, gt, luc, actor in cur.fetchall():
            r = dict(gt)
            r["luc"], r["ghi_boi"] = luc, actor
            ra[(bang[len(TIEN_TO_BANG):], khoa)] = r
    return ra


def luu_luat(conn, luat: Sequence[Mapping[str, Any]], *, actor: str) -> dict[str, int]:
    """Nạp rule MỚI ở `DE_XUAT` ⇒ `{moi, bo_qua}`. ĐỦ cả lô hoặc ⛔ ghi gì (kiểm TRƯỚC khi chạm kho; một giao dịch).

    · `ma` đã có CÙNG danh tính (khối · nhãn · điều kiện) ⇒ BỎ QUA (nạp lại ⛔ ghi đè duyệt của người, ⛔ đổi số đo cũ).
    · `ma` đã có KHÁC danh tính ⇒ `LuatLa` — đổi điều kiện/nhãn là MỘT RULE KHÁC, phải mang `ma` khác.
    · `trang_thai` ⇒ CHỈ `DE_XUAT`; duyệt là việc của người qua `duyet`."""
    actor = _actor(actor)
    ds = list(luat)
    loi: list[str] = []
    for i, r in enumerate(ds):
        le = kiem_luat(r)
        if not le and r["trang_thai"] != "DE_XUAT":
            le = [f"trang_thai={r['trang_thai']!r}: nạp mới chỉ ở DE_XUAT — duyệt là việc của người (`duyet`)"]
        loi += [f"[{i}] {x}" for x in le]
    if loi:
        raise LuatLa("lô rule ⛔ hợp lệ: " + "; ".join(loi))
    ma_khoi = [(r["khoi"], r["ma"]) for r in ds]
    trung = sorted({m for m in ma_khoi if ma_khoi.count(m) >= 2})
    if trung:
        raise LuatLa(f"mã rule trùng trong một lô: {trung}")
    co = _doc_moi_nhat(conn, None, [r["ma"] for r in ds]) if ds else {}
    moi: dict[str, list[tuple[str, Any]]] = {}
    bo_qua = 0
    for r in ds:
        cu = co.get((r["khoi"], r["ma"]))
        if cu is not None:
            if _khoa_dinh_danh(cu) != _khoa_dinh_danh(r):
                raise LuatLa(f"rule {r['ma']!r} đã có ở khối {r['khoi']!r} với điều kiện/nhãn KHÁC — đổi điều kiện là rule khác, đặt `ma` khác")
            bo_qua += 1
            continue
        luu = {k: copy.deepcopy(v) for k, v in r.items() if k not in _KHOA_LUU_BO}
        moi.setdefault(r["khoi"], []).append((r["ma"], luu))
    with conn.transaction():
        for khoi, cap in sorted(moi.items()):
            chc.nap(conn, _bang(khoi), cap, nguon="luat_repo.luu_luat", actor=actor)
    return {"moi": sum(len(v) for v in moi.values()), "bo_qua": bo_qua}


def doc_luat(conn, khoi: str | None = None, trang_thai: str | None = None) -> list[dict[str, Any]]:
    """Rule ở bản MỚI NHẤT, xếp theo `ma`. Mỗi rule đủ 16 khoá hợp đồng (`luc` = lúc ghi bản mới nhất, do máy) + `ghi_boi`."""
    if khoi is not None and khoi not in KHOI_LUAT:
        raise LuatLa(f"khoi={khoi!r} ⛔ thuộc {list(KHOI_LUAT)}")
    if trang_thai is not None and trang_thai not in H.TRANG_THAI_LUAT:
        raise LuatLa(f"trang_thai={trang_thai!r} ⛔ thuộc {list(H.TRANG_THAI_LUAT)}")
    ra = list(_doc_moi_nhat(conn, khoi).values())
    if trang_thai is not None:
        ra = [r for r in ra if r["trang_thai"] == trang_thai]
    return sorted(ra, key=lambda r: (r["ma"], r["khoi"]))


def _tim(conn, ma: str) -> dict[str, Any]:
    ds = [r for (k, m), r in _doc_moi_nhat(conn, None, [ma]).items() if m == ma]
    if not ds:
        raise KhongCoLuat(f"⛔ không có rule ma={ma!r}")
    return ds[0]


def _them_ban(conn, cu: Mapping[str, Any], sua: Mapping[str, Any], nguon: str, actor: str) -> None:
    moi = {k: copy.deepcopy(v) for k, v in cu.items() if k not in _KHOA_LUU_BO + ("ghi_boi",)}
    moi.update(sua)
    moi["phien_ban"] = int(cu["phien_ban"]) + 1
    chc.nap(conn, _bang(cu["khoi"]), [(cu["ma"], moi)], nguon=nguon, actor=actor)


def duyet(conn, ma: str, actor: str) -> None:
    """`DE_XUAT`/`TU_CHOI` ⇒ `DA_DUYET` — CHỈ khi rule đủ điều kiện (tính lại từ số đo). Ghi `nguoi_duyet = actor`."""
    actor = _actor(actor)
    cu = _tim(conn, ma)
    if cu["trang_thai"] == "DA_DUYET":
        raise LuatLa(f"rule {ma!r} đã DA_DUYET — ⛔ duyệt lại (⛔ bản ghi thừa)")
    if not du_dieu_kien(cu):
        raise KhongDuDieuKien(
            f"rule {ma!r} chưa đủ điều kiện duyệt: HỌC {cu['khop_hoc']}/{cu['ho_tro_hoc']} (cần 100% và ≥ {H.NGUONG_HO_TRO_HOC}) · "
            f"GIỮ {cu['khop_giu']}/{cu['ho_tro_giu']} (cần 100% và ≥ {H.NGUONG_HO_TRO_GIU}; 0 dòng = CHƯA KIỂM ĐƯỢC, ⛔ coi là đạt)")
    _them_ban(conn, cu, {"trang_thai": "DA_DUYET", "nguoi_duyet": actor, "ly_do_ha": None}, "luat_repo.duyet", actor)


def tu_choi(conn, ma: str, actor: str) -> None:
    """`DE_XUAT`/`DA_DUYET` ⇒ `TU_CHOI` (từ `DA_DUYET` = THU HỒI). `nguoi_duyet = actor` — người đứng tên quyết định."""
    actor = _actor(actor)
    cu = _tim(conn, ma)
    if cu["trang_thai"] == "TU_CHOI":
        raise LuatLa(f"rule {ma!r} đã TU_CHOI")
    _them_ban(conn, cu, {"trang_thai": "TU_CHOI", "nguoi_duyet": actor}, "luat_repo.tu_choi", actor)


def ha(conn, ma: str, ly_do: str, *, actor: str) -> None:
    """`DA_DUYET` ⇒ `DE_XUAT` (A3-07: đo lại thấy sai ≥ 1 ô). Ghi `ly_do_ha`; `nguoi_duyet` về `None` (⛔ giữ tên người đã duyệt lúc rule còn đúng)."""
    actor = _actor(actor)
    if not isinstance(ly_do, str) or not ly_do.strip():
        raise LuatLa("thiếu ly_do — hạ một rule đã duyệt phải nói vì sao (số ô sai · tháng đo)")
    cu = _tim(conn, ma)
    if cu["trang_thai"] != "DA_DUYET":
        raise LuatLa(f"rule {ma!r} đang {cu['trang_thai']}, ⛔ phải DA_DUYET mới hạ được")
    _them_ban(conn, cu, {"trang_thai": "DE_XUAT", "nguoi_duyet": None, "ly_do_ha": ly_do.strip()}, "luat_repo.ha", actor)


# ══ A3-05 · quyết định Nhận · Sửa · Bỏ (ca học) ═══════════════════════════════════════════════════════════════════
def _kiem_quyet(i: int, q: Any) -> list[str]:
    if not isinstance(q, Mapping):
        return [f"[{i}] phải đối tượng"]
    loi = []
    kg = q.get("khoa_ghep")
    if not isinstance(kg, str) or not kg.strip() or "|" in kg or any(ord(c) < 32 for c in kg):
        loi.append(f"[{i}] khoa_ghep rỗng / chứa `|` / ký tự điều khiển")
    if q.get("khoi") not in KHOI_QUYET:
        loi.append(f"[{i}] khoi={q.get('khoi')!r} ⛔ thuộc {list(KHOI_QUYET)}")
    qd, cuoi = q.get("quyet"), q.get("gia_tri_cuoi")
    if qd not in QUYET:
        loi.append(f"[{i}] quyet={qd!r} ⛔ thuộc {list(QUYET)}")
    elif qd == "BO":
        if cuoi is not None:
            loi.append(f"[{i}] quyet BO ⛔ mang gia_tri_cuoi (Bỏ = ⛔ có giá trị)")
    elif not isinstance(cuoi, str) or not cuoi.strip() or len(cuoi) > GIA_TRI_TOI_DA or any(ord(c) < 32 for c in cuoi):
        loi.append(f"[{i}] quyet {qd} đòi gia_tri_cuoi là chuỗi không rỗng ≤ {GIA_TRI_TOI_DA} ký tự, ⛔ ký tự điều khiển")
    for k in ("de_xuat", "nguon", "ma_luat"):
        if not isinstance(q.get(k, ""), str):
            loi.append(f"[{i}] {k} phải chuỗi")
    return loi


def _bang_quyet(ky: str) -> str:
    return TIEN_TO_BANG_QUYET + ky


def ghi_quyet(conn, ky: Any, quyet: Sequence[Mapping[str, Any]], *, actor: str, lo_id: int | None = None) -> dict[str, int]:
    """Ghi MỘT phiên bản `IX.CAHOC:<ky>` mang các quyết định của lần bấm (ĐỦ cả lô hoặc ⛔ ghi gì). `quyet` mỗi phần tử:
    `{khoa_ghep, khoi, quyet ∈ NHAN|SUA|BO, gia_tri_cuoi (Bỏ = None), de_xuat, nguon, ma_luat}`. Bản MỚI NHẤT của khoá quyết định (chỉ-thêm)."""
    actor = _actor(actor)
    if not isinstance(ky, str) or not _MA_KY.fullmatch(ky):
        raise LuatLa(f"ky={ky!r} ⛔ phải yyyymm (tháng 01–12), chuỗi 6 chữ số")
    ds = list(quyet)
    if not ds:
        raise LuatLa("danh sách quyết định rỗng — ⛔ ghi bản 0 ô")
    if len(ds) > QUYET_TOI_DA:
        raise LuatLa(f"quá {QUYET_TOI_DA} ô một lần ({len(ds)})")
    loi = [m for i, q in enumerate(ds) for m in _kiem_quyet(i, q)]
    if loi:
        raise LuatLa("quyết định ⛔ hợp lệ: " + "; ".join(loi))
    khoa = [f"{q['khoa_ghep']}|{q['khoi']}" for q in ds]
    trung = sorted({k for k in khoa if khoa.count(k) >= 2})
    if trung:
        raise LuatLa(f"ô trùng trong một lần gửi: {len(trung)} ô")
    cu = doc_quyet(conn, ky)
    cap = []
    for q, k in zip(ds, khoa):
        pb = int(cu.get((q["khoa_ghep"], q["khoi"]), {}).get("phien_ban", 0)) + 1
        cap.append((k, {"khoa_ghep": q["khoa_ghep"], "khoi": q["khoi"], "quyet": q["quyet"], "gia_tri_cuoi": q.get("gia_tri_cuoi"),
                        "de_xuat": q.get("de_xuat", ""), "nguon": q.get("nguon", ""), "ma_luat": q.get("ma_luat", ""),
                        "lo_id": lo_id, "phien_ban": pb}))
    chc.nap(conn, _bang_quyet(ky), cap, nguon="luat_repo.ghi_quyet", actor=actor)
    return {"ghi": len(cap)}


def doc_quyet(conn, ky: Any) -> dict[tuple[str, str], dict[str, Any]]:
    """`{(khoa_ghep, khối): quyết định mới nhất + actor + luc}` của kỳ. Kỳ chưa có quyết định ⇒ `{}` (⛔ lỗi)."""
    if not isinstance(ky, str) or not _MA_KY.fullmatch(ky):
        raise LuatLa(f"ky={ky!r} ⛔ phải yyyymm (tháng 01–12), chuỗi 6 chữ số")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT ON (d.khoa) d.gia_tri, b.actor, b.luc FROM fls_cau_hinh_ban b "
            "JOIN fls_cau_hinh_dong d ON d.ban_id = b.ban_id WHERE b.bang = %s ORDER BY d.khoa, b.phien_ban DESC",
            (_bang_quyet(ky),))
        ra: dict[tuple[str, str], dict[str, Any]] = {}
        for gt, actor, luc in cur.fetchall():
            r = dict(gt)
            r["actor"], r["luc"] = actor, luc
            ra[(r["khoa_ghep"], r["khoi"])] = r
    return ra
