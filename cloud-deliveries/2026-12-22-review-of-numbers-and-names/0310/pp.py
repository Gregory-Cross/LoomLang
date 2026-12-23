"""Prints an E3 program in short notation. Run: python3 -B pp.py DOCUMENT.json (a start document or a bare program with "definitions")."""
import json, sys
def find(o):
    if isinstance(o, dict):
        if "definitions" in o: return o
        for v in o.values():
            r = find(v)
            if r: return r
def show(sites, k):
    s = sites[k]; g = lambda x: show(sites, x); t = s[0]
    if t == "local": return s[1]
    if t == "literal": return "'" + s[1]
    if t == "let": return "let %s=%s in\n   %s" % (k, g(s[1]), g(s[2]))
    if t == "call": return "%s(%s)" % (s[1], ", ".join(map(g, s[2])))
    if t == "tuple": return "<%s>" % ", ".join(map(g, s[1]))
    if t == "case": return "%s.%s[%s]" % (s[1], s[2], g(s[3]))
    if t == "case_of": return "case %s:%s {%s%s}" % (k, g(s[1]), "; ".join("%s.%s->%s" % (s[2], j, g(b)) for j, b in s[3]), "" if s[4] is None else "; else->" + g(s[4]))
    if t == "prim": return "%s(%s)" % (s[1], ", ".join(map(g, s[2])))
    if t in ("get", "length"): return "%s(%s)" % (t, ", ".join(map(g, s[1:])))
    return str(s)
if __name__ == "__main__":
    p = find(json.load(open(sys.argv[1])))
    ds = p["definitions"]
    for n, d in (ds.items() if isinstance(ds, dict) else [(x.get("name"), x) for x in ds]):
        if "root" in d: print("def %s(%s) =\n   %s" % (n, ", ".join(d["parameters"]), show(d["sites"], d["root"])))
        else:
            print("def %s(%s) rules" % (n, ", ".join(d["parameters"])))
            for r in d["rules"]: print("   |", json.dumps(r["patterns"]), "->", show(d["sites"], r["body"]))
