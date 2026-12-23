"""Hand-made false claims. For each: the actual run, whether the claim is false of the run, the two verdicts with reasons."""
from common import *
J = lambda x: json.loads(json.dumps(x))
def loop(n, W=10**9):
    """f: q.0(empty) -> 0 ; q.1(x) -> f(x)+x-free 3 ; main: f(input)"""
    p = Prog(); p.d("main", ["i"]); p.d("f", ["v"])
    z = p.lit("f", 0); c = p.at("f", ["call", "f", [p.loc("f", "f.r1.x")]]); s = p.at("f", ["prim", "add", [c, p.lit("f", 3)]])
    p.defs["f"]["rules"] = [{"patterns": [["con", "q", 0, []]], "body": z}, {"patterns": [["con", "q", 1, [["var", "x"]]]], "body": s}]
    p.defs["main"]["root"] = p.at("main", ["call", "f", [p.loc("main", "main.i")]])
    v = ("c", "q", 3, 0, ("t", ()))
    for _ in range(n): v = ("c", "q", 3, 1, v)
    return p.doc(v, W)
def spin():
    """f(n) = f(n): no end"""
    p = Prog(); p.d("main", ["i"]); p.d("f", ["v"])
    p.defs["f"]["root"] = p.at("f", ["call", "f", [p.loc("f", "f.v")]])
    p.defs["main"]["root"] = p.at("main", ["call", "f", [p.loc("main", "main.i")]])
    return p.doc(5, W=1000)
def count():
    """f(n) = case compare(n,0) of 0,1 -> 7 ; 2 -> f(n-1). Ends, but no finite falling table on width intervals"""
    p = Prog(); p.d("main", ["i"]); p.d("f", ["n"]); L = lambda: p.loc("f", "f.n")
    cmp_ = p.at("f", ["prim", "compare", [L(), p.lit("f", 0)]])
    rec = p.at("f", ["call", "f", [p.at("f", ["prim", "sub", [L(), p.lit("f", 1)]])]])
    p.defs["f"]["root"] = p.at("f", ["case_of", cmp_, "order", [[1, p.lit("f", 7)], [2, rec]], p.lit("f", 7)])
    p.defs["main"]["root"] = p.at("main", ["call", "f", [p.loc("main", "main.i")]])
    return p.doc(2)
def branch():
    """main(i) = case compare(i,4) of less -> 1 ; equal -> i+i ; greater -> <i,i,i>"""
    p = Prog(); p.d("main", ["i"]); L = lambda: p.loc("main", "main.i")
    c = p.at("main", ["prim", "compare", [L(), p.lit("main", 4)]])
    p.defs["main"]["root"] = p.at("main", ["case_of", c, "order", [[0, p.lit("main", 1)], [1, p.at("main", ["prim", "add", [L(), L()]])], [2, p.at("main", ["tuple", [L(), L(), L()]])]], None])
    return p.doc(4)
def helper(k, W=10**9):
    """main(i) = f(i) ; f(n) = n+n+...  k additions"""
    p = Prog(); p.d("main", ["i"]); p.d("f", ["n"]); x = p.loc("f", "f.n")
    for _ in range(k): x = p.at("f", ["prim", "add", [x, p.loc("f", "f.n")]])
    p.defs["f"]["root"] = x; p.defs["main"]["root"] = p.at("main", ["call", "f", [p.loc("main", "main.i")]])
    return p.doc(19, W)
ROWS = []
def main():
    tally = {}
    def show(name, doc, claim, sound=False):
        raw = enc(doc); run = actual(doc); true = judge(claim["bounds"], run); a = A(raw, claim); b = B(raw, claim)
        print("%-34s actual %s %s w%s | claim %s w%s %s | A %s: %s | B %s: %s" % (name, run[0], run[1], run[2], claim["bounds"]["prefix"], claim["bounds"]["result_width"], "TRUE" if true else "FALSE", a[0], a[1][:45], b[0], b[1][:45]))
        ROWS.append((name, true, a[0], b[0]))
        k = ("true" if true else "false", a[0], b[0]); tally[k] = tally.get(k, 0) + 1
    def P(doc, w="b"): return proof(enc(doc), w)[0]
    h1, h2 = helper(1), helper(2)
    c = P(h1); show("true claim", h1, c)
    c = P(h1); c["bounds"]["prefix"][0][0] += 1; c["bounds"]["prefix"][1][0] += 1; show("1 lower bound one too high", h1, c)
    c = P(h1); c["bounds"]["prefix"][0][0] -= 1; c["bounds"]["prefix"][1][0] -= 1; show("2 upper bound one too low", h1, c)
    # a wrong inner row; the top line is the one that follows from the wrong row
    c = P(h1); r = [r for r in c["table"] if r["definition"] == "f"][0]
    for k in (0, 1): r["summary"][1][k][0] -= 5; c["bounds"]["prefix"][k][0] -= 5
    for r2 in c["table"]:
        if r2["definition"] == "main":
            for k in (0, 1): r2["summary"][1][k][0] -= 5
    show("3 wrong inner row, chain fits it", h1, c)
    c = P(h1); r = [r for r in c["table"] if r["definition"] == "f"][0]; r["summary"][1][0][0] -= 5; r["summary"][1][1][0] -= 5
    show("3b wrong inner row, top line right", h1, c)
    c = P(h1); c["bounds"]["result_width"] = [5, 5]; show("4 wrong result width", h1, c)
    c = P(h1); c["bounds"]["result_width"] = None; show("4b claims no return", h1, c)
    b = branch(); c = P(b); r = c["table"][0]; print("   branch true claim:", c["bounds"], actual(b))
    c = P(b); r = c["table"][0]                     # as if the equal branch weren't there: price and result of the 'less' branch only
    lo = c["bounds"]["prefix"][0]; r["summary"][0] = [["n", 1, 1]]; r["summary"][1][1] = r["summary"][1][0][:]; c["bounds"]["prefix"][1] = lo[:]; c["bounds"]["result_width"] = [1, 1]
    show("5 missing case branch", b, c)
    c = P(h1); c["document_sha256"] = "0" * 64; c["bounds"]["prefix"][1][0] -= 1; c["bounds"]["prefix"][0][0] -= 1; show("6 wrong digest, false top", h1, c)
    c = P(helper(1, 10**8)); show("6b digest of other bytes", h1, c)
    c = P(h1); show("7 proof for another program", h2, c)
    c = P(h1); c["document_sha256"] = guard_io.sha(enc(h2)); show("7b same, digest replaced", h2, c)
    d5 = copy.deepcopy(h1); d5["pool"][d5["admissions"]["h"]] = 1 << 40; c = P(h1); c["document_sha256"] = guard_io.sha(enc(d5)); show("7c other input, digest replaced", d5, c)
    s = spin(); n5 = [["n", 4, 7]]
    def mk(doc, table, bounds): return dict(P(h1), document_sha256=guard_io.sha(enc(doc)), definition="main", args=table[0]["args"], table=table, bounds=bounds)
    for r1, r2, nm in ((1, 0, "8 no end, row uses itself"), (1, 1, "8b no end, equal ranks")):
        t = [{"definition": "main", "args": [n5], "rank": r1, "summary": [[["n", 5, 5]], [[4, 0, 4], [4, 0, 4]], None]}, {"definition": "f", "args": [n5], "rank": r2, "summary": [[["n", 5, 5]], [[1, 0, 1], [1, 0, 1]], None]}]
        show(nm, s, mk(s, t, {"prefix": [[5, 0, 5], [5, 0, 5]], "result_width": [3, 3]}))
    for n in (3, 6):
        l = loop(n); c = P(l); print("   loop true claim:", c["bounds"]["prefix"], "rows", len(c["table"]))
        small = P(loop(n - 1)); c["bounds"] = small["bounds"]; show("9 loop %d, bound of loop %d" % (n, n - 1), l, c)
        c = J(small); c["document_sha256"] = guard_io.sha(enc(l)); c["args"] = P(l)["args"]
        for r in c["table"]:
            if r["definition"] == "main": r["args"] = P(l)["args"]
        show("9b loop, one row missing", l, c)
        c = P(l); f = [r for r in c["table"] if r["definition"] == "f"]; f.sort(key=lambda r: r["rank"]); f[0]["rank"] = f[1]["rank"]; m = c["bounds"]["prefix"]; m[0][0] -= 1; m[1][0] -= 1; show("9c loop, rank not falling", l, c)
    k = count(); print("   counting loop: proposer:", proof(enc(k), "a")[1], "|", proof(enc(k), "b")[1])
    n2 = [["n", 2, 3]]
    t = [{"definition": "main", "args": [n2], "rank": 1, "summary": [[["n", 7, 7]], [[30, 2, 6], [90, 4, 10]], None]}, {"definition": "f", "args": [n2], "rank": 0, "summary": [[["n", 7, 7]], [[28, 2, 4], [88, 4, 8]], None]}]
    show("9d counting loop, one turn priced", k, mk(k, t, {"prefix": [[31, 2, 7], [91, 4, 11]], "result_width": [3, 3]}))
    c = P(loop(4)); c["table"].reverse(); show("10 rows in reverse order", loop(4), c)
    c = P(h1); c["table"].append(J(c["table"][0])); show("10b a row twice, false top", h1, dict(c, bounds={"prefix": [[1, 0, 1], [5, 0, 1]], "result_width": [6, 6]}))
    c = P(h1); x = J(c["table"][0]); x["summary"][1][1][0] = x["summary"][1][0][0] = 1; c["table"].insert(0, x); show("10c two rows for one key", h1, dict(c, bounds={"prefix": [[1, 0, 1], [10, 9, 9]], "result_width": [6, 6]}))
    cut = helper(1, 20); full = P(h1); c = P(cut); c["bounds"] = {"prefix": [full["bounds"]["prefix"][0], full["bounds"]["prefix"][1]], "result_width": [6, 6]}; show("11 cut run, full lower bound", cut, c)
    c = P(cut); c["bounds"]["prefix"][0] = [20, 0, 0]; show("11b cut run, lower = grant", cut, c)
    c = P(h1)
    for r in c["table"]: r["summary"][1] = [[], []] if r["definition"] == "f" else [[0, 0, 0], [0, 0, 0]]
    show("12 empty price vectors, inner row", h1, dict(c, bounds={"prefix": [[1, 0, 1], [1, 0, 1]], "result_width": [6, 6]}))
    x = enc(cut).replace(b'"grant":{"W":20,', b'"grant":{"W":1000,"W":20,'); c2 = P(h1); c2["document_sha256"] = guard_io.sha(x)
    print("13 grant W written twice (evaluator: %s): A %s B %s" % (actual(x)[0], A(x, c2)[0], B(x, c2)[0]))
    print("tally (claim, A, B):", tally)
if __name__ == "__main__": main()
