# CAPSTONE PROJECT REPORT

# Report 4 – Software Design Document

## VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)

– Hanoi, June 2026 –

\---

## Table of Contents

* [I. Record of Changes](#i-record-of-changes)
* [II. Software Design Document](#ii-software-design-document)

  * [1. System Design](#1-system-design)

    * [1.1 Design Scope and Assumptions](#11-design-scope-and-assumptions)
    * [1.2 System Architecture](#12-system-architecture)
    * [1.3 Package Diagram and Directory Structure](#13-package-diagram-and-directory-structure)
    * [1.4 API Design](#14-api-design)
    * [1.5 UI Flow Design](#15-ui-flow-design)
  * [2. Database Design](#2-database-design)

    * [2.1 Database Design Principles](#21-database-design-principles)
    * [2.2 Entity Relationship Diagram](#22-entity-relationship-diagram)
    * [2.3 Table Descriptions](#23-table-descriptions)
  * [3. Detailed Design](#3-detailed-design)

    * [3.1 Authentication, Account and RBAC](#31-authentication-account-and-rbac)
    * [3.2 School-Led Sales, Booking, Contract and Payment](#32-school-led-sales-booking-contract-and-payment)
    * [3.3 Roster, Parent Linking, Documents and Consent](#33-roster-parent-linking-documents-and-consent)
    * [3.4 Operation Planning and Resource Assignment](#34-operation-planning-and-resource-assignment)
    * [3.5 Field Execution, Attendance and GPS/LBS Tracking](#35-field-execution-attendance-and-gpslbs-tracking)
    * [3.6 Incident, Notification and Offline Synchronization](#36-incident-notification-and-offline-synchronization)
    * [3.7 Media Timeline, Live Stream and AI Assistant](#37-media-timeline-live-stream-and-ai-assistant)
  * [4. Deployment and Runtime View](#4-deployment-and-runtime-view)
  * [5. Security, Privacy and Audit Design](#5-security-privacy-and-audit-design)

\---

# I. Record of Changes

|Date|A, M, D|In charge|Change Description|
|-|:-:|-|-|
|15/06/2026|A|DuyHV|Create Software Design Document for VentourKids based on Report 1, Report 2, Report 3 and Report 4 template.|
|15/06/2026|A|DuyHV|Add system architecture, package diagrams, ERD, API design, UI flow and detailed sequence diagrams in PlantUML code.|
|16/06/2026|M|DuyHV|Update package structure to hybrid `features/` and `management/` grouping; move non-end-user/back-office functions into permission-driven management modules for dynamic authorization.|
|20/06/2026|M|DuyHV|Adopt MVVM with Repository Pattern for Flutter mobile, including ViewModel state, repository boundaries, data sources and Riverpod dependency injection.|

*A - Added, M - Modified, D - Deleted*

\---

# II. Software Design Document

## 1\. System Design

### 1.1 Design Scope and Assumptions

VentourKids is designed as a school-led kids' tour booking and monitoring platform. It supports the full operation lifecycle from school request, sales consultation, booking, contract/payment tracking, roster preparation, parent document submission, consent management, operation planning, field attendance, GPS/LBS monitoring, incident handling, media sharing, live stream and post-tour reporting.

Current scope assumptions:

|No.|Design Assumption|
|:-:|-|
|1|School Representative, Sales Staff and Tour Manager are the main booking/commercial actors. Parent is not an independent tour purchasing actor.|
|2|Web Portal serves Admin, Sales Staff, School Representative, Teacher, Tour Manager and Tour Operator Staff.|
|3|Mobile App/PWA serves Parent, Teacher and Tour Guide for document submission, consent, monitoring, field attendance, media upload and incident report.|
|4|GPS/LBS devices send telemetry through secure API using device token. Devices may represent vehicle/group/guide or selected individual child.|
|5|Group/vehicle GPS/LBS tracking is default. Selected individual trackers require operational reason and consent.|
|6|Attendance is supported by manual headcount and consent-based face attendance support. QR attendance is considered outside the current SRS scope unless reintroduced later.|
|7|External services such as TrackAsia, Cloudinary/S3, CompareFace, LiveKit, Elasticsearch, Google/Facebook OAuth, Gmail/Notification Service and Gemini are integration adapters and must have mock/stub mode for demo fallback.|
|8|Backend is designed as a modular monolith using Spring Boot, PostgreSQL and Flyway for MVP feasibility, with clear package boundaries for future service extraction.|

\---

### 1.2 System Architecture

#### 1.2.1 Architecture Diagram

```plantuml
@startuml VentourKids\_System\_Architecture
!theme plain
skinparam componentStyle rectangle
skinparam packageStyle rectangle
skinparam shadowing false
skinparam defaultTextAlignment center

title VentourKids - System Architecture

actor "Parent" as Parent
actor "Teacher / School Supervisor" as Teacher
actor "School Representative" as SchoolRep
actor "Sales Staff" as Sales
actor "Tour Operator Staff" as Operator
actor "Tour Guide" as Guide
actor "Tour Manager" as Manager
actor "Admin" as Admin
actor "GPS/LBS Device" as Device

node "Client Layer" {
  component "Web Portal\\nReact/Vite + MUI" as Web
  component "Mobile App / PWA\\nFlutter / Android-first" as Mobile
  database "Offline Local Storage\\nMobile cache + sync queue" as LocalDB
}

node "Backend Layer" {
  component "REST API / WebSocket API\\nSpring Boot" as API
  component "Spring Security\\nJWT + RBAC" as Security
  component "Domain Modules\\nAuth, School, Booking, Operation, Tracking, Media, Incident" as Domain
  component "Integration Adapters" as Adapters
  component "Background Jobs\\nNotification, sync, retention, alert scan" as Jobs
}

node "Data Layer" {
  database "PostgreSQL\\nOperational database" as PostgreSQL
  database "Redis\\ncache / rate limit / optional pub-sub" as Redis
  database "Object Storage\\nCloudinary or S3" as Storage
  database "Elasticsearch\\nAuthorized search index" as ES
}

cloud "External Services" {
  component "Google/Facebook OAuth" as OAuth
  component "Gmail / Push / SMS Gateway" as NotiSvc
  component "TrackAsia / Map Provider" as Map
  component "CompareFace" as Face
  component "LiveKit" as LiveKit
  component "Gemini" as Gemini
}

Parent --> Mobile
Teacher --> Mobile
Guide --> Mobile
SchoolRep --> Web
Sales --> Web
Operator --> Web
Manager --> Web
Admin --> Web

Mobile --> API : HTTPS JSON\\nJWT
Web --> API : HTTPS JSON\\nJWT
Mobile --> LocalDB : store offline\\nfield operations
LocalDB --> API : sync when online
Device --> API : secure telemetry API\\ndevice token

API --> Security
Security --> Domain
Domain --> PostgreSQL
Domain --> Redis
Domain --> Storage
Domain --> ES
Domain --> Adapters
Jobs --> PostgreSQL
Jobs --> Redis
Jobs --> NotiSvc
Jobs --> ES

Adapters --> OAuth
Adapters --> NotiSvc
Adapters --> Map
Adapters --> Face
Adapters --> LiveKit
Adapters --> Gemini

@enduml
```

#### 1.2.2 Architecture Explanation

|Component|Responsibility|
|-|-|
|Web Portal|Role-based browser interface for Admin, School Representative, Sales Staff, Tour Manager, Tour Operator Staff and Teacher. It provides dashboards, management screens, reports and operation monitoring.|
|Mobile App / PWA|Field and parent-facing client for Parent, Teacher and Tour Guide. It supports document submission, consent, tour monitoring, manual attendance, incident reporting, media upload, live stream access and offline field operation.|
|Spring Boot Backend|Main application layer exposing REST/WebSocket APIs, enforcing business rules, managing transactions and coordinating internal/external services.|
|Spring Security|Handles authentication, JWT verification, refresh tokens, role-based authorization and method-level permission checks.|
|Domain Modules|Modular business packages for accounts, schools, students, tours, operations, tracking, media, incidents, notifications, audit logs and reporting.|
|PostgreSQL|Primary relational store for operational, booking, roster, consent, tracking, attendance, media, incident and audit data.|
|Redis|Cache for sessions, rate limits, dashboard counters, latest tracking snapshots and optional pub/sub for real-time updates.|
|Object Storage|Stores uploaded documents, face samples, media files, incident evidence and generated reports with restricted access.|
|Elasticsearch|Indexes authorized search data such as tour packages, bookings, students, documents, media and incidents.|
|TrackAsia / Map Provider|Provides map tiles, routes and visualization support for group/vehicle/selected tracker positions.|
|CompareFace|Provides face quality and matching result for consent-based face attendance support.|
|LiveKit|Supports controlled live stream sessions for approved activities and authorized viewers.|
|Gemini|Supports controlled Q\&A using only approved tour, policy and assignment context.|
|Notification Service|Sends OTP, account, document, consent, trip, incident and alert notifications.|

#### 1.2.3 Key Architectural Decisions

|No.|Decision|Rationale|
|:-:|-|-|
|AD-01|Modular monolith first|Suitable for capstone MVP, faster integration, simpler deployment, but still keeps package boundaries for later service extraction.|
|AD-02|PostgreSQL as main database|Strong relational consistency for booking, roster, consent, tracking assignments, incidents and audit logs.|
|AD-03|Flyway migration|Versioned database evolution and reliable CI/test setup.|
|AD-04|Device token based telemetry|GPS/LBS devices are not normal users. Device identity should be verified by token and assignment status.|
|AD-05|Consent-gated face/media/live stream|Child privacy requires consent checks before face enrollment, media visibility and live streaming.|
|AD-06|Offline field queue|Teacher/Tour Guide operations must still be recorded when network is poor and synced later.|
|AD-07|External adapter abstraction|Map, storage, face matching, live stream, search, notification and AI services should be replaceable and mockable.|
|AD-08|Hybrid feature and management folder structure|Product workflows stay in `features/`, while internal setup/back-office functions are grouped under permission-driven `management/` modules for dynamic authorization.|

\---

### 1.3 Package Diagram and Directory Structure

This section defines the implementation folder structure for the three main repositories. The updated design uses a **hybrid feature-based and management-based structure**:

* `features/` contains user-facing and tour-operation workflows used directly in the product flow, such as booking, tour viewing, roster, documents, consent, attendance, tracking, incident, media and notifications.
* `management/` contains internal back-office, setup, administration, master-data and monitoring functions that are not tied to one fixed role. Access to these modules is controlled by dynamic permissions instead of hard-coded role folders.
* Roles such as Admin, Sales Staff, Tour Manager, Tour Operator Staff, School Representative, Teacher, Tour Guide and Parent are handled by route guards, permission checks and authorization configuration. They are **not** used as top-level folders.

The main purpose of the `management/` grouping is to support dynamic authorization. For example, `GPS\_DEVICE\_VIEW`, `GPS\_DEVICE\_UPDATE` or `TOUR\_PROGRAM\_MANAGE` can be assigned to Admin, Tour Manager, Tour Operator Staff or another internal role later without moving source code between role folders.

#### 1.3.1 Repository Directory Structure

##### ventourkid-api

```text
ventourkid-api/
├── pom.xml
├── Dockerfile
├── src/
│   ├── main/
│   │   ├── java/com/ventourkids/
│   │   │   ├── VentourKidsApplication.java
│   │   │   ├── common/
│   │   │   │   ├── api/
│   │   │   │   ├── dto/
│   │   │   │   ├── exception/
│   │   │   │   ├── pagination/
│   │   │   │   ├── validation/
│   │   │   │   └── util/
│   │   │   ├── config/
│   │   │   │   ├── security/
│   │   │   │   ├── web/
│   │   │   │   ├── openapi/
│   │   │   │   ├── storage/
│   │   │   │   └── scheduler/
│   │   │   ├── security/
│   │   │   │   ├── jwt/
│   │   │   │   ├── currentuser/
│   │   │   │   ├── permission/
│   │   │   │   └── annotation/
│   │   │   ├── features/
│   │   │   │   ├── identity/
│   │   │   │   ├── profile/
│   │   │   │   ├── booking/
│   │   │   │   ├── tour/
│   │   │   │   ├── roster/
│   │   │   │   ├── document/
│   │   │   │   ├── consent/
│   │   │   │   ├── attendance/
│   │   │   │   ├── tracking/
│   │   │   │   ├── incident/
│   │   │   │   ├── media/
│   │   │   │   ├── livestream/
│   │   │   │   ├── notification/
│   │   │   │   ├── offline/
│   │   │   │   └── aiassistant/
│   │   │   ├── management/
│   │   │   │   ├── account/
│   │   │   │   ├── rolepermission/
│   │   │   │   ├── school/
│   │   │   │   ├── sales/
│   │   │   │   ├── tourcatalog/
│   │   │   │   ├── destination/
│   │   │   │   ├── activity/
│   │   │   │   ├── transportsupplier/
│   │   │   │   ├── tourguide/
│   │   │   │   ├── gpsdevice/
│   │   │   │   ├── contract/
│   │   │   │   ├── invoice/
│   │   │   │   ├── operationplan/
│   │   │   │   ├── mediareview/
│   │   │   │   ├── incidentreview/
│   │   │   │   ├── systemconfig/
│   │   │   │   ├── auditlog/
│   │   │   │   └── report/
│   │   │   └── integration/
│   │   │       ├── map/
│   │   │       ├── storage/
│   │   │       ├── face/
│   │   │       ├── livestream/
│   │   │       ├── oauth/
│   │   │       ├── mail/
│   │   │       ├── search/
│   │   │       └── gemini/
│   │   └── resources/
│   │       ├── application.yml
│   │       └── db/migration/
│   └── test/
│       └── java/com/ventourkids/
└── README.md
```

Each backend module under `features/` or `management/` follows a simple layered structure:

```text
<module-name>/
├── controller/       # REST controllers and route mappings
├── service/          # business logic and workflow orchestration
├── repository/       # Spring Data repositories or persistence access
├── entity/           # JPA entities, enums and database-mapped models
├── dto/              # request/response DTOs
├── mapper/           # entity <-> DTO mappers
└── event/            # module events if needed
```

The `management/` modules are not tied to a single actor. They are exposed through permissions, for example:

```text
ACCOUNT\_VIEW, ACCOUNT\_LOCK, ROLE\_PERMISSION\_MANAGE,
TOUR\_PROGRAM\_VIEW, TOUR\_PROGRAM\_MANAGE,
GPS\_DEVICE\_VIEW, GPS\_DEVICE\_ASSIGN, GPS\_DEVICE\_HEALTH\_VIEW,
OPERATION\_PLAN\_APPROVE, INCIDENT\_REVIEW, AUDIT\_LOG\_VIEW
```

##### ventourkid-web

```text
ventourkid-web/
├── package.json
├── vite.config.ts
├── index.html
├── src/
│   ├── app/
│   │   ├── App.tsx
│   │   ├── router.tsx
│   │   ├── providers/
│   │   ├── layouts/
│   │   ├── guards/
│   │   └── menu/
│   │       ├── featureMenu.ts
│   │       └── managementMenu.ts
│   ├── shared/
│   │   ├── api/
│   │   ├── components/
│   │   ├── constants/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── theme/
│   │   ├── types/
│   │   └── utils/
│   ├── features/
│   │   ├── identity/
│   │   ├── profile/
│   │   ├── booking/
│   │   ├── tour/
│   │   ├── roster/
│   │   ├── document/
│   │   ├── consent/
│   │   ├── attendance/
│   │   ├── tracking/
│   │   ├── incident/
│   │   ├── media/
│   │   ├── livestream/
│   │   ├── notification/
│   │   └── ai-assistant/
│   ├── management/
│   │   ├── accounts/
│   │   ├── roles-permissions/
│   │   ├── schools/
│   │   ├── sales/
│   │   ├── tour-catalog/
│   │   ├── destinations/
│   │   ├── activities/
│   │   ├── transport-suppliers/
│   │   ├── tour-guides/
│   │   ├── gps-devices/
│   │   ├── contracts/
│   │   ├── invoices/
│   │   ├── operation-plans/
│   │   ├── media-review/
│   │   ├── incident-review/
│   │   ├── system-config/
│   │   ├── audit-logs/
│   │   └── reports/
│   └── assets/
└── README.md
```

Each web feature or management module follows the same internal structure:

```text
<module-name>/
├── api/              # module API functions, endpoints and query keys
├── components/       # reusable UI pieces inside the module
├── pages/            # route-level pages
├── hooks/            # module-specific React hooks
├── schemas/          # validation schemas
├── store/            # Zustand/Redux slice if required
├── types/            # TypeScript types
└── index.ts
```

The `managementMenu.ts` file is generated from permission metadata instead of fixed role names. A role only sees a management screen when it has the corresponding permission.

```typescript
export const managementMenu = \[
  {
    label: 'GPS Devices',
    path: '/management/gps-devices',
    permission: 'GPS\_DEVICE\_VIEW'
  },
  {
    label: 'Tour Programs',
    path: '/management/tour-catalog',
    permission: 'TOUR\_PROGRAM\_VIEW'
  },
  {
    label: 'Audit Logs',
    path: '/management/audit-logs',
    permission: 'AUDIT\_LOG\_VIEW'
  }
];
```

##### ventourkid-mobile

```text
ventourkid-mobile/
├── pubspec.yaml
├── android/
├── ios/
├── lib/
│   ├── main.dart
│   ├── app/
│   │   ├── app.dart                 # MaterialApp and application theme
│   │   ├── router.dart              # GoRouter route table
│   │   ├── providers.dart           # Riverpod dependency-injection composition root
│   │   └── route_guards.dart        # Authentication/authorization guards
│   ├── core/
│   │   ├── config/                  # Environment and runtime configuration
│   │   ├── error/                   # Application-level failures
│   │   ├── network/                 # Dio client, interceptors and API errors
│   │   └── storage/
│   │       ├── token_storage.dart   # Storage abstraction
│   │       └── secure_token_storage.dart
│   ├── shared/
│   │   ├── theme/
│   │   └── widgets/
│   ├── features/
│   │   ├── auth/
│   │   │   ├── data/
│   │   │   │   ├── datasources/
│   │   │   │   ├── models/
│   │   │   │   └── repositories/
│   │   │   ├── domain/
│   │   │   │   ├── entities/
│   │   │   │   └── repositories/
│   │   │   └── presentation/
│   │   │       ├── viewmodels/
│   │   │       ├── widgets/
│   │   │       └── views/
│   │   ├── parent/
│   │   │   ├── data/
│   │   │   │   ├── datasources/
│   │   │   │   └── repositories/
│   │   │   ├── domain/
│   │   │   │   ├── entities/
│   │   │   │   └── repositories/
│   │   │   └── presentation/
│   │   │       ├── viewmodels/
│   │   │       └── views/
│   │   ├── profile/
│   │   ├── tour/
│   │   ├── child-linking/
│   │   ├── document/
│   │   ├── consent/
│   │   ├── attendance/
│   │   ├── tracking/
│   │   ├── incident/
│   │   ├── media/
│   │   ├── livestream/
│   │   ├── notification/
│   │   ├── offline-sync/
│   │   └── ai-assistant/
│   ├── management/
│   │   ├── field-checklist/
│   │   ├── tracker-replacement/
│   │   └── device-status/
│   └── assets/
├── test/
│   ├── features/                    # Repository/ViewModel unit tests
│   └── *_test.dart                  # Widget and integration-boundary tests
└── README.md
```

Mobile keeps most screens under `features/` because Parent, Teacher and Tour Guide are the primary mobile users. The mobile `management/` folder is intentionally small and only contains restricted internal field utilities, such as emergency tracker replacement or field device status. Full back-office management remains on the web portal.

Each mobile module that reads or writes data follows this internal structure:

```text
<module-name>/
├── data/
│   ├── datasources/      # Remote API and local persistence implementations
│   ├── models/           # JSON/cache DTOs and mapping logic
│   └── repositories/     # Implementations of domain repository contracts
├── domain/
│   ├── entities/         # Framework-independent business data
│   └── repositories/     # Abstract repository contracts
├── presentation/
│   ├── viewmodels/       # Riverpod state and UI use-case orchestration
│   ├── views/            # Route-level screens
│   └── widgets/          # Feature-scoped reusable widgets
└── routes.dart
```

MVVM and Repository Pattern are combined with the following dependency direction:

```text
View -> ViewModel -> Domain Repository Contract
                         ^
                         |
            Data Repository Implementation
                         |
            Remote/Local Data Source
```

|MVVM/Repository component|Responsibility|
|-|-|
|View|Renders immutable ViewModel state, owns ephemeral UI objects such as `TextEditingController`, focus nodes and animation controllers, and forwards user events.|
|ViewModel|Owns screen loading/data/error state, validates action preconditions when they are not purely visual and orchestrates repository calls. ViewModels are implemented with Riverpod `StateNotifierProvider`.|
|Domain entity|Represents framework-independent application data and business concepts.|
|Domain repository contract|Defines the data operations required by the application without selecting HTTP, database or secure-storage technologies.|
|Data repository implementation|Implements domain contracts, coordinates data sources, maps DTOs and converts infrastructure exceptions into application failures.|
|Remote/local data source|Performs one concrete I/O operation such as a Dio request, secure-storage access or local preview/cache read.|
|Data model|Represents API JSON or persisted records and performs transport-level mapping.|

The following rules apply:

* A View observes ViewModel state and must not call repositories, Dio, parse JSON, read secure storage or instantiate data sources directly.
* ViewModels may depend only on domain repository contracts and framework-neutral application failures; they must not know repository implementations or data sources.
* Domain code must not import Flutter, Dio, secure-storage plugins or concrete data implementations.
* Data repository implementations translate transport/storage errors into application failures and map DTOs to domain entities.
* `app/providers.dart` is the composition root. It binds repository contracts to implementations and injects ViewModels using Riverpod.
* Authentication token persistence belongs to `AuthRepositoryImpl`. The repository writes through the `TokenStorage` contract, whose production implementation uses Flutter Secure Storage.
* Route guards check session state through `AuthRepository`, not by reading secure storage directly.
* Preview, cache and fixture records belong to a local data source, never to a domain entity.
* A module that currently contains only static presentation or an empty route placeholder may omit `data/` and `domain/`. These layers are added when the module begins reading or writing data; empty repositories must not be created only to satisfy folder shape.

#### 1.3.2 Backend Package Diagram

```plantuml
@startuml VentourKids\_Backend\_Package\_Diagram
!theme plain
skinparam packageStyle rectangle
skinparam shadowing false

title ventourkid-api - Hybrid Feature and Management Structure

package "ventourkid-api" {
  package "common" {
    class ApiResponse
    class PageResponse
    class GlobalExceptionHandler
    class ValidationError
  }

  package "config" {
    class SecurityConfig
    class OpenApiConfig
    class WebMvcConfig
    class SchedulerConfig
  }

  package "security" {
    class JwtAuthenticationFilter
    class CurrentUserProvider
    class PermissionEvaluator
    class RequirePermission
  }

  package "features" {
    package "identity" {
      class AuthController
      class AuthService
      class JwtTokenProvider
    }
    package "profile" {
      class ProfileController
      class ProfileService
    }
    package "booking" {
      class TourRequestController
      class BookingController
      class BookingWorkflowService
    }
    package "tour" {
      class TourController
      class TourInformationService
      class TourHistoryService
    }
    package "roster" {
      class RosterController
      class StudentRosterService
      class ParentChildLinkService
    }
    package "document" {
      class DocumentController
      class DocumentService
    }
    package "consent" {
      class ConsentController
      class ConsentService
    }
    package "attendance" {
      class AttendanceController
      class ManualHeadcountService
      class FaceAttendanceService
    }
    package "tracking" {
      class TelemetryController
      class TrackingController
      class TrackingService
      class LocationSourceResolver
    }
    package "incident" {
      class IncidentController
      class IncidentService
      class MissingStudentEscalationService
    }
    package "media" {
      class MediaController
      class MediaTimelineService
    }
    package "livestream" {
      class LiveStreamController
      class LiveStreamService
    }
    package "notification" {
      class NotificationController
      class NotificationService
    }
    package "offline" {
      class OfflineSyncController
      class OfflineSyncService
    }
    package "aiassistant" {
      class AiQueryController
      class AiAssistantService
    }
  }

  package "management" {
    package "account" {
      class AccountManagementController
      class AccountManagementService
    }
    package "rolepermission" {
      class RolePermissionController
      class RolePermissionService
      class PermissionCatalogService
    }
    package "school" {
      class SchoolManagementController
      class SchoolManagementService
    }
    package "sales" {
      class LeadManagementController
      class ProposalManagementService
    }
    package "tourcatalog" {
      class TourProgramController
      class TourProgramService
    }
    package "destination" {
      class DestinationController
      class DestinationService
    }
    package "activity" {
      class ActivityTemplateController
      class ActivityTemplateService
    }
    package "transportsupplier" {
      class TransportSupplierController
      class TransportSupplierService
    }
    package "tourguide" {
      class TourGuideManagementController
      class TourGuideManagementService
    }
    package "gpsdevice" {
      class GpsDeviceController
      class GpsDeviceService
      class DeviceHealthService
    }
    package "contract" {
      class ContractManagementController
      class ContractManagementService
    }
    package "invoice" {
      class InvoiceManagementController
      class PaymentManagementService
    }
    package "operationplan" {
      class OperationPlanManagementController
      class OperationPlanApprovalService
    }
    package "mediareview" {
      class MediaReviewController
      class MediaReviewService
    }
    package "incidentreview" {
      class IncidentReviewController
      class IncidentReviewService
    }
    package "systemconfig" {
      class SystemConfigController
      class SystemConfigService
    }
    package "auditlog" {
      class AuditLogController
      class AuditLogService
    }
    package "report" {
      class ReportController
      class ReportService
    }
  }

  package "integration" {
    class MapClient
    class StorageClient
    class CompareFaceClient
    class LiveKitClient
    class OAuthClient
    class NotificationGateway
    class SearchClient
    class GeminiClient
  }
}

features ..> common
features ..> security
management ..> common
management ..> security
management ..> features : uses shared workflows
features ..> integration
management ..> integration

@enduml
```

#### 1.3.3 Web Package Diagram

```plantuml
@startuml VentourKids\_Web\_Package\_Diagram
!theme plain
skinparam packageStyle rectangle
skinparam shadowing false

title ventourkid-web - Feature Screens and Permission-driven Management Console

package "ventourkid-web/src" {
  package "app" {
    class App
    class Router
    class FeatureMenu
    class ManagementMenu
    class PermissionGuard
    class RoleBasedLayout
  }

  package "shared" {
    class ApiClient
    class DataTable
    class FormField
    class StatusBadge
    class MapView
    class FileUploader
    class PermissionButton
  }

  package "features" {
    package "identity" {
      class LoginPage
      class ActivateAccountPage
      class ResetPasswordPage
    }
    package "booking" {
      class TourRequestPage
      class BookingDetailPage
    }
    package "tour" {
      class TourInformationPage
      class TourHistoryPage
    }
    package "roster" {
      class StudentRosterPage
      class ParentChildLinkPage
    }
    package "document" {
      class DocumentSubmissionPage
      class DocumentStatusPage
    }
    package "consent" {
      class ConsentCenterPage
    }
    package "attendance" {
      class AttendanceStatusPage
      class ManualHeadcountPage
    }
    package "tracking" {
      class TrackingMapPage
      class LastKnownLocationPage
    }
    package "incident" {
      class IncidentReportPage
      class IncidentUpdatesPage
    }
    package "media" {
      class MediaTimelinePage
    }
    package "livestream" {
      class LiveStreamPage
    }
    package "notification" {
      class NotificationCenterPage
    }
    package "ai-assistant" {
      class AiAssistantPage
    }
  }

  package "management" {
    package "accounts" {
      class AccountListPage
      class AccountDetailPage
    }
    package "roles-permissions" {
      class RoleListPage
      class PermissionMatrixPage
    }
    package "schools" {
      class SchoolListPage
      class SchoolDetailPage
    }
    package "sales" {
      class LeadManagementPage
      class ProposalListPage
    }
    package "tour-catalog" {
      class TourProgramListPage
      class TourProgramEditorPage
    }
    package "destinations" {
      class DestinationListPage
    }
    package "activities" {
      class ActivityTemplateListPage
    }
    package "transport-suppliers" {
      class TransportSupplierListPage
    }
    package "tour-guides" {
      class TourGuideListPage
    }
    package "gps-devices" {
      class GpsDeviceListPage
      class DeviceHealthDashboardPage
    }
    package "contracts" {
      class ContractTrackingPage
    }
    package "invoices" {
      class InvoiceListPage
      class PaymentTrackingPage
    }
    package "operation-plans" {
      class OperationPlanBuilderPage
      class AssignmentBoardPage
      class LiveOperationsMonitorPage
    }
    package "media-review" {
      class MediaReviewQueuePage
    }
    package "incident-review" {
      class IncidentManagementPage
      class MissingStudentAlertPage
    }
    package "system-config" {
      class SystemConfigurationPage
      class NotificationRulesPage
    }
    package "audit-logs" {
      class AuditLogListPage
    }
    package "reports" {
      class ReportDashboardPage
      class ExportReportPage
    }
  }
}

app ..> shared
features ..> shared
management ..> shared
app ..> features
app ..> management
management ..> features : navigates to operational records

@enduml
```

#### 1.3.4 Mobile Package Diagram

```plantuml
@startuml VentourKids\_Mobile\_Package\_Diagram
!theme plain
skinparam packageStyle rectangle
skinparam shadowing false

title ventourkid-mobile - MVVM with Repository Pattern

package "ventourkid-mobile/lib" {
  package "app" {
    class App
    class AppRouter
    class RouteGuards
    class Providers <<composition root>>
  }

  package "core" {
    class DioClient
    interface TokenStorage
    class SecureTokenStorage
    class AppFailure
  }

  package "shared" {
    class AppButton
    class AppTextField
    class ErrorView
    class AppTheme
  }

  package "features" {
    package "auth" {
      package "presentation" as AuthPresentation {
        class LoginView
        class RegisterParentView
        class VerifyOtpView
        class AuthViewModel
        class AuthViewState
      }
      package "domain" as AuthDomain {
        interface AuthRepository
        class RegisterDraft
      }
      package "data" as AuthData {
        class AuthRepositoryImpl
        class AuthRemoteDataSource
        class AuthTokensModel
      }
    }
    package "parent" {
      package "presentation" as ParentPresentation {
        class ParentDashboardView
        class ParentDashboardViewModel
        class ParentDashboardViewState
      }
      package "domain" as ParentDomain {
        interface ParentDashboardRepository
        class ParentDashboardData
      }
      package "data" as ParentData {
        class ParentDashboardRepositoryImpl
        class ParentDashboardLocalDataSource
      }
    }
    package "profile" {
      class ProfileView
    }
    package "child-linking" {
      class ChildLinkingView
    }
    package "tour" {
      class ToursView
    }
    package "document" {
      class DocumentSubmissionView
    }
    package "consent" {
      class ConsentCenterView
    }
    package "attendance" {
      class AttendanceView
    }
    package "tracking" {
      class TrackingMapView
    }
    package "incident" {
      class IncidentReportView
    }
    package "media" {
      class MediaTimelineView
    }
    package "livestream" {
      class LiveStreamView
    }
    package "notification" {
      class NotificationCenterView
    }
    package "offline-sync" {
      class OfflineOperationQueue
    }
    package "ai-assistant" {
      class AiAssistantView
    }
  }

  package "management" {
    package "field-checklist" {
      class FieldChecklistView
    }
    package "tracker-replacement" {
      class TrackerReplacementView
    }
    package "device-status" {
      class DeviceStatusView
    }
  }
}

LoginView --> AuthViewModel
RegisterParentView --> AuthViewModel
VerifyOtpView --> AuthViewModel
AuthViewModel --> AuthRepository
AuthRepositoryImpl ..|> AuthRepository
AuthRepositoryImpl --> AuthRemoteDataSource
AuthRepositoryImpl --> TokenStorage

ParentDashboardView --> ParentDashboardViewModel
ParentDashboardViewModel --> ParentDashboardRepository
ParentDashboardRepositoryImpl ..|> ParentDashboardRepository
ParentDashboardRepositoryImpl --> ParentDashboardLocalDataSource

SecureTokenStorage ..|> TokenStorage
Providers ..> AuthRepositoryImpl : injects
Providers ..> ParentDashboardRepositoryImpl : injects
Providers ..> AuthViewModel : injects
Providers ..> ParentDashboardViewModel : injects
AppRouter --> RouteGuards
RouteGuards --> AuthRepository

@enduml
```

#### 1.3.5 Package Descriptions

|No.|Package|Type|Description|
|:-:|-|-|-|
|01|common / shared / core|Shared|Shared API response, components, utilities, exception handling, validation, storage, networking and synchronization support.|
|02|config|Backend shared|Framework, security, OpenAPI, CORS, storage, scheduler and infrastructure configuration.|
|03|security|Backend shared|JWT verification, current user resolution, permission evaluation and method-level permission annotations.|
|04|features/identity|Feature|Login, registration, activation, refresh token and OAuth handling.|
|05|features/profile|Feature|Current user profile viewing and permitted profile updates.|
|06|features/booking|Feature|School tour request, draft request, booking confirmation and booking detail workflow.|
|07|features/tour|Feature|Tour information, route progress, tour history and participant-facing tour visibility.|
|08|features/roster|Feature|Student roster, student list, assigned students and parent-child linking workflow.|
|09|features/document|Feature|Parent/school document upload, document status and document submission workflow.|
|10|features/consent|Feature|Consent center for face attendance, selected tracker, media/live stream and trip participation.|
|11|features/attendance|Feature|Manual headcount, face attendance support, attendance records and handover confirmation.|
|12|features/tracking|Feature|GPS/LBS telemetry ingestion, location processing, tracking map, last known location and tracking alerts.|
|13|features/incident|Feature|Incident reporting, incident update visibility and missing student escalation workflow.|
|14|features/media|Feature|Media upload, approved media timeline and authorized media viewing.|
|15|features/livestream|Feature|Controlled LiveKit session start, viewing and stream access validation.|
|16|features/notification|Feature|Notification center, delivery status and user-facing notification list.|
|17|features/offline or features/offline-sync|Feature|Offline field operation queue, local storage and synchronization when network returns.|
|18|features/aiassistant|Feature|Controlled Gemini Q\&A using approved and permission-filtered context.|
|19|management/account|Management|Internal account creation, lock/unlock, user status and account administration.|
|20|management/rolepermission|Management|Role, permission catalog, permission matrix and dynamic authorization configuration.|
|21|management/school|Management|School master data, school profile administration and school-side setup.|
|22|management/sales|Management|Lead, consultation, proposal and sales activity tracking for internal staff.|
|23|management/tourcatalog|Management|Tour program/package setup, publish status, pricing/reference data and catalog control.|
|24|management/destination|Management|Destination partner and venue master data.|
|25|management/activity|Management|Activity template and itinerary activity configuration.|
|26|management/transportsupplier|Management|Transport supplier, vehicle and driver master data.|
|27|management/tourguide|Management|Tour guide profile, availability and internal guide assignment support.|
|28|management/gpsdevice|Management|GPS/LBS device inventory, token status, assignment support and device health monitoring.|
|29|management/contract|Management|Signed contract tracking, contract evidence and commercial readiness status.|
|30|management/invoice|Management|Invoice, deposit/full payment, refund/adjustment and payment evidence tracking.|
|31|management/operationplan|Management|Operation plan builder, assignment board, itinerary preparation, checklist, approval and freeze.|
|32|management/mediareview|Management|Media review queue, removal/obscuring request and consent/privacy review.|
|33|management/incidentreview|Management|Incident monitoring, escalation, resolution and missing student command-center functions.|
|34|management/systemconfig|Management|System policy, notification rules, retention configuration, integration settings and operational thresholds.|
|35|management/auditlog|Management|Sensitive action logs, access logs, role changes, consent, tracking and incident audit trails.|
|36|management/report|Management|Operation reports, analytics dashboards, exports and post-tour evidence summaries.|
|37|integration|External adapter|External clients for map, storage, face matching, live stream, OAuth, notification, search and Gemini services.|

#### 1.3.6 Design Rationale for `management/`

|Design Point|Explanation|
|-|-|
|Avoid role-based folders|Admin, Sales Staff, Tour Manager and Tour Operator Staff may share the same management screens with different allowed actions. Role-based folders would duplicate pages and services.|
|Support dynamic permission|Permissions such as `GPS\_DEVICE\_VIEW` or `OPERATION\_PLAN\_APPROVE` decide screen/action visibility. Roles can be changed without moving code.|
|Separate product flow from back-office|Parent-facing and field-execution workflows stay in `features/`, while internal setup and administration stay in `management/`.|
|Reduce future refactoring|When the company adds a new internal role, the team only changes permission configuration and menu visibility.|
|Keep web as main management console|Full management modules are implemented in the web portal. Mobile only keeps limited field management utilities.|

\---

### 1.4 API Design

#### 1.4.1 API Style

* API style: REST JSON over HTTPS.
* Authentication: JWT access token + refresh token.
* Authorization: role and permission based access control.
* API version prefix: `/api/v1`.
* File upload: `multipart/form-data` for documents, face samples, incident evidence and media files.
* Device telemetry: token-based device API with stricter rate limits and replay protection.
* Realtime updates: WebSocket/SSE can be used for live operation dashboard, tracking and incident alerts.

#### 1.4.2 Common Response

```json
{
  "success": true,
  "code": "OK",
  "message": "Success",
  "data": {},
  "timestamp": "2026-06-15T10:00:00+07:00"
}
```

#### 1.4.3 API Endpoint Overview

API endpoints are separated into two groups:

* Product workflow endpoints use `/api/v1/...` and support direct business flows such as login, booking request, document submission, consent, attendance, tracking, incident, media and notifications.
* Internal management endpoints use `/api/v1/management/...` and are protected by dynamic permissions. These endpoints are not hard-coded to one role; any role can access them if assigned the required permission.

|Module|Method|Endpoint|Description|Access Control|
|-|:-:|-|-|-|
|Identity|POST|`/api/v1/auth/register`|Register account or accept invitation.|Guest/User|
|Identity|POST|`/api/v1/auth/login`|Login with email/password.|All|
|Identity|POST|`/api/v1/auth/refresh`|Refresh access token.|All|
|Identity|GET|`/api/v1/auth/oauth/{provider}/callback`|Google/Facebook OAuth callback.|All|
|Profile|GET|`/api/v1/profile/me`|View own profile.|Authenticated user|
|Profile|PATCH|`/api/v1/profile/me`|Update allowed profile fields.|Authenticated user|
|Booking|POST|`/api/v1/tour-requests`|Create official school-led tour request.|`TOUR\_REQUEST\_CREATE`|
|Booking|POST|`/api/v1/tour-requests/drafts`|Create draft request for school review.|`TOUR\_REQUEST\_DRAFT\_CREATE`|
|Booking|POST|`/api/v1/bookings/{id}/confirm`|Confirm booking.|`BOOKING\_CONFIRM`|
|Tour|GET|`/api/v1/tours/{id}`|View authorized tour information.|`TOUR\_VIEW`|
|Tour|GET|`/api/v1/tours/{id}/history`|View post-tour history within retention window.|`TOUR\_HISTORY\_VIEW`|
|Roster|POST|`/api/v1/tours/{tourId}/students/import`|Import student roster.|`ROSTER\_IMPORT`|
|Roster|GET|`/api/v1/tours/{tourId}/students`|View authorized student list.|`ROSTER\_VIEW`|
|Roster|POST|`/api/v1/parent-child-links`|Link parent to child by CCCD/fallback keys.|`CHILD\_LINK\_CREATE`|
|Document|POST|`/api/v1/students/{id}/documents`|Upload parent document.|`DOCUMENT\_UPLOAD`|
|Document|GET|`/api/v1/students/{id}/documents`|View document status.|`DOCUMENT\_STATUS\_VIEW`|
|Consent|POST|`/api/v1/students/{id}/consents`|Grant/revoke consent by scope.|`CONSENT\_UPDATE`|
|Attendance|POST|`/api/v1/attendance/sessions`|Start attendance/headcount session.|`ATTENDANCE\_SESSION\_CREATE`|
|Attendance|POST|`/api/v1/attendance/sessions/{id}/records`|Submit manual/face attendance result.|`ATTENDANCE\_RECORD\_CREATE`|
|Tracking|POST|`/api/v1/device-telemetry`|Ingest GPS/LBS device telemetry.|Device token|
|Tracking|GET|`/api/v1/tours/{id}/tracking/latest`|View latest tracking snapshot.|`TRACKING\_VIEW`|
|Incident|POST|`/api/v1/incidents`|Report incident.|`INCIDENT\_CREATE`|
|Incident|GET|`/api/v1/incidents/{id}`|View authorized incident detail.|`INCIDENT\_VIEW`|
|Media|POST|`/api/v1/tours/{id}/media`|Upload images/videos.|`MEDIA\_UPLOAD`|
|Media|GET|`/api/v1/tours/{id}/media`|View authorized media timeline.|`MEDIA\_VIEW`|
|Live Stream|POST|`/api/v1/live-streams`|Start controlled LiveKit session.|`LIVE\_STREAM\_START`|
|Live Stream|GET|`/api/v1/live-streams/{id}`|Watch authorized live stream session.|`LIVE\_STREAM\_VIEW`|
|Notification|GET|`/api/v1/notifications`|View notification center.|Authenticated user|
|AI Assistant|POST|`/api/v1/ai/query`|Ask controlled Gemini Q\&A.|`AI\_QUERY`|
|Offline Sync|POST|`/api/v1/offline/sync`|Sync offline field operations.|`OFFLINE\_SYNC`|

Management endpoints:

|Management Module|Method|Endpoint|Description|Required Permission|
|-|:-:|-|-|-|
|Account Management|GET|`/api/v1/management/accounts`|List/search user accounts.|`ACCOUNT\_VIEW`|
|Account Management|PATCH|`/api/v1/management/accounts/{id}/status`|Lock/unlock account.|`ACCOUNT\_STATUS\_UPDATE`|
|Role Permission Management|GET|`/api/v1/management/roles`|View roles and permission matrix.|`ROLE\_PERMISSION\_VIEW`|
|Role Permission Management|PATCH|`/api/v1/management/roles/{id}/permissions`|Update permissions assigned to a role.|`ROLE\_PERMISSION\_MANAGE`|
|School Management|POST|`/api/v1/management/schools`|Create or update school master profile.|`SCHOOL\_MANAGE`|
|Sales Management|POST|`/api/v1/management/leads`|Create school lead.|`SALES\_LEAD\_CREATE`|
|Sales Management|POST|`/api/v1/management/leads/{id}/notes`|Add consultation note.|`SALES\_NOTE\_CREATE`|
|Tour Catalog Management|POST|`/api/v1/management/tour-programs`|Create/update tour program.|`TOUR\_PROGRAM\_MANAGE`|
|Destination Management|POST|`/api/v1/management/destinations`|Create/update destination partner.|`DESTINATION\_MANAGE`|
|Activity Management|POST|`/api/v1/management/activities`|Create/update activity template.|`ACTIVITY\_MANAGE`|
|Transport Supplier Management|POST|`/api/v1/management/transport-suppliers`|Create/update transport supplier, vehicle and driver.|`TRANSPORT\_SUPPLIER\_MANAGE`|
|Tour Guide Management|POST|`/api/v1/management/tour-guides`|Create/update guide profile and availability.|`TOUR\_GUIDE\_MANAGE`|
|GPS Device Management|POST|`/api/v1/management/gps-devices`|Register GPS/LBS device.|`GPS\_DEVICE\_MANAGE`|
|GPS Device Management|GET|`/api/v1/management/gps-devices/health`|View device health dashboard.|`GPS\_DEVICE\_HEALTH\_VIEW`|
|GPS Device Management|POST|`/api/v1/management/tracker-assignments`|Assign group/vehicle/selected child tracker.|`GPS\_DEVICE\_ASSIGN`|
|Contract Management|POST|`/api/v1/management/bookings/{id}/contracts`|Upload signed contract.|`CONTRACT\_UPLOAD`|
|Invoice Management|POST|`/api/v1/management/bookings/{id}/invoices`|Create invoice.|`INVOICE\_CREATE`|
|Invoice Management|POST|`/api/v1/management/invoices/{id}/payments`|Record payment/refund evidence.|`PAYMENT\_RECORD`|
|Operation Plan Management|POST|`/api/v1/management/bookings/{id}/operation-plans`|Create operation plan.|`OPERATION\_PLAN\_CREATE`|
|Operation Plan Management|POST|`/api/v1/management/operation-plans/{id}/approve`|Approve operation plan.|`OPERATION\_PLAN\_APPROVE`|
|Operation Plan Management|POST|`/api/v1/management/operation-plans/{id}/freeze`|Freeze operation plan before departure.|`OPERATION\_PLAN\_FREEZE`|
|Media Review Management|PATCH|`/api/v1/management/media/{id}/review`|Approve, hide, remove or obscure media.|`MEDIA\_REVIEW`|
|Incident Review Management|PATCH|`/api/v1/management/incidents/{id}/status`|Acknowledge, escalate or resolve incident.|`INCIDENT\_REVIEW`|
|System Configuration|PATCH|`/api/v1/management/system-config/{key}`|Update system policy or threshold.|`SYSTEM\_CONFIG\_MANAGE`|
|Audit Log Management|GET|`/api/v1/management/audit-logs`|View sensitive audit logs.|`AUDIT\_LOG\_VIEW`|
|Report Management|GET|`/api/v1/management/reports/operations`|Generate or export operation report.|`REPORT\_EXPORT`|

\---

### 1.5 UI Flow Design

#### 1.5.1 Main End-to-End Workflow

```plantuml
@startuml VentourKids\_Main\_UI\_Flow
!theme plain
skinparam shadowing false

title Main UI Flow - School Booking to Tour Closure

start
:School Representative browses tour programs;
if (Need official tour request?) then (Yes)
  :Create Tour Request;
else (Sales-assisted)
  :Sales Staff creates lead and draft request;
endif
:Sales Staff tracks consultation / proposal / contract;
:Signed contract is uploaded;
:System creates Booking / Tour Instance;
:Tour Manager assigns Tour Operator Staff;
:School uploads roster and defines required documents;
:Parent / Teacher activates account;
:Parent links child, uploads documents and grants/revokes consent;
:Tour Operator prepares itinerary, attendance list and checklist;
:Tour Manager assigns guide, vehicle, group tracker and selected trackers;
:Tour Manager approves/freeze operation plan;
:Guide and Teacher perform departure headcount;
:System receives GPS/LBS telemetry during trip;
:Guide updates route progress, uploads media and reports incidents if any;
:Parent and School view authorized status, map, media and alerts;
if (Missing student / critical incident?) then (Yes)
  :System creates emergency escalation;
  :Tour Manager coordinates resolution;
endif
:Teacher/Guide confirms handover;
:Tour Manager closes tour and generates report;
:Post-tour history remains available within retention window;
stop
@enduml
```

#### 1.5.2 Permission-based Navigation Flow

```plantuml
@startuml VentourKids\_Permission\_Navigation\_Flow
!theme plain
skinparam shadowing false

title Permission-based Navigation Flow with Management Console

start
:User opens Web/Mobile app;
:Login / OAuth / Account activation;
:System loads user roles and permission set;
:System builds visible menu from permissions;

if (Platform?) then (Web)
  :Show feature pages allowed by permissions;
  if (Has management permissions?) then (Yes)
    :Show Management Console;
    :Management menu includes only permitted modules;
    if (Permission examples?) then (ACCOUNT\_VIEW)
      :Show Account Management;
    elseif (TOUR\_PROGRAM\_VIEW)
      :Show Tour Catalog Management;
    elseif (GPS\_DEVICE\_VIEW)
      :Show GPS Device Management;
    elseif (OPERATION\_PLAN\_APPROVE)
      :Show Operation Plan Approval;
    elseif (AUDIT\_LOG\_VIEW)
      :Show Audit Logs;
    else (Other permission)
      :Show corresponding management module;
    endif
  else (No)
    :Hide Management Console;
  endif
else (Mobile)
  :Show mobile feature pages allowed by permissions;
  if (Has field management permissions?) then (Yes)
    :Show limited field management utilities;
    :Tracker replacement / device status / field checklist;
  else (No)
    :Hide mobile management utilities;
  endif
endif

:User performs only actions allowed by permissions;
stop
@enduml
```

\---

## 2\. Database Design

### 2.1 Database Design Principles

|No.|Principle|Explanation|
|:-:|-|-|
|1|Preserve historical records|Accounts, bookings, attendance, incidents and telemetry should not be hard-deleted when they affect audit and reports.|
|2|Separate consent by scope|Face attendance, selected tracker, media/live stream and trip participation consent are independent records.|
|3|Separate telemetry from latest snapshot|Raw telemetry is append-only; latest tracking snapshot is optimized for dashboards.|
|4|Track status history|Important lifecycle changes for booking, invoice, operation plan, document, incident and tracker assignment are auditable.|
|5|Mask and protect child data|Child identity, CCCD/personal identifier, health notes, documents, face samples and location are permission-controlled and audit-logged.|
|6|Support offline sync|Offline field operations are stored as command records and reconciled during sync.|
|7|Use UUID primary keys|UUID avoids predictable identifiers and supports future distributed services.|

\---

### 2.2 Entity Relationship Diagram

```plantuml
@startuml VentourKids\_ERD
!theme plain
hide circle
skinparam linetype ortho
skinparam shadowing false
skinparam classAttributeIconSize 0

title VentourKids - Core Entity Relationship Diagram

entity users {
  \* id : UUID <<PK>>
  --
  email : varchar
  phone : varchar
  password\_hash : varchar
  full\_name : varchar
  status : enum
  created\_at : timestamp
}

entity roles {
  \* id : UUID <<PK>>
  --
  code : varchar
  name : varchar
}

entity user\_roles {
  \* user\_id : UUID <<PK,FK>>
  \* role\_id : UUID <<PK,FK>>
}

entity schools {
  \* id : UUID <<PK>>
  --
  name : varchar
  address : text
  contact\_phone : varchar
  status : enum
}

entity classes {
  \* id : UUID <<PK>>
  --
  school\_id : UUID <<FK>>
  name : varchar
  grade\_level : varchar
}

entity students {
  \* id : UUID <<PK>>
  --
  school\_id : UUID <<FK>>
  class\_id : UUID <<FK>>
  full\_name : varchar
  personal\_identifier\_hash : varchar
  date\_of\_birth : date
  status : enum
}

entity parent\_child\_links {
  \* id : UUID <<PK>>
  --
  parent\_user\_id : UUID <<FK>>
  student\_id : UUID <<FK>>
  link\_status : enum
  verified\_at : timestamp
}

entity health\_notes {
  \* id : UUID <<PK>>
  --
  student\_id : UUID <<FK>>
  created\_by : UUID <<FK>>
  note\_type : enum
  encrypted\_note : text
}

entity tour\_packages {
  \* id : UUID <<PK>>
  --
  name : varchar
  target\_grade : varchar
  status : enum
}

entity destinations {
  \* id : UUID <<PK>>
  --
  name : varchar
  address : text
  capacity : int
}

entity activities {
  \* id : UUID <<PK>>
  --
  destination\_id : UUID <<FK>>
  name : varchar
  duration\_minutes : int
}

entity tour\_requests {
  \* id : UUID <<PK>>
  --
  school\_id : UUID <<FK>>
  requested\_by : UUID <<FK>>
  package\_id : UUID <<FK>>
  expected\_student\_count : int
  desired\_date : date
  status : enum
}

entity bookings {
  \* id : UUID <<PK>>
  --
  tour\_request\_id : UUID <<FK>>
  school\_id : UUID <<FK>>
  status : enum
  confirmed\_at : timestamp
}

entity contracts {
  \* id : UUID <<PK>>
  --
  booking\_id : UUID <<FK>>
  file\_id : UUID <<FK>>
  signed\_at : timestamp
  status : enum
}

entity invoices {
  \* id : UUID <<PK>>
  --
  booking\_id : UUID <<FK>>
  amount : decimal
  due\_date : date
  status : enum
}

entity payments {
  \* id : UUID <<PK>>
  --
  invoice\_id : UUID <<FK>>
  amount : decimal
  method : varchar
  evidence\_file\_id : UUID <<FK>>
  status : enum
}

entity operation\_plans {
  \* id : UUID <<PK>>
  --
  booking\_id : UUID <<FK>>
  assigned\_operator\_id : UUID <<FK>>
  approved\_by : UUID <<FK>>
  status : enum
  frozen\_at : timestamp
}

entity itinerary\_items {
  \* id : UUID <<PK>>
  --
  operation\_plan\_id : UUID <<FK>>
  destination\_id : UUID <<FK>>
  activity\_id : UUID <<FK>>
  start\_time : timestamp
  end\_time : timestamp
}

entity tour\_groups {
  \* id : UUID <<PK>>
  --
  operation\_plan\_id : UUID <<FK>>
  name : varchar
  guide\_user\_id : UUID <<FK>>
  teacher\_user\_id : UUID <<FK>>
  vehicle\_id : UUID <<FK>>
}

entity group\_students {
  \* group\_id : UUID <<PK,FK>>
  \* student\_id : UUID <<PK,FK>>
}

entity transport\_providers {
  \* id : UUID <<PK>>
  --
  name : varchar
  contact\_phone : varchar
  status : enum
}

entity vehicles {
  \* id : UUID <<PK>>
  --
  provider\_id : UUID <<FK>>
  plate\_number : varchar
  driver\_name : varchar
  driver\_phone : varchar
}

entity documents {
  \* id : UUID <<PK>>
  --
  student\_id : UUID <<FK>>
  uploaded\_by : UUID <<FK>>
  file\_url : text
  document\_type : enum
  review\_status : enum
}

entity consents {
  \* id : UUID <<PK>>
  --
  student\_id : UUID <<FK>>
  parent\_user\_id : UUID <<FK>>
  scope : enum
  granted : boolean
  source : enum
  recorded\_at : timestamp
}

entity face\_enrollments {
  \* id : UUID <<PK>>
  --
  student\_id : UUID <<FK>>
  created\_by : UUID <<FK>>
  status : enum
}

entity attendance\_sessions {
  \* id : UUID <<PK>>
  --
  operation\_plan\_id : UUID <<FK>>
  checkpoint\_name : varchar
  session\_type : enum
  created\_by : UUID <<FK>>
}

entity attendance\_records {
  \* id : UUID <<PK>>
  --
  session\_id : UUID <<FK>>
  student\_id : UUID <<FK>>
  status : enum
  method : enum
  recorded\_by : UUID <<FK>>
}

entity gps\_devices {
  \* id : UUID <<PK>>
  --
  device\_code : varchar
  token\_hash : varchar
  device\_type : enum
  status : enum
}

entity tracker\_assignments {
  \* id : UUID <<PK>>
  --
  device\_id : UUID <<FK>>
  operation\_plan\_id : UUID <<FK>>
  target\_type : enum
  target\_id : UUID
  reason : text
  status : enum
}

entity telemetry\_events {
  \* id : UUID <<PK>>
  --
  device\_id : UUID <<FK>>
  assignment\_id : UUID <<FK>>
  source\_type : enum
  latitude : decimal
  longitude : decimal
  accuracy\_meters : decimal
  battery\_percent : int
  recorded\_at : timestamp
}

entity tracking\_alerts {
  \* id : UUID <<PK>>
  --
  assignment\_id : UUID <<FK>>
  alert\_type : enum
  severity : enum
  status : enum
}

entity incidents {
  \* id : UUID <<PK>>
  --
  operation\_plan\_id : UUID <<FK>>
  student\_id : UUID <<FK>>
  reported\_by : UUID <<FK>>
  severity : enum
  status : enum
}

entity media\_items {
  \* id : UUID <<PK>>
  --
  operation\_plan\_id : UUID <<FK>>
  uploaded\_by : UUID <<FK>>
  file\_url : text
  media\_type : enum
  visibility\_status : enum
}

entity live\_stream\_sessions {
  \* id : UUID <<PK>>
  --
  operation\_plan\_id : UUID <<FK>>
  started\_by : UUID <<FK>>
  livekit\_room\_id : varchar
  status : enum
}

entity notifications {
  \* id : UUID <<PK>>
  --
  recipient\_user\_id : UUID <<FK>>
  type : enum
  priority : enum
  delivery\_status : enum
}

entity offline\_operations {
  \* id : UUID <<PK>>
  --
  client\_operation\_id : varchar
  submitted\_by : UUID <<FK>>
  operation\_type : enum
  sync\_status : enum
}

entity audit\_logs {
  \* id : UUID <<PK>>
  --
  actor\_user\_id : UUID <<FK>>
  action : varchar
  target\_type : varchar
  target\_id : UUID
  created\_at : timestamp
}

users ||--o{ user\_roles
roles ||--o{ user\_roles
schools ||--o{ classes
schools ||--o{ students
classes ||--o{ students
users ||--o{ parent\_child\_links
students ||--o{ parent\_child\_links
students ||--o{ health\_notes
schools ||--o{ tour\_requests
tour\_packages ||--o{ tour\_requests
tour\_requests ||--o| bookings
bookings ||--o{ contracts
bookings ||--o{ invoices
invoices ||--o{ payments
bookings ||--o| operation\_plans
operation\_plans ||--o{ itinerary\_items
destinations ||--o{ activities
destinations ||--o{ itinerary\_items
activities ||--o{ itinerary\_items
operation\_plans ||--o{ tour\_groups
tour\_groups ||--o{ group\_students
students ||--o{ group\_students
transport\_providers ||--o{ vehicles
vehicles ||--o{ tour\_groups
students ||--o{ documents
students ||--o{ consents
students ||--o{ face\_enrollments
operation\_plans ||--o{ attendance\_sessions
attendance\_sessions ||--o{ attendance\_records
students ||--o{ attendance\_records
gps\_devices ||--o{ tracker\_assignments
operation\_plans ||--o{ tracker\_assignments
tracker\_assignments ||--o{ telemetry\_events
tracker\_assignments ||--o{ tracking\_alerts
operation\_plans ||--o{ incidents
students ||--o{ incidents
operation\_plans ||--o{ media\_items
operation\_plans ||--o{ live\_stream\_sessions
users ||--o{ notifications
users ||--o{ offline\_operations
users ||--o{ audit\_logs

@enduml
```

\---

### 2.3 Table Descriptions

|No.|Table|Description|
|:-:|-|-|
|01|users|Stores user account information. Primary key: `id`. Foreign keys: none. Sensitive fields: email/phone.|
|02|roles|Stores system roles such as Parent, Teacher, School Representative, Sales Staff, Tour Operator Staff, Tour Guide, Tour Manager and Admin. Primary key: `id`.|
|03|user\_roles|Maps users to roles. Primary keys: `user\_id`, `role\_id`. Foreign keys: `user\_id -> users.id`, `role\_id -> roles.id`.|
|04|schools|Stores school organization profiles. Primary key: `id`.|
|05|classes|Stores class/group structure under schools. Primary key: `id`. Foreign key: `school\_id -> schools.id`.|
|06|students|Stores student roster records owned by school context. Primary key: `id`. Foreign keys: `school\_id`, `class\_id`. Sensitive fields: personal identifier hash, DOB.|
|07|parent\_child\_links|Stores verified parent-child links. Primary key: `id`. Foreign keys: `parent\_user\_id -> users.id`, `student\_id -> students.id`.|
|08|health\_notes|Stores encrypted health/allergy/special care notes. Primary key: `id`. Foreign keys: `student\_id`, `created\_by`.|
|09|tour\_packages|Stores reusable tour package catalog. Primary key: `id`.|
|10|destinations|Stores destination/venue partner data. Primary key: `id`.|
|11|activities|Stores activities linked to destinations. Primary key: `id`. Foreign key: `destination\_id`.|
|12|tour\_requests|Stores official or draft school-led tour requests. Primary key: `id`. Foreign keys: `school\_id`, `requested\_by`, `package\_id`.|
|13|bookings|Stores confirmed booking/tour instance records. Primary key: `id`. Foreign keys: `tour\_request\_id`, `school\_id`.|
|14|contracts|Stores signed contract metadata. Primary key: `id`. Foreign keys: `booking\_id`, `file\_id`.|
|15|invoices|Stores invoice/deposit/full payment requirement. Primary key: `id`. Foreign key: `booking\_id`.|
|16|payments|Stores internal payment/refund tracking and evidence metadata. Primary key: `id`. Foreign keys: `invoice\_id`, `evidence\_file\_id`.|
|17|operation\_plans|Stores the approved operational plan for a confirmed booking. Primary key: `id`. Foreign keys: `booking\_id`, `assigned\_operator\_id`, `approved\_by`.|
|18|itinerary\_items|Stores detailed schedule items for each operation plan. Primary key: `id`. Foreign keys: `operation\_plan\_id`, `destination\_id`, `activity\_id`.|
|19|tour\_groups|Stores group/bus/guide/teacher assignment under operation plan. Primary key: `id`. Foreign keys: `operation\_plan\_id`, `guide\_user\_id`, `teacher\_user\_id`, `vehicle\_id`.|
|20|group\_students|Maps students to tour groups. Primary keys: `group\_id`, `student\_id`. Foreign keys: `group\_id`, `student\_id`.|
|21|transport\_providers|Stores transport partner records. Primary key: `id`.|
|22|vehicles|Stores vehicle and driver information. Primary key: `id`. Foreign key: `provider\_id`.|
|23|documents|Stores document upload and review metadata. Primary key: `id`. Foreign keys: `student\_id`, `uploaded\_by`.|
|24|consents|Stores separated consent scopes and grant/revoke history. Primary key: `id`. Foreign keys: `student\_id`, `parent\_user\_id`.|
|25|face\_enrollments|Stores face enrollment lifecycle for students with consent. Primary key: `id`. Foreign keys: `student\_id`, `created\_by`.|
|26|attendance\_sessions|Stores manual headcount or face attendance session at checkpoint/handover. Primary key: `id`. Foreign keys: `operation\_plan\_id`, `created\_by`.|
|27|attendance\_records|Stores per-student attendance result. Primary key: `id`. Foreign keys: `session\_id`, `student\_id`, `recorded\_by`.|
|28|gps\_devices|Stores registered GPS/LBS device identity and token hash. Primary key: `id`.|
|29|tracker\_assignments|Stores device assignment to group, vehicle, guide or selected child. Primary key: `id`. Foreign keys: `device\_id`, `operation\_plan\_id`.|
|30|telemetry\_events|Stores raw GPS/LBS/LastKnown telemetry events. Primary key: `id`. Foreign keys: `device\_id`, `assignment\_id`.|
|31|tracking\_alerts|Stores low battery, offline, timeout and abnormal movement alerts. Primary key: `id`. Foreign key: `assignment\_id`.|
|32|incidents|Stores incident and missing-student escalation records. Primary key: `id`. Foreign keys: `operation\_plan\_id`, `student\_id`, `reported\_by`.|
|33|media\_items|Stores approved/pending media timeline metadata. Primary key: `id`. Foreign keys: `operation\_plan\_id`, `uploaded\_by`.|
|34|live\_stream\_sessions|Stores LiveKit room/session metadata. Primary key: `id`. Foreign keys: `operation\_plan\_id`, `started\_by`.|
|35|notifications|Stores notification delivery status and fallback records. Primary key: `id`. Foreign key: `recipient\_user\_id`.|
|36|offline\_operations|Stores offline field operation commands for sync/reconciliation. Primary key: `id`. Foreign key: `submitted\_by`.|
|37|audit\_logs|Stores non-repudiation logs for sensitive actions. Primary key: `id`. Foreign key: `actor\_user\_id`.|

\---

## 3\. Detailed Design

### 3.1 Authentication, Account and RBAC

#### 3.1.1 Class Diagram

```plantuml
@startuml Auth\_RBAC\_Class\_Diagram
!theme plain
skinparam shadowing false
skinparam classAttributeIconSize 0

title Class Diagram - Authentication, Account and RBAC

class AuthController {
  +register(request)
  +login(request)
  +refresh(request)
  +logout(request)
  +oauthCallback(provider, code)
}

class AuthService {
  +register(command): UserDto
  +authenticate(command): TokenPair
  +refresh(refreshToken): TokenPair
  +logout(userId): void
}

class UserService {
  +getProfile(userId): UserProfileDto
  +updateProfile(userId, command): UserProfileDto
  +lockAccount(userId, reason): void
  +unlockAccount(userId, reason): void
}

class RoleService {
  +assignRole(userId, roleCode): void
  +removeRole(userId, roleCode): void
  +hasPermission(userId, permissionCode): boolean
}

class JwtTokenProvider {
  +generateAccessToken(user): String
  +generateRefreshToken(user): String
  +validate(token): JwtPrincipal
}

class RefreshTokenService {
  +store(userId, refreshToken): void
  +rotate(refreshToken): TokenPair
  +revoke(userId): void
}

class OAuthService {
  +buildLoginUrl(provider): String
  +handleCallback(provider, code): OAuthProfile
}

class AuditLogService {
  +log(actorId, action, targetType, targetId, metadata): void
}

class User {
  +UUID id
  +String email
  +String phone
  +String passwordHash
  +String fullName
  +AccountStatus status
}

class Role {
  +UUID id
  +String code
  +String name
}

class Permission {
  +UUID id
  +String code
  +String description
}

User "\*" -- "\*" Role : user\_roles
Role "\*" -- "\*" Permission : role\_permissions
AuthController --> AuthService
AuthService --> UserService
AuthService --> JwtTokenProvider
AuthService --> RefreshTokenService
AuthService --> OAuthService
UserService --> RoleService
UserService --> AuditLogService
RoleService --> AuditLogService

@enduml
```

#### 3.1.2 Login Sequence Diagram

```plantuml
@startuml Login\_Sequence\_Diagram
!theme plain
skinparam shadowing false

title Sequence Diagram - Login with Email/Password

actor User
boundary "Web/Mobile Client" as Client
control "AuthController" as Controller
control "AuthService" as AuthService
control "UserRepository" as UserRepo
control "PasswordEncoder" as Encoder
control "JwtTokenProvider" as Jwt
control "RefreshTokenService" as Refresh
control "AuditLogService" as Audit
database "PostgreSQL" as DB

User -> Client : Enter email/password
Client -> Controller : POST /api/v1/auth/login
Controller -> AuthService : authenticate(command)
AuthService -> UserRepo : findByEmail(email)
UserRepo -> DB : SELECT user, roles
DB --> UserRepo : user
UserRepo --> AuthService : user
AuthService -> Encoder : matches(rawPassword, hash)
Encoder --> AuthService : true
AuthService -> AuthService : verify account status
AuthService -> Jwt : generateAccessToken(user)
Jwt --> AuthService : accessToken
AuthService -> Refresh : store/rotate refresh token
Refresh --> AuthService : refreshToken
AuthService -> Audit : log LOGIN\_SUCCESS
Audit -> DB : INSERT audit\_logs
AuthService --> Controller : TokenPair + profile
Controller --> Client : 200 OK
Client --> User : Redirect to role dashboard

alt Invalid credentials
  AuthService -> Audit : log LOGIN\_FAILED
  AuthService --> Controller : AuthenticationException
  Controller --> Client : 401 MSG\_INVALID\_CREDENTIALS
end

alt Locked account
  AuthService -> Audit : log LOGIN\_DENIED\_LOCKED
  Controller --> Client : 403 ACCOUNT\_LOCKED
end

@enduml
```

#### 3.1.3 Account Lock/Unlock Sequence Diagram

```plantuml
@startuml Account\_Lock\_Sequence\_Diagram
!theme plain
skinparam shadowing false

title Sequence Diagram - Admin Lock/Unlock Account

actor Admin
boundary "Admin Web Portal" as Web
control "UserController" as Controller
control "UserService" as UserService
control "PermissionService" as Permission
control "SessionService" as Session
control "NotificationService" as Notification
control "AuditLogService" as Audit
database "PostgreSQL" as DB

Admin -> Web : Select Lock/Unlock account
Web -> Controller : PATCH /api/v1/admin/users/{id}/status
Controller -> Permission : check ADMIN\_ACCOUNT\_MANAGE
Permission --> Controller : allowed
Controller -> UserService : changeStatus(targetUserId, status, reason)
UserService -> DB : SELECT target user
DB --> UserService : user
UserService -> DB : UPDATE users.status
UserService -> Session : invalidateActiveSessions(targetUserId)
UserService -> Audit : log ACCOUNT\_STATUS\_CHANGED
Audit -> DB : INSERT audit\_logs
UserService -> Notification : send account status notification
Notification -> DB : INSERT notifications
UserService --> Controller : updated status
Controller --> Web : 200 OK
Web --> Admin : Display success

@enduml
```

\---

### 3.2 School-Led Sales, Booking, Contract and Payment

#### 3.2.1 Class Diagram

```plantuml
@startuml Booking\_Class\_Diagram
!theme plain
skinparam shadowing false
skinparam classAttributeIconSize 0

title Class Diagram - Sales, Booking, Contract and Payment

class LeadController
class TourRequestController
class BookingController
class ContractController
class InvoiceController

class LeadService {
  +createLead(command): LeadDto
  +updateLead(id, command): LeadDto
  +addConsultationNote(id, command): NoteDto
}

class TourRequestService {
  +createOfficialRequest(command): TourRequestDto
  +createDraftRequest(command): TourRequestDto
  +submitRequest(id): TourRequestDto
}

class BookingService {
  +confirmBooking(tourRequestId): BookingDto
  +createTourInstance(bookingId): BookingDto
  +getBookingDetail(id): BookingDetailDto
}

class ContractService {
  +uploadSignedContract(bookingId, file): ContractDto
  +verifyContract(id): ContractDto
}

class InvoiceService {
  +createInvoice(bookingId, command): InvoiceDto
  +recordPayment(invoiceId, command): PaymentDto
  +recordRefund(invoiceId, command): PaymentDto
}

class Lead
class ConsultationNote
class TourRequest
class Booking
class Contract
class Invoice
class Payment
class TourPackage
class School

LeadController --> LeadService
TourRequestController --> TourRequestService
BookingController --> BookingService
ContractController --> ContractService
InvoiceController --> InvoiceService
LeadService --> Lead
Lead "1" -- "\*" ConsultationNote
TourRequestService --> TourRequest
BookingService --> Booking
ContractService --> Contract
InvoiceService --> Invoice
InvoiceService --> Payment
School "1" -- "\*" Lead
School "1" -- "\*" TourRequest
TourPackage "1" -- "\*" TourRequest
TourRequest "1" -- "0..1" Booking
Booking "1" -- "0..\*" Contract
Booking "1" -- "0..\*" Invoice
Invoice "1" -- "0..\*" Payment

@enduml
```

#### 3.2.2 Booking Confirmation Sequence Diagram

```plantuml
@startuml Booking\_Confirmation\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - School Request to Confirmed Booking

actor "School Representative" as SchoolRep
actor "Sales Staff" as Sales
boundary "Web Portal" as Web
control "TourRequestController" as RequestController
control "TourRequestService" as RequestService
control "ProposalService" as ProposalService
control "BookingService" as BookingService
control "NotificationService" as Notification
control "AuditLogService" as Audit
database "PostgreSQL" as DB

SchoolRep -> Web : Create Tour Request
Web -> RequestController : POST /api/v1/tour-requests
RequestController -> RequestService : createOfficialRequest(command)
RequestService -> DB : INSERT tour\_requests(status=SUBMITTED)
RequestService -> Notification : notify Sales/Tour Manager
Notification -> DB : INSERT notifications
RequestService -> Audit : log TOUR\_REQUEST\_CREATED
RequestService --> RequestController : TourRequestDto
RequestController --> Web : 201 Created

Sales -> Web : Review request and prepare proposal
Web -> RequestController : PATCH /api/v1/tour-requests/{id}/proposal
RequestController -> ProposalService : createProposal(requestId)
ProposalService -> DB : INSERT proposal/quotation metadata
ProposalService -> Notification : notify School Representative

SchoolRep -> Web : Confirm proposal/booking
Web -> RequestController : POST /api/v1/tour-requests/{id}/confirm
RequestController -> BookingService : confirmBooking(requestId)
BookingService -> DB : UPDATE tour\_requests.status=CONFIRMED
BookingService -> DB : INSERT bookings(status=CONFIRMED)
BookingService -> Audit : log BOOKING\_CONFIRMED
BookingService -> Notification : notify Sales + Tour Manager
BookingService --> RequestController : BookingDto
RequestController --> Web : 200 OK

@enduml
```

#### 3.2.3 Contract and Payment Sequence Diagram

```plantuml
@startuml Contract\_Payment\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Upload Contract and Track Payment

actor "Sales Staff" as Sales
actor "Tour Manager" as Manager
boundary "Web Portal" as Web
control "ContractController" as ContractController
control "ContractService" as ContractService
control "InvoiceController" as InvoiceController
control "InvoiceService" as InvoiceService
control "StorageService" as Storage
control "NotificationService" as Notification
control "AuditLogService" as Audit
database "PostgreSQL" as DB
database "Object Storage" as ObjectStorage

Sales -> Web : Upload signed contract
Web -> ContractController : POST /bookings/{id}/contracts multipart
ContractController -> ContractService : uploadSignedContract(bookingId, file)
ContractService -> Storage : store(file, CONTRACT)
Storage -> ObjectStorage : upload file
ObjectStorage --> Storage : fileUrl
ContractService -> DB : INSERT contracts
ContractService -> Audit : log CONTRACT\_UPLOADED
ContractService -> Notification : notify Tour Manager
ContractController --> Web : ContractDto

Manager -> Web : Create invoice
Web -> InvoiceController : POST /bookings/{id}/invoices
InvoiceController -> InvoiceService : createInvoice(bookingId, command)
InvoiceService -> DB : INSERT invoices(status=ISSUED)
InvoiceService -> Notification : notify School/Sales
InvoiceController --> Web : InvoiceDto

Sales -> Web : Record payment evidence
Web -> InvoiceController : POST /invoices/{id}/payments
InvoiceController -> InvoiceService : recordPayment(invoiceId, command)
InvoiceService -> Storage : store(evidenceFile)
InvoiceService -> DB : INSERT payments
InvoiceService -> DB : UPDATE invoice balance/status
InvoiceService -> Audit : log PAYMENT\_RECORDED
InvoiceController --> Web : PaymentDto

@enduml
```

#### 3.2.4 Booking Status State Diagram

```plantuml
@startuml Booking\_Status\_State\_Diagram
!theme plain
skinparam shadowing false

title State Diagram - Booking Lifecycle

\[\*] --> DraftRequest
DraftRequest --> SubmittedRequest : School submits
SubmittedRequest --> ProposalPrepared : Sales prepares proposal
ProposalPrepared --> ConfirmedBooking : School confirms
ConfirmedBooking --> ContractSigned : Signed contract uploaded
ContractSigned --> OperationPlanning : Tour Manager assigns operator
OperationPlanning --> OperationApproved : Operation plan approved
OperationApproved --> OperationFrozen : Freeze before departure
OperationFrozen --> InProgress : Guide starts tour
InProgress --> Completed : Handover confirmed
Completed --> ClosedArchived : Report generated and archived

SubmittedRequest --> Cancelled : School cancels / rejected
ProposalPrepared --> Cancelled : Proposal rejected
ConfirmedBooking --> Cancelled : Cancel before operation freeze

Cancelled --> \[\*]
ClosedArchived --> \[\*]
@enduml
```

\---

### 3.3 Roster, Parent Linking, Documents and Consent

#### 3.3.1 Class Diagram

```plantuml
@startuml Roster\_Document\_Consent\_Class\_Diagram
!theme plain
skinparam shadowing false
skinparam classAttributeIconSize 0

title Class Diagram - Roster, Parent Linking, Documents and Consent

class StudentController
class ParentChildLinkController
class DocumentController
class ConsentController

class StudentService {
  +importRoster(tourId, file): ImportResult
  +updateStudent(id, command): StudentDto
  +getAssignedStudents(userId): List<StudentDto>
}

class ParentChildLinkService {
  +linkChild(parentId, command): ParentChildLinkDto
  +unlinkChild(parentId, studentId): void
  +verifyFallbackKeys(command): Student
}

class DocumentReviewService {
  +uploadDocument(studentId, file, type): DocumentDto
  +reviewDocument(documentId, decision): DocumentDto
  +getDocumentStatus(studentId): List<DocumentDto>
}

class ConsentService {
  +grantConsent(studentId, parentId, scope): ConsentDto
  +revokeConsent(studentId, parentId, scope): ConsentDto
  +hasConsent(studentId, scope): boolean
}

class PaperConsentService {
  +importPaperConsent(command): ConsentDto
}

class Student
class ParentChildLink
class Document
class Consent
class School
class User

StudentController --> StudentService
ParentChildLinkController --> ParentChildLinkService
DocumentController --> DocumentReviewService
ConsentController --> ConsentService
ConsentController --> PaperConsentService
StudentService --> Student
ParentChildLinkService --> ParentChildLink
DocumentReviewService --> Document
ConsentService --> Consent
PaperConsentService --> Consent
School "1" -- "\*" Student
User "1" -- "\*" ParentChildLink : parent
Student "1" -- "\*" ParentChildLink
Student "1" -- "\*" Document
Student "1" -- "\*" Consent

@enduml
```

#### 3.3.2 Parent Child Link and Document Upload Sequence Diagram

```plantuml
@startuml Parent\_Link\_Document\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Parent Links Child and Uploads Required Document

actor Parent
boundary "Mobile App" as Mobile
control "ParentChildLinkController" as LinkController
control "ParentChildLinkService" as LinkService
control "DocumentController" as DocumentController
control "DocumentReviewService" as DocumentService
control "StorageService" as Storage
control "NotificationService" as Notification
control "AuditLogService" as Audit
database "PostgreSQL" as DB
database "Object Storage" as ObjectStorage

Parent -> Mobile : Enter child CCCD/fallback keys
Mobile -> LinkController : POST /api/v1/parent-child-links
LinkController -> LinkService : linkChild(parentId, command)
LinkService -> DB : find student by hash/fallback keys
DB --> LinkService : matched student
LinkService -> DB : INSERT parent\_child\_links(status=VERIFIED)
LinkService -> Audit : log CHILD\_LINKED
LinkService --> LinkController : ParentChildLinkDto
LinkController --> Mobile : 201 Created

Parent -> Mobile : Upload required document
Mobile -> DocumentController : POST /students/{id}/documents multipart
DocumentController -> DocumentService : uploadDocument(studentId, file, type)
DocumentService -> Storage : store(file, DOCUMENT)
Storage -> ObjectStorage : upload
ObjectStorage --> Storage : fileUrl
DocumentService -> DB : INSERT documents(review\_status=PENDING)
DocumentService -> Notification : notify School Representative
DocumentService -> Audit : log DOCUMENT\_UPLOADED
DocumentController --> Mobile : DocumentDto

@enduml
```

#### 3.3.3 Consent Management Sequence Diagram

```plantuml
@startuml Consent\_Management\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Grant/Revoke Consent by Scope

actor Parent
boundary "Mobile App" as Mobile
control "ConsentController" as Controller
control "ConsentService" as Service
control "PolicyService" as Policy
control "AuditLogService" as Audit
control "NotificationService" as Notification
database "PostgreSQL" as DB

Parent -> Mobile : Select consent scope and decision
Mobile -> Controller : POST /students/{id}/consents
Controller -> Policy : verify parent-child link and scope
Policy --> Controller : allowed
Controller -> Service : grantOrRevoke(studentId, parentId, scope, granted)
Service -> DB : INSERT consent history record
Service -> Audit : log CONSENT\_CHANGED
Service -> Notification : notify School/Operation if needed
Service --> Controller : ConsentDto
Controller --> Mobile : 200 OK

note right of Service
Consent scopes are independent:
- FACE\_ATTENDANCE
- SELECTED\_TRACKER
- MEDIA\_LIVE\_STREAM
- TRIP\_PARTICIPATION
end note

@enduml
```

\---

### 3.4 Operation Planning and Resource Assignment

#### 3.4.1 Class Diagram

```plantuml
@startuml Operation\_Planning\_Class\_Diagram
!theme plain
skinparam shadowing false
skinparam classAttributeIconSize 0

title Class Diagram - Operation Planning and Resource Assignment

class OperationPlanController
class ItineraryController
class ResourceAssignmentController
class DeviceController

class OperationPlanService {
  +createPlan(bookingId): OperationPlanDto
  +approvePlan(planId): OperationPlanDto
  +freezePlan(planId): OperationPlanDto
  +validateReadiness(planId): ReadinessResult
}

class ItineraryService {
  +addItem(planId, command): ItineraryItemDto
  +updateItem(itemId, command): ItineraryItemDto
  +reorderItems(planId, itemIds): void
}

class ResourceAssignmentService {
  +assignOperator(planId, userId): void
  +assignGuide(groupId, userId): void
  +assignTeacher(groupId, userId): void
  +assignVehicle(groupId, vehicleId): void
}

class TrackerAssignmentService {
  +assignGroupTracker(planId, deviceId, target): TrackerAssignmentDto
  +assignSelectedChildTracker(planId, deviceId, studentId, reason): TrackerAssignmentDto
  +validateConsent(studentId): boolean
}

class OperationPlan
class ItineraryItem
class TourGroup
class Vehicle
class GPSDevice
class TrackerAssignment

OperationPlanController --> OperationPlanService
ItineraryController --> ItineraryService
ResourceAssignmentController --> ResourceAssignmentService
DeviceController --> TrackerAssignmentService
OperationPlanService --> OperationPlan
ItineraryService --> ItineraryItem
ResourceAssignmentService --> TourGroup
ResourceAssignmentService --> Vehicle
TrackerAssignmentService --> GPSDevice
TrackerAssignmentService --> TrackerAssignment
OperationPlan "1" -- "\*" ItineraryItem
OperationPlan "1" -- "\*" TourGroup
TourGroup "0..1" -- "1" Vehicle
OperationPlan "1" -- "\*" TrackerAssignment
GPSDevice "1" -- "\*" TrackerAssignment

@enduml
```

#### 3.4.2 Operation Plan Approval Sequence Diagram

```plantuml
@startuml Operation\_Plan\_Approval\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Prepare and Approve Operation Plan

actor "Tour Operator Staff" as Operator
actor "Tour Manager" as Manager
boundary "Web Portal" as Web
control "OperationPlanController" as Controller
control "OperationPlanService" as PlanService
control "ItineraryService" as Itinerary
control "ResourceAssignmentService" as Resource
control "TrackerAssignmentService" as Tracker
control "NotificationService" as Notification
control "AuditLogService" as Audit
database "PostgreSQL" as DB

Operator -> Web : Open assigned booking
Web -> Controller : POST /bookings/{id}/operation-plans
Controller -> PlanService : createPlan(bookingId)
PlanService -> DB : INSERT operation\_plans(status=DRAFT)

Operator -> Web : Add itinerary/checklist/groups
Web -> Controller : PUT /operation-plans/{id}/details
Controller -> Itinerary : save itinerary items
Itinerary -> DB : INSERT/UPDATE itinerary\_items
Controller -> Resource : save groups/preliminary resources
Resource -> DB : INSERT/UPDATE tour\_groups

Manager -> Web : Assign guide, vehicle, tracker
Web -> Controller : POST assignment APIs
Controller -> Resource : assignGuide/assignVehicle
Resource -> DB : UPDATE tour\_groups
Controller -> Tracker : assignGroupTracker / assignSelectedChildTracker
Tracker -> DB : INSERT tracker\_assignments

Manager -> Web : Approve operation plan
Web -> Controller : POST /operation-plans/{id}/approve
Controller -> PlanService : validateReadiness(planId)
PlanService -> DB : check roster, documents, consent, itinerary, vehicle, guide, tracker
DB --> PlanService : readiness data
PlanService -> DB : UPDATE operation\_plans(status=APPROVED)
PlanService -> Audit : log OPERATION\_APPROVED
PlanService -> Notification : notify School/Teacher/Guide/Parents
Controller --> Web : OperationPlanDto

@enduml
```

#### 3.4.3 Operation Plan State Diagram

```plantuml
@startuml Operation\_Plan\_State\_Diagram
!theme plain
skinparam shadowing false

title State Diagram - Operation Plan Lifecycle

\[\*] --> Draft
Draft --> InPreparation : Operator edits itinerary/resources
InPreparation --> ReadyForApproval : Checklist complete
ReadyForApproval --> Approved : Tour Manager approves
Approved --> Frozen : Operation freeze before departure
Frozen --> Active : Guide starts tour
Active --> Completed : Final handover confirmed
Completed --> Archived : Close tour and apply retention

ReadyForApproval --> InPreparation : Missing readiness item
Approved --> InPreparation : Manager requests change
Frozen --> Approved : Emergency unfreeze by Manager
Active --> IncidentOpen : Incident reported
IncidentOpen --> Active : Incident resolved / acknowledged

Archived --> \[\*]
@enduml
```

\---

### 3.5 Field Execution, Attendance and GPS/LBS Tracking

#### 3.5.1 Class Diagram

```plantuml
@startuml Field\_Tracking\_Class\_Diagram
!theme plain
skinparam shadowing false
skinparam classAttributeIconSize 0

title Class Diagram - Field Execution, Attendance and GPS/LBS Tracking

class AttendanceController
class TelemetryController
class TrackingDashboardController

class ManualHeadcountService {
  +startSession(planId, checkpoint): AttendanceSessionDto
  +recordStudentStatus(sessionId, studentId, status): AttendanceRecordDto
  +finalizeSession(sessionId): AttendanceSummaryDto
}

class FaceAttendanceService {
  +startFaceSession(planId): AttendanceSessionDto
  +submitFaceSample(sessionId, studentId, image): FaceMatchResult
  +recordMatchResult(result): AttendanceRecordDto
}

class TrackingService {
  +ingestTelemetry(deviceToken, payload): TelemetryAck
  +getLatestSnapshot(tourId, requester): TrackingSnapshot
  +resolveSource(payload): LocationSource
}

class LocationSourceResolver {
  +resolveGps(payload): Location
  +resolveLbs(payload): Location
  +useLastKnown(deviceId): Location
}

class TrackingAlertService {
  +evaluateBattery(event): Alert?
  +evaluateOfflineTimeout(assignment): Alert?
  +createAlert(type, severity): TrackingAlert
}

class AttendanceSession
class AttendanceRecord
class GPSDevice
class TrackerAssignment
class TelemetryEvent
class TrackingAlert

AttendanceController --> ManualHeadcountService
AttendanceController --> FaceAttendanceService
TelemetryController --> TrackingService
TrackingDashboardController --> TrackingService
TrackingService --> LocationSourceResolver
TrackingService --> TrackingAlertService
ManualHeadcountService --> AttendanceSession
ManualHeadcountService --> AttendanceRecord
FaceAttendanceService --> AttendanceRecord
TrackingService --> GPSDevice
TrackingService --> TrackerAssignment
TrackingService --> TelemetryEvent
TrackingAlertService --> TrackingAlert

GPSDevice "1" -- "\*" TrackerAssignment
TrackerAssignment "1" -- "\*" TelemetryEvent
TrackerAssignment "1" -- "\*" TrackingAlert
AttendanceSession "1" -- "\*" AttendanceRecord

@enduml
```

#### 3.5.2 Manual Attendance Sequence Diagram

```plantuml
@startuml Manual\_Attendance\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Manual Headcount at Checkpoint

actor "Teacher / Tour Guide" as FieldUser
boundary "Mobile App" as Mobile
control "AttendanceController" as Controller
control "ManualHeadcountService" as Attendance
control "OperationPlanService" as PlanService
control "NotificationService" as Notification
control "AuditLogService" as Audit
database "PostgreSQL" as DB
database "Offline Local Storage" as LocalDB

FieldUser -> Mobile : Open checkpoint attendance
Mobile -> Mobile : Check network status

alt Online
  Mobile -> Controller : POST /attendance/sessions
  Controller -> PlanService : verify assignment and active tour
  PlanService --> Controller : allowed
  Controller -> Attendance : startSession(planId, checkpoint)
  Attendance -> DB : INSERT attendance\_sessions
  Controller --> Mobile : sessionId
  FieldUser -> Mobile : Mark present/absent/late for students
  Mobile -> Controller : POST /attendance/sessions/{id}/records
  Controller -> Attendance : recordStudentStatus(...)
  Attendance -> DB : INSERT attendance\_records
  Attendance -> Audit : log ATTENDANCE\_RECORDED
  Attendance -> Notification : notify manager if missing/abnormal
  Controller --> Mobile : AttendanceSummary
else Offline
  Mobile -> LocalDB : Save offline attendance command
  Mobile --> FieldUser : Saved locally, will sync later
end

@enduml
```

#### 3.5.3 GPS/LBS Telemetry Ingestion Sequence Diagram

```plantuml
@startuml Telemetry\_Ingestion\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - GPS/LBS Device Telemetry Ingestion

actor "GPS/LBS Device" as Device
control "TelemetryController" as Controller
control "DeviceAuthService" as DeviceAuth
control "TrackingService" as Tracking
control "LocationSourceResolver" as Resolver
control "TrackingAlertService" as Alert
control "NotificationService" as Notification
control "RealtimePublisher" as Realtime
database "PostgreSQL" as DB
database "Redis Latest Snapshot" as Redis

Device -> Controller : POST /api/v1/device-telemetry\\nAuthorization: Device token
Controller -> DeviceAuth : verifyToken(deviceCode, token)
DeviceAuth -> DB : SELECT gps\_devices
DB --> DeviceAuth : active device
DeviceAuth --> Controller : verified
Controller -> Tracking : ingestTelemetry(device, payload)
Tracking -> DB : find active tracker\_assignment
DB --> Tracking : assignment
Tracking -> Resolver : resolveSource(payload)

alt GPS available
  Resolver --> Tracking : Location(source=GPS, accuracy)
else LBS available
  Resolver --> Tracking : Location(source=LBS, confidence)
else no new fix
  Resolver -> DB : load last telemetry event
  Resolver --> Tracking : Location(source=LAST\_KNOWN)
end

Tracking -> DB : INSERT telemetry\_events
Tracking -> Redis : UPDATE latest\_tracking\_snapshot
Tracking -> Alert : evaluateBattery/offline/timeout(event)

alt Alert created
  Alert -> DB : INSERT tracking\_alerts
  Alert -> Notification : notify Manager/Guide/Teacher
end

Tracking -> Realtime : publish tracking update
Tracking --> Controller : ACK
Controller --> Device : 202 Accepted

@enduml
```

\---

### 3.6 Incident, Notification and Offline Synchronization

#### 3.6.1 Class Diagram

```plantuml
@startuml Incident\_Notification\_Offline\_Class\_Diagram
!theme plain
skinparam shadowing false
skinparam classAttributeIconSize 0

title Class Diagram - Incident, Notification and Offline Sync

class IncidentController
class OfflineSyncController
class NotificationController

class IncidentService {
  +reportIncident(command): IncidentDto
  +updateStatus(id, status): IncidentDto
  +attachEvidence(id, file): IncidentEvidenceDto
}

class MissingStudentService {
  +createMissingStudentCase(studentId, context): IncidentDto
  +buildEmergencyContext(studentId, planId): MissingStudentContext
  +escalateIfTimeout(incidentId): void
  +markStudentFound(incidentId): void
}

class OfflineSyncService {
  +sync(commandBatch): SyncResult
  +detectConflict(command): ConflictResult
  +resolveConflict(conflictId, decision): void
}

class NotificationService {
  +createNotification(command): NotificationDto
  +dispatch(notification): DeliveryResult
  +retryFailed(notificationId): void
}

class NotificationDispatcher {
  +sendPush(notification)
  +sendEmail(notification)
  +sendSms(notification)
}

class Incident
class Notification
class OfflineOperation
class AuditLog

IncidentController --> IncidentService
IncidentService --> MissingStudentService
IncidentService --> NotificationService
OfflineSyncController --> OfflineSyncService
OfflineSyncService --> IncidentService
OfflineSyncService --> NotificationService
NotificationController --> NotificationService
NotificationService --> NotificationDispatcher
IncidentService --> Incident
OfflineSyncService --> OfflineOperation
NotificationService --> Notification
IncidentService --> AuditLog

@enduml
```

#### 3.6.2 Missing Student Escalation Sequence Diagram

```plantuml
@startuml Missing\_Student\_Escalation\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Missing Student Escalation

actor "Teacher / Tour Guide" as FieldUser
actor "Tour Manager" as Manager
boundary "Mobile App" as Mobile
control "IncidentController" as Controller
control "MissingStudentService" as MissingService
control "AttendanceService" as Attendance
control "TrackingService" as Tracking
control "NotificationService" as Notification
control "AuditLogService" as Audit
database "PostgreSQL" as DB

FieldUser -> Mobile : Mark student as missing
Mobile -> Controller : POST /api/v1/incidents {type=MISSING\_STUDENT}
Controller -> MissingService : createMissingStudentCase(studentId, planId)
MissingService -> Attendance : getLastAttendance(studentId, planId)
Attendance -> DB : SELECT attendance\_records
DB --> Attendance : last attendance
MissingService -> Tracking : getLatestStudentOrGroupLocation(studentId, planId)
Tracking -> DB : SELECT latest telemetry / assignment
DB --> Tracking : last location snapshot
MissingService -> DB : INSERT incidents(status=OPEN, severity=CRITICAL)
MissingService -> Audit : log MISSING\_STUDENT\_CREATED
MissingService -> Notification : send critical push + fallback email/SMS
Notification -> DB : INSERT notifications + delivery logs
Controller --> Mobile : IncidentDto with emergency context
Notification --> Manager : Critical alert
Manager -> Controller : PATCH /incidents/{id}/status ACKNOWLEDGED
Controller -> MissingService : acknowledge incident
MissingService -> DB : UPDATE incident status

alt Not resolved after configured timer
  MissingService -> MissingService : escalateIfTimeout()
  MissingService -> Notification : send escalation notification
  MissingService -> DB : UPDATE severity/escalation level
end

alt Student found
  Manager -> Controller : PATCH /incidents/{id}/status RESOLVED
  Controller -> MissingService : markStudentFound()
  MissingService -> DB : UPDATE incident status=RESOLVED
  MissingService -> Notification : notify field team and school
end

@enduml
```

#### 3.6.3 Offline Sync Sequence Diagram

```plantuml
@startuml Offline\_Sync\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Offline Field Operation Sync

actor "Teacher / Tour Guide" as FieldUser
boundary "Mobile App" as Mobile
entity "Offline Local Storage" as LocalDB
control "OfflineSyncController" as Controller
control "OfflineSyncService" as SyncService
control "AttendanceService" as Attendance
control "IncidentService" as Incident
control "TrackerAssignmentService" as Tracker
control "NotificationService" as Notification
database "PostgreSQL" as DB

FieldUser -> Mobile : Record attendance/incident/tracker replacement offline
Mobile -> LocalDB : Save command with clientOperationId

... Network restored ...

Mobile -> LocalDB : Load unsynced commands
Mobile -> Controller : POST /api/v1/offline-sync/batch
Controller -> SyncService : sync(commandBatch)
loop For each command
  SyncService -> DB : check duplicate clientOperationId
  alt Duplicate
    SyncService -> SyncService : skip idempotently
  else Attendance command
    SyncService -> Attendance : apply command
    Attendance -> DB : INSERT attendance record
  else Incident command
    SyncService -> Incident : report incident
    Incident -> DB : INSERT incident
  else Tracker replacement command
    SyncService -> Tracker : apply replacement or create conflict
    Tracker -> DB : INSERT/UPDATE assignment
  end
end
SyncService -> Notification : notify related users after successful sync
SyncService --> Controller : SyncResult
Controller --> Mobile : synced/conflict list
Mobile -> LocalDB : mark synced or conflict

@enduml
```

#### 3.6.4 Incident State Diagram

```plantuml
@startuml Incident\_State\_Diagram
!theme plain
skinparam shadowing false

title State Diagram - Incident Lifecycle

\[\*] --> Reported
Reported --> Acknowledged : Tour Manager acknowledges
Acknowledged --> InProgress : Response started
InProgress --> Escalated : Timeout / severity raised
Escalated --> InProgress : Response continues
InProgress --> Resolved : Issue solved
Resolved --> Closed : Evidence and summary completed
Reported --> Rejected : Invalid/duplicate report
Acknowledged --> Rejected : False alarm confirmed
Closed --> \[\*]
Rejected --> \[\*]
@enduml
```

\---

### 3.7 Media Timeline, Live Stream and AI Assistant

#### 3.7.1 Class Diagram

```plantuml
@startuml Media\_Live\_AI\_Class\_Diagram
!theme plain
skinparam shadowing false
skinparam classAttributeIconSize 0

title Class Diagram - Media, Live Stream and AI Assistant

class MediaController
class LiveStreamController
class AiAssistantController

class MediaService {
  +uploadMedia(planId, file, metadata): MediaItemDto
  +getAuthorizedTimeline(userId, planId): List<MediaItemDto>
  +requestReview(mediaId, reason): MediaReviewDto
}

class MediaPolicyService {
  +canUpload(userId, planId): boolean
  +canView(userId, mediaId): boolean
  +checkConsentForVisibleStudents(mediaId): boolean
}

class LiveStreamService {
  +startSession(planId, activityId, guideId): LiveStreamSessionDto
  +stopSession(sessionId): void
  +getAuthorizedJoinToken(userId, sessionId): String
}

class AiAssistantService {
  +answer(userId, question): AiAnswerDto
}

class AiContextBuilder {
  +buildAuthorizedContext(userId, question): ContextBundle
}

class AiGuardrailService {
  +validateSources(context): boolean
  +filterUnsafeOutput(answer): AiAnswerDto
}

class MediaItem
class LiveStreamSession
class Consent
class AiQueryLog

MediaController --> MediaService
MediaService --> MediaPolicyService
MediaService --> MediaItem
MediaPolicyService --> Consent
LiveStreamController --> LiveStreamService
LiveStreamService --> MediaPolicyService
LiveStreamService --> LiveStreamSession
AiAssistantController --> AiAssistantService
AiAssistantService --> AiContextBuilder
AiAssistantService --> AiGuardrailService
AiAssistantService --> AiQueryLog

@enduml
```

#### 3.7.2 Media Upload and Parent Timeline Sequence Diagram

```plantuml
@startuml Media\_Timeline\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Upload Media and View Authorized Timeline

actor "Tour Guide" as Guide
actor Parent
boundary "Guide Mobile App" as GuideApp
boundary "Parent Mobile App" as ParentApp
control "MediaController" as Controller
control "MediaService" as Media
control "MediaPolicyService" as Policy
control "StorageService" as Storage
control "NotificationService" as Notification
control "AuditLogService" as Audit
database "Object Storage" as ObjectStorage
database "PostgreSQL" as DB

Guide -> GuideApp : Upload image/video
GuideApp -> Controller : POST /api/v1/tours/{id}/media multipart
Controller -> Policy : canUpload(guideId, planId)
Policy --> Controller : allowed
Controller -> Media : uploadMedia(planId, file, metadata)
Media -> Storage : store(file, MEDIA)
Storage -> ObjectStorage : upload
ObjectStorage --> Storage : mediaUrl
Media -> DB : INSERT media\_items(status=PENDING\_OR\_APPROVED)
Media -> Audit : log MEDIA\_UPLOADED
Media -> Notification : notify authorized parents/school if approved
Controller --> GuideApp : MediaItemDto

Parent -> ParentApp : Open media timeline
ParentApp -> Controller : GET /api/v1/tours/{id}/media
Controller -> Media : getAuthorizedTimeline(parentId, planId)
Media -> Policy : verify parent-child link, tour access, consent and retention
Policy -> DB : SELECT links, consents, media visibility
DB --> Policy : allowed scope
Policy --> Media : allowed media IDs
Media -> DB : SELECT media\_items
Media --> Controller : List<MediaItemDto>
Controller --> ParentApp : Authorized media timeline

@enduml
```

#### 3.7.3 Live Stream Start and Watch Sequence Diagram

```plantuml
@startuml Live\_Stream\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Controlled Live Stream

actor "Tour Guide" as Guide
actor Parent
boundary "Guide Mobile App" as GuideApp
boundary "Parent Mobile App" as ParentApp
control "LiveStreamController" as Controller
control "LiveStreamService" as LiveService
control "MediaPolicyService" as Policy
control "LiveKitClient" as LiveKit
control "NotificationService" as Notification
database "PostgreSQL" as DB

Guide -> GuideApp : Start live stream for activity/group
GuideApp -> Controller : POST /api/v1/live-streams
Controller -> Policy : check activity/group eligibility and media consent
Policy -> DB : SELECT operation, group, consents
DB --> Policy : policy result

alt Allowed
  Controller -> LiveService : startSession(planId, activityId, guideId)
  LiveService -> LiveKit : createRoom()
  LiveKit --> LiveService : roomId + hostToken
  LiveService -> DB : INSERT live\_stream\_sessions(status=LIVE)
  LiveService -> Notification : send live stream alert to authorized viewers
  Controller --> GuideApp : hostToken
else Not allowed
  Controller --> GuideApp : 403 CONSENT\_OR\_POLICY\_DENIED
end

Parent -> ParentApp : Tap live stream notification
ParentApp -> Controller : GET /api/v1/live-streams/{id}/join-token
Controller -> Policy : verify parent-child link, consent and tour visibility
Policy --> Controller : allowed
Controller -> LiveService : getAuthorizedJoinToken(parentId, sessionId)
LiveService -> LiveKit : createViewerToken(roomId, parentId)
LiveKit --> LiveService : viewerToken
Controller --> ParentApp : viewerToken
ParentApp -> LiveKit : Join room

@enduml
```

#### 3.7.4 AI Assistant Sequence Diagram

```plantuml
@startuml AI\_Assistant\_Sequence
!theme plain
skinparam shadowing false

title Sequence Diagram - Controlled Gemini Q\&A

actor User
boundary "Web/Mobile Client" as Client
control "AiAssistantController" as Controller
control "AiAssistantService" as AIService
control "AiContextBuilder" as ContextBuilder
control "AiGuardrailService" as Guardrail
control "GeminiClient" as Gemini
control "AuditLogService" as Audit
database "PostgreSQL" as DB
database "Elasticsearch" as ES

User -> Client : Ask approved tour question
Client -> Controller : POST /api/v1/ai/query
Controller -> AIService : answer(userId, question)
AIService -> ContextBuilder : buildAuthorizedContext(userId, question)
ContextBuilder -> DB : load role, assignment, tour visibility
ContextBuilder -> ES : search approved FAQs/tour/package/policy snippets
ES --> ContextBuilder : authorized snippets
DB --> ContextBuilder : user scope
ContextBuilder --> AIService : ContextBundle
AIService -> Guardrail : validateSources(context)

alt Enough authorized context
  AIService -> Gemini : generateAnswer(question, context)
  Gemini --> AIService : answer + source references
  AIService -> Guardrail : filterUnsafeOutput(answer)
  Guardrail --> AIService : safe answer
  AIService -> Audit : log AI\_QUERY
  AIService --> Controller : AiAnswerDto
  Controller --> Client : answer + source boundary
else Insufficient context
  AIService --> Controller : safe fallback: contact School/Guide/Manager
  Controller --> Client : fallback answer
end

@enduml
```

\---

## 4\. Deployment and Runtime View

### 4.1 Deployment Diagram

```plantuml
@startuml Deployment\_Diagram
!theme plain
skinparam shadowing false
skinparam componentStyle rectangle

title Deployment Diagram - Demo / MVP Environment

node "User Devices" {
  artifact "Browser\\nChrome/Edge/Safari" as Browser
  artifact "Android phone\\nMobile App/PWA" as Phone
  artifact "GPS/LBS Tracker\\nA7680C/ESP32 prototype" as Tracker
}

node "Application Server / VPS" {
  component "Nginx\\nReverse Proxy" as Nginx
  component "Web Static Build\\nReact/Vite" as WebBuild
  component "Spring Boot Backend\\nJava 17" as Backend
  component "Flyway Migration" as Flyway
}

node "Data Services" {
  database "PostgreSQL" as PG
  database "Redis" as Redis
  database "Elasticsearch" as ES
}

cloud "External SaaS / APIs" {
  database "Cloudinary/S3" as Storage
  component "TrackAsia Map" as Map
  component "CompareFace" as Face
  component "LiveKit" as LiveKit
  component "Google/Facebook OAuth" as OAuth
  component "Gmail/Push/SMS" as Noti
  component "Gemini" as Gemini
}

Browser --> Nginx : HTTPS
Phone --> Nginx : HTTPS
Tracker --> Nginx : HTTPS telemetry
Nginx --> WebBuild : static assets
Nginx --> Backend : /api, /ws
Backend --> Flyway
Flyway --> PG
Backend --> PG
Backend --> Redis
Backend --> ES
Backend --> Storage
Backend --> Map
Backend --> Face
Backend --> LiveKit
Backend --> OAuth
Backend --> Noti
Backend --> Gemini

@enduml
```

### 4.2 Runtime Configuration

|Area|Design|
|-|-|
|Backend runtime|Java 17, Spring Boot, Maven/Gradle, Docker-ready.|
|Frontend runtime|React/Vite static build served by Nginx or CDN.|
|Mobile runtime|Flutter Android-first app/PWA client, with local offline storage for field actions.|
|Database migration|Flyway versioned SQL scripts under `src/main/resources/db/migration`.|
|Secrets|Environment variables or secret manager for JWT keys, DB credentials, OAuth secrets, storage keys and external API tokens.|
|Logging|Structured logs for request id, actor id, target id, operation type and error code. Sensitive values must be masked.|
|Demo fallback|Mock modes for map, face matching, storage, notification, search, AI and telemetry replay.|

\---

## 5\. Security, Privacy and Audit Design

### 5.1 Security Controls

|No.|Control|Design|
|:-:|-|-|
|1|Authentication|JWT access token, refresh token rotation, optional OAuth login.|
|2|Authorization|Role-based access control and object-level ownership checks, especially parent-child link and school/tour assignment.|
|3|Device security|GPS/LBS devices use token-based authentication, token hash storage and active assignment validation.|
|4|Sensitive data protection|CCCD/personal identifier stored as hash or encrypted value. Health notes, biometric metadata and documents require restricted access.|
|5|Consent enforcement|Face, selected tracker, media and live stream functions call ConsentService/PolicyService before execution.|
|6|File access|File URLs should be signed/temporary or proxied through permission-checking backend endpoints.|
|7|Audit logging|Account status changes, role changes, parent-child link, document review, consent changes, tracker assignment, attendance, incidents, media review and AI query are logged.|
|8|Offline sync integrity|Commands include client operation ID for idempotency and conflict detection.|
|9|AI boundary|AI context is built server-side from authorized sources only. Insufficient context returns safe fallback.|
|10|Retention|Post-tour history, live stream recording metadata, documents and location history follow configured retention rules.|

### 5.2 Audit Log Events

|Event|Actor|Target|Purpose|
|-|-|-|-|
|LOGIN\_SUCCESS / LOGIN\_FAILED|User|Account|Security monitoring.|
|ACCOUNT\_STATUS\_CHANGED|Admin|User|Track lock/unlock and status changes.|
|ROLE\_PERMISSION\_CHANGED|Admin|User/Role|RBAC accountability.|
|CHILD\_LINKED / CHILD\_UNLINKED|Parent|Student|Parent-child relationship traceability.|
|DOCUMENT\_UPLOADED / DOCUMENT\_REVIEWED|Parent/School|Document|Evidence and approval traceability.|
|CONSENT\_CHANGED|Parent/School/Teacher delegated|Consent|Privacy/legal traceability.|
|OPERATION\_APPROVED / OPERATION\_FROZEN|Tour Manager|Operation Plan|Operational readiness accountability.|
|TRACKER\_ASSIGNED / TRACKER\_REPLACED|Tour Manager/Guide|Device Assignment|Device safety traceability.|
|TELEMETRY\_ALERT\_CREATED|System|Tracker Assignment|Device health and safety monitoring.|
|ATTENDANCE\_RECORDED|Teacher/Guide|Attendance Session|Safety confirmation.|
|INCIDENT\_REPORTED / INCIDENT\_RESOLVED|Teacher/Guide/Manager|Incident|Emergency handling.|
|MEDIA\_UPLOADED / MEDIA\_REVIEWED|Guide/School/Admin|Media|Privacy and media governance.|
|LIVE\_STREAM\_STARTED / LIVE\_STREAM\_STOPPED|Guide|Live Stream|Access governance.|
|AI\_QUERY|Parent/Sales Staff|AI Query|Source boundary and monitoring.|

\---

## Appendix A. Traceability from SRS to SDD Modules

|SRS Area|SDD Module|
|-|-|
|Account, Role \& Access Control|Authentication, Account and RBAC|
|School-led Sales, Booking \& Contract|Sales, Booking, Contract and Payment|
|Payment \& Financial Tracking|Invoice and Payment design|
|Roster, Documents \& Parent Linking|Roster, Parent Linking and Documents|
|Consent \& Biometrics|Consent and Face Attendance design|
|Operation Planning|Operation Plan and Resource Assignment|
|Field Execution \& Safety Monitoring|Attendance, Tracking and Incident modules|
|Media, Live Stream \& Parent Visibility|Media Timeline and Live Stream design|
|Emergency \& Offline Workflow|Incident, Notification and Offline Sync design|
|Post-Tour, Reporting \& Data Lifecycle|Report, Archive, Retention and Audit design|
|AI Q\&A|AI Assistant with controlled context design|
