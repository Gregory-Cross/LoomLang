"""same.py STARTS_DIR EXPECT.jsonl...: my reader against the contributor's stated answers, all a4 starts (values only)."""
import sys, json, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from mini import Prog, show
bad = n = 0
for f in sys.argv[2:]:
    for r in map(json.loads, open(f)):
        if r.get('status', 'RETURN') != 'RETURN': continue
        name = r['name'] + '-' + r['profile'] if 'name' in r else r['kind'] + str(r['digits'])
        v = Prog(json.load(open(f'{sys.argv[1]}/{name}.json'))).run(); n += 1
        t = lambda x: tuple(map(t, x)) if isinstance(x, list) else x
        if v != t(r['result']) and show(v) != show(t(r['result'])): bad += 1; print('DIFFERENT', name, show(v), r['result'])
print('starts', n, 'different', bad)
