# Firsthand

[한국어](README.ko.md) · [Read the skill](skills/firsthand/SKILL.md) · [Download v0.1.0](https://github.com/navyvyvy/firsthand/releases/download/v0.1.0/firsthand-v0.1.0.zip)

An agent skill for catching the follow-up request before it happens.

> Change the default from 6 to 8.

The first edit is easy. The harder question is whether a warning threshold should move too. If it points to the same constant, new users get the intended default while existing users suddenly see a warning for a setting they chose months ago.

Firsthand asks the agent to find one plausible failure that could survive the obvious fix, then test it along the path a person actually uses.

## Try it in Codex

Ask Codex to install the skill from this repository.

```text
Use $skill-installer to install https://github.com/navyvyvy/firsthand/tree/v0.1.0/skills/firsthand
```

Restart Codex, then invoke it explicitly.

```text
$firsthand Add a 1.5× playback speed. Keep the existing shortcuts.
```

Or extract the release ZIP and point your agent at `firsthand/SKILL.md` for a single task. The skill is self-contained and has no scripts or runtime dependencies.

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
