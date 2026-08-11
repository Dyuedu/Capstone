# Chaos Playbook

Run only against local or staging. The project uses Supabase for Postgres, so do not start or kill a local Postgres container for this test set.

## Redis Interruption

1. Start the base stack.
2. Run `k6 run 06-Testing/non-functional/k6/auth/load.test.js`.
3. Stop Redis for 60 seconds: `docker compose stop redis`.
4. Start Redis again: `docker compose up -d redis`.
5. Verify login failures recover and no manual API restart is needed.

## Kafka Interruption

1. Run tracking load: `k6 run 06-Testing/non-functional/k6/tracking/load.test.js`.
2. Stop Kafka: `docker compose stop kafka`.
3. Observe API behavior and Prometheus alerts for broker/producer failures.
4. Restart Kafka: `docker compose up -d kafka`.
5. Confirm telemetry and async flows recover.

## API Restart During Load

1. Run `k6 run 06-Testing/non-functional/reliability/spike.test.js`.
2. Restart API: `docker compose restart ventourkid-api`.
3. Confirm nginx routes requests again after health check recovery.

## Evidence to Capture

- k6 summary output.
- `/actuator/health` before, during, and after fault.
- Prometheus screenshots or query exports for HTTP 5xx, p95 latency, JVM heap, and Hikari pending threads.
