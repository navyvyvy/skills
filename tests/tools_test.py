"""Plant faults and confirm that the working tools find them, and stay quiet without them."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
PY = sys.executable


def tool(name, *args, cwd):
    done = subprocess.run([PY, "-B", SKILLS / name, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL)
    return done.returncode, json.loads(done.stdout) if done.stdout.startswith(("{", "[")) else done.stderr


def write(root, files):
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8", newline="")


def repo(root, files):
    write(root, files)
    for args in (["init", "-q"], ["config", "user.email", "t@example.com"], ["config", "user.name", "t"],
                 ["config", "core.autocrlf", "false"], ["add", "-A"], ["commit", "-qm", "before"]):
        subprocess.run(["git", "-C", root, *args], check=True)


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file() and ".git" not in p.parts}


def undo(root):
    """Two fixes, one test that only knows the first."""
    repo(root, {"shop.py": "def price(n):\r\n    return n * 9\r\n\r\n\r\ndef stock(n):\r\n    return n\r\n", "gone.py": "OLD = 1\n", ".gitignore": "secret.txt\n"})
    write(root, {"shop.py": "def price(n):\r\n    return n * 10\r\n\r\n\r\ndef stock(n):\r\n    return max(n, 0)\r\n",
                 "extra.py": "BONUS = 1\n", "secret.txt": "x", "test_shop.py": "import shop, extra\nassert shop.price(1) == 10\nassert shop.stock(1) == 1\n"})
    (root / "gone.py").unlink()
    script = "verify/scripts/undo_check.py"
    code, report = tool(script, "--", PY, "-B", "test_shop.py", cwd=root)
    assert code == 1, report
    assert {r["part"]: r["result"] for r in report["rows"]} == {
        "shop.py:2": "noticed", "shop.py:6": "missed", "gone.py (removed file)": "missed", "extra.py (new file)": "noticed"}, report
    write(root, {"test_shop.py": "import shop, extra\nassert shop.price(1) == 10\nassert shop.stock(-1) == 0\n"})
    before = snapshot(root)
    code, report = tool(script, "--skip", "gone.py", "--", PY, "-B", "test_shop.py", cwd=root)
    assert code == 0 and report["noticed"] == 3, report
    assert snapshot(root) == before
    assert tool(script, "--", PY, "-c", "raise SystemExit(1)", cwd=root)[0] == 2
    needs = [PY, "-c", "open('secret.txt')"]
    assert tool(script, "--", *needs, cwd=root)[0] == 2
    assert tool(script, "--include", "secret.txt", "--", *needs, cwd=root)[1]["missed"] == 4
    assert tool(script, "--max", "1", "--", PY, "-c", "", cwd=root)[0] == 2


def decisions(root):
    write(root, {"ui/shop.lua": "local GAP = 10\nlabel = '구매'\n", "decisions.json": json.dumps([
        {"id": "gap", "decided": "2026-12-01", "what": "간격은 10", "check": [{"file": "ui/*.lua", "has": r"GAP = 10\b"}]},
        {"id": "no-auto", "decided": "2026-12-01", "what": "자동 구매 삭제", "check": [{"file": "**/*.lua", "lacks": "자동 ?구매"}]},
        {"id": "later", "decided": "2026-12-01", "from": "2999-01-01", "what": "새 가격", "check": [{"file": "ui/shop.lua", "has": "PRICE = 5"}]},
        {"id": "old", "decided": "2026-01-01", "until": "2026-02-01", "what": "할인", "check": [{"file": "ui/shop.lua", "has": "SALE"}]},
        {"id": "tone", "decided": "2026-12-01", "what": "무늬 없는 판"}], ensure_ascii=False)})
    script = "preserve/scripts/decisions.py"
    code, report = tool(script, "decisions.json", cwd=root)
    assert code == 0 and report["kept"] == ["gap", "no-auto"], report
    assert [len(report[k]) for k in ("by_eye", "not_yet", "expired")] == [1, 1, 1]
    write(root, {"ui/shop.lua": "local GAP = 100\nlabel = '자동구매'\n"})
    code, report = tool(script, "decisions.json", cwd=root)
    assert code == 1 and [r["id"] for r in report["broken"]] == ["gap", "no-auto"], report
    assert "ui/shop.lua:2" in report["broken"][1]["problems"][0]
    (root / "ui/shop.lua").unlink()
    assert len(tool(script, "decisions.json", cwd=root)[1]["broken"]) == 2
    for bad in ("[]", '[{"id":"a","what":"b"}]', '[{"id":"a","decided":"soon","what":"b"}]',
                '[{"id":"a","decided":"2026-01-01","what":"b","check":[{"file":"x","is":"y"}]}]'):
        write(root, {"decisions.json": bad})
        assert tool(script, "decisions.json", cwd=root)[0] == 2, bad


def lost(root):
    repo(root, {"menu.html": "<button>저장하기</button><button>모두 지우기</button><p>하루 한 번만 살 수 있습니다</p>",
                "keys.js": 'const keys = {undo: "Ctrl+Z", redo: "Ctrl+Y"};\nfunction openHelp() {}\nfunction save() {}\n',
                "README.md": "# Shop\n\nRefunds take 7 days.\n"})
    write(root, {"menu.html": "<button>저장하기</button><p>하루에 한 번만 살 수 있어요</p>",
                 "keys.js": 'const keys = {undo: "Ctrl+Z"};\n', "save.js": "function save() {}\n"})
    code, report = tool("preserve/scripts/find_lost.py", "HEAD", cwd=root)
    assert code == 1 and {r["was"] for r in report["lost"]} == {"모두 지우기", "Ctrl+Y"} and report["lost_names"] == {"keys.js": ["openHelp"]}, report
    assert [r["before"] for r in report["reworded"]] == ["하루 한 번만 살 수 있습니다"], report
    subprocess.run(["git", "-C", root, "checkout", "-q", "."], check=True)
    assert tool("preserve/scripts/find_lost.py", "HEAD", cwd=root)[0] == 0
    assert tool("preserve/scripts/find_lost.py", "nope", cwd=root)[0] == 2


def nudge(root):
    layout = """import json
from theme import GAP
def row(view, gap): return {"view": view, "items": [{"id": f"b{i}", "role": "button", "group": "footer", "box": [i * (100 + gap), 0, 100, 48]} for i in range(3)]}
print(json.dumps([row("shop", GAP), row("bag", 10)]))
"""
    write(root, {"theme.py": "GAP = 10\n", "layout.py": layout})
    before = snapshot(root)
    args = ["--file", "theme.py", "--old", "GAP = 10", "--new", "GAP = 17", "--value", "10", "--", PY, "-B", "layout.py"]
    code, report = tool("reuse/scripts/nudge.py", *args, cwd=root)
    assert code == 1 and report["did_not_follow"] == ["/bag/footer/gap b0 to b1", "/bag/footer/gap b1 to b2"], report
    assert snapshot(root) == before
    write(root, {"layout.py": layout.replace('"bag", 10', '"bag", GAP')})
    assert tool("reuse/scripts/nudge.py", *args, cwd=root)[0] == 0
    write(root, {"layout.py": layout.replace("GAP)", "9)").replace("from theme import GAP", "")})
    assert tool("reuse/scripts/nudge.py", *args, cwd=root)[0] == 2
    write(root, {"layout.py": "import json, time\nprint(json.dumps({'a': time.time()}))\n"})
    assert "differ" in tool("reuse/scripts/nudge.py", *args, cwd=root)[1]


def moved(root):
    def view(name, top, **extra):
        return {"view": name, "screen": "shop", "bounds": [0, 0, 800, 800], "items": [
            {"id": "buy", "role": "button", "box": [20, top, 100, 48], **extra},
            {"id": "note", "role": "note", "box": [20, 20, 100, 24]}]}
    for top, extra, expected in ((600, {}, []), (640, {}, [("buy", "look")]), (640, {"fixed": True}, [("buy", "defect")])):
        write(root, {"views.json": json.dumps([view("empty", 600, **extra), view("full", top, **extra)])})
        code, report = tool("fit/scripts/check_layout.py", "views.json", cwd=root)
        assert isinstance(report, dict), report
        found = [(f["part"], f["level"]) for f in report["findings"] if f["problem"] == "moved"]
        assert found == expected and code == int(bool(expected)), report


def game(root):
    """The LOVE recorder, on a real window when LOVE is installed."""
    if not (shutil.which("love") and shutil.which("xvfb-run")):
        return print("LOVE recorder skipped, because love or xvfb-run is missing")
    shutil.copy(SKILLS / "fit/scripts/capture_love.lua", root)
    write(root, {"conf.lua": "function love.conf(t) t.window.width, t.window.height, t.modules.audio = 640, 360, false end",
                 "main.lua": """
local fit = require("capture_love")
local function draw(name, lines, wide)
  fit.start("shop/" .. name, {screen = "shop"})
  love.graphics.push(); love.graphics.translate(10, 0); love.graphics.scale(2)
  love.graphics.printf(string.rep("line ", lines), 0, 0, 40, "left")
  local y = 20 + 14 * lines
  fit.box("buy", "button", 0, y, 60, 24, {fixed = true})
  love.graphics.printf(wide and "Buy everything" or "Buy", 0, y + 4, wide and 200 or 60, "center")
  love.graphics.pop(); fit.stop()
end
function love.draw()
  draw("empty", 1); draw("full", 3); draw("wide", 1, true)
  io.write(fit.json()); io.flush(); love.event.quit()
end"""})
    done = subprocess.run(["xvfb-run", "-a", "love", root], capture_output=True, text=True, timeout=60)
    views = json.loads(done.stdout[done.stdout.index("["):])
    button = next(i for i in views[0]["items"] if i["id"] == "buy")
    assert button["box"] == [10, 68, 120, 48] and button["source"] == "Buy", views[0]
    assert abs(button["text"][0] + button["text"][2] / 2 - 70) <= 1, button
    write(root, {"views.json": json.dumps(views)})
    code, report = tool("fit/scripts/check_layout.py", "views.json", cwd=root)
    assert code == 1 and [f["part"] for f in report["findings"] if f["problem"] == "moved" and f["level"] == "defect"] == ["buy"], report


if __name__ == "__main__":
    for case in (undo, decisions, lost, nudge, moved, game):
        with tempfile.TemporaryDirectory() as folder:
            case(Path(folder).resolve())
        print(f"{case.__name__} passed", flush=True)
