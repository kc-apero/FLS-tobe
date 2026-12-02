"""Vo boc cau tra loi: `{data, error, meta}` (`BA-07` §1) + ma loi (§5).

⛔⛔ **Tien ra JSON la CHUOI, ⛔ khong phai so.** JSON ⛔ khong noi kieu, nen may
doc (JavaScript o `P6`) bien moi so thanh `float64` **truoc khi ai kip chon**.
Tra chuoi la cach duy nhat cua doc ⛔ khong giao pho quyet dinh do cho may khac.

⚠ **Va day la hang rao dat truoc, ⛔ khong phai vet dang chay mau** — toi da
tung viet o day rang so 1.214 ty lam `float` mat mot phan xu, va **do la sai**:
`float` giu ~15-17 chu so co nghia, 1.214 ty kem hai so le moi la **15**. Cho
mat that su bat dau khoang **17** chu so, tuc con cach ~1.000 lan. Bai
`test_do_KHOANG_CACH_den_cho_float_bat_dau_mat_chu_so` ghim ca hai moc.

★ `data_status` (`INV-I14`): so chua chot **luon mang co**. Mac dinh la `flash`
— ⛔ mac dinh KHONG duoc la `reconciled`, vi mot con so chua doi soat ma khoac
nhan da doi soat la loai sai te nhat cua ca lop bao cao.
"""
from __future__ import annotations

import datetime as _dt
import json
import uuid
from dataclasses import dataclass, is_dataclass, asdict
from decimal import Decimal
from typing import Any

# `BA-07` §5 — ma loi. Them ma moi thi them o day, ⛔ khong go chuoi tai cho.
MA_LOI: dict[str, tuple[int, str]] = {
    "FLS-CONFLICT-SOURCE": (409, "gia tri go khac nguon, chua `force`"),
    # ⭐ `WO-023` `(d)` *(`BA-07` v3.5 §5)*: ba ca tung muon ma tren nay — moi
    #   chuyen mot ma, van `409`. `CONFLICT-SOURCE` **chi** con cho `US-025`.
    "FLS-DA-GHEP": (409, "dong DA co moi noi hieu luc — ⛔ ghep chong"),
    "FLS-KHONG-CON-MOI-NOI": (409, "dong ⛔ con moi noi hieu luc de bo"),
    "FLS-CHUA-XONG": (409, "dong chua tung bam xong — ⛔ co gi de mo lai"),
    "FLS-LOCKED-PERIOD": (409, "ghi vao ky da chot"),
    "FLS-CONTRACT-DRIFT": (500, "reader lech ITL-CONTRACT"),
    "FLS-DQ-FAILED": (422, "cong ACC-1…4 khong dat"),
    "FLS-UNMAPPED-HIDDEN": (422, "co ghi gia tri cung vao cho UNMAPPED"),
    "FLS-ACCR-UNREADABLE": (503, "khong doc duoc ket qua A-CCR"),
    # P4 them:
    "FLS-UNAUTHORIZED": (401, "the khong hop le hay thieu the"),
    "FLS-NOT-FOUND": (404, "khong co, hay co ma ngoai pham vi"),
    "FLS-BAD-REQUEST": (400, "tham so sai"),
    "FLS-METHOD": (405, "duong nay khong nhan phuong thuc do"),
    # ⭐ ISP v3.2.2 · Step 16 · Q1 (`WO-399`, AP v3.2.2 §4.5.4.4 *"403 che do doc"*): cua chay CHI DOC
    #   (`mo_ghi=None` = `FLS_STG_CHE_DO=doc`) ⇒ MOI tuyen ghi tra **403** voi ma RIENG nay. Truoc Q1 la `405 FLS-METHOD`
    #   — gop *"duong co, phuong thuc khong"* voi *"duong co, ban ⛔ duoc phep ghi o che do nay"*: hai cau tra loi khac
    #   nhau (mot ben sua mat bang tuyen, ben kia di bat `--cho-ghi`). `FLS-METHOD` van la `405` cho PUT/DELETE/PATCH
    #   va POST vao tuyen chi-GET.
    "FLS-CHE-DO-DOC": (403, "cua dang o che do CHI DOC — tuyen ghi ⛔ duoc phep"),
    "FLS-TOO-LARGE": (413, "than yeu cau qua to"),
    "FLS-INTERNAL": (500, "loi trong may"),
    # ⭐⭐ LAT 02/12 · `WO-423` — LO TEP GOC. Moi ma mot DUONG SUA khac nhau, ⛔ gop:
    "FLS-LO-KHONG-CO": (404, "⛔ co lo (hay tep cua lo) ay"),
    "FLS-LO-TEP-TRUNG": (409, "tep CUNG noi dung da co trong lo — ⛔ nhan doi"),
    "FLS-LO-KHUON-LA": (404, "⛔ tep nao cua lo mang khuon (van tay) ay"),
    "FLS-LO-CHUA-CO-BAN": (404, "khuon (van tay) ay chua co ban anh xa nao de tu choi"),         # WO-431
    "FLS-LO-DA-TU-CHOI": (409, "ban moi nhat cua khuon ay da la TU_CHOI — ⛔ tu choi lan hai"),   # WO-431
    "FLS-LO-ANH-XA-DO": (409, "doi chieu thu ban anh xa DO — ⛔ duyet; kem danh sach luat"),
    "FLS-LO-CON-KHUON-MOI": (409, "con tep chua duoc nhan (KHUON_MOI / DO) — duyet anh xa truoc khi chay"),
    "FLS-LO-KHONG-CAN-DE-XUAT": (409, "lo ⛔ co tep nao la KHUON_MOI — ⛔ co gi de de xuat"),
    "FLS-LO-RONG": (409, "lo chua co tep goc — ⛔ co gi de chay"),
    "FLS-LO-DANG-CHAY": (409, "lo dang CHO_CHAY/CHAY — cho XONG hay LOI roi chay lai"),
    "FLS-JOB-CHUA-CAU-HINH": (503, "cua ⛔ duoc cap ham goi Job (`goi_job`) — Job CHUA noi"),
    "FLS-JOB-LOI": (502, "goi Job no — da ghi su kien LOI cua lo"),
    # ⭐⭐ `WO-449` 4A3 — Agent 3 (rule mồ côi): duyệt rule + duyệt đề xuất. Mỗi mã MỘT đường sửa khác nhau, ⛔ gộp.
    "FLS-LUAT-KHONG-CO": (404, "⛔ co rule (ma) ay"),
    "FLS-LUAT-CHUA-DU-DIEU-KIEN": (409, "rule chua du dieu kien duyet: HOC va GIU phai khop 100%, HOC >= 5 dong, GIU >= 1 dong"),
    "FLS-LUAT-TRANG-THAI": (409, "trang thai hien tai cua rule ⛔ cho buoc nay (da DA_DUYET / da TU_CHOI)"),
    "FLS-DX-CHUA-CO-DE-XUAT": (409, "lo chua co tep DE_XUAT — Agent 3 chua chay cho lo nay"),
    "FLS-DX-TEP-HONG": (409, "tep DE_XUAT cua lo ⛔ dung cot hop dong"),
    "FLS-DX-O-NGOAI-DE-XUAT": (409, "o (khoa_ghep, khoi) ⛔ co trong tep DE_XUAT cua lo"),
    "FLS-DX-NHAN-O-TRONG": (409, "o TRONG (cho nguoi) ⛔ co gi de Nhan — dung Sua de nhap gia tri"),
    "FLS-NAP-CSV-CHUA-NOI": (503, "ham nhan/chuan hoa/doi chieu (lan A) CHUA co trong ban nay"),
    # ⭐ `CR#11` §4b ⓺ — nhom NAP.
    #
    # ⚠ `FLS-KHAI-KHONG-CO` la **409 ⛔ KHONG phai 404**: nguon **co ton
    #   tai**, chi la ⛔ chua ai khai cach doc no. Hai cau tra loi khac
    #   nhau dan nguoi dung di **hai duong sua khac nhau** — mot ben la
    #   "go lai `source_id`", ben kia la "khai cot cho nguon nay".
    "FLS-KHAI-KHONG-CO": (409, "nguon CO nhung ⛔ chua ai khai cach doc no"),
    "FLS-KHAI-THIEU": (422, "ban khai thieu truong trong 6 — ⛔ khong nap mot phan"),
    "FLS-SOAT-CHAN": (422, "co luat hang CHAN do ⇒ ⛔ khong ghi dong nao"),
    "FLS-NGUON-LA": (404, "source_id ⛔ khong co trong fls_source"),
    # ⭐⭐ `C5` (`WO-142`) — KHO CONFIG. HAI ma, ⛔ mot — cung ly do tach
    #    `FLS-NGUON-LA`/`FLS-KHAI-KHONG-CO`:
    #      · `bang` config ⛔ co trong danh muc  → **404**, sua `bang`;
    #      · `bang` CO nhung ⛔ ai nap           → **409**, di NAP.
    #    Gop lai thi nguoi dung doc "khong tim thay" roi hoi lai dung `bang` ay.
    "FLS-CAUHINH-BANG-LA": (404, "bang config ⛔ co trong danh muc (nguon la)"),
    "FLS-CAUHINH-CHUA-KHAI": (
        409, "bang config CO nhung ⛔ chua ai nap no — ⛔ roi ve anh tinh"),
    # ⭐⭐ `C5-R1-04`: bang CO, da nap, nhung ban moi nhat ⛔ DOC ra duoc (thieu
    #    truong / sai hinh — chi toi khi co ban ghi THANG SQL ⛔ qua `nap`, vi `nap`
    #    nay kiem noi dung TRUOC khi ghi). **500 CO TEN** ⛔ `FLS-INTERNAL` tron: mot
    #    vet ngan xep / `KeyError` giau mat day la **du lieu kho hong**, ⛔ loi may.
    # ⭐ `C6` (`WO-152`): luat ghi nhan ky `B` (chia deu PL start→end, D4) co that nhung
    #    CHUA mo ⇒ **409 CO TEN** (⛔ lang le roi ve luat A).
    "FLS-CAUHINH-LUAT-CHUA-KY": (409, "luat ghi nhan ky chua mo (D4 B) — chi luat A chay"),
    # ⭐ `C7` (`WO-212`): tháng IX.FX ĐÃ ký ⇒ ký lại **409 CÓ TÊN** (D1; ⛔ huỷ ký).
    "FLS-CAUHINH-DA-KY": (409, "thang IX.FX da ky — ⛔ ky lai (⛔ huy ky: ngoai WO-212)"),
    # ⭐ `C7-R1-05`: `fx.FxChan` — engine ⛔ được đọc tỷ giá tháng (chưa ký · đổi số sau
    #    ký · ∉ IX.FX · trùng). **409**: sửa bằng việc KÝ/nạp, ⛔ sửa tham số.
    "FLS-FX-CHAN": (409, "thang IX.FX ⛔ duoc dung (chua ky · doi so sau ky · thieu · trung)"),
    "FLS-CAUHINH-BAN-HONG": (
        500, "ban config trong kho ⛔ doc ra duoc — co ban ghi thang ⛔ qua `nap`?"),
    # ⭐⭐ `QĐ-ITL-110` — lan ANH CHUP. HAI ma, ⛔ KHONG mot, va cung ly do da
    #    tach `FLS-NGUON-LA` (404) khoi `FLS-KHAI-KHONG-CO` (409):
    #      · ⛔ khong co anh chup ay          → **404**, di sua `chup_id`;
    #      · anh CO nhung ⛔ khong doc nguon  → **409**, di CHUP LAI.
    #    Gop chung lai thi nguoi dung doc "khong tim thay" roi go lai dung cai
    #    `chup_id` ay lan nua — mot cua bat nguoi ta thu lai cai vua that bai.
    "FLS-CHUP-KHONG-CO": (404, "⛔ khong co anh chup `chup_id` ay"),
    "FLS-CHUP-KHONG-NGUON": (409, "anh chup CO nhung no ⛔ khong doc nguon nay"),
    # ⭐⭐ `QĐ-ITL-117` — khai thu tu CA LO. **422 ⛔ khong 409**: than yeu cau
    #    doc duoc va nguon co that; cai ⛔ khong dat la **BANG CHUNG**. Cung
    #    hang voi `FLS-SOAT-CHAN`, va cung mot hau qua: **⛔ 0 ban khai moi**.
    "FLS-THU-TU-KHONG-TU-CHUNG": (
        422, "co nguon ⛔ KHONG tu chung thu tu ngay (hay BAT DONG voi ban "
             "khai cua nguoi) ⇒ TU CHOI CA LO, ⛔ 0 ban khai moi"),
    # ⭐⭐ `QĐ-ITL-118` — ghep CA LO. Cung khuon `422` voi cu tren, va cung mot
    #    hau qua: **⛔ 0 moi noi moi**. ⚠ `ly_do` cua tung dong noi ro no vuong
    #    cong NAO cua `ghep_lenh` — mot cau chi noi *"khong tu chung"* se lam
    #    nguoi ta di sua dung sai trong khi dong ay khac TIEN TE.
    "FLS-GHEP-KHONG-TU-CHUNG": (
        422, "co dong ⛔ KHONG tu chung (khac tien te / da bi ghep / chua "
             "duyet / lech tien) ⇒ TU CHOI CA LO, ⛔ 0 moi noi moi"),
}

TRANG_THAI = ("flash", "reconciled", "signed")


@dataclass(frozen=True)
class Meta:
    request_id: str
    pham_vi: str
    as_of: str
    data_status: str = "flash"
    contract_version: str | None = None
    run_id: str | None = None

    def __post_init__(self) -> None:
        if self.data_status not in TRANG_THAI:
            raise ValueError(f"data_status={self.data_status!r} khong biet")


def _bay_gio() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def meta(pham_vi: str, *, data_status: str = "flash",
         contract_version: str | None = None, run_id: str | None = None) -> Meta:
    return Meta(request_id=uuid.uuid4().hex, pham_vi=pham_vi, as_of=_bay_gio(),
                data_status=data_status, contract_version=contract_version,
                run_id=run_id)


def _thuong(o: Any) -> Any:
    """⛔ `Decimal` → chuoi. Ngay → ISO. Khong bao gio → `float`."""
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, (_dt.date, _dt.datetime)):
        return o.isoformat()
    if isinstance(o, (set, frozenset, tuple)):
        return list(o)
    if is_dataclass(o) and not isinstance(o, type):
        return asdict(o)
    if isinstance(o, memoryview):
        return o.tobytes().decode("utf-8", "replace")
    raise TypeError(f"⛔ khong biet dua {type(o).__name__} ra JSON — khai o "
                    f"`_thuong` chu ⛔ dung de no thanh chuoi bua")


def dong_goi(data: Any, m: Meta) -> bytes:
    return json.dumps({"data": data, "error": None, "meta": asdict(m)},
                      default=_thuong, ensure_ascii=False).encode()


# ⛔ Khoa DUOC phep xuat hien trong `error`. Ban TRANG, vi phan `them` di ra
# ngoai HTTP: mot ma loi vo tinh mang theo mot truong noi bo la mot cho ro.
# ⭐ `khac` la cho `409 FLS-CONFLICT-SOURCE` noi *"nguon dang la X"* — thieu no
# thi man hinh khong the hoi *"ghi de khong?"* mot cach tu te (`US-025`).
# ⛔⛔ `bien_ban` (08/09) — **mot lo tiem an, lo ra vi mot thay doi KHAC.**
#    `nap_cua.nap()` da nem `LoiCua("FLS-SOAT-CHAN", …, bien_ban=…)` tu luc
#    tuyen nay ra doi, va cau ay **dung**: noi *"bi chan"* ma ⛔ khong noi
#    **chan vi luat nao** la bat nguoi dung doan. Nhung `bien_ban` ⛔ chua
#    bao gio duoc khai o day ⇒ duong `422` se **NO KeyError** ngay khi co
#    mot lo that bi chan.
#
# ⭐ Vi sao no song sot: ⛔ **khong bai nao tung lam do mot luat hang
#    `CHAN`** — moi bai deu dung du lieu sach nen `S1` luon dat. Lo chi lo
#    ra khi `S10` (`GAP-KHAI-01`) them mot luat `CHAN` co the do tren kho
#    TRONG. ⇒ Bai hoc: mot nhanh loi ⛔ chua ai di qua la mot nhanh **chua
#    biet co chay**, du no da nam trong ma nhieu ngay.
# ⭐ `luat` (`WO-423`): `409 FLS-LO-ANH-XA-DO` mang DANH SÁCH mã luật ĐỎ (`R-ANHXA-05`…) — màn hiện từng luật, ⛔ một câu chung.
KHOA_THEM: frozenset[str] = frozenset({"khac", "gia_tri_go", "bien_ban", "luat"})


def dong_goi_loi(ma: str, m: Meta, chi_tiet: str = "",
                 **them: Any) -> tuple[int, bytes]:
    """Tra (ma HTTP, than). ⛔ `ma` phai co trong `MA_LOI`.

    `them` chi nhan khoa trong `KHOA_THEM` — khoa la thi **NO**, ⛔ khong am
    tham bo qua: mot truong noi bo di ra ngoai trong im lang la mot cho ro.
    """
    if ma not in MA_LOI:
        raise KeyError(f"ma loi {ma!r} chua khai trong MA_LOI")
    la = sorted(k for k in them if k not in KHOA_THEM)
    if la:
        raise KeyError(f"khoa {la} chua khai trong KHOA_THEM — phan `them` di "
                       f"ra ngoai HTTP nen phai duoc khai tuong minh")
    http, mo_ta = MA_LOI[ma]
    than = json.dumps(
        {"data": None,
         "error": {"code": ma, "message": mo_ta,
                   **({"detail": chi_tiet} if chi_tiet else {}),
                   **{k: v for k, v in them.items() if v is not None}},
         "meta": asdict(m)}, default=_thuong, ensure_ascii=False).encode()
    return http, than
