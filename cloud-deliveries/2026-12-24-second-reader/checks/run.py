"""run.py FIRST LAST [MODE] [cover]: my drawn programs, compiled against the evaluator, both observers, all bytes, the exit and the account. The document set is that of the evaluator's own runs."""
import collections, json, os, random, sys
sys.path[:0] = [os.environ["LOOM_SHIM"], os.path.dirname(os.path.abspath(__file__))]
import both, gen


def settled(k, cover):
    """The k-th document with a grant, a selection and a schedule that touch the end. None: the evaluator refuses the document."""
    d = gen.make(k, cover); e = both.evaluated(d, "ordinary")
    if e[0] != 0 or len(e[1]) > 3000000: return None, f"{e[0]} {e[2].strip()[:60]}"
    rows = [json.loads(x) for x in e[1].splitlines()]; events = [x for x in rows if x["kind"] == "private-event"]
    if not events: return None, "report"
    r = random.Random(f"sr/{k}"); paid = events[-1]["committed_pair"]; how = r.random(); last = events[-1]
    if how < .30: d["grant"] = dict(W=paid[0], C=paid[1])
    elif how < .40: d["grant"] = dict(W=max(0, paid[0] - 1), C=paid[1])
    elif how < .47: d["grant"] = dict(W=paid[0], C=max(0, paid[1] - 1))
    elif how < .60: d["context"]["schedule"] = dict(selection=[last["definition"], last["occurrence"], last["visit"]], after=r.choice(["before-quote", "hold", "commit"]), cause="timer")
    x = last if r.random() < .4 else r.choice(events); d["selection"] = [x["definition"], x["occurrence"], x["visit"] + (r.random() < .1)]
    return d, ""


def main():
    first, last, mode = int(sys.argv[1]), int(sys.argv[2]), (sys.argv[3:] or ["production"])[0]; cover = "cover" in sys.argv
    count, bad = collections.Counter(), []
    for k in range(first, last):
        d, why = settled(k, cover)
        if d is None: count["left out: " + why[:40]] += 1; continue
        try: image = both.image(d, mode)
        except Exception as x: bad.append([k, "no image", str(x)[:400]]); continue
        count["programs"] += 1
        for o in both.OBSERVERS:
            e, c = both.evaluated(d, o), both.compiled(image, d, o); rows = [json.loads(x) for x in e[1].splitlines()]; end = rows[-1]["projection"]
            kind = "failure" if "failure" in end else "result" if "result" in end else "stop " + ("schedule" if "cause" in end["stop"] else end["stop"]["axis"])
            if b"stack guard" in c[1] and c[0] == 3: count["incomplete: stack guard"] += 1; continue
            wrong = both.difference(e, c) or (c[2] and "words: " + c[2][:200]); l = c[3] or {}
            if not wrong and (l.get("owners_acquired") != l.get("owners_released") or l.get("backstop_releases") or l.get("held_before_close") or l.get("records_published") != len(rows)): wrong = "owners " + json.dumps(l)
            count["runs, end: " + kind] += 1
            if wrong: bad.append([k, o, kind, wrong[:300]])
            if kind == "failure":
                s = next(x for x in reversed(rows) if x.get("transition") == "rule-selection"); ev = [x for x in rows if x["kind"] == "private-event"][-1]
                count["failure, arguments: %d" % len(s["ready_arguments"])] += 1
                count["failure, open forms around"] += bool(ev["pending_arguments"] or ev.get("pending_construction") or ev.get("pending_primitives"))
                count["failure, after a matched search"] += any(x.get("selection") == "matched" for x in rows)
                count["failure, a bare none among the arguments"] += any("origin" in a for a in s["ready_arguments"])
                count["failure, one value twice"] += len({json.dumps(a) for a in s["failure"]["argument_references"]}) < len(s["ready_arguments"])
                count["failure, bindings thrown away"] += any(x["discarded_bindings"] for x in s["rejected"])
                count["failure, search in a jump or hand-over"] += ev["definition"] != "d"
    print(json.dumps(dict(count=dict(sorted(count.items())), differ=len(bad), first=bad[:5]), indent=1))


if __name__ == "__main__": main()
