"""The longest number whose lines still fit into 4,000,000 bytes, found with the first tree, and its neighbours in both trees. One shl by the input."""
import copy, json, os, sys; sys.path.insert(0, os.environ["S"] + "/t"); from turn import *
d = json.loads((S/"full/docs/start/first.json").read_bytes()); d["context"]["descriptors"]["profile"] = "a4-pair"; d["pool"] = {"n": 5, "one": 1}; d["admissions"] = {d["offered"][0]: "n"}; d["grant"] = {"W": 10**12, "C": 10**12}
d["program"] = {"entry": "d", "definitions": {"d": {"parameters": ["x"], "root": "s", "sites": {"s": ["prim", "shl", ["o", "k"]], "o": ["literal", "one"], "k": ["local", "d.x"]}}}}; d["selection"] = ["d", "s", 1]
def raw(n): e = copy.deepcopy(d); e["pool"]["n"] = n; return json.dumps(e, separators=(",", ":")).encode()
if sys.argv[1] == "list": (S/"starts/longest").mkdir(exist_ok=True); (S/"starts/longest/0.json").write_bytes(raw(5)); (S/"starts/longest.tsv").write_text("shl\t%s\n" % (S/"starts/longest/0.json")); sys.exit()
P = [S/"exe"/("%s-gcc-longest" % t)/"0/program" for t in ("base", "once")]
from same import run as go
off = lambda n: a1_emit.prepare(raw(n), "ordinary")[1]
if sys.argv[1] == "find":
    # the length of the longest line for a small shift, then by arithmetic: two times the binary and two times the decimal digits, and the numbers in it that grow
    import re, math
    def longest(n): return max(len(x) + 1 for x in run(P[0], off(n))[1].split(b"\n"))
    small = 100003; k = longest(small) - 2 * (small + 1) - 2 * (int(small * math.log10(2)) + 1); size = lambda n: k + 2 * (n + 1) + 2 * (int(n * math.log10(2)) + 1); n = 1500000
    while size(n + 1) <= 4000000: n += 1
    print("foretold, if no other number in the line had grown:", n); (S/"starts/longest/at").write_text(str(n))
else:
    at = int((S/"starts/longest/at").read_text()); n = at + int(sys.argv[1]); a, b = (go(p, off(n)) for p in P); print(n, a[0], a[4], a[2], "same" if a == b else "DIFFERENT %s" % (b,))
