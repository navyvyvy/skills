"""Compare flat measurements across shared-value trials without editing a project."""
import json
import math
from pathlib import Path
import sys


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if not key.strip() or key in obj:
            raise ValueError("Empty or duplicate key")
        obj[key] = value
    return obj


def scalar(x):
    if isinstance(x, bool) or isinstance(x, str) and x.strip():
        return json.dumps(x)
    if type(x) in (int, float) and math.isfinite(x):
        return x
    raise ValueError("Use finite numbers, booleans or nonempty strings")


def audit(trial):
    if not isinstance(trial, dict) or set(trial) != {"change", "follow", "fixed", "before", "after"}:
        raise ValueError("Supply change, follow, fixed, before and after")
    change = trial["change"]
    if not isinstance(change, list) or len(change) != 2 or scalar(change[0]) == scalar(change[1]):
        raise ValueError("Supply two different rule values")
    follow, fixed = trial["follow"], trial["fixed"]
    old, new = trial["before"], trial["after"]
    if not isinstance(follow, list) or not follow or not all(isinstance(x, str) and x.strip() for x in follow):
        raise ValueError("List the expected consumers")
    if not all(isinstance(x, dict) for x in (fixed, old, new)):
        raise ValueError("Expected named values")
    if len(set(follow)) != len(follow) or set(follow) & fixed.keys():
        raise ValueError("Duplicate or conflicting consumers")
    for values in (fixed, old, new):
        for v in values.values():
            scalar(v)
    planned = set(follow) | fixed.keys()
    findings = {}
    for key in sorted(planned | old.keys() | new.keys()):
        if key not in old or key not in new:
            findings[key] = "unchecked"
        elif key not in planned:
            if scalar(old[key]) != scalar(new[key]):
                findings[key] = "unplanned_change"
            elif scalar(old[key]) == scalar(change[0]):
                findings[key] = "unclassified_copy"
        else:
            start, end = (fixed[key], fixed[key]) if key in fixed else change
            if scalar(old[key]) != scalar(start):
                findings[key] = "baseline_mismatch"
            elif scalar(new[key]) != scalar(end):
                findings[key] = ("exception_changed" if key in fixed else
                                 "missed_update" if scalar(old[key]) == scalar(new[key]) else "wrong_result")
    return {"planned": len(planned), "findings": findings}


def main(path):
    trials = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(trials, dict) or not trials:
        raise ValueError("Expected named trials")
    result = {name: audit(trial) for name, trial in trials.items()}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(any(x["findings"] for x in result.values()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        if len(sys.argv) != 2:
            raise ValueError("Usage: python check_trials.py trials.json")
        sys.exit(main(sys.argv[1]))
    except (ValueError, OSError, OverflowError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
