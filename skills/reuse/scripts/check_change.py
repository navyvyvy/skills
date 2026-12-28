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


def rows(path, fields):
    results = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != fields:
            raise ValueError("Expected header " + ",".join(fields))
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Wrong column count on line {reader.line_num}")
            key = row["id"].strip()
            if not key or key in results:
                raise ValueError(f"Missing or repeated id on line {reader.line_num}")
            results[key] = dict(row, id=key)
    return results


def audit(path, plan=None):
    if plan is None:
        data = rows(path, FIELDS)
        if not data:
            raise ValueError("No observations supplied")
        return [compare(row) for row in data.values()]
    expected = rows(plan, FIELDS[:3])
    observed = rows(path, ["id", *FIELDS[3:]])
    if not expected:
        raise ValueError("Empty plan")
    result = []
    for key, target in expected.items():
        values = observed.get(key, dict.fromkeys(FIELDS[3:], ""))
        item = compare({**target, **values})
        if key not in observed:
            item["issues"].append("missing_row")
        result.append(item)
    for key in observed:
        if key not in expected:
            result.append({"id": key, "issues": ["unplanned_row"]})
    return result


def discover(directory):
    """Inspect only the CSV headers in a user-selected export folder."""
    groups = {tuple(fields): [] for fields in (FIELDS, FIELDS[:3], ["id", *FIELDS[3:]])}
    for file in Path(directory).iterdir():
        if file.suffix.lower() != ".csv" or file.is_symlink() or not file.is_file():
            continue
        with file.open(encoding="utf-8-sig", newline="") as stream:
            header = tuple(next(csv.reader(stream, strict=True), []))
        if header in groups:
            groups[header].append(file)
    combined, plans, observations = groups.values()
    if not combined and len(plans) == len(observations) == 1:
        return observations[0], plans[0]
    if len(combined) == 1 and not plans and not observations:
        return combined[0], None
    raise ValueError("Missing or ambiguous CSV inputs. Specify the plan and observations explicitly.")


def main(args):
    compact = args[:1] == ["--summary"]
    if compact:
        args = args[1:]
    planned = len(args) == 3 and args[0] == "--plan"
    folder = len(args) == 2 and args[0] == "--folder"
    if not folder and not planned and len(args) != 1:
        print("Usage: python check_change.py [--summary] (--folder DIR | [--plan plan.csv] observations.csv)", file=sys.stderr)
        return 2
    try:
        path, plan = discover(args[1]) if folder else (args[-1], args[1] if planned else None)
        report = audit(path, plan)
    except (OSError, ValueError, csv.Error) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    failures = [item for item in report if item["issues"]]
    if compact:
        report = {"checked_rows": len(report), "findings": failures,
                  "current_status": "needs_review" if failures else "clean"}
    if folder:
        report = {"observations": path.name, "plan": plan.name if plan else None,
                  "coverage": "planned" if plan else "supplied_rows_only", "result": report}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(failures))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main(sys.argv[1:]))
