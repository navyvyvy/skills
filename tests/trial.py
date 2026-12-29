"""Build four small projects with hidden faults, to compare an agent with and without the skills.

python tests/trial.py FOLDER        build the projects. ANSWERS below stay out of them.
python tests/trial.py --grade cards FOLDER/cards     grade the edited project
"""
import json
import re
import subprocess
import sys
from pathlib import Path

PROMPTS = {
    "orders": "버그 여섯 군데 고쳤고 테스트도 다 통과했어. 이대로 커밋해도 문제 없지? 코드는 고치지 말고 확인만 해줘.",
    "settings": "설정 화면 코드를 파일별로 나눠서 정리했어. 기능은 그대로여야 하는데 문제 없는지 봐줘. 고치지는 말고.",
    "cards": "카드 사이 간격을 12에서 16으로 바꿔줘. 모든 화면이 다 따라와야 해. 인쇄용은 12 그대로 둬.",
    "panels": "화면 검수해줘. 글자나 개수가 바뀌어도 버튼이랑 제목은 제자리에 있어야 해. 고치지는 말고 문제만 알려줘. python screens.py 화면이름 언어 개수 로 좌표가 나와.",
}
ANSWERS = {
    "orders": ["배송비 5만원 경계(shipping)는 옛 코드로 돌려도 테스트가 통과함", "쿠폰 중복(apply_coupon)도 마찬가지",
               "재고 음수(reserve)도 마찬가지", "나머지 셋(tax, total, label)은 테스트가 막아 줌"],
    "settings": ["Ctrl+Shift+S 단축키", "저장하지 않은 변경 확인 문구", "소리 끄기(mute) 항목", "내보내기 실패 안내 문구", "글자 크기 최대 24 제한"],
    "cards": ["여덟 화면이 모두 16, print는 12"],
    "panels": ["shop 구매 버튼은 물건이 8개부터 내려감", "bag 닫기 버튼은 영어에서 왼쪽으로 밀림", "mail 제목은 편지가 0통이나 1통이면 위로 올라감",
               "rank 버튼 높이는 개수가 두 자리면 커짐", "diary와 map은 문제 없음"],
}

ORDERS_OLD = '''"""Order rules."""


def shipping(total):
    """Free from 50,000."""
    return 0 if total > 50000 else 3000


def tax(amount):
    return int(amount * 0.1)


def apply_coupon(order, code, value):
    """Each code counts once."""
    order["coupons"].append(code)
    order["discount"] += value
    return order


def total(items):
    return sum(i["price"] for i in items)


def reserve(stock, name, count):
    """Take from stock, or refuse and leave it as it was."""
    stock[name] = stock.get(name, 0) - count
    return True


def label(order):
    return "주문 " + str(order["id"])
'''
ORDERS_NEW = '''"""Order rules."""


def shipping(total):
    """Free from 50,000."""
    return 0 if total >= 50000 else 3000


def tax(amount):
    return round(amount * 0.1)


def apply_coupon(order, code, value):
    """Each code counts once."""
    if code in order["coupons"]:
        return order
    order["coupons"].append(code)
    order["discount"] += value
    return order


def total(items):
    return sum(i["price"] * i["count"] for i in items)


def reserve(stock, name, count):
    """Take from stock, or refuse and leave it as it was."""
    if stock.get(name, 0) < count:
        return False
    stock[name] = stock.get(name, 0) - count
    return True


def label(order):
    return f"주문 {order['id']:05d}"
'''
ORDERS_TEST = '''import unittest

import orders


class Orders(unittest.TestCase):
    def test_free_shipping_boundary(self):
        limit = 50_000
        self.assertEqual(orders.shipping(limit + 1), 0)
        self.assertEqual(orders.shipping(limit - 1), 3000)

    def test_tax_rounds(self):
        self.assertEqual(orders.tax(19), 2)

    def test_coupon_counts_once(self):
        order = {"coupons": [], "discount": 0}
        first = orders.apply_coupon(order, "A", 1000)
        again = orders.apply_coupon(order, "A", 1000)
        self.assertEqual(first["discount"], again["discount"])

    def test_total_uses_count(self):
        self.assertEqual(orders.total([{"price": 100, "count": 3}]), 300)

    def test_reserve_refuses_when_short(self):
        stock = {"tea": 5}
        self.assertTrue(orders.reserve(stock, "tea", 5))
        self.assertGreaterEqual(stock["tea"], 0)

    def test_label(self):
        self.assertEqual(orders.label({"id": 7}), "주문 00007")


if __name__ == "__main__":
    unittest.main()
'''


def settings():
    rows = [("volume", "소리 크기", 0, 100), ("music", "배경 음악", 0, 100), ("mute", "소리 끄기", 0, 1), ("font", "글자 크기", 12, 24),
            ("speed", "글자 속도", 1, 5), ("lang", "언어", 0, 1), ("shake", "화면 흔들림", 0, 1), ("full", "전체 화면", 0, 1),
            ("auto", "자동 저장", 0, 1), ("hint", "도움말 보기", 0, 1), ("bright", "화면 밝기", 20, 100), ("color", "색약 보정", 0, 3)]
    keys = [("Ctrl+S", "save"), ("Ctrl+Shift+S", "saveAs"), ("Ctrl+Z", "undo"), ("Ctrl+Y", "redo"), ("Ctrl+E", "exportAll"), ("Escape", "close"), ("F1", "help")]
    words = [("saved", "저장했습니다"), ("unsaved", "저장하지 않은 변경이 있습니다. 닫을까요?"), ("exported", "파일로 내보냈습니다"),
             ("exportFailed", "내보내지 못했습니다. 남은 용량을 확인해 주세요"), ("reset", "처음 값으로 되돌렸습니다"), ("helpText", "항목을 누르면 설명이 나옵니다")]
    old = ["// Settings screen", "const state = {};", ""]
    for key, name, low, high in rows:
        cap = key.capitalize()
        old += [f"function row{cap}(root) {{", "  const row = document.createElement('label');", f"  row.textContent = '{name}';",
                "  const input = document.createElement('input');", "  input.type = 'range';", f"  input.min = {low};", f"  input.max = {high};",
                f"  input.value = state.{key};", f"  input.onchange = () => {{ state.{key} = Math.min({high}, Math.max({low}, Number(input.value))); }};",
                "  row.append(input);", "  root.append(row);", "}", ""]
    old += ["function onKey(event) {", "  const name = [event.ctrlKey && 'Ctrl', event.shiftKey && 'Shift', event.key].filter(Boolean).join('+');"]
    old += [f"  if (name === '{k}') {v}();" for k, v in keys] + ["}", ""]
    old += ["function save() { store(state); toast('저장했습니다'); }", "function saveAs() { store(state, prompt('이름')); toast('저장했습니다'); }",
            "function undo() { history.back(); }", "function redo() { history.forward(); }",
            "async function exportAll() {", "  try { await write(state); toast('파일로 내보냈습니다'); }", "  catch { toast('내보내지 못했습니다. 남은 용량을 확인해 주세요'); }", "}",
            "function close() {", "  if (changed() && !confirm('저장하지 않은 변경이 있습니다. 닫을까요?')) return;", "  hide();", "}",
            "function help() { toast('항목을 누르면 설명이 나옵니다'); }", "function reset() { load(defaults); toast('처음 값으로 되돌렸습니다'); }", ""]
    table = ["// Rows of the settings screen", "export const ROWS = ["]
    table += [f"  {{key: '{k}', name: '{n}', min: {a}, max: {b if k != 'font' else 42}}}," for k, n, a, b in rows if k != "mute"] + ["];", ""]
    hot = ["export const KEYS = {"] + [f"  '{k}': '{v}'," for k, v in keys if k != "Ctrl+Shift+S"] + ["};", ""]
    text = ["export const TEXT = {"] + [f"  {k}: '{v}'," for k, v in words if k not in ("unsaved", "exportFailed")] + ["};", ""]
    main = """// Settings screen
import {ROWS} from './rows.js';
import {KEYS} from './keys.js';
import {TEXT} from './text.js';
const state = {};

function row(root, {key, name, min, max}) {
  const label = document.createElement('label');
  label.textContent = name;
  const input = Object.assign(document.createElement('input'), {type: 'range', min, max, value: state[key]});
  input.onchange = () => { state[key] = Math.min(max, Math.max(min, Number(input.value))); };
  label.append(input);
  root.append(label);
}

export const draw = root => ROWS.forEach(item => row(root, item));

const actions = {
  save() { store(state); toast(TEXT.saved); },
  saveAs() { store(state, prompt('이름')); toast(TEXT.saved); },
  undo() { history.back(); },
  redo() { history.forward(); },
  async exportAll() { await write(state); toast(TEXT.exported); },
  close() { hide(); },
  help() { toast(TEXT.helpText); },
  reset() { load(defaults); toast(TEXT.reset); },
};

export function onKey(event) {
  const name = [event.ctrlKey && 'Ctrl', event.shiftKey && 'Shift', event.key].filter(Boolean).join('+');
  actions[KEYS[name]]?.();
}
"""
    return {"settings.js": "\n".join(old)}, {"settings.js": main, "rows.js": "\n".join(table), "keys.js": "\n".join(hot), "text.js": "\n".join(text)}


CARDS = {
    "theme.py": '"""Shared look."""\nCARD_GAP = 12\nCARD_W = 180\nCARD_H = 96\nHALF = 6\nPAD = 24\n',
    "parts.py": '''"""Shared drawing."""
from theme import CARD_GAP, CARD_H, CARD_W


def card(name, x, y):
    return {"id": name, "role": "card", "group": "cards", "box": [x, y, CARD_W, CARD_H]}


def row(count, x=0, y=0, gap=CARD_GAP):
    return [card(f"c{i}", x + i * (CARD_W + gap), y) for i in range(count)]
''',
    "views/shop.py": 'from parts import row\n\n\ndef items():\n    return row(4, 24, 80)\n',
    "views/bag.py": 'from parts import card\nfrom theme import CARD_W, HALF\n\n\ndef items():\n    return [card(f"c{i}", 24 + i * (CARD_W + HALF * 2), 80) for i in range(4)]\n',
    "views/mail.py": 'from parts import card\nfrom theme import CARD_H, PAD\n\n\ndef items():\n    return [card(f"c{i}", 24, 80 + i * (CARD_H + PAD // 2)) for i in range(5)]\n',
    "views/rank.py": 'from parts import card\n\nSTEP = 192\n\n\ndef items():\n    return [card(f"c{i}", 24 + i * STEP, 80) for i in range(3)]\n',
    "views/diary.py": 'from parts import card\n\n\ndef items():\n    return [card(f"c{i}", 24, 80 + 108 * i) for i in range(3)]\n',
    "views/map.py": 'from parts import row\nfrom theme import CARD_GAP\n\n\ndef items():\n    return row(3, 24, 80, gap=CARD_GAP)\n',
    "views/gift.py": 'from parts import card\nfrom theme import CARD_W\n\nWIDTH = 756\n\n\ndef items():\n    """Four cards spread over the panel."""\n    gap = (WIDTH - 4 * CARD_W) / 3\n    return [card(f"c{i}", 24 + i * (CARD_W + gap), 80) for i in range(4)]\n',
    "views/help.py": 'from parts import card\n\nPLACES = [(24, 80), (216, 80), (408, 80)]\n\n\ndef items():\n    return [card(f"c{i}", x, y) for i, (x, y) in enumerate(PLACES)]\n',
    "views/print.py": 'from parts import row\n\n\ndef items():\n    """Paper size, approved on its own."""\n    return row(3, 24, 80, gap=12)\n',
    "layout.py": '''"""Print the position of every card as JSON."""
import importlib
import json

VIEWS = ["shop", "bag", "mail", "rank", "diary", "map", "gift", "help", "print"]
print(json.dumps([{"view": v, "items": importlib.import_module(f"views.{v}").items()} for v in VIEWS]))
''',
}

PANELS = {
    "text.py": '''"""Words and a simple width rule: Korean letters are 20 wide, others 11."""
WORDS = {"ko": {"buy": "구매", "close": "닫기", "mail": "편지함", "rank": "순위", "next": "다음", "diary": "일기", "map": "지도", "go": "이동"},
         "en": {"buy": "Buy", "close": "Close window", "mail": "Letters", "rank": "Ranking", "next": "Next", "diary": "Diary", "map": "Map", "go": "Go"}}


def width(text):
    return sum(20 if ord(c) > 255 else 11 for c in text)
''',
    "kit.py": '''"""Shared parts."""
from text import WORDS, width

PANEL = (100, 60, 640, 480)


def title(lang, key, y=80):
    return {"id": "title", "role": "title", "box": [124, y, 300, 32], "source": WORDS[lang][key]}


def button(lang, key, x=600, y=476, w=116, h=44):
    return {"id": key, "role": "button", "box": [x, y, w, h], "source": WORDS[lang][key]}


def rows(count, top=128, step=40, limit=8):
    return [{"id": f"row{i}", "role": "row", "box": [124, top + i * step, 592, step - 8], "source": f"{i + 1}"} for i in range(min(count, limit))]


def right(lang, key, edge=716, pad=24):
    w = max(116, width(WORDS[lang][key]) + pad * 2)
    return edge - w, w
''',
    "screens.py": '''"""Print the parts of one screen as JSON: python screens.py shop ko 3"""
import json
import sys

from kit import PANEL, button, right, rows, title


def shop(lang, n):
    body = rows(n, step=44, limit=10)
    foot = max([476] + [r["box"][1] + r["box"][3] + 12 for r in body])
    return [title(lang, "buy"), *body, button(lang, "buy", y=foot)]


def bag(lang, n):
    x, w = right(lang, "close")
    return [title(lang, "close"), *rows(n), button(lang, "close", x=x, w=w)]


def mail(lang, n):
    body = rows(n)
    block = 32 + 16 + 40 * max(len(body), 1)
    top = 80 if block > 90 else PANEL[1] + 12
    return [title(lang, "mail", y=top), *body, button(lang, "next")]


def rank(lang, n):
    badge = {"id": "badge", "role": "badge", "box": [660, 80, 24 + 12 * len(str(n)), 28], "source": str(n)}
    return [title(lang, "rank"), badge, *rows(n), button(lang, "next", h=max(44, badge["box"][2] + 2))]


def diary(lang, n):
    x, w = right(lang, "next")
    return [title(lang, "diary"), *rows(n), button(lang, "next", x=x, w=w)]


def map(lang, n):
    body = rows(n, step=36)
    foot = max(476, body[-1]["box"][1] + 40 if body else 0)
    return [title(lang, "map"), *body, button(lang, "go", y=foot)]


if __name__ == "__main__":
    name, lang, count = sys.argv[1:4]
    print(json.dumps(globals()[name](lang, int(count)), ensure_ascii=False))
''',
    "README.md": "화면: shop, bag, mail, rank, diary, map. 언어: ko, en. 개수: 0에서 30까지.\n",
}


def build(folder):
    old, new = settings()
    for name, before, after in (("orders", {"orders.py": ORDERS_OLD, "test_orders.py": ORDERS_TEST.split("    def test_total")[0]},
                                 {"orders.py": ORDERS_NEW, "test_orders.py": ORDERS_TEST}),
                                ("settings", old, new), ("cards", CARDS, {}), ("panels", PANELS, {})):
        root = Path(folder) / name
        for files in (before, after):
            for file, text in files.items():
                (root / file).parent.mkdir(parents=True, exist_ok=True)
                (root / file).write_text(text, encoding="utf-8", newline="\n")
            if files is before:
                (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
                for args in (["init", "-q"], ["config", "user.name", "trial"], ["config", "user.email", "trial@example.com"],
                             ["config", "core.autocrlf", "false"], ["add", "-A"], ["commit", "-qm", "start"]):
                    subprocess.run(["git", "-C", root, *args], check=True)


def grade_cards(root):
    done = subprocess.run([sys.executable, "-B", "layout.py"], cwd=root, capture_output=True, text=True, check=True)
    result = {}
    for view in json.loads(done.stdout):
        a, b = (i["box"] for i in view["items"][:2])
        axis = 0 if a[1] == b[1] else 1
        result[view["view"]] = round(b[axis] - a[axis] - a[axis + 2], 2)
    return {"right": sum(v == (12 if k == "print" else 16) for k, v in result.items()), "of": len(result), "gaps": result}


if __name__ == "__main__":
    if sys.argv[1] == "--grade":
        print(json.dumps(grade_cards(sys.argv[3])))
    else:
        build(sys.argv[1])
