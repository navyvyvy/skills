"""Check recorded boxes and text lines against one standard. Read only."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

UNIT = re.compile(r"((%|px|pt|hp|mp|xp|kb|mb|gb|kg|g|km|cm|mm|m|ms|s|min|h|x)(?![a-z0-9])|(원|만|억|개|명|일|월|년|시|시간|분|초|점|번|장|회|칸|층|살|배)"
                  r"([은는이가을를도에의로만과와씩]|(?![가-힣])))", re.I)
NUMBER = re.compile(r"(^|[\s(+\-~$₩])\d[\d,.]*$")
FREE_BREAK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value or abs(value) == float("inf"):
        raise ValueError(f"Expected a number for {name}")
    return value


def box(value, name):
    if not isinstance(value, list) or len(value) != 4:
        raise ValueError(f"Expected four numbers for {name}")
    left, top, width, height = (number(v, name) for v in value)
    return left, top, left + width, top + height


def outside(inner, outer):
    return round(max(outer[0] - inner[0], outer[1] - inner[1], inner[2] - outer[2], inner[3] - outer[3]), 2)


def covered(a, b):
    """Return how deep two boxes overlap, or 0."""
    return max(0, min(min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])))


def text_issues(source, lines):
    """Compare the drawn lines with the original string."""
    drawn = [line.strip() for line in lines if line.strip()]
    if len(drawn) < 2:
        return
    if source is not None:
        at = 0
        for index, line in enumerate(drawn):
            words = line.split()
            for word in words:
                found = source.find(word, at)
                if found < 0 or source[at:found].strip():
                    yield "overflow", "defect", f"Drawn text differs from the source near: {word}"
                    return
                at = found + len(word)
            if index + 1 < len(drawn) and at < len(source):
                before, after = source[at - 1], source[at]
                if (before.isalnum() and after.isalnum()
                        and not (FREE_BREAK.match(before) or FREE_BREAK.match(after))):
                    yield "broken word", "defect", f"{line.split()[-1]} | {drawn[index + 1].split()[0]}"
        if source[at:].strip():
            yield "overflow", "defect", f"Text missing after: {drawn[-1]}"
    for line, following in zip(drawn, drawn[1:]):
        if NUMBER.search(line) and UNIT.match(following):
            yield "split unit", "look", f"{line.split()[-1]} | {following.split()[0]}"
    if len(drawn[-1].split()) == 1 and len(drawn[-2].split()) > 1:
        yield "lone word", "look", drawn[-1]


def common(values, tolerance):
    """Return the shared value, or None when no value has a majority."""
    counts = Counter()
    for value in values:
        counts[value] = sum(abs(value - other) <= tolerance for other in values)
    value, count = counts.most_common(1)[0]
    return value if count * 2 > len(values) else None


def compare(rows, target, tolerance, issue, label, add):
    """Rows hold (view, id, value)."""
    source = "standard"
    if target is None:
        if len(rows) < 2:
            return
        source = "peers"
        target = common([row[2] for row in rows], tolerance)
        if target is None:
            if max(r[2] for r in rows) - min(r[2] for r in rows) > tolerance:
                for view, name, value in rows:
                    add(view, name, issue, "defect", f"{label} {value:g}, no shared value")
            return
    for view, name, value in rows:
        if abs(value - target) > tolerance:
            add(view, name, issue, "defect", f"{label} {value:g}, {source} {target:g}")


def audit(views, standard):
    if not isinstance(views, list) or not views:
        raise ValueError("Expected a list of views")
    if not isinstance(standard, dict) or set(standard) - {"tolerance", "roles", "gaps", "centered"}:
        raise ValueError("A standard holds tolerance, roles, gaps and centered")
    tolerance = number(standard.get("tolerance", 0.5), "tolerance")
    roles, gaps = standard.get("roles", {}), standard.get("gaps", {})
    centered = standard.get("centered", [])
    if not isinstance(centered, list) or not all(isinstance(group, str) for group in centered):
        raise ValueError("centered must be a list of group names")
    if tolerance < 0 or not isinstance(roles, dict) or not isinstance(gaps, dict):
        raise ValueError("Invalid standard")
    for role, values in roles.items():
        if not isinstance(values, dict) or set(values) - {"width", "height", "font", "min_font", "pad", "text", "insets"}:
            raise ValueError(f"Unknown value in role {role}")
        if values.get("text", "center") not in ("center", "right"):
            raise ValueError(f"text in role {role} must be center or right")
        insets = values.get("insets", {})
        if not isinstance(insets, dict) or set(insets) - {"left", "top", "right", "bottom"}:
            raise ValueError("Use named edges in insets")
        for value in insets.values():
            number(value, "inset")
        if "min_font" in values:
            number(values["min_font"], "min_font")
    findings, sizes, spacing, seen, used, owner = [], {}, {}, set(), set(), {}

    def add(view, name, issue, level, detail):
        findings.append({"view": view, "part": name, "problem": issue, "level": level, "detail": detail})

    total = 0
    for entry in views:
        if not isinstance(entry, dict) or not isinstance(entry.get("items"), list):
            raise ValueError("Each view needs a name and a list of items")
        view = entry.get("view")
        if not isinstance(view, str) or not view or view in seen:
            raise ValueError("View names must be present and unique")
        seen.add(view)
        bounds = box(entry["bounds"], "bounds") if "bounds" in entry else None
        groups, names, words, ends = {}, set(), [], {}
        required = entry.get("required_roles", [])
        if not isinstance(required, list) or not all(isinstance(r, str) and r.strip() for r in required):
            raise ValueError("required_roles must be a list of role names")
        if not entry["items"] and not required:
            raise ValueError("Supply measurements or required roles")
        present = set()
        for item in entry["items"]:
            name, role = item.get("id"), item.get("role")
            if not isinstance(name, str) or not isinstance(role, str) or name in names:
                raise ValueError(f"Each part in {view} needs a unique id and a role")
            names.add(name)
            total += 1
            used.add(role)
            present.add(role)
            owner[view, name] = role
            area = box(item.get("box"), "box")
            if bounds and outside(area, bounds) > tolerance:
                add(view, name, "off-screen", "defect", f"{outside(area, bounds):g} outside the view")
            limits = [area] + ([box(item["clip"], "clip")] if item.get("clip") else [])
            rule = roles.get(role, {})
            missing = []
            if rule.get("insets"):
                if bounds is None:
                    missing.append("bounds")
                else:
                    distances = dict(left=area[0]-bounds[0], top=area[1]-bounds[1],
                                     right=bounds[2]-area[2], bottom=bounds[3]-area[3])
                    for edge, expected_inset in rule["insets"].items():
                        distance = distances[edge]
                        if abs(distance-expected_inset) > tolerance:
                            add(view, name, "inset", "defect",
                                f"{edge} {distance:g}, standard {expected_inset:g}")
            if ("font" in rule or "min_font" in rule) and "font" not in item:
                missing.append("font")
            if "pad" in rule and "pad" not in item:
                missing.append("pad")
            if "text" in rule and not item.get("text"):
                missing.append("text")
            if missing:
                add(view, name, "missing measurement", "unchecked",
                    "Required by role " + role + ": " + ", ".join(missing))
            if item.get("text"):
                text = box(item["text"], "text")
                over = max(outside(text, limit) for limit in limits)
                if over > tolerance:
                    add(view, name, "overflow", "defect", f"Text is {over:g} outside its box")
                shown = text if len(limits) == 1 else tuple(
                    pick(edge, limit) for pick, edge, limit in zip((max, max, min, min), text, limits[1]))
                words.append((name, item.get("group"), area, shown, item.get("layer", 0)))
                wish = roles.get(role, {}).get("text")
                if wish == "center":
                    off = max(abs(text[i] + text[i + 2] - area[i] - area[i + 2]) / 2 for i in (0, 1))
                    if off > tolerance:
                        add(view, name, "alignment", "defect", f"Text is {off:g} off the center of its box")
                elif wish == "right":
                    ends.setdefault((role, item.get("group")), []).append((view, name, round(text[2], 2)))
            shrunk = "font" in item and "base_font" in item and item["font"] < item["base_font"]
            allowed = shrunk and item["font"] >= roles.get(role, {}).get("min_font", float("inf"))
            if "min_font" in rule and "font" in item and not shrunk:
                if number(item["font"], "font") < rule["min_font"]:
                    add(view, name, "size", "defect", f"font {item['font']:g} below minimum {rule['min_font']:g}")
            if shrunk and not allowed:
                add(view, name, "shrunk text", "defect", f"{item['font']:g} instead of {item['base_font']:g}")
            lines = item.get("lines")
            if lines is not None:
                if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
                    raise ValueError("lines must be a list of strings")
                for issue in text_issues(item.get("source"), lines):
                    add(view, name, *issue)
            measured = {"width": area[2] - area[0], "height": area[3] - area[1]}
            if "font" in item:
                measured["font"] = number(item["base_font" if allowed else "font"], "font")
            if "pad" in item:
                box(item["pad"], "pad")
                if abs(item["pad"][1] - item["pad"][3]) > tolerance:
                    add(view, name, "padding", "look", f"Top {item['pad'][1]:g} and bottom {item['pad'][3]:g} differ")
                measured.update(zip(("pad left", "pad top", "pad right", "pad bottom"), item["pad"]))
            measured["lines"] = len(lines) if lines else 1
            sizes.setdefault(role, []).append((view, name, measured))
            if item.get("group"):
                groups.setdefault(item["group"], []).append((name, area))
        for role in sorted(set(required) - present):
            add(view, role, "missing role", "unchecked", "No measurement for required role")
        expected = entry.get("expected", [])
        if not isinstance(expected, list) or not all(isinstance(name, str) for name in expected):
            raise ValueError("expected must be a list of ids")
        for name in expected:
            if name not in names:
                add(view, name, "missing", "defect", "Expected on this screen but not recorded")
        for rows in ends.values():
            compare(rows, None, tolerance, "alignment", "text right edge", add)
        for index, (name, group, area, text, layer) in enumerate(words):
            for other, other_group, other_area, other_text, other_layer in words[index + 1:]:
                nested = outside(area, other_area) <= 0 or outside(other_area, area) <= 0
                same = group is not None and group == other_group
                if layer == other_layer and not nested and not same and covered(text, other_text) > tolerance:
                    add(view, name, "overlap", "defect", f"Text covers text of {other} by {covered(text, other_text):g}")
        # A window may cover text on purpose, so list it once for a person to judge.
        windows = entry.get("windows", [])
        if not isinstance(windows, list) or not all(isinstance(w, dict) and "layer" in w for w in windows):
            raise ValueError("Each window needs a layer and a box")
        order = [window["layer"] for window in windows]
        for layer in sorted({str(row[4]) for row in words if row[4] != 0 and row[4] not in order}):
            add(view, layer, "layer", "look", "No window box given, so text it covers was not checked")
        for index, window in enumerate(windows):
            face = box(window.get("box"), "window box")
            hidden = [name for name, _, _, text, layer in words
                      if layer not in order[index:] and covered(face, text) > tolerance]
            if hidden:
                add(view, str(window["layer"]), "layer", "look", f"Covers text of: {', '.join(hidden)}")
        for group, parts in groups.items():
            centers = lambda axis: [(a[axis] + a[axis + 2]) / 2 for _, a in parts]
            across = max(centers(0)) - min(centers(0)) >= max(centers(1)) - min(centers(1))
            axis = 0 if across else 1
            parts.sort(key=lambda part: part[1][axis])
            for index, (name, a) in enumerate(parts):
                for other, b in parts[index + 1:]:
                    if covered(a, b) > tolerance:
                        add(view, name, "overlap", "defect", f"Covers {other} by {covered(a, b):g}")
            side = 1 - axis
            lanes = [(a[side], a[side + 2]) for _, a in parts]
            single = max(start for start, _ in lanes) < min(end for _, end in lanes)
            if len(parts) < 2 or not single:
                continue
            for (first, a), (second, b) in zip(parts, parts[1:]):
                gap = b[axis] - a[axis + 2]
                if gap >= -tolerance:
                    owner[view, f"{first} to {second}"] = group
                    spacing.setdefault(re.sub(r"#\d+$", "", group), []).append((view, f"{first} to {second}", round(gap, 2)))
            edges = [("start", 0), ("center", None), ("end", 2)]
            spread = []
            for _, offset in edges:
                values = [(a[side] + a[side + 2]) / 2 if offset is None else a[side + offset] for _, a in parts]
                spread.append(max(values) - min(values))
            if re.sub(r"#\d+$", "", group) in centered:
                if spread[1] > tolerance:
                    add(view, group, "alignment", "defect", f"Centers differ by {spread[1]:g}")
            elif min(spread) > tolerance:
                add(view, group, "alignment", "defect", f"No shared edge or center, off by {min(spread):g}")
    for role, rows in sizes.items():
        target = roles.get(role, {})
        pad = target.get("pad")
        if pad is not None:
            box(pad, "pad")
        wanted = {**{k: v for k, v in target.items() if k not in ("pad", "min_font", "text", "insets")},
                  **(dict(zip(("pad left", "pad top", "pad right", "pad bottom"), pad)) if pad else {})}
        for key in ("width", "height", "font", "pad left", "pad top", "pad right", "pad bottom"):
            values = [(v, n, round(m[key], 2)) for v, n, m in rows if key in m]
            if key == "width" and wanted.get(key) == "same":
                compare(values, None, tolerance, "size", key, add)
                continue
            goal = number(wanted[key], key) if key in wanted else None
            if key == "width" and goal is None:
                continue
            issue = "padding" if key.startswith("pad") else "size"
            if key == "height" and goal is None:
                for count in {m["lines"] for _, _, m in rows}:
                    same = [(v, n, round(m[key], 2)) for v, n, m in rows if m["lines"] == count]
                    compare(same, None, tolerance, issue, key, add)
            else:
                # Type sizes are chosen, not computed, so half a unit is already a difference.
                compare(values, goal, min(tolerance, 0.49) if key == "font" else tolerance, issue, key, add)
    for group, rows in spacing.items():
        goal = number(gaps[group], "gap") if group in gaps else None
        compare(rows, goal, tolerance, "gap", "gap", add)
    causes = Counter((f["problem"], f["level"], owner.get((f["view"], f["part"]), f["part"])) for f in findings)
    summary = [{"problem": problem, "level": level, "where": where, "count": count}
               for (problem, level, where), count in causes.most_common()]
    return {"views": len(views), "parts": total, "summary": summary, "findings": findings,
            "unused_standard": sorted((set(roles) - used) | (set(gaps) - set(spacing)))}


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def main(args):
    if len(args) not in (1, 3) or (len(args) == 3 and args[1] != "--standard"):
        print("Usage: check_layout.py views.json [--standard standard.json]", file=sys.stderr)
        return 2
    try:
        report = audit(read(args[0]), read(args[2]) if len(args) == 3 else {})
    except (OSError, ValueError, TypeError, AttributeError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["findings"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main(sys.argv[1:]))
