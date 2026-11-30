---
ten: Nguồn Bank txns — tệp CSV tháng
cong_cu: nguon_bank
o: nguon:bank.*
cong: khop_khai_thang:bank
loai: lam
---
Họ 1/4 · Bank txns — giao dịch bank của tháng (bảng `Transaction Mapping L1` của RI). Công cụ đọc họ này trong kho TẠM của lượt, trả `so_dong` (số dòng dữ liệu của tệp CSV) ·
`dem_dong` (máy đếm lại trong kho) · `van_tay` (checksum nội dung 16 hex) · `cho_rong` (true ⇔ người vận hành khai
họ này được phép 0 dòng ở tháng này).

Cách làm (bắt buộc):
1. Gọi công cụ `nguon_bank` ĐÚNG MỘT LẦN, input `{}`.
2. Trả về DUY NHẤT một đối tượng JSON `{"<mã ô>": <giá trị>, …}` gồm MỌI ô công cụ trả, giá trị CHÉP NGUYÊN.
3. ⛔ tính lại · ⛔ làm tròn · ⛔ đổi kiểu (số giữ là số, chuỗi giữ là chuỗi, true/false giữ nguyên) · ⛔ thêm ô công cụ
   không trả · ⛔ bịa ô công cụ thiếu (bỏ trống — A4 sẽ bắt). ⛔ chữ nào ngoài JSON.
