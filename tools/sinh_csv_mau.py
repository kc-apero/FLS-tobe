# -*- coding: utf-8 -*-
"""Sinh BỘ TỆP CSV MẪU bốn họ + tám tệp cài lỗi → `tests/fixture/csv_lo/` — `WO-407` (ISP v3.2.3 Step 1 · N0).

    python tools/sinh_csv_mau.py                 # ghi/ghi đè `tests/fixture/csv_lo/` (13 tệp)
    python tools/sinh_csv_mau.py --ra /tmp/x     # ghi ở nơi khác (bài so sha256 dùng cách này)

⛔ MỌI GIÁ TRỊ LÀ TỔNG HỢP — ⛔ một byte dữ liệu thật · ⛔ tên người · ⛔ số TK. Giá trị lấy từ `tools/sinh_lo_gia.sinh_cac_ho`
(R0, `WO-395`: `FAKE-…` · `hd_gia_…` · `fake.user…@example.invalid`); TIÊU ĐỀ lấy từ BẢN KHAI MỘT CHỖ `fls/nap_csv/khai_ho.py`
(chữ ĐÃ ĐO 30/11 — AP §4.5.2.1). Bài `tests/nap_csv/test_csv_mau.py::test_N0_3_moi_o_…` khoá từng ô vào danh sách mẫu tổng hợp.

⭐ TẤT ĐỊNH: ⛔ giờ · ⛔ `random` không hạt · ⛔ thứ tự băm. Sinh 2 lần (kể cả `PYTHONHASHSEED` khác) ⇒ cùng sha256 —
bài `test_sinh_lai_hai_lan_cung_sha256_…` canh. Đổi mã sinh ⇒ chạy lại script và COMMIT tệp (bài so với bản đã commit).

BỐ CỤC (13 tệp = 5 hợp lệ + 8 lỗi; tên tệp lỗi mang MÃ LUẬT + khiếm khuyết — `TEP_LOI`):
  hop_le/  bank_l1 (38 cột, hàng tiêu đề 3) · bank_dang7 (7, hàng 2) · fps_pm (28, hàng 2) · h1000 (37, hàng 3) · plt (30, hàng 7)
  loi/     T1…T8 — MỖI tệp ĐÚNG MỘT khiếm khuyết, suy từ MỘT tệp hợp lệ bằng ĐÚNG MỘT phép sửa:

  T1  hàng tiêu đề GHÉP tên cột bank L1 + tên cột chỉ-FPS ⇒ vân tay khớp bank VÀ p100            (R-NHAN-HO-02: ≥ 2 họ)
  T2  FPS 28 cột + THÊM `Email cấp quản lý/ liên quan PI` ở CUỐI                                (cột cấm thứ hai ngoài khai — C8)
  T3  L1 đổi chỗ `PS Nợ` ⇄ `PS Có` (cả tiêu đề lẫn dữ liệu ⇒ tệp tự nhất quán, chỉ THỨ TỰ cột sai: rủi ro lật dấu)
  T4  L1 có ĐÚNG MỘT ô `PS Nợ` không phải số
  T5  L1 mà MỌI dòng thuộc 2026-08, lô khai kỳ 2026-09                                          (0 dòng trong kỳ ⇒ ĐỎ — Đ3)
  T6  L1 có ĐÚNG MỘT dòng lặp y hệt dòng đứng ngay trước nó
  T7  L1 ngăn cột bằng `;` thay vì `,`                                                          (dấu phân cách)
  T8  một bank L1 hợp lệ đứng MỘT MÌNH — luật của LÔ (thiếu FPS): khiếm khuyết nằm ở lô, ⛔ ở byte tệp

⚠ GIẢ ĐỊNH (ghi ở `BG-408`): T7 chọn ĐÚNG MỘT trong ba vế của luật (UTF-8 · dấu phân cách · trần 20 MB/50.000 dòng). Vế **mã hoá**
  ⛔ được commit thành tệp: một `.csv` ⛔ UTF-8 làm `tools/quet_pii_repo.py` ĐỎ (`khong_doc_la` — bài `tests/kiem/test_quet_pii_repo.py`
  khoá "đuôi ⛔ khai + ⛔ đọc được ⇒ ĐỎ"). Vế **trần** cần tệp ≥ 50.001 dòng. Hai vế ấy dựng TRONG BỘ NHỚ ở bước T1:
  `lam_sai_ma_hoa(raw)` · `lam_vuot_tran_dong(raw)` bên dưới (đã có bài), ⛔ tệp.
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

import sinh_lo_gia as sinh  # noqa: E402  (R0 — giá trị tổng hợp tất định)
from fls.nap_csv import khai_ho as kh  # noqa: E402  (bản khai MỘT chỗ — tiêu đề · hàng đệm · cột cấm)

THU_MUC_MAC_DINH = GOC / "tests" / "fixture" / "csv_lo"
KY_MAU = "2026-09"                      # kỳ của lô mẫu (T5 dùng 2026-08 làm kỳ SAI)
KY_SAI_T5 = "2026-08"
HAT_MAU = 7                             # hạt của lô hợp lệ (= mặc định R0 ⇒ cùng dữ liệu với `sinh_lo_gia`)
HAT_T5 = 11                             # hạt riêng của tệp T5 (dòng tháng 8 ⇒ dữ liệu khác tệp hợp lệ)
HAT_T8 = 13                             # hạt riêng của tệp T8 (bank nhỏ đứng một mình)
SO_BANK_MAU = 60                        # số dòng bank của lô hợp lệ (R0 mặc định)
SO_BANK_T8 = 12
DONG_T6 = 7                             # dòng dữ liệu (0-based) bị lặp ở T6
DONG_T4 = 3                             # dòng dữ liệu (0-based) có ô `PS Nợ` hỏng ở T4
O_HONG_T4 = "FAKE-KHONG-PHAI-SO"        # ⛔ số ⇒ T4; vẫn là chữ TỔNG HỢP (khớp mẫu `FAKE-…`)

#: dạng ⇒ tên tệp hợp lệ (trong `hop_le/`).
TEP_HOP_LE = {"bank": "bank_l1.csv", "bank_dang7": "bank_dang7.csv", "p100": "fps_pm.csv", "h1000": "h1000.csv",
              "plt": "plt.csv"}
#: luật ⇒ (tên tệp trong `loi/`, dạng GỐC, khiếm khuyết) — MỖI luật T1…T8 MỘT tệp; tên mang mã luật + khiếm khuyết.
TEP_LOI = {
    "T1": ("T1_hai_ho_khop_cung_luc.csv", "bank", "tiêu đề ghép bank L1 + cột chỉ-FPS ⇒ vân tay khớp bank VÀ p100"),
    "T2": ("T2_them_cot_cam_email_quan_ly.csv", "p100", "FPS 28 cột + `Email cấp quản lý/ liên quan PI` ở cuối"),
    "T3": ("T3_doi_cho_ps_no_ps_co.csv", "bank", "L1 đổi chỗ `PS Nợ` ⇄ `PS Có` (tiêu đề + dữ liệu)"),
    "T4": ("T4_o_tien_khong_phai_so.csv", "bank", "đúng một ô `PS Nợ` không phải số"),
    "T5": ("T5_moi_dong_ngoai_ky_2026-08.csv", "bank", "mọi dòng thuộc 2026-08, lô khai kỳ 2026-09"),
    "T6": ("T6_dong_trung_trong_tep.csv", "bank", "đúng một dòng lặp y hệt dòng liền trước"),
    "T7": ("T7_dau_phan_cach_cham_phay.csv", "bank", "ngăn cột bằng `;` thay vì `,`"),
    "T8": ("T8_lo_chi_co_bank_thieu_fps.csv", "bank", "lô chỉ có một tệp bank ⇒ thiếu FPS (luật của LÔ)"),
}


def _bytes(hang: list[list[str]], phan_cach: str = ",") -> bytes:
    """Hàng ⇒ CSV UTF-8, xuống dòng `\\n`, ⛔ BOM, ⛔ phụ thuộc hệ điều hành."""
    b = io.StringIO()
    w = csv.writer(b, delimiter=phan_cach, lineterminator="\n")
    for h in hang:
        w.writerow(h)
    return b.getvalue().encode("utf-8")


def _du(hang: list[list[str]], dang: str) -> list[list[str]]:
    return hang[kh.SO_HANG_TREN[dang] + 1:]


def _td(hang: list[list[str]], dang: str) -> list[str]:
    return hang[kh.SO_HANG_TREN[dang]]


def sinh_hang_hop_le() -> dict[str, list[list[str]]]:
    """5 dạng hợp lệ ⇒ {dạng: các hàng (hàng đệm + tiêu đề + dữ liệu)}. Một LÔ nhất quán (FPS nối bank qua `ID PMLine`)."""
    g = sinh.sinh_cac_ho(KY_MAU, hat=HAT_MAU, so_bank=SO_BANK_MAU, cot_email_quan_ly=False)
    bank = g["bank"]
    dang7 = ([[f"Báo cáo giả dòng {k + 1}"] for k in range(kh.SO_HANG_TREN["bank_dang7"])]      # 1 hàng đệm (AP: tiêu đề ở hàng 2)
             + [list(kh.KEY7)] + [r[:7] for r in _du(bank, "bank")])                               # 7 cột lõi = cột 0–6 của L1
    return {"bank": bank, "bank_dang7": dang7, "p100": g["p100"], "h1000": g["h1000"], "plt": g["plt"]}


def sinh_hang_loi(hop_le: dict[str, list[list[str]]]) -> dict[str, list[list[str]]]:
    """8 tệp lỗi ⇒ {luật: hàng}, mỗi tệp = MỘT phép sửa trên MỘT tệp hợp lệ (xem docstring đầu tệp)."""
    bank, fps = hop_le["bank"], hop_le["p100"]
    n_b, n_f = kh.SO_HANG_TREN["bank"], kh.SO_HANG_TREN["p100"]
    ra: dict[str, list[list[str]]] = {}

    # T1 — tiêu đề ghép: bank L1 + mọi tên chỉ có ở FPS (theo thứ tự xuất hiện ở FPS, ⛔ trùng)
    them = [c for c in kh.TD_PM if c and c not in set(kh.TD_L1)]
    ra["T1"] = bank[:n_b] + [bank[n_b] + them] + [r + [""] * len(them) for r in bank[n_b + 1:]]

    # T2 — FPS + cột cấm thứ hai Ở CUỐI (⛔ chèn giữa: vị trí 28 cột đã khai giữ nguyên)
    ra["T2"] = (fps[:n_f] + [fps[n_f] + ["Email cấp quản lý/ liên quan PI"]]
                + [r + [f"fake.manager{j}@example.invalid"] for j, r in enumerate(fps[n_f + 1:])])

    # T3 — đổi chỗ PS Nợ (4) ⇄ PS Có (5) ở MỌI hàng đủ rộng (hàng đệm 4 ô giữ nguyên)
    a, b = kh.TD_L1.index("PS Nợ"), kh.TD_L1.index("PS Có")
    t3 = [list(r) for r in bank]
    for r in t3[n_b:]:
        r[a], r[b] = r[b], r[a]
    ra["T3"] = t3

    # T4 — đúng MỘT ô `PS Nợ` không phải số
    t4 = [list(r) for r in bank]
    t4[n_b + 1 + DONG_T4][a] = O_HONG_T4
    ra["T4"] = t4

    # T5 — cả tệp thuộc tháng 8 (hạt riêng ⇒ dữ liệu khác tệp hợp lệ)
    ra["T5"] = sinh.sinh_cac_ho(KY_SAI_T5, hat=HAT_T5, so_bank=SO_BANK_MAU, cot_email_quan_ly=False)["bank"]

    # T6 — lặp ĐÚNG MỘT dòng, ngay sau chính nó
    t6 = [list(r) for r in bank]
    k = n_b + 1 + DONG_T6
    t6.insert(k + 1, list(t6[k]))
    ra["T6"] = t6

    # T7 — dấu phân cách `;` (nội dung ghi ở `_bytes(..., ";")`, hàng GIỮ NGUYÊN)
    ra["T7"] = [list(r) for r in bank]

    # T8 — bank hợp lệ nhỏ, đứng MỘT mình trong lô
    ra["T8"] = sinh.sinh_cac_ho(KY_MAU, hat=HAT_T8, so_bank=SO_BANK_T8, cot_email_quan_ly=False)["bank"]
    return ra


def sinh_noi_dung() -> dict[str, bytes]:
    """Toàn bộ bộ tệp ⇒ {đường tương đối POSIX: nội dung}. THUẦN (⛔ đĩa · ⛔ giờ) — `ghi()` chỉ việc ghi."""
    hop_le = sinh_hang_hop_le()
    loi = sinh_hang_loi(hop_le)
    ra = {f"hop_le/{TEP_HOP_LE[d]}": _bytes(hop_le[d]) for d in kh.DANG}
    for luat, (ten, _dang, _kk) in TEP_LOI.items():
        ra[f"loi/{ten}"] = _bytes(loi[luat], ";" if luat == "T7" else ",")
    return ra


# ───────────────────────────── dựng lỗi TRONG BỘ NHỚ cho bước T1 (⛔ tệp: xem docstring đầu tệp) ─────────────────────────────
def lam_sai_ma_hoa(raw: bytes) -> bytes:
    """Vế MÃ HOÁ của T7: nội dung UTF-8 ⇒ `cp1258` (mã Windows tiếng Việt; chữ ⛔ có trong bảng thành `?`). ⛔ UTF-8 hợp lệ."""
    return raw.decode("utf-8").encode("cp1258", errors="replace")


def lam_vuot_tran_dong(raw: bytes, tran: int = 50_000) -> bytes:
    """Vế TRẦN của T7: thêm dòng trống cho tới `tran + 1` dòng (⛔ đổi nội dung hàng nào)."""
    thieu = tran + 1 - raw.count(b"\n")
    return raw + b"\n" * max(thieu, 0)


def ghi(thu_muc: Path) -> list[str]:
    """Ghi bộ tệp vào `thu_muc` (tạo `hop_le/` · `loi/`). ⛔ xoá tệp thừa — bài canh tập tệp trên đĩa = tập sinh ra."""
    ds = sinh_noi_dung()
    for rel, nd in ds.items():
        p = thu_muc / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(nd)
    return sorted(ds)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="sinh_csv_mau.py")
    ap.add_argument("--ra", type=Path, default=THU_MUC_MAC_DINH, help="thư mục ra (mặc định tests/fixture/csv_lo)")
    a = ap.parse_args(argv)
    ds = ghi(a.ra)
    print(f"đã ghi {len(ds)} tệp CSV MẪU ở {a.ra} (5 hợp lệ + 8 lỗi; giá trị TỔNG HỢP, tiêu đề = khai_ho)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
