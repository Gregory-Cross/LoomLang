"""compare.py KIND READER.js FROM TO [shelf folders]: the tool in TOOL against a second reader, on the same texts.
KIND shelf | drawn | texts | wrong. Same = the same document, byte for byte, or both refuse at the same line.
wrong: texts with one to three random changes; FROM..TO counts texts that the tool refuses."""
import os, sys, json, random, re, subprocess, tempfile, pathlib, collections
sys.dont_write_bytecode = True
root = pathlib.Path(os.environ['TOOL']).parent; sys.path[:0] = [os.environ['TOOL'], str(root / 'checks')]
import loomtext as L, draw
kind, js, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
def tool(t):
    try: return ('doc', L.raw(L.Program(t).doc))
    except L.Refused as e: m = re.match(r'line (\d+): (.*)', str(e), re.S); return ('line', int(m[1]), m[2]) if m else ('line', 0, str(e))
    except RecursionError: return ('line', 0, 'too deep')
shelf = [p for p in sorted(root.glob('*/*.loom')) if p.parent.name in ('shelf', 'programs', 'trial')]
texts = []
if kind == 'shelf': texts = [(str(p.relative_to(root)), p.read_text()) for p in shelf]
if kind == 'drawn':
    for i in range(a, b):
        d = draw.draw(i)
        for plain in (False, True):
            try: texts.append((f'{i}{"p" * plain}', L.write(d, plain)))
            except L.Refused: pass
if kind == 'texts':
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import draw_text; texts = [(str(i), draw_text.draw(i)) for i in range(a, b)]
if kind == 'wrong':
    sys.argv = ['wrong']; src = (root / 'checks/wrong.py').read_text(); env = {'__file__': str(root / 'checks/wrong.py')}
    exec(src[:src.index('bad = 0')], env)
    if a == 0: texts = [(w[0], w[3]) for w in env['WRONG']]
    small = [p.read_text() for p in shelf if p.stat().st_size < 2500]; i = a
    while len(texts) < b - a:
        i += 1; r = random.Random(i); t = r.choice(small); parts = [p for p in re.split(r'(\s+|\w+|\W)', t) if p]
        for _ in range(r.randint(1, 2)):
            j = r.randrange(len(parts)); k = r.randrange(4)
            if k == 0: del parts[j]
            elif k == 1: parts.insert(j, r.choice(parts))
            elif k == 2: parts[j] = r.choice(parts)
            else: m = r.randrange(len(parts)); parts[j], parts[m] = parts[m], parts[j]
        t = ''.join(parts)
        if tool(t)[0] == 'line': texts.append((f'random {i}', t))
with tempfile.TemporaryDirectory() as tmp:
    files = []
    for i, (_, t) in enumerate(texts): p = f'{tmp}/{i:05}'; open(p, 'w', newline='').write(t); files.append(p)
    got = [json.loads(x) for c in range(0, len(files), 500) for x in subprocess.run(['node', js, *files[c:c + 500]], capture_output=True, text=True, check=True).stdout.splitlines()]
assert len(got) == len(texts)
n = collections.Counter()
for (name, t), g in zip(texts, got):
    x = tool(t); y = ('doc', g['doc']) if 'doc' in g else ('line', g['line'], g['refused'])
    if x[0] == y[0] == 'doc': k = 'same document' if x[1] == y[1] else 'OTHER DOCUMENT'
    elif x[0] == y[0]: k = 'refused at the same line' if x[1] == y[1] else 'REFUSED AT ANOTHER LINE'
    else: k = 'ONLY THE TOOL TAKES IT' if x[0] == 'doc' else 'ONLY THE SECOND READER TAKES IT'
    n[k] += 1
    if k.isupper() and '-v' in os.environ.get('V', ''): print('=====', name, k, '\n  tool:', *x[1:] if x[0] == 'line' else ['doc'], '\n  js:  ', *y[1:] if y[0] == 'line' else ['doc']); os.environ.get('V') == '-vv' and print(t)
print(kind, len(texts), 'texts:', dict(n)); sys.exit(any(k.isupper() for k in n))
