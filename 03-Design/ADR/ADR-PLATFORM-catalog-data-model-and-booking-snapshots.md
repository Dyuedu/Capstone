# ADR-PLATFORM — Catalog data model (pricing/capacity granularity) & downstream booking snapshots

**Status:** `Proposed — chưa implement (ghi nhận 2026-07-06)`
**Date:** 2026-07-06
**Deciders:** GiapPQ, Claude (AI-assisted)
**Context tags:** #catalog #destination #activity #tour-package #booking #operation-plan #pricing #snapshot #data-model
**Related ADRs:** ADR-06 (Destination), ADR-08 (Activity), ADR-09 (Tour Package), ADR-01/02 (Booking bounded context), ADR-BOOKING-catalog-data-completeness-and-ownership (complementary — field-completion *ownership*, not structural shape), ADR-BOOKING-roster-and-operation-plan (operation plan owner)

---

## Context — Problem

A professional BA+SA review of the catalog → booking → operation chain (verified against `erd_v0.drawio.html` and current entities) found the *flow architecture* sound but the *catalog data model* too thin to support real quotation and contract integrity. Four structural findings (F1–F4):

- **F1 — Price/capacity live on the wrong entity.** Price is a single scalar on `destinations.last_updated_price`; `activity_templates` (the real priced, capacity-bearing, time-bounded unit sold by an external provider) has **no price, no capacity, no duration**. A proposal's `BookingVersion.pricePerStudent` therefore has no catalog source to snapshot from — it is typed by hand, disconnected from the catalog.
- **F2 — No historical snapshot (drift).** `booking_itinerary_items.activity_id` and `bookings.tour_package_id` are live raw-UUID references. Verified: `BookingServiceImpl` reads **live** activity rows to render names. Renaming/deactivating a catalog row after a contract is signed silently changes what the signed proposal/contract displays — a legal-integrity risk. Soft-delete preserves the *row* but not the *content*.
- **F3 — Package itinerary uses absolute `Instant` start_time.** A "reusable" template whose stops are pinned to absolute datetimes (e.g. `2026-07-06T09:00Z`) cannot be reused for another tour date.
- **F4 — Package → Booking handoff is id-only.** Selecting a package does not seed the proposal itinerary/price (verified: `BookingServiceImpl:95` only stores the id). At the data layer the package is a browse-only artifact, not a quotation accelerator.

This ADR fixes the *structural shape* of catalog data and how downstream contexts consume it. It does **not** cover *who fills missing fields / when* — that is ADR-BOOKING-catalog-data-completeness-and-ownership.

## Options Considered

| # | Option | Pros | Cons |
|---|--------|------|------|
| A | Keep price on `destination` (status quo) | No change | Cannot price per-activity; proposal price disconnected from catalog; F1 unsolved |
| B | Move price/capacity/duration onto `Activity` (single columns) | Correct grain; enough for MVP quotation | No price tiers (age/season/group) yet |
| C | `Activity` + a child `activity_pricing` table (tiers) | Full real-world pricing | Heavier; premature for MVP |
| S1 | Reference live catalog from booking (status quo) | Simplest writes | F2 legal drift |
| S2 | Snapshot catalog fields into booking/contract at version-accept time | Contract reproducibility | Extra write-time copy + storage |

## Decision

1. **Priced/constrained unit = `Activity`.** Add `unit_price`, `min_capacity`/`max_capacity`, `duration_minutes` to `Activity`. Adopt **Option B now**, structured so **Option C** (an `activity_pricing` tier child) can be added later without reshaping callers. `destinations.last_updated_price` becomes an explicitly **non-authoritative reference** only — never summed into any quote.
2. **Snapshot at consumption (Option S2).** When a `BookingVersion` is created/accepted, `booking_itinerary_items` stores snapshot columns (`activity_name`, `activity_detail`, `unit_price_snapshot`) captured at that moment. Contract/legal artifacts render from snapshots, **never** re-derive display or price text from live catalog rows. Cross-context references stay raw UUID (ADR-01/02 unchanged) but every reference used in a legal artifact is paired with a snapshot.
3. **Package itinerary time = relative.** Replace `tour_package_itinerary_item.start_time (Instant)` with `day_no (int)` + `time_of_day (LocalTime)`. Absolute datetimes are materialized only into `BookingVersion` when a concrete tour date exists.
4. **Package → Booking seeding.** Creating a `BookingVersion` from a `tour_package_id` copies the package itinerary (as snapshots per §2) and `base_price` as the starting proposal; the sales staff then negotiates from there.

## Consequences

**Positive**
- Quotations can be composed from catalog unit prices; the package finally accelerates quoting (F4).
- Signed proposals/contracts are reproducible and drift-free (F2).
- Packages are genuinely reusable across dates (F3).

**Negative (accepted trade-offs)**
- More columns; snapshot data duplicates some catalog text by design (that duplication *is* the integrity guarantee).
- Package-seeding adds a copy step at BookingVersion creation.

**Risks**
- **Migration under `ddl-auto: none` (no Flyway).** Hibernate creates/alters **nothing** — every new column AND every data move needs an explicit, idempotent SQL file in `database/sql-reference/V*.sql`, run by hand + BE restart. Required steps: (a) add the new Activity columns, (b) move any meaningful destination prices to activities, (c) backfill snapshots for existing bookings (or accept that pre-existing bookings keep live references), (d) repurpose `destination.last_updated_price` to reference-only.
- The `start_time → day_no/time_of_day` change is **not** additive — existing `tour_package_itinerary_item` rows need a conversion script; nothing is automatic.

**Scope / dependencies**
- F1, F2, F3, F4 are catalog + booking team's to implement.
- Operation-plan consumption already hangs off `booking_version_id` (correct source) and needs no change here; the operation module reads the booking snapshots, not the catalog.
- **Not yet implemented — this ADR fixes direction only.**

**Decisions unlocked**
- ADR-PLATFORM: `activity_pricing` tier model (Option C) when age/season/group pricing is required.

---

## §AI Prompt Constraint

```
Per ADR-PLATFORM-catalog-data-model-and-booking-snapshots:
1. MUST place price/capacity/duration on Activity (unit_price, min_capacity, max_capacity, duration_minutes); destination.last_updated_price is reference-only and MUST NEVER be summed into a quote.
2. MUST snapshot activity_name/activity_detail/unit_price into booking_itinerary_items at BookingVersion create/accept; contract & proposal rendering MUST read snapshots, NEVER live catalog rows.
3. MUST model tour_package_itinerary_item time as day_no + time_of_day (relative); absolute datetime is produced only when materializing a BookingVersion for a real tour date.
4. When creating a BookingVersion from a tour_package_id, MUST copy the package itinerary (as snapshots) and base_price as the starting proposal.
5. Cross-context IDs stay raw UUID (no JPA FK across contexts, ADR-01/02); any cross-context ID used in a legal artifact MUST be paired with a snapshot column.
6. Under ddl-auto:none, Hibernate creates/alters NOTHING — every new column, nullability change, and data move requires an explicit idempotent SQL file in database/sql-reference/V*.sql (run by hand + BE restart); never assume Hibernate touches the schema.
```
