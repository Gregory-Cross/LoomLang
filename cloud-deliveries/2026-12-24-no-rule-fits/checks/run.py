"""run.py FIRST LAST [MODE] : LOOM_TREE, LOOM_EVALUATOR, LOOM_WORK as for both.py. One JSON line for each program to stdout.
Each program is run for both observers, compiled and by the evaluator, and all bytes, the exit and the account of the compiled run are compared."""
import json, os, random, sys, time
sys.path[:0] = [os.environ["LOOM_SHIM"], os.path.dirname(os.path.abspath(__file__))]
import both, draw
PRICED = {"entry", "literal", "local", "call", "case", "tuple", "prim", "get", "length"}


def account(run, text):
    l = run[3]
    lines = text.count(b"\n")
    return "" if l and l["evidence"] == "ok" and l["status"] == "done" and l["blocks_allocated"] == l["blocks_freed"] and l["final_acquired"] == l["final_released"] \
        and l["owners_acquired"] == l["owners_released"] and not l["held_before_close"] and not l["held_by_walk"] and not l["backstop_releases"] and l["stdout_bytes"] == len(text) \
        and l["records_published"] == lines and l["stdout_transport"] == "ok" else f"account {l}"


def judge(d, image, observer):
    e, c = both.evaluated(d, observer), both.compiled(image, d, observer)
    if e[0] != 0 or e[0] != c[0] or e[1] != c[1] or c[2]:
        return e, c, both.difference(e, c) or f"exit {e[0]}/{c[0]} words {c[2][:200]}"
    return e, c, account(c, c[1])


def chosen(k):
    """The k-th document with its grant, its selection and its schedule. A first run of the evaluator says what there is to pay."""
    d = draw.program(k); r = random.Random(f"{draw.SEED}/grant/{k}")
    e = both.evaluated(d, "ordinary")
    if e[0]: return d, "document: " + e[2][:300]
    rows = [json.loads(x) for x in e[1].splitlines()]
    events = [x for x in rows if x["kind"] == "private-event"]
    paid = events[-1]["committed_pair"]
    how = r.random()
    shifts = [i for i, x in enumerate(events) if x["event"] in ("shl", "shr")]
    calls = [i for i, x in enumerate(events) if x["event"] == "call"]
    if k % 5 == 1 and shifts and how < .7:   # around the price of one shift: refused, certified or just paid
        i = r.choice(shifts); x = events[i]; before = events[i - 1]["committed_pair"]; w, c = x["event_debit"]
        d["grant"] = [dict(W=before[0] + w - 1, C=paid[1]), dict(W=before[0] + r.randint(0, 3), C=paid[1]), dict(W=before[0] + w, C=max(0, before[1] + c - 1)), dict(W=paid[0], C=paid[1])][r.randrange(4)]
    elif how < .35: pass
    elif how < .55: d["grant"] = dict(W=paid[0], C=paid[1])          # to the last unit: the failing call takes the last work
    elif how < .7 and calls:                                          # that call is refused
        i = calls[-1]; d["grant"] = dict(W=events[i - 1]["committed_pair"][0], C=paid[1])
    elif how < .82: d["grant"] = dict(W=r.randint(0, paid[0]), C=r.randint(0, paid[1]))
    else:
        i = calls[-1] if calls and r.random() < .6 else r.randrange(len(events)); x = events[i]
        d["context"]["schedule"] = dict(selection=[x["definition"], x["occurrence"], x["visit"]], after=r.choice(["before-quote", "hold", "commit"]), cause="timer")
    x = events[-1] if r.random() < .5 else r.choice(events)           # what linked-exact looks at: often the failing call itself
    d["selection"] = [x["definition"], x["occurrence"], x["visit"]] if r.random() < .9 else [x["definition"], x["occurrence"], x["visit"] + 1]
    return d, ""


def main():
    first, last, mode = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "production"
    for k in range(first, last):
        d, bad = chosen(k); row = dict(k=k, kind=k % 5, mode=mode)
        if bad: print(json.dumps(dict(row, bad=bad)), flush=True); continue
        try: image = both.image(d, mode)
        except Exception as why: print(json.dumps(dict(row, bad="no image: " + str(why)[:300])), flush=True); continue
        for o in both.OBSERVERS:
            e, c, wrong = judge(d, image, o); rows = [json.loads(x) for x in e[1].splitlines()]
            end = rows[-1]["projection"]; kinds = [x.get("selection") for x in rows if x.get("transition") == "rule-selection"]
            events = [x for x in rows if x["kind"] == "private-event"]
            row[o] = dict(wrong=wrong, lines=len(rows), bytes=len(e[1]), end="failure" if "failure" in end else "result" if "result" in end else "stop " + next(iter(end["stop"].values())),
                          last=[events[-1]["event"], events[-1]["phase"]], searches=kinds, zero=sum("divmod.zero" in json.dumps(x["fragments"][0]) for x in events if x["fragments"]),
                          discarded=any(y["discarded_bindings"] for x in rows if x.get("transition") == "rule-selection" for y in x.get("rejected", [])),
                          reasons=sorted({y["failure"]["reason"] for x in rows if x.get("transition") == "rule-selection" for y in x.get("rejected", [])}),
                          pending=bool(events[-1]["pending_arguments"] or events[-1].get("pending_construction") or events[-1].get("pending_primitives")), certified=any(b'work_certificate' in x for x in e[1].splitlines()))
        print(json.dumps(row), flush=True)


if __name__ == "__main__": main()
