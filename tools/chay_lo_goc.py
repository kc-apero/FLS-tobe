# -*- coding: utf-8 -*-
"""CHẠY MỘT LÔ TỆP GỐC ⇒ (đề xuất ánh xạ) ⇒ MÃ chuẩn hoá về RI ⇒ `chay_ri_thang` ⇒ ITL_ADJUST + CCR — `WO-427` (lát 02/12 · làn D).

Hai chế độ (chọn ĐÚNG MỘT):

  ① THƯ MỤC (dòng lệnh thuần, ⛔ kho) — chủ/CI chạy tay, và `ĐẦU–CUỐI` của bài:
       python tools/chay_lo_goc.py --thu-muc <dir> --ky 2026-09 --ra <dir ngoài repo> [--anh-xa <json>…]
           [--kho-truoc <dir>] [--that --mo-hinh sonnet|opus [--tran-usd 1.5]]
     Mỗi tệp của `--thu-muc` ⇒ `nhan_khuon.nhan` (làn A):
        · `RI_KHOP`   tiêu đề đã là khuôn RI ⇒ CHÉP vào `<ra>/ri_chuan_hoa/`
        · `DA_DUYET`  có bản ánh xạ (`--anh-xa`) ⇒ `chuan_hoa` (làn A) ⇒ ghi CSV RI; `doi_chieu` ĐỎ ⇒ DỪNG, nêu LUẬT (exit 2)
        · `KHUON_MOI` ⇒ `de_xuat` (làn B) ⇒ ghi `<ra>/DE_XUAT_<tệp>.json`, exit 3 «chờ duyệt» (⛔ chạy engine)
        · `DO`        ⇒ ĐỎ nêu luật (exit 2)
     Đủ RI ⇒ gọi `chay_ri_thang.main` trên thư mục RI (CÁCH LY `CanhDoc` giữ NGUYÊN) với `--cho-thieu h1000,plt`
     (quyết chủ D3: thiếu H1000/PLT mà ⛔ có bản trước ⇒ CẢNH BÁO `W-THIEU-01`, vẫn ra ITL/CCR).

  ② KHO (thân của Cloud Run Job `fls-staging-lo`, `tools/staging/app/lo_job.sh`):
       python tools/chay_lo_goc.py --lo-id N --buoc de_xuat|chay [--that --mo-hinh sonnet|opus]
     Đọc tệp `goc` của lô qua `fls.repo.lo_repo` (làn C; vai ĐỌC `PG_DSN`), ghi `ri`/`ra` + sự kiện lô bằng vai GHI
     `PG_DSN_GHI` (⛔ mật khẩu trong DSN — `PGPASSFILE` lo). Thư mục làm việc tạm 700 NGOÀI repo, xoá cuối lượt.
     `de_xuat`: KHUON_MOI ⇒ `luu_ban_anh_xa` (trạng thái DE_XUAT) ⇒ sự kiện `DE_XUAT_XONG`.
     `chay`: còn KHUON_MOI/DO ⇒ `LOI` + exit 3/2 · đủ ⇒ chuẩn hoá ⇒ chạy ⇒ `them_tep(ri…)` `them_tep(ra…)` ⇒ `XONG`.

Mã thoát: `0` ĐẠT · `1` lượt chạy ĐỎ (từ `chay_ri_thang`) · `2` ĐỎ đầu vào/đối chiếu/cấu hình · `3` chờ duyệt (còn KHUON_MOI).

⭐ Hàm làn A/B/C nạp LƯỜI (`nap_ham` · `nap_lo_repo`) và tiêm được (`HAM` · `LO_REPO` · `KET_NOI`) — làn chưa gộp ⇒ bài dùng bản GIẢ
   ĐÚNG chữ ký (`tests/agent/ham_lan_gia.py`); thiếu mà ⛔ tiêm ⇒ `LoiLo` có tên (⛔ im lặng).
⛔ Khoá OpenRouter CHỈ đọc từ biến môi trường `OPENROUTER_API_KEY` bởi `fls.agent.mo_hinh` (⛔ argv · ⛔ log · ⛔ cờ `--khoa`).
⛔ Số tiền ⛔ đi qua mô hình (QĐ-ITL-154): mô hình chỉ ĐỀ XUẤT ánh xạ (tiêu đề cột); MÃ chuẩn hoá + đối chiếu độc lập.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import importlib
import json
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "tools"))

import chay_ri_thang as crt  # noqa: E402
import ri_thang as rt  # noqa: E402
from fls.nap_csv import khuon_anh_xa as k  # noqa: E402
from fls.agent.hop_dong_4a import HO_4A as HO_HOP_LE  # noqa: E402   # 7 họ (bank · cash · p100 · pe · pi · h1000 · plt) — họ của `ho_goi_y` (≠ `lo_repo.HO` dùng `fps`)

THU_MUC_RI = "ri_chuan_hoa"
#: ⭐ `WO-449` (rules v2): đường MẶC ĐỊNH = `tools/chay_4a.py` (A2 → A3 → A4). Đường cũ `chay_ri_thang` (engine tháng + chuỗi A1→A4 cũ) CÒN, sau cờ
#: `--duong-cu` · biến `FLS_DUONG_CU=1` · hoặc đổi hằng này ⇒ `"cu"` — cho tới khi chủ bỏ.
DUONG_MAC_DINH = "4a"
#: Nguồn cấu hình của đường 4A (⛔ trong repo): biến môi trường ⇒ cờ của `chay_4a`. `FLS_4A_MAPPING_MASTER` BẮT BUỘC; còn lại tuỳ chọn.
ENV_4A = (("FLS_4A_MAPPING_MASTER", "--mapping-master"), ("FLS_4A_LUAT", "--luat"), ("FLS_4A_THAM_CHIEU", "--tham-chieu"),
          ("FLS_4A_LICH_SU", "--lich-su"), ("FLS_4A_DAP_AN_HD1", "--dap-an-hd1"))
HO_CHO_THIEU_CLI = "h1000,plt"          # quyết chủ D3 — CHỈ do CLI này bật (mặc định của `chay_ri_thang` giữ R0)
KET_THOAT = {"DAT": 0, "DO_CHAY": 1, "DO_DAU_VAO": 2, "CHO_DUYET": 3}


class LoiLo(RuntimeError):
    """Lỗi CÓ TÊN của lượt (⛔ giá trị ô trong lời)."""


# ───────────────────────────── hàm làn A · B · C (tiêm được) ─────────────────────────────
@dataclass
class HamLan:
    """Ba hàm làn A/B — chữ ký theo bảng luật chung `LAT-0212-luat-chung.md`:
       nhan(noi_dung: bytes, ten: str, ban_da_duyet: dict[str, dict]) -> dict
       chuan_hoa(noi_dung: bytes, ban: dict, ky: str | None = None) -> tuple[str, dict]      (4A1: `ky` thêm, tuỳ chọn)
       de_xuat(noi_dung: bytes, ten: str, ky: str, ncc) -> dict"""
    nhan: Callable[..., dict]
    chuan_hoa: Callable[..., tuple[str, dict]]
    de_xuat: Callable[..., dict]


HAM: HamLan | None = None               # bài tiêm bản GIẢ; None ⇒ nạp THẬT từ `fls.nap_csv`
LO_REPO: Any = None                      # tiêm bản giả của `fls.repo.lo_repo`; None ⇒ nạp THẬT
KET_NOI: Callable[[str], Any] | None = None   # tiêm: dsn ⇒ kết nối; None ⇒ `psycopg.connect(dsn, autocommit=True)`


def nap_ham() -> HamLan:
    if HAM is not None:
        return HAM
    try:
        from fls.nap_csv.chuan_hoa import chuan_hoa
        from fls.nap_csv.de_xuat_anh_xa import de_xuat
        from fls.nap_csv.nhan_khuon import nhan
    except ImportError as e:
        raise LoiLo(f"LAN_CHUA_GOP: thiếu hàm làn A/B ({e.name or e}) — gộp `isp/A0212` · `isp/B0212` vào nhánh này, "
                    f"hoặc tiêm `chay_lo_goc.HAM` (bài thử)") from e
    return HamLan(nhan=nhan, chuan_hoa=chuan_hoa, de_xuat=de_xuat)


def nap_lo_repo() -> Any:
    if LO_REPO is not None:
        return LO_REPO
    try:
        from fls.repo import lo_repo
    except ImportError as e:
        raise LoiLo(f"LAN_CHUA_GOP: thiếu `fls.repo.lo_repo` (làn C) — gộp `isp/C0212` vào nhánh này ({e})") from e
    return lo_repo


def mo_ket_noi(dsn: str) -> Any:
    if KET_NOI is not None:
        return KET_NOI(dsn)
    import psycopg
    return psycopg.connect(dsn, autocommit=True)


# ───────────────────────────── tiện ích ─────────────────────────────
_AN_TOAN = re.compile(r"[^A-Za-z0-9._-]")


def ten_an_toan(ten: str) -> str:
    """Chỉ tên cuối (⛔ `..`/đường) + ký tự an toàn — tên tệp người tải KHÔNG được chọn đường ghi."""
    t = _AN_TOAN.sub("_", Path(ten).name) or "tep"
    return t.lstrip(".") or "tep"


def doc_ban(duong: Path) -> list[dict]:
    """Một tệp `--anh-xa` = MỘT bản K1 hoặc danh sách bản. Thiếu khoá K1 ⇒ `LoiLo` nêu TÊN khoá."""
    try:
        d = json.loads(duong.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise LoiLo(f"--anh-xa `{duong.name}`: ⛔ đọc được JSON ({type(e).__name__})") from e
    ds = d if isinstance(d, list) else [d]
    for b in ds:
        if not isinstance(b, dict):
            raise LoiLo(f"--anh-xa `{duong.name}`: mỗi bản phải là đối tượng JSON")
        thieu = [x for x in k.KHOA_BAN if x not in b]
        if thieu:
            raise LoiLo(f"--anh-xa `{duong.name}`: bản ⛔ hợp lệ — thiếu khoá {thieu}")
    return ds


def kiem_ban_de_xuat(ban: Any) -> list[str]:
    if not isinstance(ban, dict):
        return ["⛔ trả về đối tượng JSON"]
    return [f"thiếu khoá {x}" for x in k.KHOA_BAN if x not in ban]


# ───────────────────────────── phân loại + chuẩn hoá (CHUNG cho hai chế độ) ─────────────────────────────
@dataclass
class KetQuaLo:
    nhan: list[dict] = field(default_factory=list)                 # mỗi tệp: ten · ket · ho · luat · van_tay_khuon
    ri: list[tuple[str, bytes]] = field(default_factory=list)      # (tên tệp RI, nội dung)
    de_xuat: list[tuple[str, dict]] = field(default_factory=list)  # (tên tệp gốc, bản K1)
    khuon_moi: list[str] = field(default_factory=list)             # tên MỌI tệp KHUON_MOI (kể cả khi ⛔ gọi `de_xuat`)
    do: list[str] = field(default_factory=list)                    # dòng ĐỎ có tên luật (⛔ giá trị)
    doi_chieu: dict[str, dict] = field(default_factory=dict)


def phan_loai(tep: list[tuple[str, bytes]], ky: str, ban_da_duyet: dict[str, dict], ham: HamLan, ncc: Any = None,
              chuan_hoa_ca: bool = True, goi_de_xuat: bool = True, ho_goi_y: dict[str, str | None] | None = None) -> KetQuaLo:
    """⭐ Một lượt qua TOÀN BỘ tệp (⛔ dừng ở tệp ĐỎ đầu tiên — người dùng thấy MỌI lỗi một lần).
    `chuan_hoa_ca=False` (bước `de_xuat` của Job) ⇒ chỉ nhận + đề xuất; ⛔ chép RI · ⛔ chuẩn hoá.
    `goi_de_xuat=False` (bước `chay` của Job) ⇒ tệp KHUON_MOI chỉ được GHI TÊN (`khuon_moi`) — ⛔ gọi `de_xuat` (tốn tiền khi THẬT, vô ích
    vì bước `chay` dừng ở «chờ duyệt»).
    `ho_goi_y` (WO-431) = `{tên tệp: họ chủ chọn | None}`, họ theo `hop_dong_4a.HO_4A` (7 họ):
      · gợi ý ⛔ thuộc `HO` ⇒ tệp ĐỎ `R-HO-02`;
      · tệp nhận `RI_KHOP` mà họ KHÁC gợi ý ⇒ tệp ĐỎ `R-HO-01: chủ chọn <họ> · tiêu đề khớp RI <họ>` (⛔ đi tiếp như RI);
      · tệp `KHUON_MOI` có gợi ý ⇒ `de_xuat(…, ho=<gợi ý>)` (CHỈ truyền `ho` khi CÓ gợi ý — `None` ⇒ hành vi cũ)."""
    kq = KetQuaLo()
    dung: set[str] = set()
    for stt, (ten, nd) in enumerate(sorted(tep, key=lambda x: x[0]), 1):
        h = (ho_goi_y or {}).get(ten)
        # R1-01: họ chủ chọn đi vào `nhan` (CHỈ khi CÓ — bản giả 3 đối số vẫn chạy); `nhan` chỉ áp bản đã duyệt CÙNG họ
        n = ham.nhan(nd, ten, ban_da_duyet, **({"ho": h} if h is not None and h in HO_HOP_LE else {}))
        ket = n.get("ket")
        kq.nhan.append({"ten": ten, "ket": ket, "ho": n.get("ho"), "luat": list(n.get("luat") or []),
                        "van_tay_khuon": n.get("van_tay_khuon", "")})
        if h is not None and h not in HO_HOP_LE:
            kq.do.append(f"`{ten}`: R-HO-02: gợi ý họ `{h}` ⛔ thuộc {list(HO_HOP_LE)}")
        elif ket in ("RI_KHOP", "DA_DUYET") and h is not None and k.ho_cua_ban({"ho": n.get("ho")}) != k.ho_cua_ban({"ho": h}):
            kq.do.append(f"`{ten}`: R-HO-01: chủ chọn {h} · " + ("tiêu đề khớp RI " if ket == "RI_KHOP" else "bản đã duyệt là họ ") + f"{n.get('ho')}")
        elif ket not in k.KET_NHAN:
            kq.do.append(f"`{ten}`: nhận khuôn trả kết cục `{ket}` ⛔ thuộc {k.KET_NHAN} (⛔ đo được ⇒ ĐỎ)")
        elif ket == "DO":
            kq.do.append(f"`{ten}`: ĐỎ nhận khuôn — luật {', '.join(n.get('luat') or ['⛔ nêu luật'])}")
        elif ket == "KHUON_MOI":
            kq.khuon_moi.append(ten)
            if not goi_de_xuat:
                continue
            b = ham.de_xuat(nd, ten, ky, ncc, **({"ho": h} if h is not None else {}))
            canh = b.get("canh") if isinstance(b, dict) else None
            if h is None and isinstance(canh, dict) and canh.get("ho_chac") is False:
                # A1-01: ⛔ chọn ⇒ máy chấm độ phủ cột bắt buộc, ⛔ MẶC ĐỊNH bank; hoà/thấp ⇒ R-HO-02 (⛔ lưu bản đoán — người chọn họ rồi đề xuất lại)
                kq.do.append(f"`{ten}`: R-HO-02: máy ⛔ chắc họ (điểm hoà hoặc thấp) — chọn họ ở ô Họ rồi Đề xuất lại")
                continue
            thieu = kiem_ban_de_xuat(b) or kiem_hop_dong_de_xuat(b, n.get("van_tay_khuon"))
            if thieu:
                kq.do.append(f"`{ten}`: đề xuất ánh xạ ⛔ hợp lệ — {'; '.join(thieu)}")
            else:
                kq.de_xuat.append((ten, b))
        elif not chuan_hoa_ca:
            continue
        elif ket == "RI_KHOP":
            kq.ri.append((_ten_ri(ten, stt, dung, "ri_khop"), nd))
        elif ket == "DA_DUYET":
            ban = ban_da_duyet.get(k.khoa_ban(k.ho_cua_ban({"ho": n.get("ho")}), n.get("van_tay_khuon", "")))
            if ban is None:
                ban = ban_da_duyet.get(n.get("van_tay_khuon", ""))        # khoá CŨ chỉ-vân-tay (bản dựng tay · bài cũ)
            if ban is None:
                kq.do.append(f"`{ten}`: DA_DUYET nhưng ⛔ có bản ánh xạ cho vân tay `{n.get('van_tay_khuon')}` (R-ANHXA-03)")
                continue
            csv_ri, dc = ham.chuan_hoa(nd, ban, ky=ky)          # 4A1: `ky` chỉ để thay `{KY}` ở cột `Kỳ lương` (H1000, A1-10)
            kq.doi_chieu[ten] = dc
            if (dc or {}).get("ket") != "XANH":
                luat = (dc or {}).get("luat") or ["⛔ nêu luật"]
                kq.do.append(f"`{ten}`: ĐỎ đối chiếu chuẩn hoá — luật {', '.join(luat)} "
                             f"(dòng gốc {(dc or {}).get('so_dong_goc')} · dòng RI {(dc or {}).get('so_dong_ri')} · "
                             f"dòng rỗng {(dc or {}).get('so_dong_rong')})")
            else:
                kq.ri.append((_ten_ri(ten, stt, dung, "ri_chuan_hoa"), csv_ri.encode("utf-8")))
    return kq


def kiem_hop_dong_de_xuat(b: Any, van_tay_nhan: str | None) -> list[str]:
    """Quyết orchestrator 02/12: vân tay của `nhan_khuon.nhan` là NGUỒN SỰ THẬT (đó là khoá sẽ được TRA ở lần chạy sau). Bản của
    `de_xuat` (làn B) mang vân tay KHÁC ⇒ ĐỎ có tên `LOI_HOP_DONG` nêu hai giá trị RÚT GỌN (8 ký tự đầu) — ⛔ ghi đè, ⛔ bọc `ly_do`.
    `ly_do` phải là {cột RI: câu} (`lo_repo.kiem_ban`); chuỗi ⇒ ĐỎ cùng tên. Rỗng = hợp lệ."""
    if not isinstance(b, dict):
        return ["LOI_HOP_DONG: `de_xuat` ⛔ trả đối tượng JSON"]
    loi = []
    vt = b.get("van_tay_khuon")
    if van_tay_nhan and vt != van_tay_nhan:
        loi.append(f"LOI_HOP_DONG: vân tay `de_xuat`={str(vt)[:8]}… ≠ vân tay `nhan`={str(van_tay_nhan)[:8]}… (nhan là nguồn sự thật; "
                   f"làn B phải dùng `nhan_khuon.van_tay_khuon`)")
    if not isinstance(b.get("ly_do"), dict):
        loi.append(f"LOI_HOP_DONG: `ly_do` kiểu {type(b.get('ly_do')).__name__} ⛔ phải {{cột RI: câu}}")
    return loi


def _ten_ri(ten: str, stt: int, dung: set[str], tien_to: str) -> str:
    base = ten_an_toan(ten)
    if not base.lower().endswith(".csv"):
        base += ".csv"
    t = base if tien_to == "ri_khop" else f"{Path(base).stem}.ri.csv"
    while t in dung:
        t = f"{stt:02d}_{t}"
    dung.add(t)
    return t


def in_ket_qua(kq: KetQuaLo) -> None:
    for x in kq.nhan:
        print(f"NHẬN {x['ten']} ⇒ {x['ket']}" + (f" · họ {x['ho']}" if x["ho"] else "") +
              (f" · luật {', '.join(x['luat'])}" if x["luat"] else ""))
    for x in kq.do:
        print(f"ĐỎ: {x}")


# ───────────────────────────── mô hình (--that) ─────────────────────────────
DUNG_NCC: Callable[[list], Any] | None = None    # bài tiêm: `nhat_ky ⇒ ncc`; None ⇒ `de_xuat_anh_xa.dung_ncc_that` (làn B)


def dung_ncc_de_xuat(a: argparse.Namespace, ra: Path) -> tuple[Any, list]:
    """GIẢ ⇒ `None` (đề xuất tất định bằng từ đồng nghĩa, 0 lời gọi). THẬT ⇒ `de_xuat_anh_xa.dung_ncc_that` (làn B: Sonnet 5.5 ghim,
    OpenRouter ZDR, trần 0,20 USD/tệp; mọi chốt `mo_hinh.kiem_chot_that` chạy TRƯỚC khi gửi 1 byte). Khoá chỉ từ `os.environ`.
    ⚠ `--mo-hinh` chỉ chọn mô hình của CHUỖI `chay_ri_thang`; bước ĐỀ XUẤT dùng mô hình do làn B ghim (GIẢ ĐỊNH ghi ở BG-428)."""
    nk: list = []
    if not a.that:
        return None, nk
    if DUNG_NCC is not None:
        return DUNG_NCC(nk), nk
    try:
        from fls.nap_csv.de_xuat_anh_xa import dung_ncc_that
    except ImportError as e:
        raise LoiLo(f"LAN_CHUA_GOP: thiếu `fls.nap_csv.de_xuat_anh_xa.dung_ncc_that` (làn B) ({e.name or e})") from e
    return dung_ncc_that(nhat_ky=nk), nk


def ghi_nk_de_xuat(ncc: Any, nk: list, ky: str, ra: Path) -> None:
    if ncc is None or not nk:
        return
    import chay_agent_voi as cav
    p = cav.ghi_nhat_ky({"de_xuat": ncc}, f"lo_de_xuat_{ky}", tm=ra)
    if p:
        os.chmod(p, 0o600)


# ───────────────────────────── CHẾ ĐỘ THƯ MỤC ─────────────────────────────
def chay_thu_muc(a: argparse.Namespace) -> int:
    ra = rt.thu_muc_ngoai_repo(a.ra)
    d = Path(a.thu_muc).expanduser()
    if not d.is_dir():
        raise LoiLo(f"--thu-muc `{d}` ⛔ tồn tại")
    tep = [(p.name, p.read_bytes()) for p in sorted(d.iterdir()) if p.is_file() and not p.name.startswith(".")]
    if not tep:
        print(f"ĐỎ: thư mục `{d.name}` ⛔ có tệp nào (0 tệp — ⛔ coi là 'không lệch')")
        print("KẾT: ĐỎ")
        return KET_THOAT["DO_DAU_VAO"]
    ban_da_duyet: dict[str, dict] = {}
    for dg in a.anh_xa or []:
        for b in doc_ban(Path(dg).expanduser()):
            ban_da_duyet[k.khoa_ban(k.ho_cua_ban(b), b["van_tay_khuon"])] = b
    ham = nap_ham()
    try:
        ncc, nk = dung_ncc_de_xuat(a, ra)
    except Exception as e:                                  # CamGoiThat · ChuaDung (khoá/chốt) — tên lỗi, ⛔ nội dung
        if type(e).__name__ in ("CamGoiThat", "ChuaDung"):
            print(f"ĐỎ: {type(e).__name__}: {e}")
            print("KẾT: ĐỎ")
            return KET_THOAT["DO_DAU_VAO"]
        raise
    try:
        kq = phan_loai(tep, a.ky, ban_da_duyet, ham, ncc)
    finally:
        ghi_nk_de_xuat(ncc, nk, a.ky, ra)
    in_ket_qua(kq)
    for ten, b in kq.de_xuat:
        rt.ghi_600(ra / f"DE_XUAT_{ten_an_toan(ten)}.json", json.dumps(b, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
        print(f"ĐỀ XUẤT {ten} ⇒ DE_XUAT_{ten_an_toan(ten)}.json (khuôn mới — chờ duyệt ánh xạ)")
    if kq.do:
        print("KẾT: ĐỎ")
        return KET_THOAT["DO_DAU_VAO"]
    if kq.de_xuat:
        print(f"CHỜ DUYỆT: {len(kq.de_xuat)} tệp khuôn mới — duyệt bản ánh xạ rồi chạy lại với `--anh-xa` (⛔ chạy engine)")
        print("KẾT: CHỜ DUYỆT")
        return KET_THOAT["CHO_DUYET"]
    ri_dir = ra / THU_MUC_RI
    ghi_ri(ri_dir, kq.ri)
    return goi_chay_ri_thang(a, ri_dir, ra, kq)


def ghi_ri(ri_dir: Path, ri: list[tuple[str, bytes]]) -> None:
    ri_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(ri_dir, 0o700)
    for old in ri_dir.glob("*"):                            # lượt trước ⛔ lẫn vào lô này
        if old.is_file():
            old.unlink()
    for ten, nd in ri:
        _ghi_bytes_600(ri_dir / ten, nd)


def _ghi_bytes_600(p: Path, nd: bytes) -> None:
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(nd)
    os.chmod(p, 0o600)


def dung_cu(a: argparse.Namespace) -> bool:
    return bool(getattr(a, "duong_cu", False)) or os.environ.get("FLS_DUONG_CU") == "1" or DUONG_MAC_DINH == "cu"


def gop_doi_chieu(kq: KetQuaLo | None) -> dict[str, dict]:
    """`{họ: doi_chieu}` cho phía GỐC của A4-01 — cộng số đếm/Σ của các tệp CÙNG họ (kết quả `chuan_hoa` của A1). Tệp ⛔ qua `chuan_hoa`
    (RI_KHOP) ⇒ vắng ⇒ `chay_4a` tự đặt gốc := RI và GHI NHẬN."""
    from decimal import Decimal
    ho_cua = {x["ten"]: x["ho"] for x in (kq.nhan if kq else []) if x.get("ho")}
    ra: dict[str, dict] = {}
    for ten, dc in ((kq.doi_chieu if kq else {}) or {}).items():
        ho = ho_cua.get(ten)
        if not ho or not isinstance(dc, dict):
            continue
        g = ra.setdefault(ho, {"so_dong_goc": 0, "so_dong_rong": 0, "sigma": {}, "dong_bo": {"so": 0, "no": "0", "co": "0"},
                               "ngoai_ky": {"so": 0, "no": "0", "co": "0"}})
        g["so_dong_goc"] += int(dc.get("so_dong_goc") or 0)
        g["so_dong_rong"] += int(dc.get("so_dong_rong") or 0)
        for k in ("no_mong", "co_mong"):
            v = (dc.get("sigma") or {}).get(k)
            if v is not None:
                g["sigma"][k] = format(Decimal(g["sigma"].get(k, "0")) + Decimal(str(v)), "f")
        for k in ("dong_bo", "ngoai_ky"):
            x = dc.get(k)
            if isinstance(x, dict):
                g[k] = {"so": int(g[k]["so"]) + int(x.get("so") or 0), "no": format(Decimal(g[k]["no"]) + Decimal(str(x.get("no") or 0)), "f"),
                        "co": format(Decimal(g[k]["co"]) + Decimal(str(x.get("co") or 0)), "f")}
        for k in ("va_cham", "tien_am", "ref_rong", "ft_ngay"):
            if k in dc:
                g[k] = g.get(k, 0) + int(dc[k] or 0) if not isinstance(dc[k], dict) else dc[k]
    return ra


NEED_CFA2 = "need to allocate to cfa2"


def nap_cau_hinh_4a(cn: Any, tam: Path) -> dict[str, str]:
    """⭐ `WO-449` chế độ KHO: dựng HAI tệp cấu hình của đường 4A TỪ KHO (vai ĐỌC) — Mapping Master `{Source: LE}` (IX.ORG `tk_le`) và danh mục A4-09/A4-15
    (IX.VEN: vendor · CDT1 · cach_tinh; `fls_mapping_master`: HD cần phân bổ → Method). Ghi vào `tam` (700, xoá cuối lượt). → `{cờ: đường dẫn}`.
    Kho chưa khai ⇒ `LoiLo` CÓ TÊN (⛔ chạy với danh mục rỗng — Đ3)."""
    from fls.repo import cau_hinh_repo as ch
    try:
        org, ven = ch.doc_org(cn), ch.doc_ven(cn)
    except ch.LoiCauHinh as e:
        raise LoiLo(f"CAU_HINH_4A: kho ⛔ đọc được IX.ORG/IX.VEN ({type(e).__name__}) — nạp cấu hình trước, hoặc đặt `FLS_4A_MAPPING_MASTER` + `FLS_4A_THAM_CHIEU`") from e
    with cn.cursor() as cur:
        cur.execute("SELECT hd_code, need_cfa2, method_cfa2 FROM fls_mapping_master")
        mm = cur.fetchall()
    if not org.tk_le or not ven.dong or not mm:
        raise LoiLo(f"CAU_HINH_4A: kho có IX.ORG {len(org.tk_le)} TK · IX.VEN {len(ven.dong)} dòng · Mapping Master {len(mm)} dòng — ⛔ có gì để soát (mẫu số 0)")
    theo_ven: dict[str, set[str]] = {}
    for d in ven.dong:
        theo_ven.setdefault(d.vendor, set()).add(d.cach_tinh)
    tc = {"ven": {v: sorted(c) for v, c in sorted(theo_ven.items())}, "cdt1": sorted(ven.cdt1),
          "hd_can_phan_bo": {str(h).strip(): str(m or "").strip() for h, n, m in mm if h and str(n or "").strip().lower() == NEED_CFA2}}
    p1, p2 = tam / "mapping_master_4a.json", tam / "tham_chieu_4a.json"
    rt.ghi_600(p1, json.dumps(dict(org.tk_le), ensure_ascii=False, sort_keys=True))
    rt.ghi_600(p2, json.dumps(tc, ensure_ascii=False, sort_keys=True))
    ra = {"FLS_4A_MAPPING_MASTER": str(p1), "FLS_4A_THAM_CHIEU": str(p2)}
    luat = nap_luat_4a(cn)
    if luat:
        p3 = tam / "luat_4a.json"
        rt.ghi_600(p3, json.dumps(luat, ensure_ascii=False, sort_keys=True, default=str))
        ra["FLS_4A_LUAT"] = str(p3)
    return ra


def nap_luat_4a(cn: Any) -> list[dict]:
    """Rule của A3 từ kho (`fls.repo.luat_repo`, làn 4A3): `DA_DUYET` (GHI Final) + `DE_XUAT` (chỉ gợi ý) — ⛔ `TU_CHOI`. Làn 4A3 CHƯA gộp ⇒ `[]` (A3 chạy
    không rule; ⛔ ĐỎ vì đó là trạng thái thật của kho). Chữ ký thật `doc_luat(conn, khoi=None, trang_thai=None)` đã ĐO ở `isp/4A3` (a14ee43) — lệch ⇒ `LoiLo` có tên.
    ⭐ Nạp bằng `importlib.import_module` ⛔ không `from fls.repo import luat_repo`: dạng `from` lấy THUỘC TÍNH của gói (sau khi 4A3 gộp, thuộc tính ấy có thật
    và đi vòng `sys.modules`) ⇒ bài tiêm giả/`None` bị bỏ qua, chạm mô-đun thật."""
    try:
        lr = importlib.import_module("fls.repo.luat_repo")
    except ImportError:
        return []
    ra: list[dict] = []
    for tt in ("DA_DUYET", "DE_XUAT"):
        try:
            ra += [dict(x) for x in lr.doc_luat(cn, trang_thai=tt)]
        except TypeError as e:
            raise LoiLo("CAU_HINH_4A: `luat_repo.doc_luat` chữ ký ≠ (conn, khoi=None, trang_thai=None) — làn 4A3 đổi chữ ký?") from e
    return ra


def goi_chay_4a(a: argparse.Namespace, ri_dir: Path, ra: Path, kq: KetQuaLo | None = None, cau_hinh: dict[str, str] | None = None) -> int:
    """⭐ `WO-449`: gọi `chay_4a.main` (hai cửa sổ cách ly · A2 → A3 → A4 · ghi `hop_dong_4a.TEP_RA`). Cấu hình qua `ENV_4A`; thiếu Mapping Master ⇒
    `LoiLo` có tên. Đối số dựng từ mảng — ⛔ khoá nào trong đó."""
    import chay_4a as c4
    argv = ["--thu-muc", str(ri_dir), "--ky", a.ky, "--ra", str(ra)]
    for bien, co in ENV_4A:
        v = os.environ.get(bien) or (cau_hinh or {}).get(bien)          # biến môi trường THẮNG (chủ ép tệp); vắng ⇒ dựng từ kho
        if v:
            argv += [co, v]
        elif bien == "FLS_4A_MAPPING_MASTER":
            raise LoiLo(f"CAU_HINH_4A: thiếu `{bien}` (đường dẫn Mapping Master `{{Source: LE}}` — A2-06/A2-10); hoặc chạy đường cũ bằng `--duong-cu`")
    dc = gop_doi_chieu(kq)
    if dc:
        p = ra / "doi_chieu_a1.json"
        rt.ghi_600(p, json.dumps(dc, ensure_ascii=False, sort_keys=True))
        argv += ["--doi-chieu", str(p)]
    if a.that:
        argv += ["--that", "--mo-hinh", a.mo_hinh, "--tran-usd", str(a.tran_usd)]
    return c4.main(argv)


def goi_chay_ri_thang(a: argparse.Namespace, ri_dir: Path, ra: Path, kq: KetQuaLo | None = None, cau_hinh: dict[str, str] | None = None) -> int:
    """Gọi đường CHẠY của lô: mặc định `chay_4a` (WO-449); `--duong-cu` ⇒ CHÍNH `chay_ri_thang.main` (CanhDoc · cách ly · BAO_CAO giữ nguyên)."""
    if not dung_cu(a):
        return goi_chay_4a(a, ri_dir, ra, kq, cau_hinh)
    argv = ["--lo", str(ri_dir), "--ky", a.ky, "--ra", str(ra), "--cho-thieu", HO_CHO_THIEU_CLI]
    if a.kho_truoc:
        argv += ["--kho-truoc", str(Path(a.kho_truoc).expanduser())]
    if a.that:
        argv += ["--that", "--mo-hinh", a.mo_hinh, "--tran-usd", str(a.tran_usd)]
    return crt.main(argv)


# ───────────────────────────── CHẾ ĐỘ KHO ─────────────────────────────
def actor_job() -> str:
    """Tên HÀNH VI (⛔ email): lần chạy Cloud Run hoặc `local`."""
    return "job-lo:" + re.sub(r"[^A-Za-z0-9._-]", "_", os.environ.get("CLOUD_RUN_EXECUTION", "local"))[:60]


def ky_tu_lo(ky: str) -> str:
    """`fls_lo.ky` lưu `YYYYMM` (`lo_repo._ky`); `ri_thang` · `chay_ri_thang` dùng `YYYY-MM` ⇒ đổi ở ĐÂY, MỘT chỗ. Dạng lạ ⇒ `LoiLo`."""
    m = re.fullmatch(r"(\d{4})(0[1-9]|1[0-2])", ky or "")
    if not m:
        raise LoiLo(f"kỳ của lô `{ky}` ⛔ theo khuôn YYYYMM")
    return f"{m.group(1)}-{m.group(2)}"


def xoa_pgpass() -> None:
    """`lo_job.sh` đặt `FLS_XOA_PGPASSFILE=1`: HAI kết nối đã mở ⇒ XOÁ tệp mật khẩu (cả hai vai) TRƯỚC khi chạy chuỗi agent —
    tiến trình con/đọc tệp ⛔ tra được mật khẩu `fls_ghi` (bài học `CHUOI-R1-01`). Mặc định TẮT (chạy tay · bài thử)."""
    if os.environ.get("FLS_XOA_PGPASSFILE") != "1":
        return
    p = os.environ.pop("PGPASSFILE", "")
    if p:
        with contextlib.suppress(OSError):
            os.unlink(p)


def ngoai_le(e: Exception, buoc: str, sk: Callable[..., None]) -> int:
    """⭐ `D0212-R1-03` (KQ-429): lỗi chưa lường (tệp gốc hỏng · `CamGoiThat` · kho đứt · hết bộ nhớ…) từng thoát traceback và ⛔ để lại
    sự kiện `LOI` ⇒ lô kẹt `CHO_CHAY`/`CHO_DE_XUAT`, API trả 409 mãi. Nay: ghi `LOI` với `luat = JOB_NGOAI_LE: <TÊN LỚP> @ <tệp:dòng>` —
    ⛔ lời lỗi (có thể mang giá trị ô/số TK) ⛔ traceback ở đầu ra/kho. Ghi `LOI` hỏng ⇒ nêu CẢ hai (⛔ che lỗi gốc). Exit 1."""
    tb = e.__traceback__
    while tb is not None and tb.tb_next is not None:
        tb = tb.tb_next
    vi_tri = f"{Path(tb.tb_frame.f_code.co_filename).name}:{tb.tb_lineno}" if tb is not None else "?"
    luat = f"JOB_NGOAI_LE: {type(e).__name__} @ {vi_tri}"
    print(f"ĐỎ: {luat} (⛔ in lời lỗi — có thể mang giá trị ô)")
    try:
        sk("LOI", buoc=buoc, luat=luat)
    except Exception as e2:                                   # kho đứt: lô có thể kẹt — nói thẳng
        print(f"ĐỎ: GHI_LOI_THAT_BAI: {type(e2).__name__} — sự kiện LOI ⛔ ghi được, lô có thể kẹt")
    print("KẾT: ĐỎ")
    return KET_THOAT["DO_CHAY"]


def doc_ho_goi_y(repo: Any, cn_doc: Any, lo_id: int, tep_ct: list[dict]) -> dict[str, str | None]:
    """WO-431: gợi ý HỌ của chủ — `lo_repo.ho_goi_y_cua_lo(conn, lo_id) -> {tep_id: họ | None}` (làn C; bản mới nhất theo `sk_id` thắng:
    `TAI_TEP` rồi `DOI_HO`) ⇒ đổi sang `{tên tệp: họ}`. `tep_id` ⛔ thuộc lô ⇒ bỏ qua (⛔ gán nhầm); hai tệp trùng TÊN ⇒ gợi ý của tệp
    SAU (cũ → mới) thắng. `lo_repo` ⛔ có hàm ⇒ `LoiLo LAN_CHUA_GOP` (⛔ lặng lẽ bỏ qua lời chọn của chủ — Đ5)."""
    ham = getattr(repo, "ho_goi_y_cua_lo", None)
    if ham is None:
        raise LoiLo("LAN_CHUA_GOP: thiếu `lo_repo.ho_goi_y_cua_lo` (làn C · WO-431) — gộp `isp/C0212` mới nhất vào nhánh này")
    theo_id = ham(cn_doc, lo_id) or {}
    return {t["ten"]: theo_id[t["tep_id"]] for t in tep_ct if t["tep_id"] in theo_id}


def buoc_de_xuat(a: argparse.Namespace, repo: Any, kq: KetQuaLo, tep: list, sk: Callable[..., None], cn_ghi: Any, actor: str) -> int:
    """⭐ Đo thật #2 (lô 43582, 4 tệp): MỘT tệp hỏng đã làm chết CẢ lượt (`LoLa` ở `luu_ban_anh_xa` ⇒ ngoại lệ ⇒ tệp SAU ⛔ được đề xuất; bản của
    HR họ h1000 bảng lương rộng mang `quy_tac_dau=None`). Nay xử lý THEO TỪNG TỆP:
      ① bản K1 kiểm bằng CHÍNH `lo_repo.kiem_ban` (nhập, ⛔ chép) TRƯỚC khi lưu; ⛔ hợp lệ ⇒ tệp ĐỎ CÓ TÊN (≤ 300 ký tự), ĐI TIẾP tệp sau;
      ② `LoLa` lúc lưu (`ValueError`) cũng bắt THEO TỪNG TỆP; lỗi KHÁC (kho đứt) ⇒ vẫn nổ ⇒ `JOB_NGOAI_LE` (`ngoai_le`);
      ③ sự kiện cuối `DE_XUAT_XONG` nếu ≥ 1 bản lưu được (kèm `tep_do` = danh sách tệp ĐỎ); chỉ `LOI` khi 0 bản nào lưu được MÀ có tệp ĐỎ.
    Tệp ĐỎ gồm cả lỗi đã nêu ở `phan_loai` (`kq.do`: nhận khuôn `DO` · `de_xuat` lệch hợp đồng · …)."""
    do = [x[:300] for x in kq.do]
    luu: list[tuple[str, dict]] = []
    kiem = getattr(repo, "kiem_ban", None)
    for ten, b in kq.de_xuat:
        ban = {**b, "trang_thai": "DE_XUAT"}
        loi = kiem(ban) if kiem is not None else []
        if loi:
            do.append(f"`{ten}`: đề xuất ⛔ hợp lệ — {'; '.join(loi)}"[:300])
            continue
        try:
            repo.luu_ban_anh_xa(cn_ghi, ban, actor=actor)
        except ValueError as e:                                   # `lo_repo.LoLa` (lọt `kiem_ban`): TÊN lớp + lời (đã qua kiểm, ⛔ giá trị ô)
            do.append(f"`{ten}`: đề xuất ⛔ lưu được — {type(e).__name__}: {e}"[:300])
            continue
        luu.append((ten, b))
    for x in do:
        print(f"ĐỎ: {x}")
    if not luu and do:
        sk("LOI", buoc="de_xuat", luat=do[:20])
        print("KẾT: ĐỎ")
        return KET_THOAT["DO_DAU_VAO"]
    # `van_tay_s`: `lo_repo.doc_lo` tìm `ban_de_xuat` của lô THEO vân tay nêu ở sự kiện lô ⇒ ⛔ thiếu thì màn Duyệt ⛔ thấy bản
    sk("DE_XUAT_XONG", so_tep=len(tep), so_khuon_moi=len(luu), tep_khuon_moi=[t for t, _ in luu],
       van_tay_s=[b["van_tay_khuon"] for _, b in luu], so_tep_do=len(do), tep_do=do[:20])
    print(f"KẾT: ĐẠT — {len(luu)}/{len(tep)} tệp là khuôn mới đã lưu bản đề xuất" + (f"; {len(do)} tệp ĐỎ (xem trên)" if do else ""))
    return KET_THOAT["DAT"]


def chay_kho(a: argparse.Namespace) -> int:
    dsn_doc, dsn_ghi = os.environ.get("PG_DSN"), os.environ.get("PG_DSN_GHI")
    if not dsn_doc or not dsn_ghi:
        raise LoiLo("thiếu `PG_DSN` (vai đọc) hoặc `PG_DSN_GHI` (vai ghi) — ⛔ chạy gì trước khi biết ghi được (Đ5)")
    ham, repo = nap_ham(), nap_lo_repo()
    cn_doc, cn_ghi = mo_ket_noi(dsn_doc), mo_ket_noi(dsn_ghi)
    xoa_pgpass()
    actor = actor_job()
    try:
        lo = repo.doc_lo(cn_doc, a.lo_id)
    except LookupError as e:                                  # `lo_repo.KhongCoLo` (bắt theo lớp cha — ⛔ import repo ở tên)
        raise LoiLo(f"lô {a.lo_id} ⛔ tồn tại ({type(e).__name__})") from e
    if not lo:
        raise LoiLo(f"lô {a.lo_id} ⛔ tồn tại")

    def sk(loai: str, **ct: Any) -> None:
        if loai == "LOI":                                     # K4: `LOI` mang `buoc` + `luat` (chuỗi) — `lo_repo` từ chối thiếu
            luat = ct.get("luat")
            ct["luat"] = "; ".join(str(x) for x in luat) if isinstance(luat, (list, tuple)) else str(luat or "")
        repo.them_su_kien(cn_ghi, a.lo_id, loai, ct, actor=actor)

    def them_tep(vai: str, ten: str, nd: bytes) -> None:
        """Chạy lại lô cho ra CÙNG nội dung ⇒ `TepTrung` (cùng lô·vai·sha256) = ĐÃ CÓ, ⛔ lỗi (chỉ-thêm, ⛔ nhân đôi)."""
        try:
            repo.them_tep(cn_ghi, a.lo_id, vai, ten, nd, actor=actor)
        except Exception as e:
            if type(e).__name__ != "TepTrung":
                raise
            print(f"BỎ QUA {vai}/{ten}: nội dung ĐÃ có trong lô (TepTrung) — chỉ-thêm")

    tam: Path | None = None
    # ⭐ `D0212-R2-N1`: lô ĐÃ tồn tại (`doc_lo` ở trên) ⇒ có chỗ ghi `LOI` ⇒ MỌI lần đọc/ghi sau đó (kỳ · `tep_goc_cua_lo` · `ban_da_duyet` ·
    #    thư mục tạm · thân) nằm TRONG `try`. `doc_lo` cố ý ngoài: lô chưa có thì ⛔ có khoá ngoại để ghi sự kiện.
    try:
        ky = a.ky = ky_tu_lo(lo["ky"])   # chế độ kho: kỳ là của LÔ (⛔ `--ky`)
        # `tep_goc_cua_lo` = mọi tệp vai `goc` KÈM nội dung (cũ → mới); `[]` = lô CÓ nhưng chưa tệp (Đ3 — khác ⛔ có lô)
        tep_ct = repo.tep_goc_cua_lo(cn_doc, a.lo_id)
        tep = [(t["ten"], bytes(t["noi_dung"])) for t in tep_ct]
        ho_goi_y = doc_ho_goi_y(repo, cn_doc, a.lo_id, tep_ct)
        if not tep:
            sk("LOI", buoc=a.buoc, luat=["⛔ có tệp gốc nào trong lô (0 tệp)"])
            print(f"ĐỎ: lô {a.lo_id} ⛔ có tệp gốc nào")
            print("KẾT: ĐỎ")
            return KET_THOAT["DO_DAU_VAO"]
        ban = {vt: b for vt, b in (repo.ban_da_duyet(cn_doc) or {}).items()}
        tam = Path(tempfile.mkdtemp(prefix=".lo_job_"))
        os.chmod(tam, 0o700)
        ra = tam / "ra"
        ra_ngoai = rt.thu_muc_ngoai_repo(ra)
        ncc, nk = dung_ncc_de_xuat(a, ra_ngoai)
        try:
            kq = phan_loai(tep, ky, ban, ham, ncc, chuan_hoa_ca=(a.buoc == "chay"), goi_de_xuat=(a.buoc == "de_xuat"),
                           ho_goi_y=ho_goi_y)
        finally:
            ghi_nk_de_xuat(ncc, nk, ky, ra_ngoai)
        in_ket_qua(kq)
        if a.buoc == "de_xuat":
            return buoc_de_xuat(a, repo, kq, tep, sk, cn_ghi, actor)
        if kq.do:
            sk("LOI", buoc=a.buoc, luat=kq.do[:20])
            print("KẾT: ĐỎ")
            return KET_THOAT["DO_DAU_VAO"]
        # ── buoc = chay ──
        sk("CHAY", so_tep=len(tep))
        if kq.khuon_moi:
            sk("LOI", buoc="chay", luat=["R-ANHXA-02"], tep=list(kq.khuon_moi))
            print(f"CHỜ DUYỆT: {len(kq.khuon_moi)} tệp khuôn mới ⛔ chạy (R-ANHXA-02)")
            print("KẾT: CHỜ DUYỆT")
            return KET_THOAT["CHO_DUYET"]
        ri_dir = ra_ngoai / THU_MUC_RI
        ghi_ri(ri_dir, kq.ri)
        cau_hinh = None
        if not dung_cu(a) and not os.environ.get("FLS_4A_MAPPING_MASTER"):
            cau_hinh = nap_cau_hinh_4a(cn_doc, tam)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ma = goi_chay_ri_thang(a, ri_dir, ra_ngoai, kq, cau_hinh)
        nhat = buf.getvalue()
        sys.stdout.write(nhat)
        if ma != 0:
            do = [x[:300] for x in nhat.splitlines() if x.startswith("ĐỎ")][:10] or [f"chay_ri_thang exit {ma}"]
            sk("LOI", buoc="chay", luat=do)
            return ma
        for t in sorted(ri_dir.glob("*")):
            them_tep("ri", t.name, t.read_bytes())
        dau_ra = [p for p in sorted(ra_ngoai.glob("*")) if p.is_file() and not p.name.startswith("DE_XUAT_")]
        for p in dau_ra:
            them_tep("ra", p.name, p.read_bytes())
        sk("XONG", so_tep_ri=len(kq.ri), tep_ra=[p.name for p in dau_ra])
        return KET_THOAT["DAT"]
    except LoiLo as e:                                        # `D0212-R2-N2`: lỗi CÓ TÊN (an toàn để hiện) giữ NGUYÊN mã/câu chỉ đường
        luat = str(e)[:300]
        print(f"ĐỎ: {luat}")
        try:
            sk("LOI", buoc=a.buoc, luat=luat)
        except Exception as e2:
            print(f"ĐỎ: GHI_LOI_THAT_BAI: {type(e2).__name__} — sự kiện LOI ⛔ ghi được, lô có thể kẹt")
        print("KẾT: ĐỎ")
        return KET_THOAT["DO_DAU_VAO"]
    except Exception as e:                                    # `D0212-R1-03`: ngoại lệ BẤT NGỜ ⇒ ghi `LOI` TRƯỚC khi thoát ≠ 0 (lô ⛔ kẹt)
        return ngoai_le(e, a.buoc, sk)
    finally:
        if tam is not None:
            shutil.rmtree(tam, ignore_errors=True)
        for c in (cn_doc, cn_ghi):
            with contextlib.suppress(Exception):
                c.close()


# ───────────────────────────── CLI ─────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="chay_lo_goc.py")
    ap.add_argument("--thu-muc", help="chế độ THƯ MỤC: thư mục tệp gốc/RI (⛔ kho)")
    ap.add_argument("--ky", help="kỳ YYYY-MM (chế độ thư mục); chế độ kho lấy kỳ của lô")
    ap.add_argument("--ra", help="thư mục ra NGOÀI repo (chế độ thư mục; tạo 700)")
    ap.add_argument("--anh-xa", nargs="+", help="bản ánh xạ ĐÃ DUYỆT (JSON K1) — một hay nhiều tệp")
    ap.add_argument("--kho-truoc", help="thư mục lô TRƯỚC (đệ quy) — nguồn MƯỢN (CHỈ đường cũ `--duong-cu`)")
    ap.add_argument("--duong-cu", action="store_true", help="⭐ WO-449: chạy đường CŨ `chay_ri_thang` (engine tháng) thay vì `chay_4a` (mặc định). Hoặc `FLS_DUONG_CU=1`")
    ap.add_argument("--lo-id", type=int, help="chế độ KHO: mã lô trong `fls_lo`")
    ap.add_argument("--buoc", choices=k.BUOC_JOB, help="chế độ KHO: `de_xuat` | `chay`")
    ap.add_argument("--that", action="store_true", help="API THẬT qua OpenRouter; cần `--mo-hinh` (khoá ở OPENROUTER_API_KEY)")
    ap.add_argument("--mo-hinh", choices=sorted(crt.SLUG_MO_HINH), help="mô hình của lượt THẬT: sonnet | opus")
    ap.add_argument("--tran-usd", type=float, default=crt.TRAN_USD_LO, help=f"trần USD mỗi bước (mặc định {crt.TRAN_USD_LO})")
    a = ap.parse_args(argv)
    kho = a.lo_id is not None or a.buoc is not None
    if kho == bool(a.thu_muc):
        print("ĐỎ: chọn ĐÚNG MỘT chế độ — `--thu-muc <dir> --ky … --ra …` HOẶC `--lo-id N --buoc de_xuat|chay`")
        return KET_THOAT["DO_DAU_VAO"]
    if a.that and not a.mo_hinh:
        print("⛔ `--that` đòi `--mo-hinh sonnet|opus` (vòng test chỉ 2 mô hình)")
        return KET_THOAT["DO_DAU_VAO"]
    try:
        if kho:
            if a.lo_id is None or not a.buoc:
                print("ĐỎ: chế độ kho đòi CẢ `--lo-id` lẫn `--buoc`")
                return KET_THOAT["DO_DAU_VAO"]
            return chay_kho(a)
        if not a.ky or not a.ra:
            print("ĐỎ: chế độ thư mục đòi `--ky` và `--ra`")
            return KET_THOAT["DO_DAU_VAO"]
        rt.kiem_thang(a.ky)
        return chay_thu_muc(a)
    except (LoiLo, rt.LoiRi) as e:
        print(f"⛔ {e}")
        return KET_THOAT["DO_DAU_VAO"]


if __name__ == "__main__":
    raise SystemExit(main())
