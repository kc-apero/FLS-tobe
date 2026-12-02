# WO-443 — Khai thác RULES mapping từ lịch sử bằng SA (ba phiên M1 bank/PM · M2 PLT · M3 H1000)

| | |
|---|---|
| **Trạng thái** | `MO` — 02/12 05:25 UTC |
| **Phát bởi** | orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` · chủ 02/12: *"đồng ý khuyến nghị, chạy bước khai thác rule bằng SA"* |
| **Đích** | `docs/ITL/01_Orchestrator/isp-3.1/BON_AGENT_RULES_2026-12-02.md` (ĐỌC TRỌN trước khi làm) — các rule `[GIẢ THUYẾT]` R2.9 · R3.2–R3.4 · R3.7–R3.10 · R4.10 |
| **Nền** | `origin/claude/bold-galileo-zukpaf` (sha orchestrator ghi trong prompt) |
| **Nhánh** | M1 `claude/bold-galileo-zukpaf-isp/KT1` · M2 `…-isp/KT2` · M3 `…-isp/KT3` (⛔ force · ⛔ PR · ⛔ nhánh khác) |
| **Dải phiếu** | M1 `BG-444` · M2 `BG-445` · M3 `BG-446`. Số trống kế **447** |
| **Hạn bàn giao** | **09:45 UTC (16:45 VN)** — bàn giao ĐÚNG GIỜ dù dở; BG ghi xong · dở · bước kế |
| **Mô hình** | Sonnet 5.5 · effort high |

## 0 · Đây là phép ĐO, ⛔ dựng agent

Ra: (a) công cụ khai thác tái chạy được, (b) báo cáo rule ỨNG VIÊN kèm độ phủ + độ khớp, (c) BG. ⛔ bật rule nào, ⛔ sửa `fls/` (trừ khi phiếu nói), ⛔ ghi kho. Chủ duyệt từng rule sau.

## 1 · Riêng tư — CỨNG (QC-2 + CLAUDE.md)

1. SA **chỉ-đọc** (`tools/staging/cred_sheets.py`: `lay_token()` · `api_goc()`; khoá ở `FLS_GSHEETS_SA_JSON_B64`). Bản thô CHỈ ở `/tmp` của phiên, ⛔ commit, ⛔ in ra log/tin nhắn.
2. **Được ghi vào repo/BG/tin nhắn:** tên sổ · tên tab · tên cột · chữ công thức · số đếm · tỉ lệ · mã cấu hình đã có trong repo (HD/Budget code, Loại GD, CDT1, LE, mã vendor `VD…`, tên vendor/network có trong `tests/fixture/cau_hinh/ix_ven.json`) · từ khoá trong `TU_KHOA_CHUNG` (§3) · giá trị BĂM (§2).
3. **⛔ ghi:** giá trị ô tiền, Σ tiền thật, Số CT / Reference number, nguyên văn Diễn giải, Tài khoản (số TK — chỉ băm), ID Payee / tên người / email (chỉ băm), ngày cụ thể của một giao dịch.
4. ⛔ mở `fls/oracle/nguon.py:CAM_MO`. ⛔ đọc tab nhân sự của sổ H1000 (`EmployeeData` · `Payment List` · `Estimate Payroll` · `Summary` · `HR Allocate*` · `BON*`) — M3 chỉ đọc tab `1.3 Ledger …` và tab H1000 của sổ ADJUSTED.
5. ⛔ cột `Email Address` (`PM_COT_RIENG_TU`): bỏ trước khi đọc giá trị.

## 2 · Băm (chung ba phiên — phải ra CÙNG giá trị)

```
khoa  = sha256(b"FLS-KT-v1|" + sa_json["private_key_id"].encode()).digest()     # ⛔ in khoa / private_key_id
chuan(x) = unicodedata.normalize("NFC", str(x)).strip().upper()
bam(x)   = "h:" + hmac.new(khoa, chuan(x).encode("utf-8"), sha256).hexdigest()[:10]
```
Cổng chéo: mỗi báo cáo in `bam("FLS-KIEM-BAM")` ở đầu — ba báo cáo PHẢI bằng nhau (orchestrator so). Khác ⇒ ĐỎ.

## 3 · Từ khoá Diễn giải (QC-2 phương án A)

- Tách: bỏ dấu (NFD, bỏ `Mn`, `Đ→D`) · HOA · cắt theo `[^A-Z0-9]+` · bỏ token có chữ số · giữ token dài ≥ 2; thêm cặp liền (bigram).
- `TU_KHOA_CHUNG` = danh sách HẠT GIỐNG in RÕ được (chủ sẽ duyệt lại từng từ, kèm số dòng phủ): thuật ngữ ngân hàng/kế toán *(THU · PHI · DICH VU · LAI · CHUYEN · KHOAN · NOP · RUT · HOAN · LUONG · BHXH · BHYT · BHTN · THUE · TNCN · GTGT · VAT · PIT · SWF · SWIFT · IBFT · NAPAS · PAYMENT · FEE · CHARGE · INTEREST · TRANSFER · REFUND · SALARY · TAX · INVOICE · ADVANCE · TAM UNG · QUY · NGOAI TE)* + tên nền tảng lớn *(GOOGLE · APPLE · PAYONEER · META · FACEBOOK · TIKTOK · BYTEDANCE · UNITY · APPLOVIN · IRONSOURCE · MINTEGRAL · AMAZON · AWS · MICROSOFT · AZURE · CLOUDFLARE · ADMOB · APPSFLYER · ADJUST · MOLOCO · PANGLE)* + token xuất hiện trong tên vendor/network của `tests/fixture/cau_hinh/ix_ven.json`.
- Mọi token khác ⇒ chỉ dùng dạng `bam(token)`; báo cáo in `h:…` + số dòng phủ. ⛔ in token gốc.
- Phiên được ĐỀ XUẤT thêm từ vào hạt giống chỉ khi nó là thuật ngữ chung (⛔ tên riêng); đề xuất in ở mục riêng "chờ chủ duyệt", vẫn dạng băm + mô tả loại (vd "từ chỉ loại phí, 5 ký tự") — ⛔ in chữ.

## 4 · Tách tháng (QC-3) · tiêu chí ứng viên (QC-1)

- **HỌC** 2024-10…2025-09 · **GIỮ RIÊNG** 2025-10…2025-12. Tháng ≥ 2026-01 (bank/PM/H1000 có, PLT ⛔ có) = **KIỂM THÊM**, báo RIÊNG, ⛔ dùng để chọn rule (GIẢ ĐỊNH orchestrator — chủ chỉ chốt hai tập đầu).
- Rule ứng viên = `ĐIỀU KIỆN ⇒ NHÃN` với điều kiện là hội (AND) ≤ 3 đặc trưng. Ghi cho MỖI rule: `ho_tro_hoc` (dòng khớp điều kiện ở tập học) · `khop_hoc` · `ho_tro_giu` · `khop_giu` · `ho_tro_them` · `khop_them`.
- **ĐỦ ĐIỀU KIỆN BẬT** ⇔ `khop_hoc = ho_tro_hoc ≥ 5` VÀ `ho_tro_giu ≥ 1` VÀ `khop_giu = ho_tro_giu` (100%). `ho_tro_giu = 0` ⇒ **CHƯA KIỂM ĐƯỢC** (Đ3 — ⛔ coi là đạt). Ngưỡng 5 là GIẢ ĐỊNH orchestrator, in rõ.
- Nhãn đích = **Final** 7 khối của `ITL Ledge` (sổ ADJUSTED) `hd · pay_type · cdt1 · svc_start · svc_end · id_payee · invoice` (`tools/khuon_dong_bang/itl_ledge_adjustment.py:47–53`); ô Manual input của khối = vị trí `1 + 4j + 1` trong `R:AT`. **Loại khỏi tập học** dòng có Final = mặc định R3.5 (`OGA | GAC - Other` · `Thanh toán (Regular)` · `SHQ2` · `VD0` · `Nợ hoá đơn`) và dòng Final rỗng/lỗi — đếm số loại, in.
- Mỗi số in kèm **nó đếm gì** (Đ4): dòng giao dịch · ô · rule · tháng.

## 5 · M1 — bank/PM mồ côi (`BG-444`) · R2.9 · R3.1–R3.5

Nguồn: sổ RAW `fls.oracle.nguon.BAN_SAO_RAW` (tab `Transaction Mapping L1` hàng dữ liệu từ 5, `[Importrange]PM_Unpivot` · `PE_Unpivot` · `PI_Unpivot` · `PC11_Entry Data` · `Check list mapping` · `Mapping Master`); sổ ADJUSTED `SO_GOC_ADJUSTED` (`ITL Ledge`, hàng dữ liệu từ 10). Bộ nối L1 ↔ ITL Ledge đã có: `tools/doc_bo_ba_hd1.py` + `tools/khuon_dong_bang/_bo_ba_hd1.py` — DÙNG LẠI, ⛔ viết lại.
1. **Nền:** mỗi tháng — số dòng L1 · số dòng có ID PMLine (≠ `#N/A`/rỗng) · số dòng mồ côi theo chiều Nợ/Có · số dòng mồ côi có Final ≠ mặc định (= tập học thật). Đối chiếu với AP: 2.700/9.967 · 53.046 ô người gõ · 42% mặc định — lệch ⇒ ghi cả hai, ⛔ chọn.
2. **R2.9:** đọc CHỮ CÔNG THỨC hàng 5 của `Transaction Mapping L1` (`valueRenderOption=FORMULA`) ⇒ bảng cột L1 ↔ tab nguồn; cột nào tham chiếu `PC11`.
3. **R3.1:** đo lại 4 nhóm US-KT-037 (77 · 56 · 60 · 136) theo HỌC/GIỮ/THÊM; nhóm A: Final AS-IS của dòng có bằng HDCode/CDT1 của PM được mã chỉ tới không (đếm khớp/tổng).
4. **R3.2:** tab `Check list mapping` — tiêu đề + chữ công thức + số hàng; 5 loại ⇒ mẫu đặc trưng nào (chiều · tài khoản băm · từ khoá) tách được, độ khớp theo QC-1.
5. **R3.3:** quy nạp rule cho từng khối (7) trên dòng mồ côi: đặc trưng `tk` (băm) · `tien_te` · `chieu` · `source_loai` (phần chữ của Source sau khi bỏ mã TK) · token/bigram Diễn giải (§3) · `dang_so` (nguyên/tròn nghìn/tròn triệu/lẻ) · `ngay_trong_thang` (đầu/giữa/cuối) . Tìm tham lam: rule một đặc trưng → hai → ba; giữ rule 100% ở tập học; phủ tham lam theo `ho_tro_hoc`. In: mỗi khối — số rule đủ điều kiện bật · độ phủ (dòng) ở GIỮ RIÊNG · số dòng còn lại cho người.
6. **R3.4:** dòng tiền RA mồ côi ⇒ tìm dòng PM cùng tiền tệ, số tiền BẰNG, `|ngày bank − ngày TT PM| ≤ 7`: đếm 0 / 1 / ≥2 ứng viên; với đúng 1 ứng viên — HDCode/CDT1 của PM có bằng Final AS-IS không (khớp/tổng, theo HỌC/GIỮ/THÊM). Thử dung sai ngày 0 · 3 · 7.

## 6 · M2 — PLT (`BG-445`) · R2.13–R2.15 · R3.7–R3.9 · R4.9

Nguồn: sổ `[COPY] Report I General Ledger | P&L Report` id `19NNTbXJ6SmwA8AFnaUQlc0-WKjM_YPAkUaa2-shEU2g` — tab `CFA2 | MID 3 | {GI,OMC,SC,PS} Platform Data Ledger` (tiêu đề hàng 7; A:N mang PII — đọc trong bộ nhớ, ⛔ in). Khuôn đã có: `tools/khuon_dong_bang/gi_mid3.py` · `omc_mid3.py` · `mid3_total.py` · `ix_ven.py`.
1. **Nguồn gốc:** đọc CHỮ CÔNG THỨC các tab MID3 (và tab `Index`) ⇒ liệt kê sổ nguồn qua `IMPORTRANGE`/tham chiếu (id + tên sổ + tên tab). Với mỗi sổ nguồn đọc được: danh sách tab + số hàng + tiêu đề. Đánh dấu ứng viên **"bộ thống kê để mapping"** (chủ nói PLT "có bộ thống kê để mapping") — nêu bằng chứng (tên tab, tiêu đề), ⛔ kết luận khi chỉ có một bằng chứng yếu.
2. **Tên nhóm:** bảng đối chiếu `GI · OMC · SC · PS` (AS-IS) ↔ `GI · OMC · Platform · Server · API` (chủ gọi) — CHỈ từ bằng chứng trong sổ (tên tab, tiêu đề, chữ công thức, nhãn trong Index/Looker). ⛔ có bằng chứng ⇒ ghi "CHƯA ĐO ĐƯỢC — hỏi chủ".
3. **R2.15:** mỗi tab × tháng — số dòng · số dòng có `ITL ID` · số `ITL ID` nối được về `ITL Ledge` (cách nối: đọc chữ công thức cột ITL ID để biết nó trỏ gì) · số ITL ID trỏ > 1 dòng.
4. **R3.7:** với dòng bank nối được qua ITL ID ⇒ quy nạp rule `đặc trưng bank ⇒ (tab, vendor, network)` như M1 §5.5 (đặc trưng thêm: số tiền bank = `PM Amount`? · `|ngày − PM Cash Date|`). QC-1/QC-3 như §4 (THÊM = ⛔ có với PLT).
5. **R3.8:** độ thuần `vendor ⇒ HD` · `vendor ⇒ Loại GD` · `vendor ⇒ Payee(băm)`: số vendor có đúng 1 giá trị ở HỌC và giữ nguyên ở GIỮ RIÊNG.
6. **R3.9:** bảng chiều Nợ/Có × tab × (dấu PE/PM Amount) — đếm dòng.
7. **R4.9:** vendor/network/tài khoản trong MID3 mà ⛔ có trong `IX.VEN` (fixture) — đếm, in mã vendor `VD…` (⛔ tên ngoài fixture).

## 7 · M3 — H1000 (`BG-446`) · R2.10–R2.12 · R3.10 · R4.10

Nguồn: sổ `H1000 Ledger (APERO-HR Allocate HD_FS1)` id `1YEyGxBYXaa6n4dX9_rWXoFn6NgJStTP2DKJd64ZAoD4` — CHỈ tab `1.3 Ledger NIS/INT/COM <năm>` · `1.3 Ledger PIT <năm>` (đo 02/12: 3 + 3 tab) và tab mẫu `NIS#/INT#/PIT#` (chỉ tiêu đề + số hàng); sổ ADJUSTED tab `H1000 Ledge NIS/INT/COM (HR Allocate HD) Y2024/Y2025/Y2026` · `H1000 Ledge PIT … Y2024/Y2025/Y2026`. Khuôn đã có: `tools/khuon_dong_bang/hr_ledger_2024.py` · `hr_ledger_2025.py`.
1. **Phạm vi:** mỗi tab — năm · tháng có dữ liệu · số dòng/tháng. Trả lời câu chủ chưa đáp: "H1000 có từ tháng nào".
2. **R2.10:** tiêu đề cột 0–23 của mỗi tab `1.3 Ledger` = tên L1 bỏ `ID Payee`? (đếm khớp/24 mỗi tab). R2.12: 47 tab mẫu — cùng tiêu đề hàng 4? đếm.
3. **R2.11:** dòng H1000 có mặt trong `ITL Ledge` (bank) không, hay chỉ ở tab H1000 của ADJUSTED — so khoá (Số CT băm + tháng + tiền tệ, so khớp trong bộ nhớ) ⇒ đếm trùng. Đây là câu "đếm hai lần?".
4. **R3.10:** dòng bank tiền RA trong `ITL Ledge` có Final HD/Loại GD thuộc nhóm lương/PIT/bảo hiểm (xác định nhóm bằng mã HD có trong tab H1000) ⇒ mỗi tháng × loại: số dòng bank · số dòng H1000; Σ bank = Σ H1000 không (CHỈ in `khớp`/`lệch` + số tháng, ⛔ in Σ). Quy nạp rule `đặc trưng bank ⇒ loại NIS/INT/COM/PIT` như M1 §5.5.
5. **R4.10:** số tháng × loại khớp Σ / tổng tháng × loại (HỌC · GIỮ · THÊM).

## 8 · Sản phẩm (mỗi phiên)

1. `tools/khai_thac_rule/kt<n>_<ten>.py` — đọc SA ⇒ bộ nhớ ⇒ in báo cáo; `--kiem` chạy lại và so với báo cáo đã commit (khác ⇒ mã thoát ≠ 0). ⛔ import lẫn nhau giữa ba phiên (chép hàm băm theo §2, ⛔ dùng chung tệp — tránh xung đột gộp).
2. Bài `tests/khai_thac_rule/test_kt<n>_*.py` trên dữ liệu TỔNG HỢP (⛔ dữ liệu thật): bộ tách tháng · bộ tách token + băm (cổng chéo §2) · tiêu chí QC-1 (ca `ho_tro_giu = 0` ⇒ CHƯA KIỂM ĐƯỢC) · quy nạp rule trên bảng nhỏ biết trước đáp án. TDD — ĐỎ trước; mỗi cổng chứng minh ĐỎ một lần (phá → chạy → thấy đỏ → trả nguyên) và ghi vào BG.
3. `docs/ITL/02_BA/khai_thac_rule/KT<n>_<ten>.md` — báo cáo: dòng băm chéo · nguồn đọc (sổ/tab/hàng lưới/thời điểm) · bảng nền · từng câu hỏi §5/§6/§7 với `mong` → `đo` · bảng rule ỨNG VIÊN đủ điều kiện bật · bảng rule CHƯA KIỂM ĐƯỢC · danh sách từ khoá hạt giống có phủ (để chủ duyệt) · câu hỏi cho chủ. ⛔ ô giá trị (§1.3). Dấu `|` trong ô bảng phải thoát `\|`.
4. `docs/ITL/02_BA/khai_thac_rule/ung_vien_kt<n>.json` — rule máy đọc: `{ma, khoi|dich, dieu_kien: [{dac_trung, gia_tri (mã/băm/từ hạt giống)}], nhan, ho_tro_hoc, khop_hoc, ho_tro_giu, khop_giu, ho_tro_them, khop_them, ket: "DU_DIEU_KIEN"|"CHUA_KIEM_DUOC"|"TRUOT"}`.
5. `docs/ITL/01_Orchestrator/handoff/BG-<n>-kt<n>-….md`: việc làm · tệp · bài (số · ĐỎ trước) · đột biến chứng minh ĐỎ · cổng (lệnh + dòng KẾT nguyên văn) · GIẢ ĐỊNH · chỗ yếu · việc dở.

## 9 · Cổng trước khi bàn giao

`python -m pytest tests/khai_thac_rule -p no:cacheprovider` (⛔ thêm `-q`) · `.venv/bin/lint-imports` (11 kept) · `python docs/ITL/_tools/kiem_tai_lieu.py` · `grep` tự soát: báo cáo + json ⛔ chứa chuỗi 6+ chữ số liền, ⛔ `@`, ⛔ token ngoài hạt giống ở dạng rõ (ghi lệnh + kết vào BG). ⛔ chạy `--duong-nen` (bước đo, ⛔ đổi mã hệ thống). Push nhánh của phiên; `send_message` orchestrator: "BG-<n> xong @ <sha>" + ≤ 10 dòng: số rule đủ điều kiện bật / chưa kiểm được / trượt mỗi khối · độ phủ giữ riêng · câu hỏi cho chủ.

## 10 · Hỏi orchestrator

Spec thiếu/mâu thuẫn ⇒ `send_message` tới `session_015KvjqM1x8KQUwywqYDqfCD`: câu hỏi · 2–3 phương án · khuyến nghị. ⛔ đứng chờ — làm theo khuyến nghị, ghi `GIẢ ĐỊNH`. ⛔ AskUserQuestion.
