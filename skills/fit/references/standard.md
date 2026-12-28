# One standard, one form

## Find it or write it

Look for shared layout values, component code, a design system, an existing UI check and recent approved screens. Project numbers belong to that project and its canvas size. Never carry them into another one.

If the document and the code disagree, record both and ask which is right. Do not pick one silently.

With no written standard, measure several parts of each role and take the value most of them share. Call it a proposal until the owner accepts it.

| Role | Size | Text size | Padding | Gap to next | Source |
| --- | --- | --- | --- | --- | --- |
| Main button | | | | | |
| List row | | | | | |
| Label or number in a row | | | | | |
| Panel edge | | | | | |
| Section title | | | | | |

Keep only roles that exist. Use few steps. Related parts sit closer than unrelated ones. Prefer one value per role over a perfect value.

## Exceptions

A different size can be right for a different job, a denser screen or an optical correction. Write the reason. An exception without a reason is a mismatch.

## Cases to open

- Every language, and every window or page size in use
- Shortest, longest and empty text, the largest number, zero, a negative number and the step to one more digit
- Zero, one and the most items, one removed from the middle, and a last row that is not full. See whether a single remaining part should fill the space or keep its size
- Normal, hovered, pressed, selected, disabled and opened states, then back again. Text, size and click area should not move
- Every message or panel that opens on top, to see what it covers
- Every other screen that shows the same data: lists, details, notices, comparisons
- The last row after scrolling, with the longest text, next to anything fixed
- A real click or tap near each edge, because a picture cannot show the click area

## Report

Use the same columns every time so that two reviews can be compared.

| Screen and state | Language and size | Part | Problem | Standard | Measured | Same problem elsewhere | Fix |
| --- | --- | --- | --- | --- | --- | --- | --- |

Use these problem names: `size`, `padding`, `gap`, `alignment`, `overlap`, `off-screen`, `overflow`, `shrunk text`, `broken word`, `split unit`, `lone word`, and the names in [things that look wrong](look.md).

Then list, in one line each:

- **Checked** — screens, languages and sizes opened
- **Unchecked** — what was not opened and why
- **Exceptions** — kept differences and their reasons

Order by what blocks reading or use, then by how often it repeats. A lone word or an uneven line is a suggestion, not a defect.

## Find hidden copies

Two parts can both measure 10 while only one follows the shared value. In a disposable copy, change the shared value to something odd, such as 10 to 17, and open the same screens. Whatever should follow and stays put has its own copy. Whatever should stay and moves is tied to the wrong value. Throw the copy away and never keep the odd value.

## Why a value drifted

- The standard has no value for this role. Add one.
- A part was built separately. Use the shared one.
- The value was copied into a screen. Point it back to the source.
- A position depends on text or on how many items show. Fix the anchor and let the rest flow.
