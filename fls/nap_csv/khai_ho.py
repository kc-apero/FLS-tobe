# -*- coding: utf-8 -*-
"""BẢN KHAI HỌ CSV + VÂN TAY TIÊU ĐỀ — **MỘT chỗ duy nhất** cho cả hệ *(`WO-407` · ISP v3.2.3 Step 1 · N0)*.

⭐ **DỮ LIỆU, ⛔ LOGIC.** Tệp này chỉ có phép gán hằng *(tuple · dict · chữ)*: ⛔ `def` · ⛔ `class` · ⛔ `if`/`for` · ⛔ gọi hàm ·
⛔ `import` ngoài `__future__` — bài `tests/nap_csv/test_csv_mau.py::test_khai_ho_chi_la_du_lieu_…` đọc cây AST để canh. Việc
*khớp* một hàng với vân tay *(`nhan_ho`)* nằm ở nơi dùng: `tools/ri_thang.py` *(R0)*, rồi `fls/nap_csv/soat.py` *(T1)*.

⭐ **Ai nhập từ đây.** `tools/ri_thang.py` *(vân tay `LUAT_NHAN` · `HO` · `KEY7` · cột cấm)* và `tools/sinh_lo_gia.py`
*(`TD_*` · số hàng đệm)* — trước `WO-407` mỗi nơi giữ MỘT bản. Bài `test_CHI_MOT_BAN_KHAI_HO_…` canh: `rt.LUAT_NHAN is
khai_ho.LUAT_NHAN` *(cùng MỘT đối tượng)* và ⛔ tệp nào khác trong `fls/` · `tools/` gán lại các tên dưới đây.
Quy ước tên khoá: `bank` *(L1 / dạng 7)* · `p100` *(= FPS = RI `PM_Unpivot`)* · `h1000` · `plt` — đúng khoá R0 đã dùng.

⭐ **Nguồn đo** — AP v3.2.3 §4.5.2.1, đo 30/11 bằng SA chỉ-đọc *(CHỈ tên cột + số đếm; ⛔ giá trị)*.
Đ4 — mỗi con số nói NÓ ĐẾM GÌ: **`rộng`** = số ô của hàng tiêu đề *(kể cả ô trống giữa)* · **`có tên`** = ô tiêu đề khác rỗng ·
**`hàng đệm`** = số hàng nằm TRÊN hàng tiêu đề khi xuất CSV của cả tab *(AP: "hàng tiêu đề" đếm từ 1 ⇒ hàng đệm = nó − 1)*.

    dạng           nguồn AS-IS                                  hàng tiêu đề   rộng · có tên   hàng đệm
    bank           RI › Transaction Mapping L1                       3          38 · 36            2
    bank_dang7     RI › Transaction Original · Ledger 112 · 111      2           7 · 7             1     (112: 8 · 8 · 111: 9 · 9 — chưa sinh mẫu)
    p100 (FPS)     RI › [Importrange]PM_Unpivot                      2          28 · 28            1     (PE 23 · 23 · PI 24 · 24)
    h1000          H1000 Ledger › 1.3 Ledger NIS/INT/COM + PIT      3          37 · 37            2     (mỗi tab)
    plt            Report I GL › P&L Report › CFA2 › MID 3 · GI/OMC  7          30 · 30            6

⚠ L1 có HAI tên trùng *(`Thời điểm bắt đầu/kết thúc sử dụng dịch vụ` ×2 · `MID I DoubleCheck LE` ×4)* và HAI ô trống giữa
*(vị trí 25–26)* ⇒ khi khớp vân tay thì khớp theo TẬP TÊN; khi đọc giá trị thì theo VỊ TRÍ *(AP §4.5.2.1 · T3)*.
⚠ `Email Address` NẰM TRONG 28 cột của FPS *(chính nó là cột cấm — tệp hợp lệ có nó; T2 bỏ nó và báo `đã bỏ 1 cột`)*.
`Email cấp quản lý/ liên quan PI` *(C8 chủ chốt 30/11)* ⛔ nằm trong 28 cột — chỉ có ở tab PI ⇒ là cột cấm THỨ HAI, ngoài khai.
"""
from __future__ import annotations

# ───────────────────────────── họ · dạng ─────────────────────────────
#: Bốn HỌ — cái chuỗi agent phân biệt. (`p100` = FPS; tên khoá giữ như `tools/ri_thang.py` từ R0.)
HO = ("bank", "p100", "h1000", "plt")
TEN_HO = {"bank": "Bank txns", "p100": "FPS (= P100 = PM_Unpivot)", "h1000": "H1000", "plt": "PLT"}
#: Năm DẠNG tệp hợp lệ: họ `bank` có HAI dạng (L1 38 cột · Transaction Original 7 cột).
DANG = ("bank", "bank_dang7", "p100", "h1000", "plt")
HO_CUA_DANG = {"bank": "bank", "bank_dang7": "bank", "p100": "p100", "h1000": "h1000", "plt": "plt"}

# ───────────────────────────── tiêu đề đã đo ─────────────────────────────
#: 7 cột lõi = cột 0–6 của L1; cũng là TOÀN BỘ tiêu đề dạng 7.
KEY7 = ("Ngày chứng từ", "Số chứng từ", "Diễn giải", "Đơn vị tiền tệ", "PS Nợ", "PS Có", "Tài khoản")
MID4 = ("MID I DoubleCheck LE",) * 4
#: `Transaction Mapping L1` — rộng 38 · có tên 36 (hai ô trống ở vị trí 25–26). Vị trí 0-based: KEY7 = 0–6 · 7 Loại giao dịch ·
#: 8–10 ID PELine/PILine · 11 Pháp nhân · 12–17 sáu ID · 18 HDCode · 19 CDT1 · 20 CDT* · 21 Status_Final · 22–23 bắt đầu/kết thúc dịch
#: vụ · 24 ID Payee · 25–26 TRỐNG · 27–28 bắt đầu/kết thúc (lần 2) · 29 Hóa đơn · 30 Khác · 31 Ghi chú · 32 LE · 33–36 MID×4 · 37 No.
TD_L1 = KEY7 + (
    "Loại giao dịch (Payment Type)", "ID PELine - Nội dung PE (Advance)", "ID PELine - Nội dung PE (Urgent)",
    "ID PILine - Nội dung PI", "Pháp nhân thanh toán", "ID PMSlip", "ID PMLine", "ID PESlip", "ID PELine",
    "ID PISlip", "ID PILine", "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Chủ dự toán *", "Status_Final",
    "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "Mã đối tác (ID Payee)", "", "",
    "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "File đính kèm: Hóa đơn",
    "File đính kèm: Khác", "Ghi chú (nếu có)", "LE") + MID4 + ("No",)
#: `1.3 Ledger NIS/INT/COM` · `PIT` — rộng 37 · có tên 37: cột 0–23 TRÙNG tên + thứ tự với 0–23 của L1, rồi 24 Hóa đơn · 25 Khác ·
#: 26 Ghi chú · 27–31 lặp (bắt đầu · kết thúc · Hóa đơn · Khác · Ghi chú) · 32 LE · 33–36 MID×4. ⇒ H1000 = dạng L1 BỎ `ID Payee`
#: (vị trí 24) · hai ô trống (25–26) · cột `No`: dùng lại bộ đọc L1 với bản khai bỏ cột ấy (AP §4.5.2.4), ⛔ adapter mới từ đầu.
TD_H1000 = TD_L1[:24] + (
    "File đính kèm: Hóa đơn", "File đính kèm: Khác", "Ghi chú (nếu có)",
    "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ",
    "File đính kèm: Hóa đơn", "File đính kèm: Khác", "Ghi chú (nếu có)", "LE") + MID4
#: `[Importrange]PM_Unpivot` — rộng 28 · có tên 28. `Email Address` (vị trí 1) là cột CẤM nhưng NẰM TRONG khai.
TD_PM = (
    "Timestamp", "Email Address", "Loại giao dịch (Payment Type)", "ID PELine - Nội dung PE (Advance)",
    "ID PELine - Nội dung PE (Urgent)", "ID PILine - Nội dung PI", "Pháp nhân thanh toán",
    "Nội dung giao dịch nhập khi lập lệnh ở bank", "Đơn vị tiền tệ (Currency)",
    "Tổng số tiền thanh toán (Transaction Amount)", "Ngân hàng", "Chi nhánh", "Số tài khoản", "Tên tài khoản",
    "Ghi chú (nếu có)", "ID PMSlip", "ID PMLine", "ID PESlip", "ID PELine", "ID PISlip", "ID PILine",
    "Budget Code (HDCode)", "Chủ dự toán (CDT1)", "Chủ dự toán *", "Status_Final", "Reference number", "Status_Log",
    "Check trùng ID PMLine")
#: PLT (tab đã tính `MID 3`; chủ tải — C5 30/11) — rộng 30 · có tên 30: 18 cột chung + 12 cột phân bổ (6 pháp nhân × PE/PM).
TD_PLT = (
    "Số chứng từ", "Diễn giải", "Tài khoản", "Budget Code (HDCode)", "Chủ dự toán CFA1 (CDT1)",
    "Thời điểm bắt đầu sử dụng dịch vụ", "Thời điểm kết thúc sử dụng dịch vụ", "Mã đối tác (ID Payee)",
    "File đính kèm: Hóa đơn", "File đính kèm: Khác", "LE", "No Transactions Per Vendor", "ITL ID",
    "Đơn vị tiền tệ", "PE Amount", "PM Amount", "PE Cash Date", "PM Cash Date",
    "CVL PE", "CVL PM", "COR PE", "COR PM", "SHQ1 PE", "SHQ1 PM", "CSM PE", "CSM PM", "CAH PE", "CAH PM", "ASA PE", "ASA PM")
TIEU_DE_DANG = {"bank": TD_L1, "bank_dang7": KEY7, "p100": TD_PM, "h1000": TD_H1000, "plt": TD_PLT}

#: Số hàng ĐỆM phía trên hàng tiêu đề khi xuất CSV cả tab (AP §4.5.2.1: L1 2 hàng · H1000 2 · PLT 6 · FPS 1 · dạng 7 1).
SO_HANG_TREN = {"bank": 2, "bank_dang7": 1, "p100": 1, "h1000": 2, "plt": 6}
#: (rộng, có tên) — SỐ ĐO của AP §4.5.2.1, gõ ĐỘC LẬP với các danh sách trên: bài so hai chỗ + so với chữ của AP/ISP.
RONG_CO_TEN = {"bank": (38, 36), "bank_dang7": (7, 7), "p100": (28, 28), "h1000": (37, 37), "plt": (30, 30)}

# ───────────────────────────── cột cấm ─────────────────────────────
#: Cột CẤM vào kho (`PM_COT_RIENG_TU` + C8 chủ chốt 30/11). Khớp theo tên đã chuẩn hoá; luật "MỌI tên bắt đầu `email`" ở nơi dùng.
COT_CAM_CHINH = ("Email Address", "Email cấp quản lý/ liên quan PI")

# ───────────────────────────── VÂN TAY TIÊU ĐỀ ─────────────────────────────
#: (mã luật, họ, tên PHẢI CÓ, tên PHẢI KHÔNG). Nhận họ = tập tên cột của MỘT hàng trong 10 hàng đầu.
#: Nhiều luật khớp ⇒ luật có NHIỀU tên phải-có nhất thắng; bằng nhau mà khác họ ⇒ `R-NHAN-HO-02` (⛔ đoán).
#: `NH-05` = dạng 7 cột (⇒ họ `bank`): chỉ KEY7, và ⛔ có tên nào của họ khác.
LUAT_NHAN = (
    ("NH-01", "bank", KEY7 + ("ID PMLine", "Mã đối tác (ID Payee)"), ()),
    ("NH-02", "p100", ("Timestamp", "ID PMSlip", "ID PMLine", "Reference number", "Status_Final",
                       "Tổng số tiền thanh toán (Transaction Amount)", "Đơn vị tiền tệ (Currency)"), ()),
    ("NH-03", "h1000", KEY7 + ("ID PMLine", "Budget Code (HDCode)", "LE"), ("Mã đối tác (ID Payee)",)),
    ("NH-04", "plt", ("No Transactions Per Vendor", "PE Amount", "PM Amount", "ITL ID"), ()),
    ("NH-05", "bank", KEY7, ("ID PMLine", "Budget Code (HDCode)", "Timestamp", "No Transactions Per Vendor")),
)
