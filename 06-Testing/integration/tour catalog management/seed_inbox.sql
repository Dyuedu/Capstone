-- NOT Inbox seed — resolve account_id by email (no hard-coded account UUID)
-- Prerequisite: parent.me@seed.vn + parent.demo@seed.vn exist
--   → run: 06-Testing/integration/tour catalog management/seed_accounts_roles.sql

DO $$
DECLARE
  parent_a uuid;
  parent_b uuid;
BEGIN
  SELECT id INTO parent_a FROM public.accounts WHERE lower(email) = lower('parent.me@seed.vn');
  SELECT id INTO parent_b FROM public.accounts WHERE lower(email) = lower('parent.demo@seed.vn');

  IF parent_a IS NULL THEN
    RAISE EXCEPTION
      'Missing account parent.me@seed.vn. Run seed_accounts_roles.sql first, then re-run this script.';
  END IF;
  IF parent_b IS NULL THEN
    RAISE EXCEPTION
      'Missing account parent.demo@seed.vn. Run seed_accounts_roles.sql first, then re-run this script.';
  END IF;

  RAISE NOTICE 'Parent A id = %', parent_a;
  RAISE NOTICE 'Parent B id = %', parent_b;
END $$;

INSERT INTO public.notifications (
  id, type, priority, category, title, body, reference_id, reference_type, payload, source_event, created_at
) VALUES (
  'f7777777-7777-4777-8777-777777777701',
  'SYSTEM', 'NORMAL', 'ACTIVITY',
  'NOT-01 Inbox seed for Parent A',
  'Ban co thong bao moi (Parent A).',
  NULL, NULL,
  '{"actionPath":"/notifications","seed":"NOT-01"}'::jsonb,
  'SEED_INBOX', NOW()
)
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.notifications (
  id, type, priority, category, title, body, reference_id, reference_type, payload, source_event, created_at
) VALUES (
  'f7777777-7777-4777-8777-777777777703',
  'SYSTEM', 'NORMAL', 'ACTIVITY',
  'NOT-01 Second unread Parent A',
  'Thong bao thu 2 Parent A.',
  NULL, NULL,
  '{"actionPath":"/notifications","seed":"NOT-01-b"}'::jsonb,
  'SEED_INBOX', NOW()
)
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.notifications (
  id, type, priority, category, title, body, reference_id, reference_type, payload, source_event, created_at
) VALUES (
  'f7777777-7777-4777-8777-777777777702',
  'INCIDENT_ALERT', 'HIGH', 'SAFETY',
  'NOT-05 Incident for Parent B child only',
  'Su co cua con Parent B — Parent A khong duoc thay.',
  NULL, 'INCIDENT',
  '{"actionPath":"/incidents","seed":"NOT-05","childOwner":"parent.demo"}'::jsonb,
  'SEED_CROSS_PARENT', NOW()
)
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.notification_recipients (
  id, notification_id, account_id, delivery_status, read_at, delivered_at, created_at
)
SELECT
  'f7777777-7777-4777-8777-777777777711'::uuid,
  'f7777777-7777-4777-8777-777777777701'::uuid,
  a.id, 'DELIVERED', NULL, NOW(), NOW()
FROM public.accounts a
WHERE lower(a.email) = lower('parent.me@seed.vn')
ON CONFLICT (id) DO UPDATE SET
  account_id = EXCLUDED.account_id,
  notification_id = EXCLUDED.notification_id,
  read_at = NULL,
  delivery_status = 'DELIVERED';

INSERT INTO public.notification_recipients (
  id, notification_id, account_id, delivery_status, read_at, delivered_at, created_at
)
SELECT
  'f7777777-7777-4777-8777-777777777712'::uuid,
  'f7777777-7777-4777-8777-777777777703'::uuid,
  a.id, 'DELIVERED', NULL, NOW(), NOW() - INTERVAL '1 minute'
FROM public.accounts a
WHERE lower(a.email) = lower('parent.me@seed.vn')
ON CONFLICT (id) DO UPDATE SET
  account_id = EXCLUDED.account_id,
  notification_id = EXCLUDED.notification_id,
  read_at = NULL,
  delivery_status = 'DELIVERED';

INSERT INTO public.notification_recipients (
  id, notification_id, account_id, delivery_status, read_at, delivered_at, created_at
)
SELECT
  'f7777777-7777-4777-8777-777777777721'::uuid,
  'f7777777-7777-4777-8777-777777777702'::uuid,
  a.id, 'DELIVERED', NULL, NOW(), NOW()
FROM public.accounts a
WHERE lower(a.email) = lower('parent.demo@seed.vn')
ON CONFLICT (id) DO UPDATE SET
  account_id = EXCLUDED.account_id,
  notification_id = EXCLUDED.notification_id,
  read_at = NULL,
  delivery_status = 'DELIVERED';

SELECT nr.id AS recipient_id, n.title, a.email, a.id AS account_id, nr.read_at
FROM public.notification_recipients nr
JOIN public.notifications n ON n.id = nr.notification_id
JOIN public.accounts a ON a.id = nr.account_id
WHERE nr.id::text LIKE 'f7777777-7777-4777-8777-%'
ORDER BY a.email, nr.created_at;
