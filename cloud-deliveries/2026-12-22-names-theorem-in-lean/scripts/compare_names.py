#!/usr/bin/env python3
"""Compare the run of today in Lean, names included, with the reference evaluator, and the two runs in Lean
with each other.

    compare_names.py EVALUATOR STARTS [--lean E3NAMES] [--e3run E3RUN] [--summary FILE] [--need rules]

STARTS holds one start document per line. For each start:
1. The events of the old run in Lean are the text of the reference, byte for byte, after both are cut down to
   what the Lean text models: place, visit, price, balances after it, the names of the operands, and what the
   event did to names (formed, with key, name and `interned`; selected, with name; entered).
2. The end is the same: kind, place, operands of a refusal by name, and for a returned value or the
   arguments of a failure every name on every path, in the order in which the reference reads them.
3. The content of the run without names (e3run) is that of the reference, for both observers.
4. The translation of the new record is the old record, byte for byte.
5. The new record has the events and prices of the old one, its k-th formed value is called k, no record of
   it says `interned`, and the counters are what the records say.
Exit 1 on any difference and when a kind of event or end never occurred."""
import argparse, collections, hashlib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import compare
from generate import reference

HERE = Path(__file__).resolve().parent
dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def operands(e):
    """The names of the operands of a reference event, committed or refused."""
    if e["event"] == "entry":
        return [e["source"]["reference"]]
    if "operands" in e["source"]:
        return [o["reference"] for o in e["source"]["operands"]]
    if e["event"] == "call":
        for f in e["fragments"]:
            if f["phase"] == "Quote":
                return [p["reference"] for p in f["prepayment"]]
    return []


def act(e):
    if e["event"] in ("entry", "call"):
        return {"kind": "entered"}
    stage = next(f for f in e["fragments"] if f["phase"] == "Stage")
    if "interned" not in stage:
        return {"kind": "chose", "name": stage["reference"]}
    if e["event"] == "length":
        key = ["natural", str(stage["arity"])]
    elif "natural" in stage:
        key = ["natural", str(stage["natural"])]
    elif stage["header"]["kind"] == "tuple":
        assert stage["header"]["arity"] == len(stage["slots"])
        key = ["tuple", stage["slots"]]
    else:
        h = stage["header"]
        slot, = stage["slots"]
        key = ["case", h["choice"], h["count"], h["alternative"], slot]
    return {"kind": "formed", "key": key, "name": stage["reference"], "interned": stage["interned"]}


def place(e):
    return [e["definition"], e["occurrence"], e["visit"]]


def paths(values):
    """The names that a projection reads from values of Lean, in its order: (kind, name, name in the slot)."""
    out = []
    def walk(v):
        if len(v) == 2 and isinstance(v[1], str):
            out.append(("natural-payload", v[0], None))
        else:
            children = v[1] if len(v) == 2 else [v[3]]
            out.append(("construction-header", v[0], None))
            for w in children:
                out.append(("construction-slot", v[0], w[0]))
                walk(w)
    for v in values:
        walk(v)
    return out


def reference_names(records, definitions):
    events, end = [], None
    for e in records:
        if e["kind"] != "private-event":
            continue
        if "commit" in e["terminal"]:
            events.append({"place": place(e), "price": e["event_debit"], "after": e["settled"],
                           "operands": operands(e), "act": act(e)})
        stop = e["terminal"].get("stop")
        if stop and stop["phase"] == "HostStop":
            end = ["interruption", place(e), stop["outstanding_at_stop"]]
        elif stop:
            end = ["cut", stop["axis"], place(e), e["balances_before"], operands(e)]
    shown = records[-1]
    if end is None:
        reads = [(a["access"], a["reference"], a.get("obtained_reference")) for a in shown["private_projection_accesses"]]
        failure = shown["projection"].get("failure")
        end = ["failure", definitions.index(failure["payload"]["definition"]), reads] if failure else ["return", reads]
    return events, end


def lean_end(end):
    if end[0] == "return":
        return ["return", paths([end[1]])]
    if end[0] == "failure":
        return ["failure", end[1], paths(end[2])]
    return end


def content(o, records, linked):
    """e3run against the reference; compare.py has no failure, so its end is added here."""
    a, b = compare.lean_form(o, linked), compare.reference_form(records, linked)
    if b["end"] is None and "failure" in b["public"]:
        p = b["public"]["failure"]["payload"]
        b["end"] = {"kind": "failure", "definition": p["definition"], "arguments": p["arguments"]}
        a["public"] = b["public"] if b["public"]["failure"].get("held") == [] else None
    return compare.difference(a, b), b


def one(job):
    evaluator, line, answer, plain = job
    doc, o = json.loads(line), json.loads(answer)
    found, note = [], collections.Counter()
    if "error" in o:
        records = reference(evaluator, line, "linked-exact")
        same = isinstance(records, str) or records[-1]["kind"] == "pre-entry"
        return ([] if same else [f"Lean refuses: {o['error']}"]), collections.Counter({"refused by both": 1}), 0
    for observer in ("linked-exact", "ordinary"):
        records = reference(evaluator, line, observer)
        if isinstance(records, str) or records[-1]["kind"] == "pre-entry":
            if observer == "linked-exact" and "refused" in json.loads(plain).get("linked", {}):
                continue
            return [f"{observer}: the reference refuses: {str(records)[:300]}"], note, 0
        diff, form = content(json.loads(plain), records, observer == "linked-exact")
        if diff:
            found.append(f"content, {observer}: {diff}")
    events, end = reference_names(records, list(doc["program"]["definitions"]))
    # 1: the bytes
    head = '"old":{"events":'
    ours = answer[answer.index(head) + len(head):]
    theirs = dump(events)
    if not ours.startswith(theirs + ',"end":'):
        mine = o["old"]["events"]
        i = next((i for i, (x, y) in enumerate(zip(mine, events)) if x != y), min(len(mine), len(events)))
        found.append(f"names, event {i + 1}: Lean {dump(mine[i:i + 1])[:300]}, reference {dump(events[i:i + 1])[:300]}")
    # 2
    if dump(lean_end(o["old"]["end"])) != dump(end):
        found.append(f"names at the end: Lean {dump(lean_end(o['old']['end']))[:300]}, reference {dump(end)[:300]}")
    # 4
    old_text = answer[answer.index('"old":') + 6:answer.index(',"new":{')]
    translated = answer[answer.index('"translated":') + 13:answer.index(',"counters":')]
    if old_text != translated:
        found.append("the translation of the new record is not the old record")
    # 5
    new, formed = o["new"], 0
    strip = lambda r: [(e["place"], e["price"], e["after"]) for e in r["events"]]
    if strip(new) != strip(o["old"]) or new["balances"] != o["old"]["balances"] or new["end"][0] != o["old"]["end"][0]:
        found.append("the new run differs in more than names")
    for e in new["events"]:
        if e["act"]["kind"] == "formed":
            formed += 1
            if e["act"]["name"] != ["formed", formed] or "interned" in e["act"]:
                found.append(f"new rule: value {formed} is {e['act']}")
    misses = sum(e["act"].get("interned") is False for e in o["old"]["events"])
    if o["counters"] != [misses + 1, formed + 1] or o["kept"][0] != o["kept"][1] + misses:
        found.append(f"counters {o['counters']}, kept {o['kept']}, {formed} formed, {misses} new to the old rule")
    if not o["good"]:
        found.append("the names of the document are not in order")
    # what was seen
    for e in o["old"]["events"]:
        a = e["act"]
        note[a["kind"] + ({True: ", old name", False: ", new name"}.get(a.get("interned"), ""))] += 1
        if a["kind"] == "formed" and a["interned"]:
            note["old name of the " + ("document" if a["name"][0] != "formed" else "run")] += 1
            if a["key"] == ["natural", "0"]:
                note["zero formed again"] += 1
            if a["key"] == ["tuple", []]:
                note["empty tuple formed again"] += 1
            if a["key"][:4] == ["case", "option", 2, 0]:
                note["option.0 formed again"] += 1
    note["end " + o["old"]["end"][0]] += 1
    note["end names differ"] += lean_end(new["end"]) != lean_end(o["old"]["end"])
    note["new counter larger"] += formed > misses
    return found, note, len(events)


NEED = ["chose", "entered", "formed, new name", "formed, old name", "old name of the document", "old name of the run",
        "zero formed again", "empty tuple formed again", "option.0 formed again", "end return", "end cut",
        "end interruption", "end names differ", "new counter larger"]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("evaluator")
    a.add_argument("starts")
    a.add_argument("--lean", default=str(HERE.parent / ".lake/build/bin/e3names"))
    a.add_argument("--e3run", default=str(HERE.parent / ".lake/build/bin/e3run"))
    a.add_argument("--summary")
    a.add_argument("--need", choices=["all", "rules", "none"], default="all")
    a = a.parse_args()
    lines = [l for l in Path(a.starts).read_text(encoding="utf-8").splitlines() if l]
    run = lambda exe: subprocess.run([exe, a.starts], capture_output=True, check=True).stdout.decode().splitlines()
    named, plain = run(a.lean), run(a.e3run)
    assert len(named) == len(plain) == len(lines)
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        results = list(pool.map(one, [(a.evaluator, *x) for x in zip(lines, named, plain)], chunksize=16))
    seen, events, wrong = collections.Counter(), 0, []
    for line, (found, note, n) in zip(lines, results):
        seen += note
        events += n
        if found:
            wrong.append((json.loads(line)["start"], found))
    print(f"{len(lines)} starts, {events} events, {len(wrong)} starts with a difference")
    for k, n in sorted(seen.items()):
        print(f"  {n:7} {k}")
    kinds = collections.Counter(re.split(r"[:,\[]", f)[0].strip() for _, fs in wrong for f in fs)
    for k, n in kinds.items():
        print(f"  difference: {n} x {k}")
    for start, found in wrong[:4]:
        print(f"  {start}: {found[0]}")
    need = {"all": NEED, "rules": NEED + ["end failure"], "none": []}[a.need]
    empty = [k for k in need if not seen[k]]
    for k in empty:
        print(f"never occurred: {k}")
    if a.summary:
        out = {"starts": len(lines), "events": events, "differing_starts": len(wrong), "seen": dict(seen),
               "never_occurred": empty, "starts_sha256": hashlib.sha256(Path(a.starts).read_bytes()).hexdigest(),
               "evaluator_sha256": hashlib.sha256(Path(a.evaluator).read_bytes()).hexdigest()}
        Path(a.summary).write_text(json.dumps(out, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if wrong or empty else 0


if __name__ == "__main__":
    sys.exit(main())
