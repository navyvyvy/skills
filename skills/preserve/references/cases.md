# Worked cases

## Partial approval

The editor approves a title and an illustration. Later they retain the title, reject the illustration and ask to see a sketch. The live page still has the old illustration. In a review, report the outdated image and the undecided replacement. Keep the title. The sketch has no publication approval.

## Temporary override

A team receives a weekly report on Monday. During training, a temporary exception moves it to Friday. The organization changes the usual schedule to Tuesday while training is in progress. When training ends, a team inheriting the normal schedule moves to Tuesday. A team with a separately agreed Monday schedule keeps Monday.

| Evidence | Scope | Current decision | Observed | Authorized action |
| --- | --- | --- | --- | --- |
| Training ended and revised default applies | Inheriting team | Tuesday | Friday | Update if scheduling changes are in scope |
| Separate agreement | Independent team | Monday | Monday | Keep |
| Previously issued report | Historical record | Friday was correct then | Friday | Keep |

A proposal to move every team to Thursday changes none of these rows. If the new directive explicitly covers every team including separate agreements, reconcile the exception against that new authority.

## Edition-specific correction

A reviewer requests a new headline for the mobile edition only. Correct the mobile headline without reverting yesterday's typo fix in the body. Check the published layout if authorized and available. Keep the desktop headline and any accurate archived editions unchanged.

## Check a structured revision

Run `python scripts/check_revision.py before.json after.json approved.json` from the skill folder with Python 3.10+. The three files might contain the following JSON.

**before.json**

```json
{"web":{"label":"Buy"},"archive":{"label":"Buy"}}
```

**after.json**

```json
{"web":{"label":"Choose seats"},"archive":{"label":"Buy"}}
```

**approved.json**

```json
[{"path":["web","label"],"from":"Buy","to":"Choose seats"}]
```

The expected output is `[]`. Changing the archive as well returns `unexpected_change`. Approval paths are lists of object keys. A replacement needs `from` and `to` and covers a scalar field or an entire array. For an approved addition omit `from`. For an approved removal omit `to`. Either may be a whole object. Its parent must already exist. Replacing one object with another is outside this format, so approve the fields that change. Compare UTF-8 JSON, using strings for exact decimal quantities. The checker ignores object key order and distinguishes null from a missing field. A removal that did not happen returns `not_removed`. Exit 0 means the declared changes match, 1 means differences, and 2 means invalid input or stale approval. It cannot establish that an approval is genuine.
