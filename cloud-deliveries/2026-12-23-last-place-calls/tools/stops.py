"""python3 stops.py [SEED...] [--jobs N] [--find FIRST LAST]: stop programs of draw.py everywhere and compare, for both observers, byte for byte.

For each program, with a plentiful grant and no schedule, the evaluator's record names every event (site and visit). Then one image runs with
a scheduled stop at each event and each of the three boundaries (linked-exact buys that event), and with W or C cut to each committed sum and
to one less. The schedule, the grant and the selection are in the offer: the emitted text is made again for two of every ten variants and must be the same.
--find lists the seeds that qualify: 15 to 80 events, at least two calls in last place between definitions of the group run, one after the other.
Environment as for compare.py. Prints one JSON line; exit 1 on any verdict but equal, a changed text, or a boundary that was never reached."""
import argparse, collections, copy, json, os, shutil, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["LOOM_CHECKS"])
import draw, lab                                                                             # noqa: E402
from compare import difference, own, private                                                               # noqa: E402

SEEDS = [1, 3, 25, 28, 34, 47, 50, 54, 57, 59, 78, 110, 115, 129, 130, 132, 137, 141, 145, 156]
AFTER = ("before-quote", "hold", "commit")


def whole(seed):
    d = draw.make(seed)
    d["grant"] = dict(W=10**7, C=10**6)
    d["context"]["schedule"] = "no-external-interruption"
    return d


def events(d):
    ref = lab.reference(lab.raw(d), "ordinary")
    assert ref[0] == 0, ref[2]
    return [x for x in map(json.loads, ref[1].splitlines()) if x["kind"] == "private-event"]


def passes(d, es):
    """How many calls in last place from one member of the group to another ran, and whether two in a row did."""
    g = draw.group(d)
    last = {(c["caller"], c["site"]): c["target"] for c in draw.calls(d) if c["last"] and c["caller"] in g and c["target"] in g and c["target"] != c["caller"]}
    made = {}                                                            # activation -> (is it from such a call, caller's activation)
    n = row = 0
    for e in es:
        if (e["definition"], e["occurrence"]) in last:
            n += 1
            new = next(f["activation"] for f in e["fragments"] if f["phase"] == "Stage")
            made[new] = 1
            row += e["activation"] in made
    return n, row


def variants(d, es):
    """(kind, event, start)"""
    for i, e in enumerate(es):
        at = [e["definition"], e["occurrence"], e["visit"]]
        for after in AFTER:
            x = copy.deepcopy(d)
            x["selection"], x["context"]["schedule"] = at, dict(selection=at, after=after, cause="timer")
            yield after, i, x
    for axis, name in enumerate("WC"):
        for v in sorted({e["committed_pair"][axis] - k for e in es for k in (0, 1)} - {-1}):
            x = copy.deepcopy(d)
            x["grant"][name] = v
            yield "grant " + name, v, x


def one(seed):
    own()
    d = whole(seed)
    es, data = events(d), lab.raw(d)
    c, prefix = lab.text(data), lab.units(data)[0]
    image, words = lab.build(data, c)
    if image is None:
        return seed, len(es), passes(d, es), {}, {"compiler": words[:300]}, 0
    counts, bad, texts = collections.Counter(), [], 0
    for turn, (kind, at, x) in enumerate(variants(d, es)):
        raw = lab.raw(x)
        if turn % 10 < 2:
            texts += (lab.text(raw), lab.units(raw)[0]) != (c, prefix)
        for o in lab.OBSERVERS:
            ref, got = lab.reference(raw, o), lab.run(image, lab.a1_emit.prepare(raw, o)[1])
            v = lab.verdict(ref, got)
            if kind in AFTER and not (b'"HostStop"' in ref[1] and ref[1].count(b'"kind":"private-event"') == at + 1):
                v = "never reached" if v == "equal" else v
            counts[kind + ": " + v] += 1
            if v != "equal":
                bad.append([kind, at, o, v] + ([difference(ref, got)] if len(bad) < 3 else []))
    shutil.rmtree(image.parent, ignore_errors=True)
    return seed, len(es), passes(d, es), counts, bad, texts


def main():
    a = argparse.ArgumentParser()
    a.add_argument("seeds", type=int, nargs="*"); a.add_argument("--jobs", type=int, default=2); a.add_argument("--find", type=int, nargs=2)
    a = a.parse_args()
    if a.find:
        for s in range(*a.find):
            d = whole(s)
            if draw.features(d)["long"]:
                continue
            es = events(d)
            n, row = passes(d, es)
            if 15 <= len(es) <= 80 and n >= 2 and row:
                print(s, len(es), n, row, {k: v for k, v in draw.features(d).items() if v})
        return 0
    t, total, bad, texts, rows = time.monotonic(), collections.Counter(), {}, 0, []
    with private(), lab.pool(a.jobs) as pool:
        for seed, n, p, counts, b, changed in pool.map(one, a.seeds or SEEDS):
            total.update(counts)
            texts += changed
            rows.append([seed, n, p[0]])
            if b:
                bad[seed] = b[:20] if isinstance(b, list) else b
    fine = bool(total) and not bad and not texts and all(k.endswith(": equal") for k in total)
    print(json.dumps(dict(programs=len(rows), runs=sum(total.values()), seconds=round(time.monotonic() - t, 1), counts=dict(sorted(total.items())), texts_changed=texts,
                          seed_events_passes=rows, different=bad)))
    return int(not fine)


if __name__ == "__main__":
    sys.exit(main())
