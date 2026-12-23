"""Faults planted one at a time in a copy of the result's folder final/. plants.py WORKDIR [names]. Panel: 500 own random programs and 4 aimed ones with the evaluator's prices, and the hand-made false claims."""
from gen import *
import shutil, subprocess, io, contextlib, collections, pickle
def special(k):
    """aimed at what random programs seldom reach. k=0,1: rules on compare(i,4), the first head only possible; k=2,3: the same without a rule for 'greater', so the call may fail inside an operand"""
    p = Prog(CH); p.d("main", ["i"]); p.d("f", ["v"]); L = lambda: p.loc("main", "main.i")
    big = p.at("f", ["tuple", [p.lit("f", 9) for _ in range(6)]])
    rs = [{"patterns": [["con", "order", 1, []]], "body": p.lit("f", 1)}, {"patterns": [["con", "order", 2, []]], "body": big}]
    if k > 1: del p.defs["f"]["sites"][big]; [p.defs["f"]["sites"].pop(o) for o, s in list(p.defs["f"]["sites"].items()) if s == ["literal", p.ref(9)]]; rs.pop()
    p.defs["f"]["rules"] = rs; c = p.at("main", ["call", "f", [p.at("main", ["prim", "compare", [L(), p.lit("main", 4)]])]])
    r = c if k < 2 else p.at("main", ["tuple", [c] + [L() for _ in range(5)]])
    p.defs["main"]["root"] = r; return p.doc(5 if k % 2 else 4, 10**6, 10**6, "sp%d" % k)
def prog(i): return make(i) if i >= 0 else special(-1 - i)
def panel(work):
    f = work + "/panel.json"
    if not os.path.exists(f): json.dump([(i, actual(prog(i))) for i in [-1, -2, -3, -4, *range(300000, 300500)]], open(f, "w"))
    return json.load(open(f))
def worker(work):
    c = collections.Counter()
    for i, run in panel(work):
        raw = enc(prog(i))
        for w, other in (("a", B), ("b", A)):
            p, e = proof(raw, w)
            if p is None: c[w + " no proof"] += 1; continue
            own = (A if w == "a" else B)(raw, p)[0] == "CONDITIONAL"; oth = other(raw, p)[0] == "CONDITIONAL"; false = not judge(p["bounds"], run)
            c["%s-proof %s: own %s, other %s" % (w.upper(), "FALSE" if false else "true", "yes" if own else "no", "yes" if oth else "no")] += 1
    import wrong_bounds
    with contextlib.redirect_stdout(io.StringIO()):
        try: wrong_bounds.main(); err = None
        except Exception as x: err = repr(x)[:80]
    hand = {k: [r[0] for r in wrong_bounds.ROWS if not r[1] and r[j] == "CONDITIONAL"] for k, j in (("A", 2), ("B", 3))}
    print(json.dumps([dict(sorted(c.items())), hand, err]))
KA = {"add 2(m+1) for 3(m+1)": ("al+bl+3*(m0+1)+4*p0,ah+bh+3*(m1+1)", "al+bl+2*(m0+1)+4*p0,ah+bh+2*(m1+1)"),
 "sub: operands exchanged in the price": ("2*al+bl+4*p0+2*(m0+1),2*ah+bh", "al+2*bl+4*p0+2*(m0+1),ah+2*bh"),
 "sub: result ends exchanged": ("nat(max(0,a[1]-b[2]),max(0,a[2]-b[1]))", "nat(*sorted((max(0,a[1]-b[1]),max(0,a[2]-b[2]))))"),
 "compare: 2m left out": ("(2*m1 if same_possible else 0)", "0"),
 "tuple: j for j+1": ("paid(lo+j+1,hi+j+1,j+1,j+1)", "paid(lo+j,hi+j,j,j)"), "case: +1 for +2": ("paid(lo+2,hi+2,2,2)", "paid(lo+1,hi+1,2,2)"),
 "else branch left out": ("outs.append(child(n[4]))", "pass"), "unmatched call left out": ("else:outs.append(fail())", "else:pass"),
 "first possible head taken as certain": ("if must:break", "if may:break"), "failure in an operand forgotten": ("def merge_fail(o,f):return(o[0],o[1],join(o[2],f))", "def merge_fail(o,f):return o"),
 "get outside: none left out": ("if i[2]>=j:", "if i[2]>=j and a>b:"), "cut rule left out": ("funded=W>=ideal[1][0] and C>=ideal[1][1] and", "funded="),
 "schedule not looked at": (" and doc['context']['schedule']=='no-external-interruption'", ""), "literal read free": ("self.pool[n[1]],paid(1,1,0,0)", "self.pool[n[1]],paid(0,0,0,0)")}
KB = {"add 2(m+1) for 3(m+1)": ("a+b+(m+1)+T+2*(m+1)", "a+b+T+2*(m+1)"), "sub: operands exchanged in the price": ("a+b+a+T", "a+b+b+T"),
 "sub: result ends exchanged": ("('n', max(0, x[1]-y[2]), max(0, x[2]-y[1]))", "('n', *sorted((max(0, x[1]-y[1]), max(0, x[2]-y[2]))))"),
 "compare: 2m left out": ("+(2*m if a == b else 0)", ""), "tuple: j for j+1": ("ev(sum(x[0] for x in w)+j+1, j+1, sum(x[1] for x in w)+j+1, j+1)", "ev(sum(x[0] for x in w)+j, j, sum(x[1] for x in w)+j, j)"),
 "case: +1 for +2": ("ev(w[0]+2, 2, w[1]+2, 2)", "ev(w[0]+1, 2, w[1]+1, 2)"), "else branch left out": ("else: outs.append(s.ex(d, n[4], e, look))", "else: pass"),
 "unmatched call left out": ("else: outs.append((frozenset(), None, Z))", "else: pass"), "first possible head taken as certain": ("if all(m[1] for m in ms): break", "if all(m[0] for m in ms): break"),
 "failure in an operand forgotten": ("F = hull(F, seqadd(p, G))", "F = None if S else hull(F, seqadd(p, G))"), "get outside: none left out": ("(DN if i[2] >= len(t[1]) else frozenset())", "(DN if i[1] >= len(t[1]) else frozenset())"),
 "cut rule left out": ("full = W >= I[1][0] and C >= I[1][1] and", "full ="), "schedule not looked at": (" and doc['context']['schedule']=='no-external-interruption'", ""), "literal read free": ("return e[n[1]] if k == 'local' else dom(s.lit(n[1])), ev(1), None", "return (e[n[1]], ev(1), None) if k == 'local' else (dom(s.lit(n[1])), ((0,0,0),(0,0,0)), None)")}
CK = {"A: rank test left out": ("checker_a", " or T[k][0]>=r", ""), "B: rank test left out": ("checker_b", " or table[k][0]>=r", ""), "A: inner rows not compared": ("checker_a", "if z!=s:", "if False:"),
 "B: inner rows not compared": ("checker_b", "if not K.within(z,s):", "if False:"), "A: top line not compared": ("checker_a", "if claim!={", "if False and claim!={"), "B: upper end of top not compared": ("checker_b", " or not all(a>=b for a,b in zip(q[1],p[1]))", ""),
 "A: actual input not compared": ("checker_a", "if root!=(", "if False and root!=("), "B: actual input not compared": ("checker_b", "if root!=(", "if False and root!=(")}
SH = {"digest not compared": ("guard_io", ' or cert["document_sha256"]!=sha(raw)', ""), "price vectors of any length": ("guard_io", "len(v)!=3 or ", ""), "a row twice: the last holds": ("guard_io", "if key in table:", "if False:"),
 "a member twice: the last holds": ("guard_io", "if k in d:", "if False:"), "reader of the document: W ten times too large": ("guard_io", ' tree(d);return d\ndef tree', ' tree(d)\n if "grant" in d:d["grant"]["W"]*=10\n return d\ndef tree'),
 "reader of the document: C one too large": ("guard_io", ' tree(d);return d\ndef tree', ' tree(d)\n if "grant" in d:d["grant"]["C"]+=1\n return d\ndef tree'),
 "reader of the document: schedule lost": ("guard_io", ' tree(d);return d\ndef tree', ' tree(d)\n if "context" in d:d["context"]["schedule"]="no-external-interruption"\n return d\ndef tree'),
 "reader of the document: numbers in the pool cut to 5 bits": ("guard_io", ' tree(d);return d\ndef tree', ' tree(d)\n if "pool" in d:d["pool"]={k:v%32 if type(v) is int else v for k,v in d["pool"].items()}\n return d\ndef tree'),
 "domain reader keeps the first shape only": ("guard_io", "return tuple(sorted(out,key=repr))", "return tuple(sorted(out,key=repr))[:1]")}
def edits():
    yield "none", []
    for k, (a, b) in KA.items(): yield "A " + k, [("kernel_a", a, b)]
    for k, (a, b) in KB.items(): yield "B " + k, [("kernel_b", a, b)]
    for k, v in CK.items(): yield "checker " + k, [v]
    for k, v in SH.items(): yield "shared " + k, [v]
    for k in ("add 2(m+1) for 3(m+1)", "compare: 2m left out", "cut rule left out", "get outside: none left out"): yield "BOTH " + k, [("kernel_a", *KA[k]), ("kernel_b", *KB[k])]
if __name__ == "__main__":
    if sys.argv[1] == "worker": worker(sys.argv[2]); sys.exit()
    work = os.path.abspath(sys.argv[1]); sel = sys.argv[2:]; panel(work)
    for name, es in edits():
        if sel and not any(name.startswith(x) for x in sel): continue
        t = work + "/copy"; shutil.rmtree(t, ignore_errors=True); shutil.copytree(FINAL, t)
        for m, a, b in es:
            s = open("%s/%s.py" % (t, m)).read(); assert s.count(a) == 1, (name, s.count(a)); open("%s/%s.py" % (t, m), "w").write(s.replace(a, b))
        p = subprocess.run([sys.executable, __file__, "worker", work], env=dict(os.environ, FINAL=t), capture_output=True, text=True)
        if p.returncode: print(name, "|", p.stderr[-300:]); continue
        c, hand, err = json.loads(p.stdout); fa = {k: v for k, v in c.items() if "FALSE" in k}
        by = {"A": sum(v for k, v in fa.items() if (k[0] == "A" and "own yes" in k) or (k[0] == "B" and "other yes" in k)), "B": sum(v for k, v in fa.items() if (k[0] == "B" and "own yes" in k) or (k[0] == "A" and "other yes" in k))}
        both = sum(v for k, v in fa.items() if "own yes, other yes" in k); ref = sum(v for k, v in c.items() if "own yes, other no" in k)
        print("%-62s | panel: false claims taken by A %d, by B %d, by both %d; own yes and other no: A-proofs %d B-proofs %d; no proof %d | hand-made false claims taken by A %s, by B %s%s" % (name, by["A"], by["B"], both, sum(v for k, v in c.items() if k[0] == "A" and "own yes, other no" in k), sum(v for k, v in c.items() if k[0] == "B" and "own yes, other no" in k), c.get("a no proof", 0) + c.get("b no proof", 0), [x.split()[0] for x in hand["A"]], [x.split()[0] for x in hand["B"]], " | " + err if err else ""), flush=True)
