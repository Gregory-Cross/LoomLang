"""python3 -B show.py START.json : the program as nested expressions, printed from the sites (my printer)."""
import json, sys
d = json.load(open(sys.argv[1])); D = d["program"]["definitions"]
def e(f, o):
    k, *a = D[f]["sites"][o]; g = lambda x: e(f, x)
    if k == "literal": v = d["pool"][a[0]]; return str(v) if type(v) is int else a[0]
    if k == "local": return a[0].split(".", 1)[1]
    if k == "let": return "let %s=%s in %s" % (o, g(a[0]), g(a[1]))
    if k == "call": return "%s(%s)" % (a[0], ",".join(map(g, a[1])))
    if k == "prim": return "(%s %s %s)" % (g(a[1][0]), {"add": "+", "compare": "?", "sub": "-"}[a[0]], g(a[1][1]))
    if k == "get": return "%s[%s]" % (g(a[0]), g(a[1]))
    if k == "length": return "|%s|" % g(a[0])
    if k == "tuple": return "<%s>" % ",".join(map(g, a[0]))
    if k == "case": return "%s.%d%s" % (a[0], a[1], g(a[2]))
    return "case %s of {%s%s}" % (g(a[0]), "; ".join("%s.%d(%s): %s" % (a[1], t, "%s.b%d" % (o, i), g(b)) for i, (t, b) in enumerate(a[2])), "; else: " + g(a[3]) if a[3] else "")
for f, q in D.items(): print("%s(%s) = %s" % (f, ",".join(q["parameters"]), e(f, q["root"]) if "root" in q else "; ".join("%s -> %s" % (json.dumps(r["patterns"]), e(f, r["body"])) for r in q["rules"])))
print("sites", sum(len(q["sites"]) for q in D.values()))
