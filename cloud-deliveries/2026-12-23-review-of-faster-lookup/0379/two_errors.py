"""Why two of 400 shared drawings give another diagnostic (exit 2, no record) after COMPACT and NESTED: smallest case."""
from forms import *
from attack import doc, P
L = ["literal", "one"]; A = lambda s, z: {s: ["length", s + "c"], s + "c": ["case_of", s + "a", "option", [], s + "z"], s + "a": L, s + "z": L}
g = P(dict(**A("y", 0), **A("x", 0), r=["tuple", ["x", "y"]]))
print("document     ", ref.run(REF, doc(g))[::2])
for f in FORMS: print(f.ljust(13), ref.run(REF, doc(there_and_back(f, g)[2]))[::2])
D = load("de", os.path.join(HERE, "..", "shared", "draw_earlier.py"))
for i in (91, 277):
    p = D.document(i, 379)["program"]; n = 0
    for d in p["definitions"].values():
        s = d["sites"]
        for v in s.values():
            for c in (v[2] if v[0] == "prim" else v[1:] if v[0] in ("get", "length") else []):
                while s[c][0] == "let": c = s[c][2]
                n += s[c][0] == "case_of"
    print("shared drawing", i, "analyses as operands:", n)
