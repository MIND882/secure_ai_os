CREATE TABLE api_keys (
    id BIGSERIAL PRIMARY KEY,

    -- hashed key only (never store raw key)
    key_hash TEXT NOT NULL UNIQUE,

    -- ownership
    org_id INTEGER NOT NULL,

    -- optional human-readable label
    name TEXT,

    -- permissions for policy engine
    scopes TEXT[] NOT NULL DEFAULT '{}',

    -- lifecycle
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    revoked_at TIMESTAMPTZ
);

-- Index for fast lookup
CREATE INDEX idx_api_keys_key_hash ON api_keys (key_hash);
