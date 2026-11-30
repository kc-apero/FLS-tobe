# KQ-378 — R2 CUỐI `fls-test` · `WO-375` / `BG-376` · bộ thử theo THÁNG · trên CÂY GỘP THỬ

| | |
|---|---|
| **Kết** | **ĐẠT CÓ ĐIỀU KIỆN** *(⛔ ĐẠT thuần)* — **0 CHẶN · 2 NÊN SỬA · 4 GHI NHẬN** *(sổ: `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_THANG.md`, mã `THANG-R2-01…06`)*. Cả 2 NÊN SỬA **chỉ thiếu bài canh — mã ĐÚNG** *(bài đề xuất đã chứng minh xanh trên mã gốc, ĐỎ khi phá)*; ⛔ cần vòng 3: orchestrator thêm 2 bài ở commit gộp **hoặc** ghi lý do chấp nhận |
| **Kiểm** | `isp/THANG` @ `b82aa55` ⊕ ngọn nhánh làm việc `454a8e3` *(cây gộp thử `thu/THANG`, ⛔ commit)* · 30/11 · `fls-test`: ⛔ sửa mã · ⛔ API thật · ⛔ đọc Sheets · cụm PG `5445` |
| **R1 đóng** | **5/5** *(`THANG-R1-01…04` NÊN SỬA + `R1-05` GHI NHẬN)*; `R1-06` GHI NHẬN giữ *(skill ⛔ đổi — checksum)* |
| **Đột biến** | **25** phá · **19 CẮN ngay · 6 SỐNG** ⇒ sau 5 bài đề xuất **25/25 CẮN** · trả nguyên *(`diff -rq` bản sao ↔ cây thử = 0, trừ tệp bài đề xuất)* |
| **THANG-12** | chạy riêng 5×: **4 xanh · 1 ĐỎ** · nguyên nhân gốc tìm ra *(không do THANG, không do tải)* — `R2-04` |
| **Sàn** | **5645 / 690** = `pytest --collect-only` thật cây gộp *(5594 + 51)* |

## 1 · Dựng cây gộp thử — 2 xung đột, gộp tay
`git merge --no-ff isp/THANG` lên `origin/claude/bold-galileo-zukpaf` @ `454a8e3` ⇒ **2 xung đột**, cả hai là **sàn** *(cùng cơ chế mọi bước trước)*:

| tệp | xung đột | gộp |
|---|---|---|
| `tools/dung_moi_truong_isp.sh:420-431` | `MONG_PYTEST_TOAN_BO` nhánh làm việc `5594` ↔ `5527` | giữ **cả hai** changelog + 1 dòng `WO-375`; hằng = **5645** |
| `tests/test_dung_moi_truong_isp.py:420-430` | docstring changelog dài + `assert == ["5594"]` ↔ `["5527"]` | giữ changelog nhánh làm việc, **nối** đoạn `isp/THANG` *(+46 bài · vòng sửa R1 +5)*; assert `["5645"]` |

Sàn đặt = **thu thập thật** *(⛔ cộng tay; trùng 5594 + 51 = 5645 — kiểm chéo)*; `tests/web` giữ **690**. Orchestrator lặp đúng hai bước này khi gộp thật.

## 2 · Đóng 4 NÊN SỬA của R1 — mỗi mục một bài, CHỨNG MINH ĐỎ bằng đột biến *(R2 tự phá, ⛔ chép của Dev)*
| mục | bài | đột biến R2 | kết |
|---|---|---|---|
| `R1-01` khung đầu: `--that` ⛔ đổi cột độ phủ | `test_R1_01_02_05_…` | **C4** bỏ *"MÔ HÌNH CHỈ CHÉP"* · **C1** bỏ *"Khoảng trống = ĐỘ PHỦ…"* · **O12** độ phủ bỏ LỆCH | 3/3 CẮN |
| `R1-02` ② ⛔ ĐẠT/ĐỎ · câu độ phủ | cùng bài | **C2** `ĐẠT/ĐỎ` vào tiêu đề ② | CẮN · *đo report:* ② **0** chữ `ĐẠT`/`ĐỎ`; `**KẾT ①` **1** lần; `grep "phủ\|MID"` **0 → 3** |
| `R1-03` `so_yeu_cau = 0` ⇒ ĐỎ | `test_R1_03_…` | **C6** bỏ cổng | CẮN · **đầu-cuối:** bọc ⛔ ghi ⇒ `main` exit **1** + in *"0 yêu cầu gửi mô hình"* *(bài đề xuất P4 xanh trên gốc)* |
| `R1-04` 3 đột biến sống | `test_R1_04a/b/c_…` | **C8** · **C9** *(nửa `o.so`)* · **C10** *(N7 bỏ tiền tệ)* · **C11** *(N10 `chay` + 1)* | 4/4 CẮN |
| `R1-05` điểm mù AC-4 ghi vào report | cùng `R1_01_02_05` | **C3** bỏ khung *"Điểm mù AC-4"* | CẮN |

Còn hở sau vòng sửa ⇒ 2 NÊN SỬA mới (§5): `C5`/`C7` *(`R1-02`/`R1-03` chỉ ghim ở một đầu)*.

## 3 · AC-4 — đáp án ⛔ lọt vào lời gọi mô hình · Đ3
*(R2 ⛔ đọc Sheets nên ⛔ đo lại trên dữ liệu thật; số thật của R1 `0/82` · `0/98` đứng. R2 đo bằng cấu trúc + đột biến + chạy giả.)*
- **Cấu trúc:** `test_engine_va_cong_cu_chi_nhan_dau_vao` ghim chữ ký `engine_thang(dv)` · `cong_cu_thang(dv, tc, ca)` · `may_thang(dv, tc)` ⇒ đường agent ⛔ có tham số `da`.
- **Đ3 `so_yeu_cau = 0` ⇒ ĐỎ:** cổng sống đầu-cuối *(§2 `R1-03`)*; `so_dau = 0` ⇒ ĐỎ *(`test_ac4_tap_dau_rong_la_khong_do_duoc`)*; mẫu số ≠ 0 ở **23/23** tháng `REPORT_THANG.json` *(yêu cầu 24 · dấu 34–138 · ô chép tháng 53–56)*.
- **Đột biến AC-4:** **O2** *(tập dấu rỗng)* CẮN · **O3** *(`dem_lot` chỉ yêu cầu đầu)* CẮN · **O10** *(⛔ ghi yêu cầu)* CẮN · **O9** *(che tập rỗng `or 1`)* SỐNG ⇒ `R2-03(a)`.
- **② bất biến theo mô hình** *(căn của `R1-01`)*: cùng bộ tháng chạy mô hình GIẢ ↔ OpenRouter-giả *(24 yêu cầu tới máy chủ giả)* ⇒ `dap_an` **bằng nhau** từng khoá · `dat_thang` = `[]` ⇒ chủ trả tiền ⛔ đổi ②.

## 4 · Report: ① CHÉP *(phán quyết duy nhất)* ↔ ② ĐỘ PHỦ *(⛔ ĐẠT/ĐỎ)* — nhãn (Đ4)
Đối chiếu `REPORT_THANG.{md,json}` **23 tháng** *(0 lệch nhãn ↔ số)*:
- ② mỗi tháng: `KHỚP + LỆCH + máy⛔ + máy điền + cả hai rỗng + ô lỗi` = **ô so** = **7 × dòng sổ** *(23/23)*; cột `ô Final ≠ rỗng` = ô so − cả hai rỗng − máy điền; Σ `KHỚP` theo khối `15.798` = Σ `ô KHỚP` theo tháng `15.798`.
- Khớp `KQ-377` §2: `2025-09` **877** KHỚP · **0** LỆCH · **2.630** máy⛔ *(75,0 %)* · dòng khớp `0/501`; `2026-09` **460** · **0** · **4.699** *(91,1 %)* · `0/737`.
- Σ dòng sổ 23 tháng **12.894** = 12.909 *(26 tháng RI)* − 15 *(3 tháng bỏ)*.
- Nhãn còn nhập nhằng *(GHI NHẬN, mã ĐÚNG)*: `lọt đáp án / dấu` tử số = **cặp** yêu cầu × dấu, mẫu số = **giá trị** dấu · `dấu AC-4 / ô Final ≠ rỗng` tử số **giá trị**, mẫu số **ô** ⇒ `R2-06`.

## 5 · Đột biến — 25 phá *(bản sao `git archive` cây gộp thử; `pytest test_chay_thang_voi.py test_bo_thang.py -x`)*
**19 CẮN** — C1 C2 C3 C4 C6 C8 C9 C10 C11 *(đóng R1, §2)* · O1 *(bỏ nhánh phải-người-bị-nối)* · O2 · O3 · O4 *(`lop_o` bỏ O_LOI)* · O5 *(`thu_muc_bo` cho dir TRONG repo)* · O6 *(`kiem` bỏ so vân tay)* · O8 *(`main` bỏ so vân tay bộ ↔ khai)* · O10 · O12 · O13 *(① in nhầm cột)*.
**6 SỐNG** *(`51 passed`)* ⇒ viết 5 bài đề xuất, đo **xanh trên mã gốc · ĐỎ khi phá** *(6/6 CẮN)*:

| sống | chỗ phá | bài đề xuất | sổ |
|---|---|---|---|
| **O7** | `main`: `tran = a.tran_usd - da_tieu` *(bỏ trần THÁNG)* | **P1** | `R2-01` **NÊN SỬA** |
| **C5** · **O14** | `KẾT ①` md + `ket_chep` JSON = `len(ds)` | **P2** | `R2-02` **NÊN SỬA** |
| O9 | `so_yeu_cau = len(yc) or 1` | P4 | `R2-03` |
| C7 | `.get("so_yeu_cau", 1)` | P5 | `R2-03` |
| O11 | mẫu số cột `ô Final ≠ rỗng` | P3 | `R2-03` |

**Đ1** *(trước khi viết "chưa ai canh trần tháng")*: `grep -rn "tran-usd-thang\|tran_usd_thang" tests/ tools/` ⇒ **3** chỗ trong `tests/` *(`test_chay_thang_voi.py:222,268,284`)* + **1** trong mã; **0** chỗ để trần tháng chặt hơn trần tổng còn lại.

Bài đề xuất *(chạy ở bản sao scratchpad — ⛔ vào repo; Dev/orchestrator chép vào `tests/agent/test_chay_thang_voi.py`)*:
```python
def test_P1_tran_thang_chat_hon_tran_tong_la_do(cli2, monkeypatch, capsys):          # R2-01 · giết O7
    import openrouter_gia as og
    with og.may_chu_gia() as (goc, _tt):
        _ncc_openrouter_gia(monkeypatch, goc)
        rc = t.main(["--khai", str(cli2[1]), "--that", "--tran-usd", "5", "--tran-usd-thang", "0.0000001"])
    out = capsys.readouterr().out
    assert rc == 1 and "VuotTran" in out and "2025-03" in out and "2025-04" in out, out


def test_P2_ket_chep_dem_dung_thang_do(tc, ca):                                       # R2-02 · giết C5 + O14
    import copy
    tot = _chay(_bo(), tc, ca)
    xau = copy.deepcopy(tot)
    xau["thang"], xau["ac4"]["so_yeu_cau"] = "2025-04", 0
    md, js = t.sinh_report([tot, xau], "gia", "2025-11-30")
    assert "**KẾT ① (chép + an toàn): 1/2 tháng ĐẠT**" in md and js["ket_chep"] == {"dat": 1, "so_thang": 2}
```
*(P3 `"| 7/9 |" in phan2` · P4 `monkeypatch.setattr(t.GhiYeuCau, "goi", lambda self, yc: self.goc.goi(yc))` ⇒ `so_yeu_cau == 0` + `main` exit 1 · P5 `dat_thang({"chuoi":"ĐẠT","ac4":{"so_dau":3,"lot":0},"dap_an":None})` chứa `"0 yêu cầu"` — nguyên văn trong phiên R2.)*

## 6 · THANG-12 — bài IAM chập chờn *(`test_01_iam_lan_truyen.py::test_chinh_sach_IAM_khong_doc_duoc_thi_ĐỎ_khong_phai_sach`)*
| phép | xanh | ĐỎ |
|---|---|---|
| **chạy riêng 5×** *(yêu cầu)* | **4** | **1** *(lượt 3)* |
| mở rộng: 5 + 20 + 94 lượt pytest riêng | 117 | 2 *(1,7 %)* |
| gọi thẳng `_chay` 400 lượt *(⛔ pytest)* | 400 | 0 |

- **Nguyên nhân gốc** *(đo, ⛔ đoán)*: log ĐỎ dừng ngay sau `fls_ghi: bí mật sẵn…`; `bi_mat` `01_dung_staging_gcp.sh:100` `printf … | gcloud secrets create … --data-file=-` dưới `set -euo pipefail` *(`:48`)*; stub `gcloud` của bài ⛔ đọc stdin ⇒ cuộc đua SIGPIPE. Chứng minh cô lập, cùng dạng ống, 3 × 4.000: stub ⛔ đọc stdin **3/12.000** exit ≠ 0 · stub `cat >/dev/null` **0/12.000**.
- ⛔ do THANG: `tests/staging` + `tools/staging` **0** dòng đổi ở cây gộp thử so với nền; ⛔ do tải *(ĐỎ ở máy rảnh — nghi "tải nặng" ở `BG-376` §J2 sai)*. Hệ quả: mỗi lượt `--duong-nen` ≈ 1–2 % ĐỎ giả ⇒ `R2-04` *(backlog làn staging)*.

## 7 · Cổng — cây gộp thử, cụm PG `5445`
| cổng | kết |
|---|---|
| `--duong-nen --cong 5445` **MỘT lần, một mình** | **ĐẠT** · toàn bộ `12 failed, 5617 passed, 2 xfailed, 14 errors in 1791.25s` · **28 = 28** node id *(XFAIL 2 = 2 · thêm 0 · bớt 0)* · chạy **5645** *(mong ≥ 5645)* · skipped 0 · deselected 0 · web `3 failed, 687 passed` ⇒ **3 = 3** · chạy **690** *(≥ 690)* · `══ KẾT: ĐẠT` |
| `git status --porcelain` trước/sau đường nền | **13 = 13** dòng, `diff` = 0 *(⛔ tệp mới)* |
| `lint-imports` | `11 kept, 0 broken` |
| `kiem_tai_lieu` | cây thử: K1–K6 OK · `572 file · 3.293 bảng · 1.016 ô ngày · 107 mã QĐ`; **sau khi thêm 2 tệp R2** *(worktree `isp/THANG`)*: K1–K6 OK · `556 file · 3.234 bảng · 1.004 ô ngày · 104 mã QĐ` *(sổ THANG: 12 hàng × đúng 10 cột — đếm lại riêng bằng script, ⛔ chỉ tin K3)* |
| `quet_pii_repo` *(cây thử sau `git add`; và sau `git add` 2 tệp R2)* | **ĐẠT** · `0` chỗ số TK cá nhân · `0` tệp *(cả hai lượt)* |

## 8 · Quyết định chủ 30/11 — bỏ `2024-10` · `2024-11` · `2024-12`
Mã **đúng ý chủ**, ⛔ dựng: `dung_bo_thang.py:482` *"⛔ dựng — thiếu"*; `KHAI_BO_THANG.json` `bo` = **23** tháng `2025-01`→`2026-11` *(0 tháng `2024-xx`)*, `thieu` = 3 tháng có tên + lý do; `test_bo_thang.py:125` ghim. **Chưa GHI ở chỗ đọc:** `grep -cE "2024-1[012]" REPORT_THANG.{md,json}` = **0 · 0**; `BG-376` §F `C2` còn *"khuyến nghị BỎ"* ⇒ `R2-05` *(orchestrator ghi 1 dòng ở `C2` + 1 câu ở khung đầu report khi gộp)*.

## 9 · Việc kế
1. **Orchestrator** — khi gộp: (a) lặp 2 xung đột §1, sàn **5645 / 690**; (b) thêm P1 + P2 *(+ P3–P5 nếu tiện)* ⇒ sàn cộng đúng số bài **đo lại** bằng `--collect-only`, **hoặc** ghi lý do chấp nhận `R2-01/02`; (c) ghi quyết định 30/11 *(`R2-05`)*.
2. Backlog: `R2-04` *(làn staging — 1 dòng `cat >/dev/null` trong stub)* · `R2-06` *(nhãn đơn vị 2 cột)*.
3. Chủ chạy THẬT: kỳ vọng cột ② = số §4 *(giống GIẢ; khác ⇒ báo lỗi)*; ① là thứ duy nhất đổi theo mô hình.
