# -*- coding: utf-8 -*-
"""Bộ tệp GỐC `tests/fixture/csv_goc/` (WO-415 · việc 5) — tất định · tổng hợp · đúng khuôn đo.

Đ3: mọi phép đếm khai MẪU SỐ trước (số tệp sinh = 11 = 7 csv + 4 json). Đ5: `mong` ghi ngay cạnh phép so.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import quet_pii_repo as qp

from fls.adapters.sao_ke import KHUON_RA

import sinh_csv_goc as sg  # noqa: I001  (tools/ ở sys.path nhờ conftest)

GOC = Path(__file__).resolve().parents[2]
THU_MUC = GOC / "tests" / "fixture" / "csv_goc"
MONG_SO_TEP = 11            # 7 csv + 4 json (3 bản ánh xạ + 1 bảng tra)
MONG_SO_CSV = 7


def sha_cay(d: Path) -> dict[str, str]:
    return {p.relative_to(d).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob("*")) if p.is_file()}


def doc(ten: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO((THU_MUC / ten).read_text(encoding="utf-8"))))


def test_dem_tep_da_commit_dung_mau_so():
    cay = sha_cay(THU_MUC)
    assert len(cay) == MONG_SO_TEP, sorted(cay)                      # Đ3: mẫu số ≠ 0
    assert sum(1 for k in cay if k.endswith(".csv")) == MONG_SO_CSV


def test_sinh_lai_hai_lan_cung_sha256_ca_khi_PYTHONHASHSEED_khac_va_khop_tep_da_commit(tmp_path):
    def chay(ra: Path, hat: str) -> None:
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONUTF8": "1", "PYTHONHASHSEED": hat}
        kq = subprocess.run([sys.executable, str(GOC / "tools" / "sinh_csv_goc.py"), "--ra", str(ra)], env=env,
                            capture_output=True, text=True, timeout=120)
        assert kq.returncode == 0, kq.stdout + kq.stderr

    chay(tmp_path / "a", "0")
    chay(tmp_path / "b", "4242")
    a, b, da_commit = sha_cay(tmp_path / "a"), sha_cay(tmp_path / "b"), sha_cay(THU_MUC)
    assert len(a) == MONG_SO_TEP
    assert a == b, "hai lần sinh KHÁC sha256"
    assert a == da_commit, "tệp đã commit ≠ bản sinh lại — chạy `python tools/sinh_csv_goc.py` và commit"


def test_noi_dung_trong_bo_nho_khop_dia():
    nd = sg.sinh_tat_ca()
    assert sorted(nd) == sorted(sha_cay(THU_MUC))
    assert all(hashlib.sha256(v).hexdigest() == sha_cay(THU_MUC)[k] for k, v in nd.items())


def test_quet_pii_0_va_moi_tep_csv_duoc_doc():
    so_doc = so_cho = 0
    for p in sorted(THU_MUC.rglob("*.csv")):
        van = p.read_bytes().decode("utf-8")
        so_doc += 1
        so_cho += len(qp.quet_van_ban(van, qp.so_cn(van)))
    assert so_doc == MONG_SO_CSV                                      # Đ3
    assert so_cho == 0


def test_tep_a_tieu_de_bang_KHUON_RA_va_Debit_Credit_tach_va_co_dong_rong_hang():
    h = doc("bank_transactions_sd1.csv")
    assert tuple(h[0]) == KHUON_RA                                    # tiêu đề ĐO — MỘT chỗ (`sao_ke.KHUON_RA`)
    du_lieu = h[1:]
    assert len(du_lieu) == 25                                         # mong: 24 dòng + 1 dòng rỗng hẳn
    rong = [r for r in du_lieu if not any(c.strip() for c in r)]
    assert len(rong) == 1
    co_no = sum(1 for r in du_lieu if r[3].strip())
    co_co = sum(1 for r in du_lieu if r[4].strip())
    assert co_no > 0 and co_co > 0                                    # Đ3: cả hai vế có dữ liệu
    assert all(not (r[3].strip() and r[4].strip()) for r in du_lieu)  # mỗi dòng chỉ MỘT vế (⇒ Σ đọc được bằng mắt)
    ngay = [r[0] for r in du_lieu if r[0]]
    assert any(int(n.split("/")[0]) > 12 for n in ngay)               # có bằng chứng D/M


def test_tep_b_cung_khuon_a_va_moi_Credit_co_dong_am():
    a, b = doc("bank_transactions_sd1.csv"), doc("bank_transactions_sd4.csv")
    assert a[0] == b[0]                                               # cùng khuôn ⇒ cùng vân tay
    credit = [r[4] for r in b[1:] if r[4].strip()]
    assert len(credit) > 0 and all(c.startswith("-") for c in credit)


def test_tep_c_mot_cot_co_dau_hai_hang_dem_va_co_am_ke_toan():
    h = doc("mot_cot_co_dau_sd5.csv")
    assert h[2][3] == "Amount" and len(h[2]) == 6                     # tiêu đề ở hàng 3 (2 hàng đệm)
    x = [r[3] for r in h[3:]]
    assert any(v.startswith("(") and v.endswith(")") for v in x)      # `(1,500,000)` âm kế toán
    assert any(v.startswith("-") for v in x) and any(v == "" for v in x)


def test_tep_loi_moi_tep_cai_dung_khiem_khuyet():
    h = doc("loi_ngay_ngoai_dang.csv")
    assert h[0] == doc("bank_transactions_sd1.csv")[0]
    xau = [r[0] for r in h[1:] if r[0] and not r[0][:2].isdigit()]
    assert len(xau) == 2                                              # ĐÚNG 2 ô ngày ngoài dạng
    c = doc("loi_sd5_x_bang_0.csv")
    so_0 = [r[3] for r in c[3:] if r[3] in ("0", "0.00")]
    assert len(so_0) == 2                                             # ĐÚNG 2 ô x = 0
    assert all(len(r) < 3 or sum(1 for v in r if v.strip()) < 3 for r in doc("loi_tieu_de_la.csv")[:2])


def test_ban_anh_xa_viet_tay_la_json_hop_le_va_van_tay_khop_tieu_de():
    for ten, td in (("bank_sd1.json", KHUON_RA), ("bank_sd4.json", KHUON_RA), ("mot_cot_sd5.json", tuple(doc("mot_cot_co_dau_sd5.csv")[2]))):
        ban = json.loads((THU_MUC / "anh_xa" / ten).read_text(encoding="utf-8"))
        assert ban["ten_cot_goc"] == list(td), ten
        assert ban["van_tay_khuon"] == sg.van_tay_khuon(list(td)), ten
        assert ban["ho"] == "bank" and ban["nguon_de_xuat"] == "nguoi"
