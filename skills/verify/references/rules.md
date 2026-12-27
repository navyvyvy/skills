# Recover exact requirements from source

Use this optional check when a reviewed test or shared definition specifies an independent exact result. First establish that the rule still applies to the requested workflow. Find the narrowest test for that state, then trace the consumer to its shared definition. Review approved changes and exceptions before choosing the reference revision.

## Use a known fix

Follow the [Git recovery guide](restore.md) and add --infer. The helper scans the selected supported files at the fixed commit, including unchanged controls. It never infers a target from the candidate. The trusted probe still measures each revision twice. Use the full expression or property path as each measurement key and omit required.

~~~sh
python -B scripts/restore.py ROOT --fix abc1234 --trusted-probe /trusted/read.py --files checks/layout.lua --infer
~~~

## Use existing captures

For three compatible observation objects, select a reviewed source from the fixed version. A source range can isolate one test stage. Use complete statements and inspect the surrounding context first.

~~~sh
python -B scripts/rules.py broken.json fixed.json current.json --source layout.lua --lines 12 18
~~~

For example, a test containing the following line supplies two separate targets.

~~~lua
assert(panel.left==8 and panel.right==8)
~~~

The fixed capture would contain the following object.

~~~json
{"probe":"panel after reopening","values":{"panel.left":8,"panel.right":8}}
~~~

If both values were 0 before the fix and only the left returns to 0, the result is partial. The report includes the source file and line for each inferred field. Review these locations before claiming a regression. The helper does not prove the statement executed, determine whether a constant is immutable in practice, or infer intent from the value alone.

## Supported evidence

- Lua supports simple one-line numeric or boolean equality assertions on dotted paths, including conjunctions. Complex expressions, strings and multiline syntax may be skipped or require review.
- JavaScript and TypeScript require Node.js and an existing trusted TypeScript compiler. Pass --typescript /absolute/path/to/typescript/lib/typescript.js to either command. The compiler file is executable code. Select it outside the revision being checked. The parser reads the supplied source as syntax. It recognizes literal constants, simple nested objects and direct assert.equal or assert.strictEqual calls with a literal target. Exact keys such as settings.en.label and defaults({}).size keep locales and inputs distinct.
- Use small, independent scopes. Identifiers in separate functions may refer to unrelated objects. Unsupported assertions are outside the analysis. Do not use this for tolerances, conditions that vary by state, arbitrary browser capture arrays, generated values or tests whose meaning is disputed.
- Every field changed by the fix needs matching evidence. Conflicting recognized targets, missing fields and incompatible probes prompt review. A different unbound control also needs review. The helper does not infer targets from leaf names or coincident values.
- Exit 0 means held, 1 indicates a measured return or violation, and 2 requires review. No measurements are stored. To save a case, inspect the references and use the [explicit requirement list](recurrence.md) consistently in all captures. Combining --infer with --learn is disabled.
