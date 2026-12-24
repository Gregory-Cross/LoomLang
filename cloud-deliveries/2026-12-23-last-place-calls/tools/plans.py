"""plans.py TREE FIRST LAST : the printed plan of the programs of draw.py against their meaning, both by the tree's plan_runs.py, which walks the text of the
program step by step without C and compares, at every payment, the record's members and which values every frame holds. Then faults in the steps
of the hand over and in the drivers. One JSON line; exit 1 if a plan differs, or if a fault of a kind is never seen."""
import collections, json, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
TREE = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(Path(__file__).parent), str(TREE / "compiler/m2/development"), str(TREE / "compiler/m2/machine")]
import draw, plan_runs as P                                                                  # noqa: E402
GRANT = 10 ** 9, 10 ** 9
LATE = "a value released after the hand over"  # no payment comes between, so no run can see it. The text's own check, the image's and a guard of the development build do


def faults(plan):
    """Plans with one fault each: a hand over left out or of another site, a release before it left out or after the last read, and a driver with a wrong way."""
    rows, bodies, sizes = plan
    for name, code in bodies.items():
        if type(name) is tuple:
            for site, f in code.items():
                yield "a way calls another definition", (rows, {**bodies, name: {**code, site: next(g for g in bodies if type(g) is int and g != f)}}, sizes)
                yield "a way is missing", (rows, {**bodies, name: {s: g for s, g in code.items() if s != site}}, sizes)
            continue
        for at, (kind, _) in enumerate(code):
            if kind != "hand":
                continue
            change = lambda new: (rows, {**bodies, name: new}, sizes)
            yield "no hand over", change(code[:at] + code[at + 1:])
            tail = max(k for k in range(at) if code[k][1][:1] == ("tail",))
            for k in range(tail + 1, at):
                yield LATE, change(code[:k] + code[k + 1:at + 1] + [code[k]] + code[at + 1:])
                yield "a value never released", change(code[:k] + code[k + 1:])
                yield "a value released before the payment", change(code[:tail] + [code[k], code[tail]] + code[tail + 1:k] + code[k + 1:])


count, wrong, seen = collections.Counter(), [], collections.defaultdict(collections.Counter)
rng = random.Random(5)
for seed in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
    d = draw.make(seed)
    if d["context"]["schedule"] != "no-external-interruption":
        d["context"]["schedule"] = "no-external-interruption"
    plan = P.read_plan(P.emitted(d))
    first = P.first_events(d, 250)
    if first.axis == "long":
        count["over 250 events, left out"] += 1
        continue
    runs = [(g, P.Meaning(d, g)) for g in P.grants(rng, first, GRANT)]
    for g, meaning in runs:
        found = P.judged(plan, d, g, meaning)
        count["runs"] += 1; count["events"] += len(meaning.events); count["handed over"] += meaning.handed
        if found:
            wrong.append([seed, g, found])
    if seed % 4 == 0:
        walked = P.Plan(plan, d, runs[0][0]).walked
        for name, bad in rng.sample(list(faults(plan)), min(12, len(list(faults(plan))))):
            kinds = set()
            for g, meaning in runs:
                try:
                    kinds.add((P.judged(bad, d, g, meaning) or "nothing").split(":")[0])
                except (LookupError, ValueError, TypeError):
                    kinds.add("fault")
            seen[name][next(k for k in ("fault", "record", "cells", "nothing") if k in kinds)] += 1
print(json.dumps(dict(programs=int(sys.argv[3]) - int(sys.argv[2]) + 1, **count, wrong=wrong[:5], faults=seen)))
sys.exit(bool(wrong) or any(set(x) == {"nothing"} for k, x in seen.items() if k != LATE))
