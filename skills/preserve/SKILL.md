---
name: preserve
description: "Keep approved decisions intact across revisions and handoffs. Use when revising work with earlier approvals, rolling back a change, or checking whether a past fix or exception was lost."
---

# Preserve

<!-- shared-principles:start -->
Apply these once per task, even when several skills are active.

- For substantial work, briefly explain the intended result in the user's language. Skip repeated introductions and respect exact output formats.
- Check the assumption that could change the decision. Reproduce reported problems when possible. Revise your own explanation when evidence changes.
- Choose the simplest complete approach. Look for existing rules or helpers by role and check a real use before duplicating them.
- Stay within the requested scope. Preserve unrelated edits, data formats and approved exceptions. Verify ownership before removing shared data. A review permits no edits, and an edit grants no release permission.
- When changing something, test the intended result and a neighboring case that should stay intact. Follow the ordinary workflow, including reopening where relevant. Distinguish observed outcomes from untested expectations.
<!-- shared-principles:end -->

1. Start with the latest request and its permissions. Separate approvals, proposals and rejected choices by property, audience and time. A shipped draft alone does not prove approval.
2. Resolve conflicts only where scopes overlap. When an override expires, use the current surviving rule. Keep explicit selections distinct from inherited defaults. Ask only about decisions that block safe work, and recommend one answer.
3. Apply authorized changes to the latest base. Verify both the requested change and a protected neighbor in the final output. Preserve accurate history.
4. For existing JSON snapshots run `python scripts/check_revision.py before.json current.json approved.json`. On retries add `--previous attempt.json` with the same original baseline and approvals. Report new regressions separately from resolved findings. Never infer approval from the result.

See [worked cases](references/cases.md) and [decision guidance](references/guide.md). Skip file creation for ordinary prose reviews.
