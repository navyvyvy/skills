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

1. State the claim in one sentence and what you would see if it were false. If nothing could show it false, narrow it until something can.
2. Name the strongest rival explanation. Find one observation where the two predict different results and check that first. Prefer the cheapest check that could change the decision.
3. Look at the thing the person will actually receive or use, opened fresh. A draft, a summary, a success message or your own earlier answer is not evidence.
4. Compare the failing case with the nearest case that works, and check one neighbor that must not change.
5. After two failed fixes, stop patching. Write down the assumption both fixes shared and test that.
6. Report what you observed, what you inferred and what is still open. Name any check you did not run. Stop once the decision is settled.

For a quick factual answer, check the source and skip the rest. See [checks by kind of work](references/everyday.md) for documents, numbers, plans, designs and conversations.

## Saves and exports

Agree on the requested values and one protected field before producing the file. Reopen the new file and compare every required value. Missing output or wrong fields are mismatches. Unreadable output needs review.

## Code and local web apps

Most checks need no script. When a project has tests, history or a local page to measure, pick one tool from [code tools](references/code.md).
