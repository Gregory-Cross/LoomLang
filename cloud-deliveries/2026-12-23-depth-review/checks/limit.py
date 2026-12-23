"""One call below the limit, at it, and one above, with the limit that the compiler itself computes.      python3 limit.py PROCESSES [NAME..]
Both observers, both modes, on a stack of 2 MiB as Windows gives. The greatest number of open frames comes from the evaluator's record alone. Below and
at the limit the whole record must be the evaluator's. Above it: the evaluator's lines up to the first call that doesn't fit, that call's line as
a1_compare.stop_record of the repository writes it with the words `stack guard`, one cut for each open subject, one projection. Everything given back."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
import made, rig
sys.path.insert(0, str(rig.M2))
import a1_compare as X  # the repository's own comparer, not the author's


def levels(text, tails, limit=None):
    """The greatest level; with `limit` also the number of the line of the first call that finds so many frames open, and the debit before it."""
    level, most, latest = {1: 1}, 1, [0, 0]
    for n, line in enumerate(text.split(b"\n")):
        if b'"event":"' not in line:
            continue
        if b'"event":"call"' in line:
            e = json.loads(line)
            here = level[e["activation"]]
            if e["committed_prefix_after"] > e["committed_prefix_before"]:
                opens = (e["definition"], e["occurrence"]) not in tails
                if opens and here == limit:
                    return most, n, latest
                level[len(level) + 1] = here + opens
                most = max(most, here + opens)
        latest = json.loads(line)["event_debit"] if limit else latest
    return most, None, None


def expected(text, tails, D):
    most, n, latest = levels(text, tails, D)
    if n is None:
        return text, most, "whole"
    lines = text.split(b"\n")
    paid = json.loads(lines[n])
    stop = X.stop_record(paid, latest, "stack guard")
    before = b"\n".join(lines[:n]) + b"\n"
    cuts = b"".join(X.encode(X.subject_cut(s, json.loads(stop))) for s in X.open_subjects(before))
    linked = paid["observer"] == "linked-exact"
    asked = paid["start_context"]["selection"]
    seen = next((e for e in map(json.loads, lines[:n]) if e.get("kind") == "private-event" and [e["definition"], e["occurrence"], e["visit"]] == asked), None) if linked else None
    p = dict(later_readable_state={}, public_actions=[], stop=dict(cause="stack guard"))
    if linked:
        p.update(available=(seen or paid)["settled" if seen else "balances_before"], selected_debit=seen["event_debit"] if seen else [0, 0])
    return before + stop + cuts + X.encode(dict(batch=paid["batch"], kind="public-projection", observer=paid["observer"], private_projection_accesses=[], projection=p, start=paid["start"])), D, "stopped, %d subjects cut" % cuts.count(b"\n")


# Every record of these names all open calls or subjects, so at the computed limit a stream has gigabytes. They get a limit by hand.
GIVEN = {"subject-1": 150, "subject-5": 150, "waits-60": 90}


def one(name):
    at, defs = time.time(), made.FAMILIES[name]
    program = lambda n: made.start(defs, n, name)
    small = {n: levels(rig.reference(rig.raw(program(n)[0]))[1], program(n)[1])[0] for n in (6, 12)}
    slope, base = (small[12] - small[6]) / 6, small[6]
    rows, wrong = [], []
    images = {}
    try:
        for mode in rig.MODES:
            data = rig.raw(program(6)[0])
            u, meta = rig.whole(data, mode)
            if name in GIVEN:
                u, more = rig.units(data, mode, GIVEN[name], max(meta["frames"].values()) if mode == "development" else 0)
                meta = dict(meta, stack=dict(meta["stack"], D=GIVEN[name]), T=more["T"], B=rig.AB.stack_bound(meta["frames"], meta["calls"], GIVEN[name]))
            images[mode] = rig.link(u), meta
        D, B = images["production"][1]["stack"]["D"], images["production"][1]["B"]
        same = images["development"][1]["stack"]["D"] == D
        if not same:
            wrong.append("the two modes have different limits")
        n0 = 6 + round((D - base) / slope)
        for frames in (D - 1, D, D + 1):
            start, tails = program(n0 + frames - D)
            data = rig.raw(start)
            for observer in rig.OBSERVERS:
                code, text, err = rig.reference(data, observer, timeout=300)
                want, most, how = expected(text, tails, D)
                real = levels(text, tails)[0]
                if code or real != frames:
                    wrong.append("not the wanted number of frames: %d for %d" % (real, frames)); continue
                for mode in rig.MODES if observer == "ordinary" or frames == D + 1 else ("production",):
                    code, got, err, live = rig.run(images[mode][0], data, observer, timeout=300, stack=2 << 20)
                    ok = (code, got, err) == (0, want, "") and rig.account(live) and how.startswith("stopped" if frames > D else "whole")
                    rows.append((frames - D, how))
                    if not ok:
                        wrong.append((frames - D, observer, mode, code, err[:90], got == want, rig.account(live)))
    finally:
        for exe, _ in images.values():
            exe.unlink()
    meta = images["production"][1]
    return "%-12s%s frames %-46s D %4d  B %7d  T %6d  %2d runs %s  %4.0f s" % (name, " given" if name in GIVEN else "      ", sorted(meta["frames"].values()), D, B, meta["T"], len(rows), "right" if not wrong else "WRONG %s" % wrong[:3], time.time() - at), len(rows), bool(wrong)


if __name__ == "__main__":
    names = sys.argv[2:] or list(made.FAMILIES)
    runs = bad = 0
    with ProcessPoolExecutor(int(sys.argv[1])) as pool:
        for text, n, w in pool.map(one, names):
            print(text, flush=True); runs += n; bad += w
    print(len(names), "programs,", runs, "runs,", bad, "programs with a fault")
