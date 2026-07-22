# VentourKids Monitoring

This repo now uses a lightweight monitoring default.

## Default local stack

```bash
docker compose up -d redis kafka elasticsearch ventourkid-api ventourkid-web nginx
```

No Postgres container is used. The API connects to Supabase through
`POSTGRES_URL`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`.

## Lightweight monitoring

```bash
docker compose --profile monitoring up -d prometheus grafana
```

URLs:

| Service | URL | Notes |
| --- | --- | --- |
| API metrics | http://localhost:18080/actuator/prometheus | Spring Boot, JVM, Hikari, business metrics |
| Prometheus | http://localhost:9090 | Profile: `monitoring` |
| Grafana | http://localhost:3000 | admin / ventourkids |

Prometheus scrapes only:

| Job | Target | Purpose |
| --- | --- | --- |
| `ventourkid-api` | `ventourkid-api:8080/actuator/prometheus` | API uptime, HTTP status, p95/p99, JVM, Hikari, Supabase-through-app, auth/business/media metrics |
| `kafka` | `kafka-exporter:9308` | Kafka topic throughput and consumer lag |
| `prometheus` | `localhost:9090` | Prometheus self-monitoring |

Alert rules live in `monitoring/prometheus/rules/ventourkids-alerts.yml`.

## Optional old/heavy exporters

These are no longer part of the default monitoring path.

```bash
docker compose --profile infra-observability up -d \
  redis-exporter node-exporter cadvisor elasticsearch-exporter

docker compose --profile cloud-observability up -d cloudwatch-exporter
```

Use them only when debugging host/container/S3 infrastructure. The main project
signals should come from the API and managed-provider dashboards.

## What is monitored

- API Spring Boot: uptime, request rate, 4xx/5xx, p95/p99 latency.
- Supabase/Postgres through app: Hikari pool usage/timeouts, lock waiters, slow active queries.
- Auth/security: login/OTP failures through HTTP status, 401/403 spikes, rate-limit hits, admin role/permission audit activity.
- Booking/operation: stuck bookings, near-date operation plans that are not ready, roster not locked, missing lead operator.
- Roster/student data: import status, failed recent imports, duplicate roster identities, missing parent contact hash, retention overdue.
- Media/face: upload counters already in API, face processing latency, failed/stuck face processing, match quality.
- Kafka: producer send/error counters from the API plus consumer lag from Kafka exporter.
- LiveKit: production uses LiveKit Cloud. Keep local LiveKit under the `livekit` profile. The API exposes active rooms, viewer count, join failures, publish/control failures, stuck live sessions, and webhook failures through `/actuator/prometheus`.

## Metric safety

Keep labels low-cardinality and privacy-safe. Do not add labels such as
`studentId`, `mediaId`, `accountId`, `filename`, face vectors, or signed S3 URLs.
