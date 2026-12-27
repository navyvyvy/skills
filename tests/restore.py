"""Exercise the public command against a disposable repository."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

script = Path(__file__).resolve().parents[1]/'skills/verify/scripts/restore.py'
with tempfile.TemporaryDirectory() as tmp:
    repo = Path(tmp)/'project'
    repo.mkdir()
    def git(*args):
        return sp.check_output(['git', '-C', str(repo), *args]).decode().strip()
    git('init', '-q')
    data = repo/'value file'
    def save(text):
        data.write_text(text)
        git('add', '.')
        git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
            'commit', '-qm', 'sample')
        return git('rev-parse', 'HEAD')
    before = save('01')
    fix = save('11')
    probe = Path(tmp)/'read.py'
    source = """import json,pathlib,sys
x,y=pathlib.Path('value file').read_text()
print(json.dumps(dict(probe='pair', values=dict(value=x,control=y))))
"""
    probe.write_text(source)
    def run(code, rev=fix, filename=data.name, learn=False):
        args = [sys.executable, '-B', str(script), str(repo), '--fix', rev,
                '--trusted-probe', str(probe), '--files', filename]
        proc = sp.run(args+(['--learn'] if learn else []), capture_output=True)
        report = json.loads(proc.stdout)
        assert proc.returncode == code and report['status'] == ['held','returned','review'][code], report
        return report
    data.write_text('dirty')
    run(0)
    cache = repo/'.git/verify-regressions'
    assert data.read_text() == 'dirty' and not cache.exists()
    run(2, before)
    run(2, filename='../value file')
    run(2, filename='absent')
    save('01')
    run(1)
    save('12')
    assert run(2, learn=True)['changed_controls'] == ['control']
    assert not cache.exists()
    save('21')
    run(2)
    probe.write_text(source.replace("value=x","value=1"))
    assert run(2)['reason'] == 'no measured change'
    probe.write_text(source.replace("value=x","value=str(pathlib.Path.cwd())"))
    assert run(2)['reason'] == 'unstable measurement'
    probe.write_text(source.replace("probe='pair'","probe=x"))
    run(2)
    probe.write_text(source)
    save('11')
    assert run(0, learn=True)['cache']['measures'] == 1
    assert len(list(cache.glob('*.json'))) == 1
    print('restore checks passed')
