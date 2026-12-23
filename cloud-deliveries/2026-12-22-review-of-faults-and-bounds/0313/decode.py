"""Print a resolved E3 program as text. usage: decode.py PROGRAM.json [definition ...]; default: everything that main reaches."""
import json, sys
def text(name, d):
    S = d["sites"]
    def q(p): return p[1] if p[0] == "var" else "%s.%d(%s)" % (p[1], p[2], q(p[3][0]) if p[3] else "<>")
    def t(s, ind):
        n = S[s]; k = n[0]; nl = "\n" + "  " * ind
        if k == "local": return n[1].split(".", 1)[1]
        if k == "literal": return "`" + n[1]
        if k == "let": return "let %s = %s;%s%s" % (s, t(n[1], ind + 1), nl, t(n[2], ind))
        if k == "call": return n[1] + "(" + ", ".join(t(a, ind) for a in n[2]) + ")"
        if k == "tuple": return "<" + ", ".join(t(a, ind) for a in n[1]) + ">"
        if k == "case": return "%s.%d(%s)" % (n[1], n[2], t(n[3], ind))
        if k == "prim": return "%s[%s, %s]" % (n[1], t(n[2][0], ind), t(n[2][1], ind))
        if k == "length": return "len(" + t(n[1], ind) + ")"
        if k == "get": return "%s@%s" % (t(n[1], ind), t(n[2], ind))
        if k == "case_of":
            r = "case{%s} %s : %s" % (s, t(n[1], ind), n[2])
            for i, (j, b) in enumerate(n[3]): r += nl + "| %d b%d -> %s" % (j, i, t(b, ind + 1))
            return r + (nl + "| else -> " + t(n[4], ind + 1) if n[4] is not None else "")
        raise ValueError(n)
    h = "%s(%s)" % (name, ", ".join(d["parameters"]))
    if "rules" in d: return "\n".join("%s RULE [%s] = %s" % (name, ", ".join(map(q, r["patterns"])), t(r["body"], 1)) for r in d["rules"])
    return h + " = " + t(d["root"], 1)
def reach(defs, start="main"):
    seen = []; todo = [start]
    while todo:
        n = todo.pop(0)
        if n in seen: continue
        seen.append(n); todo += [s[1] for s in defs[n]["sites"].values() if s[0] == "call"]
    return seen
if __name__ == "__main__":
    defs = json.load(open(sys.argv[1]))["program"]["definitions"]
    for n in sys.argv[2:] or reach(defs): print(text(n, defs[n]) + "\n")
