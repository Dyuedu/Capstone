# Disaster Recovery Runbook — VentourKids GPS Tracking System

> **Version:** 1.0  
> **Last updated:** 2026-07-20  
> **Owner:** Platform Engineering  
> **Severity classification:** P0 = full data loss / service down; P1 = degraded; P2 = partial

---

## 1. Backup Strategy Summary

| Component | Tool | Frequency | Retention | Offsite |
|-----------|------|-----------|-----------|---------|
| PostgreSQL | `pg_dump --format=custom` | Daily 02:00 VN | 14 days local / 90 days S3 | S3 (STANDARD_IA) |
| Mosquitto data | `tar -czf` | Daily 02:30 VN | 7 days local / 30 days S3 | S3 (STANDARD_IA) |
| Redis | AOF + RDB snapshot | Every 5 min RDB / AOF always-on | 24 h local | — |
| Application config | Git (encrypted secrets via Vault) | Continuous | Unlimited | GitHub |

**Prometheus alerting:** `tracking_backup_last_success_timestamp_seconds` — alert fires if no success within 26 hours.

---

## 2. RTO / RPO Targets

| Scenario | RTO | RPO |
|----------|-----|-----|
| DB corruption (single table) | ≤ 1 h | ≤ 24 h |
| Full DB host failure | ≤ 2 h | ≤ 24 h |
| MQTT broker failure | ≤ 30 min | ≤ 7 days (devices buffer) |
| Application container failure | ≤ 5 min | N/A (stateless) |
| Complete DC loss | ≤ 4 h | ≤ 24 h |

---

## 3. Incident Severity Criteria

| Severity | Criteria | On-call response |
|----------|----------|-----------------|
| **P0** | DB unreadable / full data loss | Immediate, all hands |
| **P1** | Ingestion pipeline down > 5 min | < 15 min |
| **P2** | Notification delivery failure | < 1 h |

---

## 4. Runbook Procedures

### 4.1 Restore PostgreSQL from pg_dump backup

```bash
# 1. Identify the most recent successful backup
ls -lth /var/backups/ventourkids/postgres/ | head -5
# or from S3:
aws s3 ls s3://${S3_BUCKET}/postgres/ --recursive | sort | tail -5

# 2. Download from S3 if needed
aws s3 cp s3://${S3_BUCKET}/postgres/<FILENAME>.dump /tmp/restore.dump

# 3. (If encrypted) Decrypt
gpg --output /tmp/restore.dump --decrypt /tmp/restore.dump.gpg

# 4. Create a new target database (DO NOT overwrite prod until verified)
PGPASSWORD=${PGPASSWORD} psql -h ${PGHOST} -U ${PGUSER} -c "CREATE DATABASE ventourkids_restore;"

# 5. Restore
PGPASSWORD=${PGPASSWORD} pg_restore \
  --host=${PGHOST} --username=${PGUSER} \
  --dbname=ventourkids_restore \
  --no-acl --no-owner --verbose \
  /tmp/restore.dump

# 6. Validate row counts on critical tables
PGPASSWORD=${PGPASSWORD} psql -h ${PGHOST} -U ${PGUSER} -d ventourkids_restore \
  -c "SELECT 'telemetry_events' AS t, COUNT(*) FROM telemetry_events
  UNION ALL SELECT 'gps_devices', COUNT(*) FROM gps_devices
  UNION ALL SELECT 'tracker_assignments', COUNT(*) FROM tracker_assignments;"

# 7. If validated, swap (blue-green or rename)
# psql -c "ALTER DATABASE ventourkids RENAME TO ventourkids_old;"
# psql -c "ALTER DATABASE ventourkids_restore RENAME TO ventourkids;"

# 8. Restart application
docker compose -f docker-compose.prod.yml restart ventourkid-api
```

### 4.2 Restore Mosquitto from archive

```bash
# 1. Stop Mosquitto
docker compose -f docker-compose.prod.yml stop mosquitto

# 2. Identify backup
ls -lth /var/backups/ventourkids/mosquitto/ | head -5

# 3. Restore data and config
tar -xzf /var/backups/ventourkids/mosquitto/<ARCHIVE>.tar.gz -C /

# 4. Verify dynsec plugin file exists
ls /mosquitto/data/dynsec.json

# 5. Restart Mosquitto
docker compose -f docker-compose.prod.yml start mosquitto

# 6. Verify MQTT TLS port is listening
nc -zv localhost 8883 && echo "OK"
```

### 4.3 Recover Redis state

Redis is used for:
- SSE ticket cache (TTL 60 s — self-heals on reconnect)
- Rate-limiting buckets (TTL ~60 s — self-heals)
- Realtime event stream (STREAM_RETENTION=15 min — older events lost on full flush)

```bash
# 1. Check RDB snapshot file
docker exec ventourkids-redis redis-cli BGSAVE

# 2. In worst case (complete flush), restart Redis and let AOF replay
docker compose -f docker-compose.prod.yml restart redis

# 3. Verify connectivity
docker exec ventourkids-redis redis-cli PING
```

> ⚠️ **Note:** Losing Redis state only affects active SSE sessions and in-flight rate-limit windows. All persistent data is in PostgreSQL.

### 4.4 Application container failure

```bash
# Restart failed container
docker compose -f docker-compose.prod.yml up -d --force-recreate ventourkid-api

# Monitor health endpoint
curl -f http://localhost:8080/actuator/health | jq .status
```

### 4.5 PITR — Point-In-Time Recovery (when provider supports WAL archiving)

> **RPO target with PITR: ≤ 5 minutes** | Without PITR: ≤ 24 hours (daily backup)

If the hosting provider supports WAL archiving (e.g., AWS RDS, Supabase, Neon):

```bash
# AWS RDS example — restore to a point in time
aws rds restore-db-instance-to-point-in-time \
  --source-db-instance-identifier ventourkids-prod \
  --target-db-instance-identifier ventourkids-pitr-restore \
  --restore-time "2026-07-20T03:00:00Z"

# Wait for available status
aws rds wait db-instance-available --db-instance-identifier ventourkids-pitr-restore

# Update application DSN to point to restored instance
# Then validate row counts per §4.1 step 6

# Self-hosted WAL-G / pgBackRest (if configured)
wal-g backup-fetch /var/lib/postgresql/data LATEST
wal-g wal-fetch 000000010000000000000001 /var/lib/postgresql/data/pg_wal/000000010000000000000001
# Then start postgres with recovery_target_time = 'YYYY-MM-DD HH:MM:SS'
```

> If provider does **not** support PITR, document this fact in the incident log and fall back to the daily backup (§4.1). RPO is 24 hours in this case.

---

## 5. DR Drill Schedule

| Drill type | Frequency | Owner | Last run | RTO achieved | Result |
|------------|-----------|-------|----------|--------------|--------|
| Full DB restore (staging) | Monthly | Platform | — | — | — |
| Mosquitto restore (staging) | Quarterly | Platform | — | — | — |
| Application failover | Monthly | DevOps | — | — | — |
| Backup alert fire test | Monthly | Monitoring | — | — | — |
| PITR drill (if supported) | Quarterly | Platform | — | — | — |

### Drill Procedure — Monthly DB Restore Drill (Full Steps)

**Pre-conditions:**
- Staging environment running with same docker-compose config as production
- `PGPASSWORD`, `PGHOST`, `PGUSER`, `S3_BUCKET` environment variables set

**Steps:**

```bash
# === STEP 1: Record start time ===
DRILL_START=$(date -u +%s)
echo "Drill started at: $(date -u)"

# === STEP 2: Run backup manually to get a fresh baseline ===
bash scripts/backup/backup_postgres.sh

# === STEP 3: Simulate data loss on staging restore DB ===
PGPASSWORD=${PGPASSWORD} psql -h ${PGHOST} -U ${PGUSER} \
  -c "DROP DATABASE IF EXISTS ventourkids_staging_restore;"

# === STEP 4: Follow §4.1 to restore from latest backup ===
# (copy commands from §4.1)

# === STEP 5: Validate critical tables ===
PGPASSWORD=${PGPASSWORD} psql -h ${PGHOST} -U ${PGUSER} -d ventourkids_staging_restore -c "
  SELECT tablename, n_live_tup
  FROM pg_stat_user_tables
  WHERE tablename IN (
    'telemetry_events','gps_devices','tracker_assignments',
    'latest_tracker_locations','tracking_alerts','gps_device_credentials'
  )
  ORDER BY tablename;
"

# === STEP 6: Run API smoke test against restored DB ===
DATABASE_URL=postgresql://${PGUSER}:${PGPASSWORD}@${PGHOST}/ventourkids_staging_restore \
  mvn test -pl 05-Development/ventourkid-api \
  -Dgroups="!integration" \
  -Dspring.profiles.active=staging-restore \
  -q

# === STEP 7: Record end time and compute RTO ===
DRILL_END=$(date -u +%s)
RTO_SECONDS=$((DRILL_END - DRILL_START))
echo "Drill completed. RTO: ${RTO_SECONDS}s ($(( RTO_SECONDS / 60 )) min)"
```

**Pass/Fail criteria:**
- ✅ PASS: All critical tables present with row count > 0, smoke test green, RTO ≤ 7 200 s (2 hours)
- ❌ FAIL: Any table missing, smoke test red, or RTO > 2 hours

**After drill — update the table above:**
```
Last run: YYYY-MM-DD
RTO achieved: X minutes
Result: PASS / FAIL
Notes: (any step that took longer than expected)
```

---

## 6. Contacts

| Role | Contact | Escalation |
|------|---------|-----------| 
| Platform Lead | (add oncall) | P0 immediate |
| DevOps | (add oncall) | P1 < 15 min |
| DBA | (add oncall) | P0/P1 DB |

---

## 7. Post-Incident Checklist

- [ ] Identify root cause
- [ ] Document timeline in incident log
- [ ] Verify backup health after resolution
- [ ] Update DR drill result table (§5)
- [ ] Create Jira ticket for preventive action
- [ ] Share post-mortem with team within 48 h
- [ ] If PITR was not available, evaluate enabling WAL archiving on provider
