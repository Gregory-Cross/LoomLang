"""The room of a definition whose operations name one child twice.  room_chain.py BASE_IMAGE IMAGE [IMAGE…]
Each site of the chain doubles the number of paths, and the branch that holds the chain never runs."""
import subprocess, sys, time
from runner import run, envelope
def chain(n, prof):
    s = {"r": ["case_of", "a", "truth", [[0, "c%d" % n]], "q"], "a": ["literal", "t1"], "q": ["literal", "one"], "c0": ["literal", "one"]}
    for i in range(n): s["c%d" % (i + 1)] = ["prim", "compare", ["c%d" % i] * 2]
    g = dict(W=100, C=100, L=1000000)
    if prof == "a3b-pair": del g["L"]
    return envelope(dict(pool={"one": 1, "t1": ["case", "truth", 2, 1, "one"]}, admissions={"h": "one"}, offered=["h"], grant=g,
        program=dict(entry="main", definitions={"main": dict(parameters=["p"], root="r", sites=s)})), profile=prof)
bad = 0
for n in (4, 20, 22, 40, 1000):
    for k, (im, pr) in enumerate([(sys.argv[1], "a3b-pair")] + [(x, "a4-live") for x in sys.argv[2:]]):
        t = time.time()
        try: r = run(im, chain(n, pr), timeout=3); x = "exit %d, room %s" % (r[0], n + 4 if k else "-"); ok = not k or r[1][-1]["largest_alive"] == n + 4
        except subprocess.TimeoutExpired: x = "no end within 3 s"; ok = False
        bad += not ok; print("chain", n, "image", k, pr, x, "%.2f s" % (time.time() - t), "" if ok else "WRONG", flush=True)
sys.exit(bool(bad))
