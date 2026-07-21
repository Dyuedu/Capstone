# KTBMS-OPPLAN-EDS-003 — Frontend Specification

# Operation Plan — màn Tour Operator (planning) + Tour Manager (review)

| Field                    | Value                                                               |
| ------------------------ | ------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-OPPLAN-EDS-003`                                            |
| **Version**        | `1.0`                                                             |
| **Date**           | `2026-07-19`                                                      |
| **Status**         | Approved                                                            |
| **Document Owner** | `GiapPQ`                                                          |
| **Author**         | `Claude (AI-assisted)`                                            |
| **Parent**         | `KTBMS-OPPLAN-EDS-000_Overview` · **Backend:** `EDS-002` |
| **App**            | `05-Development/ventourkid-web`                                   |

## CHANGELOG

| Ngày      | Người              | Nội dung                                                                     |
| ---------- | -------------------- | ----------------------------------------------------------------------------- |
| 2026-07-19 | Claude (AI-assisted) | Tạo lần đầu — FE cho Operation Plan core (Operator planning + TM review) |

---

## 0. Stack & convention (khớp codebase hiện tại)

- **React 19 + Vite, file `.jsx`** (không TypeScript). Feature-based: `src/features/operation-plan/{api,components,hooks,pages,schemas}`.
- **Data:** `@tanstack/react-query` (query/mutation + invalidate) qua `axios` client dùng chung (`src/core` / `shared` — interceptor gắn JWT). KHÔNG tự fetch trong component.
- **UI:** MUI (`@mui/material`, `@mui/x-data-grid` cho bảng, `@mui/x-date-pickers` cho giờ) + Tailwind; icon `lucide-react`. Form: `react-hook-form`.
- **Router:** khai báo trong `src/app/router.jsx`, bọc guard permission (mẫu các route `/tour-manager/*`, `/sales/*` hiện có). Guard theo permission code `OPERATIONPLAN_*` (EDS-000 §4).
- **Lỗi:** đọc theo convention hiện tại (`ApiResponse` + `status` trong body — businessflow §10 mục 11); hiển thị `message` VI từ error code (EDS-000 §5).

---

## 1. Phạm vi & actor

| Actor                                  | Màn                                                                                                            |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **Tour Operator Staff** (chính) | Queue nhận việc → Planning workspace (checkpoint/xe/nhóm/học sinh/prep-task) → Ready-check → Submit      |
| **Tour Manager**                 | Review plan (approve/return), override lead, xử lý thay đổi sau READY (BR-36)                               |
| SchoolRep                              | (ngoài phạm vi tài liệu này) chỉ xem plan trường mình + xác nhận sĩ số — thuộc feature SchoolRep |

Ngoài phạm vi: điểm danh/media/tracking ngày đi (GĐ Vận hành); nhập roster (feature roster); bảo hiểm (feature assurance) — màn này chỉ **hiển thị trạng thái gate** của chúng.

---

## 2. Route Table

| Path                                         | Component                             | Guard                                                                  |
| -------------------------------------------- | ------------------------------------- | ---------------------------------------------------------------------- |
| `/operator/operation-plans`                | `OperationPlanQueuePage`            | `OPERATIONPLAN_VIEW`                                                 |
| `/operator/operation-plans/:id`            | `OperationPlanWorkspacePage` (tabs) | `OPERATIONPLAN_VIEW` (sửa cần `OPERATIONPLAN_MANAGE` + là lead) |
| `/tour-manager/operation-plans`            | `OperationPlanReviewQueuePage`      | `OPERATIONPLAN_APPROVE`                                              |
| `/tour-manager/operation-plans/:id/review` | `OperationPlanReviewPage`           | `OPERATIONPLAN_APPROVE`                                              |

---

## 3. Đặc tả màn hình

### 3.1 `OperationPlanQueuePage` — hàng đợi nhận việc (Operator)

- 2 tab: **Chưa nhận** (`GET /operation-plans?status=PENDING_PLANNING&unassigned=true`) và **Của tôi** (`?mine=true`).
- DataGrid cột: tên trường/booking, `planned_date`, sĩ số dự kiến, status, (tab của tôi) tiến độ.
- Tab "Chưa nhận": mỗi dòng nút **"Nhận"** → `PATCH /operation-plans/{id}/claim` → toast + chuyển sang workspace. Lỗi `OPPLAN_ALREADY_CLAIMED` → toast "Kế hoạch đã có người nhận" + refetch.
- Sort mặc định `planned_date` tăng dần (gần đi nhất trước).

### 3.2 `OperationPlanWorkspacePage` — bàn làm việc (Operator, tab)

Header: tên trường, `planned_date` (sửa được — dời ngày), status badge, lead, nút **Ready-check** + **Submit for review** (hiện khi PLANNING). Sửa chỉ bật khi status=PLANNING và người dùng là lead (hoặc TM/Admin); ngược lại read-only.

**Tab A — Tổng quan:** thông tin seed từ booking (đơn giá/sĩ số/số HDV/số xe cam kết — chỉ đọc), so sánh cam kết vs đã phân (vd "cam kết 5 xe — đã gán 3").

**Tab B — Lịch trình (checkpoints):** danh sách `operation_checkpoints` (seed từ itinerary) theo `sort_order`; sửa `planned_start/end` (time-picker), tên; kéo sắp thứ tự; thêm checkpoint phi-catalog (kind MEAL/NORMAL — vd ăn trưa, điểm dừng vệ sinh); mốc Đón/Trả (PICKUP/DROPOFF) khoá vị trí (đầu/cuối), chỉ sửa giờ; badge cảnh báo checkpoint thiếu lat/long (G-COORD) + nút chọn trên bản đồ (Map4D autocomplete → lat/long).

**Tab C — Xe (vehicles):** `operation_vehicles` (seed số lượng/loại từ booking); mỗi dòng: chọn xe thật từ registry (`GET /vehicles?status=ACTIVE` — R2) hoặc nhập biển số/tài xế/SĐT; hiện `seat_capacity`. Cảnh báo nếu tổng ghế < tổng sĩ số (học sinh + người lớn đi kèm).

**Tab D — Nhóm (groups):** tạo/sửa `operation_groups` (tên "Nhóm 1 – Lớp 4A"); gán xe (dropdown operation_vehicles), HDV (`GET /tour-guides?status=ACTIVE` — R1), giáo viên (text), tracker (`GET /trackers?status=AVAILABLE` — R3, nhập/scan device_code). Hiển thị sĩ số nhóm vs sức chứa xe (đỏ nếu vượt — BR-32).

**Tab E — Học sinh (roster → nhóm):** 2 cột kéo-thả: **Chưa xếp** (roster ACTIVE `operation_group_id=null`) và các nhóm; kéo em vào nhóm → `POST /operation-plans/{id}/students/{rosterStudentId}/group`. Badge "N em chưa xếp nhóm" (gate G11-group). Nguồn: F2 (`booking_roster_students.operation_plan_id`), KHÔNG có `operation_plan_students`.

**Tab F — Chuẩn bị (prep-tasks / checklist):** danh sách `operation_prep_tasks` (seed từ service line `ops_relevant` + thêm tay). Mỗi dòng: **checkbox** đổi status TODO↔DONE, hoặc đánh **NOT_APPLICABLE** (vé "nếu có"); hiện `quantity` ("Đặt bữa phụ ×80", "Mua 25 mũ"); badge **"Quan trọng"** cho `important` (phải DONE mới READY — G-PREP); cảnh báo đỏ nếu quá hạn (`planned_date - due_offset_days`). Nút **+ Thêm việc** (task MANUAL). → `GET/POST/PATCH /operation-plans/{id}/prep-tasks`.

**Tab G — Sẵn sàng (Ready-check):** gọi `GET /operation-plans/{id}/ready-check` → hiển thị danh sách gate (G11-roster/group/vehicle/guide, G-COORD, G16 bảo hiểm, G17 bữa ăn, G-PREP) với ✅/❌ + mô tả gate thiếu; nút **Khoá & sẵn sàng (READY)** chỉ enable khi mọi gate ✅ → `PATCH /operation-plans/{id}/lock`. Lỗi `OPPLAN_READY_PRECONDITION_FAILED` → hiện lại danh sách gate còn thiếu.

### 3.3 `OperationPlanReviewQueuePage` / `OperationPlanReviewPage` — Tour Manager

- Queue: plan status `IN_REVIEW` (`GET /operation-plans?status=IN_REVIEW`).
- Review: xem read-only toàn bộ tab (checkpoint/xe/nhóm/học sinh/prep) + ready-check; nút **Duyệt** (`PATCH .../review` approve → APPROVED) hoặc **Trả lại** kèm ghi chú (→ PLANNING). Nút **Đổi người phụ trách** (`PATCH .../assign`) override lead. Thay đổi sau READY: nút **Mở khoá tạm** (BR-36) ghi lý do.

---

## 4. State management (react-query hooks — `src/features/operation-plan/hooks`)

| Hook                                                                                    | Endpoint                  | Ghi chú                                              |
| --------------------------------------------------------------------------------------- | ------------------------- | ----------------------------------------------------- |
| `useOperationPlanQueue({unassigned,mine,status})`                                     | GET list                  | queryKey`['opplan','queue',params]`                 |
| `useOperationPlan(id)`                                                                | GET detail                | gồm checkpoints/vehicles/groups/prep + ready summary |
| `useClaimPlan()` / `useAssignLead()`                                                | PATCH claim/assign        | invalidate queue + detail                             |
| `useUpdateCheckpoint/Vehicle/Group()`                                                 | CRUD                      | optimistic update tab tương ứng                    |
| `useAssignStudentGroup()`                                                             | POST student/group        | invalidate roster + groups                            |
| `usePrepTasks(id)` / `useUpsertPrepTask()`                                          | GET/POST/PATCH prep-tasks | tick DONE → invalidate ready-check                   |
| `useReadyCheck(id)` / `useLockPlan()` / `useSubmitReview()` / `useReviewPlan()` | ready/lock/submit/review  | invalidate detail + queue                             |

Mọi mutation: toast thành công/lỗi (map error code → message VI), invalidate query liên quan; disable nút khi `isPending`.

---

## 5. Ghi chú phạm vi & phụ thuộc

- **Chưa có prototype** cho các màn này (ui_prototype không có Operation Planning) — thiết kế mới, bám mockup `03-Design/mockups/mockup_web_operations.md` nếu có.
- Gate G16 (bảo hiểm) / G17 (bữa ăn dị ứng) hiển thị trạng thái từ feature khác; nếu feature đó chưa xong → hiện "chưa khả dụng" (feature-flag), không chặn UI.
- Guard permission chỉ hiệu lực khi permission `OPERATIONPLAN_*` được seed/cấp (admin-first, EDS-000 §4).
- **Test FE:** dự án có vitest nhưng hạ tầng test FE còn mỏng (các feature khác TDD FE đang BLOCKED) — TDD-003 để sau; ưu tiên manual test theo route table §2.

---

## 6. AI Prompt Constraints (CASE 2.0)

1. React 19 `.jsx`, feature-based `src/features/operation-plan/`; data qua react-query + axios client dùng chung — KHÔNG fetch thẳng trong component.
2. Học sinh đọc/gán qua API F2 (`operation_plan_id` + `operation_group_id`); KHÔNG giả định `operation_plan_students`.
3. Nút sửa chỉ bật khi status=PLANNING và là lead (hoặc TM/Admin); ngược lại read-only.
4. Ready-check là nguồn sự thật cho điều kiện READY — KHÔNG tự tính lại gate ở FE, chỉ hiển thị kết quả BE trả.
5. Prep-task tick DONE/NOT_APPLICABLE qua PATCH; item `important` chưa DONE phải chặn nút Lock (đồng bộ với BE gate G-PREP).
