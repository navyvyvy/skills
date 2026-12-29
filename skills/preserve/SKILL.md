---
name: preserve
description: "Keep approved decisions intact across revisions and handoffs. Use when revising work with earlier approvals, rolling back a change, or checking whether a past fix or exception was lost."
---

Find what the user already decided, in this project's records and past conversations, and put back only what has drifted from it. Say where you found each decision. Read only conversations that belong to this project. If two records disagree, the latest word from the user wins.

To compare JSON snapshots, run `python scripts/check_revision.py before.json current.json approved.json`.
