# Parent Pages Override

> Overrides Master for all parent-facing mobile screens.

**Page:** parent  
**Updated:** 2026-08-03

## Color

Tracking blue `#2563EB` + CTA orange `#F97316` + canvas `#EFF6FF` + ink `#1E3A5F`. Soft wells `#DBEAFE`.

## Typography

Lexend headings + Plus Jakarta Sans body (adult parent UX).

## Layout (mobile)

1. Brand AppBar  
2. Journey / status hero  
3. Quick action blocks  
4. Child + consent trust  
5. Recent alerts  

## Flutter mapping

- `lib/shared/theme/app_theme.dart`
- `lib/shared/widgets/parent_ui.dart`
- Parent features under `lib/features/{parent,auth,profile,notification,consent,newsfeed,media,tracking,livestream,ai_assistant,face_attendance,incident,tour}`

## Checklist

- [x] Theme tokens
- [x] Parent UI kit
- [x] Dashboard + link child
- [x] Auth / profile / notifications
- [x] Consent trip + public
- [x] AI assistant / tours
- [x] Incident light brand (no purple dark)
- [x] Tracking / livestream picker / replay accents
- [x] Face enroll
