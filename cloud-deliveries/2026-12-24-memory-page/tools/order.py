"""Does the evaluator write the projection's accesses in the page's order (A-e.5)? The walk below is the page's."""
import collections, gen, side, ocaml, sys
def walk(rows, roots):
    slots = {}
    return slots
def page_order(ac):
    """From the accesses themselves: rebuild the graph, then walk it as the page says."""
    kids = collections.OrderedDict(); nat = set(); roots = []
    k = lambda r: repr(r)
    for a in ac:
        if a["access"] == "construction-slot": kids.setdefault(k(a["reference"]), {})[a["position"]] = k(a["obtained_reference"])
        elif a["access"] == "natural-payload": nat.add(k(a["reference"]))
        else: kids.setdefault(k(a["reference"]), {})
    return kids, nat
n = collections.Counter(); first = None
for i in range(int(sys.argv[1])):
    d, r = gen.draw(i); d["grant"]["L"] = 10 ** 9
    try: rows = ocaml.raw(d)[1]
    except Exception: continue
    if not rows or rows[-1]["kind"] != "public-projection" or "result" not in rows[-1]["projection"]: continue
    ac = rows[-1]["private_projection_accesses"]
    if not ac: continue
    kids, nat = page_order(ac); seen = set(); out = []
    def go(v):
        if v in seen: return
        seen.add(v)
        if v in nat: out.append(("natural-payload", v)); return
        out.append(("construction-header", v))
        for p, c in sorted(kids[v].items()): out.append(("construction-slot", v, p, c)); go(c)
    go(repr(ac[0]["reference"]))
    got = [(a["access"], repr(a["reference"])) + ((a["position"], repr(a["obtained_reference"])) if a["access"] == "construction-slot" else ()) for a in ac]
    same = got == out; n["same order" if same else "same set, other order" if sorted(got) == sorted(out) else "other set"] += 1
    if not same and (first is None or len(got) < len(first[1])): first = (i, got, out)
print(n); print(first)
