"""Does the rig give the streams that the project's own table states?  python3 check_rig.py [K/N]
The table a1_rules.json has the SHA-256 of each stream, made on Windows. Evaluator and both build modes must give it."""
import hashlib, json, sys
import rig
sys.path.insert(0, str(rig.REPO / "compiler/m2/development"))


def grown(d, n):  # as a1_rules.py says it: the rules between the first and the last are the first again, with their place as the number
    d = json.loads(json.dumps(d)); f = d["program"]["definitions"]["f"]; first, last = f["rules"]
    f["rules"] = [json.loads(json.dumps(first).replace('"n0"', '"n%d"' % j).replace('"m", 0', '"m", %d' % j)) for j in range(n - 1)] + [last]
    f["sites"].update(("n%d" % j, ["local", "f.r%d.x" % j]) for j in range(1, n - 1))
    return d


def one(item):
    row, d = item
    data, bad = rig.raw(d), []
    for o, s in row["streams"].items():
        if s is None:
            continue
        images = [rig.run(rig.image(data, m), rig.a1_emit.prepare(data, o)[1])[1] for m in rig.MODES]
        want = (row.get("whole") or row["streams"])[o]
        for who, text, w in [("evaluator", rig.reference(data, o)[1], want), *((m, x, s) for m, x in zip(rig.MODES, images))]:
            if w and hashlib.sha256(text).hexdigest() != w["sha256"]:
                bad.append((row["name"], o, who))
    return bad


if __name__ == "__main__":
    rows, starts = json.loads((rig.REPO / "compiler/m2/development/a1_rules.json").read_bytes()), {}
    for r in rows:
        d = dict(starts[r["of"]], grant=r["grant"], start=r["name"]) if "of" in r else r["start"]
        starts[r["name"]] = grown(d, r["rules"]) if "rules" in r else d
    k, n = map(int, (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/"))
    todo = [(r, starts[r["name"]]) for r in rows][k::n]
    with rig.pool() as p:
        bad = [b for x in p.map(one, todo, chunksize=4) for b in x]
    print(len(todo), "starts,", len(bad), "streams differ", bad[:20])
