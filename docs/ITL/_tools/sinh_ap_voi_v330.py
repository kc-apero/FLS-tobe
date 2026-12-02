#!/usr/bin/env python3
"""Sinh AP Voi FLS v3.3.0 — v3.2.3 (ĐÓNG BĂNG) + Part 7 · MAP · Mapping ITL (`WO-447`, chủ 02/12).

Lời chủ 02/12 (nguyên văn, qua orchestrator): *"Vẽ VOI mapping ITL — 7.1.1. Các loại giao dịch, các workflow (scan -> output các KR
đã map), quy tắc cũ và mỡi (theo tháng), input & output, các giá trị trước và sau khi map. Thống kê tổng số lượng giao dịch đã mapping
và training, agents đang chưa mapping được những loại giao dịch nào và tại sao?"*

Cách làm *(apr-build-ap §A.14 · §A.16 — như v3.2.3)*: đọc NGUYÊN v3.2.3 đã đóng băng; CHÈN Part 7 ĐÚNG ở ranh giới (sau đơn vị cuối của
Part 5, trước `</main>`) ⇒ ⛔ đơn vị cũ nào đổi thân, trừ hai đơn vị MÁY sinh lại (bảng đếm §1.4.1 + chỉ mục còn nợ §1.4.2).
Mọi đơn vị mới `review` (tác giả ⛔ tự ký `approved`).

SỐ: mọi số của Part 7 hoặc (a) TÍNH ở đây từ `docs/ITL/_tools/voi_so_luong.json` (ảnh đóng băng 26/08, sinh bởi `tools/do_voi_so_luong.py`)
— in ra khi chạy để soát; hoặc (b) chép từ tệp:dòng nêu ngay cạnh. Số khai THỦ ở `MONG_SO` (Đ5): JSON đổi ⇒ ĐỎ, buộc soát lại câu chữ.
⛔ Giá trị dữ liệu thật: chỉ TÊN CỘT · SỐ ĐẾM · MÃ CẤU HÌNH (HD mặc định, VD0, SHQ2…). Ví dụ dòng = TỔNG HỢP, ghi rõ.

Lệch cổng có tên: `toc-tree-check` (apr-build-ap) đòi Part liền 1..n và ≤ 5 Part — Part 7 theo số chủ gọi (§7.1.1) ⇒ cổng ấy ĐỎ
(GIẢ ĐỊNH phương án A, đã hỏi orchestrator 02/12). `kiem_tai_lieu.py` của repo ⛔ soi cây.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sinh_ap_voi_v322 as P  # noqa: E402  (helpers; import ⛔ ghi tệp)

bang, ul, ctl, thay, APC = P.bang, P.ul, P.ctl, P.thay, P.APC
GOC = P.GOC
TRUOC = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html"   # ĐÓNG BĂNG, chỉ ĐỌC
RA = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.3.0_Mapping-ITL_2026-12-02.html"
VSL = GOC / "docs/ITL/_tools/voi_so_luong.json"
NGAY = "2026-12-02"
DE = P.DE
QUYET = P.QUYET
BAC = P.BAC

MONG_DOI = {"s1-4-1", "s1-4-2", "s5-5"}          # bảng đếm trạng thái + chỉ mục còn nợ — MÁY sinh lại
MAY_SINH = {"s1-4-1", "s1-4-2"}
# Đơn vị CUỐI của v3.2.3 (§5.5) có thân chạy tới hết tệp (gồm `</main>` + ap-toc.js) ⇒ chèn Part 7 sau nó làm thân ấy MẤT đuôi
# `</main><script…>` — ⛔ đổi chữ. Bộ sinh CHỨNG MINH điều đó (thân mới = thân cũ bỏ đuôi từ `</main>`) rồi mới ghi lại băm, giữ `approved` + ngày.
RANH = {"s5-5"}


def H(tag: str, id_: str, so: str, ten: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return (f'<{tag}{c} id="{id_}" data-st="review" data-st-on="{NGAY}" data-st-hash="TBD">'
            f'§{so} {ten}</{tag}>\n')


def n(x: int) -> str:
    return f"{x:,}".replace(",", ".")


def pct(a: int, b: int) -> str:
    return (f"{100 * a / b:.1f}".replace(".", ",") + "%") if b else "— (mẫu số 0)"


# ═══════════════════════════════ SỐ từ voi_so_luong.json ═══════════════════════════════
D = json.loads(VSL.read_text(encoding="utf-8"))
TK, KK, T, BT = D["theo_ky"], D["khoi_theo_ky"], D["tong"], D["bank_tong"]
THANG = sorted(TK)


def tap(k: str) -> str:
    return "HỌC" if "2024-10" <= k <= "2025-09" else ("GIỮ" if "2025-10" <= k <= "2025-12" else "THÊM")


TAP = ["HỌC", "GIỮ", "THÊM"]
AG = {t: {x: 0 for x in ("ky", "co", "map_now", "map_fls", "day_nguoi", "o_go_that", "o_mac_dinh")} for t in TAP}
for k, v in TK.items():
    a = AG[tap(k)]
    a["ky"] += 1
    for x in ("co", "map_now", "map_fls", "day_nguoi", "o_go_that", "o_mac_dinh"):
        a[x] += v.get(x) or 0
KHOI = ["hd", "pay_type", "cdt1", "svc_start", "svc_end", "id_payee", "invoice"]
KH = {b: {t: [0, 0] for t in TAP + ["Σ"]} for b in KHOI}
for k, v in KK.items():
    for b, (g, m) in v.items():
        for t in (tap(k), "Σ"):
            KH[b][t][0] += g
            KH[b][t][1] += m
HINH = BT["dong_theo_hinh"]

# Đ5 — khai TRƯỚC: JSON đổi ⇒ ĐỎ (câu chữ ở dưới dựa trên các số này)
MONG_SO = {
    "co": 9967, "map_now": 3341, "map_fls": 2700, "day_nguoi": 654, "go": 30756, "md": 22290, "parity": (69510, 69510),
    "dong_bank": 9992, "bank_khong_ky": 147, "hinh": {"A": 2272, "B": 29, "C": 400, "D": 27, "E": 199, "F": 428},
    "HỌC": (12, 4020, 10635, 8825), "GIỮ": (3, 1530, 4330, 3663), "THÊM": (8, 4417, 15791, 9802),
    "o_trong": 112, "o_de": 13, "ky_dat": 5,
}


def soat_so() -> list[str]:
    loi = []
    do = {"co": T["co"], "map_now": T["map_now"], "map_fls": T["map_fls"], "day_nguoi": T["day_nguoi"], "go": T["o_go_that"],
          "md": T["o_mac_dinh"], "parity": (T["o_parity_khop"], T["o_parity"]), "dong_bank": BT["dong_bank"],
          "bank_khong_ky": BT["bank_khong_ky"], "hinh": HINH, "o_trong": T["o_trong"], "o_de": T["o_de"],
          "ky_dat": D["dat_hd1"]["so_ky_dat"]}
    for t in TAP:
        do[t] = (AG[t]["ky"], AG[t]["co"], AG[t]["o_go_that"], AG[t]["o_mac_dinh"])
    for k, v in MONG_SO.items():
        if do[k] != v:
            loi.append(f"{k}: mong {v} · đo {do[k]}")
    if sum(KH[b]["Σ"][0] for b in KHOI) != T["o_go_that"] or sum(KH[b]["Σ"][1] for b in KHOI) != T["o_mac_dinh"]:
        loi.append("Σ khối × tháng ≠ tổng ô gõ / mặc định")
    if sum(AG[t]["co"] for t in TAP) != T["co"]:
        loi.append("Σ ba tập ≠ dòng sổ")
    return loi


G, M_ = T["o_go_that"], T["o_mac_dinh"]
NGUON_VSL = "<code>docs/ITL/_tools/voi_so_luong.json</code> (ảnh đóng băng 26/08 · <code>tools/do_voi_so_luong.py:640–656</code> định nghĩa phép đếm)"
FPM = "<code>FLS-Process-PM-den-ITL.md</code>"
BAR = "<code>BON_AGENT_RULES_2026-12-02.md</code>"
CHO = '<span class="badge tbd">CHỜ KT</span>'
DO_ = '<span class="badge built">ĐO</span>'
GT = '<span class="badge partial">GIẢ THUYẾT</span>'

# ═══════════════════════════════ §7.1 ═══════════════════════════════
SEP = "<!-- " + "═" * 70 + " -->"
P7 = ('\n<h2 class="part-divider">Part 7 — MAP · Mapping ITL</h2>\n' + SEP + "\n"
      + H("h2", "v330-1", "7.1", "SI: Voi mapping ITL — loại giao dịch, luồng, quy tắc, giá trị và thống kê " + DE, "part") + SEP + "\n" + """
<blockquote><i>“Vẽ VOI mapping ITL — 7.1.1. Các loại giao dịch, các workflow (scan -&gt; output các KR đã map), quy tắc cũ và mỡi (theo tháng),
input &amp; output, các giá trị trước và sau khi map. Thống kê tổng số lượng giao dịch đã mapping và training, agents đang chưa mapping được
những loại giao dịch nào và tại sao?”</i> — chủ, 2026-12-02 (qua orchestrator, <code>WO-447</code>).</blockquote>
<p>Part 7 gom mọi thứ AP đã đo về <b>mapping</b> — chép số từ Part 2 · §4.3 · §4.5.3 · §5.3.3 và từ các tệp đo trong repo — vào <b>một</b> voi,
đặt cạnh <b>đích</b> bốn agent mới (<code>BON_AGENT_RULES_2026-12-02.md</code>, chủ duyệt 02/12).</p>
""" + ul(
    "<b>Part 6 để trống</b> — số Part theo đúng số chủ gọi (§7.1.1); GIẢ ĐỊNH phương án A đã hỏi orchestrator 02/12.",
    "<b>KR</b> = KeyResult. <code>ERD-P100-Ledger.md:95</code> <code>KR ||--o{ BGC</code> (một KR có nhiều Budget Code) · <code>:169</code> cây HD 3 cấp · "
    "<code>:172</code> KR = KeyResult. Sổ ITL AS-IS ghi <b>Budget Code (HDCode)</b> ở khối 1; <i>“KR đã map”</i> trong Part 7 = dòng có Budget Code hiệu lực "
    "khác mặc định. [Inference] KR suy từ HD qua cây <code>BGC</code> — chưa có phép đo KR riêng.",
    "Nhãn số: <b>dòng</b> = dòng giao dịch · <b>ô</b> = ô Final của 7 khối · <b>kỳ</b> = tháng. Ba tập tháng theo QC-3: "
    "<b>HỌC</b> 10/2024–09/2025 · <b>GIỮ</b> riêng 10–12/2025 · <b>THÊM</b> 01–08/2026 (ảnh 26/08 có tới 2026-08; tập THÊM là GIẢ ĐỊNH của <code>WO-443</code> §4).",
    "Trạng thái: " + DO_ + " số có trong repo · " + GT + " chưa đo · " + CHO + " đang đo ở <code>WO-443</code> (KT1 bank/PM · KT2 PLT · KT3 H1000, hạn 09:45 UTC).",
))

# ═══════════════════════════════ §7.1.1 ═══════════════════════════════
S11 = H("h3", "v330-1-1", "7.1.1", "SI: sáu câu của chủ — trả lời ở đâu") + """
<p>Sáu ý của chủ, xếp vào năm mục con (ý 2 và ý 4 chung một bảng: mỗi bước của luồng nói luôn vào · ra của nó).</p>
""" + bang([6, 34, 22, 38], [
    ["1", "Các loại giao dịch", "§7.1.1.1", "5 nhóm · 14 loại lá; số dòng đo cho 10 loại, 4 loại " + CHO],
    ["2 · 4", "Workflow scan → KR đã map · input &amp; output", "§7.1.1.2", "Figure 7.1.1.2 (AS-IS ↔ TO-BE, 5 tầng) + bảng vào · ra từng hộp"],
    ["3", "Quy tắc cũ và mới — theo tháng", "§7.1.1.3", "công thức AS-IS ↔ rule R1–R4; ô gõ / mặc định theo 23 tháng × 3 tập QC-3"],
    ["5", "Giá trị trước và sau khi map", "§7.1.1.4", "5 ca chuyển giá trị ở mức cột + phân bố mặc định 7 khối"],
    ["6", "Thống kê · chưa map được loại nào và tại sao", "§7.1.1.5", "tổng đã map / training / ghép chắc; 9 lý do, mỗi lý do có số + tệp:dòng"],
], ["ý", "câu chủ", "mục", "trả lời gồm"])

# ── §7.1.1.1 loại giao dịch ──
S111 = H("h4", "v330-1-1-1", "7.1.1.1", "SI: các loại giao dịch — năm nhóm") + """
<p>Năm nhóm chia theo <b>đường nhãn đi tới</b> (có lệnh PM · mồ côi · ⛔ qua lệnh · H1000 · PLT), ⛔ theo số. Mỗi lá: dấu hiệu nhận ra · số đo (đếm gì, nguồn) · nhãn ra · agent TO-BE.</p>
""" + bang([17, 25, 30, 13, 15], [
    ["① <b>Bank tiền RA có lệnh PM</b> — khoá <code>Số CT</code> ↔ <code>PM_Unpivot!Z</code> (<code>Reference number</code>) · hình ghép A–F"],
    ["A · B · C — tự ghép", "A 1×1 · B 1×N · C N×1; Σ tiền khớp trong dung sai",
     f"ảnh 26/08 (dòng bank): A {n(HINH['A'])} · B {n(HINH['B'])} · C {n(HINH['C'])} = <b>{n(HINH['A'] + HINH['B'] + HINH['C'])}</b> — {NGUON_VSL} <code>bank_tong</code>. "
     f"Staging 30/11: A 2.438 · B 30 · C 404 ({BAR}:62)", "HD · Loại GD · CDT1 · PE/PI · Payee từ lệnh", "A2 (R2.1–R2.8) " + DO_],
    ["D · E · F — để A3 / người", "D N×M · E khác tiền tệ · F Σ lệch",
     f"ảnh 26/08: D {n(HINH['D'])} · E {n(HINH['E'])} · F {n(HINH['F'])} = <b>{n(HINH['D'] + HINH['E'] + HINH['F'])}</b>. Staging 30/11: D 27 · E 201 · F 438",
     "hàng chờ có lý do", "A3 (R3.4) " + GT],
    ["② <b>Bank tiền RA mồ côi</b> — ⛔ tìm được lệnh theo Số CT"],
    ["mã PM nằm trong Diễn giải", "chuỗi dạng mã PM trong Diễn giải",
     "77 đề xuất ghép · 56 xung đột · 60 mã ⛔ tồn tại (dòng) — <code>Ket-qua-US-KT-037…md:20–22</code>; 136 dòng đã ghép mà Diễn giải ghi mã khác (<code>:23</code>)",
     "như ①, sau khi ghép", "A3 (R3.1) " + DO_],
    ["chi lương · PIT · bảo hiểm", "tiền RA khớp Σ H1000 cùng tháng × loại", "chưa đo", "HD · CDT1 theo phân bổ H1000", "A3 (R3.10) " + CHO + " KT3"],
    ["chi nền tảng (PLT)", "đặc trưng Source · từ khoá · số tiền ≈ <code>PM Amount</code>", "chưa đo", "vendor · network ⇒ HD · CDT1 theo RATE", "A3 (R3.7–R3.8) " + CHO + " KT2"],
    ["còn lại — chưa phân loại", "dòng RA ⛔ lệnh ngoài ba loại trên",
     f"tổng mồ côi RA <b>4.940</b> dòng / 9.767 dòng đọc live (<code>{FPM[6:-7]}:664</code>); chia theo loại: chưa đo", "người gõ (AS-IS)", "A3 (R3.3) " + CHO + " KT1"],
    ["③ <b>Dòng ⛔ qua lệnh</b> — 5 loại kế toán tự ghi ở <code>Check list mapping</code> (UC-KT-04)"],
    ["tiền VÀO (thu tiền · lãi · doanh thu nền tảng · điều chuyển vào)", "chiều Nợ · ⛔ lệnh",
     f"<b>1.493</b> dòng ⛔ ghép + 210 dòng ghép được (<code>{FPM[6:-7]}:666</code>); chia 5 loại: chưa đo", "Loại GD / HD theo mẫu", "A3 (R3.2) " + CHO + " KT1"],
    ["tiền RA ⛔ lệnh (phí bank · điều chuyển ra)", "chiều Có · mẫu Diễn giải",
     "nằm trong 4.940 dòng của ②; tách riêng: chưa đo. [Inference] phí bank và điều chuyển nội bộ có chiều RA nên ⛔ thuộc trọn nhóm “VÀO”", "Loại GD / HD theo mẫu", "A3 (R3.2) " + CHO + " KT1"],
    ["④ <b>H1000</b> — sổ <code>H1000 Ledger (APERO-HR Allocate HD_FS1)</code>, dòng mang sẵn HD · CDT1 · LE"],
    ["NIS / INT / COM", "tab <code>1.3 Ledger NIS/INT/COM &lt;năm&gt;</code>, 37 cột, tiêu đề hàng 3",
     "2025: <b>7.585</b> dòng (<code>AP32_luong_co_ban.md:33</code>, khuôn <code>hr_ledger_2025</code>, đo 19/11); 19 tab <code>NIS#</code> + 19 <code>INT#</code> (" + BAR + ":66)",
     "đi thẳng ITL file 2/2 (⛔ ghép PM)", "A2 (R2.10–R2.12) " + DO_],
    ["PIT", "tab <code>1.3 Ledger PIT &lt;năm&gt;</code>", "2025: <b>2.520</b> dòng (<code>AP32_luong_co_ban.md:33</code>); 9 tab <code>PIT#</code>", "như trên", "A2 (R2.10–R2.12) " + DO_],
    ["⑤ <b>PLT</b> — sổ <code>Report I General Ledger | P&amp;L Report</code> › <code>CFA2 | MID 3 | {GI · OMC · SC · PS} Platform Data Ledger</code>"],
    ["GI · OMC · SC · PS", "mỗi tab MID 3 một Budget Code: <code>GI | Gross Inflow</code> · <code>OMC | Online Marketing Cost</code> · <code>SC | Server Cost</code> · <code>PS | Profit Share</code>",
     "số dòng từng tab: " + CHO + " KT2 (KT2 tự báo giữa chặng — chưa đối chiếu)", "HD theo tab; CDT1 theo RATE vendor-tháng", "A2 (R2.13–R2.15) + A3 (R3.7–R3.9) " + CHO],
    ["API", "nhóm chủ gọi; ⛔ tab MID 3 riêng", "<code>API Ledger</code> <b>0</b> dòng trên 7.883 dòng GL (KT2 tự báo, chưa đối chiếu) — Đ3: tập rỗng là KẾT QUẢ", "chưa có", "câu chủ (b) " + BAR + ":23"],
], ["loại", "nhận ra bằng", "số đo — đếm gì · nguồn", "nhãn ra", "agent TO-BE"]) + ul(
    "14 lá trong 5 nhóm (≤ 5 mỗi nhóm). <b>Đã có số dòng</b>: 10 lá (gồm 2 lá chỉ có tổng của nhóm). <b>Chưa đo</b>: chia 4.940 dòng mồ côi và 1.493 dòng VÀO theo loại; số dòng PLT từng tab.",
    "Bốn mẫu số khác nhau (Đ4): 9.992 dòng bank của ảnh 26/08 · 9.767 dòng đọc live trong FPM §7.6 · 9.808 dòng có Số CT trong US-KT-037 · 9.967 dòng sổ <code>ITL Ledge</code>. ⛔ cộng chéo giữa các nguồn.",
)

# ── §7.1.1.2 workflow ──
SVG = """<svg viewBox="0 0 1120 470" width="100%" role="img" aria-label="luồng mapping AS-IS và TO-BE">
<defs><marker id="m7a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#111827"/></marker>
<marker id="m7r" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#dc2626"/></marker></defs>
<text x="335" y="22" font-size="13" font-weight="700" text-anchor="middle" fill="#b14a23">AS-IS · chuỗi công thức sheet</text>
<text x="865" y="22" font-size="13" font-weight="700" text-anchor="middle" fill="#b14a23">TO-BE · bốn agent (R1–R4) PROPOSED</text>
"""
TANG = [
    ("① VÀO", ("P100 · Bank Transactions / Cash Ledger", "sao kê ngân hàng · sổ quỹ (sheet)"),
     ("TỆP GỐC: bank · cash · FPS (PE/PI/PM/PC)", "· H1000 · PLT — kế toán tải lên")),
    ("② CHUẨN", ("1.2 Ledger 112 · 1.1 Ledger 111 → Transaction Original", "FILTER · SORT · QUERY (bỏ dòng ⛔ ngày)"),
     ("A1 · RI CHUẨN (R1.1–R1.9)", "bảng 7 cột + sổ lệnh · đếm dòng bỏ · Σ khớp")),
    ("③ GHÉP", ("Transaction Mapping L1 (38 cột)", "VLOOKUP Số CT → PM_Unpivot!Z · dòng đầu"),
     ("A2 · ITL RAW (R2.1–R2.15)", "bank↔PM hình A–F · H1000 thẳng · PLT qua ITL ID")),
    ("④ MỒ CÔI", ("ITL Ledge R–AT · người gõ Manual", "“Input here” ⇒ mặc định cứng của khối"),
     ("A3 · RULE → ĐỀ XUẤT → NGƯỜI (R3.1–R3.11)", "rule bật khi QC-1 = 100% tháng giữ riêng")),
    ("⑤ KR ĐÃ MAP", ("Final = f(Classifying, MID) × 7 khối", "→ ALLOCATE AU–AW → báo cáo"),
     ("A4 · SOÁT 2 VÒNG (R4.1–R4.10)", "→ ITL ADJUST (KR · 7 khối) + CCR daily")),
]
for i, (nhan, a, b) in enumerate(TANG):
    y = 40 + i * 86
    SVG += (f'<text x="14" y="{y + 32}" font-size="11.5" font-weight="700" fill="#374151">{nhan}</text>\n'
            f'<rect x="120" y="{y}" width="430" height="58" rx="6" fill="#f5f4f1" stroke="#111827" stroke-width="1.2"/>\n'
            f'<text x="335" y="{y + 24}" font-size="12.5" font-weight="600" text-anchor="middle" fill="#111827">{a[0]}</text>\n'
            f'<text x="335" y="{y + 43}" font-size="11.5" text-anchor="middle" fill="#374151">{a[1]}</text>\n'
            f'<rect x="650" y="{y}" width="430" height="58" rx="6" fill="#fef3e8" stroke="#dc2626" stroke-width="1.6"/>\n'
            f'<text x="865" y="{y + 24}" font-size="12.5" font-weight="600" text-anchor="middle" fill="#dc2626">{b[0]}</text>\n'
            f'<text x="865" y="{y + 43}" font-size="11.5" text-anchor="middle" fill="#374151">{b[1]}</text>\n'
            f'<line x1="552" y1="{y + 29}" x2="646" y2="{y + 29}" stroke="#dc2626" stroke-width="1.4" stroke-dasharray="5 4" marker-end="url(#m7r)"/>\n'
            f'<text x="599" y="{y + 22}" font-size="10" text-anchor="middle" fill="#dc2626">thay bằng</text>\n')
    if i < len(TANG) - 1:
        SVG += (f'<line x1="335" y1="{y + 58}" x2="335" y2="{y + 84}" stroke="#111827" stroke-width="1.4" marker-end="url(#m7a)"/>\n'
                f'<line x1="865" y1="{y + 58}" x2="865" y2="{y + 84}" stroke="#dc2626" stroke-width="1.4" marker-end="url(#m7r)"/>\n')
SVG += '<text x="560" y="464" font-size="11" text-anchor="middle" fill="#6b7280">ĐEN = AS-IS (đang chạy) · ĐỎ = mới ở TO-BE, chưa dựng · mũi tên thẳng giữa tầng kề hoặc trong một tầng</text>\n</svg>'

S112 = H("h4", "v330-1-1-2", "7.1.1.2", "SI: workflow scan → KR đã map, vào và ra từng bước") + (
    '<p class="fig-cap"><strong>Figure 7.1.1.2</strong> — <strong>SI:</strong> năm tầng của mapping, AS-IS (trái) và bốn agent TO-BE (phải).</p>\n'
    '<ul class="fig-notes">'
    "<li>Tầng chia theo SỰ THẬT của dữ liệu: vào → chuẩn → ghép → mồ côi → KR đã map. Mỗi tầng một hộp mỗi bên; 10 hộp · 8 mũi tên dọc · 5 mũi tên ngang · 0 mũi tên chéo.</li>"
    "<li>Công thức AS-IS: <code>" + FPM[6:-7] + "</code> chặng 3 · 6 · 7 · §6.3 · §7.1. Rule TO-BE: <code>BON_AGENT_RULES_2026-12-02.md</code> §3–§6.</li>"
    "<li>H1000 và PLT đi tầng ③ thẳng (⛔ ghép PM) — R2.11 · R2.14; phần mồ côi của chúng (bank lương · bank nền tảng) rơi xuống tầng ④ (R3.7 · R3.10).</li></ul>\n"
    + SVG + "\n") + """
<p><b>Vào · ra từng hộp</b> (bảng soát cạnh: mỗi mũi tên của hình là một dòng “ra” khớp một dòng “vào” của tầng dưới):</p>
""" + bang([13, 22, 22, 25, 18], [
    ["AS-IS — chuỗi công thức (đang chạy)"],
    ["① → ③", "sao kê 112 · 111; <code>PM_Unpivot</code> 28 cột (khoá cột Z)", "<code>Transaction Mapping L1</code> 38 cột: khoá 7 cột + 15 cột H…V lấy từ PM",
     "<code>112!A3 = FILTER(SORT({BT!A,F,B:E,G},1,TRUE),…)</code> · <code>A5 = SORT(TO!A3:G,1,1)</code> · VLOOKUP dòng đầu", f"{FPM}:181–198 chặng 2 · chặng 3 · 6 · 7"],
    ["④ → ⑤", "L1 cột canon (I…) + người gõ T", "<code>ITL Ledge</code> S Classifying · T Manual · U MID · V Final × 7 khối → ALLOCATE",
     "<code>S = iferror(I, \"Need to manual input\")</code> · <code>U = if(T=\"Input here\", &lt;mặc định&gt;, T)</code> · <code>V = if(S lỗi/rỗng, U, S)</code>", f"{FPM}:528–545 §6.3"],
    ["TO-BE — bốn agent " + DE],
    ["A1 · RI CHUẨN", "mọi tệp gốc", "bảng tương đương <code>Transaction Original</code> 7 cột + sổ PE/PI/PM/PC + H1000 + PLT (một màn lưới)",
     "R1.1–R1.9: nhận họ · Số CT ← <code>Reference number</code> · TK từ Source · bỏ dòng ⛔ ngày NHƯNG đếm · Σ khớp dung sai 0", BAR + " §3"],
    ["A2 · ITL RAW", "bảng của A1", "L1 (38 cột khuôn canon) = ITL raw bank; ITL file 2/2 H1000; ITL raw PLT",
     "R2.1–R2.15: khoá Số CT ↔ PM; mã dùng lại ⇒ hàng chờ (khác AS-IS); khoá dòng = khoá ghép; hình A·B·C tự ghép", BAR + " §4"],
    ["A3 · RULE", "dòng mồ côi + hình D·E·F của A2", "7 khối Final đề xuất, mỗi ô kèm rule / lý do / độ tin; phần còn lại ⇒ hàng chờ người",
     "R3.1–R3.11; rule bật chỉ khi khớp 100% Final AS-IS ở tháng GIỮ riêng (QC-1); mặc định ⛔ làm nhãn (R3.5)", BAR + " §5"],
    ["A4 · SOÁT", "L1 + Final + lớp sửa", "<code>ITL_ADJUST</code> (A–R + 7 khối × Classifying/Manual/MID/Final) + CCR daily",
     "R4.1–R4.10 bằng mã; V1 mô hình KHÁC giải thích + đề xuất sửa; V2 soát lại dòng vừa sửa", BAR + " §6"],
], ["hộp", "vào", "ra", "phép / rule", "nguồn"]) + ul(
    "Vào · ra theo <b>loại giao dịch</b> (nhóm ① – ⑤ của §7.1.1.1): ① đi A1 → A2 (tự ghép) → A4; ② và ③ đi A1 → A2 (⛔ ghép được) → A3 → A4; ④ H1000 đi A1 → A2 (đọc thẳng) → A4, "
    "phần bank lương của nó qua A3 (R3.10); ⑤ PLT đi A1 → A2 (dựng từ <code>Source (Looker)</code> + <code>Vendor &amp; Network Mapping</code>, MID 3 chỉ là đáp án — R2.14) → A3 (R3.7) → A4 (R4.8 · R4.9).",
    "Agent đang bị thay (<code>fls/agent/skill/A1_RI · A2_PR_MAP · A3_SI_ITL · A4_AUDITOR</code>, mỗi skill 5 tệp): đo 02/12 — A1 · A2.01–03 · A3 <code>loai: lam</code> chép số của công cụ; chỉ A2.04 đọc nội dung "
    "(<code>docs/ITL/01_Orchestrator/isp-3.1/TIEN_DO.md:317</code>).",
)

# ── §7.1.1.3 quy tắc cũ ↔ mới theo tháng ──
MO = ["hd", "pay_type", "cdt1", "svc_start", "svc_end", "id_payee", "invoice"]
TEN = {"hd": "1 · HD (Budget Code)", "pay_type": "2 · Loại GD", "cdt1": "3 · CDT1", "svc_start": "4 · Kỳ DV bắt đầu", "svc_end": "5 · Kỳ DV kết thúc",
       "id_payee": "6 · ID Payee", "invoice": "7 · Hoá đơn"}
L1COT = {"hd": "18 <code>Budget Code (HDCode)</code>", "pay_type": "7 <code>Loại giao dịch</code>", "cdt1": "19 <code>Chủ dự toán (CDT1)</code>",
         "svc_start": "22 (và 27) <code>Thời điểm bắt đầu…</code>", "svc_end": "23 (và 28) <code>Thời điểm kết thúc…</code>", "id_payee": "24 <code>Mã đối tác (ID Payee)</code>",
         "invoice": "29 <code>File đính kèm: Hóa đơn</code>"}
MD = {"hd": "<code>OGA | GAC - Other</code>", "pay_type": "<code>Thanh toán (Regular)</code>", "cdt1": "<code>SHQ2 | Headquarters2</code>",
      "svc_start": "suy từ ngày CT", "svc_end": "suy từ ngày CT", "id_payee": "<code>VD0</code>", "invoice": "<code>Nợ hoá đơn</code>"}
FPM62 = {"hd": "297", "pay_type": "179", "cdt1": "1.210", "svc_start": "22", "svc_end": "22", "id_payee": "1.624", "invoice": "3.489"}


def _g(b: str, t: str) -> str:
    g, m = KH[b][t]
    return f"{n(g)} · {n(m)}"


hang_khoi = []
for nhom, ks in (("định danh khoản chi — HD · Loại GD · CDT1", ["hd", "pay_type", "cdt1"]),
                 ("kỳ dịch vụ — bắt đầu · kết thúc (⛔ mặc định cứng, GAP-ORA-06)", ["svc_start", "svc_end"]),
                 ("đối tác và chứng từ — ID Payee · Hoá đơn", ["id_payee", "invoice"])):
    hang_khoi.append([nhom])
    for b in ks:
        hang_khoi.append([TEN[b], L1COT[b], MD[b], _g(b, "HỌC"), _g(b, "GIỮ"), _g(b, "THÊM")])

NH = 'style="padding:3px 2px;white-space:nowrap;font-size:10.5px;text-align:right"'
THANG_HEAD = "".join(f"<th {NH}>{k[5:]}<br>{k[2:4]}</th>" for k in THANG)


def bang_thang() -> str:
    cols = "<col style=\"width:11%\">" + "<col style=\"width:3.5%\">" * 23 + "<col style=\"width:8.5%\">"
    o = ['<div class="tw"><table style="table-layout:fixed;font-size:11px">', f"<colgroup>{cols}</colgroup>",
         '<tr><th></th><th colspan="12">HỌC 10/24–09/25</th><th colspan="3">GIỮ 10–12/25</th><th colspan="8">THÊM 01–08/26</th><th></th></tr>',
         f"<tr><th>phép đếm ↓ · tháng →</th>{THANG_HEAD}<th>Σ HỌC · GIỮ · THÊM</th></tr>"]
    dong = [("dòng — đếm dòng sổ <code>ITL Ledge</code> của kỳ", None),
            ("dòng sổ (CÓ)", "co"), ("Classifying HD có mã (NOW VLOOKUP)", "map_now"), ("FLS ghép chắc A·B·C", "map_fls"), ("đẩy người D·E·F", "day_nguoi"),
            ("ô — đếm ô Final 7 khối, khi máy ⛔ trả lời", None),
            ("người gõ giá trị thật (tập training)", "o_go_that"), ("nhận mặc định “Input here”", "o_mac_dinh")]
    for ten, k in dong:
        if k is None:
            o.append(f'<tr><th colspan="25" style="text-align:left">{ten}</th></tr>')
            continue
        o_ = "".join(f"<td {NH}>{n(TK[t][k]) if TK[t].get(k) is not None else '–'}</td>" for t in THANG)
        s = " · ".join(n(AG[t][k]) for t in TAP)
        o.append(f"<tr><td>{ten}</td>{o_}<td>{s}</td></tr>")
    o.append("</table></div>\n")
    return "\n".join(o)


S113 = H("h4", "v330-1-1-3", "7.1.1.3", "SI: quy tắc cũ và mới — theo tháng") + """
<p><b>Quy tắc theo loại giao dịch</b> — công thức / thói quen AS-IS ↔ rule đích (chủ duyệt 02/12) ↔ cách đo theo tháng (QC-3).</p>
""" + bang([15, 29, 30, 26], [
    ["① có lệnh PM", "<code>VLOOKUP(Số CT, PM_Unpivot!Z)</code>, lấy <b>dòng đầu</b>; mã dùng lại bị bỏ im lặng (75 mã ⇒ 289 dòng PM — " + FPM + ":193)",
     "R2.2 khoá Số CT · <b>R2.6</b> mã dùng lại ⇒ hàng chờ · <b>R2.7</b> khoá dòng = khoá ghép (⛔ số thứ tự) · R2.8 hình A–F; R2.9 cột lấy từ PC " + CHO + " KT1",
     "ghép chắc theo tháng: bảng dưới, dòng “FLS ghép chắc”"],
    ["② mồ côi RA", "người gõ T của 7 khối; gõ “Input here” ⇒ mặc định cứng (§6.1)",
     "R3.1 mã PM trong Diễn giải (" + DO_ + ") · R3.3 rule học ≤ 3 đặc trưng · R3.4 tiền + ngày ± 0/3/7 · <b>R3.5</b> mặc định ⛔ làm nhãn · R3.6 bật khi QC-1",
     "rule chọn trên HỌC, chấm trên GIỮ; ⛔ có ca nào ở GIỮ ⇒ CHƯA KIỂM ĐƯỢC (Đ3)"],
    ["③ ⛔ qua lệnh", "<code>Check list mapping</code> — kế toán ghi tay 5 loại", "R3.2 gán Loại GD / HD theo mẫu, ⛔ tìm PM " + CHO + " KT1", "như ②"],
    ["④ H1000", "sổ HR phân bổ sẵn; ADJUSTED đọc tab <code>H1000 Ledge … (HR Allocate HD) Y2024/Y2025/Y2026</code>",
     "R2.10–R2.12 đọc thẳng · R3.10 ghép bank lương ↔ Σ H1000 tháng × loại " + CHO + " KT3 · R4.10", "Σ bank = Σ H1000 từng tháng × loại (in khớp/lệch, ⛔ Σ)"],
    ["⑤ PLT", "MID 3 đã tính: <code>ITL ID = VLOOKUP(Diễn giải → GL!AY)</code> (KT2 tự báo, chưa đối chiếu) · phân bổ RATE (<code>fls/bao_cao/phan_bo.py</code>)",
     "R2.13–R2.15 · R3.7 ghép theo lịch sử ITL ID · R3.8 RATE ⛔ gán cứng · R3.9 doanh thu / chi phí " + CHO + " KT2 · R4.8 · R4.9",
     "PLT có tới 12/2025 ⇒ ⛔ tập THÊM"],
], ["loại", "AS-IS (cũ)", "rule mới", "đo theo tháng"]) + """
<p><b>Quy tắc AS-IS theo khối</b> — cột L1 cấp Classifying · mặc định khi người gõ “Input here” · số ô <b>người gõ · mặc định</b> theo ba tập tháng
(ô Final mà Classifying = <i>Need to manual input</i>; nguồn """ + NGUON_VSL + """).</p>
""" + bang([19, 22, 15, 15, 14, 15], hang_khoi, ["khối", "cột L1 (vị trí · tên)", "mặc định “Input here”", "HỌC gõ · mđ", "GIỮ gõ · mđ", "THÊM gõ · mđ"]) + """
<p><b>Theo tháng</b> — 23 kỳ của ảnh 26/08, nhóm cột theo ba tập QC-3 (nguồn """ + NGUON_VSL + """; “–” = khoá ⛔ có trong JSON ở kỳ ấy, chưa đo).</p>
""" + bang_thang() + ul(
    f"Tập training thật (ô người gõ giá trị khác mặc định): HỌC <b>{n(AG['HỌC']['o_go_that'])}</b> · GIỮ <b>{n(AG['GIỮ']['o_go_that'])}</b> · THÊM <b>{n(AG['THÊM']['o_go_that'])}</b> "
    f"= <b>{n(G)}</b> ô. " + BAR + ":75 ghi “[Inference] ≈ 30.800 (chưa đo trực tiếp)” — số đo trực tiếp có sẵn: <b>" + n(G) + "</b> (Đ2: bằng chứng dương).",
    f"Ô mặc định — loại khỏi tập học theo R3.5: HỌC {n(AG['HỌC']['o_mac_dinh'])} · GIỮ {n(AG['GIỮ']['o_mac_dinh'])} · THÊM {n(AG['THÊM']['o_mac_dinh'])} = {n(M_)} ô "
    f"({pct(M_, G + M_)} của {n(G + M_)} ô người điền — khớp “42% mặc định” ở " + BAR + ":75).",
    "Đổi theo tháng đã đo: 2025-01 nhảy lên 748 dòng (gồm số dư đầu kỳ); AS-IS VLOOKUP đang cạn — 2026-10 còn 83/5.190 ô (AP v3.2.3 §4.5.3.2, THANG-04) ⇒ phần engine khớp giảm dần, phần rule / đề xuất phải lấp.",
    "Kỳ DV (khối 4–5) ⛔ có mặc định cứng ⇒ mọi ô điền là “gõ” — tập học lớn nhất nhưng nhãn là ngày, rule kiểu “điều kiện ⇒ nhãn” khó áp; [Inference] cần rule dạng “tháng của ngày CT ± k”.",
)

# ── §7.1.1.4 giá trị trước ↔ sau ──
pct_md = {b: pct(KH[b]["Σ"][1], KH[b]["Σ"][0] + KH[b]["Σ"][1]) for b in MO}
hang_pb = []
for nhom, ks in (("định danh khoản chi", ["hd", "pay_type", "cdt1"]), ("kỳ dịch vụ", ["svc_start", "svc_end"]), ("đối tác và chứng từ", ["id_payee", "invoice"])):
    hang_pb.append([nhom])
    for b in ks:
        g, m = KH[b]["Σ"]
        hang_pb.append([TEN[b], n(g), n(m), pct_md[b], FPM62[b]])

S114 = H("h4", "v330-1-1-4", "7.1.1.4", "SI: giá trị trước và sau khi map — mức cột và phân bố") + """
<p><b>Năm ca chuyển giá trị</b> của một ô khối trên <code>ITL Ledge</code> (công thức """ + FPM + """:528–545). Số = ô, 23 kỳ, ảnh 26/08 (""" + NGUON_VSL + """).</p>
""" + bang([20, 18, 18, 14, 30], [
    ["L1 có mã (VLOOKUP trả)", "S = mã", "bất kỳ", "V = S", "máy map; <b>người gõ bị bỏ qua</b> (INV-I16 · R4.4). Dòng HD có mã: " + n(T["map_now"]) + " dòng"],
    ["L1 <code>#N/A</code> / rỗng", "S = <i>Need to manual input</i>", "giá trị thật", "V = T", f"<b>{n(G)}</b> ô “gõ” — tập training"],
    ["L1 <code>#N/A</code> / rỗng", "S = <i>Need to manual input</i>", "“Input here”", "V = mặc định khối", f"<b>{n(M_)}</b> ô “mđ” — loại khỏi học (R3.5)"],
    ["L1 <code>#N/A</code> / rỗng", "S = <i>Need to manual input</i>", "rỗng", "V rỗng", f"<b>{n(T['o_trong'])}</b> ô trống"],
    ["L1 có mã", "S = mã", "giá trị khác", "V ≠ S", f"<b>{n(T['o_de'])}</b> ô Final ≠ Classifying dù S có giá trị (<code>o_de</code>) — ngược công thức, cần soát"],
], ["trước — L1 (nguồn)", "Classifying S", "Manual T", "Final V", "ý nghĩa · số ô"]) + """
<p><b>Phân bố mặc định theo khối</b> — Σ 23 kỳ. Cột cuối là phép đo KHÁC (""" + FPM + """:507–518 §6.2, “số lần đã dùng mặc định”, một lần đọc live, Σ 6.843) — ⛔ cùng mẫu số, ⛔ trừ cho nhau (Đ4).</p>
""" + bang([26, 16, 16, 16, 26], hang_pb, ["khối", "ô người gõ", "ô mặc định", "% mặc định", "FPM §6.2 — lần dùng mặc định (đo khác)"]) + """
<p><b>Một ô trước → sau</b> — <b>ví dụ tổng hợp</b> (⛔ dòng thật; mã cấu hình là mặc định có thật của khối 1):</p>
""" + bang([22, 39, 39], [
    ["L1 cột 18 <code>Budget Code (HDCode)</code>", "<code>#N/A</code> (Số CT ⛔ có ở <code>PM_Unpivot!Z</code>)", "A2: mồ côi — ⛔ ép giá trị; dòng sang A3 kèm hình / lý do"],
    ["Classifying (S)", "<i>Need to manual input</i>", "kết quả rule đã bật (vd R3.1: mã PM trong Diễn giải ⇒ HD của lệnh) — có tên rule + phiên bản"],
    ["Manual (T)", "người gõ “Input here”", "⛔ rule ⇒ mô hình ĐỀ XUẤT + lý do + độ tin; người Nhận · Sửa · Bỏ (lịch sử thành ca học)"],
    ["MID (U) → Final (V)", "<code>OGA | GAC - Other</code> — mặc định im lặng", "giá trị đã duyệt; ⛔ duyệt ⇒ ô ở hàng chờ, <b>⛔ tự điền mặc định</b> (R3.5 · NFR-I05)"],
    ["KR (cây HD 3 cấp)", "KR của <code>OGA</code> — thùng rác <code>gac-oth-catchall</code> (" + FPM + ":523)", "KR của HD đã duyệt; A4 đếm mặc định từng khối, tăng bất thường ⇒ cờ (R4.5)"],
], ["cột", "AS-IS — trước", "TO-BE — sau " + DE])

# ── §7.1.1.5 thống kê + chưa map được ──
S115 = H("h4", "v330-1-1-5", "7.1.1.5", "KS: thống kê mapping và loại agent chưa map được — tại sao") + """
<p><b>Tổng số</b> — ba nghĩa của “đã mapping” (Đ4: mỗi số nói nó đếm gì).</p>
""" + bang([34, 18, 48], [
    ["dòng giao dịch — ảnh 26/08, 23 kỳ"],
    ["dòng sổ <code>ITL Ledge</code>", n(T["co"]), "mẫu số của mọi % dưới đây trừ khi ghi khác · " + NGUON_VSL],
    ["map kiểu NOW: Classifying HD có mã (VLOOKUP trả)", f"{n(T['map_now'])} · {pct(T['map_now'], T['co'])}", "VLOOKUP ⛔ kiểm tiền ⇒ gồm dòng ghép sai tiền"],
    ["map kiểu FLS: ghép chắc hình A·B·C", f"<b>{n(T['map_fls'])}</b> · {pct(T['map_fls'], T['co'])}", f"khớp “2.700/9.967 (27,1%)” ở {BAR}:75; đẩy người D·E·F: {n(T['day_nguoi'])} dòng"],
    ["tập training — ô Final 7 khối"],
    ["người gõ giá trị thật", f"<b>{n(G)}</b>", f"HỌC {n(AG['HỌC']['o_go_that'])} · GIỮ {n(AG['GIỮ']['o_go_that'])} · THÊM {n(AG['THÊM']['o_go_that'])} (ô)"],
    ["mặc định (loại khỏi học)", n(M_), f"HỌC {n(AG['HỌC']['o_mac_dinh'])} · GIỮ {n(AG['GIỮ']['o_mac_dinh'])} · THÊM {n(AG['THÊM']['o_mac_dinh'])} (ô)"],
    ["FLS tái hiện Final (parity)", f"{n(T['o_parity_khop'])}/{n(T['o_parity'])}", "ô; tái hiện CÔNG THỨC, ⛔ phải là map nhãn mới"],
    ["đo live khác ảnh (⛔ cộng chéo)"],
    ["FPM §7.6 — đọc L1 live", "3.301 / 9.767 · 33,8%", f"dòng ghép được PM; 6.466 ⛔ ghép (4.940 RA · 1.493 VÀO · 34 ⛔ số) — <code>{FPM[6:-7]}:664–676</code>"],
    ["US-KT-037", "3.344 / 9.808", "dòng có Số CT đã có ID PMLine — <code>Ket-qua-US-KT-037…md:10–12</code>"],
    ["staging 30/11 — engine <code>pm_join</code>", "A·B·C 2.872", "dòng: A 2.438 · B 30 · C 404 (" + BAR + ":62)"],
    ["nghiệm thu QC-1 (HD1 v3.1.0)"],
    ["tháng đạt “mapping 100%, giống quá khứ”", "0 / 23", "dòng 1-1 đủ ở " + str(D["dat_hd1"]["so_ky_dat"]) + "/23 kỳ; tự sinh chỉ đo được 2026-03 (AP v3.2.3 §5.3.3)"],
    ["rule đã BẬT", "0", "⛔ rule nào qua QC-1 tới nay — <code>WO-443</code> đang đo ứng viên " + CHO],
], ["phép đếm", "số", "đếm gì · nguồn"]) + """
<p><b>Agent chưa map được loại nào — và tại sao.</b> Mỗi lý do trỏ số đo + tệp:dòng; ⛔ đo ⇒ ghi “chưa đo” + ai đo.</p>
""" + bang([18, 14, 40, 28], [
    ["① · ② bank tiền RA"],
    ["mồ côi RA ⛔ lệnh", "4.940 dòng", "PM ⛔ phủ: 509/3.674 dòng lệnh (13,9%) chưa có <code>Reference number</code> (" + FPM + ":193; US-KT-037 đo 530/3.703 — <code>:13–14</code>); "
     "4.940 dòng ⛔ giải thích được bằng 5 loại ⛔ qua lệnh (" + FPM + ":691, <code>GAP-ITL-29</code>)", "chia loại: KT1 " + CHO],
    ["hình D · E · F", f"{n(T['day_nguoi'])} dòng", "N×M ⛔ đoán; khác tiền tệ; Σ lệch ngoài dung sai 1.000 VND (AP v3.2.3 §4.3.1). A2.04 recall 0,0–0,033 (<code>AP32_luong_co_ban.md:24</code>)", "R3.4: KT1 " + CHO],
    ["mã dùng lại", "289 dòng PM", "75 Reference number dùng cho nhiều PM line — VLOOKUP bỏ im lặng (" + FPM + ":193); TO-BE đưa hàng chờ (R2.6)", "đo lại: KT1"],
    ["③ ⛔ qua lệnh"],
    ["tiền VÀO", "1.493 dòng", "⛔ có lệnh để ghép; chưa có mẫu nhận diện 5 loại (R3.2 " + GT + ")", "KT1 " + CHO],
    ["phí bank · điều chuyển", "chưa đo", "trộn trong 4.940 dòng RA; chưa tách", "KT1 " + CHO],
    ["nhãn khó (mọi loại)"],
    ["ID Payee", "463 / 12.886 ô", "engine phủ 3,6% ⇒ thiếu tín hiệu; giao người (G1) — AP v3.2.3 §4.5.3.2; mặc định <code>VD0</code> " + pct_md["id_payee"] + " ô người điền", "—"],
    ["Hoá đơn", "11.354 ô engine ⛔ điền", "là đường dẫn Drive (<code>QĐ-ITL-67</code>) ⇒ ⛔ suy được; mặc định <code>Nợ hoá đơn</code> " + pct_md["invoice"] + " — AP v3.2.3 §4.5.3.2", "⛔ agent"],
    ["Kỳ DV", "7.589 · 7.596 ô gõ", "⛔ mặc định cứng (GAP-ORA-06); nhãn là ngày ⇒ rule kiểu bảng tra khó áp", "dạng rule: chưa chốt"],
    ["④ · ⑤ H1000 · PLT"],
    ["bank lương ↔ H1000", "chưa đo", "R3.10 " + GT + "; ghép theo Số CT H1000: 0 mã (AP v3.2.3 §4.3.1, PP(2)); “đếm hai lần?” chưa trả lời", "KT3 " + CHO],
    ["PLT", "chưa đo", "A2 chưa dựng ITL raw từ Looker (R2.14); độ phủ ITL ID chưa đo (R2.15); <code>API Ledger</code> 0 dòng; tên nhóm GI · OMC · Platform · Server · API ↔ GI · OMC · SC · PS chưa đối chiếu", "KT2 " + CHO],
    ["agent hiện có (mọi loại)"],
    ["skill A1 · A2.01–03 · A3", "4 skill", "<code>loai: lam</code> — chép số của công cụ, ⛔ đọc nội dung (đo 02/12, <code>TIEN_DO.md:317</code>) ⇒ phần “map” hôm nay là MÃ, ⛔ agent", "thay bằng R1–R4"],
], ["loại", "quy mô", "tại sao — số đo · nguồn", "ai đo / bước kế"]) + ul(
    "Đọc nhanh: phần map được chắc là nhóm ① A·B·C (<b>" + n(T["map_fls"]) + "</b> dòng) + H1000 (dòng mang sẵn HD). Phần lớn còn lại là mồ côi RA (4.940) và ⛔ qua lệnh (1.493 VÀO) — "
    "đúng hai nhóm <code>WO-443</code> M1 đang khai thác.",
    "Số lý do ở bảng: 13 lý do trong 5 nhóm; 6 có số đo đủ, 7 “chưa đo” có người đo (KT1 · KT2 · KT3).",
)

# ═══════════════════════════════ §7.1.2 nguồn + chờ KT ═══════════════════════════════
S12 = H("h3", "v330-1-2", "7.1.2", "KS: nguồn số và phần chờ kết quả khai thác rule (WO-443)") + """
<p>Bản nháp này chỉ dùng số có trong repo. Ô """ + CHO + """ được điền khi ba phiên khai thác bàn giao (hạn 09:45 UTC) và orchestrator báo đủ.</p>
""" + bang([14, 40, 46], [
    ["KT1 · <code>BG-444</code>", "R2.9 cột lấy từ PC · R3.1 đo lại theo HỌC/GIỮ/THÊM · R3.2 mẫu 5 loại · R3.3 rule 7 khối · R3.4 tiền + ngày",
     "§7.1.1.1 nhóm ② ③ · §7.1.1.3 dòng ① ② ③ · §7.1.1.5 bảng lý do ① ② ③"],
    ["KT2 · <code>BG-445</code>", "nguồn MID 3 · tên nhóm · độ phủ ITL ID · R3.7 rule · R3.8 độ thuần vendor ⇒ HD · R4.9 vendor ngoài IX.VEN",
     "§7.1.1.1 nhóm ⑤ · §7.1.1.3 dòng ⑤ · §7.1.1.5 dòng PLT"],
    ["KT3 · <code>BG-446</code>", "phạm vi tháng H1000 · cột 0–23 khớp L1 · đếm hai lần · R3.10 rule · R4.10 Σ khớp",
     "§7.1.1.1 nhóm ④ + dòng lương ② · §7.1.1.3 dòng ④ · §7.1.1.5 dòng H1000"],
], ["phiếu", "câu đang đo", "điền vào"]) + """
<details><summary>Để soát: nguồn từng số và cách đo lại (agent đọc)</summary>
""" + ul(
    "Số tính lại mỗi lần sinh từ <code>docs/ITL/_tools/voi_so_luong.json</code> (bản khai <code>MONG_SO</code> trong <code>docs/ITL/_tools/sinh_ap_voi_v330.py</code>; JSON đổi ⇒ bộ sinh ĐỎ). "
    "Tạo lại JSON: <code>python tools/do_voi_so_luong.py</code> (ảnh <code>tests/fixture/</code>, ⛔ cần kho).",
    "Định nghĩa: <code>o_go_that</code> · <code>o_mac_dinh</code> · <code>o_trong</code> · <code>o_de</code> — <code>tools/do_voi_so_luong.py:645–656</code>; "
    "<code>map_now</code> — <code>:641–643</code>; <code>map_fls</code> · <code>day_nguoi</code> — <code>:706–719</code>.",
    "Chép từ tệp (số dòng nêu cạnh số): <code>FLS-Process-PM-den-ITL.md</code> · <code>Ket-qua-US-KT-037-Ma-lenh-trong-dien-giai.md</code> · <code>AP32_luong_co_ban.md</code> · "
    "<code>ERD-P100-Ledger.md</code> · <code>BON_AGENT_RULES_2026-12-02.md</code> · <code>TIEN_DO.md</code> · AP v3.2.3 §4.3.1 · §4.5.3.2 · §5.3.3.",
    "Số “KT2 tự báo” (4 Budget Code MID 3 · API 0/7.883 · ITL ID = VLOOKUP) và “KT3” (sớm nhất 2024-11 · cột 0–23 khớp 24/24) do orchestrator chuyển, CHƯA đối chiếu với BG.",
) + "</details>\n"

# ═══════════════════════════════ §7.1.3 câu cho chủ ═══════════════════════════════
S13 = H("h3", "v330-1-3", "7.1.3", "SYSTEM: câu cho chủ — phương án, được và mất") + bang([22, 26, 26, 26], [
    ["<b>M1</b> KPI “đã mapping” dùng số nào",
     f"★<b>A · dòng ghép chắc FLS (A·B·C)</b> — {n(T['map_fls'])}/{n(T['co'])}<br><i>được:</i> kiểm cả tiền · cùng nghĩa với QC-1<br><i>mất:</i> thấp hơn số NOW; chưa tính dòng gán bằng rule A3 " + QUYET,
     f"<b>B · NOW VLOOKUP có mã</b> — {n(T['map_now'])}<br><i>được:</i> số kế toán quen<br><i>mất:</i> ⛔ kiểm tiền ⇒ gồm dòng ghép sai " + BAC,
     f"<b>C · ô Final ≠ mặc định</b> — {n(G)} ô<br><i>được:</i> đo cả phần người gõ<br><i>mất:</i> đếm ô ⛔ đếm dòng; lẫn nhãn người với nhãn máy " + BAC],
    ["<b>M2</b> Số Part của mục này",
     "★<b>A · Part 7 đúng số chủ gọi; Part 6 trống</b><br><i>mất:</i> cổng <code>toc-tree-check</code> ĐỎ (Part ⛔ liền · 6 Part &gt; 5) " + QUYET,
     "<b>B · Part 6</b><br><i>được:</i> cây liền<br><i>mất:</i> lệch số chủ gọi (§7.1.1) " + BAC,
     "<b>C · v4.0.0 dồn lại ≤ 5 Part</b><br><i>được:</i> cổng xanh<br><i>mất:</i> đổi số mọi mục chủ đã đọc " + BAC],
    ["<b>M3</b> 4.940 dòng mồ côi RA — phân loại trước bằng gì",
     "★<b>A · rule ứng viên WO-443 trước, mô hình cho phần còn lại</b><br><i>mất:</i> chờ KT1; rule ít ⇒ phần mô hình lớn " + QUYET,
     "<b>B · mô hình phân loại ngay</b><br><i>được:</i> nhanh<br><i>mất:</i> trái “mã làm, mô hình đề xuất”; ⛔ có độ khớp đo trước " + BAC,
     "<b>C · người phân loại mẫu 200 dòng</b><br><i>được:</i> nhãn sạch<br><i>mất:</i> tốn công kế toán; mẫu nhỏ " + BAC],
], ["câu", "phương án khuyến nghị", "phương án 2", "phương án 3"]) + ul(
    "Điều làm đổi ý M1: khi A3 bật rule qua QC-1, KPI = A + dòng gán bằng rule đã bật (vẫn đếm dòng, có tên rule).",
    "Điều làm đổi ý M3: KT1 cho thấy rule ứng viên phủ &lt; 10% dòng mồ côi ở tháng GIỮ ⇒ cân lại B có kiểm soát (mô hình đề xuất, người duyệt mẫu).",
)

KHOI_P7 = [S11, S111, S112, S113, S114, S115, S12, S13]
MONG_THEM = {"v330-1"} | {re.search(r'id="([^"]+)"', k).group(1) for k in KHOI_P7}


def trang() -> str:
    s = TRUOC.read_text(encoding="utf-8")
    s = thay(s, "<!-- AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html · sinh bởi docs/ITL/_tools/sinh_ap_voi_v323.py · v3.2.2 đóng băng -->",
             f"<!-- {RA.name} · sinh bởi docs/ITL/_tools/sinh_ap_voi_v330.py · v3.2.3 đóng băng -->")
    s = thay(s, '<meta name="ap:version" content="3.2.3">', '<meta name="ap:version" content="3.3.0">')
    s = thay(s, "<title>AP Voi FLS v3.2.3</title>", "<title>AP Voi FLS v3.3.0</title>")
    s = thay(s, "<h1>AP · Voi FLS v3.2.3 — ", "<h1>AP · Voi FLS v3.3.0 — ")
    s = thay(s, "<tr><th>Version</th><td>3.2.3 · 2026-11-30</td></tr>", f"<tr><th>Version</th><td>3.3.0 · {NGAY}</td></tr>")
    cu = re.search(r"<tr><th>Changes in v3\.2\.3</th><td>(.*?)</td></tr>", s, re.S)
    if not cu:
        raise SystemExit("⛔ không thấy dòng Changes in v3.2.3")
    moi = ("<tr><th>Changes in v3.3.0</th><td>Minor · <b>Part 7 — MAP · Mapping ITL</b> (chủ 02/12, <code>WO-447</code>): §7.1 voi mapping · "
           "<b>§7.1.1</b> trả lời sáu ý của chủ — §7.1.1.1 năm nhóm / 14 loại giao dịch · §7.1.1.2 <b>Figure 7.1.1.2</b> luồng AS-IS ↔ A1–A4 + vào/ra từng hộp · "
           "§7.1.1.3 quy tắc cũ ↔ mới theo 23 tháng × ba tập QC-3 · §7.1.1.4 giá trị trước/sau (5 ca · phân bố mặc định · ví dụ tổng hợp) · "
           "§7.1.1.5 thống kê + 13 lý do chưa map được · §7.1.2 nguồn + phần chờ <code>WO-443</code> (KT1–KT3) · §7.1.3 câu chủ M1–M3. "
           f"Số tính lại từ <code>voi_so_luong.json</code> khi sinh (khai <code>MONG_SO</code>); tập training đo trực tiếp <b>{n(G)}</b> ô (thay “≈ 30.800 [Inference]” của RULES). "
           "<b>Part 6 để trống</b> (số Part theo số chủ gọi — GIẢ ĐỊNH, <code>toc-tree-check</code> ĐỎ có tên). Part 1–5 giữ nguyên: đơn vị cũ ⛔ đổi thân, trừ bảng đếm §1.4.1 + chỉ mục §1.4.2 do máy sinh lại và §5.5 (đơn vị cuối) mất đuôi <code>&lt;/main&gt;</code> — bộ sinh so chữ, ⛔ đổi, giữ <code>approved</code>; "
           "mọi đơn vị mới <code>review</code>. ISP giữ v3.2.3 (Part 7 ⛔ thêm bước dựng; ISP v3.3.0 đi cùng phiếu dựng mã sau WO-443).</td></tr>")
    s = thay(s, cu.group(0), moi)
    lich = re.search(r'(<details><summary><b>)(\d+) sửa đổi trước đó(</b> — )v2 → v3\.2\.2(</summary><table style="margin-top:8px">)', s)
    if not lich:
        raise SystemExit("⛔ không thấy khối lịch sử sửa đổi")
    s = thay(s, lich.group(0), f"{lich.group(1)}{int(lich.group(2)) + 1} sửa đổi trước đó{lich.group(3)}v2 → v3.2.3{lich.group(4)}"
             f'<tr><th style="white-space:nowrap;vertical-align:top">v3.2.3</th><td>2026-11-30 · {cu.group(1)}</td></tr>')
    s = thay(s, "\n</main>\n<script>", "\n" + P7 + "".join(KHOI_P7) + "</main>\n<script>")
    for u in APC.units(s):
        if u["id"] in MONG_THEM:
            s = thay(s, f'id="{u["id"]}" data-st="review" data-st-on="{NGAY}" data-st-hash="TBD"',
                     f'id="{u["id"]}" data-st="review" data-st-on="{NGAY}" data-st-hash="{u["live"]}"')
    if "TBD" in re.findall(r'data-st-hash="([^"]*)"', s):
        raise SystemExit("⛔ còn băm TBD")
    s, _ = APC.rebuild_index(s, APC.units(s))
    base = TRUOC.read_text(encoding="utf-8")
    for i in RANH:
        neo = f'id="{i}" '
        cu_than = base[base.index("</h", base.index(neo)):]
        moi_than = s[s.index("</h", s.index(neo)):s.index('<h2 class="part-divider">Part 7')]
        chuan = lambda x: re.sub(r"\s+", " ", re.sub(r"<!--.*?-->", "", x, flags=re.S)).strip()
        if chuan(cu_than[:cu_than.index("</main>")]) != chuan(moi_than):
            raise SystemExit(f"⛔ {i}: thân đổi CHỮ, ⛔ chỉ mất đuôi </main> — ⛔ ghi lại băm")
        print(f"  {i}: thân = thân v3.2.3 bỏ đuôi </main>+script (đã so) ⇒ ghi lại băm, giữ trạng thái + ngày")
    for _ in range(3):
        lech = [u for u in APC.units(s) if u["hash"] != u["live"] and u["id"] in MONG_DOI]
        if not lech:
            break
        for u in lech:
            s = s.replace(f'data-st-hash="{u["hash"]}"', f'data-st-hash="{u["live"]}"', 1)
        s, _ = APC.rebuild_index(s, APC.units(s))
    return s


def chung_minh(s: str) -> int:
    base = {u["id"]: u for u in APC.units(TRUOC.read_text(encoding="utf-8")) if u["id"]}
    cur = {u["id"]: u for u in APC.units(s) if u["id"]}
    them, mat = set(cur) - set(base), set(base) - set(cur)
    doi = {i for i in set(cur) & set(base) if cur[i]["live"] != base[i]["live"]}
    lech = sorted(i for i, u in cur.items() if u["hash"] != u["live"])
    so_app = (sum(1 for u in base.values() if u["st"] == "approved"), sum(1 for u in cur.values() if u["st"] == "approved"))
    moi_khong_review = sorted(i for i in them if cur[i]["st"] != "review")
    print(f"  đơn vị {len(base)} → {len(cur)} · thêm {sorted(them)} · mất {sorted(mat)} · đổi thân {sorted(doi)}")
    print(f"  approved {so_app[0]} → {so_app[1]} · băm lệch {lech} · mới ⛔ review {moi_khong_review}")
    loi = soat_so()
    for x in loi:
        print(f"  ⛔ số: {x}")
    rieng = re.findall(r"\d{7,}", re.sub(r'data-st-hash="[^"]*"|<svg.*?</svg>', "", "".join(KHOI_P7), flags=re.S))
    if rieng or "@" in "".join(KHOI_P7):
        print(f"  ⛔ riêng tư: chuỗi ≥ 7 chữ số {rieng[:5]} hoặc '@' trong Part 7")
        loi.append("riêng tư")
    ok = (them == MONG_THEM and not mat and doi <= MONG_DOI and not lech and not moi_khong_review and so_app[0] == so_app[1] and not loi)
    if not ok:
        print("  ⛔ ĐỎ — khác bản khai mong")
        return 1
    print(f"  ✅ thêm đúng {len(MONG_THEM)} đơn vị · đổi thân {sorted(doi)} (máy sinh) · {so_app[1]} approved nguyên · số khớp MONG_SO")
    for t in TAP:
        print(f"     {t}: {AG[t]}")
    return 0


def main() -> int:
    s = trang()
    if chung_minh(s):
        return 1
    if "--kho" in sys.argv:
        return 0
    RA.write_text(s, encoding="utf-8")
    print(f"✅ đã ghi {RA.relative_to(GOC)} · {len(s):,} byte")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
