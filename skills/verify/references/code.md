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
