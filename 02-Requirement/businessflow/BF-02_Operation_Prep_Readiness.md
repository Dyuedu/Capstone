# BF-02 — Trip Preparation → READY (target flow, with hard-gate)

| Field              | Value                                                                                                                                                                         |
| ------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Document ID        | `BF-02`                                                                                                                                                                     |
| Partitions         | School Rep · Tour Operator · Tour Manager · System                                                                                                                         |
| Legal improvements | §5A (roster + consent), §5B (insurance hard-gate), §5C (supervision + vehicle), §5D (guide/driver), §5E (safety checklist), §5F (attendance preset), §5G (food safety) |

## 1. Intent & delta vs. current code

Keep the existing READY-gate state machine, and **add / harden** the statutory duties that are currently disabled or missing:

- The **School Rep records parent consent per scope** while importing the roster (feeds BF-04).
- **Face enrollment** is a **separate sub-flow (BF-05)** performed by the **Parent** (primary) or **Teacher** (fallback) — not by the prep team — and is a **READY precondition** (it must complete before attendance can match).
- **Hard-enable** the insurance gate (today `insuranceEnabled=false`) and add gates for **food-safety certificate**, **supervision ratio**, and **vehicle/driver/guide conditions**.
- **Seed mandatory attendance** at pickup/drop-off (no-child-left-behind — L16 Art.46).
- The **school approves the activity itinerary** (its educational duty — L9).

A single **rework loop** replaces the earlier dangling branch: if any gate fails, the operator completes the missing items and the check re-runs.

## 2. Swimlane Activity Diagram (UML 2.5.1)

```plantuml
@startuml
title BF-02 - Trip Preparation to READY (hard-gate)
skinparam shadowing false

|#LightGreen|System|
start
:Seed operation plan;

|#LightYellow|Tour Operator|
:Claim plan;

|#LightBlue|School Rep|
fork
  :Import roster (encrypted PII);
  note right: (**L6/L5**) child data protected
fork again
  :Record parent consent (4 scopes);
  note right: (**L6** Art.20) face/media/\nlivestream/tracker -> BF-04
fork again
  :Confirm headcount;
fork again
  :Approve activity itinerary;
  note right: (**L9**) school educational duty
end fork
note right
  Face enrollment runs in parallel as **BF-05**
  (performed by Parent / Teacher - not shown
  in these lanes); it is a READY precondition
end note

|#LightYellow|Tour Operator|
repeat
  :Assign vehicles & supervision ratio;
  :Assign guide / driver / vehicle;
  note right: (**L1/L16**) valid guide card,\ndriver licence, vehicle inspection
  :Set meal supplier;
  note right: (**L17/L18**) food-safety certificate
  :Upload insurance document;
  |#Pink|Tour Manager|
  :Verify insurance & review plan;
  |#LightGreen|System|
  :Run READY hard-gate;
  note right: (**L1/L16/L17**) all statutory gates\nmust pass; incl. face-enrollment done (BF-05)
  backward:Complete missing gates;
repeat while (All gates pass?) is (no) not (yes)

|#LightGreen|System|
:Lock -> READY;
stop
@enduml
```

## 3. Mandatory READY gates (hard-locked for a child audience)

| Gate                        | Check                                                                       | Statute              | Current code |
| --------------------------- | --------------------------------------------------------------------------- | -------------------- | ------------ |
| Roster                      | Headcount confirmed + roster locked                                         | BR-55                | ✅           |
| Vehicle capacity            | Not over seat capacity                                                      | L16                  | ✅           |
| **Supervision**       | Adult:child ratio adequate                                                  | L4 Art.5; L16 Art.46 | ⚠️ add     |
| Guide                       | Valid guide,**card in date**                                          | L1 Art.58            | ⚠️ tighten |
| **Driver/vehicle**    | Correct licence class, inspection valid                                     | L16; L1 Art.45       | ⚠️ add     |
| **Insurance**         | ≥1 VERIFIED document (**hard-on**)                                   | L1 Art.37.1.đ       | ⚠️ enable  |
| **Food safety**       | Meal supplier has valid certificate                                         | L17; L18             | ⚠️ add     |
| Meal allergy                | Allergy confirmed at MEAL stop                                              | L4 Art.5             | ✅           |
| **Attendance preset** | Mandatory attendance at pickup/drop-off                                     | L16 Art.46           | ⚠️ add     |
| Consent                     | AuthorizationRecord exists per needed scope                                 | L6 Art.20            | ⚠️ add     |
| **Face enrollment**   | Faces enrolled for consenting students (**BF-05**, by Parent/Teacher) | L6 Art.20            | ⚠️ add     |
