"""false_claims.py FROM TO [weak]: from the true proof of each of my own small programs, every change of one number by one (up and down), of one shape list
(drop a shape), of an outcome (null), and every dropped or doubled row; and "adapted" lies: a price number in an inner row lowered or raised together with the
same number in all rows above it and in the top line. Each changed proof goes to both checkers; the claim (top line) is judged by the actual run and by runs of
other inputs of the same widths. weak: checker B with the comparison of a row switched off, to see the search find something."""
from gen import *
import collections, resource
resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
lo, hi = int(sys.argv[1]), int(sys.argv[2])
if len(sys.argv) > 3: kernel_b.within = lambda s, t: s[0] == t[0]
def paths(x, p=()):
    if type(x) is int: yield p, x
    elif type(x) is list:
        for i, y in enumerate(x): yield from paths(y, p + (i,))
    elif type(x) is dict:
        for k in x: 
            if k not in ("definition", "format", "condition", "observer", "document_sha256"): yield from paths(x[k], p + (k,))
def lists(x, p=()):
    if type(x) is list or type(x) is dict:
        if type(x) is list and x and type(x[0]) is list: yield p, len(x)
        for k in (range(len(x)) if type(x) is list else [k for k in x if type(x[k]) in (list, dict)]): yield from lists(x[k], p + (k,))
def put(c, p, f):
    c = json.loads(c); x = c
    for k in p[:-1]: x = x[k]
    f(x, p[-1]); return c
def variants(c):
    s = json.dumps(c)
    for p, v in paths(c):
        for w in (v - 1, v + 1):
            if w >= 0: yield "number", put(s, p, lambda x, k: x.__setitem__(k, w))
    for p, n in lists(c):
        for i in range(n): yield "shape or row dropped", put(s, p + (i,), lambda x, k: x.pop(k))
    for i in range(len(c["table"])):
        for j in (1, 2): yield "outcome null", put(s, ("table", i, "summary", j), lambda x, k: x.__setitem__(k, None))
        yield "row doubled", put(s, ("table", i), lambda x, k: x.append(x[k]))
        for ends in ((0,), (1,), (0, 1)):
            for ax in range(3):
                for dl in (-1, 1):
                    d = json.loads(s); r0 = d["table"][i]["rank"]
                    for q, r in enumerate(d["table"]):
                        if q == i or r["rank"] > r0:
                            for o in (1, 2):
                                if r["summary"][o]:
                                    for end in ends: r["summary"][o][end][ax] = max(0, r["summary"][o][end][ax] + dl)
                    
                    for end in ends: d["bounds"]["prefix"][end][ax] = max(0, d["bounds"]["prefix"][end][ax] + dl)
                    yield "adapted lie, " + ("both ends" if len(ends) == 2 else "one end"), d
    yield "width null", put(s, ("bounds", "result_width"), lambda x, k: x.__setitem__(k, None))
T = collections.Counter(); why = collections.Counter(); bad = []; progs = 0
for i in range(lo, hi):
    d = make(i); raw = enc(d); run = actual(d)
    if run[0] in ("tool", "pre-entry"): continue
    c, _ = proof(raw, "ab"[i % 2])
    if c is None or len(guard_io.compact(c)) > 5000: continue
    runs = [run] + [actual(make(i, k)) for k in (1, 2)] if c["bounds"]["prefix"][0] != c["bounds"]["prefix"][1] or run[0] == "return" else [run]
    progs += 1
    for kind, m in variants(c):
        a, b = A(raw, m), B(raw, m); true = all(judge(m["bounds"], r) for r in runs) if len(m["bounds"]["prefix"]) == 2 and all(len(z) == 3 for z in m["bounds"]["prefix"]) else False
        T[(kind, "true claim" if true else "FALSE CLAIM", a[0], b[0])] += 1
        if not true:
            why["A " + a[1][:40]] += 1; why["B " + b[1][:40]] += 1
            if "CONDITIONAL" in (a[0], b[0]): bad.append((i, kind, m["bounds"], runs))
print("programs", progs)
for k, v in sorted(T.items()): print("  %-23s %-12s A %-11s B %-11s %6d" % (*k, v))
print("reasons for false claims", dict(why.most_common(12))); print("ACCEPTED FALSE CLAIMS", len(bad), bad[:2])
