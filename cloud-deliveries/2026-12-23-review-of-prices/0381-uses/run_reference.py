"""The same starts in the reference evaluator (base feefe95b with the four E4 patches). Usage: run_reference.py REF_BINARY panel.jsonl"""
import sys, loomkit
from rivals import *
def ref(doc, tool):
    b = doc.encode(); r = subprocess.run([tool, 'R/t', 'ordinary', 'program-stdin', str(len(b))], input=b, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    if r.returncode: return f'exit {r.returncode}: {r.stderr[-200:]}'
    ls = [json.loads(l) for l in r.stdout.split(b'\n') if l.startswith(b'{')]; ev = [l for l in ls if l['kind'] == 'private-event']; res = ls[-1]['projection'].get('result')
    return (res if isinstance(res, int) else eval(res.replace('⟨', '(').replace('⟩', ',)')), *ev[-1]['committed_pair'], len(ev))
todo = [(a, e, i) for a, e, i in CASES]; seen = set()
for line in open(sys.argv[2]):
    r = json.loads(line); t, n = r['task'], r['n']
    if (t, n) in seen: continue
    seen.add((t, n)); v = tuple(r['v']) if t != 3 else r['v'][0]
    for w in (1, 2): todo.append((f'{WAYS[t][0]} {n} {("", "with", "without")[w]}', WAYS[t][w](n), v))
same = 0
for name, e, v in todo:
    m = model(e, v)[:4]; g = ref(document(e, v), sys.argv[1])
    if g == m: same += 1
    else: print('NOT EQUAL', name, 'reference', g, 'mine', m)
print('starts', len(todo), 'equal in answer, W, C, events', same); sys.exit(same != len(todo))
