-- Reset booking / roster / operation-plan test data.
-- Keeps master data intact: accounts, user_profiles, schools, activities,
-- destinations, vehicle registry, providers, etc.
--
-- Use this when you want to test the booking -> proposal -> contract ->
-- operation plan -> roster import flow again from scratch.

BEGIN;

TRUNCATE TABLE
    public.attendance_records,
    public.attendance_sessions,
    public.authorization_records,
    public.trip_field_grants,
    public.parent_invitations,
    public.parent_links,
    public.roster_student_medical,
    public.roster_import_batches,
    public.booking_roster_accompanying,
    public.operation_vehicle_rosters,
    public.tracker_assignments,
    public.tour_media,
    public.livestream_sessions,
    public.operation_checkpoint_events,
    public.operation_plan_items,
    public.operation_checkpoints,
    public.operation_vehicles,
    public.operation_plans,
    public.contracts,
    public.booking_versions,
    public.booking_roster_students,
    public.bookings
CASCADE;

COMMIT;
