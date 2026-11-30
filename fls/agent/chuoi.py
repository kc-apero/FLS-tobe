# -*- coding: utf-8 -*-
"""Chuỗi 4 agent: A1 → A2 → A3 → A4 — TUẦN TỰ, có cửa (`WO-329` AC-2).

⭐ Hai tầng cửa:
   ① trong một agent: skill `n+1` chỉ chạy khi cổng ra của skill `n` ĐẠT (`cong_skill.py`);
   ② giữa hai agent: agent `k+1` chỉ chạy khi A4 (phép so `doi_chieu.py`, MÃ) cho agent `k` ĐẠT —
      mọi ô của các skill `lam` khớp máy (lệch 0 · ⛔ đo được 0 · thiếu 0 · thừa 0).
   Dừng ở đâu ⇒ `KqChuoi.dung_o` mang TÊN chỗ dừng (agent/skill + cổng + lý do) — ⛔ "lỗi chung".
⭐ Skill `bong` (G0 bóng) chịu cổng ① (luật cứng) nhưng ⛔ vào cửa ② — nó so với ĐÁP ÁN giữ riêng, ở khối riêng.
⭐ Skill `ma` ⛔ gọi mô hình: `01_soat_lop` = chính cửa ②; `04_report` = sinh trang (tools/chay_agent_voi.py).
   Skill `ma` CÓ công cụ được tiêm (A4.02 `cong_hd1` · A4.03 `cong_hd2`) ⇒ MÃ chạy công cụ, đầu ra = kết quả
   công cụ, vẫn qua cổng ① và cửa ② — ⛔ nhà cung cấp nào được dựng cho nó.
   ⚠ Bia `AG-R1-06` (KQ-331): bản đầu để A4.02/03 `loai: lam` ⇒ gọi `gemini-3.8-flash` CHƯA ghim, ngược quyết chủ
   C2 *"A4 MÃ THUẦN tới G1"* — và `--that` phải dựng nhà cung cấp Google ⇒ chạy thật A1–A3 cũng ⛔ được.
⭐ `WO-355` (chủ 23/11 ~12:45): MỘT nhà cung cấp Anthropic — A1–A3 (agent LÀM) = `claude-opus-5-5`; A4 (phần KIỂM
   dùng mô hình, mở ở G1) = `claude-sonnet-5-5`; phán cuối của A4 vẫn là MÃ `doi_chieu`. "Luật hai HỌ" (Voi phase 1)
   ⛔ còn thoả được với một hãng ⇒ thay bằng luật HAI MÔ HÌNH (`kiem_a4_khac_mo_hinh`): mô hình A4 ≠ mô hình agent làm.
   Mô hình theo TỪNG skill: `mo_hinh_skill` — `lam`/`bong` ⇒ mô hình agent; `ma` ⇒ `None` (⛔ lượt API).

Vòng một skill `lam`/`bong` (khuôn Messages, xem `mo_hinh.py`): user = prompt skill · mô hình gọi ĐÚNG công cụ
của skill (tên khác ⇒ dừng) · kết quả công cụ (phía máy) đi vào `tool_result` · MỌI yêu cầu qua `che.che_yeu_cau` (chế độ mặc định `mo` — chủ 23/11)
TRƯỚC khi tới nhà cung cấp · mô hình trả chữ JSON `{mã ô: giá trị}`. Tối đa `SO_LUOT_TOI_DA` lượt.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from fls.agent import chan_phai_nguoi as cpn
from fls.agent import che as che_mod
from fls.agent import doi_chieu as dc
from fls.agent.cong_skill import chay_cong
from fls.agent.mo_hinh import OPUS_5_5, SONNET_5_5, MoHinh, NhaCungCap
from fls.agent.skill import THU_MUC as THU_MUC_SKILL
from fls.agent.skill import Skill, checksum_prompt, he_thong, nap_bo

SO_LUOT_TOI_DA = 4
MAX_TOKENS = 16000
#: ⭐ `A204-06` (orchestrator 30/11): Haiku 5.5 bể A — 65 ca MỘT lời ⇒ 16.054 token ra ⇒ `stop_reason: max_tokens`
#: (`LoiChuoi`). Skill có cổng chặn (`ung_vien_ghep`) gửi ca còn lại theo LÔ ≤ `LO_CA` ca, mỗi lô một hội thoại; gộp
#: đầu ra. Bể dựng (7 ca tới mô hình) = 1 lô ⇒ yêu cầu y hệt trước (bản phát lại giữ nguyên). Lô nào lỗi ⇒ CẢ bước lỗi.
LO_CA = 20


@dataclass(frozen=True)
class DinhNghiaAgent:
    ma: str
    ten: str
    mo_hinh: MoHinh


#: Thứ tự chuỗi. ⭐ `WO-355` (THAY phương án A): A1–A3 `claude-opus-5-5` · A4 `claude-sonnet-5-5` (cùng hãng, KHÁC mô hình).
#: ⭐ Quyết chủ C2 (23/11): A4 là MÃ THUẦN tới G1 — `mo_hinh` của A4 chỉ là mô hình DỰ KIẾN cho phần KIỂM ở G1 (giữ để
#:    canh luật hai mô hình); hôm nay A4 ⛔ có skill `lam`/`bong` nên ⛔ được dựng nhà cung cấp (`can_mo_hinh`).
AGENT = (
    DinhNghiaAgent("A1_RI", "A1 · Collect_raw_data (4 nguồn raw)", OPUS_5_5),
    DinhNghiaAgent("A2_PR_MAP", "A2 · Generate Group Ledger + Mapping", OPUS_5_5),
    DinhNghiaAgent("A3_SI_ITL", "A3 · SI.ITL — Adjust + Allocate", OPUS_5_5),
    DinhNghiaAgent("A4_AUDITOR", "A4 · Auditor", SONNET_5_5),
)


class LoiChuoi(RuntimeError):
    pass


LOAI_GOI_MO_HINH = ("lam", "bong")


def can_mo_hinh(ma_agent: str) -> bool:
    """Agent có ít nhất một skill gọi mô hình (`lam`/`bong`)? ⛔ ⇒ ⛔ dựng nhà cung cấp cho nó (C2)."""
    return any(s.loai in LOAI_GOI_MO_HINH for s in nap_bo(ma_agent))


def kiem_a4_khac_mo_hinh(agent: tuple[DinhNghiaAgent, ...] = AGENT) -> None:
    """Luật HAI MÔ HÌNH (`WO-355`, thay luật hai họ): mã mô hình A4 ≠ mã mô hình MỌI agent làm. Vi phạm ⇒ ⛔ chạy.

    ⚠ Một hãng ⇒ A4 ⛔ còn độc lập về HỌ với A1–A3; độc lập còn lại = mô hình khác + phán cuối là MÃ."""
    ma_lam = {a.mo_hinh.ma for a in agent if a.ma != "A4_AUDITOR"}
    a4 = [a for a in agent if a.ma == "A4_AUDITOR"]
    if not a4 or a4[0].mo_hinh.ma in ma_lam:
        raise LoiChuoi(f"luật hai mô hình: A4 `{a4[0].mo_hinh.ma if a4 else '—'}` trùng mô hình agent làm {sorted(ma_lam)}")


def mo_hinh_skill(dn: DinhNghiaAgent, s: Skill) -> MoHinh | None:
    """Mô hình MỘT skill thật sự gọi: `lam`/`bong` ⇒ mô hình agent; `ma` ⇒ `None` (MÃ, ⛔ lượt API)."""
    return dn.mo_hinh if s.loai in LOAI_GOI_MO_HINH else None


class LoiDocJson(LoiChuoi):
    """Đầu ra mô hình ⛔ đúng hợp đồng JSON — thông báo chỉ nêu HÌNH DẠNG (⛔ nội dung: có thể mang số TK, tên người)."""


def _loai_ky_tu(c: str) -> str:
    if c in "{[":
        return f"`{c}`"
    if c == "`":
        return "rào `"
    return "chữ" if c.isalpha() else ("số" if c.isdigit() else "dấu khác")


class _KhoaTrung(ValueError):
    pass


class _HangSo(ValueError):
    pass


def _cap_khoa(cap: list[tuple[str, Any]]) -> dict[str, Any]:
    """A204-R1-02 (KQ-381): khoá TRÙNG trong MỘT đối tượng ⇒ lỗi (bản R0 lấy khoá cuối, im lặng)."""
    ra: dict[str, Any] = {}
    for k, v in cap:
        if k in ra:
            raise _KhoaTrung(k)
        ra[k] = v
    return ra


def _hang_so(ten: str) -> Any:
    raise _HangSo(ten)                      # A204-R1-02: `NaN` · `Infinity` ⛔ phải JSON chuẩn


def _giai(t: str) -> Any:
    return json.loads(t, object_pairs_hook=_cap_khoa, parse_constant=_hang_so)


def _cac_khoi_json(t: str) -> list[Any]:
    """Mọi khối JSON ĐỌC ĐƯỢC ở cấp ngoài cùng (quét từng `{`/`[` ⛔ nằm trong khối đã đọc) — rào/chữ quanh bị bỏ qua."""
    dec, ra, i = json.JSONDecoder(object_pairs_hook=_cap_khoa, parse_constant=_hang_so), [], 0
    while i < len(t):
        if t[i] in "{[":
            try:
                v, j = dec.raw_decode(t, i)
            except json.JSONDecodeError:
                i += 1
                continue
            ra.append(v)
            i = j
            continue
        i += 1
    return ra


def hinh_dang_tra_loi(van: str, dung: str | None) -> str:
    t = van.strip()
    return (f"dài {len(t)} ký tự · ký tự đầu {_loai_ky_tu(t[0]) if t else '—'} · rào ``` "
            f"{'CÓ' if '```' in t else 'KHÔNG'} · stop_reason {dung}")


def doc_json_tra_loi(van: str, dung: str | None = "end_turn") -> dict[str, Any]:
    """Câu trả lời cuối của mô hình ⇒ MỘT đối tượng JSON — HỢP ĐỒNG (`A204-07`, orchestrator 30/11).

    ⭐ Bia: lượt tháng THẬT 30/11 (OpenRouter Opus 5.5, `isp/THANG`) DỪNG cả hai tháng ở A2.04 với
       `JSONDecodeError: Expecting value: line 1 column 1 (char 0)` — bản cũ chỉ chịu MỘT rào bao ngoài, mọi hình khác
       (rỗng · chữ mở đầu) thành lỗi giải mã KHÔNG nói hình dạng ⇒ ⛔ biết sửa gì.
    · Cả văn bản là JSON ⇒ nhận (phải là ĐỐI TƯỢNG).
    · Ngược lại BÓC rào ```/chữ quanh CHỈ khi văn bản chứa ĐÚNG MỘT khối JSON đọc được và khối ấy là đối tượng.
    · Rỗng · 0 khối (bị cắt, chỉ chữ) · ≥ 2 khối (⛔ đoán khối nào) · ⛔ đối tượng ⇒ `LoiDocJson` CÓ TÊN nêu HÌNH DẠNG
      (dài · loại ký tự đầu · có rào · stop_reason · số khối) — ⛔ in nội dung."""
    t = (van or "").strip()
    hd = hinh_dang_tra_loi(t, dung)
    if not t:
        raise LoiDocJson(f"trả lời RỖNG — {hd}")
    try:
        try:
            khoi = [_giai(t)]
        except json.JSONDecodeError:
            khoi = _cac_khoi_json(t)
    except _KhoaTrung:
        raise LoiDocJson(f"khoá TRÙNG trong một đối tượng (⛔ chọn bản nào) — {hd}") from None
    except _HangSo:
        raise LoiDocJson(f"hằng ⛔ chuẩn JSON (NaN/Infinity) — {hd}") from None
    except RecursionError:                  # A204-R1-03: `[`×100000 — bản R0 thoát ra ngoài LoiDocJson, ⛔ hình dạng
        raise LoiDocJson(f"JSON lồng quá sâu — {hd}") from None
    if len(khoi) != 1:
        raise LoiDocJson(f"{len(khoi)} khối JSON đọc được (mong đúng 1) — {hd}")
    if not isinstance(khoi[0], dict):
        raise LoiDocJson(f"khối JSON ⛔ phải đối tượng (`{type(khoi[0]).__name__}`) — {hd}")
    return khoi[0]


@dataclass
class KqSkill:
    skill: Skill
    ra: dict[str, Any] | None = None           # đầu ra AGENT (mã ô → giá trị)
    may_cong_cu: dict[str, Any] | None = None  # kết quả công cụ phía máy (chưa che) — cho cổng luật cứng
    dat_cong: bool | None = None
    ly_do: str = ""
    loi: str = ""
    so_luot: int = 0
    so_bo_che: int = 0
    the_noi_dung: int = 0
    bi_chan: dict[str, str] = field(default_factory=dict)      # WO-379: ca MÃ chặn trước mô hình → tên luật
    bo_dau_ra_mo_hinh: list[str] = field(default_factory=list)  # ca bị chặn mà mô hình VẪN trả ⇒ bỏ + đếm
    bo_ngoai_lo: dict[str, int] = field(default_factory=dict)  # A204-R1-04: ca KHÔNG thuộc lô mà lô ấy trả ⇒ bỏ + đếm


@dataclass
class KqAgent:
    dn: DinhNghiaAgent
    checksum: str
    skills: list[KqSkill] = field(default_factory=list)
    o: list[dc.O] = field(default_factory=list)      # phán của A4 (cửa ②) trên các skill `lam`
    o_bong: list[dc.O] = field(default_factory=list)  # skill `bong` ↔ đáp án giữ riêng
    dat_a4: bool | None = None


@dataclass
class KqChuoi:
    agents: list[KqAgent] = field(default_factory=list)
    dung_o: str | None = None

    @property
    def dat(self) -> bool:
        return self.dung_o is None and all(a.dat_a4 for a in self.agents)


def _cong_cu_def(s: Skill) -> dict:
    return {"name": s.cong_cu, "description": f"Công cụ FLS của skill {s.ma} (tất định, chỉ đọc).",
            "input_schema": {"type": "object", "properties": {}, "additionalProperties": False}}


def _hoi_thoai(dn: DinhNghiaAgent, he: str, s: Skill, ncc: NhaCungCap, lay: Callable[[], dict], kq: KqSkill,
               che_do: str | None, ghi_may: bool = False) -> dict[str, Any]:
    """MỘT hội thoại skill: prompt → (tool_use → tool_result = `lay()`)* → JSON. `ghi_may` ⇒ `kq.may_cong_cu` = kết quả công
    cụ (đường KHÔNG cổng chặn; đường chặn đã ghi kết quả máy ĐẦY ĐỦ trước). Đếm `kq.so_luot`; lỗi ⇒ ngoại lệ."""
    messages: list[dict] = [{"role": "user", "content": s.prompt}]
    for _ in range(SO_LUOT_TOI_DA):
        yc = {"model": dn.mo_hinh.ma, "max_tokens": MAX_TOKENS, "system": he,
              "tools": [_cong_cu_def(s)], "messages": messages}
        yc_che, bc = che_mod.che_yeu_cau(yc, che_do or che_mod.CHE_DO_MAC_DINH)
        kq.so_bo_che, kq.the_noi_dung = bc.so_bo, bc.the_noi_dung
        tl = ncc.goi(yc_che)
        kq.so_luot += 1
        dung = tl.get("stop_reason")
        if dung == "tool_use":
            ket = []
            for k in tl.get("content", []):
                if k.get("type") != "tool_use":
                    continue
                if k.get("name") != s.cong_cu:
                    raise LoiChuoi(f"mô hình gọi công cụ `{k.get('name')}` ⛔ của skill (chỉ `{s.cong_cu}`)")
                tra = lay()
                if ghi_may:
                    kq.may_cong_cu = tra
                ket.append({"type": "tool_result", "tool_use_id": k["id"],
                            "content": json.dumps(tra, ensure_ascii=False, sort_keys=True)})
            if not ket:
                raise LoiChuoi("stop_reason tool_use mà 0 khối tool_use")
            messages = messages + [{"role": "assistant", "content": tl["content"]},
                                   {"role": "user", "content": ket}]
            continue
        if dung == "end_turn":
            van = "".join(k.get("text", "") for k in tl.get("content", []) if k.get("type") == "text")
            return doc_json_tra_loi(van, dung)
        raise LoiChuoi(f"mô hình dừng `{dung}` (refusal · max_tokens · …) ⇒ ⛔ đầu ra")
    raise LoiChuoi(f"quá {SO_LUOT_TOI_DA} lượt mà chưa có câu trả lời")


def chay_skill(dn: DinhNghiaAgent, he: str, s: Skill, ncc: NhaCungCap,
               cong_cu: dict[str, Callable[[], dict]], che_do: str | None = None) -> KqSkill:
    kq = KqSkill(skill=s)
    if s.cong_cu not in cong_cu:
        kq.loi = f"công cụ `{s.cong_cu}` ⛔ được tiêm"
        return kq
    lay = cong_cu[s.cong_cu]
    chan = s.cong_cu == cpn.CONG_CU
    if chan:
        # ⭐ WO-379: ca phải-để-người / L3 bị MÃ loại khỏi gói gửi TRƯỚC lời gọi đầu (bar 0 ⛔ giao cho prompt).
        # Cổng luật cứng vẫn soát TRỌN bể (`may_cong_cu` = kết quả máy đầy đủ, mẫu số = mọi ca).
        kq.may_cong_cu = lay()
        gui, kq.bi_chan = cpn.tach(kq.may_cong_cu)
        lay = lambda: gui  # noqa: E731
        if not cpn.ca_cua(gui):                               # ⛔ ca nào cho mô hình ⇒ ⛔ lời gọi nào
            kq.ra, kq.bo_dau_ra_mo_hinh = cpn.hop({}, kq.bi_chan)
            kq.dat_cong, kq.ly_do = chay_cong(s.cong, kq.ra, {"cong_cu": kq.may_cong_cu})
            return kq
    try:
        if chan:
            ca_gui = cpn.ca_cua(gui)
            lo = [ca_gui[i:i + LO_CA] for i in range(0, len(ca_gui), LO_CA)]
            gop: dict[str, Any] = {}
            for j, cs in enumerate(lo, 1):
                bo = cpn.loc_ca(gui, set(cs))
                try:
                    ra_lo = _hoi_thoai(dn, he, s, ncc, lambda bo=bo: bo, kq, che_do)
                except LoiChuoi as e:
                    raise LoiChuoi(f"lô {j}/{len(lo)} ({len(cs)} ca): {type(e).__name__}: {e}") from None
                # ⭐ A204-R1-04 (KQ-381): lô CHỈ được trả cho ca của chính nó — khoá ca lô khác / ca bịa ⇒ BỎ + ĐẾM
                # (bản R0 `gop.update` giữ cả hai: lô sau ⛔ trả lại ca ấy thì đáp án lạc lô ở lại).
                # Ca BỊ CHẶN ⛔ tính ở đây: giữ để `cpn.hop` BỎ + ĐẾM vào `bo_dau_ra_mo_hinh` (đếm riêng, ⛔ lẫn).
                cho = set(cs) | set(kq.bi_chan)
                for c in {x for x in map(cpn.ca_cua_khoa, ra_lo) if x is not None and x not in cho}:
                    kq.bo_ngoai_lo[c] = kq.bo_ngoai_lo.get(c, 0) + 1
                gop.update({k: v for k, v in ra_lo.items() if (x := cpn.ca_cua_khoa(k)) is None or x in cho})
            kq.ra, kq.bo_dau_ra_mo_hinh = cpn.hop(gop, kq.bi_chan)
        else:
            kq.ra = _hoi_thoai(dn, he, s, ncc, lay, kq, che_do, ghi_may=True)
    except (LoiChuoi, che_mod.CamGui, json.JSONDecodeError, RuntimeError) as e:
        kq.ra = None
        kq.loi = f"{type(e).__name__}: {e}"
        return kq
    kq.dat_cong, kq.ly_do = chay_cong(s.cong, kq.ra, {"cong_cu": kq.may_cong_cu or {}})
    return kq


def chay_skill_ma(s: Skill, cong_cu: dict[str, Callable[[], dict]]) -> KqSkill:
    """Skill `ma` có công cụ: MÃ gọi công cụ, đầu ra = kết quả công cụ (⛔ mô hình, ⛔ lượt API)."""
    kq = KqSkill(skill=s)
    try:
        kq.may_cong_cu = cong_cu[s.cong_cu]()
    except Exception as e:  # noqa: BLE001 — mọi lỗi công cụ ⇒ chuỗi DỪNG có tên
        kq.loi = f"{type(e).__name__}: {e}"
        return kq
    kq.ra = dict(kq.may_cong_cu)
    kq.dat_cong, kq.ly_do = chay_cong(s.cong, kq.ra, {"cong_cu": kq.may_cong_cu})
    return kq


def chay_chuoi(ncc_theo_agent: dict[str, NhaCungCap], cong_cu: dict[str, Callable[[], dict]],
               may: dict[str, Any], dap_an: dict[str, Any] | None = None, che_do: str | None = None,
               agent: tuple[DinhNghiaAgent, ...] = AGENT, goc_skill: dict[str, Path] | None = None) -> KqChuoi:
    """Chạy chuỗi. `may` = số máy đã đo theo nguồn ô (`voi` · `hd2` · `nguon` · `cong`); `dap_an` = `{"noi": …}`.

    ⭐ `WO-395`: `goc_skill` = `{mã agent: thư mục GỐC bộ skill}` — agent vắng ⇒ bộ mặc định `fls/agent/skill/`. Chế độ
       THÁNG-TỪ-CSV (`tools/chay_ri_thang.py`) thay bộ A1 · A3 · A4 bằng `fls/agent/skill_ri_thang/` (đọc CSV tháng,
       ⛔ khai toàn cục); A2 giữ bộ mặc định ⇒ checksum A2 ⛔ đổi."""
    kiem_a4_khac_mo_hinh(agent)
    kc = KqChuoi()
    for dn in agent:
        goc = (goc_skill or {}).get(dn.ma, THU_MUC_SKILL)
        bo = nap_bo(dn.ma, goc)
        ka = KqAgent(dn=dn, checksum=checksum_prompt(dn.ma, goc))
        kc.agents.append(ka)
        he = he_thong(dn.ma, goc)
        for s in bo:
            if kc.dung_o is not None:
                ka.skills.append(KqSkill(skill=s))
                continue
            if s.loai == "ma":
                if s.cong_cu in cong_cu and s.mau_o:
                    ks = chay_skill_ma(s, cong_cu)
                    ka.skills.append(ks)
                    if ks.loi or not ks.dat_cong:
                        kc.dung_o = f"DỪNG ở {s.nhan} — " + (ks.loi or f"cổng `{s.cong}` ĐỎ: {ks.ly_do}")
                else:
                    ka.skills.append(KqSkill(skill=s, dat_cong=True, ly_do="skill mã — chạy ở cửa ② / sinh trang"))
                continue
            ncc = ncc_theo_agent.get(dn.ma)
            if ncc is None:
                ks = KqSkill(skill=s, loi=f"⛔ có nhà cung cấp cho {dn.ma}")
            else:
                ks = chay_skill(dn, he, s, ncc, cong_cu, che_do)
            ka.skills.append(ks)
            if ks.loi or not ks.dat_cong:
                kc.dung_o = f"DỪNG ở {s.nhan} — " + (ks.loi or f"cổng `{s.cong}` ĐỎ: {ks.ly_do}")
        # cửa ② — A4 (mã) soát agent này
        for ks in ka.skills:
            s = ks.skill
            if s.loai == "lam" or (s.loai == "ma" and s.mau_o):
                ka.o += dc.doi_chieu_skill(s.nhan, s.mau_o, ks.ra, may)
            elif s.loai == "bong":
                ka.o_bong += dc.doi_chieu_skill(s.nhan, s.mau_o, ks.ra, dap_an or {})
        do_ = [o for o in ka.o if o.do]
        ka.dat_a4 = not do_ and kc.dung_o is None
        if kc.dung_o is None and do_:
            dem = dc.tom_tat(ka.o)
            kc.dung_o = (f"A4 TRƯỢT {dn.ma}: " + " · ".join(f"{k} {v}" for k, v in dem.items()
                                                             if k in dc.TRANG_THAI_DO and v)
                         + f" — ô đầu: {do_[0].ma} ({do_[0].trang_thai})")
    return kc
