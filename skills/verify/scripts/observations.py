"""Project-local cache of measured differences. Never runs stored commands."""
from pathlib import Path
import hashlib,json,subprocess

def fingerprint(value):
    return json.dumps(value,sort_keys=True,allow_nan=False,ensure_ascii=False)

def replay(broken,fixed,current):
    if not all(isinstance(x,dict) for x in (broken,fixed,current)):raise ValueError('expected objects')
    keys={k for k in broken.keys()&fixed.keys() if fingerprint(broken[k])!=fingerprint(fixed[k])}
    results={}
    for k in sorted(keys):
        if k not in current:results[k]='missing'
        elif fingerprint(current[k])==fingerprint(broken[k]):results[k]='returned'
        elif fingerprint(current[k])==fingerprint(fixed[k]):results[k]='held'
        else:results[k]='different'
    flags=set(results.values())
    status='returned' if flags=={'returned'} else 'held' if flags=={'held'} else 'review'
    if broken.keys()!=fixed.keys():status='review'
    return dict(status=status,observations=results)

def digest(value):
    return hashlib.sha256(fingerprint(value).encode()).hexdigest()

def read(path):
    if path.is_symlink() or path.stat().st_size>8000000:raise ValueError('invalid evidence file')
    return json.loads(path.read_text(encoding='utf-8-sig'))

def unpack(data):
    if isinstance(data,dict):
        if not isinstance(data.get('probe'),str) or not data['probe'].strip() or not isinstance(data.get('values'),dict):
            raise ValueError('provide a probe identifier and values')
        return digest(data['probe']),data['values']
    if not isinstance(data,list) or not data:raise ValueError('missing measurements')
    values={};route=[]
    for row in data:
        state=row['state']
        if not state['rows'] or state['duplicates'] or any(row[k] for k in ('errors','blocked','missing')):
            raise ValueError('incomplete capture')
        k=fingerprint([row['name'],row['width'],row['height'],row['lang']])
        if k in route:raise ValueError('duplicate checkpoint')
        route.append(k)
        for selector,v in state['rows'].items():
            for attr in ('pad','dx','dy','edge','clip','outsideLabel','lines','overlap'):
                values[fingerprint([k,selector,attr])]=v[attr]
        for selector,v in row.get('cues',{}).items():values[fingerprint([k,selector,'cue'])]=v
    return digest([route,[{k:v for k,v in row.get('step',{}).items() if k!='source'} for row in data]]),values

def store_dir(root):
    location=subprocess.check_output(['git','--no-optional-locks','-C',str(root),'rev-parse','--absolute-git-dir'],timeout=10)
    return Path(location.decode().strip()).resolve()/'verify-regressions'

def learn(root,broken,fixed):
    a,x=unpack(broken);b,y=unpack(fixed)
    if a!=b or not x or x.keys()!=y.keys():raise ValueError('incompatible probes, controls or checkpoints')
    changes={digest(k):[digest(x[k]),digest(y[k])] for k in x if fingerprint(x[k])!=fingerprint(y[k])}
    if not changes:raise ValueError('no differentiating observation')
    case=dict(version=1,scope=digest(str(root)),probe=a,changes=changes)
    folder=store_dir(root)
    if folder.is_symlink():raise ValueError('unexpected symlink')
    folder.mkdir(exist_ok=True)
    key=digest(case)[:20]
    with (folder/(key+'.json')).open('x',encoding='utf8') as f:json.dump(case,f)
    return dict(case=key,measures=len(changes),status='recorded')

def check(root,current=None):
    folder=store_dir(root)
    if folder.is_symlink():raise ValueError('unexpected symlink')
    probe,values=unpack(current) if current is not None else (None,{})
    actual={digest(k):digest(v) for k,v in values.items()}
    local_names={digest(k):k for k in values}
    output=[]
    for path in sorted(folder.glob('*.json')):
        record=dict(case=path.stem,status='review')
        try:
            case=read(path)
            if case['scope']!=digest(str(root)) or case['version']!=1 or digest(case)[:20]!=path.stem:raise ValueError()
            if case['probe']!=probe:
                record['status']='not_exercised'
            else:
                x,y=zip(*case['changes'].values())
                fields=list(case['changes'])
                result=replay(dict(zip(fields,x)),dict(zip(fields,y)),actual)
                result['observations']={local_names.get(k,k):v for k,v in result['observations'].items()}
                record.update(result)
        except (KeyError,ValueError,TypeError,OSError,AttributeError):pass
        output.append(record)
    return output
