"""Check a real producer, stale paths, delayed work and independent readers."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

scripts=Path(__file__).resolve().parents[1]/'skills/verify/scripts'
sys.path.insert(0,str(scripts))
from outcome import object_data, readback, verify

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp).resolve()/'project'
    root.mkdir()
    z=root/'book.zip'
    with zipfile.ZipFile(z,'w') as archive:
        archive.writestr('item','approved')
    assert readback(z,{'item':'approved'},'zip',None)=={'item':'approved'}
    for data in [b'{"v":1,"v":2}',b'{"v":NaN}',b'[]']:
        try:
            object_data(data)
        except ValueError:
            continue
        raise AssertionError('invalid observation accepted')
    if os.getenv('VERIFY_TYPESCRIPT'):
        ts=Path(os.environ['VERIFY_TYPESCRIPT'])
        test=root/'save.mjs'
        def run(name, wanted, body, action='save', reader=None):
            test.write_text("""import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
async function save(){await fs.writeFile('"""+name+"""','{"x":1,"ok":true}')}
const state={ready:true};
assert.equal(state.ready,true);
"""+body)
            return verify(root,test.name,action,name,wanted,ts,reader=reader)
        normal="await save();"
        assert run('one',{'x':1},normal)['status']=='matched'
        assert run('one',{'x':1},"throw Error('must not run')")['executed'] is False
        assert run('two',{'x':True},normal)['different']==['x']
        assert run('three',{'missing':1},normal)['missing']==['missing']
        assert run('four',{'x':1},'save();')['status']=='review'
        assert run('five',{'x':1},normal+normal)['status']=='review'
        assert run('six',{'x':1},normal,action='other')['status']=='review'
        assert run('seven',{'x':1},"await Promise.resolve();",action='Promise.resolve')['status']=='mismatch'
        reader=root.parent/'reader.py'
        reader.write_text("import sys,pathlib\npathlib.Path(sys.argv[1]).write_text('changed')\nprint('{\"x\":1}')")
        assert run('eight',{'x':1},normal,reader=reader)['status']=='review'
        assert json.loads((root/'eight').read_text())['x']==1
        reader.write_text("import sys\nsys.exit(3)")
        assert run('nine',{'x':1},normal,reader=reader)['status']=='review'
        expected=root.parent/'expected.json'
        expected.write_text('{"x":1}')
        test.write_text(test.read_text().replace("'nine'","'ten'"))
        command=[sys.executable,'-B',str(scripts/'outcome.py'),str(root),'--trusted-test',test.name,
                 '--action','save','--artifact','ten','--expect',str(expected),'--typescript',str(ts)]
        assert json.loads(subprocess.check_output(command))['status']=='matched'
        assert subprocess.run(command,capture_output=True).returncode==2
        print('Outcome command, readers and fresh outputs passed')
print('JSON and ZIP checks passed')
