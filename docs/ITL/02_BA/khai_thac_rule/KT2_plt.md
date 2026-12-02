# KT2 · PLT — khai thác rule bằng SA (`WO-443` M2 · `BG-445`)

> **Dòng băm chéo** `bam("FLS-KIEM-BAM")` = `h:d810bc3415` *(WO-443 §2 — ba phiên PHẢI cùng giá trị; orchestrator so)*.
> **Đọc lúc** 2026-12-02 06:25 UTC · khoá SA chỉ-đọc · ⛔ giá trị ô / Σ tiền / Số CT / nguyên văn Diễn giải / số TK / tên người / email trong báo cáo này — chỉ tên cột · tên tab · chữ công thức · số đếm · mã cấu hình có trong fixture · từ hạt giống · giá trị băm.
> Báo cáo do `python tools/khai_thac_rule/kt2_plt.py` sinh; `--kiem` đọc lại và so với tệp này *(khác ⇒ mã thoát ≠ 0)*. Rule ứng viên máy đọc: `docs/ITL/02_BA/khai_thac_rule/ung_vien_kt2.json`.
> ⛔ Đây là phép ĐO — ⛔ bật rule nào, ⛔ sửa `fls/`, ⛔ ghi kho. Chủ duyệt từng rule sau.

## 0 · Hai câu chủ chưa có đáp án — trả lời bằng bằng chứng

**(a) "Bộ thống kê để mapping" của PLT là sheet nào?** — *có hai ứng viên, bằng chứng ngang nhau về tên gọi; ⛔ kết luận hộ chủ* (§1.4):
1. tab **`Source (Looker)`** của từng sổ nguồn = xuất BI thô *(date · pnl · category · partner · network/channel/provider · USD · VND…)* — "thống kê" theo nghĩa số liệu Looker;
2. tab **`Vendor & Network Mapping`** *(OMC: `Vendor & Channel Mapping`)* = bảng tra *(Network/Provider → No Transactions Per Vendor → Vendor → % → Cash In Flow Time → pnl → CDT1)* — nguồn của fixture `IX.VEN`.

**(b) `GI · OMC · Platform · Server · API` ↔ `GI · OMC · SC · PS`:**

| Tên chủ gọi | AS-IS (sổ/tab) | Bằng chứng trong sổ | Kết |
|---|---|---|---|
| GI | GI | `Budget Code (HDCode)` của MID3 GI = 1 giá trị `GI \| Gross Inflow`; GL: Final HD = đó ⇔ `Method` = `GI Ledger` (378/378) | ĐÃ ĐO |
| OMC | OMC | MID3 OMC: HD = `OMC \| Online Marketing Cost`; Final HD ⇔ `OMC Ledger` (637/637) | ĐÃ ĐO |
| Server | SC | MID3 SC: HD = `SC \| Server Cost`; Final HD ⇔ `SC Ledger` (367/367); từ `SERVER` có ở 750 ô CỘT D của MID3 SC (cả lưới A1:AH2100: 750 ô) | ĐÃ ĐO |
| Profit Share | PS | **Chủ xác nhận 02/12 (QC-5): "PS là profit share"** — khớp HD `PS \| Profit Share` ở MID3 PS và Final HD ⇔ `PS Ledger` (297/297) | CHỦ CHỐT + ĐÃ ĐO |
| Platform | (⛔ có HD/tab tên Platform) | ⛔ có chữ `Platform` trong HD nào của 4 tab *(PS đã được chủ gọi Profit Share ⇒ Platform ⛔ phải PS)*. Chữ `Platform` chỉ có ở hậu tố TÊN TAB `… Platform Data Ledger` (cả 4 tab) và ở tên sổ nguồn ở GL hàng 8 (8 ô vùng CB:DD) | **CHƯA ĐO ĐƯỢC — hỏi chủ** |
| API | (không có tab MID3) | GL có khối `API` ở vùng ALLOCATED STATUS (hàng 2 · hàng 7) và HD `API \| API` có trong fixture; Final HD = `API \| API` ở **20** dòng GL; `Method` = `API Ledger` ở **0** dòng; ⛔ tab `… API Platform Data Ledger` · ⛔ sổ nguồn `API …` trong Drive của SA | API = NHÓM CÓ KHAI nhưng chưa có sổ PLT (nguồn thứ 5 **chưa có** ở bản `[COPY]`) |

Sổ P&L khai **6 nhóm** ở vùng ALLOCATED STATUS của tab `Report I General Ledger`: `HR` · `GI` · `OMC` · `PS` · `API` · `SC` *(hàng 2, CH:CM)* — gồm `HR` (H1000) và `API`; 4 nhóm còn lại = bốn tab MID3.

## 1 · Nguồn gốc *(§6.1)*

### 1.1 Chuỗi dẫn xuất — đọc CHỮ CÔNG THỨC

Tab `CFA2 | MID 3 | {GI,OMC,SC,PS} Platform Data Ledger` của sổ P&L `19NNTbXJ6SmwA8AFnaUQlc0-WKjM_YPAkUaa2-shEU2g` — đọc `FORMULA` toàn lưới `A1:BK`, đếm ô bắt đầu bằng `=` ở HÀNG ≥ 9 *(hàng 1–8 là tiêu đề/đánh số)*:

| Tab | Ô công thức ở cột `A:AD` | Ô công thức ngoài `A:AD` | Cột có công thức ngoài `A:AD` | Ô chứa `IMPORTRANGE` |
|---|---|---|---|---|
| GI | 0 | 0 |  | 0 |
| OMC | 0 | 121 | AE, AF, AG, AH, AI, AJ, AK, AL, AM, AN, AO, AP, AQ, AS, AT, AU, AW | 0 |
| SC | 0 | 2230 | AE, AF, AG, AH, AI, AJ, AK, AL, AM, AN, AO, AP, AQ, AS, AT, AU | 0 |
| PS | 0 | 8278 | AE, AF, AG, AH, AI, AJ, AK, AL, AM, AN, AO, AP, AQ, AS, AT, AU | 0 |

⇒ cột `A:AD` của MID3 là **GIÁ TRỊ DÁN** *(0 ô công thức ở hàng dữ liệu)*; công thức chỉ ở vùng kiểm *(CHECK ALLOCATE · tra `Vendor & {Network|Channel} Mapping`)*. MID3 ⛔ có tham chiếu ngược ⇒ nguồn phải lần qua **tên sổ ghi ở tab `Index` (hàng 41–44)**:

| Tab ở `Index` | Tên sổ nguồn ghi ở cột E |
|---|---|
| CFA2 \| MID 3 \| GI Platform Data Ledger | GI Platform Data Ledger \| H2.2025 \| Finance Report - ED - Dev 02-12-2023_Finance Monthly Audit_Table |
| CFA2 \| MID 3 \| OMC Platform Data Ledger | OMC Platform Data Ledger \| H2.2025 \| Finance Report - ED - Dev 02-12-2023_Finance Monthly Audit_Table |
| CFA2 \| MID 3 \| SC Platform Data Ledger | SC Data Ledger \| H2.2025 (<tên người>) |
| CFA2 \| MID 3 \| PS Platform Data Ledger | PS Data Ledger \| H2.2025 |

Bốn sổ này đều là bản `[COPY]` **SA đọc được** *(tìm bằng Drive `files.list` metadata)*; id + chuỗi trong từng sổ:

#### 1.1.1 · GI — sổ `1rciS4fMaBAWsqfQYVPeCZ45E1PNRP2b0BkWRq6kO1z4` (16 tab)

| Tab | Hàng lưới | Cột lưới |
|---|---|---|
| Source (Looker) | 124.280 | 26 |
| CFA1 \| GI Platform Data Ledger | 417 | 63 |
| CFA2 \| MID 1 \| GI Allocated Ledger | 7359 | 63 |
| CFA2 \| MID 2 \| GI Allocated Ledger | 1472 | 63 |
| [Formula] CFA2 \| MID 3 \| GI Platform Data Ledger | 428 | 63 |
| CFA2 \| MID 3 \| GI Platform Data Ledger | 274 | 63 |
| [Import]Report I General Ledger | 19238 | 93 |
| Vendor & Network Mapping | 436 | 67 |

- **Tab tháng `yyyymm`**: 6 tab (2025-07 … 2025-12) *(đếm tên tab khớp `^\d{6}$`)*.
- **`Source (Looker)` hàng 1 (22 cột có tên)**: `date` · `pnl` · `category` · `partner` · `marketer` · `product_id` · `app_store_name` · `package_name` · `network` · `sub_account_name` · `USD` · `VND` · `VND_ex` · `MID` · `Thời điểm bắt đầu sử dụng dịch vụ` · `Thời điểm kết thúc sử dụng dịch vụ` · `No Transactions Per Vendor` · `Network & Acc` · `CDT1` · `Network & Acc & CDT1` · `Partner Type` · `Network & Acc & CDT1 &Partner Type`
- **`Source (Looker)`** hàng 2 cột `A` là HẰNG *(dán xuất Looker)*; công thức ở cột: N, O, P, Q, R, S, T, U, V
- **Tab Mapping `Vendor & Network Mapping` hàng 3** (tên cột có chữ): `Network` · `No Transactions Per Vendor` · `Vendor` · `Network & Account` · `%` · `Cash In Flow Time (+ Month)` · `Cash In Flow Time (Day)` · `pnl` · `CDT1` · `Vendor` · `Vendor` · `product id` · `CDT1`
- **`[Import]Report I General Ledger`**: bộ lọc `Filter = GI | Gross Inflow` *(A4:B4)*; 304 dòng có ngày ở cột A; 304 dòng có khoá `VD…-yyyymm` ở `AU`. Công thức `AU…BC` hàng 10: `=ArrayFormula(AP10:AP&"-"&AH10:AH)` ; `=AP10` ; `=if(AV10<>"",COUNTIF(AU10:AU,AU10),"")` ; `=if(and(AW10<>"",AW10>1),AW10-0,if(and(AW10="",AX9>1),AX9-1,1))` ; `=ArrayFormula(AU10:AU&"-No"&AX10:AX)` ; `=ArrayFormula(VLOOKUP(AY10:AY,{'CFA1 \| GI Platform Data Ledger'!C:C,'CFA1 \| GI Platform Data Ledger'!E:E},2,FALSE))` ; `=ArrayFormula(E10:E)` ; `=ArrayFormula(BA10:BA-AZ10:AZ)` ; `=ArrayFormula(VLOOKUP(AV10:AV,'Vendor & Network Mapping'!$X$4:$Y$21,2,FALSE))`
- **`CFA1 | GI Platform Data Ledger!R10`** (ITL ID): `=iferror(VLOOKUP(C10:C,{'[Import]Report I General Ledger'!AY:AY,'[Import]Report I General Ledger'!R:R},2,FALSE),"Ko tìm thấy")`

#### 1.1.2 · OMC — sổ `1-blt0rXDehze-Hbpzeswmvr5LrCsUyngHPLn62mHDb8` (18 tab)

| Tab | Hàng lưới | Cột lưới |
|---|---|---|
| Source (Looker) | 131.000 | 27 |
| CFA1 \| OMC Platform Data Ledger | 899 | 63 |
| CFA2 \| MID1 \| OMC Allocated Ledger | 6239 | 63 |
| CFA2 \| MID2 \| OMC Allocated Ledger | 1479 | 63 |
| CFA2 \| MID 3 \| OMC Platform Data Ledger | 919 | 63 |
| Vendor & Channel Mapping | 473 | 77 |
| [Import]Report I General Ledger | 19238 | 93 |

- **Tab tháng `yyyymm`**: 10 tab (2025-03 … 2025-12) *(đếm tên tab khớp `^\d{6}$`)*.
- **`Source (Looker)` hàng 1 (23 cột có tên)**: `date` · `pnl` · `category` · `partner` · `marketer` · `product_id` · `app_store_name` · `package_name` · `channel` · `channel_account_currency` · `Original` · `USD` · `VND` · `VND_ex` · `MID` · `Thời điểm bắt đầu sử dụng dịch vụ` · `Thời điểm kết thúc sử dụng dịch vụ` · `No Transactions` · `CDT1` · `Channel & CDT1` · `Partner Type` · `Channel & CDT1 &Partner Type` · `Vendor`
- **`Source (Looker)!A2`** = công thức *(cột A là công thức)*: `=QUERY({'2025-03'!A2:N;'2025-04'!A2:N;'2025-05'!A2:N;'2025-06'!A2:N;'2025-07'!A2:N;'2025-08'!A2:N;'2025-09'!A2:N;'2025-10'!A2:N;'2025-11'!A2:N;'2025-12'!A2:N},"SELECT * WHERE Col1 IS NOT NULL", 0)`
- **Tab Mapping `Vendor & Channel Mapping` hàng 3** (tên cột có chữ): `No Transactions Per Vendor` · `Vendor` · `channel` · `%` · `Cash In Flow Time (+ Month)` · `Cash In Flow Time (Day)` · `pnl` · `CDT1` · `Vendor` · `Vendor` · `product_id` · `CDT1`
- **`[Import]Report I General Ledger`**: bộ lọc `Filter = OMC | Online Marketing Cost` *(A4:B4)*; 450 dòng có ngày ở cột A; 450 dòng có khoá `VD…-yyyymm` ở `AU`. Công thức `AU…BC` hàng 10: `=ArrayFormula(AP10:AP&"-"&AH10:AH)` ; `=AP10` ; `=if(AV10<>"",COUNTIF(AU10:AU,AU10),"")` ; `=if(and(AW10<>"",AW10>1),AW10-0,if(and(AW10="",AX9>1),AX9-1,1))` ; `=ArrayFormula(AU10:AU&"-No"&AX10:AX)` ; `=ArrayFormula(VLOOKUP(AY10:AY,{'CFA1 \| OMC Platform Data Ledger'!C:C,'CFA1 \| OMC Platform Data Ledger'!F:F},2,FALSE))` ; `=ArrayFormula(F10:F)` ; `=ArrayFormula(BA10:BA-AZ10:AZ)` ; `=ArrayFormula(VLOOKUP(AV10:AV,'Vendor & Channel Mapping'!$AC$4:$AD$21,2,FALSE))`
- **`CFA1 | OMC Platform Data Ledger!R10`** (ITL ID): `=iferror(VLOOKUP(C10:C,{'[Import]Report I General Ledger'!AY:AY,'[Import]Report I General Ledger'!R:R},2,FALSE),"Ko tìm thấy")`

#### 1.1.3 · SC — sổ `1X54eYj5SjLcN_mqDTn67uY8eUsZ9LbAysa6rG911wHg` (9 tab)

| Tab | Hàng lưới | Cột lưới |
|---|---|---|
| Source (Looker) | 104.280 | 26 |
| MID \| Source (<tên người>) | 12993 | 26 |
| CFA1 \| SC Platform Data Ledger | 760 | 63 |
| CFA2 \| MID 1 \| SC Allocated Ledger | 5770 | 63 |
| CFA2 \| MID 2 \| SC Allocated Ledger | 590 | 63 |
| CFA2 \| MID 3 \| SC Platform Data Ledger | 769 | 63 |
| [Import]Report I General Ledger | 20238 | 93 |
| Vendor & Network Mapping | 19235 | 66 |

- **Tab tháng `yyyymm`**: 0 tab *(đếm tên tab khớp `^\d{6}$`)*.
- **`Source (Looker)` hàng 1 (25 cột có tên)**: `date` · `pnl` · `category` · `partner` · `marketer` · `product_id` · `app_store_name` · `package_name` · `provider` · `sub_account_name` · `USD` · `VND` · `VND_ex` · `MID` · `Thời điểm bắt đầu sử dụng dịch vụ` · `Thời điểm kết thúc sử dụng dịch vụ` · `No Transactions Per Vendor` · `Provider&Network & Acc` · `CDT1` · `Network & Acc & CDT1` · `Partner Type` · `Network & Acc & CDT1 &Partner Type` · `Vendor ID` · `Vendor ID & No of Transactions` · `Provider&Network & Acc`
- **`Source (Looker)!A2`** = công thức *(cột A là công thức)*: `=ArrayFormula(DATE(LEFT('MID \| Source (<tên người>)'!L2:L,4),right('MID \| Source (<tên người>)'!L2:L,2),1))`
- Tab trung gian **`MID | Source (<tên người>)`**: 17 lời gọi `IMPORTRANGE` ở `C2` · vùng `!A15:L` · 16 tab nguồn liệt kê ở cột `B`.
- **Tab Mapping `Vendor & Network Mapping` hàng 3** (tên cột có chữ): `Provider` · `No Transactions Per Vendor` · `Provider` · `%` · `Cash In Flow Time (+ Month)` · `Cash In Flow Time (Day)` · `Combine pl` · `CDT1` · `Vendor` · `Vendor`
- **`[Import]Report I General Ledger`**: bộ lọc `Filter = SC | Server Cost` *(A4:B4)*; 21 dòng có ngày ở cột A; 303 dòng có khoá `VD…-yyyymm` ở `AU`. Công thức `AU…BC` hàng 10: `=ArrayFormula(AP10:AP&"-"&AH10:AH)` ; `=AP10` ; `=if(AV10<>"",COUNTIF(AU10:AU,AU10),"")` ; `=if(and(AW10<>"",AW10>1),AW10-0,if(and(AW10="",AX9>1),AX9-1,1))` ; `=ArrayFormula(AU10:AU&"-No"&AX10:AX)` ; `=ArrayFormula(VLOOKUP(AY10:AY,{'CFA1 \| SC Platform Data Ledger'!C:C,'CFA1 \| SC Platform Data Ledger'!F:F},2,FALSE))` ; `=ArrayFormula(F10:F)` ; `=ArrayFormula(BA10:BA-AZ10:AZ)` ; `=ARRAYFORMULA(VLOOKUP(AV10:AV,'Vendor & Network Mapping'!$Y$4:$Z$21,2,FALSE))`
- **`CFA1 | SC Platform Data Ledger!R10`** (ITL ID): `=iferror(VLOOKUP(C10:C,{'[Import]Report I General Ledger'!AY:AY,'[Import]Report I General Ledger'!R:R},2,FALSE),"Ko tìm thấy")`

#### 1.1.4 · PS — sổ `1QRfU5gS36sA_P7987UWCY3T-0j_3PdkcwB2Su7nGJz0` (9 tab)

| Tab | Hàng lưới | Cột lưới |
|---|---|---|
| Source (Looker) | 104.280 | 26 |
| MID \| Source (AperoGroup_Payment ) | 12986 | 268 |
| CFA1 \| PS Platform Data Ledger | 1224 | 63 |
| CFA2 \| MID 1 \| PS Allocated Ledger | 8514 | 63 |
| CFA2 \| MID 2 \| PS Allocated Ledger | 3348 | 63 |
| CFA2 \| MID 3 \| PS Platform Data Ledger | 2079 | 63 |
| [Import]Report I General Ledger | 19238 | 93 |
| Vendor & Network Mapping | 140 | 34 |

- **Tab tháng `yyyymm`**: 0 tab *(đếm tên tab khớp `^\d{6}$`)*.
- **`Source (Looker)` hàng 1 (25 cột có tên)**: `date` · `pnl` · `category` · `partner` · `marketer` · `product_id` · `app_store_name` · `package_name` · `provider` · `sub_account_name` · `USD` · `VND` · `VND_ex` · `MID` · `Thời điểm bắt đầu sử dụng dịch vụ` · `Thời điểm kết thúc sử dụng dịch vụ` · `No Transactions Per Vendor` · `Vendor` · `CDT1` · `Network & Acc & CDT1` · `Partner Type` · `Network & Acc & CDT1 &Partner Type` · `Vendor ID` · `Vendor ID & No of Transactions` · `Provider&Network & Acc`
- **`Source (Looker)!A2`** = công thức *(cột A là công thức)*: `=ArrayFormula(DATE(LEFT('MID \| Source (AperoGroup_Payment )'!EB2:EB,4),right('MID \| Source (AperoGroup_Payment )'!EB2:EB,2),1))`
- Tab trung gian **`MID | Source (AperoGroup_Payment )`**: 11 lời gọi `IMPORTRANGE` ở `C2` · vùng `!A5:CQ` · 11 tab nguồn liệt kê ở cột `B`.
- **Tab Mapping `Vendor & Network Mapping` hàng 3** (tên cột có chữ): `Provider` · `No Transactions Per Vendor` · `Provider` · `%` · `Cash In Flow Time (+ Month)` · `Cash In Flow Time (Day)` · `Combine pl` · `CDT1` · `Vendor` · `Vendor`
- **`[Import]Report I General Ledger`**: bộ lọc `Filter = PS | Profit Share` *(A4:B4)*; 227 dòng có ngày ở cột A; 227 dòng có khoá `VD…-yyyymm` ở `AU`. Công thức `AU…BC` hàng 10: `=ArrayFormula(AP10:AP&"-"&AH10:AH)` ; `=AP10` ; `=if(AV10<>"",COUNTIF(AU10:AU,AU10),"")` ; `=if(and(AW10<>"",AW10>1),AW10-0,if(and(AW10="",AX9>1),AX9-1,1))` ; `=ArrayFormula(AU10:AU&"-No"&AX10:AX)` ; `=ArrayFormula(VLOOKUP(AY10:AY,{'CFA1 \| PS Platform Data Ledger'!C:C,'CFA1 \| PS Platform Data Ledger'!E:E},2,FALSE))` ; `=ArrayFormula(E10:E)` ; `=ArrayFormula(BA10:BA-AZ10:AZ)` ; `=ArrayFormula(VLOOKUP(AV10:AV,'Vendor & Network Mapping'!$X$4:$Y$21,2,FALSE))`
- **`CFA1 | PS Platform Data Ledger!R10`** (ITL ID): `=iferror(VLOOKUP(C10:C,{'[Import]Report I General Ledger'!AY:AY,'[Import]Report I General Ledger'!R:R},2,FALSE),"Ko tìm thấy")`

### 1.2 Hai sổ nguồn của SC · PS *(IMPORTRANGE)*

| Sổ | id | Số tab | Tab `yyyymm` | Tab `Data T…` | Tab `Server …` | Tab `Index…` | Tab `Chốt Audit…` | Tab `ty le share` |
|---|---|---|---|---|---|---|---|---|
| `Chi phí Service Apero` (nguồn SC) | 1rx3GLK0Uv8fS8t0uTVaxJF3gEb-HBKk9CMGYcvhjaDQ | 57 | 23 | 0 | 0 | 0 | 0 | 0 |
| `AperoGroup_Payment` (nguồn PS) | 1Z_nVRQwIn088VvZFG96KwCdtqDJix9lUgQ6Jvkxgwgs | 139 | 0 | 36 | 7 | 6 | 32 | 1 |

GI · OMC: ⛔ có sổ nguồn thứ hai — nguồn là **tab tháng dán xuất Looker** ngay trong sổ GI/OMC *(OMC: `Source (Looker)!A2` = `QUERY` gộp các tab tháng)*.

### 1.3 Cách ITL ID được gán *(đã đo — nguồn của §3)*

`MID3` cột `B` *(Diễn giải)* **= `<ID Payee>-<yyyymm>-No<n>`** trên **mọi** dòng có đủ `H` · `F` · `L` *(`H`=Mã đối tác · `F`=tháng · `L`=No Transactions Per Vendor; số dòng đủ khoá / số dòng đúng — bảng ở §3, cột "Dòng đủ" · "có `B` =")*. `CFA1!R` = `VLOOKUP(khoá, {Import!AY, Import!R})`; `Import!AU` = `AP & "-" & AH` *(= **Final ID Payee & "-" & Final thời điểm bắt đầu DV** của dòng ngân hàng)*, `AX` = thứ tự trong cùng khoá, `AY` = `AU & "-No" & AX`. ⇒ **ITL ID của PLT KHÔNG ghép bằng tiền/ngày; nó ghép bằng `ID Payee` + tháng dịch vụ + số thứ tự** — cả hai vế do kế toán điền ở khối Manual input của `ITL Ledge`. *(R2.15)*

### 1.4 Ứng viên "bộ thống kê để mapping"

| Ứng viên | Bằng chứng (tên tab · tiêu đề · công thức) | Sức mạnh |
|---|---|---|
| `Source (Looker)` (4 sổ) | Tiêu đề: `date · pnl · category · partner · … · USD · VND · VND_ex · MID …`; GI `Source (Looker)` 124.280 hàng lưới, OMC 131.000; `CFA1!E` = `SUMIFS('Source (Looker)'!K …)` (PE theo CDT1) | Mạnh về chữ "thống kê/Looker" (BI); ⛔ phải chỗ gán vendor |
| `Vendor & Network Mapping` / `Vendor & Channel Mapping` (4 sổ) | Tên có chữ `Mapping`; `Vlookup Table` ở hàng 1; `CFA1!E` VLOOKUP vào cột `N:O` · `N:Q` của nó; là nguồn của fixture `IX.VEN` (359 dòng) | Mạnh về chữ "mapping"; ⛔ phải số liệu thống kê |
| `[Import]Report I General Ledger` (4 sổ) | Có `Filter = <HD>` + cột `Vendor Transactions` · `PE Amount` · `PM Amount` · `Diff` · `MID 4 \| Name of Vendor` — bảng đối chiếu **PE (thống kê) ↔ PM (ngân hàng)** theo vendor-tháng | Yếu — ⛔ gọi là thống kê/mapping, nhưng là nơi so PE ↔ PM |

⇒ **Khuyến nghị**: hỏi chủ chọn 1 trong 2 dòng đầu. Cả hai đã đo ở bảng trên; ⛔ kết luận khi chỉ có bằng chứng tên gọi.

## 2 · Tên nhóm *(§6.2)*

| Tab MID3 | Hàng chi tiết (cột A ≠ rỗng, ≠ `TOTAL`) | Hàng `TOTAL yyyymm` | HD (cột D) — số giá trị khác nhau | HD (in nếu có trong fixture) | CDT1 (cột E) — số giá trị | CDT1 |
|---|---|---|---|---|---|---|
| GI | 408 | 11 | 1 | GI \| Gross Inflow | 1 | SHQ2 \| Headquarters2 |
| OMC | 890 | 10 | 1 | OMC \| Online Marketing Cost | 1 | SHQ2 \| Headquarters2 |
| SC | 749 | 9 | 1 | SC \| Server Cost | 1 | SHQ2 \| Headquarters2 |
| PS | 1215 | 9 | 1 | PS \| Profit Share | 1 | SHQ2 \| Headquarters2 |

Số dòng GL *(7.883 dòng có ngày ở tab `Report I General Ledger`)* theo **`Method` (AW)** và theo **Final HD (V)** — số đếm = DÒNG GL:

| Nhóm | Final HD (V) = HD nhóm | `Method` (AW) = `<nhóm> Ledger` | Dòng có Final HD = nhóm mà `Method` ≠ nhóm | Chiều Nợ (E>0, F=0) | Chiều Có (F>0, E=0) | ID Payee Final có dạng `VD<số>` |
|---|---|---|---|---|---|---|
| GI | 378 | 378 | 0 | 378 | 0 | 372 |
| OMC | 637 | 637 | 0 | 13 | 621 | 636 |
| SC | 367 | 367 | 0 | 5 | 362 | 366 |
| PS | 297 | 297 | 0 | 2 | 295 | 297 |
| API | 20 | 0 | 20 | 0 | 20 | 20 |

- `Method` khác: 4 nhãn khác — trong danh sách trắng repo: `By NOEM` 2335, `By GI` 1731, `#N/A ()` 63; còn 1653 dòng nhãn ngoài danh sách trắng *(⛔ in)*; `H1000 Ledger` 422.
- Final HD = mặc định R3.5 `OGA | GAC - Other`: **1383** dòng · rỗng **3** · HD khác ngoài 5 nhóm **4798** dòng.
- **Đếm chữ `API`/`PLATFORM`/`SERVER` ở vùng đã đọc** *(đếm Ô chứa từ nguyên; ⛔ in nội dung)*:

| Vùng | API | PLATFORM | SERVER |
|---|---|---|---|
| MID3 GI (A1:AH2100) | 0 | 2 | 0 |
| MID3 OMC (A1:AH2100) | 0 | 2 | 0 |
| MID3 SC (A1:AH2100) | 0 | 1 | 750 |
| MID3 PS (A1:AH2100) | 0 | 1 | 0 |
| GL (A10:AW) | 138 | 2 | 1186 |
| GL hàng 2 · 7 · 8 vùng CB:DD | 9 | 8 | 0 |
| GI · Source (Looker) tiêu đề | 0 | 0 | 0 |
| GI · tab Mapping hàng 3 | 0 | 0 | 0 |
| OMC · Source (Looker) tiêu đề | 0 | 0 | 0 |
| OMC · tab Mapping hàng 3 | 0 | 0 | 0 |
| SC · Source (Looker) tiêu đề | 0 | 0 | 0 |
| SC · tab Mapping hàng 3 | 0 | 0 | 0 |
| PS · Source (Looker) tiêu đề | 0 | 0 | 0 |
| PS · tab Mapping hàng 3 | 0 | 0 | 0 |

*Ghi chú: ô `API`/`SERVER` ở GL gồm cả ô HD (`SC | Server Cost`, `API | API`) lẫn Diễn giải ngân hàng; ⛔ coi là bằng chứng nhóm.*

**AS-IS lệch — công thức vùng ALLOCATED STATUS** *(đọc `FORMULA` hàng 10, cột đếm của từng nhóm: nó `COUNTIF` vào danh sách nào)*:

| Nhóm | Ô | `COUNTIF` đếm trên |
|---|---|---|
| HR | CD10 | Report I H1000 Ledge (HR Allocate HD) Y2025 \| For PL Report!R:R |
| GI | CI10 | $CF$10:$CF |
| OMC | CN10 | $CK$10:$CK |
| PS | CS10 | $CK$10:$CK |
| API | CX10 | $CK$10:$CK |
| SC | DC10 | $CZ$10:$CZ |

⇒ `PS` và `API` đếm "Đã/Cần được Allocate" trên **danh sách của OMC** (`$CK$10:$CK`) thay vì danh sách của chính nhóm — lỗi AS-IS *(⛔ chép — R4)*.

## 3 · R2.15 — dòng PLT nối về ngân hàng qua `ITL ID` *(§6.3)*

`mong` *(WO §6.3 / R2.15 "⚠ độ phủ chưa đo")*: mỗi dòng có `ITL#n` nối được 1 dòng GL; ⛔ ID lặp ở 2 dòng PLT; ⛔ ID trỏ > 1 dòng GL. Số đếm = DÒNG PLT (tab × tháng `F`); `id…` = ID phân biệt.

| Tab | Dòng PLT | Dòng có `ITL#n` | …nối được GL | Dòng `Ko tìm thấy` | Dòng ITL rỗng | ID trỏ >1 dòng GL | ID lặp >1 dòng PLT | Dòng đủ `H`·`F`·`L` | …có `B` = `H-F-No<L>` |
|---|---|---|---|---|---|---|---|---|---|
| GI | 408 | 232 | 232 | 176 | 0 | 0 | 0 | 408 | 408 |
| OMC | 890 | 331 | 331 | 559 | 0 | 0 | 0 | 890 | 890 |
| SC | 749 | 131 | 131 | 476 | 142 | 0 | 0 | 740 | 740 |
| PS | 1215 | 146 | 146 | 1069 | 0 | 0 | 0 | 1215 | 1215 |

GL: 7883 dòng có ngày · 7879 dòng có `ITL#n` · 7879 ID phân biệt · **0** ID trỏ >1 dòng GL · ID lặp giữa HAI tab PLT: **0**.

Khớp khoá nối *(trên dòng PLT nối được GL)* — đếm DÒNG:

| Tab | Nối được | ID Payee Final (GL AP) = `H` | Final svc_start (GL AH) = `F` | Final HD (GL V) = HD của tab | `Method` = `<tab> Ledger` |
|---|---|---|---|---|---|
| GI | 232 | 225 | 232 | 232 | 232 |
| OMC | 331 | 327 | 330 | 331 | 331 |
| SC | 131 | 115 | 129 | 131 | 131 |
| PS | 146 | 135 | 144 | 143 | 143 |

**Khoá lặp ⇒ `VLOOKUP` lấy dòng ĐẦU ⇒ có thể trỏ nhầm** *(orchestrator hỏi 02/12 theo giả thuyết khoá = Diễn giải; khoá thật đo ở §1.3 là `B` = `<Payee>-<yyyymm>-No<n>`, nên đo CẢ HAI)*:

| Tab | Khoá `B` phân biệt | Khoá `B` lặp > 1 dòng MID3 | Dòng MID3 nằm trong khoá lặp | …trong đó có ITL ID |
|---|---|---|---|---|
| GI | 408 | 0 | 0 | 0 |
| OMC | 890 | 0 | 0 | 0 |
| SC | 740 | 0 | 0 | 0 |
| PS | 1215 | 0 | 0 | 0 |

Diễn giải ở GL *(đếm theo chuỗi, ⛔ in)*: 7883 dòng có Diễn giải · **484** nhóm Diễn giải xuất hiện > 1 dòng · 3302 dòng GL nằm trong nhóm trùng · dòng MID3 có ITL ID nối vào dòng GL thuộc nhóm trùng: GI **131** · OMC **216** · SC **35** · PS **109**.

Chiều ngược lại — dòng GL thuộc nhóm *(Final HD)* mà MID3 của nhóm **có** / **⛔ có** dòng mang ITL ID đó *(độ phủ của PLT trên phía ngân hàng; đếm DÒNG GL)*:

| Nhóm | Dòng GL Final HD = nhóm | …có dòng MID3 cùng ITL ID | …⛔ có ở MID3 |
|---|---|---|---|
| GI | 378 | 232 | 146 |
| OMC | 637 | 331 | 306 |
| SC | 367 | 131 | 236 |
| PS | 297 | 143 | 154 |

Chi tiết tab × tháng *(cột `F` = tháng bắt đầu sử dụng dịch vụ)*:

| Tab | Tháng | Dòng | Có ITL# | Nối được GL | ID trỏ >1 GL | ID lặp >1 PLT |
|---|---|---|---|---|---|---|
| GI | 2025-02 | 36 | 21 | 21 | 0 | 0 |
| GI | 2025-03 | 36 | 25 | 25 | 0 | 0 |
| GI | 2025-04 | 36 | 24 | 24 | 0 | 0 |
| GI | 2025-05 | 36 | 25 | 25 | 0 | 0 |
| GI | 2025-06 | 36 | 20 | 20 | 0 | 0 |
| GI | 2025-07 | 36 | 26 | 26 | 0 | 0 |
| GI | 2025-08 | 36 | 21 | 21 | 0 | 0 |
| GI | 2025-09 | 36 | 15 | 15 | 0 | 0 |
| GI | 2025-10 | 36 | 18 | 18 | 0 | 0 |
| GI | 2025-11 | 42 | 12 | 12 | 0 | 0 |
| GI | 2025-12 | 42 | 25 | 25 | 0 | 0 |
| OMC | 2025-03 | 89 | 25 | 25 | 0 | 0 |
| OMC | 2025-04 | 89 | 25 | 25 | 0 | 0 |
| OMC | 2025-05 | 89 | 19 | 19 | 0 | 0 |
| OMC | 2025-06 | 89 | 16 | 16 | 0 | 0 |
| OMC | 2025-07 | 89 | 34 | 34 | 0 | 0 |
| OMC | 2025-08 | 89 | 29 | 29 | 0 | 0 |
| OMC | 2025-09 | 89 | 50 | 50 | 0 | 0 |
| OMC | 2025-10 | 89 | 46 | 46 | 0 | 0 |
| OMC | 2025-11 | 89 | 36 | 36 | 0 | 0 |
| OMC | 2025-12 | 89 | 51 | 51 | 0 | 0 |
| PS | 2025-04 | 135 | 19 | 19 | 0 | 0 |
| PS | 2025-05 | 135 | 19 | 19 | 0 | 0 |
| PS | 2025-06 | 135 | 22 | 22 | 0 | 0 |
| PS | 2025-07 | 135 | 22 | 22 | 0 | 0 |
| PS | 2025-08 | 135 | 24 | 24 | 0 | 0 |
| PS | 2025-09 | 135 | 14 | 14 | 0 | 0 |
| PS | 2025-10 | 135 | 14 | 14 | 0 | 0 |
| PS | 2025-11 | 135 | 11 | 11 | 0 | 0 |
| PS | 2025-12 | 135 | 1 | 1 | 0 | 0 |
| SC | 2025-04 | 61 | 4 | 4 | 0 | 0 |
| SC | 2025-05 | 61 | 4 | 4 | 0 | 0 |
| SC | 2025-06 | 61 | 6 | 6 | 0 | 0 |
| SC | 2025-07 | 93 | 21 | 21 | 0 | 0 |
| SC | 2025-08 | 93 | 28 | 28 | 0 | 0 |
| SC | 2025-09 | 93 | 30 | 30 | 0 | 0 |
| SC | 2025-10 | 92 | 23 | 23 | 0 | 0 |
| SC | 2025-11 | 93 | 15 | 15 | 0 | 0 |
| SC | 2025-12 | 93 | 0 | 0 | 0 | 0 |
| SC | None | 9 | 0 | 0 | 0 | 0 |

Cặp ngân hàng ↔ PLT: số tiền và ngày *(đặc trưng thêm R3.7; đếm CẶP đã nối; tiền so bằng giá trị tuyệt đối ± 0,01 khi cùng tiền tệ)*:

| Tab | Cùng tiền tệ | Khác tiền tệ | Tiền ngân hàng = `PM Amount` | Tiền lệch | `\|ngày − PM Cash Date\|` = 0 | 1–3 | 4–7 | >7 | không có ngày |
|---|---|---|---|---|---|---|---|---|---|
| GI | 212 | 20 | 212 | 0 | 162 | 0 | 0 | 70 | 0 |
| OMC | 314 | 17 | 311 | 3 | 331 | 0 | 0 | 0 | 0 |
| SC | 116 | 15 | 116 | 0 | 131 | 0 | 0 | 0 | 0 |
| PS | 133 | 13 | 0 | 133 | 60 | 0 | 0 | 0 | 86 |

## 4 · R3.7 — quy nạp rule `đặc trưng ngân hàng ⇒ nhóm PLT / vendor` *(§6.4)*

**Cách làm** *(GIẢ ĐỊNH ghi ở §10)*: nhãn đích = **Final HD** của dòng GL ↔ nhóm PLT *(đã đo 100% trùng `Method` ở §2)* và **ID Payee Final** = vendor *(khoá nối ở §1.3)*; đặc trưng = `chieu` · `tien_te` · `tk`(băm) · `dang_so` · `ngay` (đầu 1–10 / giữa 11–20 / cuối 21+) · `tok` (token + bigram Diễn giải — §3 WO; lạ ⇒ băm); ⛔ `source_loai` *(GL ⛔ có cột Source)*. Tháng = **tháng ngày chứng từ** của dòng ngân hàng. Tập: HỌC 2024-10…2025-09 · GIỮ 2025-10…2025-12 · THÊM ≥ 2026-01 *(KIỂM THÊM, ⛔ chọn rule)*. Ngưỡng QC-1: `ho_tro_hoc ≥ 5`, thuần 100%, `ho_tro_giu ≥ 1`, `khop_giu = ho_tro_giu`.

Dòng loại khỏi tập học *(Final = mặc định R3.5 / rỗng)*: mặc định **1383** · rỗng **3**. Số DÒNG GL dùng: HỌC **3160** · GIỮ **1332** · THÊM **2005**.

### 4.1 Nhãn = nhóm PLT *(đếm: rule · dòng GL)*

| Nhóm | Dòng HỌC nhãn này | Rule thuần ở HỌC | ĐỦ ĐIỀU KIỆN BẬT | CHƯA KIỂM ĐƯỢC (`ho_tro_giu`=0) | TRƯỢT | Dòng GIỮ nhãn | …phủ bởi rule ĐỦ | …còn cho người | Dòng THÊM nhãn | …phủ | …còn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GI | 217 | 8 | 7 | 1 | 0 | 59 | 49 | 10 | 102 | 62 | 40 |
| OMC | 254 | 18 | 8 | 6 | 4 | 138 | 29 | 109 | 245 | 30 | 215 |
| SC | 103 | 6 | 4 | 0 | 2 | 107 | 50 | 57 | 157 | 62 | 95 |
| PS | 167 | 9 | 1 | 7 | 1 | 48 | 1 | 47 | 82 | 0 | 82 |
| API | 13 | 0 | 0 | 0 | 0 | 4 | 0 | 4 | 3 | 0 | 3 |

`API`: HỌC chỉ có 13 dòng GL ⇒ không đủ ngưỡng 5 để có rule *(Đ3: ⛔ coi là đạt)*.

### 4.2 Nhãn = vendor *(= ID Payee Final, dạng `VD<số>`; chỉ dòng thuộc 4 nhóm)*

Dòng loại khỏi tập học *(ID Payee Final = mặc định R3.5 `VD0`)*: **78**. Dòng dùng: HỌC **714** · GIỮ **325** · THÊM **554** · vendor phân biệt: **97** · vendor có ≥ 5 dòng HỌC *(đủ ngưỡng để có rule)*: **42** · kết quả rule: ĐỦ **15** · CHƯA KIỂM ĐƯỢC **19** · TRƯỢT **15** · dòng GIỮ 325, phủ bởi rule ĐỦ **57** · dòng THÊM 554, phủ **65**.

`network`: trong `IX.VEN` có 29 cặp (tab, vendor) mang tên network; **26** có đúng 1 network, **3** có > 1 ⇒ `(tab, vendor, network)` suy từ vendor *(không học thêm)* cho 26 cặp; 3 cặp cần đặc trưng khác *(chưa đo được — GL ⛔ có Source/network)*.

## 5 · R3.8 — độ thuần `vendor ⇒ giá trị` *(§6.5)*

Vendor = ID Payee Final của dòng GL thuộc 4 nhóm *(dạng `VD<số>`, ⛔ `VD0` mặc định R3.5)*: 1593 dòng · 97 vendor phân biệt. Tháng = **Final thời điểm bắt đầu DV** *(cùng đồng hồ với `F` của PLT)*; 52 dòng có tháng ngoài vùng HỌC/GIỮ/THÊM bị bỏ. Giá trị mặc định R3.5 bị loại. Số đếm = VENDOR.

| Giá trị | Vendor có giá trị | …có dòng HỌC | Thuần ở HỌC (đúng 1 giá trị) | …giữ nguyên ở GIỮ | …ĐỔI ở GIỮ | …CHƯA KIỂM ĐƯỢC (⛔ dòng GIỮ) | Không thuần ở HỌC | Chỉ có ở GIỮ |
|---|---|---|---|---|---|---|---|---|
| vendor ⇒ HD (Final) | 97 | 75 | 67 | 27 | 7 | 33 | 8 | 9 |
| vendor ⇒ Loại GD (Final) | 30 | 21 | 21 | 11 | 0 | 10 | 0 | 6 |
| vendor ⇒ CDT1 (Final) | 89 | 64 | 50 | 12 | 12 | 26 | 14 | 9 |
| vendor ⇒ Payee (băm) — TẦM THƯỜNG (vendor = payee) | 97 | 75 | 75 | 41 | 0 | 34 | 0 | 9 |

Vendor xuất hiện ở **> 1 nhóm** PLT: **17** *(⇒ `vendor ⇒ HD` KHÔNG thuần theo định nghĩa; HD PHẢI đi kèm network/tab)*. `vendor ⇒ HD` ở phía PLT (cột D của MID3) là TẦM THƯỜNG: mỗi tab đúng 1 HD *(§2)*.

## 6 · R3.9 — chiều Nợ/Có × tab × dấu PE/PM Amount *(§6.6)*

Chiều lấy từ dòng GL nối qua `ITL ID` *(Nợ = `PS Nợ` > 0 ∧ `PS Có` = 0; Có ngược lại; `chua_noi` = dòng PLT ⛔ ITL ID nối được)*; dấu `PE Amount` (O) · `PM Amount` (P): `+ − 0` · `rong` (ô trống) · `chu` (ô chữ/lỗi). Đếm = DÒNG PLT.

| Tab | Chiều | Dấu PE | Dấu PM | Số dòng |
|---|---|---|---|---|
| GI | NO | + | + | 176 |
| GI | NO | 0 | + | 56 |
| GI | chua_noi | + | chu | 104 |
| GI | chua_noi | 0 | chu | 72 |
| OMC | CO | + | + | 67 |
| OMC | CO | 0 | + | 254 |
| OMC | KHAC | + | 0 | 1 |
| OMC | KHAC | 0 | 0 | 2 |
| OMC | NO | + | 0 | 2 |
| OMC | NO | 0 | 0 | 5 |
| OMC | chua_noi | + | chu | 14 |
| OMC | chua_noi | 0 | chu | 545 |
| PS | CO | + | + | 138 |
| PS | CO | + | 0 | 4 |
| PS | CO | 0 | + | 4 |
| PS | chua_noi | + | chu | 44 |
| PS | chua_noi | - | chu | 3 |
| PS | chua_noi | 0 | chu | 392 |
| PS | chua_noi | rong | chu | 630 |
| SC | CO | + | + | 61 |
| SC | CO | 0 | + | 70 |
| SC | chua_noi | + | chu | 178 |
| SC | chua_noi | + | rong | 36 |
| SC | chua_noi | 0 | chu | 298 |
| SC | chua_noi | 0 | rong | 97 |
| SC | chua_noi | chu | rong | 9 |

Toàn bộ dòng GL theo nhóm *(Final HD)* và chiều tiền *(đếm DÒNG GL, không chỉ dòng đã nối)*:

| Nhóm | Dòng GL | Nợ | Có | Khác |
|---|---|---|---|---|
| GI | 378 | 378 | 0 | 0 |
| OMC | 637 | 13 | 621 | 3 |
| SC | 367 | 5 | 362 | 0 |
| PS | 297 | 2 | 295 | 0 |
| API | 20 | 0 | 20 | 0 |

*(Nợ/Có theo cột `PS Nợ`/`PS Có` của sổ; ⛔ gán nghĩa "thu/chi" — GI gần như toàn Nợ, ba nhóm chi phí gần như toàn Có.)*

## 7 · R4.9 — vendor/network/tài khoản MID3 ⛔ có trong `IX.VEN` *(§6.7)*

| Tab | Vendor phân biệt ở MID3 (cột H) | …⛔ có trong IX.VEN (mã `VD…`) | …tên ⛔ phải mã VD (chỉ đếm) |
|---|---|---|---|
| GI | 19 | 0 | 0 |
| OMC | 21 | 0 | 0 |
| SC | 10 | 0 | 0 |
| PS | 53 | 0 | 0 |

Phía ngân hàng *(ID Payee Final của dòng GL có Final HD = HD của tab; ⛔ `VD0` mặc định)* so với `IX.VEN` của cùng tab:

| Tab | Vendor phân biệt ở GL | …⛔ có trong IX.VEN (mã `VD…`) | Dòng GL mang vendor ngoài IX.VEN | Dòng GL có Payee Final ⛔ dạng `VD<số>` (chỉ đếm) |
|---|---|---|---|---|
| GI | 23 | VD108, VD418, VD654, VD68, VD872, VD893 | 26 | 6 |
| OMC | 26 | VD336, VD421, VD52, VD529, VD606, VD69, VD811 | 16 | 1 |
| SC | 25 | VD108, VD125, VD162, VD324, VD428, VD45, VD526, VD53, VD58, VD606, VD62, VD68, VD729, VD79, VD813 | 77 | 1 |
| PS | 46 | VD134, VD543, VD70, VD820, VD855, VD856, VD889, VD891, VD892, VD903 | 25 | 0 |

Network / tài khoản: MID3 **⛔ có** cột network/tài khoản *(`AG`·`AH` = `Vendor Name`·`Network & Acc` là lỗi `#REF!`/`#N/A` ở bản `[COPY]`: 0 giá trị dùng được)* ⇒ đo từ `Source (Looker)` của từng sổ:

| Tab | Dòng có network/channel/provider | Giá trị phân biệt | …⛔ có trong fixture IX.VEN | Tài khoản phân biệt | …⛔ có trong fixture |
|---|---|---|---|---|---|
| GI | 112.373 | 5 | 0 giá trị (0 dòng) | 24 | 9 giá trị (3602 dòng) |
| OMC | 110.079 | 14 | 0 giá trị (0 dòng) | 4 | n/a — fixture ⛔ mang tài khoản của OMC |
| SC | 326 | 10 | n/a — fixture ⛔ mang network của SC | 0 | n/a — fixture ⛔ mang tài khoản của SC |
| PS | 0 | 0 | n/a — fixture ⛔ mang network của PS | 0 | n/a — fixture ⛔ mang tài khoản của PS |

*PS: `Source (Looker)` ở bản `[COPY]` 0 dòng có provider (IMPORTRANGE đứt) ⇒ PS **CHƯA ĐO ĐƯỢC** network/tài khoản. SC: 326 dòng, fixture cố ý ⛔ mang provider. OMC: cột J của `Source (Looker)` là `channel_account_currency` (tiền tệ), ⛔ phải tài khoản.*

## 8 · Rule ỨNG VIÊN

### 8.1 ĐỦ ĐIỀU KIỆN BẬT — 35 rule

| Mã | Điều kiện | ⇒ Nhãn | hoc (khớp/hỗ trợ) | giữ (khớp/hỗ trợ) | thêm (khớp/hỗ trợ) |
|---|---|---|---|---|---|
| PLT-TAB-GI-01 | `tk=h:2973b07bbe` ∧ `tok=h:5f03eee49f` | GI | 92/92 | 16/16 | 4/4 |
| PLT-TAB-GI-02 | `tok=h:20bee89523` | GI | 63/63 | 19/19 | 12/12 |
| PLT-TAB-GI-03 | `tk=h:6b49d90bb4` ∧ `tok=h:5f03eee49f` | GI | 17/17 | 11/11 | 18/18 |
| PLT-TAB-GI-04 | `chieu=NO` ∧ `tok=h:e0a1816677` | GI | 13/13 | 6/6 | 8/8 |
| PLT-TAB-GI-06 | `chieu=NO` ∧ `tok=h:016cbf99f1` | GI | 21/21 | 4/4 | 11/14 |
| PLT-TAB-GI-07 | `tok=h:e3976b7c65` | GI | 15/15 | 6/6 | 13/14 |
| PLT-TAB-GI-08 | `dang_so=le` ∧ `ngay=dau` ∧ `tok=h:64b8b68849` | GI | 16/16 | 2/2 | 1/2 |
| PLT-TAB-OMC-02 | `chieu=CO` ∧ `tk=h:74cbbcea9f` ∧ `tok=h:d632b48a9c` | OMC | 40/40 | 5/5 | 7/8 |
| PLT-TAB-OMC-03 | `tok=h:a10e28eb19` | OMC | 36/36 | 3/3 | 0/0 |
| PLT-TAB-OMC-04 | `tok=SEARCH` | OMC | 26/26 | 1/1 | 0/0 |
| PLT-TAB-OMC-06 | `chieu=CO` ∧ `tok=TIKTOK` | OMC | 42/42 | 10/10 | 14/14 |
| PLT-TAB-OMC-07 | `tok=h:f0cb00d723` | OMC | 6/6 | 4/4 | 2/2 |
| PLT-TAB-OMC-12 | `chieu=CO` ∧ `tok=META` | OMC | 20/20 | 9/9 | 12/13 |
| PLT-TAB-OMC-13 | `chieu=CO` ∧ `tok=APPLOVIN` | OMC | 8/8 | 2/2 | 2/2 |
| PLT-TAB-OMC-15 | `tk=h:b7df3cb2e8` ∧ `tok=APPLE` | OMC | 20/20 | 3/3 | 0/0 |
| PLT-TAB-SC-01 | `tien_te=USD` ∧ `tok=h:131159098b` | SC | 40/40 | 32/32 | 37/37 |
| PLT-TAB-SC-02 | `tok=h:ba0a74f45c` | SC | 16/16 | 3/3 | 10/10 |
| PLT-TAB-SC-03 | `tok=h:f1f536a83f` | SC | 14/14 | 9/9 | 10/10 |
| PLT-TAB-SC-05 | `tok=h:bdebc7bce4` | SC | 7/7 | 7/7 | 8/8 |
| PLT-TAB-PS-06 | `tok=h:9d7f845f2b` | PS | 13/13 | 1/1 | 0/0 |
| PLT-VEN-VD108-01 | `tok=h:a10e28eb19` | VD108 | 36/36 | 3/3 | 0/0 |
| PLT-VEN-VD108-02 | `tok=SEARCH` | VD108 | 26/26 | 1/1 | 0/0 |
| PLT-VEN-VD108-03 | `chieu=CO` ∧ `tok=APPLE` | VD108 | 29/29 | 3/3 | 1/1 |
| PLT-VEN-VD125-01 | `tok=h:e627593a13` | VD125 | 6/6 | 2/2 | 2/3 |
| PLT-VEN-VD178-01 | `tok=h:66f1ae4775` | VD178 | 8/8 | 1/1 | 0/0 |
| PLT-VEN-VD341-01 | `chieu=NO` ∧ `ngay=cuoi` ∧ `tok=GOOGLE` | VD341 | 49/49 | 20/20 | 27/32 |
| PLT-VEN-VD444-01 | `tok=h:aa27636e35` | VD444 | 50/50 | 7/7 | 11/11 |
| PLT-VEN-VD467-01 | `tok=h:883387e229` | VD467 | 5/5 | 1/1 | 0/0 |
| PLT-VEN-VD57-01 | `tok=UNITY` | VD57 | 21/21 | 3/3 | 3/4 |
| PLT-VEN-VD58-01 | `tok=h:51e6e9614d` | VD58 | 29/29 | 3/3 | 8/10 |
| PLT-VEN-VD58-03 | `tok=h:e206a028eb` | VD58 | 6/6 | 3/3 | 3/5 |
| PLT-VEN-VD59-01 | `chieu=CO` ∧ `tok=APPLOVIN` | VD59 | 8/8 | 2/2 | 1/2 |
| PLT-VEN-VD61-02 | `tk=h:01c8ab1599` ∧ `tok=h:f12db306c5` | VD61 | 18/18 | 6/6 | 4/8 |
| PLT-VEN-VD654-01 | `chieu=CO` ∧ `tok=h:e0a1816677` | VD654 | 16/16 | 5/5 | 7/8 |
| PLT-VEN-VD654-02 | `tk=h:74cbbcea9f` ∧ `tok=FACEBOOK` | VD654 | 5/5 | 1/1 | 3/3 |

### 8.2 CHƯA KIỂM ĐƯỢC (`ho_tro_giu` = 0 — Đ3) — 33 rule

| Mã | Điều kiện | ⇒ Nhãn | hoc (khớp/hỗ trợ) | giữ (khớp/hỗ trợ) | thêm (khớp/hỗ trợ) |
|---|---|---|---|---|---|
| PLT-TAB-GI-05 | `tok=h:f417cafc90` | GI | 19/19 | 0/0 | 0/0 |
| PLT-TAB-OMC-01 | `dang_so=le` ∧ `tok=h:e0ce4b8163` | OMC | 71/71 | 0/0 | 0/0 |
| PLT-TAB-OMC-08 | `tok=h:94c7d43bbf` | OMC | 6/6 | 0/0 | 0/0 |
| PLT-TAB-OMC-09 | `tok=h:dcdac6e3af` | OMC | 5/5 | 0/0 | 0/0 |
| PLT-TAB-OMC-16 | `tk=h:6babf69bd8` ∧ `tok=NATIVEX` | OMC | 5/5 | 0/0 | 0/0 |
| PLT-TAB-OMC-17 | `ngay=cuoi` ∧ `tk=h:01c8ab1599` ∧ `tok=h:b2a0e8e945` | OMC | 5/5 | 0/0 | 0/0 |
| PLT-TAB-OMC-18 | `ngay=cuoi` ∧ `tien_te=HKD` ∧ `tok=h:bffe1175c3` | OMC | 5/5 | 0/0 | 0/0 |
| PLT-TAB-PS-02 | `ngay=cuoi` ∧ `tk=h:6babf69bd8` ∧ `tok=h:f12db306c5` | PS | 46/46 | 0/0 | 0/0 |
| PLT-TAB-PS-03 | `tok=h:e8c0623f74` | PS | 18/18 | 0/0 | 0/0 |
| PLT-TAB-PS-04 | `tok=h:e36fba8ba3` | PS | 15/15 | 0/0 | 0/0 |
| PLT-TAB-PS-05 | `tok=h:bdebcee7cf` | PS | 14/14 | 0/0 | 2/4 |
| PLT-TAB-PS-07 | `tok=h:9f308f9eb7` | PS | 15/15 | 0/0 | 16/23 |
| PLT-TAB-PS-08 | `tok=h:bd7ae524b3` | PS | 7/7 | 0/0 | 2/2 |
| PLT-TAB-PS-09 | `tok=h:d11a1dcdd2` | PS | 6/6 | 0/0 | 0/0 |
| PLT-VEN-VD109-01 | `tok=h:bd3789231d` | VD109 | 24/24 | 0/0 | 0/0 |
| PLT-VEN-VD109-02 | `tok=PHI MINTEGRAL` | VD109 | 6/6 | 0/0 | 0/0 |
| PLT-VEN-VD109-03 | `ngay=cuoi` ∧ `tok=h:95edebbd08` | VD109 | 7/7 | 0/0 | 0/0 |
| PLT-VEN-VD126-01 | `tok=h:326fc4e0ac` | VD126 | 5/5 | 0/0 | 0/0 |
| PLT-VEN-VD128-01 | `tok=h:d11a1dcdd2` | VD128 | 6/6 | 0/0 | 0/0 |
| PLT-VEN-VD130-01 | `tok=h:f44566f2c6` | VD130 | 6/6 | 0/0 | 0/0 |
| PLT-VEN-VD322-01 | `tok=h:e6e88c5fcc` | VD322 | 9/9 | 0/0 | 2/2 |
| PLT-VEN-VD326-01 | `tok=h:770cd37ff4` | VD326 | 9/9 | 0/0 | 0/0 |
| PLT-VEN-VD328-01 | `tok=h:b3cc60ee60` | VD328 | 9/9 | 0/0 | 0/0 |
| PLT-VEN-VD336-01 | `tok=h:ec318e5151` | VD336 | 6/6 | 0/0 | 1/1 |
| PLT-VEN-VD424-01 | `tok=h:818048cc94` | VD424 | 8/8 | 0/0 | 0/0 |
| PLT-VEN-VD429-01 | `tok=h:950caebbed` | VD429 | 8/8 | 0/0 | 0/0 |
| PLT-VEN-VD430-01 | `tok=h:b12946ebc2` | VD430 | 5/5 | 0/0 | 1/1 |
| PLT-VEN-VD62-02 | `tk=h:6babf69bd8` ∧ `tok=h:eb275db9ee` | VD62 | 6/6 | 0/0 | 0/0 |
| PLT-VEN-VD63-01 | `tok=h:caf2113f1b` | VD63 | 9/9 | 0/0 | 0/0 |
| PLT-VEN-VD64-01 | `tok=h:ec14793676` | VD64 | 11/11 | 0/0 | 1/1 |
| PLT-VEN-VD74-01 | `tok=h:b0464b4334` | VD74 | 5/5 | 0/0 | 0/0 |
| PLT-VEN-VD77-01 | `tok=h:e12d1a18bd` | VD77 | 5/5 | 0/0 | 0/0 |
| PLT-VEN-VD99-01 | `tok=h:94c7d43bbf` | VD99 | 6/6 | 0/0 | 0/0 |

### 8.3 TRƯỢT — 22 rule *(thuần 100% ở HỌC nhưng GIỮ sai; đầy đủ ở `ung_vien_kt2.json`)*

## 9 · Từ khoá hạt giống có phủ *(để chủ duyệt lại từng từ)*

Hạt giống = WO §3 + token trong tên vendor/network `IX.VEN`: **71** từ. Số = DÒNG GL *(thuộc 5 nhóm + HD khác, ⛔ mặc định/rỗng)* có token ở Diễn giải:

| Từ | Dòng GL có từ |
|---|---|
| CHARGE | 1598 |
| PAYMENT | 919 |
| PHI | 716 |
| KHOAN | 410 |
| CHUYEN | 409 |
| GOOGLE | 361 |
| LUONG | 221 |
| LAI | 201 |
| CHUYEN KHOAN | 197 |
| NGOAI TE | 190 |
| FEE | 144 |
| THUE | 134 |
| THU | 129 |
| CHARGE GOOGLE | 123 |
| BHXH | 91 |
| APPLE | 90 |
| GOOGLE PAYMENT | 75 |
| TIKTOK | 75 |
| NOP | 71 |
| TAM UNG | 71 |
| PAYONEER | 70 |
| META | 69 |
| PAYMENT PHI | 63 |
| THU PHI | 62 |
| HOAN | 48 |
| PHI TIKTOK | 48 |
| TNCN | 43 |
| THUE TNCN | 37 |
| FEE PAYMENT | 35 |
| ADS | 34 |
| FACEBOOK | 34 |
| QUY | 34 |
| TRANSFER | 33 |
| UNITY | 32 |
| NOP THUE | 29 |
| PHI CHUYEN | 29 |
| RUT | 28 |
| STORE | 28 |
| APPLE SEARCH | 27 |
| SEARCH | 27 |
| SEARCH ADS | 27 |
| INTEREST | 26 |
| PHI FACEBOOK | 25 |
| VAT | 21 |
| APPLOVIN | 19 |
| PHI UNITY | 19 |
| VAT FEE | 18 |
| CHARGE META | 14 |
| PHI GOOGLE | 14 |
| DICH VU | 13 |
| ADJUST | 11 |
| BHYT | 11 |
| GOOGLE GOOGLE | 11 |
| REFUND | 11 |
| MICROSOFT | 10 |
| NATIVEX | 10 |
| PHI APPLOVIN | 10 |
| BIGO | 9 |
| BYTEDANCE | 9 |
| PHI BIGO | 9 |
| AWS | 8 |
| MICROSOFT STORE | 8 |
| GTGT | 7 |
| MINTEGRAL | 7 |
| PHI MINTEGRAL | 6 |
| THUE GTGT | 6 |
| PHI APPLE | 5 |
| PHI THUE | 5 |
| APPLE PHI | 4 |
| HOAN THUE | 4 |
| INVOICE | 4 |
| IRONSOURCE | 4 |
| THU LAI | 4 |
| TNCN CHUYEN | 4 |
| CHARGE ADJUST | 3 |
| CHARGE APPLE | 3 |
| PHI NOP | 3 |
| GTGT THUE | 2 |
| KHOAN GOOGLE | 2 |
| MICROSOFT MICROSOFT | 2 |
| PHI ADJUST | 2 |
| PHI TAPJOY | 2 |
| TAPJOY | 2 |
| TAPJOY UNITY | 2 |
| TIKTOK NATIVEX | 2 |
| VAT PHI | 2 |
| APPLE APPLE | 1 |
| APPLE STORE | 1 |
| APPSFLYER | 1 |
| CHARGE FACEBOOK | 1 |
| KWAI | 1 |
| KWAI NATIVEX | 1 |
| MINTEGRAL NATIVEX | 1 |
| PAYMENT INVOICE | 1 |
| PAYMENT REFUND | 1 |
| PAYMENT TRANSFER | 1 |
| PHI KWAI | 1 |
| PHI NATIVEX | 1 |
| PHI VAT | 1 |
| QUY CHUYEN | 1 |
| SWIFT | 1 |
| TAX | 1 |
| TNCN THUE | 1 |

### Từ NGOÀI hạt giống dùng trong rule *(chờ chủ duyệt — chỉ dạng băm, ⛔ in chữ)*

[Unverified] `thuật ngữ chung` hay `tên riêng` — máy ⛔ phân biệt được; cột `số TK` (số tài khoản ngân hàng phân biệt có dòng chứa từ) CHỈ là gợi ý *(từ chung thường rải nhiều TK)*.

| Băm | Độ dài chữ | Cụm 2 từ? | Dòng GL có từ | Số TK |
|---|---|---|---|---|
| h:016cbf99f1 | 3 | không | 138 | 10 |
| h:131159098b | 5 | không | 112 | 5 |
| h:20bee89523 | 11 | có | 94 | 3 |
| h:305a48e06d | 3 | không | 175 | 3 |
| h:326fc4e0ac | 7 | có | 5 | 1 |
| h:4a88fa6789 | 5 | không | 994 | 23 |
| h:4f345007a1 | 10 | có | 172 | 1 |
| h:51e6e9614d | 12 | có | 42 | 3 |
| h:56f1271b2f | 6 | không | 15 | 4 |
| h:5f03eee49f | 2 | không | 230 | 10 |
| h:64b8b68849 | 4 | không | 148 | 5 |
| h:66f1ae4775 | 9 | có | 9 | 2 |
| h:6b5d9ae2c9 | 5 | không | 10 | 1 |
| h:770cd37ff4 | 11 | có | 9 | 2 |
| h:818048cc94 | 6 | không | 8 | 1 |
| h:883387e229 | 17 | có | 6 | 2 |
| h:94c7d43bbf | 12 | có | 6 | 1 |
| h:950caebbed | 14 | có | 8 | 1 |
| h:95edebbd08 | 13 | có | 8 | 2 |
| h:9d7f845f2b | 6 | có | 14 | 3 |
| h:9f308f9eb7 | 3 | không | 38 | 3 |
| h:a10e28eb19 | 16 | có | 39 | 2 |
| h:aa27636e35 | 8 | không | 75 | 1 |
| h:b0464b4334 | 8 | có | 5 | 1 |
| h:b12946ebc2 | 3 | không | 6 | 2 |
| h:b2a0e8e945 | 10 | có | 365 | 8 |
| h:b3cc60ee60 | 12 | có | 9 | 2 |
| h:b814f60ba7 | 8 | có | 6 | 2 |
| h:ba0a74f45c | 16 | có | 29 | 1 |
| h:bd3789231d | 11 | không | 24 | 1 |
| h:bd7ae524b3 | 4 | không | 9 | 4 |
| h:bdebc7bce4 | 10 | có | 22 | 2 |
| h:bdebcee7cf | 3 | không | 18 | 3 |
| h:bffe1175c3 | 10 | có | 481 | 18 |
| h:c65ca64554 | 3 | không | 181 | 11 |
| h:caf2113f1b | 10 | có | 9 | 2 |
| h:d11a1dcdd2 | 6 | có | 6 | 1 |
| h:d30d028c59 | 6 | không | 13 | 3 |
| h:d632b48a9c | 7 | không | 203 | 11 |
| h:d82461c10b | 7 | không | 14 | 3 |
| h:dc6d95c0ec | 9 | có | 20 | 3 |
| h:dcdac6e3af | 8 | có | 5 | 1 |
| h:e0a1816677 | 14 | có | 56 | 2 |
| h:e0ce4b8163 | 9 | có | 79 | 1 |
| h:e12d1a18bd | 7 | có | 5 | 1 |
| h:e17eef8b7f | 8 | có | 11 | 2 |
| h:e206a028eb | 6 | không | 14 | 4 |
| h:e36fba8ba3 | 8 | có | 15 | 1 |
| h:e3976b7c65 | 11 | không | 35 | 4 |
| h:e59720c9e5 | 3 | không | 20 | 3 |
| h:e627593a13 | 7 | không | 11 | 2 |
| h:e6e88c5fcc | 8 | có | 11 | 2 |
| h:e8c0623f74 | 8 | có | 18 | 1 |
| h:eb275db9ee | 14 | có | 26 | 5 |
| h:ec14793676 | 17 | có | 12 | 1 |
| h:ec318e5151 | 13 | có | 7 | 2 |
| h:f0cb00d723 | 9 | có | 12 | 1 |
| h:f12db306c5 | 5 | không | 1046 | 25 |
| h:f1f536a83f | 6 | không | 33 | 5 |
| h:f417cafc90 | 7 | có | 19 | 2 |
| h:f44566f2c6 | 10 | có | 6 | 1 |

## 10 · `mong` → `đo` *(Đ5 — khai trước, NO cả hai chiều; khác ⇒ công cụ thoát ≠ 0 và ⛔ ghi tệp)*

| Phép đo | mong (khai trong mã) | đo | Kết |
|---|---|---|---|
| mid3_dong_chi_tiet | {'GI': 408, 'OMC': 890, 'SC': 749, 'PS': 1215} | {'GI': 408, 'OMC': 890, 'SC': 749, 'PS': 1215} | khớp |
| mid3_dong_total | {'GI': 11, 'OMC': 10, 'SC': 9, 'PS': 9} | {'GI': 11, 'OMC': 10, 'SC': 9, 'PS': 9} | khớp |
| mid3_co_itl | {'GI': 232, 'OMC': 331, 'SC': 131, 'PS': 146} | {'GI': 232, 'OMC': 331, 'SC': 131, 'PS': 146} | khớp |
| gl_dong_co_ngay | 7883 | 7883 | khớp |
| gl_method | {'GI Ledger': 378, 'OMC Ledger': 637, 'SC Ledger': 367, 'PS Ledger': 297, 'H1000 Ledger': 422, 'API Ledger': 0} | {'GI Ledger': 378, 'OMC Ledger': 637, 'SC Ledger': 367, 'PS Ledger': 297, 'API Ledger': 0, 'H1000 Ledger': 422} | khớp |
| gl_final_hd | {'GI': 378, 'OMC': 637, 'SC': 367, 'PS': 297, 'API': 20} | {'GI': 378, 'OMC': 637, 'SC': 367, 'PS': 297, 'API': 20} | khớp |
| gl_final_hd_mac_dinh | 1383 | 1383 | khớp |
| khoa_noi_dong_B | {'GI': 408, 'OMC': 890, 'SC': 740, 'PS': 1215} | {'GI': 408, 'OMC': 890, 'SC': 740, 'PS': 1215} | khớp |
| khoa_B_du_H_F_L | {'GI': 408, 'OMC': 890, 'SC': 740, 'PS': 1215} | {'GI': 408, 'OMC': 890, 'SC': 740, 'PS': 1215} | khớp |
| mid3_o_cong_thuc_A_AD_hang_ge9 | {'GI': 0, 'OMC': 0, 'SC': 0, 'PS': 0} | {'GI': 0, 'OMC': 0, 'SC': 0, 'PS': 0} | khớp |
| mid3_o_importrange | {'GI': 0, 'OMC': 0, 'SC': 0, 'PS': 0} | {'GI': 0, 'OMC': 0, 'SC': 0, 'PS': 0} | khớp |
| mid3_noi_duoc_gl | {'GI': 232, 'OMC': 331, 'SC': 131, 'PS': 146} | {'GI': 232, 'OMC': 331, 'SC': 131, 'PS': 146} | khớp |
| gl_itl_tro_gt1_dong | 0 | 0 | khớp |
| khoa_noi_payee_bang_vendor | {'GI': 225, 'OMC': 327, 'SC': 115, 'PS': 135} | {'GI': 225, 'OMC': 327, 'SC': 115, 'PS': 135} | khớp |
| r49_vendor_ngoai | {'GI': [], 'OMC': [], 'SC': [], 'PS': []} | {'GI': [], 'OMC': [], 'SC': [], 'PS': []} | khớp |
| final_hd_trung_method | {'GI': True, 'OMC': True, 'SC': True, 'PS': True, 'API': False} | {'GI': True, 'OMC': True, 'SC': True, 'PS': True, 'API': False} | khớp |

## 11 · GIẢ ĐỊNH

1. **Phía ngân hàng = tab `Report I General Ledger` của sổ P&L** *(bản dán GIÁ TRỊ, 7.883 dòng; chính bảng mà `CFA1!R` tra vào)*, ⛔ phải tab `ITL Ledge` của sổ ADJUSTED sống — sổ sống trả lời 74 giây cho 3 hàng (đo 02/12) nên ⛔ đọc được trong hạn. Nối ITL ID: 100% ID của MID3 có trong bảng này *(§3)*. Nếu `ITL Ledge` sống khác bản dán ⇒ báo cáo lệch.
2. **Nhãn Final = cột `V` (HD) · `Z` (Loại GD) · `AD` (CDT1) · `AH` (svc_start) · `AP` (ID Payee) của GL**, cùng bố cục khối `R:AT` của `ITL Ledge` *(WO §4)*. `Method` (AW) ⇔ Final HD trùng 100% ở 4 nhóm *(§2)*.
3. **Tháng cho R3.7 = tháng ngày chứng từ ngân hàng; cho R3.8 = tháng bắt đầu sử dụng dịch vụ (Final)**; cho nền PLT = cột `F`. WO ghi "tháng" mà ⛔ nói đồng hồ nào.
4. **Đặc trưng R3.7 ⛔ có `source_loai`** *(GL ⛔ có cột Source)*; đặc trưng "tiền ngân hàng = `PM Amount`" và "|ngày − PM Cash Date|" là đặc trưng CỦA CẶP đã nối ⇒ báo ở §3, ⛔ đưa vào rule ngân hàng⇒nhóm *(lúc dự đoán chưa biết cặp)*.
5. **Ngưỡng 5 · hội ≤ 3 · HỌC/GIỮ/THÊM** theo WO §4 *(ngưỡng 5 và THÊM = KIỂM THÊM là GIẢ ĐỊNH orchestrator)*; hạt giống = WO §3 + token tên vendor/network của `IX.VEN`.
6. **Thuật toán quy nạp**: tham lam 1→2→3 đặc trưng, tối đa 250 atom/nhãn *(nhãn nhóm)* và 200 *(vendor)*, tối đa 60 rule/nhãn; rule ⛔ thuần ở HỌC bị bỏ; phủ chọn theo số dòng HỌC chưa phủ. Đây là một cách tìm, ⛔ phải cách duy nhất.

## 12 · Chỗ yếu

- **Sổ `[COPY]` ngày 13/11**: PS và SC có `Source (Looker)` gần rỗng (IMPORTRANGE đứt) ⇒ network/tài khoản PS **CHƯA ĐO ĐƯỢC**; GI/OMC đo được.
- **ITL ID là khoá ghép bằng chữ** `<ID Payee>-<yyyymm>-No<n>` ⇒ "phủ ITL ID" đo độ phủ của **kế toán điền Payee + tháng**, ⛔ phải độ phủ của một thuật toán ghép; số lệch `ID Payee Final ≠ H` ở §3 là dòng mà bản dán MID3 và GL không cùng thời điểm.
- **Rule băm** `tok=h:…` ⛔ đọc được bằng mắt: chủ duyệt qua `--tra` *(chỉ chạy ở máy chủ, `FLS_KT_CHO_TRA=1`)* hoặc nhờ phiên khác tra; ⛔ in chữ vào repo.
- **API chỉ có 20 dòng GL** (HỌC 13) ⇒ không thể có rule; "API là nguồn thứ 5?" cần chủ trả lời, không phải đo thêm.
- Độ phủ rule còn thấp: nhóm — GIỮ phủ 129/356 dòng · vendor — GIỮ phủ 57/325 dòng *(§4)*; phần còn lại cho người.

## 13 · Câu hỏi cho chủ

1. **"Bộ thống kê để mapping"** là `Source (Looker)` *(số liệu BI)* hay `Vendor & Network Mapping` *(bảng tra)*? — khuyến nghị: bảng tra, vì nó là nơi quyết vendor/HD/CDT1 *(R3.8)*; nhưng ⛔ tự quyết.
2. **"Platform"** trong `GI · OMC · Platform · Server · API` là gì? *(PS = Profit Share đã chốt 02/12; trong sổ `Platform` chỉ là hậu tố tên tab.)*
3. **`API`** có sổ nguồn riêng không? *(GL khai khối `API` + HD `API | API` 20 dòng; ⛔ sổ nguồn trong Drive của SA)* — nếu có, cấp quyền SA để đo như 4 nhóm kia.
4. Duyệt **từng từ** hạt giống ở §9 và các từ ngoài hạt giống *(dạng băm)* dùng trong rule.
5. Có chấp nhận **ITL ID = khoá chữ do kế toán điền** *(§1.3)* làm khoá ghép PLT↔ngân hàng của A2/A3 không? *(khuyến nghị: có, kèm cờ khi `ID Payee Final ≠ H`)*
