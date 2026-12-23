"""python3 twins.py ROWS.json     for each planted fault in the C text: a start of ROWS that shows it, and the first line that differs, as a row of TWINS."""
import collections, json, sys
import rig
from planted import PLANTS, SHARED

rows = json.load(open(sys.argv[1]))


def look(job):
    name, unit, old, new = job
    unit = unit.split("/")[1].replace("a1_runtime.c", "m1_runtime.c")  # its name in the bundle
    if old is None:
        old, new = SHARED, "    r->im->visits[i]=v==r->im->visits+i?*v:1; /* so that"
    for r in sorted(rows, key=lambda r: (r["streams"]["ordinary"]["lines"], r["name"])):
        data = rig.raw(r["start"])
        code, out, err, live = rig.run(rig.image(data, "development", [(unit, old, new)]), rig.a1_emit.prepare(data, "ordinary")[1])
        good = rig.reference(data, "ordinary")[1]
        if out == good or code or err or rig.judge((0, out, b""), (code, out, err, live)):
            continue
        a, b = [x.splitlines() for x in (good, out)]
        n = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
        words = lambda x: x.get("transition") or x.get("event") or x["kind"]
        kinds = [words(json.loads(x)) for x in a]
        return (name, [(unit, old, new)], r["name"], (kinds[n], kinds[:n].count(kinds[n])))
    return name


if __name__ == "__main__":
    with rig.pool(3) as p:
        for t in p.map(look, [x for x in PLANTS if x[1].startswith("runtime")]):
            print("    # NOT SEEN with exit 0: " + t if isinstance(t, str) else "    (%s, [(%s, %s,\n      %s)],\n     %s, %r, 0, \"\", OTHER, {})," % (
                json.dumps(t[0]), json.dumps(t[1][0][0]), json.dumps(t[1][0][1]), json.dumps(t[1][0][2]), json.dumps(t[2]), t[3]))
