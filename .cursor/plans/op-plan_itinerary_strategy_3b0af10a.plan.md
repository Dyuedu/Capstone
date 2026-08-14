---
name: Op-plan itinerary strategy
overview: Op-plan lịch trình = destination → activity → items; điểm danh bắt buộc mỗi lần lên xe chuyển điểm (leg); livestream là item tuỳ chọn trong activity; GPS/phân xe vẫn module plan-level.
todos:
  - id: phase1-checkpoint-dto
    content: Enrich OperationCheckpointResponse với destinationName/activityName (join activity→destination)
    status: completed
  - id: phase1-checkpoints-ui
    content: "Refactor CheckpointsTab: tree destination→activity→checkpoint + collapsible editor + badge thiếu toạ độ/G17"
    status: completed
  - id: phase2-class-assign
    content: Đánh giá/cải thiện UX phân xe theo lớp cho HS/GV/PH trên tab Học sinh & Người đi kèm
    status: completed
  - id: phase2-selected-student-gps
    content: "Đưa gán GPS SELECTED_STUDENT vào workspace op-plan (tab Học sinh): lý do + xác nhận ủy quyền trường; list assignment theo plan"
    status: completed
  - id: phase3-op-items-schema
    content: "Operational items: seed ATTENDANCE bắt buộc mỗi leg lên xe chuyển điểm; LIVESTREAM tuỳ chọn dưới activity; CONTENT từ itinerary"
    status: completed
isProject: false
---

# Chiến lược lịch trình Op-plan (Tour Operator Staff)

## Quyết định mô hình (đã chốt theo góp ý)

**Đúng hướng:** điểm danh và livestream nên xuất hiện như **item bên trong activity** của destination trên spine lịch trình — không chỉ là tab/runtime rời.

Cây mục tiêu trên tab Lịch trình:

```text
PICKUP (đón)
Destination A
  Activity A1
    Item CONTENT   — bước trải nghiệm (seed từ đề xuất)
    Item ATTENDANCE — kế hoạch điểm danh tại activity này
    Item LIVESTREAM — kế hoạch livestream trong cửa sổ activity (chọn xe)
  Activity A2
    ...
Destination B
  ...
DROPOFF (trả)
```

```mermaid
flowchart TB
  Dest[Destination]
  Act[Activity]
  Content[Item_CONTENT]
  Attend[Item_ATTENDANCE]
  Live[Item_LIVESTREAM]
  Dest --> Act
  Act --> Content
  Act --> Attend
  Act --> Live
```



### Phân tầng trách nhiệm (quan trọng)


| Việc                                      | Nằm trong tree?            | Lý do                           |
| ----------------------------------------- | -------------------------- | ------------------------------- |
| Bước trải nghiệm (CONTENT)                | Có, dưới activity          | Seed từ đề xuất                 |
| Điểm danh lên xe chuyển điểm (ATTENDANCE) | Có, **bắt buộc mỗi leg**   | Mỗi lần lên xe đi địa điểm khác |
| Điểm danh phụ trong activity              | Có, tuỳ chọn               | Sau trải nghiệm / trước meal…   |
| Kế hoạch livestream (LIVESTREAM)          | Có, tuỳ chọn dưới activity | Slot + chọn xe stream           |
| Gán GPS xe / HS đặc biệt                  | Không                      | Tab Xe / Học sinh               |
| Phân lớp lên xe                           | Không                      | Tab Học sinh / Người đi kèm     |


Nhồi GPS + phân xe vào mỗi activity item sẽ trùng module và phá ready-gates hiện tại. Điểm danh/livestream thì **nên** nhìn thấy trong tree vì là “việc xảy ra tại activity”.

### Ngoại lệ / quy tắc nghiệp vụ điểm danh (đã chốt)

**Điểm danh bắt buộc mỗi lần lên xe để di chuyển sang địa điểm khác** (boarding / transfer leg), không chỉ “tuỳ chọn dưới vài activity”.

Ánh xạ trên tree:

```text
PICKUP
  ATTENDANCE — lên xe lần đầu (đón tại trường)
Destination A  (activity…)
  ATTENDANCE — lên xe rời A đi B          ← bắt buộc trước khi chuyển điểm
Destination B  (activity…)
  ATTENDANCE — lên xe rời B đi C          ← bắt buộc
…
DROPOFF
  (tuỳ chọn) ATTENDANCE — kiểm tra trước khi trả
```

- Mỗi **chân chuyển điểm** (leg giữa 2 destination / PICKUP→first dest / last dest→DROPOFF) có **một item ATTENDANCE gắn “lên xe”**.
- Seed mặc định khi tạo/op-plan từ lịch trình: tự sinh ATTENDANCE cho mọi leg chuyển điểm; operator chỉnh giờ/xe, không xoá nếu gate bắt buộc.
- Scope runtime: theo **xe** (mỗi `operation_vehicle` điểm danh riêng trên cùng một leg) — item plan có thể là 1 slot leg × N xe, hoặc 1 item leg + config `perVehicle: true`.
- ATTENDANCE “trong activity” (vd. sau trải nghiệm, trước ăn) vẫn **tuỳ chọn**; ATTENDANCE **lên xe chuyển điểm** là **bắt buộc**.

### Việc không nằm trong item activity

- Gán GPS theo xe / GPS HS đặc biệt → tab Xe / Học sinh
- Phân HS/GV/PH theo lớp lên xe → tab Học sinh / Người đi kèm

Nhồi GPS + phân xe vào mỗi activity item sẽ trùng module và phá ready-gates hiện tại.

## Hiện trạng (gap)

- Checkpoints phẳng: 1 booking itinerary line → 1 `operation_checkpoint` ([OperationCheckpoint](05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/entity/OperationCheckpoint.java)).
- Attendance runtime đã có `checkpoint_id` trên records — **chưa** có lớp “kế hoạch item” trên UI op-plan.
- Livestream = session runtime theo xe — **chưa** có plan item trong lịch trình.
- GPS `SELECTED_STUDENT` có model + admin; thiếu UX trong workspace op-plan.

## Phase triển khai

### Phase 1 — Spine UI trên checkpoint hiện có

- Enrich DTO: `destinationName`, `activityName`.
- UI tree: PICKUP → (destination → activity → checkpoint CONTENT) → DROPOFF; collapsible editor giờ/toạ độ/G17.
- Chưa tạo schema ATTENDANCE/LIVESTREAM item; badge “sẽ có kế hoạch” optional.

### Phase 2 — Modules plan-level còn thiếu

- **2a:** phân xe theo lớp (HS/GV/PH).
- **2b:** UI gán GPS `SELECTED_STUDENT` trên tab Học sinh (lý do + ủy quyền trường).

### Phase 3 — Operational items (điểm danh theo leg + livestream)

- Seed **ATTENDANCE bắt buộc** cho mọi **leg lên xe chuyển điểm** (PICKUP→dest1, dest_i→dest_{i+1}, dest_n→DROPOFF).
- Item gắn “điểm xuất phát của leg” (sau activity cuối tại destination vừa xong / sau PICKUP).
- Config: `perVehicle: true` — runtime điểm danh theo từng xe trên cùng leg.
- LIVESTREAM: operator thêm dưới activity khi cần; chọn xe.
- Ready-gate (sau): mọi ATTENDANCE leg phải có giờ kế hoạch; (runtime) đủ record theo xe trước khi cho phép “xuất phát” nếu có enforcement.

## Kết quả mong đợi

Operator thấy trên lịch trình: mỗi lần **lên xe đi địa điểm khác** có item **điểm danh bắt buộc**; trong activity có CONTENT (+ livestream tuỳ chọn); GPS và xếp lớp vẫn ở tab Xe/Học sinh.