"""Measure a reviewed Git fix without changing the checkout."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from observations import digest, learn, replay, unpack


def git(root, *args):
    return subprocess.check_output(
        ['git', '--no-optional-locks', '--literal-pathspecs', '-C', str(root), *args],
        stderr=subprocess.DEVNULL, timeout=20)


def manifest(root, rev, files):
    entries = {}
    total = 0
    for name in files:
        parts = name.split('/')
        if any(p in ('', '.', '..') or p.lower() == '.git' or p.endswith((' ', '.'))
               or Path(p).is_reserved() for p in parts) or re.search(r'[:\\\x00-\x1f]', name):
            raise ValueError('use tracked, slash-separated file names')
        line = git(root, 'ls-tree', '-z', '-l', rev, '--', name)
        meta, _, path = line.partition(b'\t')
        if path != name.encode() + b'\0' or meta[:6] not in (b'100644', b'100755'):
            raise ValueError('missing or non-regular file')
        _, _, oid, size = meta.split()
        total += int(size)
        if total > 32000000:
            raise ValueError('reduce the snapshot size')
        entries[name] = oid.decode()
    return entries


def measure(root, entries, probe):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        for name, oid in entries.items():
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                f.write(git(root, 'cat-file', 'blob', oid))
        raw = subprocess.check_output(
            [sys.executable, '-I', '-B', str(probe), str(folder)], cwd=folder,
            timeout=30, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if len(raw) > 8000000:
            raise ValueError('oversized measurement')
        data = json.loads(raw)
        ident, values = unpack(data)
        return data, ident, values


def compare(x, y, z):
    if x.keys() != y.keys() or y.keys() != z.keys():
        return dict(status='review', reason='incompatible observations')
    result = replay(x, y, z)
    if not result['observations']:
        return dict(result, reason='no measured change')
    drift = sorted(k for k in x if k not in result['observations'] and digest(z[k]) != digest(y[k]))
    if drift:
        return dict(result, status='review', changed_controls=drift)
    return result


def restore(root, fix, files, probe, record=False):
    root = root.resolve()
    if git(root, 'rev-parse', '--show-prefix').strip():
        raise ValueError('use the repository root')
    if not re.fullmatch('[a-fA-F0-9]{7,64}', fix):
        raise ValueError('supply a reviewed commit hash')
    if not 1 <= len(files) <= 64:
        raise ValueError('select 1 to 64 files')
    probe = probe.resolve(strict=True)
    if probe.is_relative_to(root) or probe.suffix != '.py' or not probe.is_file():
        raise ValueError('use an external reviewed Python probe')
    good = git(root, 'rev-parse', '--verify', fix+'^{commit}').decode().strip()
    parents = git(root, 'rev-list', '--parents', '-1', good).decode().split()
    if len(parents) != 2:
        raise ValueError('need a single visible parent')
    head = git(root, 'rev-parse', '--verify', 'HEAD').decode().strip()
    revisions = [parents[1], good, head]
    report = dict(status='review', before=revisions[0], fix=good, head=head,
                  scope='committed files only')
    snapshots = [manifest(root, rev, files) for rev in revisions]
    samples = []
    for entries in snapshots:
        first = measure(root, entries, probe)
        second = measure(root, entries, probe)
        if digest(first[1:]) != digest(second[1:]):
            return dict(report, reason='unstable measurement')
        samples.append(first)
    (bad, a, x), (fixed, b, y), (_, c, z) = samples
    if a != b or b != c:
        return dict(report, reason='incompatible observations')
    report.update(compare(x, y, z))
    if record and report['status'] != 'review':
        report['cache'] = learn(root, bad, fixed)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--fix', required=True)
    parser.add_argument('--files', nargs='+', required=True)
    parser.add_argument('--trusted-probe', type=Path, required=True)
    parser.add_argument('--learn', action='store_true')
    args = parser.parse_args()
    try:
        result = restore(args.root, args.fix, args.files, args.trusted_probe, args.learn)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError) as exc:
        result = dict(status='review', reason=str(exc) if type(exc) is ValueError
                      else 'check repository, probe, timeout and cache')
    print(json.dumps(result))
    sys.exit({'held': 0, 'returned': 1, 'review': 2}[result['status']])
