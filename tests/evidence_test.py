"""Exercise absent measurements, shared change probes and file timing."""
from pathlib import Path
import json
import os
import runpy
import subprocess
import sys
import tempfile

SKILLS = Path(__file__).resolve().parents[1] / 'skills'
sys.path.insert(0, str(SKILLS/'verify/scripts'))
from boundaries import check
from outcome import verify, observation

audit = runpy.run_path(str(SKILLS/'reuse/scripts/check_trials.py'))['audit']
layout = runpy.run_path(str(SKILLS/'fit/scripts/check_layout.py'))['audit']


def rejected(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('invalid data accepted')


trial = dict(change=[10, 14], follow=['primary'], fixed={'independent': 10},
             before={'primary': 10, 'independent': 10}, after={'primary': 14, 'independent': 10})
assert audit(trial)['findings'] == {}
observed = dict(trial, before={**trial['before'], 'extra': 10, 'moving': 10},
                after={'primary': 10, 'independent': 14, 'extra': 10, 'moving': 17})
assert audit(observed)['findings'] == {
    'primary': 'missed_update', 'independent': 'exception_changed',
    'moving': 'unplanned_change', 'extra': 'unclassified_copy'}
assert audit(dict(trial, after={'primary': 11}))['findings'] == {
    'primary': 'wrong_result', 'independent': 'unchecked'}
assert audit(dict(trial, before={'primary': True, 'independent': 10}))['findings'] == {
    'primary': 'baseline_mismatch'}
rejected(audit, dict(trial, change=[1, 1.0]))
rejected(audit, dict(trial, follow=['independent']))
rejected(audit, dict(trial, after={'primary': float('nan')}))

rule = {'roles': {'control': {'insets': dict(left=10, top=10, right=30, bottom=60)}}}
item = dict(id='a', role='control', box=[60, 50, 60, 30])
screen = dict(view='tablet', bounds=[50, 40, 100, 100], items=[item], required_roles=['control'])
assert not layout([screen], rule)['findings']
compact = dict(view='phone', bounds=screen['bounds'], required_roles=['small'],
               items=[dict(item, role='small', box=[50, 40, 40, 20])])
assert not layout([screen, compact], {'roles': {**rule['roles'], 'small': {'width': 40}}})['findings']
shift = dict(screen, items=[dict(item, box=[60, 53, 60, 30])])
assert [f['problem'] for f in layout([shift], rule)['findings']] == ['inset', 'inset']
absent = dict(screen, view='phone', items=[])
findings = layout([screen, absent], rule)['findings']
assert [(f['view'], f['level']) for f in findings] == [('phone', 'unchecked')]
assert layout([dict(view='single', items=[item])], rule)['findings'][0]['level'] == 'unchecked'
rejected(layout, [screen], {'roles': {'control': {'insets': {'down': 2}}}})
rejected(layout, [dict(screen, required_roles='control')], rule)

a, b = 'a'*64, 'b'*64
for expected, values in [('stable', (None, a, a)), ('changed', (None, a, b)),
                         ('preexisting', (a, b, b)), ('missing', (None, None, None)),
                         ('late', (None, None, a)), ('unchecked', ('unknown', a, a))]:
    assert check(dict(zip(('before', 'completed', 'final'), values))) == expected
rejected(check, dict(before=None, completed='bad', final=b))
rejected(check, dict(before=None, completed=a))

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    for name in ['reuse/scripts/check_trials.py', 'verify/scripts/boundaries.py']:
        data = root/'invalid.json'
        data.write_text('{"duplicate": {}, "duplicate": {}}')
        proc = subprocess.run([sys.executable, '-B', SKILLS/name, data], capture_output=True)
        assert proc.returncode == 2 and b'duplicate' in proc.stderr
    marker = root/'marker'
    assert observation(marker) == 'unknown'
    (root/'marker.sha256').write_text('bad')
    assert observation(marker) == 'unknown'
    (root/'marker.sha256').write_text(a)
    assert observation(marker) == a
    (root/'marker.absent').touch()
    assert observation(marker) == 'unknown'
    if os.getenv('VERIFY_TYPESCRIPT'):
        ts = Path(os.environ['VERIFY_TYPESCRIPT'])
        script = root/'produce.mjs'
        for seq, boundary, status in [
            ('-11', 'stable', 'matched'), ('-22', 'stable', 'mismatch'),
            ('--1', 'late', 'review'), ('111', 'preexisting', 'review'),
            ('211', 'preexisting', 'review'), ('-21', 'changed', 'review'),
            ('-12', 'changed', 'mismatch'), ('---', 'missing', 'mismatch')
        ]:
            name = 'result'+seq+'.json'
            def put(n):
                return '' if n == '-' else f"await fs.writeFile('{name}', JSON.stringify({{x:{n}}}));"
            script.write_text(f"""import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const state = {{ready:true}};
async function publish() {{ {put(seq[1])} }}
{put(seq[0])}
await publish();
{put(seq[2]) if seq[2]!=seq[1] else ''}
assert.equal(state.ready,true);
""")
            report = verify(root, script.name, 'publish', name, {'x': 1}, ts)
            assert (report.get('boundary'), report['status']) == (boundary, status), report
        print('Live file boundary checks passed')
print('Shared trials, required roles, insets and timing checks passed')
