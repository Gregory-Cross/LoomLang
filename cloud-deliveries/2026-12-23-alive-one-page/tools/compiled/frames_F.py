"""C: bytes of the compiled frame against F = 1 + parameters + r(body)."""
import sys, rig, re
from rig import lab, programs
import calls as C
def r(e):
    if isinstance(e, (str, int)): return 1
    if e[0] == "let": return max(r(e[2]), 1 + r(e[3]))
    if e[0] == "if": return max(1, r(("compare", e[1], e[2])), 1 + max(map(r, e[3].values()), default=0), r(e[4]))
    return max([1] + [j + r(x) for j, x in enumerate(e[1:])])
def left(n): return ("add", left(n - 1), 1) if n else "x"
def right(n): return ("add", 1, right(n - 1)) if n else "x"
def lets(n, i=0): return ("let", "a%d" % i, "x", lets(n, i + 1)) if i < n else "x"       # n names alive at once
def flat(n): return ("let", "a", "x", flat(n - 1)) if n else "x"
def letsin(n): return ("let", "a", letsin(n - 1), "a") if n else "x"                      # let a = (let a = .. in a) in a
fam = dict(left=left, right=right, lets=lets, letsin=letsin)
kind = sys.argv[1]
for n in map(int, sys.argv[2:]):
    body = fam[kind](n)
    doc = programs.start(dict(main=(["x"], ("f", "x")), f=(["x"], body)), 5, kind)
    data = lab.raw(doc)
    tree = C.lowered(data)[0]
    units, _ = lab.a1_bundle.bundle(data, "production", None, 0)
    s = lab.sizes(units)
    printed = re.findall(rb"cell frame\[(\d+)\]", units["program.c"])
    cap = re.findall(rb"static ticket \w+\[(\d+)\]", units["program.c"])
    try: lab.a1_bundle.finish(data, "production", None, s, 0); ok = "accepted"
    except Exception as w: ok = "REFUSED " + str(w)[:120]
    out = ""
    if ok == "accepted" and n <= 40:
        x = rig.go(lab.image(data), doc); out = "exit %s ..%s" % (x["exit"], x["last"][-40:].decode())
    print("%s n=%d F=%d sites=%d cells=%d printed=%s frame=%s tickets=%s %s %s" % (kind, n, 2 + r(body), len(tree[1].sites), tree[1].cells, printed, {k: v for k, v in s.items() if k != "root"}, cap, ok, out), flush=True)
