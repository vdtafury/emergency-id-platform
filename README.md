# Digital Emergency Identity & Distributed Citizen Data Platform

> **Graduation Project (Academic Prototype — SRS/SAD v3.0)**
> A federated national-scale citizen data exchange prototype where **medical emergencies** are the primary use case: paramedics scan an NFC card and receive authorized critical health data in seconds, with **federated ownership**, **Zero-Trust ABAC**, **partial availability**, and **tamper-evident auditability**.

---

## Core Architectural Promises

1. **Source of Truth (Federated Ownership):** No single national database. Each institution (Civil Registry, Hospital, Pharmacy, Insurance) owns its own PostgreSQL database, API, and Adapter.
2. **Central Read Model (Projection Only):** The platform builds an encrypted, rebuildable emergency Read Model from domain events (`Transactional Outbox` + `Kafka`).
3. **Eventual Consistency with Freshness:** Never uses `Last-Write-Wins` for medical data; enforces versioning, provenance, and explicit freshness warnings.
4. **Partial Availability ≠ Partial Safety:** If a hospital is down, the system still serves available sections with explicit staleness/unavailability warnings.
5. **Zero-Trust NFC:** The NFC card carries only an opaque random token (no PII/medical data). Authorization is enforced per-request via identity + device + ABAC policy.

---

## Monorepo Structure (13 Tracks)

| Track | Domain | Directory |
|---|---|---|
| **01** | ML / AI (Medication Ranking, Interactions, Entity Matching) | [`services/ai-ml/`](services/ai-ml/) |
| **02** | NLP (Arabic/English Normalization & Extraction) | [`services/nlp/`](services/nlp/) |
| **03** | Data Engineering & Synthetic Data | [`data/engineering/`](data/engineering/) |
| **04** | Cybersecurity, ABAC & Anomaly Detection | [`security/`](security/) |
| **05** | Database Engineering (PostgreSQL, Outbox, Audit Chain) | [`data/database/`](data/database/) |
| **06** | Backend & API Engineering (FastAPI Modular Monolith) | [`services/backend/`](services/backend/) |
| **07** | Web & Frontend (Next.js + TypeScript) | [`apps/web/`](apps/web/) |
| **08** | Mobile App (Flutter + NFC) | [`apps/mobile/`](apps/mobile/) |
| **09** | Cloud & DevOps (Docker Compose, CI/CD, Observability) | [`infra/devops/`](infra/devops/) |
| **10** | MLOps & Model Monitoring (MLflow, Drift) | [`infra/mlops/`](infra/mlops/) |
| **11** | Data Analytics & BI (k-anonymity Dashboards) | [`data/analytics-bi/`](data/analytics-bi/) |
| **12** | Embedded, NFC & IoT (NTAG215 / DNA 424 / ESP32) | [`embedded/`](embedded/) |
| **13** | Testing & QA (Contract, Load, Failover, Security) | [`qa/`](qa/) |

Shared Phase 0 contracts live in [`contracts/`](contracts/) (`openapi/` and `events/`).

---

## Quick Start (Phase 0)

```bash
# 1. Copy environment variables
cp .env.example .env

# 2. Start infrastructure (Platform DB, 4 Institution DBs, Redis, Kafka, Backend, AI)
docker compose up -d

# 3. Generate synthetic data v1 (shared across all tracks)
python3 data/engineering/generator.py --count 50 --out data/engineering/sample_citizens.json

# 4. Verify backend health
curl http://localhost:8000/health
```

---

## Implementation Phases

- **Phase 0 (Weeks 1–2):** Repo setup, Docker Compose, OpenAPI & Event contracts, Synthetic Data v1, CI.
- **Phase 1 (Weeks 3–6):** Identity, Institution Registry, Gateway, ABAC, NFC Level 0/1, Web & Mobile v1.
- **Phase 2 (Weeks 7–10):** 4 Institution DBs/Adapters, Transactional Outbox, Kafka event sync, Read Model, BI v1.
- **Phase 3 (Weeks 11–13):** High Availability, Redis caching, Retry/Circuit Breaker, Partial Availability & Failover testing.
- **Phase 4 (Weeks 14–17):** NLP/ML Medication Normalization, Interaction Check, Anomaly Detection, MLOps Registry & Drift.
- **Phase 5 (Weeks 18–20):** Penetration Testing, Load/DR Testing, Final Docs & Demo Rehearsal.

> **Disclaimer:** Academic prototype using **100% synthetic data**. Not intended for real medical or clinical use.
