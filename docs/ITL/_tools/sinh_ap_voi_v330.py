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
RA_LE = GOC / "docs/ITL/02_BA/Artifacts/Voi-Mapping-ITL-7.1.1_2026-12-02.html"   # chỉ Part 7, tự đứng (orchestrator 02/12)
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
KT1 = "<code>KT1_bank_pm_mo_coi.md</code> (BG-444)"
KT3 = "<code>KT3_h1000.md</code> (BG-446)"
KT2 = "<code>KT2_plt.md</code> (BG-445)"
KTD = '<span class="badge built">ĐO · WO-443</span>'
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
    "Trạng thái: " + DO_ + " số có trong repo · " + KTD + " số của <code>WO-443</code> (KT1 bank/PM · KT2 PLT · KT3 H1000 — cả ba đã tích hợp) · " + GT + " chưa đo.",
))

# ═══════════════════════════════ §7.1.1 ═══════════════════════════════
# ── §7.1.1.1 loại giao dịch ──
LOAI_HANG = [
    ["① <b>Bank tiền RA có lệnh PM</b> — khoá <code>Số CT</code> ↔ <code>PM_Unpivot!Z</code> (<code>Reference number</code>) · hình ghép A–F"],
    ["A · B · C — tự ghép", "A 1×1 · B 1×N · C N×1; Σ tiền khớp trong dung sai",
     f"ảnh 26/08 (dòng bank): A {n(HINH['A'])} · B {n(HINH['B'])} · C {n(HINH['C'])} = <b>{n(HINH['A'] + HINH['B'] + HINH['C'])}</b> — {NGUON_VSL} <code>bank_tong</code>. "
     f"Staging 30/11: A 2.438 · B 30 · C 404 ({BAR}:63). L1 sống 02/12: 3.549/13.153 dòng có ID PMLine ({KT1} §1)", "HD · Loại GD · CDT1 · PE/PI · Payee từ lệnh", "A2 (R2.1–R2.8) " + DO_],
    ["D · E · F — để A3 / người", "D N×M · E khác tiền tệ · F Σ lệch",
     f"ảnh 26/08: D {n(HINH['D'])} · E {n(HINH['E'])} · F {n(HINH['F'])} = <b>{n(HINH['D'] + HINH['E'] + HINH['F'])}</b>. Staging 30/11: D 27 · E 201 · F 438",
     "hàng chờ có lý do", "A3 (R3.4) " + KTD],
    ["② <b>Bank tiền RA mồ côi</b> — ⛔ tìm được lệnh theo Số CT"],
    ["mã PM nằm trong Diễn giải", "chuỗi dạng mã PM trong Diễn giải",
     "US-KT-037: 77 đề xuất ghép · 56 xung đột · 60 mã ⛔ tồn tại · 136 đã ghép mà ghi mã khác (dòng, <code>Ket-qua-US-KT-037…md:20–23</code>). "
     f"Đo lại trên L1 sống, Σ ba tập: A 44 · B 119 · C 390 · D 175 ({KT1} §3 — nguồn và định nghĩa khác, ⛔ trừ cho nhau)",
     "như ①, sau khi ghép", "A3 (R3.1) " + KTD],
    ["chi lương · PIT · bảo hiểm", "HD ∈ NIS · INT · COM · PIT; khoá = <b>Số CT</b>",
     f"696 dòng bank có HD nhóm lương, 679 chiều Có; 200/200 dòng tổng H1000 có Số CT trùng bank; Σ khớp theo Số CT 165/172 ({KT3} §3–5) ⇒ <b>cùng giao dịch với ④</b>, ⛔ mồ côi thật",
     "HD · CDT1 theo phân bổ H1000", "A3 (R3.10) " + KTD],
    ["chi nền tảng (PLT)", "khoá <b>ITL ID</b> = chữ kế toán điền (Payee · tháng DV · số thứ tự), ⛔ ghép tiền / ngày",
     f"840/840 dòng PLT có ITL ID nối được GL, 0 ID trỏ &gt; 1 dòng GL; dòng GL thuộc nhóm mà MID 3 ⛔ có ITL ID: GI 146 · OMC 306 · SC 236 · PS 154 ({KT2} §1.3 · §3)",
     "nhóm · vendor ⇒ HD · CDT1 theo RATE", "A2 (R2.15) + A3 (R3.7–R3.8) " + KTD],
    ["còn lại — chưa phân loại", "dòng RA ⛔ lệnh ngoài ba loại trên",
     f"ảnh 26/08 đọc live: <b>4.940</b>/9.767 dòng (<code>{FPM[6:-7]}:664</code>). L1 sống 02/12: mồ côi 9.604/13.153 dòng — Có 7.478 · Nợ 2.124 ({KT1} §1)",
     "người gõ (AS-IS)", "A3 (R3.3) " + KTD],
    ["③ <b>Dòng ⛔ qua lệnh</b> — 5 loại kế toán ghi ở <code>Check list mapping</code>: tab 8 hàng văn bản, 0 ô công thức ⇒ ⛔ bảng mẫu máy đọc (" + KT1 + " §4)"],
    ["tiền VÀO (thu tiền · lãi · doanh thu nền tảng · điều chuyển vào)", "chiều Nợ + từ khoá hạt giống",
     f"<b>1.493</b> dòng ⛔ ghép (<code>{FPM[6:-7]}:666</code>). Mẫu, dòng HỌC · GIỮ · THÊM: thu tiền 19 · 14 · 61 · lãi 118 · 38 · 141 · doanh thu nền tảng 92 · 58 · 367 — mỗi mẫu đúng <b>1</b> nhãn Loại GD ({KT1} §4)",
     "Loại GD theo chiều; HD theo từ khoá", "A3 (R3.2) " + KTD],
    ["tiền RA ⛔ lệnh (phí bank · điều chuyển)", "chiều Có + từ khoá hạt giống",
     f"phí bank 1.052 · 560 · 3.192 dòng, HD 12 · 13 · 24 nhãn ⇒ <b>mẫu yếu</b>; điều chuyển nội bộ 156 · 40 · 398 dòng, HD 3 · 4 · 9 nhãn ({KT1} §4)", "Loại GD / HD theo mẫu", "A3 (R3.2) " + KTD],
    ["④ <b>H1000</b> — sổ <code>H1000 Ledger (APERO-HR Allocate HD_FS1)</code>, dòng mang sẵn HD · CDT1 · LE; cột 0–23 khớp tên L1 24/24 ở 6/6 tab (" + KT3 + " §2)"],
    ["NIS / INT / COM", "tab <code>1.3 Ledger NIS/INT/COM &lt;năm&gt;</code>, 37 cột, tiêu đề hàng 3",
     f"dòng có ngày theo tab 2024 · 2025 · 2026: 969 · <b>7.585</b> · 588; tháng 2024-11 → 2026-11, <b>thiếu 2026-01…09</b>; 47 tab mẫu một tiêu đề ({KT3} §1–2)",
     "đi thẳng ITL file 2/2 (⛔ ghép PM)", "A2 (R2.10–R2.12) " + KTD],
    ["PIT", "tab <code>1.3 Ledger PIT &lt;năm&gt;</code>",
     f"dòng có ngày 2024 · 2025: 412 · <b>2.520</b>; tháng 2025-01 → 2025-10; tab 2026: 293 hàng ⛔ ngày ({KT3} §1)", "như trên", "A2 (R2.10–R2.12) " + KTD],
    ["⑤ <b>PLT</b> — sổ <code>Report I General Ledger | P&amp;L Report</code> › <code>CFA2 | MID 3 | {GI · OMC · SC · PS} Platform Data Ledger</code>"],
    ["GI · OMC · SC · PS", "mỗi tab MID 3 đúng 1 Budget Code (<code>GI | Gross Inflow</code> · <code>OMC | Online Marketing Cost</code> · <code>SC | Server Cost</code> · <code>PS | Profit Share</code>), CDT1 <code>SHQ2</code>",
     f"MID 3 dòng chi tiết GI 408 · OMC 890 · SC 749 · PS 1.215; GL 7.883 dòng — Final HD GI 378 · OMC 637 · SC 367 · PS 297 (= <code>Method</code> “&lt;nhóm&gt; Ledger” 100%) ({KT2} §2). PS = Profit Share (QC-5, " + BAR + ":22)",
     "HD theo tab; CDT1 theo RATE vendor-tháng", "A2 (R2.13–R2.15) + A3 (R3.7–R3.9) " + KTD],
    ["API · “Platform”", "API: HD <code>API | API</code>, ⛔ tab MID 3, ⛔ sổ nguồn; “Platform”: chỉ là hậu tố tên tab",
     f"API: 20 dòng GL, 0 dòng <code>Method</code> = <code>API Ledger</code>, HỌC 13 dòng &lt; ngưỡng 5 ⇒ ⛔ rule ({KT2} §2 · §4.1). “Platform” ứng với sổ nào: <b>câu mở</b> (" + BAR + ":24), ⛔ gán", "chưa có", "câu chủ"],
]
LA = [h for h in LOAI_HANG if len(h) > 1]
LA_CHO = [h for h in LA if "CHỜ KT" in h[2]]
LA_CHUA = [h for h in LA if h[2] == "chưa đo"]
S111 = H("h4", "v330-1-1-1", "7.1.1.1", "SI: các loại giao dịch — năm nhóm") + """
<p>Năm nhóm chia theo <b>đường nhãn đi tới</b> (có lệnh PM · mồ côi · ⛔ qua lệnh · H1000 · PLT), ⛔ theo số. Mỗi lá: dấu hiệu nhận ra · số đo (đếm gì, nguồn) · nhãn ra · agent TO-BE.</p>
""" + bang([17, 25, 30, 13, 15], LOAI_HANG, ["loại", "nhận ra bằng", "số đo — đếm gì · nguồn", "nhãn ra", "agent TO-BE"]) + ul(
    f"{len(LA)} lá trong 5 nhóm (≤ 5 mỗi nhóm), {len(LA) - len(LA_CHO) - len(LA_CHUA)} lá có số đo; phần chia nhỏ còn “chưa đo”: tách phí bank khỏi điều chuyển trong dòng RA mồ côi, network của PS.",
    "Bốn mẫu số khác nhau (Đ4): 9.992 dòng bank của ảnh 26/08 · 9.767 dòng đọc live trong FPM §7.6 · 9.808 dòng có Số CT trong US-KT-037 · 13.153 dòng L1 sống đọc 02/12 (KT1, tới 2026-12) · 9.967 dòng sổ <code>ITL Ledge</code>. ⛔ cộng chéo giữa các nguồn.",
    "<b>Đếm hai lần</b> (KT3): H1000 và dòng bank lương là cùng giao dịch ⇒ ITL cộng cả hai thì lương · PIT · bảo hiểm bị tính hai lần [Inference của KT3] — câu chủ M4 (§7.1.3).",
)

S11 = H("h3", "v330-1-1", "7.1.1", "SI: sáu câu của chủ — trả lời ở đâu") + """
<p>Sáu ý của chủ, xếp vào năm mục con (ý 2 và ý 4 chung một bảng: mỗi bước của luồng nói luôn vào · ra của nó).</p>
""" + bang([6, 34, 22, 38], [
    ["1", "Các loại giao dịch", "§7.1.1.1", f"5 nhóm · {len(LA)} loại lá, mỗi lá có số đo (repo hoặc <code>WO-443</code>)"],
    ["2 · 4", "Workflow scan → KR đã map · input &amp; output", "§7.1.1.2", "Figure 7.1.1.2 (AS-IS ↔ TO-BE, 5 tầng) + bảng vào · ra từng hộp"],
    ["3", "Quy tắc cũ và mới — theo tháng", "§7.1.1.3", "công thức AS-IS ↔ rule R1–R4; ô gõ / mặc định theo 23 tháng × 3 tập QC-3"],
    ["5", "Giá trị trước và sau khi map", "§7.1.1.4", "5 ca chuyển giá trị ở mức cột + phân bố mặc định 7 khối"],
    ["6", "Thống kê · chưa map được loại nào và tại sao", "§7.1.1.5", "tổng đã map / training / ghép chắc / rule ứng viên; lý do chưa map, mỗi lý do có số + tệp:dòng"],
], ["ý", "câu chủ", "mục", "trả lời gồm"])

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


RULE_KT = [
    ["KT1 · định danh khoản chi — bank mồ côi"],
    ["HD (Budget Code)", "22 · 16 · 20", "508/1.603", "233/859", "626", "759/5.008"],
    ["Loại GD", "2 · 0 · 0", "599/599", "217/217", "0", "1.243/1.251"],
    ["CDT1", "4 · 3 · 18", "78/571", "36/444", "408", "41/3.836"],
    ["KT1 · kỳ dịch vụ (nhãn = lệch tháng K±n so với tháng bank)"],
    ["Kỳ DV bắt đầu", "9 · 5 · 25", "128/2.297", "55/1.005", "950", "241/5.860"],
    ["Kỳ DV kết thúc", "3 · 8 · 29", "80/2.296", "8/1.004", "996", "64/5.858"],
    ["KT1 · đối tác và chứng từ"],
    ["ID Payee", "1 · 8 · 2", "10/715", "10/551", "541", "51/3.603"],
    ["Hoá đơn", "9 · 11 · 2", "164/1.027", "16/29", "13", "0/0 (Đ3: tập rỗng)"],
    ["KT2 · bank (GL) ⇒ nhóm PLT (nhãn Final HD; HỌC cột = dòng nhãn, THÊM cột = phủ)"],
    ["GI", "7 · 1 · 0", "217 dòng", "49/59", "10", "62/102"],
    ["OMC", "8 · 6 · 4", "254 dòng", "29/138", "109", "30/245"],
    ["SC", "4 · 0 · 2", "103 dòng", "50/107", "57", "62/157"],
    ["PS", "1 · 7 · 1", "167 dòng", "1/48", "47", "0/82"],
    ["API", "0 · 0 · 0", "13 dòng (&lt; 5)", "0/4", "4", "0/3"],
    ["KT3 · bank ⇒ loại H1000 (nhãn Final HD ảnh 23/11)"],
    ["NIS", "8 · 2 · 0", "54/82", "33/37", "4", "142/301 (5 sai)"],
    ["INT", "2 · 0 · 0", "44/45", "21/32", "11", "48/83 (3 sai)"],
    ["COM", "0 · 4 · 0", "0/31", "0/4", "4", "0/6"],
    ["PIT", "1 · 1 · 0", "5/10", "6/6", "0", "16/42"],
]
KT1_GIU = 859 + 217 + 444 + 1005 + 1004 + 551 + 29
KT1_GIU_DUNG = 233 + 217 + 36 + 55 + 8 + 10 + 16

S113 = H("h4", "v330-1-1-3", "7.1.1.3", "SI: quy tắc cũ và mới — theo tháng") + """
<p><b>Quy tắc theo loại giao dịch</b> — công thức / thói quen AS-IS ↔ rule đích (chủ duyệt 02/12) ↔ cách đo theo tháng (QC-3).</p>
""" + bang([15, 29, 30, 26], [
    ["① có lệnh PM", "<code>VLOOKUP(Số CT, PM_Unpivot!Z)</code>, lấy <b>dòng đầu</b>; mã dùng lại bị bỏ im lặng (75 mã ⇒ 289 dòng PM — " + FPM + ":193)",
     "R2.2 khoá Số CT · <b>R2.6</b> mã dùng lại ⇒ hàng chờ · <b>R2.7</b> khoá dòng = khoá ghép (⛔ số thứ tự) · R2.8 hình A–F; R2.9 cột lấy từ PC: <b>0</b> cột L1 trỏ <code>PC11</code>; tab PC11 lỗi <code>#REF!</code> (" + KT1 + " §2)",
     "ghép chắc theo tháng: bảng dưới, dòng “FLS ghép chắc”"],
    ["② mồ côi RA", "người gõ T của 7 khối; gõ “Input here” ⇒ mặc định cứng (§6.1)",
     "R3.1 mã PM trong Diễn giải · R3.3 rule học ≤ 3 đặc trưng (bảng dưới) · R3.4 tiền + ngày ± 0/3/7 · <b>R3.5</b> mặc định ⛔ làm nhãn · R3.6 bật khi QC-1 — " + KTD,
     "rule chọn trên HỌC, chấm trên GIỮ; ⛔ có ca nào ở GIỮ ⇒ CHƯA KIỂM ĐƯỢC (Đ3)"],
    ["③ ⛔ qua lệnh", "<code>Check list mapping</code> — kế toán ghi tay 5 loại", "R3.2 gán Loại GD / HD theo mẫu, ⛔ tìm PM — sổ ⛔ có bảng mẫu ⇒ đo gián tiếp bằng từ hạt giống + chiều " + KTD, "như ②"],
    ["④ H1000", "sổ HR phân bổ sẵn; ADJUSTED đọc tab <code>H1000 Ledge … (HR Allocate HD) Y2024/Y2025/Y2026</code>",
     "R2.10–R2.12 đọc thẳng · R3.10: Σ tháng × loại chỉ khớp 9/70 ⇒ <b>khoá = Số CT</b> (Σ khớp 165/172) · R4.10 theo Số CT 97,7% · 88,2% · 100% (" + KT3 + ")", "HỌC · GIỮ · THÊM theo Số CT; THÊM của H1000 chỉ 2026-10/11"],
    ["⑤ PLT", "MID 3 đã tính: Diễn giải = khoá chữ ITL ID, <code>CFA1!R = VLOOKUP(khoá, Import)</code> · phân bổ RATE (<code>fls/bao_cao/phan_bo.py</code>) · vùng ALLOCATED STATUS đếm PS và API trên danh sách của OMC — <b>lỗi AS-IS</b> (" + KT2 + " §2)",
     "R2.15 khoá ITL ID (840/840 nối) · R3.7 rule nhóm / vendor (bảng dưới) · R3.8 vendor ⇒ HD: 67/75 thuần ở HỌC, 7 ĐỔI ở GIỮ, 17 vendor ở &gt; 1 nhóm ⇒ HD kèm tab · R3.9 GI toàn Nợ, ba nhóm chi phí gần toàn Có · R4.9 38 vendor GL ngoài <code>IX.VEN</code> · " + KTD,
     "PLT có tới 12/2025 ⇒ ⛔ tập THÊM"],
], ["loại", "AS-IS (cũ)", "rule mới", "đo theo tháng"]) + """
<p><b>Rule ứng viên đã khai thác</b> (<code>WO-443</code>, chủ CHƯA duyệt — ⛔ rule nào bật). ĐỦ = 100% ở HỌC (≥ 5 dòng) và 100% ở GIỮ (≥ 1 dòng); số dòng = dòng mồ côi nối sổ, nhãn Final của ảnh 23/11.</p>
""" + bang([20, 14, 14, 18, 14, 20], RULE_KT, ["đơn vị nhãn", "rule ĐỦ · CHƯA KIỂM · TRƯỢT", "HỌC: phủ / dòng", "GIỮ: phủ đúng / dòng", "GIỮ: còn cho người", "THÊM: đúng / dòng (chỉ báo)"]) + ul(
    f"Σ 7 khối KT1 ở GIỮ: rule ĐỦ phủ đúng <b>{n(KT1_GIU_DUNG)}</b>/{n(KT1_GIU)} ô (dòng × khối) = {pct(KT1_GIU_DUNG, KT1_GIU)}; còn {n(KT1_GIU - KT1_GIU_DUNG)} ô cho mô hình đề xuất / người. Σ rule KT1: 197 = ĐỦ 50 · CHƯA KIỂM 51 · TRƯỢT 96 (<code>ung_vien_kt1.json</code>).",
    "Cột “nghiêm” của KT1 (tính cả dòng GIỮ có Final mặc định là sai): HD 19/22 · Loại GD 1/2 · CDT1 1/4 · Hoá đơn <b>0/9</b> — rule Hoá đơn chỉ đúng khi bỏ dòng mặc định; rule <code>chieu=CO ⇒ Tạm ứng</code> là lệch chọn (BG-444 §6).",
    "KT2 nhãn = vendor (ID Payee <code>VD…</code>): ĐỦ 15 · CHƯA KIỂM 19 · TRƯỢT 15; GIỮ phủ 57/325 dòng · THÊM 65/554 (" + KT2 + " §4.2). Σ rule KT2: 90 = ĐỦ 35 · CHƯA 33 · TRƯỢT 22.",
    "Rule chỉ mang BĂM (token · TK · Source) ⇒ chủ duyệt theo số liệu; Loại GD vào = <code>chieu=NO ⇒ Thu tiền</code> đúng 593/593 · 213/213 · 1.240/1.240 dòng (HỌC · GIỮ · THÊM).",
) + """
<p><b>Quy tắc AS-IS theo khối</b> — cột L1 cấp Classifying · mặc định khi người gõ “Input here” · số ô <b>người gõ · mặc định</b> theo ba tập tháng
(ô Final mà Classifying = <i>Need to manual input</i>; nguồn """ + NGUON_VSL + """).</p>
""" + bang([19, 22, 15, 15, 14, 15], hang_khoi, ["khối", "cột L1 (vị trí · tên)", "mặc định “Input here”", "HỌC gõ · mđ", "GIỮ gõ · mđ", "THÊM gõ · mđ"]) + """
<p><b>Theo tháng</b> — 23 kỳ của ảnh 26/08, nhóm cột theo ba tập QC-3 (nguồn """ + NGUON_VSL + """; “–” = khoá ⛔ có trong JSON ở kỳ ấy, chưa đo).</p>
""" + bang_thang() + ul(
    f"Tập training thật (ô người gõ giá trị khác mặc định): HỌC <b>{n(AG['HỌC']['o_go_that'])}</b> · GIỮ <b>{n(AG['GIỮ']['o_go_that'])}</b> · THÊM <b>{n(AG['THÊM']['o_go_that'])}</b> "
    f"= <b>{n(G)}</b> ô. " + BAR + ":76 ghi “[Inference] ≈ 30.800 (chưa đo trực tiếp)” — số đo trực tiếp có sẵn: <b>" + n(G) + "</b> (Đ2: bằng chứng dương).",
    f"Ô mặc định — loại khỏi tập học theo R3.5: HỌC {n(AG['HỌC']['o_mac_dinh'])} · GIỮ {n(AG['GIỮ']['o_mac_dinh'])} · THÊM {n(AG['THÊM']['o_mac_dinh'])} = {n(M_)} ô "
    f"({pct(M_, G + M_)} của {n(G + M_)} ô người điền — khớp “42% mặc định” ở " + BAR + ":76).",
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
TONG_HANG = [
    ["dòng giao dịch — ảnh 26/08, 23 kỳ"],
    ["dòng sổ <code>ITL Ledge</code>", n(T["co"]), "mẫu số của mọi % dưới đây trừ khi ghi khác · " + NGUON_VSL],
    ["map kiểu NOW: Classifying HD có mã (VLOOKUP trả)", f"{n(T['map_now'])} · {pct(T['map_now'], T['co'])}", "VLOOKUP ⛔ kiểm tiền ⇒ gồm dòng ghép sai tiền"],
    ["map kiểu FLS: ghép chắc hình A·B·C", f"<b>{n(T['map_fls'])}</b> · {pct(T['map_fls'], T['co'])}", f"khớp “2.700/9.967 (27,1%)” ở {BAR}:76; đẩy người D·E·F: {n(T['day_nguoi'])} dòng"],
    ["tập training — ô Final 7 khối"],
    ["người gõ giá trị thật", f"<b>{n(G)}</b>", f"HỌC {n(AG['HỌC']['o_go_that'])} · GIỮ {n(AG['GIỮ']['o_go_that'])} · THÊM {n(AG['THÊM']['o_go_that'])} (ô)"],
    ["mặc định (loại khỏi học)", n(M_), f"HỌC {n(AG['HỌC']['o_mac_dinh'])} · GIỮ {n(AG['GIỮ']['o_mac_dinh'])} · THÊM {n(AG['THÊM']['o_mac_dinh'])} (ô)"],
    ["FLS tái hiện Final (parity)", f"{n(T['o_parity_khop'])}/{n(T['o_parity'])}", "ô; tái hiện CÔNG THỨC, ⛔ phải là map nhãn mới"],
    ["đo live khác ảnh (⛔ cộng chéo)"],
    ["L1 sống 02/12 (KT1)", "3.549 / 13.153 · 27,0%", f"dòng L1 có ID PMLine, tới 2026-12; mồ côi 9.604 — {KT1} §1"],
    ["FPM §7.6 — đọc L1 live", "3.301 / 9.767 · 33,8%", f"dòng ghép được PM; 6.466 ⛔ ghép (4.940 RA · 1.493 VÀO · 34 ⛔ số) — <code>{FPM[6:-7]}:664–676</code>"],
    ["US-KT-037", "3.344 / 9.808", "dòng có Số CT đã có ID PMLine — <code>Ket-qua-US-KT-037…md:10–12</code>"],
    ["staging 30/11 — engine <code>pm_join</code>", "A·B·C 2.872", "dòng: A 2.438 · B 30 · C 404 (" + BAR + ":63)"],
    ["rule ứng viên (WO-443) — chủ CHƯA duyệt"],
    ["KT1: rule bank mồ côi, 7 khối", "197 = 50 · 51 · 96", "ĐỦ · CHƯA KIỂM · TRƯỢT (rule) — <code>ung_vien_kt1.json</code>"],
    ["KT1: ô GIỮ phủ đúng bởi rule ĐỦ", f"{n(KT1_GIU_DUNG)} / {n(KT1_GIU)} · {pct(KT1_GIU_DUNG, KT1_GIU)}", "ô = dòng mồ côi nối sổ × khối, tháng 10–12/2025 (bảng §7.1.1.3)"],
    ["KT2: rule bank ⇒ nhóm PLT · vendor", "90 = 35 · 33 · 22", f"nhóm: ĐỦ 20, GIỮ phủ 129/356 dòng GL; vendor: ĐỦ 15, GIỮ phủ 57/325 — {KT2} §4 · §8"],
    ["KT3: rule bank ⇒ loại H1000", "ĐỦ 11 · CHƯA 7 · TRƯỢT 0", f"NIS 8 · INT 2 · COM 0 · PIT 1 rule ĐỦ — {KT3} §3–5"],
    ["nghiệm thu QC-1 (HD1 v3.1.0)"],
    ["tháng đạt “mapping 100%, giống quá khứ”", "0 / 23", "dòng 1-1 đủ ở " + str(D["dat_hd1"]["so_ky_dat"]) + "/23 kỳ; tự sinh chỉ đo được 2026-03 (AP v3.2.3 §5.3.3)"],
    ["rule đã BẬT", "0", "chủ chưa duyệt rule ứng viên nào (QC-4)"],
]
LYDO = [
    ["① · ② bank tiền RA"],
    ["mồ côi RA ⛔ lệnh", "4.940 dòng (ảnh) · 7.478 dòng Có (L1 sống)",
     "PM ⛔ phủ: 509/3.674 dòng lệnh (13,9%) chưa có <code>Reference number</code> (" + FPM + ":193; US-KT-037 đo 530/3.703 — <code>:13–14</code>); "
     "⛔ giải thích hết bằng 5 loại ⛔ qua lệnh (" + FPM + ":691, <code>GAP-ITL-29</code>). Rule ĐỦ HD phủ đúng 233/859 dòng GIỮ ⇒ 626 dòng còn lại (" + KT1 + " §5)",
     "mô hình đề xuất + người (M3)"],
    ["hình D · E · F · R3.4", f"{n(T['day_nguoi'])} dòng (ảnh)",
     "N×M ⛔ đoán; khác tiền tệ; Σ lệch ngoài dung sai (AP v3.2.3 §4.3.1). R3.4 tiền bằng + ngày ± 7: đúng 1 ứng viên HỌC 91/1.702 · GIỮ 81/793 dòng; HD khớp 80/87 · 48/78 ⇒ <b>dưới 100%</b> ⇒ ⛔ qua QC-1 (" + KT1 + " §6)",
     "chỉ làm gợi ý cho người"],
    ["mã PM trong Diễn giải xung đột / ⛔ tồn tại", "B 119 · C 390 dòng", "Σ ba tập (" + KT1 + " §3); nhóm A khớp HD 8/8 · 2/3 · 24/27 ⇒ GIỮ chưa 100%", "người"],
    ["mã dùng lại", "289 dòng PM", "75 Reference number dùng cho nhiều PM line — VLOOKUP bỏ im lặng (" + FPM + ":193); TO-BE đưa hàng chờ (R2.6)", "chưa đo lại"],
    ["③ ⛔ qua lệnh"],
    ["tiền VÀO — HD", "1.493 dòng (ảnh)", "Loại GD map được (<code>chieu=NO ⇒ Thu tiền</code> GIỮ 213/213); HD: <code>Check list mapping</code> là văn bản 8 hàng, ⛔ bảng mẫu ⇒ chỉ rule token (" + KT1 + " §4)", "rule HD theo token + người"],
    ["phí bank", "1.052 · 560 · 3.192 dòng", "mẫu token + chiều Có cho 12 · 13 · 24 nhãn HD khác nhau ⇒ <b>mẫu yếu</b>, ⛔ rule (" + KT1 + " §4)", "cần thêm đặc trưng (TK · Source)"],
    ["nhãn khó (mọi loại)"],
    ["ID Payee", "463 / 12.886 ô", "engine phủ 3,6% (AP v3.2.3 §4.5.3.2); mặc định <code>VD0</code> " + pct_md["id_payee"] + " ô người điền; KT1: 1 rule ĐỦ, GIỮ 10/551 dòng", "người (G1)"],
    ["Hoá đơn", "11.354 ô engine ⛔ điền", "đường dẫn Drive (<code>QĐ-ITL-67</code>) ⇒ ⛔ suy được; mặc định <code>Nợ hoá đơn</code> " + pct_md["invoice"] + "; KT1: 9 rule ĐỦ nhưng nghiêm 0/9 · THÊM 0 dòng học được", "⛔ agent"],
    ["Kỳ DV", "7.589 · 7.596 ô gõ", "⛔ mặc định cứng (GAP-ORA-06); KT1 nhãn K±n: GIỮ phủ đúng 55/1.005 · 8/1.004 dòng", "dạng rule: chưa chốt"],
    ["④ · ⑤ H1000 · PLT"],
    ["bank lương ↔ H1000", "70 cặp tháng × loại",
     "Σ tháng × loại khớp 9/70; theo Số CT 165/172; bank có HD lương mà ⛔ dòng tổng H1000: 40 · 38 · 380 Số CT (HỌC · GIỮ · THÊM); H1000 ⛔ có 2026-01…09; COM 0 rule ĐỦ (" + KT3 + ")", "chủ (M4)"],
    ["PLT — nhóm · vendor", "356 · 325 dòng GL GIỮ",
     "rule nhóm phủ GIỮ 129/356 (GI 49/59 · OMC 29/138 · SC 50/107 · PS 1/48 · API 0/4); vendor 57/325; 1.383 dòng GL Final mặc định <code>OGA</code> loại khỏi học; 38 vendor · 144 dòng GL ngoài <code>IX.VEN</code>; network PS chưa đo (IMPORTRANGE đứt) (" + KT2 + ")", "mô hình đề xuất + người"],
    ["PLT — API · “Platform” · bộ thống kê", "20 dòng GL API",
     "API ⛔ sổ nguồn, HỌC 13 &lt; 5 ⇒ ⛔ rule; “Platform” chỉ là hậu tố tên tab; “bộ thống kê” = <code>Source (Looker)</code> hay <code>Vendor &amp; Network Mapping</code> — bằng chứng ngang nhau (" + KT2 + " §0 · §1.4)", "chủ (M5)"],
    ["agent hiện có (mọi loại)"],
    ["skill A1 · A2.01–03 · A3", "4 skill", "<code>loai: lam</code> — chép số của công cụ, ⛔ đọc nội dung (đo 02/12, <code>TIEN_DO.md:317</code>) ⇒ phần “map” hôm nay là MÃ, ⛔ agent", "thay bằng R1–R4"],
]
LYDO_LA = [h for h in LYDO if len(h) > 1]

S115 = H("h4", "v330-1-1-5", "7.1.1.5", "KS: thống kê mapping và loại agent chưa map được — tại sao") + """
<p><b>Tổng số</b> — ba nghĩa của “đã mapping” + rule ứng viên (Đ4: mỗi số nói nó đếm gì).</p>
""" + bang([34, 18, 48], TONG_HANG, ["phép đếm", "số", "đếm gì · nguồn"]) + """
<p><b>Agent chưa map được loại nào — và tại sao.</b> Mỗi lý do trỏ số đo + tệp:dòng; ⛔ đo ⇒ ghi “chưa đo” + ai đo.</p>
""" + bang([18, 14, 42, 26], LYDO, ["loại", "quy mô", "tại sao — số đo · nguồn", "ai đo / bước kế"]) + ul(
    "Đọc nhanh: map chắc = nhóm ① A·B·C (<b>" + n(T["map_fls"]) + "</b> dòng) + Loại GD tiền VÀO (rule chiều) + H1000 (mang sẵn HD). "
    "Phần lớn còn lại là mồ côi RA: rule ứng viên chỉ phủ đúng " + pct(KT1_GIU_DUNG, KT1_GIU) + " ô ở GIỮ ⇒ phần mô hình + người vẫn lớn.",
    f"{len(LYDO_LA)} lý do trong 5 nhóm; mỗi lý do có số đo của repo hoặc của <code>WO-443</code> (KT1 · KT2 · KT3).",
)

# ═══════════════════════════════ §7.1.2 nguồn + chờ KT ═══════════════════════════════
S12 = H("h3", "v330-1-2", "7.1.2", "KS: nguồn số và phần chờ kết quả khai thác rule (WO-443)") + """
<p>Nháp 1 (sáng 02/12) chỉ dùng số repo; bản cuối thêm KT1 · KT2 · KT3 theo báo của orchestrator (cả ba đã được orchestrator soát; dòng băm chéo bằng nhau).</p>
""" + bang([14, 18, 34, 34], [
    ["KT1 · <code>BG-444</code>", "ĐÃ TÍCH HỢP (sha ở BG-448)", "R2.9 · R3.1 · R3.2 · R3.3 · R3.4 ⇒ §7.1.1.1 ① ② ③ · §7.1.1.3 · §7.1.1.5",
     "nhãn Final từ ảnh 23/11 (ADJUSTED sống treo) ⇒ 53.046 ô Manual · 42% chưa đối chiếu; GIỮ nhỏ (1.006 dòng mồ côi nối sổ)"],
    ["KT2 · <code>BG-445</code>", "ĐÃ TÍCH HỢP (sha ở BG-448)", "nguồn MID 3 · tên nhóm · ITL ID · R3.7–R3.9 · R4.9 ⇒ §7.1.1.1 ② ⑤ · §7.1.1.3 · §7.1.1.5 PLT", "phía bank = GL dán giá trị của sổ P&amp;L (⛔ <code>ITL Ledge</code> sống); bản <code>[COPY]</code> 13/11; PS <code>Source (Looker)</code> đứt"],
    ["KT3 · <code>BG-446</code>", "ĐÃ TÍCH HỢP (sha ở BG-448)", "phạm vi H1000 · tiêu đề · đếm hai lần · R3.10 · R4.10 ⇒ §7.1.1.1 ④ + lương ② · §7.1.1.3 · §7.1.1.5",
     "phía ADJUSTED chưa đọc được (503/timeout); nhãn từ ảnh 23/11"],
], ["phiếu", "trạng thái", "điền vào", "giới hạn"]) + """
<details><summary>Để soát: nguồn từng số và cách đo lại (agent đọc)</summary>
""" + ul(
    "Số tính lại mỗi lần sinh từ <code>docs/ITL/_tools/voi_so_luong.json</code> (bản khai <code>MONG_SO</code> trong <code>docs/ITL/_tools/sinh_ap_voi_v330.py</code>; JSON đổi ⇒ bộ sinh ĐỎ). "
    "Tạo lại JSON: <code>python tools/do_voi_so_luong.py</code> (ảnh <code>tests/fixture/</code>, ⛔ cần kho).",
    "Định nghĩa: <code>o_go_that</code> · <code>o_mac_dinh</code> · <code>o_trong</code> · <code>o_de</code> — <code>tools/do_voi_so_luong.py:645–656</code>; "
    "<code>map_now</code> — <code>:641–643</code>; <code>map_fls</code> · <code>day_nguoi</code> — <code>:706–719</code>.",
    "Chép từ tệp (số dòng nêu cạnh số): <code>FLS-Process-PM-den-ITL.md</code> · <code>Ket-qua-US-KT-037-Ma-lenh-trong-dien-giai.md</code> · <code>AP32_luong_co_ban.md</code> · "
    "<code>ERD-P100-Ledger.md</code> · <code>BON_AGENT_RULES_2026-12-02.md</code> (bản <code>1ee7f84</code>) · <code>TIEN_DO.md</code> · AP v3.2.3 §4.3.1 · §4.5.3.2 · §5.3.3.",
    "Số KT1 · KT3: <code>docs/ITL/02_BA/khai_thac_rule/KT1_bank_pm_mo_coi.md</code> · <code>ung_vien_kt1.json</code> (nhánh <code>…-isp/KT1</code>) · "
    "<code>KT3_h1000.md</code> (nhánh <code>…-isp/KT3</code>; bảng rule dùng biến thể nhãn “Final HD ảnh 23/11”, §3–5 đầu). Dòng băm chéo ba phiên: <code>h:d810bc3415</code> (KT1 = KT3).",
    "Số KT2: <code>docs/ITL/02_BA/khai_thac_rule/KT2_plt.md</code> · <code>ung_vien_kt2.json</code> (nhánh <code>…-isp/KT2</code>); dòng băm chéo <code>h:d810bc3415</code> = KT1 = KT3 (orchestrator so).",
) + "</details>\n"

# ═══════════════════════════════ §7.1.3 câu cho chủ ═══════════════════════════════
OD = '<span class="badge built">DECIDED · orchestrator 02/12</span>'
S13 = H("h3", "v330-1-3", "7.1.3", "SYSTEM: câu cho chủ — phương án, được và mất") + bang([22, 26, 26, 26], [
    ["<b>M1</b> KPI “đã mapping” dùng số nào",
     f"★<b>A · dòng ghép chắc FLS (A·B·C)</b> — {n(T['map_fls'])}/{n(T['co'])}<br><i>được:</i> kiểm cả tiền · cùng nghĩa với QC-1<br><i>mất:</i> thấp hơn số NOW; chưa tính dòng gán bằng rule A3 " + QUYET,
     f"<b>B · NOW VLOOKUP có mã</b> — {n(T['map_now'])}<br><i>được:</i> số kế toán quen<br><i>mất:</i> ⛔ kiểm tiền ⇒ gồm dòng ghép sai " + BAC,
     f"<b>C · ô Final ≠ mặc định</b> — {n(G)} ô<br><i>được:</i> đo cả phần người gõ<br><i>mất:</i> đếm ô ⛔ đếm dòng; lẫn nhãn người với nhãn máy " + BAC],
    ["<b>M2</b> Số Part của mục này",
     "★<b>A · Part 7 đúng số chủ gọi; Part 6 trống</b><br><i>mất:</i> cổng <code>toc-tree-check</code> ĐỎ (Part ⛔ liền · 6 Part &gt; 5) " + OD,
     "<b>B · Part 6</b><br><i>được:</i> cây liền<br><i>mất:</i> lệch số chủ gọi (§7.1.1) " + BAC,
     "<b>C · v4.0.0 dồn lại ≤ 5 Part</b><br><i>được:</i> cổng xanh<br><i>mất:</i> đổi số mọi mục chủ đã đọc " + BAC],
    ["<b>M3</b> dòng mồ côi RA — gán nhãn bằng gì",
     f"★<b>A · rule ứng viên WO-443 đã duyệt trước, mô hình đề xuất phần còn lại, người duyệt</b><br><i>mất:</i> rule ĐỦ chỉ phủ đúng {pct(KT1_GIU_DUNG, KT1_GIU)} ô GIỮ ⇒ phần mô hình + người lớn; rule chỉ mang băm " + QUYET,
     "<b>B · mô hình gán ngay</b><br><i>được:</i> nhanh<br><i>mất:</i> trái “mã làm, mô hình đề xuất”; ⛔ có độ khớp đo trước " + BAC,
     "<b>C · người gắn nhãn mẫu 200 dòng trước</b><br><i>được:</i> nhãn sạch<br><i>mất:</i> tốn công kế toán; mẫu nhỏ " + BAC],
    ["<b>M4</b> H1000 và bank lương là CÙNG giao dịch (KT3) — ITL lấy dòng nào",
     "★<b>A · dòng bank là dòng ITL; H1000 cấp nhãn HD · CDT1 (phân bổ) ghép theo Số CT</b><br><i>được:</i> Σ tiền theo sao kê, ⛔ đếm hai lần<br><i>mất:</i> 2026-01…09 ⛔ có H1000 ⇒ nhãn lương tháng ấy vẫn cần nguồn khác " + QUYET,
     "<b>B · dòng H1000 là dòng ITL; loại dòng bank lương</b><br><i>được:</i> phân bổ chi tiết sẵn<br><i>mất:</i> 701 dòng H1000 ⛔ Số CT; Σ lệch 7/172 Số CT; mất dấu sao kê " + BAC,
     "<b>C · giữ cả hai</b><br><i>mất:</i> đếm hai lần lương · PIT · bảo hiểm [Inference của KT3] " + BAC],
    ["<b>M5</b> khoá ghép PLT ↔ bank (KT2)",
     "★<b>A · dùng ITL ID chữ kế toán điền, cờ khi ID Payee Final ≠ Payee của MID 3</b><br><i>được:</i> 840/840 nối, 0 trỏ &gt; 1<br><i>mất:</i> độ phủ = độ chăm điền của kế toán; GL nhóm ⛔ ITL ID ở MID 3: 842 dòng " + QUYET,
     "<b>B · ghép theo tiền + ngày</b><br><i>mất:</i> PS tiền lệch 133/133 cặp; GI ngày lệch &gt; 7 ở 70 cặp " + BAC,
     "<b>C · A2 dựng lại khoá từ <code>Source (Looker)</code> + bảng tra vendor (R2.14)</b><br><i>được:</i> ⛔ phụ thuộc người điền<br><i>mất:</i> chưa dựng; PS Looker đứt ở bản <code>[COPY]</code> " + BAC],
], ["câu", "phương án khuyến nghị", "phương án 2", "phương án 3"]) + ul(
    "Câu mở KT2 (⛔ đoán): “bộ thống kê để mapping” là <code>Source (Looker)</code> hay <code>Vendor &amp; Network Mapping</code> · “Platform” là nhóm nào · API có sổ nguồn riêng không.",
    "Điều làm đổi ý M1: khi A3 bật rule qua QC-1, KPI = A + dòng gán bằng rule đã bật (vẫn đếm dòng, có tên rule).",
    "Điều làm đổi ý M3: đọc sống ADJUSTED cho thấy phần lớn nhãn Final của dòng mồ côi là công thức MID chứ ⛔ người gõ ⇒ tập học phải đổi trước khi chọn.",
    "Điều làm đổi ý M4: chủ xác nhận sổ ADJUSTED đã loại dòng bank lương khỏi <code>ITL Ledge</code> (khi ấy ⛔ đếm hai lần trong AS-IS) — KT3 chưa đọc được phía ADJUSTED.",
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
           "§7.1.1.5 thống kê + lý do chưa map được · §7.1.2 nguồn + trạng thái <code>WO-443</code> · §7.1.3 câu chủ M1–M5. "
           "<b>Tích hợp khai thác rule</b>: KT1 (<code>BG-444</code>, 197 rule ứng viên bank mồ côi — 50 ĐỦ · 51 CHƯA KIỂM · 96 TRƯỢT; R2.9 = 0 cột PC11; <code>Check list mapping</code> là văn bản) · "
           "KT3 (<code>BG-446</code>, H1000 ≡ bank lương theo Số CT 165/172 ⇒ câu M4 đếm hai lần); KT2 (<code>BG-445</code>, PLT: ITL ID khoá chữ 840/840 nối; rule nhóm GIỮ phủ 129/356; PS · API của ALLOCATED STATUS đếm trên danh sách OMC — lỗi AS-IS ⇒ câu M5); PS = Profit Share (QC-5). "
           f"Số tính lại từ <code>voi_so_luong.json</code> khi sinh (khai <code>MONG_SO</code>); tập training đo trực tiếp <b>{n(G)}</b> ô (thay “≈ 30.800 [Inference]” của RULES). "
           "<b>Part 6 để trống</b> (số Part theo số chủ gọi — orchestrator duyệt phương án A 02/12; <code>toc-tree-check</code> ĐỎ có tên: 6 Part &gt; 5 · Part ⛔ liền). Bản tự đứng chỉ Part 7: <code>Voi-Mapping-ITL-7.1.1_2026-12-02.html</code>. Part 1–5 giữ nguyên: đơn vị cũ ⛔ đổi thân, trừ bảng đếm §1.4.1 + chỉ mục §1.4.2 do máy sinh lại và §5.5 (đơn vị cuối) mất đuôi <code>&lt;/main&gt;</code> — bộ sinh so chữ, ⛔ đổi, giữ <code>approved</code>; "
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


def loc_css(css: str, than: str) -> str:
    """Giữ quy tắc CSS mà tệp tự đứng cần: bộ chọn ⛔ có lớp, hoặc mọi lớp của nó có trong `than` (để ≤ 80 KB)."""
    lop = {c for x in re.findall(r'class="([^"]+)"', than) for c in x.split()}
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

    def giu(sel: str) -> bool:
        return all(c in lop for c in re.findall(r"\.([A-Za-z][\w-]*)", sel))

    ra, i = [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0:
            break
        sel = css[i:j].strip()
        if sel.startswith("@"):
            d, k = 1, j + 1
            while d:
                d += {"{": 1, "}": -1}.get(css[k], 0)
                k += 1
            trong = loc_css(css[j + 1:k - 1], than)
            if trong.strip():
                ra.append(f"{sel}{{{trong}}}")
            i = k
            continue
        k = css.index("}", j)
        if giu(sel):
            ra.append(re.sub(r"\s+", " ", css[i:k + 1].strip()))
        i = k + 1
    return "\n".join(ra)


def main() -> int:
    s = trang()
    if chung_minh(s):
        return 1
    if "--kho" in sys.argv:
        return 0
    RA.write_text(s, encoding="utf-8")
    print(f"✅ đã ghi {RA.relative_to(GOC)} · {len(s):,} byte")
    p7 = s[s.index('<h2 class="part-divider">Part 7'):s.index("</main>")]
    css = loc_css(s[s.index("<style>") + 7:s.index("</style>")], p7)
    le = ("<!doctype html>\n<!-- Voi-Mapping-ITL-7.1.1 · trích Part 7 của " + RA.name + " · sinh bởi docs/ITL/_tools/sinh_ap_voi_v330.py -->\n"
          '<html lang="vi"><head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
          "<title>Voi Mapping ITL</title>\n<style>" + css + "</style>\n</head><body>\n"
          "<h1>Voi mapping ITL — §7.1.1 · AP Voi FLS v3.3.0</h1>\n"
          f"<p class=\"note\">Trích nguyên Part 7 của <code>{RA.name}</code> (cùng thân, cùng băm). Bản đầy đủ Part 1–7 nằm ở tệp ấy; liên kết § sang Part 1–5 chỉ đọc được ở bản đầy đủ.</p>\n"
          + p7 + "\n</body></html>\n")
    if len(le.encode("utf-8")) > 80 * 1024:
        raise SystemExit(f"⛔ tệp tự đứng {len(le.encode('utf-8')):,} byte > 80 KB")
    RA_LE.write_text(le, encoding="utf-8")
    print(f"✅ đã ghi {RA_LE.relative_to(GOC)} · {len(le.encode('utf-8')):,} byte")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
