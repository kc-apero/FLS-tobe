# KQ-462 — chạy THẬT chuỗi 4A kỳ 2026-09 (WO-449 · bước dữ liệu · làn 4A4)

**A3 chạy với khoá TẠM, 0 rule, `ncc=None` ⇒ số A3 là NỀN (mồ côi chưa rule), ⛔ phải hiệu quả rule.** Khoá 32 byte `secrets.token_bytes` sinh trong tiến trình, ⛔ đĩa/biến môi trường/log/tệp ra; tệp ra băm bằng khoá ấy đã XOÁ sau khi đếm.
Ghi nhận thiết kế: `a3_luat.de_xuat` đòi khoá kể cả khi 0 rule băm (đúng Đ5 cho staging — ở staging có `FLS_KHOA_BAM_HEX`).

Chỉ số đếm; ⛔ giá trị ô · số TK · tên · Số CT · email. Cây: `claude/bold-galileo-zukpaf` @ 53deabd (nhánh cục bộ `chay-that`, ⛔ commit mã). Nguồn: sổ RAW (SA chỉ-đọc), ⛔ ADJUSTED; đáp án HD1 = ảnh `itl_ledge_adjustment_song_20261123.json` (ảnh 23/11, ⛔ sổ sống).
Chạy bằng script NGOÀI repo (đọc sổ → dựng RI ở /tmp 700/600 → `chay_4a.main`; KHÔNG `--that`, 0 lời gọi mô hình). Mã thoát `1`, `KẾT: ĐỎ` (xem §6).

## 1 · Số dòng mỗi họ — gốc (hàng thô của tab) → RI → L1 (đếm HÀNG)
| họ | gốc (hàng thô, kể cả hàng tiêu đề) | RI | ra L1/ITL |
|---|---|---|---|
| bank (`Transaction Mapping L1` A:G) | 14.267 hàng thô → **13.153** có dữ liệu A:G | 13.153 (bỏ 1.112 hàng trống ngày không phải số) | **13.153** dòng L1 = ITL; thuộc kỳ 2026-09: **737** |
| p100 (`PM_Unpivot`) | 3.910 | 3.909 | — (chỉ mục tra cứu PM) |
| pe (`PE_Unpivot`) | 2.957 | 2.956 | — |
| pi (`PI_Unpivot`) | 3.465 | 3.464 | — |
| h1000 (6 tab `1.3 Ledger`) | 12.074 dòng có ngày | 12.074 | — |
| plt (4 tab MID 3) | 3.254 (GI 408 · OMC 890 · SC 741 · PS 1.215) | 3.254 | — |
| Mapping Master | 76 | 76 Source có LE | — |
`cash` ⛔ có (L1 ⛔ có cột sổ ⇒ mọi dòng `Sổ`=112; BAO_CAO cảnh báo `W-THIEU: cash`). Cổng `mong` số hàng thô khớp 100% (11/11 tab). ⚠ Xuất ITL/L1 là **cả 13.153 dòng** (mọi tháng), ⛔ lọc theo kỳ — số dòng kỳ 09 (737) tôi lọc lại sau ở bước đếm.

## 2 · Σ Nợ/Có xuyên suốt (A4-01)
A4-01 **XANH · 0 bất thường**: nhóm `Tài khoản × tiền tệ × ngày` L1↔ITL **4.269** · RI↔L1 **4.269**.
⚠ Giới hạn đo [Inference]: gốc (đọc lại A:G của L1) và RI (dựng từ CHÍNH L1) cùng một nguồn ⇒ A4-01 kiểm phép dựng/ghép, ⛔ kiểm A1 thật (RI sao kê gốc chưa có).
Σ RI bank kỳ 09 (đơn vị tỷ, 2 chữ số; mỗi tiền tệ một dòng): VND 230 dòng · Nợ 21,23 · Có 21,12 · USD 473 dòng · Nợ 0,01 · Có 0,01 · SGD 25 dòng · HKD 9 dòng (< 0,005 tỷ).

## 3 · Hình ghép của dòng bank thuộc kỳ 09 (737 dòng) — tính lại bằng `xep_ca_lat` trên RI
A **83** · F **11** · B/C/D/E **0** · **643** dòng ⛔ nằm trong nhóm hình nào (không có mã ref khớp PM) = 737 − 94. Toàn bộ kỳ (13.153 dòng): A 2.437 · B 30 · C 377 · D 27 · E 200 · F 490.

## 4 · Hàng chờ theo lý do (kỳ 09 / toàn bộ)
**61 / 3.171** — `HINH_F` (A2) 11 / 490 · `A4_GO_GHEP` (A4) 50 / 2.426 · `B_NHIEU_HD` 0 / 18 · `HINH_D` 0 / 27 · `HINH_E` 0 / 200 · `H1000_SIGMA` 0 / 10.
Nguồn ô (7 khối × dòng) kỳ 09 theo L1_NGUON (31 cột): `TRONG` 19.498 · `RI` 7.544 · `ENGINE` 964 (đếm Ô).

## 5 · HD1 (A4-12) — kỳ 09
Mẫu số **4.585 ô** (655 dòng × 7 khối) · khớp **39** · lệch **0** · FLS để trống **4.546** ⇒ **0,85 %** (39/4.585).
Theo khối (khớp/655): hd 9 · pay_type 9 · cdt1 9 · id_payee 12 · svc_start 0 · svc_end 0 · invoice 0.
Ô "khác AS-IS" có tên (⛔ tính trượt; **574**): `A2-02_HANG_CHO_DEF` 63 · `A2-02_MA_DUNG_LAI` 14 · `A2-04_PAYEE_PI` 497. `A2-02_AS_IS_TRUOT` gán **0** (xem §7).
Lệch = 0 vì A3 không rule ⇒ FLS chỉ điền khi A2/RI có (đúng nền); phần để trống là chỗ rule/A3 phải bù.

## 6 · Bất thường theo mã (toàn bộ → kỳ 09) và KẾT
| mã | mức · trạng thái | toàn bộ | kỳ 09 |
|---|---|---|---|
| A4-03 | CO · `DA_SUA` (`GO_GHEP` ô `AK`) | 852 | 17 |
| A4-07 | CO · `CHI_BAO` (CCR) | 12.456 | 40 |
| A4-09 | **DO** · `CHI_BAO` (CONFIG: vendor/CDT1 ngoài danh mục) | **1.396** (`id_payee` 1.391 · `cdt1` 5) | 50 (48 · 2) |
| A4-10 | CO · `CHI_BAO` | 389 (`hd` 168 · `cdt1` 151 · Σ PM≠tiền bank 70) | 0 |
| A4-14 | CO · `CHI_BAO` | 17 | 0 |
| A4-15 | CO · `CHI_BAO` | 114 | 0 |
V1 tự áp **852** · chờ người **0** · V2 chạy lại **852** · lời gọi mô hình A4 **0** · phép "chưa đo được" **0**. CCR: **41** nhóm · **287** dòng (Treasury · EBA · DIF = `chưa đo được` D8). Cách ly ① 15 tệp mở · ② 12 tệp mở · **vi phạm 0 · mạng 0**. 3,7 s.
**KẾT BAO_CAO = ĐỎ** — duy nhất vì A4-09 (cấu hình, ⛔ tự sửa): 1.396 giá trị `id_payee` (64 trong số đó là chuỗi có khoảng trắng — giống văn bản tự do) + 5 `cdt1` không có trong danh mục lấy từ ảnh `tests/fixture/cau_hinh/` (91 vendor · 7 CDT1). ⛔ biết danh mục ảnh có cũ hơn kho thật không.

## 7 · Phát hiện khi chạy dữ liệu thật (⛔ sửa — chờ lệnh)
1. **`A2-02_AS_IS_TRUOT` gán 0 dòng trên dữ liệu thật** (4A2 đo 6 dòng trên sổ sống 02/12) vì HAI vế của vị từ (`_hinh_a`/`_ung_vien_truot`, bản R2-05) ⛔ khớp A2 thật:
   - (a) vế `l1_nguon["N"] == ENGINE`: A2 thật gán nguồn ô `N` = **`RI`** (83/83 dòng hình A kỳ 09; `ENGINE` ở `N`: 0). Bài của tôi dùng A2 giả mang `ENGINE` ⇒ xanh sai. [Đ2/Đ3: bài đo trên tập tự dựng.]
   - (b) vế "AS-IS Classifying ba khối = `Need to manual input`" đọc từ ảnh 23/11: 83 dòng hình A đều CÓ giá trị (`hd` 82 có · 1 rỗng; `pay_type` 83 có; `cdt1` 77 có · 6 rỗng) ⇒ **0** dòng thoả; 4A2 đo `#N/A` ở 15 cột H…V trên SỔ SỐNG, ảnh 23/11 ⛔ chứa trạng thái ấy.
   ⇒ Hệ quả: HD1 kỳ 09 hiện ⛔ trừ ô trượt AS-IS nào; 82 dòng "khác AS-IS" ở §5 chỉ gồm 3 mã còn lại. Đề xuất: vế (a) đổi sang "`ID PMLine` có giá trị"; vế (b) cần nguồn AS-IS sống (cột `Classifying` của sổ RAW) thay ảnh — cần quyết định.
2. **ITL/L1 ra theo CẢ L1 (13.153 dòng), ⛔ lọc theo kỳ**: `ky` chỉ đặt tên tệp. Đếm "hình A của tháng" (A4-12 cổng AS_IS_TRUOT) vì vậy đếm 2.437 (mọi tháng) so với 83 (kỳ 09).
3. **A4-09 ĐỎ** dựa danh mục ảnh trong repo (⛔ kho): cần `--tham-chieu` từ kho/IX.VEN thật để kết luận "ngoài danh mục" đúng.
4. **Khoá `Mã TK` của CCR**: chạy lần 1 để `Mã TK` trống ⇒ CCR 0 nhóm (A4-07 13.153/13.153 chỉ báo); sau điền bằng `hd.MAU_MA_TK` trên `Tài khoản` ⇒ 41 nhóm / 287 dòng. Công cụ lô cần dựng `Mã TK` khi dựng RI từ L1.

## 8 · KHÔNG đo được và vì sao
- A3 hiệu quả rule (kho rule rỗng, ⛔ khoá thật) · mô hình (không `--that`) · RI sao kê gốc độc lập với L1 (A1 thật) · `cash` (L1 ⛔ có sổ) · `pe_cdt1` (RATE) · Treasury/EBA/DIF (D8) · AS-IS trượt trên sổ sống (cần đọc cột `Classifying` sống).
