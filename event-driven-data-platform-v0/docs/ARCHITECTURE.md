# Architecture

## Scope of this version

Version 0 provides source-shaped synthetic files, a shared event contract, an arrival-ordered event file, and validation utilities. It does not run a broker or a live integration between institutions. The diagram below separates the source systems and the logical platform flow from the parts that are actually implemented in this repository.

## Logical event flow

```mermaid
flowchart LR
    CR["Civil registry<br/>citizens.csv"]
    H["Hospital<br/>patients / allergies / conditions"]
    P["Pharmacy<br/>dispensing.csv"]
    I["Insurance provider<br/>members.csv"]

    A["Institution adapters<br/>(logical next-stage component)"]
    C["Shared event contract<br/>event_envelope.v1.json"]
    S["Schema validation"]
    E["Event stream<br/>events_arrival_order.jsonl"]
    D["Consumer rules<br/>deduplication + version check"]
    G["Ground truth<br/>injected issues + lookup labels"]

    CR --> A
    H --> A
    P --> A
    I --> A
    A --> C --> S --> E --> D
    G -. "test expectations" .-> S
    G -. "test expectations" .-> D
```

The adapters and the live ingestion path are architectural targets, not running services in v0. The generator currently creates the source files and event stream directly.

## Event envelope

Every event has a common envelope:

- `event_id`: unique event identifier used to identify redelivery.
- `event_type`: one of the event types supported by the schema.
- `schema_version`: contract version.
- `citizen_ref`: pseudonymous citizen reference.
- `source_institution_id` and `source_record_id`: identify the source record.
- `record_version`: source-side version used to reject old updates.
- `occurred_at`: source event timestamp.
- `verification_status`: verification state.
- `payload`: event-specific data validated according to `event_type`.

The event type determines the expected institution and payload definition. The exact required fields and allowed values live in the JSON Schema, which remains the source of truth.

## Processing decisions

1. Parse each event as JSON.
2. Validate the envelope and its event-specific payload against the schema.
3. Reject malformed or schema-invalid events from the accepted path. A production implementation should route them to a dead-letter queue with a reason and alert; v0 records test cases in `ground_truth/injected_issues.csv` and reports validation failures.
4. Ignore a repeated `event_id` so redelivery does not apply the same event twice.
5. Compare `record_version` for each source record. An event with a version less than or equal to the latest accepted version is stale and should not overwrite newer data.

The current validator simulates steps 2, 4, and 5 over the generated file. It does not persist state or acknowledge messages to a broker.

## Diagrams

- `diagrams/event_flow.mmd`: source-to-event flow.
- `diagrams/validation_flow.mmd`: validation and consumer decision path.
