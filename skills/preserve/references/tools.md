# Tools for decisions and lost parts

Both only read the project.

## Record decisions

~~~json
[{"id":"no-auto-buy","decided":"2026-12-28","what":"Automatic buying was removed",
  "check":[{"file":"src/**/*.js","lacks":"autoBuy|Buy automatically"}]},
 {"id":"footer-gap","decided":"2026-12-28","what":"Footer buttons are 10 apart",
  "check":[{"file":"src/theme.js","has":"FOOTER_GAP = 10\\b"}]}]
~~~

`has` and `lacks` are regular expressions, and `file` may use `*` and `**`. Give `from` for a decision that starts later and `until` for one that ends. A decision without a check is listed under `by_eye`, so it is still read.

- Record only what the person said or approved. A draft or your own proposal is not a decision.
- When a decision is replaced, change its entry in the same edit as the work.
- After adding a check, confirm that it fails on the version before the decision. A pattern that matches nothing protects nothing.
- A file that no longer exists counts as broken. It may only have moved, so look first.

Exit 0 means every checkable decision holds, 1 means one is broken and 2 means the record is invalid.

## Find what disappeared

`find_lost.py` takes the revision to compare with, and paths if only some matter. It needs Git. `lost` is gone from the whole project. `reworded` has a similar replacement in the same file, so read whether the meaning stayed. `lost_names` lists functions and settings, where a rename also shows up. It cannot see a changed limit or condition, so compare those by hand.

Without Git, copy the project before a large rewrite and list its controls, wording and shortcuts first.
