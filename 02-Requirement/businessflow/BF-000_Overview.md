# BF-000 — Business Flows (TARGET / ideal state) — Overview

| Field | Value |
|---|---|
| Document ID | `BF-000` |
| Purpose | **Ideal target flows** the codebase should migrate toward (actual → target) |
| Notation | **UML 2.5.1 — Activity Diagram** with *Activity Partitions* (swimlanes), written in PlantUML |
| Improvement source | `02-Requirement/KTBMS-LEGAL-001_Doi_Chieu_Phap_Ly.md` (50 gaps) + current code in `05-Development` |
| Date | 2026-07-31 |
| Status | Draft — target design |

> This does **not** describe the current code. It is the **target**: flows adjusted so they (a) satisfy the law (child-data protection, safety, consent) and (b) remain operationally sensible. All legacy flow docs are ignored; this is the reference for incremental refactoring.

---

## 1. Notation: UML 2.5.1 Activity Diagram vs. cross-functional flowchart

There are **two different swimlane notations**, and it matters which one we use:

| | Cross-functional flowchart | **UML 2.5.1 Activity Diagram (used here)** |
|---|---|---|
| Origin | General business process (Rummler–Brache / BPMN-lite) | The UML 2.5.1 specification |
| Swimlane | "Lane"/column | **Activity Partition** |
| Decision | Diamond with Yes/No | **Decision node** (◇) — 1 in / N out with guards |
| Where flows rejoin | Arrows just merge (no symbol) | **Merge node** (◇, *intentionally empty*) — N in / 1 out |
| Start / end | Rounded "Start"/"End" boxes | **Initial node** (●) / **Activity Final** (◉) |
| Parallelism | (informal) | **Fork / Join** bars (▬) |

> **Why some diamonds look empty:** in UML a **merge node** carries *no text* — it only rejoins alternative flows. That is correct UML, not a mistake. We keep merge nodes to a minimum so the diagrams stay readable. If a purely visual, non-formal style is preferred, the cross-functional flowchart (like a typical BPMN swimlane) is the alternative — say the word and these can be re-rendered that way.

## 2. UML 2.5.1 ↔ PlantUML symbol map

| UML 2.5.1 element | Meaning | PlantUML |
|---|---|---|
| Initial Node ● | Start | `start` |
| Activity Final ◉ | End of the whole activity | `stop` |
| Action | A step (short verb phrase) | `:Action;` |
| Decision / Merge ◇ | Branch / rejoin | `if()/else/endif` |
| Loop (rework) | Return to an earlier action | `repeat ... backward: ... repeat while()` |
| Fork / Join ▬ | Parallel | `fork / fork again / end fork` |
| Activity Partition | **Swimlane** | `|Role|` |
| Constraint / note | Legal gate | `note` (⚖ = mandatory legal gate) |

## 3. Modelling conventions (fixing earlier feedback)

1. **Concise action labels** — each action is a short verb phrase. Detail (clause lists, gate lists) lives in the tables below each diagram, **not inside the box** — this keeps the diagram legible.
2. **Rework loops, not dead ends** — a rejected proposal / contract / failed readiness check **loops back** to the prior action via `repeat while`. It never routes to Activity Final.
3. **One real end per flow** — a single Activity Final for the happy path (plus, where relevant, an explicit "Cancelled" end).
4. **Minimal merge nodes** — restructured so alternative branches usually both do meaningful work before rejoining.

## 4. Expert lenses applied

| Role | Concern | Where it shows |
|---|---|---|
| Business Analyst | Correct roles, feasible operations | Partitions match real actors; sensible decisions/loops |
| Legal / DPO | Compliance, consent, minimisation, retention | ⚖ legal-gate notes with statute references |
| Solution Architect | Events, gates, scope, duty separation | Fork/join, hard-gates, event signals, scope checks |
| UML Modeller | UML 2.5.1 correctness | Initial/final, decision **and** merge, fork/join, partitions |

## 5. Flow catalogue

| ID | Flow | Partitions (actors) | File |
|---|---|---|---|
| **BF-01** | Booking Request → Contract | School Rep · Sales · Tour Manager · System | [BF-01](BF-01_Booking_Contract.md) |
| **BF-02** | Trip Preparation → READY (hard-gate) | School Rep · Operator · Tour Manager · System | [BF-02](BF-02_Operation_Prep_Readiness.md) |
| **BF-03** | Tour Execution (START → END) | Tour Guide · System · Parent | [BF-03](BF-03_Tour_Execution.md) |
| **BF-04** | Consent & Child-Data Lifecycle (cross-cutting) | Parent · School Rep · System · Admin/DPO | [BF-04](BF-04_Consent_Data_Lifecycle.md) |
| **BF-05** | Face Enrollment (prep sub-flow) | Parent · Teacher (fallback) · System | [BF-05](BF-05_Face_Enrollment.md) |
| **BF-06** | Incident / Emergency (execution sub-flow) | Tour Guide · System · Tour Manager · Parent | [BF-06](BF-06_Incident_Emergency.md) |
| **BF-07** | Media Upload & Sharing (execution sub-flow) | Uploader · System · Moderator · Parent | [BF-07](BF-07_Media_Upload.md) |

> **Notation:** each flow file contains one **UML 2.5.1 Activity Diagram** (PlantUML, §2). PlantUML already renders activity partitions as vertical **swimlane columns** with coloured headers — i.e. the cross-functional look. (A Mermaid flowchart variant was trialled and removed: Mermaid does not lay subgraphs out as clean equal-width lanes.) For a hand-drawn cross-functional swimlane, export the PlantUML or redraw in a diagramming tool (draw.io / Lucidchart).

## 6. Cross-cutting design principles (from legal §8)

1. **Consent gate everywhere** — every sensitive operation (face, media, livestream, individual tracking) passes `ConsentGateService.isAuthorized(plan × student × scope)`. A non-consenting child is **excluded/blurred**, never blocking the whole flow.
2. **Row-level scope** — a parent sees only their own child (`parent_child_link`); a guide only their assigned group.
3. **Hard statutory gates** — insurance, food safety, vehicle/driver conditions, supervision ratio, no-child-left-behind — **mandatory** before READY/execution.
4. **Data lifecycle** — START enables tracking; END stops it and starts retention timers; expiry / consent-withdrawal → delete or anonymise.
5. **Duty separation + audit** on every state transition.

> **Legend for legal gates:** notes marked ⚖ are mandatory legal constraints. Statute short-codes: L1 = Tourism Law 2017, L4 = Children Law 2016, L5 = Decree 56/2017, L6 = Decree 13/2023 (PDPD), L16 = Road Traffic Safety Law 2024, L17 = Food Safety Law 2010 (full table in KTBMS-LEGAL-001).
