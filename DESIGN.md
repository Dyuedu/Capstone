# VentourKids UI Design System

This file is the required design source for every next VentourKids screen.

Any AI assistant, designer, or developer creating new UI in this repository must read and follow this file before producing screens, components, or page-level layouts. If a new screen intentionally diverges from these rules, update this file first and state the reason in the implementation notes.

## Design Intent

VentourKids should feel premium, scenic, guided, safe, and calm. The current landing page uses Mount Bromo travel imagery, large editorial typography, white surfaces, neutral text, glass overlays on media, rounded photographic cards, and subtle motion.

New screens must preserve that visual language while adapting density to the screen type:

- Marketing and public pages: image-led, airy, cinematic, editorial.
- Auth pages: immersive media background, focused glass form, minimal distraction.
- Dashboard and management pages: calmer and more utilitarian, but still use the same typography, neutral palette, measured radius, and polished spacing.

## Current Implementation References

Primary frontend path:

```text
05-Development/ventourkid-web/src
```

Landing page implementation:

```text
shared/landing/pages/LandingPage.tsx
shared/landing/components/BromoHero.tsx
shared/landing/components/BrandLogo.tsx
shared/landing/components/MarketingPillButton.tsx
shared/landing/components/SectionLabel.tsx
shared/landing/sections/MomentsSection.tsx
shared/landing/sections/PackagesSection.tsx
shared/landing/sections/TestimonialsSection.tsx
shared/landing/sections/BookingSection.tsx
shared/landing/sections/FooterSection.tsx
shared/landing/data/landingData.ts
```

Additional detailed landing reference:

```text
05-Development/ventourkid-web/src/shared/theme/design.md
```

## Brand

- Brand name: `VentourKids`.
- Personality: premium adventure travel, trustworthy, warm, scenic, family-friendly.
- Tone: short, clear, cinematic, practical.
- Avoid corporate-heavy language on public pages.
- Use verbs such as `Discover`, `Experience`, `Explore`, `Reserve`, `Book`, `Guide`, and `Start`.

## Core Visual Principles

1. Use real travel imagery or product-relevant media as the emotional anchor.
2. Keep the UI mostly neutral and let photography provide color.
3. Use glass only when the surface sits on top of image or video.
4. Use white page surfaces and neutral text hierarchy for readability.
5. Prefer large editorial headings on public pages, compact headings inside tools and dashboards.
6. Use rounded pills for CTAs, nav controls, filters, badges, and icon controls.
7. Avoid nested cards, heavy boxed sections, decorative gradient blobs, and abstract SVG backgrounds.
8. Keep motion subtle: entrance fade-up, card lift, button scale.
9. Maintain responsive layouts without accidental horizontal scroll.

## Color System

Use these colors as the default palette:

```text
Page background          #efefef
Main surface             #ffffff
Primary text             Tailwind neutral-950
Secondary text           Tailwind neutral-500
Muted text               Tailwind neutral-400
Muted surface            Tailwind neutral-100
Soft border              Tailwind neutral-200
Dark CTA                 Tailwind neutral-950
Dark CTA text            #ffffff
Hero/media text          #ffffff
Glass background         white/10 to white/20
Glass border             white/20 to white/45
Hero overlay             black/18 to black/40
Warm media accent        rgba(255,137,75,0.20 to 0.30)
Rating stars             Tailwind amber-400
Success accent           emerald-400 / emerald-500
Error accent             red-300 / red-400
```

Rules:

- Do not introduce a dominant purple, blue-gradient, beige-only, or dark-slate-only theme.
- Do not use large saturated color blocks unless the domain requires a clear status state.
- Use `neutral-950` for primary actions and high-emphasis text.
- Use `neutral-500` for supporting copy.
- Use translucent white glass only over imagery or dark media.

## Typography

Global font:

```css
font-family: 'Plus Jakarta Sans', Inter, system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
```

Type rules:

- Use `font-sans` for all new screens.
- Use `tracking-normal` by default.
- Do not use broad negative letter spacing.
- Do not scale regular UI text with viewport width.
- Use clamp or large responsive sizes only for true hero headlines.
- Keep card labels and dashboard text compact.

Recommended scale:

```text
Hero H1                  text-[42px] to text-[88px], font-light/semibold, leading-[1.04]
Marketing section H2     text-4xl to lg:text-[86px], font-medium, leading-tight
Dashboard page H1        text-2xl to text-3xl, font-semibold
Panel/card title         text-base to text-xl, font-semibold/medium
Body copy                text-sm to text-base, leading-6/leading-7
Micro copy               text-xs, leading-5
Button text              text-sm, font-medium/semibold
```

## Layout

Marketing/public page shell:

```tsx
<main className="min-h-screen overflow-x-clip bg-[#efefef] font-sans text-neutral-950">
  <div className="bg-white">
    {/* sections */}
  </div>
</main>
```

Landing section rhythm:

```text
Vertical padding         py-16 to py-24
Intro max width          620px to 980px
Content max width        940px to 1120px
Default horizontal pad   px-5 on mobile
Default grid gap         gap-5, gap-6, gap-8, gap-10
```

Dashboard/tool rhythm:

```text
Page padding             24px to 32px desktop, 16px mobile
Panel radius             8px to 16px depending on density
Table/list density       compact but readable
Primary controls         top-right or near page title
Filters                  segmented controls, selects, inputs, toggles
```

Rules:

- Public sections should be full-width bands or unframed layouts, not stacked decorative cards.
- Cards are for repeated items, modals, compact panels, and meaningful grouped content.
- Do not put cards inside cards.
- Keep centered marketing intro copy narrow.
- Dashboards should prioritize scanning and repeated action over decorative hero layouts.

## Radius

Use these radius patterns:

```text
Pills, badges, nav, icon buttons       rounded-full
Hero bottom edge                       rounded-b-[18px] to rounded-b-[24px]
Glass media cards                      rounded-[18px] to rounded-[22px]
Large image cards                      rounded-[18px] to rounded-[24px]
Small image cards                      rounded-[13px] to rounded-[18px]
Dashboard cards/panels                 rounded-xl or less when dense
Inputs                                 rounded-xl
Modals                                 rounded-[20px] to rounded-[28px]
```

Rules:

- Stronger rounding is acceptable for travel imagery and immersive public UI.
- Use tighter radius for dense management screens.
- Avoid huge radius on ordinary dashboard cards.

## Imagery And Media

Current landing hero uses:

```text
public/videos/home-banner.mp4
```

Image-led section data lives in:

```text
shared/landing/data/landingData.ts
```

Rules:

- Public pages must use meaningful travel or product-relevant media.
- Prefer inspectable, bright, real imagery over dark blurred stock-like backgrounds.
- Use full-bleed media for hero and final CTA sections.
- Use `object-cover object-center` for hero media.
- Add dark overlays only as needed for text legibility.
- Do not replace meaningful imagery with abstract gradients or decorative SVGs.

## Glass Treatment

Use glass surfaces on image/video backgrounds:

```text
rounded-full border border-white/35 bg-white/18 backdrop-blur-md
shadow-[inset_0_1px_0_rgba(255,255,255,0.3)]
```

For cards over media:

```text
rounded-[18px] border border-white/25 bg-white/14 text-white
shadow-[0_22px_62px_rgba(0,0,0,0.22)] backdrop-blur-md
```

Rules:

- Do not use glass panels on plain white dashboards unless there is a clear visual reason.
- Ensure text over glass remains readable.
- Use white alpha text such as `text-white/70` only on dark/image backgrounds.

## Components To Reuse

Use existing landing components when building public marketing UI:

- `BrandLogo`
- `BromoHero`
- `MarketingPillButton`
- `SectionLabel`

Use existing shared app components for operational screens:

- `AppButton`
- `AppTextField`
- `AppPageHeader`
- `AppDataGrid`
- `AppLoading`
- `AppErrorView`
- `AppEmptyView`
- `ConfirmDialog`

Rules:

- Do not create duplicate button, text field, grid, loading, or empty-state components unless the existing component cannot support the use case.
- Use `lucide-react` icons for public/landing UI where the app already uses them.
- Use Material UI icons/components where existing dashboard pages already use Material UI patterns.

## Motion

Use `motion/react` for marketing interactions.

Shared landing motion style:

```ts
{
  initial: { opacity: 0, y: 46 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, amount: 0.22, margin: '-10% 0px -10% 0px' },
  transition: { duration: 0.95, ease: [0.16, 1, 0.3, 1] },
}
```

Motion rules:

- Section entrance: fade up, no bounce.
- Card hover: lift `y: -5` to `y: -10`.
- Button hover: `scale: 1.04`.
- Button tap: `scale: 0.98`.
- Avoid spinning, bouncing, excessive parallax, and layout-shifting animation.
- Respect reduced motion where practical.

## Public Page Pattern

Use this pattern for future marketing pages:

```text
Hero / media-led first viewport
Intro or moments section
Offer/package grid
Social proof or trust section
Process/how-it-works section
Final image CTA
Footer
```

Public page requirements:

- First viewport must clearly show the brand or product context.
- Hero content must not be inside a card.
- Hero should use real media as background.
- CTA should be obvious but not visually noisy.
- Keep section headings centered unless the content strongly benefits from an editorial split layout.

## Auth Page Pattern

Current auth pages use:

- Full-screen media/video background.
- Dark overlay for legibility.
- Centered glass form.
- White text on glass.
- Rounded inputs and pill primary buttons.

Rules:

- Keep auth screens focused.
- Do not add marketing section stacks inside auth pages.
- Reuse the immersive media style from the landing hero.
- Keep forms accessible and readable with clear validation states.

## Dashboard And Management Pattern

Operational screens should adapt the brand without becoming landing pages:

- Use white or very light neutral background.
- Use compact page headers.
- Use clear filters and tables/lists.
- Use restrained cards/panels with moderate radius.
- Use `neutral-950` for titles/actions and `neutral-500` for metadata.
- Use status colors only for status meaning.
- Avoid full-bleed hero sections inside dashboards.
- Avoid decorative travel cards when the user is doing admin work.

## Accessibility And Responsiveness

Rules:

- Maintain readable contrast, especially on image overlays and glass.
- All interactive icon-only controls need accessible labels or visible context.
- Text must not overflow buttons, cards, or panels.
- Avoid accidental horizontal scrolling.
- Hero media rail or carousel may scroll horizontally, but the page shell must use `overflow-x-clip` or equivalent.
- Header nav can hide on mobile, but essential CTA and brand should remain available.
- Test visually at mobile, tablet, and desktop breakpoints.

## Content Rules

- Use concise section copy.
- Prefer 1-2 lines for supporting paragraphs on desktop.
- Use concrete travel outcomes, not generic SaaS wording.
- Do not put instructions like "Click here to..." as visible UI copy unless necessary for form clarity.
- Keep repeated landing data in `landingData.ts`.

## Do

- Use scenic media as the visual anchor.
- Use white surfaces and neutral text hierarchy.
- Use rounded image cards and pill CTAs.
- Use `SectionLabel` for marketing section eyebrows.
- Use subtle motion.
- Reuse existing shared components.
- Keep operational pages efficient and scannable.
- Update this file when the design language intentionally changes.

## Do Not

- Do not create new screens without following this file.
- Do not invent a new dominant color palette.
- Do not use purple/blue gradient hero backgrounds.
- Do not use abstract blobs, bokeh orbs, or decorative SVG backgrounds.
- Do not place hero content inside a floating card.
- Do not nest cards inside cards.
- Do not make dashboard pages look like marketing landing pages.
- Do not add visible nested scrollbars inside normal page sections.
- Do not use broad negative letter spacing.

## Required Checklist For New Screens

Before finishing any new UI screen:

```text
[ ] DESIGN.md was read before implementation.
[ ] Existing components were reused where practical.
[ ] Brand name and tone match VentourKids.
[ ] Font uses Plus Jakarta Sans / font-sans.
[ ] Colors follow the neutral + media-led system.
[ ] Glass appears only over media or dark backgrounds.
[ ] Radius and shadows match the screen type.
[ ] Text fits at mobile and desktop sizes.
[ ] No accidental horizontal scroll.
[ ] Motion is subtle and does not shift layout.
[ ] Public pages use meaningful media.
[ ] Dashboard pages remain efficient and scannable.
[ ] Build or relevant verification was run when code changed.
```
