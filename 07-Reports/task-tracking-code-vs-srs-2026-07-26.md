# Theo dõi công việc - Đối chiếu code với SRS

Ngày tạo: 2026-07-26  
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

- Chưa chạy toàn bộ test suite backend/web/mobile trong lần audit này.
- Không start Docker hoặc PostgreSQL local, theo instruction của dự án: dùng Supabase, không chạy Postgres Docker.
- Các tỷ lệ bên dưới là ước lượng dựa trên bằng chứng tĩnh trong code: controller/service/page/route/test đã có, placeholder, TODO và bounded context còn rỗng.

Ghi chú trạng thái git:

- Trước khi audit đã có sẵn thay đổi chưa commit trong các file:
  - `05-Development/ventourkid-mobile/lib/features/guide/presentation/views/guide_dashboard_page.dart`
  - `05-Development/ventourkid-mobile/lib/features/media/data/datasources/media_remote_data_source.dart`
  - `05-Development/ventourkid-mobile/lib/features/media/presentation/views/media_timeline_page.dart`
  - `05-Development/ventourkid-mobile/lib/features/parent/presentation/views/parent_dashboard_page.dart`

## 2. Ảnh chụp nhanh hiện trạng code

| Khu vực | Bằng chứng tĩnh | Số lượng / ghi chú |
| --- | --- | --- |
| Backend main Java files | `05-Development/ventourkid-api/src/main/java` | 754 files |
| Backend controllers | `*Controller.java` | 57 controllers |
| Backend tests | `src/test/java/**/*Test.java` | 95 test files |
| Web pages/screens | `*Page.jsx`, `*Page.tsx`, `*Screen.jsx`, `*Dashboard.jsx` | 79 page/screen files |
| Web tests | `*.test.js`, `*.test.jsx`, `*.test.ts`, `*.test.tsx` | 11 test files |
| Mobile screens | `*_page.dart`, `*_screen.dart` | 26 screen/page files |
| Mobile tests | `05-Development/ventourkid-mobile/test/**/*.dart` | 10 test files |
| Màn hình mobile theo SRS | SRS section 3.2 | 50 màn hình |
| Màn hình web theo SRS | SRS section 3.3 | 49 màn hình |

## 3. Ước lượng mức độ hoàn thiện tổng thể

Ước lượng tĩnh:

- Hoàn thiện toàn bộ SRS: khoảng 50-55%.
- Luồng MVP demo từ yêu cầu tour đến giám sát tour đang chạy: khoảng 60%.
- Phần còn lại: khoảng 40% để có MVP demo đủ tin cậy, khoảng 45-50% để phủ toàn bộ SRS.

Lý do chưa thể đánh giá cao hơn:

- Backend đã có nhiều module lớn: auth, booking, roster, operation planning, tracking, media, livestream, incident, AI và admin.
- Web có độ phủ route/page rộng, nhất là admin/sales/school/operator/resource management.
- Mobile có các flow MVP quan trọng, nhưng còn thiếu nhiều màn hình mobile theo SRS hoặc đang gộp vào dashboard.
- Một số bounded context vẫn gần như rỗng: notification, document, offline backend, invoice/payment, report/export.
- Một số màn hình còn là placeholder hoặc đang dựa vào mock/dev data.
- Test coverage mạnh nhất ở backend service; frontend/mobile và end-to-end evidence còn mỏng.

## 4. Ma trận độ phủ theo Epic

Chú giải:

- Đã triển khai nhiều: có code production ở nhiều layer, phần còn lại chủ yếu là hardening, test hoặc edge case.
- Một phần: có code quan trọng, nhưng thiếu một hoặc nhiều layer/flow cốt lõi.
- Mỏng / thiếu: chỉ có placeholder, mock, package rỗng hoặc chưa thấy implementation rõ.

| Epic | Nhóm yêu cầu | Trạng thái | Ước lượng hoàn thiện | Bằng chứng code | Việc chính còn lại |
| --- | --- | --- | ---: | --- | --- |
| EP01 | Public website và khám phá tour | Đã triển khai nhiều | 75% | Landing page, public tour package list/detail, public blog, package management APIs/pages | Handoff contact/advice sang sales, kiểm chứng SEO/prerender, public inquiry, E2E |
| EP02 | Authentication, profile và privacy | Đã triển khai nhiều | 75% | `AuthController`, `ProfileController`, `AnonymizationController`, web/mobile auth pages, auth tests | Facebook OAuth nếu vẫn bắt buộc, IDOR/security regression mạnh hơn, session/admin edge cases |
| EP03 | AI assistant và ranh giới trả lời | Đã triển khai nhiều | 70% | AI query/conversation/admin controllers, vector store, admin pages, tests | Bằng chứng audit đầy đủ, regression lọc dữ liệu nhạy cảm, kiểm chứng config/model production |
| EP04 | Notification management | Mỏng / thiếu | 15% | Web route `/notifications`; backend `features/notification` chưa có production files | Backend notification, template, priority/fallback, retry/ack tracker, push/email/SMS integration |
| EP05 | Parent portal, child linking và authorization | Một phần | 45% | `ParentChildController`, invitation controllers/services, mobile parent dashboard, profile cards | Màn hình nộp document riêng, review authorization, child/tour detail/history, bỏ fallback sample data |
| EP06 | Accompanying parent media và livestream | Một phần | 50% | Media upload, livestream token/session/replay code, parent livestream mobile/web viewer | Permission riêng cho accompanying parent, bằng chứng viewer audit, hardening consent/retention |
| EP07 | Observer read-only monitoring | Mỏng / thiếu | 10% | Chưa thấy screen/route riêng cho observer | UX observer, read-only tour progress, incident/media/livestream/attendance scoped views |
| EP08 | School booking, roster và feedback | Một phần | 60% | School booking pages, roster import backend/web, parent invitation API, roster tests | Feedback sau tour, xác nhận sĩ số cuối, teacher account request, document review workflow |
| EP09 | Teacher supervision | Mỏng / một phần | 25% | Mobile face attendance có tồn tại; teacher role redirect tới `/face-attendance` | Teacher dashboard, assigned tours/student list, medical info, document readiness, tracking/livestream/media scope |
| EP10 | Sales, proposal và contract management | Một phần | 65% | Sales booking queue/detail, create proposal, contract upload/submit, contract review, backend services/tests | Sales activity log, follow-up schedule, sales dashboard/performance, contract E2E và security tests |
| EP11 | Tour management và operation governance | Một phần | 55% | Resource management, contract review, operation plan review, incident management pages | Chiều sâu live ops, governance incident escalation, operation report review, audit coverage mạnh hơn |
| EP12 | Operation planning và tour package management | Một phần | 60% | Destination/activity/package CRUD, operation plan queue/workspace/review, op-plan services/tests | Nợ plan core red-gate, freeze/override, readiness gates đang tắt bằng feature flag một phần, UI depth |
| EP13 | Field tour guide operations | Một phần nhưng yếu | 35% | Mobile guide dashboard, face/offline attendance entry, incident list/create, media/livestream launch | State tour được assign thật, pre/end checklist, route progress/checkpoint update, manual headcount, handover |
| EP14 | Attendance management | Một phần | 50% | `AttendanceSessionController`, face ops console, mobile face attendance/offline attendance, tests | Tích hợp operation roster và authorization, session close/lock, review workflow, E2E |
| EP15 | GPS/LBS tracker management và monitoring | Một phần | 60% | Telemetry, location snapshot, assignment, realtime, trail, admin GPS pages, mobile tracking | Security grep cuối, bằng chứng HMAC/audit, route/ETA, mobile replacement route, missing-student snapshot |
| EP16 | Offline field operation | Mỏng / một phần | 20% | Mobile offline attendance page/outbox concept | Backend offline sync module, conflict detection/resolution, tracker replacement offline route, tests |
| EP17 | Incident và emergency management | Một phần | 45% | Incident backend/web/mobile, missing student mobile screen, incident stats | Emergency command center web, missing-student escalation timer, evidence attachment mobile, notification fallback |
| EP18 | Media moderation và livestream management | Một phần | 55% | Media upload/review/S3 admin, LiveKit session/view/replay, tests | Bằng chứng recording retention, observer/media access, viewer audit, hardening LiveKit recording production |
| EP19 | Invoice, payment và refund management | Mỏng / thiếu | 5% | `management/invoice` chỉ là bounded-context folders rỗng | Invoice, payment record, refund/adjustment, audit và permissions, web pages, tests |
| EP20 | Admin, security và system policy management | Đã triển khai nhiều | 70% | Admin dashboard, user/roles/sessions/audit/system/retention pages, admin controllers | Audit verification đầy đủ, integration health, notification policies, security regression suite |

Tổng hợp theo nhóm:

| Nhóm | Epic | Số lượng |
| --- | --- | ---: |
| Đã triển khai nhiều | EP01, EP02, EP03, EP20 | 4 |
| Một phần | EP05, EP06, EP08, EP10, EP11, EP12, EP14, EP15, EP17, EP18 | 10 |
| Mỏng / thiếu | EP04, EP07, EP09, EP13, EP16, EP19 | 6 |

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
- Booking và contract: school rep booking request/status/proposal review, sales queue/proposal/contract upload, tour manager contract review.
- Roster import: booking-scoped import, privacy model, PII-free audit events, tests và status doc.
- Operation planning: queue/workspace/review, vehicles/prep tasks/checkpoints, ready validator và state machine tests.
- Tracking: telemetry ingestion, GPS device registry, location snapshot, SSE realtime, assignments, replacement/admin pages.
- Attendance/face: attendance session API, face vector/enrollment, web FaceOps console, mobile face attendance/offline attendance.
- Incident/media/livestream: incident creation/review/statistics, media upload/moderation/S3 admin, LiveKit viewing/replay.
- AI assistant: public/admin config, knowledge chunks, RAG/vector store, guardrail/service tests.

## 6. Gap và rủi ro chính

### P0 - Blocker cho MVP

1. Backend notification còn thiếu.
   - Bằng chứng: `features/notification` không có production files.
   - Ảnh hưởng SRS: EP04, WP08; thiếu critical alert fallback và notification vận hành.

2. Document và authorization workflow chưa hoàn chỉnh.
   - Bằng chứng: web route `/documents` đang dùng `ModulePlaceholderPage`; backend `features/document` không có production files.
   - Ảnh hưởng SRS: EP05, EP08, EP09; parent/school/teacher readiness phụ thuộc phần này.

3. Field mobile flow chưa end-to-end.
   - Bằng chứng: guide dashboard dùng `_devTourId`; nhiều mobile screen theo SRS chưa có hoặc chưa được route.
   - Ảnh hưởng SRS: EP13, EP14, EP16, EP17.

4. Backend offline sync còn thiếu.
   - Bằng chứng: backend `features/offline` không có production files.
   - Ảnh hưởng SRS: EP16; offline attendance/tracker replacement/incident sync conflict handling chưa hoàn chỉnh.

5. Emergency command center và notification escalation chưa hoàn chỉnh.
   - Bằng chứng: incident code có tồn tại, nhưng web emergency command center và notification fallback pipeline chưa được implement.
   - Ảnh hưởng SRS: EP17, EP04.

6. Payment/invoice/refund còn thiếu.
   - Bằng chứng: `management/invoice` rỗng.
   - Ảnh hưởng SRS: EP19. Nếu payment không cần cho MVP demo thì nên đánh dấu rõ là post-MVP.

### P1 - Hardening và hoàn thiện

1. Thay placeholder routes và mock/dev data.
   - Placeholder web: `/schedule`, `/documents`, `/teachers`, `/messages`.
   - Dev placeholder mobile: guide dashboard dùng fixed tour id.
   - FaceOps web còn có mock checkpoint/media context.

2. Tăng test frontend và mobile.
   - Backend có 95 test files; web có 11; mobile có 10.
   - Chưa thấy E2E coverage cho luồng school -> sales -> tour manager -> operator -> field -> parent.

3. Tracking cần bằng chứng production readiness cuối.
   - Cần verify no raw device secret, HMAC validation, raw telemetry audit, route/ETA fallback, offline replacement, missing-student latest-location integration.

4. Reports/export/tour closure cần implement.
   - Backend `management/report` đang rỗng.
   - SRS WP10 yêu cầu report export, closure validator, monitoring stop, post-tour access policy.

5. Observer role chưa có product flow rõ.
   - Chưa thấy web/mobile screen riêng cho observer.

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
| P0 | Story | `[VK][EP04][BE] Implement notification dispatcher, templates, retry and fallback` | Backend notification module, event dispatcher, push/email/SMS fallback hooks, ack tracking | Notification events được lưu; critical fallback chạy khi không ack/thất bại; policy cấu hình được; test phủ priority và retry |
| P0 | Story | `[VK][EP05][WEB/BE] Complete document upload, review and authorization workflow` | Document backend, school review UI, parent document submission, authorization status/invalidation | Parent upload document; school approve/reject kèm reason; authorization scope lưu bất biến; RBAC/ownership tests pass |
| P0 | Story | `[VK][EP13][MOB] Complete guide/teacher active-tour field workflow` | Assigned tour state, pre-departure checklist, route progress, checkpoint update, headcount, handover | Không còn dev tour id; guide/teacher thấy assigned tours từ backend; mỗi field action persist và hiển thị sync/result state |
| P0 | Story | `[VK][EP16][BE/MOB] Implement offline sync and conflict resolution for field actions` | Offline queue contract, backend sync endpoint, dedup/conflict handling cho attendance, incident, tracker replacement | Offline actions tồn tại sau app restart; sync idempotent; có path manager conflict review; test phủ duplicate sync |
| P0 | Story | `[VK][EP17][WEB/BE] Complete missing-student escalation and emergency command center` | Emergency web page, missing-student timer/escalation, last-known location context, notification integration | Critical alert có checkpoint/location/attendance/guide/group context; unresolved timer escalate; incident không thể bị normal user xóa |
| P0 | Task | `[VK][QA] Add E2E smoke for MVP school tour lifecycle` | Playwright/web + backend seed + mobile/manual script | Phủ school booking, sales proposal, contract review, roster import, operation plan, field attendance, tracking, incident, parent visibility |
| P1 | Story | `[VK][EP15][BE/MOB] Harden tracking production readiness` | HMAC proof, no raw secret grep, raw telemetry audit, route/ETA, replacement route | Invalid HMAC bị reject; raw telemetry access được audit; mobile replacement scanner được route; route/ETA graceful degradation |
| P1 | Story | `[VK][EP19][BE/WEB] Implement invoice, payment and refund management` | Invoice/payment/refund backend và web pages | Tạo invoice/record payment/refund hoạt động với permission và audit log; report hiển thị payment status |
| P1 | Story | `[VK][EP20/WP10][BE/WEB] Implement report export and tour closure validator` | Attendance/incident/tracking/operation report export, closure gates, post-tour access policy | Tour không close nếu gate chưa pass; export kiểm soát permission và audit; live tracking/stream dừng sau closure |
| P1 | Story | `[VK][EP07][WEB] Add observer read-only tour monitoring` | Observer route, scoped tour progress, attendance/media/livestream/incident view | Observer chỉ đọc dữ liệu tour được authorized; không có mutation controls; viewer access được audit |
| P2 | Task | `[VK][WEB/MOB] Replace placeholder screens and remove mock/dev data` | Web placeholders, mobile dev tour id, FaceOps mock context | Không route nào dùng trong MVP hiển thị placeholder; không còn hardcoded demo tour id trong production path |
| P2 | Task | `[VK][QA] Raise frontend/mobile test coverage for critical flows` | Web RTL/Vitest, mobile Flutter widget/unit tests | Tests phủ auth refresh, booking, roster, tracking, media, livestream, incident, parent dashboard, field flows |

## 8. Thứ tự triển khai đề xuất

1. Hoàn thiện EP04 notification vì incident/emergency/media/tracking phụ thuộc nó.
2. Hoàn thiện EP05 document/authorization vì parent, teacher, face, media, livestream và selected tracker visibility phụ thuộc nó.
3. Hoàn thiện EP13/EP16 mobile field và offline sync vì MVP active-tour demo phụ thuộc trực tiếp.
4. Hoàn thiện EP17 emergency command center và missing-student escalation.
5. Hardening EP15 tracking.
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

