"""Use disposable projects to test direct reference selection and execution boundaries."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

scripts = Path(__file__).resolve().parents[1]/'skills/verify/scripts'
sys.path.insert(0,str(scripts))
from trace import scan, targets, execute, inspect_rules

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()/'project'
    root.mkdir()
    def put(name, text):
        p=root/name
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_text(text)
        return p
    def git(*args):
        subprocess.run(['git','-C',str(root),*args],check=True)
    git('init','-q')
    changed=put('app/menu.lua','local layout=require("app.layout")\nreturn layout.value\n')
    put('app/layout.lua','return {value=1}')
    put('app/list.lua','local l=require("app.layout")\nreturn l.value\n')
    put('app/screen.lua','local ui=require("app.menu")\nui.show()')
    put('app/unused.lua','local x=require("app.menu")\n-- x.show()\n')
    put('app/check_menu.lua','local m=require("app.menu")\nassert(m.x==2 and m.y==3)')
    put('app/check_fake.lua','-- local m=require("app.menu")\nassert(m.x==1)')
    git('add','.')
    git('-c','user.name=Test','-c','user.email=test@example.org','commit','-qm','initial')
    changed.write_text(changed.read_text()+'-- edit\n')
    result=scan(root,None)
    assert targets(result)==['app/check_menu.lua']
    group=result['files']['app/menu.lua']
    assert group['dependency'][0]['other_consumers']==['app/list.lua']
    assert [x['file'] for x in group['consumer']]==['app/screen.lua']
    assert execute(root,result,'node')[0]['status']=='review'
    adapter=Path(tmp)/'runner.py'
    adapter.write_text('import sys\nsys.exit(77)')
    assert execute(root,result,str(adapter))[0]['reason']=='unsupported harness'
    base=Path(tmp)/'fixed'
    (base/'app').mkdir(parents=True)
    for f in ['menu','layout','check_menu']:
        name='app/'+f+'.lua'
        (base/name).write_bytes((root/name).read_bytes())
    paths=[]
    for i,(x,y) in enumerate([(0,0),(2,3),(0,3)]):
        p=Path(tmp)/str(i)
        p.write_text(json.dumps(dict(probe='panel',values={'m.x':x,'m.y':y})))
        paths.append(p)
    assert inspect_rules(base,result,paths,None)['status']=='partial'
    (base/'app/check_menu.lua').write_text('assert(m.x==2 and m.y==3)\nassert(m.x==4)')
    assert inspect_rules(base,result,paths,None)['status']=='review'
    put('index.html','<script src="./lib.js?v=3"></script><!-- <script src="no.js"></script> -->')
    put('lib.js','export const f=1;')
    put('no.js','')
    put('tsconfig.json',json.dumps({'compilerOptions':{'rootDir':'src','outDir':'dist'}}))
    put('src/math.ts','export function add(a:number){return a+1}')
    put('tests/other.mjs','import {add} from "../dist/math.js"; // add(1)')
    put('tests/real.mjs','import {add as inc} from "../dist/math.js";\n'
        'import fs from "node:fs"; fs.writeFileSync("marker","called"); if(inc(1))process.exit(1)')
    put('tests/page.mjs','const html=readFileSync(new URL("../index.html",import.meta.url));')
    if os.getenv('VERIFY_TYPESCRIPT'):
        parser=Path(os.environ['VERIFY_TYPESCRIPT'])
        report=scan(root,['src/math.ts','index.html'],parser)
        assert targets(report)==['tests/page.mjs','tests/real.mjs']
        assert [a['file'] for a in report['files']['index.html']['dependency']]==['lib.js']
        assert not (root/'marker').exists()
        put('dist/math.js','export function add(a){return a+1}')
        put('package.json','{"type":"module"}')
        single=scan(root,['src/math.ts'],parser)
        assert execute(root,single,'node')[0]['status']=='failed'
        assert (root/'marker').exists()
        print('TypeScript, HTML, tests and trusted execution passed')
print('Direct path and scope checks passed')
