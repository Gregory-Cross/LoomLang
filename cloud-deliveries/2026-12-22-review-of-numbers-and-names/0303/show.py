"""Prints PROGRAM.json as readable text. Run: python3 -B show.py PROGRAM.json"""
import json, sys
P = json.load(open(sys.argv[1]))
def pat(p): return p[1].split(".")[-1] if p[0] == "var" else "%s.%d(%s)" % (p[1], p[2], ",".join(map(pat, p[3])))
def ex(S, k, d):
    s = S[k]; o = s[0]; nl = "\n" + "  " * d; r = lambda x: ex(S, x, d + 1)
    if o == "local": return s[1]
    if o == "literal": return "'" + s[1]
    if o == "let": return "let %s = %s in %s" % (k, r(s[1]), nl + r(s[2]))
    if o == "call": return "%s(%s)" % (s[1], ", ".join(map(r, s[2])))
    if o == "tuple": return "<%s>" % ", ".join(map(r, s[1]))
    if o == "case": return "%s.%d(%s)" % (s[1], s[2], r(s[3]))
    if o == "prim": return "%s[%s](%s)" % (s[1], k, ", ".join(map(r, s[2])))
    if o == "get": return "get(%s, %s)" % (r(s[1]), r(s[2]))
    if o == "length": return "length(%s)" % r(s[1])
    if o == "case_of": return "match[%s:%s] %s {" % (k, s[2], r(s[1])) + "".join(nl + "%d -> %s" % (j, r(b)) for j, b in s[3]) + (nl + "else " + r(s[4]) if s[4] else "") + "}"
    raise Exception(o)
for n, D in P["program"]["definitions"].items():
    print("\n%s(%s) =" % (n, ", ".join(D["parameters"])))
    if "root" in D: print("  " + ex(D["sites"], D["root"], 2))
    else:
        for i, R in enumerate(D["rules"]): print("  r%d (%s) => %s" % (i, ", ".join(map(pat, R["patterns"])), ex(D["sites"], R["body"], 2)))
