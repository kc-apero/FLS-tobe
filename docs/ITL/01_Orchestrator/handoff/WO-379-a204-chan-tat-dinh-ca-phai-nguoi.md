# WO-379 — A2.04 ghép theo nội dung: **chặn TẤT ĐỊNH** ca phải-để-người / L3 trước mô hình + siết skill

| | |
|---|---|
| **Trạng thái** | `MO` — 30/11 |
| **Phát bởi** | orchestrator · 2026-11-30 |
| **Nhận** | `fls-dev` — nhánh `claude/bold-galileo-zukpaf-isp/A204` (nền = nhánh làm việc + `origin/claude/bold-galileo-zukpaf-isp/OR` gộp vào nhánh bước — cần đường `openrouter` + `fleet_eval_voi.py --ma-tran`) |
| **Dải phiếu** | `BG-380` · `KQ-381` (R1) · `KQ-382` (R2 cuối). Số trống kế tiếp: **383** |

## Vì sao — số THẬT 29–30/11 (OpenRouter, Opus 5.5, G0 BÓNG ⛔ ghi sổ)
| | GIẢ A | THẬT A | GIẢ B | THẬT B |
|---|---|---|---|---|
| nối sai | 2 | **11** | 1 | **7** |
| tỉ lệ nối sai | 1,0 | **0,4583** | 0,5 | **0,3333** |
| recall phải-nối | 0 | 0,4483 | 0,0333 | 0,4667 |
| **ca phải-để-người bị nối** *(bar 0)* | 2 | **8** | 1 | **7** |
| **L3 bị nối** | 0 | **1** | 0 | 0 |

Tập nhỏ 29/11: 2 ca phải-để-người bị nối / 9. ⇒ Bar 0 KHÔNG thể giao cho prompt: ca thuộc nhóm phải-để-người / L3 phải bị loại bằng LUẬT MÃ trước khi tới mô hình; mô hình chỉ được đề xuất trong vùng còn lại.

## Tiêu chí nghiệm thu
| AC | Mong |
|---|---|
| AC-1 · luật phân nhóm có nguồn | Đo (Đ1: `docs/` LẪN `fls/`+`tools/` — skill `A2_PR_MAP/03_hang_cho_nguoi.md` · `04_ghep_noi_dung.md` · `fls/agent/ghep_noi_dung.py` · `tools/dung_be_giu_rieng.py` nhóm `phai_nguoi`/`l3`/`chua_chot`/`phai_noi` · BA spec): định nghĩa nhóm phải-để-người + L3 hiện ở đâu, có tất định từ dữ liệu dòng không. Có ⇒ dùng lại; không ⇒ HOI BA (⛔ tự chế luật) |
| AC-2 · chặn tất định | `fls/agent/` : trước lời gọi A2.04, ca thuộc nhóm phải-để-người / L3 ⇒ KHÔNG gửi mô hình, đánh dấu "để người" có tên luật; đầu ra mô hình (nếu trả) cho ca bị chặn ⇒ BỎ + đếm. Bài: bể A/B GIẢ có ca phải-người ⇒ 0 bị nối với MỌI mô hình giả (kể cả mô hình giả "nối hết") |
| AC-3 · siết skill vùng còn lại | prompt A2.04: ngưỡng chắc chắn, được phép "không chắc ⇒ không nối", định dạng lý do; ⛔ đổi bar |
| AC-4 · đo lại | lệnh CHỦ chạy (Cloud Shell, OpenRouter): bể A/B + `--ma-tran` (Opus 5.5 · Sonnet 5.5 · Haiku 5.5 · tuỳ chủ C1) ⇒ report so TRƯỚC/SAU: nối sai · recall · ca phải-người bị nối (mong **0** mọi mô hình) · L3 bị nối (mong **0**) · USD THẬT |
| AC-5 | `--duong-nen` ĐẠT (sàn = thu thập thật + bài ghim; ⛔ 5433) · `kiem_tai_lieu` · `lint-imports` · `quet_pii_repo` 0 · sổ phát hiện 10 cột |

## Luật
⛔ gọi API thật ở phiên cloud · ⛔ dữ liệu thật/khoá vào repo · ⛔ hạ bar · ⛔ sửa `tests/nghiem_thu/` · Đ1–Đ5.
