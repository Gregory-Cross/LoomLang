"""names.py TEXT...: how many expressions that an edit does not touch get another name? One line or sign is added at
each possible place in turn, for three rules of naming. A name of the writer (the 0622 form) never changes by itself."""
import collections, sys
sys.dont_write_bytecode = True; sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/tool')
import loomtext as L
def names(prog):
    prog.lines, prog.sites = {}, {}; prog.build(); out = {}
    count = collections.Counter()
    for (f, s), n in prog.sites.items(): count[f] += 1; out[id(n)] = [(f, s), (f, count[f])]
    def path(n, p):
        out[id(n)].append(p)
        for i, m in enumerate(n.parts): path(m, p + (i,))
    for f, d in prog.defs.items():
        for i, b in enumerate([d['root']] if d['rules'] is None else [r[1] for r in d['rules']]): path(b, (f, i))
    return out
def places(prog):
    """Yields (kind of place, get, set) for each expression."""
    for f, d in prog.defs.items():
        if d['rules'] is None: yield 'block', d['root'], lambda n, d=d: d.__setitem__('root', n)
        else:
            for i, r in enumerate(d['rules']): yield 'block', r[1], lambda n, d=d, i=i: d['rules'].__setitem__(i, (d['rules'][i][0], n, *d['rules'][i][2:]))
        stack = [d['root']] if d['rules'] is None else [r[1] for r in d['rules']]
        while stack:
            n = stack.pop()
            for i, m in enumerate(n.parts):
                stack.append(m); block = n.op == 'let' and i == 1 or n.op == 'look' and i > 0
                yield 'block' if block else 'part', m, lambda x, n=n, i=i: n.parts.__setitem__(i, x)
num = lambda v: L.Node('value', 0, value=v)
let = lambda n: L.Node('let', 0, [num(0), n], name='zz_new', quoted=False)
guard = lambda n: L.Node('look', 0, [num(0), num(0), n], choice='truth', arms=[(0, None)], other=True, style='guard', steps=['then', 'else'], rest=1)
plus = lambda n: L.Node('prim', 0, [n, num(0)], name='add')
total = {k: [0] * 5 for k in ('a let line', 'a guard line', '... + 0 around an expression')}
for file in sys.argv[1:]:
    prog = L.Program(open(file).read()); prog.orders = {}; before = names(prog); here = list(places(prog))
    step = max(1, len(here) // 60)
    for kind, n, put in here[::step]:
        for what, make in (('a let line', let), ('a guard line', guard), ('... + 0 around an expression', plus)):
            if what[2] != '.' and what != '... + 0 around an expression' and kind != 'block': continue
            if what[0] == '.' and L.ends_in_choice(n): continue
            new = make(n); put(new)
            try: after = names(prog)
            except L.Refused: put(n); continue
            put(n); t = total[what]; t[0] += 1; t[1] += len(before)
            for k, old in before.items():
                for j in range(3): t[2 + j] += after[k][j] != old[j]
print('| Added | edits | names of others looked at | changed by my rule | by a counter | by the bare path |\n|---|---:|---:|---:|---:|---:|')
for k, (n, a, m, c, p) in total.items(): print(f'| {k} | {n} | {a} | {m} ({100 * m / a:.2f} %) | {c} ({100 * c / a:.2f} %) | {p} ({100 * p / a:.2f} %) |')
