# Bộ skill CHẾ ĐỘ THÁNG-TỪ-CSV (`WO-395`)

Dùng bởi `tools/chay_ri_thang.py` qua `fls.agent.chuoi.chay_chuoi(goc_skill=…)`. Khác bộ mặc định `fls/agent/skill/`:

| agent | bộ | vì sao |
|---|---|---|
| `A1_RI` | **ở đây** | bộ mặc định đọc ảnh TOÀN CỤC (`tests/fixture/…`, cổng `khop_khai:hr2024+hr2025` · `gi+omc+sc+ps`) ⇒ chống overfit: đọc 4 tệp CSV của THÁNG đã nạp vào kho TẠM |
| `A2_PR_MAP` | mặc định (⛔ chép) | 4 skill chỉ đọc số engine của `dau_vao` tháng ⇒ checksum A2 ⛔ đổi |
| `A3_SI_ITL` | **ở đây** | bỏ `03_tu_sinh` (MID 2026-03 toàn cục) · `04_phan_bo_bao_cao` (parity HD2 với ĐÁP ÁN `hd2_cong.json`); thêm `03_ccr_ngay` (CCR ngày từ bank CSV) |
| `A4_AUDITOR` | **ở đây** | bỏ `03_cong_hd2` (đọc `hd2_cong.json`); `report` thành `03` |

⛔ Tệp `.md` khác `README.md` trong thư mục agent mới được `nap_bo` đọc — README nằm ở GỐC, ⛔ vào checksum agent nào.
