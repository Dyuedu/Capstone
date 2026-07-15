# Tối ưu Kafka + Prometheus + Grafana cho VentourKids

## 1. Mục tiêu áp dụng

Trong VentourKids, Kafka + Prometheus + Grafana nên được dùng để hỗ trợ các chức năng có tính **real-time**, **bất đồng bộ**, **cần giám sát liên tục** như:

- GPS/LBS tracking cho xe, nhóm, hướng dẫn viên hoặc học sinh được gắn tracker.
- Điểm danh khuôn mặt và điểm danh thủ công.
- Cảnh báo học sinh mất tích, tracker offline, pin yếu, lệch tuyến.
- Incident report trong quá trình đi tour.
- Notification cho phụ huynh, giáo viên, tour guide, tour manager.
- Audit log và báo cáo sau tour.

Không nên dùng Kafka cho các chức năng CRUD đơn giản như đăng nhập, xem hồ sơ, xem danh sách cơ bản.

---

## 2. Kiến trúc tổng quan

```text
Web React / Mobile Flutter
        ↓
API Gateway / BFF
        ↓
Core Services
Auth | Booking | Operation | Roster | Attendance | Tracking | Media | Notification
        ↓
PostgreSQL + Redis + Cloudinary/S3
        ↓
Kafka Event Bus
        ↓
Consumers / Workers
Alert Worker | Notification Worker | Report Worker | Audit Worker | Analytics Worker
        ↓
Prometheus
        ↓
Grafana Dashboard + Alerting
```

---

## 3. Vai trò từng công nghệ

### Kafka

Kafka dùng để truyền event giữa các service theo hướng bất đồng bộ.

Ví dụ:

```text
Tracking Service publish tracking.location.updated
Alert Worker consume event để kiểm tra bất thường
Notification Worker gửi cảnh báo nếu cần
Report Worker lưu dữ liệu phục vụ báo cáo
```

Kafka giúp hệ thống không bị nghẽn khi có nhiều dữ liệu GPS, điểm danh, media hoặc incident được gửi cùng lúc.

### Prometheus

Prometheus dùng để thu thập chỉ số hệ thống và nghiệp vụ.

Cần monitor:

```text
API response time
HTTP error rate
CPU / RAM service
Kafka consumer lag
Kafka topic throughput
GPS update delay
Face attendance processing time
Notification failure rate
Database connection usage
Redis memory usage
```

### Grafana

Grafana dùng để hiển thị dashboard và cảnh báo cho Admin, Tour Manager và DevOps.

Nên có các dashboard chính:

```text
System Health Dashboard
Kafka Dashboard
Tour Operation Dashboard
Tracking & Alert Dashboard
Face Attendance Dashboard
Notification Dashboard
```

---

## 4. Kafka Topic nên dùng

```text
booking.confirmed
operation.plan.approved
roster.imported
attendance.face.checked
attendance.manual.confirmed
tracking.location.updated
tracking.alert.created
incident.reported
missing_student.escalated
media.uploaded
notification.requested
audit.security.logged
report.operation.generated
```

Media implementation uses topic `media.events` with event type
`MEDIA_UPLOADED`; `media.uploaded` is the logical topic-style alias used in
older diagrams.

---

## 5. Luồng GPS Tracking tối ưu

```text
GPS/LBS Device
    ↓
Tracking Service
    ↓ publish event
Kafka topic: tracking.location.updated
    ↓
Alert Worker
    ↓
Kiểm tra tracker offline / pin yếu / lệch tuyến / mất tín hiệu
    ↓
Kafka topic: tracking.alert.created
    ↓
Notification Worker
    ↓
Gửi cảnh báo cho Tour Manager / Teacher / Tour Guide
```

Mục tiêu: Tracking Service chỉ nhận và ghi nhận dữ liệu, không xử lý quá nhiều logic nặng ngay trong request.

---

## 6. Luồng điểm danh khuôn mặt

```text
Tour Guide / Teacher mở Face Attendance
    ↓
Mobile camera captures image
    ↓
Local InsightFace-compatible ONNX inference
    ↓
Local group matching against downloaded active roster embeddings
    ↓
Teacher / Guide confirms attendance
    ↓
Mobile local outbox
    ↓ sync
Attendance Service lưu kết quả
    ↓ publish event
Kafka topic: attendance.face.checked
    ↓
Notification / Report / Audit Worker consume
```

Backend remains the source of truth after sync. It validates session, tour/group
scope, confidence, and audit requirements before finalizing attendance.

### 6.1 Luong anh nhom / media face recognition

```text
Media upload
    ↓
tour_media + document_metadata
    ↓ publish event
Kafka topic: media.events, eventType=MEDIA_UPLOADED
    ↓
Server AI Worker
    ↓
InsightFace ONNX multi-face matching
    ↓
Logical media_student_match stored in media_face_matches
    ↓ publish event
Kafka topic: media.events, eventType=MEDIA_FACE_PROCESSED
    ↓
Moderation + elasticsearch_sync_outbox
    ↓
Elasticsearch
```

---

## 7. Luồng incident và missing student

```text
Tour Guide / Teacher báo sự cố
    ↓
Incident Service lưu incident
    ↓ publish event
Kafka topic: incident.reported
    ↓
Alert Worker đánh giá severity
    ↓
Nếu nghiêm trọng:
Kafka topic: missing_student.escalated
    ↓
Notification Worker gửi cảnh báo ưu tiên cao
    ↓
Audit Worker ghi log
    ↓
Report Worker tổng hợp vào báo cáo sau tour
```

Luồng này rất phù hợp với Kafka vì một incident có thể cần nhiều service cùng xử lý.

---

## 8. Cách tối ưu cho nhẹ nhưng vẫn dùng Kafka

Để Kafka không quá nặng trong capstone/MVP, nên dùng cấu hình tối giản:

```text
1 Kafka broker
1 Zookeeper hoặc dùng Kafka KRaft mode nếu stack hỗ trợ
1 schema/event convention đơn giản bằng JSON
Không tách quá nhiều topic nhỏ
Không deploy Kafka cluster nhiều node ngay từ đầu
Chỉ dùng Kafka cho event quan trọng
```

Topic nên gom theo domain, không chia quá vụn:

```text
tracking.events
attendance.events
operation.events
notification.events
incident.events
audit.events
```

Sau này khi hệ thống lớn mới tách thành nhiều topic chi tiết hơn.

---

## 9. Metrics quan trọng nhất cần đo

```text
kafka_consumer_lag
kafka_messages_in_total
kafka_messages_out_total
api_request_duration_seconds
http_requests_error_total
gps_location_delay_seconds
tracker_offline_total
face_attendance_processing_seconds
face_match_failed_total
incident_created_total
missing_student_alert_total
notification_delivery_failed_total
```

---

## 10. Alert nên cấu hình trong Grafana

```text
Kafka consumer lag quá cao
GPS không gửi dữ liệu quá 3-5 phút
Tracker pin yếu
Notification gửi thất bại nhiều lần
Face attendance xử lý quá lâu
Incident severity cao
Missing student alert xuất hiện
API error rate tăng cao
Database connection gần đầy
```

---

## 11. Kết luận thuyết trình

Kafka được dùng trong VentourKids để xử lý các luồng dữ liệu real-time như GPS tracking, điểm danh, incident, notification và audit log. Prometheus thu thập metric từ backend, Kafka, database và Redis. Grafana trực quan hóa các chỉ số đó thành dashboard để Admin và Tour Manager theo dõi tình trạng vận hành.

Cách triển khai tối ưu là không đưa toàn bộ chức năng vào Kafka, mà chỉ dùng Kafka cho các event quan trọng, có nhiều service cùng xử lý hoặc cần xử lý bất đồng bộ. Với MVP, hệ thống có thể bắt đầu bằng một Kafka broker, topic gộp theo domain và JSON event đơn giản để giảm độ phức tạp nhưng vẫn đảm bảo kiến trúc có khả năng mở rộng.

## Câu chốt

> Kafka giúp hệ thống xử lý event real-time và bất đồng bộ, Prometheus giúp đo sức khỏe hệ thống, còn Grafana giúp quan sát và cảnh báo. Trong VentourKids, bộ ba này được áp dụng tập trung vào tracking, attendance, incident, notification và monitoring để đảm bảo an toàn cho học sinh trong quá trình tour.
