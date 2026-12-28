# Compare visible copy within a decision

Capture one group of controls a person sees together. Use a distinct identifier for each locale, state and group. Include fixed controls. Exclude hidden markup and later confirmations. A field is the full visible string for one control.

**rules.json**

```json
{"en/empty":{"action":["Add files","Select files"],"batch":["Multiple files supported"]}}
```

**views.json**

```json
{"en/empty":{"button":"Add files","hint":"Add files","status":""}}
```

Run `python scripts/check_view.py rules.json views.json` from the skill folder. This example reports repeated text and a missing batch cue. Replace the hint with the approved batch text and rerun. Exit 0 means the supplied groups match, 1 requests review and 2 means invalid input.

Define alternatives independently from the observed result. Comparisons use entire fields after Unicode NFC normalization, case folding and whitespace normalization. Closing periods, exclamation marks, ellipses and tildes are ignored. A question mark is kept. Empty strings do not count. Intentional repetition can be valid. Review it rather than automatically deleting text. A different paraphrase may be correct even when flagged. This cannot inspect pixels, detect all omissions or infer meaning. The report prints identifiers, so avoid private information in keys.

Each cue represents one intended occurrence. Two different approved phrasings in the same group trigger repeated_cue. Separate groups for different decisions. The checker cannot infer equivalence beyond the provided alternatives.
