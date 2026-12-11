# Data Quality & Error Handling

## Validation layers

| Layer | What is checked | Current behavior |
|---|---|---|
| File access | Required input files exist and can be read | Prints a clear error and exits with status 1 |
| JSONL parsing | Each non-empty line is a JSON object | Reports the line number; continues reading the remaining lines |
| Contract validation | Envelope, event type, institution, payload fields, and formats | Separates valid and invalid events |
| Delivery handling | Repeated `event_id` values | Counts and ignores repeated deliveries in the consumer simulation |
| Version handling | `record_version` per source institution and source record | Counts and rejects old or equal versions |
| Relational checks | Hospital allergy/condition rows reference an existing patient | Fails validation if a reference is missing |
| Synthetic identity checks | Generated national IDs are unique and use the synthetic marker | Fails validation if the rule is broken |

## Injected issue catalog

The dataset intentionally contains these issue categories. The expected response for each row is recorded in `dataset_v0/ground_truth/injected_issues.csv`.

| Issue type | Meaning | Expected handling described by the dataset |
|---|---|---|
| `IMPOSSIBLE_DATE` | A date conflicts with the citizen's date of birth | Warn and log; do not silently rewrite the source value |
| `MISSING_BLOOD_TYPE` | Blood type is absent in the hospital source | Emit `blood_type=UNKNOWN` and flag the profile as incomplete |
| `STALE_ALLERGY` | Allergy information has not been updated recently | Flag the profile section as stale |
| `DUPLICATE_RECORD` | A possible duplicate patient record exists | Suggest a merge candidate; never merge automatically, and require human review |
| `ALLERGY_DISPENSING_CONFLICT` | Dispensed drug conflicts with an allergy label | Flag for review; do not treat this synthetic signal as a clinical decision |
| `STALE_VERSION_EVENT` | An older source version arrives after a newer version | Reject the older event and keep the newer version |
| `DUPLICATE_EVENT` | The same event is delivered more than once | Ignore the repeat using `event_id` |
| `BAD_SCHEMA_EVENT` | An event violates the shared contract | Reject it from the accepted path; production design should send it to a DLQ and alert |

## Error handling conventions

- File and schema loading errors stop the run because validation cannot be trusted without those inputs.
- A malformed JSONL line is reported with its line number. Other valid lines are still checked, but the overall run fails.
- Invalid events are counted separately from valid events; invalid events are not passed to the consumer simulation.
- A duplicate delivery is not the same as a duplicate source record. `event_id` handles delivery idempotency; source-record matching is a separate data-quality/reconciliation concern.
- A stale event is identified using source record identity and `record_version`, not arrival timestamp.
- The command exits with code `0` only when all checks pass. CI uses that exit code to decide whether the pull request is green.

## Operational note

The dead-letter queue, alerting, retries, and durable audit log are recommendations for a future running ingestion service. They are not implemented by this dataset-only release.
