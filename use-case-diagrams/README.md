# VentourKid — Use Case Diagrams (PlantUML)

Per-actor UCDs built from the actual source (web + mobile + api), legacy code excluded.

## Files
| File | Actor / content |
|------|-----------------|
| `00-overview-actors.puml` | All actors + generalization + 16 packages |
| `01-guest.puml` | Guest (unauthenticated, no login) |
| `02-user.puml` | User (authenticated base actor, inherits Guest) |
| `03-school-representative.puml` | School Representative |
| `04-sales-staff.puml` | Sales Staff |
| `05-tour-manager.puml` | Tour Manager |
| `06-tour-operator-staff.puml` | Tour Operator Staff |
| `07-system-admin.puml` | System Admin |
| `08-tour-guide.puml` | Tour Guide (mobile) |
| `09-teacher.puml` | Teacher (mobile) |
| `10-parent.puml` | Parent (mobile) |
| `USE-CASE-LIST.md` | Full use-case catalogue + complexity + relationship summary |
| `CONTEXT-DIAGRAM-COMPONENTS.md` | Context-diagram (Level-0) components: system boundary, external entities, external systems, data flows |
| `STATE-CHARTS.md` | State charts (states + transitions) for Booking and Operation Plan, incl. cross-machine sync |

## Actor model
`Guest ← User ← {SR, SS, TM, TOS, AD, TG, TC, PR}`.
**User** adds: Log in, Reset password, View notifications, View profile, View role-based dashboard.
**Guest** keeps public browsing, registration, public consent link, AI assistant.

## System (secondary) actors
InsightFace · Map4D · Amazon S3 · OpenAI · Email Service (Gmail SMTP) · Firebase Cloud Messaging · Elasticsearch.
(The Scheduler actor and its data-retention job are temporarily excluded from the UCD.)

## Totals
**94 use cases** — 44 Simple · 44 Medium · 6 Complex.
IDs are a flat, contiguous sequence `UC-001…UC-094` (single table, module grouping dropped), used consistently in both `USE-CASE-LIST.md` and the `.puml` diagrams. The ID-mapping appendix in `USE-CASE-LIST.md` keeps the old module IDs for traceability. The ID-mapping appendix in `USE-CASE-LIST.md` keeps the old module IDs for traceability.

## Render
- VS Code: PlantUML extension → open a `.puml` → `Alt+D`.
- CLI: `plantuml *.puml` (needs Java + graphviz).
- Online: paste into https://www.plantuml.com/plantuml
