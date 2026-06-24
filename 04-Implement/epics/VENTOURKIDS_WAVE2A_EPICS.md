# VentourKids Wave 2A Epics

## EPIC-LNK-01: Parent Linking
**Epic Name:** Parent Linking Foundation
**Business Goal:** Enable parents to securely link to their child's roster record using approved fallback identifiers without leaking PII.
**Related PRD Sections:** FR-21
**Related UC:** UJ-3
**Related BR:** BR-LINK-01
**Related EDS:** `PARENT_LINKING_EDS.md`
**Related Test Spec:** `PARENT_LINKING_TEST_SPEC.md`
**MVP Boundary:** Core linking and unlinking with robust audit.
**Out of Scope:** Direct parental booking of seats.
**Dependencies:** Roster import (ROS-001).
**Risks:** Fallback identifier matching rules need strict school alignment.
**Done Criteria:** Parent can link to child; unauthorized linking rejected; full audit trail exists.

## EPIC-CON-01: Consent & Biometrics
**Epic Name:** Consent & Biometric Governance
**Business Goal:** Empower parents to strictly control face processing, media visibility, and individual tracking.
**Related PRD Sections:** FR-12, FR-13
**Related UC:** UJ-1, UJ-3
**Related BR:** BR-CONSENT-01
**Related EDS:** `CONSENT_BIOMETRICS_EDS.md`
**Related Test Spec:** `CONSENT_BIOMETRICS_TEST_SPEC.md`
**MVP Boundary:** Granular toggles for face, media, tracking. Face enrollment.
**Out of Scope:** Automatic biometric enrollment without explicit manual teacher/parent gate.
**Dependencies:** Parent Linking (EPIC-LNK-01).
**Risks:** InsightFace commercial licensing constraints.
**Done Criteria:** Consent toggles work; missing consent blocks biometric enrollment.

## EPIC-OPP-01: Operation Planning
**Epic Name:** Tour Readiness and Assignment
**Business Goal:** Enable Tour Managers to assign vehicles, guides, and trackers to execute a tour safely.
**Related PRD Sections:** FR-10, FR-11
**Related UC:** UJ-2
**Related BR:** BR-OP-01
**Related EDS:** `OPERATION_PLANNING_EDS.md`
**Related Test Spec:** `OPERATION_PLANNING_TEST_SPEC.md`
**MVP Boundary:** Assign guides, staff, vehicles, group trackers, and selected individual trackers.
**Out of Scope:** Automatic ML-based scheduling.
**Dependencies:** Consent (EPIC-CON-01), Booking Confirmation (BKG-002).
**Risks:** Validation race conditions near operation freeze.
**Done Criteria:** Tour plan can be assembled, approved, and frozen.

