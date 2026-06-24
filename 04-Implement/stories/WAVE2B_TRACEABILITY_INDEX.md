# Wave 2B Traceability Index

## 1. Field Execution & Attendance
- **EDS File**: `FIELD_EXECUTION_ATTENDANCE_EDS.md`
- **EDS Sections & Headings**:
  - `§6 Domain Events & API Specification`
  - `§7 Technical Contract Definitions`
  - `§8 Security & Compliance`
  - `§9 Operation & Resilience`
  - `§10 QA & Verification`
- **Technical Contract Clauses**:
  - FLD-CTR-01: Manual Headcount Contract
  - FLD-CTR-02: Checkpoint/Activity Selection Contract
  - FLD-CTR-03: Student Status Note Contract
  - FLD-CTR-04: Final Handover Confirmation Contract
  - FLD-CTR-05: Incident Report Contract (Field View)
  - FLD-CTR-06: Explicit Prohibition of QR Attendance
  - FLD-CTR-07: Field Action Audit Contract
  - FLD-CTR-08: Offline field action behavior
- **Test Spec File**: `FIELD_EXECUTION_ATTENDANCE_TEST_SPEC.md`
- **Test Spec Section**: `§3 Test Case Specification`
- **Test Case IDs**: `FLD-TC-001`, `FLD-TC-002`, `FLD-TC-003`, `FLD-TC-004`, `FLD-TC-005`, `FLD-TC-006`, `FLD-TC-007`, `FLD-TC-008`, `FLD-TC-009`

## 2. Tracking GPS/LBS
- **EDS File**: `TRACKING_GPS_LBS_EDS.md`
- **EDS Sections & Headings**:
  - `§6 Domain Events & API Specification`
  - `§7 Technical Contract Definitions`
  - `§8 Security & Compliance`
  - `§9 Operation & Resilience`
- **Technical Contract Clauses**:
  - TRK-CTR-01: Telemetry Ingestion Contract
  - TRK-CTR-02: GPS/LBS/Last Known Location Processing Contract
  - TRK-CTR-03: Tracker State Calculation Contract
  - TRK-CTR-04: Alert Creation Contract
  - TRK-CTR-05: Group/Vehicle Tracker Default Rule
  - TRK-CTR-06: Selected Individual Tracker Visibility Rule
  - TRK-CTR-07: Role/Scope-based Location Visibility Rule
  - TRK-CTR-08: Tracking Access Audit Contract
- **Test Spec File**: `TRACKING_GPS_LBS_TEST_SPEC.md`
- **Test Spec Section**: `§3 Test Case Specification`
- **Test Case IDs**: `TRK-TC-001`, `TRK-TC-002`, `TRK-TC-003`, `TRK-TC-004`, `TRK-TC-005`, `TRK-TC-006`, `TRK-TC-007`

## 3. Emergency & Offline
- **EDS File**: `EMERGENCY_OFFLINE_EDS.md`
- **EDS Sections & Headings**:
  - `§6 Domain Events & API Specification`
  - `§7 Technical Contract Definitions`
  - `§8 Security & Compliance`
  - `§9 Operation & Resilience`
- **Technical Contract Clauses**:
  - EMG-CTR-01: Offline Operation Record Contract
  - EMG-CTR-02: Offline Sync, Idempotency & Conflict Resolution Contract
  - EMG-CTR-03: Tracker Replacement Contract
  - EMG-CTR-04: Missing Student Escalation Evidence Package
  - EMG-CTR-05: Emergency Severity/Timer Policy Contract
  - EMG-CTR-06: Critical Notification Fallback Contract
  - EMG-CTR-07: Emergency/Offline Audit Contract
- **Test Spec File**: `EMERGENCY_OFFLINE_TEST_SPEC.md`
- **Test Spec Section**: `§3 Test Case Specification`
- **Test Case IDs**: `EMG-TC-001`, `EMG-TC-002`, `EMG-TC-003`, `EMG-TC-004`, `EMG-TC-005`, `EMG-TC-006`
