import sys; sys.path.insert(0, sys.argv[1]); sys.set_int_max_str_digits(0)
from look import *
A = Path(sys.argv[2]); ck = load(A / "checker.py"); base = json.loads((A / "bases/add.json").read_bytes()); case = json.loads((A / "bases/arm-else.json").read_bytes())
def go(what, d, f=None):
    d = json.loads(json.dumps(d)); f(d); raw = a1_emit.written(d)
    try: print(what, "|", {o: (v, w[:140]) for o, (v, w) in look(ck, raw, lab.text(raw)).items()})
    except Exception as e: print(what, "| emitter:", str(e)[:120])
def count(n): return lambda d: (d["declarations"].__setitem__(0, ["a", n]), [d["pool"].__setitem__(k, ["case", "a", n, d["pool"][k][3], "three"]) for k in "xy"])
go("a choice of 10^400", case, count(10**400)); go("a choice of 2^64-1", case, count(2**64 - 1)); go("a choice of 2^63, its last case at the input", case, lambda d: (count(2**63)(d), d["pool"].__setitem__("x", ["case", "a", 2**63, 2**63 - 1, "three"])))
go("a grant of 10^400 and one of 0", base, lambda d: d.__setitem__("grant", dict(W=10**400, C=0))); go("a grant of 2^64", base, lambda d: d.__setitem__("grant", dict(W=2**64, C=2**64))); go("work short by one, a grant of 2^62", base, lambda d: d.__setitem__("grant", dict(W=2**62, C=1)))
go("a selected visit of 2^64", base, lambda d: d.__setitem__("selection", ["d", "r", 2**64])); go("a number of 20,000 binary places", base, lambda d: d["pool"].__setitem__("three", ["natural", 20000, "1" * 20000])); go("a number of 5,000 digits", base, lambda d: d["pool"].__setitem__("three", 10**4999))
