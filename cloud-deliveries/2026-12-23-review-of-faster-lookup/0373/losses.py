"""Where a whole checker pays more after the change, and the smallest positive factors where the prime helpers lose."""
import io, contextlib
from common0373 import *; import certs as c
with contextlib.redirect_stdout(io.StringIO()):
    src = open("edges.py").read().split('print("== whole')[0]; exec(src)
for n in (4, 5, 6): show("snf identity %dx%d" % (n, n), *pair("snf", diag([1] * n, n, n)))
for n in (4, 5): show("snf zero %dx%d" % (n, n), *pair("snf", diag([0] * n, n, n)))
show("library mul 0*0", *pair("library", (c.z(0), c.z(0)), "mul")); show("library mul 1*1", *pair("library", (c.z(1), c.z(1)), "mul"))
print("prime.mul(1,b): first b with new W > old W, and mmul(1,b,n)")
for op, args in [("mul", (1, b)) for b in (1, 2**10, 2**12, 2**13, 2**14, 2**15, 2**16, 2**20)] + [("mul", (b, 1)) for b in (2, 200, 10**4, 10**6)] + [("mmul", (1, b, n)) for b, n in ((1, 2), (2, 3), (4, 5), (100, 101))] + [("mmul", (2, 2, 3)), ("mmul", (2, 1, 3))]:
    a, b = pair("prime", args, op)
    print(op, args, "old", [a["W"], a["C"]], "new", [b["W"], b["C"]], a["value"] == b["value"], flush=True)
