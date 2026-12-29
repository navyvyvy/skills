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

Apply the latest request, and keep what was approved unless that approval was replaced or has expired. A draft, a proposal or a shipped file is not an approval. When the record does not give a value, ask or mark it instead of guessing.

**Keep decisions where a later session can check them.** If the project has a `decisions.json`, run this before and after the work. If the person settles something that should stay, add it there when they agree to a file, or use the decision record the project already has.

`python scripts/decisions.py decisions.json PROJECT`

**After a rewrite, cleanup or redesign, list what disappeared.** This finds wording, buttons, shortcuts and functions the earlier version had and the project no longer has. Put back what nobody asked to remove, and name the rest in your report.

`python scripts/find_lost.py HEAD --root PROJECT`

See [both tools](references/tools.md).

Easy to miss, even in careful work:

- **"Leave it as it was" with no record of what it was.** The value in the file may come from an unapproved draft. Look in earlier versions. If it is not there, put it first in your report as undecided.
- **Shortening or rewriting.** Before you start, list the parts kept for a tested, legal or agreed reason. Check each one afterwards.
- **A narrower choice.** If the owner chose one of two places, the other stays untouched.
- **Approved for later.** List it with its date. Do not apply it early.

For JSON snapshots run `python scripts/check_revision.py before.json current.json approved.json`. See [worked cases](references/cases.md) and [decision guidance](references/guide.md).
