# Measure positions

Use this when positions can be exported. It needs Python 3.10+. For pictures, slides or paper, compare by eye with the standard table.

If the project already has a layout check, run that first and use this only for what it misses.

~~~sh
python scripts/check_layout.py views.json
python scripts/check_layout.py views.json --standard standard.json
~~~

Run it from this skill's folder or give full paths. Without a standard it compares each role with the value most parts share, which shows differences but not which side is right.

## views.json

One entry per screen, language and size. Boxes are `[left, top, width, height]`. Only `id`, `role` and `box` are required.

~~~json
[{"view":"shop/en/1280x720","bounds":[0,0,1280,720],"items":[
  {"id":"buy","role":"button","group":"footer","box":[20,640,160,48],
   "text":[40,652,120,24],"font":20,"base_font":20,"pad":[20,12,20,12],
   "source":"Buy for 10 gold","lines":["Buy for 10 gold"]}]}]
~~~

- `group` names parts that sit in one row or column. Gaps, alignment and overlap are checked inside it. Reuse the name wherever the group has the same job. When one screen shows it several times, add a number, such as `card#1` and `card#2`. Their gaps are still compared together.
- `text` is the drawn text, `source` the full string and `lines` what each line shows.
- `font` is the size drawn and `base_font` the size intended. A smaller `font` means the text was shrunk to fit.
- `role` is the job a part does, not its size. A top bar button and a panel button can be two roles. Grouping by size hides real differences and invents false ones. A name and its value are two roles even when one function draws both.
- `layer` is a number or name for an open window. Text is compared only inside one layer, because a window covers what is behind it on purpose.
- `windows` on the screen entry lists open windows from back to front, such as `[{"layer":"phone","box":[800,100,400,500]}]`. The text each one covers is listed once as a `look`. A layer missing from this list is reported, because the text it covers was not checked.
- `expected` on the screen entry lists the ids it must show. Any that were not recorded are reported as `missing`.
- `screen` on the screen entry names the screen without its state, such as `shop/1280x720` for `shop/ko/empty` and `shop/en/full`. Parts with the same `id`, or the same `key` when ids differ, are compared across those states and reported as `moved`. Mark parts that must stay put with `"fixed":true` to get a `defect`. The others are a `look`, because text below a longer paragraph moves on purpose.
- `clip` is an area that cuts the part off, when there is one.

## standard.json

~~~json
{"tolerance":0.5,"roles":{"button":{"height":48,"font":20,"pad":[20,12,20,12]}},"gaps":{"footer":10}}
~~~

`tolerance` is 0.5 when left out. Lower it when the project requires exact values.

Role values can be `width`, `height`, `font`, `min_font`, `pad` and `text`. Use `"width":"same"` when parts must share a width, `"text":"center"` when a label sits in the center of its box and `"text":"right"` when numbers in a column share their right edge. List a group in `"centered"` when its parts must share one center line, not only a top edge. Set `min_font` only where the project allows automatic shrinking. Text at or above it is then accepted. Anything left out is compared among peers, except width, which often follows the text.

## Collect from a web page

`scripts/capture_web.js` defines `captureLayout(name)`. Load it in a trusted page with the browser console or an existing Playwright test, call it and save the returned object inside a list. Mark roles with `data-layout-role` and groups with `data-layout-group`. Otherwise the tag and first class are used, which can mix parts with different jobs. For states of one screen, pass `{screen: 'home/360', fixed: 'header, .footer button'}` as the second argument.

~~~js
await page.addScriptTag({path: 'scripts/capture_web.js'});
const view = await page.evaluate(() => captureLayout('home/ko/360'));
~~~

## Collect from a game or canvas

For LÖVE, `scripts/capture_love.lua` records every `print` and `printf` with its wrapped lines, including scale and offset. Add one `fit.box(...)` line in each shared draw function, so that its text is matched to a box. Text without a box is still checked for overlap and wrapping. The first lines of the file show how to use it. Text drawn through a `Text` object is not recorded.

Elsewhere, record boxes and lines where the shared draw functions already know them. Record what was drawn after any automatic shrinking, not what was requested. Do not add recording to a release build.

## Read the result

Each finding has the names used in the [report form](standard.md#report). Exit 0 means nothing was found in the supplied parts, 1 means findings and 2 means invalid input. `level` is `defect` or `look`. Check every `look` by eye.

Start with `summary`, which counts findings by role or group. Many findings in one line usually have one cause, often a wrong role in the input.

Compare every finding with the picture before reporting it. Drop what is covered on purpose, what the project allows and what a test placed there itself. If one cause explains many findings, fix the input and run again.

Before trusting a clean run, move one part or widen one text in a copy of the input and confirm that it is reported. The script cannot see parts you did not record, colors, readability or balance. Chinese and Japanese text can break between characters, so those breaks are not reported.
