# Wave 2C Contract Gap Register

| Story ID | Module | Claimed Endpoint | In EDS | Claimed DTO | In EDS | Claimed DB Impact | In EDS | Claimed Role/Perm | In EDS | Claimed Audit | In EDS | Claimed TC | In Test Spec | Action |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ARC-001 | ARC | POST /api/v1/admin/tours/{tourId}/archive | yes | N/A | no | Updates Tour status, writes ArchiveJob | no | Requires ADMIN role. | no | TOUR_ARCHIVED | no | VTK-TS-ARC-001 / ARC-TC-001 | no | KEEP |
| ARC-002 | ARC | N/A | no | N/A | no | Reads various tables, writes Summary | no | Internal. | no | SUMMARY_GENERATED | no | VTK-TS-ARC-001 / ARC-TC-001 | no | ADD_TO_EDS |
| ARC-003 | ARC | GET /api/v1/summary/child/{childId} | no | N/A | no | Reads Summary | no | Requires PARENT role, linked child check. | no | SUMMARY_VIEWED | no | VTK-TS-ARC-001 / ARC-TC-001 | no | ADD_TO_EDS |
| ARC-004 | ARC | GET /api/v1/summary/school/{tourId} | no | N/A | no | Reads Summary | no | Requires SCHOOL role, scope check. | no | SUMMARY_VIEWED | no | VTK-TS-ARC-001 / ARC-TC-001 | no | ADD_TO_EDS |
| ARC-005 | ARC | N/A (Scheduled Job) | no | N/A | no | Deletes/Anonymizes PII across tables | no | Internal Job. | no | DATA_PURGED | no | VTK-TS-ARC-001 / ARC-TC-002 | no | ADD_TO_EDS |
| ARC-006 | ARC | GET /api/v1/summary/* | no | N/A | no | N/A | no | Strict RBAC. | no | UNAUTHORIZED_ARCHIVE_ACCESS | no | VTK-TS-ARC-001 / ARC-TC-001 | no | ADD_TO_EDS |
| ARC-007 | ARC | N/A | no | N/A | no | Writes to AuditLog | no | Internal Audit. | no | PURGE_AUDIT_LOGGED | no | VTK-TS-ARC-001 / ARC-TC-002 | no | ADD_TO_EDS |
| MED-001 | MED | GET /api/v1/media | no | N/A | no | Reads TourMedia | no | Requires PARENT role, linked child check. | no | MEDIA_VIEWED | no | VTK-TS-MED-001 / MED-TC-001 | no | ADD_TO_EDS |
| MED-002 | MED | POST /api/v1/media/upload | yes | N/A | no | Writes to TourMedia | no | Requires GUIDE role, assignment check. | no | MEDIA_UPLOADED | no | VTK-TS-MED-001 / MED-TC-001 | no | KEEP |
| MED-003 | MED | N/A (Internal filter) | no | N/A | no | Reads Consent flags | no | Consent enforcement. | no | CONSENT_CHECK_FAILED | no | VTK-TS-MED-001 / MED-TC-002 | no | ADD_TO_EDS |
| MED-004 | MED | POST /api/v1/livestream | no | N/A | no | Writes to LivestreamMetadata | no | Requires GUIDE role. | no | LIVESTREAM_STARTED | no | VTK-TS-MED-001 / MED-TC-001 | no | ADD_TO_EDS |
| MED-005 | MED | GET /api/v1/media/* | no | N/A | no | N/A | no | Strict RBAC. | no | UNAUTHORIZED_MEDIA_ACCESS | no | VTK-TS-MED-001 / MED-TC-002 | no | ADD_TO_EDS |
| MED-006 | MED | N/A | no | N/A | no | Writes to AuditLog | no | Internal Audit. | no | MEDIA_AUDIT_LOGGED | no | VTK-TS-MED-001 / MED-TC-001 | no | ADD_TO_EDS |
| NOT-001 | NOT | N/A (Event Listener) | no | N/A | no | Writes to Notification | no | Scope enforced. | no | NOTIF_SENT | no | VTK-TS-NOT-001 / NOT-TC-001 | no | ADD_TO_EDS |
| NOT-002 | NOT | N/A (Event Listener) | no | N/A | no | Writes to Notification | no | Scope enforced (Staff only). | no | NOTIF_SENT | no | VTK-TS-NOT-001 / NOT-TC-001 | no | ADD_TO_EDS |
| NOT-003 | NOT | N/A | no | N/A | no | Writes to Notification | no | Parent scope only. | no | NOTIF_SENT | no | VTK-TS-NOT-001 / NOT-TC-001 | no | ADD_TO_EDS |
| NOT-004 | NOT | N/A | no | N/A | no | Writes to Notification | no | Admin/Guide role. | no | EMERGENCY_NOTIF_SENT | no | VTK-TS-NOT-001 / NOT-TC-002 | no | ADD_TO_EDS |
| NOT-005 | NOT | N/A | no | N/A | no | Writes to Notification | no | Admin/Guide scope. | no | NOTIF_SENT | no | VTK-TS-NOT-001 / NOT-TC-001 | no | ADD_TO_EDS |
| NOT-006 | NOT | N/A | no | N/A | no | Updates Notification status | no | Internal. | no | NOTIF_RETRY | no | VTK-TS-NOT-001 / NOT-TC-001 | no | ADD_TO_EDS |
| NOT-007 | NOT | N/A | no | N/A | no | N/A | no | PII protection. | no | N/A | no | VTK-TS-NOT-001 / NOT-TC-001 | no | ADD_TO_EDS |
| NOT-008 | NOT | N/A | no | N/A | no | Writes to AuditLog | no | Internal Audit. | no | NOTIF_AUDIT_LOGGED | no | VTK-TS-NOT-001 / NOT-TC-001 | no | ADD_TO_EDS |
