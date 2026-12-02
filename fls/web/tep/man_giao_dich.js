/* ═══════════════════════════════════════════════════════════════════════
   man_giao_dich.js — màn **Giao dịch** của lô (4A1 · A1-13 · WO-449 · mã màn: BA đăng ký).

   Một lưới CHỈ ĐỌC mọi dòng RI của lô (mọi họ): `GET /lo/{lo_id}/giao-dich`. 11 cột cố định: bảy cột lõi (ngày · số chứng từ ·
   diễn giải · tiền tệ · PS Nợ · PS Có · tài khoản) + Họ + Tệp + Dòng gốc + Trạng thái.
   Tính năng: tiêu đề cố định khi cuộn · lọc và sắp từng cột · ô tìm chung · số kiểu kế toán · phím ← → ↑ ↓ di chuyển ô,
   Enter mở/đóng khung chi tiết dòng · bấm chip Họ / Trạng thái để lọc nhanh.

   Luật của màn:
     · Màn ⛔ tính tiền: tổng theo tiền tệ là CHUỖI do máy chủ trả; việc sắp xếp so sánh số bằng CHUỖI chữ số (không dùng số thực).
     · Màn ⛔ gửi gì lên máy chủ — chỉ GET. Chỉ đọc: không ô nhập dữ liệu giao dịch.
     · Mẫu số rỗng nói thẳng: lô 0 tệp ⇒ "Lô chưa có dòng giao dịch nào"; tệp máy không nhận được hiện TÊN tệp.
     · Lô lớn: lưới nạp thêm khi cuộn (mỗi lượt `LUOT_VE` dòng) nên mọi dòng đều tới được; máy chủ cắt ở 20.000 dòng và NÓI RÕ.
     · Màu chỉ qua lớp `chip ok|warn|crit` và `num`/`neg` (token ở `tokens.css`).
   ═══════════════════════════════════════════════════════════════════════ */
'use strict';

const GD = (function () {

  const LUOT_VE = 300;           // số dòng vẽ mỗi lượt (cuộn gần đáy thì vẽ thêm)
  const CAU_HINH = { luot_ve: LUOT_VE };
  const COT_SO = ['PS Nợ', 'PS Có'];
  const TEN_TT = {
    OK: 'Bình thường', MA_TK_RONG: 'Mã TK rỗng', VA_CHAM: 'Va chạm khoá', FT_LECH: 'Số CT lệch ngày',
    TIEN_AM: 'Không có tiền dương', REF_RONG: 'Số tham chiếu rỗng'
  };
  const TEN_HO = { bank: 'Sao kê ngân hàng', cash: 'Sổ quỹ tiền mặt', p100: 'Lệnh chi PM', pe: 'Đề nghị chi PE', pi: 'Hoá đơn PI',
                   h1000: 'H1000 lương', plt: 'PLT' };

  let _goc = null;               // vỏ màn
  let _vung = null;              // vùng kết quả
  let _d = null;                 // dữ liệu lưới của máy chủ
  let _lo_id = null;
  let _loc = {};                 // {chỉ số cột: chữ lọc}
  let _tim = '';
  let _sap = { cot: -1, chieu: 1 };
  let _hang = [];                // dòng đã lọc + sắp (chỉ mục vào _d.dong)
  let _ve_den = 0;               // đã vẽ tới dòng thứ mấy của _hang
  let _o = { r: 0, c: 0 };       // ô đang chọn
  let _thanh = null;             // phần tử tbody
  let _lan = 0;

  function _c(the_gi, lop, chu) {
    const e = document.createElement(the_gi);
    if (lop) e.className = lop;
    if (chu !== undefined && chu !== null) e.textContent = String(chu);
    return e;
  }

  function _x(v) { return (v === null || v === undefined || v === '') ? '—' : String(v); }

  function _nut(chu, lop, hanh_dong) {
    const b = _c('button', 'b ' + lop, chu);
    b.type = 'button';
    b.onclick = hanh_dong;
    return b;
  }

  /* So sánh hai số thập phân dạng CHUỖI (có thể âm) mà ⛔ dùng số thực: so dấu, rồi phần nguyên (độ dài rồi chữ), rồi phần lẻ. */
  function _so_sanh_so(a, b) {
    const t = function (s) {
      const m = /^(-?)(\d+)(?:\.(\d+))?$/.exec(String(s || '').trim());
      return m ? { am: m[1] === '-', n: m[2].replace(/^0+(?=\d)/, ''), l: m[3] || '' } : null;
    };
    const x = t(a), y = t(b);
    if (!x && !y) return 0;
    if (!x) return -1;                       // ô rỗng xếp trước
    if (!y) return 1;
    const zx = /^0*$/.test(x.n + x.l), zy = /^0*$/.test(y.n + y.l);
    const sx = zx ? 0 : (x.am ? -1 : 1), sy = zy ? 0 : (y.am ? -1 : 1);
    if (sx !== sy) return sx < sy ? -1 : 1;
    let k = 0;
    if (x.n.length !== y.n.length) k = x.n.length < y.n.length ? -1 : 1;
    else if (x.n !== y.n) k = x.n < y.n ? -1 : 1;
    else {
      const w = Math.max(x.l.length, y.l.length);
      const lx = x.l.padEnd(w, '0'), ly = y.l.padEnd(w, '0');
      k = lx === ly ? 0 : (lx < ly ? -1 : 1);
    }
    return sx < 0 ? -k : k;
  }

  /* Chuỗi để LỌC/TÌM của một ô: cột Họ và Trạng thái khớp cả MÃ lẫn NHÃN tiếng Việt (người dùng gõ nhãn họ đọc trên màn). */
  function _chuoi_loc(r, c) {
    const v = String(r[c]);
    const ten = _d.cot[c];
    if (ten === 'Họ') return (v + ' ' + (TEN_HO[v] || '')).toLocaleLowerCase('vi');
    if (ten === 'Trạng thái') return (v + ' ' + v.split(' · ').map(m => TEN_TT[m] || '').join(' ')).toLocaleLowerCase('vi');
    return v.toLocaleLowerCase('vi');
  }

  function _chon_hang() {
    const loc = Object.keys(_loc).filter(k => _loc[k] !== '').map(k => [Number(k), _loc[k].toLocaleLowerCase('vi')]);
    const tim = _tim.trim().toLocaleLowerCase('vi');
    const ra = [];
    for (let i = 0; i < _d.dong.length; i++) {
      const r = _d.dong[i];
      let ok = true;
      for (const [c, t] of loc) if (_chuoi_loc(r, c).indexOf(t) < 0) { ok = false; break; }
      if (ok && tim) {
        ok = false;
        for (let c = 0; c < r.length; c++) if (_chuoi_loc(r, c).indexOf(tim) >= 0) { ok = true; break; }
      }
      if (ok) ra.push(i);
    }
    if (_sap.cot >= 0) {
      const c = _sap.cot;
      const la_so = COT_SO.indexOf(_d.cot[c]) >= 0 || _d.cot[c] === 'Dòng gốc';
      ra.sort(function (a, b) {
        const x = _d.dong[a][c], y = _d.dong[b][c];
        if (x === '' || y === '') return x === y ? a - b : (x === '' ? 1 : -1);        // ô rỗng xếp CUỐI, bất kể chiều sắp
        const k = la_so ? _so_sanh_so(x, y) : String(x).localeCompare(String(y), 'vi');
        return (k || a - b) * _sap.chieu;
      });
    }
    _hang = ra;
  }

  function _chip_tt(ma) {
    return ma.split(' · ').map(function (m) {
      const s = _c('span', 'chip ' + (m === 'OK' ? 'ok' : (m === 'TIEN_AM' || m === 'FT_LECH' ? 'crit' : 'warn')), TEN_TT[m] || m);
      s.dataset.tt = m;
      return s;
    });
  }

  function _ve_o(td, r, c) {
    const v = r[c];
    const ten = _d.cot[c];
    if (ten === 'Trạng thái') { _chip_tt(v).forEach((s, i) => { if (i) td.appendChild(document.createTextNode(' ')); td.appendChild(s); }); return; }
    if (COT_SO.indexOf(ten) >= 0) {
      td.className = 'num';
      if (v === '') { td.textContent = '—'; return; }
      td.textContent = TP.tien(v, r[_d.cot.indexOf('Đơn vị tiền tệ')]);
      if (v.charAt(0) === '-') td.classList.add('neg');
      return;
    }
    if (ten === 'Dòng gốc') td.className = 'num';
    if (ten === 'Họ') { td.textContent = TEN_HO[v] || v; td.dataset.ho = v; return; }
    td.textContent = _x(v);
  }

  function _ve_them() {
    const tb = _thanh;
    const den = Math.min(_hang.length, _ve_den + CAU_HINH.luot_ve);
    for (let k = _ve_den; k < den; k++) {
      const r = _d.dong[_hang[k]];
      const tr = document.createElement('tr');
      tr.dataset.k = String(k);
      for (let c = 0; c < r.length; c++) {
        const td = document.createElement('td');
        td.setAttribute('role', 'gridcell');
        td.tabIndex = -1;
        td.dataset.r = String(k);
        td.dataset.c = String(c);
        _ve_o(td, r, c);
        tr.appendChild(td);
      }
      tb.appendChild(tr);
    }
    _ve_den = den;
  }

  function _chon_o(r, c, lay_net) {
    const nho = _thanh.querySelector('td[aria-selected="true"]');
    if (nho) { nho.setAttribute('aria-selected', 'false'); nho.tabIndex = -1; }
    while (r >= _ve_den && _ve_den < _hang.length) _ve_them();
    r = Math.max(0, Math.min(r, _hang.length - 1));
    c = Math.max(0, Math.min(c, _d.cot.length - 1));
    _o = { r: r, c: c };
    const td = _thanh.querySelector('td[data-r="' + r + '"][data-c="' + c + '"]');
    if (td) {
      td.setAttribute('aria-selected', 'true');
      td.tabIndex = 0;
      if (lay_net) td.focus();
      if (td.scrollIntoView) td.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    }
  }

  function _chi_tiet() {
    let o = _vung.querySelector('[data-khoi="chi-tiet-dong"]');
    if (o) { o.remove(); return; }
    if (!_hang.length) return;
    const r = _d.dong[_hang[_o.r]];
    o = _c('div', 'note');
    o.dataset.khoi = 'chi-tiet-dong';
    o.appendChild(_c('b', null, 'Chi tiết dòng ' + (_o.r + 1) + ' (chỉ đọc)'));
    const ul = _c('ul');
    _d.cot.forEach((t, i) => ul.appendChild(_c('li', null, t + ': ' + (i === _d.cot.indexOf('Họ') ? (TEN_HO[r[i]] || r[i]) : _x(r[i])))));
    o.appendChild(ul);
    _vung.querySelector('.gd-luoi').after(o);
  }

  function _phim(e) {
    const t = e.target;
    if (!t || !t.dataset || t.dataset.r === undefined) return;
    const k = { ArrowLeft: [0, -1], ArrowRight: [0, 1], ArrowUp: [-1, 0], ArrowDown: [1, 0] }[e.key];
    if (k) { e.preventDefault(); _chon_o(_o.r + k[0], _o.c + k[1], true); return; }
    if (e.key === 'Enter') { e.preventDefault(); _chi_tiet(); }
  }

  function _ve_thanh_than() {
    _thanh.textContent = '';
    _ve_den = 0;
    _chon_hang();
    _ve_them();
    const dem = _vung.querySelector('.gd-dem');
    if (dem) dem.textContent = 'Hiện ' + _hang.length.toLocaleString('vi-VN') + ' / ' + _d.so_dong.toLocaleString('vi-VN') + ' dòng';
    if (_hang.length) _chon_o(Math.min(_o.r, _hang.length - 1), _o.c, false);
    const rong = _vung.querySelector('.gd-rong');
    if (rong) rong.style.display = _hang.length ? 'none' : '';
  }

  function _dat_sap(c) {
    _sap = _sap.cot === c ? { cot: c, chieu: -_sap.chieu } : { cot: c, chieu: 1 };
    _vung.querySelectorAll('th[data-c]').forEach(th => th.setAttribute('aria-sort',
      Number(th.dataset.c) === _sap.cot ? (_sap.chieu > 0 ? 'ascending' : 'descending') : 'none'));
    _ve_thanh_than();
  }

  function _xoa_loc() {
    _loc = {}; _tim = ''; _sap = { cot: -1, chieu: 1 };
    _vung.querySelectorAll('.gd-loc').forEach(i => { i.value = ''; });
    const t = _vung.querySelector('.gd-tim'); if (t) t.value = '';
    _vung.querySelectorAll('th[data-c]').forEach(th => th.setAttribute('aria-sort', 'none'));
    _ve_thanh_than();
  }

  function _loc_nhanh(c, gia_tri) {
    _loc[c] = gia_tri;
    const i = _vung.querySelector('.gd-loc[data-c="' + c + '"]');
    if (i) i.value = gia_tri;
    _ve_thanh_than();
  }

  function _ve_tom_tat(o) {
    const d = _d;
    const tom = _c('div', 'stack gd-tom');
    const l1 = _c('div');
    l1.dataset.khoi = 'tom-tat';
    l1.appendChild(_c('span', 'muted', 'Lô ' + d.lo_id + ' · kỳ ' + d.ky + ' · ' + d.so_tep_goc + ' tệp gốc · ' +
                                      d.so_dong_tong.toLocaleString('vi-VN') + ' dòng giao dịch  '));
    Object.keys(d.dem_theo_ho).forEach(function (h) {
      const ch = _c('button', 'chip info gd-chip-ho', (TEN_HO[h] || h) + ' ' + d.dem_theo_ho[h].toLocaleString('vi-VN'));
      ch.type = 'button';
      ch.dataset.ho = h;
      ch.onclick = () => _loc_nhanh(_d.cot.indexOf('Họ'), h);
      l1.appendChild(ch);
      l1.appendChild(document.createTextNode(' '));
    });
    tom.appendChild(l1);
    const l2 = _c('div');
    Object.keys(d.dem_theo_trang_thai).forEach(function (m) {
      const ch = _c('button', 'chip ' + (m === 'OK' ? 'ok' : (m === 'TIEN_AM' || m === 'FT_LECH' ? 'crit' : 'warn')) + ' gd-chip-tt',
                    (TEN_TT[m] || m) + ' ' + d.dem_theo_trang_thai[m].toLocaleString('vi-VN'));
      ch.type = 'button';
      ch.dataset.tt = m;
      ch.onclick = () => _loc_nhanh(_d.cot.indexOf('Trạng thái'), m);
      l2.appendChild(ch);
      l2.appendChild(document.createTextNode(' '));
    });
    tom.appendChild(l2);
    // R1-05: Σ KHOÁ THEO (họ, tiền tệ) — ⛔ cộng chéo: H1000 ≡ bank lương (đối chiếu, ⛔ cộng vào bank) · bank (112) ≠ cash (111)
    const NHAN_TONG = { bank: 'Sao kê ngân hàng (sổ 112)', cash: 'Sổ quỹ tiền mặt (sổ 111)', h1000: 'H1000 lương (đối chiếu, không cộng vào bank)' };
    const hos = Object.keys(d.tong_theo_ho);
    hos.forEach(function (h) {
      const l3 = _c('div', 'muted gd-tong');
      l3.dataset.khoi = 'tong-tien-te';
      l3.dataset.ho = h;
      const te = d.tong_theo_ho[h];
      l3.textContent = 'Tổng ' + (NHAN_TONG[h] || TEN_HO[h] || h) + ': ' + Object.keys(te).map(k => k + ' · Nợ ' + TP.tien(te[k].no, k) +
                                                                                 ' · Có ' + TP.tien(te[k].co, k)).join('   |   ');
      tom.appendChild(l3);
    });
    if (d.bi_cat) {
      const n = _c('div', 'note warn');
      n.dataset.khoi = 'bi-cat';
      n.textContent = 'Lưới chỉ hiện ' + d.so_dong.toLocaleString('vi-VN') + ' trên ' + d.so_dong_tong.toLocaleString('vi-VN') +
        ' dòng (trần của máy chủ). Tổng tiền ở trên tính trên MỌI dòng.';
      tom.appendChild(n);
    }
    if (d.tep_do.length) {
      const n = _c('div', 'note crit');
      n.dataset.khoi = 'tep-do';
      n.appendChild(_c('b', null, 'Có ' + d.tep_do.length + ' tệp máy chưa đưa được về RI nên chưa vào lưới: '));
      n.appendChild(document.createTextNode(d.tep_do.join(', ') + '. Duyệt ánh xạ hoặc sửa tệp ở màn Lô tệp gốc.'));
      tom.appendChild(n);
    }
    o.appendChild(tom);
  }

  function _ve_luoi(o) {
    const d = _d;
    _ve_tom_tat(o);
    const cong = _c('div', 'gd-cong');
    cong.style.display = 'flex';
    cong.style.gap = '10px';
    cong.style.alignItems = 'center';
    const tim = _c('input', 'gd-tim');
    tim.type = 'search';
    tim.placeholder = 'Tìm trong mọi cột';
    tim.setAttribute('aria-label', 'Tìm trong mọi cột của lưới');
    tim.oninput = function () { _tim = tim.value; _ve_thanh_than(); };
    cong.appendChild(tim);
    cong.appendChild(_nut('Xoá bộ lọc', 'gd-xoa-loc', _xoa_loc));
    cong.appendChild(_c('span', 'muted gd-dem', ''));
    o.appendChild(cong);
    const khung = _c('div', 'ngang gd-luoi');
    khung.style.maxHeight = '62vh';
    khung.style.overflow = 'auto';
    const t = TP.bang(d.cot.map(function (h, i) { return { chu: h, lop: COT_SO.indexOf(h) >= 0 ? 'num' : '' }; }));
    t.bang.setAttribute('role', 'grid');
    t.bang.setAttribute('aria-readonly', 'true');
    const ths = t.bang.querySelectorAll('thead th');
    ths.forEach(function (th, i) {
      th.dataset.c = String(i);
      th.setAttribute('aria-sort', 'none');
      th.style.cursor = 'pointer';
      th.title = 'Bấm để sắp xếp';
      th.onclick = () => _dat_sap(i);
    });
    const tr_loc = document.createElement('tr');
    tr_loc.className = 'gd-hang-loc';
    d.cot.forEach(function (h, i) {
      const th = document.createElement('th');
      const inp = _c('input', 'gd-loc');
      inp.type = 'text';
      inp.dataset.c = String(i);
      inp.setAttribute('aria-label', 'Lọc cột ' + h);
      inp.size = 8;
      inp.oninput = function () { _loc[i] = inp.value; _ve_thanh_than(); };
      th.appendChild(inp);
      tr_loc.appendChild(th);
    });
    t.bang.querySelector('thead').appendChild(tr_loc);
    _thanh = t.than;
    t.bang.addEventListener('keydown', _phim);
    t.bang.addEventListener('click', function (e) {
      const td = e.target.closest ? e.target.closest('td[data-r]') : null;
      if (td) _chon_o(Number(td.dataset.r), Number(td.dataset.c), true);
    });
    khung.addEventListener('scroll', function () {
      if (khung.scrollTop + khung.clientHeight >= khung.scrollHeight - 80 && _ve_den < _hang.length) _ve_them();
    });
    khung.appendChild(t.bang);
    o.appendChild(khung);
    o.appendChild(_c('div', 'muted gd-rong', 'Không dòng nào khớp bộ lọc hiện tại.'));
    _vung.querySelector('.gd-rong').style.display = 'none';
    _ve_thanh_than();
  }

  function mo_lo(lo_id) {
    _lo_id = lo_id;
    const lan = ++_lan;
    _loc = {}; _tim = ''; _sap = { cot: -1, chieu: 1 }; _o = { r: 0, c: 0 };
    return TT.chay(_vung, () => FLS.doc('/lo/' + lo_id + '/giao-dich'), function (d, _m, o) {
      _d = d;
      if (!d.so_dong && !d.tep_do.length) {
        o.appendChild(_c('div', 'muted', 'Lô ' + d.lo_id + ' chưa có dòng giao dịch nào' +
          (d.so_tep_goc ? '' : ' (lô chưa có tệp gốc nào).')));
        return;
      }
      _ve_luoi(o);
    }, { so_dong: 8, la_rong: d => !d, con_hieu_luc: () => lan === _lan });
  }

  function _nap_ds(sel, vung_ds) {
    return TT.chay(vung_ds, () => FLS.doc('/lo'), function (d) {
      d.lo.forEach(function (l) {
        const op = _c('option', null, 'Lô ' + l.lo_id + ' · kỳ ' + l.ky + ' · ' + l.so_tep + ' tệp');
        op.value = String(l.lo_id);
        sel.appendChild(op);
      });
      if (_lo_id) sel.value = String(_lo_id);
    }, { so_dong: 1, la_rong: d => !d || !d.lo || !d.lo.length,
         rong: { icon: '✓', tieu_de: 'Chưa có lô nào', cau: 'Tải tệp ở màn Lô tệp gốc trước.' } });
  }

  function ve(o) {
    _goc = o;
    o.textContent = '';
    const dau = _c('div', 'gd-dau');
    dau.style.display = 'flex';
    dau.style.gap = '10px';
    dau.style.alignItems = 'center';
    const sel = _c('select', 'gd-chon-lo');
    sel.setAttribute('aria-label', 'Chọn lô để xem giao dịch');
    const mac = _c('option', null, 'Chọn lô…');
    mac.value = '';
    sel.appendChild(mac);
    dau.appendChild(sel);
    dau.appendChild(_nut('Mở lưới', 'pri gd-mo', function () { if (sel.value) mo_lo(Number(sel.value)); }));
    o.appendChild(dau);
    const vung_ds = _c('div', 'gd-ds-vung');
    o.appendChild(vung_ds);
    _vung = _c('div', 'stack gd-vung');
    o.appendChild(_vung);
    _nap_ds(sel, vung_ds).then(function () { if (_lo_id) mo_lo(_lo_id); });
    return null;
  }

  /* Cho màn Lô tệp gốc gọi: nhớ lô rồi chuyển tab; màn vẽ lưới ngay khi mở. */
  function chon(lo_id) {
    _lo_id = lo_id;
    if (_vung && _goc) {                                    // màn đã vẽ rồi ⇒ mở thẳng lô mới (chưa vẽ ⇒ `ve` tự mở sau khi nạp danh sách)
      const sel = _goc.querySelector('.gd-chon-lo');
      if (sel) sel.value = String(lo_id);
      mo_lo(lo_id);
    }
  }

  return { ve, mo: mo_lo, chon, cau_hinh: CAU_HINH, so_sanh_so: _so_sanh_so };
})();
