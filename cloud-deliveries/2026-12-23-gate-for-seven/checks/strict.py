"""Is the repaired comparer as strict for the older profiles as the one before?   TREE=.. EV=.. OLD=.. python3 -B strict.py PART OF PROFILE..
Right streams with one to three planted changes, the same on both sides: a line lost, doubled, moved or taken from elsewhere, a member changed or lost.
OLD is a tree with the comparer of main. For each changed stream both say their reason. Also: the hold stop that the evaluator writes is a guard's stop with another cause."""
import collections, importlib.util, json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import derive, feed
spec = importlib.util.spec_from_file_location("old_compare", Path(os.environ["OLD"]) / "compiler/m2/development/stream_compare.py")
O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
for n in ("stop_record", "envelopes", "subject_cut", "DEPTH", "E3_PROFILES"): setattr(O, n, getattr(feed.S, n))


def said(module, start, observer, lines):
    end = module.Ending(start, observer)
    try:
        return next(filter(None, map(end.take, lines)), None) or (None if end.complete else "no end")
    except Exception as error:  # `execute` turns it into an incomplete run
        return "raises " + type(error).__name__


def places(value, path=()):
    if type(value) is dict:
        for k, v in value.items():
            if k != "start_context": yield from places(v, (*path, k))
    elif type(value) is list and value:
        for k, v in enumerate(value): yield from places(v, (*path, k))
    else: yield path, value


def change(r, lines):
    lines = list(lines); k = r.randrange(len(lines)); how = r.choice(("lose", "double", "move", "swap", "member", "member", "member", "gone"))
    if how == "lose": del lines[k]
    elif how == "double": lines.insert(k, lines[k])
    elif how == "move": lines.insert(r.randrange(len(lines)), lines.pop(k))
    elif how == "swap": j = r.randrange(len(lines)); lines[k], lines[j] = lines[j], lines[k]
    else:
        item = json.loads(lines[k]); path, old = r.choice(list(places(item))); at = item
        for step in path[:-1]: at = at[step]
        if how == "gone": del at[path[-1]]
        else: at[path[-1]] = old + r.choice((1, 2, -1)) if type(old) is int else not old if type(old) is bool else r.choice(("x", "matched", "unreached", "hold", "commit", "let-extension", None, 0, "formed"))
        lines[k] = feed.a1_emit.encode(item)
    return how, lines


def look(raw):
    count, bad = collections.Counter(), []
    r = random.Random(raw)
    for o in feed.OBSERVERS[:1 + (len(raw) % 2)]:
        code, out, _ = feed.evaluated(raw, o, 5)
        if code or not out or len(out) > 400_000: continue
        start, right = json.loads(raw, parse_int=str), out.splitlines(keepends=True)
        known = said(O, start, o, right) is None
        for n in range(24):
            lines = right; hows = []
            for _ in range(r.choice((1, 1, 2, 3))):
                if lines: how, lines = change(r, lines); hows.append(how)
            if lines == right: continue
            a, b = said(O, start, o, lines), said(feed.S, start, o, lines)
            key = ("a stream that the old one took" if known else "a right stream that the old one refused", "both take" if a is b is None else "both refuse, same words" if a == b else
                   "both refuse, other words" if a and b else "ONLY THE OLD REFUSES" if a else "only the new refuses")
            count[key] += 1
            if a and not b and known: bad.append((start["start"], o, hows, a))
        # the stops
        paid = {}
        last = [0, 0]
        for x in right:
            e = json.loads(x)
            if e["kind"] == "private-event" and "stop" not in e["terminal"]: paid[e["definition"], e["occurrence"], e["visit"]] = e, last; last = e["latest_debit"]
        d = json.loads(raw)
        if o == "ordinary" and paid and d["context"]["descriptors"]["profile"] in feed.S.E3_PROFILES and d["context"]["schedule"] == "no-external-interruption" and len(right) < 60:
            for key in r.sample(list(paid), min(3, len(paid))):
                e, before = paid[key]
                if e["event"] == "entry": continue
                schedule = dict(selection=list(key), after="hold", cause="timer")
                c, held, _ = feed.evaluated(feed.a1_emit.written(dict(d, context=dict(d["context"], schedule=schedule))), o, 5)
                e = dict(e, start_context=dict(e["start_context"], schedule=schedule))  # the one member that names the schedule and not the stop
                want = feed.a1_compare.stop_record(e, before, "timer")
                same = c == 0 and want in held
                if e["event"] in ("add", "sub") and not same:  # a schedule's stop names the route, a guard's doesn't (a1_records.c says so)
                    w = json.loads(want); w["primitive"]["route"] = "natural-" + e["event"]
                    same = feed.a1_emit.encode(w) in held
                count["a stop under the hold as the comparer makes it, for " + e["event"], "equal" if same else "DIFFERENT"] += 1
                if not same: bad.append((d["start"], key, "stop"))
    return count, bad


if __name__ == "__main__":
    part, of = map(int, sys.argv[1:3])
    jobs = [r for r in sorted(feed.starts_of(feed.TREE, set(sys.argv[3:]))) if len(r) < 5000][part::of]
    total, bad = collections.Counter(), []
    with ProcessPoolExecutor(2) as ex:
        for c, b in ex.map(look, jobs, chunksize=4): total += c; bad += b
    print(" ".join(sys.argv[3:]), len(jobs), "starts")
    for k, n in sorted(total.items()): print(f"{n:7} {k[0]}: {k[1]}")
    print("bad:", len(bad), bad[:6])
