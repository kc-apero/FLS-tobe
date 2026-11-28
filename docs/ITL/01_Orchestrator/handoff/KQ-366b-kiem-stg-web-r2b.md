# KQ-366b — R2b NHẸ STG-WEB *(soát vòng sửa tích hợp STG-WEB × AG3 — `BG-364` §13, gộp `4018560`, ngọn `6f1fb51`)*

| | |
|---|---|
| **Phán quyết** | **`ĐẠT`** — **0 CHẶN · 0 NÊN SỬA · 2 GHI NHẬN** *(`STG-WEB-R2b-01…02`; sổ `docs/ITL/04_Test/review/SO_PHAT_HIEN_ISP-3.1_STG-WEB.md` v0.3)* |
| **Kiểm bởi** | `fls-test` *(phiên cloud · cụm PG **5445**)* · 2026-11-28 |
| **Kiểm ở** | `isp/STG-WEB` @ `6f1fb51` + cây gộp thử `thu/STG-WEB` *(nhánh làm việc `63f2e1a` ⊕ `isp/STG-WEB`; commit cục bộ `f8e1c29`, ⛔ đẩy)* |
| **Chạm** | `KHONG_CHAM` — ⛔ sửa mã · ⛔ GCP |

## 1 · Bài canh `KHAI_BINDING_DU_AN` — 3 chiều **3/3**
Nền `tests/staging/test_iam_dieu_kien.py` = **3/3** xanh *(mẫu số: 3 script khai — 01 · 03 · 06)*. Tự phá trên cây, `git checkout` trả nguyên *(`git status` = 0)*:

| Chiều | Phá | Kết |
|---|---|---|
| script MỚI chưa khai | thêm `99_moi.sh` có `projects add-iam-policy-binding … --condition=None` | **ĐỎ** |
| bỏ cờ | `--condition=None` ở `01` *(1 chỗ)* · `03` *(1)* · `06` *(3)* | **ĐỎ** ×3 |
| khai thừa | thêm `07_link_web.sh` vào hằng | **ĐỎ** |

⚠ `07`/`08` có **0** chỗ `--condition=None` *(không có binding mức dự án)* ⇒ phép "bỏ cờ ở 07/08" **rỗng** *(Đ3)*; hai script ấy được canh bằng chiều "chưa khai"/"khai thừa", không bằng "bỏ cờ".

## 2 · Xung đột gộp — giải đúng
Gộp sạch *(0 `<<<<<<<` ở README)*. README tiêu đề `01 → 02 → 03 → 04 → 05 → 08 → 07 → UAT` · hàng `05`·`08`·`07` đủ · UAT **v0.5** · changelog UAT đủ **cả hai** dòng `v0.5` *(`WO-363` + SONG)*. **Hàng `06` ⛔ có** ở bất kỳ bên nào *(`grep -c 06_vertex` README: nhánh làm việc 0 · STG-WEB 0 · gộp 0)* ⇒ không phải lỗi gộp, ghi `R2b-01`. Nhãn `v0.5` lặp + thứ tự `v0.5 · v0.4 · v0.5` ⇒ `R2b-02`.

## 3 · Cây gộp thử
- `--duong-nen --cong 5445` **một lần sạch**: `12 failed · 5457 passed · 2 xfailed · 14 errors` ⇒ tập đỏ + XFAIL **28 = 28** *(XFAIL 2 = 2 · thêm 0 · bớt 0)* · chạy **5485** = sàn. Web **3 = 3** *(690 bài)*.
- `kiem_tai_lieu` K1–K6 **ĐẠT** *(549 file · 3203 bảng)* · `lint-imports` **11 kept · 0 broken** · `quet_pii_repo` **0**.
- ⚠ **Lượt đầu bị bỏ — tự mình làm bẩn:** lượt đầu bị ngắt để lại CSDL mồ côi `fls_kq351_b_801` ⇒ `DROP ROLE fls_admin` đỏ ⇒ **thêm 61** *(89 vs 28)*. Xoá mồ côi, chạy lại.

## 4 · GHI NHẬN → backlog *(⛔ chặn gộp)*
- `R2b-01` README ⛔ có hàng bước `06_vertex_agent.sh`.
- `R2b-02` changelog UAT hai dòng `v0.5` xen `v0.4`.

**Mức:** CHẶN 0 · NÊN SỬA 0 · GHI NHẬN 2 ⇒ gộp STG-WEB được.
