BEGIN;

INSERT INTO permissions (id, code, name, description, created_at, updated_at)
SELECT gen_random_uuid(), seed.code, seed.name, seed.description, now(), now()
FROM (VALUES
    ('GPS_DEVICE_MANAGE', 'Manage GPS devices', 'Provision, rotate, and revoke GPS device credentials'),
    ('TRACKING_ASSIGN', 'Assign GPS devices', 'Assign GPS devices to operation vehicles or approved students'),
    ('TRACKING_REPLACE', 'Replace GPS devices', 'Replace a failed GPS device using its signed QR code'),
    ('TRACKING_ALERT_MANAGE', 'Manage tracking alerts', 'Acknowledge and resolve tracking safety alerts'),
    ('TRACKING_POLICY_MANAGE', 'Manage tracking policies', 'Configure operation tracking thresholds'),
    ('TRACKING_INCIDENT_MANAGE', 'Manage tracking incidents', 'Create and review tracking incidents'),
    ('TRACKING_STAFF_MANAGE', 'Manage tracking staff', 'Assign operational staff to an operation plan')
) AS seed(code, name, description)
WHERE NOT EXISTS (SELECT 1 FROM permissions p WHERE p.code = seed.code);

INSERT INTO role_permissions (role_id, permission_id, granted_at)
SELECT role.id, permission.id, now()
FROM roles role
JOIN permissions permission ON permission.code = 'TRACKING_VIEW'
WHERE role.code = 'PARENT'
  AND NOT EXISTS (
      SELECT 1 FROM role_permissions rp
       WHERE rp.role_id = role.id AND rp.permission_id = permission.id
  );

INSERT INTO role_permissions (role_id, permission_id, granted_at)
SELECT role.id, permission.id, now()
FROM roles role
JOIN permissions permission ON
    (role.code = 'ADMIN' AND permission.code = 'GPS_DEVICE_MANAGE')
 OR (role.code = 'TOUR_OPERATOR_STAFF' AND permission.code = 'TRACKING_ASSIGN')
 OR (role.code = 'TOUR_GUIDE' AND permission.code IN ('TRACKING_REPLACE', 'TRACKING_ALERT_MANAGE', 'TRACKING_INCIDENT_MANAGE'))
 OR (role.code = 'TOUR_MANAGER' AND permission.code IN (
        'TRACKING_ALERT_MANAGE', 'TRACKING_POLICY_MANAGE', 'TRACKING_INCIDENT_MANAGE', 'TRACKING_STAFF_MANAGE'))
WHERE NOT EXISTS (
    SELECT 1 FROM role_permissions rp
     WHERE rp.role_id = role.id AND rp.permission_id = permission.id
);

DELETE FROM role_permissions rp
USING roles role, permissions permission
WHERE rp.role_id = role.id
  AND rp.permission_id = permission.id
  AND role.code = 'ADMIN'
  AND permission.code = 'TRACKING_VIEW';

INSERT INTO system_policies (id, category, code, name, description, value_text, created_at, updated_at)
SELECT gen_random_uuid(), 'TRACKING', seed.code, seed.name, seed.description, seed.value_text, now(), now()
FROM (VALUES
    ('TRACKING_STALE_SECONDS', 'Tracking stale threshold', 'Seconds without a device message before STALE', '300'),
    ('TRACKING_OFFLINE_SECONDS', 'Tracking offline threshold', 'Seconds without a device message before OFFLINE', '900'),
    ('TRACKING_STOP_SECONDS', 'Unexpected stop threshold', 'Seconds stopped outside a checkpoint before an alert', '900'),
    ('TRACKING_SPEED_LIMIT_KPH', 'Default speed threshold', 'Default speed anomaly threshold in km/h', '80'),
    ('TRACKING_OFFLINE_BUFFER_HOURS', 'Offline buffer age', 'Maximum accepted age for signed buffered telemetry', '24'),
    ('TRACKING_ALERT_ESCALATION_SECONDS', 'Alert escalation threshold', 'Seconds before an unacknowledged alert escalates', '300')
) AS seed(code, name, description, value_text)
WHERE NOT EXISTS (SELECT 1 FROM system_policies policy WHERE policy.code = seed.code);

UPDATE data_retention_policies
   SET retention_days = 30,
       updated_at = now(),
       description = 'Raw and processed GPS telemetry retained for 30 days'
 WHERE code = 'LOCATION_TELEMETRY';

COMMIT;

