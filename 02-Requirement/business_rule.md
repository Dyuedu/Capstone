# Business Rules — VentourKids (KTBMS)

**Project:** VentourKids – Kids' Tour Booking and Monitoring System  
**Project Code:** KTBMS | **Group:** SEP490-G70  
**Version:** 1.0 | **Date:** 26/06/2026  
**Sources:** Report 1 – Project Introduction (Rev.), Report 3 – Software Requirement Specification

---

## Table of Contents
1. [Identity & Access Management (MF01)](#mf01-identity--access-management)
2. [Sales, Booking & Contract Management (MF02)](#mf02-sales-booking--contract-management)
3. [Student, Parent & School Management (MF03)](#mf03-student-parent--school-management)
4. [Document & Authorization Record Management (MF04)](#mf04-document--authorization-record-management)
5. [Tour Operations & Resource Management (MF05)](#mf05-tour-operations--resource-management)
6. [Attendance & Safety Management (MF06)](#mf06-attendance--safety-management)
7. [Tracking, Communication & Parent Visibility (MF07)](#mf07-tracking-communication--parent-visibility)
8. [Reporting, Governance & Platform Services (MF08)](#mf08-reporting-governance--platform-services)

---

## MF01 — Identity & Access Management

| BR-ID | Business Rule | Source | Priority |
|-------|--------------|--------|----------|
| BR-01 | A user can only access features and data permitted by their assigned role. No cross-role data access is allowed without explicit authorization. | SRS §2.2 Actors, UC-AUTH-02 | High |
| BR-02 | A Booking Request may be created only by an authenticated School Representative or Sales Staff. Guest users cannot create bookings. | SRS UC-SCH-01, UC-SAL-01 | High |
| BR-03 | Role-based access control must enforce that each actor can only view or modify records within their assigned scope (e.g., Sales Staff can only access their assigned booking requests — see BR-49 implementation note re: claim queue). | SRS §2.2 Actors | High |
| BR-04 | Tour packages must have status `PUBLISHED` to be visible to Guest or School Representative users. Unpublished, draft, or deactivated packages must not appear in public listings. | SRS UC-PUB-02, UC-PUB-03, UC-PUB-04 | High |
| BR-05 | Student roster records must include required identifiers: student name, school, class, grade, date of birth or student code, and at least one parent/guardian contact. | SRS UC-SCH-03 | High |
| BR-06 | Student roster import must follow the approved template format. Records failing validation must be rejected with field-level error details returned to the uploader. | SRS UC-SCH-03 | High |
| BR-07 | Roster imports preserve every valid row, including rows with duplicate student identifiers. The uploader may use “replace all” to replace the active roster with the new file. | Product decision | Medium |
| BR-14 | Teacher/School Supervisor accounts may only be created by request from an authenticated School Representative associated with the relevant school and tour. | SRS UC-SCH-05 | High |
| BR-15 | A Teacher account must be linked to at least one school and one class before it can be assigned to a tour operation. | SRS UC-SCH-05 | Medium |
| BR-49 | A Sales Staff member can only view or update booking requests explicitly assigned to them or managed under their portfolio. | SRS UC-SAL-02, UC-SAL-03 | High |
| BR-54 | Tour package search and filter results must be restricted to published, non-expired packages only. Archived or deactivated packages must be excluded from public results. | SRS UC-PUB-02, UC-PUB-03 | High |
| BR-57 | A Teacher may only access student information, medical records, and tour data for students assigned to their class/group and tour. | SRS UC-TEA-01, UC-TEA-02 | High |
| BR-65 | All user actions modifying sensitive records (roster, authorization status, medical notes, tracker assignments, attendance overrides, incident records, payment) must be recorded in an audit log with actor identity, timestamp, and action detail. | SRS UC-ADM-02 | High |
| BR-69 | Public-facing content (homepage, tour packages, news, contact) must not require authentication. Authentication must only be enforced for protected data and operations. | SRS UC-PUB-01–06 | High |
| BR-109 | Session tokens must expire after a configured idle timeout. Expired sessions must require re-authentication before any protected operation is permitted. | SRS UC-AUTH-02, UC-ADM-03 | High |

---

## MF02 — Sales, Booking & Contract Management

| BR-ID | Business Rule | Source | Priority |
|-------|--------------|--------|----------|
| BR-08 | A Booking Request must be in `PENDING` or `IN_CONSULTATION` status before a proposal or quotation can be created against it. | SRS UC-SAL-04 | High |
| BR-09 | A proposal or quotation must include: package reference, estimated total price, deposit amount, payment due date, payment terms, and service validity period. | SRS UC-SAL-04 | High |
| BR-10 | Only one active proposal may exist per Booking Request at any given time. A new proposal version supersedes the previous one. | SRS UC-SAL-04 | High |
| BR-11 | A contract document must be uploaded before a Booking Request can be submitted for approval and converted to a confirmed Tour Instance. | SRS UC-SAL-05, UC-SAL-06 | High |
| BR-12 | Contract approval must be performed by an authorized Tour Manager. Sales Staff cannot self-approve their own contracts. | SRS UC-SAL-06, UC-TM-07 | High |
| BR-13 | A Tour Instance can only be confirmed by the Tour Manager after: the proposal is accepted by the school, the contract is approved, and required prerequisites are met. | SRS UC-TM-07 | High |
| BR-110 | A proposal becomes void and must be re-created if the School Representative rejects it or if its validity period expires before acceptance. | SRS UC-SCH-04, UC-SAL-04 | High |
| BR-112 | A proposal accepted by the School Representative cannot be modified. Any change requires a new proposal version sent for school review. | SRS UC-SCH-04, UC-SAL-04 | High |
| BR-117 | Booking Request status must progress sequentially: DRAFT → PENDING → IN_CONSULTATION → PROPOSAL_SENT → ACCEPTED → CONTRACT_UPLOADED → CONTRACT_APPROVED → CONFIRMED. Out-of-sequence transitions must be rejected. | SRS UC-SCH-02, UC-SAL-02 | High |
| BR-118 | The system must maintain a full status history log for every Booking Request, recording each transition, the responsible actor, and the timestamp. | SRS UC-SCH-02 | Medium |

> **Implementation note on BR-49 (added 2026-07-02, `04-Implement/booking`):** No pre-assignment/routing rule (round-robin, territory, workload-based) exists between "Booking Request created" and "Sales Staff assigned". A newly created Booking Request has no Sales Staff owner. "Assigned to them" in BR-49/BR-03 is realized as a **self-service claim queue**: any authenticated Sales Staff account can see and `claim` (`PATCH /bookings/:id/claim`) any `PENDING`, not-yet-claimed Booking Request, first-come-first-served. Once claimed, BR-49 ownership scoping applies as written (only the claiming Sales Staff, or Tour Manager/Admin, can view/update it). See ADR-03 §4 (`claim` transition) and `KTBMS-BOOKING-EDS-000_Overview.md` §2 for the implementation detail. If the business intends a deterministic auto-assignment rule instead of self-service claiming, this needs a product/BA decision — it is not currently specified anywhere in the source requirements reviewed (SRS, ERD, `workflow_booking.md`).

---

## MF03 — Student, Parent & School Management

| BR-ID | Business Rule | Source | Priority |
|-------|--------------|--------|----------|
| BR-16 | A Parent can only link to a child using verified identification: child's CCCD/personal ID, or a fallback combination of school internal student code, date of birth, and registered parent phone number. | SRS UC-PAR-01 | High |
| BR-17 | A parent account may be linked to multiple children. A child record may only be linked to a maximum of two parent/guardian accounts. | SRS UC-PAR-01, UC-PAR-02 | High |
| BR-18 | Parent-child linking must be verified against existing student roster records uploaded by the School Representative. An unmatched linking attempt must be rejected. | SRS UC-PAR-01 | High |
| BR-19 | A Student profile must belong to exactly one school and one class at any given time within a tour context. | SRS UC-SCH-03 | High |
| BR-20 | Medical notes, allergy information, and emergency health data for a student must only be visible to authorized staff (Teacher, Tour Guide, Tour Manager) during the active tour window. Post-tour access is governed by retention and privacy policy. | Report1 §5.3.1, SRS §5.2 | High |
| BR-21 | A Teacher may provide or update student medical information only when authorized by the school or parent through school-confirmed settings. | SRS UC-TEA-02 | High |
| BR-22 | Student welfare and health data are treated as sensitive personal data. Access must be restricted to authorized roles and must not be shared with unauthorized third parties. | Report1 §2.2.2, SRS §5.2 | High |

---

## MF04 — Document & Authorization Record Management

| BR-ID | Business Rule | Source | Priority |
|-------|--------------|--------|----------|
| BR-23 | Required participation consent and commitment documents are collected and managed by the school through paper-based procedures. The system records school-confirmed authorization status for operational control only — it does not manage dynamic in-app parent consent. | Report1 EX-09, SRS §1.1 | High |
| BR-24 | Authorization records for face attendance, media visibility, livestream access, and individual tracker assignment must be set by the School Representative or delegated Teacher. A Parent may only view their child's authorization status in the MVP. | SRS UC-PAR-05, UC-PAR-06, UC-PAR-07 | High |
| BR-25 | Face enrollment and face-assisted attendance for a student can only proceed if a school-confirmed face authorization record exists for that student. | SRS UC-TEA-03, UC-ATT-02 | High |
| BR-26 | Media upload and media visibility for a student can only be enabled if a school-confirmed media authorization record exists. | SRS UC-PAR-06, UC-MED-01, UC-MED-02 | High |
| BR-27 | Livestream access for an Observer or Parent is only permitted if the linked student has school-confirmed livestream authorization AND the tour is currently in LIVE status. | SRS UC-OBS-03, UC-LIV-01 | High |
| BR-28 | Individual GPS/LBS tracker assignment for a student requires: (1) school-confirmed tracker authorization, (2) a valid operational reason, (3) device availability, (4) Tour Manager approval. | SRS UC-OPS-07, UC-TRK-02 | High |
| BR-29 | Authorization status records must be immutable once confirmed by the school for a specific tour. Any change requires a new record with actor identity, timestamp, and reason. | SRS §MF04 | High |

---

## MF05 — Tour Operations & Resource Management

| BR-ID | Business Rule | Source | Priority |
|-------|--------------|--------|----------|
| BR-30 | An Operation Plan may only be created for a confirmed Tour Instance. No operation plan may be created for a booking request that has not reached `CONFIRMED` status. | SRS UC-OPS-02 | High |
| BR-31 | An Operation Plan must include: itinerary with all checkpoints and activities, at least one vehicle assignment with driver, at least one Tour Guide assignment, attendance list, and emergency contacts before it can be submitted for review. | SRS UC-OPS-09 | High |
| BR-32 | Vehicle assignment must validate: vehicle capacity ≥ assigned student count for that group, driver availability, and valid transport provider status. | SRS UC-OPS-04 | High |
| BR-33 | Tour Guide assignment must validate: guide availability on the tour date, capacity constraints, and no conflicting tour assignments. | SRS UC-OPS-05 | High |
| BR-34 | GPS/LBS tracker devices must be registered with a unique device code and QR code before assignment. | SRS UC-TRK-01 | High |
| BR-35 | A GPS/LBS tracker device can only be assigned to one active tour target (vehicle or selected student) at a time. Dual-assignment of the same device is not permitted. | SRS UC-TRK-02 | High |
| BR-36 | The Operation Plan must be locked before tour execution starts. Changes to itinerary, vehicle, guide, and roster assignments after locking require Tour Manager authorization and must be logged. | SRS UC-OPS-16 | High |
| BR-37 | The Tour Manager must review and either approve or return the Operation Plan before the plan can be locked and the tour can begin. | SRS UC-TM-04, UC-OPS-09 | High |
| BR-55 | The School Representative must confirm the final student count before the Operation Plan is locked. Post-lock roster changes require Tour Manager approval. | SRS UC-SCH-07, UC-OPS-16 | High |
| BR-100 | Itinerary checkpoints must be listed in chronological order. Expected time and location must be specified for each checkpoint. | SRS UC-OPS-03 | Medium |
| BR-105 | An Operation Report can only be generated after the tour status is set to `COMPLETED` and all checkpoint attendance sessions are closed. | SRS UC-OPS-13, UC-TM-08 | High |
| BR-107 | Tour feedback from a School Representative can only be submitted after the tour status is `COMPLETED`. | SRS UC-SCH-08 | Medium |

---

## MF06 — Attendance & Safety Management

| BR-ID | Business Rule | Source | Priority |
|-------|--------------|--------|----------|
| BR-38 | Attendance sessions must be tied to a specific checkpoint, vehicle/group, or activity defined in the approved Operation Plan. Ad-hoc sessions without a valid checkpoint reference are not permitted. | SRS UC-ATT-01 | High |
| BR-39 | Face attendance is an operational support tool. It produces attendance suggestions with confidence scores. Final confirmation must be performed by the Teacher or Tour Guide via manual review and override. | Report1 LI-03, SRS UC-ATT-03 | High |
| BR-40 | Face attendance can only be initiated for students who have both a school-confirmed face authorization AND a registered face enrollment record. | SRS UC-ATT-02, UC-TEA-03 | High |
| BR-41 | Manual attendance override must require: actor identity, timestamp, checkpoint, affected student, new status, and a mandatory reason note. All overrides must be recorded in the audit log. | SRS UC-ATT-04 | High |
| BR-42 | Attendance sessions must be formally closed by the Teacher or Tour Guide before attendance records are finalized into the official operation record. | SRS UC-ATT-05 | High |
| BR-43 | When a student is marked missing by a Teacher or Tour Guide, the system must immediately notify the Tour Manager and all assigned Guides. If unresolved within the configured escalation timer, severity must automatically escalate. | SRS UC-EMG-01 | High |
| BR-44 | Incident reports must include: incident type, severity level, time, location, description, and the reporting actor's identity. Evidence attachment is optional but encouraged. | SRS UC-INC-01, UC-INC-02 | High |
| BR-45 | Incident acknowledgement must be performed by a Tour Manager or Tour Operator Staff. An unacknowledged incident must remain PENDING and trigger re-notification based on configured escalation timer. | SRS UC-INC-03, UC-INC-04 | High |
| BR-46 | An incident may only be closed with `RESOLVED` status when the Tour Manager records a resolution summary confirming all follow-up actions are completed. | SRS UC-INC-05 | High |
| BR-84 | Student health and welfare data (allergies, medical conditions, emergency instructions) must only be accessible to authorized operational staff during the active tour window. Post-tour access is governed by data retention policy. | Report1 §2.2.2, SRS §5.2 | High |

---

## MF07 — Tracking, Communication & Parent Visibility

| BR-ID | Business Rule | Source | Priority |
|-------|--------------|--------|----------|
| BR-47 | Vehicle-based GPS/LBS tracking is the default and mandatory location layer during transportation. Individual GPS/LBS trackers may only be assigned to selected students requiring higher supervision — not to all students by default. | Report1 §5.1, SRS §1.1, LI-01 | High |
| BR-48 | GPS/LBS tracker replacement in the field must be performed via QR code scan of the spare device. The replacement must be recorded with: old device ID, new device ID, replacement actor, timestamp, and reason. | Report1 §5.1, SRS UC-GUI-06 | High |
| BR-50 | Real-time vehicle tracking visibility is available to Teacher, Tour Manager, and Tour Operator Staff. Parent tracking visibility is limited to authorized location summaries, not raw GPS coordinates. | SRS UC-TEA-04, UC-PAR-08 | High |
| BR-51 | Selected individual tracker location is only visible to Tour Manager, Tour Operator Staff, and assigned Tour Guide. Parents can view an authorized tracker status summary only if tracker authorization is confirmed. | SRS UC-PAR-07, UC-TM-05 | High |
| BR-52 | Telemetry payloads from GPS/LBS devices must include: device identifier, timestamp (UTC), GPS/LBS coordinate or cell data, battery level, and signal quality. Payloads failing required field validation must be rejected and logged. | SRS UC-TRK-03 | High |
| BR-53 | Notification delivery must support priority levels: CRITICAL (emergency/incident), HIGH (attendance issue, tracker alert), NORMAL (schedule update, media approval), LOW (reminders). CRITICAL notifications must use push + fallback email/SMS if primary delivery fails. | SRS UC-NOT-03, UC-NOT-04 | High |
| BR-58 | Media (photos, videos) uploaded to the system must pass content moderation review before they are visible to Parents or Observers. Moderators must be Tour Guide, Tour Operator Staff, or Tour Manager. | SRS UC-MED-01, UC-MED-02 | High |
| BR-59 | A livestream session may only be started by an authorized Teacher or Accompanying Parent assigned to the specific tour and only when system conditions (network, policy, schedule) permit. | SRS UC-TEA-06, UC-PAR-11 | High |
| BR-60 | Livestream recordings must be stored according to system-configured retention policy. Post-expiry recordings must be automatically deleted. Access after tour completion is restricted to authorized roles within the retention window. | SRS UC-LIV-02, UC-ADM-06 | High |
| BR-61 | All uploaded files (documents, face samples, media, evidence) must be stored in the approved external storage service (Cloudinary/S3) and linked to the relevant entity record. Files must not be stored locally in the application database. | SRS §2.2 Actors | High |
| BR-62 | Face sample images uploaded for face enrollment must pass a minimum quality threshold (face detection, resolution, lighting) before being accepted. Low-quality images must be rejected with a specific error message. | SRS UC-TEA-03, UC-ATT-02 | High |

---

## MF08 — Reporting, Governance & Platform Services

| BR-ID | Business Rule | Source | Priority |
|-------|--------------|--------|----------|
| BR-63 | The AI Assistant must only generate responses based on: approved public tour content, FAQ/policy documents, and authorized user-specific context. It must not disclose data outside the user's permission scope. | SRS UC-AI-01, UC-AI-02, UC-AI-03, LI-06 | High |
| BR-64 | If the AI Assistant cannot answer a question with sufficient confidence from approved sources, it must explicitly redirect the user to the appropriate human contact (sales staff, tour guide, school representative, or tour manager). | SRS UC-AI-03 | High |
| BR-66 | Audit logs must be immutable. Once written, an audit log entry cannot be modified or deleted through normal system operations. Retention and archival are governed by Admin-configured policy. | SRS UC-ADM-02, UC-ADM-06 | High |
| BR-67 | The system must support offline field operation for: manual headcount, incident reporting, checkpoint status update, and tracker QR replacement. Offline records must be queued and synchronized when network connectivity is restored. | Report1 §5.4, SRS UC-FLD-01, LI-02 | High |
| BR-68 | Data retention periods must be configurable by Admin for each data category: tour history, location/telemetry data, livestream recordings, media files, incident records, and audit logs. Records beyond the configured retention period must be automatically scheduled for deletion or anonymization. | SRS UC-ADM-06 | High |
| BR-70 | A parent can request account data anonymization/erasure. The system must process erasure for the parent account and parent-child link. School-managed student roster identifiers are governed by school request, retention expiry, or legal basis — not by individual parent erasure alone. | SRS UC-ACC-03, §5.2 | High |
| BR-71 | System configuration policies (tracking, authorization, notification, AI boundary, media, retention) must only be modifiable by Admin or authorized Tour Manager within their permitted scope. | SRS UC-ADM-03 | High |
| BR-72 | Post-tour history visible to a Parent must be limited to the configured retention window. Real-time location, live attendance, and active livestreams are unavailable after tour closure. | SRS UC-PAR-13 | High |
| BR-73 | The Operation Report generated post-tour must consolidate: attendance summary per checkpoint, incident log, tracker assignment summary, media moderation notes, pre-departure and end-tour checklist outcomes, and handover confirmation. | SRS UC-OPS-13, UC-TM-08 | High |
| BR-74 | Invoice creation is only permitted for a Tour Instance in `CONFIRMED` or later status. Invoices cannot be created for draft or pending bookings. | SRS UC-PAY-01 | High |
| BR-75 | All payment records must include: payment amount, payment date, payment method, and the identity of the recording actor. Adjustments (refunds) must include a reason and evidence where available. | SRS UC-PAY-02, UC-PAY-04 | High |

---

## Summary

| Feature Module | # Business Rules |
|----------------|:---------------:|
| MF01 — Identity & Access Management | 15 |
| MF02 — Sales, Booking & Contract Management | 10 |
| MF03 — Student, Parent & School Management | 7 |
| MF04 — Document & Authorization Record Management | 7 |
| MF05 — Tour Operations & Resource Management | 12 |
| MF06 — Attendance & Safety Management | 10 |
| MF07 — Tracking, Communication & Parent Visibility | 11 |
| MF08 — Reporting, Governance & Platform Services | 11 |
| **Total** | **83** |

---

*Generated from: Report1_Project_Introduction_revised.docx.md + Report3_Software_Requirement_Specification.docx.md*  
*See also: [traceability_matrix.md](./traceability_matrix.md)*
