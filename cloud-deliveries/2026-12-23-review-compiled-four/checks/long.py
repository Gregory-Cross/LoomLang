"""Numbers near and past the longest that a record holds. The evaluator's record is made with the same start; the image must break off with 3 at the line that it can't make."""
import json, sys, rc, grid
sys.set_int_max_str_digits(0)
big = 10**13
def go(name, op, x, y, C=10**9, stop="no-external-interruption", W=big):
    raw = grid.start(op, x, y, W, C, stop); image, _ = rc.build(grid.start(op, 1, 1, 1, 1), "production")
    code, out, err, live, log = rc.run(image, rc.offer(raw, "ordinary"), log=True); L = out.splitlines(); last = json.loads(L[-1]) if L else {}
    print(name, "exit", code, "lines", len(L), "ends whole" if out.endswith(b"\n") else "CUT", last.get("phase") or last.get("projection"), repr(err[:160]), rc.clean(live), "largest request", max(int(l.split()[1]) for l in log[:-1]), "left", log[-1].split()[2], flush=True)
s = lambda after: dict(selection=["d", "n", 1], after=after, cause="t")
N = 1536000
which = sys.argv[1]
if which == "a":
    go("shl fits", "shl", 1, 600000); go("shl 2^21", "shl", 1, 2**21); go("shl 2^24", "shl", 1, 2**24); go("shl 2^40", "shl", 1, 2**40); go("shl 2^40, C short", "shl", 1, 2**40, 5); go("shl 2^40 hold", "shl", 1, 2**40, 2**41, s("hold")); go("shl 2^40 commit", "shl", 1, 2**40, 2**41, s("commit")); go("shl 2^40 C huge", "shl", 1, 2**40, 2**41)
if which == "b":
    x = 2**1000000 - 1; go("mul 2000000 digits", "mul", x, x, W=10**15); go("mul 2000000 digits, hold", "mul", x, x, stop=s("hold"), W=10**15); go("divmod long", "divmod", x, 3, W=10**15); go("divmod short long", "divmod", 3, x); go("divmod zero long", "divmod", x, 0); go("and long", "and", x, x)
