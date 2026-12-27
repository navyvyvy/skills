# Recover missing measurements from Git

Use this when you know which change fixed a symptom but have no saved before and after captures. First follow [history checks](recurrence.md) to find the fix. Review the patch, its parent and the affected workflow. Confirm which outcome was intended. A commit message alone cannot establish that.

Choose the smallest existing deterministic check that works on all three revisions. Adapt it once in a trusted Python file outside the project. Pass the tracked inputs it needs, including dependencies. Keep the same action, environment and field meanings across runs. Include controls such as an existing preference that must survive a default change.

~~~sh
python -B scripts/restore.py ROOT --fix abc1234 --files config.json --trusted-probe /trusted/read_config.py
~~~

For a configuration check the probe could contain this code.

~~~python
import json
from pathlib import Path
import sys

config = json.loads((Path(sys.argv[1]) / "config.json").read_text(encoding="utf8"))
print(json.dumps({"probe": "editor-defaults-v1", "values": {
    "padding": config["padding"], "alignment": config["alignment"]
}}))
~~~

The probe receives a temporary folder as its working directory and first argument. Write one JSON object to stdout or emit a complete Verify browser capture. A config check proves only the stored setting. For a layout claim, measure the rendered component. If the old interface is incompatible, report the gap.

## Boundaries

- Use a trusted local repository and a reviewed probe. Temporary copies protect the checkout from ordinary writes. They provide no security sandbox. The probe inherits host access. Inspect any historical code it would run. Avoid installs, external services and side effects.
- Use Python 3.10+ and Git. Supply a single-parent fix hash and up to 64 ordinary files totaling at most 32 MB per revision. Each run gets raw Git blobs at the same paths, without checkout filters, symlinks or dependencies installed. Allow 30 seconds per probe call.
- The parent, fix and HEAD are each measured twice in fresh folders. Uncommitted changes are excluded. Verify the actual working result separately before claiming completion.
- Exit 0 means the measured change held and controls stayed stable. Exit 1 means a full return or a [partial return or violation of an explicit rule](recurrence.md) in a reviewed probe. Exit 2 means review. Inspect individual fields for partial returns, drift or missing evidence. Rerun the real workflow to establish impact.
- No cache by default. After confirming the history and measurements, append `--learn` to save the changed fields and stable controls for [later checks](recurrence.md) on any result except review. Duplicate records are refused.

Use [source inference](rules.md) with --infer to derive independent requirements from reviewed fixed files without a manual list.
