# Import SQL backup into local Postgres

One command after cloning (from repo root):

```bash
docker compose -f docker-compose.import-backup.yml down -v
docker compose -f docker-compose.import-backup.yml up -d
docker compose -f docker-compose.import-backup.yml logs -f postgres-restore
```

When restore logs end with `Database import completed successfully`, Postgres is ready on `localhost:5432` (db/user/password: `ventourkids` / `postgres` / `postgres`).

## What it does

1. Starts `pgvector/pgvector:pg17`.
2. On first volume init, installs **`extensions.vector`** (`scripts/00_prepare_extensions.sql`) so Supabase-style dumps can create `face_embedding`.
3. Restores **`scripts/public_backup_1309.sql`** (override with `BACKUP_FILE=...`).
4. Verifies `public.accounts` and `public.face_embedding` exist (fails the restore container if not).

## API connection

```env
POSTGRES_URL=jdbc:postgresql://localhost:5432/ventourkids
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
```

## Notes

- Re-running `up` without `down -v` **skips** restore if `accounts` already exists.
- To switch dump or fix a failed import: always `down -v` first.
- Optional post-dump Flyway patches (usually not needed for a full dump):

  ```bash
  APPLY_SQL_REFERENCE=1 docker compose -f docker-compose.import-backup.yml run --rm postgres-restore
  ```
