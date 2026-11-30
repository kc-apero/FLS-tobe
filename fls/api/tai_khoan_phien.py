"""Tên TÀI KHOẢN PHIÊN `/login` → `actor` của cửa · ISP v3.2.2 Step 16 · Q1 (`WO-399`, C4 chủ 30/11).

⭐ **Vì sao có tệp này.** Trước Q1, `actor` của MỌI tuyến ghi = `sub` của MỘT thẻ cửa phát lúc dựng (`tools/chay_cua.py
   --actor`, ở staging = `FLS_STG_ACTOR`/`--nguoi-ky`). Cổng `/login` (`tools/staging/app/cong_iap.py`, BG-364) giữ phiên theo
   EMAIL IAP; **tên tài khoản** (ví dụ `TaiKhoanGia`) nằm ở bí mật `fls-staging-login` và ⛔ tới được cửa. Đo: 16 tuyến ghi
   (`bang_tuyen`), cả 16 đều `actor=yc.actor` ⇐ `Nguoi.actor` ⇐ `sub` của thẻ.

⭐ **Cầu nối HẸP NHẤT** (chọn thay cho "thẻ theo phiên" — cổng ⛔ giữ khoá ký, ⛔ phát thẻ — và thay cho "đọc tên từ bí mật ở
   `vao.sh`" — tên đổi ở `08` thì `actor` cũ còn tới khi dựng lại service): cổng gắn `X-FLS-Tai-Khoan: <tên tài khoản phiên>`
   vào yêu cầu đã qua phiên; cửa — **chỉ khi được bật** `tai_khoan_phien` — lấy `actor` từ đó. Thẻ vẫn phải hợp lệ (xét TRƯỚC).

⛔⛔ Luật của cầu nối (mỗi dòng là một cửa thử):
  ⓐ **MẶC ĐỊNH TẮT.** Tắt ⇒ cửa y nguyên: `actor` = `sub` của thẻ; và có header này ⇒ **400** (⛔ im lặng bỏ qua một thứ người
     gọi tưởng có tác dụng — cùng tinh thần `actor` trong thân yêu cầu ⇒ 400).
  ⓑ **BẬT ⇒ mọi yêu cầu qua thẻ phải mang ĐÚNG MỘT header hợp lệ**; thiếu/sai/lặp ⇒ **401** (⛔ rơi về `sub`: người chạm thẳng
     loopback không qua cổng sẽ ghi dưới tên thẻ chung — đúng thứ Q1 muốn chặn).
  ⓒ **Tên ⛔ có `@`** (`Q1-3`): một địa chỉ email ⛔ BAO GIỜ thành `actor` của hàng MỚI. Mẫu = `[A-Za-z0-9._-]{1,64}` — CÙNG mẫu
     `08_dat_dang_nhap.sh` đã ép ở `--ten`, và bài `test_actor_phien.py` ghim hai nguồn (cổng ↔ cửa) ⛔ lệch.
  ⓓ Cổng GỠ mọi `X-FLS-*` khách gửi rồi mới gắn tên phiên; cửa còn từ chối header lặp ⇒ khách ⛔ chen được một giá trị.

⛔ Không có bảng vai / SSO ở đây (PROPOSED giai đoạn sau — C4): một tài khoản chung ⇒ ⛔ biết AI trong nhóm bấm.
"""
from __future__ import annotations

import re

from fls.api.the import TheKhongHopLe

HEADER = "X-FLS-Tai-Khoan"

# ⛔ Cùng mẫu với `tools/staging/app/dang_nhap.py::MAU_TEN_TAI_KHOAN` (stdlib thuần, ⛔ import `fls`) — bài ghim hai nguồn.
MAU_TEN_TAI_KHOAN = r"[A-Za-z0-9._-]{1,64}"
_MAU = re.compile(MAU_TEN_TAI_KHOAN)


def ten_hop_le(ten: object) -> bool:
    return isinstance(ten, str) and _MAU.fullmatch(ten) is not None


def doc_tai_khoan(headers) -> str:
    """Tên tài khoản từ header — ĐÚNG MỘT giá trị, đúng mẫu. ⛔ `TheKhongHopLe` nếu thiếu/lặp/sai (⇒ 401).

    `chi_tiet` KHÔNG chứa giá trị khách gửi (nhật ký cửa ⛔ phản chiếu chuỗi tuỳ ý).
    """
    gt = headers.get_all(HEADER) or []
    if len(gt) != 1:
        raise TheKhongHopLe(f"{HEADER}: {len(gt)} giá trị, phải đúng 1")
    if not ten_hop_le(gt[0]):
        raise TheKhongHopLe(f"{HEADER}: tên không hợp lệ (mẫu {MAU_TEN_TAI_KHOAN})")
    return gt[0]
