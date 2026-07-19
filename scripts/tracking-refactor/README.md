# Tracking database refactor

These scripts are manual PostgreSQL migrations. They do not use Flyway and do
not modify `flyway_schema_history`.

## Run order

1. Take a fresh `pg_dump` backup and restore it into a staging database.
2. Run `00_preflight.sql`. Do not continue if it raises an exception.
3. Run `01_expand.sql` and `02_backfill.sql`.
4. Run `03_constraints.sql`.
5. Run `04_indexes.sql` separately because it uses `CREATE INDEX CONCURRENTLY`.
6. Run `05_seed_policies.sql` and `06_verify.sql`.
7. Deploy the tracking application changes.

All scripts except `04_indexes.sql` manage their own transaction. The expand
release keeps legacy tracking columns, so the previous application version can
still read the database. `90_contract_legacy.sql` is intentionally guarded and
must not be run until every application instance no longer reads legacy fields.

For Supabase, paste one file at a time into the SQL editor in the order above.
For `psql`, enable stop-on-error in the shell:

```powershell
$env:PGOPTIONS = '--client-min-messages=warning'
psql $env:POSTGRES_URL -v ON_ERROR_STOP=1 -f scripts/tracking-refactor/00_preflight.sql
```

