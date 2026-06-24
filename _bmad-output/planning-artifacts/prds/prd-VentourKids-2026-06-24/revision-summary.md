# Revision Summary - VentourKids PRD

## 1. What sections were changed

- Rewrote the PRD structure to make MVP boundary explicit and remove ambiguity around scope.
- Expanded `## 2.3 Key User Journeys` with Tour Manager, tracker replacement, media review, admin governance, and tour closure flows.
- Revised feature sections `4.3` through `4.14` to tighten business rules, permissions, sensitive-data handling, offline behavior, GPS/LBS states, media/livestream controls, and AI scope.
- Added `## 5. Role Permission Matrix`.
- Added `## 6. Sensitive Data Governance`.
- Replaced old `## 6. MVP Scope` with `## 7. MVP Release Boundary` using Must-Have / Should-Have / Post-MVP / Out-of-Scope.
- Added `## 9. Offline & Emergency Operating Rules`.
- Updated success metrics, assumptions, NFRs, constraints, and remaining open questions.

## 2. Which validation findings were addressed

- Addressed the unclear MVP scope by adding a strict release boundary and moving AI/full moderation/advanced analytics out of MVP dependency.
- Addressed missing role policy by adding a role permission matrix for all requested roles and sensitive actions.
- Addressed weak data sensitivity rules by adding a full data-class governance table with viewer, retention, masking, export, deletion, and audit requirements.
- Addressed offline/emergency gaps by defining allowed offline actions, saved states, sync priority, conflict handling, duplicate prevention, timestamp rules, and degraded-mode behavior.
- Addressed GPS/LBS weakness by defining tracker states, stale/offline thresholds, visibility rules, replacement confirmation, selected-tracker restrictions, and unassignment after tour closure.
- Addressed media/livestream ambiguity by defining default visibility, consent checks, review/removal flow, host control, recording policy, replay access, and retention.
- Addressed incomplete journey coverage by adding the high-risk operational journeys called out in review.

## 3. Remaining risks, if any

- InsightFace licensing still needs explicit legal/product validation before broader deployment.
- SMS gateway and livestream infrastructure may still need hardening if the capstone demo scope expands beyond controlled MVP usage.
- Some retention values are now product-defined for MVP readiness, but may still need compliance review against school/organizational policy.

## 4. Whether the PRD is now ready for re-validation

Yes. The PRD is now structured for re-validation and should be materially easier to pass a focused MVP/readiness review.
