"""Drawn programs of a4-pair, compiled and evaluated.   python3 -B campaign.py FROM COUNT OPERATION,OPERATION,..   needs rig.py's three folders

random_starts.make (from the third text) draws the program. It then runs once with a large grant. From that record come the other runs of the same
program: for up to three of its events, preferring the operations asked for, a grant that just pays it, one that lacks one unit of work or of
construction, a grant of nothing for the rest, and a stop at each of the three boundaries. An image doesn't know its grant, so one image serves all.
Each run is made for both observers, and by the images of both build modes in turn. Whole streams and exits must be equal, and the image's
account of blocks and owners must close."""
import collections, json, random, sys
import rig
from random_starts import make

EDGE = [2**31, 2**32 - 1, 2**32, 2**32 + 1, 2**33 - 1, 2**63, 2**64 - 1, 2**64, 2**64 + 1, 2**65, 2**95, 2**96 - 1, 2**96]


def pooled(r, d):
    """Other numbers: word edges, equal and nearly equal pairs, amounts around a width. Each value stands once in a pool."""
    taken = {json.dumps(v) for v in d["pool"].values()}
    for label, v in d["pool"].items():
        if type(v) is int and v and r.random() < .5:
            base = r.choice([r.choice(EDGE), r.getrandbits(r.choice([20, 64, 65, 130, 300])) | 1, r.randrange(1, 40), r.choice([31, 32, 33, 63, 64, 65, 96, 128])])
            if json.dumps(base) not in taken:
                taken.add(json.dumps(base)); d["pool"][label] = base


def answer(d, o="ordinary"):
    return rig.reference(rig.raw(d), o)


def variants(r, d, asked):
    plenty = dict(d, grant=dict(W=400000, C=30000), context=dict(d["context"], schedule="no-external-interruption"))
    yield "first", d
    yield "plenty", plenty
    code, out, _ = answer(plenty)
    if code:
        return
    events = [x for x in map(json.loads, out.splitlines()) if x["kind"] == "private-event"]
    chosen = [x for x in events if x["event"] in asked] or events
    for x in r.sample(chosen, min(3, len(chosen))):
        w, c = (400000 - x["balances_before"][0], 30000 - x["balances_before"][1])
        grant = lambda W, C: dict(plenty, grant=dict(W=max(0, W), C=max(0, C)))
        if x["event_debit"] != [0, 0]:
            dw, dc = x["event_debit"]
            yield "pays", grant(w + dw, c + dc)
            yield "work short", grant(w + dw - 1, c + r.choice([0, 1, dc, dc + 1, 50]))
            yield "nothing left", grant(w, c)
            if dc:
                yield "construction short", grant(w + dw + r.choice([0, 9]), c + r.randrange(dc))
        site = [x["definition"], x["occurrence"], x["visit"]]
        for after in ("before-quote", "hold", "commit"):
            stop = dict(plenty, selection=site, context=dict(d["context"], schedule=dict(selection=site, after=after, cause="timer")))
            yield after, stop
            if after == "hold" and r.random() < .3:
                yield "hold, short", dict(stop, grant=dict(W=w + max(0, x["event_debit"][0] - 1), C=c + x["event_debit"][1]))


def one(job):
    seed, asked = job
    r = random.Random(f"seven {seed}")
    d = make(seed, asked * 4 + ["add", "sub", "compare"], "a4-pair", batch="E4", big=seed % 2)
    pooled(r, d)
    found, count, k = [], collections.Counter(), 0
    try:
        images = [rig.image(rig.raw(d), mode) for mode in rig.MODES]
    except ValueError as why:
        both = answer(d)[0]
        return seed, collections.Counter({("not taken" if both == 0 else "both refuse", str(why)[:60]): 1}), []
    count["programs", ""] += 1
    for name, v in variants(r, d, asked):
        data = rig.raw(v)
        for o in rig.OBSERVERS:
            k += 1
            ref = rig.reference(data, o)
            got = rig.run(images[k // 2 % 2], rig.a1_emit.prepare(data, o)[1])
            fault = rig.judge(ref, got)
            if fault:
                found.append((name, o, fault, v))
            if ref[0]:
                count["exit %s" % ref[0], ref[2][:60].decode()] += 1
                continue
            last = [json.loads(x) for x in ref[1].splitlines()]
            events = [x for x in last if x["kind"] == "private-event"]
            for x in events:
                if x["event"] in asked:
                    way = x["phase"] if x["phase"] != "Commit" or "stop" not in x["terminal"] else "Commit, stopped"
                    route = next((f[p]["route"] for f in x["fragments"] for p in ("e4_price",) if p in f), "no quote")
                    count["event " + route, way + (", certified" if x["requested"] == [None, None] else "")] += 1
            end = last[-1].get("projection", {})
            count["run", "report" if not events else "result" if "result" in end else "stop " + next(iter(end.get("stop", {"failure": 0}).values()), "") if "stop" in end else "failure"] += 1
    return seed, count, found


if __name__ == "__main__":
    at, n, asked = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3].split(",")
    total, faults = collections.Counter(), 0
    with rig.pool(4) as ex:
        for seed, count, found in ex.map(one, [(s, asked) for s in range(at, at + n)], chunksize=8):
            total += count
            for name, o, fault, v in found:
                faults += 1
                if faults <= 5:
                    print("DIFFERENT", seed, name, o, fault)
                    (rig.WORK / f"different-{seed}.json").write_text(json.dumps(v))
    print("seeds", at, "to", at + n - 1, ",".join(asked))
    for (a, b), m in sorted(total.items()):
        print(f"{m:7} {a:22} {b}")
    print("DIFFERENT RUNS:", faults)
