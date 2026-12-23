"""A run with exactly the work and construction that it needs ends as before. With one unit less it is
cut at the last event that needs the unit.

    LOOM_REFERENCE=PATH python3 -B exact_grant.py [PROGRAMS] [FIRST SEED]

It takes every start document of edition 3 in the repository, and that many random programs for each
profile, without their scheduled stops. A program whose run ends within a grant of 20,000 runs again
with the exact grant (w, c), and with (w - 1, c), (w, c - 1) and (w - 1, c - 1). Where these are cut
follows from the events of the reference's first run. Both evaluators have to give each answer.
"""

import json
import sys
from collections import Counter
from multiprocessing import Pool

from evaluators import EDITION, canonical, reference, rust
from generate import Generator
from starts import elsewhere

ENOUGH = 20_000


def documents():
    """The start documents of the repository, as (where from, document)."""
    checks = json.loads((EDITION / "checks.json").read_bytes())
    files = [wanted["file"] for wanted in checks["examples"].values()]
    files += [f"derived/{name}.json" for name in checks["derived_predictions"]]
    yield from (("E3 folder", json.loads((EDITION / file).read_bytes())) for file in files)
    yield from (("E3 starts elsewhere", json.loads(document)) for _, document in elsewhere())


def with_grant(start, work, construction):
    start["grant"] = {"W": work, "C": construction}
    return canonical(start)


def cut(axis, paid):
    return {"end": "cut", "stop": {"axis": axis}, "paid": paid}


def judge(job):
    """The kind of the program, how each grant ended, and the faults."""
    source, start = job
    if isinstance(start, int):
        start = Generator(start, source).document("s")
    start["context"]["schedule"] = "no-external-interruption"
    # This run only says whether the program ends soon enough. It is no part of the comparison.
    first = rust(with_grant(start, ENOUGH, ENOUGH))
    if first["end"] not in ("returned", "failed"):
        return source, first["end"], [], []
    answer, records = reference(with_grant(start, ENOUGH, ENOUGH))
    work, construction = answer["paid"]
    # What was paid before the last event, and before the last one that needs construction.
    paid = [[0, 0]]
    built = None
    for event in records:
        if event["kind"] == "private-event":
            if event["event_debit"][1]:
                built = paid[-1]
            last = paid[-1]
            paid.append(event["committed_pair"])
    cases = [("the exact grant", work, construction, answer)]
    cases += [("one work less", work - 1, construction, cut("work", last))]
    if construction:
        # If the last event needs both, work is tested first.
        both = cut("work", last) if built is last else cut("construction", built)
        cases += [("one construction less", work, construction - 1, cut("construction", built))]
        cases += [("one less of both", work - 1, construction - 1, both)]
    ends, faults = [], []
    for title, w, c, wanted in cases:
        text = with_grant(start, w, c)
        ours, theirs = rust(text), reference(text)[0]
        ends.append((title, wanted["stop"]["axis"] if wanted["end"] == "cut" else "the same answer"))
        if not ours == wanted == theirs:
            faults.append((title, text.decode(), wanted, ours, theirs))
    return source, "ends", ends, faults


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    jobs = [*documents()]
    jobs += [(profile, seed) for profile in ("a3a-pair", "a3b-pair") for seed in range(first, first + count)]
    programs, runs, faults = Counter(), Counter(), []
    with Pool() as pool:
        for source, kind, ends, wrong in pool.imap_unordered(judge, jobs, chunksize=4):
            programs[source, kind] += 1
            runs.update((source, *end) for end in ends)
            faults += wrong
    print("Programs, by how they end with a grant of 20,000. Those that end are tested:")
    for (source, kind), number in sorted(programs.items()):
        print(f"{number:7}  {source:20}  {kind}")
    print("Runs with a grant made from what the program paid, each on both evaluators:")
    for (source, title, end), number in sorted(runs.items()):
        print(f"{number:7}  {source:20}  {title:22}  {'cut for ' * (end != 'the same answer')}{end}")
    print("Faults:", len(faults))
    for title, text, wanted, ours, theirs in faults[:6]:
        print(f"  {title}: {text[:300]}\n    wanted     {wanted}\n    here       {ours}\n    reference  {theirs}")
    sources = {source for source, _ in programs}
    enough = all(runs[source, "the exact grant", "the same answer"] >= 100 for source in sources) and len(sources) == 4
    sys.exit(1 if faults or not enough else 0)


if __name__ == "__main__":
    main()
