import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generator"))

from validate_dataset import process_events, read_jsonl, validate_events  # noqa: E402


def make_event(event_id="00000000-0000-4000-8000-000000000001", version=1, record_id="record-1"):
    return {
        "event_id": event_id,
        "event_type": "BloodTypeRecorded",
        "schema_version": 1,
        "citizen_ref": "cz_0123456789ab",
        "source_institution_id": "hospital-a",
        "source_record_id": record_id,
        "record_version": version,
        "occurred_at": "2026-11-16T10:00:00Z",
        "verification_status": "VERIFIED",
        "payload": {"blood_type": "O+"},
    }


def test_consumer_ignores_duplicate_event_id():
    result = process_events([make_event(), make_event()])
    assert result["duplicates"] == 1
    assert result["applied"] == 1


def test_consumer_rejects_old_or_equal_record_version():
    result = process_events([make_event(version=2), make_event(event_id="00000000-0000-4000-8000-000000000002", version=1)])
    assert result["stale_versions"] == 1
    assert result["applied"] == 1


def test_consumer_tracks_versions_per_source_record():
    result = process_events([
        make_event(record_id="record-1", version=1),
        make_event(event_id="00000000-0000-4000-8000-000000000002", record_id="record-2", version=1),
    ])
    assert result["stale_versions"] == 0
    assert result["applied"] == 2


def test_jsonl_reader_reports_bad_line_without_losing_good_events(tmp_path):
    path = tmp_path / "events.jsonl"
    path.write_text(json.dumps(make_event()) + "\n{not-json}\n", encoding="utf-8")
    events, errors = read_jsonl(path)
    assert len(events) == 1
    assert len(errors) == 1
    assert "line 2" in errors[0]


def test_schema_accepts_valid_event_and_rejects_invalid_blood_type():
    schema_path = ROOT / "schemas" / "event_envelope.v1.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    good, bad = make_event(), make_event(event_id="00000000-0000-4000-8000-000000000002")
    bad["payload"]["blood_type"] = "Z+"
    valid, invalid = validate_events([good, bad], schema)
    assert valid == [good]
    assert invalid == [bad]


def test_schema_rejects_unknown_top_level_field():
    schema_path = ROOT / "schemas" / "event_envelope.v1.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    event = make_event()
    event["unexpected"] = True
    valid, invalid = validate_events([event], schema)
    assert valid == []
    assert invalid == [event]
