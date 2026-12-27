"""Run only disposable fixtures. No network or external project."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

scripts=Path(__file__).resolve().parents[1]/'skills/verify/scripts'
sys.path.insert(0,str(scripts))
from record import lua_source, record, summarize

text=lua_source('local x={}\nopen("left")\nassert(x.left==3 and x.right==4)')
assert text.count('__verify_read(')==3 and 'open("left")' in text
assert 'if x then a() end' in lua_source('if x then a() end')
assert summarize([],0,'empty')['status']=='review'
assert summarize([dict(event='start',step=['wait'],id=1,line=1,awaited=True)],0,'test')['async_calls'][0]['status']=='await_incomplete'

if os.getenv('VERIFY_TYPESCRIPT'):
    parser=Path(os.environ['VERIFY_TYPESCRIPT'])
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp).resolve()
        subprocess.run(['git','init','-q',str(root)],check=True)
        (root/'lib.mjs').write_text('export async function save(){await Promise.resolve();return 4}')
        test=root/'state.test.mjs'
        header="""import assert from 'node:assert/strict';
import {save} from './lib.mjs';
let n=0;
const app={get value(){return ++n}};
const delay=()=>new Promise(resolve=>setTimeout(resolve,12));
const never=()=>new Promise(()=>{});
"""
        def run(code):
            test.write_text(header+code)
            result=record(root,test.name,parser)
            assert test.read_text()==header+code
            return result
        a=run('await delay();const x=await save();assert.equal(app.value,1);assert.equal(app.value,2);')
        assert a['status']=='recorded' and a['changes'][0]['after']==2 and len(a['async_calls'])==2,a
        assert a['checkpoints'][0]['after']==[['delay'],['save']]
        for code,status in [('delay();','late_signal'),('never();','no_settlement_signal'),
                            ('Promise.resolve();','signal_before_return')]:
            a=run(code+'assert.equal(app.value,1);')
            assert a['code']==0 and a['status']=='review' and a['async_calls'][0]['status']==status,a
        a=run("await Promise.reject(Error('fixture'));")
        assert a['status']=='failed' and a['async_calls'][0]['status']=='await_incomplete'
        a=run("await save();assert.equal(app.value,2);")
        assert a['status']=='failed'
        run("if(false)delay();await save();assert.equal(app.value,1);")
        out=root/'record.json'
        cmd=[sys.executable,'-B',str(scripts/'record.py'),str(root),'--trusted-change','lib.mjs',
             '--typescript',str(parser),'--output',str(out)]
        subprocess.run(cmd,check=True)
        result=json.loads(out.read_text())['runs'][test.name]
        assert result['checkpoints'][0]['after']==[['save']]
        assert subprocess.run(cmd,capture_output=True).returncode==2
        print('Recording, completion, single evaluation and change discovery passed')
