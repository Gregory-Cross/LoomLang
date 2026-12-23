"""Old image against new image, byte for byte, on drawn starts, with an ending at every kind of boundary.
  python3 same.py worker FROM COUNT OUT          with TREE = the old tree, then the new one
  python3 same.py compare OLD.. -- NEW..
Both sides get the same limit of open frames, so only the printer and the search for a ticket differ. Endings asked for, at a drawn event each:
before-quote, hold, commit, the end of the work, the end of the construction, the limit of frames, the bytes of a record. Where neither the limit of
frames nor the bytes end the run, the evaluator's answer must be the same too."""
import collections, hashlib, json, random, subprocess, sys

ROOM, BYTES = 300, (1200, 2500, 5000)


def variants(d, out, r):
    """(name, start, limit, bytes of a record)"""
    rows = [e for e in map(json.loads, out.splitlines()) if e.get("kind") == "private-event"]
    yield "plain", d, ROOM, None
    if not rows:
        return
    for after in ("before-quote", "hold", "commit"):
        e = r.choice(rows)
        yield after, dict(d, context=dict(d["context"], schedule=dict(selection=[e["definition"], e["occurrence"], e["visit"]], after=after, cause="asked"))), ROOM, None
    e = r.choice(rows)
    yield "work", dict(d, grant=dict(d["grant"], W=max(0, e["committed_pair"][0] - r.randrange(2)))), ROOM, None
    yield "construction", dict(d, grant=dict(d["grant"], C=max(0, e["committed_pair"][1] - 1))), ROOM, None
    level, asked = {1: 1}, set()
    for e in rows:  # the levels, from the record alone: a call opens a frame. A self tail call is counted too, so this may ask for one that isn't reached
        if e["event"] == "call" and e["committed_prefix_after"] > e["committed_prefix_before"]:
            level[len(level) + 1] = level[e["activation"]] + 1
            asked.add(level[e["activation"]])
    if asked:
        yield "frames", d, r.choice(sorted(asked)), None
    yield "bytes", d, ROOM, r.choice(BYTES)


def worker(first, count, out):
    import draw, rig
    with open(out, "w") as f:
        for seed in range(first, first + count):
            d = draw.draw(seed); r = random.Random(seed); data = rig.raw(d)
            mode = rig.MODES[seed % 2]
            code, text, err = rig.reference(data)
            if code:
                print(json.dumps([seed, "refused by the evaluator", err[-60:]]), file=f); continue
            images = {}
            try:
                for n, (name, start, limit, most) in enumerate(variants(d, text, r)):
                    data, observer = rig.raw(start), rig.OBSERVERS[(seed // 2 + n) % 2]
                    key = limit, most
                    if key not in images:
                        u = rig.units(rig.raw(d), mode, limit)[0]
                        if most:
                            u = {k: b.replace(b"#define LOOM_A1 1\n", b"#define LOOM_A1 1\n#define A1_RECORD_BYTES %d\n" % most, 1) if k.endswith(".c") else b for k, b in u.items()}
                        images[key] = rig.link(u)
                    code, got, err, live = rig.run(images[key], data, observer)
                    last = json.loads(got.splitlines()[-1]) if got.endswith(b"\n") else {}
                    end = last.get("projection", {}).get("stop") or ({"result": 1} if "projection" in last else {"none": err.strip()[-40:]})
                    guard = end.get("cause") == "stack guard"
                    right = None
                    if not guard and name != "bytes" and rig.PATCHED:
                        a, b, e = rig.reference(data, observer)
                        right = (a, b) == (code, got) if a == 0 else a == code
                    print(json.dumps([seed, name, d["context"]["descriptors"]["profile"], mode, observer, limit, code, hashlib.sha256(got).hexdigest(), err, live, rig.account(live), str(sorted(end.items())), right, got.count(b"\n")]), file=f)
            except ValueError as why:
                print(json.dumps([seed, "refused by the compiler", str(why)[:80]]), file=f)
            for x in images.values():
                x.unlink()


def compare(old, new):
    read = lambda names: [json.loads(x) for n in names for x in open(n)]
    a, b = read(old), read(new)
    count, wrong, seeds = collections.Counter(), [], set()
    assert len(a) == len(b), (len(a), len(b))
    for x, y in zip(a, b):
        if len(x) == 3:
            count["%s" % x[1]] += 1; wrong += [(x, y)] * (x != y); continue
        seeds.add(x[0])
        x[9].pop("challenge", None); y[9].pop("challenge", None)
        bad = x[:12] != y[:12] or y[12] is False or not (y[10] or y[6] == 2)
        wrong += [(x, y)] * bad
        count["%-13s %s %-10s -> %s%s" % (y[1], y[2], y[3][:4], y[11][:60], "  = evaluator" if y[12] else "")] += 1
    print(len(seeds), "programs,", len(a), "runs on each side,", len(wrong), "differ or don't close")
    for k, n in sorted(count.items()):
        print("%6d %s" % (n, k))
    for x, y in wrong[:5]:
        print("WRONG", x, "\n     ", y)


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        i = sys.argv.index("--")
        compare(sys.argv[2:i], sys.argv[i + 1:])
