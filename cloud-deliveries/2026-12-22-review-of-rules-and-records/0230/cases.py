"""My own starts for rules and selection, with answers written by hand from the pages (page:line in the name's note).
usage: python3 -B cases.py [EVALUATOR]   Prints one line for each start; exit 1 if one differs."""
import json, sys
import kit
from kit import EMPTY, build, go, paid
if len(sys.argv) > 1: kit.EXE = sys.argv[1]
A = lambda j, v=EMPTY: ("a", j, v)
def S(n, b=EMPTY): return A(0, b) if n == 0 else A(1, S(n - 1, b))
F = lambda *t: ("rules", ["q"], list(t))
D = lambda e: ("root", ["p"], e)
READ, CALL = ["l", "p"], ["call", "f", ["l", "p"]]
DOWN = F([[("a", 1, "x")], ["call", "f", ["l", "x"]]], [[("a", 0)], ["k", 7]])
ID = ("root", ["z"], ["l", "z"])
OPEN = lambda e: ["of", e, "a", [[1, "y", ["l", "y"]]], ["k", 0]]
NONE = "option.0(⟨⟩)"
bad = 0
def lines(r, t): return [x for x in r["rows"] if x.get("transition") == t]
def case(name, defs, value, want, price=None, more=None, **o):
    """want: ("result",x) ("failure",f,[args]) ("work",) ("cause",) or ("exit",part of the text)."""
    global bad
    said = []
    for observer in ("linked-exact", "ordinary"):
        r = go(build(name, defs, value, **o), observer, kit.EXE)
        if r["code"]:
            got = ("exit", r["err"]); ok = want[0] == "exit" and want[1] in r["err"] and r["code"] == 2 and not r["rows"]
        else:
            p = r["end"].get("projection") or {}
            f = p.get("failure"); s = p.get("stop") or {}
            got = (("failure", f["payload"]["definition"], f["payload"]["arguments"]) if f else ("work",) if s.get("axis") == "work" else (s.get("axis"),) if "axis" in s
                   else ("cause",) if "cause" in s else ("result", p.get("result")))
            ok = got == want and (price is None or paid(r)[:2] == price) and (not f or f["held"] == [])
            if ok and more: 
                extra = more(r); ok = extra is True
                if not ok: got = (got, extra)
        if not ok: bad += 1; said.append("DIFFERS %s wanted %s %s" % (observer, want, price))
    print("%-34s %s %s %s" % (name, str(got)[:150], "" if r["code"] else paid(r)[:2], "; ".join(said) or "ok"))
def seen(**want):
    """The lines of rule selection and the cut lines, in order, as (selection, chosen rule) and the number of cuts."""
    def f(r):
        sel = [(x["selection"], x.get("selected", {}).get("rule")) for x in lines(r, "rule-selection")]
        cuts = len(lines(r, "analysis-subject-cut"))
        got = dict(sel=sel, cuts=cuts); return True if all(got[k] == v for k, v in want.items()) else got
    return f
if __name__ == "__main__":
    M, U, N = lambda i: ("matched", i), ("unmatched", None), ("unreached", None)
    # 1 a jump inside a ruled definition goes back to head zero with the new vector (E:69, E:71). n layers: 3 + 2n + 1.
    for n in range(5):
        case("jump-restart-%d" % n, dict(d=D(CALL), f=DOWN), S(n), ("result", 7), (4 + 2 * n, 0), seen(sel=[M(0)] * n + [M(1)], cuts=0))
    # A later rule jumps, and an EARLIER head takes the new vector. Continuing at the present rule would fail or give 9.
    BACK = F([[("a", 0, ("a", 0))], ["k", 1]], [[("a", 1, "x")], ["call", "f", ["l", "x"]]], [["y"], ["k", 9]])
    case("jump-earlier-head", dict(d=D(CALL), f=BACK), A(1, A(0, A(0))), ("result", 1), (6, 0), seen(sel=[M(1), M(0)]))
    # 2 the failure after a jump has the latest vector, and an open subject outside gets no cut line (E:69, E:71).
    case("jump-then-failure", dict(d=D(OPEN(CALL)), f=DOWN), S(2, 5), ("failure", "f", ["a.0(5)"]), (7, 0), seen(sel=[M(0), M(0), U], cuts=0))
    # 3 return through jumps: the outer quote is paid by the first call, at the creator's site (E:65).
    def creator(r):
        q = [x for x in r["rows"] if x["kind"] == "private-event" and x["event"] == "call" and x["source"]["target"] == "g"][0]
        p = q["fragments"][0]["prepayment"][0]["paid_event"]; return True if (p["definition"], p["activation"], p["commit_ordinal"]) == ("d", 1, 3) else p
    case("jump-return-to-creator", dict(d=D(["call", "g", CALL]), f=DOWN, g=ID), S(2), ("result", 7), (10, 0), creator)
    # 4 the argument's payment is in the activation that the jump ends. Here that is 2, the new one is 4, so new - 1 is wrong too.
    def old(r):
        a = [x["source"] for x in r["rows"] if x["kind"] == "private-event" and x["event"] == "local" and x["definition"] == "f"][-1]
        s = lines(r, "rule-selection")[-1]
        got = (a["activation"], a["argument_paid_event"]["activation"], a["bound_at_prefix"], s["activation"], s["callee_activation"], s["ready_arguments"][0]["paid_event"]["activation"])
        return True if got == (4, 2, 7, 2, 4, 2) else got
    case("jump-old-activation", dict(d=D(CALL), g=ID, f=F([[("a", 1, "x")], ["call", "f", ["call", "g", ["l", "x"]]]], [["y"], ["l", "y"]])), S(1), ("result", "a.0(⟨⟩)"), (8, 0), old)
    # The same with a bare none as the argument of the jump.
    def noneold(r):
        a = [x["source"] for x in r["rows"] if x["kind"] == "private-event" and x["event"] == "local" and x["definition"] == "f"][-1]
        got = (a["activation"], a["argument_origin"].get("origin"), a["argument_origin"]["activation"], a["argument_paid_event"]["activation"]); return True if got == (3, "Q-CaseNone", 2, 2) else got
    case("jump-bare-none", dict(d=D(CALL), f=F([[("a", 1, "x")], ["call", "f", ["of", ["l", "x"], "b", [], ["k", 3]]]], [["y"], ["l", "y"]])), S(1), ("result", NONE), (6, 0), noneold)
    # 5 the later head reads the original vector; failure keeps it whole, duplicates too (E:69).
    two = lambda *t: ("rules", ["q", "s"], list(t))
    PAIR = lambda x, y: ["call", "f", x, y]
    case("late-position-fails", dict(d=D(PAIR(READ, ["k", 5])), f=two([[("a", 1, "x"), ("a", 0)], ["l", "x"]], [["x", "y"], ["t", ["l", "x"], ["l", "y"]]])), A(1, 3), ("result", "⟨a.1(3),5⟩"), (13, 3), seen(sel=[M(1)]))
    case("late-position-no-match", dict(d=D(PAIR(READ, READ)), f=two([[("a", 1, "x"), ("a", 0)], ["l", "x"]])), A(1, 3), ("failure", "f", ["a.1(3)", "a.1(3)"]), (4, 0), seen(sel=[U]))
    case("vector-in-order", dict(d=D(PAIR(READ, ["k", 5])), f=two([[("a", 1, "x"), ("a", 0)], ["l", "x"]])), A(1, 3), ("failure", "f", ["a.1(3)", 5]), (4, 0), seen(sel=[U]))
    # 6 the child list [] wants the empty tuple as payload (M, E:69).
    E0 = F([[("a", 0)], ["k", 1]], [["y"], ["k", 2]])
    for v, k in ((A(0), 1), (A(0, 7), 2), (A(0, ("t", 7)), 2), (A(0, A(0)), 2), (A(1), 2), (7, 2)): case("empty-child-%s" % (v,), dict(d=D(CALL), f=E0), v, ("result", k), (4, 0))
    # 7 the endings of a ruled call under one and two open subjects (E:69, E:122, E:128).
    FAILS = F([[("a", 0)], ["k", 1]])
    case("open-failure", dict(d=D(OPEN(CALL)), f=FAILS), A(1), ("failure", "f", ["a.1(⟨⟩)"]), (3, 0), seen(sel=[U], cuts=0))
    case("open-refused", dict(d=D(OPEN(OPEN(CALL))), f=FAILS), A(1), ("work",), (2, 0), seen(sel=[N], cuts=2), W=2)
    for after, w in (("before-quote", 2), ("hold", 2), ("commit", 3)):
        case("open-host-" + after, dict(d=D(OPEN(OPEN(["call", "f", READ]))), f=FAILS), A(1), ("cause",), (w, 0), seen(sel=[], cuts=2), schedule=dict(selection=["d", "n2", 1], after=after, cause="c"))
    case("refused-call-not-by-rules", dict(d=D(OPEN(["call", "g", READ])), g=ID), A(1), ("work",), (2, 0), seen(sel=[], cuts=1), W=2)  # `unreached` is for definitions by rules only
    # A failure skips the later argument, the quote, the field, the payload and the operand around it, and the let body.
    X = dict(f=FAILS, g=("root", ["z", "y"], ["l", "z"]))
    for n, e in (("argument", ["call", "g", CALL, ["k", 9]]), ("field", ["t", CALL, ["k", 9]]), ("payload", ["c", "a", 1, CALL]), ("operand", ["add", CALL, ["k", 9]]),
                 ("compare", ["compare", CALL, ["k", 9]]), ("get", ["get", CALL, ["k", 9]]), ("length", ["length", CALL]), ("let", ["let", "x", CALL, ["k", 9]])):
        case("failure-in-" + n, dict(d=D(e), **X), A(1), ("failure", "f", ["a.1(⟨⟩)"]), (3, 0), seen(sel=[U]))
    # 8 a variable bound to a bare none: legal, origin and payment kept, two reads pay twice.
    def bare(r):
        a = [x["source"] for x in r["rows"] if x["kind"] == "private-event" and x["event"] == "local" and x["definition"] == "f"]
        got = [(s["argument_origin"].get("origin"), s["argument_paid_event"]["commit_ordinal"]) for s in a]; return True if got == [("Q-CaseNone", 2)] * 2 else got
    case("bare-none-variable", dict(d=D(["call", "f", ["of", READ, "b", [], ["k", 3]]]), f=F([["y"], ["t", ["l", "y"], ["l", "y"]]])), 5, ("result", "⟨%s,%s⟩" % (NONE, NONE)), (3 + 2 + 5, 3), bare)
    case("bare-none-matched", dict(d=D(["call", "f", ["of", READ, "b", [], ["k", 3]]]), f=F([[("option", 0)], ["k", 1]])), 5, ("result", 1), (4, 0), seen(sel=[M(0)]))
    # 9 the same number and count under another choice misses (E:69 "full tag").
    case("other-choice", dict(d=D(CALL), f=F([[("b", 1, "x")], ["k", 1]], [[("a", 1, "x")], ["k", 2]])), A(1, 4), ("result", 2), (4, 0), seen(sel=[M(1)]))
    # 10 B14: bodies through the first all-variable head inclusive (E:112).
    HIDDEN = ["add", OPEN(["k", 1]), ["k", 1]]
    LIVE = ("exit", "operand")
    case("b14-before-all-variable", dict(d=D(CALL), f=F([[("a", 0)], HIDDEN], [["y"], ["k", 2]])), A(1), LIVE)
    case("b14-the-all-variable-itself", dict(d=D(CALL), f=F([[("a", 0)], ["k", 1]], [["y"], HIDDEN])), A(0), LIVE)
    case("b14-after-all-variable", dict(d=D(CALL), f=F([["y"], ["k", 2]], [[("a", 0)], HIDDEN])), A(0), ("result", 2), (4, 0))
    case("b14-half-variable-is-live", dict(d=D(["call", "f", READ, READ]), f=two([["x", ("a", 0)], ["k", 2]], [["x", "y"], ["k", 3]], [["x", "y"], HIDDEN])), A(0), ("result", 2), (5, 0))
    case("b14-half-variable-hides-not", dict(d=D(["call", "f", READ, READ]), f=two([["x", ("a", 0)], ["k", 2]], [[("a", 0), "y"], HIDDEN])), A(0), LIVE)
    case("b14-through-dead-rule-call", dict(d=D(CALL), f=F([["y"], ["k", 2]], [["y"], ["call", "g", ["k", 1]]]), g=("root", ["z"], HIDDEN)), A(0), ("result", 2), (4, 0))
    # 11 else, outside, written position against number.
    Q = lambda els: ["of", READ, "a", [[1, "y", ["l", "y"]], [0, "z", ["t"]]], els]
    case("written-position", dict(d=D(Q(None))), A(0, 7), ("result", "⟨⟩"), (3, 1)); case("written-position-1", dict(d=D(Q(None))), A(1, 7), ("result", 7), (3, 0))
    case("else", dict(d=D(OPEN(READ))), A(0, 7), ("result", 0), (3, 0)); case("outside-skips-else", dict(d=D(OPEN(READ))), ("b", 0, 7), ("result", NONE), (2, 0))
    # 12 the jump's arguments are parts of the old vector, swapped and used twice.
    SWAP = two([[("a", 1, "x"), "y"], PAIR(["l", "y"], ["l", "x"])], [["x", "y"], ["t", ["l", "x"], ["l", "y"]]])
    case("jump-swaps-parts", dict(d=D(PAIR(READ, READ)), f=SWAP), A(1, A(1, 3)), ("result", "⟨3,3⟩"), (25, 3), seen(sel=[M(0)] * 4 + [M(1)]))  # my first answer by hand was wrong here: two jumps too few
    # 13 a jump through a let and an arm inside a rule's body; a self call in a subject is no jump but gives the same.
    LETARM = F([[("a", 1, "x")], ["let", "w", ["l", "x"], ["of", ["l", "w"], "a", [[1, "v", ["call", "f", ["l", "w"]]]], ["l", "w"]]]])
    case("jump-in-let-and-arm", dict(d=D(CALL), f=LETARM), S(2), ("result", "a.0(⟨⟩)"), (3 + 4 + 3, 0), seen(sel=[M(0), M(0)]))
    # 14 a definition by rules that calls itself in a field is no jump; and the entry jumps to itself.
    case("self-call-in-a-field", dict(d=D(CALL), f=F([[("a", 1, "x")], ["t", ["call", "f", ["l", "x"]]]], [["y"], ["l", "y"]])), S(1), ("result", "⟨a.0(⟨⟩)⟩"), (3 + 2 + 1 + 3, 2), seen(sel=[M(0), M(1)]))
    case("entry-jumps", dict(d=D(["of", READ, "a", [[1, "x", ["call", "d", ["l", "x"]]]], ["k", 7]])), S(2), ("result", 7), (1 + 2 * 3 + 2, 0), seen(sel=[], cuts=0))
    print("starts that differ:", bad); sys.exit(bad > 0)
