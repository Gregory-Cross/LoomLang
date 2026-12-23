"""python3 -B t2marks.py S REF CHECK... : which of the 150 keys each run of the repository's own checks prints. The runs come from the healthy logs of load.py (twins left out).
Each is repeated with the writer that has all marks; the text without the marks must be the logged one. Appends to S/t2marks.jsonl: check, key, number of runs, the first."""
import sys, subprocess
from banks import *
d, F, _ = author(); keys = [f for f in F.values() if f["kind"] == "pure-record-key"]; rt = {}
for f in keys:
    u = f["file"].split("/")[-1]
    if u not in rt: rt[u] = [(REPO / "compiler/m2/runtime" / u).read_text(encoding="utf-8"), None]; rt[u][1] = rt[u][0].split("\n")
    b = subprocess.run(["git", "-C", str(REPO), "show", "e674e45:" + f["file"]], capture_output=True, check=True).stdout; o = f["offset"]; at = len(b[b.rfind(b"\n", 0, o) + 1:o].decode())
    n = next(i for i, x in enumerate(rt[u][0].split("\n"), 1) if i >= f["line"] and x.strip() == f["source"].strip()); l = rt[u][1]; assert l[n - 1][at:at + len(f["old"])] == f["old"]
    l[n - 1] = l[n - 1][:at] + f["new"] + l[n - 1][at + len(f["old"]):]
bench = Bench("t2" + "-".join(sys.argv[3:])); made = {}
def program(doc, mode):
    k = (doc, mode)
    if k not in made:
        u = bench.shop.units(doc.encode("utf-8"), mode=mode)
        for n, (t, l) in rt.items():
            m = "m1_records.c" if n == "a1_records.c" else n
            if m in u and t.encode() in u[m]: u[m] = u[m].replace(t.encode(), "\n".join(l).encode())
        h = hashlib.sha256(b"".join(a.encode() + b for a, b in sorted(u.items()))).hexdigest()[:24]
        made[k] = made.get(h) or bench.shop.link(u, h); made[h] = made[k]
    return made[k]
for check in sys.argv[3:]:
    count, first, runs, bad = collections.Counter(), {}, 0, 0
    for line in open(S / "t2/healthy" / (check + ".jsonl")):
        r = json.loads(line)
        if r.get("twin", True): continue
        runs += 1; x = build.child(program(r["doc"], r["mode"]), r["wire"].encode("utf-8", "surrogateescape"))[1]
        for f in keys:
            m = b'"' + f["new"].encode() + b'"'
            if m in x: x = x.replace(m, b'"' + f["old"].encode() + b'"'); count[f["id"]] += 1; first.setdefault(f["id"], json.loads(r["doc"]).get("start"))
        bad += hashlib.sha256(x).hexdigest() != r["out"]
    with open(S / "t2marks.jsonl", "a") as g: g.write(json.dumps(dict(check=check, runs=runs, different_from_the_log=bad, keys=count, first=first)) + "\n")
    print(check, runs, "runs,", bad, "not the logged text;", len(count), "keys seen; not seen:", " ".join(f["id"] for f in keys if f["id"] not in count), flush=True)
