---
name: fresh-eyes
description: "Review a first encounter with an interface, document or handoff. Use when checking whether a newcomer can predict what an action does, or when reviewing screen text, onboarding, tutorials and instructions."
---

# Fresh Eyes

<!-- shared-principles:start -->
Apply these once per task, even when several skills are active.

- For substantial work, briefly explain the intended result in the user's language. Skip repeated introductions and respect exact output formats.
- Check the assumption that could change the decision. Reproduce reported problems when possible. Revise your own explanation when evidence changes.
- Choose the simplest complete approach. Look for existing rules or helpers by role and check a real use before duplicating them.
- Stay within the requested scope. Preserve unrelated edits, data formats and approved exceptions. Verify ownership before removing shared data. A review permits no edits, and an edit grants no release permission.
- When changing something, test the intended result and a neighboring case that should stay intact. Follow the ordinary workflow, including reopening where relevant. Distinguish observed outcomes from untested expectations.
<!-- shared-principles:end -->

Read only what a newcomer can see at that moment, and find where they would expect something different from what happens, especially when it still looks like success. This is a reading, not proof of what real people do.

Easy to miss, even in careful work:

- **An accurate line that still leads to harm.** Do exactly what is written, with nothing added. What does the default do, and to whom?
- **Order.** A rule that comes after the action it governs arrives too late.
- **Undo, pause and cancel.** Check what they really bring back, and whether there is still time.
- **Success messages.** See whether they also appear when part of the work failed.

Give each of these its own finding, even when another finding is related.

For repeated text reviews run `python scripts/check_view.py rules.json views.json`. Use [capture examples](references/view.md), the [facilitator sheet](references/session.md) or [study guidance](references/guide.md) when needed.
