"""Find direct dependencies, consumers and test references for changed files."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import sys

from recurrence import git

JS = {'.js', '.ts', '.mjs', '.cjs'}
SUPPORTED = JS | {'.lua', '.html', '.css'}
SKIP = {'.git','node_modules','vendor','scratch','coverage','dist','build','.next','out'}
TEST = re.compile(r'(^|[/_.-])(tests?|spec|checks?|e2e)([/_.-]|$)', re.I)


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == 'link' and attr.get('rel') != 'stylesheet':
            return
        if tag in ('script', 'link', 'a'):
            ref = attr.get('src' if tag == 'script' else 'href')
            if ref:
                self.links.append(dict(ref=ref, line=self.getpos()[0], kind=tag))


def lua(text):
    text = re.sub(r'\[(=*)\[.*?\]\1\]', lambda m:'\n'*m[0].count('\n'), text, flags=re.S)
    rows = text.splitlines()
    cleaned = [re.sub(r'[\x22\x27].*?[\x22\x27]|--.*', '', row) for row in rows]
    for i, row in enumerate(rows):
        match = re.match(r'\s*local\s+(\w+)\s*=\s*require\s*\(?\s*[\x22\x27]([\w.]+)[\x22\x27]', row)
        if match:
            alias, module = match.groups()
            use = re.compile(r'\b'+re.escape(alias)+r'\s*[.:(\[]')
            hits = [[alias,n+1] for n in range(i+1,len(rows)) if use.search(cleaned[n])]
            yield dict(ref=module.replace('.','/')+'.lua', line=i+1, kind='lua', uses=hits[:1])


def resolve(name, edge, names, config):
    ref = re.split('[?#]', edge['ref'])[0]
    if not ref or ref.startswith('/') or ':' in ref:
        return None
    if edge['kind'] in ('import','require') and not ref.startswith('.'):
        return None
    dest = ref if edge['kind']=='lua' else posixpath.normpath(posixpath.join(posixpath.dirname(name),ref))
    out, src = config
    if out and dest.startswith(out+'/'):
        dest = src+dest[len(out):]
    candidates = [dest]
    if dest.endswith('.js'):
        candidates.append(dest[:-3]+'.ts')
    if not PurePosixPath(dest).suffix:
        candidates.extend(dest+ext for ext in ['.js','.ts','/index.js','/index.ts'])
    matches = set(candidates) & names
    return matches.pop() if len(matches)==1 else None


def changes(root):
    raw = git(root,'status','--porcelain=v1','--no-renames','-z','--untracked-files=all')
    return [row[3:] for row in raw.decode().split('\0') if row and Path(row[3:]).suffix in SUPPORTED]


def scan(root, paths, compiler=None):
    root = root.resolve()
    if git(root,'rev-parse','--show-prefix').strip():
        raise ValueError('use the repository root')
    files = git(root,'ls-files','--cached','--others','--exclude-standard','-z').decode().split('\0')
    names = {n for n in files if Path(n).suffix in SUPPORTED and not SKIP.intersection(Path(n).parts)}
    selected = sorted(set(paths or changes(root)))
    if not selected or len(selected)>24 or not set(selected)<=names:
        raise ValueError('select 1 to 24 existing repository-relative source paths with --path')
    if any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts for n in names):
        raise ValueError('unexpected source path')
    if len(names)>3500:
        raise ValueError('too many source files')
    config = (None,None)
    ts = root/'tsconfig.json'
    if ts.is_file() and ts.resolve()==ts and ts.stat().st_size<100000:
        try:
            opts = json.loads(ts.read_text(encoding='utf-8-sig'))['compilerOptions']
            config = tuple(posixpath.normpath(opts[key]) for key in ('outDir','rootDir'))
        except (ValueError,KeyError,TypeError):
            pass
    js, links, skipped = [], {}, []
    total = 0
    for name in sorted(names):
        p = root/name
        if p.resolve()!=p or not p.is_file() or p.stat().st_size>2000000:
            skipped.append(name)
            continue
        total += p.stat().st_size
        if total>32000000:
            raise ValueError('source limit exceeded')
        try:
            text = p.read_text(encoding='utf-8-sig')
        except UnicodeError:
            skipped.append(name)
            continue
        if p.suffix in JS:
            js.append((name,text))
        elif p.suffix=='.lua':
            links[name]=list(lua(text))
        elif p.suffix=='.html':
            parser=Markup()
            parser.feed(text)
            links[name]=parser.links
    if js and compiler and compiler.is_absolute():
        data = subprocess.check_output(['node',str(Path(__file__).with_name('references.cjs')),str(compiler)],
            input=json.dumps(js).encode(),stderr=subprocess.DEVNULL,timeout=45)
        for (name,_),items in zip(js,json.loads(data),strict=True):
            if items is None:
                skipped.append(name)
            else:
                links[name]=items
    else:
        skipped.extend(name for name,_ in js)
    report={n:dict(test=[],consumer=[],dependency=[]) for n in selected}
    consumers = {}
    for source,items in links.items():
        for edge in items:
            if 'uses' in edge and not edge['uses']:
                continue
            dest=resolve(source,edge,names,config)
            if not dest or source==dest or dest in skipped:
                continue
            evidence={k:v for k,v in edge.items() if k!='ref'}
            if not TEST.search(source) and edge['kind']!='a':
                consumers.setdefault(dest,set()).add(source)
            if dest in report:
                role='test' if TEST.search(source) else 'consumer'
                report[dest][role].append(dict(file=source,**evidence))
            if source in report and not TEST.search(dest):
                report[source]['dependency'].append(dict(file=dest,**evidence))
    for name,group in report.items():
        for item in group['dependency']:
            siblings = sorted(consumers.get(item['file'],set())-{name})
            item['other_consumers'] = siblings[:5]
            item['other_count'] = len(siblings)
    return dict(files=report, skipped=skipped, status='review')


def targets(report):
    return sorted({item['file'] for group in report['files'].values() for item in group['test']})


def inspect_rules(root, report, captures, compiler):
    from rules import decide, extract
    from observations import read
    if len(report['files']) != 1 or report['skipped']:
        return dict(status='review',reason='select one target with complete parser coverage')
    refs = set(targets(report)) | set(report['files'])
    for group in report['files'].values():
        refs.update(row['file'] for row in group['dependency'])
    if len(refs)>24:
        raise ValueError('narrow the rule scope')
    def rows():
        for name in sorted(refs):
            if Path(name).suffix in JS | {'.lua'}:
                if (root/name).resolve()!=root/name:
                    raise ValueError('use ordinary reference files')
                for row in extract(root/name, compiler):
                    yield dict(row,file=name)
    return decide([read(p) for p in captures],rows())


def execute(root, report, runner):
    # Only an explicitly trusted checkout may be used here. No shell or package scripts.
    tests=targets(report)
    if len(tests)>24:
        raise ValueError('too many checks, narrow the target')
    results=[]
    for name in tests:
        path=root/name
        row=dict(file=name,status='review')
        if not path.is_file() or path.resolve()!=path:
            results.append(row)
            continue
        if runner=='node':
            if path.suffix not in {'.js','.cjs','.mjs'}:
                results.append(row)
                continue
            cmd=['node',str(path)]
        else:
            adapter=Path(runner).resolve(strict=True)
            if adapter.is_relative_to(root) or adapter.suffix!='.py':
                raise ValueError('use a reviewed external Python adapter')
            cmd=[sys.executable,'-I','-B',str(adapter),str(path)]
        try:
            proc=subprocess.run(cmd,cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,timeout=60)
            if proc.returncode==77 and runner!='node':
                row['reason']='unsupported harness'
            else:
                row.update(code=proc.returncode,status='exited_zero' if not proc.returncode else 'failed')
        except subprocess.TimeoutExpired:
            row['reason']='timeout'
        results.append(row)
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--path',action='append')
    parser.add_argument('--typescript',type=Path)
    parser.add_argument('--reference',type=Path)
    action=parser.add_mutually_exclusive_group()
    action.add_argument('--trusted-runner')
    action.add_argument('--captures',nargs=3,type=Path)
    args=parser.parse_args()
    root=args.root.resolve()
    try:
        report=scan(root,args.path,args.typescript)
        if args.trusted_runner:
            report['runs']=execute(root,report,args.trusted_runner)
            if any(row['status']=='failed' for row in report['runs']):
                report['status']='failed'
        if args.captures:
            if not args.reference or args.reference.resolve()==root:
                raise ValueError('supply a separate reviewed fixed tree using --reference')
            report['rules']=inspect_rules(args.reference.resolve(),report,args.captures,args.typescript)
            if report['rules']['status'] in ('partial','returned','violation'):
                report['status']='failed'
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        report=dict(status='review',reason=str(exc) if type(exc)==ValueError else 'check files and parser')
    print(json.dumps(report,indent=2))
    return 1 if report['status']=='failed' else 2


if __name__=='__main__':
    sys.exit(main())
