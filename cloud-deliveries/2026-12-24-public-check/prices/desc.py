"""Do the seventeen rows of descriptor.json give the numbers that model.py takes from the page? Run in the root of the repository."""
import json, sys
import model as M
d = json.load(open("compiler/m2/editions/E4/descriptor.json")); rows = d["rows"]; bits = M.bits; n = bad = 0
print(len(rows), "rows", {k: v["steps"] for k, v in rows.items()}, d["row_count"], len(d["forms"]))
for op in ("mul", "divmod", "shl", "shr", "and", "or", "xor"):
    for x in range(40):
        for y in range(40):
            q = M.price(op, x, y); r = rows[q["row"]]; a, b = q["a"], q["b"]
            env = dict(a=a, b=b, x=x, y=y, m=max(a, b), u=2 ** b - 1, l=0 if b == 1 else 2 ** (b - 1), bits=bits, max=max, min=min)
            got = []
            for k in ("R", "p", "T", "gamma", "work", "c"): env[k] = eval(r[k], env); got.append(env[k])
            n += 1
            if got != [q[k] for k in ("R", "p", "T", "g", "w", "c")]:
                bad += 1
                if bad < 4: print("DIFFERENT", op, x, y, got, q, r)
print("pairs", n, "different", bad); sys.exit(bool(bad))
