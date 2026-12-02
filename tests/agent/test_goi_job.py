# -*- coding: utf-8 -*-
"""`WO-427` AC-D4 — `fls.agent.goi_job.goi_job(lo_id, buoc)`: web kích Cloud Run Job `fls-staging-lo` (máy chủ HTTP GIẢ, ⛔ GCP thật).

  · URL ĐÚNG `POST /v2/projects/{p}/locations/{r}/jobs/{job}:run` + Bearer token lấy từ máy chủ metadata
  · ghi đè env `FLS_LO_ID` · `FLS_BUOC` (⛔ thay lệnh/ảnh/SA của job)
  · thiếu env cấu hình ⇒ `ChuaCauHinhJob` NÊU TÊN biến (làn C trả 503)  — mẫu số 3 biến (Đ3)
  · lỗi HTTP ⇒ `LoiGoiJob` (mã + lý do ngắn), ⛔ token lọt vào lời lỗi
"""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from fls.agent import goi_job as gj

TOKEN = "ya29.DUMMY-TOKEN-" + "t" * 20
MT = {"FLS_STG_PROJECT": "du-an-thu", "FLS_STG_REGION": "asia-southeast1", "FLS_JOB_LO": "fls-staging-lo"}


class May:
    """Máy chủ giả: `/computeMetadata/...` ⇒ token · `/v2/…:run` ⇒ thao tác. Ghi lại mọi yêu cầu."""

    def __init__(self, ma_run: int = 200, ma_md: int = 200):
        self.yc: list[dict] = []
        me = self

        class H(BaseHTTPRequestHandler):
            def _xong(self, ma: int, d: dict):
                b = json.dumps(d).encode()
                self.send_response(ma)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def do_GET(self):
                me.yc.append({"m": "GET", "p": self.path, "h": dict(self.headers)})
                if ma_md != 200:
                    return self._xong(ma_md, {"error": "metadata"})
                self._xong(200, {"access_token": TOKEN, "expires_in": 3000, "token_type": "Bearer"})

            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                me.yc.append({"m": "POST", "p": self.path, "h": dict(self.headers), "b": json.loads(self.rfile.read(n) or b"null")})
                if ma_run != 200:
                    return self._xong(ma_run, {"error": {"code": ma_run, "status": "PERMISSION_DENIED",
                                                           "message": f"Permission denied (bearer {TOKEN})"}})
                self._xong(200, {"name": "projects/du-an-thu/locations/asia-southeast1/operations/op-1",
                                 "metadata": {"name": "projects/du-an-thu/locations/asia-southeast1/jobs/fls-staging-lo/executions/lan-1"}})

            def log_message(self, *a):
                pass
        self.sv = HTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.sv.server_address[1]}"
        threading.Thread(target=self.sv.serve_forever, daemon=True).start()

    def dong(self):
        self.sv.shutdown()
        self.sv.server_close()


@pytest.fixture()
def may():
    m = May()
    yield m
    m.dong()


def goi(may, lo_id=7, buoc="chay", mt=None):
    return gj.goi_job(lo_id, buoc, moi_truong=MT if mt is None else mt, goc_metadata=may.url, goc_run=may.url)


def test_ac_d4_gui_dung_url_va_ghi_de_env(may):
    kq = goi(may, 7, "chay")
    md, run = may.yc
    assert md["m"] == "GET" and md["p"] == "/computeMetadata/v1/instance/service-accounts/default/token"
    assert md["h"].get("Metadata-Flavor") == "Google"
    assert run["m"] == "POST" and run["p"] == "/v2/projects/du-an-thu/locations/asia-southeast1/jobs/fls-staging-lo:run"
    assert run["h"].get("Authorization") == f"Bearer {TOKEN}"
    assert run["h"].get("Content-Type", "").startswith("application/json")
    env = run["b"]["overrides"]["containerOverrides"][0]["env"]
    assert {e["name"]: e["value"] for e in env} == {"FLS_LO_ID": "7", "FLS_BUOC": "chay"}   # ĐÚNG hai biến, giá trị chuỗi
    assert set(run["b"]) == {"overrides"} and set(run["b"]["overrides"]) == {"containerOverrides"}
    assert set(run["b"]["overrides"]["containerOverrides"][0]) == {"env"}               # ⛔ ghi đè args/image/…
    assert kq["thao_tac"].endswith("/operations/op-1") and kq["execution"].endswith("/executions/lan-1")
    assert TOKEN not in json.dumps(kq)


def test_ac_d4_buoc_de_xuat(may):
    goi(may, 12, "de_xuat")
    env = may.yc[1]["b"]["overrides"]["containerOverrides"][0]["env"]
    assert {e["name"]: e["value"] for e in env} == {"FLS_LO_ID": "12", "FLS_BUOC": "de_xuat"}


@pytest.mark.parametrize("thieu", sorted(MT))
def test_ac_d4_thieu_env_chua_cau_hinh_neu_ten(may, thieu):
    mt = {k: v for k, v in MT.items() if k != thieu}
    with pytest.raises(gj.ChuaCauHinhJob) as e:
        goi(may, mt=mt)
    assert thieu in str(e.value)
    assert may.yc == []                                     # ⛔ chạm mạng khi chưa đủ cấu hình


def test_ac_d4_env_rong_cung_la_thieu(may):
    with pytest.raises(gj.ChuaCauHinhJob):
        goi(may, mt={**MT, "FLS_JOB_LO": "  "})


def test_ac_d4_ten_xau_bi_tu_choi_truoc_khi_gui_token(may):
    """Tên project/vùng/job lọt `/` · `:` · `?` ⇒ đổi được ĐƯỜNG tới API (token đi theo) ⇒ từ chối TRƯỚC khi nối mạng."""
    for khoa, gt in (("FLS_STG_PROJECT", "p/../x"), ("FLS_STG_REGION", "a?b=c"), ("FLS_JOB_LO", "j:run#")):
        with pytest.raises(gj.ChuaCauHinhJob) as e:
            goi(may, mt={**MT, khoa: gt})
        assert khoa in str(e.value)
    assert may.yc == []


@pytest.mark.parametrize("lo_id,buoc", [(0, "chay"), (-3, "chay"), ("7", "chay"), (True, "chay"), (7, "xoa"), (7, "")])
def test_ac_d4_tham_so_sai_value_error(may, lo_id, buoc):
    with pytest.raises(ValueError):
        goi(may, lo_id, buoc)
    assert may.yc == []


def test_ac_d4_403_loi_goi_job_khong_lo_token():
    m = May(ma_run=403)
    try:
        with pytest.raises(gj.LoiGoiJob) as e:
            gj.goi_job(7, "chay", moi_truong=MT, goc_metadata=m.url, goc_run=m.url)
        assert "403" in str(e.value) and "PERMISSION_DENIED" in str(e.value)
        assert TOKEN not in str(e.value) and "Bearer" not in str(e.value)
    finally:
        m.dong()


def test_ac_d4_metadata_loi_loi_goi_job():
    m = May(ma_md=500)
    try:
        with pytest.raises(gj.LoiGoiJob) as e:
            gj.goi_job(7, "chay", moi_truong=MT, goc_metadata=m.url, goc_run=m.url)
        assert "metadata" in str(e.value).lower()
        assert [y["m"] for y in m.yc] == ["GET"]            # ⛔ gọi run khi ⛔ có token
    finally:
        m.dong()


def test_ac_d4_may_chu_khong_nghe_loi_goi_job():
    with pytest.raises(gj.LoiGoiJob):
        gj.goi_job(7, "chay", moi_truong=MT, goc_metadata="http://127.0.0.1:9", goc_run="http://127.0.0.1:9", han_giay=1)


def test_ac_d4_mac_dinh_tro_google_that_va_doc_os_environ(monkeypatch):
    """Không tiêm gì ⇒ metadata = máy chủ GCP, run = `run.googleapis.com` (https) — bài chỉ ĐỌC hằng, ⛔ nối mạng."""
    assert gj.GOC_METADATA == "http://metadata.google.internal"
    assert gj.GOC_RUN == "https://run.googleapis.com"
    monkeypatch.delenv("FLS_STG_PROJECT", raising=False)
    with pytest.raises(gj.ChuaCauHinhJob):
        gj.goi_job(7, "chay")


def test_ac_d4_buoc_hop_le_bang_hop_dong_k4():
    """Hai bản khai `BUOC_JOB` (hợp đồng K4) và `BUOC_HOP_LE` (goi_job: ⛔ import hợp đồng vì tách tầng) ⇒ ghim bằng nhau."""
    from fls.nap_csv import khuon_anh_xa as k
    assert tuple(gj.BUOC_HOP_LE) == tuple(k.BUOC_JOB) and len(k.BUOC_JOB) == 2
