# SỔ PHÁT HIỆN REVIEW — ISP 3.1 · phần `A204` *(tệp riêng, chờ gộp vào `SO_PHAT_HIEN_ISP-3.1.md`)*

**Version:** v0.1 · **Ngày:** 2026-11-30 · **Chủ sở hữu:** `fls-test` *(R1 `KQ-381`)* · **Nguồn:** `WO-379` · `BG-380`

> Thang lớp *(A1 · A2 · B1 · B2)* và mức *(CHẶN · NÊN SỬA · GHI NHẬN)*: **y như** §1 sổ chung. Sổ **chỉ THÊM**. MỘT bảng cho mọi vòng.
> Kiểm `isp/A204` @ `1c8cfa9` *(mã đo `23ad0bd`)*. ⛔ sửa mã · ⛔ gọi API thật *(0 lời ra ngoài)* · ⛔ GCP.

## Phát hiện

| Mã | Bước | Vòng | Lớp | Mức | Tệp:dòng | Mô tả | Khuyến nghị | Luật phòng tái phạm | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| `A204-R1-01` | A204 | R1 | B1 | NÊN SỬA | `tests/agent/test_chan_phai_nguoi.py:360-375` · `fls/agent/chuoi.py` `doc_json_tra_loi` nhánh `⛔ phải đối tượng` | **Bài canh "không in nội dung" rỗng ở nhánh mảng.** Đột biến N7 *(thêm 30 ký tự nội dung vào lỗi nhánh này)* **SỐNG** — 103 bài xanh: mảnh cấm `PM-A`/`không chắc`/`noi:c2` ⛔ có trong ca `[1, 2]` (Đ3: so trên tập rỗng). Mã hiện ĐÚNG *(đo: mảng chứa chuỗi `SOTK-…` ⇒ 0 rò)* | Cho ca mảng/scalar/`null` mang một chuỗi bí mật rồi đòi vắng trong lỗi | Mỗi bài "⛔ in nội dung" phải có mảnh cấm HIỆN trong đầu vào | MỞ (Dev) |
| `A204-R1-02` | A204 | R1 | B1 | GHI NHẬN | `fls/agent/chuoi.py` `doc_json_tra_loi` | **Khoá trùng ⇒ lấy khoá CUỐI, im lặng:** `{"noi:c1.chon":"DE_NGUOI","noi:c1.chon":"PM-X"}` ⇒ `PM-X`. Cũng nhận `NaN`. Cổng luật cứng vẫn bắt ứng viên sai; bar phải-người giữ bởi MÃ chặn | Ngoài hợp đồng "đúng một khối": cân nhắc `object_pairs_hook` báo trùng | Bài khoá trùng ⇒ LoiDocJson | MỞ (backlog) |
| `A204-R1-03` | A204 | R1 | B1 | GHI NHẬN | `chuoi.py` `_hoi_thoai` / `chay_skill` | **`RecursionError` thoát khỏi `LoiDocJson`** *(văn bản `[`×100000)*: vẫn thành `kq.loi` có tên nhờ `except RuntimeError`, nhưng ⛔ nêu hình dạng, ⛔ nhãn `lô j/n` *(chỉ bắt `LoiChuoi`)*. Quét `{`×60000 mất 0,58 s | Bắt `RecursionError` ở `doc_json_tra_loi` ⇒ `LoiDocJson` | — | MỞ (backlog) |
| `A204-R1-04` | A204 | R1 | B1 | GHI NHẬN | `chuoi.py` `chay_skill` đường lô · `gop.update` | **Đầu ra ngoài lô được giữ:** lô 1 trả `noi:c030.chon` (ca của lô 2) + ca bịa `noi:ZZZ.chon` ⇒ cả hai còn trong `kq.ra` *(lô sau ghi đè nếu trả; nếu lô sau bỏ ca ấy, đáp án cũ ở lại)*. Cổng `luat_ghep` ⛔ soát khoá thừa. Ca ứng viên vẫn bị luật cứng soát ⇒ rủi ro thấp | Lọc đầu ra mỗi lô theo ca của lô đó (+ đếm) | — | MỞ (backlog) |
| `A204-R1-05` | A204 | R1 | B1 | GHI NHẬN | `tools/chay_thang_voi.py` *(⛔ có trên nhánh)* | **Bộ tháng GIẢ ⛔ đo được trên `isp/A204`:** `isp/THANG` chưa gộp *(BG-380 §C ④)*. Thay bằng `bo_ca()` bể dựng 12 ca *(5 phải-người · 7 phải-nối)* — không thay được lượt tháng | Đo lại lượt tháng GIẢ sau khi gộp THANG | — | MỞ (orchestrator) |
| `A204-R1-06` | A204 | R1 | A2 | GHI NHẬN | `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_OR.md:3` | `kiem_tai_lieu` K1 ĐỎ *(1 lỗi: header `v0.2` < changelog `v0.3`)* — **xác nhận có sẵn**: tệp sinh bởi `4f8f6a9` `KQ-370b` ở `isp/OR`; các commit mã A204 *(`44acfa2`·`23ad0bd`)* ⛔ chạm tệp. ⛔ tính cho A204 | `fls-test` nâng header `v0.3` khi gộp OR | — | MỞ (fls-test) |
| `A204-R1-07` | A204 | R1 | B2 | GHI NHẬN | `fls/agent/skill/A2_PR_MAP/04_ghep_noi_dung.md` · `A204-01` Dev | **Vùng giá trị của A2.04 sau chặn:** bể giả A — 38/65 chặn, 27 còn lại đều A·B·C ⇒ mô hình chỉ đề xuất trong vùng `pm_join` đã ghép. Đồng ý `A204-01` (BA chốt) | BA/chủ chốt | — | MỞ (BA) |

## Đo R1 *(mỗi số nói nó đếm gì)*
- **Chặn tất định** *(mô hình giả TỰ VIẾT, biết toàn bể kể cả ca bị chặn)*: "nối hết" + 5 hạt "ngẫu nhiên" × bể giả A·B + bể dựng = **21 lượt** ⇒ ca **phải-người bị nối 0 · L3 bị nối 0** *(ĐÚNG đáp án nhóm `dap_an`, ⛔ theo `hinh`)*. Mẫu số: A phải-nối 27 · phải-người 26 · L3 12; B 28 · 26 · 11 *(+5 chưa chốt, 2 hình A nối đúng luật)*; dựng 7 · 5. Đầu ra mô hình BỎ+ĐẾM: A **38** · B **40** · dựng **5**. Cổng luật cứng bắt nối sai ở vùng còn lại *(ĐỎ khi mô hình nối bừa — đúng)*.
- **Yêu cầu gửi đi** *(soi cả JSON: system + messages + tools, 4/4/2 yêu cầu)*: mã ca bị chặn **0** · khoá `.hinh` **0** · `noi_dung` ca bị chặn **0** · mã PM *chỉ-thuộc* ca bị chặn **0** *(52 mã A-B soát; 2 mã dùng chung với ca được gửi là hợp lệ)*.
- **JSON** *(15 ca TỰ VIẾT, khác 13 bài Dev)*: nhận đúng **7/7** *(BOM · khoảng trắng đầu · rào không ngôn ngữ · rào lồng · số-chuỗi · `{}` · rào+chữ sau · JSON-trong-chuỗi)*, ĐỎ đúng **6/6** *(mảng sai schema · 2 khối · rào bị cắt · scalar · `null` · khối+mảng)* **0** lần in nội dung; **2 ca ngoài hợp đồng** *(khoá trùng · NaN — `-02`)* + 2 ca thoát `RecursionError` *(`-03`)*.
- **Lô**: n=0/1/20/21/40/41/65 ⇒ lô `[]`·`[1]`·`[20]`·`[20,1]`·`[20,20]`·`[20,20,1]`·`[20,20,20,5]`, mỗi ca **đúng một** lô; 65 ca + 32 chặn ⇒ `[20,13]`. Lô 3 lỗi *(max_tokens · rỗng · chữ)* ⇒ **3/3** `lô 3/4 (20 ca)` có tên, `ra=None`, `dat_cong=None`, đúng 3 lời gọi.
- **Đột biến** *(15, KHÁC M1–M18: LO_CA=21 · cắt lô thiếu 1 · hình ⛔str fail-open · `loc_ca` đưa cả gói · `chon=None` · `ly_do` ⛔ tên luật · lỗi mảng in nội dung · đường 0-ca bỏ `hop` · `HINH_L3` sai · skill bỏ ĐỊNH DẠNG/NGƯỠNG · lỗi lô bỏ số lô · bỏ đếm · rỗng⇒`{}` · nhận mảng)*: **14/15 CẮN**, **1 SỐNG** (`-01`). Lượt đầu nhiễu `.pyc` *(N9 cùng kích thước)* ⇒ chạy lại tắt bytecode, trả byte gốc, `git status` 0.
- **Cổng**: `--duong-nen --cong 5445` MỘT lần ⇒ **28 = 28** *(XFAIL 2)* · chạy **5547** · web **3 = 3** · chạy **690** · sàn 5547/690 · `git status` ngay sau = **0** · `lint-imports` 11 kept · `quet_pii_repo` 0 · `kiem_tai_lieu` 1 lỗi có sẵn *(`-06`)*.

## Changelog
- **v0.1** *(2026-11-30, `fls-test` R1 `KQ-381`)*: thêm `A204-R1-01…07` *(1 NÊN SỬA · 6 GHI NHẬN · 0 CHẶN)*.
