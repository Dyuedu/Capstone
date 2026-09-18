---
name: Incident severity defaults
overview: Loại bỏ LOST_STUDENT khỏi create sự cố thường (mobile UI + API), giữ luồng mất học sinh riêng; đồng thời gán mức độ mặc định theo loại trên form HDV nhưng vẫn cho chỉnh (không gồm CRITICAL).
todos:
  - id: api-reject-lost
    content: Reject LOST_STUDENT in IncidentServiceImpl.createIncident + unit test
    status: completed
  - id: mobile-ui
    content: Filter LOST_STUDENT/CRITICAL from create form; default severity by type
    status: completed
  - id: validate
    content: Run focused API/mobile checks for create + missing-student paths
    status: completed
isProject: false
---

# Incident: bỏ LOST_STUDENT khỏi create thường + default severity

## Quyết định đã chốt

- **Create thường** không còn chọn/nhận `LOST_STUDENT` — mất HS chỉ qua `/incident/missing` → `POST /incidents/missing-student`.
- **Mức độ mặc định theo loại**, HDV vẫn chỉnh được trong `{LOW, MEDIUM, HIGH}`.
- `**CRITICAL` không có trên form create thường** (khớp comment hiện có trên `[IncidentSeverity.java](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/incident/entity/IncidentSeverity.java)`: reserved cho UC-EMG-01).
- Web không có form create — không đổi UI create; giữ label `LOST_STUDENT` cho list/detail.

## Default map (khi đổi loại)


| Loại                        | Severity mặc định |
| --------------------------- | ----------------- |
| MEDICAL, INJURY             | HIGH              |
| BEHAVIORAL, PROPERTY_DAMAGE | MEDIUM            |
| DELAY, OTHER                | LOW               |


## Luồng sau thay đổi

```mermaid
flowchart LR
  guide[HDV]
  createUI[CreateIncidentScreen]
  createAPI["POST /incidents"]
  missingUI[MissingStudentAlertScreen]
  missingAPI["POST /incidents/missing-student"]
  guide --> createUI --> createAPI
  guide --> missingUI --> missingAPI
  createAPI -->|"reject LOST_STUDENT"| err400[400 INC_TYPE_NOT_ALLOWED]
  missingAPI -->|"hardcode LOST_STUDENT + CRITICAL"| ok[201]
```



## 1. Backend — reject LOST_STUDENT trên create thường

File: `[IncidentServiceImpl.createIncident](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/incident/service/IncidentServiceImpl.java)`

- Ngay đầu `createIncident`, nếu `req.getIncidentType() == LOST_STUDENT` → `AppException` (400), code kiểu dụ `INC_USE_MISSING_STUDENT_FLOW`, message hướng dẫn dùng endpoint mất học sinh.
- **Không** đổi `handleMissingStudent` (vẫn hardcode type/severity).
- Test: thêm case trong test create (hoặc `IncidentServiceImplTest`) assert 400 khi type = LOST_STUDENT; case create MEDICAL vẫn pass.

## 2. Mobile — UI create

File: `[create_incident_screen.dart](05-Development/ventourkid-mobile/lib/features/incident/presentation/views/create_incident_screen.dart)`

- Dropdown loại: `IncidentType.values.where((t) => t != IncidentType.lostStudent)`.
- Dropdown mức độ: chỉ `low / medium / high` (bỏ `critical`).
- Thêm helper `defaultSeverityFor(IncidentType)` theo bảng trên.
- Khi đổi loại (`onChanged`): set `_selectedSeverity = defaultSeverityFor(type)`.
- Giữ banner/CTA mở `/incident/missing` cho mất HS.
- Enum `IncidentType.lostStudent` **giữ** để list/detail/parse JSON cũ.

Optional nhỏ: getter `creatableTypes` / `selectableSeverities` trên entity Dart để tránh hardcode rải rác.

## 3. Web

- Không form create → **không đổi**.
- Labels trong `[incident.types.js](05-Development/ventourkid-web/src/features/incident/types/incident.types.js)` giữ nguyên cho báo cáo/queue.

## 4. Kiểm thử

- API: reject LOST_STUDENT trên `POST /incidents`; missing-student vẫn CRITICAL.
- Mobile: analyze/test nếu có test form; manual — dropdown không còn “Mất học sinh”, đổi loại cập nhật mức mặc định, vẫn chỉnh được mức.

## Ngoài phạm vi

- Không viết BR mới vào tài liệu trừ khi được yêu cầu riêng.
- Không chặn CRITICAL trên escalate TM (web escalate vẫn dùng thang đầy đủ).

