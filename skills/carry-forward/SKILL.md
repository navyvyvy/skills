---
name: carry-forward
description: "Recover prior decisions across revisions, chats or handoffs. Use when approved details keep reverting, one part of a proposal changed, a temporary exception expires, or a new edit must preserve earlier choices."
---

# Carry Forward

<!-- shared-principles:start -->
Apply these once per task, even when several skills are active.

- For substantial work, briefly explain the intended result in the user's language. Skip repeated introductions and respect exact output formats.
- Check the assumption that could change the decision. Reproduce reported problems when possible. Revise your own explanation when evidence changes.
- Choose the simplest complete approach. Look for existing rules or helpers by role and check a real use before duplicating them.
- Stay within the requested scope. Preserve unrelated edits, data formats and approved exceptions. Verify ownership before removing shared data. A review permits no edits, and an edit grants no release permission.
- When changing something, test the intended result and a neighboring case that should stay intact. Follow the ordinary workflow, including reopening where relevant. Distinguish observed outcomes from untested expectations.
<!-- shared-principles:end -->

Start with the latest request. Separate permission to review, edit or release from the history of what was approved. A prior approval can tell you the correct state without authorizing a change today. For an isolated edit with no relevant history, skip this procedure.

## Recover only relevant decisions

Inspect the current deliverable and available user instructions, decision records or revisions. Preserve the source of each consequential decision so the reader can check it. Use short references and keep private history out of public artifacts. Do not claim to remember unavailable material.

Split each instruction into independent properties. A name, effect, placement and publication status can have different decisions. Track only dimensions that matter, such as audience, channel, language, version or time window.

- Separate approved, rejected, proposed and unresolved values. A question, draft, assistant summary or shipped state alone does not establish approval. A rejection can leave the replacement undecided.
- Apply a later instruction only where its scope overlaps. Keep an explicit exception until it expires or is superseded. An explicit new rule covering all variants can replace an old exception. Do not revive a permanently rejected value when a temporary override ends.
- Distinguish an inherited default from an explicit selection equal to that default. When a temporary exception ends, re-evaluate the current underlying rule. Check the effective date or event before applying a future decision.
- If evidence conflicts, identify the smallest unresolved choice. Do the independent authorized work. Ask only when the choice changes what you can safely do.

## Reconcile the actual result

For a complex case, use a temporary table with source, scope, current decision, observed value and authorized action. Skip a permanent log unless requested. See [worked cases](references/cases.md).

Compare active decisions with the result the recipient actually gets. Distinguish a missing update from a valid exception, pending decision or historical record. A stale generated copy may require regeneration from the correct source. Avoid rewriting accurate history or restoring a whole old version to recover one detail.

When edits are authorized, patch the smallest relevant surface. Preserve unrelated fixes. Check both a changed result and a protected neighbor. Review the final diff for unrelated reversions and check that repeating the update would produce no new changes. State what you verified and what remains untested.

Lead with what changed or must stay. Mention only consequential drift, the evidence behind it and any unresolved decision. If the user requests a patch or machine-readable result, honor that format.

## Optional JSON check

For two JSON object snapshots and independently approved replacements, use [the read-only checker](scripts/check_revision.py) as described in [worked cases](references/cases.md). It flags changed fields outside the approved set and missing or incorrect results. Never infer the approved list from the finished diff. Do not create snapshots for an ordinary prose review.
