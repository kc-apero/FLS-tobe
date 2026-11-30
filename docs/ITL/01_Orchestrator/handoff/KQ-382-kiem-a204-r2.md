# KQ-382 — R2 cuối `WO-379` · A2.04 chặn tất định ca phải-để-người / L3

| | |
|---|---|
| **Thuộc** | `BG-380` §G/§H · vòng sửa sau `KQ-381` *(bản nháp 30/11 của phiên R2 tạm dừng chỉ dùng làm ghi chú — mọi số dưới đây ĐO LẠI)* |
| **Kiểm bởi** | `fls-test` · 2026-11-30 · `isp/A204` ngọn `b282514` *(mã `2323603`)* gộp thử vào nhánh làm việc `454a8e3` ⇒ cây `thu/A204` *(⛔ commit)* · cụm PG 16 cổng **5444** |
| **Phán quyết** | **ĐẠT** — **0 CHẶN · 0 NÊN SỬA · 4 GHI NHẬN mới** *(`A204-R2-01…04`, sổ `SO_PHAT_HIEN_ISP-3.1_A204.md` v0.2)*. Còn mở từ R1: `-05` *(orchestrator — gộp THANG)* · `-07` *(BA — `A204-01`)* |

> Vai KIỂM: ⛔ sửa mã · ⛔ API thật *(0 lời ra ngoài)* · ⛔ GCP. Đột biến + probe chạy ngoài repo trên bản sao `git archive`.

## 1 · `A204-R1-01` (NÊN SỬA) — ĐÓNG, có bài ĐỎ bằng đột biến
Đột biến H1 = N7 của R1 *(thêm 30 ký tự khối JSON vào lỗi nhánh mảng)* ⇒ **CẮN** đúng bài `test_R1_01_MOI_nhanh_LoiDocJson_khong_in_manh_cam_CO_trong_dau_vao[["SOTK-…]` *(1 bài đỏ · 50 xanh)*; H5·H6 *(rò 30 ký tự đầu ở nhánh `≠ 1 khối` · ở `hinh_dang_tra_loi`)* cũng CẮN. ⚠ Còn 3 nhánh mà mảnh cấm nằm ngoài cửa sổ 30 ký tự đầu — H2 khoá trùng · H3 NaN · H4 đệ quy sâu **SỐNG** *(436 bài `tests/agent` xanh; mã ĐÚNG)* ⇒ `A204-R2-03` GHI NHẬN, ⛔ NÊN SỬA: N7 nguyên bản đã bị bắt, mã đo 0 rò ở cả 10 đầu vào.

## 2 · Sáu GHI NHẬN của R1 — định tuyến
| mã | tuyến BG-380 §G | R2 soát | kết |
|---|---|---|---|
| `-02` khoá trùng · NaN | Dev sửa | K2·K3 CẮN; **J1·J2 SỐNG** — đường quét khối ⛔ có bài | đúng tuyến; hở bài canh ⇒ `A204-R2-04` |
| `-03` `RecursionError` | Dev sửa | K1 CẮN | đúng |
| `-04` đầu ra ngoài lô | Dev sửa | G8·G9 CẮN | đúng |
| `-05` lượt tháng GIẢ | orchestrator, sau gộp THANG | `tools/chay_thang_voi.py` ⛔ tồn tại trên cây gộp thử | đúng — vẫn MỞ |
| `-06` K1 `…_OR.md` | fls-test | cây gộp thử: `kiem_tai_lieu` K1–K6 OK *(572 tệp · 3.284 bảng)* | **HẾT** |
| `-07` vùng giá trị A2.04 | BA = `A204-01` | ⛔ đổi | đúng — MỞ (BA) |

## 3 · Đột biến — 24 phép · **19 CẮN · 5 SỐNG**
- **Khối chặn tất định 13/13 CẮN** *(G1 D lọt · G2 E lọt · G3 F lọt · G4 L3 lọt · G5 D rơi nhánh · G6 L3 rơi nhánh · G7 `hop` giữ đầu ra mô hình cho ca chặn · G8 `cho` bỏ ca chặn ⇒ ⛔ đếm · G9 giữ đầu ra ngoài lô · G10 gửi cả ca chặn · G11 hình lạ ⇒ gửi · G12 `ly_do` ⛔ tên luật · G13 bỏ `hop`)*. Bỏ bài đơn vị `test_AC1_luat_lay_tu_pm_join_khong_chep` rồi phá G1–G6·G11 ⇒ **7/7 vẫn CẮN** *(lớp thứ hai: bài bể giả · `tach` · ma trận)*.
- Bộ đọc JSON: K1·K2·K3·H1·H5·H6 CẮN · **H2·H3·H4·J1·J2 SỐNG** ⇒ `A204-R2-03/-04` *(mã đo ĐÚNG ở cả 5; chỗ hở là bài canh)*.
- ⚠ Phương pháp: lượt đầu H2·H3·H4 báo "CẮN" ở bước `tests/agent` — **giả**: bài `test_AC1_grep_khoa_openrouter…` đỏ cả trên bản sao CHƯA phá *(bản `git archive` ⛔ phải kho git)* ⇒ `git init` bản sao, chạy lại ⇒ SỐNG. J1·J2 lượt đầu mẫu khớp 0 lần ⇒ ĐỎ ⛔ đo được ⇒ sửa mẫu *(Đ5)*. Cây thử/repo ⛔ bị chạm *(đột biến chạy trên bản sao, `diff` sau = 0)*.

## 4 · Recall phải-nối sụp — ⛔ CHẶN *(chủ chấp nhận 30/11)*; ĐO để báo
Câu hỏi của orchestrator: ca phải-nối nằm trong 36/40 ca MÃ chặn *(chặn quá tay)*, hay đã gửi mô hình và bị bỏ qua?

**⇒ Gửi mô hình và bị bỏ qua. KHÔNG phải chặn quá tay.** Mỗi số nói nó đếm gì *(Đ4)*:

| ca *(bể THẬT, ma trận 30/11 sau WO-379)* | bể A | bể B |
|---|---|---|
| **mẫu số recall = ca nhóm `phai_noi`** *(hình A·B·C)* | 29 | 30 |
| · bị MÃ chặn | **0** | **0** |
| · gửi mô hình | 29 | 30 |
| · mô hình nối ĐÚNG *(Opus · Sonnet)* | 0 · 0 | 1 · 1 |
| · gửi mà bị bỏ qua | **29 · 29** | **29 · 29** |
| MÃ chặn tổng *(= ca ⛔ phải-nối)* | 36 = 25 phải-người + 11 L3 | 40 = 25 + 10 + 5 chưa chốt |

- **Chứng minh bằng mã** *(⛔ chỉ số học)*: `phai_noi` ⇔ hình A·B·C *(tầng = hình, `tools/dung_be_giu_rieng.py:279` · `:390-396`)*; `luat_chan` trả `None` cho A·B·C *(`fls/agent/chan_phai_nguoi.py:42-43`)* ⇒ một ca phải-nối ⛔ thể bị chặn khi bể có `meta.json` *(ma trận in 0 ca `CHAN-KHONG-RO-HINH`)*. Đo trên bể GIẢ A·B của cây gộp: phải-nối bị chặn **0**/27·28, gửi 27·28; phải-người/L3 bị nối **0 · 0** với `luat_gia_v1` · "nối thay" · "không chắc ⇒ `DE_NGUOI`".
- **Số học bể THẬT** *(thành phần `BE_GIU_RIENG.md` 23/11 × ma trận)*: A gửi 65 − 36 = 29 = `phai_noi` 29; B gửi 70 − 40 = 30 = `phai_noi` 30. ⚠ Bể THẬT ở Cloud Shell của chủ — R2 ⛔ mở được ⇒ đây là suy + chứng minh bằng mã, ⛔ đếm trên ca.
- **Vì sao bỏ qua:** NGƯỠNG AC-3 *(a∧b)* chép đúng tiêu chí `luat_gia_v1`; luật ấy trên bể THẬT đã đo 23/11 recall **0,0 · 0,0333** = đúng số mô hình THẬT nay *(0/29 · 1/30)*. Điểm TB 1,5538 ở cả 4 ô = điểm mốc `luat_v0` *(không nối gì)*. Trong vùng phải-nối TRƯỚC thắt ngưỡng *(suy: nối SAI − phải-người − L3)* mô hình nối đúng/sai: Opus A **13/0** · B **14/0** · Sonnet A **14/2** · B **14/0** ⇒ thắt ngưỡng đổi 13–14 nối đúng mỗi ô lấy ≤ 2 nối sai tránh được. Ma trận in `KẾT: ĐẠT` với recall 0,0 vì `ket_ma_tran` ⛔ canh phải-nối bị chặn lẫn sàn recall ⇒ `A204-R2-02`. Chi tiết + khuyến nghị: `A204-R2-01`.

## 5 · Cổng trên cây gộp thử
| cổng | kết |
|---|---|
| gộp | xung đột **2 tệp** *(`tools/dung_moi_truong_isp.sh` sàn · `tests/test_dung_moi_truong_isp.py` bài ghim)* — gộp tay: giữ bản nhánh làm việc `5594`, nối phần A204, đặt sàn = thu thập thật **5657** *(= 5594 + 63 bài A204)* · web **690** |
| `--duong-nen --cong 5444` *(MỘT lần, một mình)* | **ĐẠT** — toàn bộ `12 failed, 5629 passed, 2 xfailed, 1 warning, 14 errors in 1663.04s` · `[ĐẠT] … 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5657 bài (mong ≥ 5657) · skipped 0 · deselected 0` · web `3 failed, 687 passed in 196.77s` · `[ĐẠT] … 3 = 3 node id … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` · `git status --porcelain` cây thử sau = **0** dòng |
| `lint-imports` | **11 kept, 0 broken** |
| `kiem_tai_lieu` | **K1–K6 OK** *(572 tệp · 3.284 bảng · 1.017 ô ngày · 107 mã QĐ)* — ⛔ lỗi nào *(`-R1-06` HẾT)* |
| `quet_pii_repo` | **[ĐẠT] 0** chỗ số TK cá nhân · 0 tệp |

## Cho orchestrator
- **Gộp được** *(0 CHẶN · 0 NÊN SỬA)*: `git merge --no-ff isp/A204` lên nhánh làm việc ⇒ 2 xung đột sàn như trên; sàn = **thu thập thật cây gộp** *(đo 30/11 = 5657 — đo lại nếu nhánh làm việc đã nhích)*.
- Recall: chủ đã chấp nhận; số tách đã có — nếu muốn lấy lại recall thì sửa NGƯỠNG skill *(vùng phải-nối)*, ⛔ nới cổng chặn; WO riêng `A204-R2-02` *(cổng hai chiều + cột tách mẫu số)*.
- Backlog GHI NHẬN: `A204-R2-01…04` · còn mở `-05` *(sau gộp THANG)* · `-07`/`A204-01` *(BA)*. `MA_TRAN_OPENROUTER_2026-11-30_sau_WO379.md` mục *"Đọc của orchestrator"* nay có câu trả lời ở §4.
