"""The edges of the build's numbers, and lines that are too long."""
import sys; sys.set_int_max_str_digits(0)
from base import *; from model import *
b = Bench(TREE, WORK / "numbers")
d = json.loads((TEXTS / "sum.json").read_text()); image = b.image(d); big = dict(d, grant=dict(W=2**65, C=2**65))
P = [("step", 0), ("step", 1), ("step", 2)]
q = quote("ADD", nat(5), nat(2)); w = q[0]
for what, s, answer, fault in [
    ("work spent to one below the end, a literal", [("step", 0), ("spentw", 1), ("step", 2)], 1, None),
    ("work spent to the end, a literal", [("step", 0), ("spentw", 0), ("step", 2)], 0, "account capacity"),
    ("room for exactly the sum's work", P + [("spentw", w), ("step", 3)], 1, None),
    ("one less", P + [("spentw", w - 1), ("step", 3)], 0, "account capacity"),
    ("room for the widest sum (4), it is 3 wide", P + [("spentc", 4), ("step", 3)], 1, None),
    ("room for 3, which is enough", P + [("spentc", 3), ("step", 3)], 0, "account capacity"),
    ("the last ordinal", [("step", 0), ("prefix", 1), ("step", 2)], 1, None),
    ("none left", [("step", 0), ("prefix", 0), ("step", 2)], 0, "commit ordinal"),
    ("the last activation", [("activation", 1), ("step", 0)], 1, None),
    ("none left", [("activation", 0), ("step", 0)], 0, "activation"),
    ("no visit left", [("step", 0), ("visit", 2), ("step", 2)], 0, "site visit"),
    ("the last generation", [("step", 0), ("generation", 0), ("release", 0), ("step", 0), ("release", 0)], 1, None)]:
    code, _, err, _, st = b.run(image, big, s + [("end", 0)]); z = st[-1]
    print("%-5s %-46s answer %d fault %s" % ("ok" if (z["answer"], z["fault"]) == (answer, fault) else "OTHER", what, z["answer"], z["fault"]))
def ends(op, n, y=1):
    """`resource` after a sum whose left operand has n binary digits"""
    e = json.loads(json.dumps(d)); e["pool"]["input"] = 2**(n - 1); e["grant"] = dict(W=10**9, C=10**9); e["program"]["definitions"]["d"]["sites"]["r"][1] = op
    return b.run(images[op], e, P + [("step", 3), ("move", 3), ("project", 0), ("end", 0)])[4]
images = {}
for op in ("add", "sub", "compare"):
    e = json.loads(json.dumps(d)); e["program"]["definitions"]["d"]["sites"]["r"][1] = op; images[op] = b.image(e)
    for k, what in ((4, "the event"),):
        lo, hi = 1000, 200000
        if ends(op, hi)[k]["resource"] is None: print(op, "no limit up to", hi, "digits"); continue
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if ends(op, mid)[k]["resource"]: hi = mid
            else: lo = mid
        z = ends(op, hi)[k]; print("%s: with a left operand of %d binary digits (%d decimal) the event is still paid; with one more: answer %d, resource %s" % (op, lo, len(str(2**(lo - 1))) , z["answer"], z["resource"]))
