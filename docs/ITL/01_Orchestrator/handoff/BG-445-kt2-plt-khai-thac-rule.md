# BG-445 — bàn giao `WO-443` M2 · PLT (khai thác rule bằng SA)

| | |
|---|---|
| **Thuộc** | `WO-443` §6 *(M2 · PLT · `R2.13–R2.15` · `R3.7–R3.9` · `R4.9`)* |
| **Phát bởi** | phiên DATA M2 *(Sonnet 5.5)* · 2026-12-02 |
| **Nhận** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Commit** | `claude/bold-galileo-zukpaf-isp/KT2` @ *(sha đầu nhánh ghi ở tin nhắn "BG-445 xong @ <sha>"; nền `cefe1ed`; đã đẩy)* |
| **Trạng thái** | **XONG** §6.1 → §6.7 *(⛔ việc dở ở mục "Việc dở")* — bàn giao trước hạn 09:45 UTC |

## 0 · Hai câu chủ chưa có đáp án — đáp bằng bằng chứng *(chi tiết `KT2_plt.md` §0 · §1 · §2)*

**(b) Tên nhóm.** Mỗi tab `CFA2 | MID 3 | {GI,OMC,SC,PS} Platform Data Ledger` có ĐÚNG 1 giá trị cột `Budget Code (HDCode)`: `GI | Gross Inflow` · `OMC | Online Marketing Cost` · `SC | Server Cost` · `PS | Profit Share` *(cả bốn có trong fixture)*, CDT1 1 giá trị `SHQ2 | Headquarters2`. Ở tab `Report I General Ledger` của sổ P&L: `Final HD` ⇔ `Method` *(cột AW)* trùng 100% ở bốn nhóm *(378 · 637 · 367 · 297 dòng GL)*.
⇒ `SC` = **Server** *(có bằng chứng)* · `PS` = **Profit Share**, ⛔ phải "Platform" · **`Platform` = CHƯA ĐO ĐƯỢC — hỏi chủ** *(chỉ là hậu tố tên tab `… Platform Data Ledger`)* · **`API`** = nhóm CÓ KHAI *(khối `API` ở vùng ALLOCATED STATUS hàng 2/hàng 7; HD `API | API` có trong fixture; Final HD = `API | API` ở **20** dòng GL)* nhưng `Method` = `API Ledger` ở **0** dòng, ⛔ tab MID3, ⛔ sổ nguồn `API …` trong Drive của SA ⇒ **nguồn thứ 5 CHƯA CÓ ở bản `[COPY]`**.

**(a) "Bộ thống kê để mapping".** Lần ngược qua tên sổ ghi ở `Index` (hàng 41–44) → bốn sổ nguồn `[COPY]` SA đọc được: GI `1rciS4fM…` · OMC `1-blt0rXD…` · SC `1X54eYj5…` · PS `1QRfU5gS…`. Mỗi sổ có `Source (Looker)` *(xuất BI thô; GI 124.280 / OMC 131.000 hàng lưới)* và `Vendor & Network Mapping` *(OMC: `Vendor & Channel Mapping`; bảng tra → vendor/%/Cash-in/pnl/CDT1; là nguồn của fixture `IX.VEN`)*. **Hai ứng viên, bằng chứng ngang nhau về tên gọi ⇒ ⛔ kết luận hộ chủ** (khuyến nghị: bảng `Mapping`, vì nó quyết vendor/HD/CDT1).
Chuỗi: SC ← IMPORTRANGE 17 tab của sổ `Chi phí Service Apero`; PS ← IMPORTRANGE 11 tab `Data T04.2025…DataT02.2026` của sổ `AperoGroup_Payment` *(139 tab, có `Bang quy dinh ty le share`, `Index_*`)*; GI/OMC ← tab tháng dán xuất Looker. MID3 cột `A:AD` = giá trị dán *(0 ô công thức ở hàng dữ liệu · 0 `IMPORTRANGE`)*.

⭐ **Phát hiện chính cho R2.15/R3.7:** `MID3!B` *(Diễn giải)* = `<ID Payee>-<yyyymm>-No<n>` trên mọi dòng đủ `H`·`F`·`L`; `ITL ID` = `VLOOKUP(khoá, {Import!AY, Import!R})` với `Import!AU = AP & "-" & AH` = **Final ID Payee + Final tháng bắt đầu DV** của dòng ngân hàng. ⇒ ITL ID của PLT **không ghép bằng tiền/ngày** mà bằng khoá chữ do kế toán điền ở khối Manual input. Nối được **840/840** ID `ITL#n` của MID3 vào GL *(232 + 331 + 131 + 146; bảng ở `KT2_plt.md` §3)*, 0 ID trỏ >1 dòng GL, 0 ID lặp giữa dòng PLT.

## 1 · Việc làm
1. Dò sổ nguồn bằng SA *(Sheets `values`/`FORMULA` + Drive `files.list` metadata, chỉ-đọc)* ⇒ chuỗi dẫn xuất §0.
2. Công cụ `tools/khai_thac_rule/kt2_plt.py`: lõi thuần *(băm WO §2 · tách token WO §3 · tách tháng QC-3 · tiêu chí QC-1 · quy nạp rule tham lam ≤3 đặc trưng · phủ ITL ID · độ thuần vendor · bảng chiều×dấu · vendor ngoài `IX.VEN` · cổng riêng tư)* + đọc SA + dựng báo cáo + `--kiem` + `--tra` *(chỉ chủ, `FLS_KT_CHO_TRA=1`)*.
3. Đo §6.1–§6.7 trên bản `[COPY]` ngày 13/11 *(đọc 02/12)* ⇒ `KT2_plt.md` + `ung_vien_kt2.json`.

## 2 · Tệp
| Tệp | Vì sao |
|---|---|
| `tools/khai_thac_rule/kt2_plt.py` | công cụ khai thác *(đọc SA ⇒ bộ nhớ ⇒ báo cáo; `--kiem` so với bản đã commit)* |
| `tests/khai_thac_rule/__init__.py` · `test_kt2_loi.py` *(56 bài)* · `test_kt2_do.py` *(10 bài)* | bài trên dữ liệu TỔNG HỢP |
| `docs/ITL/02_BA/khai_thac_rule/KT2_plt.md` | báo cáo *(dòng băm chéo · nguồn · nền · mong→đo · rule · hạt giống · câu hỏi chủ)* |
| `docs/ITL/02_BA/khai_thac_rule/ung_vien_kt2.json` | 90 rule máy đọc `{ma, dich, nhan, dieu_kien, ho_tro_*, khop_*, ket}` |
| `docs/ITL/01_Orchestrator/handoff/BG-445-…md` | phiếu này |

## 3 · Bài — số · ĐỎ trước
- **66 bài** *(56 lõi + 10 đo tổng hợp)*. ĐỎ trước: lượt đầu `pytest tests/khai_thac_rule` ⇒ `ImportError: cannot import name 'kt2_plt'` *(0 bài chạy)*; sau khi viết lõi ⇒ xanh. Mỗi cổng được chứng minh ĐỎ bằng đột biến ở mục 4.
- Bài ghim: băm trùng công thức WO §2 *(cài lại độc lập trong bài)* · NFC/strip/upper · tách token (bỏ dấu, `Đ→D`, bỏ số, dài ≥2) · bigram · hạt giống in rõ / lạ băm / **cụm `TAM UNG` ⛔ tách đơn** · tách tháng *(ranh 2024-10 · 2025-09/10 · 2025-12/2026-01, serial Google)* · `ket_luan` *(ca `ho_tro_giu=0` ⇒ CHƯA KIỂM ĐƯỢC; giữ 3/4 ⇒ TRƯỢT; <5 ⇒ TRƯỢT)* · quy nạp trên bảng biết đáp án *(rule thuần/⛔ thuần/đa trị/≤3/ngoài vùng/tập rỗng)* · `phu_itl_id` · `do_thuan` · `bang_chieu_dau` · `vendor_ngoai_ix_ven` · `soat_rieng_tu` + `soat_rules` · `dung_ket_qua`+`ve_md` trên bản thô giả *(loại `VD0`/HD mặc định, tab rỗng vẫn hàng 0, API có Final HD ⛔ có `API Ledger`, báo cáo/json ⛔ chứa tên giả/số TK giả)*.

## 4 · Đột biến chứng minh ĐỎ *(phá nguồn → chạy → thấy đỏ → trả nguyên; script ở scratchpad phiên)*
**44/44 đột biến ĐỎ** — lần đầu 2 đột biến XANH ⇒ bổ bài: `an_yyyymm` *(chữ đứng TRƯỚC `yyyymm`)* và `khoa_noi.payee_bang_vendor` *(bản thô giả không có dòng Payee ≠ vendor)*; vòng 02/12 thêm khoá lặp/Diễn giải lặp: 2 đột biến XANH ⇒ bổ bản thô giả *(OMC khoá khác nhau · dòng Diễn giải đơn lẻ)* + 1 đột biến `tab rỗng` XANH tạm thời ⇒ trả tab PS rỗng. Danh mục: băm *(đổi tiền tố khoá · bỏ upper)* · token *(bỏ lọc số · giữ dài 1)* · tháng *(GIỮ đến 2026-01 · HỌC từ 2024-09 · epoch lệch 1 ngày)* · QC-1 *(giữ=0⇒ĐỦ · bỏ giữ 100% · ngưỡng 5→1)* · quy nạp *(nhận rule không thuần · hội 4 · tính dòng ngoài vùng · ket theo THÊM)* · phủ *(tính rule TRƯỢT)* · độ thuần *(None là giá trị · bỏ lọc mặc định)* · ITL *(nối được đếm mọi ID · bỏ ID trỏ nhiều)* · dấu *(0 là +)* · riêng tư *(bỏ soát `@` · không bỏ băm trước khi soát số · tiền tố đứng riêng · token lạ in rõ · tk không băm · soat_rules bỏ tk)* · hạt giống *(tách cụm · bigram một thành phần)* · hiển thị *(ẩn tên người · yyyymm · dấu chấm nghìn)* · R3.5 *(không loại VD0 · không loại HD mặc định)* · `kiem_mong` luôn khớp · tab rỗng ⇒ ⛔ hàng 0 · R4.9 *(GL không loại VD0 · in tên lạ)* · HD×Method *(API ⇒ nhóm)*.

**Cổng của CÔNG CỤ ĐỎ** *(gọi `main()` với bản thô cache, sửa một thứ, xem mã thoát; tệp đã commit nguyên vẹn sau mỗi ca)*:
```
G0 --kiem trên tệp nguyên       ⇒ (0, 'KẾT: ĐẠT — báo cáo + json khớp lượt đọc lại')
G1 md bị sửa 1 số               ⇒ (1, 'KẾT: ĐỎ — khác: KT2_plt.md')
G2 json bị sửa 1 số             ⇒ (1, 'KẾT: ĐỎ — khác: ung_vien_kt2.json')
G2b thiếu json                  ⇒ (1, '⛔ ĐỎ: chưa có báo cáo đã commit để so')
G3 mong thừa 1 dòng GL          ⇒ (2, '⛔ ĐỎ: 1/16 `mong` lệch (Đ5) — KHÔNG ghi tệp')
G3b mong API=0 (thiếu 20)       ⇒ (2, '⛔ ĐỎ: 1/16 `mong` lệch (Đ5) — KHÔNG ghi tệp')
G4 báo cáo có '@'               ⇒ (3, ký tự @)
G4b báo cáo có chuỗi 7 chữ số  ⇒ (3, 6+ chữ số liền: <chuỗi giả>)
G4c token lạ ở dạng rõ          ⇒ (3, token ngoài hạt giống: <chuỗi giả>)
G5 --tra thiếu cờ chủ           ⇒ (4, ⛔ --tra in chữ gốc … chỉ chủ chạy …)
```

## 5 · Cổng *(lệnh + dòng KẾT nguyên văn)*
| Lệnh | Kết quả |
|---|---|
| `python -m pytest tests/khai_thac_rule -p no:cacheprovider` | `66 passed in 0.23s` |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (632 file, 3596 bang, 1038 o ngay, 109 ma QD), khong chi 'khong thay loi'` |
| `python tools/khai_thac_rule/kt2_plt.py --kiem` *(đọc SA SỐNG, so tệp đã commit)* | `KẾT: ĐẠT — báo cáo + json khớp lượt đọc lại` |
| `sed -E 's/h:[0-9a-f]{10}//g' KT2_plt.md ung_vien_kt2.json \| grep -cE '[0-9]{6,}'` | `0` mỗi tệp *(chuỗi 6+ chữ số chỉ có BÊN TRONG giá trị băm `h:…` — hex ngẫu nhiên; bỏ chúng thì 0)* |
| `grep -c '@' KT2_plt.md ung_vien_kt2.json` | `0` · `0` |
| token ngoài hạt giống ở dạng rõ | `soat_rieng_tu` + `soat_rules` chạy TRONG công cụ trước khi ghi *(ca ĐỎ G4c)* — 0 vi phạm ở bản đã ghi |
| ⛔ `--duong-nen` | KHÔNG chạy *(WO §9: bước đo, ⛔ đổi mã hệ thống; `git diff cefe1ed -- fls/` = 0 dòng)* |
| ⛔ `fls.oracle.nguon:CAM_MO` | KHÔNG mở · ⛔ tab nhân sự H1000 *(M2 chỉ đọc sổ P&L + 4 sổ PLT)* |

Dòng băm chéo `bam("FLS-KIEM-BAM")` = **`h:d810bc3415`** *(orchestrator so với M1/M3; khác ⇒ ĐỎ)*.

## 6 · Số liệu chính *(nhãn nó đếm gì — Đ4; chi tiết bảng ở `KT2_plt.md`)*
- **MID3** *(dòng chi tiết · dòng có `ITL#n` · nối được GL)*: GI 408·232·232 · OMC 890·331·331 · SC 749·131·131 · PS 1.215·146·146. `Ko tìm thấy`: 176 · 559 · 476 *(+142 ô rỗng)* · 1.069.
- **Phủ ngược** *(dòng GL có Final HD = nhóm / có dòng MID3 cùng ITL ID)*: bảng `KT2_plt.md` §3 — PLT phủ phần còn lại của nhóm ở phía ngân hàng *(GI 232/378 …)*.
- **Rule ứng viên** *(đếm RULE; tập HỌC 2024-10…2025-09 · GIỮ 2025-10…12; ngưỡng 5)*: nhãn = nhóm PLT — ĐỦ **20** · CHƯA KIỂM ĐƯỢC **14** · TRƯỢT **7**; nhãn = vendor — ĐỦ **15** · CHƯA KIỂM ĐƯỢC **19** · TRƯỢT **15**. Tổng 90 *(35 · 33 · 22)*.
- **Độ phủ GIỮ RIÊNG** *(dòng GL nhãn đúng được ≥1 rule ĐỦ bật phủ / tổng dòng GIỮ nhãn)*: nhóm GI 49/59 · OMC 29/138 · SC 50/107 · PS 1/48 · API 0/4 *(cộng 129/356)*; vendor 57/325. THÊM *(≥2026-01, chỉ báo)*: nhóm 154/589 · vendor 65/554.
- **R3.8** *(vendor có ≥1 dòng HỌC → thuần ở HỌC → giữ nguyên ở GIỮ)*: `vendor⇒HD` 75→67→27 *(7 ĐỔI · 33 chưa kiểm được)* · `⇒Loại GD` 21→21→11 · `⇒CDT1` 64→50→12 *(12 ĐỔI)*; **17 vendor xuất hiện ở >1 nhóm** ⇒ HD không thuần theo vendor.
- **R3.9**: GI toàn Nợ *(378/378 dòng GL)*; OMC·SC·PS gần toàn Có *(621/637 · 362/367 · 295/297)*; API toàn Có *(20/20)*.
- **R4.9**: MID3 ⛔ có vendor ngoài `IX.VEN` ở cả 4 tab *(0)*; phía ngân hàng có vendor ngoài `IX.VEN` của tab: GI 6 *(26 dòng)* · OMC 7 *(16)* · SC 15 *(77)* · PS 10 *(25)* — mã `VD…` liệt kê ở §7; PS network/tài khoản **CHƯA ĐO ĐƯỢC** *(`Source (Looker)` của bản `[COPY]` rỗng)*.

## 6b · Bổ sung theo tin orchestrator (05:42–05:52 UTC)
- **QC-5 (chủ 02/12 "PS là profit share")**: ghi ở `KT2_plt.md` §0 — `PS | Profit Share` = chủ chốt + khớp đo. `Platform` vẫn **CHƯA ĐO ĐƯỢC — hỏi chủ**. `API` rỗng ở bản `[COPY]`.
- **Khoá lặp ⇒ `VLOOKUP` dòng đầu** *(§3 của báo cáo)*: khoá thật = `MID3!B` — **0 khoá lặp** ở cả 4 tab *(GI 408 · OMC 890 · SC 740 · PS 1.215 khoá phân biệt)* ⇒ ITL ID **không bị trỏ nhầm** theo khoá thật. Theo giả thuyết khoá = Diễn giải của GL: **484** nhóm Diễn giải lặp >1 dòng *(3.302/7.883 dòng GL)*, và dòng MID3 có ITL ID nối vào dòng GL thuộc nhóm lặp: GI 131 · OMC 216 · SC 35 · PS 109 — con số này chỉ có nghĩa NẾU khoá là Diễn giải; công thức đọc được cho thấy khoá là `Import!AY` *(chuỗi `Payee-yyyymm-No`)*, ⇒ **không phải rủi ro trỏ nhầm**, nhưng ghi để orchestrator đối chiếu.
- **Sổ ADJUSTED**: ⛔ đọc *(đúng chỉ thị)*; phía bank = GL của sổ P&L.

## 6c · Sự cố riêng tư — TỰ KHAI *(⛔ chép lại giá trị)*
Trước khi nhận nhắc phòng ngừa của orchestrator (05:24, tôi chỉ đọc nó SAU khi bàn giao lần 1), log phiên đã chứa: (1) **hàng 1 của tab `MID | Source (AperoGroup_Payment )` ở sổ PS** — ô tiêu đề có tên tài khoản/kênh và một ô dạng email *(đã in ~05:32 khi dò chuỗi dẫn xuất)*; (2) **tên người trong tiêu đề tab/sổ nguồn của SC** *(in 2 lần ở dò đầu; sau đó ẩn bằng `an_ten_nguoi`)*; (3) vài **nhãn phân loại ngắn** của cột `Method` (đã đối chiếu danh sách trắng fixture). Không có giá trị ô tiền / Số CT / Diễn giải / số TK / tên người ở ô dữ liệu bị in. Bản thô chỉ nằm ở bộ nhớ + thư mục scratchpad `chmod 600` của phiên *(⛔ commit)*. Công cụ đã có cổng `soat_rieng_tu` + `soat_rules` trước khi ghi tệp, và báo cáo/json 0 chuỗi 6+ chữ số ngoài giá trị băm · 0 `@`.

## 7 · GIẢ ĐỊNH *(ghi để orchestrator/chủ phản bác)*
1. **Phía ngân hàng = tab `Report I General Ledger` của sổ P&L** *(bản dán GIÁ TRỊ — chính bảng CFA1 tra vào)*, ⛔ `ITL Ledge` của sổ ADJUSTED sống *(trả lời 74 giây cho 3 hàng — đo 02/12; đã báo orchestrator giữa chặng)*. 100% ITL ID của MID3 có trong bảng này.
2. Nhãn Final = cột `V` `Z` `AD` `AH` `AP` của GL *(bố cục `R:AT` của ITL Ledge)*.
3. "Tháng": R3.7 = tháng ngày chứng từ ngân hàng · R3.8 = tháng bắt đầu DV *(Final)* · nền PLT = cột `F`.
4. R3.7 dùng **mọi dòng GL có Final HD thuộc nhóm** *(không chỉ dòng đã nối MID3)* vì khoá nối chính là Payee+tháng của dòng ngân hàng; đặc trưng "tiền = `PM Amount`" · "|ngày − PM Cash Date|" báo ở §3 như đặc trưng của CẶP, ⛔ đưa vào rule.
5. Ngưỡng 5 · THÊM = KIỂM THÊM *(GIẢ ĐỊNH orchestrator)*; hạt giống = WO §3 + token tên vendor/network `IX.VEN` *(multi-từ `DICH VU`/`TAM UNG`/`NGOAI TE` là CỤM)*; loại `VD0` · `OGA | GAC - Other` · rỗng khỏi tập học *(R3.5)*.

## 8 · Dev tự thấy còn yếu
- Đọc SA đầy đủ **~4–5 phút** *(`--kiem` cũng vậy)*; không có chế độ nhanh ngoài `--cache` *(dev, thư mục `/tmp`)*.
- **Rule băm** `tok=h:…` chủ ⛔ đọc được bằng mắt ⇒ cần `--tra` *(chỉ chủ)*; máy ⛔ phân biệt "thuật ngữ chung" với "tên riêng" ⇒ danh sách ở `KT2_plt.md` §9 *(từ ngoài hạt giống dùng trong rule)* chờ chủ duyệt.
- Chuỗi 6+ chữ số có thể xuất hiện *tình cờ* BÊN TRONG giá trị băm hex ⇒ grep thô `[0-9]{6,}` báo trùng; grep đúng phải bỏ `h:…` trước *(lệnh ở §5)*. **M1/M3 sẽ gặp y hệt** — nên thống nhất ở orchestrator.
- Độ phủ rule thấp ở OMC · PS *(29/138 · 1/48 GIỮ)*: nhiều dòng của nhóm không có đặc trưng chung — để người.
- Phép đo ⛔ trên `ITL Ledge` sống; nếu sổ sống khác bản dán 13/11 thì số lệch.

## 9 · Việc dở / bước kế
- ⛔ Dở: **PS network/tài khoản** *(cần sổ `AperoGroup_Payment` còn IMPORTRANGE sống hoặc cấp quyền tab `MID | Source (AperoGroup_Payment )` đã nạp)*; **API** *(cần chủ cho biết có sổ nguồn không)*.
- Bước kế *(sau chủ duyệt)*: duyệt từng từ hạt giống + từng rule ĐỦ ĐIỀU KIỆN; chọn 1 trong 2 ứng viên "bộ thống kê"; phiếu dựng mã A2 *(ITL raw PLT từ `Source (Looker)` + `Mapping`, R2.14)*.

## 10 · Câu hỏi cho chủ *(đầy đủ ở `KT2_plt.md` §13)*
1. "Bộ thống kê để mapping" = `Source (Looker)` hay `Vendor & Network Mapping`? 2. `Platform` là gì? 3. `API` có sổ nguồn riêng không? 4. Duyệt hạt giống + từ ngoài hạt giống. 5. Chấp nhận ITL ID = khoá chữ `<Payee>-<yyyymm>-No<n>` làm khoá ghép PLT↔ngân hàng? *(khuyến nghị: có, kèm cờ khi `Payee Final ≠ H`)*.
