# BG-368 — bàn giao `WO-367` · 4 agent Voi gọi mô hình qua **OpenRouter** + **fleet eval đa mô hình** tự động

| | |
|---|---|
| **Thuộc** | `WO-367` |
| **Phát bởi** | `fls-dev` · 2026-11-27 |
| **Nhận** | `fls-test` (R1 → `KQ-369`) · CHỦ (Cloud Shell — §A/§B) |
| **Nhánh** | `claude/bold-galileo-zukpaf-isp/OR` · nền `6f996cf` · mã đo **`78abf77`** (+ 1 commit tài liệu §F) |
| **Kho thật** | `KHONG_CHAM` (G0 BÓNG) · **0** lời gọi API thật từ phiên này (luật WO: CHỦ chạy) · **0** lệnh GCP |

**Một câu:** đường thứ tư `FLS_NHA_CUNG_CAP=openrouter` (`OpenRouterChat`, `POST https://openrouter.ai/api/v1/chat/completions` bằng `requests`, DỊCH sang khuôn Messages nội bộ) + chốt MỚI `FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1` + định tuyến `{"data_collection": "deny", "zdr": true}` ở MỌI lời gọi + USD lấy từ `usage.cost` OpenRouter trả (nhãn **THẬT**; thiếu ⇒ **ƯỚC**) + cấu hình mô hình MỘT chỗ `fls/agent/openrouter_mo_hinh.json` + `fleet_eval_voi.py --ma-tran` (ứng viên × bể A/B, chấm bằng MÃ) + script chủ `tools/staging/09_openrouter_agent.sh`. **AC-7 (cổng MCP) ⛔ làm** — AC-4 chứng minh fleet eval TỰ ĐỘNG được (§C).

## Nguồn đã tra (2026-11-27 — mạng phiên TỚI được `openrouter.ai`, 0 giả định ở URL/header/trường)

| hằng (mã) | nguồn | trích |
|---|---|---|
| `GOC_API_OPENROUTER` = `https://openrouter.ai/api/v1` + `/chat/completions` | `openrouter.ai/docs/api_reference/overview.md` | `fetch('https://openrouter.ai/api/v1/chat/completions', …)` |
| header `Authorization: Bearer <khoá>`; ⛔ gửi `HTTP-Referer`/`X-OpenRouter-Title` (tuỳ chọn, chỉ xếp hạng app) | `…/api_reference/authentication.md` · `overview.md` | *"Send one credential per request in the Authorization header as Bearer"* · *"Optional. Site URL for rankings"* |
| `DINH_TUYEN_OPENROUTER` = `provider: {"data_collection": "deny", "zdr": true}` | `…/guides/routing/provider-selection.md` · `…/guides/features/zdr.md` | `deny`: *"use only providers which do not collect user data"* · `zdr`: *"Restrict routing to only ZDR (Zero Data Retention) endpoints"* |
| ⛔ gửi `models` (rơi sang mô hình khác) | `…/guides/routing/model-fallbacks.md` | *"If the model you selected returns an error, OpenRouter will try to use the fallback model"* |
| `usage.cost` (USD THẬT) · `prompt_tokens` · `completion_tokens` · `prompt_tokens_details.cached_tokens` · `cache_write_tokens` | `…/cookbook/administration/usage-accounting.md` | *"`cost`: The total amount charged to your account"* · *"Full usage details are always included automatically"* (`usage: {include}` đã bỏ — ⛔ gửi) |
| `finish_reason` ∈ `tool_calls` · `stop` · `length` · `content_filter` · `error` ⇒ `DOI_FINISH` | `…/api_reference/overview.md` | *"OpenRouter normalizes each model's finish_reason to one of the following values"* |
| gửi lại `reasoning_details` NGUYÊN VẸN ở lượt sau | `…/guides/best-practices/reasoning-tokens.md` §Preserving Reasoning | *"Send the assistant turn back unmodified (including reasoning_details) plus the tool results"* |
| `TEN_LOI_OPENROUTER` 400/401/402/403/408/429/502/503 · `MA_THU_LAI` (⛔ 402) | `…/api_reference/errors-and-debugging.md` | *"402: … insufficient credits"* · *"429: You are being rate limited"* · *"503: no available model provider that meets your routing requirements"* · *"A 402 without the header is not a wait-and-retry case"* |
| lỗi giữa lúc sinh: HTTP 200 + `error` trong thân | cùng trang | *"errors during generation can still appear in the body of a 200 response"* |
| slug + giá + ngữ cảnh | `GET https://openrouter.ai/api/v1/models` (công khai) | **477** mô hình |
| điểm cuối ZDR mỗi slug | `GET https://openrouter.ai/api/v1/endpoints/zdr` (công khai) | **953** điểm cuối |
| `/api/v1/key` ⇒ `data.limit_remaining` (dùng ở 09) | `…/api/api-reference/api-keys/get-current-api-key.md` | `limit_remaining: 74.5` |

## A · Chủ làm gì, theo thứ tự (Cloud Shell `fp-a-project`)

**A0 · Đưa mã lên Cloud Shell bằng tarball** (máy Windows, PowerShell, bản sao `C:\Users\Admin\Downloads\FLS-i2`):
```powershell
cd C:\Users\Admin\Downloads\FLS-i2
git fetch origin claude/bold-galileo-zukpaf-isp/OR
git archive --format=tar.gz -o fls-or.tar.gz FETCH_HEAD
git rev-parse --short FETCH_HEAD        # ghi lại sha — mong = sha ở §F
```
Cloud Shell ⇒ menu ⋮ **Upload** ⇒ chọn `fls-or.tar.gz`, rồi:
```bash
rm -rf ~/fls-or && mkdir -p ~/fls-or && tar -xzf ~/fls-or.tar.gz -C ~/fls-or && rm ~/fls-or.tar.gz
cd ~/fls-or && python3 -m venv ~/.fls-agent-venv && ~/.fls-agent-venv/bin/pip install -q -r requirements.txt
```

| # | Việc | Mong | Gửi lại |
|---|---|---|---|
| **1** | Trả lời **C2** (§E) và bật ở `openrouter.ai/settings/privacy`: **tắt** mọi lựa chọn lưu prompt / cho huấn luyện; **bật** *ZDR* toàn tài khoản, chọn **"ZDR only"** (⛔ *Safety Retention*) | ảnh/ghi chú cài đặt | câu trả lời C2 |
| **2** | Tạo khoá ở `openrouter.ai/settings/keys` **có hạn mức** (vd 10 USD) · nạp credit | khoá chép vào clipboard — ⛔ dán chat | ⛔ gì |
| **3** | `export FLS_NHA_CUNG_CAP=openrouter` rồi `bash tools/staging/09_openrouter_agent.sh --project fp-a-project` — dán khoá khi hỏi (⛔ hiện chữ) | ① bật Secret Manager ② tạo `fls-staging-openrouter-key` ③ `secretAccessor` cho SA trên RIÊNG bí mật · BÁO CÁO **`KẾT: ĐẠT` — 14/14 mục có `mong`** = project · biến · khoá đọc được · ⛔ khoảng trắng · SA accessor · `/models` 200 · 2 slug còn · `/key` 200 · 2 mô hình × (HTTP 200 + mô hình trả về = slug ghim) · `usage.cost` đo được · ≤ trần 0,10 | khối `BÁO CÁO` |
| **4** | `bash tools/staging/09_openrouter_agent.sh --project fp-a-project --kiem` | như 3, ⛔ lệnh ghi | khối `BÁO CÁO` |
| **5** | §B (a) TẬP NHỎ ⇒ xem `usage.cost` + trang *Activity* OpenRouter ⇒ (b) bể A/B ⇒ (c) ma trận | `KẾT: ĐẠT` mỗi bước | 3 tệp report (CHỈ số) |

> ĐỎ có tên ở 3/4 ⇒ đọc nguyên nhân in cạnh mục: `HTTP 402 — HẾT CREDIT` (nạp) · `HTTP 429 — GIỚI HẠN TỐC ĐỘ` (đợi, chạy lại) · `HTTP 401 — khoá sai` (`--doi-khoa`) · `HTTP 503 — ⛔ nhà cung cấp ZDR + deny nào phục vụ` (cài đặt privacy chặn hết — kiểm bước 1) · `HTTP 400 — yêu cầu sai` (thử `--max-tokens 64` — §G giả định #1).

## B · Khối lệnh e2e (Cloud Shell) — dán nguyên

```bash
cd ~/fls-or && PY=~/.fls-agent-venv/bin/python
export PYTHONUTF8=1 FLS_NHA_CUNG_CAP=openrouter FLS_CHO_GOI_API=1
export OPENROUTER_API_KEY="$(gcloud secrets versions access latest --secret=fls-staging-openrouter-key --project=fp-a-project)"
export FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1     # ⛔ đặt trước khi trả lời C2 — đây là lời XÁC NHẬN của người vận hành
unset ANTHROPIC_API_KEY FLS_GCP_PROJECT FLS_CLAUDE_WORKSPACE_ID

# ── bể giữ riêng NGOÀI repo (như BG-360 §B — giữ nguyên nếu ~/fls_heldout đã có) ──
export FLS_HELDOUT_NOI_DUNG=$HOME/fls_heldout
[ -f ~/.fls_muoi_be ] && export FLS_MUOI_BE=$(cat ~/.fls_muoi_be)
# (dựng lại: xem BG-360 §B — `tools/dung_be_giu_rieng.py --doc-song`)

# ── (a) TẬP NHỎ (12 ca dựng + ≤ 20 ca bể B) — TRẦN 2 USD ──
$PY tools/vong_that_voi.py --that --tran-usd 2 --ghi
#   mong: exit 0 · "**KẾT: ĐẠT**" · "| đường gọi thật | `openrouter` (OpenRouter — bên thứ ba …" · "Sau tập nhỏ (a): N lời gọi · ~X USD THẬT (usage.cost …)"

# ── (b) BỂ A/B (A2.04, Opus 5.5) — CHỈ sau khi xem chi phí (a) ──
$PY tools/vong_that_voi.py --that --be --tran-usd 6 --ghi

# ── (c) FLEET EVAL ĐA MÔ HÌNH — ma trận ứng viên × bể A/B (ứng viên = câu C1; vắng ⇒ 2 slug mặc định) ──
$PY tools/fleet_eval_voi.py --ma-tran --that --tran-usd 4 --tran-usd-mo-hinh 2 --ghi
#   thêm ứng viên C1: --ung-vien anthropic/claude-opus-5.5,anthropic/claude-sonnet-5.5,openai/gpt-6.2-sol
#   mong: exit 0 · "**KẾT: ĐẠT**" · mỗi ô có số · cột "USD + nguồn" = "THẬT (usage.cost OpenRouter trả)"

unset OPENROUTER_API_KEY
```
- Nhật ký lời gọi THẬT ghi LUÔN ở `docs/ITL/06_Agent/nhat_ky/` (CHỈ số + vân tay) — kể cả lượt DỪNG giữa chừng. **⛔ commit từ Cloud Shell**: gửi lại nội dung `.md`.
- Trần chặn lời gọi **KẾ** (⛔ cắt lời đang chạy — `AG2-R1-03`): một lời lớn có thể vượt trần một chút.

## C · Bảng AC → bằng chứng

| AC | Mong | Kết | Bằng chứng |
|---|---|---|---|
| **AC-1** đường `openrouter` | `DUONG_OPENROUTER` ∈ `DUONG_HOP_LE`; adapter dịch đúng hợp đồng; `openai` có adapter qua OR; khoá ⛔ repo/log/argv/báo cáo; biến vắng ⇒ `anthropic` | **ĐẠT** | `tests/agent/test_mo_hinh_openrouter.py` (36 bài · máy chủ GIẢ `127.0.0.1`, HTTP THẬT qua `requests`): vòng tool_use trọn 2 chiều + gửi lại `reasoning_details` · chuỗi 4 agent qua OR ⇒ A4 **4/4** · 7 mã HTTP ⇒ `LoiApi` CÓ TÊN, ⛔ `message`/khoá/số TK · 429/503 thử lại, 402 ⛔ · lỗi giữa lúc sinh / mô hình ≠ ghim / `arguments` hỏng ⇒ `LoiApi` **sau** khi ghi nhật ký · khoá ⛔ ở `repr`/thuộc tính/nhật ký/thân · grep **hình khoá** ngoài `tests/` = **0** tệp (bằng chứng dương: mẫu thấy khoá GIẢ ở `tests/`). Nghiệm thu `KQ-357`: xanh trọn (§F) |
| **AC-2** chốt + chi phí | thiếu từng chốt ⇒ 0 lời gọi; `provider` ZDR+deny mỗi lời; USD có nhãn nguồn | **ĐẠT** | 3 chốt × 3 chế độ che = **9** bài + `--that` vắng: mỗi bài đếm `tt.yeu_cau` trên MÁY CHỦ = **0** · `provider == {"data_collection": "deny", "zdr": true}` ở **2/2** lời · `usage.cost` ⇒ `THẬT` (= giá × token của máy chủ giả), bỏ `cost` ⇒ `ƯỚC`; `tong_nhat_ky.nguon_usd = {THẬT: 1, ƯỚC: 1}` · trần TỔNG + trần MÔ HÌNH chặn lời KẾ. Đường API giữ **12** khoá nhật ký |
| **AC-3** ma trận mô hình | MỘT chỗ; mặc định slug THẬT; ⛔ `google/*` | **ĐẠT** | `fls/agent/openrouter_mo_hinh.json`: vai `lam` = `anthropic/claude-opus-5.5` · `auditor` = `anthropic/claude-sonnet-5.5` (tra `/models` 27/11); giá **8/8** ô khớp `BANG_GIA` Claude API (hai nguồn); cả hai có điểm cuối ZDR (`amazon-bedrock` · `google-vertex/global`). Bài: ⛔ `google/` · bí danh `~…`/`latest` · biến thể `:nitro`/`:batch` · ngoài danh mục ⇒ `CamGoiThat`, 0 lời gọi · đổi vai trong tệp ⇒ agent đổi slug, ⛔ sửa mã |
| **AC-4** fleet eval tự động | ma trận ứng viên × bể; chấm ⛔ bằng mô hình; report 1 trang + so ngược; trần tổng + mô hình; nhật ký mọi lối thoát | **ĐẠT** | `fleet_eval_voi.py --ma-tran` · `tests/agent/test_fleet_ma_tran_openrouter.py` (10 bài): lượt GIẢ **trọn** 3 ứng viên × bể A/B = **6/6** ô chạy, 12 lời gọi, KẾT ĐẠT · phá luật của MỘT mô hình ⇒ CHỈ hàng ấy đổi, yêu cầu gửi đi giống nhau trừ `model` (chấm = MÃ `_cham_mu`) · trần TỔNG ⇒ ô sau `bo_qua` có tên (1 lời lọt) · trần MÔ HÌNH ⇒ chỉ mô hình ấy dừng · 402 ở một ô ⇒ ô khác vẫn chạy · thiếu chốt ⇒ mọi ô ĐỎ, **0** lời · nhật ký **3/3** lối thoát (trả về · ô lỗi · `KeyError` chưa lường). Lượt CLI GIẢ thật (bể vắng ⇒ `dung`): `KẾT: ĐẠT`, 4 lời |
| **AC-5** script chủ | Secret Manager + binding mức bí mật; `--kiem` có `mong`, ĐỎ hai chiều, 402/429 có TÊN | **ĐẠT** | `tools/staging/09_openrouter_agent.sh` · `tests/agent/test_09_openrouter_agent.py` (**33** bài sau vòng sửa R2 — đo `--collect-only`; lúc BG đầu 19, sau R1 21 — gcloud+curl GIẢ có trạng thái): dựng từ trống ⇒ **14/14** · khoá qua STDIN (`read -s` ⇒ `printf \| gcloud … --data-file=-`), argv mọi lệnh chứa **0** lần khoá · binding MỨC BÍ MẬT (0 lệnh `projects add-iam-policy-binding`) · chạy lại ⛔ nhân đôi · `--kiem` 0 lệnh ghi · 6 phép phá ⇒ ĐÚNG tập mục ĐỎ (accessor · 402 + "HẾT CREDIT" · 429 + "GIỚI HẠN TỐC ĐỘ" · mô hình ≠ ghim · vượt trần · slug mất khỏi `/models`) + khoá sai ⇒ `/key` 401 có tên · biến NCC vắng · `--khong-goi-thu`. **Chọn tệp MỚI** (⛔ mở rộng 06): lý do ở đầu script |
| **AC-6** cổng | `--duong-nen` ĐẠT · `kiem_tai_lieu` · `lint-imports` 11 · `quet_pii_repo` 0 · `requirements.txt` đủ | xem §F | `requests` đã có (dòng 6, ghi thêm WO-367); `test_phu_thuoc_agent.py` xanh |
| **AC-7** cổng MCP | — | **BỎ** (orchestrator 27/11, lời chủ *"dựng MCP trước, cho phép kết nối tài khoản claude vào FLS"* ⇒ tách sang **`WO-371`**, nhánh `isp/MCP`; tin trước đòi AC-7 bắt buộc đã THU HỒI) | ⛔ `tools/mcp_openrouter/` · ⛔ `.mcp.json`. Lõi nhập được cho WO-371: §I |

## D · Bảng đột biến (phá → chạy bài canh → cắn → trả nguyên; sha tệp trước = sau)

Chạy bằng script ngoài repo (scratchpad `dot_bien.py`): mỗi phép thay ĐÚNG 1 chỗ (mẫu khớp ≠ 1 lần ⇒ ĐỎ ⛔ đo được), chạy `pytest -x` tệp canh, trả byte gốc, `assert` sha256 trước = sau. **16/16 CẮN** (lượt đầu 15/16 — M16 SỐNG SÓT ⇒ thêm bài tĩnh `test_tinh__khoa_hoi_bang_read_s__qua_STDIN_gcloud` ⇒ chạy lại: cắn).

| # | Tệp | Phá | Bài canh cắn | Kết |
|---|---|---|---|---|
| M1 | `fls/agent/mo_hinh.py` | `DINH_TUYEN_OPENROUTER` bỏ `data_collection: deny` | `test_AC2_moi_loi_goi_mang_dinh_tuyen_ZDR_va_deny` | CẮN |
| M2 | `mo_hinh.py` | bỏ chốt `FLS_OPENROUTER_DU_LIEU_XAC_NHAN` | `test_AC2_thieu_moi_chot…` | CẮN |
| M3 | `mo_hinh.py` | ⛔ đọc `usage.cost` (luôn ƯỚC) | `test_AC2_usd_THAT_tu_usage_cost…` | CẮN |
| M4 | `mo_hinh.py` | bỏ cấm `google/*` | `test_AC3_cam_google…` | CẮN |
| M5 | `mo_hinh.py` | bỏ trần MÔ HÌNH | `test_AC2_tran_TONG_va_tran_MO_HINH…` | CẮN |
| M6 | `mo_hinh.py` | ⛔ gửi lại `reasoning_details` | `test_AC1_vong_tool_use_tron…` | CẮN |
| M7 | `mo_hinh.py` | nhận mô hình trả về ≠ ghim | `test_AC1_loi_giua_luc_sinh__mo_hinh_khac_ghim…` | CẮN |
| M8 | `mo_hinh.py` | `MA_THU_LAI` thêm 402 | `test_AC1_429_thu_lai_roi_DAT__402_KHONG_thu_lai` | CẮN |
| M9 | `tools/fleet_eval_voi.py` | trần TỔNG ⛔ dừng các ô sau | `test_AC4_tran_TONG…` | CẮN |
| M10 | `fleet_eval_voi.py` | ⛔ ghi nhật ký khi ngoại lệ chưa lường | `test_AC4_THAT_nhat_ky_tren_MOI_loi_thoat` | CẮN |
| M11 | `tools/staging/09_openrouter_agent.sh` | binding mức PROJECT thay mức bí mật | `test_dung_tu_trong…` | CẮN |
| M12 | `09_…sh` | 402 ⇒ câu chung "lỗi" | `test_DO_HAI_CHIEU…[402]` | CẮN |
| M13 | `tools/chay_agent_voi.py` | nhật ký cùng giây ghi đè (`OR-02`) | `test_AC4_THAT_nhat_ky…` | CẮN |
| M14 | `fls/agent/report.py` | `NGUON_THAT = ("anthropic",)` (`OR-01`) | `test_AC1_chuoi_4_agent…` | CẮN |
| M15 | `fleet_eval_voi.py` | số máy chủ GIẢ mang nhãn THẬT | `test_AC4_luot_GIA_TRON…` | CẮN |
| M16 | `09_…sh` | `read -r -s` ⇒ `read -r` (khoá hiện màn hình) | lượt 1: ⛔ SỐNG SÓT (STDIN ống ⛔ vọng) · lượt 2: `test_tinh__khoa_hoi_bang_read_s…` | CẮN |

## E · Câu chủ (Dev ⛔ tự quyết)

**C1 · ứng viên fleet eval** — slug THẬT còn hiệu lực (`GET /api/v1/models` 2026-11-27), giá USD / 1M token vào · ra, ngữ cảnh, điểm cuối ZDR (`/endpoints/zdr`). Hôm nay `ung_vien` = 2 dòng đầu. Chủ chọn ⇒ Dev thêm vào `ung_vien` (hoặc chạy `--ung-vien …`).

| slug | vào | ra | ngữ cảnh | ZDR | ghi chú |
|---|---|---|---|---|---|
| `anthropic/claude-opus-5.5` | 4 | 20 | 1.000.000 | bedrock · vertex | ⭐ mặc định agent LÀM |
| `anthropic/claude-sonnet-5.5` | 2 | 10 | 1.000.000 | bedrock · vertex | ⭐ mặc định Auditor |
| `anthropic/claude-haiku-5.5` | 0,10 | 0,50 | 1.000.000 | bedrock · vertex | rẻ nhất họ Anthropic |
| `anthropic/claude-fable-5.2` | 8 | 40 | 1.000.000 | **0** | ⚠ 0 điểm cuối ZDR ⇒ `zdr: true` sẽ **503** — ⛔ dùng được với chốt hiện hành |
| `openai/gpt-6.2-sol` | 2 | 10 | 1.050.000 | azure | OpenAI mới nhất, giá ngang Sonnet |
| `openai/gpt-6.2-sol-pro` | 2 | 10 | 1.050.000 | azure | |
| `openai/gpt-6.2-astra` | 8 | 40 | 1.050.000 | azure | hạng cao nhất OpenAI |
| `openai/gpt-6.1-terra` | 1 | 5 | 1.050.000 | azure | |
| `openai/gpt-6-luna` | 0,10 | 0,50 | 1.050.000 | azure | rẻ nhất |

Ngoài bảng (có trong `/models`, ⛔ vào danh mục): bản cũ `anthropic/claude-opus-5`, `-4.8`, `-4.7`… · `openai/gpt-5.x` (một số hết hạn **2026-12-11**) · biến thể `:batch` (⛔ ghim — đổi định tuyến/giá) · bí danh `~anthropic/claude-*-latest`, `~openai/gpt-*-latest` (⛔ ghim). Thêm slug ngoài bảng = Dev tra lại `/models` + `/endpoints/zdr` rồi thêm dòng danh mục (có review).

**C2 · dữ liệu qua bên thứ ba** — với chế độ che `mo` (chủ 23/11), OpenRouter nhận NGUYÊN VĂN nội dung sổ (số TK, tên người, tiền) rồi chuyển tới nhà cung cấp gốc (Bedrock / Vertex / Azure). Mã ép `zdr: true` + `data_collection: "deny"` ở mỗi lời (⇒ chỉ điểm cuối ZDR). Chủ xác nhận: ① chấp nhận dữ liệu đi qua OpenRouter · ② đã **tắt** lưu prompt / huấn luyện và bật **ZDR only** ở `openrouter.ai/settings/privacy` (*Safety Retention* cho phép lưu để chống lạm dụng — tài liệu: *"If you haven't chosen, self-serve accounts allow Safety Retention"*) · ③ khoá có **hạn mức** chi. Chỉ sau đó đặt `FLS_OPENROUTER_DU_LIEU_XAC_NHAN=1`.

## F · Cổng (dán thật — container cloud, cụm PG 16 cổng **5436**)

Đo trên commit mã **`78abf77`** (commit sau chỉ thêm §F này — tài liệu).

| cổng | kết | dán |
|---|---|---|
| `--duong-nen --cong 5436` (MỘT lần, một mình) | **ĐẠT** | toàn bộ `12 failed, 5426 passed, 2 xfailed, 14 errors in 1471.97s` · `[ĐẠT] … tập đỏ + XFAIL = đường nền: 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5454 bài (mong ≥ 5454) · skipped 0 · deselected 0` · web `3 failed, 687 passed` · `[ĐẠT] … 3 = 3 node id … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT — mọi phép kiểm khớp mong` |
| sàn | **5454** (toàn bộ) · **690** (web) | `pytest --collect-only` ⇒ `5454 tests collected` · `tests/web` ⇒ `690`; = 5389 + **65** bài mới (36 + 10 + 19). Ghim ở `tools/dung_moi_truong_isp.sh` + `tests/test_dung_moi_truong_isp.py` CÙNG commit |
| `git status --porcelain` NGAY sau đường nền | **0** dòng | bộ bài ⛔ để lại tệp (nhật ký GIẢ đi `tmp_path` — conftest `AG3-R1-02`) |
| `kiem_tai_lieu.py` | **ĐẠT** | `✅ cong tai lieu DAT — va no da do duoc that (544 file, 3186 bang, 1000 o ngay, 104 ma QD)` |
| `lint-imports` | **ĐẠT** | `Contracts: 11 kept, 0 broken.` |
| `quet_pii_repo.py` | **ĐẠT** | `[ĐẠT] 0 chỗ số TK cá nhân · 0 tệp` |
| grep HÌNH KHOÁ OpenRouter ngoài `tests/` | **0** tệp | mẫu tiền tố + ≥ 16 ký tự; bằng chứng dương: mẫu thấy khoá GIẢ trong `tests/agent/test_mo_hinh_openrouter.py` |
| `tests/agent` + `tests/nghiem_thu` (trước đường nền) | 3 ĐỎ **có sẵn** | `3 failed, 461 passed, 2 xfailed` — cả 3 (`kq019 … SO_THAT …` · `kq021 … SO_THAT …` · `kq041 … so_that …`) đều trong `docs/ITL/03_Dev/isp-3.1/DUONG_NEN.md` (kho 5436 rỗng); `test_kq357_…` (19/27 khoá biến vắng ⇒ `anthropic`) **xanh trọn** |
| lượt CLI GIẢ `fleet_eval_voi.py --ma-tran` (bể vắng) | **ĐẠT** | `**KẾT: ĐẠT**` · 2 ứng viên × bể `dung` · 4 lời tới máy chủ 127.0.0.1 · cột USD nhãn `GIẢ` |
| **sau vòng sửa KQ-369** — `--duong-nen --cong 5436` trên **`9459d94`** | **ĐẠT** | toàn bộ `12 failed, 5448 passed, 2 xfailed, 14 errors in 1476.97s` · `[ĐẠT] … 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5476 bài (mong ≥ 5476) · skipped 0 · deselected 0` · web `3 failed, 687 passed` · `[ĐẠT] … 3 = 3 … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT`. Sàn **5476 / 690** (thu thập thật, ghim cùng commit). `git status --porcelain` sau đường nền = **0**. `lint-imports` 11 kept · `quet_pii_repo` 0 · hình khoá ngoài `tests/` 0 tệp · `kiem_tai_lieu` ĐẠT |
| **sau vòng sửa KQ-370** — `--duong-nen --cong 5436` trên **`b08de5b`** | **ĐẠT** | toàn bộ `12 failed, 5470 passed, 2 xfailed, 14 errors in 1528.76s` · `[ĐẠT] … 28 = 28 node id (trong đó XFAIL 2 = 2 · thêm 0 · bớt 0) · chạy 5498 bài (mong ≥ 5498) · skipped 0 · deselected 0` · web `3 failed, 687 passed` · `[ĐẠT] … 3 = 3 … chạy 690 bài (mong ≥ 690)` · `══ KẾT: ĐẠT`. Sàn **5498 / 690** (thu thập thật, ghim cùng commit). `git status --porcelain` sau đường nền = **0** (chạy MỘT mình — ⛔ đột biến song song). `lint-imports` 11 kept · `quet_pii_repo` 0 · hình khoá ngoài `tests/` 0 tệp · `kiem_tai_lieu` ĐẠT |

## G · Giả định CHƯA kiểm (cần lời gọi THẬT — chủ chạy §A3)

1. **`max_tokens` 16 + `reasoning.effort=low`** ở lời gọi thử của 09 đủ để Opus/Sonnet 5.5 (*reasoning mandatory* theo `/models`) trả 200. Sai ⇒ mục HTTP ĐỎ có tên "yêu cầu sai" ⇒ `--max-tokens 64`.
2. **`model` trả về** = slug ghim hoặc `canonical_slug` (`…-20260921`). Ví dụ tài liệu trả đúng slug yêu cầu; nếu OpenRouter trả dạng khác ⇒ `LoiApi … ≠ ghim` CÓ TÊN (⛔ nhận im lặng) — 09 đo mục này trước khi chạy agent.
3. **Tool calling Opus 5.5 qua Chat Completions** khi điểm cuối là Bedrock/Vertex (ZDR) — máy chủ giả theo đúng khuôn tài liệu; hành vi thật (vd. khối `reasoning_details` mã hoá bắt buộc gửi lại) mới đo được ở §B(a).
4. **`effort` adapter = `medium`** (như WO-355) — `/models` nói mặc định OpenRouter cho Opus/Sonnet 5.5 là `high`; ta đặt RÕ.

## H · Sổ phát hiện (10 cột)

| # | Mã | Mức | Tệp:dòng | Hiện tượng | Đo | Nguyên nhân | Sửa | Bài canh | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `OR-01` | NÊN SỬA | `fls/agent/report.py` `NGUON_THAT` | adapter thật `anthropic-vertex` · `anthropic-google-cloud` (WO-359) bị report in *"bản phát lại sinh bằng mô hình GIẢ — 0 lượt API thật"* | `ten` adapter ∈ `NGUON_THAT`: **1/3** đường thật trước sửa (chỉ `anthropic`) | danh sách cứng từ WO-355, ⛔ cập nhật khi thêm lớp | `NGUON_THAT` = tên MỌI adapter thật (4) | `test_OR01_report_nhan_MOI_adapter_that_la_THAT` (đọc `ten` từ chính các lớp) · đột biến M14 | ĐÃ SỬA |
| 2 | `OR-02` | NÊN SỬA | `tools/chay_agent_voi.py` `ghi_nhat_ky` | hai lượt THẬT trong cùng giây ⇒ tệp nhật ký sau GHI ĐÈ tệp trước (mất dấu vết tiền) | bài ma trận 3 lượt ⇒ **1** tệp trước sửa · **3** sau | tên tệp theo giây | hậu tố `-2`, `-3`… | `test_AC4_THAT_nhat_ky_tren_MOI_loi_thoat` · M13 | ĐÃ SỬA |
| 3 | `OR-03` | GHI NHẬN | `tools/staging/09_openrouter_agent.sh` (bản nháp) | tệp đáp `-o dap_<slug>` — slug có `/` ⇒ curl ⛔ ghi được ⇒ `000` | bài 09 dựng-từ-trống: 4 mục gọi thử ĐỎ `000` | slug `hãng/tên` | tên tệp theo chỉ số | `test_dung_tu_trong…` | ĐÃ SỬA (trước commit) |
| 4 | `OR-04` | GHI NHẬN | `tests/agent/test_mo_hinh_openrouter.py` (bản nháp) | bài grep tiền tố khoá cắn **câu biên bản** của `WO-367` (Đ2); lần 2 xanh trên **tập rỗng** vì tệp chưa track (Đ3) | 1 tệp WO · 0 tệp tests | đếm chữ trần · `git grep` bỏ tệp chưa track | mẫu HÌNH KHOÁ + `--untracked` + bằng chứng dương | chính bài ấy | ĐÃ SỬA (trước commit) |
| 5 | `OR-05` | GHI NHẬN | `fls/agent/openrouter_mo_hinh.json` | `anthropic/claude-fable-5.2` **0** điểm cuối ZDR | `/endpoints/zdr` 27/11 | nhà cung cấp chưa ZDR | ⛔ vào `ung_vien`; ghi ở C1 | `test_AC3_cau_hinh_MOT_cho…` (ứng viên phải có ≥ 1 ZDR) | MỞ (chủ C1) |

## I · API lõi nhập được (cho `WO-371` bọc thành công cụ MCP — ⛔ nhân đôi logic)

Mọi logic nằm ở hàm/lớp thuần; `argparse` chỉ ở `main*`. ⭐ Vòng sửa `OR-R1-03`: khối dưới chạy **NGUYÊN VĂN** (bài `test_OR_R1_03_API_lo_i_chay_NGUYEN_VAN…` trích đúng khối này từ tệp BG và chạy nó) — bản trước của mục này dẫn `OpenRouterChat(… thay_cho=None)` ⇒ mọi ô `CamGoiThat`, 0 lời.

```python
import sys; sys.path.insert(0, "tools")            # chạy từ gốc repo
import fleet_eval_voi as fe
kq = fe.chay_ma_tran_tron(["anthropic/claude-opus-5.5", "anthropic/claude-sonnet-5.5"], be=None, that=False, tran_usd=2.0)
dat, ly_do = fe.ket_ma_tran(kq["o"])               # Đ5: (ĐẠT?, lý do ĐỎ)
trang = fe.md_ma_tran(kq, truoc=None)              # report MỘT trang, CHỈ số
assert dat and kq["nhat_ky"]["so_goi"] == 4, ly_do
print(f"KQ §I: {'ĐẠT' if dat else 'ĐỎ'} · {kq['nhat_ky']['so_goi']} lời")
```
`that=True` ⇒ OpenRouter thật (chốt đọc `os.environ`; đường ≠ openrouter ⇒ `fe.DuongSai`; slug sai/0 ZDR ⇒ `fe.UngVienSai` — cả hai 0 byte); nhật ký mọi lối thoát, đường dẫn ở `kq["tep_nhat_ky"]`. Đo: bài `tests/agent/` gọi thẳng các hàm này (⛔ qua CLI) — `test_fleet_ma_tran_openrouter.py` gọi `chay_ma_tran` · `ket_ma_tran`; `test_mo_hinh_openrouter.py` gọi `OpenRouterChat` · `tao_that` · `loi_slug_openrouter`.

| công cụ MCP dự kiến | gọi | ở đâu |
|---|---|---|
| liệt kê mô hình | `ma_tran_openrouter()` ⇒ `{vai, ung_vien, mo_hinh: {slug: {canonical, ngu_canh, gia_usd_1m, diem_cuoi_zdr}}}` · `bang_gia_openrouter()` · `loi_slug_openrouter(slug)` (None = hợp lệ; ⛔ `google/*`, bí danh, biến thể, ngoài danh mục) | `fls/agent/mo_hinh.py` |
| gọi một mô hình | `OpenRouterChat(mo_hinh_openrouter(slug), co_that=True, tran_usd=…, tran_usd_mo_hinh=…, nhat_ky=nk, moi_truong=None, goc_api=GOC_API_OPENROUTER).goi(yeu_cau)` — `yeu_cau["model"]` = **slug** (gửi mã nội bộ như `claude-opus-5-5` thì phải truyền `thay_cho=` mã ấy — `dung_ncc_ma_tran` làm sẵn) — chốt chạy TRONG `__init__` (thiếu ⇒ `CamGoiThat` có tên, 0 byte); lỗi ⇒ `LoiApi`/`VuotTran` có tên; `nk` = list `NhatKyGoi` (CHỈ số + vân tay); `tong_nhat_ky(nk)` | `fls/agent/mo_hinh.py` |
| chạy + chấm một ô (ca × mô hình) | `chay_vong(ten, luat, "mo", ca, dap_an, ncc=adapter)` ⇒ đi qua `chuoi.chay_skill` (cổng skill + che) + `_cham_mu` (MÃ ↔ đáp án; ⛔ mô hình chấm). Bể: `be_ma_tran(Path hoặc None)` ⇒ `({bể: (ca, dap_an)}, nhãn)` | `tools/fleet_eval_voi.py` (nhập: `sys.path` thêm `tools/`, như bài thử) |
| chạy vòng fleet | **`chay_ma_tran_tron(ung_vien, be, that=, tran_usd=, tran_usd_mo_hinh=)`** ⇒ `kq` (khối trên) — hoặc tầng dưới: `chay_ma_tran(ung_vien, be_ds, dung_ncc_ma_tran(tran_usd, tran_usd_mo_hinh, moi_truong, goc_api), nk)` (`dung_ncc_ma_tran` gắn `thay_cho` = mã nội bộ A2) · `ket_ma_tran(o)` ⇒ `(ĐẠT?, lý do)` (Đ5; ma trận rỗng HOẶC 0 ô ⇒ ĐỎ) | `tools/fleet_eval_voi.py` |
| báo cáo vòng | `md_ma_tran(kq, truoc)` (một trang, CHỈ số) · tệp `docs/ITL/05_FleetEval/vong/MA_TRAN_OPENROUTER.{md,json}` | `tools/fleet_eval_voi.py` |
| nhật ký tiền thật | `chay_agent_voi.ghi_nhat_ky({"_": vỏ có .nhat_ky}, nhãn, loi=…)` — ⛔ ghi đè cùng giây (`OR-02`) | `tools/chay_agent_voi.py` |

⚠ Cho WO-371: ô ma trận (`chay_ma_tran`) hôm nay trả CHỈ số đếm/điểm/USD — ⛔ nội dung ca; `cham` chi tiết theo ca có trong `chay_vong(...)["cham"]` (mã ca + điểm, ⛔ nội dung giao dịch). Máy chủ GIẢ `tools/openrouter_gia.py::may_chu_gia()` dùng lại được cho bài MCP (⛔ khoá thật).

## J · Vòng sửa sau R1 `KQ-369` (một lượt — orchestrator 28/11)

R1 `KQ-369` @ `d70f9e0`: **ĐẠT CÓ ĐIỀU KIỆN** — 0 CHẶN · 5 NÊN SỬA · 4 GHI NHẬN (sổ `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_OR.md`). Chủ chạy THẬT từ ngọn `isp/OR` từ 28/11 ⇒ **⛔ đổi hành vi mặc định**: slug mặc định · chốt · trần · đường dẫn tệp ra GIỮ NGUYÊN (bằng chứng: bài cũ 65/65 xanh ⛔ sửa một dòng assert nào, trừ ghim sàn; BÁO CÁO 09 vẫn **14** mục có `mong`; `MA_TRAN_OPENROUTER.json` giữ đúng tập khoá — `tep_nhat_ky` ⛔ ghi vào tệp).

| Mã | Sửa | Ở đâu | Bài canh (mới) | Đột biến |
|---|---|---|---|---|
| `OR-R1-01` | 402 + `limit_source = openrouter_in_flight_budget` + `Retry-After` ⇒ đợi rồi thử lại (chặn bởi `max_retries`, chờ ≤ 30 s/lần); hết lượt ⇒ `LoiApi` tên RIÊNG **"NGÂN SÁCH ĐANG CHẠY (in-flight budget)"**; thiếu `Retry-After` ⇒ ⛔ thử lại (tài liệu). 402 trơn GIỮ "HẾT CREDIT", ⛔ thử lại | `mo_hinh.py` `NGUON_402_DANG_CHAY` · `_la_402_dang_chay` · `_ten_loi` | `test_OR_R1_01_…` ×3 (thử lại rồi ĐẠT · hết lượt tên riêng · thiếu header ⛔ thử lại) | V1 · V2 · V3 CẮN |
| `OR-R1-02` | `goi()` của 09: `-w` một lần, `\|\| true`, ⛔ đúng 3 chữ số ⇒ `000`; thêm mục tên cho `/models` ≠ 200. Lối thử `FLS_OPENROUTER_GOC_API_THU` CHỈ nhận `http://127.0.0.1:<cổng>` (khoá ⛔ bị lái đi máy khác) | `tools/staging/09_openrouter_agent.sh` | `test_OR_R1_02_curl_THAT_vao_cong_dong_127_0_0_1_1…` (curl HỆ THỐNG, ⛔ giả: mỗi mục `'000'`, **0** lần `000000`, ≥ 4 lần tên "tới được openrouter.ai") · `…loi_thu_chi_nhan_127_0_0_1` | V4 · V5 CẮN |
| `OR-R1-03` | Lõi ma trận ra khỏi closure `main_ma_tran(argparse)`: `dung_ncc_ma_tran(...)` (gắn `thay_cho`) + `chay_ma_tran_tron(...)` (kiểm ứng viên ⇒ `UngVienSai`, đường ⇒ `DuongSai`, nhật ký mọi lối thoát, trả `kq`); `main_ma_tran` chỉ còn vỏ in/ghi. §I viết lại thành khối python | `tools/fleet_eval_voi.py` · §I | `test_OR_R1_03_API_lo_i_chay_NGUYEN_VAN…` (trích khối ```python của §I từ CHÍNH tệp BG, chạy ở tiến trình riêng) · `…chay_ma_tran_tron__khong_argparse__nhat_ky_THAT` | V6 CẮN |
| `OR-R1-04` | 4 đột biến sống sót của R1 nay có bài cắn: **N1** chốt giá trị `"0"`/`"true"`/`"yes"`/`" 1"` ⇒ `CamGoiThat`, 0 byte (cả `FLS_CHO_GOI_API`) · **N4** `cached_tokens` ⇒ `token_vao` = pt − cache, USD ƯỚC đúng công thức · **N5** ma trận rỗng ⇒ ĐỎ tên "0 ứng viên"; có ứng viên mà **0 ô** ⇒ ĐỎ tên "0 ô" (lỗ Đ3 MỚI, đã vá trong `ket_ma_tran`) · **N9** `finish_reason=error` ⇒ `LoiApi` (+ vẫn ghi nhật ký) | bài · `ket_ma_tran` | `test_OR_R1_04_N1…` (8) · `…N4…` · `…N5…` · `…N9…` | N1 · N1b · N4 · N5 · N5b · N9 CẮN (N5b sống sót lượt đầu vì hai chốt chồng nhau ⇒ siết bài đòi đúng tên) |
| `OR-R1-05` | `loi_slug_openrouter` từ chối slug có `diem_cuoi_zdr == []` (vì mọi lời gửi `zdr: true`) ⇒ `--ung-vien …fable-5.2` ⇒ ĐỎ có tên, **0** byte; CLI exit 2 | `mo_hinh.py` | `test_OR_R1_05_…` ×2 (adapter + ma trận/CLI; luật đúng danh mục: 0 ZDR ⇔ bị chặn, 9/9 slug) | V7 CẮN |
| `OR-R1-06` *(GHI NHẬN — rẻ, đã sửa)* | `FLS_CHO_GOI_API` + `FLS_OPENROUTER_DU_LIEU_XAC_NHAN` KIỂM LẠI ở MỖI `goi` (gỡ giữa lượt ⇒ 0 lời thêm); bỏ `self._mt` — chỉ giữ hàm đọc (closure) ⇒ `repr(vars(adapter))` ⛔ khoá | `mo_hinh.py` | `test_OR_R1_06_…` | V8 · V9 CẮN |
| `OR-R1-07` *(GHI NHẬN — một phần)* | tên `LoiApi` lỗi mạng/hết giờ nói rõ **"tiền của lời này CHƯA RÕ, xem trang Activity OpenRouter"** (đi vào dòng `loi` của nhật ký vòng). Số vượt trần tối đa: trần chặn lời KẾ ⇒ một lời Opus 5.5 vượt tối đa `max_tokens` 16.000 × 20 USD/1M = **0,32 USD** phần ra + phần vào (tập nhỏ ~2–3 nghìn token ⇒ ~0,01 USD) | `mo_hinh.py` · đây | `test_OR_R1_07_…` (curl `127.0.0.1:1`) | V10 CẮN |
| `OR-R1-08` *(GHI NHẬN — chủ)* | ⛔ sửa mã được: tài liệu `zdr.md` *"`zdr: true` … follows the same account and guardrail choice"* ⇒ **mã ⛔ ép được "ZDR only"**; chỉ cài đặt tài khoản (bước A1: chọn **"ZDR only"**, ⛔ *Allow Safety Retention*). Chủ ghi ảnh cài đặt ở KQ chủ | §A1 · §E C2 | — | — |
| `OR-R1-09` *(GHI NHẬN)* | §C AC-5 sửa **18 ⇒ 19** bài (lúc BG đầu); sau vòng này `test_09` = **21** | §C | — | — |

**Đột biến vòng này: 16/16 CẮN** (lượt đầu 15/16 — N5b ⇒ siết bài; chạy lại cắn). Cách chạy như §D (bản sao byte, sha trước = sau, `git status` ⛔ đổi).

**Cổng sau vòng sửa:** xem §F dòng «sau vòng sửa KQ-369».

## K · Vòng sửa sau R2 `KQ-370` (một lượt — orchestrator 29/11)

R2 `KQ-370` @ `e3083f4`: **TRƯỢT nhẹ** — 0 CHẶN · 1 NÊN SỬA · 2 GHI NHẬN; `OR-R1-01…05` đóng 5/5. Kèm `OR-THAT-01` từ lượt THẬT đầu của chủ (29/11: 24 lời · 0,66688 USD THẬT). Mặc định GIỮ: slug · chốt · trần · đường dẫn tệp ra; bài cũ 87/87 ⛔ sửa assert nào (trừ ghim sàn); BÁO CÁO 09 vẫn 14 mục có `mong`. Mỗi bài mới được chứng minh ĐỎ trên mã TRƯỚC khi sửa (lượt đầu: **8** bài ĐỎ — 3 URL độc lọt · `Retry-After: -1` · tên 402 · 2 bài nhãn USD · `localhost`), rồi xanh sau sửa.

| Mã | Sửa | Ở đâu | Bài canh (mới) | Đột biến |
|---|---|---|---|---|
| `OR-R2-01` *(NÊN SỬA — bảo mật)* | Lối thử `FLS_OPENROUTER_GOC_API_THU` so KHỚP TRỌN `^http://(127\.0\.0\.1\|localhost):[0-9]{1,5}/api/v1$` (ASCII, phân biệt hoa thường) ⇒ ⛔ userinfo `@` · ⛔ truy vấn/mảnh · ⛔ khoảng trắng · ⛔ IPv6 · ⛔ hoa · ⛔ thiếu cổng; ngoài lối thử CHỈ `https://openrouter.ai/api/v1` (cứng). **Đính chính §J**: câu *"khoá ⛔ bao giờ bị lái tới máy khác"* SAI ở `9459d94` (đo R2: `http://127.0.0.1:1@evil.example/…` lọt); đúng từ vòng này. Phía Python: **0** chỗ đọc URL gốc từ biến môi trường (grep `environ…GOC_API\|BASE_URL\|base_url` trên `fls/` `tools/` = 0) — `goc_api` chỉ là THAM SỐ | `tools/staging/09_openrouter_agent.sh` | `test_OR_R2_01_loi_thu_PHAN_TICH_CHAT__tu_choi` ×**10** (userinfo · `127.0.0.1.evil` · `[::1]` · `HTTP://` · `LOCALHOST` · khoảng trắng đuôi · `openrouter.ai.evil` · `evil.example` · `?x=@evil` · thiếu cổng ⇒ exit 2, **0** lệnh gcloud chạy) · `…dung_dang__duoc_nhan` ×2 | W1 · W2 · M13 CẮN |
| `OR-THAT-01` *(NÊN SỬA — từ lượt THẬT)* | Nhãn chi phí `vong_that_voi.py` đi theo NGUỒN TỪNG LỜI: toàn THẬT ⇒ *"USD THẬT: usage.cost OpenRouter trả ở N/N lời"* + cột **USD THẬT** (0 chữ "ƯỚC"); trộn ⇒ HAI cột **USD THẬT \| USD ƯỚC**; toàn ƯỚC ⇒ ƯỚC. Đường GCP/khoá API GIỮ "USD là ƯỚC". `tong_nhat_ky` thêm `usd_theo_nguon` (CHỈ đường openrouter) | `tools/vong_that_voi.py` `_nhan_nguon_usd` · `_bang_chi_phi` · `mo_hinh.tong_nhat_ky` | `test_OR_THAT_01_24_loi_THAT__muc_chi_phi_0_chu_UOC` · `…tron__TACH_hai_cot` · `…duong_khac_GIU_chu_UOC` | W5 · W6 CẮN |
| `OR-R2-02` *(GHI NHẬN — đã sửa)* | **M3** chờ chặn TRONG [0, 30] s (`Retry-After: -1` trước đây ⇒ `time.sleep(-1)` ném `ValueError` ra ngoài `LoiApi` — lỗi THẬT, nay vá) · **M5** `cache_write_tokens` ⛔ vào `token_vao` · **M8** report JSON qua `--ghi` đúng 8 khoá (⛔ `tep_nhat_ky`) · **M12** `dung_ncc_ma_tran(tran)` ⇒ trần mô hình = trần tổng. **M11** (`goi()` của 09 nhận chuỗi bất kỳ) ⛔ thêm bài: curl `-w '%{http_code}'` chỉ in 3 chữ số, ca đo được duy nhất (`000`) đã có bài — xấp xỉ tương đương, ghi nhận | `mo_hinh.py` · `fleet_eval_voi.py` | `test_OR_R2_02_M3…` ×3 (3600 · −1 · `abc`) · `…M5…` · `…M8…` · `…M12…` | M3 · M3b · M5 · M8 · M12 CẮN |
| `OR-R2-03` *(GHI NHẬN)* | (a) §C AC-5: số bài `test_09` nay **33** (ghi kèm lịch sử 19 → 21 → 33). (b) 402 in-flight THIẾU `Retry-After` ⇒ tên riêng *"OpenRouter ⛔ gửi Retry-After ⇒ ⛔ thử lại tự động … chạy lại sau"* (⛔ còn mách "đợi Retry-After"); có header ⇒ giữ tên cũ. (c) ghi nhận của R2 (đường nền đỏ vì chạy đột biến song song) — ⛔ việc của mã | §C · `mo_hinh.py` `TEN_402_DANG_CHAY_THIEU_HEADER` | `test_OR_R2_03_b_…` | W4 CẮN |

**Đột biến vòng này: 11/11 CẮN** (W1 · W2 · M13 · M3 · M3b · M5 · M8 · M12 · W4 · W5 · W6), cách chạy như §D, cây ⛔ đổi sau chạy.

**Cổng sau vòng sửa:** §F dòng «sau vòng sửa KQ-370».

