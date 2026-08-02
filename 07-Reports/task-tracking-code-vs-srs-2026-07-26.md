# Theo dõi công việc - Đối chiếu code với SRS

Ngày tạo: 2026-07-26  
Ngày cập nhật gần nhất: 2026-08-02
Repository: `D:\Ky9\su26-sep490_g70`  
Dự án: VentourKids / KTBMS - SU26-SEP490-G70  
Jira: project `SCRUM`. Đã tạo task audit `SCRUM-120`; đã comment tóm tắt vào dashboard kế hoạch `SCRUM-29`.

## 1. Phạm vi và cách đánh giá

Đây là báo cáo audit tĩnh để đối chiếu code hiện tại với yêu cầu, chưa phải biên bản UAT hay xác nhận hoàn thành sản phẩm.

Nguồn đã rà soát:

- Yêu cầu: `02-Requirement/Report3_Software_Requirement_Specification.docx.md`
- Ma trận truy vết: `02-Requirement/traceability_matrix.md`
- Yêu cầu màn hình: `02-Requirement/screen-requirements/*.md`
- Kế hoạch triển khai: `01-Planning/project-delivery-plan-from-srs.md`
- Tài liệu implement: `04-Implement/**`
- Code: `05-Development/ventourkid-api`, `05-Development/ventourkid-web`, `05-Development/ventourkid-mobile`

Ghi chú kiểm chứng:

- Chưa chạy toàn bộ test suite backend/web/mobile trong lần cập nhật này; cập nhật ngày 2026-08-02 là static audit + đối chiếu tài liệu test.
- Đã chạy targeted backend test cho EP18: `.\mvnw.cmd -Dtest=LivestreamServiceTest test` ngày 2026-07-30, kết quả 9 tests pass.
- Không start Docker hoặc PostgreSQL local, theo instruction của dự án: dùng Supabase, không chạy Postgres Docker.
- Các tỷ lệ bên dưới là ước lượng dựa trên bằng chứng tĩnh trong code: controller/service/page/route/test đã có, placeholder, TODO, bounded context rỗng và mức nối end-to-end giữa các layer.

Ghi chú trạng thái git tại thời điểm cập nhật report ngày 2026-08-02:

- Trước khi triển khai EP18, worktree đã có thay đổi chưa commit ở chính file report này từ lần audit trước; các thay đổi code mới trong lần này nằm ở module livestream và SQL reference Supabase.
- Lần cập nhật 2026-08-02 chỉ cập nhật report này theo trạng thái source code hiện tại và tài liệu unit test mới; không chạy Docker/Postgres, không sửa module production trong lượt này.

## 2. Ảnh chụp nhanh hiện trạng code

| Khu vực | Bằng chứng tĩnh | Số lượng / ghi chú |
| --- | --- | --- |
| Backend main Java files | `05-Development/ventourkid-api/src/main/java` | 841 Java files |
| Backend controllers | `*Controller.java` | 61 controllers |
| Backend tests | `src/test/java/**/*Test.java` | 118 test files |
| Web pages/screens | `*Page.jsx`, `*Page.tsx`, `*Screen.jsx`, `*Dashboard.jsx` | 79 page/screen files |
| Web tests | `*.test.js`, `*.test.jsx`, `*.test.ts`, `*.test.tsx` | 11 test files |
| Mobile screens | `*_page.dart`, `*_screen.dart` | 30 screen/page files |
| Mobile tests | `05-Development/ventourkid-mobile/test/**/*.dart` | 12 test files |
| Màn hình mobile theo SRS | SRS section 3.2 | 50 màn hình |
| Màn hình web theo SRS | SRS section 3.3 | 49 màn hình |

Điểm thay đổi chính so với bản audit 2026-07-26:

- Backend notification không còn rỗng: đã có `NotificationController`, entity/repository/service, SSE realtime publisher, incident notification listener và 3 test files.
- Guide mobile không còn dùng `_devTourId`: dashboard gọi danh sách tour đang active từ backend attendance, cache local khi mất mạng và mở route theo `tourId` thật.
- Attendance/offline đã có endpoint `/api/v1/offline/sync`, danh sách active tours/checkpoints/students, close session, override record và mobile offline queue/cache.
- Incident được mở rộng: có upload/attach evidence, missing-student endpoint, manual escalation, auto-escalation scheduler và web incident management/statistics.
- Tracking đã có HMAC telemetry verification, encrypted device credential, ETA/route fallback, replacement preview và mobile replacement/tracking flow.
- Parent/authorization đã có `AuthorizationRecordController`, `ConsentGateService`, parent/field invitation, `TripFieldGrantService` cho teacher/accompanying parent.
- AI assistant có thêm `AiQueryRateLimitService` và `AiQueryRateLimitServiceTest`, dùng rate limit theo account/IP và bỏ qua mềm khi Redis tạm thời unavailable.
- Livestream/replay được harden thêm: chỉ đánh dấu recording sẵn sàng sau webhook/poll xác nhận S3 object, lưu `recordingReadyAt`/retention expiry/policy, normalize S3 key, chặn replay sau retention window và audit các lần cấp live token/replay URL.

Điểm cập nhật thêm trong lần rà code 2026-07-30:

- Số lượng file backend và test tăng nhẹ: backend main Java tăng lên 822 file, backend test giữ 112 file.
- Mobile tăng lên 28 màn hình/page và 12 test Dart, cho thấy phần field/tracking/incident mobile tiếp tục được bổ sung.
- Operation plan web đang có workspace khá đầy đủ hơn quanh checklist vận hành: prep tasks, insurance, ready check, lock roster, selected-student GPS, authorization dialog, student/vehicle/checkpoint tabs.
- Parent dashboard web đã có nhiều component thực tế hơn: linked child, active tour, media gallery, trip link OTP, tour history, route map dialog và face enrollment dialog.
- Các module `features/document`, `management/invoice`, `management/report` vẫn chỉ có `.gitkeep`; chưa có controller/service/entity thật.
- Các route web `/schedule`, `/documents`, `/teachers`, `/messages` vẫn là `ModulePlaceholderPage`.

Điểm cập nhật thêm trong lần rà code và tài liệu test 2026-08-02:

- Backend tăng lên 841 Java files, 61 controllers và 118 backend test files; mobile tăng lên 30 màn hình/page, web page/test count chưa đổi đáng kể.
- Tracking source code hiện đã có đủ cụm controller/service chính: telemetry ingest, MQTT listener, HMAC signature verifier, device credential/QR, location snapshot, realtime SSE, trail, ETA/route, alert, assignment/replacement và incident tracking.
- Quyền mobile cho `TEACHER` đã rõ hơn qua `V75__teacher_mobile_face_media_livestream_incident_permissions.sql`: `FACE_ENROLLMENT_CAPTURE`, `MEDIA_UPLOAD`, `MEDIA_VIEW`, `LIVESTREAM_VIEW`, `INCIDENT_REPORT`, `INCIDENT_VIEW`, `ATTENDANCE_OPERATE`; quyền parent từ `V73` giữ nguyên.
- Face enrollment flow thực tế dùng `/api/v1/face/enrollments/multi-angle`; teacher được enroll trong phạm vi trip/class được assign và phải có `FACE_ATTENDANCE`.
- Đã tạo lại 3 Google Sheet unit-test document cho Attendance, Media, Auth/Authz theo template gốc, có Condition, Test requirement, Confirm, Result và tên function/JUnit method.
- Các module `features/document`, `management/invoice`, `management/report` vẫn chỉ là package skeleton `.gitkeep`; web `/documents`, `/teachers`, `/messages`, `/schedule` vẫn là placeholder.

## 3. Ước lượng mức độ hoàn thiện tổng thể

Ước lượng tĩnh sau cập nhật:

- Hoàn thiện toàn bộ SRS: khoảng 61-65%.
- Luồng MVP demo từ yêu cầu tour đến giám sát tour đang chạy: khoảng 72-76%.
- Phần còn lại: khoảng 24-28% để có MVP demo đủ tin cậy, khoảng 35-39% để phủ toàn bộ SRS.

Lý do có thể nâng đánh giá so với bản 2026-07-26:

- Notification in-app/SSE đã có backend và web bell/inbox, đồng thời đã nối một phần với incident events.
- Field mobile đã đi theo active tour thật thay vì hardcoded dev tour id.
- Offline attendance không chỉ là concept mobile nữa mà đã có contract sync backend.
- Incident/emergency và tracking production readiness có thêm bằng chứng code đáng kể.
- Operation plan, parent dashboard và mobile field/tracking tiếp tục có thêm màn hình/component/test, nhưng chủ yếu là tăng độ phủ từng phần chứ chưa đóng các gap lớn như document, invoice, report, observer và notification fallback.
- Teacher mobile scope rõ hơn: role `TEACHER` có quyền enroll face, upload/xem media, xem livestream và báo cáo sự cố; điều này nâng confidence cho EP09/EP13/EP15/EP17 nhưng vẫn cần E2E theo tour/class thật.
- Bộ unit-test document cho Attendance, Media, Auth/Authz đã được làm lại theo template, giúp evidence của Report 5 tốt hơn; tuy nhiên đây là tài liệu test, chưa thay thế việc chạy automated/full regression suite.

Lý do chưa thể đánh giá cao hơn:

- Notification mới phủ in-app/SSE; chưa thấy template engine đầy đủ, push/email/SMS fallback, retry policy và ack/fallback tracker như SRS vận hành an toàn yêu cầu.
- Document workflow vẫn gần như rỗng: backend `features/document` chỉ có `.gitkeep`, web `/documents` vẫn là `ModulePlaceholderPage`.
- Offline sync backend hiện nằm trong attendance flow; `features/offline` vẫn chỉ là bounded-context skeleton, chưa có sync tổng quát cho incident/tracker replacement/media/conflict review.
- Web vẫn có placeholder route: `/schedule`, `/documents`, `/teachers`, `/messages`.
- Observer read-only flow và invoice/payment/refund vẫn thiếu rõ.
- Test coverage backend tăng tốt, nhưng web/mobile và end-to-end evidence vẫn mỏng.

## 4. Ma trận độ phủ theo Epic

Chú giải:

- Đã triển khai nhiều: có code production ở nhiều layer, phần còn lại chủ yếu là hardening, test hoặc edge case.
- Một phần: có code quan trọng, nhưng thiếu một hoặc nhiều layer/flow cốt lõi.
- Mỏng / thiếu: chỉ có placeholder, mock, package rỗng hoặc chưa thấy implementation rõ.

| Epic | Nhóm yêu cầu | Trạng thái | Ước lượng hoàn thiện | Bằng chứng code | Việc chính còn lại |
| --- | --- | --- | ---: | --- | --- |
| EP01 | Public website và khám phá tour | Đã triển khai nhiều | 75% | Landing page, public tour package list/detail, public blog, package management APIs/pages | Handoff contact/advice sang sales, kiểm chứng SEO/prerender, public inquiry, E2E |
| EP02 | Authentication, profile và privacy | Đã triển khai nhiều | 75% | `AuthController`, `ProfileController`, `AnonymizationController`, web/mobile auth pages, auth tests | Facebook OAuth nếu vẫn bắt buộc, IDOR/security regression mạnh hơn, session/admin edge cases |
| EP03 | AI assistant và ranh giới trả lời | Đã triển khai nhiều | 75% | AI query/conversation/admin controllers, vector store, role-isolated data tools, query rate limit, admin pages, nhiều service/tool tests | Bằng chứng audit đầy đủ, regression lọc dữ liệu nhạy cảm, kiểm chứng config/model production |
| EP04 | Notification management | Một phần | 48% | `NotificationController`, `NotificationService`, `NotificationRealtimePublisher`, `IncidentNotificationListener`, web notification bell/inbox, notification tests | Template/policy đầy đủ, push/email/SMS fallback, retry, ack/fallback tracker, notification admin policies |
| EP05 | Parent portal, child linking và authorization | Một phần | 60% | `ParentChildController`, invitation/activation services, `AuthorizationRecordController`, `ConsentGateService`, `TripFieldGrantService`, web/mobile parent dashboard, active tour/media/history/OTP/route/face enrollment components, parent mobile media/incident grants | Document submission/review riêng, bỏ fallback sample data, E2E ownership/authorization, hardening dữ liệu nhạy cảm |
| EP06 | Accompanying parent media và livestream | Một phần | 55% | Field-adult invitation/grant, media upload, livestream token/session/replay code, parent livestream mobile/web viewer | Permission/audit riêng cho accompanying parent theo xe/tour, consent/retention hardening, viewer audit E2E |
| EP07 | Observer read-only monitoring | Mỏng / thiếu | 10% | Chưa thấy screen/route riêng cho observer; permission model có thể cấp quyền đọc nhưng chưa có product flow riêng | UX observer, read-only tour progress, incident/media/livestream/attendance scoped views |
| EP08 | School booking, roster và feedback | Một phần | 63% | School booking pages, roster import backend/web, accompanying roster, parent/field invitation API, roster tests | Feedback sau tour, xác nhận sĩ số cuối, teacher management screen, document review workflow |
| EP09 | Teacher supervision | Một phần | 42% | Teacher role/permissions, field-adult invitation track, mobile attendance/incident routes dùng chung guide/teacher, teacher redirect tới field tools, `V75` grants face enrollment/media/livestream/incident permissions | Teacher dashboard riêng, assigned tours/student list sâu hơn, medical info, document readiness, E2E theo class/trip thật |
| EP10 | Sales, proposal và contract management | Một phần | 65% | Sales booking queue/detail, offline booking creation, create proposal, contract upload/submit, contract review, backend services/tests | Sales activity log, follow-up schedule, sales dashboard/performance, contract E2E và security tests |
| EP11 | Tour management và operation governance | Một phần | 60% | Resource management, contract review, operation plan review, incident management/statistics pages | Live ops depth, governance escalation playbook, operation report review, audit coverage mạnh hơn |
| EP12 | Operation planning và tour package management | Một phần | 67% | Destination/activity/package CRUD, operation plan queue/workspace/review, vehicle/guide/tracker/student assignment, prep tasks, insurance, selected-student GPS, ready check, lock roster, readiness validator/state machine tests | Freeze/override depth, ready-gate production config, itinerary/checkpoint UX hardening, plan closure/report integration |
| EP13 | Field tour guide operations | Một phần | 56% | Mobile guide dashboard lấy active tours từ backend, face/manual offline attendance, incident list/create/detail, media/livestream launch, tracking/replacement routes, teacher mobile permissions, mobile test tăng nhẹ | Pre/end checklist, route progress/checkpoint update đầy đủ, manual headcount/handover, field action E2E |
| EP14 | Attendance management | Một phần | 63% | `AttendanceSessionController`, active tours/checkpoints/students, start/override/close session, offline sync, FaceOps console, mobile face/offline attendance, tests, Attendance unit-test document regenerated | Review workflow đầy đủ, authorization/vehicle scope hardening, session lock UI, E2E |
| EP15 | GPS/LBS tracker management và monitoring | Đã triển khai nhiều | 78% | Telemetry HMAC verification, encrypted credential, MQTT ingest, location snapshot, SSE realtime, trail, ETA/route, alerts, assignment/replacement APIs, replacement preview, admin GPS pages, web/mobile tracking, backend/mobile tracking tests | Remove unsafe default master secret, final secret grep, audit proof, missing-student latest-location integration, route/ETA production fallback, hardware outdoor evidence |
| EP16 | Offline field operation | Một phần nhưng còn hẹp | 36% | Mobile attendance cache/queue, `/api/v1/offline/sync` for attendance, offline face templates, tracking incident outbox concept | General offline sync module, conflict detection/resolution beyond attendance, offline tracker replacement, incident/media sync, tests |
| EP17 | Incident và emergency management | Một phần | 63% | Incident backend/web/mobile, evidence upload/attach, missing-student mobile/backend, manual escalation, auto-escalation scheduler, incident stats, notification listener, teacher/parent incident permissions | Dedicated emergency command center, escalation notification fallback, last-known-location context, mobile evidence UX hardening, E2E |
| EP18 | Media moderation và livestream management | Đã triển khai nhiều | 78% | Media upload/review/S3 admin, LiveKit session/view/replay, replay player/history, parent/guide/teacher mobile integration, recording retention proof, live/replay viewer audit, S3 key hardening, Supabase schema compatibility, 9 LivestreamService tests pass, Media unit-test document regenerated | Observer/media scoped access UX, production egress/retention job vận hành thật, web/mobile replay E2E |
| EP19 | Invoice, payment và refund management | Mỏng / thiếu | 5% | `management/invoice` chỉ là bounded-context folders rỗng | Invoice, payment record, refund/adjustment, audit và permissions, web pages, tests |
| EP20 | Admin, security và system policy management | Đã triển khai nhiều | 72% | Admin dashboard, user/roles/sessions/audit/system/retention pages, admin controllers, media/AI/admin policy pages, Auth/Authz unit-test document regenerated | Audit verification đầy đủ, integration health, notification policies, security regression suite |

Tổng hợp theo nhóm:

| Nhóm | Epic | Số lượng |
| --- | --- | ---: |
| Đã triển khai nhiều | EP01, EP02, EP03, EP15, EP18, EP20 | 6 |
| Một phần | EP04, EP05, EP06, EP08, EP09, EP10, EP11, EP12, EP13, EP14, EP16, EP17 | 12 |
| Mỏng / thiếu | EP07, EP19 | 2 |

## 5. Các phần đã hoàn thiện rõ trong code

Nền tảng backend tương đối mạnh:

- Spring Boot API có security, JWT, OAuth client, Redis, S3, Elasticsearch, MQTT/Kafka dependencies, LiveKit, OpenAPI.
- Có common response/error model và global exception handling.
- Nhiều feature module đã theo layering controller-service-repository.

Các mảng đã triển khai hoặc triển khai đáng kể:

- Identity/authentication: register, OTP, login, Google login, refresh/session/logout, profile, anonymization.
- Admin/security: account management, role/permission management, audit log, sessions, schools, system policies, retention policies.
- Public content: landing, public packages, blog list/detail.
- Catalog/resource: destination, activity, tour package, tour guide, transport provider, vehicle, tracker.
- Booking và contract: school rep booking request/status/proposal review, sales queue/proposal/offline booking/contract upload, tour manager contract review.
- Roster import: booking-scoped import, accompanying adult roster, privacy model, PII-free audit events, tests và status doc.
- Parent/authorization: guardian invitations, field-adult invitations, invitation activation, parent-child linking, authorization record và consent gate.
- Operation planning: queue/workspace/review, vehicles/prep tasks/checkpoints, guide/tracker/student assignment, ready validator và state machine tests.
- Parent dashboard: linked children, active tour cards, trip-link OTP, approved media gallery, tour history, route map dialog và face enrollment dialog.
- Tracking: telemetry ingestion, MQTT ingest, HMAC signature validation, GPS device credential/QR, location snapshot, SSE realtime, ETA/route, trail, alerts, assignments, replacement/admin pages, web/mobile tracking.
- Attendance/face/offline: active tour APIs, session start/override/close/results, offline attendance sync, face vector/enrollment, multi-angle face enrollment, web FaceOps console, mobile face/offline attendance, teacher mobile face-enrollment permission.
- Notification: in-app inbox, unread count, SSE stream, notification bell/popover, read/read-all, incident and missing-student event listener, service/realtime/listener tests.
- Incident/media/livestream: incident creation/review/statistics, evidence upload/attach, manual/auto escalation, teacher/parent incident grants, media upload/moderation/S3 admin, LiveKit viewing/replay, recording retention metadata và viewer audit.
- AI assistant: public/admin config, knowledge chunks, RAG/vector store, role-isolated data tools, query rate limit theo account/IP, guardrail/service tests.

## 6. Gap và rủi ro chính

### P0 - Blocker cho MVP

1. Notification safety pipeline chưa hoàn chỉnh.
   - Bằng chứng: đã có in-app/SSE và incident listener, nhưng chưa thấy push/email/SMS fallback, retry policy, delivery ack/fallback tracker và template/policy admin đầy đủ.
   - Ảnh hưởng SRS: EP04, EP17; các cảnh báo an toàn chưa đủ tin cậy nếu người dùng không mở web/app.

2. Document workflow còn thiếu.
   - Bằng chứng: `features/document` chỉ có `.gitkeep`; web route `/documents` vẫn dùng `ModulePlaceholderPage`.
   - Ảnh hưởng SRS: EP05, EP08, EP09; parent/school/teacher readiness phụ thuộc phần này.

3. Field mobile flow chưa hoàn tất end-to-end.
   - Bằng chứng: đã có active tour thật, offline attendance, incident/media/livestream/tracking route và teacher mobile permission, nhưng còn thiếu pre/end checklist, route progress/checkpoint update đầy đủ, manual headcount, handover và field E2E.
   - Ảnh hưởng SRS: EP13, EP14, EP16, EP17.

4. Offline sync còn hẹp.
   - Bằng chứng: `/api/v1/offline/sync` hiện xử lý attendance records; backend `features/offline` vẫn chỉ là skeleton.
   - Ảnh hưởng SRS: EP16; incident/tracker replacement/media offline conflict handling chưa hoàn chỉnh.

5. Emergency command center chưa thành product flow riêng.
   - Bằng chứng: incident management/statistics, escalation và missing-student code đã có; chưa thấy dedicated emergency command center với timeline, vị trí gần nhất, escalation SLA và fallback notification.
   - Ảnh hưởng SRS: EP17, EP04, EP15.

6. MVP E2E evidence còn thiếu.
   - Bằng chứng: backend có nhiều unit/service tests, nhưng web/mobile tests ít và chưa thấy E2E phủ school -> sales -> tour manager -> operator -> guide/teacher -> parent.
   - Ảnh hưởng: khó chứng minh demo/UAT ổn định dù nhiều module đã có code.

### P1 - Hardening và hoàn thiện

1. Thay placeholder routes và mock/dev data.
   - Placeholder web: `/schedule`, `/documents`, `/teachers`, `/messages`.
   - FaceOps/web/mobile vẫn cần rà soát cuối để loại bỏ sample/mock context khỏi production path.

2. Tăng test frontend và mobile.
   - Backend có 118 test files; web có 11; mobile có 12.
   - Cần thêm tests cho notification UI/SSE, field attendance offline, incident evidence, livestream replay E2E, parent dashboard và tracking replacement.

3. Tracking cần hardening bảo mật cuối.
   - Đã có HMAC/encrypted credential/MQTT ingest/SSE/ETA/replacement, nhưng cần xử lý default `app.tracking.master-secret`, secret scanning, raw telemetry audit proof, outdoor GPS/LBS evidence và missing-student latest-location integration.

4. Reports/export/tour closure cần implement.
   - Backend `management/report` vẫn chỉ có `.gitkeep`.
   - SRS WP10 yêu cầu report export, closure validator, monitoring stop, post-tour access policy.

5. Observer role chưa có product flow rõ.
   - Chưa thấy web/mobile screen riêng cho observer read-only.

6. Payment/invoice/refund còn thiếu.
   - Bằng chứng: `management/invoice` chỉ có `.gitkeep`.
   - Nếu payment không cần cho MVP demo thì nên đánh dấu rõ là post-MVP, nhưng vẫn là gap với SRS đầy đủ.

## 7. Backlog sẵn sàng đưa lên Jira

Jira project đề xuất: `SCRUM`.

Component đề xuất:

- Backend
- Web
- Mobile
- Database
- Integration
- QA
- Documentation

Label đề xuất:

- `srs`
- `mvp`
- `privacy`
- `safety`
- `audit`
- `offline`
- `tracking`
- `livestream`
- `notification`

| Ưu tiên | Type | Summary đề xuất | Phạm vi | Acceptance Criteria |
| --- | --- | --- | --- | --- |
| P0 | Story | `[VK][EP04][BE/WEB/MOB] Complete notification fallback, templates, retry and ack tracking` | Extend existing in-app/SSE notification module with template/policy, push/email/SMS fallback hooks, delivery/ack state | Critical notification có template; fallback chạy khi không ack/thất bại; priority policy cấu hình được; tests phủ retry, read/ack, incident/missing-student events |
| P0 | Story | `[VK][EP05][WEB/BE] Complete document upload, review and authorization workflow` | Document backend, school review UI, parent document submission, authorization status/invalidation | Parent upload document; school approve/reject kèm reason; authorization scope lưu bất biến; RBAC/ownership tests pass |
| P0 | Story | `[VK][EP13][MOB/BE] Complete guide/teacher active-tour field workflow` | Pre-departure checklist, route progress, checkpoint update, manual headcount, end checklist, handover | Guide/teacher thấy assigned tours từ backend; mỗi field action persist; UI hiển thị sync/result state; không route MVP nào dùng placeholder |
| P0 | Story | `[VK][EP16][BE/MOB] Generalize offline sync and conflict resolution for field actions` | Offline queue contract, backend sync endpoint/module, dedup/conflict handling cho attendance, incident, tracker replacement, media | Offline actions tồn tại sau app restart; sync idempotent; có manager conflict review; tests phủ duplicate sync và conflict |
| P0 | Story | `[VK][EP17][WEB/BE] Complete missing-student escalation and emergency command center` | Emergency web page, missing-student timer/escalation, last-known location context, notification fallback integration | Critical alert có checkpoint/location/attendance/guide/group context; unresolved timer escalates; incident không thể bị normal user xóa; emergency timeline audit được |
| P0 | Task | `[VK][QA] Add E2E smoke for MVP school tour lifecycle` | Playwright/web + backend seed + mobile/manual script | Phủ school booking, sales proposal, contract review, roster import, operation plan, field attendance, tracking, incident, parent visibility |
| P1 | Story | `[VK][EP15][BE/MOB] Harden tracking production readiness` | Remove unsafe defaults, secret scanning, HMAC proof, raw telemetry audit, route/ETA fallback, replacement route | Invalid HMAC bị reject; raw device secret không xuất hiện trong QR/log/API thường; raw telemetry access được audit; replacement scanner và ETA degradation pass |
| P1 | Story | `[VK][EP20/WP10][BE/WEB] Implement report export and tour closure validator` | Attendance/incident/tracking/operation report export, closure gates, post-tour access policy | Tour không close nếu gate chưa pass; export kiểm soát permission và audit; live tracking/stream dừng sau closure |
| P1 | Story | `[VK][EP07][WEB] Add observer read-only tour monitoring` | Observer route, scoped tour progress, attendance/media/livestream/incident view | Observer chỉ đọc dữ liệu tour được authorized; không có mutation controls; viewer access được audit |
| P1 | Story | `[VK][EP19][BE/WEB] Implement invoice, payment and refund management` | Invoice/payment/refund backend và web pages | Tạo invoice/record payment/refund hoạt động với permission và audit log; report hiển thị payment status |
| P2 | Task | `[VK][WEB] Replace placeholder screens for school schedule, documents, teachers and messages` | `/schedule`, `/documents`, `/teachers`, `/messages` | Không route nào dùng trong MVP hiển thị placeholder; trạng thái empty/loading/error thật; permission gate giữ nguyên |
| P2 | Task | `[VK][QA] Raise frontend/mobile test coverage for critical flows` | Web RTL/Vitest, mobile Flutter widget/unit tests | Tests phủ auth refresh, notification, booking, roster, tracking, media, livestream, incident, parent dashboard, field flows |

## 8. Thứ tự triển khai đề xuất

1. Hoàn thiện notification fallback/policy vì incident/emergency/media/tracking phụ thuộc nó.
2. Hoàn thiện document/authorization UX vì parent, teacher, face, media, livestream và selected tracker visibility phụ thuộc phần này.
3. Hoàn thiện EP13/EP16 field workflow và offline sync tổng quát vì MVP active-tour demo phụ thuộc trực tiếp.
4. Hoàn thiện emergency command center và missing-student escalation với latest-location context.
5. Hardening tracking security/ETA/replacement.
6. Thêm MVP E2E và regression tests.
7. Quyết định EP19 payment/invoice thuộc MVP hay post-MVP.
8. Hoàn thiện reporting/export/closure trước UAT.

## 9. Nhật ký Jira

- Đã tạo Jira task: `SCRUM-120` - `[VK][DOC] Code vs SRS completion audit and remaining backlog`
  - URL: `https://su26sep490g70.atlassian.net/browse/SCRUM-120`
  - Type: `Task`
  - Status lúc tạo: `Idea`
- Đã comment vào planning dashboard: `SCRUM-29`
  - Comment ID: `10073`
  - URL: `https://su26sep490g70.atlassian.net/browse/SCRUM-29`
