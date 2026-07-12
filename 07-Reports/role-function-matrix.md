# Role Function Matrix

Generated: 2026-07-12

Tai lieu nay tong hop cac role dang co trong VentourKids dua tren:

- `roles`, `permissions`, `role_permissions` trong DB hien tai.
- Frontend route guard trong `05-Development/ventourkid-web/src/app/router.jsx`.
- Sidebar/menu trong `05-Development/ventourkid-web/src/app/layouts/DashboardLayout.jsx`.
- Backend security/authorization trong `SecurityConfig`, `@PreAuthorize`, va cac service policy.

> Luu y: quyen co the duoc admin thay doi qua man hinh Role & Permission. Bang duoi phan anh trang thai DB hien tai tai thoi diem ghi tai lieu.

## Tong Quan Role

| Role code | Ten hien thi | Portal chinh | Mo ta ngan |
|---|---|---|---|
| `ADMIN` | Quan tri vien | Admin portal | Quan tri he thong, nguoi dung, truong, quyen, audit, policy, media, AI, catalog. |
| `SCHOOL_REPRESENTATIVE` | Dai dien nha truong | School portal | Tao yeu cau tour, theo doi booking/tour, roster, ho so/chap thuan, giao vien. |
| `SALES_STAFF` | Nhan vien kinh doanh | Operations portal | Xu ly booking/yeu cau tour, tao proposal, quan ly hop dong phia sales. |
| `TOUR_MANAGER` | Quan ly tour | Operations portal | Duyet hop dong, xac nhan tour, quan ly booking, dieu phoi tour/livestream/media/catalog dia diem-hoat dong. |
| `TOUR_OPERATOR_STAFF` | Nhan vien dieu hanh tour | Operations portal | Theo doi tour, booking, roster, media moderation, catalog goi tour. |
| `TEACHER` | Giao vien | Operations portal | Xem tour/roster, tracking, ho so va tai lieu hoc sinh, upload/xem media. |
| `TOUR_GUIDE` | Huong dan vien | Operations portal | Theo doi tour, livestream, roster, upload/moderate media, Face Ops. |
| `PARENT` | Phu huynh | Parent portal | Xem con da lien ket, livestream, upload/xem media duoc phep, cap nhat profile. |

## Chuc Nang Theo Role

### `ADMIN`

Quyen hien co:

`ACCOUNT_MANAGE`, `ACTIVITY_MANAGE`, `ACTIVITY_VIEW`, `AI_CHATBOT_MANAGE`, `APPROVAL_VIEW`, `AUDIT_LOG_VIEW`, `BOOKING_CONFIRM`, `BOOKING_MANAGE`, `BOOKING_VIEW`, `CONTRACT_MANAGE`, `CONTRACT_VIEW`, `DASHBOARD_ADMIN_VIEW`, `DATA_ANONYMIZATION_APPROVE`, `DATA_ANONYMIZATION_REQUEST`, `DATA_RETENTION_MANAGE`, `DESTINATION_MANAGE`, `DESTINATION_VIEW`, `DOCUMENT_REVIEW`, `LIVESTREAM_MANAGE`, `LIVESTREAM_VIEW`, `MEDIA_MODERATE`, `MEDIA_VIEW`, `MESSAGE_VIEW`, `PROFILE_READ`, `PROFILE_UPDATE`, `ROLE_MANAGE`, `ROSTER_VIEW`, `SCHOOL_MANAGE`, `SESSION_MANAGE`, `SYSTEM_POLICY_MANAGE`, `TEACHER_VIEW`, `TOUR_REQUEST_CREATE`, `TOUR_REQUEST_REVIEW`, `TOUR_REQUEST_VIEW`, `TOUR_REQUEST_VIEW_ASSIGNED`, `TOUR_REQUEST_VIEW_OWN`, `TOUR_VIEW`, `TOURPACKAGE_MANAGE`, `TOURPACKAGE_VIEW`, `TRACKING_VIEW`, `USER_MANAGE`.

Chuc nang:

- Xem dashboard admin.
- Quan ly truong hoc da dang ky va phe duyet school registration.
- Quan ly nguoi dung, role, permission.
- Xem audit log, quan ly session dang nhap.
- Quan ly system policies va data retention policies.
- Quan ly AI chatbot, FAQ/config/knowledge chunks/upload knowledge.
- Quan ly S3 media objects.
- Xem tour, tracking, livestream va start/stop livestream.
- Xem/moderate media tour.
- Quan ly catalog: destination, activity, tour package.
- Co quyen booking/contract rong trong DB, nhung mot so route booking frontend hien van bi gioi han theo role Sales/Tour Manager.

### `SCHOOL_REPRESENTATIVE`

Quyen hien co:

`BOOKING_CONFIRM`, `BOOKING_MANAGE`, `BOOKING_VIEW`, `CONTRACT_VIEW`, `DASHBOARD_SCHOOL_VIEW`, `DATA_ANONYMIZATION_REQUEST`, `DOCUMENT_REVIEW`, `LIVESTREAM_VIEW`, `MESSAGE_VIEW`, `PROFILE_READ`, `PROFILE_UPDATE`, `ROSTER_VIEW`, `TEACHER_VIEW`, `TOUR_REQUEST_CREATE`, `TOUR_REQUEST_VIEW`, `TOUR_REQUEST_VIEW_OWN`, `TOUR_VIEW`, `TRACKING_VIEW`.

Chuc nang:

- Xem school dashboard.
- Tao yeu cau tham quan/tour request.
- Xem danh sach yeu cau tour cua truong.
- Tao booking truc tiep hoac tu package.
- Xem chi tiet booking cua truong.
- Xem proposal, chap nhan/tu choi/de nghi thay doi proposal.
- Xem tour va lich trinh.
- Xem tracking live.
- Xem roster hoc sinh.
- Xem ho so/chap thuan va danh sach giao vien.
- Xem livestream.
- Su dung Face Ops console cho cac flow test lien quan school/parent/attendance/search.
- Cap nhat profile va gui yeu cau anonymization.

### `SALES_STAFF`

Quyen hien co:

`BOOKING_MANAGE`, `BOOKING_VIEW`, `CONTRACT_MANAGE`, `CONTRACT_VIEW`, `DASHBOARD_STAFF_VIEW`, `DATA_ANONYMIZATION_REQUEST`, `LIVESTREAM_VIEW`, `PROFILE_READ`, `PROFILE_UPDATE`, `TOUR_REQUEST_CREATE`, `TOUR_REQUEST_REVIEW`, `TOUR_REQUEST_VIEW`, `TOUR_REQUEST_VIEW_ASSIGNED`, `TOUR_VIEW`.

Chuc nang:

- Xem staff dashboard.
- Xem queue booking/yeu cau tour duoc giao.
- Xem chi tiet booking phia sales.
- Tao proposal cho booking.
- Upload hop dong da ky.
- Submit hop dong de duyet.
- Xem tour.
- Xem livestream.
- Cap nhat profile va gui yeu cau anonymization.

Ghi chu:

- DB co `BOOKING_MANAGE` va `CONTRACT_MANAGE`; frontend route sales hien tap trung vao booking queue, proposal, upload contract, submit approval.

### `TOUR_MANAGER`

Quyen hien co:

`ACTIVITY_MANAGE`, `ACTIVITY_VIEW`, `APPROVAL_VIEW`, `BOOKING_CONFIRM`, `BOOKING_MANAGE`, `BOOKING_VIEW`, `CONTRACT_MANAGE`, `CONTRACT_VIEW`, `DASHBOARD_STAFF_VIEW`, `DATA_ANONYMIZATION_REQUEST`, `DATA_RETENTION_MANAGE`, `DESTINATION_MANAGE`, `DESTINATION_VIEW`, `LIVESTREAM_MANAGE`, `LIVESTREAM_VIEW`, `MEDIA_MODERATE`, `MEDIA_VIEW`, `PROFILE_READ`, `PROFILE_UPDATE`, `TOUR_REQUEST_REVIEW`, `TOUR_REQUEST_VIEW_ASSIGNED`, `TOUR_VIEW`, `TRACKING_VIEW`.

Chuc nang:

- Xem staff dashboard.
- Xem danh sach hop dong can duyet.
- Review hop dong.
- Confirm tour instance sau khi hop dong/booking san sang.
- Xem tour va tracking.
- Quan ly livestream: start/stop, xem live operations.
- Xem va moderate media tour.
- Quan ly catalog destination va activity.
- Cau hinh data retention theo quyen DB/API.
- Su dung Face Ops console.
- Cap nhat profile va gui yeu cau anonymization.

Ghi chu:

- DB co quyen booking/contract manh; route frontend hien expose phan contract review/confirm cho Tour Manager.
- Tour package manage khong nam trong quyen DB hien tai cua `TOUR_MANAGER`; catalog seeder hien grant destination/activity cho role nay.

### `TOUR_OPERATOR_STAFF`

Quyen hien co:

`BOOKING_MANAGE`, `BOOKING_VIEW`, `DASHBOARD_STAFF_VIEW`, `DATA_ANONYMIZATION_REQUEST`, `LIVESTREAM_VIEW`, `MEDIA_MODERATE`, `MEDIA_VIEW`, `PROFILE_READ`, `PROFILE_UPDATE`, `ROSTER_VIEW`, `TOUR_REQUEST_VIEW_ASSIGNED`, `TOUR_VIEW`, `TOURPACKAGE_MANAGE`, `TOURPACKAGE_VIEW`, `TRACKING_VIEW`.

Chuc nang:

- Xem staff dashboard.
- Xem tour va tracking.
- Xem booking va mot so thao tac booking theo permission DB.
- Xem roster.
- Xem livestream.
- Xem va moderate media tour.
- Quan ly/xem tour packages.
- Cap nhat profile va gui yeu cau anonymization.

Ghi chu:

- Frontend dung staff menu theo permission nen role nay co the thay cac route co permission tuong ung.
- Face Ops route hien khong include `TOUR_OPERATOR_STAFF` trong guard, du role nay co nhieu quyen van hanh.

### `TEACHER`

Quyen hien co:

`DASHBOARD_STAFF_VIEW`, `DATA_ANONYMIZATION_REQUEST`, `DOCUMENT_REVIEW`, `LIVESTREAM_VIEW`, `MEDIA_UPLOAD`, `MEDIA_VIEW`, `PROFILE_READ`, `PROFILE_UPDATE`, `ROSTER_VIEW`, `TOUR_VIEW`, `TRACKING_VIEW`.

Chuc nang:

- Xem staff dashboard.
- Xem tour, tracking.
- Xem roster hoc sinh.
- Xem ho so/tai lieu/chap thuan.
- Xem livestream.
- Upload media tour va xem media da duoc duyet.
- Su dung Face Ops console.
- Cap nhat profile va gui yeu cau anonymization.

### `TOUR_GUIDE`

Quyen hien co:

`DASHBOARD_STAFF_VIEW`, `DATA_ANONYMIZATION_REQUEST`, `LIVESTREAM_MANAGE`, `LIVESTREAM_VIEW`, `MEDIA_MODERATE`, `MEDIA_UPLOAD`, `MEDIA_VIEW`, `PROFILE_READ`, `PROFILE_UPDATE`, `ROSTER_VIEW`, `TOUR_VIEW`, `TRACKING_VIEW`.

Chuc nang:

- Xem staff dashboard.
- Xem tour va tracking.
- Xem roster.
- Xem livestream.
- Quan ly livestream: start/stop live session.
- Upload media tour.
- Moderate media tour.
- Su dung Face Ops console.
- Cap nhat profile va gui yeu cau anonymization.

### `PARENT`

Quyen hien co:

`DATA_ANONYMIZATION_REQUEST`, `LIVESTREAM_VIEW`, `MEDIA_UPLOAD`, `MEDIA_VIEW`, `PROFILE_READ`, `PROFILE_UPDATE`.

Chuc nang:

- Xem parent dashboard.
- Xem danh sach con da lien ket voi tai khoan parent.
- Xem thong tin con da lien ket: ten, lop, truong, trang thai face enrollment, anh hoc sinh neu co trong `booking_roster_students.profile_image_url` hoac face sample.
- Link con theo identifier/search/face scan qua Parent APIs va Face Ops console.
- Upload face sample/anh lien quan den con da link.
- Xem livestream.
- Upload media tour va xem media da duoc duyet theo policy.
- Cap nhat profile va gui yeu cau anonymization.

Ghi chu:

- Sidebar parent co link `tracking`, nhung route `/tracking` yeu cau `TRACKING_VIEW`; DB hien tai `PARENT` chua co `TRACKING_VIEW`, nen link nay co nguy co bi chan boi frontend route guard.
- Parent co `MEDIA_UPLOAD`/`MEDIA_VIEW`, nhung chua co page media rieng ngoai cac flow trong Face Ops/parent APIs.

## Chuc Nang Public / Khong Can Dang Nhap

- Landing page `/home`.
- Dang nhap `/login`.
- Dang ky tai khoan `/register`.
- Dang ky truong `/register/school`.
- Dieu khoan/chinh sach rieng tu.
- Public tour packages:
  - `/tour-packages`
  - `/tour-packages/:id`
- Public AI assistant launcher/config/conversation endpoints mot phan duoc mo trong `SecurityConfig`.

## Nhom Permission Chinh

| Nhom | Permission |
|---|---|
| Profile & privacy | `PROFILE_READ`, `PROFILE_UPDATE`, `DATA_ANONYMIZATION_REQUEST`, `DATA_ANONYMIZATION_APPROVE` |
| Admin/IAM | `ACCOUNT_MANAGE`, `USER_MANAGE`, `ROLE_MANAGE`, `SESSION_MANAGE`, `AUDIT_LOG_VIEW` |
| School/admin ops | `SCHOOL_MANAGE`, `APPROVAL_VIEW`, `SYSTEM_POLICY_MANAGE`, `DATA_RETENTION_MANAGE` |
| Tour/booking | `TOUR_VIEW`, `TRACKING_VIEW`, `TOUR_REQUEST_CREATE`, `TOUR_REQUEST_VIEW`, `TOUR_REQUEST_VIEW_OWN`, `TOUR_REQUEST_VIEW_ASSIGNED`, `TOUR_REQUEST_REVIEW`, `BOOKING_VIEW`, `BOOKING_MANAGE`, `BOOKING_CONFIRM` |
| Contract | `CONTRACT_VIEW`, `CONTRACT_MANAGE` |
| School data | `ROSTER_VIEW`, `DOCUMENT_REVIEW`, `TEACHER_VIEW`, `MESSAGE_VIEW` |
| Livestream | `LIVESTREAM_VIEW`, `LIVESTREAM_MANAGE` |
| Media | `MEDIA_UPLOAD`, `MEDIA_VIEW`, `MEDIA_MODERATE`, `MEDIA_MANAGE` |
| Catalog | `DESTINATION_VIEW`, `DESTINATION_MANAGE`, `ACTIVITY_VIEW`, `ACTIVITY_MANAGE`, `TOURPACKAGE_VIEW`, `TOURPACKAGE_MANAGE` |
| AI | `AI_CHATBOT_MANAGE` |

## Diem Lech / Can Luu Y

1. `ACCOUNT_MANAGE` va `USER_MANAGE` cung ton tai. Backend admin account APIs dang check `ACCOUNT_MANAGE`, trong khi frontend constant/route co noi dung user management gan voi `ACCOUNT_MANAGE`; `USER_MANAGE` hien co trong DB nhung khong phai gate chinh cho route `/management/users`.
2. `PARENT` co sidebar link tracking, nhung chua co `TRACKING_VIEW`; nen neu can parent xem ban do thi can grant `TRACKING_VIEW` hoac bo link.
3. `Face Ops` route guard tren frontend cho: `ADMIN`, `TEACHER`, `TOUR_GUIDE`, `TOUR_MANAGER`, `PARENT`, `SCHOOL_REPRESENTATIVE`; khong include `SALES_STAFF` va `TOUR_OPERATOR_STAFF`.
4. Mot so route booking frontend dang role-based (`SALES_STAFF`, `SCHOOL_REPRESENTATIVE`, `TOUR_MANAGER`) thay vi permission-only. Vi vay co role co permission trong DB nhung van khong thay route neu role guard khong cho.
5. `MEDIA_MANAGE` chi thay trong frontend/admin S3 management va backend S3 admin controller. DB query hien tai chi `ADMIN` co route nay qua frontend, nhung `MEDIA_MANAGE` khong nam trong danh sach permission query neu chua duoc seed/cap quyen trong DB tai thoi diem query; can kiem tra lai neu admin khong vao duoc `/management/media`.

## Source Of Truth De Cap Nhat

- Role enum: `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/entity/AccountRole.java`
- Runtime RBAC seed: `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/config/RbacBootstrapRunner.java`
- Catalog seed: `05-Development/ventourkid-api/src/main/java/com/ventourkids/security/permission/CatalogPermissionSeeder.java`
- Frontend role/permission constants: `05-Development/ventourkid-web/src/features/auth/accessControl.js`
- Frontend routes: `05-Development/ventourkid-web/src/app/router.jsx`
- Frontend sidebar: `05-Development/ventourkid-web/src/app/layouts/DashboardLayout.jsx`
