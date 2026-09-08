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

## Actor model
`Guest ← User ← {SR, SS, TM, TOS, AD, TG, TC, PR}`.
**User** adds: Log in, Reset password, View notifications, View profile, View role-based dashboard.
**Guest** keeps public browsing, registration, public consent link, AI assistant.

## System (secondary) actors
InsightFace · Map4D · Amazon S3 · OpenAI · Email Service (Gmail SMTP) · Firebase Cloud Messaging · Elasticsearch.
(The Scheduler actor and its data-retention job are temporarily excluded from the UCD.)

## Totals
**99 use cases** — 48 Simple · 45 Medium · 6 Complex.

## Render
- VS Code: PlantUML extension → open a `.puml` → `Alt+D`.
- CLI: `plantuml *.puml` (needs Java + graphviz).
- Online: paste into https://www.plantuml.com/plantuml
