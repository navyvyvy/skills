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

Before changing a shared rule, find every place that follows it, including copies written in other words, units or languages. Change those, keep the stated exceptions, and use an existing version instead of adding another.

**When a shared value sets sizes, gaps or numbers, move it and see what stays behind.** This changes the value to an odd one in a copy, records the result twice and lists every number that did not follow. It finds copies that a text search misses, such as `8 + 2`.

`python scripts/nudge.py --root PROJECT --file theme.py --old "GAP = 10" --new "GAP = 17" --value 10 -- command that prints JSON`

See [how to record a result](references/guide.md#move-a-shared-value).

Easy to miss, even in careful work:

- **Values worked out from the rule.** "The day before" and "one week after" move with it.
- **An exception that is written down but that nothing reads.** It is not in force. Report it before the change reaches those cases.
- **Replacing or removing the old version.** First list what only the old one holds, everything that points to it and how to bring it back. Move the first, update the second, and make a copy if there is no version history.

For a folder of CSV exports run `python scripts/check_change.py --summary --folder DIR`. See [formats and deeper checks](references/guide.md) and [examples](references/decisions.md).
