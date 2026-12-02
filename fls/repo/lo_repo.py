# -*- coding: utf-8 -*-
"""Lô tệp gốc trong kho — ghi CHỈ-THÊM · đọc lô/tệp/sự kiện · bản ánh xạ lưu vào KHO CONFIG CÓ SẴN *(`WO-423`, di trú `0030`)*.

⭐ Vì sao có tệp này (lời chủ 01/12 *"tải tệp gốc, agents đọc và đưa về RI chuẩn → ra ITL raw → Mapping"*): web staging và Cloud
   Run Job KHÔNG chung đĩa — cầu duy nhất là KHO. Một **lô** = một lần tải n tệp cho một kỳ (`fls_lo`); tệp nằm trong kho (`fls_lo_tep`,
   `bytea`); mọi bước đi của lô là MỘT DÒNG THÊM ở `fls_lo_su_kien` (trạng thái lô = dòng MỚI NHẤT). Làn D (`tools/chay_lo_goc.py`)
   đọc/ghi qua CHÍNH tệp này — ⛔ SQL thứ hai cho cùng một bảng.

⛔⛔ Bốn luật:
  · CHỈ-THÊM — mọi hàm ghi là `INSERT`; kho chặn UPDATE/DELETE/TRUNCATE (trigger `0030` + quyền `fls_ghi`, hai lớp).
  · `actor` ĐẾN TỪ NGƯỜI GỌI (cửa lấy từ thẻ/phiên Q1) — repo ⛔ đặt mặc định, ⛔ nhận chuỗi rỗng.
  · MIỀN giá trị (`vai` ∈ `VAI_TEP` · `loai` ∈ `SU_KIEN_LO` · `trang_thai` ∈ `TRANG_THAI_BAN`) chặn Ở ĐÂY, ⛔ `CHECK` ở kho
    (cả repo ⛔ có `CHECK` enum — tiền lệ `0027`); hằng lấy từ `fls/nap_csv/khuon_anh_xa.py` (hợp đồng K1–K4, ⛔ gõ lại).
  · Bản ánh xạ ⛔ BẢNG MỚI (quyết chủ D6): `fls_cau_hinh_ban`/`fls_cau_hinh_dong`, `bang = TIEN_TO_BANG_CAU_HINH + vân tay`,
    `khoa = 'ban'`, `gia_tri` = JSON K1 **có `trang_thai`**; phiên bản TĂNG qua `cau_hinh_repo.nap` (khoá tư vấn theo `bang`).
    Phiên bản MỚI NHẤT quyết định (một `TU_CHOI` đến SAU một `DA_DUYET` thu hồi nó — kho chỉ-thêm ⛔ có đường xoá).
⛔ `psycopg` ⛔ import ở đây (hợp đồng `.importlinter` 1: JSON ⇒ chuỗi `json.dumps` + `::jsonb`; `bytea` ⇒ `bytes` đi thẳng — psycopg
   tự gói).
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Mapping, Sequence

from fls.agent import hop_dong_4a as H4
from fls.nap_csv import khuon_anh_xa as K
from fls.repo import cau_hinh_repo as chc

_MA_KY = re.compile(r"(\d{4})(0[1-9]|1[0-2])")
_MA_VAN_TAY = re.compile(r"[0-9a-f]{64}")
#: Họ hợp lệ của bản ánh xạ: 7 họ của `hop_dong_4a.HO_4A` (4A1 · A1-01) + bí danh `fps` của hợp đồng K1 (`doi_chieu_tep` cũng đổi `fps → p100`).
HO = ("bank", "cash", "p100", "fps", "pe", "pi", "h1000", "plt")
#: Họ mà RI có hai cột PS Nợ / PS Có ⇒ bắt buộc có quy tắc dấu (`chuan_hoa.HO_PS`).
HO_CO_PS_NO_CO = ("bank", "cash", "h1000")
#: Họ CHỦ CHỌN khi tải/đổi (`hop_dong_4a.HO_4A`, 7 họ); `None` = "để máy đoán". ⛔ `fps` (bí danh chỉ ở bản ánh xạ).
HO_GOI_Y = H4.HO_4A
#: Sự kiện KHÔNG đổi trạng thái lô (trạng thái = sự kiện MỚI NHẤT trừ các loại này): `DOI_HO` (WO-431) chỉ là ghi chú của người.
SU_KIEN_KHONG_DOI_TRANG_THAI = ("DOI_HO",)
#: Trần tên tệp (ký tự) — `fls_lo_tep.ten`. Tên dài hơn là rác hoặc tấn công, ⛔ cắt im lặng.
TEN_TOI_DA = 255
#: Số lô tối đa một lần liệt kê (mới → cũ). Màn chỉ cần các lô gần đây.
GIOI_HAN_DS = 50


class LoLa(ValueError):
    """Đầu vào ⛔ ghi được. Thông điệp NÊU TÊN trường sai; ⛔ ghi dòng nào."""


class KhongCoLo(LookupError):
    """Lô (hoặc tệp của lô) ⛔ có — cửa dịch 404."""


class KhongCoBan(LookupError):
    """Vân tay ⛔ có bản ánh xạ nào để từ chối (cửa dịch 404 `FLS-LO-CHUA-CO-BAN`)."""


class DaTuChoi(Exception):
    """Phiên bản MỚI NHẤT của vân tay đã là `TU_CHOI` (cửa dịch 409 `FLS-LO-DA-TU-CHOI`) — ⛔ ghi thêm một bản `TU_CHOI` thừa."""


class TepTrung(Exception):
    """Cùng nội dung đã có trong CÙNG vai của CÙNG lô — mang `tep_id` đã có (cửa dịch 409, ⛔ nhân đôi)."""

    def __init__(self, tep_id: int, vai: str, sha256: str) -> None:
        super().__init__(f"tep cung noi dung da co trong lo (vai={vai}, tep_id={tep_id})")
        self.tep_id = tep_id
        self.vai = vai
        self.sha256 = sha256


# ══ kiểm đầu vào ═══════════════════════════════════════════════════════════════════════════════════════════════════
def _actor(actor: Any) -> str:
    if not isinstance(actor, str) or not actor.strip():
        raise LoLa("⛔ thiếu `actor` — tải lô / ghi sự kiện là HÀNH VI CỦA NGƯỜI, một dòng ⛔ ai đứng tên thì ⛔ ai giải thích được")
    return actor.strip()


def _ky(ky: Any) -> str:
    if not isinstance(ky, str) or not _MA_KY.fullmatch(ky):
        raise LoLa(f"ky={ky!r} ⛔ phải yyyymm (tháng 01–12), chuỗi 6 chữ số")
    return ky


def _ho_goi_y(ho: Any) -> str | None:
    if ho is None:
        return None
    if not isinstance(ho, str) or ho not in HO_GOI_Y:
        raise LoLa(f"ho_goi_y={ho!r} ⛔ thuộc {list(HO_GOI_Y)} (hoặc None = để máy đoán)")
    return ho


def _ten(ten: Any) -> str:
    """Tên tệp: CHỈ tên cuối (⛔ đường dẫn — `C:\\a\\b.csv` · `../x`), không rỗng, ≤ `TEN_TOI_DA`, ⛔ ký tự điều khiển."""
    if not isinstance(ten, str):
        raise LoLa("ten phải là chuỗi")
    if any(ord(c) < 32 or ord(c) == 127 for c in ten):
        raise LoLa("ten mang ký tự điều khiển (kể cả NUL / xuống dòng)")
    cuoi = re.split(r"[\\/]", ten.strip())[-1].strip()
    if not cuoi or cuoi in (".", ".."):
        raise LoLa("ten rỗng (sau khi bỏ đường dẫn)")
    if len(cuoi) > TEN_TOI_DA:
        raise LoLa(f"ten dài {len(cuoi)} ký tự > {TEN_TOI_DA}")
    return cuoi


def kiem_ban(ban: Any) -> list[str]:
    """Danh sách LỖI HÌNH của một bản ánh xạ K1 *(rỗng = hợp lệ)*. ⛔ kiểm Σ/ngữ nghĩa — đó là việc của `chuan_hoa` (làn A);
    ở đây chỉ chặn thứ làm kho ⛔ đọc lại được hoặc làm `van_tay` sai chỗ."""
    if not isinstance(ban, Mapping):
        return ["ban phải là một đối tượng JSON"]
    loi: list[str] = []
    thieu = [k for k in K.KHOA_BAN if k not in ban]
    if thieu:
        loi.append(f"thiếu khoá hợp đồng K1: {thieu}")
    if "trang_thai" not in ban:
        loi.append("thiếu `trang_thai`")
    elif ban["trang_thai"] not in K.TRANG_THAI_BAN:
        loi.append(f"trang_thai={ban['trang_thai']!r} ⛔ thuộc {list(K.TRANG_THAI_BAN)}")
    vt = ban.get("van_tay_khuon")
    if "van_tay_khuon" in ban and not (isinstance(vt, str) and _MA_VAN_TAY.fullmatch(vt)):
        loi.append("van_tay_khuon ⛔ phải sha256 hex thường 64 ký tự")
    if "ho" in ban and ban["ho"] not in HO:
        loi.append(f"ho={ban['ho']!r} ⛔ thuộc {list(HO)}")
    # `quy_tac_dau = None` HỢP LỆ cho họ ⛔ có cặp Nợ/Có (`p100` một cột tiền · `plt`) — làn A/B xuất `None` (đo 02/12).
    # ⛔ Chặt (orchestrator 02/12): họ CÓ cột PS Nợ/PS Có (`bank` · `h1000`) ⇒ `quy_tac_dau` BẮT BUỘC thuộc danh mục, ⛔ `None`.
    if ban.get("ho") in HO_CO_PS_NO_CO and ban.get("quy_tac_dau") not in K.QUY_TAC_DAU:
        loi.append(f"họ {ban.get('ho')!r} có PS Nợ/PS Có ⇒ quy_tac_dau={ban.get('quy_tac_dau')!r} ⛔ thuộc {sorted(K.QUY_TAC_DAU)} (R-ANHXA-09)")
    elif "quy_tac_dau" in ban and ban["quy_tac_dau"] is not None and ban["quy_tac_dau"] not in K.QUY_TAC_DAU:
        loi.append(f"quy_tac_dau={ban['quy_tac_dau']!r} ⛔ thuộc {sorted(K.QUY_TAC_DAU)} (R-ANHXA-09)")
    cot = ban.get("cot")
    if "cot" in ban:
        if not isinstance(cot, list) or not all(isinstance(c, Mapping) for c in cot):
            loi.append("cot phải là danh sách đối tượng")
        else:
            for i, c in enumerate(cot):
                la = sorted(set(c) - set(K.KHOA_COT))
                if la:
                    loi.append(f"cot[{i}] có khoá lạ {la}")
                if c.get("phep") not in K.PHEP:
                    loi.append(f"cot[{i}].phep={c.get('phep')!r} ⛔ thuộc {list(K.PHEP)} (R-ANHXA-09)")
                if not isinstance(c.get("ri"), str) or not c.get("ri"):
                    loi.append(f"cot[{i}].ri rỗng")
                if c.get("phep") == "NGAY" and c.get("thu_tu") not in K.THU_TU_NGAY:
                    loi.append(f"cot[{i}] phép NGAY mang thu_tu={c.get('thu_tu')!r} ⛔ thuộc {list(K.THU_TU_NGAY)}")
            tk = K.loi_tai_khoan_ma_tk(cot)                                   # R1-02: A1-04 ở đường LƯU/DUYỆT (⛔ chỉ ở đề xuất)
            if tk:
                loi.append(tk + " (R-ANHXA-09)")
    dt = ban.get("dang_so_tien")
    if "dang_so_tien" in ban and not (isinstance(dt, Mapping) and all(v in H4.DANG_SO for v in dt.values())):
        loi.append(f"dang_so_tien phải là {{cột gốc: {list(H4.DANG_SO)}}} (A1-05a)")
    if isinstance(cot, list):
        for i, c in enumerate(cot):
            if isinstance(c, Mapping) and "dang_so" in c and c["dang_so"] not in H4.DANG_SO:
                loi.append(f"cot[{i}].dang_so={c['dang_so']!r} ⛔ thuộc {list(H4.DANG_SO)} (A1-05a)")
    if ban.get("phien_ban_luoc_do") not in (None, K.PHIEN_BAN_LUOC_DO):
        loi.append(f"phien_ban_luoc_do={ban.get('phien_ban_luoc_do')!r} ⛔ phải {K.PHIEN_BAN_LUOC_DO} (bản lược đồ cũ phải được duyệt lại)")
    ly = ban.get("ly_do")
    if "ly_do" in ban and not (isinstance(ly, Mapping) and all(isinstance(v, str) for v in ly.values())):
        loi.append("ly_do phải là {cột RI: MỘT CÂU chuỗi} — ⛔ số (tiền ⛔ đi qua đây)")
    return loi


# ══ lô · tệp · sự kiện ═════════════════════════════════════════════════════════════════════════════════════════════
def _co_lo(cur, lo_id: int) -> None:
    cur.execute("SELECT 1 FROM fls_lo WHERE lo_id = %s", (lo_id,))
    if cur.fetchone() is None:
        raise KhongCoLo(f"⛔ không có lô lo_id={lo_id}")


def _sk(cur, lo_id: int, loai: str, actor: str, chi_tiet: Mapping[str, Any] | None) -> int:
    cur.execute(
        "INSERT INTO fls_lo_su_kien (lo_id, loai, chi_tiet, actor) VALUES (%s,%s,%s::jsonb,%s) RETURNING sk_id",
        (lo_id, loai, None if chi_tiet is None else json.dumps(chi_tiet, ensure_ascii=False), actor))
    return int(cur.fetchone()[0])


def tao_lo(conn, ky: str, *, actor: str) -> int:
    """Tạo MỘT lô cho `ky` ⇒ `lo_id`; ghi sự kiện `TAO` CÙNG giao dịch."""
    ky, actor = _ky(ky), _actor(actor)
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("INSERT INTO fls_lo (ky, actor) VALUES (%s,%s) RETURNING lo_id", (ky, actor))
        lo_id = int(cur.fetchone()[0])
        _sk(cur, lo_id, "TAO", actor, None)
    return lo_id


def them_tep(conn, lo_id: int, vai: str, ten: str, noi_dung: bytes, *, actor: str, ho_goi_y: str | None = None) -> int:
    """Thêm MỘT tệp vào lô ⇒ `tep_id` *(chữ ký CHỐT với orchestrator/làn D — ⛔ đổi)*. `sha256` + `kich_thuoc` tính TRONG hàm
    (đọc lại bằng `doc_lo`). `vai = goc` ⇒ GHI KÈM sự kiện `TAI_TEP` (CÙNG giao dịch); vai `ri`/`ra` do Job ghi — sự kiện của Job
    do Job tự thêm (`them_su_kien`). Cùng nội dung đã có trong cùng vai của lô ⇒ `TepTrung` (mang `tep_id` đã có)."""
    return them_tep_ct(conn, lo_id, vai, ten, noi_dung, actor=actor, ho_goi_y=ho_goi_y)["tep_id"]


def them_tep_ct(conn, lo_id: int, vai: str, ten: str, noi_dung: bytes, *, actor: str,
                ho_goi_y: str | None = None) -> dict[str, Any]:
    """Như `them_tep` nhưng trả `{tep_id, sha256, kich_thuoc, ten, vai}` — cho cửa API (cần sha/cỡ để trả người tải)."""
    if vai not in K.VAI_TEP:
        raise LoLa(f"vai={vai!r} ⛔ thuộc {list(K.VAI_TEP)}")
    ten, actor, ho_goi_y = _ten(ten), _actor(actor), _ho_goi_y(ho_goi_y)
    if not isinstance(noi_dung, (bytes, bytearray, memoryview)) or len(noi_dung) == 0:
        raise LoLa("noi_dung phải là bytes KHÔNG rỗng (tệp 0 byte ⛔ phải một tệp)")
    nd = bytes(noi_dung)
    sha = hashlib.sha256(nd).hexdigest()
    with conn.transaction(), conn.cursor() as cur:
        _co_lo(cur, lo_id)
        # ⛔ dựa vào lỗi UNIQUE để bắt trùng sẽ ĐỘC giao dịch (và ghi một lỗi vô nghĩa) ⇒ hỏi trước, `UNIQUE` là lớp thứ hai.
        cur.execute("SELECT tep_id FROM fls_lo_tep WHERE lo_id = %s AND vai = %s AND sha256 = %s", (lo_id, vai, sha))
        r = cur.fetchone()
        if r is not None:
            raise TepTrung(int(r[0]), vai, sha)
        cur.execute(
            "INSERT INTO fls_lo_tep (lo_id, vai, ten, sha256, kich_thuoc, noi_dung, actor) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING tep_id",
            (lo_id, vai, ten, sha, len(nd), nd, actor))
        tep_id = int(cur.fetchone()[0])
        if vai == "goc":
            _sk(cur, lo_id, "TAI_TEP", actor, {"tep_id": tep_id, "ten": ten, "sha256": sha, "kich_thuoc": len(nd), "ho_goi_y": ho_goi_y})
    return {"tep_id": tep_id, "sha256": sha, "kich_thuoc": len(nd), "ten": ten, "vai": vai}


def them_su_kien(conn, lo_id: int, loai: str, chi_tiet: Mapping[str, Any] | None, *, actor: str) -> int:
    """Thêm MỘT sự kiện vào lô ⇒ `sk_id`. `LOI` BẮT BUỘC mang `buoc` + `luat` (hợp đồng K4)."""
    if loai not in K.SU_KIEN_LO:
        raise LoLa(f"loai={loai!r} ⛔ thuộc {list(K.SU_KIEN_LO)}")
    actor = _actor(actor)
    if chi_tiet is not None and not isinstance(chi_tiet, Mapping):
        raise LoLa("chi_tiet phải là đối tượng JSON")
    if loai == "LOI":
        ct = chi_tiet or {}
        if not str(ct.get("buoc") or "").strip():
            raise LoLa("sự kiện LOI thiếu `buoc` (bước nào hỏng)")
        if not str(ct.get("luat") or "").strip():
            raise LoLa("sự kiện LOI thiếu `luat` (mã luật / mã lỗi CÓ TÊN)")
    with conn.transaction(), conn.cursor() as cur:
        _co_lo(cur, lo_id)
        return _sk(cur, lo_id, loai, actor, chi_tiet)


def _trang_thai(su_kien: Sequence[Mapping[str, Any]]) -> tuple[str | None, str | None]:
    """`(trang_thai, buoc_loi)` — dòng MỚI NHẤT. `buoc_loi` chỉ khi trạng thái là `LOI`."""
    # ⭐ WO-431: `DOI_HO` ⛔ phải trạng thái (đổi họ SAU `XONG` mà lô thành "DOI_HO" thì mất nút/hết hạn sai).
    su_kien = [x for x in su_kien if x["loai"] not in SU_KIEN_KHONG_DOI_TRANG_THAI]
    if not su_kien:
        return None, None
    cuoi = su_kien[-1]
    buoc = (cuoi.get("chi_tiet") or {}).get("buoc") if cuoi["loai"] == "LOI" else None
    return cuoi["loai"], buoc


def _ho_goi_y_tu_su_kien(sk: Sequence[Mapping[str, Any]]) -> dict[int, str | None]:
    """Gợi ý họ HIỆN HÀNH theo tệp: `TAI_TEP.ho_goi_y` rồi `DOI_HO` (theo `sk_id` — sự kiện đến SAU thắng)."""
    ho: dict[int, str | None] = {}
    for x in sorted(sk, key=lambda e: e["sk_id"]):
        ct = x["chi_tiet"] or {}
        if x["loai"] in ("TAI_TEP", "DOI_HO") and isinstance(ct.get("tep_id"), int):
            ho[ct["tep_id"]] = ct.get("ho_goi_y")
    return ho


def doc_lo(conn, lo_id: int) -> dict[str, Any]:
    """`{lo_id, ky, actor, luc, tep:[meta ⛔ nội dung], su_kien:[cũ→mới], trang_thai, buoc_loi}`. ⛔ có ⇒ `KhongCoLo`."""
    with conn.cursor() as cur:
        cur.execute("SELECT lo_id, ky, actor, luc FROM fls_lo WHERE lo_id = %s", (lo_id,))
        r = cur.fetchone()
        if r is None:
            raise KhongCoLo(f"⛔ không có lô lo_id={lo_id}")
        cur.execute("SELECT tep_id, vai, ten, sha256, kich_thuoc, actor, luc FROM fls_lo_tep "
                    "WHERE lo_id = %s ORDER BY tep_id", (lo_id,))
        tep = [{"tep_id": int(a), "vai": b, "ten": c, "sha256": d, "kich_thuoc": int(e), "actor": f, "luc": g}
               for a, b, c, d, e, f, g in cur.fetchall()]
        cur.execute("SELECT sk_id, loai, chi_tiet, actor, luc FROM fls_lo_su_kien WHERE lo_id = %s ORDER BY sk_id", (lo_id,))
        sk = [{"sk_id": int(a), "loai": b, "chi_tiet": c, "actor": d, "luc": e} for a, b, c, d, e in cur.fetchall()]
    tt, buoc = _trang_thai(sk)
    ho = _ho_goi_y_tu_su_kien(sk)
    for t in tep:
        if t["vai"] == "goc":
            t["ho_goi_y"] = ho.get(t["tep_id"])
    # ⭐ `ban_de_xuat` *(chữ ký CHỐT)*: bản MỚI NHẤT còn ở trạng thái `DE_XUAT` của mọi vân tay mà sự kiện của lô NÊU
    #   (`chi_tiet.van_tay` | `chi_tiet.van_tay_khuon` | `chi_tiet.van_tay_s[]` — Job `de_xuat` ghi `DE_XUAT_XONG` kèm vân tay).
    vts: list[str] = []
    for x in sk:
        ct = x["chi_tiet"] or {}
        for k in ("van_tay", "van_tay_khuon"):
            if isinstance(ct.get(k), str):
                vts.append(ct[k])
        for v in (ct.get("van_tay_s") or []):
            if isinstance(v, str):
                vts.append(v)
    de_xuat = [{"van_tay": khoa[-64:], "ho": K.ho_cua_ban(x["ban"]), **x} for khoa, x in sorted(_doc_moi_nhat(conn, sorted(set(vts))).items())
               if x["ban"].get("trang_thai") == "DE_XUAT"]            # R1-01: mỗi (họ, vân tay) một bản — `van_tay` giữ NGUYÊN nghĩa (chỉ vân tay) + `ho`
    return {"lo_id": int(r[0]), "ky": r[1], "actor": r[2], "luc": r[3], "tep": tep, "su_kien": sk,
            "trang_thai": tt, "buoc_loi": buoc, "ban_de_xuat": de_xuat}


def ds_lo(conn, gioi_han: int = GIOI_HAN_DS) -> list[dict[str, Any]]:
    """Các lô mới → cũ: `{lo_id, ky, actor, luc, so_tep, trang_thai}`. `gioi_han` ≤ `GIOI_HAN_DS`·10 (⛔ kéo cả kho)."""
    gioi_han = max(1, min(int(gioi_han), GIOI_HAN_DS * 10))
    with conn.cursor() as cur:
        cur.execute(
            "SELECT l.lo_id, l.ky, l.actor, l.luc, "
            "  (SELECT count(*) FROM fls_lo_tep t WHERE t.lo_id = l.lo_id AND t.vai = 'goc'), "
            "  (SELECT s.loai FROM fls_lo_su_kien s WHERE s.lo_id = l.lo_id AND s.loai <> ALL(%s) ORDER BY s.sk_id DESC LIMIT 1) "
            "FROM fls_lo l ORDER BY l.luc DESC, l.lo_id DESC LIMIT %s", (list(SU_KIEN_KHONG_DOI_TRANG_THAI), gioi_han))
        return [{"lo_id": int(a), "ky": b, "actor": c, "luc": d, "so_tep": int(e), "trang_thai": f}
                for a, b, c, d, e, f in cur.fetchall()]


def doc_tep(conn, tep_id: int, *, lo_id: int | None = None) -> dict[str, Any]:
    """Một tệp KÈM `noi_dung` (bytes) *(chữ ký CHỐT: `doc_tep(conn, tep_id)`)*. `lo_id` cho trước (cửa API) ⇒ tệp phải THUỘC lô
    ấy, tệp của lô khác ⇒ `KhongCoLo` (⛔ đọc chéo lô)."""
    with conn.cursor() as cur:
        cur.execute("SELECT tep_id, lo_id, vai, ten, sha256, kich_thuoc, noi_dung, actor, luc FROM fls_lo_tep "
                    "WHERE tep_id = %s" + ("" if lo_id is None else " AND lo_id = %s"),
                    (tep_id,) if lo_id is None else (tep_id, lo_id))
        r = cur.fetchone()
    if r is None:
        raise KhongCoLo(f"⛔ không có tệp tep_id={tep_id}" + ("" if lo_id is None else f" trong lô lo_id={lo_id}"))
    return {"tep_id": int(r[0]), "lo_id": int(r[1]), "vai": r[2], "ten": r[3], "sha256": r[4], "kich_thuoc": int(r[5]),
            "noi_dung": bytes(r[6]), "actor": r[7], "luc": r[8]}


def tep_goc_cua_lo(conn, lo_id: int) -> list[dict[str, Any]]:
    """Mọi tệp `vai = goc` của lô KÈM `noi_dung` (cũ → mới) — đầu vào của nhận khuôn / chuẩn hoá. `[]` khi lô ⛔ có tệp
    (⛔ `KhongCoLo`: lô CÓ, chỉ rỗng — Đ3, hai trường hợp khác nhau)."""
    with conn.cursor() as cur:
        _co_lo(cur, lo_id)
        cur.execute("SELECT tep_id, ten, sha256, kich_thuoc, noi_dung FROM fls_lo_tep "
                    "WHERE lo_id = %s AND vai = 'goc' ORDER BY tep_id", (lo_id,))
        return [{"tep_id": int(a), "ten": b, "sha256": c, "kich_thuoc": int(d), "noi_dung": bytes(e)}
                for a, b, c, d, e in cur.fetchall()]


# ══ bản ánh xạ ⇒ kho config có sẵn ═════════════════════════════════════════════════════════════════════════════════
def luu_ban_anh_xa(conn, ban: Mapping[str, Any], *, actor: str) -> int:
    """Ghi MỘT phiên bản mới của bản ánh xạ `ban` (đủ khoá K1 + `trang_thai`) ⇒ `phien_ban` *(int — chữ ký CHỐT)*.

    ⭐ Dùng CHÍNH `cau_hinh_repo.nap` (khoá tư vấn · phiên bản tăng · checksum · chỉ-thêm) — ⛔ luật ghi thứ hai."""
    loi = kiem_ban(ban)
    if loi:
        raise LoLa("bản ánh xạ ⛔ hợp lệ: " + "; ".join(loi))
    actor = _actor(actor)
    vt = ban["van_tay_khuon"]
    b = chc.nap(conn, K.TIEN_TO_BANG_CAU_HINH + K.khoa_ban(K.ho_cua_ban(ban), vt), [("ban", dict(ban))],      # R1-01: (HỌ, vân tay)
                nguon=f"lo_repo.luu_ban_anh_xa:{ban['trang_thai']}", actor=actor)
    return b.phien_ban


def tu_choi_ban(conn, van_tay: str, *, actor: str, ho: str | None = None) -> int:
    """WO-431 · TỪ CHỐI bản MỚI NHẤT của `van_tay` ⇒ ghi phiên bản MỚI mang `trang_thai = "TU_CHOI"` (chỉ-thêm, ⛔ xoá) ⇒ `phien_ban`.
    Nội dung = bản cũ NGUYÊN VĂN (⛔ qua `kiem_ban` — từ chối một bản lược đồ cũ vẫn phải được). `nhan` thấy `KHUON_MOI`; duyệt lại = bản mới.
    Chưa có bản ⇒ `KhongCoBan`; bản mới nhất đã là `TU_CHOI` ⇒ `DaTuChoi`.
    ⭐ R1-01: bản khoá theo (HỌ, vân tay) — `ho` chỉ định bản họ nào; vắng ⇒ họ DUY NHẤT có bản của vân tay ấy; ≥ 2 họ ⇒ `LoLa` (⛔ đoán)."""
    actor = _actor(actor)
    if not isinstance(van_tay, str) or not _MA_VAN_TAY.fullmatch(van_tay):
        raise LoLa("van_tay ⛔ phải sha256 hex thường 64 ký tự")
    co = {k_[:-65]: x for k_, x in _doc_moi_nhat(conn, None).items() if k_.endswith(":" + van_tay)}
    if ho is not None:
        ho = K.HO_TEN_CU.get(ho, ho)
        cu = co.get(ho)
    else:
        con = {h: x for h, x in co.items() if x["ban"].get("trang_thai") != "TU_CHOI"}          # ⛔ đoán: họ ĐÃ từ chối ⛔ phải đoán lại
        if len(con) > 1:
            raise LoLa(f"vân tay {van_tay[:12]}… có bản của {len(con)} họ ({', '.join(sorted(con))}) — ⛔ đoán: truyền `ho`")
        ho, cu = next(iter((con or co).items()), (None, None))
    if cu is None:
        raise KhongCoBan(f"⛔ vân tay {van_tay[:12]}… chưa có bản ánh xạ nào" + (f" (họ {ho})" if ho else ""))
    if cu["ban"].get("trang_thai") == "TU_CHOI":
        raise DaTuChoi(f"bản mới nhất của vân tay {van_tay[:12]}… (họ {ho}) đã là TU_CHOI")
    moi = {**cu["ban"], "trang_thai": "TU_CHOI"}
    return chc.nap(conn, K.TIEN_TO_BANG_CAU_HINH + K.khoa_ban(ho, van_tay), [("ban", moi)], nguon="lo_repo.tu_choi_ban:TU_CHOI", actor=actor).phien_ban


def _doc_moi_nhat(conn, van_tay: Sequence[str] | None) -> dict[str, dict[str, Any]]:
    """`{"<họ>:<vân tay>": {ban, phien_ban, actor, luc}}` — phiên bản MỚI NHẤT của mỗi (họ, vân tay) (⛔ lọc theo trạng thái ở đây).
    ⭐ R1-01: `bang` = `IX.ANHXA:<họ>:<vân tay>`; `bang` CŨ `IX.ANHXA:<vân tay>` đọc như họ của bản (⛔ có ⇒ bank); trùng khoá ⇒ bản MỚI hơn (`luc`) thắng.
    `van_tay` ≠ None ⇒ chỉ các vân tay ấy (mọi họ)."""
    tien = K.TIEN_TO_BANG_CAU_HINH
    if van_tay is not None:
        vts = [v for v in van_tay if isinstance(v, str) and _MA_VAN_TAY.fullmatch(v)]
        if not vts:
            return {}
        ten = [tien + v for v in vts] + [tien + K.khoa_ban(h, v) for v in vts for h in (*H4.HO_4A, *K.HO_TEN_CU)]
        cau, tham = ("WHERE b.bang = ANY(%s)", (ten,))
    else:
        cau, tham = ("WHERE b.bang LIKE %s", (tien.replace("_", r"\_") + "%",))
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT ON (b.bang) b.bang, b.phien_ban, b.actor, b.luc, d.gia_tri "
            "FROM fls_cau_hinh_ban b JOIN fls_cau_hinh_dong d ON d.ban_id = b.ban_id AND d.khoa = 'ban' "
            + cau + " ORDER BY b.bang, b.phien_ban DESC", tham)
        ra: dict[str, dict[str, Any]] = {}
        for bang, pb, ac, luc, gt in cur.fetchall():
            dau = bang[len(tien):]
            vt = dau[-64:]
            khoa = dau if len(dau) > 64 else K.khoa_ban(K.ho_cua_ban(gt), vt)       # bang CŨ (chỉ vân tay) ⇒ họ của bản
            if khoa in ra and ra[khoa]["luc"] >= luc:
                continue
            ra[khoa] = {"ban": gt, "phien_ban": int(pb), "actor": ac, "luc": luc}
        return ra


def ban_moi_nhat(conn, van_tay: Sequence[str]) -> dict[str, dict[str, Any]]:
    """Bản MỚI NHẤT (mọi trạng thái). Mỗi phần tử hỏi là VÂN TAY (⇒ khoá kết quả = vân tay, bản mới nhất qua MỌI họ) hoặc khoá `<họ>:<vân tay>`
    (⇒ đúng bản họ ấy, khoá kết quả = khoá hỏi); ⛔ có bản ⇒ ⛔ có khoá."""
    hoi = [v for v in van_tay if isinstance(v, str)]
    tat_ca = _doc_moi_nhat(conn, [v[-64:] for v in hoi])
    ra: dict[str, dict[str, Any]] = {}
    for v in hoi:
        if len(v) > 64:                                         # khoá `<họ>:<vân tay>`
            x = tat_ca.get(K.khoa_ban(v[:-65], v[-64:]))
        else:                                                    # chỉ vân tay ⇒ bản mới nhất qua mọi họ
            cs = [x for k_, x in tat_ca.items() if k_.endswith(":" + v)]
            x = max(cs, key=lambda y: (y["luc"], y["phien_ban"])) if cs else None
        if x is not None:
            ra[v] = x
    return ra


def ban_da_duyet(conn) -> dict[str, dict[str, Any]]:
    """`{"<họ>:<vân tay>": ban}` — chỉ (họ, vân tay) mà phiên bản MỚI NHẤT là `DA_DUYET` (đầu vào `nhan_khuon.nhan(…, ban_da_duyet)`)."""
    return {k_: x["ban"] for k_, x in _doc_moi_nhat(conn, None).items() if x["ban"].get("trang_thai") == "DA_DUYET"}


# ══ WO-431 · chọn HỌ khi tải · đổi họ ══════════════════════════════════════════════════════════════════════════════
def ho_goi_y_cua_lo(conn, lo_id: int) -> dict[int, str | None]:
    """`{tep_id: họ|None}` cho MỌI tệp `vai = goc` của lô *(chữ ký CHỐT WO-431 — làn D đọc để gọi `de_xuat(..., ho=)`)*.
    `None` = để máy đoán. Gợi ý hiện hành = `TAI_TEP` rồi `DOI_HO` mới nhất theo `sk_id`. Lô ⛔ có ⇒ `KhongCoLo`."""
    with conn.cursor() as cur:
        _co_lo(cur, lo_id)
        cur.execute("SELECT tep_id FROM fls_lo_tep WHERE lo_id = %s AND vai = 'goc' ORDER BY tep_id", (lo_id,))
        goc = [int(r[0]) for r in cur.fetchall()]
        cur.execute("SELECT sk_id, loai, chi_tiet FROM fls_lo_su_kien WHERE lo_id = %s AND loai IN ('TAI_TEP','DOI_HO') "
                    "ORDER BY sk_id", (lo_id,))
        ho = _ho_goi_y_tu_su_kien([{"sk_id": a, "loai": b, "chi_tiet": c} for a, b, c in cur.fetchall()])
    return {t: ho.get(t) for t in goc}


def doi_ho(conn, lo_id: int, tep_id: int, ho_goi_y: str | None, *, actor: str) -> int:
    """Đổi gợi ý họ của MỘT tệp gốc ⇒ `sk_id` của sự kiện `DOI_HO {tep_id, ho_goi_y}` (chỉ-thêm; ⛔ đổi trạng thái lô)."""
    ho_goi_y, actor = _ho_goi_y(ho_goi_y), _actor(actor)
    with conn.transaction(), conn.cursor() as cur:
        _co_lo(cur, lo_id)
        cur.execute("SELECT 1 FROM fls_lo_tep WHERE tep_id = %s AND lo_id = %s AND vai = 'goc'", (tep_id, lo_id))
        if cur.fetchone() is None:
            raise KhongCoLo(f"⛔ không có tệp GỐC tep_id={tep_id} trong lô lo_id={lo_id}")
        return _sk(cur, lo_id, "DOI_HO", actor, {"tep_id": tep_id, "ho_goi_y": ho_goi_y})
