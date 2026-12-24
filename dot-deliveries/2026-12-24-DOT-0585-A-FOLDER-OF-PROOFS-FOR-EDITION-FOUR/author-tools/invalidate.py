# Remove only this card's fresh compiled outputs depending on specified changed source(s).
from pathlib import Path
import sys
q=Path('q0585');root=q/'stage/reference/lean';obj=q/'fresh/olean'
changed=set(sys.argv[1:])
deps={}
for tree in ['E3','E3-shelf','E4','E4-shelf']:
 for f in (root/tree).rglob('*.lean'):
  if 'checks' in f.parts:continue
  m='.'.join(f.relative_to(root/tree).with_suffix('').parts)
  deps[m]=[x for l in f.read_text().splitlines() if l.startswith('import ') for x in l.split()[1:]]
while True:
 extra={m for m,ds in deps.items() if set(ds)&changed}-changed
 if not extra:break
 changed|=extra
for m in sorted(changed):
 p=obj/(m.replace('.','/')+'.olean')
 if p.exists():p.unlink();print('invalidated',m)
