#!/usr/bin/env python3
"""Compare the Lean evaluator with the desk predictions of edition 3.

    predictions.py E3-DIRECTORY [--lean E3RUN] [--summary FILE]

E3-DIRECTORY is compiler/m2/editions/E3 of the repository, with checks.json, byte-cases.json and the
start files. Every indexed file is run. Exit 1 on any difference, or if a kind has count 0."""
import argparse, collections, hashlib, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def text(v):
    """The printed form of a result that checks.json writes as a list: [choice, number, payload] for a
    case, any other list for a tuple."""
    if isinstance(v, list):
        if len(v) == 3 and isinstance(v[0], str):
            return f"{v[0]}.{v[1]}({text(v[2])})"
        return "⟨" + ",".join(map(text, v)) + "⟩"
    return str(v)


def result(v):
    return text(v) if isinstance(v, list) else v


class Checker:
    def __init__(self):
        self.agree, self.differ, self.skipped = collections.Counter(), [], []

    def check(self, kind, where, expected, found):
        if expected == found and type(expected) is type(found):
            self.agree[kind] += 1
        else:
            self.differ.append(f"{kind} of {where}: predicted {expected}, Lean {found}")


def pair(e):
    return [e["work"], e["construction"]]


def total(events):
    return [sum(e["work"] for e in events), sum(e["construction"] for e in events)]


def outcome(o):
    """The outcome in the words of checks.json."""
    if "error" in o:
        return "pre-entry" if o["error"].startswith("pre-entry:") else "tool-error"
    x = o["end"]
    return x["axis"] if x["kind"] == "cut" else x["kind"]


def sample(o):
    return [o["linked"].get("selected_debit"), o["linked"].get("available")] if "linked" in o else None


def final(o):
    """Row, place, request and paid prefix of the last event: the refused one, or the last commit."""
    x, events = o["end"], o["events"]
    if x["kind"] == "cut":
        return x["row"], [x["definition"], x["occurrence"], x["visit"]], x["requested"], total(events)
    if not events:
        return None, None, [None, None], [0, 0]
    e = events[-1]
    return e["row"], [e["definition"], e["occurrence"], e["visit"]], pair(e), total(events[:-1])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("directory", type=Path)
    a.add_argument("--lean", default=str(HERE.parent / ".lake/build/bin/e3run"))
    a.add_argument("--summary")
    a = a.parse_args()
    index = json.loads((a.directory / "checks.json").read_text(encoding="utf-8"))
    bytecases = json.loads((a.directory / "byte-cases.json").read_text(encoding="utf-8"))
    examples, derived = index["examples"], index["derived_predictions"]
    files = {k: a.directory / v["file"] for k, v in examples.items()}
    files.update({k: a.directory / "derived" / f"{k}.json" for k in derived})
    on_disk = {p for d in ("mixed", "derived", "gaps", "prices") for p in (a.directory / d).glob("*.json")}
    c = Checker()
    for p in sorted(on_disk - set(files.values())):
        c.skipped.append(f"{p.relative_to(a.directory)}: not indexed in checks.json")
    lines = [p.read_text(encoding="utf-8").strip() for p in files.values()]
    trials = bytecases["reports"] + bytecases["interruptions"]
    lines += [json.dumps(t["offer"], ensure_ascii=False, separators=(",", ":")) for t in trials]
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl") as f:
        f.write("\n".join(lines) + "\n")
        f.flush()
        out = subprocess.run([a.lean, f.name], capture_output=True, check=True).stdout.decode().splitlines()
    assert len(out) == len(lines)
    answers = [json.loads(l) for l in out]
    run = dict(zip(files, answers))
    outcomes = collections.Counter()

    for name, want in examples.items():
        data, o = files[name].read_bytes(), run[name]
        doc = json.loads(data)
        c.check("file digest", name, want["sha256"], hashlib.sha256(data).hexdigest())
        c.check("file size", name, want["bytes"], len(data))
        c.check("grant", name, want["grant"], [doc["grant"]["W"], doc["grant"]["C"]])
        c.check("profile", name, want["profile"], doc["context"]["descriptors"]["profile"])
        outcomes[f"{want['profile']} {want['outcome']}"] += outcome(o) == want["outcome"]
        c.check("outcome", name, want["outcome"], outcome(o))
        if want["outcome"] == "pre-entry":
            cause, operation = want["evidence"].split(" ")[0].split("/")[1], want["evidence"].split(" ")[2]
            c.check("refusal", name, "pre-entry: " + cause, o.get("error"))
            c.skipped.append(f"{name}: Lean names the cause, not the operation {operation} or its place")
        c.check("paid", name, want["paid"], total(o.get("events", [])))
        c.check("linked", name, want["linked"], sample(o))
        x = o.get("end", {})
        found = {k: x[k] for k in ("definition", "arguments")} | {"held": []} if x.get("kind") == "failure" \
            else x.get("result")
        c.check("result", name, result(want["result"]), found)
        if "S_interval" in want:
            c.check("possible widths", name, want["S_interval"], x.get("possible_widths"))

    status = {"W": "work", "C": "construction"}
    for name, want in derived.items():
        o = run[name]
        if "error" in o:
            c.differ.append(f"{name}: Lean refuses: {o['error']}")
            continue
        doc = json.loads(files[name].read_bytes())
        c.check("grant", name, want["grant"], [doc["grant"]["W"], doc["grant"]["C"]])
        outcomes[f"a3b-pair derived {want['status']}"] += outcome(o) == status.get(want["status"], want["status"])
        c.check("outcome", name, status.get(want["status"], want["status"]), outcome(o))
        # the count of a cut run includes the refused event
        c.check("count of events", name, want["count"], len(o["events"]) + (o["end"]["kind"] == "cut"))
        c.check("paid", name, want["paid"], total(o["events"]))
        c.check("linked", name, want["linked"], sample(o))
        c.check("result", name, result(want["result"]), o["end"].get("result"))
        row, site, request, prefix = final(o)
        last = want["last"]
        c.check("last row", name, last["row"], row)
        c.check("last site", name, last["site"], site)
        c.check("last request", name, last["request"], request)
        c.check("last prefix", name, last["prefix"], prefix)
        c.check("axis", name, status.get(last["axis"]), o["end"].get("axis"))

    for group, want in index["witnesses"].items():
        for name in want["starts"].values():
            row, _, request, prefix = final(run[name])
            c.check("witness row", name, want["row"], row)
            c.check("witness prefix", name, want["prefix"], prefix)
            if request[1] is None and "possible_widths" in run[name]["end"]:  # only widths are known
                lo, hi = run[name]["end"]["possible_widths"]
                c.check("witness work", name, want["full_request"][0], request[0])
                c.check("witness construction in the interval", name, True, lo <= want["full_request"][1] <= hi)
            else:
                c.check("witness request", name, want["full_request"], request)

    for row, (short, paid) in index["unit_short_and_paid"].items():
        c.check("unit row refused", short, row, run[short]["end"].get("row"))
        c.check("unit row paid", paid, True, any(e["row"] == row for e in run[paid]["events"]))
    for name, rows in index["gap_coverage"].items():
        # ["swap", "row / row"] names two rows, of which the start reaches one
        for wanted in {tuple(m.split(" / ")) if r == "swap" else (r,) for r, m in rows}:
            c.check("gap row reached", name, True, any(e["row"] in wanted for e in run[name]["events"]))

    # A price higher by one turns a return into a refusal: nothing may be left. A price lower by one turns
    # a refusal into a return: exactly one may be missing.
    other = 0
    for group, axis, delta, name, words in index["unit_perturbations"]["cases"]:
        o = run[name]
        if words == "refusal instead of return" and delta == 1:
            c.check("one more is refused", name, (True, 0), (o["end"]["kind"] == "return", o["balances"][axis]))
        elif words == "return instead of refusal" and delta == -1:
            c.check("one less is paid", name, (["work", "construction"][axis], 1),
                    (o["end"].get("axis"), o["end"].get("deficits", [None, None])[axis]))
        else:
            other += 1
    c.skipped.append(f"unit_perturbations: {other} cases \"first different request or funded prefix\", "
                     "which speak of a changed evaluator")
    c.skipped.append("suffix: about the comparer's records of open subjects, which the model leaves out")
    c.skipped.append("gap_coverage: the named mutants are not run, only the row is looked up")

    for t, o in zip(trials, answers[len(files):]):
        name = t["offer"]["start"]
        if "terminal_stop" not in t:
            cause = json.loads(t["expected_line"])["report"]["cause"]
            found = o["error"].removeprefix("pre-entry: ") if "error" in o else (o["linked"].get("refused") or [None])[0]
            c.check(f"byte-cases report ({t['observer']})", name, cause, found)
            continue
        x, stop = o.get("end", {}), t["terminal_stop"]
        c.check("byte-cases interruption", name,
                [stop[k] for k in ("after", "cause", "definition", "occurrence", "visit", "committed_pair",
                                   "outstanding_at_stop", "committed_prefix")],
                [x.get(k) for k in ("after", "cause", "definition", "occurrence", "visit", "committed",
                                    "outstanding")] + [len(o.get("events", []))])
        shown = json.loads(t["expected_projection_line"])["projection"]
        c.check("byte-cases sample", name, [shown["selected_debit"], shown["available"]], sample(o))

    print(f"{len(examples)} indexed examples, {len(derived)} derived files, {len(trials)} trials of byte-cases.json")
    print("agreements by outcome:")
    for k, n in sorted(outcomes.items()):
        print(f"  {n:5} {k}")
    print("agreements by kind of check:")
    for k, n in sorted(c.agree.items()):
        print(f"  {n:5} {k}")
    print(f"differences: {len(c.differ)}")
    for d in c.differ:
        print("  " + d)
    print("skipped:")
    for d in c.skipped:
        print("  " + d)
    empty = [k for k, n in outcomes.items() if not n]
    for k in empty:
        print("never agreed: " + k)
    if a.summary:
        Path(a.summary).write_text(json.dumps(
            {"examples": len(examples), "derived": len(derived), "trials": len(trials), "outcomes": dict(outcomes),
             "agreements": dict(c.agree), "differences": c.differ, "skipped": c.skipped,
             "checks_sha256": hashlib.sha256((a.directory / "checks.json").read_bytes()).hexdigest(),
             "lean": (HERE.parent / "lean-toolchain").read_text().strip()},
            indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if c.differ or empty else 0


if __name__ == "__main__":
    sys.exit(main())
