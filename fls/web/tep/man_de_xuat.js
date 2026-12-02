/* ═══════════════════════════════════════════════════════════════════════
   man_de_xuat.js — màn **Duyệt đề xuất** của Agent 3 (`WO-449` làn 4A3 · A3-05 · mã màn: BA đăng ký).

   ⭐ Rules v2 §5 A3-05: người Nhận · Sửa · Bỏ TỪNG ô hoặc theo lô; mỗi quyết định là MỘT bản ghi chỉ-thêm (ca học, R3.6).
     ① Chọn lô     — các lô gần đây (`GET /lo`); lô nào Agent 3 đã chạy thì có tệp đề xuất (`GET /lo/{id}/de-xuat-a3`)
     ② Lọc         — theo khối · nguồn (rule · mô hình · trống) · "có đề xuất / ô trống / tất cả" · chỉ ô chưa quyết
     ③ Duyệt       — mỗi ô: Ngày · Diễn giải · khối · giá trị đề xuất · nguồn · độ tin · lý do · quyết định; nút Nhận · Sửa · Bỏ
     ④ Theo lô     — Nhận cả trang · Bỏ cả trang (chỉ ô chưa quyết; Nhận chỉ ô có đề xuất)

   ⛔⛔ Năm luật của màn:
     · Nhận lấy giá trị của TỆP đề xuất ở máy chủ — màn ⛔ gửi giá trị cho Nhận (chỉ Sửa mới gửi `gia_tri_cuoi`).
     · ⛔ gửi `actor` — người quyết là TÀI KHOẢN phiên, cửa lấy từ thẻ (Q1).
     · Ô TRỐNG (chờ người) ⛔ có gì để Nhận: nút Nhận khoá, Sửa để gõ giá trị.
     · Lỗi qua `goi_cua.js` (chữ tiếng Việt); ⛔ tự dịch mã. Mẫu số rỗng nói thẳng: lọc ra 0 ô ⇒ nói là 0 ô, ⛔ im lặng.
     · Màn ⛔ tính tiền: Nợ/Có hiện CHUỖI do máy chủ trả. Màu chỉ qua lớp `chip`/`note`; ký hiệu theo luật ký hiệu màn hình.
   ═══════════════════════════════════════════════════════════════════════ */
'use strict';

const DXA3 = (function () {

  const KICH_THUOC = 100;
  const TEN_KHOI = {
    hd: 'HD (Budget Code)', pay_type: 'Loại giao dịch', cdt1: 'CDT1', svc_start: 'Ngày dịch vụ bắt đầu',
    svc_end: 'Ngày dịch vụ kết thúc', id_payee: 'Mã đối tác', invoice: 'Hóa đơn', ghep_pm: 'Ghép lệnh chi (PM)',
    plt_nhom: 'Nhóm PLT', plt_vendor: 'Vendor PLT', h1000_loai: 'Loại lương H1000'
  };
  const TEN_NGUON = { RULE: 'Rule', MODEL: 'Mô hình', TRONG: 'Trống — chờ người' };
  const TEN_QUYET = { NHAN: 'Đã nhận', SUA: 'Đã sửa', BO: 'Đã bỏ' };
  const LOP_QUYET = { NHAN: 'ok', SUA: 'info', BO: 'lock' };
  const LOP_TIN = { CAO: 'ok', TB: 'warn', THAP: 'crit' };
  const TEN_TIN = { CAO: 'Tin cao', TB: 'Tin vừa', THAP: 'Tin thấp' };

  let _goc = null;
  let _vung = null;
  let _tom = null;
  let _lo_id = null;
  let _trang = 0;
  let _lan = 0;               // mã lượt tải — lượt cũ về muộn ⛔ ghi đè lượt mới
  let _dong_hien = [];        // các ô đang hiện (cho "cả trang")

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

  function _nut(chu, lop, hanh_dong) {
    const b = _c('button', 'b ' + lop, chu);
    b.type = 'button';
    b.onclick = hanh_dong;
    return b;
  }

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

  function _chon(lop, nhan, lua_chon) {
    const e = _c('select', lop);
    e.setAttribute('aria-label', nhan);
    lua_chon.forEach(function (x) {
      const o = _c('option', null, x[1]);
      o.value = x[0];
      e.appendChild(o);
    });
    return e;
  }

  /* ═══ ② bộ lọc → chuỗi truy vấn ═══ */
  function _truy_van() {
    const q = ['kich_thuoc=' + KICH_THUOC, 'trang=' + _trang];
    const khoi = _goc.querySelector('.dx-khoi').value;
    const nguon = _goc.querySelector('.dx-nguon').value;
    const loc = _goc.querySelector('.dx-loc').value;
    if (khoi) q.push('khoi=' + encodeURIComponent(khoi));
    if (nguon) q.push('nguon=' + encodeURIComponent(nguon));
    if (loc) q.push('loc=' + encodeURIComponent(loc));
    if (_goc.querySelector('.dx-chua-quyet').checked) q.push('chua_quyet=1');
    return q.join('&');
  }

  /* ═══ ④ gửi quyết định ═══ */
  function _gui(ds, vung_loi) {
    vung_loi.querySelectorAll('[data-loi]').forEach(x => x.remove());
    return FLS.ghi('/lo/' + _lo_id + '/quyet-a3', { quyet: ds }).then(function () {
      return ve_ds();
    }, function (e) {
      _loi(vung_loi, e);
    });
  }

  function _mot(d, quyet, gia_tri_cuoi) {
    const x = { khoa_ghep: d.khoa_ghep, khoi: d.khoi, quyet: quyet };
    if (quyet === 'SUA') x.gia_tri_cuoi = gia_tri_cuoi;
    return x;
  }

  function _o_quyet(d) {
    const o = _c('td', 'dx-quyet');
    if (!d.quyet) { o.appendChild(_c('span', 'muted', 'Chưa quyết')); return o; }
    o.appendChild(_chip(LOP_QUYET[d.quyet.quyet] || 'lock', TEN_QUYET[d.quyet.quyet] || _x(d.quyet.quyet)));
    if (d.quyet.gia_tri_cuoi) o.appendChild(_c('div', 'mono', d.quyet.gia_tri_cuoi));
    o.appendChild(_c('div', 'muted', _x(d.quyet.actor)));
    return o;
  }

  function _o_viec(d, tr) {
    const o = _c('td', 'dx-viec');
    const loi = _c('div', 'stack');
    const nhan = _nut('Nhận', 'pri dx-nhan', function () { nhan.disabled = true; _gui([_mot(d, 'NHAN')], loi); });
    nhan.disabled = !d.gia_tri;
    nhan.title = d.gia_tri ? 'Nhận giá trị đề xuất' : 'Ô đang trống, không có gì để nhận — bấm Sửa để gõ giá trị';
    const bo = _nut('Bỏ', 'dx-bo', function () { bo.disabled = true; _gui([_mot(d, 'BO')], loi); });
    const sua = _nut('Sửa', 'dx-sua', function () { _mo_sua(d, o, loi); });
    o.appendChild(nhan);
    o.appendChild(sua);
    o.appendChild(bo);
    o.appendChild(loi);
    return o;
  }

  function _mo_sua(d, o, loi) {
    if (o.querySelector('.dx-sua-hop')) return;
    const hop = _c('div', 'dx-sua-hop');
    const e = _c('input', 'dx-sua-gia-tri');
    e.type = 'text';
    e.maxLength = 120;
    e.value = d.gia_tri || '';
    e.setAttribute('aria-label', 'Giá trị cuối của ô');
    const luu = _nut('Lưu sửa', 'pri dx-luu-sua', function () {
      const v = e.value.trim();
      if (!v) { loi.querySelectorAll('[data-loi]').forEach(x => x.remove()); _loi(loi, { cau: 'Chưa gõ giá trị.' }); return; }
      luu.disabled = true;
      _gui([_mot(d, 'SUA', v)], loi);
    });
    const thoi = _nut('Thôi', 'dx-thoi', function () { hop.remove(); });
    hop.appendChild(e);
    hop.appendChild(luu);
    hop.appendChild(thoi);
    o.insertBefore(hop, loi);
    e.focus();
  }

  function _hang(d) {
    const tr = document.createElement('tr');
    tr.dataset.khoaGhep = d.khoa_ghep;
    tr.dataset.khoi = d.khoi;
    tr.dataset.quyet = d.quyet ? d.quyet.quyet : '';
    tr.appendChild(_c('td', 'mono', _x(d.ngay)));
    tr.appendChild(_c('td', 'dx-dien-giai', _x(d.dien_giai)));
    tr.appendChild(_c('td', null, TEN_KHOI[d.khoi] || d.khoi));
    const o_gt = _c('td', 'mono dx-gia-tri', d.gia_tri === '' ? '(trống)' : d.gia_tri);
    if (d.ghi_final === '1') o_gt.appendChild(_chip('ok', 'Đã ghi Final', 'Rule đã duyệt đã ghi ô này'));
    tr.appendChild(o_gt);
    const o_ng = _c('td');
    o_ng.appendChild(_c('div', null, TEN_NGUON[String(d.nguon).split(':')[0]] || d.nguon));
    if (d.ma_luat) o_ng.appendChild(_c('div', 'muted mono', d.ma_luat));
    tr.appendChild(o_ng);
    const o_tin = _c('td');
    if (d.do_tin) o_tin.appendChild(_chip(LOP_TIN[d.do_tin] || 'lock', TEN_TIN[d.do_tin] || d.do_tin));
    tr.appendChild(o_tin);
    tr.appendChild(_c('td', 'muted', _x(d.ly_do)));
    tr.appendChild(_o_quyet(d));
    tr.appendChild(_o_viec(d, tr));
    return tr;
  }

  function _bang(ds) {
    const t = TP.bang(['Ngày', 'Diễn giải', 'Khối', 'Đề xuất', 'Nguồn', 'Độ tin', 'Lý do', 'Quyết định', 'Việc']
      .map(h => ({ chu: h })));
    ds.forEach(d => t.than.appendChild(_hang(d)));
    const kn = TP.el('div', 'ngang');
    kn.appendChild(t.bang);
    return kn;
  }

  function _tom_tat(d) {
    const m = d.dem;
    const khoi = Object.keys(m.theo_khoi).map(k => (TEN_KHOI[k] || k) + ' ' + m.theo_khoi[k]).join(' · ');
    return 'Lô ' + d.lo_id + ' · kỳ ' + d.ky + ' · ' + m.tong_o + ' ô: ' + m.co_de_xuat + ' có đề xuất, ' + m.trong +
      ' trống chờ người · ' + m.da_quyet + ' đã quyết · ' + m.ghi_final + ' đã ghi Final bằng rule đã duyệt · ' + khoi + '.' +
      (d.ngu_canh ? '' : ' Lô chưa có tệp L1 nên thiếu cột Ngày và Diễn giải.');
  }

  function _theo_lo(d, vung) {
    const cho = _c('div', 'dx-theo-lo');
    cho.style.display = 'flex';
    cho.style.gap = '10px';
    cho.style.alignItems = 'center';
    const loi = _c('div', 'stack');
    const chua = _dong_hien.filter(x => !x.quyet);
    const co_gia_tri = chua.filter(x => x.gia_tri);
    const nhan = _nut('Nhận cả trang', 'pri dx-nhan-het', function () {
      nhan.disabled = true;
      _gui(co_gia_tri.map(x => _mot(x, 'NHAN')), loi);
    });
    nhan.disabled = !co_gia_tri.length;
    nhan.title = co_gia_tri.length ? 'Nhận ' + co_gia_tri.length + ' ô có đề xuất, chưa quyết, đang hiện' : 'Trang này không có ô nào có đề xuất mà chưa quyết';
    const bo = _nut('Bỏ cả trang', 'dx-bo-het', function () {
      bo.disabled = true;
      _gui(chua.map(x => _mot(x, 'BO')), loi);
    });
    bo.disabled = !chua.length;
    bo.title = chua.length ? 'Bỏ ' + chua.length + ' ô chưa quyết đang hiện' : 'Trang này không có ô nào chưa quyết';
    const truoc = _nut('Trang trước', 'dx-truoc', function () { _trang = Math.max(0, _trang - 1); ve_ds(); });
    truoc.disabled = d.trang <= 0;
    const sau = _nut('Trang sau', 'dx-sau', function () { _trang += 1; ve_ds(); });
    sau.disabled = (d.trang + 1) * d.kich_thuoc >= d.so_dong_loc;
    cho.appendChild(nhan);
    cho.appendChild(bo);
    cho.appendChild(truoc);
    cho.appendChild(sau);
    cho.appendChild(_c('span', 'muted dx-trang', 'Trang ' + (d.trang + 1) + ' · ' + d.so_dong_loc + ' ô khớp bộ lọc'));
    vung.appendChild(cho);
    vung.appendChild(loi);
  }

  function ve_ds() {
    if (_lo_id === null) return Promise.resolve(null);
    const lan = ++_lan;
    return TT.chay(_vung, () => FLS.doc('/lo/' + _lo_id + '/de-xuat-a3?' + _truy_van()), function (d, _m, vung) {
      _dong_hien = d.dong;
      _tom.textContent = _tom_tat(d);
      _theo_lo(d, vung);
      vung.appendChild(_bang(d.dong));
    }, { so_dong: 4, con_hieu_luc: () => lan === _lan,
         la_rong: d => !d || !d.dong || d.dong.length === 0,
         rong: { icon: '✓', tieu_de: 'Không có ô nào khớp bộ lọc', cau: 'Đổi bộ lọc, hoặc chọn lô khác.' } });
  }

  /* ═══ ① chọn lô ═══ */
  function _mo_lo() {
    const s = _goc.querySelector('.dx-lo');
    _lo_id = s.value ? Number(s.value) : null;
    _trang = 0;
    if (_lo_id === null) { _vung.textContent = ''; _tom.textContent = ''; return Promise.resolve(null); }
    return ve_ds();
  }

  function _ds_lo() {
    const s = _goc.querySelector('.dx-lo');
    return FLS.doc('/lo').then(function (r) {
      s.textContent = '';
      const o0 = _c('option', null, r.data.lo.length ? 'Chọn lô' : 'Chưa có lô nào');
      o0.value = '';
      s.appendChild(o0);
      r.data.lo.forEach(function (l) {
        const o = _c('option', null, 'Lô ' + l.lo_id + ' · kỳ ' + l.ky + ' · ' + _x(l.trang_thai));
        o.value = String(l.lo_id);
        s.appendChild(o);
      });
    }, function (e) { _loi(_goc.querySelector('.dx-loi-lo'), e); });
  }

  function ve(goc) {
    _goc = goc;
    goc.textContent = '';
    const dong = _c('div', 'dx-loc-hang');
    dong.style.display = 'flex';
    dong.style.gap = '10px';
    dong.style.flexWrap = 'wrap';
    dong.style.alignItems = 'center';
    dong.appendChild(_chon('dx-lo', 'Chọn lô', [['', 'Đang tải danh sách lô']]));
    dong.appendChild(_chon('dx-khoi', 'Lọc theo khối', [['', 'Mọi khối']].concat(
      Object.keys(TEN_KHOI).map(k => [k, TEN_KHOI[k]]))));
    dong.appendChild(_chon('dx-nguon', 'Lọc theo nguồn', [['', 'Mọi nguồn']].concat(
      Object.keys(TEN_NGUON).map(k => [k, TEN_NGUON[k]]))));
    dong.appendChild(_chon('dx-loc', 'Lọc theo có đề xuất hay trống', [
      ['co_de_xuat', 'Ô có đề xuất'], ['trong', 'Ô trống, chờ người'], ['tat_ca', 'Tất cả ô']]));
    const hop = _c('label', 'dx-chua-quyet-nhan');
    const ck = _c('input', 'dx-chua-quyet');
    ck.type = 'checkbox';
    hop.appendChild(ck);
    hop.appendChild(document.createTextNode(' Chỉ ô chưa quyết'));
    dong.appendChild(hop);
    dong.appendChild(_nut('Mở đề xuất', 'pri dx-mo', function () { _mo_lo(); }));
    goc.appendChild(dong);
    goc.appendChild(_c('div', 'stack dx-loi-lo'));
    goc.appendChild(_c('div', 'muted',
      'Nhận lấy đúng giá trị Agent 3 đề xuất; Sửa cho gõ giá trị khác; Bỏ là không dùng đề xuất. ' +
      'Mỗi quyết định được ghi thêm kèm tên tài khoản đang đăng nhập, không ghi đè bản cũ.'));
    _tom = _c('div', 'muted dx-tom');
    goc.appendChild(_tom);
    _vung = _c('div', 'stack dx-ds');
    goc.appendChild(_vung);
    return _ds_lo();
  }

  return { ve: ve, ve_ds: ve_ds };
})();
