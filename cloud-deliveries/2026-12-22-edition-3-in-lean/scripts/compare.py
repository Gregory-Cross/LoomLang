#!/usr/bin/env python3
"""Compare the Lean evaluator with the reference evaluator, event by event.

    compare.py EVALUATOR [--starts FILE | --seed N --programs N] [--lean E3RUN] [--summary FILE]

For each start both runs are brought to one form (the functions `lean_form` and `reference_form`), and
the forms must be equal: the list of events, the end with its details, the balances left and the
linked-exact sample. The ordinary observer must see the same run without a sample. Exit 1 on any
difference, and also when some kind of end, row, phase or classification never occurred."""
import argparse, collections, hashlib, json, os, platform, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from generate import reference

HERE = Path(__file__).resolve().parent
ROWS = """add.natural add.wrong-kind call.ordinary case.form compare.different-width compare.same-width
compare.wrong-kind get.inside get.outside get.wrong-kind length.tuple length.wrong-kind literal.read
local.read sub.natural sub.wrong-kind top.entry tuple.form""".split()
ENDS = ["return", "cut work WorkCheck", "cut work PairCheck", "cut construction PairCheck",
        "cut construction ConstructionCheck", "interruption before-quote", "interruption hold",
        "interruption commit"]
CLASSES = ["sufficient", "undetermined", "short"]
SAMPLES = ["committed", "never committed"]
FEATURES = ["let", "repeated child", "call with 1 arguments", "call with 2 arguments", "call with 3 arguments",
            "declared choice", "input natural", "input tuple", "input case", "natural over 200 bits"]


def reference_row(e):
    """The priced row of a reference event, from its operand headers. The text of the reference does not
    name rows. A refused get on a tuple and a natural has not tested the position: both rows fit."""
    event = e["event"]
    fixed = {"entry": "top.entry", "local": "local.read", "literal": "literal.read",
             "call": "call.ordinary", "tuple": "tuple.form", "case": "case.form"}
    if event in fixed:
        return fixed[event]
    heads = next(f["operand_headers"] for f in e["fragments"] if f["phase"] == "Quote")
    kinds = [h["kind"] for h in heads]
    if event == "length":
        return "length.tuple" if kinds == ["tuple"] else "length.wrong-kind"
    if event == "get":
        if kinds != ["tuple", "natural"]:
            return "get.wrong-kind"
        for f in e["fragments"]:
            if f["phase"] == "PositionCheck":
                return "get.inside" if f["in_range"] else "get.outside"
        return "get.inside or outside"
    if kinds != ["natural", "natural"]:
        return event + ".wrong-kind"
    if event == "compare":
        return "compare.same-width" if heads[0]["width"] == heads[1]["width"] else "compare.different-width"
    return event + ".natural"


def ends_of(shape):
    """The two ends of {"kind":"set","members":[…]} or {"kind":"interval","lower":…,"upper":…}."""
    if shape["kind"] == "set":
        return [shape["members"][0], shape["members"][-1]]
    return [shape["lower"], shape["upper"]]


def place(e):
    return e["definition"], e["occurrence"], e["visit"]


def reference_form(records, linked):
    events, end, last = [], None, None
    for e in records:
        if e["kind"] != "private-event":
            continue
        last = e
        if "commit" in e["terminal"]:
            events.append((*place(e), e["event"], reference_row(e), *e["event_debit"], *e["settled"]))
        stop = e["terminal"].get("stop")
        if stop and stop["phase"] == "HostStop":
            end = {"kind": "interruption", "after": stop["after"], "cause": stop["cause"], "place": place(stop),
                   "outstanding": stop["outstanding_at_stop"], "committed": stop["committed_pair"]}
        elif stop:
            end = {"kind": "cut", "axis": stop["axis"], "phase": stop["phase"], "place": place(stop),
                   "event": e["event"], "row": reference_row(e), "requested": e["requested"],
                   "deficits": e["deficits"], "before": e["balances_before"]}
            for f in e["fragments"]:
                if "width_evidence" in f:
                    w = f["width_evidence"]
                    end["widths"] = (ends_of(w["possible_widths"]), ends_of(w["deficit_image"]), w["classification"])
    last_record = records[-1]
    assert last_record["kind"] == "public-projection", last_record["kind"]
    shown = last_record["projection"]
    public = {k: shown[k] for k in ("result", "stop", "failure") if k in shown}
    if end is None and "result" in shown:
        end = {"kind": "return", "result": shown["result"]}
    sample = (shown["selected_debit"], shown["available"]) if linked else None
    return {"events": events, "end": end, "public": public, "balances": last["settled"], "sample": sample}


def lean_form(o, linked):
    if "error" in o:
        return o
    events = [(*place(e), e["event"], e["row"], e["work"], e["construction"], *e["after"]) for e in o["events"]]
    x, public = o["end"], None
    if x["kind"] == "return":
        end = {"kind": "return", "result": x["result"]}
        public = {"result": x["result"]}
    elif x["kind"] == "cut":
        end = {k: x[k] for k in ("kind", "axis", "phase", "event", "row", "requested", "deficits", "before")}
        end["place"] = place(x)
        if x["row"] in ("get.inside", "get.outside"):
            end["row"] = "get.inside or outside"
        if "classification" in x:
            end["widths"] = (x["possible_widths"], x["deficit_interval"], x["classification"])
        public = {"stop": {"axis": x["axis"]}}
    elif x["kind"] == "interruption":
        end = {k: x[k] for k in ("kind", "after", "cause", "outstanding", "committed")}
        end["place"] = place(x)
        public = {"stop": {"cause": x["cause"]}}
    else:
        end = x
    sample = (o["linked"].get("selected_debit"), o["linked"].get("available")) if linked else None
    return {"events": events, "end": end, "public": public, "balances": o["balances"], "sample": sample}


def difference(a, b):
    """The first part in which Lean (a) and the reference (b) differ, or None."""
    if a == b:
        return None
    if "error" in a:
        return f"Lean refuses: {a['error']}"
    for i, (x, y) in enumerate(zip(a["events"], b["events"])):
        if x != y:
            return f"event {i + 1}: Lean {x}, reference {y}"
    for k in ("end", "public", "balances", "sample"):
        if a[k] != b[k]:
            return f"{k}: Lean {a[k]}, reference {b[k]}"
    return f"number of events: Lean {len(a['events'])}, reference {len(b['events'])}"


def kind_of(end):
    return " ".join([end["kind"]] + [end[k] for k in ("axis", "phase", "after") if k in end])


def one(evaluator, line, answer):
    """The difference of one start under both observers, and the form of its reference run."""
    o, forms = json.loads(answer), []
    for observer in ("linked-exact", "ordinary"):
        records = reference(evaluator, line, observer)
        if isinstance(records, str) or records[-1]["kind"] == "pre-entry":
            return f"{observer}: the reference refuses: {records}"[:400], None
        linked = observer == "linked-exact"
        forms.append(reference_form(records, linked))
        diff = difference(lean_form(o, linked), forms[-1])
        if diff:
            return f"{observer}: {diff}", forms[0]
    return None, forms[0]


def features(doc):
    """What a document contains that the rows do not show."""
    out = set()
    for d in doc["program"]["definitions"].values():
        for node in d["sites"].values():
            if node[0] == "let":
                out.add("let")
            if node[0] == "call":
                out.add(f"call with {len(node[2])} arguments")
            if node[0] == "prim" and node[2][0] == node[2][1]:
                out.add("repeated child")
            if node[0] == "case" and node[1] not in ("option", "order", "truth"):
                out.add("declared choice")
    entry = doc["pool"][doc["admissions"]["h0"]]
    out.add("input " + (entry[0] if isinstance(entry, list) else "natural"))
    if any(e >= 2 ** 200 if isinstance(e, int) else e[0] == "natural" and e[1] > 200
           for e in doc["pool"].values()):
        out.add("natural over 200 bits")
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("evaluator")
    a.add_argument("--starts")
    a.add_argument("--seed", type=int, default=20261222)
    a.add_argument("--programs", type=int, default=400)
    a.add_argument("--lean", default=str(HERE.parent / ".lake/build/bin/e3run"))
    a.add_argument("--summary")
    a.add_argument("--show", type=int, default=5, help="number of differences to print")
    a = a.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        starts = a.starts
        if not starts:
            starts = os.path.join(tmp, "starts.jsonl")
            subprocess.run([sys.executable, HERE / "generate.py", a.evaluator, starts,
                            "--seed", str(a.seed), "--programs", str(a.programs)], check=True)
        lines = Path(starts).read_text(encoding="utf-8").splitlines()
        lean = subprocess.run([a.lean, starts], capture_output=True, check=True).stdout.decode().splitlines()
    assert len(lean) == len(lines), f"{len(lines)} starts, {len(lean)} answers of Lean"

    with ProcessPoolExecutor(os.cpu_count()) as pool:
        results = list(pool.map(one, [a.evaluator] * len(lines), lines, lean, chunksize=16))

    ends, rows, classes, samples, forms = (collections.Counter() for _ in range(5))
    events, wrong, programs = 0, [], set()
    for line, (diff, form) in zip(lines, results):
        doc = json.loads(line)
        programs.add(doc["context"]["program"])
        if diff:
            wrong.append((doc["start"], doc["context"]["program"], diff))
            continue
        ends[kind_of(form["end"])] += 1
        forms.update(features(doc))
        rows.update(e[4] for e in form["events"])
        events += len(form["events"])
        if "widths" in form["end"]:
            classes[form["end"]["widths"][2]] += 1
        s = doc["selection"]
        samples[SAMPLES[0] if any(list(e[:3]) == s for e in form["events"]) else SAMPLES[1]] += 1

    bad_programs = sorted({p for _, p, _ in wrong})
    print(f"{len(programs)} programs, {len(lines)} starts, {events} equal events")
    empty = []
    for title, names, found in (("end", ENDS, ends), ("row", ROWS, rows),
                                ("construction deficit from widths", CLASSES, classes),
                                ("linked sample", SAMPLES, samples), ("content of the start", FEATURES, forms)):
        print(f"agreements by {title}:")
        for n in names + sorted(set(found) - set(names)):
            print(f"  {found[n]:7} {n}")
        empty += [f"{title} {n}" for n in names if not found[n]]
    print(f"differences: {len(wrong)} starts of {len(bad_programs)} programs")
    for start, _, diff in wrong[:a.show]:
        print(f"  {start}: {diff}")
    for n in empty:
        print(f"never occurred: {n}")
    if a.summary:
        summary = {"seed": None if a.starts else a.seed, "programs": len(programs), "starts": len(lines),
                   "observers": ["linked-exact", "ordinary"], "events": events, "ends": dict(ends),
                   "rows": dict(rows), "construction_classes": dict(classes), "samples": dict(samples), "contents": dict(forms),
                   "differing_starts": len(wrong), "differing_programs": len(bad_programs), "empty_kinds": empty,
                   "starts_sha256": hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest(),
                   "evaluator_sha256": hashlib.sha256(Path(a.evaluator).read_bytes()).hexdigest(),
                   "lean": (HERE.parent / "lean-toolchain").read_text().strip(),
                   "python": platform.python_version()}
        Path(a.summary).write_text(json.dumps(summary, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                                   encoding="utf-8")
    return 1 if wrong or empty else 0


if __name__ == "__main__":
    sys.exit(main())
