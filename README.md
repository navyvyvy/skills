# Firsthand Skills

[한국어](README.ko.md) · [Download both skills](https://github.com/navyvyvy/firsthand/releases/download/v0.2.0/firsthand-skills-v0.2.0.zip) · [Releases](https://github.com/navyvyvy/firsthand/releases)

Two independent agent skills for decisions that look settled too early.

| Start with | When you need to know | Example |
| --- | --- | --- |
| [Firsthand](skills/firsthand/SKILL.md) | What evidence could change the diagnosis? | A badge disappeared. Did the saved setting actually reset? |
| [Reuse Trace](skills/reuse-trace/SKILL.md) | Which outputs should change together? | A rate changed. Should last month's exported report change too? |

[Outside In preview](https://github.com/navyvyvy/firsthand/blob/preview/outside-in/OUTSIDE-IN.md) reviews what a successful action can tell us about understanding. It is separate from the stable downloads.

### Using the collection

Choose the skill that answers the immediate question. For a disputed reset, ask Firsthand to compare a saved result with the indicator. If the indicator and stored value share a rule by accident, use Reuse Trace to find the consumers before changing it. Each skill works alone.

```text
$firsthand We assumed the setting reset. Compare what is shown with what survives reopening. Review only.
$reuse-trace Trace the current rate through the dashboard and archived invoices. Which should follow tomorrow's update?
```

### Install

Ask Codex to install either or both paths. Restart Codex after installation. If a directory already exists, compare and back up local edits before replacing that skill. Keep the same folder name when upgrading from v0.1.0.

```text
Use $skill-installer to install skills/firsthand and skills/reuse-trace from navyvyvy/firsthand at tag v0.2.0.
```

The bundle contains both skill folders at its root. The [Firsthand-only ZIP](https://github.com/navyvyvy/firsthand/releases/download/v0.2.0/firsthand-v0.2.0.zip) keeps the original layout. Firsthand uses explicit invocation. Reuse Trace also supports selection by description. Its optional Python checker compares observations you supply. The [sample](skills/reuse-trace/references/sample.csv) intentionally contains mismatches and returns exit code 1. See [decision examples](skills/reuse-trace/references/decisions.md).

### Firsthand in v0.2.0

What Changes is now part of Firsthand. Separate the symptom from its proposed cause, test a nearby counterexample and revise your own earlier verdict when evidence changes. A failed explanation alone never proves its replacement.

## What changes in practice

| Request | A useful check |
| --- | --- |
| Increase a default | Reopen a saved choice equal to the old default. Verify the advisory threshold separately. |
| Align a row under a tab | Change the shared positioning helper in a scratch copy. Does that row move with its peers? |
| Correct a project description | Read the summary alone in each language. Does it still understate the person's responsibility? |
| Explain a rule during play | Check the translated cue in its available space. Keep the arithmetic in the detail view. |
| Fix recurring storage growth | Compare the producer's output path with the cleanup filter. Measure again after the next run. |

Use it for changes where one missed dependency could lead to another round of work. Skip it for straightforward questions and isolated edits.

## Evidence and limits

In a small local comparison, three implementations produced the same visible spacing. Only one followed a deliberate change to the existing shared helper. In another exercise, giving every agent the layout code helped all three produce short enough cues. These observations informed the skill. They are not a general benchmark.

Firsthand respects the requested scope. A review stays a review. A release requires its own authorization.
