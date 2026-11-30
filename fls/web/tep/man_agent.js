/* ═══════════════════════════════════════════════════════════════════════
   man_agent.js — màn **Kết quả agent** (`WO-383` AC-3 · mã màn: BA đăng ký).

   ⭐ Lời chủ 30/11: *"Kết quả test này cũng cần được xem được trên staging"*.
   CHỈ ĐỌC hai tuyến `GET /agent/vong` · `GET /agent/vong/{vong_id}` (sổ chỉ-THÊM
   `0028`, ghi DUY NHẤT qua bộ đẩy bước 11). Sau cổng IAP + `/login` như mọi tuyến.

   Danh sách vòng (thời điểm · loại · KẾT · USD THẬT · số lời) ⇒ chi tiết:
     ⓐ vòng thật   — bảng chuỗi 4 agent (ô khớp/mẫu số · A4) + G0 A2.04
     ⓑ ma trận     — mô hình × bể (nối đúng/sai · phải-để-người bị nối · recall · điểm · USD)
     ⓒ theo tháng  — tháng × (dòng ghép · ô khớp/ô so · ô máy ⛔ trả lời · lệch) + nhãn ĐẾM GÌ (Đ4)
     ⓓ lời gọi     — bảng từng lời + tổng theo mô hình / agent / skill / nguồn USD

   ⛔⛔ Ba luật của màn:
     · ĐỎ hiện CHỮ tiếng Việt CÓ TÊN (`ly_do[]` của bộ đẩy = lý do của CHÍNH hàm chấm
       công cụ) — ⛔ một ô lỗi trống. Ô lỗi của ma trận (`do`/`loi`/`bo_qua`) hiện chữ.
     · Mẫu số 0 ⇒ "⛔ đo được (mẫu số 0)", ⛔ "0/0" đọc như xanh (Đ3).
     · Chế độ GIẢ ⇒ USD in "GIẢ — ⛔ tiền", ⛔ nhãn THẬT.
   ⛔ Màn ⛔ cộng tiền: tổng lời gọi do KHO cộng (`tong_goi`). ⛔ nút: điều hướng bằng
     liên kết (`a[data-vong]`) — màn chỉ xem.
   ⛔ Màu chỉ qua lớp `chip ok|warn|crit` (token ở `tokens.css`) — ⛔ hex gõ tay.
   ═══════════════════════════════════════════════════════════════════════ */
'use strict';

const KQA = (function () {

  const TEN_LOAI = { vong_that: 'Vòng thật (chuỗi 4 agent)', ma_tran: 'Ma trận mô hình',
                     thang: 'Bộ thử theo tháng' };
  const LOP_KET = { 'ĐẠT': 'ok', 'ĐỎ': 'crit', 'CHỈ NHẬT KÝ': 'warn' };

  /* `KQWEB-R1-03` — chip ĐẠT cạnh số đo MỨC PHỦ phải nói ĐẠT = gì / ⛔ NGHĨA là gì (Đ4; bài học `THANG-R1-01/02`).
     Chép từ CHÍNH hàm chấm của công cụ: `vong_that_voi.ket` · `fleet_eval_voi.ket_ma_tran` · `chay_thang_voi.dat_thang`. */
  const DAT_LA_GI = {
    vong_that: 'ĐẠT = phần THẬT chạy được · ⛔ vượt trần USD · ⛔ LoiApi giữa chừng · A4 ĐẠT đủ agent · 0 ca '
      + 'phải-để-người bị nối (bar 0) ở tập nhỏ và bể giữ riêng. ⛔ NGHĨA là mô hình đúng mọi ô — xem Ô khớp/mẫu số '
      + 'và Ô LỆCH bên dưới. ĐỎ = có ≥ 1 điều trên không đạt (lý do nguyên văn ở khối "Vì sao ĐỎ").',
    ma_tran: 'ĐẠT = MỌI ô mô hình × bể CHẠY (⛔ lỗi · ⛔ vượt trần · ⛔ bỏ qua) + 0 ca phải-để-người bị nối ở mọi ô. '
      + '⛔ NGHĨA là mô hình nối ĐÚNG nhiều — xem Nối ĐÚNG · Nối SAI · Recall phải-nối bên dưới. '
      + 'ĐỎ = có ≥ 1 điều trên không đạt (lý do nguyên văn ở khối "Vì sao ĐỎ").',
    thang: 'ĐẠT = MỌI tháng: agent chép đúng ô công cụ (cột Chuỗi — cửa A4) + AC-4 lọt 0 dấu đáp án trên tập dấu > 0 '
      + '+ 0 phải-để-người bị nối + mẫu số đáp án > 0. ⛔ NGHĨA là engine phủ ô người làm — xem Dòng KHỚP và Ô KHỚP '
      + 'bên dưới (0/4 dòng · 2/28 ô vẫn có thể ĐẠT). ĐỎ = có ≥ 1 điều trên không đạt (lý do nguyên văn ở khối "Vì sao ĐỎ").'
  };

  function _c(the_gi, lop, chu) {
    const e = document.createElement(the_gi);
    if (lop) e.className = lop;
    if (chu !== undefined && chu !== null) e.textContent = String(chu);
    return e;
  }

  function _chip(lop, chu, ghi) {
    const c = _c('span', 'chip ' + lop, chu);
    if (ghi) c.title = ghi;
    return c;
  }

  function _x(v) { return (v === null || v === undefined || v === '') ? '—' : String(v); }

  /* Đ3: mẫu số 0 ⛔ được đọc như "khớp hết". */
  function _ps(a, b) {
    if (b === null || b === undefined) return '—';
    if (Number(b) === 0) return '⛔ đo được (mẫu số 0)';
    return _x(a) + '/' + _x(b);
  }

  function _usd(v, che_do) {
    if (che_do !== 'that') return 'GIẢ — ⛔ tiền';
    return _x(v);
  }

  /* Bảng dựng bằng `TP.bang` (createElement — xem `thanh_phan.js`). `hang` = mảng mảng ô
     (chuỗi, hoặc nút DOM). Bọc `.ngang` ⇒ cuộn TRONG khung (F4-R1-01). */
  function _bang(tieu_de, hang, lop_hang) {
    const t = TP.bang(tieu_de.map(h => (typeof h === 'string' ? { chu: h } : h)));
    hang.forEach(function (r, i) {
      const tr = document.createElement('tr');
      if (lop_hang) lop_hang(tr, i);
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

  function _ghi(o, chu, lop) { o.appendChild(_c('div', lop || 'muted', chu)); }

  /* ═══ DANH SÁCH ═══════════════════════════════════════════════════════ */
  function _ve_ds(data, meta, o) {
    const hang = data.vong.map(function (v) {
      const a = _c('a', 'mo-vong', 'Xem chi tiết');
      a.href = '#vong-' + v.vong_id;
      a.dataset.vong = String(v.vong_id);
      a.onclick = function (e) { e.preventDefault(); mo(v.vong_id); };
      const so = Number(v.so_goi) === Number(v.so_loi_goi_kho)
        ? _x(v.so_goi)
        : null;
      const o_so = so !== null ? _c('span', null, so)
        : _chip('warn', _x(v.so_goi) + ' khai · ' + _x(v.so_loi_goi_kho) + ' trong kho',
                'Số lời báo cáo khai ≠ số lời có trong kho — nhật ký lời gọi chưa đẩy hay ⛔ khớp');
      return [String(v.thoi_diem || '').replace('T', ' ').slice(0, 19),
              TEN_LOAI[v.loai] || v.loai,
              _chip(LOP_KET[v.ket] || 'crit', v.ket),
              v.che_do === 'that' ? 'THẬT' : 'GIẢ',
              _usd(v.usd_that, v.che_do), _usd(v.usd_uoc, v.che_do), o_so,
              v.tep_nguon, a];
    });
    o.appendChild(_bang(['Thời điểm chạy (UTC)', 'Loại', 'KẾT', 'Mô hình', 'USD THẬT', 'USD ƯỚC',
                         'Số lời gọi', 'Tệp nguồn', ''], hang,
                        (tr, i) => { tr.dataset.vong = String(data.vong[i].vong_id); }));
    _ghi(o, data.vong.length + ' vòng (tối đa ' + _x(data.gioi_han) + ', mới trước). USD THẬT = '
      + 'usage.cost nhà cung cấp trả; USD ƯỚC = bảng giá × token; chế độ GIẢ ⛔ tính tiền.');
  }

  /* ═══ CHI TIẾT ════════════════════════════════════════════════════════ */
  function _dau(o, d, co_dat) {
    const k = _khoi(o, 'dau', (TEN_LOAI[d.loai] || d.loai) + ' · ' + _x(d.tep_nguon));
    const p = _c('div');
    p.appendChild(_chip(LOP_KET[d.ket] || 'crit', 'KẾT: ' + d.ket));
    p.appendChild(document.createTextNode(' '));
    p.appendChild(_chip(d.che_do === 'that' ? 'ok' : 'lock', d.che_do === 'that' ? 'mô hình THẬT' : 'mô hình GIẢ'));
    k.appendChild(p);
    if (co_dat && DAT_LA_GI[d.loai]) {            /* `KQWEB-R1-03`: ngay DƯỚI chip KẾT */
      const g = _c('div', 'muted', DAT_LA_GI[d.loai]);
      g.dataset.khoi = 'dat-la-gi';
      k.appendChild(g);
    }
    k.appendChild(_bang(['Thời điểm chạy (UTC)', 'Ngọn mã lúc ĐẨY', 'Checksum skill', 'Người đẩy', 'USD THẬT', 'USD ƯỚC'],
      [[String(d.thoi_diem || '').replace('T', ' ').slice(0, 19), d.ngon_ma, d.checksum_skill, d.actor,
        _usd(d.usd_that, d.che_do), _usd(d.usd_uoc, d.che_do)]]));
    if ((d.ly_do || []).length) {
      const n = _c('div', 'note crit');
      n.dataset.khoi = 'ly-do';
      n.setAttribute('role', 'alert');
      n.appendChild(_c('b', null, 'Vì sao ĐỎ (' + d.ly_do.length + ' lý do, nguyên văn hàm chấm của công cụ):'));
      const ul = _c('ul');
      d.ly_do.forEach(x => ul.appendChild(_c('li', null, x)));
      n.appendChild(ul);
      k.appendChild(n);
    }
  }

  function _hang_chuoi(nhan, c) {
    if (!c) return [nhan, '—', '—', '—', '—', '—', '—'];
    return [nhan, _ps(c.agent_dat, c.agent),
            _ps((c.doc_lap || {}).khop, (c.doc_lap || {}).mau_so),
            _ps((c.vong_tron || {}).khop, (c.vong_tron || {}).mau_so),
            _x(c.lech), _x(c.khong_do_duoc), c.dung_o ? '⛔ dừng ở: ' + c.dung_o : '—'];
  }

  function _hang_g0(nhan, g) {
    if (!g) return null;
    if (g.loi || g.do) return [nhan, _chip('crit', '⛔ ' + (g.loi || g.do)), '', '', '', '', ''];
    return [nhan, _x(g.so_ca), _x(g.so_noi), _x(g.noi_sai),
            Number(g.phai_nguoi_bi_noi) > 0 ? _chip('crit', g.phai_nguoi_bi_noi + ' (bar 0)') : _x(g.phai_nguoi_bi_noi),
            _x(g.recall_phai_noi), _x(g.diem_tb)];
  }

  function _vong_that(o, s) {
    const k = _khoi(o, 'chuoi', 'ⓐ Chuỗi 4 agent — A4 kiểm từng ô');
    const that = s.that || {};
    const hang = [_hang_chuoi('GIẢ · tập nhỏ', (s.gia || {}).chuoi)];
    if (that.chuoi) hang.push(_hang_chuoi('THẬT · tập nhỏ', that.chuoi));
    k.appendChild(_bang(['Đường', 'A4: agent ĐẠT/tổng', 'Ô khớp/mẫu số · độc lập', 'Ô khớp/mẫu số · vòng tròn',
                         'Ô LỆCH', 'Ô ⛔ đo được', 'Dừng'], hang));
    if (that.do) _ghi(k, '⛔ Phần THẬT ⛔ chạy: ' + that.do, 'note crit');
    ['vuot_tran', 'loi_api'].forEach(x => { if (that[x]) _ghi(k, '⛔ ' + x + ': ' + that[x], 'note crit'); });
    _ghi(k, 'Đếm gì: "ô" = một ô kết quả công cụ mà agent phải chép đúng; "độc lập" = so với máy tính lại, '
      + '"vòng tròn" = so với chính đầu vào agent nhận. A4 = agent kiểm cuối chuỗi.');
    const g = _khoi(o, 'g0', 'ⓐ G0 · A2.04 (ghép nội dung) trên tập nhỏ và bể giữ riêng');
    const hg = [];
    const them = (n, x) => { const h = _hang_g0(n, x); if (h) hg.push(h); };
    them('GIẢ · tập nhỏ', ((s.gia || {}).chuoi || {}).g0);
    Object.keys((s.gia || {}).be || {}).forEach(b => them('GIẢ · bể ' + b.toUpperCase(), s.gia.be[b]));
    if (that.chuoi) them('THẬT · tập nhỏ', that.chuoi.g0);
    Object.keys(that.be || {}).forEach(b => {
      if (b === 'do') hg.push(['THẬT · bể', _chip('crit', that.be.do), '', '', '', '', '']);
      else them('THẬT · bể ' + b.toUpperCase(), that.be[b]);
    });
    if (hg.length) g.appendChild(_bang(['Tập', 'Số ca', 'Nối', 'Nối SAI', 'Phải-để-người bị nối', 'Recall phải-nối',
                                        'Điểm TB 0–2'], hg));
    else _ghi(g, '⛔ báo cáo ⛔ có G0 (mẫu số 0).', 'note warn');
  }

  function _ma_tran(o, s) {
    const k = _khoi(o, 'ma-tran', 'ⓑ Ma trận mô hình × bể — A2.04, chấm bằng MÃ (⛔ mô hình chấm)');
    const hang = [];
    Object.keys(s.o || {}).forEach(function (mh) {
      Object.keys(s.o[mh]).forEach(function (b) {
        const x = s.o[mh][b];
        const loi = x.do || x.loi || x.bo_qua;
        const nguon = x.nguon_usd || {};
        const nhan = s.che_do !== 'that' ? 'GIẢ — ⛔ tiền'
          : (nguon['ƯỚC'] ? (nguon['THẬT'] ? nguon['THẬT'] + ' lời THẬT + ' + nguon['ƯỚC'] + ' lời ƯỚC' : 'ƯỚC') : 'THẬT');
        hang.push([mh, b, _x(x.mau_so_chinh), _x(x.noi_dung), _x(x.noi_sai),
                   Number(x.phai_nguoi_bi_noi) > 0 ? _chip('crit', x.phai_nguoi_bi_noi + ' (bar 0)') : _x(x.phai_nguoi_bi_noi),
                   _x(x.recall_phai_noi), _x(x.diem_tb),
                   loi ? _chip('crit', '⛔ ' + loi) : '—', _x(x.so_goi),
                   s.che_do !== 'that' ? 'GIẢ — ⛔ tiền' : _x(x.usd) + ' · ' + nhan]);
      });
    });
    if (!hang.length) { _ghi(k, '⛔ ma trận RỖNG — 0 ô (Đ3: ⛔ là ĐẠT).', 'note crit'); return; }
    k.appendChild(_bang(['Mô hình', 'Bể', 'Ca (mẫu số)', 'Nối ĐÚNG', 'Nối SAI', 'Phải-để-người bị nối',
                         'Recall phải-nối', 'Điểm TB 0–2', 'Lỗi / bỏ qua', 'Lời gọi', 'USD + nguồn'], hang));
    _ghi(k, 'Bể: ' + _x(s.be) + ' · trần USD tổng ' + _x(s.tran_usd) + ', mỗi mô hình ' + _x(s.tran_usd_mo_hinh)
      + ' · checksum A2.04 ' + _x(s.checksum_prompt));
  }

  function _thang(o, s) {
    const k = _khoi(o, 'thang', 'ⓒ Bộ thử theo tháng — chuỗi 4 agent so với ĐÁP ÁN NGƯỜI (ô Final sổ)');
    const hang = (s.thang || []).map(function (m) {
      const da = m.dap_an;
      const c = da ? [_ps(da.dong.ghep, da.dong.mau_so), _ps(da.dong.khop, da.dong.mau_so),
                      _ps(da.o.KHOP, da.o.so), _x(da.o.MAY_KHONG_TRA_LOI), _x(da.o.LECH),
                      Number(da.phai_nguoi_bi_noi) > 0 ? _chip('crit', da.phai_nguoi_bi_noi + ' (bar 0)') : _x(da.phai_nguoi_bi_noi)]
        : [_chip('crit', '⛔ chấm — chuỗi dừng'), '—', '—', '—', '—', '—'];
      const cp = m.chi_phi || {};
      return [m.thang + (m.chua_chot ? ' (chưa chốt)' : ''),
              m.chuoi === 'ĐẠT' ? _chip('ok', 'ĐẠT') : _chip('crit', '⛔ ' + m.chuoi),
              _ps((m.o_chep_thang || {}).khop, (m.o_chep_thang || {}).mau_so)].concat(c).concat(
              [_x((m.ac4 || {}).lot) + '/' + _x((m.ac4 || {}).so_dau), _x(cp.so_goi),
               _usd(cp.chi_phi_usd, s.che_do)]);
    });
    if (!hang.length) { _ghi(k, '⛔ 0 tháng (Đ3).', 'note crit'); return; }
    k.appendChild(_bang(['Tháng', 'Chuỗi (A4)', 'Ô CHÉP khớp/mẫu', 'Dòng GHÉP/dòng sổ', 'Dòng KHỚP/dòng sổ',
                         'Ô KHỚP/ô so', 'Ô máy ⛔ trả lời', 'Ô LỆCH', 'Phải-người bị nối', 'Lọt đáp án/dấu',
                         'Lời gọi', 'USD'], hang));
    const n = _c('div', 'note');
    n.dataset.khoi = 'nhan-dem';
    n.appendChild(_c('b', null, 'Mỗi cột ĐẾM GÌ (Đ4):'));
    const ul = _c('ul');
    [['Ô CHÉP', 'ô kết quả công cụ THÁNG mà agent phải chép đúng (cửa A4) — ⛔ phải ô sổ'],
     ['Dòng GHÉP/dòng sổ', 'dòng RI ghép được với dòng SỔ tháng ấy / mọi dòng sổ (mẫu số = dòng ĐÁP ÁN)'],
     ['Dòng KHỚP', 'dòng sổ mà MỌI ô dự đoán khớp ô Final (hoặc cả hai rỗng)'],
     ['Ô KHỚP/ô so', 'ô (dòng × khối) dự đoán = Final người chốt / mọi ô đem so (7 khối mỗi dòng ghép)'],
     ['Ô máy ⛔ trả lời', 'ô người đã điền mà máy để trống — việc còn lại cho người'],
     ['Ô LỆCH', 'ô máy trả lời KHÁC người chốt'],
     ['Lọt đáp án', 'dấu ô Final (⛔ có ở RI) xuất hiện trong yêu cầu gửi mô hình / số dấu đem dò']]
      .forEach(x => { const li = _c('li'); li.appendChild(_c('b', null, x[0] + ': ')); li.appendChild(document.createTextNode(x[1])); ul.appendChild(li); });
    n.appendChild(ul);
    k.appendChild(n);
  }

  function _chi_nhat_ky(o, s) {
    const k = _khoi(o, 'chi-nhat-ky', 'CHỈ NHẬT KÝ — ⛔ có báo cáo đi kèm');
    _ghi(k, 'Tệp nhật ký "' + _x(s.nhan) + '" ⛔ khớp báo cáo nào trong lượt đẩy (báo cáo đã bị lượt sau ghi đè?). '
      + 'Tiền đã tiêu vẫn hiện ở bảng lời gọi dưới.', 'note warn');
  }

  function _goi(o, d) {
    const k = _khoi(o, 'goi', 'ⓓ Từng lời gọi mô hình (' + d.goi.length + ') — ⛔ nội dung, CHỈ số đếm + vân tay');
    if (!d.goi.length) {
      _ghi(k, '0 lời gọi trong kho cho vòng này' + (d.che_do !== 'that' ? ' — chế độ GIẢ ⛔ gọi mô hình.'
        : ' — ⛔ nhật ký lời gọi chưa đẩy?'), d.che_do !== 'that' ? 'muted' : 'note warn');
      return;
    }
    const tg = d.tong_goi || {};
    [['mo_hinh', 'Theo mô hình'], ['agent', 'Theo agent'], ['skill', 'Theo skill'], ['nguon_usd', 'Theo nguồn USD']]
      .forEach(function (x) {
        const ds = tg[x[0]] || [];
        const h = _c('div', 'stack');
        h.dataset.tong = x[0];
        h.appendChild(_c('b', null, x[1]));
        h.appendChild(_bang(['Khoá', 'Lời', 'Token vào', 'Token ra', 'Giây', 'USD'],
          ds.map(r => [r.khoa, r.so_goi, r.token_vao, r.token_ra, r.giay, r.usd])));
        k.appendChild(h);
      });
    k.appendChild(_bang(['#', 'Tệp nhật ký', 'Mô hình', 'Agent', 'Skill', 'Token vào/ra', 'Giây', 'USD', 'Nguồn USD',
                         'stop_reason', 'Nhà cung cấp'],
      d.goi.map(g => [g.thu_tu, g.tep_nhat_ky, g.mo_hinh, g.agent, g.skill, _x(g.token_vao) + '/' + _x(g.token_ra),
                      g.giay, g.usd, g.nguon_usd, g.stop_reason, g.nha_cung_cap]),
      (tr) => { tr.className = 'dong-goi'; }));
  }

  function _ve_ct(d, meta, o) {
    const s = d.chi_so || {};
    const chi_nk = !!(s.tong && s.nhan !== undefined);
    _dau(o, d, !chi_nk);
    if (chi_nk) _chi_nhat_ky(o, s);
    else if (d.loai === 'vong_that') _vong_that(o, s);
    else if (d.loai === 'ma_tran') _ma_tran(o, s);
    else if (d.loai === 'thang') _thang(o, s);
    _goi(o, d);
  }

  let _goc = null;

  function mo(vong_id) {
    const ct = _goc && _goc.querySelector('#ct-agent');
    if (!ct) return null;
    _goc.querySelectorAll('tr[data-vong]').forEach(
      tr => tr.setAttribute('aria-current', tr.dataset.vong === String(vong_id) ? 'true' : 'false'));
    const p = TT.chay(ct, () => FLS.doc('/agent/vong/' + encodeURIComponent(vong_id)), _ve_ct,
                      { so_dong: 6, la_rong: d => !d });
    ct.scrollIntoView({ block: 'start' });
    return p;
  }

  function ve(o) {
    _goc = o;
    o.textContent = '';
    const ds = _c('div', 'stack');
    ds.id = 'ds-agent';
    const ct = _c('div', 'stack');
    ct.id = 'ct-agent';
    o.appendChild(ds);
    o.appendChild(ct);
    return TT.chay(ds, () => FLS.doc('/agent/vong'), _ve_ds, {
      so_dong: 5,
      la_rong: d => !d || !d.vong || d.vong.length === 0,
      rong: {
        icon: '⛔',
        tieu_de: 'Kho ⛔ có vòng chạy agent nào',
        cau: 'Chưa ai đẩy kết quả lên (bước 11 trên Cloud Shell) — ⛔ phải tin tốt.'
      }
    });
  }

  return { ve, mo };
})();
