"""Graph sources and document builders (reviewer 0273)."""
import json, random, copy
S='/tmp/claude-0/-home-user-LoomLang/85ea25ac-bc9e-5bb5-bb04-0f2fc8f4eb45/scratchpad/'
RAW = json.load(open(S+'src/0264/paley13-raw.json'))
def labelled(n, code):
    """all labelled graphs: bit k of code = pair k in order (0,1),(0,2),..,(1,2).. (lexicographic)"""
    A = [[0]*n for _ in range(n)]; k = 0
    for i in range(n):
        for j in range(i+1, n):
            if code >> k & 1: A[i][j] = A[j][i] = 1
            k += 1
    return A
def paley(q):
    r = {x*x % q for x in range(1, q)}
    return [[int(i != j and (j-i) % q in r) for j in range(q)] for i in range(q)]
def gnp(n, p, seed):
    R = random.Random(seed); A = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1, n):
            if R.random() < p: A[i][j] = A[j][i] = 1
    return A
def with_graph(doc, A, rows='matrix', start=None, cap=None):
    """put graph A into a copy of doc; rows: 'matrix' (tuple of 0/1), 'truth' (tuple of truth cases), 'mask' (natural)"""
    d = copy.deepcopy(doc); pool = d['pool']
    keep = {k: v for k, v in pool.items() if not (k.startswith('v') or k == 'graph')}
    pool.clear(); pool.update(keep)
    def intern(e):
        for k, v in pool.items():
            if v == e: return k
        k = 'x%d' % len(pool); pool[k] = e; return k
    for x in (0, 1): intern(x)
    labs = []
    for r in A:
        if rows == 'matrix': labs.append(intern(['tuple', [intern(b) for b in r]]))
        elif rows == 'truth': labs.append(intern(['tuple', [intern(['case', 'truth', 2, b, intern(['tuple', []])]) for b in r]]))
        else: labs.append(intern(sum(b << j for j, b in enumerate(r))))
    g = intern(['tuple', labs]); d['admissions'] = {'input': g}
    if start: d['start'] = start; d['context']['program'] = start
    return d
