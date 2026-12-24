"""stops.py FIRST LAST COUNT: takes the first COUNT programs of gen.py in this range in which at least two calls between definitions are handed over and
which have 12 to 110 paid events. Each is stopped at every event at each of the three boundaries, and run with a grant of every committed sum and of one
less, in work and in construction. linked-exact buys the event of the stop. Every run is compared with the evaluator's whole stream."""
import collections, concurrent.futures as cf, copy, json, shutil, sys, time
import gen, rig


def plenty(seed):
    d = gen.make(seed)
    d["grant"], d["context"]["schedule"] = dict(W=10**6, C=10**6), "no-external-interruption"
    return d


def handed(d, events):
    lasts = {(f, s) for f, s, g, end, _ in gen.ways(d) if end and f != g and f != d["program"]["entry"]}
    return sum((e["definition"], e["occurrence"]) in lasts for e in events)


def events_of(d):
    code, out, _ = rig.reference(rig.raw(d), "ordinary")
    return [json.loads(x) for x in out.splitlines() if b'"kind":"private-event"' in x] if code == 0 else []


def fits(seed):
    d = plenty(seed)
    es = events_of(d)
    return seed if 12 <= len(es) <= 110 and handed(d, es) >= 2 else None


def one(seed):
    d = plenty(seed)
    es = events_of(d)
    lasts = {(f, s) for f, s, g, end, _ in gen.ways(d) if end and f != g and f != d["program"]["entry"]}
    data = rig.raw(d)
    made = rig.units(data)
    at = rig.WORK / ("s%s" % seed)
    program = rig.image(made, at)
    count, bad = collections.Counter(), []
    jobs = []
    for n, e in enumerate(es):
        spot = [e["definition"], e["occurrence"], e["visit"]]
        for after in ("before-quote", "hold", "commit"):
            x = copy.deepcopy(d)
            x["context"]["schedule"] = dict(selection=spot, after=after, cause="clock"); x["selection"] = spot
            jobs.append((after + (" at a call handed over" if tuple(spot[:2]) in lasts else ""), n, x))
    for axis, k in enumerate("WC"):
        for v in sorted({e["committed_pair"][axis] - m for e in es for m in (0, 1)} - {-1}):
            x = copy.deepcopy(d); x["grant"][k] = v
            jobs.append(("grant " + k, v, x))
    for turn, (kind, n, x) in enumerate(jobs):
        raw = rig.raw(x)
        if turn % 25 == 0 and rig.units(raw)["program.c"] != made["program.c"]:
            bad.append([seed, kind, n, "another text"])
        for o in rig.OBSERVERS:
            ref = rig.reference(raw, o)
            got = rig.run(program, rig.wire(raw, o))
            v = rig.verdict(ref, got)
            if v == "equal" and not kind.startswith("grant") and (b'"HostStop"' not in ref[1] or ref[1].count(b'"kind":"private-event"') != n + 1):
                v = "stop not reached"
            count[kind + ": " + v] += 1
            if v != "equal":
                bad.append([seed, kind, n, o, v, rig.first_difference(ref[1], got[1])])
    shutil.rmtree(at)
    return count, bad[:3], len(es)


if __name__ == "__main__":
    first, last, wanted = map(int, sys.argv[1:4])
    t = time.time()
    with cf.ProcessPoolExecutor(4) as pool:
        seeds = [s for s in pool.map(fits, range(first, last + 1), chunksize=8) if s][:wanted]
        total, bad, size = collections.Counter(), [], 0
        for c, b, n in pool.map(one, seeds):
            total += c; bad += b; size += n
    print(json.dumps(dict(programs=len(seeds), seeds=seeds, events=size, runs=sum(total.values()), seconds=round(time.time() - t), counts=dict(sorted(total.items())), bad=bad[:10])))
    sys.exit(bool(bad))
