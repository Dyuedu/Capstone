# Face Ops Mock Test Data

Seed script: `scripts/seed-face-ops-mock.sql`

Local database init: `scripts/postgres-init/`

Docker Compose uses the local Postgres service `postgres` and database `ventourkids`.

## Login accounts

All accounts use password: `Password@123`

| Role | Email |
| --- | --- |
| Admin | `mock.admin@ventour.test` |
| Teacher | `mock.teacher@ventour.test` |
| Tour Guide | `mock.guide@ventour.test` |
| Parent | `mock.parent@ventour.test` |
| Parent | `unichim1@gmail.com` |
| School Representative | `mock.schoolrep@ventour.test` |

## Core IDs

| Item | Value |
| --- | --- |
| School ID | `00000000-0000-4000-8000-00000000f001` |
| School code | `MOCK-SCHOOL` |
| Class ID | `00000000-0000-4000-8000-00000000c001` |
| Class name | `MOCK-3A` |
| Tour / Operation Plan ID | `00000000-0000-4000-8000-00000000b001` |
| Booking ID | `00000000-0000-4000-8000-00000000b001` |
| Pending link Operation Plan ID | `00000000-0000-4000-8000-00000000b002` |
| Pending link Booking ID | `00000000-0000-4000-8000-00000000b002` |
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

The mock parent and `unichim1@gmail.com` are already linked to `MOCK-STU-001`, so Parent Portal APIs can be tested immediately with:

`00000000-0000-4000-8000-000000001001`

`unichim1@gmail.com` is also directly linked in DB to `MOCK-STU-002`, so the parent dashboard should show two linked students:

- `MOCK-STU-001`: Nguyen Van An
- `MOCK-STU-002`: Tran Thi Binh

Reusing either seeded student with `unichim1@gmail.com` should return conflict.

`unichim1@gmail.com` also has one pending activity for testing the parent trip-link flow:

- Activity: `Mock Zoo Science Activity`
- Operation Plan ID: `00000000-0000-4000-8000-00000000b002`
- Pending roster student ID: `00000000-0000-4000-8000-000000003011`
- Student fallback: `Le Minh Chau`, DOB `2018-03-13`
- Leave identity number empty and use the fallback fields above.

Running the seed script again resets this pending activity back to unlinked.

## Mock face embeddings

Each mock student has a 512-dim one-hot embedding. Student number `N` has value `1.0` at position `N`, all other positions are `0.0`.

## Multi-angle face enrollment

Dashboard path: `http://localhost:18080/dashboard`

Parent users can select a linked child and use `Đăng ký khuôn mặt` to auto-capture five poses. If the selected child already has an active Face ID, the dashboard button changes to `Cập nhật khuôn mặt`.

The dialog supports both camera and file upload:

- Auto-capture all five poses.
- Capture or recapture one pose at a time.
- Upload 1-5 existing images from disk; uploaded files fill the pose slots from left to right.

- `center`: face forward
- `right`: turn face right
- `left`: turn face left
- `up`: look slightly up
- `down`: look slightly down

The web client sends 1-5 images as multipart fields `center`, `right`, `left`, `up`, and `down`; every image field is optional, but at least one must be present.

- First-time registration: `POST /api/v1/face/enrollments/multi-angle`
- Existing Face ID update: `POST /api/v1/face/enrollments/multi-angle/update`

Backend behavior:

- Stores all submitted source images in S3 and records their `document_metadata` rows.
- Stores each pose link in `face_enrollment_capture`.
- Calls InsightFace `/embed` for each pose.
- Averages and L2-normalizes the five embeddings into one primary vector in `face_embedding`.
- On update, revokes the previous active primary embedding before saving the new one, so future attendance and media matching use the latest vector.
- Updates `booking_roster_students.profile_image_url` and `profile_image_document_metadata_id` from the center capture.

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

- `Tour ID / Operation Plan ID`: `00000000-0000-4000-8000-00000000b001`
- `Checkpoint ID`: `00000000-0000-4000-8000-00000000c901`
- `Group/Class IDs CSV`: `00000000-0000-4000-8000-00000000c001`

Search:

- Student search name: `Nguyen`
- Media search name: `Nguyen`
