/* ═══════════════════════════════════════════════════════════════════════
   man_lo.js — màn **Lô tệp gốc** (LÁT 02/12 · `WO-423` · mã màn: BA đăng ký).

   ⭐ Lời chủ 01/12: *"tải tệp gốc, agents đọc và đưa về RI chuẩn → ra ITL raw → Mapping"*. Sáu khối, theo đúng thứ tự
   người kế toán đi (đề xuất `DE_XUAT_LAT_STAGING_2026-12-02.md` §0):
     ① Tải lô        — chọn n tệp + kỳ; TRÌNH DUYỆT đọc tệp, gửi base64 (`POST /lo` rồi `POST /lo/{id}/tep` từng tệp)
     ② Nhận diện     — mỗi tệp: họ · kết cục (RI khớp · khuôn đã duyệt · khuôn mới · đỏ) · luật
     ③ Duyệt ánh xạ  — cột gốc → cột RI · phép · quy tắc dấu BẰNG CHỮ · tổng gốc ↔ chuẩn hoá; nút Duyệt KHOÁ khi đối chiếu ĐỎ
     ④ Chạy agent    — `POST /lo/{id}/chay`; khoá khi còn tệp khuôn mới / đỏ
     ⑤ Tiến độ       — sự kiện của lô; tự làm mới (mặc định 5 giây) khi đang chờ / chạy
     ⑥ Đầu ra        — tải ITL_ADJUST · NGUON · CCR · BAO_CAO

   ⛔⛔ Năm luật của màn:
     · ⛔ gửi `actor` — người tải/duyệt/chạy là TÀI KHOẢN phiên, cửa lấy từ thẻ (Q1). Màn chỉ gửi `{ky}` · `{ten, noi_dung_b64}` ·
       `{ban}` · `{}`.
     · Lỗi qua `goi_cua.js` (chữ tiếng Việt); ⛔ tự dịch mã.
     · ⛔ Màn ⛔ tính tiền: tổng gốc ↔ chuẩn hoá là CHUỖI do máy chủ trả, màn chỉ hiện. XANH/ĐỎ do MÁY CHỦ quyết, màn chỉ khoá nút.
     · Mẫu số rỗng nói thẳng: lô 0 tệp ⇒ "Lô chưa có tệp nào", ⛔ im lặng.
     · Màu chỉ qua lớp `chip ok|warn|crit` / `note` (token ở `tokens.css`) — ⛔ hex gõ tay; ký hiệu theo luật ký hiệu màn hình.
   ═══════════════════════════════════════════════════════════════════════ */
'use strict';

const LO = (function () {

  /* ⭐ Cấu hình sống — bài headless hạ `lam_moi_ms` để khỏi chờ 5 giây. Mặc định 5000 (WO-423 §4 khối ⑤). */
  const CAU_HINH = { lam_moi_ms: 5000 };
  /* Trần thân tuyến tải tệp = 8 MiB (`THAN_TOI_DA_TAI_TEP`, hợp đồng K1); base64 phình 4/3 + vỏ JSON ≈ 200 byte. */
  const THAN_TOI_DA = 8 * 1024 * 1024;
  const VO_JSON = 512;

  const DANG_CHAY = ['CHO_DE_XUAT', 'CHO_CHAY', 'CHAY'];
  const TEN_TT = {
    TAO: 'Mới tạo', TAI_TEP: 'Đã tải tệp', CHO_DE_XUAT: 'Chờ đề xuất ánh xạ', DE_XUAT_XONG: 'Đã có đề xuất',
    DUYET: 'Đã duyệt ánh xạ', CHO_CHAY: 'Chờ chạy', CHAY: 'Đang chạy', XONG: 'Xong', LOI: 'Lỗi'
  };
  const LOP_TT = { XONG: 'ok', LOI: 'crit', CHO_DE_XUAT: 'warn', CHO_CHAY: 'warn', CHAY: 'warn', DUYET: 'info',
                   DE_XUAT_XONG: 'info', TAI_TEP: 'info', TAO: 'lock' };
  const TEN_KET = {
    RI_KHOP: 'Đúng khuôn RI', DA_DUYET: 'Khuôn đã duyệt', KHUON_MOI: 'Khuôn mới — chờ duyệt ánh xạ', DO: 'Đỏ — máy không nhận được'
  };
  const LOP_KET = { RI_KHOP: 'ok', DA_DUYET: 'ok', KHUON_MOI: 'warn', DO: 'crit' };
  /* Bảy họ của agent 1 (`hop_dong_4a.HO_4A`) + bí danh `fps` của bản ánh xạ cũ. Thứ tự = thứ tự hiện ở ô chọn họ. */
  const HO_CHON = ['bank', 'cash', 'p100', 'pe', 'pi', 'h1000', 'plt'];
  const TEN_HO = { bank: 'Sao kê ngân hàng (sổ 112)', cash: 'Sổ quỹ tiền mặt (sổ 111)', p100: 'Lệnh chi PM (P100)', fps: 'Lệnh chi PM (P100)',
                   pe: 'Đề nghị chi (PE)', pi: 'Hoá đơn (PI)', h1000: 'H1000 lương', plt: 'PLT' };
  const DE_MAY_DOAN = 'để máy đoán';

  /* Ô chọn họ: giá trị rỗng = để máy đoán (gửi `ho_goi_y` CHỈ khi người chọn một họ). */
  function _o_chon_ho(lop, nhan, gia_tri) {
    const sel = _c('select', lop);
    sel.setAttribute('aria-label', nhan);
    const o0 = _c('option', null, DE_MAY_DOAN);
    o0.value = '';
    sel.appendChild(o0);
    HO_CHON.forEach(function (h) {
      const o = _c('option', null, TEN_HO[h]);
      o.value = h;
      sel.appendChild(o);
    });
    sel.value = gia_tri || '';
    return sel;
  }

  /* Câu tiếng Việt cho từng mã luật đỏ của ánh xạ (`fls/nap_csv/khuon_anh_xa.py` · LUAT). Bài `test_man_lo_pg.py` đọc
     chính tệp hợp đồng và đòi MỌI mã có mặt ở đây. */
  const LUAT = {
    'R-ANHXA-01': 'Không tìm ra hàng tiêu đề trong 10 hàng đầu của tệp.',
    'R-ANHXA-02': 'Khuôn mới — cần người duyệt bản ánh xạ trước khi chạy.',
    'R-ANHXA-03': 'Tiêu đề khác khuôn đã duyệt — có cột thiếu, thừa hoặc đổi chỗ.',
    'R-ANHXA-04': 'Lời gọi hoặc đầu ra của mô hình mang giá trị ô tiền hay số tài khoản.',
    'R-ANHXA-05': 'Tổng Nợ sau chuẩn hoá khác tổng Nợ tính từ tệp gốc.',
    'R-ANHXA-06': 'Tổng Có sau chuẩn hoá khác tổng Có tính từ tệp gốc.',
    'R-ANHXA-07': 'Số dòng sau chuẩn hoá cộng dòng rỗng khác số dòng gốc, hoặc có dòng mang tiền bị loại.',
    'R-ANHXA-08': 'Có ô ngày hoặc ô số ngoài dạng đã duyệt, hoặc cột một dấu gặp giá trị 0.',
    'R-A1-PMLINE-TRUNG': 'Có mã dòng lệnh chi (ID PMLine) trùng nhau trong tệp: nguồn đánh số lại có thể gắn nhầm trạng thái duyệt.',
    'R-ANHXA-09': 'Quy tắc dấu hoặc phép ngoài danh mục cho phép; hoặc bản ánh xạ của họ H1000 chưa chọn Loại sổ, họ PLT chưa chọn Nhóm; hoặc Tài khoản và Mã TK khai sai cách (Tài khoản phải lấy nguyên chuỗi cột Source, Mã TK trích mã từ cột Source).'
  };

  /* Cờ KHÔNG đỏ của agent 1 (A1-04 · A1-14…17): máy báo số ô, người duyệt xem trước khi chạy. */
  const CO_A1 = {
    'R-A1-TK': 'ô cột nguồn không khớp mẫu mã tài khoản, nên Mã TK để trống',
    'R-A1-VA-CHAM': 'dòng trùng cả ngày, Nợ, Có và số chứng từ ở từ hai tài khoản trở lên (sổ cũ ghi đè lẫn nhau, hệ thống này giữ đủ dòng)',
    'R-A1-TIEN-AM': 'dòng sổ quỹ không có tiền dương (sổ cũ bỏ im lặng)',
    'R-A1-REF-RONG': 'dòng lệnh chi không có số tham chiếu',
    'R-A1-FT-NGAY': 'số chứng từ dạng FT mang ngày khác ngày của dòng (có thể đảo ngày và tháng)',
    'W-O-CHU': 'ô chữ giữ chỗ, không có chữ số, đã để trống (bảng PLT)',
    'R-ANHXA-08': 'ô ngày ngoài dạng đã duyệt ở cột kỳ dịch vụ của đề nghị chi hoặc hoá đơn, đã để trống, không chặn lô'
  };

  /* Quy tắc dấu BẰNG CHỮ (quyết chủ D4: hiện chữ, ⛔ bắt tick từng quy tắc). Khai tương ứng `QUY_TAC_DAU`. */
  const DAU_CHU = {
    'SD-1': 'Giữ nguyên: PS Nợ lấy từ cột Nợ gốc, PS Có lấy từ cột Có gốc.',
    'SD-2': 'Hoán vế: PS Nợ lấy từ cột Có gốc, PS Có lấy từ cột Nợ gốc.',
    'SD-3': 'Hoán vế và đổi dấu vế Có: PS Nợ lấy từ cột Có gốc, PS Có lấy từ cột Nợ gốc nhân −1.',
    'SD-4': 'Đổi dấu vế Có, không hoán: PS Nợ lấy từ cột Nợ gốc, PS Có lấy từ cột Có gốc nhân −1.',
    'SD-5': 'Một cột có dấu: số dương là PS Nợ, số âm là PS Có (đổi dấu); bằng 0 là lỗi.'
  };

  const TEN_RA = ['ITL_ADJUST', 'NGUON', 'CCR', 'BAO_CAO'];

  let _goc = null;          // vỏ màn
  let _ct = null;           // vùng chi tiết lô (②–⑥)
  let _kq_tai = null;       // vùng kết quả tải lô (①) — sống qua các lần vẽ lại
  let _lo_id = null;
  let _hen = null;
  let _lan = 0;             // mã lượt `mo_lo` — lượt cũ về muộn ⛔ ghi đè lượt mới

  function _c(the_gi, lop, chu) {
    const e = document.createElement(the_gi);
    if (lop) e.className = lop;
    if (chu !== undefined && chu !== null) e.textContent = String(chu);
    return e;
  }

  function _x(v) { return (v === null || v === undefined || v === '') ? '—' : String(v); }

  function _chip(lop, chu, ghi) {
    const c = _c('span', 'chip ' + lop, chu);
    if (ghi) c.title = ghi;
    return c;
  }

  function _bang(tieu_de, hang, thuoc_tinh) {
    const t = TP.bang(tieu_de.map(h => ({ chu: h })));
    hang.forEach(function (r, i) {
      const tr = document.createElement('tr');
      if (thuoc_tinh) thuoc_tinh(tr, i);
      r.forEach(function (o) {
        const td = document.createElement('td');
        if (o && o.nodeType) td.appendChild(o); else td.textContent = _x(o);
        tr.appendChild(td);
      });
      t.than.appendChild(tr);
    });
    const kn = TP.el('div', 'ngang');
    kn.appendChild(t.bang);
    return kn;
  }

  function _khoi(o, ten, tieu_de) {
    const k = _c('section', 'card');
    k.dataset.khoi = ten;
    const h = _c('header');
    h.appendChild(_c('h3', null, tieu_de));
    k.appendChild(h);
    const pad = _c('div', 'pad stack');
    k.appendChild(pad);
    o.appendChild(k);
    return pad;
  }

  function _ghi(o, chu, lop) { const e = _c('div', lop || 'muted', chu); o.appendChild(e); return e; }

  function _loi(o, e) {
    const n = _c('div', 'note crit');
    n.dataset.loi = e.ma || '';
    n.setAttribute('role', 'alert');
    n.appendChild(_c('b', null, e.cau || e.message || 'Có lỗi'));
    if (e.lam_gi) n.appendChild(_c('div', null, e.lam_gi));
    if (e.chi_tiet) n.appendChild(_c('div', 'muted mono', e.chi_tiet));
    o.appendChild(n);
    return n;
  }

  function _nut(chu, lop, hanh_dong) {
    const b = _c('button', 'b ' + lop, chu);
    b.type = 'button';
    b.onclick = hanh_dong;
    return b;
  }

  function _dung_hen() { if (_hen) { clearTimeout(_hen); _hen = null; } }

  /* ═══ TẢI VỀ — fetch có thẻ → Blob → bấm liên kết ẩn (liên kết trần ⛔ mang được thẻ Bearer) ═══ */
  function _luu_blob(blob, ten) {
    const u = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = u;
    a.download = ten;
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(u); }, 10000);
  }

  /* ═══ ① TẢI LÔ ═══════════════════════════════════════════════════════════ */
  async function _b64(file) {
    const b = new Uint8Array(await file.arrayBuffer());
    let s = '';
    for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000));
    return btoa(s);
  }

  function _dong_kq(ten, chu, lop) {
    const d = _c('div', 'lo-dong-tai');
    d.dataset.ten = ten;
    d.appendChild(_chip(lop, chu));
    d.appendChild(document.createTextNode(' ' + ten));
    _kq_tai.appendChild(d);
    return d;
  }

  async function _tai_len(o, them_vao_lo) {
    const ky = o.querySelector('.lo-ky').value.trim();
    const chon = o.querySelector('.lo-tep-chon').files;
    _kq_tai.textContent = '';
    if (!/^\d{4}(0[1-9]|1[0-2])$/.test(ky)) {
      _ghi(_kq_tai, 'Kỳ phải gồm 6 chữ số năm và tháng, ví dụ 202609.', 'note crit');
      return;
    }
    if (!chon.length) { _ghi(_kq_tai, 'Chưa chọn tệp nào.', 'note crit'); return; }
    let lo_id = them_vao_lo ? _lo_id : null;
    if (lo_id === null) {
      try {
        lo_id = (await FLS.ghi('/lo', { ky: ky })).data.lo_id;
      } catch (e) { _loi(_kq_tai, e); return; }
    }
    const ho_theo = {};
    o.querySelectorAll('.lo-ho-chon .lo-ho').forEach(function (e) { ho_theo[e.dataset.ten] = e.value; });
    let nhan = 0;
    for (const f of Array.from(chon)) {
      if (Math.ceil(f.size / 3) * 4 + VO_JSON > THAN_TOI_DA) {
        _dong_kq(f.name, 'Quá lớn', 'crit');
        _ghi(_kq_tai, 'Tệp ' + f.name + ' vượt trần khoảng 6 MiB — tách tệp rồi tải lại.', 'muted');
        continue;
      }
      const dong = _dong_kq(f.name, 'Đang tải', 'warn');
      try {
        const than = { ten: f.name, noi_dung_b64: await _b64(f) };
        if (ho_theo[f.name]) than.ho_goi_y = ho_theo[f.name];            // WO-431: họ CHỦ chọn; vắng = để máy đoán
        const kq = (await FLS.ghi('/lo/' + lo_id + '/tep', than)).data;
        dong.firstChild.className = 'chip ok';
        dong.firstChild.textContent = 'Đã nhận';
        dong.appendChild(_c('span', 'muted mono', ' ' + kq.kich_thuoc + ' byte · ' + String(kq.sha256).slice(0, 12)));
        nhan++;
      } catch (e) {
        dong.firstChild.className = 'chip crit';
        dong.firstChild.textContent = e.ma === 'FLS-LO-TEP-TRUNG' ? 'Đã có trong lô' : 'Lỗi';
        _loi(dong, e);
      }
    }
    _ghi(_kq_tai, 'Lô ' + lo_id + ' · kỳ ' + ky + ' · nhận ' + nhan + '/' + chon.length + ' tệp.', 'muted');
    await mo_lo(lo_id);
    _ds_lo();
  }

  function _ve_khoi_tai(o) {
    const pad = _khoi(o, 'tai-lo', '① Tải lô tệp gốc');
    const dong = _c('div', 'lo-form');
    dong.style.display = 'flex';
    dong.style.gap = '10px';
    dong.style.flexWrap = 'wrap';
    dong.style.alignItems = 'center';
    const ky = _c('input', 'lo-ky');
    ky.type = 'text';
    ky.placeholder = 'Kỳ yyyymm';
    ky.setAttribute('aria-label', 'Kỳ của lô, dạng yyyymm');
    ky.maxLength = 6;
    ky.size = 8;
    ky.addEventListener('input', function () { ky.value = ky.value.replace(/\D/g, ''); });
    const ch = _c('input', 'lo-tep-chon');
    ch.type = 'file';
    ch.multiple = true;
    ch.setAttribute('aria-label', 'Chọn các tệp gốc của lô');
    const ho_chon = _c('div', 'stack lo-ho-chon');
    ch.addEventListener('change', function () {
      _kq_tai.textContent = ch.files.length ? ch.files.length + ' tệp đã chọn, chưa tải.' : '';
      ho_chon.textContent = '';
      Array.from(ch.files).forEach(function (f) {
        const d = _c('div', 'lo-ho-dong');
        d.appendChild(_c('span', 'mono', f.name + '  ·  họ: '));
        const sel = _o_chon_ho('lo-ho', 'Họ của tệp ' + f.name, '');
        sel.dataset.ten = f.name;
        d.appendChild(sel);
        ho_chon.appendChild(d);
      });
    });
    dong.appendChild(ky);
    dong.appendChild(ch);
    dong.appendChild(_nut('Tải lên lô mới', 'pri lo-tai', function () { _tai_len(pad, false); }));
    const them = _nut('Thêm vào lô đang mở', 'lo-tai-them', function () { _tai_len(pad, true); });
    them.disabled = true;
    dong.appendChild(them);
    pad.appendChild(dong);
    pad.appendChild(ho_chon);
    _ghi(pad, 'Trình duyệt đọc tệp rồi gửi lên; mỗi tệp tối đa khoảng 6 MiB. Người tải lấy từ tài khoản đang đăng nhập. ' +
              'Biết tệp thuộc họ nào thì chọn ở ô Họ; để máy đoán khi chưa chắc (hoà hoặc điểm thấp, máy báo chưa chắc chứ không tự chọn).');
    _kq_tai = _c('div', 'stack');
    _kq_tai.className = 'stack lo-kq-tai';
    pad.appendChild(_kq_tai);
    return them;
  }

  /* ═══ danh sách lô gần đây ══════════════════════════════════════════════ */
  function _ds_lo() {
    const o = _goc.querySelector('#lo-ds');
    return TT.chay(o, () => FLS.doc('/lo'), function (d, _m, vung) {
      const hang = d.lo.map(function (l) {
        const a = _c('a', 'lo-mo', 'Mở lô ' + l.lo_id);
        a.href = '#lo-' + l.lo_id;
        a.onclick = function (e) { e.preventDefault(); mo_lo(l.lo_id); };
        return ['Lô ' + l.lo_id, l.ky, l.actor, String(l.luc || '').replace('T', ' ').slice(0, 19), l.so_tep,
                _chip(LOP_TT[l.trang_thai] || 'lock', TEN_TT[l.trang_thai] || _x(l.trang_thai)), a];
      });
      vung.appendChild(_bang(['Lô', 'Kỳ', 'Người tải', 'Lúc tải (UTC)', 'Số tệp', 'Trạng thái', ''], hang,
                             (tr, i) => { tr.dataset.lo = String(d.lo[i].lo_id); }));
    }, { so_dong: 2, la_rong: d => !d || !d.lo || d.lo.length === 0,
         rong: { icon: '✓', tieu_de: 'Chưa có lô nào', cau: 'Chọn tệp ở khối ① rồi bấm Tải lên lô mới.' } });
  }

  /* ═══ ② NHẬN DIỆN ═══════════════════════════════════════════════════════ */
  function _doi_ho(pad, lo_id, tep_id, ho, nut) {
    nut.disabled = true;
    FLS.ghi('/lo/' + lo_id + '/tep/' + tep_id + '/ho', { ho_goi_y: ho === '' ? null : ho }).then(function () { mo_lo(lo_id); }, function (e) {
      nut.disabled = false;
      pad.querySelectorAll('[data-loi]').forEach(x => x.remove());
      _loi(pad, e);
    });
  }

  function _ve_nhan_dien(o, d) {
    const pad = _khoi(o, 'nhan-dien', '② Nhận diện — máy đọc từng tệp');
    const goc = d.tep.filter(t => t.vai === 'goc');
    if (!goc.length) { _ghi(pad, 'Lô chưa có tệp nào. Tải tệp ở khối ①.', 'note warn'); return; }
    const hang = goc.map(function (t) {
      const n = t.nhan;
      const chu_chon = t.ho_goi_y ? TEN_HO[t.ho_goi_y] || t.ho_goi_y : DE_MAY_DOAN;
      const doi = _c('span', 'lo-doi-ho-vung');
      const sel = _o_chon_ho('lo-doi-ho-chon', 'Đổi họ của tệp ' + t.ten, t.ho_goi_y || '');
      doi.appendChild(sel);
      doi.appendChild(document.createTextNode(' '));
      const nd = _nut('Đổi họ', 'lo-doi-ho', function () { _doi_ho(pad, d.lo_id, t.tep_id, sel.value, nd); });
      doi.appendChild(nd);
      const lai = _nut('Đề xuất lại', 'lo-de-xuat-lai', function () { _hanh_dong(pad, d.lo_id, '/de-xuat', lai); });
      lai.disabled = !(n && n.ket === 'KHUON_MOI') || (d.trang_thai === 'CHO_DE_XUAT' && !d.qua_han);
      if (lai.disabled) lai.title = 'Chỉ tệp khuôn mới mới đề xuất lại được. Tệp khuôn đã duyệt: từ chối bản ở khối ③ trước.';
      doi.appendChild(lai);
      if (!n) return [t.ten, '—', chu_chon, '—', '—', doi, t.kich_thuoc + ' byte'];
      const luat = (n.luat || []).map(m => m + (LUAT[m] ? ' — ' + LUAT[m] : '')).join(' · ');
      return [t.ten, TEN_HO[n.ho] || _x(n.ho), chu_chon, _chip(LOP_KET[n.ket] || 'crit', TEN_KET[n.ket] || _x(n.ket)),
              luat || '—', doi, t.kich_thuoc + ' byte'];
    });
    pad.appendChild(_bang(['Tệp', 'Họ máy thấy', 'Họ chủ chọn', 'Kết cục nhận', 'Luật', 'Đổi họ · đề xuất lại', 'Cỡ'], hang,
                          (tr, i) => { tr.dataset.tep = String(goc[i].tep_id); tr.dataset.ket = (goc[i].nhan || {}).ket || ''; }));
    const dem = {};
    goc.forEach(t => { const k = (t.nhan || {}).ket || '?'; dem[k] = (dem[k] || 0) + 1; });
    _ghi(pad, goc.length + ' tệp gốc: ' + Object.keys(dem).map(k => (TEN_KET[k] || k) + ' ' + dem[k]).join(' · ') + '.');
  }

  /* ═══ ③ DUYỆT ÁNH XẠ ════════════════════════════════════════════════════ */
  function _ve_sigma(o, dc) {
    const sg = dc.sigma;
    if (!sg || !Object.keys(sg).length) {
      _ghi(o, 'Máy chưa trả tổng gốc và tổng chuẩn hoá cho bản này.', 'note warn');
      return;
    }
    /* Hai dạng: hàm làn A THẬT trả phẳng `{no_mong, co_mong, no_ri, co_ri}` (đo 02/12) — ghép `X_mong` ↔ `X_ri`; dạng
       `{khoá: {goc, ri}}` vẫn nhận. Khoá lẻ hiện một mình. */
    const da = {};
    const hang = [];
    Object.keys(sg).forEach(function (k) {
      if (da[k]) return;
      const v = sg[k];
      const m = /^(.*)_(mong|ri)$/.exec(k);
      if (m) {
        const cap = m[1] + (m[2] === 'mong' ? '_ri' : '_mong');
        if (sg[cap] !== undefined) {
          da[k] = da[cap] = true;
          hang.push([m[1], _x(sg[m[1] + '_mong']), _x(sg[m[1] + '_ri'])]);
          return;
        }
      }
      if (v && typeof v === 'object' && !Array.isArray(v)) {
        hang.push([k, _x(v.goc), _x(v.ri !== undefined ? v.ri : v.chuan_hoa)]);
        return;
      }
      hang.push([k, _x(v), '—']);
    });
    o.appendChild(_bang(['Tổng', 'Từ tệp gốc', 'Sau chuẩn hoá'], hang));
    _ghi(o, 'Số dòng gốc ' + _x(dc.so_dong_goc) + ' · số dòng chuẩn hoá ' + _x(dc.so_dong_ri) +
         ' · dòng rỗng ' + _x(dc.so_dong_rong) + '. Các tổng là chuỗi do máy chủ tính; màn chỉ hiện.');
  }

  function _duyet(lo_id, ax, nut, vung) {
    nut.disabled = true;
    FLS.ghi('/lo/' + lo_id + '/anh-xa/' + ax.van_tay + '/duyet', { ban: ax.ban }).then(function () {
      mo_lo(lo_id);
    }, function (e) {
      nut.disabled = false;
      vung.querySelectorAll('[data-loi]').forEach(x => x.remove());
      _loi(vung, e);
    });
  }

  /* Dòng gốc KHÔNG vào RI (A1-06 dòng bỏ · A1-07 ngoài kỳ): máy chủ trả SỐ ĐẾM + tổng, màn chỉ hiện. */
  function _ve_dong_loai(o, dc) {
    const bo = dc.dong_bo, ngoai = dc.ngoai_ky;
    const co = (bo && bo.so_dong) || (ngoai && ngoai.so_dong);
    if (!co) return;
    const n = _c('div', 'note');
    n.dataset.khoi = 'dong-loai';
    n.appendChild(_c('b', null, 'Dòng gốc không vào RI của kỳ (chỉ báo, không chặn):'));
    const ul = _c('ul');
    const tong = x => 'Nợ ' + _x(x.sigma && x.sigma.no) + ' · Có ' + _x(x.sigma && x.sigma.co);
    if (bo && bo.so_dong) ul.appendChild(_c('li', null, bo.so_dong + ' dòng không có ngày (dòng bỏ) — ' + tong(bo)));
    if (ngoai && ngoai.so_dong) ul.appendChild(_c('li', null, ngoai.so_dong + ' dòng ngoài kỳ của lô — ' + tong(ngoai)));
    n.appendChild(ul);
    o.appendChild(n);
  }

  function _tu_choi(lo_id, ax, nut, vung) {
    HT.mo('Từ chối bản ánh xạ này?',
      '<p>Khuôn <b>' + TP.chu(ax.van_tay.slice(0, 12)) + '</b> sẽ về trạng thái <b>khuôn mới</b>: tệp cùng khuôn không còn được chuẩn hoá '
      + 'bằng bản này, và lô không chạy được cho tới khi có bản mới được duyệt.</p>'
      + '<p>Bản cũ vẫn lưu trong kho (chỉ thêm, không xoá). Người từ chối lấy từ tài khoản đăng nhập.</p>',
      [['Thôi', null],
       ['Từ chối bản này', async function () {
          try {
            await FLS.ghi('/lo/' + lo_id + '/anh-xa/' + ax.van_tay + '/tu-choi', ax.ho ? { ho: ax.ho } : {});   // R1-01: bản khoá (họ, vân tay) ⇒ nói RÕ họ của bản
          } catch (e) {
            HT.loi_trong_hop(e);
            return false;
          }
          mo_lo(lo_id);
        }, { pri: true, danger: true }]]);
  }

  function _ve_mot_anh_xa(pad, d, ax) {
    const k = _c('div', 'stack lo-anh-xa');
    k.dataset.vanTay = ax.van_tay;
    k.style.borderTop = '1px solid var(--line)';
    k.style.paddingTop = '10px';
    const dau = _c('div');
    dau.appendChild(_chip(LOP_KET[ax.ket_nhan] || 'warn', TEN_KET[ax.ket_nhan] || _x(ax.ket_nhan)));
    dau.appendChild(document.createTextNode(' Tệp: ' + ax.ten_tep.join(', ') + ' · khuôn ' + ax.van_tay.slice(0, 12)));
    k.appendChild(dau);
    if (!ax.ban) {
      _ghi(k, 'Chưa có bản đề xuất ánh xạ cho khuôn này. Bấm Đề xuất ánh xạ ở khối ④ để máy soạn bản đầu.', 'note warn');
      pad.appendChild(k);
      return;
    }
    const b = ax.ban;
    const dc = ax.doi_chieu || { ket: 'DO', luat: ['Chưa đối chiếu'] };
    const ket = _c('div');
    ket.appendChild(_chip(dc.ket === 'XANH' ? 'ok' : 'crit', dc.ket === 'XANH' ? 'Đối chiếu XANH' : 'Đối chiếu ĐỎ'));
    ket.appendChild(document.createTextNode(' Bản ' + ax.phien_ban + ' · ' + _x(b.nguon_de_xuat) +
                                            ' · trạng thái ' + _x(ax.trang_thai)));
    k.appendChild(ket);
    const hang = (b.cot || []).map(function (c) {
      const ly = (b.ly_do || {})[c.ri];
      return [_x(c.goc !== undefined && c.goc !== null ? c.goc : (c.gia_tri !== undefined ? '(giá trị cố định) ' + c.gia_tri : '')),
              c.ri, c.phep + (c.thu_tu ? ' · ' + c.thu_tu : ''), _x(ly)];
    });
    k.appendChild(_bang(['Cột gốc', 'Cột RI', 'Phép', 'Lý do'], hang));
    const cot_dau = b.quy_tac_dau === 'SD-5' ? 'cột có dấu: ' + _x(b.cot_tien_co_dau)
      : 'cột Nợ gốc: ' + _x(b.cot_no) + ' · cột Có gốc: ' + _x(b.cot_co);
    const qt = _c('div', 'note');
    qt.dataset.khoi = 'quy-tac-dau';
    qt.appendChild(_c('b', null, 'Quy tắc dấu ' + _x(b.quy_tac_dau) + ': '));
    qt.appendChild(document.createTextNode((DAU_CHU[b.quy_tac_dau] || 'Quy tắc ngoài danh mục.') + ' (' + cot_dau + ')'));
    k.appendChild(qt);
    if ((b.bo || []).length) _ghi(k, 'Cột gốc bị bỏ: ' + b.bo.join(', ') + '.');
    _ve_sigma(k, dc);
    _ve_dong_loai(k, dc);
    if ((dc.canh_bao || []).length) {       /* R1-01: cảnh báo KHÔNG đỏ — hiện TRÊN nút Duyệt, ⛔ khoá nút */
      const w = _c('div', 'note warn');
      w.dataset.khoi = 'canh-bao';
      w.appendChild(_c('b', null, 'Ô số mơ hồ và cờ của máy — kiểm lại trước khi duyệt:'));
      const wl = _c('ul');
      dc.canh_bao.forEach(function (x) {
        wl.appendChild(_c('li', null, x.ma === 'W-SO-MO-HO'
          ? 'Cột ' + _x(x.cot) + ': ' + _x(x.so_o) + ' ô dạng 1.234 đang được coi là nghìn (' + x.ma + ').'
          : CO_A1[x.ma] ? _x(x.so_o) + ' ' + CO_A1[x.ma] + ' (cột ' + _x(x.cot) + ', ' + x.ma + ').'
          : _x(x.ma) + ' — cột ' + _x(x.cot) + ', ' + _x(x.so_o) + ' ô.'));
      });
      w.appendChild(wl);
      k.appendChild(w);
    }
    if (dc.ket !== 'XANH') {
      const n = _c('div', 'note crit');
      n.dataset.khoi = 'luat-do';
      n.setAttribute('role', 'alert');
      n.appendChild(_c('b', null, 'Đối chiếu ĐỎ — chưa duyệt được. Luật vướng:'));
      const ul = _c('ul');
      (dc.luat || []).forEach(m => ul.appendChild(_c('li', null, m + (LUAT[m] ? ' — ' + LUAT[m] : ''))));
      n.appendChild(ul);
      k.appendChild(n);
    }
    const da_duyet = ax.trang_thai === 'DA_DUYET';
    const nut = _nut(da_duyet ? 'Đã duyệt' : 'Duyệt ánh xạ này', 'pri lo-duyet', function () { _duyet(d.lo_id, ax, nut, k); });
    nut.disabled = da_duyet || dc.ket !== 'XANH';
    if (nut.disabled && !da_duyet) nut.title = 'Đối chiếu đang ĐỎ — Đề xuất ánh xạ lại hoặc đổi tệp trước khi duyệt';
    k.appendChild(nut);
    if (ax.trang_thai !== 'TU_CHOI') {
      k.appendChild(document.createTextNode(' '));
      const tc = _nut('Từ chối bản này', 'lo-tu-choi', function () { _tu_choi(d.lo_id, ax, tc, k); });
      k.appendChild(tc);
    }
    pad.appendChild(k);
  }

  function _ve_anh_xa(o, d) {
    const pad = _khoi(o, 'anh-xa', '③ Duyệt ánh xạ — cột gốc → cột RI');
    if (!d.anh_xa.length) {
      _ghi(pad, 'Không có tệp nào cần duyệt ánh xạ (mọi tệp đã đúng khuôn RI hoặc khuôn đã duyệt).');
      return;
    }
    d.anh_xa.forEach(ax => _ve_mot_anh_xa(pad, d, ax));
  }

  /* ═══ ④ CHẠY AGENT ══════════════════════════════════════════════════════ */
  function _hanh_dong(pad, lo_id, duong, nut, chu_xong) {
    nut.disabled = true;
    FLS.ghi('/lo/' + lo_id + duong, {}).then(function () { mo_lo(lo_id); }, function (e) {
      nut.disabled = false;
      pad.querySelectorAll('[data-loi]').forEach(x => x.remove());
      _loi(pad, e);
    });
  }

  function _ve_chay(o, d) {
    const pad = _khoi(o, 'chay', '④ Chạy agent');
    const goc = d.tep.filter(t => t.vai === 'goc');
    const chua = goc.filter(t => t.nhan && (t.nhan.ket === 'KHUON_MOI' || t.nhan.ket === 'DO'));
    const moi = goc.filter(t => t.nhan && t.nhan.ket === 'KHUON_MOI');
    const dang = DANG_CHAY.indexOf(d.trang_thai) >= 0 && !d.qua_han;     // R1-04: quá hạn ⇒ cho bấm lại
    const row = _c('div');
    row.style.display = 'flex';
    row.style.gap = '10px';
    row.style.flexWrap = 'wrap';
    const dx = _nut('Đề xuất ánh xạ', 'lo-de-xuat', function () { _hanh_dong(pad, d.lo_id, '/de-xuat', dx); });
    dx.disabled = !moi.length || (d.trang_thai === 'CHO_DE_XUAT' && !d.qua_han);
    const ch = _nut('Chạy lô', 'pri lo-chay', function () { _hanh_dong(pad, d.lo_id, '/chay', ch); });
    ch.disabled = !goc.length || chua.length > 0 || dang;
    row.appendChild(dx);
    row.appendChild(ch);
    const gd = _nut('Xem giao dịch của lô', 'lo-xem-giao-dich', function () {
      if (typeof GD !== 'undefined') GD.chon(d.lo_id);
      if (typeof UD !== 'undefined') UD.mo('man-gd');
    });
    row.appendChild(gd);
    pad.appendChild(row);
    if (d.qua_han) _ghi(pad, 'Quá hạn — bấm lại. Lô nằm ở "' + (TEN_TT[d.trang_thai] || d.trang_thai) + '" ' + _x(d.tuoi_phut) +
      ' phút, vượt hạn ' + _x(d.han_phut) + ' phút; tiến trình có thể đã dừng.', 'note warn').dataset.khoi = 'qua-han';
    else if (!goc.length) _ghi(pad, 'Lô chưa có tệp — chưa chạy được.', 'note warn');
    else if (chua.length) _ghi(pad, 'Còn ' + chua.length + '/' + goc.length + ' tệp chưa nhận được: ' +
                                    chua.map(t => t.ten).join(', ') + '. Duyệt ánh xạ ở khối ③ trước.', 'note warn');
    else if (dang) _ghi(pad, 'Lô đang ở trạng thái "' + (TEN_TT[d.trang_thai] || d.trang_thai) + '" — chờ xong rồi mới chạy lại.');
    else _ghi(pad, 'Mọi tệp đã nhận. Bấm Chạy lô để máy chuẩn hoá về RI, chạy engine và bốn agent.');
    _ghi(pad, 'Đề xuất ánh xạ: máy soạn bản ánh xạ cho các tệp khuôn mới, chỉ dựa trên tên cột và không gửi giá trị tiền.');
  }

  /* ═══ ⑤ TIẾN ĐỘ ═════════════════════════════════════════════════════════ */
  function _ve_tien_do(o, d) {
    const pad = _khoi(o, 'tien-do', '⑤ Tiến độ');
    pad.parentNode.dataset.trangThai = d.trang_thai || '';
    const tt = _c('div', 'lo-trang-thai');
    tt.appendChild(_chip(LOP_TT[d.trang_thai] || 'lock', TEN_TT[d.trang_thai] || _x(d.trang_thai)));
    if (d.trang_thai === 'LOI') tt.appendChild(document.createTextNode(' Hỏng ở bước: ' + _x(d.buoc_loi)));
    pad.appendChild(tt);
    const sk = d.su_kien.slice().reverse();
    pad.appendChild(_bang(['Lúc (UTC)', 'Sự kiện', 'Người', 'Chi tiết'], sk.map(function (s) {
      const ct = s.chi_tiet ? Object.keys(s.chi_tiet).map(k => k + '=' + String(s.chi_tiet[k]).slice(0, 60)).join(' · ') : '';
      return [String(s.luc || '').replace('T', ' ').slice(0, 19), TEN_TT[s.loai] || s.loai, s.actor, ct || '—'];
    }), (tr, i) => { tr.dataset.loai = sk[i].loai; }));
    if (DANG_CHAY.indexOf(d.trang_thai) >= 0 && !d.qua_han)
      _ghi(pad, 'Màn tự làm mới ' + (CAU_HINH.lam_moi_ms / 1000) + ' giây một lần khi lô đang chờ hoặc chạy.');
  }

  /* ═══ ⑥ ĐẦU RA ══════════════════════════════════════════════════════════ */
  function _ve_dau_ra(o, d) {
    const pad = _khoi(o, 'dau-ra', '⑥ Đầu ra — tải về');
    const ra = d.tep.filter(t => t.vai === 'ra');
    if (!ra.length) {
      _ghi(pad, d.trang_thai === 'XONG' ? 'Lô báo xong nhưng chưa có tệp đầu ra nào — báo người dựng hệ.'
        : 'Chưa có đầu ra. Tệp ITL_ADJUST, NGUON, CCR và BAO_CAO hiện ở đây sau khi chạy xong.',
        d.trang_thai === 'XONG' ? 'note crit' : 'muted');
      return;
    }
    const thu_tu = t => { const i = TEN_RA.findIndex(x => t.ten.indexOf(x) === 0); return i < 0 ? 99 : i; };
    ra.sort((a, b) => thu_tu(a) - thu_tu(b) || a.tep_id - b.tep_id);
    const l = _c('div', 'stack');
    ra.forEach(function (t) {
      const dong = _c('div', 'lo-ra');
      const a = _c('a', 'lo-tai-ve', 'Tải ' + t.ten);
      a.href = '#tep-' + t.tep_id;
      a.dataset.tep = String(t.tep_id);
      a.onclick = function (e) {
        e.preventDefault();
        FLS.tai('/lo/' + d.lo_id + '/tep/' + t.tep_id).then(r => _luu_blob(r.blob, t.ten), function (er) {
          dong.querySelectorAll('[data-loi]').forEach(x => x.remove());
          _loi(dong, er);
        });
      };
      dong.appendChild(a);
      dong.appendChild(_c('span', 'muted mono', ' ' + t.kich_thuoc + ' byte · ' + String(t.sha256).slice(0, 12)));
      l.appendChild(dong);
    });
    pad.appendChild(l);
  }

  /* ═══ vẽ chi tiết lô + tự làm mới ═══════════════════════════════════════ */
  function _ve_ct(d, _meta, o) {
    const dau = _c('div', 'muted');
    dau.dataset.khoi = 'dau-lo';
    dau.textContent = 'Lô ' + d.lo_id + ' · kỳ ' + d.ky + ' · tạo bởi ' + d.actor;
    o.appendChild(dau);
    _ve_nhan_dien(o, d);
    _ve_anh_xa(o, d);
    _ve_chay(o, d);
    _ve_tien_do(o, d);
    _ve_dau_ra(o, d);
    const them = _goc && _goc.querySelector('.lo-tai-them');
    if (them) them.disabled = false;
  }

  function _hen_lam_moi(lo_id, trang_thai, lan) {
    _dung_hen();
    if (DANG_CHAY.indexOf(trang_thai) < 0) return;      // (quá hạn ⇒ `mo_lo` KHÔNG gọi hàm này: DỪNG làm mới — R1-04)
    _hen = setTimeout(async function () {
      if (lan !== _lan || lo_id !== _lo_id) return;
      let d;
      try { d = (await FLS.doc('/lo/' + lo_id, { nhe: '1' })).data; } catch (e) { _hen_lam_moi(lo_id, trang_thai, lan); return; }
      if (lan !== _lan || lo_id !== _lo_id) return;
      if (d.qua_han || d.trang_thai !== trang_thai || d.su_kien.length !== (_ct.querySelectorAll('[data-khoi="tien-do"] tr[data-loai]').length)) {
        mo_lo(lo_id);                         // đổi trạng thái hoặc có sự kiện mới ⇒ vẽ lại ĐỦ (nhận diện, đầu ra…)
      } else {
        _hen_lam_moi(lo_id, trang_thai, lan);
      }
    }, CAU_HINH.lam_moi_ms);
  }

  function mo_lo(lo_id) {
    _lo_id = lo_id;
    _dung_hen();
    const lan = ++_lan;
    if (_goc) _goc.querySelectorAll('#lo-ds tr[data-lo]').forEach(
      tr => tr.setAttribute('aria-current', tr.dataset.lo === String(lo_id) ? 'true' : 'false'));
    return TT.chay(_ct, () => FLS.doc('/lo/' + lo_id), function (d, m, o) {
      _ve_ct(d, m, o);
    }, { so_dong: 6, la_rong: d => !d, con_hieu_luc: () => lan === _lan }).then(function (kq) {
      if (kq && kq.data && lan === _lan && !kq.data.qua_han) _hen_lam_moi(lo_id, kq.data.trang_thai, lan);
      return kq;
    });
  }

  function ve(o) {
    _goc = o;
    _dung_hen();
    _lo_id = null;
    _lan++;
    o.textContent = '';
    const tai = _c('div', 'stack');
    _ve_khoi_tai(tai);
    o.appendChild(tai);
    const ds = _c('div', 'stack');
    ds.id = 'lo-ds';
    o.appendChild(ds);
    _ct = _c('div', 'stack');
    _ct.id = 'lo-ct';
    o.appendChild(_ct);
    _ds_lo();
    return null;
  }

  return { ve, mo: mo_lo, cau_hinh: CAU_HINH, LUAT: LUAT };
})();
