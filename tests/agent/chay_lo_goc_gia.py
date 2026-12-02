# -*- coding: utf-8 -*-
"""Vỏ chạy `tools/chay_lo_goc.py` bằng hàm làn A/B GIẢ (`ham_lan_gia`) — để bài chạy CLI THẬT trong TIẾN TRÌNH RIÊNG
(giữ cách ly `CanhDoc` + môi trường tối giản như `test_ri_thang.chay_cli`). `WO-427`.

    python tests/agent/chay_lo_goc_gia.py [--chuan-hoa-do LUAT,…] <đối số của chay_lo_goc>
"""
from __future__ import annotations

import sys
from pathlib import Path

AQ = Path(__file__).resolve().parent
sys.path.insert(0, str(AQ))

import ham_lan_gia as g  # noqa: E402
import chay_lo_goc as clg  # noqa: E402


def main(argv: list[str]) -> int:
    do = ()
    if argv and argv[0] == "--chuan-hoa-do":
        do = tuple(x for x in argv[1].split(",") if x)
        argv = argv[2:]
    clg.DUONG_MAC_DINH = "cu"                      # WO-449: các bài WO-427 canh ĐƯỜNG CŨ `chay_ri_thang` — đường 4A có bài riêng (`test_chay_lo_goc_4a`)
    clg.HAM = clg.HamLan(nhan=g.nhan, chuan_hoa=g.lam_chuan_hoa("DO" if do else "XANH", do), de_xuat=g.de_xuat)
    return clg.main(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
