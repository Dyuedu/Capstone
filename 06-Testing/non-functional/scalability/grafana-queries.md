# Scalability Grafana Queries

Use these PromQL queries while running `db-pool-stress.test.js`, `kafka-burst.test.js`, and the load tests.

## HTTP Throughput

```promql
sum(rate(http_server_requests_seconds_count{job="ventourkid-api"}[1m]))
```

## HTTP Error Rate

```promql
sum(rate(http_server_requests_seconds_count{job="ventourkid-api",status=~"4..|5.."}[5m]))
/
sum(rate(http_server_requests_seconds_count{job="ventourkid-api"}[5m]))
```

## p95 Latency

```promql
histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{job="ventourkid-api"}[5m])))
```

## Hikari Pending Threads

```promql
max(hikaricp_connections_pending{job="ventourkid-api"})
```

## JVM Heap Usage

```promql
sum(jvm_memory_used_bytes{job="ventourkid-api",area="heap"})
/
sum(jvm_memory_max_bytes{job="ventourkid-api",area="heap"})
```

## Tracking Telemetry Accepted vs Rejected

```promql
sum by (status) (rate(tracking_telemetry_ingested_total[1m]))
```
