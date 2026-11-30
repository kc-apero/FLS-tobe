# -*- coding: utf-8 -*-
"""ĐẨY kết quả chạy agent (vòng thật · ma trận mô hình · bộ thử theo tháng · nhật ký lời gọi) vào kho — `WO-383` AC-2.

    PG_DSN=… PGPASSWORD=… python tools/staging/day_ket_qua_agent.py --kiem --ngon-ma <sha>                 # CHỈ ĐỌC: kế hoạch
    PG_DSN=… PGPASSWORD=… FLS_CHO_GHI_THAT=1 python tools/staging/day_ket_qua_agent.py --actor <tên> --ngon-ma <sha>

Do `tools/staging/11_day_ket_qua_agent.sh` gọi (Auth Proxy + mật khẩu `fls_ghi` từ Secret Manager). Đọc dưới `--goc`
(mặc định gốc repo) đúng các đường các công cụ GHI:
  · `docs/ITL/06_Agent/vong_that/REPORT_GIA_THAT.json`     (`tools/vong_that_voi.py --ghi`)        ⇒ loại `vong_that`
  · `docs/ITL/05_FleetEval/vong/MA_TRAN_OPENROUTER.json`   (`tools/fleet_eval_voi.py --ma-tran --ghi`) ⇒ loại `ma_tran`
  · `docs/ITL/06_Agent/thang/REPORT_THANG.json`            (`tools/chay_thang_voi.py --ghi`)       ⇒ loại `thang`
  · `docs/ITL/06_Agent/nhat_ky/*.json`                     (`chay_agent_voi.ghi_nhat_ky`)           ⇒ từng lời gọi

⛔⛔ CHỈ SỐ ĐẾM + VÂN TAY vào kho. Mỗi loại tệp có MỘT bản khai khoá CHO PHÉP (`KHAI_*` dưới đây, đọc từ mã sinh ra tệp —
   `vong_that_voi.chay` · `fleet_eval_voi.chay_ma_tran_tron` · `chay_thang_voi.sinh_report` · `NhatKyGoi.dict`). Khoá LẠ ở
   bất kỳ mức nào, chuỗi dài > 300 ký tự, kiểu lạ ⇒ tệp bị TỪ CHỐI và CẢ LƯỢT ⛔ ghi một dòng (ĐỎ có tên). Lý do: một
   công cụ đổi hình mà lén mang nội dung giao dịch/phản hồi mô hình ra report thì hôm nay ⛔ ai thấy — cổng này thấy.
⛔⛔ HAI TẦNG (`KQWEB-R1-02`): tầng KHOÁ ở trên CHƯA ĐỦ — đo R1 `KQ-385`: email / số TK 9+ chữ số cài vào trường ĐƯỢC PHÉP
   (`loi_api` · `_vi_sao` · `request_id` · `agent` · khoá động `*ma_o`/`*mo_hinh` toàn chữ số · trường SỐ) lọt 12/12 vào kho
   chỉ-THÊM (⛔ đường lùi). Tầng GIÁ TRỊ (`_nhay`): MỌI chuỗi + MỌI khoá động khớp email / `\\d{9,}` ⇒ TỪ CHỐI; SỐ ≥ 10⁸ (9+ chữ số) ·
   NaN · vô cực ⇒ TỪ CHỐI (`KQWEB-R1-04`). Ngoại lệ DUY NHẤT: cột vân tay / checksum là HEX (dãy ≥ 9 chữ số xuất hiện TỰ
   NHIÊN trong hex dài ⇒ chặn là chặn nhầm tệp thật) và `request_id` OpenRouter `gen-<epoch 10 chữ số>-…`.
   Lời TỪ CHỐI mang TÊN đường khoá, ⛔ GIÁ TRỊ (BÁO CÁO được chép lại cho Dev — ⛔ để lộ thứ đang chặn).

⭐ KẾT của từng vòng tính bằng CHÍNH hàm chấm của công cụ (`vong_that_voi.ket` · `fleet_eval_voi.ket_ma_tran` ·
   `chay_thang_voi.dat_thang`) — ⛔ chép luật lần hai (hai luật sẽ trôi khỏi nhau).
⭐ Nối lời gọi ↔ vòng: vân tay của `tong` trong tệp nhật ký = vân tay của tổng nhật ký trong báo cáo (cùng hàm
   `mo_hinh.tong_nhat_ky` trên cùng danh sách) — ⛔ đoán theo giờ. Tệp nhật ký ⛔ khớp báo cáo nào (report đã bị ghi đè
   bởi lượt sau) ⇒ thành MỘT vòng riêng, KẾT `CHỈ NHẬT KÝ` (hay `ĐỎ` nếu tệp mang `loi`) — ⛔ vứt tiền đã tiêu.
⭐ ⛔ nhân đôi: vân tay nội dung (vòng) · (vân tay tệp, thứ tự) (lời gọi) — UNIQUE ở kho + `ON CONFLICT DO NOTHING`.
   ⛔⛔ "bỏ qua trùng" ở lời gọi PHẢI kéo theo "bỏ qua trùng" ở CHA của nó (`KQWEB-R1-01`): chạy lại một vòng ⇒ báo cáo bị
   ghi đè, tệp nhật ký cũ (đã đẩy, gắn vòng cũ) hoá MỒ CÔI ⇒ trước đây thành một vòng `CHỈ NHẬT KÝ` mới mang `so_goi` + USD
   nguyên của tệp mà 0 lời trong kho (4 lời `DO NOTHING`) ⇒ Σ USD ×3. Nay `bo_mo_coi_da_day`: tệp mồ côi mà lời gọi ĐÃ ở kho
   dưới vòng KHÁC ⇒ bỏ cả vòng lẫn lời (vòng mồ côi CHÍNH tệp ấy đẩy trước đó vẫn là TRÙNG, ⛔ bị bỏ).
⭐ USD: `usd_that` = phần `usage.cost` nhà cung cấp trả (`nguon_usd = THẬT`); chế độ GIẢ ⇒ 0 cả hai — ⛔ để số máy chủ
   GIẢ mang nhãn THẬT (bia `OR-THAT-01`).
BÁO CÁO: mỗi mục khai `mong` TRƯỚC khi ghi (kế hoạch đo từ kho), đo SAU bằng KẾT NỐI MỚI; khác — cả hai chiều — là ĐỎ.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GOC_REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC_REPO))
sys.path.insert(0, str(GOC_REPO / "tools"))

TEP_BAO_CAO = {
    "vong_that": "docs/ITL/06_Agent/vong_that/REPORT_GIA_THAT.json",
    "ma_tran": "docs/ITL/05_FleetEval/vong/MA_TRAN_OPENROUTER.json",
    "thang": "docs/ITL/06_Agent/thang/REPORT_THANG.json",
}
TM_NHAT_KY = "docs/ITL/06_Agent/nhat_ky"
TEN_NHAT_KY = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{6}Z)(?:-\d+)?_(.+)\.json$")
#: nhãn tệp nhật ký (đối số `nhan` của `ghi_nhat_ky`) ⇒ loại vòng. Nhãn khác ⇒ TỪ CHỐI (⛔ đoán).
NHAN_LOAI = ((re.compile(r"^vong_that$"), "vong_that"), (re.compile(r"^fleet_ma_tran_openrouter$"), "ma_tran"),
             (re.compile(r"^thang_\d{4}-\d{2}$"), "thang"))
KET_DAT, KET_DO, KET_CHI_NK = "ĐẠT", "ĐỎ", "CHỈ NHẬT KÝ"
DAI_CHU_TOI_DA = 300

# ══ TẦNG GIÁ TRỊ (`KQWEB-R1-02`/`-04`) ═══════════════════════════════════════════════════════════════════════════════
#: `\d{9,}` = CÙNG TINH THẦN, ⛔ CÙNG MẪU với `tools/quet_pii_repo.py` (đo `grep -c '\\d{9' tools/quet_pii_repo.py` = 0: các mẫu ở đó gắn NGỮ CẢNH
#: `\d{6,}`/`\d{8,16}`; cổng này RỘNG hơn — dãy ≥ 9 chữ số ở MỌI chuỗi; ⛔ bắt số có dấu phân cách `1234 5678 9012` — `KQWEB-R2-07`); email = có `@` giữa hai đoạn không-trắng.
RE_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
RE_SO_DAI = re.compile(r"\d{9,}")
#: khoá mang HEX (vân tay `van_tay*`, `checksum*`): dãy ≥ 9 chữ số xuất hiện TỰ NHIÊN (xác suất ≈ 0,3 trên 64 hex) ⇒ ⛔ quét số.
#: Ngoại lệ chỉ áp khi giá trị THẬT là hex — khoá `van_tay_*` mà mang chữ thường tình vẫn bị quét.
TIEN_TO_HEX = ("van_tay", "checksum")
RE_HEX = re.compile(r"^[0-9A-Fa-f]{1,128}$")
#: `request_id` của OpenRouter có dạng `gen-<epoch 10 chữ số>-<ngẫu nhiên>` (⚠ dạng này CHƯA đo ở repo — suy từ tài liệu nhà
#: cung cấp, xem BG-384 vòng sửa G-6): gỡ đúng phần epoch rồi mới quét. Dạng khác mang 9+ chữ số ⇒ TỪ CHỐI có tên (an toàn).
RE_GEN_EPOCH = re.compile(r"^gen-1\d{9}-")
SO_NGUYEN_TOI_DA = 10 ** 8           # = 9 chữ số, cùng luật `\d{9,}`; số đếm/đơn giá thật nhỏ hơn nhiều (trần USD ≈ vài chục) — hình số TK / mã dài


def _nhay(x: str, hex_ok: bool = False, khoa: str = "") -> str | None:
    """Tên LOẠI thứ nhạy cảm trong chuỗi `x` (⛔ trả giá trị), hay None."""
    if hex_ok and RE_HEX.match(x):
        return None
    if khoa == "request_id":
        x = RE_GEN_EPOCH.sub("gen-", x)
    if RE_EMAIL.search(x):
        return "giống EMAIL"
    if RE_SO_DAI.search(x):
        return "có dãy ≥ 9 chữ số (hình số TK)"
    return None

# ══ BẢN KHAI KHOÁ CHO PHÉP ══════════════════════════════════════════════════════════════════════════════════════════
#  SO = số/bool/None · CHU = chuỗi ≤ 300 hoặc None · [x] = danh sách phần tử x · dict = khoá CỐ ĐỊNH; khoá bắt đầu `*`
#  = KHOÁ ĐỘNG (slug mô hình · tên bể · mã ô …) phải khớp mẫu ở `KHOA_DONG`. Khoá cố định được xét TRƯỚC khoá động.
SO, CHU = "so", "chu"
KHOA_DONG = {
    "*mo_hinh": re.compile(r"^[A-Za-z0-9._:/-]{1,80}$"),
    "*be": re.compile(r"^[a-z0-9_]{1,20}$"),
    "*agent": re.compile(r"^A\d_[A-Z0-9_]{1,30}$"),
    "*khoi": re.compile(r"^[a-z0-9_]{1,30}$"),
    "*ma_o": re.compile(r"^[A-Za-z0-9_:.\-]{1,100}$"),
    "*nguon": re.compile(r"^(THẬT|ƯỚC)$"),
    "*luat": re.compile(r"^CHAN-[A-Z0-9-]{1,40}$"),            # tên LUẬT chặn ca phải-để-người (`fls/agent/chan_phai_nguoi.py`, A204)
    "*nhom": re.compile(r"^[a-z0-9_]{1,30}$"),                 # nhóm ca của tập nhỏ (`phai_noi` · `phai_nguoi` · `chua_chot` · `l3` …)
}
_NGUON = {"*nguon": SO}
KHAI_TONG_NK = {"so_goi": SO, "token_vao": SO, "token_ra": SO, "cache_doc": SO, "cache_ghi": SO, "giay": SO,
                "chi_phi_usd": SO, "duong": [CHU], "vung": [CHU], "ngay_tra_gia": CHU, "nguon_usd": _NGUON,
                "usd_theo_nguon": _NGUON, "theo_mo_hinh": {"*mo_hinh": {"so_goi": SO, "chi_phi_usd": SO}}}
KHAI_G0 = {"be": CHU, "diem_tb": SO, "noi_sai": SO, "phai_nguoi_bi_noi": SO, "recall_phai_noi": SO, "so_ca": SO,
           "so_noi": SO, "ti_le_noi_sai": SO, "trang_thai": CHU}
#: ⭐ `KQWEB-R2-01` (mở rộng): A204 thêm `chan`/`chan_theo_luat`/`bo_dau_ra_mo_hinh` (ma trận + bể vòng thật) và `co_hinh` + nhóm ca động
#: (`theo_nhom`) ở tập nhỏ — R2 đo trên cây gộp thử CŨ hơn ngọn nhánh làm việc nên ⛔ thấy; đo ở cây gộp mới (7 khoá, 3 nơi).
KHAI_CHAN = {"so_ca": SO, "theo_luat": {"*luat": SO}, "bo_dau_ra_mo_hinh": SO}
KHAI_BE = {"so_ca": SO, "van_tay_be": CHU, "chua_chot": {"so_ca": SO, "agent_noi": SO}, "diem_tb": SO, "l3_bi_noi": SO,
           "chan": KHAI_CHAN, "chan_so_ca": SO, "bo_dau_ra_mo_hinh": SO,
           "mau_so_chinh": SO, "noi_sai": SO, "phai_nguoi_bi_noi": SO, "recall_phai_noi": SO, "so_noi": SO,
           "so_phai_noi": SO, "ti_le_noi_sai": SO, "loi": CHU}
KHAI_CHUOI = {"agent": SO, "agent_dat": SO, "doc_lap": {"khop": SO, "mau_so": SO}, "dung_o": CHU, "g0": KHAI_G0,
              "khong_do_duoc": SO, "lech": SO, "mo_hinh_that": SO, "vong_tron": {"khop": SO, "mau_so": SO}}
KHAI_VONG_THAT = {
    "be": CHU, "che": CHU, "duong": CHU, "ngay": CHU, "mo_hinh": {"*agent": CHU}, "nhat_ky": KHAI_TONG_NK,
    "gia": {"chuoi": KHAI_CHUOI, "be": {"*be": KHAI_BE}},
    "tap_nho": {"be_b": CHU, "ca_be_b": SO, "ca_dung": SO, "co_hinh": SO, "theo_nhom": {"*nhom": SO},
                "van_tay_tap": CHU},
    "that": {"do": CHU, "chuoi": KHAI_CHUOI, "sau_tap_nho": KHAI_TONG_NK, "loi_api": CHU, "vuot_tran": CHU,
             "be": {"do": CHU, "*be": KHAI_BE}},
}
#: ⚠ `noi_dung` ở đây là SỐ ĐẾM "ô nối ĐÚNG" (màn nhãn `Nối ĐÚNG`), ⛔ phải nội dung giao dịch — trùng TÊN khoá bị cấm của
#: `WO-355` (`KQWEB-R1-06`); kiểu SỐ + tầng giá trị (≥ 10⁸ ⇒ TỪ CHỐI) giữ nó là số đếm.
KHAI_O_MA_TRAN = {"giay": SO, "so_goi": SO, "token_vao": SO, "token_ra": SO, "cache_doc": SO, "usd": SO,
                  "nguon_usd": _NGUON, "giay_api": SO, "loi": CHU, "do": CHU, "bo_qua": CHU, "mau_so_chinh": SO,
                  "so_noi": SO, "noi_sai": SO, "recall_phai_noi": SO, "phai_nguoi_bi_noi": SO, "l3_bi_noi": SO,
                  "diem_tb": SO, "ti_le_noi_sai": SO, "noi_dung": SO, "chan": SO, "chan_theo_luat": {"*luat": SO},
                  "bo_dau_ra_mo_hinh": SO}
KHAI_MA_TRAN = {"be": CHU, "che_do": CHU, "checksum_prompt": CHU, "ngay": CHU, "nhat_ky": KHAI_TONG_NK,
                "tran_usd": SO, "tran_usd_mo_hinh": SO, "o": {"*mo_hinh": {"*be": KHAI_O_MA_TRAN}}}
_LOP = {k: SO for k in ("KHOP", "LECH", "MAY_KHONG_TRA_LOI", "MAY_DIEN_NGUOI_BO_TRONG", "CA_HAI_RONG", "O_LOI")}
_CHEP = {"khop": SO, "mau_so": SO, "do": {"*ma_o": SO}}
KHAI_MOT_THANG = {
    "thang": CHU, "chuoi": CHU, "chua_chot": SO, "chi_phi": KHAI_TONG_NK, "g0_a2_04": KHAI_G0,
    "ac4": {"lot": SO, "so_dau": SO, "so_yeu_cau": SO}, "o_chep_thang": _CHEP, "o_chep_toan_cuc": _CHEP,
    "van_tay": {"dap_an": CHU, "dau_vao": CHU},
    "dap_an": {"dong": {"mau_so": SO, "ghep": SO, "khop": SO, "so_thieu_ri": SO, "ri_thua": SO},
               "o": {"so": SO, **_LOP}, "o_theo_khoi": {"*khoi": _LOP}, "phai_nguoi_bi_noi": SO,
               "ccr": {"gd_mau_so": SO, "gd_khop": SO, "ri_thieu_ccr": SO, "ccr_thua": SO, "ngay": SO,
                       "ngay_dif_so": SO, "ngay_trong_dung_sai": SO}},
}
#: ⭐ `KQWEB-R2-01` (CHẶN): bản khai này PHẢI phủ MỌI khoá cấp 1 của `chay_thang_voi.sinh_report` — nhánh làm việc thêm hai khoá
#: (`ket_chep` · `do_phu_khong_phai_diem_agent`, THANG-R1 `KQ-377`) mà bản này ⛔ khai ⇒ cổng TỪ CHỐI chính báo cáo tháng của
#: công cụ. Bài `test_R2_01_KHAI_THANG_phu_MOI_khoa_…` dựng bản khai TỪ `sinh_report` thật ⇒ khoá mới của công cụ ⇒ ĐỎ.
KHAI_THANG = {"_vi_sao": CHU, "ngay": CHU, "che_do": CHU, "ket_chep": {"dat": SO, "so_thang": SO},
              "do_phu_khong_phai_diem_agent": SO, "thang": [KHAI_MOT_THANG]}
KHAI_GOI = {"mo_hinh": CHU, "token_vao": SO, "token_ra": SO, "cache_doc": SO, "cache_ghi": SO, "giay": SO,
            "chi_phi_usd": SO, "stop_reason": CHU, "van_tay_yeu_cau": CHU, "van_tay_dap": CHU, "request_id": CHU,
            "ngay_tra_gia": CHU, "duong": CHU, "vung": CHU, "nguon_usd": CHU, "nha_cung_cap": CHU,
            "agent": CHU, "skill": CHU}
KHAI_NHAT_KY = {"_vi_sao": CHU, "tong": KHAI_TONG_NK, "goi": [KHAI_GOI], "loi": CHU}
KHAI = {"vong_that": KHAI_VONG_THAT, "ma_tran": KHAI_MA_TRAN, "thang": KHAI_THANG, "nhat_ky": KHAI_NHAT_KY}
#: khoá BẮT BUỘC ở mức đầu (thiếu ⇒ ⛔ phải tệp của công cụ ấy)
BAT_BUOC = {"vong_that": ("ngay", "that", "nhat_ky", "gia"), "ma_tran": ("ngay", "che_do", "o", "nhat_ky"),
            "thang": ("ngay", "che_do", "thang"), "nhat_ky": ("tong", "goi")}


class TuChoi(ValueError):
    """Tệp ⛔ qua bản khai — mang TÊN đường khoá lỗi (⛔ giá trị)."""


def kiem_khai(x: Any, khai: Any, duong: str = "$", khoa: str = "", hex_ok: bool = False) -> None:
    """`khoa` = tên khoá CHA gần nhất (để nhận `request_id`) · `hex_ok` = đang dưới khoá vân tay/checksum."""
    if khai == SO:
        if x is not None and not isinstance(x, (int, float, bool)):
            raise TuChoi(f"{duong}: mong SỐ, gặp {type(x).__name__}")
        if isinstance(x, float) and not math.isfinite(x):          # `KQWEB-R1-04`: NaN/vô cực ⇒ có tên, ⛔ nổ giữa lượt
            raise TuChoi(f"{duong}: SỐ ⛔ hữu hạn (NaN / vô cực)")
        if isinstance(x, (int, float)) and not isinstance(x, bool) and abs(x) >= SO_NGUYEN_TOI_DA:
            raise TuChoi(f"{duong}: SỐ ≥ 10⁸ (9+ chữ số) — hình số TK / mã dài (⛔ vào kho)")
        return
    if khai == CHU:
        if x is not None and not isinstance(x, str):
            raise TuChoi(f"{duong}: mong CHUỖI, gặp {type(x).__name__}")
        if isinstance(x, str) and len(x) > DAI_CHU_TOI_DA:
            raise TuChoi(f"{duong}: chuỗi dài {len(x)} > {DAI_CHU_TOI_DA} — ⛔ mang nội dung vào kho")
        if isinstance(x, str) and (loai := _nhay(x, hex_ok, khoa)):
            raise TuChoi(f"{duong}: GIÁ TRỊ {loai} — ⛔ vào kho (chỉ số đếm + vân tay)")
        return
    if isinstance(khai, list):
        if not isinstance(x, list):
            raise TuChoi(f"{duong}: mong DANH SÁCH, gặp {type(x).__name__}")
        for i, v in enumerate(x):
            kiem_khai(v, khai[0], f"{duong}[{i}]", khoa, hex_ok)
        return
    if not isinstance(x, dict):
        raise TuChoi(f"{duong}: mong ĐỐI TƯỢNG, gặp {type(x).__name__}")
    dong = [k for k in khai if k.startswith("*")]
    for k, v in x.items():
        if k in khai and not k.startswith("*"):
            kiem_khai(v, khai[k], f"{duong}.{k}", k, hex_ok or k.startswith(TIEN_TO_HEX))
            continue
        ten = str(k)
        hop = [d for d in dong if KHOA_DONG[d].match(ten)]
        if _nhay(ten):                                  # khoá động mang giá trị nhạy ⇒ ⛔ in khoá (BÁO CÁO được chép lại)
            raise TuChoi(f"{duong}: khoá {'động' if hop else 'LẠ'} <ẩn> {_nhay(ten)} — ⛔ vào kho")
        if not hop:
            raise TuChoi(f"{duong}: khoá LẠ `{ten[:40]}` — ⛔ có trong bản khai")
        kiem_khai(v, khai[hop[0]], f"{duong}.{ten[:40]}", ten, hex_ok)


def van_tay(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def _so(x: Any) -> float:
    return float(x or 0)


# ══ ĐỌC + CHẤM ══════════════════════════════════════════════════════════════════════════════════════════════════════
def _usd(tong: dict, che_do: str) -> tuple[float, float]:
    """(THẬT, ƯỚC). GIẢ ⇒ (0, 0) — số máy chủ GIẢ ⛔ được mang nhãn tiền."""
    if che_do != "that" or not tong:
        return 0.0, 0.0
    u = tong.get("usd_theo_nguon")
    if isinstance(u, dict):
        return _so(u.get("THẬT")), _so(u.get("ƯỚC"))
    return 0.0, _so(tong.get("chi_phi_usd"))


def cham(loai: str, kq: dict) -> tuple[str, list[str], str, list[dict]]:
    """→ (KẾT, lý do ĐỎ, chế độ, các `tong` nhật ký của báo cáo — để nối lời gọi). Dùng hàm chấm CỦA CÔNG CỤ."""
    if loai == "vong_that":
        import vong_that_voi as vt
        dat, ly = vt.ket(kq)
        che_do = "that" if ("chuoi" in kq["that"] or (kq.get("nhat_ky") or {}).get("so_goi")) else "gia"
        return (KET_DAT if dat else KET_DO), ly, che_do, [kq.get("nhat_ky") or {}]
    if loai == "ma_tran":
        import fleet_eval_voi as fe
        dat, ly = fe.ket_ma_tran(kq["o"] or {})
        return (KET_DAT if dat else KET_DO), ly, str(kq["che_do"]), [kq.get("nhat_ky") or {}]
    import chay_thang_voi as t
    ly = [f"{m['thang']}: {x}" for m in kq["thang"] for x in t.dat_thang(m)]
    if not kq["thang"]:
        ly.append("0 tháng (Đ3: báo cáo RỖNG ⛔ là ĐẠT)")
    return (KET_DO if ly else KET_DAT), ly, str(kq["che_do"]), [m.get("chi_phi") or {} for m in kq["thang"]]


def tong_cua(loai: str, kq: dict) -> dict:
    """Tổng nhật ký CỦA CẢ vòng (số lời · USD)."""
    if loai != "thang":
        return kq.get("nhat_ky") or {}
    t: dict = {"so_goi": 0, "chi_phi_usd": 0.0, "usd_theo_nguon": {"THẬT": 0.0, "ƯỚC": 0.0}}
    co_nguon = False
    for m in kq["thang"]:
        c = m.get("chi_phi") or {}
        t["so_goi"] += int(c.get("so_goi") or 0)
        t["chi_phi_usd"] += _so(c.get("chi_phi_usd"))
        u = c.get("usd_theo_nguon")
        if isinstance(u, dict):
            co_nguon = True
            for k in ("THẬT", "ƯỚC"):
                t["usd_theo_nguon"][k] += _so(u.get(k))
        else:
            t["usd_theo_nguon"]["ƯỚC"] += _so(c.get("chi_phi_usd"))
    if not co_nguon and not t["so_goi"]:
        t.pop("usd_theo_nguon")
    return t


def checksum_skill(loai: str, kq: dict) -> str:
    if loai == "ma_tran" and kq.get("checksum_prompt"):
        return f"A2_PR_MAP:{kq['checksum_prompt']} (báo cáo)"
    from fls.agent import chuoi as ch
    from fls.agent.skill import checksum_prompt
    return " · ".join(f"{a.ma}:{checksum_prompt(a.ma)}" for a in ch.AGENT) + " (lúc đẩy)"


def _luc_tu_ten(ten: str) -> datetime:
    return datetime.strptime(TEN_NHAT_KY.match(ten).group(1), "%Y-%m-%dT%H%M%SZ").replace(tzinfo=timezone.utc)


def _luc_tu_ngay(ngay: Any) -> datetime:
    try:
        return datetime.strptime(str(ngay), "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        raise TuChoi(f"$.ngay: ⛔ dạng YYYY-MM-DD") from None


def doc_tat_ca(goc: Path) -> dict[str, Any]:
    """Đọc + kiểm mọi tệp ⇒ kế hoạch {vong:[…], goi:[…], tu_choi:[…], tim_thay:int}. ⛔ chạm kho."""
    vong: list[dict] = []
    tu_choi: list[str] = []
    tim_thay = 0
    for loai, rel in TEP_BAO_CAO.items():
        p = goc / rel
        if not p.exists():
            continue
        tim_thay += 1
        try:
            kq = json.loads(p.read_text(encoding="utf-8"))
            kiem_khai(kq, KHAI[loai])
            thieu = [k for k in BAT_BUOC[loai] if k not in kq]
            if thieu:
                raise TuChoi(f"thiếu khoá bắt buộc {thieu}")
            ket, ly, che_do, tongs = cham(loai, kq)
            t = tong_cua(loai, kq)
            u_that, u_uoc = _usd(t, che_do)
            vong.append({"loai": loai, "van_tay": van_tay(kq), "thoi_diem": _luc_tu_ngay(kq.get("ngay")),
                         "checksum_skill": checksum_skill(loai, kq), "che_do": che_do, "ket": ket,
                         "ly_do": [str(x)[:DAI_CHU_TOI_DA] for x in ly], "chi_so": kq, "so_goi": int(t.get("so_goi") or 0),
                         "usd_that": u_that, "usd_uoc": u_uoc, "tep_nguon": p.name,
                         "_noi": {van_tay(x) for x in tongs if x and x.get("so_goi")}})
        except (TuChoi, json.JSONDecodeError, KeyError, TypeError, ValueError, AttributeError) as e:   # `KQWEB-R2-06`: + ValueError (UnicodeDecodeError ⊂)
            tu_choi.append(f"{rel}: {type(e).__name__} — {str(e)[:200]}")
    goi: list[dict] = []
    tm = goc / TM_NHAT_KY
    for p in sorted(tm.glob("*.json")) if tm.exists() else []:
        tim_thay += 1
        try:
            m = TEN_NHAT_KY.match(p.name)
            if not m:
                raise TuChoi("tên tệp ⛔ khuôn <YYYY-MM-DDTHHMMSSZ>[-n]_<nhãn>.json")
            loai = next((l for r, l in NHAN_LOAI if r.match(m.group(2))), None)
            if loai is None:
                raise TuChoi(f"nhãn `{m.group(2)[:40]}` ⛔ thuộc {[r.pattern for r, _ in NHAN_LOAI]}")
            nk = json.loads(p.read_text(encoding="utf-8"))
            kiem_khai(nk, KHAI_NHAT_KY)
            if [k for k in BAT_BUOC["nhat_ky"] if k not in nk] or not nk["goi"]:
                raise TuChoi("thiếu `tong`/`goi` hay 0 lời gọi (Đ3)")
            luc = _luc_tu_ten(p.name)
            vt_tong, vt_tep = van_tay(nk["tong"]), van_tay(nk)
            cha = next((v for v in vong if vt_tong in v["_noi"]), None)
            if cha is None:          # ⛔ khớp báo cáo nào ⇒ MỘT vòng riêng
                t = nk["tong"]
                u_that, u_uoc = _usd(t, "that")
                cha = {"loai": loai, "van_tay": vt_tep, "thoi_diem": luc, "checksum_skill": checksum_skill(loai, {}),
                       "_mo_coi": True, "che_do": "that", "ket": KET_DO if nk.get("loi") else KET_CHI_NK,
                       "ly_do": [str(nk["loi"])[:DAI_CHU_TOI_DA]] if nk.get("loi") else [],
                       "chi_so": {"tong": t, "nhan": m.group(2)}, "so_goi": int(t.get("so_goi") or 0),
                       "usd_that": u_that, "usd_uoc": u_uoc, "tep_nguon": p.name, "_noi": set()}
                vong.append(cha)
            else:
                cha["thoi_diem"] = max(cha["thoi_diem"], luc) if cha["thoi_diem"].time() != datetime.min.time() else luc
            for i, g in enumerate(nk["goi"]):
                goi.append({"_cha": cha["van_tay"], "tep_nhat_ky": p.name, "van_tay_tep": vt_tep, "thu_tu": i,
                            "mo_hinh": g["mo_hinh"], "agent": g.get("agent"), "skill": g.get("skill"),
                            "token_vao": int(g["token_vao"]), "token_ra": int(g["token_ra"]),
                            "cache_doc": int(g.get("cache_doc") or 0), "cache_ghi": int(g.get("cache_ghi") or 0),
                            "giay": float(g["giay"]), "usd": float(g["chi_phi_usd"]),
                            "nguon_usd": g.get("nguon_usd") or "ƯỚC", "stop_reason": str(g["stop_reason"]),
                            "nha_cung_cap": g.get("nha_cung_cap") or None, "duong": g.get("duong") or None,
                            "vung": g.get("vung") or None, "van_tay_yeu_cau": g["van_tay_yeu_cau"],
                            "van_tay_dap": g["van_tay_dap"]})
        except (TuChoi, json.JSONDecodeError, KeyError, TypeError, ValueError, AttributeError) as e:
            tu_choi.append(f"{TM_NHAT_KY}/{p.name}: {type(e).__name__} — {str(e)[:200]}")
    return {"vong": vong, "goi": goi, "tu_choi": tu_choi, "tim_thay": tim_thay}


# ══ GHI ══════════════════════════════════════════════════════════════════════════════════════════════════════════════
COT_VONG = ("loai", "van_tay", "thoi_diem", "ngon_ma", "checksum_skill", "che_do", "ket", "ly_do", "chi_so", "so_goi",
            "usd_that", "usd_uoc", "tep_nguon", "actor")
COT_GOI = ("vong_id", "tep_nhat_ky", "van_tay_tep", "thu_tu", "mo_hinh", "agent", "skill", "token_vao", "token_ra",
           "cache_doc", "cache_ghi", "giay", "usd", "nguon_usd", "stop_reason", "nha_cung_cap", "duong", "vung",
           "van_tay_yeu_cau", "van_tay_dap")


def dem_kho(conn) -> tuple[int, int]:
    with conn.cursor() as c:
        c.execute("SELECT (SELECT count(*) FROM fls_agent_vong), (SELECT count(*) FROM fls_agent_goi)")
        a, b = c.fetchone()
    return int(a), int(b)


def bo_mo_coi_da_day(conn, kh: dict) -> int:
    """`KQWEB-R1-01`: tệp nhật ký MỒ CÔI (⛔ khớp báo cáo nào) mà lời gọi ĐÃ ở kho dưới vòng KHÁC ⇒ bỏ cả vòng lẫn lời.

    Vòng mồ côi mang `van_tay` = vân tay TỆP; lời gọi mang `van_tay_tep` = chính nó. Tệp đã đẩy khi còn gắn báo cáo cũ ⇒ lời
    nằm dưới vòng có `van_tay` ≠ vân tay tệp. Vòng mồ côi do CHÍNH tệp ấy đẩy trước đó (`van_tay` = vân tay tệp) ⇒ vẫn là
    TRÙNG bình thường, ⛔ bỏ. Sửa `kh` tại chỗ; trả số vòng bỏ."""
    mc = [v["van_tay"] for v in kh["vong"] if v.get("_mo_coi")]
    if not mc:
        return 0
    with conn.cursor() as c:
        c.execute("SELECT DISTINCT g.van_tay_tep FROM fls_agent_goi g JOIN fls_agent_vong v ON v.vong_id = g.vong_id "
                  "WHERE g.van_tay_tep = ANY(%s) AND v.van_tay <> g.van_tay_tep", (mc,))
        da = {r[0] for r in c.fetchall()}
    kh["vong"] = [v for v in kh["vong"] if v["van_tay"] not in da]
    kh["goi"] = [g for g in kh["goi"] if g["_cha"] not in da]
    return len(da)


def ke_hoach(conn, kh: dict) -> dict[str, int]:
    """`mong` khai TRƯỚC khi ghi: vòng/lời nào ĐÃ có trong kho (theo vân tay) ⇒ trùng; còn lại ⇒ thêm.

    `mo_coi_rong` (`KQWEB-R1-01`) = vòng mồ côi SẼ THÊM mà MỌI lời của nó đã ở kho ⇒ vòng mang `so_goi` + USD mà 0 lời
    trong kho (Σ USD nhân đôi). Mong 0 — đo độc lập với `bo_mo_coi_da_day` (nếu hàm ấy hỏng, số này ĐỎ)."""
    with conn.cursor() as c:
        c.execute("SELECT van_tay FROM fls_agent_vong WHERE van_tay = ANY(%s)", ([v["van_tay"] for v in kh["vong"]],))
        co_v = {r[0] for r in c.fetchall()}
        c.execute("SELECT van_tay_tep, thu_tu FROM fls_agent_goi WHERE van_tay_tep = ANY(%s)",
                  (list({g["van_tay_tep"] for g in kh["goi"]}),))
        co_g = {(r[0], r[1]) for r in c.fetchall()}
    tv = sum(1 for v in kh["vong"] if v["van_tay"] in co_v)
    tg = sum(1 for g in kh["goi"] if (g["van_tay_tep"], g["thu_tu"]) in co_g)
    mo_coi_rong = sum(1 for v in kh["vong"] if v.get("_mo_coi") and v["van_tay"] not in co_v and all(
        (g["van_tay_tep"], g["thu_tu"]) in co_g for g in kh["goi"] if g["_cha"] == v["van_tay"]))
    return {"vong_them": len(kh["vong"]) - tv, "vong_trung": tv, "goi_them": len(kh["goi"]) - tg, "goi_trung": tg,
            "mo_coi_rong": mo_coi_rong}


def ghi(conn, kh: dict, actor: str, ngon_ma: str) -> dict[str, int]:
    """MỘT giao dịch. ⛔ UPDATE/DELETE nào (kho cũng ⛔ cho). Trả số dòng THÊM / TRÙNG đếm theo `RETURNING`."""
    from psycopg.types.json import Jsonb
    n = {"vong_them": 0, "vong_trung": 0, "goi_them": 0, "goi_trung": 0}
    id_cua: dict[str, int] = {}
    with conn.transaction(), conn.cursor() as c:
        for v in kh["vong"]:
            hang = dict(v, ngon_ma=ngon_ma, actor=actor, ly_do=Jsonb(v["ly_do"]), chi_so=Jsonb(v["chi_so"]))
            c.execute(f"INSERT INTO fls_agent_vong ({', '.join(COT_VONG)}) VALUES ({', '.join(['%s'] * len(COT_VONG))}) "
                      "ON CONFLICT (van_tay) DO NOTHING RETURNING vong_id", [hang[k] for k in COT_VONG])
            r = c.fetchone()
            if r:
                n["vong_them"] += 1
                id_cua[v["van_tay"]] = r[0]
            else:
                n["vong_trung"] += 1
                c.execute("SELECT vong_id FROM fls_agent_vong WHERE van_tay = %s", (v["van_tay"],))
                id_cua[v["van_tay"]] = c.fetchone()[0]
        for g in kh["goi"]:
            hang = dict(g, vong_id=id_cua[g["_cha"]])
            c.execute(f"INSERT INTO fls_agent_goi ({', '.join(COT_GOI)}) VALUES ({', '.join(['%s'] * len(COT_GOI))}) "
                      "ON CONFLICT (van_tay_tep, thu_tu) DO NOTHING RETURNING goi_id", [hang[k] for k in COT_GOI])
            n["goi_them" if c.fetchone() else "goi_trung"] += 1
    return n


def bao_cao(hang: list[tuple[str, Any, Any]]) -> int:
    do = 0
    for ten, gt, mong in hang:
        if mong is None:
            print(f"   {ten:58}  {gt}")
        else:
            ok = gt == mong
            do += not ok
            print(f"   [{'ĐẠT' if ok else 'ĐỎ'}] {ten:56}  {gt!r}  (mong {mong!r})")
    return do


def chay(goc: Path, dsn: str, *, kiem: bool, actor: str, ngon_ma: str, vai_mong: str) -> int:
    import psycopg
    kh = doc_tat_ca(goc)
    print("── BÁO CÁO (CHỈ số đếm — ⛔ nội dung, ⛔ mật khẩu) — chép từ dòng này tới hết, gửi lại")
    for x in kh["tu_choi"]:
        print(f"   ⛔ TỪ CHỐI {x}")
    so_bc = sum(1 for v in kh["vong"] if v["tep_nguon"] in {Path(r).name for r in TEP_BAO_CAO.values()})
    hang: list[tuple[str, Any, Any]] = [
        ("tệp tìm thấy (báo cáo + nhật ký; đếm)", kh["tim_thay"], None),
        ("tệp tìm thấy ≠ 0 (Đ3)", kh["tim_thay"] > 0, True),
        ("tệp bị TỪ CHỐI (khoá lạ · hỏng · nhãn lạ; đếm)", len(kh["tu_choi"]), 0),
        ("vòng từ báo cáo (đếm)", so_bc, None),
        ("vòng CHỈ từ nhật ký — ⛔ khớp báo cáo nào (đếm)", len(kh["vong"]) - so_bc, None),
        ("lời gọi đọc được (đếm; trước khi bỏ vòng mồ côi đã đẩy)", len(kh["goi"]), None),
    ]
    for v in kh["vong"]:
        hang.append((f"  · {v['loai']} · {v['tep_nguon'][:34]} · KẾT", v["ket"], None))
    try:
        conn = psycopg.connect(dsn, autocommit=True)
    except Exception as e:  # noqa: BLE001 — ⛔ nối được ⇒ ĐỎ có tên, ⛔ traceback mang DSN
        hang.append(("nối kho", f"⛔ {type(e).__name__}", "được"))
        do = bao_cao(hang)
        print(f"\n══ chế độ: {'--kiem (chỉ đọc)' if kiem else 'đẩy'} · KẾT: ĐỎ — {do} mục khác mong")
        return 1
    with conn:
        with conn.cursor() as c:
            c.execute("SELECT current_user")
            vai = c.fetchone()[0]
        hang.append(("vai nối kho", vai, vai_mong))
        try:
            truoc = dem_kho(conn)
            n_bo = bo_mo_coi_da_day(conn, kh)
            mong = ke_hoach(conn, kh)
        except Exception as e:  # noqa: BLE001 — bảng chưa có (chưa di trú 0028) ⇒ ĐỎ có tên
            hang.append(("đọc hai sổ agent (di trú 0028 đã áp?)", f"⛔ {type(e).__name__}", "được"))
            do = bao_cao(hang)
            print(f"\n══ chế độ: {'--kiem (chỉ đọc)' if kiem else 'đẩy'} · KẾT: ĐỎ — {do} mục khác mong")
            return 1
        hang += [("KẾ HOẠCH · vòng sẽ THÊM", mong["vong_them"], None), ("KẾ HOẠCH · vòng TRÙNG bỏ qua", mong["vong_trung"], None),
                 ("KẾ HOẠCH · lời gọi sẽ THÊM", mong["goi_them"], None),
                 ("KẾ HOẠCH · lời gọi TRÙNG bỏ qua", mong["goi_trung"], None),
                 ("KẾ HOẠCH · vòng CHỈ-nhật-ký BỎ vì lời ĐÃ ở kho dưới vòng khác (đếm)", n_bo, None),
                 ("KẾ HOẠCH · vòng mồ côi THÊM mà 0 lời MỚI (nhân USD)", mong["mo_coi_rong"], 0)]
        ghi_duoc = not kiem and not kh["tu_choi"]
        n = {"vong_them": 0, "vong_trung": 0, "goi_them": 0, "goi_trung": 0}
        if ghi_duoc:
            n = ghi(conn, kh, actor, ngon_ma)
    with psycopg.connect(dsn, autocommit=True) as c2:       # ĐO bằng KẾT NỐI MỚI — ⛔ tin số `RETURNING`
        sau = dem_kho(c2)
    m = mong if ghi_duoc else {"vong_them": 0, "vong_trung": 0, "goi_them": 0, "goi_trung": 0}   # (ĐÃ lọc mồ côi ở `kh`)
    hang += [
        ("vòng · THÊM (đo kho trước→sau)", sau[0] - truoc[0], m["vong_them"]),
        ("vòng · TRÙNG bỏ qua (RETURNING rỗng)", n["vong_trung"], m["vong_trung"]),
        ("lời gọi · THÊM (đo kho trước→sau)", sau[1] - truoc[1], m["goi_them"]),
        ("lời gọi · TRÙNG bỏ qua (RETURNING rỗng)", n["goi_trung"], m["goi_trung"]),
        ("vòng trong kho sau lượt (đếm)", sau[0], None),
        ("lời gọi trong kho sau lượt (đếm)", sau[1], None),
    ]
    do = bao_cao(hang)
    che = "--kiem (chỉ đọc)" if kiem else ("đẩy — ⛔ GHI vì có tệp bị từ chối" if kh["tu_choi"] else "đẩy")
    print(f"\n══ chế độ: {che} · KẾT: {'ĐẠT' if do == 0 else f'ĐỎ — {do} mục khác mong'}")
    return 0 if do == 0 else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="day_ket_qua_agent.py")
    p.add_argument("--goc", type=Path, default=GOC_REPO, help="thư mục chứa docs/ITL/… (mặc định gốc repo)")
    p.add_argument("--kiem", action="store_true", help="CHỈ ĐỌC: kiểm tệp + kế hoạch, ⛔ ghi")
    p.add_argument("--actor", default="", help="người đẩy ([A-Za-z0-9._-], ⛔ email)")
    p.add_argument("--ngon-ma", required=True, help="git HEAD ngắn lúc đẩy (11_*.sh tự lấy)")
    p.add_argument("--vai-mong", default="fls_ghi", help="vai kho mong nối (mặc định fls_ghi)")
    a = p.parse_args(argv)
    if not re.fullmatch(r"[0-9a-f]{7,40}", a.ngon_ma):
        print("⛔ --ngon-ma phải là SHA git (7–40 hex)", file=sys.stderr)
        return 2
    if not a.kiem:
        if os.environ.get("FLS_CHO_GHI_THAT") != "1":
            print("⛔ đẩy kết quả là GHI vào kho — đòi FLS_CHO_GHI_THAT=1", file=sys.stderr)
            return 2
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,60}", a.actor):
            print("⛔ cần --actor <tên.người> (chỉ [A-Za-z0-9._-]; ⛔ email, ⛔ rỗng)", file=sys.stderr)
            return 2
    dsn = os.environ.get("PG_DSN", "")
    if not dsn:
        print("⛔ thiếu PG_DSN", file=sys.stderr)
        return 2
    return chay(a.goc, dsn, kiem=a.kiem, actor=a.actor or "kiem", ngon_ma=a.ngon_ma, vai_mong=a.vai_mong)


if __name__ == "__main__":
    raise SystemExit(main())
