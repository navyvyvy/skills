"""Offline regression and history isolation tests using disposable repositories."""
import json,subprocess,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/verify/scripts'))
import recurrence as rec
from observations import learn,check,replay,store_dir

def setup(path):
    path.mkdir(parents=True)
    def git(*args):
        subprocess.run(['git','-C',str(path),'-c','user.email=demo@example.invalid','-c','user.name=Demo',
                        '-c','commit.gpgSign=false','-c','core.hooksPath=disabled-hooks',*args],
                        check=True,stdout=subprocess.DEVNULL)
    git('init','-q')
    for word in ['Clipped','Centered']:
        (path/'panel.js').write_text("const caption = '"+word+"';\n")
        git('add','panel.js')
        git('commit','-q','-m','Update caption')

def log(file,root,words):
    with file.open('w',encoding='utf8') as f:
        print(json.dumps(dict(type='session_meta',payload=dict(cwd=str(root)))),file=f)
        for role,text in words:
            print(json.dumps(dict(type='response_item',payload=dict(role=role,type='message',
                content=[dict(type='input_text',text=text)]))),file=f)

with tempfile.TemporaryDirectory() as folder:
    base=Path(folder).resolve()
    a,b=base/'a/site',base/'b/site'
    setup(a);setup(b)
    one,two=base/'a.jsonl',base/'b.jsonl'
    log(one,a,[('user','간격이 이상해'),('user','간격이 이상해!'),('assistant','외부 오류'),('user','간격 수정해줘')])
    log(two,b,[('user','외부 오류'),('user','외부 문제')])
    (a/'panel.js').write_text("const caption = 'Clipped';\n")
    result=rec.inspect(a,[],[one,two])
    assert result['feedback_records']==2 and result['repeated_terms']['간격']==2
    assert '외부' not in result['repeated_terms']
    assert result['files'][0]['status']=='candidate'
    assert rec.inspect(b,[],[one])['feedback_records']==0
    assert rec.inspect(a,['../site/panel.js'],[])['files'][0]['status']=='review'
    assert list(rec.messages(a,[two]))==[]
    assert not rec.compare(["const item = 'https://example.org';"],["menu.href = 'https://example.org';"],
        [('abc',["let link = 'https://example.org';"],["const item = 'https://example.org';"])],{})['matches']
    def sample(dx,other='stable',label='layout'):
        return dict(probe=label,values=dict(offset=dx,other=other))
    old,fixed=sample(5),sample(0)
    learn(a,old,fixed)
    assert not check(b,old)
    assert check(a,old)[0]['status']=='returned'
    assert check(a,fixed)[0]['status']=='held'
    drift = check(a,sample(0,'new issue'))[0]
    assert drift['status']=='review' and drift['changed_controls']==['other']
    partial = check(a,sample(5,'new issue'))[0]
    assert partial['status']=='review' and partial['matched_failure_fields']==['offset']
    for values in [dict(offset=0),dict(offset=0,other='stable',extra=True)]:
        assert check(a,dict(probe='layout',values=values))[0]['status']=='review'
    assert check(a,sample(1))[0]['status']=='review'
    assert check(a,sample(5,label='elsewhere'))[0]['status']=='not_exercised'
    assert check(a)[0]['status']=='not_exercised'
    assert replay(dict(x=1,y=2),dict(x=0,y=0),dict(x=1,y=0))['status']=='review'
    assert replay(dict(x=1),dict(x=0),{})['status']=='review'
    assert replay(dict(x=1),dict(x=1),dict(x=1))['status']=='review'
    assert replay(dict(x=False),dict(x=True),dict(x=0))['status']=='review'
    for left,right in [(old,old),(old,sample(0,label='other'))]:
        try:learn(a,left,right)
        except ValueError:pass
        else:raise AssertionError('incompatible evidence was stored')
    try:learn(a,old,fixed)
    except FileExistsError:pass
    else:raise AssertionError('existing evidence was overwritten')
    entry=next(store_dir(a).glob('*.json'))
    assert 'stable' not in entry.read_text() and 'layout' not in entry.read_text()
    import json
    from observations import digest
    v1 = json.loads(entry.read_text())
    del v1['controls']
    v1['version'] = 1
    prior = entry.with_name(digest(v1)[:20]+'.json')
    prior.write_text(json.dumps(v1))
    assert len(check(a,fixed))==1
    entry.unlink()
    assert check(a,fixed)[0]['status']=='review'
    learn(a,old,fixed)
    assert check(a,fixed)[0]['status']=='held' and prior.exists()
    prior.unlink()
    entry.write_text('{}')
    assert check(a,old)[0]['status']=='review'
print('History and measurement checks passed')
