# BG-456 — bàn giao `WO-449` làn **4A3** · Agent 3 (ghép mồ côi bằng RULES) *(A3-01 … A3-10)*

| | |
|---|---|
| **Thuộc** | `WO-449` làn 4A3 *(orchestrator `session_015KvjqM1x8KQUwywqYDqfCD`)* · rules v2 §5 |
| **Phát bởi** | phiên 4A3 · 02/12/2026 · Sonnet 5.5 *(effort high)* · cụm PG cổng `5436` *(đường nền: cổng `5444`)* |
| **Nhánh** | `isp/4A3` ⇒ `claude/bold-galileo-zukpaf-isp/4A3` *(nền `b695176`; đã gộp KT1 `749667e` · KT2 `618a152` · KT3 `0cbbef0` + nhánh làm việc `434ded6`; ⛔ force · ⛔ PR · ⛔ nhánh khác)* |
| **Trạng thái** | **XONG** A3-01 · 02 · 03 · 04 · 05 · 06 · 07 · 08 · 09 · **XONG PHẦN HÀM, DỞ NGUỒN** A3-10 *(ảnh repo ⛔ có cột AUDIT theo dòng)* |
| **Chưa chạy** | `--that` *(⛔ khoá OpenRouter ở phiên này; bước ⑤ chỉ chạy bằng nhà cung cấp GIẢ + gián điệp)* · nạp 447 rule vào kho THẬT |

## Việc làm *(mỗi mã một dòng; số nói nó đếm gì)*

| Mã | Làm gì | Ở đâu |
|---|---|---|
| **A3-01** | Kho rule chỉ-thêm: `luu_luat · doc_luat(khoi, trang_thai) · duyet · tu_choi · ha` trên `fls_cau_hinh_ban`, bảng `IX.LUAT:<khối>` — MỖI phiên bản mang các rule vừa đổi (⛔ cả khối); nút Duyệt chỉ cho rule ĐỦ ĐIỀU KIỆN, **kho tính lại từ số đo** (⛔ tin `ket`) | `fls/repo/luat_repo.py` · `fls/repo/cau_hinh_repo.py` *(nhận bảng `IX.LUAT:` · `IX.CAHOC:`)* |
| **A3-02** | Nạp **447** rule ở `DE_XUAT` = KT1 **197** + KT2 **90** + KT3 **160** *(9 khối: `hd` 58 · `pay_type` 2 · `cdt1` 25 · `svc_start` 39 · `svc_end` 40 · `id_payee` 11 · `invoice` 22 · `plt` 90 · `h1000` 160)*. Tính lại từ số đo: **203** đủ điều kiện *(50 + 35 + 118)* — TRÙNG nhãn `ket` của công cụ khai thác ở **447/447** rule | `tools/nap_luat_kt.py` *(mặc định CHỈ ĐO; `--ghi` đòi `FLS_CHO_GHI_THAT=1` + `--nguoi-nap`)* |
| **A3-03** | Đặc trưng `hop_dong_4a.DAC_TRUNG` + băm `WO-443` §2 bằng khoá từ `FLS_KHOA_BAM_HEX`; **bài chéo** `bam("FLS-KIEM-BAM")`: bản viết lại ĐỘC LẬP trong bài ≡ `a3_luat` ≡ KT1 ≡ KT2 ≡ KT3 *(cùng một khoá bịa)* | `fls/agent/a3_luat.py` |
| **A3-04** | Chuỗi ①…⑥ *(xem GIẢ ĐỊNH 5)*: ① mã PM trong Diễn giải · ② rule `DA_DUYET` GHI Final · ③ rule `DE_XUAT` gợi ý + số đo · ④ R3.4 · ⑤ mô hình *(Diễn giải nguyên văn; ⛔ tiền · ⛔ TK · ⛔ Số CT · ⛔ `khoa_ghep`)* · ⑥ hàng chờ người | `fls/agent/a3_luat.py::de_xuat` |
| **A3-05** | Màn **Duyệt đề xuất**: Nhận · Sửa · Bỏ từng ô hoặc theo trang *(≤ 100 ô/lần, một lần gửi — cả lô hoặc ⛔ ghi gì)*; mỗi quyết định = bản ghi chỉ-thêm `IX.CAHOC:<kỳ>`; Nhận lấy giá trị của TỆP ở máy chủ | `fls/web/tep/man_de_xuat.js` · `GET /lo/{id}/de-xuat-a3` · `POST /lo/{id}/quyet-a3` · `luat_repo.ghi_quyet/doc_quyet` |
| **A3-06** | Màn **Duyệt rule**: lọc khối/trạng thái/"chỉ đủ điều kiện"; cột HỌC · GIỮ · THÊM dạng `khớp/hỗ trợ`; giá trị băm hiện `h:…` + loại + chip *"băm"*; **Duyệt rule** KHOÁ khi chưa đủ điều kiện *(GIỮ = 0 nói "chưa kiểm được")*; Từ chối = thu hồi nếu đã duyệt | `fls/web/tep/man_luat.js` · `GET /luat` · `POST /luat/{ma}/duyet` · `…/tu-choi` |
| **A3-07** | Đo lại MỌI rule `DA_DUYET` trên nhãn người đã chốt của kỳ; sai ≥ 1 ô ⇒ `ha` *(bản ghi mới, actor `a3.do_lai`, lý do chỉ có SỐ Ô + KỲ)*; ⛔ rule `ho_tro = 0` bị hạ *(Đ3)*; không rule nào đo được ⇒ `KHONG_DO_DUOC`, ⛔ `DAT` | `fls/agent/a3_do_lai.py` *(thuần)* · `tools/a3_do_lai.py` *(dựng ca từ kho)* |
| **A3-08** | `K±n` ⇒ `YYYYMM` theo tháng bank *(qua ranh năm: `K-1` của 2026-01 = `202512`)* | `a3_luat.nhan_ky_dv` |
| **A3-09** | PLT: rule nhóm/vendor KT2 ⇒ gợi ý `plt_nhom` · `plt_vendor` cho dòng chưa có liên kết PLT. H1000: rule bank⇒loại lương KT3 ⇒ gợi ý `h1000_loai` CHỈ cho dòng Số CT ⛔ trùng H1000; nhãn `KHAC` ⛔ gợi ý. **⛔ ghi Final** ở cả hai | `a3_luat._a3_09` |
| **A3-10** | `dong_audit_false({khoa_ghep: ô AUDIT})`: `FALSE` ⇒ loại; ô rỗng/lạ ⇒ GIỮ + đếm. Báo cáo ghi `audit_da_nap`; chưa nạp tập ⇒ *"CHƯA loại dòng AUDIT"* | `a3_do_lai.dong_audit_false` · `tools/a3_do_lai.py --audit-false <tệp JSON>` |

**Giao diện cho 4A4** *(`tools/chay_4a.py` — việc của 4A4)*: `rules = luat_repo.doc_luat(conn)` ⇒ `kq3 = a3_luat.de_xuat(kq_a2, rules, a3_luat.khoa_tu_moi_truong(), ncc)` ⇒ ghi `kq3["de_xuat"]` thành CSV theo `COT_DE_XUAT` (tên `DE_XUAT_<kỳ>.csv`, vai `ra` của lô) và `kq3["hang_cho"]` theo `COT_HANG_CHO`. `ncc=None` ⇒ `GiaA3` *(⛔ bịa nhãn: mọi ô mô hình trả `null`)*; `--that` ⇒ truyền nhà cung cấp OpenRouter ZDR dựng bởi `mo_hinh.tao_that`; mô hình mặc định `OPUS_5_5`, đổi bằng `mo_hinh=SONNET_5_5`. `ghi_final` ∈ {`"1"`,`"0"`}; `nguon` ∈ `RULE:<mã>@<pb>` · `MODEL` · `TRONG`; `do_tin` ∈ `CAO`·`TB`·`THAP`·`""`. Bài `test_de_xuat_a3_doc_dung_dau_ra_THAT_cua_a3_luat_de_xuat…` chứng minh CSV ấy được tuyến đọc lại đúng từng ô.

## Tệp

| Tệp | Vai |
|---|---|
| `fls/agent/a3_luat.py` *(906 dòng)* | `de_xuat` · băm · đặc trưng · khớp rule · `nhan_ky_dv` · `GiaA3` |
| `fls/agent/a3_do_lai.py` | `do_lai_luat` · `dong_audit_false` |
| `fls/repo/luat_repo.py` · `fls/repo/cau_hinh_repo.py` | kho rule `IX.LUAT:<khối>` · quyết định `IX.CAHOC:<kỳ>` *(`cau_hinh_repo` chỉ thêm hai mẫu `bang`)* |
| `tools/nap_luat_kt.py` · `tools/a3_do_lai.py` | nạp 447 rule · đo lại + hạ |
| `fls/api/xu_ly.py` · `bang_tuyen.py` · `bao.py` | 5 tuyến mới *(`soi_bang_tuyen` 59 ⇒ **64**)* + 7 mã lỗi `FLS-LUAT-*` · `FLS-DX-*` |
| `fls/web/tep/man_luat.js` · `man_de_xuat.js` · `index.html` · `ung_dung.js` · `goi_cua.js` · `fls/web/phuc_vu.py` | hai màn + nối vỏ + 7 câu tiếng Việt |
| `docs/ITL/02_BA/13_THUYET_MINH_MAN_HINH.md` · `Artifacts/Ban-ve-TOBE-Man-Ghep-PM.html` | thuyết minh **12 nhãn nút mới** *(`kiem_thuyet_minh` 39 ⇒ **51**)* |
| `docs/ITL/02_BA/07_API_CONTRACT.md` | +5 hàng tuyến `✅ đã xây (dev KHAI, BA/PO duyệt khi gộp)` — do cổng `test_ba07_phu_het_tuyen` đòi |
| `tests/api/test_lo_tuyen_pg.py` | bộ lọc *"tám tuyến lô"* loại hai tuyến A3 `/lo/{id}/…-a3` *(đếm lô vẫn 8)* |
| `tests/…` *(8 tệp)* | bảng dưới |

## Bài *(305)*

| Tệp | Số bài |
|---|---:|
| `tests/repo/test_luat_repo_pg.py` | 47 |
| `tests/repo/test_quyet_a3_pg.py` | 16 |
| `tests/agent/test_nap_luat_kt.py` | 12 |
| `tests/agent/test_a3_luat.py` | 135 |
| `tests/agent/test_a3_do_lai.py` | 32 |
| `tests/agent/test_tool_a3_do_lai_pg.py` | 14 |
| `tests/api/test_luat_tuyen_pg.py` | 41 |
| `tests/web/test_man_a3_pg.py` *(Playwright thật, Chromium headless)* | 8 |
| `tests/web/test_luat_ky_hieu_man_hinh.py` *(thêm hai màn vào `THEO_LUAT`: +6 bài tham số)* | — |

**ĐỎ trước — khai đúng từng tệp:** CÓ chạy ĐỎ trước khi viết mã: `test_luat_repo_pg` *(ImportError)* · `test_quyet_a3_pg` *(16 failed)* · `test_nap_luat_kt` *(lỗi thu thập)* · `test_luat_tuyen_pg` *(39 failed)*. **⛔ chạy ĐỎ riêng** *(bài viết trước nhưng mã viết liền, chạy lần đầu đã có mã)*: `test_a3_luat` · `test_a3_do_lai` · `test_tool_a3_do_lai_pg` · `test_man_a3_pg` *(web viết sau mã)* — độ tin của bốn tệp này dựa vào ĐỘT BIẾN. Vòng chuyển sang hợp đồng mới *(hàng L1 theo chữ cái canon · `pm` theo `COT_PM_CHI_MUC`)* sửa MÃ trước rồi bài. Lần chạy đầu của `test_a3_luat` có 1 đỏ lẻ do BÀI mong sai *(`dong_co_nhan` còn ô mồ côi, đếm lệch)* — sửa bài, ⛔ sửa mã cho xanh.

## Đột biến chứng minh ĐỎ *(Đ5 — phá → chạy → thấy đỏ → trả nguyên)*

**163 ĐỎ · 7 XANH** — cả 7 XANH là mã TRÙNG LỚP *(đột biến tương đương, ⛔ lỗ bài)*: `ky` của `ghi_quyet` *(đã canh ở `doc_quyet` + mẫu bảng)* · `except LoiChuoi` *(⊂ `RuntimeError`)* · thứ tự `ket` của gợi ý *(đã suy ra từ tỉ lệ GIỮ)* · `_la_mac_dinh` ở `_buoc4` *(đã loại ở danh sách nhãn hợp lệ)* · `gia_tri_cuoi or de_xuat` ở tool · `doc_luat(DA_DUYET)` ở tool *(`do_lai_luat` tự lọc)* · kiểm `Timestamp` ở `_buoc4` *(đã bỏ khỏi mã)*.
Phân theo bộ: `luat_repo` 9 · `quyet` 10 · `nap` 8 · `a3_luat` 40 + 9 + 31 *(sau hợp đồng mới)* · `do_lai` 17 · `tool` 11 · API 14 · web 14.
Lượt đầu có XANH THẬT *(thiếu bài)* ở: ly_do của DA_DUYET · rule TU_CHOI ⛔ gợi ý · "PM đã Ref chính dòng" ⛔ đề xuất · mặc định cũ A4-05 · nhãn băm của ca Bỏ · "Nhận cả trang" ⛔ gửi ô trống · thông báo lỗi ⛔ hiện · tệp đề xuất MỚI NHẤT · `luc` nằm trong JSON lưu ở kho ⇒ đều đã thêm bài rồi chạy lại ĐỎ. Bộ riêng của vòng hợp đồng mới: **31 ĐỎ / 32** *(1 XANH tương đương đã gỡ khỏi mã)*.

## Cổng *(nguyên văn)*

**Cổng chạy từ 14:27Z trên cụm `5444`, cây sạch, `HEAD` = `cfda4da` *(nhánh `isp/4A3`)*.**

```
bash tools/dung_moi_truong_isp.sh --duong-nen --cong 5444
  pytest toàn bộ · 13 failed, 7018 passed, 2 xfailed, 16 errors in 2607.74s (0:43:27)
  [ĐỎ]  đường nền toàn bộ mong: tập đỏ + XFAIL = 28 node id (XFAIL 2) · chạy ≥ 6528 bài — đo: 31 (XFAIL 2) · thêm 3 · bớt 0 · chạy 7049
        + THÊM  tests/repo/test_ket_qua_chuoi.py::test_lan_khong_hop_le_LanLa_va_0_dong[sua0-…]
        + THÊM  tests/repo/test_ket_qua_chuoi.py::test_lan_khong_hop_le_LanLa_va_0_dong[sua1-…]
        + THÊM  tests/test_dung_moi_truong_isp.py::test_S0_R3_02_hang_mau_so_bang_so_bai_THU_THAP
  [ĐẠT] đường nền tests/web  3 = 3 node id (thêm 0 · bớt 0) · chạy 734 bài (mong ≥ 714)
  ══ KẾT: ĐỎ — 1 phép kiểm khác mong hoặc ⛔ đo được
```

Đọc kết quả *(số nào đếm gì)*:
- **`test_S0_R3_02`** *(sàn `MONG_PYTEST_*`)*: THÊM ở **cả lần 3 lẫn lần 4** — số bài thu thập thật **7049** vượt sàn đã khai vì làn thêm **305 bài + 6 tham số**. Việc của orchestrator *(⛔ làn này ⛔ sửa sàn)*.
- **`test_ket_qua_chuoi.py::test_lan_khong_hop_le_…` ×2**: THÊM ở lần 4, ⛔ ở lần 3 *(cùng nội dung mã A3; lần 4 chỉ thêm gộp hợp đồng `0f25126`)*; chạy riêng sau đó: **18/18 xanh** *(8,36 s)*. [Inference] bài chập chờn khi cả bộ chạy chung *(tệp thuộc làn CHUOI, ⛔ chạm mã A3)*; ⛔ đã tìm nguyên nhân.
- Lần 3 còn một đỏ THÊM `tests/canon/test_o_loi.py::test_CHI_MOT_BAN_KHAI_trong_ca_he` *(`tools/khai_thac_rule/kt3_h1000.py:735` có `startswith("#")`)* — sửa ở `cfda4da` *(dùng `fls.canon.o_loi.la_o_loi`; `tests/khai_thac_rule` + `test_o_loi` 210/210 xanh)*; lần 4 ⛔ còn.
- Năm đỏ lần 2 do mã A3 gây ra đã sửa ở `4e2fd33` *(BA-07 thiếu 5 hàng tuyến · AST `actor=yc.actor` · bộ lọc "tám tuyến lô" · `startswith("#")` ⇒ `la_o_loi` · `strip().upper()` ⇒ `ma_tien_te`/`chuan`)*.

Cổng khác *(cụm `5444`, trước `cfda4da`; 1 lần ở `4e2fd33`)*:
- lane A3 + API + web: `tests/agent` + `tests/api/test_luat_tuyen_pg.py` = **877 passed** *(sau gộp `0f25126`)*; rộng hơn ở `4e2fd33`: **958 passed, 1 failed** *(`test_AC11_SO_THAT_…`: cụm thử có `fls_itl` = 0 dòng ⇒ chính cổng báo "⛔ không đo được (Đ3)"; ⛔ lỗi mã)*.
- `lint-imports`: `Contracts: 11 kept, 0 broken.`
- `soi_bang_tuyen`: `✅ ban khai KHOP SQL that o ca 64 tuyen`
- `kiem_thuyet_minh`: `✅ CONG THUYET MINH DAT — 51/51 nut co mat trong CA 2 ban`
- `kiem_tai_lieu`: `✅ cong tai lieu DAT — va no da do duoc that (638 file, 3647 bang, 1038 o ngay, 109 ma QD)`
- ⛔ **không chạy được trên Linux**: `tools/kiem_so_song.py` · `dong_bo_so_song` *(đòi Windows/nguồn sổ)* · `khop_owner.py --kiem` báo LỆCH **có sẵn** *(⛔ do làn này; ⛔ đo lại trước/sau)*.


## GIẢ ĐỊNH *(làm theo khuyến nghị; số thứ tự 1–4 đã hỏi orchestrator — trả lời đã áp)*

1. **`kq_a2["l1"]`** khoá theo CHỮ CÁI canon `A…AL` + `khoa_ghep`/`Sổ`/`Mã TK`; Classifying = `dong[COT_KHOI_L1[khối]]` *(orchestrator duyệt, ⛔ khoá `classifying`)*. Dòng ⛔ có cột Classifying nào ⇒ `LoiKqA2` *(⛔ coi là "không mồ côi")*; thiếu MỘT cột ⇒ ô ấy ⛔ mồ côi. Bài ghim chữ cái vào tên cột canon. **Hàng tiêu đề CSV `L1_<kỳ>.csv` = chữ cái** *(đọc ở tuyến đề xuất và `tools/a3_do_lai.py`)*.
2. **`kq_a2["pm"]`** theo `COT_PM_CHI_MUC` *(+`da_ghep`; `slip` suy từ `ID PMLine`)*. Sáu cột đầu `COT_PM_CHI_MUC` BẮT BUỘC; ba cột sau `Timestamp` · `Budget Code (HDCode)` · `Chủ dự toán (CDT1)` *(R3.4; hợp đồng `f53e58f` đã mang)* là TÙY CHỌN ở mã: vắng ⇒ ④ bỏ qua + `dem.b4_khong_co_cot_pm = 1`; ngày so theo NGÀY *(⛔ giờ)*. Vắng cả `pm` ⇒ ① bỏ qua + `b1_khong_co_pm`.
3. **Khối rule** `plt` · `h1000` = `hop_dong_4a.KHOI_LUAT_THEM` *(orchestrator duyệt)*.
4. **Bảng đồng nghĩa KT** một chỗ `a3_luat._BIEN_DOI_TEN` *(`tok`·`tu`⇒`token` · `dang`⇒`dang_so` · `ngay_trong_thang`⇒`ngay`; giá trị HOA/thường; hex băm viết thường)*; bigram KT3 cắt chuỗi ở token bị bỏ — chọn theo `nguon`. Bài phủ **447/447** rule thật chuẩn hoá được + dựng dòng khớp cho **39/197 · 14/90 · 24/160** rule *(KT1 · KT2 · KT3; chỉ rule điều kiện RÕ dựng được)*.
5. **"Dừng ở bước đầu có kết quả"** đọc là: ① và ② KẾT THÚC ô; ③ ④ là GỢI Ý chuyển cho ⑤ *(đúng chữ A3-04: ⑤ nhận "gợi ý ③④")*. ⑤ trả hợp lệ ⇒ `MODEL`; ⑤ ⛔ trả được ⇒ gợi ý ③ rồi ④ ⇒ ⑥. ① là kết quả của CẢ DÒNG *(đề xuất ghép / hàng chờ — mọi ô của dòng ⛔ đi tiếp)*.
6. `ghi_final = "1"` **CHỈ** ở bước ②. Mọi nguồn khác là gợi ý chờ người.
7. Dung sai ① ④ = `QĐ-ITL-63` *(ghép TAY: min(1.000 đồng, 0,5%); ngoại tệ 0)* vì có người xác nhận.
8. Khối ghi ra ngoài 7: `ghep_pm` · `plt_nhom` · `plt_vendor` · `h1000_loai`.
9. Mặc định cũ `final_rule.MAC_DINH_THEO_KHOI` bị loại ở danh sách nhãn hợp lệ · nhãn rule · gợi ý PM *(A4-05: TO-BE phải 0)*; `cdt1` so theo PHẦN MÃ `SHQ2`.
10. Danh sách nhãn hợp lệ của mô hình = nhãn Final đã có TRONG lô ∪ `kq_a2["nhan_hop_le"]` *(tùy chọn)* ∪ nhãn RÕ của rule; nhãn băm (`invoice`…) chỉ giải được nếu lô có nhãn ấy. `svc_*`: `K-6…K+6` ⇒ `YYYYMM`.
11. `luat_repo.ha(conn, ma, ly_do, *, actor)` **thêm `actor` bắt buộc** so với chữ ký WO *(C-03: ⛔ bản ghi vô danh)*.
12. Quyết định Nhận/Sửa/Bỏ ở `IX.CAHOC:<yyyymm>` trên kho config có sẵn *(⛔ bảng mới)*; tệp đề xuất `DE_XUAT_*.csv` + `L1_*.csv` vai `ra`, lấy tệp MỚI NHẤT.
13. Mã lỗi mới **⛔ có chữ số** *(`FLS-DX-…`)*: cổng `goi_cua` chỉ nhận `[A-Z-]`.
14. A3-10: tệp ngoài `--audit-false` *(orchestrator duyệt PA-a)*.
15. Diễn giải đi tới mô hình **nguyên văn kể cả dãy số nằm TRONG chữ** *(chủ 23/11 + C-A3-04 "Diễn giải nguyên văn")*; ⛔ tiền · ⛔ `Mã TK`/`Tài khoản` · ⛔ Số CT · ⛔ `khoa_ghep` ở cấu trúc. `ly_do` mô hình trả về bị quét dãy ≥ 9 chữ số trước khi vào đầu ra. Bộ che mặc định `mo` *(đổi `che_do="che_noi_dung"` nếu chủ đòi che dãy số/tên trong Diễn giải)*.

## Chỗ yếu *(khai thẳng)*

- **⑤ mô hình chưa chạy THẬT.** Nhà cung cấp GIẢ không bịa; gián điệp ghi byte nhận. Đo giả 13.001 dòng mồ côi × 447 rule: **4,2 s**, **650 lời gọi** *(20 dòng/lời)* — ⇒ chi phí `--that` ≈ số dòng mồ côi ÷ 20 lời gọi mỗi kỳ; ⛔ chưa đo USD.
- **A3-06 "độ dài":** json KT ⛔ ghi độ dài chữ gốc của giá trị băm *(báo cáo chỉ ghi 13/216 mã băm)* ⇒ màn hiện `h:…` + loại + chip *"băm"*, ⛔ độ dài.
- **R3.4 ④** chạy khi 4A2 điền đủ ba cột `pm` thêm *(hợp đồng đã khai; mã tự bỏ qua + đếm nếu vắng)*.
- **Nhận/Sửa** mới ghi **quyết định** — ⛔ ghi vào ô Manual input của `ITL Ledge` *(chặng sau)*; A3-07 đo trên đúng quyết định ấy.
- Màn mới ⛔ có `US` ở `BA-03` *(nợ `fls-ba`, cùng `SCR-LO`)*; ⛔ spec cửa ở `BA-07` — tôi ⛔ tự viết vào tài liệu BA.
- `de_xuat` dùng bản MỚI NHẤT của mỗi rule, ⛔ có "hiệu lực theo kỳ": chạy lại một tháng CŨ sau khi duyệt thêm rule sẽ áp cả rule mới duyệt.
- Playwright kiểm CẤU TRÚC + hành vi + ảnh chụp *(đã soi bằng mắt ở `luat_1.png` · `dx_1.png`)*, ⛔ kiểm độ đọc được trên màn hẹp.

## Việc dở · bước kế

1. **Cần bước dữ liệu đọc AUDIT** *(A3-10)*: đọc `ITL Ledge!AX:BI` của sổ ADJUSTED *(đang 503/timeout)* ⇒ tệp JSON `khoa_ghep` có ô FALSE. Đến lúc đó A3-07 chạy đủ; hiện ghi *"CHƯA loại dòng AUDIT"*.
2. 4A2 điền 3 cột `Timestamp` · `Budget Code (HDCode)` · `Chủ dự toán (CDT1)` vào `pm` *(hợp đồng đã khai)* ⇒ bật R3.4.
3. 4A4 nối `de_xuat` vào `tools/chay_4a.py` + ghi `DE_XUAT_<kỳ>.csv`; thêm `FLS_KHOA_BAM_HEX` vào Job.
4. Chủ nạp 447 rule: `PG_DSN=… FLS_CHO_GHI_THAT=1 python tools/nap_luat_kt.py --ghi --nguoi-nap <tên>`; rồi duyệt ở màn *"⑨ Duyệt rule · A3"*.
5. Nâng sàn `MONG_PYTEST_*` theo số thu thập THẬT của cây gộp *(⛔ làn này ⛔ sửa sàn — luật WO-449 §6)*: làn thêm **305 bài + 6 bài tham số ký hiệu**.
6. Một lần chạy `--that` thử trên 1 lô nhỏ để đo USD thật và xem mô hình có trả `K±n` đúng khuôn.
\n
## Vòng sửa sau R1 *(`KQ-457` TRƯỢT P0 0 · P1 1 · P2 7 @ `4e9d681`)*

Nền: gộp nhánh làn `4e9d681`/`13b2d5e` + nhánh làm việc `a16df46` *(hợp đồng thêm `CHUOI_KIEM_BAM` · `KHOA_LUAT_BAM_KIEM` · `LUAT_4A["R-A3-KHOA-BAM"]`)*. ⛔ đổi chữ ký `de_xuat(kq_a2, luat, khoa_bam, ncc=None, …)`.

| Mã | Sửa gì | Tệp | Bài *(ĐỎ trước → XANH)* | Đột biến |
|---|---|---|---|---|
| **R1-01** *(P1, BẮT BUỘC)* | Rule có ≥ 1 điều kiện `h:…` PHẢI mang `bam_kiem`; `de_xuat` tính `bam("FLS-KIEM-BAM")` bằng khoá chạy rồi so TỪNG rule băm — lệch HOẶC thiếu ⇒ `LoiKhoaBam` mã `R-A3-KHOA-BAM` + `lech` · `thieu` *(đếm: rule)*; dừng CẢ A3 *(⛔ áp rule nào, ⛔ gọi mô hình)*; thông điệp ⛔ khoá · ⛔ `bam_kiem`. Rule ⛔ băm ⛔ cần `bam_kiem`. `nap_luat_kt` mang `bam_kiem` vào **370/447** rule có điều kiện băm *(đếm: rule; KT3 ghi `bam_cheo` ⇒ chuẩn hoá `doc_bam_kiem`)*; ba JSON khác nhau HOẶC thiếu *(kể cả cả ba đều thiếu)* ⇒ `LoiBamKiem` khi nạp. `luat_repo` nhận khoá tùy chọn `bam_kiem` *(dạng `h:<10 hex thường>`)*, lưu · trả · giữ qua `duyet` | `fls/agent/a3_luat.py` · `fls/repo/luat_repo.py` · `tools/nap_luat_kt.py` | `test_a3_luat` +8 *(khoá đúng chạy · khoá SAI ĐỎ có tên + đếm · ⛔ in khoá/`bam_kiem` · thiếu ĐỎ · rule ⛔ băm thiếu vẫn chạy · dừng cả A3 ⛔ gọi mô hình · nhiều rule · `TU_CHOI` cũng kiểm)* · `test_nap_luat_kt` +5 · `test_luat_repo_pg` +9 *(1 + 7 tham số + 1)* · bài `447` thật *(đỏ ĐÚNG như mong: 370 rule lệch khi chạy khoá bịa)* | **19 phá ⇒ 19 ĐỎ** *(1 XANH lần đầu: cả ba JSON cùng thiếu ⇒ thêm bài ⇒ ĐỎ)* |
| **R1-02** *(P2, NÊN)* | `de_xuat` bỏ qua rule `DA_DUYET` mà `ket = TRUOT` *(⛔ ghi Final)*; đếm `dem.rule_da_duyet_truot_bo` *(đếm: rule, ⛔ lượt khớp)* | `a3_luat.py` | `test_a3_luat` +4 | 3 phá ⇒ 3 ĐỎ *(1 XANH lần đầu: đếm cả `DE_XUAT+TRUOT` ⇒ thêm bài ⇒ ĐỎ)* |
| **R1-03** *(P2, NÊN)* | `GET /luat` trả `nguong {hoc, giu}` = hằng hợp đồng; `man_luat.js` ghép số từ biến `_nguong` *(chưa tải: chữ ⛔ nêu số)*; `goi_cua.js` ⛔ nêu số | `fls/api/xu_ly.py` · `fls/web/tep/man_luat.js` · `goi_cua.js` | `test_luat_tuyen_pg` +1 · `test_man_a3_pg` +2 *(quét `từ <số> dòng` = 0 trên mã đã bỏ chú thích; mẫu số > 1000 ký tự)* | 3 phá ⇒ 3 ĐỎ |

**Tổng đột biến của vòng:** 25 phá ⇒ **25 ĐỎ**, **0 XANH** *(2 lần XANH đầu đã thêm bài rồi chạy lại ĐỎ)*.

**⛔ Làm vòng này — vào backlog:** `R1-04` *(đọc-rồi-ghi `duyet`/`tu_choi`/`ha` không khoá — đợi nhiều người duyệt thật)* · `R1-05` *(hạt giống `TAM UNG` lệch công cụ KT3)* · **`R1-06`** *(`Sửa` đối chiếu danh sách nhãn của khối — NÊN nhưng quá 30 phút; hướng: `do_lai_luat` đếm ca nhãn ngoài danh sách vào `khong_do_duoc` thay vì `sai`)* · `R1-07` *(nợ đã khai ở BG này)* · `R1-08` *(2 bài `test_ket_qua_chuoi` chập chờn — R1 ⛔ tái hiện 0/7, ⛔ của làn)*.

**GIẢ ĐỊNH thêm:** (16) cổng khoá băm kiểm MỌI rule truyền vào `de_xuat`, kể cả `TU_CHOI`/`DE_XUAT` — khoá sai là vấn đề của cả lượt, ⛔ của riêng rule được áp. (17) "có điều kiện băm" = có `gia_tri` bắt đầu `h:` *(không phân hoa/thường)*. (18) **Việc cho chủ:** rule đã nạp vào kho THẬT *(nếu có)* trước vòng này ⛔ mang `bam_kiem` ⇒ A3 ĐỎ `R-A3-KHOA-BAM` đến khi nạp lại từ JSON KT *(⛔ ghi đè — nạp lại BỎ QUA rule cùng danh tính)*; [Inference] kho thật **chưa nạp rule nào** *(BG-456 "Việc dở" 4 ghi chủ chưa nạp; ⛔ đã đo kho thật — kho `fls` ở phiên này RỖNG)* ⇒ ⛔ có rule nào cần vá; nếu đã nạp thì cần bước vá `bam_kiem` riêng.

**Cổng sau vòng sửa** *(cụm `5444`, cây ở `5b4f7f9`; ⛔ `--duong-nen` — orchestrator chạy khi gộp)*:
- lane A3 + khai thác + canon: `tests/agent` + `test_luat_repo_pg` + `test_quyet_a3_pg` + `test_luat_tuyen_pg` + `test_man_a3_pg` + `tests/khai_thac_rule` + `tests/canon` = **1215 passed in 278.05s (0:04:38)**.
- rộng *(`tests/agent` `tests/api` `tests/web` `tests/canon` `tests/khai_thac_rule` + 2 tệp repo)*: đỏ/lỗi chỉ ở **7 node id có SẴN** trong `duong_nen_bai_do.txt` *(đếm: 7/7 khớp; cụm thử có `fls_itl` = 0 dòng ⇒ bài `SO_THAT` tự báo "⛔ đo được")*: `test_wo032_v2…AC12` · `test_wo037_ro_may…AC2` · `test_wo037_v2…AC11` · `test_wo022_tien_theo_tien_te…AC5` · `test_wo022_v2_o_tien…AC11` · `test_wo042…AC11` · `test_mui_thu_luoi` ×4 lỗi. ⛔ dòng tổng kết pytest của lượt này *(bị cắt bởi `head`)* — ⛔ ghi số đếm toàn phần.
- `lint-imports`: `Contracts: 11 kept, 0 broken.` · `soi_bang_tuyen`: `✅ ban khai KHOP SQL that o ca 64 tuyen` · `kiem_thuyet_minh`: `✅ CONG THUYET MINH DAT — 51/51 nut co mat trong CA 2 ban`.
- `kiem_tai_lieu`: **`⛔ CONG TAI LIEU KHONG DAT — 1 loi`** — K3 *"bang markdown khong lech"*: `04_Test/review/R1_4A_4A3.md:116 cot 7 != 3` *(bảng của R1: ô chứa dấu `|` trần trong backtick `NIS|INT|COM|PIT|KHAC` ⇒ vỡ cột — bẫy `CLAUDE.md` "Dấu `|` trần")*. **Tệp của người kiểm R1** *(`docs/ITL/04_Test/` — ⛔ làn này sửa)*; ⛔ phải sửa trước khi gộp, nếu không cổng tài liệu ĐỎ. Trước khi gộp tệp ấy cổng này ĐẠT ở `a99253b`.
