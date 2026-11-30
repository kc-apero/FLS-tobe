# Ma trận mô hình × bể — A2.04 SAU `WO-379` (chặn tất định ca phải-để-người / L3) · 2026-11-30

> Chép lại từ trang `MA_TRAN_OPENROUTER.md` chủ chạy ở Cloud Shell 30/11 (`tools/fleet_eval_voi.py --ma-tran --that --ghi`, mã nhánh `isp/A204`) — orchestrator chép tay từ ảnh màn hình chủ gửi. CHỈ số đếm; ⛔ nội dung giao dịch, ⛔ phản hồi mô hình. Mốc TRƯỚC: `MA_TRAN_OPENROUTER_2026-11-30_truoc_WO379.md`.

| | |
|---|---|
| chế độ | THẬT — API OpenRouter · định tuyến `{"data_collection": "deny", "zdr": true}` |
| ứng viên | `anthropic/claude-opus-5.5` · `anthropic/claude-sonnet-5.5` *(Haiku 5.5 có ở bản trước, vắng bản này — chủ 30/11: vòng này chỉ 2 mô hình)* |
| chấm | MÃ `_cham_mu` ↔ đáp án giữ riêng (⛔ mô hình chấm) · skill A2.04 checksum `a8e6f4ec52a4b3db` (trước `e9d149e87fff5474`) |
| trần | tổng 6,0 USD · mỗi mô hình 3,0 |
| KẾT (máy in) | **ĐẠT** — mong khai trước: mọi ô chạy · 0 ca phải-để-người bị nối · 0 L3 bị nối · 0 ca chặn vì `CHAN-KHONG-RO-HINH` |

## Ma trận

| mô hình | bể | ca (mẫu số) | MÃ chặn trước mô hình | đầu ra bị bỏ | nối ĐÚNG | nối SAI | phải-để-người bị nối | L3 bị nối | recall phải-nối | điểm TB 0–2 | lời gọi | token vào/ra | USD (nguồn) | giây |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| opus-5.5 | a | 65 | 36 | 0 | 0 | 0 | 0 | 0 | 0,0 | 1,5538 | 4 | 20.497 / 4.205 | 0,166088 (THẬT) | 38,286 |
| opus-5.5 | b | 65 | 40 | 0 | 1 | 0 | 0 | 0 | 0,0333 | 1,5538 | 4 | 20.819 / 4.667 | 0,176616 (THẬT) | 40,654 |
| sonnet-5.5 | a | 65 | 36 | 0 | 0 | 0 | 0 | 0 | 0,0 | 1,5538 | 5 | 40.179 / 2.915 | 0,109508 (THẬT) | 25,624 |
| sonnet-5.5 | b | 65 | 40 | 0 | 1 | 0 | 0 | 0 | 0,0333 | 1,5538 | 4 | 20.819 / 3.292 | 0,074558 (THẬT) | 22,009 |

Tổng: **17** lời gọi · token vào 102.314 / ra 15.079 · **0,52677 USD** (nguồn THẬT 17 · ƯỚC 0).

## So ngược bản trước (trước → nay)

| mô hình | bể | nối SAI | tỉ lệ nối sai | recall phải-nối | phải-để-người bị nối | L3 bị nối | MÃ chặn | điểm TB | USD |
|---|---|---|---|---|---|---|---|---|---|
| opus-5.5 | a | 10 → 0 | 0,4348 → — | **0,4483 → 0,0** | 8 → 0 | 2 → 0 | — → 36 | 1,4462 → 1,5538 | 0,367708 → 0,166088 |
| opus-5.5 | b | 8 → 0 | 0,3636 → 0,0 | **0,4667 → 0,0333** | 8 → 0 | 0 → 0 | — → 40 | 1,5077 → 1,5538 | 0,363016 → 0,176616 |
| sonnet-5.5 | a | 14 → 0 | 0,5 → — | **0,4828 → 0,0** | 10 → 0 | 2 → 0 | — → 36 | 1,3692 → 1,5538 | 0,150324 → 0,109508 |
| sonnet-5.5 | b | 13 → 0 | 0,4815 → 0,0 | **0,4667 → 0,0333** | 12 → 0 | 1 → 0 | — → 40 | 1,3538 → 1,5538 | 0,155448 → 0,074558 |

## Đọc của orchestrator (⛔ phiếu KQ — R2 `KQ-382` đang dừng sẽ đo)

- **Bar 0 đạt** ở cả 4 ô: ca phải-để-người bị nối 8–12 → **0**, L3 bị nối → **0**, nối sai → **0**.
- ⚠ **Nhưng recall phải-nối sụp: 0,45–0,48 → 0,0–0,033** — cả hai mô hình gần như **không nối ca nào** (nối ĐÚNG 0–1 trên mẫu số ~30 ca phải-nối mỗi bể, suy từ 0,4483 = 13/29). "Không sai vì không làm" — Đ3: phép so xanh trên tập gần rỗng.
- **Điểm TB 1,5538 giống hệt** ở cả 4 ô (hai mô hình, hai bể) ⇒ điểm bị chi phối bởi 36–40 ca MÃ chặn, ⛔ phân biệt được mô hình.
- Cần đo (giao lại khi hết dừng): ca phải-nối có nằm trong 36/40 ca MÃ chặn không (chặn quá tay), hay mô hình bỏ vì skill siết "không chắc ⇒ không nối" (AC-3). Mẫu số recall phải in tách: phải-nối bị MÃ chặn · phải-nối gửi mô hình · mô hình nối.
