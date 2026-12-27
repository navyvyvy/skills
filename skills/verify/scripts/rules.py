"""Infer exact targets from reviewed evidence without running app code."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from observations import compare, fingerprint, read, unpack


def lua_rules(text):
    if re.search(r'\[=*\[|\\\r?\n', text):
        raise ValueError('unsupported multiline Lua')
    for line, raw in enumerate(text.splitlines(), 1):
        match = re.fullmatch(r'\s*assert\((.+)\)\s*;?\s*', raw)
        if not match or re.search(r'\bor\b|--|\\', raw):
            continue
        terms = re.split(r'\s+and\s+', match[1])
        # A simple call may guard subsequent exact checks. Never infer the guard.
        guard = r'[\w.]+\(\w+,\s*"\w+"\)'
        if re.fullmatch(guard, terms[0]):
            terms.pop(0)
        if any(re.search(r'[\x22\x27()]', t) for t in terms):
            continue
        for clause in terms:
            m = re.fullmatch(r'\s*([A-Za-z_]\w*(?:\.\w+)*)\s*==\s*(.+?)\s*', clause)
            if not m:
                continue
            key, token = m.groups()
            row = dict(key=key, line=line, kind='assertion')
            if re.fullmatch(r'-?(?:0|[1-9][0-9]*)|true|false', token):
                row['value'] = json.loads(token)
            yield row


def extract(path, compiler=None, lines=None):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2000000:
        raise ValueError('select an ordinary source file up to 2 MB')
    text = path.read_text(encoding='utf-8-sig')
    if lines and not 1 <= lines[0] <= lines[1] <= len(text.splitlines()):
        raise ValueError('invalid source scope')
    if path.suffix == '.lua':
        rows = lua_rules(text)
    elif path.suffix in {'.js', '.ts', '.mjs', '.cjs'} and compiler and compiler.is_absolute():
        rows = json.loads(subprocess.check_output(
            ['node', str(Path(__file__).with_name('source_rules.cjs')), str(compiler), path.name],
            input=text.encode(), timeout=15, stderr=subprocess.DEVNULL))
    else:
        raise ValueError('use Lua or provide a trusted TypeScript compiler for JS/TS')
    for row in rows:
        if not lines or lines[0] <= row['line'] <= lines[1]:
            yield dict(row, file=path.name)


def infer(fixed, rows):
    found = {}
    for row in rows:
        if row['key'] in fixed:
            found.setdefault(row['key'], []).append(row)
    evidence = {}
    blocked = []
    for key, matches in found.items():
        if any('value' not in m or fingerprint(m['value']) != fingerprint(fixed[key]) for m in matches):
            blocked.append(key)
        else:
            evidence[key] = [{k: m[k] for k in ('file','line','kind')} for m in matches]
    return evidence, sorted(blocked)


def decide(captures, rows):
    if len(captures) != 3 or any(not isinstance(c, dict) or 'required' in c for c in captures):
        raise ValueError('supply three object probes without manual requirements')
    (a, x), (b, y), (c, z) = map(unpack, captures)
    if a != b or b != c or x.keys() != y.keys() or y.keys() != z.keys():
        return dict(status='review', reason='incompatible observations')
    evidence, blocked = infer(y, rows)
    unbound = sorted(k for k in y if fingerprint(x[k]) != fingerprint(y[k]) and k not in evidence)
    if blocked or not evidence or unbound:
        return dict(status='review', reason='unsupported or conflicting evidence',
                    conflicts=blocked, unbound=unbound, evidence=evidence)
    result = compare(x, y, z, list(evidence))
    return dict(result, evidence=evidence, required=sorted(evidence))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('captures', type=Path, nargs=3, metavar='CAPTURE')
    parser.add_argument('--source', type=Path, action='append', required=True)
    parser.add_argument('--lines', type=int, nargs=2)
    parser.add_argument('--typescript', type=Path)
    args = parser.parse_args()
    try:
        if len(args.source) > 12 or (args.lines and len(args.source) != 1):
            raise ValueError('select one scope or up to 12 files')
        rows = (item for p in args.source for item in extract(p, args.typescript, args.lines))
        result = decide([read(p) for p in args.captures], rows)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        result = dict(status='review', reason='check source scope, parser and captures')
    print(json.dumps(result))
    sys.exit(0 if result['status']=='held' else 2 if result['status']=='review' else 1)
