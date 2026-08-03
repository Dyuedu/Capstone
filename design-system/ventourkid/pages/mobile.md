# Mobile App Override

> Overrides `design-system/ventourkid/MASTER.md` for Flutter mobile.

**Page:** ventourkid-mobile  
**Generated:** 2026-08-03

## Deviations from Master

| Token | Master | Mobile Override | Reason |
|-------|--------|-----------------|--------|
| Heading font | Baloo 2 | Lexend | Adult parent/guide readability & trust |
| Body font | Comic Neue | Plus Jakarta Sans | Ops UI clarity; already in codebase |
| CTA radius | 8px | 12px (`radiusMd`) | Material 3 touch targets |
| Touch target | — | min 44–48px | UX guideline: mobile touch size |
| Action cards | rainbow | teal duotone + alert orange | Brand cohesion; avoid generic purple AI look |

## Screen priorities

1. Auth (login / register) — brand hero + CTA blue buttons
2. Parent dashboard — teal quick actions, journey card, nav bar
3. Guide dashboard — selected tour highlight, block tools grid
4. Shared empty / error / loading — consistent feedback states

## Flutter mapping

- Tokens: `lib/shared/theme/app_theme.dart`
- Shared widgets: `lib/shared/widgets/`
- Auth chrome: `lib/features/auth/presentation/widgets/auth_scaffold.dart`
