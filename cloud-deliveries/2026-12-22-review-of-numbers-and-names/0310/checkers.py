"""Competing E3 checkers for question d, added beside the author's program under a new entry `rmain`.
Import only: build(t) returns (program, declarations) for template t (the author's PROGRAM.json).
rmain(rcmd.k(fields)): 0 q_add(a,b)  1 q_checkadd(a,b,c,u,v)  2 q_cg(a,b,c,g,u,v)  3 q_cgrelax(...)  4 q_addcore(a,b)
 5 q_cgcore(a,b,c,g,u,v)  6 q_ccore(a,b,c,u,v) [author's checker without operand validation]
 7 q_mul  8 q_checkmul  9 q_cgm  10 q_mulcore  11 q_cgmcore
q_cg: c is accepted iff a,b canonical, c a raw fraction, g natural, u,v integers, u*N+v*D=1 and raw(a+b) = g*c field by field
(denominator: rd = D*g; numerator: |rn| = |N|*g with equal signs). Sound: Bezout makes c reduced; raw = g*c makes c equal a+b."""
import copy
class B:
    def __init__(self, name): self.name = name; self.sites = {}; self.n = 0
    def new(self, s): k = "s%d" % self.n; self.n += 1; self.sites[k] = s; return k
    def L(self, x): return self.new(["local", "%s.%s" % (self.name, x)])
    def lit(self, l): return self.new(["literal", l])
    def call(self, f, *a): return self.new(["call", f, list(a)])
    def prim(self, op, x, y): return self.new(["prim", op, [x, y]])
    def get(self, t, i): return self.new(["get", t, self.lit(["zero", "one", "two", "three", "four", "five"][i])])
    def let(self, init, body):
        k = "s%d" % self.n; self.n += 1; self.sites[k] = None
        b = body("%s.%s" % (self.name, k)); self.sites[k] = ["let", init, b]; return k
    def loc(self, binder): return self.new(["local", binder])
    def test(self, x, against, then):
        """case compare(x, against) {0 -> 'zero; 1 -> then; 2 -> 'zero}"""
        k = "s%d" % self.n; self.n += 1; self.sites[k] = None
        c = self.prim("compare", x, self.lit(against))
        self.sites[k] = ["case_of", c, "order", [[0, self.lit("zero")], [1, then()], [2, self.lit("zero")]], None]; return k
def scale_checks(b, r_binder, c, g, last):
    """checks of raw r against g*c; r_binder is the let binder of the raw fraction. Products loop over the smaller factor."""
    R = lambda: b.loc(r_binder)
    return b.test(b.call("q_nat_eq", b.get(R(), 1), b.call("q_nmin", b.get(c(), 1), g())), "one", lambda:
           b.test(b.call("q_nat_eq", b.call("size", b.get(R(), 0)), b.call("q_nmin", b.call("size", b.get(c(), 0)), g())), "one", lambda:
           b.call("q_nat_eq", b.call("sign", b.get(R(), 0)), b.call("sign", b.get(c(), 0)))))
def cg(name, raw, guard):
    b = B(name); a, bb, c, g, u, v = (lambda x=x: b.L(x) for x in "abcguv")
    core = lambda: b.test(b.call("q_bezout2", c(), u(), v()), "one", lambda:
        b.let(b.call(raw, a(), bb()), lambda r: scale_checks(b, r, c, g, None)))
    if guard == "core": root = core()
    else:
        st = "q_status" if guard == "full" else "q_rawstatus"
        root = b.test(b.call(st, a()), "zero", lambda: b.test(b.call(st, bb()), "zero", lambda:
               b.test(b.call("q_rawstatus", c()), "zero", lambda: b.test(b.call("q_isnat", g()), "one", lambda:
               b.test(b.call("q_isint", u()), "one", lambda: b.test(b.call("q_isint", v()), "one", core))))))
    return {"parameters": list("abcguv"), "root": root, "sites": b.sites}
def ccore(name, raw):
    b = B(name); a, bb, c, u, v = (lambda x=x: b.L(x) for x in "abcuv")
    root = b.test(b.call("q_bezout", c(), u(), v()), "one", lambda: b.call("q_eqcore", b.call(raw, a(), bb()), c()))
    return {"parameters": list("abcuv"), "root": root, "sites": b.sites}
TARGETS = [("q_add", 2), ("q_checkadd", 5), ("q_cg", 6), ("q_cgrelax", 6), ("q_addcore", 2), ("q_cgcore", 6), ("q_ccore", 5),
           ("q_mul", 2), ("q_checkmul", 5), ("q_cgm", 6), ("q_mulcore", 2), ("q_cgmcore", 6)]
def helpers(d):
    """q_nmin(x,y): x*y for naturals, ladder over the smaller; q_smul: signed product of zrow integers by q_nmin;
    q_bezout2(c,u,v): u*N + v*D = 1 with q_smul."""
    b = B("q_nmin"); x, y = (lambda z=z: b.L(z) for z in "xy")
    k = "s%d" % b.n; b.n += 1
    b.sites[k] = ["case_of", b.prim("compare", x(), y()), "order", [[0, b.call("nmul", y(), x())], [1, b.call("nmul", x(), y())], [2, b.call("nmul", x(), y())]], None]
    d["q_nmin"] = {"parameters": ["x", "y"], "root": k, "sites": b.sites}
    b = B("q_smul"); x, y = (lambda z=z: b.L(z) for z in "xy")
    def body(m):
        k = "s%d" % b.n; b.n += 1
        b.sites[k] = ["case_of", b.prim("compare", b.call("q_nat_eq", b.call("sign", x()), b.call("sign", y())), b.lit("one")), "order",
                      [[0, b.call("packneg", b.loc(m))], [1, b.new(["case", "zrow", 0, b.loc(m)])], [2, b.call("packneg", b.loc(m))]], None]
        return k
    root = b.let(b.call("q_nmin", b.call("size", x()), b.call("size", y())), body)
    d["q_smul"] = {"parameters": ["x", "y"], "root": root, "sites": b.sites}
    b = B("q_bezout2"); c, u, v = (lambda z=z: b.L(z) for z in "cuv")
    root = b.call("q_order_eq", b.call("cmp", b.call("add", b.call("q_smul", u(), b.get(c(), 0)), b.call("q_smul", v(), b.call("fromnat", b.get(c(), 1)))),
                                         b.new(["case", "zrow", 0, b.lit("one")])))
    d["q_bezout2"] = {"parameters": ["c", "u", "v"], "root": root, "sites": b.sites}
def build(t):
    p = copy.deepcopy(t["program"]); d = p["definitions"]; helpers(d)
    d["q_cg"] = cg("q_cg", "q_rawadd", "full"); d["q_cgrelax"] = cg("q_cgrelax", "q_rawadd", "relax")
    d["q_cgcore"] = cg("q_cgcore", "q_rawadd", "core"); d["q_ccore"] = ccore("q_ccore", "q_rawadd")
    d["q_cgm"] = cg("q_cgm", "q_rawmul", "full"); d["q_cgmcore"] = cg("q_cgmcore", "q_rawmul", "core")
    b = B("rmain"); b.n = 1; arms = []
    for k, (f, ar) in enumerate(TARGETS):
        arms.append([k, b.call(f, *[b.get(b.loc("rmain.s0.b%d" % k), i) for i in range(ar)])])
    b.sites["s0"] = None; root = "s0"
    subj = b.loc("rmain.cmd"); b.sites["s0"] = ["case_of", subj, "rcmd", arms, None]
    d["rmain"] = {"parameters": ["cmd"], "root": root, "sites": b.sites}
    p["entry"] = "rmain"
    return p, t["declarations"] + [["rcmd", len(TARGETS)]]
