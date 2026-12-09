-- Track 05 (Database Engineering): Platform Central Read Model, Consents, NFC Cards & Tamper-Evident Audit Log

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 1. Citizen Opaque Identity & Emergency Read Model (Projection Only — Not Source of Truth)
CREATE TABLE IF NOT EXISTS citizen_read_model (
    citizen_ref         VARCHAR(64) PRIMARY KEY,
    first_name          VARCHAR(100) NOT NULL,
    emergency_contact   VARCHAR(32),
    blood_type          VARCHAR(8),
    allergies_json      JSONB NOT NULL DEFAULT '[]'::jsonb,
    chronic_json        JSONB NOT NULL DEFAULT '[]'::jsonb,
    medications_json    JSONB NOT NULL DEFAULT '[]'::jsonb,
    source_metadata     JSONB NOT NULL DEFAULT '{}'::jsonb,
    last_verified_at    TIMESTAMPTZ,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. NFC Cards (Stores only opaque token hash — zero PII on card)
CREATE TABLE IF NOT EXISTS nfc_cards (
    card_id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    citizen_ref         VARCHAR(64) NOT NULL REFERENCES citizen_read_model(citizen_ref),
    token_hash          VARCHAR(128) NOT NULL UNIQUE,
    status              VARCHAR(16) NOT NULL CHECK (status IN ('ACTIVE', 'REVOKED')),
    issued_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    revoked_at          TIMESTAMPTZ
);

-- 3. Citizen Consents (Egyptian Personal Data Protection Law 151/2020)
CREATE TABLE IF NOT EXISTS citizen_consents (
    consent_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    citizen_ref         VARCHAR(64) NOT NULL REFERENCES citizen_read_model(citizen_ref),
    purpose             VARCHAR(64) NOT NULL,
    allowed_sections    JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_granted          BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (citizen_ref, purpose)
);

-- 4. Tamper-Evident Append-Only Audit Log (Hash Chain)
CREATE TABLE IF NOT EXISTS audit_log (
    audit_id            BIGSERIAL PRIMARY KEY,
    occurred_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    actor_id            VARCHAR(64) NOT NULL,
    actor_role          VARCHAR(32) NOT NULL,
    institution_id      VARCHAR(64),
    citizen_ref         VARCHAR(64),
    action              VARCHAR(64) NOT NULL,
    access_level        SMALLINT NOT NULL CHECK (access_level IN (0, 1, 2)),
    outcome             VARCHAR(16) NOT NULL CHECK (outcome IN ('ALLOWED', 'DENIED', 'BREAK_GLASS')),
    reason              TEXT,
    prev_hash           VARCHAR(64) NOT NULL,
    record_hash         VARCHAR(64) NOT NULL
);

-- 5. Idempotent Event Consumer Tracking
CREATE TABLE IF NOT EXISTS processed_events (
    event_id            VARCHAR(64) PRIMARY KEY,
    processed_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
