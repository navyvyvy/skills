"""Check a project against the decisions its owner already made. Read only."""
import datetime
import json
import re
import sys
from pathlib import Path

FIELDS = {"id", "decided", "what", "from", "until", "check"}


def day(value, name):
    try:
        return datetime.date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a date such as 2026-12-28") from None


def test(root, rule):
    """Return a problem, or None when the rule holds."""
    if not isinstance(rule, dict) or set(rule) not in ({"file", "has"}, {"file", "lacks"}) or not all(
            isinstance(v, str) and v for v in rule.values()):
        raise ValueError("A check holds file and either has or lacks")
    files = [p for p in sorted(root.glob(rule["file"])) if p.is_file()]
    if not files:
        return f"no file matches {rule['file']}"
    pattern = re.compile(rule.get("has") or rule["lacks"], re.M)
    hits = []
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        hits += [f"{path.relative_to(root).as_posix()}:{text.count(chr(10), 0, m.start()) + 1}" for m in pattern.finditer(text)]
    if "has" in rule and not hits:
        return f"{rule['file']} no longer has: {rule['has']}"
    if "lacks" in rule and hits:
        return f"{', '.join(hits[:5])} has again: {rule['lacks']}"


def audit(entries, root, today):
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected a list of decisions")
    report = {"kept": [], "broken": [], "by_eye": [], "not_yet": [], "expired": []}
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) - FIELDS or not all(
                isinstance(entry.get(k), str) and entry[k] for k in ("id", "decided", "what")):
            raise ValueError("A decision needs id, decided and what. It may have from, until and check")
        if entry["id"] in seen:
            raise ValueError(f"Two decisions are called {entry['id']}")
        seen.add(entry["id"])
        day(entry["decided"], "decided")
        row = {k: entry[k] for k in ("id", "decided", "what")}
        checks = entry.get("check", [])
        if not isinstance(checks, list):
            raise ValueError("check must be a list")
        problems = [p for p in (test(root, rule) for rule in checks) if p]
        if "until" in entry and day(entry["until"], "until") < today:
            report["expired"].append({**row, "until": entry["until"]})
        elif "from" in entry and day(entry["from"], "from") > today:
            report["not_yet"].append({**row, "from": entry["from"]})
        elif not checks:
            report["by_eye"].append(row)
        elif problems:
            report["broken"].append({**row, "problems": problems})
        else:
            report["kept"].append(entry["id"])
    return report


def main(args):
    if len(args) not in (1, 2):
        print("Usage: decisions.py decisions.json [project folder]", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        entries = json.loads(Path(args[0]).read_text(encoding="utf-8-sig"))
        report = audit(entries, Path(args[1] if len(args) == 2 else "."), datetime.date.today())
    except (OSError, ValueError, re.error) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["broken"]))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
