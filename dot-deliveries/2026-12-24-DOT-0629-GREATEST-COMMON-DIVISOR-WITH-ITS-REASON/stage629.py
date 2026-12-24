"""Verify staged public bytes and stage final E4 Linux reference sources; no Git."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

q = Path(sys.argv[1])
out = Path(sys.argv[2])
man = json.loads((q/'public-inputs.json').read_bytes())
card = (q/'card.md').read_bytes()
pointer = json.loads((q/'pointer.json').read_bytes())
assert hashlib.sha256(card).hexdigest() == pointer['sha256']
assert man['number'] == pointer['number'] and man['pin'] == pointer['base']
paths = set()
for row in man['files']:
    p = Path(row['path'])
    assert not p.is_absolute() and '..' not in p.parts
    data = (q/'inputs'/p).read_bytes()
    assert len(data) == row['bytes'] and hashlib.sha256(data).hexdigest() == row['sha256'], p.name
    paths.add(p)
print('Verified', len(man['files']), 'bound file records', len(paths), 'public paths')
src = q/'inputs'
shutil.copytree(src/'reference/ocaml', out/'reference/ocaml')
shutil.copytree(src/'reference/lean', out/'reference/lean')
series = src/'cloud-deliveries/2026-12-24-last-lines-four/series'
way=src/'cloud-deliveries/2026-12-24-three-proofs-read'
waya=[next((way/'clean').glob(f'{i:02d}-*.patch')) for i in range(1,7)]
waya += [next((way/'series').glob(f'{i:02d}-*.patch')) for i in range(2,5)]
waya += [next((way/'clean').glob(f'{i:02d}-*.patch')) for i in (10,11)]
for patch in waya+sorted(series.glob('*.patch')):
    parts = [x for x in patch.read_bytes().split(b'diff --git ')[1:]
             if x.startswith((b'a/reference/ocaml/', b'a/reference/lean/'))]
    if not parts:
        continue
    ps = subprocess.run(['patch','-p1','--batch','--forward'], cwd=out,
                        input=b''.join(b'diff --git '+x for x in parts),
                        capture_output=True, timeout=20)
    print(patch.name, len(parts), 'reference file sections, exit', ps.returncode)
    if ps.returncode:
        raise SystemExit('patch refused: '+ps.stdout.decode().splitlines()[-1])
