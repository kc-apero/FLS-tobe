# Bốn agent — RULES CHI TIẾT v2 (chủ duyệt 02/12/2026)

> **Trạng thái:** chủ DUYỆT 02/12 — *"duyệt các khuyến nghị"* (D1–D9) · *"duyệt khuyến nghị, ghi v2 và giao 4 làn"* (mọi mục
> `[CẦN CHỐT]` của v1 + v2 + A1-05a…d). Thay phần §3–§6 của `BON_AGENT_RULES_2026-12-02.md` (v1, giữ làm lịch sử).
> **Căn cứ mới so với v1:** đọc TRỌN 51 khối Apps Script (≈ 3.900 dòng) trong sổ `[FS2] PD Now – Logic & Rules script (Claude 1311)`
> cột 116 + cột LOGIC/CONFLICT (113–114) + tab `Payroll – Logic & Log`; đo SA 02/12 (số đếm, ⛔ giá trị). Giao việc: `WO-449`.
> Hợp đồng dữ liệu giữa 4 làn: `fls/agent/hop_dong_4a.py`.

## 0 · Ký hiệu
[ĐO] có công thức / mã / số đo — nguồn cạnh rule · [GIẢ THUYẾT] làn đo TRƯỚC khi code, khác ⇒ dừng + hỏi orchestrator ·
"khác AS-IS" = cố ý khác sổ cũ, có tên, ⛔ tính vào trượt HD1.

## 1 · Quyết định của chủ
| Mã | Quyết định |
|---|---|
| D1 | H1000 ≡ bank lương: **dòng bank là dòng ITL**; H1000 cấp nhãn HD/CDT1/LE, nối theo **Số CT** (⛔ đếm hai lần) |
| D2 | Khoá PLT ↔ bank = `ITL ID` (khoá chữ `<Payee>-<yyyymm>-No<n>`), cờ khi Payee lệch |
| D3 | Duyệt TỪNG rule trên màn A3; ngưỡng tập học ≥ 5 dòng; mặc định CDT1 so theo PHẦN MÃ `SHQ2` |
| D4 | Đặc trưng băm lúc chạy bằng khoá bí mật (Secret Manager staging, chủ nạp) — ⛔ chữ gốc ở đâu cả |
| D5 | Thêm 2 họ tệp `pe` · `pi` |
| D6 | Mồ côi: rule đã duyệt trước → mô hình đề xuất → người duyệt |
| D7 | KPI "đã mapping" = dòng ghép chắc A·B·C + dòng gán bằng rule ĐÃ DUYỆT |
| D8 | Tệp 5 (số dư sao kê) để vòng sau; CCR DIF = `chưa đo được` |
| D9 | 4 làn Sonnet 5.5 effort high, review 2 vòng (R1 toàn diff · R2 phần sửa) |
| C-A1-07 | Dòng ngoài kỳ của lô: **chỉ báo**, ⛔ chặn |
| C-A2-03 | Hình B có PM line khác HD/CDT1 ⇒ **hàng chờ** (⛔ lấy dòng đầu) |
| C-A3-04 | Mô hình **được đọc Diễn giải nguyên văn** qua OpenRouter ZDR (cờ `--that` chủ đã xác nhận); ⛔ số tiền · ⛔ số TK |
| C-A4-11 | Auditor tự áp **gỡ ghép** + **đưa hàng chờ**; **đổi nhãn** luôn qua người |
| C-A2-04 | Thêm đường Payee thứ hai cho PM luồng PI (khác AS-IS) |
| C-A2-11 | Ghép PM **⛔ lọc** `Status_Final` (giữ AS-IS), cờ dòng ≠ `Approve` |
| C-A3-10 | Loại dòng AUDIT = FALSE khỏi tập học |
| C-A1-10 | H1000 đọc **từng file lương tháng** (sheet `1.3 Ledger`), ⛔ sổ gộp |
| C-A1-05 | Dạng số khai trong bản ánh xạ theo cột (`dang_so` ∈ US/VN), duyệt một lần mỗi khuôn |
| C-A2-07 | Dòng bank có HD/CDT1 từ lệnh PM ≠ nhãn H1000 cùng Số CT (4A2 đo kỳ 2026-09: 19 dòng) ⇒ **PM thắng, giữ nguyên**; cờ `R-A2-PM-H1000-LECH` để A4 liệt kê — chủ 02/12: *"PM thắng, giữ nguyên"* |

## 2 · Luật chung
| Mã | Luật |
|---|---|
| C-01 | Tiền là `Decimal`; ⛔ tiền qua mô hình (QĐ-ITL-154) |
| C-02 | Mỗi ô ra có NGUỒN ∈ `hop_dong_4a.NGUON_O` |
| C-03 | Chỉ-thêm: kết quả · sửa · duyệt · hạ rule = bản ghi mới (INV-I08) |
| C-04 | Riêng tư: bỏ `Email Address` trước khi đọc; log · tin nhắn · repo chỉ tên cột / số đếm / mã băm; MỌI lệnh in qua hàm canh **từ lệnh đầu tiên** (bài học 3 sự cố 02/12) |
| C-05 | Phép ⛔ đo được = ĐỎ (Đ5) |

## 3 · Agent 1 — nhận tệp → RI chuẩn → màn Giao dịch
Vào: tệp gốc một lô (kỳ `YYYY-MM`). Ra: RI chuẩn từng họ (`hop_dong_4a.RI_*`), danh sách dòng bỏ, báo đủ/thiếu, màn Giao dịch.

| Mã | Rule | ĐỎ | Nguồn |
|---|---|---|---|
| A1-01 | 7 họ: `bank` (sổ 112 ← `Bank Transactions`) · `cash` (sổ 111 ← `Cash Ledger Transactions`) · `p100` (`PM_Unpivot`) · `pe` (`PE_Unpivot`) · `pi` (`PI_Unpivot`) · `h1000` (sheet `1.3 Ledger` của file lương tháng) · `plt` (MID 3). Người chọn họ khi tải (WO-431); ⛔ chọn ⇒ máy chấm độ phủ cột bắt buộc, ⛔ mặc định bank | hoà/thấp ⇒ `R-HO-02` | [ĐO] FPM:294 · D5 |
| A1-02 | Tiêu đề trong 10 hàng đầu (Bank/Cash hàng 2 · PM/PE/PI hàng 2 · `1.3 Ledger` lương hàng 3 · PLT hàng 7) | `R-ANHXA-01` | [ĐO] script 201/203 ghi tiêu đề hàng 2 |
| A1-03 | Vân tay khuôn ⇒ `DA_DUYET` thì áp; `TU_CHOI`/chưa có ⇒ A1 đề xuất (phép + quy tắc dấu + `dang_so`), người duyệt một lần mỗi khuôn | `R-ANHXA-09` | lát 02/12 |
| A1-04 | Bank/Cash → RI: Ngày CT ← `Transaction date` · Số CT ← `Reference number` · Diễn giải ← `Description` · Tiền tệ ← `Currency` · PS Nợ ← `Debit` · PS Có ← `Credit` · **`Tài khoản` = nguyên chuỗi `Source`** (tên sheet `R \| …`) · `Mã TK` = REGEX `\|\s*([A-Z0-9]+)_` trên Source (CHỈ cho CCR) · `Sổ` = 112/111 theo họ · `Num` giữ. **Sửa mã đã deploy:** hợp đồng lát 02/12 đang ghi REGEX vào `Tài khoản` | Source ⛔ khớp REGEX ⇒ `Mã TK` rỗng + đếm | [ĐO] SA 02/12: 13.153/13.153 ô `L1!G` bắt đầu `R \|`; `Mapping Master!A` = `Bank Sheet` 73/73 |
| A1-05a | Bản ánh xạ khai `dang_so` (US/VN) cho từng cột số; đề xuất suy từ cả cột (2 sổ gốc locale `en_US` ⇒ `US`); duyệt một lần mỗi khuôn, ⛔ đoán lại từng lô | — | [ĐO] SA 02/12: Bank `#,##0.00` · Cash `#,##0`, cả hai `en_US` |
| A1-05b | Ô ngoài dạng đã duyệt | `R-ANHXA-08` (cột · số ô) | — |
| A1-05c | Ra MỘT dạng cho mọi họ: tiền `-?\d+(\.\d+)?` (Decimal) · ngày `YYYY-MM-DD`. Cash luôn ngày `MM/dd/yyyy` (script ghi) | — | [ĐO] script 203 `setNumberFormat("MM/dd/yyyy")` |
| A1-05d | Đối chiếu Σ (A1-08) chạy SAU khi đọc theo dạng đã duyệt | lệch ⇒ ĐỎ | — |
| A1-06 | `Transaction Original` = 112 rồi 111, xếp ngày tăng; dòng ⛔ ngày ⇒ danh sách DÒNG BỎ (số dòng · Σ Nợ · Σ Có), ⛔ chặn (sửa `R-KY-01`) | — | [ĐO] FPM:303 |
| A1-07 | Dòng ngoài kỳ ⇒ danh sách "ngoài kỳ" (đếm · Σ), ⛔ vào RI kỳ, **chỉ báo** | — | C-A1-07 |
| A1-08 | Đối chiếu độc lập: dòng gốc = RI + rỗng + bỏ; Σ Nợ/Σ Có gốc = RI + bỏ; dung sai 0 | `R-ANHXA-05/06/07` | đã có |
| A1-09 | Khoá P100: `ID PMLine` (duy nhất) · `Reference number` · `ID PELine` · `ID PILine`. PM_Unpivot mọi ô là CHỮ ⇒ đọc số/ngày từ chữ | `ID PMLine` trùng ⇒ ĐỎ | [ĐO] script 217 `@STRING@` |
| A1-10 | H1000 đọc sheet `1.3 Ledger` của TỪNG file lương tháng (37 cột, tiêu đề hàng 3; cột 0–23 = L1 bỏ `ID Payee`); gắn `Loại sổ` NIS/INT/COM hay PIT theo khối No-sheet; file ⛔ có sheet `1.3 Ledger` (2026-4…10 đo 13/11) ⇒ báo thiếu có tên | tiêu đề lệch ⇒ `R-ANHXA-03` | [ĐO] tab Payroll A8–A9 · C1–C3 |
| A1-11 | PLT: nhóm theo tên tab + Budget Code (1 giá trị/tab) | > 1 Budget Code/tab ⇒ ĐỎ | [ĐO] KT2 |
| A1-12 | Bắt buộc `bank` + `p100`; thiếu `cash` · `pe` · `pi` · `h1000` · `plt` ⇒ cảnh báo có tên, cột phụ thuộc `TRONG` + lý do | thiếu bank/p100 | D3 cũ |
| A1-13 | **Màn Giao dịch**: một lưới mọi dòng RI của lô; cột cố định 7 cột tiền + Họ + Tệp + Dòng gốc + Trạng thái; tiêu đề cố định, lọc/sắp từng cột, tìm, số kiểu kế toán, phím ←→↑↓ · Enter; chỉ đọc | — | yêu cầu chủ |
| A1-14 | Va chạm khoá Bank: cùng ngày·Debit·Credit·Ref ở ≥ 2 Source ⇒ đếm + báo (AS-IS ghi đè lẫn nhau) | — | [ĐO] script 201 `getStrictCompositeKey` ⛔ Source |
| A1-15 | Sheet `R \|` của Cash có dòng tiền ≤ 0 ⇒ đếm (AS-IS bỏ im lặng) | — | [ĐO] script 203 `isValidTransactionRow` |
| A1-16 | Dòng PM có `Reference number` rỗng ⇒ đếm (dòng PM mới có thể bị ghi `""`) | — | [ĐO] script 217:141–147 |
| A1-17 | [GIẢ THUYẾT] Số CT `FT<yy><ddd>` mang ngày (ddd = ngày thứ mấy trong năm); ngày dòng ≠ ngày suy từ FT ⇒ cờ (bắt đảo ngày/tháng) | — | tab Payroll C5 |

Xong A1: tháng 9/2026 — số dòng + Σ RI = `Transaction Original` AS-IS theo `Tài khoản` × tiền tệ, dung sai 0.

## 4 · Agent 2 — ITL raw: ghép giao dịch ↔ lệnh
Vào: RI của A1. Ra (`hop_dong_4a.KQ_A2`): L1 38 cột + nguồn từng ô + hàng chờ + chi tiết H1000 + liên kết PLT.

| Mã | Rule | ĐỎ / hàng chờ | Nguồn |
|---|---|---|---|
| A2-01 | Khoá dòng `khoa_ghep` = băm (Số CT · PS Nợ · PS Có · `Tài khoản`=Source · tiền tệ); **Cash thêm `#n`** (thứ tự trùng trong cùng Source) vì Ref Cash (`PT`/`PC`+STT) đổi khi chèn/xoá dòng. `ITL#No` giữ để đối chiếu, ⛔ làm khoá | trùng khoá ⇒ thêm thứ tự + cờ | [ĐO] FPM:351 · script 116 · 203 |
| A2-02 | Ghép bank ↔ PM theo `Reference number`, nối tới **ID PMLine** (⛔ PMSlip: PE00012 và PI00012 cùng ra `PM00012`). Hình A/B/C ghép; D/E/F hàng chờ. Dung sai Σ VND 1.000 (QĐ-ITL-57) · ngoại tệ 0 (QĐ-ITL-62). Mã dùng lại mà Σ ⛔ khớp ⇒ F (⛔ dòng đầu) | D/E/F có lý do | [ĐO] `pm_join` · script 111:137–143 |
| A2-03 | 15 cột H…V lấy từ dòng PM (C,D,E,F,G,P,Q,R,S,T,U,V,W,X,Y). C (N×1): mọi dòng bank nhận cột của cùng PM line. **B (1×N) có HD/CDT1 khác nhau ⇒ hàng chờ** | `R-A2-B-NHIEU-HD` | C-A2-03 |
| A2-04 | Payee: (1) AS-IS `ID PELine` (P) → `PE_Unpivot!S` → E. (2) **khác AS-IS:** PM luồng PI (chỉ có PILine) → `PI_Unpivot!T`→R (ID PELine) → `PE_Unpivot!S`→E | — | C-A2-04 · script 111:146–147 |
| A2-05 | PI: `ID PILine` (R) → `PI_Unpivot!T` → H,I (kỳ DV) vào AB,AC; J,K,L vào AD,AE,AF. W/X ⛔ dựng (ITL Ledge ⛔ lấy) | — | [ĐO] FPM:326–329 |
| A2-06 | LE = `Mapping Master!A:B` tra theo `Tài khoản` (Source) → AG; AH:AJ = tách `Pháp nhân thanh toán` theo `" - "`; AK = (AG = AH) | — | [ĐO] FPM:330–333 |
| A2-07 | **H1000 (D1):** dòng bank có Số CT trùng dòng tổng H1000 ⇒ vẫn là dòng ITL; HD = loại sổ (NIS/INT/COM/PIT — [GIẢ THUYẾT] mã HD chính xác đo trước); chi tiết phân bổ CDT1 = dòng H1000 cùng Số CT → ITL file 2/2, ⛔ cộng vào file 1/2 | \|Σ H1000 − tiền bank\| > 1.000 VND ⇒ `R-A2-H1000-SIGMA`; H1000 ⛔ Số CT ⇒ báo | [ĐO] KT3 165/172 |
| A2-08 | **PLT (D2):** khoá `<Payee>-<yyyymm>-No<n>` của `MID3!B`; phía bank dựng từ Payee + tháng bắt đầu kỳ DV + n = thứ tự **cố định** (ngày, `khoa_ghep`) trong nhóm Payee-tháng (AS-IS n theo thứ tự dòng GL ⇒ trôi). Khớp ⇒ nhóm (HD tab) + vendor + CDT1 theo RATE (`phan_bo.py`); dòng chưa có Payee ⇒ chạy lại sau A3 | Payee ≠ MID 3 ⇒ cờ | [ĐO] KT2 §1.3 · script 501 |
| A2-09 | Classifying khối = giá trị L1 nếu có, ngược lại `Need to manual input` | — | [ĐO] FPM §6.3 |
| A2-10 | `Tài khoản` (Source) ⛔ có trong `Mapping Master!A` ⇒ ĐỎ có tên | `R-A2-LE` | [ĐO] SA 02/12: 7/62 Source thiếu |
| A2-11 | Ghép PM **⛔ lọc** `Status_Final` (giữ AS-IS); dòng PM ≠ `Approve` ⇒ cờ cho A4 | — | C-A2-11 · script 217 |

Xong A2: L1 tháng 9/2026 khớp AS-IS từng ô cột H…AL, trừ ô "khác AS-IS" có tên (A2-01 · A2-02 mã dùng lại · A2-03 · A2-04 đường 2 · A2-08).

## 5 · Agent 3 — ghép mồ côi bằng RULES
Vào: `KQ_A2` (dòng có khối `Need to manual input` + hàng chờ D/E/F). Ra (`hop_dong_4a.KQ_A3`): đề xuất Final 7 khối, mỗi ô nguồn · lý do · độ tin; ⛔ tự điền mặc định.

| Mã | Rule | Nguồn |
|---|---|---|
| A3-01 | Kho rule chỉ-thêm `fls_cau_hinh_ban` bảng `IX.LUAT:<khối>`; khoá rule = `hop_dong_4a.KHOA_LUAT`; trạng thái `DE_XUAT/DA_DUYET/TU_CHOI` | D3 |
| A3-02 | Nạp 447 rule WO-443 (KT1 197 · KT2 90 · KT3 160) ở `DE_XUAT` | [ĐO] WO-443 |
| A3-03 | Đặc trưng lúc chạy = `hop_dong_4a.DAC_TRUNG`; token ngoài hạt giống + `tk` + `source_loai` băm bằng khoá từ biến `FLS_KHOA_BAM_HEX` (D4) — cùng phép băm WO-443 §2 | [ĐO] KT1 |
| A3-04 | Thứ tự mỗi ô (dừng ở bước đầu có kết quả): ① R3.1 mã PM trong Diễn giải (tồn tại + PM chưa Ref + Σ khớp ⇒ đề xuất ghép, người xác nhận; PM đã Ref khác ⇒ hàng chờ "xung đột"; ⛔ tồn tại ⇒ hàng chờ) · ② rule `DA_DUYET` khớp ⇒ GHI Final (≥ 2 rule khác nhãn ⇒ hàng chờ "rule mâu thuẫn") · ③ rule `DE_XUAT` ⇒ chỉ gợi ý + số đo · ④ R3.4 tiền+ngày (RA, cùng tiền tệ, dung sai ghép tay QĐ-ITL-63, \|ngày\| ≤ 7, đúng 1 ứng viên) ⇒ chỉ gợi ý · ⑤ mô hình đề xuất (đọc Diễn giải nguyên văn + đặc trưng + gợi ý ③④ + danh sách nhãn hợp lệ; trả nhãn ∈ danh sách + lý do + độ tin; ⛔ tiền ⛔ số TK) · ⑥ hàng chờ người, Final trống | R3.1–R3.6 · C-A3-04 |
| A3-05 | Người Nhận/Sửa/Bỏ từng ô hoặc theo lô; mỗi quyết định = bản ghi (ca học) | R3.6 |
| A3-06 | **Màn duyệt rule**: lọc khối/trạng thái, cột số đo; nút Duyệt CHỈ cho rule đủ điều kiện (100% HỌC ≥ 5 dòng · 100% GIỮ ≥ 1 dòng); rule băm hiện `h:…` + loại + độ dài | QC-1 · D3 |
| A3-07 | Sau khi người duyệt xong một tháng: đo lại mọi rule `DA_DUYET`; sai ≥ 1 ô ⇒ hạ `DE_XUAT` (bản ghi mới) + báo chủ | — |
| A3-08 | Kỳ DV: nhãn `K±n` (lệch tháng so tháng bank) ⇒ `YYYYMM` | [ĐO] KT1 |
| A3-09 | PLT: rule nhóm/vendor (KT2) gợi ý nhóm + Payee ⇒ A2-08 nối khoá. H1000: rule bank⇒loại lương (KT3) chỉ cho dòng ⛔ có Số CT trùng H1000 | [ĐO] KT2 · KT3 |
| A3-10 | Tập học (đo lại rule A3-07) loại dòng vùng AUDIT `ITL Ledge` = FALSE (nhãn có thể trượt dòng) | C-A3-10 · LOGIC bước 314 · script 315 |

Xong A3: trên GIỮ 10–12/2025 mọi ô ghi bằng rule `DA_DUYET` khớp Final AS-IS 100%; báo % ô theo nguồn.

## 6 · Agent 4 — Auditor 2 vòng
Vào: `KQ_A1_DOI_CHIEU` + `KQ_A2` + `KQ_A3` + lịch sử sửa. Ra (`hop_dong_4a.TEP_RA`): `ITL_ADJUST` · `…_NGUON` · CCR daily · BAO_CAO · bảng HD1 · danh sách bất thường.

| Mã | Phép soát (mã) | Lệch ⇒ | Nguồn |
|---|---|---|---|
| A4-01 | Σ + số dòng: tệp gốc = RI = L1 = ITL_ADJUST theo `Tài khoản` × tiền tệ × ngày | ĐỎ, **chặn xuất ITL_ADJUST** | R4.1 |
| A4-02 | OP-03: 1 `Reference number` ↔ 1 `ID PMLine` | danh sách | R4.2 |
| A4-03 | AK = FALSE | danh sách | R4.3 |
| A4-04 | Ô có Manual mà Final ≠ Manual vì Classifying ưu tiên | danh sách | R4.4 · INV-I16 |
| A4-05 | Final = mặc định cũ (`OGA \| GAC - Other` · `Thanh toán (Regular)` · `SHQ2…` · `VD0` · `Nợ hoá đơn`) — TO-BE phải 0 | ĐỎ | R4.5 · R3.5 |
| A4-06 | Mã PM trong Diễn giải mâu thuẫn dòng đã ghép | danh sách | R4.6 |
| A4-07 | CCR vế Accounting: dư(TK, ngày) = dư(TK, ngày−1) + Σ Nợ − Σ Có theo `Mã TK`; Treasury · DIF = `chưa đo được` (D8) | — | [ĐO] FPM:237 |
| A4-08 | Σ phân bổ PLT = PE/PM từng vendor-tháng (1e-6) | ĐỎ | R4.8 |
| A4-09 | Vendor ngoài IX.VEN · CDT1 lạ · `cach_tinh` lạ | ĐỎ có tên | R4.9 |
| A4-10 | H1000: Σ H1000 = tiền bank theo Số CT (VND 1.000) | cờ | R4.10 |
| A4-11 | **V1:** mã chạy A4-01…10/13–15 ⇒ bất thường; mô hình KHÁC A1–A3 giải thích + đề xuất sửa ∈ {gỡ ghép · đưa hàng chờ · đổi nhãn}; mã TỰ áp gỡ ghép + đưa hàng chờ; đổi nhãn ⇒ người. **V2:** chạy lại chỉ trên dòng vừa sửa; còn lỗi ⇒ hàng chờ; ⛔ vòng 3 | — | C-A4-11 |
| A4-12 | HD1: tháng có đáp án AS-IS (ảnh `tests/fixture/itl_ledge_adjustment_song_20261123.json`, nối `khoa_ghep`) ⇒ % ô Final 7 khối khớp; ô "khác AS-IS" có tên ⛔ tính trượt | — | QC-1 |
| A4-13 | `ITL ID` PLT trỏ đúng dòng GL cùng vendor · tháng · tiền | danh sách | script 501 |
| A4-14 | Tháng lương nạp hai lần (AS-IS PIT 2025-6 · 2025-9) ⇒ "khác AS-IS có tên" | cờ | tab Payroll C1 |
| A4-15 | HD cần phân bổ mà ⛔ Method (`API \| API` · `BUT \| Travel Cost`) | cờ | `Mapping Master` K/L |

## 7 · Biết, ⛔ sửa được ở FLS
`ID PMLine` · `ID PILine` đánh số lại theo thứ tự dòng ở nguồn trong khi PM12/PM_Unpivot giữ ID cũ ⇒ trạng thái duyệt có thể gắn nhầm dòng
ngay từ nguồn (script 111 · 112 · 215). FLS chỉ phát hiện khi `ID PMLine` trùng (A1-09). Phân bổ By NOEM/By GI chưa áp vào P&L ở
AS-IS ⇒ ⛔ có đáp án để so. PC ⛔ vào L1 (R2.9 đóng).
