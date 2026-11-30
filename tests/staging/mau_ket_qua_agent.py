# -*- coding: utf-8 -*-
"""Sinh tệp MẪU của BA loại báo cáo agent + nhật ký lời gọi — bằng CHÍNH các công cụ (`WO-383` AC-5).

    python -m tests.staging.mau_ket_qua_agent <thư mục ra>          # (cwd = gốc repo) — dùng cho ảnh chụp BG-384

⛔ dữ liệu thật, ⛔ mạng, ⛔ tiền:
  · vòng thật  — `tools/vong_that_voi.py --ghi` KHÔNG có khoá ⇒ phần THẬT ĐỎ CÓ TÊN (`thiếu ANTHROPIC_API_KEY`), phần GIẢ
                 (chuỗi 4 agent trên 12 ca DỰNG) có số — đúng thứ màn phải vẽ được: một vòng ĐỎ có tên.
  · ma trận    — `fleet_eval_voi.main_ma_tran(--that --ghi)` lái tới máy chủ OpenRouter GIẢ `127.0.0.1` (`tools/openrouter_gia.py`,
                 lối CHỈ-bài-thử `goc_api=` y `tests/agent/test_fleet_ma_tran_openrouter.py`) ⇒ có tệp nhật ký lời gọi THẬT
                 HÌNH (mô hình · token · USD + nguồn · nhà cung cấp). ⚠ Số USD do máy chủ GIẢ trả — mẫu, ⛔ tiền.
  · theo tháng — `tools/chay_thang_voi.py --ghi` (mô hình GIẢ) trên bộ tháng GIẢ `tests/agent/bo_thang_gia.py`.
  · một tệp nhật ký `thang_2025-03` ⛔ khớp báo cáo nào (dựng bằng `mo_hinh.NhatKyGoi` + `chay_agent_voi.ghi_nhat_ky`) ⇒
    vòng "CHỈ NHẬT KÝ".
Bố cục ra = đúng đường tương đối trong repo (`docs/ITL/06_Agent/…`, `docs/ITL/05_FleetEval/vong/…`) ⇒ bộ đẩy đọc bằng `--goc`.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "tools"))

OPUS, SONNET = "anthropic/claude-opus-5.5", "anthropic/claude-sonnet-5.5"
MT_GIA = {"FLS_CHO_GOI_API": "1", "FLS_NHA_CUNG_CAP": "openrouter", "OPENROUTER_API_KEY": "khoa-gia-bai-thu",
          "FLS_OPENROUTER_DU_LIEU_XAC_NHAN": "1"}
BIEN_KHOA = ("ANTHROPIC_API_KEY", "OPENROUTER_API_KEY", "FLS_CHO_GOI_API", "FLS_NHA_CUNG_CAP", "FLS_GCP_PROJECT",
             "FLS_CLAUDE_WORKSPACE_ID", "FLS_HELDOUT_NOI_DUNG", "FLS_BE_GIU_RIENG")


@contextlib.contextmanager
def _dat(mod, **kw):
    cu = {k: getattr(mod, k) for k in kw}
    for k, v in kw.items():
        setattr(mod, k, v)
    try:
        yield
    finally:
        for k, v in cu.items():
            setattr(mod, k, v)


@contextlib.contextmanager
def _moi_truong(them: dict[str, str] | None = None, bo: tuple[str, ...] = ()):
    cu = dict(os.environ)
    for k in bo:
        os.environ.pop(k, None)
    os.environ.update(them or {})
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(cu)


def sinh(ra: Path) -> dict[str, Path]:
    import argparse as ap

    import chay_agent_voi as cav
    import chay_thang_voi as t
    import dung_bo_thang as dbt
    import fleet_eval_voi as fe
    import openrouter_gia as og
    import vong_that_voi as vt
    from fls.agent import mo_hinh as mh
    from tests.agent.bo_thang_gia import nguon_gia

    ra = Path(ra)
    tm_vt = ra / "docs/ITL/06_Agent/vong_that"
    tm_mt = ra / "docs/ITL/05_FleetEval/vong"
    tm_th = ra / "docs/ITL/06_Agent/thang"
    tm_nk = ra / "docs/ITL/06_Agent/nhat_ky"
    tam = ra / "_tam"
    tam.mkdir(parents=True, exist_ok=True)
    with _dat(cav, TM_NHAT_KY=tm_nk):
        # ① vòng thật — ⛔ khoá ⇒ ĐỎ có tên; GIẢ có số
        with _moi_truong(bo=BIEN_KHOA), _dat(vt, GOC=ra, TM_RA=tm_vt, TEP_MD=tm_vt / "REPORT_GIA_THAT.md",
                                             TEP_JSON=tm_vt / "REPORT_GIA_THAT.json"):
            vt.main(["--ghi"])
        # ② ma trận — adapter THẬT ↔ máy chủ OpenRouter GIẢ
        with _moi_truong(MT_GIA, bo=BIEN_KHOA), og.may_chu_gia() as (goc, _tt), \
                _dat(fe, TM_VONG=tm_mt, TEP_MT_MD=tm_mt / "MA_TRAN_OPENROUTER.md",
                     TEP_MT_JSON=tm_mt / "MA_TRAN_OPENROUTER.json"):
            a = ap.Namespace(ung_vien=f"{OPUS},{SONNET}", tran_usd=2.0, tran_usd_mo_hinh=None, that=True, ghi=True)
            fe.main_ma_tran(a, goc_api=goc)
        # ③ theo tháng — bộ GIẢ, mô hình GIẢ
        tho = tam / "tho.json"
        tho.write_text(json.dumps(nguon_gia(), ensure_ascii=False), encoding="utf-8")
        khai = tam / "KHAI.json"
        with _moi_truong({dbt.BIEN: str(tam / "bo")}, bo=BIEN_KHOA), _dat(t, TM_REPORT=tm_th):
            assert dbt.main(["--tu-tep", str(tho), "--khai", str(khai)]) == 0
            t.main(["--khai", str(khai), "--ghi"])

        # ④ một tệp nhật ký ⛔ khớp báo cáo nào (tháng chạy THẬT mà report bị ghi đè sau) — dựng bằng dataclass của công cụ
        class _Giu:
            def __init__(self, nk):
                self.nhat_ky = nk
        nk = [mh.NhatKyGoi(mo_hinh="claude-opus-5-5", token_vao=1200 + i, token_ra=300, cache_doc=0, cache_ghi=0,
                           giay=2.5 + i, chi_phi_usd=0.0123, stop_reason="tool_use", van_tay_yeu_cau=f"{i:016x}",
                           van_tay_dap=f"{i + 9:016x}") for i in range(3)]
        cav.ghi_nhat_ky({"_": _Giu(nk)}, "thang_2025-03", loi="VuotTran: trần THÁNG 0.03 USD")
    for p in tam.rglob("*"):
        if p.is_file():
            p.unlink()
    for p in sorted(tam.rglob("*"), reverse=True):
        p.rmdir()
    tam.rmdir()
    return {"vong_that": tm_vt / "REPORT_GIA_THAT.json", "ma_tran": tm_mt / "MA_TRAN_OPENROUTER.json",
            "thang": tm_th / "REPORT_THANG.json", "nhat_ky": tm_nk}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ra", type=Path)
    a = p.parse_args()
    for k, v in sinh(a.ra).items():
        print(k, v)
