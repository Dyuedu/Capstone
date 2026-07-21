# ADR-BOOKING — Mô hình dịch vụ (service line items) 3 tầng + hợp đồng sinh từ dữ liệu + tài chính tracking-only

**Status:** `Proposed` (chờ review GiapPQ + owner Booking)
**Date:** 2026-07-19
**Deciders:** GiapPQ, Claude (AI-assisted)
**Context tags:** #booking #contract #service-items #catalog #operation-plan #finance
**Liên quan:** `ADR-ALT-03` (contract template clauses), `ADR-PLATFORM-catalog-data-model-and-booking-snapshots` (snapshot), `ADR-OPPLAN-state-machine-and-seed` (seed vận hành), `businessflow.md` §GĐ1/GĐ2/GĐ3, §8.1

> Nguồn chuẩn: `businessflow.md`. ddl-auto:none → SQL tay `database/sql-reference/V*.sql`.

---

## Tóm tắt vấn đề

Điều khoản dịch vụ trong hợp đồng (ví dụ "ĐIỀU 3: CHẤT LƯỢNG DỊCH VỤ") trộn nhiều loại: thứ **lặp có cấu trúc** (5 xe, 5 HDV), thứ **lặp-nhưng-biến-thiên** (bữa sáng, buffet chè xôi, mũ lưỡi trai, vé vào cửa), thứ **đặc biệt theo địa điểm/hợp đồng**, và **nghĩa vụ pháp lý 2 bên** (prose). Cần trả lời: mô hình hóa đến đâu là **vừa** — đủ để vận hành nhắc việc được mà không bóp booking cứng nhắc; Sale nhập kiểu gì (tay/tái dùng); tài chính (cọc/hoàn tiền) model đến đâu.

## Quyết định

### D1 — Mô hình dịch vụ 3 TẦNG (structure theo consumer, không theo đầy đủ)

Nguyên tắc: **chỉ structure khi có workflow/gate/máy hạ nguồn cần đọc**. Bias under-structure (nâng line-item lên cột sau này rẻ; gỡ cột ép sai đắt).

| Tầng | Dùng cho | Lưu ở |
|---|---|---|
| **1. Cột + gate** | bất biến mọi tour + nuôi gate/seed/tài chính: sĩ số, đơn giá, cọc, #xe+loại, #HDV, #tracker, ngày, đón/trả, bảo hiểm-fact, **#người lớn đi kèm** | `booking_versions`, `booking_version_vehicles`, `booking_itinerary_items` |
| **2. Line item (catalog-backed)** | dịch vụ lặp-biến-thiên + đuôi dài: bữa ăn, buffet, mũ, vé, thuyết minh viên | `booking_additional_items` (nới rộng — §D2) |
| **3. Clause/text** | nghĩa vụ 2 bên, điều khoản đặc biệt, loại trừ prose | `contracts.clauses`, `contract_template_clauses`, `other_info`/`special_requirements` |

### D2 — Nới `booking_additional_items` thành "service line item" + catalog tái dùng

`booking_additional_items` hiện `(name, quantity, unit_price NOT NULL)` — chỉ tả add-on CÓ GIÁ. Nới:

```sql
ALTER TABLE booking_additional_items
    ADD COLUMN IF NOT EXISTS category varchar(30) NOT NULL DEFAULT 'OTHER',   -- MEAL/TICKET/GIFT/STAFF/MEDIA/EXPERIENCE/OTHER
    ADD COLUMN IF NOT EXISTS unit varchar(20) NOT NULL DEFAULT 'PER_TRIP',    -- PER_STUDENT/PER_TRIP/PER_GROUP
    ADD COLUMN IF NOT EXISTS included boolean NOT NULL DEFAULT true,          -- true=bao gồm, false=loại trừ (VAT...)
    ADD COLUMN IF NOT EXISTS ops_relevant boolean NOT NULL DEFAULT false,     -- true → sinh task vận hành
    ADD COLUMN IF NOT EXISTS conditional_note varchar(300),                   -- "nếu có"
    ADD COLUMN IF NOT EXISTS catalog_item_id uuid,                            -- nullable → cho phép dòng custom
    ADD COLUMN IF NOT EXISTS note varchar(500);
ALTER TABLE booking_additional_items ALTER COLUMN unit_price DROP NOT NULL;   -- item miễn phí/bao gồm

CREATE TABLE IF NOT EXISTS service_item_catalog (
    id uuid PRIMARY KEY,
    name varchar(200) NOT NULL,
    category varchar(30) NOT NULL DEFAULT 'OTHER',
    default_unit varchar(20) NOT NULL DEFAULT 'PER_TRIP',
    default_ops_relevant boolean NOT NULL DEFAULT false,
    status varchar(20) NOT NULL DEFAULT 'ACTIVE',   -- ACTIVE/INACTIVE
    created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL
);
```

**Cách Sale nhập:** chọn từ `service_item_catalog` (autocomplete) → tự đổ thành line item, Sale chỉnh qty/note/price; hoặc gõ **dòng custom** (catalog_item_id null). Dòng custom lặp nhiều → Manager **curate** vào catalog (pattern `ADR-BOOKING-catalog-data-completeness`). Catalog là giàn giáo TÙY CHỌN — line không bắt buộc trỏ catalog (giữ escape hatch).

### D3 — Số người lớn đi kèm là CỘT (nuôi gate sức chứa)

Thêm `booking_versions.accompanying_adults_count int NOT NULL DEFAULT 0`. "Miễn phí 5 phụ huynh/cô giáo" là **con số** vì người lớn ngồi xe → capacity gate (BR-32) + headcount ngày đi đọc nó. Đây là ví dụ "promote line-item → cột khi có consumer". (Miễn phí về giá thì vẫn có thể ghi 1 line item STAFF included=true để render hợp đồng, nhưng con số dùng cho gate nằm ở cột này.)

### D4 — Hợp đồng SINH TỪ dữ liệu có cấu trúc (không phải ngược lại)

Placeholder mới `{{danh_sach_dich_vu}}` render các line item (nhóm theo included/excluded) vào hợp đồng. Sale nhập dịch vụ **một lần** ở line item → tự chảy vào (a) hợp đồng và (b) vận hành. Prose không có đối tác cấu trúc (nghĩa vụ 2 bên) ở lại clause. Diff-clause (ADR-ALT-03) bắt hợp đồng có điều khoản đặc biệt → TM duyệt.

### D5 — Cầu nối vận hành: `ops_relevant` → prep task (chi tiết ở OPPLAN-EDS-002)

Khi CONFIRMED, seed các line `ops_relevant=true` → `operation_prep_tasks` (checkbox + status + due_offset → **remind được**). Cấu trúc TỐI THIỂU để remind = line item linh hoạt + `title` + `quantity` + cờ `ops_relevant` — **không** cần cột riêng cho từng loại dịch vụ. Kể cả dòng custom, nếu `ops_relevant=true` vẫn thành task remind được.

### D6 — Tài chính: tracking-only, tách Commitment / Record / Policy

- **Commitment** (đã có): `deposit_amount/percent`, đơn giá × sĩ số.
- **Record**: nới `transactions` (hiện chỉ amount/type/contract_id) thêm `occurred_at`, `reason`, `created_by_account_id`, `note`.
- **Thời điểm cọc** ("cọc hôm sau vs lúc ký"): **KHÔNG enforce** (EX-05 tracking-only). Cọc = 1 `transaction` có ngày; thời điểm chỉ là ngày bản ghi. Tùy chọn `expected_deposit_date` để NHẮC, không chặn.
- **Hoàn tiền** ("cách tính có thể đổi"): **KHÔNG hard-code công thức**. MVP: refund = `transaction` type REFUND nhập tay + reason + occurred_at; chính sách hoàn nằm ở **clause**. Nâng cao (tùy chọn): bảng `cancellation_policy` per-contract (tier ngày-trước→%) hệ **gợi ý** số hoàn, người xác nhận. Nguyên tắc: **enforce không gì về tiền thương lượng; ghi lại mọi thứ kèm audit.**

## Hệ quả

**Tích cực:** Sale tái dùng nhanh + linh hoạt đuôi dài; hợp đồng & vận hành cùng 1 nguồn; vận hành nhắc việc được mà booking chỉ "chặt vừa"; tài chính linh hoạt, an toàn audit.
**Trade-off:** thêm bảng catalog + prep_tasks + nới 2 bảng; cần curate catalog để không phình rác (giống catalog destination/activity).

## Phương án đã loại
- Cột riêng cho mỗi loại dịch vụ (bữa sáng, mũ...) → cứng nhắc, vỡ với đuôi dài.
- Tất cả để free text trong hợp đồng → vận hành phải đọc prose, không remind được (chính nỗi lo stakeholder).
- Hard-code công thức hoàn tiền → sai vì chính sách biến thiên theo hợp đồng.

## Tài liệu cần cập nhật theo ADR này
- **Booking (owner Booking/DuyHV):** EDS-001/EDS-002_Frontend_Sales — service line item + catalog + `{{danh_sach_dich_vu}}` + `accompanying_adults_count` + nới `transactions`. (Liệt kê ở đây; do owner Booking thực hiện.)
- **Operation Plan (GiapPQ):** OPPLAN-EDS-000/002 (`operation_prep_tasks` + seed + READY), TDD-002 — đã cập nhật kèm ADR này.
- **businessflow.md:** §8 decision log + §GĐ1/GĐ2/GĐ3.
