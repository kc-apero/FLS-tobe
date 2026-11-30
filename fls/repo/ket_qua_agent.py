"""ĐỌC hai sổ kết quả chạy agent (`fls_agent_vong` · `fls_agent_goi`, di trú `0028`) — `WO-383` AC-3.

⛔ GHI ở đây: đường ghi DUY NHẤT là `tools/staging/day_ket_qua_agent.py` (vai `fls_ghi`, chỉ-THÊM). Tầng cửa chỉ ĐỌC —
màn staging chạy bằng vai `fls_doc`. Hai hàm, hai tuyến `GET` (`fls/api/bang_tuyen.py`).
"""
from __future__ import annotations

from typing import Any


class KhongCo(LookupError):
    """`vong_id` ⛔ có trong sổ."""


_COT_DS = ("vong_id", "loai", "thoi_diem", "ket", "che_do", "so_goi", "usd_that", "usd_uoc", "tep_nguon", "ngon_ma",
           "actor", "luc")
GIOI_HAN_DS = 500


def ds_vong(conn) -> list[dict[str, Any]]:
    """Danh sách vòng, MỚI trước. `so_loi_goi_kho` = số dòng `fls_agent_goi` THẬT của vòng (⛔ tin `so_goi` khai)."""
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT {', '.join('v.' + c for c in _COT_DS)}, "
            "(SELECT count(*) FROM fls_agent_goi g WHERE g.vong_id = v.vong_id) AS so_loi_goi_kho "
            "FROM fls_agent_vong v ORDER BY v.thoi_diem DESC, v.vong_id DESC LIMIT %s", (GIOI_HAN_DS,))
        ten = [d.name for d in cur.description]
        return [dict(zip(ten, r)) for r in cur.fetchall()]


_COT_GOI = ("goi_id", "thu_tu", "tep_nhat_ky", "mo_hinh", "agent", "skill", "token_vao", "token_ra", "cache_doc",
            "cache_ghi", "giay", "usd", "nguon_usd", "stop_reason", "nha_cung_cap", "duong", "vung")


def mot_vong(conn, vong_id: int) -> dict[str, Any]:
    """Một vòng + mọi lời gọi + tổng theo mô hình / agent / skill (cộng ở KHO, ⛔ ở màn)."""
    with conn.cursor() as cur:
        cur.execute(f"SELECT {', '.join(_COT_DS)}, checksum_skill, ly_do, chi_so FROM fls_agent_vong WHERE vong_id = %s",
                    (vong_id,))
        r = cur.fetchone()
        if r is None:
            raise KhongCo(f"⛔ vòng {vong_id} ⛔ có trong sổ kết quả agent")
        v = dict(zip([d.name for d in cur.description], r))
        cur.execute(f"SELECT {', '.join(_COT_GOI)} FROM fls_agent_goi WHERE vong_id = %s "
                    "ORDER BY tep_nhat_ky, thu_tu", (vong_id,))
        ten = [d.name for d in cur.description]
        v["goi"] = [dict(zip(ten, x)) for x in cur.fetchall()]
        tong: dict[str, list[dict[str, Any]]] = {}
        for nhom in ("mo_hinh", "agent", "skill", "nguon_usd"):
            cur.execute(
                f"SELECT coalesce({nhom}, '—') AS khoa, count(*) AS so_goi, sum(token_vao) AS token_vao, "
                "sum(token_ra) AS token_ra, sum(giay) AS giay, sum(usd) AS usd FROM fls_agent_goi "
                f"WHERE vong_id = %s GROUP BY 1 ORDER BY 1", (vong_id,))
            tt = [d.name for d in cur.description]
            tong[nhom] = [dict(zip(tt, x)) for x in cur.fetchall()]
        v["tong_goi"] = tong
    return v
