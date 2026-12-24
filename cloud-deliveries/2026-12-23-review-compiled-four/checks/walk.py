"""An offered value whose entries are reached on more than 100,000 paths: a limit of the image. What is its exit?"""
import json, rc, grid
d = json.loads(grid.start("mul", 2, 3, 1000, 100)); 
for k in (15, 17):
    p = dict(d["pool"]); p["t0"] = ["tuple", []]
    for i in range(1, k + 1): p[f"t{i}"] = ["tuple", [f"t{i-1}", f"t{i-1}"]]
    p["in"] = ["tuple", [f"t{k}", "k1"]]; raw = json.dumps({**d, "pool": p}, separators=(",", ":")).encode(); image, _ = rc.build(grid.start("mul", 1, 1, 1, 1))
    a, b = rc.run(image, rc.offer(raw, "ordinary")), rc.evaluator(raw, "ordinary"); print("2 to the", k, "image", a[0], len(a[1]), repr(a[2][:120]), "| evaluator", b[0], len(b[1]), repr(b[2][:160]), a[1] == b[1])
