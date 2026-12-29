"""List words, controls and settings that an earlier version had and the project no longer has. Read only."""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

STRING = re.compile(r'"((?:[^"\\\n]|\\.){2,200})"|\'((?:[^\'\\\n]|\\.){2,200})\'|`((?:[^`\\]|\\.){2,200})`')
MARKUP = re.compile(r">\s*([^<>{}]{2,200}?)\s*<")
NAME = re.compile(r"\b(?:def|function|class|local function)\s+([A-Za-z_][\w.:]*)|^\s*[\"']?([A-Za-z_][\w-]*)[\"']?\s*[:=]", re.M)
PROSE = re.compile(r"^\s*(?:#+|[-*]|\d+\.)?\s*(\S.{1,200}?)\s*$", re.M)


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout


def parts(name, text):
    found = {}
    suffix = Path(name).suffix.lower()
    if suffix in (".md", ".txt"):
        return {m[1]: "text" for m in PROSE.finditer(text)}
    for match in NAME.finditer(text):
        found[match[1] or match[2]] = "name"
    if suffix in (".html", ".htm", ".xml", ".svg", ".vue", ".svelte", ".jsx", ".tsx"):
        found.update({m[1]: "text" for m in MARKUP.finditer(text)})
    for match in STRING.finditer(text):
        value = next(g for g in match.groups() if g is not None).strip()
        if re.search(r"[^\W\d_]", value):
            found[value] = "text" if re.search(r"\s|[^\x00-\x7f]|^[A-Z][a-z]", value) else "name"
    return found


def audit(root, base, paths):
    root = Path(git(root, "rev-parse", "--show-toplevel").decode().strip())
    listed = git(root, "diff", "--name-only", "-z", "--no-renames", "--diff-filter=MD", base, "--", *paths)
    changed = [n for n in listed.decode("utf-8").split("\0") if n]
    now, added = [], {}
    for name in git(root, "ls-files", "-co", "--exclude-standard", "-z").decode("utf-8").split("\0"):
        path = root / name
        if not name or not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        data = path.read_bytes()
        if b"\0" not in data[:4096]:
            now.append(data.decode("utf-8", "replace"))
            if name in changed:
                added[name] = parts(name, now[-1])
    everything = "\n".join(now)
    lost, reworded, lost_names = [], [], {}
    for name in changed:
        data = git(root, "show", f"{base}:{name}")
        if b"\0" in data[:4096]:
            continue
        old = parts(name, data.decode("utf-8", "replace"))
        fresh = [v for v, kind in added.get(name, {}).items() if kind == "text" and v not in old]
        for value, kind in old.items():
            edge = r"(?<![\w-])" + re.escape(value) + r"(?![\w-])" if kind == "name" else re.escape(value)
            if re.search(edge, everything):
                continue
            close = difflib.get_close_matches(value, fresh, 1, 0.6) if kind == "text" else []
            if close:
                reworded.append({"file": name, "before": value, "after": close[0]})
            elif kind == "text":
                lost.append({"file": name, "was": value})
            else:
                lost_names.setdefault(name, []).append(value)
    return {"base": base, "changed_files": len(changed), "lost": lost, "reworded": reworded, "lost_names": lost_names}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="revision to compare with, such as HEAD, a tag or a commit")
    parser.add_argument("paths", nargs="*", help="limit to these paths")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        report = audit(args.root, args.base, args.paths)
    except (OSError, subprocess.CalledProcessError) as error:
        print(getattr(error, "stderr", b"").decode("utf-8", "replace") or str(error), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["lost"] or report["lost_names"]))


if __name__ == "__main__":
    raise SystemExit(main())
