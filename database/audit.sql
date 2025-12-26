CREATE TABLE audit_logs (
    id BIGSERIAL PRIMARY KEY,

    -- identity (either user OR service)
    principal_type TEXT NOT NULL CHECK (principal_type IN ('user', 'service')),
    user_id INTEGER,
    service_id INTEGER,

    -- action
    action_type TEXT NOT NULL,
    resource TEXT NOT NULL,

    -- decision
    decision TEXT NOT NULL CHECK (decision IN ('ALLOWED', 'DENIED')),
    reason TEXT NOT NULL,

    -- timestamp
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Immutability
REVOKE UPDATE, DELETE ON audit_logs FROM PUBLIC;
