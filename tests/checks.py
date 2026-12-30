"""Offline CLI tests with synthetic inputs. No application or model required."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"


def test(root):
    count = 0

    def write(name, value):
        text = value if isinstance(value, str) else json.dumps(value)
        (root / name).write_text(text, encoding="utf-8")
        return name

    def check(skill, status, *args):
        nonlocal count
        scripts = {"reuse": "check_change.py", "preserve": "check_revision.py",
                   "fresh-eyes": "check_view.py"}
        script = SKILLS / skill / "scripts" / scripts[skill]
        proc = subprocess.run([sys.executable, "-B", script, *args], cwd=root,
                              capture_output=True, text=True, encoding="utf-8")
        if proc.returncode != status:
            raise AssertionError((args, status, proc.returncode, proc.stdout, proc.stderr))
        count += 1
        return json.loads(proc.stdout) if status != 2 else None

    def require(actual, expected):
        if actual != expected:
            raise AssertionError((actual, expected))

    folder = ["--summary", "--folder", "."]
    plan = "id,expected_before,expected_after\nweb,4,5\narchive,4,4\n"
    header = "id,observed_before,observed_after\n"
    write("irrelevant.csv", "region,year\n")
    check("reuse", 2, *folder)
    write("rules.csv", plan)
    check("reuse", 2, *folder)
    write("capture.CSV", header + "web,4,5\n")
    report = check("reuse", 1, *folder)
    require(report["result"]["findings"][0]["id"], "archive")
    require("missing_row" in report["result"]["findings"][0]["issues"], True)
    write("capture.CSV", header + "archive,4,4\nweb,4,5\n")
    require(check("reuse", 0, *folder)["coverage"], "planned")
    write("copy.csv", plan)
    check("reuse", 2, *folder)
    pair = ["--plan", "rules.csv", "capture.CSV"]
    check("reuse", 0, *pair)
    write("capture.CSV", header + "web,4,4\narchive,4,5\nother,4,4\n")
    rows = check("reuse", 1, *pair)
    require([v["issues"] for v in rows], [["missed_update"], ["unexpected_change"], ["unplanned_row"]])
    write("capture.CSV", header + "web,4,5\n web,4,5\n")
    check("reuse", 2, *pair)
    write("capture.CSV", header)
    check("reuse", 1, *pair)
    write("combined.csv", "id,expected_before,expected_after,observed_before,observed_after\nweb,4,5,4,5\n")
    check("reuse", 0, "combined.csv")
    check("reuse", 2, *folder)

    write("before", {"layout": {"gap": 4}, "saved": 4})
    write("attempt", {"layout": {"gap": 5}, "saved": 5})
    write("after", {"layout": {"gap": 4}, "saved": 4})
    write("approved", [{"path": ["layout", "gap"], "from": 4, "to": 5}])
    args = ["before", "after", "approved"]
    retry = [*args, "--previous", "attempt"]
    report = check("preserve", 1, *retry)
    require(report["regressed"][0]["path"], ["layout", "gap"])
    require(report["resolved"][0]["path"], ["saved"])
    write("after", {"layout": {"gap": 5}, "saved": 4})
    check("preserve", 0, *args)
    require(check("preserve", 0, *retry)["current_status"], "clean")
    write("attempt", '{"saved":4,"saved":5}')
    check("preserve", 2, *retry)
    write("approved", [{"path": ["saved"], "from": 3, "to": 6}])
    check("preserve", 2, *args)

    write("before", {"menu": {"tea": 3, "old": {"price": 1}}})
    changes = [{"path": ["menu", "cake"], "to": {"price": 5}},
               {"path": ["menu", "old"], "from": {"price": 1}}]
    write("approved", changes)
    write("after", {"menu": {"tea": 3, "cake": {"price": 5}}})
    require(check("preserve", 0, *args), [])
    write("after", {"menu": {"tea": 3, "old": {"price": 1}}})
    require([x["issue"] for x in check("preserve", 1, *args)], ["missing_field", "not_removed"])
    write("after", {"menu": {"tea": 3, "cake": {"price": 6}, "extra": 1}})
    require(sorted(x["issue"] for x in check("preserve", 1, *args)), ["target_mismatch", "unexpected_change"])
    write("approved", [{"path": ["menu", "tea"], "to": 3}])
    check("preserve", 2, *args)
    write("approved", [{"path": ["menu", "tea"], "from": 4}])
    check("preserve", 2, *args)
    write("approved", [{"path": ["shop", "cake"], "to": 3}])
    check("preserve", 2, *args)

    write("rules", {"en": {"action": ["Renew", "Renew now"], "price": ["USD 12"]},
                    "ko": {"action": ["갱신"]}})
    views = {"en": {"button": "Renew", "price": "usd   12"}, "ko": {"button": "갱신"}}
    write("view", views)
    check("fresh-eyes", 0, "rules", "view")
    for field, value, issue in [("note", "Renew now", "repeated_cue"),
                                ("note", " RENEW ", "repeated_text"),
                                ("price", "USD 120", "missing_cue")]:
        write("view", {**views, "en": {**views["en"], field: value}})
        require(check("fresh-eyes", 1, "rules", "view")[0]["issue"], issue)
    write("view", {**views, "ko": {"button": "갱신", "note": "갱신!"}})
    require(check("fresh-eyes", 1, "rules", "view")[0]["issue"], "repeated_text")
    write("view", {**views, "ko": {"button": "갱신", "note": "갱신?"}})
    check("fresh-eyes", 0, "rules", "view")
    write("rules", {"첫 화면": {"안내": ["하루 한 번"]}})
    write("view", {"첫 화면": {"버튼": "시작"}})
    script = SKILLS / "fresh-eyes/scripts/check_view.py"
    raw = subprocess.run([sys.executable, "-B", script, "rules", "view"], cwd=root,
                         capture_output=True).stdout.decode("utf-8")
    require("첫 화면" in raw and "안내" in raw, True)
    write("rules", {"en": {"action": ["Renew", "Renew now"], "price": ["USD 12"]},
                    "ko": {"action": ["갱신"]}})
    write("view", {"en": views["en"]})
    require(check("fresh-eyes", 1, "rules", "view")[0]["issue"], "missing_view")
    write("view", '{"en":{},"en":{}}')
    check("fresh-eyes", 2, "rules", "view")
    write("rules", {})
    write("view", views)
    check("fresh-eyes", 2, "rules", "view")
    print(f"{count} CLI checks passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        test(Path(directory))
