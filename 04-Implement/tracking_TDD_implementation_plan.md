# Tracking Product Integration — TDD Implementation Plan (Clean Rewrite)

**Document:** `VTK-TRK-PROD-TDD-001`**Based on:** `TRACKING\_PRODUCT\_INTEGRATION\_EDS.md` + `TRACKING\_PRODUCT\_INTEGRATION\_TDD.md`**Status:** Clean Rewrite Approved / Ready for controlled execution**Last Updated:** 2026-06-26**Scope:** MVP Tracking Product Integration only

> This clean-rewrite plan intentionally removes legacy code inside the `tracking` bounded context and rebuilds the module from the EDS/TDD final contracts. It keeps shared project infrastructure such as `common`, `security`, `ApiResponse`, `AppException`, authentication, operation, school, notification, and audit modules intact. The rewrite must be done through a backup branch, controlled deletion, Red Gate tests, PostgreSQL-compatible migration, HMAC/device credential validation, audit controls, and strict Optional/Future handling.

\---

## 0\. Source of Truth and Execution Rules

### 0.1 Source of truth

Use these documents in this order:

1. `04-Implement/tracking/product/TRACKING\_PRODUCT\_INTEGRATION\_EDS.md`
2. `04-Implement/tracking/product/TRACKING\_PRODUCT\_INTEGRATION\_TDD.md`
3. `TRACKING\_PRODUCT\_INTEGRATION\_TDD.md` if the fixed file has not yet been copied into the project folder
4. SRS / SDD only when EDS/TDD references them

> The fixed TDD is treated as the source of truth for test execution. If any old endpoint, old MQTT topic, raw `deviceSecret`, or old `TRK-xxx` error code is found during grep verification, implementation must stop and the document/code must be corrected before proceeding.

### 0.2 MVP scope

MVP includes:

* Vehicle GPS/LBS tracking as the default location layer.
* Selected individual tracker only for high-supervision students.
* Device telemetry ingestion from GPS/LBS trackers via REST and MQTT.
* Tracker assignment/replacement by QR/device code.
* Last known location and tracker status.
* Sanitized location snapshot for Web/Mobile.
* Role-based visibility.
* Raw GPS/LBS access restricted and audited.
* Parent can view assigned vehicle location only for linked child tour.
* Parent can view selected child location only for own child, selected tracker, valid reason, and school-confirmed authorization.
* Sales Staff cannot view individual child GPS/LBS by default.
* Emergency tracker replacement.
* Offline tracker replacement sync.
* Missing student escalation can attach latest known tracker location if available.

Not MVP core:

* Geofence: `\[Optional/Future]`.
* Phone-as-tracker: `\[Deferred/Future]`.

MVP only verifies:

* Geofence disabled does not break telemetry/location pipeline.
* `/api/v1/tracking/phone-telemetry` is disabled/unavailable in MVP.

### 0.3 Clean rewrite decision

Decision: **delete legacy tracking bounded-context code and rebuild from EDS/TDD final**.

This applies only to files under:

```text
src/main/java/com/ventourkids/features/tracking/
src/test/java/com/ventourkids/features/tracking/
```

Allowed to delete/recreate:

* Legacy tracking controllers.
* Legacy tracking DTOs, especially DTOs containing raw `secret` / `deviceSecret`.
* Legacy tracking entities and repositories that map to old schema.
* Legacy tracking services/stubs.
* Legacy tracking tests asserting old endpoints, old DTOs, old schema, raw secret, or old error codes.

Not allowed to delete as part of the clean rewrite:

* `com.ventourkids.common.\*`
* `com.ventourkids.security.\*`
* `com.ventourkids.config.security.\*` except the minimal `SecurityConfig` rule required by this module
* Identity/account/user modules
* Operation/school/booking modules
* Notification/audit modules
* Shared exception/response classes

External-reference rule:

1. Run usage search before deleting.
2. If the reference is only inside `features/tracking`, delete and rewrite directly.
3. If a non-tracking module references legacy tracking classes, migrate that reference to the new EDS-aligned contract in the same branch before deleting.
4. Do not keep deleted legacy tracking classes after the rewrite unless compile cannot be restored within the same execution batch. Temporary compatibility wrappers require a follow-up removal task and must not be used by new code.

### 0.4 Branch and backup rule

Before deletion, create a recoverable snapshot:

```bash
git switch -c backup/tracking-legacy-before-clean-rewrite
git add -A
git commit -m "backup: legacy tracking before clean rewrite"

git switch -c feature/tracking-clean-rewrite
```

If the current branch already contains implementation changes, first commit a WIP snapshot, then continue on `feature/tracking-clean-rewrite`.

### 0.5 TDD execution rule

Strict flow:

```text
Write test → Run test → Confirm RED 🔴 → Implement minimal code → Confirm GREEN 🟢 → Refactor 🔵
```

Red Phase must **compile successfully**, then fail meaningfully because implementation is missing or throws `UnsupportedOperationException`. Red Gate must not be counted if tests fail because of missing imports, missing classes, syntax errors, or invalid project wiring.

\---

## PHASE 0 — Repository Inspection Report

### Existing tracking-related files

| Category               | Files                                                                                                                 | Status                                            | Clean Rewrite Action                                                                                      |
| ---------------------- | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| **Entities**     | `Tracker.java`, `RawTelemetry.java`, `LocationHistory.java`, `SystemAlert.java`, `TrackerState.java`        | ⚠️ Exist but do not match EDS schema            | Clean delete legacy entities and rebuild EDS-aligned entities; migrate any external references first      |
| **DTOs**         | `TelemetryPayload.java`                                                                                             | ❌ Uses raw`secret` field                       | Delete and replace with EDS-aligned`RestTelemetryRequest` / `MqttTelemetryPayload` using HMAC fields  |
| **Controller**   | `TrackingController.java`                                                                                           | ❌ Uses old endpoint`/api/v1/tracking/location` | Delete and rebuild as`TelemetryController`, `LocationSnapshotController`, `TrackingAdminController` |
| **Services**     | `TrackingService.java`, `TelemetryProcessor.java`, `TrackerStateCalculator.java`, `TrackingAlertService.java` | ⚠️ Mostly stubs / old contract                  | Delete legacy services and rebuild from TDD tests                                                         |
| **Repositories** | `TrackerRepository`, `LocationHistoryRepository`, `RawTelemetryRepository`, `SystemAlertRepository`           | ⚠️ Old schema                                   | Delete legacy repositories and rebuild EDS-aligned repositories                                           |
| **Tests**        | old tracking controller/service tests                                                                                 | ❌ Old API contract and raw secret                | Delete old tests and recreate Red Phase tests from fixed TDD                                              |
| **Mapper**       | `.gitkeep` only                                                                                                     | ❌ Missing                                        | Add mapper(s) as needed for sanitized DTOs                                                                |
| **Event**        | `.gitkeep` only                                                                                                     | ❌ Missing                                        | Add events only where required by TDD                                                                     |
| **MQTT**         | None                                                                                                                  | ❌ Missing                                        | Add MQTT listener/config only if dependency and feature flag are available                                |

### Existing patterns

| Pattern                      | Location                                           | Convention                                                                                       |
| ---------------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| **ApiResponse**        | `com.ventourkids.common.api.ApiResponse`         | `record ApiResponse<T>(boolean success, String message, T data, Instant timestamp)`            |
| **ErrorResponse**      | `com.ventourkids.common.exception.ErrorResponse` | `record ErrorResponse(boolean success, String code, String message, Instant timestamp)`        |
| **AppException**       | `com.ventourkids.common.exception.AppException`  | `new AppException(code, message, HttpStatus)` handled by `GlobalExceptionHandler`            |
| **Security/JWT**       | `JwtAuthenticationFilter`                        | Bearer token from header/cookie →`SecurityContextHolder` → roles/permissions                 |
| **SecurityConfig**     | `SecurityConfig`                                 | 401 entry point for unauthenticated; role/permission based authorization                         |
| **Flyway**             | `src/main/resources/db/migration/`               | `V{N}\_\_description.sql`; latest known migration: `V14\_\_seed\_trb\_role\_permissions.sql` |
| **Test framework**     | JUnit 5 + Spring Boot Test                         | `@WebMvcTest`, `@MockBean`, `spring-security-test`                                         |
| **Build**              | `pom.xml`                                        | Maven + Java 17 + Spring Boot 3.x                                                                |
| **Package convention** | `com.ventourkids.features.{module}.{layer}`      | `controller`, `service`, `entity`, `dto`, `repository`, `mapper`, `event`          |

### Critical gaps identified

| Gap                                                         | Impact                                                                   | Resolution                                                                   |
| ----------------------------------------------------------- | ------------------------------------------------------------------------ | ---------------------------------------------------------------------------- |
| No`spring-integration-mqtt` dependency                    | Cannot implement MQTT listener                                           | Add MQTT dependency only if MQTT listener is part of current execution batch |
| No`gps\_devices` table                                    | Cannot do device auth                                                    | Create via Flyway V15                                                        |
| No`telemetry\_events` table with EDS columns              | Cannot store telemetry with`event\_id`, `nonce`, `signature\_hash` | Create via Flyway V15                                                        |
| No`tracker\_assignments` table                            | Cannot link devices to targets                                           | Create via Flyway V15                                                        |
| `TelemetryPayload.java` has raw `secret` field          | Violates EDS security contract                                           | Delete and replace with HMAC-based request DTO                               |
| Old endpoint`/api/v1/tracking/location`                   | Violates EDS API contract                                                | Replace with EDS endpoints                                                   |
| No device credential abstraction                            | HMAC validation could accidentally depend on raw DB secret               | Add`DeviceCredentialService` / `TelemetrySignatureVerifier`              |
| Red phase may fail by compilation instead of assertion/stub | Invalid TDD signal                                                       | Add minimal contracts/stubs so tests compile, then fail meaningfully         |
| PostgreSQL-specific migration may not work on H2            | False integration failures                                               | Prefer Testcontainers PostgreSQL for DB integration tests                    |

\---

## Clean Rewrite Decision Before Execution

> \[!WARNING]
> This plan now chooses a \*\*clean rewrite\*\* of the tracking bounded context. Legacy tracking files should be deleted and recreated from EDS/TDD final, not kept as legacy production code.

> \[!IMPORTANT]
> The clean rewrite boundary is limited to `com.ventourkids.features.tracking` and its matching test package. Do not delete shared framework code, security, common response/exception classes, operation/school modules, or notification/audit infrastructure.

> \[!IMPORTANT]
> `POST /api/v1/tracking/device-telemetry` may be `permitAll()` at the Spring Security layer because it uses device authentication, not JWT. This must \*\*not\*\* mean anonymous telemetry is accepted. HMAC/device credential validation in `TelemetryService` is mandatory before persistence.

> \[!IMPORTANT]
> Geofence is Optional/Future. It must not be required by MVP migrations, services, or telemetry pipeline. If future geofence tables are added, they should be isolated in a separate migration such as `V16\_\_add\_optional\_geofence\_tables.sql`.

### Clean deletion rule

Delete legacy tracking files after a usage search. The goal is not to preserve old tracking contracts; the goal is to remove them safely.

1. Run usage search for every legacy tracking class.
2. If references are only inside `features/tracking` or tracking tests, delete the legacy files.
3. If references exist outside tracking, migrate those references to the new EDS-aligned API/DTO/service contract before deletion.
4. Commit deletion separately from green implementation when possible.
5. Do not reintroduce old endpoint, old MQTT topic, old `deviceSecret`, old schema names, or old `TRK-xxx` error codes for compatibility.

### Legacy files targeted for deletion

Delete/recreate these legacy files when present:

```text
src/main/java/com/ventourkids/features/tracking/controller/TrackingController.java
src/main/java/com/ventourkids/features/tracking/dto/TelemetryPayload.java
src/main/java/com/ventourkids/features/tracking/entity/Tracker.java
src/main/java/com/ventourkids/features/tracking/entity/RawTelemetry.java
src/main/java/com/ventourkids/features/tracking/entity/LocationHistory.java
src/main/java/com/ventourkids/features/tracking/entity/SystemAlert.java
src/main/java/com/ventourkids/features/tracking/repository/TrackerRepository.java
src/main/java/com/ventourkids/features/tracking/repository/RawTelemetryRepository.java
src/main/java/com/ventourkids/features/tracking/repository/LocationHistoryRepository.java
src/main/java/com/ventourkids/features/tracking/repository/SystemAlertRepository.java
src/main/java/com/ventourkids/features/tracking/service/TrackingService.java
src/main/java/com/ventourkids/features/tracking/service/TelemetryProcessor.java
src/main/java/com/ventourkids/features/tracking/service/TrackerStateCalculator.java
src/main/java/com/ventourkids/features/tracking/service/TrackingAlertService.java
```

Delete legacy tracking tests that assert old endpoint/schema/secret behavior, including old `TrackingControllerTest` and old service stubs, then recreate Red Phase tests from the fixed TDD.

### Open questions after clean rewrite decision

| #  | Question                                                                                  | Decision                                                                                                  |
| -- | ----------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Q1 | Should old`Tracker`, `RawTelemetry`, `LocationHistory`, `SystemAlert` be deleted? | Yes, delete as part of clean rewrite after usage search and external reference migration.                 |
| Q2 | Should old tracking tests remain?                                                         | No. Delete old tests that assert old contracts and recreate tests from TDD final.                         |
| Q3 | Should`/api/v1/tracking/device-telemetry` be `permitAll()`?                           | Yes at Spring Security layer, but enforce HMAC/device credential in service before persistence.           |
| Q4 | Should geofence tables be created in V15?                                                 | No for MVP. Use separate Optional/Future migration if approved later.                                     |
| Q5 | Should H2 be used for integration tests?                                                  | Prefer Testcontainers PostgreSQL because migration uses PostgreSQL-style UUID/TIMESTAMPTZ/index behavior. |

## Pre-execution Safety Checks

Run before deleting legacy tracking files:

```bash
grep -R "TrackingController\\|TrackingService\\|TelemetryPayload\\|RawTelemetry\\|LocationHistory\\|SystemAlert\\|TrackerRepository\\|RawTelemetryRepository\\|LocationHistoryRepository\\|SystemAlertRepository" src/main/java src/test/java || true
```

If usage appears outside `com/ventourkids/features/tracking`, migrate that external reference to the new EDS-aligned contract before deleting the legacy class.

Run before modifying code and again before final commit:

```bash
grep -R "deviceSecret\\|device\_secret" src/main/java src/test/java src/main/resources || true
grep -R "/api/v1/tracking/telemetry" src/main/java src/test/java src/main/resources || true
grep -R "ventourkids/telemetry" src/main/java src/test/java src/main/resources || true
grep -R "TRK-001\\|TRK-002\\|TRK-003\\|TRK-006\\|TRK-007\\|TRK-012" src/main/java src/test/java src/main/resources || true
grep -R "phone-telemetry" src/main/java src/test/java src/main/resources || true
grep -R "geofence\_zones\\|geofence\_events\\|GeofenceService" src/main/java src/test/java src/main/resources || true
```

Expected:

* Before cleanup: may show legacy files.
* Final verification: zero old endpoint/topic/error-code/raw-secret occurrences.
* `phone-telemetry`: only disabled/unavailable test or not mapped.
* geofence: only Optional/Future/backlog or absent from MVP runtime pipeline.

\---

## Component 1 — TDD Document Copy

### \[NEW/COPY] `TRACKING\_PRODUCT\_INTEGRATION\_TDD.md`

Copy the fixed TDD file into the implementation folder:

```text
04-Implement/tracking/product/TRACKING\_PRODUCT\_INTEGRATION\_TDD.md
```

If only the fixed file exists locally, copy from:

```text
TRACKING\_PRODUCT\_INTEGRATION\_TDD.md
```

\---

## Component 2 — Maven Dependencies

### \[MODIFY] `pom.xml`

Add MQTT integration dependency only when starting MQTT implementation batch:

```xml
<dependency>
    <groupId>org.springframework.integration</groupId>
    <artifactId>spring-integration-mqtt</artifactId>
</dependency>
```

Prefer Testcontainers PostgreSQL for integration tests:

```xml
<dependency>
    <groupId>org.testcontainers</groupId>
    <artifactId>postgresql</artifactId>
    <scope>test</scope>
</dependency>
```

Do not default to H2 if Flyway migration uses PostgreSQL-specific syntax such as UUID defaults, `TIMESTAMPTZ`, partial indexes, or PostgreSQL check constraints. Add H2 only if the project already uses H2 and a dedicated H2 test migration/profile is maintained.

\---

## Component 3 — Flyway Migration

### \[NEW] `V15\_\_add\_tracking\_product\_tables.sql`

MVP migration creates only core MVP tables:

| Table                         | Purpose                                                                                     | MVP Status                                                                    |
| ----------------------------- | ------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| `gps\_devices`              | Device inventory with credential metadata, no raw secret column                             | ✅ Core                                                                       |
| `tracker\_assignments`      | Device ↔ target assignment, only`VEHICLE` and `SELECTED\_STUDENT` in MVP               | ✅ Core                                                                       |
| `telemetry\_events`         | Telemetry event storage with`event\_id`, `sequence\_no`, `nonce`, `signature\_hash` | ✅ Core                                                                       |
| `device\_replacement\_logs` | Tracker replacement audit trail                                                             | ✅ Core                                                                       |
| `location\_geocode\_cache`  | Cached reverse geocoding results                                                            | ✅ Core                                                                       |
| `route\_cache`              | Cached route/ETA results                                                                    | ✅ Core                                                                       |
| `geofence\_zones`           | Geofence zone definitions                                                                   | ⏳ Optional/Future — do not create in MVP V15 unless change request approved |
| `geofence\_events`          | Geofence entry/exit log                                                                     | ⏳ Optional/Future — do not create in MVP V15 unless change request approved |

> \*\*Migration rule:\*\* MVP migration `V15\_\_add\_tracking\_product\_tables.sql` must not make geofence a required schema dependency. If geofence tables are included for future-proofing, place them in a separate future migration such as `V16\_\_add\_optional\_geofence\_tables.sql` and do not reference them from MVP services.

### Required DB constraints and indexes

`gps\_devices`:

* `device\_code` unique.
* No `device\_secret` column.
* `credential\_ref` stores reference/lookup key only, not raw secret.
* `credential\_status` values: `ACTIVE`, `ROTATED`, `REVOKED`, `EXPIRED`.
* Time fields use `TIMESTAMPTZ`.

`tracker\_assignments`:

* MVP allowed `target\_type`: `VEHICLE`, `SELECTED\_STUDENT`.
* Reject `GROUP` at service validation level.
* One active assignment per device.
* One active selected tracker per selected student where applicable.
* One active vehicle tracker per vehicle/operation plan where applicable.
* Assignment/replacement time fields use `TIMESTAMPTZ`.

`telemetry\_events`:

* Unique index on `(device\_id, event\_id)` where `event\_id IS NOT NULL`.
* Unique fallback index on `(device\_id, recorded\_at, sequence\_no)` where `sequence\_no IS NOT NULL`.
* Index `(device\_id, recorded\_at DESC)`.
* Index `(assignment\_id, recorded\_at DESC)`.
* Latitude check `BETWEEN -90 AND 90`.
* Longitude check `BETWEEN -180 AND 180`.
* Battery check `BETWEEN 0 AND 100`.
* Use `TIMESTAMPTZ` for `recorded\_at`, `received\_at`, and all audit/event time fields.

\---

## Component 4 — Device Credential Verification

### \[NEW] `service/DeviceCredentialService.java`

Responsibilities:

* Resolve credential metadata by `GpsDevice.credentialRef`.
* Validate whether device credential is active/revoked/expired.
* Support future rotate/revoke hooks.
* Never expose raw credential in logs, DTOs, entities, or exception messages.

### \[NEW] `service/TelemetrySignatureVerifier.java`

Responsibilities:

* Build canonical payload from agreed fields:

  * `deviceCode`
  * `eventId`
  * `sequenceNo`
  * `nonce`
  * `latitude`
  * `longitude`
  * `recordedAt`
  * optional telemetry fields if included by EDS canonicalization
* Validate `signature = HMAC\_SHA256(credential, canonicalPayload)`.
* Return boolean or throw `AppException(TRK\_INVALID\_DEVICE\_CREDENTIAL)`.
* Store only `signatureHash`; do not persist raw signature.

Security requirements:

* Do not log canonical payload if it contains precise GPS.
* Do not log signature.
* Do not log nonce.
* Do not log credential material.

\---

## Component 5 — Test Infrastructure (PHASE 1 — RED)

### Red Gate quality rule

Red Phase should fail because implementation is missing or throws `UnsupportedOperationException`, not because tests do not compile.

Required sequence:

1. Create contracts/DTOs/interfaces/stubs needed for test compilation.
2. Write tests.
3. Run tests.
4. Confirm failures are meaningful RED failures.
5. If failures are caused by missing imports/classes, fix test contracts before counting Red Gate.

### Test files and TC coverage

| Test File                                            | TDD Test Cases                                                         | Description                                                                                         |
| ---------------------------------------------------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `service/TelemetryServiceTest.java`                | TC-001, TC-003, TC-007, TC-008, TC-009, TC-010, TC-011, TC-029, TC-030 | Telemetry ingestion, credential validation, replay/dedup, normalization, geofence-disabled behavior |
| `controller/TelemetryControllerTest.java`          | TC-002, TC-004                                                         | REST`/device-telemetry` validation and error responses                                            |
| `mqtt/MqttTelemetryListenerTest.java`              | TC-005, TC-006                                                         | MQTT topic parsing and invalid JSON handling                                                        |
| `service/TrackerStateServiceTest.java`             | TC-012, TC-013                                                         | ACTIVE, STALE, OFFLINE, LOW\_BATTERY                                                                |
| `adapter/TrackAsiaAdapterTest.java`                | TC-018, TC-019, TC-021, TC-023                                         | Geocoding, route, timeout, ETA calculation                                                          |
| `service/TrackingVisibilityServiceTest.java`       | TC-015, TC-016, TC-038, TC-039, TC-040                                 | Sanitized visibility, parent linked/unrelated tour, Sales Staff denial                              |
| `service/TrackerAssignmentServiceTest.java`        | TC-031, TC-032, TC-033, TC-034                                         | Vehicle assignment, reject GROUP target, selected tracker plan, QR/device code pairing              |
| `service/TrackerReplacementServiceTest.java`       | TC-035                                                                 | Field replacement, old/new tracker state, notification, replacement audit                           |
| `service/OfflineSyncServiceTest.java`              | TC-036                                                                 | Offline replacement sync and idempotency                                                            |
| `service/MissingStudentEscalationServiceTest.java` | TC-037                                                                 | Attach latest known location if available                                                           |
| `controller/TrackingAdminControllerTest.java`      | TC-041                                                                 | Raw telemetry access and audit                                                                      |
| `security/TrackingSecurityTest.java`               | SEC-001 to SEC-008                                                     | 401/403, raw access denied, no sensitive logs, phone endpoint disabled                              |
| `integration/TelemetryIntegrationTest.java`        | INT-001                                                                | REST telemetry to DB persistence                                                                    |
| `integration/LocationSnapshotIntegrationTest.java` | INT-002                                                                | Location snapshot API response contract                                                             |

Geofence future tests and phone-as-tracker future tests are not part of MVP Red Gate.

### Test factory requirements

Create a test factory using HMAC fields, not raw secret:

```java
class TelemetryTestFactory {
    static final String DEFAULT\_DEVICE\_CODE = "VTK-GPS-TEST-001";
    static final UUID DEFAULT\_EVENT\_ID = UUID.fromString("b7f0d9d0-4f8f-4a10-8b8b-7de3c74c9d21");
    static final long DEFAULT\_SEQUENCE\_NO = 1024L;
    static final String DEFAULT\_NONCE = "random-nonce";
    static final String DEFAULT\_SIGNATURE = "base64-hmac-sha256";
    static final BigDecimal DEFAULT\_LAT = new BigDecimal("21.028511");
    static final BigDecimal DEFAULT\_LNG = new BigDecimal("105.804817");

    static RestTelemetryRequest validRequest() {
        return new RestTelemetryRequest(
            DEFAULT\_DEVICE\_CODE,
            DEFAULT\_EVENT\_ID,
            DEFAULT\_SEQUENCE\_NO,
            DEFAULT\_NONCE,
            DEFAULT\_SIGNATURE,
            DEFAULT\_LAT,
            DEFAULT\_LNG,
            new BigDecimal("5.0"),
            "GPS",
            85,
            90,
            Instant.parse("2026-06-25T10:30:00Z")
        );
    }
}
```

\---

## Component 6 — DTOs (Green Batch 1)

### \[NEW] `dto/RestTelemetryRequest.java`

Java record with:

* `deviceCode`
* `eventId`
* `sequenceNo`
* `nonce`
* `signature`
* `latitude`
* `longitude`
* `accuracyMeters`
* `sourceType`
* `batteryLevel`
* `signalQuality`
* `recordedAt`

Use Jakarta Validation:

* `@NotBlank`
* `@NotNull`
* latitude range `\[-90, 90]`
* longitude range `\[-180, 180]`
* battery range `\[0, 100]`

### \[NEW] `dto/MqttTelemetryPayload.java`

Same logical fields as `RestTelemetryRequest`, parsed from MQTT JSON.

### \[NEW] `dto/TrackerLocationDto.java`

Role-specific sanitized response DTO:

* Internal roles may receive `deviceId` if justified/audited.
* Parent/Teacher responses must not expose raw device metadata by default.

### \[NEW] Route/Map DTOs

* `RouteEtaDto.java`
* `GeocodingResult.java`
* `RouteResult.java`

### \[DELETE] `dto/TelemetryPayload.java`

Old DTO with raw `secret` field must be deleted. Do not keep a compatibility DTO because it preserves the forbidden raw-secret contract. Replace all references with `RestTelemetryRequest` or `MqttTelemetryPayload`.

\---

## Component 7 — Entities and Repositories (Green Batch 1)

### \[NEW] Core entities

* `entity/GpsDevice.java`
* `entity/TelemetryEvent.java`
* `entity/TrackerAssignment.java`
* `entity/DeviceReplacementLog.java`
* `entity/SourceType.java`
* `entity/IngestionSource.java`
* `entity/TrackerState.java` aligned to: `UNASSIGNED`, `ACTIVE`, `STALE`, `OFFLINE`, `LOW\_BATTERY`, `REPLACED`, `LAST\_KNOWN`

### \[NEW] Core repositories

* `repository/GpsDeviceRepository.java`
* `repository/TelemetryEventRepository.java`
* `repository/TrackerAssignmentRepository.java`
* `repository/DeviceReplacementLogRepository.java`

### \[DELETE] legacy tracking entities/repositories

Legacy entities to delete:

* `Tracker.java`
* `RawTelemetry.java`
* `LocationHistory.java`
* `SystemAlert.java`

Legacy repositories to delete:

* `TrackerRepository.java`
* `RawTelemetryRepository.java`
* `LocationHistoryRepository.java`
* `SystemAlertRepository.java`

Action:

1. Search usages first.
2. Delete these files if references are only inside the tracking bounded context.
3. If a non-tracking module imports them, migrate that module to the new EDS-aligned contract in the same branch, then delete the legacy files.
4. Do not keep old schema mappings for compatibility.
5. Do not map new services to old tables.

\---

## Component 8 — Services (Green Batches 2–6)

### \[NEW] `TelemetryService.java`

Responsibilities:

* `ingestFromRest(RestTelemetryRequest)`.
* `ingestFromMqtt(MqttTelemetryPayload)`.
* Find device by `deviceCode`.
* Validate credential status.
* Validate HMAC signature.
* Validate replay protection by `nonce`.
* Dedup by `(device\_id, event\_id)`.
* Fallback dedup by `(device\_id, recorded\_at, sequence\_no)`.
* Reject out-of-order `sequenceNo` when policy requires.
* Normalize REST/MQTT into `TelemetryEvent`.
* Store `signatureHash`, not raw signature.
* Save telemetry with `ingestionSource=REST|MQTT`.
* Update device last authenticated/last seen fields as appropriate.

Errors:

* `TRK\_TELEMETRY\_VALIDATION\_FAILED`
* `TRK\_INVALID\_DEVICE\_CREDENTIAL`
* `TRK\_TELEMETRY\_DUPLICATE`
* `TRK\_TELEMETRY\_OUT\_OF\_ORDER`
* `TRK\_REPLAY\_DETECTED`

### \[NEW] `TrackerStateService.java`

Rules:

* `ACTIVE`: valid telemetry within 5 minutes.
* `LOW\_BATTERY`: battery `< 20`.
* `STALE`: no heartbeat `> 5 minutes`.
* `OFFLINE`: no heartbeat `> 15 minutes`.
* `REPLACED`: replacement initiated.
* `LAST\_KNOWN`: display behavior when stale/offline.

### \[NEW] `TrackingVisibilityService.java`

Rules:

* Parent can view assigned vehicle location only for linked child tour.
* Parent can view selected child location only for own child, selected tracker, valid reason, and school-confirmed authorization.
* Teacher can view assigned class/group/tour scope only.
* Tour Guide can view assigned tour tracker status.
* Tour Manager can view managed tours only.
* Admin can access for audit/support/security purpose only, logged.
* Sales Staff cannot view individual child GPS/LBS by default.
* Raw GPS/LBS access requires authorized role/scope and audit.

Error:

* `TRK\_LOCATION\_SCOPE\_DENIED` for logged-in but forbidden access.

### \[NEW] `TrackerAssignmentService.java`

Responsibilities:

* Assign vehicle tracker.
* Reject `GROUP` as GPS tracking target in MVP.
* Prepare selected tracker plan only with valid reason and school-confirmed authorization.
* Enforce one active target per tracker.

Errors:

* `TRK\_SELECTED\_TRACKER\_REASON\_REQUIRED`
* `TRK\_SELECTED\_TRACKER\_AUTHORIZATION\_REQUIRED`
* `TRK\_DEVICE\_ALREADY\_ASSIGNED`

### \[NEW] `QrDeviceValidationService.java`

Responsibilities:

* Validate QR/device code.
* Return GPS device if valid and active.
* Throw `TRK\_QR\_DEVICE\_CODE\_INVALID` on invalid QR/device code.

### \[NEW] `TrackerReplacementService.java`

Responsibilities:

* Emergency tracker replacement.
* Old tracker assignment becomes replaced/inactive.
* New tracker assignment becomes active.
* Create replacement log.
* Queue Tour Manager notification.
* Create audit log.

### \[NEW] `OfflineSyncService.java`

Responsibilities:

* Queue offline replacement.
* Sync later.
* Apply operation once.
* Ignore/dedup duplicate sync.

### \[NEW] `MissingStudentEscalationService.java` integration point

Responsibilities:

* Attach latest known tracker location if available.
* Escalation still works without selected tracker by using attendance/headcount/guide/bus/group context.

\---

## Component 8.1 — Delete Legacy Tracking Services

Delete these legacy services if present after usage search:

* `TrackingService.java`
* `TelemetryProcessor.java`
* `TrackerStateCalculator.java`
* `TrackingAlertService.java`

Replacement services are defined in Component 8. New production code must depend only on the EDS-aligned services.

## Component 9 — MQTT Listener (Green Batch 2)

### \[NEW] `mqtt/MqttTelemetryListener.java`

Rules:

* Subscribe to `ventourkids/tracking/devices/{deviceCode}/telemetry`.
* Parse JSON into `MqttTelemetryPayload`.
* Invalid JSON → log safe error, discard, no crash.
* Invalid credential/signature → log safe security event, discard.
* Valid payload → delegate to `TelemetryService.ingestFromMqtt()`.
* Do not log raw precise GPS payload, signature, nonce, or credential.

### \[NEW] `mqtt/MqttConfig.java`

Example configuration:

```yaml
spring:
  mqtt:
    tracking:
      enabled: ${MQTT\_TRACKING\_ENABLED:false}
      broker-url: ${MQTT\_BROKER\_URL:tcp://localhost:1883}
      topic: ventourkids/tracking/devices/+/telemetry
```

MQTT listener should be feature-flagged so local/test environments can run without broker unless MQTT integration tests explicitly enable it.

\---

## Component 10 — Controllers (Green Batches 3–5)

### \[NEW] `TelemetryController.java`

Endpoint:

```http
POST /api/v1/tracking/device-telemetry
```

Rules:

* No JWT required at Spring Security layer.
* DTO validation via Jakarta Validation.
* HMAC/device credential validation enforced in `TelemetryService`.
* Return `ApiResponse` with status accepted and tracker state where available.

### \[NEW] `LocationSnapshotController.java`

Endpoints:

```http
GET /api/v1/tracking/locations?operationPlanId={id}
GET /api/v1/tracking/locations/{assignmentId}
GET /api/v1/tracking/route
```

Rules:

* JWT required.
* Visibility checked by backend.
* Return sanitized DTOs only.
* Parent/Teacher should not receive raw device metadata by default.

### \[NEW] `TrackingAdminController.java`

Endpoint:

```http
GET /api/v1/tracking/raw-telemetry
```

Rules:

* JWT required.
* Admin/Tour Manager with valid scope only.
* Audit reason/scope required where project convention supports it.
* Audit log must be created for allowed and denied access attempts.

### \[DELETE] `TrackingController.java`

Old controller with wrong endpoint must be deleted. Rebuild controller layer with `TelemetryController`, `LocationSnapshotController`, and `TrackingAdminController`. Do not keep old endpoint compatibility.

\---

## Component 11 — TrackAsia Adapter and Route/ETA (Green Batch 6)

### \[NEW] `adapter/TrackAsiaAdapter.java`

Responsibilities:

* `reverseGeocode(lat, lng)` → `GeocodingResult`.
* `calculateRoute(originLat, originLng, destLat, destLng)` → `RouteResult`.
* Cache where appropriate.
* 5-second timeout.
* 2 retries with exponential backoff.
* Timeout returns graceful error result, not exception crash.

### \[NEW] `service/RouteEtaService.java`

Responsibilities:

* Calculate ETA from `RouteResult.durationSeconds`.
* Return route/ETA summaries for location snapshot if available.
* If TrackAsia fails, location snapshot degrades to location-only.

\---

## Component 12 — Security Configuration

### \[MODIFY] `SecurityConfig.java`

Rules:

* `POST /api/v1/tracking/device-telemetry`: `permitAll()` at Spring Security layer, but protected by HMAC/device credential validation in `TelemetryService`.
* `GET /api/v1/tracking/\*\*`: JWT required.
* `GET /api/v1/tracking/raw-telemetry`: JWT + role/scope + audit reason required.
* `POST /api/v1/tracking/phone-telemetry`: not mapped or returns feature-disabled in MVP.

> `permitAll()` on `POST /api/v1/tracking/device-telemetry` only bypasses JWT authentication. It must not bypass device authentication. The controller/service must enforce HMAC credential validation before accepting telemetry.

\---

## Component 13 — Audit Requirements

Audit log must be created for:

* Raw telemetry access.
* Tracker assignment.
* Tracker replacement.
* Selected individual tracker plan creation/approval.
* Denied raw GPS/LBS access attempt.
* Emergency/missing student escalation using tracker data.

Audit record should include:

* actor account id
* role
* action
* operationPlanId / assignmentId / deviceId reference
* reason or scope where applicable
* timestamp
* result: `ALLOWED` / `DENIED`

\---

## Component 14 — Optional/Future Handling

### Geofence

Geofence is Optional/Future and must remain disabled in MVP. If future geofence implementation is added, it must be behind feature flag and not required by telemetry pipeline.

MVP test only:

```text
TRK-PROD-TC-030 — Geofence disabled does not break telemetry pipeline.
```

### Phone-as-tracker

Phone-as-tracker is Deferred/Future and must remain disabled/not implemented in MVP. If introduced later, it must be guarded by feature flag `phone\_as\_tracker\_enabled=false` by default.

MVP test only:

```text
TRK-PROD-TC-SEC-008 — Phone-as-tracker endpoint disabled in MVP.
```

\---

## Phase Execution Summary

| Phase        | Scope                                               | Commit Message                                                       | Key Deliverables                                   |
| ------------ | --------------------------------------------------- | -------------------------------------------------------------------- | -------------------------------------------------- |
| **0**  | Repo inspection + safety audit                      | `docs: fix tracking implementation plan`                           | Gap analysis + guardrails                          |
| **1**  | 🔴 RED — contracts/stubs + tests compile then fail | `test: add tracking product TDD red tests`                         | Tests compile, then fail meaningfully              |
| **2**  | 🟢 GREEN Batch 1 — DTOs + entities + migration     | `feat: add tracking product DTOs entities migration`               | V15 migration, DTOs, JPA entities, repos           |
| **3**  | 🟢 GREEN Batch 2 — Telemetry ingestion             | `feat: implement tracking telemetry ingestion`                     | REST/MQTT ingestion, HMAC validation, dedup/replay |
| **4**  | 🟢 GREEN Batch 3 — Tracker state                   | `feat: implement tracker state calculation`                        | ACTIVE/STALE/OFFLINE/LOW\_BATTERY/REPLACED         |
| **5**  | 🟢 GREEN Batch 4 — Visibility + audit              | `feat: implement tracking visibility and audit controls`           | Location snapshot, raw access control, audit       |
| **6**  | 🟢 GREEN Batch 5 — Assignment + replacement        | `feat: implement tracker assignment replacement and offline sync`  | Assignment, QR pairing, replacement, offline sync  |
| **7**  | 🟢 GREEN Batch 6 — TrackAsia + route/ETA           | `feat: implement tracking location snapshot and TrackAsia adapter` | Adapter, route/ETA fallback                        |
| **8**  | Web/Mobile contract QA                              | `test: verify tracking web mobile contracts`                       | No direct MQTT/TrackAsia protected API             |
| **9**  | Optional/Future checks                              | included in tests                                                    | Geofence disabled, phone endpoint disabled         |
| **10** | Final verification                                  | report only                                                          | Full test suite + execution report                 |

\---

## Verification Commands

Use `./mvnw test -pl ventourkid-api` only if the repository is a multi-module Maven project with module `ventourkid-api`. If the current working directory is already `05-Development/ventourkid-api`, use `./mvnw test`.

```bash
# From backend module root
./mvnw test

# Or from multi-module root
./mvnw test -pl ventourkid-api

# Optional verify phase
./mvnw verify
```

\---

## Manual Verification

Final grep checks must return zero occurrences for legacy contracts:

```bash
grep -R "deviceSecret\\|device\_secret" src/main/java src/test/java src/main/resources || true
grep -R "/api/v1/tracking/telemetry" src/main/java src/test/java src/main/resources || true
grep -R "ventourkids/telemetry" src/main/java src/test/java src/main/resources || true
grep -R "TRK-001\\|TRK-002\\|TRK-003\\|TRK-006\\|TRK-007\\|TRK-012" src/main/java src/test/java src/main/resources || true
```

Additional checks:

* Verify `gps\_devices` has no `device\_secret` column.
* Verify `signatureHash` is stored, raw signature is not.
* Verify `device-telemetry` endpoint still rejects invalid HMAC despite `permitAll()`.
* Verify geofence is not required by telemetry pipeline.
* Verify phone-as-tracker endpoint is disabled/unavailable.
* Verify integration tests use PostgreSQL-compatible environment.

\---

## Execution Report Template

Generate this at the end:

```markdown
# Tracking Product TDD Execution Report

## Red Phase
- Commit:
- Command:
- Result:
- Tests compiled before failing: Yes/No
- Tests failed meaningfully: Yes/No

## Green Phase
- Commit(s):
- Command:
- Result:
- Tests passed:

## Implemented MVP test cases
- List TC IDs:

## Deferred / Future not implemented
- Geofence:
- Phone-as-tracker:

## Deviations from TDD
- None / list with reason:

## Security confirmation
- No raw deviceSecret:
- No direct MQTT from Web/Mobile:
- No direct protected TrackAsia API from Web/Mobile:
- No sensitive logs:
- Raw telemetry access audited:
- `permitAll()` does not bypass HMAC device auth:

## Remaining work
- Optional/Future geofence:
- Deferred/Future phone-as-tracker:
```

\---

## Final Checklist

```text
\[ ] Red Phase tests compile before failing.
\[ ] No /api/v1/tracking/telemetry.
\[ ] No ventourkids/telemetry/...
\[ ] No raw deviceSecret in payload, fixture, DTO, entity, log, or test.
\[ ] REST telemetry uses /api/v1/tracking/device-telemetry.
\[ ] MQTT uses ventourkids/tracking/devices/{deviceCode}/telemetry.
\[ ] Device auth uses HMAC signature / credential reference.
\[ ] DeviceCredentialService or equivalent exists.
\[ ] HMAC canonical payload is documented and tested.
\[ ] Replay/dedup uses eventId, sequenceNo, nonce.
\[ ] signatureHash is stored, raw signature is not.
\[ ] Error codes match EDS final.
\[ ] No MVP geofence tables/services are required by telemetry pipeline.
\[ ] Geofence remains Optional/Future.
\[ ] Phone-as-tracker remains Deferred/Future.
\[ ] SecurityConfig permitAll does not bypass HMAC device auth.
\[ ] Parent linked tour visibility works.
\[ ] Parent unrelated tour denied.
\[ ] Sales Staff selected child GPS denied.
\[ ] Raw telemetry access audited.
\[ ] Raw telemetry access requires audit reason/scope where supported.
\[ ] Tracker assignment/replacement tests pass.
\[ ] Offline replacement sync tests pass.
\[ ] Missing student escalation location snapshot tests pass.
\[ ] Legacy tracking classes are deleted after usage search; no legacy tracking contract remains in production code.
\[ ] Integration tests use PostgreSQL-compatible environment.
\[ ] Full test suite passes.
\[ ] Execution report generated.
```

\---

## What changed

* Treated the fixed TDD as source of truth.
* Removed the claim that the TDD still uses old endpoints/error codes.
* Updated plan to clean-delete legacy tracking bounded-context code and rebuild from EDS/TDD final, with backup branch and external-reference migration rules.
* Removed geofence from MVP migration/core implementation.
* Added PostgreSQL Testcontainers preference over H2.
* Added Red Gate quality rule: tests must compile before failing.
* Added `DeviceCredentialService` and `TelemetrySignatureVerifier` design.
* Added DB constraints/index requirements.
* Clarified that `permitAll()` does not bypass HMAC device authentication.
* Fixed test file to TC coverage mapping.
* Added audit requirements.
* Added safety grep checks and final execution report template.

## Remaining open questions

| # | Question                                                         | Recommendation                                                                                               |
| - | ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| 1 | Are old tracking classes referenced outside the tracking module? | Migrate external references to new contracts, then delete legacy tracking classes.                           |
| 2 | Does the project already have an audit log module?               | Reuse existing audit service; otherwise create minimal audit integration.                                    |
| 3 | Does the project already use Testcontainers?                     | If yes, use PostgreSQL container; if not, add dependency in test scope.                                      |
| 4 | Where should HMAC credential material be stored for demo?        | Use credential reference abstraction; for demo, mock/test credential resolver without persisting raw secret. |

## Safe to execute?

**Yes, with clean-rewrite guardrails.** Execute after creating a backup branch and running usage search. Delete legacy tracking bounded-context code, migrate any external references, then rebuild from EDS/TDD final. Do not implement geofence or phone-as-tracker in MVP.
