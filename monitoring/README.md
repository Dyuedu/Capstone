# VentourKids — Monitoring Stack

## Tổng quan

| Service    | URL                        | Credentials       |
|------------|---------------------------|-------------------|
| Prometheus | http://localhost:9090      | —                 |
| Grafana    | http://localhost:3000      | admin / ventourkids |
| API Metrics| http://localhost:18080/actuator/prometheus | — |

---

## Khởi động

```bash
# Chạy toàn bộ stack (bao gồm Kafka, Prometheus, Grafana)
docker compose up -d

# Chỉ khởi động monitoring (nếu API đã chạy)
docker compose up -d prometheus grafana
```

---

## Cấu trúc thư mục

```
monitoring/
├── prometheus/
│   └── prometheus.yml          ← scrape config
└── grafana/
    └── provisioning/
        ├── datasources/
        │   └── prometheus.yml  ← auto-connect Prometheus
        └── dashboards/
            ├── dashboard.yml   ← dashboard provider
            └── ventourkids-system-health.json  ← main dashboard
```

---

## Kafka Topics

| Topic               | Domain         | Event Types                                      |
|---------------------|----------------|--------------------------------------------------|
| `media.events`      | Media          | MEDIA_UPLOADED, MEDIA_FACE_PROCESSED, MEDIA_APPROVED, MEDIA_REJECTED, MEDIA_HIDDEN, MEDIA_DELETED_BY_POLICY |
| `attendance.events` | Attendance     | FACE_CHECKED, MANUAL_CONFIRMED                   |
| `notification.events`| Notification  | NOTIFICATION_REQUESTED                           |
| `audit.events`      | Audit          | SECURITY_LOGGED                                  |
| `incident.events`   | Incident       | INCIDENT_REPORTED, MISSING_STUDENT_ESCALATED     |
| `operation.events`  | Operation      | BOOKING_CONFIRMED, ROSTER_IMPORTED               |

---

## Grafana Dashboards

Dashboard `VentourKids — System Health` bao gồm:

### 🏥 System Health
- API Status (UP/DOWN)
- HTTP Request Rate
- HTTP Response Time (p95)
- HTTP Error Rate (4xx + 5xx)
- JVM Memory Usage
- HikariCP Connection Pool

### 🚌 Kafka Events
- Producer Records Sent (rate/s per topic)
- Producer Error Rate

### 📸 Face Attendance & Media
- Media Upload Rate
- Face Processing Time (p95 histogram)
- Face Match Results (MATCHED / UNKNOWN / LOW_CONFIDENCE)
- Shared Face Core: attendance local ONNX sync and media server AI worker use the same InsightFace-compatible embedding contract

### 💾 Redis Cache
- Cache Hit/Miss Rate
- JVM GC Pause Time

---

## Custom Prometheus Metrics

| Metric | Type | Tags | Description |
|--------|------|------|-------------|
| `ventourkids_media_upload_total` | Counter | `media_type` | Số media upload thành công |
| `ventourkids_face_processing_seconds` | Timer (histogram) | `outcome` | Thời gian xử lý face recognition |
| `ventourkids_face_match_total` | Counter | `status` | Kết quả face match per status |
| `kafka_producer_topic_record_send_total` | Counter | `topic` | Kafka messages sent |
| `kafka_producer_topic_record_error_total` | Counter | `topic` | Kafka send errors |

---

## Grafana Alerts (cần cấu hình thêm trong UI)

Theo tài liệu KTBMS-OPS-IMP-001, nên cấu hình alerts cho:

- [ ] Kafka consumer lag quá cao
- [ ] API error rate > 5%
- [ ] Face attendance xử lý > 5s
- [ ] Database connection pool > 80%
- [ ] JVM heap > 85%

---

## Chạy không có Kafka (local dev)

Đặt `KAFKA_ENABLED=false` trong `.env` — Spring Boot sẽ dùng `NoopKafkaEventPublisher`
(silent drop, không ảnh hưởng business logic).
