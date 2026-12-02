# -*- coding: utf-8 -*-
"""`WO-427` — `chay_lo_goc --lo-id N --buoc …` ĐẦU–CUỐI bằng HÀM THẬT của làn A (`nhan_khuon` · `chuan_hoa`) · B (`de_xuat`) ·
C (`lo_repo` + di trú `0030`) trên kho TEST (PostgreSQL thật), tệp gốc = `tests/fixture/csv_goc/` (làn A, tổng hợp, 0 đồng).

Luồng người dùng: tải tệp gốc + RI FPS ⇒ Job `de_xuat` (bản `DE_XUAT` hiện ở `doc_lo.ban_de_xuat`) ⇒ người DUYỆT (lưu bản
`DA_DUYET`) ⇒ Job `chay` ⇒ `ri` + `ra` trong kho. Mỗi bài mở MỘT lô mới (kho chỉ-thêm; `fls_test` dựng lại đầu phiên pytest).
"""
from __future__ import annotations

import csv
import io
from pathlib import Path

import psycopg
import pytest

import chay_lo_goc as clg
import sinh_lo_gia as sinh
from fls.db.kho import dsn_test
from fls.repo import lo_repo as L

pytestmark = pytest.mark.pg

GOC = Path(__file__).resolve().parents[2]
CSV_GOC = GOC / "tests" / "fixture" / "csv_goc"


@pytest.fixture()
def moi_truong(monkeypatch, tmp_path):
    monkeypatch.setenv("PG_DSN", dsn_test())
    monkeypatch.setenv("PG_DSN_GHI", dsn_test())
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(clg, "HAM", None)               # ⛔ giả: nạp hàm THẬT của làn A/B
    monkeypatch.setattr(clg, "LO_REPO", None)
    monkeypatch.setattr(clg, "KET_NOI", None)
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        yield c


def _goc_va_fps(so_bank: int = 40) -> tuple[bytes, bytes]:
    """(bank GỐC, FPS RI) cùng MỘT lô tổng hợp của `sinh_lo_gia` (⛔ tiền thật): bank gốc mang ĐÚNG tiêu đề của fixture làn A
    (`bank_transactions_sd1.csv`: Debit/Credit tách · `Reference number` · `Source` hình `a | MÃ_tên_hậu tố`) và ngày `D/M/YYYY`;
    `Reference number` = `Số chứng từ` ⇒ khớp `Reference number` của FPS (PM line nối được) · phần còn lại là ca ghép theo nội dung.
    ⚠ Dùng fixture bank 24 dòng của A trực tiếp ⇒ chuỗi DỪNG ở cổng A2.04/A4 (0 ca · `dong_theo_hinh` KHONG_DO_DUOC) — ghi ở `BG-428`:
    chuỗi cần lô có ca; đó là ràng buộc CÓ SẴN của `chay_ri_thang`, ⛔ của làn D."""
    cac = sinh.sinh_cac_ho("2026-09", hat=7, so_bank=so_bank)
    td = cac["bank"][2]
    vt = {c: i for i, c in enumerate(td) if c}
    dau = (CSV_GOC / "bank_transactions_sd1.csv").read_text(encoding="utf-8").splitlines()[0]
    hang = [next(csv.reader([dau]))]
    for r in cac["bank"][3:]:
        ng = r[vt["Ngày chứng từ"]].split("-")
        hang.append([f"{ng[2]}/{ng[1]}/{ng[0]}", r[vt["Diễn giải"]], r[vt["Đơn vị tiền tệ"]], r[vt["PS Nợ"]], r[vt["PS Có"]],
                     r[vt["Số chứng từ"]], f"a | SYN00{1 + len(hang) % 3}_aaa aaa_aaaaaaaaa", str(len(hang)), "", ""])
    goc, fps = io.StringIO(), io.StringIO()
    csv.writer(goc, lineterminator="\n").writerows(hang)
    csv.writer(fps, lineterminator="\n").writerows(cac["p100"])
    return goc.getvalue().encode("utf-8"), fps.getvalue().encode("utf-8")


SO_BANK = 40


def _lo_hai_tep(c) -> int:
    goc, fps = _goc_va_fps(SO_BANK)
    lo = L.tao_lo(c, "202609", actor="thu")
    L.them_tep(c, lo, "goc", "bank_goc.csv", goc, actor="thu")
    L.them_tep(c, lo, "goc", "fps.csv", fps, actor="thu")
    return lo


def _ban_viet_tay() -> dict:
    """Bản ánh xạ VIẾT TAY của làn A (`anh_xa/bank_sd1.json`, cùng tiêu đề với bank gốc ở đây) ⇒ người DUYỆT."""
    import json
    return {**json.loads((CSV_GOC / "anh_xa" / "bank_sd1.json").read_text(encoding="utf-8")), "trang_thai": "DA_DUYET"}


def test_de_xuat_that_khop_hop_dong_hoac_do_co_ten(moi_truong, capsys):
    """Bước `de_xuat` với `de_xuat` THẬT của làn B. Quyết orchestrator 02/12: vân tay của `nhan` là NGUỒN SỰ THẬT ⇒ B còn lệch (16 hex ≠
    64 hex · `ly_do` chuỗi) thì ĐỎ `LOI_HOP_DONG` (exit 2) + sự kiện LOI; B đã sửa ⇒ exit 0 + bản `DE_XUAT` hiện ở `ban_de_xuat`.
    Bài chấp nhận CẢ HAI và ghi lại là cái nào (⛔ xanh giả: mỗi nhánh có khẳng định riêng)."""
    c = moi_truong
    lo = _lo_hai_tep(c)
    ma = clg.main(["--lo-id", str(lo), "--buoc", "de_xuat"])
    out = capsys.readouterr().out
    d = L.doc_lo(c, lo)
    if ma == 0:
        assert [s["loai"] for s in d["su_kien"]] == ["TAO", "TAI_TEP", "TAI_TEP", "DE_XUAT_XONG"]
        assert len(d["ban_de_xuat"]) == 1 and d["ban_de_xuat"][0]["ban"]["trang_thai"] == "DE_XUAT"
    else:
        assert ma == 2 and "LOI_HOP_DONG" in out, out[-1500:]
        assert [s["loai"] for s in d["su_kien"]][-1] == "LOI" and d["ban_de_xuat"] == []


def test_chay_dau_cuoi_ham_that_ban_viet_tay_cua_A(moi_truong, capsys):
    c = moi_truong
    lo = _lo_hai_tep(c)
    # `chay` khi CHƯA duyệt ⇒ exit 3 + sự kiện LOI mang luật R-ANHXA-02 (⛔ gọi `de_xuat`)
    assert clg.main(["--lo-id", str(lo), "--buoc", "chay"]) == 3
    sk = L.doc_lo(c, lo)["su_kien"]
    assert [s["loai"] for s in sk][-2:] == ["CHAY", "LOI"] and "R-ANHXA-02" in sk[-1]["chi_tiet"]["luat"]
    assert [t for t in L.doc_lo(c, lo)["tep"] if t["vai"] in ("ri", "ra")] == []
    # người DUYỆT (lưu phiên bản DA_DUYET) ⇒ `chay`
    L.luu_ban_anh_xa(c, _ban_viet_tay(), actor="nguoi.duyet")
    capsys.readouterr()
    ma = clg.main(["--lo-id", str(lo), "--buoc", "chay"])
    out = capsys.readouterr().out
    assert ma == 0, out[-3000:]
    d = L.doc_lo(c, lo)
    assert [s["loai"] for s in d["su_kien"]][-2:] == ["CHAY", "XONG"] and d["trang_thai"] == "XONG"
    ten = {v: sorted(t["ten"] for t in d["tep"] if t["vai"] == v) for v in ("ri", "ra")}
    assert ten["ri"] == ["bank_goc.ri.csv", "fps.csv"], ten
    assert ten["ra"] == ["BAO_CAO_2026-09.md", "CCR_2026-09.csv", "ITL_ADJUST_2026-09.csv", "ITL_ADJUST_2026-09_NGUON.csv"], ten
    itl = next(L.doc_tep(c, t["tep_id"])["noi_dung"] for t in d["tep"] if t["ten"] == "ITL_ADJUST_2026-09.csv")
    assert itl.decode("utf-8").count("\n") == 1 + SO_BANK            # tiêu đề + 40 dòng bank (Đ3: mẫu số)
    # Σ ĐỘC LẬP: tiền trong ITL = tiền trong tệp gốc (đọc lại từ chính `sinh_lo_gia`, ⛔ qua `chuan_hoa`) — Decimal, ⛔ float
    from decimal import Decimal
    rows = list(csv.reader(io.StringIO(itl.decode("utf-8"))))
    ix = {c: i for i, c in enumerate(rows[0])}
    bank = sinh.sinh_cac_ho("2026-09", hat=7, so_bank=SO_BANK)["bank"]
    tb = {c: i for i, c in enumerate(bank[2]) if c}
    for cot in ("PS Nợ", "PS Có"):
        mong = sum((Decimal(r[tb[cot]]) for r in bank[3:] if r[tb[cot]]), Decimal(0))
        co = sum((Decimal(r[ix[cot]]) for r in rows[1:] if r[ix[cot]]), Decimal(0))
        assert mong > 0 and co == mong, (cot, co, mong)                   # mẫu số: Σ > 0 (Đ3)
    # chạy LẠI ⇒ cùng nội dung ⇒ TepTrung bị bỏ qua, vẫn exit 0 (chỉ-thêm, ⛔ nhân đôi)
    capsys.readouterr()
    assert clg.main(["--lo-id", str(lo), "--buoc", "chay"]) == 0
    assert "BỎ QUA" in capsys.readouterr().out


def test_lo_khong_ton_tai_do_ten(moi_truong, capsys):
    assert clg.main(["--lo-id", "999999999", "--buoc", "chay"]) == 2 and "⛔ tồn tại" in capsys.readouterr().out


def test_lo_rong_do_va_ghi_su_kien_loi(moi_truong, capsys):
    lo = L.tao_lo(moi_truong, "202609", actor="thu")
    assert clg.main(["--lo-id", str(lo), "--buoc", "chay"]) == 2
    sk = L.doc_lo(moi_truong, lo)["su_kien"]
    assert [s["loai"] for s in sk] == ["TAO", "LOI"] and sk[-1]["chi_tiet"]["buoc"] == "chay"
