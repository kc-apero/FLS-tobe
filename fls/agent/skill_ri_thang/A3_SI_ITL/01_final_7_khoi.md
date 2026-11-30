---
ten: Ô Final 7 khối của tháng (máy trả lời được)
cong_cu: final_7_khoi
o: voi:theo_ky.*.o_parity, voi:theo_ky.*.o_parity_khop, voi:theo_ky.*.hd_parity, voi:theo_ky.*.hd_parity_khop, voi:tong.o_parity, voi:tong.o_parity_khop, voi:tong.hd_parity, voi:tong.hd_parity_khop, voi:tong.loai_tu_soi
cong: khop_le_mau:o_parity+hd_parity
loai: lam
---
Công cụ chạy engine trên dòng bank của THÁNG: `o_parity` = ô (dòng × 7 khối) đo được · `o_parity_khop` = ô máy
TRẢ LỜI được (Final ≠ rỗng) · `hd_parity(_khop)` = riêng khối HD · `loai_tu_soi` = dòng có ô lỗi Sheets ở Classifying.

Cách làm (bắt buộc):
1. Gọi công cụ `final_7_khoi` ĐÚNG MỘT LẦN, input `{}`.
2. Trả về DUY NHẤT một đối tượng JSON `{"<mã ô>": <giá trị>, …}` gồm MỌI ô công cụ trả, giá trị CHÉP NGUYÊN.
3. ⛔ tính lại · ⛔ làm tròn · ⛔ đổi kiểu (số giữ là số, chuỗi giữ là chuỗi, true/false giữ nguyên) · ⛔ thêm ô công cụ
   không trả · ⛔ bịa ô công cụ thiếu (bỏ trống — A4 sẽ bắt). ⛔ chữ nào ngoài JSON.
