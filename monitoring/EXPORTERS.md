# Monitoring Exporter Policy

Default monitoring is intentionally small:

| Component | Default? | Reason |
| --- | --- | --- |
| Spring Boot actuator | Yes | Covers API, JVM, Hikari/Supabase-through-app, business metrics, media/face custom metrics |
| Kafka exporter | Only with `monitoring` profile | Needed for consumer lag and topic throughput |
| Prometheus/Grafana | Only with `monitoring` profile | Local observability UI and alert rule evaluation |
| Redis exporter | No | Optional debugging only; Redis is not a primary business SLO here |
| Node exporter | No | Host metrics are noisy for day-to-day app dev |
| cAdvisor | No | Heavy and noisy; use only for container resource debugging |
| Elasticsearch exporter | No | Optional debugging only |
| CloudWatch exporter | No | Prefer AWS/Supabase/LiveKit managed dashboards in production |

Optional commands:

```bash
docker compose --profile infra-observability up -d redis-exporter node-exporter cadvisor elasticsearch-exporter
docker compose --profile cloud-observability up -d cloudwatch-exporter
docker compose --profile livekit up -d livekit
```

S3 request metrics still require AWS-side request metrics to be enabled on the
bucket. Production backup/restore status for Supabase should be monitored in
Supabase, not by running a local Postgres exporter.
