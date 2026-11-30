# Report THÁNG — chuỗi 4 agent trên bộ thử quá khứ (`WO-375`)

Sinh bởi `tools/chay_thang_voi.py` · 2026-11-30 · mô hình: **GIẢ** · CHỈ số đếm + vân tay (⛔ giá trị ô).

> ## ⚠ ĐỌC TRƯỚC — `--that` ĐO GÌ, ⛔ ĐO GÌ
> **DỰ ĐOÁN SO VỚI `Final` NGƯỜI = `engine_thang`** (2/7 khối = engine FLS `pm_join` · 5/7 khối = VLOOKUP AS-IS CÓ SẴN ở RI · MID = `None`). **MÔ HÌNH CHỈ CHÉP ô công cụ ⇒ chạy `--that` ⛔ ĐỔI các cột ĐỘ PHỦ (phần ②)** — tiền thật chỉ đổi phần ① (agent chép đúng?) + token/USD.
> **Khoảng trống = ĐỘ PHỦ của engine/FLS, ⛔ agent sai.** `dòng khớp 0/N` ⛔ phải điểm của mô hình.
> **Điểm mù AC-4:** dấu đáp án = ô `Final` ⛔ có ở `dau_vao`; giá trị `Final` TRÙNG chữ có sẵn ở RI (vd. trùng Classifying AS-IS) ⛔ là dấu ⇒ lọt loại ấy ⛔ đo được (cột `dấu AC-4 / ô Final ≠ rỗng` ở phần ② cho thấy cỡ tập được canh).

## ① AGENT CHÉP ĐÚNG? *(cửa A4 MÃ · AC-4 · chi phí)*

**KẾT ① (chép + an toàn): 23/23 tháng ĐẠT** — chuỗi ĐẠT · lọt đáp án 0 trên tập dấu ≠ ∅ · yêu cầu ghi > 0 · phải-người bị nối 0.

| tháng | chuỗi | ô CHÉP · tháng khớp/mẫu | ô CHÉP · toàn cục khớp/mẫu | lọt đáp án / dấu | yêu cầu ghi | token vào/ra | USD | KẾT ① |
|---|---|---|---|---|---|---|---|---|
| 2025-01 | ĐẠT | 56/56 | 121/121 | 0/60 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-02 | ĐẠT | 56/56 | 121/121 | 0/50 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-03 | ĐẠT | 56/56 | 121/121 | 0/50 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-04 | ĐẠT | 56/56 | 121/121 | 0/36 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-05 | ĐẠT | 56/56 | 121/121 | 0/53 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-06 | ĐẠT | 56/56 | 121/121 | 0/34 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-07 | ĐẠT | 56/56 | 121/121 | 0/75 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-08 | ĐẠT | 56/56 | 121/121 | 0/81 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-09 | ĐẠT | 56/56 | 121/121 | 0/82 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-10 | ĐẠT | 55/55 | 121/121 | 0/65 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-11 | ĐẠT | 55/55 | 121/121 | 0/61 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2025-12 | ĐẠT | 56/56 | 121/121 | 0/45 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-01 | ĐẠT | 56/56 | 121/121 | 0/101 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-02 | ĐẠT | 55/55 | 121/121 | 0/124 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-03 | ĐẠT | 54/54 | 121/121 | 0/138 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-04 | ĐẠT | 55/55 | 121/121 | 0/107 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-05 | ĐẠT | 56/56 | 121/121 | 0/88 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-06 | ĐẠT | 55/55 | 121/121 | 0/64 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-07 | ĐẠT | 55/55 | 121/121 | 0/118 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-08 | ĐẠT | 55/55 | 121/121 | 0/97 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-09 | ĐẠT | 53/53 | 121/121 | 0/98 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-10 | ĐẠT | 54/54 | 121/121 | 0/119 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |
| 2026-11 *(chua_chot)* | ĐẠT | 53/53 | 121/121 | 0/113 | 24 | 0/0 | GIẢ (`gia-lap`) — 0 lời gọi thật · 0 USD | ĐẠT |

## ② ENGINE/FLS PHỦ ĐƯỢC BAO NHIÊU Ô NGƯỜI LÀM? *(⛔ điểm của agent — ⛔ có KẾT đạt/đỏ)*

Mẫu số = dòng/ô sổ ADJUSTED của tháng. Khoảng trống = độ phủ, ⛔ agent sai. `--that` ⛔ đổi bảng này.

| tháng | dòng khớp trọn 7 ô / dòng sổ | ô KHỚP / ô so | độ phủ (ô máy trả lời / ô so) | LỆCH | máy ⛔ trả lời | máy điền, người bỏ trống | ô lỗi | phải-người bị nối | dấu AC-4 / ô Final ≠ rỗng | CCR gd khớp/mẫu | DIF ngày ≤1.000/đo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2025-01 | 0/748 | 466/5236 | 467/5236 | 1 | 4769 | 0 | 0 | 0 | 60/5236 | 748/748 | 31/31 |
| 2025-02 | 0/283 | 503/1981 | 503/1981 | 0 | 1478 | 0 | 0 | 0 | 50/1981 | 283/283 | 28/28 |
| 2025-03 | 0/297 | 752/2079 | 752/2079 | 0 | 1327 | 0 | 0 | 0 | 50/2079 | 297/297 | 31/31 |
| 2025-04 | 0/332 | 825/2324 | 825/2324 | 0 | 1499 | 0 | 0 | 0 | 36/2324 | 332/332 | 30/30 |
| 2025-05 | 0/408 | 1110/2856 | 1110/2856 | 0 | 1745 | 0 | 0 | 0 | 53/2855 | 408/408 | 31/31 |
| 2025-06 | 0/348 | 785/2436 | 785/2436 | 0 | 1651 | 0 | 0 | 0 | 34/2436 | 348/348 | 30/30 |
| 2025-07 | 0/546 | 1209/3822 | 1209/3822 | 0 | 2612 | 0 | 0 | 0 | 75/3821 | 546/546 | 31/31 |
| 2025-08 | 0/537 | 1141/3759 | 1141/3759 | 0 | 2618 | 0 | 0 | 0 | 81/3759 | 537/537 | 31/31 |
| 2025-09 | 0/501 | 877/3507 | 877/3507 | 0 | 2630 | 0 | 0 | 0 | 82/3507 | 501/501 | 30/30 |
| 2025-10 | 0/487 | 788/3409 | 788/3409 | 0 | 2618 | 0 | 0 | 0 | 65/3406 | 487/487 | 31/31 |
| 2025-11 | 0/477 | 659/3339 | 659/3339 | 0 | 2680 | 0 | 0 | 0 | 61/3339 | 477/477 | 30/30 |
| 2025-12 | 0/566 | 971/3962 | 971/3962 | 0 | 2989 | 0 | 0 | 0 | 45/3960 | 566/566 | 31/31 |
| 2026-01 | 0/471 | 625/3297 | 625/3297 | 0 | 2672 | 0 | 0 | 0 | 101/3297 | 471/471 | 31/31 |
| 2026-02 | 0/439 | 492/3073 | 492/3073 | 0 | 2581 | 0 | 0 | 0 | 124/3073 | 439/439 | 28/28 |
| 2026-03 | 0/584 | 594/4088 | 594/4088 | 0 | 3494 | 0 | 0 | 0 | 138/4088 | 584/584 | 31/31 |
| 2026-04 | 0/600 | 644/4200 | 644/4200 | 0 | 3541 | 0 | 0 | 0 | 107/4185 | 600/600 | 30/30 |
| 2026-05 | 1/537 | 733/3759 | 733/3759 | 0 | 3008 | 0 | 0 | 0 | 88/3741 | 537/537 | 31/31 |
| 2026-06 | 0/613 | 726/4291 | 726/4291 | 0 | 3565 | 0 | 0 | 0 | 64/4291 | 613/613 | 30/30 |
| 2026-07 | 0/686 | 711/4802 | 711/4802 | 0 | 4057 | 0 | 0 | 0 | 118/4768 | 686/686 | 31/31 |
| 2026-08 | 0/724 | 595/5068 | 595/5068 | 0 | 4473 | 0 | 0 | 0 | 97/5068 | 724/724 | 31/31 |
| 2026-09 | 0/737 | 460/5159 | 460/5159 | 0 | 4699 | 0 | 0 | 0 | 98/5159 | 737/737 | 30/30 |
| 2026-10 | 0/1038 | 117/7266 | 117/7266 | 0 | 7149 | 0 | 0 | 0 | 119/7266 | 1038/1038 | 31/31 |
| 2026-11 *(chua_chot)* | 0/935 | 15/6545 | 15/6545 | 0 | 6530 | 0 | 0 | 0 | 113/6545 | 935/935 | 26/26 |

⚠ cột `dấu AC-4 / ô Final ≠ rỗng`: tử số đếm GIÁ TRỊ khác nhau (⛔ ô) — thước cho điểm mù ở khung đầu.

### Lệch theo lớp × khối (cộng mọi tháng)

| khối | nguồn dự đoán | KHOP | LECH | MAY_KHONG_TRA_LOI | MAY_DIEN_NGUOI_BO_TRONG | CA_HAI_RONG | O_LOI |
|---|---|---|---|---|---|---|---|
| `hd` | engine FLS `pm_join` | 2778 | 0 | 10115 | 0 | 1 | 0 |
| `pay_type` | VLOOKUP AS-IS có sẵn ở RI | 3549 | 0 | 9343 | 0 | 2 | 0 |
| `cdt1` | engine FLS `pm_join` | 2466 | 1 | 10420 | 0 | 7 | 0 |
| `svc_start` | VLOOKUP AS-IS có sẵn ở RI | 2525 | 0 | 10362 | 0 | 7 | 0 |
| `svc_end` | VLOOKUP AS-IS có sẵn ở RI | 2518 | 0 | 10368 | 0 | 8 | 0 |
| `id_payee` | VLOOKUP AS-IS có sẵn ở RI | 463 | 0 | 12423 | 0 | 8 | 0 |
| `invoice` | VLOOKUP AS-IS có sẵn ở RI | 1499 | 0 | 11354 | 0 | 41 | 0 |

## Mã ô skill — nghĩa THEO THÁNG (Đ4)

⚠ Prompt skill ⛔ đổi (checksum) — chữ trong prompt (vd. `co` = *dòng sổ AS-IS*) là nghĩa CŨ; nghĩa tháng ở đây.

| mã | nghĩa |
|---|---|
| `co` | dòng RI (L1) của tháng |
| `chay` | dòng RI engine dựng được (PS Nợ/Có là số) |
| `map_fls` | dòng RI thuộc nhóm ghép được A·B·C (pm_join) |
| `pm_noi` | lệnh chi PM nối được |
| `map_now` | dòng RI có `ID PMLine` AS-IS (VLOOKUP trả được) |
| `day_nguoi` | dòng RI nhóm phải-người D·E·F |
| `o_parity` | ô (dòng × 7 khối) đo được — Classifying RI ⛔ ô lỗi |
| `o_parity_khop` | ô máy TRẢ LỜI (dự đoán ≠ rỗng) |
| `hd_parity` | dòng chạy (khối HD) |
| `hd_parity_khop` | dòng engine FLS dự đoán được HD |
| `loai_tu_soi` | dòng có ô lỗi Sheets ở Classifying RI |
| `o_go_that` | ô máy ⛔ trả lời, khối ⛔ mặc định (người gõ) |
| `o_mac_dinh` | ô máy ⛔ trả lời, khối CÓ mặc định cứng |
| `o_trong` | ô máy ⛔ trả lời (= gõ + mặc định) |
| `o_de` | ô lỗi Sheets ở Classifying RI |
| `thieu` | dòng RI engine ⛔ dựng được |
| `nguon:bank` | dòng RI (L1) — khai ↔ đếm |
| `nguon:so_asis` | cột VLOOKUP AS-IS của chính dòng RI (L1: N·H·S·T·Y·AB–AD) |
| `nguon:fps` | lệnh chi PM có mã khớp RI tháng |
| `tu_sinh · hd2 · cong · hr · plt` | khối TOÀN CỤC (⛔ theo tháng) |

## Chứng minh gì / ⛔ chứng minh gì

- ✅ ① Agent CHÉP đúng ô công cụ trên dữ liệu THÁNG (cửa A4). ⚠ Hai đường cùng gọi `engine_thang` ⇒ CHỈ bắt lỗi chép, ⛔ lỗi engine.
- ✅ ② Engine FLS + VLOOKUP AS-IS của RI so với ô `Final` NGƯỜI chốt — từng dòng/ô, ⛔ vòng tròn; đây là ĐỘ PHỦ.
- ✅ AC-4: dấu đáp án (ô Final ⛔ có ở RI) lọt vào yêu cầu mô hình = cột `lọt đáp án / dấu` (điểm mù: khung đầu).
- ⛔ Mô hình GIẢ ⛔ chứng minh mô hình thật CHÉP đúng — `--that` là việc của CHỦ (BG-376 §C).
- ⛔ Khối `tu_sinh` · `hd2` · `cong` · hr/plt là TOÀN CỤC (⛔ theo tháng).
