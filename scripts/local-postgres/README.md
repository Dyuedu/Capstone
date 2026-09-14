# Local PostgreSQL từ `public_backup_0909.sql`

Import snapshot `scripts/public_backup_0909.sql` vào Postgres Docker (có `pgvector`), rồi chạy các SQL bổ sung trong `05-Development/ventourkid-api/database/sql-reference`.

VentourKids **không dùng Flyway**. Schema trên Supabase đã nằm trong dump; file `V*.sql` chỉ chạy tay cho phần dump chưa có hoặc cần extension.

## 1. Chạy lần đầu

Trong `.env` (API chạy trên máy host):

```env
POSTGRES_URL=jdbc:postgresql://localhost:5432/ventourkids
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=ventourkids
POSTGRES_PORT=5432
```

Khởi động (lần đầu restore dump ~9MB, có thể 1–2 phút):

```powershell
docker compose -f docker-compose.local-db.yml up -d
docker compose -f docker-compose.local-db.yml logs -f postgres
```

Chờ log `database system is ready to accept connections` và healthcheck `healthy`.

Không chạy cùng profile `local-postgres` trong `docker-compose.yml` (cùng cổng 5432, volume khác, schema khác).

Import lại từ đầu:

```powershell
docker compose -f docker-compose.local-db.yml down -v
docker compose -f docker-compose.local-db.yml up -d
```

## 2. Dump 0909 đã có gì

Dump ngày 09/09/2026 (PostgreSQL 17, schema `public`) đã gồm phần lớn schema hiện tại, trong đó:

| Nhóm | Đã có trong dump |
|---|---|
| Face / incident | `face_embedding.embedding_source`, `incident_reports.operational_context_snapshot` |
| Checkpoint | `operation_checkpoints.destination_id` (V111) |
| Contract | `ck_contracts_status` có `TERMINATED` (V114); không còn cột OCR (V110) |
| Settlement / cancel | `tour_settlements` + `appendix_html` (V108/V109), `tour_cancellations` (V113) |
| Tracking | `ck_tracking_alert_type` gồm GEOFENCE (V116); telemetry không còn `heading`/`altitude`/`quality_flags` (V117) |
| Inspection fail | JSON trong `operation_plan_items.vehicle_inspection_config` — không cần bảng mới |

## 3. SQL bổ sung (đã gắn vào init)

`02_apply_sql_reference_delta.sh` chạy **sau** restore, chỉ các file idempotent còn liên quan code hiện tại:

| File | Lý do chạy lại |
|---|---|
| `V109__settlement_appendix_html.sql` | `ADD COLUMN IF NOT EXISTS appendix_html` |
| `V110__drop_contract_ocr_columns.sql` | `DROP COLUMN IF EXISTS` các cột OCR |
| `V111__operation_checkpoint_destination_id.sql` | cột + backfill + index |
| `V113__tour_cancellations.sql` | `CREATE TABLE IF NOT EXISTS` + seed policy `TOUR_CANCELLATION` |
| `V114__contracts_status_terminated.sql` | đảm bảo CHECK có `TERMINATED` |
| `V115__enable_unaccent_extension.sql` | **bắt buộc** — dump không `CREATE EXTENSION unaccent`; search tên trường/điểm fail nếu thiếu |
| `V116__restore_geofence_alert_types.sql` | CHECK geofence enter/exit |
| `V117__drop_unused_telemetry_columns.sql` | drop cột telemetry không dùng |

**Không** chạy cả thư mục `V*.sql`. File cũ (V36–V107) mô tả schema đã nằm trong dump; chạy lại có thể `DROP`/`ALTER` nhầm. **Không** chạy `V112__gps_guide_alert_types.sql` sau dump này — file đó xóa `GEOFENCE_*` rồi bị `V116` hoàn tác.

## 4. Chạy tay thêm (nếu volume đã tồn tại)

Init script **chỉ chạy khi volume trống**. Volume cũ: hoặc `down -v` rồi up lại, hoặc:

```powershell
docker exec -i ventourkid-local-postgres `
  psql -U postgres -d ventourkids -f /sql-reference/V115__enable_unaccent_extension.sql
```

Hoặc PowerShell từ host:

```powershell
Get-Content -Raw "05-Development\ventourkid-api\database\sql-reference\V115__enable_unaccent_extension.sql" |
  docker exec -i ventourkid-local-postgres psql -U postgres -d ventourkids
```

Danh sách gợi ý (cùng thứ tự init):

```text
V109, V110, V111, V113, V114, V115, V116, V117
```

Kiểm tra extension:

```powershell
docker exec -it ventourkid-local-postgres psql -U postgres -d ventourkids -c "\dx"
```

Cần thấy `vector` (schema `extensions`), `unaccent`, `pgcrypto`.

## 5. Kết nối API

- Spring Boot **trên host** (`.env` hiện tại): `jdbc:postgresql://localhost:5432/ventourkids`
- API **trong** `docker-compose.yml`: `localhost` là chính container API — phải đổi thành `jdbc:postgresql://host.docker.internal:5432/ventourkids` hoặc gắn cùng network với service `postgres` trong file này.

`ddl-auto: none` — app không tự migrate. Sau khi DB healthy, start API như bình thường.
