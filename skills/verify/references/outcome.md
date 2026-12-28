# Check what the user actually receives

A completed call can leave an old preference, an empty export or a video with the wrong duration. State the requested outcome and one neighboring property to preserve before running the test. Choose a reliable reader for the delivered file. Keep the expected values independent of the candidate output.

## Find an existing reader

Run python scripts/readers.py PROJECT out/book.epub from the skill folder. Inspect the reported file and line pairs. The scan looks for nearby read and decode operations, archive entry access, or media metadata and measurements. It reads up to 3,000 source files of at most 2 MB each, skipping common build and dependency folders. A candidate can be a comment or an unrelated operation. Nested calls, wrappers and other languages may be missed. Check the actual consumer and use a native test when available. A writer or download assertion alone cannot establish what was saved.

Discovery runs no project code. For multiple independently reviewed external Python adapters, replace --trusted-reader PATH with --reader-pool ABSOLUTE_A.py ABSOLUTE_B.py. Supply only trusted readers that accept a file path and print a JSON object. Selection recognizes a literal branch such as if path.suffix == '.epub' in the Python syntax tree. It checks the exact suffix only. It cannot establish which variable is tested, whether the branch runs or whether the fields mean what you expect. Review that contract first. Zero or multiple matching adapters stop the run before the producer starts. Use --trusted-reader for a specific adapter or unsupported dispatch style.

## Check a fresh file

Use the [recording prerequisites](record.md) in a disposable trusted project. Review the producer and any adapter. They run with host access. Use a new artifact name and an existing output directory. The test itself must write that path. The helper refuses an existing target before executing the test.

For a test that calls save once and creates out/settings.json, put the expected fields in a separate UTF-8 file.

~~~json
{"theme":"dark","keepHistory":true}
~~~

~~~sh
python -B scripts/outcome.py ROOT --trusted-test tests/save.mjs --typescript /trusted/typescript/lib/typescript.js --action save --artifact out/settings.json --expect /reference/expected.json
~~~

Use the exact call name from the recording, such as fs.writeFile. For Lua provide --lua-runner instead of --typescript. A single supported completion must be observed. A normal synchronous return establishes only that the call returned. Inspect the actual file after process exit. Do not use this command to claim completion of a detached background task.

## Select a reader

- The default JSON reader compares named top-level fields. Additional top-level fields are ignored. Nested values are compared in full. Duplicate keys and non-finite values require review.
- Use --format zip for exact UTF-8 text in named entries. Provide a JSON object mapping entry names to expected text. No files are extracted. This does not validate unrelated entries.
- For a domain-specific format use --trusted-reader /trusted/read.py. Supply an absolute path to a reviewed Python script outside the project. The helper invokes it with isolated Python in a temporary directory, passing the snapshot path as its only argument. Print a single JSON object with observed fields. Use the normal reopen or decode path, check meaningful content and signal read failures with a nonzero exit. The reader receives no expected values. Its working directory contains only the snapshot when it starts. Isolation here is for reproducibility and gives no security boundary.

The helper compares bytes before and after readback to catch changes during inspection. It accepts ordinary files up to 256 MB and limits JSON and selected ZIP content to 8 MB. A reader has 30 seconds. Use separate fresh runs for negative controls. For example, make the producer return success while writing an older value and verify that the check fails.

## Interpret the result

Exit 0 indicates a match for the selected fields. Exit 1 indicates a producer failure, absent output after completion, missing fields or differing values. Exit 2 requests review for incomplete execution evidence, an ambiguous action, stale output, unstable bytes or an unreadable result. Inspect field names and the producer status before attributing a cause.

A matching file does not prove which concurrent writer created it. Run one producer in a clean directory. Check the actual playback, visual rendering or later application session separately whenever the requested outcome depends on them.

## A separate verdict

Agree on the requested values and one protected field before producing the file, then reopen the new file. For a separate verdict, give the reviewer only the expected fields, the readback or its failure status, and this rule:

Compare every required value after reopening. Missing output or wrong fields are mismatches. Unreadable output needs review.
