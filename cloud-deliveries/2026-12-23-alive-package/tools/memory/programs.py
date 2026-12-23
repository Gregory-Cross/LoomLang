import sys; sys.set_int_max_str_digits(0)
"""The programs. doc(family, n) gives a start document; cells(family, n) the cells alive at most
and the cells of the start (I), counted by alive.py at small sizes and continued along the exact line."""
import functools, sys
sys.path.insert(0, "/home/user/LoomLang/cloud-deliveries/2026-12-23-alive-package/tools")
from page_test import start, plain
from alive import Run, V, price
BIG, BASE = 10**18, 2**26        # counters run from BASE+n down to BASE: always 27 digits
L = lambda d, p: ["local", f"{d}.{p}"]
def loop(name, ps, step, done="z", **sites):
    """name(n, ...) = if n = base then done else step"""
    return plain("r", ("n", *ps), r=["case_of", "c", "order", [[1, "done"]], "go"], c=["prim", "compare", ["cn", "cb"]],
                 cn=L(name, "n"), cb=["literal", "base"], done=["literal", "zero"] if done == "z" else L(name, done), go=step,
                 less=["prim", "sub", ["ln", "l1"]], ln=L(name, "n"), l1=["literal", "one"], **sites)
def main(first): return plain("r", r=["call", "f", ["in", *first]], **{"in": L("main", "x"), **first})
def mk(first, f, n, x=None, **kw):
    d = start({"main": main(first), "f": f}, BASE + n if x is None else x, {"base": BASE, "one": 1, "zero": 0, **kw.pop("pool", {})}, W=kw.pop("W", BIG), C=BIG)
    d["context"]["descriptors"]["profile"] = "a3b-pair"; return d
zero = {"i": ["literal", "zero"]}
def doc(fam, n):
    if fam == "A":        # f(n,p) = f(n-1, <n+1, zero>)
        return mk(zero, loop("f", ["p"], ["call", "f", ["less", "t"]], t=["tuple", ["s", "u"]], s=["prim", "add", ["sn", "s1"]],
                             sn=L("f", "n"), s1=["literal", "one"], u=["literal", "zero"]), n)
    if fam in ("B1", "B1r"):  # f(n,p) = f(n-1, option.1(p)); B1r returns the list
        return mk(zero, loop("f", ["p"], ["call", "f", ["less", "t"]], "p" if fam == "B1r" else "z", t=["case", "option", 1, "tp"], tp=L("f", "p")), n)
    if fam in ("B2", "B2r"):  # f(n,p) = f(n-1, <0+1, p>)
        return mk(zero, loop("f", ["p"], ["call", "f", ["less", "t"]], "p" if fam == "B2r" else "z", t=["tuple", ["s", "tp"]], tp=L("f", "p"),
                             s=["prim", "add", ["s0", "s1"]], s0=["literal", "zero"], s1=["literal", "one"]), n)
    if fam == "C1":       # <w+w, ... 8 times>, w of n digits in the start: 8 numbers, wider and wider
        sites = {f"s{k}": ["prim", "add", [f"a{k}", f"b{k}"]] for k in range(8)}
        for k in range(8): sites[f"a{k}"] = sites[f"b{k}"] = L("main", "x")
        d = start({"main": plain("r", r=["let", "t", "e"], t=["tuple", [f"s{k}" for k in range(8)]], e=["length", "el"], el=L("main", "r"), **{k: v for k, v in sites.items() if k[0] == "s"},
                                 **{k: v for k, v in sites.items() if k[0] != "s"})}, 2**n - 1, W=BIG, C=BIG)
        d["context"]["descriptors"]["profile"] = "a3b-pair"; return d
    if fam == "C2":       # f(n,p) = f(n-1, <w+w, p>), w of 4096 digits: more and more wide numbers
        return mk(zero, loop("f", ["p"], ["call", "f", ["less", "t"]], t=["tuple", ["s", "tp"]], tp=L("f", "p"),
                             s=["prim", "add", ["s0", "s1"]], s0=["literal", "w"], s1=["literal", "w"]), n, pool={"w": 2**4096 - 1})
    if fam == "D1":       # f(n) = 1 + f(n-1): n waiting calls, each with its own 27-digit counter
        return mk({}, loop("f", [], ["prim", "add", ["s1", "again"]], s1=["literal", "one"], again=["call", "f", ["less"]]), n)
    if fam == "D2":       # f(x) = 1 + f(x), ended by the grant after n calls: 1 waiting call, 2 kept values, nothing else
        return mk({}, plain("r", ("n",), r=["prim", "add", ["o", "c"]], o=["literal", "one"], c=["call", "f", ["a"]], a=L("f", "n")), 0, 7, W=3 + 3*n)
def width(v): return v.bit_length() or 1
def small(fam): return (64, 128, 256) if fam == "C1" else (20, 40, 80)
@functools.lru_cache(None)
def line(fam):
    a, b, c = small(fam); ya, yb, yc = (Run(doc(fam, n)).run().largest for n in (a, b, c))
    m = (yb - ya) // (b - a); assert yc == ya + m*(c - a), (fam, ya, yb, yc)
    return m, ya - m*a
def cells(fam, n):
    m, k = line(fam); return m*n + k, sum(width(v) for v in doc(fam, n)["pool"].values())
# Two more, for storage that the count of cells does not see. Both wait like D2 and are ended by the grant.
def doc_dead(fam, n, k):
    if fam == "E":        # f(x) = case <> of option.1 -> k nested lets, never reached; else 1 + f(x)
        s = {f"u{j}": ["let", f"v{j}", f"u{j+1}" if j < k-1 else "end"] for j in range(k)}
        for j in range(k): s[f"v{j}"] = L("f", "n")
        f = plain("r", ("n",), r=["case_of", "sub", "option", [[1, "u0"]], "go"], sub=["case", "option", 0, "e"], e=["tuple", []], end=L("f", "n"),
                  go=["prim", "add", ["o", "c"]], o=["literal", "one"], c=["call", "f", ["a"]], a=L("f", "n"), **s)
        return mk({}, f, 0, 7, W=3 + 7*n)
    # F: f(x) = (let t = w+w in 1) + f(x), w of k digits: t is dead when the call is made
    f = plain("r", ("n",), r=["prim", "add", ["o", "c"]], o=["let", "t", "one"], t=["prim", "add", ["w1", "w2"]], w1=["literal", "w"], w2=["literal", "w"],
              one=["literal", "one"], c=["call", "f", ["a"]], a=L("f", "n"))
    w = V("nat", n=2**k - 1); return mk({}, f, 0, 7, pool={"w": w.n}, W=3 + n * (price("add", w, w)[0] + 5))
