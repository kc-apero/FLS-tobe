#!/usr/bin/env python3
"""Sinh ISP Voi FLS v3.2.3 — cùng số với AP v3.2.3 (A1 nhận TỆP GỐC qua bản ánh xạ — `QĐ-ITL-154`, `WO-403`); ISP v3.2.2 ĐÓNG BĂNG.

Gốc: danh sách bước của `sinh_isp_voi_v322.py` (34 bước, đã chứng minh) → SỬA 5 bước (R0 đã gộp · T1 · T1b · P1 · I1) + THÊM 16 bước `AX0…AX15` (AX11–AX15 = báo cáo ĐỦ/THIẾU so với RI + Bổ sung tệp — lời chủ bổ sung 30/11)
(mỗi bước ≤ 4 h, khuôn build-isp: 8 trường + 2 substep). Bộ sinh dùng lại `kiem()` của v3.2.2: ĐỎ *(Đ5 — ⛔ ghi tệp)* khi bước thiếu trường · phụ thuộc
trỏ vào bước không có · DAG có chu trình · ước lượng trần > 4h · một tệp sở hữu bởi hai bước cùng wave · đường găng khai ≠ đường dài nhất máy tính;
thêm ở bản này: AP ghim sai sha256 · bước mới thiếu AC · AC26–AC35 không bước nào phủ.
"""
from __future__ import annotations

import copy
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sinh_isp_voi_v322 as I  # noqa: E402  (danh sách bước + kiem(); import ⛔ ghi tệp)

GOC = I.GOC
AP = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.3_A1-Chuan-hoa-Tep-goc_2026-11-30.html"
RA = GOC / "docs/ITL/02_BA/Artifacts/IncrementalStepPlan-FLS-Voi_v3.2.3.md"
NGAY = "2026-11-30"

B = copy.deepcopy(I.B)
by = {b["id"]: b for b in B}

# ── sửa 5 bước cũ ──
by["R0"]["ten"] = by["R0"]["ten"] + " — ĐÃ GỘP `7ae0917`"
by["T1"].update(
    goal="`soat_tep(bytes) → BaoCaoSoat` trả họ RI nhận ra + danh sách (luật, họ, số dòng/cột) đúng cho 4 tệp hợp lệ (0 ĐỎ); tệp có hàng tiêu đề nhưng ⛔ khớp họ RI nào ⇒ KHÔNG ĐỎ T1 mà trả `khuon_goc` (đường ánh xạ — AX5); ĐỎ chỉ khi ≥ 2 họ khớp hoặc ⛔ tìm ra hàng tiêu đề.",
    gom=by["T1"]["gom"] + " · **v3.2.3:** `0 họ khớp` đổi nghĩa — tệp đi đường khuôn gốc (§4.5.2.5), ⛔ ĐỎ ngay; ĐỎ T1 còn khi ≥ 2 họ (R-NHAN-HO-02) hoặc ⛔ có hàng tiêu đề (R-ANHXA-01)",
    be=["T1-1 · 4 tệp hợp lệ ⇒ 0 ĐỎ, họ đúng", "T1-2 · tệp lỗi: ≥ 2 họ khớp ⇒ ĐỎ R-NHAN-HO-02 · ⛔ hàng tiêu đề ⇒ ĐỎ R-ANHXA-01 · cột cấm T2 · … (các luật T3–T8 giữ nguyên)",
        "T1-3 · cột `Email Address` + `Email cấp quản lý/ liên quan PI`: giá trị ⛔ xuất hiện ở bất kỳ trường nào của BaoCaoSoat (bài canh chuỗi)",
        "T1-4 · hàng tiêu đề ở hàng 3 (L1) và hàng 7 (PLT) đều tìm ra; ⛔ tìm thấy ⇒ ĐỎ (Đ5)",
        "T1-5 · tệp có tiêu đề lạ (0 họ khớp) ⇒ `khuon_goc=True`, ⛔ ĐỎ T1 (đổi nghĩa ở v3.2.3)"],
    exit="T1-1…5 xanh; cổng được chứng minh ĐỎ: xoá luật T2 ⇒ T1-3 đỏ, trả nguyên")
by["T1b"].update(
    ten="A1 nhận khuôn lạ và ĐỀ XUẤT bản ánh xạ — hồ sơ cột bằng mã, ⛔ giá trị tiền, canh 0 tiền (AC26); giữ việc nhận họ khi mơ hồ",
    dep=["T3", "AX5"], h=(3, 4), ap="§4.5.2.5 ② · §4.5.2.2 · C2", ac="AC26 · AC30 · AC31",
    goal="Khuôn lạ (AX5 trả KHUON_MOI) ⇒ A1 trả `DE_XUAT` {ánh xạ theo lược đồ đóng, lý do một câu, độ tin}; hồ sơ cột do MÃ tính (hình dạng · % rỗng · kiểu đoán); lời gọi mang TÊN CỘT + hồ sơ + k = 3 dòng mẫu ĐÃ CHE tiền (ô tiền/số → hình dạng; số dạng tiền trong ô chữ → hình dạng; số TK/tên TK → hình dạng; chủ chốt C9 = A); canh (lược đồ · tập tiền ∩ (lời gọi ∪ đầu ra) = ∅ · chuỗi số) ĐỎ R-ANHXA-04; ghi `fls_anh_xa` trạng thái DE_XUAT. Họ mơ hồ (PLT lần đầu) ⇒ A1 nhận họ có lý do như v3.2.2.",
    gom="skill `A1_RI/06_de_xuat_anh_xa.md` (+ `05_nhan_ho.md` giữ chức năng nhận họ) · `de_xuat_anh_xa.py` (hồ sơ cột · dựng lời gọi · canh · ghi DE_XUAT) · gọi mô hình có trần",
    ngoai="duyệt (AX6) · áp (AX1) · đối chiếu (AX3) · chấm khuôn giữ riêng (AX10)", moi="mô hình đề xuất ánh xạ (chỉ khi khuôn mới)",
    comp="BE: `fls/agent/skill/A1_RI/05_nhan_ho.md` · `06_de_xuat_anh_xa.md` · `fls/nap_csv/nhan_ho_a1.py` · `de_xuat_anh_xa.py`. DB: dùng AX4. FE: N/A.",
    pre="T3 · AX5 done · mô hình GIẢ cho test · quyết D10 (trần USD lời gọi đề xuất)",
    be=["T1b-1 · khuôn đã duyệt (DA_DUYET) ⇒ 0 lời gọi mô hình (đếm)",
        "T1b-2 · khuôn lạ + mô hình GIẢ ⇒ DE_XUAT có lý do + độ tin + nguồn `a1:<mô hình>`",
        "T1b-3 · mô hình GIẢ chép một ô tiền (giá trị MỐC) vào đầu ra ⇒ ĐỎ R-ANHXA-04, đề xuất bị bỏ (AC26 — chiều ra)",
        "T1b-4 · quét lời gọi (kể cả dòng mẫu): tập giá trị tiền MỐC của tệp thử ∩ lời gọi = ∅ (AC26 — chiều vào)", "T1b-7 · phép che: mốc ở ô tiền VÀ ở ô chữ (ba dạng `1.234.567` · `1,234,567.89` · `1234567`) ⇒ 0 trong lời gọi; số TK/tên TK → hình dạng; bỏ bước che ⇒ T1b-4 đỏ (chứng minh cổng)",
        "T1b-5 · đầu ra ngoài lược đồ (phép / SD / dạng ngày ngoài danh mục) ⇒ ĐỎ",
        "T1b-6 · họ mơ hồ + mô hình GIẢ ⇒ họ + lý do; họ lạ / thiếu lý do ⇒ ĐỎ T1, ⛔ đoán"],
    art="skill + 2 module + bài (chứng minh cổng ĐỎ: bỏ canh (b) ⇒ T1b-3 · T1b-4 đỏ, trả nguyên)", exit="T1b-1…7 xanh; canh và phép che được chứng minh ĐỎ",
    files=["fls/agent/skill/A1_RI/05_nhan_ho.md", "fls/agent/skill/A1_RI/06_de_xuat_anh_xa.md", "fls/nap_csv/nhan_ho_a1.py", "fls/nap_csv/de_xuat_anh_xa.py",
           "tests/nap_csv/test_nhan_ho_a1.py", "tests/nap_csv/test_de_xuat_anh_xa.py"])
by["P1"].update(
    dep=["T1b", "T5", "AX6"],
    goal="Tệp PLT chủ tải (⛔ MID 3) được A1 đề xuất ánh xạ lần đầu (T1b), chủ duyệt (AX6), MÃ áp (AX1–AX3) ⇒ nạp vào sổ theo loại · vendor · ngày + Combine Code; Σ tiền theo loại × tháng = Σ tệp; chủ chịu trách nhiệm tệp là số thô (ghi ở lô).")
by["I1"].update(
    dep=by["I1"]["dep"] + ["AX9", "AX15"], ap="§4.5.5 · AC12–AC35", ac="AC12–AC20 · AC23 · AC24 · AC26–AC29 · AC31–AC35",
    goal="Một bài Playwright + PG đi trọn UF-3.1→3.16 với fixture tổng hợp và Job/mô hình GIẢ, kèm các nhánh lỗi: tệp có cột cấm · job LỖI rồi chạy lại · sửa sau ký · tệp gốc khuôn mới (CHỜ → duyệt → áp → Σ XANH) · khuôn đổi tiêu đề ⇒ ĐỎ · lô thiếu cột khoá ⇒ chuỗi ⛔ chạy, Bổ sung tệp ⇒ báo cáo đủ ⇒ chạy.",
    be=by["I1"]["be"] + ["I1-8 · tệp gốc: khuôn mới ⇒ CHỜ → duyệt → áp → Σ XANH → nạp → đầu ra (UF-3.11–3.14)", "I1-9 · khuôn đã duyệt đổi tiêu đề ⇒ ĐỎ R-ANHXA-03, 0 dòng vào sổ (AC29)",
                                  "I1-10 · cài lệch 0,01 sau chuẩn hoá ⇒ ĐỎ R-ANHXA-05/06, Nạp lô khoá (AC27)",
                                  "I1-11 · lô thiếu cột khoá FPS ⇒ Chạy agent khoá nêu họ · cột; Bổ sung tệp ⇒ báo cáo r+1 đủ ⇒ chạy; lịch sử r1…rN còn (UF-3.15–3.16 · AC32–AC35)"],
    exit="I1-1…5 · 8…10 xanh · cổng CLAUDE.md đủ")

# ── 11 bước mới ──
NEW = [
    dict(id="AX0", ten="Đo bố cục `R |` bằng SA chỉ-đọc (72 tab) → khuôn thử `dev`/`giu_rieng` + đáp án; ⛔ chờ tiêu đề của chủ", lan="DATA", dep=["R0"], h=(3, 4), ap="§4.5.1.4 (số đo SA) · §4.5.2.5 ⑦ · ⑨ · §4.5.5.5", ac="AC30",
         goal="`tools/do_khuon_goc.py --sa` đọc CHỈ-ĐỌC 72 tab `R |` (64 ở `P100 | Bank Transactions`, 8 ở `P100 | Cash Ledger`): hàng tiêu đề (hàng 2) · dòng 1 khai ánh xạ · tên cột (ô lỗi/số/ngày → lớp ô) · số hàng lưới; ghi `tests/fixture/khuon_goc/K-nn.json` {ten_cot[], hang_td, khai_dong1, the: dev|giu_rieng}; in SỐ ĐẾM: số khuôn · khuôn phủ bởi 7 dạng ngày + 4 dạng số · số tab `*(-1)` tách SD-2/3/4; ⛔ tên tab (chứa số TK) và ⛔ giá trị ô vào repo.",
         gom="đọc bằng `FLS_GSHEETS_SA_JSON_B64` (scope `spreadsheets.readonly`) · đổi tên tab → `K-nn` · thẻ `dev`/`giu_rieng` chốt TRƯỚC khi tinh chỉnh skill, ghi băm · đáp án = khối chuẩn hoá cùng tab (khai dòng 1: 62/64 + 6/8 tab đo 30/11)", ngoai="giá trị ô (CẤM vào repo/chat) · 4 tệp chủ (là lô thật đầu tiên, ⛔ điều kiện của bước này)", moi="không có — chỉ fixture + công cụ đo",
         comp="DATA: `tests/fixture/khuon_goc/` · `tools/do_khuon_goc.py`. BE/FE: N/A.", pre="R0 done · SA chỉ-đọc ở máy chạy (có ở phiên cloud: `FLS_GSHEETS_SA_JSON_B64`; mạng `sheets.googleapis.com`) — **⛔ chờ tiêu đề của chủ** (chủ 30/11: *\"tiêu đề thật để làm gì?\"*)",
         be=["AX0-1 · JSON chỉ có tên cột: 0 ô số / ngày; ô lỗi (`#REF!`) · số · ngày ở hàng tiêu đề đã thành LỚP Ô (đo 30/11: ≥ 10 · ≥ 13 · ≥ 16 tab)", "AX0-2 · ≥ 1/3 số khuôn là `giu_rieng`; băm ghi trước khi tinh chỉnh skill",
             "AX0-3 · `quet_pii_repo` = 0 và ⛔ chuỗi `R |` / số TK trong fixture (tên tab → `K-nn`)", "AX0-4 · một tab ⛔ đọc được ⇒ ĐỎ nêu `K-nn`, ⛔ bỏ qua im lặng (Đ5)",
             "AX0-5 · mẫu số: số tab đọc = số tab liệt kê (đo 30/11: 64 + 8); lệch ⇒ ĐỎ; 0 tab ⇒ ĐỎ (Đ3)", "AX0-6 · bài canh cấu hình: scope = `spreadsheets.readonly`, ⛔ khoá trong log / tệp"],
         fe=[], art="fixture khuôn + công cụ đo + số đo ghi vào BG (S · phủ ngày/số · tách SD)", exit="AX0-1…6 xanh; số đo thật chạy với SA",
         files=["tests/fixture/khuon_goc/", "tools/do_khuon_goc.py", "tests/tools/test_do_khuon_goc.py"]),
    dict(id="AX1", ten="Lõi chuẩn hoá tất định: CHON · NGAY · SO · HANG · TRA · BO (Decimal, ⛔ float)", lan="BE", dep=["N0"], h=(3, 4), ap="§4.5.2.5 ③ · ⑤", ac="AC26 · AC27",
         goal="`ap_anh_xa(noi_dung, hang[]) → (hang_ri[], bao_cao)` thuần: đọc 7 dạng ngày + thứ tự DM|MD người chọn, 3 dạng số, hằng, tra `fls_mapping_master`, bỏ cột (kể cả cột cấm TRƯỚC khi đọc giá trị); ô ngoài dạng ⇒ ĐỎ R-ANHXA-08 nêu cột + số ô; cùng đầu vào ⇒ cùng sha256.",
         gom="lõi thuần ở `fls/nap_csv/anh_xa.py` · dùng lại hàm ngày/số của R0 (`tools/ri_thang.py`: `phan_tich_ngay` · `suy_thu_tu_ngay` · `chuan_so`) — xem D8 · fixture `tests/fixture/csv_goc/` (tên cột = tiêu đề đã đo, giá trị tổng hợp)",
         ngoai="quy tắc dấu (AX2) · đối chiếu (AX3) · lưu (AX4)", moi="áp bản ánh xạ lên tệp gốc (lõi)",
         comp="BE: `fls/nap_csv/anh_xa.py` (thuần, ⛔ import `fls.db`). DB/FE: N/A.", pre="N0 done · quyết D8 (đặt hàm ngày/số ở `fls/` hay import `tools/`)",
         be=["AX1-1 · mỗi dạng ngày một bài (NG-1…NG-7), kết quả ISO đúng", "AX1-2 · `a/b/YYYY` mơ hồ: thứ tự DM vs MD người chọn ⇒ hai kết quả khác nhau, đúng theo lựa chọn; tệp trộn hai chiều ⇒ ĐỎ",
             "AX1-3 · SO-1…SO-3 mỗi dạng một bài (Decimal); `1.234` mơ hồ ⇒ theo lựa chọn, ⛔ đoán lặng", "AX1-4 · ô ngày/số ngoài dạng ⇒ ĐỎ R-ANHXA-08 nêu cột + số ô, ⛔ giá trị trong lời",
             "AX1-5 · HANG · TRA · BO đúng; cột `Email*` bỏ TRƯỚC khi đọc giá trị (0 byte ở đầu ra + bộ nhớ lô)", "AX1-6 · tất định: áp 2 lần ⇒ cùng sha256", "AX1-7 · bài canh: module ⛔ chứa `float(`"],
         fe=[], art="module thuần + fixture csv_goc + bài", exit="AX1-1…7 xanh; `lint-imports` 11 hợp đồng xanh",
         files=["fls/nap_csv/anh_xa.py", "tests/nap_csv/test_anh_xa.py", "tests/fixture/csv_goc/"]),
    dict(id="AX2", ten="Quy tắc dấu SD-1…SD-5 — mỗi quy tắc một bài (AC28)", lan="BE", dep=["AX1"], h=(2, 3), ap="§4.5.2.5 ④", ac="AC28",
         goal="`ap_quy_tac_dau(ma, no_goc, co_goc | x)` trả (PS Nợ, PS Có) Decimal đúng dấu và đúng vế cho SD-1…SD-5; ô rỗng ⇒ rỗng (⛔ 0); SD-5 với x = 0 ⇒ ĐỎ R-ANHXA-08; quy tắc ngoài danh mục ⇒ ĐỎ R-ANHXA-09.",
         gom="`quy_tac_dau.py` + bảng đại số cho A4 (hệ số +1/−1 mỗi quy tắc) khai Ở MỘT CHỖ", ngoai="đối chiếu (AX3) · chọn quy tắc (T1b · AX9)", moi="không có (dùng AX1)",
         comp="BE: `fls/nap_csv/quy_tac_dau.py`. DB/FE: N/A.", pre="AX1 done",
         be=["SD1-a/b/c · GIỮ: tiền vào ⇒ ra đúng vế + dấu · rỗng ⇒ rỗng · Σ khớp đại số", "SD2-a/b/c · HOÁN VẾ", "SD3-a/b/c · HOÁN VẾ + ĐỔI DẤU VẾ CÓ (mẫu đo: Credit = −cột thô nợ, Debit = cột thô có)",
             "SD4-a/b/c · ĐỔI DẤU VẾ CÓ, KHÔNG HOÁN", "SD5-a/b/c/d · MỘT CỘT CÓ DẤU: x > 0 · x < 0 · rỗng · x = 0 ⇒ ĐỎ",
             "AX2-6 · bài canh: số nhóm bài `SDn-*` ≥ số quy tắc trong danh mục (thêm quy tắc không bài ⇒ ĐỎ)", "AX2-7 · quy tắc ngoài danh mục ⇒ ĐỎ R-ANHXA-09"],
         fe=[], art="module + bảng đại số + 5 nhóm bài", exit="AX2-1…7 xanh; chứng minh ĐỎ: đảo một dấu ở SD3 ⇒ SD3-a đỏ, trả nguyên",
         files=["fls/nap_csv/quy_tac_dau.py", "tests/nap_csv/test_quy_tac_dau.py"]),
    dict(id="AX3", ten="A4 đối chiếu Σ Nợ · Σ Có · số dòng gốc ↔ chuẩn hoá — đường ĐỘC LẬP (AC27)", lan="BE", dep=["AX2"], h=(3, 4), ap="§4.5.2.5 ⑧", ac="AC27",
         goal="`doi_chieu_tep(tep_goc, hang_ri, anh_xa) → XANH | ĐỎ(luật, chênh)`: số dòng · Σ Nợ · Σ Có bằng đại số quy tắc dấu tính TRỰC TIẾP từ tệp gốc, dung sai 0, Decimal; ĐỎ R-ANHXA-05/06/07; dòng có tiền bị loại ⇒ ĐỎ; ⛔ import `anh_xa` / `quy_tac_dau` (đường độc lập).",
         gom="`doi_chieu_tep.py` + gắn vào cổng A4 (phép soát mới) + ghi `fls_anh_xa_ap_dung` qua AX4 khi có", ngoai="lưu (AX4) · màn (AX8 · AX9)", moi="không có (cổng A4 có sẵn)",
         comp="BE: `fls/nap_csv/doi_chieu_tep.py` · `fls/agent/cong_skill.py` (A4 — thêm phép soát). DB/FE: N/A.", pre="AX2 done",
         be=["AX3-1 · tệp khớp ⇒ XANH, chênh 0 cả ba phép", "AX3-2 · cài lệch 0,01 ở một ô Nợ ⇒ ĐỎ R-ANHXA-05; ở một ô Có ⇒ R-ANHXA-06 (chứng minh cổng)", "AX3-3 · bỏ im lặng một dòng có tiền ⇒ ĐỎ R-ANHXA-07",
             "AX3-4 · dòng rỗng đếm riêng, Σ ⛔ đổi", "AX3-5 · bài canh AST: `doi_chieu_tep` ⛔ import `anh_xa` · `quy_tac_dau` (chống vòng tròn — INV-I18)", "AX3-6 · phá `anh_xa` (đảo dấu) ⇒ AX3-1 ĐỎ (cổng thật sự cắn)",
             "AX3-7 · mẫu số: tệp 0 dòng ⇒ ĐỎ 'chưa đo được', ⛔ XANH (Đ3)"],
         fe=[], art="module + phép soát A4 + bài", exit="AX3-1…7 xanh; `lint-imports` xanh", files=["fls/nap_csv/doi_chieu_tep.py", "fls/agent/cong_skill.py", "tests/nap_csv/test_doi_chieu_tep.py"]),
    dict(id="AX4", ten="Bản ánh xạ chỉ-thêm + vân tay khuôn (di trú 0035)", lan="BE", dep=["AX1", "T2"], h=(3, 4), ap="§4.5.2.5 ① · ⑥", ac="AC29",
         goal="3 bảng `fls_khuon_goc` · `fls_anh_xa` · `fls_anh_xa_ap_dung` chỉ-thêm (trigger cấm UPDATE/DELETE); `van_tay_khuon(ten_cot[])` ổn định (NFC · casefold · đúng thứ tự); duyệt ⇒ vN; sửa ⇒ vN+1, vN còn.",
         gom="di trú `0035_anh_xa.sql` · `fls/db/schema.py` · `fls/repo/anh_xa.py` (tạo khuôn · lưu DE_XUAT · duyệt · tra phiên bản hiệu lực · ghi bản ghi áp)", ngoai="so khớp / lệch (AX5) · API (AX6)", moi="persistence của ánh xạ",
         comp="DB: `fls/db/migrations/0035_anh_xa.sql` · `fls/db/schema.py`. BE: `fls/repo/anh_xa.py`. FE: N/A.", pre="AX1 · T2 done (T2 cũng sửa `fls/db/schema.py` — tuần tự, ⛔ cùng wave; bộ sinh đỏ khi trùng) · PG test :5433 · quyết D9 (số di trú)",
         be=["AX4-1 · cùng tên cột ⇒ cùng `van_tay_td` 2 lần; đổi thứ tự ⇒ khác", "AX4-2 · DE_XUAT → DUYET v1 → sửa ⇒ v2; v1 còn nguyên", "AX4-3 · 0 UPDATE/DELETE trên 3 bảng (bẫy trigger)", "AX4-4 · actor rỗng ⇒ lỗi có tên, 0 dòng",
             "AX4-5 · ⛔ cột chứa giá trị ô (quét `information_schema`: không cột tên tiền/ngày/giá trị)", "AX4-6 · `pg_verify` xanh; ERD/golden sinh lại",
             "AX4-7 · ô tiêu đề là lỗi (`#REF!`) / số / ngày ⇒ chuẩn hoá thành LỚP Ô trước khi băm: đổi ngày ở ô tiêu đề ⇒ CÙNG `van_tay_td` (đo SA 30/11: ≥ 16 tab có ô ngày ở hàng tiêu đề)"],
         fe=[], art="di trú 0035 + repo + ERD/golden sinh lại", exit="AX4-1…6 xanh · `python -m fls.db.pg_migrate` xanh · `lint-imports` 11 hợp đồng",
         files=["fls/db/migrations/0035_anh_xa.sql", "fls/db/schema.py", "fls/repo/anh_xa.py", "tests/repo/test_anh_xa_pg.py"]),
    dict(id="AX5", ten="Nhận khuôn: trùng đúng · giống nhưng khác ⇒ ĐỎ R-ANHXA-03 · khuôn mới R-ANHXA-02 · hàng tiêu đề lạ R-ANHXA-01", lan="BE", dep=["AX4", "T1"], h=(3, 4), ap="§4.5.2.5 ⑦ · ① (trạng thái 2 · 3 · 8)", ac="AC29",
         goal="`nhan_khuon(tep) → DA_DUYET(vN) | KHUON_MOI | LECH_KHUON(thiếu, thừa, đổi chỗ, phiên bản)`; khuôn đã duyệt mà tiêu đề đổi ⇒ ĐỎ R-ANHXA-03 nêu TÊN CỘT; ⛔ áp im lặng; tham số S bắt buộc (không đặt ⇒ ĐỎ, Đ5).",
         gom="tìm hàng tiêu đề (heuristic) · độ giống Jaccard · phân loại ba kết cục · ĐỎ có tên", ngoai="đề xuất (T1b) · duyệt (AX6)", moi="không có (dùng AX4 · T1)",
         comp="BE: `fls/nap_csv/khuon_goc.py`. DB: đọc AX4. FE: N/A.", pre="AX4 · T1 done · S do cấu hình (đo thật ở AX0 khi có tiêu đề)",
         be=["AX5-1 · tiêu đề trùng đúng ⇒ DA_DUYET(vN), ⛔ gọi mô hình", "AX5-2 · bốn kiểu đổi (thiếu · thừa · đổi chỗ · đổi tên một cột) ⇒ 4 ĐỎ R-ANHXA-03 đúng tên cột (AC29)",
             "AX5-3 · giống < S với mọi khuôn đã duyệt ⇒ KHUON_MOI (R-ANHXA-02)", "AX5-4 · LECH_KHUON ⇒ vN ⛔ bị áp và ⛔ bị sửa (đếm dòng trước/sau)", "AX5-5 · S không đặt ⇒ ĐỎ 'chưa đo S', ⛔ mặc định im lặng (Đ5)",
             "AX5-6 · không tìm ra hàng tiêu đề trong 10 hàng đầu ⇒ ĐỎ R-ANHXA-01", "AX5-7 · đổi giá trị ô lỗi/số/ngày ở hàng tiêu đề của khuôn đã duyệt ⇒ DA_DUYET, ⛔ ĐỎ R-ANHXA-03 giả (AC29)"],
         fe=[], art="module + bài", exit="AX5-1…6 xanh", files=["fls/nap_csv/khuon_goc.py", "tests/nap_csv/test_khuon_goc.py"]),
    dict(id="AX6", ten="API ánh xạ: đề xuất → duyệt (chỉ-thêm, tick từng quy tắc dấu) → áp theo lô", lan="BE", dep=["T1b", "AX3"], h=(3, 4), ap="§4.5.2.5 ① · UF-3.12", ac="AC27 · AC28 · AC31",
         goal="`GET /khuon` · `GET /khuon/{id}` · `POST /khuon/{id}/duyet` · `…/tu-choi` · `…/de-xuat-lai`; `duyet` ⇒ 409 khi thiếu tick quy tắc dấu hoặc đối chiếu thử ĐỎ; người duyệt = tài khoản phiên (Q1); chế độ `doc` ⇒ 403; sửa ⇒ phiên bản mới.",
         gom="5 tuyến + tính đối chiếu thử (AX3) trên tệp của khuôn + ghi `fls_anh_xa` qua AX4", ngoai="màn (AX8 · AX9) · nối vào lô (AX7)", moi="không có (dùng T1b · AX3 · AX4)",
         comp="BE: `fls/api/bang_tuyen.py` · `fls/api/xu_ly.py`. DB: dùng AX4. FE: N/A.", pre="T1b · AX3 done · Q1 (actor phiên) đã làm hoặc dùng tài khoản chung",
         be=["AX6-1 · thiếu tick một quy tắc dấu ⇒ 409 đếm cái còn thiếu", "AX6-2 · đối chiếu thử ĐỎ ⇒ 409 có tên luật", "AX6-3 · duyệt đủ ⇒ 201 vN · người · giờ · băm", "AX6-4 · sửa ⇒ v2, v1 còn", "AX6-5 · chế độ `doc` ⇒ 403",
             "AX6-6 · `soi_bang_tuyen` = số tuyến + 5"],
         fe=[], art="5 tuyến + bài API", exit="AX6-1…6 xanh · `tools/soi_bang_tuyen.py` xanh", files=["fls/api/bang_tuyen.py", "fls/api/xu_ly.py", "tests/api/test_anh_xa.py"]),
    dict(id="AX7", ten="Nối vào tải lô: tệp gốc → (áp ánh xạ | chờ duyệt | ĐỎ) → đường T1/T2", lan="BE", dep=["AX6", "T3"], h=(2, 3), ap="§4.5.2.5 ① · ⑧ · UF-3.11 · 3.13 · 3.14", ac="AC27 · AC29",
         goal="`POST /lo/xem-truoc` nhận cả tệp gốc: khuôn đã duyệt ⇒ chuẩn hoá + đối chiếu XANH ⇒ đi tiếp T1/T2 (ảnh lưu TỆP CHUẨN HOÁ + vân tay tệp gốc); khuôn mới ⇒ lô CHO_DUYET_ANH_XA, 0 dòng ảnh; ĐỎ ⇒ 0 dòng.",
         gom="`vao_lo_goc.py` nối AX5 → AX1–AX3 → T1/T2 · cờ trạng thái lô · báo cáo mỗi tệp thêm cột ánh xạ + đối chiếu", ngoai="màn (AX8)", moi="không có",
         comp="BE: `fls/nap_csv/vao_lo_goc.py`. DB: `fls_anh_xa_ap_dung` (AX4).", pre="AX6 · T3 done",
         be=["AX7-1 · lô 1 tệp RI + 1 tệp gốc đã duyệt ⇒ cả hai vào, tệp gốc chuẩn hoá trước T1", "AX7-2 · khuôn mới ⇒ CHO_DUYET_ANH_XA, 0 dòng ảnh", "AX7-3 · ĐỎ R-ANHXA-03/05/06/07 ⇒ 0 dòng ảnh",
             "AX7-4 · chạy lại cùng tệp ⇒ `khong_doi`", "AX7-5 · bản ghi áp ↔ ảnh truy ngược được (vân tay tệp gốc)"],
         fe=[], art="module nối + bài PG", exit="AX7-1…5 xanh", files=["fls/nap_csv/vao_lo_goc.py", "tests/nap_csv/test_vao_lo_goc_pg.py"]),
    dict(id="AX8", ten="F04 › Tải lô — khuôn mới chờ duyệt · lệch tiêu đề ĐỎ · đối chiếu gốc ↔ chuẩn hoá (Figure 4.5.4.2-c)", lan="FE", dep=["AX7", "T4"], h=(3, 4), ap="§4.5.4.2 · Figure 4.5.4.2-c · UF-3.11 · 3.13 · 3.14", ac="AC27 · AC29 · AC31",
         goal="Bảng tệp F04 có cột `ánh xạ` và `đối chiếu gốc ↔ chuẩn hoá`; hàng KHUÔN MỚI mở `Mở Duyệt ánh xạ →`; ĐỎ R-ANHXA-03 nêu cột thiếu/thừa/đổi chỗ; ĐỎ -05/06/07 nêu chênh; `Nạp lô` khoá có lý do; đủ ba trạng thái trống · lỗi · chờ.",
         gom="`man_f04_khuon.js` + bảng trạng thái", ngoai="màn Duyệt ánh xạ (AX9)", moi="không có",
         comp="FE: `fls/web/tep/man_f04_khuon.js`. BE: AX7.", pre="AX7 · T4 done",
         be=[], fe=["AX8-1 · Playwright: 4 tệp mẫu ⇒ 4 kết cục đúng chip (đã duyệt · khuôn mới · tiêu đề đổi · Σ lệch)", "AX8-2 · hàng ĐỎ -03 hiện tên cột thiếu/thừa; ⛔ giá trị ô", "AX8-3 · `Nạp lô` disabled + lý do khi còn CHỜ hoặc ĐỎ",
                    "AX8-4 · trạng thái trống · lỗi · chờ đúng bảng AP", "AX8-5 · thẻ cũ vẫn qua bài F04 hiện có"],
         art="phần màn + bài headless", exit="AX8-1…5 xanh · bài F04 cũ xanh", files=["fls/web/tep/man_f04_khuon.js", "tests/web/test_f04_khuon.py"]),
    dict(id="AX9", ten="Màn Duyệt ánh xạ — tick quy tắc dấu · đối chiếu thử · Duyệt (Figure 4.5.4.2-d)", lan="FE", dep=["AX8"], h=(3, 4), ap="§4.5.4.2 · Figure 4.5.4.2-d · UF-3.12", ac="AC27 · AC28 · AC31",
         goal="Màn Duyệt ánh xạ hiện bảng cột gốc → cột RI (hồ sơ · cách đọc · lý do · độ tin), ô tick RIÊNG từng quy tắc dấu, đối chiếu thử, `Xem 3 dòng mẫu`; `Duyệt ánh xạ` chỉ mở khi mọi dòng ✓ · mọi quy tắc dấu đã tick · đối chiếu thử XANH; sau duyệt hiện vN · người · giờ · băm.",
         gom="`man_f04_anh_xa.js` (phân đoạn thứ ba của thẻ ở tab ④ — Q2) + bảng trạng thái", ngoai="đề xuất lại bằng mô hình thật (T1b)", moi="không có",
         comp="FE: `fls/web/tep/man_f04_anh_xa.js`. BE: AX6.", pre="AX8 done · Q2 (vị trí màn) hoặc dùng khuyến nghị A",
         be=[], fe=["AX9-1 · Playwright: `Duyệt ánh xạ` disabled tới khi đủ ba điều kiện (mỗi điều kiện thiếu ⇒ một ca)", "AX9-2 · đối chiếu thử ĐỎ ⇒ khoá + tên luật", "AX9-3 · mọi dòng có lý do + độ tin (0 dòng thiếu — AC31)",
                    "AX9-4 · quy tắc dấu hiện bằng chữ + phép tính; tick riêng từng quy tắc", "AX9-5 · sửa ⇒ v2; v1 còn ở lịch sử", "AX9-6 · trạng thái trống · lỗi (R-ANHXA-04) · chờ đúng bảng AP"],
         art="màn + bài headless", exit="AX9-1…6 xanh", files=["fls/web/tep/man_f04_anh_xa.js", "tests/web/test_f04_anh_xa.py"]),
    dict(id="AX10", ten="Chấm đề xuất ánh xạ trên khuôn GIỮ RIÊNG — so ĐẦU CUỐI với khối chuẩn hoá cùng tab (Sonnet 5.5 · Opus 5.5) (AC30)", lan="DATA", dep=["T1b", "AX0"], h=(3, 4), ap="§4.5.2.5 ⑨ · AC30", ac="AC30",
         goal="`tools/cham_de_xuat_anh_xa.py --mo-hinh {sonnet-5.5,opus-5.5}` chỉ chấm khuôn `giu_rieng`; máy kiểm băm tiêu đề giu_rieng ∩ (skill + ví dụ + fixture) = ∅ (khác ⇒ ĐỎ); chấm HAI lớp: (a) đề xuất ↔ khai dòng 1 + công thức của người (vai cột · NG · SO · SD — sai SD = lỗi cứng); (b) ĐẦU CUỐI: áp ánh xạ lên khối thô rồi so từng dòng với khối chuẩn hoá cùng tab bằng MÃ (ngày · Nợ · Có · Reference); report chỉ SỐ ĐẾM; `mong` SD 100 % · NG/SO 100 % · vai cột ≥ 95 %.",
         gom="công cụ chấm + kiểm giao + so đầu cuối (đọc SA tại chỗ, ⛔ ghi giá trị ra đĩa) + report theo mô hình", ngoai="tinh chỉnh skill · 4 tệp chủ (lô thật, ⛔ vào tập giữ riêng; `so-chi-pm` cũng ⛔ — QĐ-ITL-155)", moi="không có",
         comp="DATA: `tools/cham_de_xuat_anh_xa.py` · `docs/ITL/06_Agent/`.", pre="AX0 · T1b done · SA chỉ-đọc ở máy chạy (có ở phiên cloud) — **⛔ chờ tiêu đề của chủ**",
         be=["AX10-1 · mô hình GIẢ 'đúng hết' ⇒ đạt; 'sai một SD' ⇒ ĐỎ lỗi cứng (chứng minh cổng)", "AX10-2 · cài một khuôn giu_rieng vào ví dụ ⇒ ĐỎ 'giao ≠ ∅'", "AX10-3 · 0 khuôn giu_rieng ⇒ ĐỎ (Đ3), ⛔ đạt",
             "AX10-4 · report in số khuôn giữ riêng + từng mô hình riêng", "AX10-5 · dấu rò tiền = 0 ở mọi lời gọi (kể cả dòng mẫu đã che)",
             "AX10-6 · so đầu cuối: ánh xạ đúng ⇒ số dòng lệch = 0; cài SD sai ⇒ lệch > 0 ⇒ ĐỎ (cổng thật sự cắn)", "AX10-7 · report ⛔ chứa giá trị ô (quét chuỗi; chỉ số đếm + `K-nn`)"],
         fe=[], art="công cụ chấm + report", exit="AX10-1…7 xanh; số thật chạy với SA", files=["tools/cham_de_xuat_anh_xa.py", "tests/tools/test_cham_de_xuat_anh_xa.py"]),
]
NEW += [
    dict(id="AX11", ten="Bản khai RI-cần + tính ĐỦ/THIẾU bằng MÃ (phủ cột · phủ kỳ) — báo cáo đủ/thiếu so với RI (AC35)", lan="BE", dep=["AX1", "AX4"], h=(3, 4), ap="§4.5.1.5 ①–④ · UF-3.15", ac="AC32 · AC35",
         goal="`tinh_du_thieu(tep_da_tai[], ky) → BaoCaoDuThieu` thuần: mỗi (họ × cột RI) hoặc (họ × kỳ) ∈ {ĐỦ, THIẾU, THIẾU NÊN CÓ, CHỜ DUYỆT, ĐỦ-NHỜ-MƯỢN, KHÔNG ĐO ĐƯỢC}; họ có 0 dòng trong kỳ ⇒ THIẾU kỳ (Đ3, ⛔ ĐỦ); bản khai RI-cần (BẮT BUỘC = khoá T3 + KEY7; còn lại NÊN CÓ; PLT chưa khai ⇒ KHÔNG ĐO ĐƯỢC, ĐỎ R-DU-06) là DỮ LIỆU sinh từ khai sẵn có; dòng THIẾU có lời nhắc theo khuôn mã: họ · cột · cần tệp/tab · ví dụ.",
         gom="`ri_can.py` (bản khai RI-cần, sinh từ khai sẵn có — ⛔ chép tên cột lần hai) · `du_thieu.py` (luật R-DU-01…06) · danh mục nguồn đã đo (dữ liệu, sinh từ AP §4.5.2.1 + BA-05 DD-I06, có bài đối chiếu) · lời nhắc tra danh mục khi cột có đúng MỘT nguồn",
         ngoai="lưu báo cáo (AX12) · gợi ý nguồn bằng mô hình (AX13) · API + khoá chạy (AX14) · màn (AX15)", moi="báo cáo đủ/thiếu so với RI (tính bằng mã)",
         comp="BE: `fls/nap_csv/ri_can.py` · `fls/nap_csv/du_thieu.py` (thuần, ⛔ import `fls.db`). DB/FE: N/A.", pre="AX1 · AX4 done · Q4 đã chốt A (BẮT BUỘC = chỉ khoá giao dịch; PLT chờ chủ khai)",
         be=["AX11-1 · 4 tệp đủ khoá ⇒ mọi dòng BẮT BUỘC ĐỦ", "AX11-2 · bỏ cột khoá `PS Có` khỏi ánh xạ ⇒ THIẾU nêu họ bank + cột `PS Có` (R-DU-01)", "AX11-3 · H1000 không có dòng nào trong kỳ ⇒ THIẾU kỳ (R-DU-02), mẫu số in rõ, ⛔ ĐỦ (Đ3)",
             "AX11-4 · ánh xạ DE_XUAT chưa duyệt ⇒ CHỜ DUYỆT (R-DU-04), ⛔ ĐỦ", "AX11-5 · H1000 kỳ trước có ⇒ ĐỦ-NHỜ-MƯỢN + cờ MƯỢN (R-DU-05); ⛔ có bản trước ⇒ THIẾU (R-MUON-01)",
             "AX11-6 · PLT chưa có bản khai RI-cần ⇒ KHÔNG ĐO ĐƯỢC, ĐỎ R-DU-06 (Đ5), ⛔ ĐỦ", "AX11-7 · bài canh: tên cột RI lấy từ khai sẵn có — `test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` xanh",
             "AX11-8 · tất định: hai lần ⇒ cùng băm; mọi dòng THIẾU có đủ họ · cột/kỳ · tệp/tab · ví dụ (AC32)"],
         fe=[], art="2 module thuần + dữ liệu RI-cần + danh mục nguồn + bài", exit="AX11-1…8 xanh; chứng minh ĐỎ: bỏ luật R-DU-02 ⇒ AX11-3 đỏ, trả nguyên",
         files=["fls/nap_csv/ri_can.py", "fls/nap_csv/du_thieu.py", "tests/nap_csv/test_du_thieu.py"]),
    dict(id="AX12", ten="Sự kiện lô chỉ-thêm + báo cáo đủ/thiếu có phiên bản (di trú 0036) — Bổ sung tệp giữ lịch sử (AC34)", lan="BE", dep=["AX11", "AX7"], h=(3, 4), ap="§4.5.1.5 ⑤ · ⑥ · UF-3.16", ac="AC34",
         goal="Hai bảng chỉ-thêm `fls_lo_su_kien` · `fls_lo_bao_cao` (trigger cấm UPDATE/DELETE); `bo_sung(lo_id, tep, actor)` thêm tệp vào CÙNG lô, một sự kiện + báo cáo r+1; r cũ còn; tệp cùng vân tay ⇒ `khong_doi`; `thay_tep(...)` là hành động riêng, tệp cũ còn.",
         gom="di trú `0036_lo_su_kien.sql` · `fls/db/schema.py` · `fls/repo/lo_bao_cao.py` · mặc định CỘNG THÊM (⛔ thay im lặng)", ngoai="API (AX14) · màn (AX15)", moi="persistence của sự kiện lô + báo cáo",
         comp="DB: `fls/db/migrations/0036_lo_su_kien.sql` · `fls/db/schema.py`. BE: `fls/repo/lo_bao_cao.py`. FE: N/A.", pre="AX11 · AX7 done (T2 · AX4 đã sửa `fls/db/schema.py` ở wave trước) · PG test :5433 · quyết D9 (số di trú)",
         be=["AX12-1 · thả tệp thứ hai vào CÙNG lo_id ⇒ 1 sự kiện BO_SUNG, báo cáo r2, r1 còn nguyên", "AX12-2 · cùng vân tay ⇒ `khong_doi`, 0 sự kiện mới, 0 báo cáo mới", "AX12-3 · 0 UPDATE/DELETE trên 2 bảng (bẫy trigger)",
             "AX12-4 · khác vân tay cùng khuôn + kỳ ⇒ CỘNG THÊM; `thay_tep` ghi sự kiện THAY_TEP có tham chiếu tệp bị thay, tệp cũ còn", "AX12-5 · actor rỗng ⇒ lỗi có tên, 0 dòng", "AX12-6 · ⛔ giá trị ô trong `noi_dung` (quét); `pg_verify` xanh; ERD/golden sinh lại"],
         fe=[], art="di trú 0036 + repo + ERD/golden sinh lại", exit="AX12-1…6 xanh · `python -m fls.db.pg_migrate` xanh · `lint-imports` 11 hợp đồng",
         files=["fls/db/migrations/0036_lo_su_kien.sql", "fls/db/schema.py", "fls/repo/lo_bao_cao.py", "tests/repo/test_lo_bao_cao_pg.py"]),
    dict(id="AX13", ten="A1 gợi ý NGUỒN lấp lỗ — chỉ trong danh mục nguồn đã đo, kèm lý do; ⛔ tiền; mô hình lỗi ⇒ vẫn có lời nhắc bằng mã (AC35)", lan="BE", dep=["AX11", "T1b"], h=(2, 3), ap="§4.5.1.5 ③ · ④", ac="AC35",
         goal="`goi_y_nguon(dong_thieu[]) → {dòng: (id nguồn trong danh mục, lý do một câu) | 'chưa rõ — hỏi kế toán'}`: mô hình CHỌN trong danh mục khi cột có ≥ 2 nguồn hoặc tệp lạ; gợi ý ngoài danh mục bị loại; lời gọi chỉ mang họ · cột thiếu + danh mục (⛔ giá trị ô, ⛔ tiền); mô hình lỗi / hết giờ ⇒ báo cáo vẫn đủ phần mã.",
         gom="skill `A1_RI/07_goi_y_nguon.md` · `goi_y_nguon.py` (dựng lời gọi · lọc danh mục · dự phòng bằng mã)", ngoai="API (AX14) · màn (AX15)", moi="mô hình gợi ý nguồn lấp lỗ (chỉ khi mơ hồ)",
         comp="BE: `fls/agent/skill/A1_RI/07_goi_y_nguon.md` · `fls/nap_csv/goi_y_nguon.py`. DB/FE: N/A.", pre="AX11 · T1b done · mô hình GIẢ cho test · quyết D10 (trần USD)",
         be=["AX13-1 · mô hình GIẢ chọn id trong danh mục + lý do ⇒ hiện trên dòng", "AX13-2 · mô hình GIẢ nêu nguồn ngoài danh mục ⇒ loại, lời nhắc chỉ còn phần mã (`chưa rõ — hỏi kế toán`)",
             "AX13-3 · mô hình ném lỗi / hết giờ ⇒ báo cáo vẫn đủ phần mã, ⛔ chặn, ⛔ trống", "AX13-4 · quét lời gọi: tập giá trị tiền MỐC ∩ lời gọi = ∅ (AC35 — dấu rò = 0)",
             "AX13-5 · cột THIẾU không có nguồn trong danh mục ⇒ `chưa rõ — hỏi kế toán`, ⛔ bịa tên tệp"],
         fe=[], art="skill + module + bài (chứng minh ĐỎ: bỏ lọc danh mục ⇒ AX13-2 đỏ, trả nguyên)", exit="AX13-1…5 xanh",
         files=["fls/agent/skill/A1_RI/07_goi_y_nguon.md", "fls/nap_csv/goi_y_nguon.py", "tests/nap_csv/test_goi_y_nguon.py"]),
    dict(id="AX14", ten="API báo cáo đủ/thiếu · Bổ sung tệp · khoá Chạy agent theo đủ/thiếu (thay điều kiện T8 của J2) (AC33)", lan="BE", dep=["AX12", "J2", "AX13"], h=(3, 4), ap="§4.5.1.5 ⑤ · UF-3.15 · 3.16", ac="AC33 · AC34 · AC35",
         goal="`GET /lo/{id}/du-thieu` trả báo cáo rN mới nhất; `POST /lo/{id}/bo-sung` (multipart) thêm tệp vào CÙNG lô ⇒ sự kiện + r+1; `POST /lo/{id}/chay` ⇒ 409 nêu họ · cột khi còn THIẾU / CHỜ DUYỆT / KHÔNG ĐO ĐƯỢC; đủ-nhờ-mượn ⇒ 202 kèm cờ MƯỢN.",
         gom="2 tuyến mới + sửa điều kiện `409` của J2 (T8 → báo cáo đủ/thiếu) trong `goi_job.py` · gắn gợi ý nguồn (AX13) vào lời nhắc, lỗi mô hình ⇒ bỏ phần gợi ý", ngoai="màn (AX15)", moi="không có (dùng AX12 · AX13 · J2)",
         comp="BE: `fls/api/bang_tuyen.py` · `fls/agent/goi_job.py`. DB: dùng AX12.", pre="AX12 · J2 · AX13 done",
         be=["AX14-1 · `GET du-thieu` trả báo cáo r mới nhất; lô chưa có tệp ⇒ bốn họ THIẾU kỳ", "AX14-2 · `POST bo-sung` ⇒ 201 sự kiện + r+1; cùng vân tay ⇒ 200 `khong_doi`", "AX14-3 · `POST chay` khi còn THIẾU / CHỜ DUYỆT / KHÔNG ĐO ĐƯỢC ⇒ 409 nêu họ · cột (AC33, ba loại thiếu)",
             "AX14-4 · đủ-nhờ-mượn ⇒ 202, đầu ra có cờ MƯỢN (AC24); THIẾU NÊN CÓ ⇒ 202 + VÀNG", "AX14-5 · chế độ `doc` ⇒ 403", "AX14-6 · `soi_bang_tuyen` = số tuyến + 2; bài J2 cũ vẫn xanh (T8 là trường hợp riêng)"],
         fe=[], art="2 tuyến + sửa điều kiện J2 + bài API", exit="AX14-1…6 xanh · `tools/soi_bang_tuyen.py` xanh · bài J2 xanh", files=["fls/api/bang_tuyen.py", "fls/agent/goi_job.py", "tests/api/test_du_thieu.py"]),
    dict(id="AX15", ten="F04 › báo cáo đủ/thiếu so với RI + Bổ sung tệp (Figure 4.5.4.2-e)", lan="FE", dep=["AX14", "AX8"], h=(3, 4), ap="§4.5.4.2 · Figure 4.5.4.2-e · UF-3.15 · 3.16", ac="AC32 · AC33 · AC34",
         goal="F04 hiện bảng họ × (kỳ phủ · BẮT BUỘC · NÊN CÓ · trạng thái · nguồn phủ) và các dòng cần làm với lời nhắc nêu họ · cột · tệp/tab · ví dụ; nút `Bổ sung tệp`; `Chạy agent` khoá có lý do; bốn trạng thái dòng (thiếu · chờ duyệt ánh xạ · đủ · đủ-nhờ-mượn); dòng ĐỦ thu gọn; lịch sử r1…rN.",
         gom="`man_f04_du_thieu.js` + bảng trạng thái (trống · lỗi · chờ)", ngoai="gợi ý nguồn bằng mô hình thật (AX13 đã có bộ giả)", moi="không có",
         comp="FE: `fls/web/tep/man_f04_du_thieu.js`. BE: AX14.", pre="AX14 · AX8 done",
         be=[], fe=["AX15-1 · Playwright: bốn trạng thái dòng hiện đúng chip (thiếu · chờ duyệt ánh xạ · đủ · đủ-nhờ-mượn)", "AX15-2 · mỗi dòng THIẾU có họ · cột · cần tệp/tab · ví dụ — 0 dòng thiếu một phần (AC32)",
                    "AX15-3 · `Bổ sung tệp` ⇒ tệp vào cùng lô, báo cáo r+1, lịch sử còn (AC34)", "AX15-4 · `Chạy agent` disabled + lý do nêu họ · cột khi còn THIẾU (AC33)", "AX15-5 · dòng ĐỦ thu gọn, mở ra được",
                    "AX15-6 · ba trạng thái màn trống · lỗi · chờ; mô hình lỗi ⇒ lời nhắc bằng mã vẫn hiện"],
         art="phần màn + bài headless", exit="AX15-1…6 xanh · bài F04 cũ xanh", files=["fls/web/tep/man_f04_du_thieu.js", "tests/web/test_f04_du_thieu.py"]),
]
B += NEW
by = {b["id"]: b for b in B}
GANG_KHAI = list(I.GANG_KHAI)          # khai TRƯỚC khi chạy (Đ5): đường găng không đổi — chuỗi AX ngắn hơn găng cũ (đo ở `kiem()`)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def kiem() -> dict:
    I.B = B
    I.GANG_KHAI = GANG_KHAI
    k = I.kiem()
    ids = {b["id"] for b in B}
    # AC26–AC31 phải có bước phủ; bước AX* phải khai AC
    phu = set()
    for b in B:
        phu |= set(re.findall(r"AC\d+", b["ac"]))
    thieu = sorted({f"AC{i}" for i in range(26, 36)} - phu)
    if thieu:
        raise SystemExit(f"⛔ AC chưa bước nào phủ: {thieu}")
    for b in NEW:
        if not re.search(r"AC\d+", b["ac"]):
            raise SystemExit(f"⛔ {b['id']} không khai AC")
    return k


def trang_thai(b: dict) -> str:
    i = b["id"]
    if i == "R0":
        return "done — đã gộp `7ae0917` (R2 cuối KQ-398 ĐẠT CÓ ĐIỀU KIỆN)"
    if i == "AX0":
        return "ready — SA chỉ-đọc (⛔ chờ tiêu đề của chủ)"
    if i == "LN1":
        return "blocked — chờ chủ gửi bộ luật nối"
    if i in ("J1", "A1", "A2"):
        return "blocked — chờ gộp nhánh ngoài ISP"
    return "planned" if b["dep"] else "ready"


def esc(x: str) -> str:
    """⛔ dấu `|` trần trong ô bảng markdown làm vỡ cả bảng (CLAUDE.md · bẫy; K3 ĐỎ đo 30/11 ở hàng `QĐ-ITL-154`) — thoát Ở CHỖ SINH."""
    return x.replace("|", chr(92) + "|")


def duong_den(i: str, k: dict) -> list[str]:
    """Đường dài nhất (theo trần giờ) kết thúc ở bước `i` — máy tính, ⛔ khai tay."""
    d = [i]
    while by[d[-1]]["dep"]:
        d.append(max(by[d[-1]]["dep"], key=lambda x: k["dai"][x]))
    return d[::-1]


def md(k: dict) -> str:
    wave, gang = k["wave"], k["gang"]
    tong = (sum(b["h"][0] for b in B), sum(b["h"][1] for b in B))
    lan = {}
    for b in B:
        lan[b["lan"]] = lan.get(b["lan"], 0) + 1
    o = []
    a = o.append
    a("# IncrementalStepPlan-FLS-Voi v3.2.3\n")
    a("> **ISP v3.2.3** — cùng số với AP v3.2.3 nó thực thi (apr-build-ap §A.30). Sinh bởi `docs/ITL/_tools/sinh_isp_voi_v323.py` (" + NGAY + "), dựng trên danh sách bước của v3.2.2; bộ sinh ĐỎ khi bước thiếu trường, "
      "phụ thuộc trỏ vào bước không có, DAG có chu trình, ước lượng trần > 4h, tệp sở hữu trùng trong một wave, đường găng khai ≠ máy tính, AC26–AC35 không bước nào phủ, hoặc AP ghim sai sha256.")
    a("> ⛔ **Chưa triển khai.** Bản chia bước để duyệt. ISP v3.2.2 **đóng băng** (bản chủ xem cùng AP v3.2.2); v3.2.3 = v3.2.2 + A1 nhận tệp gốc: **5 bước sửa** (R0 đã gộp · T1 · T1b · P1 · I1) + **16 bước mới** `AX0…AX15` (AX11–AX15 = **báo cáo đủ/thiếu so với RI + Bổ sung tệp** — lời chủ bổ sung 30/11). ISP 3.1.2 (HD1/HD2) giữ nguyên hiệu lực.\n")
    a("## 1. Phần đầu kế hoạch\n")
    a("| Mục | Giá trị |\n|---|---|")
    rows = [
        ("Project", "FLS — sổ cái ITL code hoá · luồng vận hành đầu tiên của kế toán, nay nhận **TỆP GỐC**: A1 đề xuất bản ánh xạ → người duyệt → MÃ chuẩn hoá về RI → A4 đối chiếu Σ"),
        ("Ngày lập", NGAY),
        ("AP baseline", f"`docs/ITL/02_BA/Artifacts/{AP.name}` · v3.2.3 · sha256 `{sha(AP)}` · thêm §4.5.1.4 · §4.5.1.5 · §4.5.2.5 · §4.5.5.5 · Figure 4.5.4.2-c / -d / -e · UF-3.11–3.16 · AC26–AC35 · 0 lỗi ở ap-status-check · toc-tree-check · figure-section-check"),
        ("Phiên bản ISP", "3.2.3 (= AP 3.2.3). ISP 3.2.2 đóng băng. Trước đó: 3.2.2 = quyết định chủ C1–C8 + vòng học; 3.2.1 = 3 bước FE theo màn; 3.2.0 = luồng tải CSV. ISP 3.1.2 vẫn là kế hoạch HD1/HD2"),
        ("Lời chủ 30/11 (WO-403)", "*\"agent 1 xử lý việc này, tôi sẽ đưa lên các file như vậy và agents phải xử lý, duỗi và đưa về đúng định dạng. Đó là mục đích của agents 1.\"* ⇒ phương án A: *\"Đồng ý phương án A\"* (B · C bị bác — AP §4.5.1.4). "
         "**Bổ sung cùng ngày (qua orchestrator):** *\"kế toán vẫn upload lên các file mà họ có, thiếu hay cần bổ sung file gì để đạt được RI thì agents trả kết quả và họ sẽ bổ sung\"* ⇒ báo cáo đủ/thiếu + vòng bổ sung tệp (AP §4.5.1.5 · AX11–AX15)"),
        ("`QĐ-ITL-154`", "thay MỘT PHẦN `QĐ-ITL-109`: đổi — FLS chở phép chuẩn hoá cho đường TẢI TỆP dưới dạng bản ánh xạ đã duyệt + mã tất định, ⛔ mô hình chạm tiền; còn — đường Đọc sheet `R |` (vùng CHUẨN) · F04 ⛔ màn dán · `GAP-SCR-11` đóng · `fls_khai_cot` (AP §4.5.1.4)"),
        ("Project instructions", "`CLAUDE.md` (Đ1–Đ5, cổng, bẫy, riêng tư) · `docs/ITL/01_Orchestrator/10_HOP_DONG_AGENT.md` (phiếu WO/HOI·TL/BG/KQ)"),
        ("Repo / nhánh", "`kc-apero/FLS-tobe` · nhánh làm việc `claude/bold-galileo-zukpaf` (nền đo `c34d067`) · nhánh bước `claude/bold-galileo-zukpaf-isp/<ID>` · main ⛔"),
        ("Trạng thái hệ thống (đo 30/11)", "R0 = WO-395 **đã gộp `7ae0917`** (`tools/ri_thang.py`: 7 mẫu ngày · 4 mẫu số · 5 luật vân tay · bộ đọc 4 họ) · `fls_khai_cot` (DD-I10) cho 68 dòng chảy Sheets · A1 hiện chỉ chứng minh ảnh đủ dòng (`00_he_thong.md`) · 4 agent qua OpenRouter · F01–F04 · F08 · `ghi_tay.py`. "
         "Chưa gộp: `isp/OR` · `isp/THANG` · `isp/A204` · `isp/KQWEB`; WO-387 MO ⛔ mã. ⛔ có mã xuất `so-chi-pm` (grep 0 ở `c34d067`)"),
        ("Phụ thuộc ngoài ISP", "AX0 · AX10 cần **SA chỉ-đọc** ở máy chạy (`FLS_GSHEETS_SA_JSON_B64`, có ở phiên cloud) — **⛔ chờ tiêu đề của chủ**; 4 tệp chủ là lô thật đầu tiên · J1 cần WO-383 + WO-387 gộp · A1 cần WO-379 gộp · A2 cần WO-375 gộp"),
        ("Nguồn đã đọc", "AP v3.2.2 (nền) + v3.2.3 §4.5.1.4–5 · §4.5.2.5 · §4.5.5.5 · `WO-403` · `BG-392` · `tools/ri_thang.py` :66-93 · :235-390 · `fls/adapters/sao_ke.py` (mở đầu) · BA-05 DD-I06 · `Ra-soat-Cau-truc-R-va-ERD.md` §2.1 · "
         "`fls/db/migrations/0016_khai_cot.sql` · `fls/agent/skill/A1_RI/00_he_thong.md` · `tests/adapters/test_sao_ke.py::test_CHI_MOT_BAN_KHAI_ANH_XA_trong_ca_he` · `docs/ITL/_tools/sinh_isp_voi_v322.py`. "
         "**Đo SA chỉ-đọc 30/11 (phiên này):** vị trí + bố cục 72 tab `R |` · nguồn H1000 (AP §4.5.1.4). **Chưa đọc được:** 4 tệp CSV của chủ · mã xuất `so-chi-pm` · workbook HR chứa `H1350.Payroll`"),
        ("agent_count", "**4** — BE · FE · DATA · HẠ TẦNG; mỗi agent một bước đang chạy (luật ISP 3.1.2 §2.1)"),
        ("review_rounds", "**2** — R1 (KQ) quét toàn diff · R2 cuối chỉ phần đổi sau R1; gộp khi R2 ĐẠT 0 CHẶN · 0 NÊN SỬA (skill isp-gop-buoc)"),
        ("Đơn vị ước lượng", "giờ-agent; nửa ngày = 4 giờ (giả định ISP 3.1.2); ước lượng dựa trên mã đã đọc, độ tin vừa; bước AX0 · AX5 · AX10 độ tin thấp (chưa chạy với SA)"),
        ("Tổng", f"{len(B)} bước · {tong[0]}–{tong[1]} giờ-agent · {max(wave.values())} wave (máy xếp theo phụ thuộc) · theo làn: " + " · ".join(f"{l} {n}" for l, n in sorted(lan.items()))),
        ("Đường găng", " → ".join(gang) + f" (Σ trần {k['dai'][gang[-1]]} h — tới I1). **Chuỗi tệp gốc + đủ/thiếu** (đường dài nhất tới AX15, máy tính): " + " → ".join(duong_den("AX15", k))
         + f" = {k['dai']['AX15']} h — **ngắn hơn găng {k['dai'][gang[-1]] - 4 - k['dai']['AX15']} h** ⇒ đi SONG SONG với găng, ⛔ làm găng dài thêm (mọi con số do `kiem()` tính, ⛔ khai tay)"),
    ]
    for r in rows:
        a(f"| {esc(r[0])} | {esc(r[1])} |")
    a("\n### 1.1 Phạm vi\n")
    a("| | Gồm | Ngoài (lý do) |\n|---|---|---|")
    a("| Vào | tải CSV bốn họ + soát T1–T8 + A1 nhận họ (T1 · T1b) + lô/ảnh chỉ-thêm (N0 · T2–T5) · luật mượn (B1) · H1000 qua bộ đọc L1 (H1) · PLT nạp tệp chủ (P1) | đồng bộ tự động FPS/H1000/PLT · sao kê thô ngoài đường tải tệp (đường Sheets `QĐ-ITL-109` giữ) |")
    a("| **Tệp gốc (v3.2.3)** | nhận khuôn · A1 đề xuất ánh xạ (T1b) · lưu chỉ-thêm (AX4) · nhận khuôn/lệch tiêu đề (AX5) · lõi áp (AX1 · AX2) · đối chiếu Σ (AX3) · duyệt (AX6 · AX9) · nối vào lô (AX7 · AX8) · chấm khuôn giữ riêng (AX10) · đo bố cục `R \\|` bằng SA (AX0) · **báo cáo đủ/thiếu so với RI + Bổ sung tệp** (AX11 tính · AX12 lưu · AX13 gợi ý nguồn · AX14 API + khoá chạy · AX15 màn) | phép `DUOI` (duỗi bảng rộng) · bút toán Nợ/Có từ khoản lương (Q3 = A: kế toán khai bảng hạch toán) · đồng bộ tự động |")
    a("| Agent | job theo lô (J1 · J2) · A3 đề xuất 3 khối hd · cdt1 · pay_type + đo (A1 · A2) · G1 (G1) | svc_start/end (đợt 2) · id_payee · invoice (⛔ agent) · G2+ |")
    a("| Người | F10 đọc · sửa (R1a · R1b · R2) · actor = tài khoản chung (Q1) · ký lô/kỳ (K1) · **duyệt ánh xạ (AX6 · AX9)** | SSO + vai · maker-checker |")
    a("| Ra | ITL adjust CSV khuôn A–R + S:AT + cờ MƯỢN (O1) · CCR tháng + IX.CCR (O2a · O2b · O3) | ghi ngược Sheets (QĐ-ITL-34) · PDF · tệp thứ 5 Treasury |")
    a("\n### 1.1b Màn dự kiến → bước (AP v3.2.3 §4.5.4)\n")
    a("| Màn (Figure) | UF-3 | Bước FE | Bước BE nuôi nó |\n|---|---|---|---|")
    for r in [("Bản đồ màn (4.5.4.1)", "3.1–3.16", "T4 (đổi tab ④) · AX9 (hộp thứ bảy) · R1b (thêm tab ⑦)", "—"),
              ("F04 › Tải lô (4.5.4.2-a)", "3.1–3.3 · 3.10", "T4", "T1 · T1b · T3 · B1"),
              ("**F04 › Tải lô, khuôn mới (4.5.4.2-c)**", "3.11 · 3.13 · 3.14", "AX8", "AX5 · AX7 · AX3 · AX4"),
              ("**Duyệt ánh xạ (4.5.4.2-d)**", "3.12", "AX9", "AX6 · T1b · AX2 · AX3"),
              ("**F04 › báo cáo đủ/thiếu + Bổ sung tệp (4.5.4.2-e)**", "3.15 · 3.16", "AX15", "AX11 · AX12 · AX13 · AX14"),
              ("F04 › Nạp (4.5.4.2-b)", "3.4 · 3.10", "T4b", "T2 · T5 · B1 · H1 · P1"),
              ("F04 › Agent chạy (4.5.4.3)", "3.5", "J2 (nút) · J3", "J1 · A1 · NF1"),
              ("F10 › Kết quả · sửa (4.5.4.4-a)", "3.6–3.7", "R1b · R2 (nút + hộp Sửa…)", "R1a · R2 · G1"),
              ("F10 › Duyệt (4.5.4.4-b)", "3.8", "K1 (phân đoạn Duyệt)", "K1 · Q1"),
              ("F10 › Đầu ra (4.5.4.5)", "3.9 · 3.10", "O3", "O1 · O2a · O2b · B1")]:
        a(f"| {esc(r[0])} | {esc(r[1])} | {esc(r[2])} | {esc(r[3])} |")
    a("\n### 1.2 Câu cho Dev / Test — mỗi câu có khuyến nghị\n")
    a("| Mã | Câu | Khuyến nghị | Chặn |\n|---|---|---|---|")
    for r in [
        ("D1", "Trần thân yêu cầu Cloud Run (32 MiB HTTP/1) vs tệp L1 một tháng", "giữ T7 ≤ 20 MB/tệp; lớn hơn ⇒ tải từng tệp, cùng lô_id", "T3"),
        ("D2", "Web gọi Job thế nào", "SA của web có `roles/run.developer` thu hẹp ở job `fls-staging-chuoi` (`run.jobs.runWithOverrides`); cục bộ: bộ gọi giả cùng giao diện", "J2"),
        ("D3", "`lo_id` nằm trên `fls_chup` hay bảng nối", "cột null-được trên `fls_chup` (ảnh cũ null) — một di trú, truy ngược ảnh → lô một bước", "T2"),
        ("D4", "CSV Google xuất có BOM / dấu phân cách theo locale", "chấp nhận UTF-8 có/không BOM, chỉ dấu phẩy; khác ⇒ ĐỎ T7 kèm hướng dẫn xuất", "T1"),
        ("D5", "Fixture", "chỉ giá trị tổng hợp; tiêu đề đúng chữ đo; `quet_pii_repo` 0 (⛔ bản thô vào repo)", "N0 · AX0 · AX1"),
        ("D6", "`fls_adjustment.actor` hiện có hàng mang email (UAT 01/10, QĐ-ITL-150)", "từ Q1 trở đi actor = tên tài khoản phiên; ⛔ sửa hàng cũ (chỉ-thêm) — ghi lại ở BG", "Q1"),
        ("D7", "`nap_that` nằm ở `tools/` — `fls/` có được import không (`lint-imports`)", "tách lõi thuần sang `fls/nap/` trong T5 nếu hợp đồng tầng cấm; xác minh đầu bước", "T5"),
        ("D8", "Hàm ngày/số của R0 (`phan_tich_ngay` · `suy_thu_tu_ngay` · `chuan_so`) nằm ở `tools/ri_thang.py` (WO-395, đã gộp) — `fls/nap_csv/anh_xa.py` dùng thế nào",
         "tách hàm thuần sang `fls/nap_csv/doc_o.py`, để `tools/ri_thang.py` import lại (một sửa nhỏ, ghi ở BG) + bài canh MỘT bản duy nhất (như `test_CHI_MOT_BAN_KHAI`); ⛔ chép hai bản", "AX1"),
        ("D9", "Số di trú cho 3 bảng ánh xạ", "`0035_anh_xa.sql` (0029–0034 đã dành cho các bước v3.2.2); xác minh `ls fls/db/migrations` đầu AX4", "AX4"),
        ("D10", "Trần USD cho lời gọi A1 đề xuất ánh xạ (xảy ra TRƯỚC khi có lô)", "tính vào trần C3 của lô gây ra nó; xem trước khuôn chưa có lô: trần riêng nhỏ do cấu hình (đề xuất $0,10 / khuôn — chủ đổi được)", "T1b"),
        ("D11", "Ngưỡng giống S và heuristic hàng tiêu đề", "tham số BẮT BUỘC (không đặt ⇒ ĐỎ); đo bằng SA trên 72 tab `R |` (AX0) — đề xuất khởi đầu 0,6 (Jaccard), ⛔ coi là đã đo", "AX5"),
        ("D12", "Danh mục nguồn đã đo (lời nhắc + gợi ý) lấy ở đâu — chép tay hay sinh từ AP/BA-05", "dữ liệu (`nguon_da_do`) KÈM bài đối chiếu với bảng AP §4.5.2.1 (đếm cột); ⛔ chép tên cột lần hai ngoài khai sẵn có", "AX11"),
    ]:
        a(f"| {esc(r[0])} | {esc(r[1])} | {esc(r[2])} | {esc(r[3])} |")
    a("\nQuyết định **chủ 30/11** *(\"đồng ý các đề xuất\", qua orchestrator — `QĐ-ITL-155`)*: **C9** A1 đọc TÊN CỘT + hồ sơ + vài dòng mẫu đã che tiền (B · C bác) → T1b · AX10 · **Q1** `so-chi-pm` = tệp THỬ khuôn, ⛔ FPS thật, ⛔ tập giữ riêng → AX10 · "
      "**Q2** màn Duyệt ánh xạ = phân đoạn thứ ba của tab ④ → AX9 · **Q3** tệp lương: đổi tên/duỗi, bảng hạch toán do kế toán khai, ⛔ mô hình đề xuất TK → AX1. "
      "**Q4** cột nào BẮT BUỘC để một họ ĐỦ RI: **A** chỉ khoá giao dịch (bank 6 · FPS 2 · H1000 KEY7; PLT chờ chủ khai) *(chủ 30/11: \"đồng ý khuyến nghị\")* → AX11. C1–C8 đã chốt trước (AP §4.5.1.1 · §4.5.5.4).\n")
    a("## 2. Dependency và lịch thực hiện\n")
    a("### 2.1 Cạnh phụ thuộc và wave\n")
    a("```")
    for b in B:
        a(f"{' + '.join(b['dep']) or '(gốc)':>24}  →  {b['id']:<4} wave {wave[b['id']]}")
    a("```\n")
    a("### 2.2 Bảng phân công\n")
    a("| Bước | Tên | Làn (owner) | Phụ thuộc | Wave | Tệp sở hữu | Ước lượng | AP | AC | Trạng thái | Review |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for b in B:
        # ⛔ dấu `|` trần trong ô làm vỡ bảng (CLAUDE.md · bẫy) — thoát Ở CHỖ SINH
        a(f"| **{b['id']}** | {b['ten'].replace('|', chr(92) + '|')} | {b['lan']} | {', '.join(b['dep']) or '—'} | {wave[b['id']]} | "
          + "<br>".join(f"`{f}`" for f in b["files"]) + f" | {b['h'][0]}–{b['h'][1]} h | {b['ap'].replace('|', chr(92) + '|')} | {b['ac'].replace('|', chr(92) + '|')} | {trang_thai(b)} | R1 · R2 |")
    a("\n## 3. Các bước\n")
    for n, b in enumerate(B):
        a(f"## Step {n} · {b['id']} — {b['ten']}\n")
        a(f"**Traceability:** AP v3.2.3 {b['ap']} · {b['ac']}.  ")
        a(f"**Estimate:** {b['h'][0]}–{b['h'][1]} giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** {', '.join(b['dep']) or 'không có'}.  ")
        a(f"**Ownership:** {b['id']} · làn {b['lan']} · wave {wave[b['id']]} · tệp: " + ", ".join(f"`{f}`" for f in b["files"]) + " · review R1 + R2 (fls-test).\n")
        a(f"### 1. Step name\n\n{b['ten']}\n")
        a(f"### 2. Goal\n\n{b['goal']}\n")
        a(f"### 3. Scope\n\n- **Gồm:** {b['gom']}\n- **Ngoài:** {b['ngoai']}\n- **Khái niệm mới:** {b['moi']}\n"
          "- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp (N0 · AX1)\n")
        a(f"### 4. Components touched\n\n{b['comp']}\n")
        a(f"### 5. Preconditions\n\n{b['pre']}. Readiness kiểm được: phụ thuộc ở trạng thái `done` trong TIEN_DO; `python -m pytest` xanh trên nhánh nền.\n")
        a("### 6. Test cases\n")
        a("**Backend/API** — dự kiến đỏ trước thay đổi (chưa có mã); lệnh `python -m pytest <tệp bài>` với `PG_DSN` cổng 5433 khi bài có `_pg`:\n")
        a("\n".join(f"- {t}" for t in b["be"]) if b["be"] else "- N/A — bước thuần màn hình; tuyến đã có bài ở bước phụ thuộc")
        a("\n**Frontend/UI** — Playwright headless (`tests/web/`, Chromium có sẵn, `--trace off`):\n")
        a("\n".join(f"- {t}" for t in b["fe"]) if b["fe"] else "- N/A — bước không có màn (đầu ra quan sát bằng bài BE / lệnh)")
        a(f"\n### 7. Expected artifacts\n\n{b['art']}.\n")
        a(f"### 8. Exit criteria\n\n- {b['exit']}\n- regression: `python -m pytest` toàn bộ xanh · `kiem_tai_lieu` · `lint-imports` · `soi_bang_tuyen` (nếu thêm tuyến) · `quet_pii_repo` 0\n"
          "- R1 + R2 cuối ĐẠT (0 CHẶN · 0 NÊN SỬA) trước khi gộp — điều kiện gộp, ⛔ điều kiện hoàn tất mã\n")
        a("### Substep 1 — Test cases và handoff cho một thay đổi nhỏ\n")
        a(f"1. **Test cases:** {', '.join(t.split(' · ')[0] for t in b['be'] + b['fe'])} — phủ đủ exit criteria trên.")
        a(f"2. **Implementation:** thay đổi tối thiểu trong tệp sở hữu ({', '.join(f'`{f}`' for f in b['files'])}); ⛔ chạm tệp của bước khác cùng wave.")
        a("3. **How to run tests:** `export PG_DSN='postgresql://fls:fls@localhost:5433/fls'` · `python -m pytest <tệp bài>` (⛔ thêm `-q`) · cổng đầy đủ theo `CLAUDE.md` trước BG; lệnh Playwright cần xác minh ở S0 của container.")
        a(f"4. **Known limitations:** {b['ngoai']}; mô hình/Job/phiên giả trong test.")
        a("5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.3; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.\n")
        a("### Substep 2 — Hợp đồng strict TDD của bước này\n")
        a(f"Gắn với Step {n} · {b['id']} và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → "
          "cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.\n")
    a("## 4. Phần cuối kế hoạch\n")
    a("- **Tích hợp cuối:** I1 đi trọn UF-3.1 → 3.16 + các nhánh lỗi (cột cấm · job LỖI · sửa sau ký · khuôn mới chờ duyệt · tiêu đề đổi ĐỎ · Σ lệch ĐỎ · lô thiếu ⇒ Bổ sung tệp); phủ AC12–AC20 · AC23 · AC24 · AC26–AC29 · AC31–AC35 bằng bài. "
      "AC21 · AC22 · **AC30** (độ đúng đề xuất ánh xạ trên khuôn giữ riêng) đo bằng **vòng thật do chủ chạy** (A2 `--that` · một ngày thật trên staging · AX10 `--that`) — biên còn mô phỏng: mô hình, Cloud Run Job, IAP.")
    a("- **Biên mô phỏng:** mô hình GIẢ · Job giả · header IAP giả · fixture tổng hợp (⛔ giá trị thật). **Chưa đo được:** phủ 7 dạng ngày / 4 dạng số trên các tab `R |` bóc ngày bằng công thức · tách tab `*(-1)` thành SD-2/3/4 · ngưỡng S — đều đo bằng SA ở AX0 · AX5, ⛔ chờ chủ · `H1350.Payroll` (AP §4.5.5.5).")
    a("- **Rủi ro còn lại (nói thẳng):** Σ chứng minh MÃ áp đúng quy tắc đã duyệt, ⛔ chứng minh quy tắc ĐÚNG — một hoán vế sai nhưng áp nhất quán vẫn khớp Σ; vòng này ⛔ tệp thứ 5 nên ⛔ có DIF CCR đứng sau. Chốt cuối của dấu là NGƯỜI duyệt (tick riêng từng quy tắc + 3 dòng mẫu).")
    a("- **Chặn bởi chủ:** v3.2.3 ⛔ còn câu mở (Q4 chốt A 30/11); chờ chủ **ký khai PLT** → phần PLT của AX11 (AX0 · AX10 không còn chặn chờ tiêu đề); C1 → A2 · G1 · C4 → Q1 → K1 · C5 → P1 · C7 → O2a — mọi câu có khuyến nghị (AP §4.5.5.4–5).")
    a("- **Vòng học (sau I1, QĐ-ITL-153):** VH1 lịch sử chỉ-thêm → VH2 truy hồi làm bằng chứng · VH3 chấm tách theo thời gian → LN2 vòng test; LN1 **blocked** chờ bộ luật nối. Rủi ro recall A2.04 (0–0,033) chủ CHẤP NHẬN ⇒ ⛔ bước sửa recall trên găng.")
    a("- **Chặn bởi gộp nhánh ngoài ISP:** WO-383 · WO-387 → J1 · WO-379 → A1 · WO-375 → A2.")
    a("- ⛔ Chưa chạy bước nào. Xin xác nhận breakdown trước khi orchestrator phát WO đầu (AX1 hoặc N0).")
    return "\n".join(o) + "\n"


def main() -> int:
    k = kiem()
    s = md(k)
    RA.write_text(s, encoding="utf-8")
    print(f"✅ {len(B)} bước ({len(B) - len(NEW)} cũ + {len(NEW)} mới) · wave {max(k['wave'].values())} · găng {' → '.join(k['gang'])} (Σ {k['dai'][k['gang'][-1]]} h) · "
          f"AX15 dài {k['dai']['AX15']} h · ghi {RA.relative_to(GOC)} ({len(s):,} byte)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
