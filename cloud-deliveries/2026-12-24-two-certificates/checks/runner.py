"""The two new kinds of question in examples/run.py: python3 runner.py TREE 23|24"""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "examples/run.py"; s = p.read_text(); w = sys.argv[2]
def once(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
MEAN = "    # Program 12 rejects with 0, and 13 answers option.0 to a table of the wrong shape.\n"
if "if claim==1:" not in s: once(MEAN, "    if claim==1:return 'NOT_SHOWN'          # 23 and 24 say with other numbers, or ⟨k⟩, what is wrong\n" + MEAN)
END = "    raise ValueError('unknown example kind')\n"
if w == "23": once(END, """    if kind == 'refutation':
        # [1, -3] is "x1 or not x3": two numbers whose binary digits say which variables stand in it, plain and with a not.
        obj(q, 'clauses'); obj(e, 'steps')
        def clause(c):
            require(all(v and abs(v) <= 4096 for v in vec(c, integer)), 'a variable has a number from 1 to 4096, with a minus sign for its negation')
            return tuple(sum({1 << (s*v-1) for v in c if s*v > 0}) for s in (1, -1))
        def step(r):
            require(type(r) is list and len(r) == 2, 'a step is [clause, [numbers of earlier clauses]]')
            return clause(r[0]) + vec(r[1])
        F = vec(q['clauses'], clause)
        return (len(F), F + vec(e['steps'], step)), 1
""" + END)
else: once(END, """    if kind == 'squares':
        # A coefficient c becomes the two numbers max(0, c) and max(0, -c), a weight too. The program checks the two sizes h and s itself.
        obj(q, 'polynomial'); obj(e, 'squares')
        def poly(p):
            require(type(p) is list and all(type(t) is list and len(t) == 2 for t in p), 'a polynomial is a list of terms [coefficient, [exponents]]')
            return tuple((*pair_sign(c), vec(x)) for c, x in p)
        require(type(e['squares']) is list and all(type(r) is list and len(r) == 2 for r in e['squares']), 'a square is [weight, polynomial]')
        P, W = poly(q['polynomial']), tuple((*pair_sign(w), poly(p)) for w, p in e['squares'])
        top = lambda p: max((n for t in p for n in t[2]), default=0)
        size = lambda p: sum(a+b for a, b, _ in p)
        h = max(top(P)+1 >> 1, *(top(p) for _, _, p in W), 0) + 1
        return (h, (size(P) + sum((a+b)*size(p)**2 for a, b, p in W)).bit_length(), P, W), 1
""" + END)
p.write_text(s)
