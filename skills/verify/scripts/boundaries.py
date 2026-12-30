"""Evaluate the timing of a file observation separately from its contents."""
import json
from pathlib import Path
import re
import sys


def check(evidence):
    if not isinstance(evidence, dict) or set(evidence) != {"before", "completed", "final"}:
        raise ValueError("Expected before, completed and final")
    for value in evidence.values():
        if value is not None and value != "unknown" and not (
                isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)):
            raise ValueError("Expected a SHA-256 hex digest, null or unknown")
    if "unknown" in evidence.values():
        return "unchecked"
    if evidence["before"] is not None:
        return "preexisting"
    if evidence["completed"] is None:
        return "late" if evidence["final"] else "missing"
    if evidence["completed"] != evidence["final"]:
        return "changed"
    return "stable"


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if not key.strip() or key in obj:
            raise ValueError("Empty or duplicate key")
        obj[key] = value
    return obj


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Usage: python boundaries.py evidence.json")
        cases = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        if not isinstance(cases, dict) or not cases:
            raise ValueError("Supply named observations")
        results = {name: check(evidence) for name, evidence in cases.items()}
        print(json.dumps(results, indent=2))
        sys.exit(0 if set(results.values()) == {"stable"} else 1)
    except (OSError, ValueError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
