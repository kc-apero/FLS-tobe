# -*- coding: utf-8 -*-
"""Fixture TỔNG HỢP cho làn B (WO-419): tệp gốc `Bank Transactions` — tiêu đề ĐÚNG `fls.adapters.sao_ke.KHUON_RA`.

⛔ Không giá trị thật: mọi tên · số TK · số tiền ở đây do tay gõ (mốc nhận diện được: `MOC_TIEN`). Làn A sinh bản chính thức ở
`origin/…/A0212`; khi gộp, bài đọc bản của A nếu có — hiện tự sinh bản tối thiểu cùng tiêu đề (WO-419 AC-B1).
"""
from __future__ import annotations

import csv
import io

from fls.adapters.sao_ke import KHUON_RA

#: Số tiền MỐC — ba dạng hiển thị: nghìn-phẩy · nghìn-chấm · liền. Bài canh tìm mọi dạng trong lời gọi + đầu ra.
MOC_TIEN = ("1,234,567", "987,654,321.50", "7654321", "500,000", "2.345.678")
#: Số TK giả (8 chữ số) nằm trong `Source`.
SO_TK_GIA = "12345678"
SOURCE_GIA = f"R | {SO_TK_GIA}_TCB VND_TERASOFTS"


def bank_tep(*, tien_trong_chu: bool = True, dau_phan_cach: str = ",", bom: bool = True, source: str = SOURCE_GIA) -> bytes:
    """Hàng 1 = dòng đệm (tiêu đề tab ở ô G), hàng 2 = `KHUON_RA`, rồi 8 dòng dữ liệu. Ngày dạng D/M/YYYY có `a > 12` (bằng chứng DM)."""
    dem = [""] * len(KHUON_RA)
    dem[KHUON_RA.index("Source")] = "Bank Transactions"
    hang = [dem, list(KHUON_RA)]
    moc = list(MOC_TIEN)
    for i in range(8):
        no = moc[i % 5] if i % 2 == 0 else ""
        co = moc[(i + 2) % 5] if i % 2 == 1 else ""
        dien = (f"CHUYEN KHOAN HD{i} SO TIEN {moc[(i + 1) % 5]} VND B/O NGUYEN VAN AN" if tien_trong_chu
                else f"CHUYEN KHOAN HD{i}")
        d = [f"{13 + i:02d}/09/2026", dien, "VND", no, co, f"FT26{256 + i}ABC{123456 + i}", source, str(i + 1), "", ""]
        hang.append(d)
    buf = io.StringIO()
    csv.writer(buf, delimiter=dau_phan_cach, lineterminator="\n").writerows(hang)
    return (("﻿" if bom else "") + buf.getvalue()).encode("utf-8")


def bank_tep_dau_don(dau_am: bool = True) -> bytes:
    """Biến thể MỘT cột tiền có dấu (`Amount`, SD-5) — không có Debit/Credit."""
    hang = [["Posting date", "Details", "Ccy", "Amount", "Ref"]]
    for i in range(6):
        v = MOC_TIEN[i % 5].replace(",", "").replace(".", "")
        hang.append([f"2026-09-{i + 1:02d}", f"PAYMENT {i}", "VND", ("-" if dau_am and i % 2 else "") + v, f"R{i}"])
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(hang)
    return buf.getvalue().encode("utf-8")


def bank_tep_co_cam(gia_tri_cam: str = "ZQXVCAMMARKER") -> bytes:
    """`bank_tep()` + cột CẤM `Email Address` ở cuối; ô cột cấm = `gia_tri_cam` (mặc định KHÔNG phải email — R1-03)."""
    rows = list(csv.reader(io.StringIO(bank_tep().decode("utf-8-sig"), newline="")))
    out = []
    for i, r in enumerate(rows):
        out.append(r + (["Email Address"] if i == 1 else [gia_tri_cam] if i >= 2 else [""]))
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(out)
    return buf.getvalue().encode("utf-8")


def bank_tep_so_lien() -> bytes:
    """Mọi số tiền là SỐ NGUYÊN LIỀN (kiểu xuất CSV ngân hàng) — nhóm nghìn ⛔ cứu được (R1-04)."""
    rows = list(csv.reader(io.StringIO(bank_tep(tien_trong_chu=False).decode("utf-8-sig"), newline="")))
    lien = ("1234567", "7654321", "5000000", "2345678")
    for i, r in enumerate(rows[2:]):
        for j in (3, 4):
            if r[j]:
                r[j] = lien[(i + j) % 4]
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue().encode("utf-8")


def so_chi_pm_tep(*, n: int = 8) -> bytes:
    """Khuôn TỔNG HỢP kiểu "sổ chi PM" (tên cột tiếng Việt như tệp chủ dùng làm FPS, WO-431): ⛔ giá trị thật, mốc tiền = `MOC_TIEN`."""
    hang = [["Mã dòng PM", "Trạng thái", "Số tiền", "Tiền tệ", "Ngày thanh toán", "Số tham chiếu", "Ghi chú"]]
    moc = list(MOC_TIEN)
    for i in range(n):
        hang.append([f"PM-{i + 1:04d}-01", "Đã chi" if i % 2 else "Chờ chi", moc[i % 5], "VND", f"{13 + i:02d}/09/2026",
                     f"FT26{300 + i}XYZ{654321 + i}", f"ghi chú {i}"])
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(hang)
    return buf.getvalue().encode("utf-8")
