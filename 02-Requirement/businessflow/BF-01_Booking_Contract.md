# BF-01 — Booking Request → Contract (target flow)

| Field              | Value                                                                                                                                                                        |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Document ID        | `BF-01`                                                                                                                                                                    |
| Partitions         | School Rep · Sales Staff · Tour Manager · System                                                                                                                          |
| Legal improvements | §4.2.1 (proposal shows deposit/cancellation), §4.2.3 (contract has 5 clauses + DPA), §4.2.4 (review before signing), §5A/§7 (consent collected in prep BF-02, not here) |

## 1. Intent & delta vs. current code

Keep the existing commercial lifecycle (propose → accept → review-before-sign), and **add three legal touch-points**:

- The proposal **summarises deposit / cancellation / refund** so the school gives *informed* acceptance.
- The contract **must contain all 5 statutory clauses (a–e)** — especially (c) force majeure, (d) cancellation terms, (e) insurance — checked at review.
- The contract embeds the **data-processing agreement (DPA)** — the school undertakes to obtain parental consent — establishing the lawful basis. **Actual per-parent consent is NOT collected here** (parent data does not exist yet); it is recorded in **prep (BF-02) after the roster is imported**.

Two **rework loops** replace the earlier dead-ends: a rejected proposal returns to *revise proposal*; a rejected contract returns to *revise contract*.

> **Design decision — Booking lifecycle ends at CONFIRMED.** The commercial artifact (Booking) is terminal at **CONFIRMED** (handed to operations) or **CANCELLED** (killed before operations). All operational status — running, completed, cancelled-at-prep — lives on the **Operation Plan** (1:1 with the booking). *Rationale:* clean bounded contexts + single source of truth; and no legal rule requires the status on the booking (audit trail + Op Plan status already satisfy accountability/retention). The current code mirrors only ONGOING/COMPLETED onto the booking but **not** op-plan cancellation — so a CONFIRMED booking whose plan is cancelled at prep goes **stale**. The target avoids this by not mirroring at all. (See the Booking EDS proposal and BF-03.)

## 2. Swimlane Activity Diagram (UML 2.5.1)

```plantuml
@startuml
title BF-01 - Booking Request to Contract (target)
skinparam shadowing false

|#LightBlue|School Rep|
start
:Submit tour request;

|#LightYellow|Sales Staff|
repeat
  :Build / revise proposal;
  note right: (**L7**) show deposit &\ncancellation summary
  :Send proposal;
  |#LightBlue|School Rep|
  :Review proposal;
  backward:Request changes;
repeat while (Accepted?) is (no) not (yes)

|#LightYellow|Sales Staff|
repeat
  :Draft / revise contract;
  note right: (**L1** Art.39) 5 clauses a-e\n+ DPA (school undertakes consent)
  :Submit for review;
  |#Pink|Tour Manager|
  :Review contract content;
  backward:Reject with reason;
repeat while (Approved?) is (no) not (yes)

|#LightYellow|Sales Staff|
:Attach signed & sealed scan;
:Finalize;

|#LightGreen|System|
:Confirm booking (TERMINAL);
note right: Booking lifecycle ENDS here.\nRuntime status lives on Op Plan
:Create operation plan (-> BF-02);
note right: (**L6** Art.20) per-parent consent\ncollected in prep (BF-02), after roster
stop
@enduml
```

## 3. Legal gates in this flow

| Step           | Gate                                                  | Statute              |
| -------------- | ----------------------------------------------------- | -------------------- |
| Proposal       | Deposit / cancellation summary shown to school        | L7 Art.9             |
| Draft contract | Template carries all 5 clauses a–e                   | L1 Art.39.3          |
| Review         | TM checks content (or auto-pass on a vetted template) | L7 Art.23–28        |
| Confirmed      | Parent-consent collection triggered (DPA)             | L6 Art.20; L5 Art.36 |

## 4. Contract mandatory clauses (a–e) — kept out of the diagram box for legibility

(a) quantity / quality / price / time / method of services · (b) contract value & payment · (c) force-majeure liability exclusion · (d) change / cancellation conditions & financial responsibility · (e) **traveller insurance clause**.

> The insurance **certificate** is not collected here (no roster yet) — only clause (e). The real certificate is a hard-gate in BF-02 (§5B).
