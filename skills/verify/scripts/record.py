"""Record supported calls and scalar checks in one trusted test entry point."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


LUA = r"""
local function __verify_emit(line)
 local f=assert(io.open(os.getenv("VERIFY_EVENTS"),"a"))
 f:write(line,"\n")
 f:close()
end
local function __verify_read(line,key,value)
 local t=type(value)
 local v
 if t=="boolean" or (t=="number" and math.abs(value)<9007199254740992 and value%1==0) then
  v=tostring(value)
 elseif t=="string" and #value<=512 and value:match("^[%w _.-]+$") then
  v='"'..value..'"'
 end
 if v then
  __verify_emit('{"event":"state","line":'..line..',"key":"'..key..'","value":'..v..'}')
 else
  __verify_emit('{"event":"unsupported","line":'..line..',"key":"'..key..'"}')
 end
 return value
end
"""


LUA_CAPTURE = r'''local function __verify_capture(phase)
 local dest = os.getenv("VERIFY_EVENTS") .. "." .. phase
 local f, _, code = io.open(os.getenv("VERIFY_OUTPUT"), "rb")
 if not f then
  if code == 2 then
   local absent = io.open(dest .. ".absent", "wb")
   if absent then absent:close() end
  end
  return
 end
 local size = f:seek("end")
 if not size or size > 256000000 or not f:seek("set", 0) then f:close(); return end
 local out = io.open(dest .. ".partial", "wb")
 if not out then f:close(); return end
 local remaining = size
 while remaining > 0 do
  local bytes = f:read(math.min(remaining, 1048576))
  if not bytes or #bytes == 0 or not out:write(bytes) then break end
  remaining = remaining - #bytes
 end
 f:close()
 if out:close() and remaining == 0 then os.rename(dest .. ".partial", dest) end
end
'''


def lua_source(text, action=None):
    if '__verify_' in text or re.search(r'\[=*\[|\\\r?\n', text):
        raise ValueError('unsupported Lua source')
    output = [LUA, LUA_CAPTURE] if action else [LUA]
    counter = 0
    literal = r'(?:"[\w .-]*"|\w+)'
    call = re.compile(r'([\w.]+)\(\s*(' + literal + r'(?:\s*,\s*' + literal + r')*)?\s*\)')
    field = re.compile(r'([\w.]+)\s*==\s*(-?\d+|true|false|"[\w .-]+")')
    for line, raw in enumerate(text.splitlines(), 1):
        parts = raw.strip().rstrip(';').split(';')
        if all(call.fullmatch(s.strip()) and not s.strip().startswith('assert(') for s in parts):
            for piece in parts:
                name, raw_args = call.fullmatch(piece.strip()).groups()
                step = [name]
                for arg in raw_args.split(',') if raw_args else []:
                    try:
                        step.append(json.loads(arg.strip()))
                    except ValueError:
                        step.append(None)
                counter += 1
                start = dict(event='start',id=counter,line=line,step=step,awaited=False)
                end = dict(event='end',id=counter,status='returned')
                output.append("__verify_emit('"+json.dumps(start)+"')")
                if name == action:
                    output.append('pcall(__verify_capture,"before")')
                output.append(piece)
                if name == action:
                    output.append('pcall(__verify_capture,"completed")')
                output.append("__verify_emit('"+json.dumps(end)+"')")
            continue
        assertion = re.fullmatch(r'\s*assert\((.+)\)\s*;?\s*',raw)
        if assertion and not re.search(r'\\|--|\bor\b',raw):
            terms = re.split(r'\s+and\s+',assertion[1])
            if all(term.count('"')%2==0 and "'" not in term for term in terms):
                for i,term in enumerate(terms):
                    match = field.fullmatch(term)
                    if match and not match[1][0].isdigit():
                        key,value=match.groups()
                        terms[i]=f'__verify_read({line},"{key}",{key})=={value}'
                raw='assert('+' and '.join(terms)+')'
        output.append(raw)
    return '\n'.join(output)+'\n'


def summarize(events, code, name):
    running, previous, changes, checkpoints = {}, {}, [], []
    issues, steps = set(), []
    last = None
    scope = 0
    pending = {}
    async_calls = []
    for row in events:
        kind = row['event']
        if kind=='scope':
            if running:
                issues.add('unfinished call across test scopes')
            previous={}
            scope=row['line']
            steps=[]
        elif kind=='start':
            if running:
                issues.add('overlapping or interrupted calls')
            running[row['id']]=row
            if last not in ('start','end'):
                steps=[]
        elif kind=='end':
            action=running.pop(row['id'])
            if row['status']=='await_completed':
                async_calls.append(dict(line=action['line'],status='await_completed'))
            if row['status'].startswith('unawaited'):
                item=dict(line=action['line'],status='signal_before_return')
                async_calls.append(item)
                if row['status']=='unawaited':
                    item['status']='no_settlement_signal'
                    pending[row['id']]=item
                issues.add('promise returned without await')
            if None in action['step']:
                steps=[]
            else:
                steps=(steps+[action['step']])[-12:]
        elif kind=='state':
            if running or pending:
                issues.add('assertion before observed completion')
                for item in pending.values():
                    item.setdefault('first_assertion',row['line'])
            key,value=row['key'],row['value']
            if key in previous and json.dumps(previous[key])!=json.dumps(value):
                changes.append(dict(key=key,before=previous[key],after=value,line=row['line']))
            previous[key]=value
            if last!='state' or key in checkpoints[-1]['values']:
                group=dict(probe=name+'#'+str(scope),values={})
                if steps:
                    group['after']=steps.copy()
                checkpoints.append(group)
            checkpoints[-1]['values'][key]=value
        elif kind=='unsupported':
            previous.pop(row['key'],None)
            steps=[]
        elif kind=='settlement':
            item=pending.pop(row['id'])
            item['status']='late_signal' if 'first_assertion' in item else 'signal_before_assertion'
            continue
        else:
            raise ValueError('unknown observation')
        last=kind
    for action in running.values():
        if action.get('awaited'):
            async_calls.append(dict(line=action['line'],status='await_incomplete'))
    if running:
        issues.add('call completion not observed')
    if not checkpoints:
        issues.add('no supported scalar assertion')
    if not any(e['event']=='start' for e in events):
        issues.add('no supported calls')
    return dict(status='review' if code==77 else 'failed' if code else 'review' if issues else 'recorded',
                code=code, async_calls=async_calls, issues=sorted(issues), changes=changes, checkpoints=checkpoints, events=events)


def record(root, name, compiler=None, lua_runner=None, timeout=60, *, watch=None):
    root=root.resolve()
    path=root/name
    if (Path(name).is_absolute() or '..' in Path(name).parts or not path.is_file()
            or path.resolve()!=path or path.stat().st_size>2000000):
        raise ValueError('select an ordinary relative test file')
    with tempfile.TemporaryDirectory() as tmp:
        log=Path(tmp)/'events.jsonl'
        env=dict(os.environ,VERIFY_EVENTS=str(log))
        env.pop('VERIFY_ACTION', None)
        env.pop('VERIFY_OUTPUT', None)
        if watch:
            action, artifact, inspect = watch
            env.update(VERIFY_ACTION=action, VERIFY_OUTPUT=str(artifact))
        if path.suffix=='.lua':
            if not lua_runner or not lua_runner.is_absolute() or not lua_runner.is_file():
                raise ValueError('supply an absolute trusted Lua runner')
            instrumented=Path(tmp)/'observed.lua'
            instrumented.write_bytes(lua_source(path.read_text(encoding='utf-8-sig'), env.get('VERIFY_ACTION')).encode())
            cmd=[str(lua_runner),str(instrumented)]
            if lua_runner.suffix=='.py':
                cmd=[sys.executable,'-I','-B',*cmd]
        elif path.suffix in ('.mjs','.js','.cjs') and compiler and compiler.is_absolute():
            env['VERIFY_PARSER']=str(compiler)
            cmd=['node','--require',str(Path(__file__).with_name('observe.cjs')),str(path)]
        else:
            raise ValueError('supply an absolute trusted TypeScript compiler or select a Lua test')
        try:
            proc=subprocess.run(cmd,cwd=root,env=env,timeout=timeout,stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return dict(status='review',issues=['test timeout'])
        if not log.is_file() or log.is_symlink() or log.stat().st_size>8000000:
            return dict(status='review',code=proc.returncode,issues=['missing or oversized trace'])
        events=[json.loads(line) for line in log.read_text(encoding='utf8').splitlines()]
        result = summarize(events,proc.returncode,name)
        if watch:
            result['observations'] = {step: inspect(Path(str(log)+'.'+step))
                                      for step in ('before', 'completed')}
        return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    select=parser.add_mutually_exclusive_group(required=True)
    select.add_argument('--trusted-test')
    select.add_argument('--trusted-change',action='append',help='run linked tests in a reviewed disposable project')
    parser.add_argument('--typescript',type=Path)
    parser.add_argument('--lua-runner',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    try:
        if args.output.exists():
            raise ValueError('choose a new output file')
        if args.trusted_test:
            result=record(args.root,args.trusted_test,args.typescript,args.lua_runner)
        else:
            from trace import scan, targets
            report=scan(args.root,args.trusted_change,args.typescript)
            tests=targets(report)
            if not tests or len(tests)>12:
                raise ValueError('select a test directly or narrow the change')
            runs={}
            for name in tests:
                try:
                    runs[name]=record(args.root,name,args.typescript,args.lua_runner)
                except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
                    runs[name]=dict(status='review',issues=['unsupported test or missing runner'])
            states={item['status'] for item in runs.values()}
            result=dict(status='failed' if 'failed' in states else
                        'review' if 'review' in states or report['skipped'] else 'recorded',
                        runs=runs,skipped=report['skipped'])
        with os.fdopen(os.open(args.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf8') as out:
            json.dump(result,out,allow_nan=False)
        print(json.dumps({k:v for k,v in result.items() if k in ('status','code','issues')}))
        sys.exit({'recorded':0,'failed':1,'review':2}[result['status']])
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as exc:
        print(json.dumps(dict(status='review',reason=str(exc) if type(exc)==ValueError else 'check input and runner')))
        sys.exit(2)
