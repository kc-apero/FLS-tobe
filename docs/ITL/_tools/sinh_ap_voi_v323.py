#!/usr/bin/env python3
"""Sinh AP Voi FLS v3.2.3 — v3.2.2 (ĐÓNG BĂNG) + A1 nhận TỆP GỐC qua BẢN ÁNH XẠ (`QĐ-ITL-154`, `WO-403`, chủ chọn phương án A 30/11).

Cách làm *(apr-build-ap §A.14 · §A.16)* — khác v3.2.2 (dựng lại từ v3.1.2): đọc NGUYÊN tệp v3.2.2 đã đóng băng rồi
  · CHÈN 4 đơn vị mới ĐÚNG ở ranh giới (trước đầu đề kế tiếp) — §4.5.1.4 · §4.5.1.5 · §4.5.2.5 · §4.5.5.5 (⛔ một đơn vị đã `approved` nào bị chạm);
  · SỬA TẠI CHỖ một số đơn vị `review` (đều là đơn vị v3.2.x) — nêu tên ở `MONG_DOI`, in băm trước/sau; mọi cái vẫn `review`
    *(tác giả ⛔ tự ký `approved`)*; băm của chúng được ghi lại bằng băm sống (re-hash ⛔ phải re-decision: `data-st-on` giữ nguyên).
Bốn chương cuối của §4.5 đã đủ 5 nhánh (`toc-tree-check` ≤ 5) ⇒ chương mới ở các h4 còn chỗ: §4.5.1 (3→5) · §4.5.2 (4→5) · §4.5.5 (4→5);
hai hình màn mới nằm trong §4.5.4.2 (h4 đã có hình `-a` `-b` ⇒ `-c` `-d`), ⛔ thêm h3 thứ 6.

CHỨNG MINH *(Đ5: khai `mong` TRƯỚC, khác ⇒ ĐỎ cả hai chiều)*: thêm = đúng `MONG_THEM` · đổi thân = đúng `MONG_DOI` · mất = ∅ ·
63 đơn vị `approved` giữ nguyên băm · lưới UF-3 × L1–L5 phủ đủ AC12–AC35.
Lời chủ bổ sung 30/11 (qua orchestrator): A1 báo cáo ĐỦ/THIẾU so với RI + vòng bổ sung tệp — §4.5.1.5 (chương thiết kế) · Figure 4.5.4.2-e · UF-3.15–3.16 · AC32–AC35;
§4.5.1.4 gộp thêm ba phương án (cũ §4.5.1.5) để nhường h4 thứ 5 của §4.5.1.
⛔ Giá trị dữ liệu thật: chỉ TÊN CỘT đã đo + SỐ ĐẾM đã đo (mỗi số nói nó đếm gì — Đ4). Tên tệp, băm khuôn, số tiền trong hình = GIẢ.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sinh_ap_voi_v322 as P  # noqa: E402  (helpers + khối v3.2.2; import ⛔ ghi tệp)
import ve_man_v323 as V3  # noqa: E402

H, bang, ul, ctl, thay, APC = P.H, P.bang, P.ul, P.ctl, P.thay, P.APC
QUYET, DEC, BAC, DE = P.QUYET, P.DEC, P.BAC, P.DE
GOC = P.GOC
TRUOC = P.RA                                   # v3.2.2 — ĐÓNG BĂNG, chỉ ĐỌC
RA = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html"
NGAY = "2026-11-30"

MONG_THEM = {"v323-1-4", "v323-1-5", "v323-2-5", "v323-5-5"}
MONG_DOI = {"s1-4-1", "s1-4-2",                          # bảng đếm trạng thái + chỉ mục còn nợ — máy sinh lại
            "v32-1", "v32-2", "v32-2-2", "v32-2-3",       # §4.5.1/§4.5.2: con trỏ v3.2.3 (câu cũ giữ, gạch) · T1: 0 họ khớp đổi nghĩa
            "v32-4", "v321-4-1", "v321-4-2",              # §4.5.4: ghi chú + bản đồ màn (7 hộp) + hình -c -d
            "v32-5-1", "v32-5-2", "v32-5-3", "v32-5-4"}   # UF-3.11–3.14 · AC26–AC31 · lưới · trỏ ISP v3.2.3
MAY_SINH = {"s1-4-1", "s1-4-2"}                             # approved nhưng do MÁY sinh lại (bảng đếm + chỉ mục) — như v3.2.2 (`MONG_DOI_THAN`)
MONG_HA = set()                                           # ⛔ đơn vị approved nào hạ (v3.2.2 → v3.2.3)
SO_APPROVED = 63

# ═══════════════════════════════════════ §4.5.1.4 ═══════════════════════════════════════
S1_4 = H("h4", "v323-1-4", "4.5.1.4", "SYSTEM: v3.2.3 — A1 nhận TỆP GỐC: vai mới, ba phương án và QĐ-ITL-154 thay MỘT PHẦN QĐ-ITL-109 " + DE) + """
<blockquote><i>“agent 1 xử lý việc này, tôi sẽ đưa lên các file như vậy và agents phải xử lý, duỗi và đưa về đúng định dạng. Đó là mục đích của agents 1.
Tại sao không đưa agents 1 xử lý?”</i> — chủ, 2026-11-30 (qua orchestrator, <code>WO-403</code>). Orchestrator trình ba phương án (§4.5.1.5) ⇒ chủ:
<i>“Đồng ý phương án A”</i>.</blockquote>
<p>v3.2.2 ghi <b>chủ tự chuẩn bị bốn tệp dạng RI</b> (§4.5.1.1, dòng 2). v3.2.3 đổi: chủ <b>tải tệp GỐC</b>; <b>A1</b> đưa chúng về dạng RI bằng một
<b>bản ánh xạ</b> — mô hình đề xuất một lần cho mỗi khuôn mới, người duyệt, <b>mã</b> áp mỗi lô, A4 đối chiếu tổng — và A1 <b>báo cho kế toán biết còn thiếu gì để đủ RI</b> (§4.5.1.5). <b>Số tiền không bao giờ đi qua mô hình.</b></p>
""" + bang([14, 43, 43], [
    ["đầu vào", "bốn CSV đã ở dạng RI (chủ tự chuẩn bị)", "tệp GỐC của kế toán — cột, ngày, dấu theo từng nguồn; tệp đã ở dạng RI vẫn đi thẳng bằng vân tay"],
    ["việc của A1", "nhận họ (vân tay trước, mô hình khi mơ hồ) · chứng minh ảnh đủ dòng (skill hiện hành <code>fls/agent/skill/A1_RI/00_he_thong.md</code>: "
     "Σ dòng ảnh = Σ dòng nguồn tự khai)",
     "nhận <b>khuôn</b> (vân tay thứ tự tên cột) · khuôn mới ⇒ <b>đề xuất bản ánh xạ</b> (cột gốc → cột RI · dạng ngày · dạng số · quy tắc dấu · lý do) · giữ việc nhận họ "
     "và việc chứng minh đủ dòng · <b>báo cáo đủ / thiếu so với RI</b> cho tệp kế toán đang có (§4.5.1.5)"],
    ["phần MÃ", "soát T1–T8 · ảnh chỉ-thêm", "ngoài T1–T8: dựng vân tay khuôn · <b>áp</b> bản ánh xạ đã duyệt (tất định, Decimal) · A4 đối chiếu Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá"],
    ["phần MÔ HÌNH", "chỉ khi vân tay mơ hồ", "chỉ khi khuôn mới — một lời gọi trên <b>TÊN CỘT + hồ sơ cột do mã tính + vài dòng mẫu đã che tiền</b> (ô tiền → hình dạng, vd <code>9.999.999,99</code>); ⛔ số tiền (chủ chốt C9 = A, §4.5.2.5 ②b)"],
    ["tiền qua mô hình?", "không", "<b>không</b> — AC26 (bài canh cả lời gọi lẫn đầu ra)"],
    ["người làm gì", "chuẩn hoá tay ở Sheets như hôm nay rồi xuất tệp RI", "duyệt MỘT lần mỗi khuôn mới (xác nhận riêng từng quy tắc dấu); các lô sau ⛔ chạm"],
], ["", "v3.2.2", "v3.2.3"]) + """
<p><b>QĐ-ITL-154 thay MỘT PHẦN <code>QĐ-ITL-109</code> — phần nào đổi, phần nào còn hiệu lực</b> (<code>QĐ-ITL-154</code> chờ chủ ký vào sổ; text ở <code>00_MASTER_INDEX.md</code>):</p>
""" + bang([34, 14, 52], [
    ["109 ⓐ — F04 đọc <b>VÙNG CHUẨN</b> của sheet <code>R |</code>; công thức chuẩn hoá ở lại Google Sheets", "<b>CÒN NGUYÊN</b>",
     "đường <i>Đọc sheet R |</i> không đổi: FLS đọc 6 cột đã chuẩn (<code>fls_khai_cot</code>, DD-I10) — ⛔ thay công thức Sheets ở đường này."],
    ["109 ⓑ — FLS ⛔ chở phép chuẩn hoá (<b>36</b> nguồn bóc ngày · <b>23</b> nguồn đổi dấu, trên <b>60</b> nguồn bank <code>R |</code>)", "<b>THAY</b> — chỉ cho đường TẢI TỆP",
     "FLS chở phép chuẩn hoá <b>dưới dạng bản ánh xạ đã duyệt</b>, do MÃ tất định áp; ⛔ mô hình chạm tiền. Nỗi lo của 109 — <i>sai một phép là sai dấu tiền</i> — còn nguyên và được đổi "
     "thành bốn chốt: người xác nhận riêng từng quy tắc dấu (UF-3.12) · mỗi quy tắc dấu một bài (AC28) · Σ Nợ · Σ Có · số dòng khớp tuyệt đối (AC27) · khuôn đổi tiêu đề ⇒ ĐỎ (AC29)."],
    ["109 ⓒ — F04 ⛔ PHẢI màn DÁN; cử chỉ <code>Ctrl+V</code> ở lại Sheets", "<b>CÒN NGUYÊN</b>", "F04 nhận <b>tệp</b>; ⛔ ô dán chữ."],
    ["109 — <code>GAP-SCR-11</code> ĐÓNG", "<b>CÒN ĐÓNG</b>", "đóng cho đường Sheets; ở đường tải tệp gốc, rủi ro dấu được canh bằng AC26–AC30, ⛔ mở lại GAP."],
    ["151 ⓵ — nới 109 đúng một chỗ: F04 chỉ nhận tệp <b>ĐÃ chuẩn hoá</b> dạng RI, ⛔ sao kê thô", "<b>THAY</b>",
     "nhận cả tệp gốc qua ánh xạ; tệp đã ở dạng RI vẫn đi thẳng bằng vân tay (T1), ⛔ cần ánh xạ. Ý <i>“⛔ sao kê thô”</i> của 151 hết hiệu lực."],
    ["<code>fls_khai_cot</code> (DD-I10 · 6 trường · đọc theo TÊN · chỉ-thêm)", "<b>CÒN NGUYÊN, ⛔ sửa</b>",
     "ánh xạ mới là bảng KHÁC (§4.5.2.5) — cùng nguyên tắc chỉ-thêm · version · actor. ⛔ gộp: <code>fls_khai_cot</code> khoá theo <code>source_id</code> của 68 dòng chảy Sheets "
     "(<code>REFERENCES fls_source</code>, migration 0016), tệp tải lên ⛔ có <code>source_id</code>."],
], ["điều khoản", "số phận ở v3.2.3", "nội dung"]) + """
<p><b>Đính chính nhãn (Đ4).</b> 109 và 151 viết <i>“60 phép biến đổi”</i>; đo ở <code>Ra-soat-Cau-truc-R-va-ERD.md</code> §2.1 thì <b>60 là số NGUỒN</b> bank <code>R |</code>, ⛔ số phép:
<b>36/60</b> nguồn bóc ngày bằng công thức riêng · <b>23/60</b> nguồn có <code>*(-1)</code>; hai tập này ⛔ phân hoạch nhau (36 + 23 = 59 ≠ 60).</p>
<p><b>Đã đo trước khi viết</b> (Đ1 — tìm ở <code>docs/</code> LẪN <code>fls/</code> + <code>tools/</code>; nhánh <code>c34d067</code>, 30/11; mỗi số nói nó đếm gì):</p>
""" + bang([22, 54, 24], [
    ["công thức kế toán đang chạy ở 60 nguồn bank <code>R |</code>",
     "<code>Date</code>: <b>36/60</b> nguồn bóc ngày bằng công thức riêng (<code>SEARCH(\"-\")+DATE()</code> · <code>SPLIT+QUERY</code> · <code>MID/LEFT/RIGHT</code>) · "
     "<code>Debit/Credit</code>: <b>23/60</b> nguồn có <code>*(-1)</code>, nhiều nguồn hoán cột + đổi dấu · <code>Currency</code>: hằng ghim trong công thức (mọi sheet có cột) · "
     "<code>Reference number_adjust</code>: <b>58/60</b> do người gõ đè (ánh xạ ⛔ tạo hay đổi mã)", "<code>Ra-soat-Cau-truc-R-va-ERD.md</code> §2.1"],
    ["bố cục cột + bản khai ánh xạ của người <i>(đo 07/09)</i>",
     "<b>68</b> dòng chảy · <b>19</b> bố cục cột (<b>16</b> nếu chỉ đếm 5 trường FLS đọc); dòng 1 mỗi sheet = bản khai ánh xạ (<code>1</code>=Date … <code>6</code>=Reference number) "
     "do người duy trì, <b>68/68</b> sheet khai đủ 6 trường ⇒ <b>đáp án chấm có sẵn</b> cho AC30", "<code>fls/adapters/sao_ke.py</code> (mở đầu) · BA-05 DD-I06"],
    ["tiêu đề <code>P100 ▸ Bank Transactions</code> · <code>Cash Ledger Transactions</code>",
     "10 cột: <code>Transaction date · Description · Currency · Debit · Credit · Reference number · Source · Num · Check trùng · ,</code> (Cash Ledger thêm "
     "<code>Check trùng_Reference number</code> · <code>Month</code>) — đo 07/09", "BA-05 DD-I06 Adapter B"],
    ["bộ đọc tất định đã có ở R0 (đã gộp <code>7ae0917</code>)",
     "<b>7</b> mẫu ngày (ISO · <code>YYYY/M/D</code> · <code>a/b/YYYY</code> · <code>D-Mon-YY|YYYY</code> · <code>YYYYMMDD</code> · <code>YYYYMM</code> · số seri Sheets) + suy thứ tự D/M | M/D theo CẢ tệp · "
     "<b>4</b> mẫu số (phẩy nghìn · phẩy thập phân · chấm nghìn · thập phân phẩy bắt đầu bằng 0) · <b>5</b> luật vân tay <code>NH-01…05</code> cho <b>4</b> họ · "
     "cột đọc mỗi họ: bank <b>29</b> · FPS <b>15</b> · H1000 <b>9</b> · PLT <b>8</b> ⇒ v3.2.3 <b>tái dùng</b>, ⛔ viết lại ở mô hình",
     "<code>tools/ri_thang.py</code> :235-241 · :309-312 · :86-93 · :66-82"],
    ["lượt GIẢ R0 của chủ trên 4 tệp gốc 09/2026",
     "cả <b>4/4</b> tệp ra <code>R-NHAN-HO-01</code> (⛔ khớp vân tay RI nào): bank txns · cash ledger → <code>p100</code> 14 % · payroll H1350/H1360 → <code>bank</code> 0 % · so-chi-pm → "
     "<code>h1000</code> 10 %. Đọc ở mã: % = số tên <b>phải-có</b> của luật gần nhất có mặt ở hàng tiêu đề ÷ tổng tên phải-có của luật ấy ⇒ 14 % ≈ <b>1/7</b> (NH-02 có 7 tên) · "
     "10 % = <b>1/10</b> (NH-03 có 10 tên) — hai phân số này suy ngược, ⛔ có tệp để chạy lại", "<code>WO-403</code> · <code>ri_thang.py</code> :364-390"],
    ["tệp PLT cho 09/2026", "chủ ⛔ có tệp gốc nào", "<code>WO-403</code>"],
    ["mã xuất tệp <code>so-chi-pm</code> (bản xuất từ chính FLS)",
     "chuỗi <code>so-chi-pm</code> / <code>so_chi_pm</code> ở <code>fls/ tools/ tests/ docs/</code> (ngoài phiếu) = <b>0</b> · <code>text/csv</code> · <code>Content-Disposition</code> · "
     "<code>attachment; filename</code> ở <code>fls/ tools/</code> = <b>0</b> · <code>.csv</code> trong <code>fls/**/*.py|*.js</code> = <b>1</b> (lời văn ở <code>fls/api/nap_cua.py</code>, ⛔ đường xuất) ⇒ ở "
     "<code>c34d067</code> ⛔ có mã xuất CSV nào; tiêu đề PM 28 cột chỉ có ở <code>tools/sinh_lo_gia.py</code> (lô giả) và <code>PM_TIEU_DE_MONG_DOI</code> (<code>pm_join.py</code>) — "
     "⛔ cái nào chứng minh là tiêu đề tệp chủ xuất — Q1 chủ đã chốt: tệp THỬ khuôn, ⛔ cần tiêu đề (§4.5.5.5)", "grep 30/11 trước khi viết"],
    ["<b>SA chỉ-đọc 30/11 — <code>R |</code> nằm ở đâu</b>",
     "workbook RI <code>RAW</code> (có <code>Transaction Mapping L1</code>): <b>16</b> tab, <b>0</b> tab <code>R |</code> · workbook <code>ADJUSTED</code> (<code>ITL Ledge</code>): <b>12</b> tab, <b>0</b> tab <code>R |</code> · "
     "<code>P100 | Bank Transactions</code>: <b>71</b> tab, <b>64</b> tab <code>R |</code> · <code>P100 | Cash Ledger</code>: <b>32</b> tab, <b>8</b> tab <code>R |</code> (nhãn: số TAB; đo 07/09 là 60 nguồn bank — nay 64 tab)",
     "phiên này, <code>FLS_GSHEETS_SA_JSON_B64</code>; chỉ tên tab · số đếm"],
    ["SA 30/11 — bố cục <code>R |</code>",
     "hàng tiêu đề = <b>hàng 2</b> ở <b>72/72</b> tab · dòng 1 = khai ánh xạ ở <b>62/64</b> (bank) + <b>6/8</b> (cash) tab · ô có tên mỗi tab: bank 12–22 · cash 16–25 · chuỗi tên khối THÔ đứng trước cột <code>Date</code>: <b>15</b> khác nhau (bank) · <b>8</b> (cash) · "
     "chuỗi hàng tiêu đề ĐẦY ĐỦ: <b>56</b> khác nhau (bank) · <b>8</b> (cash) · tab bank có đủ 6 tên chuẩn (<code>Date · Description · Currency · Debit · Credit · Reference number</code>): <b>20/64</b>, cash <b>0/8</b> · "
     "lưới hàng (ô lưới, ⛔ dòng dữ liệu): bank 4–4.050 · cash 18–43.819", "như trên"],
    ["SA 30/11 — tên cột lặp lại",
     "<code>Currency</code> <b>72</b> tab · <code>Debit</code> · <code>Credit</code> · <code>Date</code> <b>64</b> · <code>Số bút toán/Reference number_adjust</code> <b>60</b> · <code>Số bút toán/Reference number</code> <b>44</b> · <code>Description</code> <b>30</b> · <code>Reference number</code> <b>28</b> · "
     "<code>Ngày giao dịch/Transaction date</code> <b>21</b> · <code>Running Balance</code> <b>21</b> · <code>Transaction ID</code> <b>19</b> · <code>Amount</code> <b>19</b> · cặp song ngữ <code>Nợ/Debit</code> · <code>Có/Credit</code> · <code>Diễn giải/Description</code> · <code>Số dư/Running balance</code> mỗi tên <b>16</b> tab (một bố cục dùng chung); tên chỉ ở ≤ 2 tab: <b>91</b> (⛔ in)", "như trên"],
    ["SA 30/11 — nhiễu ở hàng tiêu đề",
     "ô <code>#REF!</code> ở ≥ <b>10</b> tab · ô <code>0</code> ở ≥ <b>13</b> tab · ô dạng ngày (<code>11/11/2026</code> ở <b>9</b> tab · <code>11/27/2026</code> ở <b>7</b> tab) ⇒ vân tay tiêu đề phải chuẩn hoá lớp ô trước khi băm (§4.5.2.5 ⑦)", "như trên"],
    ["SA 30/11 — nguồn H1000 (workbook <code>H1000 Ledger</code>)",
     "<b>108</b> tab; <b>47</b> tab nguồn <code>NIS#/INT#/PIT#</code> có <b>MỘT</b> khuôn: hàng tiêu đề 4, 10 ô có tên (<code>No · ID PELine · Budget Code · Tháng thanh toán · Tháng sử dụng dịch vụ · From Code · By · Số lượng Emp · Amount (VND)</code>), <b>một</b> cột tiền, "
     "<b>0</b> tab có <code>PS Nợ</code>/<code>PS Có</code> ⇒ mỗi dòng một khoản phân bổ, ⛔ bảng rộng theo khoản; tab khớp <code>payroll</code>/<code>H1350</code>/<code>H1360</code>: chỉ <code>Estimate Payroll</code> ⇒ <code>H1350.Payroll</code> ⛔ nằm ở workbook này, cấu trúc <b>chưa đo</b>", "như trên"],
], ["cái gì", "số đo · nhãn nó đếm gì", "nguồn"])

# ═══════════════════════════════════════ §4.5.1.5 ═══════════════════════════════════════
OPT = """
<p>Chủ 30/11 cho agent 1 xử lý tệp gốc. Ba cách làm; chúng khác nhau ở chỗ <b>ai chạm tiền</b> và <b>ai chịu trách nhiệm cho dấu</b>.</p>
""" + bang([15, 27, 36, 22], [
    ["★A · khuôn mới ⇒ A1 (mô hình) ĐỀ XUẤT bản ánh xạ → người duyệt MỘT lần → lưu có phiên bản + vân tay khuôn → MÃ tất định áp mỗi lô → A4 đối chiếu Σ",
     "tiền ⛔ qua mô hình (mô hình chỉ thấy tên cột + hồ sơ do mã tính) · cùng khuôn, cùng ánh xạ ⇒ cùng đầu ra từng bit · chi phí mô hình theo KHUÔN (một lần), ⛔ theo dòng · "
     "người nhìn và xác nhận từng quy tắc dấu · khuôn đổi ⇒ ĐỎ có tên · tái dùng bộ đọc ngày/số đã đo ở R0",
     "<b>Costs:</b> (1) thêm một cú duyệt cho mỗi khuôn mới — một màn, 3 bảng, 16 bước ISP mới (gồm báo cáo đủ/thiếu); "
     "(2) <b>Σ chỉ chứng minh MÃ áp đúng quy tắc đã duyệt, ⛔ chứng minh QUY TẮC đúng</b>: hoán vế sai nhưng áp nhất quán thì Σ vẫn khớp — chốt cuối của dấu là <b>mắt người</b> ở bước duyệt, và vòng này "
     "⛔ tệp thứ 5 nên ⛔ có DIF CCR đứng sau (§4.5.4.5) — đây là rủi ro còn lại, chủ biết; "
     "(3) ánh xạ chỉ nói được các phép trong danh mục đóng — tệp cần phép mới (ví dụ duỗi bảng lương) phải mở danh mục bằng một quyết định; (4) tiêu đề đổi ⇒ ĐỎ làm chậm đúng ngày đó",
     DEC + " — chủ: <i>“Đồng ý phương án A”</i>"],
    ["B · A1 đọc từng dòng và tự viết dòng RI",
     "không cần danh mục phép; xử lý được tệp lạ hình dáng; không cần người duyệt khuôn",
     "tiền và dấu đi qua mô hình ở <b>mọi</b> dòng (R0 đo tháng 2026-09: bank <b>737</b> dòng có ngày · FPS <b>106</b> dòng — số DÒNG, ⛔ số giá trị tiền); đầu ra bất định (cùng tệp có thể ra hai kết quả); "
     "token tăng theo dòng; không có đáp án độc lập để đối chiếu (mô hình vừa đọc vừa viết ⇒ Σ so với chính nó); trái F0b (cái gì tất định thì MÃ làm)",
     BAC + " — chủ nêu: tiền/dấu qua mô hình, bất định, tốn token theo dòng"],
    ["C · giữ <code>QĐ-ITL-109</code>: kế toán tự xuất tab RI",
     "0 việc mới; ⛔ mở lại rủi ro dấu", "kế toán giữ nguyên việc chuẩn hoá tay hôm nay — đúng việc chủ muốn bỏ; chủ ⛔ có tệp gốc RI cho 09/2026; lượt GIẢ R0: 4/4 tệp gốc ⛔ nhận họ",
     BAC + " — chủ muốn A1 xử lý"],
], ["phương án", "được", "mất", "phán"]) + """
<p><b>Decision:</b> A — <span class="badge built">DECIDED · 2026-11-30</span> (chủ: <i>“Đồng ý phương án A”</i>). B và C ở lại làm biên bản (§A.15).</p>
<p><b>Điều sẽ làm đổi ý</b> <i>(đề xuất, chưa ký)</i>: ① trên khuôn GIỮ RIÊNG (AC30) có &gt; 20 % khuôn mà người phải sửa ≥ 1 quy tắc dấu hoặc kiểu ngày sau đề xuất, hai vòng liền ⇒ thiết kế lại phần ĐỀ XUẤT, giữ phần ÁP; "
"② một đối chiếu Σ ĐỎ ở lô thật khi ánh xạ đã duyệt và tệp ⛔ đổi ⇒ dừng đường tải tệp gốc, tìm lỗi ở lõi áp; ③ một nguồn đổi tiêu đề &gt; 1 lần/tháng ⇒ cân nhắc đồng bộ tự động (đường kế tiếp) thay vì tải tay.</p>
"""

# ═══════════════════════════════════════ §4.5.2.5 ═══════════════════════════════════════
S1_4 = S1_4 + "<p><b>Đính chính tiền đề (Đ1, đo SA 30/11):</b> lời bàn giao nói <i>“<code>R |</code> nằm ở workbook RI”</i> — <b>⛔ đúng</b>: workbook RI (<code>RAW</code> · <code>ADJUSTED</code>) có <b>0</b> tab <code>R |</code>; chúng ở hai workbook P100 (64 + 8 tab). Vì vậy đáp án chấm cho A1 là <b>khối chuẩn hoá cùng tab</b> + <code>Bank Transactions</code> khoá theo <code>Source</code> (so ngang sang <code>Transaction Mapping L1</code> chỉ gián tiếp, qua chuỗi A-CCR → Ledger 112 → ITL RAW).</p>" + "<p><b>Ba phương án cho tệp gốc</b> — khác nhau ở chỗ <b>ai chạm tiền</b> và <b>ai chịu trách nhiệm cho dấu</b> (§A.15):</p>" + OPT.replace(
    "<p>Chủ 30/11 cho agent 1 xử lý tệp gốc. Ba cách làm; chúng khác nhau ở chỗ <b>ai chạm tiền</b> và <b>ai chịu trách nhiệm cho dấu</b>.</p>\n", "")

# ═══════════════════════════════════════ §4.5.1.5 ═══════════════════════════════════════
S1_5 = H("h4", "v323-1-5", "4.5.1.5", "SYSTEM: v3.2.3 — A1 báo cáo ĐỦ / THIẾU so với RI và vòng bổ sung tệp " + DE) + """
<blockquote><i>“kế toán vẫn upload lên các file mà họ có, thiếu hay cần bổ sung file gì để đạt được RI thì agents trả kết quả và họ sẽ bổ sung”</i> — chủ, 2026-11-30
(bổ sung vào <code>WO-403</code>, qua orchestrator).</blockquote>
<p>Đây là <b>phần thứ nhất</b> của việc A1, ⛔ chú thích: kế toán tải <b>những tệp họ có</b> (bao nhiêu tệp, khuôn nào cũng được); A1 trả một <b>báo cáo đủ / thiếu so với RI</b>;
kế toán bổ sung vào <b>cùng lô</b>; A1 báo lại; lô chỉ đi tiếp khi đủ — hoặc phần thiếu được luật mượn lấp, có cờ.</p>
<p><b>① Trạng thái một dòng báo cáo</b> — dòng = (họ × cột RI) hoặc (họ × kỳ); mọi trạng thái do <b>MÃ</b> tính:</p>
""" + bang([17, 38, 27, 18], [
    ["ĐỦ", "cột / kỳ được phủ bởi một tệp đã tải + ánh xạ đã duyệt (hoặc tệp đã ở dạng RI)", "mã", "⛔ chặn"],
    ["THIẾU", "cột <b>BẮT BUỘC</b> ⛔ tệp nào phủ, hoặc họ có <b>0 dòng</b> trong kỳ (Đ3: tập rỗng là kết quả)", "<code>R-DU-01</code> cột · <code>R-DU-02</code> kỳ", "<b>chặn</b> " + ctl("Chạy agent")],
    ["CHỜ DUYỆT", "chỉ được phủ bởi ánh xạ DE_XUAT chưa duyệt (§4.5.2.5)", "<code>R-DU-04</code>", "<b>chặn</b>"],
    ["ĐỦ-NHỜ-MƯỢN", "thiếu kỳ nhưng có bản gần nhất trước đó — luật mượn (§4.5.2.4), cờ MƯỢN", "<code>R-DU-05</code> (VÀNG)", "⛔ chặn"],
    ["THIẾU NÊN CÓ", "cột NÊN CÓ chưa phủ", "<code>R-DU-03</code> (VÀNG)", "⛔ chặn"],
    ["KHÔNG ĐO ĐƯỢC", "họ chưa có bản khai RI-cần (PLT chủ tải, chưa ký khai — C5)", "<code>R-DU-06</code> (ĐỎ, Đ5)", "<b>chặn</b> — ⛔ coi là đủ"],
], ["trạng thái", "nghĩa", "luật", "chặn Chạy agent?"]) + """
<p><b>② Bản khai RI-cần</b> — DỮ LIỆU (⛔ mã), sinh từ khai sẵn có, ⛔ chép tên cột lần hai (bài <code>test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he</code>):</p>
""" + bang([11, 37, 26, 26], [
    ["bank", "<b>6 khoá</b>: Ngày chứng từ · Số chứng từ · Đơn vị tiền tệ · PS Nợ · PS Có · Tài khoản (Tài khoản có thể phủ bằng phép TRA qua <code>Source</code>)", "23 cột còn lại của 29 cột bộ đọc", "khoá = T3 (§4.5.2.3) · 29 = <code>LUOC_DO[\"bank\"]</code> (<code>ri_thang.py</code>)"],
    ["FPS", "<b>2 khoá</b>: ID PMLine · Reference number", "13 cột còn lại của 15", "T3 · 15 = <code>LUOC_DO[\"p100\"]</code>"],
    ["H1000", "<b>KEY7</b> (7 cột: cột 0–6, trùng L1)", "2 cột còn lại của 9", "AP §4.5.2.1 · 9 = <code>LUOC_DO[\"h1000\"]</code>; ⚠ T3 chưa khai khoá H1000 ⇒ đề xuất"],
    ["PLT", "<b>chưa khai</b> — lược đồ lấy theo tệp chủ (C5) ⇒ KHÔNG ĐO ĐƯỢC tới khi chủ ký bản khai", "8 cột bộ đọc", "8 = <code>LUOC_DO[\"plt\"]</code>"],
], ["họ", "BẮT BUỘC (đề xuất)", "NÊN CÓ", "cơ sở"]) + """
<p>Nhãn (Đ4): 29 · 15 · 9 · 8 là số <b>cột bộ đọc R0</b> đọc, ⛔ số cột của tệp. Q4 đã chốt A 30/11 (§4.5.5.5): BẮT BUỘC = khoá giao dịch của bank · FPS · H1000; PLT chờ chủ khai.</p>
<p><b>③ Danh mục nguồn đã đo</b> — đầu vào của lời nhắc và của gợi ý; cột ⛔ có trong danh mục ⇒ lời nhắc ghi <i>chưa rõ — hỏi kế toán</i>, ⛔ bịa tên tệp:</p>
""" + bang([20, 38, 42], [
    ["bank — khoá giao dịch", "<code>Transaction Mapping L1</code> (hàng 3, 38 cột) · <code>Transaction Original</code> (7 cột) · <code>P100 ▸ Bank Transactions</code> (hàng 2, 10 cột)",
     "<code>Ngày chứng từ · Số chứng từ · Diễn giải · Đơn vị tiền tệ · PS Nợ · PS Có · Tài khoản</code> | <code>Transaction date · Description · Currency · Debit · Credit · Reference number · Source</code>"],
    ["bank — Tài khoản", "tra <code>Source</code> qua Mapping Master (phép TRA)", "<code>Source</code> (mã sheet tài khoản)"],
    ["FPS — ID PMLine · Reference number", "<code>[Importrange]PM_Unpivot</code> (hàng 2, 28 cột)", "<code>ID PMLine · Reference number · Status_Final …</code>"],
    ["H1000 — khoá + kỳ", "<code>1.3 Ledger NIS/INT/COM &lt;năm&gt;</code> + <code>1.3 Ledger PIT &lt;năm&gt;</code> (hàng 3, 37 cột)", "cột 0–6 như L1"],
    ["PLT", "<code>CFA2 | MID 3 | {GI,OMC} Platform Data Ledger</code> (hàng 7, 30 cột — <b>đã tính</b>, ⚠ vòng tròn) · nguồn thô Looker <b>chưa đo</b>", "<code>No Transactions Per Vendor · PE Amount · PM Amount · ITL ID</code>"],
], ["cột / kỳ thiếu", "tệp / tab lấp được (đã đo)", "tiêu đề ví dụ (tên cột đã đo)"]) + """
<p><b>④ Mã làm gì, mô hình làm gì</b> — lời nhắc luôn nêu <b>họ · cột (hoặc kỳ) · cần tệp / tab gì · ví dụ</b>; ví dụ lời nhắc:
<i>“thiếu cột <code>ID PMLine</code> cho họ FPS — cần tệp/tab <code>[Importrange]PM_Unpivot</code> (xuất CSV, hàng tiêu đề 2); tiêu đề ví dụ: <code>ID PMLine · Reference number</code>”</i> ·
<i>“thiếu kỳ 2026-09 của H1000 — tải bản tháng 9 (<code>1.3 Ledger NIS/INT/COM</code>) hoặc dùng luật mượn (đang có 2026-08)”</i>.</p>
""" + bang([14, 52, 34], [
    ["MÃ", "vân tay khuôn · phủ cột · phủ kỳ · trạng thái dòng · lời nhắc theo khuôn (họ · cột · tệp/tab · ví dụ) — tra từ danh mục nguồn khi cột có đúng MỘT nguồn", "chạy được khi mô hình tắt; tất định: hai lần ⇒ cùng băm"],
    ["MÔ HÌNH A1", "chỉ khi cột có ≥ 2 nguồn trong danh mục, hoặc kế toán tải tệp lạ: CHỌN id nguồn trong danh mục + lý do một câu", "⛔ tiền · ⛔ nguồn ngoài danh mục (bị loại ⇒ <i>chưa rõ — hỏi kế toán</i>)"],
    ["khi mô hình lỗi / hết giờ", "báo cáo vẫn đủ phần mã; dòng ghi <i>gợi ý nguồn: không có</i>", "⛔ chặn, ⛔ báo cáo trống"],
], ["", "làm gì", "ràng buộc"]) + """
<p><b>⑤ Vòng lặp của lô</b> — mọi bước chỉ-thêm:</p>
""" + bang([17, 43, 40], [
    ["DANG_NHAN", "kế toán thả tệp (bất kỳ số tệp, khuôn nào)", "→ BAO_CAO"],
    ["BAO_CAO rN", "mã tính đủ / thiếu từ MỌI tệp đã vào lô; mỗi rN một dòng chỉ-thêm", "→ THIEU · CHO_DUYET · DU · DU_NHO_MUON"],
    ["THIEU · CHO_DUYET", "còn dòng THIẾU / CHỜ DUYỆT / KHÔNG ĐO ĐƯỢC", ctl("Bổ sung tệp") + " hoặc duyệt ánh xạ ⇒ rN+1"],
    ["DU · DU_NHO_MUON", "hết THIẾU và hết CHỜ (có thể còn THIẾU NÊN CÓ, MƯỢN)", ctl("Nạp lô") + " → " + ctl("Chạy agent") + " mở"],
], ["trạng thái lô", "điều kiện vào", "ra"]) + ul(
    "Bổ sung vào <b>CÙNG lô</b> (⛔ lô mới). Mỗi lần là một sự kiện chỉ-thêm (loại · vân tay tệp · vân tay khuôn · người · giờ); báo cáo r1…rN−1 còn xem được.",
    "Tệp <b>cùng vân tay</b> ⇒ <i>không đổi</i> (0 sự kiện mới). Tệp khác vân tay ⇒ mặc định <b>CỘNG THÊM</b>; <b>thay</b> một tệp cũ là hành động riêng " + ctl("Thay tệp…") + " (ghi sự kiện, tệp cũ còn, báo cáo ghi tên tệp bị thay).",
    "Bổ sung SAU khi đã chạy agent ⇒ lượt agent cũ ⛔ bị xoá; cần " + ctl("Chạy agent") + " lại (lượt mới, §4.5.3.1).",
    "<b>T8</b> (§4.5.2.3: đủ họ cho chuỗi — bank + FPS) là <b>trường hợp riêng</b> (thiếu cả họ) của báo cáo này; luật mượn (§4.5.2.4) giữ nguyên: bank · FPS của chính kỳ vẫn BẮT BUỘC, H1000 · PLT mượn theo tháng ⇒ ĐỦ-NHỜ-MƯỢN.",
) + bang([15, 28, 40, 17], [
    ["★A · CỘNG THÊM mặc định", "nhiều tệp bank của nhiều tài khoản cùng kỳ là bình thường; ⛔ mất dòng", "<b>Costs:</b> tệp xuất lại (khác vân tay, trùng nội dung) có thể nhân đôi dòng ⇒ chặn bằng <code>content_key</code> ở nạp (T6) + báo <i>bo_qua_trung</i>", QUYET],
    ["B · THAY mặc định theo (họ, kỳ, khuôn)", "gọn", "mất dữ liệu tài khoản khác IM LẶNG — sai tiền", BAC + " — đề xuất bác"],
], ["phương án", "được", "mất", "phán"]) + """
<p><b>Điều sẽ làm đổi ý</b> <i>(đề xuất)</i>: nếu quá nửa lần bổ sung trong 3 tháng là <i>thay</i> chứ ⛔ <i>thêm</i> ⇒ B thành mặc định, A thành hành động riêng.</p>
<p><b>⑥ Dữ liệu</b> <i>(tên là ĐỀ XUẤT, ⛔ migration — bước AX12)</i>: <code>fls_lo_su_kien</code> (lo_id · seq · loai ∈ {TAI_TEP, BO_SUNG, THAY_TEP} · van_tay_tep · van_tay_khuon · tham_chieu_thay · actor · luc) ·
<code>fls_lo_bao_cao</code> (lo_id · rev · trang_thai ∈ {THIEU, CHO_DUYET, DU, DU_NHO_MUON} · noi_dung jsonb: dòng = họ · cột/kỳ · mức · trạng thái · phủ bởi · lời nhắc · ma_bam · luc) ·
bản khai RI-cần (họ · cột · mức · phiên bản). Chỉ-thêm (trigger cấm UPDATE/DELETE như <code>fls_itl</code>, INV-I08); ⛔ giá trị ô trong <code>noi_dung</code>.</p>
"""

# ═══════════════════════════════════════ §4.5.2.5 ═══════════════════════════════════════
S2_5 = H("h4", "v323-2-5", "4.5.2.5", "RI: bản ánh xạ — vòng đời, hợp đồng mô hình, quy tắc dấu · ngày, dữ liệu, đối chiếu A4, chấm khuôn giữ riêng " + DE) + """
<p>Bản ánh xạ là <b>dữ liệu</b>, ⛔ mã: nó mô tả CÁCH ĐỌC một khuôn tệp gốc để ra dạng RI. Mô hình A1 đề xuất · người duyệt · mã áp · A4 đối chiếu. Mọi bước ghi đều chỉ-thêm. Đây là một nửa việc của A1 ở lô; nửa kia là <b>báo cáo đủ / thiếu so với RI</b> (§4.5.1.5): khuôn KHUON_MOI / DE_XUAT hiện thành dòng <i>CHỜ DUYỆT</i> của báo cáo.</p>
<p><b>① Vòng đời</b> — tám trạng thái:</p>
""" + bang([4, 14, 44, 38], [
    ["1", "TEP_GOC", "MÃ: tải tệp → tìm hàng tiêu đề → dựng vân tay khuôn", "hàng tiêu đề + vân tay; ⛔ nhận theo tên tệp"],
    ["2", "DA_DUYET", "MÃ: vân tay trùng đúng một phiên bản đã duyệt", "áp bản đó (⛔ gọi mô hình)"],
    ["3", "KHUON_MOI", "MÃ: vân tay lạ và ⛔ giống khuôn đã duyệt nào ≥ ngưỡng S", "<code>R-ANHXA-02</code> — CHỜ; F04 hiện <i>khuôn mới — chờ duyệt ánh xạ</i>"],
    ["4", "DE_XUAT", "A1 (mô hình): đề xuất ánh xạ từ tên cột + hồ sơ cột", "một dòng chỉ-thêm, nguồn <code>a1:&lt;mô hình&gt;</code>, kèm lý do + độ tin; qua canh 0 tiền"],
    ["5", "DUYET (vN)", "NGƯỜI: xác nhận từng dòng + riêng từng quy tắc dấu, xem đối chiếu thử, bấm " + ctl("Duyệt ánh xạ"),
     "dòng chỉ-thêm vN: người · giờ · băm nội dung; sửa ⇒ vN+1, vN giữ làm biên bản"],
    ["6", "AP_DUNG", "MÃ: áp vN lên lô, ra tệp dạng RI trong bộ nhớ", "bản ghi áp: vN · vân tay · số dòng · Σ"],
    ["7", "DOI_CHIEU", "A4 (mã thuần): Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá", "XANH ⇒ đi tiếp T1/T2 (soát · ảnh · nạp) · ĐỎ ⇒ khoá " + ctl("Nạp lô") + ", nêu tên luật"],
    ["8", "LECH_KHUON", "MÃ: vân tay lạ nhưng giống một khuôn đã duyệt (≥ S)", "ĐỎ <code>R-ANHXA-03</code> + tên cột thiếu · thừa · đổi chỗ; người chọn " + ctl("Tạo phiên bản mới") + " (⇒ 4) hoặc " + ctl("Đây là khuôn khác") + " (⇒ 3)"],
], ["#", "trạng thái", "ai làm gì", "ra gì"]) + """
<p><b>② Hợp đồng mô hình A1</b> — mô hình ⛔ thấy tiền; đầu ra là lược đồ đóng:</p>
""" + bang([14, 42, 22, 22], [
    ["vào (mã dựng)", "tên cột theo thứ tự + vị trí · hồ sơ mỗi cột do mã tính: kiểu đoán (ngày · số · chữ), % ô rỗng, hình dạng chữ (<code>99/99/9999</code>, <code>9,999.99</code>), "
                      "cặp cột rỗng bù nhau · <b>k = 3 dòng mẫu đã che</b>: ô tiền / ô số → hình dạng; số có dạng tiền trong ô chữ → hình dạng; ô ngày → hình dạng + bằng chứng mã đếm; ô số TK / tên TK → hình dạng; "
                      "cột cấm (email) bỏ TRƯỚC khi đọc · danh mục đóng (cột RI đích, dạng ngày, dạng số, SD-n, phép)", "⛔ giá trị tiền (kể cả nằm trong ô chữ) · ⛔ tổng · ⛔ cột cấm", "diễn giải · mã nguồn đọc nguyên; chỉ qua OpenRouter ZDR (§4.5.3.5 c)"],
    ["ra (lược đồ)", "mỗi cột gốc: {vị trí, cột RI | BỎ, phép ∈ danh mục, tham số ∈ danh mục, lý do ≤ 1 câu, độ tin ∈ {cao, vừa, thấp}} + hàng tiêu đề + họ đích",
     "⛔ trường số tự do · ⛔ công thức", "⛔ chuỗi chứa giá trị ô"],
    ["canh (mã)", "(a) kiểm lược đồ · (b) tập giá trị tiền của tệp do MÃ dựng ∩ (lời gọi ∪ đầu ra) = ∅ · (c) chuỗi ≥ 4 chữ số liền hoặc số có dấu phân cách trong đầu ra ⇒ ĐỎ "
                  "(trừ vị trí cột · phiên bản)", "ĐỎ <code>R-ANHXA-04</code>", "chứng minh ĐỎ bằng mô hình GIẢ chép một ô tiền (AC26)"],
], ["", "nội dung", "cấm", "ghi chú"]) + """
<p><b>②b A1 đọc gì — C9</b> (chủ chốt 30/11, qua orchestrator: <i>“đồng ý các đề xuất”</i>):</p>
""" + bang([14, 26, 34, 26], [
    ["★A · TÊN CỘT + hồ sơ do mã tính + <b>vài dòng mẫu đã che tiền</b>", "A1 đọc được diễn giải · mã nguồn · hình dạng ngày ⇒ đề xuất đúng hơn cho khuôn lạ; mọi phép biến đổi và mọi số tiền ở MÃ",
     "<b>Costs:</b> (1) che sai ⇒ rò tiền — nên che theo HÌNH DẠNG (⛔ theo danh sách cột) và có bài canh che (AC26); (2) ô chữ chứa số tiền (diễn giải) phải che theo mẫu số; "
     "(3) diễn giải / mã nguồn là dữ liệu thật ⇒ chỉ qua OpenRouter ZDR, ⛔ cột cấm, số TK / tên TK → hình dạng; (4) lời gọi dài thêm k = 3 dòng", DEC + " — chủ <i>“đồng ý các đề xuất”</i>"],
    ["B · dòng đầy đủ kể cả tiền", "đơn giản; mô hình thấy đủ", "tiền qua mô hình — trái AC26 và <code>INV-I23</code> đề xuất; ZDR ⛔ đủ che; ⛔ thể canh 0 tiền", BAC + " — chủ bác"],
    ["C · chỉ tên cột + hồ sơ", "an toàn nhất; lời gọi ngắn", "A1 ⛔ thấy diễn giải / mã nguồn ⇒ khuôn lạ khó đề xuất đúng; tỉ lệ cột người phải sửa (AC30) tăng", BAC + " — chủ bác"],
], ["phương án", "được", "mất", "phán"]) + """
<p><b>Điều sẽ làm đổi ý:</b> dấu rò tiền &gt; 0 ở bất kỳ lô thật nào (bài canh che đỏ ngoài thử) ⇒ lùi về C trong khi sửa phép che; hoặc trên khuôn giữ riêng (AC30) C cho tỉ lệ cột người phải sửa ≈ A ⇒ bỏ dòng mẫu.</p>
<p><b>③ Danh mục phép</b> — đóng; A1 chỉ CHỌN trong đó, ⛔ viết công thức:</p>
""" + bang([9, 29, 31, 31], [
    ["CHON", "đặt một cột gốc vào một cột RI", "vị trí + tên cột gốc → cột RI (<code>KEY7</code> + cột khối)", "<b>đã thấy</b>: 19 bố cục / 68 dòng chảy (07/09) · SA 30/11: 72 tab, 15 + 8 khối thô khác nhau"],
    ["NGAY", "đọc chữ thành ngày ISO", "NG-1…NG-7 (bảng ⑤) + thứ tự DM | MD cho <code>a/b/YYYY</code>", "<b>đã thấy</b> 36/60 nguồn bóc ngày bằng công thức riêng; phủ của 7 dạng trên 36 nguồn ấy: <b>chưa đo</b>"],
    ["SO", "đọc chữ thành số (Decimal)", "SO-1…SO-3 (bảng ⑤)", "<b>đã thấy</b>: <code>chuan_so</code> của R0 (4 mẫu)"],
    ["DAU", "ghép cột tiền gốc vào PS Nợ · PS Có", "SD-1…SD-5 (bảng ④)", "<b>đã thấy</b> SD-1 và (một phần) SD-3: 23/60 nguồn có <code>*(-1)</code>"],
    ["HANG", "đặt một hằng cho cột RI mà tệp ⛔ có", "giá trị hằng do NGƯỜI nhập lúc duyệt", "<b>đã thấy</b>: <code>Currency</code> hằng ghim trong công thức"],
    ["TRA", "tra mã qua bảng cấu hình có sẵn", "khoá = cột gốc; bảng = <code>fls_mapping_master</code>", "<b>đã thấy</b>: <code>Source</code> → Tài khoản (BA-05 Adapter B)"],
    ["BO", "bỏ cột", "— (bắt buộc cho cột cấm T2)", "<b>đã thấy</b>: <code>Check trùng</code> · <code>Num</code> · email"],
    ["DUOI", "duỗi bảng rộng thành dài (cột định danh + danh sách cột giá trị)", "cột định danh · danh sách cột giá trị · tên khoản", "<b>chưa thấy</b> — chỉ mở khi tệp thật cần (Q3); ⛔ vào danh mục tới khi chủ chốt"],
], ["phép", "làm gì", "tham số (đóng)", "đã thấy ở nguồn đã đo?"]) + """
<p><b>④ Quy tắc dấu</b> — mỗi quy tắc có tên, phép tính bằng chữ, và <b>đại số A4 dùng để đối chiếu</b> (đường độc lập với bộ chuẩn hoá). Quy tắc ngoài bảng ⇒ ĐỎ <code>R-ANHXA-09</code>:</p>
""" + bang([9, 29, 22, 22, 18], [
    ["SD-1", "<b>GIỮ</b> · PS Nợ = +Nợ gốc · PS Có = +Có gốc", "Σ PS Nợ = Σ Nợ gốc · Σ PS Có = Σ Có gốc", "<b>đã thấy</b>: <code>ARRAYFORMULA(IF(&lt;thô&gt;=\"\",\"\",&lt;thô&gt;))</code>", "bài SD-1 (AC28)"],
    ["SD-2", "<b>HOÁN VẾ</b> · PS Nợ = +Có gốc · PS Có = +Nợ gốc", "Σ PS Nợ = Σ Có gốc · Σ PS Có = Σ Nợ gốc", "chưa tách khỏi SD-3 trong số đo 23/60", "bài SD-2"],
    ["SD-3", "<b>HOÁN VẾ + ĐỔI DẤU VẾ CÓ</b> · PS Nợ = +Có gốc · PS Có = −Nợ gốc", "Σ PS Nợ = Σ Có gốc · Σ PS Có = −Σ Nợ gốc",
     "<b>đã thấy</b> ở một nguồn VPB: <code>Credit = F*(-1)</code>, <code>Debit</code> lấy cột G (<code>Ra-soat…</code> §2)", "bài SD-3"],
    ["SD-4", "<b>ĐỔI DẤU VẾ CÓ, KHÔNG HOÁN</b> · PS Nợ = +Nợ gốc · PS Có = −Có gốc", "Σ PS Nợ = Σ Nợ gốc · Σ PS Có = −Σ Có gốc", "chưa tách khỏi SD-3", "bài SD-4"],
    ["SD-5", "<b>MỘT CỘT CÓ DẤU</b> x: x &gt; 0 ⇒ PS Nợ = x · x &lt; 0 ⇒ PS Có = −x · x rỗng ⇒ cả hai rỗng · x = 0 ⇒ ĐỎ <code>R-ANHXA-08</code> (⛔ đoán vế)",
     "Σ PS Nợ = Σ x⁺ · Σ PS Có = Σ |x⁻|", "chưa thấy ở nguồn nào đã đo — đóng cho đủ; tệp thật cần mới bật", "bài SD-5"],
], ["mã", "phép tính", "đại số A4 dùng", "đã thấy?", "bài canh"]) + """
<ul class="tbl-notes"><li>Nhãn (Đ4): 23/60 đếm <b>nguồn</b> có <code>*(-1)</code>; ⛔ tách được bao nhiêu nguồn là SD-2 · SD-3 · SD-4 — việc của bước đo <b>AX0</b> (đọc công thức bằng SA).</li>
<li>Mỗi bài SD-n: tiền Decimal vào → ra đúng dấu và đúng vế · ô rỗng ⇒ rỗng (⛔ 0) · Σ khớp đại số. Thêm một quy tắc vào danh mục mà thiếu bài ⇒ ĐỎ (bài canh đếm).</li></ul>
<p><b>⑤ Ngày và số</b> — mã đọc đúng các mẫu R0 đã có; ⛔ mô hình viết công thức đọc:</p>
""" + bang([9, 49, 42], [
    ["NG-1…2", "<code>YYYY-M-D</code> · <code>YYYY/M/D</code>", "—"],
    ["NG-3", "<code>a/b/YYYY</code> — thứ tự <b>DM</b> hoặc <b>MD</b> do NGƯỜI chọn lúc duyệt", "mã in bằng chứng: ô chắc D/M · chắc M/D · mơ hồ (như <code>suy_thu_tu_ngay</code>); tệp trộn hai chiều ⇒ ĐỎ"],
    ["NG-4…7", "<code>D-Mon-YY|YYYY</code> · <code>YYYYMMDD</code> · <code>YYYYMM</code> (⇒ ngày 1) · số seri Sheets", "ngoài bảy dạng ⇒ ĐỎ <code>R-ANHXA-08</code> nêu cột + số ô (⛔ giá trị)"],
    ["SO-1…3", "phẩy nghìn · chấm thập phân | chấm nghìn · phẩy thập phân | phẩy thập phân", "dạng mơ hồ (<code>1.234</code> · <code>1,234</code>) do NGƯỜI chọn lúc duyệt, ⛔ đoán lặng; ô ⛔ khớp ⇒ ĐỎ <code>R-ANHXA-08</code>"],
], ["mã", "dạng", "ghi chú"]) + """
<p><b>⑥ Mô hình dữ liệu</b> <i>(tên bảng/cột là ĐỀ XUẤT, ⛔ migration — bước AX4)</i>:</p>
""" + bang([19, 49, 32], [
    ["<code>fls_khuon_goc</code>", "khuon_id · van_tay_td (sha256 của tên cột đã chuẩn hoá NFC · casefold, ĐÚNG THỨ TỰ) · van_tay_tap (sha256 của tập tên đã sắp) · so_cot · hang_td · ho_dich · tao_luc · actor",
     "chỉ-thêm · UNIQUE(van_tay_td)"],
    ["<code>fls_anh_xa</code>", "anh_xa_id · khuon_id · version · trang_thai ∈ {DE_XUAT, DUYET, THU_HOI} · noi_dung jsonb · ma_bam_noi_dung · nguon_de_xuat (<code>a1:&lt;mô hình&gt;</code> | <code>nguoi</code>) · "
     "ly_do jsonb · tokens · usd · nguoi_duyet · duyet_luc", "chỉ-thêm (trigger cấm UPDATE/DELETE như <code>fls_itl</code>, INV-I08) · UNIQUE(khuon_id, version) · sửa ⇒ version mới · ⛔ cột nào chứa giá trị ô"],
    ["<code>fls_anh_xa_ap_dung</code>", "lo_id · tep · anh_xa_id · version · van_tay_td · n_dong_goc · n_dong_ra · n_dong_rong · tong_no_goc_dc · tong_co_goc_dc · tong_no_ra · tong_co_ra (numeric, ⛔ float) · "
     "ket_qua ∈ {XANH, DO} · luat_do · luc", "chỉ-thêm; mỗi lần áp một dòng"],
], ["bảng", "cột", "luật"]) + """
<ul class="tbl-notes"><li>Đề xuất bất biến <b>INV-I23 — tiền ⛔ qua mô hình</b> (chưa đăng ký ở <code>11_INVARIANTS.md</code>; fls-ba đăng ký khi chủ duyệt).</li>
<li>Ràng buộc có sẵn phải giữ: bài <code>test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he</code> (⛔ chép cặp chữ <code>"Reference number"</code> + <code>"Currency"</code> ra tệp <code>.py</code> ngoài <code>sao_ke.py</code>) ⇒ "
"tên cột RI đích lấy từ bản khai hiện có, ⛔ khai lại.</li></ul>
<p><b>⑦ Vân tay khuôn và lệch tiêu đề</b> — ba kết cục, ⛔ áp im lặng:</p>
""" + bang([20, 44, 36], [
    ["trùng đúng", "<code>van_tay_td</code> = một phiên bản DUYET", "áp tất định, ⛔ mô hình"],
    ["giống nhưng khác", "<code>van_tay_td</code> lạ và độ giống (Jaccard của tập tên cột) ≥ S với một khuôn đã duyệt",
     "ĐỎ <code>R-ANHXA-03</code> nêu cột thiếu · thừa · đổi chỗ + phiên bản đã duyệt (⛔ giá trị); ⛔ áp vN, ⛔ sửa vN"],
    ["khuôn mới", "độ giống &lt; S với mọi khuôn đã duyệt", "KHUON_MOI ⇒ A1 đề xuất"],
    ["S", "tham số — <b>đề xuất 0,6, CHƯA đo</b> (đo được trên 72 tab <code>R |</code>, ⛔ cần tiêu đề của chủ)", "bước AX5 đo bằng SA chỉ-đọc; ⛔ đo được ⇒ ĐỎ (Đ5), ⛔ mặc định im lặng"],
], ["kết cục", "điều kiện", "hành động"]) + """
<ul class="tbl-notes"><li><b>Chuẩn hoá LỚP Ô trước khi băm</b> (đo SA 30/11 ở 72 tab <code>R |</code>): hàng tiêu đề có ô <code>#REF!</code> ở ≥ <b>10</b> tab · ô <code>0</code> ở ≥ <b>13</b> tab · ô dạng ngày ở ≥ <b>16</b> tab (<code>11/11/2026</code> ở 9, <code>11/27/2026</code> ở 7) ⇒ ô lỗi · số · ngày thay bằng <b>lớp ô</b> (<code>&lt;lỗi&gt;</code> · <code>&lt;số&gt;</code> · <code>&lt;ngày&gt;</code>) rồi mới băm; ⛔ làm vậy thì vân tay đổi theo ngày ⇒ ĐỎ <code>R-ANHXA-03</code> GIẢ mỗi ngày.</li><li>Hàng tiêu đề của khuôn lạ: heuristic của mã (hàng đầu tiên trong 10 hàng đầu có ≥ 3 ô chữ và hàng liền sau có ≥ 1 ô số/ngày) — <b>chưa đo</b>; người xác nhận ở màn duyệt; ⛔ tìm được ⇒ <code>R-ANHXA-01</code>.</li>
<li>Áp theo TÊN <b>và</b> VỊ TRÍ: tên cột tại vị trí đã duyệt phải khớp (vân tay trùng đảm bảo); ⛔ theo vị trí đơn thuần (BA-05 Adapter C: <code>G=Source</code> ở một nơi, <code>G=Tài khoản</code> ở nơi khác).</li></ul>
<p><b>⑧ A4 đối chiếu gốc ↔ chuẩn hoá</b> — Decimal, dung sai 0:</p>
""" + bang([20, 44, 36], [
    ["số dòng", "dòng dữ liệu gốc = dòng ra + dòng rỗng (toàn ô rỗng)", "<code>R-ANHXA-07</code>"],
    ["Σ Nợ", "Σ PS Nợ ra = đại số SD của Σ cột gốc — tính TRỰC TIẾP từ tệp gốc bằng đường KHÁC bộ chuẩn hoá", "<code>R-ANHXA-05</code>"],
    ["Σ Có", "như Σ Nợ", "<code>R-ANHXA-06</code>"],
    ["dòng có tiền bị loại", "⛔ cho phép: dòng có tiền ⇒ vào ra hoặc ĐỎ có tên; ⛔ rơi im lặng (INV-I06)", "<code>R-ANHXA-07</code>"],
    ["dung sai", "0 · Decimal · ⛔ float · ⛔ làm tròn", "—"],
], ["phép", "công thức", "khi lệch"]) + """
<p><b>Giới hạn thật (Đ5).</b> Đối chiếu Σ chứng minh <b>mã áp đúng quy tắc đã duyệt</b>; ⛔ chứng minh quy tắc ĐÚNG. Chốt cuối của dấu là <b>người duyệt</b>: xác nhận riêng từng quy tắc dấu + xem 3 dòng mẫu gốc ↔ chuẩn hoá cạnh nhau
(chỉ người thấy, ⛔ mô hình). Vòng này ⛔ tệp thứ 5 nên EBT · EBA · DIF <i>chưa đo được</i> ⇒ ⛔ chốt chặn ở hạ nguồn cho sai dấu nhất quán.</p>
<p><b>⑨ Chấm đề xuất trên khuôn GIỮ RIÊNG</b> (chống overfit — AC30):</p>
""" + ul(
    "<b>Sổ khuôn thử:</b> mỗi khuôn một thẻ <code>dev</code> | <code>giu_rieng</code> + băm tiêu đề + đáp án (bản ánh xạ người duyệt, hoặc dòng 1 + công thức của <code>R |</code>) ở tệp RIÊNG mà A1 ⛔ đọc.",
    "<b>Nguồn khuôn (đã đo SA chỉ-đọc 30/11):</b> <b>72</b> tab <code>R |</code> — 64 ở <code>P100 | Bank Transactions</code>, 8 ở <code>P100 | Cash Ledger</code> (⛔ ở workbook RI: <b>0</b>) · hàng tiêu đề = hàng 2 ở 72/72 · khối THÔ trước cột <code>Date</code>: 15 chuỗi khác nhau (bank) · 8 (cash) · đáp án = <b>khối chuẩn hoá cùng tab</b> (khai dòng 1: 62/64 + 6/8 tab) + công thức <code>*(-1)</code>; <b>so ĐẦU CUỐI</b>: áp ánh xạ lên khối thô rồi so từng dòng với khối chuẩn hoá của kế toán bằng MÃ (ngày · Nợ · Có · Reference) — report chỉ SỐ ĐẾM. 4 tệp chủ tải = lô thật đầu tiên, ⛔ điều kiện tiên quyết; <code>so-chi-pm</code> ⛔ vào tập giữ riêng (<code>QĐ-ITL-155</code>) · ⛔ khuôn RI đã nằm trong skill A1 (đã thấy).",
    "<b>Cắt theo KHUÔN, ⛔ theo dòng:</b> ≥ 1/3 số khuôn là <code>giu_rieng</code>, chốt TRƯỚC khi tinh chỉnh skill, ghi băm; máy kiểm: băm tiêu đề <code>giu_rieng</code> ∩ băm trong (skill + ví dụ + fixture + lời gọi cũ) = ∅ — khác ⇒ ĐỎ.",
    "<b>Điểm:</b> vai cột đúng (%) · NG đúng (0/1) · SO đúng (0/1) · SD đúng (0/1 — <b>sai = lỗi cứng</b>) · dấu rò tiền = 0 · tỉ lệ cột người phải sửa; in riêng từng mô hình (Sonnet 5.5 · Opus 5.5).",
    "<b>Ngưỡng</b> <i>(đề xuất — chủ không nói thì dùng; khai làm <code>mong</code> ở harness)</i>: SD 100 % · NG/SO 100 % · vai cột ≥ 95 % (theo C1).",
    "<b>Mẫu số ≠ 0 (Đ3):</b> số khuôn giữ riêng in cạnh điểm; 0 khuôn ⇒ ĐỎ. Nối với AC23 (cách ly) · AC25 (vòng học ⛔ tự chấm).",
)

# ═══════════════════════════════════════ §4.5.5.5 ═══════════════════════════════════════
S5_5 = H("h4", "v323-5-5", "4.5.5.5", "SYSTEM: v3.2.3 — quyết định chủ 30/11, chưa đo được và câu còn mở " + DE) + """
<p>Chủ 30/11 (qua orchestrator): <i>“đồng ý các đề xuất”</i> — chốt các lựa chọn mở của v3.2.3 (C9 + Q1–Q3); cùng ngày chủ đồng ý khuyến nghị của BA cho Q4 (<i>“duyệt AP và bắt đầu triển khai, đồng ý khuyến nghị”</i>, qua orchestrator); mỗi lựa chọn giữ phương án bị bác kèm lý do (§A.15); ghi sổ <code>QĐ-ITL-155</code>.
Đơn vị AP trong bản BA đẩy vẫn <code>review</code>: lời duyệt cả AP của chủ đến qua orchestrator, <b>BA không tự đóng dấu</b> <code>approved</code> (BG-404 §Duyệt AP). Chủ cũng bỏ điều kiện <i>“chờ tiêu đề thật”</i>: <i>“tiêu đề thật để làm gì? file nào tải lên cũng là định dạng csv, cho agents đọc nội dung bên trong để đưa về được thành bộ RI”</i> —
AX0 · AX10 lấy đáp án từ SA chỉ-đọc (72 tab <code>R |</code>, §4.5.1.4); 4 tệp chủ là <b>lô thật đầu tiên</b>, ⛔ điều kiện tiên quyết. <b>Không còn câu mở của v3.2.3</b> (Q4 chốt A cùng ngày).</p>
<p><b>C9 · A1 đọc gì khi đề xuất ánh xạ?</b> — <span class="badge built">DECIDED · 2026-11-30</span> <b>A</b> (tên cột + hồ sơ do mã + vài dòng mẫu đã che tiền); B, C bác. Bảng được/mất ở §4.5.2.5 ②b.</p>
<p><b>Q1 · tệp <code>so-chi-pm</code> do chính FLS xuất — dùng làm gì?</b> — <span class="badge built">DECIDED · 2026-11-30</span></p>
""" + bang([14, 26, 34, 26], [
    ["★A · tệp THỬ khuôn “xuất từ FLS”", "thử đường ánh xạ ngay, ⛔ chờ", "⛔ dùng làm tệp FPS thật của kỳ, ⛔ vào tập chấm khuôn giữ riêng (A1 đọc ra số FLS đã xuất ⇒ vòng tròn, INV-I18)", DEC],
    ["B · tệp FPS thật của 09/2026", "chủ có tệp ngay", "FLS nhận lại chính số FLS đã xuất (vòng tròn); sai nhất quán nằm yên; tiêu đề thiếu <code>Timestamp</code> · <code>ID PMSlip</code> · <code>Status_Final</code> (<code>WO-403</code>) ⇒ ⛔ nối lệnh", BAC + " — chủ chốt A"],
    ["C · FPS GỐC lấy từ sheet <code>PM_Unpivot</code>", "đúng nguồn", "chờ tệp / quyền đọc", "<b>ĐƯỜNG FPS THẬT</b> — chạy song song với A (chủ: FPS thật từ <code>PM_Unpivot</code>)"],
], ["phương án", "được", "mất", "phán"]) + """
<p><b>Q2 · màn Duyệt ánh xạ đặt ở đâu?</b> — <span class="badge built">DECIDED · 2026-11-30</span></p>
""" + bang([14, 26, 34, 26], [
    ["★A · phân đoạn thứ ba của thẻ ở tab ④ (không thêm tab)", "giữ nguyên layout 7 tab chủ đã duyệt (<code>QĐ-ITL-153</code>)", "<b>Mất:</b> việc làm MỘT lần mỗi khuôn nằm cạnh việc hằng ngày; ít nổi bật hơn một tab", DEC],
    ["B · tab riêng <b>⑧ Duyệt ánh xạ</b>", "nổi bật; tách khỏi tải lô", "đổi layout chủ đã duyệt; thêm tab cho việc hiếm", BAC + " — chủ chốt A"],
], ["phương án", "được", "mất", "phán"]) + """
<p><b>Điều sẽ làm đổi ý:</b> nếu khuôn mới &gt; 1 cái/tuần ⇒ B.</p>
<p><b>Q3 · tệp lương H1350/H1360 — ánh xạ chỉ đổi tên/duỗi cột, hay còn phải sinh bút toán Nợ/Có?</b> — <span class="badge built">DECIDED · 2026-11-30</span></p>
""" + bang([14, 26, 34, 26], [
    ["★A · ánh xạ CHỈ đổi tên / duỗi cột (phép DUOI) nếu mỗi dòng đã là một bút toán; nếu là bảng rộng theo khoản thì <b>kế toán khai bảng hạch toán</b> (khoản → TK Nợ/Có)", "tiền ⛔ qua mô hình; mô hình ⛔ đề xuất TK",
     "<b>Mất:</b> nếu tệp là bảng rộng theo khoản (<code>H1350.Payroll</code> chưa đo), bảng hạch toán là việc của kế toán một lần", DEC],
    ["B · A1 đề xuất TK Nợ/Có cho từng khoản", "nhanh", "mô hình quyết hạch toán — chạm phía TK của số tiền; trái tinh thần AC26", BAC + " — chủ chốt A"],
    ["C · tệp lương ⛔ vào v3.2.3 (H1000 giữ đường H1 của ISP)", "gọn", "bỏ tệp chủ vừa gửi", BAC + " — chủ chốt A"],
], ["phương án", "được", "mất", "phán"]) + """
<p><b>Điều sẽ làm đổi ý:</b> <code>H1350.Payroll</code> (khi đo được) là bảng rộng theo khoản ⇒ chủ khai bảng hạch toán — vẫn thuộc A. Đo 30/11: nguồn H1000 là <b>47</b> tab MỘT khuôn, một cột tiền <code>Amount (VND)</code> (§4.5.1.4).</p>
<p><b>Q4 · cột nào BẮT BUỘC để một họ được coi là ĐỦ RI?</b> (§4.5.1.5 ②) — <span class="badge built">DECIDED · 2026-11-30</span> <b>A</b> — BẮT BUỘC = chỉ KHOÁ giao dịch (bank 6 · FPS 2 · H1000 KEY7 7); <b>PLT chờ chủ khai</b>; mọi cột khác = NÊN CÓ, ⛔ chặn.</p>
""" + bang([14, 26, 34, 26], [
    ["★A · chỉ KHOÁ giao dịch", "ít chặn; khớp T3 (bank 6 · FPS 2 · H1000 KEY7 7 · PLT khi chủ ký khai)", "<b>Mất:</b> thiếu cột NÊN CÓ ⇒ engine/agent ghép kém, chỉ VÀNG", DEC],
    ["B · mọi cột bộ đọc (29 · 15 · 9 · 8)", "không thiếu gì", "chặn oan — nhiều cột (hd · cdt1 · …) do engine/agent điền, ⛔ cần tệp", BAC + " — chủ chốt A"],
    ["C · kế toán khai theo từng họ", "đúng nghiệp vụ nhất", "chờ kế toán; ⛔ đường găng", DE],
], ["phương án", "được", "mất", "phán"]) + """
<p><b>Điều sẽ làm đổi ý:</b> nếu thiếu một cột NÊN CÓ làm bar của chuỗi (AC21) tụt rõ rệt ⇒ nâng cột ấy lên BẮT BUỘC (đổi một dòng dữ liệu, ⛔ đổi mã).</p>
<p><b>Mặc định nếu chủ không nói</b> <i>(không phải câu)</i>: Bổ sung tệp = CỘNG THÊM, thay tệp là hành động riêng (§4.5.1.5 ⑤); danh sách BẮT BUỘC theo Q4 · A (đã chốt).</p>
<p><b>Chưa đo được</b> (Đ3 — ⛔ coi là 0):</p>
""" + bang([34, 40, 26], [
    ["phủ của 7 dạng ngày + 4 dạng số trên các tab <code>R |</code> bóc ngày bằng công thức riêng", "SA đọc được 72 tab; ⛔ chưa chạy ở phiên này — công thức + ô mẫu, chỉ in SỐ ĐẾM", "bước <b>AX0</b> (SA, ⛔ chờ chủ)"],
    ["tách tab có <code>*(-1)</code> thành SD-2 · SD-3 · SD-4 (đo 07/09 trên 60 nguồn; nay 64 + 8 tab)", "đọc công thức bằng SA", "AX0 ⇒ quyết SD-2/SD-4 có giữ trong danh mục"],
    ["ngưỡng giống S · heuristic hàng tiêu đề", "đo trên 72 tab, ⛔ cần tiêu đề của chủ", "AX5"],
    ["token / USD của một lời gọi đề xuất", "chạy thật", "T1b"],
    ["cấu trúc <code>H1350.Payroll.csv</code>", "workbook <code>H1000 Ledger</code> ⛔ chứa nó (chỉ tab <code>Estimate Payroll</code> khớp); cần biết workbook HR chứa nó", "Q3 đã chốt A — đo khi có"],
    ["BẮT BUỘC của PLT (bản khai RI-cần)", "Q4 chốt A 30/11: bank 6 · FPS 2 · H1000 KEY7 đã chốt BẮT BUỘC; PLT chờ chủ ký khai (R-DU-06 ĐỎ tới lúc đó)", "AX11 (phần PLT)"],
    ["danh mục nguồn đã đo có phủ hết các cột RI bộ đọc đọc không (29 + 15 + 9 + 8)", "⛔ kiểm từng cột; cột ngoài danh mục ⇒ lời nhắc <i>chưa rõ</i>", "AX11 · AX13"],
    ["chi phí / độ trễ của gợi ý nguồn lấp lỗ", "chạy thật", "AX13"],
], ["chưa đo được", "cần gì", "bước / câu"]) + """
"""


# ═══════════════════════════════════════ sửa đơn vị v3.2.x (review) ═══════════════════════════════════════
UF = []
for r in P.UF:
    UF.append(r)
    if r[0].startswith("3.3 "):
        UF += [
            ["3.11 · Khuôn mới", "kế toán", "F04 › Tải CSV → thả tệp GỐC → hàng tệp hiện chip <i>KHUÔN MỚI — CHỜ DUYỆT ÁNH XẠ</i> (Fig 4.5.4.2-c)",
             "tệp gốc có hàng tiêu đề; chưa có bản ánh xạ đã duyệt cho vân tay này",
             ul("hàng tệp ghi <i>nhận bởi A1 · mô hình ⓘ</i> + <code>R-ANHXA-02</code>", ctl("Nạp lô") + " khoá có lý do", ctl("Mở Duyệt ánh xạ →") + " mở"),
             ul("tệp được nạp mà ⛔ ánh xạ đã duyệt", "họ gán theo tên tệp", "lời gọi mô hình mang giá trị ô"), "AC26 · AC30 · AC31"],
            ["3.12 · Duyệt ánh xạ", "kế toán (chủ, tài khoản chung)",
             ctl("Mở Duyệt ánh xạ →") + " → đọc từng dòng (cột gốc · hồ sơ · → cột RI · cách đọc · lý do) → tick RIÊNG từng quy tắc dấu → " + ctl("Xem 3 dòng mẫu") + " → xem đối chiếu thử → " + ctl("Duyệt ánh xạ") + " (Fig 4.5.4.2-d)",
             "đã có đề xuất DE_XUAT",
             ul("mỗi dòng có lý do + độ tin; quy tắc dấu hiện bằng chữ và phép tính", "đối chiếu thử hiện Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá", ctl("Duyệt ánh xạ") + " chỉ mở khi mọi dòng ✓ · mọi quy tắc dấu đã tick · đối chiếu thử XANH",
                "sau duyệt hiện <i>vN · người · giờ · băm</i>"),
             ul(ctl("Duyệt ánh xạ") + " mở khi còn dòng / quy tắc dấu chưa xác nhận", "quy tắc dấu ẩn trong cột <i>cách đọc</i>", "đối chiếu thử dùng chung hàm với bộ chuẩn hoá", "sửa tại chỗ (UPDATE) thay vì phiên bản mới"),
             "AC27 · AC28 · AC31"],
            ["3.13 · Khuôn đổi tiêu đề", "kế toán", "F04 › thả tệp có tiêu đề khác khuôn đã duyệt (thiếu · thừa · đổi chỗ cột) → hàng ĐỎ <code>R-ANHXA-03</code> → " + ctl("Tạo phiên bản mới") + " (Fig 4.5.4.2-c)",
             "đã có ánh xạ vN cho khuôn gần giống",
             ul("hàng ĐỎ nêu <code>R-ANHXA-03</code> + tên cột thiếu / thừa / đổi chỗ + phiên bản đã duyệt", ctl("Nạp lô") + " khoá", "vN ⛔ bị áp, ⛔ bị sửa"),
             ul("áp vN im lặng lên tệp đổi tiêu đề", "coi là khuôn mới mà ⛔ nhắc vN", "báo “có lỗi” ⛔ tên luật"), "AC29"],
            ["3.14 · Đối chiếu tổng", "kế toán", "F04 › bảng tệp → cột <i>đối chiếu gốc ↔ chuẩn hoá</i> (Fig 4.5.4.2-c)", "tệp đã có ánh xạ duyệt",
             ul("mỗi tệp đã áp ba ô: Σ Nợ · Σ Có · số dòng — gốc = chuẩn hoá, chênh 0", "lệch ⇒ chip ĐỎ <code>R-ANHXA-05/06/07</code> kèm số chênh"),
             ul("ô báo “khớp” khi chênh 0,01", "tính bằng float", "đối chiếu dùng chung hàm với bộ chuẩn hoá", "dòng có tiền rơi im lặng"), "AC27"],
            ["3.15 · Đọc báo cáo đủ / thiếu", "kế toán", "F04 › Tải CSV → thả các tệp đang có → đọc bảng <i>họ × cột RI</i> và các dòng cần làm (Fig 4.5.4.2-e)", "đã thả ≥ 1 tệp",
             ul("mỗi dòng THIẾU nêu họ · cột (hoặc kỳ) · cần tệp/tab gì · ví dụ", "bốn trạng thái dòng: thiếu · chờ duyệt ánh xạ · đủ · đủ-nhờ-mượn; dòng ĐỦ thu gọn",
                ctl("Chạy agent") + " khoá có lý do nêu họ · cột khi còn THIẾU / CHỜ DUYỆT / KHÔNG ĐO ĐƯỢC"),
             ul("dòng THIẾU chỉ ghi “thiếu dữ liệu”", "báo ĐỦ khi một họ có 0 dòng trong kỳ", "mô hình lỗi ⇒ báo cáo trống", ctl("Chạy agent") + " mở khi còn THIẾU"), "AC32 · AC33 · AC35"],
            ["3.16 · Bổ sung tệp", "kế toán", ctl("Bổ sung tệp") + " (đầu bảng hoặc ở dòng THIẾU) → chọn tệp → vào CÙNG lô (Fig 4.5.4.2-e)", "báo cáo rN còn THIẾU",
             ul("tệp vào CÙNG lô (⛔ lô mới); báo cáo r(N+1); r(N) còn xem được", "tệp cùng vân tay ⇒ <i>không đổi</i>", "đủ ⇒ " + ctl("Chạy agent") + " mở"),
             ul(ctl("Bổ sung tệp") + " tạo lô mới", "báo cáo cũ bị ghi đè", "tệp khác vân tay thay tệp cũ IM LẶNG"), "AC34"],
        ]
UF_BLOCK_OLD = P.S5_1.split("</h4>\n", 1)[1]
UF_BLOCK = (
    '<div class="tw"><table class="uf" style="table-layout:fixed">\n'
    '<colgroup><col style="width:9%"><col style="width:7%"><col style="width:20%"><col style="width:12%"><col style="width:22%"><col style="width:22%"><col style="width:8%"></colgroup>\n'
    "<tr><th>bước</th><th>ai</th><th>BẤM GÌ · ở đâu</th><th>điều kiện trước</th><th>KỲ VỌNG</th><th>FAIL trông như thế nào</th><th>probe</th></tr>\n"
    + "\n".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in UF) + "\n</table></div>\n")

AC = list(P.AC)
i16 = next(i for i, r in enumerate(AC) if r[0].startswith("<b>AC16</b>"))
AC[i16 + 1:i16 + 1] = [
    ["<b>AC26</b>", "L2", "<b>Không giá trị tiền ở ĐẦU VÀO (đã che) lẫn ĐẦU RA mô hình</b> (lời chủ 30/11: <i>tiền ⛔ qua mô hình</i>; C9 = A: dòng mẫu che tiền thành hình dạng): tệp thử cài giá trị tiền MỐC (sentinel) ở mọi cột tiền VÀ trong ô chữ (ba dạng <code>1.234.567</code> · <code>1,234,567.89</code> · <code>1234567</code>); lời gọi A1 (vào, gồm dòng mẫu) và đầu ra đề xuất ánh xạ (ra) "
     "⛔ chứa giá trị mốc nào; mô hình GIẢ cố chép một ô tiền ⇒ canh ĐỎ <code>R-ANHXA-04</code>; bỏ bước che ⇒ bài canh che ĐỎ. <i>mong</i>: dấu rò = 0 cả hai chiều (vào · ra) trên mọi tệp thử; canh được chứng minh ĐỎ.",
     "UF-3.11", "chưa đo · nền: WO-375 AC-4 0/1.859 dấu rò (cách đếm dấu)"],
    ["<b>AC28</b>", "L2", "<b>Mỗi quy tắc dấu một bài</b>: SD-1…SD-5 mỗi quy tắc ≥ 1 bài ghi tên quy tắc — tiền Decimal vào → ra đúng dấu và đúng vế, ô rỗng ⇒ rỗng (⛔ 0), Σ khớp đại số. "
     "<i>mong</i>: số bài theo quy tắc ≥ 1 cho cả 5; thêm một quy tắc vào danh mục mà thiếu bài ⇒ ĐỎ.", "UF-3.12", "chưa đo"],
]
i18 = next(i for i, r in enumerate(AC) if r[0].startswith("<b>AC18</b>"))
AC[i18 + 1:i18 + 1] = [
    ["<b>AC29</b>", "L3", "<b>Khuôn đã duyệt mà tệp đổi tiêu đề</b> (thiếu · thừa · đổi chỗ · đổi tên một cột) ⇒ ĐỎ <code>R-ANHXA-03</code> nêu tên cột và phiên bản đã duyệt; ⛔ áp im lặng; ánh xạ đã duyệt ⛔ bị sửa. "
     "<i>mong</i>: mỗi kiểu một tệp cài lỗi ⇒ 4 dòng ĐỎ đúng tên; 0 dòng vào sổ.", "UF-3.13", "chưa đo"],
    ["<b>AC31</b>", "L3", "<b>Màn</b>: trạng thái <i>khuôn mới — chờ duyệt ánh xạ</i> ở F04 và màn Duyệt ánh xạ có đủ ba trạng thái trống · lỗi · chờ; mỗi dòng ánh xạ có lý do + độ tin; quy tắc dấu hiện bằng chữ và phép tính; "
     + ctl("Duyệt ánh xạ") + " khoá tới khi mọi quy tắc dấu được tick và đối chiếu thử XANH. <i>mong</i>: 0 dòng thiếu lý do; Duyệt mở sớm = 0 ca.", "UF-3.11 · 3.12", "chưa đo · Fig 4.5.4.2-c / -d"],
]
i20 = next(i for i, r in enumerate(AC) if r[0].startswith("<b>AC20</b>"))
AC[i20 + 1:i20 + 1] = [
    ["<b>AC27</b>", "L4", "<b>Đối chiếu tuyệt đối</b>: Σ Nợ · Σ Có · số dòng của tệp gốc ↔ tệp chuẩn hoá khớp TUYỆT ĐỐI (Decimal, chênh 0, ⛔ dung sai) qua đường tính ĐỘC LẬP với bộ chuẩn hoá, theo đại số quy tắc dấu đã duyệt; "
     "dòng gốc = dòng ra + dòng rỗng; lệch ⇒ ĐỎ <code>R-ANHXA-05/06/07</code> và " + ctl("Nạp lô") + " khoá. <i>mong</i>: chênh = 0 ở mọi tệp thử; cài lệch 0,01 ở một ô ⇒ ĐỎ (chứng minh cổng).",
     "UF-3.12 · 3.14", "chưa đo"],
]
i28 = next(i for i, r in enumerate(AC) if r[0].startswith("<b>AC28</b>"))
AC[i28 + 1:i28 + 1] = [
    ["<b>AC34</b>", "L2", "<b>Bổ sung tệp chỉ-thêm</b> (lời chủ 30/11): tệp thêm vào CÙNG lô; mỗi lần một sự kiện (loại · vân tay tệp · vân tay khuôn · người · giờ) và một báo cáo r+1; r cũ còn xem; tệp cùng vân tay ⇒ không đổi; "
     "thay tệp là hành động riêng và tệp cũ còn. <i>mong</i>: 0 UPDATE/DELETE trên sự kiện · báo cáo (bẫy trigger); bổ sung ⇒ báo cáo r+1 ≠ r.", "UF-3.16", "chưa đo"],
    ["<b>AC35</b>", "L2", "<b>Đủ / thiếu do MÃ tính</b>: trạng thái mỗi dòng suy ra từ vân tay + phủ cột + phủ kỳ; mô hình A1 chỉ gợi ý TỆP/TAB lấp lỗ trong danh mục nguồn đã đo, kèm lý do; gợi ý ngoài danh mục bị loại "
     "(⇒ <i>chưa rõ — hỏi kế toán</i>); lời gọi ⛔ giá trị tiền; mô hình lỗi ⇒ báo cáo vẫn đủ phần mã. <i>mong</i>: 100 % trạng thái do mã; gợi ý ngoài danh mục lọt = 0; dấu rò tiền = 0; "
     "họ có 0 dòng trong kỳ ⇒ THIẾU, ⛔ ĐỦ (Đ3).", "UF-3.15", "chưa đo"],
]
i31 = next(i for i, r in enumerate(AC) if r[0].startswith("<b>AC31</b>"))
AC[i31 + 1:i31 + 1] = [
    ["<b>AC32</b>", "L3", "<b>Báo cáo đủ / thiếu đọc được</b> (lời chủ 30/11): mỗi dòng THIẾU nêu đủ bốn phần — họ · cột (hoặc kỳ) · cần tệp/tab gì · ví dụ; màn có đủ bốn trạng thái dòng "
     "(thiếu · chờ duyệt ánh xạ · đủ · đủ-nhờ-mượn) + " + ctl("Bổ sung tệp") + " + ba trạng thái trống · lỗi · chờ. <i>mong</i>: dòng THIẾU thiếu một trong bốn phần = 0; mỗi trạng thái có ≥ 1 ca thử.",
     "UF-3.15", "chưa đo · Fig 4.5.4.2-e"],
]
i27 = next(i for i, r in enumerate(AC) if r[0].startswith("<b>AC27</b>"))
AC[i27 + 1:i27 + 1] = [
    ["<b>AC33</b>", "L4", "<b>Lô chưa đủ ⛔ chạy chuỗi</b>: còn ≥ 1 dòng THIẾU (BẮT BUỘC) · CHỜ DUYỆT · KHÔNG ĐO ĐƯỢC ⇒ " + ctl("Chạy agent") + " khoá và nêu họ · cột; đủ hoặc đủ-nhờ-mượn (cờ MƯỢN) ⇒ mở; "
     "THIẾU NÊN CÓ ⇒ VÀNG, ⛔ chặn. <i>mong</i>: số lô thiếu mà chuỗi vẫn chạy = 0 (thử cả ba loại thiếu); lô đủ-nhờ-mượn ⇒ đầu ra mang cờ MƯỢN (AC24).", "UF-3.15", "chưa đo"],
]
i25 = next(i for i, r in enumerate(AC) if r[0].startswith("<b>AC25</b>"))
AC[i25 + 1:i25 + 1] = [
    ["<b>AC30</b>", "L5", "<b>Chống overfit</b>: đề xuất ánh xạ chấm trên khuôn GIỮ RIÊNG (A1 ⛔ từng thấy: ⛔ trong skill · ví dụ · fixture · lời gọi trước); máy kiểm băm tiêu đề giữ riêng ∩ (skill + ví dụ + fixture) = ∅; chấm riêng từng mô hình "
     "(Sonnet 5.5 · Opus 5.5): quy tắc dấu đúng 100 % (lỗi cứng) · dạng ngày/số đúng 100 % · vai cột ≥ 95 % <i>(đề xuất, theo C1)</i> · dấu rò tiền = 0; in số khuôn giữ riêng (≥ 1/3 tổng). "
     "<i>mong</i> khai trước; mẫu số ≠ 0 (Đ3); cài một khuôn giữ riêng vào ví dụ ⇒ ĐỎ giao ≠ ∅.", "UF-3.11", "chưa đo · đáp án = khối chuẩn hoá cùng tab của 72 tab <code>R |</code> (SA đọc được, đo 30/11); AX10 chạy với SA — không phải chờ tiêu đề của chủ"],
]
AC_BLOCK_OLD = P.S5_2.split("</h4>\n", 1)[1]
AC_BLOCK = """
<p>Nối tiếp AC1–AC11 của §5.3.2 (giữ nguyên). Mỗi câu khai <i>mong</i>; phép ⛔ đo được là ĐỎ (Đ5). AC26–AC35 thêm ở v3.2.3 (A1 nhận tệp gốc + báo cáo đủ/thiếu).</p>
""" + bang([7, 6, 49, 13, 25], AC, ["mã", "cấp", "câu", "bước", "trạng thái · số · ngày"])

GRID = {}
for k, d in P.GRID.items():
    GRID[k] = d
    if k == "3.3":
        GRID["3.11"] = {"L2": "AC26", "L3": "AC31", "L5": "AC30"}
        GRID["3.12"] = {"L2": "AC28", "L3": "AC31", "L4": "AC27"}
        GRID["3.13"] = {"L3": "AC29"}
        GRID["3.14"] = {"L4": "AC27"}
        GRID["3.15"] = {"L2": "AC35", "L3": "AC32", "L4": "AC33"}
        GRID["3.16"] = {"L2": "AC34"}


def s53_body(grid: dict, ac_max: int, moi: bool) -> str:
    g = ['<div class="tw"><table class="grid"><tr><th>bước</th><th>L1</th><th>L2</th><th>L3</th><th>L4</th><th>L5</th></tr>']
    for b, d in grid.items():
        g.append(f'<tr><td class="lbl">UF-{b}</td>' + "".join(f"<td>{d[l]}</td>" if l in d else '<td class="hole">▢</td>' for l in ("L1", "L2", "L3", "L4", "L5")) + "</tr>")
    g.append("</table></div>\n")
    holes = " · ".join(f"UF-{b} {l}" for b, d in grid.items() for l in ("L1", "L2", "L3", "L4", "L5") if l not in d)
    n_hole = sum(5 - len(d) for d in grid.values())
    if not moi:
        return P.S5_3.split("</h4>\n", 1)[1]
    return ("""
<p class="fig-cap"><strong>Figure 4.5.5.3</strong> — <strong>SYSTEM:</strong> mỗi bước UF-3 × năm cấp; ô là mã câu nghiệm thu, ▢ = lỗ.</p>
<ul class="fig-notes"><li>Mọi hàng có ≥ 1 câu; mọi câu AC12–AC""" + str(ac_max) + """ phủ ≥ 1 bước (máy kiểm lúc sinh); không cấp nào trống hẳn.</li>
<li>Lỗ đáng chú ý: UF-3.4 · 3.5 ⛔ có câu L3 — kế toán có hiểu vì sao nạp/chạy lỗi hay không mới chỉ dựa vào tên luật / tên bước.</li>"""
            + "<li>Kê ĐỦ mọi ▢ (máy sinh từ lưới): " + holes + f" — {n_hole} ô. Lý do theo cột: L1 chỉ đo ở cửa vào (3.1) và cửa F10 (3.6) — các bước mới 3.11–3.16 nằm SAU cửa F04 đã đo ở 3.1 nên ⛔ thêm câu L1; "
            "L4 chỉ ở chỗ ký + đầu ra + đối chiếu tổng + cổng đủ/thiếu (3.8 · 3.9 · 3.12 · 3.14 · 3.15) vì đó là nơi chuỗi tới mục tiêu hiện ra; "
            "L5 chỉ ở chỗ độ đúng / thời gian đo được (3.6 · 3.7 · 3.9 · 3.11); L3 thiếu ở " + " · ".join(b for b, d in grid.items() if "L3" not in d) + " là lỗ thật, chờ R1 đề xuất câu "
            "<i>(máy kê từ lưới; v3.2.2 kê thiếu 3.7 — đính chính ở đây)</i>.</li></ul>\n" + "\n".join(g))


S53_OLD = P.S5_3.split("</h4>\n", 1)[1]
S53_NEW = s53_body(GRID, 35, True)

NOTE_C_D = (
    P.hinh("4.5.4.2-c", "RI", "F04 › Tải lô, khuôn mới — bốn tệp gốc, bốn kết cục: áp tất định · chờ duyệt ánh xạ · tiêu đề đổi ĐỎ · Σ lệch ĐỎ.", [
        "Cột <i>ánh xạ</i> và <i>đối chiếu gốc ↔ chuẩn hoá</i> là phần mới; hàng KHUÔN MỚI mở " + ctl("Mở Duyệt ánh xạ →") + "; " + ctl("Nạp lô") + " khoá tới khi hết ĐỎ và hết CHỜ.",
        "Tên cột trong ví dụ = tiêu đề <code>P100 ▸ Bank Transactions</code> đo 07/09 (BA-05 DD-I06) làm minh hoạ; bố cục THẬT của 72 tab <code>R |</code> đo bằng SA 30/11 (§4.5.1.4). Tên tệp · băm · số tiền là GIẢ.",
    ], V3.f04_khuon())
    + P.hinh("4.5.4.2-d", "RI", "Duyệt ánh xạ — bảng cột gốc → cột RI, quy tắc dấu xác nhận riêng, đối chiếu thử, ký phiên bản (phân đoạn của tab ④, ⛔ thêm tab).", [
        "Mỗi dòng: hồ sơ cột (mã tính) · cột RI · cách đọc (NG · SO · SD · CHỌN · TRA · BỎ) · lý do một câu · độ tin; " + ctl("Duyệt ánh xạ") + " khoá tới khi mọi dòng ✓ · mọi quy tắc dấu đã tick · đối chiếu thử XANH.",
        "Đối chiếu thử là đường tính ĐỘC LẬP với bộ chuẩn hoá; " + ctl("Xem 3 dòng mẫu") + " cho NGƯỜI thấy gốc ↔ chuẩn hoá cạnh nhau (⛔ mô hình thấy). Sửa ⇒ phiên bản MỚI, ⛔ UPDATE.",
    ], V3.f04_anh_xa())
    + P.trang_thai([
        ["trống", "Tải lô: vùng thả + bảng tệp trống, " + ctl("Nạp lô") + " khoá <i>chưa có tệp</i>. Duyệt ánh xạ: <i>không có khuôn nào chờ duyệt</i> + danh sách phiên bản đã duyệt (hoặc <i>chưa có phiên bản nào</i>); không có nút " + ctl("Duyệt ánh xạ") + "."],
        ["lỗi", "Tải lô: ĐỎ <code>R-ANHXA-01</code> (không tìm ra hàng tiêu đề) · <code>-03</code> (tiêu đề đổi — nêu cột thiếu/thừa/đổi chỗ + phiên bản) · <code>-05/06/07</code> (Σ Nợ · Σ Có · số dòng lệch — nêu chênh) · "
                "<code>-08</code> (ô ngày/số ngoài dạng đã duyệt — nêu cột + số ô) · <code>-09</code> (quy tắc dấu ngoài danh mục). Duyệt ánh xạ: A1 trả sai lược đồ hoặc chứa giá trị tiền ⇒ băng đỏ <code>R-ANHXA-04</code>, "
                "đề xuất bị bỏ (⛔ hiện nội dung bị chặn), " + ctl("Đề xuất lại (A1)") + " mở."],
        ["chờ người", "Tải lô: hàng <i>KHUÔN MỚI — CHỜ DUYỆT ÁNH XẠ</i> (<code>R-ANHXA-02</code>) + " + ctl("Mở Duyệt ánh xạ →") + "; " + ctl("Nạp lô") + " khoá. Duyệt ánh xạ: đang đề xuất (vòng xoay) hoặc còn quy tắc dấu chưa tick — "
                      + ctl("Duyệt ánh xạ") + " khoá và đếm cái còn thiếu."],
    ])
    + P.hinh("4.5.4.2-e", "RI", "F04 › Tải lô — báo cáo ĐỦ / THIẾU so với RI và " + ctl("Bổ sung tệp") + ": bốn họ, bốn trạng thái dòng, lời nhắc nêu họ · cột · tệp/tab · ví dụ.", [
        "Bảng trên = mỗi họ: kỳ phủ · BẮT BUỘC có / cần · NÊN CÓ có / cần · trạng thái · nguồn phủ; bảng dưới = chỉ các dòng cần làm (dòng ĐỦ thu gọn). Bốn trạng thái dòng: <b>thiếu</b> · <b>chờ duyệt ánh xạ</b> · <b>đủ</b> · <b>đủ-nhờ-mượn</b>.",
        ctl("Chạy agent") + " khoá tới khi hết THIẾU và hết CHỜ DUYỆT; lịch sử r1 → r3 hiện ở dòng trên bảng. Mô hình A1 chỉ gợi ý NGUỒN; đủ / thiếu do mã. Số trong hình là GIẢ.",
    ], V3.f04_du_thieu())
    + P.trang_thai([
        ["trống", "lô vừa mở, chưa có tệp: báo cáo hiện bốn họ đều THIẾU kỳ (<code>R-DU-02</code>) kèm lời nhắc <i>chưa có tệp nào cho họ …</i>; " + ctl("Bổ sung tệp") + " mở; " + ctl("Chạy agent") + " khoá."],
        ["lỗi", "bản khai RI-cần ⛔ đọc được ⇒ ĐỎ <code>R-DU-06</code> (⛔ coi là đủ); PLT chưa có bản khai ⇒ KHÔNG ĐO ĐƯỢC; mô hình gợi ý lỗi ⇒ dòng ghi <i>gợi ý nguồn: không có</i> nhưng lời nhắc bằng mã vẫn hiện."],
        ["chờ người", "còn dòng THIẾU / CHỜ DUYỆT: " + ctl("Chạy agent") + " khoá nêu họ · cột; gợi ý nguồn đang hỏi A1 (vòng xoay) — báo cáo bằng mã hiện ngay; " + ctl("Mở Duyệt ánh xạ →") + " ở dòng CHỜ DUYỆT."],
    ]))


def trang() -> str:
    s = TRUOC.read_text(encoding="utf-8")
    # ── đầu trang · quét phiên bản ──
    s = thay(s, "<!-- AP_FLS-Voi_v3.2.2_Quyet-chu-Vong-hoc_2026-11-30.html · sinh bởi docs/ITL/_tools/sinh_ap_voi_v322.py · v3.2.1 đóng băng -->",
             f"<!-- {RA.name} · sinh bởi docs/ITL/_tools/sinh_ap_voi_v323.py · v3.2.2 đóng băng -->")
    s = thay(s, '<meta name="ap:version" content="3.2.2">', '<meta name="ap:version" content="3.2.3">')
    s = thay(s, "<title>AP Voi FLS v3.2.2</title>", "<title>AP Voi FLS v3.2.3</title>")
    s = thay(s, "<h1>AP · Voi FLS v3.2.2 — ", "<h1>AP · Voi FLS v3.2.3 — ")
    s = thay(s, f"<tr><th>Version</th><td>3.2.2 · {NGAY}</td></tr>", f"<tr><th>Version</th><td>3.2.3 · {NGAY}</td></tr>")
    s = thay(s, "trước khi merge vào main (ISP 3.2.2 · quyết định O6).", "trước khi merge vào main (ISP 3.2.3 · quyết định O6).")
    cu = re.search(r"<tr><th>Changes in v3\.2\.2</th><td>(.*?)</td></tr>", s, re.S)
    if not cu:
        raise SystemExit("⛔ không thấy dòng Changes in v3.2.2")
    moi = ("<tr><th>Changes in v3.2.3</th><td>Minor · <b>A1 nhận TỆP GỐC</b> (chủ chọn phương án A 30/11; <code>QĐ-ITL-154</code> thay MỘT PHẦN <code>QĐ-ITL-109</code>; <code>CR#15</code>). "
           "Mô hình đề xuất MỘT lần mỗi khuôn mới → người duyệt → lưu có phiên bản + vân tay khuôn → MÃ tất định áp mỗi lô → A4 đối chiếu Σ Nợ · Σ Có · số dòng; <b>tiền ⛔ qua mô hình</b>. "
           "<b>Mới:</b> §4.5.1.4 (vai A1 trước/sau · phần nào của 109 còn · số đo Đ1 · ba phương án, B và C bị bác) · §4.5.1.5 (<b>A1 báo cáo ĐỦ / THIẾU so với RI + vòng bổ sung tệp</b> — lời chủ 30/11 bổ sung: trạng thái dòng · RI-cần · danh mục nguồn đã đo · mã/mô hình · vòng lặp lô) · §4.5.2.5 (vòng đời 8 trạng thái · hợp đồng mô hình · danh mục phép · quy tắc dấu SD-1…SD-5 · "
           "ngày/số · 3 bảng · vân tay khuôn · đối chiếu A4 · chấm khuôn giữ riêng) · §4.5.5.5 (quyết định chủ 30/11 gồm Q4 · chưa đo được). "
           "<b>Sửa tại chỗ</b> (đều là đơn vị <code>review</code> của v3.2.x, nêu ở hash diff): §4.5.1 · §4.5.2 · §4.5.2.2 (con trỏ v3.2.3, câu cũ gạch) · §4.5.2.3 (T1: 0 họ khớp đổi nghĩa · T8 = trường hợp riêng của báo cáo đủ/thiếu) · §4.5.4 · §4.5.4.1 (bản đồ 7 hộp màn) · "
           "§4.5.4.2 (<b>Figure 4.5.4.2-c</b> F04 khuôn mới chờ duyệt · <b>-d</b> màn Duyệt ánh xạ · <b>-e</b> báo cáo đủ/thiếu + Bổ sung tệp) · UF-3.11–3.16 · <b>AC26–AC35</b> · lưới 16 bước × 5 cấp. "
           "<b>Chủ chốt 30/11 (<code>QĐ-ITL-155</code>, <i>“đồng ý các đề xuất”</i>):</b> A1 đọc TÊN CỘT + hồ sơ + vài dòng mẫu đã che tiền (C9 = A) · <code>so-chi-pm</code> = tệp THỬ · màn Duyệt ánh xạ = phân đoạn tab ④ · tệp lương: đổi tên/duỗi, bảng hạch toán do kế toán khai; bỏ chặn chờ tiêu đề thật (SA đọc 72 tab <code>R |</code> — đo ở §4.5.1.4; đính chính: <code>R |</code> ở workbook P100, ⛔ ở workbook RI). "
           "Giữ nguyên mọi thứ chủ đã duyệt ở v3.2.2: layout 7 màn · luật mượn · một tài khoản chung · CCR tháng · hai mô hình. "
           "63 đơn vị <code>approved</code> giữ nguyên, băm khớp; mọi đơn vị v3.2.x vẫn <code>review</code>. ISP cùng số: <code>IncrementalStepPlan-FLS-Voi_v3.2.3.md</code>.</td></tr>")
    s = thay(s, cu.group(0), moi)
    lich = re.search(r'(<details><summary><b>)(\d+) sửa đổi trước đó(</b> — )v2 → v3\.2\.1(</summary><table style="margin-top:8px">)', s)
    if not lich:
        raise SystemExit("⛔ không thấy khối lịch sử sửa đổi")
    n = int(lich.group(2)) + 1
    s = thay(s, lich.group(0), f"{lich.group(1)}{n} sửa đổi trước đó{lich.group(3)}v2 → v3.2.2{lich.group(4)}"
             f'<tr><th style="white-space:nowrap;vertical-align:top">v3.2.2</th><td>{NGAY} · {cu.group(1)}</td></tr>')
    # ── §4.5 (h2) — tiêu đề ──
    a = ("§4.5 RI: Proposed — not built · họ HR · PLT và luồng kế toán v3.2 ")
    s = thay(s, a, "§4.5 RI: Proposed — not built · họ HR · PLT, luồng kế toán v3.2 và A1 chuẩn hoá tệp gốc v3.2.3 ", 2) if s.count(a) == 2 else thay(s, a, "§4.5 RI: Proposed — not built · họ HR · PLT, luồng kế toán v3.2 và A1 chuẩn hoá tệp gốc v3.2.3 ")
    # ── §4.5.1: con trỏ ở v32-1 ──
    s = thay(s, "<li>Nó <b>nới</b> <code>QĐ-ITL-109</code> (F04 ⛔ ô nhập) đúng một chỗ: chỉ nhận tệp <b>đã chuẩn hoá</b> dạng RI, ⛔ sao kê thô (§4.5.2.2).</li>",
             "<li>Nó <b>nới</b> <code>QĐ-ITL-109</code> (F04 ⛔ ô nhập) đúng một chỗ: <del>chỉ nhận tệp <b>đã chuẩn hoá</b> dạng RI, ⛔ sao kê thô (§4.5.2.2)</del> — "
             "<b>v3.2.3 sửa câu này</b> (<code>QĐ-ITL-154</code>): nhận cả tệp gốc qua bản ánh xạ đã duyệt, mã áp, ⛔ tiền qua mô hình (§4.5.1.4 · §4.5.2.5); tệp đã ở dạng RI vẫn đi thẳng.</li>")
    s = thay(s, "thêm <code>lo_id</code> và vân tay nội dung.</p>",
             "thêm <code>lo_id</code> và vân tay nội dung. <b>Từ v3.2.3</b> tệp GỐC đi qua bản ánh xạ (§4.5.2.5) trước T1–T8; tệp đã ở dạng RI đi thẳng.</p>")
    s = thay(s, "nới 109 ở đúng chỗ này, ⛔ mở lại rủi ro dấu.</p>",
             "nới 109 ở đúng chỗ này, ⛔ mở lại rủi ro dấu. <b>v3.2.3 (<code>QĐ-ITL-154</code>) sửa câu này:</b> tệp gốc được nhận qua bản ánh xạ đã duyệt (§4.5.1.4 · §4.5.2.5); "
             "tệp đã ở dạng RI vẫn đi thẳng bằng vân tay; nỗi lo <i>sai dấu tiền</i> đổi thành bốn chốt AC26–AC30.</p>")
    s = thay(s, "0 hoặc ≥ 2 họ khớp ⇒ ĐỎ (Đ5)",
             "<del>0 hoặc</del> ≥ 2 họ khớp ⇒ ĐỎ (Đ5) · <b>v3.2.3:</b> 0 họ khớp ⇒ ⛔ ĐỎ ngay — tệp đi đường khuôn gốc (§4.5.2.5): CHỜ duyệt ánh xạ (<code>R-ANHXA-02</code>) hoặc ĐỎ <code>R-ANHXA-03</code>; "
             "⛔ tìm ra hàng tiêu đề ⇒ ĐỎ <code>R-ANHXA-01</code>")
    s = thay(s, "<li>Dòng 🔒 riêng tư: cột <code>Email Address</code> bỏ trước khi đọc giá trị (T2). Một tệp ĐỎ ⇒ " + ctl("Nạp lô") + " khoá, có tên luật.</li>",
             "<li>Dòng 🔒 riêng tư: cột <code>Email Address</code> bỏ trước khi đọc giá trị (T2). Một tệp ĐỎ ⇒ " + ctl("Nạp lô") + " khoá, có tên luật.</li>"
             "<li><b>v3.2.3:</b> hàng cuối <i>bang_ke_cu.csv</i> (ĐỎ T1 · 0 họ khớp) là hình của v3.2.2; từ v3.2.3 tệp không khớp họ RI nào đi đường khuôn gốc — KHUÔN MỚI hoặc ĐỎ <code>R-ANHXA-03</code> (Figure 4.5.4.2-c); "
             "ĐỎ T1 còn khi ≥ 2 họ khớp hoặc ⛔ tìm ra hàng tiêu đề.</li>")
    s = thay(s, "tới khi chủ xem v3.2.2.", "tới khi chủ xem v3.2.3.")
    s = thay(s, "đủ họ cho chuỗi agent: bank + FPS", "đủ họ cho chuỗi agent: bank + FPS <b>(v3.2.3: T8 là trường hợp riêng của báo cáo đủ / thiếu so với RI — §4.5.1.5)</b>")
    # ── §4.5.4 ──
    s = thay(s, "<li>Mỗi màn kèm bảng ba trạng thái bắt buộc",
             "<li><b>v3.2.3 thêm ba hình ở §4.5.4.2</b> (<b>-c</b> F04 khuôn mới — chờ duyệt ánh xạ · <b>-d</b> màn Duyệt ánh xạ · <b>-e</b> báo cáo đủ / thiếu so với RI + Bổ sung tệp) và hộp thứ bảy ở bản đồ §4.5.4.1; "
             "<b>7 tab giữ nguyên</b> (màn mới là phân đoạn của tab ④ — Q2 ở §4.5.5.5).</li>\n<li>Mỗi màn kèm bảng ba trạng thái bắt buộc")
    old41 = P.S4_1.split("</h4>\n", 1)[1]
    new41 = (old41.replace("sáu màn của luồng trên hai tab", "bảy màn của luồng trên hai tab (thêm Duyệt ánh xạ)")
             .replace(P.VM.ban_do(), V3.ban_do())
             .replace(ctl("Nạp lô") + " · " + ctl("Chạy agent"), ctl("Mở Duyệt ánh xạ →") + " · " + ctl("Nạp lô") + " · " + ctl("Chạy agent")))
    if new41 == old41 or V3.ban_do() not in new41:
        raise SystemExit("⛔ không thay được bản đồ màn")
    s = thay(s, old41, new41)
    s = thay(s, "§4.5.4.2 RI: F04 › Tải CSV — tải lô và nạp</h4>", "§4.5.4.2 RI: F04 › Tải CSV — tải lô, khuôn mới, duyệt ánh xạ và nạp</h4>")
    s = thay(s, '<h4 id="v321-4-3"', NOTE_C_D + '\n<h4 id="v321-4-3"')
    # ── §4.5.5 ──
    s = thay(s, UF_BLOCK_OLD, UF_BLOCK)
    s = thay(s, "§4.5.5.2 SYSTEM: Acceptance v3.2 — AC12–AC25</h4>", "§4.5.5.2 SYSTEM: Acceptance v3.2 — AC12–AC35</h4>")
    s = thay(s, AC_BLOCK_OLD, AC_BLOCK)
    s = thay(s, S53_OLD, S53_NEW)
    s = thay(s, "ISP v3.2.2 §1.2", "ISP v3.2.3 §1.2")
    # ── chèn 4 đơn vị mới ở RANH GIỚI ──
    s = thay(s, '<h3 id="v32-2" ', S1_4 + S1_5 + '<h3 id="v32-2" ')
    s = thay(s, '<h3 id="v32-3" ', S2_5 + '<h3 id="v32-3" ')
    neo = '\n<h2 class="part-divider">Part 5 — SYSTEM · Userflows, nghiệm thu và câu chờ owner</h2>'
    s = thay(s, neo, "\n" + S5_5 + neo)
    # ── băm: đơn vị mới ⇒ băm sống; đơn vị review đã sửa ⇒ re-hash (⛔ đổi trạng thái / ngày) ──
    for u in APC.units(s):
        if u["id"] in MONG_THEM:
            s = thay(s, f'id="{u["id"]}" data-st="review" data-st-on="{NGAY}" data-st-hash="TBD"',
                     f'id="{u["id"]}" data-st="review" data-st-on="{NGAY}" data-st-hash="{u["live"]}"')
    if "TBD" in re.findall(r'data-st-hash="([^"]*)"', s):
        raise SystemExit("⛔ còn băm TBD")
    s, _ = APC.rebuild_index(s, APC.units(s))
    for _ in range(3):                       # đếm trước, dòng sau (§A.14 điều 5) — lặp tới khi hết lệch
        lech = [u for u in APC.units(s) if u["hash"] != u["live"] and u["id"] in MONG_DOI and (u["st"] == "review" or u["id"] in MAY_SINH)]
        if not lech:
            break
        for u in lech:
            s = s.replace(f'data-st-hash="{u["hash"]}"', f'data-st-hash="{u["live"]}"', 1)
        s, _ = APC.rebuild_index(s, APC.units(s))
    return s


def chung_minh(s: str) -> int:
    base = {u["id"]: u for u in APC.units(TRUOC.read_text(encoding="utf-8")) if u["id"]}
    cur = {u["id"]: u for u in APC.units(s) if u["id"]}
    them = set(cur) - set(base)
    mat = set(base) - set(cur)
    doi = {i for i in set(cur) & set(base) if cur[i]["live"] != base[i]["live"]}
    lech = sorted(i for i, u in cur.items() if u["hash"] != u["live"] and u["st"] != "review")
    ha = {i for i in base if base[i]["st"] == "approved" and cur[i]["st"] != "approved"}
    moi_khong_review = sorted(i for i in them if cur[i]["st"] != "review")
    n_app = sum(1 for u in cur.values() if u["st"] == "approved")
    app_doi = sorted(i for i in doi if base[i]["st"] == "approved")
    print(f"  đơn vị {len(base)} → {len(cur)} · thêm {sorted(them)} · mất {sorted(mat)} · đổi thân {sorted(doi)}")
    print(f"  approved {n_app} (mong {SO_APPROVED}) · approved bị đổi thân {app_doi} · băm lệch (⛔ review) {lech} · approved bị hạ {sorted(ha)} · mới ⛔ review {moi_khong_review}")
    ok = (them == MONG_THEM and not mat and doi == MONG_DOI and not lech and ha == MONG_HA and not moi_khong_review
          and n_app == SO_APPROVED and set(app_doi) == MAY_SINH)
    phu = {x for d in GRID.values() for c in d.values() for x in c.split(" · ")}
    can = {f"AC{i}" for i in range(12, 36)}
    if phu != can or any(not d for d in GRID.values()):
        print(f"  ⛔ lưới lệch: thiếu {sorted(can - phu)} · thừa {sorted(phu - can)}")
        ok = False
    ac_ids = set(re.findall(r"<b>(AC\d+)</b>", "".join(r[0] for r in AC if len(r) > 1)))
    if ac_ids != {f"AC{i}" for i in range(12, 36)}:
        print(f"  ⛔ bảng AC lệch: {sorted(ac_ids ^ {f'AC{i}' for i in range(12, 36)})}")
        ok = False
    # UF: cột probe khớp lưới
    uf_ac = {r[0].split(" · ")[0]: set(re.findall(r"AC\d+", r[-1])) for r in UF}
    for b, d in GRID.items():
        ac_grid = {x for c in d.values() for x in c.split(" · ")}
        if uf_ac.get(f"3.{b.split('.')[1]}") != ac_grid:
            print(f"  ⛔ probe UF-{b} {sorted(uf_ac.get('3.' + b.split('.')[1], []))} ≠ lưới {sorted(ac_grid)}")
            ok = False
    if not ok:
        print("  ⛔ ĐỎ — khác bản khai mong")
        return 1
    print(f"  ✅ thêm đúng {len(MONG_THEM)} · đổi thân đúng {len(MONG_DOI)} đơn vị ({len(MONG_DOI) - len(MAY_SINH)} review sửa tay + {len(MAY_SINH)} approved do MÁY sinh lại) · {SO_APPROVED} approved nguyên băm · lưới {len(GRID)} bước × 24 câu (AC12–AC35) kín")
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
