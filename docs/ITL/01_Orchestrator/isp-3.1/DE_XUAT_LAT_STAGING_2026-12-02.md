# Đề xuất · Lát cắt ISP v3.2.3 cho mốc "sáng 02/12 chạy trọn luồng trên staging"

> **Trạng thái:** `PROPOSED` — chưa phải ISP mới, chưa ai duyệt. Viết 01/12 18:50 UTC (02/12 01:50 giờ VN) từ phiên đọc mã.
> **Nguồn đo:** nhánh làm việc `claude/bold-galileo-zukpaf` @ `8c71e8b` · nhánh `isp/N0` `c42238d` · `isp/Q1` · `isp/CHUOI` · ISP v3.2.3 (50 bước) · AP32 §1–§3 · BG-396 · BG-404 · WO-403 · TIEN_DO đến dòng 313.
> **Giả định mốc:** "sáng mai" = **02/12 08:30 giờ VN = 01:30 UTC** ⇒ còn **≈ 6 h 40 ph** đồng hồ. Nếu mốc là 03/12 thì giữ nguyên lát, thêm R2 cuối cho mỗi làn (§5).

---

## 0. Luồng đích (lời chủ 01/12)

*"tải tệp gốc, agents đọc và đưa về RI chuẩn → ra ITL raw → Mapping"*

| # | Màn staging (một màn mới `man_lo.js`) | Hệ thống | Ai |
|---|---|---|---|
| 1 | **Tải lô**: chọn n tệp gốc + kỳ | lưu tệp chỉ-thêm (vân tay sha256) | kế toán |
| 2 | **Nhận diện**: mỗi tệp ⇒ `RI khớp` · `khuôn đã duyệt` · `khuôn mới` | RI ⇒ luật vân tay R0 (`ri_thang.nhan_ho`); khuôn đã duyệt ⇒ tra vân tay; khuôn mới ⇒ **A1 đề xuất bản ánh xạ** (Job) | máy + A1 |
| 3 | **Duyệt ánh xạ**: bảng cột gốc → cột RI · cách đọc ngày · quy tắc dấu · **Σ Nợ/Σ Có/số dòng gốc ↔ chuẩn hoá** | nút Duyệt chỉ mở khi đối chiếu XANH; actor = tài khoản `/login` (Q1) | kế toán |
| 4 | **Chạy agent** | Job: áp ánh xạ (MÃ) ⇒ 4 CSV RI ⇒ `chay_ri_thang` (engine + A1→A4) | máy + 4 agent |
| 5 | **Tiến độ**: CHO → CHAY → XONG / LOI(bước) | đọc sự kiện lô | — |
| 6 | **Đầu ra**: tải `ITL_ADJUST_<kỳ>.csv` (A–R = ITL raw · S–AT = Mapping 7 khối) · `…_NGUON.csv` · `CCR_<kỳ>.csv` · `BAO_CAO_<kỳ>.md` | đọc tệp `vai = ra` của lô | kế toán |

**Đo hôm nay:** bước 4 (từ RI trở đi) và bước 6 (ra tệp) đã có ở **dòng lệnh** (R0, gộp `7ae0917`); bước 1–3, 5 và mọi khâu trên web: **0 dòng mã** (grep `multipart|UploadFile|FormData|type=file` ở `fls/` + `tools/staging/app` = 0; `fls/nap_csv/` ⛔ có trên nhánh làm việc).

---

## 1. Soát 50 bước ISP v3.2.3 ⇒ 22 GIỮ (gộp vào 4 làn) · 28 HOÃN

### 1.1 GIỮ — gộp thành 4 làn + 3 việc gộp

| Làn | Bước ISP gộp vào | Rút gọn so với ISP |
|---|---|---|
| **O · gộp ngay** | `Q1` (R2 `KQ-402` ĐẠT 0·0) · `N0` (BG-408, đường nền ĐẠT; R1 làm sau) · `CHUOI` WO-387 ngoài ISP (R2 `KQ-390` ĐẠT; di trú đổi 0029) | MỘT cổng `--duong-nen` cho cả ba (≈ 32 ph — lượt 30/11 đo 1.892–1.978 giây) |
| **A · Chuẩn hoá tất định** (BE) | `AX1` · `AX2` · `AX3` · `AX5` + CLI `tools/chay_lo_goc.py` | AX1 dùng lại `phan_tich_ngay` · `suy_thu_tu_ngay` · `chuan_so` của `tools/ri_thang.py` (đã có, dòng 244 · 289 · 315). AX5 chỉ hai kết cục: **khớp đúng vân tay** ⇒ `DA_DUYET` · **khác** ⇒ `KHUON_MOI` kèm danh sách cột khác (⛔ Jaccard / `LECH_KHUON` riêng). AX3 giữ nguyên luật **đường độc lập** (⛔ import `anh_xa`/`quy_tac_dau`). |
| **B · A1 đề xuất ánh xạ** (AGENT) | `T1b` · `AX11` (rút) | Hồ sơ cột bằng MÃ + 3 dòng mẫu **che tiền** ⇒ mô hình trả JSON theo khuôn K1; canh *tập tiền ∩ lời gọi = ∅* ĐỎ `R-ANHXA-04`. AX11 rút về: **thiếu cột bắt buộc theo họ** (bank 6 · FPS 2 · H1000 KEY7 — Q4 chủ chốt) tính bằng MÃ, in trong báo cáo. Gọi qua `fls/agent/mo_hinh.py` (OpenRouter, slug ghim, ZDR) — ⛔ đường gọi mới. |
| **C · Lô + API + màn** (BE→FE) | `T2` · `T3` · `AX4` · `AX6` · `T4` · `AX8` · `AX9` · `J3` · `O3` | T2: di trú **0030** hai bảng chỉ-thêm `fls_lo_tep` (lo_id · vai `goc/ri/ra` · tên · sha256 · nội dung · actor · luc) + `fls_lo_su_kien` (trạng thái). AX4: **⛔ di trú 0035** — bản ánh xạ lưu vào kho config chỉ-thêm có sẵn `fls_cau_hinh_ban`/`fls_cau_hinh_dong` (`0027`, có actor · phiên bản · checksum), `bang = 'IX.ANHXA:<vân tay khuôn>'`. Tải tệp bằng **JSON** `{ten, noi_dung}` đọc ở trình duyệt (máy chủ `fls/api/cua.py` chỉ đọc thân JSON — ⛔ dựng bộ phân tích multipart). Màn: MỘT tệp `man_lo.js`, 6 khối ở §0. |
| **D · Job + kích từ web** (HẠ TẦNG) | `J1` · `J2` · `AX7` · `B1` (dùng lại R0) | Cloud Run Job `fls-staging-lo` theo đúng khuôn `chuoi_job.sh` (CHUOI): hai vai `fls_doc`/`fls_ghi`, mật khẩu từ Secret Manager, khoá OpenRouter `fls-staging-openrouter-key`. Hai chế độ `--buoc de_xuat` · `--buoc chay`. **Mới:** web SA gọi Run Admin API `jobs.run` có ghi đè đối số (CHUOI hôm nay chỉ chạy bằng `gcloud run jobs execute` từ Cloud Shell — `12_chay_chuoi.sh:134`) ⇒ thêm IAM vào script 01/02 + `13_job_lo.sh`. |

### 1.2 HOÃN — 28 bước (sang ISP v3.2.4 sau mốc)

| Bước | Vì sao hoãn được ở mốc này |
|---|---|
| `T1` (soát T1–T8 đủ) | R0 đã có nhận họ + bỏ cột cấm + ĐỎ có tên; bộ T1–T8 đủ làm sau |
| `T5` (nạp lô vào sổ `fls_itl`) | đầu ra ở mốc là **tệp** trong `fls_lo_tep`, ⛔ ghi sổ — đánh đổi có tên |
| `O1` · `O2a` | R0 đã xuất đúng khuôn `ITL Ledge` A–R + S–AT (46 cột) và CCR theo ngày |
| `T4b` · `J3` đầy đủ | màn C chỉ hiện trạng thái + số dòng theo họ |
| `R1a` · `R1b` · `R2` · `K1` · `O2b` | xem/sửa theo khối, ký lô/kỳ/bản — luồng chủ nêu 01/12 dừng ở "ra Mapping" |
| `H1` · `P1` | R0 đã nhận họ H1000/PLT; hai họ này **⛔ vào ô ITL nào** (`RI9-04`) |
| `A1` · `A2` · `G1` | A3 đề xuất ô + đo X1 — sau khi luồng chạy |
| `NF1` | `BAO_CAO_<kỳ>.md` của R0 đã in thời gian / ngày dữ liệu — đo ở lượt thật |
| `I1` | thay bằng lượt E2E trên staging (§3 bước 07:30) |
| `AX0` · `AX10` | đo 72 tab + chấm đề xuất trên khuôn giữ riêng — không chặn chạy |
| `AX12` · `AX13` · `AX14` · `AX15` | đủ/thiếu có phiên bản + gợi ý nguồn + Bổ sung tệp: ở mốc, **thiếu ⇒ báo, kế toán tải lô mới** |
| `VH1–3` · `LN1–2` | vòng học — sau I1 theo ISP |

Kiểm đếm: 22 giữ (3 đã/sắp gộp: R0 · N0 · Q1; 19 vào 4 làn kể cả B1 dùng lại) + 28 hoãn = **50** ✓.

---

## 2. Hợp đồng giao diện — phát CÙNG 4 WO để 4 làn chạy song song, ⛔ chờ nhau

**K1 · Bản ánh xạ (JSON, khai MỘT chỗ ở `fls/nap_csv/khuon_anh_xa.py`, làn A sở hữu, làn B/C/D import):**

```json
{
  "phien_ban_luoc_do": 1,
  "ho": "bank | fps | h1000 | plt",
  "hang_tieu_de": 1,
  "van_tay_khuon": "<sha256 của tên cột NFC·casefold·đúng thứ tự>",
  "cot": [
    {"ri": "Ngày chứng từ", "phep": "NGAY", "goc": "Transaction date", "thu_tu": "DM"},
    {"ri": "PS Nợ",         "phep": "SO",   "goc": "Debit"},
    {"ri": "Tài khoản",     "phep": "TRA",  "goc": "Source", "bang_tra": "<tên bảng tra — chủ cấp>"},
    {"ri": "Đơn vị tiền tệ","phep": "HANG", "gia_tri": "VND"}
  ],
  "quy_tac_dau": "SD-1 … SD-5",
  "bo": ["<cột gốc bỏ, gồm cột cấm>"],
  "ly_do": {"<cột RI>": "<một câu>"},
  "do_tin": {"<cột RI>": 0.0}
}
```

**K2 · Làn A:** `chuan_hoa(tep_goc: bytes, ban: dict) -> (csv_ri: str, doi_chieu: dict)`; `doi_chieu.ket ∈ {XANH, DO}` + luật `R-ANHXA-05/06/07/08/09`.
**K3 · Làn B:** `de_xuat(tep_goc: bytes, ten: str, ky: str, mo_hinh) -> dict` (K1, trạng thái `DE_XUAT`); chế độ GIẢ cho bài.
**K4 · Làn C ↔ D:** sự kiện lô `TAO · TAI_TEP · CHO_DE_XUAT · DE_XUAT_XONG · DUYET · CHO_CHAY · CHAY · XONG · LOI(<bước>)`; Job đọc `fls_lo_tep vai=goc`, ghi `vai=ri` và `vai=ra`; tuyến:
`POST /lo` · `POST /lo/{id}/tep` · `POST /lo/{id}/de-xuat` · `POST /lo/{id}/anh-xa/{van_tay}/duyet` · `POST /lo/{id}/chay` · `GET /lo/{id}` · `GET /lo/{id}/tep/{tep_id}`. Mọi tuyến khai trong `fls/api/bang_tuyen.py` (cổng `soi_bang_tuyen` · `kiem_bang_tuyen` có sẵn).

---

## 3. Lịch (giờ VN, 02/12) — time-box cứng, bàn giao đúng giờ dù dở

| Giờ VN | Việc | Ai |
|---|---|---|
| 02:00–02:45 | Gộp `Q1` + `CHUOI` + `N0` · MỘT cổng `--duong-nen` · phát 4 WO kèm K1–K4 | orchestrator |
| 02:00–05:00 | Dev 4 làn song song (A · B trên ngọn hiện tại; C · D trên ngọn đã gộp cục bộ Q1+CHUOI+N0) | 4 × fls-dev (Sonnet 5.5 · `high`) |
| **05:00 · M1** | **Dòng lệnh** `tools/chay_lo_goc.py --lo <tệp gốc> --anh-xa <json đã duyệt>` chạy GIẢ trên fixture tệp gốc ⇒ ITL_ADJUST + CCR | làn A + B |
| 05:00–06:00 | **R1 = vòng kiểm cuối** mỗi làn, chỉ phân loại CHẶN / NÊN SỬA | 4 × fls-test (`xhigh`) |
| 06:00–06:45 | Sửa **chỉ CHẶN**; NÊN SỬA vào sổ phát hiện | dev cùng phiên |
| 06:45–07:30 | Gộp 4 nhánh + MỘT cổng `--duong-nen` + `pg_migrate` (0030) + sinh lại ERD/DDL/bản đồ tầng bằng công cụ | orchestrator |
| 07:30–08:30 · **M2** | Chủ ở Cloud Shell: `03_dung_app.sh` (deploy) · `13_job_lo.sh` · thử fixture · rồi **4 tệp gốc thật tháng 9** qua màn: tải → duyệt ánh xạ → chạy → tải ITL/CCR | chủ |

**Đo khối lượng (Đ4):** 18 bước ISP thật sự phải làm (19 giữ trong 4 làn trừ B1 dùng lại) ước theo ISP **51–69 giờ-agent**; lát này cho **4 làn × 3 h = 12 giờ-làn** ⇒ nén **4,3–5,8 lần**. Chỉ làm được bằng cách cắt phạm vi trong mỗi bước như §1.1 và bỏ R2. [Inference] Khả năng đạt M2 đúng giờ **thấp hơn** M1; M1 là điểm dừng an toàn.

---

## 4. Rủi ro có tên

| # | Rủi ro | Đo / căn cứ | Giảm |
|---|---|---|---|
| RR1 | **Cột `Tài khoản` của RI lấy từ đâu** khi tệp gốc `Bank Transactions` chỉ có `Source` | khuôn đo `KHUON_RA` (`fls/adapters/sao_ke.py:56`) = `Transaction date · Description · Currency · Debit · Credit · Reference number · Source · Num · Check trùng`; `fls_source` (`0001_baseline.sql:115`) **⛔ có** cột tài khoản; grep luật `Source → TK` ở `docs/ITL/02_BA/*.md` + `fls/` + `tools/`: 0 | chủ cấp bảng tra `Source → Tài khoản` (phép `TRA`) — ⛔ để mô hình đoán (TK quyết định khoá ghép + hàng CCR) |
| RR2 | Tiêu đề thật của 4 tệp gốc **chưa có trong repo** | BG-404:64 *"Khi 4 tiêu đề thật về…"* | chủ gửi **chỉ hàng tiêu đề** ngay; fixture làn A/B dựng theo đó |
| RR3 | `H1350.Payroll` có thể là bảng rộng theo khoản | Q3 (BG-404:73): bảng rộng ⇒ kế toán khai bảng hạch toán | mốc này: H1000 ⇒ quyết D3 |
| RR4 | Thiếu H1000/PLT kỳ 2026-09 ⇒ R0 ĐỎ `R-MUON-01`, ⛔ ghi ITL/CCR | đo 30/11: 0 dòng H1000/PLT kỳ 2026-09 | quyết D3 |
| RR5 | Giới hạn sử dụng 5 giờ của tài khoản | lượt 30/11 09:26 UTC dừng R2 Q1 | dev `high`; 4 phiên dev + 4 phiên kiểm **lần lượt**, ⛔ 8 cùng lúc |
| RR6 | Job Cloud Run gọi `openrouter.ai`; `CanhDoc` chỉ cho tên máy kho + `openrouter.ai` | `chay_ri_thang.py` docstring | Job nối kho qua Auth Proxy `127.0.0.1` — làn D chạy thử lượt GIẢ trong Job trước |
| RR7 | Web SA chưa có quyền chạy Job | `12_chay_chuoi.sh` chạy Job bằng gcloud của chủ | làn D thêm vai Run (chạy có ghi đè) cho đúng một Job |
| RR8 | Orchestrator + mọi phiên con ở **tài khoản khác**, 0 lần đẩy từ 30/11 19:14:55 UTC | git: ngọn mới nhất trên 96 nhánh | quyết D7 |

---

## 5. Quyết định cần chủ (mỗi câu có khuyến nghị)

| # | Câu | Khuyến nghị | Nếu chọn khác |
|---|---|---|---|
| D1 | Mốc "sáng mai" | **02/12 08:30 VN** | 03/12 ⇒ thêm R2 cuối mỗi làn + T5 (ghi sổ) |
| D2 | Kiểm | **MỘT vòng R1 = vòng cuối**, chỉ CHẶN chặn gộp; R2 sau mốc | 2 vòng ⇒ M2 lùi ≈ 2 h |
| D3 | Thiếu H1000/PLT, ⛔ có bản trước | **CẢNH BÁO có tên, vẫn ra ITL/CCR** (hai họ này ⛔ vào ô ITL nào — `RI9-04`) | giữ ĐỎ ⇒ chủ phải có tệp H1000/PLT tháng < 2026-09 |
| D4 | Duyệt ánh xạ | **một nút Duyệt**, chỉ mở khi Σ XANH; quy tắc dấu hiện, ⛔ tick từng quy tắc | đủ AX9 ⇒ +1 h làn C |
| D5 | Nguồn FPS | **`PM_Unpivot` CSV dạng RI** (Q1 đã chốt `so-chi-pm` chỉ là tệp thử) | — |
| D6 | Lưu bản ánh xạ | **kho config có sẵn `fls_cau_hinh_ban/dong`**, ⛔ di trú 0035 | 3 bảng riêng ⇒ +1 h + sinh lại hiện vật |
| D7 | Ai điều phối đêm nay | **mở phiên orchestrator chạy theo tệp này ngay** (phiên cũ ở tài khoản khác đang nghỉ) | chờ phiên cũ ⇒ mốc trượt theo giờ nó được gọi lại |
| D8 | Chủ gửi ngay | **① hàng tiêu đề 4 tệp gốc · ② bảng tra `Source → Tài khoản`** | ⛔ có ⇒ làn A/B dựng theo khuôn đo `KHUON_RA`, RR1 còn mở ở lượt thật |
