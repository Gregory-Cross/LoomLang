"""Are the faults of certify/test_certify.py faults? Each text is compiled and run at 60 to 100 starts of its program, with both observers.
python wrong.py DELIVERIES   (for the contributor's checker, which is asked too)"""
import json, random, sys
from pathlib import Path
import lab, mutants
sys.path.insert(0, str(lab.HERE.parent / "certify"))
sys.path.append(str(Path(sys.argv.pop(1)) / "0449"))
import certify, test_certify as T
import importlib.util
spec = importlib.util.spec_from_file_location("theirs", sys.path[-1] + "/checker.py")
theirs = importlib.util.module_from_spec(spec); spec.loader.exec_module(theirs)


def starts(program):
    """Plain runs at eight values, a cut of the work at each of the first 40 units, and stops at each boundary of each site at visits 1 and 2."""
    for v in (0, 1, 2, 3, 5, 12, 70):
        yield f"value {v}", program(v)
    for w in range(0, 40, 2):
        yield f"work {w}", program(2, W=w)
    for c in range(0, 6, 2):
        yield f"construction {c}", program(2, C=c)
    base, r = program(2), random.Random(1)
    sites = [(f, o) for f, x in base["program"]["definitions"].items() for o, s in x["sites"].items() if s[0] not in ("let", "case_of")]
    for f, o in r.sample(sites, min(9, len(sites))):
        for visit in (1, 2):
            for after in ("before-quote", "hold", "commit"):
                yield f"stop {after} {f}.{o} {visit}", program(2, stop=dict(selection=[f, o, visit], after=after, cause="timer"), select=[f, o, visit])


def one(job):
    kind, n = job
    name, program, change = (T.WRONG if kind == "wrong" else T.HARMLESS)[n][:3]
    c = plain = change(T.text(program)).encode()
    said = certify.check(program(), c)[0], theirs.check(program(), c)[0]
    seen = {}
    total = 0
    for where, d in starts(program):
        total += 1
        c = change(T.text(program, value=int(where.split()[1]))).encode() if where.startswith("value") else plain  # the admissions are in the subject's digest
        for o, v in lab.judge(lab.raw(d), c).items():
            seen.setdefault((o, v), []).append(where)
    return kind, name, program.__name__, said, total, seen


if __name__ == "__main__":
    jobs = [("wrong", n) for n in range(len(T.WRONG))] + [("harmless", n) for n in range(len(T.HARMLESS))]
    with lab.pool() as p:
        for kind, name, program, said, total, seen in p.map(one, jobs):
            print(f"{kind}: {name} [{program}] certify {'accepts' if said[0] else 'refuses'}, contributor's {'accepts' if said[1] else 'refuses'}, {total} starts")
            for (o, v), where in sorted(seen.items()):
                if v == "equal" and len(where) == total:
                    print(f"    {o}: all equal")
                else:
                    print(f"    {o}: {v} {len(where)}, e.g. {'; '.join(where[:3])}")
