# VentourKids Master Traceability Matrix

**Date:** 2026-06-25
**Implementation Allowed:** NO

| Module | PRD / BR / UC / NFR | Epic / Story | EDS File & Clause | Test Spec File & TC IDs | Review Status | Data Sensitivity | RBAC / Audit Rule | Red Gate Req. | Current Status |
|--------|---------------------|--------------|-------------------|-------------------------|---------------|------------------|-------------------|---------------|----------------|
| Authentication & RBAC | FR-4..6 / BR-1 / UJ-1,8 / Security | EPIC-W1-AUTH / AUTH-001..003 | AUTHENTICATION_RBAC_EDS.md (Security.Tokens) | AUTH_TEST_SPEC.md (VTK-TS-AUTH-001..005) | PASS | High (Tokens/PII) | ADMIN, USER / LOGIN_SUCCESS | YES | READY_FOR_FUTURE_RED_GATE |
| Audit & Compliance | FR-33 / BR-5 / UJ-4,6 / Auditability | EPIC-W1-AUD / AUD-001 | AUDIT_COMPLIANCE_EDS.md (Audit.Events) | AUDIT_TEST_SPEC.md (VTK-TS-AUD-001..003) | PASS | High | ADMIN / AUDIT_LOG | YES | READY_FOR_FUTURE_RED_GATE |
| Booking & Contract | FR-8..9 / BR-2 / UJ-1 / Consistency | EPIC-W1-BKG / BKG-001..003 | BOOKING_CONTRACT_EDS.md (Booking.API) | BOOKING_TEST_SPEC.md (VTK-TS-BKG-001..004) | PASS | Low | SCHOOL / BOOKING_CONFIRMED | YES | READY_FOR_FUTURE_RED_GATE |
| Roster & Documentation | FR-10..12 / BR-3 / UJ-1,3 / Privacy | EPIC-W1-ROS / ROS-001..004 | ROSTER_DOCUMENTATION_EDS.md (Roster.Import) | ROSTER_TEST_SPEC.md (VTK-TS-ROS-001..005) | PASS | High (PII) | SCHOOL, STAFF / ROSTER_IMPORTED | YES | READY_FOR_FUTURE_RED_GATE |
| Parent Linking | FR-21 / BR-4 / UJ-3 / Privacy | EPIC-W2A-LNK / LNK-001..003 | PARENT_LINKING_EDS.md (Parent.Link) | PARENT_LINKING_TEST_SPEC.md (VTK-TS-LNK-001..004) | PASS | High (CCCD/Contact) | PARENT, STAFF / LINK_CREATED | YES | READY_FOR_FUTURE_RED_GATE |
| Consent & Biometrics | FR-12..13 / BR-4 / UJ-1,3 / Privacy | EPIC-W2A-CON / CON-001..004 | CONSENT_BIOMETRICS_EDS.md (Consent.Flags) | CONSENT_TEST_SPEC.md (VTK-TS-CON-001..005) | PASS | High (Consent Flags) | PARENT / CONSENT_UPDATED | YES | READY_FOR_FUTURE_RED_GATE |
| Operation Planning | FR-10..11 / BR-2 / UJ-2 / Reliability | EPIC-W2A-OPP / OPP-001..003 | OPERATION_PLANNING_EDS.md (Plan.Assign) | OPERATION_PLANNING_TEST_SPEC.md (VTK-TS-OPP-001..004) | PASS | Med | STAFF / TOUR_ASSIGNED | YES | READY_FOR_FUTURE_RED_GATE |
| Field Execution & Attendance | FR-14..16 / BR-3 / UJ-2,5 / Latency | EPIC-W2B-FLD / FLD-001..010 | FIELD_EXECUTION_ATTENDANCE_EDS.md (Attend.Sync) | FIELD_EXECUTION_ATTENDANCE_TEST_SPEC.md (VTK-TS-FLD-001..010) | PASS | Med | GUIDE / ATTENDANCE_LOG | YES | READY_FOR_FUTURE_RED_GATE |
| Tracking GPS/LBS | FR-17..20 / BR-3 / UJ-3,5 / Latency | EPIC-W2B-TRK / TRK-001..009 | TRACKING_GPS_LBS_EDS.md (GPS.Stream) | TRACKING_GPS_LBS_TEST_SPEC.md (VTK-TS-TRK-001..009) | PASS | High (Location) | GUIDE, PARENT / TRACKER_ASSIGN | YES | READY_FOR_FUTURE_RED_GATE |
| Emergency & Offline | FR-24..25 / BR-5 / UJ-4 / Reliability | EPIC-W2B-EMG / EMG-001..010 | EMERGENCY_OFFLINE_EDS.md (Sync.Fallback) | EMERGENCY_OFFLINE_TEST_SPEC.md (VTK-TS-EMG-001..010) | PASS | High (Incident) | GUIDE, ADMIN / INCIDENT_LOG | YES | READY_FOR_FUTURE_RED_GATE |
| Media & Livestream | FR-26..27 / BR-4 / UJ-6..7 / Storage | EPIC-W2C-MED / MED-001..008 | MEDIA_LIVESTREAM_EDS.md (Media.Upload) | MEDIA_LIVESTREAM_TEST_SPEC.md (VTK-TS-MED-001..008) | PASS | High (Photos/Video) | PARENT, GUIDE / MEDIA_UPLOAD | YES | READY_FOR_FUTURE_RED_GATE |
| Notification | FR-30 / BR-2 / UJ-All / Latency | EPIC-W2C-NOT / NOT-001..006 | NOTIFICATION_EDS.md (Notify.Dispatch) | NOTIFICATION_TEST_SPEC.md (VTK-TS-NOT-001..006) | PASS WITH CONCERNS | Low | ALL / NOTIF_SENT | YES | DOCUMENTED_BLOCKER |
| Post-Tour Data Lifecycle | FR-34 / BR-5 / UJ-9 / Retention | EPIC-W2C-PTD / PTD-001..005 | POST_TOUR_DATA_LIFECYCLE_EDS.md (Data.Purge) | POST_TOUR_DATA_LIFECYCLE_TEST_SPEC.md (VTK-TS-PTD-001..005) | PASS | High (Data Wiping) | ADMIN / PURGE_EXEC | YES | READY_FOR_FUTURE_RED_GATE |
