#!/usr/bin/env python3
"""Check 7: texts that no Lean wrote, given to Judge.lean by themselves. What Export.lean would never send, the judge must still not believe.

    texts.py [WORD]     all, or those with WORD in the title. Needs no build of this folder

Each hostile text must be refused for its own reason, each honest one must pass. Exit 1 if one is judged otherwise than here."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from math import gcd
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fingerprints import closures, fingerprint
from judge import HERE, Refused, asked, lean_folder


# Levels: a number, a string (a parameter), ("s", a), ("m", a, b), ("i", a, b). Terms: as the functions below make them. Names: "A.b", or a tuple of parts.
def c(n, *us): return ("c", n, us)
def app(f, *xs):
    for x in xs: f = ("a", f, x)
    return f
def lam(t, b): return ("l", t, b)
def pi(t, b): return ("p", t, b)
def let(t, v, b): return ("z", t, v, b)
def v(k): return ("v", k)
def sort(u): return ("s", u)
def lit(n): return ("n", n)
def text(s): return ("t", s)
def proj(n, i, e): return ("j", n, i, e)


NAT, PROP, FALSE, TRUE = c("Nat"), sort(0), c("False"), c("True")
def eq(t, a, b, u=1): return app(c("Eq", u), t, a, b)
def refl(t, a, u=1): return app(c("Eq.refl", u), t, a)


class Text:
    def __init__(self): self.lines, self.names, self.levels, self.terms, self.var, self.kind = ["F 76"], {(): 0}, {}, {}, "x", "d"
    def table(self, t, key, *row):
        self.lines.append(" ".join(map(str, row)))
        return t.setdefault(key, len(t))
    def name(self, n):
        n = tuple(n.split(".")) if isinstance(n, str) else n
        if n in self.names: return self.names[n]
        p = self.name(n[:-1])
        return self.table(self.names, n, *(("NI", p, n[-1]) if isinstance(n[-1], int) else ("NS", p, ".".join(str(ord(x)) for x in n[-1]))))
    def level(self, u):
        if u in self.levels: return self.levels[u]
        if u == 0: row = ("UZ",)
        elif isinstance(u, int): row = ("US", self.level(u - 1))
        elif isinstance(u, str): row = ("UP", self.name(u))
        else: row = ({"s": "US", "m": "UM", "i": "UI"}[u[0]], *map(self.level, u[1:]))
        return self.table(self.levels, u, *row)
    def term(self, e):
        if e in self.terms: return self.terms[e]
        k, *xs = e
        if k == "c": row = ("EC", self.name(xs[0]), *map(self.level, xs[1]))
        elif k == "a": row = ("EA", *map(self.term, xs))
        elif k in "lp": row = ({"l": "EL", "p": "EP"}[k], self.kind, self.name(self.var), *map(self.term, xs))
        elif k == "z": row = ("EZ", "false", self.name(self.var), *map(self.term, xs))
        elif k == "v": row = ("EV", xs[0])
        elif k == "s": row = ("ES", self.level(xs[0]))
        elif k == "n": row = ("EN", xs[0])
        elif k == "t": row = ("ET", ".".join(str(ord(x)) for x in xs[0]))
        else: row = ("EJ", self.name(xs[0]), xs[1], self.term(xs[2]))
        return self.table(self.terms, e, *row)
    def ps(self, ps): return ",".join(str(self.name(p)) for p in ps)
    def put(self, tag, n, t, val=None, ps=(), more=None):
        row = [tag, self.name(n), self.ps(ps), self.term(t)]
        if val is not None: row += [self.term(val), self.name(n)]
        if tag == "D": row.append(more or 0)                    # the height, which the kernel only uses to choose what to unfold first
        self.lines.append(" ".join(map(str, row)))
    def sorts(self, k, *sorts, ps=()):
        rows = [f"{self.name(n)}:{self.term(t)}=" + ",".join(f"{self.name(m)}:{self.term(u)}" for m, u in own) for n, t, own in sorts]
        self.lines.append(" ".join(["I", self.ps(ps), str(k), *rows]))


def made(steps):
    t = Text()
    for tag, *xs in steps:
        more = xs.pop() if xs and isinstance(xs[-1], dict) else {}
        if tag == "I": t.sorts(*xs, **more)
        elif tag == "raw": t.lines += xs
        elif tag == "cut": pass
        elif tag == "kind": t.kind = xs[0]                       # d explicit, i implicit
        elif tag == "var": t.var = xs[0]                         # what the bound variables are called from here on
        else: t.put(tag, *xs, **more)
    return "\n".join([*t.lines, *([] if ("cut",) in steps else ["END"]), ""])


TWO = ("I", 0, ("L.Two", sort(1), [("L.Two.a", c("L.Two")), ("L.Two.b", c("L.Two"))]))


IFF = ("T", "L.wrong", eq(NAT, lit(1), lit(1)), refl(NAT, lit(1)))
TREE = ("I", 0, ("L.Tree", sort(1), [("L.Tree.node", pi(app(c("List", 0), c("L.Tree")), c("L.Tree")))]))
BOX = ("I", 0, ("L.Box", sort(1), [("L.Box.mk", pi(NAT, pi(NAT, c("L.Box"))))]))
WIT = ("I", 0, ("L.Wit", PROP, [("L.Wit.mk", pi(NAT, c("L.Wit")))]))
REFUSED = "the kernel refuses it"

CASES = [
    ("honest: an own sort, its computation rule, a nested one, a pair", None, [TWO, TREE, BOX,
        ("T", "L.wrong", eq(NAT, app(c("L.Two.rec", 1), lam(c("L.Two"), NAT), lit(3), lit(4), c("L.Two.b")), lit(4)), refl(NAT, lit(4))),
        ("T", "L.pair", pi(c("L.Box"), eq(c("L.Box"), v(0), app(c("L.Box.mk"), proj("L.Box", 0, v(0)), proj("L.Box", 1, v(0))))), lam(c("L.Box"), refl(c("L.Box"), v(0))))]),
    ("False from nothing", REFUSED, [("T", "L.wrong", FALSE, c("True.intro"))]),
    ("the wrong half of a computation rule", REFUSED, [TWO, ("T", "L.wrong", eq(NAT, app(c("L.Two.rec", 1), lam(c("L.Two"), NAT), lit(3), lit(4), c("L.Two.b")), lit(3)), refl(NAT, lit(3)))]),
    # names that the kernel makes itself
    ("a member has the name of its sort's recursor", r"L\.A\.rec is declared twice", [("I", 0, ("L.A", sort(1), [("L.A.rec", c("L.A"))])), IFF]),
    ("a block: a sort and one with the name of its recursor", r"L\.A\.rec is declared twice", [("I", 0, ("L.A", sort(1), [("L.A.a", c("L.A"))]), ("L.A.rec", sort(1), [("L.A.rec.b", c("L.A.rec"))])), IFF]),
    ("a recursor's name is taken before", r"L\.A\.rec is declared twice", [("D", "L.A.rec", NAT, lit(0)), ("T", "L.z", eq(NAT, c("L.A.rec"), lit(0)), refl(NAT, lit(0))), ("I", 0, ("L.A", sort(1), [("L.A.a", c("L.A"))])), IFF]),
    ("a nested sort's second recursor has its name taken before", r"L\.Tree\.rec_1 is declared twice", [("D", "L.Tree.rec_1", NAT, lit(0)), TREE, IFF]),
    ("a member has the name of the second recursor", r"L\.Tree\.rec_1 is declared twice", [("I", 0, ("L.Tree", sort(1), [("L.Tree.rec_1", pi(app(c("List", 0), c("L.Tree")), c("L.Tree")))])), IFF]),
    ("a second recursor's name is made after", r"L\.Tree\.rec_1 is declared twice", [TREE, ("D", "L.Tree.rec_1", NAT, lit(0)), IFF]),
    ("a member has the name of its sort", r"L\.A is declared twice", [("I", 0, ("L.A", sort(1), [("L.A", c("L.A"))])), IFF]),
    ("two members of one name", r"duplicate constructor name", [("I", 0, ("L.A", sort(1), [("L.A.a", c("L.A")), ("L.A.a", c("L.A"))])), IFF]),
    ("two sorts of one name in a block", r"L\.A is declared twice", [("I", 0, ("L.A", sort(1), [("L.A.a", c("L.A"))]), ("L.A", sort(1), [("L.A.b", c("L.A"))])), IFF]),
    # one theorem with two proofs, which Lean's own files have too
    ("honest: a second proof of a theorem, and of one of Lean's library", None, [IFF, ("T", "L.wrong", eq(NAT, lit(1), lit(1)), app(lam(NAT, refl(NAT, lit(1))), lit(5))), ("T", "trivial", TRUE, c("True.intro"))]),
    ("a second proof that is false", r"L\.wrong\.again\.1: the kernel refuses it", [IFF, ("T", "L.wrong", eq(NAT, lit(1), lit(1)), c("True.intro"))]),
    ("a second proof with an axiom", r"L\.wrong\.again\.1 rests on the axiom Lean\.trustCompiler", [IFF, ("T", "L.wrong", eq(NAT, lit(1), lit(1)), app(lam(TRUE, refl(NAT, lit(1))), c("Lean.trustCompiler")))]),
    ("a second theorem of the name says something else", "L.wrong is declared twice", [IFF, ("T", "L.wrong", eq(NAT, lit(2), lit(2)), refl(NAT, lit(2)))]),
    ("a theorem has the name of one of Lean's library and says something else", "Lean's own library", [("T", "trivial", eq(NAT, lit(1), lit(1)), refl(NAT, lit(1))), IFF]),
    # numbers that a machine word can't hold
    *[(f"the number of parameters is 2^{k} and 1 more", {32: "the kernel holds 1 parameters", 64: "number of parameters is too big"}[k], [("I", 2**k + 1, ("L.A", pi(sort(1), sort(1)), [("L.A.a", pi(sort(1), app(c("L.A"), v(0))))])), IFF]) for k in (32, 64)],
    *[(f"the number of a part is 2^{k}", "invalid projection", [BOX, ("T", "L.wrong", eq(NAT, proj("L.Box", 2**k, app(c("L.Box.mk"), lit(3), lit(4))), lit(3)), refl(NAT, lit(3)))]) for k in (32, 64)],
    ("the number of a part is one too many", r"invalid projection", [BOX, ("T", "L.wrong", eq(NAT, proj("L.Box", 2, app(c("L.Box.mk"), lit(3), lit(4))), lit(3)), refl(NAT, lit(3)))]),
    *[(f"an open variable of number {n}", "too many bound variables" if k > 2**20 - 2 else "does not support loose bound variables", [("T", "L.wrong", pi(FALSE, FALSE), lam(FALSE, v(k)))]) for n, k in (("1", 1), ("2^20 - 2", 2**20 - 2), ("2^20 - 1", 2**20 - 1), ("2^20", 2**20), ("2^32", 2**32), ("2^64", 2**64))],
    ("an open variable of number 2^20 where only its sort is asked for", r"too many bound variables", [("T", "L.wrong", TRUE, app(lam(NAT, c("True.intro")), v(2**20)))]),
    ("the same in a statement", r"too many bound variables", [("T", "L.wrong", app(lam(NAT, TRUE), v(2**20)), c("True.intro"))]),
    ("a name for the kernel's own use is taken before", "_nested.L.F_2.mk' has a non positive", [("I", 1, ("L.F", pi(sort(1), sort(1)), [("L.F.mk", pi(sort(1), pi(pi(v(0), FALSE), app(c("L.F"), v(1)))))])),
        ("D", "_nested.L.F_1", sort(1), NAT), ("I", 0, ("L.N", sort(1), [("L.N.mk", pi(app(c("L.F"), c("L.N")), c("L.N")))])), IFF]),
    # what goes from a proposition to data, and universes
    ("a part of a proof of `Wit` is data", r"invalid projection", [WIT, ("T", "L.wrong", eq(NAT, proj("L.Wit", 0, app(c("L.Wit.mk"), lit(1))), proj("L.Wit", 0, app(c("L.Wit.mk"), lit(2)))), refl(NAT, lit(1)))]),
    ("the recursor of a proposition gives data", r"#0 expected, #1 provided", [WIT, ("D", "L.out", pi(c("L.Wit"), NAT), app(c("L.Wit.rec", 1), lam(c("L.Wit"), NAT), lam(NAT, v(0)))), IFF]),
    ("a sort that takes itself to the left of an arrow", r"non positive occurrence", [("I", 0, ("L.B", sort(1), [("L.B.mk", pi(pi(c("L.B"), FALSE), c("L.B")))])), IFF]),
    ("a sort that holds all sorts of its own size", r"is too big for the corresponding", [("I", 0, ("L.B", sort(1), [("L.B.mk", pi(sort(1), c("L.B")))])), IFF]),
    ("Type in Type", r"declaration type mismatch", [("D", "L.T", sort(1), sort(1)), IFF]),
    ("a universe that nobody named", r"undefined universe level parameter 'u'", [("D", "L.T", sort(("s", "u")), sort("u")), IFF]),
    ("one universe named twice", r"duplicate universe level parameter", [("D", "L.T", sort(("s", "u")), sort("u"), {"ps": ("u", "u")}), IFF]),
    ("a constant with one universe too few", r"#1 expected, #0 provided", [("T", "L.wrong", app(c("Eq"), NAT, lit(1), lit(1)), refl(NAT, lit(1))),]),
    ("a constant with one universe too many", r"#1 expected, #2 provided", [("T", "L.wrong", eq(NAT, lit(1), lit(1)), app(c("Eq.refl", 1, 1), NAT, lit(1)))]),
    ("a theorem that is no proposition", r"is not a proposition", [("T", "L.wrong", NAT, lit(1))]),
    # rings, order, kinds
    ("a theorem that rests on itself", r"nobody has proved or defined L\.wrong before", [("T", "L.wrong", FALSE, c("L.wrong"))]),
    ("a definition that rests on itself", r"nobody has proved or defined L\.d before", [("D", "L.d", FALSE, c("L.d")), ("T", "L.wrong", FALSE, c("L.d"))]),
    ("an opaque that rests on itself", r"nobody has proved or defined L\.d before", [("O", "L.d", FALSE, c("L.d")), ("T", "L.wrong", FALSE, c("L.d"))]),
    ("a value for an opaque that has none", r"L\.d: the kernel refuses it: \(kernel\) declaration type mismatch", [("O", "L.d", FALSE, c("True.intro")), ("T", "L.wrong", FALSE, c("L.d"))]),
    ("a hidden value is used", r"declaration type mismatch", [("O", "L.d", NAT, lit(1)), ("T", "L.wrong", eq(NAT, c("L.d"), lit(1)), refl(NAT, lit(1)))]),
    ("an axiom", "none of Lean's three", [("A", "L.a", FALSE), ("T", "L.wrong", FALSE, c("L.a"))]),
    ("an axiom with a name of Lean's three", "none of Lean's three", [("A", "propext", FALSE), ("T", "L.wrong", FALSE, c("propext"))]),
    ("one of Lean's axioms that isn't of the three, in a statement only", "rests on the axiom", [("T", "L.wrong", eq(c("True"), c("Lean.trustCompiler"), c("True.intro"), 0), refl(c("True"), c("True.intro"), 0))]),
    ("a definition of Lean's compiler switch", "Lean's own library", [("D", "Lean.reduceBool", pi(c("Bool"), c("Bool")), lam(c("Bool"), v(0))), IFF]),
    ("the compiler is asked", r"unknown declaration 'Bool\.true'", [("T", "L.wrong", eq(c("Bool"), app(c("Lean.reduceBool"), c("Bool.true")), c("Bool.true")), refl(c("Bool"), c("Bool.true")))]),
    ("a second quotient", "a second quotient", [("raw", "Q"), IFF]),
    ("a member has the name of something of Lean's", "Lean's own library", [("I", 0, ("L.A", sort(1), [("Lean.Json.null", c("L.A"))])), IFF]),
    ("an own Quot.mk", "Lean's own library", [("D", "Quot.mk", NAT, lit(0)), IFF]),
    # words of the text
    ("a text that breaks off behind the theorem", "the text breaks off", [IFF, ("cut",)]),
    ("a line that breaks off", "no line of ours", [IFF, ("raw", "EV")]),
    ("a line with a field more", "no line of ours", [("raw", "UZ 1"), IFF]),
    ("a term that comes later", "hasn't written yet", [("raw", "EA 5 6"), IFF]),
    ("a term of another file", "hasn't written yet", [IFF, ("raw", "F 77", "EA 0 0")]),
    ("a negative number", "no number", [("raw", "EV -1"), IFF]),
    ("a block without a sort", "without a name", [("raw", "I  0"), IFF]),
    ("only a theorem of one part, `«L.wrong»`, has the letters of the name", r"no theorem L\.wrong", [("T", ("L.wrong",), eq(NAT, lit(1), lit(1)), refl(NAT, lit(1)))]),
    # letters
    ("honest: a text with a zero letter", None, [("T", "L.wrong", eq(c("String"), text("a\0b"), app(c("String.ofList"), app(c("List.cons", 0), c("Char"), app(c("Char.ofNat"), lit(97)),
        app(c("List.cons", 0), c("Char"), app(c("Char.ofNat"), lit(0)), app(c("List.cons", 0), c("Char"), app(c("Char.ofNat"), lit(98)), app(c("List.nil", 0), c("Char"))))))), refl(c("String"), text("a\0b")))]),
    ("a text ends at its zero letter", REFUSED, [("T", "L.wrong", eq(c("String"), text("a\0b"), app(c("String.ofList"), app(c("List.cons", 0), c("Char"), app(c("Char.ofNat"), lit(97)), app(c("List.nil", 0), c("Char"))))), refl(c("String"), text("a\0b")))]),
    ("two texts that differ behind a zero letter", REFUSED, [("T", "L.wrong", eq(c("String"), text("a\0b"), text("a\0c")), refl(c("String"), text("a\0b")))]),
]


def sums():
    """The kernel's fast arithmetic by the names Nat.add and so on, against Python's."""
    ns, rows = [0, 1, 2, 3, 63, 64, 2**31, 2**32 - 1, 2**32, 2**63 - 1, 2**63, 2**64 - 1, 2**64, 2**64 + 1, 3**60, 2**130 - 5], []
    ops = {"add": lambda a, b: a + b, "sub": lambda a, b: max(a - b, 0), "mul": lambda a, b: a * b, "div": lambda a, b: a // b if b else 0, "mod": lambda a, b: a % b if b else a, "gcd": gcd,
           "land": lambda a, b: a & b, "lor": lambda a, b: a | b, "xor": lambda a, b: a ^ b, "beq": lambda a, b: a == b, "ble": lambda a, b: a <= b,
           "pow": lambda a, b: a ** b if b < 70 else None, "shiftLeft": lambda a, b: a << b if b < 70 else None, "shiftRight": lambda a, b: a >> b if b < 2**62 else None, "log2": lambda a, b: max(a.bit_length() - 1, 0) if b == 0 else None}
    for op, f in ops.items():
        for a in ns:
            for b in ns:
                r = f(a, b)
                if r is None: continue
                t, r = (c("Bool"), c("Bool.true" if r else "Bool.false")) if op in ("beq", "ble") else (NAT, lit(r))
                rows.append(("T", ("L", op, len(rows)), eq(t, app(c("Nat." + op), lit(a), *([] if op == "log2" else [lit(b)])), r), refl(t, r)))
    return rows


SUMS = sums()
CASES.append((f"honest: {len(SUMS)} sums by the kernel's fast arithmetic", None, [*SUMS, IFF]))

SAY = lambda e, u=1, t=NAT: ("T", "L.wrong", eq(t, e, e, u), refl(t, e, u))
PAIR = lambda *ms: ("I", 0, ("L.P", sort(1), [(m, pi(NAT, c("L.P"))) for m in ms]))
PMK = app(c("L.P.a"), lit(1))
MOVES = [                                        # title, does the fingerprint of L.wrong move?, the two texts
    ("honest: other names of bound variables, another height, other names of universes, another proof", False,
        [("D", "L.d", pi(sort("u"), sort("u")), lam(sort("u"), v(0)), {"ps": ("u",)}), ("T", "L.wrong", pi(sort("w"), eq(sort("w"), app(c("L.d", "w"), v(0)), v(0), ("s", "w"))), lam(sort("w"), refl(sort("w"), v(0), ("s", "w"))), {"ps": ("w",)})],
        [("var", "y"), ("D", "L.d", pi(sort("x"), sort("x")), lam(sort("x"), v(0)), {"ps": ("x",), "more": 7}), ("T", "L.wrong", pi(sort("y"), eq(sort("y"), app(c("L.d", "y"), v(0)), v(0), ("s", "y"))), lam(sort("y"), app(lam(NAT, refl(sort("y"), v(1), ("s", "y"))), lit(0))), {"ps": ("y",)})]),
    ("a number in a definition", True, [("D", "L.d", NAT, lit(1)), SAY(c("L.d"))], [("D", "L.d", NAT, lit(2)), SAY(c("L.d"))]),
    ("a number two definitions down", True, [("D", "L.e", NAT, lit(1)), ("D", "L.d", NAT, c("L.e")), SAY(c("L.d"))], [("D", "L.e", NAT, lit(2)), ("D", "L.d", NAT, c("L.e")), SAY(c("L.d"))]),
    ("a letter in a definition", True, [("D", "L.d", c("String"), text("a")), SAY(c("L.d"), t=c("String"))], [("D", "L.d", c("String"), text("b")), SAY(c("L.d"), t=c("String"))]),
    ("which variable", True, *[[("D", "L.d", pi(NAT, pi(NAT, NAT)), lam(NAT, lam(NAT, v(k)))), SAY(app(c("L.d"), lit(1), lit(2)))] for k in (0, 1)]),
    ("which part of a pair", True, *[[BOX, ("D", "L.d", pi(c("L.Box"), NAT), lam(c("L.Box"), proj("L.Box", k, v(0)))), SAY(app(c("L.d"), app(c("L.Box.mk"), lit(1), lit(2))))] for k in (0, 1)]),
    ("the order of the members", True, [PAIR("L.P.a", "L.P.b"), SAY(PMK, t=c("L.P"))], [PAIR("L.P.b", "L.P.a"), SAY(PMK, t=c("L.P"))]),
    ("a member more", True, [PAIR("L.P.a"), SAY(PMK, t=c("L.P"))], [PAIR("L.P.a", "L.P.b"), SAY(PMK, t=c("L.P"))]),
    ("what a member that the statement doesn't name takes", True, *[[("I", 0, ("L.P", sort(1), [("L.P.a", pi(NAT, c("L.P"))), ("L.P.b", pi(t, c("L.P")))])), SAY(PMK, t=c("L.P"))] for t in (NAT, c("Bool"))]),
    ("a parameter or an index", True, *[[("I", k, ("L.V", pi(sort(1), sort(2)), [])), SAY(app(c("L.V"), NAT), 3, sort(2))] for k in (0, 1)]),
    ("a definition or a hidden one", True, [("D", "L.d", NAT, lit(1)), SAY(c("L.d"))], [("O", "L.d", NAT, lit(1)), SAY(c("L.d"))]),
    ("the value of a hidden one", True, [("O", "L.d", NAT, lit(1)), SAY(c("L.d"))], [("O", "L.d", NAT, lit(2)), SAY(c("L.d"))]),
    ("two universes change places", True, *[[("D", "L.d", sort(("s", ("m", ("s", "u"), "v"))), sort(("m", ("s", "u"), "v")), {"ps": ps}), SAY(c("L.d", 0, 0), 3, sort(2))] for ps in (("u", "v"), ("v", "u"))]),
    ("the universe of a constant", True, *[[("D", "L.d", NAT, lit(1), {"ps": ("u",)}), SAY(c("L.d", k))] for k in (0, 1)]),
    ("the size of a sort", True, *[[("D", "L.d", PROP, pi(sort(k), TRUE)), SAY(c("L.d"), t=PROP)] for k in (0, 1)]),
    ("an implicit argument", True, *[[("kind", k), ("D", "L.d", pi(NAT, NAT), lam(NAT, v(0))), ("kind", "d"), SAY(app(c("L.d"), lit(1)))] for k in "di"]),
    ("a universe in the statement", True, *[[("T", "L.wrong", eq(sort(k + 1), sort(k), sort(k), k + 2), refl(sort(k + 1), sort(k), k + 2))] for k in (0, 1)]),
    ("a name of two parts or of one", True, *[[("D", n, NAT, lit(1)), SAY(c(n))] for n in ("L.d.e", ("L", "d.e"))]),
    ("a number or a word in a name", True, *[[("D", n, NAT, lit(1)), SAY(c(n))] for n in (("L", 1), ("L", "1"))]),
]


def judge(text, names=("L.wrong",)):
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "text").write_bytes(("".join(f"W {n}\n" for n in names) + text).encode("utf-8"))      # Windows would write other line ends
        return asked(Path(tmp) / "text", tmp)


def one(case):
    title, why, steps = case
    try:
        judge(made(steps))
        said = "passes"
    except Refused as e:
        said = str(e)
    return title, said == "passes" if why is None else said != "passes" and bool(re.search(why, said)), said


def prints(steps):
    *lines, _ = judge(made(steps))
    found, digest, _, code = closures(lines, ["L.wrong"])
    return fingerprint(code["L.wrong"], found["L.wrong"], digest)


def moves(case):
    title, due, *both = case
    try:
        moved = len({prints(steps) for steps in both}) == 2
    except Refused as e:
        return title, False, str(e)
    return title, moved == due, "the fingerprint moved" if moved else "the fingerprint stayed"


def writes(*files):
    """An Export.lean that writes the same honest text whatever it is asked for, with these files in it."""
    said = made([IFF]).split("\n")
    return "def main : IO Unit := do\n" + "".join(f'  IO.println "{x}"\n' for x in [*(f"F {'.'.join(str(ord(k)) for k in f)}" for f in files), *said[1:-1]])


HONEST = {"checks/Export.lean": lambda _: writes("L")}
TOOL = [                                         # title, why it is refused, changes in a copy of judge.py, Judge.lean and lean-toolchain
    ("honest: the tool as it is", None, HONEST),
    ("the text leaves a file out", "nothing of the files L", {"checks/Export.lean": lambda _: writes("M")}),
    ("another Lean than the one that lean-toolchain names", "but this is Lean", {**HONEST, "lean-toolchain": lambda _: "leanprover/lean4:v4.3.0\n"}),
    ("the judge panics and goes on", "^PANIC", {**HONEST, "checks/Judge.lean": lambda s: s.replace('  | ["UZ"] =>', '  | ["UZ"] => if l.length == 2 then dbg_trace "PANIC"; pure ()\n                else pure ()\n              ')}),
    ("the judge ends badly after its answer", "^Judge.lean ended without a word", {**HONEST, "checks/Judge.lean": lambda s: s + "\nrun_cmd (IO.Process.exit 3 : IO Unit)\n"}),
]


def tool(case):
    title, why, changes = case
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "checks").mkdir()
        for f in ("checks/judge.py", "checks/Judge.lean", "checks/Export.lean", "lean-toolchain"):
            (Path(tmp) / f).write_text(changes.get(f, str)((HERE.parent / f).read_text(encoding="utf-8")), encoding="utf-8")
        path = str(lean_folder() / "bin") + os.pathsep + os.environ["PATH"]           # as without elan, which would fetch the Lean that the copy names
        p = subprocess.run([sys.executable, "-B", "-c", "import sys; sys.path.insert(0, 'checks'); from judge import judged; print(judged(['L'], ['L.wrong'], '.', {'LEAN_PATH': '.'})[1])"], cwd=tmp, env={**os.environ, "PATH": path}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        said = "passes" if not p.returncode else p.stdout.decode("utf-8", "replace").rpartition("Refused: ")[2].strip()
    return title, said == "passes" if why is None else said != "passes" and bool(re.search(why, said)), said


def main():
    rows = []
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as pool:
        for title, good, said in pool.map(lambda x: x[0](x[1]), [(f, x) for f, cases in ((one, CASES), (moves, MOVES), (tool, TOOL)) for x in cases if not sys.argv[1:] or sys.argv[1] in x[0]]):
            print(f"{'ok ' if good else 'BAD'} {title}\n      {said[:300]}", flush=True)
            rows.append(good)
    print(f"hostile texts: {sum(rows)} of {len(rows)} judged as they should be")
    return int(not rows or not all(rows))


if __name__ == "__main__":
    sys.exit(main())
