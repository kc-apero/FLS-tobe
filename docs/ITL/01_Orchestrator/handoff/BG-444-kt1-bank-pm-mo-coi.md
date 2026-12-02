# BG-444 — bàn giao `WO-443` M1 · KT1 bank/PM mồ côi (R2.9 · R3.1–R3.4)

| | |
|---|---|
| **Thuộc** | `WO-443` §5 · phiên DATA M1 · orchestrator `session_015KvjqM1x8KQUwywqYDqfCD` |
| **Nhánh** | `isp/KT1` → `claude/bold-galileo-zukpaf-isp/KT1` · nền `cefe1ed` |
| **Trạng thái** | **XONG PHẦN ĐO bằng ảnh 23/11 · DỞ phần đọc sống ADJUSTED** (orchestrator duyệt (a) và lệnh dừng chờ, 02/12) |
| **Kho thật** | không chạm; chỉ đọc SA (RAW) — ADJUSTED treo |

## 1 · Việc làm *(số liệu đã cập nhật sau vòng sửa §10)*
- Công cụ `tools/khai_thac_rule/kt1_bank_pm_mo_coi.py` (`doc` · `chay [--ghi]` · `--kiem`): đọc SA ⇒ bản thô `/tmp/kt1` (chmod 600) ⇒ báo cáo. Dùng lại `_bo_ba_hd1.khoa_ghep`, `cred_sheets`, `pm_join.canon_ref`.
- Báo cáo `docs/ITL/02_BA/khai_thac_rule/KT1_bank_pm_mo_coi.md` · máy đọc `ung_vien_kt1.json`. Dòng băm chéo: `bam("FLS-KIEM-BAM")` = `h:d810bc3415` (ba phiên phải bằng nhau).
- Nguồn nhãn Final: **ảnh đã commit 23/11** (12.722 dòng sổ); nối L1 sống (13.153 dòng) theo khoá+thứ tự: nối **12.721**, L1 thừa 432 (tháng mới sau 23/11, đều ở tập THÊM), sổ thừa 1. Ảnh phủ trọn HỌC và GIỮ RIÊNG.

## 2 · Tệp
`tools/khai_thac_rule/kt1_bank_pm_mo_coi.py` · `tests/khai_thac_rule/{__init__,_nap_kt1,test_kt1_nen,test_kt1_quy_nap}.py` · `docs/ITL/02_BA/khai_thac_rule/{KT1_bank_pm_mo_coi.md,ung_vien_kt1.json}` · phiếu này.

## 3 · Bài — 53, ĐỎ trước
- ĐỎ trước thật (hàm chưa có ⇒ AttributeError): nền (mồ côi, nhãn hợp lệ R3.5, đặc trưng dòng, ghép khoá) 12 đỏ → 27 xanh; quy nạp/QC-1/`do_phu`/ghép tiền RA 15 đỏ → 42 xanh. Các bài sau (R3.1, R2.9, in an toàn, cổng riêng tư, `do_manual`, `pm_dong`) thêm sau khi viết hàm.
- **Chỗ yếu thật:** băm · tách token · tách tháng · bao cổ `hat_giong` viết **mã trước** nên 15 bài nền xanh ngay lượt đầu; ĐỎ của chúng chỉ chứng minh qua đột biến dưới.

## 4 · Đột biến chứng minh ĐỎ (phá → chạy → thấy đỏ → trả nguyên)
```
ĐỎ ✓ QC-1: ho_tro_giu=0 coi là đạt → 2 failed, 50 passed
ĐỎ ✓ băm: đổi tiền tố khoá v1→v2 → 3 failed, 49 passed
ĐỎ ✓ tách tháng: GIỮ kéo dài tới 2026-01 → 1 failed, 51 passed
ĐỎ ✓ quy nạp: nhận rule KHÔNG thuần → 3 failed, 49 passed
ĐỎ ✓ R3.5: bỏ mặc định khối HD → 2 failed, 50 passed
ĐỎ ✓ riêng tư: số TK ra chữ rõ → 1 failed, 51 passed
ĐỎ ✓ R3.4: PM so cả giờ thay vì ngày → 1 failed, 51 passed
ĐỎ ✓ R3.4: bank so cả giờ thay vì ngày → 1 failed, 51 passed
ĐỎ ✓ ghép khoá: bỏ thứ tự seq → 1 failed, 51 passed
ĐỎ ✓ mồ côi: coi #N/A là đã ghép → 2 failed, 50 passed
trả nguyên → 52 passed (nay 53)
```
Cổng `--kiem` trên dữ liệu thật: (1) `tk` ra chữ rõ ⇒ `KẾT: ĐỎ riêng tư — 3 mục … ⇒ ⛔ ghi` (exit 1) · (2) sửa 1 ký tự báo cáo ⇒ `ĐỎ — … KHÁC bản đã commit` (exit 1) · (3) thiếu tệp ⇒ `ĐỎ — … ⛔ có bản đã commit` (exit 1) · trả nguyên ⇒ `ĐẠT` (exit 0).
Một đột biến lúc đầu **XANH** (so ngày: chỉ phá phía bank mà PM đã `floor`) ⇒ bổ sung ca bank có giờ, tách thành hai đột biến, đều đỏ.

## 5 · Cổng (dòng KẾT nguyên văn)
- `python -m pytest tests/khai_thac_rule -p no:cacheprovider` → `65 passed` *(sau vòng sửa §10; bản đầu 53)*
- `.venv/bin/lint-imports` → `Contracts: 11 kept, 0 broken.`
- `python docs/ITL/_tools/kiem_tai_lieu.py` → `✅ cong tai lieu DAT — va no da do duoc that (632 file, 3581 bang, 1038 o ngay, 109 ma QD), khong chi 'khong thay loi'`
- `python tools/khai_thac_rule/kt1_bank_pm_mo_coi.py --kiem --itl anh` → `KẾT: ĐẠT — chạy lại khớp báo cáo đã commit`
- Tự soát riêng tư: `sed -E 's/h:[0-9a-f]{10}//g' <tệp> | grep -cE '[0-9]{6,}'` → 0 (md) · 0 (json); `grep -c '@'` → 0 · 0; token ngoài hạt giống dạng rõ: cổng `soat_rieng_tu` trong công cụ = 0. *(Lưu ý: 10 hex của băm có thể chứa 6+ chữ số liền — phải gạt băm trước khi grep.)* Tên tab dài số (`…_conflict<số>`) và tên ảnh có ngày được rút `…`/`<ngày>` trong báo cáo.
- ⛔ không chạy `--duong-nen`.

## 6 · Kết quả chính (đo trên ảnh 23/11; mỗi số nói nó đếm gì ở báo cáo)
- **§5.1 nền:** 13.153 dòng L1 · có ID PMLine 3.549 (27,0%) · mồ côi 9.604 (Nợ 2.124 · Có 7.478). AP: 2.700/9.967 · 53.046 ô · 42% — **ghi cả hai, ⛔ chọn**; 53.046/42% **CHƯA ĐO ĐƯỢC** (cần Manual sống).
- **R2.9:** **0** cột L1 trỏ `PC11`; quét 16 tab RAW: **0** ô công thức nhắc `PC11`; tab PC11 lỗi `#REF!` (khớp `_AUDIT_ALIGNMENT_ROADMAP.md:85`). Đ1: `PC11` có ở 20 tệp `docs/`, 0 tệp `fls/`, 1 tệp `tools/` (công cụ này).
- **R3.1** (HỌC/GIỮ/THÊM): A 8/3/33 · B 33/22/64 · C 4/4/382 · D 38/34/103 (lệch AP 77·56·60·136 vì nguồn/định nghĩa khác). Nhóm A: HD khớp 8/8 · 2/3 · 24/27; CDT1 8/8 · 0/0 (mẫu số 0) · 16/20.
- **R3.2:** `Check list mapping` = 8 hàng văn bản, 0 ô công thức ⇒ không phải bảng mẫu máy đọc. 5 loại ⇒ đo gián tiếp bằng từ hạt giống + chiều (bảng §4 báo cáo); mẫu `thu_tien`/`lai`/`doanh_thu_nen_tang` cho 1 nhãn `pay_type`, `hd` gần thuần — **mẫu yếu**, chưa phải rule.
- **R3.3** rule `ĐỦ ĐIỀU KIỆN / CHƯA KIỂM ĐƯỢC / TRƯỢT` mỗi khối: HD 22/16/20 · Loại GD 2/0/0 · CDT1 4/3/18 · Ngày DV bắt đầu 9/5/25 · Ngày DV kết thúc 3/8/29 *(sau vòng sửa §10)* · ID Payee 1/8/2 · Hoá đơn 9/11/2. **GIỮ RIÊNG** (dòng học được → phủ bởi rule ĐỦ): HD 859→233 · Loại GD 217→217 · CDT1 444→36 · ID Payee 551→10 · Hoá đơn 29→16 · Ngày DV bắt đầu 1.005→55 · Ngày DV kết thúc 1.004→8.
  - ⚠ Cột "nghiêm" (tính cả dòng GIỮ có Final mặc định là sai): HD 19/22 · Loại GD 1/2 · CDT1 1/4 · ID Payee 1/1 · Hoá đơn 0/9 · Ngày DV bắt đầu 9/9 · Ngày DV kết thúc 3/3. Rule `chieu=CO ⇒ Tạm ứng bình thường` là **lệch chọn** do loại dòng mặc định khỏi tập học.
- **R3.4** (tiền RA mồ côi; tất cả PM; 1 ứng viên): dung sai 0 — HỌC 20/1.702 · GIỮ 6/793; dung sai 3 — HỌC 73 · GIỮ 23; dung sai 7 — **91/1.702 (HỌC), 81/793 (GIỮ)**; HD khớp 80/87 · 48/78 · 57/149 (HỌC/GIỮ/THÊM), CDT1 khớp 23/32 · 27/46 · 16/121. Ứng viên ≥2: 49 · 38 · 78 (dung sai 7).

## 7 · GIẢ ĐỊNH
Ngưỡng 5 (orchestrator) · THÊM chỉ đo · hội ≤ 3 đặc trưng khác tên (≤ 1 token/rule) · phủ tham lam dừng khi thêm < 5 · Final mặc định/rỗng/lỗi/`Input here` ⇒ loại ở cả ba tập · **CDT1 mặc định `SHQ2` so PHẦN MÃ của ô `SHQ2 | <tên>`** (orchestrator chấp nhận; chủ xác nhận sau) · tiền RA = PS Có > 0 · "ngày TT PM" = cột `Timestamp` của PM, so theo NGÀY · khối ngày dịch vụ: Final là KỲ `YYYYMM` ⇒ nhãn `K<±n>` (lệch tháng so với tháng bank); serial ngày nếu có ⇒ `T<±n>:<đầu/giữa/cuối>` · mã PM `PM\d{5}(-\d+)?`, nhóm A/B/C/D theo `phan_nhom_r31`.

## 8 · Chỗ yếu
- Rule chỉ có BĂM (token/TK/Source) ⇒ chủ duyệt theo số liệu, không đọc được từ; nhãn ngoài ảnh commit và Hoá đơn cũng băm.
- Giữ riêng nhỏ (1.006 dòng mồ côi nối sổ) ⇒ rule hỗ trợ GIỮ 1–3 dòng "ĐỦ ĐIỀU KIỆN" rất mong manh.
- Không phân biệt nhãn người gõ với nhãn công thức (cần Manual).
- Tháng sau 23/11 (432 dòng L1) chưa có nhãn.
- **Lỗi của tôi:** commit `3f907a9` ghi nhầm mã phiên ở trailer (đúng: `session_015KvjqLkGZct4pD1T1f6ad6`; ⛔ force nên không sửa). Commit `dcb98d7` lỡ cắt cụt công cụ do một lệnh sửa sai, đã phát hiện ở cổng và khôi phục ở commit kế (53 bài + `--kiem` ĐẠT). Log phiên: lỡ in 2 ô văn bản quy trình ở `Check list mapping` (không phải giá trị giao dịch), đã báo orchestrator; ⛔ chép lại.

## 9 · Việc dở
1. Đọc sống ADJUSTED (`values.get` treo; đã nâng hạn 300s + khối 2.000 hàng, chưa thành công): chạy `kt1_bank_pm_mo_coi.py doc --phan adj` rồi `chay --itl song --ghi` ⇒ (a) đối chiếu Final sống ↔ ảnh trên tháng chung, (b) đo 53.046 ô Manual · 42% mặc định, (c) thêm 432 dòng tháng mới vào THÊM.
2. Chủ duyệt rule + hạt giống; xác nhận ngưỡng 5, CDT1 `SHQ2`.

## 10 · Vòng sửa (orchestrator soát @ 614ca9c — P1)
**Lỗi:** nhãn khối `svc_start`/`svc_end` trong `ung_vien_kt1.json` dạng `T+5145:GK` — lệch ~5.145 tháng. **Nguyên nhân (đo):** Final của hai khối ngày dịch vụ là KỲ `YYYYMM` (số 6 chữ số; ảnh 23/11: `svc_start` 12.709/12.722 ô có đúng 6 chữ số), ⛔ phải serial ngày; `nhan_svc` đọc `202503` như serial ngày. Đ1 trước khi kết luận: ảnh ghi kiểu `chu` số thập phân, ⛔ có ô dạng ngày.
**Sửa:** `nhan_svc` nhận `YYYYMM` (năm 2000–2100, tháng 1–12) ⇒ `K<±n>`; serial 30.000–70.000 ⇒ `T<±n>:…`; còn lại (chữ · `Input here` · số lạ · bool) ⇒ loại.
**ĐỎ trước:** 9 bài đỏ (`test_nhan_svc_ky_yyyymm_so_hoac_chuoi`, 10 ca `test_nhan_svc_loai_gia_tri_khong_phai_ky_hay_ngay`, `test_nhan_svc_khong_bao_gio_ra_lech_hang_nghin_thang` — mọi nhãn phải trong ±120 tháng) ⇒ sau sửa `65 passed`.
**Đo lại:** nhãn hai khối ngày chỉ còn `K+0` · `K-1` · `K-2` (lớn nhất 2 tháng); loại: `svc_end` HỌC 1 · GIỮ 2 · THÊM 11 · `svc_start` HỌC 0 · GIỮ 1 · THÊM 9.
Rule `ĐỦ / CHƯA / TRƯỢT`: Ngày DV bắt đầu **9/5/25** · Ngày DV kết thúc **3/8/29**; GIỮ RIÊNG phủ 55/1.005 và 8/1.004 (đúng cả hai). Các khối khác ⛔ đổi.
**Bài học:** bản đầu ⛔ có bài nào buộc nhãn tương đối nằm trong một biên hợp lý ⇒ lỗi lọt; nay có (±120 tháng).
