# Agent Skills by navyvyvy

[한국어](README.ko.md) · [Download all the skills](https://github.com/navyvyvy/skills/releases/latest)

Five skills for Codex and Claude, for decisions that come up when you change a product, a document or a workflow. Pick the one that fits your question.

| Skill | When to use it | What it checks |
| --- | --- | --- |
| [`$verify`](skills/verify/SKILL.md) | You are about to rely on a claim, a cause or a finished result. | What else could explain it, and what would prove it wrong? |
| [`$reuse`](skills/reuse/SKILL.md) | A shared rule is changing. | Which places should follow the change, and which need an exception? |
| [`$fresh-eyes`](skills/fresh-eyes/SKILL.md) | You want to know what a newcomer will understand. | Can someone predict the result without a hint? |
| [`$preserve`](skills/preserve/SKILL.md) | A revision undid an earlier decision. | Which approved details should stay, and what can change? |
| [`$fit`](skills/fit/SKILL.md) | You want one check for everything uneven or odd on a screen. | Do matching parts share one standard, does the text fit, and does anything look wrong? |

Verify works on [documents, numbers, plans, designs and code](skills/verify/references/everyday.md). The tools below are [optional and for code](skills/verify/references/code.md).

[Recheck a past fix](skills/verify/references/restore.md) against the current commit using the same trusted check before and after the fix. [Mark independently required values](skills/verify/references/recurrence.md) to distinguish a partial return from a new rule violation.

[Recover exact targets from existing tests and shared constants](skills/verify/references/rules.md) and inspect the source lines behind each result. [Trace a change to tests and consumers](skills/verify/references/trace.md) and inspect the shared definitions it relies on.

When the expected value changes between steps, [match the recorded actions](skills/verify/references/rules.md#match-an-action-sequence) to the correct assertion. [Record test execution](skills/verify/references/record.md) to inspect call order, observed state changes and async completion signals.

[Find existing readers and reopen a fresh save or export](skills/verify/references/outcome.md) to check requested and protected values. Automatic selection uses only the external readers you approve.

## Try one

Suppose you change a default setting from 6 to 8. A user who chose 8 can no longer see the “Custom” badge.

- **Verify** — “Check whether the saved value changed or only the badge disappeared. Reopen the settings to confirm.”
- **Reuse** — “Trace where the new default applies. Keep existing saved choices intact.”
- **Fresh Eyes** — “How can we tell whether people know what Reset will do before they click it?”
- **Preserve** — “Revise the help text for the new default. Keep the approved warning and the mobile wording.”
- **Fit** — “Check that the settings buttons and rows share one size and gap, in both languages.”

Four skills also bring a small tool for what is easy to miss by reading. Each works on a copy or only reads.

- **Verify** [undoes each part of a fix](skills/verify/references/code.md#prove-that-a-check-can-fail) and shows which parts no test notices.
- **Preserve** [checks recorded decisions and lists what disappeared](skills/preserve/references/tools.md) in a rewrite.
- **Reuse** [moves a shared value](skills/reuse/references/guide.md#move-a-shared-value) and lists what did not follow.
- **Fit** [compares states of one screen](skills/fit/references/measure.md) and reports parts that move, for web pages and LÖVE games.

For local web apps, Verify can [find and check dialogs, tabs and language switches](skills/verify/references/local-web.md) using existing tests and page controls. Name a control and language to focus the check.

## Install

Paste this into Codex and keep the skills you want.

```text
Use $skill-installer to install skills/verify, skills/reuse, skills/fresh-eyes, skills/preserve and skills/fit from navyvyvy/skills.
```

For Claude Code, copy the skill folders you want into `~/.claude/skills`.

Restart Codex or Claude Code. The skills apply on their own when a task fits. Start your request with the skill name to make sure one is used. Each skill works on its own and includes the [shared working principles](PRINCIPLES.md).

[Individual downloads](https://github.com/navyvyvy/skills/releases/latest) · [Examples and tests](tests/README.md)

Inspired by · [pstack](https://github.com/backnotprop/pstack/tree/main/skills/in-your-own-words) · [Karpathy Guidelines](https://github.com/forrestchang/andrej-karpathy-skills)
