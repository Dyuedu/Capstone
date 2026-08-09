# Business Rules (SRS §5.1) — rebuilt for SDS alignment

| ID | Rule | Domain / Epic |
|---|---|---|
| BR-ID-01 | System recognizes exactly eight account roles: ADMIN, SALES_STAFF, SCHOOL_REPRESENTATIVE, TOUR_MANAGER, TOUR_OPERATOR_STAFF, TEACHER, TOUR_GUIDE, PARENT. No OBSERVER role. | EP02/EP15 |
| BR-ID-02 | Authorization is permission-based; role defaults are seeded and admin may update role-permission mappings. | EP15 |
| BR-ID-03 | JWT access token + refresh cookie/session; refresh rotation invalidates previous refresh token. | EP02 |
| BR-ID-04 | Google OAuth login is supported; Facebook OAuth is out of current SDS scope. | EP02 |
| BR-BK-01 | Booking channel may be ONLINE (school-created) or OFFLINE (sales-created). | EP03/WF1 |
| BR-BK-02 | Sales must claim a booking before creating proposals for that booking. | EP03 |
| BR-BK-03 | Only the latest booking version proposal can be accepted or rejected by the school. | EP03 |
| BR-BK-04 | School rejection of a booking/proposal is recorded with reason and stops further proposal acceptance until a new version. | EP03 |
| BR-CT-01 | Contract must be uploaded as signed file before amount extraction/finalization. | EP03 |
| BR-CT-02 | OCR-extracted contract amounts require explicit confirmation before finalize. | EP03 |
| BR-CT-03 | Finalizing a contract confirms the booking and seeds an OperationPlan in PENDING_PLANNING. | EP03/WF1→WF2 |
| BR-CT-04 | Tour Manager review is required before finalize when contract review policy applies. | EP03 |
| BR-RS-01 | Roster import uses approved spreadsheet template; invalid rows are rejected with row errors. | EP04 |
| BR-RS-02 | Medical notes may be updated on roster students before roster lock. | EP04 |
| BR-RS-03 | Operation plan roster confirmation/lock freezes participating student set for tour execution. | EP04/EP05 |
| BR-CN-01 | Parent FACE/media/tracker consents are collected via dispatched consent package or trip consent APIs. | EP04 |
| BR-CN-02 | Public consent token allows unauthenticated parent submission for a specific invitation package. | EP04 |
| BR-CN-03 | Face consent auto-declines after configured deadline if unanswered. | EP04 |
| BR-CN-04 | Parent invitations expire by scheduled job after TTL. | EP04 |
| BR-CN-05 | Parent-child link requires verified identifiers and/or trip OTP per policy. | EP04/EP06 |
| BR-CN-06 | Linked parents may enroll face samples for their linked student via MobileApp after an active trip link. | EP06 |
| BR-OP-01 | Operation plan lifecycle: PENDING_PLANNING → (claim/assign) → submitted for review → approved → READY (lock) → IN_PROGRESS (start) → COMPLETED (closing). | EP05/WF2–WF5 |
| BR-OP-02 | Vehicles, guides, trackers, prep tasks, and insurance docs must satisfy ready-check before lockToReady. | EP05 |
| BR-OP-03 | Insurance documents can be uploaded and verified on the operation plan. | EP05 |
| BR-OP-04 | Assigning students/guides to vehicles is required for multi-vehicle tours before READY. | EP05 |
| BR-AT-01 | Attendance sessions are scoped to active operation plan / vehicle / checkpoint context. | EP07 |
| BR-AT-02 | Face attendance uses enrolled vectors; override requires authorized field role and reason. | EP07 |
| BR-AT-03 | Closed attendance sessions cannot accept new captures without reopen policy (not in default SDS). | EP07 |
| BR-AT-04 | Pre-trip checklist and vehicle inspection confirmation gate field start where configured. | EP07 |
| BR-OF-01 | Offline field commands sync via /offline/sync envelope with idempotency keys. | EP11 |
| BR-OF-02 | Supported offline command types include attendance mark, incident create, checkpoint complete, tracker replacement. | EP11 |
| BR-TK-01 | GPS telemetry must pass HMAC validation before ingest. | EP08 |
| BR-TK-02 | Tracker assignment/replacement uses QR device identity; replacement updates active assignment. | EP08 |
| BR-TK-03 | Tracking alerts require acknowledge/resolve by authorized ops/field roles. | EP08 |
| BR-TK-04 | Field SOS creates a high-priority incident/alert for the operation. | EP08/EP09 |
| BR-TK-05 | Tracking trail/policy visibility respects retention and role scope. | EP08 |
| BR-IN-01 | Incidents support report, escalate, resolve with evidence attachments. | EP09 |
| BR-IN-02 | Missing-student report attaches latest tracker snapshot when available. | EP09 |
| BR-MD-01 | Uploaded tour media is not parent-visible until moderation approves. | EP10 |
| BR-MD-02 | Livestream start/stop uses LiveKit sessions; watch requires tour authorization. | EP10 |
| BR-MD-03 | Livestream replay is available according to retention policy. | EP10 |
| BR-CL-01 | Tour closing requires final attendance / handover gates before complete. | EP12/WF5 |
| BR-CL-02 | GPS devices must be returned/inspected during closing when assigned. | EP12 |
| BR-CL-03 | Closing report generate → Tour Manager approve/reject before tour COMPLETED where configured. | EP12 |
| BR-CL-04 | School/parent feedback may be submitted in closing/evaluation window. | EP12 |
| BR-NT-01 | In-app notifications list/read are available to authenticated users. | EP13 |
| BR-NT-02 | Mobile push uses registered FCM device tokens (best-effort). | EP13 |
| BR-AI-01 | AI answers must respect role-isolated tools and show source boundary. | EP14 |
| BR-AI-02 | Admin manages AI knowledge base chunks used for retrieval. | EP14 |
| BR-AD-01 | Admin manages accounts, roles/permissions, schools, retention, analytics dashboards. | EP15 |
| BR-AD-02 | Post-tour retention job anonymizes/purges data per retention policy. | EP15 |
| BR-PR-01 | Account anonymization requires user request and admin approval workflow. | EP02/EP15 |
| BR-WF-01 | WF1→WF2 handoff: Booking CONFIRMED after contract finalize seeds OperationPlan PENDING_PLANNING. | WF |
| BR-WF-02 | WF2→WF3 handoff: OperationPlan lockToReady → READY. | WF |
| BR-WF-03 | WF3→WF4: Tour IN_PROGRESS; telemetry/incidents concurrent with attendance. | WF |
| BR-WF-04 | WF4→WF5: Closing checklist / completeTour → COMPLETED. | WF |
