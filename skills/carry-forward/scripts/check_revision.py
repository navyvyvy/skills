"""Compare a JSON revision with a separately approved list of replacements."""
import json
import sys
from pathlib import Path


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
        raise ValueError("Expected two JSON objects and a list of approved replacements")
    expected = {}
    for row in approved:
        if not isinstance(row, dict) or set(row) != {"path", "from", "to"}:
            raise ValueError("Each replacement requires path, from and to")
        parts = row["path"]
        if not isinstance(parts, list) or not parts or not all(isinstance(k, str) for k in parts):
            raise ValueError("Use a nonempty list of object keys")
        path = tuple(parts)
        if path in expected:
            raise ValueError("Duplicate approved path")
        old = before
        for key in path:
            if not isinstance(old, dict) or key not in old:
                raise ValueError("Approved path missing from baseline")
            old = old[key]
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
                result.append({"path": path, "issue": "missing_field"})
                break
            current = current[key]
        else:
            if encode(current) != encode(target):
                result.append({"path": path, "issue": "target_mismatch"})
    for path in changes(before, after):
        if path not in expected:
            result.append({"path": path, "issue": "unexpected_change"})
    return result


def main(args):
    if len(args) != 3:
        print("Usage: check_revision.py before.json after.json approved.json", file=sys.stderr)
        return 2
    try:
        inputs = [read(path) for path in args]
        for value in inputs:
            encode(value)
        issues = audit(*inputs)
    except (OSError, ValueError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(issues, indent=2))
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
