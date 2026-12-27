"""Offline policy and partial recurrence tests."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

scripts = Path(__file__).resolve().parents[1]/'skills/verify/scripts'
sys.path.insert(0, str(scripts))
from observations import compare, unpack

bad = dict(first=0, second=0, saved=True)
fixed = dict(first=1, second=1, saved=True)
half = dict(fixed, first=0)
assert compare(bad, fixed, half)['status'] == 'review'
assert compare(bad, fixed, half, ['first'])['status'] == 'partial'
assert compare(bad, fixed, half, ['second'])['status'] == 'review'
assert compare(bad, fixed, dict(half, saved=False), ['first'])['status'] == 'review'
assert compare(bad, fixed, dict(half, saved=False), list(fixed))['status'] == 'violation'
assert compare(bad, fixed, dict(half, more=True), list(fixed))['status'] == 'review'
assert compare(fixed, fixed, half, list(fixed))['status'] == 'review'
for invalid in [None, 'first', [], [1], ['absent'], ['first','first']]:
    try:
        unpack(dict(probe='sample', values=fixed, required=invalid))
    except ValueError:
        continue
    raise AssertionError(invalid)

with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    repo = d/'project'
    subprocess.run(['git','init','-q',str(repo)],check=True)
    def save(name, values, required):
        path = d/name
        path.write_text(json.dumps(dict(probe='test',values=values,required=required)))
        return str(path)
    def cli(code, *args):
        p = subprocess.run([sys.executable,'-B',str(scripts/'recurrence.py'),str(repo),*args],
                           capture_output=True)
        assert p.returncode == code, (p.stdout,p.stderr)
        return json.loads(p.stdout)
    subprocess.run(['git','-C',str(repo),'-c','user.name=Test','-c','user.email=test@example.org',
                    'commit','-q','--allow-empty','-m','initial'],check=True)
    cli(0,'--learn',save('bad',bad,list(bad)),save('fixed',fixed,sorted(fixed)))
    for values,code,status in [(half,1,'partial'),(fixed,0,'held'),(bad,1,'returned'),
                               (dict(fixed,saved=False),1,'violation')]:
        row=cli(code,'--current',save('now',values,list(fixed)))['evidence'][0]
        assert row['status']==status
        if status=='partial':
            assert row['violated_fields']==row['matched_failure_fields']==['first']
    assert cli(2,'--current',save('missing',dict(first=0),list(fixed)))['evidence'][0]['status']=='review'
    assert cli(2,'--current',save('now',half,['first']))['evidence'][0]['status']=='not_exercised'
print('Partial and policy checks passed')
