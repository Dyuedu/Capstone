# Face Ops Mock Test Data

Seed script: `scripts/seed-face-ops-mock.sql`

## Login accounts

All accounts use password: `Password@123`

| Role | Email |
| --- | --- |
| Admin | `mock.admin@ventour.test` |
| Teacher | `mock.teacher@ventour.test` |
| Tour Guide | `mock.guide@ventour.test` |
| Parent | `mock.parent@ventour.test` |
| School Representative | `mock.schoolrep@ventour.test` |

## Core IDs

| Item | Value |
| --- | --- |
| School ID | `00000000-0000-4000-8000-00000000f001` |
| School code | `MOCK-SCHOOL` |
| Class ID | `00000000-0000-4000-8000-00000000c001` |
| Class name | `MOCK-3A` |
| Tour/Booking ID | `00000000-0000-4000-8000-00000000b001` |
| Checkpoint ID | `00000000-0000-4000-8000-00000000c901` |
| Mock media ID | `00000000-0000-4000-8000-00000000d201` |

## Students

| Student code | Student ID | Full name | DOB |
| --- | --- | --- | --- |
| `MOCK-STU-001` | `00000000-0000-4000-8000-000000001001` | Nguyen Van An | `2018-01-11` |
| `MOCK-STU-002` | `00000000-0000-4000-8000-000000001002` | Tran Thi Binh | `2018-02-12` |
| `MOCK-STU-003` | `00000000-0000-4000-8000-000000001003` | Le Minh Chau | `2018-03-13` |
| `MOCK-STU-004` | `00000000-0000-4000-8000-000000001004` | Pham Gia Dung | `2018-04-14` |
| `MOCK-STU-005` | `00000000-0000-4000-8000-000000001005` | Hoang Bao Han | `2018-05-15` |
| `MOCK-STU-006` | `00000000-0000-4000-8000-000000001006` | Do Quang Huy | `2018-06-16` |
| `MOCK-STU-007` | `00000000-0000-4000-8000-000000001007` | Bui Ngoc Linh | `2018-07-17` |
| `MOCK-STU-008` | `00000000-0000-4000-8000-000000001008` | Dang Tuan Minh | `2018-08-18` |
| `MOCK-STU-009` | `00000000-0000-4000-8000-000000001009` | Vu Ha My | `2018-09-19` |
| `MOCK-STU-010` | `00000000-0000-4000-8000-000000001010` | Phan Duc Nam | `2018-10-20` |

## Parent link notes

The mock parent is already linked to `MOCK-STU-001`, so Parent Portal APIs can be tested immediately with:

`00000000-0000-4000-8000-000000001001`

Use `MOCK-STU-002` or higher to test new link success. Reusing `MOCK-STU-001` with the mock parent should return conflict.

## Mock face embeddings

Each mock student has a 512-dim one-hot embedding. Student number `N` has value `1.0` at position `N`, all other positions are `0.0`.

PowerShell helper to generate a pasteable JSON array:

```powershell
$n = 3
@(for ($i = 1; $i -le 512; $i++) { if ($i -eq $n) { 1.0 } else { 0.0 } }) | ConvertTo-Json -Compress
```

Use the output in `/face-ops` fields:

- `Capture > Embedding JSON array`
- `Link Child by Face Scan > Scan embedding JSON array`
- `Face Search > POST /api/v1/face/search` if testing through API

## Quick flow values

Start attendance session:

- `Tour ID / Booking ID`: `00000000-0000-4000-8000-00000000b001`
- `Checkpoint ID`: `00000000-0000-4000-8000-00000000c901`
- `Group/Class IDs CSV`: `00000000-0000-4000-8000-00000000c001`

Search:

- Student search name: `Nguyen`
- Media search name: `Nguyen`

