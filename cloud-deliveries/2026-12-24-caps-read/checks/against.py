"""The three caps for 25 beside each other, on inputs of panel.py: dot/0699 (tight and short), the branch, and the branch with the actual exponents.

    python -B against.py TREE [seconds]    TREE: with the patches in"""
import json, math, random, sys, time
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; tree = Path(sys.argv[1]); secs = float(sys.argv[2]) if len(sys.argv) > 2 else 15
sys.path[:0] = [str(HERE), str(tree/'examples')]
import price, proved, run
from proved import b, q
def parts(v):
    h, s, P, W = v; t = 2*h-1; Q = [u for r in W for u in r[2]]; terms = [*P, *Q]; size = lambda p: sum(u[0]+u[1] for u in p); at = lambda e: sum(x*t**i for i, x in enumerate(e))
    N = max([0]+[len(u[2]) for u in terms])
    K = max([size(P)+sum((i+j)*size(p)**2 for i, j, p in W)]+[size(p)**2 for *_, p in W]+[i+j for i, j, _ in W])
    return h, s, t, N, K, len(terms), len(W), sum(len(u[2]) for u in terms), max([0]+[at(u[2]) for u in P]), max([0]+[at(u[2]) for u in Q])
def dot(v):                       # dot/0699, TIGHT-FORM.md and lean/TightWhole.lean
    h, s, t, N, K, m, k, V, jp, jq = parts(v); J = max(jp, jq); E = s*J; L = b(max(4, 2*h, s, J, E, m, k, N, V, K)); M = L+E; X = L+2*E
    U = 2**b(E)-1; S = 3*L+2*b(E)+2*U+4*b(2*(L+U+2))
    return ((V+m)*(L*L+29*L+24*q(L)+31)+(m+k+1)*(M*M+53*M+36*q(M)+74+2*S)+(k+1)*(7*X*X+127*X+96*q(X)+99)+30*L+16*q(L)+71,
            (V+m)*(3*L+4)+(m+k+1)*(10*M+8)+(k+1)*(16*X+6)+5*L+4)
def short(v):                     # dot/0699, SHORT-FORM.md
    h, s, t, N, K, m, k, V, jp, jq = parts(v); I = t**N-1; E = s*I; B = b(max(4, 2*h, s, I, E, m, k, N, V, K))+2*E
    return (V+m)*(B*B+53*B+79)+(m+k+1)*(B*B+103*B+170)+(k+1)*(7*B*B+223*B+291)+46*B+103, (V+m)*(3*B+4)+(m+k+1)*(10*B+8)+(k+1)*(16*B+6)+5*B+4
def actual(v):                    # the branch's formula with s * the greatest number that the exponents really make: S for the squares, E for all
    h, s, P, W = v; _, _, t, N, K, m, k, V, jp, jq = parts(v); S = s*jq; E = s*max(jp, 2*jq)
    n = b(max([4, 2*h, s, E, max(jp, jq), N, K, len(P), len(W)]+[len(p) for *_, p in W]))
    U = 2**b(E); shl = lambda S: 3*n+2*b(S)+2*(2**b(S)-1)+4*b(2*(n+2**b(S)-1+2))
    poly = lambda S: (n*n+44*n+32*q(n)+77+2*shl(S)+10*(n+S)+8*q(n+S), 6*n+4*(n+S)+6); end = lambda S: (3*(n+S)+4*n+4*q(n)+13, 6)
    square = 2*n*n+62*n+36*q(n)+99+3*(n+S)**2+30*(n+S)+24*q(n+S)+2*n*(n+E)+30*(n+E)+32*q(n+E), 6*n+9*(n+E)+6
    return proved.add(proved.times(V, (n*n+29*n+24*q(n)+31, 3*n+4)), proved.times(len(P), poly(E)), proved.times(m-len(P), poly(S)), end(E), proved.times(k, end(S)), proved.times(k, square),
                      (4*(n+E)+4*q(n+E)+13*n+12*q(n)+20, n+6), (30*n+16*q(n)+71, 5*n+4))
source = (HERE/'panel.py').read_text(); name = '25-never-negative'; kind = 'squares'
sp = dict(R=random.Random(24), math=math, defaultdict=defaultdict, run=run, kind=kind, json=json, tree=tree, name=name); exec(source[source.index('def pell(d)'):source.index('assert len(sixty)')], sp)
meter = price.Meter(json.loads((tree/'examples'/name/'program.json').read_text())); F = {'branch': proved.squares, '0699 tight': dot, '0699 short': short, 'actual exponents': actual}
def look(d):
    v = run.adapt(kind, d)[0]; _, w, c = meter.run(price.value(v)); return (w, c), {k: f(v) for k, f in F.items()}
def report(rows, title):
    print(f'{title}, {len(rows)} inputs; the cap divided by the price: least, middle, most')
    for k in F:
        for i, n in enumerate(('work', 'construction')):
            r = sorted(c[k][i]/p[i] for p, c in rows); print(f'  {k:17} {n:13} {r[0]:8.2f} {r[len(r)//2]:8.2f} {r[-1]:10.1f}', f'  below the price {sum(x < 1 for x in r)}', f'  under the branch {sum(c[k][i] < c["branch"][i] for _, c in rows)}, over {sum(c[k][i] > c["branch"][i] for _, c in rows)}')
if __name__ == '__main__':
    for f in ('input-1.json', 'input-2.json', 'input-3.json'):
        p = tree/'examples'/name/f
        if p.exists(): a, c = look(json.loads(p.read_text())['data']); print(f, 'pays', a, c)
    report([look(d) for d in sp['sixty']], 'the sixty')
    t = time.time(); rows = []
    while time.time()-t < secs: rows.append(look(sp['some']()))
    report(rows, 'a search')
