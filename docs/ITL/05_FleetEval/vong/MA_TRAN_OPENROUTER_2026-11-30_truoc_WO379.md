# Fleet eval đa mô hình qua OpenRouter — A2.04 · 2026-11-30 *(bản chép orchestrator — mốc TRƯỚC `WO-379`)*

> Chủ chạy `tools/fleet_eval_voi.py --ma-tran --that --ghi` (Cloud Shell `~/fls-or`, ngọn `isp/OR`), dán ảnh màn hình; orchestrator chép lại số. CHỈ số đếm. Skill A2.04 checksum `e9d149e87fff5474` · che `mo` · định tuyến `provider = {"data_collection": "deny", "zdr": true}` · trần tổng 4,0 · mỗi mô hình 2,0 USD.

**KẾT: ĐỎ** — mọi ô có ca phải-để-người bị nối (bar 0); `claude-haiku-5.5` × `a`: `LoiChuoi: mô hình dừng max_tokens`.

| mô hình | bể | ca | nối ĐÚNG | nối SAI | phải-để-người bị nối | recall phải-nối | điểm TB 0–2 | lời | token vào/ra | USD (THẬT) | giây |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `anthropic/claude-opus-5.5` | a | 65 | 13 | 10 | 8 | 0,4483 | 1,4462 | 2 | 30842/12217 | 0,367708 | 96,1 |
| `anthropic/claude-opus-5.5` | b | 65 | 14 | 8 | 8 | 0,4667 | 1,5077 | 2 | 32859/11579 | 0,363016 | 88,7 |
| `anthropic/claude-sonnet-5.5` | a | 65 | 14 | 14 | 10 | 0,4828 | 1,3692 | 2 | 30842/8864 | 0,150324 | 53,6 |
| `anthropic/claude-sonnet-5.5` | b | 65 | 14 | 13 | 12 | 0,4667 | 1,3538 | 2 | 32859/8973 | 0,155448 | 52,3 |
| `anthropic/claude-haiku-5.5` | a | — | — | — | — | — | — | 2 | 30864/16054 | 0,011113 | 68,4 |
| `anthropic/claude-haiku-5.5` | b | 65 | 14 | 15 | 13 | 0,4667 | 1,3077 | 3 | 108684/29304 | 0,02552 | 132,6 |

Tổng: **13** lời · token vào 266.950 / ra 86.991 · **1,07313 USD** (THẬT 13 · ƯỚC 0). Nhà cung cấp gốc (nhật ký): Opus/Sonnet Amazon Bedrock 8/8 · Haiku Google 4 + Bedrock 1.
