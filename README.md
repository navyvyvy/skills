# Agent Skills by navyvyvy

[한국어](README.ko.md) · [Download all the skills](https://github.com/navyvyvy/skills/releases/latest)

Six skills for Codex and Claude, for decisions that come up when you change a product, a document or a workflow. Pick the one that fits your question.

| Skill | When to use it | What it does |
| --- | --- | --- |
| [`$aim`](skills/aim/SKILL.md) | You are starting a new idea, a first plan, or something large or unclear. | What do you want, what is being guessed, and what will show it is done? |
| [`$verify`](skills/verify/SKILL.md) | You ask “is this fine?” | Tries to break the result, then answers yes or no with what it saw. |
| [`$reuse`](skills/reuse/SKILL.md) | The same thing exists in several places. | Uses what exists, merges copies into one and shows that every place follows. |
| [`$fresh-eyes`](skills/fresh-eyes/SKILL.md) | You want to know what a newcomer will understand. | Can someone predict the result without a hint? |
| [`$preserve`](skills/preserve/SKILL.md) | Something you settled has changed again. | Finds your decision in past conversations and puts back what drifted. |
| [`$fit`](skills/fit/SKILL.md) | You want one check for everything uneven or odd on a screen. | Do matching parts share one standard, does the text fit, and does anything look wrong? |

Verify works on [documents, numbers, plans, designs and code](skills/verify/references/everyday.md). The tools below are [optional and for code](skills/verify/references/code.md).

[Recheck a past fix](skills/verify/references/restore.md) against the current commit using the same trusted check before and after the fix. [Mark independently required values](skills/verify/references/recurrence.md) to distinguish a partial return from a new rule violation.

[Recover exact targets from existing tests and shared constants](skills/verify/references/rules.md) and inspect the source lines behind each result. [Trace a change to tests and consumers](skills/verify/references/trace.md) and inspect the shared definitions it relies on.

When the expected value changes between steps, [match the recorded actions](skills/verify/references/rules.md#match-an-action-sequence) to the correct assertion. [Record test execution](skills/verify/references/record.md) to inspect call order, observed state changes and async completion signals.

[Find existing readers and reopen a fresh save or export](skills/verify/references/outcome.md) to check requested and protected values. Automatic selection uses only the external readers you approve.

Optional checks can [compare shared values and exceptions](skills/reuse/references/guide.md#test-one-shared-value), [measure required elements and edge spacing](skills/fit/references/measure.md#check-a-required-role-or-edge), and [check when a saved file appeared](skills/verify/references/outcome.md#separate-call-timing-from-file-contents).

## Try one

Suppose you change a default setting from 6 to 8. A user who chose 8 can no longer see the “Custom” badge.

- **Aim** — “Show people that their value is their own choice.”
- **Verify** — “Did we lose the saved value, or only the badge?”
- **Reuse** — “Every screen works out the default on its own. Make them share one.”
- **Fresh Eyes** — “How can we tell whether people know what Reset will do before they click it?”
- **Preserve** — “The help text changed again. Put back what we agreed.”
- **Fit** — “Check that the settings buttons and rows share one size and gap, in both languages.”

For local web apps, Verify can [find and check dialogs, tabs and language switches](skills/verify/references/local-web.md) using existing tests and page controls. Name a control and language to focus the check.

## Install

Paste this into Codex and keep the skills you want.

```text
Use $skill-installer to install skills/aim, skills/verify, skills/reuse, skills/fresh-eyes, skills/preserve and skills/fit from navyvyvy/skills.
```

For Claude Code, copy the skill folders you want into `~/.claude/skills`.

Restart Codex or Claude Code. The skills apply on their own when a task fits. Start your request with the skill name to make sure one is used. Each skill works on its own. Fit and Fresh Eyes also include the [shared working principles](PRINCIPLES.md).

[Individual downloads](https://github.com/navyvyvy/skills/releases/latest) · [Examples and tests](tests/README.md)

Inspired by · [pstack](https://github.com/backnotprop/pstack/tree/main/skills/in-your-own-words) · [Karpathy Guidelines](https://github.com/forrestchang/andrej-karpathy-skills)
