"""Compare a JSON revision with a separately approved list of changes."""
import json
import sys
from pathlib import Path

REMOVED = object()
SHAPES = ({"path", "from", "to"}, {"path", "to"}, {"path", "from"})


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def invalid_number(value):
    raise ValueError("Unsupported numeric value")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      object_pairs_hook=unique, parse_constant=invalid_number)


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def changes(before, after, path=()):
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            child = path + (key,)
            if key not in before or key not in after:
                yield child
            else:
                yield from changes(before[key], after[key], child)
    elif encode(before) != encode(after):
        yield path


def audit(before, after, approved):
    if not isinstance(before, dict) or not isinstance(after, dict) or not isinstance(approved, list):
        raise ValueError("Expected two JSON objects and a list of approved changes")
    expected = {}
    for row in approved:
        if not isinstance(row, dict) or set(row) not in SHAPES:
            raise ValueError("Each approval requires path with from, to or both")
        parts = row["path"]
        if not isinstance(parts, list) or not parts or not all(isinstance(k, str) for k in parts):
            raise ValueError("Use a nonempty list of object keys")
        path = tuple(parts)
        if path in expected:
            raise ValueError("Duplicate approved path")
        old = before
        if "from" not in row:
            for key in path[:-1]:
                if not isinstance(old, dict) or key not in old:
                    raise ValueError("Approved addition has no parent in baseline")
                old = old[key]
            if not isinstance(old, dict) or path[-1] in old:
                raise ValueError("Approved addition already exists in baseline")
            expected[path] = row["to"]
            continue
        for key in path:
            if not isinstance(old, dict) or key not in old:
                raise ValueError("Approved path missing from baseline")
            old = old[key]
        if "to" not in row:
            if encode(old) != encode(row["from"]):
                raise ValueError("Stale or unchanged approval")
            expected[path] = REMOVED
            continue
        if isinstance(old, dict) or isinstance(row["to"], dict):
            raise ValueError("Replace individual fields or whole arrays, not objects")
        if encode(old) != encode(row["from"]) or encode(old) == encode(row["to"]):
            raise ValueError("Stale or unchanged approval")
        expected[path] = row["to"]
    result = []
    for path, target in expected.items():
        current = after
        for key in path:
            if not isinstance(current, dict) or key not in current:
                if target is not REMOVED:
                    result.append({"path": path, "issue": "missing_field"})
                break
            current = current[key]
        else:
            if target is REMOVED:
                result.append({"path": path, "issue": "not_removed"})
            elif encode(current) != encode(target):
                result.append({"path": path, "issue": "target_mismatch"})
    for path in changes(before, after):
        if path not in expected:
            result.append({"path": path, "issue": "unexpected_change"})
    return result


def progression(before, current, approved, previous):
    prior = {x["path"]: x["issue"] for x in audit(before, previous, approved)}
    latest = {x["path"]: x["issue"] for x in audit(before, current, approved)}
    report = {"regressed": [], "remaining": [], "resolved": []}
    for path in sorted(prior.keys() | latest.keys()):
        state = "resolved" if path not in latest else "remaining" if path in prior else "regressed"
        report[state].append({"path": path, "previous": prior.get(path), "current": latest.get(path)})
    return {"current_status": "needs_review" if latest else "clean", **report}


def main(args):
    track = len(args) == 5 and args[3] == "--previous"
    if not track and len(args) != 3:
        print("Usage: check_revision.py before.json after.json approved.json [--previous attempt.json]", file=sys.stderr)
        return 2
    try:
        inputs = [read(path) for path in args[:3]]
        if track:
            inputs.append(read(args[4]))
        for value in inputs:
            encode(value)
        issues = progression(*inputs) if track else audit(*inputs)
    except (OSError, ValueError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(issues, ensure_ascii=False, indent=2))
    return int(bool(issues["regressed"] or issues["remaining"])) if track else int(bool(issues))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main(sys.argv[1:]))
