# -*- coding: utf-8 -*-
"""Web kích Cloud Run Job `fls-staging-lo` (tải tệp gốc ⇒ A1 đề xuất · chạy lô) — `WO-427` (lát 02/12 · làn D · AC-D4).

    goi_job(lo_id, buoc)  ⇒  POST https://run.googleapis.com/v2/projects/{p}/locations/{r}/jobs/{job}:run
                             thân: ghi đè env của MỘT container: FLS_LO_ID · FLS_BUOC  (⛔ lệnh · ảnh · SA)

⭐ Vì sao một hàm TIÊM: làn C (`fls/api/xu_ly.py`) nhận `goi_job` như tham số — bài API dùng bản giả; Cloud Run dùng hàm này.
⭐ Cấu hình từ biến môi trường của DỊCH VỤ WEB (`tools/staging/07_link_web.sh` đặt): `FLS_STG_PROJECT` · `FLS_STG_REGION` ·
   `FLS_JOB_LO`. Thiếu/rỗng/ký tự lạ ⇒ `ChuaCauHinhJob` (làn C ⇒ HTTP 503 có tên biến) TRƯỚC khi nối mạng.
⭐ Token từ máy chủ metadata (SA của service web) — ⛔ khoá tệp, ⛔ biến môi trường. Token ⛔ vào kết quả/lời lỗi/log.
⭐ SA web chỉ được chạy-có-ghi-đè ĐÚNG job này (`tools/staging/13_job_lo.sh` ⇒ IAM theo job, ⛔ mức project).
⛔ Thư viện chuẩn thôi (urllib): `fls.agent` bị hợp đồng `.importlinter` cấm import `fls.db/repo/api/web`.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any, Mapping

GOC_METADATA = "http://metadata.google.internal"
GOC_RUN = "https://run.googleapis.com"
DUONG_TOKEN = "/computeMetadata/v1/instance/service-accounts/default/token"
BIEN_CAU_HINH = ("FLS_STG_PROJECT", "FLS_STG_REGION", "FLS_JOB_LO")
#: Tên project/vùng/job của GCP: chữ thường · số · gạch; project có thể `domain.com:id` (⛔ dùng ở đây). ⛔ `/ : ? # .`
_TEN = re.compile(r"^[a-z][a-z0-9-]{2,62}$")
BUOC_HOP_LE = ("de_xuat", "chay")                    # = `fls.nap_csv.khuon_anh_xa.BUOC_JOB` (bài ghim hai bản bằng nhau)


class ChuaCauHinhJob(RuntimeError):
    """Thiếu/ sai biến cấu hình Job — làn C trả 503."""


class LoiGoiJob(RuntimeError):
    """Gọi Job thất bại (mạng · metadata · HTTP ≠ 2xx). Lời lỗi ⛔ mang token."""


def doc_cau_hinh(moi_truong: Mapping[str, str] | None = None) -> dict[str, str]:
    e = os.environ if moi_truong is None else moi_truong
    ra: dict[str, str] = {}
    thieu = []
    for b in BIEN_CAU_HINH:
        v = (e.get(b) or "").strip()
        if not v:
            thieu.append(b)
        elif not _TEN.match(v):
            raise ChuaCauHinhJob(f"{b} ⛔ hợp lệ (chỉ chữ thường · số · gạch, 3–63 ký tự)")
        else:
            ra[b] = v
    if thieu:
        raise ChuaCauHinhJob(f"thiếu biến cấu hình Job: {', '.join(thieu)} (07_link_web.sh đặt cho dịch vụ web)")
    return ra


def _http(yc: urllib.request.Request, han_giay: float, nhan: str) -> dict[str, Any]:
    try:
        with urllib.request.urlopen(yc, timeout=han_giay) as r:         # noqa: S310 — gốc URL do mã khai (hằng/tham số tiêm), ⛔ người dùng
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read() or b"{}")
        except ValueError:
            d = {}
        err = d.get("error") if isinstance(d, dict) else None
        ly = (err.get("status") if isinstance(err, dict) else None) or "?"
        raise LoiGoiJob(f"{nhan}: HTTP {e.code} {ly}") from None         # ⛔ `message` (Google có thể lặp lại tiêu đề Authorization)
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise LoiGoiJob(f"{nhan}: ⛔ nối được ({type(e).__name__})") from None


def goi_job(lo_id: int, buoc: str, *, moi_truong: Mapping[str, str] | None = None, goc_metadata: str = GOC_METADATA,
            goc_run: str = GOC_RUN, han_giay: float = 15.0) -> dict[str, str]:
    """Kích Job. Trả `{"thao_tac": <tên operation>, "execution": <tên lần chạy hoặc "">}`. ⛔ token trong kết quả.
    `moi_truong` · `goc_metadata` · `goc_run` CHỈ để bài thử (mặc định: `os.environ` · GCP thật)."""
    if isinstance(lo_id, bool) or not isinstance(lo_id, int) or lo_id <= 0:
        raise ValueError(f"lo_id phải là số nguyên > 0 (nhận {lo_id!r})")
    if buoc not in BUOC_HOP_LE:
        raise ValueError(f"buoc phải thuộc {BUOC_HOP_LE} (nhận {buoc!r})")
    cfg = doc_cau_hinh(moi_truong)
    md = _http(urllib.request.Request(goc_metadata + DUONG_TOKEN, headers={"Metadata-Flavor": "Google"}), han_giay,
               "máy chủ metadata (token)")
    token = md.get("access_token") if isinstance(md, dict) else None
    if not isinstance(token, str) or not token:
        raise LoiGoiJob("máy chủ metadata (token): ⛔ có access_token")
    url = (f"{goc_run}/v2/projects/{cfg['FLS_STG_PROJECT']}/locations/{cfg['FLS_STG_REGION']}"
           f"/jobs/{cfg['FLS_JOB_LO']}:run")
    than = {"overrides": {"containerOverrides": [{"env": [{"name": "FLS_LO_ID", "value": str(lo_id)},
                                                            {"name": "FLS_BUOC", "value": buoc}]}]}}
    kq = _http(urllib.request.Request(url, data=json.dumps(than).encode(), method="POST",
                                      headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}),
               han_giay, "Cloud Run Job :run")
    meta = kq.get("metadata") if isinstance(kq, dict) else None
    return {"thao_tac": str(kq.get("name", "")) if isinstance(kq, dict) else "",
            "execution": str(meta.get("name", "")) if isinstance(meta, dict) else ""}
