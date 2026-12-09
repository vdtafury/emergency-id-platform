#!/usr/bin/env python3
"""
Track 03 (Data Engineering): Synthetic Citizen Data Generator v1.
Generates 100% synthetic citizen profiles shared across all 13 tracks for consistent demos & testing.
"""
import argparse
import json
import random
from datetime import datetime, timezone

FIRST_NAMES = ["Ahmed", "Mohamed", "Sara", "Nour", "Omar", "Mariam", "Youssef", "Hana", "Khaled", "Salma"]
BLOOD_TYPES = ["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"]
ALLERGIES = [
    {"allergen": "Penicillin", "severity": "HIGH"},
    {"allergen": "Sulfa Drugs", "severity": "HIGH"},
    {"allergen": "Aspirin", "severity": "MODERATE"},
    {"allergen": "Latex", "severity": "MODERATE"},
]
CHRONIC = ["Type 1 Diabetes", "Hypertension", "Asthma", "Epilepsy", "Hypothyroidism"]
MEDICATIONS = [
    {"raw": "بروفين 400", "generic": "Ibuprofen"},
    {"raw": "بنادول اكسترا 500", "generic": "Paracetamol"},
    {"raw": "Insulin Glargine", "generic": "Insulin Glargine"},
    {"raw": "Ventolin Inhaler", "generic": "Salbutamol"},
    {"raw": "Concor 5mg", "generic": "Bisoprolol"},
]


def generate_citizens(count: int, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    now = datetime.now(timezone.utc).isoformat()
    records = []
    for i in range(1, count + 1):
        records.append({
            "citizen_ref": f"cit-opaque-{i:04d}",
            "nfc_token": f"demo-token-{i:04d}",
            "first_name": rng.choice(FIRST_NAMES),
            "emergency_contact": f"+2010{rng.randint(10000000, 99999999)}",
            "blood_type": rng.choice(BLOOD_TYPES),
            "allergies": rng.sample(ALLERGIES, k=rng.randint(0, 2)),
            "chronic_conditions": rng.sample(CHRONIC, k=rng.randint(0, 2)),
            "medications": rng.sample(MEDICATIONS, k=rng.randint(0, 2)),
            "generated_at": now,
            "synthetic": True,
        })
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic citizen dataset v1")
    parser.add_argument("--count", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=str, default="data/engineering/sample_citizens.json")
    args = parser.parse_args()

    data = generate_citizens(args.count, args.seed)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Generated {len(data)} synthetic citizen records -> {args.out}")


if __name__ == "__main__":
    main()
