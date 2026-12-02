# -*- coding: utf-8 -*-
"""Sinh BỘ TỆP GỐC (trước chuẩn hoá) + bản ánh xạ viết tay → `tests/fixture/csv_goc/` — `WO-415` (lát 02/12 · làn A).

    python tools/sinh_csv_goc.py                 # ghi/ghi đè `tests/fixture/csv_goc/`
    python tools/sinh_csv_goc.py --ra /tmp/x     # ghi nơi khác (bài so sha256 dùng cách này)

⛔ MỌI GIÁ TRỊ LÀ TỔNG HỢP — ⛔ một byte dữ liệu thật · ⛔ tên người · ⛔ số TK. TIÊU ĐỀ là chữ ĐÃ ĐO: khuôn của
`P100 ▸ Bank Transactions` = `fls.adapters.sao_ke.KHUON_RA` (⛔ khai lại ở đây — nhập từ đó). Số tiền lấy vòng từ `SO_MAU`
(đủ dạng `1,234,567.89` · nghìn một dấu `100,000` · phần lẻ); ngày sinh bằng số học (⛔ `random` · ⛔ giờ).

⭐ TẤT ĐỊNH: sinh 2 lần (kể cả `PYTHONHASHSEED` khác) ⇒ cùng sha256 — bài `test_sinh_lai_hai_lan_…` canh. Đổi mã sinh ⇒ chạy
lại script rồi COMMIT tệp (bài so với bản đã commit).

BỐ CỤC (mỗi tệp một MỤC ĐÍCH; tên tệp nói khiếm khuyết nếu có):
  bank_transactions_sd1.csv        (a) tiêu đề = `KHUON_RA`; Debit/Credit TÁCH ⇒ SD-1; ngày D/M (có ngày > 12); 1 dòng RỖNG HẲN
  bank_transactions_sd4.csv        (b) CÙNG khuôn (a), cột Credit ÂM ⇒ SD-4
  mot_cot_co_dau_sd5.csv           (c) một cột `Amount` có dấu ⇒ SD-5; 2 hàng đệm trên tiêu đề; ngày ISO; có `(1,500)` âm kế toán
  bank_khuon_doi.csv               (e) khuôn (a) mà ĐỔI CHỖ Debit⇄Credit · THIẾU `Source` · THÊM `Branch` ⇒ KHUON_MOI + cột khác
  bank_hang_phu_phia_tren.csv      (f) xuất Sheets: hàng GHI CHÚ ≥ 3 ô chữ + hàng "Từ ngày" TRÊN tiêu đề thật (heuristic hàng-đầu chọn nhầm)
  bank_duoi_cot_rong.csv           (g) xuất Sheets: 3 ô RỖNG ở ĐUÔI mọi hàng (vân tay ⛔ đổi)
  loi_tieu_de_la.csv               (d) 10 hàng đầu ⛔ có hàng nào ≥ 3 ô chữ + hàng sau có số/ngày ⇒ R-ANHXA-01
  loi_ngay_ngoai_dang.csv          (d) khuôn (a), ĐÚNG 2 ô ngày ngoài 7 dạng ⇒ R-ANHXA-08 (cột `Transaction date` · 2 ô)
  loi_sd5_x_bang_0.csv             (d) khuôn (c), ĐÚNG 2 ô `Amount` = 0 ⇒ R-ANHXA-08 (SD-5 x = 0)
  anh_xa/bank_sd1.json · bank_sd4.json · mot_cot_sd5.json   bản ánh xạ K1 VIẾT TAY (`nguon_de_xuat: "nguoi"`, `DA_DUYET`)
  anh_xa/bang_tra.json             bảng tra `TK_NGUON` (Source → Tài khoản) cho TỆP (c) (phép TRA) — đưa vào `chuan_hoa(..., bang_tra=…)`
  (a)(b)(e): `Source` theo hình `a | MÃ_tên_hậu tố` ⇒ `Tài khoản` = CHON nguyên Source · `Mã TK` = TRICH `TK_TU_SOURCE` · `Sổ` = HANG 112 (4A1, A1-04; bản v2)
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import unicodedata
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

from fls.adapters.sao_ke import (I_CO, I_MA, I_MOTA, I_NGAY, I_NO, I_TE, I_XUAT_XU, KHUON_RA)  # noqa: E402  (tiêu đề ĐO — MỘT chỗ;
#   ⛔ chép chữ `Reference number` + nhãn tiền tệ ở đây: bài `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` quét tools/ ⇒ lấy theo CHỈ SỐ)
from fls.nap_csv.khuon_anh_xa import PHIEN_BAN_LUOC_DO  # noqa: E402

THU_MUC_MAC_DINH = GOC / "tests" / "fixture" / "csv_goc"
SO_DONG = 24                            # số dòng dữ liệu của (a) · (b) (không kể dòng rỗng hẳn)
DONG_RONG_A = 10                        # chỉ số (0-based) trong các bản ghi dữ liệu của (a) nơi chèn dòng RỖNG HẲN
SO_MAU = ("100,000", "1,234,567.89", "2,500,000", "75,300.50", "310,000", "9,876,543.21",
          "450,000", "1,000,000", "66,666.66", "820,000.5", "12,345,678", "5,000")
NGUON = ("SRC-A", "SRC-B", "SRC-C")     # mã nguồn tổng hợp ⇒ TRA (tệp (c))
#: `Source` của (a)(b)(e) theo HÌNH đo ở `Bank Transactions` — `<nhãn> | <MÃ>_<tên>_<hậu tố>` — để phép `TRICH` `TK_TU_SOURCE` bắt MÃ.
NGUON_BANK = ("a | SYN001_aaa aaa_aaaaaaaaa", "a | SYN002_bbb bbb_bbbbbbbbb", "a | SYN003_ccc ccc_ccccccccc")
BANG_TRA = {"TK_NGUON": {"SRC-A": "1121.01", "SRC-B": "1121.02", "SRC-C": "1121.03"}}   # Tài khoản: mã tổng hợp (có ở mẫu N0)
TD_C = (KHUON_RA[I_NGAY], KHUON_RA[I_MOTA], KHUON_RA[I_TE], "Amount", KHUON_RA[I_MA], KHUON_RA[I_XUAT_XU])
TD_E = (KHUON_RA[I_NGAY], KHUON_RA[I_MOTA], KHUON_RA[I_TE], KHUON_RA[I_CO], KHUON_RA[I_NO], KHUON_RA[I_MA], "Branch",
        KHUON_RA[7], KHUON_RA[8], KHUON_RA[9])


def _ngay_dm(i: int) -> str:            # i = 0.. ⇒ `01/09/2026` … `24/09/2026` (≥ 13 ⇒ bằng chứng D/M)
    return f"{1 + i % 28:02d}/09/2026"


def _csv(tieu_de: list[str], dong: list[list[str]], dem: list[list[str]] | None = None, phan_cach: str = ",") -> bytes:
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n", delimiter=phan_cach)
    for h in dem or []:
        w.writerow(h)
    w.writerow(tieu_de)
    for d in dong:
        w.writerow(d)
    return b.getvalue().encode("utf-8")


def _dong_bank(i: int, *, am_co: bool, co_ve: tuple[str, str] = ("Debit", "Credit")) -> list[str]:
    """Dòng theo `KHUON_RA`: chẵn ⇒ chỉ Debit · lẻ ⇒ chỉ Credit · i % 5 = 4 ⇒ cả hai trống (không tiền)."""
    tien = SO_MAU[i % len(SO_MAU)]
    no = tien if i % 2 == 0 and i % 5 != 4 else ""
    co = ("-" + tien if am_co else tien) if i % 2 == 1 and i % 5 != 4 else ""
    return [_ngay_dm(i), f"giao dịch giả {i + 1:04d}", "VND", no, co, f"FAKE-REF-{i + 1:04d}", NGUON_BANK[i % 3], str(i + 1),
            "OK" if i % 4 == 0 else "", ""]


def sinh_a() -> bytes:
    dong = [_dong_bank(i, am_co=False) for i in range(SO_DONG)]
    dong.insert(DONG_RONG_A, [""] * len(KHUON_RA))
    return _csv(list(KHUON_RA), dong)


def sinh_b() -> bytes:
    return _csv(list(KHUON_RA), [_dong_bank(i, am_co=True) for i in range(SO_DONG)])


def _dong_c(i: int) -> list[str]:
    tien = SO_MAU[i % len(SO_MAU)]
    x = {0: tien, 1: "-" + tien, 2: "", 3: "(" + tien + ")"}[i % 4]     # dương · âm · rỗng · âm kế toán
    return [f"2026-09-{1 + i % 28:02d}", f"giao dịch giả {i + 1:04d}", "VND", x, f"FAKE-REF-{i + 1:04d}", NGUON[i % 3]]


def sinh_c() -> bytes:
    dem = [["Báo cáo giả dòng 1"], ["Kỳ 2026-09 · tổng hợp · không phải số thật"]]
    return _csv(list(TD_C), [_dong_c(i) for i in range(16)], dem=dem)


def sinh_e() -> bytes:
    dong = []
    for i in range(6):
        d = _dong_bank(i, am_co=False)
        # (Transaction date, Description, Currency, Credit, Debit, Reference number, Branch, Num, Check trùng, ",")
        dong.append([d[0], d[1], d[2], d[4], d[3], d[5], f"CN-{i % 2 + 1}", d[7], d[8], ""])
    return _csv(list(TD_E), dong)


def sinh_hang_phu() -> bytes:
    """(f) mô phỏng XUẤT SHEETS: MỘT hàng ghi chú có ≥ 3 ô chữ nằm TRÊN tiêu đề thật, hàng liền sau nó có NGÀY (ô "Từ ngày"), rồi mới
    tiêu đề `KHUON_RA` (10 ô chữ) và dữ liệu. Heuristic "hàng ĐẦU ≥ 3 chữ + hàng sau có ngày" chọn nhầm hàng ghi chú."""
    n = len(KHUON_RA)
    dem = [["Sao kê ngân hàng", "Chi nhánh tổng hợp", "Ghi chú"] + [""] * (n - 3),
           ["01/09/2026"] + [""] * (n - 1)]
    return _csv(list(KHUON_RA), [_dong_bank(i, am_co=False) for i in range(8)], dem=dem)


def sinh_duoi_rong() -> bytes:
    """(g) mô phỏng XUẤT SHEETS: mọi hàng (kể cả tiêu đề) mang 3 ô RỖNG ở ĐUÔI — vân tay phải ⛔ đổi."""
    th = list(KHUON_RA) + ["", "", ""]
    return _csv(th, [_dong_bank(i, am_co=False) + ["", "", ""] for i in range(8)])


def sinh_loi_tieu_de_la() -> bytes:
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(["Báo cáo giả — không có hàng tiêu đề"])
    w.writerow(["Kỳ", "2026-09"])                     # 2 ô chữ (< 3)
    for i in range(14):                               # toàn số/ngày ⇒ 0 ô chữ
        w.writerow([f"2026-09-{1 + i:02d}", f"{1000 * (i + 1)}", f"{250 * (i + 1)}", f"{i + 1}"])
    return b.getvalue().encode("utf-8")


def sinh_loi_ngay() -> bytes:
    dong = [_dong_bank(i, am_co=False) for i in range(SO_DONG)]
    dong[3][0] = "ngày 5 tháng 9"
    dong[17][0] = "Sep 5th"
    return _csv(list(KHUON_RA), dong)


def sinh_loi_x0() -> bytes:
    dong = [_dong_c(i) for i in range(16)]
    dong[0][3] = "0"
    dong[5][3] = "0.00"
    return _csv(list(TD_C), dong, dem=[["Báo cáo giả dòng 1"], ["Kỳ 2026-09 · tổng hợp · không phải số thật"]])


def van_tay_khuon(ten: list[str]) -> str:
    """sha256 của tên cột (NFC · casefold · đúng thứ tự) — cùng công thức `fls/nap_csv/nhan_khuon.van_tay_khuon`."""
    import hashlib
    chuan = [" ".join(unicodedata.normalize("NFC", t or "").split()).casefold() for t in ten]
    return hashlib.sha256(json.dumps(chuan, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def _cot(ri: str, phep: str, **kw) -> dict:
    return {"ri": ri, "phep": phep, **kw}


def _ban(td: tuple[str, ...], hang: int, cot: list[dict], quy_tac: str, bo: list[str], **tien) -> dict:
    """Bản ánh xạ v2 (4A1): `dang_so_tien` = dạng số ĐÃ DUYỆT của các cột tiền khai bằng quy tắc dấu (cả 2 sổ gốc locale en_US ⇒ `US`)."""
    nguon_tien = [tien.get(k) for k in (("cot_tien_co_dau",) if quy_tac == "SD-5" else ("cot_no", "cot_co"))]
    return {
        "phien_ban_luoc_do": PHIEN_BAN_LUOC_DO, "ho": "bank", "hang_tieu_de": hang,
        "van_tay_khuon": van_tay_khuon(list(td)), "ten_cot_goc": list(td), "cot": cot, "quy_tac_dau": quy_tac,
        "cot_no": tien.get("cot_no"), "cot_co": tien.get("cot_co"), "cot_tien_co_dau": tien.get("cot_tien_co_dau"),
        "bo": bo, "ly_do": {"PS Nợ": "viết tay — quy tắc dấu " + quy_tac, "PS Có": "viết tay — quy tắc dấu " + quy_tac},
        "do_tin": {}, "nguon_de_xuat": "nguoi", "dang_so_tien": {c: "US" for c in nguon_tien if c},
    }


def ban_a(quy_tac: str = "SD-1") -> dict:
    cot = [
        _cot("Ngày chứng từ", "NGAY", goc=KHUON_RA[I_NGAY], thu_tu="DM"),
        _cot("Số chứng từ", "CHON", goc=KHUON_RA[I_MA]),
        _cot("Diễn giải", "CHON", goc=KHUON_RA[I_MOTA]),
        _cot("Đơn vị tiền tệ", "CHON", goc=KHUON_RA[I_TE]),
        _cot("Tài khoản", "CHON", goc=KHUON_RA[I_XUAT_XU]),                       # A1-04: Tài khoản = NGUYÊN chuỗi Source
        _cot("Mã TK", "TRICH", goc=KHUON_RA[I_XUAT_XU], mau="TK_TU_SOURCE"),      # A1-04: REGEX chỉ vào Mã TK
        _cot("Sổ", "HANG", gia_tri="112"),
        _cot("Num", "CHON", goc="Num"),
    ]
    return _ban(KHUON_RA, 1, cot, quy_tac, [KHUON_RA[7], KHUON_RA[8], KHUON_RA[9]], cot_no=KHUON_RA[I_NO], cot_co=KHUON_RA[I_CO])


def ban_c() -> dict:
    cot = [
        _cot("Ngày chứng từ", "NGAY", goc=KHUON_RA[I_NGAY], thu_tu="YMD"),
        _cot("Số chứng từ", "CHON", goc=KHUON_RA[I_MA]),
        _cot("Diễn giải", "CHON", goc=KHUON_RA[I_MOTA]),
        _cot("Đơn vị tiền tệ", "CHON", goc=KHUON_RA[I_TE]),
        _cot("Tài khoản", "CHON", goc=KHUON_RA[I_XUAT_XU]),                       # R1-02: Tài khoản = NGUYÊN Source (⛔ TRA — phép TRA có bài riêng)
        _cot("Sổ", "HANG", gia_tri="112"),
    ]
    return _ban(TD_C, 3, cot, "SD-5", [], cot_tien_co_dau="Amount")


def _json(x: object) -> bytes:
    return (json.dumps(x, ensure_ascii=False, indent=2, sort_keys=False) + "\n").encode("utf-8")


def sinh_tat_ca() -> dict[str, bytes]:
    """{đường tương đối: nội dung} — ⛔ ghi đĩa ở đây (bài so bộ nhớ ↔ đĩa)."""
    return {
        "bank_transactions_sd1.csv": sinh_a(),
        "bank_transactions_sd4.csv": sinh_b(),
        "mot_cot_co_dau_sd5.csv": sinh_c(),
        "bank_khuon_doi.csv": sinh_e(),
        "bank_hang_phu_phia_tren.csv": sinh_hang_phu(),
        "bank_duoi_cot_rong.csv": sinh_duoi_rong(),
        "loi_tieu_de_la.csv": sinh_loi_tieu_de_la(),
        "loi_ngay_ngoai_dang.csv": sinh_loi_ngay(),
        "loi_sd5_x_bang_0.csv": sinh_loi_x0(),
        "anh_xa/bank_sd1.json": _json(ban_a("SD-1")),
        "anh_xa/bank_sd4.json": _json(ban_a("SD-4")),
        "anh_xa/mot_cot_sd5.json": _json(ban_c()),
        "anh_xa/bang_tra.json": _json(BANG_TRA),
    }


def ghi(thu_muc: Path) -> list[Path]:
    ra = []
    for ten, nd in sinh_tat_ca().items():
        p = thu_muc / ten
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(nd)
        ra.append(p)
    return ra


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ra", type=Path, default=THU_MUC_MAC_DINH)
    a = ap.parse_args(argv)
    for p in ghi(a.ra):
        print(f"ghi {p.relative_to(a.ra)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
