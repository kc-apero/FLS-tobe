# -*- coding: utf-8 -*-
"""Dựng RI GIẢ cho bài `a2_itl_raw` — ĐÚNG hợp đồng `fls.agent.hop_dong_4a.RI_*` (làn 4A1 đang dựng RI thật).

⛔ Dữ liệu BỊA rõ ràng (`FAKE`, `HD-TEST`, `LE-TEST`): ⛔ giá trị thật · số TK · tên người · Số CT thật (WO-449 §6 · C-04).
"""
from __future__ import annotations

from fls.agent import hop_dong_4a as hd

SRC = "R | FAKE1_VND"
SRC2 = "R | FAKE2_USD"
LE = "LE-TEST"
PHAP_NHAN = f"{LE} - FAKE - X"


def _ri(cot: tuple[str, ...], **kw) -> dict:
    r = {c: "" for c in cot}
    for k, v in kw.items():
        r[k] = v
    return r


def tien(so_ct, no="0", co="0", cur="VND", ngay="2026-09-01", tk=SRC, ho="bank", dien_giai="FAKE") -> dict:
    return _ri(hd.RI_TIEN, **{"Ngày chứng từ": ngay, "Số chứng từ": so_ct, "Diễn giải": dien_giai, "Đơn vị tiền tệ": cur,
                              "PS Nợ": str(no), "PS Có": str(co), "Tài khoản": tk, "Mã TK": "FAKE1",
                              "Sổ": hd.SO_CUA_HO[ho], "Num": ""})


def pm(line, ref, t, slip=None, cur="VND", hdc="HD-TEST", cdt1="CDT-TEST", status="Approve", pe_line="", pi_line="",
       pe_slip="", pi_slip="", loai="Thanh toán (Regular)", pn=PHAP_NHAN) -> dict:
    return _ri(hd.RI_P100, **{
        "Loại giao dịch (Payment Type)": loai, "Pháp nhân thanh toán": pn, "ID PMSlip": slip or f"S-{line}",
        "ID PMLine": line, "ID PESlip": pe_slip, "ID PELine": pe_line, "ID PISlip": pi_slip, "ID PILine": pi_line,
        "Budget Code (HDCode)": hdc, "Chủ dự toán (CDT1)": cdt1, "Chủ dự toán *": cdt1, "Status_Final": status,
        "Reference number": ref, "Đơn vị tiền tệ (Currency)": cur,
        "Tổng số tiền thanh toán (Transaction Amount)": str(t)})


def pe(pe_line, payee, slip="PES-1") -> dict:
    return _ri(hd.RI_PE, **{"ID PESlip": slip, "ID PELine": pe_line, "Mã đối tác (ID Payee)": payee})


def pi(pi_line, pe_line="", bd="2026-08-01", kt="2026-08-31", hoa_don="inv.pdf", khac="", ghi_chu="", slip="PIS-1") -> dict:
    return _ri(hd.RI_PI, **{"ID PISlip": slip, "ID PILine": pi_line, "ID PELine": pe_line,
                            "Thời điểm bắt đầu sử dụng dịch vụ": bd, "Thời điểm kết thúc sử dụng dịch vụ": kt,
                            "File đính kèm: Hóa đơn": hoa_don, "File đính kèm: Khác": khac, hd.RI_PI[7]: ghi_chu})


def h1000(so_ct, hdc, no="0", co="0", cur="VND", cdt1="CDT-H", le=LE, loai="NIS_INT_COM", ky="2026-09") -> dict:
    return _ri(hd.RI_H1000, **{"Ngày chứng từ": "2026-09-05", "Số chứng từ": so_ct, "Diễn giải": "FAKE",
                               "Đơn vị tiền tệ": cur, "PS Nợ": str(no), "PS Có": str(co), "Tài khoản": SRC,
                               "Budget Code (HDCode)": hdc, "Chủ dự toán (CDT1)": cdt1, "LE": le, "Loại sổ": loai,
                               "Kỳ lương": ky})


def plt(khoa_b, payee, nhom="GI", pe_amt="100", pm_amt="100", bd="2026-08-01") -> dict:
    return _ri(hd.RI_PLT, **{"Nhóm": nhom, "Khoá B": khoa_b, "Mã đối tác (ID Payee)": payee,
                             "Thời điểm bắt đầu sử dụng dịch vụ": bd, "PE Amount": str(pe_amt), "PM Amount": str(pm_amt)})


def ri(bank=(), cash=(), p100=(), pe_=(), pi_=(), h=(), p=()) -> dict:
    return {"bank": list(bank), "cash": list(cash), "p100": list(p100), "pe": list(pe_), "pi": list(pi_),
            "h1000": list(h), "plt": list(p)}


MM = {SRC: LE, SRC2: LE}
