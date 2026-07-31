# KTBMS-MEDIA-EDS-000 — Trip Album Media (Tổng quan)

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-MEDIA-EDS-000` |
| Module | Media — **Trip Album** (ảnh/video chuyến đi) |
| Phạm vi | `features/media` (TourMedia) — **KHÔNG** gồm Livestream (xem folder `livestream/`) |
| Version | `1.0` |
| Status | Draft — Overview & đối chiếu code |
| Date | 2026-07-31 |
| Liên quan pháp lý | `02-Requirement/KTBMS-LEGAL-001_Doi_Chieu_Phap_Ly.md` §6G |

> **Mục đích folder này:** gom các tài liệu về **album ảnh/video chuyến đi** (HDV/GV/phụ huynh đi kèm đăng ảnh → kiểm duyệt → nhóm theo khuôn mặt → phụ huynh ở nhà xem ảnh con) vào một chỗ, và **đối chiếu thiết kế với code thực tế**. Livestream là feature riêng (`04-Implement/livestream/`), không thuộc phạm vi này.

---

## 1. Phạm vi tính năng (Trip Album)

Field user (HDV, giáo viên, **phụ huynh đi kèm**) chụp/đăng ảnh trong chuyến → ảnh vào trạng thái **chờ duyệt** → người có quyền **kiểm duyệt** (duyệt/từ chối/ẩn) → ảnh được **nhóm theo khuôn mặt học sinh** (InsightFace) → phụ huynh ở nhà **nhận thông báo** (MEDIA_APPROVED) và **xem timeline ảnh con mình**.

Ranh giới: chỉ **ảnh (IMAGE)** ở hiện tại (video dùng lại cùng record/moderation lifecycle); nhận diện khuôn mặt lõi dùng chung với điểm danh — xem `face-filter/KTBMS-FACE-MEDIA-SHARED-CORE.md`.

## 2. Danh mục tài liệu

| Tài liệu | Vị trí | Nội dung |
|---|---|---|
| **KTBMS-MEDIA-EDS-000** (bản này) | `media/` | Tổng quan + đối chiếu code |
| KTBMS-MEDIA-IMP-002 | `media/` | Trip Photo Upload Workflow (thiết kế chi tiết, BR-26/58/61/65/68/71/90/91) |
| KTBMS-MEDIA-IMP-004 | `media/` | Photo Album worker plan (mobilefacenet192) |
| KTBMS-FACE-MEDIA-SHARED-CORE | `face-filter/` | Lõi nhận diện dùng chung (media_face_matches) — **giữ ở face-filter vì dùng chung điểm danh** |
| *Livestream (feature khác)* | `livestream/` | MEDIA-IMP-003 VOD, MEDIA-OPPLAN-001 audience, MEDIA-TDD-002 |

> **Ghi chú dọn dẹp (✅ đã thực hiện 2026-07-31):** các file livestream trước nằm ở gốc `04-Implement/` — `KTBMS-MEDIA-IMP-001`, `KTBMS-MEDIA-TDD-001`, `KTBMS-MEDIA-UI-001` — đã được chuyển vào `livestream/`. (Còn `faceRecognition-implement.md` ở gốc thuộc face-filter — chưa dời, ngoài phạm vi.)

## 3. Bản đồ code (features/media) — hiện trạng

| Thành phần | File | Vai trò |
|---|---|---|
| `TourMedia` | `entity/TourMedia.java` | Bản ghi ảnh: tour/activity/checkpoint/group, uploader, `document_metadata_id` (S3), `media_type`, `status`, `caption`, `face_processing_status`, `face_matches` (jsonb) |
| Trạng thái | `entity/MediaStatus.java` | PENDING_REVIEW → APPROVED / REJECTED / HIDDEN |
| Face match | `entity/MediaFaceMatch.java`, `FaceMatchStatus` | MATCHED / UNKNOWN |
| Xử lý khuôn mặt | `service/MediaFaceProcessingConsumer`, `HttpInsightFaceClient` | Ghép ảnh↔học sinh (async) |
| Kiểm soát truy cập | `service/MediaAccessPolicyService` | `assertCanUploadAsAccompanyingParent`, `assertCanViewChildMedia`, `assertCanModerate` |
| Lưu trữ | `service/S3MediaStorageService` | S3 qua DocumentMetadata |
| Kiểm toán | `entity/MediaAuditEvent` | Audit hành động |
| API | `controller/TourMediaController` | `/media/uploads`, `/tours/{tourId}`, `/{mediaId}`, `/review-queue`, `/{mediaId}/moderation`, `/hide`, `/delete-by-policy`, `/face-processing/retry` |

## 4. Đối chiếu Thiết kế (EDS) ↔ Code (điểm mấu chốt)

> Phát hiện chính: **EDS quy định nhiều kiểm soát quyền riêng tư hơn code đang thực thi**. Cần rà soát & bổ sung.

| Quy tắc thiết kế | Code hiện tại | Trạng thái | Ghi chú / nối pháp lý |
|---|---|---|---|
| **BR-58** moderation trước khi hiển thị | ✅ `MediaStatus.PENDING_REVIEW` + `MEDIA_MODERATE` | ✅ **Khớp** | Điểm mạnh (§6G) |
| **BR-61** lưu ngoài (S3/Cloudinary) | ✅ `S3MediaStorageService` + DocumentMetadata | ✅ **Khớp** | |
| **BR-65** audit hành động nhạy cảm | ✅ `MediaAuditEvent` | ✅ **Khớp** | |
| **BR-26** upload/hiển thị cần **media authorization (đồng ý)** của trường/HS | ❓ chưa thấy kiểm consent trong `MediaAccessPolicyService` | ⚠️ **CẦN VERIFY/THIẾU** | **Legal GAP-46** — cần cổng đồng ý ảnh trẻ (Đ.36 NĐ 56/2017); nối consent F3 §6B |
| Nhóm ảnh theo khuôn mặt cần **đồng ý mục đích riêng** | face processing chạy, chưa thấy scope consent theo mục đích media | ⚠️ **THIẾU** | **Legal GAP-47** (Đ.11 NĐ 13/2023) |
| Phụ huynh chỉ xem ảnh **con mình** | `assertCanViewChildMedia(actorId, tourId, studentId)` | ⚠️ **XÁC MINH parent-link** | **Legal GAP-48** — verify kiểm `parent_child_link`; xử lý sai-khớp/UNKNOWN |
| **BR-68** retention cấu hình + xoá/ẩn danh khi hết hạn | ❓ chưa thấy scheduler retention | ⚠️ **THIẾU** | **Legal GAP-49** (Đ.3/16 NĐ 13/2023) |
| **BR-90/91** yêu cầu xoá của phụ huynh → tạo **review request** (hide/remove/blur/keep) | có `hide`/`delete-by-policy` nhưng **chưa thấy luồng review-request** | ⚠️ **một phần** | Cần luồng xử lý yêu cầu xoá của phụ huynh |
| **BR-71** chỉ Admin/TM sửa policy/retention | cần verify quyền trên `delete-by-policy` | ❓ verify | |

## 5. Việc cần làm (đề xuất)

1. **Cài/nối cổng đồng ý (BR-26)** cho đăng & hiển thị ảnh trẻ — nhân bản consent F3 (§6B), scope mục đích "media". Xử lý ảnh nhiều trẻ có trẻ không đồng ý (che/loại — như giải pháp livestream §6D trong legal doc).
2. **Retention (BR-68):** scheduler xoá/ẩn danh ảnh hết hạn.
3. **Xác minh `assertCanViewChildMedia` kiểm `parent_child_link`** + ngưỡng tin cậy face-match, không lộ ảnh khi UNKNOWN.
4. **Luồng yêu cầu xoá của phụ huynh (BR-90/91)** → review request.
5. Dọn các file livestream ở gốc về `livestream/` (mục 2).

## 6. Liên kết

- Pháp lý: [KTBMS-LEGAL-001 §6G](../../02-Requirement/KTBMS-LEGAL-001_Doi_Chieu_Phap_Ly.md)
- Lõi nhận diện dùng chung: [face-filter/KTBMS-FACE-MEDIA-SHARED-CORE.md](../face-filter/KTBMS-FACE-MEDIA-SHARED-CORE.md)
- Thiết kế upload chi tiết: [KTBMS-MEDIA-IMP-002](KTBMS-MEDIA-IMP-002_Trip_Photo_Upload_Workflow.md)
- Livestream (feature khác): [livestream/](../livestream/)

---

## Nhật ký

| Ngày | Nội dung |
|---|---|
| 2026-07-31 | Tạo folder `media/`, gom MEDIA-IMP-002 + worker plan (→ IMP-004); viết Overview + bảng đối chiếu EDS↔code (phát hiện BR-26/68/90 code chưa thực thi đủ). |
