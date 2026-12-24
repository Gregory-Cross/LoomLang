"""The shelf's way from written equations to an answer, against the mathematics, and wrong forms. usage, in the tree with the patches: shelf17.py EVALUATOR [plant]"""
import sys, json, random, collections, itertools; sys.path[:0] = ["examples", __file__.rsplit("/", 1)[0]]
import run as shelf; from loomkit import run
ev = sys.argv[1]; t = json.load(open("examples/17-rows-as-numbers/program.json")); R = random.Random(3); seen = collections.Counter(); bad = 0
def ask(n, eqs, claim, digits): return shelf.make_start(t, "bits", {"data": {"question": {"unknowns": n, "equations": eqs, "claim": claim}, "evidence": {"digits": digits}}, "grant": {"W": 10**7, "C": 10**6}}, "a4-pair")
for k in range(200):
    n, m = R.randrange(1, 4), R.randrange(1, 4); eqs = ["".join(R.choice("01") for _ in range(n)) + "=" + R.choice("01") for _ in range(m)]
    solves = lambda x: all(sum(int(a) * int(b) for a, b in zip(e, x)) % 2 == int(e[-1]) for e in eqs)
    claim = R.choice(["solution", "no solution"]); d = "".join(R.choice("01") for _ in range(n if claim == "solution" else m))
    if claim == "solution": right = solves(d)
    else:
        s = [sum(int(e.replace("=", "")[i]) for e, y in zip(eqs, d) if y == "1") % 2 for i in range(n + 1)]; right = s == [0] * n + [1]
        if right: assert not any(solves("".join(x)) for x in itertools.product("01", repeat=n))
    doc, _, want = ask(n, eqs if len(sys.argv) < 3 else [e[:n][::-1] + e[n:] for e in eqs], claim, d)
    got = run(ev, doc)["answer"]; seen[(claim, right)] += 1; bad += (got == want) != right
print("asked", {f"{a}, {'right' if b else 'wrong'}": c for (a, b), c in seen.items()}, "answers that differ from the mathematics:", bad)
for what, a in {"n too large (attempt b14)": (3, ["11=1"], "solution", "000"), "n too small": (1, ["11=1"], "solution", "1"), "digit 2": (2, ["12=1"], "solution", "11"), "no =": (2, ["111"], "solution", "11"),
                "certificate too long": (2, ["11=1"], "solution", "110"), "certificate with a line end": (2, ["11=1"], "solution", "11\n"), "other claim": (2, ["11=1"], "none", "1"), "equations as one text": (2, "11=1", "solution", "11")}.items():
    try: ask(*a); print("TAKEN:", what)
    except ValueError as e: print("refused:", what, "|", e)
