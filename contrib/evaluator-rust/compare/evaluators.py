"""Runs the two evaluators and puts their answers in one form.

An answer is a dictionary. `end` says how the start document fared:

    returned, failed, cut, interrupted   the run was entered, and `paid` is [work, construction]
    pre-entry                            the one ground against entry, in `report`
    refused                              no run and no report, for the reason in `why`
    no answer                            an evaluator stopped at a limit of its own

Two answers agree when the dictionaries are equal. A refusal by the reader also has the `byte` and
the `pointer` that the message names.
"""

import json
import os
import re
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
# Seconds before a run counts as having no answer.
PATIENCE = 60


def canonical(value):
    """The bytes of a value in the edition's convention: sorted names, no spaces, UTF-8."""
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return text.encode()


def execute(command, document):
    try:
        return subprocess.run(command, input=document, capture_output=True, timeout=PATIENCE)
    except subprocess.TimeoutExpired:
        why = f"no end within {PATIENCE} seconds".encode()
        return subprocess.CompletedProcess(command, "timeout", b"", why)


def rust(document, linked=False, options=()):
    run = execute([RUST, *(["--linked-exact"] if linked else []), *options], document)
    if run.returncode == 2 and not run.stdout:
        why, _, text = run.stderr.decode().partition(": ")
        return refused(why, text, r'at byte (\d+), pointer "(.*)"\n')
    if run.returncode != 0:
        return {"end": "no answer", "why": f"exit {run.returncode}: {run.stderr[-300:]!r}"}
    answer = json.loads(run.stdout)
    if run.stdout != canonical(answer) + b"\n" or run.stderr:
        raise ValueError(f"not one canonical line: {run.stdout[:300]!r} {run.stderr[:300]!r}")
    if "paid" in answer:
        answer["paid"] = [answer["paid"]["work"], answer["paid"]["construction"]]
    return answer


def key(document):
    """The batch and the start of the document. The reference wants them on its command line."""
    try:
        start = json.loads(document)
        return f"{start['batch']}/{start['start']}".encode()
    except (ValueError, LookupError, TypeError):
        return b"unreadable/document"


# How the reference's messages begin, for each kind of refusal. The rest of a message can quote any
# name of the document, so a phrase further on says nothing. Three bounds count as a walk: the one on
# the input, the literals and the different reserved labels, the one on the faults in the reserved
# roots, and the one on the sites of a definition, which edition 3 doesn't have.
KINDS = (
    ("grounds", r"the start has \d+ pre-entry faults; the pages fix no order among them, so no report is defined"),
    ("operand", r"analysis as a live primitive operand at "),
    ("reader", r"start document: "),
    ("walk", r"the walk of the admitted roots reached its bound of 100000 entries at "),
    ("walk", r"the reserved roots have more than 100000 faults, each counted as often as it is reached at "),
    ("walk", r"occurrence walk bound at "),
)


def kind(text):
    """The kind of a refusal by the reference. All that begins differently is a fault of the document."""
    return next((name for name, begins in KINDS if re.match("program: " + begins, text)), "document")


def recorded(program, document, linked=False):
    """The run of an evaluator that writes its event record."""
    observer = "linked-exact" if linked else "ordinary"
    command = [program, key(document), observer, "program-stdin", str(len(document))]
    return execute(command, document)


def rust_records(document, linked=False):
    """The private records of the evaluator in Rust, which are all lines but the last."""
    run = recorded(RUST, document, linked)
    if run.returncode not in (0, 2):
        raise ValueError(f"no record, exit {run.returncode}: {run.stderr[-300:]!r}")
    return [json.loads(line) for line in run.stdout.splitlines()[:-1]]


def reference(document, linked=False):
    """The reference's answer and its private records."""
    run = recorded(REFERENCE, document, linked)
    text = run.stderr.decode()
    if run.returncode == 2 and not run.stdout:
        why = kind(text)
        if why == "grounds":
            return refused(why, text.split("the start has ", 1)[1]), []
        if why == "reader":
            # It writes the empty pointer of the root as <document>.
            return refused(why, text.replace("(<document>)", "()"), r"at byte (\d+) \((.*)\)\n"), []
        return refused(why, text), []
    if run.returncode != 0:
        why = f"exit {run.returncode}: {text[-300:]!r}"
        return {"end": "no answer", "why": why}, []
    records = [json.loads(line) for line in run.stdout.splitlines()]
    last = records.pop()
    if last["kind"] == "pre-entry":
        return {"end": "pre-entry", "report": last["report"]}, []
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
    return answer, records


def refused(why, text, place=""):
    """The kind of refusal is compared, the exact number of grounds, and the place of a fault for the
    reader. The words are not."""
    answer = {"end": "refused", "why": why}
    if why == "grounds":
        answer["count"] = int(text.split()[0])
    if why == "reader":
        byte, pointer = re.search(place + r"\Z", text, re.DOTALL).groups()
        answer |= {"byte": int(byte), "pointer": pointer}
    return answer


def steps(records):
    """How often each kind of step occurs in the reference's records."""
    return Counter(step(record) for record in records)


ROWS = {
    "entry": "top.entry", "literal": "literal.read", "local": "local.read", "call": "call.ordinary",
    "tuple": "tuple.form", "case": "case.form", "add": "add.natural", "sub": "sub.natural",
    "length": "length.tuple",
}


def step(record):
    """A paid event gives its row in the price table, by the name in descriptor.json."""
    if record["kind"] == "private-structure":
        if record["transition"] == "analysis-select":
            return f"analysis: {record['selection']['kind']}"
        if record["transition"] == "rule-selection":
            return f"rules: {record['selection']}"
        return record["transition"]
    event = record["event"]
    if "commit" not in record["terminal"]:
        return f"{event}, not paid"
    for fragment in record["fragments"]:
        if "in_range" in fragment:
            return "get.inside" if fragment["in_range"] else "get.outside"
        if "wrong-kind" in (fragment.get("route"), (record.get("primitive") or {}).get("route")):
            return f"{event}.wrong-kind"
        if event == "compare" and "b8_price" in fragment:
            widths = fragment["b8_price"]["a"], fragment["b8_price"]["b"]
            return "compare.same-width" if widths[0] == widths[1] else "compare.different-width"
    return ROWS[event]
