"""runs.py EVALUATOR FROM TO: drawn documents in the reference evaluator. The document and the one from its text without
old names must have the same ending, and step for step the same event, row, price, visit; only names may differ."""
import collections, json, pathlib, subprocess, sys
sys.dont_write_bytecode = True
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here.parent / 'tool'), str(here)]
import loomtext as L, draw
def run(exe, prog, data):
    pool = dict(prog['pool']); label = next(k for k in pool)
    doc = {'batch': 'd', 'start': 's', 'context': L.context('a4-pair'), 'pool': pool, 'admissions': {'input': data}, 'offered': ['input'],
           'grant': {'W': 700, 'C': 300}, 'declarations': prog['declarations'], 'program': prog['program'], 'selection': [prog['program']['entry'], 'entry', 1], 'builtin_pool': []}
    b = L.raw(doc).encode(); p = subprocess.run([exe, 'd/s', 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=20)
    if p.returncode: return 'refused', p.stderr.decode().strip().split(' at /')[0][:60]
    rows = [json.loads(x) for x in p.stdout.splitlines()]
    if rows[-1]['kind'] == 'pre-entry': return 'refused before the run', rows[-1]['report']['cause']
    steps = [(r['event'], r['event_debit'], r['requested'], r['settled'], r['visit'] if 'visit' in r else None) for r in rows if r['kind'] == 'private-event']
    end = rows[-1]['projection']; kind = next(k for k in ('result', 'stop', 'failure') if k in end)
    return kind, (end['result'] if kind == 'result' else end[kind].get('axis') if kind == 'stop' else ''), steps
ends, steps, bad = collections.Counter(), 0, 0
for i in range(int(sys.argv[2]), int(sys.argv[3])):
    doc = draw.draw(i)
    try: plain = L.Program(L.write(doc, True)).doc
    except L.Refused: ends['no text without names'] += 1; continue
    by = {L.written(L.Writer(p, True).meant(k)): k for p in [plain] for k in p['pool']}
    data = next(iter(doc['pool'])); other = by.get(L.written(L.Writer(doc, True).meant(data)))
    a, b = run(sys.argv[1], doc, data), run(sys.argv[1], plain, other)
    ends[a[0] + (': ' + a[1] if a[0].startswith('refused') else '')] += 1; steps += len(a[2]) if len(a) > 2 else 0
    if a != b: bad += 1; print('DIFFERENT', i, a[:2], b[:2])
print(dict(ends), steps, 'steps compared,', bad, 'differ'); sys.exit(bad > 0)
