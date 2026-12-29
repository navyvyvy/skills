"""Update the shared instructions in the skills that carry them."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- shared-principles:start -->"
END = "<!-- shared-principles:end -->"


def render(text, block):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("Invalid shared principle markers")
    return text.split(START)[0] + block + text.split(END)[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="update skill files in place")
    args = parser.parse_args()
    title, _, rules = (ROOT / "PRINCIPLES.md").read_text(encoding="utf-8").strip().partition("\n\n")
    if not title.startswith("# ") or not rules or START in rules or END in rules:
        raise ValueError("Invalid principles document")
    block = f"{START}\n{rules}\n{END}"
    files = [p for p in sorted((ROOT / "skills").glob("*/SKILL.md")) if START in p.read_text(encoding="utf-8")]
    if not files:
        raise ValueError("No skills found")
    changes = {}
    for path in files:
        text = path.read_text(encoding="utf-8")
        result = render(text, block)
        if text != result:
            changes[path] = result
    for path, result in changes.items():
        print(path.relative_to(ROOT))
        if args.write:
            path.write_bytes(result.encode("utf-8"))
    print(f"Checked {len(files)} skills, {len(changes)} differences.")
    return int(bool(changes) and not args.write)


if __name__ == "__main__":
    raise SystemExit(main())
