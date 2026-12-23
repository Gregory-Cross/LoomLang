"""The scheduled stops of E3 (EDITION.md E3-e) against the reference evaluator's streams. python -B e3_stops.py NEW_FOLDER

Hold the shared build and run slots and the memory cap. For each start in e3_stops.json, a frozen one,
one of a1_case.json (`case/NAME`), a1_analysis.json (`analysis/NAME`) or a1_jumps.json (`jumps/NAME`), or one written there (`own/NAME`), every visit
that its run reaches is stopped at each of
the three boundaries: before the quote, under the full hold and after the commit. So is one visit that is never reached. e3_stops.json has, for
each start and observer, the number of these runs and one SHA-256 over their lines "SITE VISIT BOUNDARY DIGEST", where DIGEST is that of the
evaluator's whole stream. The schedule belongs to the offer, so one image serves all runs of a start.
Only a paid event has boundaries. An analysis has none of its own (EDITION.md line 120): a stop in its subject is a stop of an event there, and one cut
for each open subject follows it. The call of a jump is a paid event too. Its commit comes after the checks of all moves and before the first move.
A start with `only` has just the stops that are listed: its 64th call is one that an image refuses at its depth limit. The stop before the quote or
under the hold comes first. After the hold, where the evaluator would commit, the limit ends the run and no schedule is asked.
Then come the stops of byte-cases.json, whose stop and projection the edition gives, except the three that need a rule.
The live record must show what the paid events made, and no more: a stop under the hold leaves no block of a Stage behind.
The twins are images whose runtime has an edited text."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_analysis
import a1_emit
import a1_form
import a1_jumps
import a1_offer
import a1_order

E3 = HERE.parent / "editions/E3"
WANT = json.loads((HERE / "e3_stops.json").read_bytes())
BOUNDARIES, OBSERVERS = ("before-quote", "hold", "commit"), ("ordinary", "linked-exact")
RUNTIME, ORDER = "m1_runtime.c", "a1_order.h"
HOLD = "    if (STOPPED(e)) return true;\n"
FULL = ("        if (record.failed) {\n#ifdef LOOM_A2\n", "        if (e.state==AFTER) record.failed=true;\n        if (record.failed) {\n#ifdef LOOM_A2\n")
# name, edits, start, target, boundary, exit, stderr, what must be seen: another stream, the stream with other counts, or the memory guard's stop
CUT = "    if (a1_transport(r,send) && e.state!=PAID) a1_cut(r,f,send);"
ENDED = "    return !r->fault && !r->resource && !r->transport_stop && e.state==PAID;\n}\nbool a1_step"
OTHER, COUNTS, GUARD = "another stream", "other counts", "the memory guard's stop"
TWINS = [
    ("the hold is not a boundary", [(RUNTIME, "bool here=!e->before && HOLDS(r,e->i);", "bool here=false;")], "gaps/Gap46.json", ("d", "n0", 1), "hold", 0, "", OTHER),
    ("the commit is not a boundary", [(RUNTIME, 'due(r,i,"commit")', "false")], "gaps/Gap46.json", ("d", "n0", 1), "commit", 0, "", OTHER),
    ("the boundary is not asked for", [(RUNTIME, "!strcmp(o->stop_after,after) && ", "((void)after,true) && ")], "gaps/Gap46.json", ("d", "n0", 1), "commit", 0, "", OTHER),
    ("the visit is not asked for", [(RUNTIME, "&& clamped(o->stop_visit)==r->im->visits[i];\n}\n#define", ";\n}\n#define")], "gaps/Gap46.json", ("d", "n0", 2), "hold", 0, "", OTHER),
    ("the cause is the tool's own", [(RUNTIME, "e.state=AFTER; e.cause=r->o->stop_cause;", "e.state=AFTER;")], "gaps/Gap46.json", ("d", "n0", 1), "commit", 0, "", OTHER),
    ("the held stop is counted as the memory guard's", [(RUNTIME, "if (here) { r->controlled=true; return true; }", "if (here) return true;")],
     "gaps/Gap46.json", ("d", "n0", 1), "hold", 3, a1_form.GUARD, None),
    ("a tuple is made after its stop", [(RUNTIME, HOLD + "    block *b=e->box=allocate_block(n);", "    block *b=e->box=allocate_block(n);")],
     "gaps/Gap46.json", ("d", "n0", 1), "hold", 0, "", COUNTS),
    ("a case is made after its stop", [(RUNTIME, HOLD + "    block *b=e->box=allocate_block(n);", "    block *b=e->box=allocate_block(n);")],
     "@case", None, "hold", 0, "", COUNTS),
    ("a length is made after its stop", [(RUNTIME, HOLD + "    block *b=e->box=allocate_block(0);", "    block *b=e->box=allocate_block(0);")],
     "@length", None, "hold", 0, "", COUNTS),
    ("a sum is made after its stop", [(RUNTIME, HOLD + "    /* The full hold", "    /* The full hold")], "@add", None, "hold", 0, "", COUNTS),
    ("an order is made after its stop", [(ORDER, HOLD, "")], "@compare", None, "hold", 0, "", COUNTS),
    ("a held sum doesn't name its route", [("m1_records.c", "if (A1_ARITHMETIC(e) && e->state==HOST", "if (false && e->state==HOST")], "prices/add22-F.json", ("d", "n0", 1), "hold", 0, "", OTHER),
    ("a held sum of a wrong kind names a route", [("m1_records.c", "if (A1_ARITHMETIC(e) && e->state==HOST", "if (e->state==HOST")], "prices/addEdge3-F.json", ("d", "n0", 1), "hold", 0, "", OTHER),
    # A stop in a subject. In the first two the callee stops while its caller's subject is open, too.
    ("a held stop leaves the open subjects without a cut", [(RUNTIME, CUT, CUT.replace("e.state!=PAID", "e.state!=PAID && e.state!=HOST"))], "own/subject-of-a-loop", ("f", "a", 2), "hold", 0, "", OTHER),
    ("a stop after the commit of a jump leaves the open subjects without a cut", [(RUNTIME, CUT, CUT.replace("e.state!=PAID", "e.state!=PAID && e.state!=AFTER"))], "own/subject-of-a-loop", ("f", "j", 1), "commit", 0, "", OTHER),
    ("the jump goes on after its stop", [(RUNTIME, ENDED, ENDED.replace("e.state==PAID;", "(e.state==PAID || (tail && e.state==AFTER));"))], "own/subject-of-a-loop", ("f", "j", 1), "commit", 0, "", OTHER),
    # The depth limit had already named its cause when the schedule asked for its stop.
    ("a held stop at a refused call has the depth limit's cause", [(RUNTIME, "if (here) e->cause=", "if (here && e->cause==memory_guard) e->cause=")], "own/deep", ("d", "c", 64), "hold", 0, "", OTHER),
    ("the same under 64 open subjects", [(RUNTIME, "if (here) e->cause=", "if (here && e->cause==memory_guard) e->cause=")], "own/deep-subjects", ("d", "c", 64), "hold", 0, "", OTHER),
    # No room for the paid record: the event did not commit, and the ready line names the tool's own cause.
    ("no storage for a paid record with its stop", [(RUNTIME, *FULL)], "gaps/Gap46.json", ("d", "n0", 1), "commit", 3, a1_form.GUARD, GUARD),
    ("the same, with the schedule's cause", [(RUNTIME, *FULL), (RUNTIME, "#ifdef LOOM_A3\n            e.cause=memory_guard;\n#endif\n", "")],
     "gaps/Gap46.json", ("d", "n0", 1), "commit", 3, a1_form.GUARD, OTHER),
]


def stopped(start, target, boundary, cause="timer"):
    d = json.loads(json.dumps(start))
    d["context"]["schedule"] = dict(selection=list(target), after=boundary, cause=cause)
    return d


def events(text):
    return [r for r in map(json.loads, text.splitlines()) if r["kind"] == "private-event"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    out = parser.parse_args().folder
    out.mkdir()
    began = time.perf_counter()
    build = a1_offer.workshop(out)[0]
    own = {"case/" + r["name"]: r["start"] for r in json.loads((HERE / "a1_case.json").read_bytes())["own"]}
    own.update({"analysis/" + r["name"]: r["start"] for r in a1_analysis.TABLE["own"]})
    own.update({"jumps/" + n: s for n, s in a1_jumps.STARTS.items()})
    own.update({n: r["start"] for n, r in WANT.items() if "start" in r})
    starts = {n: own[n] if n in own else json.loads((E3 / n).read_bytes()) for n in WANT}
    cases = [c for c in json.loads((E3 / "byte-cases.json").read_bytes())["interruptions"] if c["offer"]["context"]["descriptors"]["profile"] == "a3a-pair"]
    first = {}  # the first frozen start with a paid event of one kind
    for n, s in starts.items():
        for d in s["program"]["definitions"].values():
            for item in d["sites"].values():
                first.setdefault("@" + (item[1] if item[0] == "prim" else item[0]), []).append(n)
    plans = {("", n, mode): (s, []) for n, s in starts.items() for mode in ("development", "production")}
    plans.update({("case", str(i), "production"): (c["offer"], []) for i, c in enumerate(cases)})
    runs = 0

    def serve(program, start, observer):
        return a1_offer.child(program, a1_emit.prepare(a1_offer.raw(start), observer)[1])

    def account(start, got):
        """What differs between the live record and the counts that the stream gives."""
        want = a1_order.counts(start, list(map(json.loads, got[1].splitlines())))
        return {k: [v, got[3].get(k)] for k, v in want.items() if got[3].get(k) != v}

    report = []
    with ThreadPoolExecutor(3) as pool:
        made = dict(zip(plans, pool.map(lambda p: build(" ".join(p[0]), p[1][0], p[0][2], p[1][1]), plans.items())))
        jobs, whole = [], {}
        for (kind, n, mode), program in made.items():
            if not kind:
                jobs += [(n, mode, o, tuple(t), b) for t, b, o, _ in WANT[n].get("only", [])]
                for observer in OBSERVERS if "only" not in WANT[n] else ():
                    whole[n, mode, observer] = serve(program, starts[n], observer)
                    reached = [(r["definition"], r["occurrence"], r["visit"]) for r in events(whole[n, mode, observer][1])]
                    reached.append((*reached[-1][:2], reached[-1][2] + 1))
                    jobs += [(n, mode, observer, t, b) for t in reached for b in BOUNDARIES]

        def stop(job):
            n, mode, observer, target, boundary = job
            start = stopped(starts[n], target, boundary)
            got = serve(made["", n, mode], start, observer)
            differ = account(start, got)
            if got[0] or got[2]:
                differ["exit"] = [got[0], got[2][-200:]]
            return "%s.%s %d %s %s\n" % (*target, boundary, hashlib.sha256(got[1].encode("utf-8")).hexdigest()), differ, got
        done = dict(zip(jobs, pool.map(stop, jobs)))
        runs += len(jobs)
        for n, mode, observer in whole:
            mine = [(j, r) for j, r in done.items() if j[:3] == (n, mode, observer)]
            digest = [len(mine), hashlib.sha256("".join(r[0] for _, r in mine).encode()).hexdigest()]
            differ = {" ".join(map(str, (*j[3], j[4]))): r[1] for j, r in mine if r[1]}
            if digest != WANT[n][observer]:
                differ["streams"] = [WANT[n][observer], digest]
            report.append(dict(case="%s, %s, %s" % (n, mode, observer), differ=differ))
        only = {(n, tuple(t), b, o): digest for n, r in WANT.items() for t, b, o, digest in r.get("only", [])}
        for (n, mode, observer, target, boundary), (line, differ, got) in done.items():
            if (n, target, boundary, observer) in only:
                digest, end = only[n, target, boundary, observer], json.loads(got[1].splitlines()[-1])["projection"]
                if digest is None and end.get("stop") != dict(cause="stack guard"):
                    differ["stop"] = end
                if digest and line.split()[-1] != digest:
                    differ["stream"] = got[1][-300:]
                report.append(dict(case="%s, %s, %s, %s.%s %d, %s" % (n, mode, observer, *target, boundary), differ=differ))

        for i, c in enumerate(cases):
            code, text, err, _ = got = serve(made["case", str(i), "production"], c["offer"], c["observer"])
            differ = account(c["offer"], got)
            last = events(text)[-1:] or [dict(terminal={}, holds_released=None)]
            seen = [code, err, text.splitlines(keepends=True)[-1:], last[0]["terminal"].get("stop"), sorted(last[0]["terminal"]), last[0]["holds_released"]]
            want = [0, "", [c["expected_projection_line"]], c["terminal_stop"], c["terminal_keys"], c["full_hold_released"]]
            if seen != want:
                differ["case"] = [want, seen]
            report.append(dict(case="byte-cases " + c["offer"]["start"], differ=differ))
        runs += len(cases)

        def twin(row):
            name, edits, n, target, boundary, code, err, seen = row
            if n[0] == "@":  # the first start in which such a site is paid
                n, target = next((m, j[3]) for m in first[n] for j, r in done.items() if j[:3] == (m, "development", "ordinary") and j[4] == "commit"
                                 for e in events(r[2][1])[-1:] if e["event"] == row[2][1:] and "commit" in e["terminal"] and "interned" in e["fragments"][-1]["publication"])
            good = done[n, "development", "ordinary", target, boundary][2][1]
            start = stopped(starts[n], target, boundary)
            got = serve(build("twin " + name, starts[n], "development", edits), start, "ordinary")
            differ = {}
            if (got[0], got[2]) != (code, err):
                differ["exit"] = [code, got[0], got[2][-200:]]
            if seen == GUARD:
                at = len(events(good)) - 1
                healthy = a1_order.Passed(whole[n, "development", "ordinary"][1].encode("utf-8"))
                want = a1_form.stopped(healthy, at).decode("utf-8")
                want = want.replace('"schedule":"no-external-interruption"', '"schedule":' + json.dumps(start["context"]["schedule"], sort_keys=True, separators=(",", ":")))
                if got[1] != want:
                    differ["the ready line"] = [want[-400:], got[1][-400:]]
            elif (got[1] == good) == (seen == OTHER):
                differ["stream"] = "the same" if seen == OTHER else got[1][-300:]
            if seen == COUNTS and not account(start, got):
                differ["counts"] = "right"
            return dict(case="twin " + name, differ=differ)
        report += pool.map(twin, TWINS)
    failed = [r["case"] for r in report if r["differ"]]
    summary = dict(seconds=round(time.perf_counter() - began, 1), images=len(plans) + len(TWINS), starts=len(starts), runs=runs, twins=len(TWINS), failed=failed)
    (out / "report.json").write_text(json.dumps(dict(summary, rows=report), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for r in report:
        if r["differ"]:
            print("BAD", json.dumps(r, ensure_ascii=False)[:900])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
