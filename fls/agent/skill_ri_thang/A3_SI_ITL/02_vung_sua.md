---
ten: Vùng chỉnh tay R–AT của tháng: ô người gõ · ô mặc định · theo khối
cong_cu: vung_sua
o: voi:khoi_theo_ky.*.*, voi:theo_ky.*.o_go_that, voi:theo_ky.*.o_mac_dinh, voi:tong.o_go_that, voi:tong.o_mac_dinh, voi:tong.o_trong, voi:tong.o_de
cong: tong_ky:o_go_that+o_mac_dinh
loai: lam
---
Công cụ đếm, trên dòng bank của THÁNG, ô máy ⛔ trả lời được: `o_go_that` (khối ⛔ mặc định — người gõ) ·
`o_mac_dinh` (khối có mặc định cứng) · `o_trong` = tổng hai loại · `o_de` = ô lỗi Sheets ở Classifying; theo khối.

Cách làm (bắt buộc):
1. Gọi công cụ `vung_sua` ĐÚNG MỘT LẦN, input `{}`.
2. Trả về DUY NHẤT một đối tượng JSON `{"<mã ô>": <giá trị>, …}` gồm MỌI ô công cụ trả, giá trị CHÉP NGUYÊN.
3. ⛔ tính lại · ⛔ làm tròn · ⛔ đổi kiểu (số giữ là số, chuỗi giữ là chuỗi, true/false giữ nguyên) · ⛔ thêm ô công cụ
   không trả · ⛔ bịa ô công cụ thiếu (bỏ trống — A4 sẽ bắt). ⛔ chữ nào ngoài JSON.
