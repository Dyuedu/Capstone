# BF-04 — Consent & Child-Data Lifecycle (cross-cutting, target flow)

| Field              | Value                                                                                                                              |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| Document ID        | `BF-04`                                                                                                                          |
| Partitions         | Parent · School Rep · System · Admin/DPO                                                                                        |
| Legal improvements | §7.2.2 (consent gate everywhere), §5A/§6B/§6D/§6G (consent per scope), §6A (retention), §7.2.4 (right to erasure), BR-90/91 |

## 1. Intent & delta vs. current code

This is the **compliance backbone**. The code **already has the infrastructure** — `AuthorizationRecord`, `AuthorizationScope = {FACE, MEDIA, LIVESTREAM, TRACKER}`, `ConsentGateService` — but **only face enforces it**. The target flow:

- **Wire the consent gate** for all four scopes (livestream, media, individual tracker — not only face).
- **Consent withdrawal** at any time → stop processing + **delete derived data** (embedding / photos / location).
- **Automatic retention** after the purpose ends; a parent **erasure request** on group media → a review request (BR-90/91).

> This flow is partly **event-driven** (consent → later gate checks → optional withdrawal → retention on completion). The activity diagram shows the representative path; the state diagram (§4) shows the single-datum lifecycle.

## 2. Swimlane Activity Diagram (UML 2.5.1)

```plantuml
@startuml
title BF-04 - Consent & Child-Data Lifecycle
skinparam shadowing false

|#LightBlue|Parent|
start
:Grant / deny consent per purpose;
note right: (**L6** Art.11/20; **L5** Art.36)\nper-purpose consent

|#LightCyan|School Rep|
:Record parent consent;

|#LightGreen|System|
:Create AuthorizationRecord\n(plan x student x scope);

partition "On each sensitive operation (BF-03)" {
  if (isAuthorized(plan, student, scope)?) then (yes)
    :Allow processing;
  else (no)
    :Exclude / blur that child;
  endif
}

|#LightBlue|Parent|
if (Withdraw consent?) then (yes)
  |#LightGreen|System|
  :Revoke AuthorizationRecord;
  :Stop processing + delete derived data;
  note right: (**L6** Art.9/16)\nembedding / photo / location
else (no)
endif

|#LightGreen|System|
:On PlanCompleted -> start retention window;
:On expiry -> anonymise / delete\n(roster, face, media, telemetry);
note right: (**L6** Art.3/16) time-limited storage

|#LightBlue|Parent|
:Request erasure of child's data;

|#Pink|Admin/DPO|
if (Group / operational media?) then (yes)
  :Create review request (hide/blur/remove/keep);
  note right: (**§6G**) BR-90/91
else (no)
  :Delete / anonymise directly;
endif
:Log decision + reply to parent;
stop
@enduml
```

## 3. Consent-gate wiring (the core work)

| Scope              | Operation                        | Current gate   | To do                                   |
| ------------------ | -------------------------------- | -------------- | --------------------------------------- |
| FACE_ATTENDANCE    | Face attendance (§6B)           | ✅ present     | Keep; cover every branch                |
| MEDIA_VISIBILITY   | Upload / view photos (§6G)      | ⚠️ not wired | Call`isAuthorized` before upload/view |
| LIVESTREAM_ACCESS  | Live broadcast (§6D)            | ⚠️ removed   | Re-wire + blur by consent               |
| INDIVIDUAL_TRACKER | Per-student location (§5H/§6C) | ⚠️ not wired | Wire for SELECTED_STUDENT mode          |

## 4. Single-datum lifecycle (UML State Machine)

```plantuml
@startuml
title BF-04b - Lifecycle of one child-data item
skinparam shadowing false
[*] --> Collected : consent granted (BF-02)
Collected --> Processing : consent gate PASS (BF-03)
Processing --> Retained : PlanCompleted
Retained --> Deleted : expiry / withdrawal / erasure request
Processing --> Deleted : consent withdrawn
Deleted --> [*]
@enduml
```

> Privacy by design: child data exists only within its **purpose and time window**, with clear **withdrawal** and **erasure** paths — aligned with Decree 13/2023 (L6) Articles 3 / 9 / 16 / 20.
