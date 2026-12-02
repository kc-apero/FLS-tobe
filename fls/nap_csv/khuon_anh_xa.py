# -*- coding: utf-8 -*-
"""HỢP ĐỒNG LÁT 02/12 (K1–K4) — bản ánh xạ tệp gốc → RI · sự kiện lô · vai tệp · mã luật ĐỎ.

⭐ **DỮ LIỆU, ⛔ LOGIC** — cùng luật với `khai_ho.py` *(chỉ gán hằng)*. Orchestrator khai TRƯỚC khi giao 4 làn để 4 làn
   chạy song song mà ⛔ chờ nhau *(đề xuất `docs/ITL/01_Orchestrator/isp-3.1/DE_XUAT_LAT_STAGING_2026-12-02.md` §2, chủ
   duyệt D1–D7 ngày 01/12)*. Sau khi giao: làn A *(WO-415)* SỞ HỮU tệp này; làn khác cần đổi ⇒ gửi câu hỏi cho orchestrator,
   ⛔ tự sửa *(bốn làn cùng sửa một hợp đồng là bốn hợp đồng)*.
⭐ Nguồn chữ: AP v3.2.3 §4.5.2.2 *(SD-1…SD-5, phép CHỌN · NGÀY · SỐ · HẰNG · TRA · BỎ, R-ANHXA-01…09)* · ISP v3.2.3 Step 3,
   35–41. Lát này RÚT GỌN: nhận khuôn chỉ hai kết cục *(khớp vân tay ⇒ `DA_DUYET` · khác ⇒ `KHUON_MOI`)*; bản ánh xạ lưu vào
   kho config chỉ-thêm `fls_cau_hinh_ban`/`fls_cau_hinh_dong` *(di trú 0027)* dưới tên bảng `IX.ANHXA:<vân tay khuôn>` —
   ⛔ di trú 0035 *(quyết chủ D6)*.
⛔ **Số tiền ⛔ bao giờ đi qua mô hình** *(QĐ-ITL-154)*: mô hình chỉ CHỌN phép trong `PHEP` + quy tắc trong `QUY_TAC_DAU`;
   MÃ áp; A4 đối chiếu Σ bằng đường ĐỘC LẬP.
"""
from __future__ import annotations

import re

# ───────────────────────────── K1 · bản ánh xạ ─────────────────────────────
#: ⭐ v2 (WO-449 · 4A1 · A1-05): thêm `dang_so` — dạng số US/VN KHAI trong bản, duyệt MỘT lần mỗi khuôn. Bản v1 ⇒ `nhan` trả `KHUON_MOI`.
PHIEN_BAN_LUOC_DO = 2
#: Khoá của MỘT bản ánh xạ (JSON). Thiếu khoá ⇒ bản ⛔ hợp lệ.
KHOA_BAN = ("phien_ban_luoc_do", "ho", "hang_tieu_de", "van_tay_khuon", "ten_cot_goc", "cot", "quy_tac_dau",
            "cot_no", "cot_co", "cot_tien_co_dau", "bo", "ly_do", "do_tin", "nguon_de_xuat", "dang_so_tien")
#: `dang_so_tien` (v2) = `{tên cột gốc: "US"|"VN"}` cho đúng các cột tiền khai bằng quy tắc dấu (`cot_no` · `cot_co` hoặc `cot_tien_co_dau`) —
#: `{}` ở họ ⛔ có cặp Nợ/Có. Cột tiền khai bằng phép `SO` mang `dang_so` ở chính phần tử `cot` (`KHOA_COT`).
#: Khoá của MỘT phần tử `cot` — `ri` = tên cột RI đích *(phải thuộc `tools/ri_thang.LUOC_DO[ho]`)*.
KHOA_COT = ("ri", "phep", "goc", "thu_tu", "gia_tri", "bang_tra", "mau", "dang_so")
#: `dang_so` ∈ `hop_dong_4a.DANG_SO` (`US`/`VN`) CHỈ ở phần tử phép `SO` (v2: BẮT BUỘC ở phép `SO`, ⛔ ở phép khác).
#: `HANG` mang `gia_tri` literal; riêng `HANG_KY_LO` = "{KY}" ⇒ `chuan_hoa(..., ky=)` thay bằng kỳ của lô `YYYY-MM` (cột `Kỳ lương` của H1000, A1-10).
#: Phép trên một cột. `NGAY` mang `thu_tu` ∈ `THU_TU_NGAY`; `HANG` mang `gia_tri`; `TRA` mang `bang_tra`;
#: `TRICH` mang `mau` ∈ `MAU_TRICH` (mô hình CHỌN tên mẫu trong danh mục, ⛔ tự viết biểu thức).
#: Hai cột tiền PS Nợ / PS Có ⛔ khai bằng phép: đi qua `quy_tac_dau` + `cot_no`/`cot_co` (hoặc `cot_tien_co_dau` cho SD-5).
HANG_KY_LO = "{KY}"
PHEP = ("CHON", "NGAY", "SO", "HANG", "TRA", "TRICH", "BO")
THU_TU_NGAY = ("DM", "MD", "YMD")
#: Danh mục mẫu TRÍCH (nhóm bắt số 1 của lần khớp ĐẦU; ⛔ khớp ⇒ ô rỗng + đếm, ⛔ đoán). Mỗi mẫu có nguồn đo.
#: `TK_TU_SOURCE` — đo 01/12 bằng SA chỉ-đọc (làn B, WO-419 · RR1): `1.2 Ledger 112`!H3 và `1.1 Ledger 111` =
#:   `ARRAYFORMULA(IF(G3:G="", "", REGEXEXTRACT(G3:G, "\|\s*([A-Z0-9]+)_") & ""))` với G = `Source` của `Bank Transactions` /
#:   `Cash Ledger Transactions`; 398 dòng đầu: 13 Source ↔ 13 Tài khoản, 0 Source ứng > 1 Tài khoản.
MAU_TRICH = {"TK_TU_SOURCE": r"\|\s*([A-Z0-9]+)_"}
#: Quy tắc dấu — bảng ĐẠI SỐ *(khai MỘT chỗ; A4 dùng để tính Σ mong từ tệp gốc)*. Mỗi quy tắc:
#: (PS Nợ lấy từ, hệ số) · (PS Có lấy từ, hệ số). `no` = cột Nợ gốc · `co` = cột Có gốc · `x` = một cột có dấu.
QUY_TAC_DAU = {
    "SD-1": (("no", 1), ("co", 1)),       # GIỮ
    "SD-2": (("co", 1), ("no", 1)),       # HOÁN VẾ
    "SD-3": (("co", 1), ("no", -1)),      # HOÁN VẾ + ĐỔI DẤU VẾ CÓ
    "SD-4": (("no", 1), ("co", -1)),      # ĐỔI DẤU VẾ CÓ, KHÔNG HOÁN
    "SD-5": (("x+", 1), ("x-", -1)),      # MỘT CỘT CÓ DẤU: x>0 ⇒ Nợ = x · x<0 ⇒ Có = −x · x = 0 ⇒ ĐỎ R-ANHXA-08
}
TRANG_THAI_BAN = ("DE_XUAT", "DA_DUYET", "TU_CHOI")
#: Tiền tố tên `bang` trong `fls_cau_hinh_ban` cho bản ánh xạ một khuôn (quyết chủ D6).
TIEN_TO_BANG_CAU_HINH = "IX.ANHXA:"
#: ⭐ 4A1 · R1-01 (P0, KQ-451): khoá một bản ánh xạ = (HỌ, vân tay tiêu đề) — `bank` và `cash` CÙNG tiêu đề ⇒ CÙNG vân tay ⇒ trước đây DÙNG CHUNG
#: một bản (`Sổ` 112 cho dòng quỹ). Khoá chuỗi `"<họ>:<vân tay>"`; tên `bang` ở kho = `IX.ANHXA:<họ>:<vân tay>`. Bản CŨ ⛔ có họ (`IX.ANHXA:<vân tay>`) = `bank`.
HO_TEN_CU = {"fps": "p100"}                  # `ho` cũ của làn B WIP (K1 gọi họ PM là `fps`) ⇒ `p100`


def ho_cua_ban(ban: dict) -> str:
    """Họ của một bản ánh xạ; ⛔ có họ (bản cũ) ⇒ `bank`."""
    h = (ban or {}).get("ho")
    return HO_TEN_CU.get(h, h) if isinstance(h, str) and h else "bank"


def khoa_ban(ho: str, van_tay: str) -> str:
    """Khoá `{họ}:{vân tay}` của bản ánh xạ (⛔ chỉ vân tay)."""
    return f"{HO_TEN_CU.get(ho, ho)}:{van_tay}"


def loi_tai_khoan_ma_tk(cot: list) -> str | None:
    """⭐ 4A1 · R1-02 (P1, KQ-451): A1-04 chặn Ở MỌI CỬA (đề xuất · LƯU/DUYỆT · thử): `Tài khoản` ⛔ nhận REGEX — CHỈ `CHON` (nguyên chuỗi cột Source);
    `Mã TK` CHỈ `TRICH` mẫu `TK_TU_SOURCE` từ CÙNG cột gốc với `Tài khoản`. Trả câu lỗi (⛔ giá trị ô) hoặc `None`."""
    ptu = [c for c in cot if isinstance(c, dict)]
    tk = next((c for c in ptu if c.get("ri") == "Tài khoản"), None)
    ma = next((c for c in ptu if c.get("ri") == "Mã TK"), None)
    if tk is not None and tk.get("phep") != "CHON":
        return f"`Tài khoản` chỉ được CHON nguyên chuỗi cột Source (A1-04) — ⛔ {tk.get('phep')}"
    if ma is not None:
        if ma.get("phep") != "TRICH" or ma.get("mau") != "TK_TU_SOURCE":
            return "`Mã TK` chỉ được TRICH mẫu TK_TU_SOURCE (A1-04)"
        if tk is not None and ma.get("goc") != tk.get("goc"):
            return "`Mã TK` phải trích từ CÙNG cột gốc với `Tài khoản` (A1-04)"
    return None


#: ⭐ 4A1 · R1 (orchestrator quyết 02/12): tiêu đề `bank` ≡ `cash` (đo SA) ⇒ máy luôn HOÀ ⇒ phân xử theo TÊN TỆP, ⛔ phân biệt hoa/thường:
#: `Cash Ledger` ⇒ cash · `Bank Transactions` ⇒ bank; ⛔ khớp (hoặc khớp CẢ HAI) ⇒ `None` ⇒ giữ `R-HO-02` (người chọn họ). CHỈ dùng khi hoà ĐÚNG bank/cash.
def ho_theo_ten_tep(ten: str) -> str | None:
    t = " ".join(re.sub(r"[_\-.]+", " ", (ten or "").casefold()).split())
    ca, ba = "cash ledger" in t, "bank transactions" in t
    return "cash" if ca and not ba else "bank" if ba and not ca else None

# ───────────────────────────── K2/K3 · nhận tệp ─────────────────────────────
#: Kết cục nhận MỘT tệp của lô.
KET_NHAN = ("RI_KHOP", "DA_DUYET", "KHUON_MOI", "DO")

# ───────────────────────────── K4 · lô ─────────────────────────────
#: Vai của một tệp trong `fls_lo_tep`: tệp người tải · RI do mã chuẩn hoá · đầu ra của lượt chạy.
VAI_TEP = ("goc", "ri", "ra")
#: Sự kiện lô (chỉ-thêm, theo thứ tự thời gian). `LOI` mang `buoc` + `luat`. `DOI_HO` (WO-431, làn C thêm 02/12) mang `{tep_id, ho_goi_y}`
#: và ⛔ phải TRẠNG THÁI của lô — trạng thái = sự kiện MỚI NHẤT ⛔ phải `DOI_HO` (`lo_repo.SU_KIEN_KHONG_DOI_TRANG_THAI`).
SU_KIEN_LO = ("TAO", "TAI_TEP", "CHO_DE_XUAT", "DE_XUAT_XONG", "DUYET", "CHO_CHAY", "CHAY", "XONG", "LOI", "DOI_HO")
#: Chế độ của Cloud Run Job `fls-staging-lo`.
BUOC_JOB = ("de_xuat", "chay")
#: Trần thân yêu cầu của tuyến tải tệp (byte) — CẢ cổng `/login` lẫn cửa (mặc định 1 MiB · 64 KiB giữ nguyên ở tuyến khác).
THAN_TOI_DA_TAI_TEP = 8 * 1024 * 1024

# ───────────────────────────── mã luật ĐỎ ─────────────────────────────
LUAT = {
    "R-ANHXA-01": "⛔ tìm ra hàng tiêu đề trong 10 hàng đầu",
    "R-ANHXA-02": "khuôn mới — chờ duyệt ánh xạ (⛔ ĐỎ, là CHỜ)",
    "R-ANHXA-03": "tiêu đề khác khuôn đã duyệt — nêu cột thiếu · thừa · đổi chỗ",
    "R-ANHXA-04": "lời gọi hay đầu ra mô hình mang giá trị ô tiền / số TK",
    "R-ANHXA-05": "Σ PS Nợ chuẩn hoá ≠ Σ mong tính từ tệp gốc",
    "R-ANHXA-06": "Σ PS Có chuẩn hoá ≠ Σ mong tính từ tệp gốc",
    "R-ANHXA-07": "số dòng chuẩn hoá + dòng rỗng ≠ số dòng gốc, hoặc dòng có tiền bị loại",
    "R-ANHXA-08": "ô ngày/số ngoài dạng đã duyệt, hoặc SD-5 gặp x = 0 — nêu cột + số ô (⛔ giá trị)",
    "R-ANHXA-09": "quy tắc dấu / phép ngoài danh mục",
}
