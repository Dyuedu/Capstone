# KTBMS-RESOURCE-TDD-000 — Resource Management Test Plan Overview

> **⚠ Đối chiếu code (2026-07-29):** 4 registry khớp code (permission `TOURGUIDE_/TRANSPORT_PROVIDER_/VEHICLE_/TRACKER_ MANAGE|VIEW`). Cần cập nhật: **`TrackerStatus` có `IN_USE`** (5 giá trị AVAILABLE/IN_USE/MAINTENANCE/LOST/RETIRED); **permission seed qua `RbacBootstrapRunner`** (không phải `ResourcePermissionSeeder`); `TOUR_OPERATOR_STAFF` có MANAGE (self-service). Xem `KTBMS-RESOURCE-EDS-000/004` v2.0.

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-TDD-000` |
| **Parent** | `KTBMS-RESOURCE-EDS-000_Overview.md` |
| **Children** | `KTBMS-RESOURCE-TDD-001..004` |
| **Applies to** | `05-Development/ventourkid-api` |
| **Date** | `2026-07-18` |

---

## 1. Chiến lược test (CASE 2.0 — Red-Green-Refactor)

| Tầng | Công cụ | Phạm vi |
|---|---|---|
| Unit (service) | JUnit 5 + Mockito | state machine, guard, sinh code, publish event (ArgumentCaptor) |
| Controller | MockMvc + Bean Validation | 400 validation, mapping request→service |
| Security | MockMvc + Spring Security Test (custom authorities) | `@PreAuthorize` per endpoint — permission codes EDS-000 §3 |
| Integration | Testcontainers PostgreSQL | full flow + DB assertion + unique constraint thật |

**Lưu ý ddl-auto:none (khác TDD Destination cũ):** app chạy prod với `ddl-auto: none`. Integration test PHẢI tự dựng schema — chạy `database/sql-reference/V38__resource_management_registries.sql` (+ V5 phần `tour_guide_profiles`) làm init script của PostgreSQL container, KHÔNG bật `ddl-auto: create` trong test profile (test schema phải giống hệt schema tay, kể cả CHECK/UNIQUE/sequence — đó chính là thứ cần test).

## 2. Fixtures dùng chung (Props Isolation — factory riêng mỗi test, không share mutable state)

| FX | Nội dung |
|---|---|
| `FX-R01` | `ACTOR_ADMIN` — JWT authorities đủ 8 permission code (admin sau seed) |
| `FX-R02` | JWT chỉ có 4 code `*_VIEW` (giả lập OPS được cấp view runtime) |
| `FX-R03` | JWT không có code resource nào (SchoolRep/Parent/Sales) |
| `FX-R04` | Không có JWT (anonymous) |
| `FX-R05` | Account id cố định `00000000-0000-0000-0000-0000000000a1` làm `actorAccountId` |
| `FX-R06` | Guide: account có role TOUR_GUIDE chưa có profile / đã có profile / account role PARENT |
| `FX-R07` | Provider ACTIVE + INACTIVE; VehicleType "Xe 45 chỗ" capacity 45; Vehicle plate `51B-123.45` |
| `FX-R08` | Tracker `VTK-0042` ở từng status (AVAILABLE/MAINTENANCE/LOST/RETIRED) |

## 3. Condition Coverage chung

| Cond | Điều kiện | TC thực thi |
|---|---|---|
| `RC-01` | Create/register → status mặc định đúng (ACTIVE / AVAILABLE) | TC-001 mỗi TDD con |
| `RC-02` | Transition thừa (already-X) → 409, KHÔNG save | TDD-001/002/003 |
| `RC-03` | Transition cấm (tracker) → `TRK_INVALID_STATUS_TRANSITION` | TDD-004 |
| `RC-04` | Unique constraint (guide_code, plate, device_code, type name) → 409 | TDD-001/003/004 |
| `RC-05` | Guard chéo entity (account role TOUR_GUIDE, provider ACTIVE) → 422 | TDD-001/003 |
| `RC-06` | Thiếu MANAGE → body 403, DB không đổi | SEC-001 mỗi TDD con |
| `RC-07` | Chỉ VIEW → GET 200, mutation 403 | SEC-002 mỗi TDD con |
| `RC-08` | Không JWT → 401 | SEC-003 (viết 1 lần tại TDD-001, các module còn lại tham chiếu — cùng filter chain) |
| `RC-09` | Event publish đúng payload (from/to/reason/actor) | TC event mỗi TDD con |
| `RC-10` | Search filter đẩy xuống repository (không filter in-memory) | TC search mỗi TDD con |

## 4. Definition of Done (mỗi TDD con)

- [ ] Mọi TC qua Red Gate (fail với stub `UnsupportedOperationException`) trước khi implement
- [ ] GREEN toàn bộ + không sửa assertion để "cho qua"
- [ ] Security TC chạy với đúng permission codes thật (không mock permission evaluator)
- [ ] Integration TC xác nhận schema tay V38 (unique/CHECK/sequence hoạt động thật)

## 5. Red-Gate Protocol

Theo đúng khuôn `KTBMS-DESTINATION-TDD-001` §5.1 (stub throw `UnsupportedOperationException`, bảng verify FAIL/PASS bất thường) — không lặp lại; mỗi TDD con có tracker riêng.

---

*TDD-000 Overview v1.0 — Resource Management, tạo 2026-07-18.*
