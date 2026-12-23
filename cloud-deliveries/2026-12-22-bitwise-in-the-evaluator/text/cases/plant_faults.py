"""Plant one fault at a time in a copy of rows.py or evaluate.py and see check_random.py notice it. Run: python3 -B plant_faults.py SCRATCH"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PLANTS = [
    ("rows.py", "mul: one column short", "gamma=2 * (a * b + R)", "gamma=2 * (a * b + R) - 2"),
    ("rows.py", "division: a rounds", "2 * K * (3 * B + 1)", "2 * a * (3 * B + 1)"),
    ("rows.py", "division: no tuple cells", "+ 2 * b + 3,", "+ 2 * b,"),
    ("rows.py", "division: short at equal widths", "        if a < b:\n            q.update(route=\"divmod.short\"", "        if a <= b:\n            q.update(route=\"divmod.short\""),
    ("rows.py", "division: S from 4", "interval(5, R))", "interval(4, R - 1))"),
    ("rows.py", "shl: p of the other rows", "p = bits(2 * (R + 2))", "p = bits(2 * (a + b + 2))"),
    ("rows.py", "shl: certificate one late", "if b >= bits(W) + 2:", "if b >= bits(W) + 3:"),
    ("rows.py", "shl: the point left out", '{"kind": "point-interval", "lower": 1 + least, "point": 1, "upper": R}', "interval(1 + least, R)"),
    ("rows.py", "shr: p of the other rows", "p = bits(2 * (a + 2))", "p = bits(2 * (a + b + 2))"),
    ("rows.py", "shr: far row one early", "if b > bits(a):", "if b >= bits(a):"),
    ("rows.py", "and: R is the longer", 'R = min(a, b) if op == "and" else m\n        S', "R = m\n        S"),
    ("rows.py", "xor: S up to a", "interval(1, max(1, a - 1))))\n", "interval(1, a)))\n"),
    ("rows.py", "D: pieces that share 0 stay two", "    if lower == 0:                                     # the point is then 0 too: one piece\n        return interval(0, upper)\n", ""),
    ("rows.py", "D: not cut off at 0", "    return max(0, s - C)\n\n\ndef image", "    return abs(s - C)\n\n\ndef image"),
    ("rows.py", "division: subtract also at quotient 0", '"subtract")] if x >= y else [])', '"subtract")])'),
    ("rows.py", "division: compare upwards", '(2, b - 1, 0, "compare")', '(2, 0, b - 1, "compare")'),
    ("rows.py", "shr: copy from 0", '[(1, y, a - 1, "copy")]', '[(1, 0, a - 1, "copy")]'),
    ("rows.py", "bitwise: sized down to 0", 'min(top, n) - 1, c - 1, "column")', 'min(top, n) - 1, 0, "column")'),
    ("rows.py", "mul: a zero product tells the whole widths", 'if op == "mul" and not size:', "if False:"),
    ("rows.py", "mul: the size pass stops at column c-1 too", 'if op == "mul" and not size:', 'if op == "mul":'),
    ("rows.py", "shl of zero is as wide as the amount", "return a + y if x else 1", "return a + y"),
    ("evaluate.py", "a value formed before keeps its name", "        self.formed += 1\n", "        for k, v in self.content.items():\n            if v == body and k.startswith('[\"formed\"'):\n                return json.loads(k), {}\n        self.formed += 1\n"),
    ("evaluate.py", "a formed zero has the fixed name", "        self.formed += 1\n", "        if not self.E3 and body == (\"natural\", 0):\n            self.put(ZERO, body)\n            return ZERO, {}\n        self.formed += 1\n"),
    ("evaluate.py", "the tuple is named first", "            slots = [self.form((\"natural\", v))[0] for v in (q, r)]", "            slots = [self.form((\"natural\", v))[0] for v in (r, q)][::-1]"),
    ("evaluate.py", "the zero of n / 0 takes a name", "            slots = [ZERO, got[0].ref]", "            slots = [self.form((\"natural\", 0))[0], got[0].ref]"),
    ("evaluate.py", "work stop reported last", 'refuse("PairCheck", "work" if w > W else "construction"', 'refuse("PairCheck", "construction" if c > C else "work"'),
    ("evaluate.py", "no ranges in Stage", 'return self.number(v, ref, digit_ranges=self.digit_ranges(op, x, y, got, "Stage")), ref', "return self.number(v, ref), ref"),
    ("evaluate.py", "far shift with a size pass", 'if q.get("headers"):\n                return c, None', "if False:\n                return c, None"),
    ("evaluate.py", "interned is back", '{"interned": False} if self.E3 else {}', '{"interned": False}'),
    ("evaluate.py", "a refused work-only event pays", "if debit:\n                self.W", "if debit or phase == 'WorkCheck':\n                debit = debit or [1, 0]\n                self.W"),
]


def one(job):
    n, (name, title, old, new) = job
    home = Path(sys.argv[1]) / ("plant%d" % n)
    shutil.rmtree(home, ignore_errors=True)
    for d in ("cases", "members"):
        (home / d).mkdir(parents=True)
        for f in (HERE.parent / d).glob("*.py"):
            shutil.copy(f, home / d)
    path = home / "cases" / name
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        return title, "THE TEXT TO REPLACE IS THERE %d TIMES" % text.count(old)
    path.write_text(text.replace(old, new), encoding="utf-8")
    p = subprocess.run([sys.executable, "-B", "check_random.py", "24", "7"], cwd=home / "cases", capture_output=True, text=True)
    shutil.rmtree(home)
    said = [x for x in p.stderr.splitlines() if "Error" in x or "Fault" in x or "start " in x]
    return title, "noticed: " + said[-1][:150] if p.returncode and said else "FAILED WITHOUT A REASON" if p.returncode else "MISSED"


def main():
    with ThreadPoolExecutor(3) as pool:
        out = list(pool.map(one, enumerate([("rows.py", "nothing changed", "def bits(x):", "def bits(x):")] + PLANTS)))
    for n, (title, verdict) in enumerate(out):
        print("%-42s %s" % (title, "passes" if not n and verdict == "MISSED" else verdict))
    print("%d planted, %d noticed; the unchanged text passes: %s" % (len(PLANTS), sum(v.startswith("noticed") for _, v in out[1:]), out[0][1] == "MISSED"))


if __name__ == "__main__":
    main()
