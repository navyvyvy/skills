def compare(old,new,epsilon=1):
    hits=[]
    def note(key,kind,left,right):
        hits.append(dict(control=key,reason=kind,before=left,after=right))
    if old['width']!=new['width']:raise ValueError('different viewport')
    for key,b in old['rows'].items():
        a=new['rows'].get(key)
        if not a:
            note(key,'missing',True,False)
            continue
        if any(abs(i-j)>=1 for i,j in zip(a['pad'],b['pad'])):note(key,'padding',b['pad'],a['pad'])
        for k in ('edge','clip','outsideLabel'):
            if a[k]>b[k]+epsilon:note(key,k,b[k],a[k])
        for axis in ('dx','dy'):
            if a[axis] is not None and b[axis] is not None and abs(b[axis]-a[axis])>epsilon:note(key,axis,b[axis],a[axis])
        if b['lines'] and not a['lines']:note(key,'text missing',True,False)
        if set(a['overlap'])-set(b['overlap']):note(key,'overlap',b['overlap'],a['overlap'])
    return hits

def report(baseline,current,sizes,missing):
    if not sizes or len(baseline)!=len(current) or len(current)!=len(sizes):raise ValueError('incomplete comparison')
    checks=[];review=list(missing)
    for dims,b,a in zip(sizes,baseline,current):
        if not b['rows'] or b['duplicates'] or a['duplicates']:review.append([dims,'empty or ambiguous reference'])
        new=sorted(set(a['rows'])-set(b['rows']))
        if new:review.append([dims,'new controls',new])
        checks.append(dict(size=dims,count=len(b['rows']),findings=compare(b,a)))
    return dict(status='drift' if any(x['findings'] for x in checks) else 'review' if review else 'matched',measurements=checks,review=review)
