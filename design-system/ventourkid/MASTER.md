# Design System Master File

> **LOGIC:** When building a specific page, first check `design-system/pages/[page-name].md`.
> If that file exists, its rules **override** this Master file.

---

**Project:** VentourKid  
**Category:** Childcare / School tour safety (parent + guide)  
**Updated:** 2026-08-03

---

## Global Rules

### Color Palette (Parent tracking context)

| Role | Hex | Usage |
|------|-----|-------|
| Primary | `#2563EB` | Brand, nav, icons, focus |
| Secondary | `#3B82F6` | Soft accents, chips |
| CTA | `#F97316` | Primary actions, urgency |
| Background | `#EFF6FF` | Scaffold canvas |
| Text / Ink | `#1E3A5F` | Body & titles (WCAG) |
| Soft | `#DBEAFE` | Icon wells, selected |
| Success | `#059669` | Safe / on-time |
| Danger | `#DC2626` | Errors / critical |

**Color Notes:** Tracking blue + delivery/safety orange — map, journey, parent trust.

### Typography

- **Heading:** Lexend (accessible, trustworthy)
- **Body:** Plus Jakarta Sans (friendly, readable)
- Avoid: Comic Neue, Fira Code (wrong mood for parent family app)

### Spacing / Radius / Motion

| Token | Value |
|-------|-------|
| space-xs…2xl | 4 / 8 / 16 / 24 / 32 / 48 |
| radius | 8 / 12 / 16 / 20 / pill |
| motion | 150–300ms |

### Style

**Vibrant & Block-based** — bold section titles, geometric icon blocks, high contrast, duotone teal/blue surfaces. No purple ops themes on parent flows. No emoji icons.

### Anti-patterns

- Hidden safety info
- Generic purple/dark incident UI for parents
- Touch targets &lt; 44px
- Blank empty states without action
- Low-contrast muted text (`gray-400`)
