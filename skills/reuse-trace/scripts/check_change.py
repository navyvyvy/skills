"""Compare expected and observed outputs for an isolated change. Read only."""
import csv
import json
import sys
from pathlib import Path

FIELDS = ["id", "expected_before", "expected_after", "observed_before", "observed_after"]


def compare(row):
    base, target, old, new = (row[key] for key in FIELDS[1:])
    issues = []
    if not base or not target:
        issues.append("missing_expectation")
    if not old or not new:
        issues.append("missing_observation")
    if base and old and old != base:
        issues.append("baseline_mismatch")
    if target and new and new != target:
        if old == base and base and target != base and old == new:
            issues.append("missed_update")
        elif old == base and base == target:
            issues.append("unexpected_change")
        else:
            issues.append("wrong_result")
    return {"id": row["id"], "issues": issues}


def audit(path):
    results = []
    seen = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("Expected header " + ",".join(FIELDS))
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Wrong column count on line {reader.line_num}")
            key = row["id"].strip()
            if not key or key in seen:
                raise ValueError(f"Missing or repeated id on line {reader.line_num}")
            seen.add(key)
            results.append(compare(row))
    if not results:
        raise ValueError("No observations supplied")
    return results


def main(args):
    if len(args) != 1:
        print("Usage: python check_change.py observations.csv", file=sys.stderr)
        return 2
    try:
        report = audit(args[0])
    except (OSError, ValueError, csv.Error) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(any(item["issues"] for item in report))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
