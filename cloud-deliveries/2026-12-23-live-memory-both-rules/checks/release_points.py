"""Where a compiled program must let go, counted from the text alone, under both rules. release_points.py FROM TO
A place is one written point of the program with one binding, or a mark `if this is not the first run of a shared child`.
Scope: the end of each let and branch, the end of the body for each parameter and rule variable, and for each jump all bindings in scope.
Last read: the four moments of the text. Written from the text; the sets are those of its table."""
import sys
from collections import Counter
from drawn import Draw


def kids(f):
    k = f[0]
    return {"local": [], "literal": [], "call": f[2:] and f[2], "tuple": f[1], "case": f[3:], "length": f[1:], "get": f[1:], "prim": f[2:] and f[2]}[k]


def points(d, name):
    sites, scope, last = d["sites"], Counter(), Counter(); memo = {}
    def reads(e):
        if e not in memo:
            f = sites[e]
            if f[0] == "local": r = {f[1]}
            elif f[0] == "let": r = reads(f[1]) | reads(f[2]) - {f"{name}.{e}"}
            elif f[0] == "case_of": r = reads(f[1]).union(*[reads(b) - {f"{name}.{e}.b{i}"} for i, (_, b) in enumerate(f[3])], reads(f[4]) if f[4] else set())
            else: r = set().union(*map(reads, kids(f)))
            memo[e] = r
        return memo[e]
    def walk(e, after, inn, whole, first):          # first: bindings that outlive this run of a shared child
        f = sites[e]
        def end(b, where):
            last[where] += 1; last["with a mark for the first run"] += b in first
        if f[0] == "local":
            if f[1] not in after: end(f[1], "after a read")
        elif f[0] == "let":
            b = f"{name}.{e}"; scope["end of a let"] += 1
            walk(f[1], after | (reads(f[2]) - {b}), inn, False, first)
            if b not in reads(f[2]): end(b, "never read")
            walk(f[2], after, inn + [b], whole, first)
        elif f[0] == "case_of":
            parts = [(b, [f"{name}.{e}.b{i}"]) for i, (_, b) in enumerate(f[3])] + ([(f[4], [])] if f[4] else [])
            inside = set().union(*[reads(b) - set(x) for b, x in parts]); walk(f[1], after | inside, inn, False, first)
            scope["end of a branch"] += len(f[3])
            for b, x in parts:
                for y in (inside - after) - reads(b): end(y, "at a selection")
                for y in x:
                    if y not in reads(b): end(y, "never read")
                walk(b, after, inn + x, whole, first)
            for y in inside - after: end(y, "at a selection, outside subject")
        else:
            c = kids(f); shared = f[0] == "prim" and c[0] == c[1]
            if shared: walk(c[0], after, inn, False, first | set(inn))
            else:
                for i, x in enumerate(c): walk(x, after.union(*map(reads, c[i + 1:])), inn, False, first)
            if f[0] == "call" and whole and f[1] == name: scope["at a jump"] += len(inn); last["jump"] += 0
    if "root" in d: bodies = [(d["root"], [f"{name}.{p}" for p in d["parameters"]], 0)]
    else:
        names = lambda p: [p[1]] if p[0] == "var" else [v for q in p[3] for v in names(q)]
        bodies = [(r["body"], [f"{name}.r{i}.{v}" for p in r["patterns"] for v in names(p)], len(d["parameters"])) for i, r in enumerate(d["rules"])]
    for root, bound, hidden in bodies:
        scope["end of a body"] += len(bound) + hidden; last["rule parameters"] += hidden
        for b in bound: last["never read"] += b not in reads(root)
        walk(root, set(), bound, True, frozenset())
    return scope, last


if __name__ == "__main__":
    s, l, sites = Counter(), Counter(), 0
    for seed in range(int(sys.argv[1]), int(sys.argv[2])):
        for name, d in Draw(seed).defs.items():
            a, b = points(d, name); s += a; l += b; sites += len(d["sites"])
    marks = l.pop("with a mark for the first run", 0)
    print("written sites:", sites)
    for t, c in (("scope", s), ("last read", l)): print(f"{t}: {sum(c.values())} places ({100*sum(c.values())/sites:.0f} for 100 sites)", dict(sorted(c.items())))
    print("of the last-read places, with a mark for the first run of a shared child:", marks)
