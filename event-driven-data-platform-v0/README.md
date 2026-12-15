# Event-Driven Data Platform — Dataset & Event Contract (v0)

A small synthetic data platform foundation for practicing event contracts, data quality checks, duplicate delivery handling, and out-of-order updates across multiple institutions.

The current release focuses on the **event contract and reproducible dataset**. It does not include a running message broker, production adapters, an API, or a persisted consumer service. The consumer logic in `generator/validate_dataset.py` is a lightweight simulation used to test idempotency and record-version rules.

## What is included

- A versioned JSON Schema for the shared event envelope.
- Synthetic source datasets for a civil registry, one hospital, a pharmacy, and an insurance provider.
- An arrival-ordered JSONL event stream containing both valid events and deliberately injected delivery/data-quality issues.
- Ground-truth files describing injected issues and drug normalization labels.
- A deterministic generator (`seed=42` by default) and a validator.
- Unit tests and a GitHub Actions workflow that runs on pushes and pull requests.

## Repository structure

```text
.
├── .github/workflows/ci.yml
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATA_QUALITY.md
│   ├── DATASET_SCHEMA.md
│   └── diagrams/
│       ├── event_flow.mmd
│       └── validation_flow.mmd
├── generator/
│   ├── generate_dataset.py
│   └── validate_dataset.py
├── schemas/
│   └── event_envelope.v1.json
├── dataset_v0/
│   ├── civil_registry/
│   ├── events/
│   ├── ground_truth/
│   ├── hospital/
│   ├── insurance/
│   ├── pharmacy/
│   ├── DATA_CARD.md
│   └── MANIFEST.json
├── tests/
│   └── test_validation.py
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Requirements

- Python 3.11 or newer
- pip

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

To run the test suite, install the development dependencies too:

```bash
python -m pip install -r requirements-dev.txt
```

## Quick start

Run the existing dataset checks:

```bash
python generator/validate_dataset.py dataset_v0 schemas/event_envelope.v1.json
```

Run the unit tests:

```bash
python -m pytest -q
```

Generate a fresh v0 dataset (the output directory is replaced file-by-file by the generated files):

```bash
python generator/generate_dataset.py --n 300 --seed 42 --out dataset_v0 --version v0
```

For a larger experiment, use a separate output directory so the checked-in sample stays unchanged:

```bash
python generator/generate_dataset.py --n 5000 --seed 42 --out dataset_v1 --version v1
python generator/validate_dataset.py dataset_v1 schemas/event_envelope.v1.json
```

## Event contract rules

1. Every event follows `schemas/event_envelope.v1.json`.
2. `schema_version` identifies the envelope version. Breaking changes require a new schema file/version.
3. `citizen_ref` is an opaque reference; the national ID is not part of the event envelope.
4. `event_id` is used to recognize a repeated delivery.
5. `record_version` is checked per `(source_institution_id, source_record_id)`. Arrival time alone does not decide which record is newer.
6. Unknown fields are rejected by the current schema (`additionalProperties: false` at the envelope and payload levels).

## Data and privacy note

All records in `dataset_v0` are synthetic. The generated national IDs use governorate code `99` as a synthetic marker. The `ground_truth/citizen_index.csv` file intentionally links synthetic references to generated identifiers for testing; it must not be treated as a real identity source or used as a production identity table.

## Validation behavior

The validator checks JSONL parsing, event-schema validity, injected bad-schema events, duplicate deliveries, stale record versions, uniqueness of synthetic national IDs, and hospital foreign-key references. A malformed JSONL row or a failed check produces a non-zero process exit code, which causes CI to fail.

See [Architecture](docs/ARCHITECTURE.md), [Data Quality & Error Handling](docs/DATA_QUALITY.md), and [Dataset Schema](docs/DATASET_SCHEMA.md) for the design and field-level details.

## Continuous integration

GitHub Actions runs the unit tests and validates `dataset_v0` for every push and pull request. The workflow is defined in `.github/workflows/ci.yml`.

## Current scope and next step

This repository is the first foundation: contract + synthetic source data + event stream + validation. A natural next stage is to build institution adapters and a real event-ingestion/consumer service, then connect it to a broker and a storage layer. Those components are intentionally not represented as implemented in this version.
