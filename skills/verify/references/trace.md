# Which checks exercise a change?

Run from the Verify skill folder. Start with the Git working tree or repeat --path for a specific existing repository-relative path. In a clean checkout or an uncommitted project, select the relevant files explicitly.

~~~sh
python -B scripts/trace.py ROOT --typescript /trusted/typescript/lib/typescript.js
python -B scripts/trace.py ROOT --path app/menu.lua
~~~

Review three lists for every changed file.

- test identifies test-like paths that reference the file. A helper in a test directory may need a separate harness.
- dependency lists the files the changed file references. Check the named uses and other consumers before treating a dependency as a shared rule. An import alone cannot establish which values must stay fixed.
- consumer identifies production references, including HTML navigation. Inspect the reported line in the referring file and the first lexical use of each binding. Confirm the relevant branch runs in the real workflow.

The scanner reads repository files without importing application modules. Lua supports simple local require bindings. HTML covers local scripts, stylesheets and anchors. For JS and TS, supply a trusted absolute TypeScript compiler file and Node.js. The parser runs as code, so choose it independently from the checkout. It handles relative imports, simple require bindings and literal readFileSync calls using new URL with import.meta.url. A plain JSON tsconfig with rootDir and outDir lets a built JS import point back to the corresponding TS source. Check the build is current.

Names may be shadowed. Dynamic dispatch, indirect references, aliases, inline scripts, CSS selectors, generated paths and alternate build configuration can escape detection. Check skipped files. The scanner limits a run to 24 targets, 3,500 source files, 2 MB per source and 32 MB total. Missing or deleted paths may require explicit selection of surviving callers.

## Compare exact targets

Supply a separate reviewed fixed tree with the same paths, and three compatible [observation objects](rules.md). The scanner selects reference files from the changed file, its dependencies and linked tests. Use one target per comparison. Conflicting observations from different stages require a narrower test scope. Check the file and line behind each result.

~~~sh
python -B scripts/trace.py ROOT --path app/menu.lua --reference FIXED_ROOT --captures bad.json fixed.json now.json
~~~

## Run reviewed tests

Review the scan and the actual code first. Only run trusted code in a disposable checkout with the right dependencies and current build. These commands run with host permissions. They provide no sandbox. Omit the runner when trust, safe execution or setup is uncertain.

~~~sh
python -B scripts/trace.py ROOT --path src/menu.ts --typescript /trusted/typescript/lib/typescript.js --trusted-runner node
python -B scripts/trace.py ROOT --path app/menu.lua --trusted-runner /trusted/run_test.py
~~~

The node option runs each discovered JS test file directly. For another harness supply an external reviewed Python adapter. It receives an absolute test path and runs from the repository root. Return 77 to mark an unsupported harness. Each test has a 60 second timeout. The helper refuses more than 24 test paths and never installs packages. Output contains exit codes. Recheck failures individually to distinguish setup problems from assertion failures.

Exit 1 means a process failed or a rule was violated. Exit 2 means review, including successful process exits. A zero exit from a test does not establish coverage. Compare a controlled failure in a separate copy and verify the delivered behavior before closing the task.
