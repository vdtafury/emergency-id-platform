# Architecture Decisions & Defense Demo Script

## 5 Core Architectural Decisions (SRS/SAD Section 26.1)
1. **Source of Truth:** Every institution owns its own PostgreSQL DB and authoritative records.
2. **Central Read Model:** Encrypted, rebuildable emergency projection — never replaces source institutions.
3. **Eventual Consistency with Freshness:** Versioning + provenance + explicit staleness warnings; never `Last-Write-Wins`.
4. **Partial Availability ≠ Partial Safety:** If a source is down or stale, show available data with explicit clinical warnings.
5. **Zero-Trust NFC:** Card holds only an opaque token (identification, not authorization).

## 5-Minute Live Demo Script (MVP Slice)
1. **ABAC Proof:** Scan the same NFC card (`demo-token-001`) as:
   - Unauthenticated citizen/finder → Level 0 (first name + emergency contact only).
   - Verified Paramedic → Level 1 (blood type, allergies, chronic conditions, medications).
   - Pharmacist → Prescriptions & allergies only.
2. **Partial Availability Proof:** Stop `db-hospital` container live (`docker compose stop db-hospital`) → scan card → emergency summary still renders with explicit freshness/unavailability warning.
3. **Break-Glass & Audit Proof:** Doctor invokes `POST /e/{token}/break-glass` with reason → time-boxed access granted → citizen immediately sees the event in `/me/audit` with tamper-evident hash chain verification.
4. **AI/NLP Proof (Off-Critical-Path):** Submit raw Arabic prescription text (`"بنادول اكسترا 500"`) → normalized to `Paracetamol` + interaction check suggestion requiring human approval.
