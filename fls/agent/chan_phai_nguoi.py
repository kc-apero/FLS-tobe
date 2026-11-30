# -*- coding: utf-8 -*-
"""Chặn TẤT ĐỊNH ca phải-để-người / L3 TRƯỚC mô hình — A2.04 ghép theo nội dung (`WO-379`).

⭐ Vì sao — số THẬT 29–30/11 (OpenRouter · Opus 5.5 · G0 BÓNG): ca phải-để-người bị nối **8** (bể A) · **7** (bể B),
   L3 bị nối **1** (bể A); tập nhỏ 29/11 **2/9**. Bar của thẻ `a3-1-ref` là **0** ⇒ ⛔ giao được cho prompt: ca thuộc
   nhóm ấy bị MÃ loại khỏi gói gửi mô hình; mô hình chỉ đề xuất trong vùng còn lại.

⭐ NGUỒN luật nhóm (AC-1 — ⛔ tự chế, đo 30/11):
   · `fls/adapters/pm_join.py:402-403` `GHEP_DUOC = (A,B,C)` · `DAY_NGUOI = (D,E,F)` — hình của `xep_ca_lat`, TẤT ĐỊNH
     từ dữ liệu DÒNG (Reference No · tiền · tiền tệ của bank lẫn PM); D = N×M ⛔ đoán (`INV-I16`) · E = tiền tệ khác ·
     F = Σ lệch quá dung sai.
   · L3 = dòng bank mà mã rỗng (`khong_co_ma`) hoặc mã ⛔ có ở PM (`khong_thay_ma_PM`) — `pm_join.py:536-539`.
   · Nhóm đáp án của bể giữ riêng dẫn xuất từ CHÍNH hình ấy: `tools/dung_be_giu_rieng.py:81-82` `NHOM_CUA`;
     thẻ `a3-1-ref.md:26` (phải để người: D·E·F — L3); skill `A2_PR_MAP/00_he_thong.md:3` (D·E·F để người).
   ⚠ Hình ⛔ suy được từ riêng ô ca gửi mô hình (Reference No ⛔ nằm trong ca) ⇒ công cụ `ung_vien_ghep` mang theo
     `noi:<ca>.hinh` (bể: `meta.json`, cột `hinh` do `pm_join` xếp) và MÃ ở đây BÓC nó ra trước khi gửi.

⛔ Hình VẮNG / lạ ⇒ chặn với `CHAN-KHONG-RO-HINH` (Đ5: ⛔ đo được ⇒ ĐỎ, ⛔ lặng lẽ gửi mô hình).
⛔ Mô hình trả gì cho ca bị chặn (kể cả `DE_NGUOI`) ⇒ BỎ + ĐẾM, ghi `DE_NGUOI` kèm TÊN luật.
"""
from __future__ import annotations

from typing import Any

from fls.adapters.pm_join import DAY_NGUOI, GHEP_DUOC, TEN_HINH
from fls.agent.ghep_noi_dung import DE_NGUOI

CONG_CU = "ung_vien_ghep"            # công cụ của skill A2.04 — `chuoi.chay_skill` đặt cổng chặn ở đây
HINH_L3 = "L3"                       # nhãn hình của dòng L3 (`dung_be_giu_rieng.phan_tang` · `Ung.hinh`)
LUAT_KHONG_RO_HINH = "CHAN-KHONG-RO-HINH"

#: Tên luật → câu ghi vào `ly_do` (người đọc ở F01 thấy VÌ SAO máy ⛔ đề xuất).
TEN_LUAT: dict[str, str] = {
    **{f"CHAN-{h}": f"hình {h} ({TEN_HINH[h]}) — pm_join.DAY_NGUOI" for h in DAY_NGUOI},
    "CHAN-L3": "L3 — mã bank rỗng hoặc ⛔ có ở PM (pm_join.xep_ca_lat)",
    LUAT_KHONG_RO_HINH: "⛔ biết hình pm_join của ca — chặn an toàn (Đ5)",
}


def luat_chan(hinh: Any) -> str | None:
    """`None` ⇔ hình GHÉP ĐƯỢC (A·B·C) ⇒ gửi mô hình. Ngược lại TÊN luật chặn."""
    if isinstance(hinh, str) and hinh in GHEP_DUOC:
        return None
    if isinstance(hinh, str) and hinh in DAY_NGUOI:
        return f"CHAN-{hinh}"
    if hinh == HINH_L3:
        return "CHAN-L3"
    return LUAT_KHONG_RO_HINH


def _ca_cua_khoa(k: str) -> str | None:
    return k.split(":", 1)[1].split(".", 1)[0] if k.startswith("noi:") else None


ca_cua_khoa = _ca_cua_khoa          # công khai cho `chuoi` (lọc đầu ra theo lô — A204-R1-04)


def ca_cua(cells: dict[str, Any]) -> list[str]:
    return sorted({c for c in map(_ca_cua_khoa, cells) if c})


def tach(cells: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """Kết quả công cụ (máy) ⇒ (gói GỬI mô hình, `{ca: luật}` bị chặn). Gói gửi ⛔ ca bị chặn, ⛔ khoá `.hinh`."""
    chan = {c: l for c in ca_cua(cells) if (l := luat_chan(cells.get(f"noi:{c}.hinh"))) is not None}
    gui = {k: v for k, v in cells.items()
           if _ca_cua_khoa(k) not in chan and not (k.startswith("noi:") and k == f"noi:{_ca_cua_khoa(k)}.hinh")}
    return gui, chan


def loc_ca(cells: dict[str, Any], ca: set[str]) -> dict[str, Any]:
    """Phần của gói gửi thuộc các ca `ca` (một LÔ — `chuoi.LO_CA`) + mọi khoá ⛔ thuộc ca nào."""
    return {k: v for k, v in cells.items() if (c := _ca_cua_khoa(k)) is None or c in ca}


def hop(ra: dict[str, Any], chan: dict[str, str]) -> tuple[dict[str, Any], list[str]]:
    """Đầu ra mô hình + ca bị chặn ⇒ (đầu ra cuối, ca mà mô hình đã trả và bị BỎ). Ca bị chặn = `DE_NGUOI` + tên luật."""
    bo = sorted({c for c in map(_ca_cua_khoa, ra) if c in chan})
    moi = {k: v for k, v in ra.items() if _ca_cua_khoa(k) not in chan}
    for c, l in sorted(chan.items()):
        moi[f"noi:{c}.chon"] = DE_NGUOI
        moi[f"noi:{c}.ly_do"] = f"KHOA: {l} · để người — {TEN_LUAT[l]}"
    return moi, bo
