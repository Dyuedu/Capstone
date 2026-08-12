# BF-06 — Incident / Emergency (execution sub-flow)

| Field              | Value                                                                                      |
| ------------------ | ------------------------------------------------------------------------------------------ |
| Document ID        | `BF-06`                                                                                  |
| Phase              | Execution (sub-flow of BF-03)                                                              |
| Partitions         | Tour Guide · System · Tour Manager · Parent                                             |
| Legal improvements | §6E (immutable record, LOST_STUDENT snapshot, scoped notify), §6A (no child left behind) |

## 1. Intent

An on-tour incident (medical, injury, behavioural, **lost student**, delay) is reported, recorded **immutably**, auto-escalated by severity, and notified **only to affected parents**. A LOST_STUDENT incident **auto-captures the last known location** to aid recovery (strong lawful basis — L6 Art.17, protecting the child's life).

## 2. Swimlane Activity Diagram (UML 2.5.1)

```plantuml
@startuml
title BF-06 - Incident / Emergency
skinparam shadowing false

|#LightSalmon|Tour Guide|
start
:Report incident (type, severity, evidence);

|#LightGreen|System|
:Create immutable record;
note right: (**L6** Art.3) never deleted (BR-58)
if (Lost student?) then (yes)
  :Auto-capture last location snapshot;
  note right: (**L6** Art.17) protect child's life
else (no)
endif
:Escalate by severity;
:Notify affected parents (scoped) + TM;
note right: (**L4** Art.47-48; **L6** Art.26)

|#Pink|Tour Manager|
:Acknowledge & coordinate response;
:Resolve with note;

|#LightGreen|System|
:Close record (status = RESOLVED, audited);
stop
@enduml
```

## 3. Legal gates

| Point        | Gate                            | Statute              |
| ------------ | ------------------------------- | -------------------- |
| Record       | Immutable, append-only evidence | L6 Art.3 (BR-58/59)  |
| Lost student | Auto last-location snapshot     | L6 Art.17            |
| Notify       | Affected parents only (scoped)  | L6 Art.26; L4 Art.21 |
| Escalate     | Timely intervention             | L4 Art.47–48        |
