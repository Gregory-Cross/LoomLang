"""Writes the table of the kept test a1_deep.py: starts, limits and the digests that the evaluator gives.   python3 -B make_deep.py OUT.json
A run that its limit ends has the evaluator's lines up to the first call that doesn't fit (guard.levels finds it) and the records of a stop that the repository's own
a1_compare.py makes from them. No image runs here."""
import hashlib, json, os, sys
import lab, programs
from programs import EQUAL
sys.path.insert(0, str(lab.M2))
import a1_compare
os.environ.setdefault("LOOM_GEN", ".")


def lets(n):
    return programs.start(dict(main=(["x"], ("go", "x")), go=(["x"], ("if", "x", 0, {EQUAL: 0}, ("let", "r", ("go", ("sub", "x", 1)), ("add", "r", 1))))), n, "lets%d" % n)


def waits(n):
    """A sum, a get, a tuple, a call with two arguments, a length and the subject of an analysis wait in every frame."""
    deep = ("get", ("tuple", ("pick", ("sub", "x", 1), ("go", ("sub", "x", 1))), "x"), 0)
    return programs.start(dict(main=(["x"], ("go", "x")), pick=(["a", "b"], "b"), go=(["x"], ("if", "x", 0, {EQUAL: 0}, ("add", "x", deep)))), n, "waits%d" % n)


def cases(n, rules):
    """A value of n nested cases, taken apart by a definition by rules, or by an analysis with an arm. A tree of calls: the second call finds places that the first gave back."""
    d = programs.start(dict(main=(["x"], ("depth", "x")), depth=(["x"], "x")), 0, ("rules%d" if rules else "arms%d") % n)
    d["declarations"] = [["a", 2]]
    d["pool"] = {"c0": 0, "one": 1}
    for i in range(1, n + 1):
        d["pool"]["c%d" % i] = ["case", "a", 2, 1, "c%d" % (i - 1)]
    d["admissions"] = dict(h0="c%d" % n)
    sites = {"s": ["prim", "add", ["l", "o"]], "l": ["call", "depth", ["y"]], "o": ["literal", "one"], "e": ["literal", "c0"]}
    if rules:
        sites["y"] = ["local", "depth.r0.y"]
        d["program"]["definitions"]["depth"] = dict(parameters=["x"], sites=sites, rules=[dict(patterns=[["con", "a", 1, [["var", "y"]]]], body="s"), dict(patterns=[["var", "z"]], body="e")])
    else:
        sites.update(y=["local", "depth.c.b0"], c=["case_of", "p", "a", [[1, "s"]], "e"], p=["local", "depth.x"])
        d["program"]["definitions"]["depth"] = dict(parameters=["x"], sites=sites, root="c")
    return d


def stream(d, observer, limit):
    import guard
    ref = lab.reference(d, observer)
    assert ref["exit"] == 0, ref["err"]
    out = ref["out"]
    rows, most = guard.levels(d, out)
    at = next((r[0] for r in rows if r[1] == limit and r[4]), None)
    if at is None:
        assert most <= limit
        return out, most
    raw = out.splitlines(keepends=True)
    head, paid = b"".join(raw[:at]), json.loads(raw[at])
    stop = a1_compare.stop_record(paid, a1_compare.last_debit(head, len(head)), "stack guard")
    cuts = [lab.a1_emit.encode(a1_compare.subject_cut(e, json.loads(stop))) for e in a1_compare.open_subjects(head)]
    end = json.loads(raw[-1])
    projection = {k: v for k, v in end["projection"].items() if k not in ("result", "stop")}
    projection["stop"] = dict(cause="stack guard")
    return head + stop + b"".join(cuts) + lab.a1_emit.encode(dict(end, projection=projection, private_projection_accesses=[])), most


if __name__ == "__main__":
    out = []
    for name, d, limit in (("lets, one call to spare", lets(500), 503), ("lets, exactly", lets(500), 502), ("lets, one call too many", lets(500), 501),
                           ("everything waits", waits(68), 1000), ("everything waits, at the limit", waits(68), 66), ("open subjects at the limit", programs.subject(90), 80),
                           ("rules", cases(200, True), 1000), ("rules at the limit", cases(200, True), 100), ("arms", cases(200, False), 1000), ("a tree, exactly", programs.tree(7), 9),
                           ("two that call each other", programs.both(90), 1000)):
        streams = {}
        for observer in lab.OBSERVERS:
            s, most = stream(d, observer, limit)
            streams[observer] = hashlib.sha256(s).hexdigest()
        out.append(dict(name=name, limit=limit, frames=most, start=json.loads(lab.raw(d)), streams=streams))
        print(name, limit, most, len(s), lab.ending(s), flush=True)
    with open(sys.argv[1], "w", newline="\n") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",", ":")) for r in out) + "\n]\n")
