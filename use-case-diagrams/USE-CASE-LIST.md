# VentourKid — Use Case List

Derived from the actual source (web + mobile + api). Legacy/dead code excluded
(unrouted AI full-page, empty `routes.dart` scaffolding, retired contract lifecycle).

**Total: 99 use cases** — 48 Simple · 45 Medium · 6 Complex.

Complexity (UCP-style, with qualitative adjustment):
- **Simple** = ≤3 transactions, or 4 short/trivial ones (flat CRUD, list/view).
- **Medium** = 4–7 transactions with moderate processing (multi-step approval, rich forms, alternate flows).
- **Complex** = >7 transactions, or heavy processing (face recognition, file parse+validate, permission matrix).

Actor model: `Guest ← User ← {SR, SS, TM, TOS, AD, TG, TC, PR}`.
**User** (authenticated base) owns the common use cases: Log in, Reset password, View notifications, View profile, **View role-based dashboard**.

**Secondary actors** are external/system participants (not the initiator): InsightFace · Map4D · Amazon S3 · OpenAI · Email Service (Gmail SMTP) · Firebase Cloud Messaging · Elasticsearch. "—" = none.

> Note: the time-triggered data-retention job (former UC-ADM-09) and the **Scheduler** actor are **temporarily excluded** from the UCD per current scope.

---

## PUB — Public Portal
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-PUB-01 | View homepage / company intro | Simple | Guest | — |
| UC-PUB-02 | Browse public tour packages | Simple | Guest | Elasticsearch |
| UC-PUB-03 | View public tour package detail | Simple | Guest | — |
| UC-PUB-04 | Read public blog / news | Simple | Guest | — |
| UC-PUB-06 | View privacy policy & terms | Simple | Guest | — |

> Former "Submit contact request" (UC-PUB-05) is **removed**: there is no in-app contact form or POST endpoint — the Contact page only displays email/phone/address (`GET` config) with `mailto:`/`tel:` links, so contacting happens outside VentourKid. Admin maintains the contact info via UC-ADM-06. (UC-PUB-05 retired; IDs not renumbered.)

## IAM — Identity & Access
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-IAM-01 | Log in | Simple | User | — |
| UC-IAM-02 | Log out | Simple | User | — |
| UC-IAM-03 | Reset forgotten password | Medium | User | Email Service (Gmail SMTP) |
| UC-IAM-04 | Change password | Simple | User | — |
| UC-IAM-05 | View profile | Simple | User | — |
| UC-IAM-06 | Activate account via invitation | Medium | Guest (invited) | Email Service (Gmail SMTP) |
| UC-IAM-07 | Verify OTP `«include»` | Simple | — (included) | Email Service (Gmail SMTP) |

> OTP is delivered via **Email Service (Gmail SMTP)** (Spring `JavaMailSender` → `smtp.gmail.com:587`, sender `ventourkids@gmail.com`). SMS delivery is effectively inactive.

## REG — Registration
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-REG-01 | Register user account | Medium | Guest | Email Service (Gmail SMTP) |
| UC-REG-02 | Register school (self-registration) | Medium | Guest | Email Service (Gmail SMTP) |
| UC-REG-03 | Register parent account | Medium | Parent | Email Service (Gmail SMTP) |
| UC-REG-04 | View registered schools | Simple | System Admin | — |

> UC-REG-04 is **view-only** ([RegisteredSchoolsPage](../05-Development/ventourkid-web/src/management/admin/pages/RegisteredSchoolsPage.jsx) calls only `getSchools` — list + status filter). Duplicate/managed-vs-self-registered **reconciliation is not implemented** (known gap); the `MERGED_DUPLICATE` status exists in data but there is no admin merge action.

## CAT — Catalog Management
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-CAT-01 | Manage destinations | Medium | Tour Operator Staff | — |
| UC-CAT-02 | Manage activities | Medium | Tour Operator Staff | — |
| UC-CAT-03 | Manage tour packages | **Complex** | Tour Operator Staff | — |
| UC-CAT-04 | Manage blog / news posts | Medium | System Admin | Amazon S3 |

## BKG — Booking & Contract
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-BKG-01 | Create tour booking request | Medium | School Representative | — |
| UC-BKG-02 | Track school bookings | Simple | School Representative | — |
| UC-BKG-03 | Review proposal & respond | Medium | School Representative | — |
| UC-BKG-04 | Review operation plan (school side) | Medium | School Representative | — |
| UC-BKG-05 | Submit post-tour feedback | Simple | School Rep / Teacher / Parent | — |
| UC-BKG-06 | Claim unassigned booking from queue | Medium | Sales Staff | — |
| UC-BKG-07 | Create offline booking on behalf of school | Medium | Sales Staff | — |
| UC-BKG-08 | Create proposal / quotation | Medium | Sales Staff | — |
| UC-BKG-09 | Draft & upload contract | Medium | Sales Staff | Amazon S3 |
| UC-BKG-10 | Submit contract for approval | Simple | Sales Staff | — |
| UC-BKG-11 | Approve / reject contract | Medium | Tour Manager | — |
| UC-BKG-12 | Publish contract template (versioned) | Medium | Tour Manager | — |
| UC-BKG-13 | Request tour cancellation | Simple | School Rep / Sales Staff | — |
| UC-BKG-14 | Approve tour cancellation request | Medium | Tour Manager | — |
| UC-BKG-15 | View contract revenue | Simple | Sales Staff | — |
| UC-BKG-16 | View sales workload | Simple | Tour Manager | — |

> UC-BKG-06 is **active, not legacy — it is the fallback path**. School-created ONLINE bookings are auto-assigned round-robin on SUBMIT (`autoAssign()`, system behaviour). A booking lands in the shared **unclaimed** queue (`salesStaffProfileId = null`, status PENDING) only when auto-assign cannot place it — no available Sales Staff, or every candidate declined (see `BookingAssignmentService`, "Manager intervention required"). Sales list = `findBySalesStaffProfileIdIsNullAndStatus(PENDING)` + own bookings, and `claim()` (or Manager `assign()`) picks it up. Sales-created ONLINE/OFFLINE bookings are owned by their creator and never enter the unclaimed queue.
> UC-BKG-12 confirmed real: version history + load canonical/active + rich-text clause editor + publish new immutable version ([ContractTemplateController](../05-Development/ventourkid-api/src/main/java/com/ventourkids/features/booking/controller/ContractTemplateController.java)).

## OPP — Operation Planning
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-OPP-01 | View operation plan queue | Simple | Tour Operator Staff | — |
| UC-OPP-02 | Prepare operation plan | **Complex** | Tour Operator Staff | — |
| UC-OPP-03 | Assign tour guide | Medium | Tour Operator Staff | — |
| UC-OPP-04 | Assign vehicle | Medium | Tour Operator Staff | — |
| UC-OPP-05 | Manage preparation tasks | Medium | Tour Operator Staff | — |
| UC-OPP-06 | Manage trip insurance | Simple | Tour Operator Staff | — |
| UC-OPP-07 | Submit operation plan for approval | Simple | Tour Operator Staff | — |
| UC-OPP-08 | Approve / reject operation plan | Medium | Tour Manager | — |
| UC-OPP-09 | View post-tour report | Simple | Tour Manager / Tour Operator Staff | — |

> Guide-availability search has **no dedicated screen**; it is embedded in UC-OPP-03 Assign tour guide (plan-scoped search with busy/overlap flags in the assignment UI), so it is **not** a standalone use case.

## RES — Resource Management
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-RES-01 | Manage tour guide registry | Medium | Tour Operator Staff | — |
| UC-RES-02 | Manage vehicle registry | Simple | Tour Operator Staff | — |
| UC-RES-03 | Manage tracker device registry | Simple | Tour Operator Staff | — |

## RST — Roster & Consent
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-RST-01 | Import student roster | **Complex** | School Representative | — |
| UC-RST-02 | Manage student roster | Medium | School Representative | — |
| UC-RST-03 | Link child (parent-child) | Medium | Parent | Email Service (Gmail SMTP) |
| UC-RST-04 | Grant / revoke trip consent | Simple | Parent | — |
| UC-RST-05 | Provide consent via public link | Simple | Guest | — |
| UC-RST-06 | Enroll child face | **Complex** | Parent | InsightFace |
| UC-RST-07 | Invite parent / accompanying adult | Medium | School Rep / Sales Staff | Email Service (Gmail SMTP) |

## ATT — Field Attendance
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-ATT-01 | View tour itinerary | Simple | Tour Guide / Teacher | — |
| UC-ATT-02 | Open attendance session | Simple | Tour Guide / Teacher | — |
| UC-ATT-03 | Take attendance manually | Medium | Tour Guide / Teacher | — |
| UC-ATT-04 | Take attendance by face recognition | **Complex** | Tour Guide / Teacher | InsightFace |
| UC-ATT-06 | Record actual headcount | Simple | Tour Guide / Teacher | — |
| UC-ATT-07 | Confirm vehicle inspection | Simple | Teacher | — |
| UC-ATT-08 | View attendance history | Simple | Tour Guide / Teacher / Tour Operator Staff | — |
| UC-ATT-09 | Operate face-attendance console | Medium | Tour Operator Staff | InsightFace, Elasticsearch |
| UC-ATT-10 | View food-allergy alerts | Simple | Tour Guide / Teacher | — |

> Former "Sync offline attendance" is **removed** as a use case: offline capture + automatic sync (`_autoSyncPending()` on bootstrap/reconnect) is a **mode** within UC-ATT-03 / UC-ATT-04, not a user goal. (UC-ATT-05 intentionally retired — IDs are not renumbered to keep cross-references stable.)

## TRK — Tracking & Safety
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-TRK-01 | Monitor real-time location | Medium | Tour Operator Staff / Tour Manager | Map4D |
| UC-TRK-02 | Send location telemetry | Simple | Tour Guide | Map4D |
| UC-TRK-03 | Handle tracking alerts | Medium | Tour Operator Staff / Tour Manager | — |
| UC-TRK-04 | Report incident | Medium | Tour Guide / Teacher | Amazon S3 |
| UC-TRK-05 | Manage & resolve incidents | Medium | Tour Manager / Tour Operator Staff | — |
| UC-TRK-06 | Raise missing-student alert | Medium | Tour Guide / Teacher | — |
| UC-TRK-07 | Search missing student on map | Medium | Tour Guide / Teacher | Map4D |
| UC-TRK-08 | View school incidents | Simple | School Representative | — |
| UC-TRK-09 | View incident statistics | Simple | Tour Manager | — |

> UC-TRK-07 is a **search-assist reference map, NOT student tracking** — there is no student GPS. From the incident snapshot it plots only: itinerary checkpoints (dropoff/destination), the reporter's location, and the guide's last GPS fix at report time (explicitly "not treated as the student's path"). Route `/incident/:id/search-map`, navigated from [incident_detail_screen.dart:417](../05-Development/ventourkid-mobile/lib/features/incident/presentation/views/incident_detail_screen.dart#L417).

## MED — Media & Newsfeed
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-MED-01 | Upload tour media | Medium | Tour Guide / Tour Operator Staff | Amazon S3 |
| UC-MED-02 | Browse media library (staff) | Simple | Tour Operator Staff | Amazon S3 |
| UC-MED-03 | View tour media (school) | Simple | School Representative | Amazon S3 |
| UC-MED-04 | View media / newsfeed (parent) | Simple | Parent | Amazon S3 |
| UC-MED-05 | Moderate media | Medium | System Admin | Amazon S3 |
| UC-MED-06 | Administer media library | Medium | System Admin | Amazon S3 |

## NTF — Notification
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-NTF-01 | View notifications | Simple | User | — |
| UC-NTF-02 | Receive real-time notifications (SSE) | Simple | User | — |
| UC-NTF-03 | Receive push notification | Simple | Tour Guide / Teacher / Parent | Firebase Cloud Messaging |

## CLS — Tour Closing & Settlement
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-CLS-01 | Close tour | Medium | Tour Guide | — |
| UC-CLS-02 | Prepare & confirm tour settlement | Medium | Tour Manager / Tour Operator Staff | — |
| UC-CLS-03 | View completed-tour report | Simple | School Rep / Tour Manager | — |

> UC-CLS-02 = financial reconciliation on an operation plan: preview/get settlement, save & confirm figures, export the contract appendix (.docx) — `TourSettlementController` (`GET`/`PUT /settlement`, `/settlement/appendix`).

## AI — AI Assistant
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-AI-01 | Chat with AI assistant | Medium | Guest / User | OpenAI |
| UC-AI-02 | Manage chatbot configuration | Medium | System Admin | — |
| UC-AI-03 | Manage chatbot knowledge base | Medium | System Admin | OpenAI |

> AI assistant is backed by **OpenAI** (chat + knowledge-base embeddings).

## ANL — Analytics & Dashboard
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-ANL-01 | View role-based dashboard | Simple | **User** (common; content role-scoped) | — |
| UC-ANL-02 | View sales analytics | Simple | Sales Staff | — |
| UC-ANL-03 | View operations analytics | Simple | Tour Manager | — |

> UC-ANL-01 moved to **User** (every authenticated role has a role-specific dashboard). UC-ANL-02 (`/sales/analytics`) and UC-ANL-03 (`/tour-manager/analytics`) are **separate dedicated screens/routes**, distinct from the landing dashboard.
> Former "Search across system" is **removed**: `SearchController` is not a global search — it is student-face-image search (embedded in Face-Ops, UC-ATT-09), approved-media-by-student search (inside media browsing), plus admin reindex endpoints (dev-tools). No global search UI exists.

## ADM — System Administration
| ID | Use case | Complexity | Primary actor | Secondary actor(s) |
|----|----------|-----------|---------------|--------------------|
| UC-ADM-01 | Manage users | Medium | System Admin | — |
| UC-ADM-02 | Manage roles & permissions | **Complex** | System Admin | — |
| UC-ADM-03 | View audit log | Simple | System Admin | — |
| UC-ADM-04 | Manage login sessions | Simple | System Admin | — |
| UC-ADM-05 | Manage system policies | Medium | System Admin | — |
| UC-ADM-06 | Configure contact site | Simple | System Admin | — |
| UC-ADM-07 | Manage data-retention policies | Medium | System Admin | — |
| UC-ADM-08 | Run dev-tools utilities | Simple | System Admin | — |

> The scheduled data-retention job (former UC-ADM-09, Scheduler-initiated, deletes expired data incl. Amazon S3 objects) still exists in code but is **excluded from the UCD for now** per scope.
> UC-ADM-04 confirmed real: `GET /sessions` (list) + `DELETE /sessions/{id}` (revoke), guarded by `SESSION_MANAGE`. A "session" is a persisted **refresh token** (`RefreshTokenService`); revoking one (`revokeByTokenHash`) invalidates it so the user cannot refresh their access token (forced logout on next refresh).

---

## Secondary-actor cross-reference
| Secondary actor | Use cases |
|-----------------|-----------|
| Email Service (Gmail SMTP) | UC-IAM-03, UC-IAM-06, UC-IAM-07, UC-REG-01, UC-REG-02, UC-REG-03, UC-RST-03, UC-RST-07 |
| InsightFace | UC-RST-06, UC-ATT-04, UC-ATT-09 |
| Map4D | UC-TRK-01, UC-TRK-02, UC-TRK-07 |
| Amazon S3 | UC-CAT-04, UC-BKG-09, UC-TRK-04, UC-MED-01…06 |
| OpenAI | UC-AI-01, UC-AI-03 |
| Firebase Cloud Messaging | UC-NTF-03 |
| Elasticsearch | UC-PUB-02, UC-ATT-09 |

---

## Relationship summary (for the diagrams)

**Generalization (actors):** `User ▸ Guest`; `SR, SS, TM, TOS, AD, TG, TC, PR ▸ User`.

**«include» (mandatory, reused sub-use-case):**
- UC-REG-01, UC-REG-02, UC-REG-03, UC-IAM-03, UC-RST-03 → **UC-IAM-07 Verify OTP**
- UC-OPP-02 → UC-OPP-03, UC-OPP-04, UC-OPP-05, UC-OPP-06
- UC-ATT-03, UC-ATT-04 → UC-ATT-02 Open attendance session

**«extend» (optional/conditional insertion, same actor context):**
- UC-TRK-07 Search missing student on map → **extends** UC-TRK-06 Raise missing-student alert

**Not modelled as include/extend (they are workflow sequences or embedded behaviour):**
- Submit → Approve (contract BKG-10→11, cancellation BKG-13→14, plan OPP-07→08): separate actors, state transition — no extend.
- Auto-assign (round-robin) is system behaviour, not a use case; the Sales goal is UC-BKG-06 Claim.
- Guide-availability search → part of UC-OPP-03; global search → none; offline sync → mode of UC-ATT-03/04.

**Secondary-actor associations (participation, plain line — NOT include):** see the Secondary-actor cross-reference above.
