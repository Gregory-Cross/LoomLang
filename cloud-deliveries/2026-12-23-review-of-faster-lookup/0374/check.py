"""python3 -B check.py NOTATION.PY REF N : there and back on N drawn documents of each kind of names, and the evaluator's record of the rebuilt document. Prints counts by kind."""
import collections, importlib.util, json, pathlib, sys
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here), str(here.parent / "shared")]
import draw, ref
spec = importlib.util.spec_from_file_location("notation", sys.argv[1]); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)
REF, COUNT = sys.argv[2], int(sys.argv[3])
def same(a, b, path=""):
    """First difference, field by field with sorts of values and written order of members; None if equal."""
    if type(a) is not type(b): return path
    if isinstance(a, dict):
        if path.endswith("/sites") or path.endswith("/definitions"):
            if list(a) != list(b): return path + " (names or their order)"
        elif set(a) != set(b): return path + " (members)"
        return next((x for k in a if (x := same(a[k], b[k], path + "/" + k))), None)
    if isinstance(a, list): return path + " (length)" if len(a) != len(b) else next((x for i, (p, q) in enumerate(zip(a, b)) if (x := same(p, q, "%s/%d" % (path, i)))), None)
    return None if a == b else path or "/"
def kind(out):
    q = json.loads(out.splitlines()[-1]) if out else {}
    p = q.get("projection", {})
    return "pre-entry" if q.get("kind") == "pre-entry" else next((k for k in ("stop", "failure", "result") if k in p), "none")
for names, brk, runs in (("plain", False, True), ("odd", False, True), ("odd", True, False), ("any", False, False)):
    c = collections.Counter(); first = {}; ops = collections.Counter()
    def note(k, i, x=""): c[k] += 1; first.setdefault(k, "T%d %s" % (i, str(x)[:150]))
    for i in range(COUNT):
        d = draw.document(i, names, breaks=brk); g = d["program"]; before = json.dumps(d)
        c["with rules"] += any("rules" in f for f in g["definitions"].values()); ops.update(n[0] for f in g["definitions"].values() for n in f["sites"].values())
        t = N.inverse(d)
        assert json.dumps(d) == before
        for mode, kw in (("graph-only", dict(graph_only=True)), ("strict", dict(external_pool=True))):
            try: g2, _, _ = N.parse(t, **kw)
            except (N.Error, ValueError) as x: note(mode + " refused", i, x); continue
            w = same(g, g2); note(mode + (" CHANGED" if w else " same"), i, w or "")
            if not w and N.inverse(g2) != t: note(mode + " text CHANGED", i)
            if not w and mode == "graph-only":
                g3 = N.load(N.canonical(g2)); t3 = N.inverse(g3); c["text of the sorted file differs from the text"] += t3 != t
                g4 = N.load(N.canonical(N.parse(t3, graph_only=True)[0])); note("sorted form " + ("fixed" if N.inverse(g4) == t3 and N.canonical(g4) == N.canonical(g) else "NOT FIXED"), i)
                if runs:
                    for obs in ("ordinary", "linked-exact"):
                        a = ref.run(REF, d, obs); b = ref.run(REF, dict(d, program=g3), obs)
                        note("record %s %s exit %d %s" % (obs, "same" if a == b else "DIFFERS", a[0], kind(a[1])), i, a[2] if a[0] else "")
    print("==", names + (" with line breaks" if brk else ""), COUNT, "documents; nodes", dict(sorted(ops.items())))
    for k in sorted(c): print("  %5d  %s   first %s" % (c[k], k, first.get(k, "-")))
