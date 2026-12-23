"""What the record of one event costs beside its number work. Run: python3 -B record.py FOLDER

1. Bytes. One entry of a list of digits, in the spelling of reference/ocaml for batch 8 and of a1_bit for E3, against the 4,000,000 bytes that
   a1_records.c allows one record: from which width on would an event that lists each digit end the run?
2. Time. m1_nat_decimal, with which a1_records.c writes a result, twice for each committed event.
"""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "check"), str(HERE.parent / "cases")]
import build
import pages

LIMIT = 4000000


def entry(index, sweep):
    return len('{"digit":1,"index":%d,"position":1,"reference":"v10"%s},' % (index, ',"sweep":"%s"' % sweep if sweep else ""))


def listed(op, a, b):
    """Bytes of the lists of digits for the widths a, b, all digits 1: the longest list for xor, too. add lists the size pass alone, division lists also Stage and Commit."""
    if op == "add":
        return sum(entry(i, "") for i in range(a)) + sum(entry(i, "") for i in range(b))
    total = lambda ranges: sum(r["times"] * sum(entry(i, r["sweep"]) for i in range(min(r["first"], r["last"]), max(r["first"], r["last"]) + 1)) for r in ranges)
    size, emission = pages.reads(op, 2 ** a - 1, 2 ** b - 1)
    return total(size) + (2 * total(emission) if op == "divmod" else 0)


def widest(op, shape):
    lo, hi = 1, 2
    while listed(op, *shape(hi)) <= LIMIT:
        lo, hi = hi, 2 * hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if listed(op, *shape(mid)) <= LIMIT else (lo, mid)
    return lo


print("the widest operands whose digits, one by one, fit a record of %d bytes:" % LIMIT)
for op, text, shape in (("mul", "a = b", lambda a: (a, a)), ("divmod", "a = 2b", lambda a: (a, max(1, a // 2))), ("divmod", "a = b", lambda a: (a, a)), ("xor", "x = y", lambda a: (a, a)), ("add", "a = b", lambda a: (a, a))):
    a = widest(op, shape)
    print("  %-7s %-17s %7d digits, %7d bytes" % (op, text, a, listed(op, *shape(a))))
program = build.build(Path(sys.argv[1]) / "decimal", "gcc", ["-O2"], driver="../measure/decimal.c", name="decimal")
sys.stdout.flush()
subprocess.run([str(program)], check=True)
