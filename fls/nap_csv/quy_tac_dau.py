# -*- coding: utf-8 -*-
"""Quy tắc dấu SD-1…SD-5 — `ap_quy_tac_dau(ma, no, co, x) -> (ps_no, ps_co)` · WO-415 · AX2 (ISP v3.2.3 Step 36 · AC28).

⭐ THUẦN: chỉ `decimal`. ⛔ import `khuon_anh_xa` — bảng đại số `QUY_TAC_DAU` là NGUỒN THỨ HAI cho cùng luật dấu: A4
   (`doi_chieu_tep.py`) tính Σ mong từ BẢNG ấy, còn tệp này áp dấu bằng mã tường minh dưới đây. Nếu cả hai cùng đọc một bảng thì
   đổi MỘT hệ số làm cả hai lệch cùng chiều và cổng đối chiếu xanh giả (đó chính là bẫy Đ4: hai nguồn cùng ra một tổng).
   Bài `tests/nap_csv/test_quy_tac_dau.py::test_AX2_8_…` so hai nguồn trên lưới âm · 0 · dương · rỗng.
⛔ Tiền KHÔNG BAO GIỜ qua `float` — vào là `Decimal` hoặc `None` (rỗng), ra cũng vậy; kiểu khác ⇒ `TypeError` (bài `AX2_7b`).

Quy ước (AP v3.2.3 §4.5.2.5 ④ — mỗi cái là MỘT quy tắc có tên, ⛔ viết công thức tự do):

    SD-1  GIỮ                              PS Nợ = +Nợ gốc · PS Có = +Có gốc
    SD-2  HOÁN VẾ                          PS Nợ = +Có gốc · PS Có = +Nợ gốc
    SD-3  HOÁN VẾ + ĐỔI DẤU VẾ CÓ          PS Nợ = +Có gốc · PS Có = −Nợ gốc
    SD-4  ĐỔI DẤU VẾ CÓ, KHÔNG HOÁN        PS Nợ = +Nợ gốc · PS Có = −Có gốc
    SD-5  MỘT CỘT CÓ DẤU `x`               x > 0 ⇒ PS Nợ = x · x < 0 ⇒ PS Có = −x · x rỗng ⇒ cả hai rỗng · x = 0 ⇒ ĐỎ R-ANHXA-08

⭐ Ô rỗng ⇒ ô rỗng (`None`), ⛔ 0. Kết quả bằng 0 sau đổi dấu là `0` (⛔ `-0`).
⭐ SD-5 ở vế còn lại để RỖNG (⛔ 0): dòng `x > 0` chỉ có PS Nợ — khớp đại số `Σ PS Có = Σ |x⁻|`.
"""
from __future__ import annotations

from decimal import Decimal

#: Danh mục quy tắc mà MÃ này biết áp. Bài `AX2_6` đếm bài theo `QUY_TAC_DAU`; bài `AX2_7` ép mã lạ ⇒ R-ANHXA-09.
MA_QUY_TAC = ("SD-1", "SD-2", "SD-3", "SD-4", "SD-5")


class LoiAnhXa(ValueError):
    """Lỗi CÓ TÊN LUẬT (`R-ANHXA-08` · `R-ANHXA-09`). ⛔ giá trị ô trong lời."""

    def __init__(self, luat: str, noi: str) -> None:
        super().__init__(f"{luat}: {noi}")
        self.luat = luat


def _kiem(ten: str, v: object) -> None:
    if v is not None and not isinstance(v, Decimal):
        raise TypeError(f"`{ten}` phải là Decimal hoặc None (rỗng), ⛔ {type(v).__name__} — tiền ⛔ qua kiểu khác")


def _am(v: Decimal | None) -> Decimal | None:
    """Đổi dấu; rỗng giữ rỗng; `0` giữ `0` (⛔ `-0`)."""
    return None if v is None else Decimal(0) - v


def ap_quy_tac_dau(ma: str, no: Decimal | None, co: Decimal | None, x: Decimal | None = None
                   ) -> tuple[Decimal | None, Decimal | None]:
    """(mã quy tắc, Nợ gốc, Có gốc, x) ⇒ (PS Nợ, PS Có). SD-1…4 đọc `no`·`co`; SD-5 chỉ đọc `x`."""
    if ma not in MA_QUY_TAC:                            # `in` trên tuple chữ: `None` · `"sd-1"` · `"SD-1 "` đều ⇒ ngoài danh mục
        raise LoiAnhXa("R-ANHXA-09", f"quy tắc dấu ngoài danh mục {MA_QUY_TAC}")
    _kiem("no", no)
    _kiem("co", co)
    _kiem("x", x)
    if ma == "SD-1":
        return no, co
    if ma == "SD-2":
        return co, no
    if ma == "SD-3":
        return co, _am(no)
    if ma == "SD-4":
        return no, _am(co)
    # SD-5
    if x is None:
        return None, None
    if x == 0:
        raise LoiAnhXa("R-ANHXA-08", "SD-5 gặp x = 0 — ⛔ đoán vế")
    return (x, None) if x > 0 else (None, _am(x))
