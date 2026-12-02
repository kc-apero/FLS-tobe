# -*- coding: utf-8 -*-
"""TÍNH khoá băm đặc trưng của A3 từ khoá SA — để CHỦ nạp vào Secret Manager (`WO-449` · D4 · làn 4A4). CHỦ chạy TRÊN MÁY CỦA CHỦ.

    python tools/in_khoa_bam.py --kiem [--sa-json <tệp> | biến FLS_GSHEETS_SA_JSON_B64]      # CHỈ in dấu kiểm chéo `h:…` — ⛔ in khoá
    FLS_KT_CHO_TRA=1 python tools/in_khoa_bam.py --in-khoa [--sa-json <tệp>]                # in KHOÁ (64 hex) — ĐÚNG MỘT dòng stdout

Công thức (CÙNG `WO-443` §2 — ba phiên khai thác rule + A3 phải ra CÙNG giá trị):
    khoa     = sha256(b"FLS-KT-v1|" + sa_json["private_key_id"].encode()).digest()
    chuan(x) = NFC(str(x)).strip().upper()
    bam(x)   = "h:" + hmac(khoa, chuan(x).encode("utf-8"), sha256).hexdigest()[:10]
`FLS_KHOA_BAM_HEX` = `khoa.hex()` (64 ký tự hex). Dấu kiểm chéo = `bam("FLS-KIEM-BAM")` — 3 báo cáo WO-443 ghi `h:d810bc3415`; khác ⇒ ĐỎ.

⛔⛔ Luật in:
   · `--in-khoa` CHỈ chạy khi `FLS_KT_CHO_TRA=1` (lời chủ tự đặt ngay trước lệnh); thiếu ⇒ exit 2, ⛔ in khoá, ⛔ đọc khoá SA.
   · ⛔ in `private_key_id` · `private_key` · `client_email`. Lỗi chỉ nêu TÊN thiếu/hỏng, ⛔ giá trị.
   · ⛔ chạy trong phiên Claude / CI: khoá in ra là khoá THẬT. Dán vào ô `read -s` của `14_khoa_bam_4a.sh`, ⛔ chat, ⛔ tệp repo.
Khoá SA đọc từ tệp (`--sa-json`, ⛔ argv chứa nội dung) hoặc biến `FLS_GSHEETS_SA_JSON_B64` (base64 của JSON — như `cred_sheets.py`).
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import sys
import unicodedata
from pathlib import Path

TIEN_TO = b"FLS-KT-v1|"
BIEN_CHO_TRA = "FLS_KT_CHO_TRA"
BIEN_SA_B64 = "FLS_GSHEETS_SA_JSON_B64"
MAU_KIEM = "FLS-KIEM-BAM"
DAU_KIEM_CHEO_WO443 = "h:d810bc3415"           # `TIEN_DO.md` 02/12: ba báo cáo KT1 · KT2 · KT3 + orchestrator tự tính


class LoiKhoa(RuntimeError):
    """Lỗi CÓ TÊN (⛔ giá trị)."""


def khoa_tu_key_id(key_id: str) -> bytes:
    if not isinstance(key_id, str) or not key_id.strip():
        raise LoiKhoa("`private_key_id` trống hoặc ⛔ phải chuỗi")
    return hashlib.sha256(TIEN_TO + key_id.encode()).digest()


def chuan(x: object) -> str:
    return unicodedata.normalize("NFC", str(x)).strip().upper()


def bam(khoa: bytes, x: object) -> str:
    return "h:" + hmac.new(khoa, chuan(x).encode("utf-8"), hashlib.sha256).hexdigest()[:10]


def doc_key_id(duong: str | None) -> str:
    """`private_key_id` của khoá SA — từ tệp hoặc biến base64. ⛔ trả lại phần khác của khoá."""
    if duong:
        try:
            tho = Path(duong).read_text(encoding="utf-8")
        except OSError as e:
            raise LoiKhoa(f"⛔ đọc được tệp khoá SA ({type(e).__name__})") from e
    else:
        b64 = os.environ.get(BIEN_SA_B64, "")
        if not b64.strip():
            raise LoiKhoa(f"thiếu `--sa-json <tệp>` hoặc biến `{BIEN_SA_B64}`")
        try:
            tho = base64.b64decode(b64).decode("utf-8")
        except (ValueError, UnicodeDecodeError) as e:
            raise LoiKhoa(f"`{BIEN_SA_B64}` ⛔ phải base64 của JSON ({type(e).__name__})") from e
    try:
        d = json.loads(tho)
    except ValueError as e:
        raise LoiKhoa("khoá SA ⛔ phải JSON") from e
    if not isinstance(d, dict) or not d.get("private_key_id"):
        raise LoiKhoa("khoá SA thiếu `private_key_id`")
    return str(d["private_key_id"])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="in_khoa_bam.py")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--kiem", action="store_true", help="chỉ in dấu kiểm chéo `bam(\"FLS-KIEM-BAM\")` — ⛔ in khoá")
    g.add_argument("--in-khoa", action="store_true", help=f"in khoá 64 hex — CHỈ khi `{BIEN_CHO_TRA}=1`")
    ap.add_argument("--sa-json", help="tệp khoá SA (JSON); vắng ⇒ biến " + BIEN_SA_B64)
    a = ap.parse_args(argv)
    if a.in_khoa and os.environ.get(BIEN_CHO_TRA) != "1":
        print(f"⛔ `--in-khoa` chỉ chạy khi {BIEN_CHO_TRA}=1 (chủ tự đặt ngay trước lệnh, trên máy của chủ) — ⛔ in khoá, ⛔ đọc khoá SA", file=sys.stderr)
        return 2
    try:
        khoa = khoa_tu_key_id(doc_key_id(a.sa_json))
    except LoiKhoa as e:
        print(f"⛔ {e}", file=sys.stderr)
        return 2
    dau = bam(khoa, MAU_KIEM)
    if a.kiem:
        print(f"dấu kiểm chéo = {dau} (WO-443: {DAU_KIEM_CHEO_WO443}) → {'KHỚP' if dau == DAU_KIEM_CHEO_WO443 else 'KHÁC ⇒ ĐỎ: khoá SA ⛔ cùng khoá đã khai thác rule'}")
        return 0 if dau == DAU_KIEM_CHEO_WO443 else 1
    print(khoa.hex())
    print(f"dấu kiểm chéo = {dau} (so với {DAU_KIEM_CHEO_WO443})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
