# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Đặc tả Kỹ thuật — Tracking Product Integration

| Field                    | Value                                                                                      |
| ------------------------ | ------------------------------------------------------------------------------------------ |
| **Document ID**    | `VTK-TRK-PROD-IMP-001`                                                                   |
| **Version**        | `1.1` — đối chiếu code 2026-07-29                                                     |
| **Date**           | `2026-07-29`                                                                             |
| **Status**         | `Approved — reconciled to code (surface đã mở rộng)`                                |

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — API surface thực tế (12 controller, `features.tracking`)
> Tài liệu gốc (v1.0, 2026-06-25) đúng về kiến trúc nhưng surface đã lớn hơn nhiều. Endpoint thật (base `/api/v1/tracking`):
> - **Telemetry ingest** (`TelemetryController`): `POST /telemetry`, `/telemetry/batch`, `/device-telemetry` (device tách khỏi JWT user; HMAC + replay protection). Nguồn: **MQTT** (`MqttTelemetryListener`) + REST. `TelemetryIngestService`/`TelemetrySignatureVerifier`/`TelemetrySyncProcessor`.
> - **Realtime** (`TrackingRealtimeController`): `POST /realtime-tickets` + `GET /stream` (**SSE**, `TrackingSseService`).
> - **Location/trail** (`LocationSnapshotController`/`TrackingTrailController`): `GET /locations[/{assignmentId}]`, `/route`, `/assignments/{assignmentId}/trail`.
> - **Operations** (`TrackingOperationController`): `GET /operations`, `/operations/{opId}/snapshot`, `/staff`, `POST /operations/{opId}/claim`.
> - **Assignments** (`TrackingAdminController` @ `/assignments`): `GET /operations/{opId}`, `DELETE /{id}`, `POST /replace`, `/{id}/replacement-preview`, `/{id}/replace-device` (`TrackerAssignmentService`/`TrackerReplacementService`).
> - **Devices** (`TrackingDeviceAdminController` @ `/devices`): **`GET /available`** (MỚI — pull 2026-07, liệt kê device rảnh để gán), `GET /{deviceCode}`, `PATCH /{deviceCode}/credential`, `GET /provisioning-bundle`, `GET /qr`, `POST /broker-sync/retry`, `POST /revoke`. Cấp phát qua **Mosquitto dynamic security** (`MosquittoDynamicSecurityClient`, `BrokerProvisioningWorker`); credential mã hoá (`DeviceCredentialCryptoService`); QR (`DeviceQrCodeService`).
> - **Alerts** (`TrackingAlertController`): `GET /operations/{opId}/alerts`, acknowledge/resolve (per-op + `/alerts/ack`,`/alerts/resolve`).
> - **Incidents/SOS** (`TrackingIncidentController`): `POST /incidents`, `/operations/{opId}/incidents`, `/incidents/{id}/resolve`, **`POST /operations/{opId}/sos`**.
> - **Vehicle journeys** (`VehicleJourneyController`): `POST /journeys/start`, `PATCH /journeys/{id}/status`, `GET /journeys/operations/{opId}`, `POST /operations/{opId}/vehicles/{vId}/journeys/departure`·`/arrival`.
> - **Policy** (`OperationTrackingPolicyController` @ `/operations/{opId}/policy`); **ETA** (`RouteEtaService`/`TrackingEtaService`, `GeoMath`).
> - `GpsDevice`: `credentialStatus` (ACTIVE), `provisioningStatus` (READY) — chuỗi. Tracker registry status (AVAILABLE/IN_USE/…) xem `KTBMS-RESOURCE-EDS-004`. F1: `operationPlanId` = `operation_plans.id`. `ddl-auto: none`.
> Các mục §5–§9 dưới đây là nền tảng ban đầu — đọc kèm surface thực tế ở trên.
| **Document Owner** | `DuyHV — Tech Lead`                                                                     |
| **Author**         | `AI Agent — Engineering Spec Generator`                                                 |
| **Reviewed by**    | `[ ] Pending — Tech Lead`                                                               |
| **DPO Sign-off**   | `[ ] Pending` *(bắt buộc — module xử lý GPS/LBS PII, dữ liệu vị trí trẻ em)* |
| **Approved by**    | `[ ] Pending — Principal Architect`                                                     |
| **Last Review**    | `2026-06-25`                                                                             |
| **Based on EDS**   | `v2.0`                                                                                   |

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ.

| Ngày      | Người thực hiện | Nội dung thay đổi                                                                                                                                                                                                                                                                                                                              |
| ---------- | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-06-25 | AI Agent            | Tạo tài liệu lần đầu — EDS cho Tracking Product Integration                                                                                                                                                                                                                                                                                |
| 2026-06-26 | AI Agent            | Align Traceability Matrix and tracking scope with new SRS; replace incorrect FR/UC/BR mappings; update vehicle-based tracking, selected individual tracker, MQTT/device auth, NFR, API, test scenarios.                                                                                                                                           |
| 2026-06-26 | AI Agent            | Resolve second review blockers: remove raw deviceSecret from telemetry payloads, separate device telemetry from JWT user roles, defer phone-as-tracker, standardize error codes, add HMAC/replay protection, clarify school-confirmed authorization, mark geofence as optional/future, tighten role-based DTO visibility and authorization scope. |
| 2026-06-26 | AI Agent            | Final cleanup: fix REST telemetry PlantUML actor, separate POST telemetry and GET location API samples, propagate resolved Open Questions into ADR/NFR/Data Structure, align gps_devices creation plan, mark geofence consistently as Optional/Future, and clean remaining implementation wording.                                                |
| 2026-06-26 | AI Agent            | Final consistency cleanup: clarify geofence as Optional/Future in ADR and mobile flow, standardize TIMESTAMPTZ in migration, align telemetry dedup logic with eventId/sequenceNo, update gps_devices assumption, mark GeofenceService interface optional, and split 401 no-JWT from 403 scope-denied samples.                                     |

---

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết (Traceability Matrix)](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records (ADR)](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements &amp; SLA](#4-non-functional-requirements--sla)
5. [Static Modeling (Mô hình Tĩnh)](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling (Mô hình Động)](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification (Đặc tả Giao diện)](#8-interface-specification-đặc-tả-giao-diện)
9. [API Specification](#9-api-specification)
10. [MQTT Specification](#10-mqtt-specification)
11. [Web Tracking Dashboard Contract](#11-web-tracking-dashboard-contract)
12. [Mobile TrackAsia Rendering Contract](#12-mobile-trackasia-rendering-contract)
13. [Bảng mã lỗi (Error Codes)](#13-bảng-mã-lỗi-error-codes)
14. [Quy trình Triển khai (Step-by-Step)](#14-quy-trình-triển-khai-step-by-step)
15. [Rollback &amp; Incident Runbook](#15-rollback--incident-runbook)
16. [Kịch bản Kiểm thử Chi tiết](#16-kịch-bản-kiểm-thử-chi-tiết)
17. [Mẫu thử thực tế (API Verification Samples)](#17-mẫu-thử-thực-tế-api-verification-samples)
18. [Bảng tổng hợp phân quyền (Authorization Matrix)](#18-bảng-tổng-hợp-phân-quyền-authorization-matrix)
19. [AI Prompt Constraints (CASE 2.0)](#19-ai-prompt-constraints-case-20)

---

## 1. Tổng quan Module

> Module Tracking Product Integration xử lý vehicle GPS/LBS tracking như lớp vị trí mặc định cho tour, selected individual tracker cho học sinh cần giám sát cao, telemetry ingestion từ thiết bị GPS/LBS, tracker assignment/replacement bằng QR/device code, last known location, tracker status, và dữ liệu map đã được lọc theo quyền. Student groups không phải GPS tracking targets trong MVP; group chỉ là cấu trúc nghiệp vụ để phân công học sinh/giáo viên/hướng dẫn viên.

| Field                           | Value                                                                                                                                                                                                                                |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Module Name**           | `Tracking Product Integration`                                                                                                                                                                                                     |
| **Bounded Context**       | `Tracking`                                                                                                                                                                                                                         |
| **Data Classification**   | `Sensitive-PII`                                                                                                                                                                                                                    |
| **Compliance Scope**      | `Vietnamese personal data protection principles — school-confirmed authorization/authorization, purpose limitation, data minimization, access control, auditability. Specific legal references: TBD / DPO verification required.` |
| **Upstream Dependencies** | `Identity (auth/JWT), Operation (operation_plans, tour_groups, vehicles), School (students, authorization), Tracker Device (gps_devices, tracker_assignments)`                                                                     |
| **Downstream Consumers**  | `Web Tracking Dashboard, Mobile Tracking Map, Incident Module, Notification Module, Report Module`                                                                                                                                 |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID                  | Loại | Mô tả yêu cầu theo SRS mới                                                                                                                                                                                | Thành phần Code                                                                                                                                              | Compliance Target                         | ADR liên quan                              |
| ------------------------------- | ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- | ------------------------------------------- |
| `FR-09`                       | FR    | Vehicle-Based Tracking & Selected Tracker Management: vehicle GPS/LBS tracking, selected individual tracker, QR-based device assignment/replacement, telemetry ingestion, last known location, tracking alerts | `TelemetryService`, `TrackerAssignmentService`, `DeviceRegistryService`, `TrackerStateService`, `LastKnownLocationService`, `TrackingAlertService` | Sensitive-PII / child location data       | ADR-001, ADR-004, ADR-005, ADR-009, ADR-010 |
| `FR-10`                       | FR    | Map Monitoring: TrackAsia/Map Provider displays vehicle route progress and selected child location when assigned and authorized                                                                                | `LocationSnapshotController`, `TrackingVisibilityService`, `TrackAsiaAdapter`, `RouteEtaService`                                                       | Sensitive-PII / child location visibility | ADR-001, ADR-006, ADR-009                   |
| `FR-19`                       | FR    | Emergency Tracker Replacement: Tour Guide replaces failed/lost tracker in the field and Tour Manager is notified with audit history                                                                            | `TrackerReplacementService`, `QrDeviceValidationService`, `AuditLogService`, `NotificationService`                                                     | Auditability / child safety               | ADR-001, ADR-010                            |
| `FR-21`                       | FR    | Offline Field Operation Sync: offline field data and tracker replacement are saved locally and synchronized later                                                                                              | `OfflineOperationQueue`, `OfflineSyncService`, `SyncConflictService`                                                                                     | Reliability / auditability                | ADR-001                                     |
| `FR-22`                       | FR    | Emergency / Lost Child Escalation: missing student workflow uses latest tracker data if available, attendance/headcount, guide/bus/group info                                                                  | `MissingStudentEscalationService`, `IncidentLocationSnapshotService`, `NotificationService`                                                              | Child safety / emergency response         | ADR-001, ADR-009                            |
| `UC-TRK-01`                   | UC    | Register Tracker Device                                                                                                                                                                                        | `DeviceRegistryService`, `GpsDeviceRepository`                                                                                                             | Device governance                         | ADR-005                                     |
| `UC-OPS-06`                   | UC    | Assign Vehicle Tracker                                                                                                                                                                                         | `TrackerAssignmentService`, `OperationPlanService`                                                                                                         | Operational control                       | ADR-001, ADR-005                            |
| `UC-OPS-07`                   | UC    | Prepare Selected Individual Tracker Plan                                                                                                                                                                       | `TrackerAssignmentService`, `AuthorizationScopeService`, `DeviceAvailabilityService`                                                                     | Authorization / child safety              | ADR-010                                     |
| `UC-TRK-02`                   | UC    | Pair Tracker with Vehicle or Selected Student                                                                                                                                                                  | `TrackerPairingService`, `QrDeviceValidationService`, `TrackerAssignmentRepository`                                                                      | Assignment auditability                   | ADR-005, ADR-010                            |
| `UC-TRK-03`                   | UC    | Ingest Telemetry                                                                                                                                                                                               | `TelemetryIngestionService`, `TelemetryController`, `MqttTelemetryListener`                                                                              | Telemetry integrity                       | ADR-004, ADR-005                            |
| `UC-TRK-04`                   | UC    | View Tracker Battery and Signal Status                                                                                                                                                                         | `TrackerStateService`, `LocationSnapshotController`                                                                                                        | Operational visibility                    | ADR-009                                     |
| `UC-TRK-05`                   | UC    | View Last Known Location                                                                                                                                                                                       | `LastKnownLocationService`, `LocationSnapshotController`, `TrackingVisibilityService`                                                                    | Role-based visibility                     | ADR-001, ADR-009                            |
| `UC-TRK-06`                   | UC    | Deactivate or Retire Tracker                                                                                                                                                                                   | `DeviceRegistryService`, `GpsDeviceRepository`, `AuditLogService`                                                                                        | Device lifecycle audit                    | ADR-005                                     |
| `UC-TEA-04`                   | UC    | View Vehicle Tracking                                                                                                                                                                                          | `LocationSnapshotController`, `TrackingVisibilityService`                                                                                                  | Assigned tour/class visibility            | ADR-001, ADR-009                            |
| `UC-TM-05`                    | UC    | Monitor Live Operations Dashboard                                                                                                                                                                              | `LiveOperationsDashboardController`, `TrackingVisibilityService`, `TrackerStateService`                                                                  | Operational visibility                    | ADR-001, ADR-009                            |
| `UC-OBS-01`                   | UC    | View Tour Progress                                                                                                                                                                                             | `TourProgressController`, `TrackingVisibilityService`                                                                                                      | Read-only observer visibility             | ADR-001, ADR-009                            |
| `UC-PAR-08`                   | UC    | View Trip Information                                                                                                                                                                                          | `ParentTripController`, `TrackingVisibilityService`, `LocationSnapshotController`                                                                        | Linked-child visibility                   | ADR-001, ADR-009                            |
| `UC-GUI-06`                   | UC    | Replace or Swap Tracker by QR Scan                                                                                                                                                                             | `TrackerReplacementService`, `QrDeviceValidationService`, `NotificationService`                                                                          | Field safety / audit                      | ADR-010                                     |
| `BR-34`                       | BR    | Vehicle GPS/LBS tracking is the default real-time location layer; student groups are not GPS tracking targets in MVP                                                                                           | `TrackingVisibilityService`, `TrackerAssignmentService`                                                                                                    | Scope control                             | ADR-001                                     |
| `BR-35`                       | BR    | The system does not require every child to carry an individual tracker                                                                                                                                         | `TrackerAssignmentService`                                                                                                                                   | Data minimization                         | ADR-010                                     |
| `BR-36` → `BR-39`          | BR    | Selected individual tracker requires high-supervision need, reason, device, child, authorization, policy                                                                                                       | `TrackerAssignmentService`, `AuthorizationScopeService`                                                                                                    | Child location protection                 | ADR-010                                     |
| `BR-40` → `BR-43`          | BR    | Tracker assignment/replacement/one-active-target/audit rules                                                                                                                                                   | `TrackerAssignmentService`, `TrackerReplacementService`, `AuditLogService`                                                                               | Auditability                              | ADR-005, ADR-010                            |
| `BR-44` → `BR-46`          | BR    | Location UI must display source, last updated time, accuracy/confidence; LBS is approximate                                                                                                                    | `LocationSnapshotController`, `LocationDtoMapper`                                                                                                          | Transparency                              | ADR-009                                     |
| `BR-47` → `BR-49`          | BR    | Parent can view assigned vehicle location; parent can view individual child location only when authorized; Sales cannot view individual child GPS/LBS by default                                               | `TrackingVisibilityService`, `AccessControlService`                                                                                                        | Least privilege                           | ADR-001, ADR-009                            |
| `BR-61`, `BR-62`, `BR-65` | BR    | Personal data protection, purpose limitation, sensitive child/location data protection, least privilege/audit                                                                                                  | `AuditLogService`, `AccessControlService`, `TrackingVisibilityService`                                                                                   | Privacy & security                        | ADR-001, ADR-009                            |

---

## 3. Architecture Decision Records (ADR)

### ADR-001 — Backend là Source of Truth cho Tracking Visibility

| Field              | Value                              |
| ------------------ | ---------------------------------- |
| **Status**   | `Accepted`                       |
| **Deciders** | `Tech Lead, Principal Architect` |
| **Date**     | `2026-06-25`                     |

#### Bối cảnh

Tracking data chứa vị trí trẻ em, là dữ liệu nhạy cảm. Cần một điểm kiểm soát tập trung cho visibility.

#### Các phương án đã xem xét

| Phương án | Mô tả                             | Ưu điểm                             | Nhược điểm                     |
| ------------ | ----------------------------------- | -------------------------------------- | ---------------------------------- |
| A            | Backend kiểm soát mọi visibility | + Tập trung, audit được, bảo mật | - Latency cao hơn                 |
| B            | Client tự lọc dữ liệu           | + Nhanh hơn                           | - Dễ bypass, không audit được |

#### Quyết định

Chọn **Phương án A** — Backend quyết định dữ liệu tracking nào được trả về cho từng role/scope.

#### Hệ quả

**Tích cực:** Audit trail đầy đủ, bảo mật tập trung.
**Tiêu cực:** Client phải chờ backend response, không có client-side filtering.
**Compliance Impact:** Tuân thủ Vietnamese personal data protection principles / DPO verification required về bảo vệ dữ liệu vị trí trẻ em.

---

### ADR-002 — Mobile Không Subscribe Trực Tiếp Mosquitto Trong Production

| Field              | Value          |
| ------------------ | -------------- |
| **Status**   | `Accepted`   |
| **Deciders** | `Tech Lead`  |
| **Date**     | `2026-06-25` |

#### Bối cảnh

MQTT broker chứa raw telemetry từ tất cả thiết bị. Nếu mobile subscribe trực tiếp, có thể leak dữ liệu của tracker không thuộc quyền xem.

#### Quyết định

Mobile **KHÔNG** subscribe Mosquitto trong production. Mobile lấy dữ liệu tracking qua backend REST API đã sanitized.

#### Hệ quả

**Tích cực:** Không leak raw telemetry; backend kiểm soát visibility.
**Tiêu cực:** Không có realtime push từ MQTT; cần polling hoặc SSE/WebSocket từ backend nếu muốn gần-realtime.

---

### ADR-003 — Web Không Subscribe Trực Tiếp Mosquitto Trong Production

| Field              | Value          |
| ------------------ | -------------- |
| **Status**   | `Accepted`   |
| **Deciders** | `Tech Lead`  |
| **Date**     | `2026-06-25` |

#### Bối cảnh

Tương tự ADR-002, web portal cũng không được truy cập trực tiếp raw MQTT data.

#### Quyết định

Web **KHÔNG** subscribe Mosquitto trong production. Web lấy tracking data từ backend API.

---

### ADR-004 — Phone-as-Tracker Is Deferred

| Field              | Value                         |
| ------------------ | ----------------------------- |
| **Status**   | `Deferred`                  |
| **Deciders** | `Tech Lead, Architect, DPO` |
| **Date**     | `2026-06-26`                |

#### Bối cảnh

Phone-as-tracker có thể dùng điện thoại Tour Guide để gửi vị trí, nhưng chức năng này không nằm trong MVP hiện tại theo SRS mới. MVP sử dụng GPS/LBS device cho vehicle tracking và selected individual trackers.

#### Quyết định

Phone-as-tracker is not part of the current MVP. It must not be implemented unless approved by SRS/SDD change request.

#### Hệ quả

- Không thiết kế phone telemetry như core API trong MVP.
- Không yêu cầu mobile app thu GPS nền cho phone-as-tracker trong MVP.
- Nếu được phê duyệt sau này, phone-as-tracker phải dùng endpoint riêng, JWT-based user auth, explicit enablement per tour/guide, audit log, và privacy notice.

---

### ADR-005 — Dùng MQTT/Mosquitto cho IoT Tracker

| Field              | Value          |
| ------------------ | -------------- |
| **Status**   | `Accepted`   |
| **Deciders** | `Tech Lead`  |
| **Date**     | `2026-06-25` |

#### Bối cảnh

Thiết bị IoT GPS/LBS cần giao thức nhẹ, persistent connection, phù hợp với băng thông thấp.

#### Quyết định

IoT tracker gửi telemetry qua **MQTT** đến Mosquitto broker. Backend Spring Boot subscribe MQTT topic và ingest vào tracking pipeline.

#### Hệ quả

**Tích cực:** Lightweight, persistent, phù hợp IoT.
**Tiêu cực:** Cần thêm infrastructure cho Mosquitto broker, cần device credential / HMAC signature validation riêng.

---

### ADR-006 — Backend TrackAsia Adapter cho Geocoding/Route/ETA

| Field              | Value          |
| ------------------ | -------------- |
| **Status**   | `Accepted`   |
| **Deciders** | `Tech Lead`  |
| **Date**     | `2026-06-25` |

#### Bối cảnh

Cần geocoding (tọa độ ↔ địa chỉ), route calculation và ETA cho tracking map. Geofence check là Optional/Future nếu được bật sau MVP. Web/Mobile có thể gọi trực tiếp hoặc qua backend.

#### Quyết định

Backend đóng vai trò **TrackAsia adapter** duy nhất. Web/Mobile **không** gọi trực tiếp TrackAsia API. Backend cache result khi phù hợp.

#### Hệ quả

**Tích cực:** API key bảo mật, centralized caching, audit, fallback xử lý tập trung.
**Tiêu cực:** Backend thêm latency cho route/geocoding request.

---

### ADR-007 — Mobile Dùng `trackasia_gl` Để Render Map

| Field              | Value          |
| ------------------ | -------------- |
| **Status**   | `Accepted`   |
| **Deciders** | `Tech Lead`  |
| **Date**     | `2026-06-25` |

#### Bối cảnh

Mobile cần hiển thị bản đồ tracking với marker, polyline và ETA. Geofence overlay là Optional/Future.

#### Quyết định

Mobile dùng **`trackasia_gl`** (Flutter plugin) để render map. Dữ liệu marker/route/ETA đến từ backend API, `trackasia_gl` chỉ render.

---

### ADR-008 — Web Dùng `trackasia-gl` Để Render Tracking Dashboard

| Field              | Value                        |
| ------------------ | ---------------------------- |
| **Status**   | `Accepted`                 |
| **Deciders** | `Tech Lead, Frontend Lead` |
| **Date**     | `2026-06-26`               |

#### Bối cảnh

Web cần hiển thị tracking dashboard với marker, route polyline, ETA và trạng thái tracking. Team đã xác nhận MVP dùng `trackasia-gl` cho Web Tracking Dashboard.

#### Quyết định

Web sử dụng **`trackasia-gl`** để render Tracking Dashboard trong MVP. Web chỉ render dữ liệu đã được backend trả về, không gọi trực tiếp TrackAsia API key-protected endpoint.

#### Hệ quả

**Tích cực:** Thống nhất map rendering với provider đã chọn, dễ tích hợp marker/route/ETA.
**Tiêu cực:** Cần cấu hình dependency `trackasia-gl`, map style URL và kiểm thử tương thích trình duyệt.
**Security Impact:** TrackAsia API key protected endpoint phải đi qua backend adapter hoặc cơ chế config an toàn; không hardcode secret trong frontend.

---

### ADR-009 — Bảo Vệ Raw GPS/LBS, Chỉ Trả Sanitized Location

| Field              | Value              |
| ------------------ | ------------------ |
| **Status**   | `Accepted`       |
| **Deciders** | `Tech Lead, DPO` |
| **Date**     | `2026-06-25`     |

#### Bối cảnh

Raw GPS/LBS telemetry chứa tọa độ chính xác, device metadata, signal data. Không phải mọi role đều cần xem.

#### Quyết định

Backend chỉ trả **sanitized location** (tọa độ, trạng thái, thời gian, địa chỉ nếu có) cho viewer. Raw telemetry chỉ accessible cho role Admin/Tour Manager khi cần.

---

### ADR-010 — Selected Individual Tracker Chỉ Hiển Thị Khi Có Scope, Reason, school-confirmed authorization

| Field              | Value              |
| ------------------ | ------------------ |
| **Status**   | `Accepted`       |
| **Deciders** | `Tech Lead, DPO` |
| **Date**     | `2026-06-25`     |

#### Bối cảnh

Selected individual tracker theo dõi vị trí cá nhân trẻ em — cần school-confirmed authorization và lý do vận hành hợp lệ.

#### Quyết định

Selected individual tracker location is visible only when the student is assigned a selected tracker, the assignment has a valid operational reason, school-confirmed authorization, device availability, and the viewer has role/tour/linked-child scope.

#### Hệ quả

**Compliance Impact:** Bắt buộc theo Vietnamese personal data protection principles / DPO verification required — dữ liệu vị trí cá nhân trẻ em phải có school-confirmed authorization.

---

---

### ADR-011 — Near-real-time Location Delivery Strategy

| Field              | Value                    |
| ------------------ | ------------------------ |
| **Status**   | `Accepted for MVP`     |
| **Deciders** | `Tech Lead, Architect` |
| **Date**     | `2026-06-26`           |

#### Bối cảnh

Dashboard và mobile map cần cập nhật vị trí gần thời gian thực, nhưng MVP không yêu cầu realtime push phức tạp.

#### Quyết định

MVP sử dụng **REST polling** để refresh location snapshot từ backend. SSE/WebSocket được deferred cho future optimization nếu cần realtime push tốt hơn.

#### Polling Interval Guideline

| Screen / Role                        | Recommended Interval         |
| ------------------------------------ | ---------------------------- |
| Tour Manager live dashboard          | 5 seconds                    |
| Tour Guide active tour map           | 5–10 seconds                |
| Teacher / School Representative view | 10–15 seconds               |
| Parent trip view                     | 15–30 seconds               |
| Inactive tab / background app        | Pause or exponential backoff |
| Closed tour                          | Stop polling                 |

#### Hệ quả

**Tích cực:** Đơn giản, dễ implement, dễ test, ít rủi ro hơn SSE/WebSocket trong MVP.
**Tiêu cực:** Có overhead request lặp lại và không realtime bằng push channel.

---

### ADR-012 — Device Authentication and Replay Protection

| Field              | Value                   |
| ------------------ | ----------------------- |
| **Status**   | `Accepted`            |
| **Deciders** | `Tech Lead, Security` |
| **Date**     | `2026-06-26`          |

#### Bối cảnh

Thiết bị IoT gửi telemetry cần được xác thực an toàn và chống tấn công replay.

#### Quyết định

- Không gửi `deviceSecret` thô trong payload nếu có thể tránh.
- Ưu tiên HMAC signature hoặc MQTT credential per-device.
- Secret phải hash/rotate/revoke được.
- Không log PII/token/device secret.
- Reject replay bằng `recordedAt + nonce` hoặc idempotency key dựa trên `eventId` / `sequenceNo`.

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

#### MVP Target

- Telemetry accepted event processing: practical demo target.
- Map refresh: REST polling every 5–30 seconds depending on role/screen, following ADR-011.
- Last known location must be shown when realtime GPS unavailable.
- The system must display location source: GPS / LBS / Last Known Location.
- LBS must be shown as approximate.
- At least basic load test with simulated telemetry events.

#### Future / Production Target

| Category     | Requirement                       | Target SLA                    | Measurement Method          | Compliance Basis |
| ------------ | --------------------------------- | ----------------------------- | --------------------------- | ---------------- |
| Latency      | REST telemetry ingestion (p99)    | `< 500ms`                   | Load test (k6/JMeter)       | —               |
| Latency      | MQTT telemetry ingestion (p99)    | `< 300ms`                   | Broker metric + service log | —               |
| Latency      | Location snapshot API (p99)       | `< 400ms`                   | Load test                   | —               |
| Latency      | TrackAsia geocoding (p99)         | `< 2000ms` (incl. external) | API timing                  | —               |
| Latency      | TrackAsia route calculation (p99) | `< 3000ms` (incl. external) | API timing                  | —               |
| Availability | Tracking service uptime (monthly) | `99.5%`                     | Health check monitor        | —               |
| Throughput   | Concurrent telemetry ingestion    | `200 events/s`              | Load test                   | —               |

### 4.2. Data Integrity & Retention

| Category    | Requirement                                                                                                                        | Target    | Verification Method  | Compliance Basis                                                           |
| ----------- | ---------------------------------------------------------------------------------------------------------------------------------- | --------- | -------------------- | -------------------------------------------------------------------------- |
| Durability  | No accepted-and-committed telemetry event should be lost. Duplicate, delayed, or out-of-order events must be handled idempotently. | RPO = 0   | Transaction log      | Vietnamese personal data protection principles / DPO verification required |
| Retention   | Raw telemetry                                                                                                                      | 180 ngày | DB retention policy  | PRD §6                                                                    |
| Retention   | Summarized route/event                                                                                                             | 12 tháng | DB retention policy  | PRD §6                                                                    |
| Retention   | Audit log (tracking view)                                                                                                          | 24 tháng | DB retention policy  | PRD §6                                                                    |
| Consistency | Telemetry ↔ Location history                                                                                                      | 100%      | Reconciliation check | —                                                                         |

### 4.3. Security

| Category              | Requirement                                   | Target                 | Verification Method | Compliance Basis                                                           |
| --------------------- | --------------------------------------------- | ---------------------- | ------------------- | -------------------------------------------------------------------------- |
| Encryption in transit | All tracking endpoints                        | TLS 1.2+               | SSL scan            | Vietnamese personal data protection principles / DPO verification required |
| Access control        | Role-based visibility                         | Least privilege        | Auth Matrix (§18)  | Vietnamese personal data protection principles / DPO verification required |
| Device auth           | HMAC signature / device credential validation | Per-request            | Unit test           | —                                                                         |
| Secret management     | TrackAsia API key                             | Env/Vault, no hardcode | Code review         | —                                                                         |
| Log sanitization      | No PII/token/device secret in logs            | 0 occurrences          | Log audit           | Vietnamese personal data protection principles / DPO verification required |

### 4.4. Scalability & External Service

| Category                | Requirement                  | Target                         | Notes                                                                                          |
| ----------------------- | ---------------------------- | ------------------------------ | ---------------------------------------------------------------------------------------------- |
| TrackAsia timeout       | Geocoding/Route              | `5000ms` max                 | Fallback: return location-only response without address/route                                  |
| TrackAsia retry         | Transient failures           | 2 retries, exponential backoff | —                                                                                             |
| MQTT reliability        | Message delivery             | QoS 1 (at least once)          | Dedup by`device_id + event_id` first; fallback by `device_id + recorded_at + sequence_no`. |
| Geocoding cache         | Repeated coordinates         | TTL 30 min                     | Redis or in-memory                                                                             |
| Route cache             | Same origin-destination pair | TTL 10 min                     | Redis or in-memory                                                                             |
| Map rendering freshness | Location data age            | `< 30s` for active tracker   | Polling interval guidance for web/mobile                                                       |

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml TrackingProductIntegration_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontStyle bold
skinparam backgroundColor #FAFAFA
skinparam ArrowColor #555555
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

' === CONTROLLERS ===
class TelemetryController {
  + ingestRestTelemetry(dto: RestTelemetryRequest): ApiResponse
}

class LocationSnapshotController {
  + getAssignedVehicleLocations(operationPlanId: UUID): ApiResponse<List<TrackerLocationDto>>
  + getTargetTrackerLocation(assignmentId: UUID): ApiResponse<TrackerLocationDto>
  + getRouteEta(assignmentId: UUID, destinationId: UUID): ApiResponse<RouteEtaDto>
}

note right of LocationSnapshotController
  [Optional/Future] getGeofenceStatus(assignmentId): GeofenceStatusDto
end note

class TrackingAdminController {
  + getRawTelemetry(deviceId: UUID, from: Instant, to: Instant): ApiResponse<List<TelemetryEventDto>>
}

' === SERVICES ===
interface TelemetryIngestionService <<interface>> {
  + ingestFromRest(dto: RestTelemetryRequest): void
  + ingestFromMqtt(payload: MqttTelemetryPayload): void
}

class TelemetryService implements TelemetryIngestionService {
  - telemetryRepository: TelemetryEventRepository
  - gpsDeviceRepository: GpsDeviceRepository
  - trackerAssignmentRepository: TrackerAssignmentRepository
  - trackerStateService: TrackerStateService
  - geofenceService: GeofenceService <<Optional/Future>>
  - trackAsiaAdapter: TrackAsiaAdapter
  - auditLogService: AuditLogService
}

class TrackerStateService {
  + calculateState(device: GpsDevice, latestEvent: TelemetryEvent): TrackerState
  + isStale(lastSeenAt: Instant): boolean
  + isOffline(lastSeenAt: Instant): boolean
  + isLowBattery(batteryLevel: int): boolean
}

class TrackingVisibilityService {
  + canViewVehicleTracking(accountId: UUID, operationPlanId: UUID): boolean
  + canViewSelectedTracker(accountId: UUID, assignmentId: UUID): boolean
  + canViewRawTelemetry(accountId: UUID): boolean
  + sanitizeLocation(event: TelemetryEvent, viewerRole: String): TrackerLocationDto
}

class GeofenceService <<Optional/Future>> {
  + checkGeofence(lat: double, lng: double, geofences: List<GeofenceZone>): GeofenceCheckResult
  + isInsideZone(lat: double, lng: double, zone: GeofenceZone, toleranceMeters: double): boolean
}

class TrackAsiaAdapter {
  + reverseGeocode(lat: double, lng: double): GeocodingResult
  + forwardGeocode(address: String): GeocodingResult
  + calculateRoute(originLat: double, originLng: double, destLat: double, destLng: double): RouteResult
  + calculateEta(routeResult: RouteResult, currentSpeed: double): EtaResult
}

class MqttTelemetryListener {
  + onMessage(topic: String, payload: byte[]): void
}

' === REPOSITORIES ===
interface TelemetryEventRepository <<interface>> {
  + save(event: TelemetryEvent): TelemetryEvent
  + findLatestByDeviceId(deviceId: UUID): Optional<TelemetryEvent>
  + findByDeviceIdAndTimeRange(deviceId: UUID, from: Instant, to: Instant): List<TelemetryEvent>
}

interface GpsDeviceRepository <<interface>> {
  + findByDeviceCode(code: String): Optional<GpsDevice>
  + findById(id: UUID): Optional<GpsDevice>
}

interface TrackerAssignmentRepository <<interface>> {
  + findActiveByDeviceId(deviceId: UUID): Optional<TrackerAssignment>
  + findActiveByOperationPlanId(planId: UUID): List<TrackerAssignment>
}

interface GeofenceZoneRepository <<Optional/Future>> {
  + findByOperationPlanId(planId: UUID): List<GeofenceZone>
}

interface RouteCacheRepository <<interface>> {
  + findByOriginDestination(originLat: double, originLng: double, destLat: double, destLng: double): Optional<CachedRoute>
  + save(route: CachedRoute): CachedRoute
}

' === ENTITIES ===
class TelemetryEvent {
  + id: UUID
  + deviceId: UUID
  + assignmentId: UUID
  + latitude: BigDecimal
  + longitude: BigDecimal
  + accuracyMeters: BigDecimal
  + sourceType: SourceType
  + batteryLevel: Integer
  + signalQuality: Integer
  + recordedAt: Instant
  + receivedAt: Instant
  + ingestionSource: IngestionSource
}

class GeofenceZone <<Optional/Future>> {
  + id: UUID
  + operationPlanId: UUID
  + name: String
  + centerLatitude: BigDecimal
  + centerLongitude: BigDecimal
  + radiusMeters: Integer
  + zoneType: GeofenceZoneType
  + status: String
}

' === ENUMS ===
enum TrackerState {
  ACTIVE
  STALE
  OFFLINE
  LOW_BATTERY
  REPLACED
}

enum SourceType {
  GPS
  LBS
  LAST_KNOWN
}

enum IngestionSource {
  REST
  MQTT
}

enum GeofenceZoneType {
  CHECKPOINT
  SAFE_ZONE
}

' === RELATIONSHIPS ===
TelemetryController --> TelemetryService
LocationSnapshotController --> TelemetryService
LocationSnapshotController --> TrackingVisibilityService
LocationSnapshotController --> TrackAsiaAdapter

TelemetryService --> TelemetryEventRepository
TelemetryService --> GpsDeviceRepository
TelemetryService --> TrackerAssignmentRepository
TelemetryService --> TrackerStateService
LocationSnapshotController ..> GeofenceService : optional/future
TelemetryService ..> GeofenceService : optional/future

GeofenceService ..> GeofenceZoneRepository : optional/future
TrackAsiaAdapter --> RouteCacheRepository
MqttTelemetryListener --> TelemetryService

@enduml
```

### 5.2. Data Structure (JPA Entity / Flyway Migration)

> Sử dụng JPA Entity + Spring Data JPA Repository + Flyway migration theo project convention.

**Core tables required by Tracking module**:

- `gps_devices` — device inventory. Current schema verification result: table does not exist yet; it must be created during tracking implementation.
- `tracker_assignments` — assignment between tracker device and vehicle/selected student.
- `telemetry_events` — raw telemetry event storage.
- `tracking_alerts` — tracker-related alerts.
- `device_replacement_logs` — replacement history and audit trail.

**Bảng mới cần thêm** (nếu SDD chưa bao gồm):

```sql
-- V{N}__add_tracking_product_tables.sql

CREATE TABLE IF NOT EXISTS gps_devices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_code VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(255),
    device_type VARCHAR(50) NOT NULL DEFAULT 'GPS_LBS',
    vendor VARCHAR(100),
    model VARCHAR(100),
    auth_method VARCHAR(30) NOT NULL DEFAULT 'HMAC',
    credential_ref VARCHAR(255),
    public_key TEXT,
    credential_status VARCHAR(30) NOT NULL DEFAULT 'ACTIVE',
    credential_rotated_at TIMESTAMPTZ,
    last_authenticated_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,
    status VARCHAR(30) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Raw deviceSecret must not be stored. HMAC secret material must live in a secure secret store
-- or encrypted credential source and be referenced by credential_ref.

-- [Optional/Future] Geofence zones cho checkpoint/safe zone
CREATE TABLE IF NOT EXISTS geofence_zones (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    operation_plan_id UUID NOT NULL REFERENCES operation_plans(id),
    name VARCHAR(255) NOT NULL,
    center_latitude DECIMAL(10, 7) NOT NULL CHECK (center_latitude BETWEEN -90 AND 90),
    center_longitude DECIMAL(10, 7) NOT NULL CHECK (center_longitude BETWEEN -180 AND 180),
    radius_meters INTEGER NOT NULL DEFAULT 200,
    zone_type VARCHAR(50) NOT NULL, -- CHECKPOINT, SAFE_ZONE
    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE telemetry_events 
ADD COLUMN IF NOT EXISTS event_id UUID,
ADD COLUMN IF NOT EXISTS sequence_no BIGINT,
ADD COLUMN IF NOT EXISTS nonce VARCHAR(128),
ADD COLUMN IF NOT EXISTS signature_hash VARCHAR(128),
ADD COLUMN IF NOT EXISTS recorded_at TIMESTAMPTZ NOT NULL,
ADD COLUMN IF NOT EXISTS received_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
ADD COLUMN IF NOT EXISTS ingestion_source VARCHAR(10) DEFAULT 'REST';

ALTER TABLE telemetry_events 
ADD CONSTRAINT chk_telemetry_lat CHECK (latitude BETWEEN -90 AND 90),
ADD CONSTRAINT chk_telemetry_lng CHECK (longitude BETWEEN -180 AND 180),
ADD CONSTRAINT chk_telemetry_battery CHECK (battery_level BETWEEN 0 AND 100);

-- Các index cần thiết
CREATE UNIQUE INDEX IF NOT EXISTS uq_telemetry_device_event ON telemetry_events(device_id, event_id) WHERE event_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS uq_telemetry_device_recorded_sequence ON telemetry_events(device_id, recorded_at, sequence_no) WHERE sequence_no IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_telemetry_device_time ON telemetry_events(device_id, recorded_at DESC);
CREATE INDEX IF NOT EXISTS idx_telemetry_assignment_time ON telemetry_events(assignment_id, recorded_at DESC);

-- Thêm cột address (cached reverse geocoding) vào telemetry_events hoặc tạo bảng riêng
CREATE TABLE IF NOT EXISTS location_geocode_cache (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    latitude DECIMAL(10, 7) NOT NULL,
    longitude DECIMAL(10, 7) NOT NULL,
    address TEXT,
    cached_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_geocode_cache_coords ON location_geocode_cache(latitude, longitude);

-- Route cache
CREATE TABLE IF NOT EXISTS route_cache (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    origin_latitude DECIMAL(10, 7) NOT NULL,
    origin_longitude DECIMAL(10, 7) NOT NULL,
    dest_latitude DECIMAL(10, 7) NOT NULL,
    dest_longitude DECIMAL(10, 7) NOT NULL,
    distance_meters INTEGER,
    duration_seconds INTEGER,
    polyline_encoded TEXT,
    cached_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL
);

-- [Optional/Future] Geofence event log
CREATE TABLE IF NOT EXISTS geofence_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    assignment_id UUID NOT NULL REFERENCES tracker_assignments(id),
    geofence_zone_id UUID NOT NULL REFERENCES geofence_zones(id),
    event_type VARCHAR(20) NOT NULL, -- ENTERED, EXITED
    latitude DECIMAL(10, 7) NOT NULL,
    longitude DECIMAL(10, 7) NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

> **Decision:** `gps_devices` does not exist yet and will be created during implementation with credential metadata. Raw `deviceSecret` must not be stored.

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence Diagram — REST Telemetry Ingestion (Happy Path)

```plantuml
@startuml TrackingProduct_REST_Telemetry_HappyPath
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

actor "GPS/LBS Device or Synthetic Device Client" as Device
participant "TelemetryController" as Controller
participant "TelemetryService" as Service
participant "GpsDeviceRepository" as DeviceRepo
participant "TrackerAssignmentRepository" as AssignRepo
participant "TelemetryEventRepository" as TelRepo
participant "TrackerStateService" as StateService
participant "[Optional/Future] GeofenceService" as GeoService
participant "TrackAsiaAdapter" as TrackAsia
participant "AuditLogService" as Audit

Device -> Controller : POST /api/v1/tracking/device-telemetry\n{deviceCode, signature, nonce, eventId, sequenceNo, lat, lng, ...}
activate Controller

Controller -> Controller : Validate DTO (Jakarta Validation)
Controller -> Service : ingestFromRest(dto)
activate Service

Service -> DeviceRepo : findByDeviceCode(deviceCode)
DeviceRepo --> Service : gpsDevice
Service -> Service : validateSignature(dto, device.credential)

Service -> AssignRepo : findActiveByDeviceId(device.id)
AssignRepo --> Service : assignment

Service -> Service : normalize(dto) → TelemetryEvent
Service -> TelRepo : save(telemetryEvent)
TelRepo --> Service : savedEvent

Service -> StateService : calculateState(device, savedEvent)
StateService --> Service : TrackerState.ACTIVE

opt [Optional/Future] Geofence enabled
  Service -> GeoService : checkGeofence(lat, lng, geofences)
  GeoService --> Service : GeofenceCheckResult
  alt Geofence status changed
    Service -> Service : recordGeofenceEvent(ENTERED/EXITED)
  end
end

alt Destination/checkpoint exists
  Service -> TrackAsia : calculateRoute(lat, lng, destLat, destLng)
  TrackAsia --> Service : RouteResult + ETA
end

Service --> Controller : accepted
deactivate Service

Controller --> Device : HTTP 200 OK\n{"status": "accepted"}
deactivate Controller
@enduml
```

### 6.2. Sequence Diagram — MQTT Telemetry Ingestion

```plantuml
@startuml TrackingProduct_MQTT_Telemetry
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

participant "IoT GPS Device" as Device
participant "Mosquitto Broker" as Mosquitto
participant "MqttTelemetryListener" as Listener
participant "TelemetryService" as Service
participant "GpsDeviceRepository" as DeviceRepo
participant "TelemetryEventRepository" as TelRepo
participant "TrackerStateService" as StateService

Device -> Mosquitto : PUBLISH ventourkids/tracking/devices/{deviceCode}/telemetry\n{JSON payload}
Mosquitto -> Listener : onMessage(topic, payload)
activate Listener

Listener -> Listener : parsePayload(bytes → MqttTelemetryPayload)
alt Invalid JSON
  Listener -> Listener : log error + discard
  note right: Dead-letter/log strategy
else Valid JSON
  Listener -> Service : ingestFromMqtt(payload)
  activate Service

  Service -> DeviceRepo : findByDeviceCode(payload.deviceCode)
  DeviceRepo --> Service : gpsDevice
  Service -> Service : validateSignature(payload, device.credential)

  Service -> Service : normalize(payload) → TelemetryEvent (ingestionSource=MQTT)
  Service -> TelRepo : save(telemetryEvent)
  Service -> StateService : calculateState(device, event)
  Service --> Listener : accepted
  deactivate Service
end

deactivate Listener
@enduml
```

### 6.3. Sequence Diagram — Web Tracking Dashboard Load

```plantuml
@startuml TrackingProduct_WebDashboard
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

actor       "Tour Manager"     as User
participant "Web App"          as Web
participant "LocationSnapshotController" as Controller
participant "TrackingVisibilityService" as Visibility
participant "TelemetryService" as Service
participant "TrackAsiaAdapter" as TrackAsia

User -> Web : Open tracking dashboard
Web -> Controller : GET /api/v1/tracking/locations?operationPlanId={id}\nAuthorization: Bearer {JWT}
activate Controller

Controller -> Visibility : canViewVehicleTracking(accountId, operationPlanId)
Visibility --> Controller : true

Controller -> Service : getActiveTrackerLocations(operationPlanId)
Service --> Controller : List<TrackerLocationDto>

Controller -> TrackAsia : reverseGeocode(lat, lng) [cho mỗi tracker]
TrackAsia --> Controller : address (cached)

Controller --> Web : HTTP 200\n[{trackerId, lat, lng, state, battery, signal, address, lastKnownAt, routeSummary, eta}]
deactivate Controller

Web -> Web : Render markers, polyline, ETA\n[Optional/Future] geofence zones if enabled
@enduml
```

### 6.4. Sequence Diagram — Mobile Fetch/Render Location

```plantuml
@startuml TrackingProduct_MobileFetch
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

actor       "Parent/Teacher" as User
participant "Mobile App"     as App
participant "LocationSnapshotController" as Controller
participant "TrackingVisibilityService" as Visibility

User -> App : Open tracking map screen
App -> Controller : GET /api/v1/tracking/locations?operationPlanId={id}\nAuthorization: Bearer {JWT}
activate Controller

Controller -> Visibility : canViewVehicleTracking(accountId, planId)
alt Authorized
  Controller --> App : HTTP 200\n[TrackerLocationDto list]
else Unauthorized
  Controller --> App : HTTP 403\n{"error": {"code": "TRK_LOCATION_SCOPE_DENIED"}}
end
deactivate Controller

App -> App : trackasia_gl renders markers, route, ETA\n[Optional/Future] geofence if enabled
@enduml
```

### 6.5. Sequence Diagram — TrackAsia Geocoding/Route

```plantuml
@startuml TrackingProduct_TrackAsiaIntegration
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

participant "TelemetryService/LocationSnapshotController" as Caller
participant "TrackAsiaAdapter" as Adapter
participant "RouteCacheRepository" as Cache
participant "TrackAsia API" as TrackAsia

Caller -> Adapter : reverseGeocode(lat, lng)
Adapter -> Cache : findByCoordinates(lat, lng)
alt Cache hit
  Cache --> Adapter : cachedAddress
  Adapter --> Caller : GeocodingResult(address)
else Cache miss
  Adapter -> TrackAsia : GET /geocode/reverse?lat={}&lng={}
  alt Success
    TrackAsia --> Adapter : address JSON
    Adapter -> Cache : save(lat, lng, address, ttl=30min)
    Adapter --> Caller : GeocodingResult(address)
  else Timeout / Error
    Adapter --> Caller : GeocodingResult(null, error="TRACKASIA_TIMEOUT")
  end
end
@enduml
```

### 6.6. Error Path Sequence Diagrams

**Invalid Device Credential / Signature:**

```plantuml
@startuml TrackingProduct_ErrorPath_InvalidSecret
actor "GPS/LBS Device or Synthetic Device Client" as Device
participant "TelemetryController/MqttListener" as Entry
participant "TelemetryService" as Service

Device -> Entry : telemetry with invalid signature/credential
Entry -> Service : ingest(payload)
Service -> Service : validateSignature() → FAIL
Service --> Entry : throw AppException(TRK_INVALID_DEVICE_CREDENTIAL)
Entry --> Device : HTTP 401 / MQTT discard + log
@enduml
```

### 6.7. State Machine — Tracker State

```plantuml
@startuml TrackingProduct_TrackerStateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> UNASSIGNED : Device registered

UNASSIGNED --> ACTIVE : Assigned + first valid telemetry
ACTIVE --> ACTIVE : Valid telemetry within 5 min
ACTIVE --> LOW_BATTERY : battery < 20%
ACTIVE --> STALE : No heartbeat > 5 min
LOW_BATTERY --> ACTIVE : battery >= 20% + valid telemetry
LOW_BATTERY --> STALE : No heartbeat > 5 min
STALE --> ACTIVE : Valid telemetry received
STALE --> OFFLINE : No heartbeat > 15 min
OFFLINE --> ACTIVE : Valid telemetry received
ACTIVE --> REPLACED : Replacement initiated
LOW_BATTERY --> REPLACED : Replacement initiated
STALE --> REPLACED : Replacement initiated
OFFLINE --> REPLACED : Replacement initiated

note right of STALE
  Hiển thị "Last Known Location"
  thay vì coi như realtime
end note

note right of REPLACED
  Tracker cũ không nhận telemetry nữa
  Last Known Location được giữ
end note
@enduml
```

### 6.8. [Optional/Future] Geofence Entry/Exit Flow

```plantuml
@startuml TrackingProduct_GeofenceFlow
skinparam backgroundColor #FAFAFA

start
:Nhận telemetry event mới;
:Load geofence zones cho operation plan;

if (Có geofence zones?) then (yes)
  :Tính khoảng cách từ tracker đến center mỗi zone;
  if (Khoảng cách <= radius + tolerance?) then (inside)
    :Kiểm tra trạng thái trước đó;
    if (Trước đó ở ngoài?) then (yes)
      :Ghi GeofenceEvent: ENTERED;
      :Ghi tracking_alert: GEOFENCE_ENTERED;
    endif
  else (outside)
    if (Trước đó ở trong?) then (yes)
      :Ghi GeofenceEvent: EXITED;
      :Ghi tracking_alert: GEOFENCE_EXITED;
    endif
  endif
else (no)
  :Skip geofence check;
endif

stop
@enduml
```

### 6.9. UI State Flow — Web/Mobile

| State             | Điều kiện                          | Hiển thị                                   |
| ----------------- | ------------------------------------- | -------------------------------------------- |
| `Loading`       | Đang gọi API                        | Spinner/skeleton                             |
| `Loaded`        | API trả về dữ liệu hợp lệ       | Map + markers + status                       |
| `Empty`         | API trả về mảng rỗng              | "Không có tracker nào đang hoạt động" |
| `AccessDenied`  | API trả 401 hoặc 403                | Thông báo lỗi quyền truy cập            |
| `Error`         | API lỗi 500 hoặc network error      | Thông báo lỗi hệ thống                  |
| `Stale/Offline` | Tracker state là STALE hoặc OFFLINE | Badge cảnh báo + "Last Known"              |

---

## 7. Domain Event Catalog

### 7.1. Events Published

| Event Name                                      | Trigger                              | Publisher                                         | Subscriber(s)                                                  | Async? |
| ----------------------------------------------- | ------------------------------------ | ------------------------------------------------- | -------------------------------------------------------------- | ------ |
| `RestTelemetryReceived`                       | REST telemetry ingested              | `TelemetryService`                              | `TrackerStateService`; `[Optional/Future] GeofenceService` | Yes    |
| `MqttTelemetryReceived`                       | MQTT telemetry ingested              | `MqttTelemetryListener` → `TelemetryService` | `TrackerStateService`; `[Optional/Future] GeofenceService` | Yes    |
| `TelemetryReceived`                           | Any telemetry processed              | `TelemetryService`                              | Internal pipeline                                              | Yes    |
| `LocationUpdated`                             | New valid location stored            | `TelemetryService`                              | `TrackAsiaAdapter`; `[Optional/Future] GeofenceService`    | Yes    |
| `TrackerStateChanged`                         | State transition detected            | `TrackerStateService`                           | `TrackingAlertService`, `NotificationService`              | Yes    |
| `LowBatteryDetected`                          | Battery < 20%                        | `TrackerStateService`                           | `TrackingAlertService`                                       | Yes    |
| `TrackerBecameStale`                          | No heartbeat > 5 min                 | `TrackerStateService`                           | `TrackingAlertService`                                       | Yes    |
| `TrackerBecameOffline`                        | No heartbeat > 15 min                | `TrackerStateService`                           | `TrackingAlertService`                                       | Yes    |
| `[Optional/Future] GeofenceEntered`           | Tracker enters zone                  | `GeofenceService`                               | `TrackingAlertService`                                       | Yes    |
| `[Optional/Future] GeofenceExited`            | Tracker exits zone                   | `GeofenceService`                               | `TrackingAlertService`                                       | Yes    |
| `[Optional/Future] GeofenceViolationDetected` | Tracker exits safe zone unexpectedly | `GeofenceService`                               | `TrackingAlertService`                                       | Yes    |
| `RouteEtaUpdated`                             | Route/ETA recalculated               | `TrackAsiaAdapter`                              | Location response                                              | Yes    |
| `TrackingViewed`                              | Viewer accesses location             | `LocationSnapshotController`                    | `AuditLogService`                                            | Yes    |
| `RawLocationAccessDenied`                     | Unauthorized raw GPS access attempt  | `TrackingVisibilityService`                     | `AuditLogService`                                            | Yes    |

### 7.2. Events Consumed

| Event Name            | Source                       | Handler              | Action                                               |
| --------------------- | ---------------------------- | -------------------- | ---------------------------------------------------- |
| `TrackerAssigned`   | `TrackerAssignmentService` | `TelemetryService` | Start accepting telemetry for new assignment         |
| `TrackerUnassigned` | `TrackerAssignmentService` | `TelemetryService` | Stop accepting telemetry for unassigned device       |
| `TourClosed`        | `OperationPlanService`     | `TelemetryService` | Stop accepting telemetry for all assignments in plan |

### 7.3. Event Payload Schema (Java)

```java
// TelemetryReceivedEvent.java
public record TelemetryReceivedEvent(
    UUID eventId,          // UUID — dedup
    String eventType,      // "TelemetryReceived"
    Instant occurredAt,
    String version,        // "1.0"
    TelemetryPayload payload,
    EventMetadata metadata
) {}

public record TelemetryPayload(
    UUID deviceId, // nullable; internal roles only
    UUID assignmentId,
    BigDecimal latitude,
    BigDecimal longitude,
    Integer batteryLevel,
    String sourceType,     // GPS, LBS
    String ingestionSource // REST, MQTT
) {}

public record EventMetadata(
    String correlationId,
    String causedBy        // deviceCode or accountId
) {}
```

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Service Interfaces

```java
// TelemetryIngestionService.java
// @version 1.0
public interface TelemetryIngestionService {
    /**
     * Ingest telemetry từ REST API.
     * @throws AppException(TRK_TELEMETRY_VALIDATION_FAILED) Validation failed
     * @throws AppException(TRK_INVALID_DEVICE_CREDENTIAL) Invalid device credential or signature
     */
    void ingestFromRest(RestTelemetryRequest dto);

    /**
     * Ingest telemetry từ MQTT listener.
     * @throws AppException(TRK_MQTT_PAYLOAD_INVALID) MQTT payload invalid
     */
    void ingestFromMqtt(MqttTelemetryPayload payload);
}

// TrackingVisibilityService.java
// @version 1.0
public interface TrackingVisibilityService {
    boolean canViewVehicleTracking(UUID accountId, UUID operationPlanId);
    boolean canViewSelectedTracker(UUID accountId, UUID assignmentId);
    boolean canViewRawTelemetry(UUID accountId);
    TrackerLocationDto sanitizeLocation(TelemetryEvent event, String viewerRole);
}

// [Optional/Future] GeofenceService.java
// @version 1.0
// Not part of MVP core unless geofence feature is enabled.
public interface GeofenceService {
    GeofenceCheckResult checkGeofence(BigDecimal lat, BigDecimal lng, List<GeofenceZone> zones);
    boolean isInsideZone(BigDecimal lat, BigDecimal lng, GeofenceZone zone, double toleranceMeters);
}

// TrackAsiaAdapter.java
// @version 1.0
public interface TrackAsiaAdapter {
    GeocodingResult reverseGeocode(BigDecimal lat, BigDecimal lng);
    GeocodingResult forwardGeocode(String address);
    RouteResult calculateRoute(BigDecimal originLat, BigDecimal originLng, BigDecimal destLat, BigDecimal destLng);
}
```

### 8.2. Repository Interfaces

```java
// TelemetryEventRepository.java (Spring Data JPA)
public interface TelemetryEventRepository extends JpaRepository<TelemetryEvent, UUID> {
    Optional<TelemetryEvent> findTopByDeviceIdOrderByReceivedAtDesc(UUID deviceId);
    List<TelemetryEvent> findByDeviceIdAndReceivedAtBetween(
    UUID deviceId,
    Instant from,
    Instant to
);
    List<TelemetryEvent> findByAssignmentIdOrderByReceivedAtDesc(UUID assignmentId);
}

// [Optional/Future] GeofenceZoneRepository.java
public interface GeofenceZoneRepository extends JpaRepository<GeofenceZone, UUID> {
    List<GeofenceZone> findByOperationPlanIdAndStatus(UUID operationPlanId, String status);
}
```

### 8.3. Input/Output DTOs

### 8.4. Role-specific DTO Sanitization

- **Parent**:
  - no `deviceId`
  - may see `vehicleRef`, `assignmentRef`, `lastKnownAt`, `sourceType`, approximate info as allowed
  - selected child location only when assigned and authorized
- **Teacher**:
  - no unrelated device/child location
  - assigned vehicle and assigned class/group scope only
- **Tour Guide**:
  - assigned tour tracker state
  - replacement actions by QR
- **Tour Manager**:
  - managed tours only
- **Admin**:
  - audit/support only, logged

```java
// RestTelemetryRequest.java
public record RestTelemetryRequest(
    @NotBlank String deviceCode,
    @NotNull UUID eventId,
    @NotNull Long sequenceNo,
    @NotBlank String nonce,
    @NotBlank String signature,
    @NotNull BigDecimal latitude,
    @NotNull BigDecimal longitude,
    BigDecimal accuracyMeters,
    String sourceType,               // optional: GPS|LBS, default GPS
    Integer batteryLevel,            // optional: 0-100
    Integer signalQuality,           // optional: 0-100
    @NotNull Instant recordedAt      // required: device timestamp
) {}

// TrackerLocationDto.java (Response cho web/mobile)
public record TrackerLocationDto(
    UUID assignmentId,
    UUID deviceId, // nullable; internal roles only
    String targetType,           // VEHICLE, SELECTED_STUDENT
    String targetName,           // vehicle plate hoặc anonymized student ref
    BigDecimal latitude,
    BigDecimal longitude,
    String state,                // ACTIVE, STALE, OFFLINE, LOW_BATTERY
    Integer batteryLevel,
    Integer signalQuality,
    String sourceType,           // GPS, LBS, LAST_KNOWN
    Instant lastKnownAt,
    String address,              // reverse geocoded, nullable
    RouteEtaSummary routeSummary, // nullable
    String geofenceStatus        // [Optional/Future] INSIDE, OUTSIDE, UNKNOWN, nullable
) {}

// RouteEtaDto.java
public record RouteEtaDto(
    Integer distanceMeters,
    Integer durationSeconds,
    String polylineEncoded,
    Instant estimatedArrival
) {}

// GeocodingResult.java
public record GeocodingResult(
    String address,
    BigDecimal latitude,
    BigDecimal longitude,
    boolean fromCache,
    String error             // null if success
) {}

// RouteResult.java
public record RouteResult(
    Integer distanceMeters,
    Integer durationSeconds,
    String polylineEncoded,
    String error             // null if success
) {}

// [Optional/Future] GeofenceStatusDto.java
public record GeofenceStatusDto(
    String zoneName,
    String zoneType,
    String status,           // INSIDE, OUTSIDE
    Double distanceMeters
) {}

// MqttTelemetryPayload.java (parsed from MQTT JSON)
public record MqttTelemetryPayload(
    String deviceCode,
    UUID eventId,
    Long sequenceNo,
    String nonce,
    String signature,
    BigDecimal latitude,
    BigDecimal longitude,
    BigDecimal accuracyMeters,
    String sourceType,
    Integer batteryLevel,
    Integer signalQuality,
    Instant recordedAt
) {}
```

---

## 9. API Specification

### 9.1. Endpoints Table

| Method | Path                                               | Auth Level                                                              | Required Roles                                                          | Rate Limit        | Idempotent? |
| ------ | -------------------------------------------------- | ----------------------------------------------------------------------- | ----------------------------------------------------------------------- | ----------------- | ----------- |
| POST   | /api/v1/tracking/device-telemetry                  | Device credential / HMAC signature / MQTT authenticated device identity | N/A                                                                     | 60/min per device | No          |
| GET    | /api/v1/tracking/locations                         | JWT Bearer                                                              | TOUR_MANAGER, ADMIN, TOUR_GUIDE, TEACHER, SCHOOL_REPRESENTATIVE, PARENT | 120/min           | Yes         |
| GET    | /api/v1/tracking/locations/{assignmentId}          | JWT Bearer                                                              | Visibility check                                                        | 120/min           | Yes         |
| GET    | /api/v1/tracking/route                             | JWT Bearer                                                              | TOUR_MANAGER, ADMIN, TOUR_GUIDE, TEACHER                                | 30/min            | Yes         |
| GET    | [Optional/Future] /api/v1/tracking/geofence-status | JWT Bearer                                                              | TOUR_MANAGER, ADMIN, TOUR_GUIDE, TEACHER                                | 60/min            | Yes         |
| GET    | /api/v1/tracking/raw-telemetry                     | JWT Bearer                                                              | ADMIN, TOUR_MANAGER with justified and audited access                   | 10/min            | Yes         |

### 9.2. Request / Response Schemas

#### `POST /api/v1/tracking/device-telemetry` — REST Telemetry Ingestion

**Request Body:**

```json
{
  "deviceCode": "VTK-GPS-001",
  "eventId": "b7f0d9d0-4f8f-4a10-8b8b-7de3c74c9d21",
  "sequenceNo": 1024,
  "nonce": "random-nonce",
  "signature": "base64-hmac-sha256",
  "latitude": 21.028511,
  "longitude": 105.804817,
  "accuracyMeters": 5.2,
  "sourceType": "GPS",
  "batteryLevel": 85,
  "signalQuality": 90,
  "recordedAt": "2026-06-25T10:30:00Z"
}
```

**Response — 200 OK:**

```json
{
  "success": true,
  "data": {
    "status": "accepted",
    "trackerState": "ACTIVE"
  }
}
```

**Response — 400 Bad Request:**

```json
{
  "success": false,
  "error": {
    "code": "TRK_TELEMETRY_VALIDATION_FAILED",
    "message": "Telemetry validation failed",
    "details": [
      {
        "field": "latitude",
        "message": "must be between -90 and 90"
      }
    ]
  }
}
```

**Response — 401 Unauthorized:**

```json
{
  "success": false,
  "error": {
    "code": "TRK_INVALID_DEVICE_CREDENTIAL",
    "message": "Invalid device credential or signature"
  }
}
```

#### `GET /api/v1/tracking/locations?operationPlanId={id}` — Location Snapshot

> Note: `deviceId` is returned only for internal operational roles such as Tour Manager/Admin when justified and audited. Parent/Teacher responses must omit `deviceId` and use `assignmentRef` / `vehicleRef` instead.

**Response — 200 OK, internal operational role example:**

```json
{
  "success": true,
  "data": [
    {
      "assignmentId": "uuid-1",
      "deviceId": "uuid-2",
      "targetType": "VEHICLE",
      "targetName": "29A-12345",
      "latitude": 21.028511,
      "longitude": 105.804817,
      "state": "ACTIVE",
      "batteryLevel": 85,
      "signalQuality": 90,
      "sourceType": "GPS",
      "lastKnownAt": "2026-06-25T10:30:00Z",
      "address": "Số 1 Tràng Tiền, Hoàn Kiếm, Hà Nội",
      "routeSummary": {
        "distanceMeters": 12500,
        "durationSeconds": 1800,
        "estimatedArrival": "2026-06-25T11:00:00Z"
      }
    }
  ]
}
```

**Response — 200 OK, Parent/Teacher sanitized example:**

```json
{
  "success": true,
  "data": [
    {
      "assignmentRef": "assignment-ref-1",
      "vehicleRef": "vehicle-ref-1",
      "targetType": "VEHICLE",
      "targetName": "Xe tour",
      "latitude": 21.028511,
      "longitude": 105.804817,
      "state": "ACTIVE",
      "sourceType": "GPS",
      "lastKnownAt": "2026-06-25T10:30:00Z",
      "address": "Khu vực Hoàn Kiếm, Hà Nội"
    }
  ]
}
```

---

## 10. MQTT Specification

### 10.1. Mosquitto Broker Role

Mosquitto hoạt động như MQTT broker nhận telemetry từ thiết bị IoT GPS/LBS. Backend Spring Boot subscribe các topic tương ứng qua `MqttTelemetryListener`.

### 10.2. Topic Naming Convention

```
ventourkids/tracking/devices/{deviceCode}/telemetry
```

Ví dụ: `ventourkids/tracking/devices/VTK-GPS-001/telemetry`

### 10.3. Payload Schema

```json
{
  "deviceCode": "VTK-GPS-001",
  "latitude": 21.028511,
  "longitude": 105.804817,
  "accuracyMeters": 5.2,
  "sourceType": "GPS",
  "batteryLevel": 85,
  "signalQuality": 90,
  "recordedAt": "2026-06-25T10:30:00Z",
    "nonce": "random-nonce",
    "signature": "base64-hmac-sha256",
    "eventId": "b7f0d9d0-4f8f-4a10-8b8b-7de3c74c9d21",
    "sequenceNo": 1024
}
```

### 10.4. Authentication

- Device không gửi `deviceSecret` thô trong payload.
- signature = HMAC_SHA256(deviceSecret, canonicalPayload)
- Secret material không được lưu raw trong database; nếu cần HMAC secret thật, lưu trong secure secret store hoặc encrypted credential source và tham chiếu qua `credential_ref`.
- Backend validate `signature`, `recordedAt`, `nonce`, `eventId` hoặc `sequenceNo`.
- Backend reject replay hoặc duplicate event.
- Không log raw payload nếu có precise location, token, signature, nonce, hoặc device credential.
- Mosquitto broker **phải** có ACL để device chỉ publish vào topic của chính nó.
- Payload không chứa secret thô.
- Có idempotency/replay protection (ưu tiên `device_id + event_id`; fallback `device_id + recorded_at + sequence_no`; validate `recordedAt`, `nonce`, `signature` nếu dùng HMAC).
- Backend validate signature/HMAC hoặc credential hợp lệ. Không log raw payload chứa PII, GPS precise location, token, device credential.

### 10.5. Invalid Payload Handling

| Tình huống                                   | Hành vi                             |
| ---------------------------------------------- | ------------------------------------ |
| Payload không phải JSON                      | Log error, discard, increment metric |
| JSON nhưng thiếu required fields             | Log warning, discard                 |
| `signature` hoặc credential không hợp lệ | Log security event, discard          |
| `deviceCode` không tồn tại                | Log warning, discard                 |
| Tọa độ ngoài range                         | Log validation error, discard        |

### 10.6. Retry / Dead-letter Strategy

- MQTT QoS 1 (at least once delivery).
- Dedup ưu tiên theo `device_id + event_id`; fallback theo `device_id + recorded_at + sequence_no` trước khi lưu.
- Failed ingestion events được log ra structured log cho monitoring.
- Không có dead-letter queue trong MVP; xem xét bổ sung nếu error rate > threshold.

### 10.7. Synthetic MQTT Payload Examples

**Valid payload:**

```json
{
  "deviceCode": "VTK-GPS-TEST-001",
  "latitude": 21.003,
  "longitude": 105.820,
  "accuracyMeters": 10.0,
  "sourceType": "GPS",
  "batteryLevel": 72,
  "signalQuality": 65,
  "recordedAt": "2026-06-25T08:00:00Z",
  "nonce": "random-nonce-1",
  "signature": "base64-hmac-sha256",
  "eventId": "evt-001",
  "sequenceNo": 1025
}
```

**Low battery payload:**

```json
{
  "deviceCode": "VTK-GPS-TEST-002",
  "latitude": 21.005,
  "longitude": 105.822,
  "sourceType": "LBS",
  "batteryLevel": 15,
  "signalQuality": 30,
  "recordedAt": "2026-06-25T08:05:00Z",
  "nonce": "random-nonce-2",
  "signature": "base64-hmac-sha256",
  "eventId": "evt-002",
  "sequenceNo": 1026
}
```

---

## 11. Web Tracking Dashboard Contract

### 11.1. Web Route / Page Purpose

| Route                                | Purpose                                         | Roles                                       |
| ------------------------------------ | ----------------------------------------------- | ------------------------------------------- |
| `/tracking/dashboard`              | Hiển thị tất cả tracker theo operation plan | Tour Manager, Admin                         |
| `/tracking/tour/{operationPlanId}` | Tracking cho tour cụ thể                      | Tour Manager, Admin, School Rep, Tour Guide |

### 11.2. Role-Based Tracking Visibility

- **Tour Manager / Admin:** Xem tất cả vehicle tracking + selected tracker (nếu có).
- **School Representative:** Xem assigned vehicle location trong school scope.
- **Tour Guide:** Xem tracker trong assigned tour.
- **Teacher:** Xem assigned vehicle location cho assigned class/group.
- **Parent:** Xem assigned vehicle location cho tour con mình tham gia. Selected tracker chỉ khi backend cho phép.

### 11.3. Rendering Contract

| Element                             | Data Source                                                                     | Render                                                                    |
| ----------------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| Vehicle marker                      | `TrackerLocationDto.targetType == VEHICLE`                                    | Marker tại (lat, lng)                                                    |
| Selected tracker marker             | `TrackerLocationDto.targetType == SELECTED_STUDENT` chỉ khi backend trả về | Marker khác icon                                                         |
| Tracker state badge                 | `TrackerLocationDto.state`                                                    | Color badge (green=ACTIVE, yellow=STALE, red=OFFLINE, orange=LOW_BATTERY) |
| Battery/Signal display              | `TrackerLocationDto.batteryLevel`, `signalQuality`                          | Icon + percentage                                                         |
| Last known time                     | `TrackerLocationDto.lastKnownAt`                                              | Relative time                                                             |
| Route polyline                      | `TrackerLocationDto.routeSummary.polylineEncoded` nếu có                    | Decoded polyline trên map                                                |
| ETA display                         | `TrackerLocationDto.routeSummary.estimatedArrival` nếu có                   | Text/badge                                                                |
| `[Optional/Future] Geofence zone` | `GeofenceStatusDto` nếu feature được bật                                 | Circle overlay trên map                                                  |
| 401 error                           | API trả 401                                                                    | Redirect login                                                            |
| 403 error                           | API trả 403                                                                    | Banner "Bạn không có quyền xem dữ liệu tracking này"               |

### 11.4. Security

- **KHÔNG** expose token, device secret, raw GPS/LBS data trong UI hoặc browser console.
- **KHÔNG** subscribe trực tiếp Mosquitto.
- **KHÔNG** gọi trực tiếp TrackAsia API (backend là adapter).
- Web map style URL: cấu hình qua environment variable hoặc config API.

> **Decision:** Web Tracking Dashboard dùng `trackasia-gl` trong MVP; client chỉ render dữ liệu từ backend.

---

## 12. Mobile TrackAsia Rendering Contract

### 12.1. Screen Purpose

Hiển thị bản đồ tracking với vị trí vehicle/vehicle tracking và selected tracker (nếu được phép) trên `trackasia_gl` Flutter widget.

### 12.2. `trackasia_gl` Responsibilities

- Render tile map từ TrackAsia style URL.
- Render marker tại tọa độ từ backend response.
- Update marker position khi backend location thay đổi (poll hoặc refresh).
- Render route polyline nếu backend trả route.
- [Optional/Future] Render geofence circle nếu feature được bật và backend trả geofence zone.

### 12.3. Rendering Contract

| Element                               | Data Source                                  | Render                               |
| ------------------------------------- | -------------------------------------------- | ------------------------------------ |
| Tracker marker                        | `TrackerLocationDto`                       | Marker icon tại (lat, lng)          |
| Marker update                         | Backend API re-fetch                         | Move marker to new position          |
| Route polyline                        | `routeSummary.polylineEncoded`             | Decode + render polyline             |
| ETA display                           | `routeSummary.estimatedArrival`            | Text overlay / bottom sheet          |
| `[Optional/Future] Geofence status` | `geofenceStatus` nếu feature được bật | Circle overlay / status text         |
| Tracker state                         | `state` field                              | Icon color / badge                   |
| 401 display                           | API 401                                      | Navigate to login                    |
| 403 display                           | API 403                                      | Show access denied message           |
| No visibility                         | Backend returns empty array                  | "Không có tracker nào khả dụng" |

### 12.4. Role-Based Visibility on Mobile

- **Parent:**
  - assigned vehicle location for linked child tour when authorized
  - selected child location only when child has selected tracker and parent is authorized
  - no raw device ID by default
- **Teacher:**
  - assigned vehicle tracking
  - assigned class/group attendance status
  - no unrelated child/device location
- **Tour Guide:**
  - assigned tour/vehicle tracker status
  - tracker replacement by QR scan
- **Tour Manager / Tour Operator:**
  - operational dashboard according to assigned scope
- **Sales Staff:**
  - no individual child GPS/LBS location by default

### 12.5. [Deferred] Phone-as-Tracker Mode

- **Status:** Deferred / Future — not implemented in MVP.
- Nếu phone-as-tracker được phê duyệt trong tương lai, mobile app sẽ gửi location qua endpoint riêng:

```http
POST /api/v1/tracking/phone-telemetry
Auth: JWT Bearer
Actor: Tour Guide mobile app
```

* `/api/v1/tracking/device-telemetry` chỉ dành cho GPS/LBS Device hoặc synthetic device client.
* Phone-as-tracker không dùng device endpoint.
* Phone-as-tracker không thuộc MVP hiện tại.
* Nếu triển khai sau này, phải có explicit enablement per tour/guide, audit log, privacy notice, và DPO review.

### 12.6. Security

- **KHÔNG** log token, device secret.
- **KHÔNG** dùng dữ liệu thật của trẻ trong test.
- **KHÔNG** expose raw GPS/LBS cho role không được phép.

---

## 13. Bảng mã lỗi (Error Codes)

| Code                                        | HTTP Status | Meaning                                 |
| ------------------------------------------- | ----------: | --------------------------------------- |
| TRK_TELEMETRY_VALIDATION_FAILED             |         400 | Telemetry validation failed             |
| TRK_DEVICE_NOT_FOUND                        |         404 | Device not found                        |
| TRK_DEVICE_INACTIVE                         |         400 | Device inactive                         |
| TRK_DEVICE_ALREADY_ASSIGNED                 |         400 | Device already assigned                 |
| TRK_ASSIGNMENT_NOT_FOUND                    |         404 | Assignment not found                    |
| TRK_TARGET_NOT_AUTHORIZED                   |         403 | Target not authorized                   |
| TRK_SELECTED_TRACKER_AUTHORIZATION_REQUIRED |         403 | School-confirmed authorization required |
| TRK_SELECTED_TRACKER_REASON_REQUIRED        |         400 | Operational reason required             |
| TRK_INVALID_DEVICE_CREDENTIAL               |         401 | Invalid device credential/signature     |
| TRK_TELEMETRY_DUPLICATE                     |         409 | Duplicate telemetry                     |
| TRK_TELEMETRY_OUT_OF_ORDER                  |         409 | Out-of-order telemetry                  |
| TRK_REPLAY_DETECTED                         |         401 | Replay attack detected                  |
| TRK_LOCATION_NOT_AVAILABLE                  |         404 | Location not available                  |
| TRK_LOCATION_SCOPE_DENIED                   |         403 | Scope denied                            |
| TRK_REPLACEMENT_DEVICE_UNAVAILABLE          |         400 | Replacement device unavailable          |
| TRK_QR_DEVICE_CODE_INVALID                  |         400 | Invalid QR device code                  |
| TRK_MQTT_PAYLOAD_INVALID                    |         400 | MQTT payload invalid                    |

## 14. Quy trình Triển khai (Step-by-Step)

### 14.1. Prerequisites

- [ ] ADR đã được Accepted (xem §3)
- [ ] DPO đã sign-off (module xử lý PII — vị trí trẻ em)
- [ ] Môi trường staging có Mosquitto broker sẵn sàng
- [ ] TrackAsia API key đã cấu hình qua env

### 14.2. Implementation Steps

#### Chặng 1 — Database Migration

```bash
# Tạo Flyway migration files cho location_geocode_cache, route_cache
# [Optional/Future] Tạo migration cho geofence_zones, geofence_events nếu geofence được bật
# Tạo gps_devices với credential metadata nếu chưa có
# Không lưu deviceSecret thô; HMAC secret thật nằm trong secure secret store hoặc encrypted credential source được trỏ qua credential_ref
# Thêm cột ingestion_source vào telemetry_events nếu chưa có
```

#### Chặng 2 — Backend Core

1. JPA Entities cho bảng mới: LocationGeocodeCache, RouteCache
   [Optional/Future] GeofenceZone, GeofenceEvent nếu geofence được bật
2. Spring Data JPA Repositories
3. TelemetryService (REST + MQTT ingestion pipeline)
4. TrackerStateService (state calculation)
5. TrackingVisibilityService (role-based filtering)

#### Chặng 3 — MQTT Integration

1. Spring MQTT configuration cho Mosquitto
2. MqttTelemetryListener
3. HMAC signature / device credential validation

#### Chặng 4 — TrackAsia Integration

1. TrackAsiaAdapter (HTTP client, retry, timeout, cache)
2. [Optional/Future] GeofenceService
3. Route/ETA calculation

#### Chặng 5 — REST API

1. TelemetryController
2. LocationSnapshotController
3. TrackingAdminController (raw telemetry cho Admin)

#### Chặng 6 — Web Dashboard

1. Tracking page component
2. Map rendering với `trackasia-gl`
3. API client integration

#### Chặng 7 — Mobile Map

1. trackasia_gl widget setup
2. Tracking screen với marker/route/ETA
   [Optional/Future] Render geofence overlay/status nếu feature được bật
3. [Deferred/Future] Phone-as-tracker mode — not implemented in MVP

#### Chặng 8 — Verification

```bash
# Health check
curl -X GET https://{host}/api/v1/health
# Telemetry test
curl -X POST https://{host}/api/v1/tracking/device-telemetry -H "Content-Type: application/json" -d '{...}'
```

### 14.3. Deployment Checklist

- [ ] Migration chạy thành công
- [ ] Mosquitto broker connected
- [ ] TrackAsia API key configured
- [ ] Health check trả về 200
- [ ] Error rate < 1% trong 10 phút đầu
- [ ] Audit log đang sinh ra đúng format

---

## 15. Rollback & Incident Runbook

### 15.1. Điều kiện kích hoạt Rollback

| Điều kiện                         | Ngưỡng            | Người quyết định |
| ------------------------------------ | ------------------- | --------------------- |
| Telemetry ingestion error rate       | > 10% trong 5 phút | On-call Engineer      |
| TrackAsia adapter liên tục timeout | > 5 phút           | On-call Engineer      |
| MQTT listener crash loop             | > 3 restarts        | On-call Engineer      |
| Dữ liệu không nhất quán         | Bất kỳ case nào  | Tech Lead             |

### 15.2. Rollback Procedure

```bash
# Bước 1: Disable MQTT listener (feature flag hoặc config)
# spring.mqtt.tracking.enabled=false

# Bước 2: Disable TrackAsia adapter (fallback to location-only response)
# trackasia.enabled=false

# Bước 3: Revert migration nếu cần
# flyway repair + flyway migrate (previous version)

# Bước 4: Revert implementation files
git checkout -- src/main/java/com/ventourkids/features/tracking/

# Bước 5: Verify rollback
curl -X GET https://{host}/api/v1/health

# Bước 6: Disable web map feature flag nếu map config lỗi
# VITE_TRACKING_MAP_ENABLED=false

# Bước 7: [Deferred / Future] Disable mobile phone-as-tracker nếu phát sinh lỗi privacy
# Feature flag: phone_as_tracker_enabled=false
```

### 15.3. Notification Protocol

| Thời điểm         | Người nhận | Kênh                                |
| -------------------- | ------------- | ------------------------------------ |
| Ngay khi phát hiện | On-call team  | Slack`#incident`                   |
| Trong 30 phút       | DPO           | Email*(bắt buộc — PII GPS/LBS)* |

---

## 16. Kịch bản Kiểm thử Chi tiết

> Test case chi tiết nằm trong TDD. Section này mô tả high-level scenarios.

### 16.1. Unit & Integration Test Scenarios

1. Device telemetry payload without raw secret is accepted when HMAC signature is valid.
2. Device telemetry with invalid signature is rejected with `TRK_INVALID_DEVICE_CREDENTIAL`.
3. Replay telemetry with same nonce/eventId is rejected with `TRK_REPLAY_DETECTED` or `TRK_TELEMETRY_DUPLICATE`.
4. Duplicate telemetry by `deviceId + eventId` returns idempotent duplicate behavior.
5. Device telemetry endpoint rejects JWT-only user request.
6. Tour Guide cannot send `/device-telemetry` as user role.
7. Phone-as-tracker endpoint is unavailable/disabled in MVP.
8. Parent response does not contain raw `deviceId`.
9. Admin raw telemetry access is audited.
10. Tour Manager raw telemetry access is allowed only within managed tour scope and audited.
11. MQTT payload without signature is rejected.
12. MQTT retained raw telemetry is disabled by configuration.
13. Sales Staff cannot view selected child location.
14. Selected tracker requires school-confirmed authorization and operational reason.
15. LBS location displays approximate label.
16. Last Known Location is displayed when tracker is stale/offline.

---

## 17. Mẫu thử thực tế (API Verification Samples)

### 17.1. REST Telemetry Ingestion

```bash
# Happy path
curl -X POST https://{host}/api/v1/tracking/device-telemetry \
  -H "Content-Type: application/json" \
  -d '{
    "deviceCode": "VTK-GPS-TEST-001",
    "latitude": 21.028511,
    "longitude": 105.804817,
    "accuracyMeters": 5.0,
    "sourceType": "GPS",
    "batteryLevel": 85,
    "signalQuality": 90,
    "recordedAt": "2026-06-25T10:30:00Z",
    "nonce": "random-nonce",
    "signature": "base64-hmac-sha256",
    "eventId": "b7f0d9d0-4f8f-4a10-8b8b-7de3c74c9d21",
    "sequenceNo": 1024
  }'
# Expected: 200 {"success": true, "data": {"status": "accepted", "trackerState": "ACTIVE"}}
```

### 17.2. Location Snapshot

```bash
curl -X GET "https://{host}/api/v1/tracking/locations?operationPlanId=uuid-plan-001" \
  -H "Authorization: Bearer {JWT_TOKEN}"
# Expected: 200 with array of TrackerLocationDto
```

### 17.3. Invalid Device Credential / Signature

```bash
curl -X POST https://{host}/api/v1/tracking/device-telemetry \
  -H "Content-Type: application/json" \
  -d '{
    "deviceCode": "VTK-GPS-TEST-001",
    "latitude": 21.0,
    "longitude": 105.0,
    "recordedAt": "2026-06-25T10:30:00Z",
    "nonce": "random-nonce",
    "signature": "base64-hmac-sha256",
    "eventId": "b7f0d9d0-4f8f-4a10-8b8b-7de3c74c9d21",
    "sequenceNo": 1024
  }'
# Expected: 401 {"success": false, "error": {"code": "TRK_INVALID_DEVICE_CREDENTIAL"}}
```

### 17.4. Unauthorized Location Access — No JWT

```bash
curl -X GET "https://{host}/api/v1/tracking/locations?operationPlanId=uuid-plan-001"
# No JWT
# Expected: 401 using project-wide authentication error format
```

### 17.5. Forbidden Location Access — Scope Denied

```bash
curl -X GET "https://{host}/api/v1/tracking/locations?operationPlanId=uuid-plan-001" \
  -H "Authorization: Bearer {JWT_TOKEN_WITHOUT_SCOPE}"
# Expected: 403 {"success": false, "error": {"code": "TRK_LOCATION_SCOPE_DENIED"}}
```

---

## 18. Bảng tổng hợp phân quyền (Authorization Matrix)

| Action                                     | Parent                       | Teacher                     | Tour Guide                | Tour Manager                                 | School Rep                    | Admin                                          | System/IoT Device |
| ------------------------------------------ | ---------------------------- | --------------------------- | ------------------------- | -------------------------------------------- | ----------------------------- | ---------------------------------------------- | ----------------- |
| Xem assigned vehicle location              | ✅ (linked tour)             | ✅ (assigned)               | ✅ (assigned)             | ✅ managed tours only                        | ✅ (school scope)             | ✅ managed tours only                          | ❌                |
| Xem selected tracker                       | ✅ (own child, authorized)   | ✅ (assigned, need-to-know) | ✅ (assigned, authorized) | ✅ managed tours only                        | ✅ (school scope, authorized) | ✅ managed tours only                          | ❌                |
| Xem raw GPS/LBS                            | ❌                           | ❌                          | ❌                        | ✅ managed tours only, justified and audited | ❌                            | ✅ audit/support/security purpose only, logged | ❌                |
| [Deferred] Gửi phone-as-tracker telemetry | ❌                           | ❌                          | ❌                        | ❌                                           | ❌                            | ❌                                             | ❌                |
| Gửi IoT telemetry                         | ❌                           | ❌                          | ❌                        | ❌                                           | ❌                            | ❌                                             | ✅ (DEV)          |
| Xem route/ETA                              | ✅ (linked tour)             | ✅ (assigned)               | ✅ (assigned)             | ✅ managed tours only                        | ✅ (school scope)             | ✅ managed tours only                          | ❌                |
| [Optional/Future] Xem geofence status      | ✅ (linked tour, if enabled) | ✅ (assigned, if enabled)   | ✅ (assigned, if enabled) | ✅ managed tours only, if enabled            | ✅ (school scope, if enabled) | ✅ managed tours only, if enabled              | ❌                |
| Truy cập web dashboard                    | ❌                           | ❌                          | ❌                        | ✅                                           | ✅                            | ✅                                             | ❌                |
| Truy cập mobile map                       | ✅                           | ✅                          | ✅                        | ❌                                           | ❌                            | ❌                                             | ❌                |

**Chú thích:**

- ✅ = Được phép (với scope constraint nếu ghi)
- ❌ = Bị từ chối (403)
- `linked tour` = chỉ tour mà con mình tham gia
- `assigned` = chỉ tour/group được phân công
- `school scope` = chỉ tour thuộc trường mình
- `DEV` = Device-level, không xem data

---

## 19. AI Prompt Constraints (CASE 2.0)

### 19.1 Constraint Summary Table

| #   | Constraint                                                                                                         | Source (ADR/BR)                                   | Last Verified |
| --- | ------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------- | ------------- |
| C1  | Backend là source of truth duy nhất cho tracking visibility — web/mobile chỉ render dữ liệu backend trả về | ADR-001, BR-61, BR-62, BR-65                      | 2026-06-26    |
| C2  | Web và Mobile KHÔNG subscribe trực tiếp Mosquitto trong production                                             | ADR-002, ADR-003, BR-61, BR-62, BR-65             | 2026-06-26    |
| C3  | Raw GPS/LBS chỉ accessible cho Admin và Tour Manager                                                             | ADR-009, BR-47, BR-48, BR-49, BR-61, BR-62, BR-65 | 2026-06-26    |
| C4  | Selected individual tracker chỉ hiển thị khi có scope, reason, và school-confirmed authorization hợp lệ     | ADR-010, BR-36, BR-37, BR-38, BR-39, BR-48        | 2026-06-26    |
| C5  | TrackAsia API key KHÔNG hardcode — lấy từ env/vault                                                            | ADR-006                                           | 2026-06-26    |
| C6  | Dùng ApiResponse wrapper và AppException pattern hiện có — không tự bịa error body                         | Project Context §3.4, §3.5                      | 2026-06-26    |
| C7  | DTO validation dùng Jakarta Validation — không duplicate validation trong controller                            | Project Context §3.6                             | 2026-06-26    |
| C8  | Không log PII, token, device secret                                                                               | Project Context §6                               | 2026-06-26    |
| C9  | Flyway migration cho mọi DB change — không ad-hoc schema change                                                 | Project Context §3.10                            | 2026-06-26    |
| C10 | LBS must be shown as approximate                                                                                   | BR-46                                             | 2026-06-26    |
| C11 | Vehicle tracking is the default real-time location layer                                                           | BR-34                                             | 2026-06-26    |
| C12 | Parent can view assigned vehicle location                                                                          | BR-47                                             | 2026-06-26    |
| C13 | Sales restriction: no individual child GPS/LBS                                                                     | BR-49                                             | 2026-06-26    |

### 19.2 Constraint Injection Block

```
[CONSTRAINT BLOCK — Module: Tracking Product Integration]
Theo VTK-TRK-PROD-IMP-001 và các ADR/BR liên quan:

1. Backend là source of truth duy nhất cho tracking visibility.
2. Web/Mobile không subscribe trực tiếp Mosquitto production.
3. Raw GPS/LBS restricted to authorized roles.
4. Selected tracker visibility requires school-confirmed authorization, valid reason, and role.
5. TrackAsia API key KHÔNG hardcode.
6. Vehicle tracking default.
7. LBS approximate.
8. Parent vehicle visibility linked child tour.
9. Sales restriction to child GPS/LBS.
```

### 19.3 Constraint Quality Checklist

- [X] Mỗi constraint traceable về ADR hoặc BR cụ thể
- [X] Không có constraint generic
- [X] Mỗi constraint có Last Verified date
- [X] Constraint block có ≥ 3 constraints cụ thể (12 constraints)
- [X] Constraint block reference §8 Interface
- [X] Constraint block reference §18 Auth Matrix

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ                 | Định nghĩa                                                                                                                                   |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| Telemetry                   | Dữ liệu GPS/LBS từ thiết bị gồm tọa độ, battery, signal, timestamp                                                                     |
| Tracker State               | Trạng thái hiện tại của tracker: ACTIVE, STALE, OFFLINE, LOW_BATTERY, REPLACED                                                             |
| Sanitized Location          | Dữ liệu vị trí đã được lọc theo role — không chứa raw telemetry metadata                                                           |
| [Optional/Future] Geofence  | Vùng địa lý ảo (checkpoint/safe zone) dùng để phát hiện tracker vào/ra nếu feature được bật                                     |
| ETA                         | Estimated Time of Arrival — thời gian dự kiến đến đích                                                                                  |
| [Deferred] Phone-as-Tracker | Chế độ tương lai cho phép mobile app gửi location qua endpoint riêng`/api/v1/tracking/phone-telemetry`; không thuộc MVP hiện tại. |
| Ingestion Source            | Nguồn nhận telemetry: REST device endpoint hoặc MQTT IoT device. Phone-as-tracker is Deferred/Future.                                        |

### B. Assumptions & Open Questions

**Assumptions:**

1. Bảng `gps_devices` sẽ được tạo trong tracking implementation và phải có credential metadata cho xác thực.
2. Mosquitto broker được deploy cùng infrastructure (Docker Compose).
3. TrackAsia API key sẽ được cung cấp qua environment variable.
4. [Deferred] Phone-as-tracker sử dụng JWT-based auth, không dùng `deviceSecret` pattern.
5. [Optional/Future] Geofence tolerance mặc định nếu feature được bật: 50m (GPS drift compensation).

**Open Questions:**

| # | Question                                                                                      | Current Status               | Owner                     | Decision / Answer                                                                                                                                         |
| - | --------------------------------------------------------------------------------------------- | ---------------------------- | ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 | Web hiện đã có TrackAsia web dependency (`trackasia-gl` npm) hoặc map component chưa? | Resolved                     | Frontend Lead             | Dùng`trackasia-gl` cho Web Tracking Dashboard. Client chỉ render dữ liệu từ backend, không gọi trực tiếp TrackAsia API key-protected endpoint. |
| 2 | Backend nên dùng Polling, SSE hay WebSocket cho near-real-time location push?               | Resolved                     | Tech Lead / Architect     | Quyết định dùng polling.                                                                                                                              |
| 3 | `gps_devices` table hiện có cột credential / authentication metadata chưa?              | Resolved                     | Backend Lead              | Hiện chưa có bảng`gps_devices` nên cũng chưa có authentication_secret. Sẽ tạo kèm theo khi implement.                                        |
| 4 | Geofence zones được tạo từ đâu: itinerary_items/checkpoints hay cấu hình riêng?     | Optional/Future              | Tech Lead / Product Owner | TBD                                                                                                                                                       |
| 5 | Phone-as-tracker mode có cần trong tương lai không, và Tour Guide nào có quyền bật? | Deferred/Future              | Product Owner / DPO       | TBD                                                                                                                                                       |
| 6 | TrackAsia forward geocoding cần dùng cho trường hợp nào?                                | Pending product confirmation | Product Owner             | TBD                                                                                                                                                       |

---

## 🔗 NOTE THÊM MỚI (2026-07-30) — INTEGRATION: Tracking bật/tắt theo vòng đời tour

> **Mục đích:** để giai đoạn vận hành trơn tru, tracking phải **tự bật khi HDV bắt đầu tour và tự dừng + trả thiết bị khi kết thúc**, thay vì chạy độc lập theo telemetry thiết bị. Hub là Operation Plan (`KTBMS-OPPLAN-EDS-002` §NOTE).

### Việc phải làm Ở PHÍA TRACKING (module này)
1. **Nghe `OperationPlanStartedEvent(planId)`** (do OPPLAN phát khi READY→IN_PROGRESS):
   - Mở "cửa sổ tracking" cho plan: đánh dấu các `TrackerAssignment` của plan là active; (tuỳ chọn) tự tạo/mở `VehicleJourney` cho từng xe. Từ đây telemetry của thiết bị gán vào plan được nhận/hiển thị realtime.
   - Hiện: **KHÔNG có listener** — telemetry chạy độc lập, không gắn mốc bắt đầu tour.
2. **Nghe `OperationPlanCompletedEvent(planId)`** (READY... IN_PROGRESS→COMPLETED):
   - **Release tracker**: gọi `TrackerAssignmentService.unassignTracker(...)` cho mọi assignment của plan → thiết bị về registry `AVAILABLE` (để chuyến sau dùng). Hiện `unassignTracker` **có sẵn nhưng KHÔNG được gọi từ vòng đời plan** → tracker kẹt `IN_USE`.
   - Đóng `VehicleJourney` chưa đóng; dừng ingest-gate/alert cho plan.
3. **(Mục tiêu 6 chiều ngược) Journey DEPARTURE đầu tiên → gợi ý plan START:** khi `VehicleJourneyService` ghi departure đầu tiên của chuyến mà plan còn READY → phát tín hiệu/gọi để OPPLAN auto-`START` (loose coupling: tracking chỉ báo, OPPLAN quyết định).
4. **(Phục vụ Incident P0) API "vị trí cuối theo `rosterStudentId`":** trả telemetry mới nhất của em (giải qua xe của em trong plan) để Incident điền `TRACKER_SNAPSHOT`. `TrackingSnapshotService` đã có — cần expose theo student, cross-context với OPPLAN (`operation_vehicle_rosters`).
5. **Scope quyền:** đảm bảo HDV chỉ xem tracking của **xe/chuyến mình phụ trách** (mẫu: livestream `assertCanStartGuide`).

### ⚠️ 3 BƯỚC BẮT BUỘC trước khi code phần integration này
1. **Đọc lại code tracking hiện tại của bạn trên nhánh** và **so sánh với note này** — liệt kê: có listener nào cho vòng đời plan chưa, `unassignTracker` được gọi ở đâu, journey có sync plan status không, snapshot-theo-student có chưa.
2. **So sánh với kế hoạch develop của bạn** — cascade start/stop này khớp/xung đột/bổ sung gì với backlog tracking hiện tại?
3. **Phân tích kỹ note integration** và **cho ý kiến đánh giá**: cơ chế event (Spring event vs Kafka), rủi ro thiết bị không release, thứ tự làm, phối hợp với OPPLAN (ai phát event, payload gì), ước lượng công sức. Gửi đánh giá rồi mới code.
