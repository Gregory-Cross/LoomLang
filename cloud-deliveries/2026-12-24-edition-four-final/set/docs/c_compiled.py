# Documents for faults of compiled programs that edition 4's set doesn't see (../results/compiled.md). Each was run against the fault that it is written for.
P, L = (lambda x: ["local", x]), (lambda x: ["literal", x])
def one(sites, *parameters): return {"parameters": list(parameters or ("p",)), "root": "r", "sites": sites}
hold, before = (lambda at, cause="timer": (at, "hold", cause)), (lambda at, cause="timer": (at, "before-quote", cause))

# Open calls. A compiled program may stop at a call out of 64 open activations, so the 64th is the last one that each has room for. d is the first.
d64 = one({"r": ["call", "f", ["q"]], "q": P("d.p")})
endless = one({"r": ["let", "c", "u"], "c": ["call", "f", ["a"]], "a": P("f.x"), "u": P("f.r")}, "x")     # the 63rd visit of f.c is made in the 64th activation
down = one({"r": ["case_of", "t", "order", [[2, "k"]], "z"], "t": ["prim", "compare", ["a", "b"]], "a": P("f.x"), "b": L("0"),                   # f calls itself in a let until its argument is 0
            "k": ["let", "c", "u"], "c": ["call", "f", ["m"]], "m": ["prim", "sub", ["e", "g"]], "e": P("f.x"), "g": L("1"), "u": P("f.k"),
            "z": ["let", "i", "o"], "i": ["call", "h", ["n"]], "n": L("1"), "o": P("f.z")}, "x")                                                 # then h is the 64th
last_place = one({"r": ["case_of", "t", "order", [[2, "j"]], "z"], "t": ["prim", "compare", ["a", "b"]], "a": P("h.y"), "b": L("0"),
                  "j": ["call", "h", ["m"]], "m": ["prim", "sub", ["c", "e"]], "c": P("h.y"), "e": L("1"), "z": P("h.y")}, "y")
one_more = one({"r": ["let", "w", "z"], "w": ["call", "g", ["v"]], "v": P("h.y"), "z": P("h.r")}, "y")
numbers = {"61": 61, "0": 0, "1": 1}
doc("64-open-and-a-call-in-last-place", "The last of 64 open activations calls itself in last place. That opens no new one and is no limit (E3-c)", definitions={"d": d64, "f": down, "h": last_place}, pool=numbers)
doc("64-open-and-no-work-for-one-more", "At the call that would open the 65th activation the work is used up, and that is the stop (E4-e, Limits of a build)", definitions={"d": d64, "f": down, "h": one_more, "g": one({"r": P("g.x")}, "x")}, pool=numbers, want=short_work(("h", "w", 1)))
doc("64-open-and-a-hold-at-one-more", "The schedule stops the call that would open the 65th activation, at its hold (E4-e, Limits of a build)", definitions={"d": d64, "f": endless}, pool={"v": 1}, stop=hold(("f", "c", 63)))
doc("64-open-and-a-stop-before-one-more", "The schedule stops the call that would open the 65th activation before its quote, with the words that a compiled program uses for its own limit (E4-e, Limits of a build)", definitions={"d": d64, "f": endless}, pool={"v": 1}, stop=before(("f", "c", 63), "stack guard"))

# The order of the stops at one event
r = ("d", "r", 1)
doc("length-short-of-both", "`length` lacks work and construction: it is refused for work (E4-b, The phases of an event, in order)", {"r": ["length", "a"], "a": P("d.p")}, {"t": ["tuple", ["v", "v"]], "v": 1}, short_both(r))
doc("tuple-short-at-its-hold", "A tuple lacks construction, and the schedule asks for a stop at its hold, which is never reached (E4-e)", {"r": ["tuple", ["a"]], "a": P("d.p")}, {"v": 1}, short_construction(r), hold(r))
doc("read-stopped-at-its-hold", "The schedule stops a read at its hold (E4-e)", {"r": P("d.p")}, {"v": 1}, stop=hold(r))
doc("no-work-but-a-stop-before", "A read has no work left, but the schedule stops it before the quote (E4-e)", {"r": P("d.p")}, {"v": 1}, short_work(r), before(r))
doc("sum-held-for-the-memory-guard", "The schedule stops a sum at its hold with the words of the program's own guard: the record names the route all the same (E4-e, Limits of a build)", {"r": ["prim", "add", ["a", "a"]], "a": P("d.p")}, {"v": 1}, stop=hold(r, "memory guard"))

# Who paid for a value
doc("argument-through-a-let-and-an-analysis", "The payment for an argument passes an analysis and a let on its way to the call (E3-c)", pool={"v": 1}, want=paid(),
    definitions={"d": one({"r": ["call", "f", ["l"]], "l": ["let", "a", "s"], "a": P("d.p"), "s": ["case_of", "b", "order", [[0, "x"]], "y"], "b": P("d.l"), "x": L("v"), "y": P("d.p")}), "f": one({"r": P("f.x")}, "x")})
doc("bare-none-bound-by-a-let", "An analysis gives none by itself, and a let binds it: its line and each read of it name the analysis as the origin (E3-c)",
    {"r": ["let", "c", "u"], "c": ["case_of", "a", "order", [[0, "x"]], "y"], "a": P("d.p"), "x": L("v"), "y": L("v"), "u": P("d.r")}, {"v": 1}, paid(), select=("d", "u", 1))
doc("call-inside-a-second-argument", "An inner call opens its places while the first argument of the outer one waits (E3-c)", want=paid(), pool={"v": 1, "w": 2},
    definitions={"d": one({"r": ["call", "f", ["a", "c"]], "a": P("d.p"), "c": ["call", "f", ["e", "g"]], "e": L("w"), "g": L("v")}), "f": one({"r": P("f.y")}, "x", "y")})
call = lambda f, *a: ["call", f, list(a)]
doc("two-calls-that-give-a-bare-none", "Each of two calls returns the none of an analysis: for the caller the call has paid, not the analysis inside nor what its subject cost (E3-c)", want=paid(), pool={"v": 1},
    definitions={"d": one({"r": ["tuple", ["b", "c"]], "b": call("f", "e"), "e": P("d.p"), "c": call("f", "g"), "g": P("d.p")}), "f": one({"r": ["case_of", "a", "order", [[0, "k"]], "y"], "a": P("f.x"), "k": L("v"), "y": L("v")}, "x")})
doc("analysis-inside-a-shared-operand", "One site stands in both places of a sum, and the analysis inside it is visited twice (E4-b, Operands)",
    {"r": ["prim", "add", ["n", "n"]], "n": ["length", "t"], "t": ["tuple", ["c"]], "c": ["case_of", "a", "order", [[0, "x"]], "y"], "a": P("d.p"), "x": L("v"), "y": L("v")}, {"v": 1}, paid())
doc("comparison-short-of-both", "A comparison lacks work and construction: it is refused for work (E4-b, The phases of an event, in order)", {"r": ["prim", "compare", ["a", "a"]], "a": P("d.p")}, {"v": 1}, short_both(r))
doc("rules-that-call-themselves-in-last-place", "The search after such a call names the activation that paid for the argument, which is gone (E3-c)", want=paid(), pool={"v": 1, "s": ["case", "option", 2, 1, "v"]}, offered="s",
    definitions={"d": one({"r": call("f", "a"), "a": P("d.p")}),
                 "f": {"parameters": ["x"], "rules": [{"patterns": [["con", "option", 1, [["var", "w"]]]], "body": "j"}, {"patterns": [["var", "u"]], "body": "e"}], "sites": {"j": call("f", "b"), "b": P("f.r0.w"), "e": P("f.r1.u")}}})
doc("many-turns-in-one-frame", "Calls in last place, each with a call as its argument: each opens a new activation in the frame of the old one, and every turn gives back what it took (E3-c)", pool={"v": 1}, stop=before(("f", "r", 70)),
    definitions={"d": one({"r": call("f", "a"), "a": P("d.p")}), "f": one({"r": call("f", "c"), "c": call("g", "b"), "b": P("f.x")}, "x"), "g": one({"r": P("g.x")}, "x")})
