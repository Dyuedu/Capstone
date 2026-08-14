# Screen Flows — VentourKids (KTBMS)

**Project:** VentourKids – Kids' Tour Booking and Monitoring System  
**Group:** SEP490-G70 | **Version:** 2.1 | **Date:** 2026-08-09

Diagrams: **PlantUML orthogonal connectors** + colored rectangles. PNG under [`png/`](png/).

Regenerate:
```bash
python scripts/rebuild_screenflows_from_code.py
```

---

## Actors & Platforms

| Actor | Platform | Markdown | PNG |
|---|---|---|---|
| Overview (all actors) | — | — | [png/screenflow_overview.png](png/screenflow_overview.png) |
| Guest | Web | [screenflow_guest.md](screenflow_guest.md) | [png/screenflow_guest.png](png/screenflow_guest.png) |
| School Representative | Web | [screenflow_school_representative.md](screenflow_school_representative.md) | [png/screenflow_school_representative.png](png/screenflow_school_representative.png) |
| Sales Staff | Web | [screenflow_sales_staff.md](screenflow_sales_staff.md) | [png/screenflow_sales_staff.png](png/screenflow_sales_staff.png) |
| Tour Manager | Web | [screenflow_tour_manager.md](screenflow_tour_manager.md) | [png/screenflow_tour_manager.png](png/screenflow_tour_manager.png) |
| Tour Operator Staff | Web | [screenflow_tour_operator.md](screenflow_tour_operator.md) | [png/screenflow_tour_operator.png](png/screenflow_tour_operator.png) |
| Admin | Web | [screenflow_admin.md](screenflow_admin.md) | [png/screenflow_admin.png](png/screenflow_admin.png) |
| Tour Guide | Mobile | [screenflow_tour_guide.md](screenflow_tour_guide.md) | [png/screenflow_tour_guide.png](png/screenflow_tour_guide.png) |
| Teacher | Mobile | [screenflow_teacher.md](screenflow_teacher.md) | [png/screenflow_teacher.png](png/screenflow_teacher.png) |
| Parent | Mobile | [screenflow_parent.md](screenflow_parent.md) | [png/screenflow_parent.png](png/screenflow_parent.png) |

**Removed:** Observer.

---

## Overview map

![Overview](png/screenflow_overview.png)

---

## Style notes

- Connectors: straight / right-angle (`skinparam linetype ortho`)
- Node colors encode screen type (public / auth / role main / handoff / end)
- Sources: `.puml` in [`puml/`](puml/), images in [`png/`](png/)
