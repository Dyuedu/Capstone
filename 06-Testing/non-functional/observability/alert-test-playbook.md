# Alert Test Playbook

Use `docker compose --profile monitoring up -d prometheus grafana` before running these checks.

## High 4xx / Auth Failures

1. Run `ATTEMPTS=60 ./06-Testing/non-functional/security/rate-limit-test.sh`.
2. In Prometheus, query:

```promql
sum(rate(http_server_requests_seconds_count{job="ventourkid-api",status=~"4.."}[5m]))
```

3. Confirm auth or 4xx alert rules move to pending/firing if thresholds are exceeded long enough.

## Latency

1. Run `k6 run 06-Testing/non-functional/scalability/db-pool-stress.test.js`.
2. Query p95 latency:

```promql
histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{job="ventourkid-api"}[5m])))
```

## Target Down

1. Stop the API: `docker compose stop ventourkid-api`.
2. Wait for one scrape interval.
3. Verify `up{job="ventourkid-api"} == 0`.
4. Restart the API: `docker compose up -d ventourkid-api`.
