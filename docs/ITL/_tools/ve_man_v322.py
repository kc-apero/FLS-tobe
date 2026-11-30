#!/usr/bin/env python3
"""Vẽ màn dự kiến (SVG nội tuyến) cho AP Voi FLS v3.2.2 (v3.2.1 + quyết định chủ 30/11) — theo ĐÚNG khung + token của app staging `fls/web/tep/`.

⭐ Nguồn khung *(đọc 30/11, ⛔ đoán)*: `index.html` — thanh `.top` (nền `--ink`, chữ `FLS · Sổ ITL`, hai `.pill` cửa · người) →
dải `.ctl` (`Phạm vi`) → hàng `.tabs` (nút viền, nút đang chọn nền `--ink`) → `.card` có `header h3`. Bề rộng `--trang-tran` 1440px.
Màu = hex của `tokens.css` (AP ⛔ dùng biến CSS — §A.31). Chữ trong ô bị CẮT bằng `vua()` theo bề rộng ô ⇒ ⛔ tràn hộp.
Dữ liệu mẫu GIẢ: tên tệp, số tiền, mã TK đều bịa — ⛔ dữ liệu thật. Người = tài khoản chung staging `HondurasGesha` (chủ 30/11, C4).
"""
from __future__ import annotations

from html import escape

INK, MUTED, FAINT, LINE, SURF, ALT, PAGE = "#14201e", "#5c6b68", "#9aa8a5", "#dde4e3", "#ffffff", "#f6f8f8", "#eef1f1"
ACC, ACC_SOFT, EDIT_BG = "#0e7570", "#e7f1f0", "#eef6f6"
CRIT, CRIT_BG, CRIT_L = "#c73a3a", "#fbeaea", "#f3cdcd"
WARN, WARN_BG, WARN_L = "#c07414", "#fdf4e7", "#f0dcbe"
GOOD, GOOD_BG, GOOD_L = "#2c7a4b", "#e8f4ec", "#bcdcc8"
INFO, INFO_BG, INFO_L = "#2563eb", "#e9effd", "#b9cdf7"
ON_LINE, ON_MUTED = "#3a4a47", "#cfd8d6"
SANS = "IBM Plex Sans, Segoe UI, system-ui, sans-serif"
MONO = "IBM Plex Mono, Cascadia Mono, Consolas, monospace"
W = 1440
KIEU = {"good": (GOOD, GOOD_BG, GOOD_L), "warn": (WARN, WARN_BG, WARN_L), "crit": (CRIT, CRIT_BG, CRIT_L),
        "info": (INFO, INFO_BG, INFO_L), "mute": (MUTED, ALT, LINE), "acc": (ACC, ACC_SOFT, "#b7d6d4")}
TABS = ["① Cổng hôm nay · F03", "② Hàng chờ · F01", "②b Gán lệnh chi", "③ Sổ ITL · F02", "④ Nạp nguồn · F04",
        "⑦ Duyệt lô · F10", "⑥ Cấu hình · F08", "⑤ Danh mục · F06 (B6)"]


def rong(s: str, co: float = 12.5, mono: bool = False) -> float:
    """Ước bề rộng chữ (px), dư để ⛔ tràn: sans ≈ 0.56em/ký tự (hoa +0.1em), mono 0.62em."""
    k = 0.62 if mono else 0.56
    return sum((co * (k + 0.1) if c.isupper() else co * k) for c in s)


def vua(s: str, w: float, co: float = 12.5, mono: bool = False) -> str:
    if rong(s, co, mono) <= w:
        return s
    while s and rong(s + "…", co, mono) > w:
        s = s[:-1]
    return s + "…"


class Ve:
    def __init__(self, cao: int, tab: str, nhan: str, pham_vi: str, cua: str = "cửa: GHI", nguoi: str = "HondurasGesha · tài khoản chung"):
        self.cao, self.o = cao, []
        a = self.o.append
        a(f'<rect x="0" y="0" width="{W}" height="{cao}" style="fill:{PAGE}"/>')
        a(f'<rect x="0" y="0" width="{W}" height="42" style="fill:{INK}"/>')
        self.t(20, 26, "FLS · Sổ ITL", 15, "#ffffff", 700)
        self.t(132, 25, nhan, 11.5, FAINT, mono=True)
        x = W - 20
        for p in (nguoi, cua):
            w = rong(p, 11.5, True) + 22
            x -= w
            a(f'<rect x="{x:.0f}" y="11" width="{w:.0f}" height="21" rx="10.5" style="fill:none;stroke:{ON_LINE}"/>')
            self.t(x + 11, 25.5, p, 11.5, ON_MUTED, mono=True)
            x -= 10
        a(f'<rect x="0" y="42" width="{W}" height="34" style="fill:{SURF}"/><line x1="0" y1="76" x2="{W}" y2="76" style="stroke:{LINE}"/>')
        self.t(20, 63, "Phạm vi", 12.5, INK, 700)
        self.t(86, 63, pham_vi, 12.5, MUTED, w=W - 110)
        x = 20
        for tb in TABS:
            w = rong(tb, 12.5) + 26
            on = tb == tab
            dis = "(B6)" in tb
            a(f'<rect x="{x:.0f}" y="93" width="{w:.0f}" height="30" rx="6" style="fill:{INK if on else SURF};stroke:{INK if on else LINE}"/>')
            self.t(x + 13, 112.5, tb, 12.5, "#ffffff" if on else (FAINT if dis else MUTED), 600)
            x += w + 6

    def t(self, x, y, s, co=12.5, mau=INK, dam=400, mono=False, giua=False, w=None):
        if w:
            s = vua(s, w, co, mono)
        anc = ' text-anchor="middle"' if giua else ""
        self.o.append(f'<text x="{x:.1f}" y="{y:.1f}"{anc} style="fill:{mau};font:{dam} {co}px {MONO if mono else SANS}">{escape(s)}</text>')

    def r(self, x, y, w, h, nen=SURF, vien=LINE, bo=0, net=""):
        dash = ";stroke-dasharray:6 4" if net == "dash" else ""
        self.o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{bo}" style="fill:{nen};stroke:{vien}{dash}"/>')

    def l(self, x1, y1, x2, y2, mau=LINE):
        self.o.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" style="stroke:{mau}"/>')

    def the(self, x, y, w, h, tieu, phai=""):
        self.r(x, y, w, h, SURF, LINE, 8)
        self.l(x, y + 36, x + w, y + 36)
        pw = rong(phai, 12, True) if phai else 0
        self.t(x + 14, y + 23, tieu, 13.5, INK, 600, w=w - 28 - (pw + 14 if phai else 0))
        if phai:
            self.t(x + w - 14 - pw, y + 23, phai, 12, MUTED, mono=True)
        return y + 36

    def nut(self, x, y, nhan, kieu="", tat=False):
        w = rong(nhan, 12.5) + 26
        if kieu == "pri":
            nen = vien = "#9cc7c4" if tat else ACC
            chu = "#ffffff"
        else:
            nen, vien, chu = SURF, LINE, (FAINT if tat else INK)
        self.r(x, y, w, 28, nen, vien, 6)
        self.t(x + 13, y + 18.5, nhan, 12.5, chu, 600)
        return x + w

    def chip(self, x, y, nhan, kieu="mute", co=11.5):
        m, nen, vien = KIEU[kieu]
        w = rong(nhan, co) + 16
        self.r(x, y, w, 20, nen, vien, 10)
        self.t(x + 8, y + 14, nhan, co, m, 600)
        return x + w

    def ghi_chu(self, x, y, w, h, kieu, dong):
        m, nen, vien = KIEU[kieu]
        self.r(x, y, w, h, nen, vien, 6)
        for i, d in enumerate(d for d in dong if d):
            self.t(x + 12, y + 19 + 17 * i, d, 12, m if i == 0 else INK, 600 if i == 0 else 400, w=w - 24)

    def bang(self, x, y, cot, dau, hang, cao=28, mono_cot=()):
        w = sum(cot)
        self.r(x, y, w, cao, ALT, LINE)
        cx = x
        for c, d in zip(cot, dau):
            self.t(cx + 8, y + cao / 2 + 4, d, 11.5, MUTED, 600, w=c - 14)
            cx += c
        yy = y + cao
        for h in hang:
            self.r(x, yy, w, cao, SURF, LINE)
            cx = x
            for i, (c, o) in enumerate(zip(cot, h)):
                if isinstance(o, tuple) and o[0] == "chip":
                    self.chip(cx + 6, yy + (cao - 20) / 2, vua(o[1], c - 30, 11.5), o[2])
                elif isinstance(o, tuple) and o[0] == "chips":
                    xx = cx + 6
                    for nh, kk in o[1]:
                        xx = self.chip(xx, yy + (cao - 20) / 2, nh, kk, 10.5) + 3
                elif isinstance(o, tuple) and o[0] == "mau":
                    self.t(cx + 8, yy + cao / 2 + 4, o[1], 12, o[2], 600, w=c - 14)
                else:
                    self.t(cx + 8, yy + cao / 2 + 4, str(o), 12, INK, mono=i in mono_cot, w=c - 14)
                cx += c
            yy += cao
        return yy

    def phan_doan(self, x, y, muc, chon):
        for m in muc:
            w = rong(m, 12.5) + 28
            on = m == chon
            self.r(x, y, w, 28, INK if on else SURF, INK if on else LINE, 6)
            self.t(x + 14, y + 18.5, m, 12.5, "#ffffff" if on else MUTED, 600)
            x += w + 4
        return x

    def thanh(self, x, y, w, ty_le, kieu="acc", nhan=""):
        m, _, _ = KIEU[kieu]
        self.r(x, y, w, 10, ALT, LINE, 5)
        self.r(x, y, max(10, w * ty_le), 10, m, m, 5)
        if nhan:
            self.t(x + w + 10, y + 9.5, nhan, 12, INK, 600, w=W - x - w - 40)

    def svg(self, nhan_aria: str) -> str:
        return (f'<svg viewBox="0 0 {W} {self.cao}" width="100%" role="img" aria-label="{escape(nhan_aria)}" '
                f'style="border:1px solid {LINE};border-radius:6px">' + "".join(self.o) + "</svg>")


PV_F04 = "kỳ 2026-09 · lô mới — FLS chỉ nhận tệp đã chuẩn hoá dạng RI, ⛔ sao kê thô (QĐ-ITL-109 · QĐ-ITL-151)"
PV_F10 = "lô L-0412 · kỳ 2026-09 · lượt agent #7 XONG · A4 XANH 4/4 — G1: agent gợi ý, người chốt"


def f04_tai() -> str:
    v = Ve(740, "④ Nạp nguồn · F04", "lô: (chưa nạp) · kỳ 2026-09", PV_F04)
    y = v.the(20, 140, 1400, 66, "Nạp nguồn — cách lấy dữ liệu", "GET /sources")
    v.phan_doan(34, y + 10, ["Đọc sheet R |", "Tải CSV"], "Tải CSV")
    v.t(330, y + 29, "Kỳ:", 12.5, MUTED)
    v.r(356, y + 10, 110, 28, SURF, LINE, 6)
    v.t(366, y + 29, "2026-09  ▾", 12.5, INK, mono=True)
    y = v.the(20, 220, 1400, 500, "Bước 1 · Tải lô CSV", "POST /lo/xem-truoc")
    v.r(34, y + 14, 430, 132, ALT, FAINT, 8, "dash")
    v.t(249, y + 62, "⇩  Kéo-thả các tệp .csv vào đây", 13.5, INK, 600, giua=True)
    v.t(249, y + 84, "nhiều tệp một lần · ≤ 20 MB / tệp · UTF-8", 12, MUTED, giua=True)
    v.nut(203, y + 98, "Chọn tệp…")
    v.t(490, y + 34, "Họ trong lô (nhận theo vân tay tiêu đề, ⛔ theo tên tệp)", 12.5, MUTED, 600)
    for i, (h, s, k) in enumerate([("bank txns", "✔ có", "good"), ("FPS", "✔ có", "good"), ("H1000", "thiếu 09 → mượn 08", "warn"), ("PLT", "✔ có (tệp chủ)", "good")]):
        xx = 490 + (i % 2) * 300
        yy = y + 50 + (i // 2) * 34
        v.t(xx, yy + 14, h, 12.5, INK, 600)
        v.chip(xx + 110, yy, s, k)
    v.t(490, y + 140, "T8: chuỗi agent cần bank + FPS cùng kỳ — đủ. Nhận họ: vân tay trước, A1 (mô hình) khi mơ hồ.", 12, GOOD, 600, w=900)
    hang = [
        ["bank_2026-09.csv", "bank txns · L1", "vân tay", "3", "36 / 38", "1.204", ("chips", [("T1", "good"), ("T3", "good"), ("T5", "warn"), ("T6", "good")]), ("chip", "VÀNG · 3 dòng ngoài kỳ", "warn")],
        ["fps_2026-09.csv", "FPS · PM_Unpivot", "vân tay", "2", "28 / 28", "318", ("chips", [("T1", "good"), ("T2", "warn"), ("T3", "good"), ("T4", "good")]), ("chip", "VÀNG · bỏ 2 cột cấm", "warn")],
        ["plt_2026-09.csv", "PLT · tệp chủ", "A1 · mô hình ⓘ", "1", "14 / 14", "211", ("chips", [("T1", "info"), ("T3", "good"), ("T4", "good")]), ("chip", "XANH · A1 nhận, có lý do", "good")],
        [("mau", "(không có tệp)", MUTED), "H1000", "luật mượn", "—", "—", "640", ("chips", [("T8", "warn")]), ("chip", "MƯỢN · H1000 2026-08", "warn")],
        ["bang_ke_cu.csv", "— (0 họ khớp)", "vân tay + A1", "—", "—", "—", ("chips", [("T1", "crit")]), ("chip", "ĐỎ · T1 không nhận ra họ", "crit")],
    ]
    yy = v.bang(34, y + 160, [196, 150, 136, 92, 96, 70, 340, 292], ["tệp", "họ nhận ra", "nhận bởi", "hàng tiêu đề", "cột có tên", "dòng",
                                                                     "luật T1–T8 (chỉ luật có kết quả)", "kết quả"], hang, mono_cot=(0,))
    v.ghi_chu(34, yy + 12, 1372, 30, "warn", ["⚠ Thiếu H1000 tháng 09 ⇒ dùng H1000 tháng 08 (lô L-0398 · vân tay 5d2e…a71) — mọi ô dựa trên dữ liệu này mang cờ MƯỢN; ⛔ có bản trước ⇒ ĐỎ có tên."])
    yy += 40
    v.ghi_chu(34, yy + 12, 900, 30, "info", ["🔒 Email Address + Email cấp quản lý/ liên quan PI: bỏ TRƯỚC khi đọc giá trị — 0 byte vào kho (T2)"])
    v.t(950, yy + 32, "1 ĐỎ khoá nạp — gỡ tệp ĐỎ hoặc tải lại.", 12, CRIT, 600)
    v.nut(1300, yy + 64, "Nạp lô", "pri", tat=True)
    v.t(34, yy + 82, "VÀNG nạp được kèm ghi chú bắt buộc; ĐỎ khoá Nạp lô và hiện tên luật.", 12, MUTED)
    return v.svg("F04 tải lô")


def f04_nap() -> str:
    v = Ve(640, "④ Nạp nguồn · F04", "lô: L-0412 · kỳ 2026-09", PV_F04)
    y = v.the(20, 140, 1400, 300, "Bước 2 · Nạp lô L-0412", "POST /lo · job nạp")
    v.thanh(34, y + 18, 600, 1.0, "good", "XONG · 38 giây · vân tay 3f9a…c21")
    hang = [
        ["bank txns", "bank_2026-09.csv", "1.204", "1.204", "1.188", "0", "16 · thiếu PS Nợ/Có"],
        ["FPS", "fps_2026-09.csv", "318", "318", "318 (pm_line)", "0", "0"],
        ["PLT", "plt_2026-09.csv", "211", "211", "211", "0", "0"],
        [("mau", "H1000 · MƯỢN", WARN), "← lô L-0398 · 2026-08", "—", "640 (ảnh cũ)", "640 · cờ MƯỢN", "0", "0"],
        [("mau", "Σ", INK), "3 tệp + 1 mượn", "1.733", "2.373", "2.357", "0", "16"],
    ]
    v.bang(34, y + 44, [150, 240, 120, 120, 190, 150, 402], ["họ", "tệp", "dòng tệp", "dòng ảnh", "vào sổ", "trùng bỏ qua", "loại (lý do)"], hang, mono_cot=(1,))
    v.t(34, y + 244, "Nạp lại cùng tệp ⇒ “không đổi”, 0 dòng mới (cùng vân tay). Khác vân tay cùng kỳ ⇒ lô mới, lô cũ giữ để so.", 12, MUTED)
    y2 = v.the(20, 454, 690, 130, "Tệp bị từ chối", "T1–T8")
    v.bang(34, y2 + 12, [200, 300, 160], ["tệp", "luật", "dòng ghi"], [["bang_ke_cu.csv", ("chip", "T1 · 0 họ khớp", "crit"), "0"]], mono_cot=(0,))
    v.ghi_chu(730, 454, 690, 58, "good", ["Riêng tư: 2 cột email đã bỏ ở fps_2026-09.csv trước khi đọc giá trị", "quét kho sau nạp: 0 cột email · 0 giá trị email"])
    v.t(730, 540, "Bước kế: chạy 4 agent trên đúng lô này (Cloud Run Job, ⛔ trong trình duyệt).", 12.5, INK)
    x = v.nut(730, 552, "Chạy agent", "pri")
    v.t(x + 12, 571, "trần $1,50 / lô · ước ~4 phút", 12, MUTED)
    return v.svg("F04 nạp lô")


def f04_agent() -> str:
    v = Ve(690, "④ Nạp nguồn · F04", "lô: L-0412 · lượt agent #7", PV_F04)
    y = v.the(20, 140, 1400, 280, "Bước 3 · Agent trên lô L-0412 · lượt #7", "Cloud Run Job fls-staging-chuoi --lo L-0412")
    hop = [("A1 · RI", "XONG", "good", "0:42", "18,2 k", "$0,11"), ("A2 · ITL RAW + ghép", "XONG", "good", "1:35", "41,0 k", "$0,29"),
           ("A3 · ITL ADJUST đề xuất", "ĐANG CHẠY", "info", "0:58…", "22,4 k", "$0,17"), ("A4 · Auditor (mã)", "CHỜ", "mute", "—", "0", "$0,00")]
    for i, (ten, st, k, tg, tok, usd) in enumerate(hop):
        x = 34 + i * 344
        _, nen, vien = KIEU[k]
        v.r(x, y + 16, 316, 112, nen, vien, 8)
        cw = rong(st, 11.5) + 16
        v.t(x + 14, y + 40, ten, 13.5, INK, 600, w=316 - 40 - cw)
        v.chip(x + 316 - 14 - cw, y + 26, st, k)
        for dx, nh, gt in ((14, "thời gian", tg), (120, "token", tok), (220, "USD", usd)):
            v.t(x + dx, y + 66, nh, 11.5, MUTED)
            v.t(x + dx, y + 88, gt, 13.5, INK, 600, mono=True)
        v.t(x + 14, y + 114, "nguồn USD: OpenRouter báo (usage)" if i < 3 else "mã thuần — 0 lời gọi mô hình", 11, MUTED, w=290)
        if i < 3:
            v.l(x + 316, y + 72, x + 344, y + 72, FAINT)
    v.t(890, y + 162, "Mô hình (vòng test, chủ chọn):", 12, MUTED)
    v.r(1076, y + 147, 150, 26, SURF, LINE, 6)
    v.t(1086, y + 165, "Opus 5.5  ▾", 12.5, INK, mono=True)
    v.t(1236, y + 165, "| Sonnet 5.5", 12, MUTED)
    v.t(34, y + 162, "Chi phí lượt", 12.5, MUTED, 600)
    v.thanh(130, y + 153, 420, 0.38, "acc", "$0,57 / trần $1,50 — vượt ⇒ LỖI(tran_usd)")
    v.t(34, y + 196, "Đề xuất chỉ nằm ở ô engine để trống; ô engine đã điền ⛔ bị đè (A4 soát).", 12, MUTED)
    x = v.nut(34, y + 206, "Chạy lại", tat=True)
    v.t(x + 12, y + 225, "mở khi lượt XONG hoặc LỖI", 12, FAINT)
    y2 = v.the(20, 434, 690, 216, "Ca phải-để-người — chặn TRƯỚC mô hình", "chan_phai_nguoi · WO-379")
    v.bang(34, y2 + 12, [120, 380, 160], ["dạng", "vì sao máy ⛔ được nối", "số ca"],
           [["D", "nhiều lệnh khớp cùng giao dịch", "4"], ["E", "tiền lệch giữa lệnh và sao kê", "2"], ["F", "pháp nhân trả ≠ pháp nhân sổ", "1"],
            ["L3", "chỉ khớp theo nội dung (G0 bóng)", "3"], [("mau", "Σ", INK), "đi thẳng sang hàng chờ người ở F10", "10"]])
    y3 = v.the(730, 434, 690, 216, "Nhật ký job", "chỉ đọc")
    v.r(744, y3 + 12, 662, 130, "#0f1a19", "#0f1a19", 6)
    for i, d in enumerate(["15:20:04  lô L-0412 · 2.158 dòng sổ · 318 pm_line", "15:20:46  A1 XONG  4 gói ảnh", "15:22:21  A2 XONG  ghép 1.041 · chặn 10 phải-người",
                           "15:22:22  A3 bắt đầu  khối hd · cdt1 · pay_type", "15:23:20  A3 … 112 đề xuất / 640 ô trống"]):
        v.t(756, y3 + 32 + 23 * i, d, 11.5, "#cfe3e0", mono=True, w=640)
    x = v.nut(744, y3 + 150, "Mở Duyệt lô →", "pri", tat=True)
    v.t(x + 10, y3 + 169, "mở khi A4 xong", 12, FAINT)
    return v.svg("F04 agent chạy")


def f10_ket_qua() -> str:
    v = Ve(740, "⑦ Duyệt lô · F10", "lô: L-0412 · kỳ 2026-09", PV_F10)
    v.phan_doan(20, 140, ["Kết quả · sửa", "Duyệt", "Đầu ra"], "Kết quả · sửa")
    x = 330
    v.t(x, 159, "Khối:", 12.5, MUTED)
    x += 40
    for k, on in [("hd", 1), ("cdt1", 0), ("pay_type", 0), ("svc_start", 0), ("svc_end", 0), ("id_payee", 0), ("invoice", 0)]:
        x = v.chip(x, 145, k, "acc" if on else "mute") + 4
    x += 14
    v.t(x, 159, "Lớp:", 12.5, MUTED)
    x += 34
    for k, kk in [("Cần người 26", "warn"), ("Có đề xuất 112", "info"), ("Đã chốt 1.050", "mute"), ("MƯỢN 640", "warn")]:
        x = v.chip(x, 145, k, kk) + 4
    y = v.the(20, 182, 990, 538, "Khối hd · 1.188 ô · lọc: Cần người + Có đề xuất", "GET /lo/L-0412/o?khoi=hd")
    cot = [86, 56, 100, 196, 98, 118, 112, 66, 130]
    hang = [
        ["ITL#90311", "03/09", "TK-A01·USD", "Phí dịch vụ quảng cáo T8", "1.250,00", ("mau", "OGA · pm_join", INK), "—", "—", ("chip", "OGA ✔ chốt", "good")],
        ["ITL#90318", "04/09", "TK-A01·USD", "Thanh toán nền tảng GI", "3.400,00", "—", ("mau", "GI  ⓘ", INFO), ("chip", "cao", "good"), ("chip", "chờ người", "warn")],
        ["ITL#90322", "04/09", "TK-B02·VND", "Chuyển khoản theo lệnh", "18.000.000", "—", ("mau", "⛔ phải người", CRIT), "—", ("chip", "Sửa… bắt buộc", "crit")],
        ["ITL#90327", "05/09", "TK-A01·USD", "Phí server tháng 8", "640,00", "—", ("mau", "SC  ⓘ", INFO), ("chip", "vừa", "warn"), ("chip", "chờ người", "warn")],
        ["ITL#90330", "05/09", "TK-C03·EUR", "Hoàn tiền nhà cung cấp", "-120,00", "—", ("mau", "DEP  ⓘ", INFO), ("chip", "thấp", "crit"), ("chip", "Bỏ · có lý do", "mute")],
        ["ITL#90334", "06/09", "TK-A01·USD", "Phí bản quyền phần mềm", "980,00", ("mau", "ITE · pm_join", INK), "—", "—", ("chip", "ITE ✔ chốt", "good")],
    ]
    yy = v.bang(34, y + 12, cot, ["dòng", "ngày", "TK · tiền", "diễn giải (rút)", "số tiền", "engine", "agent", "độ tin", "người"], hang, cao=30, mono_cot=(0, 4))
    v.t(34, yy + 22, "Hàng chờ người của khối: 26 ô (10 ca phải-người từ A2 + 16 ô agent ⛔ đề xuất). Phím: J/K dòng · N Nhận · S Sửa… · B Bỏ.", 12, MUTED, w=960)
    v.ghi_chu(34, yy + 36, 962, 46, "mute", ["Ba cột tách bạch: engine = tất định, chỉ đọc · agent = đề xuất + độ tin + ⓘ lý do · người = giá trị hiện hành (fls_sua_tay).",
                                            "Agent ⛔ đề xuất ở ô engine đã điền; ca phải-người ⛔ có nút Nhận."])
    v.t(34, yy + 106, "Hàng chờ người — theo lớp", 12.5, INK, 600)
    v.bang(34, yy + 116, [180, 520, 120, 142], ["lớp", "vì sao cần người", "số ô", "đã xử lý"],
           [[("chip", "phải người · D/E/F/L3", "crit"), "chặn tất định trước mô hình (WO-379)", "10", "3 / 10"],
            [("chip", "agent ⛔ đề xuất", "warn"), "thiếu tín hiệu (⛔ lệnh PM · ⛔ lịch sử đối tác)", "16", "5 / 16"],
            [("chip", "độ tin thấp", "mute"), "agent có đề xuất nhưng độ tin thấp — đọc kỹ", "9", "9 / 9"],
            [("chip", "MƯỢN · H1000 2026-08", "warn"), "dòng dựng trên bản mượn — kiểm trước khi Ký lô (luật mượn)", "640", "đã xem"]], cao=28)
    y = v.the(1024, 182, 396, 300, "Bằng chứng · ITL#90318 · khối hd")
    v.t(1038, y + 26, "Đề xuất", 11.5, MUTED)
    v.t(1038, y + 50, "GI", 16, INFO, 700)
    v.chip(1072, y + 36, "độ tin: cao", "good")
    v.t(1038, y + 78, "Lý do", 11.5, MUTED)
    for i, d in enumerate(["Lệnh PM-55102 cùng đối tác VD-0931; 11/12", "lần trước của đối tác này chốt GI; Mapping", "Master: GI → CDT1 SHQ1."]):
        v.t(1038, y + 98 + 18 * i, d, 12, INK, w=368)
    v.t(1038, y + 164, "Nguồn", 11.5, MUTED)
    for i, d in enumerate(["PM line PM-55102 (ID PMLine)", "Mapping Master · hd GI", "lịch sử đối tác VD-0931 · 12 dòng"]):
        v.t(1038, y + 184 + 18 * i, "· " + d, 12, INK, w=368)
    x = v.nut(1038, y + 228, "Nhận", "pri")
    x = v.nut(x + 6, y + 228, "Sửa…")
    v.nut(x + 6, y + 228, "Bỏ")
    y = v.the(1024, 496, 396, 224, "Sửa… · ITL#90322 · khối hd")
    v.t(1038, y + 24, "Giá trị", 11.5, MUTED)
    v.r(1038, y + 32, 160, 28, EDIT_BG, ACC, 6)
    v.t(1048, y + 51, "OGA  ▾", 12.5, INK, mono=True)
    v.t(1210, y + 24, "Lý do (bắt buộc)", 11.5, MUTED)
    v.r(1210, y + 32, 196, 28, SURF, LINE, 6)
    v.t(1220, y + 51, "lệnh gộp 2 hợp đồng…", 12, MUTED, w=180)
    v.t(1038, y + 84, "Người sửa: HondurasGesha (tài khoản chung — C4)", 11.5, MUTED, w=368)
    v.t(1038, y + 102, "ghi qua ghi_tay → fls_adjustment + fls_journal", 11.5, MUTED, w=368)
    v.t(1038, y + 120, "⛔ UPDATE fls_itl", 11.5, MUTED, w=368)
    x = v.nut(1038, y + 138, "Lưu", "pri")
    v.nut(x + 6, y + 138, "Huỷ")
    return v.svg("F10 kết quả và sửa")


def f10_duyet() -> str:
    v = Ve(600, "⑦ Duyệt lô · F10", "lô: L-0412 · kỳ 2026-09", PV_F10)
    v.phan_doan(20, 140, ["Kết quả · sửa", "Duyệt", "Đầu ra"], "Duyệt")
    y = v.the(20, 182, 690, 330, "Ký lô L-0412", "POST /lo/L-0412/ky")
    for i, d in enumerate(["A4 Auditor XANH · 4/4 phép soát", "0 ô cần người còn trống (26 → 0)", "0 đề xuất chưa Nhận/Sửa/Bỏ (112 → 0)", "dòng ảnh = dòng tệp theo họ"]):
        v.chip(34, y + 16 + 32 * i, "✔", "good")
        v.t(70, y + 30 + 32 * i, d, 12.5, INK)
    x = v.nut(34, y + 150, "Ký lô", "pri")
    v.t(x + 12, y + 169, "người ký = tài khoản chung HondurasGesha", 12, MUTED)
    v.ghi_chu(34, y + 194, 662, 48, "good", ["ĐÃ KÝ · HondurasGesha · 30/11 15:42 · vân tay giá trị 7c1e…09b", "Sửa một ô sau ký ⇒ lô về CHUA_KY; chữ ký cũ giữ làm biên bản."])
    v.ghi_chu(34, y + 252, 662, 30, "warn", ["Khoá khi: còn ô cần người · A4 ĐỎ · lượt agent chưa XONG"])
    y = v.the(730, 182, 690, 330, "Ký kỳ 2026-09", "POST /ky/2026-09/ky")
    yy = v.bang(744, y + 12, [140, 160, 200, 162], ["lô", "trạng thái", "người ký · giờ", "nguồn"],
                [["L-0409", ("chip", "ĐÃ KÝ", "good"), "HondurasGesha · 28/11", "CSV"], ["L-0411", ("chip", "ĐÃ KÝ", "good"), "HondurasGesha · 29/11", "CSV"],
                 ["L-0412", ("chip", "ĐÃ KÝ", "good"), "HondurasGesha · 30/11", "CSV + MƯỢN H1000-08"]], mono_cot=(0,))
    v.chip(744, yy + 14, "✔", "good")
    v.t(780, yy + 28, "Tỷ giá tháng 2026-09 đã ký ở ⑥ Cấu hình · F08 (Ký tháng)", 12.5, INK, w=620)
    x = v.nut(744, yy + 50, "Ký kỳ", "pri")
    v.t(x + 12, yy + 69, "cùng tài khoản chung — ⛔ phân biệt ai ký (SSO + vai: giai đoạn sau)", 12, WARN, 600)
    v.t(744, yy + 100, "Sau Ký kỳ: job sinh ITL adjust + CCR tháng → phân đoạn Đầu ra.", 12, MUTED)
    v.ghi_chu(20, 526, 1400, 30, "info", ["Quyền — chủ chốt 30/11 (C4): v3.2 dùng MỘT tài khoản chung HondurasGesha cho sửa · Ký lô · Ký kỳ · Ký bản. Mất: actor = tài khoản chung, ⛔ biết ai làm gì. SSO + vai: giai đoạn sau."])
    return v.svg("F10 duyệt")


def f10_dau_ra() -> str:
    v = Ve(720, "⑦ Duyệt lô · F10", "kỳ: 2026-09 · ĐÃ KÝ (HondurasGesha)", PV_F10)
    v.phan_doan(20, 140, ["Kết quả · sửa", "Duyệt", "Đầu ra"], "Đầu ra")
    y = v.the(20, 182, 1400, 236, "ITL adjust · kỳ 2026-09 · khuôn ITL Ledge (A–R + S–AT)", "GET /ky/2026-09/itl-adjust.csv")
    cot = [84, 108, 80, 112, 84, 88, 80, 116, 96, 76, 96, 66, 150, 136]
    dau = ["A Ngày", "B Số CT", "D Tiền tệ", "E PS Nợ", "F PS Có", "G TK", "R ITL ID", "S hd·Classif.", "T Manual", "U MID", "V Final", "W…AT", "nguồn Final", "cờ"]
    hang = [["03/09/26", "CT-9-0311", "USD", "1.250,00", "0", "TK-A01", "90311", "OGA", "", "", "OGA", "…", "engine", ""],
            ["04/09/26", "CT-9-0318", "USD", "3.400,00", "0", "TK-A01", "90318", "Need to…", "GI", "", "GI", "…", "agent → Nhận", ""],
            ["30/09/26", "HR-9-0001", "VND", "52.000.000", "0", "TK-H01", "90901", "SHQ1", "", "", "SHQ1", "…", "engine (H1000)", ("chip", "MƯỢN H1000-08", "warn")]]
    yy = v.bang(34, y + 12, cot, dau, hang, mono_cot=(0, 1, 3, 4, 6))
    x = v.nut(34, yy + 14, "Tải ITL adjust", "pri")
    v.t(x + 12, yy + 33, "ITL_ADJUST_2026-09.csv · 46 cột + cột cờ · 2.357 dòng · 640 dòng cờ MƯỢN (H1000 2026-08) · vân tay 91ab…e07", 12, MUTED, w=1180)
    y = v.the(20, 432, 1000, 266, "CCR tháng · 2026-09 · khuôn 2. CCR (cột theo ngày)", "IX.CCR · bản ký theo tháng")
    yy = v.bang(34, y + 12, [96, 80, 66, 60, 128, 128, 128, 56, 230], ["thực thể", "ngân hàng", "tiền tệ", "loại", "01/09", "02/09", "03/09", "…", "30/09"],
                [["LE-A", "NH-1", "VND", "112", "1.204.500.000", "1.198.200.000", "1.191.000.000", "…", "1.180.000.000"],
                 ["LE-A", "NH-2", "USD", "112", "84.210,00", "83.570,00", "83.100,00", "…", "80.170,00"],
                 [("mau", "EBT · EBA", MUTED), "Treasury", "", "", ("mau", "chưa đo được", MUTED), ("mau", "chưa đo được", MUTED), ("mau", "chưa đo được", MUTED), "…", ("mau", "chưa đo được", MUTED)],
                 [("mau", "DIF", INK), "Tr. − Acc.", "", "", ("mau", "chưa đo được", MUTED), ("mau", "chưa đo được", MUTED), ("mau", "chưa đo được", MUTED), "…", ("mau", "chưa đo được", MUTED)]],
                mono_cot=(4, 5, 6, 8))
    v.t(34, yy + 22, "Accounting = số dư đầu + Σ Nợ − Σ Có (sổ đã ký). Vòng này ⛔ tệp thứ 5 (số dư Treasury) ⇒ EBT · EBA · DIF “chưa đo được”, ⛔ 0.", 12, MUTED, w=970)
    x = v.nut(34, yy + 34, "CCR tháng")
    v.nut(x + 8, yy + 34, "Ký bản", "pri")
    v.ghi_chu(1040, 432, 380, 98, "warn", ["Dữ liệu mượn trong kỳ", "H1000: dùng 2026-08 (lô L-0398) thay 2026-09", "640 dòng ITL adjust mang cờ MƯỢN", "bản ký ghi nguồn + vân tay bản mượn"])
    v.ghi_chu(1040, 544, 380, 80, "mute", ["Bản ký IX.CCR", "2026-09: CHƯA KÝ · 2026-08: ĐÃ KÝ", "ký lại cùng tháng ⇒ 409 · ⛔ bản ⇒ 404"])
    return v.svg("F10 đầu ra")


def ban_do() -> str:
    """Bản đồ màn: ba tầng — TAB · MÀN · LIÊN KẾT. Mũi tên thẳng giữa tầng kề nhau / trong một tầng (§A.32)."""
    H = 400
    o = [f'<rect x="0" y="0" width="{W}" height="{H}" style="fill:{SURF}"/>',
         '<defs><marker id="m4541" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
         f'<path d="M0,0 L10,5 L0,10 z" style="fill:{MUTED}"/></marker></defs>']

    def tx(x, y, s, co=12, mau=INK, dam=400, giua=True):
        a = ' text-anchor="middle"' if giua else ""
        o.append(f'<text x="{x}" y="{y}"{a} style="fill:{mau};font:{dam} {co}px {SANS}">{escape(s)}</text>')

    def hop(x, y, w, h, l1, l2, nen=SURF, vien=ACC):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" style="fill:{nen};stroke:{vien};stroke-width:1.4"/>')
        tx(x + w / 2, y + 22, l1, 12.5, INK, 600)
        tx(x + w / 2, y + 40, l2, 11.5, MUTED)

    def mt(x1, y1, x2, y2, nhan=""):
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" style="stroke:{MUTED};stroke-width:1.4" marker-end="url(#m4541)"/>')
        if nhan and y1 == y2:
            tx((x1 + x2) / 2, y1 - 8, nhan, 11, ACC, 600)
        elif nhan:
            tx(x1 + 8, (y1 + y2) / 2 + 4, nhan, 11, ACC, 600, giua=False)

    for yb, h, ten in [(8, 100, "TAB"), (124, 136, "MÀN · TRẠNG THÁI"), (276, 110, "LIÊN KẾT NGOÀI LUỒNG")]:
        o.append(f'<rect x="4" y="{yb}" width="{W - 8}" height="{h}" style="fill:none;stroke:{FAINT};stroke-dasharray:5 4"/>')
        tx(14, yb + 18, ten, 11, MUTED, 700, giua=False)
    hop(60, 40, 630, 52, "④ Nạp nguồn · F04", "thẻ Tải CSV — ba trạng thái nối nhau", ALT, INK)
    hop(780, 40, 630, 52, "⑦ Duyệt lô · F10", "phân đoạn Kết quả · sửa | Duyệt | Đầu ra", ALT, INK)
    xs = [60, 300, 540, 780, 1020, 1260]
    ten = [("Tải lô", "4.5.4.2-a · UF-3.2–3.3"), ("Nạp", "4.5.4.2-b · UF-3.4"), ("Agent chạy", "4.5.4.3 · UF-3.5"),
           ("Kết quả · sửa", "4.5.4.4-a · UF-3.6–3.7"), ("Duyệt", "4.5.4.4-b · UF-3.8"), ("Đầu ra", "4.5.4.5 · UF-3.9")]
    for x, (a, b) in zip(xs, ten):
        hop(x, 170, 150, 56, a, b)
    for x in xs:
        mt(x + 75, 92, x + 75, 168)
    for i, nh in enumerate(["Nạp lô", "Chạy agent", "Mở Duyệt lô", "Ký lô", "Ký kỳ"]):
        mt(xs[i] + 150, 198, xs[i + 1] - 2, 198, nh)
    hop(540, 304, 150, 56, "① Cổng hôm nay · F03", "lô chưa chạy agent", SURF, FAINT)
    hop(780, 304, 150, 56, "③ Sổ ITL · F02", "cùng giá trị người", SURF, FAINT)
    hop(1020, 304, 150, 56, "⑥ Cấu hình · F08", "Ký tháng (tỷ giá)", SURF, FAINT)
    mt(615, 302, 615, 228, "mở lô")
    mt(855, 228, 855, 302, "Sửa… ⇄ F02")
    mt(1095, 302, 1095, 228, "Ký tháng")
    tx(1335, 330, "Đầu ra: Tải ITL adjust", 11.5, MUTED)
    tx(1335, 348, "CCR tháng · Ký bản", 11.5, MUTED)
    return (f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="bản đồ màn" style="border:1px solid {LINE};border-radius:6px">'
            + "".join(o) + "</svg>")


MAN = {"ban_do": ban_do, "f04_tai": f04_tai, "f04_nap": f04_nap, "f04_agent": f04_agent,
       "f10_ket_qua": f10_ket_qua, "f10_duyet": f10_duyet, "f10_dau_ra": f10_dau_ra}

if __name__ == "__main__":
    import sys
    from pathlib import Path
    ra = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    for k, f in MAN.items():
        (ra / f"{k}.html").write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0;width:1440px">{f()}</body>', encoding="utf-8")
    print("đã vẽ", len(MAN), "màn")
