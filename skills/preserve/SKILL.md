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

Apply the latest request, and keep what was approved unless that approval was replaced or has expired. A draft, a proposal or a shipped file is not an approval. When the record does not give a value, ask or mark it instead of guessing.

For JSON snapshots run `python scripts/check_revision.py before.json current.json approved.json`. See [worked cases](references/cases.md) and [decision guidance](references/guide.md).
