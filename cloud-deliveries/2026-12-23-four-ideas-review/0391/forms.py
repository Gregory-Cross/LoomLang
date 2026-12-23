"""Question 2. Every small value, every way to share storage, many orders of names: one text each,
and different values different texts. Usage: forms.py STUDY_DIR"""
import itertools, random, sys
sys.path.insert(0, sys.argv[1])
import own
SIZE = 6
NATS, TAGS = ("0", "1", "10"), (("a", "0"), ("a", "1"), ("b", "0"))

def values(n, memo={}):      # n = number of nodes of the tree
    if n not in memo:
        out = [("n", x) for x in NATS] if n == 1 else []
        out += [("c",) + t + (v,) for t in TAGS for v in values(n - 1)] if n > 1 else []
        def seqs(m):
            if m == 0: yield (); return
            for k in range(1, m + 1):
                for v in values(k):
                    for rest in seqs(m - k): yield (v,) + rest
        out += [("t", s) for s in seqs(n - 1)]
        memo[n] = out
    return memo[n]

def stores(vector):
    """All DAG stores that unfold to the vector: each occurrence takes an existing equal body or a new one."""
    def place(v, bodies):
        for i, (b, w) in enumerate(bodies):
            if w == v: yield i, bodies
        kids = [] if v[0] == "n" else list(v[1]) if v[0] == "t" else [v[3]]
        for refs, bs in place_all(kids, bodies):
            body = v if v[0] == "n" else ("t", refs) if v[0] == "t" else v[:3] + (refs[0],)
            yield len(bs), bs + [(body, v)]
    def place_all(vs, bodies):
        if not vs: yield (), bodies; return
        for r, bs in place(vs[0], bodies):
            for rest, cs in place_all(vs[1:], bs): yield (r,) + rest, cs
    return place_all(list(vector), [])

def renamed(bodies, roots, order):
    f = dict(enumerate(order))
    st = {f[i]: b if b[0] == "n" else ("t", [f[k] for k in b[1]]) if b[0] == "t" else b[:3] + (f[b[3]],)
          for i, (b, _) in enumerate(bodies)}
    return st, [f[r] for r in roots]

def run(table, other=None, size=SIZE):
    rng, seen, count = random.Random(391), {}, [0, 0, 0]
    vectors = [(v,) for n in range(1, size + 1) for v in values(n)]
    small = [v for n in (1, 2) for v in values(n)]
    vectors += list(itertools.product(small, small)) + list(itertools.product(small[:6], repeat=3))
    for vec in vectors:
        count[0] += 1; first = None
        for roots, bodies in stores(vec):
            count[1] += 1; k = len(bodies)
            orders = itertools.permutations(range(k)) if k <= 3 else [list(range(k)), list(range(k))[::-1]] + [rng.sample(range(k), k) for _ in range(2)]
            for o in orders:
                st, rs = renamed(bodies, roots, list(o)); b = table(st, rs); count[2] += 1
                if first is None: first = b
                if b != first: return "FAULT equal values, two texts: %r" % (vec,), count
                if other and other(st, rs) != b: return "FAULT writers differ: %r" % (vec,), count
        if seen.setdefault(first, vec) != vec: return "FAULT two values, one text: %r %r" % (seen[first], vec), count
        try: back = tuple(own.unfold(*own.read(first)))
        except own.Refused as e: back = "refused: %s" % e
        if back != vec: return "FAULT does not read back: %s" % first.decode().strip(), count
    return "agree", count

if __name__ == "__main__":
    import answer
    def study(st, rs):
        n = len(st)
        return answer.wire(answer.canonical([[st[i][0], list(st[i][1])] if st[i][0] == "t" else list(st[i]) for i in range(n)], rs))
    r, c = run(own.table, study)
    print("own writer and answer.py: %s; %d value vectors, %d stores, %d renamings" % ((r,) + tuple(c)))
    # planted faults
    def by_name(st, rs):         # a row for each body, not for each content
        rows, tags, row = [], [], {}
        def go(x):
            if x in row: return row[x]
            b = st[x]
            if b[0] == "n": r = b
            elif b[0] == "t": r = ("t",) + tuple([go(k) for k in b[1]])
            else:
                k = go(b[3]); tags.append(b[1:3]) if b[1:3] not in tags else None
                r = ("c", tags.index(b[1:3]), k)
            row[x] = len(rows); rows.append(r); return row[x]
        roots = [go(x) for x in rs]
        return own.write(tags, rows, roots)
    def name_order(st, rs):      # rows in the order of forming
        t, rows, roots = own.rows_of(st, sorted(st)); 
        return own.write(t, rows, [roots[sorted(st).index(r)] for r in rs])
    def no_ordinal(st, rs):
        return own.table({k: b[:2] + ("0",) + b[3:] if b[0] == "c" else b for k, b in st.items()}, rs)
    for f in (by_name, name_order, no_ordinal): print("planted", f.__name__, "->", run(f, size=4)[0][:90])
