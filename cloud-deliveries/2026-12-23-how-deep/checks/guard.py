"""Does a run end cleanly at the limit of open calls, wherever the call stands?      python3 -B guard.py FROM COUNT [PLANT]

A drawn program (gen.py of claude/cloud-2026-12-23-compiled-rules-compared, in the folder LOOM_GEN) and the families of programs.py run in the evaluator.
From its record this file counts the levels by itself: a call opens a frame, but a call of the own definition in last place keeps it. So the first
call that finds K frames open is known before an image runs. Then images are built with the limits K = 1, 2 .. (their tables are sized for K, so a table that is one
too small shows too). Each must print the evaluator's lines up to that call, then the call's line of a stop with the words `stack guard`, nothing
paid, then one line for each open subject, then the projection of a stop. Its account of blocks and owners must close. At the program's own level and above, the
whole record must be the evaluator's. Two more starts have a grant that ends just before that call (the evaluator refuses it: whole records equal) and one unit later
(the image stops there). PLANT: a fault in the image, to be seen."""
import collections, json, os, random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import lab, programs
sys.path.insert(0, os.environ["LOOM_GEN"])
import gen
GRANT = 20000  # of each kind: enough for most, and no record gets long
RUNTIME, ANALYSIS, RULES, RECORDS = "m1_runtime.c", "a1_analysis.h", "a1_rules.h", "m1_records.c"
PLANTS = {
    "one level later": [(RUNTIME, "f->level==A1_DEPTH", "f->level==A1_DEPTH+1")],
    "one level sooner": [(RUNTIME, "f->level==A1_DEPTH", "f->level==A1_DEPTH-1")],
    "a self tail call counts": [(RUNTIME, "    f->bound=r->prefix;\n    return true;", "    f->bound=r->prefix; ++f->level;\n    return true;")],
    "other words": [(RUNTIME, "if (deep) e.cause=stack_guard;", "(void)stack_guard;")],
    "the stop pays": [(RUNTIME, "if (deep) { e.state=HOST; r->controlled=true; } else", "if (deep) { e.state=HOST; r->controlled=true; ++r->spent.w; } else")],
    "the cleanup leaves a cell": [("program.c", None, None)],
    "the cuts are left out": [(RUNTIME, "a1_cut(r,f,send);", "{}")],
    "before the price is known": [(RUNTIME, "        if (!a1_at_least(r->o->work,r->spent.w+1)) {", "        if (!(s->op==CALL && !tail && f->level==A1_DEPTH) && !a1_at_least(r->o->work,r->spent.w+1)) {")],
    "a release doesn't tell the search": [(RUNTIME, "if (c->index<r->low) r->low=c->index;", "")],
    "the way down ends one frame early": [(RECORDS, "        if (frame==f) break;", "        if (frame==f || frame->inner==f) break;")],
    "the way down has the wrong call": [(RECORDS, "frame->inner->call)", "f->call)")],
}


def last_places(program):
    """{(definition, site)}: the calls of the own definition whose value is the definition's."""
    found = set()
    for name, d in program["definitions"].items():
        waiting = [d["root"]] if "root" in d else [r["body"] for r in d["rules"]]
        while waiting:
            i = waiting.pop(); s = d["sites"][i]
            if s[0] == "let":
                waiting.append(s[2])
            elif s[0] == "case_of":
                waiting += [b for _, b in s[3]] + ([s[4]] if len(s) > 4 and s[4] is not None else [])
            elif s[0] == "call" and s[1] == name:
                found.add((name, i))
    return found


def levels(d, out):
    """For each call that opens a frame or asks to: (its line, the frames open before it, the open subjects then, the work left, paid?), and the greatest level."""
    last, level, rows, most, open_ = last_places(d["program"]), {1: 1}, [], 1, 0
    for n, line in enumerate(out.splitlines()):
        if b'"transition":"analysis-enter"' in line:
            open_ += 1
        elif b'"transition":"analysis-select"' in line:
            open_ -= 1
        if b'"event":"call"' not in line:
            continue
        e = json.loads(line)
        if e.get("kind") != "private-event":
            continue
        paid = e["committed_prefix_after"] == e["committed_prefix_before"] + 1
        jump = (e["definition"], e["occurrence"]) in last
        here = level[e["activation"]]
        if not jump:
            rows.append((n, here, open_, e["balances_before"][0], paid))
        if paid:
            level[len(level) + 1] = here + (not jump)
            most = max(most, here + (not jump))
    return rows, most


def judge(whole, rows, k, got, asked):
    """None, or what is wrong. `whole`: the evaluator's lines."""
    if not lab.closed(got["live"]):
        return f"the account doesn't close: {got['live']}"
    lines = got["out"].splitlines()
    at = next((x for x in rows if x[1] == k and x[4]), None)
    if at is None:
        return None if (got["exit"], lines) == (0, whole) else f"the record differs, exit {got['exit']} {got['err'][:80]}"
    n, _, subjects, left, _ = at
    if got["exit"] != 0 or got["err"]:
        return f"exit {got['exit']} {got['err'][:80]}"
    if lines[:n] != whole[:n]:
        return "the lines before the call differ"
    if len(lines) != n + 2 + subjects:
        return f"{len(lines)} lines for {n} before the call and {subjects} open subjects"
    e, paid = json.loads(lines[n]), json.loads(whole[n])
    same = ("activation", "definition", "occurrence", "site", "visit", "balances_before", "committed_prefix_before", "source", "start_context", "requested", "request_prefix", "initial")
    if any(e.get(x) != paid.get(x) for x in same):
        return "another call"
    want = dict(event="call", event_debit=[0, 0], outstanding=[0, 0], attempted_debit=None, debit_attempted=False, settled=paid["balances_before"], committed_prefix_after=paid["committed_prefix_before"])
    bad = {x: e.get(x) for x in want if x in e and e[x] != want[x]}
    if bad or e["terminal"] != dict(stop=dict(e["terminal"]["stop"], cause="stack guard")) or e["terminal"]["stop"]["outstanding_at_stop"] != [1, 0]:
        return f"the line of the stop: {bad} {str(e['terminal'])[:150]} {e['outstanding']}"
    for line in lines[n + 1:-1]:
        c = json.loads(line)
        if (c.get("transition"), c["stop"]["cause"], c["available"], c["committed_prefix"]) != ("analysis-subject-cut", "stack guard", e["settled"], e["committed_prefix_after"]):
            return "the line of a cut"
    p = json.loads(lines[-1])["projection"]
    if "available" in p:  # what is left at the selected event, or, if the run didn't get there, at its end
        f, i, v = asked
        reached = next((x for x in map(json.loads, whole[:n]) if x.get("event") and (x["definition"], x["occurrence"], x["visit"]) == (f, i, int(v)) and x["committed_prefix_after"] > x["committed_prefix_before"]), None)
        if p["available"] != (reached or e)["settled"]:
            return f"the projection has {p['available']} left"
    if p["stop"] != dict(cause="stack guard") or "result" in p:
        return "the projection"
    return None


def one(job):
    kind, seed, plant = job
    if kind == "drawn":
        d = gen.start(seed)
        d = d if isinstance(d, dict) else json.loads(d)
    else:
        d = getattr(programs, kind)(seed)
    d["context"]["schedule"] = "no-external-interruption"
    d["grant"] = dict(W=GRANT, C=GRANT)
    r, counts, first = random.Random(seed), collections.Counter(), None
    try:
        ref = lab.reference(d, timeout=20)
        if ref["exit"] != 0:
            return collections.Counter({"evaluator refuses": 1}), None
        rows, most = levels(d, ref["out"])
        asked = sorted({k for _, k, *_ in rows})
        limits = asked if len(asked) < 6 else sorted(r.sample(asked[:-1], 4) + asked[-1:])
        for k in ([*limits, most + 1] if not plant else sorted({*limits[len(limits) // 2:][:1], most + 1})):
            starts = [("whole", d)]
            at = next((x for x in rows if x[1] == k and x[4]), None)
            if at:
                used = GRANT - at[3]
                starts += [("no work left", dict(d, grant=dict(W=used, C=GRANT))), ("one unit left", dict(d, grant=dict(W=used + 1, C=GRANT)))]
            for what, s in starts:
                observer, mode = r.choice(lab.OBSERVERS), r.choice(lab.MODES)
                data = lab.raw(s)
                full = lab.reference(data, observer, timeout=20)
                if full["exit"] != 0:
                    counts["evaluator refuses"] += 1; continue
                edits = PLANTS[plant] if plant else ()
                if plant == "the cleanup leaves a cell":
                    text = lab.a1_bundle.bundle(data, mode, None, 1 if mode == "development" else 0, depth=k)[0]["program.c"].decode()
                    import re
                    line = re.findall(r"definition_\d+\(run \*r,activation \*caller.*?(for\(size_t i=\d+;i-->0;\))", text, re.S)
                    f = text.find("a1_abandon(r,&f);", text.find("bool definition_1(run *r,"))
                    old = text[f:text.index("\n", text.index("for(size_t i=", f))]
                    if text.count(old) != 1:
                        old = None
                    edits = [("program.c", old, old.replace("i-->0;", "i-->1;"))] if old else ()
                got = lab.run(lab.image(data, mode, edits, depth=k), lab.a1_emit.prepare(data, observer)[1], timeout=20)
                now, _ = levels(s, full["out"])
                fault = judge(full["out"].splitlines(), now, k, got, d["selection"])
                stops = any(x[1] == k and x[4] for x in now)
                counts[(what, "stops at the guard" if stops else "ends as the evaluator") if not fault else "WRONG"] += 1
                if fault and not first:
                    first = (kind, seed, "limit", k, what, mode, observer, fault)
    except subprocess.TimeoutExpired:
        counts["out of time"] += 1
    except ValueError as why:
        counts["refused: " + str(why)[:60]] += 1
    return counts, first


if __name__ == "__main__":
    start, count = int(sys.argv[1]), int(sys.argv[2])
    plants = [p for p in PLANTS if sys.argv[3] in ("plants", p)] if len(sys.argv) > 3 else [None]
    with ProcessPoolExecutor(4) as pool:
        for plant in plants:
            jobs = [(f, n, plant) for f in ("chain", "pairs", "both", "subject", "tree", "loop") for n in ((1, 2, 4) if not plant else (4,))] + [("drawn", s, plant) for s in range(start, start + count)]
            total, first = collections.Counter(), []
            for c, f in pool.map(one, jobs, chunksize=2):
                total += c; first += [f] if f else []
            if plant:
                print(f"{plant}: {'SEEN' if total['WRONG'] else 'NOT SEEN'} in {total['WRONG']} of {sum(n for x, n in total.items() if type(x) is tuple) + total['WRONG']} runs; first: {first[0][-1][:110] if first else ''}", flush=True)
            else:
                print(len(jobs), "programs")
                for x, n in sorted(total.items(), key=str):
                    print(f"{n:6} {x if type(x) is str else ': '.join(x)}")
                for f in first[:5]:
                    print("  ", *f)
