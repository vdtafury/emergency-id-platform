# Contributing & Track Ownership Rules

## Branching Strategy
- `main`: Protected branch. Only merge via Pull Request after CI passes.
- Feature branches: `track-<NN>/<short-description>` (e.g., `track-06/emergency-endpoint`, `track-04/abac-engine`).

## Ownership Boundaries (Preventing Overlap)
- **Contracts (`contracts/`):** Changes to OpenAPI or Event JSON Schemas require review from **Backend (06)**, **Data Engineering (03)**, and **QA (13)**.
- **Database Schemas (`data/database/`):** Owned by **Database (05)**; consumed by Backend (06) and Data Engineering (03).
- **ABAC Policies (`security/policies/`):** Owned by **Cybersecurity (04)**; enforced by Backend (06).
- **Synthetic Data (`data/engineering/`):** Owned by **Data Engineering (03)**; all tracks MUST use the same versioned dataset for consistent demos.

## Definition of Done (DoD)
A task is considered **Done** only when:
1. Code adheres to the contracts in `contracts/`.
2. Unit/integration tests pass locally and in GitHub Actions CI.
3. No secrets, PII, or hardcoded credentials exist in the diff.
4. Track README or API docs are updated if interfaces changed.
