"""Locate possible readback code without importing or running project files."""
import argparse
import ast
import json
import os
from pathlib import Path
import re

PROBES = {
    'media': (r'\b(?:loadedmetadata|ffprobe)\b', r'\b(?:duration|width|height|streams)\b'),
    'archive': (r'\b(?:loadAsync|ZipFile|unzipSync)\s*\(', r'\.(?:read|file|namelist|getinfo|async)\s*\('),
    'state': (r'\b(?:read|readFileSync|readFile|restore|load)\s*\(', r'\b(?:decode|deserialize|JSON\.parse|json\.loads)\s*\('),
}
SKIP = {'.git', 'node_modules', 'vendor', 'dist', 'build', 'scratch', 'target', '.venv', '__pycache__'}


def discover(root, artifact):
    suffix = Path(artifact).suffix.lower()
    family = ('media' if suffix in {'.mp4','.mov','.webm','.wav','.mp3'} else
              'archive' if suffix in {'.zip','.epub','.docx','.xlsx'} else 'state')
    hits, skipped, seen = [], 0, 0
    root = root.resolve()
    def failed(error):
        raise error
    for parent, dirs, files in os.walk(root, onerror=failed):
        folder = Path(parent)
        dirs[:] = sorted(d for d in dirs if d.lower() not in SKIP and
                         (folder/d).resolve() == folder/d and not (folder/d).is_symlink())
        for name in sorted(files):
            p = folder/name
            if p.suffix.lower() not in {'.lua','.py','.js','.mjs','.cjs','.ts','.tsx','.html'}:
                continue
            if seen >= 3000:
                return dict(candidates=hits, skipped=skipped, truncated=True)
            seen += 1
            try:
                if p.is_symlink() or p.resolve()!=p or not p.is_file() or p.stat().st_size>2000000:
                    skipped += 1
                    continue
                text = p.read_text(encoding='utf8')
            except (OSError, UnicodeError):
                skipped += 1
                continue
            first, second = PROBES[family]
            for match in re.finditer(first,text):
                end = min(len(text), match.end()+1200)
                following = re.search(second,text[match.end():end])
                if following:
                    start = 1+text.count('\n',0,match.start())
                    stop = 1+text.count('\n',0,match.end()+following.start())
                    if stop-start <= 20:
                        hits.append(dict(file=p.relative_to(root).as_posix(), kind=family,
                                         lines=[start,stop]))
                        break
    return dict(candidates=hits, skipped=skipped, truncated=False)


def select(root, artifact, approved):
    """Use literal suffix dispatch only within an explicitly approved set."""
    matches = set()
    suffix = Path(artifact).suffix
    for p in approved:
        if (not p.is_absolute() or p.resolve().is_relative_to(root.resolve()) or
                p.suffix!='.py' or not p.is_file() or p.stat().st_size>1000000):
            raise ValueError('expected approved external readers')
        try:
            tree = ast.parse(p.read_bytes())
        except (SyntaxError, RecursionError) as exc:
            raise ValueError('cannot inspect approved reader') from exc
        for node in ast.walk(tree):
            if not isinstance(node, ast.If):
                continue
            test = node.test
            if (isinstance(test,ast.Compare) and isinstance(test.left,ast.Attribute)
                    and test.left.attr=='suffix' and len(test.ops)==1 and isinstance(test.ops[0],ast.Eq)
                    and isinstance(test.comparators[0],ast.Constant) and test.comparators[0].value==suffix):
                matches.add(p.resolve())
    return next(iter(matches)) if len(matches)==1 else None


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('artifact')
    args = parser.parse_args()
    print(json.dumps(discover(args.root,args.artifact),indent=2))
