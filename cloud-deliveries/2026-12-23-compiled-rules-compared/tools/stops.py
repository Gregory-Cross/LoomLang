"""python3 stops.py CAMPAIGN.jsonl OUT.jsonl COUNT [K/N]
For COUNT programs of a campaign: every planned stop (each paid event of the full run, before the quote, under the hold and after the commit) and every
grant that is one short (for each event: one unit of work less than the run needs up to and with it, one unit of construction less, both). Each case
runs in both build modes and under both observers, against the evaluator. The linked observer watches an event that goes round with the cases."""
import collections, json, sys, time
import rig, gen

HOOKS = ("before-quote", "hold", "commit")


def cases(d, text):
    """(name, start) from the records of the full run, which had room for everything."""
    w = c = 0
    events = []
    for x in map(json.loads, text.splitlines()):
        if x["kind"] != "private-event":
            continue
        a, b = x["event_debit"]
        w, c = w + a, c + b
        events.append(((x["definition"], x["occurrence"], x["visit"]), w, c, b))
    for n, (site, w, c, b) in enumerate(events):
        watch = list(events[(n * 7) % len(events)][0])
        for h in HOOKS:
            yield f"stop {n} {h}", dict(d, selection=watch, context=dict(d["context"], schedule=dict(selection=list(site), after=h, cause="planned")))
        yield f"grant W {n}", dict(d, selection=watch, grant=dict(W=w - 1, C=3000))
        if b:
            yield f"grant C {n}", dict(d, selection=watch, grant=dict(W=3000, C=c - 1))
            yield f"grant both {n}", dict(d, selection=watch, grant=dict(W=w - 1, C=c - 1))


def one(job):
    seed, theme = job
    d = gen.start(seed, theme)
    d["grant"] = dict(W=3000, C=3000)
    data = rig.raw(d)
    images = {m: rig.image(data, m) for m in rig.MODES}
    base = {o: json.loads(rig.a1_emit.prepare(data, o)[1]) for o in rig.OBSERVERS}
    seen, faults, lines = collections.Counter(), [], 0
    for name, e in cases(d, rig.reference(data, "ordinary")[1]):
        kind = " ".join(x for x in name.split() if not x.isdigit())
        whole = rig.raw(e)
        for o in rig.OBSERVERS:
            ref = rig.reference(whole, o)
            offer = rig.raw({k: e.get(k, v) if k in ("context", "selection", "grant") else v for k, v in base[o].items()})
            last = json.loads(ref[1].splitlines()[-1])["projection"] if ref[0] == 0 else {}
            stop = last.get("stop", {})
            seen[kind + ": " + ("cut" if "axis" in stop else "interrupted" if stop else "not stopped" if ref[0] == 0 else "refused")] += 1
            if o == "ordinary":
                seen["unreached lines"] += ref[1].count(b'"selection":"unreached"')
                seen["subject cuts"] += ref[1].count(b'"transition":"analysis-subject-cut"')
            else:
                seen["sample of a paid event"] += last.get("selected_debit", [0, 0]) != [0, 0]
            for m in rig.MODES:
                fault = rig.judge(ref, rig.run(images[m], offer))
                seen["runs"] += 1
                if fault:
                    faults.append((name, m, o, fault))
    return dict(seed=seed, theme=theme, seen=dict(seen), faults=faults[:20], count=len(faults))


def chosen(path, count):
    """Programs that return, have a call to rules and few enough events; those with rarer happenings first, and the themes in turn."""
    rows = [json.loads(x) for x in open(path)]
    often = collections.Counter(k for r in rows for k in r.get("facts", {}))
    fit = [r for r in rows if not r["faults"] and r["exit"] == 0 and r["facts"].get("ends result") and r["facts"].get("search matched") and 8 <= r["facts"]["events"] <= 34]
    fit.sort(key=lambda r: -sum(1 / often[k] for k in r["facts"]))
    turns, out = collections.defaultdict(list), []
    for r in fit:
        turns[r["theme"]].append(r)
    while len(out) < count and any(turns.values()):
        for t in sorted(turns):
            if turns[t] and len(out) < count:
                r = turns[t].pop(0); out.append((r["seed"], None))
    return out


if __name__ == "__main__":
    k, n = map(int, (sys.argv[4] if len(sys.argv) > 4 else "0/1").split("/"))
    t0, total, bad = time.time(), collections.Counter(), 0
    with rig.pool() as p, open(sys.argv[2], "a") as f:
        for row in p.map(one, chosen(sys.argv[1], int(sys.argv[3]))[k::n]):
            f.write(json.dumps(row) + "\n"); f.flush()
            total.update(row["seen"]); total["programs"] += 1; bad += row["count"]
            if row["faults"]:
                print(row["seed"], row["count"], row["faults"][0])
    print(dict(total), "differences", bad, round(time.time() - t0), "s")
