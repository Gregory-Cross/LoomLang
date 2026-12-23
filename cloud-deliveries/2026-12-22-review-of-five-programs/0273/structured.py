"""Counter-check of the claim 'numbers win only on (nearly) empty graphs': structured graphs with few cliques and many edge looks.
usage: structured.py KIND:n ...   KIND = B complete bipartite in halves; I bipartite with alternating labels; T complete tripartite; S star (centre 0); M perfect matching"""
import sys; sys.path.insert(0, '.')
ARGS, sys.argv[1:] = sys.argv[1:], []
from sweep import run
def graph(k, n):
    h = n//2
    f = {'B': lambda i, j: (i < h) != (j < h), 'I': lambda i, j: (i-j) % 2 == 1, 'T': lambda i, j: i*3//n != j*3//n,
         'S': lambda i, j: i != j and 0 in (i, j), 'M': lambda i, j: i != j and i//2 == j//2}[k]
    return [[int(f(i, j)) for j in range(n)] for i in range(n)]
for a in ARGS:
    k, n = a.split(':'); A = graph(k, int(n)); o = {x: run(x, A) for x in ('raw', 'truth', 'D', 'E')}
    assert len({v[0] for v in o.values()}) == 1
    b = min(o['D'][1].W, o['E'][1].W)
    print(a, 'max', o['raw'][0], {x: v[1].W for x, v in o.items()}, 'number/raw %.2f number/truth %.2f' % (b/o['raw'][1].W, b/o['truth'][1].W), flush=True)
