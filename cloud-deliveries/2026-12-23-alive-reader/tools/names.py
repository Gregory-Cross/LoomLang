"""python3 names.py FOLDER_OF_STARTS : peak of the shelf with four ways to let go of a name."""
import json, sys; sys.dont_write_bytecode = True
from pathlib import Path; from count import count
print('%-26s %7s %7s %7s %7s' % ('start', 'scope', 'rules', 'tail', 'last'))
for f in sorted(p for p in Path(sys.argv[1]).rglob('*.start.json')):
    d = json.loads(f.read_text()); d['grant'] = {'W': 10**9, 'C': 10**9, 'L': 10**9}; print('%-26s %7d %7d %7d %7d' % (f.name.replace('.start.json', '')[:26], *[count(d, last=x).largest for x in (False, 'rules', 'tail', True)]))
