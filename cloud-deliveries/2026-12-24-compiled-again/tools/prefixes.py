"""0606's capped streams against whole ones: python3 -B prefixes.py LOG BUILDS STARTS   Is what it had when its 60 s were over the beginning of the whole record, by its own digest and length?"""
import hashlib, json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import again
log, builds, starts = sys.argv[1:]
for l in open(log):
    r = json.loads(l)
    if r.get("classification") != "INCOMPLETE": continue
    cuts = {r[s]["bytes"]: (s, r[s]["sha"], r[s]["lines"]) for s in ("reference", "compiled")}; i = r["id"]
    c = again.Child("compiled", builds + "/" + i + "/program", os.environ["LOOM_TREE"], starts + "/" + i + ".json", "ordinary"); h, n, lines = hashlib.sha256(), 0, 0
    while b := os.read(c.p.stdout.fileno(), 65536):
        while b:
            nxt = min((k for k in cuts if k > n), default=None); take = b if nxt is None else b[:nxt - n]
            h.update(take); n += len(take); lines += take.count(b"\n"); b = b[len(take):]
            if n in cuts: s, sha, k = cuts[n]; print(i, s, "cut at", format(n, ","), "bytes,", k, "lines:", "the beginning of the whole record" if sha == h.hexdigest() and k == lines else "NOT the beginning")
    print(i, "whole:", format(n, ","), "bytes,", format(lines, ","), "lines, exit", c.end()["exit"])
