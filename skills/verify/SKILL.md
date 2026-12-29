---
name: verify
description: "Check whether a claim, cause or result actually holds before relying on it, in documents, numbers, plans, designs or code. Use when an explanation is uncertain, a fix or revision did not work, a problem came back, or a finished result needs confirming."
---

# Verify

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

Before relying on a claim, cause or result, find the one observation that would look different if it were wrong, and check that first in the result people actually receive. Say what you saw, what you inferred and what is still open.

**After fixing code that has a check or test, prove that the check can fail.** This undoes each part of the change in a copy and runs the check again. Your files stay as they are.

`python scripts/undo_check.py --root PROJECT -- the check command`

A part marked `missed` can break again without anyone noticing. Add a check for it, or say it is unprotected. Without a script, break the result on purpose in a copy and see whether your check catches it. See [details](references/code.md#prove-that-a-check-can-fail).

Easy to miss, even in careful work:

- **A number improved sharply after you changed how it is measured.** List what is no longer counted and check some of it by hand.
- **The result is clean on the cases you tuned on.** Fix the setup first, then try cases you have not seen, with a few faults planted. Report what was caught, what was missed and the false alarms, from the first run.
- **Every option passes.** The test may be too easy to tell them apart. Say so instead of calling them equal.
- **"There is none."** Name where you looked. If you did not look, say that.

Most work needs no script. When a check is unclear or needs a tool, see [checks by kind of work](references/everyday.md), [code tools](references/code.md) or [checking a saved file](references/outcome.md).
