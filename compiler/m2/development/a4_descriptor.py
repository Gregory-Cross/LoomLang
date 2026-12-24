"""The formulas of editions/E4/descriptor.json, worked out for all operands below 64, against the prices of plan_runs.py and against counting.
python -B a4_descriptor.py     about five seconds, nothing is built or written

For each row of two numbers: work and construction are those that plan_runs.py pays, R covers the construction, and the set S of the possible
constructions is exactly what occurs, but for 7 in a division of widths 3 and 2 (E4-b). plan_runs.py has its prices from the page and was held against
the evaluator. The twins are descriptors with one formula changed. Each must be seen."""
import copy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import plan_runs

SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
TWINS = [("divmod.short", "gamma", "2*R"), ("divmod.funded", "T", "b+8*p"), ("shr.natural", "p", "bits(2*(a+b+2))"), ("or.natural", "gamma", "2*(m+1)"), ("mul.natural", "R", "a+b-1"), ("shl.natural", "gamma", "b+1+R"), ("shl.zero", "gamma", "2"),
         ("and.natural", "p", "bits(2*(a+b+1))"), ("divmod.zero", "gamma", "0"), ("divmod.funded", "S", [["b=1", "interval", "a+4", "a+4"], ["else", "interval", "5", "R"]]), ("xor.natural", "S", [["a!=b", "set", "m"], ["else", "interval", "1", "a"]])]


def bits(n):
    return max(1, n.bit_length())


def value(text, names):
    return eval(text, {"__builtins__": {}, "bits": bits, "max": max, "min": min}, names)


def possible(cases, names):
    """The first case that fits: its numbers."""
    for condition, kind, *ends in cases:
        if condition in ("else", "always") or value(condition.replace(">=", "≥").replace("<=", "≤").replace("!=", "≠").replace("=", "==").replace("≥", ">=").replace("≤", "<=").replace("≠", "!=").replace("a==b>=2", "a==b and b>=2"), names):
            n = [value(e, names) for e in ends]
            return set(n) if kind == "set" else set(range(n[0], n[1] + 1)) if kind == "interval" else {n[0], *range(n[1], n[2] + 1)}


def wrong(d, top=64):
    """The first differences, each as a sentence."""
    out, seen = [], {}
    for op in SEVEN:
        for x in range(top):
            for y in range(top):
                a, b = bits(x), bits(y)
                row = op + (".zero" if op == "shl" and x == 0 else ".natural" if op != "divmod" else ".zero" if y == 0 else ".short" if a < b else ".funded")
                names = dict(x=x, y=y, a=a, b=b, m=max(a, b), u=2 ** b - 1, l=0 if b == 1 else 2 ** (b - 1))
                for member in ("p", "R", "T", "gamma", "work", "c"):
                    if member == "p" and op == "shl":  # its p comes from R
                        names["R"] = value(d["rows"][row]["R"], names)
                    names[member] = value(d["rows"][row][member], names)
                paid = plan_runs.price(op, [x, y], None)[:2]
                if paid != (names["work"], names["c"]) or names["c"] > names["R"]:
                    out.append("%s, %d and %d: %s in the descriptor, %s paid" % (row, x, y, (names["work"], names["c"]), paid))
                if row in d["widths"]["S"]:
                    seen.setdefault((row, a, b), (possible(d["widths"]["S"][row], names), set()))[1].add(names["c"])
    for (row, a, b), (told, occur) in seen.items():
        if told - occur != ({7} if (row, a, b) == ("divmod.funded", 3, 2) else set()) or occur - told:
            out.append("%s, widths %d and %d: S has %s, and %s occur" % (row, a, b, sorted(told), sorted(occur)))
    return out


def main():
    d = json.loads((HERE.parent / "editions/E4/descriptor.json").read_text(encoding="utf-8"))
    failed = wrong(d)[:5]
    for row, member, text in TWINS:
        twin = copy.deepcopy(d)
        place, key = (twin["widths"]["S"], row) if member == "S" else (twin["rows"][row], member)
        if place[key] == text:
            failed.append("the twin %s %s changes nothing" % (row, member))
        place[key] = text
        if not wrong(twin, 32):
            failed.append("the twin %s %s isn't seen" % (row, member))
    print(json.dumps(dict(rows=10, twins=len(TWINS), failed=failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
