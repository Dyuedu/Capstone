# Seed Data Example — Accounts & Tours

All accounts are **brand new** (do not reuse old ones). **Password for everyone: `123456`**.

Login with email (or phone) + password.

## Accounts

| Role | Full name | Email | Phone | Notes |
|------|-----------|-------|-------|-------|
| SALES_STAFF | Trần Sale Seed | `sale.seed@seed.vn` | `+84931000001` | Owns both bookings (sales_staff_profile) |
| TOUR_MANAGER | Nguyễn Manager Seed | `tm.seed@seed.vn` | `+84931000002` | Tour Manager — lead operator of both plans |
| TOUR_OPERATOR_STAFF | Lê Operator Seed | `ops.seed@seed.vn` | `+84931000003` | Tour Operator staff |
| SCHOOL_REPRESENTATIVE | Phạm Hiệu Phó Seed | `schoolrep.seed@seed.vn` | `+84931000004` | School representative of Trường Tiểu học Nguyễn Seed |
| TOUR_GUIDE | Võ Hướng Dẫn 1 | `guide1.seed@seed.vn` | `+84931000005` | Guide of Tour A (ready to start) |
| TOUR_GUIDE | Đỗ Hướng Dẫn 2 | `guide2.seed@seed.vn` | `+84931000006` | Guide of Tour B (near end) |
| TEACHER | Hoàng Cô Chủ Nhiệm | `teacher.seed@seed.vn` | `+84931000007` | Homeroom teacher (GVCN), accompanying both tours |
| PARENT | Phụ Huynh Của Bạn (Tester) | `parent.me@seed.vn` | `+84931000008` | **YOU** — parent of the tester student (enroll this child's face to start Tour A) |
| PARENT | Phụ Huynh Demo | `parent.demo@seed.vn` | `+84931000009` | Parent of the other students (faces pre-enrolled) |

## Tour A — prep DONE, ready to start (`operation_plans.status = READY`)

- School: **Trường Tiểu học Nguyễn Seed**, package **Tour Bảo tàng Dân tộc học**, planned date **2026-08-05**, 1 bus (Xe 45 chỗ, guide **guide1**), homeroom teacher accompanying.
- Roster: **6 students (class 4A)**, all assigned to the bus; roster confirmed + locked; prep task done; ATTENDANCE items ready; parent face-consent recorded for all.
- **5 students already have a face enrolled**; the 6th — **`Học Sinh Test (BẠN)`** — has **NO face**. Log in as **`parent.me@seed.vn`**, enroll this child's face, then start operating.

### Tour A students
| # | Student | DOB | Face enrolled? | Parent account |
|---|---------|-----|----------------|----------------|
| 1 | Nguyễn Văn An | 2016-03-15 | ✅ yes | `parent.demo@seed.vn` |
| 2 | Trần Thị Bình | 2016-07-20 | ✅ yes | `parent.demo@seed.vn` |
| 3 | Lê Hoàng Cường | 2016-11-05 | ✅ yes | `parent.demo@seed.vn` |
| 4 | Phạm Thu Dung | 2016-01-12 | ✅ yes | `parent.demo@seed.vn` |
| 5 | Võ Minh Đức | 2016-09-30 | ✅ yes | `parent.demo@seed.vn` |
| 6 | Học Sinh Test (BẠN) | 2016-01-01 | ❌ NO — enroll this (you) | `parent.me@seed.vn` |

## Tour B — IN_PROGRESS, near the end (final operation / dropoff)

- `operation_plans.status = IN_PROGRESS`; 6 students (all faces enrolled), guide **guide2**.
- **PICKUP attendance session already CLOSED** (all present) — the tour is at the **final DROPOFF / closing** stage.

## Notes / caveats
- Schema follows the unified `user_profiles` table (old per-role `*_profiles` tables were dropped) — the previous `seed_test_accounts.sql` is outdated.
- Roster PII is stored as readable plaintext in the `*_encrypted` columns; the app's `AesStringConverter` returns non-base64 values as-is, so no encryption step is needed for this example.
- Pre-enrolled face vectors are placeholders (uniform 512-d), enough to exist as "enrolled"; real matching only works for the face you enroll live.
- Run: `psql <conn> -f seed_data.sql` (or paste into your SQL client). Idempotent via `ON CONFLICT (id) DO NOTHING`.