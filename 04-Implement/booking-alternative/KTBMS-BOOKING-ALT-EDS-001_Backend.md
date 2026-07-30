# KTBMS-BOOKING-ALT-EDS-001 — Backend Spec (Luồng Booking Alternative / Kênh OFFLINE)

| Field | Value |
| --- | --- |
| **Document ID** | `KTBMS-BOOKING-ALT-EDS-001` |
| **Parent** | `KTBMS-BOOKING-ALT-EDS-000_Overview.md` |
| **Version** | `1.0` |
| **Date** | `2026-07-29` |
| **Status** | ✅ **IMPLEMENTED** — luồng hợp đồng chính đang chạy (ADR-ALT-02/03). Đối chiếu `ContractController`/`ContractServiceImpl`, `ContractStatus`, `Contract.clauses/variables/templateVersion` trong `features/booking`. |
| **ADR gốc** | `ADR-ALT-01`, `ADR-ALT-02`, `ADR-ALT-03` |
| **Extends** | `KTBMS-BOOKING-EDS-001_Backend.md` — chỉ mô tả delta |

---

## 1. Thay đổi Entity

### 1.1 `Booking` (`features.booking.entity`)

| Thay đổi | Chi tiết |
| --- | --- |
| Thêm field | `@Enumerated(STRING) @Column(name = "channel", nullable = false, length = 20)` `BookingChannel channel = BookingChannel.ONLINE;` |
| Enum mới | `BookingChannel { ONLINE, OFFLINE }` |
| Không đổi | `schoolRepresentativeProfileId` giữ NOT NULL (điểm mấu chốt của ADR-ALT-01 Option B) |

### 1.2 `SchoolRepresentativeProfile` (`features.identity.entity`) — ⚠️ cần auth-dev sign-off

| Thay đổi | Chi tiết |
| --- | --- |
| Nới ràng buộc | `@OneToOne(optional = false)` → `optional = true`; `@JoinColumn(nullable = false)` → `nullable = true` (unique giữ nguyên — Postgres cho nhiều NULL) |
| Thêm field | `@Column(name = "created_by_account_id") UUID createdByAccountId;` (audit: sale nào tạo profile managed) |
| Ngữ nghĩa | profile managed ⇔ `account IS NULL` (suy diễn, không thêm cờ) |

### 1.3 `BookingVersion`

| Thay đổi | Chi tiết |
| --- | --- |
| Thêm field | `decisionSource` (`ProposalDecisionSource { SCHOOL_ONLINE, SALES_RECORDED, CONTRACT_SIGNED }`, nullable — chỉ set khi version rời SENT); `decisionNote` (String 1000); `decidedAt` (Instant) |

### 1.4 `Contract` + `ContractStatus`

| Thay đổi | Chi tiết |
| --- | --- |
| `ContractStatus` mới | `DRAFT, PENDING_REVIEW, APPROVED_FOR_SIGNING, SIGNED, REJECTED` (bỏ `SUBMITTED`, `APPROVED` — ánh xạ dữ liệu cũ §5) |
| Thêm field | `templateVersion` (int); `clauses` (JSONB — mảng `{sortOrder, heading, body, editable, required}` snapshot từ template, body còn nguyên placeholder); `variables` (JSONB — map placeholder → giá trị merge từ booking/version) |
| Tiền điều kiện đổi | `attachSignedFile`: yêu cầu `APPROVED_FOR_SIGNING` (thay vì `DRAFT`); khi đính xong → `SIGNED` |

### 1.5 `ContractTemplate` + bảng clause mới

| Entity | Fields |
| --- | --- |
| `ContractTemplate` (sửa) | thêm `version` (int, NOT NULL), `status` (`ContractTemplateStatus { DRAFT, ACTIVE, RETIRED }`), `createdAt/updatedAt`; unique `(name, version)` |
| `ContractTemplateClause` (mới, bảng `contract_template_clauses`) | `id, template (ManyToOne), sortOrder, heading (200), body (text — chứa {{placeholder}}), editable (boolean), required (boolean)` |

## 2. State machine amendments (`BookingStateMachineImpl`)

Nguyên tắc giữ nguyên: state machine là nơi DUY NHẤT đổi `Booking.status`; guard theo `channel` đặt ở **service layer** (state machine chỉ biết role), tránh phình signature.

| # | Thay đổi rule | Ghi chú |
| --- | --- | --- |
| 1 | THÊM `PROPOSAL_SENT → ACCEPTED (PROPOSAL_ACCEPTED, SALES_STAFF)` | chỉ service gọi khi `channel==OFFLINE && contract SIGNED` (contract-as-acceptance) |
| 2 | THÊM `PROPOSAL_SENT → IN_CONSULTATION (PROPOSAL_REJECTED, SALES_STAFF)` | proxy-reject, service guard `channel==OFFLINE` + lý do bắt buộc |
| 3 | GIỮ `ACCEPTED → CONFIRMED (TOUR_CONFIRMED, SALES_STAFF)` | không còn là "skip tạm" — trở thành bước 2 của finalize OFFLINE và đường auto-approve ONLINE (ADR-ALT-02); cập nhật comment |
| 4 | GIỮ nguyên các rule SCHOOL_REPRESENTATIVE hiện có | luồng ONLINE không đổi |

`finalize` (OFFLINE) = 2 transition tuần tự (rule 1 rồi rule 3) trong 1 `@Transactional`, mỗi transition tự ghi `BookingStatusHistory`.

## 3. API Spec (delta)

### 3.1 Identity feature (vị trí chờ auth-dev xác nhận)

| Method & Path | Mô tả | Quyền |
| --- | --- | --- |
| `POST /api/v1/managed-schools` | Tạo trường managed: `{name, addressLine, phone, email?, contact: {fullName, positionTitle, contactPhone, contactEmail?}}` → tạo `School` (status PENDING_VERIFICATION) + `SchoolRepresentativeProfile` (account null, createdByAccountId = actor). Chạy dedupe key trước, trùng → 409 kèm school hiện có | SALES_STAFF, TOUR_MANAGER, ADMIN |
| `GET /api/v1/managed-schools?query=` | Tìm trường (mọi status) để chọn-trước-tạo-sau | như trên |

### 3.2 Booking feature

| Method & Path | Mô tả | Quyền |
| --- | --- | --- |
| `POST /api/v1/bookings` (sửa) | Body thêm `channel` (optional, default ONLINE). `channel=OFFLINE`: bắt buộc `schoolRepresentativeProfileId` (profile managed hoặc thường), actor phải là SALES_STAFF, gán `salesStaffProfileId = actor`, KHÔNG round-robin | SALES_STAFF (OFFLINE) |
| `PATCH /api/v1/bookings/{id}/record-rejection` (mới) | Body `{reason}` (bắt buộc). Guard: booking OFFLINE + actor là sale sở hữu + version SENT tồn tại → version VOID (`decisionSource=SALES_RECORDED`), transition rule 2 | SALES_STAFF |
| `PATCH /api/v1/contracts/{id}/submit-review` (mới, thay `submit`) | Chạy diff clause (§4): sạch + dưới ngưỡng + ONLINE → `APPROVED_FOR_SIGNING` luôn; ngược lại → `PENDING_REVIEW` | SALES_STAFF |
| `PATCH /api/v1/contracts/{id}/approve` (đổi ngữ nghĩa) | `PENDING_REVIEW → APPROVED_FOR_SIGNING` (duyệt NỘI DUNG trước ký) | TOUR_MANAGER |
| `PATCH /api/v1/contracts/{id}/reject` (đổi ngữ nghĩa) | `PENDING_REVIEW → DRAFT` + lý do (sale sửa tiếp — không còn REJECTED cụt) | TOUR_MANAGER |
| `PATCH /api/v1/contracts/{id}/signed-file` (sửa) | Tiền điều kiện `APPROVED_FOR_SIGNING`; sau khi đính → `SIGNED` | SALES_STAFF |
| `PATCH /api/v1/contracts/{id}/finalize` (sửa) | Yêu cầu `SIGNED`. OFFLINE: 2 transition (§2). ONLINE: giữ `ACCEPTED → CONFIRMED`. Cả 2: tạo OperationPlan (idempotent, như hiện tại) | SALES_STAFF |
| `GET /api/v1/contracts/{id}/export` (mới) | Trả file `.doc` (HTML-styled, Phase 1) render server-side từ `clauses + variables`; header `Content-Disposition` | SALES_STAFF, TOUR_MANAGER |
| `PATCH /api/v1/contracts/{id}/clauses` (Phase 2) | Sale sửa clause `editable=true` khi DRAFT | SALES_STAFF |
| `POST/GET/PATCH /api/v1/contract-templates...` (Phase 2) | CRUD template versioned, activate/retire, validate placeholder catalog | TOUR_MANAGER, ADMIN |

`POST /api/v1/booking-versions/{id}/contracts` (createDraft) sửa: luôn chọn template ACTIVE mới nhất (hoặc `contractTemplateId` chỉ định), snapshot clauses + resolve variables; **xoá nhánh `generateContentFromBooking()`**.

> **Amendment 2026-07-19 (ADR-BOOKING-service-line-items):** thêm placeholder **`{{danh_sach_dich_vu}}`** vào placeholder catalog (`ContractTemplateService.PLACEHOLDER_CATALOG` + ADR-ALT-03) — render từ `booking_additional_items` (service line items), nhóm theo `included` (bao gồm / không bao gồm), mỗi dòng "tên ×qty (đơn vị) [ghi chú/điều kiện]". Clause seed "NỘI DUNG CHUYẾN THAM QUAN" nên chèn `{{danh_sach_dich_vu}}` dưới `{{danh_sach_hoat_dong}}`. `variables` resolve thêm key này khi createDraft.

## 4. Diff clause & routing (thuật toán)

```
normalize(s) = trim + collapse whitespace
deviates(contract) =
  ∃ clause c của contract: c.body ≠ template_clause[c.sortOrder].body (theo template_version của contract)
  ∨ số lượng/thứ tự clause khác template
  ∨ ∃ template_clause required=true không còn trong contract
needsReview(contract, booking) = deviates(contract) ∨ totalValue > NGƯỠNG ∨ booking.channel == OFFLINE
```

Kết quả diff trả trong `ContractResponse.deviatedClauseIndexes` để màn TM highlight.

## 5. Migration references (chạy tay trên dev DB — dự án không dùng Flyway)

**`V20__offline_channel_and_managed_profiles.sql` (reference):**

```sql
ALTER TABLE bookings ADD COLUMN channel VARCHAR(20) NOT NULL DEFAULT 'ONLINE';
ALTER TABLE school_representative_profiles ALTER COLUMN account_id DROP NOT NULL;
ALTER TABLE school_representative_profiles ADD COLUMN created_by_account_id UUID;
ALTER TABLE booking_versions ADD COLUMN decision_source VARCHAR(30);
ALTER TABLE booking_versions ADD COLUMN decision_note VARCHAR(1000);
ALTER TABLE booking_versions ADD COLUMN decided_at TIMESTAMPTZ;
-- Backfill audit cho version cũ đã rời SENT (ONLINE):
UPDATE booking_versions SET decision_source = 'SCHOOL_ONLINE' WHERE status IN ('ACCEPTED','VOID');
```

**`V21__contract_templates_clauses.sql` (reference):**

```sql
ALTER TABLE contract_templates ADD COLUMN version INT NOT NULL DEFAULT 1;
ALTER TABLE contract_templates ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE';
ALTER TABLE contract_templates ADD CONSTRAINT uq_template_name_version UNIQUE (name, version);
CREATE TABLE contract_template_clauses (
  id UUID PRIMARY KEY, template_id UUID NOT NULL REFERENCES contract_templates(id),
  sort_order INT NOT NULL, heading VARCHAR(200) NOT NULL, body TEXT NOT NULL,
  editable BOOLEAN NOT NULL DEFAULT FALSE, required BOOLEAN NOT NULL DEFAULT TRUE);
ALTER TABLE contracts ADD COLUMN template_version INT;
ALTER TABLE contracts ADD COLUMN clauses JSONB;
ALTER TABLE contracts ADD COLUMN variables JSONB;
-- Ánh xạ status cũ → mới:
UPDATE contracts SET status = 'PENDING_REVIEW' WHERE status = 'SUBMITTED';
UPDATE contracts SET status = 'SIGNED'         WHERE status = 'APPROVED';
-- Seed template mặc định v1 (6 điều khoản từ generateContentFromBooking hiện tại) — script seed riêng kèm PR.
```

> Lưu ý ddl-auto: cột/bảng mới Hibernate tự tạo; `DROP NOT NULL`, `UNIQUE`, `UPDATE` backfill, seed **bắt buộc chạy tay** (bài học V18/V19).

## 6. Service changes (tóm tắt file)

| File | Thay đổi chính |
| --- | --- |
| `BookingServiceImpl` | `create`: nhánh OFFLINE (validate contact, gán sale, không round-robin); `recordRejection` mới; `decline` giữ nguyên (chỉ có nghĩa với ONLINE round-robin) |
| `BookingVersionServiceImpl` | set `decisionSource/decidedAt` tại accept/reject/finalize; proxy-reject qua service mới hoặc mở rộng `reject` với guard channel |
| `ContractServiceImpl` | vòng đời mới; `submitReview` + diff; `approve/reject` ngữ nghĩa mới; `finalize` 2 nhánh theo channel; snapshot clause/variables khi createDraft; xoá `generateContentFromBooking` |
| `ContractTemplateService` (mới) | CRUD + versioning + placeholder validation + resolve variables |
| `ContractExportService` (mới) | render HTML-styled `.doc` từ clauses+variables (Phase 1); poi-tl (Phase 3) |
| `ManagedSchoolService` (mới, identity — chờ sign-off) | tạo School + profile managed + dedupe |

## 7. Thứ tự implement Phase 1 (Red Gate — test trước, xem `ALT-TDD-001`)

1. V20/V21 chạy trên dev DB → entity changes (compile xanh, chưa hành vi mới).
2. `ContractTemplateService` + seed + snapshot trong `createDraft` (+ tests RED→GREEN).
3. Vòng đời Contract mới + `submitReview`/diff/routing (+ tests).
4. `export` backend + FE đổi nút tải.
5. Booking OFFLINE: create + record-rejection + finalize 2-transition (+ tests).
6. `ManagedSchoolService` (sau khi auth-dev sign-off) + FE màn tạo trường.

## 8. Rollback

Toàn bộ cột mới nullable/default → rollback code không cần rollback schema. Ánh xạ status contract cũ→mới là 1 chiều; script đảo (`SIGNED→APPROVED`, `PENDING_REVIEW→SUBMITTED`) kèm PR để phòng revert Phase 1.

## 9. Điểm chạm Identity cần auth-dev rà (bàn giao kèm sign-off)

- Mọi truy vấn/list `SchoolRepresentativeProfile` giả định `account` non-null (user management, notification email, luồng duyệt đăng ký trường).
- Luồng admin duyệt đăng ký trường hiện **tạo profile mới** → Phase 3 claim flow phải đổi thành "gắn account vào profile managed nếu trường đã tồn tại".
- `BookingActorResolver` không ảnh hưởng (tra theo `findByAccount_Id` — profile managed không bao giờ match).
