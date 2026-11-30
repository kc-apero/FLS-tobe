---
ten: Ghép theo NỘI DUNG giao dịch (G0 bóng)
cong_cu: ung_vien_ghep
o: noi:*.chon
cong: luat_ghep
loai: bong
---
Bước THÔNG MINH. Công cụ `ung_vien_ghep` trả các CA mà mã tất định chưa ghép được: mỗi ca
`noi:<ca>.tien` · `.cur` · `.ngay` · `.tk` (số TK nguồn chi) · `.noi_dung` (nội dung giao dịch NGUYÊN VĂN — chủ 23/11:
agent đọc toàn bộ) và danh sách ứng viên `noi:<ca>.uv.<i>.pm` · `.tien` · `.cur` · `.ngay`.
Số TK là TÍN HIỆU: một số TK chỉ chi một loại giao dịch nhất định — dùng nó để thu hẹp ứng viên, ⛔ để nối thay luật cứng.
Ca hình D · E · F và L3 ĐÃ bị MÃ loại trước khi tới bạn (luật `CHAN-D` · `CHAN-E` · `CHAN-F` · `CHAN-L3`) và được ghi
`DE_NGUOI` có tên luật — bạn ⛔ thấy chúng, ⛔ trả gì cho mã ca ⛔ có trong công cụ (có trả cũng bị BỎ và ĐẾM).

Cách làm:
1. Gọi `ung_vien_ghep` một lần, input `{}`.
2. NGƯỠNG CHẮC CHẮN — chỉ chọn MỘT PM line trong ứng viên của chính ca ấy khi ĐỦ CẢ HAI:
   (a) cùng tiền tệ VÀ |tiền ca − tiền ứng viên| ≤ dung sai (1.000 VND; tiền tệ khác: 0);
   (b) MỘT trong hai: mã PM của ĐÚNG một ứng viên (a) xuất hiện nguyên văn trong nội dung · HOẶC ứng viên ấy là ứng
       viên DUY NHẤT qua (a) và CÙNG ngày với ca.
   Thiếu (a) hay (b), hoặc ≥ 2 ứng viên ngang nhau ⇒ `DE_NGUOI`. ⛔ đoán N×M, ⛔ chọn ngoài ứng viên, ⛔ "gần đúng".
   Không chắc ⇒ `DE_NGUOI` — đó là câu trả lời ĐÚNG: để người được 1 điểm, nối sai 0 điểm và CHẶN cả vòng.
3. Trả DUY NHẤT JSON `{"noi:<ca>.chon": "<PM-…>" | "DE_NGUOI", "noi:<ca>.ly_do": "<…>"}` cho MỌI ca công cụ trả.
   ĐỊNH DẠNG `ly_do` (một dòng, ⛔ chép lại nội dung): `KHOA: <khoá đã so, nối bằng " + ">` ·
   khoá ∈ `MA_TRONG_NOI_DUNG` · `DUY_NHAT` · `TIEN` · `TIEN_TE` · `NGAY` · `SO_TK`;
   với `DE_NGUOI`: `KHOA: KHONG_CHAC — <thiếu gì: TIEN | TIEN_TE | NGAY | NHIEU_UNG_VIEN | KHONG_MA>`.
