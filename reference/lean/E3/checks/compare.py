#!/usr/bin/env python3
"""Check 4: compare the evaluator in Lean with the reference evaluator on the fixed file of starts.

    compare.py [--evaluator PROGRAM] [--lean E3RUN] [--starts FILE]

starts.jsonl has one start document per line. expected.jsonl has for each the answer of the reference evaluator
under the rule for names that Lean defines, cut down by `cut` below to what Lean models. Without --evaluator Lean is
compared with these answers. With it the program (command line of reference/ocaml) is run on every document as well
and Lean is compared with what it says now: if its records still have the member `interned`, with the run
under the earlier rule for names. --starts takes other documents than the fixed file and needs --evaluator.
Then the first of these documents is taken with other bytes in one of its texts (`TEXTS`): every wrong form of UTF-8 must be
refused, and every right one must change nothing. The evaluator is asked too, if there is one. Last, files are cut into lines (`cuts`).
Exit 1 on any difference, if an answer is cut off or names another start, if nothing was compared, and if some row, kind of end or kind of refusal never occurs in the fixed file."""
import argparse, collections, hashlib, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OBSERVERS = ("ordinary", "linked-exact")
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)
ROWS = """add.natural add.wrong-kind call.ordinary case.form compare.different-width compare.same-width
compare.wrong-kind get.inside get.outside get.wrong-kind length.tuple length.wrong-kind literal.read
local.read sub.natural sub.wrong-kind top.entry tuple.form""".split()
# Bytes in a text of a document, and whether they are UTF-8. The right ones stand at the edges of its ranges; U+FFFD is among them,
# since a reader that puts it in the place of wrong bytes can't tell the two apart afterwards.
TEXTS = [(True, "c280 dfbf e0a080 ed9fbf ee8080 efbfbd efbfbf f0908080 f48fbfbf 7f"),
         (False, "80 bf c0af c1bf c2 c241 e080af e09fbf e0a0 e0a041 eda080 edbfbf edafbfedb080 ef f08080af f08fbfbf f0908041 f09080 "
                 "f4908080 f5808080 f888808080 fc8480808080 fe ff")]
NEED = ROWS + ["return", "failure", "cut work", "cut construction", "interruption before-quote", "interruption hold",
               "interruption commit", "refused", "grounds", "report"]


def row(e):
    """The row of an event. A record does not name rows: they follow from the operand headers. A refused get on a tuple
    and a natural leaves two rows open, since its position was not looked at."""
    event = e["event"]
    fixed = {"entry": "top.entry", "local": "local.read", "literal": "literal.read", "call": "call.ordinary",
             "tuple": "tuple.form", "case": "case.form"}
    if event in fixed:
        return [fixed[event]]
    heads = next(f["operand_headers"] for f in e["fragments"] if f["phase"] == "Quote")
    kinds = [h["kind"] for h in heads]
    if event == "length":
        return ["length.tuple" if kinds == ["tuple"] else "length.wrong-kind"]
    if event == "get" and kinds == ["tuple", "natural"]:
        looked = [f["in_range"] for f in e["fragments"] if f["phase"] == "PositionCheck"]
        return ["get.inside" if looked[0] else "get.outside"] if looked else ["get.inside", "get.outside"]
    if event == "get" or kinds != ["natural", "natural"]:
        return [event + ".wrong-kind"]
    if event == "compare":
        return ["compare.same-width" if heads[0]["width"] == heads[1]["width"] else "compare.different-width"]
    return [event + ".natural"]


def operands(e):
    if e["event"] == "entry":
        return [e["source"]["reference"]]
    if "operands" in e["source"]:
        return [o["reference"] for o in e["source"]["operands"]]
    if e["event"] == "call":
        return [p["reference"] for f in e["fragments"] if f["phase"] == "Quote" for p in f["prepayment"]]
    return []


def act(e):
    """What the commit did: it formed a value (name, key), or chose one that was there, or entered a body."""
    if e["event"] in ("entry", "call"):
        return {}
    stage = next(f for f in e["fragments"] if f["phase"] == "Stage")
    if e["event"] in ("local", "literal", "get") or row(e)[0].endswith("wrong-kind"):
        return {"chose": stage["reference"]}
    if e["event"] == "length":
        key = ["natural", str(stage["arity"])]
    elif "natural" in stage:
        key = ["natural", str(stage["natural"])]
    elif stage["header"]["kind"] == "tuple":
        key = ["tuple", stage["slots"]]
    else:
        h = stage["header"]
        key = ["case", h["choice"], h["count"], h["alternative"], *stage["slots"]]
    return {"formed": stage["reference"], "key": key, **({"interned": stage["interned"]} if "interned" in stage else {})}


def place(e):
    return [e["definition"], e["occurrence"], e["visit"]]


def ends_of(shape):
    return [shape["members"][0], shape["members"][-1]] if shape["kind"] == "set" else [shape["lower"], shape["upper"]]


def cut(records, observer):
    """What Lean models of a list of canonical records."""
    if records[-1]["kind"] == "pre-entry":
        return {"report": records[-1]["report"]["cause"]}
    events, end = [], None
    for e in records:
        if e["kind"] != "private-event":
            continue
        settled = e["settled"]
        if "commit" in e["terminal"]:
            events.append({"place": place(e), "event": e["event"], "row": row(e)[0], "price": e["event_debit"],
                           "after": settled, "operands": operands(e), **act(e)})
        stop = e["terminal"].get("stop")
        if stop and stop["phase"] == "HostStop":
            end = {"kind": "interruption", "after": stop["after"], "cause": stop["cause"], "place": place(stop),
                   "outstanding": stop["outstanding_at_stop"], "committed": stop["committed_pair"]}
        elif stop:
            sizes = [f["width_evidence"] for f in e["fragments"] if "width_evidence" in f]
            end = {"kind": "cut", "axis": stop["axis"], "phase": stop["phase"], "place": place(stop), "rows": row(e),
                   "operands": operands(e), "requested": e["requested"], "deficits": e["deficits"],
                   "before": e["balances_before"], "widths": [ends_of(sizes[0]["possible_widths"]),
                   ends_of(sizes[0]["deficit_image"]), sizes[0]["classification"]] if sizes else None}
    last = records[-1]
    shown = last["projection"]
    if observer == "linked-exact":
        sample = [shown["selected_debit"], shown["available"]]
    reads = [[a["access"], a["reference"], a.get("obtained_reference"), a.get("failure_argument")]
             for a in last["private_projection_accesses"]]
    if "result" in shown:
        end = {"kind": "return", "result": shown["result"], "reads": reads}
    elif "failure" in shown:
        assert shown["failure"]["held"] == []
        end = {"kind": "failure", **shown["failure"]["payload"], "reads": reads}
    else:
        assert reads == [] and shown["stop"] == {k: end[k] for k in shown["stop"]}, "the projection of a stop"
    run = {"run": {"names_in_order": True, "events": events, "end": end, "balances": settled}}
    return run if observer == "ordinary" else {"sample": sample, **run}


def lines_of(out):
    """The JSON lines of a complete output: at least one, none empty, the last one ended too."""
    assert out.endswith(b"\n"), "the output does not end with a line feed"
    lines = out[:-1].split(b"\n")
    assert all(l.strip() for l in lines), "an empty line in the output"
    return [json.loads(l) for l in lines]


def answer(code, out, err, observer):
    """What one run of the evaluator says. Its exit code is 2 for a refusal without a record."""
    if code == 0:
        return cut(lines_of(out), observer)
    assert code == 2 and not out, f"exit {code}: {err[:200]}"
    several = err.partition(" pre-entry faults")[0].rpartition(" ")[2] if " pre-entry faults" in err else None
    return {"grounds": int(several)} if several else {"refused": True}


def both(ordinary, linked):
    """The two answers together. The runs are the same; for linked-exact only the sample is kept."""
    if "sample" in linked:
        assert linked.pop("run") == ordinary["run"], "the observers see different runs"
    return {"ordinary": ordinary, "linked-exact": linked}


def ask(program, line):
    """Both answers of the reference evaluator to one document, a text or bytes."""
    raw, got = line if isinstance(line, bytes) else line.encode(), []
    try:
        d = json.loads(line)
        key = f'{d["batch"]}/{d["start"]}'
    except Exception:
        key = "x/x"
    for o in OBSERVERS:
        p = subprocess.run([program, key, o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
        got.append(answer(p.returncode, p.stdout, p.stderr.decode("utf-8", "replace"), o))
    return both(*got)


def difference(a, b, way=""):
    """The first place where Lean (a) and the reference (b) differ."""
    if type(a) is type(b) is dict:
        for k in [*a, *(k for k in b if k not in a)]:
            if k not in a or k not in b:
                return f"{way}/{k}: only {'the reference' if k in b else 'Lean'} has it"
            if a[k] != b[k]:
                return difference(a[k], b[k], f"{way}/{k}")
    if type(a) is type(b) is list:
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                return difference(x, y, f"{way}/{i}")
        return f"{way}: {len(a)} entries in Lean, {len(b)} in the reference"
    return f"{way}: Lean {str(a)[:120]}, the reference {str(b)[:120]}"


def start_of(line):
    try:
        return json.loads(line)["start"]
    except Exception:
        return None


def lean(program, starts, lines, earlier):
    p = subprocess.run([program, *(["--earlier"] if earlier else []), str(starts)], capture_output=True, check=True)
    out = lines_of(p.stdout)
    assert len(out) == len(lines), "not one answer for each document"
    for line, o in zip(lines, out):
        # a document that can't be read is refused without a name; every other answer names its start
        unread = o["start"] == "" and all("refused" in o[x] for x in OBSERVERS)
        assert unread or o["start"] == start_of(line), f"an answer to {start_of(line)} names {o['start']}"
        for x in OBSERVERS:
            # the words of a refusal are not compared, but for Lean's own two checks that contradict each other
            if "refused" in o[x] and not o[x]["refused"].startswith("internal"):
                o[x]["refused"] = True
    return out


def texts(program, line, expected, evaluator):
    """The faults with other bytes in the text `build` of this document."""
    before, mark, rest = line.encode().partition(b'"build":"')
    assert mark and "run" in expected["ordinary"], "the first document must run and have the text"
    cases = [(good, form, before + mark + bytes.fromhex(form) + rest) for good, forms in TEXTS for form in forms.split()]
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "texts"
        file.write_bytes(b"\n".join(raw for _, _, raw in cases))
        p = subprocess.run([program, str(file)], capture_output=True, check=True)
    out, faults = lines_of(p.stdout), []
    assert len(out) == len(cases), "not one answer for each text"
    for (good, form, raw), o in zip(cases, out):
        sides = [("Lean", {x: {"refused": True} if "refused" in o[x] else o[x] for x in OBSERVERS})]
        if evaluator:
            sides.append(("the evaluator", ask(evaluator, raw)))
        want = {x: expected[x] if good else {"refused": True} for x in OBSERVERS}
        faults += [f"  the bytes {form} in a text: {who} {'refuses them' if good else 'takes them'}" for who, got in sides if got != want]
    print(f"bytes in a text: {len(cases)} forms, {sum(g for g, _, _ in cases)} of them UTF-8, {len(faults)} wrong answers")
    return faults


def cuts(program, a, b, expected):
    """The faults in cutting a file into lines: LF or CR LF ends one, an empty line is skipped, the last one may have no LF."""
    refused = {x: {"refused": True} for x in OBSERVERS}
    a, b, (at, to) = a.encode(), b.encode(), expected
    files = [(a + b"\n" + b, [at, to]), (b"\n\r\n" + a + b"\r\n\r\n\n" + b + b"\n\n", [at, to]), (a.replace(b",", b",\r", 1), [at]),
             (a + b"\r" + b, [refused]), (a + b, [refused]), (b"\xef\xbb\xbf" + a + b"\n" + b, [refused, to]),
             (b"\xff" + a + b"\n" + b + b"\xfe\n" + a, [refused, refused, at]), (b" \n" + a, [refused, at]), (b"", [])]
    faults = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (raw, want) in enumerate(files):
            file = Path(tmp) / str(i)
            file.write_bytes(raw)
            out = subprocess.run([program, str(file)], capture_output=True, check=True).stdout
            got = [{x: {"refused": True} if "refused" in o[x] else o[x] for x in OBSERVERS} for o in (lines_of(out) if out else [])]
            faults += [f"  the file {raw[:12]}… of {len(raw)} bytes is cut wrongly: {len(got)} answers"] if got != want else []
    print(f"files cut into lines: {len(files)}, {len(faults)} wrong")
    return faults


def kinds(a):
    """What occurs in an answer, for the count of what the file covers."""
    if "run" not in a:
        return [k for k in a]
    end = a["run"]["end"]
    return [e["row"] for e in a["run"]["events"]] + [" ".join(end[k] for k in ("kind", "axis", "after") if k in end)]


def earlier_rule(answers):
    return any("interned" in e for a in answers for e in a["ordinary"].get("run", {}).get("events", []))


def other_label(line):
    try:
        d = json.loads(line)["context"]["descriptors"]
        return isinstance(d["canonical"], str) and isinstance(d["hash"], str) and (d["canonical"], d["hash"]) != ("K0", "H0")
    except Exception:
        return False


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--evaluator")
    p.add_argument("--lean", default=str(HERE.parent / ".lake/build/bin/e3run"))
    p.add_argument("--starts")
    a = p.parse_args()
    starts = Path(a.starts or HERE / "starts.jsonl")
    lines = [l for l in starts.read_text(encoding="utf-8").split("\n") if l]
    assert a.evaluator or not a.starts, "other starts need --evaluator"
    assert lines, "no documents to compare"
    sides = []                                                          # title, Lean's answers, the reference's
    if not a.starts:
        rows = [json.loads(l) for l in (HERE / "expected.jsonl").read_text(encoding="utf-8").split("\n") if l]
        assert [r["sha256"] for r in rows] == [hashlib.sha256(l.encode()).hexdigest() for l in lines], "other starts"
        names = [r["name"] for r in rows]
        sides.append(("the expected answers", lean(a.lean, starts, lines, False), rows))
    if a.evaluator:
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            now = list(pool.map(lambda l: ask(a.evaluator, l), lines))
        old = earlier_rule(now)
        sides.append(("the evaluator, which has the earlier rule for names" if old else "the evaluator",
                      lean(a.lean, starts, lines, old), now))
    if a.starts:
        names = [f"line {i + 1}" for i in range(len(lines))]
    bad, seen = 0, collections.Counter()
    for title, ours, theirs in sides:
        assert len(ours) == len(theirs) == len(lines), "not one answer for each document"
        wrong, apart, events = [], [], 0
        for name, line, x, y in zip(names, lines, ours, theirs):
            found = [f"{o}{difference(x[o], y[o])}" for o in OBSERVERS if x[o] != y[o]]
            if found and earlier_rule(theirs) and other_label(line) and "refused" in x["ordinary"]:
                apart.append(name)                                      # decided later than that evaluator
            elif found:
                wrong.append(f"  {name}: {found[0]}")
            events += len(y["ordinary"].get("run", {}).get("events", []))
            seen.update({k for o in OBSERVERS for k in kinds(y[o])})
        print(f"{title}: {len(lines)} documents, {events} events, {len(wrong)} with a difference")
        if apart:
            print(f"  not counted: {len(apart)} that the evaluator accepts with other labels than K0 and H0")
        print("\n".join(wrong[:8] + ([f"  and {len(wrong) - 8} more"] if len(wrong) > 8 else [])), end="\n" if wrong else "")
        bad += len(wrong)
        if len(apart) == len(lines):
            print("  so nothing was compared")
            bad += 1
    if not a.starts:
        now_too = a.evaluator if a.evaluator and not earlier_rule(now) else None
        faults = texts(a.lean, lines[0], {o: rows[0][o] for o in OBSERVERS}, now_too)
        faults += cuts(a.lean, *lines[:2], [{o: r[o] for o in OBSERVERS} for r in rows[:2]])
        print("\n".join(faults[:8]), end="\n" if faults else "")
        bad += len(faults)
    missing = [k for k in NEED if not seen[k]]
    print(f"rows, ends and refusals that occur: {len(NEED) - len(missing)} of {len(NEED)}" + (f", missing {missing}" if missing else ""))
    return 1 if bad or (missing and not a.starts) else 0


if __name__ == "__main__":
    sys.exit(main())
