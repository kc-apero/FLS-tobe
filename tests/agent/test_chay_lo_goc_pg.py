# -*- coding: utf-8 -*-
"""`WO-427` — `chay_lo_goc --lo-id N --buoc …` ĐẦU–CUỐI bằng HÀM THẬT của làn A (`nhan_khuon` · `chuan_hoa`) · B (`de_xuat`) ·
C (`lo_repo` + di trú `0030`) trên kho TEST (PostgreSQL thật), tệp gốc = `tests/fixture/csv_goc/` (làn A, tổng hợp, 0 đồng).

Luồng người dùng: tải tệp gốc + RI FPS ⇒ Job `de_xuat` (bản `DE_XUAT` hiện ở `doc_lo.ban_de_xuat`) ⇒ người DUYỆT (lưu bản
`DA_DUYET`) ⇒ Job `chay` ⇒ `ri` + `ra` trong kho. Mỗi bài mở MỘT lô mới (kho chỉ-thêm; `fls_test` dựng lại đầu phiên pytest).
"""
from __future__ import annotations

import csv
import io
import uuid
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


def _ho_goi_y_cua_lo_gia(conn, lo_id) -> dict:
    """GIẢ ĐÚNG chữ ký `lo_repo.ho_goi_y_cua_lo(conn, lo_id) -> {tep_id: họ | None}` (WO-431, làn C): sự kiện `TAI_TEP`/`DOI_HO` mang
    `chi_tiet = {tep_id, ho_goi_y}`; bản MỚI NHẤT theo `sk_id` thắng. Thay bằng hàm THẬT khi `C0212` gộp (bài tự bỏ giả)."""
    ra: dict = {}
    for x in L.doc_lo(conn, lo_id)["su_kien"]:
        ct = x["chi_tiet"] or {}
        if x["loai"] in ("TAI_TEP", "DOI_HO") and "tep_id" in ct and "ho_goi_y" in ct:
            ra[int(ct["tep_id"])] = ct["ho_goi_y"]
    return ra


def _dat_goi_y(c, lo: int, ten: str, ho: str | None) -> int:
    """Ghi gợi ý họ của tệp `ten`: sự kiện `DOI_HO` (khi hợp đồng K4 đã có) — chưa có ⇒ một `TAI_TEP` mới (cùng khoá, cùng luật newest-wins)."""
    from fls.nap_csv import khuon_anh_xa as K
    tep_id = next(t["tep_id"] for t in L.doc_lo(c, lo)["tep"] if t["ten"] == ten and t["vai"] == "goc")
    L.them_su_kien(c, lo, "DOI_HO" if "DOI_HO" in K.SU_KIEN_LO else "TAI_TEP", {"tep_id": tep_id, "ten": ten, "ho_goi_y": ho}, actor="web")
    return tep_id


@pytest.fixture()
def moi_truong(monkeypatch, tmp_path):
    monkeypatch.setenv("PG_DSN", dsn_test())
    monkeypatch.setenv("PG_DSN_GHI", dsn_test())
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(clg, "HAM", None)               # ⛔ giả: nạp hàm THẬT của làn A/B
    monkeypatch.setattr(clg, "LO_REPO", None)
    monkeypatch.setattr(clg, "KET_NOI", None)
    if not hasattr(L, "ho_goi_y_cua_lo"):                # làn C (WO-431) chưa gộp ⇒ GIẢ ĐÚNG chữ ký, ĐỌC sự kiện THẬT của kho
        monkeypatch.setattr(L, "ho_goi_y_cua_lo", _ho_goi_y_cua_lo_gia, raising=False)
    with psycopg.connect(dsn_test(), autocommit=True) as c:
        yield c


def _goc_va_fps(so_bank: int = 40, cot_rieng: str = "") -> tuple[bytes, bytes]:
    """(bank GỐC, FPS RI) cùng MỘT lô tổng hợp của `sinh_lo_gia` (⛔ tiền thật): bank gốc mang ĐÚNG tiêu đề của fixture làn A
    (`bank_transactions_sd1.csv`: Debit/Credit tách · `Reference number` · `Source` hình `a | MÃ_tên_hậu tố`) và ngày `D/M/YYYY`;
    `Reference number` = `Số chứng từ` ⇒ khớp `Reference number` của FPS (PM line nối được) · phần còn lại là ca ghép theo nội dung.
    ⚠ Dùng fixture bank 24 dòng của A trực tiếp ⇒ chuỗi DỪNG ở cổng A2.04/A4 (0 ca · `dong_theo_hinh` KHONG_DO_DUOC) — ghi ở `BG-428`:
    chuỗi cần lô có ca; đó là ràng buộc CÓ SẴN của `chay_ri_thang`, ⛔ của làn D."""
    cac = sinh.sinh_cac_ho("2026-09", hat=7, so_bank=so_bank)
    td = cac["bank"][2]
    vt = {c: i for i, c in enumerate(td) if c}
    dau = (CSV_GOC / "bank_transactions_sd1.csv").read_text(encoding="utf-8").splitlines()[0]
    hang = [next(csv.reader([dau])) + ([cot_rieng] if cot_rieng else [])]          # `cot_rieng` ⇒ khuôn DUY NHẤT của bài (kho chỉ-thêm)
    for r in cac["bank"][3:]:
        ng = r[vt["Ngày chứng từ"]].split("-")
        hang.append([f"{ng[2]}/{ng[1]}/{ng[0]}", r[vt["Diễn giải"]], r[vt["Đơn vị tiền tệ"]], r[vt["PS Nợ"]], r[vt["PS Có"]],
                     r[vt["Số chứng từ"]], f"a | SYN00{1 + len(hang) % 3}_aaa aaa_aaaaaaaaa", str(len(hang)), "", ""] + ([""] if cot_rieng else []))
    goc, fps = io.StringIO(), io.StringIO()
    csv.writer(goc, lineterminator="\n").writerows(hang)
    csv.writer(fps, lineterminator="\n").writerows(cac["p100"])
    return goc.getvalue().encode("utf-8"), fps.getvalue().encode("utf-8")


SO_BANK = 40


def _lo_hai_tep(c) -> int:
    """MỖI lô một khuôn bank RIÊNG (cột phụ có hậu tố ngẫu nhiên): bản ánh xạ lưu ở kho CHỈ-THÊM theo vân tay khuôn nên bài trước
    duyệt khuôn ⇒ bài sau thấy `DA_DUYET` (rò trạng thái giữa các bài — đo khi viết bài)."""
    goc, fps = _goc_va_fps(SO_BANK, "Ghi chú " + uuid.uuid4().hex[:12])
    lo = L.tao_lo(c, "202609", actor="thu")
    L.them_tep(c, lo, "goc", "bank_goc.csv", goc, actor="thu")
    L.them_tep(c, lo, "goc", "fps.csv", fps, actor="thu")
    return lo


def _ban_viet_tay(c, lo: int) -> dict:
    """Bản ánh xạ VIẾT TAY của làn A (`anh_xa/bank_sd1.json`) cho bank gốc của lô: tiêu đề lô = tiêu đề fixture + MỘT cột phụ ⇒ chỉ
    `van_tay_khuon` · `ten_cot_goc` đổi theo (vân tay lấy từ CHÍNH `nhan_khuon.nhan`, nguồn sự thật); `cot` · phép · quy tắc dấu giữ."""
    import json
    from fls.nap_csv.nhan_khuon import nhan
    nd = next(t for t in L.tep_goc_cua_lo(c, lo) if t["ten"] == "bank_goc.csv")["noi_dung"]
    n = nhan(nd, "bank_goc.csv", {})
    return {**json.loads((CSV_GOC / "anh_xa" / "bank_sd1.json").read_text(encoding="utf-8")), "trang_thai": "DA_DUYET",
            "van_tay_khuon": n["van_tay_khuon"], "ten_cot_goc": n["ten_cot_goc"]}


def test_de_xuat_that_roi_duyet_de_xuat_roi_chay__luong_nguoi_dung_tron_ven(moi_truong, capsys):
    """Luồng THẬT trọn vẹn với `de_xuat` của làn B (đã khớp hợp đồng: vân tay 64 hex của `nhan` + `ly_do` dạng map — B0212 4577b18):
    `de_xuat` ⇒ bản DE_XUAT ở `ban_de_xuat` ⇒ người duyệt CHÍNH bản đề xuất ⇒ `chay` ⇒ Σ khớp tệp gốc."""
    c = moi_truong
    lo = _lo_hai_tep(c)
    ma = clg.main(["--lo-id", str(lo), "--buoc", "de_xuat"])
    out = capsys.readouterr().out
    assert ma == 0, out[-1500:]
    d = L.doc_lo(c, lo)
    assert [s["loai"] for s in d["su_kien"]] == ["TAO", "TAI_TEP", "TAI_TEP", "DE_XUAT_XONG"]
    assert len(d["ban_de_xuat"]) == 1 and d["ban_de_xuat"][0]["ban"]["trang_thai"] == "DE_XUAT"   # mẫu số 1 khuôn mới (Đ3)
    L.luu_ban_anh_xa(c, {**d["ban_de_xuat"][0]["ban"], "trang_thai": "DA_DUYET"}, actor="nguoi.duyet")
    capsys.readouterr()
    assert clg.main(["--lo-id", str(lo), "--buoc", "chay"]) == 0, capsys.readouterr().out[-2500:]
    d = L.doc_lo(c, lo)
    assert d["trang_thai"] == "XONG"
    itl = next(L.doc_tep(c, t["tep_id"])["noi_dung"] for t in d["tep"] if t["ten"] == "ITL_ADJUST_2026-09.csv")
    assert itl.decode("utf-8").count("\n") == 1 + SO_BANK


def test_chay_dau_cuoi_ham_that_ban_viet_tay_cua_A(moi_truong, capsys):
    c = moi_truong
    lo = _lo_hai_tep(c)
    # `chay` khi CHƯA duyệt ⇒ exit 3 + sự kiện LOI mang luật R-ANHXA-02 (⛔ gọi `de_xuat`)
    assert clg.main(["--lo-id", str(lo), "--buoc", "chay"]) == 3
    sk = L.doc_lo(c, lo)["su_kien"]
    assert [s["loai"] for s in sk][-2:] == ["CHAY", "LOI"] and "R-ANHXA-02" in sk[-1]["chi_tiet"]["luat"]
    assert [t for t in L.doc_lo(c, lo)["tep"] if t["vai"] in ("ri", "ra")] == []
    # người DUYỆT (lưu phiên bản DA_DUYET) ⇒ `chay`
    L.luu_ban_anh_xa(c, _ban_viet_tay(c, lo), actor="nguoi.duyet")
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


def test_R1_03_ngoai_le_giua_chung_lo_ve_trang_thai_LOI_khong_ket_CHO_CHAY(moi_truong, monkeypatch, capsys):
    """Ca R1 đo: Job nổ giữa chừng ⇒ lô kẹt `CHO_CHAY` vĩnh viễn (API 409). Nay: sự kiện cuối là `LOI` (buoc + luat có tên lớp lỗi),
    kho THẬT (`doc_lo.trang_thai`) báo `LOI` ⇒ người dùng chạy lại được."""
    c = moi_truong
    lo = _lo_hai_tep(c)
    L.them_su_kien(c, lo, "CHO_CHAY", {}, actor="web")                   # API ghi TRƯỚC khi kích Job
    assert L.doc_lo(c, lo)["trang_thai"] == "CHO_CHAY"                  # mẫu số: đang ở trạng thái kẹt

    def nhan_no(nd, ten, ban):
        raise RuntimeError("giá trị nhạy cảm 0011223344")
    from fls.nap_csv.chuan_hoa import chuan_hoa
    from fls.nap_csv.de_xuat_anh_xa import de_xuat
    monkeypatch.setattr(clg, "HAM", clg.HamLan(nhan=nhan_no, chuan_hoa=chuan_hoa, de_xuat=de_xuat))
    assert clg.main(["--lo-id", str(lo), "--buoc", "chay"]) == 1
    d = L.doc_lo(c, lo)
    assert d["trang_thai"] == "LOI" and d["buoc_loi"] == "chay", (d["trang_thai"], d["su_kien"][-2:])
    luat = d["su_kien"][-1]["chi_tiet"]["luat"]
    assert luat.startswith("JOB_NGOAI_LE: RuntimeError") and "0011223344" not in luat


def test_R2_N1_ban_da_duyet_no_tren_kho_that_lo_ve_LOI(moi_truong, monkeypatch):
    """Ca E5a của R2: `lo_repo.ban_da_duyet` ném lỗi (vd `fls_doc` thiếu quyền) ⇒ lô đang `CHO_CHAY` phải về `LOI`, ⛔ kẹt."""
    c = moi_truong
    lo = _lo_hai_tep(c)
    L.them_su_kien(c, lo, "CHO_CHAY", {}, actor="web")
    assert L.doc_lo(c, lo)["trang_thai"] == "CHO_CHAY"

    def no(conn):
        raise RuntimeError("GIA_TRI_O=0123456789")
    monkeypatch.setattr(L, "ban_da_duyet", no)
    assert clg.main(["--lo-id", str(lo), "--buoc", "chay"]) == 1
    d = L.doc_lo(c, lo)
    assert d["trang_thai"] == "LOI" and d["buoc_loi"] == "chay"
    assert "0123456789" not in d["su_kien"][-1]["chi_tiet"]["luat"]


def test_de_xuat_that_tep_giua_h1000_quy_tac_dau_None_2_ban_luu_1_do(moi_truong, monkeypatch, capsys):
    """Ca đo thật lô 43582 trên KHO THẬT: tệp GIỮA cho bản `quy_tac_dau=None` ⇒ `lo_repo` từ chối. Nay: 2 bản lưu + 1 tệp ĐỎ có tên,
    sự kiện `DE_XUAT_XONG` (⛔ `LOI` cả lượt), `doc_lo.ban_de_xuat` thấy đúng 2 bản."""
    c = moi_truong
    lo = L.tao_lo(c, "202609", actor="thu")
    for ten in ("a_bank.csv", "b_hr.csv", "c_cash.csv"):
        goc, _ = _goc_va_fps(SO_BANK, "Ghi chú " + uuid.uuid4().hex[:12])
        L.them_tep(c, lo, "goc", ten, goc, actor="thu")
    from fls.nap_csv.chuan_hoa import chuan_hoa
    from fls.nap_csv.de_xuat_anh_xa import de_xuat
    from fls.nap_csv.nhan_khuon import nhan

    def de_xuat_hr(nd, ten, ky, ncc):
        b = de_xuat(nd, ten, ky, ncc)
        if ten == "b_hr.csv":
            b["quy_tac_dau"] = None
        return b
    monkeypatch.setattr(clg, "HAM", clg.HamLan(nhan=nhan, chuan_hoa=chuan_hoa, de_xuat=de_xuat_hr))
    ma = clg.main(["--lo-id", str(lo), "--buoc", "de_xuat"])
    out = capsys.readouterr().out
    assert ma == 0, out[-1500:]
    d = L.doc_lo(c, lo)
    assert d["su_kien"][-1]["loai"] == "DE_XUAT_XONG" and d["trang_thai"] == "DE_XUAT_XONG"
    ct = d["su_kien"][-1]["chi_tiet"]
    assert ct["so_tep"] == 3 and ct["so_khuon_moi"] == 2 and ct["so_tep_do"] == 1 and "b_hr.csv" in ct["tep_do"][0]
    assert len(d["ban_de_xuat"]) == 2                                          # kho THẬT: hai bản hiện ở màn Duyệt


# ═════════════════════════ WO-431 · gợi ý HỌ trên KHO THẬT ═════════════════════════
def _de_xuat_ghi(goi: list):
    """`de_xuat` THẬT (làn B). `ho=` là tham số MỚI của làn B (WO-431): đã có ⇒ gọi thẳng; CHƯA có ⇒ GIẢ ĐÚNG chữ ký — dựng bản họ ấy từ
    vân tay THẬT của `nhan` + `LUOC_DO[ho]` (đủ cho bài canh DÂY: họ vào `de_xuat` → họ được LƯU)."""
    import inspect
    from fls.nap_csv.de_xuat_anh_xa import de_xuat as that
    from fls.nap_csv.nhan_khuon import nhan
    co_ho = "ho" in inspect.signature(that).parameters

    def de_xuat(nd, ten, ky, ncc, **kw):
        goi.append((ten, dict(kw)))
        if "ho" in kw and not co_ho:
            from tests.agent import ham_lan_gia as gg
            n = nhan(nd, ten, {})
            return {**gg.ban_cho(n["van_tay_khuon"], kw["ho"], n["hang_tieu_de"]), "nguon_de_xuat": "GIA_CHO_B_WO431"}
        return that(nd, ten, ky, ncc, **kw)
    return de_xuat


def _ham_that(monkeypatch, goi: list):
    from fls.nap_csv.chuan_hoa import chuan_hoa
    from fls.nap_csv.nhan_khuon import nhan
    monkeypatch.setattr(clg, "HAM", clg.HamLan(nhan=nhan, chuan_hoa=chuan_hoa, de_xuat=_de_xuat_ghi(goi)))


def _lo_mot_tep_bank(c) -> int:
    goc, _ = _goc_va_fps(SO_BANK, "Ghi chú " + uuid.uuid4().hex[:12])
    lo = L.tao_lo(c, "202609", actor="thu")
    L.them_tep(c, lo, "goc", "so-chi-pm.csv", goc, actor="thu")
    return lo


def test_WO431_goi_y_p100_vao_de_xuat_va_ban_luu_ho_FPS(moi_truong, monkeypatch, capsys):
    """Ca đo thật: tệp `so-chi-pm` (chủ dùng làm FPS) từng bị đề xuất họ BANK. Chủ chọn p100 ⇒ `de_xuat(…, ho="p100")` ⇒ bản lưu ở kho THẬT
    là họ FPS (K1: `fps`), qua `lo_repo.kiem_ban`; `doc_lo.ban_de_xuat` thấy bản ấy."""
    c = moi_truong
    lo = _lo_mot_tep_bank(c)
    _dat_goi_y(c, lo, "so-chi-pm.csv", "p100")
    goi: list = []
    _ham_that(monkeypatch, goi)
    assert clg.main(["--lo-id", str(lo), "--buoc", "de_xuat"]) == 0, capsys.readouterr().out[-1200:]
    assert goi == [("so-chi-pm.csv", {"ho": "p100"})]
    d = L.doc_lo(c, lo)
    assert len(d["ban_de_xuat"]) == 1 and d["ban_de_xuat"][0]["ban"]["ho"] in ("fps", "p100"), d["ban_de_xuat"]
    assert d["su_kien"][-1]["loai"] == "DE_XUAT_XONG"


def test_WO431_DOI_HO_luot_sau_dung_goi_y_moi(moi_truong, monkeypatch, capsys):
    """Đổi họ sau khi đã đề xuất ⇒ lượt `de_xuat` SAU gọi `de_xuat(…, ho=<họ mới>)` (bản MỚI NHẤT theo `sk_id` thắng); lượt đầu ⛔ bị sót."""
    c = moi_truong
    lo = _lo_mot_tep_bank(c)
    goi: list = []
    _ham_that(monkeypatch, goi)
    _dat_goi_y(c, lo, "so-chi-pm.csv", "p100")
    assert clg.main(["--lo-id", str(lo), "--buoc", "de_xuat"]) == 0
    _dat_goi_y(c, lo, "so-chi-pm.csv", "bank")                       # chủ ĐỔI họ
    capsys.readouterr()
    assert clg.main(["--lo-id", str(lo), "--buoc", "de_xuat"]) == 0, capsys.readouterr().out[-800:]
    assert [kw for _, kw in goi] == [{"ho": "p100"}, {"ho": "bank"}]  # mẫu số: 2 lượt
    ban = L.doc_lo(c, lo)["ban_de_xuat"][0]["ban"]
    assert ban["ho"] == "bank"                                        # phiên bản mới nhất của vân tay là họ MỚI


def test_WO431_R_HO_01_tren_kho_that_RI_p100_chu_chon_bank(moi_truong, monkeypatch, capsys):
    c = moi_truong
    lo = L.tao_lo(c, "202609", actor="thu")
    _, fps = _goc_va_fps(SO_BANK)
    L.them_tep(c, lo, "goc", "fps.csv", fps, actor="thu")
    _dat_goi_y(c, lo, "fps.csv", "bank")
    goi: list = []
    _ham_that(monkeypatch, goi)
    assert clg.main(["--lo-id", str(lo), "--buoc", "de_xuat"]) == 2
    d = L.doc_lo(c, lo)
    assert d["trang_thai"] == "LOI" and "R-HO-01: chủ chọn bank · tiêu đề khớp RI p100" in d["su_kien"][-1]["chi_tiet"]["luat"]
    assert goi == [] and d["ban_de_xuat"] == []                       # ⛔ đi tiếp như RI, ⛔ đề xuất


def test_WO431_khong_goi_y_giu_hanh_vi_cu_khong_truyen_ho(moi_truong, monkeypatch, capsys):
    c = moi_truong
    lo = _lo_mot_tep_bank(c)
    goi: list = []
    _ham_that(monkeypatch, goi)
    assert clg.main(["--lo-id", str(lo), "--buoc", "de_xuat"]) == 0
    assert goi == [("so-chi-pm.csv", {})]
