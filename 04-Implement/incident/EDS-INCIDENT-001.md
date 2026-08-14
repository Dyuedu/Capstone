# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Module: Incident & Emergency Management — Epic 17

| Field                    | Value                                                                   |
| ------------------------ | ----------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-INCIDENT-IMP-001`                                              |
| **Version**        | `1.1` — đối chiếu code 2026-07-29                                 |
| **Date**           | `2026-07-29`                                                          |
| **Status**         | `Reconciled to code`                                                  |

> ## ✅ ĐỐI CHIẾU CODE (2026-07-29)
> Tài liệu KHỚP code `features.incident` (field-side) + `management.incidentreview` (management-side). Xác nhận đã triển khai:
> - **Enum khớp:** `IncidentType{MEDICAL, BEHAVIORAL, INJURY, LOST_STUDENT, DELAY, PROPERTY_DAMAGE, OTHER}`, `IncidentSeverity{LOW, MEDIUM, HIGH, CRITICAL}`, `IncidentStatus{OPEN, ACKNOWLEDGED, ESCALATED, RESOLVED, CLOSED}`, `ReporterRole{TOUR_GUIDE, TEACHER, TOUR_OPERATOR_STAFF, TOUR_MANAGER, SYSTEM}`, `EvidenceType{IMAGE, VIDEO, NOTE, TRACKER_SNAPSHOT, ATTENDANCE_SNAPSHOT, DOCUMENT}`.
> - **Field-side (`IncidentController` @ `/api/v1/incidents`):** `POST /` · `POST /{id}/evidence` · `POST /evidence-files` (multipart) · `POST /missing-student` · `GET /{id}` · `GET /` · `GET /my` · `GET /by-student/{studentId}`.
> - **Management-side (`IncidentManagementController` @ `/api/v1/management/incidents`):** `PATCH /{id}/acknowledge` · `/escalate` · `/resolve` · `GET /statistics`.
> - **Auto-escalation ĐÃ code** (BR-102): `IncidentReviewServiceImpl.autoEscalateStaleIncidents()` `@Scheduled(fixedDelayString="${incident.auto-escalate-check-ms:300000}")` (check mỗi 5') escalate incident quá `autoEscalateMinutes` chưa acknowledge.
> - **Missing-student → notification ĐÃ wired** (BR-103): `MissingStudentEscalatedEvent` có listener `features/notification/event/IncidentNotificationListener`. *(Lưu ý: `KTBMS-WORKFLOW-DIAGRAMS-003 WF3.5` ghi "No @EventListener wired" — đã LỖI THỜI.)*
> - **Permission thật (bổ sung):** field report = `hasAnyAuthority('INCIDENT_REPORT','INCIDENT_MANAGE','TRACKING_INCIDENT_MANAGE')`; field view = `INCIDENT_VIEW`/`INCIDENT_MANAGE`/`TRACKING_INCIDENT_MANAGE`; `GET /by-student` = `INCIDENT_VIEW_CHILD`/`INCIDENT_MANAGE`; management = `INCIDENT_MANAGE`.
> - **Error codes thật (bổ sung):** `INC_NOT_FOUND`, `INC_ALREADY_CLOSED`, `INC_INVALID_FILE`, `INC_UPLOAD_FAILED`, `INC_TOUR_REQUIRED`, `INC_TOUR_NOT_FOUND`.
> - `ddl-auto: none` (schema `V36__incident_management.sql`). *(Lưu ý phân biệt: `features.tracking` cũng có endpoint incident/SOS riêng — `TRACKING_INCIDENT_MANAGE` bắc cầu 2 nơi.)*
| **Document Owner** | `G70 Team`                                                            |
| **Author**         | ` Backend + Mobile + Web`                                             |
| **Reviewed by**    | `[ ] chientx`                                                         |
| **DPO Sign-off**   | `[ ] Pending` *(module xử lý dữ liệu học sinh — cần review)* |
| **Approved by**    | `[ ] Principal Architect — Pending`                                  |
| **Last Review**    | `2026-07-16`                                                          |
| **Based on EDS**   | `v2.0`                                                                |

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ.

| Ngày      | Người thực hiện | Nội dung thay đổi                                            |
| ---------- | ------------------- | --------------------------------------------------------------- |
| 2026-07-16 | chientx             | Tạo tài liệu lần đầu — Full stack implementation Epic 17 |

---

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết (Traceability Matrix)](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records (ADR)](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements &amp; SLA](#4-non-functional-requirements--sla)
5. [Static Modeling (Mô hình Tĩnh)](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling (Mô hình Động)](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification](#8-interface-specification)
9. [API Specification](#9-api-specification)
10. [Bảng mã lỗi](#10-bảng-mã-lỗi-error-codes)
11. [Quy trình Triển khai](#11-quy-trình-triển-khai-step-by-step)
12. [Rollback &amp; Incident Runbook](#12-rollback--incident-runbook)
13. [Bảng tổng hợp phân quyền](#13-bảng-tổng-hợp-phân-quyền-authorization-matrix)
14. [AI Prompt Constraints (CASE 2.0)](#14-ai-prompt-constraints-case-20)

---

## 1. Tổng quan Module

> Module quản lý toàn bộ vòng đời sự cố xảy ra trong chuyến tham quan học sinh: từ báo cáo ngoài hiện trường (Tour Guide, Teacher) đến tiếp nhận, leo thang và giải quyết (Tour Manager). Bao gồm luồng khẩn cấp đặc biệt: mất liên lạc học sinh.

| Field                           | Value                                                                             |
| ------------------------------- | --------------------------------------------------------------------------------- |
| **Module Name**           | `Incident & Emergency Management`                                               |
| **Epic**                  | `Epic 17`                                                                       |
| **Bounded Context**       | `Field Operations + Tour Management`                                            |
| **Data Classification**   | `Confidential` *(chứa thông tin học sinh, tọa độ GPS, dữ liệu y tế)* |
| **Compliance Scope**      | `PDPA / Luật 91/2025` *(dữ liệu cá nhân trẻ em)*                        |
| **Upstream Dependencies** | `Tour Module, Tracker Module, Checkpoint Module, Identity Module`               |
| **Downstream Consumers**  | `Notification Module, Parent Portal, Audit Log`                                 |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại         | Mô tả yêu cầu                                       | Thành phần Code                                              | ADR liên quan |
| -------------- | ------------- | ------------------------------------------------------- | -------------------------------------------------------------- | -------------- |
| UC-INC-01      | Use Case      | Báo cáo sự cố từ hiện trường                    | `IncidentController.POST /v1/incidents`                      | ADR-02         |
| UC-INC-02      | Use Case      | Đính kèm bằng chứng                                | `IncidentController.POST /v1/incidents/{id}/evidence`        | —             |
| UC-INC-03      | Use Case      | Tour Manager tiếp nhận sự cố                        | `IncidentManagementController.PATCH .../acknowledge`         | —             |
| UC-INC-04      | Use Case      | Leo thang mức độ nghiêm trọng                      | `IncidentManagementController.PATCH .../escalate`            | BR-102         |
| UC-INC-05      | Use Case      | Giải quyết sự cố                                    | `IncidentManagementController.PATCH .../resolve`             | BR-105         |
| UC-INC-06      | Use Case      | Thống kê sự cố                                      | `IncidentManagementController.GET .../statistics`            | —             |
| UC-EMG-01      | Use Case      | Báo cáo mất học sinh (khẩn cấp)                   | `IncidentController.POST /v1/incidents/missing-student`      | BR-103         |
| UC-GUI-03      | Use Case      | Tour Guide gửi báo cáo sự cố                       | `IncidentController` (cùng endpoint với UC-INC-01)         | —             |
| UC-PAR-09      | Use Case      | Phụ huynh xem sự cố liên quan con                   | `IncidentController.GET /v1/incidents/by-student/{id}`       | —             |
| BR-58          | Business Rule | Records không bao giờ bị xóa                        | Không có`DELETE` endpoint; status-based transitions        | ADR-03         |
| BR-85          | Business Rule | Hỗ trợ báo cáo offline                              | `offlineCreated` flag; `is_offline_created` column         | FR-21          |
| BR-101         | Business Rule | Chỉ leo thang lên mức cao hơn                       | `IncidentReviewServiceImpl.escalate()` — validate direction | —             |
| BR-102         | Business Rule | Auto-escalate sau 30 phút không tiếp nhận           | `@Scheduled autoEscalateStaleIncidents()`                    | —             |
| BR-103         | Business Rule | Mất học sinh → cảnh báo toàn nhóm ngay lập tức | `MissingStudentEscalatedEvent` → Notification               | —             |
| BR-105         | Business Rule | Resolve cần ghi chú ≥ 20 ký tự                     | Zod schema`resolveIncidentSchema` (Web)                      | —             |
| ADR-02         | Decision      | Cross-context refs dùng raw UUID, không dùng FK DB   | `affected_student_ids TEXT` (JSON array trong DB)            | —             |

---

## 3. Architecture Decision Records (ADR)

### ADR-INC-01 — Không dùng Foreign Key DB cho cross-context references

| Field                | Value                     |
| -------------------- | ------------------------- |
| **Status**     | `Accepted`              |
| **Deciders**   | `G70 Tech Lead`         |
| **Date**       | `2026-07-16`            |
| **Supersedes** | `ADR-02 (project-wide)` |

#### Bối cảnh (Context)

Các Bounded Context (`Tour`, `Tracker`, `Student`) có DB schema độc lập. `IncidentReport` cần tham chiếu đến `tourId`, `studentId`, `checkpointId` từ các context khác mà không tạo coupling vật lý ở tầng DB.

#### Các phương án đã xem xét

| Phương án | Mô tả                   | Ưu điểm                                | Nhược điểm                        |
| ------------ | ------------------------- | ----------------------------------------- | ------------------------------------- |
| A            | DB Foreign Key            | Referential integrity tự động          | Cross-schema coupling; migration hell |
| B            | Soft reference (raw UUID) | Decoupled; mỗi context deploy độc lập | Cần validate at application layer    |

#### Quyết định

Chọn **Phương án B** — Raw UUID với application-layer validation. `affected_student_ids` lưu JSON array string trong cột `TEXT`.

#### Hệ quả

**Tích cực:**

- Các module có thể deploy và scale độc lập
- Không có cascade delete ngoài ý muốn

**Tiêu cực / Trade-offs:**

- Cần validate UUID tồn tại ở application layer (service gọi API qua HTTP hoặc event)
- Reporting cross-module cần JOIN logic ở application layer

---

### ADR-INC-02 — Auto-escalation dùng @Scheduled thay vì message queue

| Field              | Value          |
| ------------------ | -------------- |
| **Status**   | `Accepted`   |
| **Deciders** | `G70 Team`   |
| **Date**     | `2026-07-16` |

#### Bối cảnh

BR-102 yêu cầu sự cố không được tiếp nhận sau 30 phút phải tự động leo thang. Cần cơ chế trigger.

#### Quyết định

Dùng Spring `@Scheduled` với fixed-delay (mặc định 5 phút) thay vì Kafka/RabbitMQ để tránh phức tạp hóa infra. Threshold 30 phút configurable qua `${INCIDENT_AUTO_ESCALATE_MINUTES}`.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category        | Requirement                       | Target SLA                            | Measurement Method    |
| --------------- | --------------------------------- | ------------------------------------- | --------------------- |
| Latency         | Tạo sự cố (API response p99)   | `< 500ms`                           | k6 load test          |
| Latency         | Mất học sinh alert (end-to-end) | `< 3s`                              | Smoke test từ mobile |
| Availability    | Uptime                            | `99.5%`                             | Uptime monitor        |
| Auto-escalation | Precision                         | Escalate trong ±5 phút sau ngưỡng | Integration test      |

### 4.2. Data Integrity & Retention

| Category     | Requirement                                  | Target                          | Compliance Basis |
| ------------ | -------------------------------------------- | ------------------------------- | ---------------- |
| Durability   | Không mất báo cáo                        | RPO = 0                         | BR-58            |
| Retention    | Incident records                             | Vĩnh viễn (never delete)      | BR-58            |
| Offline sync | Báo cáo offline được sync khi có mạng | Trong 5 phút sau khi kết nối | FR-21, BR-85     |
| Evidence     | File URL sau khi upload                      | Không thể bị ghi đè        | BR-59            |

### 4.3. Security

| Category       | Requirement                                                         |
| -------------- | ------------------------------------------------------------------- |
| Access control | Tour Guide chỉ xem incident của tour mình                        |
| Sensitive data | Tọa độ GPS và thông tin học sinh không được log plaintext |
| Offline token  | JWT offline phải có TTL ngắn (BR-85)                             |

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Entity Diagram

```plantuml
@startuml Incident_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontStyle bold

class IncidentReport {
  + id: UUID
  + tourId: UUID                  ' soft ref — ADR-INC-01
  + tourInstanceId: UUID?
  + reporterId: UUID              ' soft ref
  + reporterRole: ReporterRole
  + incidentType: IncidentType
  + severity: IncidentSeverity
  + status: IncidentStatus
  + title: String
  + description: String?
  + incidentTime: DateTime
  + locationText: String?
  + latitude: Double?
  + longitude: Double?
  + affectedStudentIds: String    ' JSON array — ADR-INC-01
  + lastCheckpointId: UUID?
  + lastTrackerSnapshot: String?  ' JSON snapshot for EMG-01
  + acknowledgedBy: UUID?
  + acknowledgedAt: DateTime?
  + resolvedBy: UUID?
  + resolvedAt: DateTime?
  + resolutionNote: String?
  + isOfflineCreated: Boolean
  + createdAt: DateTime
  + updatedAt: DateTime
}

class IncidentEvidence {
  + id: UUID
  + incidentId: UUID             ' soft ref — no FK
  + evidenceType: EvidenceType
  + fileUrl: String?
  + noteContent: String?
  + description: String?
  + uploadedBy: UUID
  + uploadedAt: DateTime
}

enum IncidentType {
  MEDICAL
  BEHAVIORAL
  INJURY
  LOST_STUDENT
  DELAY
  PROPERTY_DAMAGE
  OTHER
}

enum IncidentSeverity {
  LOW
  MEDIUM
  HIGH
  CRITICAL
}

enum IncidentStatus {
  OPEN
  ACKNOWLEDGED
  ESCALATED
  RESOLVED
  CLOSED
}

enum EvidenceType {
  IMAGE
  VIDEO
  NOTE
  TRACKER_SNAPSHOT
  ATTENDANCE_SNAPSHOT
  DOCUMENT
}

IncidentReport "1" *-- "0..*" IncidentEvidence : has
IncidentReport --> IncidentType
IncidentReport --> IncidentSeverity
IncidentReport --> IncidentStatus
IncidentEvidence --> EvidenceType

@enduml
```

### 5.2. Database Schema (SQL — V36)

```sql
-- Xem: database/sql-reference/V36__incident_management.sql

CREATE TABLE incident_reports (
    id                      UUID PRIMARY KEY,
    tour_id                 UUID            NOT NULL,   -- soft ref
    tour_instance_id        UUID,
    reporter_id             UUID            NOT NULL,   -- soft ref
    reporter_role           VARCHAR(30)     NOT NULL,
    incident_type           VARCHAR(30)     NOT NULL,
    severity                VARCHAR(20)     NOT NULL,
    status                  VARCHAR(20)     NOT NULL DEFAULT 'OPEN',
    title                   VARCHAR(300)    NOT NULL,
    description             TEXT,
    incident_time           TIMESTAMPTZ     NOT NULL,
    location_text           VARCHAR(500),
    latitude                DOUBLE PRECISION,
    longitude               DOUBLE PRECISION,
    affected_student_ids    TEXT,                       -- JSON array
    last_checkpoint_id      UUID,
    last_tracker_snapshot   TEXT,                       -- JSON snapshot
    acknowledged_by         UUID,
    acknowledged_at         TIMESTAMPTZ,
    resolved_by             UUID,
    resolved_at             TIMESTAMPTZ,
    resolution_note         TEXT,
    is_offline_created      BOOLEAN         NOT NULL DEFAULT FALSE,
    created_at              TIMESTAMPTZ     NOT NULL,
    updated_at              TIMESTAMPTZ     NOT NULL
);

CREATE TABLE incident_evidences (
    id              UUID PRIMARY KEY,
    incident_id     UUID            NOT NULL,           -- soft ref
    evidence_type   VARCHAR(30)     NOT NULL,
    file_url        VARCHAR(1000),
    note_content    TEXT,
    description     VARCHAR(500),
    uploaded_by     UUID            NOT NULL,
    uploaded_at     TIMESTAMPTZ     NOT NULL
);
```

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence Diagram — UC-INC-01: Tạo sự cố (Happy Path)

```plantuml
@startuml Incident_Create_HappyPath
actor "Tour Guide" as Guide
participant "IncidentController" as Controller
participant "IncidentService" as Service
participant "IncidentReportRepository" as Repo
database "PostgreSQL" as DB
participant "ApplicationEventPublisher" as Events

Guide -> Controller : POST /v1/incidents\n{tourId, incidentType, severity, title, ...}
activate Controller
Controller -> Controller : Validate JWT (ROLE_TOUR_GUIDE / ROLE_TEACHER)
Controller -> Service : createIncident(request, reporterId, reporterRole)
activate Service
Service -> Service : Build IncidentReport entity\n(status=OPEN, id=UUID.randomUUID())
Service -> Repo : save(incident)
activate Repo
Repo -> DB : INSERT INTO incident_reports
DB --> Repo : saved record
deactivate Repo
Service -> Events : publish(IncidentCreatedEvent)
Service --> Controller : IncidentReportResponse
deactivate Service
Controller --> Guide : HTTP 201 Created\n{id, status: "OPEN", ...}
deactivate Controller
@enduml
```

### 6.2. Sequence Diagram — UC-EMG-01: Mất học sinh (Emergency Path)

```plantuml
@startuml Incident_MissingStudent_Emergency
actor "Tour Guide" as Guide
participant "IncidentController" as Controller
participant "IncidentService" as Service
database "PostgreSQL" as DB
participant "Events" as Events
participant "Notification\nModule" as Notify

Guide -> Controller : POST /v1/incidents/missing-student\n{tourId, missingStudentId, lastSeenDescription}
activate Controller
Controller -> Service : handleMissingStudent(request)
activate Service
Service -> Service : Build IncidentReport\n(type=LOST_STUDENT, severity=CRITICAL\nstatus=OPEN)
Service -> Service : Attach tracker snapshot\n(lastTrackerSnapshot from context)
Service -> DB : INSERT incident_reports
Service -> Events : publish(MissingStudentEscalatedEvent)
Events -> Notify : Push notification\n→ Tour Manager\n→ All Teachers\n→ Emergency contacts
Service --> Controller : IncidentReportResponse
deactivate Service
Controller --> Guide : HTTP 201\n{id, severity: "CRITICAL", ...}
deactivate Controller
@enduml
```

### 6.3. State Machine — IncidentStatus

```plantuml
@startuml Incident_StateMachine
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> OPEN : Tạo sự cố (UC-INC-01 / UC-EMG-01)

OPEN --> ACKNOWLEDGED : Tour Manager tiếp nhận (UC-INC-03)
OPEN --> ESCALATED    : Auto-escalate sau ${X} phút (BR-102)\n[không có ai tiếp nhận]

ACKNOWLEDGED --> ESCALATED : Tour Manager leo thang thủ công (UC-INC-04)\n[chỉ leo thang lên mức cao hơn — BR-101]
ACKNOWLEDGED --> RESOLVED  : Tour Manager giải quyết (UC-INC-05)\n[cần resolutionNote ≥ 20 ký tự — BR-105]

ESCALATED --> RESOLVED : Tour Manager giải quyết (UC-INC-05)

RESOLVED --> CLOSED : Tour Manager đóng (optional)

note right of OPEN
  Invariant: offlineCreated=true
  được chấp nhận nếu JWT hợp lệ
  (FR-21, BR-85)
end note

note right of RESOLVED
  Invariant: KHÔNG có DELETE.
  Record tồn tại vĩnh viễn.
  (BR-58)
end note
@enduml
```

---

## 7. Domain Event Catalog

### 7.1. Events Published (Phát ra)

| Event Name                       | Trigger                        | Publisher                     | Subscriber(s)                       | Async? |
| -------------------------------- | ------------------------------ | ----------------------------- | ----------------------------------- | ------ |
| `IncidentCreatedEvent`         | Tạo incident mới             | `IncidentServiceImpl`       | Notification, Audit                 | Yes    |
| `IncidentEscalatedEvent`       | Escalate thủ công hoặc auto | `IncidentReviewServiceImpl` | Notification, Audit                 | Yes    |
| `IncidentResolvedEvent`        | Resolve incident               | `IncidentReviewServiceImpl` | Notification, Parent Portal, Audit  | Yes    |
| `MissingStudentEscalatedEvent` | UC-EMG-01 mất học sinh       | `IncidentServiceImpl`       | Notification (CRITICAL push), Audit | Yes    |

### 7.2. Payload Schema

```java
// IncidentCreatedEvent.java
public record IncidentCreatedEvent(
    UUID incidentId,
    UUID tourId,
    String incidentType,
    String severity,
    UUID reporterId,
    String reporterRole,
    boolean isOfflineCreated,
    Instant occurredAt
) {}

// MissingStudentEscalatedEvent.java
public record MissingStudentEscalatedEvent(
    UUID incidentId,
    UUID tourId,
    UUID missingStudentId,
    String lastSeenDescription,
    Double reporterLatitude,
    Double reporterLongitude,
    Instant occurredAt
) {}
```

---

## 8. Interface Specification

### 8.1. Backend Service Interfaces

```java
// IncidentService.java
public interface IncidentService {
    IncidentReportResponse createIncident(CreateIncidentRequest req, UUID reporterId, String reporterRole);
    IncidentEvidenceResponse attachEvidence(UUID incidentId, AttachEvidenceRequest req, UUID uploadedBy);
    IncidentReportResponse handleMissingStudent(MissingStudentRequest req, UUID reporterId, String reporterRole);
    IncidentReportResponse getById(UUID incidentId);
    List<IncidentSummaryResponse> getByTour(UUID tourId, IncidentStatus statusFilter);
    List<IncidentSummaryResponse> getMyIncidents(UUID reporterId);
    List<IncidentSummaryResponse> getByStudentId(UUID studentId);
}

// IncidentReviewService.java
public interface IncidentReviewService {
    IncidentReportResponse acknowledge(UUID incidentId, UUID managerId);
    IncidentReportResponse escalate(UUID incidentId, EscalateIncidentRequest req, UUID managerId);
    IncidentReportResponse resolve(UUID incidentId, ResolveIncidentRequest req, UUID managerId);
    IncidentStatisticsResponse getStatistics(UUID tourId);
    void autoEscalateStaleIncidents();  // @Scheduled — BR-102
}
```

### 8.2. Flutter Repository Interface

```dart
// incident_repository.dart
abstract class IncidentRepository {
  Future<IncidentReport> createIncident({ ... });
  Future<IncidentEvidence> attachEvidence({ ... });
  Future<IncidentReport> handleMissingStudent({ ... });
  Future<IncidentReport> getIncidentById(String incidentId);
  Future<List<IncidentReport>> getIncidentsByTour(String tourId, {IncidentStatus? statusFilter});
  Future<List<IncidentReport>> getMyIncidents();
  Future<List<IncidentReport>> getIncidentsByStudent(String studentId);
}
```

---

## 9. API Specification

### 9.1. Field-side Endpoints (Mobile — Tour Guide / Teacher)

| Method   | Path                                         | Auth Level | Required Roles                                | Idempotent? |
| -------- | -------------------------------------------- | ---------- | --------------------------------------------- | ----------- |
| `POST` | `/api/v1/incidents`                        | JWT Bearer | `TOUR_GUIDE`, `TEACHER`                   | No          |
| `POST` | `/api/v1/incidents/{id}/evidence`          | JWT Bearer | `TOUR_GUIDE`, `TEACHER`                   | No          |
| `POST` | `/api/v1/incidents/missing-student`        | JWT Bearer | `TOUR_GUIDE`, `TEACHER`                   | No          |
| `GET`  | `/api/v1/incidents/{id}`                   | JWT Bearer | `TOUR_GUIDE`, `TEACHER`, `TOUR_MANAGER` | Yes         |
| `GET`  | `/api/v1/incidents?tourId=&status=`        | JWT Bearer | `TOUR_GUIDE`, `TEACHER`                   | Yes         |
| `GET`  | `/api/v1/incidents/my`                     | JWT Bearer | `TOUR_GUIDE`, `TEACHER`                   | Yes         |
| `GET`  | `/api/v1/incidents/by-student/{studentId}` | JWT Bearer | `PARENT`, `TOUR_MANAGER`                  | Yes         |

### 9.2. Management Endpoints (Web — Tour Manager)

| Method    | Path                                                | Auth Level | Required Roles   |
| --------- | --------------------------------------------------- | ---------- | ---------------- |
| `GET`   | `/api/v1/management/incidents?tourId=&status=`    | JWT Bearer | `TOUR_MANAGER` |
| `PATCH` | `/api/v1/management/incidents/{id}/acknowledge`   | JWT Bearer | `TOUR_MANAGER` |
| `PATCH` | `/api/v1/management/incidents/{id}/escalate`      | JWT Bearer | `TOUR_MANAGER` |
| `PATCH` | `/api/v1/management/incidents/{id}/resolve`       | JWT Bearer | `TOUR_MANAGER` |
| `GET`   | `/api/v1/management/incidents/statistics?tourId=` | JWT Bearer | `TOUR_MANAGER` |

### 9.3. Request / Response Schemas

#### `POST /api/v1/incidents` — Tạo sự cố mới

**Request Body:**

```json
{
  "tourId": "uuid-v4",
  "tourInstanceId": "uuid-v4",
  "incidentType": "MEDICAL",
  "severity": "HIGH",
  "title": "Học sinh bị ngã tại khu vực A",
  "description": "Học sinh Nguyễn Văn A ngã tại bậc thang...",
  "incidentTime": "2026-07-16T09:30:00Z",
  "locationText": "Khu vực bãi biển số 2",
  "latitude": 10.762622,
  "longitude": 106.660172,
  "affectedStudentIds": ["student-uuid-1"],
  "offlineCreated": false
}
```

**Response — 201 Created:**

```json
{
  "id": "incident-uuid",
  "status": "OPEN",
  "severity": "HIGH",
  "incidentType": "MEDICAL",
  "title": "Học sinh bị ngã tại khu vực A",
  "reporterId": "reporter-uuid",
  "reporterRole": "TOUR_GUIDE",
  "incidentTime": "2026-07-16T09:30:00Z",
  "offlineCreated": false,
  "createdAt": "2026-07-16T09:31:05Z",
  "updatedAt": "2026-07-16T09:31:05Z"
}
```

#### `POST /api/v1/incidents/missing-student` — Mất học sinh (UC-EMG-01)

**Request Body:**

```json
{
  "tourId": "uuid-v4",
  "missingStudentId": "student-uuid",
  "lastSeenDescription": "Nhìn thấy lần cuối tại khu vực bãi tắm lúc 10:30",
  "reporterLatitude": 10.762622,
  "reporterLongitude": 106.660172
}
```

**Response — 201 Created:**

```json
{
  "id": "incident-uuid",
  "status": "OPEN",
  "severity": "CRITICAL",
  "incidentType": "LOST_STUDENT",
  "title": "⚠ KHẨN CẤP: Mất liên lạc học sinh",
  "createdAt": "2026-07-16T10:32:00Z"
}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code        | HTTP Status | Message (VI)                      | Trigger Condition                                     |
| ----------- | ----------- | --------------------------------- | ----------------------------------------------------- |
| `INC-001` | 400         | Dữ liệu không hợp lệ         | Missing required fields (title, tourId, incidentType) |
| `INC-002` | 404         | Không tìm thấy sự cố         | incidentId không tồn tại                           |
| `INC-003` | 403         | Không đủ quyền                | User không thuộc tour này                          |
| `INC-004` | 409         | Leo thang không hợp lệ         | Cố leo thang xuống mức thấp hơn (BR-101)         |
| `INC-005` | 409         | Sự cố đã được giải quyết | Cố thao tác trên RESOLVED/CLOSED incident          |
| `INC-006` | 400         | Ghi chú giải quyết quá ngắn  | resolutionNote < 20 ký tự (BR-105)                  |
| `INC-007` | 500         | Lỗi hệ thống                   | Unexpected server error                               |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1. Prerequisites

- [X] ADR-INC-01 và ADR-INC-02 đã được Accepted
- [X] `@EnableScheduling` đã có trong `VentourKidsApplication.java`
- [ ] DPO review dữ liệu học sinh trong incident_reports
- [ ] Migration V36 đã test trên staging

### 11.2. Database Migration

```bash
# Áp dụng migration V36 (sql-reference — thực tế cần chạy qua Supabase hoặc psql)
psql -h $POSTGRES_HOST -U $POSTGRES_USER -d $POSTGRES_DB \
  -f database/sql-reference/V36__incident_management.sql
```

### 11.3. Environment Variables

```bash
# Thêm vào .env hoặc deployment config
INCIDENT_AUTO_ESCALATE_MINUTES=30        # BR-102: threshold leo thang tự động
INCIDENT_AUTO_ESCALATE_CHECK_MS=300000   # Interval kiểm tra (5 phút)
```

### 11.4. Mobile — Flutter Code Generation

```bash
cd 05-Development/ventourkid-mobile
dart run build_runner build --delete-conflicting-outputs
# Expected: "Built with build_runner in Xs; wrote 8 outputs."
```

### 11.5. Route Registration (TODO)

```dart
// Thêm vào app router (lib/app/router.dart hoặc tương đương)
...incidentRoutes,   // từ lib/features/incident/routes.dart
```

### 11.6. Web — Page Registration (TODO)

```jsx
// Thêm vào sidebar/navigation của web app
{ path: '/incidents', component: <IncidentManagementPage /> },
{ path: '/incidents/statistics', component: <IncidentStatisticsPage /> },
```

### 11.7. Deployment Checklist

- [X] V36 migration đã tạo (sql-reference)
- [X] `@EnableScheduling` active
- [X] Backend API compiled (no errors)
- [X] Flutter code-gen completed
- [ ] Staging deployment OK
- [ ] Health check: `GET /actuator/health` → 200
- [ ] Smoke test: Tạo 1 incident test → verify DB record

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện                              | Ngưỡng           | Người quyết định    |
| ----------------------------------------- | ------------------ | ------------------------ |
| Error rate tăng sau deploy               | > 5% trong 5 phút | On-call Engineer         |
| Incident auto-escalation không chạy     | > 10 phút delay   | Tech Lead                |
| Missing student alert không gửi được | Bất kỳ case nào | Tech Lead ngay lập tức |

### 12.2. Rollback Procedure

```bash
# Bước 1: Revert migration V36
psql -h $HOST -U $USER -d $DB -c "
  DROP TABLE IF EXISTS incident_evidences;
  DROP TABLE IF EXISTS incident_reports;
"

# Bước 2: Revert code
git revert HEAD  # hoặc git checkout [previous-commit]

# Bước 3: Verify
curl -X GET https://[host]/actuator/health
```

---

## 13. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint                            | `GUEST` | `PARENT`   | `TOUR_GUIDE` | `TEACHER` | `TOUR_MANAGER` | `ADMIN` |
| ----------------------------------- | --------- | ------------ | -------------- | ----------- | ---------------- | --------- |
| `POST /incidents`                 | ❌        | ❌           | ✅ Own Tour    | ✅ Own Tour | ❌               | ✅        |
| `POST /incidents/{id}/evidence`   | ❌        | ❌           | ✅ Own Tour    | ✅ Own Tour | ❌               | ✅        |
| `POST /incidents/missing-student` | ❌        | ❌           | ✅ Own Tour    | ✅ Own Tour | ❌               | ✅        |
| `GET /incidents/{id}`             | ❌        | ✅ Own Child | ✅ Own Tour    | ✅ Own Tour | ✅ All           | ✅        |
| `GET /incidents?tourId=`          | ❌        | ❌           | ✅ Own Tour    | ✅ Own Tour | ✅ All           | ✅        |
| `GET /incidents/by-student/{id}`  | ❌        | ✅ Own Child | ❌             | ✅ Own Tour | ✅ All           | ✅        |
| `PATCH .../acknowledge`           | ❌        | ❌           | ❌             | ❌          | ✅               | ✅        |
| `PATCH .../escalate`              | ❌        | ❌           | ❌             | ❌          | ✅               | ✅        |
| `PATCH .../resolve`               | ❌        | ❌           | ❌             | ❌          | ✅               | ✅        |
| `GET .../statistics`              | ❌        | ❌           | ❌             | ❌          | ✅ Own Tours     | ✅        |

---

## 14. AI Prompt Constraints (CASE 2.0)

---

## 15. Addendum - UC-EMG-01 Tracker Source Policy

### Context

Not every student has an individual GPS tracker. Only students with special monitoring needs may have a personal tracker. Regular students are only associated with vehicle GPS and operational checkpoints.

### Decision

`POST /api/v1/incidents/missing-student` must not assume that `missingStudentId` has a personal GPS device. The request accepts tracker context hints:

| Field                | Meaning                                               |
| -------------------- | ----------------------------------------------------- |
| `trackerType`      | `STUDENT_GPS`, `VEHICLE_GPS`, or `NONE`         |
| `vehicleId`        | Used when`trackerType = VEHICLE_GPS`                |
| `studentDeviceId`  | Used when`trackerType = STUDENT_GPS`                |
| `lastCheckpointId` | Last known checkpoint if available from field context |

### Snapshot Rules

| Case                              | `lastTrackerSnapshot.source` | Operational meaning                                                          |
| --------------------------------- | ------------------------------ | ---------------------------------------------------------------------------- |
| Student has personal GPS          | `STUDENT_DEVICE`             | Use latest student-device telemetry when Tracker module is connected.        |
| Regular student, vehicle GPS only | `VEHICLE`                    | Use the related vehicle telemetry as context, not as exact student location. |
| No tracker context                | `NONE`                       | Search relies on last checkpoint, reporter GPS, and last-seen description.   |

Until the Tracker module lookup is wired, backend stores a JSON envelope with `lookupStatus = PENDING_TRACKER_MODULE`, `DEVICE_ID_NOT_PROVIDED`, `VEHICLE_ID_NOT_PROVIDED`, or `NO_TRACKER_AVAILABLE`. This prevents the incident from presenting vehicle GPS as if it were exact student GPS.

> Các constraints đã được inject vào AI session khi implement module này.

### 14.1 Constraint Summary Table

| #  | Constraint                                                                            | Source              | Đã áp dụng                                        |
| -- | ------------------------------------------------------------------------------------- | ------------------- | ----------------------------------------------------- |
| C1 | Không dùng DB Foreign Key cho cross-context references. Dùng raw UUID + JSON array | ADR-INC-01 (ADR-02) | ✅`affected_student_ids TEXT`                       |
| C2 | Records KHÔNG BAO GIỜ bị xóa. Chỉ transition status. Không có DELETE endpoint  | BR-58               | ✅ Không có DELETE ở bất kỳ controller nào      |
| C3 | Auto-escalation phải configurable qua env`INCIDENT_AUTO_ESCALATE_MINUTES`          | BR-102              | ✅`@Value("${incident.auto-escalate-minutes}")`     |
| C4 | UC-EMG-01 phải tạo incident với`severity=CRITICAL`, `type=LOST_STUDENT`        | BR-103              | ✅ Hardcoded trong`handleMissingStudent()`          |
| C5 | Mobile phải hỗ trợ offline với flag`offlineCreated=true`                        | FR-21, BR-85        | ✅`is_offline_created` column + Flutter flag        |
| C6 | Chỉ leo thang lên mức cao hơn (LOW→MEDIUM→HIGH→CRITICAL), không xuống        | BR-101              | ✅ Validate trong`escalate()`                       |
| C7 | ResolutionNote phải ≥ 20 ký tự                                                    | BR-105              | ✅ Zod schema + Java validation                       |
| C8 | `@EnableScheduling` phải có ở main class                                         | BR-102              | ✅ Đã có sẵn trong`VentourKidsApplication.java` |

---

*EDS v2.0 — KTBMS-INCIDENT-IMP-001 — Epic 17 Incident & Emergency Management*
*Tài liệu này được tạo bởi Antigravity AI + G70 Team ngày 2026-07-16*

---

## 🔗 NOTE THÊM MỚI (2026-07-30) — INTEGRATION: Incident là điểm hội tụ dữ liệu vận hành

> **Mục đích:** khi HDV báo sự cố (hoặc hệ tự phát hiện), incident phải gom **ngữ cảnh thật** từ tracking + attendance + operation plan để ops xử lý nhanh. Hub: Operation Plan (`KTBMS-OPPLAN-EDS-002` §NOTE).

### Việc phải làm Ở PHÍA INCIDENT (module này)
1. **Lấp CONTEXT SNAPSHOT thật (P0 — quan trọng nhất):** hiện `IncidentServiceImpl` có TODO Phase 4 (dòng ~43, ~181): `TRACKER_SNAPSHOT`/`ATTENDANCE_SNAPSHOT` **vẫn là placeholder JSON**. Khi tạo `LOST_STUDENT`:
   - Lấy **vị trí tracker cuối** của em (API tracking "last location by rosterStudentId" — xem `TRACKING_PRODUCT_INTEGRATION_EDS` §NOTE).
   - Lấy **điểm danh gần nhất** của em (API attendance "last record by rosterStudentId" — xem `KTBMS-FACE-IMP-003` §NOTE).
   - Lấy **xe/HDV/checkpoint** của em qua `TripContextService` (OPPLAN).
   - `IncidentReport.last_checkpoint_id` đã có ✅ — chỉ cần điền thêm evidence thật.
2. **Nhận `AttendanceMismatchEvent` (P1):** listener → tạo `IncidentReport` `LOST_STUDENT` tự động (kèm danh sách em thiếu) → auto-escalation `@Scheduled` + notification (`IncidentNotificationListener` đã wired ✅).
3. **Nhận SOS/alert từ Tracking (P1 — chốt 1 nguồn):** Tracking có endpoint SOS/incident riêng; nên để **Tracking chỉ phát tín hiệu**, còn **`features.incident` là nơi tạo `IncidentReport` chuẩn** (tránh 2 nguồn sự thật). `TRACKING_INCIDENT_MANAGE` bắc cầu quyền.
4. **Fix phân quyền (P1 — security):** `GET /incidents/by-student/{studentId}` có TODO (BR-59) — **chưa kiểm phụ huynh gọi có đúng là cha/mẹ của em đó**. Cần validate parent-link (`parent_links`/`parent_child_links`) trước khi trả.
5. **Incident theo checkpoint (mục tiêu 5):** giữ `last_checkpoint_id`; UI HDV gắn checkpoint hiện tại khi báo (xem `KTBMS-OPPLAN-EDS-003` §NOTE).

### Đã có sẵn (không phải làm lại)
- Field/management-side: create/evidence/missing-student/acknowledge/escalate/resolve/statistics ✅; auto-escalation `@Scheduled` ✅; `MissingStudentEscalatedEvent` → `IncidentNotificationListener` ✅.

### ⚠️ 3 BƯỚC BẮT BUỘC trước khi code phần integration này
1. **Đọc lại code incident hiện tại của bạn trên nhánh** và **so sánh với note này** — liệt kê: snapshot còn placeholder ở đâu, listener mismatch/SOS có chưa, parent-link check ở `by-student` có chưa.
2. **So sánh với kế hoạch develop của bạn** — snapshot thật + ingest event khớp/xung đột/bổ sung gì với backlog (Phase 4)?
3. **Phân tích kỹ note integration** và **cho ý kiến đánh giá**: phụ thuộc `TripContextService`/API tracking/attendance (cross-team), rủi ro 2 nguồn incident, ưu tiên P0 snapshot, ước lượng công sức. Gửi đánh giá rồi mới code.
