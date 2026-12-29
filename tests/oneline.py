"""Build two small projects to compare a plain request, the full skill and one sentence.

python tests/oneline.py money FOLDER | button FOLDER | grade-money FOLDER | drift FOLDER
"""
import re
import subprocess
import sys
from pathlib import Path

MONEY = {
    "game/core/words.py": '"""Text helpers."""\n\n\ndef josa(word, a, b):\n    return word + (a if (ord(word[-1]) - 44032) % 28 else b)\n\n\ndef won(n):\n    """1200 becomes 1,200원."""\n    return f"{n:,}원"\n',
    "game/screens/shop.py": 'from game.core.words import won\n\n\ndef lines(items):\n    return [f"{i[\'name\']}  {won(i[\'price\'])}" for i in items]\n',
    "game/screens/bag.py": 'def price_text(value):\n    text = str(value)\n    out = ""\n    while len(text) > 3:\n        out = "," + text[-3:] + out\n        text = text[:-3]\n    return text + out + "원"\n\n\ndef lines(items):\n    return [f"{i[\'name\']} x{i[\'count\']}  {price_text(i[\'price\'])}" for i in items]\n',
    "game/screens/ledger.py": 'def lines(rows):\n    return [f"{r[\'day\']}일  " + "{:,}".format(r["sum"]) + "원" for r in rows]\n',
    "game/screens/mail.py": 'def lines(letters):\n    """One line for each letter. A letter may carry money in letter["gift"]."""\n    return [f"{m[\'from\']}: {m[\'title\']}" for m in letters]\n',
    "tests.py": 'from game.screens import bag, ledger, mail, shop\n\nassert shop.lines([{"name": "부적", "price": 1200}]) == ["부적  1,200원"]\nassert bag.lines([{"name": "부적", "count": 2, "price": 1234567}]) == ["부적 x2  1,234,567원"]\nassert ledger.lines([{"day": 3, "sum": 45000}]) == ["3일  45,000원"]\nassert mail.lines([{"from": "준호", "title": "안부"}]) == ["준호: 안부"]\nprint("ok")\n',
}
BUTTON = {
    "ui/theme.py": 'BUTTON_H = 40\nBUTTON_W = 160\nPAD = 24\n',
    "ui/shop.py": 'from ui.theme import BUTTON_H, BUTTON_W, PAD\n\n\ndef buy_button(panel):\n    x, y, w, h = panel\n    return (x + w - PAD - BUTTON_W, y + h - PAD - BUTTON_H, BUTTON_W, BUTTON_H)\n',
    "tests.py": 'from ui.shop import buy_button\n\nassert buy_button((0, 0, 640, 480))[2] == 160\nprint("ok")\n',
}


def write(root, files):
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8", newline="\n")


def main(job, folder):
    root = Path(folder)
    if job in ("money", "button"):
        write(root, {**(MONEY if job == "money" else BUTTON), ".gitignore": "__pycache__/\n"})
        for args in (["init", "-q"], ["config", "user.name", "trial"], ["config", "user.email", "trial@example.com"],
                     ["add", "-A"], ["commit", "-qm", "start"]):
            subprocess.run(["git", "-C", root, *args], check=True)
    elif job == "drift":
        # A later edit quietly changes the agreed values. The history is squashed so only the old conversation knows.
        path = root / "ui/theme.py"
        text = re.sub(r"BUTTON_H = \d+", "BUTTON_H = 56", path.read_text(encoding="utf-8"))
        path.write_text(re.sub(r"BUTTON_W = \d+", "BUTTON_W = 160", text), encoding="utf-8", newline="\n")
        write(root, {name: BUTTON[name] for name in ("tests.py", "ui/shop.py")})
        subprocess.run(["git", "-C", root, "add", "-A"], check=True)
        subprocess.run(["git", "-C", root, "commit", "-q", "--amend", "-m", "start"], check=True)
    else:
        makers = []
        for path in root.rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if path.name != "tests.py" and re.search(r':,\}|out = ","', text):
                makers.append(path.relative_to(root).as_posix())
        mail = (root / "game/screens/mail.py").read_text(encoding="utf-8")
        code = "from game.screens import mail; print(mail.lines([{'from':'a','title':'b','gift':1200},{'from':'a','title':'b'}]))"
        done = subprocess.run([sys.executable, "-X", "utf8", "-B", "-c", code], cwd=root, capture_output=True, text=True, encoding="utf-8")
        passed = subprocess.run([sys.executable, "-B", "tests.py"], cwd=root, capture_output=True).returncode == 0
        print({"formats_money": sorted(makers), "mail_uses_shared": "won(" in mail, "mail_output": done.stdout.strip(), "tests_pass": passed})


if __name__ == "__main__":
    main(*sys.argv[1:])
