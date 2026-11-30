"""Kết quả CHẠY CHUỖI báo cáo trong kho — ghi một lần (chỉ-THÊM) · đọc lần MỚI NHẤT *(`WO-387` · AC-1)*.

⭐ Vì sao có tệp này (lời chủ 30/11 *"thao tác nạp dữ liệu và cho chạy ra báo cáo như nào?"*): "chạy chuỗi" HD2 là
   LỆNH (⛔ HTTP — ~45 s CPU · ~800 MB), kết quả tới nay vào `hd2_cong.json` TRONG container VM ⇒ web Cloud Run (ảnh
   riêng, tệp đóng băng trong ảnh) ⛔ thấy. Nay máy chạy chuỗi (Cloud Run Job `fls-staging-chuoi`) GHI vào hai bảng
   `fls_chuoi_lan` · `fls_chuoi_cong` (di trú `0029`), cửa ĐỌC lần mới nhất (`doc_bao_cao.cong_hd`).

⛔⛔ Ba luật:
  · ⛔ sửa lần cũ — chạy lại = lần MỚI (trigger + quyền `fls_ghi` chặn UPDATE/DELETE, hai lớp).
  · Một lần = MỘT giao dịch: dòng lần + mọi khối. Người đọc ⛔ bao giờ thấy lần cụt (chỉ có lần, thiếu khối).
  · Khối giữ NGUYÊN khuôn `hd2_cong.json` (mỗi gói) / `voi_so_luong.json` (`HD1`) ⇒ cửa đọc bằng CHÍNH luật đọc tệp
    (`doc_cong_hd2_dict` · `doc_cong_tep_do_dict`) — ⛔ luật thứ hai cho cùng một con số.
"""
from __future__ import annotations

import datetime as _dt
import json
import re
from dataclasses import dataclass
from typing import Any, Mapping

#: Tên khối hợp lệ: gói HD2 (`WP-C<số>[chữ thường]` — cùng mẫu `doc_bao_cao._MAU_GOI`) hoặc `HD1`.
_MAU_GOI = re.compile(r"WP-C(\d+)([a-z]*)")
GOI_HD1 = "HD1"
#: Việt Nam ⛔ có giờ mùa hè ⇒ +07:00 cố định (⛔ dựa `tzdata` — ảnh `python:slim` có thể thiếu).
GIO_VN = _dt.timezone(_dt.timedelta(hours=7), "giờ VN")
#: `noi_chay` hợp lệ — chặn ở TẦNG GHI (cả repo ⛔ có `CHECK` enum — tiền lệ `0027`).
NOI_CHAY = ("cloud_run_job", "vm", "thu")
_MA_LAN = re.compile(r"[A-Za-z0-9._:-]{1,120}")


class LanLa(ValueError):
    """Lần chạy ⛔ ghi được: tên khối lạ · khối ⛔ khớp tên · thiếu trường có tên. ⛔ ghi dòng nào."""


@dataclass(frozen=True)
class LanChuoi:
    lan_id: int
    ma_lan_chay: str
    bat_dau: _dt.datetime
    xong: _dt.datetime
    ngon_ma: str
    nguoi_chay: str
    noi_chay: str
    so_goi: int
    so_goi_dat: int
    #: khuôn `hd2_cong.json` dựng lại (WP-C2 ở cấp cao nhất, gói khác lồng theo tên); ⛔ khối HD2 nào ⇒ None
    hd2: dict | None
    #: khối `voi_so_luong.json` của lần; ⛔ có ⇒ None
    hd1: dict | None
    goi: tuple[str, ...]

    @property
    def xong_chu(self) -> str:
        """Giờ XONG theo giờ VN, đủ giây — chuỗi hiện trên F03 (Đ4: nói rõ múi)."""
        return self.xong.astimezone(GIO_VN).strftime("%Y-%m-%d %H:%M:%S") + " (giờ VN)"


def _co_bang(conn) -> bool:
    with conn.cursor() as cur:
        cur.execute("SELECT to_regclass('fls_chuoi_lan') IS NOT NULL AND to_regclass('fls_chuoi_cong') IS NOT NULL")
        return bool(cur.fetchone()[0])


def _cot_khoi(goi: str, khoi: Mapping[str, Any]) -> tuple[bool | None, int | None, int | None, int | None, str]:
    """`(dat, tong_o, khop, fx_chan, ly_do)` của một khối — chỉ để LỌC/ĐẾM bằng SQL; cửa đọc `khoi`."""
    if goi == GOI_HD1:
        from fls.repo.doc_bao_cao import doc_cong_tep_do_dict
        hd1 = doc_cong_tep_do_dict(dict(khoi))[1]               # [FINAL, HD1_THANG] — cổng theo kỳ là cổng HD1
        return hd1.dat, None, None, None, (hd1.ly_do if hd1.dat is not True else "")
    so = lambda k: khoi.get(k) if type(khoi.get(k)) is int else None   # noqa: E731
    dat = khoi.get("dat")
    ly = [x for x in (khoi.get("ly_do") or []) if isinstance(x, str)]
    return (dat if type(dat) is bool else None), so("tong_o"), so("khop"), so("fx_chan"), (ly[0] if ly else "")


def ghi_lan(conn, *, ma_lan_chay: str, bat_dau: _dt.datetime, xong: _dt.datetime, ngon_ma: str,
            nguoi_chay: str, noi_chay: str, khoi: Mapping[str, Mapping[str, Any]]) -> int:
    """Ghi MỘT lần chạy chuỗi ⇒ `lan_id`. ⛔ hợp lệ ⇒ `LanLa`, 0 dòng. Một giao dịch (lần + mọi khối)."""
    if not _MA_LAN.fullmatch(ma_lan_chay or ""):
        raise LanLa(f"ma_lan_chay {ma_lan_chay!r} ⛔ hợp lệ ([A-Za-z0-9._:-], ≤ 120)")
    for k, v in (("ngon_ma", ngon_ma), ("nguoi_chay", nguoi_chay)):
        if not isinstance(v, str) or not v.strip():
            raise LanLa(f"`{k}` rỗng — số ⛔ có nguồn gốc ⇒ ⛔ ghi")
    if noi_chay not in NOI_CHAY:
        raise LanLa(f"noi_chay {noi_chay!r} ∉ {NOI_CHAY}")
    if bat_dau.tzinfo is None or xong.tzinfo is None or xong < bat_dau:
        raise LanLa("bat_dau/xong phải có múi giờ và xong ≥ bat_dau")
    if not khoi:
        raise LanLa("0 khối ⇒ ⛔ ghi một lần rỗng (Đ3: tập rỗng là kết quả, ⛔ nền)")
    dong = []
    for g, b in khoi.items():
        if g != GOI_HD1 and not _MAU_GOI.fullmatch(g):
            raise LanLa(f"tên khối {g!r} ⛔ phải gói `WP-C…` hay `HD1`")
        if not isinstance(b, Mapping):
            raise LanLa(f"khối {g} kiểu {type(b).__name__} ⛔ phải đối tượng")
        if g != GOI_HD1 and b.get("goi") != g:
            raise LanLa(f"khối {g}: `goi` = {b.get('goi')!r} ⛔ khớp tên")
        dong.append((g, *_cot_khoi(g, b), dict(b)))
    # ⛔ `psycopg.types.json.Jsonb`: kéo `psycopg` vào đồ thị `fls.api → fls.repo` ⇒ phá hợp đồng `.importlinter` 1
    #   (tiền lệ `cau_hinh_repo.py:322`) ⇒ chuỗi JSON + `::jsonb`.
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "INSERT INTO fls_chuoi_lan (ma_lan_chay, bat_dau, xong, ngon_ma, nguoi_chay, noi_chay, so_goi, so_goi_dat)"
            " VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING lan_id",
            (ma_lan_chay, bat_dau, xong, ngon_ma, nguoi_chay, noi_chay, len(dong),
             sum(1 for d in dong if d[1] is True)))
        lan_id = cur.fetchone()[0]
        for g, dat, tong_o, khop, fx, ly, b in dong:
            cur.execute(
                "INSERT INTO fls_chuoi_cong (lan_id, goi, dat, tong_o, khop, fx_chan, ly_do, khoi)"
                " VALUES (%s,%s,%s,%s,%s,%s,%s,%s::jsonb)",
                (lan_id, g, dat, tong_o, khop, fx, ly, json.dumps(b, ensure_ascii=False)))
    return lan_id


def _dung_hd2(khoi: dict[str, dict]) -> dict | None:
    """Khuôn `hd2_cong.json` (`do_hd2._ghi_cong`): `WP-C2` ở cấp CAO NHẤT, gói khác là khoá lồng tên gói."""
    hd2 = {g: b for g, b in khoi.items() if g != GOI_HD1}
    if not hd2:
        return None
    goc = dict(hd2.pop("WP-C2", {}))
    return {**goc, **hd2}


def doc_lan_moi_nhat(conn) -> LanChuoi | None:
    """Lần chạy chuỗi MỚI NHẤT (`xong` lớn nhất; hoà ⇒ `lan_id` lớn nhất). Bảng chưa có (kho chưa di trú `0029`) hay
    0 lần ⇒ `None` — người gọi đọc tệp đóng băng, NÓI THẲNG nhãn ấy."""
    if not _co_bang(conn):
        return None
    with conn.cursor() as cur:
        cur.execute("SELECT lan_id, ma_lan_chay, bat_dau, xong, ngon_ma, nguoi_chay, noi_chay, so_goi, so_goi_dat"
                    " FROM fls_chuoi_lan ORDER BY xong DESC, lan_id DESC LIMIT 1")
        r = cur.fetchone()
        if r is None:
            return None
        cur.execute("SELECT goi, khoi FROM fls_chuoi_cong WHERE lan_id = %s ORDER BY goi", (r[0],))
        khoi = {g: k for g, k in cur.fetchall()}
    return LanChuoi(*r, hd2=_dung_hd2(khoi), hd1=khoi.get(GOI_HD1), goi=tuple(sorted(khoi)))


def dem_lan(conn) -> int:
    """Số lần chạy trong kho (0 khi bảng chưa có)."""
    if not _co_bang(conn):
        return 0
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM fls_chuoi_lan")
        return int(cur.fetchone()[0])
