# -*- coding: utf-8 -*-
"""Agent 3 — ghép MỒ CÔI bằng RULES: `de_xuat(kq_a2, luat, khoa_bam, ncc=None)` *(`WO-449` làn 4A3 · A3-03 · A3-04 · A3-08 · A3-09 ·
rules v2 §5)*.

⭐ Vào: `KQ_A2` (dòng L1 có khối `Need to manual input` + hàng chờ) và danh sách rule của kho (`fls.repo.luat_repo.doc_luat` — tầng này
   ⛔ biết kho, `tools/chay_4a.py` đọc rồi TRUYỀN VÀO). Ra (`hop_dong_4a.KQ_A3`): `de_xuat` (hàng `COT_DE_XUAT`) · `hang_cho`
   (hàng `COT_HANG_CHO`) · `dem` (số đếm — ⛔ giá trị).

⭐ Thứ tự mỗi ô (A3-04) — dừng ở bước đầu có KẾT QUẢ:
   ① mã PM trong Diễn giải (R3.1) — MỘT kết quả cho CẢ DÒNG: đề xuất ghép (người xác nhận) · hàng chờ `MA_PM_XUNG_DOT` · `MA_PM_KHONG_CO`.
   ② rule `DA_DUYET` khớp ⇒ GHI Final (`ghi_final = "1"`); ≥ 2 rule KHÁC nhãn ⇒ hàng chờ `RULE_MAU_THUAN`.
   ③ rule `DE_XUAT` khớp ⇒ GỢI Ý + số đo · ④ R3.4 tiền + ngày (tiền RA) ⇒ GỢI Ý — hai bước này THU gợi ý, ⛔ kết thúc ô.
   ⑤ mô hình (đọc Diễn giải NGUYÊN VĂN + đặc trưng + gợi ý ③④ + danh sách nhãn hợp lệ; ⛔ tiền ⛔ số TK) trả nhãn ∈ danh sách +
      lý do + độ tin; ⛔ hợp lệ ⇒ BỎ + ĐẾM. Mô hình ⛔ trả được ⇒ lấy gợi ý ③ rồi ④ (ghi_final `0`).
   ⑥ còn lại: hàng chờ người `CHO_NGUOI`, Final TRỐNG — ⛔ tự điền mặc định (A4-05: mặc định cũ = ĐỎ).
   GIẢ ĐỊNH 4A3 (BG-456): "dừng ở bước đầu có kết quả" đọc là ①② KẾT THÚC ô; ③④ là gợi ý chuyển cho ⑤ (đúng chữ A3-04: ⑤ nhận
   "gợi ý ③④"). `ghi_final = "1"` CHỈ ở bước ② — mọi nguồn khác là gợi ý chờ người Nhận/Sửa/Bỏ (A3-05).

⭐ Đặc trưng (A3-03): `hop_dong_4a.DAC_TRUNG`. `tk` · `source_loai` · token NGOÀI hạt giống ⇒ BĂM `h:<10 hex>` bằng khoá từ `FLS_KHOA_BAM_HEX`
   (D4), CÙNG phép băm `WO-443` §2 (bài chéo `bam("FLS-KIEM-BAM")`). Khớp rule dùng CẢ dạng rõ lẫn dạng băm của token TRONG BỘ NHỚ
   (ba công cụ khai thác ghi token hạt giống lúc rõ lúc băm) — dạng RÕ ⛔ bao giờ ra đầu ra / log (`dac_trung` chỉ trả dạng in được).
⭐ Ba công cụ KT đặt tên đặc trưng khác nhau (`token`/`tok`/`tu` · `dang_so`/`dang` · `ngay`/`ngay_trong_thang`, giá trị HOA/thường):
   chuẩn hoá Ở ĐÂY lúc khớp (GIẢ ĐỊNH Q4), ⛔ sửa json KT. Bigram của KT3 cắt chuỗi ở token bị bỏ; của KT1/KT2 thì ⛔ — chọn theo `nguon`.

⛔ `fls.agent.*` ⛔ import `fls.db` · `fls.repo` · `fls.api` · `fls.web` (bài `tests/agent/test_skill_tang.py`).
⛔ Tiền là `Decimal` (C-01) và ⛔ đi qua mô hình (QĐ-ITL-154): lời gọi chỉ mang đặc trưng · Diễn giải · nhãn.
"""
from __future__ import annotations

import datetime
import hashlib
import hmac
import json
import re
import unicodedata
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable, Mapping, Sequence

from fls.adapters.pm_join import canon_ref, dung_sai_ghep_tay
from fls.agent import che as che_mod
from fls.agent import hop_dong_4a as H
from fls.agent.chuoi import LoiChuoi, doc_json_tra_loi
from fls.canon.o_loi import la_o_loi
from fls.canon.tien_te import ma_tien_te
from fls.agent.mo_hinh import OPUS_5_5, SONNET_5_5, MoHinh, NhaCungCap  # noqa: F401 — SONNET_5_5 cho `--mo-hinh sonnet`
from fls.ledger.final_rule import MAC_DINH_THEO_KHOI

# ═════════════════════════════ hằng ═════════════════════════════
BIEN_KHOA_BAM = H.BIEN_KHOA_BAM
MAU_KIEM_BAM = "FLS-KIEM-BAM"
DAC_TRUNG_HOP_LE = tuple(H.DAC_TRUNG)
KHONG_TRA_LOI = "Need to manual input"
#: Khối của rule: 7 khối hợp đồng + `KHOI_LUAT_THEM` (`plt` · `h1000`; A3-09 — quyết orchestrator 02/12, cùng `fls.repo.luat_repo.KHOI_LUAT`).
KHOI_RULE = tuple(H.KHOI_4A) + tuple(H.KHOI_LUAT_THEM)
#: Khối "ngoài 7" mà `de_xuat` ghi ra (cột `khoi` của `COT_DE_XUAT`): ghép PM (①) · nhóm/vendor PLT · loại lương H1000.
KHOI_RA_THEM = ("ghep_pm", "plt_nhom", "plt_vendor", "h1000_loai")
THU_TU_KHOI_RA = ("ghep_pm",) + tuple(H.KHOI_4A) + ("plt_nhom", "plt_vendor", "h1000_loai")
KHOI_SVC = ("svc_start", "svc_end")
LO_ROW = 20                                    # dòng mỗi lời gọi (khuôn `chuoi.LO_CA`)
MAX_TOKENS = 16000
MOC_DU_LIEU = "DU_LIEU_JSON:\n"
DO_TIN = ("CAO", "TB", "THAP")
NGAY_TOI_DA_R34 = 7                            # |ngày bank − ngày PM| ≤ 7 (A3-04 ④)
K_TOI_DA_MO_HINH = 6                           # mô hình được trả `K-6 … K+6` cho khối ngày dịch vụ
_BIEN_DOI_TEN = {"tok": "token", "tu": "token", "dang": "dang_so", "ngay_trong_thang": "ngay"}
_CHUAN_HOA_HOA = ("dang_so", "ngay", "chieu", "tien_te", "nhom_plt", "vendor", "token")
_MAU_K = re.compile(r"K([+-])(\d{1,3})")
_MAU_MA_TK = re.compile(H.MAU_MA_TK)
_RE_MA_PM = re.compile(r"PM\s?(\d{5})(?:\s?-\s?(\d{1,3}))?", re.I)       # chép khuôn KT1 (tools/ ⛔ import được từ fls/)
_HAT_THUAT_NGU = ("THU PHI DICH VU LAI CHUYEN KHOAN NOP RUT HOAN LUONG BHXH BHYT BHTN THUE TNCN GTGT VAT PIT SWF SWIFT IBFT NAPAS "
                  "PAYMENT FEE CHARGE INTEREST TRANSFER REFUND SALARY TAX INVOICE ADVANCE QUY NGOAI TE").split() + ["TAM UNG"]
_HAT_NEN_TANG = ("GOOGLE APPLE PAYONEER META FACEBOOK TIKTOK BYTEDANCE UNITY APPLOVIN IRONSOURCE MINTEGRAL AMAZON AWS MICROSOFT AZURE "
                 "CLOUDFLARE ADMOB APPSFLYER ADJUST MOLOCO PANGLE").split()
#: Hàng L1 của A2 khoá theo CHỮ CÁI canon `A…AL` (`fls.canon.spec.CANON_COLS[i].letter`; quyết orchestrator 02/12 — tên tiêu đề L1 trùng nhau
#: ở W/X≡AB/AC · AH–AK nên ⛔ khoá theo tên). Classifying của khối = `dong[H.COT_KHOI_L1[khối]]` (A2-09). Bài `test_chu_cai_cot_l1_khop_canon_spec` ghim
#: các chữ cái dưới đây vào TÊN cột canon — đổi khuôn canon thì ĐỎ.
COT_L1 = {"ngay": "A", "so_ct": "B", "dien_giai": "C", "tien_te": "D", "no": "E", "co": "F", "tai_khoan": "G"}
#: Cột TÙY CHỌN của chỉ mục PM cho R3.4 (tiền + NGÀY + HD/CDT1 của dòng PM) — `COT_PM_CHI_MUC` ⛔ mang chúng; vắng ⇒ ④ bỏ qua + đếm.
COT_PM_THEM = {"ngay": "Timestamp", "hd": "Budget Code (HDCode)", "cdt1": "Chủ dự toán (CDT1)"}

HE_THONG = (
    "Bạn là Agent 3 của FLS: đề xuất NHÃN cho các ô khối ITL Ledge còn trống của dòng giao dịch ngân hàng. "
    "Mỗi dòng cho Diễn giải nguyên văn, đặc trưng (giá trị dạng `h:…` là mã băm — KHÔNG phải số tài khoản), gợi ý từ rule (nếu có) và "
    "DANH SÁCH NHÃN HỢP LỆ theo khối. Chỉ trả nhãn có TRONG danh sách (đúng từng ký tự) hoặc null khi không đủ căn cứ — KHÔNG đoán. "
    "Không nhắc lại số dài, số tài khoản hay tên người trong `ly_do` (một câu ngắn nêu căn cứ). "
    "Khối `svc_start`/`svc_end`: trả `K±n` (lệch tháng so với tháng giao dịch). Trả DUY NHẤT một đối tượng JSON."
)
HUONG_DAN = (
    "Với mỗi phần tử của `o`, mỗi khối trong `can` trả "
    '{"nhan": <nhãn trong nhan_hop_le[khối] hoặc null>, "do_tin": "CAO"|"TB"|"THAP", "ly_do": "<một câu>"}. '
    'Hình trả lời: {"<id>": {"<khối>": {...}}}.'
)


MA_LOI_KHOA_BAM = "R-A3-KHOA-BAM"
assert MA_LOI_KHOA_BAM in H.LUAT_4A      # mã lỗi do HỢP ĐỒNG khai (⛔ gõ lệch tên)


# ═════════════════════════════ lỗi ═════════════════════════════
class LoiKhoaBam(ValueError):
    """Khoá băm vắng/hỏng/SAI — thông điệp ⛔ chép lại giá trị (khoá là bí mật, D4; ⛔ cả `bam_kiem`).

    Lỗi cổng chéo (4A3-R1-01) mang `ma_loi == "R-A3-KHOA-BAM"` + `lech` · `thieu` (đếm: rule); lỗi hình khoá thì `ma_loi = None`."""

    def __init__(self, thong_diep: str, *, ma_loi: str | None = None, lech: int = 0, thieu: int = 0) -> None:
        super().__init__(thong_diep)
        self.ma_loi, self.lech, self.thieu = ma_loi, lech, thieu


class LoiKqA2(ValueError):
    """`KQ_A2` ⛔ đúng hợp đồng — nêu tên khoá/ cột sai."""


class LoiLuat(ValueError):
    """Rule truyền vào ⛔ đúng hình — nêu `ma` + tên khoá sai (⛔ bỏ qua im lặng)."""


# ═════════════════════════════ A3-03 · băm (WO-443 §2) ═════════════════════════════
def tao_khoa(private_key_id: str) -> bytes:
    """`sha256(b"FLS-KT-v1|" + private_key_id)` — CHỈ cho bài/công cụ của chủ; Job nhận khoá qua `FLS_KHOA_BAM_HEX`."""
    return hashlib.sha256(b"FLS-KT-v1|" + private_key_id.encode()).digest()


def khoa_tu_moi_truong(moi_truong: Mapping[str, str] | None = None) -> bytes:
    """`FLS_KHOA_BAM_HEX` (64 hex = 32 byte) ⇒ khoá. Vắng/hỏng ⇒ `LoiKhoaBam` (⛔ in giá trị)."""
    import os
    v = (moi_truong if moi_truong is not None else os.environ).get(BIEN_KHOA_BAM, "")
    if not v:
        raise LoiKhoaBam(f"⛔ thiếu biến {BIEN_KHOA_BAM} (khoá băm — chủ nạp ở Secret Manager, D4)")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", v):
        raise LoiKhoaBam(f"{BIEN_KHOA_BAM} ⛔ là 64 ký tự hex (32 byte) — dài {len(v)}")
    return bytes.fromhex(v)


def chuan(x: Any) -> str:
    """`WO-443` §2: NFC · cắt mép · HOA. ⛔ Đây KHÔNG phải mã tiền tệ (tiền tệ đi qua `ma_tien_te` — cổng WO-042 AC-9)."""
    s = unicodedata.normalize("NFC", str(x)).strip()
    return s.upper()


def _khoa(khoa: Any) -> bytes:
    if not isinstance(khoa, (bytes, bytearray)) or not khoa:
        raise LoiKhoaBam("khoa_bam phải là bytes KHÔNG rỗng")
    return bytes(khoa)


def bam(x: Any, khoa: bytes) -> str:
    """`"h:" + HMAC-SHA256(khoa, chuan(x))[:10 hex]` — y hệt `WO-443` §2."""
    return "h:" + hmac.new(_khoa(khoa), chuan(x).encode("utf-8"), hashlib.sha256).hexdigest()[:10]


def bam_kiem(khoa: bytes) -> str:
    """Cổng chéo: `bam("FLS-KIEM-BAM")` — ba báo cáo KT và Job PHẢI ra cùng giá trị."""
    return bam(MAU_KIEM_BAM, khoa)


# ═════════════════════════════ số · ngày ═════════════════════════════
def so_tien(v: Any) -> Decimal:
    """Ô tiền ⇒ `Decimal` (C-01). Rỗng/None ⇒ 0; ô không đọc được ⇒ `LoiKqA2` (⛔ im lặng thành 0)."""
    if v is None or (isinstance(v, str) and not v.strip()):
        return Decimal(0)
    if isinstance(v, float):
        raise LoiKqA2("ô tiền là float — tiền phải là chuỗi/Decimal (C-01)")
    try:
        return Decimal(str(v).replace(",", "").strip())
    except InvalidOperation:
        raise LoiKqA2("ô tiền ⛔ đọc được thành số") from None


def _ngay(v: Any) -> datetime.date | None:
    if isinstance(v, datetime.datetime):
        return v.date()
    if isinstance(v, datetime.date):
        return v
    if isinstance(v, str) and re.match(r"\d{4}-\d{2}-\d{2}", v.strip()):
        try:
            return datetime.date.fromisoformat(v.strip()[:10])
        except ValueError:
            return None
    return None


def nhan_ky_dv(nhan: Any, ngay_bank: Any) -> str | None:
    """A3-08: nhãn `K±n` (lệch tháng so với tháng của ngày bank) ⇒ `YYYYMM`. ⛔ hình `K±n` / ⛔ ngày ⇒ None."""
    d = _ngay(ngay_bank)
    m = _MAU_K.fullmatch(nhan) if isinstance(nhan, str) else None
    if d is None or m is None:
        return None
    n = int(m.group(2)) * (1 if m.group(1) == "+" else -1)
    if abs(n) > 24:
        return None
    t = d.year * 12 + d.month - 1 + n
    return f"{t // 12:04d}{t % 12 + 1:02d}"


def _dang_so(tien: Decimal) -> str:
    if tien != tien.to_integral_value():
        return "LE"
    i = abs(int(tien))
    return "TRON_TRIEU" if i % 1_000_000 == 0 else "TRON_NGHIN" if i % 1000 == 0 else "NGUYEN"


def _bucket_ngay(d: datetime.date) -> str:
    return "DAU" if d.day <= 10 else "GIUA" if d.day <= 20 else "CUOI"


# ═════════════════════════════ token (WO-443 §3) ═════════════════════════════
def _bo_dau(s: Any) -> str:
    s = unicodedata.normalize("NFD", str(s).replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").upper()


def _tach_don(s: Any) -> list[str]:
    return [t for t in re.split(r"[^A-Z0-9]+", _bo_dau(s)) if t]


def _token_kt1(dien_giai: Any) -> set[str]:
    """KT1/KT2: lọc token (≥ 2 ký tự, ⛔ chữ số) rồi ghép cặp liền trên danh sách ĐÃ LỌC."""
    t = [x for x in _tach_don(dien_giai or "") if len(x) >= 2 and not any(c.isdigit() for c in x)]
    return set(t) | {a + " " + b for a, b in zip(t, t[1:])}


def _token_kt3(dien_giai: Any) -> set[str]:
    """KT3: token bị bỏ (có số / ngắn) CẮT chuỗi — cặp liền chỉ giữa hai token giữ liền nhau trong câu."""
    out: set[str] = set()
    truoc: str | None = None
    for t in _tach_don(dien_giai or ""):
        if any(c.isdigit() for c in t) or len(t) < 2:
            truoc = None
            continue
        out.add(t)
        if truoc is not None:
            out.add(f"{truoc} {t}")
        truoc = t
    return out


def hat_giong(them: Iterable[str] = ()) -> frozenset[str]:
    return frozenset({_bo_dau(x) for x in _HAT_THUAT_NGU + _HAT_NEN_TANG} | {_bo_dau(x) for x in them})


def _in_ro_duoc(tok: str, hat: frozenset[str]) -> bool:
    """Token IN ĐƯỢC rõ: chính nó là hạt/cụm hạt giống, hoặc cặp mà CẢ HAI nửa là hạt đơn (`ten_token_in` của KT)."""
    return tok in hat or (" " in tok and all(p in hat for p in tok.split()))


# ═════════════════════════════ A3-03 · đặc trưng ═════════════════════════════
@dataclass(frozen=True)
class DacTrungKhop:
    """Bộ đặc trưng DÙNG ĐỂ KHỚP (chỉ trong bộ nhớ — chứa token dạng RÕ). ⛔ ghi ra đầu ra/log."""
    items: frozenset
    token_kt3: frozenset = field(default_factory=frozenset)


def _truong(d: Mapping[str, Any], *ten: str) -> Any:
    for t in ten:
        if t in d:
            return d[t]
    return None


def _cot(d: Mapping[str, Any], ten: str) -> Any:
    """Ô của dòng L1 theo TÊN NGHĨA (`COT_L1`) ⇒ khoá chữ cái canon."""
    return d.get(COT_L1[ten])


def _tk(d: Mapping[str, Any]) -> str | None:
    v = _truong(d, "Mã TK", "ma_tk")
    if isinstance(v, str) and v.strip():
        return v.strip()
    m = _MAU_MA_TK.search(str(_cot(d, "tai_khoan") or ""))
    return m.group(1) if m else None


def source_loai(source: Any) -> str:
    """Phần CHỮ của Source sau khi bỏ tiền tố `… | `, bỏ `<TK>_`, bỏ dấu, bỏ chữ số — cùng `kt1.source_loai`."""
    if source is None:
        return ""
    s = str(source)
    s = s.split("|", 1)[1] if "|" in s else s
    m = re.match(r"\s*[A-Za-z0-9]+_(.*)$", s, re.S)
    rest = re.sub(r"\d+", " ", _bo_dau(m.group(1) if m else s))
    return " ".join(x for x in re.split(r"[^A-Z]+", rest) if x)


def _dac_trung_co_ban(d: Mapping[str, Any], khoa: bytes) -> set[tuple[str, str]]:
    it: set[tuple[str, str]] = set()
    tk = _tk(d)
    if tk:
        it.add(("tk", bam(tk, khoa)))
    cur = ma_tien_te(_cot(d, "tien_te"))
    if cur:
        it.add(("tien_te", cur))
    no, co = so_tien(_cot(d, "no")), so_tien(_cot(d, "co"))
    if co > 0 and no == 0:
        it.add(("chieu", "CO"))
    elif no > 0 and co == 0:
        it.add(("chieu", "NO"))
    sl = source_loai(_cot(d, "tai_khoan"))
    if sl:
        it.add(("source_loai", bam(sl, khoa)))
    tien = co or no
    if tien:
        it.add(("dang_so", _dang_so(tien)))
    ng = _ngay(_cot(d, "ngay"))
    if ng:
        it.add(("ngay", _bucket_ngay(ng)))
    nhom, ven = _truong(d, "nhom_plt"), _truong(d, "vendor")
    if isinstance(nhom, str) and nhom.strip():
        it.add(("nhom_plt", chuan(nhom)))
    if isinstance(ven, str) and ven.strip():
        it.add(("vendor", chuan(ven)))
    return it


def dac_trung(d: Mapping[str, Any], khoa: bytes, hat: frozenset[str] | None = None) -> frozenset[tuple[str, str]]:
    """Đặc trưng IN ĐƯỢC của một dòng (`hop_dong_4a.DAC_TRUNG`): `tk` · `source_loai` BĂM; token hạt giống RÕ còn lại BĂM; ⛔ tiền · ⛔ Số CT."""
    hat = hat if hat is not None else hat_giong()
    it = _dac_trung_co_ban(d, khoa)
    for t in _token_kt1(_cot(d, "dien_giai")):
        it.add(("token", t if _in_ro_duoc(t, hat) else bam(t, khoa)))
    return frozenset(it)


def dac_trung_khop(d: Mapping[str, Any], khoa: bytes) -> DacTrungKhop:
    """Bộ DÙNG ĐỂ KHỚP — mỗi token có CẢ dạng rõ lẫn dạng băm (rule KT lưu hạt giống lúc rõ lúc băm). Chỉ ở bộ nhớ."""
    it = _dac_trung_co_ban(d, khoa)
    for t in _token_kt1(_cot(d, "dien_giai")):
        it.add(("token", t))
        it.add(("token", bam(t, khoa)))
    k3: set[str] = set()
    for t in _token_kt3(_cot(d, "dien_giai")):
        k3.add(t)
        k3.add(bam(t, khoa))
    return DacTrungKhop(frozenset(it), frozenset(k3))


# ═════════════════════════════ khớp rule ═════════════════════════════
def _chuan_gia_tri(feat: str, v: Any) -> str:
    s = str(v).strip()
    if s.lower().startswith("h:"):
        return "h:" + s[2:].lower()
    return chuan(s) if feat in _CHUAN_HOA_HOA else s


def chuan_dieu_kien(r: Mapping[str, Any]) -> tuple[tuple[str, str], ...] | None:
    """Điều kiện rule ⇒ cặp `(đặc trưng chuẩn, giá trị chuẩn)`; có đặc trưng LẠ ⇒ None (rule ⛔ bao giờ khớp)."""
    ra = []
    for x in r["dieu_kien"]:
        feat = _BIEN_DOI_TEN.get(x["dac_trung"], x["dac_trung"])
        if feat not in DAC_TRUNG_HOP_LE:
            return None
        ra.append((feat, _chuan_gia_tri(feat, x["gia_tri"])))
    return tuple(ra)


def _khop_chuan(dk: tuple[tuple[str, str], ...] | None, nguon: str, dt: DacTrungKhop) -> bool:
    if not dk:
        return False
    for feat, v in dk:
        if feat == "token" and nguon == "KT3":
            if v not in dt.token_kt3:
                return False
        elif (feat, v) not in dt.items:
            return False
    return True


def _co_dieu_kien_bam(r: Mapping[str, Any]) -> bool:
    return any(isinstance(x.get("gia_tri"), str) and x["gia_tri"].strip().lower().startswith("h:") for x in r["dieu_kien"])


def kiem_khoa_bam(luat: Sequence[Mapping[str, Any]], khoa: bytes) -> None:
    """4A3-R1-01 · Đ5: khoá chạy phải cho `bam("FLS-KIEM-BAM")` ≡ `bam_kiem` MANG THEO từng rule có điều kiện `h:`.

    Lệch HOẶC thiếu ⇒ `LoiKhoaBam` mã `R-A3-KHOA-BAM` + số rule lệch/thiếu — dừng CẢ A3, ⛔ áp rule nào (khoá sai ⇒ MỌI rule băm
    ⛔ khớp ⇒ ô rơi xuống "chờ người" như thể ⛔ có rule). ⛔ chép khoá, ⛔ chép giá trị băm vào thông điệp. Rule ⛔ băm ⇒ ⛔ đòi."""
    mong = bam_kiem(khoa)
    lech = thieu = tong = 0
    for r in luat:
        if not _co_dieu_kien_bam(r):
            continue
        tong += 1
        v = r.get(H.KHOA_LUAT_BAM_KIEM)
        if not v:
            thieu += 1
        elif str(v).strip() != mong:
            lech += 1
    if lech or thieu:
        raise LoiKhoaBam(f"⛔ {MA_LOI_KHOA_BAM}: khoá băm của lượt chạy ⛔ khớp `{H.KHOA_LUAT_BAM_KIEM}` của rule có điều kiện băm — "
                         f"{lech} rule lệch · {thieu} rule thiếu (trên {tong} rule có điều kiện băm); A3 dừng, ⛔ áp rule nào "
                         "(nạp lại khoá đúng ở Secret Manager, hoặc nạp lại rule từ JSON KT).",
                         ma_loi=MA_LOI_KHOA_BAM, lech=lech, thieu=thieu)


def khop(r: Mapping[str, Any], dt: DacTrungKhop) -> bool:
    return _khop_chuan(chuan_dieu_kien(r), str(r.get("nguon") or ""), dt)


# ═════════════════════════════ rule · nhãn ═════════════════════════════
def _kiem_luat_vao(r: Any) -> None:
    ma = r.get("ma") if isinstance(r, Mapping) else None
    if not isinstance(r, Mapping):
        raise LoiLuat("rule phải là đối tượng")
    thieu = [k for k in ("ma", "khoi", "dieu_kien", "nhan", "trang_thai", "ket", "phien_ban") if k not in r]
    if thieu:
        raise LoiLuat(f"rule {ma!r}: thiếu khoá {thieu}")
    if r["khoi"] not in KHOI_RULE:
        raise LoiLuat(f"rule {ma!r}: khoi={r['khoi']!r} ⛔ thuộc {list(KHOI_RULE)}")
    if not isinstance(r["dieu_kien"], list) or not all(isinstance(x, Mapping) and "dac_trung" in x and "gia_tri" in x for x in r["dieu_kien"]):
        raise LoiLuat(f"rule {ma!r}: dieu_kien phải danh sách {{dac_trung, gia_tri}}")
    if r["trang_thai"] not in H.TRANG_THAI_LUAT:
        raise LoiLuat(f"rule {ma!r}: trang_thai={r['trang_thai']!r} ⛔ thuộc {list(H.TRANG_THAI_LUAT)}")


@dataclass
class _Luat:
    r: Mapping[str, Any]
    dk: tuple | None
    nguon: str

    @property
    def ma(self) -> str:
        return self.r["ma"]

    def so_do(self) -> str:
        return f"HỌC {self.r.get('khop_hoc', '?')}/{self.r.get('ho_tro_hoc', '?')} · GIỮ {self.r.get('khop_giu', '?')}/{self.r.get('ho_tro_giu', '?')}"


def _la_mac_dinh(khoi: str, nhan: str) -> bool:
    md = MAC_DINH_THEO_KHOI.get(khoi)
    if md is None:
        return False
    n = nhan.strip()
    return (n.split("|", 1)[0].strip() == md.split("|", 1)[0].strip()) if khoi == "cdt1" else n == md


def _nhan_hop_le_tu_lo(l1: Sequence[Mapping[str, Any]], cls_dong: Sequence[Mapping[str, str | None]],
                       phu: Mapping[str, Any] | None, luat: Sequence[_Luat]) -> dict[str, list[str]]:
    """Danh sách nhãn HỢP LỆ theo khối: giá trị Final đã có trong lô ∪ `kq_a2["nhan_hop_le"]` ∪ nhãn RÕ của rule. ⛔ nhãn mặc định cũ (A4-05)."""
    tap: dict[str, set[str]] = {k: set() for k in H.KHOI_4A}
    for c in cls_dong:
        for k in H.KHOI_4A:
            v = c.get(k)
            if isinstance(v, str) and v.strip() and v.strip() != KHONG_TRA_LOI and not la_o_loi(v):
                tap[k].add(v.strip())
    for k, ds in (phu or {}).items():
        if k in tap:
            tap[k] |= {str(x).strip() for x in ds if str(x).strip()}
    for lu in luat:
        k, n = lu.r["khoi"], lu.r["nhan"]
        if k in tap and k not in KHOI_SVC and isinstance(n, str) and n.strip() and not n.startswith("h:"):
            tap[k].add(n.strip())
    ra = {k: sorted(x for x in v if not _la_mac_dinh(k, x)) for k, v in tap.items()}
    for k in KHOI_SVC:
        ra[k] = [f"K{n:+d}" for n in range(-K_TOI_DA_MO_HINH, K_TOI_DA_MO_HINH + 1)]
    return ra


# ═════════════════════════════ KQ_A2 ═════════════════════════════
@dataclass
class _Dong:
    stt: int
    d: Mapping[str, Any]
    kg: str
    cls: dict[str, str | None]
    ngay: datetime.date | None
    cur: str
    no: Decimal
    co: Decimal
    plt_nhom: str | None = None
    plt_payee: str | None = None


def _doc_classifying(d: Mapping[str, Any], i: int) -> dict[str, str | None]:
    """Classifying 7 khối = `dong[COT_KHOI_L1[khối]]` (A2-09). Dòng ⛔ có cột nào trong 7 cột ⇒ `LoiKqA2` (hợp đồng vỡ, ⛔ coi là "không mồ côi")."""
    thieu = [x for x in H.COT_KHOI_L1.values() if x not in d]
    if len(thieu) == len(H.COT_KHOI_L1):
        raise LoiKqA2(f"l1[{i}] ⛔ có cột Classifying nào ({list(H.COT_KHOI_L1.values())}) — hàng L1 phải khoá theo chữ cái canon")
    return {k: (None if d.get(c) is None else str(d[c]).strip()) for k, c in H.COT_KHOI_L1.items()}


def _doc_kq_a2(kq: Any) -> list[_Dong]:
    if not isinstance(kq, Mapping) or not isinstance(kq.get("l1"), list):
        raise LoiKqA2("KQ_A2 thiếu khoá `l1` (danh sách dòng)")
    plt = {str(x.get("khoa_ghep")): x for x in (kq.get("plt") or []) if isinstance(x, Mapping)}
    thay: set[str] = set()
    ra: list[_Dong] = []
    for i, d in enumerate(kq["l1"]):
        kg = d.get("khoa_ghep") if isinstance(d, Mapping) else None
        if not isinstance(kg, str) or not kg:
            raise LoiKqA2(f"l1[{i}] thiếu `khoa_ghep`")
        if kg in thay:
            raise LoiKqA2(f"khoa_ghep trùng ở l1[{i}] (A2-01: trùng khoá ⇒ A2 phải thêm thứ tự) — ⛔ ghi đè im lặng")
        thay.add(kg)
        lk = plt.get(kg)
        ra.append(_Dong(i, d, kg, _doc_classifying(d, i), _ngay(_cot(d, "ngay")),
                        ma_tien_te(_cot(d, "tien_te")),
                        so_tien(_cot(d, "no")), so_tien(_cot(d, "co")),
                        (chuan(lk.get("Nhóm")) if lk and lk.get("Nhóm") else None),
                        (chuan(lk.get("Mã đối tác (ID Payee)")) if lk and lk.get("Mã đối tác (ID Payee)") else None)))
    return ra


# ═════════════════════════════ PM (①④) ═════════════════════════════
@dataclass(frozen=True)
class _Pm:
    line: str                 # `ID PMLine`
    slip: str                 # phần đầu phiếu (trước `-n`) — suy từ `line`
    ref: str                  # `Reference number` (rỗng ⇒ chưa gắn Ref)
    da_ghep: bool             # A2 đã ghép dòng PM này với MỘT dòng bank
    tien: Decimal
    cur: str
    ngay: datetime.date | None = None     # cột TÙY CHỌN `Timestamp` (R3.4)
    hd: str = ""                          # cột TÙY CHỌN `Budget Code (HDCode)`
    cdt1: str = ""                        # cột TÙY CHỌN `Chủ dự toán (CDT1)`


# 6 cột BẮT BUỘC = sáu cột đầu hợp đồng; 3 cột sau (`COT_PM_THEM`, R3.4) là TÙY CHỌN — thiếu ⇒ ④ không ghép được theo ngày, ⛔ lỗi.
_COT_PM = H.COT_PM_CHI_MUC[:6]


def _la_dung(v: Any) -> bool:
    if not isinstance(v, str):
        return v is True
    t = v.strip()
    return t.upper() in ("1", "TRUE", "YES", "CO")


def _doc_pm(kq: Mapping[str, Any]) -> list[_Pm] | None:
    """`kq_a2["pm"]` theo `hop_dong_4a.COT_PM_CHI_MUC` (+ 3 cột tùy chọn `COT_PM_THEM` cho R3.4). Vắng khoá ⇒ None (bước ① bỏ qua + đếm)."""
    pm = kq.get("pm")
    if pm is None:
        return None
    if not isinstance(pm, list):
        raise LoiKqA2("`pm` phải là danh sách dòng PM")
    ra = []
    for i, p in enumerate(pm):
        thieu = [c for c in _COT_PM if not isinstance(p, Mapping) or c not in p]
        if thieu:
            raise LoiKqA2(f"pm[{i}] thiếu cột {thieu} (hợp đồng COT_PM_CHI_MUC)")
        line = str(p[_COT_PM[0]]).strip()
        line = line.upper()
        if not line:
            raise LoiKqA2(f"pm[{i}] `ID PMLine` rỗng")
        ra.append(_Pm(line, line.split("-", 1)[0], str(p[_COT_PM[1]] or "").strip(), _la_dung(p[_COT_PM[5]]), so_tien(p[_COT_PM[2]]),
                      ma_tien_te(p[_COT_PM[3]]), _ngay(p.get(COT_PM_THEM["ngay"])),
                      str(p.get(COT_PM_THEM["hd"]) or "").strip(), str(p.get(COT_PM_THEM["cdt1"]) or "").strip()))
    return ra


def ma_pm_trong_dien_giai(dien_giai: Any) -> list[str]:
    """`PM00147` (đầu phiếu) hoặc `PM00147-1` (dòng lệnh); thứ tự xuất hiện, bỏ trùng."""
    if dien_giai is None:
        return []
    ra: list[str] = []
    for m in _RE_MA_PM.finditer(str(dien_giai)):
        c = "PM" + m.group(1) + (("-" + str(int(m.group(2)))) if m.group(2) else "")
        if c not in ra:
            ra.append(c)
    return ra


def _tien_dong(dg: _Dong) -> Decimal:
    return dg.co or dg.no


def _chi_muc_pm(pm: Sequence[_Pm]) -> dict[str, list[_Pm]]:
    tra: dict[str, list[_Pm]] = {}
    for p in pm:
        tra.setdefault(p.line, []).append(p)
        if p.slip:
            tra.setdefault(p.slip, []).append(p)
    return tra


# ═════════════════════════════ kết quả ═════════════════════════════
def _hang_de_xuat(kg: str, khoi: str, gia_tri: str, nguon: str, ma_luat: str, do_tin: str, ly_do: str, ghi_final: bool) -> dict[str, str]:
    r = {"khoa_ghep": kg, "khoi": khoi, "gia_tri": gia_tri, "nguon": nguon, "ma_luat": ma_luat, "do_tin": do_tin, "ly_do": ly_do,
         "ghi_final": "1" if ghi_final else "0"}
    assert tuple(r) == H.COT_DE_XUAT
    return r


def _hang_cho(kg: str, khoi: str, ly_do: str, chi_tiet: str) -> dict[str, str]:
    assert ly_do in H.LY_DO_HANG_CHO
    r = {"khoa_ghep": kg, "khoi": khoi, "ly_do": ly_do, "chi_tiet": chi_tiet, "lam_boi": "A3"}
    assert tuple(r) == H.COT_HANG_CHO
    return r


@dataclass
class _GoiY:
    nhan: str                 # nhãn hiển thị (svc: `K±n`)
    gia_tri: str              # giá trị ghi (svc: YYYYMM)
    nguon: str                # `RULE:<ma>@<pb>`
    ma: str
    do_tin: str
    ly_do: str
    loai: str                 # "R" (rule DE_XUAT) · "R34"


_THU_TU_KET = {"DU_DIEU_KIEN": 0, "CHUA_KIEM_DUOC": 1}


def _khoa_xep_goi_y(lu: _Luat) -> tuple:
    r = lu.r
    ty_le_giu = (r["khop_giu"] / r["ho_tro_giu"]) if r.get("ho_tro_giu") else -1.0
    return (_THU_TU_KET.get(r["ket"], 9), -ty_le_giu, -int(r.get("ho_tro_hoc") or 0), r["ma"])


class GiaA3:
    """Nhà cung cấp GIẢ tất định cho `ncc=None`: ⛔ bịa nhãn — mọi ô trả `nhan = null` (đầu ra ⇒ gợi ý ③④ hoặc ⑥). Ghi `ten = "gia-a3"`."""
    ten = "gia-a3"

    def goi(self, yeu_cau: dict) -> dict:
        p = json.loads(yeu_cau["messages"][0]["content"].split(MOC_DU_LIEU, 1)[1])
        ra = {o["id"]: {k: {"nhan": None, "do_tin": "THAP", "ly_do": "GIA: khong de xuat"} for k in o["can"]} for o in p["o"]}
        return {"stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(ra, ensure_ascii=False, sort_keys=True)}]}


def _sach_ly_do(s: Any) -> str:
    t = " ".join(str(s or "").split())[:200]
    return "(lý do bị bỏ: có số dài)" if che_mod.cum_so_dai(t, 9) else t


def _dem_moi() -> dict[str, Any]:
    return {"so_dong": 0, "o_can": 0, "o_da_co_nhan": 0, "ghi_final": 0,
            "theo_nguon": {"GHI_FINAL": 0, "GOI_Y_RULE": 0, "MODEL": 0, "CHO_NGUOI": 0, "HANG_B1": 0},
            "b1_de_xuat_ghep": 0, "b1_xung_dot": 0, "b1_khong_co": 0, "b1_cho_nguoi": 0, "b1_khong_co_pm": 0,
            "rule_ap_dung": 0, "rule_dac_trung_la": 0, "rule_nhan_khong_giai_duoc": 0, "bo_mac_dinh": 0,
            "mo_hinh_goi": 0, "mo_hinh_loi": 0, "mo_hinh_bo_nhan_la": 0, "mo_hinh_bo_ngoai_yeu_cau": 0, "mo_hinh_bo_do_tin_la": 0,
            "plt_goi_y": 0, "h1000_goi_y": 0, "b4_khong_co_cot_pm": 0, "rule_da_duyet_truot_bo": 0, "hang_cho_theo_ly_do": {}}


# ═════════════════════════════ de_xuat ═════════════════════════════
def de_xuat(kq_a2: Mapping[str, Any], luat: Sequence[Mapping[str, Any]], khoa_bam: bytes, ncc: NhaCungCap | None = None, *,
            mo_hinh: MoHinh | None = None, che_do: str | None = None, hat_them: Iterable[str] = ()) -> dict[str, Any]:
    """Chữ ký CHỐT (`WO-449` §1): `(kq_a2, luat, khoa_bam, ncc=None) -> {de_xuat, hang_cho, dem}`. `ncc=None` ⇒ GIẢ tất định (⛔ bịa nhãn)."""
    khoa = _khoa(khoa_bam)
    dem = _dem_moi()
    dong = _doc_kq_a2(kq_a2)
    dem["so_dong"] = len(dong)
    hat = hat_giong(hat_them)
    pm = _doc_pm(kq_a2)
    tra_pm = _chi_muc_pm(pm) if pm is not None else None
    if pm and not any(p.ngay is not None for p in pm):
        dem["b4_khong_co_cot_pm"] = 1                    # cờ: chỉ mục PM ⛔ mang `Timestamp` ⇒ R3.4 (④) ⛔ chạy được

    ds_luat: list[_Luat] = []
    for r in luat:
        _kiem_luat_vao(r)
        lu = _Luat(r, chuan_dieu_kien(r), str(r.get("nguon") or ""))
        if lu.dk is None:
            dem["rule_dac_trung_la"] += 1
        if r["trang_thai"] == "DA_DUYET" and r["ket"] == "TRUOT":
            dem["rule_da_duyet_truot_bo"] += 1                 # 4A3-R1-02: DA_DUYET mà số đo TRƯỢT ⇒ ⛔ GHI Final (đếm: rule, ⛔ lượt khớp)
        ds_luat.append(lu)
    kiem_khoa_bam([lu.r for lu in ds_luat], khoa)          # 4A3-R1-01: khoá sai/thiếu ⇒ ĐỎ trước khi áp BẤT KỲ rule nào
    luat_khoi: dict[str, list[_Luat]] = {k: [] for k in KHOI_RULE}
    for lu in ds_luat:
        luat_khoi[lu.r["khoi"]].append(lu)

    nhan_hop_le = _nhan_hop_le_tu_lo(kq_a2["l1"], [d.cls for d in dong], kq_a2.get("nhan_hop_le"), ds_luat)
    bam_nhan = {k: {bam(x, khoa): x for x in v} for k, v in nhan_hop_le.items() if k not in KHOI_SVC}
    h1000_so_ct = {chuan(x.get("Số chứng từ")) for x in (kq_a2.get("h1000") or []) if isinstance(x, Mapping) and x.get("Số chứng từ")}
    plt_co_lien_ket = {str(x.get("khoa_ghep")) for x in (kq_a2.get("plt") or []) if isinstance(x, Mapping)}

    def giai_nhan(khoi: str, nhan: Any, ngay: datetime.date | None) -> str | None:
        if not isinstance(nhan, str) or not nhan.strip():
            return None
        if khoi in KHOI_SVC:
            return nhan_ky_dv(nhan, ngay)
        v = bam_nhan[khoi].get(nhan) if nhan.startswith("h:") else nhan.strip()
        if v is None:
            dem["rule_nhan_khong_giai_duoc"] += 1
            return None
        if _la_mac_dinh(khoi, v):
            dem["bo_mac_dinh"] += 1
            return None
        return v

    ra: dict[tuple[int, int], dict[str, str]] = {}
    hang_cho: list[tuple[int, int, dict[str, str]]] = []

    def vi_tri(khoi: str) -> int:
        return THU_TU_KHOI_RA.index(khoi)

    def them(dg: _Dong, khoi: str, hang: dict[str, str]) -> None:
        ra[(dg.stt, vi_tri(khoi))] = hang

    def cho(dg: _Dong, khoi: str, ly_do: str, chi_tiet: str) -> None:
        hang_cho.append((dg.stt, vi_tri(khoi), _hang_cho(dg.kg, khoi, ly_do, chi_tiet)))
        dem["hang_cho_theo_ly_do"][ly_do] = dem["hang_cho_theo_ly_do"].get(ly_do, 0) + 1

    cho_mo_hinh: list[tuple[_Dong, dict[str, list[_GoiY]], DacTrungKhop]] = []

    for dg in dong:
        o_can = [k for k in H.KHOI_4A if dg.cls.get(k) == KHONG_TRA_LOI]
        dem["o_da_co_nhan"] += sum(1 for k in H.KHOI_4A if dg.cls.get(k) not in (None, "", KHONG_TRA_LOI))
        if not o_can:
            continue
        dem["o_can"] += len(o_can)
        ngu = {**dg.d, "nhom_plt": dg.plt_nhom, "vendor": dg.plt_payee}
        ngu = {k: v for k, v in ngu.items() if not (k in ("nhom_plt", "vendor") and v is None)}
        dt = dac_trung_khop(ngu, khoa)

        # ── ① mã PM trong Diễn giải — kết quả của CẢ DÒNG ──
        ma = ma_pm_trong_dien_giai(_cot(dg.d, "dien_giai"))
        if ma and tra_pm is None:
            dem["b1_khong_co_pm"] += 1
        elif ma and tra_pm is not None:
            kq1 = _buoc1(dg, ma, tra_pm)
            if kq1 is not None:
                loai, chi = kq1
                dem["theo_nguon"]["HANG_B1"] += len(o_can)
                if loai == "DE_XUAT":
                    dem["b1_de_xuat_ghep"] += 1
                    them(dg, "ghep_pm", _hang_de_xuat(dg.kg, "ghep_pm", chi, "RULE:R3.1@1", "R3.1", "TB",
                                                      "R3.1: mã PM trong Diễn giải tồn tại · chưa gắn Ref · Σ khớp — người xác nhận", False))
                else:
                    dem["b1_" + {"MA_PM_XUNG_DOT": "xung_dot", "MA_PM_KHONG_CO": "khong_co", "CHO_NGUOI": "cho_nguoi"}[loai]] += 1
                    them(dg, "ghep_pm", _hang_de_xuat(dg.kg, "ghep_pm", "", "TRONG", "", "", f"R3.1: {loai}", False))
                    cho(dg, "ghep_pm", loai, chi)
                continue

        # ── ② ③ ④ theo từng khối ──
        goi_y_ca: dict[str, list[_GoiY]] = {}
        xong: set[str] = set()
        for k in o_can:
            da_duyet: dict[str, list[_Luat]] = {}
            de: list[_Luat] = []
            for lu in luat_khoi[k]:
                if lu.r["trang_thai"] == "TU_CHOI" or not _khop_chuan(lu.dk, lu.nguon, dt):
                    continue
                if lu.r["trang_thai"] == "DA_DUYET" and lu.r["ket"] == "TRUOT":
                    continue                                   # 4A3-R1-02: ⛔ tin `trang_thai` một mình — số đo TRƯỢT thì ⛔ ghi Final
                if lu.r["trang_thai"] == "DA_DUYET":
                    v = giai_nhan(k, lu.r["nhan"], dg.ngay)
                    if v is not None:
                        da_duyet.setdefault(v, []).append(lu)
                elif lu.r["ket"] != "TRUOT":
                    de.append(lu)
            dem["rule_ap_dung"] += sum(len(x) for x in da_duyet.values())
            if len(da_duyet) >= 2:
                cho(dg, k, "RULE_MAU_THUAN", "rule DA_DUYET khớp mà khác nhãn: " + ", ".join(sorted(x.ma for v in da_duyet.values() for x in v)))
                them(dg, k, _hang_de_xuat(dg.kg, k, "", "TRONG", "", "", "RULE_MAU_THUAN", False))
                dem["theo_nguon"]["CHO_NGUOI"] += 1
                xong.add(k)
                continue
            if da_duyet:
                (v, lus), = da_duyet.items()
                lu = min(lus, key=lambda x: x.ma)
                them(dg, k, _hang_de_xuat(dg.kg, k, v, f"RULE:{lu.ma}@{lu.r['phien_ban']}", lu.ma, "CAO",
                                          f"DA_DUYET · {lu.so_do()}" + (f" · {len(lus)} rule cùng nhãn" if len(lus) > 1 else ""), True))
                dem["ghi_final"] += 1
                dem["theo_nguon"]["GHI_FINAL"] += 1
                xong.add(k)
                continue
            goi: list[_GoiY] = []
            for lu in sorted(de, key=_khoa_xep_goi_y):
                v = giai_nhan(k, lu.r["nhan"], dg.ngay)
                if v is not None:
                    goi.append(_GoiY(lu.r["nhan"] if k in KHOI_SVC else v, v, f"RULE:{lu.ma}@{lu.r['phien_ban']}", lu.ma,
                                     "TB" if lu.r["ket"] == "DU_DIEU_KIEN" else "THAP", f"{lu.r['trang_thai']} · {lu.so_do()}", "R"))
            goi_y_ca[k] = goi
        if pm is not None:
            for k, gy in _buoc4(dg, pm, nhan_hop_le, o_can).items():
                if k not in xong:
                    goi_y_ca.setdefault(k, []).extend(gy)
        con_lai = {k: goi_y_ca.get(k, []) for k in o_can if k not in xong}
        if con_lai:
            cho_mo_hinh.append((dg, con_lai, dt))

        # ── A3-09: PLT · H1000 (gợi ý, ⛔ ghi Final) ──
        _a3_09(dg, dt, luat_khoi, plt_co_lien_ket, h1000_so_ct, them, dem)

    # ── ⑤ mô hình ──
    kq5 = _buoc5(cho_mo_hinh, nhan_hop_le, khoa, hat, ncc, mo_hinh or OPUS_5_5, che_do, dem)
    for dg, con_lai, _dt in cho_mo_hinh:
        for k, gy in con_lai.items():
            mh = kq5.get((dg.stt, k))
            if mh is not None:
                nhan, do_tin, ly = mh
                gia_tri = nhan_ky_dv(nhan, dg.ngay) if k in KHOI_SVC else nhan
                ma_luat = next((g.ma for g in gy if g.nhan == nhan), "")
                tom = (" · gợi ý: " + ", ".join(g.ma for g in gy[:3])) if gy else ""
                them(dg, k, _hang_de_xuat(dg.kg, k, gia_tri, "MODEL", ma_luat, do_tin, f"MODEL: {ly}{tom}", False))
                dem["theo_nguon"]["MODEL"] += 1
            elif gy:
                g = gy[0]
                them(dg, k, _hang_de_xuat(dg.kg, k, g.gia_tri, g.nguon, g.ma, g.do_tin, g.ly_do, False))
                dem["theo_nguon"]["GOI_Y_RULE"] += 1
            else:
                _ve_cho_nguoi(dg, k, them, cho, dem, kq5.get((dg.stt, k, "loi")))
    return {"de_xuat": [ra[k] for k in sorted(ra)], "hang_cho": [h for _, _, h in sorted(hang_cho, key=lambda x: (x[0], x[1]))], "dem": dem}


def _ve_cho_nguoi(dg: _Dong, k: str, them, cho, dem, loi_mo_hinh) -> None:
    ly = "CHO_NGUOI" if not loi_mo_hinh else f"CHO_NGUOI · {loi_mo_hinh}"
    them(dg, k, _hang_de_xuat(dg.kg, k, "", "TRONG", "", "", ly, False))
    cho(dg, k, "CHO_NGUOI", "mô hình ⛔ trả nhãn hợp lệ, ⛔ có gợi ý" if not loi_mo_hinh else str(loi_mo_hinh))
    dem["theo_nguon"]["CHO_NGUOI"] += 1


# ── ① ──
def _buoc1(dg: _Dong, ma: Sequence[str], tra: dict[str, list[_Pm]]) -> tuple[str, str] | None:
    """`("DE_XUAT", mã)` · `("MA_PM_XUNG_DOT" | "MA_PM_KHONG_CO" | "CHO_NGUOI", chi tiết)` · `None` (rơi xuống ②)."""
    hop_le = [c for c in ma if c in tra]
    if not hop_le:
        return "MA_PM_KHONG_CO", f"{len(ma)} mã PM trong Diễn giải, ⛔ mã nào có ở chỉ mục PM"
    cur, tien = dg.cur, _tien_dong(dg)
    ref_dong = canon_ref(_cot(dg.d, "so_ct"))
    khop_ds: list[str] = []
    xung_dot: list[str] = []

    def la_cua_dong_khac(p: _Pm) -> bool:
        """Đã gắn (có Ref · hoặc A2 đã ghép) mà ⛔ phải Ref CỦA CHÍNH dòng này."""
        return (bool(p.ref) or p.da_ghep) and not (bool(p.ref) and canon_ref(p.ref) == ref_dong)

    for c in hop_le:
        dong_pm = tra[c]
        if any(la_cua_dong_khac(p) for p in dong_pm):
            xung_dot.append(c)
            continue
        if any(p.ref or p.da_ghep for p in dong_pm):
            continue                                # đã gắn CHÍNH dòng này ⇒ ⛔ phải xung đột, ⛔ phải đề xuất
        if {p.cur for p in dong_pm} == {cur} and abs(sum((p.tien for p in dong_pm), Decimal(0)) - tien) <= dung_sai_ghep_tay({cur}, tien):
            khop_ds.append(c)
    if len(khop_ds) == 1:
        return "DE_XUAT", khop_ds[0]
    if len(khop_ds) >= 2:
        return "CHO_NGUOI", f"{len(khop_ds)} mã PM cùng khớp tổng — ⛔ chọn hộ người"
    if xung_dot:
        return "MA_PM_XUNG_DOT", f"{len(xung_dot)} mã PM ({', '.join(xung_dot)}) đã gắn Ref của dòng khác"
    return None


# ── ④ ──
def _buoc4(dg: _Dong, pm: Sequence[_Pm], nhan_hop_le: Mapping[str, Sequence[str]], o_can: Sequence[str]) -> dict[str, list[_GoiY]]:
    """R3.4: tiền RA (Có > 0, Nợ = 0) · cùng tiền tệ · số tiền khớp (dung sai ghép tay QĐ-ITL-63) · |ngày| ≤ 7 · ĐÚNG 1 ứng viên ⇒ gợi ý HD · CDT1 của PM."""
    if not (dg.co > 0 and dg.no == 0) or dg.ngay is None:
        return {}
    tien = _tien_dong(dg)
    ds = dung_sai_ghep_tay({dg.cur}, tien)
    ung = [p for p in pm if p.cur == dg.cur and p.ngay is not None and abs(p.tien - tien) <= ds
           and abs((p.ngay - dg.ngay).days) <= NGAY_TOI_DA_R34]
    if len(ung) != 1:
        return {}
    p = ung[0]
    ra: dict[str, list[_GoiY]] = {}
    for k, v in (("hd", p.hd), ("cdt1", p.cdt1)):
        if k in o_can and v and v in nhan_hop_le.get(k, ()) and not _la_mac_dinh(k, v):
            ra[k] = [_GoiY(v, v, "RULE:R3.4@1", "R3.4", "THAP", "R3.4: đúng 1 dòng PM cùng tiền tệ · số tiền · ±7 ngày", "R34")]
    return ra


# ── A3-09 ──
def _a3_09(dg: _Dong, dt: DacTrungKhop, luat_khoi, plt_co_lien_ket: set[str], h1000_so_ct: set[str], them, dem) -> None:
    def tot_nhat(khoi: str, loc) -> _Luat | None:
        ds = [lu for lu in luat_khoi[khoi] if lu.r["trang_thai"] != "TU_CHOI" and lu.r["ket"] != "TRUOT" and loc(lu)
              and _khop_chuan(lu.dk, lu.nguon, dt)]
        return min(ds, key=lambda x: (0 if x.r["trang_thai"] == "DA_DUYET" else 1, _khoa_xep_goi_y(x))) if ds else None

    def dich(lu: _Luat) -> str:
        return str((lu.r.get("phu") or {}).get("dich") or "")

    def ghi(khoi: str, lu: _Luat) -> None:
        do = "CAO" if lu.r["trang_thai"] == "DA_DUYET" else ("TB" if lu.r["ket"] == "DU_DIEU_KIEN" else "THAP")
        them(dg, khoi, _hang_de_xuat(dg.kg, khoi, str(lu.r["nhan"]), f"RULE:{lu.ma}@{lu.r['phien_ban']}", lu.ma, do,
                                     f"{lu.r['trang_thai']} · {lu.so_do()} · chỉ gợi ý (A3-09)", False))

    if dg.kg not in plt_co_lien_ket:
        for khoi, d in (("plt_nhom", "plt_tab"), ("plt_vendor", "plt_vendor")):
            lu = tot_nhat("plt", lambda x, d=d: dich(x) == d)
            if lu is not None:
                ghi(khoi, lu)
                dem["plt_goi_y"] += 1
    if chuan(_cot(dg.d, "so_ct") or "") not in h1000_so_ct:
        lu = tot_nhat("h1000", lambda x: str(x.r["nhan"]) in ("NIS", "INT", "COM", "PIT"))
        if lu is not None:
            ghi("h1000_loai", lu)
            dem["h1000_goi_y"] += 1


# ── ⑤ ──
def _payload_dong(idx: int, dg: _Dong, con_lai: Mapping[str, list[_GoiY]], dt_in: Sequence[tuple[str, str]], khoa: bytes) -> dict[str, Any]:
    chi = {f: v for f, v in dt_in if f in ("chieu", "tien_te", "dang_so", "ngay", "tk", "source_loai", "nhom_plt", "vendor")}
    return {"id": f"r{idx}", "dien_giai": str(_cot(dg.d, "dien_giai") or ""), **chi,
            "token": sorted(v for f, v in dt_in if f == "token"),
            "can": {k: {"goi_y": [{"nhan": g.nhan, "nguon": g.ma, "do": g.ly_do} for g in gy]} for k, gy in con_lai.items()}}


def _buoc5(cho_mo_hinh, nhan_hop_le: Mapping[str, Sequence[str]], khoa: bytes, hat: frozenset[str], ncc, mo_hinh: MoHinh,
           che_do: str | None, dem: dict[str, Any]) -> dict[Any, Any]:
    """Trả `{(stt, khối): (nhãn, độ tin, lý do)}` ∪ `{(stt, khối, "loi"): lý do lỗi}`. Chỉ hỏi ô có danh sách nhãn hợp lệ ≠ rỗng."""
    ncc = ncc or GiaA3()
    ra: dict[Any, Any] = {}
    hoi = []
    for dg, con_lai, _ in cho_mo_hinh:
        can = {k: gy for k, gy in con_lai.items() if nhan_hop_le.get(k)}
        if can:
            hoi.append((dg, can))
    for i in range(0, len(hoi), LO_ROW):
        lo = hoi[i:i + LO_ROW]
        o = []
        for j, (dg, can) in enumerate(lo):
            ngu = {**dg.d}
            if dg.plt_nhom:
                ngu["nhom_plt"] = dg.plt_nhom
            if dg.plt_payee:
                ngu["vendor"] = dg.plt_payee
            o.append(_payload_dong(j, dg, can, sorted(dac_trung(ngu, khoa, hat)), khoa))
        khoi_hoi = sorted({k for _, can in lo for k in can})
        payload = {"o": o, "nhan_hop_le": {k: list(nhan_hop_le[k]) for k in khoi_hoi}}
        yc = {"model": mo_hinh.ma, "max_tokens": MAX_TOKENS, "system": HE_THONG,
              "messages": [{"role": "user", "content": HUONG_DAN + "\n" + MOC_DU_LIEU + json.dumps(payload, ensure_ascii=False)}]}
        dem["mo_hinh_goi"] += 1
        try:
            yc_che, _bc = che_mod.che_yeu_cau(yc, che_do or che_mod.CHE_DO_MAC_DINH)
            tl = ncc.goi(yc_che)
            if tl.get("stop_reason") != "end_turn":
                raise LoiChuoi(f"mô hình dừng `{tl.get('stop_reason')}`")
            van = "".join(k.get("text", "") for k in tl.get("content", []) if k.get("type") == "text")
            tra = doc_json_tra_loi(van, "end_turn")
        except (LoiChuoi, che_mod.CamGui, json.JSONDecodeError, RuntimeError, ValueError, KeyError, TypeError) as e:
            dem["mo_hinh_loi"] += 1
            ly = f"MO_HINH_LOI {type(e).__name__}"
            for dg, can in lo:
                for k in can:
                    ra[(dg.stt, k, "loi")] = ly
            continue
        id_hop_le = {f"r{j}": (dg, can) for j, (dg, can) in enumerate(lo)}
        for rid, theo in tra.items():
            if rid not in id_hop_le or not isinstance(theo, Mapping):
                dem["mo_hinh_bo_ngoai_yeu_cau"] += 1
                continue
            dg, can = id_hop_le[rid]
            for k, ct in theo.items():
                if k not in can:
                    dem["mo_hinh_bo_ngoai_yeu_cau"] += 1
                    continue
                if not isinstance(ct, Mapping) or ct.get("nhan") is None:
                    continue
                nhan = ct.get("nhan")
                if not isinstance(nhan, str) or nhan not in nhan_hop_le[k]:
                    dem["mo_hinh_bo_nhan_la"] += 1
                    continue
                if k in KHOI_SVC and nhan_ky_dv(nhan, dg.ngay) is None:
                    dem["mo_hinh_bo_nhan_la"] += 1
                    continue
                if ct.get("do_tin") not in DO_TIN:
                    dem["mo_hinh_bo_do_tin_la"] += 1
                    continue
                ra[(dg.stt, k)] = (nhan, ct["do_tin"], _sach_ly_do(ct.get("ly_do")))
    return ra
