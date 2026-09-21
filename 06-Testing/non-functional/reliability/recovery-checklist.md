# Recovery Checklist

- [ ] `http://localhost:8080/actuator/health` returns `UP`.
- [ ] `http://localhost:8080/actuator/prometheus` is scrapeable.
- [ ] Login succeeds for the configured test account.
- [ ] Protected read endpoints return HTTP 200 with a valid token.
- [ ] Redis-backed rate-limit/session flows recover after Redis restart.
- [ ] Kafka-backed tracking or notification flows resume after Kafka restart.
- [ ] No sustained HTTP 5xx spike remains after 5 minutes.
- [ ] JVM heap returns below 85 percent after load stops.
- [ ] Hikari pending threads stay below 5.
- [ ] Grafana dashboard panels have fresh data after recovery.
