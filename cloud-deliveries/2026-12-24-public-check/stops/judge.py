"""Runs that E4-e and E4-f speak of, given to the runner of the set (run.py) without any program: what does the page say, what does the runner say?
python3 judge.py [folder of the set]"""
import hashlib, json, lzma, os, sys
T = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "compiler/m2/editions/E4/tests"); sys.dont_write_bytecode = True; sys.path.insert(0, T)
import run
rec = {}
for l in lzma.open(T + "/records.jsonl.xz", "rt", encoding="utf-8"):
    n, o, t = json.loads(l); rec[n, o] = t.encode()
exits = {tuple(l.split("\t")[:2]): int(l.split("\t")[2]) for l in open(T + "/expected.tsv", encoding="utf-8").read().splitlines()[1:]}
def verdict(want, exit_due, code, out, err=b""):
    v, why = run.judge((exit_due, len(want), hashlib.sha256(want).hexdigest()), code, out, err)
    if (v == "incomplete" and out or why == "other bytes") and not want.startswith(out): v = "incomplete" if exit_due == 0 and run.own_stop(want, out) else "different"
    return v
def lines(b): return [json.loads(x) for x in b.splitlines()]
def own(want, i, cause, **change):
    """the record of a program that stops itself at line i, made here from E4-e and MEMBERS and not with run.stopped"""
    L = lines(want); e = L[i]; W, C = e["balances_before"]; full = next(f for f in e["fragments"] if f["phase"] == "FullHold"); pair = full["pair"]
    prev = [x for x in L[:i] if x["kind"] == "private-event"]; spent = prev[-1]["committed_pair"] if prev else [0, 0]
    place = {k: e[k] for k in ("definition", "occurrence", "site", "visit")}
    stop = dict(place, after="hold", cause=cause, committed_pair=spent, committed_prefix=e["committed_prefix_before"], outstanding_at_stop=pair, phase="HostStop", scheduled_stage="after_full_hold")
    s = {k: v for k, v in e.items()}; s.update(attempted_debit=None, committed_pair=spent, committed_prefix_after=e["committed_prefix_before"], debit_attempted=False, deficits=[0, 0], event_debit=[0, 0], holds_consumed=[], holds_released=[pair],
        latest_debit=prev[-1]["latest_debit"] if prev else [0, 0], phase="HostStop", settled=[W, C], terminal={"stop": stop},
        fragments=e["fragments"][:e["fragments"].index(full) + 1] + [{"phase": "HostStop", "after": "hold", "cause": cause, "outstanding": pair}, {"phase": "Release", "pair": pair}])
    if "primitive" in s: s["primitive"] = {"position_check": "unreached", "result_source": "unreached", "route": change.get("route", "unreached")}
    open_ = []
    for x in L[:i]:
        if x.get("transition") == "analysis-enter": open_.append(x)
        if x.get("transition") == "analysis-select": open_.pop()
    cuts = [dict(x, transition="analysis-subject-cut", available=[W, C], committed_prefix=e["committed_prefix_before"], stop=stop) for x in open_[::-1]]
    proj = {"later_readable_state": {}, "public_actions": [], "stop": {"cause": cause}}
    if e["observer"] == "linked-exact":
        hit = [x for x in prev if [x["definition"], x["occurrence"], x["visit"]] == e["start_context"]["selection"]]
        proj.update(selected_debit=hit[0]["event_debit"] if hit else [0, 0], available=hit[0]["settled"] if hit else [W, C])
    tail = {"batch": e["batch"], "kind": "public-projection", "observer": e["observer"], "private_projection_accesses": [], "projection": proj, "start": e["start"]}
    return b"".join(x + b"\n" for x in want.split(b"\n")[:i]), "".join(run.dump(x) + "\n" for x in [s, *cuts, tail]).encode()
def find(f):
    for (n, o), t in rec.items():
        if exits[n, o]: continue
        for i, x in enumerate(lines(t)):
            if x["kind"] == "private-event" and f(x): return t, i, n
    raise SystemExit("no such event in the set")
paid = lambda ev: lambda x: x["event"] == ev and x["phase"] == "Commit" and "stop" not in x["terminal"]
stopped_at = lambda after: lambda x: x["phase"] in ("HostStop", "Commit") and x["terminal"].get("stop", {}).get("after") == after
rows, bad = [], 0
def case(what, page, got):
    global bad
    lenient = page == "different" and got == "incomplete"; ok = got == page; bad += got == "match" and page != "match" or page == "incomplete" and got == "different"
    print("%-9s %-11s %-11s %s" % ("agrees" if ok else "claims less" if lenient else "DIFFERS", page, got, what))
for ev in ("call", "add", "mul", "divmod", "shl", "tuple", "get", "local", "literal", "entry", "compare", "length", "case"):
    t, i, n = find(paid(ev)); a, z = own(t, i, "memory guard")
    case(f"memory guard at a paid {ev}, exit 3", "incomplete", verdict(t, 0, 3, a + z)); case(f"the same with exit 0", "incomplete", verdict(t, 0, 0, a + z))
    a, z = own(t, i, "stack guard"); case(f"stack guard at a paid {ev}", "incomplete" if ev == "call" else "different", verdict(t, 0, 3, a + z))
t, i, n = find(paid("add")); a, z = own(t, i, "memory guard", route="natural-add"); case("memory guard at an add that keeps its route", "different", verdict(t, 0, 3, a + z))
a, z = own(t, i, "memory guard"); case("memory guard, line cut in the middle", "incomplete", verdict(t, 0, 3, a + z[:900])); case("memory guard, a cut line, exit 0", "incomplete", verdict(t, 0, 0, a + z[:900])); case("memory guard, one byte of the cut line wrong", "different", verdict(t, 0, 3, a + z[:899] + b"#"))
case("memory guard, exit 2 and no word", "incomplete", verdict(t, 0, 2, a + z)); case("a line cut where both records still agree", "incomplete", verdict(t, 0, 3, a + z[:20]))
for after, page in (("before-quote", "different"), ("hold", "different"), ("commit", "incomplete")):
    try:
        t, i, n = find(stopped_at(after))
        if after == "before-quote": print("          a stop before the quote has no FullHold to copy: NOT RUN"); continue
        a, z = own(t, i, "memory guard"); case(f"memory guard where the start orders a stop at {after}", page, verdict(t, 0, 3, a + z))
    except SystemExit as e: print("none:", after)
t, i, n = find(paid("mul"))
case("whole right record, exit 0", "match", verdict(t, 0, 0, t)); case("whole right record, exit 1", "incomplete", verdict(t, 0, 1, t)); case("whole right record, exit 2, refused: on standard error", "different", verdict(t, 0, 2, t, b"refused: x\n"))
case("a beginning, exit 0", "different", verdict(t, 0, 0, t[:500])); case("a beginning, no end in time", "incomplete", verdict(t, 0, None, t[:500])); case("nothing, exit 0", "different", verdict(t, 0, 0, b"")); case("nothing, exit 2, refused:", "different", verdict(t, 0, 2, b"", b"x\nrefused: x")); case("nothing, exit 2, Out_of_memory", "incomplete", verdict(t, 0, 2, b"", b"Fatal error: exception Out_of_memory"))
case("refusal due: exit 2 and the line", "match", verdict(b"", 2, 2, b"", b"program: x")); case("refusal due: exit 2 without it", "incomplete", verdict(b"", 2, 2, b"", b"")); case("refusal due: exit 1 with the line", "incomplete", verdict(b"", 2, 1, b"", b"refused: x")); case("refusal due: output, exit 3", "different", verdict(b"", 2, 3, b"x")); case("refusal due: exit 0", "different", verdict(b"", 2, 0, b""))
print("wrong verdicts:", bad); sys.exit(bool(bad))
