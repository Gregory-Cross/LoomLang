"""Stops and cuts put into stored starts: at chosen events of a run each of the three boundaries, and W or C one short of a point of the run.
TREE=.. EV=.. python3 -B derive.py PART OF PROFILE..   What does the comparer say of the evaluator's own records?"""
import collections, json, random, sys
from concurrent.futures import ProcessPoolExecutor
import feed


def derived(raw, most=4):
    """(what, start) for a start whose run enters"""
    d = json.loads(raw)
    if d["context"]["schedule"] != "no-external-interruption":
        return
    code, out, _ = feed.evaluated(raw, "ordinary", 5)
    rows = [json.loads(x) for x in out.splitlines()] if code == 0 and len(out) < 2_000_000 else []
    events = [r for r in rows if r["kind"] == "private-event"]
    r = random.Random(d["start"])
    ruled = [e for e in events if e["event"] == "call"]
    chosen = {id(e): e for e in r.sample(events, min(most, len(events))) + r.sample(ruled, min(1, len(ruled)))}
    for e in chosen.values():
        for after in ("before-quote", "hold", "commit"):
            yield after, dict(d, context=dict(d["context"], schedule=dict(selection=[e["definition"], e["occurrence"], e["visit"]], after=after, cause="timer")))
        spent = [a - b for a, b in zip(e["initial"], e["settled"])]
        for k, axis in enumerate("WC"):
            if spent[k]:
                yield "short of " + axis, dict(d, grant=dict(d["grant"], **{axis: spent[k] - 1}))


def look(raw):
    out = []
    for what, d in derived(raw):
        made = feed.a1_emit.written(d)
        for o in feed.OBSERVERS:
            code, left, err = feed.evaluated(made, o, 5)
            if code:
                out.append((what, f"evaluator exit {code} " + err.decode()[:60], made)); continue
            out.append((what, feed.compared(made, o, left), made))
    return out


if __name__ == "__main__":
    part, of = map(int, sys.argv[1:3])
    jobs = [r for r in feed.starts_of(feed.TREE, set(sys.argv[3:])) if len(r) < 6000][part::of]
    count, least = collections.Counter(), {}
    with ProcessPoolExecutor(4) as ex:
        for rows in ex.map(look, jobs, chunksize=4):
            for what, said, made in rows:
                count[what, said] += 1
                if (what, said) not in least or len(made) < len(least[what, said]):
                    least[what, said] = made
    print(len(jobs), "starts,", sum(count.values()), "runs with a stop or a cut")
    for key, n in count.most_common():
        print(f"{n:6} {key[0]}: {key[1]}" + ("" if key[1] == "equal" else "   smallest: " + least[key].decode().strip()))
