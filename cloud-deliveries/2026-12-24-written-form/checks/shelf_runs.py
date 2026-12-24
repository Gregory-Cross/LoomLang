"""shelf_runs.py CLONE EVALUATOR SHELF-TEXTS PART: both inputs of each shelf program, from the old document and from the text
without the old names: ending, price, steps, and the length of the record. PART is 0 or 1 of 2."""
import importlib.util, json, pathlib, subprocess, sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tool'))
import loomtext as L
clone, exe, texts, part = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]), int(sys.argv[4])
spec = importlib.util.spec_from_file_location('shelf', clone / 'examples/run.py'); shelf = importlib.util.module_from_spec(spec); spec.loader.exec_module(shelf)
def go(t, kind, x):
    doc, b, _ = shelf.make_start(t, kind, x)
    if any(s[0] == 'prim' and s[1] not in L.OLD for d in t['program']['definitions'].values() for s in d['sites'].values()): doc['context']['descriptors']['profile'] = 'a4-pair'
    b = shelf.raw(doc); p = subprocess.run([exe, doc['batch'] + '/' + doc['start'], 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=60)
    if p.returncode: return 'refused', p.stderr.decode()[:200], 0, 0
    end, paid, n = shelf.observe(p.stdout, doc); return shelf.raw(end).decode(), paid, n, len(p.stdout)
bad = 0
for i, row in enumerate(json.loads((clone / 'examples/catalogue.json').read_text())):
    if i % 2 != part: continue
    t = json.loads((clone / 'examples' / row['name'] / 'program.json').read_text()); new = L.Program((texts / (row['name'][:2] + '-p.loom')).read_text()).doc
    for a in json.loads((clone / 'examples' / row['name'] / 'answers.json').read_text()):
        x = json.loads((clone / 'examples' / row['name'] / a['input']).read_text()); o, n = go(t, row['kind'], x), go(new, row['kind'], x)
        ok = o[:3] == n[:3] and o[1] == a['paid'] and json.loads(o[0]) == a['ending']; bad += not ok
        print(row['name'], a['input'], 'same' if ok else f'DIFFERENT {o} {n}', o[0][:40], o[1], o[2], 'steps; record', o[3], '->', n[3], f'{100 * n[3] / o[3] - 100:+.0f} %')
sys.exit(bad > 0)
