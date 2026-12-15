#!/usr/bin/env python3
"""Validate the generated dataset and simulate basic event-consumer rules."""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


class DatasetError(Exception):
    """Raised when a required dataset file cannot be read or parsed."""


def read_csv(path: Path) -> list[dict[str, str]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file))
    except OSError as exc:
        raise DatasetError(f"Cannot read CSV file '{path}': {exc}") from exc


def read_jsonl(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """Read JSONL safely and keep malformed-line details instead of crashing."""
    events: list[dict[str, Any]] = []
    errors: list[str] = []
    try:
        with path.open("r", encoding="utf-8-sig") as file:
            for line_number, raw_line in enumerate(file, start=1):
                if not raw_line.strip():
                    continue
                try:
                    event = json.loads(raw_line)
                    if not isinstance(event, dict):
                        raise ValueError("each JSONL row must be a JSON object")
                    events.append(event)
                except (json.JSONDecodeError, ValueError) as exc:
                    errors.append(f"line {line_number}: {exc}")
    except OSError as exc:
        raise DatasetError(f"Cannot read events file '{path}': {exc}") from exc
    return events, errors


def validate_events(events: list[dict[str, Any]], schema: dict[str, Any]) -> tuple[list[dict], list[dict]]:
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    valid, invalid = [], []
    for event in events:
        if list(validator.iter_errors(event)):
            invalid.append(event)
        else:
            valid.append(event)
    return valid, invalid


def process_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Simulate idempotency and per-source-record version checks."""
    seen: set[str] = set()
    latest_versions: dict[tuple[str, str], int] = {}
    duplicate_count = 0
    stale_count = 0
    applied_count = 0

    for event in events:
        event_id = event["event_id"]
        if event_id in seen:
            duplicate_count += 1
            continue
        seen.add(event_id)

        key = (event["source_institution_id"], event["source_record_id"])
        version = event["record_version"]
        if key in latest_versions and version <= latest_versions[key]:
            stale_count += 1
            continue
        latest_versions[key] = version
        applied_count += 1

    return {
        "unique_event_ids": len(seen),
        "duplicates": duplicate_count,
        "stale_versions": stale_count,
        "applied": applied_count,
    }


def run_checks(dataset_dir: Path, schema_path: Path) -> bool:
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        events_path = dataset_dir / "events" / "events_arrival_order.jsonl"
        events, parse_errors = read_jsonl(events_path)
        valid, invalid = validate_events(events, schema)
        issues = read_csv(dataset_dir / "ground_truth" / "injected_issues.csv")
        bad_schema_ids = {row["record_id"] for row in issues if row["issue_type"] == "BAD_SCHEMA_EVENT"}
        duplicate_expected = sum(row["issue_type"] == "DUPLICATE_EVENT" for row in issues)
        stale_expected = sum(row["issue_type"] == "STALE_VERSION_EVENT" for row in issues)

        invalid_ids = {event.get("event_id") for event in invalid}
        consumer = process_events(valid)
        checks: list[tuple[str, bool, str]] = []

        def add_check(name: str, passed: bool, detail: str) -> None:
            checks.append((name, passed, detail))

        add_check("JSONL lines parse", not parse_errors, f"{len(parse_errors)} malformed line(s)")
        add_check("invalid events match injected BAD_SCHEMA records", invalid_ids == bad_schema_ids,
                  f"found={len(invalid_ids)} expected={len(bad_schema_ids)}")
        add_check("duplicate deliveries detected", consumer["duplicates"] == duplicate_expected,
                  f"found={consumer['duplicates']} expected={duplicate_expected}")
        add_check("stale-version events rejected", consumer["stale_versions"] == stale_expected,
                  f"found={consumer['stale_versions']} expected={stale_expected}")
        add_check("event IDs are unique after deduplication",
                  consumer["unique_event_ids"] == len(valid) - consumer["duplicates"],
                  f"unique={consumer['unique_event_ids']} valid={len(valid)}")

        citizens = read_csv(dataset_dir / "civil_registry" / "citizens.csv")
        national_ids = [row["national_id"] for row in citizens]
        add_check("national IDs are unique", len(set(national_ids)) == len(national_ids),
                  f"unique={len(set(national_ids))} rows={len(national_ids)}")
        synthetic_ids_ok = all(len(value) == 14 and value[7:9] == "99" for value in national_ids)
        add_check("national IDs use synthetic governorate code 99", synthetic_ids_ok,
                  "all IDs must be 14 digits and have 99 in positions 8-9")

        patients = read_csv(dataset_dir / "hospital" / "patients.csv")
        patient_ids = {row["pt_id"] for row in patients}
        allergies = read_csv(dataset_dir / "hospital" / "allergies.csv")
        conditions = read_csv(dataset_dir / "hospital" / "conditions.csv")
        add_check("allergy patient references exist",
                  all(row["pt_id"] in patient_ids for row in allergies), f"rows={len(allergies)}")
        add_check("condition patient references exist",
                  all(row["pt_id"] in patient_ids for row in conditions), f"rows={len(conditions)}")

        print(f"Events: total={len(events)} valid={len(valid)} invalid={len(invalid)}")
        print(f"Consumer: applied={consumer['applied']} duplicates={consumer['duplicates']} "
              f"stale={consumer['stale_versions']}")
        for error in parse_errors:
            print(f"ERROR  JSONL parse: {error}")
        for name, passed, detail in checks:
            print(f"{'PASS' if passed else 'FAIL'}  {name}: {detail}")

        success = not parse_errors and all(passed for _, passed, _ in checks)
        print("\nRESULT:", "ALL CHECKS PASSED" if success else "SOME CHECKS FAILED")
        return success
    except (OSError, json.JSONDecodeError, DatasetError, KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the synthetic event dataset.")
    parser.add_argument("dataset_dir", type=Path, help="Path to dataset_v0 or another generated dataset")
    parser.add_argument("schema_path", type=Path, help="Path to the event JSON Schema")
    args = parser.parse_args()
    return 0 if run_checks(args.dataset_dir, args.schema_path) else 1


if __name__ == "__main__":
    raise SystemExit(main())
