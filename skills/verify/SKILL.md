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

For changed code, [trace direct tests, shared dependencies and consumers](references/trace.md). Inspect each relevant use and run only trusted checks. When order or timing matters, [record calls and observed state](references/record.md) in a trusted copy. Check whether the awaited operation completed before the relevant assertion. For a save or export, [reopen the fresh output](references/outcome.md) and check the requested result plus a protected field. Report skipped paths and distinguish a passing command from demonstrated coverage.

For repeat reports, follow [project history and regression checks](references/recurrence.md). If measurements are missing, [recover them from a reviewed fix](references/restore.md) with a trusted probe. Check recent changes and previously measured failures first. Use local session records only on request. Match the project, scenario and controls. Rerun a relevant check on the current result, and distinguish a repeated report, a reversed edit and an observed recurrence. Report confirmed cases, partial matches and unverified cases separately. Count each case once. Before classifying a partial return, identify independent requirements in the request, tests or shared rules. When exact targets are missing, [infer them from reviewed assertions or constants](references/rules.md) and check the cited source lines. If a value depends on the stage, match the [recorded actions](references/rules.md#match-an-action-sequence) before comparing it. Keep ambiguous changes under review.

1. Separate the symptom from the proposed cause. State what would differ if the strongest alternative were true.
2. Follow the ordinary path from input to the delivered result. Hold the main priority fixed. Compare a failure with one nearby success, including a reopen if relevant. A passing intermediate check cannot establish the final outcome.
3. If the symptom returns after two fixes, question their shared assumption. Find the first step where the explanations diverge before editing again. Recheck a result that already passed.
4. Report what changed your conclusion, what you actually tested and what remains uncertain. Stop when the decision is settled.

Use [detailed probes](references/guide.md) for repeated accumulation, competing metrics, audience-specific wording and tests that pass for the wrong reason.

For a trusted local web app, check existing browser tests and the controls that lead to the reported state. The optional [local workflow checker](references/local-web.md) can discover supported language switches, dialogs and tabs, then compare their rendered controls before and after a change. Confirm each requested state was reached. Keep missing steps and unsupported environments open.

For a specific screen, use --goal with a short positive phrase that names the control and requested language. Preserve the user's scope. Run separate checks for independent targets. If a request cannot be mapped confidently, report the missing path and use the project's native test. Omit --goal to retain broad discovery.
