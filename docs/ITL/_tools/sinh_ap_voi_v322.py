#!/usr/bin/env python3
"""Sinh AP Voi FLS v3.2.2 — v3.2.1 (chủ duyệt layout 7 màn 30/11) + quyết định chủ C1–C8 (QĐ-ITL-152) + vòng học từ lịch sử nối
(QĐ-ITL-153) + rủi ro A2.04 đã đo. v3.2.1 ĐÓNG BĂNG (bản `d299474` chủ đã xem). Diff báo so với v3.2.1 (`MONG_*_V321`).

Gốc v3.2.1:

Chủ 30/11: *"trong AP cần có giao diện dự kiến cho luồng tôi đã mô tả"* ⇒ §4.5.4 thành 5 màn SVG theo khung app staging
(`docs/ITL/_tools/ve_man_v321.py`); hai wireframe `<pre>` của v3.2.0 (§4.5.2.5 · §4.5.4.1) bị gỡ. v3.2.0 đóng băng.
Bộ sinh dựng từ v3.1.2 (như v3.2.0) rồi BÁO hash diff với v3.2.0 (thêm / đổi / gỡ — `MONG_*_V320`).

Gốc v3.2.0:

Lời chủ 30/11 *(nguyên văn ở §4.5.1.1 của bản sinh ra)*: kế toán đẩy CSV (bank txns · FPS · PLT · H1000) → hệ thống nạp →
agent xử lý → agent trả output → kế toán check · sửa · duyệt → ITL adjust + daily CCR.

⭐ Cách làm *(apr-build-ap §A.14 · §A.16)*: đọc NGUYÊN tệp v3.1.2 đã đóng băng; chèn cây mới §4.5.1–§4.5.5 ĐÚNG ở
ranh giới — ngay trước `Part 5` — nên thân §4.5 cũ chỉ khác khoảng trắng; đổi đầu trang + chỉ mục còn nợ.
CHỨNG MINH *(Đ5: khai `mong` trước, khác ⇒ ĐỎ cả hai chiều)*:
  · đơn vị ĐỔI THÂN = đúng `MONG_DOI_THAN` (chỉ mục còn nợ §1.4.2 — máy sinh lại);
  · đơn vị THÊM = đúng `MONG_THEM` (25 đơn vị mới, mọi cái `review`);
  · §4.5 (`s5-1`) đổi TIÊU ĐỀ ⇒ hạ `review` *(băm thân giữ nguyên — tác giả ⛔ tự ký lại `approved`)*;
  · mọi đơn vị cũ khác giữ `approved · 2026-11-16`, băm khớp.
⛔ Giá trị dữ liệu thật: chỉ TÊN CỘT + SỐ ĐẾM (đo 30/11 bằng SA chỉ-đọc, ghi ở §4.5.2.1).
"""
from __future__ import annotations

import glob
import importlib.util
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ve_man_v322 as VM  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
TRUOC = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.1.2_ISP-Correction_2026-11-16.html"
RA = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.2_Quyet-chu-Vong-hoc_2026-11-30.html"
V321 = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.1_Man-du-kien_2026-11-30.html"
V320 = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.0_Luong-Ke-toan-Tai-CSV_2026-11-30.html"
NGAY = "2026-11-30"
MONG_DOI_THAN = {"s1-4-1", "s1-4-2"}    # bảng đếm trạng thái + chỉ mục còn nợ — máy sinh lại (đo: lần chạy đầu ĐỎ vì thiếu s1-4-1)
MONG_HA_REVIEW = {"s5-1"}               # §4.5 đổi tiêu đề ⇒ hạ review
# ── so với v3.2.1 (bản chủ đã xem, d299474 — khai TRƯỚC khi chạy, Đ5) ──
MONG_THEM_V321 = {"v322-3-5"}
MONG_GO_V321: set[str] = set()
MONG_DOI_V321 = {"s1-4-1", "s1-4-2",                                  # bảng đếm + chỉ mục (89 → 90 đơn vị)
                 "v32-1", "v32-1-1", "v32-1-2", "v32-1-3",            # CCR tháng · bảng 10 quyết định
                 "v32-2-2", "v32-2-3", "v32-2-4",                     # A1 nhận họ · T2/T8 · luật mượn + PLT
                 "v32-3-1", "v32-3-3", "v32-3-4",                     # C3 · rủi ro A2.04 · C6
                 "v32-4", "v321-4-1", "v321-4-2", "v321-4-3", "v321-4-4", "v321-4-5",   # 7 màn chỉnh theo C1–C8 + ghi chú duyệt layout
                 "v32-5", "v32-5-1", "v32-5-2", "v32-5-3", "v32-5-4"}  # persona · UF-3.10 · AC24/25 · lưới · C1–C8 DECIDED


def _apc():
    p = glob.glob(str(Path.home() / ".claude/skills/synced/*/apr-build-ap/references/ap-status-check.py"))
    if len(p) != 1:
        raise SystemExit(f"⛔ tìm thấy {len(p)} bản ap-status-check.py (mong đúng 1)")
    s = importlib.util.spec_from_file_location("apc", p[0])
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


APC = _apc()


def thay(s: str, a: str, b: str, n: int = 1) -> str:
    k = s.count(a)
    if k != n:
        raise SystemExit(f"⛔ chuỗi gặp {k} lần (mong {n}): {a[:90]!r}")
    return s.replace(a, b)


def H(tag: str, id_: str, so: str, ten: str) -> str:
    """Heading mới: `review`, băm điền sau (TBD)."""
    return (f'<{tag} id="{id_}" data-st="review" data-st-on="{NGAY}" data-st-hash="TBD">'
            f'§{so} {ten}</{tag}>\n')


def bang(cols: list[int], hang: list[list[str]], dau: list[str] | None = None, cls: str = "") -> str:
    assert sum(cols) == 100, cols
    c = "".join(f'<col style="width:{w}%">' for w in cols)
    o = [f'<div class="tw"><table{(" class=" + chr(34) + cls + chr(34)) if cls else ""} style="table-layout:fixed">',
         f"<colgroup>{c}</colgroup>"]
    if dau:
        o.append("<tr>" + "".join(f"<th>{x}</th>" for x in dau) + "</tr>")
    for h in hang:
        if len(h) == 1:
            o.append(f'<tr><th colspan="{len(cols)}" style="text-align:left">{h[0]}</th></tr>')
            continue
        assert len(h) == len(cols), (len(h), h[0])
        tr = '<tr class="recommended">' if h[0].startswith("★") else "<tr>"
        o.append(tr + "".join(f"<td>{x.lstrip('★')}</td>" for x in h) + "</tr>")
    o.append("</table></div>\n")
    return "\n".join(o)


def ul(*xs: str) -> str:
    return "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"


def ctl(x: str) -> str:
    return f'<span class="ctl">{x}</span>'


QUYET = '<span class="badge tbd">RECOMMENDED</span>'
DEC = '<span class="badge built">DECIDED · 2026-11-30</span>'
BAC = '<span class="badge miss">REJECTED</span>'
DE = '<span class="badge miss">PROPOSED</span>'

# ═══════════════════════════════════════ §4.5.1 ═══════════════════════════════════════
S1 = H("h3", "v32-1", "4.5.1", "SYSTEM: v3.2 — luồng vận hành đầu tiên của kế toán " + DE) + """
<p>v3.2 thêm <b>một đường dùng thật</b> lên trên mọi thứ v3.1.2 đã duyệt: kế toán tải tệp CSV, hệ thống nạp, bốn agent
chạy trên lô vừa nạp, kế toán xem · sửa · ký, rồi hệ thống sinh <b>ITL adjust</b> và <b>CCR tháng</b>.</p>
<ul><li>Mọi đơn vị v3.1.2 giữ nguyên thân; cây này đứng trong §4.5 vì nó là thiết kế chưa dựng (§A.11).</li>
<li>Nó <b>sửa</b> một câu đã duyệt: §5.3.1 <i>“Agent chỉ vào sau khi HD1 và HD2 đạt”</i> — chủ 30/11 cho agent vào ngay, ở mức
<b>G1 gợi ý</b> (§4.5.3.4); HD1/HD2 vẫn là cổng của bản <b>tự động</b> (G2+).</li>
<li>Nó <b>nới</b> <code>QĐ-ITL-109</code> (F04 ⛔ ô nhập) đúng một chỗ: chỉ nhận tệp <b>đã chuẩn hoá</b> dạng RI, ⛔ sao kê thô (§4.5.2.2).</li></ul>
"""
S1_1 = H("h4", "v32-1-1", "4.5.1.1", "SYSTEM: lời chủ 30/11 và phạm vi") + """
<blockquote><i>“Kế toán hôm nay có thể lên hệ thống, input vào các Raw data (FPS, PLT, H1000), sau đó hệ thống có 4 agents chạy
và đưa ra kết quả, kế toán chỉnh sửa và duyệt.”</i><br><i>“… FPS, PLT và H1000 mục tiêu là tự động đồng bộ sang, thay vì phải
đẩy tay file RI lên (RI cũng có đủ các dữ liệu này, định dạng csv). Vậy nên hệ thống lên thì phải có phần cho đẩy tay data lên
và ra được ITL adjust và daily CCR.”</i> — chủ, 2026-11-30.</blockquote>
""" + bang([18, 41, 41], [
    ["v3.2 gồm", "tải CSV bốn họ (bank txns · FPS · H1000 · PLT) → soát → ảnh chỉ-thêm → job chạy A1→A4 trên lô → màn duyệt lô → "
     "ITL adjust (sổ + tệp) · CCR tháng (bản ký)", "đường <b>tay</b>: một người bấm, mỗi lô một lần chạy"],
    ["ngoài v3.2", "đồng bộ <b>tự động</b> từ FPS / H1000 / PLT (mục tiêu kế tiếp — cùng hợp đồng lô, đổi đường vào) · ghi ngược "
     "Google Sheets (<code>QĐ-ITL-34</code>) · cắt Gsheet (HD4) · AP/AR (Q5)", "khung lô ở đây là chỗ cắm đường tự động, ⛔ dựng lại"],
    ["giữ nguyên", "<code>fls_itl</code> chỉ-thêm (INV-I08) · lớp sửa có actor (<code>ghi_tay.py</code>) · <code>PM_COT_RIENG_TU</code> · "
     "ký tháng tỷ giá C7/F5 · ký bản IX.TMP C13/F7 · cổng A4", "v3.2 chỉ <b>gọi</b> các cái đã có"],
], ["", "nội dung", "ghi chú"]) + """
<p><b>Đính chính có số đo</b> (Đ1 — tìm cả hai nơi): câu <i>“RI cũng có đủ các dữ liệu này”</i> đúng cho <b>bank + FPS</b>, ⛔ đúng
cho <b>H1000 · PLT</b>. Đo 30/11 bằng SA chỉ-đọc: workbook RI (<code>ITL … File 1/2 (RAW)</code>) có <b>16</b> tab, <b>0</b> tab tên
chứa <code>H1000</code> · <code>PIT</code> · <code>NIS</code> · <code>Platform</code>; H1000 nằm ở workbook <code>H1000 Ledger (APERO-HR Allocate HD_FS1)</code>
(108 tab), PLT ở <code>Report I General Ledger | P&amp;L Report</code>. ⇒ v3.2 nhận <b>bốn họ tệp</b>, ⛔ một tệp RI (§4.5.2.2).</p>
<p><b>Chủ chốt 30/11</b> (trả lời C1–C8 qua orchestrator, ghi sổ <code>QĐ-ITL-152</code>) — mỗi dòng là một quyết định đã vào thân AP này:</p>
""" + bang([5, 47, 48], [
    ["1", "<i>“P100 và FPS là một”</i>", "một họ <b>FPS</b> = RI › <code>PM_Unpivot</code> (§4.5.2.1)"],
    ["2", "<i>“Tôi sẽ tự chuẩn bị 4 file RI (bank txns, FPS, PLT và H1000) … chạy ra được ITL Adjust và CCR tháng.”</i>", "đầu ra = ITL adjust + <b>CCR tháng</b> (cột theo ngày trong tháng) · chủ chịu trách nhiệm 4 tệp nguồn"],
    ["3", "<i>“Tôi cũng sẽ là người chạy agents.”</i>", "C3: nút " + ctl("Chạy agent") + ", chủ bấm, trần $1,50 / lô"],
    ["4", "<i>“Mỗi lần tải lên là 1 lô, agents tự define nó là data thuộc gì.”</i>", "C2: một lô = n tệp; nhận họ là việc của <b>A1</b> — vân tay tất định trước, mô hình khi mơ hồ (§4.5.2.2)"],
    ["5", "<i>“Nếu thiếu thì sẽ báo và lấy của liền kề gần nhất trước đó …”</i>", "<b>luật mượn kỳ liền trước</b> (§4.5.2.4) · AC24 · UF-3.10 · trạng thái trên màn (a)(b)(f)"],
    ["6", "<i>“Round này đang là test, chưa phải fleet eval, chỉ chạy 2 model là Sonnet 5.5 và Opus 5.5.”</i>", "vòng 1 = test, 2 mô hình; fleet eval 5 vòng (phần cuối AC21) = PROPOSED giai đoạn sau"],
    ["7", "<i>“Đồng ý đề xuất”</i> (nhóm B)", "C1 95 % / 50 % · C6 G1 (chủ xác nhận sửa nghĩa §5.3.1) · C8 cột email PI vào <code>PM_COT_RIENG_TU</code> · <b>xử lý dữ liệu một ngày ≤ 5 phút</b> (AC22)"],
    ["8", "<i>“Tạm bỏ qua email duyệt, chỉ dùng 1 account GM (HondurasGesha), sau tôi sẽ phân quyền qua SSO sau.”</i>", "C4: <b>một tài khoản chung</b> cho sửa và mọi chữ ký; SSO + vai = PROPOSED (§4.5.4.4)"],
    ["9", "nhóm C <i>“đồng ý”</i>", "vòng này ⛔ tệp thứ 5 ⇒ EBT · EBA · DIF <i>chưa đo được</i> (⛔ 0) · bỏ 2024-10..12 khỏi bộ thử · MCP sau · chuyển dự án GCP vào tổ chức Apero trước go-live · PR #2 sau khi chủ duyệt AP/ISP v3.2.1"],
    ["10", "C5: chủ tự chuẩn bị tệp PLT", "v3.2 <b>nạp</b> tệp PLT chủ tải (⛔ MID 3); chủ chịu trách nhiệm nguồn là số thô"],
], ["#", "lời chủ", "vào AP ở đâu"])
SVG = """<svg viewBox="0 0 1120 470" width="100%" role="img" aria-label="luồng một ngày">
<defs><marker id="m4512" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
<path d="M0,0 L10,5 L0,10 z" fill="#6b7280"/></marker></defs>
<g font-size="11">
<rect class="zone" x="4" y="6" width="1112" height="104"/><text x="12" y="24" font-weight="700">KẾ TOÁN</text>
<rect class="zone" x="4" y="120" width="1112" height="104"/><text x="12" y="138" font-weight="700">WEB FLS · RP</text>
<rect class="zone" x="4" y="234" width="1112" height="104"/><text x="12" y="252" font-weight="700">JOB · SI · KS</text>
<rect class="zone" x="4" y="348" width="1112" height="104"/><text x="12" y="366" font-weight="700">KHO · DW</text>
</g>
<g font-size="11.5">
<rect class="box" x="130" y="36" width="200" height="56" rx="6"/><text x="142" y="58">① tải 4 họ CSV</text><text x="142" y="76">bank · FPS · H1000 · PLT</text>
<rect class="box" x="380" y="36" width="200" height="56" rx="6"/><text x="392" y="58">③ bấm Chạy agent</text><text x="392" y="76">(trần USD hiện sẵn)</text>
<rect class="box" x="630" y="36" width="200" height="56" rx="6"/><text x="642" y="58">④ xem · sửa · ký lô</text><text x="642" y="76">nhận / sửa / bỏ đề xuất</text>
<rect class="box" x="880" y="36" width="210" height="56" rx="6"/><text x="892" y="58">⑤ tải ITL adjust</text><text x="892" y="76">+ CCR tháng đã ký</text>
<rect class="box" x="130" y="150" width="200" height="56" rx="6"/><text x="142" y="172">F04 › Tải CSV</text><text x="142" y="190">② soát T1–T8</text>
<rect class="box" x="380" y="150" width="200" height="56" rx="6"/><text x="392" y="172">F04 › lô ĐÃ NẠP</text><text x="392" y="190">tạo lượt chạy job</text>
<rect class="box" x="630" y="150" width="200" height="56" rx="6"/><text x="642" y="172">F10 › Duyệt lô</text><text x="642" y="190">engine | agent | người</text>
<rect class="box" x="880" y="150" width="210" height="56" rx="6"/><text x="892" y="172">F10 › Đầu ra</text><text x="892" y="190">nút Tải · Ký bản</text>
<rect class="box" x="130" y="264" width="200" height="56" rx="6"/><text x="142" y="286">JOB nạp lô</text><text x="142" y="304">ảnh + engine tất định</text>
<rect class="box" x="380" y="264" width="200" height="56" rx="6"/><text x="392" y="286">JOB A1→A2→A3→A4</text><text x="392" y="304">trên đúng lô_id</text>
<rect class="box" x="880" y="264" width="210" height="56" rx="6"/><text x="892" y="286">JOB sinh đầu ra</text><text x="892" y="304">sau ký kỳ</text>
<rect class="box" x="130" y="378" width="200" height="56" rx="6"/><text x="142" y="400">ảnh chỉ-thêm</text><text x="142" y="418">lô_id · vân tay</text>
<rect class="box" x="380" y="378" width="200" height="56" rx="6"/><text x="392" y="400">fls_agent_vong / _goi</text><text x="392" y="418">đề xuất có lý do</text>
<rect class="box" x="630" y="378" width="200" height="56" rx="6"/><text x="642" y="400">lớp sửa có actor</text><text x="642" y="418">fls_adjustment · ký lô</text>
<rect class="box" x="880" y="378" width="210" height="56" rx="6"/><text x="892" y="400">IX.TMP · IX.CCR</text><text x="892" y="418">bản ký theo kỳ / ngày</text>
</g>
<g class="ln" marker-end="url(#m4512)">
<line x1="230" y1="92" x2="230" y2="148"/><line x1="230" y1="206" x2="230" y2="262"/><line x1="230" y1="320" x2="230" y2="376"/>
<line x1="480" y1="92" x2="480" y2="148"/><line x1="480" y1="206" x2="480" y2="262"/><line x1="480" y1="320" x2="480" y2="376"/>
<line x1="730" y1="92" x2="730" y2="148"/><line x1="730" y1="206" x2="730" y2="376"/>
<line x1="985" y1="92" x2="985" y2="148"/><line x1="985" y1="206" x2="985" y2="262"/><line x1="985" y1="320" x2="985" y2="376"/>
<line x1="330" y1="64" x2="378" y2="64"/><line x1="580" y1="64" x2="628" y2="64"/><line x1="830" y1="64" x2="878" y2="64"/>
</g></svg>"""
S1_2 = H("h4", "v32-1-2", "4.5.1.2", "SYSTEM: hình luồng một ngày") + f"""
<p class="fig-cap"><strong>Figure 4.5.1.2</strong> — <strong>SYSTEM:</strong> một ngày của kế toán qua bốn tầng, cột ①→⑤.</p>
<ul class="fig-notes"><li>Mũi tên chỉ đi dọc giữa tầng kề nhau hoặc ngang trong một tầng (§A.32); mũi ④ đi qua làn JOB <b>trống</b> — sửa/ký là
web ghi kho trực tiếp, nhẹ, ⛔ cần job.</li><li>Cột ① và ③ có hộp ở JOB vì nạp và chạy chuỗi là việc nặng (bài học WO-387: chuỗi ⛔ chạy trong một yêu cầu HTTP).</li>
<li>Tên tầng dùng mã thành phần của Figure 1.1: RP (màn) · SI · KS (agent + cổng) · DW (kho).</li></ul>
{SVG}
"""
S1_3 = H("h4", "v32-1-3", "4.5.1.3", "SYSTEM: hiện trạng đã đo — cái có, cái thiếu") + """
<p>Đo trên nhánh làm việc <code>cc2c40f</code> và các nhánh bước chưa gộp, 30/11. Mỗi số nói nó đếm gì (Đ4).</p>
""" + bang([20, 40, 40], [
    ["nạp", "bước 05 nạp nguồn sống từ Sheets: L1 <b>14.265</b> dòng = canon 12.785 + loại 124 + rỗng 1.356 · PM <b>3.909</b> dòng · "
     "64 sheet <code>R |</code> = 10.769 dòng; chạy lại ⛔ nhân đôi (<code>ON CONFLICT (content_key) DO NOTHING</code>, <code>itl_repo.py:75-80</code>)",
     "⛔ đường tải tệp: F04 ⛔ có ô nhập (<code>QĐ-ITL-109</code>) · ảnh <code>fls_chup</code> mỗi lần một <code>chup_id</code> mới, <b>⛔ khử trùng theo vân tay</b> "
     "(<code>chup.py:29</code>) · H1000 · PLT: <b>0</b> adapter nạp (chỉ ảnh đóng băng <code>tools/khuon_dong_bang/hr_ledger_*.py</code> · <code>gi_*.py</code>)"],
    ["agent", "4 agent × 4 skill = 16 skill (<code>fls/agent/skill/</code>); vòng thật 29/11 qua OpenRouter: ô độc lập 557/557 · vòng tròn 74/74 · "
     "A4 4/4 — agent <b>chỉ chép số engine</b>", "agent ⛔ đề xuất ô nào engine để trống · A2.04 ghép theo nội dung (G0 bóng) sai 36–43 %, nối "
     "8–13 ca phải-để-người mỗi bể ⇒ WO-379 chặn tất định (<code>chan_phai_nguoi.py</code>, nhánh <code>isp/A204</code>, chưa gộp)"],
    ["bộ thử tháng", "WO-375: 23 tháng <code>2025-01</code>→<code>2026-11</code>, ô so <b>90.258</b> = 12.894 dòng × 7 khối; engine điền khớp người "
     "<b>15.798</b> (17,5 %) · lệch <b>1</b> · máy ⛔ điền <b>74.385</b> · dòng khớp trọn 7 ô <b>1/12.894</b>", "mới chạy mô hình GIẢ (23/23 tháng, $0); "
     "vòng thật chờ chủ (BG-376 §C3)"],
    ["duyệt · ký", "lớp sửa <code>ghi_tay.py</code> (actor bắt buộc, chỉ-thêm <code>fls_adjustment</code> + <code>fls_journal</code>) · ký tháng tỷ giá "
     "<code>POST /config/fx/{yyyymm}/sign</code> · ký bản <code>POST /report/snapshot/{ky}/sign</code> (IX.TMP)", "⛔ màn duyệt <b>theo lô</b> · ⛔ ký lô · "
     "O11: mọi token hợp lệ ký được, một token chung ⇒ một tên đứng sau mọi chữ ký (staging <code>--che-do ghi --nguoi-ky</code>)"],
    ["đầu ra", "Daily Report 3 = RP.PL (<code>fls/bao_cao/bao_cao.py</code>) khớp A-CCR <b>35.542/35.542</b> ô; CCR DIF ≤ 1.000 trên <b>695/695</b> "
     "(TK × ngày) của bộ tháng", "⛔ bộ xuất ITL adjust ra tệp · ⛔ bản CCR tháng ký được · WO-387 (job chạy chuỗi HD2 + đưa IX.TMP) <b>MO</b>, chưa có mã"],
], ["", "CÓ (đo)", "THIẾU — v3.2 lấp"])

# ═══════════════════════════════════════ §4.5.2 ═══════════════════════════════════════
S2 = H("h3", "v32-2", "4.5.2", "RI: tải CSV — lược đồ, soát, ảnh chỉ-thêm " + DE) + """
<p>Đường vào mới của Agent 1 (<b>RI</b>): một <b>lô</b> = nhiều tệp CSV của một kỳ, mỗi tệp được nhận diện họ theo <b>dấu vân tay
tiêu đề</b> (tập tên cột), ⛔ theo tên tệp. Nạp đi qua đúng lằn ảnh chụp đang có (<code>fls_chup*</code> + bản khai), thêm <code>lo_id</code> và vân tay nội dung.</p>
"""
S2_1 = H("h4", "v32-2-1", "4.5.2.1", "RI: lược đồ đo được — bốn họ × cột") + """
<p>Đo 30/11, SA chỉ-đọc, <b>chỉ tên cột + số đếm</b>. <i>Rộng</i> = số ô của hàng tiêu đề (kể cả ô trống giữa) · <i>có tên</i> = ô tiêu đề khác rỗng ·
<i>dòng</i> = dòng dữ liệu đã đo ở nguồn ghi bên cạnh (⛔ số hàng lưới).</p>
""" + bang([10, 23, 9, 9, 15, 34], [
    ["bank", "RI › <code>Transaction Mapping L1</code>", "3", "38 · 36", "14.265 (bước 05, 30/11)",
     "0 Ngày chứng từ · 1 Số chứng từ · 2 Diễn giải · 3 Đơn vị tiền tệ · 4 PS Nợ · 5 PS Có · 6 Tài khoản · 7 Loại giao dịch (Payment Type) · "
     "8–10 ID PELine/PILine – Nội dung · 11 Pháp nhân thanh toán · 12–17 ID PMSlip · <b>ID PMLine</b> · PESlip · PELine · PISlip · PILine · "
     "18 Budget Code (HDCode) · 19 Chủ dự toán (CDT1) · 20 Chủ dự toán * · 21 Status_Final · 22–23 bắt đầu/kết thúc dịch vụ · 24 Mã đối tác (ID Payee) · "
     "25–26 <i>trống</i> · 27–28 bắt đầu/kết thúc (lần 2) · 29 File đính kèm: Hóa đơn · 30 Khác · 31 Ghi chú · 32 LE · 33–36 MID I DoubleCheck LE ×4 · 37 No"],
    ["bank (dạng 7)", "RI › <code>Transaction Original</code> · <code>[Importrange]1.2 Ledger 112</code> · <code>1.1 Ledger 111</code>", "2",
     "7 · 7 / 8 · 8 / 9 · 9", "chưa đo", "7 cột lõi = cột 0–6 của L1 · Ledger 112 thêm <code>Source</code> · Ledger 111 thêm <code>Source</code> + <code>Number</code>"],
    ["FPS", "RI › <code>[Importrange]PM_Unpivot</code> (+ <code>PE_Unpivot</code> · <code>PI_Unpivot</code>)", "2", "28 · 28 (PE 23 · 23 · PI 24 · 24)",
     "PM 3.909 (bước 05)", "Timestamp · <b>Email Address ⛔</b> · Loại giao dịch (Payment Type) · ID PELine/PILine – Nội dung ×3 · Pháp nhân thanh toán · "
     "Nội dung giao dịch nhập khi lập lệnh ở bank · Currency · Transaction Amount · Ngân hàng · Chi nhánh · Số tài khoản · Tên tài khoản · Ghi chú · "
     "ID PMSlip · <b>ID PMLine</b> · ID PESlip · PELine · PISlip · PILine · HDCode · CDT1 · Chủ dự toán * · Status_Final · <b>Reference number</b> · "
     "Status_Log · Check trùng ID PMLine. PI còn cột <code>Email cấp quản lý/ liên quan PI</code> (câu C8)"],
    ["H1000", "<code>H1000 Ledger</code> › <code>1.3 Ledger NIS/INT/COM 2025</code> + <code>1.3 Ledger PIT 2025</code>", "3", "37 · 37 (mỗi tab)",
     "NIS 7.585 · PIT 2.520 (khuôn <code>hr_ledger_2025</code>, đo 19/11)", "cột 0–23 <b>trùng tên, trùng thứ tự</b> cột 0–23 của L1 · 24 Hóa đơn · 25 Khác · 26 Ghi chú · "
     "27–31 lặp · 32 LE · 33–36 MID I DoubleCheck LE ×4. ⇒ H1000 = <b>dạng L1 bỏ ID Payee</b>: dùng lại bộ đọc L1, ⛔ adapter mới từ đầu"],
    ["PLT", "<code>Report I General Ledger | P&amp;L Report</code> › <code>CFA2 | MID 3 | {GI,OMC} Platform Data Ledger</code>", "7", "30 · 30",
     "chưa đo", "Số chứng từ · Diễn giải · Tài khoản · HDCode · CDT1 · bắt đầu/kết thúc DV · ID Payee · Hóa đơn · Khác · LE · No Transactions Per Vendor · "
     "ITL ID · Đơn vị tiền tệ · PE/PM Amount · PE/PM Cash Date · 12 cột phân bổ 6 pháp nhân × PE/PM. ⚠ tab OMC ghi <code>Diễn OMCải</code> (lỗi tìm-thay AS-IS) · "
     "⚠ MID 3 là tab <b>đã tính</b>, ⛔ nguồn thô — nguồn thô Looker (PD 103–104) · SC · PS (105–106) <b>chưa đo</b> ⇒ câu C5"],
], ["họ", "nguồn AS-IS đo", "hàng tiêu đề", "rộng · có tên", "dòng", "cột (vị trí 0-based · tên)"]) + """
<ul class="tbl-notes"><li>Tên trùng trong một tệp (L1: <code>Thời điểm bắt đầu…</code> ×2, <code>MID I DoubleCheck LE</code> ×4) ⇒ soát đọc theo <b>vị trí</b> sau khi
khớp vân tay, ⛔ theo tên (T3).</li><li><code>[Importrange]PC11_Entry Data</code>: hàng 1–5 chỉ có <b>1</b> ô chữ ⇒ tiêu đề <b>⛔ đo được</b> (Đ5: ĐỎ, ⛔ "không có cột") —
PC ngoài v3.2 như §4.1 đã ghi.</li><li>Xuất CSV của một tab giữ cả các hàng trên tiêu đề (L1: 2 hàng · H1000: 2 hàng · PLT: 6 hàng) ⇒ soát <b>tìm</b> hàng tiêu đề bằng vân tay trong
10 hàng đầu, ⛔ cố định số hàng.</li></ul>
"""
S2_2 = H("h4", "v32-2-2", "4.5.2.2", "RI: một tệp hay bốn họ tệp — phương án") + """
<p>Một <b>lô</b> nhận nhiều tệp; câu hỏi là đơn vị tải và đơn vị nạp.</p>
""" + bang([16, 28, 30, 26], [
    ["A · một tệp RI", "khớp lời chủ chữ-theo-chữ; một nút", "CSV chỉ chở <b>một</b> tab ⇒ ⛔ chở được L1 + PM + H1000 + PLT; H1000 · PLT ⛔ nằm trong RI (đo 30/11)",
     BAC + " — ⛔ làm được với CSV"],
    ["★B · một lô = n tệp, nhận họ theo vân tay tiêu đề", "kéo-thả một lần cả bộ; thiếu họ nào thấy ngay; mỗi họ một bản khai, đúng lằn ảnh chụp đang có",
     "<b>Mất:</b> phải giữ một bảng vân tay tiêu đề có version (IX.KHAI mở rộng); tệp lạ ⇒ ĐỎ, người phải gỡ", DEC + " — chủ: <i>mỗi lần tải lên là 1 lô</i>"],
    ["C · bốn lô riêng, mỗi họ một lô", "đơn giản cho máy", "agent cần bank + FPS cùng kỳ mới ghép được ⇒ phải ghép lô sau; kế toán bấm 4 lần", BAC + " — chuỗi agent cần cả bộ"],
    ["D · tệp zip", "một tệp", "thêm bước giải nén + một lớp lỗi; ⛔ hơn B về nghiệp vụ", BAC],
], ["phương án", "được", "mất", "phán"]) + """
<p><b>Dạng bank chấp nhận:</b> L1 (38 cột — bộ đọc <code>nap_that</code> đã đọc đúng dạng này; 5 khối AS-IS VLOOKUP trong L1 vào làm <i>Classifying</i>)
và dạng 7 cột (<code>Transaction Original</code>). ⛔ sao kê thô ngân hàng: lý do của <code>QĐ-ITL-109</code> (36 nguồn bóc ngày bằng công thức riêng ·
23 nguồn đổi dấu) nằm <b>trước</b> RI — RI đã chuẩn hoá ⇒ nới 109 ở đúng chỗ này, ⛔ mở lại rủi ro dấu.</p>
<p><b>Điều sẽ làm đổi ý:</b> nếu đường đồng bộ tự động đưa sẵn một tệp gộp có khoá họ ⇒ A trở lại được (cùng hợp đồng lô).</p>
<p><b>Ai nhận họ của từng tệp</b> — chủ 30/11: <i>“agents tự define nó là data thuộc gì”</i> ⇒ việc của <b>A1 (RI)</b>; cách làm:</p>
""" + bang([18, 28, 30, 24], [
    ["★A · vân tay tiêu đề tất định trước, mô hình A1 chỉ khi mơ hồ", "tệp quen (bank · FPS · H1000) nhận bằng mã, 0 token, lặp lại được; tệp lạ (PLT chủ tải lần đầu) vẫn được A1 nhận kèm lý do",
     "<b>Mất:</b> hai đường phải cùng hiện lý do trên màn (a) — cột <i>nhận bởi</i>; tệp A1 nhận lần đầu phải được ký vào IX.KHAI mới thành vân tay", QUYET],
    ["B · A1 mô hình nhận mọi tệp", "một đường", "tốn token mỗi lô; cùng tệp có thể ra hai họ ở hai lần chạy (⛔ tất định) — trái F0b", BAC],
    ["C · chỉ vân tay", "tất định tuyệt đối", "tệp PLT chủ tải chưa có bản khai ⇒ ĐỎ mãi tới khi Dev khai tay", BAC],
], ["phương án", "được", "mất", "phán"])
S2_3 = H("h4", "v32-2-3", "4.5.2.3", "RI: soát khi tải — luật T1–T8") + """
<p>Soát chạy <b>trước khi ghi một byte</b>; kết quả là báo cáo theo luật, mỗi dòng một tên luật + số dòng/cột. Luật nối vào cổng KS.RI đã có (S1–S8 + S10).</p>
""" + bang([8, 30, 32, 30], [
    ["T1", "nhận họ: vân tay tiêu đề khớp đúng <b>một</b> họ", "0 hoặc ≥ 2 họ khớp ⇒ ĐỎ (Đ5)", "tệp PE/PI không kèm PM ⇒ VÀNG ghi rõ"],
    ["T2", "cột <b>cấm</b>: <code>Email Address</code> (<code>PM_COT_RIENG_TU</code>)", "có ⇒ cột bị <b>bỏ trước khi đọc giá trị</b>, báo số cột đã bỏ; ⛔ một byte vào kho", "C8 chủ chốt 30/11: thêm <code>Email cấp quản lý/ liên quan PI</code>"],
    ["T3", "cột thiếu / thừa / đổi chỗ so bản khai họ", "thiếu cột khoá ⇒ ĐỎ nêu tên · thừa ⇒ VÀNG · đổi chỗ ⇒ ĐỎ", "khoá bank: Ngày · Số CT · Tiền tệ · PS Nợ · PS Có · TK; FPS: ID PMLine · Reference number"],
    ["T4", "kiểu: ngày đọc được · tiền là số · tiền tệ ∈ 5 mã", "ô hỏng ⇒ liệt kê (dòng, cột), ⛔ giá trị trong lời", "đúng luật S-* đang có"],
    ["T5", "kỳ: mọi dòng thuộc kỳ của lô", "dòng ngoài kỳ ⇒ VÀNG + số đếm; 0 dòng trong kỳ ⇒ ĐỎ", "Đ3: tập rỗng là kết quả"],
    ["T6", "trùng trong tệp và với kho", "trùng trong tệp ⇒ báo; trùng kho ⇒ <code>bo_qua_trung</code> = n", "chạy lại cùng tệp ⇒ 0 dòng mới"],
    ["T7", "mã hoá UTF-8, dấu phân cách, ≤ 20 MB · ≤ 50.000 dòng / tệp", "khác ⇒ ĐỎ trước khi đọc", "trần chủ chốt được"],
    ["T8", "đủ họ cho chuỗi agent: bank + FPS", "thiếu ⇒ nạp được, nút " + ctl("Chạy agent") + " khoá có lý do", "H1000 · PLT thiếu ⇒ luật mượn (§4.5.2.4)"],
], ["luật", "kiểm gì", "khác thì sao", "ghi chú"])
S2_4 = H("h4", "v32-2-4", "4.5.2.4", "RI: ảnh chỉ-thêm, vân tay, chạy lại và adapter H1000 · PLT") + ul(
    "Mỗi tệp đã soát xanh ⇒ một bản ghi ảnh trong lằn <code>fls_chup</code> (lằn mới <code>CSV-BANK</code> · <code>CSV-FPS</code> · <code>CSV-H1000</code> · "
    "<code>CSV-PLT</code>) với <code>chup_id</code>, <code>lo_id</code>, actor từ danh tính, và <b>vân tay</b> sha256 của nội dung đã chuẩn hoá.",
    "Chạy lại: cùng vân tay ⇒ ⛔ ảnh mới, trả lô cũ (<code>khong_doi</code>); khác vân tay cùng kỳ ⇒ ảnh mới, lô mới, lô cũ giữ nguyên để so.",
    "Nạp từ ảnh sang sổ dùng đúng đường đang có: <code>fls_itl</code> <code>ON CONFLICT (content_key) DO NOTHING</code> ⇒ dòng đã có nhảy qua, báo <code>bo_qua_trung</code>.",
    "Adapter <b>H1000</b>: dùng lại bộ đọc L1 với bản khai bỏ cột 24 (ID Payee); đợt = 5 pháp nhân × 5 loại như §4.5 PR.HR; Σ Có = Σ Nợ mỗi đợt.",
    "Adapter <b>PLT</b>: nạp đúng tệp chủ tải (C5 chủ chốt 30/11 — chủ chịu trách nhiệm tệp là số thô, ⛔ MID 3); lần đầu A1 nhận họ + chủ ký bản khai ⇒ từ lần sau là vân tay.",
) + """
<p><b>Luật mượn kỳ liền trước</b> (chủ 30/11: <i>“Nếu thiếu thì sẽ báo và lấy của liền kề gần nhất trước đó (ví dụ H1000 tháng 9 không có thì lấy của tháng 8, ngày hôm nay không có thì lấy của ngày hôm trước, tương tự cho PLT)”</i>):</p>
""" + ul(
    "Thiếu một họ (hoặc một kỳ trong họ) ⇒ <b>báo</b> VÀNG và lấy bản <b>gần nhất trước đó</b> đã nạp: theo <b>tháng</b> cho H1000 · PLT, theo <b>ngày</b> cho dữ liệu theo ngày (bank · FPS).",
    "Màn (a) và (b) ghi rõ <i>“đang dùng H1000 tháng 08 thay tháng 09 (lô L-…, vân tay …)”</i>; ⛔ mượn ngầm.",
    "Mọi dòng / ô đầu ra dựng trên bản mượn mang <b>cờ MƯỢN</b> (cột cờ ở ITL adjust · ghi chú ở bản ký CCR tháng).",
    "Lịch sử lô ghi <b>nguồn + vân tay</b> của bản mượn (bảng chỉ-thêm) ⇒ truy lại được bản nào đã dùng.",
    "⛔ có bản nào trước đó ⇒ <b>ĐỎ có tên</b> (<i>“chưa từng nạp H1000”</i>), ⛔ coi là 0, ⛔ chạy tiếp như đủ.",
    "bank + FPS của chính kỳ vẫn bắt buộc cho chuỗi agent (T8) — mượn ngày trước chỉ lấp một ngày thiếu, ⛔ thay cả kỳ.",
)
# ═══════════════════════════════════════ §4.5.3 ═══════════════════════════════════════
S3 = H("h3", "v32-3", "4.5.3", "SI: nạp → job chạy chuỗi A1→A4 trên lô " + DE) + """
<p>Sau khi một lô <b>ĐÃ NẠP</b>, chuỗi bốn agent chạy <b>trên đúng lô ấy</b> trong một Cloud Run <b>Job</b> cùng ảnh với web (khung của WO-387,
thêm tham số <code>--lo &lt;lo_id&gt;</code>). Kết quả ghi bảng chỉ-thêm <code>fls_agent_vong</code> · <code>fls_agent_goi</code> (WO-383) kèm <code>lo_id</code>.</p>
"""
S3_1 = H("h4", "v32-3-1", "4.5.3.1", "SI: ai kích chạy chuỗi — phương án") + bang([18, 28, 30, 24], [
    ["★A · nút " + ctl("Chạy agent") + " sau khi nạp", "người thấy trần USD + thời gian trước khi bấm; chạy lại một lô có chủ đích; đúng mức G1",
     "<b>Mất:</b> thêm một cú bấm; quên bấm ⇒ lô nằm chờ (F03 hiện lô chưa chạy)", DEC + " — chủ bấm"],
    ["B · tự chạy ngay khi nạp xong", "0 cú bấm", "tốn tiền mô hình cho cả lô nạp thử / nạp sai; khó dừng", BAC + " — v3.2 còn nạp thử nhiều"],
    ["C · theo lịch (đêm)", "gom nhiều lô", "kế toán chờ đến sáng mai mới thấy kết quả; ⛔ hợp 'hôm nay'", BAC + " — giữ cho bản tự động"],
], ["phương án", "được", "mất", "phán"]) + """
<ul><li>Web chỉ <b>tạo lượt chạy</b> (một dòng <code>fls_agent_vong</code> trạng thái <code>CHO</code>) rồi gọi API Job; ⛔ chạy chuỗi trong yêu cầu HTTP.</li>
<li>Job đọc <code>lo_id</code>, chạy A1→A4, ghi trạng thái <code>CHAY → XONG | LOI(bước)</code>; chạy lại cùng lô ⇒ lượt mới, đề xuất cũ giữ nguyên để so.</li>
<li>Trần USD mỗi lô $1,50 (C3, chủ giữ được quyền đổi); vượt trần ⇒ dừng, trạng thái <code>LOI(tran_usd)</code>, đề xuất đã ra vẫn xem được.</li>
<li><b>Vòng 1 = test, hai mô hình</b> (chủ 30/11): Sonnet 5.5 và Opus 5.5 — chủ chọn mô hình ở màn Agent chạy; fleet eval nhiều vòng = PROPOSED giai đoạn sau.</li></ul>
<p><b>Điều sẽ làm đổi ý:</b> khi đường đồng bộ tự động chạy và độ đúng G1 đạt AC21 ba tháng liền ⇒ chuyển B.</p>
"""
S3_2 = H("h4", "v32-3-2", "4.5.3.2", "SI: phần engine giữ và phần agent đề xuất — đo trên bộ tháng") + """
<p>Luật F0b (Voi trang 2): cái gì tất định thì <b>mã</b> làm, agent chỉ làm phần ⛔ tất định và <b>đề xuất</b>, người chốt. Bảng dưới là Σ 23 tháng
của WO-375 (<code>REPORT_THANG.md:33-41</code>); "người điền" = ô Final ≠ rỗng.</p>
""" + bang([13, 14, 11, 11, 11, 15, 25], [
    ["hd", "FLS <code>pm_join</code>", "12.893", "2.778", "10.115", "★agent đề xuất", "nguồn: chuỗi lệnh PM · Mapping Master · lịch sử cùng đối tác"],
    ["cdt1", "FLS <code>pm_join</code>", "12.887", "2.466", "10.420", "★agent đề xuất", "đi cùng hd (Mapping Master tra hd → CDT1)"],
    ["pay_type", "AS-IS VLOOKUP (L1 cột H)", "12.892", "3.549", "9.343", "★agent đề xuất", "tập đóng nhỏ ⇒ dễ đo độ đúng"],
    ["svc_start · svc_end", "AS-IS AB · AC", "12.887 · 12.886", "2.525 · 2.518", "10.362 · 10.368", "agent đề xuất (đợt 2)", "phụ thuộc tháng dịch vụ trong nội dung lệnh"],
    ["id_payee", "AS-IS Y", "12.886", "463", "12.423", "người (G1)", "engine phủ 3,6 % ⇒ thiếu tín hiệu"],
    ["invoice", "AS-IS AD", "12.853", "1.499", "11.354", "⛔ agent", "là đường dẫn Drive (<code>QĐ-ITL-67</code>) ⇒ ⛔ suy được"],
    ["Σ 7 khối", "", "90.184", "15.798", "74.385", "3 khối đợt 1 = <b>29.878</b> ô trống", "đợt 2 thêm 20.730"],
], ["khối", "engine hôm nay", "người điền", "engine khớp", "engine ⛔ điền", "giao", "ghi chú"]) + """
<ul class="tbl-notes"><li>Engine điền mà người để trống: <b>0</b>; engine điền ≠ người: <b>1</b> (cdt1, 2025-01) ⇒ phần engine giữ nguyên, agent ⛔ ghi đè ô engine đã điền.</li>
<li>THANG-04: AS-IS VLOOKUP đang cạn (2026-10: 83/5.190 ô) ⇒ tỉ lệ engine khớp sẽ giảm theo thời gian; đề xuất agent là phần lấp, ⛔ phần thay engine.</li>
<li>Agent ⛔ thấy đáp án (AC-4 của WO-375: 0/1.859 dấu rò qua 552 lời gọi) — giữ nguyên luật ấy khi chạy trên lô thật.</li></ul>
"""
S3_3 = H("h4", "v32-3-3", "4.5.3.3", "KS: A4 soát lô và chặn ca phải-để-người") + ul(
    "A4 (mã thuần) chạy cuối chuỗi: Σ dòng ảnh = Σ dòng tệp theo họ · 4 vế · đề xuất chỉ nằm ở ô engine trống · mỗi đề xuất có nguồn + lý do + độ tin.",
    "Ca phải-để-người (dạng D · E · F · L3 — <code>pm_join.py:402-403,525-552</code>) bị <b>gỡ trước lời gọi mô hình</b> (<code>chan_phai_nguoi.py</code>, WO-379) ⇒ F10 hiện "
    "chúng ở cột <i>người</i>, ⛔ có đề xuất. Mong: <b>0</b> ca bị tự nối (đo 21 lượt mô hình giả 'nối hết': 0 · 0).",
    "A4 ĐỎ ⇒ lô vẫn xem được nhưng " + ctl("Ký lô") + " khoá, hiện tên phép soát.",
) + """
<p><b>Rủi ro đã đo, CHỦ CHẤP NHẬN 30/11</b> — A2.04 (ghép giao dịch ↔ lệnh theo nội dung) sau WO-379, vòng thật chủ chạy
(<code>docs/ITL/05_FleetEval/vong/MA_TRAN_OPENROUTER_2026-11-30_sau_WO379.md</code>, nhánh làm việc <code>@6928467</code>; OpenRouter <code>zdr: true</code>):</p>
""" + bang([16, 14, 14, 14, 14, 14, 14], [
    ["opus-5.5 · bể a", "65", "36", "0", "0 · 0", "0,4483 → <b>0,0</b>", "0,166 THẬT"],
    ["opus-5.5 · bể b", "65", "40", "1 · 0", "0 · 0", "0,4667 → <b>0,0333</b>", "0,177 THẬT"],
    ["sonnet-5.5 · bể a", "65", "36", "0", "0 · 0", "0,4828 → <b>0,0</b>", "0,110 THẬT"],
    ["sonnet-5.5 · bể b", "65", "40", "1 · 0", "0 · 0", "0,4667 → <b>0,0333</b>", "0,075 THẬT"],
], ["mô hình · bể", "ca (mẫu số)", "MÃ chặn trước mô hình", "nối đúng · sai", "phải-người · L3 bị nối", "recall phải-nối (trước → nay)", "USD (nguồn)"]) + ul(
    "<b>Bar 0 đạt</b> cả 4 ô (phải-để-người bị nối 8–12 → 0 · L3 → 0 · nối sai → 0) — nhưng <b>recall sụp 0,45–0,48 → 0,0–0,033</b>: mô hình gần như ⛔ nối ca nào.",
    "Hệ quả trên màn (d): lớp " + ctl("Có đề xuất") + " cho phép ghép giao dịch ↔ lệnh <b>gần rỗng ở vòng 1</b>; ca ghép dồn sang " + ctl("Cần người") + ".",
    "Chủ 30/11: <i>“Không sao, agents sẽ được học sau qua mỗi phiên, người lên hệ thống nối và ghi lại lịch sử, agents sẽ đọc và fleet. Tôi sẽ chuẩn bị thêm 1 bộ rules nối cho agents và gửi lại. Sau đó sẽ test sau”</i> ⇒ <b>ACCEPTED</b>; ⛔ bước sửa recall trên đường găng — thay bằng vòng học (§4.5.3.5).",
)
S3_4 = H("h4", "v32-3-4", "4.5.3.4", "SI: mức G cho bản đầu — phương án") + bang([16, 30, 30, 24], [
    ["G0 · bóng", "agent chạy, người ⛔ thấy đề xuất; đo độ đúng im lặng", "kế toán ⛔ được gì hôm nay — trái lời chủ", BAC],
    ["★G1 · gợi ý", "đề xuất hiện cạnh ô, người " + ctl("Nhận") + " / sửa / " + ctl("Bỏ") + "; mỗi cú là một nhãn đo độ đúng thật",
     "<b>Mất:</b> kế toán vẫn chạm mọi ô; tiết kiệm thời gian chỉ khi độ đúng cao", DEC + " — chủ xác nhận sửa nghĩa §5.3.1"],
    ["G2 · tự điền, người duyệt lô", "nhanh", "cần AC21 đạt trước; sai im lặng thành số báo cáo", BAC + " — sau khi G1 đạt AC21"],
    ["G3 · tự điền, ⛔ duyệt", "", "trái nguyên tắc người ký kỳ", BAC],
], ["mức", "được", "mất", "phán"]) + """
<p><b>Điều sẽ làm đổi ý:</b> độ đúng đề xuất ≥ X<sub>p</sub> trên ba tháng bộ thử <b>và</b> trên hai tuần dữ liệu thật (nhãn Nhận/Sửa/Bỏ) ⇒ mở G2 cho đúng khối đạt.</p>
"""

S3_5 = H("h4", "v322-3-5", "4.5.3.5", "SI: vòng học từ lịch sử nối của người + bộ luật nối của chủ " + DE) + """
<p>Chủ 30/11: người nối trên màn (d) và hệ thống ghi lịch sử; agent đọc lịch sử ấy ở các lô sau; fleet eval đo tiến bộ qua các phiên; chủ gửi thêm một bộ luật nối.</p>
""" + bang([18, 28, 30, 24], [
    ["★A · đọc lịch sử làm bằng chứng (truy hồi theo khoá)", "mỗi cú " + ctl("Nhận") + " · " + ctl("Sửa…") + " · " + ctl("Bỏ") + " ở F10 đã là một dòng lớp sửa có actor ⇒ thêm một hình chiếu <code>fls_hoc_noi</code> (ca · giá trị chốt · lý do · thời điểm · vân tay lô nguồn); A2/A3 lấy K ca gần nhất cùng đối tác / cùng khoá làm bằng chứng trong lời gọi",
     "<b>Mất:</b> chất lượng phụ thuộc lịch sử người ghi (nối sai cũng được học); lời gọi dài thêm K ca; phải có luật cắt thời gian để ⛔ tự chấm trên cái đã học", QUYET],
    ["B · fine-tune mô hình định kỳ trên lịch sử", "mô hình 'nhớ' luật ngầm", "trái F0b (⛔ fine-tune bước đầu); dữ liệu nhỏ; dữ liệu thật rời khỏi định tuyến ZDR; khó gỡ một ca sai đã học", BAC],
    ["C · nhét toàn bộ lịch sử vào lời gọi", "đơn giản", "token tăng theo thời gian; rò dữ liệu không cần; overfit vào ca trùng", BAC],
], ["phương án", "được", "mất", "phán"]) + ul(
    "<b>(a) Nơi lưu · chỉ-thêm:</b> lịch sử ⛔ ghi vào <code>fls_itl</code> (INV-I08 giữ nguyên). Nguồn sự thật = lớp sửa <code>fls_adjustment</code> + <code>fls_journal</code> (đã chỉ-thêm, có actor qua <code>ghi_tay.py</code>); "
    "<code>fls_hoc_noi</code> là bảng chỉ-thêm trỏ <code>fls_adjustment.id</code> + <code>lo_id</code> + vân tay lô — sửa lại một ca ⇒ dòng mới, dòng cũ giữ làm biên bản.",
    "<b>(b) Chống overfit khi chấm:</b> tập chấm tách theo <b>thời gian / lô</b> — một lượt chấm chỉ dùng lô <b>sau</b> mốc cắt của lịch sử agent được đọc; "
    "băm khoá ca trong lịch sử ∩ băm khoá ca trong tập chấm = ∅ (máy kiểm); một tháng <b>giữ riêng</b> (held-out, ⛔ bao giờ vào lịch sử) để đo tổng quát; report in mốc cắt + số ca loại vì đã học. Nối với AC23 (cách ly) · AC25.",
    "<b>(c) Riêng tư:</b> lịch sử chứa dữ liệu thật ⇒ vào lời gọi chỉ qua OpenRouter định tuyến <code>{&quot;data_collection&quot;: &quot;deny&quot;, &quot;zdr&quot;: true}</code> như hôm nay; chỉ gửi trường cần cho quyết định (khoá đối tác · nội dung đã rút · giá trị chốt · lý do); "
    "⛔ <code>PM_COT_RIENG_TU</code> (2 cột email) · ⛔ <code>Số tài khoản</code> / <code>Tên tài khoản</code> (giữ trong kho theo quyết 11/09, ⛔ cần cho quyết định nối).",
    "<b>Đo tiến bộ qua phiên:</b> fleet eval (PROPOSED — sau vòng test) in recall / nối sai / phải-người bị nối theo <b>phiên</b> trên tập giữ riêng; bar 0 (0 phải-người · 0 L3 · 0 nối sai) giữ nguyên là điều kiện cứng.",
    "<b>Bộ luật nối của chủ</b> (PROPOSED — chờ tệp của chủ): đặt ở skill A2 <code>fls/agent/skill/A2_PR_MAP/06_luat_noi_chu.md</code> (hoặc bảng cấu hình IX nếu luật có dạng bảng), "
    "có version; <b>checksum</b> in trên mọi report eval cạnh checksum skill (như <code>a8e6f4ec52a4b3db</code> của A2.04 hôm nay); luật ⛔ được nới chặn tất định của WO-379.",
)

# ═══════════════════════════════════════ §4.5.4 ═══════════════════════════════════════
def trang_thai(hang: list[list[str]]) -> str:
    return bang([16, 84], hang, ["trạng thái", "màn hiện gì"])


def hinh(so: str, nut: str, cap: str, notes: list[str], svg: str) -> str:
    return (f'<p class="fig-cap"><strong>Figure {so}</strong> — <strong>{nut}:</strong> {cap}</p>\n'
            '<ul class="fig-notes">' + "".join(f"<li>{x}</li>" for x in notes) + "</ul>\n" + svg + "\n")


S4 = H("h3", "v32-4", "4.5.4", "RP: màn dự kiến — tải, agent, duyệt và đầu ra " + DE) + """
<p>Lời chủ 30/11: <i>“trong AP cần có giao diện dự kiến cho luồng tôi đã mô tả”</i>. Năm mục dưới vẽ <b>mọi màn của sáu bước</b> trên đúng khung app staging
(<code>fls/web/tep/index.html</code>: thanh trên <code>FLS · Sổ ITL</code> · dải <code>Phạm vi</code> · hàng tab · thẻ), màu theo <code>tokens.css</code>, khổ 1440 px.</p>
<ul><li>Hai tab đổi/thêm so với app hôm nay: <span class='ctl'>④ Nạp sao kê · F04</span> đổi tên <span class='ctl'>④ Nạp nguồn · F04</span> (thêm thẻ <i>Tải CSV</i>) ·
thêm <span class='ctl'>⑦ Duyệt lô · F10</span> (dựng trên <code>man_agent.js</code> của WO-383, gộp màn ⑦ kết quả agent vào đây).</li>
<li>Dữ liệu trong hình là <b>giả</b> (tệp, số tiền, mã TK, người = tài khoản chung staging <code>HondurasGesha</code> theo C4); ⛔ số thật.</li>
<li><b>Chủ duyệt layout 7 màn của v3.2.1 ngày 30/11</b> (<i>“duyệt các màn đề xuất”</i>, cùng việc đổi tab ④ và thêm tab ⑦ — <code>QĐ-ITL-153</code>); v3.2.2 chỉnh nội dung theo quyết định C1–C8 (PLT nạp · dữ liệu mượn · một tài khoản chung · CCR tháng · EBT/EBA/DIF chưa đo được). Trạng thái đồng thuận các mục vẫn <code>review</code> tới khi chủ xem v3.2.2.</li>
<li>Mỗi màn kèm bảng ba trạng thái bắt buộc: <b>trống</b> · <b>lỗi</b> · <b>chờ người</b>. Nhãn nút trên hình = nhãn ở UF-3 (§4.5.5.1) = nhãn ở AC12–AC23 (§A.6).</li></ul>
"""
S4_1 = H("h4", "v321-4-1", "4.5.4.1", "RP: bản đồ màn — tab, màn, nút nối") + hinh("4.5.4.1", "RP", "sáu màn của luồng trên hai tab, nối bằng đúng nút người bấm.", [
    "Tầng TAB = nút trên hàng tab của app; tầng MÀN = trạng thái trong tab; tầng dưới = màn sẵn có ngoài luồng.",
    "Nhãn trên mũi tên = nút bấm (" + ctl("Nạp lô") + " · " + ctl("Chạy agent") + " · " + ctl("Mở Duyệt lô →") + " · " + ctl("Ký lô") + " · " + ctl("Ký kỳ") + "); mỗi hộp ghi Figure + bước UF-3 của nó.",
    "Khớp Figure 4.5.1.2: cột ①–② = Tải lô · Nạp, ③ = Agent chạy, ④ = Kết quả · sửa + Duyệt, ⑤ = Đầu ra.",
], VM.ban_do())
S4_2 = H("h4", "v321-4-2", "4.5.4.2", "RI: F04 › Tải CSV — tải lô và nạp") + hinh("4.5.4.2-a", "RI", "tải lô — thả n tệp, nhận họ theo vân tay, luật T1–T8 từng tệp.", [
    "Vùng thả + " + ctl("Chọn tệp…") + " · ô bốn họ (bank txns · FPS · H1000 · PLT) · bảng tệp: họ nhận ra · hàng tiêu đề · cột có tên · dòng · chip luật · kết quả.",
    "Dòng 🔒 riêng tư: cột <code>Email Address</code> bỏ trước khi đọc giá trị (T2). Một tệp ĐỎ ⇒ " + ctl("Nạp lô") + " khoá, có tên luật.",
], VM.f04_tai()) + hinh("4.5.4.2-b", "RI", "nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư.", [
    "Bảng theo họ: dòng tệp · dòng ảnh · vào sổ · trùng bỏ qua · loại (lý do); hàng Σ.",
    "Nạp lại cùng tệp ⇒ <i>không đổi</i>. " + ctl("Chạy agent") + " ở cuối, kèm trần USD.",
], VM.f04_nap()) + trang_thai([
    ["trống", "vùng thả + 4 họ đều <i>—</i>; " + ctl("Nạp lô") + " khoá với lời <i>chưa có tệp</i>."],
    ["lỗi", "tệp ĐỎ (T1 không nhận ra họ · T3 thiếu cột khoá · T7 mã hoá) — hàng đỏ có tên luật; job nạp lỗi ⇒ thanh đỏ + tên bước, " + ctl("Nạp lô") + " bấm lại được, ⛔ nhân đôi."],
    ["chờ người", "tệp VÀNG ⇒ ô <i>ghi chú bắt buộc</i> trước khi nạp; thiếu H1000 / PLT ⇒ VÀNG <i>“đang dùng H1000 tháng 08 thay tháng 09”</i> (luật mượn) — ⛔ có bản trước ⇒ ĐỎ có tên; thiếu bank hoặc FPS (T8) ⇒ " + ctl("Chạy agent") + " khoá có lý do."],
])
S4_3 = H("h4", "v321-4-3", "4.5.4.3", "SI: F04 › Agent chạy — dòng thời gian A1→A4") + hinh("4.5.4.3", "SI", "bốn agent trên một lô: trạng thái · thời gian · token · USD có nhãn nguồn · trần.", [
    "Mỗi hộp: trạng thái (CHỜ · ĐANG CHẠY · XONG · LỖI) · thời gian · token · USD; nhãn nguồn số tiền ghi rõ <i>OpenRouter báo</i> hay <i>mã thuần</i>.",
    "Thanh chi phí so với trần lô (C3); vượt ⇒ LỖI(tran_usd). Thẻ trái: ca phải-để-người bị chặn TRƯỚC mô hình (WO-379) theo dạng D · E · F · L3.",
    "Nhật ký job chỉ đọc; " + ctl("Chạy lại") + " mở khi lượt XONG/LỖI · " + ctl("Mở Duyệt lô →") + " mở khi A4 xong.",
], VM.f04_agent()) + trang_thai([
    ["trống", "lô chưa có lượt: bốn hộp CHỜ, chỉ " + ctl("Chạy agent") + " bấm được."],
    ["lỗi", "một hộp LỖI(bước) đỏ kèm dòng nhật ký; các gói trước giữ nguyên; " + ctl("Chạy lại") + " tạo lượt mới; LỖI(tran_usd) nói đã dùng bao nhiêu."],
    ["chờ người", "A4 ĐỎ ⇒ " + ctl("Mở Duyệt lô →") + " vẫn mở nhưng F10 hiện băng đỏ và " + ctl("Ký lô") + " khoá."],
])
S4_4 = H("h4", "v321-4-4", "4.5.4.4", "RP: F10 › kết quả, sửa và duyệt") + hinh("4.5.4.4-a", "RP", "kết quả · sửa — engine · agent · người cạnh nhau, bằng chứng và hộp sửa.", [
    "Lọc theo khối (7 chip) và lớp (" + ctl("Cần người") + " · " + ctl("Có đề xuất") + " · " + ctl("Đã chốt") + "); bảng hàng chờ người theo lớp ở dưới.",
    "Rail phải: đề xuất + độ tin + lý do một câu + nguồn; " + ctl("Nhận") + " · " + ctl("Sửa…") + " · " + ctl("Bỏ") + ". Hộp " + ctl("Sửa…") + ": Giá trị · Lý do (bắt buộc) · người sửa = tài khoản đăng nhập · " + ctl("Lưu") + ".",
    "Mọi ghi qua <code>ghi_tay.py</code> ⇒ <code>fls_adjustment</code> + <code>fls_journal</code>; ⛔ UPDATE <code>fls_itl</code>. Ca <i>phải người</i> ⛔ có " + ctl("Nhận") + ".",
], VM.f10_ket_qua()) + hinh("4.5.4.4-b", "RP", "duyệt — Ký lô theo điều kiện, Ký kỳ khi mọi lô đã ký, trạng thái sau ký.", [
    ctl("Ký lô") + " chỉ mở khi đủ bốn điều kiện; sau ký hiện người · giờ · vân tay; sửa sau ký ⇒ <code>CHUA_KY</code>.",
    ctl("Ký kỳ") + " đòi mọi lô đã ký + " + ctl("Ký tháng") + " ở F08. C4 chủ chốt 30/11: mọi chữ ký bằng <b>một tài khoản chung</b> <code>HondurasGesha</code>.",
], VM.f10_duyet()) + bang([18, 28, 30, 24], [
    ["★A · một tài khoản chung <code>HondurasGesha</code> (màn <code>/login</code> sẵn có sau IAP)", "0 việc mới; chủ chạy được ngay hôm nay", "<b>Mất:</b> actor = tài khoản chung ⇒ ⛔ biết ai sửa, ai ký; Ký lô và Ký kỳ cùng một người danh nghĩa — chấp nhận cho vòng test", DEC],
    ["B · SSO + vai <code>ke_toan</code> / <code>ke_toan_truong</code>", "actor = người thật; tách người sửa với người ký kỳ", "+1–2 bước (SSO, bảng vai); chủ: <i>“sau tôi sẽ phân quyền qua SSO sau”</i>", DE + " — giai đoạn sau"],
    ["C · hai người mỗi lô (maker-checker)", "kiểm chéo chặt", "đội kế toán nhỏ ⇒ nghẽn hằng ngày", BAC + " — xét lại khi có ≥ 3 kế toán"],
], ["phương án quyền", "được", "mất", "phán"]) + trang_thai([
    ["trống", "lô chưa có lượt agent: bảng chỉ cột engine + người, cột agent ghi <i>chưa chạy</i>; Duyệt hiện danh sách điều kiện còn thiếu."],
    ["lỗi", "ghi thất bại (409 ô phải-người · 403 chế độ đọc) ⇒ hộp đỏ có mã + lời, giá trị cũ giữ; A4 ĐỎ ⇒ băng đỏ trên đầu."],
    ["chờ người", "lớp " + ctl("Cần người") + " &gt; 0 ⇒ số ô ở chip + bảng hàng chờ; " + ctl("Ký lô") + " khoá và đếm ô còn lại; " + ctl("Ký kỳ") + " chờ mọi lô ký + " + ctl("Ký tháng") + "."],
])
S4_5 = H("h4", "v321-4-5", "4.5.4.5", "RP: F10 › Đầu ra — ITL adjust và CCR tháng") + hinh("4.5.4.5", "RP", "đầu ra sau Ký kỳ — xem khuôn R:AT + cờ MƯỢN, tải CSV; CCR tháng cột theo ngày, bản ký.", [
    "ITL adjust: xem trước đúng khuôn <code>ITL Ledge</code> (A–R + <code>S:AT</code>, đo 30/11 ở hàng 7–8: 25 · 29 ô có tên) + cột <i>nguồn Final</i> (engine · agent→Nhận · người).",
    "CCR tháng: ma trận khuôn <code>2. CCR</code>, mỗi ngày trong tháng một cột; vòng này EBT · EBA · DIF <i>chưa đo được</i> (⛔ tệp thứ 5); khi có: xanh ≤ 1.000 · đỏ vượt (<code>QĐ-ITL-57</code>); " + ctl("CCR tháng") + " tải tệp · " + ctl("Ký bản") + " ghi <code>IX.CCR</code>.",
], VM.f10_dau_ra()) + ul(
    "<b>Sổ:</b> ITL adjust = <code>fls_itl</code> (chỉ-thêm) ⊕ giá trị người hiện hành (<code>fls_sua_tay</code>) cho 7 khối, lọc theo kỳ đã ký.",
    "<b>Tệp:</b> " + ctl("Tải ITL adjust") + " — A–G khoá · H–O bản sao khối · P <code>LE</code> · Q <code>No</code> · R <code>ITL ID</code> + <code>S:AT</code> = 7 khối × 4 cột (Classifying · Manual input · MID · Final), "
    "thứ tự hd S–V · pay_type W–Z · cdt1 AA–AD · svc_start AE–AH · svc_end AI–AL · id_payee AM–AP · invoice AQ–AT ⇒ dán lại được vào sổ AS-IS trong thời gian song hành.",
    "Tệp mang vân tay + <code>lo_id</code> + người ký; xuất lại cùng kỳ ⇒ cùng vân tay. Đo: so với <code>ITL Ledge</code> đáp án theo <code>_bo_ba_hd1.khoa_ghep</code> (12.909/12.909 dòng ghép được ở WO-375).",
    "<b>CCR tháng:</b> Accounting = số dư đầu + Σ Nợ − Σ Có từ sổ đã ký, theo từng ngày của tháng; Treasury cần tệp thứ năm <code>2. CCR</code> — vòng này ⛔ có (chủ, nhóm C) ⇒ EBT · EBA · DIF <i>chưa đo được</i>, ⛔ 0; tệp thứ 5 giữ làm lựa chọn sau; DIF ở hàng 236 (⛔ 226 — THANG-02).",
    "Dòng dựng trên bản mượn (H1000 · PLT kỳ trước) mang cột <b>cờ MƯỢN</b>; bản ký ghi nguồn + vân tay bản mượn.",
    "Daily Report 3 = RP.PL (khớp A-CCR 35.542/35.542 ô) ký theo kỳ ở IX.TMP (C13/F7, đã có); <code>IX.CCR</code> dùng cùng cơ chế <code>ban_ky</code> (ký lại ⇒ 409 · ⛔ bản ⇒ 404).",
) + trang_thai([
    ["trống", "kỳ chưa ký: hai thẻ hiện <i>chờ Ký kỳ</i>, nút tải khoá."],
    ["lỗi", "job sinh đầu ra LỖI ⇒ thẻ đỏ + tên bước, giữ bản trước; (khi có Treasury) DIF vượt ⇒ ô đỏ có tên TK · ngày, " + ctl("Ký bản") + " vẫn được nhưng bản ký ghi <i>DIF vượt</i>."],
    ["chờ người", "⛔ tệp <code>2. CCR</code> ⇒ EBT · EBA · DIF ghi <i>chưa đo được</i>; có dữ liệu mượn ⇒ thẻ VÀNG kê họ · kỳ mượn · số dòng cờ MƯỢN trước khi " + ctl("Ký bản") + "."],
])

# ═══════════════════════════════════════ §4.5.5 ═══════════════════════════════════════
S5 = H("h3", "v32-5", "4.5.5", "SYSTEM: UF-3, nghiệm thu v3.2 và câu chờ chủ") + """
<p>Persona: <b>kế toán</b> — vòng test 30/11 là <b>chủ</b>, đăng nhập tài khoản chung <code>HondurasGesha</code> (C4); kế toán trưởng ký kỳ khi có SSO + vai (PROPOSED). Bước UF-3.n đánh số ổn định; UF-3.10 thêm ở v3.2.1 (đặt sau 3.3 theo thứ tự làm, số giữ ổn định).</p>
"""
UF = [
    ["3.1 · Vào", "kế toán", "link staging → IAP → tab " + ctl("④ Nạp nguồn · F04") + " → thẻ " + ctl("Tải CSV"), "đăng nhập <code>/login</code> tài khoản chung; web chế độ ghi",
     ul("góc phải hiện HondurasGesha · tài khoản chung", "kỳ mặc định = tháng hiện tại"), ul("góc phải ⛔ hiện tài khoản", "thẻ Tải CSV ⛔ có, chỉ có Đọc sheet"), "AC12"],
    ["3.2 · Thả tệp", "kế toán", "F04 › Tải CSV → " + ctl("Chọn tệp…") + " hoặc kéo-thả n tệp (Fig 4.5.4.2-a)", "có CSV xuất từ RI / H1000",
     ul("mỗi tệp hiện họ nhận ra (T1)", "họ thiếu hiện —"), ul("nhận họ theo tên tệp (đổi tên là sai họ)", "một tệp khớp hai họ mà vẫn xanh"), "AC13 · AC18"],
    ["3.3 · Đọc soát", "kế toán", "F04 › bảng tệp → cột luật T1–T8 + dòng 🔒 riêng tư (Fig 4.5.4.2-a)", "đã thả tệp",
     ul("mỗi lỗi một dòng: luật · họ · số", "cột cấm báo 'đã bỏ trước khi đọc'"), ul("báo 'có lỗi' không tên luật", "Email Address lọt vào xem trước"), "AC14 · AC18"],
    ["3.10 · Dữ liệu mượn", "kế toán", "F04 › hộp VÀNG <i>đang dùng H1000 tháng 08 thay tháng 09</i> → đọc nguồn + vân tay → " + ctl("Nạp lô") + " (Fig 4.5.4.2-a/-b)", "thiếu một họ / một kỳ",
     ul("hộp VÀNG nêu họ · kỳ mượn · lô · vân tay", "dòng H1000 ở Bước 2 ghi MƯỢN", "đầu ra mang cờ MƯỢN"), ul("mượn ngầm, ⛔ báo", "⛔ có bản trước mà vẫn chạy như đủ / ghi 0"), "AC24"],
    ["3.4 · Nạp", "kế toán", "F04 → " + ctl("Nạp lô") + " → Bước 2 (Fig 4.5.4.2-b)", "0 ĐỎ",
     ul("lô # ĐÃ NẠP, dòng ảnh = dòng tệp theo họ", "nạp lại cùng tệp ⇒ 'không đổi', 0 dòng mới"), ul("nạp lại sinh lô thứ hai cùng nội dung", "dòng sổ nhân đôi"), "AC13"],
    ["3.5 · Chạy agent", "kế toán", "F04 → " + ctl("Chạy agent") + " → Bước 3 dòng thời gian → " + ctl("Mở Duyệt lô →") + " (Fig 4.5.4.3)", "lô có bank + FPS (T8)",
     ul("trạng thái CHO → CHAY → XONG kèm USD đã dùng", "LỖI hiện tên bước, " + ctl("Chạy lại") + " được"), ul("trang treo / 504 vì chạy trong HTTP", "XONG mà F10 trống", "job đọc ảnh đóng băng / đáp án (overfit)"), "AC15 · AC23"],
    ["3.6 · Xem", "kế toán", "tab " + ctl("⑦ Duyệt lô · F10") + " → " + ctl("Kết quả · sửa") + " → chip khối → lớp " + ctl("Cần người") + " (Fig 4.5.4.4-a)", "lượt agent XONG",
     ul("ba cột engine · agent · người", "mỗi đề xuất có lý do + độ tin + nguồn", "ca phải-người ⛔ có đề xuất"), ul("đề xuất đè ô engine đã điền", "đề xuất ⛔ lý do"), "AC12 · AC17 · AC21"],
    ["3.7 · Sửa", "kế toán", "rail → " + ctl("Nhận") + " · " + ctl("Sửa…") + " (Giá trị + Lý do → " + ctl("Lưu") + ") · " + ctl("Bỏ"), "ô chưa chốt",
     ul("cột người đổi ngay, còn sau tải lại", "F02 thấy cùng giá trị"), ul("sửa ghi đè fls_itl", "actor trống", "cú sửa ⛔ vào lịch sử học"), "AC16 · AC21 · AC25"],
    ["3.8 · Ký", "chủ (tài khoản chung)", "F10 → " + ctl("Duyệt") + " → " + ctl("Ký lô") + " → " + ctl("⑥ Cấu hình · F08") + " " + ctl("Ký tháng") + " → F10 " + ctl("Ký kỳ") + " (Fig 4.5.4.4-b)", "0 ô cần người · A4 XANH",
     ul("lô ĐÃ KÝ, tên + giờ", "sửa sau ký ⇒ lô về CHUA_KY"), ul("ký được khi còn ô trống", "Ký kỳ khi còn lô chưa ký"), "AC19"],
    ["3.9 · Lấy đầu ra", "kế toán", "F10 → " + ctl("Đầu ra") + " → " + ctl("Tải ITL adjust") + " · " + ctl("CCR tháng") + " → " + ctl("Ký bản") + " (Fig 4.5.4.5)", "kỳ đã ký",
     ul("CSV khuôn R:AT + cột cờ dán được vào ITL Ledge", "CCR tháng: một cột mỗi ngày; EBT · EBA · DIF 'chưa đo được'"), ul("nút mở trước ký kỳ", "DIF hiện 0 khi ⛔ Treasury"), "AC20 · AC22 · AC24"],
]
S5_1 = H("h4", "v32-5-1", "4.5.5.1", "SYSTEM: UF-3 — một ngày của kế toán, từng cú bấm") + (
    '<div class="tw"><table class="uf" style="table-layout:fixed">\n'
    '<colgroup><col style="width:9%"><col style="width:7%"><col style="width:20%"><col style="width:12%"><col style="width:22%"><col style="width:22%"><col style="width:8%"></colgroup>\n'
    "<tr><th>bước</th><th>ai</th><th>BẤM GÌ · ở đâu</th><th>điều kiện trước</th><th>KỲ VỌNG</th><th>FAIL trông như thế nào</th><th>probe</th></tr>\n"
    + "\n".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in UF) + "\n</table></div>\n")
AC = [
    ["L1 · Reachable · L2 · Executable"],
    ["<b>AC12</b>", "L1", "Kế toán tới được tab <span class='ctl'>④ Nạp nguồn · F04</span> › Tải CSV và <span class='ctl'>⑦ Duyệt lô · F10</span> từ link staging bằng tài khoản chung đã đăng nhập; 0 bước phải mở Google Sheets.", "UF-3.1 · 3.6", "chưa đo · PROPOSED"],
    ["<b>AC13</b>", "L2", "Lô mẫu (bank L1 + PM của một tháng bộ thử): dòng ảnh = dòng tệp theo họ; nạp lại cùng tệp ⇒ 0 dòng mới, cùng vân tay. <i>mong</i>: lệch = 0 cả hai chiều.", "UF-3.2 · 3.4", "chưa đo · nền: bước 05 L1 14.265 · PM 3.909"],
    ["<b>AC14</b>", "L2", "Tệp có <code>Email Address</code> ⇒ 0 byte của cột ấy vào kho (đếm cột kho + quét PII = 0); tệp thiếu cột khoá ⇒ ĐỎ nêu tên. Cổng được chứng minh ĐỎ bằng tệp cài lỗi.", "UF-3.3", "chưa đo"],
    ["<b>AC15</b>", "L2", "Bấm <span class='ctl'>Chạy agent</span> ⇒ job (⛔ HTTP) chạy A1→A4 trên lô, F10 có kết quả; job lỗi ⇒ LỖI(bước) và chạy lại ⛔ nhân đôi đề xuất.", "UF-3.5", "chưa đo · nền: WO-387 MO"],
    ["<b>AC23</b>", "L2", "<b>Cách ly chống overfit</b> (lời chủ 30/11): lượt chạy thật chỉ đọc 4 CSV của lô + config có hiệu lực ≤ tháng của lô; ⛔ ảnh đóng băng <code>tests/fixture/**</code> · ⛔ đáp án (<code>ITL Ledge</code> Final · <code>2. CCR</code>) · ⛔ tháng sau; lời gọi mô hình 0 dấu đáp án; so đáp án chỉ sau khi đầu ra đã ghi. <i>mong</i>: chạy được trong thư mục rỗng chỉ có 4 CSV + kho config; tệp mở ngoài danh sách = 0.", "UF-3.5", "chưa đo · nền: WO-375 AC-4 0/1.859 dấu · WO-395 G0 tay đang làm"],
    ["<b>AC16</b>", "L2", "Mọi <span class='ctl'>Nhận</span> · <span class='ctl'>Sửa…</span> → <span class='ctl'>Lưu</span> · <span class='ctl'>Bỏ</span> ghi đúng một dòng <code>fls_adjustment</code> có actor = tài khoản đăng nhập (vòng này: tài khoản chung); F02 và F10 cùng giá trị; 0 UPDATE trên <code>fls_itl</code>.", "UF-3.7", "chưa đo · nền: <code>ghi_tay.py</code> có"],
    ["L3 · Understandable"],
    ["<b>AC17</b>", "L3", "Mọi ô đề xuất ở F10 có nguồn · lý do một câu · độ tin · dòng giao dịch + lệnh PM nó dựa vào. <i>mong</i>: ô đề xuất thiếu một trong bốn = 0.", "UF-3.6", "chưa đo"],
    ["<b>AC18</b>", "L3", "Báo cáo soát gọi đúng tên luật T1–T8 cho mỗi lỗi kèm số dòng/cột; 8 tệp cài lỗi (mỗi luật một) ⇒ 8 dòng đúng luật.", "UF-3.2 · 3.3", "chưa đo"],
    ["L4 · Goal-aligned"],
    ["<b>AC19</b>", "L4", "<span class='ctl'>Ký lô</span> khoá khi còn ô cần người hoặc A4 ĐỎ; <span class='ctl'>Ký kỳ</span> chỉ mở khi mọi lô của kỳ đã ký + <span class='ctl'>Ký tháng</span>; đầu ra chỉ sinh sau Ký kỳ; người ký ghi đúng tài khoản đăng nhập.", "UF-3.8", "chưa đo"],
    ["<b>AC20</b>", "L4", "Tệp ITL adjust đúng khuôn <code>ITL Ledge</code> R:AT (28 cột + khoá) và trên tháng bộ thử khớp đáp án ở mọi ô người đã chốt; CCR tháng: một cột mỗi ngày của tháng, Accounting khớp sổ đã ký; vòng này EBT · EBA · DIF ghi <i>chưa đo được</i> ở 100 % ô (⛔ một ô 0); khi có tệp thứ 5: DIF ≤ 1.000.", "UF-3.9", "chưa đo · nền: DIF 695/695 (bộ tháng)"],
    ["L5 · Sufficient"],
    ["<b>AC21</b>", "L5", "Ba tháng bộ thử (2025-03 · 2025-12 · 2026-10), khối hd · cdt1 · pay_type: đề xuất khớp người ≥ <b>X<sub>p</sub></b> và phủ ≥ <b>X<sub>c</sub></b> ô engine để trống; 0 ca phải-người bị tự nối; 15.798 ô engine khớp giữ nguyên. X<sub>p</sub> = <b>95 %</b> · X<sub>c</sub> = <b>50 %</b> (chủ 30/11). Vòng 1 = test trên <b>2 mô hình</b> (Sonnet 5.5 · Opus 5.5), báo riêng từng mô hình. <i>PROPOSED, giai đoạn sau:</i> fleet eval 5 vòng mỗi mô hình, độ lệch chuẩn X<sub>p</sub> ≤ 3 điểm %. <i>mong</i> khai trước, khác ⇒ ĐỎ.", "UF-3.6 · 3.7", "chưa đo · ngưỡng DECIDED 30/11"],
    ["<b>AC22</b>", "L5", "Xử lý dữ liệu <b>một ngày</b>: từ " + ctl("Nạp lô") + " tới kết quả agent trên F10 ≤ <b>5 phút</b> (chủ 30/11) — đo bằng đồng hồ của lượt (thời gian nạp + 4 hộp A1–A4), in theo mô hình; vượt ⇒ ĐỎ có tên bước chậm nhất.", "UF-3.9", "chưa đo · T DECIDED 30/11"],
    ["<b>AC25</b>", "L5", "<b>Vòng học ⛔ tự chấm</b> (PROPOSED — sau vòng test): mọi lượt chấm in mốc cắt lịch sử; băm khoá ca agent đã đọc ∩ tập chấm = ∅; một tháng giữ riêng ⛔ vào lịch sử; report in checksum skill + checksum bộ luật nối của chủ; bar 0 giữ nguyên. <i>mong</i>: giao = 0 · bar 0 = 0 · 0 ⇒ khác ⇒ ĐỎ.", "UF-3.7", "chưa đo · PROPOSED (QĐ-ITL-153)"],
    ["<b>AC24</b>", "L2", "<b>Luật mượn kỳ liền trước</b> (chủ 30/11): lô thiếu H1000 / PLT tháng m ⇒ dùng bản gần nhất trước đó, màn ghi rõ họ · kỳ mượn · lô · vân tay; mọi dòng đầu ra dựng trên nó có cờ MƯỢN; lịch sử lô lưu nguồn + vân tay; ⛔ có bản trước ⇒ ĐỎ có tên. <i>mong</i>: dòng cờ MƯỢN = dòng của bản mượn; lô ⛔ bản trước ⇒ 0 đầu ra.", "UF-3.10 · 3.9", "chưa đo"],
]
S5_2 = H("h4", "v32-5-2", "4.5.5.2", "SYSTEM: Acceptance v3.2 — AC12–AC25") + """
<p>Nối tiếp AC1–AC11 của §5.3.2 (giữ nguyên). Mỗi câu khai <i>mong</i>; phép ⛔ đo được là ĐỎ (Đ5).</p>
""" + bang([7, 6, 49, 13, 25], AC, ["mã", "cấp", "câu", "bước", "trạng thái · số · ngày"])
GRID = {"3.1": {"L1": "AC12"}, "3.2": {"L2": "AC13", "L3": "AC18"}, "3.3": {"L2": "AC14", "L3": "AC18"}, "3.4": {"L2": "AC13"},
        "3.5": {"L2": "AC15 · AC23"}, "3.6": {"L1": "AC12", "L3": "AC17", "L5": "AC21"}, "3.7": {"L2": "AC16", "L5": "AC21 · AC25"},
        "3.8": {"L4": "AC19"}, "3.9": {"L2": "AC24", "L4": "AC20", "L5": "AC22"}, "3.10": {"L2": "AC24"}}
_g = ['<div class="tw"><table class="grid"><tr><th>bước</th><th>L1</th><th>L2</th><th>L3</th><th>L4</th><th>L5</th></tr>']
for b, d in GRID.items():
    _g.append(f'<tr><td class="lbl">UF-{b}</td>' + "".join(f"<td>{d[l]}</td>" if l in d else '<td class="hole">▢</td>'
                                                          for l in ("L1", "L2", "L3", "L4", "L5")) + "</tr>")
_g.append("</table></div>\n")
S5_3 = H("h4", "v32-5-3", "4.5.5.3", "SYSTEM: lưới UF-3 × cấp") + """
<p class="fig-cap"><strong>Figure 4.5.5.3</strong> — <strong>SYSTEM:</strong> mỗi bước UF-3 × năm cấp; ô là mã câu nghiệm thu, ▢ = lỗ.</p>
<ul class="fig-notes"><li>Mọi hàng có ≥ 1 câu; mọi câu AC12–AC25 phủ ≥ 1 bước (máy kiểm lúc sinh); không cấp nào trống hẳn.</li>
<li>Lỗ đáng chú ý: UF-3.4 · 3.5 ⛔ có câu L3 — kế toán có hiểu vì sao nạp/chạy lỗi hay không mới chỉ dựa vào tên luật / tên bước.</li>""" \
+ "<li>Kê ĐỦ mọi ▢ (máy sinh từ lưới): " + " · ".join(f"UF-{b} {l}" for b, d in GRID.items() for l in ("L1", "L2", "L3", "L4", "L5") if l not in d) \
+ f" — {sum(5 - len(d) for d in GRID.values())} ô. Lý do theo cột: L1 chỉ đo ở cửa vào (3.1) và cửa F10 (3.6); L4 chỉ ở chỗ ký + đầu ra (3.8 · 3.9) vì đó là nơi chuỗi tới mục tiêu hiện ra; " \
"L5 chỉ ở chỗ độ đúng / thời gian đo được (3.6 · 3.7 · 3.9); L3 thiếu ở 3.1 · 3.4 · 3.5 · 3.8 · 3.9 · 3.10 là lỗ thật, chờ R1 đề xuất câu.</li></ul>\n" \
+ "\n".join(_g)
CAU = [
    ["<b>C1</b> Ngưỡng AC21–AC22", "<b>A · X<sub>p</sub> 95 % · X<sub>c</sub> 50 %</b> · thời gian (đề xuất cũ 60 phút)", "<b>B · 90 % / 80 %</b>", DEC + " A + <b>5 phút</b> / một ngày dữ liệu", "số đo vòng test"],
    ["<b>C2</b> Đơn vị tải", "<b>A · một lô = n tệp</b>, A1 nhận họ (vân tay trước, mô hình khi mơ hồ)", "<b>B · một tệp RI</b> — CSV ⛔ chở nhiều tab", DEC + " A — <i>“mỗi lần tải lên là 1 lô, agents tự define”</i>", "đường tự động đưa tệp gộp"],
    ["<b>C3</b> Ai kích chuỗi · trần", "<b>A · nút Chạy agent · $1,50 / lô</b>", "<b>B · tự chạy khi nạp</b>", DEC + " A — <i>“tôi cũng sẽ là người chạy agents”</i>", "chủ đổi trần"],
    ["<b>C4</b> Quyền sửa / ký", "<b>A (mới) · một tài khoản chung HondurasGesha</b><br><i>mất:</i> ⛔ biết ai làm gì", "<b>B · SSO + 2 vai</b> — PROPOSED giai đoạn sau", DEC + " A — <i>“chỉ dùng 1 account GM … phân quyền qua SSO sau”</i>", "khi bật SSO"],
    ["<b>C5</b> Nguồn PLT", "<b>A (mới) · nạp tệp PLT chủ tải</b>; chủ chịu trách nhiệm nguồn thô", "<b>B · tab MID 3</b> — số đã phân bổ ⇒ vòng tròn", DEC + " A", "tệp chủ ⛔ còn là số thô"],
    ["<b>C6</b> Mức G", "<b>A · G1 gợi ý</b>; sửa nghĩa §5.3.1", "<b>B · G2</b>", DEC + " A — chủ xác nhận sửa §5.3.1", "AC21 đạt + nhãn thật"],
    ["<b>C7</b> Treasury cho DIF", "<b>A · tệp thứ 5 <code>2. CCR</code></b> — giữ làm lựa chọn sau", "<b>B · suy từ 60 <code>R |</code></b>", DEC + " vòng này ⛔ tệp thứ 5 ⇒ EBT · EBA · DIF <i>chưa đo được</i>", "chủ thêm tệp thứ 5"],
    ["<b>C8</b> Cột email PI", "<b>A · thêm vào <code>PM_COT_RIENG_TU</code></b>", "<b>B · giữ</b>", DEC + " A", "báo cáo cần người duyệt PI ⇒ băm"],
]
S5_4 = H("h4", "v32-5-4", "4.5.5.4", "SYSTEM: câu chủ — đã chốt 30/11, phương án được và mất") + """
<p>Chủ trả lời C1–C8 ngày 30/11 (qua orchestrator; nguyên văn ở §4.5.1.1, sổ <code>QĐ-ITL-152</code>). Phương án bị bác giữ lại kèm lý do (§A.15). Câu cho Dev/Test nằm ở ISP v3.2.2 §1.2.</p>
""" + bang([20, 27, 27, 11, 15], CAU, ["câu", "A · đề xuất", "B · phương án khác", "chủ chốt", "điều sẽ làm đổi ý"])

KHOI = [S1, S1_1, S1_2, S1_3, S2, S2_1, S2_2, S2_3, S2_4, S3, S3_1, S3_2, S3_3, S3_4, S3_5,
        S4, S4_1, S4_2, S4_3, S4_4, S4_5, S5, S5_1, S5_2, S5_3, S5_4]
MONG_THEM = {re.search(r'id="([^"]+)"', k).group(1) for k in KHOI}
assert len(MONG_THEM) == 26


def trang() -> str:
    s = TRUOC.read_text(encoding="utf-8")
    s = thay(s, "<!-- AP_FLS-Voi_v3.1.2_ISP-Correction_2026-11-16.html · sinh bởi docs/ITL/_tools/sinh_ap_voi_v312.py · v3.1.1 đóng băng -->",
             "<!-- AP_FLS-Voi_v3.2.2_Quyet-chu-Vong-hoc_2026-11-30.html · sinh bởi docs/ITL/_tools/sinh_ap_voi_v322.py · v3.2.1 đóng băng -->")
    s = thay(s, '<meta name="ap:version" content="3.1.2">', '<meta name="ap:version" content="3.2.2">')
    s = thay(s, "<title>AP Voi FLS v3.1.2</title>", "<title>AP Voi FLS v3.2.2</title>")
    s = thay(s, "<h1>AP · Voi FLS v3.1.2 — ", "<h1>AP · Voi FLS v3.2.2 — ")
    s = thay(s, "<tr><th>Version</th><td>3.1.2 · 2026-11-16</td></tr>", f"<tr><th>Version</th><td>3.2.2 · {NGAY}</td></tr>")
    s = thay(s, "trước khi merge vào main (ISP 3.1.2 · quyết định O6).", "trước khi merge vào main (ISP 3.2.2 · quyết định O6).")
    cu = re.search(r"<tr><th>Changes in v3\.1\.2</th><td>(.*?)</td></tr>", s, re.S)
    if not cu:
        raise SystemExit("⛔ không thấy dòng Changes in v3.1.2")
    moi = ("<tr><th>Changes in v3.2.2</th><td>Patch · <b>quyết định chủ 30/11 + vòng học</b>. Chủ duyệt layout 7 màn v3.2.1 (<i>“duyệt các màn đề xuất”</i>) + đổi tab ④ <code>Nạp nguồn</code> · thêm tab ⑦ <code>Duyệt lô</code> (<code>QĐ-ITL-153</code>). "
           "Gấp C1–C8 (<code>QĐ-ITL-152</code>): FPS = P100 một họ · CCR <b>tháng</b> · chủ chạy agent ($1,50/lô) · A1 nhận họ (§4.5.2.2) · <b>luật mượn kỳ liền trước</b> (§4.5.2.4 · AC24 · UF-3.10) · vòng test 2 mô hình · "
           "≤ 5 phút một ngày (AC22) · một tài khoản chung (§4.5.4.4) · EBT/EBA/DIF <i>chưa đo được</i> · PLT nạp tệp chủ — 7 màn chỉnh theo. "
           "<b>Rủi ro A2.04 đã đo</b> (recall 0,45 → 0,0–0,033 sau WO-379, bar 0 đạt) — chủ CHẤP NHẬN (§4.5.3.3). <b>Mới §4.5.3.5</b>: vòng học từ lịch sử nối (chỉ-thêm · chống tự chấm · riêng tư ZDR) + bộ luật nối của chủ (PROPOSED) · <b>AC25</b>. "
           "Mọi đơn vị v3.2.x vẫn <code>review</code>; 63 đơn vị v3.1.2 vẫn <code>approved</code>, băm khớp. Hash diff với v3.2.1 do bộ sinh in (BG-392). ISP cùng số: <code>IncrementalStepPlan-FLS-Voi_v3.2.2.md</code>.</td></tr>")
    s = thay(s, cu.group(0), moi)
    lich = re.search(r'(<details><summary><b>)10 sửa đổi trước đó(</b> — )v2 → v3\.1\.1(</summary><table style="margin-top:8px">)', s)
    if not lich:
        raise SystemExit("⛔ không thấy khối lịch sử sửa đổi")
    c320 = re.search(r"<tr><th>Changes in v3\.2\.0</th><td>(.*?)</td></tr>", V320.read_text(encoding="utf-8"), re.S)
    if not c320:
        raise SystemExit("⛔ không thấy dòng Changes in v3.2.0 ở tệp v3.2.0")
    c321 = re.search(r"<tr><th>Changes in v3\.2\.1</th><td>(.*?)</td></tr>", V321.read_text(encoding="utf-8"), re.S)
    if not c321:
        raise SystemExit("⛔ không thấy dòng Changes in v3.2.1 ở tệp v3.2.1")
    s = thay(s, lich.group(0), f"{lich.group(1)}13 sửa đổi trước đó{lich.group(2)}v2 → v3.2.1{lich.group(3)}"
             f'<tr><th style="white-space:nowrap;vertical-align:top">v3.2.1</th><td>{NGAY} · {c321.group(1)}</td></tr>'
             f'<tr><th style="white-space:nowrap;vertical-align:top">v3.2.0</th><td>{NGAY} · {c320.group(1)}</td></tr>'
             f'<tr><th style="white-space:nowrap;vertical-align:top">v3.1.2</th><td>2026-11-16 · {cu.group(1)}</td></tr>')
    # Part 4: tiêu đề phần + §4.5
    s = thay(s, "Part 4 — Truy vết NOW → TO-BE → code · phần đã có, và họ HR · PLT</h2>",
             "Part 4 — Truy vết NOW → TO-BE → code · phần đã có, họ HR · PLT và luồng kế toán v3.2</h2>")
    a = '<h2 class="part" id="s5-1" data-st="approved" data-st-on="2026-11-16" data-st-hash="f95e48b7">§4.5 RI: Proposed — not built · họ HR và PLT ở Agent 1 · 2 '
    s = thay(s, a, f'<h2 class="part" id="s5-1" data-st="review" data-st-on="{NGAY}" data-st-hash="f95e48b7">§4.5 RI: Proposed — not built · họ HR · PLT và luồng kế toán v3.2 ')
    neo = '\n<h2 class="part-divider">Part 5 — SYSTEM · Userflows, nghiệm thu và câu chờ owner</h2>'
    s = thay(s, neo, "\n" + "\n".join(KHOI) + neo)
    # băm cho đơn vị mới
    for u in APC.units(s):
        if u["id"] in MONG_THEM:
            s = thay(s, f'id="{u["id"]}" data-st="review" data-st-on="{NGAY}" data-st-hash="TBD"',
                     f'id="{u["id"]}" data-st="review" data-st-on="{NGAY}" data-st-hash="{u["live"]}"')
    if "TBD" in re.findall(r'data-st-hash="([^"]*)"', s):
        raise SystemExit("⛔ còn băm TBD")
    s, _ = APC.rebuild_index(s, APC.units(s))
    # chỉ mục đổi số đếm ⇒ băm lại đúng đơn vị chỉ mục (máy sinh, ⛔ quyết định)
    for u in APC.units(s):
        if u["id"] in MONG_DOI_THAN and u["hash"] != u["live"]:
            s = s.replace(f'data-st-hash="{u["hash"]}"', f'data-st-hash="{u["live"]}"', 1)
    return s


def chung_minh(s: str) -> int:
    base = {u["id"]: u["live"] for u in APC.units(TRUOC.read_text(encoding="utf-8")) if u["id"]}
    cur = {u["id"]: u for u in APC.units(s) if u["id"]}
    them = set(cur) - set(base)
    mat = set(base) - set(cur)
    doi = {i for i in set(cur) & set(base) if cur[i]["live"] != base[i]}
    lech = sorted(i for i, u in cur.items() if u["hash"] != u["live"])
    ha = {i for i in set(base) if cur[i]["st"] != "approved"}
    moi_khong_review = sorted(i for i in them if cur[i]["st"] != "review")
    print(f"  đơn vị {len(base)} → {len(cur)} · thêm {len(them)} · mất {sorted(mat)} · đổi thân {sorted(doi)} · "
          f"băm lệch {lech} · cũ hạ {sorted(ha)} · mới ⛔ review {moi_khong_review}")
    ok = (them == MONG_THEM and not mat and doi == MONG_DOI_THAN and not lech and ha == MONG_HA_REVIEW
          and not moi_khong_review)
    # lưới: mọi câu AC12–AC23 phủ ≥ 1 bước, mọi bước có ≥ 1 câu
    phu = {x for d in GRID.values() for c in d.values() for x in c.split(" · ")}
    can = {f"AC{i}" for i in range(12, 26)}
    if phu != can or any(not d for d in GRID.values()):
        print(f"  ⛔ lưới lệch: thiếu {sorted(can - phu)} · thừa {sorted(phu - can)}")
        ok = False
    b320 = {u["id"]: u["live"] for u in APC.units(V321.read_text(encoding="utf-8")) if u["id"]}
    them2 = set(cur) - set(b320)
    go2 = set(b320) - set(cur)
    doi2 = {i for i in set(cur) & set(b320) if cur[i]["live"] != b320[i]}
    print(f"  so v3.2.1: thêm {sorted(them2)} · gỡ {sorted(go2)} · đổi thân {sorted(doi2)}")
    if them2 != MONG_THEM_V321 or go2 != MONG_GO_V321 or doi2 != MONG_DOI_V321:
        print(f"  ⛔ lệch mong v3.2.1: thêm {sorted(them2 ^ MONG_THEM_V321)} · gỡ {sorted(go2 ^ MONG_GO_V321)} · đổi {sorted(doi2 ^ MONG_DOI_V321)}")
        ok = False
    if not ok:
        print("  ⛔ ĐỎ — khác bản khai mong")
        return 1
    print("  ✅ thêm đúng 26 · đổi thân chỉ §1.4.1 · §1.4.2 (máy sinh) · §4.5 hạ review · mọi đơn vị cũ khác approved, băm khớp · lưới 10 bước × 14 câu kín")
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
