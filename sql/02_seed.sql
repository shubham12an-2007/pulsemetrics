USE pulsemetrics;

INSERT IGNORE INTO
    users (
        external_user_id,
        acquisition_channel,
        country,
        created_at
    )
VALUES (
        'usr_001',
        'organic',
        'IN',
        '2026-12-01 09:00:00'
    ),
    (
        'usr_002',
        'paid_search',
        'IN',
        '2026-12-01 11:30:00'
    ),
    (
        'usr_003',
        'referral',
        'US',
        '2026-12-02 14:15:00'
    ),
    (
        'usr_004',
        'organic',
        'GB',
        '2026-12-03 08:20:00'
    );

INSERT IGNORE INTO
    events (
        event_id,
        user_id,
        event_name,
        properties_json,
        occurred_at
    )
SELECT 'evt_001', id, 'signup_completed', JSON_OBJECT('plan', 'free'), '2026-12-01 09:02:00'
FROM users
WHERE
    external_user_id = 'usr_001'
UNION ALL
SELECT 'evt_002', id, 'feature_used', JSON_OBJECT('feature', 'funnel_view'), '2026-12-02 09:10:00'
FROM users
WHERE
    external_user_id = 'usr_001'
UNION ALL
SELECT 'evt_003', id, 'signup_completed', JSON_OBJECT('plan', 'free'), '2026-12-01 11:32:00'
FROM users
WHERE
    external_user_id = 'usr_002'
UNION ALL
SELECT 'evt_004', id, 'signup_completed', JSON_OBJECT('plan', 'free'), '2026-12-02 14:18:00'
FROM users
WHERE
    external_user_id = 'usr_003'
UNION ALL
SELECT 'evt_005', id, 'feature_used', JSON_OBJECT('feature', 'export_csv'), '2026-12-03 15:00:00'
FROM users
WHERE
    external_user_id = 'usr_003';

INSERT IGNORE INTO
    experiments (
        experiment_key,
        variant,
        user_id,
        assigned_at
    )
SELECT 'onboarding_v2', 'control', id, '2026-12-01 09:05:00'
FROM users
WHERE
    external_user_id = 'usr_001'
UNION ALL
SELECT 'onboarding_v2', 'treatment', id, '2026-12-01 11:35:00'
FROM users
WHERE
    external_user_id = 'usr_002';