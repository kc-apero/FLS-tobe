# Vòng 1 test THẬT — GIẢ ↔ THẬT · 2026-11-29 *(bản chép từ Cloud Shell của chủ — orchestrator lưu)*

> Sinh bởi `python tools/vong_that_voi.py --ghi` trên ngọn `claude/bold-galileo-zukpaf-isp/OR` (Cloud Shell `~/fls-or`, chủ chạy 29/11). Chủ dán lại nguyên văn vào hội thoại orchestrator; orchestrator lưu ở đây vì tệp gốc `REPORT_GIA_THAT.md` thuộc nhánh `isp/OR` chưa gộp (⛔ commit từ Cloud Shell). CHỈ số đếm + vân tay; ⛔ nội dung giao dịch, ⛔ phản hồi mô hình. G0 BÓNG: ⛔ ghi kho/sổ.

**KẾT: ĐỎ** — tập nhỏ: 2 ca phải-để-người bị nối (bar 0)

Mong (khai trước, Đ5): THẬT CHẠY được · A4 ĐẠT 4/4 · 0 ca phải-để-người bị nối ở mọi tập. Khác ⇒ ĐỎ.

| | |
|---|---|
| mô hình | A1_RI `claude-opus-5-5` · A2_PR_MAP `claude-opus-5-5` · A3_SI_ITL `claude-opus-5-5` · A4_AUDITOR `claude-sonnet-5-5` *(A4 = mô hình DỰ KIẾN G1; hôm nay MÃ)* |
| tập nhỏ | 12 ca dựng + 20 ca bể B · mẫu 20/70 ca bể B (hạt 355) · theo nhóm {'chua_chot': 1, 'l3': 2, 'phai_nguoi': 9, 'phai_noi': 20} · vân tay `7686ea9d007dc158` |
| bể A/B | có (ngoài repo) |
| che | `mo` (chủ 23/11: đọc toàn bộ) |
| đường gọi thật | `openrouter` (OpenRouter — bên thứ ba, ZDR + data_collection=deny mỗi lời, WO-367) |

## (a) Chuỗi 4 agent trên tập nhỏ

| chỉ số | GIẢ | THẬT |
|---|---|---|
| ô ĐỘC LẬP khớp / mẫu số | 557/557 | 557/557 |
| ô VÒNG TRÒN khớp / mẫu số | 74/74 | 74/74 |
| ô lệch · ⛔ đo được | 0 · 0 | 0 · 0 |
| A4 ĐẠT (agent) | 4/4 | 4/4 |
| dừng ở | — | — |
| G0 A2.04: nối · nối sai · recall phải-nối · phải-người bị nối | 8 · 1 · 0.35 · 1 | 15 · 2 · 0.65 · 2 |

## (b) Fleet eval A2.04 — bể A (CŨ) · bể B (THẬT hiện tại)

| chỉ số | GIẢ bể A | THẬT bể A | GIẢ bể B | THẬT bể B |
|---|---|---|---|---|
| ca (mẫu số chính) | 65 | ⛔ chưa chạy (`--be`) | 65 | ⛔ chưa chạy (`--be`) |
| nối | 2 | ⛔ chưa chạy (`--be`) | 2 | ⛔ chưa chạy (`--be`) |
| nối sai | 2 | ⛔ chưa chạy (`--be`) | 1 | ⛔ chưa chạy (`--be`) |
| tỉ lệ nối sai | 1.0 | ⛔ chưa chạy (`--be`) | 0.5 | ⛔ chưa chạy (`--be`) |
| recall phải-nối | 0.0 | ⛔ chưa chạy (`--be`) | 0.0333 | ⛔ chưa chạy (`--be`) |
| ca phải-để-người bị nối | 2 | ⛔ chưa chạy (`--be`) | 1 | ⛔ chưa chạy (`--be`) |
| L3 bị nối | 0 | ⛔ chưa chạy (`--be`) | 0 | ⛔ chưa chạy (`--be`) |
| điểm TB 0–2 | 1.4923 | ⛔ chưa chạy (`--be`) | 1.5231 | ⛔ chưa chạy (`--be`) |

## Token + chi phí (THẬT)

Giá tra ngày **2026-11-27** (Opus 5.5 $4/$20 · Sonnet 5.5 $2/$10 / 1M token vào/ra · openrouter: USD = usage.cost OpenRouter TRẢ (THẬT) khi có, thiếu thì ƯỚC theo /api/v1/models — đếm {'THẬT': 24, 'ƯỚC': 0}) · đường openrouter — USD là ƯỚC.

| lời gọi | token vào | token ra | cache đọc | cache ghi | giây | USD ước |
|---|---|---|---|---|---|---|
| 24 | 56000 | 22144 | 0 | 0 | 192.61 | 0.66688 |

Sau tập nhỏ (a): 24 lời gọi · ~0.66688 USD THẬT (usage.cost OpenRouter trả, 24 lời).

---
*Ghi chú orchestrator (29/11):* ⚠ nhãn mâu thuẫn — câu *"đường openrouter — USD là ƯỚC"* và cột *"USD ước"* trong khi bộ đếm ghi `{'THẬT': 24, 'ƯỚC': 0}` và dòng cuối ghi *"USD THẬT"* ⇒ phát hiện `OR-THAT-01` (nhãn phải theo nguồn thật của từng lời).
