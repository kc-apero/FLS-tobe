# BG-446 — bàn giao `WO-443` M3: khai thác RULE cho H1000 *(R2.10–R2.12 · R3.10 · R4.10)*

| | |
|---|---|
| **Thuộc** | `WO-443` M3 *(orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`)* |
| **Phát bởi** | phiên DATA KT3 · 02/12/2026 |
| **Nhánh** | `isp/KT3` ⇒ `claude/bold-galileo-zukpaf-isp/KT3` *(nền `cefe1ed`; ⛔ force · ⛔ PR · ⛔ nhánh khác)* |
| **Trạng thái** | **XONG PHẦN ĐỌC ĐƯỢC · DỞ phần đọc sống sổ ADJUSTED** *(`ITL Ledge` + 6 tab `H1000 Ledge …` — HTTP 503/timeout suốt phiên)* |
| **Dòng băm chéo** | `bam("FLS-KIEM-BAM")` = `h:d810bc3415` *(orchestrator so với M1 · M2)* |

## Việc làm *(mỗi số nói nó đếm gì)*

| Câu | `mong` | `đo` |
|---|---|---|
| **§7.1 · H1000 có từ tháng nào** | — *(câu chủ chưa đáp)* | NIS/INT/COM **2024-11** · PIT **2025-01** *(hàng có ngày, 6 tab `1.3 Ledger`)*. Nhãn năm của tab ⛔ phải năm của tháng *(tab `2024` chứa 2025-01; PIT `2025` chứa 2025-04…10)*. NIS/INT/COM: 2025-01…12 đủ 12 tháng, rồi chỉ 2026-10 · 2026-11; PIT: 2025-01 · 04 · 07 · 10 *(quý)*. Tab PIT `2026`: 293 hàng cột A = chữ cố định `ITL Source` *(⛔ ngày)* |
| **R2.10** tiêu đề | cột 0–23 = tên L1, 24/24 mỗi tab | **24/24 ở 6/6 tab**; cột 27–36 khớp 10/10; cột 24–26 của H1000 là ba tên `File đính kèm…`/`Ghi chú` *(L1 để ID Payee + 2 ô ⛔ tên)* |
| **R2.12** 47 tab mẫu | cùng tiêu đề hàng 4 | **47/47** một biến thể, 10 ô có tên, một cột tiền `Amount (VND)`. Tên tab = `NIS`·`INT`·`PIT` + `yyyymm` *(⛔ có `#`)*: NIS 19 · INT 19 *(2024-01…2025-07)* · PIT 9 *(2024-11…2025-07)* |
| **R2.11 · §7.3** đếm trùng *(bank = RAW L1)* | H1000 ⛔ ở bank *(0 trùng)* | **200/200** dòng tổng H1000 có Số CT *(băm)* trùng một dòng bank; 180/200 khi đòi thêm tháng + tiền tệ; 701 dòng H1000 ⛔ có Số CT |
| **R3.10 · §7.4** Σ theo tháng × loại *(nhãn Final của ảnh 23/11)* | khớp 100% | tốt nhất **9/70** cặp tháng×loại *(HỌC 8/27 · GIỮ 1/11 · THÊM 0/32)*; chiều ra = PS Có *(679/696 dòng)* |
| **R3.10 · ghép theo Số CT** | — | Σ khớp **165/172** Số CT có ở cả hai bên — HỌC 125/128 · GIỮ 30/34 · THÊM 10/10; bank có HD lương mà ⛔ dòng tổng H1000: HỌC 40 · GIỮ 38 · THÊM 380 Số CT |
| **R4.10** | khớp 100% HỌC·GIỮ·THÊM | theo Số CT: 97,7% · 88,2% · 100%; theo tháng×loại: xem dòng trên |

**Trả lời hai câu chủ:** (a) H1000 từ 2024-11 *(NIS/INT/COM)* / 2025-01 *(PIT)*. (b) bank và H1000 là **cùng giao dịch** *(100% dòng tổng H1000 có Số CT ở bank, Σ khớp 95,9% theo Số CT)* ⇒ [Inference] đi H1000 thẳng vào ITL mà vẫn giữ dòng bank trong ITL thì lương/PIT/bảo hiểm bị **đếm hai lần** nếu cộng cả hai; khoá ghép dùng được là **Số CT**, ⛔ tháng×loại×Σ.

**Rule ứng viên** *(nhãn Final của ảnh ITL Ledge 23/11 nối `khoa_ghep` — nguồn chính; bảng đầy đủ ở `KT3_h1000.md`)*:

| Khối `loại` | đủ điều kiện bật | chưa kiểm được | trượt | phủ GIỮ RIÊNG *(dòng đúng nhãn bị ≥ 1 rule bật bắt)* |
|---|---|---|---|---|
| NIS | 8 | 2 | 0 | 33/37 dòng |
| INT | 2 | 0 | 0 | 21/32 dòng |
| COM | 0 | 4 | 0 | 0/4 dòng |
| PIT | 1 | 1 | 0 | 6/6 dòng |
| `KHAC` *(HD ngoài nhóm — rule loại trừ)* | 58 | 8 | 7 | — |

Nguồn phụ *(HDCode do PM ghép ở L1, ⛔ phải Final của người)*: NIS 4·1·0 · INT 2·0·0 · COM 0·3·0 · PIT 1·1·0 — cùng chiều. Ngưỡng hỗ trợ **5** là GIẢ ĐỊNH orchestrator. Từ khoá dạng băm cần chủ duyệt: `h:16c582e594` *(2 ký tự)* · `h:742dd7a7aa` *(4)* · `h:a82f4f7758` *(7)*.

## Tệp

| Tệp | Vai |
|---|---|
| `tools/khai_thac_rule/kt3_h1000.py` | `doc` *(SA ⇒ `/tmp/kt3/raw`, 0600)* · `bao-cao [--ghi]` · `--kiem` *(tính lại từ bản thô, so báo cáo đã commit; khác hoặc thiếu nguồn ⇒ exit 1)* · hàm canh `in_an_toan` |
| `tests/khai_thac_rule/test_kt3_h1000.py` | 73 bài trên dữ liệu BỊA |
| `docs/ITL/02_BA/khai_thac_rule/KT3_h1000.md` | báo cáo |
| `docs/ITL/02_BA/khai_thac_rule/ung_vien_kt3.json` | 160 rule máy đọc *(91 nguồn `anh` + 69 nguồn `l1`; nguồn `itl` sống ⛔ có — dở)* |
| `docs/ITL/01_Orchestrator/handoff/BG-446-…md` | phiếu này |

## Bài *(73 · ĐỎ trước)*

- Lô 1 *(34 bài: băm · tách tháng · token · QC-1 · quy nạp · đếm trùng · Σ · riêng tư)* viết **TRƯỚC** mã: lần chạy đầu `ImportError: cannot import name 'kt3_h1000'` *(ĐỎ)*, mã viết xong ⇒ 33 xanh + 1 đỏ *(lỗi số học của chính bài `dang_so`: 1.500.000 không phải bội của 1 triệu — sửa bài)*.
- Lô sau *(39 bài: phạm vi · tiêu đề · ITL/L1 · Σ theo Số CT · phủ hợp · json · hàm canh in · `gan_final`)* viết **cùng/sau** mã ⇒ ⛔ chưa từng ĐỎ trước; độ tin dựa vào đột biến dưới đây. Vài bài sai kỳ vọng do chính tôi viết khi chạy lần đầu *(`n_hang_co_o` đếm sai hai lần · độ dài chuỗi thử · một mệnh đề `or` thừa)* — đã sửa bài, mã ⛔ đổi.

## Đột biến chứng minh ĐỎ *(Đ5 — phá → chạy → thấy đỏ → trả nguyên)*

**35/35 ĐỎ**. Lần chạy đầu có **2 đột biến XANH** *(⛔ phải lỗi cổng)*: (i) đột biến `khoa_bam` v1→v2 XANH vì `__pycache__` cũ cùng kích thước + cùng giây mtime ⇒ đã chạy lại với `PYTHONDONTWRITEBYTECODE=1` + xoá cache ⇒ ĐỎ; (ii) đột biến `phu_union` ban đầu *tương đương hành vi* *(`sum` thay `any` — cả hai truthy)* ⇒ viết lại đột biến cộng dồn thật ⇒ ĐỎ.
Danh sách: băm cắt 12 hex · khoá v2 · bỏ NFC · HOC dài thêm 1 tháng · `ket_luan` bỏ nhánh giữ-rỗng *(Đ3)* · bỏ ngưỡng 5 · bỏ điều kiện thuần · dùng THEM để chọn rule · `co_mau_so` luôn True *(Đ3)* · Σ bằng `float` · `kiem_rieng_tu` bỏ kiểm ký tự email · ngưỡng 6→9 chữ số · `serial` nhận `bool` · chiều ra mặc định `co` khi mẫu số 0 *(Đ3)* · không loại mặc định R3.5 · Σ Số CT chỉ lấy dòng bank đầu · tập "tổng" dùng loại nhóm · phủ cộng dồn · mẫu số theo độ dài hàng · `RE_MAU` nới · `esc` không thoát `|` · `chuan_hoa_so_sanh` vô hiệu · token chứa số · `dang_hien` luôn in rõ · `in_an_toan` ×5 *(cho float · bỏ trần số đếm · cho mọi chuỗi · băm chỉ cần `h:` · bỏ kiểm khoá dict)* · `dong_ta_hang` in giá trị · `gan_final` ×4 *(cặp đầu · ⛔ seq · giữ nhãn PM · tháng luôn khớp)* · `_giai_o` lấy cả dict.
`--kiem`: sửa 1 ô bảng `.md` ⇒ exit 1 · sửa 1 số `.json` ⇒ exit 1 · bỏ bản thô L1 ⇒ exit 1 *(phép ⛔ đo được là ĐỎ)* · trả nguyên ⇒ exit 0.

## Cổng *(nguyên văn)*

| Lệnh | Kết |
|---|---|
| `python -m pytest tests/khai_thac_rule -p no:cacheprovider` | `73 passed in 0.05s` |
| `.venv/bin/lint-imports` | `Contracts: 11 kept, 0 broken.` |
| `python tools/khai_thac_rule/kt3_h1000.py --kiem` | `KẾT --kiem: KHỚP báo cáo đã commit` |
| `python docs/ITL/_tools/kiem_tai_lieu.py` | `✅ cong tai lieu DAT — va no da do duoc that (632 file, 3582 bang, 1038 o ngay, 109 ma QD), khong chi 'khong thay loi'` |
| `for f in KT3_h1000.md ung_vien_kt3.json BG-446-…md; do sed -E 's/h:[0-9a-f]{10}/h:~/g' $f \| grep -cP '\d{6,}\|\x40'; done` | `0` · `0` · `0` *(sau khi che mã băm; ⛔ che thì trúng đoạn số ngẫu nhiên trong băm)* |

## GIẢ ĐỊNH

1. Nhãn HD của dòng bank *(nguồn chính)* = Final của **ảnh 23/11** nối L1 qua `khoa_ghep` *(tin orchestrator 05:42Z)*; dòng L1 sau ảnh *(12/2026 + phần 2026-11 mới)* ⛔ có nhãn *(432 dòng L1 ⛔ cặp)*. Kiểm chéo: tháng L1 = kỳ ảnh ở 12.721/12.721 cặp.
2. Tiền RA = PS Có *(đo: 679/696 dòng có HD nhóm lương chỉ-Có; 17 dòng chỉ-Nợ)*; so Σ với PS Nợ của **dòng tổng** H1000 *(phép tốt nhất trong 12 phép thử — in đủ ở báo cáo)*.
3. "Dòng tổng" H1000 = HD ∈ NIS·INT·COM·PIT *(mã có trong tab)*; còn lại là dòng phân bổ `GAH`·`DC`·`CXA`·`CXB`·`MC`.
4. Rule bậc 2 xét 400 điều kiện hỗ trợ cao nhất, bậc 3 xét 120 *(có 603 điều kiện đạt hỗ trợ ≥ 5 ở HỌC — tìm tham lam, ⛔ vét cạn)*.
5. Tháng ≥ 2026-01 = THÊM, ⛔ dùng chọn rule. THÊM của H1000 chỉ có 2026-10/11 — Σ theo Số CT 10/10 nhưng mẫu nhỏ.
6. Tab `H1000 Ledge …` nằm TRONG sổ H1000 *(cùng tên với tab ADJUSTED)*: ⛔ đọc *(WO §1.4 chỉ cho `1.3 Ledger …` + tab mẫu ở sổ H1000)*.

## Chỗ yếu · sự cố riêng tư

- **Sự cố riêng tư 02/12 ~05:24Z** *(đã báo orchestrator)*: lượt dò tiêu đề đầu tiên in vào **log phiên** hàng 4 của 3 tab `1.3 Ledger PIT 2024` · `2025` · `2026` *(lỗi chỉ số vòng lặp: `i < 4` in cả hàng 4 — hàng dữ liệu đầu)*. Hai hàng mang đủ 38 ô — các loại trường bị in: Số chứng từ · Diễn giải · PS Nợ *(tiền)* · mã tài khoản kế toán · mã PM/PI · mã LE · mã HD/CDT1 · link tệp đính kèm; hàng PIT 2026 chỉ có nhãn khung nhập. ⛔ không có số tài khoản ngân hàng, ⛔ tên người, ⛔ email. Không vào repo/tệp/tin nhắn. Sau đó tôi còn gõ lại Số CT đó vào một lệnh thử `canon_ref` *(log phiên)*, và đặt giá trị thật vào chuỗi thử trong bài rồi **thay bằng chuỗi bịa trước commit** — orchestrator đã soát lịch sử tới `48190a8`: 0 chuỗi thật. Khắc phục: hàm canh `in_an_toan` *(chỉ cho tên trong danh sách · số đếm < 100.000 · mã băm; ⛔ float/Decimal; ⛔ chuỗi ngoài danh sách)* + `dong_ta_hang` *(hàng dữ liệu chỉ in `vị trí:kiểu(độ dài)`)* + bài chặn; mọi `print` của lớp đọc đi qua đó. Bản thô dò đầu tiên `/tmp/kt3/hdr_h1000.json` đã xoá.
- **`doc_itl` · `doc_adj_h` · `so_adj_h1000` ⛔ từng chạy trọn trên dữ liệu thật, ⛔ có bài riêng** *(viết sẵn để chạy khi ADJUSTED sống; ⛔ coi là đã kiểm)*. Các hàm đọc (`doc_*`) nói chung ⛔ có bài đơn vị *(chạm SA)*; được kiểm bằng chạy thật và số đối chiếu với khuôn có sẵn *(hàng/tab khớp `hr_ledger_2025`: 969 + 412 + 7.585 + 2.520)*.
- `--kiem` tính lại từ bản thô `--tho` *(⛔ tự đọc lại SA)* — muốn kiểm từ nguồn: `doc` rồi `--kiem`.
- Σ theo tháng×loại lệch phần lớn vì bank có dòng nhóm lương mà Số CT ⛔ có dòng tổng H1000 *(CHI_BANK 458 Số CT)* — đó là [Inference] về nguyên nhân; ⛔ đo riêng.
- Grep tự soát WO *(`[0-9]{6,}`)* trúng **mã băm** `h:<10 hex>` có đoạn 6 chữ số ngẫu nhiên *(vd trong `ung_vien_kt3.json`)* ⇒ lệnh dưới che `h:<10 hex>` trước khi đếm; công cụ cũng che như vậy trong `kiem_rieng_tu`.
- Rule `KHAC` *(58 đủ điều kiện)* là loại trừ, ⛔ phải nhãn H1000 — chỉ để chủ thấy HD nào chắc chắn ⛔ thuộc nhóm lương.
- `pytest` toàn bộ *(~1.677 bài)* · `kiem_so_song` · `--duong-nen` ⛔ chạy *(WO: bước đo, ⛔ đổi mã hệ thống; chỉ thêm `tools/khai_thac_rule/` + `tests/khai_thac_rule/` + tài liệu)*.

## Việc dở · bước kế

1. Đọc sống ADJUSTED khi sổ hết 503: `python tools/khai_thac_rule/kt3_h1000.py doc --phan itl` rồi `--phan adj_h` *(tuần tự, một luồng — ba phiên cùng đọc ⇒ 429/503)* ⇒ `bao-cao --ghi`: báo cáo tự thêm mục nguồn `itl` + bảng `H1000 Ledge` ↔ `1.3 Ledger` *(hai tab cùng tập dòng ⇒ ADJUSTED chỉ là bản sao; khác ⇒ ghi số)*. Cần viết bài cho `so_adj_h1000` TRƯỚC khi tin.
2. Chủ duyệt từng rule + từ khoá băm; câu hỏi cho chủ: (i) khoá ghép H1000 ↔ bank là **Số CT** *(165/172 khớp Σ)* — có bỏ rule R3.10 "theo tháng × loại × Σ" không? (ii) 701 dòng H1000 ⛔ có Số CT *(đều ở tab NIS `2024`)* — nhập thiếu hay cố ý? (iii) 2026-01…09 ⛔ có dòng H1000 dù bank vẫn trả lương *(CHI_BANK THÊM 380 Số CT)* — H1000 2026 chưa nhập?
