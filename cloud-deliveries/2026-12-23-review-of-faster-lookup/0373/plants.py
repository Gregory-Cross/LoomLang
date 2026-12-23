"""The comparison must fail when it should: (1) the new product replaced by a sum, (2) the guards z_isint and z_isnat answer 1 for everything.
(2) also shows that these guards, not the helpers, keep the malformed answers equal. Then the author's forecast and native counts recounted."""
import sys, collections
from common0373 import *; import certs as c
A = sys.argv[1] + "/"
def both(a, b, v): return [(q["kind"], q["value"]) for q in (run(BASE, start(a, v, "a3b-pair", 400000, 60000)), run(DRAFT, start(b, v, "a4-pair", 400000, 60000)))]
z0, bad = c.z(0), Case("zrow", 0, E)
a, b = at(old("library"), "mul"), at(new("library"), "mul"); print("as delivered: mul(0, zrow.0(<>))", both(a, b, (z0, bad)))
for d in (a, b):
    for g in ("z_isint",): d["program"]["definitions"][g] = dict(parameters=["a"], root="r", sites=dict(r=["literal", "one"]))
print("guard off:    mul(0, zrow.0(<>))", both(a, b, (z0, bad)))
for f, v in (("snf", c.snf(1, 2, 2, 2, 2, 1)), ("pell", c.pell(13, 0)), ("poly", c.factor([2, 1], [3, 1])), ("ob", c.ob(2, 2, 2, 5)), ("prime", c.prime(7))):
    a, b = old(f), new(f); n = "mul" if f in ("pell", "prime") else "nmul"; b["program"]["definitions"][n]["sites"][b["program"]["definitions"][n]["root"]][1] = "add"
    q = both(a, b, v); print("product planted as sum:", f, q, "DIFFERENT" if q[0] != q[1] else "same")
r = [json.loads(l) for l in open(D + "forecast.jsonl")]; o = sum(x["old"][0] for x in r); i = sum(x["forecast_inline"][0] for x in r); m = sum(x["mul_only"][0] for x in r)
print("forecast rows", len(r), "replayed", sum(x["replayed"] for x in r), "W", o, i, m, "saved %.2f%% %.2f%%" % (100 - 100 * i / o, 100 - 100 * m / o))
r = [json.loads(l) for f in ("native-forecast", "native-forecast-continuation") for l in open(A + f)]; print("native forecast rows matching", sum(x["match"] for x in r), "of", len(r))
for f in ("library", "checkers"):
    e = {}
    for p in ("native-", "native-r1-"):
        for l in open(A + p + f):
            x = json.loads(l)
            if p == "native-" or not e[x["kind"], x["id"], x["edition"]]: e[x["kind"], x["id"], x["edition"]] = x["match"]
    print("native", f, "matching", sum(e.values()), "of", len(e), dict(collections.Counter(k[2] for k, v in e.items() if v)))
