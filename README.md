# Agent Skills by navyvyvy

[한국어](README.ko.md) · [Download all three](https://github.com/navyvyvy/firsthand/releases/download/v0.3.0/firsthand-skills-v0.3.0.zip) · [Releases](https://github.com/navyvyvy/firsthand/releases)

Three independent skills for reviewing how things work, how a change spreads, and what someone can understand before acting. Use one at a time or combine them when the question changes.

| Skill | Ask this | What you get |
| --- | --- | --- |
| [Firsthand](skills/firsthand/SKILL.md) | Did the setting really reset? | A diagnosis tested against a competing explanation |
| [Reuse Trace](skills/reuse-trace/SKILL.md) | Which settings should follow a new default? | A map of affected outputs and protected exceptions |
| [Outside In](skills/outside-in/SKILL.md) | Can people tell what “Reset” will erase? | A first-use review and a neutral way to test it |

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

## Install

Ask Codex to install the paths you want, then restart Codex.

```text
Use $skill-installer to install skills/firsthand, skills/reuse-trace and skills/outside-in from navyvyvy/firsthand at tag v0.3.0.
```

The [bundle](https://github.com/navyvyvy/firsthand/releases/download/v0.3.0/firsthand-skills-v0.3.0.zip) contains one directory per skill. Individual ZIPs are available on the [release page](https://github.com/navyvyvy/firsthand/releases/tag/v0.3.0). Back up local edits before replacing existing folders. The repository address and previous skill paths stay the same. Firsthand and Outside In use explicit invocation. Reuse Trace can also be selected by description.

## Evidence and limits

In local walkthroughs, a strong one-sentence instruction often reached the same conclusion as Outside In. The skill packages a repeatable review procedure and a worksheet. A simulated review cannot establish what real participants understood. A request for review grants no permission to edit, publish or perform a real transaction.
