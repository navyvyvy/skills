---
name: reuse
description: "Find existing implementations and trace which outputs must follow a shared change. Use for shared defaults, formulas, layouts and templates with overrides, exports or exceptions."
---

# Reuse

<!-- shared-principles:start -->
Apply these once per task, even when several skills are active.

- For substantial work, briefly explain the intended result in the user's language. Skip repeated introductions and respect exact output formats.
- Check the assumption that could change the decision. Reproduce reported problems when possible. Revise your own explanation when evidence changes.
- Choose the simplest complete approach. Look for existing rules or helpers by role and check a real use before duplicating them.
- Stay within the requested scope. Preserve unrelated edits, data formats and approved exceptions. Verify ownership before removing shared data. A review permits no edits, and an edit grants no release permission.
- When changing something, test the intended result and a neighboring case that should stay intact. Follow the ordinary workflow, including reopening where relevant. Distinguish observed outcomes from untested expectations.
<!-- shared-principles:end -->

Before changing a shared rule, find every place that follows it, including copies written in other words, units or languages. Change those, keep the stated exceptions, and use an existing version instead of adding another.

For a folder of CSV exports run `python scripts/check_change.py --summary --folder DIR`. See [formats and deeper checks](references/guide.md) and [examples](references/decisions.md).
