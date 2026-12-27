"""Compare matching checkpoints captured by live.cjs. Text changes need review."""
import json,sys
from pathlib import Path
from render_check import report

def compare(before,after):
    def index(rows):
        out={}
        for row in rows:
            key=(row['name'],row['width'],row['height'])
            if key in out:raise ValueError('duplicate checkpoint')
            out[key]=row
        return out
    a,b=index(before),index(after)
    if not a or a.keys()!=b.keys():return dict(status='review',issue='checkpoint sets differ or empty')
    results=[]
    for key,x in a.items():
        y=b[key]
        flags=[]
        if x.get('step')!=y.get('step'):flags.append('route changed')
        if x['lang']!=y['lang']:flags.append('locale changed')
        for field in ('missing','errors','blocked'):
            if x[field] or y[field]:flags.append(field)
        if x['cues']!=y['cues']:flags.append('copy changed')
        res=report([x['state']],[y['state']],[list(key[1:])],flags)
        results.append(dict(step=key[0],**res))
    states={r['status'] for r in results}
    return dict(status=next(k for k in ('drift','review','matched') if k in states),checkpoints=results)
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('python live_check.py BEFORE.json AFTER.json')
    result=compare(*(json.loads(Path(v).read_text(encoding='utf8')) for v in sys.argv[1:]))
    print(json.dumps(result,ensure_ascii=False))
    sys.exit({'matched':0,'drift':1,'review':2}[result['status']])
