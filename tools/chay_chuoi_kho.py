"""CHẠY CHUỖI báo cáo (HD2 11 gói + cổng HD1) rồi GHI kết quả vào KHO — một lần = một dòng `fls_chuoi_lan` *(WO-387)*.

    PG_DSN=<vai fls_doc> PG_DSN_GHI=<vai fls_ghi> FLS_NGON_MA=<sha> \\
      python tools/chay_chuoi_kho.py --nguoi-chay <tên> --noi-chay cloud_run_job [--ma-lan <mã>]

⭐ Vì sao (lời chủ 30/11 *"thao tác nạp dữ liệu và cho chạy ra báo cáo như nào?"*): chạy chuỗi trên VM ghi
   `hd2_cong.json` TRONG container VM ⇒ web Cloud Run ⛔ thấy. Tệp này là thân của Cloud Run Job `fls-staging-chuoi`
   (`tools/staging/app/chuoi_job.sh` gọi nó): đọc kho bằng vai CHỈ-ĐỌC, GHI kết quả bằng vai ghi CHỈ vào hai bảng
   chỉ-thêm, rồi ĐỌC LẠI lần vừa ghi bằng CHÍNH hàm cửa dùng (`ket_qua_chuoi.doc_lan_moi_nhat`, vai đọc).

── Hai vai kết nối (⛔ trộn) ─────────────────────────────────────────────────────────────────────────────────
  · `PG_DSN`      (vai `fls_doc`) — gói đọc config/tỷ giá (`do_hd2.chay_goi(fx="kho")`, kết nối `noi_chi_doc`) + đọc lại.
  · `PG_DSN_GHI`  (vai `fls_ghi`) — CHỈ `ket_qua_chuoi.ghi_lan` + `dua_dr3` (INSERT hai bảng kết quả + IX.TMP).
  ⛔ `PG_DSN_GHI` vắng ⇒ exit 2 TRƯỚC khi chạy gói nào (⛔ 45 giây CPU rồi mới biết ⛔ ghi được).

── ⭐ `CHUOI-R1-01` (KQ-389): tiến trình con của gói CHỈ được vai ĐỌC — ⛔ MỌI đường tới mật khẩu `fls_ghi` ──────────
  R1 đo: `PGPASSFILE` (MỘT tệp chứa CẢ HAI mật khẩu) lọt vào 13/13 tiến trình con ⇒ libpq tự tra `fls_ghi` ⇒ con nối được
  và INSERT `fls_itl` (INV-I08). Bài cũ chỉ canh biến `PG_DSN_GHI` ⇒ xanh trên khai SAI. Nay HAI lớp:
  ⓐ `chuoi_job.sh` tách tệp: `PGPASSFILE` = tệp CHỈ dòng `fls_doc`; mật khẩu ghi nằm ở tệp riêng `FLS_PGPASSFILE_GHI`.
  ⓑ ở ĐÂY: cha ĐỌC mật khẩu ghi vào bộ nhớ rồi XOÁ tệp (con ⛔ lục được trong thư mục tạm) — chỉ cha nối ghi, bằng
     `password=` (⛔ biến môi trường, ⛔ DSN); môi trường con = môi trường cha TRỪ họ biến mật khẩu/dịch vụ của libpq
     (`BIEN_CHAN_CON`), `PGPASSFILE` của con = bản LỌC chỉ dòng của vai đọc (⛔ dòng `*`) — kể cả khi người gọi vẫn truyền
     tệp hai vai. Bài: `test_12_chay_chuoi` — nối THẬT bằng `fls_ghi` từ mọi con (`…THAT_BAI__CHUOI_R1_01`).
  ⚠ Còn lại (⛔ che được ở cùng uid): con cố tình đọc bộ nhớ cha / gọi Secret Manager — cần ảnh/danh tính riêng (J1, AC23).

── Mỗi gói một TIẾN TRÌNH con (y `chay_chuoi.sh`) ─────────────────────────────────────────────────────────
  ⓐ đỉnh ~800 MB là của MỘT gói — chạy chung một tiến trình thì bộ nhớ cộng dồn; ⓑ gọi `main` qua `import tools.do_hd2`
  (⛔ `-m`/script — `STG-R2-05`: hai bản module ⇒ 5/11 gói đọc ẢNH tỷ giá thay vì kho). Gói NỔ (exit ≠ 0, ⛔ khối) ⇒
  khối `dat=false` CÓ TÊN `GOI_NO …` — ⛔ bỏ gói khỏi lần (Đ3: thiếu gói = lần ⛔ đủ, phải ĐỎ).

── Đầu ra cho người/máy đọc (Cloud Logging — 12 đọc) ───────────────────────────────────────────────────────
  `CHUOI_GOI <gói> dat=<true|false|null> fx_chan=<tháng|-> giay=<s> ly_do=<…>`  — mỗi gói (+ `HD1`)
  `CHUOI_KQ ma_lan=… goi_hd2=<n>/11 hd2_dat=<n> hd1=<co|khong> dong_lan=<n> dong_cong=<n> doc_lai=<mã> fx_chan=<…>
   thang_fx=<n> chua_ky=<n> chua_ky_ds=<tháng,…>` (một dòng)
  ⛔ mật khẩu/DSN nào được in.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
if str(GOC) not in sys.path:
    sys.path.insert(0, str(GOC))

from tools.do_hd2 import GOI_BIET  # noqa: E402

#: Thân tiến trình con của MỘT gói HD2: đường SẢN PHẨM `chay_goi(fx="kho")`, khối ra tệp (⛔ stdout — gói in báo).
_CON_HD2 = ("import json, sys; from tools.do_hd2 import chay_goi; "
            "k, d, tq, fx = chay_goi(sys.argv[1]); "
            "open(sys.argv[2], 'w', encoding='utf-8').write(json.dumps(k, ensure_ascii=False))")
#: Thân tiến trình con của cổng HD1 (`do_voi_so_luong.do()` — ảnh đóng băng trong repo/ảnh, ⛔ kho).
_CON_HD1 = ("import json, sys; from tools.do_voi_so_luong import do; "
            "open(sys.argv[1], 'w', encoding='utf-8').write(json.dumps(do(), ensure_ascii=False))")
#: Thân tiến trình con của AC-6 (DR3): dựng bản Daily Report 3 mỗi kỳ có dữ liệu ⇒ tệp `{kỳ: nội dung}`.
_CON_DR3 = "import sys; from tools.chay_chuoi_kho import dung_dr3_ra_tep; dung_dr3_ra_tep(sys.argv[1])"
#: FS của bản đưa vào IX.TMP = `5. Daily Report 3` (`609`, `FS1_FS2_gop`) — y bản bài I2 đưa (`test_hd2_xuyen_suot` ⑤).
FS_DR3 = "FS1_FS2_gop"
THOI_HAN_GOI = int(os.environ.get("FLS_CHUOI_THOI_HAN_GOI", "900"))


#: ⭐ `CHUOI-R1-01` — tiền tố tên biến môi trường mà con ⛔ được thừa hưởng: MỌI đường libpq tìm mật khẩu/định danh
#: (`PGPASSWORD` · `PGPASSFILE` · `PGSERVICE(FILE)` · `PGSYSCONFDIR` · chứng chỉ/khoá SSL · Kerberos/GSS) + hai biến của FLS.
#: `PGPASSFILE` bị THAY bằng bản lọc (xem `env_con`).
BIEN_CHAN_CON = ("PGPASS", "PGSERVICE", "PGSYSCONFDIR", "PGSSLCERT", "PGSSLKEY", "PGSSLPASSWORD", "PGKRB", "PGGSS",
                 "PG_DSN_GHI", "FLS_PGPASSFILE_GHI")


def _mot_dong(s: str) -> str:
    return " ".join(str(s).split())[:240]


def _tach_pgpass(dong: str) -> list[str] | None:
    """5 trường `host:port:db:user:mật khẩu` của một dòng tệp mật khẩu libpq (`\\:` · `\\\\` là ký tự thoát, ⛔ phân cách);
    dòng rỗng / chú thích `#` / thiếu trường ⇒ `None`."""
    d = dong.rstrip("\r\n")
    if not d.strip() or d.lstrip()[:1] == "#":        # chú thích của tệp mật khẩu libpq (⛔ luật ô lỗi của canon — `test_o_loi`)
        return None
    truong, cur, i = [], [], 0
    while i < len(d):
        c = d[i]
        if c == "\\" and i + 1 < len(d):
            cur.append(d[i + 1])
            i += 2
            continue
        if c == ":" and len(truong) < 4:
            truong.append("".join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    truong.append("".join(cur))
    return truong if len(truong) == 5 else None


def _vai_cua_dsn(dsn: str) -> str | None:
    from psycopg.conninfo import conninfo_to_dict
    return (conninfo_to_dict(dsn) or {}).get("user") or None


def nap_mat_khau_ghi(dsn_ghi: str, bien: str = "FLS_PGPASSFILE_GHI") -> tuple[str | None, str]:
    """`(mật khẩu | None, lỗi)` — mật khẩu của vai trong `dsn_ghi`, đọc từ tệp `$bien` rồi **XOÁ tệp** (⛔ để con lục được);
    `$bien` vắng ⇒ `(None, "")` (DSN tự mang mật khẩu — bài thử). Tệp có mà ⛔ đọc được / ⛔ dòng của vai ⇒ `lỗi` (exit 2)."""
    dg = os.environ.pop(bien, "")
    if not dg:
        return None, ""
    tep = Path(dg)
    try:
        vai = _vai_cua_dsn(dsn_ghi)
        mk = next((f[4] for f in (_tach_pgpass(d) for d in tep.read_text(encoding="utf-8").splitlines())
                   if f and vai and f[3] == vai), None)
    except OSError as e:
        return None, f"⛔ {bien} ⛔ đọc được: {type(e).__name__}"
    finally:
        try:
            tep.unlink()
        except OSError:
            pass
    return (mk, "") if mk else (None, f"⛔ {bien} ⛔ có dòng của vai ghi")


def env_con(goc_env: dict, dsn_doc: str, tam: Path) -> dict:
    """Môi trường của MỌI tiến trình con: bỏ họ biến mật khẩu/dịch vụ (`BIEN_CHAN_CON`); `PGPASSFILE` = bản lọc CHỈ dòng
    của vai đọc (⛔ dòng `*`; ⛔ đọc được nguồn ⇒ tệp rỗng — đóng thay vì mở). `PG_DSN` = DSN vai đọc."""
    env = {k: v for k, v in goc_env.items() if not k.startswith(BIEN_CHAN_CON)}
    try:
        nguon = Path(goc_env.get("PGPASSFILE") or (Path.home() / ".pgpass"))
        dong = nguon.read_text(encoding="utf-8").splitlines() if nguon.is_file() else []
    except (OSError, RuntimeError):
        dong = []
    vai = _vai_cua_dsn(dsn_doc)
    giu = [d for d in dong if (f := _tach_pgpass(d)) and vai and f[3] == vai]
    ra = tam / "pgpass_con"
    fd = os.open(ra, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)      # libpq BỎ tệp mật khẩu có quyền nhóm/khác
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("".join(d + "\n" for d in giu))
    env.update(PGPASSFILE=str(ra), PG_DSN=dsn_doc, PYTHONUTF8="1")
    return env


def noi_ghi(dsn_ghi: str, mk_ghi: str | None, **k):
    """Kết nối vai GHI — mật khẩu (nếu có) đi `password=` của libpq, ⛔ biến môi trường, ⛔ tệp con thấy được."""
    import psycopg
    return psycopg.connect(dsn_ghi, password=mk_ghi, **k) if mk_ghi else psycopg.connect(dsn_ghi, **k)


def _chay_con(than: str, args: list[str], ra: Path, env: dict) -> tuple[int, str, float]:
    t0 = time.monotonic()
    try:
        p = subprocess.run([sys.executable, "-c", than, *args, str(ra)], cwd=GOC, env=env, capture_output=True,
                           text=True, timeout=THOI_HAN_GOI)
        rc, duoi = p.returncode, (p.stderr.strip().splitlines() or p.stdout.strip().splitlines() or [""])[-1]
    except subprocess.TimeoutExpired:
        rc, duoi = 124, f"quá {THOI_HAN_GOI} giây"
    return rc, duoi, time.monotonic() - t0


def chay_goi_hd2(goi: str, env: dict, tam: Path) -> tuple[dict, float]:
    ra = tam / f"{goi}.json"
    rc, duoi, giay = _chay_con(_CON_HD2, [goi], ra, env)
    if rc == 0 and ra.is_file():
        return json.loads(ra.read_text(encoding="utf-8")), giay
    return ({"bang": f"HD2.{goi}", "goi": goi, "dat": False,
             "ly_do": [f"GOI_NO {goi}: tiến trình con exit {rc} — {_mot_dong(duoi)}"]}, giay)


def chay_hd1(env: dict, tam: Path) -> tuple[dict | None, str, float]:
    ra = tam / "HD1.json"
    rc, duoi, giay = _chay_con(_CON_HD1, [], ra, env)
    if rc == 0 and ra.is_file():
        return json.loads(ra.read_text(encoding="utf-8")), "", giay
    return None, f"HD1_NO: tiến trình con exit {rc} — {_mot_dong(duoi)}", giay


# ══ AC-6 (orchestrator 30/11, bằng chứng chủ: F08 "IX.TMP · kỳ 202609 chưa có bản báo cáo nào") ═══════════════════
# ⭐ ⛔ logic MỚI: CHÍNH engine C5c — `do_hd2_c5c.nguon_engine` (lưới thượng nguồn y `chay_wp_c5c`, tỷ giá TỪ KHO qua
#   `ty_gia_kho`) + `fls.bao_cao.bao_cao.rp_pl(kỳ, FS1_FS2_gop, lưới)` — rồi `cau_hinh_repo.dua_ban_ky` (C13) y bài I2.
# ⭐ "Kỳ có dữ liệu" = kỳ mà phần NGÀY của DR3 có ≥ 1 ô. Đo 30/11 trên kho TEST đã ký: phần luỹ kế `FS2` có 15.257 ô ở
#   MỌI kỳ 2024–2026 (trục luỹ kế phủ cả năm) ⇒ lấy "có ô" làm luật thì 202401 hay 202612 cũng "có dữ liệu" — một bản
#   báo cáo NGÀY không có ngày nào. Phần ngày (lưới `pla3_daily`, ảnh đóng băng) phủ **202410…202602 = 17 kỳ** ⇒ 17 bản.
#   ⇒ 202609 ⛔ có bản: đầu vào engine là ẢNH đóng băng, ⛔ kho sống của 05 (`CHUOI-D-08`).
def dung_dr3() -> tuple[dict[int, dict], list[int]]:
    """`({kỳ: nội dung DR3}, kỳ đã xét)` — chạy trong tiến trình con (PG_DSN = vai đọc). Nền ⛔ đọc được ⇒ nổ (cha bắt)."""
    from fls.db.kho import dsn_that, noi_chi_doc
    from tools import do_hd2 as h
    from tools import do_hd2_c3d as c3d, do_hd2_c5a as c5a, do_hd2_c5b as c5b, do_hd2_c5c as c5c
    dsn = dsn_that()
    c = noi_chi_doc(dsn)
    try:
        with h.ty_gia_kho(c):
            lich, l1 = c3d._lich_tu_kho(dsn)
            alr, l2 = c5a._alr_tu_kho(dsn, None)
            dn, l3 = c5b._pl_tu_kho(dsn, None)
            if lich is None or alr is None or dn is None:
                raise RuntimeError("nền C5c ⛔ đọc được: " + " · ".join(x for x in (l1, l2, l3) if x))
            ne = c5c.nguon_engine(lich, alr, dn)
    finally:
        c.close()
    return ky_co_du_lieu(ne.luoi)


def ky_co_du_lieu(luoi) -> tuple[dict[int, dict], list[int]]:
    """Hàm THUẦN: kỳ ứng viên = tháng có ô trong lưới `pla3_daily`; GIỮ kỳ mà bản `rp_pl` có ≥ 1 ô ở phần NGÀY (lưới có
    ô nhưng khối ⛔ thuộc khuôn — vd khối lạ — ⇒ phần ngày 0 ô ⇒ ⛔ bản). ⇒ `({kỳ: bản}, kỳ ứng viên)`."""
    from fls.bao_cao import bao_cao as bc
    goc = dt.date(1899, 12, 30)                    # serial ngày của lưới (`bao_cao._serial`)
    ky = sorted({int((goc + dt.timedelta(days=int(k[2]))).strftime("%Y%m")) for k in luoi.get("pla3_daily") or {}})
    ra = {}
    for k in ky:
        b = bc.rp_pl(k, FS_DR3, luoi)
        if any(p.get("so_o", 0) > 0 for p in b["phan"] if p["truc"] == "ngay"):
            ra[k] = b
    return ra, ky


def dung_dr3_ra_tep(ra: str) -> None:
    bao, xet = dung_dr3()
    Path(ra).write_text(json.dumps({"bao": {str(k): v for k, v in bao.items()}, "xet": xet}, ensure_ascii=False),
                        encoding="utf-8")


def dua_dr3(khoi: dict, ma: str, env: dict, tam: Path, dsn_ghi: str, mk_ghi: str | None = None) -> dict:
    """Đưa bản DR3 mỗi kỳ có dữ liệu vào IX.TMP ⇒ `{ky, moi, khong_doi, ly_do}`. CHỈ khi gói WP-C5c ĐẠT (⛔ đưa số của
    một engine mà cổng chính nó đang ĐỎ). `actor` = `engine-chuoi:<mã lần>`; trùng checksum bản mới nhất ⇒ `khong_doi`."""
    from fls.repo import cau_hinh_repo as chc
    if (khoi.get("WP-C5c") or {}).get("dat") is not True:
        return {"ky": 0, "moi": 0, "khong_doi": 0, "ly_do": "WP-C5c ⛔ đạt (hay ⛔ chạy) ⇒ ⛔ đưa bản"}
    ra = tam / "DR3.json"
    rc, duoi, giay = _chay_con(_CON_DR3, [], ra, env)
    if rc != 0 or not ra.is_file():
        return {"ky": 0, "moi": 0, "khong_doi": 0, "ly_do": f"DR3_NO: exit {rc} — {_mot_dong(duoi)}"}
    d = json.loads(ra.read_text(encoding="utf-8"))
    moi = kd = 0
    with noi_ghi(dsn_ghi, mk_ghi, autocommit=True) as cg:
        for k in sorted(d["bao"], key=int):
            b = chc.dua_ban_ky(cg, int(k), d["bao"][k], actor=f"engine-chuoi:{ma}")
            moi += not b.khong_doi
            kd += b.khong_doi
            print(f"CHUOI_DR3 ky={k} phien_ban={b.phien_ban} {'khong_doi' if b.khong_doi else 'moi'} "
                  f"trang_thai={b.trang_thai}", flush=True)
    return {"ky": len(d["bao"]), "moi": moi, "khong_doi": kd, "giay": giay,
            "ly_do": "" if d["bao"] else f"0 kỳ có ô phần ngày trong {len(d['xet'])} kỳ xét"}


def dem_thang_ky(conn) -> tuple[int, list[int]]:
    """`(số tháng IX.FX trong kho ⛔ kể tháng LẠC, tháng CHƯA ký)` — AC-3: người ký biết PHẢI ký tháng nào (đếm từ KHO, ⛔ từ ảnh).
    ⛔ đọc được IX.FX (kho chưa nạp config) ⇒ `(0, [])` — Đ3: mẫu số 0 in ra, ⛔ coi là "đã ký hết"."""
    from fls.repo import cau_hinh_repo as chc
    try:
        b = chc.doc_fx(conn)
        # ⛔ tháng LẠC (trước tháng đầu dải, vd 202306): màn F08 ⛔ có nút ký, `ky_ty_gia.py` bỏ qua ⇒ ⛔ đếm là "phải ký"
        thang = sorted(d.yyyymm for d in b.ky if d.yyyymm not in set(b.lac))
        da = set(chc.doc_ky_fx(conn))
    except Exception:  # noqa: BLE001 — ChuaKhai / BanHong: mẫu số 0, CHUOI_KQ nói thẳng
        return 0, []
    return len(thang), [t for t in thang if t not in da]


def _ngon_ma(a) -> str:
    if a.ngon_ma:
        return a.ngon_ma
    if os.environ.get("FLS_NGON_MA"):
        return os.environ["FLS_NGON_MA"]
    try:
        return subprocess.run(["git", "-C", str(GOC), "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, timeout=10, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="chay_chuoi_kho.py", description="Chạy chuỗi HD2 + HD1, ghi kết quả vào kho.")
    p.add_argument("--nguoi-chay", required=True, help="tên người bấm chạy (HÀNH VI có tên; ⛔ mặc định)")
    p.add_argument("--noi-chay", required=True, choices=("cloud_run_job", "vm", "thu"))
    p.add_argument("--ma-lan", default=os.environ.get("CLOUD_RUN_EXECUTION", ""),
                   help="mã lần (mặc định: $CLOUD_RUN_EXECUTION của Cloud Run Job; ⛔ có ⇒ tự sinh theo giờ UTC)")
    p.add_argument("--ngon-ma", default="", help="git HEAD ngắn của mã chạy (mặc định $FLS_NGON_MA, rồi git)")
    p.add_argument("--goi", nargs="*", default=list(GOI_BIET), choices=GOI_BIET,
                   help="⚠ CHỈ để bài thử rút ngắn — job ⛔ truyền (mặc định = 11 gói GOI_BIET)")
    a = p.parse_args(argv)

    from fls.db.kho import noi_chi_doc
    from fls.repo import ket_qua_chuoi as kqc

    dsn_doc, dsn_ghi = os.environ.get("PG_DSN", ""), os.environ.get("PG_DSN_GHI", "")
    if not dsn_doc or not dsn_ghi:
        print("⛔ thiếu PG_DSN (vai đọc) hoặc PG_DSN_GHI (vai ghi bảng kết quả) — ⛔ chạy gói nào", file=sys.stderr)
        return 2
    mk_ghi, loi_mk = nap_mat_khau_ghi(dsn_ghi)            # CHUOI-R1-01: đọc vào bộ nhớ cha rồi XOÁ tệp — TRƯỚC mọi tiến trình con
    if loi_mk:
        print(loi_mk + " — ⛔ chạy gói nào", file=sys.stderr)
        return 2
    ngon = _ngon_ma(a)
    if not ngon:
        print("⛔ ⛔ biết ngọn mã (--ngon-ma / FLS_NGON_MA / git) — số ⛔ có nguồn gốc ⇒ ⛔ chạy", file=sys.stderr)
        return 2
    bat_dau = dt.datetime.now(dt.timezone.utc)
    ma = a.ma_lan or ("lan-" + bat_dau.strftime("%Y%m%dT%H%M%SZ"))
    khoi: dict[str, dict] = {}
    with tempfile.TemporaryDirectory(prefix="chuoi_") as t:
        tam = Path(t)
        # Tiến trình con: CHỈ vai đọc — một gói ⛔ có đường nào tới mật khẩu ghi (biến · tệp mật khẩu · tệp dịch vụ).
        env = env_con(os.environ, dsn_doc, tam)
        for g in a.goi:
            b, giay = chay_goi_hd2(g, env, tam)
            khoi[g] = b
            ly = next((x for x in (b.get("ly_do") or []) if isinstance(x, str)), "")
            print(f"CHUOI_GOI {g} dat={json.dumps(b.get('dat'))} fx_chan={b.get('fx_chan') or '-'} "
                  f"giay={giay:.1f} ly_do={_mot_dong(ly) or '-'}", flush=True)
        hd1, loi1, giay = chay_hd1(env, tam)
        if hd1 is not None:
            khoi[kqc.GOI_HD1] = hd1
        print(f"CHUOI_GOI HD1 co={'co' if hd1 is not None else 'khong'} giay={giay:.1f} ly_do={loi1 or '-'}",
              flush=True)
        xong = dt.datetime.now(dt.timezone.utc)
        with noi_ghi(dsn_ghi, mk_ghi) as cg:
            lan_id = kqc.ghi_lan(cg, ma_lan_chay=ma, bat_dau=bat_dau, xong=xong, ngon_ma=ngon,
                                 nguoi_chay=a.nguoi_chay, noi_chay=a.noi_chay, khoi=khoi)
            cg.commit()
        try:                                              # AC-6 — SAU khi lần đã ghi (lỗi đưa bản ⛔ xoá lần)
            dr3 = dua_dr3(khoi, ma, env, tam, dsn_ghi, mk_ghi)
        except Exception as e:  # noqa: BLE001 — Đ5: ⛔ đo được ⇒ CÓ TÊN trong CHUOI_KQ, ⛔ nổ mất dòng KQ
            dr3 = {"ky": 0, "moi": 0, "khong_doi": 0, "ly_do": f"DR3_LOI: {type(e).__name__}: {_mot_dong(e)}"}
    c = noi_chi_doc(dsn_doc)                              # ĐỌC LẠI bằng vai đọc + CHÍNH hàm cửa dùng
    try:
        with c.cursor() as cur:
            cur.execute("SELECT (SELECT count(*) FROM fls_chuoi_lan WHERE lan_id = %s),"
                        " (SELECT count(*) FROM fls_chuoi_cong WHERE lan_id = %s)", (lan_id, lan_id))
            n_lan, n_cong = cur.fetchone()
        moi = kqc.doc_lan_moi_nhat(c)
        n_fx, chua_ky = dem_thang_ky(c)
    finally:
        c.close()
    hd2 = [g for g in khoi if g != kqc.GOI_HD1]
    fx = sorted({str(khoi[g]["fx_chan"]) for g in hd2 if khoi[g].get("fx_chan")})
    print(f"CHUOI_KQ ma_lan={ma} goi_hd2={len(hd2)}/{len(GOI_BIET)} hd2_dat={sum(khoi[g].get('dat') is True for g in hd2)} "
          f"hd1={'co' if kqc.GOI_HD1 in khoi else 'khong'} dong_lan={n_lan} dong_cong={n_cong} "
          f"doc_lai={moi.ma_lan_chay if moi else '-'} ngon_ma={ngon} fx_chan={','.join(fx) or '-'} "
          f"thang_fx={n_fx} chua_ky={len(chua_ky)} chua_ky_ds={','.join(map(str, chua_ky)) or '-'} "
          f"dr3_ky={dr3['ky']} dr3_moi={dr3['moi']} dr3_khong_doi={dr3['khong_doi']} "
          f"dr3_ly_do={(dr3['ly_do'] or '-').replace(' ', '_')}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
