"""Check layout findings with synthetic screens. No browser required."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/layout-check/scripts/check_layout.py"


def run(folder, views, standard=None):
    (folder / "v.json").write_text(json.dumps(views), encoding="utf-8")
    args = [sys.executable, "-B", SCRIPT, "v.json"]
    if standard is not None:
        (folder / "s.json").write_text(json.dumps(standard), encoding="utf-8")
        args += ["--standard", "s.json"]
    proc = subprocess.run(args, cwd=folder, capture_output=True, text=True, encoding="utf-8")
    return proc.returncode, json.loads(proc.stdout) if proc.returncode != 2 else proc.stderr


def button(index, **extra):
    left = 20 + index * 110
    return {"id": f"버튼{index}", "role": "button", "group": "footer", "box": [left, 640, 100, 48],
            "text": [left + 20, 652, 60, 24], "font": 20, "base_font": 20, "pad": [20, 12, 20, 12],
            "source": "확인", "lines": ["확인"], **extra}


def main(folder):
    clean = [{"view": name, "bounds": [0, 0, 1280, 720], "items": [button(i) for i in range(4)]}
             for name in ("상점/ko", "shop/en")]
    code, report = run(folder, clean)
    assert (code, report["parts"], report["findings"]) == (0, 8, []), report

    def expect(problem, change, part=None, standard=None, level="defect"):
        views = copy.deepcopy(clean)
        change(views[0]["items"])
        code, report = run(folder, views, standard)
        found = [f for f in report["findings"] if f["problem"] == problem]
        assert code == 1 and found and all(f["level"] == level for f in found), (problem, report)
        if part:
            assert {f["part"] for f in found} == {part}, (problem, report)
        return report["findings"]

    def put(index, **values):
        return lambda items: items[index].update(values)

    expect("size", put(1, box=[130, 640, 100, 44]), "버튼1")
    expect("size", put(1, font=19, base_font=19), "버튼1")
    expect("padding", put(2, pad=[14, 12, 20, 12]), "버튼2")
    expect("gap", put(3, box=[356, 640, 100, 48], text=[376, 652, 60, 24]), "버튼2 to 버튼3")
    expect("alignment", put(3, box=[350, 646, 100, 48], text=[370, 658, 60, 24]), "footer")
    expect("overlap", put(1, box=[100, 640, 130, 48]), "버튼0")
    expect("off-screen", put(3, box=[1200, 640, 100, 48], text=[1220, 652, 60, 24]), "버튼3")
    expect("overflow", put(0, text=[40, 652, 90, 24]), "버튼0")
    expect("overflow", put(0, clip=[20, 640, 50, 48]), "버튼0")
    expect("shrunk text", put(0, font=16), "버튼0")

    def text(source, *lines):
        return put(0, source=source, lines=list(lines))

    assert "안녕하 | 세요" in str(expect("broken word", text("안녕하세요 손님", "안녕하", "세요 손님"), "버튼0"))
    expect("overflow", text("오늘은 문을 닫습니다", "오늘은", "문을…"), "버튼0")
    expect("overflow", text("오늘은 문을 닫습니다", "오늘은", "문을"), "버튼0")
    expect("split unit", text("Recover 10 HP now", "Recover 10", "HP now"), "버튼0", level="look")
    expect("split unit", text("앞으로 3 시간은 쉽니다", "앞으로 3", "시간은 쉽니다"), "버튼0", level="look")
    expect("lone word", text("오늘은 손님이 많이 옵니다", "오늘은 손님이 많이", "옵니다"), "버튼0", level="look")
    for source, lines in [("오늘은 손님이 많이 옵니다", ["오늘은 손님이", "많이 옵니다"]),
                          ("今日は店を開ける", ["今日は店", "を開ける"]),
                          ("well-known place here", ["well-", "known place here"]),
                          ("room 10 minutes away", ["room 10", "minutes away"]),
                          ("손님 3 일하는 중", ["손님 3", "일하는 중"])]:
        views = copy.deepcopy(clean)
        for view in views:
            for item in view["items"]:
                item.update(source=source, lines=lines)
        assert run(folder, views)[0] == 0, (source, run(folder, views))

    standard = {"roles": {"button": {"height": 48, "font": 20, "pad": [20, 12, 20, 12]}}, "gaps": {"footer": 10}}
    assert run(folder, clean, standard)[0] == 0
    uniform = copy.deepcopy(standard)
    uniform["roles"]["button"]["height"] = 52
    uniform["gaps"]["footer"] = 14
    uniform["roles"]["title"] = {"height": 30}
    code, report = run(folder, clean, uniform)
    assert code == 1 and {f["problem"] for f in report["findings"]} == {"size", "gap"}, report
    assert report["unused_standard"] == ["title"], report

    # A gap one unit off is caught by default and accepted when the project allows it.
    near = copy.deepcopy(clean)
    near[0]["items"][3].update(box=[351, 640, 100, 48], text=[371, 652, 60, 24])
    assert {f["problem"] for f in run(folder, near)[1]["findings"]} == {"gap"}
    assert run(folder, near, {"tolerance": 1})[0] == 0

    shrunk = copy.deepcopy(clean)
    shrunk[0]["items"][0]["font"] = 17
    assert run(folder, shrunk, {"roles": {"button": {"font": 20, "min_font": 16}}})[0] == 0
    code, report = run(folder, shrunk, {"roles": {"button": {"font": 20, "min_font": 18}}})
    assert code == 1 and "shrunk text" in {f["problem"] for f in report["findings"]}, report

    split = copy.deepcopy(clean)
    for index, view in enumerate(split):
        for item in view["items"]:
            item["box"][3] = 48 + index * 6
    assert "no shared value" in str(run(folder, split)[1])

    repeated = copy.deepcopy(clean[:1])
    second = copy.deepcopy(repeated[0]["items"])
    for index, item in enumerate(second):
        item.update(id=f"other{index}", group="footer#2", box=[20 + index * 116, 500, 100, 48],
                    text=[40 + index * 116, 512, 60, 24])
    repeated[0]["items"] += second
    code, report = run(folder, repeated)
    assert code == 1 and {f["problem"] for f in report["findings"]} == {"gap"}, report

    for bad in ([], [{"view": "a", "items": []}], [clean[0], clean[0]],
                [{"view": "a", "items": [{"id": "x", "role": "y", "box": [1, 2, 3]}]}]):
        assert run(folder, bad)[0] == 2, bad
    assert run(folder, clean, {"roles": {"button": {"hieght": 1}}})[0] == 2
    print("Layout checks passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        main(Path(directory))
