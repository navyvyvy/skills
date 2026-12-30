# Reuse · detailed guidance

For automatic file selection, use `python scripts/check_change.py --folder DIR` on a designated export directory. It inspects CSV headers directly inside that folder, skips symbolic links and never recurses. It needs one plan and one observation table or a single combined table. Ambiguous or missing pairs require explicit file paths. A combined table cannot prove coverage of absent rows.

Start with one concrete decision. If the only work is calling a known component with a confirmed contract, use it directly. Skip the audit for a routine edit with no shared dependency.

## Decide what should move

Identify the approved rule, its owner, the trigger for a change and when each output must reflect it. A useful question is “If only this rule changes tomorrow, which results should change with it?” Check whether an output follows the latest value, refreshes at a defined event, preserves a past decision, or follows a separate policy. Mark unresolved ownership explicitly. Distinguish the decision record from the editable value that implements it. A temporary probe does not amend the approved rule. A source that happens to be linked today may be wrong.

## Trace actual propagation in both directions

- Follow the definition outward through real references, inheritance, overrides, caches, exports and downstream readers. Inspect one concrete execution or rendering path when available.
- Start again from the intended result. Look for the same decision expressed with different terms, constants, operands, conversions, labels or manual formatting. Inspect missing-input and offline branches. A reference search cannot find a copy that never calls the owner.
- Identify the last step that can replace or freeze the result. A correct source and a stale delivered file can coexist. Distinguish a live link from a build or refresh step. State what you could not inspect.

For difficult cases see [Decision examples](decisions.md). Use only the relevant section.

## Resolve the mismatch

| Expected behavior | Observed behavior | Smallest useful change |
| --- | --- | --- |
| Follow the owner | Locally copied, shadowed or missing | Reuse the owner or remove just the conflicting override. Preserve intentional local differences. |
| Refresh at an event | Old materialized output | Fix the generation or distribution step and verify the delivered version. |
| Stay independent or fixed | Live dependency | Separate policy ownership or retain the value at the correct event. Recover past values from dated evidence before freezing anything. |
| Already correct | Same result for the right reason | Keep the current path. |
| Unclear | Any | Name the missing fact and give conditional options. Avoid speculative merging. |

If several copies must change together but there is no owner, choose the narrowest shared rule supported by evidence. Extend an existing owner only when prior callers retain their contract. Keep presentation, policy and stored history separate when they evolve independently. Avoid cross-system coupling just to eliminate a repeated literal.

## Test the decision

On an isolated copy when permitted, vary only the source so that old and new behavior diverge. Choose an input that exposes a boundary or fallback. Observe a follower and a protected neighbor at the correct time, through the final output. Include a refresh or reopen if it matters. If execution is unavailable or outside scope, give the exact probe and label it unrun.

Report only useful differences. Tie each to a location or supplied identifier, expected behavior, actual dependency, proposed action and evidence. Mention unknown paths and protected exceptions. Never imply full coverage from a sample.

## Optional check for recorded observations

For a table of measured values, use [the CSV example](sample.csv) and run `python scripts/check_change.py observations.csv` from this skill directory. Use the exact header, unique identifiers and UTF-8. Record approved expectations separately from observed values. Compare like units and equivalent states. Fields are exact strings. Empty cells mean unknown, so encode a real empty value with an agreed explicit token. The script reads local CSV only. It does not discover consumers or capture outputs.

Exit 0 means all supplied rows matched. Exit 1 means missing evidence or a mismatch. Exit 2 means invalid input or a read error. A baseline discrepancy may predate the change. Treat findings as evidence about values only. Do not infer the dependency or coverage from a match.

For repeated checks, separate the expected consumer list from observations. Run `python scripts/check_change.py --plan plan.csv observed.csv` with headers `id,expected_before,expected_after` and `id,observed_before,observed_after`. Include protected exceptions. A missing row is missing evidence. An extra row needs review. A passing subset cannot establish coverage. Keep single-file mode for ad hoc checks. For long tables, put `--summary` before `--plan` to show the row count, findings and current status. Never infer overall project readiness from a clean table.

## Test one shared value

Use this when a copied value can look correct until the rule changes. Keep the existing CSV path for independent targets, computed conversions or different units. For direct consumers, specify who follows the rule and who must remain fixed before checking the observations.

Save a map of trial names to observations as `trials.json` and run `python scripts/check_trials.py trials.json` from the skill folder.

~~~json
{
  "spacing": {
    "change": ["12px", "18px"],
    "follow": ["card"],
    "fixed": {"badge": "12px"},
    "before": {"card": "12px", "badge": "12px", "aside": "12px"},
    "after": {"card": "18px", "badge": "12px", "aside": "12px"}
  }
}
~~~

Here only `aside` needs review. An unplanned value that stays at the old setting is a possible copy (`unclassified_copy`). It may also be an independent decision. Any unplanned movement is `unplanned_change`. Neither finding authorizes a merge. Include all measurements of interest. An unlisted consumer absent from both snapshots is invisible.

Use identical units and comparable scalar types. The first issue per consumer is reported. Missing readings are `unchecked`. A wrong start is `baseline_mismatch`. An unchanged follower is `missed_update`, another wrong end is `wrong_result` and a moving exception is `exception_changed`. Exit codes are 0 for clean, 1 for findings and 2 for invalid input.

### Collect CSS readings

Load `scripts/probe_css.js` into a disposable, trusted page. Select the scope of a custom property, read the actual consumers and wait for the application to settle. For a static page without animations this can be as small as the following example.

~~~js
const gap = selector => getComputedStyle(document.querySelector(selector)).paddingLeft;
const settle = () => new Promise(resolve => requestAnimationFrame(() => resolve()));
const readings = await probeCSS(document.documentElement, '--space', '18px',
  () => ({card: gap('.card'), badge: gap('.badge'), aside: gap('aside')}), settle);
const trials = {spacing: {...readings, follow: ['card'], fixed: {badge: '12px'}}};
~~~

The helper temporarily overrides a single property and restores its inline value and priority even if reading fails. Supply your own wait for asynchronous rendering. A restored property cannot undo application side effects. The browser may resolve units differently. Check that the recorded change uses the same units as the consumers.

### Find consumers before making the plan

For a stable DOM, give `traceCSS` a reviewed CSS style rule or element, the property, a temporary value, computed properties to inspect and a wait function. Scope the scan to a subtree with the optional last argument. For example, if `rule` is the accessible stylesheet rule declaring `--space`, run the following.

~~~js
const scan = await traceCSS(rule, '--space', '18px', ['padding-left'], settle);
console.log(scan.moved, scan.unchanged);
~~~

The result includes the full readings. `moved` covers direct and indirect changes. `unchanged` lists values equal to the original setting that stayed fixed. Some are unrelated. Inspect the rule and consumers before assigning `follow` and `fixed`. The scan stops if the DOM identities change, measurements fail to return to baseline, or the scope exceeds 50,000 element and property pairs. It samples computed CSS, including hidden nodes. It cannot check visibility, pseudo-elements, shadow trees or other documents. This is a discovery aid for a disposable page with no concurrent edits.

공용값이 바뀌기 전에는 복사한 값도 정상처럼 보입니다. 임시 화면에서 기준 하나를 바꾸고 따라와야 하는 곳과 독립 예외를 비교하세요. 계획 밖에서 값이 같다는 사실만으로 통합을 결정하지 마세요.
