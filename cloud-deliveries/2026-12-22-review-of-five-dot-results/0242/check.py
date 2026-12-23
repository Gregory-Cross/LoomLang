"""Recompute 0242. Needs the reference evaluator built by hand: python3 check.py <evaluator> <delivery folder>.

1 own cases: the expected end; own evaluator = reference evaluator; every line may fail to be sent and all shares still balance.
2 page cases CASES-MATCH (b14): own evaluator = reference evaluator.
3 the 21 delivered starts and each start one unit short: own evaluator against SUMMARY.json and the RECORDS files, and against the reference.
4 planted faults: which of the three sets sees each."""
import copy, json, pathlib, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import cells, cases

EV, DELIVERY = sys.argv[1], pathlib.Path(sys.argv[2])
B14 = json.loads(pathlib.Path("/home/user/LoomLang/reference/ocaml/b14-program-starts.json").read_text())


def uses(doc, op):
    return any(s[0] == op for d in doc["program"]["definitions"].values() for s in d["sites"].values())


def reference(doc, grant):
    """The same program in the profile with rules that the reference has: b4-pair with both modes. None if it has a sum."""
    if uses(doc, "prim"):
        return None
    doc = copy.deepcopy(doc)
    doc["context"]["descriptors"]["profile"] = "b4-pair"
    doc.update(admission_mode="program-choice-roots", rule_mode="guard-free-first-match", grant=dict(W=grant[0], C=grant[1]))
    doc.pop("builtin_pool", None)
    raw = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    r = subprocess.run([EV, doc["batch"] + "/" + doc["start"], "linked-exact", "program", raw.hex()], capture_output=True, timeout=20)
    if r.returncode:
        return dict(error=r.stderr.decode()[-200:])
    lines = [json.loads(x) for x in r.stdout.splitlines()]
    if lines[0]["kind"] == "pre-entry":
        return dict(pre=lines[0]["report"]["cause"])
    events = [x for x in lines if x["kind"] == "private-event"]
    paid = [x for x in events if "commit" in x["terminal"]]
    p = lines[-1]["projection"]
    if "failure" in p:
        end = dict(failure=dict(p["failure"]["payload"], held=p["failure"]["held"]))
    else:
        end = dict(stop=p["stop"]["axis"]) if "stop" in p else dict(result=p["result"])
    kinds = Counter(x.get("transition") for x in lines if x["kind"] == "private-structure")
    last = [x for x in lines if x.get("transition") == "rule-selection"][-1:]
    return dict(end=end, paid=len(paid), attempts=len(events), sample=[p["selected_debit"], p["available"]], kinds=kinds,
                order=[x.get("transition") or "event" for x in lines[:-1]],
                last=last[0]["selection"] if last else None)


def same(own, run, ref):
    if ref is None:
        return True
    if "end" not in ref:
        return False
    kinds = Counter(k for k, _ in run.lines if k not in ("event", "projection"))
    theirs = ref["kinds"]
    order = [k for k, _ in run.lines if k != "projection"]
    return (own["end"], own["paid"], own["attempts"], own["sample"], kinds, order) == (
        ref["end"], ref["paid"], ref["attempts"], ref["sample"], theirs, ref["order"])


def expected(own, want):
    end = own["end"]
    return end == (dict(stop=want) if isinstance(want, str) else dict(result=want) if isinstance(want, int) else
                   dict(failure=dict(definition=want[0], arguments=want[1], held=[])))


def one(doc, want=None, plant=None, sends=True):
    """The faults that this start shows, as texts."""
    bad = []
    try:
        run = cells.Run(doc, plant=plant)
        own = run.run()
        if want is not None and not expected(own, want):
            bad.append("end")
        for n in range(1, len(run.lines) + 1) if sends else ():
            cut = cells.Run(doc, fail_line=n, plant=plant)
            end = cut.run()["end"]
            unmatched = cut.lines[-1][1].get("selection") == "unmatched"
            if end != dict(incomplete=True) or unmatched and cut.at_projection:
                bad.append("line %d not sent" % n)
    except (cells.Fault, KeyError) as e:
        return [str(e)], None, None
    return bad, own, run


def shorts(doc, exact):
    """All grants one unit short at a paid step, on an axis where the step asks for something."""
    run = cells.Run(doc, grant=exact)
    run.run()
    before = [0, 0]
    for e in run.events:
        for axis in 0, 1:
            if e["request"][axis]:
                g = list(exact)
                g[axis] = before[axis] + e["request"][axis] - 1
                yield axis, tuple(g)
        before = [a + b for a, b in zip(before, e["request"])]


def main():
    own_cases = [(d, w) for d, w in cases.cases()]
    for doc, want in own_cases:
        bad, own, run = one(doc, want)
        ref = reference(doc, (doc["grant"]["W"], doc["grant"]["C"]))
        print("%-20s %-52s paid %2d spent %-8s %-9s reference %s" % (doc["start"], json.dumps(own and own["end"], ensure_ascii=False)[:52],
              own["paid"], own["spent"], "ok" if not bad else bad, "agrees" if same(own, run, ref) else ref))
    page = Counter()
    failing = []
    for doc in B14:
        ref = reference(doc, (doc["grant"].get("W", 0), doc["grant"].get("C", 0))) if len(doc["grant"]) == 2 else dict(pre="grant")
        if "pre" in ref:
            page["pre-entry"] += 1
            continue
        bad, own, run = one(doc)
        page["agree" if not bad and same(own, run, ref) else "DIFFER"] += 1
        page[next(iter(own["end"]))] += 1
        if "failure" in own["end"]:
            failing.append(doc["start"])
    print("page cases", dict(page), "failing:", " ".join(sorted(failing)))

    summary = {x["id"]: x for x in json.loads((DELIVERY / "SUMMARY.json").read_text())}
    records = {}
    for f in sorted(DELIVERY.glob("RECORDS-*.jsonl")):
        for x in f.read_text().splitlines():
            x = json.loads(x)
            assert x["id"] not in records
            records[x["id"]] = x["record"]
    starts = []
    for s in json.loads((DELIVERY / "STARTS.json").read_text()):
        doc = dict(batch="D", start=s["id"], context=own_cases[0][0]["context"], pool=s["pool"], admissions=dict(h0=s["offered_label"]),
                   offered=["h0"], grant=dict(W=s["exact_grant"][0], C=s["exact_grant"][1]), declarations=[], builtin_pool=s["builtin_pool"],
                   program=s["paper_program"], selection=s["selection"])
        starts.append(doc)
    n = Counter()
    jobs = []

    def shape(v):  # the delivery's rendering of a value as this review's
        if isinstance(v, int):
            return v
        t = lambda v: str(v) if isinstance(v, int) else "⟨" + ",".join(map(t, v)) + "⟩" if isinstance(v, list) else \
            "%s.%d(%s)" % (v["choice"], v["alternative"], t(v["payload"]))
        return t(v)

    def outcome(o):
        if "failure" in o:
            return dict(failure=dict(definition=o["failure"]["payload"]["definition"],
                                     arguments=[shape(v) for v in o["failure"]["payload"]["arguments"]], held=o["failure"]["held"]))
        return dict(stop=o["stop"]["axis"]) if "stop" in o else dict(result=shape(o["result"]))

    seen = set()
    for doc in starts:
        exact = doc["grant"]["W"], doc["grant"]["C"]
        for tag, grant in [("F", exact)] + [("short", g) for _, g in shorts(doc, exact)]:
            run = cells.Run(doc, grant=grant)
            own = run.run()
            if tag == "F":
                rid, s = doc["start"] + "F", summary[doc["start"]]
                assert own["spent"] == list(exact) and s["events"] == own["paid"] and outcome(s["outcome"]) == own["end"]
                n["base"] += 1
                n["base " + next(iter(own["end"]))] += 1
                if s["max_depth"] != own["depth"] or s["live_peak"] != own["peak"]:
                    n["peak or depth differs"] += 1
                    print("  ", doc["start"], "peak", s["live_peak"], own["peak"], "depth", s["max_depth"], own["depth"])
            else:
                assert set(own["end"]) == {"stop"}
                rid = doc["start"] + ("W" if own["end"]["stop"] == "work" else "C") + str(own["attempts"])
                n["short " + own["end"]["stop"]] += 1
            r = records[rid]
            seen.add(rid)
            assert (r["paid"], r["spent"], r["available"], outcome(r["ordinary"]), len(r["events"])) == (
                own["paid"], own["spent"], own["left"], own["end"], own["attempts"]), rid
            assert [r["linked"]["selected_debit"], r["linked"]["available"]] == own["sample"], rid
            assert [(e["definition"] + "." + e["occurrence"], e["visit"], e["activation"], e["ordinal"] is not None) for e in r["events"]] == [
                (e["site"], e["visit"], e["activation"] or 1, e["paid"]) for e in run.events], rid
            if "failure" in own["end"]:  # the last event is the paid call of the failing definition, and the vector has k tickets
                site = run.events[-1]["site"].split(".")
                assert run.events[-1]["paid"]
                assert doc["program"]["definitions"][site[0]]["sites"][site[1]][:2] == ["call", own["end"]["failure"]["definition"]]
                assert len({x["id"] for x in r["captured_outcome"]}) == len(own["end"]["failure"]["arguments"])
            told = []
            for x in r["rows"]:
                k = x["kind"]
                if k == "matcher":
                    told.append(("rule-selection", {"selected": "matched"}.get(x["transition"], x["transition"])))
                elif k not in ("transfer", "self-replacement"):
                    told.append((k.replace("let-extend", "let-extension"), None))
            assert told == [(k, w.get("selection")) for k, w in run.lines if k != "projection"], rid
            n["max peak"], n["max depth"] = max(n["max peak"], own["peak"]), max(n["max depth"], own["depth"])
            n["attempts"] += own["attempts"]
            n["refused"] += own["refused"]
            n["no construction asked"] += tag == "F" and sum(not e["request"][1] for e in run.events)
            jobs.append((own, run, doc, grant))
    assert seen == set(records)
    print("delivery", dict(n))
    with ThreadPoolExecutor(4) as pool:
        refs = list(pool.map(lambda j: reference(j[2], j[3]), jobs))
    c = Counter("not comparable: a sum, b4-pair has none" if r is None else
                "not comparable: b4-pair refuses a call result as a field" if "argument form" in r.get("error", "") else "agree" if same(o, run, r) else "DIFFER" for (o, run, _, _), r in zip(jobs, refs))
    print("delivered runs against the reference", dict(c))

    print("planted fault: seen by own cases | page cases | the 21 delivered starts")
    page_docs = [d for d in B14 if d["start"] <= "G36"]
    truth = {id(d): cells.Run(d).run()["end"] for d in page_docs + starts}
    truth.update({id(d): None for d, _ in own_cases})
    good = {}
    for d in page_docs + starts + [d for d, _ in own_cases]:
        r = cells.Run(d)
        r.run()
        good[id(d)] = [(k, json.dumps(w)) for k, w in r.lines], r.spent, r.paid

    def sees(doc, plant, want=None):
        bad, own, run = one(doc, want, plant)
        return bool(bad) or own["end"] != (truth[id(doc)] or own["end"]) or ([(k, json.dumps(w)) for k, w in run.lines], run.spent, run.paid) != good[id(doc)]
    for plant in cells.PLANTS:
        print("  %-24s %2d of %d | %2d of %d | %2d of %d" % (
            plant, sum(sees(d, plant, w) for d, w in own_cases), len(own_cases), sum(sees(d, plant) for d in page_docs), len(page_docs),
            sum(sees(d, plant) for d in starts), len(starts)))


main()
