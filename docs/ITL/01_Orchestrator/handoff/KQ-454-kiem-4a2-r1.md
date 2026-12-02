# KQ-454 — R1 · `WO-449` · làn `4A2` (`BG-453` @ `ed30ec3`)

| | |
|---|---|
| **Kết** | **TRƯỢT** — P0 **0** · P1 **3** · P2 **10** |
| **Phát bởi** | `fls-test` (phiên R1 `session_015KvjqLZd6kwTVgBMpAQG2M`, con của orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`) |
| **Báo cáo** | `docs/ITL/04_Test/review/R1_4A_4A2.md` |
| **Diff** | `git diff b0fad1f...origin/claude/bold-galileo-zukpaf-isp/4A2` = 7 tệp · +2.094 dòng; hợp đồng đối chiếu = `hop_dong_4a.py` @ `f53e58f` |
| **Đột biến** | 39 lượt (bản sao, ⛔ chạm nhánh làn): 34 ĐỎ · 5 SỐNG |

## Phải sửa (vòng sửa → R2 = `KQ-455`)
| Mã | Việc | Ưu tiên |
|---|---|---|
| 4A2-R1-01 | Gộp hợp đồng `f53e58f`: `pm` 6 ⇒ 9 cột (bài `test_pm_chi_muc_…` tự ĐỎ khi gộp) · ghi `A2-07_H1000` + `A2-02_HANG_CHO_DEF` (hiện luôn `[]`) · phát `R-A2-PM-H1000-LECH` (hiện chỉ đếm). Hỏi orchestrator ánh xạ D/E/F ⇒ hai mã (khuyến nghị b) | P1 |
| 4A2-R1-02 | `noi_plt` tính `Y`·`AB`·`S`·`T` trên bản sao rồi bỏ; trả thêm `l1` · `l1_nguon` · `khac_as_is["A2-08_PLT_N"]` tươi (khuyến nghị a) | P1 |
| 4A2-R1-03 | 4 đột biến SỐNG ở rule đã đo trên dữ liệu thật: ngoại tệ 0 của H1000 · dòng tổng ghi PS Nợ · bank PS Nợ · `NIS \| …` cần `.strip()` — thêm 4 bài (ĐỎ trước) | P1 |

## Ghi nhận (P2 ⇒ backlog trong BG, ⛔ bắt buộc)
`R1-04` `khoi "*"` ngoài miền hợp đồng · `R1-05` Payee/Source trong `dem` · `R1-06` công cụ đo ghi bản thô đầy đủ + hàm canh có kẽ · `R1-07` `NaN`/`Infinity` · `R1-08` PLT `n` gồm cash *(câu hỏi BA)* · `R1-09` parity chỉ 2/31 cột + gán tên theo dòng · `R1-10` BG lệch mã *(`76` ⇒ `79 passed`)* · `R1-11` `ngoai_ky` ⛔ bài · `R1-12` 14 ô kỳ 10 = P2/B1 *(1 trong 6 dòng AS-IS `#N/A`; mã `AS_IS_TRUOT` gán theo triệu chứng, ⛔ cổng `mong` số hàng thô)* · `R1-13` biên `ma_cho` F ≥ 2 bank × 1 PM + `KHOI_CA_DONG` ⛔ nối.

## Đã kiểm ĐẠT
A2-01 … A2-11 đúng ở 34/39 đột biến *(Cash `#n` · ghép tới `ID PMLine` ⛔ PMSlip · B nhiều HD ⇒ hàng chờ · Payee hai đường · LE theo Source · ⛔ lọc `Status_Final` · dung sai VND 1.000 / ngoại tệ 0 ở `pm_join`)* · 9 khoá `KHOA_KQ_A2` + hàng `l1` khoá chữ cái canon · `79 passed` · `lint-imports` `11 kept, 0 broken` · `soi_bang_tuyen` 59 tuyến · `kiem_thuyet_minh` 39/39 · `kiem_tai_lieu` ĐẠT · `quet_pii_repo` ĐẠT · parity SA kỳ 2026-09 **tái lập**: `22847 ô = khớp 22610 + lệch có tên 237 + lệch chưa giải thích 0` · riêng tư: 0 giá trị thật trong diff, 46 dòng in của công cụ đo qua `in_canh`, 0 `[CHẶN]`, bản thô đã xoá.

**⛔ ĐÃ chạy:** `pytest` toàn bộ · `--duong-nen` · `kiem_so_song` · `--h1000`/`--plt` bằng SA. Lưu ý: `dung_moi_truong_isp.sh --cong 5439` bị từ chối *(cổng ⛔ thuộc tập ISP)* — dùng `5444`.

**Mở rộng 10:36 (R1 §7):** nhánh `44b7a70`: `R1-01` hết tái hiện; ranh giới `MA_DUNG_LAI`/`HANG_CHO_DEF` 7/7 đột biến ĐỎ; kỳ 2026-10 tái lập `32178 = 32021 + 157 + 0`.
