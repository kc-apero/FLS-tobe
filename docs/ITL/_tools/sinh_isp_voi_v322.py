#!/usr/bin/env python3
"""Sinh ISP Voi FLS v3.2.2 — cùng số với AP v3.2.2 (quyết định chủ C1–C8 + vòng học sau I1); ISP v3.2.1 đóng băng; gốc v3.2.0 (apr-build-ap §A.30), khuôn build-isp (8 trường + 2 substep mỗi bước).

ĐỎ *(Đ5 — ⛔ ghi tệp)* khi: bước thiếu trường · phụ thuộc trỏ vào bước không có · DAG có chu trình · ước lượng trần > 4h ·
AP ghim sai sha256 · một tệp sở hữu bởi hai bước cùng wave · thứ tự găng khai ≠ đường dài nhất máy tính.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
AP = GOC / "docs/ITL/02_BA/Artifacts/AP_FLS-Voi_v3.2.2_Quyet-chu-Vong-hoc_2026-11-30.html"
RA = GOC / "docs/ITL/02_BA/Artifacts/IncrementalStepPlan-FLS-Voi_v3.2.2.md"
NGAY = "2026-11-30"

# (id, tên, làn, phụ thuộc, (h_min, h_max), AP §, AC, goal, scope_gồm, scope_ngoài, khái niệm mới, components, preconditions,
#  tests_be, tests_fe, artifacts, exit, owner_files)
B = [
    dict(id="R0", ten="G0 tay: tháng 9 từ đúng 4 CSV RI → agent → ITL adjust + CCR tháng (= WO-395 · chủ chạy · Sonnet 5.5 + Opus 5.5)", lan="DATA", dep=[], h=(3, 4), ap="§4.5.2.1 · §4.5.4.3–4 · AP32_luong_co_ban.md §1–§4", ac="AC23 · AC21 (một tháng)",
         goal="`tools/xuat_ri_csv.py` xuất 4 CSV (bank · FPS · H1000 · PLT) đúng lược đồ `AP32_luong_co_ban.md` §1; `tools/chay_ri_thang.py --thang 2026-09` chạy chuỗi agent CÁCH LY (chỉ 4 CSV + config ≤ tháng) ra `ITL_ADJUST_2026-09.csv` + `CCR_2026-09.csv` theo khuôn §2 để chủ so tay với kế toán.",
         gom="phiếu WO-395 (orchestrator 30/11, nhánh `isp/RI9`); **chủ tự chuẩn bị 4 tệp và tự chạy**, vòng test 2 mô hình Sonnet 5.5 · Opus 5.5 (chủ 30/11) — ISP chỉ ghi nó làm gốc đường găng: lược đồ + khuôn đầu ra mà N0 · T1 · O1 · O2a dùng lại", ngoai="màn · ký · lô trong kho (các bước sau)", moi="cách ly đầu vào chống overfit (AC23)",
         comp="DATA: `tools/xuat_ri_csv.py` · `tools/chay_ri_thang.py` (sở hữu bởi WO-395, ⛔ bước khác chạm). FE: N/A (G0 bằng lệnh).", pre="WO-395 đã phát · SA chỉ-đọc ở máy chủ chạy",
         be=["R0-1 · 4 CSV xuất có tiêu đề = §1 (đếm cột có tên)", "R0-2 · chạy trong thư mục rỗng chỉ có 4 CSV + kho config ⇒ chạy được; tệp mở ngoài danh sách = 0 (AC23)", "R0-3 · đầu ra đúng khuôn §2 (A–R + S–AT · CCR có hàng DIF hoặc 'chưa đo')", "R0-4 · so đáp án ở tiến trình riêng, sau khi đầu ra đã ghi"],
         fe=[], art="2 công cụ + 2 tệp đầu ra tháng 9 (ngoài repo — giá trị thật)", exit="theo BG/KQ của WO-395; ISP này chỉ dùng hợp đồng lược đồ + khuôn đã chứng minh",
         files=["tools/xuat_ri_csv.py", "tools/chay_ri_thang.py"]),
    dict(id="N0", ten="Bộ tệp CSV mẫu bốn họ + tám tệp cài lỗi (⛔ giá trị thật)", lan="DATA", dep=["R0"], h=(2, 3), ap="§4.5.2.1 · §4.5.2.3", ac="AC13 · AC14 · AC18",
         goal="`tests/fixture/csv_lo/` có 4 tệp hợp lệ (bank L1 38 cột · bank dạng 7 · PM 28 · H1000 37) + 1 tệp PLT 30 cột + 8 tệp cài lỗi (mỗi luật T1–T8 một), tiêu đề đúng chữ đo 30/11, giá trị TỔNG HỢP; một bài canh đếm tiêu đề khớp bản khai.",
         gom="sinh tệp bằng script từ bản khai tiêu đề (AP §4.5.2.1) + giá trị giả tất định; bản khai vân tay tiêu đề `fls/nap_csv/khai_ho.py` (dữ liệu, ⛔ logic)", ngoai="đọc Sheets (đã đo ở AP) · giá trị thật (CẤM)", moi="không có — chỉ fixture",
         comp="DATA: `tests/fixture/csv_lo/*` · `tools/sinh_csv_mau.py` · `fls/nap_csv/khai_ho.py`. FE/BE: N/A (fixture).", pre="AP v3.2.2 §4.5.2.1 (tên cột đo) · `quet_pii_repo` chạy được",
         be=["N0-1 · mỗi tệp hợp lệ: số cột có tên = bản khai (L1 36/38 · dạng 7 7/7 · PM 28/28 · H1000 37/37 · PLT 30/30) — pytest, đỏ trước vì chưa có tệp", "N0-2 · 8 tệp lỗi, mỗi tệp đúng một khiếm khuyết khai trong tên tệp — pytest", "N0-3 · `quet_pii_repo` = 0 trên thư mục fixture"],
         fe=[], art="16 tệp fixture + bản khai họ + script sinh lại tất định", exit="N0-1…3 xanh; sinh lại 2 lần ⇒ cùng sha256",
         files=["tests/fixture/csv_lo/", "tools/sinh_csv_mau.py", "fls/nap_csv/khai_ho.py"]),
    dict(id="T1", ten="Soát CSV thuần T1–T8 (⛔ kho)", lan="BE", dep=["N0"], h=(3, 4), ap="§4.5.2.3", ac="AC14 · AC18",
         goal="`soat_tep(bytes) → BaoCaoSoat` trả họ nhận ra + danh sách (luật, họ, số dòng/cột) đúng cho 4 tệp hợp lệ (0 ĐỎ) và 8 tệp lỗi (đúng 1 luật mỗi tệp).",
         gom="tìm hàng tiêu đề trong 10 hàng đầu bằng vân tay · nhận họ TẤT ĐỊNH (đường 1 của A1 — tệp mơ hồ đánh dấu `can_A1`, xem T1b) · bỏ cột `PM_COT_RIENG_TU` (thêm `Email cấp quản lý/ liên quan PI` — C8 chủ chốt 30/11) TRƯỚC khi đọc giá trị · kiểu/kỳ/trùng trong tệp · trần kích thước", ngoai="trùng với kho (T2) · ghi ảnh", moi="đọc CSV tải lên (một khái niệm)",
         comp="BE: `fls/nap_csv/soat.py` (thuần, ⛔ import `fls.db`). DB/FE: N/A.", pre="N0 done",
         be=["T1-1 · 4 tệp hợp lệ ⇒ 0 ĐỎ, họ đúng", "T1-2 · 8 tệp lỗi ⇒ mỗi tệp đúng luật khai (T1 0 họ / ≥2 họ · T2 cột cấm · … · T8 thiếu FPS)", "T1-3 · cột `Email Address` + `Email cấp quản lý/ liên quan PI`: giá trị ⛔ xuất hiện ở bất kỳ trường nào của BaoCaoSoat (bài canh chuỗi)", "T1-4 · hàng tiêu đề ở hàng 3 (L1) và hàng 7 (PLT) đều tìm ra; ⛔ tìm thấy ⇒ ĐỎ T1 (Đ5)"],
         fe=[], art="module thuần + 4 nhóm bài", exit="T1-1…4 xanh; cổng được chứng minh ĐỎ: xoá luật T2 ⇒ T1-3 đỏ, trả nguyên",
         files=["fls/nap_csv/soat.py", "tests/nap_csv/test_soat.py"]),
    dict(id="T1b", ten="A1 nhận họ khi vân tay mơ hồ — mô hình có lý do, kết quả lên màn (a)", lan="BE", dep=["T3"], h=(3, 4), ap="§4.5.2.2 · Figure 4.5.4.2-a · C2", ac="AC18",
         goal="Tệp T1 đánh `can_A1` (0 hoặc ≥ 2 họ khớp, hoặc họ chưa có bản khai như PLT chủ tải lần đầu) được A1 (mô hình) trả {họ, lý do một câu, độ tin}; F04 hiện cột `nhận bởi` = `A1 · mô hình ⓘ`; chủ chấp nhận ⇒ ký bản khai mới (IX.KHAI) ⇒ lần sau là vân tay.",
         gom="skill `A1_RI/05_nhan_ho.md` + gọi mô hình có trần + ghi bản khai sau khi chủ chấp nhận", ngoai="nạp (T5)", moi="mô hình trong đường nạp (chỉ khi mơ hồ)",
         comp="BE: `fls/agent/skill/A1_RI/05_nhan_ho.md` · `fls/nap_csv/nhan_ho_a1.py` · tuyến `POST /lo/xem-truoc` trả thêm `nhan_boi`.", pre="T3 done · mô hình GIẢ cho test",
         be=["T1b-1 · tệp quen ⇒ 0 lời gọi mô hình (đếm)", "T1b-2 · tệp mơ hồ + mô hình GIẢ ⇒ họ + lý do + độ tin", "T1b-3 · mô hình trả họ lạ / thiếu lý do ⇒ ĐỎ T1, ⛔ đoán", "T1b-4 · ⛔ giá trị ô trong lời gọi — chỉ tên cột + 3 dòng che"],
         fe=[], art="skill + module + bài", exit="T1b-1…4 xanh", files=["fls/agent/skill/A1_RI/05_nhan_ho.md", "fls/nap_csv/nhan_ho_a1.py", "tests/nap_csv/test_nhan_ho_a1.py"]),
    dict(id="T2", ten="Lô + ảnh chỉ-thêm có vân tay", lan="BE", dep=["T1"], h=(3, 4), ap="§4.5.2.4", ac="AC13",
         goal="`tao_lo(tep[], ky, actor)` ghi `fls_lo` + ảnh lằn `CSV-*` trong `fls_chup*`; gọi lại cùng tệp ⇒ trả lô cũ `khong_doi`, 0 dòng mới.",
         gom="di trú `0029_lo_csv.sql` (`fls_lo`: lo_id · ky · actor · trang_thai · van_tay; `fls_chup.lo_id` cột mới, null với ảnh cũ) · lằn CSV-BANK/FPS/H1000/PLT", ngoai="nạp sổ (T5) · API (T3)", moi="persistence của lô",
         comp="DB: `fls/db/migrations/0029_lo_csv.sql` · `fls/db/schema.py`. BE: `fls/repo/lo_csv.py`. FE: N/A.", pre="T1 done · PG test :5433 · quyết D3",
         be=["T2-1 · lô mới ⇒ 1 `fls_lo` + n ảnh, dòng ảnh = dòng tệp theo họ", "T2-2 · cùng vân tay ⇒ `khong_doi`, Δ dòng = 0 ở `fls_lo` · `fls_chup*`", "T2-3 · actor rỗng ⇒ lỗi có tên, 0 dòng", "T2-4 · `pg_verify` xanh; ERD/golden sinh lại"],
         fe=[], art="di trú 0029 + repo + ERD/golden sinh lại", exit="T2-1…4 xanh · `python -m fls.db.pg_migrate` xanh · `lint-imports` 11 hợp đồng",
         files=["fls/db/migrations/0029_lo_csv.sql", "fls/db/schema.py", "fls/repo/lo_csv.py", "tests/repo/test_lo_csv_pg.py"]),
    dict(id="T3", ten="API tải lô: xem trước → nạp → đọc", lan="BE", dep=["T2"], h=(3, 4), ap="§4.5.2 · UF-3.2–3.4", ac="AC13 · AC14",
         goal="`POST /lo/xem-truoc` (multipart) trả BaoCaoSoat; `POST /lo` ghi lô khi 0 ĐỎ; `GET /lo/{id}` trả họ · số dòng · trạng thái; chế độ `doc` ⇒ 403.",
         gom="3 tuyến trong `bang_tuyen.py` · actor từ token · trần kích thước trước khi đọc thân", ngoai="nạp sổ · nút chạy agent", moi="không có (dùng T1 · T2)",
         comp="BE: `fls/api/bang_tuyen.py` · `fls/api/xu_ly.py`. DB: dùng T2. FE: N/A (T4).", pre="T2 done · quyết D1 (trần multipart Cloud Run)",
         be=["T3-1 · xem trước 4 tệp ⇒ 200 + 0 ĐỎ, ⛔ ghi", "T3-2 · nạp ⇒ 201 lo_id; nạp lại ⇒ 200 `khong_doi`", "T3-3 · tệp có ĐỎ ⇒ 422 tên luật, 0 dòng", "T3-4 · chế độ `doc` ⇒ 403", "T3-5 · `soi_bang_tuyen` = số tuyến + 3"],
         fe=[], art="3 tuyến + bài API", exit="T3-1…5 xanh · `tools/soi_bang_tuyen.py` xanh",
         files=["fls/api/bang_tuyen.py", "fls/api/xu_ly.py", "tests/api/test_lo_csv.py"]),
    dict(id="T4", ten="F04 › Tải CSV — tải lô (Figure 4.5.4.2-a) + đổi tab ④ Nạp nguồn · F04", lan="FE", dep=["T3"], h=(3, 4), ap="§4.5.4.2 · Figure 4.5.4.2-a", ac="AC12 · AC18",
         goal="F04 có thẻ `Tải CSV`: kéo-thả/`Chọn tệp…` → họ nhận ra → bảng báo cáo soát → `Nạp lô` → lô # ĐÃ NẠP; ĐỎ khoá nút.",
         gom="`man_f04.js` thêm thẻ Tải CSV đúng Figure 4.5.4.2-a (vùng thả · 4 họ · bảng tệp + chip luật · dòng 🔒) + đổi nhãn tab `④ Nạp sao kê · F04` → `④ Nạp nguồn · F04`; thẻ `Đọc sheet R |` giữ nguyên", ngoai="Bước 2 Nạp (T4b) · nút Chạy agent (J2)", moi="không có",
         comp="FE: `fls/web/tep/man_f04.js` (+ `man_f04_csv.js`). BE: tuyến T3.", pre="T3 done",
         be=[], fe=["T4-1 · Playwright: thả 4 tệp mẫu ⇒ 4 hàng họ XANH", "T4-2 · thả tệp T2 ⇒ hàng luật 'cột cấm đã bỏ', ⛔ chuỗi email trên DOM", "T4-3 · ĐỎ ⇒ `Nạp lô` disabled + tên luật", "T4-4 · nạp lại ⇒ 'không đổi'", "T4-5 · thẻ cũ vẫn qua bài F04 hiện có"],
         art="thẻ mới + 5 bài headless", exit="T4-1…5 xanh · bài F04 cũ xanh",
         files=["fls/web/tep/man_f04.js", "fls/web/tep/man_f04_csv.js", "tests/web/test_f04_csv.py"]),
    dict(id="T5", ten="Nạp lô → sổ: bank (L1 · dạng 7) + FPS (PM)", lan="BE", dep=["T2"], h=(3, 4), ap="§4.5.2.4", ac="AC13",
         goal="`nap_lo(lo_id)` đưa ảnh CSV vào `fls_itl` / `fls_reject` / `fls_pm_line` qua đúng bộ đọc của `nap_that`; chạy lại ⇒ `bo_qua_trung` = số dòng, 0 dòng mới.",
         gom="bộ chuyển ảnh CSV → lưới mà `nap_that.chay_that` nhận · dạng 7 cột map vào cột 0–6 của L1", ngoai="H1000 (H1) · PLT (P1)", moi="không có (đường nạp có sẵn)",
         comp="BE: `fls/nap_csv/nap_lo.py` gọi `tools/nap_that` lõi (cần tách hàm thuần nếu đang ở tools — xác minh). DB: `fls_itl` chỉ-thêm.", pre="T2 done",
         be=["T5-1 · lô mẫu ⇒ dòng sổ = dòng canon của tệp, dòng loại có lý do", "T5-2 · chạy lại ⇒ Δ `fls_itl` = 0, `bo_qua_trung` = n", "T5-3 · `Email Address` ⛔ có ở bất kỳ bảng nào (đếm cột `information_schema` + quét giá trị mẫu)", "T5-4 · dạng 7 và dạng L1 cùng giao dịch ⇒ cùng `content_key`"],
         fe=[], art="module nạp lô + bài PG", exit="T5-1…4 xanh · `pytest` toàn bộ xanh",
         files=["fls/nap_csv/nap_lo.py", "tests/nap_csv/test_nap_lo_pg.py"]),
    dict(id="B1", ten="Luật mượn kỳ liền trước — báo, mượn bản gần nhất, cờ MƯỢN, lưu nguồn + vân tay", lan="BE", dep=["T5"], h=(3, 4), ap="§4.5.2.4 (luật mượn) · UF-3.10", ac="AC24",
         goal="`muon_ky_truoc(lo)`: họ H1000 / PLT thiếu tháng m ⇒ chọn bản gần nhất < m đã nạp (theo tháng; dữ liệu theo ngày ⇒ ngày gần nhất trước); ghi `fls_lo_muon(lo_id, ho, ky_muon, lo_nguon, van_tay)` chỉ-thêm; dòng dựng từ nó mang cờ `MUON`; ⛔ có bản trước ⇒ ĐỎ có tên, 0 đầu ra.",
         gom="bảng chỉ-thêm `fls_lo_muon` (di trú 0031b) · cờ `muon` trên dòng nạp từ bản mượn · `GET /lo/{id}` trả danh sách mượn", ngoai="màn (T4b · O3 hiện)", moi="không có (dùng ảnh + lô có sẵn)",
         comp="BE: `fls/nap_csv/muon_ky.py`. DB: `fls/db/migrations/0031b_lo_muon.sql`.", pre="T5 done",
         be=["B1-1 · fixture thiếu H1000-09, có 08 ⇒ mượn 08, dòng cờ MUON = dòng bản 08", "B1-2 · thiếu cả 08 lẫn 07, có 06 ⇒ mượn 06 (gần nhất, ⛔ 'tháng trước' cứng)", "B1-3 · chưa từng nạp H1000 ⇒ ĐỎ 'chưa từng nạp H1000', 0 dòng", "B1-4 · lịch sử lô ghi lo_nguon + van_tay; chạy lại ⇒ ⛔ nhân đôi"],
         fe=[], art="module + bảng + bài", exit="B1-1…4 xanh · pg_verify xanh", files=["fls/nap_csv/muon_ky.py", "fls/db/migrations/0031b_lo_muon.sql", "tests/nap_csv/test_muon_ky_pg.py"]),
    dict(id="J1", ten="Job chạy chuỗi A1→A4 trên một lô", lan="HẠ TẦNG", dep=["T5"], h=(3, 4), ap="§4.5.3.1", ac="AC15 · AC23",
         goal="`python -m fls.agent.chuoi_lo --lo <id>` (entrypoint Job) chạy A1→A4 trên đúng lô, ghi `fls_agent_vong(lo_id, trang_thai CHO→CHAY→XONG|LOI(bước), usd)`; chạy lại ⇒ lượt mới.",
         gom="tham số `--lo` cho Job `fls-staging-chuoi` (WO-387) · cột `lo_id` trên `fls_agent_vong` (WO-383) · trần USD", ngoai="nút web (J2) · đề xuất ô (A1)", moi="async job theo lô",
         comp="BE: `fls/agent/chuoi_lo.py`. DB: di trú `0030_agent_vong_lo.sql`. HẠ TẦNG: `tools/staging/12_chay_chuoi.sh --lo`.", pre="T5 done · WO-383 + WO-387 đã gộp (ngoài ISP này) · mô hình GIẢ cho test",
         be=["J1-1 · lô mẫu + mô hình GIẢ ⇒ XONG, 4 gói", "J1-2 · A2 ném lỗi ⇒ LOI(A2), các gói trước giữ", "J1-3 · vượt trần ⇒ LOI(tran_usd)", "J1-4 · ⛔ dữ liệu đáp án trong lời gọi (đếm dấu, như WO-375 AC-4)", "J1-5 · cách ly: job chỉ đọc ảnh của lô + config hiệu lực ≤ kỳ; mở `tests/fixture/**` hoặc đáp án ⇒ ĐỎ (AC23)"],
         fe=[], art="entrypoint + di trú + script staging", exit="J1-1…4 xanh với GIẢ; chủ chạy `12_chay_chuoi.sh --lo --kiem` trên staging (ngoài phiên cloud)",
         files=["fls/agent/chuoi_lo.py", "fls/db/migrations/0030_agent_vong_lo.sql", "tools/staging/12_chay_chuoi.sh", "tests/agent/test_chuoi_lo.py"]),
    dict(id="J2", ten="Nút Chạy agent → tạo lượt + gọi Job", lan="BE", dep=["J1", "T4"], h=(2, 3), ap="§4.5.3.1 · UF-3.5", ac="AC15",
         goal="`POST /lo/{id}/chay` tạo `fls_agent_vong` CHO và gọi API Cloud Run Job (cục bộ: tiến trình con giả), trả 202 ngay; F04 hiện CHO → CHAY → XONG bằng thăm dò `GET /lo/{id}`.",
         gom="tuyến + bộ gọi Job có giao diện để thay giả · nút + thanh trạng thái F04", ngoai="F10", moi="không có (J1)",
         comp="BE: `fls/api/bang_tuyen.py` · `fls/agent/goi_job.py`. FE: `man_f04_csv.js`. HẠ TẦNG: quyền `run.jobs.runWithOverrides` (D2).", pre="J1 · T4 done",
         be=["J2-1 · ⛔ bank+FPS (T8) ⇒ 409 lý do", "J2-2 · trả 202 < 2 s với Job giả chạy 30 s", "J2-3 · chế độ `doc` ⇒ 403"], fe=["J2-4 · Playwright: bấm ⇒ thanh CHO→XONG với Job giả"],
         art="tuyến + nút", exit="J2-1…4 xanh",
         files=["fls/agent/goi_job.py", "tests/api/test_lo_chay.py"]),
    dict(id="T4b", ten="F04 › Bước 2 Nạp — tiến độ, số dòng theo họ, tệp bị từ chối, dòng riêng tư, dòng MƯỢN (Figure 4.5.4.2-b)", lan="FE", dep=["T4", "B1"], h=(2, 3), ap="§4.5.4.2 · Figure 4.5.4.2-b · UF-3.4", ac="AC13 · AC14",
         goal="Sau `Nạp lô`, F04 hiện thanh tiến độ job nạp, bảng họ × (dòng tệp · dòng ảnh · vào sổ · trùng bỏ qua · loại) + hàng Σ, thẻ tệp bị từ chối có tên luật, dòng riêng tư, và nút `Chạy agent`.",
         gom="phần Bước 2 của `man_f04_csv.js` + thăm dò `GET /lo/{id}`", ngoai="dòng thời gian agent (J3)", moi="không có",
         comp="FE: `fls/web/tep/man_f04_nap.js`. BE: `GET /lo/{id}` (T3) mở rộng số đếm theo họ (T5).", pre="T4 · T5 done",
         be=[], fe=["T4b-1 · Playwright lô mẫu ⇒ bảng 4 họ + Σ khớp số đếm API", "T4b-2 · nạp lại ⇒ dòng 'không đổi'", "T4b-3 · tệp ĐỎ ⇒ thẻ từ chối có tên luật", "T4b-4 · ⛔ chuỗi email trên DOM", "T4b-5 · lô mượn H1000-08 ⇒ hàng VÀNG 'MƯỢN' + hộp 'đang dùng H1000 tháng 08 thay tháng 09' (UF-3.10)"],
         art="phần màn + bài", exit="T4b-1…4 xanh", files=["fls/web/tep/man_f04_nap.js", "tests/web/test_f04_nap.py"]),
    dict(id="J3", ten="F04 › Bước 3 Agent chạy — dòng thời gian A1→A4, USD có nhãn nguồn, trần, ca phải-người (Figure 4.5.4.3)", lan="FE", dep=["J2"], h=(3, 4), ap="§4.5.4.3 · Figure 4.5.4.3 · UF-3.5", ac="AC15",
         goal="F04 hiện bốn hộp A1–A4 (trạng thái · thời gian · token · USD + nhãn nguồn), thanh chi phí so trần, thẻ ca phải-để-người theo dạng D · E · F · L3, nhật ký job, `Chạy lại` và `Mở Duyệt lô →` mở đúng điều kiện.",
         gom="`GET /lo/{id}/vong/{n}` (đọc `fls_agent_vong` · `fls_agent_goi`) + màn", ngoai="F10", moi="không có",
         comp="FE: `fls/web/tep/man_f04_agent.js`. BE: tuyến đọc lượt (repo WO-383 + cột lo_id J1).", pre="J2 done",
         be=["J3-1 · tuyến đọc lượt trả 4 hộp + số ca phải-người theo dạng"], fe=["J3-2 · Playwright với Job giả: CHỜ→ĐANG CHẠY→XONG", "J3-3 · LỖI(A2) ⇒ hộp đỏ + Chạy lại mở", "J3-4 · nhãn nguồn USD có ở mọi hộp mô hình"],
         art="tuyến + màn + bài", exit="J3-1…4 xanh", files=["fls/web/tep/man_f04_agent.js", "tests/web/test_f04_agent.py"]),
    dict(id="R1a", ten="Tuyến đọc kết quả lô theo khối (engine | agent | người)", lan="BE", dep=["J1"], h=(3, 4), ap="§4.5.4.4", ac="AC17",
         goal="`GET /lo/{id}/o?khoi=hd&loc=can_nguoi` trả mỗi ô: engine (giá trị, nguồn) · agent (giá trị, lý do, độ tin, lượt) · người (`fls_sua_tay`) · cờ phải-người.",
         gom="view/truy vấn ghép `fls_itl` × `fls_agent_goi` × `fls_sua_tay` theo lô", ngoai="ghi", moi="không có",
         comp="BE: `fls/repo/ket_qua_lo.py` · tuyến. DB: view `fls_o_lo` (di trú 0031) nếu cần.", pre="J1 done",
         be=["R1a-1 · ô engine đã điền ⇒ agent rỗng (agent ⛔ đè)", "R1a-2 · ô phải-người ⇒ agent rỗng + cờ", "R1a-3 · ô đề xuất thiếu lý do/độ tin/nguồn = 0 (AC17)", "R1a-4 · phân trang ổn định"],
         fe=[], art="tuyến + repo", exit="R1a-1…4 xanh · `soi_bang_tuyen` xanh",
         files=["fls/repo/ket_qua_lo.py", "tests/repo/test_ket_qua_lo_pg.py"]),
    dict(id="R1b", ten="F10 › Kết quả · sửa (chỉ đọc) — Figure 4.5.4.4-a + tab ⑦ Duyệt lô · F10", lan="FE", dep=["R1a"], h=(3, 4), ap="§4.5.4.4 · Figure 4.5.4.4-a", ac="AC12 · AC17",
         goal="F10 hiện ba cột engine · agent · người theo khối, lọc `cần người`, `ⓘ lý do`, bấm dòng mở truy ngược.",
         gom="`man_f10.js` dựng trên `man_agent.js` (WO-383) · đăng ký mã F10 ở `06_SCREEN_SPEC` (fls-ba)", ngoai="nút ghi (R2)", moi="không có",
         comp="FE: `fls/web/tep/man_f10.js`. BE: R1a.", pre="R1a done · mã F10 đăng ký",
         be=[], fe=["R1b-1 · Playwright: khối hd lô mẫu ⇒ đúng số ô cần người", "R1b-2 · ô phải-người ⛔ có nút Nhận", "R1b-3 · ⓘ hiện lý do + nguồn", "R1b-4 · phím (theo khuôn F02)"],
         art="màn + bài", exit="R1b-1…4 xanh", files=["fls/web/tep/man_f10.js", "tests/web/test_f10.py"]),
    dict(id="R2", ten="Nhận · Sửa · Bỏ từ F10 qua lớp sửa có actor", lan="BE", dep=["R1b"], h=(3, 4), ap="§4.5.4.4 · Figure 4.5.4.4-a (rail + hộp Sửa…) · UF-3.7", ac="AC16",
         goal="Ba nút ghi đúng một lời gọi `ghi_tay.py` mỗi cú (Nhận ⇒ giá trị agent `nguon=agent:<lượt>` · Sửa ⇒ giá trị người · Bỏ ⇒ nhãn từ chối, ô trống); F02 thấy cùng giá trị.",
         gom="tuyến `POST /lo/{id}/o/{itl_id}/{khoi}` + nút FE", ngoai="ký", moi="không có",
         comp="BE: tuyến gọi `fls/repo/ghi_tay.py` (⛔ sửa lõi). FE: `man_f10.js`.", pre="R1b done",
         be=["R2-1 · mỗi cú = 1 dòng `fls_adjustment` + 1 `fls_journal`", "R2-2 · 0 UPDATE/DELETE trên `fls_itl` (bẫy trigger test)", "R2-3 · Nhận ô phải-người ⇒ 409"], fe=["R2-4 · sửa ở F10 ⇒ F02 cùng giá trị sau tải lại"],
         art="tuyến + nút", exit="R2-1…4 xanh", files=["tests/api/test_lo_sua.py"]),
    dict(id="Q1", ten="Actor = tài khoản đăng nhập /login (một tài khoản chung — C4 chủ 30/11)", lan="BE", dep=[], h=(1, 2), ap="§4.5.4.4 · C4", ac="AC12 · AC16 · AC19",
         goal="Mọi ghi (Nhận · Sửa… · Bỏ · Ký lô · Ký kỳ · Ký bản) lấy actor từ phiên `/login` đang có (vòng này = `HondurasGesha`); chế độ `doc` ⇒ 403; F04/F10 hiện tên tài khoản góc phải.",
         gom="nối actor phiên → `ghi_tay` + bảng ký; ⛔ bảng vai", ngoai="SSO + vai `ke_toan`/`ke_toan_truong` — PROPOSED giai đoạn sau (chủ 30/11)", moi="không có",
         comp="BE: lớp phiên sẵn có (`/login`, BG-364) → `fls/api/xu_ly.py`.", pre="không",
         be=["Q1-1 · phiên HondurasGesha ⇒ actor ghi đúng tên tài khoản", "Q1-2 · chế độ doc ⇒ 403 mọi tuyến ghi", "Q1-3 · ⛔ email trong `fls_adjustment.actor` (bài canh)"],
         fe=[], art="nối actor + bài", exit="Q1-1…3 xanh", files=["tests/api/test_actor_phien.py"]),
    dict(id="K1", ten="Ký lô · Ký kỳ (BE + phân đoạn Duyệt — Figure 4.5.4.4-b)", lan="BE", dep=["R2", "Q1"], h=(3, 4), ap="§4.5.4.4 · Figure 4.5.4.4-b · UF-3.8", ac="AC19",
         goal="`Ký lô` khoá khi còn ô cần người hoặc A4 ĐỎ; sửa sau ký ⇒ lô `CHUA_KY`; `Ký kỳ` đòi mọi lô ký + ký tháng tỷ giá; người ký = tài khoản đăng nhập (C4: một tài khoản chung).",
         gom="bảng `fls_ky_lo` chỉ-thêm (vân tay tập giá trị người) · tuyến + nút F10", ngoai="đầu ra", moi="không có",
         comp="BE: `fls/repo/ky_lo.py` · tuyến. DB: di trú 0033. FE: `man_f10.js`.", pre="R2 · Q1 done",
         be=["K1-1 · còn ô cần người ⇒ 409 đếm", "K1-2 · sửa sau ký ⇒ CHUA_KY, chữ ký cũ còn", "K1-3 · Ký kỳ khi còn lô chưa ký ⇒ 409 đếm lô", "K1-4 · thiếu ký tháng FX ⇒ 409"], fe=["K1-5 · nút khoá/mở đúng trạng thái"],
         art="bảng + tuyến + nút", exit="K1-1…5 xanh", files=["fls/repo/ky_lo.py", "fls/db/migrations/0033_ky_lo.sql", "tests/repo/test_ky_lo_pg.py"]),
    dict(id="O1", ten="Xuất ITL adjust CSV khuôn ITL Ledge A–R + S:AT + cột cờ MƯỢN", lan="BE", dep=["K1", "B1"], h=(3, 4), ap="§4.5.4.5 · UF-3.9", ac="AC20",
         goal="`GET /ky/{ky}/itl-adjust.csv` (chỉ kỳ đã ký) trả khoá A–G + 28 cột 7 khối × (Classifying · Manual input · MID · Final); xuất lại ⇒ cùng sha256.",
         gom="bộ xuất thuần + tuyến + nút F10", ngoai="ghi Sheets (QĐ-ITL-34)", moi="không có",
         comp="BE: `fls/xuat/itl_adjust.py`. FE: nút.", pre="K1 done",
         be=["O1-1 · kỳ chưa ký ⇒ 409", "O1-2 · tiêu đề = khuôn `ITL Ledge` hàng 7–8 (bản khai)", "O1-3 · trên tháng bộ thử (fixture tổng hợp): mọi ô người chốt khớp", "O1-4 · tất định 2 lần", "O1-5 · dòng dựng từ bản mượn có cờ MUON; số dòng cờ = số dòng bản mượn (AC24)"],
         fe=[], art="bộ xuất", exit="O1-1…4 xanh", files=["fls/xuat/itl_adjust.py", "tests/xuat/test_itl_adjust.py"]),
    dict(id="O2a", ten="CCR tháng: ma trận Accounting theo từng ngày của tháng; EBT · EBA · DIF 'chưa đo được'", lan="BE", dep=["K1"], h=(3, 4), ap="§4.5.4.5", ac="AC20",
         goal="`ccr_thang(ky)` trả ma trận (thực thể × ngân hàng × tiền tệ × loại TK) × mỗi ngày của tháng từ sổ đã ký; vòng này ⛔ tệp thứ 5 ⇒ hàng EBT · EBA · DIF = `chua_do_duoc` ở mọi ô (⛔ 0); có tệp `2. CCR` (lựa chọn sau) ⇒ DIF.",
         gom="tính từ sổ đã ký; khung sẵn cho tệp thứ 5", ngoai="bản ký (O2b) · tệp thứ 5 (chủ: vòng sau)", moi="không có",
         comp="BE: `fls/bao_cao/ccr_thang.py`.", pre="K1 done",
         be=["O2a-1 · fixture tháng 30 ngày ⇒ 30 cột, Accounting = đầu kỳ + Σ Nợ − Σ Có từng ngày", "O2a-2 · ⛔ Treasury ⇒ 100 % ô EBT/EBA/DIF 'chua_do_duoc', 0 ô số 0 (Đ5)", "O2a-3 · (khung tệp 5) cài lệch 1.001 ⇒ ĐỎ có tên TK · ngày"],
         fe=[], art="module + bài", exit="O2a-1…3 xanh", files=["fls/bao_cao/ccr_thang.py", "tests/bao_cao/test_ccr_thang.py"]),
    dict(id="O2b", ten="IX.CCR bản ký theo tháng + nút F10", lan="BE", dep=["O2a"], h=(2, 3), ap="§4.5.4.5", ac="AC20",
         goal="`POST /report/ccr/{ky}/sign` dùng cơ chế `ban_ky` (BANG=`IX.CCR`, theo tháng): ký lại ⇒ 409, ⛔ bản ⇒ 404; bản ký ghi danh sách mượn (họ · kỳ · vân tay); F10 `CCR tháng` tải + `Ký bản`.",
         gom="tái dùng `fls/cau_hinh/ban_ky.py` với bảng mới", ngoai="PDF", moi="không có",
         comp="BE: `fls/cau_hinh/ban_ky.py` (thêm hằng bảng) · tuyến. FE: nút.", pre="O2a done",
         be=["O2b-1 · 409 / 404 như IX.TMP", "O2b-2 · người ký = tài khoản phiên (Q1)", "O2b-4 · bản ký chứa danh sách mượn khi có"], fe=["O2b-3 · nút Ký bản mở khi kỳ đã ký"],
         art="tuyến + nút", exit="O2b-1…3 xanh", files=["tests/api/test_ccr_ky.py"]),
    dict(id="O3", ten="F10 › Đầu ra — xem khuôn R:AT + cờ MƯỢN + CCR tháng + nút tải/ký (Figure 4.5.4.5)", lan="FE", dep=["O1", "O2b"], h=(3, 4), ap="§4.5.4.5 · Figure 4.5.4.5 · UF-3.9", ac="AC20",
         goal="Phân đoạn `Đầu ra` hiện xem trước ITL adjust đúng khuôn (A–R + S:AT, cột nguồn Final) + `Tải ITL adjust`; ma trận CCR tháng một cột mỗi ngày, hàng EBT · EBA · DIF `chưa đo được` + `CCR tháng` + `Ký bản`; thẻ VÀNG dữ liệu mượn.",
         gom="phân đoạn Đầu ra trong `man_f10.js`", ngoai="PDF", moi="không có",
         comp="FE: `fls/web/tep/man_f10_dau_ra.js`. BE: O1 · O2a · O2b.", pre="O1 · O2b done",
         be=[], fe=["O3-1 · kỳ chưa ký ⇒ hai thẻ 'chờ Ký kỳ', nút khoá", "O3-2 · lô có mượn ⇒ cột cờ MƯỢN + thẻ VÀNG kê họ · kỳ · số dòng", "O3-3 · ⛔ tệp thứ 5 ⇒ 'chưa đo được' ở EBT/EBA/DIF, ⛔ 0", "O3-4 · CCR tháng đủ cột ngày của tháng"],
         art="phân đoạn + bài", exit="O3-1…4 xanh", files=["fls/web/tep/man_f10_dau_ra.js", "tests/web/test_f10_dau_ra.py"]),
    dict(id="H1", ten="Adapter H1000 qua bộ đọc L1 (bỏ ID Payee)", lan="DATA", dep=["T5"], h=(3, 4), ap="§4.5.2.4 · §4.5 PR.HR", ac="AC13",
         goal="Tệp H1000 (NIS · PIT) nạp vào sổ qua bộ đọc L1 với bản khai bỏ cột 24; Σ Có = Σ Nợ mỗi đợt; tháng trùng · thiếu = 0 trên fixture.",
         gom="bản khai H1000 + kiểm đợt (5 pháp nhân × 5 loại)", ngoai="báo cáo HR (Q3: ngoài GĐ1)", moi="không có",
         comp="BE: `fls/nap_csv/nap_lo.py` (nhánh H1000) · `khai_ho.py`.", pre="T5 done",
         be=["H1-1 · fixture NIS + PIT ⇒ dòng sổ = dòng tệp", "H1-2 · cài lệch Σ Có ≠ Σ Nợ một đợt ⇒ ĐỎ tên đợt", "H1-3 · cột 0–23 trùng L1 ⇒ cùng hàm đọc (bài canh ⛔ chép luật)"],
         fe=[], art="nhánh nạp + bài", exit="H1-1…3 xanh", files=["tests/nap_csv/test_nap_h1000_pg.py"]),
    dict(id="P1", ten="PLT: nạp tệp PLT chủ tải (C5 chủ 30/11) — họ do A1 nhận lần đầu, bản khai chủ ký", lan="BE", dep=["T1b", "T5"], h=(3, 4), ap="§4.5.2.4 · C5", ac="AC13",
         goal="Tệp PLT chủ tải (⛔ MID 3) được A1 nhận họ lần đầu, chủ ký bản khai ⇒ nạp vào sổ theo loại · vendor · ngày + Combine Code; Σ tiền theo loại × tháng = Σ tệp; chủ chịu trách nhiệm tệp là số thô (ghi ở lô).",
         gom="adapter PLT từ bản khai đã ký + kiểm Σ", ngoai="phân bổ AL.PLT (ISP 3.1.2)", moi="không có",
         comp="BE: `fls/nap_csv/nap_lo.py` (nhánh PLT) · `khai_ho.py`.", pre="T1b · T5 done · tệp PLT mẫu của chủ (tên cột) để khai fixture",
         be=["P1-1 · fixture PLT (tên cột theo tệp chủ) ⇒ dòng sổ = dòng tệp", "P1-2 · Σ tiền loại × tháng = Σ tệp", "P1-3 · tệp có tiêu đề MID 3 (đã phân bổ) ⇒ VÀNG 'số đã phân bổ — vòng tròn' (⛔ nạp im lặng)"], fe=[],
         art="adapter + bài", exit="P1-1…3 xanh", files=["tests/nap_csv/test_nap_plt_pg.py"]),
    dict(id="A1", ten="A3 đề xuất ô hd · cdt1 · pay_type có lý do · độ tin · nguồn", lan="BE", dep=["J1"], h=(3, 4), ap="§4.5.3.2 · §4.5.3.3", ac="AC17 · AC21",
         goal="Skill A3 mới trả cho mỗi ô engine trống (3 khối) {giá trị, lý do một câu, độ tin ∈ {cao, vừa, thấp}, nguồn[]}; A4 loại đề xuất trên ô engine đã điền hoặc ca phải-người (WO-379).",
         gom="`fls/agent/skill/A3_SI_ITL/05_de_xuat_o.md` + bộ kiểm khuôn đầu ra + A4 phép soát mới", ngoai="svc_start/end (đợt 2) · id_payee · invoice", moi="đầu ra đề xuất của mô hình",
         comp="BE: `fls/agent/skill/A3_SI_ITL/` · `fls/agent/cong_skill.py` · A4.", pre="J1 done · WO-379 đã gộp",
         be=["A1-1 · mô hình GIẢ 'đề xuất mọi ô' ⇒ ô engine đã điền / phải-người: 0 đề xuất lọt", "A1-2 · đề xuất thiếu trường ⇒ A4 ĐỎ", "A1-3 · ⛔ đáp án trong lời gọi (0 dấu)"],
         fe=[], art="skill + cổng", exit="A1-1…3 xanh với GIẢ", files=["fls/agent/skill/A3_SI_ITL/05_de_xuat_o.md", "tests/agent/test_de_xuat_o.py"]),
    dict(id="A2", ten="Đo đề xuất trên bộ tháng (độ đúng · độ phủ theo khối)", lan="DATA", dep=["A1"], h=(3, 4), ap="§4.5.3.2 · AC21", ac="AC21",
         goal="`chay_thang_voi.py --de-xuat --mo-hinh {sonnet-5.5,opus-5.5}` in theo tháng × khối × mô hình: đề xuất / ô trống · khớp / đề xuất · ca phải-người bị nối; `mong` X_p 95 % · X_c 50 % (chủ 30/11), ĐỎ khi khác. Fleet eval 5 vòng = PROPOSED giai đoạn sau.",
         gom="mở rộng report WO-375 (nhánh `isp/THANG` phải gộp trước)", ngoai="chạy thật (chủ chạy `--that`)", moi="không có",
         comp="DATA: `tools/chay_thang_voi.py` · `docs/ITL/06_Agent/thang/`.", pre="A1 done · WO-375 gộp (bộ thử bỏ 2024-10..12 — chủ 30/11)",
         be=["A2-1 · mô hình GIẢ 'đúng hết' ⇒ X đạt; 'sai hết' ⇒ ĐỎ (chứng minh cổng)", "A2-2 · mẫu số = số ô engine trống, ≠ 0 (Đ3)"],
         fe=[], art="report đề xuất", exit="A2-1…2 xanh; số thật do chủ chạy", files=["tools/chay_thang_voi.py", "tests/tools/test_chay_thang_de_xuat.py"]),
    dict(id="G1", ten="Bật G1 trên staging + nhãn Nhận/Sửa/Bỏ vào phép đo", lan="BE", dep=["A2", "R2"], h=(2, 3), ap="§4.5.3.4 · C6", ac="AC21",
         goal="Cờ cấu hình `muc_g=G1` bật đề xuất trên F10; báo cáo tuần đếm Nhận/Sửa/Bỏ theo khối = độ đúng thật.",
         gom="cờ + truy vấn đếm nhãn", ngoai="G2", moi="không có",
         comp="BE: cờ cấu hình · `fls/repo/ket_qua_lo.py`.", pre="A2 · R2 done · C6",
         be=["G1-1 · cờ tắt ⇒ cột agent ẩn, ⛔ gọi mô hình", "G1-2 · đếm nhãn khớp số dòng `fls_adjustment` nguon=agent"], fe=[],
         art="cờ + báo cáo", exit="G1-1…2 xanh", files=["tests/repo/test_muc_g.py"]),
    dict(id="NF1", ten="Cổng NFR: xử lý dữ liệu một ngày ≤ 5 phút (chủ 30/11) — đo, in theo bước + mô hình", lan="DATA", dep=["J3", "B1"], h=(2, 3), ap="AC22 · §4.5.4.3", ac="AC22",
         goal="`tools/do_thoi_gian_lo.py --lo <id>` in thời gian nạp + A1 + A2 + A3 + A4 của một lô MỘT NGÀY, theo mô hình; `mong` tổng ≤ 300 s, khác ⇒ ĐỎ nêu bước chậm nhất; dữ liệu từ `fls_agent_vong` (đồng hồ của lượt), ⛔ đồng hồ tay.",
         gom="công cụ đo + bài canh với Job/mô hình GIẢ có độ trễ cài sẵn", ngoai="tối ưu (bước khác nếu ĐỎ)", moi="không có",
         comp="DATA: `tools/do_thoi_gian_lo.py`.", pre="J3 · B1 done; số thật do chủ chạy trên staging",
         be=["NF1-1 · mô hình GIẢ trễ 10 s/bước ⇒ tổng đúng, XANH", "NF1-2 · cài trễ 400 s ở A3 ⇒ ĐỎ 'A3 chậm nhất' (chứng minh cổng)", "NF1-3 · lô ⛔ có lượt ⇒ ĐỎ 'chưa đo được', ⛔ 0"],
         fe=[], art="công cụ + bài", exit="NF1-1…3 xanh; số thật ghi vào BG khi chủ chạy", files=["tools/do_thoi_gian_lo.py", "tests/tools/test_do_thoi_gian_lo.py"]),
    dict(id="I1", ten="Tích hợp cuối UF-3.1 → 3.9 trên kho test", lan="BE", dep=["T4b", "J3", "K1", "O3", "H1", "P1", "G1", "NF1"], h=(3, 4), ap="§4.5.5 · AC12–AC24", ac="AC12–AC20 · AC23 · AC24",
         goal="Một bài Playwright + PG đi trọn UF-3.1→3.9 với fixture tổng hợp và Job/mô hình GIẢ, kèm ba nhánh lỗi: tệp có cột cấm · job LỖI rồi chạy lại · sửa sau ký.",
         gom="bài xuyên suốt + bảng phủ AC", ngoai="mô hình thật · Cloud Run thật (chủ chạy staging)", moi="không có",
         comp="Test: `tests/nghiem_thu/` là của fls-test ⇒ bài đặt ở `tests/tich_hop/test_uf3.py`.", pre="mọi bước phụ thuộc done",
         be=["I1-1 · UF-3 trọn ⇒ CSV ITL adjust + CCR tháng đã ký", "I1-2 · cột cấm ⇒ dừng ở 3.3", "I1-3 · LỖI → chạy lại ⇒ 1 lượt XONG, đề xuất ⛔ nhân đôi", "I1-4 · sửa sau ký ⇒ CHUA_KY, đầu ra khoá", "I1-7 · lô thiếu H1000 ⇒ mượn kỳ trước, đầu ra có cờ MƯỢN (UF-3.10)", "I1-6 · cách ly: chạy UF-3 trong thư mục không có `tests/fixture/` ⇒ vẫn xanh (AC23)"],
         fe=["I1-5 · ảnh màn F04/F10 mỗi trạng thái (deviceScaleFactor 1)"], art="bài tích hợp + bảng AC → bài", exit="I1-1…5 xanh · cổng CLAUDE.md đủ",
         files=["tests/tich_hop/test_uf3.py"]),
    dict(id="VH1", ten="Lịch sử nối chỉ-thêm `fls_hoc_noi` — mỗi cú Nhận/Sửa/Bỏ thành một ca học có vân tay lô", lan="BE", dep=["I1"], h=(3, 4), ap="§4.5.3.5 (a)", ac="AC25",
         goal="Mỗi lần `ghi_tay` ghi từ F10 ⇒ thêm một dòng `fls_hoc_noi(adjustment_id, lo_id, van_tay_lo, khoa_ca, khoi, gia_tri_chot, ly_do, luc)` chỉ-thêm; sửa lại ⇒ dòng mới; ⛔ ghi `fls_itl` (INV-I08).",
         gom="di trú bảng chỉ-thêm + ghi trong cùng giao dịch với `ghi_tay`", ngoai="agent đọc (VH2) · chấm (VH3)", moi="không có (persistence đã có)",
         comp="DB: `fls/db/migrations/0034_hoc_noi.sql`. BE: `fls/repo/hoc_noi.py` (gọi từ tuyến R2).", pre="I1 done (luồng cơ bản chạy trọn)",
         be=["VH1-1 · một cú Nhận ⇒ đúng 1 dòng hoc_noi trỏ đúng adjustment_id", "VH1-2 · sửa lại ⇒ 2 dòng, dòng cũ còn", "VH1-3 · 0 UPDATE/DELETE trên fls_hoc_noi · fls_itl (bẫy trigger)", "VH1-4 · ⛔ cột email / số tài khoản trong bảng"],
         fe=[], art="bảng + repo + bài", exit="VH1-1…4 xanh · pg_verify · ERD sinh lại", files=["fls/db/migrations/0034_hoc_noi.sql", "fls/repo/hoc_noi.py", "tests/repo/test_hoc_noi_pg.py"]),
    dict(id="VH2", ten="A2/A3 đọc K ca lịch sử cùng khoá làm bằng chứng (ZDR, trường tối thiểu, mốc cắt)", lan="BE", dep=["VH1"], h=(3, 4), ap="§4.5.3.5 (★A · c)", ac="AC17 · AC25",
         goal="Lời gọi A2.04 / A3 nhận thêm tối đa K ca `fls_hoc_noi` cùng đối tác / khoá, chỉ ca có `luc` < mốc cắt của lượt; trường gửi = khoá đối tác · nội dung rút · giá trị chốt · lý do; định tuyến OpenRouter `zdr: true`; lý do đề xuất trích ca nào đã dùng.",
         gom="bộ truy hồi + khuôn đưa vào lời gọi + trích ca trong lý do", ngoai="fine-tune (REJECTED)", moi="không có",
         comp="BE: `fls/agent/truy_hoi_hoc.py` · skill A2.04 / A3 05.", pre="VH1 done",
         be=["VH2-1 · ca có `luc` ≥ mốc cắt ⇒ ⛔ vào lời gọi", "VH2-2 · lời gọi ⛔ chứa `PM_COT_RIENG_TU` / Số tài khoản / Tên tài khoản (bài canh)", "VH2-3 · định tuyến zdr bật (bài canh cấu hình)", "VH2-4 · bar 0 giữ: mô hình GIẢ 'nối hết' ⇒ 0 phải-người · 0 L3"],
         fe=[], art="module + bài", exit="VH2-1…4 xanh", files=["fls/agent/truy_hoi_hoc.py", "tests/agent/test_truy_hoi_hoc.py"]),
    dict(id="VH3", ten="Chấm tách theo thời gian/lô + tháng giữ riêng — agent ⛔ tự chấm trên ca đã học", lan="DATA", dep=["VH1"], h=(3, 4), ap="§4.5.3.5 (b) · AC25", ac="AC25",
         goal="`fleet_eval_voi.py --theo-phien --moc-cat <ngày>` chỉ chấm lô sau mốc cắt; máy kiểm băm khoá ca lịch sử ∩ tập chấm = ∅ (khác ⇒ ĐỎ); một tháng giữ riêng khai trong cấu hình; report in mốc cắt · số ca loại · checksum skill + checksum luật nối.",
         gom="tách tập + kiểm giao + report theo phiên", ngoai="chạy thật (chủ)", moi="không có",
         comp="DATA: `tools/fleet_eval_voi.py` (nhánh isp/OR · THANG gộp trước).", pre="VH1 done · WO-375 + isp/OR gộp",
         be=["VH3-1 · cài 1 ca lịch sử vào tập chấm ⇒ ĐỎ 'giao ≠ ∅' (chứng minh cổng)", "VH3-2 · tháng giữ riêng ⛔ xuất hiện ở lịch sử", "VH3-3 · report thiếu checksum ⇒ ĐỎ"],
         fe=[], art="cổng chấm + report", exit="VH3-1…3 xanh", files=["tests/tools/test_cham_theo_phien.py"]),
    dict(id="LN1", ten="Bộ luật nối của chủ vào skill A2 — version + checksum (CHỜ TỆP CỦA CHỦ)", lan="DATA", dep=["I1"], h=(2, 3), ap="§4.5.3.5 (bộ luật nối — PROPOSED)", ac="AC25",
         goal="Tệp luật nối chủ gửi được đặt ở `fls/agent/skill/A2_PR_MAP/06_luat_noi_chu.md` (hoặc bảng IX nếu dạng bảng) có version; checksum in trên report eval; luật ⛔ nới chặn tất định WO-379 (bài canh).",
         gom="đặt tệp + checksum + bài canh 'luật ⛔ mở ca phải-người'", ngoai="viết luật thay chủ", moi="không có",
         comp="DATA: skill A2 + `fls/agent/cong_skill.py` (checksum).", pre="**BLOCKED — chờ chủ gửi bộ luật nối** (chủ 30/11: “Tôi sẽ chuẩn bị thêm 1 bộ rules nối cho agents và gửi lại”)",
         be=["LN1-1 · checksum tệp luật xuất hiện trên report", "LN1-2 · luật cố mở ca dạng D/E/F/L3 ⇒ chặn tất định vẫn thắng (0 bị nối)"],
         fe=[], art="skill luật + bài", exit="LN1-1…2 xanh", files=["fls/agent/skill/A2_PR_MAP/06_luat_noi_chu.md", "tests/agent/test_luat_noi_chu.py"]),
    dict(id="LN2", ten="Vòng test sau luật nối + lịch sử: recall / nối sai / phải-người theo phiên, 2 mô hình", lan="DATA", dep=["LN1", "VH2", "VH3"], h=(2, 3), ap="§4.5.3.3 (rủi ro ACCEPTED) · §4.5.3.5", ac="AC21 · AC25",
         goal="Chủ chạy vòng test Sonnet 5.5 · Opus 5.5 trên tập giữ riêng: in recall phải-nối so với mốc 0,45–0,48 (trước WO-379) và 0,0–0,033 (sau), giữ bar 0; ⛔ đặt ngưỡng recall thay chủ — báo số để chủ quyết.",
         gom="lệnh chạy + trang report", ngoai="fleet eval 5 vòng (PROPOSED)", moi="không có",
         comp="DATA: `tools/fleet_eval_voi.py --theo-phien` · `docs/ITL/05_FleetEval/vong/`.", pre="LN1 · VH2 · VH3 done",
         be=["LN2-1 · report có 4 ô (2 mô hình × 2 bể) + mốc trước/sau", "LN2-2 · bar 0 ĐỎ nếu > 0 (chứng minh bằng mô hình GIẢ)"],
         fe=[], art="report vòng test", exit="LN2-1…2 xanh; số thật do chủ chạy", files=["docs/ITL/05_FleetEval/vong/"]),
]
GANG_KHAI = ["R0", "N0", "T1", "T2", "T5", "J1", "R1a", "R1b", "R2", "K1", "O2a", "O2b", "O3", "I1"]
GANG_DICH = "I1"   # găng = luồng cơ bản (chủ 30/11: vòng học đi SAU I1, ⛔ trên đường găng)
TRUONG = ("id", "ten", "lan", "dep", "h", "ap", "ac", "goal", "gom", "ngoai", "moi", "comp", "pre", "be", "fe", "art", "exit", "files")


def kiem() -> dict:
    ids = [b["id"] for b in B]
    assert len(ids) == len(set(ids)), "id trùng"
    for b in B:
        thieu = [t for t in TRUONG if t not in b or (b[t] in ("", None) and t not in ("dep",))]
        if thieu:
            raise SystemExit(f"⛔ {b['id']} thiếu trường {thieu}")
        if not (b["be"] or b["fe"]):
            raise SystemExit(f"⛔ {b['id']} không có test")
        if b["h"][1] > 4:
            raise SystemExit(f"⛔ {b['id']} ước lượng trần {b['h'][1]}h > 4h")
        for d in b["dep"]:
            if d not in ids:
                raise SystemExit(f"⛔ {b['id']} phụ thuộc {d} không có")
    # DAG + wave + đường dài nhất (theo trần giờ)
    by = {b["id"]: b for b in B}
    wave, dai, truoc = {}, {}, {}
    tham = set()

    def w(i, ngan=()):
        if i in ngan:
            raise SystemExit(f"⛔ chu trình qua {i}")
        if i in wave:
            return wave[i]
        b = by[i]
        wave[i] = 1 + max((w(d, ngan + (i,)) for d in b["dep"]), default=0)
        if b["dep"]:
            p = max(b["dep"], key=lambda d: dai[d])
            dai[i], truoc[i] = dai[p] + b["h"][1], p
        else:
            dai[i], truoc[i] = b["h"][1], None
        return wave[i]
    for i in ids:
        w(i)
    cuoi = GANG_DICH
    gang = [cuoi]
    while truoc[gang[-1]]:
        gang.append(truoc[gang[-1]])
    gang.reverse()
    if gang != GANG_KHAI:
        raise SystemExit(f"⛔ đường găng máy tính {gang} ≠ khai {GANG_KHAI}")
    # tệp sở hữu ⛔ trùng trong cùng wave
    so_huu = {}
    for b in B:
        for f in b["files"]:
            k = (wave[b["id"]], f)
            if k in so_huu:
                raise SystemExit(f"⛔ {f} thuộc {so_huu[k]} và {b['id']} cùng wave {wave[b['id']]}")
            so_huu[k] = b["id"]
    return dict(wave=wave, dai=dai, gang=gang)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def md(k: dict) -> str:
    wave, gang = k["wave"], k["gang"]
    tong = (sum(b["h"][0] for b in B), sum(b["h"][1] for b in B))
    lan = {}
    for b in B:
        lan[b["lan"]] = lan.get(b["lan"], 0) + 1
    o = []
    a = o.append
    a("# IncrementalStepPlan-FLS-Voi v3.2.2\n")
    a(f"> **ISP v3.2.2** — cùng số với AP v3.2.2 nó thực thi (apr-build-ap §A.30). Sinh bởi "
      f"`docs/ITL/_tools/sinh_isp_voi_v32.py` ({NGAY}); bộ sinh ĐỎ khi bước thiếu trường, phụ thuộc trỏ vào bước không có, DAG có chu trình, "
      "ước lượng trần > 4h, tệp sở hữu trùng trong một wave, đường găng khai ≠ máy tính, hoặc AP ghim sai sha256.")
    a("> ⛔ **Chưa triển khai.** Bản chia bước để duyệt. ISP 3.1.2 (48 bước, HD1/HD2) **giữ nguyên hiệu lực**; v3.2 là **gia tăng**: chỉ các bước của luồng kế toán tải CSV.\n")
    a("## 1. Phần đầu kế hoạch\n")
    a("| Mục | Giá trị |\n|---|---|")
    rows = [
        ("Project", "FLS — sổ cái ITL code hoá · luồng vận hành đầu tiên của kế toán (tải CSV → nạp → 4 agent → check · sửa · duyệt → ITL adjust + CCR tháng)"),
        ("Ngày lập", NGAY),
        ("AP baseline", f"`docs/ITL/02_BA/Artifacts/{AP.name}` · v3.2.2 · sha256 `{sha(AP)}` · cây §4.5.1–§4.5.5 (26 đơn vị `review`) · §4.5.4 = 7 hình màn dự kiến · 0 lỗi ở ap-status-check · toc-tree-check · figure-section-check"),
        ("Phiên bản ISP", "3.2.2 (= AP 3.2.2). ISP 3.2.1 đóng băng (bản chủ xem cùng AP v3.2.1 `d299474`); v3.2.2 = quyết định chủ C1–C8 (T1b · B1 · NF1; Q1 · K1 · O2a · P1 viết lại) + vòng học VH1–VH3 · LN1–LN2 sau I1. Trước đó v3.2.1 = ISP 3.2.0 đóng băng (22→23 bước gốc + R0); v3.2.1 thêm 3 bước FE theo màn (T4b · J3 · O3) + bảng màn → bước §1.3. ISP 3.1.2 vẫn là kế hoạch HD1/HD2"),
        ("Chủ chốt 30/11 (C1–C8, `QĐ-ITL-152`)", "FPS = P100 một họ · đầu ra ITL adjust + **CCR tháng** · chủ tự chuẩn bị 4 tệp và tự chạy agent (trần $1,50/lô) · một lô = n tệp, **A1 nhận họ** (T1 + T1b) · **luật mượn kỳ liền trước** (B1) · vòng 1 = test 2 mô hình Sonnet 5.5 · Opus 5.5 (fleet eval sau) · 95 %/50 % · G1 · **≤ 5 phút / một ngày** (NF1) · **một tài khoản chung** HondurasGesha (Q1; SSO + vai sau) · ⛔ tệp thứ 5 ⇒ EBT/EBA/DIF chưa đo được · PLT nạp tệp chủ (P1) · bỏ 2024-10..12 · MCP sau · chuyển GCP vào tổ chức Apero trước go-live · **PR #2 vào main sau khi chủ duyệt AP/ISP v3.2.1**"),
        ("Lời chủ 30/11", "*\"kế toán đẩy file csv lên (có bank txns, FPS, PLT và H1000) -> hệ thống nạp -> đẩy cho agents xử lý -> agents trả output -> kế toán check, sửa và duyệt -> ITL adjust và daily CCR.\"*"),
        ("Project instructions", "`CLAUDE.md` (Đ1–Đ5, cổng, bẫy, riêng tư) · `docs/ITL/01_Orchestrator/10_HOP_DONG_AGENT.md` (phiếu WO/HOI·TL/BG/KQ)"),
        ("Repo / nhánh", "`kc-apero/FLS-tobe` · nhánh làm việc `claude/bold-galileo-zukpaf` (nền đo `cc2c40f`) · nhánh bước `claude/bold-galileo-zukpaf-isp/<ID>` · main ⛔"),
        ("Trạng thái hệ thống (đo 30/11)", "đang có: bước 05 nạp Sheets (L1 14.265 · PM 3.909) · 4 agent chạy qua OpenRouter (chỉ chép số engine) · F01–F04 · F08 · lớp sửa `ghi_tay.py` · ký C7/F5 · C13/F7. Chưa gộp: `isp/OR` · `isp/THANG` (WO-375) · `isp/A204` (WO-379) · `isp/KQWEB` (WO-383); WO-387 MO ⛔ mã"),
        ("Phụ thuộc ngoài ISP", "R0 = WO-395 (G0 tay tháng 9, `isp/RI9`, đang làm — gốc đường găng; lược đồ chung ở `AP32_luong_co_ban.md`) · J1 cần WO-383 + WO-387 gộp · A1 cần WO-379 gộp · A2 cần WO-375 gộp — orchestrator gộp trước khi giao các bước ấy"),
        ("Nguồn đã đọc", "AP v3.2.2 §4.5.1–§4.5.5 (gồm 7 hình §4.5.4) · `fls/web/tep/index.html` + `tokens.css` + `hinh.css` (khung) (bản này viết) + v3.1.2 §4.1 · §4.4 · §4.5 · §5.3 · ISP 3.1.2 §1 · WO-375/BG-376/KQ-377 · WO-379/BG-380 · WO-383/BG-384 · WO-387 · `fls/repo/ghi_tay.py` · `fls/repo/chup.py` · `fls/api/bang_tuyen.py` (tuyến ký) · `fls/web/tep/man_f04.js` · `06_SCREEN_SPEC.md` §7 · đo SA chỉ-đọc 30/11 (tên cột + số đếm)"),
        ("agent_count", "**4** — BE · FE · DATA · HẠ TẦNG; mỗi agent một bước đang chạy (luật ISP 3.1.2 §2.1)"),
        ("review_rounds", "**2** — R1 (KQ) quét toàn diff · R2 cuối chỉ phần đổi sau R1; gộp khi R2 ĐẠT 0 CHẶN · 0 NÊN SỬA (skill isp-gop-buoc)"),
        ("Đơn vị ước lượng", "giờ-agent; nửa ngày = 4 giờ (giả định ISP 3.1.2); ước lượng dựa trên mã đã đọc, độ tin vừa"),
        ("Tổng", f"{len(B)} bước · {tong[0]}–{tong[1]} giờ-agent · {max(wave.values())} wave (máy xếp theo phụ thuộc) · theo làn: " + " · ".join(f"{l} {n}" for l, n in sorted(lan.items()))),
        ("Đường găng", " → ".join(gang) + f" (Σ trần {k['dai'][gang[-1]]} h — tới I1 = luồng cơ bản; vòng học VH1–VH3 · LN1–LN2 đi sau I1)"),
    ]
    for r in rows:
        a(f"| {r[0]} | {r[1]} |")
    a("\n### 1.1 Phạm vi\n")
    a("| | Gồm | Ngoài (lý do) |\n|---|---|---|")
    a("| Vào | tải CSV bốn họ + soát T1–T8 + A1 nhận họ (T1 · T1b) + lô/ảnh chỉ-thêm (N0 · T2–T5) · luật mượn (B1) · H1000 qua bộ đọc L1 (H1) · PLT nạp tệp chủ (P1) | đồng bộ tự động FPS/H1000/PLT (mục tiêu kế tiếp — cùng hợp đồng lô) · sao kê thô (QĐ-ITL-109 giữ) |")
    a("| Agent | job theo lô (J1 · J2) · A3 đề xuất 3 khối hd · cdt1 · pay_type + đo (A1 · A2) · G1 (G1) | svc_start/end (đợt 2) · id_payee · invoice (⛔ agent) · G2+ |")
    a("| Người | F10 đọc · sửa (R1a · R1b · R2) · actor = tài khoản chung (Q1) · ký lô/kỳ (K1) | SSO + vai (chủ: giai đoạn sau) · maker-checker |")
    a("| Ra | ITL adjust CSV khuôn A–R + S:AT + cờ MƯỢN (O1) · CCR tháng + IX.CCR (O2a · O2b · O3) | ghi ngược Sheets (QĐ-ITL-34) · PDF · tệp thứ 5 Treasury (vòng sau) |")
    a("\n### 1.1b Màn dự kiến → bước (AP v3.2.2 §4.5.4)\n")
    a("| Màn (Figure) | UF-3 | Bước FE | Bước BE nuôi nó |\n|---|---|---|---|")
    for r in [("Bản đồ màn (4.5.4.1)", "3.1–3.9", "T4 (đổi tab ④) · R1b (thêm tab ⑦)", "—"),
              ("F04 › Tải lô (4.5.4.2-a)", "3.1–3.3 · 3.10", "T4", "T1 · T1b · T3 · B1"),
              ("F04 › Nạp (4.5.4.2-b)", "3.4 · 3.10", "T4b", "T2 · T5 · B1 · H1 · P1"),
              ("F04 › Agent chạy (4.5.4.3)", "3.5", "J2 (nút) · J3", "J1 · A1 · NF1"),
              ("F10 › Kết quả · sửa (4.5.4.4-a)", "3.6–3.7", "R1b · R2 (nút + hộp Sửa…)", "R1a · R2 · G1"),
              ("F10 › Duyệt (4.5.4.4-b)", "3.8", "K1 (phân đoạn Duyệt)", "K1 · Q1"),
              ("F10 › Đầu ra (4.5.4.5)", "3.9 · 3.10", "O3", "O1 · O2a · O2b · B1")]:
        a(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |")
    a("\n### 1.2 Câu cho Dev / Test — mỗi câu có khuyến nghị\n")
    a("| Mã | Câu | Khuyến nghị | Chặn |\n|---|---|---|---|")
    for r in [
        ("D1", "Trần thân yêu cầu Cloud Run (32 MiB HTTP/1) vs tệp L1 một tháng", "giữ T7 ≤ 20 MB/tệp; lớn hơn ⇒ tải từng tệp, cùng lô_id", "T3"),
        ("D2", "Web gọi Job thế nào", "SA của web có `roles/run.developer` thu hẹp ở job `fls-staging-chuoi` (`run.jobs.runWithOverrides`); cục bộ: bộ gọi giả cùng giao diện", "J2"),
        ("D3", "`lo_id` nằm trên `fls_chup` hay bảng nối", "cột null-được trên `fls_chup` (ảnh cũ null) — một di trú, truy ngược ảnh → lô một bước", "T2"),
        ("D4", "CSV Google xuất có BOM / dấu phân cách theo locale", "chấp nhận UTF-8 có/không BOM, chỉ dấu phẩy; khác ⇒ ĐỎ T7 kèm hướng dẫn xuất", "T1"),
        ("D5", "Fixture", "chỉ giá trị tổng hợp; tiêu đề đúng chữ đo; `quet_pii_repo` 0 (⛔ bản thô vào repo)", "N0"),
        ("D6", "`fls_adjustment.actor` hiện có hàng mang email (UAT 01/10, QĐ-ITL-150)", "từ Q1 trở đi actor = tên tài khoản phiên (vòng này HondurasGesha); ⛔ sửa hàng cũ (chỉ-thêm) — ghi lại ở BG", "Q1"),
        ("D7", "`nap_that` nằm ở `tools/` — `fls/` có được import không (`lint-imports`)", "tách lõi thuần sang `fls/nap/` trong T5 nếu hợp đồng tầng cấm; xác minh đầu bước", "T5"),
    ]:
        a(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |")
    a("\nCâu cho **chủ** C1–C8 **đã chốt 30/11** (AP v3.2.2 §4.5.1.1 · §4.5.5.4); bước chịu ảnh hưởng: C1 → A2 · NF1 · C2 → T1 · T1b · C3 → J1 · J2 · C4 → Q1 · K1 · C5 → P1 · C6 → G1 · C7 → O2a · C8 → T1.\n")
    a("## 2. Dependency và lịch thực hiện\n")
    a("### 2.1 Cạnh phụ thuộc và wave\n")
    a("```")
    for b in B:
        a(f"{' + '.join(b['dep']) or '(gốc)':>24}  →  {b['id']:<4} wave {wave[b['id']]}")
    a("```\n")
    a("### 2.2 Bảng phân công\n")
    a("| Bước | Tên | Làn (owner) | Phụ thuộc | Wave | Tệp sở hữu | Ước lượng | AP | AC | Trạng thái | Review |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for b in B:
        tt = "planned" if b["dep"] else "ready"
        if b["id"] == "R0":
            tt = "in_progress — WO-395 (isp/RI9)"
        elif b["id"] == "LN1":
            tt = "blocked — chờ chủ gửi bộ luật nối"
        elif b["id"] in ("J1", "A1", "A2"):
            tt = "blocked — chờ gộp nhánh ngoài ISP"
        # ⛔ dấu `|` trần trong ô làm vỡ bảng (CLAUDE.md · bẫy) — thoát Ở CHỖ SINH (đo: lần chạy đầu K3 ĐỎ ở hàng R1a)
        a(f"| **{b['id']}** | {b['ten'].replace('|', chr(92) + '|')} | {b['lan']} | {', '.join(b['dep']) or '—'} | {wave[b['id']]} | "
          + "<br>".join(f"`{f}`" for f in b["files"]) + f" | {b['h'][0]}–{b['h'][1]} h | {b['ap']} | {b['ac']} | {tt} | R1 · R2 |")
    a("\n## 3. Các bước\n")
    for n, b in enumerate(B):
        a(f"## Step {n} · {b['id']} — {b['ten']}\n")
        a(f"**Traceability:** AP v3.2.2 {b['ap']} · {b['ac']}.  ")
        a(f"**Estimate:** {b['h'][0]}–{b['h'][1]} giờ-agent (mã đã đọc; độ tin vừa); **Dependency:** {', '.join(b['dep']) or 'không có'}.  ")
        a(f"**Ownership:** {b['id']} · làn {b['lan']} · wave {wave[b['id']]} · tệp: " + ", ".join(f"`{f}`" for f in b["files"]) + " · review R1 + R2 (fls-test).\n")
        a(f"### 1. Step name\n\n{b['ten']}\n")
        a(f"### 2. Goal\n\n{b['goal']}\n")
        a(f"### 3. Scope\n\n- **Gồm:** {b['gom']}\n- **Ngoài:** {b['ngoai']}\n- **Khái niệm mới:** {b['moi']}\n"
          "- **Mock/static:** mô hình GIẢ + Job giả + phiên đăng nhập giả trong test; dữ liệu = fixture tổng hợp N0\n")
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
        a("5. **Approval boundary:** chỉ thực thi khi orchestrator phát WO cho bước này sau khi chủ duyệt ISP v3.2.2; câu chủ liên quan (§1.2) phải có trả lời hoặc dùng khuyến nghị đã ghi.\n")
        a("### Substep 2 — Hợp đồng strict TDD của bước này\n")
        a(f"Gắn với Step {n} · {b['id']} và các test ID ở mục 6: thiết kế test → viết test đỏ → chạy và lưu failure → mã tối thiểu → chạy lại đến xanh → "
          "cổng `CLAUDE.md` → dừng, báo BG (thay đổi · kết quả test có số · giới hạn · câu hỏi). ⛔ ghi PASS khi đang lập kế hoạch.\n")
    a("## 4. Phần cuối kế hoạch\n")
    a("- **Tích hợp cuối:** I1 đi trọn UF-3.1 → 3.9 + ba nhánh lỗi; phủ AC12–AC20 + AC23 bằng bài. AC21 (độ đúng thật) và AC22 (thời gian thật) đo bằng **vòng thật do chủ chạy** "
      "(A2 `--that` trên 3 tháng · một ngày thật trên staging) — biên còn mô phỏng trong ISP: mô hình, Cloud Run Job, IAP.")
    a("- **Biên mô phỏng:** mô hình GIẢ · Job giả · header IAP giả · fixture tổng hợp (⛔ giá trị thật).")
    a("- **Chặn bởi chủ:** C1 (X_p · X_c · T) → A2 · G1 · C4 → Q1 → K1 · C5 → P1 · C7 → O2a — mọi câu có khuyến nghị (AP §4.5.5.4).")
    a("- **Vòng học (sau I1, QĐ-ITL-153):** VH1 lịch sử chỉ-thêm → VH2 truy hồi làm bằng chứng · VH3 chấm tách theo thời gian → LN2 vòng test; LN1 **blocked** chờ bộ luật nối của chủ. Rủi ro recall A2.04 (0–0,033) chủ CHẤP NHẬN ⇒ ⛔ bước sửa recall trên găng.")
    a("- **Chặn bởi gộp nhánh ngoài ISP:** WO-383 · WO-387 → J1 · WO-379 → A1 · WO-375 → A2.")
    a("- ⛔ Chưa chạy bước nào. Xin xác nhận breakdown trước khi orchestrator phát WO đầu (N0).")
    return "\n".join(o) + "\n"


def main() -> int:
    k = kiem()
    s = md(k)
    RA.write_text(s, encoding="utf-8")
    print(f"✅ {len(B)} bước · wave {max(k['wave'].values())} · găng {' → '.join(k['gang'])} · ghi {RA.relative_to(GOC)} ({len(s):,} byte)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
