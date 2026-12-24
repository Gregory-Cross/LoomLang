"""compare.py FIRST LAST [--mode production|development] [--jobs N]: draw.py's programs, compiled and evaluated, whole streams, byte for byte.
Each: both observers with a large grant, then with exactly the price paid, with one unit of work less and with one unit of construction less."""
import argparse, collections, concurrent.futures as cf, copy, json, sys, time
import draw, lab


def one(job):
    seed, mode = job
    doc = draw.make(seed); data = lab.data_of(doc)
    said, notes, handed = collections.Counter(), [], 0
    try:
        made = lab.texts(data, mode)
        at = lab.image(made, lab.WORK / ("d%d-%s" % (seed, mode)))
    except Exception as e:
        refs = lab.evaluated(data, "ordinary")
        return seed, {"NO IMAGE" if refs[0] == 0 else "refused by both": 1}, ["%s: %s" % (type(e).__name__, str(e)[:200])], set(), 0, "a1_hand(" in "", ""
    try:
        first = lab.evaluated(data, "ordinary")
    except lab.subprocess.TimeoutExpired:
        at.unlink()
        return seed, {"NOT JUDGED, the evaluator needs over 60 s": 1}, [], set(), 0, False, ""
    rows = [json.loads(x) for x in first[1].splitlines()] if first[0] == 0 else []
    lasts = draw.last_places(doc)
    handed = sum(x.get("event") == "call" and (x["definition"], x["occurrence"]) in lasts and x["committed_prefix_after"] > x["committed_prefix_before"] for x in rows)
    paid = next((x["committed_pair"] for x in reversed(rows) if "committed_pair" in x), None)
    runs = [("full", data, o) for o in lab.BOTH]
    if paid:
        for k, (label, w, c) in enumerate((("at the price", 0, 0), ("work one below", 1, 0), ("construction one below", 0, 1))):
            if paid[0] >= w and paid[1] >= c:
                d = copy.deepcopy(doc); d["grant"] = dict(W=paid[0] - w, C=paid[1] - c)
                runs.append((label, lab.data_of(d), lab.BOTH[(seed + k) % 2]))
    ends = set()
    for label, x, o in runs:
        want = first if label == "full" and o == "ordinary" else lab.evaluated(x, o)
        got = lab.run(at, x, o)
        v = lab.judge(want, got)
        said[label + ": " + v] += 1
        if label != "full" and want[0] == 0:
            ends.add(label + (" stops" if b'"stop"' in want[1].splitlines()[-1] else " ends"))
        if v != "equal":
            notes.append([label, o, v, got[0], got[2][-160:]])
    at.unlink()
    end = "" if not rows else "cut" if "stop" in rows[-1].get("projection", {}) else "result"
    return seed, dict(said), notes, draw.traits(doc) | ends | {"main run: " + end}, handed, "a1_hand(" in made["program.c"].decode(), end


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("first", type=int); p.add_argument("last", type=int); p.add_argument("--mode", default="production"); p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args(); t = time.time()
    verdicts, traits, notes, calls, programs, most = collections.Counter(), collections.Counter(), [], 0, 0, 0
    with cf.ProcessPoolExecutor(a.jobs) as pool:
        for seed, said, bad, has, n, hands, _ in pool.map(one, [(s, a.mode) for s in range(a.first, a.last + 1)], chunksize=4):
            verdicts.update(said); traits.update(has); calls += n; programs += hands; most = max(most, n)
            notes += [[seed, *x] if type(x) is list else [seed, x] for x in bad]
    print(json.dumps(dict(seeds=[a.first, a.last], mode=a.mode, seconds=round(time.time() - t), runs=sum(verdicts.values()), verdicts=dict(sorted(verdicts.items())), programs_that_hand_over=programs,
                          calls_handed_over=calls, most_in_one_run=most, traits=dict(sorted(traits.items())), not_equal=notes[:40]), indent=1))
    sys.exit(any("equal" != v.split(": ")[-1] and "refused by both" not in v and "stack guard" not in v and "limit" not in v and "NOT JUDGED" not in v for v in verdicts))
