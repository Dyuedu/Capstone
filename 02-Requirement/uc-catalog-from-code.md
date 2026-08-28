# Use case catalog — reverse-engineered from code

Nguồn: `ventourkid-api` controllers (gồm `TourCancellationController`), `BookingStateMachineImpl`, `OperationPlanStateMachineImpl`, `ventourkid-web/src/app/router.jsx`, `ventourkid-mobile/lib/app/router.dart`. Cập nhật theo luồng hủy chuyến muộn (ACCEPTED/CONFIRMED) và tách doanh thu Sales vs TM.

Quy tắc gom: **1 actor + 1 mục tiêu nghiệp vụ = 1 UC**. GET list/detail, OTP helper, autocomplete, reindex, demo không tách UC. CRUD cùng tài nguyên + activate/deactivate gộp thành “quản lý”. Chuyển trạng thái (claim / approve / lock / resolve…) tách UC.

**Không đưa vào catalog:** `DevToolsController`, `Map4dController`, `SearchController` reindex, `NotificationController.createDemo`, health/session internals.

---

## Actors (từ `AccountRole`)

| Actor | Kênh chính | Guard trong code |
|---|---|---|
| Guest | Web public | route ngoài `ProtectedRoute` |
| Parent | Mobile | `kMobileAllowedRoles` |
| Teacher | Mobile | `kMobileAllowedRoles` |
| Tour Guide | Mobile | `kMobileAllowedRoles` |
| School Representative | Web | `schoolOnly` / `SCHOOL_REPRESENTATIVE` |
| Sales Staff | Web | `BOOKING_*` / `CONTRACT_*` |
| Tour Operator Staff | Web | `OPERATIONPLAN_MANAGE` |
| Tour Manager | Web | `OPERATIONPLAN_APPROVE`, `CONTRACT_APPROVE`, `INCIDENT_MANAGE` |
| Admin | Web | `ACCOUNT_MANAGE`, `ROLE_MANAGE`, … |
| System | không UI | telemetry ingest, cascade booking status |

`WEB_PORTAL_ROLES` = Admin, Sales, School Rep, Tour Manager, Operator. `MOBILE_ONLY_ROLES` = Parent, Teacher, Tour Guide.

---

## Tóm tắt

| Nhóm | Số UC |
|---|---|
| AUTH — xác thực & hồ sơ | 6 |
| PUB — khách công khai | 8 |
| SCH — đại diện trường | 12 |
| SAL — sales | 13 |
| TM — quản lý tour | 12 |
| OPS — vận hành | 14 |
| CAT — danh mục | 5 |
| ADM — quản trị | 11 |
| PAR — phụ huynh | 12 |
| FLD — hiện trường (Guide/Teacher) | 12 |
| INC — sự cố back-office | 4 |
| MED — media vận hành | 3 |
| TRK — tracking | 4 |
| SYS — hệ thống | 2 |
| **Tổng** | **118** |

---

## AUTH — xác thực & hồ sơ

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| AUTH-01 | Guest / Parent | Đăng ký phụ huynh bằng OTP | Web `/register`, Mobile `/register-parent` | `AuthController.sendRegisterOtp`, `register` |
| AUTH-02 | Mọi user | Đăng nhập (mật khẩu hoặc Google) | Web `/login`, Mobile `/login` | `AuthController.login`, `googleLogin` |
| AUTH-03 | Mọi user | Đặt lại mật khẩu bằng OTP | Web `/forgot-password`, `/reset-password`; Mobile `/forgot-password` | `AuthController.sendPasswordResetOtp`, `resetPassword` |
| AUTH-04 | Mọi user đã login | Duy trì / kết thúc phiên | Web + Mobile | `session`, `refresh`, `logout` |
| AUTH-05 | Mọi user đã login | Xem và cập nhật hồ sơ | Web `/profile`, Mobile `/profile` | `ProfileController` GET/PATCH `/me/profile` |
| AUTH-06 | Mọi user đã login | Nhận và quản lý thông báo (in-app, SSE, push token) | Web `/notifications`, Mobile `/notifications` | `NotificationController` list/read/stream/device-tokens |

---

## PUB — khách công khai

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| PUB-01 | Guest | Xem landing, liên hệ, điều khoản, privacy | Web `/home`, `/contact`, `/privacy-policy`, `/terms-of-service` | `PublicContactController`; legal pages |
| PUB-02 | Guest | Tìm/lọc gói tour đã publish | Web `/tour-packages` | `PublicTourPackageController.search` |
| PUB-03 | Guest | Xem chi tiết gói tour đã publish | Web `/tour-packages/:id` | `PublicTourPackageController.findById` |
| PUB-04 | Guest | Đọc tin/blog đã publish | Web `/blog`, `/blog/:slug` | `PublicBlogController` |
| PUB-05 | Guest | Chat trợ lý AI (public) | Web `/ai-assistant` | `AiChatbotPublicController`, `AiConversationController`, `AiQueryController` |
| PUB-06 | Guest | Đăng ký tài khoản đại diện trường | Web `/register/school` | `SchoolRepresentativeRegistrationController.submitRegistration` + OTP |
| PUB-07 | Guest | Mở cổng tải app mobile | Web `/mobile-app` | `PublicAppDistributionController` |
| PUB-08 | Guest (token) | Ký consent qua link công khai (OTP) | Web `/consent/:token`, Mobile `/consent/:token` | `ParentConsentController.open/sendOtp/submit` |

---

## SCH — đại diện trường

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| SCH-01 | School Rep | Tạo yêu cầu đặt tour | `/school-rep/bookings/new`, `/school-rep/tours/:packageId/book` | `BookingController.create` (`TOUR_REQUEST_CREATE` / `BOOKING_MANAGE`) |
| SCH-02 | School Rep | Theo dõi danh sách và chi tiết booking | `/school-rep/bookings`, `/:id` | `BookingController.findAll/findById` |
| SCH-03 | School Rep | Chấp nhận đề xuất | `/school-rep/bookings/:id/proposal` | `BookingVersionController.accept`; SM `PROPOSAL_ACCEPTED` |
| SCH-04 | School Rep | Từ chối đề xuất | `/school-rep/bookings/:id/proposal` | `BookingVersionController.reject`; SM `PROPOSAL_REJECTED` |
| SCH-05 | School Rep | Hủy booking sớm (DRAFT / PENDING / IN_CONSULTATION) | booking detail | `BookingController.cancel`; SM `CANCEL` |
| SCH-06 | School Rep | Xem/review kế hoạch vận hành | `/school-rep/bookings/:id/plan` | `OperationPlanController.getByBooking` |
| SCH-07 | School Rep | Xác nhận roster | plan review | `OperationPlanController.confirmRoster` (`hasRole SCHOOL_REPRESENTATIVE`) |
| SCH-08 | School Rep | Theo dõi trạng thái consent của trường | school web | `ParentConsentController.schoolStatuses` |
| SCH-09 | School Rep | Xem media tour của trường | `/school-rep/media`, `/school-rep/tours/:tourId/media` | `TourMediaController.getTourTimeline` |
| SCH-10 | School Rep | Xem sự cố tour của trường | `/school-rep/incidents` | `IncidentController.listByTour` |
| SCH-11 | School Rep | Gửi đánh giá sau tour | booking/plan UI | `TourClosingController.submitFeedback` (`SCHOOL_REPRESENTATIVE`) |
| SCH-12 | School Rep | Xin hủy chuyến đã chốt (ACCEPTED / CONFIRMED) — xem quote & gửi yêu cầu | booking detail `TourCancellationPanel` mode `school` | `TourCancellationController.quote`, `request`, `listForBooking`; policy `TOUR_CANCELLATION` |

---

## SAL — sales

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| SAL-01 | Sales | Tạo booking hộ kênh offline (+ tạo trường quản lý) | `/sales/bookings/new` | `BookingController.create`; `ManagedSchoolController.create` |
| SAL-02 | Sales | Nhận (claim) booking | `/sales/bookings/:id` | `BookingController.claim`; SM `CLAIM` → `IN_CONSULTATION` |
| SAL-03 | Sales | Từ chối nhận booking | booking detail | `BookingController.decline` |
| SAL-04 | Sales | Ghi nhận trường từ chối đề xuất (offline) | booking detail | `BookingController.recordRejection` |
| SAL-05 | Sales | Soạn và gửi đề xuất | `/sales/bookings/:id/proposal/new` | `BookingVersionController.createProposal`; SM `PROPOSAL_CREATED` |
| SAL-06 | Sales | Soạn hợp đồng, đính file đã ký, chốt số tiền | `/sales/bookings/:id/contract/upload` | `ContractController.createDraft`, `attachSignedFile`, `confirmAmounts` |
| SAL-07 | Sales | Gửi hợp đồng đi duyệt | `/sales/contracts/:contractId/submit` | `ContractController.submitReview` |
| SAL-08 | Sales | Hoàn tất hợp đồng đã ký (confirm tour) | contract UI | `ContractController.finalizeSignedContract`; SM `TOUR_CONFIRMED` |
| SAL-09 | Sales | Tái tạo hợp đồng từ template / xuất file | contract UI | `regenerateFromActiveTemplate`, `export` |
| SAL-10 | Sales | Xem doanh thu hợp đồng (closed-won; gồm hợp đồng hủy muộn đã ghi nhận) | `/sales/contract-revenue` | `ContractController.listRevenue` / `ContractServiceImpl.listRecognizedRevenue` (`TOUR` / `CLOSED_WON_CANCELLED`) |
| SAL-11 | Sales | Xem analytics kinh doanh (doanh số vẫn đếm confirmed sau hủy muộn; “thu từ hủy” tham chiếu) | `/sales/analytics` | `AnalyticsController` overview/revenue/tour-status; `AnalyticsService` |
| SAL-12 | Sales | Hủy booking sớm (DRAFT / PENDING / IN_CONSULTATION) | booking detail | `BookingController.cancel`; SM `CANCEL` |
| SAL-13 | Sales | Xin hủy chuyến đã chốt hộ nhà trường — quote & gửi yêu cầu | booking detail `TourCancellationPanel` mode `sales` | `TourCancellationController.quote`, `request`, `listForBooking` |

---

## TM — quản lý tour

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| TM-01 | Tour Manager | Chuyển booking sang sale khác | `/tour-manager/sales-workload` | `BookingController.reassign` |
| TM-02 | Tour Manager | Gán sale cho booking | booking queue | `BookingController.assign` |
| TM-03 | Tour Manager | Xuất bản template hợp đồng (version immut.) | `/tour-manager/contract-templates` | `ContractTemplateController.publish` |
| TM-04 | Tour Manager | Xem khối lượng việc sales | `/tour-manager/sales-workload` | `BookingController.listTransferHistory`, `listAssignableSales` |
| TM-05 | Tour Manager | Gán operator cho kế hoạch vận hành | review queue | `OperationPlanController.assign` |
| TM-06 | Tour Manager | Duyệt kế hoạch vận hành | `/tour-manager/operation-plans/:id/review` | `review` APPROVE; SM `APPROVE` → `APPROVED` |
| TM-07 | Tour Manager | Trả kế hoạch về operator | review page | `review` RETURN; SM `RETURN` → `PLANNING` |
| TM-08 | Tour Manager | Xác minh chứng từ bảo hiểm | opplan workspace | `OperationPlanInsuranceController.verify` |
| TM-09 | Tour Manager | Xem analytics vận hành (doanh thu tour loại trừ `TERMINATED`; + thu từ hủy = paid − refund) | `/tour-manager/analytics` | `AnalyticsController.tourManagerDailyOps`, `feedback`; `AnalyticsService` + `tour_cancellations` EXECUTED |
| TM-10 | Tour Manager | Xem / duyệt báo cáo sau tour | `/tour-manager/post-tour-reports` | `TourClosingController.approveReport` / `rejectReport` |
| TM-11 | Tour Manager | Xem chi tiết báo cáo đóng tour | `/tour-manager/operation-plans/:id/post-tour-report` | `exportReport`, `get` settlement |
| TM-12 | Tour Manager / Admin | Duyệt hàng đợi hủy chuyến đã chốt — từ chối hoặc thực thi (booking → CANCELLED, contract → TERMINATED, hủy plan nếu chưa chạy) | `/tour-manager/tour-cancellations`; booking detail mode `manager` | `TourCancellationController.listOpenRequests`, `reject`, `execute`; SM `TOUR_CANCELLED`; `OperationPlanService.cancel` |

---

## OPS — nhân viên vận hành

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| OPS-01 | Operator | Claim kế hoạch vận hành | `/operator/operation-plans` | `OperationPlanController.claim`; SM `CLAIM` → `PLANNING` |
| OPS-02 | Operator | Soạn kế hoạch (hạng mục, xe, checkpoint, prep task) | `/operator/operation-plans/:id` | `OperationPlanItemController`, `OperationVehicleController`, checkpoints, `OperationPrepTaskController` |
| OPS-03 | Operator | Gán HDV vào xe / placement | workspace tab | `assignGuide`, `placeGuide`, `clearGuidePlacement`; `guideAssignmentBoard` |
| OPS-04 | Operator | Phân học sinh và người đi kèm vào xe | workspace | `assignStudentVehicle`, `assignAccompanyingVehicle` |
| OPS-05 | Operator | Upload chứng từ bảo hiểm | workspace | `OperationPlanInsuranceController.upload` |
| OPS-06 | Operator | Gửi kế hoạch đi duyệt | workspace | `submit`; SM `SUBMIT` → `IN_REVIEW` |
| OPS-07 | Operator / TM | Khóa kế hoạch (READY) | workspace | `lock`; SM `LOCK` → `READY` |
| OPS-08 | Operator / TM | Khóa roster | workspace | `lockRoster` |
| OPS-09 | Operator / TM | Phát gói consent | workspace | `ParentConsentController.dispatch` |
| OPS-10 | Operator / School Rep | Mời phụ huynh | roster | `ParentInvitationController.invite/resend` |
| OPS-11 | Operator | Mời người lớn đi kèm hiện trường | roster | `AccompanyingFieldInvitationController.invite/resend` |
| OPS-12 | Operator / School Rep | Import và CRUD roster (học sinh, y tế, accompanying, HDV plan) | `/students`, booking roster | `RosterController` import/CRUD/medical/accompanying |
| OPS-13 | Operator / TM | Bắt đầu tour | workspace | `start`; SM `START` → `IN_PROGRESS` (cascade booking `ONGOING`) |
| OPS-14 | Operator / TM | Đóng tour (điểm danh cuối, sinh báo cáo, quyết toán) | workspace / closing | `TourClosingController` readyCheck/final-attendance/complete/generateReport; `TourSettlementController.upsert` |

---

## CAT — danh mục sản phẩm

Actor thực tế = tài khoản có `*_MANAGE` (seed thường Admin / Operator / TM — permission-only trên web).

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| CAT-01 | Staff (`DESTINATION_MANAGE`) | Quản lý điểm đến (tạo/sửa/activate/deactivate) | `/management/destinations` | `DestinationController` |
| CAT-02 | Staff (`ACTIVITY_MANAGE`) | Quản lý hoạt động | `/management/activities` | `ActivityController` |
| CAT-03 | Staff (`TOURPACKAGE_MANAGE`) | Quản lý gói tour (CRUD, lịch trình, ảnh, tag, publish/deactivate/archive) | `/management/tour-packages` | `TourPackageController` |
| CAT-04 | Staff (`TOURGUIDE_MANAGE`) | Quản lý danh mục hướng dẫn viên | `/management/tour-guides` | `TourGuideController` |
| CAT-05 | Staff (`BLOG_MANAGE`) | Quản lý bài blog (tạo/sửa/publish/archive) | `/management/blog-posts` | `BlogPostController`, `BlogMediaController` |

---

## ADM — quản trị

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| ADM-01 | Admin | Tạo / khóa / mở / đổi role tài khoản nhân sự | `/management/users` | `AccountAdminController` |
| ADM-02 | Admin | Phân quyền theo role | `/management/roles` | `AdminManagementController.updateRolePermissions` |
| ADM-03 | Admin | Xem audit log | `/management/audit-logs` | `listAuditLogs` |
| ADM-04 | Admin | Xem và thu hồi phiên đăng nhập | `/management/sessions` | `listSessions`, `revokeSession` |
| ADM-05 | Admin | Quản lý trường đã đăng ký | `/management/schools` | `listSchools`; `ManagedSchoolController.search` |
| ADM-06 | Admin | Sửa chính sách hệ thống (gồm `TOUR_CANCELLATION` — band hoàn tiền Điều 12) | `/management/system-policies` | `updateSystemPolicy`; seed `SystemPolicyBootstrapRunner` / Flyway `V113` |
| ADM-07 | Admin | Cấu hình trang liên hệ | `/management/contact-site` | `AdminContactConfigController` |
| ADM-08 | Admin | Quản lý chatbot AI (config, FAQ, knowledge, reindex) | `/management/ai-assistant`, `/management/ai-knowledge-chunks` | `AiChatbotAdminController` |
| ADM-09 | Admin | Quản lý kho media S3 | `/management/media` | `S3AdminController` |
| ADM-10 | Admin / moderator | Kiểm duyệt media | `/management/media-review` | `TourMediaController.getReviewQueue`, `moderate` |
| ADM-11 | Admin | Quản lý chính sách lưu trữ dữ liệu | `/management/retention-policies` | `listRetentionPolicies`, `updateRetentionPolicy` |

---

## PAR — phụ huynh

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| PAR-01 | Guest (invite token) | Nhận lời mời và đặt mật khẩu | Mobile `/invite/:token`, `/invite/set-password`; Web `/invite/:token` | `InvitationActivationController.accept`, `setPassword` |
| PAR-02 | Parent | Liên kết con với chuyến đi (OTP) | Mobile parent dashboard | `ParentChildController.sendTripLinkOtp`, `verifyTripLinkOtp` |
| PAR-03 | Parent | Xem danh sách con, tour hiện tại, lịch sử | `/parent/dashboard`, `/parent/tour-history` | `getLinkedChildren`, `getCurrentTour`, `getTourHistory` |
| PAR-04 | Parent | Cập nhật ghi chú y tế của con | parent dashboard | `upsertMedicalNote` |
| PAR-05 | Parent | Ủy quyền điểm danh khuôn mặt | parent dashboard | `authorizeFaceAttendance` |
| PAR-06 | Parent | Gửi consent chuyến đi (OTP) | parent dashboard | `submitTripConsents`, `sendTripConsentOtp` |
| PAR-07 | Parent | Đăng ký / cập nhật mẫu khuôn mặt | `/face-enroll` | `submitFaceSample`, `uploadFaceSample`; `FaceVectorController.enroll*` |
| PAR-08 | Parent | Xem media đã duyệt của con | `/newsfeed`, `/media/timeline` | `getApprovedMedia`; `TourMediaController.getTourTimeline` |
| PAR-09 | Parent | Xem sự cố liên quan con | (API; màn mobile child-incident chưa có route đầy đủ) | `IncidentController.listByStudent` (`INCIDENT_VIEW_CHILD`) |
| PAR-10 | Parent | Gửi đánh giá sau tour | `/parent/feedback` | `TourClosingController.submitFeedback` (`PARENT`) |
| PAR-11 | Parent | Xem vị trí / tiến độ tour của con | `/tracking/:operationPlanId` | `TrackingOperationController.snapshot/locations` |
| PAR-12 | Parent (đi kèm) | Upload media tour | `/media/timeline` | `TourMediaController.uploadAsAccompanyingParent`, `uploadBatch` |

---

## FLD — hiện trường (Tour Guide + Teacher)

Cùng permission `ATTENDANCE_OPERATE` / field incident. Mobile chặn attendance + allergy alerts nếu không phải `TOUR_GUIDE` hoặc `TEACHER`.

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| FLD-01 | Guide, Teacher | Xem dashboard và lịch trình hiện trường | `/guide/dashboard`, `/teacher/dashboard`, `/guide/itinerary` | `AttendanceSessionController.getActiveTourItinerary` |
| FLD-02 | Guide, Teacher | Điểm danh (thủ công / khuôn mặt, online / offline) | `/attendance/offline`, history | `startSession`, `closeSession`, `overrideRecord`, `captureAttendance*`; `OfflineSyncController.syncOffline` |
| FLD-03 | Guide, Teacher | Ghi nhận sĩ số thực tế | `/guide/actual-headcount` | `submitActualHeadcount` |
| FLD-04 | Teacher (route), Guide (API) | Xác nhận kiểm xe bằng OTP | `/teacher/vehicle-inspection` | `sendVehicleInspectionOtp`, `confirmVehicleInspection` |
| FLD-05 | Guide, Teacher | Hoàn thành checkpoint / xác nhận tới nơi | itinerary | `completeCheckpoint`, `confirmManualArrival` |
| FLD-06 | Guide, Teacher | Xem cảnh báo dị ứng thực phẩm | `/field/food-allergy-alerts` | `listFoodAllergyAlerts` |
| FLD-07 | Guide, Teacher | Báo cáo sự cố + đính kèm bằng chứng | `/incident/create`, `/:id/evidence` | `IncidentController.create`, `attachEvidence`, `uploadEvidenceFile` |
| FLD-08 | Guide, Teacher | Báo học sinh thất lạc và xem bản đồ tìm kiếm | `/incident/missing`, `/incident/:id/search-map` | `missingStudent`, context/candidates/snapshot |
| FLD-09 | Guide, Teacher | Resolve sự cố tại hiện trường | incident detail | `IncidentController.resolve` |
| FLD-10 | Guide, Teacher | Upload / xem timeline media, like, comment | `/media/timeline`, `/newsfeed` | `upload*`, `toggleLike`, `addComment` |
| FLD-11 | Guide, Teacher | Tham gia đóng tour | `/closing` | `TourClosingController.readyCheck`, `confirmFinalAttendance` |
| FLD-12 | Teacher | Gửi đánh giá sau tour | `/teacher/feedback` | `submitFeedback` (`TEACHER` / `HOMEROOM_TEACHER`) |

---

## INC — sự cố back-office

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| INC-01 | TM, Operator, Admin | Xem hàng đợi sự cố | `/tour-manager/incidents` | `IncidentManagementController.list` |
| INC-02 | TM (`INCIDENT_MANAGE`) | Acknowledge sự cố | incident mgmt | `acknowledge`; `OPEN → ACKNOWLEDGED` |
| INC-03 | TM (`INCIDENT_MANAGE`) | Escalate sự cố | incident mgmt | `escalate`; `ACKNOWLEDGED → ESCALATED` |
| INC-04 | TM (`INCIDENT_MANAGE`) | Resolve sự cố (kèm ghi chú) + xem thống kê | `/tour-manager/incidents/statistics` | `resolve`; `statistics` |

---

## MED — media vận hành (ngoài upload hiện trường)

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| MED-01 | Staff (`MEDIA_VIEW`) | Xem media tour phía staff | `/staff/media` | `TourMediaController.getTourTimeline` |
| MED-02 | Staff (`MEDIA_MODERATE`) | Ẩn / xóa media theo policy; retry face processing | media review | `hideByPolicy`, `deleteByPolicy`, `retryFaceProcessing` |
| MED-03 | Staff (`SEARCH_VIEW`) | Tìm ảnh học sinh / media | search UI | `SearchController.searchStudents`, `searchMedia` |

---

## TRK — tracking

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| TRK-01 | Staff (`TRACKING_VIEW`), Guide, Parent | Xem danh sách tour đang chạy và snapshot vị trí | Web `/tracking`; Mobile `/tracking`, `/tracking/:id` | `TrackingOperationController.operations/snapshot/locations`; `TrackingRealtimeController` |
| TRK-02 | Staff | Claim ca giám sát tracking | tracking page | `TrackingOperationController.claim` |
| TRK-03 | Staff | Acknowledge / resolve cảnh báo GPS | tracking page | `TrackingAlertController.acknowledgeAlert`, `resolveAlert` |
| TRK-04 | Guide / Staff | Báo cáo mất tín hiệu GPS | tracking | `reportGpsGap` |

---

## SYS — hệ thống (không phải người dùng cuối)

| ID | Actor | Mục tiêu | Kênh | Bằng chứng |
|---|---|---|---|---|
| SYS-01 | Device / System | Thu thập telemetry GPS | không UI | `TelemetryController.ingestTelemetry`, `ingestBatch` |
| SYS-02 | System | Đồng bộ booking khi plan start/complete; hết hạn grant hiện trường | không UI | `OperationPlanStateMachineImpl.syncBooking`; `tripFieldGrantService.expireAllForPlan` |

---

## State machine → UC

### Booking (`BookingStateMachineImpl`)

```
DRAFT --SUBMIT--> PENDING                 School Rep, Sales
PENDING --CLAIM--> IN_CONSULTATION        Sales, TM, Admin, SYSTEM
IN_CONSULTATION --PROPOSAL_CREATED--> PROPOSAL_SENT   Sales
PROPOSAL_SENT --PROPOSAL_ACCEPTED--> ACCEPTED         School Rep, Sales
PROPOSAL_SENT --PROPOSAL_REJECTED--> IN_CONSULTATION  School Rep, Sales
PROPOSAL_SENT --PROPOSAL_EXPIRED--> IN_CONSULTATION   SYSTEM
ACCEPTED --TOUR_CONFIRMED--> CONFIRMED    Sales
CONFIRMED --TOUR_STARTED--> ONGOING       SYSTEM (cascade từ plan START)
ONGOING --TOUR_COMPLETED--> COMPLETED     SYSTEM (cascade từ plan COMPLETE)
DRAFT|PENDING|IN_CONSULTATION --CANCEL--> CANCELLED   School Rep, Sales, TM   (hủy sớm)
ACCEPTED|CONFIRMED --TOUR_CANCELLED--> CANCELLED      TM, Admin (qua TourCancellationService.execute)
```

**Contract (độc lập booking):** `DRAFT → PENDING_REVIEW → APPROVED_FOR_SIGNING → SIGNED`; hủy muộn: `SIGNED → TERMINATED` (`ck_contracts_status` + Flyway `V114`).

### Tour cancellation lifecycle (`TourCancellationStatus`)

```
REQUESTED → REJECTED
REQUESTED → EXECUTED   (TM/Admin execute; có thể execute trực tiếp không qua request)
```

Quote / band: `TourCancellationPolicyCalculator` (GTE14 / D7_13 / D3_6 / LT3 + OPERATOR_FAULT / FORCE_MAJEURE).

### Operation plan (`OperationPlanStateMachineImpl`)

```
PENDING_PLANNING --CLAIM--> PLANNING
PLANNING --SUBMIT--> IN_REVIEW
IN_REVIEW --RETURN--> PLANNING
IN_REVIEW --APPROVE--> APPROVED
APPROVED --LOCK--> READY
READY --START--> IN_PROGRESS
IN_PROGRESS --COMPLETE--> COMPLETED
* --CANCEL--> CANCELLED   (đến READY; service `OperationPlanService.cancel` — gọi từ hủy chuyến muộn; không có HTTP endpoint riêng trên OperationPlanController)
```

### Incident (`IncidentStatus`)

```
OPEN → ACKNOWLEDGED → ESCALATED → RESOLVED → CLOSED
OPEN → RESOLVED   (field hoặc low severity)
```

---

## Gap phát hiện từ code

1. **Hủy operation plan qua HTTP riêng:** `OperationPlanServiceImpl.cancel()` **đã có** và được gọi từ `TourCancellationService.execute`; **không** có endpoint `cancel` trên `OperationPlanController` (chỉ hủy gián tiếp khi thực thi hủy chuyến muộn).
2. **PAR-09** (xem sự cố theo con): API có `GET /incidents/by-student/{id}`, mobile `routes.dart` ghi TODO màn `ChildIncidentReportScreen`.
3. **Vehicle inspection:** API dùng chung `ATTENDANCE_OPERATE`; mobile chỉ expose route `/teacher/vehicle-inspection`.
4. **HOMEROOM_TEACHER** xuất hiện ở `submitFeedback` nhưng **không có trong `AccountRole`**.
5. Không có controller riêng cho tracker device registry / transport provider — tracking đi qua `Tracking*Controller` + `OperationVehicleController`.
6. **Hủy muộn vs hủy sớm:** School/Sales chỉ `request` (không `execute`); chỉ TM/Admin thực thi. Booking đã `ONGOING`/`COMPLETED` không nằm trong `TOUR_CANCELLED`.

---

## Map nhanh actor → UC chính

| Actor | UC |
|---|---|
| Guest | AUTH-01, PUB-01…08, PAR-01 |
| School Rep | SCH-01…12, OPS-10, OPS-12 |
| Sales | SAL-01…13 |
| Tour Manager | TM-01…12, INC-01…04, OPS-07/08/13/14 |
| Operator | OPS-01…14, CAT-*, TRK-*, MED-* |
| Admin | ADM-01…11, CAT-*, TM-12 |
| Parent | PAR-01…12 |
| Tour Guide | FLD-01…11, TRK-01/04 |
| Teacher | FLD-01…12 |
| System | SYS-01, SYS-02 |
