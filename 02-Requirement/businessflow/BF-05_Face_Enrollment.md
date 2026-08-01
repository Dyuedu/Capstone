# BF-05 — Face Enrollment (prep sub-flow, before READY)

| Field              | Value                                                                            |
| ------------------ | -------------------------------------------------------------------------------- |
| Document ID        | `BF-05`                                                                        |
| Phase              | **Preparation** (must complete before execution — feeds BF-03 attendance) |
| Partitions         | Parent · Teacher (fallback) · System                                           |
| Legal improvements | §6B (biometric consent-first), §5A (child data), §7 (consent scope FACE)      |
| Design source      | `face-filter/KTBMS-FACE-IMP-005` (UC-PAR-05 consent, UC-PAR-12 parent upload)  |

## 1. Why this flow exists (gap found)

Face attendance in BF-03 only **matches** against pre-stored templates. Someone must **capture the child's face first**. Per design: the **parent uploads from home (primary)**; a **teacher captures on the child's behalf (force-majeure fallback)**. Either way, capturing a child's biometric **requires face consent first** (L6 Art.20). The earlier BF-02 omitted this step.

## 2. Swimlane Activity Diagram (UML 2.5.1)

```plantuml
@startuml
title BF-05 - Face Enrollment (prep)
skinparam shadowing false

|#LightBlue|Parent|
start
:Grant / deny face consent;
if (Consent granted?) then (no)
  :Child excluded from face attendance\n(manual roll-call only);
  note right: (**L6** Art.20) no biometric\nwithout parental consent
  stop
else (yes)
endif
if (Parent able to capture?) then (yes)
  :Upload child face samples (multi-angle);
  note right: primary path (UC-PAR-12)
else (no)
  |#LightYellow|Teacher|
  :Capture child face on behalf;
  note right: force-majeure fallback\n(consent already on record)
endif

|#LightGreen|System|
:Generate embedding (512-d) & store;
note right: (**L6** Art.2) biometric = sensitive
:Mark student ENROLLED (before READY);
stop
@enduml
```

## 3. Impact on other documents

| Document                       | Change needed                                                                  |
| ------------------------------ | ------------------------------------------------------------------------------ |
| BF-02 (prep)                   | Add`G-face-enrollment` reference (this flow runs before READY)               |
| OPPLAN EDS-002 READY validator | Add optional gate/warning: faces enrolled for consenting students              |
| Legal §5 / §6B               | Note enrollment is prep-time, consent-first, parent-primary / teacher-fallback |
| face-filter FACE-IMP-005       | Already the design source — keep as canonical                                 |

> **Legal nuance:** consent belongs to the **parent** regardless of who physically captures. A teacher-fallback capture is lawful **only if** parental face consent is already recorded.
