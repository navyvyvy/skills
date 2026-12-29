"""Change a shared value in a copy and list what does not follow it."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def files(root):
    done = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True)
    if done.returncode == 0:
        return [n for n in done.stdout.decode("utf-8").split("\0") if n]
    return [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]


def numbers(value, path=""):
    """Yield every number with a readable place."""
    if isinstance(value, dict):
        for key, child in value.items():
            yield from numbers(child, f"{path}/{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            label = child.get("id", child.get("view", index)) if isinstance(child, dict) else index
            yield from numbers(child, f"{path}/{label}")
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        yield path, value


def gaps(views):
    """Yield the space between neighbors in each group of a layout record."""
    for view in views if isinstance(views, list) else []:
        groups = {}
        for item in view.get("items", []) if isinstance(view, dict) else []:
            if item.get("group") and len(item.get("box", [])) == 4:
                groups.setdefault(item["group"], []).append(item)
        for group, items in groups.items():
            axis = max((0, 1), key=lambda a: max(i["box"][a] for i in items) - min(i["box"][a] for i in items))
            items.sort(key=lambda i: i["box"][axis])
            for a, b in zip(items, items[1:]):
                yield (f"/{view.get('view')}/{group}/gap {a['id']} to {b['id']}",
                       round(b["box"][axis] - a["box"][axis] - a["box"][axis + 2], 2))


def measure(command, folder, output, seconds):
    target = folder / output if output else None
    if target and target.exists():
        target.unlink()
    command = [shutil.which(command[0]) or command[0], *command[1:]]
    done = subprocess.run(command, cwd=folder, capture_output=True, timeout=seconds)
    if done.returncode and not target:
        raise ValueError("The command failed: " + done.stderr.decode("utf-8", "replace")[-300:])
    text = target.read_text(encoding="utf-8-sig") if target else done.stdout.decode("utf-8-sig")
    data = json.loads(text)
    return {**dict(numbers(data)), **dict(gaps(data))}


def audit(args):
    root = Path(args.root).resolve()
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder).resolve() / "copy"
        for name in files(root) + [p.relative_to(root).as_posix() for i in args.include
                                   for p in ([root / i] if (root / i).is_file() else (root / i).rglob("*")) if p.is_file()]:
            if (root / name).is_file():
                (work / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / name, work / name)
        before = measure(args.command, work, args.output, args.seconds)
        if measure(args.command, work, args.output, args.seconds) != before:
            raise ValueError("Two runs without a change differ. Fix time, order and random values first")
        source = work / args.file
        text = source.read_bytes().decode("utf-8")
        if text.count(args.old) != 1:
            raise ValueError(f"The old text must appear once in {args.file}, found {text.count(args.old)}")
        source.write_bytes(text.replace(args.old, args.new).encode("utf-8"))
        after = measure(args.command, work, args.output, args.seconds)
    moved = [k for k in before if k in after and before[k] != after[k]]
    still = [k for k in before if after.get(k) == before[k] and before[k] == args.value]
    return {"followed": len(moved), "did_not_follow": still, "examples_followed": moved[:10],
            "missing_after": [k for k in before if k not in after][:10]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--file", required=True, help="file that holds the shared value")
    parser.add_argument("--old", required=True, help='text to replace, such as "GAP = 10"')
    parser.add_argument("--new", required=True, help='odd trial value, such as "GAP = 17"')
    parser.add_argument("--value", required=True, type=float, help="the shared number itself, such as 10")
    parser.add_argument("--output", help="JSON file the command writes. Without it the command prints JSON")
    parser.add_argument("--include", action="append", default=[], help="ignored path the command needs")
    parser.add_argument("--seconds", type=int, default=120)
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- followed by the command that records the result")
    args = parser.parse_args()
    args.command = args.command[1:] if args.command[:1] == ["--"] else args.command
    sys.stdout.reconfigure(encoding="utf-8")
    if not args.command:
        parser.error("Give the command after --")
    try:
        report = audit(args)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(str(error), file=sys.stderr)
        return 2
    if not report["followed"]:
        print("Nothing followed the change. The command may not use this value.", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["did_not_follow"]))


if __name__ == "__main__":
    raise SystemExit(main())
