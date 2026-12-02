/* ═══════════════════════════════════════════════════════════════════════
   man_luat.js — màn **Duyệt rule** của Agent 3 (`WO-449` làn 4A3 · A3-06 · mã màn: BA đăng ký).

   ⭐ Rules v2 §5 A3-06 · D3: người duyệt TỪNG rule. Mỗi hàng là một rule `ĐIỀU KIỆN ⇒ NHÃN` đã khai thác từ lịch sử (`WO-443`):
     · lọc theo khối và trạng thái; cột số đo HỌC · GIỮ · THÊM dạng `khớp/hỗ trợ` (số DÒNG GIAO DỊCH, ⛔ số tiền);
     · nút **Duyệt rule** CHỈ mở cho rule đủ điều kiện: khớp 100% ở HỌC (từ `nguong.hoc` dòng) VÀ 100% ở GIỮ (từ `nguong.giu` dòng) — hai số do máy chủ trả ở `GET /luat`, ⛔ gõ ở đây. Máy chủ tính lại điều
       kiện từ số đo (`du_dieu_kien`), màn chỉ khoá nút — ⛔ tin nhãn `ket` của công cụ khai thác;
     · giá trị băm hiện `h:…` (mã băm 10 ký tự), kèm LOẠI đặc trưng. ⛔ Màn không giải mã được và không cần.

   ⛔⛔ Bốn luật của màn:
     · ⛔ gửi `actor` — người duyệt là TÀI KHOẢN phiên, cửa lấy từ thẻ (Q1). Thân gửi đi luôn là `{}`.
     · Lỗi qua `goi_cua.js` (chữ tiếng Việt); ⛔ tự dịch mã.
     · Mẫu số rỗng nói thẳng: lọc ra 0 rule ⇒ "Không có rule nào khớp bộ lọc", ⛔ im lặng.
     · Màu chỉ qua lớp `chip ok|warn|crit|info` / `note` (token ở `tokens.css`) — ⛔ hex gõ tay; ký hiệu theo luật ký hiệu màn hình.
   ═══════════════════════════════════════════════════════════════════════ */
'use strict';

const LUAT = (function () {

  const TEN_TT = { DE_XUAT: 'Đề xuất', DA_DUYET: 'Đã duyệt', TU_CHOI: 'Từ chối' };
  const LOP_TT = { DE_XUAT: 'warn', DA_DUYET: 'ok', TU_CHOI: 'crit' };
  const TEN_KET = { DU_DIEU_KIEN: 'Đủ điều kiện', CHUA_KIEM_DUOC: 'Chưa kiểm được', TRUOT: 'Trượt' };
  const LOP_KET = { DU_DIEU_KIEN: 'ok', CHUA_KIEM_DUOC: 'warn', TRUOT: 'crit' };
  const TEN_KHOI = {
    hd: 'HD (Budget Code)', pay_type: 'Loại giao dịch', cdt1: 'CDT1', svc_start: 'Ngày dịch vụ bắt đầu',
    svc_end: 'Ngày dịch vụ kết thúc', id_payee: 'Mã đối tác', invoice: 'Hóa đơn', plt: 'PLT (nhóm · vendor)',
    h1000: 'H1000 (loại lương)'
  };
  const TEN_DAC_TRUNG = {
    tk: 'Tài khoản', tien_te: 'Tiền tệ', chieu: 'Chiều', source_loai: 'Loại nguồn', token: 'Từ khoá', tok: 'Từ khoá',
    tu: 'Từ khoá', dang_so: 'Dạng số', dang: 'Dạng số', ngay: 'Ngày trong tháng', ngay_trong_thang: 'Ngày trong tháng',
    nhom_plt: 'Nhóm PLT', vendor: 'Vendor'
  };

  let _goc = null;
  let _vung = null;
  let _lan = 0;               // mã lượt tải — lượt cũ về muộn ⛔ ghi đè lượt mới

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

  function _so_do(khop, ho_tro, ten_tap) {
    const o = _c('span', null, khop + '/' + ho_tro);
    o.title = ten_tap + ': ' + khop + ' dòng khớp trên ' + ho_tro + ' dòng giao dịch';
    return o;
  }

  function _giu(r) {
    if (r.ho_tro_giu === 0) {
      const o = _c('span', 'muted', '0/0');
      o.title = 'Tập GIỮ chưa có dòng nào — chưa kiểm được, chưa coi là đạt';
      return o;
    }
    return _so_do(r.khop_giu, r.ho_tro_giu, 'Tập GIỮ');
  }

  /* Điều kiện: LOẠI đặc trưng + giá trị. Giá trị băm hiện `h:…` kèm chip "băm" — màn ⛔ giải mã. */
  function _dieu_kien(r) {
    const o = _c('div', 'stack luat-dk');
    r.dieu_kien.forEach(function (d) {
      const dong = _c('div', 'luat-dk-dong');
      dong.appendChild(_c('span', 'muted', (TEN_DAC_TRUNG[d.dac_trung] || d.dac_trung) + ' '));
      dong.appendChild(_c('span', 'mono', d.gia_tri));
      if (d.ma_hoa) dong.appendChild(_chip('lock', 'băm', 'Mã băm 10 ký tự: chữ gốc không lưu ở đây'));
      o.appendChild(dong);
    });
    return o;
  }

  let _nguong = null;     // {hoc, giu} — máy chủ trả ở GET /luat (hằng hợp đồng); chưa tải xong thì ghi chú nói không số
  let _ghi_chu = null;

  function _ve_ghi_chu_nguong() {
    if (!_ghi_chu) return;
    const so = _nguong
      ? ' (từ ' + _nguong.hoc + ' dòng) và 100% ở tập GIỮ (từ ' + _nguong.giu + ' dòng). '
      : ' và 100% ở tập GIỮ, mỗi tập đủ số dòng tối thiểu. ';
    _ghi_chu.textContent = 'Nút Duyệt rule chỉ mở khi rule khớp 100% ở tập HỌC' + so +
      'Số đo là số dòng giao dịch, không phải số tiền. Người duyệt lấy từ tài khoản đang đăng nhập.';
  }

  function _ly_do_khoa(r) {
    if (r.trang_thai === 'DA_DUYET') return 'Rule đã duyệt.';
    if (r.du_dieu_kien) return 'Khớp 100% ở HỌC và ở GIỮ — duyệt được.';
    if (r.ho_tro_giu === 0) return 'Chưa kiểm được: tập GIỮ chưa có dòng nào.';
    if (_nguong && r.ho_tro_hoc < _nguong.hoc) return 'Tập HỌC mới có ' + r.ho_tro_hoc + ' dòng, cần từ ' + _nguong.hoc + ' dòng.';
    return 'Chưa khớp 100% ở HỌC hoặc ở GIỮ.';
  }

  function _doi_trang_thai(r, buoc, nut, vung_hang) {
    nut.disabled = true;
    FLS.ghi('/luat/' + encodeURIComponent(r.ma) + '/' + buoc, {}).then(function () {
      ve_ds();
    }, function (e) {
      nut.disabled = false;
      vung_hang.querySelectorAll('[data-loi]').forEach(x => x.remove());
      _loi(vung_hang, e);
    });
  }

  function _hang(r) {
    const tr = document.createElement('tr');
    tr.dataset.ma = r.ma;
    tr.dataset.trangThai = r.trang_thai;
    tr.dataset.duDieuKien = r.du_dieu_kien ? '1' : '0';
    const o_ma = _c('td');
    o_ma.appendChild(_c('div', 'mono', r.ma));
    if (r.ly_do_ha) o_ma.appendChild(_c('div', 'muted', 'Đã hạ: ' + r.ly_do_ha));
    tr.appendChild(o_ma);
    tr.appendChild(_c('td', null, TEN_KHOI[r.khoi] || r.khoi));
    tr.appendChild(_c('td', 'mono', r.nhan));
    const o_dk = _c('td');
    o_dk.appendChild(_dieu_kien(r));
    tr.appendChild(o_dk);
    const o_hoc = _c('td');
    o_hoc.appendChild(_so_do(r.khop_hoc, r.ho_tro_hoc, 'Tập HỌC'));
    tr.appendChild(o_hoc);
    const o_giu = _c('td');
    o_giu.appendChild(_giu(r));
    tr.appendChild(o_giu);
    const o_them = _c('td');
    o_them.appendChild(_so_do(r.khop_them, r.ho_tro_them, 'Tập THÊM'));
    tr.appendChild(o_them);
    const o_kq = _c('td');
    o_kq.appendChild(_chip(LOP_KET[r.ket] || 'lock', TEN_KET[r.ket] || _x(r.ket)));
    tr.appendChild(o_kq);
    const o_tt = _c('td');
    o_tt.appendChild(_chip(LOP_TT[r.trang_thai] || 'lock', TEN_TT[r.trang_thai] || _x(r.trang_thai)));
    if (r.nguoi_duyet) o_tt.appendChild(_c('div', 'muted', r.nguoi_duyet));
    tr.appendChild(o_tt);
    const o_viec = _c('td');
    const duyet = _nut('Duyệt rule', 'pri luat-duyet', function () { _doi_trang_thai(r, 'duyet', duyet, o_viec); });
    duyet.disabled = !r.du_dieu_kien || r.trang_thai === 'DA_DUYET';
    duyet.title = _ly_do_khoa(r);
    const tu_choi = _nut('Từ chối rule', 'luat-tu-choi', function () { _doi_trang_thai(r, 'tu-choi', tu_choi, o_viec); });
    tu_choi.disabled = r.trang_thai === 'TU_CHOI';
    tu_choi.title = r.trang_thai === 'DA_DUYET' ? 'Thu hồi rule đã duyệt' : 'Từ chối rule này';
    o_viec.appendChild(duyet);
    o_viec.appendChild(tu_choi);
    tr.appendChild(o_viec);
    return tr;
  }

  function _bang(ds) {
    const t = TP.bang(['Mã rule', 'Khối', 'Nhãn', 'Điều kiện', 'HỌC', 'GIỮ', 'THÊM', 'Kết quả đo', 'Trạng thái', 'Việc']
      .map(h => ({ chu: h })));
    ds.forEach(r => t.than.appendChild(_hang(r)));
    const kn = TP.el('div', 'ngang');
    kn.appendChild(t.bang);
    return kn;
  }

  function _loc_hien_tai() {
    return {
      khoi: _goc.querySelector('.luat-khoi').value,
      trang_thai: _goc.querySelector('.luat-trang-thai').value,
      chi_du: _goc.querySelector('.luat-chi-du').checked
    };
  }

  function ve_ds() {
    const loc = _loc_hien_tai();
    const q = [];
    if (loc.khoi) q.push('khoi=' + encodeURIComponent(loc.khoi));
    if (loc.trang_thai) q.push('trang_thai=' + encodeURIComponent(loc.trang_thai));
    const lan = ++_lan;
    return TT.chay(_vung, () => FLS.doc('/luat' + (q.length ? '?' + q.join('&') : '')), function (d, _m, vung) {
      const ds = loc.chi_du ? d.luat.filter(r => r.du_dieu_kien) : d.luat;
      const dem = d.dem;
      _nguong = d.nguong;
      _ve_ghi_chu_nguong();
      const tt = Object.keys(dem.theo_trang_thai).map(k => (TEN_TT[k] || k) + ' ' + dem.theo_trang_thai[k]).join(' · ');
      const tom = _c('div', 'muted luat-tom',
        dem.tong + ' rule · ' + dem.du_dieu_kien + ' đủ điều kiện duyệt · ' + tt +
        (loc.chi_du ? ' · đang hiện ' + ds.length + ' rule đủ điều kiện' : ''));
      vung.appendChild(tom);
      if (!ds.length) {
        vung.appendChild(_c('div', 'note warn', 'Không có rule nào khớp bộ lọc. Đổi khối hoặc trạng thái rồi lọc lại.'));
        return;
      }
      vung.appendChild(_bang(ds));
    }, { so_dong: 4, con_hieu_luc: () => lan === _lan,
         la_rong: d => !d || !d.luat || d.luat.length === 0,
         rong: { icon: '✓', tieu_de: 'Chưa có rule nào trong kho', cau: 'Nạp rule bằng tools/nap_luat_kt.py rồi mở lại màn này.' } });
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

  function ve(goc) {
    _goc = goc;
    goc.textContent = '';
    const dong = _c('div', 'luat-loc');
    dong.style.display = 'flex';
    dong.style.gap = '10px';
    dong.style.flexWrap = 'wrap';
    dong.style.alignItems = 'center';
    dong.appendChild(_chon('luat-khoi', 'Lọc theo khối', [['', 'Mọi khối']].concat(
      Object.keys(TEN_KHOI).map(k => [k, TEN_KHOI[k]]))));
    dong.appendChild(_chon('luat-trang-thai', 'Lọc theo trạng thái', [['', 'Mọi trạng thái']].concat(
      Object.keys(TEN_TT).map(k => [k, TEN_TT[k]]))));
    const hop = _c('label', 'luat-chi-du-nhan');
    const ck = _c('input', 'luat-chi-du');
    ck.type = 'checkbox';
    hop.appendChild(ck);
    hop.appendChild(document.createTextNode(' Chỉ rule đủ điều kiện duyệt'));
    dong.appendChild(hop);
    dong.appendChild(_nut('Lọc rule', 'pri luat-loc-nut', function () { ve_ds(); }));
    goc.appendChild(dong);
    _ghi_chu = _c('div', 'muted luat-ghi-chu');
    goc.appendChild(_ghi_chu);
    _ve_ghi_chu_nguong();
    _vung = _c('div', 'stack luat-ds');
    goc.appendChild(_vung);
    return ve_ds();
  }

  return { ve: ve, ve_ds: ve_ds };
})();
