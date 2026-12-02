# -*- coding: utf-8 -*-
"""GIẢ ĐÚNG CHỮ KÝ của hàm làn A · B (luật chung lát 02/12) — dùng khi nhánh làn ấy CHƯA gộp. `WO-427`.

⛔ Đây KHÔNG phải logic chuẩn hoá: chỉ đủ để bài của làn D chứng minh CLI nối đúng dây (nhận → chép/chuẩn hoá/đề xuất → chạy).
   Làn A/B gộp xong, orchestrator nối hàm THẬT bằng `chay_lo_goc.HAM` (hoặc để `nap_ham()` tự import); bài ở đây vẫn
   chạy bằng hàm giả vì chúng canh DÂY, ⛔ canh phép chuẩn hoá.

Tệp "gốc" của fixture = tệp bank mà MỌI tên cột RI bị thêm tiền tố `G:` (⛔ nhận họ bằng vân tay RI ⇒ `KHUON_MOI`/`DA_DUYET`).
Chữ ký giả (khớp bảng luật chung):
  nhan(noi_dung: bytes, ten: str, ban_da_duyet: dict[str, dict]) -> dict
  chuan_hoa(noi_dung: bytes, ban: dict, ky: str | None = None) -> tuple[str, dict]        (4A1: `ky` thêm, tuỳ chọn)
  de_xuat(noi_dung: bytes, ten: str, ky: str, ncc) -> dict
"""
from __future__ import annotations

import csv
import io
from pathlib import Path
import sys

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

import ri_thang as rt  # noqa: E402

TIEN_TO = "G:"
#: Từ vựng HỌ của bản K1 (`bank | fps | h1000 | plt`, `lo_repo.HO`) khác `khai_ho.HO` (`p100`): `ho_goi_y` dùng `khai_ho.HO`, bản lưu dùng K1.
HO_K1 = {"p100": "fps"}


def van_tay64(x) -> str:
    """sha256 64 hex — ĐÚNG hợp đồng thật (`nhan_khuon.van_tay_khuon`; `lo_repo.kiem_ban` chỉ nhận dạng này). Bản giả cũ dùng 16 hex
    (`ri_thang.van_tay`) nên KHÔNG bao giờ qua `kiem_ban` — lệch hợp đồng mà bài không thấy (Đ5)."""
    import hashlib
    import json
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _hang_dau(noi_dung: bytes) -> list[list[str]]:
    van = noi_dung.decode("utf-8-sig")
    return list(csv.reader(io.StringIO(van)))


def _tim_tieu_de_goc(rows: list[list[str]]) -> int:
    for i, r in enumerate(rows[: rt.SO_HANG_TIM_TIEU_DE]):
        if sum(1 for c in r if c.startswith(TIEN_TO)) >= 5:
            return i
    return -1


def ban_cho(van_tay: str, ho: str = "bank", hang_tieu_de: int = 3) -> dict:
    """Bản K1 (khoá = `khuon_anh_xa.KHOA_BAN`) ánh xạ `G:<tên RI>` → `<tên RI>` bằng phép CHON — để bài `--anh-xa`."""
    cot = [{"ri": c, "phep": "CHON", "goc": TIEN_TO + c, "thu_tu": None, "gia_tri": None, "bang_tra": None}
           for c in rt.LUOC_DO[ho]]
    return {"phien_ban_luoc_do": 2, "ho": HO_K1.get(ho, ho), "hang_tieu_de": hang_tieu_de, "van_tay_khuon": van_tay,
            "ten_cot_goc": [TIEN_TO + c for c in rt.LUOC_DO[ho]], "cot": cot, "quy_tac_dau": "SD-1",
            "cot_no": TIEN_TO + "PS Nợ", "cot_co": TIEN_TO + "PS Có", "cot_tien_co_dau": None, "bo": [],
            "ly_do": {c: "bản thử (GIẢ)" for c in rt.LUOC_DO[ho]}, "do_tin": 1.0, "nguon_de_xuat": "GIA",
            "dang_so_tien": {TIEN_TO + "PS Nợ": "US", TIEN_TO + "PS Có": "US"}}


def van_tay_goc(noi_dung: bytes) -> str | None:
    rows = _hang_dau(noi_dung)
    i = _tim_tieu_de_goc(rows)
    return van_tay64([c.strip() for c in rows[i]]) if i >= 0 else None


def nhan(noi_dung: bytes, ten: str, ban_da_duyet: dict[str, dict], ho: str | None = None) -> dict:
    """GIẢ đúng chữ ký THẬT sau R1-01 (4A1): `ban_da_duyet` khoá `<họ>:<vân tay>` (hoặc khoá CŨ chỉ-vân-tay); `ho` = họ chủ chọn (⛔ lọc — bản giả
    cố ý ⛔ mô phỏng luật họ: bài canh luật họ dùng `nhan` THẬT ở `tests/nap_csv/test_4a1_r1_khoa_ho.py`)."""
    rows = _hang_dau(noi_dung)
    h, luat, ho, loi = rt.nhan_ho(rows)
    if not loi:
        return {"ket": "RI_KHOP", "ho": ho, "hang_tieu_de": h + 1, "van_tay_khuon": van_tay64([c.strip() for c in rows[h]]),
                "ten_cot_goc": [c.strip() for c in rows[h]], "luat": [luat], "cot_khac": []}
    i = _tim_tieu_de_goc(rows)
    if i < 0:
        return {"ket": "DO", "ho": None, "hang_tieu_de": 0, "van_tay_khuon": "", "ten_cot_goc": [],
                "luat": ["R-ANHXA-01"], "cot_khac": []}
    vt = van_tay64([c.strip() for c in rows[i]])
    ket = "DA_DUYET" if any(k == vt or k.endswith(":" + vt) for k in ban_da_duyet) else "KHUON_MOI"
    return {"ket": ket, "ho": "bank", "hang_tieu_de": i + 1, "van_tay_khuon": vt,
            "ten_cot_goc": [c.strip() for c in rows[i]], "luat": ["R-ANHXA-02"] if ket == "KHUON_MOI" else [],
            "cot_khac": []}


def lam_chuan_hoa(ket: str = "XANH", luat: tuple[str, ...] = ()):
    """Dựng hàm `chuan_hoa` giả. `ket="DO"` ⇒ trả đối chiếu ĐỎ mang `luat` (để bài canh nhánh ĐỎ)."""
    def chuan_hoa(noi_dung: bytes, ban: dict, ky: str | None = None) -> tuple[str, dict]:
        rows = _hang_dau(noi_dung)
        i = ban["hang_tieu_de"] - 1
        td = [c.strip() for c in rows[i]]
        chi = {c: j for j, c in enumerate(td) if c}          # trùng ⇒ lần cuối (như bộ đọc RI)
        ma = {c["ri"]: chi.get(c["goc"]) for c in ban["cot"]}
        ho = ban["ho"]
        ra = io.StringIO()
        w = csv.writer(ra, lineterminator="\n")
        w.writerow(rt.LUOC_DO[ho])
        n = 0
        for r in rows[i + 1:]:
            if not any(x.strip() for x in r):
                continue
            n += 1
            w.writerow([(r[ma[c]].strip() if ma.get(c) is not None and ma[c] < len(r) else "") for c in rt.LUOC_DO[ho]])
        dc = {"ket": ket, "luat": list(luat), "so_dong_goc": n, "so_dong_ri": n, "so_dong_rong": 0, "sigma": {}}
        return ra.getvalue(), dc
    return chuan_hoa


def de_xuat(noi_dung: bytes, ten: str, ky: str, ncc, *, ho: str | None = None) -> dict:
    """Bản K1 trạng thái DE_XUAT (GIẢ tất định, `ncc=None`). `ten_cot_goc` = tiêu đề thật; ⛔ giá trị ô nào.
    `ho` (WO-431, làn B: `de_xuat(…, *, ho=None)`): có ⇒ bản BẮT BUỘC họ ấy (cột `ri` ∈ `LUOC_DO[ho]`, `ho` K1)."""
    rows = _hang_dau(noi_dung)
    i = _tim_tieu_de_goc(rows)
    vt = van_tay64([c.strip() for c in rows[i]])
    b = ban_cho(vt, ho or "bank", i + 1)
    b.update({"nguon_de_xuat": "GIA_TAT_DINH" if ncc is None else "MO_HINH"})
    return b


def goc_tu_ri_bank(hang: list[list[str]]) -> bytes:
    """Hàng của `sinh_lo_gia` cho họ bank (2 hàng đệm + tiêu đề + dữ liệu) ⇒ tệp GỐC: tiêu đề thêm tiền tố `G:`."""
    ra = io.StringIO()
    w = csv.writer(ra, lineterminator="\n")
    for j, r in enumerate(hang):
        w.writerow([TIEN_TO + c if (j == 2 and c) else c for c in r])      # hàng tiêu đề = hàng thứ 3 (SO_HANG_TREN["bank"] = 2)
    return ra.getvalue().encode("utf-8")
