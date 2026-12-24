"""Every worked example of PAGE.md as a start document, run through blind.py.
  python3 examples.py            each example: match / mismatch
  python3 examples.py --faults   plant faults in a copy; each must break an example"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = open(os.path.join(HERE, "blind.py"), encoding="utf-8").read()


def load(text):
    space = {"__name__": "blind_copy"}
    exec(compile(text, "blind_copy", "exec"), space)
    return space["run"]


# ---------------- a small notation -> documents
# expressions: str = name in scope; int = literal; tuples (tag, ...)
def T(*f): return ("tuple", f)
def o(v): return ("case", "option", 1, v)
def none(): return ("case", "option", 0, T())
def let(n, i, b): return ("let", n, i, b)
def call(f, *a): return ("call", f, a)
def prim(op, l, r): return ("prim", op, l, r)
def twice(op, e): return ("same", op, e)          # one site written in both places
def of(s, arms, other=None, choice="option"): return ("of", s, choice, arms, other)
def get(t, i): return ("get", t, i)
def length(t): return ("length", t)
class V:                                           # a value of the start
    def __init__(self, spec): self.spec = spec     # int | ("t",[..]) | ("c",name,count,j,v)


class Doc:
    def __init__(self, defs, x=7, W=10**6, C=10**6, L=None, plan=None, decl=()):
        """defs: name -> (params, body) or name -> [(patterns, body), ...]"""
        self.pool, self.known = {}, {}
        definitions = {}
        for name, d in defs.items():
            self.d, self.sites, self.n = name, {}, 0
            if isinstance(d, tuple):
                env = {p: "%s.%s" % (name, p) for p in d[0]}
                definitions[name] = {"parameters": list(d[0]), "root": self.site(d[1], env),
                                     "sites": self.sites}
            else:
                rules = []
                for k, (heads, body) in enumerate(d):
                    env = {}
                    pats = [self.pattern(q, k, env) for q in heads]
                    rules.append({"patterns": pats, "body": self.site(body, env)})
                definitions[name] = {"parameters": ["p%d" % i for i in range(len(d[0][0]))],
                                     "sites": self.sites, "rules": rules}
        grant = {"W": W, "C": C}
        if L is not None: grant["L"] = L
        entry = next(iter(defs))
        self.doc = {"batch": "B", "start": "s", "context": {"admission": "A",
            "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0",
            "hash": "H0", "profile": "a4-live"}, "export": "b", "program": "P",
            "schedule": plan or "no-external-interruption", "scope": "serial-root"},
            "pool": self.pool, "admissions": {"h": self.label(x)}, "offered": ["h"],
            "builtin_pool": [], "grant": grant, "declarations": list(decl),
            "program": {"entry": entry, "definitions": definitions},
            "selection": [entry, "entry", 1]}

    def label(self, v):
        if isinstance(v, V): v = v.spec
        if isinstance(v, int): spec = v
        elif v[0] == "t": spec = ["tuple", [self.label(c) for c in v[1]]]
        else: spec = ["case", v[1], v[2], v[3], self.label(v[4])]
        key = json.dumps(spec)
        if key not in self.known:
            self.known[key] = "v%d" % len(self.pool)
            self.pool[self.known[key]] = spec
        return self.known[key]

    def pattern(self, q, k, env):
        if isinstance(q, str):
            env[q] = "%s.r%d.%s" % (self.d, k, q)
            return ["var", q]
        return ["con", q[1], q[2], [self.pattern(q[3], k, env)] if q[3] is not None else []]

    def site(self, e, env):
        self.n += 1
        s = "s%d" % self.n
        self.sites[s] = None
        if isinstance(e, str): node = ["local", env[e]]
        elif isinstance(e, (int, V)): node = ["literal", self.label(e)]
        elif e[0] == "tuple": node = ["tuple", [self.site(f, env) for f in e[1]]]
        elif e[0] == "case": node = ["case", e[1], e[2], self.site(e[3], env)]
        elif e[0] == "let": node = ["let", self.site(e[2], env),
                                    self.site(e[3], {**env, e[1]: "%s.%s" % (self.d, s)})]
        elif e[0] == "call": node = ["call", e[1], [self.site(a, env) for a in e[2]]]
        elif e[0] == "prim": node = ["prim", e[1], [self.site(e[2], env), self.site(e[3], env)]]
        elif e[0] == "same":
            c = self.site(e[2], env); node = ["prim", e[1], [c, c]]
        elif e[0] == "of":
            node = ["case_of", self.site(e[1], env), e[2],
                    [[j, self.site(b, {**env, v: "%s.%s.b%d" % (self.d, s, i)})]
                     for i, (j, v, b) in enumerate(e[3])],
                    None if e[4] is None else self.site(e[4], env)]
        elif e[0] == "get": node = ["get", self.site(e[1], env), self.site(e[2], env)]
        elif e[0] == "length": node = ["length", self.site(e[1], env)]
        self.sites[s] = node
        return s


def D(defs, **k): return Doc(defs, **k).doc
def main(e, x=7, **more):
    k = {n: more.pop(n) for n in ("W", "C", "L", "plan", "decl") if n in more}
    return D({"main": (["x"], e), **more}, x=x, **k)

def O(v): return ("c", "option", 2, 1, v)
def po(q): return ("con", "option", 1, q)
def seq(r):
    return ", ".join("1" if (v, c, g) == (0, 0, 1) and i == 0 else "%d+%d" % (v + c, g)
                     for i, (v, c, g, _) in enumerate(r["checks"]))
def end(r):
    e = r["end"]
    return "result" if "result" in e else "failure" if "failure" in e else str(e["stop"])


tt = T(T("x"), T("x"))
hh = main(tt)
go = [([po("v"), "w"], call("go", "v", T("v"))), (["a", "z"], "z")]
SEQUENCES = [  # name, document, printed sequence, end
 ("A-b operand  <<x>,<x>>", hh, "1, 1+2, 3+2, 5+3", "result"),
 ("A-b subject  case o(x) of o(p)-><p> else 0",
    main(of(o("x"), [(1, "p", T("p"))], 0)), "1, 1+2, 1+2", "result"),
 ("A-b parameter  k(<x>), k(y)=<>  (k with a rule)",
    main(call("k", T("x")), k=[(["y"], T())]), "1, 1+2, 3+2, 5+1", "result"),
 ("A-b parameter  the same, k with a root",
    main(call("k", T("x")), k=(["y"], T())), "1, 1+2, 3+2, 5+1", "result"),
 ("A-b variable  k(x), k(o(v))=i(v), i(y)=y, x=o(7)",
    main(call("k", "x"), x=O(7), k=[([po("v")], call("i", "v"))], i=[(["y"], "y")]),
    "1, 1+2, 3+3", "result"),
 ("A-b let  <let a=<x> in 0, <x>>", main(T(let("a", T("x"), 0), T("x"))),
    "1, 1+2, 1+2, 3+3", "result"),
 ("A-b slot  <<x>,x>[0]", main(get(T(T("x"), "x"), 0)), "1, 1+2, 3+3", "result"),
 ("A-b no rule  k(<x>), k(o(v))=v", main(call("k", T("x")), k=[([po("v")], "v")]),
    "1, 1+2, 3+2", "failure"),
 ("A-c let t=<x,x> in <t,t>", main(let("t", T("x", "x"), T("t", "t"))),
    "1, 1+3, 4+3", "result"),
 ("A-c x compare x", main(prim("compare", "x", "x")), "1, 1+2", "result"),
 ("A-c <>", main(T()), "1, 1+1", "result"),
 ("A-c (x divmod 2)[0]", main(get(prim("divmod", "x", 2), 0)), "1, 1+6", "result"),
 ("A-c <x divmod 0, x[0]>", main(T(prim("divmod", "x", 0), get("x", 0))),
    "1, 1+3, 4+3", "result"),
 ("A-c <g(x),g(x)>, g(y)=y+1, x=3", main(T(call("g", "x"), call("g", "x")), x=3,
    g=(["y"], prim("add", "y", 1))), "1, 1+2, 3+3, 4+3, 7+3, 7+3", "result"),
 ("A-c the same, g with a rule", main(T(call("g", "x"), call("g", "x")), x=3,
    g=[(["y"], prim("add", "y", 1))]), "1, 1+2, 3+3, 4+3, 7+3, 7+3", "result"),
 ("A-c g(x)+g(x), one site", main(twice("add", call("g", "x")), x=3,
    g=(["y"], prim("add", "y", 1))), "1, 1+2, 3+3, 4+3, 7+3, 7+4", "result"),
 ("A-c let a=x in let b=x in x", main(let("a", "x", let("b", "x", "x"))), "1", "result"),
 ("A-c ... in i(x)", main(let("a", "x", let("b", "x", call("i", "x"))), i=(["y"], "y")),
    "1, 1+4", "result"),
 ("A-c jump  go(x,x), x=o(o(7))", main(call("go", "x", "x"), x=O(O(7)), go=go),
    "1, 1+2, 3+2, 5+2", "result"),
 ("A-d length(<x>), L=4", main(length(T("x")), L=4), "1, 1+2, 3+1", "result"),
 ("A-d length(<x>), L=3", main(length(T("x")), L=3), "1, 1+2, 3+1", "{'axis': 'live'}"),
 ("A-f main(x)=x", main("x"), "1", "result"),
]
PAGE_COUNT = len(SEQUENCES)
SEQUENCES += [  # own programs, expected numbers worked out by hand from A-b and A-c
 ("own: branch binder kept at a call", main(of("x", [(1, "v", call("i", "v"))], 0), x=O(7),
    i=(["y"], "y")), "1, 1+3", "result"),
 ("own: else has no binder", main(of("x", [(1, "v", 0)], call("i", "x")),
    x=("c", "option", 2, 0, ("t", [])), i=(["y"], "y")), "1, 1+2", "result"),
 ("own: variable-only head beside its parameter", main(call("g", "x"),
    g=[(["y"], call("h", "y"))], h=(["z"], "z")), "1, 1+2, 3+3", "result"),
 ("own: fields of two unfinished tuples wait", main(T("x", T("x", call("i", "x"))),
    i=(["y"], "y")), "1, 1+4, 1+3, 4+3", "result"),
 ("own: arguments of an unfinished call wait", main(call("j", "x", call("i", "x")),
    i=(["y"], "y"), j=(["a", "b"], "b")), "1, 1+3, 1+2", "result"),
 ("own: a self call that is an argument is no jump", main(call("f", call("f", "x")),
    x=O(O(7)), f=[([po("v")], "v")]), "1, 1+2, 1+2", "result"),
 ("own: the entry jumps to itself", main(of("x", [(1, "v", call("main", "v"))], "x"),
    x=O(7)), "1", "result"),
 ("own: a formed dividend stays through its slot", main(let("d",
    prim("divmod", prim("add", "x", 1), 0), T())), "1, 1+4, 5+3, 8+1", "result"),
]


def last_price(r_doc, run):
    """What the last event of main cost, by the difference of paid sums (reads cost 1)."""
    r = run(r_doc)
    reads = len(r["events"]) - 1
    return [r["paid"][0] - reads, r["paid"][1]]


def facts(run):
    """Other things that PAGE, E4 or E3 states as numbers.  Yields (name, got, expected)."""
    yield ("A-e.5 blocks of <<x>,<x>>", run(hh)["end"],
           {"result": 2, "blocks": [["natural", 7], ["tuple", [0]], ["tuple", [1, 1]]]})
    yield ("A-e.5 a none", run(main(none()))["end"],
           {"result": 1, "blocks": [["tuple", []], ["case", "option", 2, 0, 0]]})
    yield ("A-c after (x divmod 2)[0] two digits stay",
           run(main(let("q", get(prim("divmod", "x", 2), 0), T())))["checks"][-1][:3], [2, 1, 1])
    k = run(main(call("k", T("x"), "x", T("x")), k=[([po("v"), "a", "b"], "v")]))
    yield ("A-e.5 failure, arguments over one list", k["end"], {"failure": {"definition": "k",
           "arguments": [1, 0, 1]}, "blocks": [["natural", 7], ["tuple", [0]]]})
    yield ("A-c zero is one digit when formed",
           run(main(prim("sub", "x", "x")))["checks"][-1][:3], [0, 1, 1])
    # E4-b prices
    for op, x, y, want in (("mul", 2, 2, [56, 3]), ("mul", 3, 3, [56, 4]), ("mul", 12, 5, [87, 6]),
                           ("divmod", 1, 2, [45, 5]), ("and", 13, 6, [34, 3]),
                           ("divmod", 13, 3, [85, 7])):
        yield ("E4-b %d %s %d" % (x, op, y), last_price(main(prim(op, "x", y), x=x), run), want)
    r = run(main(prim("shl", "x", 9), x=1, W=6, C=1))
    yield ("E4-i 1 shl 9, W=3 at the shift", [r["end"], r["paid"], len(r["checks"])],
           [{"stop": {"axis": "work"}}, [3, 0], 1])
    for y in (10**400, 2**4000):
        r = run(main(prim("shl", "x", y), x=1))
        yield ("huge shl refused", [end(r), len(r["checks"])], ["{'axis': 'work'}", 1])
        yield ("huge shl of 0", seq(run(main(prim("shl", "x", y), x=0))), "1, 1+1")
        yield ("huge shr", seq(run(main(prim("shr", "x", y)))), "1, 1+1")
    # order of refusals (A-d): sites of length(<x>): s1 length, s2 tuple, s3 read. Paid: entry 1, read 1, <x> [5,2], length [2,1]
    len_ = length(T("x"))
    yield ("work named before live", end(run(main(len_, L=0, W=0))), "{'axis': 'work'}")
    yield ("construction named before live", end(run(main(len_, L=3, C=2))), "{'axis': 'construction'}")
    for after, L, want, big, paid in (
            ("before-quote", 3, "{'cause': 'z'}", 3, [7, 2]), ("hold", 3, "{'axis': 'live'}", 3, [7, 2]),
            ("commit", 3, "{'axis': 'live'}", 3, [7, 2]), ("hold", 4, "{'cause': 'z'}", 4, [7, 2]),
            ("commit", 4, "{'cause': 'z'}", 4, [9, 3])):
        r = run(main(len_, L=L, plan={"selection": ["main", "s1", 1], "after": after, "cause": "z"}))
        yield ("plan %s, L=%d" % (after, L), [end(r), r["largest_alive"], r["paid"]], [want, big, paid])
    r = run(main("x", plan={"selection": ["main", "entry", 1], "after": "before-quote", "cause": "z"}))
    yield ("plan before the entry's quote", [end(r), r["largest_alive"], r["checks"]],
           ["{'cause': 'z'}", 0, []])


def f1(run):
    """A-f.1, A-f.4 on every example: M = largest_alive, and every L from 0 to M+2."""
    bad = 0
    for name, doc, _, _ in SEQUENCES:
        doc = json.loads(json.dumps(doc)); doc["grant"].pop("L", None)
        free = run(doc); M = free["largest_alive"]
        firsts = [v + c + g for v, c, g, _ in free["checks"]]
        for L in range(M + 3):
            doc["grant"]["L"] = L
            r = run(doc)
            if L >= M: ok = r == free
            else:
                k = next(i for i, a in enumerate(firsts) if a > L)
                ok = (r["end"] == {"stop": {"axis": "live"}} and len(r["checks"]) == k + 1
                      and r["largest_alive"] == max([0] + firsts[:k])
                      and r["checks"][k][:3] == free["checks"][k][:3])
            bad += not ok
        paid = free["paid"][1]
        bad += any(v > paid for v, _, _, _ in free["checks"])
    return bad


def stress(run):
    """Deep and long runs: predicted by hand from A-c."""
    chain = V(7)
    n = 300                                      # f(o(v)) = <f(v)>, not a jump
    x = 7
    for _ in range(n): x = O(x)
    defs = {"main": (["x"], call("f", "x")),
            "f": [([po("v")], T(call("f", "v"))), (["z"], "z")]}
    t = time.time(); r = run(D(defs, x=x))
    # call k inside: main keeps x; each f keeps parameter and variable: 1+1 + 3(k-1) .. +3
    yield ("%d deep calls" % n, r["checks"][n + 1][:3], [0, 2 + 3 * (n - 1) + 1, 3], t)
    n = 4000                                     # count down by jumps, n from the input
    cd = {"main": (["x"], call("f", "x")), "f": (["n"], of(prim("compare", "n", 0),
          [(2, "u", call("f", prim("sub", "n", 1)))], "n", choice="order"))}
    t = time.time(); r = run(D(cd, x=n, W=10**9, C=10**9))
    yield ("%d jumps" % n, [end(r), max(c for _, c, _, _ in r["checks"]), r["largest_alive"]],
           ["result", 3, 3 + 12 + 12], t)
    grow = {"main": (["x"], call("f", "x", T())), "f": (["n", "l"], of(prim("compare", "n", 0),
          [(2, "u", call("f", prim("sub", "n", 1), T("l")))], "l", choice="order"))}
    t = time.time(); r = run(D(grow, x=n, W=10**9, C=10**9))
    yield ("%d jumps, growing value" % n, [end(r), len(r["end"]["blocks"])], ["result", n + 1], t)


FAULTS = [
 ("the caller's parameters are not counted", "out = list(self.params)\n", "out = []\n"),
 ("rule variables are taken for their parameter", "out.extend(self.variables.values())", "pass"),
 ("binders are not counted", "out.append(item.value)", "pass"),
 ("a jump opens a call", "jump = last and target == frame.name", "jump = False"),
 ("arguments of the call are counted as kept", "kept = len(frame.places()) - len(wait.got)",
  "kept = len(frame.places())"),
 ("a shared value counts at each owner", "if id(v) in seen:", "if False:"),
 ("a division forms only its tuple",
  "parts=(natural(q, bits(q)), natural(r, bits(r))), cells=3", "parts=(natural(q), natural(r)), cells=3"),
 ("live is asked before construction is named", "if price.c > self.C:", "if False:"),
 ("passes only if A+g < L", "request <= self.L", "request < self.L"),
]


def report(run, loud=True):
    bad = []
    for name, doc, want, ending in SEQUENCES:
        r = run(doc); got = seq(r)
        ok = got == want and end(r) == ending
        if not ok: bad.append(name)
        if loud: print("match   " if ok else "MISMATCH", name, "|", got, "|", end(r),
                       "" if ok else "| expected %s | %s" % (want, ending))
    for name, got, want in facts(run):
        if got != want: bad.append(name)
        if loud: print("match   " if got == want else "MISMATCH", name, "|", got,
                       "" if got == want else "| expected %s" % (want,))
    return bad


if __name__ == "__main__":
    if "--faults" in sys.argv:
        for name, old, new in FAULTS:
            assert SOURCE.count(old) == 1, (name, SOURCE.count(old))
            try: bad = report(load(SOURCE.replace(old, new)), loud=False)
            except Exception as e: bad = ["crash: %r" % e]
            print("caught  " if bad else "NOT CAUGHT", name, "| fails %d, first: %s" % (len(bad), bad[0] if bad else "-"))
    else:
        run = load(SOURCE)
        bad = report(run)
        n = f1(run); print("match   " if not n else "MISMATCH", "A-f.1 and A-f.4 for every L from 0 to M+2 on all sequences")
        for name, got, want, t in stress(run):
            print("match   " if got == want else "MISMATCH", name, "|", got, "| %.1f s" % (time.time() - t))
            if got != want: bad.append(name)
        print("sequences of the page: %d; own: %d; mismatches in all: %d" % (PAGE_COUNT, len(SEQUENCES) - PAGE_COUNT, len(bad) + bool(n)))
