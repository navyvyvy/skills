"""Read-only check of visible text groups against independent cue lists."""
import json
import sys
import unicodedata
from pathlib import Path

CLOSING = " .!~\u2026\u3002\uff01\uff5e"


def norm(text):
    if not isinstance(text, str):
        raise ValueError("Expected a string")
    text = " ".join(unicodedata.normalize("NFC", text).casefold().split())
    # Closing punctuation does not make a repeated sentence different. A question mark can.
    return text.rstrip(CLOSING) or text


def unique(pairs):
    result = {}
    for key, value in pairs:
        if not norm(key) or key in result:
            raise ValueError("Empty or duplicate key")
        result[key] = value
    return result


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError("Expected an object")
    return data


def audit(rules, views):
    if not rules:
        raise ValueError("Empty plan")
    issues = []
    for name in sorted(rules.keys() | views.keys()):
        fields = views.get(name, {})
        cues = rules.get(name, {})
        if not isinstance(fields, dict) or not isinstance(cues, dict):
            raise ValueError("Expected named fields and cues")
        seen = {}
        for key, raw in fields.items():
            text = norm(raw)
            if text:
                seen.setdefault(text, []).append(key)
        if name not in rules:
            issues.append(dict(view=name, issue="unplanned_view"))
            continue
        if not cues:
            raise ValueError("Supply at least one cue per planned view")
        if name not in views:
            issues.append(dict(view=name, issue="missing_view"))
        elif not seen:
            issues.append(dict(view=name, issue="empty_view"))
        for keys in seen.values():
            if len(keys) > 1:
                issues.append(dict(view=name, issue="repeated_text", fields=keys))
        for cue, options in cues.items():
            if not isinstance(options, list) or not options or not all(norm(x) for x in options):
                raise ValueError("Each cue requires nonempty alternative strings")
            matches = sorted({norm(x) for x in options} & seen.keys())
            if len(matches) > 1:
                fields = [key for text in matches for key in seen[text]]
                issues.append(dict(view=name, issue="repeated_cue", cue=cue, fields=fields))
            if name in views and not matches:
                issues.append(dict(view=name, issue="missing_cue", cue=cue))
    return issues


def main(args):
    if len(args) != 2:
        print("Usage: check_view.py rules.json views.json", file=sys.stderr)
        return 2
    try:
        issues = audit(*(read(p) for p in args))
    except (OSError, ValueError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(issues, ensure_ascii=False, indent=2))
    return int(bool(issues))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main(sys.argv[1:]))
