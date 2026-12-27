# Did a reported issue return?

Keep separate records for each project. First identify the symptom, the affected workflow and the exception that must stay unchanged. Find the original fix or a known bad observation. A repeated word is a lead. A matching old source edit is a reason to rerun a check. Only a fresh measurement can show that the observed symptom returned.

If a known fix lacks captures, [measure its parent, the fix and committed HEAD](restore.md) before classifying the symptom.

## Find leads

Run from the Verify skill directory with Python 3.10+ and Git. Use the top level of a trusted checkout.

~~~sh
python -B scripts/recurrence.py ROOT
python -B scripts/recurrence.py ROOT --recent 3 --path src/panel.js
python -B scripts/recurrence.py ROOT --sessions LOCAL_SESSION_FILE
~~~

The default compares tracked worktree changes with HEAD. For committed changes include --recent N to compare against HEAD~N, including worktree changes. Narrow large changes with repeated --path arguments. The scanner checks up to 60 preceding file commits by default. It looks for replaced lines returning together, earlier URL literals and certain retired labels. It does not follow renames or establish why a commit changed a line. A deliberate rollback or stricter test can look similar. Untracked files, some binary or large files and rewritten implementations need separate inspection.

Use --sessions only when the user has requested local history analysis. Prefer the smallest relevant file set. A directory searches rollout-*.jsonl recursively. The optional reader accepts session_meta with a matching absolute cwd and response_item user input_text messages. It filters duplicate normalized messages and some sensitive patterns. Reports include local term counts, file names and candidate tests. Terms may be noisy or sensitive. Keep results local. These counts are distinct messages, not distinct defects or support tickets. Do not copy private feedback into a repository, issue or release. The scanner never executes candidate tests.

For each relevant lead, read the test and confirm that it exercises the reported symptom. Use a reviewed test on a disposable copy or the [local web workflow](local-web.md). If no evidence is available, report the missing check. A previous green run alone does not resolve it.

## Remember and compare a measured regression

Capture the same scenario on a reviewed faulty version and its accepted fix. Use the same viewport, application state and input. Keep the run isolated so that unrelated changes are not learned as part of the symptom. Use the same stable project root for the two commands below.

~~~sh
python -B scripts/recurrence.py ROOT --learn broken.json fixed.json
python -B scripts/recurrence.py ROOT --current current.json
~~~

The input can be a complete capture from live.cjs or a JSON object from another reviewed measurement. Example for an independent observation

~~~json
{"probe":"preferences / small viewport / alignment","values":{"labelOffset":4,"enabled":true}}
~~~

Give each probe a descriptive identifier that includes relevant inputs. Include the outcome and its protected neighbors. Keep volatile timestamps and unrelated details out of the probe. Each unchanged field acts as a control. A change in the set of fields requires review.

If an offset was fixed from 4 to 0, a current offset of 4 means returned and 0 means held, provided enabled also stayed true. If enabled changes, inspect changed_controls. When only some evidence points back to the failure, matched_failure_fields lists the matching observations. Count the case once. A review result does not establish a regression.

Records created before v0.9.1 lack the control fingerprints. Inspect their field results and rerun --learn with the original pair or recover the pair with [restore](restore.md). A new record with the same probe and identical changed fields and values takes precedence over its older format. Both files remain on disk. Hashes cannot authenticate evidence or protect guessable values.

Only --learn writes a case. It creates an exclusive file under the checkout's Git metadata directory in verify-regressions. It stores fingerprints of the root, probe, keys and observed values including controls. It does not store raw messages or modify tracked files. Existing records are never replaced. A changed checkout path, worktree or different probe does not inherit a result. --current checks stored cases automatically. Inspect unrelated changes separately even when an old symptom held.

Exit 1 indicates returned, partial or violation. Exit 2 means review or incomplete coverage, including a source-only scan, another unvisited case, or outstanding tracked changes. Exit 0 indicates a recorded case or matching evidence with no outstanding change to review. Never describe a clean observation as proof that the whole application is regression-free.

## When only part of a fix returns

Before inspecting the candidate, find a rule that independently binds each relevant result. Cite the approved wording, shared constant or test in your report. Only mark fields whose fixed value is still required exactly. An old screenshot, a correlated measurement or a value allowed to vary within a range is insufficient. Leave uncertain fields unmarked. For an approved change, update the scenario and its baseline first.

For a reviewed object probe, supply the same optional required list on all captures. The list is part of the probe identity. Omit it to retain the conservative comparison. Relearn the baseline if the list changes.

~~~json
{"probe":"two independent offsets","values":{"left":8,"right":8,"enabled":true},"required":["left","right"]}
~~~

Suppose the old offsets were both 0 and each must now equal 8. With enabled unchanged, 0 and 8 is partial, 0 and 0 is returned, and 6 and 8 is violation. A changed unmarked control, incomplete field set or unknown deviation keeps the mixed case under review. A simultaneous new rule breach and partial return yields one violation with matching failure fields listed separately. Without a measurable before and after difference, no regression is confirmed.

Use the reviewed probe for both Git recovery and saved checks. Raw browser captures retain conservative comparison. Report the actual scope measured, especially when a source value stands in for an interaction.
