"""drawn.py FIRST LAST [--mode development] [--jobs N]: programs of gen.py, compiled and by the evaluator, both observers. One JSON line; exit 1 unless all agree."""
import argparse, collections, concurrent.futures as cf, json, shutil, sys, time
import gen, rig


def one(job):
    seed, mode = job
    d = gen.make(seed)
    data = rig.raw(d)
    has = gen.ways(d)
    refs = {o: rig.reference(data, o) for o in rig.OBSERVERS}
    out, words = {}, None
    at = rig.WORK / ("p%s" % seed)
    turns = 0
    try:
        made = rig.units(data, mode)
        program = rig.image(made, at)
        for o in rig.OBSERVERS:
            try:
                offer = rig.wire(data, o)
            except (Exception, SystemExit) as e:
                out[o] = "refused" if refs[o][0] == 2 else "DIFFERENT"; words = str(e); continue
            got = rig.run(program, offer)
            out[o] = rig.verdict(refs[o], got)
            if out[o] not in ("equal", "refused"):
                words = [got[0], got[2][-200:], rig.first_difference(refs[o][1], got[1])]
        text = made["program.c"].decode()
        hands = {int(x) for x in __import__("re").findall(r"a1_hand\(r,&f,(\d+),pass", text)}
    except Exception as e:
        out = {o: "refused" if refs[o][0] == 2 else "BUILD" for o in rig.OBSERVERS}; words = "%s: %s" % (type(e).__name__, str(e)[:300]); hands = set()
    finally:
        shutil.rmtree(at, ignore_errors=True)
    lasts = {(f, s) for f, s, g, end, _ in has if end and f != g and f != d["program"]["entry"]}
    kinds = collections.Counter()
    ref = refs["ordinary"]
    if ref[0] == 0:
        row, longest, act = {}, 0, {}
        for line in ref[1].splitlines():
            if b'"event":"call"' in line:
                x = json.loads(line)
                if (x["definition"], x["occurrence"]) in lasts and x["committed_prefix_after"] > x["committed_prefix_before"]:
                    turns += 1
        end = json.loads(ref[1].splitlines()[-1])
        kinds["end " + ("report" if end["kind"] == "pre-entry" else "result" if "result" in end["projection"] else "cut" if "axis" in end["projection"].get("stop", {}) else "scheduled" if "stop" in end["projection"] else "other")] += 1
        kinds["selected event bought"] += b'"selected' in refs["linked-exact"][1]
    else:
        kinds["refused by both or one"] += 1
    kinds["calls handed over that ran: " + ("0" if not turns else "1-9" if turns < 10 else "10-63" if turns < 64 else "64 or more")] += 1
    kinds["group of %d" % (len(d["program"]["definitions"]) - 1)] += 1
    kinds["entry is a member"] += any(g == d["program"]["entry"] for _, _, g, _, _ in has)
    kinds["rules"] += any("rules" in x for x in d["program"]["definitions"].values())
    kinds["last call in an analysis in a let"] += any(e and deep and f != g for f, _, g, e, deep in has)
    kinds["calls that wait"] += any(not e for _, _, _, e, _ in has)
    return seed, out, words, kinds, turns, bool(hands)


def main():
    a = argparse.ArgumentParser(); a.add_argument("first", type=int); a.add_argument("last", type=int); a.add_argument("--mode", default="production"); a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    t, verdicts, kinds, bad, turns, frames, limits, handing = time.time(), collections.Counter(), collections.Counter(), [], 0, [], [], 0
    with cf.ProcessPoolExecutor(a.jobs) as pool:
        for seed, out, words, k, n, hands in pool.map(one, [(s, a.mode) for s in range(a.first, a.last + 1)], chunksize=4):
            verdicts.update(out.values()); kinds.update(k); turns += n; handing += hands
            if set(out.values()) - {"equal", "refused"}:
                (frames if set(out.values()) <= {"equal", "64 frames"} else limits if all(v == "equal" or v.startswith("limit") for v in out.values()) else bad).append([seed, out, words])
    print(json.dumps(dict(seeds=[a.first, a.last], mode=a.mode, seconds=round(time.time() - t), verdicts=verdicts, programs_that_hand_over=handing, handed_over_in_the_runs=turns, kinds=dict(sorted(kinds.items())), frames=[x[0] for x in frames], limits=[x[0] for x in limits], bad=bad[:20])))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
