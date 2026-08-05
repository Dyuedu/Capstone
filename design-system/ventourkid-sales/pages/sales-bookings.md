# Sales Bookings Page Overrides

> **PROJECT:** VentourKid Sales  
> **Page:** `/sales/bookings` + nested flows + detail tabs  
> **Updated:** 2026-08-03

> Overrides Master for all Sales booking screens in `ventourkid-web`.

---

## Color

- Canvas: `#F8FAFC`
- Ink: `#0F172A` / `#020617`
- Muted: `#64748B`
- CTA / focus: `#0369A1` (sky-700)
- Offline channel badge: amber well (`#FFFBEB` / `#B45309`)
- Success wells: emerald; warning: amber; danger: red

## Typography

Plus Jakarta Sans (app-wide). Headings semibold; body `text-sm` / `text-slate-*`.

## Layout

1. PageHeader (eyebrow + title + refresh/actions)
2. Metric strip (queue) or BookingSummaryHeader (detail)
3. Filters / icon tabs
4. Primary workspace (table or tab panel)
5. Secondary actions (back) at bottom — never compete with primary CTA

## Queue (`/sales/bookings`)

- Metric cards filter by status group (clickable)
- Search + Vietnamese status filter
- Skeleton while loading (never blank `null`)
- Table: booking name + channel chip + short id; tabular nums for HS

## Detail tabs

Icon segmented tabs: Thông tin · Đề xuất · Hợp đồng · Lịch sử  
Badges on Đề xuất / Hợp đồng when content exists.  
Info tab: labeled definition rows, not dense paragraphs.  
History: vertical timeline, not flat list only.

## Forms (proposal / contract / offline)

- Visible labels (`htmlFor`), never placeholder-only
- Focus ring `ring-sky-700/20` + border sky-700
- Upload: dashed dropzone with hover feedback + `role="alert"` on errors
- 150–200ms transitions; respect `prefers-reduced-motion`

## Anti-patterns

- No emoji icons
- No purple / glow / dark-default
- No hover scale that shifts layout on sales surfaces
- No English-only status codes in UI labels
