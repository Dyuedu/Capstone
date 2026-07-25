from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DBML_PATH = ROOT / "06-Testing" / "AI" / "KTBMS-APP-OVERVIEW-DBDIAGRAM.dbml"
OUTPUT_PATH = ROOT / "06-Testing" / "AI" / "KTBMS-FINAL-REPORT-DATABASE-DESIGN-P492-554.md"


@dataclass
class Column:
    name: str
    raw_type: str
    attrs: str = ""
    pk: bool = False
    fk_target: str | None = None


@dataclass
class Table:
    name: str
    columns: list[Column] = field(default_factory=list)
    composite_pk: set[str] = field(default_factory=set)


GROUPS = [
    {
        "title": "Identity Access",
        "figure": "Figure 63: Database Design - Identity Access",
        "tables": [
            "accounts",
            "roles",
            "account_roles",
            "user_profiles",
            "audit_logs",
            "data_anonymization_requests",
            "schools",
            "school_representative_registration_requests",
            "document_metadata",
        ],
        "intro": "This sub-diagram covers account identity, role assignment, user profiles, audit trails, privacy requests, school master data, school representative onboarding, and uploaded document metadata.",
        "points": [
            "accounts is the central identity record for authenticated and registered actors.",
            "roles and account_roles implement role-based access assignment; permission payloads are stored in roles.permissions JSONB.",
            "user_profiles stores role-specific profile information for school staff, guides, parents, and internal staff.",
            "school_representative_registration_requests manages school representative registration review and revision workflow.",
            "audit_logs and data_anonymization_requests provide traceability and privacy lifecycle support.",
            "document_metadata stores uploaded file metadata reused by registration, catalog, booking, media, and evidence workflows.",
        ],
        "cross": "user_profiles.school_id links Identity Access to School Management. Account identifiers are referenced across booking, operations, attendance, media, tracking, livestream, AI, and administration features.",
    },
    {
        "title": "Tour Catalog and Content",
        "figure": "Figure 64: Database Design - Tour Catalog and Content",
        "tables": [
            "destinations",
            "activity_templates",
            "tour_packages",
            "tour_package_itinerary_item",
            "tour_package_images",
            "blog_posts",
        ],
        "intro": "This sub-diagram manages destination partners, reusable activities, published tour packages, package itinerary items, package images, and public blog content.",
        "points": [
            "destinations stores venue and destination partner information.",
            "activity_templates defines reusable activities that belong to destinations.",
            "tour_packages represents catalog products that can be drafted, published, archived, or deactivated.",
            "tour_package_itinerary_item composes package schedules from normal activities and pickup/dropoff placeholders.",
            "tour_package_images links package media to document metadata and identifies cover images.",
            "blog_posts stores news, announcements, policy updates, and tour story content.",
        ],
        "cross": "Catalog data is consumed by booking and operation planning. Images and blogs connect to document metadata and account authorship.",
    },
    {
        "title": "Booking and Contracts",
        "figure": "Figure 65: Database Design - Booking and Contracts",
        "tables": [
            "bookings",
            "booking_versions",
            "contract_templates",
            "contracts",
            "transactions",
        ],
        "intro": "This sub-diagram manages school trip requests, proposal versions, reusable contract templates, generated contracts, and payment transactions.",
        "points": [
            "bookings is the main school trip request and sales workflow record.",
            "booking_versions stores versioned proposal details and snapshots for each booking.",
            "contract_templates stores reusable contract content and clause definitions.",
            "contracts binds an accepted booking version to a generated or signed contract record.",
            "transactions records payment and refund events associated with contracts.",
        ],
        "cross": "Bookings link school representatives, schools, tour packages, operation plans, contracts, incidents, media, and payment records.",
    },
    {
        "title": "Operations and Roster",
        "figure": "Figure 66: Database Design - Operations and Roster",
        "tables": [
            "operation_plans",
            "operation_checkpoints",
            "operation_vehicles",
            "operation_vehicle_rosters",
            "booking_roster_students",
            "booking_roster_accompanying",
            "roster_import_batches",
            "parent_links",
        ],
        "intro": "This sub-diagram manages executable operation plans, checkpoints, assigned vehicles, vehicle rosters, imported students, accompanying participants, import batches, and parent links.",
        "points": [
            "operation_plans converts an approved booking into an executable tour operation.",
            "operation_checkpoints stores ordered stops and activities in the operation route.",
            "operation_vehicles assigns physical vehicles and tour guides to the operation plan.",
            "operation_vehicle_rosters maps students to vehicles for day-of-trip execution.",
            "booking_roster_students and booking_roster_accompanying store imported participants and accompanying adults.",
            "roster_import_batches stores import file metadata, validation results, and uploaded-by traceability.",
            "parent_links links parent profiles to roster students or accompanying records.",
        ],
        "cross": "Operations depend on bookings, schools, accounts, user profiles, transport vehicles, attendance, tracking, livestream, media, and incidents.",
    },
    {
        "title": "Transport and Tracking Input",
        "figure": "Figure 67: Database Design - Transport and Tracking Input",
        "tables": [
            "transport_providers",
            "vehicles",
            "gps_devices",
            "gps_device_credentials",
            "tracker_assignments",
            "telemetry_events",
        ],
        "intro": "This sub-diagram manages transport providers, vehicle registry data, GPS device inventory, device credentials, tracker assignment, and raw telemetry ingestion.",
        "points": [
            "transport_providers stores partner transport company information.",
            "vehicles stores physical vehicle records and capacity data.",
            "gps_devices stores provisioned tracker devices and runtime status.",
            "gps_device_credentials stores authentication credential metadata for devices.",
            "tracker_assignments maps a GPS device to an operation plan and optional roster student context.",
            "telemetry_events stores raw GPS/LBS events submitted by devices.",
        ],
        "cross": "Tracking input connects transport assets with operation plans and roster students, then feeds journeys, checkpoint events, alerts, and incident response.",
    },
    {
        "title": "Tracking, Incident and Attendance",
        "figure": "Figure 68: Database Design - Tracking, Incident and Attendance",
        "tables": [
            "vehicle_journeys",
            "operation_checkpoint_events",
            "tracking_alerts",
            "incident_reports",
            "attendance_sessions",
            "attendance_records",
            "face_embedding",
        ],
        "intro": "This sub-diagram manages live vehicle journeys, checkpoint arrival/departure events, tracking alerts, incident reports, attendance sessions, attendance records, and face embeddings.",
        "points": [
            "vehicle_journeys records the movement lifecycle of assigned vehicles during a trip.",
            "operation_checkpoint_events records actual checkpoint arrivals and departures.",
            "tracking_alerts stores tracking anomalies and their acknowledgement or resolution state.",
            "incident_reports stores operational incidents reported during a tour.",
            "attendance_sessions opens and closes attendance-taking sessions per tour/checkpoint context.",
            "attendance_records stores per-student attendance outcomes and manual override traceability.",
            "face_embedding stores roster-student face vectors used for face attendance support.",
        ],
        "cross": "This area depends on operation plans, checkpoints, vehicles, telemetry, accounts, roster students, and bookings.",
    },
    {
        "title": "Media, Livestream and AI",
        "figure": "Figure 69: Database Design - Media, Livestream and AI",
        "tables": [
            "tour_media",
            "livestream_sessions",
            "livestream_session_audiences",
            "ai_conversation",
            "ai_message",
            "ai_knowledge_chunk",
            "system_policies",
        ],
        "intro": "This sub-diagram manages tour media, livestream session metadata, livestream audience scope, AI chat conversations, AI messages, AI knowledge chunks, and configurable system policies.",
        "points": [
            "tour_media stores uploaded tour media, moderation status, and storage/document linkage.",
            "livestream_sessions stores live room/session metadata for tour contexts.",
            "livestream_session_audiences defines which operation vehicles can access a livestream.",
            "ai_conversation and ai_message store chatbot sessions and message history.",
            "ai_knowledge_chunk stores indexed knowledge content and embeddings for retrieval.",
            "system_policies stores configurable policy switches and JSONB policy payloads.",
        ],
        "cross": "Media and livestream features connect to accounts, bookings, operation plans, operation checkpoints, operation vehicles, and document metadata. AI features connect to accounts and admin-managed policies.",
    },
]


TABLE_DESCRIPTIONS = {
    "accounts": "Central identity record for authenticated users.",
    "roles": "System role definitions and JSONB permission payload.",
    "account_roles": "Many-to-many assignment between accounts and roles.",
    "user_profiles": "Role-specific profile information for actors.",
    "audit_logs": "Cross-system audit events and status transitions.",
    "data_anonymization_requests": "Privacy and account anonymization workflow.",
    "schools": "School master data used by identity and booking domains.",
    "school_representative_registration_requests": "School representative registration review workflow.",
    "document_metadata": "Shared uploaded-file metadata used as proof documents and media references.",
    "destinations": "Destination and venue master data.",
    "activity_templates": "Reusable activities linked to destinations.",
    "tour_packages": "Reusable tour package definitions.",
    "tour_package_itinerary_item": "Ordered itinerary items for tour packages.",
    "tour_package_images": "Package image metadata and cover ordering.",
    "blog_posts": "Public and admin blog content.",
    "bookings": "Main booking and trip request record.",
    "booking_versions": "Versioned sales proposal details for each booking.",
    "contract_templates": "Reusable contract template definitions.",
    "contracts": "Contract generated from a booking version.",
    "transactions": "Payment transaction records for contracts.",
    "operation_plans": "Executable tour plan created from a booking.",
    "operation_checkpoints": "Ordered stops and checkpoints in an operation plan.",
    "operation_vehicles": "Vehicles assigned to an operation plan.",
    "operation_vehicle_rosters": "Student-to-vehicle assignment records.",
    "booking_roster_students": "Imported roster students for a plan.",
    "booking_roster_accompanying": "Accompanying participants in a trip roster.",
    "roster_import_batches": "Metadata for roster import files and results.",
    "parent_links": "Parent-to-child or trip roster links.",
    "transport_providers": "Transport company and provider master data.",
    "vehicles": "Vehicle registry records.",
    "gps_devices": "GPS device inventory and runtime state.",
    "gps_device_credentials": "Device authentication credential metadata.",
    "tracker_assignments": "Device assignment to operation or student context.",
    "telemetry_events": "Raw tracking telemetry events from devices.",
    "vehicle_journeys": "Journey state for operation vehicles.",
    "operation_checkpoint_events": "Arrival and departure events at checkpoints.",
    "tracking_alerts": "Tracking alerts and resolution metadata.",
    "incident_reports": "Operational incident reports.",
    "attendance_sessions": "Attendance session header per tour/checkpoint.",
    "attendance_records": "Per-student attendance result.",
    "face_embedding": "Face vector data for roster students.",
    "tour_media": "Tour media metadata and moderation status.",
    "livestream_sessions": "Livestream room/session metadata.",
    "livestream_session_audiences": "Vehicle-level audience scope for livestreams.",
    "ai_conversation": "AI chatbot conversation session.",
    "ai_message": "Messages inside AI conversations.",
    "ai_knowledge_chunk": "AI knowledge chunks with embedding data.",
    "system_policies": "Configurable policy records.",
}


DATABASE_DESCRIPTION_DETAILS = {
    "accounts": "Stores the central login and identity information for every system actor, including authentication identifier, account status, accepted terms, provider type, and audit timestamps.",
    "roles": "Defines system roles used by RBAC, including role code, display name, system-role flag, description, and JSONB permission payload consumed by authorization checks.",
    "account_roles": "Maps accounts to roles as a many-to-many relationship so one account can hold multiple responsibilities across administration, school, operation, and mobile workflows.",
    "user_profiles": "Stores role-specific profile data for actors such as school representatives, guides, parents, and staff, including school linkage, contact details, guide code, license URL, and flexible attributes.",
    "audit_logs": "Records important system actions and status transitions with actor, target, domain, action, reason, payload, and timestamp for traceability and investigation.",
    "data_anonymization_requests": "Tracks privacy lifecycle requests where a requester asks to anonymize a target account, including request status, reason, resolver, resolution time, and created timestamp.",
    "schools": "Stores school master data used by onboarding, booking, roster, and operations, including school name, address, contact channels, code, verification status, and timestamps.",
    "school_representative_registration_requests": "Manages the school representative onboarding workflow, including account/profile linkage, selected or candidate school, proof document, review status, revision history, and approval metadata.",
    "document_metadata": "Stores metadata for uploaded objects across the system, including storage bucket, object key, MIME type, size, checksum, filename, visibility, provider, ETag, and version ID.",
    "destinations": "Stores destination partner and venue information used in tour catalogs, including address, contact person, email, phone, coordinates, current price, status, and timestamps.",
    "activity_templates": "Defines reusable activity templates under destinations so catalog and operation plans can compose itineraries consistently with activity name, detail, kind, status, and timestamps.",
    "tour_packages": "Stores reusable tour package products with pricing, capacity, duration, grade target, tags, description, publication status, and staff ownership metadata.",
    "tour_package_itinerary_item": "Stores ordered itinerary items for each tour package, linking normal activities or pickup/dropoff placeholders with time, title, description, kind, and sort order.",
    "tour_package_images": "Links uploaded document metadata to tour packages as gallery or cover images, including caption, sort order, cover flag, creator, and timestamps.",
    "blog_posts": "Stores public content such as news, announcements, policy updates, and tour stories with author data, slug, category, title, excerpt, content, media, status, and publish time.",
    "bookings": "Stores the main school tour request and sales workflow data, including customer context, requested package, dates, participant counts, location details, quotation status, and lifecycle status.",
    "booking_versions": "Stores versioned proposal snapshots for a booking so quotation details, itinerary, services, pricing, validity, and acceptance state can be preserved over time.",
    "contract_templates": "Stores reusable contract template definitions with template name, version, content, clause payload, active flag, and timestamps for controlled contract generation.",
    "contracts": "Stores generated or signed contract records linked to booking versions and templates, including contract number, status, file references, monetary amount, signing metadata, and audit timestamps.",
    "transactions": "Stores payment and refund records for contracts, including transaction type, amount, payment method, paid time, reference number, notes, and created timestamp.",
    "operation_plans": "Stores executable tour plans created from bookings, including operation code, assigned operator, service date, status, version, notes, and operational timestamps.",
    "operation_checkpoints": "Stores ordered checkpoints for an operation plan, including linked activity, checkpoint kind, title, scheduled start/end time, location, notes, and sequence information.",
    "operation_vehicles": "Stores vehicles assigned to operation plans, including vehicle linkage, tour guide profile, plate snapshot, capacity snapshot, assigned time, and operational status.",
    "operation_vehicle_rosters": "Maps roster students to operation vehicles for day-of-trip execution and supervision, including assigned-by account, assignment timestamp, active flag, and plan linkage.",
    "booking_roster_students": "Stores imported student roster records for an operation plan, including student identity fields, school linkage, guardian/contact data, profile image metadata, roster status, and anonymization fields.",
    "booking_roster_accompanying": "Stores accompanying participants such as teachers or parents, including role, account/profile linkage, contact data, vehicle assignment, roster status, provisioning status, and notes.",
    "roster_import_batches": "Stores metadata and results for roster import operations, including booking, school, uploaded file, uploaded-by actor, total/success/failed rows, status, error report, and timestamps.",
    "parent_links": "Stores relationships between parent profiles and roster participants or children, including link status, verification metadata, created timestamp, and optional accompanying roster linkage.",
    "transport_providers": "Stores transport company records used by vehicle assignment, including business code, provider name, address, email, phone, status, soft-delete metadata, and timestamps.",
    "vehicles": "Stores physical vehicle registry records linked to transport providers, including plate number, vehicle type, capacity, seat map, status, inspection/insurance data, and audit metadata.",
    "gps_devices": "Stores GPS tracker inventory and runtime state, including device code, serial number, IMEI, SIM data, status, QR value, battery/network metadata, and lifecycle timestamps.",
    "gps_device_credentials": "Stores authentication credential metadata for GPS devices, including credential key, secret hash, status, validity window, last used time, and rotation information.",
    "tracker_assignments": "Maps GPS devices to operation plans and optional roster students, including assignment status, target context, assigned-by actor, validity time range, and replacement metadata.",
    "telemetry_events": "Stores raw device telemetry submitted through REST or MQTT, including coordinates, accuracy, speed, heading, battery, signal, source type, event type, security hashes, and processing quality data.",
    "vehicle_journeys": "Stores live journey state for operation vehicles during a service date, including operation plan, assigned vehicle, status, departure/arrival/completion times, actors, version, and timestamps.",
    "operation_checkpoint_events": "Stores actual checkpoint arrival or departure events linked to journeys, checkpoints, telemetry, and actors, including event type, event time, location, notes, and status.",
    "tracking_alerts": "Stores tracking anomalies and alerts, including operation plan, assignment, device, alert type, severity, status, measured value, acknowledgement, resolution, and audit timestamps.",
    "incident_reports": "Stores operational incident reports for tours, including reporter, operation plan, last checkpoint, severity, incident type, description, status, acknowledgement, resolution, and timestamps.",
    "attendance_sessions": "Stores attendance session headers opened by staff or guides for a tour/checkpoint context, including session status, start/close actors, timestamps, note, and summary counters.",
    "attendance_records": "Stores per-student attendance outcomes inside a session, including checkpoint, roster student identifier, status, source, confidence score, override information, and timestamps.",
    "face_embedding": "Stores face vectors for roster students used by face attendance, including embedding payload, provider/model metadata, quality score, active flag, and timestamps.",
    "tour_media": "Stores media uploaded during tours, including uploader, media type, booking/tour linkage, checkpoint/activity/vehicle context, caption, moderation status, face processing data, and timestamps.",
    "livestream_sessions": "Stores livestream room metadata for tours, including LiveKit room ID, guide, operation vehicle/checkpoint context, audience scope, status, egress/recording URL, viewer count, and interactions.",
    "livestream_session_audiences": "Stores explicit vehicle-level audience access for livestream sessions when the audience scope is limited to selected operation vehicles.",
    "ai_conversation": "Stores AI assistant conversation sessions linked to accounts, including title, scope, creation/update timestamps, and active/archive state for chat history management.",
    "ai_message": "Stores messages inside AI conversations, including role, content, citations/context payload, token or model metadata, and timestamps for traceable assistant responses.",
    "ai_knowledge_chunk": "Stores indexed knowledge chunks used by the AI assistant, including source text, embedding vector, audience/scope metadata, language, status, and updater information.",
    "system_policies": "Stores configurable system policy values used by administrators and services, including category, code, name, text value, JSONB value, description, updater, and timestamps.",
}


FIELD_DESCRIPTIONS = {
    "id": "Primary key, uniquely identifies each record.",
    "account_id": "Account linked to this record.",
    "role_id": "Role linked to this account assignment.",
    "created_at": "Timestamp when the record was created.",
    "updated_at": "Timestamp when the record was last updated.",
    "deleted_at": "Timestamp when the record was soft-deleted.",
    "created_by": "ID of the user who created this record.",
    "updated_by": "ID of the user who last updated this record.",
    "created_by_account_id": "Account ID of the user who created this record.",
    "updated_by_account_id": "Account ID of the user who last updated this record.",
    "status": "Lifecycle status of the record.",
    "name": "Display name.",
    "code": "Unique business code identifier.",
    "description": "Free-text description or remarks.",
    "email": "Email address.",
    "phone": "Phone number.",
    "full_name": "Full name of the person.",
    "password_hash": "Hashed password value used for local authentication.",
    "username": "Username for login or display.",
    "permissions": "JSONB permission payload assigned to the role.",
    "attrs": "JSONB extension attributes for role-specific profile data.",
    "payload": "JSONB payload containing additional event details.",
    "value_jsonb": "JSONB policy or configuration payload.",
    "value_text": "Text value of the configurable policy.",
    "latitude": "Geographic latitude coordinate.",
    "longitude": "Geographic longitude coordinate.",
    "address": "Physical address.",
    "address_line": "Physical address line.",
    "mime_type": "MIME type of the stored file.",
    "object_key": "Object storage key used to locate the file.",
    "bucket_name": "Object storage bucket name.",
    "size_bytes": "File size in bytes.",
    "checksum_sha256": "SHA-256 checksum for file integrity verification.",
    "etag": "Storage provider ETag value.",
    "visibility": "Visibility scope of the stored object.",
    "version": "Record version number for optimistic concurrency.",
    "is_deleted": "Soft-delete flag; true if record is deleted.",
    "is_system_role": "Indicates whether the role is maintained by the system.",
    "is_cover": "Indicates whether the image is the cover image.",
    "sort_order": "Ordering number used for display or itinerary sequence.",
    "started_at": "Timestamp when the process or session started.",
    "closed_at": "Timestamp when the process or session was closed.",
    "resolved_at": "Timestamp when the request, incident, or alert was resolved.",
    "acknowledged_at": "Timestamp when the alert or incident was acknowledged.",
    "reason": "Business reason or explanation.",
    "notes": "Optional notes or comments.",
}


def parse_dbml(text: str) -> tuple[dict[str, Table], dict[tuple[str, str], str]]:
    tables: dict[str, Table] = {}
    current: Table | None = None
    sub_block: str | None = None

    for line in text.splitlines():
        stripped = line.strip()
        table_match = re.match(r'Table\s+"([^"]+)"\s+\{', stripped)
        if table_match:
            current = Table(table_match.group(1))
            tables[current.name] = current
            sub_block = None
            continue

        if current and stripped == "}":
            if sub_block:
                sub_block = None
                continue
            current = None
            continue

        if not current:
            continue

        if stripped in {"Indexes {", "Checks {"}:
            sub_block = stripped.split()[0]
            continue

        if sub_block == "Indexes":
            pk_match = re.match(r"\(([^)]+)\)\s+\[(.*)\]", stripped)
            if pk_match and "pk" in pk_match.group(2):
                for name in pk_match.group(1).split(","):
                    current.composite_pk.add(name.strip().strip('"'))
            continue

        if sub_block:
            continue

        col_match = re.match(r'"([^"]+)"\s+([^\[]+?)(?:\s+\[(.*)\])?$', stripped)
        if col_match:
            name = col_match.group(1)
            raw_type = col_match.group(2).strip().strip('"')
            attrs = col_match.group(3) or ""
            current.columns.append(
                Column(name=name, raw_type=raw_type, attrs=attrs, pk="pk" in attrs)
            )

    fks: dict[tuple[str, str], str] = {}
    for match in re.finditer(
        r'Ref\s+"[^"]+"\s*:\s*"([^"]+)"\."([^"]+)"\s+<\s+"([^"]+)"\."([^"]+)"',
        text,
    ):
        parent_table, parent_col, child_table, child_col = match.groups()
        fks[(child_table, child_col)] = f"{parent_table}.{parent_col}"

    for (table_name, col_name), target in fks.items():
        if table_name in tables:
            for col in tables[table_name].columns:
                if col.name == col_name:
                    col.fk_target = target

    for table in tables.values():
        for col in table.columns:
            if col.name in table.composite_pk:
                col.pk = True

    return tables, fks


def field_size(raw_type: str) -> str:
    raw = raw_type.lower()
    if raw == "uuid":
        return "36"
    match = re.search(r"\(([^)]+)\)", raw_type)
    if match:
        return match.group(1)
    return "-"


def clean_type(raw_type: str) -> str:
    raw = raw_type.strip()
    return re.sub(r"\(.+\)", "", raw).strip()


def yes_no(value: bool) -> str:
    return "Y" if value else "N"


def key_kind(col: Column) -> str:
    if col.pk and col.fk_target:
        return "P/F"
    if col.pk:
        return "P"
    if col.fk_target:
        return "F"
    return "-"


def is_not_null(col: Column) -> bool:
    return col.pk or "not null" in col.attrs


def is_unique(col: Column) -> bool:
    return "unique" in col.attrs


def allowed_values(attrs: str) -> str | None:
    if "check:" not in attrs:
        return None
    values = re.findall(r"'([A-Z0-9_]+)'::", attrs)
    if not values:
        values = re.findall(r"'([A-Z0-9_]+)'", attrs)
    seen: list[str] = []
    for value in values:
        if value not in seen:
            seen.append(value)
    if seen:
        return "Allowed values: " + " / ".join(seen) + "."
    return None


def humanize(name: str) -> str:
    return name.replace("_", " ").capitalize()


def describe_field(col: Column) -> str:
    if col.fk_target:
        return f"Foreign key referencing {col.fk_target}."

    allowed = allowed_values(col.attrs)
    base = FIELD_DESCRIPTIONS.get(col.name)
    if allowed:
        if base and not base.startswith("Lifecycle status"):
            return f"{base} {allowed}"
        return allowed
    if base:
        return base

    if col.name.endswith("_id"):
        return f"Identifier for related {humanize(col.name[:-3])}."
    if col.name.endswith("_at"):
        return f"Timestamp for {humanize(col.name[:-3])} event."
    if col.name.startswith("is_"):
        return f"Boolean flag indicating whether {humanize(col.name[3:]).lower()}."
    if col.name.endswith("_url"):
        return f"URL for {humanize(col.name[:-4]).lower()}."
    if col.name.endswith("_count"):
        return f"Count value for {humanize(col.name[:-6]).lower()}."
    if col.name.endswith("_name"):
        return f"Name value for {humanize(col.name[:-5]).lower()}."
    return humanize(col.name) + "."


def overview_table_rows(tables: dict[str, Table], names: list[str]) -> list[str]:
    rows = ["| No | Table | Description |", "| ---: | --- | --- |"]
    for idx, name in enumerate(names, start=1):
        table = tables.get(name)
        if not table:
            continue
        pk = [col.name for col in table.columns if col.pk]
        fk = [f"{col.name} -> {col.fk_target}" for col in table.columns if col.fk_target]
        desc = TABLE_DESCRIPTIONS.get(name, f"{humanize(name)} table.")
        details = f"{desc}<br>- Primary keys: {', '.join(pk) if pk else 'none'}<br>- Foreign keys: {', '.join(fk) if fk else 'none'}"
        rows.append(f"| {idx:02d} | `{name}` | {details} |")
    return rows


def database_description_rows(names: list[str]) -> list[str]:
    rows = ["| No | Table | Description |", "| ---: | --- | --- |"]
    for idx, name in enumerate(names, start=1):
        rows.append(
            f"| {idx:02d} | `{name}` | {DATABASE_DESCRIPTION_DETAILS.get(name, TABLE_DESCRIPTIONS.get(name, f'{humanize(name)} table.'))} |"
        )
    return rows


def data_dictionary(table: Table, number: int) -> list[str]:
    rows = [
        f"### {table.name}",
        "",
        f"{TABLE_DESCRIPTIONS.get(table.name, f'{humanize(table.name)} table.')}",
        "",
        "| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |",
        "| ---: | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for idx, col in enumerate(table.columns, start=1):
        rows.append(
            "| {no} | `{name}` | {typ} | {size} | {key} | {nullable} | {unique} | {desc} |".format(
                no=idx,
                name=col.name,
                typ=clean_type(col.raw_type),
                size=field_size(col.raw_type),
                key=key_kind(col),
                nullable=yes_no(not is_not_null(col)),
                unique=yes_no(is_unique(col)),
                desc=describe_field(col),
            )
        )
    rows.extend(["", f"Table {number}: {table.name} Description", ""])
    return rows


def build_document() -> str:
    tables, _ = parse_dbml(DBML_PATH.read_text(encoding="utf-8"))
    all_names: list[str] = []
    for group in GROUPS:
        for name in group["tables"]:
            if name in tables and name not in all_names:
                all_names.append(name)
    for name in tables:
        if name not in all_names:
            all_names.append(name)

    lines = [
        "# 2. Database Design",
        "",
        "## Overall",
        "",
        "The KTBMS database is organized around the operational lifecycle of a school tour: identity and access control, school onboarding, catalog content, booking and contracts, operation planning, roster management, transport and tracker input, tracking and incidents, attendance, media/livestream, AI assistant data, and system policy configuration.",
        "",
        "Figure 62: Database Design",
        "",
        "Image Detail",
        "",
    ]

    for group in GROUPS:
        lines.extend(
            [
                f"## {group['title']}",
                "",
                group["intro"],
                "",
            ]
        )
        for idx, point in enumerate(group["points"], start=1):
            lines.append(f"{idx}. {point}")
        lines.extend(
            [
                "",
                f"Cross-domain note: {group['cross']}",
                "",
                group["figure"],
                "",
                "Image Detail",
                "",
                "### Table Descriptions",
                "",
                *overview_table_rows(tables, group["tables"]),
                "",
            ]
        )

    lines.extend(
        [
            "## Database Description Table",
            "",
            "The following table summarizes all database tables used in the KTBMS Supabase schema before the detailed field-level descriptions.",
            "",
            *database_description_rows(all_names),
            "",
            "Table 289: Database Description Table",
            "",
            "## Data Dictionary",
            "",
            "The following tables use the same descriptive structure as the reference report: table name, field name, data type, field size, P/F key flag, nullable flag, unique flag, and field description.",
            "",
        ]
    )

    table_number = 290
    for name in all_names:
        lines.extend(data_dictionary(tables[name], table_number))
        table_number += 1

    lines.extend(
        [
            "# 3. Detailed Design",
            "",
            "Overall Class diagram",
            "",
            "Figure 70: Class diagram",
            "",
            "Detail",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    OUTPUT_PATH.write_text(build_document(), encoding="utf-8", newline="\n")
    print(f"Generated {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
