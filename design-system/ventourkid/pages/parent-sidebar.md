# Parent Sidebar Override

> Overrides Master for the parent mobile navigation drawer.

**Page:** parent-sidebar  
**Updated:** 2026-08-03

## Rules

- Brand header: primary blue block + white brand text (hero-level brand in drawer)
- Group nav into clear sections (one job per section): Chính / Con & chuyến / An toàn & media
- Touch targets ≥ 48px; 8px gaps between items
- Icon wells use `primarySoft` + `primary` icons (vibrant block-based)
- Selected item: soft blue fill + bold label
- Logout pinned at bottom with danger-tint, not mixed into list
- No emoji icons; fix Vietnamese diacritics
- Preserve existing navigation callbacks / go_router paths

## Mapping

`lib/features/parent/presentation/views/parent_dashboard_page.dart` → `_ParentDrawer`
