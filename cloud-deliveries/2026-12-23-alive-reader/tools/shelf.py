"""python3 shelf.py IMAGE PROFILE FOLDER_OF_STARTS : for every start of the shelf, with large grants, what is alive at the most under both rules of [Q2],
the parts at that moment, the pair paid, cells of the start, b(P) of BOUND.md, depth, longest line of the record and memory of the image."""
import json, sys, os, subprocess, concurrent.futures as F; sys.dont_write_bytecode = True
from pathlib import Path
from count import count, bits
def cells(doc):
    s = {}
    def c(k):
        e = doc['pool'][k]
        if k not in s: s[k] = bits(e) if isinstance(e, int) else 1 + len(e[1]) if e[0] == 'tuple' else 2
    for k in doc['pool']: c(k)
    return sum(s.values())
def frame(doc):
    "largest F of A-g over the definitions"
    best = 0
    for d, z in doc['program']['definitions'].items():
        S = z['sites']
        def r(x):
            n = S[x]; k = n[0]
            if k in ('local', 'literal'): return 1
            if k == 'let': return max(r(n[1]), 1 + r(n[2]))
            if k == 'case_of': return max([1, r(n[1])] + [1 + r(b) for _, b in n[3]] + ([r(n[4])] if n[4] else []))
            kids = n[1] if k == 'tuple' else [n[3]] if k == 'case' else [n[1]] if k == 'length' else n[1:3] if k == 'get' else n[2]
            return max([1] + [i + r(x) for i, x in enumerate(kids)])
        def vars(p): return 1 if p[0] == 'var' else sum(map(vars, p[3]))
        B = r(z['root']) if 'root' in z else max(sum(map(vars, q['patterns'])) + r(q['body']) for q in z['rules'])
        best = max(best, 1 + len(z['parameters']) + B)
    return best
def job(a):
    f, img, profile = a; doc = json.loads(f.read_text()); given = doc['grant']; doc['grant'] = {'W': 10**9, 'C': 10**9, 'L': 10**9}; doc['context']['descriptors']['profile'] = profile
    m, l = count(doc), count(doc, last=True); b = json.dumps(doc, ensure_ascii=False).encode()
    code = "import sys,resource,subprocess as s\np=s.Popen([sys.argv[1],sys.argv[2],'ordinary','program-stdin',sys.argv[3]],stdout=s.PIPE)\nt=m=0\nfor l in p.stdout: t+=len(l);m=max(m,len(l))\np.wait()\nprint(p.returncode,t,m,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss//1024)\nsys.stdout.buffer.write(l)"
    o = subprocess.run([sys.executable, '-c', code, img, doc['batch'] + '/' + doc['start'], str(len(b))], input=b, capture_output=True).stdout.decode().split('\n'); q = json.loads(o[1])
    ok = q['largest_alive'] == m.largest
    return '%-24s %-9s %7d %6d %6d %5d+%-4d %6d %5d %4d %5d %9s %8s %4s %s' % (f.parent.name[:24] if f.name.startswith('start') else f.stem[:24], m.end, m.w, m.c, m.largest, *m.peak_at, l.largest, cells(doc), frame(doc), m.depth, *o[0].split()[1:], 'same' if ok else 'DIFFER image %s' % q['largest_alive'])
if __name__ == '__main__':
    print('%-24s %-9s %7s %6s %6s %10s %6s %5s %4s %5s %9s %8s %4s' % ('start', 'end', 'work', 'constr', 'scope', 'val+calls', 'last', 'start', 'b(P)', 'depth', 'record', 'line', 'MB'))
    fs = sorted(p for p in Path(sys.argv[3]).rglob('*.json') if '"program"' in p.read_text() and '"grant"' in p.read_text())
    with F.ThreadPoolExecutor(3) as e:
        for x in e.map(job, [(f, sys.argv[1], sys.argv[2]) for f in fs]): print(x, flush=True)
