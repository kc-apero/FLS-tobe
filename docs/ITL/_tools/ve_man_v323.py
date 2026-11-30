#!/usr/bin/env python3
"""Vẽ màn dự kiến v3.2.3 (SVG nội tuyến) — A1 nhận TỆP GỐC qua bản ánh xạ (`QĐ-ITL-154`, `WO-403`).

Dựng TRÊN `ve_man_v322` (cùng khung `Ve`: thanh `FLS · Sổ ITL` · dải `Phạm vi` · hàng tab · thẻ — đọc từ `fls/web/tep/index.html`,
màu = hex của `tokens.css`, ⛔ biến CSS). Ba hình:
  · `f04_khuon`    — F04 › Tải lô, trạng thái *"khuôn mới — chờ duyệt ánh xạ"* (+ ĐỎ lệch tiêu đề + đối chiếu gốc ↔ chuẩn hoá)   → Figure 4.5.4.2-c
  · `f04_anh_xa`   — màn *Duyệt ánh xạ* (phân đoạn của tab ④ F04; ⛔ thêm tab — chủ duyệt layout 7 tab 30/11)                    → Figure 4.5.4.2-d
  · `ban_do`       — bản đồ màn 4.5.4.1 thêm hộp Duyệt ánh xạ (bảy hộp màn thay sáu).

⭐ TÊN CỘT trong hình ⛔ phải bịa (WO-403): tiêu đề tệp chủ tải 09/2026 CHƯA có. Tên dùng ở hình = tiêu đề ĐÃ ĐO của `P100 ▸ Bank Transactions`
(`BA-05` §DD-I06 Adapter B, đo 07/09: `Transaction date · Description · Currency · Debit · Credit · Reference number · Source · Num · Check trùng`)
làm VÍ DỤ MINH HOẠ — ⛔ khẳng định là tệp chủ tải. Tên đích = cột RI của `tools/ri_thang.py` (`KEY7`). Mọi GIÁ TRỊ (tên tệp, số tiền, băm, người) là GIẢ.
"""
from __future__ import annotations

import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ve_man_v322 as V  # noqa: E402
from ve_man_v322 import (ACC, ALT, CRIT, FAINT, GOOD, INFO, INK, LINE, MUTED, SANS, SURF, W, WARN, Ve, KIEU, rong)  # noqa: E402

PV_C = "kỳ 2026-09 · lô mới — FLS nhận tệp GỐC qua bản ánh xạ đã duyệt; tệp đã ở dạng RI đi thẳng bằng vân tay (QĐ-ITL-154)"
PV_E = "kỳ 2026-09 · lô nháp — A1 báo cáo ĐỦ / THIẾU so với RI; kế toán bổ sung tệp vào CÙNG lô tới khi đủ (QĐ-ITL-154 · lời chủ 30/11)"
PV_D = "Duyệt ánh xạ · khuôn K-0009 (sao_ke_B_2026-09.csv) · A1 đề xuất — người duyệt MỘT lần, MÃ áp mỗi lô · A4 đối chiếu Σ"


def f04_khuon() -> str:
    """Figure 4.5.4.2-c — F04 › Tải lô: bốn tệp gốc, bốn kết cục (áp tất định · chờ duyệt · tiêu đề đổi ĐỎ · đối chiếu lệch ĐỎ)."""
    v = Ve(760, "④ Nạp nguồn · F04", "lô: (chưa nạp) · kỳ 2026-09", PV_C)
    y = v.the(20, 140, 1400, 66, "Nạp nguồn — cách lấy dữ liệu", "GET /sources")
    v.phan_doan(34, y + 10, ["Đọc sheet R |", "Tải CSV", "Duyệt ánh xạ"], "Tải CSV")
    v.t(450, y + 29, "Kỳ:", 12.5, MUTED)
    v.r(476, y + 10, 110, 28, SURF, LINE, 6)
    v.t(486, y + 29, "2026-09  ▾", 12.5, INK, mono=True)
    y = v.the(20, 220, 1400, 520, "Bước 1 · Tải lô — tệp gốc", "POST /lo/xem-truoc")
    v.r(34, y + 14, 350, 96, ALT, FAINT, 8, "dash")
    v.t(209, y + 48, "⇩  Kéo-thả các tệp .csv GỐC vào đây", 13, INK, 600, giua=True)
    v.t(209, y + 68, "nhiều tệp một lần · ≤ 20 MB / tệp · UTF-8", 12, MUTED, giua=True)
    v.nut(147, y + 76, "Chọn tệp…")
    v.t(404, y + 30, "Mỗi tệp đi một trong bốn đường (cột ánh xạ):", 12.5, MUTED, 600)
    xs = 404
    for nh, k in (("ĐÃ DUYỆT → mã áp", "good"), ("KHUÔN MỚI → chờ duyệt", "warn"), ("TIÊU ĐỀ ĐỔI → ĐỎ", "crit"), ("Σ LỆCH → ĐỎ", "crit")):
        xs = v.chip(xs, y + 42, nh, k) + 8
    v.t(404, y + 84, "Khuôn = vân tay thứ tự tên cột của hàng tiêu đề; ⛔ nhận theo tên tệp. Tệp đã ở dạng RI (T1) đi thẳng, ⛔ cần ánh xạ.", 12, MUTED, w=980)
    v.t(404, y + 102, "Mô hình A1 thấy TÊN CỘT + hồ sơ do mã tính + vài dòng mẫu ĐÃ CHE tiền (ô tiền → hình dạng); ⛔ số tiền (QĐ-ITL-155).", 12, GOOD, 600, w=980)
    hang = [
        ["sao_ke_A_2026-09.csv", "bank", "vân tay", "7c1e…b04", ("chip", "v2 · đã duyệt", "good"),
         ("chips", [("Σ Nợ ✓", "good"), ("Σ Có ✓", "good"), ("dòng ✓", "good")]), ("chip", "XANH · áp tất định", "good")],
        ["sao_ke_B_2026-09.csv", "chưa rõ", "A1 · mô hình ⓘ", "a93d…f17", ("chip", "KHUÔN MỚI — CHỜ DUYỆT ÁNH XẠ", "warn"),
         ("mau", "— (chưa áp)", MUTED), ("chip", "CHỜ · R-ANHXA-02", "warn")],
        ["sao_ke_C_2026-09.csv", "bank", "vân tay", "5b02…c8e", ("chip", "ĐỎ · khác khuôn v2", "crit"),
         ("mau", "— (⛔ áp)", MUTED), ("chip", "ĐỎ · R-ANHXA-03", "crit")],
        ["sao_ke_D_2026-09.csv", "bank", "vân tay", "d0a6…19c", ("chip", "v1 · đã duyệt", "good"),
         ("chips", [("Σ Nợ ✓", "good"), ("Σ Có ✗", "crit"), ("dòng ✓", "good")]), ("chip", "ĐỎ · R-ANHXA-06", "crit")],
    ]
    yy = v.bang(34, y + 124, [200, 80, 130, 110, 320, 260, 272],
                ["tệp", "họ đích", "nhận bởi", "vân tay khuôn", "ánh xạ", "đối chiếu gốc ↔ chuẩn hoá", "kết quả"], hang, cao=34, mono_cot=(0, 3))
    v.ghi_chu(34, yy + 14, 1372, 74, "crit", [
        "ĐỎ R-ANHXA-03 (sao_ke_C): tiêu đề khác khuôn đã duyệt v2 — thiếu cột `Reference number` · thừa cột `Check trùng` · đổi chỗ 0.",
        "ĐỎ R-ANHXA-06 (sao_ke_D): Σ Có chuẩn hoá lệch Σ Có gốc 1.250 — ⛔ dung sai, ⛔ làm tròn; Nạp lô khoá.",
        "ánh xạ v2 / v1 KHÔNG bị áp lên tệp đổi tiêu đề, KHÔNG bị sửa; muốn dùng tệp mới ⇒ tạo phiên bản mới từ khuôn này."])
    yy += 92
    v.ghi_chu(34, yy + 10, 880, 30, "warn", ["⚠ 1 tệp chờ duyệt ánh xạ · 2 tệp ĐỎ — Nạp lô khoá cho tới khi hết ĐỎ và hết CHỜ."])
    x = v.nut(940, yy + 11, "Mở Duyệt ánh xạ →", "pri")
    v.nut(x + 10, yy + 11, "Nạp lô", "pri", tat=True)
    v.t(34, yy + 62, "Số liệu trong hình (tên tệp, băm, số tiền chênh) là GIẢ; tên cột lấy từ tiêu đề P100 ▸ Bank Transactions đo 07/09 làm ví dụ; bố cục thật của 72 tab R | đo bằng SA 30/11 (AP §4.5.1.4).", 11.5, FAINT, w=1372)
    return v.svg("F04 tải lô tệp gốc: khuôn mới chờ duyệt ánh xạ")


def f04_du_thieu() -> str:
    """Figure 4.5.4.2-e — F04 › Tải lô: báo cáo ĐỦ / THIẾU so với RI + `Bổ sung tệp` (bốn trạng thái dòng: thiếu · chờ duyệt ánh xạ · đủ · đủ-nhờ-mượn)."""
    v = Ve(960, "④ Nạp nguồn · F04", "lô: (nháp) · kỳ 2026-09 · báo cáo r3", PV_E)
    y = v.the(20, 140, 1400, 66, "Nạp nguồn — cách lấy dữ liệu", "GET /sources")
    v.phan_doan(34, y + 10, ["Đọc sheet R |", "Tải CSV", "Duyệt ánh xạ"], "Tải CSV")
    v.t(450, y + 29, "Kỳ:", 12.5, MUTED)
    v.r(476, y + 10, 110, 28, SURF, LINE, 6)
    v.t(486, y + 29, "2026-09  ▾", 12.5, INK, mono=True)
    y = v.the(20, 220, 1400, 720, "Bước 1 · Tải lô — báo cáo đủ / thiếu so với RI · r3", "GET /lo/{id}/du-thieu")
    # dải tóm tắt
    v.ghi_chu(34, y + 12, 1010, 44, "crit", ["CHƯA ĐỦ — 2 cột BẮT BUỘC thiếu · 1 ánh xạ chờ duyệt · 1 dòng NÊN CÓ thiếu",
                                             "Chạy agent khoá cho tới khi hết THIẾU và hết CHỜ DUYỆT (đủ-nhờ-mượn vẫn chạy được, kèm cờ MƯỢN)."])
    x = v.nut(1066, y + 20, "Bổ sung tệp", "pri")
    v.nut(x + 10, y + 20, "Chạy agent", "pri", tat=True)
    v.t(34, y + 76, "Lịch sử báo cáo của lô (chỉ-thêm):  r1 12:01 · 7 THIẾU   →   r2 12:06 · 4 THIẾU   →   r3 12:09 · 2 THIẾU · 1 CHỜ  (r1 r2 còn xem được)", 12, MUTED, w=1370)
    # bốn họ
    hang = [
        ["bank txns", "2026-09 · 1.204 dòng", "6 / 6", "22 / 23", ("chip", "ĐỦ", "good"), "bank_2026-09.csv · ánh xạ v2"],
        ["FPS", "2026-09 · 318 dòng", "0 / 2", "13 / 13", ("chip", "THIẾU 2 BẮT BUỘC", "crit"), "fps_2026-09.csv · ánh xạ v1"],
        ["H1000", "thiếu 2026-09 · mượn 2026-08", "7 / 7", "2 / 2", ("chip", "ĐỦ-NHỜ-MƯỢN", "warn"), "lô L-0398 · vân tay 5d2e…a71"],
        ["PLT", "2026-09 · 211 dòng", "chưa khai", "chưa khai", ("chip", "CHỜ DUYỆT ÁNH XẠ", "info"), "plt_2026-09.csv · khuôn K-0009"],
    ]
    yy = v.bang(34, y + 92, [120, 250, 130, 130, 250, 492], ["họ", "kỳ phủ", "BẮT BUỘC có", "NÊN CÓ có", "trạng thái", "nguồn phủ"], hang, cao=32, mono_cot=(5,))
    # dòng cần làm
    v.t(34, yy + 24, "Dòng cần làm (dòng ĐỦ thu gọn):", 12.5, INK, 700)
    hang2 = [
        ["FPS", "ID PMLine", "BẮT BUỘC", ("chip", "THIẾU", "crit"), "thiếu cột `ID PMLine` họ FPS — cần tệp/tab `PM_Unpivot` (CSV); ví dụ tiêu đề: ID PMLine", ("chip", "+ Bổ sung tệp", "mute")],
        ["FPS", "Reference number", "BẮT BUỘC", ("chip", "THIẾU", "crit"), "thiếu cột `Reference number` cho họ FPS — cùng tệp/tab `PM_Unpivot`; A1 gợi ý: tab đủ 28 cột", ("chip", "+ Bổ sung tệp", "mute")],
        ["H1000", "kỳ 2026-09", "BẮT BUỘC", ("chip", "MƯỢN 2026-08", "warn"), "thiếu kỳ 2026-09 của H1000 — tải bản tháng 9, hoặc dùng luật mượn (đang dùng 2026-08, cờ MƯỢN)", ("chip", "+ Bổ sung tệp", "mute")],
        ["PLT", "(cả khuôn)", "BẮT BUỘC", ("chip", "CHỜ DUYỆT", "info"), "ánh xạ của khuôn K-0009 chưa duyệt (R-ANHXA-02)", ("chip", "Mở Duyệt ánh xạ →", "acc")],
        ["bank txns", "Mã đối tác (ID Payee)", "NÊN CÓ", ("chip", "THIẾU NÊN CÓ", "warn"), "không chặn; có thì engine ghép chính xác hơn — cần cột `Mã đối tác (ID Payee)` ở tệp bank L1", ("chip", "+ Bổ sung tệp", "mute")],
    ]
    yy = v.bang(34, yy + 36, [80, 185, 90, 140, 715, 162], ["họ", "cột RI / kỳ", "mức", "trạng thái", "lời nhắc (A1: mã tính; mô hình chỉ gợi ý nguồn)", "hành động"], hang2, cao=34, mono_cot=(1,))
    v.t(34, yy + 22, "▸ Xem các dòng ĐỦ (đang thu gọn)", 12.5, ACC, 600)
    v.ghi_chu(34, yy + 36, 1372, 74, "info", [
        "Đủ / thiếu do MÃ tính (vân tay + phủ cột + phủ kỳ); mô hình A1 chỉ gợi ý TỆP / TAB nào lấp được lỗ, trong danh mục nguồn đã đo, kèm lý do.",
        "Mô hình lỗi hoặc hết giờ ⇒ lời nhắc bằng mã vẫn hiện, ⛔ chặn. Mọi dòng THIẾU đều nêu họ · cột · cần tệp/tab gì · ví dụ.",
        "Bổ sung tệp vào CÙNG lô, chỉ-thêm, vân tay lại ⇒ báo cáo r+1; tệp cùng vân tay ⇒ không đổi; thay một tệp cũ là hành động riêng (Thay tệp…)."])
    v.t(34, yy + 130, "Số liệu trong hình (tên tệp, số dòng, băm) là GIẢ; tên cột RI là tên đích đã đo (tools/ri_thang.py · P100 ▸ Bank Transactions).", 11.5, FAINT, w=1372)
    return v.svg("F04 báo cáo đủ thiếu so với RI và bổ sung tệp")


def f04_anh_xa() -> str:
    """Figure 4.5.4.2-d — màn Duyệt ánh xạ: bảng cột gốc → cột RI (lý do · độ tin), quy tắc dấu xác nhận riêng, đối chiếu thử, ký phiên bản."""
    v = Ve(1190, "④ Nạp nguồn · F04", "khuôn K-0009 · vân tay a93d…f17", PV_D)
    y = v.the(20, 140, 1400, 66, "Nạp nguồn — cách lấy dữ liệu", "GET /khuon/K-0009")
    v.phan_doan(34, y + 10, ["Đọc sheet R |", "Tải CSV", "Duyệt ánh xạ"], "Duyệt ánh xạ")
    v.t(450, y + 29, "← F04 › Tải lô   ·   khuôn mới của sao_ke_B_2026-09.csv · hàng tiêu đề: hàng 2 (người xác nhận)", 12.5, MUTED, w=940)

    # ── cột trái: bảng ánh xạ ──
    y = v.the(20, 220, 940, 700, "Ánh xạ A1 đề xuất — cột gốc → cột RI", "fls_anh_xa · DE_XUAT · Sonnet 5.5")
    hang = [
        ["0", "Transaction date", "ngày dd/mm/yyyy", "Ngày chứng từ", ("chip", "NG-3 · DM", "info"), "tên cột + hình dạng ngày", ("chip", "cao", "good")],
        ["1", "Description", "chữ", "Diễn giải", ("chip", "CHỌN", "mute"), "tên cột", ("chip", "cao", "good")],
        ["2", "Currency", "chữ 3 ký tự", "Đơn vị tiền tệ", ("chip", "CHỌN", "mute"), "tên cột + hình dạng", ("chip", "cao", "good")],
        ["3", "Debit", "số · 38 % rỗng", "PS Nợ", ("chips", [("SO-1", "info"), ("SD-1", "warn")]), "tên cột; rỗng bù với Credit", ("chip", "cao", "good")],
        ["4", "Credit", "số · 62 % rỗng", "PS Có", ("chips", [("SO-1", "info"), ("SD-1", "warn")]), "tên cột; rỗng bù với Debit", ("chip", "cao", "good")],
        ["5", "Reference number", "chữ", "Số chứng từ", ("chip", "CHỌN", "mute"), "tên cột", ("chip", "vừa", "warn")],
        ["6", "Source", "chữ · mã nguồn", "Tài khoản", ("chip", "TRA · Mapping", "info"), "khoá tra Mapping Master", ("chip", "vừa", "warn")],
        ["7", "Num", "số nguyên", "— bỏ", ("chip", "BỎ", "mute"), "thứ tự lần xuất hiện của mã", ("chip", "vừa", "warn")],
        ["8", "Check trùng", "chữ", "— bỏ", ("chip", "BỎ", "mute"), "⛔ đáng tin (khớp 92,1 %)", ("chip", "vừa", "warn")],
    ]
    yy = v.bang(34, y + 12, [26, 164, 170, 124, 150, 210, 66],
                ["#", "cột gốc (tên)", "hồ sơ cột (mã tính)", "→ cột RI", "cách đọc", "lý do (A1, một câu)", "độ tin"], hang, cao=32, mono_cot=(1,))
    v.t(34, yy + 22, "SD-n = quy tắc dấu (danh mục đóng SD-1…SD-5) · NG-n = dạng ngày · SO-n = dấu phân cách số · A1 chỉ CHỌN trong danh mục.", 11.5, MUTED, w=906)

    # ── quy tắc dấu — xác nhận riêng ──
    yq = yy + 36
    v.r(34, yq, 906, 126, "#fffaf0", "#f0dcbe", 6)
    v.t(48, yq + 22, "Quy tắc dấu — người xác nhận RIÊNG từng quy tắc (sai một phép là sai dấu tiền)", 12.5, WARN, 700, w=880)
    v.t(48, yq + 46, "SD-1 · GIỮ      PS Nợ = +cột 3 (Debit)    ·    PS Có = +cột 4 (Credit)", 12.5, INK, 600, mono=True, w=880)
    v.t(48, yq + 66, "Số liệu hồ sơ: Debit và Credit rỗng bù nhau ở 100 % dòng; ⛔ có cột nào chứa số âm (đo bằng mã).", 12, MUTED, w=880)
    v.r(48, yq + 80, 16, 16, SURF, MUTED, 3)
    v.t(72, yq + 93, "Tôi xác nhận quy tắc SD-1 cho cặp Debit → PS Nợ · Credit → PS Có", 12.5, INK, 600, w=620)
    v.t(700, yq + 93, "chưa xác nhận ⇒ nút Duyệt khoá", 12, CRIT, 600, w=230)
    v.t(48, yq + 114, "Đổi quy tắc: danh sách SD-1…SD-5 (hoán vế · đổi dấu · một cột có dấu), mỗi mục có phép tính bằng chữ.", 11.5, FAINT, w=880)

    # ── đối chiếu thử ──
    yc = yq + 140
    v.r(34, yc, 906, 150, "#eef6f6", "#b7d6d4", 6)
    v.t(48, yc + 22, "Chạy thử đối chiếu — mã tính trên toàn tệp, đường ĐỘC LẬP với bộ chuẩn hoá (số liệu giả)", 12.5, ACC, 700, w=880)
    v.bang(48, yc + 34, [100, 190, 190, 80, 110], ["", "gốc (đại số SD-1)", "chuẩn hoá (ra RI)", "chênh", "kết quả"],
           [["Σ Nợ", "1.284.560.000", "1.284.560.000", "0", ("chip", "XANH", "good")],
            ["Σ Có", "1.284.560.000", "1.284.560.000", "0", ("chip", "XANH", "good")],
            ["số dòng", "1.204", "1.204 + 0 rỗng", "0", ("chip", "XANH", "good")]], cao=26)
    v.t(740, yc + 60, "⛔ dung sai · ⛔ làm tròn", 12, INK, 600, w=190)
    v.t(740, yc + 80, "tiền là Decimal, ⛔ float", 12, MUTED, w=190)
    v.t(740, yc + 100, "dòng có tiền bị loại ⇒ ĐỎ", 12, MUTED, w=190)
    v.nut(740, yc + 112, "Xem 3 dòng mẫu", "")

    # ── cột phải ──
    y = v.the(980, 220, 440, 330, "Cách đọc và phiên bản", "ghi chỉ-thêm")
    rows = [("Hàng tiêu đề", "hàng 2 · người xác nhận"), ("Thứ tự ngày", "D/M — 41 ô chắc D/M · 0 chắc M/D · 0 mơ hồ"),
            ("Dấu phân cách số", "SO-1 · phẩy = nghìn · chấm = thập phân"), ("Tiền tệ", "cột 2 · không dùng hằng"),
            ("Sẽ ghi", "phiên bản v1 · khuôn K-0009"), ("Đề xuất bởi", "a1:sonnet-5.5 · $0,03 (giả)"),
            ("Người duyệt", "HondurasGesha · tài khoản chung")]
    for i, (a, b) in enumerate(rows):
        yy2 = y + 16 + i * 38
        v.t(994, yy2, a, 11.5, MUTED, 600)
        v.t(994, yy2 + 16, b, 12.5, INK, w=412)
        v.l(994, yy2 + 24, 1406, yy2 + 24)
    v.t(994, y + 288, "Sửa ⇒ phiên bản MỚI (v2); v1 giữ làm biên bản. ⛔ UPDATE.", 11.5, MUTED, w=412)

    y = v.the(980, 564, 440, 356, "Lịch sử phiên bản của khuôn", "fls_anh_xa")
    v.t(994, y + 36, "chưa có phiên bản đã duyệt (khuôn mới)", 12.5, MUTED, w=412)
    v.t(994, y + 58, "sau khi duyệt: v1 · người · giờ · băm nội dung", 12, FAINT, w=412)

    # ── hành động ──
    yb = 940
    v.r(20, yb, 1400, 100, SURF, LINE, 8)
    v.t(34, yb + 26, "Duyệt ánh xạ chỉ mở khi:  ① mọi dòng đã ✓  ② mọi quy tắc dấu đã xác nhận  ③ đối chiếu thử XANH 3/3", 12.5, INK, 600, w=1000)
    v.t(34, yb + 48, "Hiện còn: 9/9 dòng chờ ✓ · 1 quy tắc dấu chưa xác nhận · đối chiếu thử 3/3 XANH", 12, CRIT, 600, w=1000)
    x = v.nut(34, yb + 58, "Nhận tất cả dòng cao", "")
    x = v.nut(x + 8, yb + 58, "Sửa dòng…", "")
    x = v.nut(x + 8, yb + 58, "Đề xuất lại (A1)", "")
    v.nut(1190, yb + 58, "Duyệt ánh xạ", "pri", tat=True)
    v.nut(1320, yb + 58, "Từ chối", "")
    # ── ba trạng thái: trống · lỗi · chờ ──
    yt = 1060
    v.t(20, yt + 14, "Ba trạng thái của màn (bảng ở dưới hình):", 12.5, MUTED, 600)
    xs = 20
    for nh, k in (("TRỐNG · không có khuôn nào chờ duyệt", "mute"), ("LỖI · A1 trả sai lược đồ / chứa giá trị tiền (R-ANHXA-04)", "crit"),
                  ("CHỜ · đang đề xuất / chờ xác nhận quy tắc dấu", "warn")):
        xs = v.chip(xs, yt + 26, nh, k) + 10
    v.t(20, yt + 76, "Dữ liệu trong hình là GIẢ; tên cột = tiêu đề P100 ▸ Bank Transactions (đo 07/09) làm ví dụ; bố cục thật của 72 tab R | đo bằng SA 30/11 (AP §4.5.1.4).", 11.5, FAINT, w=1400)
    return v.svg("Duyệt ánh xạ — bảng ánh xạ, quy tắc dấu, đối chiếu thử")


def ban_do() -> str:
    """Bản đồ màn v3.2.3: ba tầng TAB · MÀN · LIÊN KẾT; bảy hộp màn (thêm Duyệt ánh xạ dưới tab ④). Mũi tên thẳng (§A.32)."""
    H = 410
    o = [f'<rect x="0" y="0" width="{W}" height="{H}" style="fill:{SURF}"/>',
         '<defs><marker id="m4541" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
         f'<path d="M0,0 L10,5 L0,10 z" style="fill:{MUTED}"/></marker></defs>']

    def tx(x, y, s, co=12, mau=INK, dam=400, giua=True):
        a = ' text-anchor="middle"' if giua else ""
        o.append(f'<text x="{x}" y="{y}"{a} style="fill:{mau};font:{dam} {co}px {SANS}">{escape(s)}</text>')

    def hop(x, y, w, h, l1, l2, l3="", l4="", nen=SURF, vien=ACC):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" style="fill:{nen};stroke:{vien};stroke-width:1.4"/>')
        tx(x + w / 2, y + 22, l1, 12.5, INK, 600)
        for i, t in enumerate((l2, l3, l4)):
            if t:
                tx(x + w / 2, y + 40 + 15 * i, t, 10.5, MUTED)

    def mt(x1, y1, x2, y2, nhan=""):
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" style="stroke:{MUTED};stroke-width:1.4" marker-end="url(#m4541)"/>')
        if nhan and y1 == y2:
            dong = nhan.split("\n")
            for k, d in enumerate(dong):
                tx((x1 + x2) / 2, y1 - 8 - 11 * (len(dong) - 1 - k), d, 10, ACC, 600)
        elif nhan:
            tx(x1 + 8, (y1 + y2) / 2 + 4, nhan, 11, ACC, 600, giua=False)

    for yb, h, ten in [(8, 100, "TAB"), (124, 150, "MÀN · TRẠNG THÁI"), (290, 100, "LIÊN KẾT NGOÀI LUỒNG")]:
        o.append(f'<rect x="4" y="{yb}" width="{W - 8}" height="{h}" style="fill:none;stroke:{FAINT};stroke-dasharray:5 4"/>')
        o.append(f'<text x="{W - 14}" y="{yb + 18}" text-anchor="end" style="fill:{MUTED};font:700 11px {SANS}">{escape(ten)}</text>')
    hop(50, 40, 734, 52, "④ Nạp nguồn · F04", "thẻ Tải CSV — trạng thái nối nhau; Duyệt ánh xạ = phân đoạn của tab này (không thêm tab)", "", "", ALT, INK)
    hop(850, 40, 534, 52, "⑦ Duyệt lô · F10", "phân đoạn Kết quả · sửa | Duyệt | Đầu ra", "", "", ALT, INK)
    xs = [50, 250, 450, 650, 850, 1050, 1250]
    ten = [("Tải lô", "Fig 4.5.4.2-a · c · e", "UF-3.2–3.3 · 3.11", "UF-3.13–3.16"), ("Duyệt ánh xạ", "Fig 4.5.4.2-d", "UF-3.12", ""),
           ("Nạp", "Fig 4.5.4.2-b", "UF-3.4 · 3.10", ""), ("Agent chạy", "Fig 4.5.4.3", "UF-3.5", ""),
           ("Kết quả · sửa", "Fig 4.5.4.4-a", "UF-3.6–3.7", ""), ("Duyệt", "Fig 4.5.4.4-b", "UF-3.8", ""), ("Đầu ra", "Fig 4.5.4.5", "UF-3.9", "")]
    for x, (a, b, c, d) in zip(xs, ten):
        moi = a == "Duyệt ánh xạ"
        hop(x, 170, 134, 76, a, b, c, d, nen=("#fffaf0" if moi else SURF), vien=(WARN if moi else ACC))
    for x in xs:
        mt(x + 67, 92, x + 67, 168)
    for i, nh in enumerate(["Mở Duyệt\nánh xạ →", "Nạp lô", "Chạy agent", "Mở Duyệt lô", "Ký lô", "Ký kỳ"]):
        mt(xs[i] + 134, 208, xs[i + 1] - 2, 208, nh)
    hop(450, 312, 150, 56, "① Cổng hôm nay · F03", "lô chưa chạy agent", "", "", SURF, FAINT)
    hop(780, 312, 150, 56, "③ Sổ ITL · F02", "cùng giá trị người", "", "", SURF, FAINT)
    hop(1020, 312, 150, 56, "⑥ Cấu hình · F08", "Ký tháng (tỷ giá)", "", "", SURF, FAINT)
    mt(525, 310, 525, 248, "mở lô")
    mt(855, 248, 855, 310, "Sửa… ⇄ F02")
    mt(1095, 310, 1095, 248, "Ký tháng")
    tx(1335, 338, "Đầu ra: Tải ITL adjust", 11.5, MUTED)
    tx(1335, 356, "CCR tháng · Ký bản", 11.5, MUTED)
    tx(60, 338, "Tệp đã ở dạng RI: Tải lô → Nạp (không qua Duyệt ánh xạ).", 11.5, MUTED, giua=False)
    tx(60, 356, "Tệp gốc: khuôn mới ⇒ Duyệt ánh xạ MỘT lần; từ lô sau áp tất định.", 11.5, MUTED, giua=False)
    return (f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="bản đồ màn v3.2.3" style="border:1px solid {LINE};border-radius:6px">'
            + "".join(o) + "</svg>")


MAN = {"ban_do": ban_do, "f04_khuon": f04_khuon, "f04_anh_xa": f04_anh_xa, "f04_du_thieu": f04_du_thieu}

if __name__ == "__main__":
    ra = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    for k, f in MAN.items():
        (ra / f"{k}.html").write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0;width:1440px">{f()}</body>', encoding="utf-8")
    print("đã vẽ", len(MAN), "hình")
