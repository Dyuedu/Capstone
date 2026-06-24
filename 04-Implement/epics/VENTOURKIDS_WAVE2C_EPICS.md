# VentourKids Wave 2C Epics

**Date:** 2026-06-25
**Status:** READY FOR REVIEW

## 1. EPIC-W2C-MED: Media & Livestream

* **Epic ID:** EPIC-W2C-MED
* **Epic Name:** Media & Livestream
* **Business Goal:** Provide secure photo, video, and livestream access for parents while strictly enforcing consent and privacy constraints.
* **Related PRD Sections:** FR-26, FR-27
* **Related UC/UJ:** UJ-6, UJ-7
* **Related BR:** BR-MED-01
* **Related EDS:** MEDIA_LIVESTREAM_EDS.md
* **Related Test Spec:** MEDIA_LIVESTREAM_TEST_SPEC.md
* **MVP Boundary:** Basic media upload and viewing with consent filtering.
* **Demo-Limited Boundary:** Livestream might be mocked or limited to metadata creation.
* **Out of Scope:** Frontend UI, open public sharing, non-consent media access.
* **Dependencies:** EPIC-W2A-CON (Consent), EPIC-W2A-LNK (Parent Linking).
* **Risks:** Privacy breach if consent checks fail.
* **Done Criteria:** Media upload works, consent filtering is active, unauthorized access blocked, and audit logs recorded.

## 2. EPIC-W2C-NOT: Notification

* **Epic ID:** EPIC-W2C-NOT
* **Epic Name:** Notification
* **Business Goal:** Deliver timely system, booking, and emergency alerts based on user role without leaking sensitive info.
* **Related PRD Sections:** FR-30
* **Related UC/UJ:** All
* **Related BR:** BR-NOT-01
* **Related EDS:** NOTIFICATION_EDS.md
* **Related Test Spec:** NOTIFICATION_TEST_SPEC.md
* **MVP Boundary:** Basic email/push fanout for critical events.
* **Demo-Limited Boundary:** Email sending might use a mock SMTP server.
* **Out of Scope:** Complex notification preferences UI.
* **Dependencies:** All event-generating modules.
* **Risks:** Notification spam or PII leakage in payload.
* **Done Criteria:** Notifications are delivered according to scope, retries work, PII is masked, and audits are logged.

## 3. EPIC-W2C-ARC: Post-Tour Data Lifecycle

* **Epic ID:** EPIC-W2C-ARC
* **Epic Name:** Post-Tour Data Lifecycle
* **Business Goal:** Handle tour closure, generate summaries, and enforce data retention/anonymization policies for privacy compliance.
* **Related PRD Sections:** FR-34
* **Related UC/UJ:** UJ-9
* **Related BR:** BR-ARC-01
* **Related EDS:** POST_TOUR_DATA_LIFECYCLE_EDS.md
* **Related Test Spec:** POST_TOUR_DATA_LIFECYCLE_TEST_SPEC.md
* **MVP Boundary:** Basic tour closure and data purge after retention period.
* **Out of Scope:** Advanced analytics dashboards.
* **Dependencies:** EPIC-W2B-FLD (Field Execution).
* **Risks:** Accidental data deletion or failure to purge PII.
* **Done Criteria:** Tour can be closed, summaries generated, PII purged after retention limit, and actions audited.
