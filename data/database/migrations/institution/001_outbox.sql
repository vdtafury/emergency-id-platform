-- Track 05 (Database Engineering): Transactional Outbox Template for Federated Institution Databases
-- Applied to db-civil, db-hospital, db-pharmacy, and db-insurance.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS outbox_events (
    event_id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type              VARCHAR(64) NOT NULL,
    schema_version          INT NOT NULL DEFAULT 1,
    citizen_ref             VARCHAR(64) NOT NULL,
    source_institution_id   VARCHAR(64) NOT NULL,
    source_record_id        VARCHAR(64) NOT NULL,
    record_version          INT NOT NULL DEFAULT 1,
    verification_status     VARCHAR(32) NOT NULL DEFAULT 'VERIFIED',
    payload                 JSONB NOT NULL,
    occurred_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    published_at            TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_outbox_unpublished
    ON outbox_events (occurred_at)
    WHERE published_at IS NULL;
