"""The product of two numbers of k digits, as a number. usage: mul.py EVALUATOR k...
floor: what every edition 3 program pays at least (see 04): an addition with a result of each length k+1 .. 2k-1"""
import sys, random
from loomkit import start, run, program
from rivals import less, call, get, iszero, NONE, P
lit = lambda v: ("lit", v)
E4 = P({"main": (["p"], ("mul", get("p", 0), get("p", 1)))})
# edition 3: the powers of two up to y, then from the top: double, and add x where y has the digit
E3 = P({"main": (["p"], ("let", "y", get("p", 1), call("pw", get("p", 0), "y", 1, lit(())))),
 "pw": (["x", "y", "q", "L"], less("y", "q", call("dn", get("L", 0), get("L", 1), "x", "y", 0), call("pw", "x", "y", ("add", "q", "q"), ("tup", "q", "L")))),
 "dn": [([NONE, "l", "x", "y", "s"], "s"), (["q", "l", "x", "y", "s"], less("y", "q", call("dn", get("l", 0), get("l", 1), "x", "y", ("add", "s", "s")), call("dn", get("l", 0), get("l", 1), "x", ("sub", "y", "q"), ("add", ("add", "s", "s"), "x"))))]})
# edition 3, the other way: x doubled, added where y has the digit; one doubling list for both
E3b = P({"main": (["p"], ("let", "y", get("p", 1), call("pw", get("p", 0), "y", 1, lit(())))),
 "pw": (["x", "y", "q", "L"], less("y", "q", call("dn", get("L", 0), get("L", 1), get("L", 2), "y", 0), call("pw", ("add", "x", "x"), "y", ("add", "q", "q"), ("tup", "q", "x", "L")))),
 "dn": [([NONE, "x", "l", "y", "s"], "s"), (["q", "x", "l", "y", "s"], less("y", "q", call("dn", get("l", 0), get("l", 1), get("l", 2), "y", "s"), call("dn", get("l", 0), get("l", 1), get("l", 2), ("sub", "y", "q"), ("add", "s", "x"))))]})
def floor(k, top):   # the cheapest addition whose result has j digits: a + b + 3(m+1) + 4p with m >= j-1
    w = 0
    for j in range(k+1, top+1): w += min(a + b + 3*(max(a, b)+1) + 4*(2*(a+b+2)).bit_length() for a in (j-1, j) for b in (1, j-1, j) if b <= a and (a == j or b == 1 or b == a))
    return w
if __name__ == "__main__":
    for k in map(int, sys.argv[2:]):
        r = random.Random(k); x, y = (r.getrandbits(k) | 1 << k-1 | 1 for _ in "ab"); row = []
        for d, p in ((E4, "a4-pair"), (E3, "a3b-pair"), (E3b, "a3b-pair")):
            g = run(sys.argv[1], start(d, (x, y), p)); assert str(g["answer"]) == str(x*y), g; row.append((g["work"], g["lines"], round(g["bytes"]/1e6, 2)))
        top = (x*y).bit_length(); print(f"k={k:4} E4 {row[0]}  E3 from the top {row[1]}  E3 doubling x {row[2]}  floor for E3: work {floor(k, top)}, additions {top-k}", flush=True)
