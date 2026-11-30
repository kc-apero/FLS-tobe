# -*- coding: utf-8 -*-
"""Sinh MỘT LÔ 4 tệp CSV GIẢ (giá trị TỔNG HỢP, tiêu đề = CHỮ THẬT đã đo 30/11) — `WO-395` (AC-1 · AC-5).

    python tools/sinh_lo_gia.py --ra /tmp/lo_gia [--ky 2026-09] [--hat 7] [--bo-ho h1000 plt]

⛔ Mọi giá trị là chữ/số ngẫu nhiên TẤT ĐỊNH theo `--hat` (`FAKE-…`, `hd_gia_…`, `…@example.invalid`) — ⛔ một byte dữ liệu
thật. Dùng cho: lượt GIẢ của `tools/chay_ri_thang.py`, bài pytest, và khối lệnh "chạy thử" của chủ ở Cloud Shell.

⭐ Bốn tệp mang TÊN TRUNG TÍNH (`tep_1.csv` … `tep_4.csv`) và thứ tự họ bị XÁO theo `--hat` ⇒ nhận họ ĐÚNG chỉ khi đi
   bằng VÂN TAY TIÊU ĐỀ (quyết chủ 30/11 #4: ⛔ theo tên tệp). Số hàng phía TRÊN tiêu đề giữ như đo: bank 2 · FPS 1 · H1000 2 · PLT 6.
⭐ Tệp FPS có cột `Email Address` VÀ `Email cấp quản lý/ liên quan PI` mang email GIẢ — để chứng minh chúng bị bỏ.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import random
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

import ri_thang as rt  # noqa: E402

KEY7 = list(rt.KEY7)
MID4 = ["MID I DoubleCheck LE"] * 4
TD_L1 = (KEY7 + ["Loại giao dịch (Payment Type)", "ID PELine - Nội dung PE (Advance)", "ID PELine - Nội dung PE (Urgent)",
                 "ID PILine - Nội dung PI", "Pháp nhân thanh toán", "ID PMSlip", "ID PMLine", "ID PESlip", "ID PELine",
                 "ID PISlip", "ID PILine", "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Chủ dự toán *", "Status_Final",
                 "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "Mã đối tác (ID Payee)", "", "",
                 "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "File đính kèm: Hóa đơn",
                 "File đính kèm: Khác", "Ghi chú (nếu có)", "LE"] + MID4 + ["No"])
TD_H1000 = (TD_L1[:24] + ["File đính kèm: Hóa đơn", "File đính kèm: Khác", "Ghi chú (nếu có)",
                          "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ",
                          "File đính kèm: Hóa đơn", "File đính kèm: Khác", "Ghi chú (nếu có)", "LE"] + MID4)
TD_PM = ["Timestamp", "Email Address", "Loại giao dịch (Payment Type)", "ID PELine - Nội dung PE (Advance)",
         "ID PELine - Nội dung PE (Urgent)", "ID PILine - Nội dung PI", "Pháp nhân thanh toán",
         "Nội dung giao dịch nhập khi lập lệnh ở bank", "Đơn vị tiền tệ (Currency)",
         "Tổng số tiền thanh toán (Transaction Amount)", "Ngân hàng", "Chi nhánh", "Số tài khoản", "Tên tài khoản",
         "Ghi chú (nếu có)", "ID PMSlip", "ID PMLine", "ID PESlip", "ID PELine", "ID PISlip", "ID PILine",
         "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Chủ dự toán *", "Status_Final", "Reference number", "Status_Log",
         "Check trùng ID PMLine"]
TD_PLT = (["Số chứng từ", "Diễn giải", "Tài khoản", "Budget Code (HDCode)", "Chủ dự toán CFA1 (CDT1)",
           "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "Mã đối tác (ID Payee)",
           "File đính kèm: Hóa đơn", "File đính kèm: Khác", "LE", "No Transactions Per Vendor", "ITL ID",
           "Đơn vị tiền tệ", "PE Amount", "PM Amount", "PE Cash Date", "PM Cash Date"]
          + [f"{p} {k}" for p in ("CVL", "COR", "SHQ1", "CSM", "CAH", "ASA") for k in ("PE", "PM")])
SO_HANG_TREN = {"bank": 2, "p100": 1, "h1000": 2, "plt": 6}
TIEU_DE = {"bank": TD_L1, "p100": TD_PM, "h1000": TD_H1000, "plt": TD_PLT}
TK = [("1121.01", "VND"), ("1121.02", "VND"), ("1122.01", "USD")]


def _ngay_lam_viec(ky: str, rng: random.Random, n: int) -> list[dt.date]:
    dau, cuoi = rt.kiem_thang(ky)
    ngay = [dau + dt.timedelta(days=i) for i in range((cuoi - dau).days + 1)]
    ngay = [d for d in ngay if d.weekday() < 5]
    return sorted(rng.choice(ngay) for _ in range(n))


def _hang(td: list[str], gan: dict[str, str]) -> list[str]:
    """Hàng theo tiêu đề; tên TRÙNG (L1: AB·AC lần 2) ⇒ gán cho lần xuất hiện CUỐI (như bộ đọc)."""
    cuoi = {t: i for i, t in enumerate(td) if t}
    h = [""] * len(td)
    for t, v in gan.items():
        if t in cuoi:
            h[cuoi[t]] = v
    return h


def sinh_cac_ho(ky: str, hat: int = 7, so_bank: int = 60, thang_h1000: str | None = None,
                thang_plt: str | None = None) -> dict[str, list[list[str]]]:
    """→ {họ: [các hàng gồm hàng đệm phía trên + tiêu đề + dữ liệu]}. Tất định theo `hat`."""
    rng = random.Random(hat)
    out: dict[str, list[list[str]]] = {}
    ngay_bank = _ngay_lam_viec(ky, rng, so_bank)
    bank, pm = [], []
    for i, d in enumerate(ngay_bank, 1):
        tk, cur = rng.choice(TK)
        tien = rng.randrange(1, 900) * (1000 if cur == "VND" else 10)
        no, co = (tien, 0) if rng.random() < 0.5 else (0, tien)
        so_ct = f"FAKE-{i:04d}"
        co_pm = i % 2 == 0
        hd = f"hd_gia_{i % 5:02d}" if i % 3 else ""
        bank.append(_hang(TD_L1, {
            "Ngày chứng từ": d.isoformat(), "Số chứng từ": so_ct, "Diễn giải": f"giao dịch giả {i:04d}",
            "Đơn vị tiền tệ": cur, "PS Nợ": str(no) if no else "", "PS Có": str(co) if co else "", "Tài khoản": tk,
            "Loại giao dịch (Payment Type)": "PM" if co_pm else "", "ID PMLine": f"PML-{i:04d}" if co_pm else "",
            "Budget Code (HDCode)": hd, "Chủ dự toán (CDT1)": f"cdt_gia_{i % 4}" if hd else "",
            "Thời điểm bắt đầu sử dụng dịch vụ": d.isoformat(), "Thời điểm kết thúc sử dụng dịch vụ": d.isoformat(),
            "Mã đối tác (ID Payee)": f"PAYEE-{i % 7:03d}", "LE": f"LE_{'AB'[i % 2]}", "No": str(i)}))
        if co_pm:
            pm.append(_hang(TD_PM, {
                "Timestamp": f"{(d - dt.timedelta(days=rng.randrange(0, 3))).isoformat()} 09:{i % 60:02d}:00",
                "Email Address": f"fake.user{i}@example.invalid", "Loại giao dịch (Payment Type)": "PM",
                "Đơn vị tiền tệ (Currency)": cur, "Tổng số tiền thanh toán (Transaction Amount)": str(tien),
                "ID PMSlip": f"PMS-{i:04d}", "ID PMLine": f"PML-{i:04d}", "Budget Code (HDCode)": f"hd_gia_{i % 5:02d}",
                "Chủ dự toán (CDT1)": f"cdt_gia_{i % 4}", "Status_Final": "Paid", "Reference number": so_ct}))
        elif i % 5 == 0:                  # PM line KHÔNG cùng mã tham chiếu, trùng tiền · tiền tệ ⇒ ca ghép theo NỘI DUNG (A2.04)
            pm.append(_hang(TD_PM, {
                "Timestamp": f"{(d - dt.timedelta(days=1)).isoformat()} 10:{i % 60:02d}:00",
                "Email Address": f"fake.user{i}@example.invalid", "Loại giao dịch (Payment Type)": "PM",
                "Đơn vị tiền tệ (Currency)": cur, "Tổng số tiền thanh toán (Transaction Amount)": str(tien),
                "ID PMSlip": f"PMS-X{i:04d}", "ID PMLine": f"PML-X{i:04d}", "Budget Code (HDCode)": f"hd_gia_x{i % 5:02d}",
                "Chủ dự toán (CDT1)": f"cdt_gia_x{i % 4}", "Status_Final": "Paid", "Reference number": ""}))
    td_pm = TD_PM[:2] + ["Email cấp quản lý/ liên quan PI"] + TD_PM[2:]
    pm = [r[:2] + [f"fake.manager{j}@example.invalid"] + r[2:] for j, r in enumerate(pm)]
    out["bank"] = [[f"Báo cáo giả dòng {k + 1}"] + [""] * 3 for k in range(SO_HANG_TREN["bank"])] + [TD_L1] + bank
    out["p100"] = [[f"Báo cáo giả dòng {k + 1}"] for k in range(SO_HANG_TREN["p100"])] + [td_pm] + pm
    m_h = thang_h1000 or ky
    h1000 = []
    for i in range(12):
        d = dt.date.fromisoformat(m_h + "-01") + dt.timedelta(days=rng.randrange(0, 27))
        t = rng.randrange(1, 90) * 1000
        h1000.append(_hang(TD_H1000, {"Ngày chứng từ": d.isoformat(), "Số chứng từ": f"H-FAKE-{i:03d}",
                                      "Diễn giải": f"sổ lương giả {i}", "Đơn vị tiền tệ": "VND", "PS Nợ": str(t),
                                      "PS Có": "", "Tài khoản": "3341", "Budget Code (HDCode)": f"hd_gia_{i % 5:02d}",
                                      "Chủ dự toán (CDT1)": f"cdt_gia_{i % 4}", "ID PMLine": "", "LE": "LE_A"}))
    out["h1000"] = [[f"Sổ giả {k + 1}"] for k in range(SO_HANG_TREN["h1000"])] + [TD_H1000] + h1000
    m_p = thang_plt or ky
    plt = []
    for i in range(10):
        d = dt.date.fromisoformat(m_p + "-01") + dt.timedelta(days=rng.randrange(0, 27))
        plt.append(_hang(TD_PLT, {"Số chứng từ": f"P-FAKE-{i:03d}", "Diễn giải": f"nền tảng giả {i}",
                                  "Tài khoản": "1311", "Thời điểm bắt đầu sử dụng dịch vụ": d.isoformat(),
                                  "Mã đối tác (ID Payee)": f"PAYEE-{i % 7:03d}", "LE": "LE_A",
                                  "No Transactions Per Vendor": str(i + 1), "ITL ID": f"ITL-GIA-{i}",
                                  "Đơn vị tiền tệ": "USD", "PE Amount": str(100 + i), "PM Amount": str(100 + i)}))
    out["plt"] = [[f"PLT giả {k + 1}"] for k in range(SO_HANG_TREN["plt"])] + [TD_PLT] + plt
    return out


def ghi_lo(thu_muc: Path, ky: str = "2026-09", hat: int = 7, so_bank: int = 60, bo_ho: tuple[str, ...] = (),
           thang_h1000: str | None = None, thang_plt: str | None = None, xao_ten: bool = True) -> dict[str, Path]:
    """Ghi các họ KHÔNG nằm trong `bo_ho` ⇒ {họ: đường tệp}. Tên `tep_<n>.csv` (xáo theo `hat` khi `xao_ten`)."""
    d = Path(thu_muc)
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    cac = sinh_cac_ho(ky, hat, so_bank, thang_h1000, thang_plt)
    ho = [h for h in rt.HO if h not in bo_ho]
    thu_tu = list(range(1, len(ho) + 1))
    if xao_ten:
        random.Random(hat * 31 + 1).shuffle(thu_tu)
    ra: dict[str, Path] = {}
    for h, n in zip(ho, thu_tu):
        p = d / f"tep_{n}.csv"
        _ghi(p, cac[h])
        ra[h] = p
    return ra


def _ghi(p: Path, hang: list[list[str]]) -> None:
    import csv
    import io
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    for h in hang:
        w.writerow(h)
    rt.ghi_600(p, b.getvalue())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="sinh_lo_gia.py")
    ap.add_argument("--ra", required=True, help="thư mục ra TUYỆT ĐỐI, NGOÀI repo")
    ap.add_argument("--ky", default="2026-09")
    ap.add_argument("--hat", type=int, default=7)
    ap.add_argument("--so-bank", type=int, default=60)
    ap.add_argument("--bo-ho", nargs="*", choices=rt.HO, default=[], help="họ KHÔNG ghi (tạo ca thiếu họ)")
    ap.add_argument("--thang-h1000", help="tháng của dòng H1000 (mặc định = kỳ)")
    ap.add_argument("--thang-plt", help="tháng của dòng PLT (mặc định = kỳ)")
    a = ap.parse_args(argv)
    ra = rt.thu_muc_ngoai_repo(a.ra)
    kq = ghi_lo(ra, a.ky, a.hat, a.so_bank, tuple(a.bo_ho), a.thang_h1000, a.thang_plt)
    print(f"đã ghi {len(kq)} tệp GIẢ ở {ra} (giá trị TỔNG HỢP; tên trung tính, họ chỉ nhận bằng vân tay tiêu đề)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
