# VentourKids Current Package Diagram

This document summarizes the current package/module structure found in:

- `05-Development/ventourkid-api`
- `05-Development/ventourkid-web`
- `05-Development/ventourkid-mobile`

The diagrams are based on the current codebase structure and use PlantUML package diagrams.

## ventourkid-api

```plantuml
@startuml VentourKidsApiPackageDiagram
skinparam packageStyle rectangle
skinparam shadowing false
skinparam componentStyle rectangle
left to right direction

title ventourkid-api Package Diagram

component "VentourKidsApplication" as ApiApp

package "com.ventourkids" {
  package "common" as ApiCommon {
    component "api"
    component "dto"
    component "exception"
    component "pagination"
    component "util"
    component "validation"
  }

  package "config" as ApiConfig {
    component "openapi"
    component "scheduler"
    component "security"
    component "storage"
    component "web"
  }

  package "security" as ApiSecurity {
    component "annotation"
    component "currentuser"
    component "jwt"
    component "permission"
  }

  package "integration" as ApiIntegration {
    component "email"
    component "face"
    component "gemini"
    component "kafka"
    component "livestream"
    component "mail"
    component "map"
    component "oauth"
    component "openai"
    component "search"
    component "sms"
    component "storage"
    component "trackasia"
  }

  package "features" as ApiFeatures {
    package "identity" as FIdentity
    package "parent" as FParent
    package "roster" as FRoster
    package "booking" as FBooking
    package "attendance" as FAttendance
    package "tour" as FTour
    package "facevector" as FFaceVector
    package "livestream" as FLivestream
    package "media" as FMedia
    package "aiassistant" as FAiAssistant
    package "search" as FSearch
    package "schoolregistration" as FSchoolRegistration
    package "notification" as FNotification
    package "incident" as FIncident
    package "tracking" as FTracking
    package "consent" as FConsent
    package "document" as FDocument
    package "offline" as FOffline
    package "profile" as FProfile
  }

  package "management" as ApiManagement {
    package "account" as MAccount
    package "admin" as MAdmin
    package "activity" as MActivity
    package "auditlog" as MAuditLog
    package "contract" as MContract
    package "destination" as MDestination
    package "gpsdevice" as MGpsDevice
    package "incidentreview" as MIncidentReview
    package "invoice" as MInvoice
    package "mediareview" as MMediaReview
    package "operationplan" as MOperationPlan
    package "report" as MReport
    package "rolepermission" as MRolePermission
    package "sales" as MSales
    package "school" as MSchool
    package "systemconfig" as MSystemConfig
    package "tourcatalog" as MTourCatalog
    package "tourguide" as MTourGuide
    package "transportsupplier" as MTransportSupplier
  }
}

note right of ApiFeatures
Most feature modules follow:
controller, dto, entity,
repository, service.
Some modules also contain:
event, mapper, config,
model, store, or tool.
end note

ApiApp --> ApiConfig
ApiApp --> ApiCommon
ApiApp --> ApiSecurity
ApiApp --> ApiFeatures
ApiApp --> ApiManagement
ApiApp --> ApiIntegration

ApiFeatures ..> ApiCommon
ApiFeatures ..> ApiSecurity
ApiFeatures ..> ApiIntegration
ApiManagement ..> ApiCommon
ApiManagement ..> ApiSecurity
ApiManagement ..> ApiIntegration

FIdentity ..> ApiSecurity
FIdentity ..> FParent
FParent ..> FRoster
FParent ..> FFaceVector
FParent ..> FBooking
FRoster ..> FBooking
FAttendance ..> FRoster
FBooking ..> MTourCatalog
FLivestream ..> ApiIntegration
FMedia ..> ApiIntegration
FAiAssistant ..> ApiIntegration
FSearch ..> ApiIntegration
MAdmin ..> MAccount
MOperationPlan ..> FBooking
MTourCatalog ..> MDestination

@enduml
```

### Backend Package Notes

- `features` contains user-facing/domain flows such as authentication, booking, parent linking, attendance, media, livestream, and AI assistant.
- `management` contains back-office modules for admin/operator workflows such as accounts, schools, tour catalog, operation plans, invoices, reports, media review, and GPS device management.
- `integration` wraps external systems and infrastructure clients such as email, SMS, Kafka, OpenAI, storage, search, map, TrackAsia, and livestream services.

## ventourkid-web

```plantuml
@startuml VentourKidsWebPackageDiagram
skinparam packageStyle rectangle
skinparam shadowing false
skinparam componentStyle rectangle
left to right direction

title ventourkid-web Package Diagram

component "src/main.jsx" as WebMain

package "ventourkid-web/src" {
  package "app" as WebApp {
    component "router"
    component "providers"
    component "layouts"
    component "menu"
    component "theme"
    component "guards"
  }

  package "core" as WebCore {
    component "config"
    component "network"
    component "storage"
  }

  package "shared" as WebShared {
    component "components"
    component "components/ui"
    component "hooks"
    component "landing"
    component "theme"
    component "utils"
  }

  package "features" as WebFeatures {
    package "auth" as WAuth
    package "dashboard" as WDashboard
    package "profile" as WProfile
    package "booking" as WBooking
    package "tourpackage" as WTourPackage
    package "tour" as WTour
    package "roster" as WRoster
    package "activity" as WActivity
    package "destination" as WDestination
    package "livestream" as WLivestream
    package "media" as WMedia
    package "face-ops" as WFaceOps
    package "ai-assistant" as WAiAssistant
    package "tracking" as WTracking
    package "notification" as WNotification
    package "incident" as WIncident
    package "legal" as WLegal
    package "school" as WSchool
    package "consent" as WConsent
    package "document" as WDocument
    package "identity" as WIdentity
    package "marketing" as WMarketing
  }

  package "management" as WebManagement {
    package "accounts" as WMAccounts
    package "activities" as WMActivities
    package "admin" as WMAdmin
    package "approvals" as WMApprovals
    package "audit-logs" as WMAuditLogs
    package "contracts" as WMContracts
    package "destinations" as WMDestinations
    package "gps-devices" as WMGpsDevices
    package "incident-review" as WMIncidentReview
    package "invoices" as WMInvoices
    package "media-review" as WMMediaReview
    package "operation-plans" as WMOperationPlans
    package "reports" as WMReports
    package "roles-permissions" as WMRolesPermissions
    package "sales" as WMSales
    package "schools" as WMSchools
    package "system-config" as WMSystemConfig
    package "tour-catalog" as WMTourCatalog
    package "tour-guides" as WMTourGuides
    package "transport-suppliers" as WMTransportSuppliers
  }

  package "assets" as WebAssets
  package "test" as WebTest
}

note right of WebManagement
Most management modules contain:
api, components, hooks,
pages, schemas, store, types.
end note

WebMain --> WebApp
WebApp --> WebCore
WebApp --> WebShared
WebApp --> WebFeatures
WebApp --> WebManagement

WebFeatures ..> WebCore
WebFeatures ..> WebShared
WebManagement ..> WebCore
WebManagement ..> WebShared

WAuth ..> WebCore
WDashboard ..> WProfile
WDashboard ..> WBooking
WBooking ..> WTourPackage
WRoster ..> WBooking
WLivestream ..> WebCore
WAiAssistant ..> WebCore
WFaceOps ..> WebCore
WMAdmin ..> WMAccounts
WMApprovals ..> WAuth
WMTourCatalog ..> WTourPackage
WMOperationPlans ..> WBooking
WMMediaReview ..> WMedia

@enduml
```

### Web Package Notes

- `app` owns application shell concerns: routing, providers, layouts, menus, guards, and theme.
- `core` contains cross-cutting runtime services such as environment config, Axios client, and token/user storage.
- `features` contains user-facing modules and public/domain screens.
- `management` mirrors admin/back-office modules.
- `shared` contains reusable UI components and public landing page building blocks.

## ventourkid-mobile

```plantuml
@startuml VentourKidsMobilePackageDiagram
skinparam packageStyle rectangle
skinparam shadowing false
skinparam componentStyle rectangle
left to right direction

title ventourkid-mobile Package Diagram

component "lib/main.dart" as MobileMain

package "ventourkid-mobile/lib" {
  package "app" as MobileApp {
    component "app"
    component "router"
    component "providers"
    component "route guards"
  }

  package "core" as MobileCore {
    component "config"
    component "network"
    component "storage"
    component "device"
    component "error"
    component "permission"
    component "security"
    component "sync"
  }

  package "shared" as MobileShared {
    component "models"
    component "services"
    component "theme"
    component "utils"
    component "widgets"
  }

  package "features" as MobileFeatures {
    package "auth" as MAuth {
      component "data"
      component "domain"
      component "presentation"
    }
    package "parent" as MParent
    package "profile" as MProfile
    package "tour" as MTour
    package "guide" as MGuide
    package "livestream" as MLivestream
    package "media" as MMedia
    package "face_attendance" as MFaceAttendance
    package "attendance" as MAttendance
    package "child-linking" as MChildLinking
    package "ai-assistant" as MAiAssistant
    package "consent" as MConsent
    package "document" as MDocument
    package "identity" as MIdentity
    package "incident" as MIncident
    package "notification" as MNotification
    package "offline-sync" as MOfflineSync
    package "offline_sync" as MOfflineSyncLegacy
    package "teacher" as MTeacher
    package "tracking" as MTracking
  }

  package "management" as MobileManagement {
    package "device-status" as MMDeviceStatus
    package "field-checklist" as MMFieldChecklist
    package "tracker-replacement" as MMTrackerReplacement
  }

  package "assets" as MobileAssets
}

note right of MobileFeatures
Many mobile feature modules use:
data, domain, presentation.
Some folders are current scaffolds
or route placeholders.
end note

MobileMain --> MobileApp
MobileApp --> MobileCore
MobileApp --> MobileShared
MobileApp --> MobileFeatures
MobileApp --> MobileManagement

MobileFeatures ..> MobileCore
MobileFeatures ..> MobileShared
MobileManagement ..> MobileCore
MobileManagement ..> MobileShared

MAuth ..> MobileCore
MParent ..> MobileCore
MProfile ..> MAuth
MLivestream ..> MobileCore
MMedia ..> MobileCore
MFaceAttendance ..> MobileCore
MGuide ..> MAttendance
MTracking ..> MobileCore
MIncident ..> MNotification

@enduml
```

### Mobile Package Notes

- `app` owns Flutter app setup, providers, routing, and route guards.
- `core` owns infrastructure such as Dio networking, config, secure token storage, device ID, error handling, and future offline/sync concerns.
- `shared` contains common theme and reusable widgets.
- Several feature folders are currently scaffolds/placeholders, while `auth`, `parent`, `livestream`, `media`, `face_attendance`, `guide`, `profile`, and `tour` contain visible implementation pieces.

## Cross-Application Package View

```plantuml
@startuml VentourKidsCrossApplicationPackageDiagram
skinparam packageStyle rectangle
skinparam shadowing false
skinparam componentStyle rectangle
left to right direction

title VentourKids Cross-Application Package View

package "Client Applications" {
  component "ventourkid-web\nReact/Vite" as WebClient
  component "ventourkid-mobile\nFlutter" as MobileClient
}

package "Backend" {
  component "ventourkid-api\nSpring Boot" as BackendApi
  package "security + identity" as BackendSecurity
  package "features" as BackendFeatures
  package "management" as BackendManagement
  package "integration" as BackendIntegration
}

package "External / Infrastructure" {
  database "PostgreSQL / Supabase" as Postgres
  cloud "Object Storage / S3" as ObjectStorage
  queue "Kafka" as Kafka
  component "Elasticsearch" as Elasticsearch
  component "LiveKit" as LiveKit
  component "OpenAI / Gemini" as AiProviders
  component "SMS / Email" as SmsEmail
  component "TrackAsia / Maps" as Maps
}

WebClient --> BackendApi
MobileClient --> BackendApi
BackendApi --> BackendSecurity
BackendApi --> BackendFeatures
BackendApi --> BackendManagement
BackendApi --> BackendIntegration

BackendFeatures --> Postgres
BackendManagement --> Postgres
BackendIntegration --> ObjectStorage
BackendIntegration --> Kafka
BackendIntegration --> Elasticsearch
BackendIntegration --> LiveKit
BackendIntegration --> AiProviders
BackendIntegration --> SmsEmail
BackendIntegration --> Maps

@enduml
```
