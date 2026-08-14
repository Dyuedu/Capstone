# UC & Context Diagrams

Role use-case diagrams are **PlantUML only** (`.puml`) — not auto-converted to PNG.

Format: `VentourKids` boundary, light-blue use cases (`#BDD7EE`), straight associations,
`<<extends>>`, inheritance `Role --|> User` / `User --|> Guest`.

## Context / generalization

| Diagram | PlantUML |
|---|---|
| Web Context | [puml/context_web.puml](puml/context_web.puml) |
| Mobile Context | [puml/context_mobile.puml](puml/context_mobile.puml) |
| Actor Generalization | [puml/actor_generalization.puml](puml/actor_generalization.puml) |

## Use Case diagrams by role

| Role | Figure | PlantUML |
|---|---|---|
| Guest | 2.1.2 | [puml/uc_guest.puml](puml/uc_guest.puml) |
| User | 2.1.2b | [puml/uc_user.puml](puml/uc_user.puml) |
| Admin | 2.1.7 | [puml/uc_admin.puml](puml/uc_admin.puml) |
| Sales Staff | 2.1.4 | [puml/uc_sales_staff.puml](puml/uc_sales_staff.puml) |
| School Representative | 2.1.3 | [puml/uc_school_representative.puml](puml/uc_school_representative.puml) |
| Tour Manager | 2.1.6 | [puml/uc_tour_manager.puml](puml/uc_tour_manager.puml) |
| Tour Operator Staff | 2.1.5 | [puml/uc_tour_operator_staff.puml](puml/uc_tour_operator_staff.puml) |
| Teacher | 2.1.9 | [puml/uc_teacher.puml](puml/uc_teacher.puml) |
| Tour Guide | 2.1.8 | [puml/uc_tour_guide.puml](puml/uc_tour_guide.puml) |
| Parent | 2.1.10 | [puml/uc_parent.puml](puml/uc_parent.puml) |

## Regenerate

```bash
python scripts/rebuild_uc_context_diagrams.py
```
