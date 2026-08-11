# Metrics Verification

## Required Endpoints

- `GET http://localhost:18080/actuator/health`
- `GET http://localhost:18080/actuator/prometheus`
- `GET http://localhost:9090/-/healthy`

## Required Metric Families

- `http_server_requests_seconds_count`
- `http_server_requests_seconds_bucket`
- `jvm_memory_used_bytes`
- `jvm_memory_max_bytes`
- `hikaricp_connections_active`
- `hikaricp_connections_pending`
- `process_cpu_usage`
- `system_cpu_usage`

## Verification Commands

```bash
curl -fsS http://localhost:18080/actuator/health
curl -fsS http://localhost:18080/actuator/prometheus | grep -E 'http_server_requests|jvm_memory|hikaricp'
curl -fsS 'http://localhost:9090/api/v1/query?query=up'
```

## Pass Criteria

- API health is `UP`.
- Prometheus target `ventourkid-api` has `up == 1`.
- Metrics continue updating during k6 load.
- Grafana panels show non-empty data for request rate, latency, error rate, heap, and Hikari pool.
