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

1. Find the rule by what it decides, in code, a formula, a template or a written policy. Inspect one place that really uses it. Reuse a confirmed version directly. When policies can change independently, share only their mechanics.
2. Ask what should change if this rule alone changes tomorrow. Trace outward from the source and back from a delivered result. Include missing input, empty states, overrides and exports. Identify one protected exception.
3. On an authorized copy, vary the source enough to expose a copied constant. Compare like units, edges and centers. Check a follower and a protected output at the right refresh point. Keep trial values out of the product.
4. Use existing evidence before asking for data. A short list of places with the expected and actual value is often enough. For a folder of CSV exports run `python scripts/check_change.py --summary --folder DIR`. For explicit paths use `--plan plan.csv observed.csv`. Inspect missing, unexpected and failing rows. Never derive the plan from the observed rows alone.

See [formats and deeper checks](references/guide.md) and [examples](references/decisions.md). Without measurements, state the exact unrun probe. A clean sample only covers the supplied rows.
