"""Tests the claims of PROOFS.md on records of both evaluators. claims.py SCOPE LAST FROM TO"""
import random, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from drawn import Draw
from run import run, start
S, T = sys.argv[1:3]


def r_of(sites, e):
    f = sites[e]; k = f[0]; at = lambda x: r_of(sites, x)
    if k in ("local", "literal"): return 1
    if k == "let": return max(at(f[1]), 1 + at(f[2]))
    if k == "case_of": return max([at(f[1])] + [1 + at(b) for _, b in f[3]] + ([at(f[4])] if f[4] else []))
    kids = {"call": lambda: f[2], "tuple": lambda: f[1], "case": lambda: [f[3]], "prim": lambda: f[2], "length": lambda: [f[1]], "get": lambda: f[1:]}[k]()
    return max([1] + [i + at(x) for i, x in enumerate(kids)])


def names(p): return 1 if p[0] == "var" else sum(map(names, p[3]))
def room(d): return 1 + len(d["parameters"]) + (r_of(d["sites"], d["root"]) if "root" in d else max(sum(map(names, q["patterns"])) + r_of(d["sites"], q["body"]) for q in d["rules"]))
def bound(rho, W, C): k = (W + 1) // 2; return rho * k + min(C, W - k)


def one(seed):
    d = Draw(seed); rng = random.Random(seed); count = Counter(); bad = []
    def say(ok, what): count[what] += 1; ok or bad.append((seed, what))
    rho = max(map(room, d.defs.values())); g = {"W": 350, "C": 900, "L": 10**6}; plan = None
    try: a = run(S, d.document(g))
    except Exception: return Counter(capped=1), []
    for kind in ("plain", rng.choice(["before-quote", "hold", "commit"])):
        if kind != "plain":
            x = rng.choice(a["events"]) if a["events"] else None
            if not x: break
            plan = {"selection": [*x[0].split("."), x[1]], "after": kind, "cause": "c"}
        ends = {}
        for image, name in ((S, "scope"), (T, "last")):
            a_ = run(image, d.document(g, plan)); ends[name] = a_; w = c = 0
            for e in a_["events"]:
                w += e[3][0]; c += e[3][1]
                if e[5]:
                    v, r, gr = e[5][:3]; say(v + (gr if e[3][1] else 0) <= c, "1b values at most C"); say(v + r + gr <= bound(rho, w, c), "1c sharper bound")
                    say(r + (0 if e[3][1] else gr) <= rho * ((w + 1) // 2), "1c rooms")
            checks = [sum(e[5][:3]) for e in a_["events"] if e[5]]; N = a_["largest"]; held = a_["end"][-1] if a_["end"][0] == "interrupted" and kind == "hold" else None
            say(N == max([0] + checks), "largest_alive"); N1 = max([N] + ([sum(held[:3])] if held else []))
            same = run(image, d.document(g | {"L": N1}, plan)); strip = lambda z: (z["end"][:4], [e[:5] + [e[5] and e[5][:3]] for e in z["events"]])
            say(strip(same) == strip(a_), "3 the same at N'")
            if N1:
                for low in {N1 - 1, rng.randrange(N1)}:
                    z = run(image, d.document(g | {"L": low}, plan)); i = next((i for i, x in enumerate(a_["events"]) if x[5] and sum(x[5][:3]) > low), len(a_["events"]))
                    say(z["end"][:2] == ["refused", "live"] and len(z["events"]) == i, "3, 5 refused by L at the first event above it")
            if a_["end"][0] in ("return", "failure"):
                z = run(image, d.document({"W": w, "C": c, "L": N}, plan)); say(strip(z) == strip(a_), "3 complete at (w,c,N)")
        x, y = ends["scope"], ends["last"]
        say([e[:5] for e in x["events"]] == [e[:5] for e in y["events"]] and x["end"][:4] == y["end"][:4], "6 same run")
        say(all((p[5] is None) == (q[5] is None) and (p[5] is None or (q[5][0] <= p[5][0] and p[5][1:3] == q[5][1:3])) for p, q in zip(x["events"], y["events"])), "6 V at most as large, rooms equal")
        count["runs where last read needs less"] += y["largest"] < x["largest"]
    return count, bad


def ring(rho, W, C):
    k = max(1, (W + 1) // 2); defs = {}
    for i in range(k):
        me = f"d{i}" if i else "main"; to = f"d{(i + 1) % k}" if (i + 1) % k else "main"
        if k == 1: to = "main"
        s = {"z": ["tuple", []] if i < min(C, k - 1) or (i == k - 1 and W % 2 == 0 and C >= k) else ["local", me + ".x"], "c": ["call", to, ["z"]]}
        if rho == 3: root = "c"
        else:
            s |= {"p": ["local", me + ".x"], "l": ["let", "c", "b" if rho > 4 else "p"]}; root = "l"
            if rho > 4: s["b"] = ["tuple", ["p"] + [f"q{j}" for j in range(rho - 4)]]; s |= {f"q{j}": ["literal", "one"] for j in range(rho - 4)}
        defs[me] = {"parameters": ["x"], "root": root, "sites": s}
    return start({"one": 1}, "one", defs, {"W": W, "C": C, "L": 10**6})


if __name__ == "__main__":
    total, bad = Counter(), []
    with ProcessPoolExecutor(3) as pool:
        for c, x in pool.map(one, range(int(sys.argv[3]), int(sys.argv[4])), chunksize=8): total += c; bad += x
    reach = Counter()
    for rho in (3, 4, 5, 7):
        for W in range(1, 13):
            for C in (0, 1, 3, 20):
                for image, name in ((S, "scope"), (T, "last read")):
                    n = run(image, ring(rho, W, C))["largest"]; b = bound(rho, W, C); assert n <= b; reach[f"room {rho}, {name}: bound " + ("reached" if n == b else "not reached")] += 1
    for k, v in sorted(total.items()) + sorted(reach.items()): print(f"{k}: {v}")
    print("breaches:", len(bad), bad[:5]); sys.exit(bool(bad))
