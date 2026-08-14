# BF-03 — Tour Execution (START → END) (target flow)

| Field              | Value                                                                                                                                                                       |
| ------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Document ID        | `BF-03`                                                                                                                                                                   |
| Partitions         | Tour Guide · System · Parent                                                                                                                                              |
| Legal improvements | §6A (tracking lifecycle + headcount tick), §6B (consented attendance), §6C (location scope), §6D (consented livestream + blur), §6E (incident), §6G (consented media) |

## 1. Intent & delta vs. current code

Deliver the **operational goal** (the assigned guide runs the trip on-site) while **closing the legal gaps**:

- START/END **emit events** so tracking **auto-starts / auto-stops** (and the device is released) — bounding collection to the trip.
- The **guide is scoped to their assigned plan/group**.
- Attendance, livestream and media pass the **consent gate**; a non-consenting child is **excluded / blurred**.
- Each checkpoint requires a **completion tick with headcount confirmation** (no child left behind).
- A **parent sees only their own child** (location, livestream, photos).

The per-checkpoint work is a **loop** (`repeat`). The checkpoint decision has **two meaningful branches** (tick vs. raise incident), so there is no empty diamond.

## 2. Swimlane Activity Diagram (UML 2.5.1)

```plantuml
@startuml
title BF-03 - Tour Execution (START to END)
skinparam shadowing false

|#LightSalmon|Tour Guide|
start
:Open assigned operation plan;
note right: (**L6** Art.26) guide sees only\ntheir own plan
:Press START;

|#LightGreen|System|
:Plan -> IN_PROGRESS (audit);
:Emit PlanStarted -> start tracking;
note right: (**L6** Art.3) bound to trip time.\nBooking stays CONFIRMED (no mirror)

repeat
  |#LightSalmon|Tour Guide|
  :Show itinerary & activity content;
  :Run attendance (own group);
  note right: (**L6** Art.11/20) consent-gated FACE
  :Livestream / upload media;
  note right: (**L5** Art.36) consent + blur\nnon-consenting child; media moderated
  if (Headcount complete?) then (yes)
    :Tick checkpoint complete;
    note right: (**L16** Art.46) no child left behind
  else (no)
    :Raise missing-student incident;
    |#LightGreen|System|
    :Escalate & notify (scoped);
    note right: (**L4** Art.47-48)
  endif
repeat while (More checkpoints?) is (yes) not (no)

|#LightBlue|Parent|
:Receive scoped alerts; view own child\n(location / livestream / photos);
note right: (**L6** Art.20/26; **L4** Art.21)\nthroughout the trip, own child only

|#LightSalmon|Tour Guide|
:Press END;
note right: (**L16** Art.46) blocked until\nfinal attendance is done

|#LightGreen|System|
:Plan -> COMPLETED (audit);
fork
  :Emit PlanCompleted -> stop tracking\n& release device;
fork again
  :Start retention timers;
  note right: (**L6** Art.3) roster/face/\nmedia/telemetry -> BF-04
end fork
note right: Booking stays CONFIRMED —\noperational status = Op Plan only
stop
@enduml
```

## 3. Legal gates during execution

| Point              | Gate                                                      | Statute                  |
| ------------------ | --------------------------------------------------------- | ------------------------ |
| START              | Assigned guide only; tracking starts                      | L6 Art.26, Art.3         |
| Attendance         | Consent (FACE) + group scope                              | L6 Art.11, 20            |
| Livestream / Media | Consent + blur non-consenting + moderation                | L5 Art.36                |
| Checkpoint         | Completion tick + headcount confirm                       | L16 Art.46               |
| Parent view        | Own child only                                            | L6 Art.20, 26; L4 Art.21 |
| END                | Blocked until final attendance; stop tracking + retention | L16 Art.46; L6 Art.3     |

> **Parent partition note:** the parent observes *throughout* the trip (concurrent with the loop). It is drawn as one action with a "throughout" note rather than a parallel lane inside every checkpoint, to keep the diagram readable — the access rule (own child only) is the compliance-relevant part.
