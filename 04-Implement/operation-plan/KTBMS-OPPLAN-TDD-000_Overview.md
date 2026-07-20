# KTBMS-OPPLAN-TDD-000 — Test Overview (Operation Plan)

| Field                 | Value                             |
| --------------------- | --------------------------------- |
| **Document ID** | `KTBMS-OPPLAN-TDD-000`          |
| **Version**     | `1.0`                           |
| **Date**        | `2026-07-19`                    |
| **Status**      | Approved                          |
| **Owner**       | `GiapPQ`                        |
| **Parent**      | `KTBMS-OPPLAN-EDS-000_Overview` |

---

## 1. Phạm vi test theo lát cắt

| Lát cắt                                                                             | EDS     | TDD                 | Trạng thái test                                                                                                                                                                        |
| ------------------------------------------------------------------------------------- | ------- | ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Creation + roster gate + sync                                                         | EDS-001 | `TDD-001_Backend` | 🟢 8 unit TC passing (TC-001..008); ⚠ TC-006/007/008 mô tả`operation_plan_students` — **cần cập nhật** sang mô hình F2 (`operation_plan_id` trực tiếp) khi refactor |
| **Plan core** (lifecycle, seed, groups/vehicles/checkpoints, self-claim, READY) | EDS-002 | `TDD-002_Backend` | 🔴 Red-Gate — chưa viết (code chưa có)                                                                                                                                              |
| Ops planning UI                                                                       | EDS-003 | TDD-003             | ⬜ sau                                                                                                                                                                                   |

## 2. Chiến lược

- **Red-Gate (CASE 2.0):** viết test FAIL với stub trước khi implement EDS-002.
- **Unit** (Mockito) cho state machine + seed + claim + READY validator; **Integration** (Postgres/Testcontainers khi có) cho migration V44 + seed thật + F1.
- Bám **invariant** businessflow §3.4 + gate §5 + hợp đồng đóng băng F1/F2 (EDS-000 §2).

## 3. Lưu ý nợ test hiện có

- `TDD-001` TC-006/007/008 assert `operation_plan_students` — bảng đã DROP (V37). Khi làm EDS-002, **refactor các TC này** sang `booking_roster_students.operation_plan_id` (F2), hoặc đánh dấu superseded.
- `OPPLAN-TC-SEC-001` (parent tracking không bypass) vẫn 🔴 chưa viết — thuộc feature parent link nhưng liên quan F2.

---

*TDD-000 — index test Operation Plan, 2026-07-19.*
