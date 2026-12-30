"""Compare a newly produced file with reviewed expectations after a recorded action."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from observations import fingerprint
from record import record
from boundaries import check as check_boundaries
from readers import select


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate field')
        result[key] = value
    return result


def object_data(raw):
    if len(raw) > 8000000:
        raise ValueError('too much evidence')
    value = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(value, dict):
        raise ValueError('expected a JSON object')
    fingerprint(value)
    return value


def readback(path, expected, kind, reader):
    if reader:
        raw = subprocess.check_output([sys.executable, '-I', '-B', str(reader), str(path)],
                                      cwd=path.parent, timeout=30, stdin=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL)
        return object_data(raw)
    if kind == 'json':
        if path.stat().st_size > 8000000:
            raise ValueError('large file needs a dedicated reader')
        return object_data(path.read_bytes())
    if kind != 'zip':
        raise ValueError('unsupported format')
    result = {}
    with zipfile.ZipFile(path) as archive:
        entries = archive.namelist()
        if len(entries) != len(set(entries)):
            raise ValueError('ambiguous ZIP')
        total = 0
        for key in expected.keys() & set(entries):
            total += archive.getinfo(key).file_size
            if total > 8000000:
                raise ValueError('large entries need a dedicated reader')
            result[key] = archive.read(key).decode('utf-8')
    return result


def snapshot(path, target=None):
    if not path.is_file() or path.resolve() != path or path.stat().st_nlink != 1:
        raise ValueError('expected a regular, unlinked file')
    digest = hashlib.sha256()
    total = 0
    with path.open('rb') as source:
        while chunk := source.read(1048576):
            total += len(chunk)
            if total > 256000000:
                raise ValueError('oversized output')
            digest.update(chunk)
            if target:
                target.write(chunk)
    return digest.digest()


def observation(copy):
    absent = Path(str(copy)+'.absent')
    digest = Path(str(copy)+'.sha256')
    if sum(p.exists() for p in (copy, absent, digest)) != 1:
        return 'unknown'
    try:
        if absent.is_file():
            return None
        if digest.is_file():
            value = digest.read_text(encoding='ascii')
            if len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
                return 'unknown'
            return value
        return snapshot(copy).hex()
    except (ValueError, OSError):
        return 'unknown'


def verify(root, test, action, artifact, expected, compiler=None, lua=None, reader=None, kind='json', pool=None):
    root = root.resolve()
    path = root / artifact
    if (Path(artifact).is_absolute() or '..' in Path(artifact).parts or path.resolve()!=path
            or path.is_symlink() or not path.parent.is_dir() or not path.is_relative_to(root)):
        raise ValueError('choose a new file in an existing project folder')
    if path.exists():
        return dict(status='review', reason='output already exists', executed=False)
    if not isinstance(expected,dict) or not expected or not all(isinstance(k,str) and k.strip() for k in expected):
        raise ValueError('provide named expectations')
    fingerprint(expected)
    if pool is not None:
        if reader:
            raise ValueError('choose a single reader mode')
        reader = select(root, artifact, pool)
        if reader is None:
            return dict(status='review',reason='no unique approved reader',executed=False)
    if reader and (not reader.is_absolute() or reader.resolve().is_relative_to(root)
                   or not reader.is_file() or reader.suffix!='.py'):
        raise ValueError('select an external trusted Python reader')
    report = record(root, test, compiler, lua, watch=(action, path, observation))
    summary = dict(executed=True, producer=report['status'], code=report.get('code'))
    if report['status']!='recorded':
        return dict(summary, status=report['status'], issues=report['issues'])
    events = report['events']
    starts = [e['id'] for e in events if e['event']=='start' and e['step'][0]==action]
    ends = [e for e in events if e['event']=='end' and e['id'] in starts]
    if len(starts)!=1 or len(ends)!=1 or ends[0]['status'] not in ('returned','await_completed'):
        return dict(summary,status='review',reason='missing or ambiguous action')
    summary['completion'] = ends[0]['status']
    observations = report['observations']
    def timing(final):
        evidence = dict(observations, final=final)
        summary.update(boundary=check_boundaries(evidence), evidence=evidence)
    if not path.exists() and not path.is_symlink():
        timing(None)
        return dict(summary,status='mismatch',reason='missing output')
    with tempfile.TemporaryDirectory() as temp:
        copy = Path(temp)/path.name
        with copy.open('xb') as stream:
            original = snapshot(path,stream)
        timing(original.hex())
        try:
            actual = readback(copy,expected,kind,reader)
        except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError):
            return dict(summary,status='review',reason='could not verify output contents')
        if snapshot(copy)!=original or snapshot(path)!=original:
            return dict(summary,status='review',reason='output changed during inspection')
    missing = sorted(expected.keys()-actual.keys())
    different = sorted(k for k in expected.keys() & actual.keys()
                       if fingerprint(expected[k]) != fingerprint(actual[k]))
    summary.update(checked=len(expected), missing=missing, different=different)
    if missing or different:
        return dict(summary, status='mismatch')
    if summary['boundary'] != 'stable':
        return dict(summary, status='review', reason='output not isolated to action')
    return dict(summary, status='matched')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--trusted-test', required=True)
    parser.add_argument('--action', required=True)
    parser.add_argument('--artifact', required=True)
    parser.add_argument('--expect', type=Path, required=True)
    parser.add_argument('--typescript', type=Path)
    parser.add_argument('--lua-runner', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--trusted-reader', type=Path)
    mode.add_argument('--reader-pool', type=Path, nargs='+')
    mode.add_argument('--format', choices=['json','zip'], default='json')
    args = parser.parse_args()
    try:
        result = verify(args.root,args.trusted_test,args.action,args.artifact,
                        object_data(args.expect.read_bytes()),args.typescript,args.lua_runner,
                        args.trusted_reader,args.format,args.reader_pool)
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,subprocess.SubprocessError):
        result = dict(status='review',reason='check files, runner and expectations')
    print(json.dumps(result))
    sys.exit(0 if result['status']=='matched' else 2 if result['status']=='review' else 1)
