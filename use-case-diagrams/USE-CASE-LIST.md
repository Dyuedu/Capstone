# VentourKid — Use Case List

Derived from the actual source (web + mobile + api). Legacy/dead code excluded.

**Total: 94 use cases** — 44 Simple · 44 Medium · 6 Complex.

**ID scheme:** flat sequential `UC-001 … UC-094` in a **single table** (module grouping removed),
contiguous with no gaps. The `.puml` diagrams use these same `UC-0##` IDs. The **ID mapping**
appendix keeps the old module IDs (`UC-BKG-01`, …) for traceability to code and older docs.

Complexity (UCP-style, with qualitative adjustment):
- **Simple** = ≤3 transactions, or 4 short/trivial ones (flat CRUD, list/view).
- **Medium** = 4–7 transactions with moderate processing (multi-step approval, rich forms, alternate flows).
- **Complex** = >7 transactions, or heavy processing (face recognition, file parse+validate, permission matrix).

Actor model: `Guest ← User ← {SR, SS, TM, TOS, AD, TG, TC, PR}`.
**User** (authenticated base) owns the common use cases: Log in, Reset password, View notifications, View profile, View role-based dashboard.

**Secondary actors** (external/system participants, not initiator): InsightFace · Map4D · Amazon S3 · OpenAI · Email Service (Gmail SMTP) · Firebase Cloud Messaging · Elasticsearch. "—" = none.

---

## Use Case Catalogue

| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-001 | View homepage / company intro | Simple | Guest | — |
| UC-002 | Browse public tour packages | Simple | Guest | Elasticsearch |
| UC-003 | View public tour package detail | Simple | Guest | — |
| UC-004 | Read public blog / news | Simple | Guest | — |
| UC-005 | View privacy policy & terms | Simple | Guest | — |
| UC-006 | Log in | Simple | User | — |
| UC-007 | Log out | Simple | User | — |
| UC-008 | Reset forgotten password | Medium | User | Email Service (Gmail SMTP) |
| UC-009 | Change password | Simple | User | — |
| UC-010 | View profile | Simple | User | — |
| UC-011 | Activate account via invitation | Medium | Guest (invited) | Email Service (Gmail SMTP) |
| UC-012 | Verify OTP `«include»` | Simple | — (included) | Email Service (Gmail SMTP) |
| UC-013 | Register parent account (web + mobile) | Medium | Guest | Email Service (Gmail SMTP) |
| UC-014 | Register school (self-registration) | Medium | Guest | Email Service (Gmail SMTP) |
| UC-015 | View registered schools | Simple | System Admin | — |
| UC-016 | Manage destinations | Medium | Tour Operator Staff | — |
| UC-017 | Manage activities | Medium | Tour Operator Staff | — |
| UC-018 | Manage tour packages | **Complex** | Tour Operator Staff | — |
| UC-019 | Manage blog / news posts | Medium | System Admin | Amazon S3 |
| UC-020 | Create tour booking request | Medium | School Representative | — |
| UC-021 | Track school bookings | Simple | School Representative | — |
| UC-022 | Review proposal & respond | Medium | School Representative | — |
| UC-023 | Review operation plan (school side) | Medium | School Representative | — |
| UC-024 | Submit post-tour feedback | Simple | School Rep / Teacher / Parent | — |
| UC-025 | Claim unassigned booking from queue | Medium | Sales Staff | — |
| UC-026 | Create offline booking on behalf of school | Medium | Sales Staff | — |
| UC-027 | Create proposal / quotation | Medium | Sales Staff | — |
| UC-028 | Draft & upload contract | Medium | Sales Staff | Amazon S3 |
| UC-029 | Submit contract for approval | Simple | Sales Staff | — |
| UC-030 | Approve / reject contract | Medium | Tour Manager | — |
| UC-031 | Publish contract template (versioned) | Medium | Tour Manager | — |
| UC-032 | Request tour cancellation | Simple | School Rep / Sales Staff | — |
| UC-033 | Approve tour cancellation request | Medium | Tour Manager | — |
| UC-034 | View contract revenue | Simple | Sales Staff | — |
| UC-035 | View sales workload | Simple | Tour Manager | — |
| UC-036 | View operation plan queue | Simple | Tour Operator Staff | — |
| UC-037 | Prepare operation plan | **Complex** | Tour Operator Staff | — |
| UC-038 | Assign tour guide | Medium | Tour Operator Staff | — |
| UC-039 | Assign vehicle | Medium | Tour Operator Staff | — |
| UC-040 | Manage preparation tasks | Medium | Tour Operator Staff | — |
| UC-041 | Manage trip insurance | Simple | Tour Operator Staff | — |
| UC-042 | Submit operation plan for approval | Simple | Tour Operator Staff | — |
| UC-043 | Approve / reject operation plan | Medium | Tour Manager | — |
| UC-044 | View post-tour report | Simple | Tour Manager / Tour Operator Staff | — |
| UC-045 | Manage tour guide registry | Medium | Tour Operator Staff | — |
| UC-046 | Import student roster | **Complex** | School Representative | — |
| UC-047 | Manage student roster | Medium | School Representative | — |
| UC-048 | Link child (parent-child) | Medium | Parent | Email Service (Gmail SMTP) |
| UC-049 | Provide trip & face-attendance consent | Medium | Parent | Email Service (Gmail SMTP) |
| UC-050 | Enroll child face | **Complex** | Parent | InsightFace |
| UC-051 | Invite parent / accompanying adult | Medium | School Rep / Sales Staff | Email Service (Gmail SMTP) |
| UC-052 | View tour itinerary | Simple | Tour Guide / Teacher | — |
| UC-053 | Open attendance session | Simple | Tour Guide / Teacher | — |
| UC-054 | Take attendance manually | Medium | Tour Guide / Teacher | — |
| UC-055 | Take attendance by face recognition | **Complex** | Tour Guide / Teacher | — (on-device ONNX model) |
| UC-056 | Record actual headcount | Simple | Tour Guide / Teacher | — |
| UC-057 | Confirm vehicle inspection | Simple | Teacher | — |
| UC-058 | View attendance history | Simple | Tour Guide / Teacher / Tour Operator Staff | — |
| UC-059 | View food-allergy alerts | Simple | Tour Guide / Teacher | — |
| UC-060 | Monitor real-time location | Medium | Tour Operator Staff / Tour Manager | Map4D |
| UC-061 | Send location telemetry | Simple | Tour Guide | Map4D |
| UC-062 | Handle tracking alerts | Medium | Tour Operator Staff / Tour Manager | — |
| UC-063 | Report incident | Medium | Tour Guide / Teacher | Amazon S3 |
| UC-064 | Manage & resolve incidents | Medium | Tour Manager / Tour Operator Staff | — |
| UC-065 | Raise missing-student alert | Medium | Tour Guide / Teacher | — |
| UC-066 | Search missing student on map | Medium | Tour Guide / Teacher | Map4D |
| UC-067 | View school incidents | Simple | School Representative | — |
| UC-068 | View incident statistics | Simple | Tour Manager | — |
| UC-069 | Upload tour media | Medium | Tour Guide / Tour Operator Staff | Amazon S3 |
| UC-070 | Browse media library (staff) | Simple | Tour Operator Staff | Amazon S3 |
| UC-071 | View tour media (school) | Simple | School Representative | Amazon S3 |
| UC-072 | View media / newsfeed (parent) | Simple | Parent | Amazon S3 |
| UC-073 | Moderate media | Medium | System Admin | Amazon S3 |
| UC-074 | Administer media library | Medium | System Admin | Amazon S3 |
| UC-075 | View notifications | Simple | User | — |
| UC-076 | Receive real-time notifications (SSE) | Simple | User | — |
| UC-077 | Receive push notification | Simple | Tour Guide / Teacher / Parent | Firebase Cloud Messaging |
| UC-078 | Close tour | Medium | Tour Guide | — |
| UC-079 | Prepare & confirm tour settlement | Medium | Tour Manager / Tour Operator Staff | — |
| UC-080 | View completed-tour report | Simple | School Rep / Tour Manager | — |
| UC-081 | Chat with AI assistant | Medium | Guest / User | OpenAI |
| UC-082 | Manage chatbot configuration | Medium | System Admin | — |
| UC-083 | Manage chatbot knowledge base | Medium | System Admin | OpenAI |
| UC-084 | View role-based dashboard | Simple | User (content role-scoped) | — |
| UC-085 | View sales analytics | Simple | Sales Staff | — |
| UC-086 | View operations analytics | Simple | Tour Manager | — |
| UC-087 | Manage users | Medium | System Admin | — |
| UC-088 | Manage roles & permissions | **Complex** | System Admin | — |
| UC-089 | View audit log | Simple | System Admin | — |
| UC-090 | Manage login sessions | Simple | System Admin | — |
| UC-091 | Manage system policies | Medium | System Admin | — |
| UC-092 | Configure contact site | Simple | System Admin | — |
| UC-093 | Manage data-retention policies | Medium | System Admin | — |
| UC-094 | Run dev-tools utilities | Simple | System Admin | — |

---

## Key notes (verified against code)

- **UC-013** (register parent): web `/register` calls `registerParent` — same as mobile → merged (old REG-01 + REG-03).
- **UC-049** (consent): actor is the **parent/guardian** (not an anonymous Guest). Same consent (mandatory trip terms + optional FACE_ATTENDANCE + guardian attestations) reached two ways — in-app when logged in (OTP, editable/revocable) or an **emailed public token link** (no account needed, submit-once). The token identifies the guardian → merged (old RST-04 + RST-05).
- **UC-055** (take attendance by face): the embedding is computed **on-device** using the bundled ONNX model (`assets/models/insightface_mobile.onnx`, buffalo_l); the vector is sent to `/v1/face/attendance/captures` where the backend matches vectors. It does **not** call the InsightFace **service** — that service is used server-side only for **UC-050 enroll** (multi-angle detection/embedding). On-device model is inside the app boundary → no external secondary actor.
- **UC-025** (claim): fallback path — ONLINE bookings auto-assign on SUBMIT; a booking stays unclaimed PENDING only when auto-assign can't place it, then Sales `claim()` picks it up.
- **UC-066** (search map): search-assist reference map (checkpoints, reporter, last guide fix) — no student GPS tracking.
- **UC-079** (settlement): preview/save/confirm settlement figures + export contract appendix (.docx).
- **UC-090** (sessions): a "session" = a persisted refresh token; revoke invalidates it (forced re-auth).
- Guide-availability search is embedded in **UC-038** (no dedicated screen). Global "search across system", in-app "submit contact request", the standalone vehicle/tracker registries, and the web "Face-Ops console" do **not** exist as use cases (the last was a dev/test leftover, code-marked in `FaceOpsConsolePage.jsx` + `/face-ops` route). Offline capture + auto-sync is a mode within UC-054/UC-055.
- Excluded from the UCD for now: the Scheduler-driven data-retention job (still in code).

---

## Relationship summary (for the diagrams)

**Generalization (actors):** `User ▸ Guest`; `SR, SS, TM, TOS, AD, TG, TC, PR ▸ User`.

**«include» (mandatory, reused sub-use-case):**
- UC-013, UC-014, UC-008, UC-048 → **UC-012 Verify OTP**
- UC-037 → UC-038, UC-039, UC-040, UC-041
- UC-054, UC-055 → UC-053 Open attendance session

**«extend» (optional/conditional, same actor context):**
- UC-066 Search missing student on map → **extends** UC-065 Raise missing-student alert

**Secondary-actor cross-reference:**
| Secondary actor | Use cases |
|-----------------|-----------|
| Email Service (Gmail SMTP) | UC-008, UC-011, UC-012, UC-013, UC-014, UC-048, UC-049, UC-051 |
| InsightFace | UC-050 |
| Map4D | UC-060, UC-061, UC-066 |
| Amazon S3 | UC-019, UC-028, UC-063, UC-069, UC-070, UC-071, UC-072, UC-073, UC-074 |
| OpenAI | UC-081, UC-083 |
| Firebase Cloud Messaging | UC-077 |
| Elasticsearch | UC-002 |

---

## ID mapping (new ↔ old module ID used before renumbering)

| New range | Old module IDs |
|-----------|----------------|
| UC-001 … UC-005 | PUB-01, PUB-02, PUB-03, PUB-04, PUB-06 |
| UC-006 … UC-012 | IAM-01 … IAM-07 |
| UC-013 | REG-01 + REG-03 (merged) |
| UC-014 | REG-02 |
| UC-015 | REG-04 |
| UC-016 … UC-019 | CAT-01 … CAT-04 |
| UC-020 … UC-035 | BKG-01 … BKG-16 |
| UC-036 … UC-044 | OPP-01 … OPP-09 |
| UC-045 | RES-01 |
| UC-046 … UC-048 | RST-01, RST-02, RST-03 |
| UC-049 | RST-04 + RST-05 (merged) |
| UC-050 … UC-051 | RST-06, RST-07 |
| UC-052 … UC-058 | ATT-01, ATT-02, ATT-03, ATT-04, ATT-06, ATT-07, ATT-08 |
| UC-059 | ATT-10 |
| UC-060 … UC-068 | TRK-01 … TRK-09 |
| UC-069 … UC-074 | MED-01 … MED-06 |
| UC-075 … UC-077 | NTF-01 … NTF-03 |
| UC-078 … UC-080 | CLS-01 … CLS-03 |
| UC-081 … UC-083 | AI-01 … AI-03 |
| UC-084 … UC-086 | ANL-01 … ANL-03 |
| UC-087 … UC-094 | ADM-01 … ADM-08 |

> Retired / never existed (not renumbered into the sequence): PUB-05 (contact, removed), IAM/ATT-05 (offline-sync, folded into UC-054/055), ATT-09 (Face-Ops console — dev/test leftover, removed), ADM-09 (Scheduler job, excluded), RES-02 (vehicle registry — plan-scoped only), RES-03 (tracker registry — no such entity), plus "check availability" and "search across system". The sequence UC-001…UC-094 is now contiguous with no gaps.
