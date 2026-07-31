-- Creates the admin-editable Android APK URL policy without replacing an existing value.
INSERT INTO public.system_policies (
    id, category, code, name, description, value_text, value_jsonb, created_at, updated_at
) VALUES (
    gen_random_uuid(), 'MOBILE', 'MOBILE_APK_DOWNLOAD_URL', 'Android APK download URL',
    'Public HTTPS URL used by invitation pages to download the VentourKids Android APK.',
    '', NULL, now(), now()
)
ON CONFLICT (code) DO NOTHING;
