"""Undo each part of a change in a copy and see whether the check notices."""
import argparse
import difflib
import fnmatch
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def git(root, *args, **kwargs):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True, **kwargs).stdout


def names(root, *args):
    return [n for n in git(root, *args, "-z").decode("utf-8").split("\0") if n]


def copy(root, target, extra):
    """Copy the working tree without ignored files, plus the ignored paths that were asked for."""
    for name in names(root, "ls-files", "-co", "--exclude-standard"):
        source = root / name
        if source.is_file() and not source.is_symlink():
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target / name)
    for name in extra:
        source = root / name
        if source.is_dir():
            shutil.copytree(source, target / name, dirs_exist_ok=True, symlinks=True)
        else:
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target / name)


def undone(old, new):
    """Yield the line and the file content with one changed block put back."""
    if b"\0" in old + new:
        yield 1, old
        return
    before, after = old.splitlines(True), new.splitlines(True)
    end = b"\r\n" if b"\r\n" in new else b"\n"
    plain = lambda lines: [line.rstrip(b"\r\n") for line in lines]
    for tag, a, b, c, d in difflib.SequenceMatcher(None, plain(before), plain(after)).get_opcodes():
        if tag != "equal":
            block = [line.rstrip(b"\r\n") + end if line.endswith(b"\n") else line for line in before[a:b]]
            yield c + 1, b"".join(after[:c] + block + after[d:])


def put(file, content):
    if content is None:
        file.unlink()
    else:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(content)


def run(command, folder, seconds):
    command = [shutil.which(command[0]) or command[0], *command[1:]]
    try:
        done = subprocess.run(command, cwd=folder, capture_output=True, timeout=seconds)
    except subprocess.TimeoutExpired:
        return None, "timed out"
    text = (done.stdout + done.stderr).decode("utf-8", "replace").strip().splitlines()
    return done.returncode, text[-1][:200] if text else ""


def audit(args):
    root = Path(git(args.root, "rev-parse", "--show-toplevel").decode().strip())
    skipped = lambda name: any(fnmatch.fnmatch(name, pattern) for pattern in args.skip)
    pieces = []
    for name in names(root, "diff", "--name-only", "--no-renames", args.base):
        if skipped(name) or (root / name).is_symlink() or (root / name).is_dir():
            continue
        old = subprocess.run(["git", "-C", str(root), "show", f"{args.base}:{name}"], capture_output=True)
        if old.returncode:
            pieces.append((f"{name} (new file)", name, None))
        elif not (root / name).exists():
            pieces.append((f"{name} (removed file)", name, old.stdout))
        else:
            pieces += [(f"{name}:{line}", name, text) for line, text in undone(old.stdout, (root / name).read_bytes())]
    pieces += [(f"{name} (new file)", name, None) for name in names(root, "ls-files", "-o", "--exclude-standard") if not skipped(name)]
    if not pieces:
        raise ValueError(f"No change since {args.base} outside the skipped files")
    if len(pieces) > args.max:
        raise ValueError(f"{len(pieces)} parts changed. Raise --max or narrow the change with --skip")
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder).resolve() / "copy"
        work.mkdir()
        copy(root, work, args.include)
        code, last = run(args.command, work, args.seconds)
        if code != 0:
            raise ValueError(f"The check does not pass before anything is undone: {last}")
        rows = []
        for label, name, content in pieces:
            file = work / name
            before = file.read_bytes() if file.exists() else None
            put(file, content)
            code, last = run(args.command, work, args.seconds)
            put(file, before)
            rows.append({"part": label, "result": "not tested" if code is None else "noticed" if code else "missed", "last_line": last})
    return {"parts": len(rows), **{key.replace(" ", "_"): sum(r["result"] == key for r in rows)
                                   for key in ("noticed", "missed", "not tested")}, "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--base", default="HEAD", help="revision before the change (default: HEAD)")
    parser.add_argument("--skip", action="append", default=["test*", "*/test*", "*.test.*", "*.spec.*", "*.md"],
                        help="changed files that are not under test")
    parser.add_argument("--include", action="append", default=[], help="ignored path the check needs, such as node_modules")
    parser.add_argument("--max", type=int, default=20)
    parser.add_argument("--seconds", type=int, default=120, help="limit for one run of the check")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- followed by the check")
    args = parser.parse_args()
    args.command = args.command[1:] if args.command[:1] == ["--"] else args.command
    sys.stdout.reconfigure(encoding="utf-8")
    if not args.command:
        parser.error("Give the check after --")
    try:
        report = audit(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(report["noticed"] != report["parts"])


if __name__ == "__main__":
    raise SystemExit(main())
