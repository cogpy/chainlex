#!/usr/bin/env python3
"""
Verify or refresh a copy of the cross-case multimetagraph (docs/multimetagraph/).

Key features:
- The canonical copy lives in cogpy/ad-res-j7 and is built there by
  scripts/build_multimetagraph.py, which also writes docs/multimetagraph/manifest.json
  (the SHA-256 of every file in the directory).
- Copies in other repositories are byte-identical to the canonical files, plus
  MIRROR.json (canonical repository and commit) and MIRROR.md (a short note).
- This script is byte-identical in every repository that carries a copy.

Usage:
  python3 -I scripts/sync_multimetagraph.py --check
      Verify every file in the manifest (canonical or mirror). Exit 1 on any mismatch.
  python3 -I scripts/sync_multimetagraph.py --from /path/to/ad-res-j7 [--root /path/to/this/repo]
      Copy the directory and this script from a checkout of cogpy/ad-res-j7, write
      MIRROR.json and MIRROR.md, remove files the canonical copy no longer has, then check.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

CANONICAL = 'cogpy/ad-res-j7'
DIR = os.path.join('docs', 'multimetagraph')
SCRIPT = os.path.join('scripts', 'sync_multimetagraph.py')
MIRROR_FILES = ('MIRROR.json', 'MIRROR.md')
MIRROR_NOTE = """# Mirror of the cross-case multimetagraph

This directory is a copy of `docs/multimetagraph/` in cogpy/ad-res-j7, where it is built by
`scripts/build_multimetagraph.py`. Do not edit it here: change the canonical copy, rebuild it
there, then refresh this copy with

    python3 -I scripts/sync_multimetagraph.py --from /path/to/ad-res-j7

`MIRROR.json` records the canonical commit this copy was taken from. Verify the copy with
`python3 -I scripts/sync_multimetagraph.py --check`.

Nothing in the graph is a finding that any person committed an offence; read `README.md`
before relying on it.
"""


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(root):
    path = os.path.join(root, DIR, 'manifest.json')
    if not os.path.exists(path):
        raise SystemExit(f'❌ no manifest at {path}')
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def check(root):
    """Return a list of problems; empty when the copy matches its manifest."""
    manifest = load_manifest(root)
    problems = []
    listed = set(manifest['files'])
    for rel, digest in sorted(manifest['files'].items()):
        p = os.path.join(root, DIR, rel)
        if not os.path.exists(p):
            problems.append(f'missing: {rel}')
        elif sha256(p) != digest:
            problems.append(f'changed: {rel}')
    for dirpath, _, files in os.walk(os.path.join(root, DIR)):
        for fn in files:
            rel = os.path.relpath(os.path.join(dirpath, fn), os.path.join(root, DIR))
            if rel not in listed and rel != 'manifest.json' and rel not in MIRROR_FILES:
                problems.append(f'not in manifest: {rel}')
    is_mirror = os.path.exists(os.path.join(root, DIR, 'MIRROR.json'))
    if is_mirror:
        with open(os.path.join(root, DIR, 'MIRROR.json'), encoding='utf-8') as fh:
            m = json.load(fh)
        if m.get('mirror_of') != CANONICAL:
            problems.append(f'MIRROR.json names {m.get("mirror_of")}, not {CANONICAL}')
    return problems, is_mirror, manifest


def git_head(root):
    res = subprocess.run(['git', '-C', root, 'log', '-1', '--format=%H %cI'], capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(f'❌ {root} is not a git checkout: {res.stderr.strip()}')
    commit, date = res.stdout.strip().split(' ', 1)
    return commit, date


def pull(src, root):
    if os.path.abspath(src) == os.path.abspath(root):
        raise SystemExit('❌ --from and --root are the same checkout')
    if os.path.exists(os.path.join(src, DIR, 'MIRROR.json')):
        raise SystemExit(f'❌ {src} is itself a mirror; sync from a checkout of {CANONICAL}')
    problems, _, manifest = check(src)
    if problems:
        raise SystemExit('❌ the canonical copy does not match its manifest:\n  ' + '\n  '.join(problems[:20]))
    dst_dir = os.path.join(root, DIR)
    if os.path.isdir(dst_dir):
        for dirpath, _, files in os.walk(dst_dir):
            for fn in files:
                rel = os.path.relpath(os.path.join(dirpath, fn), dst_dir)
                if rel not in manifest['files'] and rel != 'manifest.json':
                    os.remove(os.path.join(dirpath, fn))
    for rel in list(manifest['files']) + ['manifest.json']:
        s, d = os.path.join(src, DIR, rel), os.path.join(dst_dir, rel)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)
    os.makedirs(os.path.join(root, 'scripts'), exist_ok=True)
    shutil.copyfile(os.path.join(src, SCRIPT), os.path.join(root, SCRIPT))
    commit, date = git_head(src)
    mirror = {'mirror_of': CANONICAL, 'path': DIR.replace(os.sep, '/'), 'commit': commit,
              'commit_date': date, 'files': len(manifest['files']) + 1}
    with open(os.path.join(dst_dir, 'MIRROR.json'), 'w', encoding='utf-8') as fh:
        json.dump(mirror, fh, indent=2)
        fh.write('\n')
    with open(os.path.join(dst_dir, 'MIRROR.md'), 'w', encoding='utf-8') as fh:
        fh.write(MIRROR_NOTE)
    return mirror


def main():
    ap = argparse.ArgumentParser(description='Verify or refresh a copy of docs/multimetagraph/.')
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    help='repository root holding the copy (default: this script\'s repository)')
    ap.add_argument('--check', action='store_true', help='verify the copy against its manifest')
    ap.add_argument('--from', dest='src', default=None, help='checkout of cogpy/ad-res-j7 to copy from')
    args = ap.parse_args()
    if args.src:
        m = pull(args.src, args.root)
        print(f"✅ copied {m['files']} files from {CANONICAL} at {m['commit'][:12]}")
    problems, is_mirror, manifest = check(args.root)
    kind = 'mirror' if is_mirror else 'canonical copy'
    if problems:
        print(f'❌ {kind} does not match its manifest ({len(problems)} problems):')
        for p in problems[:30]:
            print('  ', p)
        return 1
    print(f"✅ {kind} matches its manifest ({len(manifest['files'])} files)")
    return 0


if __name__ == '__main__':
    sys.exit(main())
