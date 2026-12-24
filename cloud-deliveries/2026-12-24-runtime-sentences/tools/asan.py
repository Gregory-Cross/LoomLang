import sys; from base import *

b = Bench(TREE, WORK / "asan", flags=["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-g"], last=["-fsanitize=address,undefined"])
d = json.loads((TEXTS / "sum.json").read_text()); d["grant"]["W"] = 2
for n in (4, 5):
    p = b.image(d, change=lambda t: t.replace("size_t i=4;i-->0;", "size_t i=%d;i-->0;" % n), single=False)
    code, out, err, _, _ = b.run(p, d); print("sweep from", n, "exit", code, [l for l in err.splitlines() if "ERROR" in l or "runtime error" in l or "READ" in l or "#0" in l][:3])
