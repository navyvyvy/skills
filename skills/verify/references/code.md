# Code tools

Use one of these only when a reading or an ordinary test run cannot settle the question. They run project code with your permissions, so work in a trusted, disposable copy. Follow the setup section of the linked guide before running a script.

| Question | Guide | Needs |
| --- | --- | --- |
| Which tests and consumers does this change touch? | [trace](trace.md) | Python. TypeScript compiler for JS and TS |
| Did a fixed problem come back? | [recurrence](recurrence.md) | Python, Git |
| What did it measure before and after the old fix? | [restore](restore.md) | Python, Git, a small probe |
| Which exact values do existing tests require? | [rules](rules.md) | Python. TypeScript compiler for JS and TS |
| Which calls and state changes did a test reach? | [record](record.md) | Node.js 24 and TypeScript, or a Lua runner |
| Does the new saved file hold the requested values? | [outcome](outcome.md) | Same as record, plus a trusted reader |
| Do dialogs, tabs and language switches still render? | [local web](local-web.md) | Node.js, Playwright, Chromium |

Use session records only on request. Separate partial returns from unverified cases. If execution or freshness is uncertain, stop for review. If a tool does not support the project, run the project's own tests or check by hand and say which one you did.

For software behavior without a script, see [detailed guidance](guide.md).

## Prove that a check can fail

~~~sh
python scripts/undo_check.py --root PROJECT --base HEAD -- python -m pytest -q tests/test_shop.py
~~~

It compares the working tree with `--base`, puts back one changed block at a time in a temporary copy and runs the command. `noticed` means the check failed, `missed` means it still passed and `not tested` means it ran out of time. Read `last_line`: a failure for another reason, such as a syntax error, proves nothing about the behavior.

- Choose the narrowest check that covers the change, because it runs once per block. `--max` stops at 20 blocks unless you raise it.
- Changed tests and Markdown files are left alone. Add others with `--skip PATTERN`.
- Files that Git ignores are not copied. Name the ones the check needs with `--include`, such as `node_modules`.
- The check must not write outside its folder or reach a live service.
- For a fix that is already committed, give the commit before it as `--base`. The project needs at least one commit.

Exit 0 means every block was noticed, 1 means some were not and 2 means it could not run.
