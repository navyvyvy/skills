# Agent Skills by navyvyvy

[한국어](README.ko.md) · [Download all four](https://github.com/navyvyvy/skills/releases/download/v0.4.1/agent-skills-v0.4.1.zip) · [Releases](https://github.com/navyvyvy/skills/releases)

Four independent skills for diagnosing problems, tracing shared rules, reviewing first impressions and preserving decisions across revisions. Use one at a time or combine them when the question changes.

| Skill | Ask this | What you get |
| --- | --- | --- |
| [Firsthand](skills/firsthand/SKILL.md) | Did the setting really reset? | A diagnosis tested against a competing explanation |
| [Reuse Trace](skills/reuse-trace/SKILL.md) | Which settings should follow a new default? | A map of affected outputs and protected exceptions |
| [Outside In](skills/outside-in/SKILL.md) | Can people tell what “Reset” will erase? | A first-use review and a neutral way to test it |
| [Carry Forward](skills/carry-forward/SKILL.md) | Which earlier choices still apply to this revision? | A scoped update that preserves approved exceptions |

## Shared working principles

Each skill includes the [same five principles](PRINCIPLES.md). State the goal once, check assumptions, reuse existing solutions, keep changes scoped and verify the intended result alongside a case that should stay unchanged.

Install any one skill to use these principles when that skill runs. No separate On Brief installation is needed. Combining skills does not require repeating the introduction. Installation leaves project instructions and conversations outside the selected skills unchanged. Update existing skill folders to get the new rules.

The approach draws on [pstack’s goal restatement](https://github.com/backnotprop/pstack/tree/main/skills/in-your-own-words) and [Karpathy Guidelines](https://github.com/forrestchang/andrej-karpathy-skills), with preservation checks from cross-project trials.

## Firsthand

Use it when a fix seems obvious or a symptom keeps returning. It looks for a case that would overturn the leading explanation, traces the ordinary workflow and checks what survives reopening. It also checks whether help or lucky timing made a successful action misleading.

> $firsthand The custom badge vanished after upgrading. Check whether my saved choice changed. Review only.

A disappearing badge could mean the saved value now matches the new default. The useful check compares the saved choice, visible indicator and actual result before and after reopening.

## Reuse Trace

Use it before sharing a rule across components, documents or reports. It traces dependencies in both directions to find missed copies and unintended connections. Two values that match today may follow different rules tomorrow.

> $reuse-trace Raise the default from 6 to 8. Which settings, warnings and existing records should change together?

A new profile may start at 8 while a saved choice of 6 stays valid. See the [decision examples](skills/reuse-trace/references/decisions.md). The optional Python checker compares supplied observations. The [sample CSV](skills/reuse-trace/references/sample.csv) contains deliberate mismatches and returns exit code 1.

## Outside In

Use it for onboarding, instructions, handoffs and claims about usability. It separates task completion, understanding and evidence that a revision helped. It gives the reviewer a neutral question, contrasting cases and a way to interpret incomplete answers.

> $outside-in People clicked Reset and finished setup. How can we tell whether they knew which preferences would survive?

Start with a profile that has custom settings. Before revealing the result, ask what the person expects to find on returning. If someone already explained the rule, a new example can test recall or transfer. A first-use comparison needs uncoached readers. Use the [facilitator sheet](skills/outside-in/references/session.md) to keep the answer key away from participants.

## Carry Forward

Use it when an accepted detail keeps disappearing or a rejected draft returns. Track each choice by scope, including partial approvals, versions and temporary exceptions. An earlier approval can tell you what belongs in the final result without granting permission to edit it today.

> $carry-forward We approved only a new mobile headline. Recover the last approved body copy while preserving the typo fix and desktop headline.

See [worked cases and a runnable example](skills/carry-forward/references/cases.md). The optional [read-only checker](skills/carry-forward/scripts/check_revision.py) compares two JSON snapshots against independently approved replacements. It reports missed updates and unrelated changes. A prose review needs no extra files.

## Install

Ask Codex to install the paths you want, then restart Codex.

```text
Use $skill-installer to install skills/firsthand, skills/reuse-trace, skills/outside-in and skills/carry-forward from navyvyvy/skills at tag v0.4.1.
```

The [bundle](https://github.com/navyvyvy/skills/releases/download/v0.4.1/agent-skills-v0.4.1.zip) contains one directory per skill. Individual ZIPs are available on the [release page](https://github.com/navyvyvy/skills/releases/tag/v0.4.1). Back up local edits before replacing existing folders. The repository moved from firsthand to skills. Existing skill folder names are unchanged. Firsthand, Outside In and Carry Forward use explicit invocation. Reuse Trace can also be selected by description.

## Evidence and limits

In a booking configuration exercise, an unaided response also produced the correct revision. Carry Forward adds a repeatable check against an independent approval list. In local walkthroughs, a strong one-sentence instruction often reached the same conclusion as Outside In. The skill packages a repeatable review procedure and a worksheet. A simulated review cannot establish what real participants understood. A request for review grants no permission to edit, publish or perform a real transaction.

Maintainers can edit `PRINCIPLES.md` and run `python tools/sync_principles.py --write`. Run `python tools/sync_principles.py` to check for drift without writing files. Differences return exit code 1.
