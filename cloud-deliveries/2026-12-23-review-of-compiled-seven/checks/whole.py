"""Whole programs: evaluator and compiled program, byte for byte.   python3 -B whole.py [drawn-from drawn-to]    (both.py says what to set)"""
import collections, json, random, sys
from concurrent.futures import ProcessPoolExecutor
import both, programs


def look(job):
    d, most, plant = job
    r = random.Random(d["start"]); count, bad = collections.Counter(), []
    try: images = [both.image(d, m, plant) for m in both.MODES]
    except ValueError as why: return collections.Counter({("not taken", str(why)[:60]): 1}), [], 0
    long = both.evaluated(d, "ordinary"); starts = [("plenty", d), *(programs.cuts(r, d, long[1], most) if long[0] == 0 else [])]
    for how, s in starts:
        for o in both.OBSERVERS:
            e = both.evaluated(s, o)
            for m, path in zip(both.MODES, images):
                f = both.difference(e, both.compiled(path, s, o))
                if f: bad.append((d["start"], how, m, o, f, s))
        lines = [json.loads(x) for x in e[1].splitlines()] if e[0] == 0 else []
        ev = [x for x in lines if x.get("kind") == "private-event"]
        end = json.dumps(lines[-1].get("projection", {}).get("stop", "result")) if lines else f"exit {e[0]} {e[2][:50]}"
        count["ends", end] += 1; count["asked", how] += 1
        for x in ev:
            if x["event"] in programs.OPS:
                route = next((f["e4_price"]["route"] for f in x["fragments"] if "e4_price" in f), x["event"] + " unquoted")
                count["event", route + " " + x["phase"] + (" certified" if x["requested"] == [None, None] else "")] += 1
    return count, bad, len(starts)


def main():
    a, b = map(int, sys.argv[1:3]) if len(sys.argv) > 2 else (0, 170)
    jobs = [(d, 9, None) for d in programs.grid(random.Random(5))] + [(d, 14, None) for d in programs.hand()] + [(d, 0, None) for d in programs.borders()] + [(programs.drawn(k), 12, None) for k in range(a, b)]
    total, bad, n = collections.Counter(), [], 0
    with ProcessPoolExecutor(4) as ex:
        for c, f, k in ex.map(look, jobs, chunksize=2): total += c; bad += f; n += k
    print(len(jobs), "programs", n, "starts, each for two observers in two build modes")
    for (a, b), m in sorted(total.items()): print(f"{m:6} {a:9} {b}")
    print("DIFFERENT:", len(bad))
    for x in sorted(bad, key=lambda x: len(json.dumps(x[5])))[:6]: print(*x[:5]); print("   ", json.dumps(x[5])[:1500])
if __name__ == "__main__": main()
