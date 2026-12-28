---
name: layout-check
description: "Check spacing, padding, margins, sizes, text overflow and line breaks against one written standard. Use when reviewing or changing any screen, page, slide, document or game UI, when parts that should match look uneven, or when text is clipped, shrunk or wraps badly."
---

# Layout Check

<!-- shared-principles:start -->
Apply these once per task, even when several skills are active.

- For substantial work, briefly explain the intended result in the user's language. Skip repeated introductions and respect exact output formats.
- Check the assumption that could change the decision. Reproduce reported problems when possible. Revise your own explanation when evidence changes.
- Choose the simplest complete approach. Look for existing rules or helpers by role and check a real use before duplicating them.
- Stay within the requested scope. Preserve unrelated edits, data formats and approved exceptions. Verify ownership before removing shared data. A review permits no edits, and an edit grants no release permission.
- When changing something, test the intended result and a neighboring case that should stay intact. Follow the ordinary workflow, including reopening where relevant. Distinguish observed outcomes from untested expectations.
<!-- shared-principles:end -->

1. **Fix the standard first.** Find the project's own rules, such as tokens, shared components, a style guide or a UI check. They win over anything here. If there are none, measure what is used now and write [one value per role](references/standard.md). Use the same table for the whole review and the next one.
2. **Open the real result.** Look at every language and size people use, with the shortest and longest text and with zero, one and the most items.
3. **Compare roles, not single parts.** Put every button, row, title or card with the same job side by side. Check size, padding, gap, baseline and click area. When one is wrong, look for the others before fixing it.
4. **Read the text as it wraps.** Look for text that is cut off, covered, automatically shrunk, broken inside a word, split between a number and its unit, or left as one word on the last line.
5. **Fix the cause.** Correct the shared value or component. To find hidden copies, change the shared value in a copy and look for parts that do not move. For long text, shorten the wording or widen the space before making the type smaller. Then check that the neighbors did not move.
6. **Report in the [fixed form](references/standard.md#report).** List screens you did not open as unchecked. Keep intended exceptions with their reason.

A tidy picture can hide a wrong number, and matching numbers can still look wrong. Use both. If positions can be exported, run the [measuring script](references/measure.md).
