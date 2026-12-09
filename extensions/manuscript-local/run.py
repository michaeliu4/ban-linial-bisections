#!/usr/bin/env python3
"""Replay the manuscript's local raw words, cap counts and all 14 birth cubes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    manifest = json.loads((HERE / 'MANIFEST.json').read_text())
    for row in manifest['files']:
        path = (HERE / row['path']).resolve()
        require(HERE in path.parents and path.is_file(), 'Missing or nonlocal input')
        raw = path.read_bytes()
        require(len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256'], 'Integrity mismatch: ' + row['path'])
    for stem in ('check_words', 'check_births'):
        proc = subprocess.run([sys.executable,str(HERE / (stem+'.py'))],check=True,capture_output=True,text=True)
        require(not proc.stderr, 'Unexpected checker stderr')
        result = json.loads(proc.stdout)
        expected = json.loads((HERE / (stem+'-expected.json')).read_text())
        require(result == expected and result['passed'], 'Recomputed results differ: ' + stem)
        print('PASS ' + stem + ': complete recomputed output matches expected JSON')
    print('PASS all manuscript-local checks')


if __name__ == '__main__':
    main()
