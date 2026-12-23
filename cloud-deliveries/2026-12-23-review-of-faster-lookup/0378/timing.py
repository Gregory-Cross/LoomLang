"""Own measurement of the gain. usage: timing.py ROUNDS SIZE IMAGE...     wall time of the process with its start, lowest of ROUNDS rounds, the images taking turns; ms.
Each family has SIZE of the thing it is about. "stop" ends right after entry, so it is nearly the document check alone; "whole" runs to its end.
The outputs of all images are compared in every run."""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import corners
L = lambda k="k1": ["literal", k]; D = corners.D
def families(n):
    f = {}
    s = {}
    for j in range(n): s["l%d" % j] = ["let", "i%d" % j, "l%d" % (j + 1) if j < n - 1 else "z"]; s["i%d" % j] = ["local", "d.l%d" % (j - 1)] if j else L()
    s["z"] = ["local", "d.l%d" % (n - 1)]; f["chain of let"] = {"d": D("l0", s)}, {}
    f["one wide tuple"] = {"d": D("r", {"r": ["length", "t"], "t": ["tuple", ["m%d" % j for j in range(n)]], **{"m%d" % j: L() for j in range(n)}})}, {}
    f["many definitions, chain of calls"] = {"d": D("r", {"r": ["call", "f0", ["a"]], "a": L()}), **{"f%d" % j: D("r", {"r": ["call", "f%d" % (j + 1), ["a"]], "a": ["local", "f%d.p" % j]} if j < min(n, 200) - 1 else {"r": ["local", "f%d.p" % j]}) for j in range(min(n, 200))},
        **{"g%d" % j: D("r", {"r": ["call", "f0", ["a"]], "a": ["local", "g%d.p" % j]}) for j in range(max(0, n - 200))}}, {}
    f["each definition calls the next"] = {"d": D("r", {"r": ["call", "g0", ["a"]], "a": L()}), **{"g%d" % j: D("r", {"r": ["call", "g%d" % (j + 1), ["a"]], "a": ["local", "g%d.p" % j]} if j < n - 1 else {"r": ["local", "g%d.p" % j]}) for j in range(n)}}, {}
    f["many rules"] = {"d": D("r", {"r": ["call", "f", ["a"]], "a": L("big")}), "f": dict(parameters=["q"], rules=[dict(patterns=[["con", "wide", j, [["var", "x"]]]], body="u%d" % j) for j in range(n)], sites={"u%d" % j: ["local", "f.r%d.x" % j] for j in range(n)})}, {"big": ["case", "wide", n, n - 1, "k1"]}
    f["many branches"] = {"d": D("r", {"r": ["case_of", "s", "wide", [[j, "b%d" % j] for j in range(n)], None], "s": L("big"), **{"b%d" % j: ["local", "d.r.b%d" % j] for j in range(n)}})}, {"big": ["case", "wide", n, n - 1, "k1"]}
    f["large pool"] = {"d": D("r", {"r": L("n%d" % (n - 1))})}, {"n%d" % j: j + 10 for j in range(n)}
    return f
def document(defs, pool, whole):
    n = max([x[2] for x in pool.values() if isinstance(x, list)], default=1)
    return json.dumps(corners.doc(defs, pool, [("ch", 3), ("wide", n)], (10**8, 10**8), "no-external-interruption" if whole else dict(selection=["d", "entry", 1], after="commit", cause="why")), separators=(",", ":")).encode()
def once(image, d):
    with tempfile.TemporaryFile() as i, tempfile.TemporaryFile() as o:
        i.write(d); i.seek(0); t = time.perf_counter(); p = subprocess.Popen([image + "/ref", "REV/C", "ordinary", "program-stdin", str(len(d))], stdin=i, stdout=o, stderr=subprocess.STDOUT); _, status = os.waitpid(p.pid, 0); t = time.perf_counter() - t; p.returncode = status; o.seek(0); return t * 1000, status, o.read()
if __name__ == "__main__":
    rounds, n, images = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]; print("size %d; lowest of %d rounds, wall ms" % (n, rounds)); print("%-34s %-6s" % ("", ""), *("%9s" % Path(i).name for i in images))
    for name, (defs, pool) in families(n).items():
        for whole in (False, True):
            if whole and name in ("one wide tuple", "each definition calls the next") and n > 300: continue        # its record grows with the square of the width
            d = document(defs, pool, whole); best = {i: 1e9 for i in images}; outs = set(); st = set()
            for _ in range(rounds):
                for i in images: t, s, o = once(i, d); best[i] = min(best[i], t); outs.add(o); st.add(s)
            print("%-34s %-6s" % (name, "whole" if whole else "stop"), *("%9.1f" % best[i] for i in images), "" if len(outs) == 1 else "RECORDS DIFFER", "exit", *st, "%d bytes in, %d out" % (len(d), len(o)), flush=True)
