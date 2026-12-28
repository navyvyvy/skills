---
name: verify
description: "Check whether a claim, cause or result actually holds before relying on it, in documents, numbers, plans, designs or code. Use when an explanation is uncertain, a fix or revision did not work, a problem came back, or a finished result needs confirming."
---

# Verify

<!-- shared-principles:start -->
Apply these once per task, even when several skills are active.

- For substantial work, briefly explain the intended result in the user's language. Skip repeated introductions and respect exact output formats.
- Check the assumption that could change the decision. Reproduce reported problems when possible. Revise your own explanation when evidence changes.
- Choose the simplest complete approach. Look for existing rules or helpers by role and check a real use before duplicating them.
- Stay within the requested scope. Preserve unrelated edits, data formats and approved exceptions. Verify ownership before removing shared data. A review permits no edits, and an edit grants no release permission.
- When changing something, test the intended result and a neighboring case that should stay intact. Follow the ordinary workflow, including reopening where relevant. Distinguish observed outcomes from untested expectations.
<!-- shared-principles:end -->

Before relying on a claim, cause or result, find the one observation that would look different if it were wrong, and check that first in the result people actually receive. Say what you saw, what you inferred and what is still open.

Easy to miss, even in careful work:

- **A number improved sharply after you changed how it is measured.** List what is no longer counted and check some of it by hand.
- **The result is clean on the cases you tuned on.** Fix the setup first, then try cases you have not seen, with a few faults planted. Report what was caught, what was missed and the false alarms, from the first run.
- **Every option passes.** The test may be too easy to tell them apart. Say so instead of calling them equal.
- **"There is none."** Name where you looked. If you did not look, say that.

Most work needs no script. When a check is unclear or needs a tool, see [checks by kind of work](references/everyday.md), [code tools](references/code.md) or [checking a saved file](references/outcome.md).
