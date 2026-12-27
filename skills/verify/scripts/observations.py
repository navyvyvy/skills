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

def compare(x, y, z, required=()):
    """Use the same decision for raw measurements and cached fingerprints."""
    result = replay(x, y, z)
    if x.keys() != y.keys() or y.keys() != z.keys():
        result.update(status='review', reason='incompatible observations')
    elif not result['observations']:
        result.update(reason='no measured change')
    else:
        drift = sorted(k for k in x if k not in result['observations']
                       and fingerprint(z[k]) != fingerprint(y[k]))
        if drift:
            result.update(status='review', changed_controls=drift)
    hits = [k for k, status in result['observations'].items() if status == 'returned']
    if hits and result['status'] == 'review':
        result['matched_failure_fields'] = hits
    if required and result['status'] == 'review' and not result.get('reason'):
        # Never escalate an incomplete comparison or an unexplained deviation.
        deviations = {k for k in y if fingerprint(z[k]) != fingerprint(y[k])}
        if deviations and deviations <= set(required):
            result['violated_fields'] = sorted(deviations)
            result['status'] = 'partial' if set(hits) == deviations else 'violation'
    return result


def required_fields(data):
    if not isinstance(data, dict) or 'required' not in data:
        return []
    fields = data['required']
    if (not isinstance(fields, list) or not fields
            or not all(isinstance(k, str) and k.strip() for k in fields)
            or len(set(fields)) != len(fields)
            or not set(fields) <= data['values'].keys()):
        raise ValueError('required must identify distinct measured fields')
    return sorted(fields)


def digest(value):
    return hashlib.sha256(fingerprint(value).encode()).hexdigest()

def read(path):
    if path.is_symlink() or path.stat().st_size>8000000:raise ValueError('invalid evidence file')
    return json.loads(path.read_text(encoding='utf-8-sig'))

def unpack(data):
    if isinstance(data,dict):
        if not isinstance(data.get('probe'),str) or not data['probe'].strip() or not isinstance(data.get('values'),dict):
            raise ValueError('provide a probe identifier and values')
        fields = required_fields(data)
        identity = ['required-v1', data['probe'], fields] if fields else data['probe']
        if 'after' in data:
            steps = data['after']
            if (not isinstance(steps, list) or not 1 <= len(steps) <= 12
                    or any(not isinstance(step, list) or not step
                           or not isinstance(step[0], str) or not step[0].strip()
                           or not all(isinstance(arg, (str, int)) for arg in step)
                           for step in steps)):
                raise ValueError('invalid action sequence')
            identity = ['after-v1', identity, steps]
        return digest(identity),data['values']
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
    controls = {digest(k):digest(x[k]) for k in x if digest(k) not in changes}
    case=dict(version=2,scope=digest(str(root)),probe=a,changes=changes,controls=controls)
    folder=store_dir(root)
    if folder.is_symlink():raise ValueError('unexpected symlink')
    folder.mkdir(exist_ok=True)
    key=digest(case)[:20]
    with (folder/(key+'.json')).open('x',encoding='utf8') as f:json.dump(case,f)
    return dict(case=key,measures=len(changes),status='recorded')

def check(root,current=None):
    folder=store_dir(root)
    if folder.is_symlink():raise ValueError('unexpected symlink')
    try:
        probe,values=unpack(current) if current is not None else (None,{})
    except (ValueError, KeyError, TypeError, AttributeError):
        return [dict(status='review', reason='incomplete current evidence')]
    required = [digest(k) for k in required_fields(current)]
    actual={digest(k):digest(v) for k,v in values.items()}
    local_names={digest(k):k for k in values}
    output=[]
    replacements=set()
    legacy={}
    for path in sorted(folder.glob('*.json')):
        record=dict(case=path.stem,status='review')
        try:
            case=read(path)
            if case['scope']!=digest(str(root)) or case['version'] not in (1,2) or digest(case)[:20]!=path.stem:raise ValueError()
            if case['probe']!=probe:
                record['status']='not_exercised'
            else:
                pairs = case['changes']
                if not isinstance(pairs, dict) or not pairs:
                    raise ValueError()
                controls = case['controls'] if case['version'] == 2 else {}
                if not isinstance(controls, dict) or controls.keys() & pairs.keys():
                    raise ValueError()
                before, after = controls.copy(), controls.copy()
                for k, pair in pairs.items():
                    if not isinstance(pair, list) or len(pair) != 2 or pair[0] == pair[1]:
                        raise ValueError()
                    before[k], after[k] = pair
                result = compare(before, after, actual, required)
                if case['version'] == 2:
                    replacements.add(digest(pairs))
                else:
                    legacy[path.stem] = digest(pairs)
                    result.update(status='review', reason='legacy case lacks controls, relearn this probe')
                for field in ('matched_failure_fields', 'changed_controls', 'violated_fields'):
                    if field in result:
                        result[field] = [local_names.get(k,k) for k in result[field]]
                result['observations'] = {local_names.get(k,k):v for k,v in result['observations'].items()}
                record.update(result)
        except (KeyError,ValueError,TypeError,OSError,AttributeError):pass
        output.append(record)
    return [row for row in output if legacy.get(row["case"]) not in replacements]
