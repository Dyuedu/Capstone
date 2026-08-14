# KTBMS-OPPLAN-TDD-000 — Test Overview (Operation Plan)

| Field                 | Value                             |
| --------------------- | --------------------------------- |
| **Document ID** | `KTBMS-OPPLAN-TDD-000`          |
| **Version**     | `2.0`                           |
| **Date**        | `2026-07-29`                    |
| **Status**      | Approved — reconciled to code    |
| **Owner**       | `GiapPQ`                        |
| **Parent**      | `KTBMS-OPPLAN-EDS-000_Overview` |

---

## 1. Phạm vi test theo lát cắt

| Lát cắt                                                                             | EDS     | TDD                 | Trạng thái test                                                                                                                                                                        |
| ------------------------------------------------------------------------------------- | ------- | ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Creation + roster gate + sync                                                         | EDS-001 | `TDD-001_Backend` | 🟢 TC-001..005 passing; ⚠ TC-006/007/008 mô tả `operation_plan_students` (DROP V37) — **cần refactor/bỏ** |
| **Plan core** (lifecycle, seed, vehicles/checkpoints/vehicle-rosters/plan-items, self-claim, roster-confirm, insurance, READY) | EDS-002 | `TDD-002_Backend` | 🟢 **code đã triển khai đầy đủ** (`OperationPlanServiceImpl`, `OperationPlanStateMachineImpl`, `OperationPlanReadyValidator`…); TDD-002 cần cập nhật khỏi mô hình "group" cũ → `operation_vehicle_rosters` |
| Ops planning UI                                                                       | EDS-003 | TDD-003             | ⬜ sau — FE `src/features/operation-plan` đã code 🟢                                                                                                                    |

## 2. Chiến lược

- **Red-Gate (CASE 2.0):** viết test FAIL với stub trước khi implement EDS-002.
- **Unit** (Mockito) cho state machine + seed + claim + READY validator; **Integration** (Postgres/Testcontainers khi có) cho migration hiện có (V54–V65) + seed thật + F1.
- Bám **invariant** businessflow §3.4 + gate §5 + hợp đồng đóng băng F1/F2 (EDS-000 §2).

## 3. Lưu ý nợ test hiện có

- `TDD-001` TC-006/007/008 assert `operation_plan_students` — bảng đã DROP (V37). Khi làm EDS-002, **refactor các TC này** sang `booking_roster_students.operation_plan_id` (F2), hoặc đánh dấu superseded.
- `OPPLAN-TC-SEC-001` (parent tracking không bypass) vẫn 🔴 chưa viết — thuộc feature parent link nhưng liên quan F2.

---

*TDD-000 — index test Operation Plan, 2026-07-19.*
