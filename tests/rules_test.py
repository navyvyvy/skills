"""Test exact targets and conservative rejection without project code."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

scripts = Path(__file__).resolve().parents[1]/'skills/verify/scripts'
sys.path.insert(0,str(scripts))
from rules import decide, extract

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    lua = root/'check.lua'
    lua.write_text('-- assert(view.x==25)\nassert(active(s,"a") and view.x==8 and view.y==9)\n'
                   'assert(view.x==12)\nassert(view.y==44 or view.y==9)\n')
    pair = [{'probe':'panel','values':{'view.x':x,'view.y':y}} for x,y in [(1,2),(8,9),(1,9)]]
    assert decide(pair,extract(lua))['status']=='review'
    rows = list(extract(lua,lines=[2,2]))
    assert decide(pair,rows)['status']=='partial'
    assert decide(pair,rows[:1])['status']=='review'
    assert decide(pair,[])['status']=='review'
    assert decide(pair,[dict(row,key=row['key'][5:]) for row in rows])['status']=='review'
    assert decide(pair,[dict(row,value=True) for row in rows])['status']=='review'
    assert decide(pair[:2]+[dict(pair[2],probe='elsewhere')],rows)['status']=='review'
    captures = [root/str(i) for i in range(3)]
    for path,data in zip(captures,pair):
        path.write_text(json.dumps(data))
    def cli(code,*args):
        proc=subprocess.run([sys.executable,'-B',str(scripts/'rules.py'),*map(str,captures),*args],
                            capture_output=True)
        assert proc.returncode==code,proc.stderr
        return json.loads(proc.stdout)
    assert cli(1,'--source',lua,'--lines','2','2')['required']==['view.x','view.y']
    assert cli(2,'--source',lua)['conflicts']==['view.x']
    lua.write_text('--[[\nassert(view.x==8 and view.y==9)\n]]')
    assert cli(2,'--source',lua)['status']=='review'
    js = root/'test.ts'
    js.write_text("throw Error('must never run');\nconst view = {x: 8, en: {x: 0}};\n"
                  "assert.strictEqual(view.y, 9);\n// assert.equal(view.x, 70);\n")
    assert cli(2,'--source',js)['status']=='review'
    if os.getenv('VERIFY_TYPESCRIPT'):
        flags=['--source',js,'--typescript',os.environ['VERIFY_TYPESCRIPT']]
        report=cli(1,*flags)
        assert report['status']=='partial' and report['evidence']['view.x'][0]['line']==2
        for tail in ('assert.equal(view.y, 10);','assert.equal(view.y, dynamic);','???'):
            js.write_text("const view={x:8,y:9};\n"+tail)
            assert cli(2,*flags)['status']=='review'
        print('JS/TS extraction passed')
print('Rule inference checks passed')
