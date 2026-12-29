---
name: fit
description: "Check a screen for anything that breaks the standard or looks wrong: spacing, sizes, alignment, text overflow, line breaks, contrast, images and mismatched styles. Use when reviewing or changing any screen, page, slide, document or game UI."
---

# Fit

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

Called with nothing else, check every screen the current work touches. If there is none, check the main screens. Do all the steps without asking which ones to run. Report first, and change things only when the task includes fixing.

1. **Fix the standard first.** Find the project's own rules, such as tokens, shared components, a style guide or a UI check. They win over anything here. Run the checks the project already has and include their results. If there are none, measure what is used now and write [one value per role](references/standard.md). Use the same table for the whole review and the next one.
2. **Open the real result.** Look at every language and size people use, with the shortest and longest text and with zero, one and the most items. Include [other states and every screen that shows the same data](references/standard.md#cases-to-open).
3. **Compare roles, not single parts.** Put every button, row, title or card with the same job side by side. Check size, padding, gap, center line, right edge of numbers and click area. When one is wrong, look for the others before fixing it.
4. **Change the content and see what moves.** Record each screen with little and much content, and in each language. Buttons, titles and panels that should stay put must keep their place and height. The measuring script reports them as `moved`.
5. **Read the text as it wraps.** Look for text that is cut off, covered, automatically shrunk, broken inside a word, split between a number and its unit, or left as one word on the last line.
6. **Look for what seems wrong.** Go through [the list](references/look.md) on each screen: contrast, images, mismatched styles, layers, states, balance and position.
7. **Fix the cause.** Correct the shared value or component. For long text, shorten the wording or widen the space before making the type smaller. Then check that the neighbors did not move.
8. **Report in the [fixed form](references/standard.md#report).** List screens you did not open as unchecked. Keep intended exceptions with their reason.

A tidy picture can hide a wrong number, and matching numbers can still look wrong. Use both. If positions can be exported, run the [measuring script](references/measure.md).
