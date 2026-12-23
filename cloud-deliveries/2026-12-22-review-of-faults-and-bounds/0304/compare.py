"""compare.py BASE BINDIR OUTFILE DOCDIR... : runs every document under both observers on BASE and on every evaluator in BINDIR, compares stdout, stderr and exit.
Sorts of a difference: result (exit the same; the public projection, or any event's requested/deficits/event_debit/committed_pair or the ordered events, differ),
record (same exit, only other bytes of the record), exit (exit code differs), message (only stderr differs)."""
import json, resource, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def limit(): resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
def run(exe, name, b, obs):
    p = subprocess.run([str(exe), name, obs, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60, preexec_fn=limit)
    return p.returncode, p.stdout, p.stderr
def key(b):
    try: j = json.loads(b); return "%s/%s" % (j["batch"], j["start"])
    except Exception: return "x/x"
def public(out):
    r = []
    for l in out.splitlines():
        try: j = json.loads(l)
        except Exception: return ["unreadable"]
        if j["kind"] == "private-event": r.append([j["site"], j["visit"], j["requested"], j["deficits"], j["event_debit"], j["committed_pair"]])
        elif j["kind"] == "public-projection": r.append(j["projection"])
        elif j["kind"] == "pre-entry": r.append(j["report"])
    return r
def sort_of(a, b):
    if a == b: return "same"
    if a[0] != b[0]: return "exit"
    if a[1] == b[1]: return "message"
    return "result" if public(a[1]) != public(b[1]) else "record"
if __name__ == "__main__":
    base, bins, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    docs = {d.name + "/" + f.stem: f.read_bytes() for d in map(Path, sys.argv[4:]) for f in sorted(d.glob("*.json"))}
    cells = [(k, o) for k in docs for o in ("ordinary", "linked-exact")]
    def all_runs(exe): return {c: run(exe, key(docs[c[0]]), docs[c[0]], c[1]) for c in cells}
    truth = all_runs(base); assert truth == all_runs(base)
    exits = {}
    for v in truth.values(): exits[v[0]] = exits.get(v[0], 0) + 1
    exes = sorted(p for p in bins.iterdir() if p.is_file())
    def one(exe): r = all_runs(exe); return exe.name, {"%s|%s" % c: s for c in cells if (s := sort_of(truth[c], r[c])) != "same"}
    with ThreadPoolExecutor(2) as pool: res = dict(pool.map(one, exes))
    json.dump({"documents": len(docs), "base_exits": exits, "differences": res}, open(out, "w"), indent=0, sort_keys=True)
    print(len(docs), "documents, base exits", exits, "; evaluators", len(exes), "; noticed", sum(1 for v in res.values() if v))
