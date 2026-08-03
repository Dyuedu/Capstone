# Theo dõi công việc - Đối chiếu code với SRS

Ngày tạo: 2026-07-26  
Ngày cập nhật gần nhất: 2026-08-03
Repository: `D:\Ky9\su26-sep490_g70`  
Dự án: VentourKids / KTBMS - SU26-SEP490-G70  
Jira: project `SCRUM`. Đã tạo task audit `SCRUM-120`; đã comment tóm tắt vào dashboard kế hoạch `SCRUM-29`.

## 1. Phạm vi và cách đánh giá

Đây là báo cáo audit tĩnh để đối chiếu code hiện tại với SRS, chưa phải biên bản UAT hay xác nhận hoàn thành sản phẩm.

Nguồn đã rà soát:

- Yêu cầu: `02-Requirement/Report3_Software_Requirement_Specification.docx.md`
- Ma trận truy vết: `02-Requirement/traceability_matrix.md`
- Yêu cầu màn hình: `02-Requirement/screen-requirements/*.md`
- Kế hoạch triển khai: `01-Planning/project-delivery-plan-from-srs.md`
- Tài liệu implement: `04-Implement/**`
- Code: `05-Development/ventourkid-api`, `05-Development/ventourkid-web`, `05-Development/ventourkid-mobile`

Ghi chú kiểm chứng:

- Lần cập nhật 2026-08-03 gồm rà tĩnh bằng đọc code/thống kê file và chạy targeted regression cho các cụm vừa hoàn thiện; chưa chạy toàn bộ test suite backend/web/mobile.
- Không start Docker hoặc PostgreSQL local, theo instruction của dự án: dùng Supabase, không chạy Postgres Docker.
- Đã chạy targeted AUTH/AUTHZ/security regression ngày 2026-08-03: `.\mvnw.cmd '-Dtest=AuthDtoValidationTest,AuthServiceTest,AuthControllerTest,RefreshTokenServiceTest,RbacBootstrapRunnerTest,JwtAuthenticationFilterTest,JwtTokenProviderTest,BookingServiceImplTest' test`, kết quả 89 tests pass, 0 failed, 0 errors, 0 skipped.
- Đã chạy targeted attendance/offline/incident regression ngày 2026-08-03: `.\mvnw.cmd "-Dtest=IncidentServiceImplTest,AttendanceDtoValidationTest,OfflineSyncControllerTest,TrackingIncidentControllerTest" test`, kết quả 17 tests pass, 0 failed, 0 errors, 0 skipped.
- Đã chạy targeted notification/media/livestream/AI regression ngày 2026-08-03: `.\mvnw.cmd "-Dtest=NotificationServiceTest,NotificationRealtimePublisherTest,GuideNotificationRecipientResolverTest,OperationPlanReadyNotificationListenerTest,IncidentNotificationListenerTest,TourMediaServiceTest,TourMediaControllerTest,MediaAccessPolicyServiceTest,LivestreamServiceTest,AiQueryServiceTest,AiQueryRateLimitServiceTest,AiGuardrailServiceTest,AiDataToolRoleIsolationTest,KnowledgeBaseIndexerPartialReindexTest,VectorSnapshotServiceTest" test`, kết quả 86 tests pass, 0 failed, 0 errors, 0 skipped.
- Đã chạy Flutter analyzer targeted cho các file mobile incident evidence/offline tracking/replacement mới, kết quả `No issues found!`.
- Các tỷ lệ bên dưới là ước lượng dựa trên bằng chứng code và test targeted: controller/service/page/route/test đã có, placeholder, TODO, bounded context rỗng và mức nối end-to-end giữa các layer.
- `git status --short` tại thời điểm cập nhật 2026-08-03 có nhiều thay đổi đang mở, gồm cả các file triển khai mới trong attendance/offline/incident/media/tracking/mobile và một số file dirty có sẵn ngoài phạm vi cập nhật; báo cáo này không giả định worktree sạch.

## 2. Ảnh chụp nhanh hiện trạng code

| Khu vực | Bằng chứng tĩnh | Số lượng / ghi chú |
| --- | --- | --- |
| Backend main Java files | `05-Development/ventourkid-api/src/main/java` | 883 files |
| Backend controllers | `*Controller.java` | 65 controllers |
| Backend tests | `src/test/java/**/*Test.java` | 126 test files |
| Web pages/screens | `*Page.jsx`, `*Page.tsx`, `*Screen.jsx`, `*Dashboard.jsx` | 81 page/screen files |
| Web tests | `*.test.js`, `*.test.jsx`, `*.test.ts`, `*.test.tsx` | 11 test files |
| Mobile screens | `*_page.dart`, `*_screen.dart` | 36 screen/page files |
| Mobile tests | `05-Development/ventourkid-mobile/test/**/*.dart` | 16 test files |
| Notification backend files | `features/notification` | 29 main files, gồm device token và FCM push |
| Tour closing backend files | `features/tourclosing` | 16 files, gồm controller/service/entity/repository/export service |
| Document backend real files | `features/document` không tính `.gitkeep` | 0 file |
| Invoice/report backend real files | `management/invoice`, `management/report` không tính `.gitkeep` | 0 file |
| Màn hình mobile theo SRS | SRS section 3.2 | 50 màn hình |
| Màn hình web theo SRS | SRS section 3.3 | 49 màn hình |

Điểm thay đổi chính so với bản cập nhật 2026-07-30:

- Backend main Java hiện ở 883 files, controller từ 60 lên 65, backend test từ 112 lên 126.
- Mobile tăng từ 28 lên 36 screen/page và test Dart từ 12 lên 16.
- Notification không chỉ còn in-app/SSE: đã có `DeviceTokenService`, đăng ký/hủy device token qua `/api/v1/notifications/device-tokens`, `FcmPushService`, mobile `PushNotificationService`, mobile SSE client và notification page.
- Notification listener được nối rộng hơn với attendance, booking, incident, operation plan ready và tracking alert events; backend notification test tăng lên 5 file.
- EP02 đã được bổ sung targeted security regression cho session edge cases và IDOR booking ownership: locked session, refresh rotation/reuse/expired/unknown-account, logout blacklist/revoke, refresh/logout cookie edge cases, school-rep cross-school booking access denial.
- WF5 tour closing đã có implementation rõ: `TourClosingController`, `TourClosingService`, `TourClosingChecklist`, `ClosingReportExportService`, migration `V69__tour_closing_checklists.sql`, web `ClosingTab`, mobile `/closing` page và device QR return flow.
- Operation plan có thêm đường hoàn tất qua closing checklist từ `ReadyCheckTab`, đồng thời tracking checkpoint DROPOFF sync sang closing handover.
- Mobile field flow có thêm itinerary checkpoint completion, prompt mở closing checklist, tracking incident/tracker replacement/checkpoint offline outbox, notification realtime/push bootstrap và tour closing device scanner.
- Offline sync không còn chỉ là attendance riêng: đã có endpoint `/api/v1/offline/sync` xử lý command envelope cho attendance mark, incident create, checkpoint complete và tracker replacement, kèm idempotency/conflict metadata cho attendance.
- Có module public app distribution: `/api/v1/public/app-distribution` để expose thông tin APK/mobile build policy.
- Các gap lớn vẫn còn: document workflow vẫn rỗng, invoice/payment/refund vẫn rỗng, `management/report` vẫn rỗng, emergency command center và notification fallback/ack chưa đủ product-grade, các route web `/schedule`, `/documents`, `/teachers`, `/messages` vẫn là `ModulePlaceholderPage`.

## 3. Ước lượng mức độ hoàn thiện tổng thể

Ước lượng sau cập nhật targeted 2026-08-03:

- Hoàn thiện toàn bộ SRS: khoảng 69-73%.
- Luồng MVP demo từ yêu cầu tour đến giám sát tour đang chạy: khoảng 81-84%.
- Phần còn lại: khoảng 16-19% để có MVP demo đủ tin cậy, khoảng 27-31% để phủ toàn bộ SRS.

Lý do nâng đánh giá so với bản 2026-07-30:

- Notification đã có thêm push path qua FCM và mobile token registration, không chỉ web in-app/SSE.
- Tour closing/report theo WF5 không còn là concept: đã có API, DB entity, web tab, mobile flow, device return, feedback, report generate/export/approve/reject.
- Field mobile có nhiều bằng chứng end-to-end hơn: active tour, itinerary checkpoint progress, attendance offline, incident evidence attach, tracking/replacement outbox, livestream/media launch và closing checklist.
- Offline field operation đã tiến đáng kể: endpoint sync tổng quát nhận command envelope, hỗ trợ attendance mark, incident create, checkpoint complete, tracker replacement; có idempotency key và conflict metadata cho attendance.
- Incident/media/livestream có thêm bằng chứng test targeted cho incident tracker snapshot, evidence attach flow, media moderation event, LiveKit replay/viewing và AI/notification regression.
- Tracking tiếp tục được nối với notification và closing handover sau DROPOFF.
- Backend test tăng lên 126 file, mobile test tăng lên 16 file.

Lý do chưa thể đánh giá cao hơn:

- Notification vẫn chưa thấy template/policy engine đầy đủ, email/SMS fallback, delivery retry scheduler và ack/fallback tracker đúng nghĩa cho sự kiện khẩn cấp. FCM hiện là optional best-effort.
- Document workflow vẫn gần như rỗng: backend `features/document` và web `features/document` chỉ có `.gitkeep`; route `/documents` vẫn là placeholder.
- Offline sync vẫn thiếu conflict review UI và media offline sync; hiện đã có backend command envelope nhưng chưa phải product flow offline hoàn chỉnh cho mọi loại action.
- General report module `management/report` vẫn rỗng; WF5 closing đã có report/export riêng nhưng chưa thay thế toàn bộ yêu cầu reporting/export của SRS.
- EP07 Observer không còn là scope triển khai riêng theo quyết định mới: nhu cầu giám sát/read-only được gộp vào vai trò `TOUR_GUIDE` và `TEACHER`, không tạo thêm `OBSERVER`.
- Invoice/payment/refund chưa có implementation thật.
- Web/mobile/end-to-end tests vẫn mỏng so với độ rộng SRS.

## 4. Ma trận độ phủ theo Epic

Chú giải:

- Đã triển khai nhiều: có code production ở nhiều layer, phần còn lại chủ yếu là hardening, test hoặc edge case.
- Một phần: có code quan trọng, nhưng thiếu một hoặc nhiều layer/flow cốt lõi.
- Mỏng / thiếu: chỉ có placeholder, mock, package rỗng hoặc chưa thấy implementation rõ.

| Epic | Nhóm yêu cầu | Trạng thái | Ước lượng hoàn thiện | Bằng chứng code | Việc chính còn lại |
| --- | --- | --- | ---: | --- | --- |
| EP01 | Public website và khám phá tour | Đã triển khai nhiều | 76% | Landing page, public package list/detail, public blog, package management APIs/pages, public app distribution endpoint | Handoff contact/advice sang sales, public inquiry, SEO/prerender proof, E2E |
| EP02 | Authentication, profile và privacy | Đã triển khai nhiều | 79% | `AuthController`, `ProfileController`, `AnonymizationController`, JWT/session/refresh, web/mobile auth pages, auth/RBAC tests, targeted IDOR/session security regression 89 tests pass | Facebook OAuth nếu còn bắt buộc, broader cross-module IDOR/E2E security smoke |
| EP03 | AI assistant và ranh giới trả lời | Đã triển khai nhiều | 78% | AI query/conversation/admin controllers, vector store, role-isolated data tools, query rate limit theo account/IP, admin pages, guardrail/service/tool/vector tests targeted pass | Audit proof đầy đủ, regression lọc dữ liệu nhạy cảm rộng hơn, kiểm chứng model/config production |
| EP04 | Notification management | Một phần, đã có push | 66% | `NotificationController`, inbox/unread/SSE, `DeviceTokenService`, `FcmPushService`, mobile push/SSE, web/mobile inbox, notification tests targeted pass, listeners cho attendance/booking/incident/op-plan/tracking | Template/policy engine, email/SMS fallback, retry scheduler, delivery ack/fallback tracker, admin policy UI |
| EP05 | Parent portal, child linking và authorization | Một phần | 60% | `ParentChildController`, invitation/activation services, `AuthorizationRecordController`, `ConsentGateService`, `TripFieldGrantService`, web/mobile parent dashboard, active tour/media/history/OTP/route/face enrollment | Document submission/review riêng, bỏ fallback sample data, E2E ownership/authorization, hardening dữ liệu nhạy cảm |
| EP06 | Accompanying parent media và livestream | Một phần | 58% | Field-adult invitation/grant, media upload, livestream token/session/replay, parent livestream mobile/web viewer, notification support | Permission/audit riêng theo xe/tour, consent/retention hardening, accompanying parent viewer E2E |
| EP07 | Observer read-only monitoring | Không áp dụng / đã gộp scope | N/A | Theo quyết định cập nhật: không tạo role `OBSERVER`; read-only/supervision scope được xử lý bằng `TOUR_GUIDE` và `TEACHER` | Không mở backlog observer riêng; rà docs/SRS nếu còn nhắc observer để đổi sang guide/teacher |
| EP08 | School booking, roster và feedback | Một phần | 66% | School booking pages, roster import backend/web, accompanying roster, parent/field invitation API, roster tests, tour closing feedback endpoint | Document review, teacher management screen, feedback UX đầy đủ cho school/parent, E2E |
| EP09 | Teacher supervision | Một phần nhưng còn mỏng | 42% | Teacher role/permission, field-adult invitation track, mobile field tools dùng chung guide/teacher, notification, closing/attendance/incident routes có thể tái dùng | Teacher dashboard, assigned student list, medical/document readiness, tracking/livestream/media scope riêng |
| EP10 | Sales, proposal và contract management | Một phần | 65% | Sales booking queue/detail, offline booking creation, create proposal, contract upload/submit/review, backend services/tests, booking notifications | Sales activity log, follow-up schedule, dashboard/performance, contract E2E/security tests |
| EP11 | Tour management và operation governance | Một phần | 67% | Resource management, contract review, operation plan review, incident management/statistics, WF5 closing checklist/report/approval | Governance escalation playbook, live ops depth, closing E2E, audit coverage mạnh hơn |
| EP12 | Operation planning và tour package management | Đã triển khai nhiều | 70% | Destination/activity/package CRUD, operation plan queue/workspace/review, vehicle/guide/tracker/student assignment, prep tasks, insurance, ready check, lock roster, selected-student GPS, closing tab | Freeze/override depth, ready-gate production config, itinerary/checkpoint UX hardening, closure integration tests |
| EP13 | Field tour guide operations | Một phần | 64% | Mobile guide dashboard active tours, itinerary checkpoint progress, face/manual offline attendance, incident list/create/detail/evidence attach, media/livestream launch, tracking/replacement, closing checklist/device return, offline outbox command sync | Pre/end checklist hoàn chỉnh, manual headcount/handover UX, field action E2E, offline conflict UX |
| EP14 | Attendance management | Đã triển khai nhiều | 72% | `AttendanceSessionController`, active tours/checkpoints/students, start/override/close/results, `/api/v1/offline/sync` attendance mark command với idempotency/conflict metadata, FaceOps console, mobile face/offline attendance, final attendance linked to closing, controller/DTO/offline tests | Manager/teacher review-approve/dispute workflow, service-level IDOR tests cho session/vehicle scope, closed-session lock UX trên web/mobile, offline conflict review screen, web/mobile E2E |
| EP15 | GPS/LBS tracker management và monitoring | Đã triển khai nhiều | 77% | HMAC telemetry, encrypted credential, MQTT ingest, location snapshot, SSE realtime, trail, ETA/route, alerts, assignment/replacement APIs, replacement preview, mobile tracking, tracking notification listener, DROPOFF closing sync | Remove unsafe default master secret, final secret grep, raw telemetry audit proof, missing-student latest-location integration, route/ETA production fallback |
| EP16 | Offline field operation | Một phần | 61% | `/api/v1/offline/sync` command envelope, attendance mark conflict metadata, incident create idempotency, checkpoint complete, tracker replacement, mobile offline outbox migration/retry, offline face templates, offline tests targeted pass | Offline conflict review UI, media offline sync, broader duplicate/conflict tests, product-level sync status UX |
| EP17 | Incident và emergency management | Một phần | 69% | Incident backend/web/mobile, evidence upload/attach, mobile attach evidence screen, missing-student tracker snapshot, manual/auto escalation, incident stats, notification listeners, tracking incident outbox, targeted incident tests | Dedicated emergency command center, escalation fallback/ack, latest-location timeline UX, mobile evidence UX hardening, E2E |
| EP18 | Media moderation và livestream management | Đã triển khai nhiều | 80% | Media upload/review/S3 admin, media moderation/hidden/face processed events, LiveKit session/view/replay, replay player/history, parent/guide mobile integration, recording retention proof, live/replay viewer audit, S3 key hardening, Supabase schema compatibility, targeted media/livestream tests pass | Guide/teacher/media scoped access UX, production egress/retention job proof, web/mobile replay E2E |
| EP19 | Invoice, payment và refund management | Mỏng / thiếu | 5% | `management/invoice` chỉ có bounded-context folders `.gitkeep`; không thấy web invoice pages | Invoice, payment record, refund/adjustment, audit/permission, web pages, tests |
| EP20 | Admin, security và system policy management | Đã triển khai nhiều | 72% | Admin dashboard, user/roles/sessions/audit/system/retention pages, admin controllers, media/AI/admin policy pages, permission catalog | Notification policy admin, integration health, security regression suite, cleanup docs mentioning observer if needed |

Tổng hợp theo nhóm:

| Nhóm | Epic | Số lượng |
| --- | --- | ---: |
| Đã triển khai nhiều | EP01, EP02, EP03, EP12, EP14, EP15, EP18, EP20 | 8 |
| Một phần | EP04, EP05, EP06, EP08, EP09, EP10, EP11, EP13, EP16, EP17 | 10 |
| Mỏng / thiếu | EP19 | 1 |
| Không áp dụng / đã gộp scope | EP07 | 1 |

## 5. Các phần đã hoàn thiện rõ trong code

Nền tảng backend tương đối mạnh:

- Spring Boot API có security, JWT, OAuth client, Redis, S3, Elasticsearch, MQTT/Kafka dependencies, LiveKit, Firebase Admin optional, OpenAPI.
- Có common response/error model và global exception handling.
- Nhiều feature module đã theo layering controller-service-repository.

Các mảng đã triển khai hoặc triển khai đáng kể:

- Identity/authentication: register, OTP, login, Google login, refresh/session/logout, profile, anonymization.
- Admin/security: account management, role/permission management, audit log, sessions, schools, system policies, retention policies.
- Public content: landing, public packages, blog list/detail, app distribution metadata.
- Catalog/resource: destination, activity, tour package, tour guide, transport provider, vehicle, tracker.
- Booking và contract: school rep booking request/status/proposal review, sales queue/proposal/offline booking/contract upload, tour manager contract review.
- Roster import: booking-scoped import, accompanying adult roster, privacy model, PII-free audit events, tests và status doc.
- Parent/authorization: guardian invitations, field-adult invitations, invitation activation, parent-child linking, authorization record và consent gate.
- Operation planning: queue/workspace/review, vehicles/prep tasks/checkpoints, guide/tracker/student assignment, ready validator, state machine tests, insurance docs.
- Tour closing WF5: final attendance gate, handover gate, GPS device return/inspection, incident refresh, complete, report generate/export/approve/reject, feedback.
- Parent dashboard: linked children, active tour cards, trip-link OTP, approved media gallery, tour history, route map dialog và face enrollment dialog.
- Tracking: telemetry ingestion, HMAC signature validation, GPS device credential/QR, location snapshot, SSE realtime, ETA/route, trail, assignments, replacement/admin pages, tracking alerts to notification.
- Attendance/face/offline: active tour APIs, session start/override/close/results, offline attendance sync, face vector/enrollment, web FaceOps console, mobile face/offline attendance.
- Notification: in-app inbox, unread count, SSE stream, web bell/popover, mobile notification inbox, mobile SSE, FCM device token registration, optional Firebase push.
- Incident/media/livestream: incident creation/review/statistics, evidence upload/attach, manual/auto escalation, media upload/moderation/S3 admin, LiveKit viewing/replay, recording retention metadata và viewer audit.
- AI assistant: public/admin config, knowledge chunks, RAG/vector store, role-isolated data tools, query rate limit theo account/IP, guardrail/service tests.

## 6. Gap và rủi ro chính

### P0 - Blocker cho MVP/UAT an toàn

1. Notification safety pipeline chưa đủ chắc cho cảnh báo khẩn cấp.
   - Bằng chứng: đã có in-app/SSE/FCM, nhưng FCM optional và best-effort; chưa thấy email/SMS fallback, retry scheduler, delivery ack/fallback tracker và template/policy admin đầy đủ.
   - Ảnh hưởng SRS: EP04, EP17; cảnh báo an toàn vẫn rủi ro nếu người dùng không mở app/web hoặc FCM fail.

2. Document workflow còn thiếu.
   - Bằng chứng: `features/document` backend và web `features/document` chỉ có `.gitkeep`; web route `/documents` vẫn dùng `ModulePlaceholderPage`.
   - Ảnh hưởng SRS: EP05, EP08, EP09; parent/school/teacher readiness phụ thuộc phần này.

3. Field mobile flow vẫn cần khóa end-to-end.
   - Bằng chứng: đã có active tour, itinerary, attendance, incident evidence, tracking/replacement offline outbox và closing, nhưng còn thiếu pre/end checklist đầy đủ, manual headcount/handover UX hoàn chỉnh, checklist evidence và field E2E.
   - Ảnh hưởng SRS: EP13, EP14, EP16, EP17.

4. Emergency command center chưa thành product flow riêng.
   - Bằng chứng: incident management/statistics, escalation, missing-student và notification đã có; chưa thấy dedicated emergency command center với timeline, latest location, escalation SLA, ack và fallback notification.
   - Ảnh hưởng SRS: EP17, EP04, EP15.

5. MVP E2E evidence còn thiếu.
   - Bằng chứng: backend có 126 test files, nhưng web có 11, mobile có 16; chưa thấy E2E phủ school -> sales -> tour manager -> operator -> guide/teacher -> parent.
   - Ảnh hưởng: khó chứng minh demo/UAT ổn định dù nhiều module đã có code.

### P1 - Hardening và hoàn thiện

1. Thay placeholder routes và mock/dev data.
   - Placeholder web: `/schedule`, `/documents`, `/teachers`, `/messages`.
   - FaceOps console vẫn có mock checkpoint/media fallback cần rà soát trước production.

2. Attendance đã có luồng vận hành khá rõ nhưng thiếu review/lock hardening.
   - Đã có API active tour/student/checkpoint/session, start/override/close/results, offline sync, FaceOps console và mobile face/offline attendance.
   - Còn thiếu workflow review cuối cho manager/teacher như approve/dispute/ghi nhận reason, UI khóa rõ khi session đã `CLOSED`, màn hình xử lý offline conflict, và test IDOR/service-level cho actor truy cập session/vehicle không thuộc scope.
   - Ảnh hưởng SRS: EP14, EP13, EP16; attendance demo chạy được nhưng chưa đủ bằng chứng production/UAT cho audit, authorization và E2E.

3. Offline sync đã tổng quát hơn nhưng chưa hoàn chỉnh product flow.
   - Đã có `/api/v1/offline/sync` command envelope cho attendance mark, incident create, checkpoint complete và tracker replacement; mobile outbox có retry/migration cho command mới.
   - Còn thiếu conflict review UI, media offline sync, trạng thái sync chi tiết trên mobile, broader duplicate/conflict regression và audit UX cho xử lý conflict.
   - Ảnh hưởng SRS: EP16, EP13, EP14, EP17.

4. Tour closing đã có code nhưng cần hardening.
   - Cần E2E cho mobile guide closing, web TM approval, report export, device return, incident unresolved gate và operation plan complete.
   - Cần xác minh post-tour access policy: live tracking/stream/replay/media còn đúng retention và permission sau closure.

5. Tracking cần hardening bảo mật cuối.
   - Đã có HMAC/encrypted credential/ETA/replacement/offline replacement queue và missing-student tracker snapshot, nhưng cần xử lý default `app.tracking.master-secret`, secret scanning, raw telemetry audit proof và latest-location timeline UX.

6. General reporting/export vẫn thiếu.
   - WF5 closing có report export riêng, nhưng `management/report` vẫn chỉ có `.gitkeep`.
   - SRS WP10 còn cần report tổng hợp attendance/incident/tracking/operation ngoài closing checklist.

7. EP07 Observer đã bỏ khỏi scope role riêng.
   - Quyết định cập nhật: không tạo thêm `OBSERVER`; các use case giám sát/read-only dùng `TOUR_GUIDE` và `TEACHER`.
   - Việc còn lại chỉ là rà tài liệu/SRS/UI text nếu còn nhắc observer để đổi sang guide/teacher.

8. Payment/invoice/refund còn thiếu.
   - Bằng chứng: `management/invoice` chỉ có `.gitkeep`.
   - Nếu payment không cần cho MVP demo thì nên đánh dấu rõ là post-MVP, nhưng vẫn là gap với SRS đầy đủ.

9. Tăng test frontend và mobile.
   - Backend có 126 test files; web có 11; mobile có 16.
   - Cần thêm tests cho notification UI/SSE/FCM registration, field attendance offline, incident evidence, tour closing, livestream replay E2E, parent dashboard và tracking replacement.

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
- `tour-closing`

| Ưu tiên | Type | Summary đề xuất | Phạm vi | Acceptance Criteria |
| --- | --- | --- | --- | --- |
| P0 | Story | `[VK][EP04][BE/WEB/MOB] Complete emergency notification fallback, templates, retry and ack tracking` | Extend existing in-app/SSE/FCM notification module with template/policy, email/SMS fallback hooks, retry/ack state | Critical notification có template; fallback chạy khi không ack/thất bại; priority policy cấu hình được; tests phủ retry, read/ack, incident/missing-student/tracking events |
| P0 | Story | `[VK][EP05][WEB/BE] Complete document upload, review and authorization workflow` | Document backend, school review UI, parent document submission, authorization status/invalidation | Parent upload document; school approve/reject kèm reason; authorization scope lưu bất biến; RBAC/ownership tests pass |
| P0 | Story | `[VK][EP13][MOB/BE] Complete guide/teacher active-tour field workflow` | Pre-departure checklist, route progress, checkpoint update, manual headcount, end checklist, handover | Guide/teacher thấy assigned tours từ backend; mỗi field action persist; UI hiển thị sync/result state; không route MVP nào dùng placeholder |
| P1 | Story | `[VK][EP14][BE/WEB/MOB/QA] Harden attendance review, scope and session lock` | Manager/teacher review/approve-dispute, closed-session lock UI, vehicle/session ownership checks, offline conflict review, E2E | Actor ngoài assigned tour/vehicle không đọc/sửa được session; session `CLOSED` không override/sync ngoài rule cho phép; reviewer approve/dispute có audit reason; web/mobile E2E phủ start -> mark/face -> offline sync -> close -> review |
| P1 | Story | `[VK][EP16][BE/MOB] Harden offline sync conflict review, status UX and media sync` | Extend existing `/api/v1/offline/sync` command envelope, manager conflict review, mobile sync status, media/evidence offline sync | Attendance/incident/checkpoint/replacement sync idempotent; media/evidence action sync được hoặc có pending/error UX rõ; duplicate/conflict tests pass; reviewer xử lý conflict có audit |
| P0 | Story | `[VK][EP17][WEB/BE] Complete missing-student escalation and emergency command center` | Emergency web page, missing-student timer/escalation, last-known location context, notification fallback/ack integration | Critical alert có checkpoint/location/attendance/guide/group context; unresolved timer escalates; incident không thể bị normal user xóa; emergency timeline audit được |
| P0 | Task | `[VK][QA] Add E2E smoke for MVP school tour lifecycle` | Playwright/web + backend seed + mobile/manual script | Phủ school booking, sales proposal, contract review, roster import, operation plan, field attendance, tracking, incident, parent visibility, tour closing |
| P1 | Story | `[VK][EP11/WF5][BE/WEB/MOB] Harden tour closing checklist and report export` | Existing `tourclosing` API/UI/mobile flow, report export, device return, feedback, incident unresolved gate | Guide return devices and complete closing; TM approve/reject report; unresolved incident blocks completion; export permission/audit checked; tests pass |
| P1 | Story | `[VK][EP15][BE/MOB] Harden tracking production readiness` | Remove unsafe defaults, secret scanning, HMAC proof, raw telemetry audit, route/ETA fallback, replacement route | Invalid HMAC bị reject; raw device secret không xuất hiện trong QR/log/API thường; raw telemetry access được audit; replacement scanner và ETA degradation pass |
| P1 | Story | `[VK][EP20/WP10][BE/WEB] Implement general report export module` | Attendance/incident/tracking/operation report export, closure/post-tour access policy | Export kiểm soát permission và audit; live tracking/stream dừng theo closure/retention; report không chỉ nằm trong WF5 closing |
| P2 | Task | `[VK][DOC] Remove standalone observer scope from SRS/backlog references` | Update requirement/report references that still mention observer as a separate role | EP07 được ghi rõ là merged into `TOUR_GUIDE`/`TEACHER`; không tạo role/route/backlog observer riêng |
| P1 | Story | `[VK][EP19][BE/WEB] Implement invoice, payment and refund management` | Invoice/payment/refund backend và web pages | Tạo invoice/record payment/refund hoạt động với permission và audit log; report hiển thị payment status |
| P2 | Task | `[VK][WEB] Replace placeholder screens for school schedule, documents, teachers and messages` | `/schedule`, `/documents`, `/teachers`, `/messages` | Không route nào dùng trong MVP hiển thị placeholder; trạng thái empty/loading/error thật; permission gate giữ nguyên |
| P2 | Task | `[VK][QA] Raise frontend/mobile test coverage for critical flows` | Web RTL/Vitest, mobile Flutter widget/unit tests | Tests phủ auth refresh, notification, booking, roster, tracking, media, livestream, incident, parent dashboard, field flows, tour closing |

## 8. Thứ tự triển khai đề xuất

1. Hoàn thiện notification fallback/policy/ack vì incident, emergency, media và tracking phụ thuộc nó.
2. Hoàn thiện document/authorization UX vì parent, teacher, face, media, livestream và selected tracker visibility phụ thuộc phần này.
3. Khóa EP13 field workflow và EP16 offline conflict/status UX vì MVP active-tour demo phụ thuộc trực tiếp.
4. Hoàn thiện emergency command center và missing-student escalation với latest-location timeline/ack context.
5. Hardening tour closing WF5: mobile guide, web TM, report export, device return, unresolved incident gates.
6. Hardening tracking security/ETA/replacement.
7. Thêm MVP E2E và regression tests.
8. Quyết định EP19 payment/invoice thuộc MVP hay post-MVP.
9. Hoàn thiện general reporting/export trước UAT.

## 9. Nhật ký Jira

- Đã tạo Jira task: `SCRUM-120` - `[VK][DOC] Code vs SRS completion audit and remaining backlog`
  - URL: `https://su26sep490g70.atlassian.net/browse/SCRUM-120`
  - Type: `Task`
  - Status lúc tạo: `Idea`
- Đã comment vào planning dashboard: `SCRUM-29`
  - Comment ID: `10073`
  - URL: `https://su26sep490g70.atlassian.net/browse/SCRUM-29`
