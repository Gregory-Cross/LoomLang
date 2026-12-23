"""tests.py IMAGE scope|last : the seven operations under the limit on live memory (a4-live).
Every expected number is worked out by hand from TEXT.md; the arithmetic is in the comments. Exit 1 if a test fails.
In the comments a, b are the widths of the operands, R the sum of the rooms, V the values alive at the check, g the growth."""
import json, subprocess, sys
IMAGE, RULE = sys.argv[1], sys.argv[2]; assert RULE in ("scope", "last")
BIG = {"W": 10**9, "C": 10**9, "L": 10**9}
OPS = ("add", "sub", "compare", "mul", "divmod", "shl", "shr", "and", "or", "xor")
N = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "nine": 9}


def define(d, params, body):
    """("let",name,init,body) binds; a string reads a name in scope, else the pool label; ("same",op,e) puts one site in both positions."""
    sites = {}
    def put(e, env):
        n = "n%d" % len(sites); sites[n] = None
        if isinstance(e, str): f = ["local", env[e]] if e in env else ["literal", e]
        elif e[0] == "let": f = ["let", put(e[2], env), put(e[3], {**env, e[1]: "%s.%s" % (d, n)})]
        elif e[0] == "same": c = put(e[2], env); f = ["prim", e[1], [c, c]]
        elif e[0] in OPS: f = ["prim", e[0], [put(e[1], env), put(e[2], env)]]
        elif e[0] == "get": f = ["get", put(e[1], env), put(e[2], env)]
        elif e[0] == "tuple": f = ["tuple", [put(x, env) for x in e[1:]]]
        elif e[0] == "call": f = ["call", e[1], [put(x, env) for x in e[2:]]]
        elif e[0] == "ifequal": f = ["case_of", put(("compare", e[1], e[2]), env), "order", [[1, put(e[3], {**env, "_": "%s.%s.b0" % (d, n)})]], put(e[4], env)]
        sites[n] = f; return n
    root = put(body, {p: d + "." + p for p in params})
    return {"parameters": params, "root": root, "sites": sites}


class Run:
    def __init__(s, x, body, grant=None, pool=(), more=None, schedule=None, zero=True):
        used = {**N, **dict(pool)}
        if not zero: del used["zero"]
        same = [k for k, v in used.items() if v == x]
        if same: used.pop(same[0])
        used = {"x": x, **used, "empty": ["tuple", []], "none": ["case", "option", 2, 0, "empty"]}
        definitions = {"main": define("main", ["x"], body), **(more or {})}
        text = json.dumps(definitions)
        if same: definitions = json.loads(text.replace('["literal", "%s"]' % same[0], '["literal", "x"]'))
        doc = {"admissions": {"h": "x"}, "batch": "E3", "builtin_pool": ["empty", "none"], "declarations": [], "grant": {**BIG, **(grant or {})},
               "offered": ["h"], "pool": used, "selection": ["main", "entry", 1], "start": "S",
               "context": {"admission": "A0", "admission_map": "M", "build": "B0", "export": "b", "program": "P", "scope": "serial-root",
                           "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-live"}, "schedule": schedule or "no-external-interruption"},
               "program": {"definitions": definitions, "entry": "main"}}
        data = json.dumps(doc).encode()
        p = subprocess.run([IMAGE, "E3/S", "ordinary", "program-stdin", str(len(data))], input=data, capture_output=True, timeout=60)
        s.code, s.err, s.text = p.returncode, p.stderr.decode(), p.stdout.decode()
        s.lines = [json.loads(l) for l in s.text.splitlines()]
        s.events = [e for e in s.lines if e["kind"] == "private-event"]
        s.last = s.lines[-1] if s.lines else {}
        s.largest = s.last.get("largest_alive")
    def of(s, *ops): return [e for e in s.events if e["event"] in ops]


def phases(e): return [f["phase"] for f in e["fragments"]]
def stage(e): return next(f for f in e["fragments"] if f["phase"] == "Stage")
def live(e):
    c = [f for f in e["fragments"] if f["phase"] == "LiveCheck"]
    return (c[0]["values"], c[0]["rooms"], c[0]["growth"]) if len(c) == 1 else None
def formed(k): return ["formed", k]


FAILED, COUNT = [], 0
def test(name):
    def go(f):
        global COUNT
        COUNT += 1; wrong = []
        def eq(what, got, want):
            if got != want: wrong.append("%s: got %s, expected %s" % (what, json.dumps(got), json.dumps(want)))
        try: f(eq)
        except Exception as e: wrong.append("%s: %s" % (type(e).__name__, e))
        print("%-4s %s%s" % ("FAIL" if wrong else "ok", name, "" if not wrong else "\n       " + "\n       ".join(w[:260] for w in wrong[:4])))
        if wrong: FAILED.append(name)
    return go


SIZED = ["Quote", "WorkCheck", "WorkHold", "SizePass", "LiveCheck", "FullHold", "Stage", "Commit"]
FAR = [p for p in SIZED if p != "SizePass"]
PAIRED = ["Quote", "PairCheck", "LiveCheck", "FullHold", "Stage", "Commit"]
# Room of main(x) = op(leaf, leaf): r(op) = max(1, 0+1, 1+1) = 2, room = 1 + 1 + 2 = 4.
DIV = ("divmod", "x", "five")


@test("names: quotient, remainder and tuple are values 1, 2, 3")
def _(eq):
    e = Run(12, DIV).of("divmod")[0]; st = stage(e)                                      # 12 = 5*2 + 2: q and r have equal content
    eq("parts", [n["reference"] for n in st["natural_stages"]], [formed(1), formed(2)])
    eq("slots", st["slots"], [formed(1), formed(2)]); eq("tuple", st["reference"], formed(3))
    e = Run(2, DIV).of("divmod")[0]; st = stage(e)                                       # 2 = 5*0 + 2: r equals the dividend, q equals the pool's zero
    eq("a<b", [st["slots"], st["reference"]], [[formed(1), formed(2)], formed(3)])
    r = Run(12, ("tuple", DIV, ("mul", "x", "five")))                                     # the next value is 4, then the tuple of both 5
    eq("mul", stage(r.of("mul")[0])["reference"], formed(4)); eq("outer", stage(r.of("tuple")[0])["reference"], formed(5))


@test("record: no member interned in any row")
def _(eq):
    for op in OPS:
        r = Run(12, (op, "x", "five")); eq(op, [r.code, '"interned"' in r.text, '"alias_of_staged_child"' in r.text], [0, False, False])


@test("a >= b: checked, with the growth of all three values, and refused by one unit less")
def _(eq):
    # a=4 b=3: B=4 K=2 p=bits(18)=5; w = 7 + 8 + (4+40) + (8 + 2*2*13 + 6 + 3 = 69) = 128; c = 3+2+2 = 7. V=0, R=4: needs 11.
    r = Run(12, DIV, {"L": 11}); e = r.of("divmod")[0]
    eq("price", e["event_debit"], [128, 7]); eq("phases", phases(e), SIZED); eq("check", live(e), (0, 4, 7)); eq("largest", r.largest, 11)
    r = Run(12, DIV, {"L": 10}); e = r.of("divmod")[0]
    eq("phases of the refusal", phases(e), ["Quote", "WorkCheck", "WorkHold", "SizePass", "LiveCheck", "Release"])
    eq("stop", [e["terminal"]["stop"]["axis"], e["terminal"]["stop"]["phase"], r.last["projection"]["stop"]], ["live", "LiveCheck", {"axis": "live"}])
    eq("largest: the entry alone", r.largest, 4)


@test("a >= b: a refusal by L releases the held work")
def _(eq):
    e = Run(12, DIV, {"L": 10}).of("divmod")[0]
    eq("request", [e["requested"], e["deficits"]], [[128, 7], [0, 0]])
    eq("holds", [e["holds_reached"], e["holds_released"], e["holds_consumed"]], [[[128, 0]], [[128, 0]], []])
    eq("release", e["fragments"][-1], {"phase": "Release", "pair": [128, 0]})


@test("a < b: paired row, growth a+4")
def _(eq):
    # a=2 b=3: p=bits(14)=4; w = 5 + 3*6 + 32 = 55; c = 6. Needs 10.
    e = Run(2, DIV, {"L": 10}).of("divmod")[0]
    eq("event", [e["event_debit"], phases(e), live(e)], [[55, 6], PAIRED, (0, 4, 6)])
    e = Run(2, DIV, {"L": 9}).of("divmod")[0]
    eq("refusal", [phases(e), e["holds_reached"], e["holds_released"], e["requested"], e["deficits"]], [["Quote", "PairCheck", "LiveCheck"], [], [], [55, 6], [0, 0]])


@test("division by zero: one value, the standing zero is free, the dividend stays alive through the tuple")
def _(eq):
    e = Run(12, ("divmod", "x", "zero"), {"L": 7}).of("divmod")[0]                         # w = 4+1+4 = 9, c = 3, needs 4+3
    eq("event", [e["event_debit"], phases(e), live(e)], [[9, 3], PAIRED, (0, 4, 3)])
    eq("names", [stage(e)["slots"], stage(e)["reference"]], [[["canonical", "natural-zero"], "x"], formed(1)])
    # The pool has no zero. x+1 = 13 is value 1 (4 digits), 1-1 = 0 value 2 (1 digit), the tuple value 3.
    # r(add) = r(sub) = 2, r(divmod) = max(2, 1+2) = 3, r(get) = 3, r(outer add) = 3, room 5.
    body = lambda index: ("add", ("get", ("divmod", ("add", "x", "one"), ("sub", "one", "one")), index), "one")
    r = Run(12, body("one"), zero=False); e = r.of("divmod")[0]
    eq("computed operands", [live(e), stage(e)["slots"], stage(e)["reference"]], [(5, 5, 3), [["canonical", "natural-zero"], formed(1)], formed(3)])
    eq("13 outlives the tuple", live(r.of("add")[1]), (4, 5, 4))                           # 13+1 = 14
    r = Run(12, body(("sub", "one", "one")), zero=False)
    eq("the index is formed while tuple and 13 live", live(r.of("sub")[1]), (7, 5, 1))
    eq("the standing zero costs nothing", live(r.of("add")[1]), (0, 5, 1))                 # 0+1 = 1


@test("a part taken out lives on, the tuple and the other part die")
def _(eq):
    # 100 = 9*11 + 1: q has 4 digits, r has 1. g = 3+4+1 = 8. r(get) = 2, r(add) = 2, room 4.
    for index, width in (("zero", 4), ("one", 1)):
        r = Run(100, ("add", ("get", ("divmod", "x", "nine"), index), "zero"))
        eq("division", live(r.of("divmod")[0]), (0, 4, 8)); eq("add after index " + index, live(r.of("add")[0]), (width, 4, width))
        eq("largest", r.largest, 12)                                                      # 4+8, and at the add 4+4+4 or 1+4+1
    r = Run(10, ("add", ("get", ("divmod", "x", "four"), "one"), "zero"))                  # 10 = 4*2 + 2: equal parts are still two values
    eq("equal parts", [live(r.of("divmod")[0]), live(r.of("add")[0])], [(0, 4, 7), (2, 4, 2)])
    # let q = get(100 ÷ 9, 0) in <q, q>: V=4, g=3; r(let) = max(2, 1+2) = 3, room 5; the tuple is value 4.
    r = Run(100, ("let", "q", ("get", ("divmod", "x", "nine"), "zero"), ("tuple", "q", "q"))); e = r.of("tuple")[0]
    eq("a part in a tuple", [live(e), stage(e)["slots"], stage(e)["reference"]], [(4, 5, 3), [formed(1), formed(1)], formed(4)])


@test("a bound division: all three values until the binding ends")
def _(eq):
    # let t = 100 ÷ 9 in t[0] + t[1]. r(add) = max(2, 1+2) = 3, r(let) = max(2, 1+3) = 4, room 6. 11+1 = 12: g = 4.
    r = Run(100, ("let", "t", ("divmod", "x", "nine"), ("add", ("get", "t", "zero"), ("get", "t", "one"))))
    eq("division", live(r.of("divmod")[0]), (0, 6, 8))
    eq("add", live(r.of("add")[0]), (8 if RULE == "scope" else 5, 6, 4))                   # last read: t ends at its second read, 4+1 are left


@test("a division waiting as an operand: tuple and both parts count, under both rules")
def _(eq):
    # <100 ÷ 9, x+0>: r = max(2, 1+2) = 3, room 5. At the add 3+4+1 = 8 wait; x+0 has 7 digits. The outer tuple: V = 15, g = 3.
    r = Run(100, ("tuple", ("divmod", "x", "nine"), ("add", "x", "zero")))
    eq("add", live(r.of("add")[0]), (8, 5, 7)); eq("outer tuple", live(r.of("tuple")[0]), (15, 5, 3)); eq("largest", r.largest, 23)


ROWS = [  # x, op, y, w, c, phases; V = 0, R = 4
    (12, "mul", "five", 92, 6, SIZED),      # 60. a+b=7, R=7, p=bits(18)=5, 2(12+7)=38: 7+7+40+38
    (12, "mul", "zero", 60, 1, SIZED),      # 0. 5, 5, p=bits(14)=4, 2(4+5)=18: 5+5+32+18
    (12, "shl", "five", 53, 9, SIZED),      # U=7, R=11, p=bits(26)=5, 3+1+11=15: 7+11+20+15; c = 4+5
    (0, "shl", "five", 44, 1, SIZED),       # a=1, R=8, p=bits(20)=5, 4+8: 4+8+20+12
    (12, "shr", "two", 28, 2, SIZED),       # b=2 <= bits(4)=3, least amount 2, R=2, p=bits(12)=4, 2+2: 6+2+16+4; 3
    (12, "shr", "nine", 26, 1, FAR),        # b=4 > 3: 8+1+16+1
    (0, "shr", "one", 17, 1, SIZED),        # a=b=1: R=1, p=bits(6)=3, 1+1: 2+1+12+2
    (12, "and", "five", 40, 3, SIZED),      # 4. R=3, p=5, 2*5: 7+3+20+10
    (12, "and", "three", 38, 1, SIZED),     # 0. b=2, R=2, p=bits(16)=5: 6+2+20+10
    (12, "or", "five", 41, 4, SIZED),       # 13. R=4: 7+4+20+10
    (12, "xor", "five", 41, 4, SIZED),      # 9
]


@test("mul, shl, shr, and, or, xor: price, phases, growth, name; refused by one unit less")
def _(eq):
    for x, op, y, w, c, order in ROWS:
        r = Run(x, (op, "x", y), {"L": 4 + c}); e = r.of(op)[0]; what = "%d %s %s " % (x, op, y)
        eq(what, [e["event_debit"], phases(e), live(e), stage(e)["reference"], r.largest], [[w, c], order, (0, 4, c), formed(1), 4 + c])
        e = Run(x, (op, "x", y), {"L": 3 + c}).of(op)[0]
        eq(what + "refused", [phases(e), e["requested"], e["deficits"], e["holds_reached"], e["holds_released"]],
           [order[:order.index("FullHold")] + ["Release"], [w, c], [0, 0], [[w, 0]], [[w, 0]]])


@test("operands are alive at the check, for all seven")
def _(eq):
    # (x+0) op (5+0): V = 4 + 3 = 7, r(op) = max(2, 1+2) = 3, room 5.
    for op, c in (("mul", 6), ("divmod", 7), ("shl", 9), ("shr", 1), ("and", 3), ("or", 4), ("xor", 4)):       # 12 >> 5 = 0
        eq(op, live(Run(12, (op, ("add", "x", "zero"), ("add", "five", "zero"))).of(op)[0]), (7, 5, c))


@test("wrong kind: no check, no value, no name")
def _(eq):
    for op in OPS[3:]:
        r = Run(12, ("tuple", (op, "x", "empty")), {"L": 7}); e = r.of(op)[0]                    # h = 4 and 1: w = 6. Room 1+1+2, tuple 2: 6 is enough
        eq(op, [e["event_debit"], phases(e), stage(r.of("tuple")[0])["reference"], r.largest], [[6, 0], ["Quote", "WorkCheck", "FullHold", "Stage", "Commit"], formed(1), 6])


@test("one child in both positions: nothing from outside ends in its first run")
def _(eq):
    # let y = x+0 in op(e,e) with e = y+0. r(op) = max(2, 1+2) = 3, r(let) = max(2, 1+3) = 4, room 6.
    # e first: V = y = 4. e again: y and the first result, 8. The operation: 12, under last read y has ended: 8.
    for op, c in (("mul", 8), ("divmod", 5), ("and", 4), ("xor", 1)):                      # 144; 1 and 0: 3+1+1; 12; 0
        r = Run(12, ("let", "y", ("add", "x", "zero"), ("same", op, ("add", "y", "zero"))))
        eq(op, [live(e) for e in r.of("add")] + [live(r.of(op)[0])], [(0, 6, 4), (4, 6, 4), (8, 6, 4), (12 if RULE == "scope" else 8, 6, c)])


@test("a loop of divisions by jumps: Euclid on 12 and 5")
def _(eq):
    # f(a,b) = if b = 0 then a else f(b, (a ÷ b)[1]). Room of main 1+1+2 = 4; of f 1+2+max(2, 1+1, 1+2) = 6. R = 10 all the time.
    # 12,5: from the pool, V=0. 12 = 5*2+2. Then b = 2 (2 digits): V=2; 5 = 2*2+1, g = 3+2+1. Then a = 2, b = 1: V = 3;
    # 2 = 1*2+0, g = 3+2+1. Then a = 1, b = 0: V = 2. A compare forms 2. Largest 10+3+6.
    f = define("f", ["a", "b"], ("ifequal", "b", "zero", "a", ("call", "f", "b", ("get", ("divmod", "a", "b"), "one"))))
    r = Run(12, ("call", "f", "x", "five"), more={"f": f})
    eq("compare", [live(e) for e in r.of("compare")], [(0, 10, 2), (2, 10, 2), (3, 10, 2), (2, 10, 2)])
    eq("divmod", [live(e) for e in r.of("divmod")], [(0, 10, 7), (2, 10, 6), (3, 10, 6)]); eq("largest", r.largest, 19)


@test("order of the limits: W, then C, then L, for a >= b")
def _(eq):
    # W = 3 for entry and two reads, then 128; C = 7; L = 11.
    for grant, axis, tail in (({"W": 130, "C": 6, "L": 10}, "work", ["Quote", "WorkCheck"]),
                              ({"C": 6, "L": 10}, "construction", ["Quote", "WorkCheck", "WorkHold", "SizePass", "ConstructionCheck", "Release"]),
                              ({"W": 131, "C": 7, "L": 11}, None, SIZED)):
        e = Run(12, DIV, grant).of("divmod")[0]
        eq(str(grant), [e["terminal"].get("stop", {}).get("axis"), phases(e)], [axis, tail])


@test("a certified stop of shl is a refusal by W and says nothing of L")
def _(eq):
    e = Run(12, ("shl", "x", "big"), {"W": 100, "L": 4}, pool={"big": 2**40}).of("shl")[0]    # b = 41 >= bits(97)+2 = 9
    eq("event", [e["terminal"]["stop"]["axis"], phases(e), e["requested"]], ["work", ["Quote", "WorkCheck"], [None, None]])


@test("interruption: a refusal by L wins over hold and commit, before-quote over the refusal")
def _(eq):
    def stopped(after, L):
        r = Run(12, DIV, {"L": L}, schedule={"selection": ["main", "n0", 1], "after": after, "cause": "c"}); e = r.of("divmod")[0]
        return [e["terminal"]["stop"].get("axis"), phases(e), r.largest]
    refused = ["live", SIZED[:5] + ["Release"], 4]
    eq("hold", stopped("hold", 11), [None, SIZED[:6] + ["HostStop", "Release"], 4]); eq("hold, L short", stopped("hold", 10), refused)
    eq("commit", stopped("commit", 11), [None, SIZED, 11]); eq("commit, L short", stopped("commit", 10), refused)
    eq("before-quote", stopped("before-quote", 10), [None, [], 4])


@test("the limit of the build comes after L")
def _(eq):
    grant = lambda L: {"L": L}                                                            # 1 shifted by 8,000,000: c = 8,000,001, needs 8,000,005
    r = Run(1, ("shl", "x", "wide"), grant(8000004), pool={"wide": 8000000})
    eq("refused", [r.code, r.of("shl")[0]["terminal"]["stop"]["axis"]], [0, "live"])
    r = Run(1, ("shl", "x", "wide"), grant(8000005), pool={"wide": 8000000}); eq("incomplete", [r.code, "limit of this build" in r.err], [4, True])


@test("before entry: an analysis as an operand of the seven is refused")
def _(eq):
    for op in OPS[3:]:
        for e in ((op, ("ifequal", "x", "zero", "one", "two"), "x"), (op, "x", ("let", "y", "x", ("ifequal", "y", "zero", "one", "two")))):
            r = Run(12, e); eq(op, [r.code, r.lines, "analysis" in r.err], [2, [], True])


print("%d tests, %d failed" % (COUNT, len(FAILED))); sys.exit(bool(FAILED))
