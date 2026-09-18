# KTBMS-OPPLAN-EDS-003 — Frontend Specification

# Operation Plan — màn Tour Operator (planning) + Tour Manager (review)

| Field                    | Value                                                               |
| ------------------------ | ------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-OPPLAN-EDS-003`                                            |
| **Version**        | `2.0`                                                             |
| **Date**           | `2026-07-29`                                                      |
| **Status**         | Approved — reconciled to code (`src/features/operation-plan`)   |
| **Document Owner** | `GiapPQ`                                                          |
| **Author**         | `Claude (AI-assisted)`                                            |
| **Parent**         | `KTBMS-OPPLAN-EDS-000_Overview` · **Backend:** `EDS-002` |
| **App**            | `05-Development/ventourkid-web`                                   |

## CHANGELOG

| Ngày      | Người              | Nội dung                                                                     |
| ---------- | -------------------- | ----------------------------------------------------------------------------- |
| 2026-07-19 | Claude (AI-assisted) | Tạo lần đầu — FE cho Operation Plan core (Operator planning + TM review) |
| 2026-07-29 | Claude (AI-assisted) | **Đồng bộ với code FE thực tế.** Bỏ khái niệm "Nhóm/groups" — thay bằng tab **Xe** (gán HDV/tracker) + tab **Học sinh** (xếp thẳng vào xe) + tab **Người lớn đi kèm**; thêm tab **Bảo hiểm** (G16) và **Ghi chú/Notes**; thư mục thực tế `api/components/pages` (không có `hooks/schemas`); API client dùng axios + react-query trong `api/*.js`. |

---

## 0. Stack & convention (khớp codebase hiện tại)

- **React 19 + Vite, file `.jsx`** (không TypeScript). Feature-based `src/features/operation-plan/` — thực tế có **`api/` `components/` `pages/` `constants.js`** (chưa tách `hooks/`/`schemas/`; query/mutation nằm trong `api/*.js`).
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

> **Tab thực tế** (`components/*Tab.jsx`): Overview · Checkpoints · Vehicles · GuideAssignment · Students · Accompanying · PrepTasks · Insurance · Notes · ReadyCheck (+ `ContractDrawer`, `LockRosterButton`, `Map4dCoordinatePicker`, `RecordAuthorizationDialog`, `SelectedStudentGpsModal`). **KHÔNG có tab "Nhóm/groups".**

**Overview (`OverviewTab`):** thông tin seed từ booking (sĩ số/số HDV/số xe cam kết — chỉ đọc), so sánh cam kết vs đã phân; nút xác nhận sĩ số / lock-roster.

**Checkpoints (`CheckpointsTab`):** `operation_checkpoints` theo `sort_order`; sửa `planned_start/end`, tên/mô tả (`PATCH /operation-plans/{id}/checkpoints/{checkpointId}`); badge thiếu lat/long (G-COORD) + `Map4dCoordinatePicker` → lat/long; checkpoint MEAL có xác nhận dị ứng (G17).

**Vehicles (`VehiclesTab`):** `operation_vehicles` (seed số lượng/loại); mỗi dòng: link xe thật registry (`PATCH …/vehicles/{rowId}/link` — R2) hoặc nhập biển số/tài xế/SĐT; gán **tracker** (`PATCH …/vehicles/{rowId}/tracker` — R3). CRUD dòng xe (`GET/POST/PATCH/DELETE …/vehicles`). Cảnh báo tổng ghế < sĩ số (BR-32).

**GuideAssignment (`GuideAssignmentTab`):** gán HDV cho từng xe (`PATCH …/vehicles/{rowId}/guide` — R1 ACTIVE). *(HDV gắn vào XE, không phải "nhóm" — model groups đã bỏ.)*

**Students (`StudentsTab`):** xếp học sinh ACTIVE (F2) vào **xe** → `POST /operation-plans/{id}/students/{rosterStudentId}/vehicle`; nút **auto-assign theo lớp** (`POST …/vehicles/auto-assign`). Badge "N em chưa xếp xe" (gate G11-group). Nguồn F2 (`booking_roster_students.operation_plan_id`), xếp xe qua `operation_vehicle_rosters` — KHÔNG có `operation_plan_students`/`operation_group_id`.

**Accompanying (`AccompanyingTab`):** người lớn đi kèm (`booking_roster_accompanying`) → xếp vào xe (`POST /operation-plans/{id}/accompanying/{accompanyingId}/vehicle`); nuôi capacity gate.

**PrepTasks (`PrepTasksTab`):** `operation_plans.prep_tasks` (jsonb). Mỗi dòng đổi status TODO/IN_PROGRESS/DONE/NOT_APPLICABLE; badge **"Quan trọng"** (`important` phải DONE mới READY — G-PREP). Nút **+ Thêm việc** (MANUAL). → `GET/POST/PATCH /operation-plans/{id}/prep-tasks`. *(Auto-seed từ service line là backlog — hiện thêm tay.)*

**Insurance (`InsuranceTab`):** upload file bảo hiểm (`POST …/insurances` multipart, PENDING); TM xác nhận (`PATCH …/insurances/{id}/verify` → VERIFIED); xoá. Gate G16.

**Notes (`NotesTab`):** ghi chú vận hành / `staff` (jsonb).

**ReadyCheck (`ReadyCheckTab`):** `GET /operation-plans/{id}/ready-check` → danh sách gate (`G11-roster/group/vehicle/guide`, `G-COORD`, `G16-insurance`, `G17-meal`, `G-PREP`) + `warnings`; nút **Khoá & sẵn sàng (READY)** enable khi mọi gate ✅ → `PATCH /operation-plans/{id}/lock`. Lỗi `OPPLAN_READY_PRECONDITION_FAILED` → hiện gate còn thiếu. Sau READY: nút **Bắt đầu** (`PATCH /start`) / **Hoàn tất** (`PATCH /complete`).

### 3.3 `OperationPlanReviewQueuePage` / `OperationPlanReviewPage` — Tour Manager

- Queue: plan status `IN_REVIEW` (`GET /operation-plans?status=IN_REVIEW`).
- Review (`OperationPlanReviewPage`): xem read-only toàn bộ tab (checkpoint/xe/HDV/học sinh/người-lớn/prep/bảo hiểm) + ready-check; nút **Duyệt** (`PATCH .../review` approve → APPROVED) hoặc **Trả lại** kèm ghi chú (→ PLANNING). Nút **Đổi người phụ trách** (`PATCH .../assign`) override lead. Bảo hiểm: TM `PATCH …/insurances/{id}/verify`. Thay đổi sau READY (BR-36): chỉ TM/Admin (BE chặn `OPPLAN_LOCKED_CHANGE_FORBIDDEN`).

---

## 4. State management (react-query qua `src/features/operation-plan/api/*.js`)

Module API thực tế: `operationPlanApi.js` (+ `operationPlanHttp.js` axios client), `operationVehicleApi.js`, `operationPrepTaskApi.js`, `operationPlanInsuranceApi.js`, `authorizationRecordApi.js`, `opPlanTrackingApi.js`.

| Thao tác                              | Endpoint                                                      | Ghi chú                                     |
| ------------------------------------- | ------------------------------------------------------------ | ------------------------------------------- |
| Queue `{status,unassigned,mine}`    | `GET /operation-plans`                                     | queue nhận việc / của tôi                |
| Detail                                | `GET /operation-plans/{id}` (hoặc `/by-booking/{bid}`)   | gồm checkpoints/vehicles/plan-items/prep + ready |
| Claim / assign lead                   | `PATCH …/claim` · `…/assign`                            | invalidate queue + detail                   |
| Submit / review / lock                | `PATCH …/submit` · `…/review` · `…/lock`             | transition (§3)                             |
| Lock-roster / confirm-roster / start / complete | `PATCH …/lock-roster` · `POST …/confirm-roster` · `PATCH …/start` · `…/complete` | BR-55 + vận hành |
| Checkpoint update                     | `PATCH …/checkpoints/{cpId}`                               | giờ/tên/toạ độ/meal-allergy             |
| Vehicle CRUD + link/guide/tracker/auto-assign | `…/vehicles` (+ `/link` `/guide` `/tracker` `/auto-assign`) | tab Vehicles/GuideAssignment/Students |
| Student / accompanying → vehicle      | `POST …/students/{id}/vehicle` · `…/accompanying/{id}/vehicle` | invalidate roster + vehicles          |
| Plan-items CRUD                       | `…/plan-items` (ATTENDANCE/LIVESTREAM)                     | trục attendance/livestream                 |
| Prep-tasks                            | `GET/POST/PATCH …/prep-tasks`                              | tick DONE → invalidate ready-check         |
| Insurance                             | `GET/POST/PATCH(verify)/DELETE …/insurances`               | G16                                         |
| Ready-check                           | `GET …/ready-check`                                        | nguồn sự thật gate READY                  |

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
2. Học sinh đọc/gán qua API F2 (`operation_plan_id`) + xếp thẳng vào **xe** (`…/students/{id}/vehicle`); KHÔNG giả định `operation_plan_students` hay `operation_group_id`/tab "Nhóm".
3. Nút sửa chỉ bật khi status=PLANNING và là lead (hoặc TM/Admin); ngược lại read-only.
4. Ready-check là nguồn sự thật cho điều kiện READY — KHÔNG tự tính lại gate ở FE, chỉ hiển thị kết quả BE trả.
5. Prep-task tick DONE/NOT_APPLICABLE qua PATCH; item `important` chưa DONE phải chặn nút Lock (đồng bộ với BE gate G-PREP).

---

## 🔗 NOTE THÊM MỚI (2026-07-30) — INTEGRATION: UI "Điều hành chuyến" cho Tour Guide

> **Mục đích:** chỉ ra **UI để Tour Guide làm việc tại hiện trường nằm ở đâu** và phải hiển thị/thao tác gì để vận hành tour trơn tru. Backend tương ứng: `KTBMS-OPPLAN-EDS-002` §NOTE + note trong EDS của tracking/attendance/livestream/incident/notification.

### A. UI này nằm ở đâu
- **Chính: `ventourkid-mobile` (Flutter)** — vì HDV ở hiện trường (camera điểm danh/livestream, offline sync). Đề xuất module mobile mới **"Điều hành chuyến / Live Operation"**. Đây là phần **CHƯA có** (EDS-003 hiện chỉ đặc tả web operator/TM).
- **Phụ (tuỳ chọn): `ventourkid-web` `features/operation-plan`** — thêm 1 view **read-scoped cho HDV** nếu cần thao tác trên trình duyệt; KHÔNG dùng chung màn operator (operator planning giữ nguyên).
- Màn operator/TM hiện tại (`OperationPlanQueuePage`/`WorkspacePage`/`ReviewPage`) **giữ nguyên cho giai đoạn PLANNING**; màn Guide dành cho giai đoạn **IN_PROGRESS**.

### B. Màn hình HDV cần có (consume API scope-theo-HDV)
1. **"Chuyến của tôi"** — list plan HDV được gán (`GET /operation-plans?assignedGuide=me` — endpoint scope mới ở EDS-002 §B1), lọc READY/IN_PROGRESS.
2. **Chi tiết chuyến / Lịch trình** — timeline `operation_checkpoints` (tên + **nội dung activity** + giờ) + `operation_plan_items`. Nút **"Bắt đầu tour"** (khi READY) / **"Kết thúc tour"** (khi IN_PROGRESS) → `PATCH /start`·`/complete` (scope HDV).
3. **Checkpoint có ô tick "Hoàn thành"** — gọi `PATCH …/checkpoints/{id}/complete` (cấp-plan). **Đồng bộ cả đoàn**: 1 HDV tick → HDV khác thấy realtime (SSE/poll) → hiển thị trạng thái ✔ + ai tick + lúc nào.
4. **Điểm danh** — nút mở phiên tại checkpoint: chọn **theo xe** / **theo lớp**, phiên **bắt buộc** (plan-item `required`) hoặc **phát sinh thêm** (tạo plan-item ad-hoc → start). Dùng flow face-attendance (mobile ONNX + capture) đã có.
5. **Livestream** — nút phát cho xe HDV phụ trách (đã scope chuẩn `assertCanStartGuide`); chỉ hiện khi tour IN_PROGRESS.
6. **Báo sự cố (incident)** — form gắn **checkpoint hiện tại** (`last_checkpoint_id`), đính ảnh/ghi chú; nút SOS.
7. **Badge trạng thái**: tiến độ checkpoint (x/N), số điểm danh còn thiếu, livestream đang phát, sự cố mở.

### C. Ràng buộc UI (mục tiêu 7 — đúng người/đúng phạm vi)
- Mọi màn Guide chỉ tải dữ liệu của **plan/xe được giao**; nếu backend trả 403 (không thuộc phạm vi) → hiển thị "không có quyền", KHÔNG lộ dữ liệu chuyến khác.
- Nút thao tác (start/complete/tick/attendance/livestream) chỉ enable khi API cho phép (dựa trạng thái plan + assignment), không tự đoán ở FE.

### ⚠️ 3 BƯỚC BẮT BUỘC trước khi code phần integration này
1. **Đọc lại code FE hiện tại của bạn trên nhánh** (web `features/operation-plan` + mobile) và **so sánh với note này** — liệt kê: màn nào đã có, màn "Điều hành chuyến" cho Guide có chưa, các API scope-theo-HDV đã sẵn chưa.
2. **So sánh với kế hoạch develop của bạn** — phần UI Guide này khớp / xung đột / bổ sung gì với plan hiện tại (mobile vs web)?
3. **Phân tích kỹ note integration** và **cho ý kiến đánh giá**: đặt UI ở mobile hay web (hay cả hai), độ khó realtime tick đồng bộ, phần nào phụ thuộc backend chưa xong (endpoint scope + tick checkpoint), ước lượng công sức. Gửi đánh giá rồi mới code.
