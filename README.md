# Agent Skills by navyvyvy

[한국어](README.ko.md) · [Download all four](https://github.com/navyvyvy/skills/releases/download/v0.5.0/agent-skills-v0.5.0.zip) · [Releases](https://github.com/navyvyvy/skills/releases)

Four independent skills for diagnosing problems, tracing shared rules, reviewing first impressions and preserving decisions across revisions. Use one at a time or combine them when the question changes.

| Skill | Ask this | What you get |
| --- | --- | --- |
| [`$verify`](skills/verify/SKILL.md) | Did the setting really reset? | A diagnosis tested against a competing explanation |
| [`$reuse`](skills/reuse/SKILL.md) | Which settings should follow a new default? | A map of affected outputs and protected exceptions |
| [`$fresh-eyes`](skills/fresh-eyes/SKILL.md) | Can people tell what “Reset” will erase? | A first-use review and a neutral way to test it |
| [`$preserve`](skills/preserve/SKILL.md) | Which earlier choices still apply to this revision? | A scoped update that preserves approved exceptions |

## Shared working principles

Each skill includes the [same five principles](PRINCIPLES.md). State the goal once, check assumptions, reuse existing solutions, keep changes scoped and verify the intended result alongside a case that should stay unchanged.

Install any one skill to use these principles when that skill runs. Combining skills does not require repeating the introduction. Installation leaves project instructions and conversations outside the selected skills unchanged. Update existing skill folders to get the new rules.

The approach draws on [pstack’s goal restatement](https://github.com/backnotprop/pstack/tree/main/skills/in-your-own-words) and [Karpathy Guidelines](https://github.com/forrestchang/andrej-karpathy-skills), with preservation checks from cross-project trials.

## Verify

Use it when a fix seems obvious or a symptom keeps returning. It looks for a case that would overturn the leading explanation, traces the ordinary workflow and checks what survives reopening. It also checks whether help or lucky timing made a successful action misleading.

> $verify The custom badge vanished after upgrading. Check whether my saved choice changed. Review only.

A disappearing badge could mean the saved value now matches the new default. The useful check compares the saved choice, visible indicator and actual result before and after reopening.

## Reuse

Use it before sharing a rule across components, documents or reports. It traces dependencies in both directions to find missed copies and unintended connections. Two values that match today may follow different rules tomorrow.

> $reuse Raise the default from 6 to 8. Which settings, warnings and existing records should change together?

A new profile may start at 8 while a saved choice of 6 stays valid. See the [decision examples](skills/reuse/references/decisions.md). The optional Python checker compares supplied observations. The [sample CSV](skills/reuse/references/sample.csv) contains deliberate mismatches and returns exit code 1.

## Fresh Eyes

Use it for onboarding, instructions, handoffs and claims about usability. It separates task completion, understanding and evidence that a revision helped. It gives the reviewer a neutral question, contrasting cases and a way to interpret incomplete answers.

> $fresh-eyes People clicked Reset and finished setup. How can we tell whether they knew which preferences would survive?

Start with a profile that has custom settings. Before revealing the result, ask what the person expects to find on returning. If someone already explained the rule, a new example can test recall or transfer. A first-use comparison needs uncoached readers. Use the [facilitator sheet](skills/fresh-eyes/references/session.md) to keep the answer key away from participants.

## Preserve

Use it when an accepted detail keeps disappearing or a rejected draft returns. Track each choice by scope, including partial approvals, versions and temporary exceptions. An earlier approval can tell you what belongs in the final result without granting permission to edit it today.

> $preserve We approved only a new mobile headline. Recover the last approved body copy while preserving the typo fix and desktop headline.

See [worked cases and a runnable example](skills/preserve/references/cases.md). The optional [read-only checker](skills/preserve/scripts/check_revision.py) compares two JSON snapshots against independently approved replacements. It reports missed updates and unrelated changes. A prose review needs no extra files.

## Install or upgrade

Choose one or more skills. In Codex, ask:

```text
Use $skill-installer to install skills/verify, skills/reuse, skills/fresh-eyes and skills/preserve from navyvyvy/skills at tag v0.5.0.
```

The [release](https://github.com/navyvyvy/skills/releases/tag/v0.5.0) has individual ZIPs and a bundle. Each folder is self-contained. Restart Codex after installation. Verify, Fresh Eyes and Preserve require explicit invocation. Reuse can also be selected by its description.

**Upgrading from v0.4.1** — `firsthand → verify`, `reuse-trace → reuse`, `outside-in → fresh-eyes`, `carry-forward → preserve`. Back up edits and check for name collisions. Install the new folders, update project instructions and remove only superseded copies. Old names are not aliases. Earlier releases remain available.

## Optional checks

Each tool reads existing local evidence. Run from the corresponding skill folder with Python 3.10+. Exit 0 means the supplied checks passed, 1 means review the findings, 2 means input or usage error.

| Skill | Command | What to inspect |
| --- | --- | --- |
| [Reuse](skills/reuse/references/guide.md) | `python scripts/check_change.py --summary --folder exports` | Select CSV files by headers. An independent plan exposes missing rows. Ambiguous selections stop. |
| [Fresh Eyes](skills/fresh-eyes/references/view.md) | `python scripts/check_view.py rules.json views.json` | Compare fixed and editable text within a locale and state. Review missing cues and repeated alternatives. |
| [Preserve](skills/preserve/references/guide.md) | `python scripts/check_revision.py before.json current.json approved.json --previous attempt.json` | Separate new regressions, outstanding issues and fixes. Use the original approvals throughout. |

## Evidence and limits

Run [the regression suite](tests/README.md) with `python tests/checks.py`. The fixtures include intentionally wrong results. A clean table cannot establish that every consumer was captured. Text checks cannot measure comprehension. A revision check cannot establish who approved a change. The tools do not run your application or grant permission to edit or publish.

In a small local comparison, short prompts with checker findings worked better than lengthy instructions alone. We shortened the entry points and kept deeper guidance in each folder. The comparison measured interpretation of supplied evidence, not autonomous discovery or performance across models.

To maintain shared rules, edit [PRINCIPLES.md](PRINCIPLES.md), run `python tools/sync_principles.py --write` and check with `python tools/sync_principles.py`.
