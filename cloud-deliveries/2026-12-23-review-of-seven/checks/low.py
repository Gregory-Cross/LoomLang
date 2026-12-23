"""low.py IMAGE : IMAGE is a build of both patches in which only digits_bound is 40. Which end comes first, for all seven, with a result of
41 digits (mul, shl) or with operands of 45 digits (the others, whose results never exceed the operands)."""
import json, sys
from cross import ask, row
from wide import doc
bad = 0; no = "no-external-interruption"; H = lambda a: dict(selection=["d", "r", 1], after=a, cause="k"); n = 2 ** 45 - 1
for op, x, y in [("mul", 2 ** 20 + 1, 2 ** 20 + 3), ("shl", 3, 39), ("shr", n, 2), ("and", n, n - 2), ("or", n, 5), ("xor", n, 6), ("divmod", n, 1), ("divmod", 5, n), ("divmod", n, 0)]:
    w, c, v, k = row(op, x, y, 10 ** 9); over = op in ("mul", "shl")
    for name, W, C, sch, want in [("paid", w, c, no, 4 if over else "result"), ("work one short", w - 1, c, no, "work"), ("construction one short", w, c - 1, no, "construction"), ("before-quote", w, c, H("before-quote"), "k"), ("hold", w, c, H("hold"), "k"), ("commit", w, c, H("commit"), 4 if over else "k")]:
        d = doc(0, op, x, y); d["grant"] = dict(W=W + 3, C=C); d["context"]["schedule"] = sch
        if y == 0: d["pool"]["y"] = 0
        code, out, err = ask(sys.argv[1], d, "ordinary"); got = code if code else (lambda p: "result" if "result" in p else [*p["stop"].values()][0])(json.loads(out.splitlines()[-1])["projection"])
        ok = got == want and (not code or (out.count(b"\n") == 3 and b"limit of this build" in err)); bad += not ok; print("%-7s %-23s ends with %s%s" % (op, name, "exit 4" if got == 4 else got, "" if ok else "   WRONG, not " + str(want)))
print("wrong", bad); sys.exit(bool(bad))
