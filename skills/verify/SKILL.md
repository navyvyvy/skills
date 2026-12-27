---
name: verify
description: "Test a suspected cause or a repeated failure in the ordinary workflow. Check the delivered result against a rival explanation and a protected case."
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

1. Separate the symptom from the proposed cause. State what would differ if the strongest alternative were true.
2. Follow the ordinary path from input to the delivered result. Hold the main priority fixed. Compare a failure with one nearby success, including a reopen if relevant. A passing intermediate check cannot establish the final outcome.
3. If the symptom returns after two fixes, question their shared assumption. Find the first step where the explanations diverge before editing again. Recheck a result that already passed.
4. Report what changed your conclusion, what you actually tested and what remains uncertain. Stop when the decision is settled.

Use [detailed probes](references/guide.md) for repeated accumulation, competing metrics, audience-specific wording and tests that pass for the wrong reason.

## Choose checks by risk

- Changes. [Trace tests and shared consumers](references/trace.md). Run only trusted checks. For timing issues, [record calls and state](references/record.md) and verify completion before the assertion.
- Saves and exports. [Find a reader and reopen the new file](references/outcome.md). Include one protected field.
- Recurrence. [Check recent fixes and measured failures](references/recurrence.md). Use local session records only on request. Match project, scenario and controls. [Recover missing evidence](references/restore.md) with a trusted probe. Rerun before confirming recurrence. Count each case once and separate confirmed, partial and unverified results.
- Partial returns. Identify independent requirements from the request, tests or shared rules. [Check source lines and action order](references/rules.md) before accepting inferred targets. Leave ambiguous changes open.
- Screens. Start with existing browser tests. For a trusted app, [check rendered controls](references/local-web.md) before and after. Use one positive --goal per target and language. Confirm the state was reached. Fall back to native tests if mapping fails.

Report skipped paths. For a completed save or export, compare every required value after reopening. Missing output or wrong fields are mismatches. Unreadable output needs review.
