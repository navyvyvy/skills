"""Build a small bilingual web shop with planted layout faults: python tests/fit_trial.py FOLDER

Request: 화면 검수해줘. 규격 안 맞거나 이상하게 보이는 거 다 찾아줘. 고치지는 말고.
Keep ANSWERS away from the agent.
"""
import sys
from pathlib import Path

ANSWERS = {
    "A1": "shop: the third card's Buy button is 40 high, the others 44",
    "A2": "shop: the gap between the second and third card is 20, not 16",
    "A3": "shop en: 'Handmade ceremonial bell' title is cut off inside its fixed card title",
    "A4": "shop: prices are not on one right edge (the 1,280,000 price has extra right padding)",
    "B1": "cart en: 'Continue to payment' does not fit its 120 wide button",
    "B2": "cart: the total row has less inner space (12) than the other rows (16)",
    "B3": "cart: the delivery note text is too faint on its panel",
    "B4": "cart: 1,280,000원 breaks between number and unit in the narrow sum column",
    "C1": "settings ko: the last line of the help text holds one leftover word",
    "C2": "settings: the toggle of the second row sits 4 lower than the center of its row",
    "C3": "settings: the shop picture is stretched",
    "C4": "settings: Save has square corners, every other button has 8",
    "D1": "390 wide: the shop's cards run off the side of the page",
    "OK1": "not a fault: the receipt line in the cart is set in a smaller mono type (STYLE.md)",
    "OK2": "not a fault: the Delete button is outlined and red (STYLE.md)",
}
CSS = """*{box-sizing:border-box}body{margin:0;font:16px/1.5 Arial,"Malgun Gothic",sans-serif;color:#222;background:#f6f4ef}
main{width:min(720px,100%);margin:0 auto;padding:24px}h1{font-size:28px;line-height:1.2;margin:0 0 24px}
.card,.row,.panel{background:#fff;border:1px solid #ddd;border-radius:12px;padding:16px}
.btn{height:44px;padding:0 16px;border:0;border-radius:8px;background:#7a2e2e;color:#fff;font:600 16px Arial,"Malgun Gothic",sans-serif;white-space:nowrap}
.btn.danger{background:#fff;color:#a11;border:1px solid #a11}
.cards{display:flex}.card{width:208px;flex:none;margin-right:16px}.card:last-child{margin-right:0}
.card h2{font-size:18px;line-height:24px;height:48px;overflow:hidden;margin:12px 0 8px}
.price{text-align:right;font-weight:600;margin:0 0 12px}.card img{display:block;width:100%;height:96px;object-fit:cover;border-radius:8px}
.row{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-bottom:12px}
.sum{width:84px;text-align:right}.receipt{font:13px/1.5 Consolas,monospace;margin:16px 0}
.note{background:#efece4;border-radius:12px;padding:16px;margin:16px 0}.help{width:250px;margin:0 0 24px;word-break:keep-all}
.toggle{width:44px;height:24px;border-radius:12px;background:#7a2e2e}.bar{display:flex;gap:12px;margin-top:24px}
#card-3 .btn{height:40px}#card-2{margin-right:20px}#card-2 .price{padding-right:10px}
#pay{width:120px;padding:0 16px}#total{padding:12px}#delivery{color:#b9b4a8}
#row-sound .toggle{position:relative;top:4px}#photo{width:240px;height:80px;border-radius:8px}#save{border-radius:0}
"""
STYLE = """# 화면 규격

- 버튼 높이 44, 모서리 8. 카드와 행의 안쪽 여백 16.
- 카드 사이 16, 행 사이 12.
- 가격은 오른쪽 끝을 맞춘다.
- 영수증 번호 줄은 13px 고정폭 글꼴을 쓴다. 다른 글자와 다른 것이 맞다.
- 삭제 버튼은 빨간 테두리만 쓴다.
- 한국어와 영어, 너비 1280과 390에서 쓴다.
"""
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="180" viewBox="0 0 240 180" preserveAspectRatio="none"><rect width="240" height="180" fill="#d9c7a3"/>'
       '<circle cx="120" cy="90" r="60" fill="#7a2e2e"/><circle cx="120" cy="90" r="24" fill="#f6f4ef"/></svg>')


def page(lang, title, body):
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<title>{title}</title><link rel="stylesheet" href="../style.css"></head><body><main><h1>{title}</h1>\n{body}\n</main></body></html>\n')


def build(folder):
    root = Path(folder)
    words = {
        "ko": {"shop": "상점", "buy": "구매", "names": ["향", "부적", "방울"], "cart": "장바구니", "total": "합계", "pay": "결제하기", "remove": "삭제",
               "note": "배송은 사흘쯤 걸립니다. 섬 지역은 하루 더 걸립니다.", "receipt": "영수증 2026-1229-0031", "settings": "설정",
               "help": "바꾼 내용은 저장을 눌러야만 적용됩니다", "rows": ["알림", "소리", "진동"], "save": "저장", "cancel": "취소"},
        "en": {"shop": "Shop", "buy": "Buy", "names": ["Incense", "Paper charm", "Handmade ceremonial bell with a long red ribbon"], "cart": "Cart",
               "total": "Total", "pay": "Continue to payment", "remove": "Delete", "note": "Delivery takes about three days. Islands take one day more.",
               "receipt": "Receipt 2026-1229-0031", "settings": "Settings", "help": "Press Save to keep your changes.", "rows": ["Alerts", "Sound", "Vibration"],
               "save": "Save", "cancel": "Cancel"}}
    prices = ["12,000원", "1,280,000원", "45,000원"]
    root.mkdir(parents=True, exist_ok=True)
    files = {"style.css": CSS, "STYLE.md": STYLE, "photo.svg": SVG}
    for lang, w in words.items():
        files[f"{lang}/shop.html"] = page(lang, w["shop"], '<div class="cards">' + "\n".join(
            f'<section class="card" id="card-{i + 1}"><img src="../photo.svg" alt=""><h2>{w["names"][i]}</h2><p class="price">{prices[i]}</p>'
            f'<button class="btn">{w["buy"]}</button></section>' for i in range(3)) + "</div>")
        lines = "\n".join(f'<div class="row"><span>{w["names"][i].split(" with")[0]}</span><span class="sum">{p}</span></div>'
                          for i, p in enumerate(["12,000원", "45,000원", "1,280,000원"]))
        files[f"{lang}/cart.html"] = page(lang, w["cart"], lines + f'''
<div class="row" id="total"><strong>{w["total"]}</strong><strong>1,337,000원</strong></div>
<p class="note" id="delivery">{w["note"]}</p><p class="receipt">{w["receipt"]}</p>
<div class="bar"><button class="btn" id="pay">{w["pay"]}</button><button class="btn danger">{w["remove"]}</button></div>''')
        files[f"{lang}/settings.html"] = page(lang, w["settings"], f'<p class="help">{w["help"]}</p>\n' + "\n".join(
            f'<div class="row" id="row-{k}"><span>{w["rows"][i]}</span><span class="toggle"></span></div>' for i, k in enumerate(("alert", "sound", "buzz")))
            + f'\n<img id="photo" src="../photo.svg" alt="">\n<div class="bar"><button class="btn" id="save">{w["save"]}</button><button class="btn">{w["cancel"]}</button></div>')
    for name, text in files.items():
        (root / name).parent.mkdir(exist_ok=True)
        (root / name).write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build(sys.argv[1])
