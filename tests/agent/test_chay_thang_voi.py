# -*- coding: utf-8 -*-
"""`WO-375` AC-3 · AC-4 · AC-5 — `tools/chay_thang_voi.py` trên bộ tháng GIẢ (mô hình GIẢ, ⛔ mạng)."""
from __future__ import annotations

import inspect
import json

import pytest

import chay_agent_voi as cav
import chay_thang_voi as t
import dung_bo_thang as dbt
from tests.agent.bo_thang_gia import nguon_gia


@pytest.fixture(scope="module")
def tc():
    return t._toan_cuc()


@pytest.fixture(scope="module")
def ca():
    c, d, _ = cav.bo_ca(cho_heldout=False)
    return c, d


def _bo(th=None, m="2025-03"):
    th = th or nguon_gia()
    return dbt.dung_bo(dbt.phan_tach(th), m, "2025-11-30", "2025-11")


def _chay(bo, tc, ca, cc_sua=None, monkeypatch=None):
    if cc_sua is not None:
        goc = t.cong_cu_thang
        monkeypatch.setattr(t, "cong_cu_thang", lambda dv, tc_, ca_: cc_sua(goc(dv, tc_, ca_)))
    return t.chay_mot_thang(bo, t.ncc_thang("gia", None, None), tc, ca[0], ca[1])


# ── AC-4 · cấu trúc: đường agent ⛔ nhận đáp án ─────────────────────────────
def test_engine_va_cong_cu_chi_nhan_dau_vao():
    assert list(inspect.signature(t.engine_thang).parameters) == ["dv"]
    assert list(inspect.signature(t.cong_cu_thang).parameters) == ["dv", "tc", "ca"]
    assert list(inspect.signature(t.may_thang).parameters) == ["dv", "tc"]


# ── AC-3 · chạy GIẢ một tháng, so từng dòng/ô ───────────────────────────────
def test_chay_gia_mot_thang_so_tung_o(tc, ca):
    kq = _chay(_bo(), tc, ca)
    assert kq["chuoi"] == "ĐẠT", kq["chuoi"]
    da = kq["dap_an"]
    assert da["dong"] == {"mau_so": 4, "ghep": 4, "khop": 0, "so_thieu_ri": 0, "ri_thua": 0}
    assert da["o"] == {"so": 28, "KHOP": 2, "LECH": 1, "MAY_KHONG_TRA_LOI": 6, "MAY_DIEN_NGUOI_BO_TRONG": 0,
                       "CA_HAI_RONG": 19, "O_LOI": 0}
    assert da["o_theo_khoi"]["hd"]["KHOP"] == 1 and da["o_theo_khoi"]["pay_type"]["LECH"] == 1
    assert da["phai_nguoi_bi_noi"] == 0
    assert da["ccr"] == {"gd_mau_so": 4, "gd_khop": 4, "ri_thieu_ccr": 0, "ccr_thua": 0, "ngay": 31,
                         "ngay_dif_so": 31, "ngay_trong_dung_sai": 31}
    assert kq["ac4"]["so_dau"] == 7 and kq["ac4"]["lot"] == 0 and kq["ac4"]["so_yeu_cau"] > 0
    assert kq["o_chep_thang"] == {"khop": 52, "mau_so": 52, "do": {}}     # voi tháng 42 · nguon bank/so_asis/fps 10
    assert kq["o_chep_toan_cuc"]["khop"] == kq["o_chep_toan_cuc"]["mau_so"] > 0
    assert t.dat_thang(kq) == []


@pytest.mark.parametrize("ma,nhom", [("voi:theo_ky.2025-03.co", "o_chep_thang"), ("nguon:fps.co_ref", "o_chep_thang"),
                                     ("voi:tu_sinh.o", "o_chep_toan_cuc"), ("nguon:hr2024.so_dong", "o_chep_toan_cuc"),
                                     ("hd2:WP-C2.khop", "o_chep_toan_cuc"), ("la:x", "o_chep_toan_cuc")])
def test_nhom_o_thang(ma, nhom):
    assert t.nhom_thang(ma) == nhom


def test_dong_khop_khi_moi_o_khop(tc, ca):
    """Sổ Final = đúng dự đoán của máy trên dòng 0 (bỏ ô người) ⇒ dòng ấy KHỚP — chứng minh `dong.khop` ⛔ chết ở 0."""
    th = nguon_gia()
    th["so"]["RAT"][0][dbt.SO_VT_FINAL["pay_type"]] = None
    kq = _chay(_bo(th), tc, ca)
    assert kq["dap_an"]["dong"]["khop"] == 1


# ── AC-4 · đo lọt ────────────────────────────────────────────────────────────
def test_ac4_dau_dap_an_lot_vao_yeu_cau_la_do(tc, ca, monkeypatch):
    """PHÁ: một công cụ trả kèm một ô Final người gõ ⇒ dấu lọt vào yêu cầu mô hình ⇒ ĐỎ có tên."""
    def sua(cc):
        g = cc["nguon_bank"]
        cc["nguon_bank"] = lambda: {**g(), "nguon:bank.lot": "TAYNGUOI-loai_02"}
        return cc
    kq = _chay(_bo(), tc, ca, sua, monkeypatch)
    assert kq["ac4"]["lot"] >= 1
    assert any("AC-4 lọt" in x for x in t.dat_thang(kq))


def test_ac4_tap_dau_rong_la_khong_do_duoc(tc, ca):
    bo = _bo()
    for x in bo["dap_an"]["itl"]:
        x["final"] = {k: None for k in x["final"]}
    kq = _chay(bo, tc, ca)
    assert kq["ac4"]["so_dau"] == 0
    assert "AC-4 ⛔ đo được (0 dấu đáp án)" in t.dat_thang(kq)


# ── chuỗi dừng ⇒ ⛔ chấm ─────────────────────────────────────────────────────
def test_chuoi_dung_o_a1_thi_khong_cham(tc, ca):
    bo = _bo()
    bo["dau_vao"]["khai"]["so_dong_ri"] = 5                    # khai ≠ đếm ⇒ cổng A1.01 ĐỎ
    kq = _chay(bo, tc, ca)
    assert kq["chuoi"].startswith("DỪNG: DỪNG ở A1_RI/01_nguon_bank")
    assert kq["dap_an"] is None and "⛔ chấm" in kq["dap_an_ly_do"]
    assert t.dat_thang(kq)


def test_phai_nguoi_bi_noi_dem_va_do():
    bo = _bo()
    dd = {x["dong"]: {"hinh": "D", "final": {"hd": "X", "cdt1": None}} for x in bo["dau_vao"]["ri"]}
    da = t.so_dap_an(dd, bo["dau_vao"], bo["dap_an"])
    assert da["phai_nguoi_bi_noi"] == 4
    kq = {"chuoi": "ĐẠT", "ac4": {"so_dau": 1, "lot": 0}, "dap_an": da}
    assert "4 ca phải-để-người bị nối" in t.dat_thang(kq)


@pytest.mark.parametrize("du,fin,lop", [
    ("A", "A", "KHOP"), ("A", "B", "LECH"), (None, "B", "MAY_KHONG_TRA_LOI"), ("A", None, "MAY_DIEN_NGUOI_BO_TRONG"),
    (None, None, "CA_HAI_RONG"), ("A", "#N/A", "O_LOI"), (" A ", "A", "KHOP")])
def test_lop_o(du, fin, lop):
    assert t.lop_o(du, fin) == lop


# ── AC-5 · report chỉ số đếm ────────────────────────────────────────────────
def test_report_chi_so_dem(tc, ca):
    md, js = t.sinh_report([_chay(_bo(), tc, ca)], "gia", "2025-11-30")
    van = md + json.dumps(js, ensure_ascii=False)
    for la in ("TAYNGUOI-", "FT2500", "HD-PM-01", "CDT-PM-01", "1500000", "Chuyen khoan"):
        assert la not in van, la
    assert "| 2025-03 | ĐẠT | 52/52 |" in md and "| 0/7 | " in md


# ── vòng sửa R1 `KQ-377` ─────────────────────────────────────────────────────
def test_R1_01_02_05_report_khung_dau_va_hai_phan(tc, ca):
    """R1-01: khung đầu nói `--that` ⛔ đổi cột độ phủ · R1-02: ⛔ chữ ĐẠT/ĐỎ ở phần ② + câu "khoảng trống = độ phủ"
    · R1-05: điểm mù AC-4 ghi trong report."""
    md, js = t.sinh_report([_chay(_bo(), tc, ca)], "gia", "2025-11-30")
    dau = md.split("## ①")[0]
    for x in ("MÔ HÌNH CHỈ CHÉP", "⛔ ĐỔI các cột ĐỘ PHỦ", "2/7 khối = engine FLS", "5/7 khối = VLOOKUP AS-IS",
              "MID = `None`", "Khoảng trống = ĐỘ PHỦ của engine/FLS, ⛔ agent sai", "Điểm mù AC-4"):
        assert x in dau, x
    phan2 = md.split("## ② ")[1].split("### Lệch")[0]
    assert "| 0/4 | 2/28 | 3/28 |" in phan2                       # dòng khớp · ô KHỚP · độ phủ (KHỚP 2 + LỆCH 1)
    assert "ĐẠT" not in phan2 and "ĐỎ" not in phan2
    assert md.count("**KẾT ①") == 1 and js["do_phu_khong_phai_diem_agent"] is True


def _kq_dat(**ac4):
    return {"chuoi": "ĐẠT", "ac4": {"so_dau": 3, "lot": 0, "so_yeu_cau": 5, **ac4},
            "dap_an": {"dong": {"mau_so": 4}, "o": {"so": 28}, "phai_nguoi_bi_noi": 0}}


def test_R1_03_khong_yeu_cau_nao_la_do():
    assert t.dat_thang(_kq_dat()) == []
    assert "AC-4 ⛔ đo được (0 yêu cầu gửi mô hình được ghi)" in t.dat_thang(_kq_dat(so_yeu_cau=0))


def test_R1_04a_mau_so_dap_an_0_la_do():
    kq = _kq_dat()
    kq["dap_an"]["dong"]["mau_so"] = 0
    assert "mẫu số đáp án 0 (Đ3)" in t.dat_thang(kq)
    kq = _kq_dat()
    kq["dap_an"]["o"]["so"] = 0
    assert "mẫu số đáp án 0 (Đ3)" in t.dat_thang(kq)


def test_R1_04b_khac_tien_te_khong_ghep_ccr():
    ri = [{"ngay": "2025-09-01", "cur": "VND", "no": "100", "co": "0"},
          {"ngay": "2025-09-01", "cur": "USD", "no": "100", "co": "0"}]
    gd = [{"ngay": "2025-09-01", "cur": "USD", "no": "100", "co": "0"},
          {"ngay": "2025-09-01", "cur": "SGD", "no": "100", "co": "0"}]
    assert dbt.ghep_ri_ccr(ri, gd) == (1, 1, 1)


def test_R1_04c_chay_bang_so_dong_engine_dung():
    dv = _bo()["dau_vao"]
    e = t.engine_thang(dv)
    assert e["voi"]["theo_ky"]["2025-03"]["chay"] == 4 and e["voi"]["dat_hd1"]["dem"]["thieu"] == 0
    dv["ri"][2]["no"] = "LOI"                                 # PS Nợ ⛔ phải số ⇒ engine ⛔ dựng dòng ấy
    e = t.engine_thang(dv)
    assert (e["voi"]["theo_ky"]["2025-03"]["co"], e["voi"]["theo_ky"]["2025-03"]["chay"]) == (4, 3)
    assert e["voi"]["dat_hd1"]["dem"]["thieu"] == 1 and len(e["du_doan"]) == 3


# ── CLI ──────────────────────────────────────────────────────────────────────
@pytest.fixture
def cli(tmp_path, monkeypatch):
    tho = tmp_path / "tho.json"
    tho.write_text(json.dumps(nguon_gia(), ensure_ascii=False), encoding="utf-8")
    monkeypatch.setenv(dbt.BIEN, str(tmp_path / "bo"))
    khai = tmp_path / "KHAI.json"
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 0
    monkeypatch.setattr(t, "TM_REPORT", tmp_path / "report")
    return tmp_path, khai


def test_main_gia_moi_thang_ghi_report(cli, capsys):
    tm, khai = cli
    assert t.main(["--khai", str(khai), "--ghi"]) == 0
    out = capsys.readouterr().out
    assert "KẾT ① chép: 1/1 tháng ĐẠT mong" in out
    assert (tm / "report" / "REPORT_THANG.md").exists() and (tm / "report" / "REPORT_THANG.json").exists()


def test_main_thieu_bo_va_van_tay_lech(cli, capsys):
    tm, khai = cli
    assert t.main(["--khai", str(khai), "--bo", "2025-04"]) == 2
    assert "thiếu bộ tháng" in capsys.readouterr().out
    p = tm / "bo" / "2025-03.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["dau_vao"]["ri"][0]["no"] = "1"
    p.write_text(json.dumps(d), encoding="utf-8")
    assert t.main(["--khai", str(khai)]) == 1
    assert "2025-03: vân tay bộ ≠ bản khai" in capsys.readouterr().out


def test_main_that_thieu_chot_exit_2(cli, capsys, monkeypatch):
    tm, khai = cli
    monkeypatch.delenv("FLS_CHO_GOI_API", raising=False)
    assert t.main(["--khai", str(khai), "--that", "--tran-usd", "1", "--tran-usd-thang", "0.5"]) == 2
    assert "CamGoiThat" in capsys.readouterr().out


def test_main_0_thang_exit_2(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv(dbt.BIEN, str(tmp_path / "bo"))
    assert t.main(["--khai", str(tmp_path / "khong.json")]) == 2
    assert "0 tháng (Đ3)" in capsys.readouterr().out


# ── `--that` qua máy chủ OpenRouter GIẢ 127.0.0.1 (⛔ mạng ngoài, ⛔ tiền) — trần + nhật ký mỗi lối thoát ──────
MT_GIA = {"FLS_CHO_GOI_API": "1", "FLS_NHA_CUNG_CAP": "openrouter", "OPENROUTER_API_KEY": "khoa-gia-bai-thu",
          "FLS_OPENROUTER_DU_LIEU_XAC_NHAN": "1"}


@pytest.fixture
def cli2(tmp_path, monkeypatch):
    """Hai tháng ĐỦ ba nguồn: 2025-04 nhận DIF số cho 2 ngày ≤ ngày sống cuối."""
    th = nguon_gia()
    th["ccr"]["dif"][31:61] = [0.0] * 30
    tho = tmp_path / "tho.json"
    tho.write_text(json.dumps(th, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setenv(dbt.BIEN, str(tmp_path / "bo"))
    khai = tmp_path / "KHAI.json"
    assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 0
    assert sorted(json.loads(khai.read_text(encoding="utf-8"))["bo"]) == ["2025-03", "2025-04"]
    return tmp_path, khai


def _ncc_openrouter_gia(monkeypatch, goc):
    from fls.agent import chuoi as ch
    from fls.agent import mo_hinh as mh

    def f(che_do, tran, nk):
        assert che_do == "that"
        return {dn.ma: mh.OpenRouterChat(dn.mo_hinh, True, tran_usd=tran, nhat_ky=nk, moi_truong=dict(MT_GIA),
                                         goc_api=goc, ngu=lambda s: None)
                for dn in ch.AGENT if ch.can_mo_hinh(dn.ma)}
    monkeypatch.setattr(t, "ncc_thang", f)


def test_that_gia_hai_thang_nhat_ky_moi_thang(cli2, monkeypatch, capsys):
    import openrouter_gia as og
    tm, khai = cli2
    with og.may_chu_gia() as (goc, tt):
        _ncc_openrouter_gia(monkeypatch, goc)
        assert t.main(["--khai", str(khai), "--that", "--tran-usd", "5", "--tran-usd-thang", "2"]) == 0
    assert "KẾT ① chép: 2/2 tháng ĐẠT mong" in capsys.readouterr().out
    nk = sorted((tm / "nhat_ky").glob("*_thang_*.json"))
    assert [p.name.split("_thang_")[1] for p in nk] == ["2025-03.json", "2025-04.json"]
    for p in nk:
        d = json.loads(p.read_text(encoding="utf-8"))
        assert d["tong"]["so_goi"] > 0 and "loi" not in d
        assert "TAYNGUOI-" not in p.read_text(encoding="utf-8")        # nhật ký CHỈ số đếm + vân tay
    assert len(tt.yeu_cau) == sum(json.loads(p.read_text(encoding="utf-8"))["tong"]["so_goi"] for p in nk)


def test_that_gia_vuot_tran_dung_co_ten_va_ghi_nhat_ky(cli2, monkeypatch, capsys):
    import openrouter_gia as og
    tm, khai = cli2
    with og.may_chu_gia() as (goc, _tt):
        _ncc_openrouter_gia(monkeypatch, goc)
        assert t.main(["--khai", str(khai), "--that", "--tran-usd", "0.0000001", "--tran-usd-thang", "2"]) == 1
    out = capsys.readouterr().out
    assert "VuotTran" in out and "2025-04: ⛔ chạy — trần TỔNG" in out
    nk = sorted((tm / "nhat_ky").glob("*_thang_*.json"))
    assert len(nk) == 1 and "VuotTran" in json.loads(nk[0].read_text(encoding="utf-8"))["loi"]


# ── R2 KQ-378 §5 — bài đề xuất của người kiểm R2, orchestrator chép vào lúc gộp (chủ 30/11: tối đa 2 vòng kiểm) ──
def test_P1_tran_thang_chat_hon_tran_tong_la_do(cli2, monkeypatch, capsys):          # R2-01 · giết O7
    import openrouter_gia as og
    with og.may_chu_gia() as (goc, _tt):
        _ncc_openrouter_gia(monkeypatch, goc)
        rc = t.main(["--khai", str(cli2[1]), "--that", "--tran-usd", "5", "--tran-usd-thang", "0.0000001"])
    out = capsys.readouterr().out
    assert rc == 1 and "VuotTran" in out and "2025-03" in out and "2025-04" in out, out


def test_P2_ket_chep_dem_dung_thang_do(tc, ca):                                       # R2-02 · giết C5 + O14
    import copy
    tot = _chay(_bo(), tc, ca)
    xau = copy.deepcopy(tot)
    xau["thang"], xau["ac4"]["so_yeu_cau"] = "2025-04", 0
    md, js = t.sinh_report([tot, xau], "gia", "2025-11-30")
    assert "**KẾT ① (chép + an toàn): 1/2 tháng ĐẠT**" in md and js["ket_chep"] == {"dat": 1, "so_thang": 2}
