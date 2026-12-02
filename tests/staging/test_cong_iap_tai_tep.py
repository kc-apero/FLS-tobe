# -*- coding: utf-8 -*-
"""`WO-423` AC-C2 (phần CỔNG IAP) — trần thân RIÊNG 8 MiB cho ĐÚNG tuyến tải tệp gốc; mọi đường khác vẫn 1 MiB.

⭐ Dùng nguyên khung `test_cong_iap` (cổng THẬT, JWKS + cửa GIẢ). Hai phép đo ĐỐI XỨNG (Đ5 — cả hai chiều):
   ⓐ `POST /api/fls/v1/lo/<n>/tep` với thân 1 MiB + 1 byte ⇒ KHÔNG còn 413 (cửa nhận được thân);
   ⓑ cùng cỡ ở `POST /api/fls/v1/x` · `.../de-xuat` · `GET` giả dạng ⇒ vẫn 413; 8 MiB + 1 ở tuyến tải tệp ⇒ 413.
   JWT/phiên vẫn kiểm TRƯỚC khi đọc thân (⛔ JWT ⇒ 403 ngay, ⛔ đọc 8 MiB).
"""
from __future__ import annotations

import socket
import time

from fls.nap_csv import khuon_anh_xa as K
from tests.staging import test_cong_iap as G
from tests.staging.test_cong_iap import C, cong_chay, ky, than_dung  # noqa: F401  (fixture nhập nguyên)

MIB = 1 << 20


def _dong_dau(cong: int, duong: str, n: int, *, jwt: bool = True, ph: str = "POST") -> tuple[int, float]:
    s_ = socket.create_connection(("127.0.0.1", cong), timeout=5)
    dau = f"{C.HEADER_IAP}: {ky(than_dung())}\r\n" if jwt else ""
    s_.sendall(f"{ph} {duong} HTTP/1.1\r\nHost: x\r\nContent-Length: {n}\r\n{dau}\r\n".encode())
    t0 = time.time()
    dong = s_.recv(200).decode("latin-1").split("\r\n", 1)[0]
    s_.close()
    return int(dong.split()[1]), time.time() - t0


def test_hang_so_cong_IAP_bang_hop_dong_K1():
    assert C.THAN_TOI_DA_TAI_TEP == K.THAN_TOI_DA_TAI_TEP == 8 * MIB and C.THAN_TOI_DA == MIB


def test_tuyen_tai_tep_nhan_than_tren_1MiB_nhung_413_o_8MiB_cong_1(cong_chay):
    p, cong, cua = cong_chay()
    duong = "/api/fls/v1/lo/123/tep"
    # ⓐ 1 MiB + 1: cổng ⛔ còn từ chối ngay bằng 413 (nó chờ đọc thân; gửi thân thật để chứng minh cửa NHẬN)
    ma, _ = _dong_dau(cong, duong, K.THAN_TOI_DA_TAI_TEP + 1)
    assert ma == 413
    s_ = socket.create_connection(("127.0.0.1", cong), timeout=10)
    nd = b"{" + b" " * (MIB + 100) + b"}"                                      # 1 MiB + 102 byte
    s_.sendall((f"POST {duong} HTTP/1.1\r\nHost: x\r\n{C.HEADER_IAP}: {ky(than_dung())}\r\n"
                f"Content-Length: {len(nd)}\r\n\r\n").encode() + nd)
    dau = s_.recv(200).decode("latin-1").split("\r\n", 1)[0]
    s_.close()
    # Chưa đăng nhập FLS ⇒ 401 `FLS-CHUA-DANG-NHAP` — nghĩa là cổng ĐÃ đọc xong thân 1 MiB+ (⛔ 413) và đi tới bước phiên.
    assert dau.split()[1] == "401", dau


def test_duong_khac_van_413_o_1MiB_cong_1_ke_ca_tuyen_lo_khac_va_phuong_thuc_khac(cong_chay):
    p, cong, cua = cong_chay()
    for duong, ph in (("/api/fls/v1/x", "POST"), ("/api/fls/v1/lo", "POST"), ("/api/fls/v1/lo/123/de-xuat", "POST"),
                      ("/api/fls/v1/lo/123/chay", "POST"), ("/api/fls/v1/lo/abc/tep", "POST"),
                      ("/api/fls/v1/lo/123/tep/9", "POST"), ("/api/fls/v1/lo/123/tep", "PUT"),
                      ("/api/fls/v1/lo/123/tep/extra", "POST"), ("/login", "POST")):
        ma, _ = _dong_dau(cong, duong, MIB + 1, ph=ph)
        assert ma == 413, (ph, duong, ma)


def test_JWT_kiem_TRUOC_khi_doc_than_ke_ca_o_tuyen_8MiB(cong_chay):
    p, cong, cua = cong_chay()
    ma, t = _dong_dau(cong, "/api/fls/v1/lo/123/tep", K.THAN_TOI_DA_TAI_TEP, jwt=False)
    assert ma == 403 and t < 1.0, (ma, t)
    assert cua.thay == []
