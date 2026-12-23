"""panel.py FIRST LAST IMAGE BLIND MODEL READER OLD : the models on drawn programs, and the image with the trial switch.
Each program runs with ample grants, then with L = peak, L = peak-1, and one drawn short W, C, L. One JSON line per program."""
import sys, json, random, subprocess, importlib.util, os, multiprocessing, collections, contextlib, io
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import gen; from alive import Run, big; import e3
def load(p, n):
    sys.path.insert(0, os.path.dirname(p)); q = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m
def starts(i, wild=False):
    d = gen(i, wild); r = Run(d).run(); P = r['peak']; g = random.Random(i * 7 + 1); w, c = r['paid']
    return [d, {**d, 'L': P}, {**d, 'L': P - 1}, {**d, 'W': g.randrange(0, w + 2), 'C': g.randrange(0, c + 2), 'L': g.randrange(0, P + 2)}]
def image(d, r, exe, noL=False):
    """Peak, end, paid pair, and each request (site, V, R, g, fits) of the image against this evaluator's."""
    x = e3.call(exe, e3.start(d), True, d['L'], timeout=50)
    if x['end'].startswith('pre-entry') or x['rc'] != 0: return x['end'] if x['rc'] == 0 else 'refused: ' + ' '.join(x['err'])[:60].split(' at ')[0]
    mine = [[e['site'][0], 'entry' if e['row'] == 'entry' else e['site'][1], e['V'], e['R'], e['g'], 'refused' if e['outcome'] == 'live' else 'fits'] for e in r['events'] if e['outcome'] not in ('work', 'construction')]
    a = (x['peak'], x['end'], x['live']); b = (r['peak'], r['outcome'], mine)
    return 'same' if a == b else 'DIFFERENT %s' % [k for k, p, q in zip(('peak', 'end', 'requests'), a, b) if p != q]
def part(a):
    lo, hi, exe, blind, model, reader, old = a; out = []
    def go():
        M, O, C = load(model, 'model'), load(old, 'old'), load(os.path.join(os.path.dirname(model), 'check.py'), 'chk')
        ds = [(i, k, d) for i in range(lo, hi) for k, d in enumerate(starts(i))]
        text = ''.join(json.dumps(d) + '\n' for _, _, d in ds).encode()
        B = [subprocess.run([sys.executable, '-I', '-B', *c], input=text, capture_output=True, timeout=100).stdout.splitlines() for c in ([blind, '--visits=event'], [blind], [reader])]
        for n, (i, k, d) in enumerate(ds):
            r = Run(d).run(); res = {'i': i, 'k': k, 'end': r['outcome'], 'peak': r['peak'], 'rows': dict(collections.Counter(e['row'] for e in r['events']))}
            js = json.loads(json.dumps(r))
            for nm, l in zip(('blind-event', 'blind-reach', 'reader'), B): res[nm] = n < len(l) and json.loads(l[n]) == js
            try: res['model'] = json.loads(json.dumps(M.Eval(d).run())) == js
            except Exception as e: res['model'] = type(e).__name__
            if k == 0:
                try: res['old'] = C.projection(O.Model(C.convert(d)).run()) == C.projection(js)
                except Exception as e: res['old'] = type(e).__name__
            res['image'] = image(d, r, exe); out.append(res)
    big(go); return out
if __name__ == '__main__':
    lo, hi = int(sys.argv[1]), int(sys.argv[2]); step = 25
    with multiprocessing.Pool(4) as p:
        for o in p.imap(part, [(a, min(a + step, hi), *sys.argv[3:]) for a in range(lo, hi, step)]):
            for x in o: print(json.dumps(x), flush=True)
