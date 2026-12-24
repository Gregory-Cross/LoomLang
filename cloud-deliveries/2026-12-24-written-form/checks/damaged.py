"""damaged.py EVALUATOR FROM TO: texts with one to three random changes. The tool must answer each with a document or a refusal
that names a line, never break off; and what it takes, the evaluator has to take too."""
import collections, pathlib, random, re, subprocess, sys
sys.dont_write_bytecode = True
root = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(root / 'tool'))
import loomtext as L
texts = [p.read_text() for p in [*sorted((root / 'programs').glob('*.loom')), *sorted((root / 'trial').glob('*.loom')), *(root / f'shelf/{n}-{k}.loom' for n in ('02', '03', '05', '06', '07', '14', '15') for k in 'pe')]]
count = collections.Counter()
for seed in range(int(sys.argv[2]), int(sys.argv[3])):
    r = random.Random(seed); t = r.choice(texts)
    if '\ninput' not in t: t += '\ninput <1, 2>\ngrant 600 200\n'
    t = re.sub(r'grant \d+ \d+', 'grant 600 200', t); parts = re.split(r'(\s+|\w+|\W)', t); parts = [p for p in parts if p]
    for _ in range(r.randint(1, 3)):
        i = r.randrange(len(parts)); k = r.randrange(4)
        if k == 0: del parts[i]
        elif k == 1: parts.insert(i, r.choice(parts))
        elif k == 2: parts[i] = r.choice(parts)
        else: j = r.randrange(len(parts)); parts[i], parts[j] = parts[j], parts[i]
    t = ''.join(parts)
    try: doc = L.Program(t).doc
    except L.Refused as e: count['refused with a line' if re.match(r'line \d+: ', str(e)) else 'BAD: refused without a line'] += 1; continue
    except Exception as e: count['BAD: broke off'] += 1; print(seed, type(e).__name__, e); continue
    if 'batch' not in doc: count['taken, no start'] += 1; continue
    b = L.raw(doc).encode(); p = subprocess.run([sys.argv[1], doc['batch'] + '/' + doc['start'], 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True)
    if p.returncode or b'"pre-entry"' in p.stdout.splitlines()[-1]: count['BAD: the evaluator refuses'] += 1; print(seed, (p.stderr or p.stdout)[:160])
    elif L.raw(L.Program(L.write(doc)).doc) != L.raw(doc): count['BAD: does not come back'] += 1; print(seed, 'back')
    else: count['taken, runs, comes back'] += 1
print(dict(count)); sys.exit(any(k.startswith('BAD') for k in count))
