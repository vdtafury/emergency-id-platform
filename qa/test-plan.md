# Track 13 — QA & Testing Plan (Phase 0)

## Acceptance Metrics (SRS/SAD Section 17 & 18)
- **Cache Read Latency (P95):** < 500ms
- **Standard Federated Profile Read (P95):** < 2s
- **Event Propagation (Outbox → Kafka → Read Model, P95):** < 5s
- **Duplicate Event Impact:** 0 (Idempotent consumers verified)
- **Unauthorized Access Attempts Succeeded:** 0 (ABAC & uniform 404 tests)
- **Partial Availability:** Verified by stopping `db-hospital` / `db-pharmacy` and checking freshness warnings.

## Test Suites
1. **Contract Tests:** Validate `contracts/openapi/*.yaml` and `contracts/events/*.json`.
2. **Security/ABAC Tests:** Cross-role access denial, revoked NFC token returns uniform 404, Break-glass audit verification.
3. **Failover & Chaos Tests:** Institution adapter timeout + Kafka broker restart + Outbox replay.
4. **Load Tests:** k6 / Locust simulation against `/e/{token}` and `/citizens/{ref}/profile`.
