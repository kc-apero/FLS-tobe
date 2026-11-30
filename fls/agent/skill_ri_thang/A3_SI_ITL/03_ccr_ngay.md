---
ten: CCR theo NGÀY của tháng (vế Accounting từ bank txns)
cong_cu: ccr_ngay
o: ccr:tong.*, ccr:theo_ngay.*.so_gd
cong: so_khong_am
loai: lam
---
Công cụ dựng CCR theo NGÀY từ giao dịch bank của THÁNG: `ccr:tong.so_ngay` = số ngày của tháng · `so_ngay_co_gd` ·
`so_gd` = giao dịch · `so_tai_khoan` = (pháp nhân LE × tài khoản × tiền tệ) · `o_accounting` = ô vế Accounting máy điền ·
`o_trong` = ô vế Treasury (EBT · EBA) + DIF ⛔ đo được từ 4 tệp (ghi chữ `chưa đo được`, ⛔ 0) · `theo_ngay.<ngày>.so_gd`.

Cách làm (bắt buộc):
1. Gọi công cụ `ccr_ngay` ĐÚNG MỘT LẦN, input `{}`.
2. Trả về DUY NHẤT một đối tượng JSON `{"<mã ô>": <giá trị>, …}` gồm MỌI ô công cụ trả, giá trị CHÉP NGUYÊN.
3. ⛔ tính lại · ⛔ làm tròn · ⛔ đổi kiểu (số giữ là số, chuỗi giữ là chuỗi, true/false giữ nguyên) · ⛔ thêm ô công cụ
   không trả · ⛔ bịa ô công cụ thiếu (bỏ trống — A4 sẽ bắt). ⛔ chữ nào ngoài JSON.
