# Bao cao phan loai 114 Use Case theo transaction

## Ket luan

Tai lieu SRS liet ke **114 UC**. Theo evidence trong `Normal Flow`, **114/114 la Medium**, **0 Simple**, **0 Complex**. 113 UC dung normal-flow template co 4 transaction duoc tinh; UC-96 co flow cu the va co 5 transaction. Tong cong co **457 transaction duoc tinh**. Nhu vay, quy mo tai lieu la 114 Medium UC, cao hon 4,56-5,70 lan so voi yeu cau tuong duong 20-25 Medium UC cho nhom 4-5 thanh vien.

> Day la ket qua ve quy mo duoc tai lieu hoa, khong phai bang chung 114 UC co effort bang nhau hoac da hoan thanh.

## Quy tac dem va pham vi

- Nguon: `02-Requirement/Report3_Software_Requirement_Specification.docx`, doi chieu voi catalog va UC specifications tai `02-Requirement/_generated/` ma tai lieu lien ket.
- Mot transaction la thao tac nguoi dung/he thong voi man hinh/chuc nang hoac mot thao tac luu/tra du lieu. Khong dem rieng buoc hien thi validation rules, validation noi bo, hay optional side effects vi SRS khong dac ta chung thanh transaction doc lap.
- Nguong phan loai: Simple = 1-2; Medium = 3-7 (dung theo de bai); Complex = tu 8. De bai chi quy dinh Medium, nen nguong Simple/Complex la quy uoc doi xung va duoc neu ro.
- Mau chuan cua 113 UC: T1 mo chuc nang; T2 nhap/gui yeu cau; T3 validate va thuc thi operation; T4 luu ket qua hoac tra view/response. UC-96 duoc dac ta rieng: mo, capture, submit, upload/enrol, insert/return = 5 transaction.

## Tong hop

| Loai | Nguong transaction | So UC | Ty le |
|---|---:|---:|---:|
| Simple | 1-2 | 0 | 0% |
| Medium | 3-7 | 114 | 100% |
| Complex | >= 8 | 0 | 0% |
| **Tong** |  | **114** | **100%** |

## Danh muc UC va transaction

Quy uoc: cac dong chuan co T1 `Open`; T2 `Provide/submit`; T3 `Execute`; T4 `Persist/return`. Cot cuoi cho ten input va operation trich tu `Normal Flow` cua UC.

| UC | Use case | So transaction | Loai | Transaction duoc tinh |
|---|---|---:|---|---|
| UC-01 | Login | 4 | Medium | T1 Open; T2 Provide/submit `submit credentials`; T3 Execute `login(username, password)`; T4 Persist/return |
| UC-02 | Register | 4 | Medium | T1 Open; T2 Provide/submit `submit registration + OTP`; T3 Execute `register(request)`; T4 Persist/return |
| UC-03 | Google Login | 4 | Medium | T1 Open; T2 Provide/submit `Google ID token`; T3 Execute `googleLogin(idToken)`; T4 Persist/return |
| UC-04 | Refresh Session | 4 | Medium | T1 Open; T2 Provide/submit `refresh cookie / token`; T3 Execute `refresh(refreshToken)`; T4 Persist/return |
| UC-05 | Logout | 4 | Medium | T1 Open; T2 Provide/submit `logout`; T3 Execute `logout(refreshToken)`; T4 Persist/return |
| UC-06 | Reset Password | 4 | Medium | T1 Open; T2 Provide/submit `OTP + new password`; T3 Execute `resetPassword(request)`; T4 Persist/return |
| UC-07 | Update Profile | 4 | Medium | T1 Open; T2 Provide/submit `update profile fields`; T3 Execute `updateOwnProfile(accountId, request)`; T4 Persist/return |
| UC-08 | Request Account Anonymization | 4 | Medium | T1 Open; T2 Provide/submit `request anonymization`; T3 Execute `requestOwnAnonymization(accountId)`; T4 Persist/return |
| UC-09 | Approve Anonymization Request | 4 | Medium | T1 Open; T2 Provide/submit `approve anonymization request`; T3 Execute `approve(requestId, adminId)`; T4 Persist/return |
| UC-10 | Search Public Schools | 4 | Medium | T1 Open; T2 Provide/submit `search schools by keyword`; T3 Execute `search(query, pageable)`; T4 Persist/return |
| UC-11 | Submit School Representative Registration | 4 | Medium | T1 Open; T2 Provide/submit `submit school registration form`; T3 Execute `submitRegistration(request)`; T4 Persist/return |
| UC-12 | Verify School Representative Phone | 4 | Medium | T1 Open; T2 Provide/submit `submit phone OTP`; T3 Execute `verifyPhoneOtp(requestId, otp)`; T4 Persist/return |
| UC-13 | Create Booking | 4 | Medium | T1 Open; T2 Provide/submit `create booking`; T3 Execute `create(req, actor)`; T4 Persist/return |
| UC-14 | Claim Booking | 4 | Medium | T1 Open; T2 Provide/submit `claim booking from queue`; T3 Execute `claim(id, actor)`; T4 Persist/return |
| UC-15 | Decline Booking | 4 | Medium | T1 Open; T2 Provide/submit `decline booking`; T3 Execute `decline(id, actor)`; T4 Persist/return |
| UC-16 | Cancel Booking | 4 | Medium | T1 Open; T2 Provide/submit `cancel booking with reason`; T3 Execute `cancel(id, reason, actor)`; T4 Persist/return |
| UC-17 | Create Booking Version Proposal | 4 | Medium | T1 Open; T2 Provide/submit `create version proposal`; T3 Execute `createProposal(bookingId, request, actor)`; T4 Persist/return |
| UC-18 | Accept Booking Version | 4 | Medium | T1 Open; T2 Provide/submit `accept proposed version`; T3 Execute `accept(id, actor)`; T4 Persist/return |
| UC-19 | Reject Booking Version | 4 | Medium | T1 Open; T2 Provide/submit `reject proposed version`; T3 Execute `reject(id, reason, actor)`; T4 Persist/return |
| UC-20 | Create Contract | 4 | Medium | T1 Open; T2 Provide/submit `create contract draft`; T3 Execute `createDraft(bookingVersionId, actor)`; T4 Persist/return |
| UC-21 | Upload Signed Contract | 4 | Medium | T1 Open; T2 Provide/submit `upload signed PDF`; T3 Execute `attachSignedFile(id, file, actor)`; T4 Persist/return |
| UC-22 | Extract Contract Amounts | 4 | Medium | T1 Open; T2 Provide/submit `extract amounts from signed contract`; T3 Execute `extractAmounts(id, actor)`; T4 Persist/return |
| UC-23 | Finalize Contract | 4 | Medium | T1 Open; T2 Provide/submit `finalize signed contract`; T3 Execute `finalizeSignedContract(id, actor)`; T4 Persist/return |
| UC-24 | Import Roster Spreadsheet | 4 | Medium | T1 Open; T2 Provide/submit `upload roster spreadsheet`; T3 Execute `importRoster(bookingId, file, actor)`; T4 Persist/return |
| UC-25 | Add Roster Student | 4 | Medium | T1 Open; T2 Provide/submit `add student to roster`; T3 Execute `createStudent(bookingId, request)`; T4 Persist/return |
| UC-26 | Update Roster Student Medical Info | 4 | Medium | T1 Open; T2 Provide/submit `upsert medical info`; T3 Execute `upsert(studentId, medicalRequest)`; T4 Persist/return |
| UC-27 | Manage Accompanying Staff | 4 | Medium | T1 Open; T2 Provide/submit `manage accompanying adults`; T3 Execute `create/update/delete accompanying`; T4 Persist/return |
| UC-28 | Confirm Operation Plan Roster | 4 | Medium | T1 Open; T2 Provide/submit `confirm / lock roster on plan`; T3 Execute `confirmRoster(id, actor)`; T4 Persist/return |
| UC-29 | Dispatch Parent Consent Package | 4 | Medium | T1 Open; T2 Provide/submit `dispatch consent package`; T3 Execute `dispatch(planId, actor)`; T4 Persist/return |
| UC-30 | Submit Public Parent Consent | 4 | Medium | T1 Open; T2 Provide/submit `open link + OTP + submit FACE choice`; T3 Execute `submit(token, otp, choices)`; T4 Persist/return |
| UC-31 | Face Consent Deadline Auto-Decline | 4 | Medium | T1 Open; T2 Provide/submit `scheduled tick`; T3 Execute `autoDeclineExpired()`; T4 Persist/return |
| UC-32 | Claim Operation Plan | 4 | Medium | T1 Open; T2 Provide/submit `claim operation plan`; T3 Execute `claim(id, actor)`; T4 Persist/return |
| UC-33 | Submit Operation Plan for Review | 4 | Medium | T1 Open; T2 Provide/submit `submit plan for review`; T3 Execute `submit(id, actor)`; T4 Persist/return |
| UC-34 | Review Operation Plan | 4 | Medium | T1 Open; T2 Provide/submit `approve or request changes`; T3 Execute `review(id, decision, actor)`; T4 Persist/return |
| UC-35 | Lock Operation Plan to READY | 4 | Medium | T1 Open; T2 Provide/submit `lock plan to READY`; T3 Execute `lock(id, actor) after readyCheck`; T4 Persist/return |
| UC-36 | Start Operation Plan | 4 | Medium | T1 Open; T2 Provide/submit `start operation`; T3 Execute `start(id, actor)`; T4 Persist/return |
| UC-37 | Complete Operation Plan | 4 | Medium | T1 Open; T2 Provide/submit `complete operation`; T3 Execute `complete(id, actor)`; T4 Persist/return |
| UC-38 | Assign Student to Vehicle | 4 | Medium | T1 Open; T2 Provide/submit `assign student to vehicle`; T3 Execute `assignStudentVehicle(planId, studentId, vehicleId)`; T4 Persist/return |
| UC-39 | Assign Tour Guide to Vehicle | 4 | Medium | T1 Open; T2 Provide/submit `assign guide to vehicle`; T3 Execute `assignGuide(planId, vehicleRowId, guideId)`; T4 Persist/return |
| UC-40 | Upload Operation Plan Insurance | 4 | Medium | T1 Open; T2 Provide/submit `upload insurance document`; T3 Execute `upload(planId, file, actor)`; T4 Persist/return |
| UC-41 | Manage Operation Prep Tasks | 4 | Medium | T1 Open; T2 Provide/submit `create/update prep task`; T3 Execute `create / updateStatus`; T4 Persist/return |
| UC-42 | Dispatch Parent Invitations | 4 | Medium | T1 Open; T2 Provide/submit `dispatch parent invitations`; T3 Execute `invite(batchRequest)`; T4 Persist/return |
| UC-43 | Accept Parent Invitation | 4 | Medium | T1 Open; T2 Provide/submit `accept invitation token`; T3 Execute `accept(token) / setPassword`; T4 Persist/return |
| UC-44 | Link Parent to Child | 4 | Medium | T1 Open; T2 Provide/submit `link parent to child`; T3 Execute `linkChild / linkChildByStudentId`; T4 Persist/return |
| UC-45 | Verify Parent Trip Link | 4 | Medium | T1 Open; T2 Provide/submit `verify trip link OTP`; T3 Execute `verifyTripLinkOtp(otp)`; T4 Persist/return |
| UC-46 | Dispatch Accompanying Field Invitations | 4 | Medium | T1 Open; T2 Provide/submit `invite accompanying field staff`; T3 Execute `invite(batch)`; T4 Persist/return |
| UC-47 | Start Attendance Session | 4 | Medium | T1 Open; T2 Provide/submit `start attendance session`; T3 Execute `startSession(tourId, checkpointId, mode)`; T4 Persist/return |
| UC-48 | Capture Face Attendance | 4 | Medium | T1 Open; T2 Provide/submit `capture face for attendance`; T3 Execute `captureAttendance(sessionId, image)`; T4 Persist/return |
| UC-49 | Override Attendance Record | 4 | Medium | T1 Open; T2 Provide/submit `manual override attendance`; T3 Execute `overrideRecord(...)`; T4 Persist/return |
| UC-50 | Close Attendance Session | 4 | Medium | T1 Open; T2 Provide/submit `close attendance session`; T3 Execute `closeSession(sessionId)`; T4 Persist/return |
| UC-51 | Confirm Vehicle Inspection | 4 | Medium | T1 Open; T2 Provide/submit `confirm vehicle inspection with OTP`; T3 Execute `confirm(planId, vehicleId, otp, checklist)`; T4 Persist/return |
| UC-52 | Enroll Student Face Vectors | 4 | Medium | T1 Open; T2 Provide/submit `enroll multi-angle face`; T3 Execute `enrollMultiAngle(studentId, images)`; T4 Persist/return |
| UC-53 | Assign Tracking Device to Operation | 4 | Medium | T1 Open; T2 Provide/submit `assign tracker to vehicle/student`; T3 Execute `assignTracker / assign(...)`; T4 Persist/return |
| UC-54 | Ingest Telemetry | 4 | Medium | T1 Open; T2 Provide/submit `POST telemetry payload`; T3 Execute `ingest(request) with HMAC v2`; T4 Persist/return |
| UC-55 | Stream Realtime Tracking | 4 | Medium | T1 Open; T2 Provide/submit `open realtime tracking stream`; T3 Execute `createTicket + stream(SSE)`; T4 Persist/return |
| UC-56 | Record Vehicle Departure Journey | 4 | Medium | T1 Open; T2 Provide/submit `confirm vehicle departure`; T3 Execute `confirmDeparture(operationPlanId, vehicleId)`; T4 Persist/return |
| UC-57 | Record Vehicle Arrival Journey | 4 | Medium | T1 Open; T2 Provide/submit `confirm vehicle arrival`; T3 Execute `confirmArrival(journeyId)`; T4 Persist/return |
| UC-58 | Replace Tracker by QR Scan | 4 | Medium | T1 Open; T2 Provide/submit `scan QR to replace tracker`; T3 Execute `replaceByQr(...)`; T4 Persist/return |
| UC-59 | Upload Tour Media | 4 | Medium | T1 Open; T2 Provide/submit `upload tour photo/video`; T3 Execute `upload(tourId, file, tags)`; T4 Persist/return |
| UC-60 | Moderate Tour Media | 4 | Medium | T1 Open; T2 Provide/submit `approve/hide/delete media`; T3 Execute `moderate / hideByPolicy`; T4 Persist/return |
| UC-61 | Start Livestream | 4 | Medium | T1 Open; T2 Provide/submit `start livestream`; T3 Execute `startLivestream(tourId, options)`; T4 Persist/return |
| UC-62 | Watch Livestream | 4 | Medium | T1 Open; T2 Provide/submit `watch active livestream`; T3 Execute `watchLivestream(sessionId)`; T4 Persist/return |
| UC-63 | Stop Livestream | 4 | Medium | T1 Open; T2 Provide/submit `stop livestream`; T3 Execute `stopLivestream(sessionId)`; T4 Persist/return |
| UC-64 | Report Incident | 4 | Medium | T1 Open; T2 Provide/submit `report incident`; T3 Execute `create(reportRequest)`; T4 Persist/return |
| UC-65 | Report Missing Student | 4 | Medium | T1 Open; T2 Provide/submit `report missing student`; T3 Execute `missingStudent(...)`; T4 Persist/return |
| UC-66 | Escalate Resolve Incident | 4 | Medium | T1 Open; T2 Provide/submit `escalate or resolve incident`; T3 Execute `escalate / resolve`; T4 Persist/return |
| UC-67 | List Notifications | 4 | Medium | T1 Open; T2 Provide/submit `list notifications`; T3 Execute `list(accountId, page)`; T4 Persist/return |
| UC-68 | Mark Notification Read | 4 | Medium | T1 Open; T2 Provide/submit `mark notification read`; T3 Execute `markRead(recipientId)`; T4 Persist/return |
| UC-69 | Publish Blog Post | 4 | Medium | T1 Open; T2 Provide/submit `publish blog post`; T3 Execute `publish(id)`; T4 Persist/return |
| UC-70 | Tour Closing Complete | 4 | Medium | T1 Open; T2 Provide/submit `complete tour closing checklist`; T3 Execute `completeTour(planId)`; T4 Persist/return |
| UC-71 | AI Chat Query | 4 | Medium | T1 Open; T2 Provide/submit `ask AI assistant a question`; T3 Execute `query(request, actor)`; T4 Persist/return |
| UC-72 | Manage AI Knowledge Base | 4 | Medium | T1 Open; T2 Provide/submit `upsert FAQ / knowledge chunk`; T3 Execute `upsertChunk(request, admin)`; T4 Persist/return |
| UC-73 | View Analytics Dashboard | 4 | Medium | T1 Open; T2 Provide/submit `open analytics dashboard`; T3 Execute `overview(dateRange)`; T4 Persist/return |
| UC-74 | Publish Tour Package | 4 | Medium | T1 Open; T2 Provide/submit `publish tour package to catalog`; T3 Execute `publish(packageId, actor)`; T4 Persist/return |
| UC-75 | Manage Destination | 4 | Medium | T1 Open; T2 Provide/submit `create or activate destination`; T3 Execute `create(request) / activate(id)`; T4 Persist/return |
| UC-76 | Manage Activity Template | 4 | Medium | T1 Open; T2 Provide/submit `create activity template for destination`; T3 Execute `create(request)`; T4 Persist/return |
| UC-77 | Offline Field Sync | 4 | Medium | T1 Open; T2 Provide/submit `upload offline attendance / field batch`; T3 Execute `sync(batch, actor)`; T4 Persist/return |
| UC-78 | Tour Closing Confirm Handover | 4 | Medium | T1 Open; T2 Provide/submit `confirm student handover at closing`; T3 Execute `confirmHandover(planId, request, actor)`; T4 Persist/return |
| UC-79 | Acknowledge Tracking Alert | 4 | Medium | T1 Open; T2 Provide/submit `acknowledge open tracking alert`; T3 Execute `acknowledge(alertId, actor)`; T4 Persist/return |
| UC-80 | Send Field SOS | 4 | Medium | T1 Open; T2 Provide/submit `press SOS on field app`; T3 Execute `sendSos(request, actor)`; T4 Persist/return |
| UC-81 | Create Staff Account | 4 | Medium | T1 Open; T2 Provide/submit `provision staff account with role`; T3 Execute `createStaff(request, admin)`; T4 Persist/return |
| UC-82 | Update Role Permissions | 4 | Medium | T1 Open; T2 Provide/submit `edit RBAC permissions JSON for role`; T3 Execute `updateRolePermissions(roleId, permissions, admin)`; T4 Persist/return |
| UC-83 | Parent Current Tour Dashboard | 4 | Medium | T1 Open; T2 Provide/submit `open parent current tour screen`; T3 Execute `currentTour(parentProfileId)`; T4 Persist/return |
| UC-84 | Verify Operation Plan Insurance | 4 | Medium | T1 Open; T2 Provide/submit `verify uploaded insurance document`; T3 Execute `verify(planId, actor)`; T4 Persist/return |
| UC-85 | Lock Operation Plan Roster | 4 | Medium | T1 Open; T2 Provide/submit `lock roster after school confirmation`; T3 Execute `lockRoster(planId, actor, request)`; T4 Persist/return |
| UC-86 | Register GPS Tracking Device | 4 | Medium | T1 Open; T2 Provide/submit `register GPS device into inventory`; T3 Execute `register(request, admin)`; T4 Persist/return |
| UC-87 | Manage Transport Provider | 4 | Medium | T1 Open; T2 Provide/submit `create transport provider`; T3 Execute `create(request)`; T4 Persist/return |
| UC-88 | Manage Vehicle Fleet | 4 | Medium | T1 Open; T2 Provide/submit `register vehicle under provider`; T3 Execute `create(request)`; T4 Persist/return |
| UC-89 | Register Tour Guide | 4 | Medium | T1 Open; T2 Provide/submit `register tour guide profile`; T3 Execute `register(request, admin)`; T4 Persist/return |
| UC-90 | Manage Managed School | 4 | Medium | T1 Open; T2 Provide/submit `create managed school master record`; T3 Execute `create(request, admin)`; T4 Persist/return |
| UC-91 | Confirm Contract Amounts | 4 | Medium | T1 Open; T2 Provide/submit `confirm OCR/proposal commercial amounts`; T3 Execute `confirmAmounts(id, amounts, actor)`; T4 Persist/return |
| UC-92 | Submit Contract for Review | 4 | Medium | T1 Open; T2 Provide/submit `submit signed contract for TM review`; T3 Execute `submitReview(id, actor)`; T4 Persist/return |
| UC-93 | Record School Booking Rejection | 4 | Medium | T1 Open; T2 Provide/submit `school records rejection of booking/proposal`; T3 Execute `recordRejection(id, request, actor)`; T4 Persist/return |
| UC-94 | Record Staff Authorization | 4 | Medium | T1 Open; T2 Provide/submit `staff records paper/phone authorization for student scope`; T3 Execute `recordByStaff(request, actor)`; T4 Persist/return |
| UC-95 | Parent Submit Trip Consents | 4 | Medium | T1 Open; T2 Provide/submit `parent submits trip consent scopes in-app`; T3 Execute `submitTripConsents(request, parent)`; T4 Persist/return |
| UC-96 | Parent Enroll Linked Student Face | 5 | Medium | T1 Open Face Enrol; T2 Capture image; T3 Submit upload; T4 Upload/enrol embedding; T5 Insert `face_sample_submissions` and return response |
| UC-97 | Tour Closing Return Devices | 4 | Medium | T1 Open; T2 Provide/submit `return GPS devices at tour closing`; T3 Execute `returnDevices(planId, request, actor)`; T4 Persist/return |
| UC-98 | Tour Closing Generate Report | 4 | Medium | T1 Open; T2 Provide/submit `generate tour closing report`; T3 Execute `generateReport(planId, actor)`; T4 Persist/return |
| UC-99 | Tour Closing Submit Feedback | 4 | Medium | T1 Open; T2 Provide/submit `submit post-tour feedback`; T3 Execute `submitFeedback(planId, request, actor)`; T4 Persist/return |
| UC-100 | Complete Attendance Checkpoint | 4 | Medium | T1 Open; T2 Provide/submit `mark itinerary checkpoint completed`; T3 Execute `completeCheckpoint(checkpointId, actor)`; T4 Persist/return |
| UC-101 | Update Pre Trip Checklist | 4 | Medium | T1 Open; T2 Provide/submit `update pre-trip vehicle checklist`; T3 Execute `updatePreTripChecklist(vehicleId, items, actor)`; T4 Persist/return |
| UC-102 | Like Tour Media | 4 | Medium | T1 Open; T2 Provide/submit `like an approved tour media item`; T3 Execute `toggleLike(mediaId, actor)`; T4 Persist/return |
| UC-103 | Get Livestream Replay | 4 | Medium | T1 Open; T2 Provide/submit `open livestream replay URL`; T3 Execute `presignReplay(sessionId, actor)`; T4 Persist/return |
| UC-104 | Search Students And Media | 4 | Medium | T1 Open; T2 Provide/submit `search students or tour media`; T3 Execute `searchStudents(q) / searchMedia(q)`; T4 Persist/return |
| UC-105 | Register Notification Device Token | 4 | Medium | T1 Open; T2 Provide/submit `register FCM/APNs device token`; T3 Execute `registerDeviceToken(request, actor)`; T4 Persist/return |
| UC-106 | View Public Blog Post | 4 | Medium | T1 Open; T2 Provide/submit `open public blog by slug`; T3 Execute `getBySlug(slug)`; T4 Persist/return |
| UC-107 | Configure Contact Site | 4 | Medium | T1 Open; T2 Provide/submit `update public contact page config`; T3 Execute `update(config, admin)`; T4 Persist/return |
| UC-108 | Get App Distribution Config | 4 | Medium | T1 Open; T2 Provide/submit `fetch Android/iOS download links`; T3 Execute `getConfiguration()`; T4 Persist/return |
| UC-109 | Parent Invitation Expiry Job | 4 | Medium | T1 Open; T2 Provide/submit `cron expire overdue parent invitations`; T3 Execute `expireOverdue()`; T4 Persist/return |
| UC-110 | Face Enrollment Reminder Job | 4 | Medium | T1 Open; T2 Provide/submit `cron remind parents to enroll face`; T3 Execute `remindMissingEnrollments()`; T4 Persist/return |
| UC-111 | Post Tour Retention Job | 4 | Medium | T1 Open; T2 Provide/submit `cron purge post-tour retained PII/media`; T3 Execute `purgeExpiredFaceAndMedia()`; T4 Persist/return |
| UC-112 | Update Tracking Policy | 4 | Medium | T1 Open; T2 Provide/submit `update per-tour tracking policy`; T3 Execute `updatePolicy(planId, policy, actor)`; T4 Persist/return |
| UC-113 | View Tracking Trail Snapshot | 4 | Medium | T1 Open; T2 Provide/submit `load vehicle trail / live snapshot`; T3 Execute `trail(planId, vehicleId, range)`; T4 Persist/return |
| UC-114 | Assign Operation Plan | 4 | Medium | T1 Open; T2 Provide/submit `admin assigns lead operator to plan`; T3 Execute `assign(planId, operatorId, admin)`; T4 Persist/return |

## Nhan xet va gioi han

1. Theo dung tieu chi 3-7 transaction/UC, SRS vuot xa nguong 20-25 Medium UC.
2. 113 UC dung cung mot template. Vi vay mot nut nho nhu logout, mot read-only query, va mot UC rong `Manage ...` deu co 4 transaction duoc tai lieu hoa. Day la do phu yeu cau, khong phai uoc luong effort.
3. UC-31 va UC-109--111 la system job, khong co end-user screen. Van dem chung vi de bai cho phep database transaction. Neu rubric chi chap nhan end-user interaction, loai 4 UC nay va dem lai con 110 UC.
4. SRS khong liet ke nut bam, screen navigation hay DB write tach bach cho tung UC; khong nen suy dien hon 4/5 transaction tu tai lieu. De bao cao thuyet phuc hon, tach cac UC `Manage ...` thanh CRUD UC va dac ta tung nut, DB write va alternative flow co state change.
