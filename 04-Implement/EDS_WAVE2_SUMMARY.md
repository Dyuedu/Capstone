# EDS Wave 2 Summary

**Date:** 2026-06-25

## 1. Files Created
1. `04-Implement/parent-linking/PARENT_LINKING_EDS.md`
2. `04-Implement/consent/CONSENT_BIOMETRICS_EDS.md`
3. `04-Implement/operation/OPERATION_PLANNING_EDS.md`
4. `04-Implement/field/FIELD_EXECUTION_ATTENDANCE_EDS.md`
5. `04-Implement/tracking/TRACKING_GPS_LBS_EDS.md`
6. `04-Implement/emergency/EMERGENCY_OFFLINE_EDS.md`
7. `04-Implement/media/MEDIA_LIVESTREAM_EDS.md`
8. `04-Implement/notification/NOTIFICATION_EDS.md`
9. `04-Implement/post-tour/POST_TOUR_DATA_LIFECYCLE_EDS.md`

## 2. Modules Ready for Test Spec
All 9 newly created Wave 2+ modules are structurally designated as Ready for Test Spec. They strictly adhere to the VentourKids constraints (no QR attendance, no direct parent booking, manual headcount support, default group tracking, restricted individual tracker, Spring Boot API compliance).

## 3. Modules Still Draft
None. All listed EDS files contain the complete required section templates.

## 4. Missing Policy Decisions
- InsightFace commercial licensing sign-off remains an open question for full Face Attendance deployment.
- Precise fallback identifier matching rules for Parent Linking need school-by-school agreement.
- Livestream durable recording enablement (default remains off/Demo-Limited).

## 5. Dependencies Between Modules
- **Consent** directly blocks Media, Tracking, and Face Attendance.
- **Operation Planning** blocks Field Execution and Tracking.

## 6. Recommended Next Review Prompt
```text
Act as BMAD QA Architect for VentourKids.
Input: 
- 04-Implement/EDS_WAVE2_SUMMARY.md
- 04-Implement/parent-linking/PARENT_LINKING_EDS.md
- 00-Policy/PHASE-4_Test-Spec.md

Task: Generate Test Specification for Parent Linking.
Do not write code or execute Red Gate yet.
```
