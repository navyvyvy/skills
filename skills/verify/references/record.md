# Record what a test actually reached

Use this optional recorder for a trusted test in a disposable copy. First review the [related tests](trace.md), their setup and dependencies. Run the ordinary test once without instrumentation. Compare the exit code and relevant outcomes after recording. Instrumentation changes timing. Do not use it for performance measurements.

## Record one test

~~~sh
python -B scripts/record.py ROOT --trusted-test tests/menu.test.mjs --typescript /trusted/typescript/lib/typescript.js --output run.json
python -B scripts/record.py ROOT --trusted-test tests/menu.lua --lua-runner /trusted/run_lua.py --output run.json
~~~

For JavaScript use Node.js 24 and a trusted compiler file. The loader transforms the entry module in memory. It observes simple standalone calls, direct awaited calls in variable declarations and scalar inputs to assert.equal or assert.strictEqual. It handles top-level code and ordinary test, it and describe callbacks. It leaves helper bodies alone. The recorder passes the observed argument through once. It does not reread getters.

For Lua provide a trusted executable or Python adapter that accepts an absolute temporary script path and runs from ROOT. The adapter must invoke the returned test function if the project requires that convention. It must propagate test failures. The recorder instruments a temporary copy of simple single-line calls and scalar equality assertions. Lua scheduling and asynchronous completion are outside its scope. A changed source path can affect tests that locate files relative to the script.

## Start from a change

~~~sh
python -B scripts/record.py ROOT --trusted-change src/menu.ts --typescript /trusted/typescript/lib/typescript.js --output suite.json
~~~

This executes up to twelve directly linked tests with host permissions. Review every candidate before opting in. No sandbox is provided. Supply both runners for mixed projects. The commands do not install packages, rebuild outputs or recreate framework environments. Test code can write files and contact services. Choose a new local output path. The report may include literal arguments and captured values. Keep sensitive material out of the test and do not publish raw logs.

## Read the result

- events are in observation order. changes compares successive supported reads of the same expression within a test. Values can change between readings without being observed.
- checkpoints contains object probes. Inspect each one and use the same stage across runs with the [action matcher](rules.md#match-an-action-sequence). Only use a sequence supported by the source and executed path. Dynamic arguments can break the recorded suffix. Do not treat a partial trace as a complete before and after pair.
- async_calls distinguishes an await that resumed normally, an interrupted await and unawaited native promises. A late_signal occurred after an assertion. no_settlement_signal means no signal arrived during observation. signal_before_return and signal_before_assertion still need review. A V8 signal alone cannot establish successful fulfillment or completed application effects. Verify the resulting state separately.
- Exit 0 means supported events were recorded, 1 means the test process failed, and 2 requests review. A timeout, unsupported harness, missing evidence, overlapping calls or unawaited promise needs investigation. Inspect incomplete calls even when the test process fails.

The recorder cannot see every nested callback, assigned promise, arbitrary thenable, timer, framework task, worker or detached operation. Synchronous return from an action such as close does not establish that background cleanup finished. Check an explicit completion signal and a relevant state assertion. Do not use a zero exit as proof of full coverage.
