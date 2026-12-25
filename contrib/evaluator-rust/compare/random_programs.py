"""Tests 2 and 3: random programs on both evaluators, with the outcomes counted by kind.

    LOOM_REFERENCE=PATH python3 -B random_programs.py [PROGRAMS] [FIRST SEED]

Makes that many programs for each profile and runs each with both observers. A program counts as
accepted when the reference enters its run. The test fails on any difference, and also when a
profile has fewer than 1000 accepted programs or never pays some row of the price table.
"""

import json
import random
import sys
from collections import Counter
from multiprocessing import Pool

from evaluators import EDITION, ENTERED, reference, rust, steps
from generate import Generator, spell

# Enough for the loops that end. Programs that run without end stop here.
PROBE = 3000


def make(seed, profile, generator=Generator):
    """A document whose grant is often close to what the run needs."""
    document = generator(seed, profile).document("s")
    r = random.Random(f"grant/{profile}/{seed}")
    document["grant"] = {"W": PROBE, "C": PROBE}
    probe = rust(spell(document, r))
    if probe["end"] in ENTERED:
        # The probe only helps to choose a grant. It is no part of the comparison.
        work, construction = probe["paid"]
        if probe["end"] == "cut":
            work = r.randrange(PROBE // 3)
        far = 10 ** r.choice([3, 25])
        work, construction = r.choice(
            [(work + far * (probe["end"] != "cut"), construction + far)] * 4
            + [(work, construction)] * 3
            + [(max(work - 1, 0), construction), (work, max(construction - 1, 0))]
            + [(r.randrange(work + 1), r.randrange(construction + 1))]
        )
        document["grant"] = {"W": work, "C": construction}
    return spell(document, r)


def cases(job):
    """The runs for one program: both observers, and sometimes one more with a stop at the last
    event, where the stop meets the end of the grant or of the run.

    Each case is (title, document, linked-exact or not, the reference's answer, its records).
    """
    seed, profile = job
    document = make(seed, profile)
    for title, linked in (("ordinary", False), ("linked-exact", True)):
        answer, records = reference(document, linked)
        yield title, document, linked, answer, records
        if linked or seed % 3 or answer["end"] not in ENTERED:
            continue
        last = [record for record in records if record["kind"] == "private-event"][-1]
        after = ("before-quote", "hold", "commit")[seed // 3 % 3]
        again = json.loads(document)
        again["context"]["schedule"] = {
            "selection": [last["definition"], last["occurrence"], last["visit"]],
            "after": after,
            "cause": "last",
        }
        stopped = json.dumps(again, ensure_ascii=False).encode()
        yield f"{after} at the last event", stopped, True, *reference(stopped, True)


def compare(job):
    rows, faults, found = [], [], Counter()
    for title, document, linked, theirs, records in cases(job):
        if theirs["end"] == "no answer":
            rows.append((title, "NOT COMPARED: the reference gave no answer"))
            continue
        ours = rust(document, linked)
        rows.append((title, kind(theirs)))
        if ours != theirs:
            faults.append((job, title, ours, theirs))
        if title == "ordinary":
            first, entered, found = document, theirs["end"] in ENTERED, steps(records)
    return job[1], first, entered, rows, found, faults


def kind(answer):
    """The outcome in a few words."""
    end = answer["end"]
    if end == "returned":
        result = answer["result"]
        shape = "a natural" if isinstance(result, int) else "a tuple" if result[0] == "⟨" else "a case"
        return f"returned {shape}"
    if end == "cut":
        return f"cut for {answer['stop']['axis']}"
    if end == "pre-entry":
        return f"report: {answer['report']['cause']}"
    if end == "refused":
        return f"refused: {answer['why']}"
    return end


def main():
    programs = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    outcomes, seen, accepted, faults, documents = Counter(), Counter(), Counter(), [], set()
    jobs = [(first + i, p) for p in ("a3a-pair", "a3b-pair") for i in range(programs)]
    with Pool() as pool:
        for profile, document, entered, rows, found, wrong in pool.imap(compare, jobs, chunksize=8):
            faults += wrong
            if document in documents:
                outcomes[profile, "", "the same document again, not counted"] += 1
                continue
            documents.add(document)
            accepted[profile] += entered
            outcomes.update((profile, title, outcome) for title, outcome in rows)
            seen.update({(profile, step): count for step, count in found.items()})
    for (profile, title, outcome), count in sorted(outcomes.items()):
        print(f"{count:8}  {profile}  {title:30}  {outcome}")
    print("\nSteps in the reference's records, ordinary observer:")
    for (profile, step), count in sorted(seen.items()):
        print(f"{count:8}  {profile}  {step}")
    table = json.loads((EDITION / "descriptor.json").read_bytes())["rows"]
    priced = {row for row, what in table.items() if what["kind"] == "event"}
    unpaid = [(profile, row) for profile in accepted for row in sorted(priced) if not seen[profile, row]]
    print(f"\nPriced rows that each profile pays: {len(priced)} of {len(priced)}" if not unpaid else unpaid)
    print("Different programs that the reference accepts:", dict(accepted))
    print("Differences:", len(faults))
    for (seed, profile), title, ours, theirs in faults[:20]:
        print(f"  {profile} seed {seed}, {title}")
        print(f"    here       {json.dumps(ours, ensure_ascii=False)[:600]}")
        print(f"    reference  {json.dumps(theirs, ensure_ascii=False)[:600]}")
    enough = min(accepted["a3a-pair"], accepted["a3b-pair"]) >= 1000
    if not enough:
        print("TOO FEW ACCEPTED PROGRAMS")
    sys.exit(1 if faults or unpaid or not enough or not priced else 0)


if __name__ == "__main__":
    main()
