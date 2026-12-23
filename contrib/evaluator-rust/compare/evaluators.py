"""Runs the two evaluators and puts their answers in one form.

An answer is a dictionary. `end` says how the start document fared:

    returned, failed, cut, interrupted   the run was entered, and `paid` is [work, construction]
    pre-entry                            the one ground against entry, in `report`
    refused                              no run and no report, for the reason in `why`
    no answer                            an evaluator stopped at a limit of its own

Two answers agree when the dictionaries are equal.
"""

import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.set_int_max_str_digits(0)
CRATE = Path(__file__).resolve().parent.parent
REPOSITORY = CRATE.parent.parent
EDITION = REPOSITORY / "compiler/m2/editions/E3"
RUST = Path(os.environ.get("LOOM_RUST", CRATE / "target/release/loom-e3"))
REFERENCE = Path(os.environ.get("LOOM_REFERENCE", "evaluator.exe"))
ENTERED = ("returned", "failed", "cut", "interrupted")


def canonical(value):
    """The bytes of a value in the edition's convention: sorted names, no spaces, UTF-8."""
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return text.encode()


def rust(document, linked=False, options=()):
    command = [RUST, *(["--linked-exact"] if linked else []), *options]
    run = subprocess.run(command, input=document, capture_output=True, timeout=600)
    if run.returncode == 2 and not run.stdout:
        why, _, text = run.stderr.decode().partition(": ")
        return refused("document" if why == "reader" else why, text)
    if run.returncode != 0:
        return {"end": "no answer", "why": f"exit {run.returncode}: {run.stderr[-300:]!r}"}
    answer = json.loads(run.stdout)
    if run.stdout != canonical(answer) + b"\n" or run.stderr:
        raise ValueError(f"not one canonical line: {run.stdout[:300]!r} {run.stderr[:300]!r}")
    if "paid" in answer:
        answer["paid"] = [answer["paid"]["work"], answer["paid"]["construction"]]
    return answer


def reference(document, name, linked=False):
    """The reference's answer, and how often each kind of step occurs in its records.

    `name` is the batch and the start of the document, joined by a slash.
    """
    observer = "linked-exact" if linked else "ordinary"
    command = [REFERENCE, name, observer, "program-stdin", str(len(document))]
    run = subprocess.run(command, input=document, capture_output=True, timeout=600)
    text = run.stderr.decode()
    if run.returncode == 2 and not run.stdout:
        if "pre-entry faults" in text:
            return refused("grounds", text.split("the start has ")[1]), Counter()
        if "analysis as a live primitive operand" in text:
            return refused("operand", text), Counter()
        return refused("walk" if "walk" in text else "document", text), Counter()
    if run.returncode != 0:
        why = f"exit {run.returncode}: {text[-300:]!r}"
        return {"end": "no answer", "why": why}, Counter()
    records = [json.loads(line) for line in run.stdout.splitlines()]
    last = records.pop()
    if last["kind"] == "pre-entry":
        return {"end": "pre-entry", "report": last["report"]}, Counter()
    answer = last["projection"]
    if answer.pop("public_actions") != [] or answer.pop("later_readable_state") != {}:
        raise ValueError("the projection has more than edition 3 allows")
    if "result" in answer:
        answer["end"] = "returned"
    elif "failure" in answer:
        answer["end"] = "failed"
    else:
        answer["end"] = "cut" if "axis" in answer["stop"] else "interrupted"
    events = [record for record in records if record["kind"] == "private-event"]
    answer["paid"] = events[-1]["committed_pair"]
    return answer, Counter(step(record) for record in records)


def refused(why, text):
    """Only the kind of refusal is compared, and the exact number of grounds."""
    answer = {"end": "refused", "why": why}
    if why == "grounds":
        answer["count"] = int(text.split()[0])
    return answer


def step(record):
    """What a private record shows, as a short text."""
    if record["kind"] == "private-structure":
        if record["transition"] == "analysis-select":
            return f"analysis: {record['selection']['kind']}"
        if record["transition"] == "rule-selection":
            return f"rules: {record['selection']}"
        return record["transition"]
    kind = record["event"]
    for fragment in record["fragments"]:
        if "in_range" in fragment:
            kind += " inside" if fragment["in_range"] else " outside"
        elif "wrong-kind" in (fragment.get("route"), (record.get("primitive") or {}).get("route")):
            return kind + " of a wrong kind"
    return kind if "commit" in record["terminal"] else kind + " refused or stopped"
