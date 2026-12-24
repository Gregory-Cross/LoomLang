L = ["literal", "k1"]; OLDNEW = [("t0", "55"), ("t2", "55"), ("t3", "55"), ("t4", "55")]
IMAGES = dict(sites=OLDNEW, shapes=OLDNEW, names=OLDNEW, long=[("t0", "55"), ("t1", "55"), ("t4", "55")], cap=[("t0", "55"), ("t4", "55")], old414=[("t0", "414"), ("t4", "414")])
def doc(defs, pool={}, inp="k0", W=10**12): return dict(batch="far", start="s", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
    pool=dict({"k0": 0, "k1": 1}, **pool), admissions={"h": inp}, offered=["h"], grant=dict(W=W, C=W), declarations=[], program=dict(entry="main", definitions=defs), selection=["main", "entry", 1], builtin_pool=[])
fn = lambda root, sites, *p: dict(parameters=list(p or ("p",)), root=root, sites=sites)
def wide(n, names=None):  # n sites in all, one tuple of tuples of 100 literals: every site visited once
    names = names or ["n%05d" % j for j in range(n)]; it = iter(names); s = {}; tops = []; left = n - 1
    root = next(it)
    while left > 0:
        k = min(100, left - 1); 
        if k < 1: t = next(it); s[t] = L; tops.append(t); break
        t = next(it); ls = [next(it) for _ in range(k)]; s[t] = ["tuple", ls]; s.update((x, L) for x in ls); tops.append(t); left -= k + 1
    s[root] = ["tuple", tops]; return doc(dict(main=fn(root, s)))
def loop(turns, extra=0):
    s = {"look": ["case_of", "test", "order", [[1, "done"]], "again"], "test": ["prim", "compare", ["i1", "z"]], "i1": ["local", "walk.i"], "z": ["literal", "k0"], "again": ["call", "walk", ["less"]], "less": ["prim", "sub", ["i2", "o"]], "i2": ["local", "walk.i"], "o": L}
    s = {**{"x%05d" % j: L for j in range(extra)}, **s, "done": ["tuple", ["x%05d" % j for j in range(extra)]]} if extra else dict(s, done=L)
    return doc(dict(main=fn("r", dict(r=["call", "walk", ["a"]], a=["local", "main.p"])), walk=fn("look", s, "i")), dict(n=turns), "n")
def chain(n): s = {"s%d" % j: ["let", "i%d" % j, "s%d" % (j + 1)] for j in range(n)}; s.update({"i%d" % j: L for j in range(n)}); s["s%d" % n] = L; return doc(dict(main=fn("s0", s)))
def nchain(n, names):  # chain of let under given names, 2k+1 sites
    k = len(names) // 2; a, b = names[:k + 1], names[k + 1:2 * k + 1]; s = {a[j]: ["let", b[j], a[j + 1]] for j in range(k)}; s.update((x, L) for x in b); s[a[k]] = L; return doc(dict(main=fn(a[0], s)))
def same(n):   # a chain of n sites in main, the same names in a definition by rules with two rules, the first of which has the shortest body
    d = nchain(n, ["n%05d" % j for j in range(n + 1)])["program"]["definitions"]["main"]; s = {k: v if v[0] == "let" else ["literal", "k0"] for k, v in d["sites"].items()}; last = next(k for k, v in reversed(d["sites"].items()) if v[0] != "let" and "n%05d" % (n // 2) == k)
    return doc(dict(main=dict(d, sites=dict(d["sites"], **{last: ["call", "two", ["zz"]], "zz": L})), two=dict(parameters=["p"], rules=[dict(patterns=[["con", "option", 0, [["var", "v"]]]], body="zs"), dict(patterns=[["var", "v"]], body=d["root"])], sites=dict(s, zs=["local", "two.r0.v"]))))
def two(n):  # two definitions with the same n names of sites, and rules in the second
    a = wide(n)["program"]["definitions"]["main"]; r = a["root"]; s = {**a["sites"], "zc": ["call", "main2", ["zl"]], "zl": L, "zt": ["tuple", [r, "zc"]]}
    return doc(dict(main=fn("zt", s), main2=dict(parameters=["p"], rules=[dict(patterns=[["con", "option", 0, [["var", "v"]]]], body="zl"), dict(patterns=[["var", "v"]], body=r)], sites=dict({k: (v if v[0] == "tuple" else ["literal", "k0"]) for k, v in a["sites"].items()}, zl=["local", "main2.r0.v"]))))
def docs(part):
    if part == "sites": return [("%d sites" % n, nchain(n, ["n%05d" % j for j in range(n + 1)]), 3 if n < 9000 else 1, None) for n in (1000, 4000, 16000)]
    if part == "shapes": return [("two definitions, %d equal names" % n, same(n), 1, None) for n in (4000,)] + [("chain of 4000 let (8001 sites)", chain(4000), 1, None), ("loop 300 turns beside 4000 sites", loop(30, 4000), 1, None)]
    if part == "names":
        c = open("SCRATCH/w/coll.txt").read().split(); return [("%d sites in one bucket" % n, nchain(n, c[:n + 1]), 1, None) for n in (3998, 15998)]
    if part == "long": return [("loop %d turns" % n, loop(n), 1, None) for n in (2000, 20000)]
    if part == "cap": return [("loop 20000 turns, %d MB allowed" % m, loop(20000), 1, m << 20) for m in (330,)]
    if part == "old414":
        return [("a name of %d letters" % z, doc({"main": fn("r", dict(r=["call", "n" * z, ["a"]], a=L)), "n" * z: fn("r", dict(r=L))}), 1, None) for z in (200000, 262144, 1000000)]
