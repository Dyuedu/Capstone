# VentourKids Wave 2B Epics

## EPIC-W2B-FLD: Field Execution & Attendance
* **Epic ID:** EPIC-W2B-FLD
* **Epic name:** Field Execution & Attendance
* **Business goal:** Accurately track student attendance in the field using manual and face validation.
* **Related PRD sections:** FR-14, FR-15, FR-16, FR-35
* **Related UC:** UJ-2, UJ-5
* **Related BR:** BR-FIELD-01
* **Related EDS:** FIELD_EXECUTION_ATTENDANCE_EDS.md
* **Related Test Spec:** FIELD_EXECUTION_ATTENDANCE_TEST_SPEC.md §3 Test Case Specification
* **MVP boundary:** Must support manual headcount and basic face validation.
* **Demo-Limited boundary:** N/A
* **Out of scope:** QR attendance is strictly prohibited. Direct parent booking.
* **Dependencies:** Auth & RBAC module.
* **Risks:** Synchronization issues in offline scenarios.
* **Done criteria:** All stories tested, Red Gate passed, no QR attendance code present.

## EPIC-W2B-TRK: Tracking GPS/LBS
* **Epic ID:** EPIC-W2B-TRK
* **Epic name:** Tracking GPS/LBS
* **Business goal:** Provide reliable group-level and consented individual-level location tracking.
* **Related PRD sections:** FR-17, FR-18, FR-19, FR-20
* **Related UC:** UJ-3, UJ-5, UJ-9
* **Related BR:** BR-TRACK-01
* **Related EDS:** TRACKING_GPS_LBS_EDS.md
* **Related Test Spec:** TRACKING_GPS_LBS_TEST_SPEC.md §3 Test Case Specification
* **MVP boundary:** Group/vehicle tracking is default. Individual only when consented.
* **Demo-Limited boundary:** N/A
* **Out of scope:** Continuous high-frequency individual tracking without consent.
* **Dependencies:** Field Execution module.
* **Risks:** Location privacy leaks.
* **Done criteria:** Strict role-based location viewing enforced, no PII leakage, tested via Red Gate.

## EPIC-W2B-EMG: Emergency & Offline
* **Epic ID:** EPIC-W2B-EMG
* **Epic name:** Emergency & Offline
* **Business goal:** Handle offline synchronization and missing student incidents reliably.
* **Related PRD sections:** FR-24, FR-25
* **Related UC:** UJ-4
* **Related BR:** BR-INC-01
* **Related EDS:** EMERGENCY_OFFLINE_EDS.md
* **Related Test Spec:** EMERGENCY_OFFLINE_TEST_SPEC.md §3 Test Case Specification
* **MVP boundary:** Handle basic offline queuing and missing student notification.
* **Demo-Limited boundary:** N/A
* **Out of scope:** Integration with physical emergency services.
* **Dependencies:** Tracking GPS/LBS module, Notification module.
* **Risks:** Missing critical syncs after coming online.
* **Done criteria:** Robust sync strategy proven by tests, missing student flows validated.


## Traceability Note
Traceability complete for Wave 2B. All epics linked to stories, PRD, and EDS.
