"""Read-only project-local history triage. A source match alone is not a reproduced bug."""
import argparse,collections,difflib,json,re,subprocess
from pathlib import Path
from observations import learn,check,read

def git(root,*args):
    return subprocess.check_output(['git','--no-pager','--no-optional-locks','--literal-pathspecs',
        '-C',str(root),*args],timeout=45)

def messages(root,files):
    seen=set()
    for file in files:
        if file.is_symlink() or not file.is_file():continue
        with file.open('rb') as f:
            try:
                meta=json.loads(f.readline(256000))
                if meta.get('type')!='session_meta':continue
                cwd=Path(meta['payload']['cwd'].removeprefix('\\\\?\\'))
                if not cwd.is_absolute() or cwd.resolve()!=root:continue
            except (ValueError,KeyError,TypeError,AttributeError,OSError):continue
            for raw in f:
                if len(raw)>150000:continue
                if not any(k in raw[:1024] for k in (b'"user"',b'"session_meta"',b'"turn_context"')):continue
                try:row=json.loads(raw)
                except ValueError:continue
                if not isinstance(row,dict):continue
                if row.get('type')=='session_meta':break
                p=row.get('payload',{})
                if row.get('type')=='turn_context' and isinstance(p,dict) and p.get('cwd'):
                    if Path(p['cwd'].removeprefix('\\\\?\\')).resolve()!=root:break
                if row.get('type')!='response_item' or not isinstance(p,dict) or p.get('role')!='user' or p.get('type')!='message':continue
                if not isinstance(p.get('content'),list):continue
                text=' '.join(v.get('text','') for v in p.get('content',[]) if isinstance(v,dict) and v.get('type')=='input_text').strip()
                if not text or len(text)>1200 or text.startswith(('<','# AGENTS',chr(96)*3)):continue
                if re.search(r'https?://|@|[\\/]|\b(?:token|password|secret|api.key)\b|비밀번호',text,re.I):continue
                key=re.sub(r'[\W_]+','',text.casefold())
                if len(key)<4 or key in seen:continue
                seen.add(key)
                yield text

complaint=re.compile(r'안\s*(?:되|돼|하|나|맞|열|보)|[않못]|없|이상|고쳐|수정|문제|오류|잘못|어색|불편|사라|이전|다시|버벅|끊|떨어|가까|맞춰|여전히|구려|깨지|밀려|틀리|불일치|중복|짤리|잘리|(?:broken|missing|wrong|again|still|regression|fails?|incorrect|fix|lost)\b',re.I)
stop=set('이거 이게 이건 그냥 지금 여기 그거 저거 같은 이걸 좀더 저게 다른 다시 그러면 하는 하면 있고 있는 해야 진짜 계속 그럼 아니 이런 이거는 근데 그리고 해줘 이것 저것 거야 이번 너무 되는 일단 했어 해서 어떤 아니야 보고 내가 되어 같이 이거랑 뭐야 이거를 이쪽 the it is this that not should when with for you and are please after still again from has was can does have fix'.split())
stop.update('는데 는거 수정 이렇게 저렇게 그렇게 렇게 으면 그렇 대로 스트 은데 한번 는지 는게 해결 배포 문제 오류 걸리 걸리는지 고쳐 고쳐봐 디서 아서 어디 어디서 찾아 찾아서 쳐봐 해서 되는 되어 다고 저런 이런 하자 라고 많아 다시 그러니 이러면 는건 하는거 어야 해봐 하지 이게 안되는 아니야 이것도 어떤 이거 해달라 충분히 해야지 잘못 했던 안됨 안되 이것 아직 필요 해주 하는데 했는데 하는게 확인 아닌 고쳐줘 고쳐야 있잖아 도록 해도 해야하 뭔가 되는지 맞는 보고 되는거 이제 기존 있음 이거지 거같 같아 하는지 하는것 싶어 한다 되게'.split())
def topics(texts):
    by=collections.defaultdict(set)
    for i,msg in enumerate(texts):
        if not complaint.search(msg):continue
        for w in re.findall(r'[가-힣]{2,}|[a-z][a-z-]{2,}|\d+초',msg.casefold()):
            w=re.sub(r'(?<=[가-힣])(?:으로|에서|하고|까지|이랑|쪽|라는|이나|은|는|을|를|이|가|도|랑|에|만)$','',w)
            if len(w)<2 or w in stop:continue
            by[w].add(i)
            if re.fullmatch('[가-힣]{3,}',w):
                by[w[:2]].add(i)
                if w[-2:] not in stop and w[-2:] in {'간격','여백','정렬','누락','높이','속도','재생','화질','소리','크기','글자','위치','색상','저장','전환','설정','입력','시작','선택','취소','간격','크기'}:
                    by[w[-2:]].add(i)
    return {k:len(v) for k,v in by.items() if len(v)>=2 and k not in stop}

def tokens(s):return set(re.findall(r'[a-z_]\w{3,}|[가-힣]{2,}',s.casefold()))
def literal(s):
    if not re.match(r"^[\w.-]+\s*[:=]\s*['\"]",s):return set()
    return set(re.findall(r"""['"]([가-힣 ]{2,40}|[a-zA-Z][a-zA-Z ]{3,40})['"]""",s))
def useful(s):return len(s)>=10 and not s.startswith(('//','/*','*','# ','-- ','<!--')) and (bool(tokens(s)) or s.count(',')>=3)

def diff_log(root,head,name,limit):
    data=git(root,'log','--no-ext-diff','--no-textconv','--no-renames','--no-color',
        '--format=@CASE %H','--unified=0','-n',str(limit),head,'--',name)
    minus=[];plus=[];commit=''
    for s in data.decode('utf8','replace').splitlines()+['@@ ']:
        if s.startswith(('@CASE ','@@ ','diff --git ')):
            if commit and minus and plus:yield commit,minus,plus
            minus=[];plus=[]
            if s.startswith('@CASE '):commit=s.split()[1]
        elif s.startswith('-') and not s.startswith('--- '):minus.append(s[1:].strip())
        elif s.startswith('+') and not s.startswith('+++ '):plus.append(s[1:].strip())

def compare(before,after,history,repeat):
    old=collections.Counter(x.strip() for x in before)
    new=collections.Counter(x.strip() for x in after)
    removed=set(old-new);inserted=set(new-old)
    found={};near=[]
    def canonical(line):
        if not re.search(r'[\x22\x27]',line):
            return re.sub(r'(?<=\d)_(?=\d)','',line)
        return line
    by_code=collections.defaultdict(set)
    for line in inserted:
        if useful(line):by_code[canonical(line)].add(line)
    def links(line):
        return set(re.findall(r'https?://[^\s\x22\x27]+',line))
    prior_urls={url for s in old for url in links(s)}
    addresses={s:links(s)-prior_urls for s in inserted if links(s)-prior_urls}
    labels={s:literal(s) for s in inserted if literal(s)} if repeat else {}
    for commit,minus,plus in history:
        displaced=removed.intersection(plus)
        if addresses:
            past={url for l in minus for url in links(l)}-{url for l in plus for url in links(l)}
            for s,values in addresses.items():
                if past.intersection(values) and any(links(t) and tokens(t)&tokens(s) for t in removed):
                    found.setdefault(s,(commit,'previous_url'))
        for s in {s for t in minus for s in by_code.get(canonical(t),())}:
            if not useful(s) or old[s] or not displaced:continue
            if any(useful(t) and (tokens(t)&tokens(s) or difflib.SequenceMatcher(None,t,s).ratio()>=.48 or (s.startswith('},') and t.startswith('},'))) for t in displaced):
                found.setdefault(s,(commit,'reversed_edit'))
        if labels:
            retired={v for s in minus for v in literal(s) if any(k in v.lower() for k in repeat)}-{v for l in plus for v in literal(l)}
            for s,values in labels.items():
                if retired.intersection(values) and any(literal(t) and tokens(t)&tokens(s) for t in removed):
                    found.setdefault(s,(commit,'retired_wording_candidate'))
        if any(useful(t) for t in displaced):near.append(commit)
    details=[]
    for n,line in enumerate(after,1):
        s=line.strip()
        if s in found:
            commit,kind=found.pop(s)
            details.append(dict(line=n,change=commit[:12],kind=kind))
    return dict(status='candidate' if details else 'review' if near else 'unproven',matches=details,
                changed_prior_edits=list(dict.fromkeys(near))[:5])

def related_tests(root,terms):
    # Return candidate locations only. Do not execute tests or commands from history.
    if not terms:return []
    paths=git(root,'ls-files','-z').decode().split(chr(0))
    tests=[]
    for name in paths:
        if not re.search(r'(^|[./_-])(tests?|spec|checks?|e2e)([./_-]|$)',name,re.I):continue
        p=root/name
        if p.suffix not in ('.js','.ts','.mjs','.cjs','.py','.lua','.tsx','.cs','.go','.rs'):continue
        if p.is_symlink() or not p.resolve().is_relative_to(root) or not p.is_file() or p.stat().st_size>400000:continue
        tests.append((name,p))
    hits=[]
    for name,p in tests[:350]:
        data=p.read_text(encoding='utf-8-sig',errors='replace').casefold()
        overlap=[w for w in terms if w in data]
        if overlap:hits.append(dict(path=name,terms=overlap[:6]))
    return sorted(hits,key=lambda h:-sum(terms[w] for w in h['terms']))[:12]

def inspect(root,paths,records,limit=60,snapshot=None,recent=0):
    root=root.resolve(strict=True)
    if git(root,'rev-parse','--show-prefix').strip():raise ValueError('choose the repository root')
    head=git(root,'rev-parse','--verify','HEAD').decode().strip()
    base_rev=git(root,'rev-parse','--verify',head+'~'+str(recent)).decode().strip() if recent else head
    if not paths:
        names=git(root,'diff','--no-ext-diff','--no-textconv','--name-only','-z',base_rev,'--')
        paths=[p for p in names.decode().split('\0') if p]
    if len(paths)>40:raise ValueError('choose up to 40 paths')
    texts=list(messages(root,records))
    repeated=topics(texts)
    result=dict(head=head,baseline=base_rev,feedback_records=len(texts),repeated_terms=dict(sorted(repeated.items(),key=lambda x:(-x[1],x[0]))[:100]),files=[])
    result['test_leads']=related_tests(root,result['repeated_terms'])
    for name in dict.fromkeys(paths):
        row=dict(path=name,status='review')
        result['files'].append(row)
        try:
            base=snapshot or root
            p=base/name
            if not name or Path(name).is_absolute() or '..' in Path(name).parts or Path(name).as_posix()!=name or not p.resolve().is_relative_to(base) or p.is_symlink():raise ValueError()
            if not p.is_file() or p.stat().st_size>1500000:raise ValueError()
            a=git(root,'show',base_rev+':'+name)
            b=p.read_bytes()
            if b'\0' in a+b:raise ValueError()
            before,after=[x.decode('utf-8-sig').splitlines() for x in (a,b)]
            if before==after:row.update(status='unchanged');continue
            row.update(compare(before,after,diff_log(root,base_rev,name,limit),repeated))
            if re.search(r'(^|[./_-])(tests?|spec|checks?|docs|e2e|fixtures)([./_-]|$)',name,re.I) or name.endswith('.md'):
                row['status']='check_or_document_changed'
            if not row.get('matches') and not row.get('changed_prior_edits'):row['status']='unproven'
        except (ValueError,OSError,subprocess.SubprocessError):
            row.update(reason='unavailable input or history')
    if git(root,'rev-parse','HEAD').decode().strip()!=head:raise ValueError('baseline moved')
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('--path',action='append',default=[])
    parser.add_argument('--recent',type=int,choices=range(0,21),default=0,metavar='0..20')
    parser.add_argument('--sessions',type=Path,action='append',default=[])
    parser.add_argument('--limit',type=int,default=60,choices=range(1,201),metavar='1..200')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--learn',type=Path,nargs=2,metavar=('BROKEN','FIXED'))
    group.add_argument('--current',type=Path)
    args=parser.parse_args()
    files=[]
    for p in args.sessions:
        if not p.exists():parser.error('missing local history')
        files.extend(p.rglob('rollout-*.jsonl') if p.is_dir() else [p])
    root=args.root.resolve()
    if args.learn:
        if git(root,'rev-parse','--show-prefix').strip():parser.error('choose the repository root')
        print(json.dumps(learn(root,*(read(p) for p in args.learn))))
        return 0
    report=inspect(root,args.path,files,args.limit,recent=args.recent)
    report['evidence']=check(root,read(args.current) if args.current else None)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    states={x['status'] for x in report['evidence']}
    if states & {'returned', 'partial', 'violation'}:return 1
    if 'review' in states:return 2
    if any(x['status']!='unchanged' for x in report['files']):return 2
    return 0 if states=={'held'} else 2
if __name__=='__main__':raise SystemExit(main())
