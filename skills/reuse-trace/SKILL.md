---
name: reuse-trace
description: "Trace which consumers should follow a shared rule and which must stay independent. Use when consolidating duplicated behavior or changing a shared default, formula, design style or template across outputs, especially when copies, overrides or historical versions can drift."
---

# Trace the effect of one shared change

<!-- shared-principles:start -->
Apply these once per task, even when several skills are active.

- For substantial work, briefly explain the intended result in the user's language. Skip repeated introductions and respect exact output formats.
- Check the assumption that could change the decision. Reproduce reported problems when possible. Revise your own explanation when evidence changes.
- Choose the simplest complete approach. Look for existing rules or helpers by role and check a real use before duplicating them.
- Stay within the requested scope. Preserve unrelated edits, data formats and approved exceptions. Verify ownership before removing shared data. A review permits no edits, and an edit grants no release permission.
- When changing something, test the intended result and a neighboring case that should stay intact. Follow the ordinary workflow, including reopening where relevant. Distinguish observed outcomes from untested expectations.
<!-- shared-principles:end -->

Start with one concrete decision. If the only work is calling a known component with a confirmed contract, use it directly. Skip the audit for a routine edit with no shared dependency.

## Decide what should move

Identify the approved rule, its owner, the trigger for a change and when each output must reflect it. A useful question is “If only this rule changes tomorrow, which results should change with it?” Check whether an output follows the latest value, refreshes at a defined event, preserves a past decision, or follows a separate policy. Mark unresolved ownership explicitly. Distinguish the decision record from the editable value that implements it. A temporary probe does not amend the approved rule. A source that happens to be linked today may be wrong.

## Trace actual propagation in both directions

- Follow the definition outward through real references, inheritance, overrides, caches, exports and downstream readers. Inspect one concrete execution or rendering path when available.
- Start again from the intended result. Look for the same decision expressed with different terms, constants, operands, conversions, labels or manual formatting. Inspect missing-input and offline branches. A reference search cannot find a copy that never calls the owner.
- Identify the last step that can replace or freeze the result. A correct source and a stale delivered file can coexist. Distinguish a live link from a build or refresh step. State what you could not inspect.

For difficult cases see [Decision examples](references/decisions.md). Use only the relevant section.

## Resolve the mismatch

| Expected behavior | Observed behavior | Smallest useful change |
| --- | --- | --- |
| Follow the owner | Locally copied, shadowed or missing | Reuse the owner or remove just the conflicting override. Preserve intentional local differences. |
| Refresh at an event | Old materialized output | Fix the generation or distribution step and verify the delivered version. |
| Stay independent or fixed | Live dependency | Separate policy ownership or retain the value at the correct event. Recover past values from dated evidence before freezing anything. |
| Already correct | Same result for the right reason | Keep the current path. |
| Unclear | Any | Name the missing fact and give conditional options. Avoid speculative merging. |

If several copies must change together but there is no owner, choose the narrowest shared rule supported by evidence. Extend an existing owner only when prior callers retain their contract. Keep presentation, policy and stored history separate when they evolve independently. Avoid cross-system coupling just to eliminate a repeated literal.

## Test the decision

On an isolated copy when permitted, vary only the source so that old and new behavior diverge. Choose an input that exposes a boundary or fallback. Observe a follower and a protected neighbor at the correct time, through the final output. Include a refresh or reopen if it matters. If execution is unavailable or outside scope, give the exact probe and label it unrun.

Report only useful differences. Tie each to a location or supplied identifier, expected behavior, actual dependency, proposed action and evidence. Mention unknown paths and protected exceptions. Never imply full coverage from a sample.

## Optional check for recorded observations

For a table of measured values, use [the CSV example](references/sample.csv) and run `python scripts/check_change.py observations.csv` from this skill directory. Use the exact header, unique identifiers and UTF-8. Record approved expectations separately from observed values. Compare like units and equivalent states. Fields are exact strings. Empty cells mean unknown, so encode a real empty value with an agreed explicit token. The script reads local CSV only. It does not discover consumers or capture outputs.

Exit 0 means all supplied rows matched. Exit 1 means missing evidence or a mismatch. Exit 2 means invalid input or a read error. A baseline discrepancy may predate the change. Treat findings as evidence about values only. Do not infer the dependency or coverage from a match.
