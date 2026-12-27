# Check states reached through local interaction

Use this optional workflow when the reported issue appears after a language switch, tab selection or opening a dialog. First identify the requested state and a neighboring case that must still work. Prefer an existing project test if it covers them. Check the discovered step list against that scope.

## Inputs and boundaries

Use trusted, disposable copies of the local web app before and after the change. Keep the HTML, local assets and relevant test files together. Inspect the application and event handlers before running it. The browser executes application JavaScript and clicks controls. Never point it at untrusted code or a directory containing secrets. The name filters cannot prove a handler is safe.

The helper uses Node.js and a recent Playwright installation with Chromium. Make the project's Playwright package resolvable from the script. Set VERIFY_CHROME to a trusted local browser executable if needed. Python 3.10+ runs the comparison. Other uses of Verify need none of these tools.

From the skill folder, use new file names outside both snapshots.

~~~sh
node scripts/live.cjs --trusted-local BEFORE before.json
node scripts/live.cjs --trusted-local AFTER after.json
python -B scripts/live_check.py before.json after.json
~~~

Each directory defaults to index.html. A relative entry like ui/index.html can follow the output filename. The helper serves local assets in fresh browser contexts at 360 and 1280 CSS pixels wide. It restricts requests to local files, disables service workers and blocks form submissions. The controls do not provide a security sandbox. Keep captures private. They may contain local paths, selectors and visible text.

## Focus on a request

A broad run may open a dialog only after changing the language. If a problem is specific to one language, give the runner a short target using a visible label, stable control ID or the opener name from a test. Use the same goal for both captures. For a dialog labeled Preferences that starts in Korean and supports English, try

~~~sh
node scripts/live.cjs --trusted-local BEFORE before.json --goal "한영 Preferences 확인"
node scripts/live.cjs --trusted-local AFTER after.json --goal "한영 Preferences 확인"
python -B scripts/live_check.py before.json after.json
~~~

- Use English or 영어 for English, Korean or 한국어 for Korean, and 한영 or both languages for two locales. A language-only goal such as 영어 전환 확인 switches and returns. A control name alone uses the starting locale. A focused tab check returns to the previously active tab.
- Use a literal test opener plus guide or 설명 to include an information step when a matching assertion exists. Opening and closing the dialog alone skips this extra click. The runner never treats the goal as executable code.
- Review the initial step.scope, actual click list, locales and reported controls. The goal selects routes, not individual findings. All measured controls in a visited state are still compared.
- Matching uses labels and a limited set of Korean and English phrases. It can miss paraphrases and additional clauses. If a request includes exceptions, preserve them while selecting positive targets. Do not silently expand a rejected goal into a broad run. Treat missing, ambiguous and unsupported targets as review items.

## What is discovered

- Paired button[data-lang] controls with an observable document language. The runner switches away and back.
- Buttons with aria-controls and aria-haspopup="dialog" connected to native dialogs. A unique Close or Cancel button must be available in the dialog.
- A single active tab and related tab panels. The runner visits up to six alternatives and returns to the original selection.
- A small subset of literal Playwright tests in spec and test files. A named button click followed immediately by a named dialog visibility assertion can supply an opening step. A subsequent information button and literal text assertion can supply an inner checkpoint. The reader does not import or run test files. Complex selectors, helper functions and interpolated strings may be skipped.

No per-project sequence file is required. These patterns are deliberately narrow. A successful run establishes only that the recorded controls were reached. Compare each step.source, viewport, language and checkpoint with the original request. An unvisited requested state remains open. For custom widgets, extension APIs, remote data, authentication or unsupported flows, use the project's own runtime and report the uncovered condition.

## Interpret the comparison

Capture exits with 0 for recorded states and 2 for incomplete steps or errors. Comparison returns 0 for matched measurements, 1 for drift, 2 for review. Check review flags even if another checkpoint reports drift. A missing route, changed language, incomplete assets or ambiguous control needs review. An unexpected process error is inconclusive.

The checker compares padding, text range position, clipping, disappearing controls, sibling overlap and input movement outside a label. A padding difference of one CSS pixel is reported. Position and edge differences must exceed one pixel. Text range bounds are only an approximation to visible glyphs. Verify intentional changes and inspect the real screen before claiming visual acceptance. Restore the original inputs and repeat a control check.
