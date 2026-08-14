---
name: Parent SMS Invitation
overview: "Invite SMS 2 track: (A) phụ huynh theo dõi con + TRIP link; (B) GV/PH đi cùng + seed quyền trip-scoped có hạn (livestream, điểm danh theo xe). Manual invite bởi School/Sales/Ops/TM; activate qua deep link + set password."
todos:
  - id: wp0-config
    content: "WP0: Config properties + AppException codes + SecurityConfig permitAll"
    status: completed
  - id: wp1-schema
    content: "WP1: V55 accounts flags + parent_invitations + trip_field_grants + accompanying account link cols usage"
    status: completed
  - id: wp2-sms
    content: "WP2: SmsClient.sendText + GatewaySmsClient + unit tests"
    status: completed
  - id: wp3-authz
    content: "WP3: InvitationAuthorizationService (guardian + accompanying; include SALES_STAFF)"
    status: completed
  - id: wp4a-invite-guardian
    content: "WP4a: Guardian ParentInvitationService (student roster) invite/resend/list"
    status: completed
  - id: wp4b-invite-field
    content: "WP4b: AccompanyingFieldInvitationService — invite TEACHER/ACCOMPANYING_PARENT + seed trip_field_grants"
    status: completed
  - id: wp5-accept
    content: "WP5: Accept token + set-password challenge + login guard (shared both tracks)"
    status: completed
  - id: wp5b-enforce
    content: "WP5b: Enforce grants; attendance join same OPEN session; livestream single publisher per vehicle (reject 2nd LIVE); add attendance_sessions.operation_vehicle_id"
    status: completed
  - id: wp6-web
    content: "WP6: Web invite UI on student roster AND accompanying table"
    status: completed
  - id: wp7-mobile
    content: "WP7: App Links + invite route + set-password; field-role home after activate"
    status: completed
  - id: wp8-landing
    content: "WP8: Web landing /invite/:token fallback"
    status: completed
  - id: wp9-e2e-docs
    content: "WP9: QA script + expiry/revoke job notes"
    status: completed
isProject: false
---

# Roster SMS Invitation — Execution Spec (Agent-ready)

> Mục đích: agent khác **implement đúng từng work package**; agent audit đối chiếu **§20 Audit Checklist**.
>
> **Hai track:** (A) Guardian theo dõi con — `parent_links` TRIP; (B) GV/PH đi cùng — `trip_field_grants` có hạn (livestream + điểm danh theo xe).
>
> **Không** auto-invite sau import. **Không** gửi mật khẩu tạm qua SMS. **Không** cấp permanent `LIVESTREAM_MANAGE` JWT cho chaperone một chuyến.

## 0. Quyết định đã khóa (không hỏi lại khi implement)


| #   | Quyết định                                                                                           | Giá trị                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| --- | ---------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D1  | Trigger                                                                                              | Manual only                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| D2  | Actors được invite                                                                                   | `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`, `TOUR_OPERATOR_STAFF`, `TOUR_MANAGER` (+ `ADMIN` được phép)                                                                                                                                                                                                                                                                                                                                                                                                                           |
| D3  | Link type                                                                                            | `parent_links.link_type = 'TRIP'` only                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| D4  | Auth của phụ huynh mới                                                                               | Tạo account sẵn + `must_change_password=true`; SMS chỉ có invitation link                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| D5  | Sau mở link                                                                                          | Accept token → challenge JWT ngắn → **bắt set password** → full session                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| D6  | Account phụ huynh **đã tự đăng ký** (cùng SĐT roster, đã có mật khẩu / không `must_change_password`) | Chỉ **upsert TRIP link** vào account hiện có. **Không** tạo account mới. **Không** gửi SMS invitation đổi mật khẩu. **Không** ép reset password. Outcome: `LINKED_EXISTING_ACTIVE`. Phụ huynh mở app (đã login) sẽ thấy con trong dashboard.                                                                                                                                                                                                                                                                                  |
| D6b | Account PARENT tồn tại nhưng vẫn `must_change_password=true` (đã invite trước, chưa kích hoạt)       | Không tạo account mới; upsert link; **resend** invitation SMS (token mới) → `RESENT` / `INVITED`                                                                                                                                                                                                                                                                                                                                                                                                                              |
| D6c | SĐT roster **không khớp** account đã đăng ký (email-only / Google / SĐT khác)                        | **Không** gắn nhầm vào account email. Tạo/invite theo **SĐT roster** như phụ huynh mới (account phone riêng). Self-serve OTP link trên app vẫn dùng được nếu sau này parent cập nhật đúng SĐT khớp roster hash.                                                                                                                                                                                                                                                                                                               |
| D6d | Track A: SĐT trùng account staff Ops/Sales/Admin (không phải PARENT)                                 | `FAILED` / `PAR_INVITE_PHONE_CONFLICT`. **Ngoại lệ Track B:** SĐT trùng TEACHER standing thì reuse cho invite GV đi cùng.                                                                                                                                                                                                                                                                                                                                                                                                     |
| D6f | Cùng phụ huynh đã kích hoạt, **chuyến/operation plan sau** cũng có con                               | Chỉ upsert TRIP link plan mới → luôn `LINKED_EXISTING_ACTIVE`. **Không** gửi lại invitation SMS.                                                                                                                                                                                                                                                                                                                                                                                                                              |
| D8  | DB migration style                                                                                   | Repo dùng `ddl-auto: none` + SQL tay trong `[database/sql-reference/](05-Development/ventourkid-api/database/sql-reference/)`. File mới: `V55__roster_invitations_and_field_grants.sql` (một file gộp toàn bộ delta dưới đây).                                                                                                                                                                                                                                                                                                |
| D9  | Invitation TTL                                                                                       | 72 giờ                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| D10 | Set-password challenge TTL                                                                           | 15 phút                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| D11 | Token raw                                                                                            | 32 bytes URL-safe Base64 (không padding); **chỉ lưu SHA-256 hash**                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| D12 | Roster **giáo viên / PH đi cùng** (`booking_roster_accompanying`)                                    | **Trong phạm vi.** Track B: invite SMS + tạo/gắn account + seed **trip_field_grants** có `expires_at` (livestream + điểm danh theo xe). Roles invite: `TEACHER`, `ACCOMPANYING_PARENT` only (không invite `TOUR_GUIDE`/`MEDICAL_STAFF` trong MVP này).                                                                                                                                                                                                                                                                        |
| D13 | Trùng SĐT guardian student + người đi kèm                                                            | Cùng account PARENT nếu đã có; seed thêm trip_field_grants cho accompanying row. Không tạo account thứ hai.                                                                                                                                                                                                                                                                                                                                                                                                                   |
| D14 | Quyền field                                                                                          | **Trip-scoped grants**, không nâng permanent JWT permission của chaperone lên ngang staff dài hạn. Account standing: PARENT (cho PH đi cùng) hoặc TEACHER (cho GV) + profile tương ứng.                                                                                                                                                                                                                                                                                                                                       |
| D15 | Hết hạn quyền field                                                                                  | `expires_at` = end of tour local day + **grace 24h** (điểm danh/livestream field). Job/lazy expire khi plan `COMPLETED`/`CANCELLED`. Grant status → `EXPIRED`.                                                                                                                                                                                                                                                                                                                                                                |
| D16 | Phạm vi xe                                                                                           | Grant gắn `operation_vehicle_id` từ accompanying row nếu đã gán; nếu null lúc invite → grant `vehicle_scope=ALL_PLAN` và **thu hẹp** khi staff gán xe sau (update grant).                                                                                                                                                                                                                                                                                                                                                     |
| D17 | Điểm danh đồng thời GV + PH đi cùng                                                                  | **Cho phép.** Quét mặt bất đồng bộ qua Kafka (`FACE_CHECKED` / outbox); không match / low confidence → thao tác thủ công `MANUAL_OVERRIDE` / `MANUAL_REQUIRED`. Khớp `[attendance_records.method](scripts/public_backup.sql)` và `[AttendanceSessionService](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/service/AttendanceSessionService.java)` + `[FaceVectorService](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/facevector/service/FaceVectorService.java)`. |
| D18 | Livestream đồng thời                                                                                 | **Cả TEACHER và ACCOMPANYING_PARENT đều được seed `LIVESTREAM_PUBLISH`**, nhưng **cùng một xe chỉ 1 người phát tại một thời điểm**. Tôn trọng `uq_livestream_live_per_vehicle`: nếu đã có session `LIVE` trên xe → người thứ hai **không** start/join publish; chỉ `LIVESTREAM_VIEW` (hoặc báo `LIV_ALREADY_LIVE_ON_VEHICLE`). Khi broadcaster dừng (`ENDED`) → người kia mới start được. Hai xe khác nhau → hai LIVE độc lập — OK. **Không** dùng co-publisher.                                                              |


## 0.1 Phụ huynh đã tự đăng ký — xử lý chi tiết (đọc bắt buộc)

Matching khóa: **số điện thoại roster đã normalize E.164** ↔ `accounts.phone_number`.

```mermaid
flowchart TD
  start[Staff bấm Mời phụ huynh] --> phone{Roster có parentPhone?}
  phone -->|Không| skip[SKIPPED_NO_PHONE]
  phone -->|Có| findAcc{Tìm account theo phone?}
  findAcc -->|Không| createNew[Tạo PARENT + mustChangePassword + SMS invite]
  findAcc -->|Có staff role| conflict[FAILED PHONE_CONFLICT]
  findAcc -->|Có PARENT| activated{must_change_password == false?}
  activated -->|Có đã tự đăng ký/đã kích hoạt| linkOnly[Upsert TRIP link - không SMS]
  activated -->|Chưa kích hoạt| resend[Upsert link + SMS invite mới]
  linkOnly --> outA[LINKED_EXISTING_ACTIVE]
  resend --> outB[RESENT]
  createNew --> outC[INVITED]
```



### Đã tự đăng ký / đã kích hoạt — chuyến đi **sau** cũng có con

- Mỗi chuyến = `operation_plan_id` khác → cần **TRIP link mới** (cùng account, `roster_student_id` của roster chuyến mới).
- Vì account đã `must_change_password=false` → luôn đi nhánh **D6 / `LINKED_EXISTING_ACTIVE`**:
  - Upsert `parent_links` TRIP cho plan mới
  - **Không** tạo invitation mới
  - **Không** gửi lại SMS kích hoạt / set-password
- Staff bấm “Mời phụ huynh” trên roster chuyến sau vẫn được (để gắn link hàng loạt), nhưng UI phải hiện **"Đã liên kết (TK có sẵn)"**, không bảo là đã gửi SMS.
- Nút **Gửi lại** trên account đã kích hoạt → `PAR_INVITE_NOT_PENDING` / outcome không resend (chỉ áp dụng account chưa activate).

Tóm tắt vòng đời:

```text
Chuyến 1, PH chưa có TK  → INVITED (SMS kích hoạt) → PH set password
Chuyến 1, PH đã có TK     → LINKED_EXISTING_ACTIVE (không SMS)
Chuyến 2+, cùng PH đã kích hoạt → LINKED_EXISTING_ACTIVE (không SMS invite)
Chuyến 2+, PH chưa kích hoạt invite cũ → RESENT (SMS invite mới cho plan mới / token mới)
```

### Đã tự đăng ký bằng đúng SĐT trong roster

- Staff invite **không** đụng mật khẩu / session của họ.
- Hệ thống chỉ tạo (hoặc kích hoạt lại) `parent_links` TRIP cho các học sinh được chọn.
- UI staff hiện outcome **"Đã liên kết (TK có sẵn)"**.
- Phụ huynh **không cần** bấm link SMS; lần mở app tiếp theo (hoặc pull-to-refresh dashboard) thấy học sinh.
- Self-serve OTP trip-link cũ: nếu đã có ACTIVE TRIP link rồi thì OTP flow coi như đã linked (hành vi hiện tại).

### Đã tự đăng ký bằng email / Google (không có phone, hoặc phone khác roster)

- Invite theo roster **không** merge vào account email/Google (tránh chiếm tài khoản).
- Hệ thống tạo account PARENT theo **phone roster** (nếu chưa có) và gửi SMS kích hoạt như phụ huynh mới.
- Hệ quả chấp nhận được ở MVP: một người có thể có **2 account** (email + phone) cho đến khi có luồng link-account sau này — **out of scope**.
- Staff nên ưu tiên SĐT roster khớp SĐT phụ huynh dùng app.

### Đã tự đăng ký + đã tự OTP-link con trước đó

- Invite lại cùng student/plan: upsert idempotent → vẫn `LINKED_EXISTING_ACTIVE` (hoặc no-op link), không SMS.

### Thông báo SMS cho phụ huynh đã active? (D6e — mặc định)

- **Mặc định MVP: không gửi SMS** khi `LINKED_EXISTING_ACTIVE` (tránh spam / hiểu nhầm “đổi mật khẩu”).
- Nếu product muốn thông báo “Nhà trường đã liên kết chuyến X”: thêm outcome `NOTIFIED_EXISTING` + template SMS riêng **không** chứa invite token — chỉ bật khi chốt D6e = on. Hiện **D6e = off**.

### UI staff cần hiển thị rõ


| Outcome                  | Label UI gợi ý                          |
| ------------------------ | --------------------------------------- |
| `INVITED`                | Đã gửi SMS kích hoạt                    |
| `RESENT`                 | Đã gửi lại SMS kích hoạt                |
| `LINKED_EXISTING_ACTIVE` | Đã liên kết — phụ huynh đã có tài khoản |
| `SKIPPED_NO_PHONE`       | Thiếu SĐT roster                        |
| `FAILED`                 | Lỗi (xem chi tiết)                      |


## 0.2 Giáo viên & phụ huynh đi cùng — Track B (trong phạm vi)

Hai track invite **cùng** infrastructure SMS/activate, khác payload quyền:


| Track           | Nguồn roster                                                      | Sau activate                                                  |
| --------------- | ----------------------------------------------------------------- | ------------------------------------------------------------- |
| A — Guardian    | `booking_roster_students`                                         | `parent_links` TRIP (theo dõi con)                            |
| B — Field adult | `booking_roster_accompanying` (`TEACHER` / `ACCOMPANYING_PARENT`) | `trip_field_grants` + link `account_id` trên accompanying row |


### Capability matrix (seed khi invite Track B)


| Capability code      | TEACHER | ACCOMPANYING_PARENT | Scope                | Ghi chú enforce                                                                                                                                           |
| -------------------- | ------- | ------------------- | -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `LIVESTREAM_VIEW`    | Yes     | Yes                 | Xe đã gán / ALL_PLAN | Mở rộng `[LivestreamAccessService](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/livestream/service/LivestreamAccessService.java)` |
| `LIVESTREAM_PUBLISH` | Yes     | Yes                 | Xe đã gán            | Start nếu chưa LIVE trên xe. Nếu đã LIVE bởi người khác → reject (D18), không co-publisher                                                                |
| `ATTENDANCE_OPERATE` | Yes     | Yes                 | Xe đã gán / ALL_PLAN | Start hoặc join OPEN session theo xe+checkpoint (D17). Face async Kafka; manual fallback                                                                  |
| `MEDIA_UPLOAD`       | Yes     | Yes                 | Plan                 | Media upload gate + active grant                                                                                                                          |


**Không seed** permanent `LIVESTREAM_MANAGE` vào role JWT cho chaperone một chuyến.

### Đồng thời điểm danh & livestream — theo `[scripts/public_backup.sql](scripts/public_backup.sql)`

#### Điểm danh (D17)

Schema hiện có:

- `attendance_sessions`: `FACE | MANUAL | MIXED`; `OPEN | CLOSED | CANCELLED`; `started_by`.
- `attendance_records.method`: `FACE_RECOGNITION | LOW_CONFIDENCE | NOT_MATCHED | MANUAL_REQUIRED | MANUAL_OVERRIDE | OFFLINE_SYNC`.
- Runtime đã publish Kafka `ATTENDANCE_SESSION_*`, `FACE_CHECKED`, `RECORD_OVERRIDDEN`.

Quy tắc khóa:

1. Thêm `attendance_sessions.operation_vehicle_id` (V55/V56) — session hiện chưa có cột xe.
2. Unique partial: 1 `OPEN` / `(tour_id, operation_checkpoint_id, operation_vehicle_id)`.
3. Operator thứ hai cùng xe+checkpoint → **join** session OPEN (không tạo session mới).
4. Face: API → `FaceVectorService` → Kafka `FACE_CHECKED` bất đồng bộ → cập nhật record.
5. Không quét được / low confidence → UI `MANUAL_OVERRIDE` (API đã có).
6. Session type khuyến nghị `MIXED`.
7. Roster session = `operation_vehicle_rosters` active của xe.

#### Livestream (D18)

Schema hiện có:

- `livestream_sessions.guide_id` = broadcaster account (reuse cho GV/PH đi cùng).
- Unique: `uq_livestream_live_per_vehicle (tour_id, operation_vehicle_id) WHERE status=LIVE`.

Quy tắc khóa:

1. Không drop unique index; **không** co-publisher.
2. Chưa LIVE trên xe → tạo session; `guide_id = actor` (người start đầu tiên).
3. Đã LIVE cùng xe (dù cùng checkpoint) → người thứ hai **không được publish**; API trả lỗi rõ (vd. `LIV_ALREADY_LIVE_ON_VEHICLE`) + có thể vẫn `LIVESTREAM_VIEW`.
4. Broadcaster `stop` → status `ENDED` → slot xe trống → người kia start được.
5. Hai xe khác nhau → hai session LIVE độc lập — OK.
6. Viewer PH theo dõi con vẫn qua `parent_links` + audience scope.

### Account standing khi invite Track B

- `TEACHER` accompanying → account role `TEACHER` + `TeacherProfile` (nếu chưa có). `must_change_password` nếu account mới.
- `ACCOMPANYING_PARENT` → account role `PARENT` + `ParentProfile` (không tạo AccountRole mới tên ACCOMPANYING_PARENT). Quyền đi cùng = grants, không phải role IAM mới.
- Nếu phone đã là PARENT (guardian Track A): `LINKED_EXISTING` / reuse account; chỉ thêm grants + set `booking_roster_accompanying.account_id`.
- Nếu phone đã là TEACHER standing: reuse; seed grants; `account_provision_status=LINKED_EXISTING`.
- Conflict phone là Ops/Sales/Admin staff → `PHONE_CONFLICT`.

### Bảng mới `trip_field_grants` (V55 cùng file hoặc V56)

```sql
CREATE TABLE IF NOT EXISTS trip_field_grants (
  id uuid PRIMARY KEY,
  account_id uuid NOT NULL REFERENCES accounts(id),
  operation_plan_id uuid NOT NULL REFERENCES operation_plans(id),
  accompanying_id uuid NOT NULL REFERENCES booking_roster_accompanying(id),
  participant_role varchar(40) NOT NULL,
  operation_vehicle_id uuid NULL REFERENCES operation_vehicles(id),
  vehicle_scope varchar(20) NOT NULL, -- ASSIGNED_VEHICLE | ALL_PLAN
  capabilities jsonb NOT NULL,        -- ["LIVESTREAM_VIEW","LIVESTREAM_PUBLISH","ATTENDANCE_OPERATE","MEDIA_UPLOAD"]
  status varchar(20) NOT NULL,        -- ACTIVE | EXPIRED | REVOKED
  starts_at timestamptz NOT NULL DEFAULT now(),
  expires_at timestamptz NOT NULL,
  invitation_id uuid NULL REFERENCES parent_invitations(id),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT trip_field_grants_status_chk CHECK (status IN ('ACTIVE','EXPIRED','REVOKED')),
  CONSTRAINT trip_field_grants_scope_chk CHECK (vehicle_scope IN ('ASSIGNED_VEHICLE','ALL_PLAN'))
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_trip_field_grants_active_accompanying
  ON trip_field_grants (accompanying_id)
  WHERE status = 'ACTIVE';

CREATE INDEX IF NOT EXISTS idx_trip_field_grants_account_plan
  ON trip_field_grants (account_id, operation_plan_id, status);
```

Cập nhật accompanying khi provision:

- `account_id`, `user_profile_id` set
- `account_provision_status` → `PROVISIONED` | `LINKED_EXISTING`

### API Track B

- `POST /api/v1/operation-plans/{operationPlanId}/field-invitations`
  - body: `{ accompanyingIds: UUID[] }`
  - cùng actor roles như Track A
- `POST .../field-invitations/resend`
- `GET .../field-invitations`

SMS template riêng: “Kich hoat tai khoan di doan VentourKids…” — cùng deep link `/invite/{token}`; invitation record thêm `invite_kind = GUARDIAN | FIELD_ADULT`.

### Enforce (WP5b — bắt buộc, không chỉ seed)

1. `TripFieldGrantService.hasActive(accountId, planId, capability, vehicleId?)`
2. Livestream watch/start: accept grant path
3. Attendance start/capture: require grant + limit students to vehicle roster
4. Lazy expire: if `expires_at < now` treat as expired
5. On plan COMPLETED/CANCELLED: revoke/expire all grants for plan

### UI

- `[AccompanyingTable.jsx](05-Development/ventourkid-web/src/features/roster/components/AccompanyingTable.jsx)`: nút **Mời / Gửi lại** cho row `TEACHER` / `ACCOMPANYING_PARENT`
- Badge: Chưa mời | Chờ kích hoạt | Đã kích hoạt | Quyền hết hạn
- Student roster Track A giữ nguyên nút riêng

```mermaid
flowchart LR
  subgraph trackA [Track A Guardian]
    S[Student roster] --> PL[parent_links TRIP]
  end
  subgraph trackB [Track B Field]
    A[Accompanying TEACHER or PH] --> G[trip_field_grants]
    G --> L[Livestream vehicle]
    G --> Att[Attendance vehicle]
  end
  SMS[SMS invite + set password] --> trackA
  SMS --> trackB
```



## 0.3 Database delta vs `[scripts/public_backup.sql](scripts/public_backup.sql)`

### Đã có sẵn — **không** cần tạo mới


| Object                                                                                                                | Dùng cho                               |
| --------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| `booking_roster_accompanying` (+ `account_id`, `user_profile_id`, `operation_vehicle_id`, `account_provision_status`) | Track B roster; chỉ **ghi** khi invite |
| `parent_links` (`TRIP`, `expires_at`, `roster_accompanying_id`)                                                       | Track A guardian; optional link kèm    |
| `attendance_sessions` / `attendance_records` (+ method enums FACE/MANUAL_*)                                           | Điểm danh đồng thời + manual           |
| `livestream_sessions` + `uq_livestream_live_per_vehicle`                                                              | 1 LIVE / xe                            |
| `operation_vehicles`, `operation_vehicle_rosters`                                                                     | Scope điểm danh/live theo xe           |
| `accounts.phone_number` unique                                                                                        | Match invite theo SĐT                  |


### Cần cập nhật / thêm (bắt buộc)

**1. `accounts` — 2 cột**

```sql
ALTER TABLE accounts
  ADD COLUMN IF NOT EXISTS must_change_password boolean NOT NULL DEFAULT false,
  ADD COLUMN IF NOT EXISTS invitation_activated_at timestamptz NULL;
```

**2. Bảng mới `parent_invitations`**  
Token hash, TTL, PENDING/ACCEPTED/…, `invite_kind` ∈ `GUARDIAN | FIELD_ADULT`.  
**Không** tạo bảng join `parent_invitation_roster_students` — học sinh suy từ `parent_links`; field adult từ `trip_field_grants.invitation_id`.

**3. Bảng mới `trip_field_grants`**  
Quyền trip-scoped có `expires_at` + `capabilities` jsonb cho GV/PH đi cùng.

**4. `attendance_sessions` — cột xe + unique OPEN**

```sql
ALTER TABLE attendance_sessions
  ADD COLUMN IF NOT EXISTS operation_vehicle_id uuid
    REFERENCES operation_vehicles(id);

CREATE UNIQUE INDEX IF NOT EXISTS uq_attendance_open_per_vehicle_checkpoint
  ON attendance_sessions (tour_id, operation_checkpoint_id, operation_vehicle_id)
  WHERE status = 'OPEN' AND operation_vehicle_id IS NOT NULL;
```

(Cho phép join cùng session khi 2 người điểm danh cùng xe+checkpoint.)

### Không đụng

- Không đổi / drop `uq_livestream_live_per_vehicle`
- Không đổi enum method điểm danh / status livestream
- Không tạo AccountRole `ACCOMPANYING_PARENT` mới

## 1. Context hiện có (bắt buộc đọc trước khi code)

### Backend

- Auth đăng ký/login phone: `[AuthService.java](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/service/AuthService.java)`
- Account entity: `[Account.java](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/entity/Account.java)` — **chưa** có `mustChangePassword`
- Parent profile: `[ParentProfile.java](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/entity/ParentProfile.java)` (`user_profiles`, `role_type=PARENT`)
- TRIP link upsert mẫu: `[ParentTripLinkService.verifyOtp](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/parent/service/ParentTripLinkService.java)` (~L221–257)
- Parent list children: `[ParentChildService.getLinkedChildren](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/parent/service/ParentChildService.java)` — chỉ `TRIP` + `ACTIVE`
- Max parents/student: `MAX_ACTIVE_PARENTS_PER_STUDENT = 4` trong `ParentChildService`
- SMS hiện chỉ OTP: `[SmsClient](05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/sms/SmsClient.java)`, `[GatewaySmsClient](05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/sms/GatewaySmsClient.java)`
- Roster auth **không** gồm `SALES_STAFF`: `[RosterAuthorizationService](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/roster/service/RosterAuthorizationService.java)` — **invite auth phải riêng**, có Sales
- Security permitAll auth routes: `[SecurityConfig.java](05-Development/ventourkid-api/src/main/java/com/ventourkids/config/security/SecurityConfig.java)` ~L66–78
- JWT: `[JwtTokenProvider](05-Development/ventourkid-api/src/main/java/com/ventourkids/security/jwt/JwtTokenProvider.java)` — hiện chỉ `generateAccessToken`; cần thêm method challenge
- Password rules: `[PasswordValidator](05-Development/ventourkid-api/src/main/java/com/ventourkids/common/validation/PasswordValidator.java)` — ≥8, letter, number, special
- Phone normalize: `PhoneNumberValidator.requireE164`

### Web

- Roster UI: `[RosterTable.jsx](05-Development/ventourkid-web/src/features/roster/components/RosterTable.jsx)`
- Parent dashboard children API: `[parentDashboardApi.js](05-Development/ventourkid-web/src/features/dashboard/api/parentDashboardApi.js)`

### Mobile

- Router/guards: `[lib/app/router.dart](05-Development/ventourkid-mobile/lib/app/router.dart)` — chưa có deep link; auth routes: `/login`, `/register-parent`, `/forgot-password`, `/verify-otp`
- Android manifest chưa có App Links intent-filter: `[android/app/src/main/AndroidManifest.xml](05-Development/ventourkid-mobile/android/app/src/main/AndroidManifest.xml)`

## 2. Luồng end-to-end

```mermaid
sequenceDiagram
  participant Staff as StaffWeb
  participant Api as Api
  participant Db as Postgres
  participant Sms as SmsGateway
  participant Parent as ParentPhone
  participant App as MobileApp

  Staff->>Api: POST /operation-plans/{id}/parent-invitations
  Api->>Api: authorize actor for plan
  loop each rosterStudentId
    Api->>Db: load roster student + decrypt phone
    Api->>Db: upsert Account PARENT + ParentProfile
    Api->>Db: upsert parent_links TRIP ACTIVE
  end
  Api->>Db: revoke old PENDING invite; insert new token_hash
  Api->>Sms: sendText invitation URL
  Sms->>Parent: SMS
  Parent->>App: open https://host/invite/{token}
  App->>Api: POST /auth/invitations/accept
  Api-->>App: challengeToken + maskedPhone
  App->>Api: POST /auth/invitations/set-password
  Api->>Db: password + must_change_password=false + invitation ACCEPTED
  Api-->>App: accessToken + refreshToken
  App->>App: Parent dashboard
```



## 3. Data model

### 3.1 Alter `accounts`

File: `05-Development/ventourkid-api/database/sql-reference/V55__parent_invitations.sql`

```sql
ALTER TABLE accounts
  ADD COLUMN IF NOT EXISTS must_change_password boolean NOT NULL DEFAULT false,
  ADD COLUMN IF NOT EXISTS invitation_activated_at timestamptz NULL;

COMMENT ON COLUMN accounts.must_change_password IS
  'True for provisioned parent accounts that must activate via invitation before normal login';
```

Entity updates in `Account.java`:

- `private boolean mustChangePassword;`
- `private Instant invitationActivatedAt;`
- getters/setters; default `false` in field init / `@PrePersist` if null.

### 3.2 Table `parent_invitations`

```sql
CREATE TABLE IF NOT EXISTS parent_invitations (
  id uuid PRIMARY KEY,
  account_id uuid NOT NULL REFERENCES accounts(id),
  parent_profile_id uuid NOT NULL REFERENCES user_profiles(id),
  operation_plan_id uuid NOT NULL REFERENCES operation_plans(id),
  token_hash varchar(128) NOT NULL,
  status varchar(32) NOT NULL,
  expires_at timestamptz NOT NULL,
  used_at timestamptz NULL,
  revoked_at timestamptz NULL,
  invited_by_account_id uuid NOT NULL REFERENCES accounts(id),
  last_sent_at timestamptz NOT NULL,
  send_count int NOT NULL DEFAULT 1,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT parent_invitations_status_chk
    CHECK (status IN ('PENDING', 'ACCEPTED', 'EXPIRED', 'REVOKED'))
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_parent_invitations_token_hash
  ON parent_invitations (token_hash);

-- At most one PENDING invitation per account+plan
CREATE UNIQUE INDEX IF NOT EXISTS uq_parent_invitations_pending_account_plan
  ON parent_invitations (account_id, operation_plan_id)
  WHERE status = 'PENDING';

CREATE INDEX IF NOT EXISTS idx_parent_invitations_plan
  ON parent_invitations (operation_plan_id, status);

CREATE INDEX IF NOT EXISTS idx_parent_invitations_account
  ON parent_invitations (account_id, status);
```

### 3.3 Không dùng join table audit invitation↔students

**Quyết định:** **không** tạo `parent_invitation_roster_students`.  
Suy danh sách đã invite từ:
- Track A: `parent_links` (`TRIP`, `parent_profile_id`, `operation_plan_id`)
- Track B: `trip_field_grants.invitation_id` + `accompanying_id`

### 3.4 `parent_links` behavior

- Upsert `link_type='TRIP'`, `status='ACTIVE'`, set `expires_at` theo tour date giống `ParentTripLinkService.expiresAt(...)`.
- Không tạo status mới. Link ACTIVE trước khi parent activate — khi login xong, `getLinkedChildren` hiện ngay.

## 4. Config

Thêm vào `application.yml` (và profile local nếu có):

```yaml
app:
  parent-invitation:
    ttl-hours: 72
    challenge-ttl-seconds: 900
    token-bytes: 32
    max-roster-ids-per-request: 100
    resend-cooldown-seconds: 60
    public-base-url: ${PARENT_INVITE_PUBLIC_BASE_URL:https://app.ventourkids.local}
    sms-template: "VentourKids: Mo link de kich hoat tai khoan phu huynh (het han 72h): {url}"
```

Properties class: `com.ventourkids.features.parent.config.ParentInvitationProperties` (`@ConfigurationProperties(prefix = "app.parent-invitation")`).

## 5. Error codes (AppException)


| Code                             | HTTP | Khi nào                                            |
| -------------------------------- | ---- | -------------------------------------------------- |
| `PAR_INVITE_FORBIDDEN`           | 403  | Actor không đủ quyền / không thuộc scope plan      |
| `PAR_INVITE_PLAN_NOT_FOUND`      | 404  | operation plan không tồn tại                       |
| `PAR_INVITE_ROSTER_NOT_IN_PLAN`  | 422  | rosterStudentId không thuộc plan                   |
| `PAR_INVITE_EMPTY`               | 400  | rosterStudentIds rỗng                              |
| `PAR_INVITE_TOO_MANY`            | 400  | vượt max batch                                     |
| `PAR_INVITE_PARENT_CAP`          | 422  | vượt max parents/student                           |
| `PAR_INVITE_PHONE_MISSING`       | —    | per-item `SKIPPED_NO_PHONE` (không throw cả batch) |
| `PAR_INVITE_RESEND_COOLDOWN`     | 429  | resend quá sớm                                     |
| `PAR_INVITE_NOT_PENDING`         | 409  | resend khi không còn PENDING / đã activate         |
| `AUTH_INVITE_INVALID`            | 400  | token sai/không tồn tại                            |
| `AUTH_INVITE_EXPIRED`            | 400  | hết hạn                                            |
| `AUTH_INVITE_USED`               | 409  | đã dùng                                            |
| `AUTH_INVITE_REVOKED`            | 409  | bị revoke                                          |
| `AUTH_INVITE_CHALLENGE_INVALID`  | 401  | challenge JWT invalid/expired/wrong scope          |
| `AUTH_MUST_ACTIVATE_INVITATION`  | 403  | login thường khi `must_change_password=true`       |
| `AUTH_PASSWORD_CONFIRM_MISMATCH` | 400  | reuse existing                                     |


## 6. API contracts (chi tiết)

### 6.1 Staff — Invite

`POST /api/v1/operation-plans/{operationPlanId}/parent-invitations`

**Auth:** Bearer JWT; roles: `ADMIN`, `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`, `TOUR_OPERATOR_STAFF`, `TOUR_MANAGER`

**Request**

```json
{
  "rosterStudentIds": ["uuid", "uuid"]
}
```

**Response `200`**

```json
{
  "success": true,
  "message": "Parent invitations processed",
  "data": {
    "operationPlanId": "uuid",
    "results": [
      {
        "rosterStudentId": "uuid",
        "studentDisplayName": "Nguyen Van A",
        "parentPhoneMasked": "****4567",
        "accountId": "uuid-or-null",
        "invitationId": "uuid-or-null",
        "outcome": "INVITED"
      }
    ],
    "summary": {
      "invited": 1,
      "resent": 0,
      "linkedExistingActive": 0,
      "skippedNoPhone": 0,
      "failed": 0
    }
  }
}
```

**Outcome enum:** `INVITED | RESENT | LINKED_EXISTING_ACTIVE | SKIPPED_NO_PHONE | FAILED`

**FAILED** kèm `errorCode` + `errorMessage` trong item (không fail cả request trừ lỗi auth/plan).

### 6.2 Staff — Resend

`POST /api/v1/operation-plans/{operationPlanId}/parent-invitations/resend`

Cùng body. Chỉ xử lý account còn `must_change_password=true` hoặc invitation `PENDING`. Revoke token cũ, tạo token mới, gửi SMS, `send_count++`. Cooldown `resend-cooldown-seconds` theo account+plan.

### 6.3 Staff — List status

`GET /api/v1/operation-plans/{operationPlanId}/parent-invitations?rosterStudentIds=...` (optional filter)

Response per roster student: invitation status, lastSentAt, expiresAt, accountActivated (`invitation_activated_at != null` hoặc `must_change_password=false` với parent đã có password usable).

### 6.4 Public — Accept

`POST /api/v1/auth/invitations/accept`

**SecurityConfig:** `permitAll`

```json
{ "token": "raw-url-token" }
```

**Response**

```json
{
  "data": {
    "challengeToken": "jwt...",
    "expiresInSeconds": 900,
    "phoneNumberMasked": "****4567",
    "fullName": "Phu huynh" 
  }
}
```

Accept **không** đánh dấu invitation used; chỉ validate PENDING + not expired. Mark used chỉ khi set-password thành công.

Nếu expired: update status `EXPIRED` (lazy) rồi trả `AUTH_INVITE_EXPIRED`.

### 6.5 Public — Set password

`POST /api/v1/auth/invitations/set-password`

**SecurityConfig:** `permitAll` (auth bằng challenge claim, không Bearer account session)

```json
{
  "challengeToken": "jwt...",
  "newPassword": "...",
  "confirmPassword": "..."
}
```

**Response:** cùng shape `AuthTokensResponse` như login (set cookies giống `AuthController.login`).

Side effects:

1. Validate challenge: signature OK, claim `typ=INVITE_SET_PASSWORD`, `invId` matches PENDING invitation, not expired
2. `PasswordValidator.validate`
3. `account.passwordHash = encode(newPassword)`
4. `mustChangePassword=false`, `invitationActivatedAt=now`
5. invitation `status=ACCEPTED`, `used_at=now`
6. `refreshTokenService.revokeAll(account)`
7. Issue access + refresh
8. `ensureParentProfile` if missing (should already exist)

### 6.6 Login guard

Trong `AuthService.login` sau password match + ACTIVE check:

```java
if (account.isMustChangePassword()) {
  throw new AppException("AUTH_MUST_ACTIVATE_INVITATION",
      "Account must be activated via invitation link", HttpStatus.FORBIDDEN);
}
```

Google login: nếu trùng phone-only invited account — **không** auto-merge trong MVP; giữ nguyên conflict hiện tại theo email provider.

## 7. Authorization matrix (staff invite)

Implement `ParentInvitationAuthorizationService`:


| Role                    | Điều kiện                                                                                                                                       |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `ADMIN`                 | Always                                                                                                                                          |
| `TOUR_MANAGER`          | Always (cross-school)                                                                                                                           |
| `TOUR_OPERATOR_STAFF`   | Always (cross-school) — khớp roster import CROSS_SCHOOL                                                                                         |
| `SALES_STAFF`           | Always for MVP **hoặc** booking.assignedSalesStaff = actor nếu field tồn tại; nếu không có assignment field → allow authenticated Sales như Ops |
| `SCHOOL_REPRESENTATIVE` | `school.id == booking.schoolId` via `SchoolRepresentativeProfileRepository`                                                                     |


Resolve `operationPlanId` → `operation_plans` → `booking_id` → `bookings`.

**Không** reuse nguyên `RosterAuthorizationService` vì thiếu Sales; có thể composition gọi shared school-check helper.

Controller annotation:

```java
@PreAuthorize("hasAnyRole('ADMIN','SCHOOL_REPRESENTATIVE','SALES_STAFF','TOUR_OPERATOR_STAFF','TOUR_MANAGER')")
```

- service-level check theo booking.

## 8. Service algorithm — `ParentInvitationService.invite`

Input: `actorAccountId`, `operationPlanId`, `List<UUID> rosterStudentIds`

1. Validate non-empty, size ≤ max.
2. Authorize.
3. Load all roster rows:
  ```sql
   SELECT brs.id, brs.full_name_encrypted/display, brs.parent_phone_encrypted, brs.parent_phone_masked,
          brs.parent_phone_hash, op.id, b.desired_tour_date, ...
   FROM booking_roster_students brs
   JOIN operation_plans op ON op.id = brs.operation_plan_id
   JOIN bookings b ON b.id = op.booking_id
   WHERE op.id = ? AND brs.id IN (...)
     AND brs.roster_status = 'ACTIVE' AND brs.anonymized_at IS NULL
  ```
4. Any id missing → item `FAILED` / `PAR_INVITE_ROSTER_NOT_IN_PLAN`.
5. Group by normalized E.164 phone (decrypt via `AesStringConverter` giống trip OTP).
6. For each phone group:
  - **No phone** → all students in group `SKIPPED_NO_PHONE`.
  - Find account by `phone_number`.
  - **Case A — no account:**
    - Create Account: phone E.164, fullName = roster parentName nếu có else `"Phụ huynh"`, `passwordHash = encoder.encode(randomUUID())` (unusable unknown), `mustChangePassword=true`, `authProvider=LOCAL`, `status=ACTIVE`, terms fields = null (accept terms later optional MVP: set terms on set-password).
    - assign role PARENT (`AuthService.assignSystemRole` pattern — extract/share helper, **không** duplicate broken).
    - Create ParentProfile.
  - **Case B — account exists, role not PARENT only / wrong role:** if account has non-parent staff roles with same phone — `FAILED` `PAR_INVITE_PHONE_CONFLICT` (new code). Do not attach.
  - **Case C — PARENT exists, `mustChangePassword=false` and has usable login (activated):** upsert TRIP links only → `LINKED_EXISTING_ACTIVE`; **no SMS**.
  - **Case D — PARENT exists, `mustChangePassword=true`:** upsert links; create/replace PENDING invitation; send SMS → `RESENT` if invitation existed else `INVITED`.
7. Upsert TRIP link per student (cap check ACTIVE parents for that roster/student identity — reuse count query style from `ParentChildService.createActiveLink`). If over cap → item `FAILED` `PAR_INVITE_PARENT_CAP`.
8. Create invitation once per phone group needing SMS:
  - Revoke existing PENDING for (account, plan): set `REVOKED`, `revoked_at=now`.
  - Insert new PENDING with token_hash, expires_at=now+72h, invited_by, last_sent_at.
  - (Không insert join table roster_students.)
  - `smsClient.sendText(phone, template.replace("{url}", baseUrl + "/invite/" + rawToken))`.
9. Transaction: **DB work in one `@Transactional`**. SMS **after** commit (use `TransactionSynchronizationManager.registerSynchronization(afterCommit)` hoặc publish event) để tránh SMS khi rollback.

## 9. JWT challenge design

Extend `JwtTokenProvider`:

```java
public String generateInviteSetPasswordChallenge(UUID accountId, UUID invitationId, long ttlSeconds)
```

Claims:

- `sub` = accountId
- `invId` = invitationId
- `typ` = `INVITE_SET_PASSWORD`
- `jti` = random
- exp = now + ttl

Parse helper:

```java
public InviteChallengeClaims parseInviteChallenge(String token)
```

throws if typ mismatch.

**Không** dùng access token thường làm challenge (tránh privilege escalation nếu leak).

Filter/security: set-password endpoint không đi qua account authentication; service tự parse challenge.

## 10. SMS extension

```java
public interface SmsClient {
  void sendOtp(String phoneNumber, String otpCode);
  void sendText(String phoneNumber, String message);
}
```

`GatewaySmsClient.sendText`: cùng endpoint `/sms/send`, body `{ phoneNumber, message }`. Log masked phone. Truncate message nếu gateway limit (document giả định 160–320 chars; template ngắn tiếng Việt không dấu để tránh encoding issues — khớp style OTP hiện tại nếu OTP cũng ASCII).

Update mọi mock/test fake `SmsClient`.

## 11. File map (agents tạo/sửa)

### Backend (package gợi ý)

```
features/parent/
  config/ParentInvitationProperties.java
  controller/ParentInvitationController.java
  service/ParentInvitationService.java
  service/ParentInvitationAuthorizationService.java
  dto/InviteParentsRequest.java
  dto/InviteParentsResponse.java
  dto/ParentInvitationStatusResponse.java
  entity/ParentInvitation.java
  entity/ParentInvitationStatus.java
  repository/ParentInvitationRepository.java
  entity/ParentInvitationRosterStudent.java (optional composite)

features/identity/
  entity/Account.java                          # +fields
  dto/AcceptInvitationRequest.java
  dto/AcceptInvitationResponse.java
  dto/SetPasswordFromInvitationRequest.java
  controller/AuthController.java               # +2 endpoints
  service/AuthService.java                     # login guard; or InvitationAuthService
  service/ParentInvitationActivationService.java  # accept + set-password

security/jwt/JwtTokenProvider.java             # challenge methods
config/security/SecurityConfig.java            # permitAll 2 routes
integration/sms/SmsClient.java
integration/sms/GatewaySmsClient.java
database/sql-reference/V55__parent_invitations.sql
```

Tests:

```
.../parent/service/ParentInvitationServiceTest.java
.../identity/service/ParentInvitationActivationServiceTest.java
.../parent/controller/ParentInvitationControllerSecurityTest.java
.../integration/sms/GatewaySmsClientTest.java (nếu có pattern)
```

### Web

```
features/roster/api/parentInvitationApi.js
features/roster/components/RosterTable.jsx          # actions
features/roster/components/InviteParentDialog.jsx   # confirm bulk
```

### Mobile

```
pubspec.yaml                                       # app_links
android/.../AndroidManifest.xml                    # intent-filter https
ios/Runner/Info.plist + Runner.entitlements        # associated domains
lib/app/router.dart                                # /invite/:token public
lib/features/auth/presentation/views/accept_invitation_page.dart
lib/features/auth/presentation/views/set_password_from_invite_page.dart
lib/features/auth/data/... invitation API client
```

### Web landing fallback

```
ventourkid-web/src/features/auth/pages/InviteLandingPage.jsx
app/router.jsx path `/invite/:token`
```

Behavior: nếu mobile UA cố deep-link; desktop hiện “Tải ứng dụng VentourKids” + nút copy link. Có thể gọi accept chỉ từ app (landing không set password trên web MVP) — **MVP: landing chỉ hướng dẫn mở app**, set-password chỉ mobile.

## 12. Mobile deep link spec

- HTTPS URL: `{public-base-url}/invite/{token}`
- Android App Links: `intent-filter` `android:autoVerify=true`, host + pathPrefix `/invite`
- Host `assetlinks.json` (ops task; document trong WP9)
- iOS Universal Links: `applinks:{host}`
- `app_links` package listen; khi cold start parse token → `context.go('/invite/$token')`
- Router: `/invite/:token` **public** (trong `isAuthRoute` set)
- Flow UI:
  1. Page load → POST accept
  2. Success → navigate set-password (pass challenge in memory / secure storage short-lived, **không** log)
  3. Submit → save tokens như login → `/parent/dashboard`
  4. Errors: expired/invalid → màn lỗi + CTA liên hệ nhà trường

## 13. Web staff UI spec

Trên roster table của booking/plan đang có `parentPhone` / `parentPhoneMasked`:

- Checkbox multi-select
- Toolbar: **Mời phụ huynh** (enabled nếu ≥1 selected)
- Row action: Mời / Gửi lại
- Confirm dialog: số lượng đã chọn, cảnh báo SMS sẽ gửi tới SĐT trong roster
- Toast summary từ `summary` response
- Badge cột trạng thái (nếu GET status wired): `Chưa mời | Đã mời | Chờ kích hoạt | Đã kích hoạt | Đã liên kết (TK có sẵn)`

Ẩn nút nếu user role không thuộc allow-list (check từ auth store roles).

## 14. Terms of service (MVP rule)

Khi set-password thành công: set `termsAcceptedAt=now`, `termsVersion=CURRENT_TERMS_VERSION` (reuse constant trong `AuthService`) — vì account provisioned chưa accept terms lúc tạo.

## 15. Observability

- Log: invite batch summary (counts), masked phones only
- Never log raw invitation token or password
- Optional: audit_log action `PARENT_INVITATION_SENT`, `PARENT_INVITATION_ACCEPTED` nếu hệ thống audit có sẵn pattern

## 16. Test matrix (bắt buộc pass trước khi handoff audit)

### Unit — ParentInvitationService

1. Invite new phone → account + profile + TRIP link + PENDING invitation + SMS once
2. Two students same phone → 1 SMS, 2 links, 1 invitation
3. Existing activated parent → link only, no SMS, `LINKED_EXISTING_ACTIVE`

3b. Existing parent already TRIP-linked via self-serve OTP → invite idempotent, still no password SMS
3c. Email/Google-only parent (no matching phone) → treat roster phone as new invite path; do **not** attach to email account
3d. Phone belongs to non-PARENT staff account → `PAR_INVITE_PHONE_CONFLICT`
3e. Same activated parent invited on a **later operation plan** → new TRIP link for new plan, `LINKED_EXISTING_ACTIVE`, **zero** invitation SMS
3f. Resend on already-activated account → rejected / not pending (no password-reset SMS)
4. Existing mustChangePassword → resend path / INVITED/RESENT, revoke old token
5. Missing phone → SKIPPED_NO_PHONE
6. Roster not in plan → FAILED
7. Parent cap exceeded → FAILED PAR_INVITE_PARENT_CAP
8. School rep wrong school → 403
9. Sales/TM/Ops allowed
10. SMS failure after DB: define behavior — **retry SMS without duplicating account**; invitation remains PENDING (document: throw afterCommit failure surfaced as partial FAILED with invitation created)

### Unit — Activation

1. Accept valid → challenge
2. Accept expired/used/revoked → correct codes
3. Set-password mismatch / weak password → 400
4. Set-password success → tokens + flags cleared + invitation ACCEPTED
5. Login with mustChangePassword → AUTH_MUST_ACTIVATE_INVITATION
6. Challenge wrong typ / expired → AUTH_INVITE_CHALLENGE_INVALID

### Security tests

1. Unauthenticated staff POST → 401
2. Parent role cannot invite → 403
3. permitAll accept/set-password reachable without Bearer

### Web / Mobile (manual or widget)

1. Bulk invite UI sends correct IDs
2. Deep link opens set-password flow
3. Cannot enter dashboard without completing set-password

## 17. Out of scope (reject if agent implements)

- Auto SMS on roster import
- CHILD `parent_links` dài hạn làm nguồn quyền field
- Temporary password in SMS
- Web set-password UI (landing only)
- Changing existing parent self-serve OTP trip-link flow (Track A) beyond coexistence
- Merging Google account with invited phone account
- Invite `TOUR_GUIDE` / `MEDICAL_STAFF` từ accompanying sheet (MVP chỉ TEACHER + ACCOMPANYING_PARENT)
- Gán permanent `LIVESTREAM_MANAGE` vào role JWT cho chaperone một chuyến
- Full UC-SCH-05 teacher management module ngoài provision từ accompanying invite

## 18. Work packages & suggested agent order


| WP   | Status | Owner focus                                                                       | Depends    | Done when                                      |
| ---- | ------ | --------------------------------------------------------------------------------- | ---------- | ---------------------------------------------- |
| WP0  | ✅ Done | Config + error codes + SecurityConfig stubs                                       | —          | properties bind; auth invite routes permitAll  |
| WP1  | ✅ Done | SQL V55 + entities (`parent_invitations`, `trip_field_grants`, account flags)     | WP0        | migration + JPA compile                        |
| WP2  | ✅ Done | SmsClient.sendText                                                                | —          | mocks updated                                  |
| WP3  | ✅ Done | Shared invitation authz (school/sales/ops/TM)                                     | WP1        | authz tests                                    |
| WP4a | ✅ Done | Guardian invite API (student roster)                                              | WP1–3, WP2 | Track A tests                                  |
| WP4b | ✅ Done | Field adult invite + seed grants                                                  | WP1–3, WP2 | Track B tests; accompanying status transitions |
| WP5  | ✅ Done | Accept + set-password shared                                                      | WP1        | activation tests                               |
| WP5b | ✅ Done | Enforce grants in livestream + attendance                                         | WP4b       | vehicle-scoped access tests; expiry            |
| WP6  | ✅ Done | Web UI both tables                                                                | WP4a, WP4b | smoke invite both tracks                       |
| WP7  | ✅ Done | Mobile deep link + post-login field home                                          | WP5, WP5b  | smoke                                          |
| WP8  | ✅ Done | Landing page                                                                      | WP5        | desktop fallback                               |
| WP9  | ✅ Done | QA + expire job/docs                                                              | all        | checklist ready for audit                      |


**Parallelism:** WP2 ∥ WP0/WP1; WP4a ∥ WP4b after WP3; WP5b after WP4b; WP6 after both invite APIs.

## 19. Handoff format for implementing agents

Mỗi agent khi xong WP phải trả:

1. List file changed
2. API examples (curl)
3. Test commands + results
4. Deviations from this spec (nếu có) — **không silent change D1–D11**
5. Risks / incomplete items

## 20. Audit checklist (dùng sau khi agents implement)

### Security audit

- [ ] Raw token never stored/logged
- [ ] SMS afterCommit
- [ ] Login blocked while mustChangePassword
- [ ] Challenge JWT cannot call parent/field APIs
- [ ] Resend revokes previous PENDING token
- [ ] Existing active guardian not force-reset (Track A D6)
- [ ] Field grants expire; no permanent LIVESTREAM_MANAGE on chaperone JWT
- [ ] Attendance/livestream denied after expires_at / plan COMPLETED
- [ ] Vehicle scope enforced (cannot operate other bus)
- [ ] Two field adults can join same OPEN attendance session; face via Kafka; manual override works
- [ ] Second livestream start on same vehicle rejected while LIVE; after ENDEN second person can start
- [ ] Two vehicles can each have LIVE session concurrently
- [ ] No co-publisher / multi-publisher path for same vehicle
- [ ] School rep cannot invite other schools
- [ ] Rate limit on accept/set-password
- [ ] Password policy enforced
- [ ] No password in SMS

### Functional audit

- [ ] Track A: TRIP links in `GET /parents/children` after activation
- [ ] Track B: accompanying `account_provision_status` PROVISIONED/LINKED_EXISTING
- [ ] Track B: active `trip_field_grants` with correct capabilities matrix
- [ ] `attendance_sessions.operation_vehicle_id` present; roster from `operation_vehicle_rosters`
- [ ] Both have LIVESTREAM_PUBLISH grant but only one LIVE per vehicle at a time
- [ ] Manual override when face fails
- [ ] Teacher + accompanying parent concurrent face attendance on same vehicle
- [ ] Same phone guardian+accompanying → one account, both link+grants
- [ ] Later trip for same activated adult → new grants, no password SMS (mirror D6f)
- [ ] Self-serve OTP guardian flow still works

### Consistency audit

- [ ] Matches D1–D18
- [ ] Schema changes documented vs `[scripts/public_backup.sql](scripts/public_backup.sql)` baseline
- [ ] Does not violate `uq_livestream_live_per_vehicle`
- [ ] Uses existing attendance method enums / Kafka attendance events
- [ ] SQL under sql-reference documented for manual apply
- [ ] SecurityConfig permitAll paths
- [ ] SmsClient mocks implement sendText
- [ ] Mobile public invite route
- [ ] Invite UI on **both** student roster and accompanying table (TEACHER/ACCOMPANYING_PARENT only)

### Regression

- [ ] Auth register/login/password-reset email still green
- [ ] Roster import unchanged
- [ ] ParentTripLink OTP flow unchanged

---

**Effort:** ~2–2.5 tuần / 1 dev familiar (Track A + Track B + enforce livestream/attendance); multi-agent parallel ~5–8 ngày calendar.