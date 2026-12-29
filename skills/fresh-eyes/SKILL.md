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
- Take the most likely reading of an unclear request, do the steps that can be undone, and say which reading you took. Ask first only when a step cannot be undone or the answer changes the goal. The project's own instructions and standing approvals win.
- Call something a defect only when the material shows it. If a file or tool is simply not in front of you, report that as unchecked.
- When changing something, test the intended result and a neighboring case that should stay intact. Follow the ordinary workflow, including reopening where relevant. Distinguish observed outcomes from untested expectations.

After you changed or checked something, end with a report the person can act on without opening the work. Put first what they must decide. Even a short report names each of these that applies:

- **Changed values and claims.** Give the old value, the new value and the reason for each one, including wording you replaced and files you touched beyond the request. "Corrected the figures" is not enough.
- **Choices between values.** When you merged or chose, name each person or item whose value was dropped, and the rule you used.
- **Side effects.** Name behavior that moved along with the change although nobody asked for it.
- **Exceptions.** Say whether something really applies them. A kept file or note that nothing reads protects nobody.
- **Guesses and gaps.** Say what you assumed, what you did not run, what you left out and which checks you wrote yourself.
- **Later.** List what expires, starts later or still needs an answer, with its date.
<!-- shared-principles:end -->

Read only what a newcomer can see at that moment, and find where they would expect something different from what happens, especially when it still looks like success. This is a reading, not proof of what real people do.

Easy to miss, even in careful work:

- **An accurate line that still leads to harm.** Do exactly what is written, with nothing added. What does the default do, and to whom?
- **Order.** A rule that comes after the action it governs arrives too late.
- **Undo, pause and cancel.** Check what they really bring back, and whether there is still time.
- **Success messages.** See whether they also appear when part of the work failed.

Give each of these its own finding, even when another finding is related.

For repeated text reviews run `python scripts/check_view.py rules.json views.json`. Use [capture examples](references/view.md), the [facilitator sheet](references/session.md) or [study guidance](references/guide.md) when needed.
