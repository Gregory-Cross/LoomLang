"""edge.py: where a program loses its image by the patch. An entry that makes a tuple of m reads beside one call into a group whose widest call has w
arguments. For each w, the largest m that the build takes, on both trees (mingw's GCC at -O0, frame below 4000 bytes)."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import sizes


def program(m, w, profile="a3b-pair"):
    ps = ["p%d" % i for i in range(w)]
    f = {"r": ["case_of", "t", "order", [[2, "c"]], "e"], "t": ["prim", "compare", ["ta", "tb"]], "ta": ["local", "f.n"], "tb": ["literal", "zero"], "e": ["local", "f.n"],
         "c": ["call", "g", ["k", *["a%d" % i for i in range(1, w)]]], "k": ["prim", "sub", ["ka", "kb"]], "ka": ["local", "f.n"], "kb": ["literal", "one"], **{"a%d" % i: ["local", "f.n"] for i in range(1, w)}}
    g = {"r": ["call", "f", ["a"]], "a": ["local", "g.p0"]}
    m_ = {"r": ["tuple", ["c", *["x%d" % i for i in range(m)]]], "c": ["call", "f", ["a"]], "a": ["local", "m.p"], **{"x%d" % i: ["local", "m.p"] for i in range(m)}}
    return dict(admissions={"h": "one"}, batch="R", builtin_pool=[], context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile=profile), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
                declarations=[], grant=dict(W=10**6, C=10**6), offered=["h"], pool=dict(zero=0, one=1), selection=["m", "entry", 1], start="edge",
                program=dict(entry="m", definitions=dict(m=dict(parameters=["p"], root="r", sites=m_), f=dict(parameters=["n"], root="r", sites=f), g=dict(parameters=ps, root="r", sites=g))))


if __name__ == "__main__":
    grid = [(m, w) for w in (1, 2, 4, 8, 16, 32, 64) for m in range(60, 164, 1) if (m * 24 > 3700 - 24 * w - 400)][:]
    # the frame is a line in m, so three points give it
    pts = [(m, w) for w in (1, 2, 4, 8, 16, 32, 64) for m in (20, 60, 61, 100)]
    docs = [program(m, w) for m, w in pts]
    out = {}
    for name, tree in (("before", sys.argv[1]), ("after", sys.argv[2])):
        for (m, w), a in zip(pts, sizes.answers(tree, docs)):
            out.setdefault(w, {}).setdefault(name, {})[m] = a if type(a) is str else dict(root=a["root"], widest=max(v for k, v in a.items() if k != "root"))
    for w, x in out.items():
        b, a = x["before"], x["after"]
        print(json.dumps(dict(widest_call=w, root_before={m: v["root"] for m, v in b.items()}, root_after={m: v["root"] for m, v in a.items()}, widest_other_after=a[20]["widest"], per_read=(a[100]["root"] - a[20]["root"]) / 80)))
