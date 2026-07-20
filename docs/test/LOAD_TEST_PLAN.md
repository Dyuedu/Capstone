# Load Test Plan — GPS Tracking System
> Version: 1.0 | Created: 2026-07-20 | Tool: k6 | Env: staging isolated

---

## Mục Tiêu

Kiểm tra roadmap §7 line 116:

> *"Load baseline 500 thiết bị gửi mỗi 5 giây, reconnect burst gấp năm lần;
> mục tiêu không mất event, không tạo duplicate side effect,
> p95 ingestion dưới 300 ms và live update dưới 2 giây."*

---

## SLO (Service Level Objectives)

| Metric | SLO Target | Đo bằng |
|---|---|---|
| **p95 ingestion latency** | < 300 ms | k6 `http_req_duration{p(95)}` |
| **p99 ingestion latency** | < 600 ms | k6 `http_req_duration{p(99)}` |
| **SSE live update latency** | < 2 000 ms (event→SSE client) | k6 custom metric |
| **Throughput** | ≥ 100 RPS sustained | k6 `http_reqs` |
| **Error rate** | < 0.1% (excluding intentional 429) | k6 `http_req_failed` |
| **Event loss** | 0 events | DB row count vs sent count |
| **Duplicate side effects** | 0 duplicate `telemetry_events` rows | DB unique violation count |
| **Kafka lag** | < 1 000 msgs | Prometheus `kafka_consumer_group_lag` |
| **Outbox backlog** | < 60 s processing delay | Prometheus `tracking.outbox.backlog` |
| **DB pool** | < 80% saturation | Prometheus `hikaricp_connections_active` |

---

## Công Cụ

| Layer | Tool | Lý do chọn |
|---|---|---|
| REST load | **k6** v0.52+ | JS scripting, thresholds tích hợp, Prometheus output |
| MQTT load | **mqttbench** hoặc k6-mqtt extension | Native MQTT protocol |
| Monitoring | **Prometheus + Grafana** | Dashboards đã có sẵn |
| DB validation | **psql** scripts | Row-count audit sau test |

### Cài đặt k6

```bash
# Windows (Chocolatey)
choco install k6

# Chạy test với Prometheus remote write
k6 run --out experimental-prometheus-rw=http://localhost:9090/api/v1/write scripts/k6/load_baseline.js
```

---

## Seed Data Trước Khi Test

```sql
-- Tạo 500 GPS devices ở trạng thái READY với credentials
-- File: tests/load/seed/500_devices_seed.sql

DO $$
DECLARE
  i INT;
  device_id UUID;
  credential_id UUID;
BEGIN
  FOR i IN 1..500 LOOP
    device_id := gen_random_uuid();
    credential_id := gen_random_uuid();

    INSERT INTO gps_devices (id, device_code, label, status, provisioning_status, created_at, updated_at)
    VALUES (device_id, 'LOAD-TEST-' || LPAD(i::text, 4, '0'), 'Load Test Device ' || i,
            'READY', 'READY', now(), now());

    INSERT INTO gps_device_credentials (id, device_id, status, hmac_secret_encrypted, broker_sync_status, created_at, updated_at)
    VALUES (credential_id, device_id, 'ACTIVE', 'test-secret-' || i,
            'SYNCED', now(), now());
  END LOOP;
END $$;

-- Tạo 1 operation plan với 500 tracker assignments
-- (operation_vehicles + tracker_assignments)
```

---

## LT-01 — Baseline: 500 Thiết Bị × 5s

**Mô tả:** Tất cả 500 thiết bị gửi POSITION mỗi 5 giây trong 10 phút.

**Rate:** 500 devices / 5s = **100 RPS**

```javascript
// tests/load/k6/lt_01_baseline.js
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Trend, Counter } from 'k6/metrics';

const ingestionLatency = new Trend('tracking_ingestion_latency', true);
const eventsSent = new Counter('tracking_events_sent');
const eventsAccepted = new Counter('tracking_events_accepted');

export const options = {
  scenarios: {
    devices: {
      executor: 'constant-vus',
      vus: 500,
      duration: '10m',
    },
  },
  thresholds: {
    'tracking_ingestion_latency': ['p(95)<300', 'p(99)<600'],
    'http_req_failed': ['rate<0.001'],  // < 0.1%
    'http_req_duration': ['p(95)<300'],
  },
};

const DEVICES = JSON.parse(open('../../load/seed/devices.json')); // 500 devices
const API_BASE = __ENV.API_BASE || 'http://localhost:8080';

export default function () {
  const device = DEVICES[__VU - 1];  // each VU = 1 device
  const now = new Date().toISOString();

  const payload = JSON.stringify({
    deviceCode: device.code,
    credentialRef: device.credentialRef,
    bootId: device.bootId,
    eventId: `${device.code}-${Date.now()}-${Math.random().toString(36).substr(2,9)}`,
    sequenceNo: __ITER,
    eventType: 'POSITION',
    nonce: generateNonce(),
    signature: device.signPayload(/* canonical */),
    latitude: 21.0278 + (Math.random() - 0.5) * 0.01,
    longitude: 105.8342 + (Math.random() - 0.5) * 0.01,
    accuracyMeters: 5,
    sourceType: 'GPS',
    speedKph: 30 + Math.random() * 20,
    headingDegrees: 90,
    batteryLevel: 80,
    signalQuality: 90,
    firmwareVersion: '2.1.0',
    isBuffered: false,
    recordedAt: now,
  });

  const start = Date.now();
  const res = http.post(`${API_BASE}/api/tracking/telemetry`, payload, {
    headers: { 'Content-Type': 'application/json' },
    timeout: '5s',
  });
  const latency = Date.now() - start;

  eventsSent.add(1);
  ingestionLatency.add(latency);

  check(res, {
    'status is 202': (r) => r.status === 202,
    'has telemetryEventId': (r) => r.json('telemetryEventId') !== undefined,
  });

  if (res.status === 202) eventsAccepted.add(1);

  sleep(5); // 5s interval per device
}
```

**Expected results:**

| Metric | Expected |
|---|---|
| Total events | 500 VUs × 120 iter × 10min = ~60 000 |
| p95 latency | < 300 ms |
| Error rate | < 0.1% |
| DB row count | = eventsSent count (0 loss) |

---

## LT-02 — Reconnect Burst (5× normal load)

**Mô tả:** Mô phỏng kịch bản 500 thiết bị mất kết nối đồng thời và reconnect cùng lúc (burst).

**Rate:** 500 × 5 = **2 500 VUs trong 30 giây đầu**, sau đó xuống 500 VUs.

```javascript
// tests/load/k6/lt_02_reconnect_burst.js
export const options = {
  scenarios: {
    burst_reconnect: {
      executor: 'ramping-vus',
      stages: [
        { target: 2500, duration: '30s' },  // burst: 5× normal
        { target: 500,  duration: '30s' },  // return to normal
        { target: 500,  duration: '5m' },   // steady state
        { target: 0,    duration: '30s' },  // ramp down
      ],
    },
  },
  thresholds: {
    'http_req_duration': ['p(95)<500'],   // relaxed during burst
    'http_req_failed': ['rate<0.01'],     // < 1% during burst (429s expected)
  },
};
```

**Scenario:**
1. 500 devices đang gửi bình thường
2. Simulate network outage: tất cả dừng 60s
3. Reconnect burst: 500 devices × 5 packets buffered mỗi cái = 2 500 packets cùng lúc
4. Verify: không mất event, không duplicate, rate-limiter trả 429 cho burst vượt quota

---

## LT-03 — MQTT Ingestion Baseline

**Mô tả:** 500 thiết bị publish qua MQTT TLS `8883`, mỗi 5s.

> **Lưu ý:** Cần `mqttbench` hoặc custom k6-mqtt extension. Chạy song song với LT-01 để so sánh latency REST vs MQTT.

```bash
# mqttbench config: tests/load/mqtt/lt_03_mqtt_baseline.conf
[config]
broker = ssl://localhost:8883
devices = 500
interval_ms = 5000
duration_sec = 600
tls_cert = mosquitto/certs/ca.crt
qos = 1
payload_template = tests/load/mqtt/position_payload.json.tmpl
```

**SLO bổ sung cho MQTT:**
- MQTT message delivery rate ≥ 99.9% (QoS 1)
- Backend ingestion từ MQTT tương đương REST (p95 < 300ms)

---

## LT-04 — SSE Live Update Latency

**Mô tả:** Đo thời gian từ lúc device gửi POSITION đến lúc SSE client nhận `location.updated`.

**Setup:**
- 10 SSE consumers (manager accounts)
- 500 devices gửi bình thường

```javascript
// tests/load/k6/lt_04_sse_latency.js
import { WebSocket } from 'k6/experimental/websockets';
// Note: k6 dùng EventSource polyfill cho SSE

export const options = {
  scenarios: {
    sse_consumers: {
      executor: 'constant-vus',
      vus: 10,  // 10 manager viewers
      duration: '5m',
    },
  },
  thresholds: {
    'sse_update_latency': ['p(95)<2000'],  // < 2s SLO
  },
};

const sseLatency = new Trend('sse_update_latency', true);

export default function () {
  // 1. Get ticket
  const ticket = getRealtimeTicket();

  // 2. Connect SSE
  const url = `http://localhost:8080/api/tracking/stream?ticket=${ticket}`;
  
  // 3. Measure: server sends location.updated event
  //    correlation: match telemetryEventId in SSE event payload to sent request timestamp
  
  // pseudocode — actual implementation via EventSource + k6 custom metrics
  listenAndMeasure(url, sseLatency, Duration.ofSeconds(30));
}
```

---

## LT-05 — Database Stress

**Mô tả:** Kiểm tra performance DB với 60 000+ events (sau LT-01).

```sql
-- Chạy sau LT-01, kiểm tra query performance
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM telemetry_events
WHERE device_id = :deviceId
ORDER BY recorded_at DESC
LIMIT 100;

-- Expected: Index Scan using idx_telemetry_device_recorded_at → < 10ms

EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM latest_tracker_locations
WHERE assignment_id IN (
  SELECT id FROM tracker_assignments
  WHERE operation_vehicle_id IN (
    SELECT id FROM operation_vehicles WHERE operation_plan_id = :planId
  )
);
-- Expected: Index Scan → < 50ms

-- Purge test: verify retention service xóa đúng
SELECT count(*) FROM telemetry_events WHERE recorded_at < now() - interval '30 days';
```

---

## LT-06 — Soak Test (Endurance)

**Mô tả:** 200 thiết bị gửi liên tục trong 2 giờ để phát hiện memory leak, connection pool exhaustion.

```javascript
export const options = {
  scenarios: {
    soak: {
      executor: 'constant-vus',
      vus: 200,
      duration: '2h',
    },
  },
  thresholds: {
    'http_req_duration': ['p(95)<400'],  // slightly relaxed for soak
    'http_req_failed': ['rate<0.001'],
  },
};
```

**Monitor trong quá trình chạy:**
- `hikaricp_connections_active` không tăng liên tục
- JVM heap không OOM (< 80% heap sustained)
- Redis memory stable
- Kafka consumer group lag không tăng liên tục

---

## Validation Post-Load

```bash
# Chạy sau mỗi load test scenario
# tests/load/scripts/validate_load_results.sh

#!/bin/bash
API_BASE=${API_BASE:-http://localhost:8080}

# 1. Đếm events trong DB
DB_COUNT=$(psql $DATABASE_URL -t -c "SELECT count(*) FROM telemetry_events WHERE created_at > NOW() - INTERVAL '1 hour';")
echo "DB events: $DB_COUNT"
echo "Sent events: $EVENTS_SENT"

if [ "$DB_COUNT" -lt "$((EVENTS_SENT * 999 / 1000))" ]; then
  echo "FAIL: Event loss > 0.1%"
  exit 1
fi

# 2. Kiểm tra duplicate (không event nào bị duplicate bởi pipeline)
DUPE_COUNT=$(psql $DATABASE_URL -t -c "
  SELECT count(*) FROM (
    SELECT event_id, count(*) c FROM telemetry_events
    WHERE created_at > NOW() - INTERVAL '1 hour'
    GROUP BY event_id HAVING count(*) > 1
  ) t;
")
if [ "$DUPE_COUNT" -gt "0" ]; then
  echo "FAIL: $DUPE_COUNT duplicate event_ids found"
  exit 1
fi

# 3. Kiểm tra outbox backlog
OUTBOX_PENDING=$(psql $DATABASE_URL -t -c "
  SELECT count(*) FROM tracking_processing_outbox
  WHERE dispatched_at IS NULL AND created_at < NOW() - INTERVAL '60 seconds';
")
if [ "$OUTBOX_PENDING" -gt "0" ]; then
  echo "FAIL: Outbox backlog > 60s: $OUTBOX_PENDING pending items"
  exit 1
fi

echo "PASS: All load test validations passed"
```

---

## Kết Quả Mong Đợi (Summary)

| Test | VUs | Duration | p95 Target | Error Rate |
|---|---|---|---|---|
| LT-01 Baseline | 500 | 10 min | < 300ms | < 0.1% |
| LT-02 Reconnect Burst | 2 500 (peak) | 7 min | < 500ms | < 1% |
| LT-03 MQTT Baseline | 500 | 10 min | < 300ms | < 0.1% |
| LT-04 SSE Latency | 10 SSE + 500 device | 5 min | SSE < 2 000ms | < 0.1% |
| LT-05 DB Stress | N/A (post-LT-01) | N/A | Index scan < 10ms | N/A |
| LT-06 Soak | 200 | 2 hours | < 400ms | < 0.1% |

---

## CI Integration

```yaml
# .github/workflows/load-test.yml (chỉ chạy khi có tag release)
name: Load Test
on:
  push:
    tags: ['v*']

jobs:
  load-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Start stack
        run: docker compose --profile load-test up -d
      - name: Seed data
        run: psql $DATABASE_URL < tests/load/seed/500_devices_seed.sql
      - name: Run LT-01 Baseline
        run: k6 run tests/load/k6/lt_01_baseline.js --out json=results/lt01.json
      - name: Validate results
        run: bash tests/load/scripts/validate_load_results.sh
      - name: Upload results
        uses: actions/upload-artifact@v4
        with:
          name: load-test-results
          path: results/
```

---

## Hướng Dẫn Triage Khi SLO Bị Vi Phạm

| Triệu chứng | Kiểm tra đầu tiên |
|---|---|
| p95 > 300ms | Prometheus `hikaricp_connections_active` → DB pool saturation? |
| p95 > 300ms | `tracking.telemetry.ingestion.latency` phân tách theo source → bottleneck REST hay MQTT? |
| Event loss | Kafka consumer lag → consumer chậm hay chết? |
| Duplicate side effects | `telemetry_events` unique constraint violation log |
| SSE > 2s | Redis stream backlog, `clients` ConcurrentHashMap size |
| OOM / heap pressure | Heap dump → check `ConcurrentHashMap<UUID, Client>` trong TrackingSseService |
| Outbox backlog > 60s | `TrackingOutboxDispatcher` scheduler running? `@Scheduled` thread pool exhausted? |
